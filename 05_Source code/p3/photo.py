"""Photoreal product renders (Cycles + HDRI) for materials/manufacturing questions. Run: bvenv python photo.py OUT N"""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import sys, os, json, math, numpy as np
sys.path.insert(0, (CEED_ROOT + '/p2'))
import bpy, trimesh
from rlib import reset, add_mesh, camera, iso_dir, fit_ortho, render
from PIL import Image
HDR = bpy.utils.system_resource('DATAFILES', path='studiolights/world') + '/'

def world(hdr, strength=1.0):
    w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear()
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDR + hdr)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])

def pmat(name, kind, color):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    if kind == 'wood':
        tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 2.2; wv.inputs['Distortion'].default_value = 6
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.32, 0.17, 0.07, 1); ramp.color_ramp.elements[1].color = (0.62, 0.38, 0.18, 1)
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.45
    elif kind == 'glass':
        p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.02; p.inputs['IOR'].default_value = 1.45
    elif kind == 'metal':
        p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.18
    elif kind == 'castiron':
        p.inputs['Metallic'].default_value = 0.85; p.inputs['Roughness'].default_value = 0.75
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35
        nt.links.new(nz.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], p.inputs['Normal'])
    elif kind == 'ceramic':
        p.inputs['Roughness'].default_value = 0.08; p.inputs['Coat Weight'].default_value = 0.6
    elif kind == 'terracotta':
        p.inputs['Roughness'].default_value = 0.85
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15
        nt.links.new(nz.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], p.inputs['Normal'])
    elif kind == 'clearplastic':
        p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.05; p.inputs['IOR'].default_value = 1.57
    else:  # plastic
        p.inputs['Roughness'].default_value = 0.38
    return m

def lathe(profile, sections=128):
    return trimesh.creation.revolve(np.array(profile), sections=sections)

def products(rng):
    U = lambda a, b: float(rng.uniform(a, b))
    k = rng.choice(['bowl', 'vase', 'bottle', 'pan', 'tumbler', 'top', 'kettle', 'rollingpin', 'matka', 'bucket', 'pet'])
    if k == 'matka':
        prof = [(0, 0), (0.35, 0), (0.85, 0.35), (1.0, 0.75), (0.85, 1.2), (0.42, 1.45), (0.4, 1.6), (0.5, 1.68), (0.44, 1.7), (0.34, 1.6), (0.36, 1.45), (0.8, 1.2), (0.95, 0.75), (0.8, 0.38), (0.32, 0.05), (0, 0.05)]
        return lathe(prof), 'terracotta', (0.62, 0.3, 0.18), 'a round terracotta water pot (matka) with faint horizontal ridges from the maker\'s fingers', "Throwing on a potter's wheel", ['Injection moulding', 'Die casting', 'Blow moulding']
    if k == 'bucket':
        prof = [(0, 0), (0.7, 0), (0.9, 1.3), (0.97, 1.32), (0.97, 1.38), (0.86, 1.38), (0.66, 0.06), (0, 0.06)]
        m = lathe(prof); hd = trimesh.creation.torus(0.88, 0.035, major_sections=64, minor_sections=12); hd.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0])); hd.apply_scale((1, 1, 0.9)); hd.apply_translation((0, 0, 1.3))
        col = [(0.85, 0.15, 0.15), (0.1, 0.45, 0.8), (0.95, 0.75, 0.1)][rng.integers(3)]
        return trimesh.util.concatenate([m, hd]), 'plastic', col, 'a plastic bucket with a tapered body, a thick rim and a thin uniform wall', 'Injection moulding', ['Blow moulding', 'Sand casting', 'Glass blowing']
    if k == 'pet':
        h = U(2.0, 2.4); prof = [(0, 0), (0.5, 0), (0.55, 0.12), (0.55, h * 0.45), (0.5, h * 0.5), (0.55, h * 0.55), (0.55, h * 0.65), (0.2, h * 0.88), (0.2, h), (0, h)]
        return lathe(prof), 'clearplastic', (0.85, 0.95, 1.0), 'a clear, thin-walled PET drinking-water bottle', 'Stretch blow moulding', ['Injection moulding of the whole bottle', 'Glass blowing', 'Extrusion']
    if k == 'bowl':
        r = U(1.0, 1.3); prof = [(0, 0), (0.45, 0), (0.5, 0.05), (r * 0.95, 0.55), (r, 0.7), (r - 0.06, 0.7), (r * 0.9, 0.56), (0.42, 0.1), (0, 0.1)]
        return lathe(prof), 'wood', (0.5, 0.3, 0.15), 'a wooden fruit bowl, round and symmetric, with fine circular tool marks', 'Turning on a lathe', ['Injection moulding', 'Sand casting', 'Blow moulding']
    if k == 'vase':
        h = U(1.6, 2.2); prof = [(0, 0), (0.5, 0), (0.75, 0.4), (0.8, 0.9), (0.35, h * 0.8), (0.28, h), (0.32, h + 0.05), (0.24, h + 0.05), (0.2, h * 0.8), (0.72, 0.9), (0.68, 0.45), (0.44, 0.06), (0, 0.06)]
        return lathe(prof), 'glass', (0.85, 0.95, 0.9), 'a clear glass vase with a smooth, seamless, slightly irregular body', 'Glass blowing', ['Injection moulding', 'Sand casting', 'Extrusion']
    if k == 'bottle':
        h = U(1.8, 2.3); prof = [(0, 0), (0.55, 0), (0.6, 0.08), (0.6, h * 0.6), (0.22, h * 0.85), (0.2, h), (0, h)]
        col = [(0.1, 0.35, 0.75), (0.85, 0.85, 0.82), (0.9, 0.5, 0.1), (0.2, 0.6, 0.3)][rng.integers(4)]
        return lathe(prof), 'plastic', col, 'a hollow plastic shampoo bottle with a narrow neck and thin walls', 'Blow moulding', ['Injection moulding only', 'Rotational moulding of a solid block', 'Forging']
    if k == 'pan':
        r = U(1.1, 1.3); prof = [(0, 0), (r * 0.85, 0), (r, 0.35), (r - 0.08, 0.35), (r * 0.82, 0.08), (0, 0.08)]
        m = lathe(prof); hd = trimesh.creation.box(extents=(1.3, 0.22, 0.12)); hd.apply_translation((r + 0.6, 0, 0.3)); m = trimesh.util.concatenate([m, hd])
        return m, 'castiron', (0.12, 0.12, 0.13), 'a heavy, thick cast-iron frying pan with a slightly rough, grainy surface', 'Sand casting', ['Deep drawing of thin sheet', 'Blow moulding', 'Lathe turning of wood']
    if k == 'tumbler':
        h = U(1.0, 1.3); prof = [(0, 0), (0.5, 0), (0.62, h), (0.58, h), (0.47, 0.05), (0, 0.05)]
        return lathe(prof), 'metal', (0.85, 0.86, 0.88), 'a seamless stainless-steel tumbler pressed from one flat sheet, with thin uniform walls', 'Deep drawing', ['Sand casting', 'Glass blowing', 'Injection moulding']
    if k == 'top':
        prof = [(0, 0), (0.12, 0.15), (0.75, 0.6), (0.78, 0.75), (0.25, 0.95), (0.12, 1.4), (0.0, 1.45)]
        return lathe(prof), 'wood', (0.6, 0.35, 0.15), 'a traditional spinning top made of wood', 'Turning on a lathe', ['Injection moulding', 'Die casting', 'Blow moulding']
    if k == 'kettle':
        prof = [(0, 0), (0.85, 0), (0.95, 0.4), (0.9, 0.9), (0.45, 1.15), (0.0, 1.2)]
        return lathe(prof), 'metal', (0.9, 0.9, 0.92), 'a polished, seamless steel kettle body formed from a single sheet', 'Deep drawing (or metal spinning)', ['Sand casting', 'Rotational moulding', 'Extrusion']
    prof = [(0, 0), (0.18, 0), (0.18, 0.7), (0.32, 0.9), (0.32, 2.7), (0.18, 2.9), (0.18, 3.6), (0, 3.6)]
    m = lathe(prof); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    return m, 'wood', (0.65, 0.45, 0.25), 'a wooden rolling pin (belan) with round handles', 'Turning on a lathe', ['Injection moulding', 'Extrusion', 'Sand casting']

