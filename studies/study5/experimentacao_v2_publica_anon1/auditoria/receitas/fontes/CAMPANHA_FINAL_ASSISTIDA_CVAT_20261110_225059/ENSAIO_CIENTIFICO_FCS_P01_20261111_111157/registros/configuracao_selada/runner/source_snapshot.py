"""Definições puras copiadas por AST; sem importar runners, gates ou caches históricos.
Só será importado em execução científica após gates ou por testes sintéticos declarados.
"""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import hashlib
arrsha=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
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

def prepare(images,valid,positive,negative,context):
 if len(images) not in (1,5):raise ValueError('one or five images required')
 center=images[len(images)//2];base,valid,meta=prepare_input(center,valid,positive,negative,context)
 if any(a.shape!=center.shape for a in images):raise ValueError('temporal native grid differs')
 intensities=[extract(a,context)[0].astype(np.float32)/np.float32(127.5)-np.float32(1) for a in images]
 return np.stack([*intensities,base[1],base[2]]),valid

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
