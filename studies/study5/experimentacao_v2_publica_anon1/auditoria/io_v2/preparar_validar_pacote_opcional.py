"""Additive optional package preparation; never operates on historical outputs."""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    audit = Path(__file__).resolve().parent
    delivery = audit.parents[1]
    repo = delivery.parent
    source = repo / 'TRILHA3_214_EXPERIMENTACAO_STUDY5_20261202_103507/pesos_opcionais/B1_historica.pt'
    safe = delivery / 'auditoria/modelo_io/verificar_io_estrito.py'
    core = delivery / 'auditoria/modelo_io/core_historico.py'
    python = repo / 'experimento_integrado/ambiente/venv/bin/python'
    expected = '0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b'
    preserved_before = {str(p.relative_to(repo)): sha(p) for p in (source, safe, core)}
    if sha(source) != expected:
        raise ValueError('Unexpected official v1 checkpoint hash')
    if sha(safe) != '04fa78d6b12f9a5d19d2cc7aa6839c0bb26a766cdea65d29b76b2de94ee83ff6':
        raise ValueError('Unexpected safe script hash')
    if sha(core) != 'f191616d4a0748be80633854b80ff06713e6793170cedd6fe6b81546bf25d369':
        raise ValueError('Unexpected architecture hash')
    package = delivery / 'pesos_opcionais'
    if list(package.iterdir()):
        raise FileExistsError('Final optional package directory must initially be empty')
    archive = audit / 'Study5_214_Pesos_Opcionais_v2.zip'
    if archive.exists():
        raise FileExistsError('Optional archive must be new')
    staging = Path(tempfile.mkdtemp(prefix='study5_214_pesos_v2_preparacao_'))
    staged_package = staging / 'pesos_opcionais'
    staged_package.mkdir()
    shutil.copyfile(source, staged_package / 'B1_historica.pt')
    instructions = '''# Pesos opcionais Study5 2.1.4 — v2

DEMONSTRAÇÃO OPCIONAL. O modo padrão do notebook não usa PyTorch nem checkpoint.
Este pacote tem somente B1_historica.pt, seu manifesto e estas instruções.
O checkpoint é uma cópia preservada da entrega oficial v1, não um modelo promovido.
SHA-256: 0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b.

Extraia este ZIP no mesmo diretório em que extraiu o pacote portátil v2: a pasta
pesos_opcionais deve ficar ao lado de auditoria, codigo e dados. Não mova pesos
para o pacote padrão. Ative explicitamente o modo opcional conforme o notebook.

Para a operação delimitada fora do notebook, na raiz do pacote portátil:

```bash
python -B auditoria/modelo_io/verificar_io_estrito.py \\
  --checkpoint pesos_opcionais/B1_historica.pt \\
  --core-source auditoria/modelo_io/core_historico.py \\
  --output-dir execucao_io_opcional_nova
```

O diretório de saída precisa ser novo. Python 3.10+ e PyTorch com suporte a
weights_only=True são dependências opcionais; a preparação local foi validada
com Python 3.12.3 e PyTorch 2.7.1+cpu em ambiente existente, sem instalação.
O verificador e a cópia literal da arquitetura vêm no pacote portátil padrão.
O script extrai por AST somente Block e Model, sem importar runners históricos.

O procedimento faz duas cargas em CPU com weights_only=True, duas cargas
estritas da arquitetura, uma salvaguarda derivada e compara nomes, formas,
dtypes e valores dos tensores. Nunca usar weights_only=False, fallback ou
allowlisting. Não há forward, backward, optimizer.step ou inferência.
A cópia derivada é criada fora deste pacote. Igualdade do state_dict não é
prova de equivalência das saídas: nenhuma saída neural é calculada.

A preparação da v2 tem recibos próprios em auditoria/io_v2/execucao_preparacao.
Esses recibos não representam uma execução atual do notebook nem treinamento.
'''
    (staged_package / 'LEIA_ME_PESOS_OPCIONAIS_V2.md').write_text(instructions)
    manifest = {
        'schema_version': 'study5.optional_weights.v2.1',
        'kind': 'OPTIONAL_SAFE_CHECKPOINT_PACKAGE', 'model': 'B1_historica',
        'checkpoint': {'path': 'pesos_opcionais/B1_historica.pt', 'sha256': expected,
                       'bytes': source.stat().st_size, 'format': 'flat tensor state_dict'},
        'source': {'official_v1_path': str(source.relative_to(repo)),
                   'historical_origin': 'SEGMENTATION_SCOPE_1/B1/best.pt',
                   'operation': 'byte-identical copy; no model promotion'},
        'architecture': {'path': 'auditoria/modelo_io/core_historico.py', 'sha256': sha(core),
                         'class': 'Model', 'channels': 3,
                         'loading': 'AST selection of Block and Model only'},
        'procedure': {'script': 'auditoria/modelo_io/verificar_io_estrito.py', 'sha256': sha(safe),
                      'argv': ['--checkpoint', 'pesos_opcionais/B1_historica.pt', '--core-source',
                               'auditoria/modelo_io/core_historico.py', '--output-dir', 'execucao_io_opcional_nova'],
                      'requires_fresh_output_dir': True, 'weights_only': True, 'map_location': 'cpu',
                      'strict': True, 'expected_checkpoint_loads': 2, 'expected_strict_loads': 2,
                      'expected_saves': 1, 'neural_forwards': 0, 'backwards': 0, 'optimizer_steps': 0,
                      'unsafe_fallback_allowed': False},
        'default_notebook': {'pytorch_required': False, 'checkpoint_loads': 0,
                             'optional_mode_requires_explicit_activation': True},
        'package_policy': {'checkpoint_count': 1, 'derived_checkpoint_included': False,
                           'environments_included': False, 'credentials_included': False},
        'instruction': {'path': 'pesos_opcionais/LEIA_ME_PESOS_OPCIONAIS_V2.md',
                        'sha256': sha(staged_package / 'LEIA_ME_PESOS_OPCIONAIS_V2.md')},
        'limitation': 'State_dict equality is not output equivalence; no neural output is computed.'}
    write_json(staged_package / 'MANIFESTO_PESOS_OPCIONAIS_V2.json', manifest)
    for path in sorted(staged_package.iterdir()):
        shutil.copyfile(path, package / path.name)
    members = {str(p.relative_to(delivery)): {'sha256': sha(p), 'bytes': p.stat().st_size}
               for p in sorted(package.iterdir())}
    if len(members) != 3 or sum(name.endswith('.pt') for name in members) != 1:
        raise ValueError('Optional package must contain exactly three files and one checkpoint')
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for name in members:
            bundle.write(delivery / name, name)
    extracted = Path(tempfile.mkdtemp(prefix='study5_214_pesos_v2_extraido_'))
    with zipfile.ZipFile(archive) as bundle:
        if sorted(bundle.namelist()) != sorted(members) or bundle.testzip() is not None:
            raise ValueError('Unexpected or corrupt optional archive members')
        for name in bundle.namelist():
            path = PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or '\\' in name:
                raise ValueError('Unsafe archive member')
        bundle.extractall(extracted)
    for name, item in members.items():
        if sha(extracted / name) != item['sha256']:
            raise ValueError('Extracted member mismatch: ' + name)
    # Safe verifier and literal architecture are sidecar copies from the standard
    # package contract. They are deliberately not extra members of the weights ZIP.
    sidecar = extracted / 'codigo_de_auditoria'
    sidecar.mkdir()
    for path in (safe, core):
        shutil.copyfile(path, sidecar / path.name)
        if sha(sidecar / path.name) != sha(path):
            raise ValueError('Sidecar copy mismatch')
    command = [str(python), '-B', str(audit / 'executar_io_com_guarda.py'),
               '--script', str(sidecar / safe.name), '--checkpoint',
               str(extracted / 'pesos_opcionais/B1_historica.pt'), '--core-source',
               str(sidecar / core.name), '--output-dir', str(audit / 'execucao_preparacao'),
               '--audit-receipt', str(audit / 'RECIBO_CONTADORES_OBSERVADOS.json')]
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    completed = subprocess.run(command, cwd=extracted, env=environment, capture_output=True,
                               text=True, timeout=120)
    (audit / 'EXECUCAO_PREPARACAO.stdout.log').write_text(completed.stdout)
    (audit / 'EXECUCAO_PREPARACAO.stderr.log').write_text(completed.stderr)
    if completed.returncode:
        raise RuntimeError(f'Safe I/O failed with exit code {completed.returncode}: {completed.stderr}')
    preserved_after = {str(p.relative_to(repo)): sha(p) for p in (source, safe, core)}
    if preserved_before != preserved_after:
        raise ValueError('A preserved source changed')
    receipt = json.loads((audit / 'execucao_preparacao/RECIBO_IO_ESTRITO.json').read_text())
    if receipt['tensor_count'] != 64 or not receipt['key_names_shapes_dtypes_values_equal']:
        raise ValueError('Unexpected tensor comparison result')
    result = {'status': 'PASS', 'phase': 'PREPARACAO_V2_IO_OPCIONAL',
              'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'validation_mode': 'local existing CPU environment; fresh subprocess; no Jupyter kernel or clean install',
              'archive': str(archive), 'archive_sha256': sha(archive),
              'archive_bytes': archive.stat().st_size, 'members': members,
              'staging_directory': str(staging), 'extraction_directory': str(extracted),
              'all_members_extracted_hash_equal': True, 'checkpoint_count_in_archive': 1,
              'sidecar_safe_code': {safe.name: sha(safe), core.name: sha(core)},
              'command': command, 'working_directory': str(extracted), 'exit_code': completed.returncode,
              'preserved_sources_sha256_before': preserved_before,
              'preserved_sources_sha256_after': preserved_after,
              'preserved_sources_unchanged': True, 'strict_receipt': 'execucao_preparacao/RECIBO_IO_ESTRITO.json',
              'observed_counters_receipt': 'RECIBO_CONTADORES_OBSERVADOS.json',
              'tensor_count': receipt['tensor_count'], 'parameter_elements': receipt['parameter_elements'],
              'neural_forwards': 0, 'backwards': 0, 'optimizer_steps': 0,
              'notebook_execution_claimed': False, 'output_equivalence_claimed': False}
    write_json(audit / 'RECIBO_EXTRACAO_PREPARACAO.json', result)
    print(json.dumps({k: result[k] for k in ('status', 'archive_sha256', 'extraction_directory',
                                          'tensor_count', 'parameter_elements')}, indent=2))


if __name__ == '__main__':
    main()
