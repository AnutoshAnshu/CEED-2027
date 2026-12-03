"""Cube-net folding with symbol orientation. Printed side faces the viewer; flaps fold away (behind the page)."""
import numpy as np, itertools
from vox import ROTS

def rot_axis(axis, ang):
    a = np.array(axis, float); a /= np.linalg.norm(a)
    c, s = np.cos(ang), np.sin(ang); x, y, z = a
    return np.array([[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s],
                     [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s],
                     [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]])

def fold(cells):
    """cells: list of (i,j) grid squares (i right, j up). Returns {cell: (normal, up, right)} as integer 3-vectors.
    Cube sits below the page (z<0) under the first cell."""
    cells = [tuple(c) for c in cells]; S = set(cells)
    T = {cells[0]: (np.eye(3), np.zeros(3))}   # local (u,v,w) -> world: p = R@(u,v,w) + t, local cell spans [i,i+1]x[j,j+1]
    queue = [cells[0]]
    while queue:
        c = queue.pop(0); R, t = T[c]
        for e in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            n = (c[0] + e[0], c[1] + e[1])
            if n in S and n not in T:
                # pivot: shared edge midpoint in local coords
                pivot = np.array([c[0] + 0.5 + 0.5 * e[0], c[1] + 0.5 + 0.5 * e[1], 0.0])
                axis = np.cross([0, 0, 1], [e[0], e[1], 0])
                Rf = rot_axis(axis, np.pi / 2)
                # child local -> parent local: p' = Rf@(p - pivot) + pivot
                R2 = R @ Rf; t2 = R @ (pivot - Rf @ pivot) + t
                T[n] = (R2, t2); queue.append(n)
    out = {}
    for c, (R, t) in T.items():
        nrm = np.rint(R @ [0, 0, 1]).astype(int); up = np.rint(R @ [0, 1, 0]).astype(int); rt = np.rint(R @ [1, 0, 0]).astype(int)
        out[c] = (tuple(nrm), tuple(up), tuple(rt))
    normals = {v[0] for v in out.values()}
    assert len(normals) == 6, 'not a valid net'
    return out

def cube_from_net(cells, syms):
    """syms: {cell: (symbol_id, rot)} rot = number of 90° CCW turns of the symbol as drawn in the net.
    Returns {normal: (symbol_id, up_vector_of_symbol)}"""
    F = fold(cells); cube = {}
    for c, (n, up, rt) in F.items():
        sid, r = syms[c]
        u = np.array(up); v = np.array(rt)
        # symbol drawn rotated r*90° CCW in net: its 'up' points along up rotated CCW by r steps (CCW: up -> -right)
        for _ in range(r % 4): u, v = -v, u
        cube[n] = (sid, tuple(int(x) for x in u))
    return cube

def rotate_cube(cube, M):
    return {tuple(int(x) for x in M @ np.array(n)): (s, tuple(int(x) for x in M @ np.array(u))) for n, (s, u) in cube.items()}

VIS = [(0, 0, 1), (0, -1, 0), (1, 0, 0)]   # faces visible from the standard front-right-above view

def view(cube, symmetric=()):
    out = []
    for n in VIS:
        s, u = cube[n]
        out.append((s, None if s in symmetric else u))
    return tuple(out)

def consistent(cube, target_view, symmetric=(), sym2=()):
    """Is there a rotation of cube whose visible triple equals target_view? sym2: symbols with 180° symmetry."""
    def norm_view(v):
        out = []
        for s, u in v:
            if s in symmetric: out.append((s, None))
            elif s in sym2 and u is not None: out.append((s, tuple(sorted([u, tuple(-x for x in u)]))))
            else: out.append((s, u))
        return tuple(out)
    tv = norm_view(target_view)
    return any(norm_view(view(rotate_cube(cube, M))) == tv for M in ROTS)

NETS11 = [
    [(0,1),(1,1),(2,1),(3,1),(1,2),(1,0)], [(0,1),(1,1),(2,1),(3,1),(0,2),(0,0)], [(0,1),(1,1),(2,1),(3,1),(0,2),(1,0)],
    [(0,1),(1,1),(2,1),(3,1),(0,2),(2,0)], [(0,1),(1,1),(2,1),(3,1),(0,2),(3,0)], [(0,1),(1,1),(2,1),(3,1),(1,2),(2,0)],
    [(0,0),(1,0),(1,1),(2,1),(3,1),(1,2)], [(0,0),(1,0),(1,1),(2,1),(3,1),(2,2)], [(0,0),(1,0),(1,1),(2,1),(2,2),(3,2)],
    [(0,0),(1,0),(2,0),(2,1),(3,1),(4,1)], [(0,0),(1,0),(1,1),(2,1),(3,1),(3,2)],
]
