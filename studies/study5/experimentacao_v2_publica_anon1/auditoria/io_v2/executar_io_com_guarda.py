"""Run the unchanged safe verifier with observed bounded CPU I/O counts.

This audit wrapper adds no model computation or checkpoint loads of its own.
The original verifier and architecture must retain their pinned hashes.
"""
import argparse
import datetime
import hashlib
import json
import runpy
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--script', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--core-source', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--audit-receipt', type=Path, required=True)
    args = parser.parse_args()
    if args.audit_receipt.exists():
        raise FileExistsError('Audit receipt must be new')
    digest = hashlib.sha256(args.script.read_bytes()).hexdigest()
    if digest != '04fa78d6b12f9a5d19d2cc7aa6839c0bb26a766cdea65d29b76b2de94ee83ff6':
        raise ValueError('Unexpected safe verifier hash')
    import torch
    counters = dict(restricted_cpu_loads=0, strict_architecture_loads=0,
                    checkpoint_saves=0, neural_forward_attempts=0,
                    backward_attempts=0, optimizer_construction_attempts=0)
    load_events = []
    original_load = torch.load
    original_save = torch.save
    original_state_load = torch.nn.Module.load_state_dict

    def restricted_load(path, *positional, **kwargs):
        if positional or kwargs.get('weights_only') is not True or kwargs.get('map_location') != 'cpu':
            raise RuntimeError('Only explicit weights_only=True, map_location=cpu allowed')
        counters['restricted_cpu_loads'] += 1
        load_events.append(str(Path(path).resolve()))
        return original_load(path, **kwargs)

    def observed_save(*positional, **kwargs):
        counters['checkpoint_saves'] += 1
        return original_save(*positional, **kwargs)

    def strict_state_load(model, state_dict, *positional, **kwargs):
        if positional or kwargs.get('strict') is not True:
            raise RuntimeError('Only explicit strict=True architecture loading allowed')
        counters['strict_architecture_loads'] += 1
        return original_state_load(model, state_dict, **kwargs)

    def forbid_forward(*unused_args, **unused_kwargs):
        counters['neural_forward_attempts'] += 1
        raise RuntimeError('All module calls forbidden in preparation I/O audit')

    def forbid_backward(*unused_args, **unused_kwargs):
        counters['backward_attempts'] += 1
        raise RuntimeError('Backward forbidden in preparation I/O audit')

    def forbid_optimizer(*unused_args, **unused_kwargs):
        counters['optimizer_construction_attempts'] += 1
        raise RuntimeError('Optimizer construction forbidden in preparation I/O audit')

    torch.load = restricted_load
    torch.save = observed_save
    torch.nn.Module.load_state_dict = strict_state_load
    torch.nn.Module._call_impl = forbid_forward
    torch.Tensor.backward = forbid_backward
    torch.autograd.backward = forbid_backward
    torch.optim.Optimizer.__init__ = forbid_optimizer
    sys.argv = [str(args.script), '--checkpoint', str(args.checkpoint),
                '--core-source', str(args.core_source), '--output-dir', str(args.output_dir)]
    runpy.run_path(str(args.script), run_name='__main__')
    expected = dict(restricted_cpu_loads=2, strict_architecture_loads=2,
                    checkpoint_saves=1, neural_forward_attempts=0,
                    backward_attempts=0, optimizer_construction_attempts=0)
    if counters != expected:
        raise RuntimeError(f'Unexpected observed operations: {counters}')
    result = dict(status='PASS', phase='PREPARACAO_V2_IO_OPCIONAL',
                  utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  observed=counters, checkpoint_load_paths=load_events,
                  verifier_sha256=digest, executable=sys.executable,
                  neural_forwards=0, backwards=0, optimizer_steps=0,
                  limitation='Only state_dict I/O was tested; no output equivalence or notebook execution claim.')
    with args.audit_receipt.open('x') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
