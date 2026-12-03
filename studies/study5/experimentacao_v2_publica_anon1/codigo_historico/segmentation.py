"""Paired internal segmentation, reached only through run.py's explicit scope.

Application and scientific invocation require the environment's actual decision.
No local flag, execution receipt or file in this module grants that permission.
The integral engine, its loss, checkpoint selection and stopping rule are reused
unchanged, after the versioned scope gate and frozen-bank checks have passed.
"""
import hashlib
import json
import random
import types
from pathlib import Path

import numpy as np
import torch

from core import Model
from nominal import fit_engine, sample_weights
from prepare import O, R
from segmentation_metrics import paired_summary, unit_metrics
from segmentation_scope import SCOPE_ID, load_prepared, nominal_gate


def _hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def _code_hashes():
    files = [O / 'src' / name for name in (
        'run.py', 'core.py', 'nominal.py', 'prepare.py', 'segmentation.py',
        'segmentation_scope.py', 'segmentation_metrics.py')]
    files.append(R / 'experimento_integrado/coerencia_treino_inferencia/src/shared.py')
    return {str(p.relative_to(R)): _hash(p) for p in files}


def _safe_output(path):
    try:
        relative = path.relative_to(R)
    except ValueError:
        raise ValueError('output outside Study5') from None
    if '..' in relative.parts or not relative.parts:
        raise ValueError('invalid output path')
    current = R
    if current.is_symlink():
        raise ValueError('symlink root')
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('symlink output')
    return path


def _write_json(path, value):
    _safe_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = _safe_output(path.with_suffix(path.suffix + '.tmp'))
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    temporary.replace(path)


def _fingerprint(bundle):
    material = {'scope': SCOPE_ID, 'documents': bundle['document_hashes'],
                'training': bundle['contract']['training'], 'code': _code_hashes()}
    return hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()


def _arm_fingerprint(fingerprint, arm):
    return hashlib.sha256((fingerprint + ':' + arm).encode()).hexdigest()


def _weights_digest(state_dict):
    digest = hashlib.sha256()
    for name, tensor in sorted(state_dict.items()):
        if not torch.is_tensor(tensor) or not bool(torch.isfinite(tensor).all()):
            raise ValueError('invalid checkpoint tensor')
        array = tensor.detach().cpu().contiguous().numpy()
        digest.update(json.dumps([name, str(array.dtype), list(array.shape)]).encode())
        digest.update(array.tobytes())
    return digest.hexdigest()


def _bind_model_state(model, fingerprint):
    # Provenance metadata only: no parameters, architecture, loss or engine edits.
    def bind(module, state_dict, prefix, local_metadata):
        local_metadata['study5_segmentation'] = {
            'fingerprint': fingerprint, 'weights_sha256': _weights_digest(state_dict),
            'role': 'CURRENT_MODEL'}
    model.register_state_dict_post_hook(bind)


def _validate_weights(state_dict, fingerprint, role='CURRENT_MODEL'):
    binding = getattr(state_dict, '_metadata', {}).get('', {}).get('study5_segmentation', {})
    if (binding.get('fingerprint') != fingerprint or binding.get('role') != role
            or binding.get('weights_sha256') != _weights_digest(state_dict)):
        raise ValueError('checkpoint weight provenance/integrity differs; no diagnostic promotion')


def _fit_scoped(model, train, validation, cfg, dest, fingerprint, epoch_limit=None):
    """Same frozen engine bytecode, with a private serialization adapter only.

    A private globals mapping avoids changing nominal.atomic_torch for any
    integral caller. No optimizer, loss, model, selection or stopping code is
    replaced. epoch_limit is the original engine's synthetic-test facility;
    the public scientific command never supplies it.
    """
    import nominal
    original_writer = nominal.atomic_torch

    def write(data, path):
        if path == dest / 'best.pt':
            _validate_weights(data, fingerprint)
            data._metadata['']['study5_segmentation']['role'] = 'SELECTED_BEST'
        elif path == dest / 'last.pt':
            data = dict(data)
            data['selected_best_sha256'] = (_hash(dest / 'best.pt')
                if data['state']['best'] is not None else None)
        else:
            raise ValueError('unexpected engine checkpoint destination')
        original_writer(data, path)

    globals_copy = dict(nominal.fit_engine.__globals__, atomic_torch=write)
    engine = types.FunctionType(nominal.fit_engine.__code__, globals_copy,
                                nominal.fit_engine.__name__, nominal.fit_engine.__defaults__,
                                nominal.fit_engine.__closure__)
    engine.__kwdefaults__ = nominal.fit_engine.__kwdefaults__
    return engine(model, train, validation, cfg, dest, fingerprint, epoch_limit=epoch_limit)


