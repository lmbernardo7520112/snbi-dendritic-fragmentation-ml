"""Read-only primary-source extraction and synthetic arithmetic; no torch import."""
import ast
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CORE = 'experimento_integrado/fechamento_cientifico_v2/src/core.py'
NOMINAL = 'experimento_integrado/fechamento_cientifico_v2/src/nominal.py'
SHARED = 'experimento_integrado/coerencia_treino_inferencia/src/shared.py'
ORIGINAL = 'TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/registros/aula_EXECUTADA_ORIGINAL.py'
CURRENT = 'TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/auxiliares/aula.py'
FCS = 'CAMPANHA_FINAL_ASSISTIDA_CVAT_20261110_225059/ENSAIO_CIENTIFICO_FCS_P01_20261111_111157/registros/configuracao_selada/runner/'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def definitions(path):
    return {node.name: node for node in ast.parse((ROOT / path).read_text()).body
            if isinstance(node, (ast.ClassDef, ast.FunctionDef))}


def snippet(path, name, first=None, last=None):
    node = definitions(path)[name]
    first, last = first or node.lineno, last or node.end_lineno
    lines = (ROOT / path).read_text().splitlines()
    return {'source': path, 'symbol': name, 'first_line': first, 'last_line': last,
            'source_sha256': sha(ROOT / path), 'literal_code': '\n'.join(lines[first-1:last]),
            'evidence_level': 'PRIMARY_SOURCE_DIRECTLY_INSPECTED'}


def ast_body(path, symbol):
    return ast.dump(definitions(path)[symbol], include_attributes=False)


def main():
    snippets = [snippet(CORE, symbol) for symbol in ['prepare', 'temporal_indices', 'balanced_loss', 'Block', 'Model']]
    snippets += [snippet(SHARED, symbol) for symbol in ['prepare_input', 'supervision']]
    snippets += [snippet(NOMINAL, symbol) for symbol in ['grouped_loss', 'sample_weights', 'atomic_torch']]
    snippets += [snippet(NOMINAL, 'fit_engine', a, b) for a, b in [(128, 140), (144, 159), (160, 167)]]
    snippets += [snippet(ORIGINAL, symbol) for symbol in ['freeze_encoder', 'select_component', 'load_b1']]
    snippets += [snippet(ORIGINAL, 'run_finetune', a, b) for a, b in [(137, 145), (147, 149)]]
    snippets += [snippet(FCS+'source_snapshot.py', 'balanced_loss'), snippet(FCS+'numeric.py', 'select_component')]
    snippets += [snippet(FCS+'contract.py', symbol) for symbol in ['slots', 'run_branch']]
    snippets += [snippet(FCS+'contract.py', 'validate_design', 30, 36)]
    snippets += [snippet(FCS+'backend.py', 'TorchBackend', a, b) for a, b in [(49, 53), (54, 58)]]
    files = sorted({s['source'] for s in snippets} | {CURRENT,
        'experimento_integrado/fechamento_cientifico_v2/src/segmentation.py',
        'TRILHA3_213_REVISAO_V2_20261122_134346/fontes_historicas/core.py'})
    copied = HERE / 'core_historico.py'
    copied.write_bytes((ROOT / CORE).read_bytes())
    original_checkpoint = ROOT / 'experimento_integrado/fechamento_cientifico_v2/MODELOS/SEGMENTATION_SCOPE_1/B1/best.pt'
    teaching_checkpoint = ROOT / 'TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/pesos/B1_historica.pt'
    ft_path = ROOT / 'TRILHA3_213_SELECAO_MODELOS_STUDY5_20261122_124417/resultados/FT_P01_CONCLUIDO.json'
    ft = json.loads(ft_path.read_text())
    eps = 1e-6
    pos_bce = -math.log(.8)
    neg_bce = -math.log(1-.2)
    soft_dice = (2*.8 + eps) / (.8+.2+1+eps)
    synthetic = {'kind': 'EXPLICITLY_SYNTHETIC_ARITHMETIC_NOT_NETWORK_OUTPUT',
        'labels': [1, 0, -1], 'fixed_probabilities': [.8, .2, .999],
        'known_indices': [0, 1], 'positive_bce_mean': pos_bce, 'negative_bce_mean': neg_bce,
        'classes_present': [0, 1], 'balanced_bce': (pos_bce+neg_bce)/2,
        'soft_dice': soft_dice, 'eps': eps, 'loss': (pos_bce+neg_bce)/2+1-soft_dice,
        'unknown_probability_not_used': True,
        'only_positive_loss': pos_bce+1-(2*.8+eps)/(.8+1+eps),
        'only_negative_loss': neg_bce+1-eps/(.2+eps),
        'no_known_pixels': 'ValueError in historical balanced_loss',
        'neural_forwards': 0, 'backwards': 0, 'optimizer_steps': 0}
    result = {'kind': 'ARCHITECTURE_LOSS_AND_CHECKPOINT_PRIMARY_SOURCE_EXTRACTION',
        'sources': [{'path': path, 'sha256': sha(ROOT/path), 'bytes': (ROOT/path).stat().st_size} for path in files],
        'literal_snippets': snippets,
        'architecture_and_loss_same_ast_core_vs_fcs': {
            name: ast_body(CORE, name) == ast_body(FCS+'source_snapshot.py', name)
            for name in ['Block', 'Model', 'balanced_loss']},
        'original_vs_current_didactic_same_ast': {
            name: ast_body(ORIGINAL, name) == ast_body(CURRENT, name)
            for name in ['freeze_encoder', 'select_component', 'load_b1']},
        'checkpoint_chain': {'original_checkpoint': str(original_checkpoint.relative_to(ROOT)),
            'original_sha256': sha(original_checkpoint),
            'didactic_preserved_copy': str(teaching_checkpoint.relative_to(ROOT)),
            'didactic_copy_sha256': sha(teaching_checkpoint),
            'same_file_bytes_sha256': sha(original_checkpoint) == sha(teaching_checkpoint),
            'loaded_in_this_task': str(teaching_checkpoint.relative_to(ROOT)),
            'original_checkpoint_not_deserialized': True},
        'didactic_receipt_source': {'path': str(ft_path.relative_to(ROOT)), 'sha256': sha(ft_path),
            'optimizer_updates': ft['optimizer_updates'], 'training_forwards': ft['training_forwards'],
            'evaluation_forwards': ft['evaluation_forwards'], 'loss_before_each_update': ft['loss_before_each_update'],
            'loss_after_update10': ft['loss_after_update10'],
            'frozen_encoder_elements': sum(p['numel'] for p in ft['parameters'] if not p['trainable']),
            'trainable_elements': sum(p['numel'] for p in ft['parameters'] if p['trainable']),
            'parameters': ft['parameters'],
            'checkpoint_contents_proven_by': 'literal torch.save code in original executed source; FT checkpoints not deserialized here'},
        'synthetic_loss_example': synthetic,
        'preparation_operations': {'torch_checkpoints_loaded': 1, 'derived_checkpoint_reloads': 1,
            'strict_architecture_loads': 2, 'checkpoint_saves': 1, 'neural_forwards': 0,
            'backwards': 0, 'optimizer_steps': 0},
    }
    (HERE/'EVIDENCIAS_MODELO_PERDA.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'sources': len(files), 'literal_snippets': len(snippets),
                      'architecture_loss_ast_equality': result['architecture_and_loss_same_ast_core_vs_fcs'],
                      'synthetic': synthetic,
                      'frozen_encoder_elements': result['didactic_receipt_source']['frozen_encoder_elements'],
                      'trainable_elements': result['didactic_receipt_source']['trainable_elements']}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
