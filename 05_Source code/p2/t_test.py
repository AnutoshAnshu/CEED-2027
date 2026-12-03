import time, sys; sys.path.insert(0,'.')
from rlib import *
import trimesh
t=time.time()
b = trimesh.creation.box(extents=(4,3,2)); b.apply_translation((0,0,1))
cut = trimesh.creation.box(extents=(2.2,3.2,1.2)); cut.apply_translation((1.0,0,1.6))
hole = trimesh.creation.cylinder(radius=0.5, height=5, sections=48); hole.apply_translation((-1.0,0,1))
solid = b.difference(cut).difference(hole)
print('watertight', solid.is_watertight, 'faces', len(solid.faces))
reset(res=(700,700), samples=16)
ob = add_mesh(solid, 'part', mat('m',(0.93,0.93,0.95)), smooth=True)
lights(); ground(); 
cam = camera(target=(0,0,1), direction=iso_dir(40,32), ortho=True)
fit_ortho(cam,[ob])
freestyle(thickness=1.8, crease=150)
render('test_part')
print('t', time.time()-t)
