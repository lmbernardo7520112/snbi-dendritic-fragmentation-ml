"""Reference-gated nominal engine; no promotion of diagnostic weights or references.
Only the isolated synthetic fixture has exercised this engine so far.
"""
import collections, hashlib, json, random, time
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from core import Model, balanced_loss, nominal_gate, permit_prompt, prepare, supervision, temporal_indices
from prepare import O, R, E, sha


def grouped_loss(items):
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for loss, group, identity in items:
        groups[group][identity].append(loss)
    if not groups:
        raise ValueError('empty grouped evaluation')
    return torch.stack([torch.stack([torch.stack(v).mean() for v in objects.values()]).mean() for objects in groups.values()]).mean()


def sample_weights(rows):
    groups = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        groups[r['group']][r['identity']] += 1
    if not groups:
        raise ValueError('empty split')
    return [1 / (len(groups) * len(groups[r['group']]) * groups[r['group']][r['identity']]) for r in rows]


def inference_input(record):
    allowed = {'id', 'source', 'frame', 'episode_id', 'group', 'identity', 'context', 'positive', 'negative', 'origin', 'point', 'author', 'assistance', 'seconds'}
    if set(record) - allowed:
        raise ValueError('inference accepts initialization only, no labels/reference fields')
    permit_prompt(record, 'INFERENCE')
    return record


def final_gate(contract):
    nominal_gate(contract)
    if contract.get('targets', {}).get('author_approved') is not True:
        raise ValueError('scientific target decision pending')
    if contract.get('final_test_consumed') is not False:
        raise ValueError('evaluation already consumed or state unknown')
    return True


def checked_path(relative, expected_hash):
    p = R / relative
    if p.is_absolute() and (R not in p.parents or '..' in p.parts):
        raise ValueError('input outside Study5')
    if any(q.is_symlink() for q in [p, *p.parents] if q != R.parent):
        raise ValueError('symlink forbidden')
    if sha(p) != expected_hash:
        raise ValueError('input hash mismatch')
    return p


def build_samples(records, arm, with_labels):
    """Recompute tensors through the frozen preparer, never accept opaque x tensors."""
    corpus = json.loads((O / 'ACERVO_VERIFICADO.json').read_text())
    lookup = {(r['source_id'], r['index_zero_based']): r for r in corpus['frames']}
    windows = {w['episode_id']: w for w in json.loads((O / 'SPLITS.json').read_text())['windows']}
    editor = json.loads((E / 'config/editorial_masks.json').read_text())
    samples = []
    seen = set()
    for r in records:
        if r['id'] in seen or not r['id'].replace('_', '').replace('-', '').isalnum():
            raise ValueError('duplicate/unsafe record ID')
        seen.add(r['id'])
        w = windows[r['episode_id']]
        if r['source'] != w['source'] or r['group'] != w['group']:
            raise ValueError('split/group differs from frozen acquisition')
        if not w['from'] <= r['frame'] <= w['to']:
            raise ValueError('center outside episode')
        if with_labels:
            if r.get('split') != w['split'] or not r.get('reference_author') or not r.get('reference_semantics'):
                raise ValueError('missing reference authorship, meaning or matching split')
            permit_prompt(r['initialization'], r['split'])
            init = r['initialization']
        else:
            init = inference_input(r)
        idx = [r['frame']] if arm == 'B1' else temporal_indices(r['frame'], w['from'], w['to'], {j for s, j in lookup if s == r['source']})
        if idx is None:
            raise ValueError('five-frame context crosses edge/gap')
        images = []
        for i in idx:
            source = lookup[r['source'], i]
            p = checked_path(source['path'], source['png_sha256'])
            images.append(np.asarray(Image.open(p).convert('RGB'))[:, :, 0])
        valid = np.ones(images[0].shape, bool)
        for box in editor[r['source']]['excluded_boxes']:
            x0, y0, x1, y1 = box['box']; valid[y0:y1, x0:x1] = False
        context = r['context']
        if len(context) != 4 or context[2] - context[0] != 488 or context[3] - context[1] != 488:
            raise ValueError('nominal context must be native 488x488')
        x, v = prepare(images, valid, init['positive'], init['negative'], context)
        sample = {'id': r['id'], 'group': r['group'], 'identity': r['identity'], 'split': w['split'], 'indices': idx, 'context': context, 'x': torch.from_numpy(x[None]), 'valid': v}
        if with_labels:
            lp = checked_path(r['labels_path'], r['labels_sha256'])
            if O / 'REFERENCIAS_V2' not in lp.parents:
                raise ValueError('new references must be versioned inside V2 reference area')
            with np.load(lp, allow_pickle=False) as z:
                labels = z['labels']
            if labels.shape != valid.shape or not np.isin(labels, [-1, 0, 1]).all():
                raise ValueError('labels require native grid and {-1,0,1}')
            y = supervision(labels, v, context)
            if not np.any(y >= 0):
                raise ValueError('no known supervision')
            sample['y'] = torch.from_numpy(y[None, None].astype(np.float32))
        samples.append(sample)
    return samples


