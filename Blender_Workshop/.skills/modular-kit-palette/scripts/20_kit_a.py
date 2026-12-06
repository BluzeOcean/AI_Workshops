# 20_kit_a.py — round 2: clear scene, model modular architecture kit off-camera,
# pack each module to one mesh, re-center origins, lay out a palette grid behind camera.
import math
exec(open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\common.py").read())

GLASS = mat("VS_GLASS", (0.45, 0.65, 0.72), 0.25)
CRYSTAL = mat("VS_CRYSTAL", (0.62, 0.35, 0.92), 0.3)
cb = CRYSTAL.node_tree.nodes.get("Principled BSDF")
cb.inputs["Emission Color"].default_value = (0.62, 0.35, 0.92, 1)
cb.inputs["Emission Strength"].default_value = 3.0

# ---- clear the scene (keep camera + sun) ----
for o in list(bpy.data.objects):
    if o.name not in ("SCENE_CAM", "SCENE_SUN"):
        bpy.data.objects.remove(o, do_unlink=True)

def K(mod, part, c, s, m, yaw=0.0, rot=None):
    return box("kit_%s__%s" % (mod, part), c, s, m, yaw, rot)

def cone(name, c, r, h, m, n=12):
    verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), -h / 2)
             for i in range(n)]
    verts.append((0, 0, h / 2))
    faces = [tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n) for i in range(n)]
    return add_mesh(name, verts, faces, m, c)

# ---- kit_house_timber ----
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
K(m, "awnpost0", (1.4, -3.9, 1.4), (0.12, 0.12, 2.6), M["TIMBER"])
K(m, "awnpost1", (-1.4, -3.9, 1.4), (0.12, 0.12, 2.6), M["TIMBER"])

