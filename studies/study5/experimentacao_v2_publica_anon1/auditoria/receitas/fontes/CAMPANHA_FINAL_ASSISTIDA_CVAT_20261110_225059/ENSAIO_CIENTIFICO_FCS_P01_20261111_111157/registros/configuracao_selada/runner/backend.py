"""Future scientific backend. Never imported by preflight. No legacy entrypoint calls."""
import io,json,os,random
import numpy as np,torch
from PIL import Image
from .source_snapshot import Model,balanced_loss,prepare,supervision
from .numeric import fresh_pair,state_digest,seed_all,tensor_state_digest,validate_arrays,select_component,count_outcomes,validate_parent,component_observability
from .contract import require,read_verified,run_branch,assess,RFRAMES,IFRAMES,digest

class Store:
 def __init__(self,workspace,pins,roles,arm):
  self.workspace=workspace;self.pins=pins;self.arm=arm;self.channels=3 if arm=='B1' else 7
  self.base={r['id']:r for r in roles['base_train_units']};self.local={r['id']:r for r in roles['records']};self.cache={}
 def npz(self,name):
  with np.load(io.BytesIO(read_verified(self.workspace,name,self.pins)),allow_pickle=False) as d:return {k:d[k].copy() for k in d.files}
 def train_unit(self,uid,branch):
  require(uid in self.base or (branch=='S' and uid in self.local and self.local[uid]['frame'] in IFRAMES),'training role violation')
  key=('train',uid)
  if key not in self.cache:
   if uid in self.base:
    inp=next(i for i in self.base[uid]['prepared_inputs'] if i['arm']==self.arm);d=self.npz(inp['file']);x,y,v=d['x'],d['y'],d['valid']
    require(d['indices'].tolist()==inp['indices'],'base indices')
   else:x,y,v=self.local_unit(uid,False)
   validate_arrays(x,y,v,self.channels);self.cache[key]=(torch.from_numpy(x.copy()),torch.from_numpy(y.astype(np.float32,copy=True)))
  return self.cache[key]
 def local_unit(self,uid,for_evaluation):
  r=self.local[uid];require(r['frame'] in (RFRAMES if for_evaluation else IFRAMES),'local role violation')
  d=self.npz(r['reference_path']);labels,valid=d['labels'],d['valid']
  require(labels.shape==valid.shape==(1012,1278) and valid.dtype==bool,'native reference')
  require(np.isin(labels,[-1,0,1]).all() and (labels[~valid]==-1).all(),'native unknown/validity')
  require(int((labels==1).sum())==r['positive_documented'] and int((labels==0).sum())==r['negative_directed_documented'],'reference count mismatch')
  images=[]
  for inp in r['inputs'][self.arm]:
   with Image.open(io.BytesIO(read_verified(self.workspace,inp['png_path'],self.pins))) as image:
    require(image.size==(1278,1012),'native frame shape');images.append(np.array(image.convert('RGB'))[:,:,0])
  x,v=prepare(images,valid,r['positive_prompt_frozen'],r['negative_prompts_frozen'],r['context']);y=supervision(labels,v,r['context'])
  require(int((y==1).sum())==r['positive_documented'] and int((y==0).sum())==r['negative_directed_documented'],'known support outside crop')
  x=x[None].astype(np.float32);yy=y[None,None].astype(np.float32);validate_arrays(x,yy,v,self.channels)
  return x,yy,v

