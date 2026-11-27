"""Test the actual installed KITTI GPU overlap path and perfect-prediction AP."""
import argparse, importlib, sys, types
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);a=p.parse_args()
# Load the evaluator package directly, avoiding unrelated detector imports.
folder=a.repo.resolve()/'pcdet/datasets/kitti/kitti_object_eval_python'
pkg=types.ModuleType('_kitti_verify');pkg.__path__=[str(folder)];sys.modules[pkg.__name__]=pkg
e=importlib.import_module('_kitti_verify.eval')
b=np.array([[0.,20.,4.,2.,0.]],dtype=np.float64)
c=np.array([[0.,2.,20.,4.,2.,2.,0.]],dtype=np.float64)
np.testing.assert_allclose(e.bev_box_overlap(b,b),1.,atol=2e-4)
np.testing.assert_allclose(e.d3_box_overlap(c,c),1.,atol=2e-4)
for x,expected in [(1.,.6),(20.,0.)]:
 d=b.copy();d[:,0]+=x;np.testing.assert_allclose(e.bev_box_overlap(b,d),expected,atol=2e-4)
 d=c.copy();d[:,0]+=x;np.testing.assert_allclose(e.d3_box_overlap(c,d),expected,atol=2e-4)
d=c.copy();d[:,1]+=1.;np.testing.assert_allclose(e.d3_box_overlap(c,d),1/3,atol=2e-4)
d=c.copy();d[:,6]=np.pi/2;np.testing.assert_allclose(e.d3_box_overlap(c,d),1/3,atol=2e-4)
for angle in [-1.2,-.4,.4,1.2]:
 d=c.copy();d[:,6]=angle;np.testing.assert_allclose(e.d3_box_overlap(d,d),1.,atol=2e-4)
np.testing.assert_equal(e.bev_box_overlap(np.empty((0,5)),b).shape,(0,1))
# Enough true positives to populate the evaluator's 41 recall sample positions.
gt=[];dt=[]
for i in range(50):
 g=dict(name=np.array(['Car']),truncated=np.array([0.]),occluded=np.array([0]),
        alpha=np.array([0.]),bbox=np.array([[100.,100.,200.,200.]]),
        dimensions=np.array([[4.,2.,2.]]),location=np.array([[0.,2.,20.]]),rotation_y=np.array([0.]))
 gt.append(g);dt.append({**g,'score':np.array([.99-i*.005])})
text,values=e.get_official_eval_result(gt,dt,[0])
for metric in ['image','bev','3d']:
 for difficulty in ['easy','moderate','hard']:
  np.testing.assert_allclose(values[f'Car_{metric}/{difficulty}_R40'],100.,atol=1e-4)
print(text)
print('PASS: real GPU geometry and perfect-prediction official AP. Safe to start reevaluation.')
