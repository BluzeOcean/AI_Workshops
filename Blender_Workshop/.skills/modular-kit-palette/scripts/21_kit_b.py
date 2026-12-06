# 21_kit_b.py — modular kit round 2, batch B: street, props, nature, characters.
# Same workflow as 20_kit_a: build kit_<mod>__<part>, pack, origin-fix, grid rows 2+.
import math
exec(open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\common.py").read())

TERRA = mat("VS_TERRA", (0.55, 0.35, 0.25), 0.8)
PURPLE = mat("VS_CLOTH_PURPLE", (0.40, 0.20, 0.55), 0.85)
BEIGE = mat("VS_CLOTH_BEIGE", (0.75, 0.70, 0.60), 0.85)
CRYSTAL = bpy.data.materials["VS_CRYSTAL"]

def K(mod, part, c, s, m, yaw=0.0, rot=None):
    return box("kit_%s__%s" % (mod, part), c, s, m, yaw, rot)

def C(mod, part, c, r, h, m, n=12, yaw=0.0, rot=None):
    return cyl("kit_%s__%s" % (mod, part), c, r, h, m, n, yaw, rot)

def S(mod, part, c, r, m, seg=10):
    return sphere("kit_%s__%s" % (mod, part), c, r, m, seg)

# road tiles + curb
m = "road_tile"
K(m, "slab", (0, 0, 0.1), (4.0, 4.0, 0.2), M["COBBLE"])
K(m, "rune", (0.6, -0.6, 0.21), (1.1, 1.1, 0.02), CRYSTAL)
m = "road_tile_plain"
K(m, "slab", (0, 0, 0.1), (4.0, 4.0, 0.2), M["COBBLE"])
m = "curb"
K(m, "curb", (0, 0, 0.15), (4.0, 0.4, 0.3), M["STONE"])

# street lamp
m = "street_lamp"
C(m, "post", (0, 0, 1.6), 0.08, 3.2, M["TIMBER"], 8)
K(m, "head", (0, 0, 3.35), (0.35, 0.35, 0.5), CRYSTAL)
K(m, "cap", (0, 0, 3.68), (0.45, 0.45, 0.12), M["TIMBER"])

# bench + table
m = "bench_table"
K(m, "top", (0, 0, 0.9), (2.2, 0.9, 0.12), M["WOOD"])
for i, (lx, ly) in enumerate([(0.9, 0.3), (-0.9, 0.3), (0.9, -0.3), (-0.9, -0.3)]):
    K(m, "leg%d" % i, (lx, ly, 0.45), (0.1, 0.1, 0.9), M["WOOD"])
for j, by in enumerate((0.85, -0.85)):
    K(m, "bench%d" % j, (0, by, 0.45), (1.8, 0.35, 0.1), M["WOOD"])
    K(m, "bleg%d" % j, (0.7, by, 0.22), (0.08, 0.08, 0.44), M["WOOD"])
    K(m, "bleg%d" % j + "b", (-0.7, by, 0.22), (0.08, 0.08, 0.44), M["WOOD"])

# market stall
m = "market_stall"
for i, (px, py) in enumerate([(1.2, 0.5), (-1.2, 0.5), (1.2, -0.5), (-1.2, -0.5)]):
    K(m, "post%d" % i, (px, py, 1.2), (0.1, 0.1, 2.4), M["WOOD"])
K(m, "counter", (0, 0, 0.85), (2.6, 1.2, 0.9), M["WOOD"])
K(m, "canopy", (0, 0, 2.5), (3.0, 1.8, 0.1), M["CLOTH_RED"], 0, (math.radians(8), 0, 0))
K(m, "goods0", (0.6, 0, 1.5), (0.4, 0.4, 0.4), TERRA)
K(m, "goods1", (-0.4, 0.2, 1.45), (0.3, 0.3, 0.3), M["CLOTH_GREEN"])

# barrel / crate / pots
m = "barrel"
C(m, "body", (0, 0, 0.5), 0.45, 1.0, M["WOOD"], 14)
C(m, "hoop0", (0, 0, 0.28), 0.47, 0.12, M["TIMBER"], 14)
C(m, "hoop1", (0, 0, 0.72), 0.47, 0.12, M["TIMBER"], 14)
C(m, "lid", (0, 0, 1.02), 0.4, 0.06, M["TIMBER"], 14)
m = "crate"
K(m, "box", (0, 0, 0.45), (0.9, 0.9, 0.9), M["WOOD"])
K(m, "edge0", (0, 0.46, 0.45), (0.92, 0.06, 0.92), M["TIMBER"])
K(m, "edge1", (0, -0.46, 0.45), (0.92, 0.06, 0.92), M["TIMBER"])
m = "pot_cluster"
for i, (px, r, h) in enumerate([(0.0, 0.28, 0.6), (0.5, 0.2, 0.42), (-0.45, 0.24, 0.5)]):
    C(m, "pot%d" % i, (px, 0, h / 2), r, h, TERRA, 12)

# balustrade / banner / shop sign
m = "balustrade"
K(m, "rail", (0, 0, 0.9), (4.0, 0.18, 0.22), M["STONE"])
for i in range(4):
    K(m, "post%d" % i, (-1.8 + i * 1.2, 0, 0.45), (0.16, 0.16, 0.9), M["STONE"])
m = "banner"
C(m, "rod", (0, 0, 2.6), 0.05, 1.1, M["TIMBER"], 8, 0.0, (0, math.pi / 2, 0))
K(m, "cloth", (0, 0, 1.4), (0.8, 0.05, 2.2), PURPLE)
K(m, "emblem", (0, -0.06, 1.6), (0.35, 0.04, 0.5), CRYSTAL)
m = "shop_sign"
K(m, "arm", (0.5, 0, 3.0), (1.0, 0.1, 0.1), M["TIMBER"])
K(m, "sign", (1.0, 0, 2.5), (0.9, 0.12, 0.7), PURPLE)
K(m, "glow", (1.0, -0.08, 2.5), (0.55, 0.04, 0.4), CRYSTAL)

# nature
m = "tree_broadleaf"
C(m, "trunk", (0, 0, 1.25), 0.3, 2.5, M["TIMBER"], 10)
S(m, "fol0", (0, 0, 3.2), 1.6, M["FOLIAGE"])
S(m, "fol1", (1.0, 0.4, 2.8), 1.1, M["FOLIAGE"])
S(m, "fol2", (-0.9, -0.4, 2.7), 1.0, M["FOLIAGE"])
m = "tree_small"
C(m, "trunk", (0, 0, 0.75), 0.18, 1.5, M["TIMBER"], 8)
S(m, "fol0", (0, 0, 2.0), 0.9, M["FOLIAGE"])
S(m, "fol1", (0.5, 0.2, 1.7), 0.6, M["FOLIAGE"])
m = "fern_cluster"
for i in range(6):
    a = i * math.pi / 3
    K(m, "frond%d" % i, (math.cos(a) * 0.4, math.sin(a) * 0.4, 0.35),
      (0.9, 0.12, 0.06), M["FOLIAGE"], a, (0, math.radians(-30), 0))
m = "rock_boulder"
b = S(m, "rock0", (0, 0, 0.5), 0.9, M["ROCK"])
b.scale = (1.2, 1.0, 0.8)
S(m, "rock1", (0.9, 0.3, 0.3), 0.45, M["ROCK"])
m = "cliff_fall"
K(m, "rock0", (0, 0, 2.0), (3.0, 2.5, 4.0), M["ROCK"])
K(m, "rock1", (1.4, 0.6, 3.2), (1.8, 1.6, 2.4), M["ROCK"])
K(m, "fall", (-0.6, -1.3, 2.0), (1.2, 0.25, 4.0), M["WATER"])
K(m, "pool", (-0.6, -1.8, 0.1), (1.8, 1.2, 0.2), M["WHITEWATER"])
m = "vine_patch"
for i in range(4):
    K(m, "strip%d" % i, (-0.6 + i * 0.4, 0, 1.5 - i * 0.2),
      (0.3, 0.08, 2.4 - i * 0.4), M["FOLIAGE"])
m = "planter"
K(m, "box", (0, 0, 0.2), (0.5, 0.5, 0.4), TERRA)
S(m, "plant", (0, 0, 0.55), 0.3, M["FOLIAGE"])

# characters + airship
m = "npc_a"
for j, lx in enumerate((0.12, -0.12)):
    C(m, "leg%d" % j, (lx, 0, 0.4), 0.09, 0.8, M["TIMBER"], 8)
K(m, "torso", (0, 0, 1.15), (0.5, 0.3, 0.7), M["CLOTH_RED"])
S(m, "head", (0, 0, 1.72), 0.16, M["SKIN"])
for j, ax in enumerate((0.32, -0.32)):
    C(m, "arm%d" % j, (ax, 0, 1.15), 0.07, 0.6, M["CLOTH_RED"], 8)
m = "npc_b"
for j, lx in enumerate((0.12, -0.12)):
    C(m, "leg%d" % j, (lx, 0, 0.4), 0.09, 0.8, M["TIMBER"], 8)
K(m, "torso", (0, 0, 1.15), (0.5, 0.3, 0.7), M["CLOTH_GREEN"])
S(m, "head", (0, 0, 1.72), 0.16, M["SKIN"])
for j, ax in enumerate((0.32, -0.32)):
    C(m, "arm%d" % j, (ax, 0, 1.15), 0.07, 0.6, M["CLOTH_GREEN"], 8)
m = "airship"
bal = S(m, "balloon", (0, 0, 3.0), 1.6, BEIGE, 14)
bal.scale = (2.0, 1.1, 1.0)
K(m, "gondola", (0, 0, 1.2), (1.6, 0.7, 0.5), M["WOOD"])
K(m, "fin", (1.8, 0, 3.0), (0.8, 0.08, 0.6), M["CLOTH_RED"])

# pack + origin + grid rows 2+
src = open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\18_pack.py", encoding="utf-8").read()
src = src.replace('def group_key(n):\n', 'def group_key(n):\n    if n.startswith("kit_"):\n        return n.split("__")[0]\n')
src = src.replace('def friendly(key):\n', 'def friendly(key):\n    if key.startswith("kit_"):\n        return key\n')
src = src.replace('r"^(barrel_', 'r"^(kit_[a-z0-9_]+|barrel_')
exec(src)

mods = sorted(o.name for o in bpy.data.objects
              if o.name.startswith("kit_") and o.name not in
              ("kit_aqueduct_arch", "kit_cathedral", "kit_house_stone_shop",
               "kit_house_stone_small", "kit_house_timber", "kit_tower_round",
               "kit_tower_spiral", "kit_walkway_bridge"))
for i, nm in enumerate(mods):
    o = bpy.data.objects[nm]
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    h = max(p.z for p in bb) - min(p.z for p in bb)
    col, row = i % 4, 2 + i // 4
    o.location = (-18 + col * 12, -160 - row * 14, h / 2)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
set_camera((-10, -95, 30.0), (0, -185, 0.0))
bpy.data.objects["SCENE_CAM"].data.lens = 28
sc.render.filepath = r"C:\Users\Bluze\AppData\Local\hermes\cache\scratch\scene_village\render21_kit.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=SCR + r"\21_kit_b.blend")
print("KIT_B modules:", len(mods))