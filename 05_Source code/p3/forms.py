"""Abstract forms for Part B Q4 (Form Sensitivity). Run with bvenv python: python forms.py OUTDIR N [sketch_every]"""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import sys, os, math, numpy as np
sys.path.insert(0, (CEED_ROOT + '/p2'))
import bpy, trimesh, rlib
from rlib import *
from rlib import _LDIR

def to_trimesh(ob):
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    V = np.array([ob.matrix_world @ v.co for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles])
    ev.to_mesh_clear(); bpy.data.objects.remove(ob, do_unlink=True)
    return trimesh.Trimesh(V, F, process=True)

def prim(kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0)):
    if kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
    elif kind == 'sphere': bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=loc)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=2, vertices=96, location=loc)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(radius1=1, radius2=0.25, depth=2, vertices=96, location=loc)
    elif kind == 'torus': bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.35, major_segments=96, minor_segments=32, location=loc)
    ob = bpy.context.active_object; ob.scale = scale; ob.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return ob

def boolean(a, b, op):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = a; bpy.ops.object.modifier_apply(modifier='b')
    bpy.data.objects.remove(b, do_unlink=True); return a

def bevel(ob, w=0.06, seg=4):
    m = ob.modifiers.new('bv', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='bv'); return ob

def form(rng):
    r = rng.choice(['scoop', 'lathe', 'twist', 'blob', 'bend', 'cut', 'stack'])
    U = lambda a, b: float(rng.uniform(a, b))
    if r == 'scoop':
        a = prim('cube', scale=(U(0.8, 1.3), U(0.6, 1.0), U(0.6, 1.1)))
        b = prim('sphere', loc=(U(-0.6, 0.6), U(-0.9, -0.3), U(0.4, 1.1)), scale=(U(0.6, 1.0),) * 3)
        a = boolean(a, b, 'DIFFERENCE'); a = bevel(a, 0.05)
    elif r == 'lathe':
        n = 7; zs = np.linspace(0, 2.2, n); rs = np.clip(np.cumsum(rng.normal(0, 0.28, n)) + U(0.5, 0.9), 0.15, 1.2); rs[0] = max(rs[0], 0.5)
        prof = np.c_[np.r_[0, rs, 0], np.r_[0, zs, zs[-1]]]
        from scipy.interpolate import make_interp_spline
        t = np.linspace(0, 1, n); s = make_interp_spline(t, rs, k=3); tt = np.linspace(0, 1, 60)
        rr = np.clip(s(tt), 0.1, 1.3); zz = np.linspace(0, 2.2, 60)
        prof = np.c_[np.r_[0, rr, 0], np.r_[0, zz, 2.2]]
        tm = trimesh.creation.revolve(prof, sections=96); tm.apply_translation((0, 0, -1.1)); return tm, r
    elif r == 'twist':
        k = rng.choice(['cube', 'cyl']); a = prim('cube', scale=(U(0.4, 0.7), U(0.4, 0.7), U(1.0, 1.5))) if k == 'cube' else prim('cyl', scale=(0.7, 0.45, 1.3))
        bpy.context.view_layer.objects.active = a
        m = a.modifiers.new('s', 'SUBSURF'); m.levels = 0; m.subdivision_type = 'SIMPLE'
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=24); bpy.ops.object.mode_set(mode='OBJECT')
        t = a.modifiers.new('t', 'SIMPLE_DEFORM'); t.deform_method = 'TWIST'; t.angle = math.radians(U(60, 160)); t.deform_axis = 'Z'
    elif r == 'blob':
        a = prim('sphere', scale=(U(0.7, 1.1), U(0.6, 0.9), U(0.5, 0.8)))
        for _ in range(int(rng.integers(1, 3))):
            b = prim('sphere', loc=(U(-0.8, 0.8), U(-0.5, 0.5), U(0.2, 0.9)), scale=(U(0.35, 0.6), U(0.35, 0.6), U(0.35, 0.7))); a = boolean(a, b, 'UNION')
        m = a.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.04
        m2 = a.modifiers.new('sm', 'SMOOTH'); m2.factor = 1.0; m2.iterations = 25
    elif r == 'bend':
        a = prim('cyl', scale=(U(0.25, 0.45), U(0.25, 0.45), U(1.6, 2.2)))
        bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=30); bpy.ops.object.mode_set(mode='OBJECT')
        t = a.modifiers.new('t', 'SIMPLE_DEFORM'); t.deform_method = 'BEND'; t.angle = math.radians(U(120, 250)); t.deform_axis = 'X'
    elif r == 'cut':
        a = prim('cyl', scale=(U(0.7, 1.0), U(0.7, 1.0), U(0.8, 1.2)))
        b = prim('cube', loc=(U(0.4, 0.9), 0, U(0.5, 1.0)), rot=(0, U(0.3, 0.9), U(0, 1.0)), scale=(1, 1.5, 1)); a = boolean(a, b, 'DIFFERENCE')
        c = prim('cyl', loc=(0, 0, 0), scale=(U(0.25, 0.45),) * 2 + (2,)); a = boolean(a, c, 'DIFFERENCE'); a = bevel(a, 0.04)
    else:
        a = prim('cube', scale=(1.0, 0.7, 0.18))
        b = prim('cone', loc=(U(-0.3, 0.3), 0, 0.9), scale=(U(0.4, 0.6), U(0.4, 0.6), 0.75)); a = boolean(a, b, 'UNION')
        c = prim('torus', loc=(0, 0, U(1.3, 1.6)), scale=(0.5, 0.5, 0.5), rot=(U(0.8, 1.6), 0, 0)); a = boolean(a, c, 'UNION'); a = bevel(a, 0.03)
    return to_trimesh(a), r

if __name__ == '__main__':
    out = sys.argv[1]; N = int(sys.argv[2]); every = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    os.makedirs(out, exist_ok=True)
    for i in range(N):
        path = f'{out}/form_{i:03d}.png'
        if os.path.exists(path): continue
        rng = np.random.default_rng([i, 4242])
        try:
            reset_tech((760, 760))
            tm, r = form(rng)
            if not tm.is_watertight and r != 'lathe': tm.fill_holes()
            rlib.SKETCH = (i % every == 1)
            ob = tech_mesh(tm, 'f', buckets=28, lo=0.28)
            cam = camera(target=tuple(tm.centroid), direction=iso_dir(float(rng.uniform(20, 60)), float(rng.uniform(18, 35)))); fit_ortho(cam, [ob], 1.15)
            freestyle(thickness=2.0, crease=120)
            render('x', path); finish(path)
            print('OK', i, r, flush=True)
        except Exception as e:
            print('FAIL', i, type(e).__name__, str(e)[:100], flush=True)
