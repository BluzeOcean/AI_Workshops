# 25_rebuild_houses.py — rebuild the three house kits at the origin (the 23_fix
# join baked the palette offset into local space), join gables at origin,
# re-park sources off-grid, resync instance z.
import math
exec(open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\common.py").read())

for o in list(bpy.data.objects):
    if o.name.startswith("kit_house_"):
        bpy.data.objects.remove(o, do_unlink=True)

def K(mod, part, c, s, m, yaw=0.0, rot=None):
    return box("kit_%s__%s" % (mod, part), c, s, m, yaw, rot)

def gable(mod, x, half_y, z0, z1, m, tag):
    verts = [(-0.15, -half_y, z0), (-0.15, half_y, z0), (-0.15, 0, z1),
             (0.15, -half_y, z0), (0.15, half_y, z0), (0.15, 0, z1)]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    return add_mesh("kit_%s__gable%s" % (mod, tag), verts, faces, m, (x, 0, 0))

GLASS = bpy.data.materials["VS_GLASS"]

m = "house_timber"
K(m, "plinth", (0, 0, 0.3), (6.0, 5.0, 0.6), M["STONE"])
K(m, "f1", (0, 0, 1.8), (5.6, 4.6, 2.4), M["PLASTER"])
K(m, "f2", (0, 0, 4.1), (6.4, 5.2, 2.2), M["PLASTER"])
for i, (px, py) in enumerate([(2.8, 2.3), (-2.8, 2.3), (2.8, -2.3), (-2.8, -2.3)]):
    K(m, "post%d" % i, (px, py, 3.5), (0.25, 0.25, 6.4), M["TIMBER"])
K(m, "band1", (0, 0, 3.0), (5.7, 4.7, 0.25), M["TIMBER"])
K(m, "band2", (0, 0, 5.2), (6.5, 5.3, 0.25), M["TIMBER"])
K(m, "roofL", (0, -1.6, 6.6), (6.8, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (math.radians(38), 0, 0))
K(m, "roofR", (0, 1.6, 6.6), (6.8, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (-math.radians(38), 0, 0))
K(m, "ridge", (0, 0, 7.7), (6.9, 0.4, 0.3), M["ROOF_SHINGLE"])
K(m, "chim", (2.0, 1.0, 7.6), (0.7, 0.7, 1.6), M["STONE"])
K(m, "chimcap", (2.0, 1.0, 8.45), (0.9, 0.9, 0.15), M["STONE"])
K(m, "door", (0, -2.32, 1.6), (1.0, 0.1, 2.0), M["TIMBER"])
K(m, "win_f2a", (-1.6, -2.62, 4.3), (0.9, 0.08, 1.0), GLASS)
K(m, "win_f2b", (1.6, -2.62, 4.3), (0.9, 0.08, 1.0), GLASS)
K(m, "shut_a", (-2.3, -2.64, 4.3), (0.4, 0.06, 1.0), M["CLOTH_GREEN"])
K(m, "shut_b", (2.3, -2.64, 4.3), (0.4, 0.06, 1.0), M["CLOTH_GREEN"])
K(m, "awn", (0, -3.3, 2.7), (3.0, 1.6, 0.15), M["CLOTH_RED"], 0, (math.radians(12), 0, 0))
gable(m, 3.2, 2.6, 5.2, 7.7, M["PLASTER"], "F")
gable(m, -3.2, 2.6, 5.2, 7.7, M["PLASTER"], "B")

m = "house_stone_shop"
K(m, "walls", (0, 0, 2.2), (6.0, 5.0, 4.4), M["STONE"])
K(m, "roofL", (0, -1.6, 5.3), (6.6, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (math.radians(38), 0, 0))
K(m, "roofR", (0, 1.6, 5.3), (6.6, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (-math.radians(38), 0, 0))
K(m, "ridge", (0, 0, 6.4), (6.7, 0.4, 0.3), M["ROOF_SHINGLE"])
K(m, "door", (1.6, -2.52, 1.5), (1.2, 0.1, 2.2), M["TIMBER"])
K(m, "shopwin", (-1.2, -2.52, 2.2), (2.0, 0.1, 1.4), GLASS)
K(m, "canopy", (-1.2, -3.3, 3.1), (2.6, 1.6, 0.12), M["CLOTH_RED"], 0, (math.radians(10), 0, 0))
K(m, "chim", (-2.0, 1.0, 6.4), (0.7, 0.7, 1.4), M["STONE"])
gable(m, 3.0, 2.5, 4.4, 6.4, M["STONE"], "F")
gable(m, -3.0, 2.5, 4.4, 6.4, M["STONE"], "B")

m = "house_stone_small"
K(m, "walls", (0, 0, 1.9), (4.0, 4.0, 3.8), M["STONE"])
K(m, "roofL", (0, -1.3, 4.6), (4.6, 2.8, 0.3), M["ROOF_SHINGLE"], 0, (math.radians(38), 0, 0))
K(m, "roofR", (0, 1.3, 4.6), (4.6, 2.8, 0.3), M["ROOF_SHINGLE"], 0, (-math.radians(38), 0, 0))
K(m, "ridge", (0, 0, 5.5), (4.7, 0.4, 0.3), M["ROOF_SHINGLE"])
K(m, "door", (0, -2.02, 1.3), (1.0, 0.1, 1.8), M["TIMBER"])
K(m, "win", (1.2, -2.02, 2.2), (0.8, 0.08, 0.9), GLASS)
gable(m, 2.0, 2.0, 3.8, 5.5, M["STONE"], "F")
gable(m, -2.0, 2.0, 3.8, 5.5, M["STONE"], "B")

park = {"house_timber": (-40, -160), "house_stone_shop": (-40, -170),
        "house_stone_small": (-40, -180)}
for mod, (px, py) in park.items():
    src = bpy.data.objects["kit_%s__%s" % (mod, sorted(
        o.name for o in bpy.data.objects if o.name.startswith("kit_%s__" % mod))[0].split("__")[1])]
    parts = [o for o in bpy.data.objects if o.name.startswith("kit_%s__" % mod)]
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
    src.location = (px, py, src.location.z)
    print(mod, "rebuilt; source z", round(src.location.z, 2))

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
set_camera((0, -18, 3.2), (0, 40, 4.0))
bpy.data.objects["SCENE_CAM"].data.lens = 35
sc.render.filepath = r"C:\Users\Bluze\AppData\Local\hermes\cache\scratch\scene_village\render25_houses.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=SCR + r"\25_houses.blend")
print("STAGE25 done")