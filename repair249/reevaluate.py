"""Reevaluate existing collections and monitors into a fresh correction directory."""
import argparse,sys,json,hashlib,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--project',required=True,type=Path);p.add_argument('--settings',type=Path)
p.add_argument('--output',required=True,type=Path);a=p.parse_args()
project=a.project.resolve(); settings=a.settings or project/'run.json'
s=json.loads(settings.read_text()); output=a.output.resolve(); source=Path(s['output']); repo=Path(s['openpcdet'])
if output.exists(): raise SystemExit('Choose a new output directory; earlier results will be preserved.')
m=json.loads((Path(__file__).parent/'repair_manifest.json').read_text())
evaluator=repo/m['target']
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
if sha(evaluator)!=m['restored_sha256']: raise SystemExit('Apply the evaluator repair first.')
for det in ['voxelnext','pointpillars']:
 for rel in ['collection/candidates.csv.gz','collection/frames.json','collection/manifest.json','fitted/models.joblib','fitted/thresholds.json','fitted/fit_manifest.json']:
  if not (source/det/rel).is_file(): raise SystemExit(f'Missing required input: {source/det/rel}')
subprocess.run([sys.executable,str(Path(__file__).parent/'verify_gpu.py'),'--repo',str(repo)],check=True)
sys.path.insert(0,str(project/'src'));sys.path.insert(0,str(repo))
from sparse_trust.experiment import evaluate_experiment
from sparse_trust.reporting import build_report
from sparse_trust.comparison import compare_backbones
output.mkdir(parents=True)
(output/'correction_provenance.json').write_text(json.dumps({'reason':'Repair incorrect CPU overlap implementation in 92c0c8f','original_artifacts':str(source),'settings':str(settings),'evaluator_sha256':sha(evaluator),'rotate_iou_sha256':sha(evaluator.with_name('rotate_iou.py')),'detectors_retrained':False,'monitors_refitted':False},indent=2))
for det in ['voxelnext','pointpillars']:
 evaluate_experiment(source/det/'collection',source/det/'fitted',output/det/'results')
 build_report(source/det/'collection',output/det/'results',output/det/'report')
compare_backbones(output/'voxelnext/results',output/'pointpillars/results',output/'comparison')
print('Corrected reports:',output)
