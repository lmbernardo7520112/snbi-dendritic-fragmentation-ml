"""Portable replay utilities. No neural backend and no scientific fallback."""
from pathlib import Path
import hashlib,json,sys,importlib.abc,os,re
import numpy as np
from PIL import Image
from dominio import gray_equal_rgb,read_npz,crop,validate_execution_mode
ROOT=Path(__file__).resolve().parents[1]
COLORS={'positive':'#65D349','negative':'#E45787','unknown':'#496FBD','invalid':'#353535','raw':'#EBA448','selected':'#11A99B','proposal':'#C966CC'}
SESSION={'mode':'REAPRESENTACAO_NAO_NEURAL','json_reads':0,'npz_reads':0,'png_reads':0,'figures_generated':0,'neural_forwards':0,'optimizer_updates':0,'checkpoint_loads':0,'optional_io':None,'new_flow_fields':0,'new_human_observations':0,'denied_imports':[],'denied_checkpoint_opens':0}

def badge(text):
    from IPython.display import display,Markdown
    allowed=['EXPERIMENTO HISTÓRICO','RECÁLCULO NESTA EXECUÇÃO','DEMONSTRAÇÃO OPCIONAL','ETAPA NÃO REALIZADA']
    if text not in allowed:raise ValueError('Unknown execution label')
    display(Markdown('**'+text+'**'))

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def install_guard():
    forbidden={'torch','torchvision','sam2','timm','transformers','codigo_historico'}
    if any(n.split('.')[0] in forbidden for n in sys.modules):raise RuntimeError('Reinicie o kernel: biblioteca neural já carregada.')
    class NoNeuralImports(importlib.abc.MetaPathFinder):
        def find_spec(self,fullname,path=None,target=None):
            if fullname.split('.')[0] in forbidden:
                SESSION['denied_imports'].append(fullname)
                raise RuntimeError('Import neural bloqueado no modo padrão: '+fullname)
    def audit(event,args):
        if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)) and str(args[0]).lower().endswith(('.pt','.pth','.ckpt','.safetensors')):
            SESSION['denied_checkpoint_opens']+=1
            raise RuntimeError('Checkpoint bloqueado no modo padrão; use somente a célula opcional de I/O em processo separado.')
    sys.meta_path.insert(0,NoNeuralImports());sys.addaudithook(audit)

def verify_inputs():
    manifest=json.loads((ROOT/'MANIFESTO_DADOS.json').read_text())
    for rel,v in manifest['files'].items():
        p=(ROOT/rel).resolve()
        if not p.is_relative_to(ROOT.resolve()):raise RuntimeError('Caminho fora do pacote')
        if not p.is_file():raise FileNotFoundError('Artefato preservado ausente: '+rel+'; restaure o pacote. Não há execução neural de reserva.')
        if sha(p)!=v['sha256']:raise ValueError('Falha de integridade: '+rel)
    return len(manifest['files'])

def js(rel):
    p=ROOT/rel
    if not p.is_file():raise FileNotFoundError('Artefato preservado ausente: '+rel)
    SESSION['json_reads']+=1
    return json.loads(p.read_text())

def arrays(rel):
    SESSION['npz_reads']+=1
    return read_npz(ROOT/rel)

def image(source,frame):
    p=ROOT/'dados/base213'/f'{source}_{frame:04d}.png'
    if not p.is_file():raise FileNotFoundError('PNG original ausente: '+str(p))
    with Image.open(p) as im:a=np.array(im)
    SESSION['png_reads']+=1
    return gray_equal_rgb(a)

def validity(source):
    s=js('dados/base213/editorial_masks.json')[source]
    v=np.ones((s['height'],s['width']),bool)
    for b in s['excluded_boxes']:
        x0,y0,x1,y1=b['box'];v[y0:y1,x0:x1]=False
    assert int(v.sum())==s['valid_pixels']
    return v

def table(rows):
    from IPython.display import display,HTML
    import html
    if not rows:return
    keys=list(rows[0])
    def fmt(v):
        if v is None:return 'não estimável'
        if isinstance(v,float):return f'{v:.5g}'
        return str(v)
    s='<table style="font-size:14px;border-collapse:collapse;table-layout:fixed;max-width:980px;width:100%"><thead><tr>'+''.join('<th style="padding:7px;text-align:left;overflow-wrap:anywhere">'+html.escape(str(k))+'</th>' for k in keys)+'</tr></thead><tbody>'
    for r in rows:s+='<tr>'+''.join('<td style="padding:7px;border-top:1px solid #ddd;overflow-wrap:anywhere">'+html.escape(fmt(r.get(k)))+'</td>' for k in keys)+'</tr>'
    display(HTML(s+'</tbody></table>'))

def native(ax,im,box,title,limits=(70,170)):
    x0,y0,x1,y1=box;a,inside=crop(im,box,reflect=True)
    ax.imshow(a,cmap='gray',vmin=limits[0],vmax=limits[1],extent=(x0-.5,x1-.5,y1-.5,y0-.5),interpolation='nearest')
    ax.set_title(title,fontsize=10);ax.set_xlabel('x nativo (px)');ax.set_ylabel('y nativo (px)')
    return inside