def atomic_torch(data, path):
    temp = path.with_suffix('.tmp.pt')
    torch.save(data, temp)
    temp.replace(path)


def fit_engine(model, train, validation, config, dest, fingerprint, epoch_limit=None):
    """Equal object/group loss; checkpoint after update and each validation unit.
    epoch_limit is for synthetic interruption tests only; production uses config cap.
    """
    dest.mkdir(parents=True, exist_ok=True)
    weights = sample_weights(train)
    vw = sample_weights(validation)
    opt = torch.optim.AdamW(model.parameters(), lr=config['lr'], weight_decay=config['weight_decay'])
    state = {'epoch': 0, 'phase': 'TRAIN', 'validation_cursor': 0, 'validation_losses': [], 'updates': 0, 'train_forwards': 0, 'validation_forwards': 0, 'seconds': 0., 'curve': [], 'best': None, 'bad_epochs': 0, 'complete': False}
    cp = dest / 'last.pt'
    if cp.exists():
        z = torch.load(cp, map_location='cpu', weights_only=False)
        if z['fingerprint'] != fingerprint:
            raise ValueError('resume inputs/config/code differ')
        model.load_state_dict(z['model']); opt.load_state_dict(z['optimizer']); state = z['state']
        torch.set_rng_state(z['torch_rng']); np.random.set_state(z['numpy_rng']); random.setstate(z['python_rng'])
    def commit():
        atomic_torch({'fingerprint': fingerprint, 'state': state, 'model': model.state_dict(), 'optimizer': opt.state_dict(), 'torch_rng': torch.get_rng_state(), 'numpy_rng': np.random.get_state(), 'python_rng': random.getstate()}, cp)
    while not state['complete']:
        if epoch_limit is not None and state['epoch'] >= epoch_limit and state['phase'] == 'TRAIN':
            break
        if state['phase'] == 'TRAIN':
            if state['epoch'] >= config['epochs_max'] or state['bad_epochs'] >= config['patience'] or state['seconds'] >= config['minutes_per_fit_max'] * 60:
                state['complete'] = True; commit(); break
            tick = time.monotonic(); model.train(); opt.zero_grad(); total = 0.
            for row, weight in zip(train, weights):
                loss = balanced_loss(model(row['x']), row['y']) * weight
                loss.backward(); total += float(loss.detach()); state['train_forwards'] += 1
            opt.step(); state['updates'] += 1; state['train_loss'] = total
            state['phase'] = 'VALIDATE'; state['validation_cursor'] = 0; state['validation_losses'] = []
            state['seconds'] += time.monotonic() - tick; commit()
        model.eval()
        for j in range(state['validation_cursor'], len(validation)):
            tick = time.monotonic(); row = validation[j]
            with torch.no_grad():
                value = float(balanced_loss(model(row['x']), row['y']))
            state['validation_losses'].append(value); state['validation_cursor'] = j + 1; state['validation_forwards'] += 1
            state['seconds'] += time.monotonic() - tick; commit()
        value = sum(w * v for w, v in zip(vw, state['validation_losses']))
        improved = state['best'] is None or value < state['best'] - 1e-8
        if improved:
            state['best'] = value; state['bad_epochs'] = 0; atomic_torch(model.state_dict(), dest / 'best.pt')
        else:
            state['bad_epochs'] += 1
        state['epoch'] += 1; state['curve'].append({'epoch': state['epoch'], 'train_grouped_loss': state['train_loss'], 'validation_grouped_loss': value})
        state['phase'] = 'TRAIN'; commit()
    return state


