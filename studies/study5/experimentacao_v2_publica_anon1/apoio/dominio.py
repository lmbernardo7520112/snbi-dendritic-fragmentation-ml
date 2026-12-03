"""Non-neural domain: native geometry, partial labels and reproducible arithmetic."""
from pathlib import Path
import numpy as np

def read_npz(path):
    path=Path(path)
    if not path.is_file():raise FileNotFoundError(f'Artefato preservado ausente: {path}. Restaure o pacote; nenhum modelo será executado.')
    with np.load(path,allow_pickle=False) as z:return {k:z[k].copy() for k in z.files}

def gray_equal_rgb(a):
    a=np.asarray(a)
    if a.ndim!=3 or a.shape[2]!=3 or not(np.array_equal(a[:,:,0],a[:,:,1]) and np.array_equal(a[:,:,1],a[:,:,2])):
        raise ValueError('Canais RGB diferentes ou formato não RGB; não extrair cinza silenciosamente.')
    return a[:,:,0].copy()

def signed_difference(later,earlier):
    if later.shape!=earlier.shape:raise ValueError('Native shape mismatch')
    return later.astype(np.int16)-earlier.astype(np.int16)

def _reflect(k,n):
    if n<2:return np.zeros_like(k)
    q=k%(2*n-2)
    return np.where(q<n,q,2*n-2-q)

def crop(a,box,fill=None,reflect=False):
    x0,y0,x1,y1=box
    if any(int(v)!=v for v in box) or x1<=x0 or y1<=y0:raise ValueError('Invalid halfopen native crop')
    h,w=a.shape[:2];yy,xx=np.mgrid[y0:y1,x0:x1];inside=(xx>=0)&(xx<w)&(yy>=0)&(yy<h)
    if reflect:return a[_reflect(yy,h),_reflect(xx,w)].copy(),inside
    out=np.full(inside.shape+a.shape[2:],fill if fill is not None else 0,dtype=a.dtype)
    out[inside]=a[yy[inside],xx[inside]]
    return out,inside

def counts(pred,labels,valid):
    p,y,v=np.asarray(pred),np.asarray(labels),np.asarray(valid)
    if p.dtype!=bool or v.dtype!=bool or not(p.shape==y.shape==v.shape):raise ValueError('Aligned boolean prediction/valid required')
    if not np.isin(y,[-1,0,1]).all() or ((y>=0)&~v).any():raise ValueError('Invalid or nonvalid known label')
    pos=(y==1)&v;neg=(y==0)&v;unknown=(y==-1)&v
    tp=int((p&pos).sum());fn=int((~p&pos).sum());fp=int((p&neg).sum());tn=int((~p&neg).sum())
    return {**metrics_from_confusion(tp,fp,fn,tn),
            'unknown_predicted':int((p&unknown).sum()),'unknown_total':int(unknown.sum()),
            'valid_pixels':int(v.sum()),'invalid_pixels':int((~v).sum()),
            'known_coverage':(tp+tn+fp+fn)/int(v.sum()) if v.any() else None,
            'global_metrics_eligible':False,'scope':'conditional_on_directed_known_valid_support'}

def metrics_from_confusion(tp,fp,fn,tn,include_terms=False):
    """Canonical ratios on directed known support; also supplies substitutions."""
    if any(not isinstance(v,(int,np.integer)) or v<0 for v in (tp,fp,fn,tn)):
        raise ValueError('Nonnegative integer confusion counts required')
    tp,fp,fn,tn=map(int,(tp,fp,fn,tn))
    terms={
        'positive_recovery':(tp,tp+fn,'TP / (TP + FN)',f'{tp} / ({tp} + {fn})'),
        'negative_fraction':(fp,fp+tn,'FP / (FP + TN)',f'{fp} / ({fp} + {tn})'),
        'conditional_dice':(2*tp,2*tp+fp+fn,'2TP / (2TP + FP + FN)',f'2×{tp} / (2×{tp} + {fp} + {fn})'),
        'conditional_iou':(tp,tp+fp+fn,'TP / (TP + FP + FN)',f'{tp} / ({tp} + {fp} + {fn})'),
        'conditional_precision':(tp,tp+fp,'TP / (TP + FP)',f'{tp} / ({tp} + {fp})'),
        'conditional_accuracy':(tp+tn,tp+tn+fp+fn,'(TP + TN) / conhecidos',f'({tp} + {tn}) / ({tp} + {tn} + {fp} + {fn})'),
    }
    traces={k:{'numerator':a,'denominator':b,'formula':formula,'substitution':text,'value':a/b if b else None}
            for k,(a,b,formula,text) in terms.items()}
    result={'TP':tp,'FP':fp,'FN':fn,'TN':tn,'positive_hit':tp,'positive_total':tp+fn,
            'negative_included':fp,'negative_total':fp+tn,**{k:v['value'] for k,v in traces.items()}}
    if include_terms:result['metric_terms']=traces
    return result

