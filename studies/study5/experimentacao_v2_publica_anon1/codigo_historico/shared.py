"""One native-grid preparation policy. Labels are never an inference argument."""
from base import *
def window_for(box,size):
 x0,y0,x1,y1=box;x=int(np.floor((x0+x1-size)/2));y=int(np.floor((y0+y1-size)/2));return [x,y,x+size,y+size]
def reflected(indices,n):
 if n<2:return np.zeros_like(indices)
 q=indices%(2*n-2);return np.where(q<n,q,2*n-2-q)
def extract(a,context,fill=None):
 x0,y0,x1,y1=map(int,context);h,w=a.shape[:2];yy,xx=np.mgrid[y0:y1,x0:x1];inside=(xx>=0)&(xx<w)&(yy>=0)&(yy<h)
 if fill is None:return a[reflected(yy,h),reflected(xx,w)].copy(),inside
 out=np.full(inside.shape,fill,dtype=a.dtype);out[inside]=a[yy[inside],xx[inside]];return out,inside

def prepare_input(image,validity,positive_points,negative_points,context,spec=None):
 image=np.asarray(image);validity=np.asarray(validity,bool)
 if image.ndim!=2 or image.shape!=validity.shape:raise ValueError('image/validity shape')
 if len(context)!=4 or any(int(v)!=v for v in context):raise ValueError('integer context')
 x0,y0,x1,y1=map(int,context)
 if x1<=x0 or y1<=y0:raise ValueError('empty context')
 intensity,inside=extract(image,context);valid,_=extract(validity,context,False);valid&=inside
 yy,xx=np.mgrid[y0:y1,x0:x1]
 def dist(points,required):
  if not points:
   if required:raise ValueError('positive prompt required')
   return np.ones(xx.shape,np.float32)
  p=np.asarray(points,float)
  if p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all():raise ValueError('invalid prompt')
  if required and ((p[:,0]<x0).any() or (p[:,0]>=x1).any() or (p[:,1]<y0).any() or (p[:,1]>=y1).any()):raise ValueError('positive outside context')
  if (p[:,0]<0).any() or (p[:,0]>=image.shape[1]).any() or (p[:,1]<0).any() or (p[:,1]>=image.shape[0]).any():raise ValueError('prompt outside native')
  d=np.full(xx.shape,np.inf)
  for x,y in p:d=np.minimum(d,np.hypot(xx-x,yy-y))
  return np.minimum(d/64,1).astype(np.float32)
 tensor=np.stack([intensity.astype(np.float32)/np.float32(127.5)-np.float32(1),dist(positive_points,True),dist(negative_points,False)])
 metadata={'context':list(context),'shape':list(tensor.shape),'dtype':str(tensor.dtype),'channel_ranges':[[float(c.min()),float(c.max())] for c in tensor],'tensor_sha256':arrsha(tensor),'valid_pixels':int(valid.sum()),'padding_pixels':int((~inside).sum()),'normalization':'channel0/127.5-1; native distances/64 saturated; no per-frame normalization','origin':[x0,y0],'positive_native':positive_points,'negative_native':negative_points,'outside_window':'UNEXAMINED','padding':'native reflection; invalid support'}
 return tensor,valid,metadata

def supervision(labels,valid,context):
 y,_=extract(labels,context,-1);y[~valid]=-1;return y

def restore(local,context,shape):
 x0,y0,x1,y1=context;out=np.zeros(shape,local.dtype);examined=np.zeros(shape,bool);a,b=max(0,x0),max(0,y0);c,d=min(shape[1],x1),min(shape[0],y1)
 if a<c and b<d:out[b:d,a:c]=local[b-y0:d-y0,a-x0:c-x0];examined[b:d,a:c]=True
 return out,examined

def balanced(z,y):
 pos=y==1;neg=y==0
 a=float(np.logaddexp(0,-z[pos]).mean()) if pos.any() else None;b=float(np.logaddexp(0,z[neg]).mean()) if neg.any() else None
 return {'positive_bce':a,'negative_bce':b,'balanced_bce':None if a is None or b is None else (a+b)/2,'positive_pixels':int(pos.sum()),'negative_pixels':int(neg.sum()),'status':'COMPLETE' if a is not None and b is not None else 'MISSING_CLASS_TERM'}

def select_score(rows):
 groups={}
 for r in rows:
  if r['balanced_bce'] is None:raise ValueError('missing validation class term')
  groups.setdefault(r['identity'],[]).append(r['balanced_bce'])
 return float(np.mean([np.mean(v) for v in groups.values()]))

def observation(mask,valid,context,shape):
 if not mask.any():return 'LOST'
 yy,xx=np.nonzero(mask);x=xx+context[0];y=yy+context[1]
 if (x<=1).any() or (y<=1).any() or (x>=shape[1]-2).any() or (y>=shape[0]-2).any():return 'FIELD_CENSORED'
 if (mask&~valid).any():return 'MASK_CENSORED'
 if (xx==0).any() or (yy==0).any() or (xx==mask.shape[1]-1).any() or (yy==mask.shape[0]-1).any():return 'CROP_CENSORED'
 return 'OBSERVED'
def forward_kind(forward,nonempty):return 'NOT_INFERRED_PREDECESSOR_LOST' if not forward else 'FORWARD_NONEMPTY' if nonempty else 'FORWARD_EMPTY'
def follow_prompt(mask,context,valid=None):
 if valid is not None:mask=mask&valid
 if not mask.any():return None
 d=cv2.distanceTransform(mask.astype('uint8'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE);y,x=np.unravel_index(np.argmax(d),mask.shape);return [int(x+context[0]),int(y+context[1])]
def evaluate(model,tensor):
 model.eval()
 with torch.no_grad():return model(torch.from_numpy(tensor[None]))[0,0].cpu().numpy()
def selected(z,p,context,previous=None):
 return seed_instance(z>0,[p[0]-context[0],p[1]-context[1]]) if previous is None else follow_instance(z>0,previous)
def reference_samples():
 rows=read(HIST/'referencias/OBJECT_REFERENCE.json')['records'];contexts=read(OUT/'CONTRATO_ENTRADAS.json')['reference_contexts'];items=[]
 for r in rows:
  v=loadnp(HIST/r['file']);assert sha(HIST/r['file'])==r['sha256'];a,_=frame(r['source'],r['frame']);valid=valid_for(r['source']);box=r['box'];full=np.full(valid.shape,-1,np.int8);other=np.zeros(valid.shape,bool);x0,y0,x1,y1=box;h=min(y1,valid.shape[0])-y0;w=min(x1,valid.shape[1])-x0;full[y0:y0+h,x0:x0+w]=v['labels'][:h,:w];other[y0:y0+h,x0:x0+w]=v['other'][:h,:w]
  pos=[[x+box[0],y+box[1]] for x,y in r['positive_local']];neg=[[x+box[0],y+box[1]] for x,y in r['negative_local']];context=contexts[r['identity']]['window'];x,s,meta=prepare_input(a[:,:,0],valid,pos,neg,context);y=supervision(full,s,context);o,_=extract(other,context,False)
  items.append({'record':r,'x':x,'y':y,'valid':s,'other':o,'meta':meta,'context':context,'positive':pos,'negative':neg})
 return items
