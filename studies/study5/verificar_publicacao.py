"""Verify the text Git snapshot and optional public-derived ZIP, without scientific execution."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parents[2]
MANIFEST_SHA256='8e070b37b51811ede24b6a8a5ec18348931c9714eb92b93070fdcafbb8271dfb'


def sha_file(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError('Arquivo regular exigido para a conferência')
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


TEXT_SUFFIXES={'.json','.ipynb','.jsonl','.md','.txt','.log','.csv','.py','.sha256','.html'}
PRIVATE_PATH=re.compile(r"(?:/(?:home|users)/[^/\s\"'<>]+|[a-z]:[\\/]+users[\\/]+[^\\/\s\"'<>]+)",re.IGNORECASE)


def verify_privacy_bytes(data: bytes, name: str) -> None:
    """Reject local user paths, including Unicode-escaped JSON keys/values."""
    text=data.decode('utf-8')
    def inspect(value):
        if isinstance(value,str):
            if PRIVATE_PATH.search(value):raise ValueError('Caminho local identificador no texto público: '+name)
        elif isinstance(value,dict):
            for key,item in value.items():inspect(key);inspect(item)
        elif isinstance(value,list):
            for item in value:inspect(item)
    inspect(text)
    if Path(name).suffix in {'.json','.ipynb','.jsonl'}:
        records=text.splitlines() if Path(name).suffix=='.jsonl' else [text]
        for record in records:
            if not record.strip():continue
            try:parsed=json.loads(record)
            except json.JSONDecodeError:continue  # Schema/custody checked separately.
            inspect(parsed)


def verify_index_entries(entries: list[tuple[str,str,str,str]], expected: dict) -> None:
    seen=set()
    for mode,blob,stage,path in entries:
        if path in seen or path not in expected:
            raise ValueError('Índice contém entrada extra ou duplicada: '+path)
        seen.add(path)
        if mode!='100644' or stage!='0' or blob!=expected[path]['git_blob_sha1']:
            raise ValueError('Identidade, modo ou estágio do índice diverge: '+path)
    if seen!=set(expected):
        raise ValueError('Índice incompleto: '+', '.join(sorted(set(expected)-seen)))


def verify_worktree_files(root: Path, prefix: str, expected: dict) -> None:
    """Enumerate and hash the exact snapshot through non-following descriptors."""
    parts=prefix.rstrip('/').split('/')
    if prefix.startswith('/') or any(p in {'','.','..'} for p in parts):
        raise ValueError('Prefixo inválido da cópia preservada')
    seen=set()

    def scan(directory_fd: int, relative: str) -> None:
        with os.scandir(directory_fd) as entries:
            for entry in entries:
                name=relative+entry.name
                if entry.is_symlink():raise ValueError('Symlink na cópia preservada: '+name)
                if entry.is_dir(follow_symlinks=False):
                    child=os.open(entry.name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=directory_fd)
                    try:scan(child,name+'/')
                    finally:os.close(child)
                elif entry.is_file(follow_symlinks=False):
                    if name not in expected:raise ValueError('Arquivo extra na cópia preservada: '+name)
                    seen.add(name)
                    fd=os.open(entry.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=directory_fd)
                    with os.fdopen(fd,'rb') as stream:
                        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                            raise ValueError('Arquivo não regular na cópia preservada')
                        digest=hashlib.sha256();blocks=[]
                        for block in iter(lambda:stream.read(1024*1024),b''):
                            digest.update(block);blocks.append(block)
                        verify_privacy_bytes(b''.join(blocks),name)
                    if digest.hexdigest()!=expected[name]['sha256']:
                        raise ValueError('Cópia textual de trabalho diverge: '+name)
                else:raise ValueError('Entrada não regular na cópia preservada: '+name)
    fd=None
    try:
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        for part in parts:
            child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd);fd=child
        scan(fd,prefix)
    except OSError as exc:
        raise ValueError('Não foi possível conferir a árvore sem seguir links') from exc
    finally:
        if fd is not None:os.close(fd)
    if seen!=set(expected):raise ValueError('Cópia de trabalho incompleta')


def verify_package(path: Path, manifest: dict) -> int:
    if sha_file(path)!=manifest['source_package_sha256']:
        raise ValueError('SHA-256 do pacote diverge da edição congelada')
    prefix=manifest['prefix']
    expected={name.removeprefix(prefix):item for name,item in manifest['files'].items()}
    with zipfile.ZipFile(path) as archive:
        members=[m for m in archive.infolist() if not m.is_dir()]
        seen=set()
        for member in members:
            name=member.filename
            if name in seen or name not in expected:
                raise ValueError('Membro extra ou duplicado no ZIP: '+name)
            seen.add(name)
            parts=PurePosixPath(name)
            if parts.is_absolute() or '..' in parts.parts or '\\' in name:
                raise ValueError('Caminho inválido no ZIP')
            if stat.S_ISLNK(member.external_attr>>16):
                raise ValueError('Symlink não permitido no ZIP')
            item=expected[name]
            if member.file_size!=item['bytes']:
                raise ValueError('Tamanho de membro divergente: '+name)
            digest=hashlib.sha256()
            with archive.open(member) as stream:
                for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
            if digest.hexdigest()!=item['sha256']:
                raise ValueError('SHA-256 de membro divergente: '+name)
            if Path(name).suffix in TEXT_SUFFIXES:verify_privacy_bytes(archive.read(member),name)
        if seen!=set(expected):raise ValueError('ZIP incompleto')
    return len(seen)


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package',type=Path,help='ZIP portátil público anon1; somente leitura, sem extração')
    args=parser.parse_args()
    try:
        manifest_path=ROOT/'configs/publication/study5-v2.json'
        if sha_file(manifest_path)!=MANIFEST_SHA256:
            raise ValueError('Manifesto de publicação não corresponde à configuração fixada')
        manifest=json.loads(manifest_path.read_text())
        raw=subprocess.run(['git','--no-optional-locks','ls-files','--stage','-z','--',manifest['prefix']],
                           cwd=ROOT,check=True,capture_output=True,timeout=15).stdout
        entries=[]
        for record in raw.decode('utf-8').split('\0'):
            if record:
                metadata,path=record.split('\t',1);mode,blob,stage=metadata.split()
                entries.append((mode,blob,stage,path))
        verify_index_entries(entries,manifest['git_text_files'])
        verify_worktree_files(ROOT,manifest['prefix'],manifest['git_text_files'])
        package_members=verify_package(args.package,manifest) if args.package else None
        print(json.dumps({'status':'PASS','git_text_files':len(entries),
              'complete_archive_members_verified':package_members,
              'package_check':'performed' if args.package else 'not requested',
              'new_training':False,'new_inference':False,'new_flow':False,
              'scope':'Publication custody only; historical results are not new executions.'},ensure_ascii=False))
        return 0
    except (OSError,ValueError,KeyError,subprocess.SubprocessError,zipfile.BadZipFile) as exc:
        print(json.dumps({'status':'BLOCKED','reason':str(exc)},ensure_ascii=False));return 1

if __name__=='__main__':raise SystemExit(main())
