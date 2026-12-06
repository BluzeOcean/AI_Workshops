# 22_assemble.py — round 2 phase C: build the reference composition by COPYING
# kit modules (shared mesh data) into the camera view: street, buildings, props.
import math
exec(open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\common.py").read())

# clear previous placement (keep kit modules + ground pad for reference)
for o in list(bpy.data.objects):
    if o.name.startswith("kit_") or o.name in ("SCENE_CAM", "SCENE_SUN", "palette_ground"):
        continue
    bpy.data.objects.remove(o, do_unlink=True)

box("scene_ground", (0, 20, -0.3), (140, 160, 0.6), M["GRASS"])

def inst(mod, x, y, yaw=0.0, scale=1.0, z=0.0):
    src = bpy.data.objects.get("kit_" + mod)
    if src is None:
        src = [o for o in bpy.data.objects
               if o.name.startswith("kit_" + mod + "__")][0]
    o = src.copy()                      # shares mesh data = linked instance
    o.name = "pl_%s_%s_%d" % (mod, int(x * 10), int(y * 10))
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, src.location.z * scale + z)
    o.rotation_euler = (0, 0, math.radians(yaw))
    o.scale = (scale, scale, scale)
    return o

R = 90.0
# street: road tiles + curbs along +Y
for i in range(14):
    y = -12 + i * 4
    inst("road_tile_plain", 0, y)
    if i % 4 == 1:
        inst("road_tile", 0, y)
    for cx in (-4.6, 4.6):
        inst("curb", cx, y)

# left row (front faces +X)
inst("house_timber", -10, -4, R)
inst("market_stall", -6.4, -1, R)
inst("bench_table", -6.6, 3, R)
inst("barrel", -5.6, -6.5)
inst("barrel", -5.0, -6.0)
inst("crate", -6.2, -5.2)
inst("pot_cluster", -5.4, 0.5, R)
inst("house_stone_small", -10, 10, R)
inst("balustrade", -5.0, 14, R)
inst("house_stone_shop", -10, 22, R)
inst("tree_small", -6, 16)
inst("fern_cluster", -4.6, 18)

# right row (front faces -X)
inst("house_stone_shop", 10, -4, -R)
inst("vine_patch", 9.2, -6, -R)
inst("planter", 9.0, -1.5, -R)
inst("shop_sign", 9.4, 1, -R)
inst("house_stone_small", 10, 10, -R)
inst("vine_patch", 9.2, 8, -R)
inst("house_timber", 10, 24, -R)
inst("street_lamp", 5.0, -8)
inst("street_lamp", -5.0, 6)
inst("street_lamp", 5.0, 18)
inst("banner", -9.2, 0, R, 1.0, 0.0)
inst("banner", 9.2, 14, -R)
inst("npc_a", 1.6, 4, 200)
inst("npc_b", -1.8, 12, 20)
inst("barrel", 6.0, 2)
inst("crate", 6.4, 2.8)
inst("market_stall", 6.6, 8, -R)

# mid + background
inst("tower_spiral", -7, 34)
inst("tower_round", -13, 42)
inst("walkway_bridge", -10, 38, 20)
inst("cliff_fall", -16, 26)
inst("fern_cluster", -12, 30)
inst("rock_boulder", 5, 30)
inst("tree_broadleaf", 6, 36)
inst("tree_small", -4, 40)
inst("house_stone_small", -4, 48)
inst("house_stone_small", 6, 50)
inst("aqueduct_arch", -20, 56, 90, 1.4)
inst("cathedral", 4, 70, 0, 1.7)
inst("tower_round", 16, 62, 0, 1.2)
inst("airship", 20, 46, 0, 1.4, 9.0)
inst("balustrade", 5.2, 26, R)
inst("fern_cluster", 8, 40)
inst("rock_boulder", -8, 52)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
set_camera((0, -18, 3.2), (0, 40, 4.0))
bpy.data.objects["SCENE_CAM"].data.lens = 35
sc.render.filepath = r"C:\Users\Bluze\AppData\Local\hermes\cache\scratch\scene_village\render22_assemble.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=SCR + r"\22_assemble.blend")
print("instances:", sum(1 for o in bpy.data.objects if o.name.startswith("pl_")))