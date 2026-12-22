"""
Richwood City - a modular cartoon town kit (Blender 4.2, headless, procedural, no image textures).

Run:
  blender -b --factory-startup --python build_city.py -- [--render] [--quick] [--no-export] [--only=station,city]

Outputs (./output):
  RC_<Module>.fbx        one FBX per module (root Empty RC_<Module>, base at z = 0, front faces -Y)
  richwood_city.fbx      the assembled main street (all modules instanced + ground)
  richwood_city.blend    full Blender scene
  preview_*.png          renders
"""
import bpy
import sys
import os
import math
import time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rc_common as C
from rc_common import M, OUT_DIR
import rc_props
import rc_buildings
import rc_buildings2

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK = "--quick" in ARGS
DO_RENDER = "--render" in ARGS
DO_EXPORT = "--no-export" not in ARGS
ONLY = []
for a in ARGS:
    if a.startswith("--only="):
        ONLY = [s.strip() for s in a.split("=", 1)[1].split(",") if s.strip()]

T0 = time.time()
scene = C.init_scene()
rc_props.build_all()
rc_buildings.build_all()
rc_buildings2.build_all()
print("BUILT %d modules in %.1fs" % (len(C.MODULES), time.time() - T0))
print("MODULE LIST:", ", ".join(sorted(C.MODULES)))


# ----------------------------------------------------------------------------
# Assemble the town along one main street (road along X, centre y = 0)
# ----------------------------------------------------------------------------
SIDEWALK_Z = 0.12
INST_N = [0]


def put(src, x, y, rz=0.0, z=SIDEWALK_Z, s=1.0):
    INST_N[0] += 1
    return C.instance(C.MODULES[src], "%s_%03d" % (src, INST_N[0]), (x, y, z), rz, s)


