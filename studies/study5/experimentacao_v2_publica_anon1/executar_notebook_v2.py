"""Execute in a new Jupyter kernel. No neural backend required or invoked."""
from pathlib import Path
import argparse,json,time,os,traceback
import nbformat
from nbclient import NotebookClient
P=argparse.ArgumentParser();P.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);P.add_argument('--kernel',default='python3');P.add_argument('--mode',choices=['standard','optional-io'],default='standard');args=P.parse_args();root=args.root.resolve()
os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['IPYTHONDIR']=str(root/'resultados/cache_ipython');os.environ['MPLCONFIGDIR']=str(root/'resultados/cache_matplotlib')
os.environ['JUPYTER_RUNTIME_DIR']=str(root/'resultados/cache_jupyter')
p=root/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb';nb=nbformat.read(p,as_version=4);start=time.perf_counter();log=[]
if args.mode=='optional-io':
    optional=next(c for c in nb.cells if c.get('id')=='I-opcional')
    if 'REPETIR_IO_ESTRITO=False' not in optional.source:raise ValueError('Start from the default notebook with I/O explicitly disabled')
    optional.source=optional.source.replace('REPETIR_IO_ESTRITO=False','REPETIR_IO_ESTRITO=True')
    nb.metadata['study5']['validation_execution_mode']='optional-io'
def hook(cell,cell_index,**kwargs):
    log.append({'cell':cell_index,'id':cell.get('id'),'execution_count':cell.get('execution_count')})
    print('Executed',cell_index,cell.get('id'),flush=True)
try:
    NotebookClient(nb,timeout=300,kernel_name=args.kernel,resources={'metadata':{'path':str(root)}},allow_errors=False,on_cell_executed=hook).execute()
    receipt={'status':'PASS','execution_mode':args.mode,'fresh_kernel':True,'seconds':time.perf_counter()-start,'code_cells':sum(c.cell_type=='code' for c in nb.cells),'errors':0,'embedded_figures':sum('image/png' in o.get('data',{}) for c in nb.cells for o in c.get('outputs',[])),'execution_log':log,'local_validation_only':True,'Colab_remote_verified':False}
except BaseException as e:
    traceback.print_exc();receipt={'status':'FAIL','seconds':time.perf_counter()-start,'error':repr(e),'execution_log':log}
finally:
    nbformat.write(nb,p);(root/'registros/EXECUCAO_NOTEBOOK_V2.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if receipt['status']!='PASS':raise SystemExit(1)