class TorchBackend:
 def __init__(self,pair,store,branch,out,pins):
  self.model,self.optimizer,self.initial_rng=pair;self.store=store;self.branch=branch;self.out=out;self.pins=pins;self.updates=0;self.train_calls=0;self.eval_calls=0;self.final=False
  out.mkdir();self.initial=state_digest(self.model,self.optimizer)
  self.log('INITIAL',model_optimizer_digest=self.initial,rng=self.initial_rng)
 def log(self,event,**data):
  with (self.out/'EVENTOS.jsonl').open('a') as f:f.write(json.dumps({'event':event,'update':self.updates,**data},sort_keys=True)+'\n');f.flush();os.fsync(f.fileno())
 def zero_grad(self):
  require(not self.final and self.updates<20,'train budget exhausted');self.model.train();self.optimizer.zero_grad(set_to_none=True)
 def backward(self,uid,weight):
  x,y=self.store.train_unit(uid,self.branch);loss=balanced_loss(self.model(x),y);require(bool(torch.isfinite(loss)),'nonfinite loss');(weight*loss).backward();self.train_calls+=1;self.log('TRAIN_COMMITTED',unit=uid,weight=weight,loss=float(loss.detach()))
 def step(self):
  require(self.train_calls==(self.updates+1)*13,'presentation budget mismatch')
  require(all(p.grad is None or bool(torch.isfinite(p.grad).all()) for p in self.model.parameters()),'nonfinite gradient');self.optimizer.step();self.updates+=1;self.log('STEP_COMMITTED')
 def save_final(self,update):
  require(update==self.updates==20 and self.train_calls==260 and not self.final,'fixed final checkpoint requires update20')
  checkpoint={'model':self.model.state_dict(),'optimizer':self.optimizer.state_dict(),'update':20,'selection':'FIXED_FINAL_NO_RESERVE_SELECTION','initial_digest':self.initial,'semantic_model_digest':tensor_state_digest(self.model.state_dict()),'pins':self.pins,'rng_torch':torch.get_rng_state(),'rng_numpy':repr(np.random.get_state()),'rng_python':repr(random.getstate())}
  torch.save(checkpoint,self.out/'final_update20.pt');self.final=True;self.log('FINAL_SAVED',sha256=digest((self.out/'final_update20.pt').read_bytes()))
 def evaluate(self,uid):
  require(self.final and self.eval_calls<4,'reserve may be evaluated only after final checkpoint');r=self.store.local[uid]
  x,y,v=self.store.local_unit(uid,True);self.model.eval()
  with torch.inference_mode():logits=self.model(torch.from_numpy(x))[0,0].numpy().copy()
  require(logits.shape==v.shape and np.isfinite(logits).all(),'invalid logits');raw=logits>=0
  px,py=r['positive_prompt_frozen'][0];x0,y0,_,_=r['context'];selected_before_valid=select_component(raw,[px-x0,py-y0]);observability=component_observability(selected_before_valid,v);selected=selected_before_valid&v;raw=raw&v
  np.savez_compressed(self.out/f"PRED_{r['frame']}.npz",logits=logits,raw=raw,selected=selected,valid=v,context=np.array(r['context']),metadata=json.dumps({'scope':'STUDY5_FCS_LOCAL_1','arm':self.store.arm,'branch':self.branch,'frame':r['frame'],'checkpoint_sha256':digest((self.out/'final_update20.pt').read_bytes()),'indices':[i['index'] for i in r['inputs'][self.store.arm]],'positive':r['positive_prompt_frozen'],'negative':r['negative_prompts_frozen']}))
  rows=[dict(count_outcomes(r['frame'],p,pred,y[0,0],v),positive_uncovered=0,negative_uncovered=0,positive_invalid=0,common_valid_pixels=int(v.sum()),outside_window='UNEXAMINED',**(observability if p=='selected' else {})) for p,pred in [('raw',raw),('selected',selected)]];self.eval_calls+=1;self.log('RESERVE_COMMITTED',unit=uid);return rows

def execute(root,workspace,plan,roles,grid,pins,authorization_pins,utility,out):
 torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 results={};allrows=[];initials={}
 for arm in ['B1','B2']:
  parent=plan['parent_checkpoints'][arm]
  # Restricted tensor deserializer, after ALL gates; no unsafe fallback.
  payload=torch.load(io.BytesIO(read_verified(workspace,parent['path'],pins)),map_location='cpu',weights_only=True)
  validate_parent(payload,plan['parent_fingerprints'][arm])
  pairs=fresh_pair(lambda:Model(3 if arm=='B1' else 7),payload);del payload
  initials[arm]=[state_digest(*pair[:2]) for pair in pairs];require(initials[arm][0]==initials[arm][1],'C/S initial equality')
  store=Store(workspace,pins,roles,arm);branches={}
  for branch,pair in zip(['C','S'],pairs):
   seed_all();backend=TorchBackend(pair,store,branch,out/f'{arm}_{branch}',authorization_pins)
   # Reset identically before each branch; constructor consumes no trial RNG.
   seed_all();require(pair[2]==__import__('runner.numeric',fromlist=['rng_digest']).rng_digest(),'initial RNG consistency')
   rows=[row for batch in run_branch(backend,grid,branch,[f'P01_ESPACIAL_{f}' for f in RFRAMES]) for row in batch]
   require((backend.updates,backend.train_calls,backend.eval_calls)==(20,260,4),'final budget')
   branches[branch]=rows;allrows.extend([dict(r,arm=arm,branch=branch) for r in rows])
  frozen=json.loads(read_verified(workspace,plan['frozen_metrics_path'],pins));f=[r for r in frozen if r['model']==arm and r['frame'] in RFRAMES]
  results[arm]=assess(branches['S'],branches['C'],f,utility['minimum_gain_raw_macro'])
 (out/'RESULTADOS.json').write_text(json.dumps({'scope':'STUDY5_FCS_LOCAL_1','initial_equality':initials,'outcomes':results,'rows':allrows,'SAM':'historical contextual comparator, unchanged; see pinned manifest','SAM_contextual_historical_rows':[r for r in frozen if r['model']=='SAM2_1_TINY'],'state':'DEPENDENCIA_EXPERIMENTAL_EXPLICITA'},indent=2)+'\n')
 return results
