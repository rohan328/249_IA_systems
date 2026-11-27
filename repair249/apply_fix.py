"""Restore the official evaluator, preserving all other compatibility fixes."""
import argparse, hashlib, json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--repo',required=True,type=Path)
a=p.parse_args(); root=Path(__file__).resolve().parent
m=json.loads((root/'repair_manifest.json').read_text()); target=a.repo/m['target']
digest=lambda b:hashlib.sha256(b).hexdigest()
data=target.read_bytes(); replacement=(root/'eval.py.restored').read_bytes()
assert digest(replacement)==m['restored_sha256'], 'Repair payload hash mismatch'
if digest(data)==m['restored_sha256']:
 print('Already repaired:',target)
elif digest(data)!=m['broken_sha256']:
 raise SystemExit('Evaluator differs from the inspected history. Stopped without changing it.')
else:
 backup=target.with_name('eval.py.before_249_repair')
 if backup.exists() and backup.read_bytes()!=data:
  raise SystemExit('A different backup already exists. Stopped.')
 backup.write_bytes(data);target.write_bytes(replacement)
 print('Restored:',target,'\nBackup:',backup)
print('Next: run verify_gpu.py before evaluation. rotate_iou.py remains unchanged.')
