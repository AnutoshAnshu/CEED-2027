from common import *
cells = norm([(0,0,0),(1,0,0),(2,0,0),(0,1,0),(0,1,1),(0,0,1),(0,0,2),(1,1,0)])
groups = planar_surfaces(cells)
print('surfaces', len(groups))
c = id_render(cells, groups, iso_dir(35,30))
print(sorted(c, reverse=True))
