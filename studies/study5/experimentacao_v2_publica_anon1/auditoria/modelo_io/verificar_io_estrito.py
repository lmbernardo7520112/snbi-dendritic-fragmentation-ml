"""Bounded checkpoint I/O only. No historical import, forward or training.

Requires Python 3.10+ and PyTorch supporting weights_only=True. No unsafe fallback.
Run with --checkpoint CHECKPOINT --core-source CORE_PY --output-dir NEW_DIR.
The two model definitions are extracted from the hash-pinned historical source by AST.
"""
import argparse
import ast
import copy
import datetime
import hashlib
import json
import platform
from pathlib import Path

EXPECTED_SOURCE_SHA256 = '0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b'
EXPECTED_ARCHITECTURE_SHA256 = 'f191616d4a0748be80633854b80ff06713e6793170cedd6fe6b81546bf25d369'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', '--source', dest='source', type=Path, required=True)
    parser.add_argument('--core-source', '--architecture', dest='architecture', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--expected-source-sha256', default=EXPECTED_SOURCE_SHA256)
    args = parser.parse_args()
    if args.output_dir:
        if args.output_dir.exists():
            raise FileExistsError('--output-dir must be a fresh directory')
        if args.output or args.receipt:
            raise ValueError('Choose --output-dir or explicit --output/--receipt')
        args.output = args.output_dir / 'B1_copia_derivada.pt'
        args.receipt = args.output_dir / 'RECIBO_IO_ESTRITO.json'
    if not args.output or not args.receipt:
        raise ValueError('Supply --output-dir or both --output and --receipt')
    source, architecture, output, receipt_path = (
        args.source.resolve(), args.architecture.resolve(), args.output.resolve(), args.receipt.resolve())
    if len({source, architecture, output, receipt_path}) != 4:
        raise ValueError('source, architecture, output and receipt must be different paths')
    if output.exists() or receipt_path.exists():
        raise FileExistsError('Use fresh output and receipt paths; preserved files are never overwritten')
    before = sha(source)
    if before != args.expected_source_sha256:
        raise ValueError('Unexpected source checkpoint SHA-256')
    if sha(architecture) != EXPECTED_ARCHITECTURE_SHA256:
        raise ValueError('Unexpected architecture source SHA-256')
    import torch
    from torch import nn
    from torch.nn import functional as F
    tree = ast.parse(architecture.read_text())
    nodes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name in {'Block', 'Model'}]
    if {node.name for node in nodes} != {'Block', 'Model'}:
        raise ValueError('Exact Block and Model definitions required')
    namespace = {'nn': nn, 'F': F, 'torch': torch}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(architecture), 'exec'), namespace)

    def deny_forward(*unused_args, **unused_kwargs):
        raise RuntimeError('Neural forward forbidden in this I/O-only verification')

    # Retain exact constructors/state keys; prevent invocation of the historical forward.
    namespace['Model'].forward = deny_forward
    first = namespace['Model'](3).cpu().eval().requires_grad_(False)
    second = namespace['Model'](3).cpu().eval().requires_grad_(False)
    for model in (first, second):
        for module in model.modules():
            module.register_forward_pre_hook(deny_forward)
    # The restricted deserializer is mandatory; errors propagate without allowlisting/fallback.
    state = torch.load(source, weights_only=True, map_location='cpu')
    if not isinstance(state, dict) or not state or not all(isinstance(k, str) and isinstance(v, torch.Tensor) for k, v in state.items()):
        raise TypeError('Expected nonempty flat tensor state_dict')
    first_result = first.load_state_dict(state, strict=True)
    if first_result.missing_keys or first_result.unexpected_keys:
        raise ValueError('Strict initial architecture load failed')
    derived_state = first.state_dict()
    # Keep the original state_dict metadata/provenance; no optimizer or RNG is invented.
    if hasattr(state, '_metadata'):
        derived_state._metadata = copy.deepcopy(state._metadata)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream:
        torch.save(derived_state, stream)
    reloaded = torch.load(output, weights_only=True, map_location='cpu')
    second_result = second.load_state_dict(reloaded, strict=True)
    if second_result.missing_keys or second_result.unexpected_keys:
        raise ValueError('Strict reload failed')
    if list(state) != list(reloaded) or list(state) != list(second.state_dict()):
        raise ValueError('Tensor names/order differ')
    comparisons = []
    for name in state:
        a, b, c = state[name], reloaded[name], second.state_dict()[name]
        same_shape = a.shape == b.shape == c.shape
        same_dtype = a.dtype == b.dtype == c.dtype
        same_value = torch.equal(a, b) and torch.equal(a, c)
        if not (same_shape and same_dtype and same_value):
            raise ValueError('Tensor mismatch: ' + name)
        comparisons.append({'name': name, 'shape': list(a.shape), 'dtype': str(a.dtype),
                            'equal_shape': same_shape, 'equal_dtype': same_dtype, 'equal_values': same_value})
    after = sha(source)
    if before != after:
        raise ValueError('Source checkpoint changed')
    result = {
        'kind': 'AUTHORIZED_BOUNDED_STRICT_CHECKPOINT_IO_NO_NEURAL_EXECUTION',
        'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'status': 'PASS', 'source': str(source), 'source_sha256_before': before,
        'source_sha256_after': after, 'source_unchanged': True,
        'architecture_source': str(architecture), 'architecture_sha256': sha(architecture),
        'architecture': 'historical core.Model(channels=3), B1',
        'origin': 'SEGMENTATION_SCOPE_1/B1/best.pt; preserved copy B1_historica.pt',
        'derived_checkpoint': str(output), 'derived_sha256': sha(output),
        'strict_initial_load': True, 'strict_reload': True,
        'safe_deserializer': 'torch.load(weights_only=True, map_location=cpu)',
        'historical_modules_imported': [], 'model_definitions_selected_by_ast': ['Block', 'Model'],
        'tensor_count': len(comparisons), 'parameter_elements': sum(v.numel() for v in state.values()),
        'key_names_shapes_dtypes_values_equal': True,
        'state_dict_metadata_equal': getattr(state, '_metadata', None) == getattr(reloaded, '_metadata', None),
        'tensors': comparisons,
        'neural_forwards': 0, 'backwards': 0, 'optimizer_steps': 0,
        'training_or_inference_executed': False,
        'limitation': 'Tensor equality does not prove output equivalence; no network output was computed.',
        'python': platform.python_version(), 'pytorch': torch.__version__, 'device': 'cpu',
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    with receipt_path.open('x') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'tensors'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