def assemble():
    # road + sidewalks (8 m tiles)
    for i in range(17):
        x = -68.0 + i * 8.0
        put("RC_Road_Tile", x, 0.0, 0.0, 0.0)
        put("RC_Sidewalk_Tile", x, 5.25, 0.0, 0.0)
        put("RC_Sidewalk_Tile", x, -5.25, math.pi, 0.0)
    # main row of buildings (front wall on y = 6.5)
    FRONT = 6.5
    main = [("RC_Shop", -58.0), ("RC_Library", -43.0), ("RC_Bank", -29.0), ("RC_Station", -13.0),
            ("RC_Police", 1.5), ("RC_FastFood", 13.0), ("RC_School", 33.0), ("RC_FireStation", 53.0)]
    for src, x in main:
        put(src, x, FRONT)
    # back row (houses + apartments), behind the main row
    back = [("RC_HouseA", -45.0, 21.5), ("RC_HouseB", -33.0, 21.5), ("RC_Apartment", -20.0, 21.0),
            ("RC_HouseB", -5.5, 21.5), ("RC_HouseA", 9.0, 21.5), ("RC_HouseA", 23.5, 21.5),
            ("RC_HouseB", 37.5, 21.5), ("RC_HouseA", 51.5, 21.5), ("RC_HouseB", 64.0, 21.5),
            ("RC_Apartment", -79.0, 21.0)]
    for src, x, y in back:
        put(src, x, y, 0.0, 0.0)
    # two cutaway classrooms behind the school (modular classroom units)
    put("RC_Classroom", 27.0, 15.3, 0.0, 0.0)
    put("RC_Classroom", 36.5, 15.3, 0.0, 0.0)
    # park in the foreground: tents
    put("RC_Tent_Portent", -24.0, -15.5, 0.06, 0.0)
    put("RC_Tent_Beige", -35.5, -14.0, 0.22, 0.0)
    put("RC_Tent_Lavender", -41.0, -18.0, -0.15, 0.0)
    put("RC_Tent_Beige", 21.5, -14.5, 0.20, 0.0)
    put("RC_Tent_Lavender", 33.0, -16.0, -0.28, 0.0)
    # trees: park (foreground), street gaps, back yards
    trees_g = [(-49, -11), (-39, -24), (-12, -21), (-66, -20), (8, -25), (46, -22), (62, -12), (-30, 16.5),
               (-58, 16), (18, 17), (44, 17), (58, 16), (70, 18), (-72, 14)]
    trees_a = [(-31.5, -21), (4, -16.5), (40, -14), (68, 8), (-9, 16.5), (35, 16.8)]
    pines = [(-56, -26), (-4, -28), (62, -22), (16, -19), (-70, -12), (73, 24), (-50, 16.8)]
    for (x, y) in trees_g:
        put("RC_Tree_Green", x, y, 0.7 * ((x * 13 + y * 7) % 7) / 7.0, 0.0, 1.0 + 0.12 * ((x + y) % 3))
    for (x, y) in trees_a:
        put("RC_Tree_Autumn", x, y, 0.9 * ((x * 11 + y * 5) % 7) / 7.0, 0.0, 1.05)
    for (x, y) in pines:
        put("RC_Pine", x, y, 0.3 * ((x + y * 3) % 5), 0.0, 1.0 + 0.1 * ((x * y) % 3))
    # bushes
    for (x, y) in [(-46.5, -9), (-17.5, -9.5), (-6, -11), (12, -11.5), (44, -10), (-28, 19.5), (0, 18.6),
                   (30, 19.6), (56, 19), (-60, 19.2), (16, 18.2), (66, 19.5)]:
        put("RC_Bush", x, y, 0.5 * ((x + y) % 5), 0.0, 1.0 + 0.15 * ((x * 3 + y) % 3))
    # picket fences: back-row front gardens + park edge
    for x in [-48.8 + 2.4 * k for k in range(10)]:
        put("RC_Fence_Picket", x, 20.5, 0.0, 0.0)
    for x in [1.0 + 2.4 * k for k in range(5)]:
        put("RC_Fence_Picket", x, 20.6, 0.0, 0.0)
    for x in [15.6 + 2.4 * k for k in range(5)]:
        put("RC_Fence_Picket", x, 20.6, 0.0, 0.0)
    for x in [30.2 + 2.4 * k for k in range(5)]:
        put("RC_Fence_Picket", x, 20.6, 0.0, 0.0)
    for x in [43.6 + 2.4 * k for k in range(6)]:
        put("RC_Fence_Picket", x, 20.6, 0.0, 0.0)
    for x in [57.0 + 2.4 * k for k in range(4)]:
        put("RC_Fence_Picket", x, 20.6, 0.0, 0.0)
    for x in [-46.0 + 2.4 * k for k in range(8)]:
        put("RC_Fence_Picket", x, -7.6, 0.0, 0.0)
    for x in [26.0 + 2.4 * k for k in range(5)]:
        put("RC_Fence_Picket", x, -7.6, 0.0, 0.0)
    # street lamps (far sidewalk + near sidewalk)
    for x in [-52.5, -36.5, -21.5, -5.5, 7.5, 20.5, 43.0, 61.0]:
        put("RC_Lamp_Street", x, 4.75, 0.0, 0.0)
    for x in [-46.0, -30.0, -16.5, -2.0, 16.0, 36.0, 56.0]:
        put("RC_Lamp_Street", x, -4.75, 0.0, 0.0)
    put("RC_Lamp_Globe", -34.3, 4.9, 0.0, 0.0)
    put("RC_Lamp_Globe", 20.6, 4.9, 0.0, 0.0)
    # hydrants, benches
    for (x, y) in [(-61.0, 4.85), (-22.5, 4.85), (7.9, 4.85), (45.6, 4.85), (63.2, 4.85)]:
        put("RC_Hydrant", x, y, 0.0, 0.0)
    put("RC_Hydrant", -24.2, -4.85, 0.0, 0.0)
    for (x, y, rz) in [(-31.0, -5.75, math.pi), (11.0, -5.75, math.pi), (36.5, -5.75, math.pi)]:
        put("RC_Bench", x, y, rz, 0.12)


assemble()
print("ASSEMBLED %d instances, %d objects" % (INST_N[0], len(C.ASSEMBLY_COL.objects)))

if "--debug" in ARGS:
    for o in C.ASSEMBLY_COL.objects:
        if o.type != 'MESH':
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        bx0, bx1 = min(p.x for p in bb), max(p.x for p in bb)
        by0, by1 = min(p.y for p in bb), max(p.y for p in bb)
        bz0, bz1 = min(p.z for p in bb), max(p.z for p in bb)
        if bx1 > -6 and bx0 < 7 and by1 > 1.0 and by0 < 5.0 and bz0 < 0.6 and bz1 < 2.0:
            print("DBG %-24s x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f] %s" % (
                o.name, bx0, bx1, by0, by1, bz0, bz1, [m.name for m in o.data.materials][:3]))
    raise SystemExit(0)