def grouped_macro(rows,key):
    """Equal occasions within identity, then identities within group, then groups."""
    if not rows:return None
    groups={}
    for r in rows:
        if r[key] is None:return None  # Never silently turn an absent metric into zero.
        groups.setdefault(r['group'],{}).setdefault(r['identity'],[]).append(r[key])
    return float(np.mean([np.mean([np.mean(v) for v in identities.values()]) for identities in groups.values()]))

def loss_breakdown(logits,labels,valid=None):
    """Canonical historical unit loss, with separately labelled didactic terms."""
    z=np.asarray(logits,dtype=np.float64);y=np.asarray(labels)
    if z.shape!=y.shape or not np.isfinite(z).all() or not np.isin(y,[-1,0,1]).all():raise ValueError('Loss arrays invalid')
    v=np.ones(y.shape,bool) if valid is None else np.asarray(valid)
    if v.shape!=y.shape or v.dtype!=bool:raise ValueError('Aligned boolean editorial validity required')
    known=(y>=0)&v
    if not known.any():raise ValueError('no known label')
    means=[];classes=[];per_class={0:None,1:None}
    for cls in (0,1):
        k=(y==cls)&known
        if k.any():
            value=float(np.logaddexp(0,z[k] if cls==0 else -z[k]).mean())
            means.append(value);classes.append(cls);per_class[cls]=value
    zz=z[known];yy=y[known].astype(np.float64);prob=np.exp(-np.logaddexp(0,-zz))
    dice=float((2*(prob*yy).sum()+1e-6)/(prob.sum()+yy.sum()+1e-6));bce=float(np.mean(means))
    return {'total':bce+1-dice,'bce':bce,'bce_positive':per_class[1],'bce_negative':per_class[0],
            'soft_dice':dice,'one_minus_soft_dice':1-dice,'epsilon':1e-6,'present_classes':classes,'known':int(known.sum()),
            'unknown_ignored':int(((y==-1)&v).sum()),'invalid_ignored':int((~v).sum())}

def balanced_loss_numpy(logits,labels,valid=None):
    """Compatibility name delegates to the one canonical loss implementation."""
    return loss_breakdown(logits,labels,valid)

def validate_execution_mode(session,mode,io_receipt=None):
    """Validate separate parent replay and explicitly documented child I/O."""
    if mode not in ('standard','optional-io'):raise ValueError('Unknown execution mode')
    if any(session.get(k,0)!=0 for k in ['neural_forwards','optimizer_updates','new_flow_fields']):raise ValueError('Neural forward/train/flow forbidden')
    if session.get('checkpoint_loads',0)!=0:raise ValueError('Undocumented parent checkpoint load/carga')
    optional=session.get('optional_io')
    if mode=='standard':
        if optional is not None:raise ValueError('Optional I/O is not standard mode')
        return {'status':'PASS','mode':mode,'parent_checkpoint_loads':0,'optional_checkpoint_loads':0,'forwards':0,'updates':0}
    if not optional or optional.get('safe_checkpoint_loads')!=2 or not optional.get('receipt_path'):
        raise ValueError('Documented optional loads and receipt required')
    if not io_receipt or io_receipt.get('status')!='PASS':raise ValueError('Valid optional I/O receipt required')
    for key in ['strict_initial_load','strict_reload','source_unchanged','key_names_shapes_dtypes_values_equal']:
        if io_receipt.get(key) is not True:raise ValueError('Strict I/O contract failed: '+key)
    if any(io_receipt.get(k)!=0 for k in ['neural_forwards','backwards','optimizer_steps']):raise ValueError('Neural forward/backward/step forbidden')
    expected='0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b'
    if io_receipt.get('source_sha256_before')!=expected or io_receipt.get('source_sha256_after')!=expected:
        raise ValueError('Optional checkpoint source hash mismatch')
    if io_receipt.get('safe_deserializer')!='torch.load(weights_only=True, map_location=cpu)':raise ValueError('Safe deserializer required')
    return {'status':'PASS','mode':mode,'parent_checkpoint_loads':0,'optional_checkpoint_loads':2,'forwards':0,'updates':0}

def reference_union_audit(before,after,valid):
    if before.shape!=after.shape or valid.shape!=before.shape:raise ValueError('Reference shapes differ')
    if not np.all(after[before==1]==1):raise ValueError('Original positive removed')
    changes=before!=after
    if not np.all((before[changes]==-1)&(after[changes]==1)&valid[changes]):raise ValueError('Change beyond valid unknown-to-positive union')
    return {'original_positive':int((before==1).sum()),'added_positive':int(changes.sum()),'successor_positive':int((after==1).sum()),'validity_unchanged':True}

def interval_difference(b,a):
    if len(a)!=4 or len(b)!=4:raise ValueError('Four inclusive bounds required')
    return [b[0]-a[2],b[1]-a[3],b[2]-a[0],b[3]-a[1]]

def aggregate_recovery(rows):
    hit=sum(r['hit'] for r in rows);total=sum(r['total'] for r in rows)
    blocks=[r['hit']/r['total'] for r in rows if r['total']]
    return {'hit':hit,'total':total,'micro':hit/total if total else None,'macro_blocks':float(np.mean(blocks)) if blocks else None,'macro_block_count':len(blocks)}
