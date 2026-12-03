"""Voxel solids: exact geometry + Blender objects."""
import itertools, numpy as np, bpy
from rlib import flat_mat, _LDIR

DIRS = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]

def norm(cells):
    cells = [tuple(c) for c in cells]
    m = np.min(np.array(cells), axis=0)
    return frozenset(tuple(int(v) for v in np.array(c) - m) for c in cells)

def rotations24():
    mats = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            M = np.zeros((3, 3), int)
            for i in range(3): M[i, perm[i]] = signs[i]
            if round(np.linalg.det(M)) == 1: mats.append(M)
    return mats
ROTS = rotations24()

def apply(M, cells):
    return norm([tuple(M @ np.array(c)) for c in cells])

def canon(cells):
    return min(tuple(sorted(apply(M, cells))) for M in ROTS)

def mirror(cells, axis=0):
    out = []
    for c in cells:
        c = list(c); c[axis] = -c[axis]; out.append(tuple(c))
    return norm(out)

def is_chiral(cells):
    return canon(cells) != canon(mirror(cells))

def exposed_faces(cells):
    S = set(cells); faces = []
    for c in S:
        for d in DIRS:
            n = (c[0]+d[0], c[1]+d[1], c[2]+d[2])
            if n not in S: faces.append((c, d))
    return faces

def face_quad(c, d):
    x, y, z = c
    ax = [i for i in range(3) if d[i] != 0][0]; s = d[ax]
    base = [x, y, z]; base[ax] += 1 if s > 0 else 0
    u, v = [i for i in range(3) if i != ax]
    pts = []
    for du, dv in [(0,0),(1,0),(1,1),(0,1)]:
        p = list(base); p[u] += du; p[v] += dv; pts.append(tuple(p))
    # orient CCW seen from outside
    a, b, cc = np.array(pts[0]), np.array(pts[1]), np.array(pts[2])
    if np.dot(np.cross(b - a, cc - a), np.array(d)) < 0: pts = pts[::-1]
    return pts

def planar_surfaces(cells):
    """Connected groups of coplanar exposed faces (same normal, same plane, edge-adjacent)."""
    faces = exposed_faces(cells)
    idx = {f: i for i, f in enumerate(faces)}
    parent = list(range(len(faces)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for (c, d) in faces:
        ax = [i for i in range(3) if d[i] != 0][0]
        for k in range(3):
            if k == ax: continue
            for s in (1, -1):
                n = list(c); n[k] += s; n = tuple(n)
                if (n, d) in idx: parent[find(idx[(c, d)])] = find(idx[(n, d)])
    groups = {}
    for i, f in enumerate(faces): groups.setdefault(find(i), []).append(f)
    return list(groups.values())

def blender_voxels(cells, name='vox', mode='cubes', base=(0.97, 0.97, 1.0), lo=0.42, hi=1.0, loc=(0,0,0), face_colors=None, light=None):
    """mode 'cubes': every unit-cube edge marked (Freestyle edge marks). 'solid': crease lines only.
    face_colors: dict face->(r,g,b) flat colours (ID renders)."""
    L = np.array(light) if light is not None else _LDIR
    faces = exposed_faces(cells)
    verts = {}; vlist = []; polys = []; mats_idx = []
    mats = []; matkey = {}
    def vid(p):
        if p not in verts: verts[p] = len(vlist); vlist.append(p)
        return verts[p]
    for (c, d) in faces:
        q = face_quad(c, d)
        polys.append([vid(p) for p in q])
        if face_colors is not None:
            col = face_colors[(c, d)]
        else:
            t = lo + (hi - lo) * (np.dot(np.array(d, float), L) + 1) / 2
            col = tuple(min(1, base[k] * t) for k in range(3))
        key = tuple(round(x, 4) for x in col)
        if key not in matkey:
            matkey[key] = len(mats); mats.append(flat_mat(f'{name}_{len(mats)}', key))
        mats_idx.append(matkey[key])
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vlist], [], polys); me.update()
    for m in mats: me.materials.append(m)
    for p, mi in zip(me.polygons, mats_idx): p.material_index = mi
    if mode == 'cubes':
        for e in me.edges: e.use_freestyle_mark = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.location = loc
    return ob

def enable_edge_marks():
    fs = bpy.context.view_layer.freestyle_settings
    for ls in fs.linesets: ls.select_edge_mark = True