# ---- kit_house_stone_shop ----
m = "house_stone_shop"
K(m, "walls", (0, 0, 2.2), (6.0, 5.0, 4.4), M["STONE"])
K(m, "roofL", (0, -1.6, 5.3), (6.6, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (math.radians(38), 0, 0))
K(m, "roofR", (0, 1.6, 5.3), (6.6, 3.4, 0.3), M["ROOF_SHINGLE"], 0, (-math.radians(38), 0, 0))
K(m, "ridge", (0, 0, 6.4), (6.7, 0.4, 0.3), M["ROOF_SHINGLE"])
K(m, "door", (1.6, -2.52, 1.5), (1.2, 0.1, 2.2), M["TIMBER"])
K(m, "shopwin", (-1.2, -2.52, 2.2), (2.0, 0.1, 1.4), GLASS)
K(m, "canopy", (-1.2, -3.3, 3.1), (2.6, 1.6, 0.12), M["CLOTH_RED"], 0, (math.radians(10), 0, 0))
K(m, "chim", (-2.0, 1.0, 6.4), (0.7, 0.7, 1.4), M["STONE"])

# ---- kit_house_stone_small ----
m = "house_stone_small"
K(m, "walls", (0, 0, 1.9), (4.0, 4.0, 3.8), M["STONE"])
K(m, "roofL", (0, -1.3, 4.6), (4.6, 2.8, 0.3), M["ROOF_SHINGLE"], 0, (math.radians(38), 0, 0))
K(m, "roofR", (0, 1.3, 4.6), (4.6, 2.8, 0.3), M["ROOF_SHINGLE"], 0, (-math.radians(38), 0, 0))
K(m, "ridge", (0, 0, 5.5), (4.7, 0.4, 0.3), M["ROOF_SHINGLE"])
K(m, "door", (0, -2.02, 1.3), (1.0, 0.1, 1.8), M["TIMBER"])
K(m, "win", (1.2, -2.02, 2.2), (0.8, 0.08, 0.9), GLASS)

# ---- kit_tower_spiral ----
m = "tower_spiral"
K(m, "shaft", (0, 0, 3.5), (3.2, 3.2, 7.0), M["STONE"], 0)
bpy.data.objects.remove(bpy.data.objects["kit_tower_spiral__shaft"], do_unlink=True)
c = cyl("kit_tower_spiral__shaft", (0, 0, 3.5), 1.6, 7.0, M["STONE"], 16)
for i in range(3):
    cyl("kit_tower_spiral__cap%d" % i, (0, 0, 7.2 + i * 0.6), 1.9 - i * 0.55, 0.7, M["ROOF_SHINGLE"], 16)
for i in range(14):
    a = i * 0.5
    box("kit_tower_spiral__step%d" % i,
        (math.cos(a) * 1.9, math.sin(a) * 1.9, 0.4 + i * 0.45),
        (1.1, 0.5, 0.12), M["STONE"], a)

# ---- kit_tower_round ----
m = "tower_round"
cyl("kit_tower_round__shaft", (0, 0, 2.5), 1.2, 5.0, M["STONE"], 16)
cyl("kit_tower_round__cap0", (0, 0, 5.3), 1.5, 0.6, M["ROOF_SHINGLE"], 16)
cyl("kit_tower_round__cap1", (0, 0, 5.9), 0.9, 0.7, M["ROOF_SHINGLE"], 16)

# ---- kit_cathedral ----
m = "cathedral"
K(m, "base", (0, 0, 2.5), (8.0, 6.0, 5.0), M["STONE"])
for i, (sx, sy, h) in enumerate([(-2.5, -1.5, 4.0), (0, 0, 6.0), (2.5, -1.5, 4.5)]):
    cyl("kit_cathedral__spire%d" % i, (sx, sy, 5.0 + h / 2), 1.1, h, M["STONE"], 12)
    cone("kit_cathedral__tip%d" % i, (sx, sy, 5.0 + h + 0.9), 0.85, 2.0, M["MOUNTAIN"], 12)
    K(m, "crystal%d" % i, (sx, sy - 1.15, 5.0 + h * 0.6), (0.3, 0.3, 0.9), CRYSTAL)

# ---- kit_aqueduct_arch ----
m = "aqueduct_arch"
for i, px in enumerate((0, 4, 8)):
    K(m, "pier%d" % i, (px, 0, 3.0), (1.4, 1.4, 6.0), M["STONE"])
K(m, "deck", (4, 0, 6.3), (10.5, 1.8, 0.8), M["STONE"])
K(m, "rail", (4, 0.8, 7.0), (10.5, 0.2, 0.6), M["STONE"])
cyl("kit_aqueduct_arch__arch0", (2, 0, 4.4), 1.3, 1.4, M["STONE"], 16, 0.0, (math.pi / 2, 0, 0))
cyl("kit_aqueduct_arch__arch1", (6, 0, 4.4), 1.3, 1.4, M["STONE"], 16, 0.0, (math.pi / 2, 0, 0))

# ---- kit_walkway_bridge ----
m = "walkway_bridge"
K(m, "deck", (0, 0, 2.0), (6.0, 1.6, 0.3), M["WOOD"])
K(m, "rail0", (0, -0.75, 2.5), (6.0, 0.1, 0.9), M["WOOD"])
K(m, "rail1", (0, 0.75, 2.5), (6.0, 0.1, 0.9), M["WOOD"])
K(m, "pier0", (-2.4, 0, 1.0), (0.5, 0.5, 2.0), M["STONE"])
K(m, "pier1", (2.4, 0, 1.0), (0.5, 0.5, 2.0), M["STONE"])

# ---- pack + origin + palette grid ----
src = open(r"V:\04_Projects\Workshops\Blender_Workshop\work\scene\18_pack.py", encoding="utf-8").read()
src = src.replace('def group_key(n):\n', 'def group_key(n):\n    if n.startswith("kit_"):\n        return n.split("__")[0]\n')
src = src.replace('def friendly(key):\n', 'def friendly(key):\n    if key.startswith("kit_"):\n        return key\n')
src = src.replace('r"^(barrel_', 'r"^(kit_[a-z0-9_]+|barrel_')
exec(src)

box("palette_ground", (0, -167, -0.25), (95, 70, 0.5), M["GRASS"])
mods = sorted(o.name for o in bpy.data.objects if o.name.startswith("kit_"))
for i, nm in enumerate(mods):
    o = bpy.data.objects[nm]
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    h = max(p.z for p in bb) - min(p.z for p in bb)
    col, row = i % 4, i // 4
    o.location = (o.location.x + (-18 + col * 12 - o.location.x),
                  o.location.y + (-160 - row * 14 - o.location.y),
                  o.location.z + (h / 2 - o.location.z))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
set_camera((-10, -105, 24.0), (0, -168, 0.0))
bpy.data.objects["SCENE_CAM"].data.lens = 30
sc.render.filepath = r"C:\Users\Bluze\AppData\Local\hermes\cache\scratch\scene_village\render20_kit.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=SCR + r"\20_kit_a.blend")
print("KIT_A modules:", mods)