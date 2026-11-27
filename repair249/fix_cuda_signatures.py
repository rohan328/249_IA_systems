"""Remove legacy explicit signatures from KITTI CUDA device decorators.

Preserves all geometry and uses Numba's inferred argument types. Run the
existing verify_gpu.py afterward: this patch alone is not runtime validation.
"""
import argparse
import ast
from pathlib import Path


def patch_source(source):
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    edits = []
    names = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for dec in node.decorator_list:
            if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                    and isinstance(dec.func.value, ast.Name)
                    and dec.func.value.id == 'cuda' and dec.func.attr == 'jit'):
                continue
            is_device = any(k.arg == 'device' and isinstance(k.value, ast.Constant)
                            and k.value.value is True for k in dec.keywords)
            if not is_device or not dec.args:
                continue
            if len(dec.args) != 1 or not isinstance(dec.args[0], ast.Constant) or not isinstance(dec.args[0].value, str):
                raise ValueError('Unexpected decorator signature: ' + node.name)
            replacement = 'cuda.jit(' + ', '.join(k.arg + '=' + ast.unparse(k.value) for k in dec.keywords) + ')'
            start = offsets[dec.lineno - 1] + dec.col_offset
            end = offsets[dec.end_lineno - 1] + dec.end_col_offset
            edits.append((start, end, replacement)); names.append(node.name)
    for start, end, replacement in sorted(edits, reverse=True):
        source = source[:start] + replacement + source[end:]
    new_tree = ast.parse(source)
    # Verify that only decorators changed: bodies, function arguments and imports stay identical.
    for t in (tree, new_tree):
        for n in ast.walk(t):
            if isinstance(n, ast.FunctionDef):
                n.decorator_list = []
    assert ast.dump(tree) == ast.dump(new_tree), 'Unexpected non-decorator change'
    return source, names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    args = parser.parse_args()
    target = args.repo / 'pcdet/datasets/kitti/kitti_object_eval_python/rotate_iou.py'
    original = target.read_bytes()
    modified, names = patch_source(original.decode('utf-8'))
    if not names:
        print('No explicit CUDA device signatures remain. Run verify_gpu.py.')
        return
    if len(names) != 10:
        raise SystemExit(f'Expected 10 legacy device signatures; found {len(names)}. No changes made.')
    backup = target.with_name('rotate_iou.py.before_signature_repair')
    if backup.exists() and backup.read_bytes() != original:
        raise SystemExit('A different backup exists. No changes made.')
    backup.write_bytes(original)
    target.write_bytes(modified.encode('utf-8'))
    print('Updated 10 device decorators:', ', '.join(names))
    print('Backup:', backup)
    print('Geometry unchanged. Now run repair249/verify_gpu.py in a fresh Python process.')


if __name__ == '__main__':
    main()
