"""Numerical adapters, imported only after gates or by explicit synthetic tests."""
import copy,hashlib,json,random
import numpy as np,torch,cv2
from .contract import require

def tensor_state_digest(state):
 h=hashlib.sha256()
 for name,t in sorted(state.items()):
  h.update(name.encode());h.update(str(t.dtype).encode());h.update(str(tuple(t.shape)).encode());h.update(t.detach().cpu().contiguous().numpy().tobytes())
 return h.hexdigest()
def state_digest(model,optimizer):
 # Initial optimizer state must be empty; later state separately persisted in checkpoint.
 return hashlib.sha256((tensor_state_digest(model.state_dict())+repr(optimizer.state_dict())).encode()).hexdigest()
def seed_all():
 torch.manual_seed(17);np.random.seed(17);random.seed(17)
def rng_digest():
 return hashlib.sha256(torch.get_rng_state().numpy().tobytes()+repr(np.random.get_state()).encode()+repr(random.getstate()).encode()).hexdigest()
def fresh_pair(factory,parent):
 pairs=[]
 for _ in range(2):
  seed_all();model=factory();model.load_state_dict(copy.deepcopy(parent),strict=True)
  optimizer=torch.optim.AdamW(model.parameters(),lr=.0003,weight_decay=.0001,betas=(.9,.999),eps=1e-8)
  seed_all();pairs.append((model,optimizer,rng_digest()))
 require(state_digest(*pairs[0][:2])==state_digest(*pairs[1][:2]) and pairs[0][2]==pairs[1][2],'C/S initial state mismatch')
 require(all(a.data_ptr()!=b.data_ptr() for a,b in zip(pairs[0][0].parameters(),pairs[1][0].parameters())),'C/S memory alias')
 return pairs

def validate_arrays(x,y,v,channels,side=488):
 require(x.shape==(1,channels,side,side) and y.shape==(1,1,side,side) and v.shape==(side,side),'tensor shape')
 require(x.dtype==np.float32 and v.dtype==bool and np.isfinite(x).all() and np.isfinite(y).all(),'tensor dtype/nonfinite')
 require(np.isin(y,[-1,0,1]).all() and (y.reshape(side,side)[~v]==-1).all(),'label/validity violation')
 require((y>=0).any(),'empty known support')
def select_component(raw,seed):
 x,y=map(int,seed);out=np.zeros_like(raw,dtype=bool)
 if not (0<=y<raw.shape[0] and 0<=x<raw.shape[1]) or not raw[y,x]:return out
 _,labels=cv2.connectedComponents(raw.astype(np.uint8),connectivity=8);return labels==labels[y,x]
def count_outcomes(frame,product,pred,y,valid):
 require(pred.shape==y.shape==valid.shape and pred.dtype==bool and valid.dtype==bool,'metric shape/dtype')
 require(np.isin(y,[-1,0,1]).all() and (y[~valid]==-1).all(),'metric labels/validity')
 pos=(y==1)&valid;neg=(y==0)&valid;p=int(pos.sum());n=int(neg.sum());hit=int((pred&pos).sum());fp=int((pred&neg).sum())
 return {'frame':frame,'product':product,'positive_eligible':p,'positive_recovered':hit,'negative_eligible':n,'predicted_on_directed_negative':fp,'positive_recovery':hit/p if p else None,'directed_negative_fraction':fp/n if n else None,'unknown_predicted':int((pred&(y<0)&valid).sum())}

def legacy_digest(state):
 h=hashlib.sha256()
 for name,tensor in sorted(state.items()):
  require(isinstance(tensor,torch.Tensor) and bool(torch.isfinite(tensor).all()),'invalid parent tensor')
  a=tensor.detach().cpu().contiguous().numpy();h.update(json.dumps([name,str(a.dtype),list(a.shape)]).encode());h.update(a.tobytes())
 return h.hexdigest()
def validate_parent(state,fingerprint):
 require(isinstance(state,dict),'parent state_dict required')
 binding=getattr(state,'_metadata',{}).get('',{}).get('study5_segmentation',{})
 require(binding.get('role')=='SELECTED_BEST' and binding.get('fingerprint')==fingerprint and binding.get('weights_sha256')==legacy_digest(state),'parent provenance/semantic digest mismatch')


def component_observability(component,valid):
 touches=bool(component[0].any() or component[-1].any() or component[:,0].any() or component[:,-1].any())
 invalid=bool((component&~valid).any());censored=touches or invalid
 return {'component_censored':censored,'component_invalid_overlap':invalid,'component_touches_context_edge':touches,'component_state':'CENSORED' if censored else ('OBSERVED' if component.any() else 'SEED_BACKGROUND')}
