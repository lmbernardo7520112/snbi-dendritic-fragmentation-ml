"""V2 deterministic contracts and compact models. No historical module side effects."""
import ast,copy,hashlib
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
R=Path(__file__).resolve().parents[3]
# Reuse exact pure preparation functions without importing historical runners/caches.
p=R/'experimento_integrado/coerencia_treino_inferencia/src/shared.py'
tree=ast.parse(p.read_text());names={'window_for','reflected','extract','prepare_input','supervision','restore'}
ns={'np':np,'arrsha':lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(p),'exec'),ns)
extract=ns['extract'];supervision=ns['supervision']
def prepare(images,valid,positive,negative,context):
 if len(images) not in (1,5):raise ValueError('one or five images required')
 center=images[len(images)//2];base,valid,meta=ns['prepare_input'](center,valid,positive,negative,context)
 if any(a.shape!=center.shape for a in images):raise ValueError('temporal native grid differs')
 intensities=[extract(a,context)[0].astype(np.float32)/np.float32(127.5)-np.float32(1) for a in images]
 return np.stack([*intensities,base[1],base[2]]),valid

def temporal_indices(t,start,end,available):
 idx=list(range(t-2,t+3));return idx if all(start<=i<=end and i in available for i in idx) else None

def permit_prompt(record,split):
 if split!='TRAIN' and record.get('origin')!='INDEPENDENT_INITIALIZATION':raise ValueError('held labels cannot supply inference prompt')
 if record.get('point') is None:raise ValueError('missing initialization')

def balanced_loss(z,y):
 known=y>=0
 if not bool(known.any()):raise ValueError('no known label')
 terms=[]
 for cls in (0,1):
  k=y==cls
  if bool(k.any()):terms.append(F.binary_cross_entropy_with_logits(z[k],y[k].float()))
 zz=z[known];yy=y[known].float();pr=zz.sigmoid()
 return torch.stack(terms).mean()+1-(2*(pr*yy).sum()+1e-6)/(pr.sum()+yy.sum()+1e-6)

class Block(nn.Sequential):
 def __init__(self,a,b):super().__init__(nn.Conv2d(a,b,3,padding=1),nn.GroupNorm(4,b),nn.ReLU(),nn.Conv2d(b,b,3,padding=1),nn.GroupNorm(4,b),nn.ReLU())
class Model(nn.Module):
 def __init__(self,channels):
  super().__init__();self.enc=nn.ModuleList([Block(channels,16),Block(16,32),Block(32,64),Block(64,128)]);self.up=nn.ModuleList([nn.Conv2d(128,64,3,padding=1),nn.Conv2d(64,32,3,padding=1),nn.Conv2d(32,16,3,padding=1)]);self.dec=nn.ModuleList([Block(128,64),Block(64,32),Block(32,16)]);self.head=nn.Conv2d(16,1,1)
 def forward(self,x):
  skip=[]
  for k,e in enumerate(self.enc):
   x=e(x);skip.append(x)
   if k<3:x=F.max_pool2d(x,2)
  for u,d,s in zip(self.up,self.dec,reversed(skip[:-1])):x=d(torch.cat([u(F.interpolate(x,size=s.shape[-2:],mode='bilinear',align_corners=False)),s],1))
  return self.head(x)

def update_memory(memory,candidate,accepted):return copy.deepcopy(candidate if accepted else memory)

def events(rows):
 out=[]
 for k in range(2,len(rows)-1):
  a,b,c,d=rows[k-2:k+2]
  if [r['frame'] for r in [a,b,c,d]]!=list(range(a['frame'],a['frame']+4)):continue
  if not all(r['same_identity'] and not r['censored'] for r in [a,b,c,d]):continue
  if a['connected'] is True and b['connected'] is True and c['connected'] is False and d['connected'] is False:out.append({'interval':[b['frame'],c['frame']],'state':'SEPARADO_APARENTE','physical_detachment':False})
 return out

def score_events(pred,ref,reviewed):
 if not reviewed:return {'TP':None,'FP':None,'FN':None,'precision':None,'recall':None,'F1':None,'reason':'reference not reviewed; not a negative episode'}
 used=set();tp=0
 for p in pred:
  match=next((k for k,r in enumerate(ref) if k not in used and max(p['interval'][0],r['interval'][0])<=min(p['interval'][1],r['interval'][1])),None)
  if match is not None:used.add(match);tp+=1
 fp=len(pred)-tp;fn=len(ref)-tp;precision=tp/(tp+fp) if tp+fp else None;recall=tp/(tp+fn) if tp+fn else None
 return {'TP':tp,'FP':fp,'FN':fn,'precision':precision,'recall':recall,'F1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}

def nominal_gate(contract):
 required=['pertinent_faint_labels','events','body_motion','total_occupancy']
 absent=[k for k in required if contract.get('reference_ready',{}).get(k) is not True]
 if absent:raise ValueError('reference dependencies: '+','.join(absent))
 return True
