# logic_check.py — three-angle logic gate for a modular-kit scene.
# exec() inside Blender bpy. Tune CORRIDOR / CAMS to the scene.
import bpy
from mathutils import Vector

CORRIDOR = (-2.6, 2.6, -14.0, 46.0)   # x0, x1, y0, y1 of street + sidewalk margin
HEAD_Z = 3.0
INSTANCE_PREFIXES = ("pl_", "pl2_", "pl3_")
ALLOWED_PREFIXES = ("pl_", "pl2_", "pl3_", "kit_", "palette_ground",
                    "scene_ground", "SCENE_")
# objects allowed inside the corridor (street furniture / surface)
CORRIDOR_OK = ("road_tile", "npc", "curb")
# flat-by-design props that must not trip the stray heuristic
STRAY_OK = CORRIDOR_OK + ("fern", "vine", "rune", "planter")
# linear props that must run along the street axis (yaw ~90 deg or 270)
LINEAR = ("curb", "rail", "fence", "balustrade")


def world_bbox(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


def check():
    x0, x1, y0, y1 = CORRIDOR
    viol, strays, orphans, skew = [], [], [], []
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        if not o.name.startswith(ALLOWED_PREFIXES):
            orphans.append(o.name)
            continue
        bb = world_bbox(o)
        if o.name.startswith(INSTANCE_PREFIXES):
            in_corridor = (bb[0] < x1 and bb[1] > x0 and bb[2] < y1
                           and bb[3] > y0 and bb[4] < HEAD_Z)
            if in_corridor and not any(k in o.name for k in CORRIDOR_OK):
                viol.append((o.name, [round(v, 1) for v in bb[:4]]))
            if any(k in o.name for k in LINEAR):
                import math
                yaw = math.degrees(o.rotation_euler.z) % 180
                if abs(yaw) > 5 and abs(yaw - 90) > 5:
                    skew.append((o.name, round(yaw, 1)))
        # strays: instance-level objects lying flat in open grass far from any row
        if (o.name.startswith(INSTANCE_PREFIXES)
                and not any(k in o.name for k in STRAY_OK)
                and bb[4] < 0.05 and bb[5] < 0.6):
            strays.append((o.name, round(o.matrix_world.translation.x, 1),
                           round(o.matrix_world.translation.y, 1)))
    print("corridor violations:", viol)
    print("skewed linear props:", skew)
    print("flat strays:", strays)
    print("orphans:", orphans)
    return not (viol or skew or orphans)


if __name__ == "__main__" or True:
    check()