def scene(rng, path):
    sc = reset(res=(640, 500), samples=28)
    try:
        sc.cycles.use_denoising = True
    except Exception: pass
    sc.render.film_transparent = False; sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [v for v in ['Filmic']] else 'Standard'
    try: sc.view_settings.view_transform = 'AgX'
    except Exception: pass
    world(rng.choice(['studio.exr', 'interior.exr', 'courtyard.exr']), U := float(rng.uniform(0.9, 1.4)))
    m, kind, col, desc, ans, wrong = products(rng)
    m.apply_translation((0, 0, -m.bounds[0][2]))
    ob = add_mesh(m, 'p', pmat('pm', kind, col), smooth=True)
    tbl = trimesh.creation.box(extents=(30, 30, 0.2)); tbl.apply_translation((0, 0, -0.1))
    tcol = [(0.75, 0.72, 0.68), (0.35, 0.25, 0.18), (0.9, 0.9, 0.9)][rng.integers(3)]
    add_mesh(tbl, 't', pmat('tm', 'plastic', tcol))
    bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
    cam.data.lens = 55; c = m.bounds.mean(axis=0); dist = float(np.linalg.norm(m.extents)) * 2.6
    az, el = math.radians(rng.uniform(20, 70)), math.radians(rng.uniform(18, 30))
    cam.location = (c[0] + dist * math.cos(el) * math.sin(az), c[1] - dist * math.cos(el) * math.cos(az), c[2] + dist * math.sin(el))
    from mathutils import Vector
    d = Vector(tuple(c)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    return desc, ans, wrong

if __name__ == '__main__':
    out = sys.argv[1]; N = int(sys.argv[2]); os.makedirs(out, exist_ok=True)
    for i in range(N):
        d = f'{out}/{i:03d}'; os.makedirs(d, exist_ok=True)
        if os.path.exists(f'{d}/MAT_photo.json'): continue
        rng = np.random.default_rng([i, 77])
        try:
            desc, ans, wrong = scene(rng, f'{d}/q.png')
            opts = [ans] + wrong
            q = dict(sec='MCQ', mod='M8', cat='MAT', q=f'The photograph shows {desc}. Which manufacturing process most likely made it?', figs=['q.png'],
                     opts_txt=opts, ans=0, t=40, exp=f'{ans}. Read the clues: symmetry and circular tool marks point to turning; thin seamless hollow plastic with a narrow neck points to blow moulding; seamless glass points to blowing; thick grainy metal points to casting; thin seamless sheet metal points to deep drawing or spinning.')
            json.dump(q, open(f'{d}/MAT_photo.json', 'w'), indent=1); print('OK', i, ans, flush=True)
        except Exception as e:
            print('FAIL', i, type(e).__name__, str(e)[:120], flush=True); open(f'{d}/FAIL', 'w').write(str(e))
