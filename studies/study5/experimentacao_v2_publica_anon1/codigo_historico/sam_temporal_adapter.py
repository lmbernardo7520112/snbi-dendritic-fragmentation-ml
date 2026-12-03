"""Official SAM2 video predictor, local lossless PNG loader adapter."""
from pathlib import Path
import os,json,time,hashlib,contextlib
import numpy as np
from PIL import Image
import torch
from contracts import sha,check_array,safe_relative,fingerprint as digest
ROOT=Path(__file__).resolve().parents[2];AREA=ROOT/'experimento_integrado'
for key,suffix in [('TMPDIR','tmp'),('HF_HOME','cache/hf'),('TORCH_HOME','cache/torch'),('XDG_CACHE_HOME','cache')]:os.environ[key]=str(AREA/'ambiente'/suffix)
def verified_native(path,record):
 path=Path(path)
 if path.is_symlink():raise ValueError('symlink native')
 if sha(path)!=record['png_sha256']:raise ValueError('PNG identity')
 with Image.open(path) as im:
  a=np.asarray(im).copy()
 return check_array(a,record)

class NativeSequence:
 def __init__(self,paths,size,records=None):self.paths=paths;self.size=size;self.records=records;self.last=(-1,None)
 def __len__(self):return len(self.paths)
 def __getitem__(self,i):
  if self.last[0]==i:return self.last[1]
  im=Image.fromarray(verified_native(self.paths[i],self.records[i])) if self.records is not None else Image.open(self.paths[i]).convert('RGB')
  a=np.asarray(im.resize((self.size,self.size),Image.Resampling.BILINEAR)).copy()
  t=torch.from_numpy(a).permute(2,0,1).float()/255
  t=(t-torch.tensor([.485,.456,.406])[:,None,None])/torch.tensor([.229,.224,.225])[:,None,None]
  self.last=(i,t);return t

def build():
 from sam2.build_sam import build_sam2_video_predictor
 torch.set_num_threads(4)
 return build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_t.yaml',str(AREA/'modelos/sam2.1_hiera_tiny.pt'),device='cpu',apply_postprocessing=False)

def initialize(model,records):
 import sam2.sam2_video_predictor as official
 paths=[safe_relative(ROOT,r['path']) for r in records];seq=NativeSequence(paths,model.image_size,records)
 def loader(**kwargs):return seq,records[0]['height'],records[0]['width']
 old=official.load_video_frames;official.load_video_frames=loader
 try:state=model.init_state(video_path='LOCAL_LOSSLESS_PNG_ADAPTER',offload_video_to_cpu=True,offload_state_to_cpu=True)
 finally:official.load_video_frames=old
 return state

