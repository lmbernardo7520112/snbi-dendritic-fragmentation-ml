"""Synthetic custody tests; never run scientific code or open real arrays."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

SCRIPT=Path(__file__).resolve().parents[1]/'verificar_publicacao.py'
if SCRIPT.is_file():
    spec=importlib.util.spec_from_file_location('study5_publication', SCRIPT)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
else:
    module=None
PREFIX='studies/study5/experimentacao_v2_publica_anon1/'

class PublicacaoTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(module, 'Verificador de proveniência da publicação ainda ausente')
        self.expected={PREFIX+'fonte.py':{'git_blob_sha1':'a'*40}}

    def test_exact_text_index_is_eligible(self):
        module.verify_index_entries([('100644','a'*40,'0',PREFIX+'fonte.py')],self.expected)

    def test_altered_missing_extra_unmerged_and_symlink_are_rejected(self):
        p=PREFIX+'fonte.py'
        cases=[[],[('100644','b'*40,'0',p)],[('120000','a'*40,'0',p)],
               [('100644','a'*40,'2',p)],
               [('100644','a'*40,'0',p),('100644','b'*40,'0',PREFIX+'extra.py')]]
        for rows in cases:
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                module.verify_index_entries(rows,self.expected)

    def test_duplicate_index_records_are_rejected(self):
        row=('100644','a'*40,'0',PREFIX+'fonte.py')
        with self.assertRaises(ValueError):module.verify_index_entries([row,row],self.expected)

    def fixture(self, folder, members):
        path=Path(folder)/'pacote.zip'
        with zipfile.ZipFile(path,'w') as z:
            for name,data in members:z.writestr(name,data)
        files={PREFIX+name:{'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)} for name,data in members}
        manifest={'prefix':PREFIX,'source_package_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'files':files}
        return path,manifest

    def test_authentic_synthetic_package_passes_without_extraction(self):
        with tempfile.TemporaryDirectory() as folder:
            path,m=self.fixture(folder,[('a.json',b'{}'),('shape.npz',b'synthetic, not a real array')])
            self.assertEqual(module.verify_package(path,m),2)
            self.assertEqual(sorted(p.name for p in Path(folder).iterdir()),['pacote.zip'])

    def test_changed_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path,m=self.fixture(folder,[('a.json',b'{}')]);path.write_bytes(path.read_bytes()+b'extra')
            with self.assertRaises(ValueError):module.verify_package(path,m)

    def test_missing_and_bad_member_are_rejected_even_with_matching_container_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            path,m=self.fixture(folder,[('a.json',b'{}')])
            m['files'][PREFIX+'missing.json']=m['files'][PREFIX+'a.json']
            with self.assertRaises(ValueError):module.verify_package(path,m)
            del m['files'][PREFIX+'missing.json'];m['files'][PREFIX+'a.json']['sha256']='0'*64
            with self.assertRaises(ValueError):module.verify_package(path,m)

    def test_unsafe_or_duplicate_member_is_rejected(self):
        for members in [[('../escape',b'x')],[('a.json',b'x'),('a.json',b'x')]]:
            with tempfile.TemporaryDirectory() as folder:
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',UserWarning)
                    path,m=self.fixture(folder,members)
                with self.assertRaises(ValueError):module.verify_package(path,m)

    def test_worktree_extra_file_is_rejected(self):
        self.assertTrue(hasattr(module,'verify_worktree_files'),'Auditoria da árvore ainda ausente')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'capsule').mkdir()
            (root/'capsule/a.txt').write_bytes(b'authentic')
            expected={'capsule/a.txt':{'sha256':hashlib.sha256(b'authentic').hexdigest()}}
            module.verify_worktree_files(root,'capsule/',expected)
            (root/'capsule/extra.ignored').write_bytes(b'extra')
            with self.assertRaises(ValueError):module.verify_worktree_files(root,'capsule/',expected)

    def test_worktree_parent_or_file_symlink_is_rejected(self):
        self.assertTrue(hasattr(module,'verify_worktree_files'),'Auditoria sem seguir links ainda ausente')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'actual').mkdir();(root/'actual/a.txt').write_bytes(b'authentic')
            expected={'capsule/a.txt':{'sha256':hashlib.sha256(b'authentic').hexdigest()}}
            (root/'capsule').symlink_to(root/'actual',target_is_directory=True)
            with self.assertRaises(ValueError):module.verify_worktree_files(root,'capsule/',expected)
            (root/'capsule').unlink();(root/'capsule').mkdir()
            (root/'capsule/a.txt').symlink_to(root/'actual/a.txt')
            with self.assertRaises(ValueError):module.verify_worktree_files(root,'capsule/',expected)

    def test_public_privacy_rejects_user_paths_in_text_and_json_escapes(self):
        self.assertTrue(hasattr(module,'verify_privacy_bytes'),'Barreira de privacidade pública ainda ausente')
        prefix='/'+'home'+'/'+'synthetic_fixture'+'/'
        windows='C:'+chr(92)+'Users'+chr(92)+'synthetic_fixture'+chr(92)
        samples=[(prefix+'example.txt').encode(),windows.encode(),
                 ('{"path":"'+prefix.replace('/',r'\u002f')+'example.txt"}').encode()]
        for data in samples:
            with self.subTest(data=data),self.assertRaises(ValueError):
                module.verify_privacy_bytes(data,'fixture.json')

    def test_public_privacy_accepts_opaque_provenance_and_scientific_counts(self):
        self.assertTrue(hasattr(module,'verify_privacy_bytes'),'Barreira de privacidade pública ainda ausente')
        module.verify_privacy_bytes(b'{"source":"local-anon://p-123", "positive":1297, "unknown":null}','fixture.json')

    def test_public_privacy_decodes_each_jsonl_record(self):
        prefix='/'+'home'+'/'+'synthetic_fixture'+'/'
        escaped=prefix.replace('/',r'\u002f')
        data=('{}\n{"path":"'+escaped+'example.txt"}\n').encode()
        with self.assertRaises(ValueError):module.verify_privacy_bytes(data,'fixture.jsonl')

    def test_package_privacy_includes_html_members(self):
        prefix='/'+'home'+'/'+'synthetic_fixture'+'/'
        with tempfile.TemporaryDirectory() as folder:
            path,m=self.fixture(folder,[('figure.html',('<p>'+prefix+'example.txt</p>').encode())])
            with self.assertRaises(ValueError):module.verify_package(path,m)

    def test_public_static_verifier_has_no_historical_receipt_write(self):
        import ast
        source=Path(__file__).resolve().parents[1]/'experimentacao_v2_publica_anon1/verificar_entrega_v2.py'
        tree=ast.parse(source.read_text())
        writes=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in {'write_text','write_bytes'}]
        self.assertEqual(writes,[],'Verificador público não pode reescrever recibos históricos')

    def test_tracked_publication_manifest_is_pinned(self):
        root=Path(__file__).resolve().parents[3]
        data=(root/'configs/publication/study5-v2.json').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),module.MANIFEST_SHA256)

if __name__=='__main__':unittest.main()
