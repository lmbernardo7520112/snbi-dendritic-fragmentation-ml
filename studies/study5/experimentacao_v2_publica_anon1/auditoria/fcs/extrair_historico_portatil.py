"""Extract existing historical arrays. No model imports or neural execution."""
from pathlib import Path
import json, hashlib
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
BASE=ROOT/'experimento_integrado/fechamento_cientifico_v2'
entries_path=BASE/'REFERENCIAS_V2/banco_comparavel_v1/ENTRADAS.json'
entries=json.loads(entries_path.read_text())['units']
bank_path=BASE/'REFERENCIAS_V2/banco_comparavel_v1/BANCO_COMPARAVEL.json'
bank=json.loads(bank_path.read_text())['records']
prior=json.loads((OUT/'HISTORICO_B1_B2_RECONTAGEM.json').read_text())['rows']
sources={};packed={};index=[];examples={}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    sources[str(path.relative_to(ROOT))]=sha(path)
    with np.load(path,allow_pickle=False) as z:return {k:z[k].copy() for k in z.files}

for arm in ('B1','B2'):
    units=[u for u in entries if u['arm']==arm]
    assert len(units)==13
    for number,u in enumerate(units):
        prefix=f'{arm}_{number:02d}'
        input_path=ROOT/u['file']
        pred_path=BASE/f'MODELOS/SEGMENTATION_SCOPE_1/{arm}/predictions/{u["id"]}.npz'
        d=load(input_path);z=load(pred_path)
        y=d['y'][0,0].astype(np.int8);v=d['valid'];raw=z['prediction']
        np.testing.assert_array_equal(v,z['valid'])
        np.testing.assert_array_equal(raw,(z['logits']>=0)&v)
        for key,value in [('raw',raw),('labels',y),('valid',v),('context',d['context']),('indices',d['indices'])]:packed[f'{prefix}_{key}']=value
        b=next(r for r in bank if r['id']==u['id'])
        row={k:u[k] for k in ('id','arm','split','identity','group','indices')}
        row.update(prefix=prefix,source=b['source'],frame=b['frame'],context=d['context'].tolist(),
                   input_path=u['file'],prediction_path=str(pred_path.relative_to(ROOT)),
                   input_sha256=sha(input_path),prediction_sha256=sha(pred_path),
                   array_keys={k:f'{prefix}_{k}' for k in ('raw','labels','valid','context','indices')},
                   fingerprint=str(z['fingerprint'].item()),checkpoint_sha256=str(z['checkpoint_sha256'].item()),
                   unit_id=str(z['unit_id'].item()),input_shape=list(d['x'].shape),
                   reference_semantics=b['reference_semantics'],reference_author=b['reference_author'],
                   historical_exposure=b.get('historical_exposure'))
        index.append(row)
        if u['id'].startswith('C01_ESM1_68_'):
            key=f'{arm}_C01_68_input'
            packed[key]=d['x']
            examples[arm]=dict(array_key=key,input_shape=list(d['x'].shape),row_prefix=prefix,
                               id=u['id'],context=d['context'].tolist(),indices=d['indices'].tolist(),
                               input_path=u['file'],input_sha256=sha(input_path),
                               channel_order=([f'I({i})/127.5-1' for i in d['indices']]+['D_positive/64 clipped [0,1]','D_negative/64 clipped [0,1]']),
                               prompt_from_historical_reference=True,
                               semantics='Actual prepared tensor used in historical C01/68 faint membership task; not a new forward.')

target=OUT/'historical_b1b2_portable.npz'
np.savez_compressed(target,**packed)
verified=[]
with np.load(target,allow_pickle=False) as z:
    for r in index:
        keys=r['array_keys'];raw=z[keys['raw']];y=z[keys['labels']];v=z[keys['valid']]
        ref=next(p for p in prior if p['arm']==r['arm'] and p['id']==r['id'])
        checks=dict(TP=int((raw&(y==1)&v).sum()),FP=int((raw&(y==0)&v).sum()),
                    FN=int((~raw&(y==1)&v).sum()),TN=int((~raw&(y==0)&v).sum()),
                    unknown_predicted=int((raw&(y<0)&v).sum()))
        assert all(checks[k]==ref[k] for k in checks)
        assert raw.dtype==v.dtype==bool and y.dtype==np.int8 and raw.shape==y.shape==v.shape==(488,488)
        np.testing.assert_array_equal(z[keys['context']],r['context'])
        np.testing.assert_array_equal(z[keys['indices']],r['indices'])
        verified.append(dict(arm=r['arm'],id=r['id'],**checks))
    for arm,example in examples.items():
        with np.load(ROOT/example['input_path'],allow_pickle=False) as original:
            np.testing.assert_array_equal(z[example['array_key']],original['x'])

sources[str(entries_path.relative_to(ROOT))]=sha(entries_path)
sources[str(bank_path.relative_to(ROOT))]=sha(bank_path)
receipt=dict(schema='STUDY5_EXISTING_HISTORICAL_ARRAY_EXTRACTION_1',
             artifact=target.name,artifact_sha256=sha(target),artifact_size_bytes=target.stat().st_size,
             records=index,input_examples=examples,array_keys=list(packed),
             rows_verified_after_reopening=verified,sources=sources,
             sources_unchanged=all(sha(ROOT/p)==h for p,h in sources.items()),
             neural_forwards=0,optimizer_updates=0,
             note='Exact existing boolean prediction masks, aligned int8 labels and validity. Logits omitted; no new inference. Native contexts retained for coordinate mapping.')
(OUT/'HISTORICO_ARRAY_INDEX.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(artifact=str(target),size_bytes=target.stat().st_size,
                     records=len(index),examples=examples,array_keys=list(packed)),indent=2))