def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def run(case_id,arm='A0',benchmark=False):
 case=next(c for c in json.loads((AREA/'config/SELECAO.json').read_text())['cases'] if c['id']==case_id)
 records=[r for r in json.loads((AREA/'dados/FRAMES.json').read_text())['frames'] if r['source_id']==case['acquisition'] and case['start']<=r['index_zero_based']<=case['end']]
 if benchmark:records=[r for r in records if case['anchor']<=r['index_zero_based']<=case['anchor']+2]
 name=('benchmark_' if benchmark else '')+case_id+'_'+arm;out=AREA/'execucoes'/name;out.mkdir(exist_ok=True)
 receipt=out/'receipt.json'
 corrections=json.loads((AREA/'config/CORRECOES_A1.json').read_text()).get(case_id,[]) if arm=='A1' else []
 for r in records:verified_native(safe_relative(ROOT,r['path']),r)
 inputs={'case':case,'arm':arm,'benchmark':benchmark,'config':json.loads((AREA/'config/SAM2.json').read_text()),'frames':records,'corrections':corrections,'checkpoint_sha256':sha(AREA/'modelos/sam2.1_hiera_tiny.pt'),'adapter_sha256':sha(Path(__file__))}
 fingerprint=digest(inputs)
 if receipt.exists():
  old=json.loads(receipt.read_text())
  compatible=old.get('fingerprint')==fingerprint
  legacy=old.get('input_contract') is None and arm=='A0' and old['fingerprint']==hashlib.sha256(json.dumps([case,arm,benchmark,inputs['config']],sort_keys=True).encode()).hexdigest()
  if old['status']=='COMPLETED' and (compatible or legacy):
   for r in old['outputs']:
    if sha(out/r['file'])!=r['sha256']:raise ValueError('saved prediction changed')
   if legacy:
    att=out/'retomada_verificada.json'
    if not att.exists():dump(att,{'status':'VERIFIED_REUSE_LEGACY','no_inference_repeated':True,'inputs_current':inputs,'legacy_receipt_sha256':sha(receipt),'limitation':'Original run lacked input fingerprint; native/model identity checked now against frozen manifests, not retroactively asserted.'})
   return old
  raise RuntimeError('Partial/incompatible inference: inspect checkpoint; do not overwrite')
 rec={'status':'STARTED','fingerprint':fingerprint,'input_contract':inputs,'case':case,'arm':arm,'benchmark':benchmark,'outputs':[],'corrections':[],'human_confirmation':None,'model':'SAM2.1 tiny official','code_commit':json.loads((AREA/'ambiente/sam2_commit.json').read_text())['commit']};dump(receipt,rec)
 start=time.monotonic();model=build();rec['parameter_count']=sum(x.numel() for x in model.parameters());rec['build_seconds']=time.monotonic()-start
 with torch.inference_mode():
  state=initialize(model,records);anchor=next(i for i,r in enumerate(records) if r['index_zero_based']==case['anchor'])
  model.add_new_points_or_box(state,anchor,1,points=np.array(case['points'],np.float32),labels=np.array(case['labels'],np.int32),box=np.array(case['box'],np.float32))
  if arm=='A1':
   cfg=json.loads((AREA/'config/CORRECOES_A1.json').read_text());corrections=cfg.get(case_id,[])
   for c in corrections:
    k=next(i for i,r in enumerate(records) if r['index_zero_based']==c['index']);model.add_new_points_or_box(state,k,1,points=np.array(c['points'],np.float32),labels=np.array(c['labels'],np.int32),box=np.array(c['box'],np.float32) if c.get('box') else None);rec['corrections'].append(c)
  seen=set()
  for reverse in ([False] if benchmark else [False,True]):
   for k,ids,logits in model.propagate_in_video(state,start_frame_idx=anchor,reverse=reverse):
    if k in seen:continue
    seen.add(k);arr=logits[0,0].cpu().numpy();fn=f"{records[k]['index_zero_based']:04d}.npz";q=out/fn
    assert arr.shape==(records[k]['height'],records[k]['width']);np.savez_compressed(q,logits=arr,mask=arr>0)
    rec['outputs'].append({'index':records[k]['index_zero_based'],'file':fn,'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'mask_pixels':int((arr>0).sum()),'elapsed_seconds':time.monotonic()-start});dump(receipt,rec)
    print(name,records[k]['index_zero_based'],int((arr>0).sum()),round(time.monotonic()-start,2),flush=True)
   # A durable state per completed direction, not a second fit or model update.
   torch.save(state,out/f'state_{"reverse" if reverse else "forward"}.pt')
 rec.update(status='COMPLETED',wall_seconds=time.monotonic()-start,frames=len(seen));dump(receipt,rec)
 with (AREA/'EXECUCOES.jsonl').open('a') as f:f.write(json.dumps({'unit':name,'status':'COMPLETED','frames':len(seen),'seconds':rec['wall_seconds']})+'\n')
 return rec
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('case');ap.add_argument('--arm',default='A0');ap.add_argument('--benchmark',action='store_true');args=ap.parse_args();run(args.case,args.arm,args.benchmark)
