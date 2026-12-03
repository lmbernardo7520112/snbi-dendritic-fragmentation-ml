from pathlib import Path
import hashlib,json,zipfile
D=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
exclude={'MANIFESTO_ENTREGA_V2.json','MANIFESTO_ENTREGA_V2.sha256','SHA256SUMS_V2.txt','PACOTE_VERIFICACAO_V2.json'}
def allowed(p):
 r=p.relative_to(D)
 return p.is_file() and p.name not in exclude and p.suffix not in ['.zip','.pt','.pth','.pyc'] and not any(x in ['ambiente_validacao','pesos_opcionais','__pycache__'] or x.startswith('cache') for x in r.parts)
files=[p for p in sorted(D.rglob('*')) if allowed(p)]
save(D/'MANIFESTO_ENTREGA_V2.json',{'files':{str(p.relative_to(D)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in files},'weights_in_default_package':False,'environments_or_credentials_included':False,'remote_Colab_verified':False})
(D/'MANIFESTO_ENTREGA_V2.sha256').write_text(sha(D/'MANIFESTO_ENTREGA_V2.json')+'  MANIFESTO_ENTREGA_V2.json\n')
p=D/'Study5_214_Pacote_Portatil_v2.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files+[D/'MANIFESTO_ENTREGA_V2.json',D/'MANIFESTO_ENTREGA_V2.sha256']:z.write(f,str(f.relative_to(D)))
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 for name,item in json.loads((D/'MANIFESTO_ENTREGA_V2.json').read_text())['files'].items():assert hashlib.sha256(z.read(name)).hexdigest()==item['sha256'],name
opt=D/'Study5_214_Pesos_Opcionais_v2.zip'
with zipfile.ZipFile(opt) as z:assert z.testzip() is None and len([n for n in z.namelist() if n.endswith('.pt')])==1 and len(z.namelist())==3
save(D/'PACOTE_VERIFICACAO_V2.json',{'status':'PASS','standard_sha256':sha(p),'standard_bytes':p.stat().st_size,'standard_files':len(files),'all_member_hashes_and_CRC_verified':True,'optional_sha256':sha(opt),'optional_weights_count':1,'standard_has_weights':False})
checksum_files=[D/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb',p,opt,D/'MANIFESTO_ENTREGA_V2.json',D/'LEIA_ME_V2.md']
(D/'SHA256SUMS_V2.txt').write_text(''.join(sha(f)+'  '+f.name+'\n' for f in checksum_files))
print(json.dumps({'status':'PASS','files':len(files),'standard_MB':p.stat().st_size/1e6,'optional_MB':opt.stat().st_size/1e6}))
