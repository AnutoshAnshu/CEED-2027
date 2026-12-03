"""Render library for CEED Paper 2: Blender (bpy) headless + trimesh geometry."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import bpy, math, numpy as np, trimesh, os
from mathutils import Vector

OUT = (CEED_ROOT + '/p2/img')
SKETCH = False
os.makedirs(OUT, exist_ok=True)

def reset(res=(800, 800), samples=24, transparent=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('W'); sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 0.85
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    return sc

def mat(name, color=(0.92, 0.92, 0.92), rough=0.6, emission=None, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    if emission is not None:
        b.inputs['Emission Color'].default_value = (*emission, 1)
        b.inputs['Emission Strength'].default_value = 1.0
    return m

def flat_mat(name, color):
    """Unlit flat colour (for line-art fills / diagrams)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = 1
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    return m

def add_mesh(tm, name='obj', material=None, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0), face_mats=None, mats=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in tm.vertices], [], [tuple(f) for f in tm.faces])
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mats:
        for m in mats: me.materials.append(m)
        if face_mats is not None:
            for p, mi in zip(me.polygons, face_mats): p.material_index = int(mi)
    elif material: me.materials.append(material)
    for p in me.polygons: p.use_smooth = smooth
    if smooth:
        # auto-smooth by angle: mark sharp edges so cylinders shade smooth but boxes stay crisp
        try:
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        except Exception:
            pass
    ob.location = loc; ob.rotation_euler = rot
    return ob

def camera(target=(0, 0, 0), direction=(1, -1, 0.82), ortho=True, scale=6.0, dist=30, lens=50):
    cam = bpy.data.cameras.new('Cam')
    cam.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.ortho_scale = scale
    else: cam.lens = lens
    ob = bpy.data.objects.new('Cam', cam); bpy.context.collection.objects.link(ob)
    d = Vector(direction).normalized()
    ob.location = Vector(target) + d * dist
    look = Vector(target) - ob.location
    ob.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    cam.clip_end = 1000
    return ob


def iso_dir(az=45, el=35.264):
    a, e = math.radians(az), math.radians(el)
    return (math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))

def lights(strength=1.0, sun_dir=(-0.5, -0.9, 1.4), sun_strength=2.2, shadows=True, soft=4.0):
    s = bpy.data.lights.new('Sun', 'SUN'); s.energy = sun_strength * strength; s.angle = math.radians(soft)
    so = bpy.data.objects.new('Sun', s); bpy.context.collection.objects.link(so)
    so.rotation_euler = Vector(sun_dir).normalized().to_track_quat('Z', 'Y').to_euler()
    if not shadows: s.use_shadow = False
    return so

def freestyle(thickness=1.6, crease=140, hidden=False, color=(0.05, 0.05, 0.06), only_silhouette=False):
    sc = bpy.context.scene
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    sc.render.line_thickness = thickness
    vl = bpy.context.view_layer
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(crease)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('L')
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new('Line')
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = not only_silhouette
    ls.linestyle.color = color; ls.linestyle.thickness = thickness
    if SKETCH:
        st = ls.linestyle; st.color = (0.17, 0.17, 0.19); st.thickness = thickness * 0.9
        st.chaining = 'SKETCHY'; st.rounds = 3
        m1 = st.geometry_modifiers.new('n', 'PERLIN_NOISE_1D'); m1.frequency = 8; m1.amplitude = 1.6; m1.octaves = 2
        m2 = st.geometry_modifiers.new('b', 'BACKBONE_STRETCHER'); m2.backbone_length = 6
        m3 = st.thickness_modifiers.new('t', 'NOISE'); m3.amplitude = 0.9; m3.period = 12
        st.alpha = 0.92
    if hidden:
        h = fs.linesets.new('Hidden')
        h.select_by_visibility = True; h.visibility = 'HIDDEN'
        h.select_silhouette = True; h.select_border = True; h.select_crease = True
        st = bpy.data.linestyles.new('Dash'); h.linestyle = st
        st.color = (0.35, 0.35, 0.38); st.thickness = thickness * 0.75
        st.use_dashed_line = True; st.dash1 = 7; st.gap1 = 5
    return ls

def ground(size=60, z=0.0, color=(1, 1, 1), shadow_catcher=True):
    tm = trimesh.creation.box(extents=(size, size, 0.02)); tm.apply_translation((0, 0, z - 0.01))
    ob = add_mesh(tm, 'ground', mat('g', color, rough=0.9))
    if shadow_catcher:
        ob.is_shadow_catcher = True
    ob.visible_camera = True
    return ob

def render(name, path=None):
    sc = bpy.context.scene
    p = path or os.path.join(OUT, name + '.png')
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    return p

def fit_ortho(cam_ob, objs, margin=1.18):
    """Set ortho_scale so all objects fit; recentre camera on bbox centre in view plane."""
    bpy.context.view_layer.update()
    cam = cam_ob.data
    mw = cam_ob.matrix_world.inverted()
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(mw @ (o.matrix_world @ Vector(c)))
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    rx, ry = bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y
    aspect = rx / ry
    cam.ortho_scale = max(w, h * aspect) * margin if aspect >= 1 else max(w / aspect, h) * margin * aspect
    cam_ob.location = cam_ob.matrix_world @ Vector((cx, cy, 0))
    return cam.ortho_scale