def _validate_recovery(state, cfg, ntrain, nvalidation):
    integer_fields = ('epoch', 'updates', 'train_forwards', 'validation_forwards',
                      'validation_cursor', 'bad_epochs')
    if any(type(state.get(k)) is not int or state[k] < 0 for k in integer_fields):
        raise ValueError('invalid recovery counters')
    finite = lambda x: type(x) in (int, float) and np.isfinite(x) and x >= 0
    epoch, cursor, phase = state['epoch'], state['validation_cursor'], state.get('phase')
    curve, losses = state.get('curve'), state.get('validation_losses')
    if (phase not in ('TRAIN', 'VALIDATE') or type(state.get('complete')) is not bool
            or epoch > cfg['epochs_max'] or state['updates'] > cfg['epochs_max']
            or state['updates'] != epoch + (phase == 'VALIDATE')
            or state['train_forwards'] != state['updates'] * ntrain
            or not 0 <= cursor <= nvalidation
            or state['validation_forwards'] != epoch * nvalidation + (cursor if phase == 'VALIDATE' else 0)
            or not isinstance(losses, list) or len(losses) != cursor
            or any(not finite(x) for x in losses)
            or (phase == 'TRAIN' and (epoch == 0 or cursor != nvalidation))
            or not isinstance(curve, list) or len(curve) != epoch
            or not finite(state.get('seconds')) or not finite(state.get('train_loss'))):
        raise ValueError('inconsistent recovery phase/cursor/counters')
    best, bad_epochs = None, 0
    for i, entry in enumerate(curve, 1):
        if (entry.get('epoch') != i or not finite(entry.get('train_grouped_loss'))
                or not finite(entry.get('validation_grouped_loss'))):
            raise ValueError('invalid recovery curve')
        value = entry['validation_grouped_loss']
        if best is None or value < best - 1e-8:
            best, bad_epochs = value, 0
        else:
            bad_epochs += 1
    if state.get('best') != best or state['bad_epochs'] != bad_epochs:
        raise ValueError('recovery selection does not match curve')
    if state['complete'] and (phase != 'TRAIN' or not (
            epoch >= cfg['epochs_max'] or bad_epochs >= cfg['patience']
            or state['seconds'] >= cfg['minutes_per_fit_max'] * 60)):
        raise ValueError('recovery completion without an existing stopping condition')


def _preflight_checkpoint(dest, fingerprint, arm, cfg, ntrain, validation_weights):
    """Input binding for recovery, never authority to enter the scientific gate."""
    for name in ('run.json', 'last.pt', 'best.pt', 'receipt.json',
                 'last.tmp.pt', 'best.tmp.pt'):
        _safe_output(dest / name)
    run = dest / 'run.json'
    last = dest / 'last.pt'
    if not run.exists():
        if dest.exists() and any(dest.iterdir()):
            raise ValueError('orphan output; cannot promote weights or start over')
        return
    binding = json.loads(run.read_text())
    if (binding.get('record_kind') != 'EXECUTION_INPUT_BINDING_NOT_AUTHORIZATION'
            or binding.get('scope_id') != SCOPE_ID or binding.get('arm') != arm
            or binding.get('fingerprint') != fingerprint):
        raise ValueError('existing run belongs to different inputs/scope/arm')
    if not last.is_file():
        raise ValueError('started run has no recoverable checkpoint; no automatic restart')
    checkpoint = torch.load(last, map_location='cpu', weights_only=False)
    if checkpoint.get('fingerprint') != fingerprint:
        raise ValueError('checkpoint is not from this scoped fit; diagnostics cannot be promoted')
    state = checkpoint.get('state', {})
    _validate_recovery(state, cfg, ntrain, len(validation_weights))
    _validate_weights(checkpoint.get('model'), fingerprint)
    if state['best'] is not None and not (dest / 'best.pt').is_file():
        raise ValueError('selected checkpoint is missing')
    if 'selected_best_sha256' not in checkpoint:
        raise ValueError('recovery checkpoint lacks selection binding')
    if (dest / 'best.pt').exists():
        selected = torch.load(dest / 'best.pt', map_location='cpu', weights_only=True)
        _validate_weights(selected, fingerprint, 'SELECTED_BEST')
        if checkpoint['selected_best_sha256'] != _hash(dest / 'best.pt'):
            # The engine writes a new best immediately before its final last.pt
            # commit. Recover this narrow interruption using already-saved losses
            # and current weights; no validation forward or new selection rule.
            value = sum(w * v for w, v in zip(validation_weights, state['validation_losses']))
            pending_selection = (state['phase'] == 'VALIDATE'
                and state['validation_cursor'] == len(validation_weights)
                and (state['best'] is None or value < state['best'] - 1e-8)
                and _weights_digest(selected) == _weights_digest(checkpoint['model']))
            if not pending_selection:
                raise ValueError('selected best does not match saved selection')
    elif checkpoint['selected_best_sha256'] is not None:
        raise ValueError('selected checkpoint binding without selected file')
    receipt = dest / 'receipt.json'
    if receipt.exists():
        previous = json.loads(receipt.read_text())
        if previous.get('fingerprint') != fingerprint:
            raise ValueError('execution receipt input binding mismatch')
        if previous.get('status') == 'DEVELOPMENT_COMPLETE':
            if (previous.get('last_sha256') != _hash(last)
                    or previous.get('best_sha256') != _hash(dest / 'best.pt')):
                raise ValueError('completed checkpoint changed')


