import sys; sys.path.insert(0,'.')
from rlib import *
import time; t=time.time()
cells=[(0,0,0),(1,0,0),(2,0,0),(0,1,0),(0,1,1),(0,0,1),(0,0,2),(1,1,0)]
reset_tech((600,600))
ob = tech_mesh(voxels_mesh(cells), 'stack')
cam = camera(target=(1.5,1,1), direction=iso_dir(35,30)); fit_ortho(cam,[ob],1.25)
freestyle(thickness=2.2, crease=60)
p=render('t_tech')
x,y=project(cam,(3,0,0))
annotate(p, labels=[(x+20,y+10,'P')])
print(time.time()-t)