def planar_surface_count(tm):
    """Count planar faces of a polyhedral mesh: connected coplanar triangle groups."""
    facets = tm.facets
    in_facet = set(i for f in facets for i in f)
    return len(facets) + sum(1 for i in range(len(tm.faces)) if i not in in_facet)

# ---------- technical-illustration mode (fast, crisp, CEED-like) ----------
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont
FONT = (CEED_ROOT + '/p2/fonts/Inter.ttf')
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def reset_tech(res=(700, 700)):
    sc = reset(res=res, samples=1)
    sc.cycles.use_denoising = False
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    return sc

_LDIR = np.array([0.25, -0.5, 0.83]); _LDIR = _LDIR / np.linalg.norm(_LDIR)

def tech_mesh(tm, name='obj', base=(0.97, 0.97, 1.0), light=_LDIR, lo=0.42, hi=1.0, buckets=16, loc=(0, 0, 0), rot=(0, 0, 0), tint=None):
    """Flat-shaded unlit greys by face normal (top lightest), quantised into buckets."""
    n = tm.face_normals
    d = np.clip(n @ light, -1, 1)
    v = lo + (hi - lo) * (d + 1) / 2
    q = np.clip(np.round((v - lo) / (hi - lo) * (buckets - 1)), 0, buckets - 1).astype(int)
    mats = []
    for i in range(buckets):
        t = lo + (hi - lo) * i / (buckets - 1)
        c = tuple(min(1, base[k] * t) for k in range(3))
        mats.append(flat_mat(f'{name}_s{i}', c))
    return add_mesh(tm, name, mats=mats, face_mats=q, loc=loc, rot=rot)

def project(cam_ob, p):
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    co = world_to_camera_view(sc, cam_ob, Vector(p))
    return (co.x * sc.render.resolution_x, (1 - co.y) * sc.render.resolution_y)

def annotate(path, labels=(), arrows=(), lines=(), out=None, size=30, pad=None, crop=True):
    """labels: (x,y,text[,color]); arrows: (x0,y0,x1,y1[,color]); lines: (x0,y0,x1,y1,dashed)."""
    im = Image.open(path).convert('RGB'); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, size)
    for a in arrows:
        x0, y0, x1, y1 = a[:4]; col = a[4] if len(a) > 4 else (200, 30, 30)
        dr.line((x0, y0, x1, y1), fill=col, width=5)
        ang = math.atan2(y1 - y0, x1 - x0); L = 22
        p1 = (x1 - L * math.cos(ang - 0.45), y1 - L * math.sin(ang - 0.45))
        p2 = (x1 - L * math.cos(ang + 0.45), y1 - L * math.sin(ang + 0.45))
        dr.polygon([(x1, y1), p1, p2], fill=col)
    for l in lines:
        x0, y0, x1, y1, dashed = l[:5]; col = l[5] if len(l) > 5 else (40, 40, 40)
        if dashed:
            n = int(math.hypot(x1 - x0, y1 - y0) / 12)
            for i in range(0, n, 2):
                a0, a1 = i / n, min(1, (i + 1) / n)
                dr.line((x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0, x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1), fill=col, width=3)
        else:
            dr.line((x0, y0, x1, y1), fill=col, width=3)
    for lb in labels:
        x, y, t = lb[:3]; col = lb[3] if len(lb) > 3 else (20, 20, 20)
        bb = dr.textbbox((0, 0), t, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
        dr.text((x - w / 2, y - h / 2 - bb[1]), t, font=f, fill=col)
    if crop:
        im = autocrop(im)
    im.save(out or path)
    return out or path

def autocrop(im, margin=24, thresh=245):
    a = np.asarray(im.convert('L'))
    ys, xs = np.where(a < thresh)
    if len(xs) == 0: return im
    x0, x1 = max(0, xs.min() - margin), min(im.width, xs.max() + margin)
    y0, y1 = max(0, ys.min() - margin), min(im.height, ys.max() + margin)
    return im.crop((x0, y0, x1, y1))

def sketchify(im):
    from PIL import ImageFilter
    a = np.asarray(im.convert('RGB'), dtype=np.float32)
    g = a.mean(axis=2, keepdims=True)
    a = 255 - (255 - g) * 0.92                      # graphite greys, no colour
    a = np.repeat(a, 3, axis=2)
    rng = np.random.default_rng(7); H, W, _ = a.shape
    grain = rng.normal(0, 6, (H, W, 1)).astype(np.float32)
    a = np.clip(a + grain * ((255 - a) / 255 * 1.6 + 0.25), 0, 255)
    paper = np.array([250, 248, 242], np.float32)
    a = a / 255 * paper
    out = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.45))
    return out
def finish(path, crop=True):
    im = Image.open(path).convert('RGB')
    if crop: im = autocrop(im)
    if SKETCH: im = sketchify(im)
    im.save(path); return path

def voxels_mesh(cells, size=1.0, gap=0.0):
    """Union of unit cubes at integer cells -> one mesh (individual cubes, keeps seams visible)."""
    parts = []
    for (x, y, z) in cells:
        b = trimesh.creation.box(extents=(size - gap,) * 3)
        b.apply_translation((x + 0.5, y + 0.5, z + 0.5)); parts.append(b)
    return trimesh.util.concatenate(parts)
