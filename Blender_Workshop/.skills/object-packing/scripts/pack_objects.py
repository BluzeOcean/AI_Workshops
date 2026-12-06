# 18_pack.py — pack component objects into one mesh per logical prop.
# Usage: exec(...) with PACK_DRY=True to preview, False to join.
import re

PACK_DRY = False

MECH_SET = {
    "torso", "head", "pelvis", "pauld_R", "pauld_L", "uarm_R", "uarm_L",
    "farm_R", "farm_L", "thigh_R", "thigh_L", "shin_R", "shin_L",
    "foot_R", "foot_L", "fist_R", "fist_L", "wrist_R", "wrist_L",
    "chest_plate", "visor", "eye_l", "eye_r", "mech_pack",
}

def group_key(n):
    m = re.match(r"^(vs_y_barrel_\d+)", n)
    if m: return m.group(1)
    m = re.match(r"^vs_s_[a-z]+(\d+)", n)
    if m: return "sheep_" + m.group(1)
    m = re.match(r"^vs_y_vil_(\d+)", n) or re.match(r"^vs_y_vilh_(\d+)", n) \
        or re.match(r"^vs_v_(?:bf|bt)_b(\d+)", n)
    if m: return "vil_" + m.group(1)
    m = re.match(r"^vs_y_vil2_(\d+)", n) or re.match(r"^vs_y_vilh2_(\d+)", n)
    if m: return "vil2_" + m.group(1)
    m = re.match(r"^vs_v_pine_(\d)(\d)\d", n)
    if m: return "pine_" + m.group(2)
    m = re.match(r"^vs_v_pine_m(\d)(\d)$", n)
    if m: return "pine_m_" + m.group(1)
    m = re.match(r"^(vs_v_pine_\d+)", n)
    if m: return m.group(1)
    m = re.match(r"^vs_v_trunk_(\d+)", n) or re.match(r"^vs_v_fl_(\d+)_", n)
    if m: return "tree2_" + m.group(1)
    if n.startswith("vs_h_"): return "house"
    if n.startswith("vs_b_"): return "bridge"
    if re.match(r"^vs_w_(face|paddle|spoke|hub|rim|post)", n): return "waterwheel"
    if re.match(r"^vs_d_(planks|pile|deck|net)", n): return "dock"
    m = re.match(r"^vs_y_(fp|fr)_(\d+)", n)
    if m: return "fence_" + m.group(2)
    if n.startswith("vs_y_cart"): return "cart"
    if n.startswith("vs_t_"): return "boat"
    if n in MECH_SET or n.startswith("mech_vent") or n.startswith("mech_knee"):
        return "mech"
    return None

def friendly(key):
    m = re.match(r"^vs_y_barrel_(\d+)$", key)
    if m: return "barrel_" + m.group(1)
    m = re.match(r"^sheep_(\d+)$", key)
    if m: return "sheep_" + m.group(1)
    m = re.match(r"^vil_(\d+)$", key)
    if m: return "villager_" + m.group(1)
    m = re.match(r"^vil2_(\d+)$", key)
    if m: return "villager_b" + m.group(1)
    m = re.match(r"^vs_v_pine_(\d+)$", key)
    if m: return "pine_" + m.group(1)
    m = re.match(r"^pine_(\d+)$", key)
    if m: return "pine_" + m.group(1)
    m = re.match(r"^pine_m_(\d+)$", key)
    if m: return "pine_m_" + m.group(1)
    m = re.match(r"^tree2_(\d+)$", key)
    if m: return "tree_b" + m.group(1)
    m = re.match(r"^fence_(\d+)$", key)
    if m: return "fence_" + m.group(1)
    return {"house": "house", "bridge": "bridge", "waterwheel": "waterwheel",
            "dock": "dock", "cart": "cart", "boat": "boat", "mech": "mech"}[key]

groups = {}
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    k = group_key(o.name)
    if k:
        groups.setdefault(k, []).append(o)

multi = {k: v for k, v in groups.items() if len(v) > 1}
print("groups:", len(multi), "objects to pack:", sum(len(v) for v in multi.values()))
for k in sorted(multi):
    print(" ", k, len(multi[k]))

if PACK_DRY:
    print("DRY RUN - nothing joined")
else:
    for k, objs in multi.items():
        # apply modifiers on every member so joins don't drop them
        for o in objs:
            if o.modifiers:
                bpy.context.view_layer.objects.active = o
                for ob in bpy.data.objects:
                    ob.select_set(ob is o)
                bpy.ops.object.convert(target='MESH')
                objs = [bpy.data.objects[x.name] for x in objs]
        active = objs[0]
        bpy.context.view_layer.objects.active = active
        for ob in bpy.data.objects:
            ob.select_set(ob in objs)
        bpy.ops.object.join()
        active.name = friendly(k)

    # origin fix: every packed prop's origin must sit at its geometry center,
    # not at whatever origin the first component happened to have
    ORIG_PAT = re.compile(
        r"^(barrel_\d+|sheep_\d+|villager(_b)?_\d+|pine(_m)?_\d+|tree_b_\d+|"
        r"fence_\d+|house|bridge|waterwheel|dock|cart|boat|mech)$")
    for o in [x for x in bpy.data.objects
              if x.type == 'MESH' and ORIG_PAT.match(x.name)]:
        bpy.context.view_layer.objects.active = o
        for ob in bpy.data.objects:
            ob.select_set(ob is o)
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    print("origins fixed:", sum(1 for x in bpy.data.objects
                                if x.type == 'MESH' and ORIG_PAT.match(x.name)))
    print("packed; mesh objects now:",
          sum(1 for o in bpy.data.objects if o.type == 'MESH'))