def overlay(ax,mask,box,color,alpha=.5):
    from matplotlib.colors import ListedColormap
    a,_=crop(mask,box,fill=False);x0,y0,x1,y1=box
    ax.imshow(np.ma.masked_where(~a,a),cmap=ListedColormap([color]),vmin=0,vmax=1,alpha=alpha,extent=(x0-.5,x1-.5,y1-.5,y0-.5),interpolation='nearest')

def restore(local,box,native_shape):
    x0,y0,x1,y1=map(int,box);out=np.zeros(native_shape,local.dtype)
    a,b=max(x0,0),max(y0,0);c,d=min(x1,native_shape[1]),min(y1,native_shape[0])
    out[b:d,a:c]=local[b-y0:d-y0,a-x0:c-x0]
    return out

def publish(fig,name,values=None):
    import matplotlib.pyplot as plt
    from IPython.display import display,Image as Show
    p=ROOT/'figuras'/name;p.parent.mkdir(exist_ok=True)
    fig.savefig(p,dpi=150,bbox_inches='tight');plt.close(fig);SESSION['figures_generated']+=1
    display(Show(filename=str(p)))
    interpretation(name,values)

def saved_figure(rel):
    from IPython.display import display,Image as Show
    p=ROOT/rel
    if not p.is_file():raise FileNotFoundError('Figura histórica ausente: '+rel)
    display(Show(filename=str(p)))
    interpretation(p.name)

def interpretation(name,values=None):
    from IPython.display import display,Markdown
    records=js('dados/INTERPRETACOES_FIGURAS_V2.json')
    if name not in records:raise ValueError('Interpretação obrigatória ausente para a figura: '+name)
    r=records[name]
    text=r['text'].format(**(values or {}))
    text=re.sub(r'\b(contém|tem|há|incluem|recupera|de|em|com|por|após|antes|passa|para|e|da|do|foram|inicial|final|negativos|positivos)(?=\d)',r'\1 ',text,flags=re.I)
    text=re.sub(r'(\d)(?=(?:positivos|negativos|pixels|tensores|campos)\b)',r'\1 ',text)
    text=re.sub(r'([,;:])(?=[A-Za-zÀ-ÿ])',r'\1 ',text)
    display(Markdown('**'+r['execution_type']+' · Leitura da figura.** '+text))

def snippet(index):
    from IPython.display import display,Markdown
    s=js('auditoria/modelo_io/EVIDENCIAS_MODELO_PERDA.json')['literal_snippets'][index]
    display(Markdown(f"**EXPERIMENTO HISTÓRICO · Código apenas exibido — {s['symbol']} · linhas {s['first_line']}–{s['last_line']}**\n\n`{s['source']}`\n\n```python\n{s['literal_code']}\n```"))

def show_domain(symbol):
    import ast,html
    from IPython.display import display,HTML
    p=ROOT/'apoio/dominio.py';text=p.read_text();tree=ast.parse(text)
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==symbol)
    excerpt='\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])
    display(HTML('<p><strong>Implementação canônica: dominio.py::'+html.escape(symbol)+'</strong></p><pre style="white-space:pre-wrap;overflow-wrap:anywhere"><code>'+html.escape(excerpt)+'</code></pre>'))

def record_optional_io(receipt_path):
    path=Path(receipt_path).resolve()
    if not path.is_relative_to((ROOT/'resultados').resolve()):raise ValueError('Optional receipt must be inside resultados/')
    receipt=json.loads(path.read_text())
    candidate={**SESSION,'optional_io':{'safe_checkpoint_loads':2,'receipt_path':str(path.relative_to(ROOT))}}
    validate_execution_mode(candidate,'optional-io',receipt)
    SESSION['optional_io']=candidate['optional_io']

def write_result(name,value):
    p=ROOT/'resultados/reapresentacao'/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def finish():
    verify_inputs()
    loaded=[n for n in sys.modules if n.split('.')[0] in {'torch','torchvision','sam2','timm','transformers'}]
    if loaded:raise RuntimeError('Bibliotecas neurais presentes inesperadamente: '+str(loaded))
    mode='optional-io' if SESSION['optional_io'] else 'standard'
    io=json.loads((ROOT/SESSION['optional_io']['receipt_path']).read_text()) if SESSION['optional_io'] else None
    validation=validate_execution_mode(SESSION,mode,io)
    record={**SESSION,'execution_mode':mode,'mode_validation':validation,'loaded_neural_modules':loaded,'historical_counts':js('dados/recibos/CONTADORES_HISTORICOS.json'),'v1_preparation_receipt':js('registros/V1_OPERACOES_PREPARACAO.json'),'preparation_operations_receipt':js('registros/OPERACOES_PREPARACAO_V2.json'),'scientific_state':'DEPENDENCIA_EXPERIMENTAL_EXPLICITA','colab_remote_tested':False}
    write_result('RECIBO_SESSAO_ATUAL.json',record)
    return record