# ----------------------------------------------------------------------------
# Ground + studio rig (sun, sky, cameras) + renders
# ----------------------------------------------------------------------------
def add_ground():
    me = bpy.data.meshes.new("City_Ground")
    s = 170.0
    me.from_pydata([(-s, -110.0, -0.02), (s, -110.0, -0.02), (s, 100.0, -0.02), (-s, 100.0, -0.02)], [], [(0, 1, 2, 3)])
    me.materials.append(M['GRASS'])
    ob = bpy.data.objects.new("City_Ground", me)
    C.RIG_COL.objects.link(ob)
    return ob


GROUND = add_ground()

world = bpy.data.worlds.new("RC_World")
scene.world = world
world.use_nodes = True
nt = world.node_tree
bgn = nt.nodes["Background"]
# flat cartoon sky colour (robust in Cycles world shaders)
bgn.inputs[0].default_value = (0.33, 0.56, 0.92, 1.0)
bgn.inputs[1].default_value = 1.0

sd = bpy.data.lights.new("RC_Sun", 'SUN')
sd.energy = 3.3
sd.angle = math.radians(1.2)
sd.color = (1.0, 0.95, 0.86)
sun = bpy.data.objects.new("RC_Sun", sd)
C.RIG_COL.objects.link(sun)
sun.rotation_euler = Vector((0.42, -0.58, 0.70)).to_track_quat('Z', 'Y').to_euler()

fill_d = bpy.data.lights.new("RC_Fill", 'SUN')
fill_d.energy = 0.7
fill_d.angle = math.radians(25.0)
fill_d.color = (0.72, 0.82, 1.0)
fill = bpy.data.objects.new("RC_Fill", fill_d)
C.RIG_COL.objects.link(fill)
fill.rotation_euler = Vector((-0.5, -0.35, 0.6)).to_track_quat('Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 12 if QUICK else 32
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04 if QUICK else 0.025
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as exc:  # pragma: no cover
    print("denoiser:", exc)
scene.cycles.max_bounces = 5
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 3
scene.cycles.diffuse_bounces = 2
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
except Exception as exc:  # pragma: no cover
    print("view settings:", exc)


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def make_cam(loc, target, lens):
    cd = bpy.data.cameras.new("RC_Cam")
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    cam = bpy.data.objects.new("RC_Cam", cd)
    C.RIG_COL.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    return cam


def bbox_world(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH' or not o.data.vertices:
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            mn.x, mn.y, mn.z = min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z)
            mx.x, mx.y, mx.z = max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)
    return mn, mx


def frame_cam(objs, az, el, lens, res, margin=1.08, tz=None):
    """Camera on a sphere around the objects' bounding box, auto-fitted to the frame."""
    from bpy_extras.object_utils import world_to_camera_view
    mn, mx = bbox_world(objs)
    ctr = (mn + mx) * 0.5
    if tz is not None:
        ctr.z = tz
    corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = make_cam(ctr + d * 10.0, ctr, lens)
    scene.render.resolution_x, scene.render.resolution_y = res
    dist = 2.5 * max((mx - mn).length, 1.0)
    for _ in range(10):
        cam.location = ctr + d * dist
        look_at(cam, ctr)
        bpy.context.view_layer.update()
        mv = [world_to_camera_view(scene, cam, p) for p in corners]
        sx = max(abs(v.x - 0.5) for v in mv) * 2.0 * margin
        sy = max(abs(v.y - 0.5) for v in mv) * 2.0 * margin
        s = max(sx, sy) * 1.03
        dist *= s
        if 0.98 < s < 1.04:
            break
    cam.location = ctr + d * dist
    look_at(cam, ctr)
    return cam


def show_only(names):
    for mname, root in C.MODULES.items():
        hide = mname not in names
        for o in C.module_objs(root):
            o.hide_render = hide
    for o in C.ASSEMBLY_COL.objects:
        o.hide_render = True


def show_assembly():
    for mname, root in C.MODULES.items():
        for o in C.module_objs(root):
            o.hide_render = True
    for o in C.ASSEMBLY_COL.objects:
        o.hide_render = False


def render(cam, fname, res):
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fname, "%.1fs" % (time.time() - T0))


