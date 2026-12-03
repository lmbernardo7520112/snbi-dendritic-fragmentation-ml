"""Read frozen arrays and logs only. No project imports or neural operations."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import json, hashlib
import numpy as np
from scipy.ndimage import label

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
V2 = ROOT / 'TRILHA3_213_REVISAO_V2_20261122_134346'
CAM = ROOT / 'CAMPANHA_FINAL_ASSISTIDA_CVAT_20261110_225059'
EX = CAM / 'EXECUTOR_FCS_20261111_095626'
RUN = EX / 'runs/piloto_fcs_01'
BASE = ROOT / 'experimento_integrado/fechamento_cientifico_v2'
sources = {}

def source(p):
    p = Path(p)
    sources[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p

def read(p):
    return json.loads(source(p).read_text())

def arrays(p):
    with np.load(source(p), allow_pickle=False) as z:
        return {k:z[k].copy() for k in z.files}

def save(name, data):
    (OUT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n')

def metrics(pred, y, valid):
    pos = (y == 1) & valid
    neg = (y == 0) & valid
    unknown = (y < 0) & valid
    p, n = int(pos.sum()), int(neg.sum())
    tp, fp = int((pred & pos).sum()), int((pred & neg).sum())
    return dict(positive_eligible=p, positive_recovered=tp,
                positive_recovery=tp/p if p else None,
                negative_eligible=n, predicted_on_directed_negative=fp,
                directed_negative_fraction=fp/n if n else None,
                unknown_predicted=int((pred & unknown).sum()),
                unknown_eligible=int(unknown.sum()), valid_pixels=int(valid.sum()))

def soft_loss(logits, y):
    k=y>=0
    z, t=logits[k].astype('float64'), y[k].astype('float64')
    bce=np.maximum(z,0)-z*t+np.log1p(np.exp(-np.abs(z)))
    present=[bce[t==c].mean() for c in (0,1) if (t==c).any()]
    prob=1/(1+np.exp(-z))
    return float(np.mean(present) + 1-(2*(prob*t).sum()+1e-6)/(prob.sum()+t.sum()+1e-6))

roles=read(EX/'config/MANIFESTO_PAPEIS_ENSAIO.json')
support=read(EX/'config/MANIFESTO_SUPORTE_COMPARACAO.json')
reported=read(RUN/'RESULTADOS.json')
frozen_counts=read(CAM/'FECHAMENTO_E_PREPARACAO_ENSAIO_20261111_091204/tabelas/COMPARACAO_POR_FRAME.json')
rows=[]; packed={}; references=[]
for r in roles['records']:
    d=arrays(ROOT/r['reference_path'])
    x0,y0,x1,y1=r['context']
    y=d['labels'][y0:y1,x0:x1]; valid=d['valid'][y0:y1,x0:x1]
    assert y.shape==valid.shape==(488,488)
    assert int((d['labels']==1).sum())==int((y==1).sum())==r['positive_documented']
    assert int((d['labels']==0).sum())==int((y==0).sum())==r['negative_directed_documented']
    assert np.all(d['labels'][~d['valid']]==-1)
    references.append(dict(frame=r['frame'], path=r['reference_path'], native_shape=list(d['labels'].shape),
                           context=r['context'], positive=int((y==1).sum()), negative=int((y==0).sum())))
    if r['frame'] not in (65,66,73,74): continue
    frame=r['frame']; packed[f'labels_{frame}']=y; packed[f'valid_{frame}']=valid
    for arm in ('B1','B2'):
        for group in ('F','C','S'):
            if group=='F':
                rel=next(a['path'] for a in support['assets'] if a['kind']=='frozen_prediction' and a['path'].endswith(f'/{arm}/{frame}.npz'))
                path=ROOT/rel
            else: path=RUN/f'{arm}_{group}'/f'PRED_{frame}.npz'
            z=arrays(path)
            np.testing.assert_array_equal(z['valid'], valid)
            np.testing.assert_array_equal(z['raw'], (z['logits']>=0)&valid)
            assert z['logits'].shape==(488,488) and np.isfinite(z['logits']).all()
            assert not (z['selected']&~z['raw']).any()
            for product in ('raw','selected'):
                packed[f'{arm}_{group}_{frame}_{product}']=z[product]
                row=dict(arm=arm, group=group, frame=frame, product=product,
                         source_path=str(path.relative_to(ROOT)), **metrics(z[product],y,valid))
                edge=bool(z[product][0].any() or z[product][-1].any() or z[product][:,0].any() or z[product][:,-1].any())
                row['touches_context_edge']=edge
                stored=next(t for t in (frozen_counts if group=='F' else reported['rows'])
                            if t['frame']==frame and t['product']==product and
                            (t['model']==arm if group=='F' else t['arm']==arm and t['branch']==group))
                for key in ('positive_eligible','positive_recovered','negative_eligible','predicted_on_directed_negative'):
                    assert row[key]==stored[key], (arm,group,frame,product,key)
                rows.append(row)

summary={}; decisions={}
for arm in ('B1','B2'):
    summary[arm]={}
    for group in ('F','C','S'):
        summary[arm][group]={}
        for product in ('raw','selected'):
            rr=[r for r in rows if r['arm']==arm and r['group']==group and r['product']==product]
            blocks=[]
            for frames in ((65,66),(73,74)):
                br=[r for r in rr if r['frame'] in frames]
                h=sum(r['positive_recovered'] for r in br); p=sum(r['positive_eligible'] for r in br)
                n=sum(r['negative_eligible'] for r in br); fp=sum(r['predicted_on_directed_negative'] for r in br)
                blocks.append(dict(frames=list(frames), positive_recovered=h, positive_eligible=p,
                                   recovery=float(Fraction(h,p)),negative_eligible=n, negative_included=fp,
                                   negative_fraction=fp/n if n else None))
            macro=sum(Fraction(b['positive_recovered'],b['positive_eligible']) for b in blocks)/2
            h=sum(r['positive_recovered'] for r in rr); p=sum(r['positive_eligible'] for r in rr)
            n=sum(r['negative_eligible'] for r in rr); fp=sum(r['predicted_on_directed_negative'] for r in rr)
            item=dict(blocks=blocks,macro_recovery=float(macro),micro_positive_recovered=h,
                      micro_positive_eligible=p,micro_recovery=h/p,negative_eligible=n,
                      negative_included=fp,negative_fraction=fp/n if n else None,
                      unknown_predicted=sum(r['unknown_predicted'] for r in rr),
                      edge_frames=[r['frame'] for r in rr if r['touches_context_edge']])
            assert abs(item['macro_recovery']-reported['outcomes'][arm][group][product]['macro'])<1e-12
            summary[arm][group][product]=item
    comparisons={}
    for comp in ('C','F'):
        s,c=summary[arm]['S'],summary[arm][comp]
        gain=s['raw']['macro_recovery']-c['raw']['macro_recovery']
        flags=dict(minimum_gain_5pp=gain>=.05,
                   blocks_no_loss=all(a['recovery']>=b['recovery'] for a,b in zip(s['raw']['blocks'],c['raw']['blocks'])),
                   selected_no_loss=s['selected']['macro_recovery']>=c['selected']['macro_recovery'],
                   negative_no_increase=all(s[p]['negative_included']<=c[p]['negative_included'] for p in ('raw','selected')))
        comparisons[comp]=dict(gain_raw_pp=gain*100,flags=flags)
    decisions[arm]=dict(criterion_met=all(all(c['flags'].values()) for c in comparisons.values()),comparisons=comparisons)
    assert decisions[arm]['criterion_met']==reported['outcomes'][arm]['spatial_utility_met']

budget=[]; fcs_curves={}
for arm in ('B1','B2'):
    for group in ('C','S'):
        p=source(RUN/f'{arm}_{group}'/'EVENTOS.jsonl')
        events=[json.loads(line) for line in p.read_text().splitlines()]
        counts=Counter(e['event'] for e in events)
        assert counts['TRAIN_COMMITTED']==260 and counts['STEP_COMMITTED']==20 and counts['RESERVE_COMMITTED']==4
        budget.append(dict(arm=arm,group=group,updates=counts['STEP_COMMITTED'],training_forwards=counts['TRAIN_COMMITTED'],evaluation_forwards=counts['RESERVE_COMMITTED']))
        # Different weighted units have different supports. Preserve per-unit loss rather than fabricate validation curves.
        fcs_curves[f'{arm}_{group}']=[e for e in events if e['event'] in ('STEP_COMMITTED','TRAIN_COMMITTED')]

didactic=[]; dp={}
ft=read(V2/'resultados/FT_P01_CONCLUIDO.json')
for stage,file in [('antes','FT_P01_antes.npz'),('depois_update10','FT_P01_depois.npz')]:
    d=arrays(V2/'resultados'/file)
    raw=d['logits']>=0
    cc,_=label(raw,np.ones((3,3),dtype=int))
    selected=(cc==cc[490-236,928-683]) if raw[490-236,928-683] else np.zeros_like(raw)
    for product,pred in [('raw',raw&d['valid']),('selected',selected&d['valid'])]:
        row=dict(stage=stage,product=product,**metrics(pred,d['labels'],d['valid']))
        stored=next(x for x in ft['rows'] if x['stage']==stage and x['product']==product)
        for key,old in [('positive_recovered','positive_hit'),('positive_eligible','positive_total'),('negative_eligible','negative_total'),('predicted_on_directed_negative','negative_included'),('unknown_predicted','unknown_predicted')]: assert row[key]==stored[old]
        didactic.append(row); dp[f'{stage}_{product}']=pred
    dp[f'{stage}_logits']=d['logits'];dp['labels']=d['labels'];dp['valid']=d['valid']
updates=[json.loads(l) for l in source(V2/'resultados/FT_P01_UPDATES.jsonl').read_text().splitlines()]
assert [r['update'] for r in updates]==list(range(1,11))
assert [r['loss_before_update'] for r in updates]==ft['loss_before_each_update']
differences=read(V2/'resultados/DIFERENCAS_PESOS.json')
ft_summary=dict(rows=didactic,optimizer_updates=10,training_forwards=10,evaluation_forwards=2,
                loss_before_each_update=ft['loss_before_each_update'],loss_after_update10=ft['loss_after_update10'],
                recomputed_loss_after_update10_float64=soft_loss(dp['depois_update10_logits'],dp['labels']),
                frozen_encoder_tensors=sum(x['name'].startswith('enc.') for x in differences),
                changed_tensors=sum(not x['equal'] for x in differences),
                unchanged_frozen_encoder=all(x['equal'] for x in differences if x['name'].startswith('enc.')),
                total_parameters=sum(p['numel'] for p in ft['parameters']),
                trainable_parameters=sum(p['numel'] for p in ft['parameters'] if p['trainable']),
                weights_claim='Reported by preserved tensor-comparison receipt; no checkpoints loaded in this audit.',
                independent_validation=False)

bank=read(BASE/'REFERENCIAS_V2/banco_comparavel_v1/BANCO_COMPARAVEL.json')
entries=read(BASE/'REFERENCIAS_V2/banco_comparavel_v1/ENTRADAS.json')
historical=read(BASE/'revisao_escopo_segmentacao_v1/execucao_b1b2_v1/RESULTADOS.json')
splits={}; historic_rows=[]; curves={}; hist_summary={}
for split in ('TRAIN','VALIDATION_RETROSPECTIVE'):
    rs=[r for r in bank['records'] if r['split']==split]
    splits[split]=dict(n_units=len(rs),identities=sorted({r['identity'] for r in rs}),
                       records=[{k:r[k] for k in ('id','source','frame','identity','split','group','context')} for r in rs])
    for arm in ('B1','B2'):
        units=[r for r in entries['units'] if r['arm']==arm and r['split']==split]
        splits[split][f'{arm}_unique_sources']=sorted({(next(t['source'] for t in rs if t['id']==u['id']),i) for u in units for i in u['indices']})
for arm in ('B1','B2'):
    a=historical['arms'][arm];curves[arm]=a['curve']
    hist_summary[arm]=dict(selected_epoch=a['selected_epoch'],epochs=len(a['curve']),
                           train_forwards=9*len(a['curve']),validation_forwards=4*len(a['curve']),
                           evaluation_forwards=13,optimizer_updates=len(a['curve']))
    for unit in [u for u in entries['units'] if u['arm']==arm]:
        d=arrays(ROOT/unit['file']); y=d['y'][0,0];v=d['valid']
        p=BASE/f'MODELOS/SEGMENTATION_SCOPE_1/{arm}/predictions/{unit["id"]}.npz'
        z=arrays(p);np.testing.assert_array_equal(v,z['valid'])
        np.testing.assert_array_equal(z['prediction'],(z['logits']>=0)&v)
        m=metrics(z['prediction'],y,v)
        stored=next(r for r in a['rows'] if r['id']==unit['id'])
        assert m['positive_recovered']==stored['TP'] and m['predicted_on_directed_negative']==stored['FP']
        tp,fp=m['positive_recovered'],m['predicted_on_directed_negative'];fn=m['positive_eligible']-tp;tn=m['negative_eligible']-fp
        historic_rows.append(dict(arm=arm,id=unit['id'],split=unit['split'],identity=unit['identity'],group=unit['group'],
                                  TP=tp,FP=fp,FN=fn,TN=tn,Dice=2*tp/(2*tp+fp+fn),IoU=tp/(tp+fp+fn),
                                  known_support_loss=soft_loss(z['logits'],y),**m))
    for split in ('TRAIN','VALIDATION_RETROSPECTIVE'):
        rr=[r for r in historic_rows if r['arm']==arm and r['split']==split]
        tp,fp,fn=[sum(r[k] for r in rr) for k in ('TP','FP','FN')]
        identities=sorted({r['identity'] for r in rr})
        macro=float(np.mean([np.mean([r['Dice'] for r in rr if r['identity']==i]) for i in identities]))
        hist_summary[arm][split]=dict(conditional_Dice_macro_identity=macro,conditional_Dice_micro=2*tp/(2*tp+fp+fn),
                                     positive_recovery_micro=tp/(tp+fn),positive_eligible=tp+fn,negative_eligible=sum(r['negative_eligible'] for r in rr),
                                     known_support_loss_macro_identity=float(np.mean([np.mean([r['known_support_loss'] for r in rr if r['identity']==i]) for i in identities])))

split_audit=dict(fcs_reserve=[65,66,73,74],fcs_intervention=[82,83,91,92],
                 B2_reserve_sources=sorted({i['index'] for r in roles['records'] if r['frame'] in (65,66,73,74) for i in r['inputs']['B2']}),
                 B2_intervention_sources=sorted({i['index'] for r in roles['records'] if r['frame'] in (82,83,91,92) for i in r['inputs']['B2']}),
                 historical_results_already_known=roles['historical_results_already_known'],independent_test=roles['independent_test'],
                 historical_splits=splits)
split_audit['B2_source_overlap_between_roles']=sorted(set(split_audit['B2_reserve_sources'])&set(split_audit['B2_intervention_sources']))
assert not split_audit['B2_source_overlap_between_roles']
np.savez_compressed(OUT/'fcs_masks_labels_portable.npz',**packed)
np.savez_compressed(OUT/'didactic_saved_arrays_portable.npz',**dp)
save('FCS_RECONTAGEM.json',dict(rows=rows,summary=summary,decisions=decisions,references=references,budget=budget,
                              totals={k:sum(b[k] for b in budget) for k in ('updates','training_forwards','evaluation_forwards')}))
save('DIDATICO_RECONTAGEM.json',ft_summary)
save('SPLITS_AUDITADOS.json',split_audit)
save('HISTORICO_B1_B2_RECONTAGEM.json',dict(summary=hist_summary,rows=historic_rows))
save('CURVAS_REAIS.json',dict(historical_B1_B2=curves,didactic_updates=updates,
                            didactic_final_loss=ft['loss_after_update10'],
                            fcs_per_unit_training_events=fcs_curves,
                            warning='No FCS per-update validation curve exists: only final fixed-budget reserve evaluation.'))
for p in [BASE/'src/core.py',BASE/'src/nominal.py',BASE/'src/segmentation.py',BASE/'src/segmentation_metrics.py',V2/'codigo_original/aula_v1.py',EX/'config/PLANO_EXECUCAO.json']:
    source(p)
save('FONTES_INSPECIONADAS.json',dict(files=sources,status='Direct bytes/JSON/array inspection; historical execution remains evidenced by logs, not rerun.',
                                   sources_unchanged=all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in sources.items()),
                                   neural_forwards_this_audit=0,optimizer_updates_this_audit=0,checkpoints_loaded_this_audit=0))
print(json.dumps(dict(decisions=decisions,didactic_rows=didactic,historical=hist_summary,sources=len(sources)),indent=2))