def _tensor_samples(rows):
    return [dict(row, x=torch.from_numpy(row['x']), y=torch.from_numpy(row['y']))
            for row in rows]


def _prediction(dest, row, fingerprint, checkpoint_sha, model):
    """Recover a committed prediction without repeating its neural forward."""
    path = _safe_output(dest / 'predictions' / (row['id'] + '.npz'))
    receipt_path = _safe_output(path.with_suffix('.json'))
    valid = row['valid']
    if receipt_path.exists() and not path.exists():
        raise ValueError('prediction receipt without arrays; no silent recomputation')
    if path.exists():
        if receipt_path.exists():
            previous = json.loads(receipt_path.read_text())
            if (previous.get('file_sha256') != _hash(path)
                    or previous.get('fingerprint') != fingerprint
                    or previous.get('checkpoint_sha256') != checkpoint_sha):
                raise ValueError('prediction receipt/content mismatch')
        with np.load(path, allow_pickle=False) as z:
            if set(z.files) != {'logits', 'prediction', 'valid', 'fingerprint',
                                'checkpoint_sha256', 'unit_id', 'neural_forwards'}:
                raise ValueError('unexpected prediction members')
            if (z['fingerprint'].item() != fingerprint
                    or z['checkpoint_sha256'].item() != checkpoint_sha
                    or z['unit_id'].item() != row['id']
                    or z['neural_forwards'].item() != 1
                    or not np.array_equal(z['valid'], valid)):
                raise ValueError('prediction belongs to different input/checkpoint')
            logits = z['logits'].copy()
            if not np.array_equal(z['prediction'], (logits >= 0) & valid):
                raise ValueError('saved prediction differs from fixed threshold')
    else:
        with torch.no_grad():
            logits = model(row['x'])[0, 0].detach().cpu().numpy()
        # Validate before committing an output; the held labels never create x.
        unit_metrics(logits, row['y'].numpy()[0, 0], valid)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = _safe_output(path.with_suffix('.tmp.npz'))
        with temporary.open('wb') as stream:
            np.savez_compressed(stream, logits=logits, prediction=(logits >= 0) & valid,
                valid=valid, fingerprint=fingerprint, checkpoint_sha256=checkpoint_sha,
                unit_id=row['id'], neural_forwards=1)
        temporary.replace(path)
    metrics = unit_metrics(logits, row['y'].numpy()[0, 0], valid)
    metadata = {key: row[key] for key in ('id', 'group', 'identity', 'split')}
    result = dict(metadata, **metrics)
    receipt = {'record_kind': 'PREDICTION_FACTS_NOT_AUTHORIZATION',
               'fingerprint': fingerprint, 'checkpoint_sha256': checkpoint_sha,
               'file_sha256': _hash(path), 'neural_forwards_committed': 1,
               'metrics': result}
    _write_json(receipt_path, receipt)
    empty = dict(metadata, **unit_metrics(np.full(valid.shape, -1., np.float32),
                                        row['y'].numpy()[0, 0], valid))
    return result, empty