RES = (800, 450) if QUICK else (1024, 576)
HERO_RES = (1280, 720) if not QUICK else (960, 540)

# --- module showcase shots: (key, modules shown, az, el, lens, ipfac_scale)
SHOTS = [
    ("station", ["RC_Station"], 30, 10, 40, 1.04),
    ("library", ["RC_Library"], 26, 8, 40, 1.04),
    ("police", ["RC_Police"], 30, 6, 42, 1.04),
    ("houseA", ["RC_HouseA"], 30, 8, 42, 1.04),
    ("houseB", ["RC_HouseB"], 28, 10, 42, 1.04),
    ("school", ["RC_School"], 20, 9, 40, 1.04),
    ("classroom", ["RC_Classroom"], 24, 28, 45, 1.04),
    ("firestation", ["RC_FireStation"], 28, 5, 36, 1.04),
    ("fastfood", ["RC_FastFood"], 24, 8, 38, 1.04),
    ("bank", ["RC_Bank"], 26, 6, 42, 1.04),
    ("shop", ["RC_Shop"], 28, 6, 40, 1.04),
    ("apartment", ["RC_Apartment"], 26, 6, 38, 1.04),
]


def export_all():
    for name, root in sorted(C.MODULES.items()):
        C.export_root(root, os.path.join(OUT_DIR, name + ".fbx"))
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in C.ASSEMBLY_COL.objects:
        o.select_set(True)
    GROUND.select_set(True)
    bpy.context.view_layer.objects.active = GROUND
    p = os.path.join(OUT_DIR, "richwood_city.fbx")
    bpy.ops.export_scene.fbx(filepath=p, use_selection=True, use_mesh_modifiers=True, mesh_smooth_type='FACE',
                             add_leaf_bones=False, bake_anim=False, axis_forward='-Z', axis_up='Y', path_mode='AUTO')
    print("EXPORTED", os.path.basename(p), os.path.getsize(p), "bytes")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "richwood_city.blend"))


if DO_EXPORT:
    export_all()

if DO_RENDER:
    for key, mods, az, el, lens, tz in SHOTS:
        if ONLY and key not in ONLY:
            continue
        show_only(mods)
        objs = []
        for m in mods:
            objs += [o for o in C.module_objs(C.MODULES[m]) if o.type == 'MESH']
        cam = frame_cam(objs, az, el, lens, RES, margin=1.06)
        bpy.data.objects.remove(cam, do_unlink=True)
        cam = frame_cam(objs, az, el, lens, RES, margin=1.06)
        render(cam, "preview_%s.png" % key, RES)
        bpy.data.objects.remove(cam, do_unlink=True)

    # --- assembled town shots (assembly visible, module originals hidden)
    show_assembly()
    if "top" in ONLY:
        cd = bpy.data.cameras.new("top")
        cd.type = 'ORTHO'
        cd.ortho_scale = 34.0
        cam = bpy.data.objects.new("top", cd)
        C.RIG_COL.objects.link(cam)
        cam.location = (2.0, 3.0, 40.0)
        scene.cycles.samples = 8
        render(cam, "dbg_top.png", (900, 900))
        raise SystemExit(0)
    if not ONLY or "tents" in ONLY:
        cam = make_cam((-25.5, -30.5, 3.4), (-27.0, -15.5, 2.6), 34.0)
        if QUICK:
            scene.cycles.samples = 32
        render(cam, "preview_tents.png", RES)
        bpy.data.objects.remove(cam, do_unlink=True)
    if not ONLY or "street" in ONLY:
        cam = make_cam((-21.0, -23.0, 6.2), (5.0, 9.0, 4.6), 30.0)
        render(cam, "preview_street.png", HERO_RES)
        bpy.data.objects.remove(cam, do_unlink=True)
    if not ONLY or "city" in ONLY:
        scene.cycles.samples = 20 if QUICK else 48
        cam = make_cam((-14.0, -62.0, 19.0), (1.0, 9.0, 5.0), 24.0)
        render(cam, "preview_city.png", HERO_RES)
        bpy.data.objects.remove(cam, do_unlink=True)
        # second angle from the right end of the street
        cam = make_cam((62.0, -50.0, 14.0), (4.0, 9.0, 5.0), 26.0)
        render(cam, "preview_city_east.png", HERO_RES)
        bpy.data.objects.remove(cam, do_unlink=True)

print("DONE in %.1fs" % (time.time() - T0))