def train(arm, bank_path):
    contract = json.loads((O / 'CONTRATO_CIENTIFICO_V2.json').read_text())
    nominal_gate(contract)  # All four reference prerequisites retained without exception.
    bank = json.loads(bank_path.read_text())
    if bank.get('status') != 'REVIEWED_REFERENCE' or bank.get('synthetic') is not False:
        raise ValueError('nominal training requires reviewed experimental bank')
    samples = build_samples(bank['records'], arm, True)
    tr = [r for r in samples if r['split'] == 'TRAIN']
    va = [r for r in samples if r['split'] == 'VALIDATION_RETROSPECTIVE']
    if not tr or not va or any(r['split'] not in ('TRAIN', 'VALIDATION_RETROSPECTIVE') for r in samples):
        raise ValueError('nonempty development splits only; no final-test labels')
    validate_supervision(samples, bank['records'])
    cfg = contract['training']
    fp = hashlib.sha256(json.dumps({'bank': bank, 'arm': arm, 'cfg': cfg, 'core': sha(O / 'src/core.py'), 'engine': sha(Path(__file__)), 'preparation_dependencies': preparation_signature(), 'tensors': tensor_signature(samples)}, sort_keys=True).encode()).hexdigest()
    torch.set_num_threads(4); torch.manual_seed(cfg['seed']); np.random.seed(cfg['seed']); random.seed(cfg['seed'])
    model = Model(cfg[arm + '_channels'])
    dest = O / 'MODELOS' / (arm + '_NOMINAL')
    state = fit_engine(model, tr, va, cfg, dest, fp)
    receipt = {'condition': arm + '_NOMINAL', 'fingerprint': fp, 'state': state, 'best_sha256': sha(dest / 'best.pt'), 'last_sha256': sha(dest / 'last.pt'), 'parameter_count': sum(p.numel() for p in model.parameters()), 'status': 'DEVELOPMENT_COMPLETE' if state['complete'] else 'PAUSED', 'final_evaluation': False, 'reference_bank_sha256': sha(bank_path)}
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


def infer(arm, initialization_path):
    contract = json.loads((O / 'CONTRATO_CIENTIFICO_V2.json').read_text()); nominal_gate(contract)
    dest = O / 'MODELOS' / (arm + '_NOMINAL'); receipt = json.loads((dest / 'receipt.json').read_text())
    if receipt.get('status') != 'DEVELOPMENT_COMPLETE' or sha(dest / 'best.pt') != receipt['best_sha256']:
        raise ValueError('no valid released nominal checkpoint; diagnostics cannot be promoted')
    init = json.loads(initialization_path.read_text())
    if init.get('purpose') != 'DEVELOPMENT_PROPOSALS':
        raise ValueError('this runner does not consume a final test')
    records = [inference_input(r) for r in init['records']]
    samples = build_samples(records, arm, False)
    fingerprint = hashlib.sha256(json.dumps({'checkpoint': receipt['best_sha256'], 'inputs': init, 'engine': sha(Path(__file__)), 'core': sha(O / 'src/core.py'), 'preparation_dependencies': preparation_signature(), 'tensors': tensor_signature(samples)}, sort_keys=True).encode()).hexdigest()
    out = O / 'INFERENCIAS' / arm / fingerprint; out.mkdir(parents=True, exist_ok=True)
    model = None; results = []
    for row in samples:
        path = out / (row['id'] + '.npz'); rp = out / (row['id'] + '.json')
        if rp.exists():
            old = json.loads(rp.read_text())
            if sha(path) != old['sha256']: raise ValueError('saved proposal changed')
            results.append(old); continue
        if model is None:
            model = Model(contract['training'][arm + '_channels']); model.load_state_dict(torch.load(dest / 'best.pt', map_location='cpu', weights_only=True)); model.eval()
        with torch.no_grad(): logits = model(row['x'])[0, 0].numpy()
        # Proposals only: no identity, connection or transport inferred from occupancy alone.
        np.savez_compressed(path, logits=logits, valid=row['valid'], foreground=(logits >= 0) & row['valid'])
        r = {'id': row['id'], 'sha256': sha(path), 'neural_forwards': 1, 'identity': None, 'event': None, 'transport': None, 'status': 'PROPOSAL_REQUIRES_CONTROLLER_EVIDENCE'}
        rp.write_text(json.dumps(r, indent=2) + '\n'); results.append(r)
    return results


def validate_supervision(samples, records):
    for split in ('TRAIN', 'VALIDATION_RETROSPECTIVE'):
        rows = [r for r in samples if r['split'] == split]
        if not rows or not all(any(bool((r['y'] == label).any()) for r in rows) for label in (0, 1)):
            raise ValueError('both known classes required in ' + split)
    faint_ids = {r['id'] for r in records if r.get('target_class') == 'FAINT_SEPARATED_OBJECT' and r['split'] == 'TRAIN'}
    if not any(r['id'] in faint_ids and bool((r['y'] == 1).any()) for r in samples):
        raise ValueError('faint metadata is not positive supervision')


def preparation_signature():
    files = [O/'SPLITS.json', O/'ACERVO_VERIFICADO.json', E/'config/editorial_masks.json', E/'coerencia_treino_inferencia/src/shared.py']
    return {str(p.relative_to(R)): sha(p) for p in files}


def tensor_signature(samples):
    return [{k: r[k] for k in ('id', 'indices', 'context')} | {'x_sha256': hashlib.sha256(r['x'].numpy().tobytes()).hexdigest(), 'labels_sha256': hashlib.sha256(r['y'].numpy().tobytes()).hexdigest() if 'y' in r else None, 'valid_sha256': hashlib.sha256(r['valid'].tobytes()).hexdigest()} for r in samples]