def compare(scope):
    """Public paired operation. Receipts are read only AFTER the scientific gate."""
    if scope != SCOPE_ID:
        raise ValueError('unknown or missing segmentation scope')
    contract = json.loads((O / 'CONTRATO_CIENTIFICO_V2.json').read_text())
    bundle = nominal_gate(contract, scope=scope)
    prepared = load_prepared(bundle)  # All 26 units checked before either fit.
    fingerprint = _fingerprint(bundle)
    cfg = contract['training']
    destination = _safe_output(O / 'MODELOS/SEGMENTATION_SCOPE_1')
    for arm in ('B1', 'B2'):
        counts = {split: sum(r['split'] == split for r in prepared[arm])
                  for split in ('TRAIN', 'VALIDATION_RETROSPECTIVE')}
        _preflight_checkpoint(destination / arm, _arm_fingerprint(fingerprint, arm), arm, cfg,
                              counts['TRAIN'], sample_weights([r for r in prepared[arm]
                                  if r['split'] == 'VALIDATION_RETROSPECTIVE']))
    arms, rows_by_arm, empty_by_arm = {}, {}, {}
    for arm in ('B1', 'B2'):
        dest = destination / arm
        arm_fp = _arm_fingerprint(fingerprint, arm)
        rows = _tensor_samples(prepared[arm])
        train = [r for r in rows if r['split'] == 'TRAIN']
        validation = [r for r in rows if r['split'] == 'VALIDATION_RETROSPECTIVE']
        torch.set_num_threads(4)
        torch.manual_seed(cfg['seed']); np.random.seed(cfg['seed']); random.seed(cfg['seed'])
        model = Model(cfg[arm + '_channels'])  # Always random; engine restores only matching last.pt.
        _bind_model_state(model, arm_fp)
        if not (dest / 'run.json').exists():
            _write_json(dest / 'run.json', {
                'record_kind': 'EXECUTION_INPUT_BINDING_NOT_AUTHORIZATION',
                'scope_id': SCOPE_ID, 'arm': arm, 'fingerprint': arm_fp})
        state = _fit_scoped(model, train, validation, cfg, dest, arm_fp)
        _write_json(dest / 'curve.json', state['curve'])
        receipt = {'record_kind': 'EXECUTION_FACTS_NOT_AUTHORIZATION',
                   'scope_id': SCOPE_ID, 'condition': arm, 'fingerprint': arm_fp,
                   'state': state, 'final_evaluation': False,
                   'status': 'DEVELOPMENT_COMPLETE' if state['complete'] else 'PAUSED',
                   'last_sha256': _hash(dest / 'last.pt'),
                   'best_sha256': _hash(dest / 'best.pt') if state['best'] is not None else None}
        _write_json(dest / 'receipt.json', receipt)
        if not state['complete']:
            arms[arm] = receipt
            return {'status': 'PAUSED', 'record_kind': 'EXECUTION_FACTS_NOT_AUTHORIZATION',
                    'final_evaluation': False, 'arms': arms}
        if state['best'] is None:
            raise ValueError('no selected checkpoint; no evaluation or replacement fit')
        selected = torch.load(dest / 'best.pt', map_location='cpu', weights_only=True)
        _validate_weights(selected, arm_fp, 'SELECTED_BEST')
        model.load_state_dict(selected)
        model.eval()
        rows_by_arm[arm], empty_by_arm[arm] = [], []
        for row in rows:
            metrics, empty = _prediction(dest, row, arm_fp, receipt['best_sha256'], model)
            rows_by_arm[arm].append(metrics); empty_by_arm[arm].append(empty)
        receipt['prediction_forwards_committed'] = len(rows_by_arm[arm])
        _write_json(dest / 'metrics.json', {'rows': rows_by_arm[arm],
                    'empty_mask_rows': empty_by_arm[arm],
                    'evaluation': 'TRAIN resubstitution / exposed retrospective validation'})
        _write_json(dest / 'receipt.json', receipt)
        arms[arm] = receipt
    paired = paired_summary(rows_by_arm['B1'], rows_by_arm['B2'])
    paired['empty_mask'] = paired_summary(empty_by_arm['B1'], empty_by_arm['B2'])
    paired['interpretation'] = 'Internal paired segmentation; no independent test or validated physical claim'
    _write_json(destination / 'paired_metrics.json', paired)
    result = {'status': 'INTERNAL_PAIRED_SEGMENTATION_COMPLETE',
              'record_kind': 'EXECUTION_FACTS_NOT_AUTHORIZATION',
              'scope_id': SCOPE_ID, 'fingerprint': fingerprint,
              'document_hashes': bundle['document_hashes'], 'arms': arms,
              'final_evaluation': False, 'integral_objective': 'NOT_DEMONSTRATED',
              'event_reference': None, 'body_motion_reference': None,
              'transport_reference': None, 'total_occupancy_reference': None,
              'paired_metrics_sha256': _hash(destination / 'paired_metrics.json')}
    _write_json(destination / 'receipt.json', result)
    return result
