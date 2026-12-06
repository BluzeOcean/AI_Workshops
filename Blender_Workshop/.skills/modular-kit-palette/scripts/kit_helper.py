# kit_helper.py — modular-kit-palette helpers: kit builders, gable prism,
# join-at-origin, linked-instance placement. exec() inside Blender bpy.
import math


def K(mod, part, c, s, m, yaw=0.0, rot=None):
    return box("kit_%s__%s" % (mod, part), c, s, m, yaw, rot)


def C(mod, part, c, r, h, m, n=12, yaw=0.0, rot=None):
    return cyl("kit_%s__%s" % (mod, part), c, r, h, m, n, yaw, rot)


def S(mod, part, c, r, m, seg=10):
    return sphere("kit_%s__%s" % (mod, part), c, r, m, seg)


def gable(mod, x, half_y, z0, z1, m, tag):
    """Triangular prism closing a roof end: triangle in Y-Z, thin in X."""
    verts = [(-0.15, -half_y, z0), (-0.15, half_y, z0), (-0.15, 0, z1),
             (0.15, -half_y, z0), (0.15, half_y, z0), (0.15, 0, z1)]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    return add_mesh("kit_%s__gable%s" % (mod, tag), verts, faces, m, (x, 0, 0))


def join_at_origin(mod, park=(0, 0)):
    """Join all kit_<mod>__* parts into one mesh WITH THE SOURCE AT THE ORIGIN
    (joining while the source sits on the palette grid bakes that offset in).
    Origin-fixes, renames to kit_<mod>, parks the source, resyncs instance z."""
    src = bpy.data.objects["kit_%s__%s" % (
        mod, sorted(o.name for o in bpy.data.objects
                    if o.name.startswith("kit_%s__" % mod))[0].split("__")[1])]
    parts = [o for o in bpy.data.objects if o.name.startswith("kit_%s__" % mod)]
    src.location = (0, 0, 0)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = src
    for o in bpy.data.objects:
        o.select_set(o in parts)
    bpy.ops.object.join()
    bpy.context.view_layer.objects.active = src
    for o in bpy.data.objects:
        o.select_set(o is src)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    src.name = "kit_" + mod
    for o in bpy.data.objects:
        if o.name.startswith("pl_%s_" % mod):
            o.location.z = src.location.z * o.scale.z
    src.location = (park[0], park[1], src.location.z)
    return src


def inst(mod, x, y, yaw=0.0, scale=1.0, z=0.0, tag="pl"):
    """Linked copy (shared mesh data) of a kit module placed in the scene."""
    src = bpy.data.objects.get("kit_" + mod)
    if src is None:
        src = [o for o in bpy.data.objects
               if o.name.startswith("kit_" + mod + "__")][0]
    o = src.copy()
    o.name = "%s_%s_%d" % (tag, mod, int(x * 10))
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, src.location.z * scale + z)
    o.rotation_euler = (0, 0, math.radians(yaw))
    o.scale = (scale, scale, scale)
    return o