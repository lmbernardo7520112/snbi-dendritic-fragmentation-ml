"""All arrays native H,W,2 (dx right,dy down); centers are zero based."""
import numpy as np
from scipy.ndimage import map_coordinates,zoom,gaussian_filter,uniform_filter

def native_points(points,origin):return np.asarray(points,dtype=float)+np.asarray(origin)
def resize_vectors(flow,shape):
 h,w=flow.shape[:2]; nh,nw=shape
 y=(np.arange(nh)+.5)*h/nh-.5;x=(np.arange(nw)+.5)*w/nw-.5
 yy,xx=np.meshgrid(y,x,indexing='ij')
 out=np.stack([map_coordinates(flow[...,k],[yy,xx],order=1,mode='nearest') for k in range(2)],-1)
 return out*np.array([nw/w,nh/h])
def pad_valid(image,valid):
 h,w=image.shape[:2]; pb=(-h)%8;pr=(-w)%8
 pads=((0,pb),(0,pr))+(((0,0),) if image.ndim==3 else ())
 return np.pad(image,pads,mode='edge'),np.pad(valid,((0,pb),(0,pr)),constant_values=False)
def sample_destination(array,flow):
 y,x=np.indices(flow.shape[:2]);coords=[y+flow[...,1],x+flow[...,0]]
 if array.ndim==2:return map_coordinates(array.astype(float),coords,order=1,mode='constant',cval=np.nan)
 return np.stack([map_coordinates(array[...,i],coords,order=1,mode='constant',cval=np.nan) for i in range(array.shape[-1])],-1)
def diagnostics(a,b,f,back,va,vb,fb_limit=1.,texture_limit=1e-6,texture_sigma=1,texture_window=5):
 dest=sample_destination(vb.astype(float),f);bb=sample_destination(back,f)
 support=va&(dest>=1-1e-7)&np.isfinite(f).all(-1)&np.isfinite(bb).all(-1)
 fb=np.linalg.norm(f+bb,axis=-1);photo=np.abs(a-sample_destination(b,f))
 sm=gaussian_filter(a,texture_sigma);gy,gx=np.gradient(sm);xx=uniform_filter(gx*gx,texture_window);yy=uniform_filter(gy*gy,texture_window);xy=uniform_filter(gx*gy,texture_window)
 texture=.5*(xx+yy-np.sqrt((xx-yy)**2+4*xy**2))
 fb[~support]=np.nan;photo[~support]=np.nan
 accepted=support&(fb<=fb_limit)&(texture>=texture_limit)
 return dict(support=support,fb=fb,photometric=photo,texture=texture,accepted=accepted)
def epe(flow,truth,known):
 if truth is None or known is None:return None
 mask=known&np.isfinite(flow).all(-1)&np.isfinite(truth).all(-1)
 if not mask.any():return None
 v=np.linalg.norm(flow-truth,axis=-1)[mask]
 return dict(n=int(mask.sum()),mean=float(v.mean()),median=float(np.median(v)),p95=float(np.quantile(v,.95)))
def export_correspondence(local_xy,origin,frame,author,human_reviewed):
 return dict(native_frame=frame,native_xy=native_points(local_xy,origin).tolist(),cvat_frame=frame-64,unit='native_pixel',origin='center_zero_based',author=author,human_reviewed=human_reviewed,pixel_membership=None,material_identity=None)
