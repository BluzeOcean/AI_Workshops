"""
Builds the Blueprint children of a set of native C++ classes, and wires a game
mode's class slots to them.

Driven by a JSON spec. The spec path comes from the environment variable
BLUEPRINT_SPEC, or from spec.json beside this file.

    {
      "children": [
        { "name": "BP_MyGameMode",
          "folder": "/Game/MyGame/Core",
          "parent": "/Script/MyGame.MyGameMode" },
        { "name": "BP_MyPawn",
          "folder": "/Game/MyGame/Core",
          "parent": "/Script/MyGame.MyPawn" }
      ],
      "game_mode": {
        "asset": "/Game/MyGame/Core/BP_MyGameMode",
        "slots": {
          "default_pawn_class": "/Game/MyGame/Core/BP_MyPawn"
        }
      },
      "level_override": {
        "level": "/Game/MyGame/Maps/MyMap",
        "game_mode": "/Game/MyGame/Core/BP_MyGameMode"
      }
    }

Every step is idempotent: re-running it re-reads what is there and re-verifies
it, and changes nothing that is already right.

Writes a JSON report next to the spec.

Run headless:

    UnrealEditor-Cmd.exe <project> -run=pythonscript \
      -script="<this file>" -unattended -nosplash -NullRHI

See the skill for the failure modes.
"""

import io
import json
import os

import unreal

LOG_PREFIX = "[BlueprintChildren]"


def spec_path():
    from_env = os.environ.get("BLUEPRINT_SPEC")
    if from_env:
        return from_env
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json")


SPEC_PATH = spec_path()
report = {"steps": [], "warnings": []}


def log(msg):
    unreal.log("%s %s" % (LOG_PREFIX, msg))


def step(name, ok, detail=""):
    report["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)})
    log("%s %s %s" % ("OK  " if ok else "FAIL", name, detail))
    return ok


def warn(msg):
    report["warnings"].append(str(msg))
    log("WARN %s" % msg)


# ------------------------------------------------------------------ the pieces

def compile_blueprint(bp):
    """Compiles a Blueprint.

    The library was renamed between engine versions - KismetEditorLibrary in
    UE4, BlueprintEditorLibrary in UE5 - so both are tried rather than
    guessing one and failing on an AttributeError.
    """
    last = None
    for lib_name in ("BlueprintEditorLibrary", "KismetEditorLibrary"):
        lib = getattr(unreal, lib_name, None)
        if lib is None:
            continue
        fn = getattr(lib, "compile_blueprint", None)
        if fn is None:
            continue
        try:
            fn(bp)
            return True
        except Exception as exc:
            last = exc
    warn("compile %s said: %s" % (bp.get_name(), last))
    return False


def generated_class(bp):
    """The class a Blueprint produces.

    The ASSET is a UBlueprint; casting it to UClass finds nothing. This is the
    class a class slot must point at.
    """
    try:
        return bp.generated_class()
    except Exception:
        try:
            return bp.get_editor_property("generated_class")
        except Exception as exc:
            warn("no generated class for %s: %s" % (bp.get_name(), exc))
            return None


def class_defaults(bp):
    """The Blueprint's class defaults - the CDO a designer edits."""
    gen_class = generated_class(bp)
    if gen_class is None:
        return None
    cdo = unreal.get_default_object(gen_class)
    if cdo is None:
        warn("no CDO for %s" % bp.get_name())
    return cdo


def save(bp):
    """Puts the asset on disk.

    A commandlet exits without flushing, and an asset that only exists in
    memory did not happen.
    """
    for attempt in (lambda: unreal.EditorAssetLibrary.save_loaded_asset(bp, False),
                    lambda: unreal.EditorAssetLibrary.save_asset(bp.get_path_name())):
        try:
            if attempt():
                return True
        except Exception as exc:
            warn("save %s said: %s" % (bp.get_name(), exc))
    warn("save %s did not report success" % bp.get_name())
    return False


# ------------------------------------------------------------------ the work

def build_child(entry):
    """Makes the Blueprint child of one native class, if it is not there."""
    name = entry["name"]
    folder = entry["folder"]
    parent_path = entry["parent"]
    full_path = "%s/%s" % (folder, name)

    existing = unreal.EditorAssetLibrary.does_asset_exist(full_path)
    if existing:
        bp = unreal.load_asset(full_path)
        if bp is not None:
            log("%s already exists" % full_path)
            return bp
        warn("%s exists but will not load" % full_path)
        return None

    parent = unreal.load_class(None, parent_path)
    if parent is None:
        step("create %s" % full_path, False, "parent class not found: %s" % parent_path)
        return None

    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", parent)

    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, folder, unreal.Blueprint, factory)
    if bp is None:
        step("create %s" % full_path, False, "create_asset returned None")
        return None

    step("create %s" % full_path, True, "child of %s" % parent_path)
    return bp


def wire_slots(spec, made):
    """Sets the game mode's class slots, and READS THEM BACK after a compile.

    A class default written through the CDO can be discarded by the compile,
    and a slot that silently kept its inherited value is a mission with the
    wrong pawn in it. So: write, compile, then read.
    """
    game_mode_spec = spec.get("game_mode")
    if not game_mode_spec:
        return

    asset_path = game_mode_spec["asset"]
    bp = made.get(asset_path) or unreal.load_asset(asset_path)
    if bp is None:
        step("game mode slots", False, "%s not found" % asset_path)
        return

    expected = {}
    for prop, target_path in (game_mode_spec.get("slots") or {}).items():
        target = unreal.load_asset(target_path)
        if target is None:
            step("slot %s" % prop, False, "%s not found" % target_path)
            continue
        target_class = generated_class(target)
        if target_class is None:
            step("slot %s" % prop, False, "no generated class")
            continue

        cdo = class_defaults(bp)
        if cdo is None:
            step("slot %s" % prop, False, "no CDO")
            continue

        try:
            cdo.set_editor_property(prop, target_class)
        except Exception as exc:
            warn("set %s.%s said: %s" % (asset_path, prop, exc))
            continue

        expected[prop] = target_class
        step("slot %s -> %s" % (prop, target_path), True, "written")

    compile_blueprint(bp)

    cdo = class_defaults(bp)
    if cdo is not None:
        for prop, target_class in expected.items():
            try:
                current = cdo.get_editor_property(prop)
            except Exception as exc:
                warn("read back %s said: %s" % (prop, exc))
                continue
            step("verify %s" % prop, current == target_class, str(current))

    save(bp)


def set_level_override(spec):
    """Points a level's WorldSettings.DefaultGameMode at the game mode.

    The override beats the project default and takes effect immediately, where
    an .ini edit does not - the config CDO is loaded at editor startup. A
    rename that moves the asset but leaves the level naming the old one is a
    rename that did not happen.
    """
    override = spec.get("level_override")
    if not override:
        return

    level_path = override["level"]
    game_mode_path = override["game_mode"]

    game_mode = unreal.load_asset(game_mode_path)
    if game_mode is None:
        step("level override", False, "%s not found" % game_mode_path)
        return
    target_class = generated_class(game_mode)
    if target_class is None:
        step("level override", False, "no generated class")
        return

    subsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not subsystem.load_level(level_path):
        step("level override", False, "could not load %s" % level_path)
        return

    # The WORLD, not the level: get_world_settings() hangs off the world, and
    # the editor subsystem hands back the PersistentLevel instead.
    world = unreal.EditorLevelLibrary.get_editor_world()
    settings = world.get_world_settings() if world else None
    if settings is None:
        step("level override", False, "no WorldSettings in the level")
        return

    settings.set_editor_property("default_game_mode", target_class)
    current = settings.get_editor_property("default_game_mode")
    if current != target_class:
        warn("level override did not take (read back %s)" % current)
        return

    saved = unreal.EditorAssetLibrary.save_asset(level_path, False)
    step("level override -> %s" % game_mode_path, bool(saved),
         "%s saved" % level_path if saved else "save failed")


def main():
    log("start")
    try:
        if not os.path.exists(SPEC_PATH):
            step("the spec", False, "no spec at %s" % SPEC_PATH)
            return

        with io.open(SPEC_PATH, encoding="utf-8") as f:
            spec = json.load(f)

        made = {}
        for entry in spec.get("children") or []:
            bp = build_child(entry)
            if bp is None:
                continue
            made["%s/%s" % (entry["folder"], entry["name"])] = bp

            parent = bp.get_blueprint_parent_class()
            step("%s's parent" % entry["name"],
                 parent is not None and parent.get_path_name() == entry["parent"],
                 parent.get_path_name() if parent else "none")

        wire_slots(spec, made)

        for bp in made.values():
            compile_blueprint(bp)
            save(bp)

        set_level_override(spec)

        # Anything still dirty goes to disk.
        try:
            unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        except Exception as exc:
            warn("save_dirty_packages said: %s" % exc)

    except Exception as exc:
        step("the script", False, "%s: %s" % (type(exc).__name__, exc))
        raise

    finally:
        report["ok"] = all(s["ok"] for s in report["steps"])
        report_path = os.path.splitext(SPEC_PATH)[0] + "_report.json"
        with io.open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1, default=str)
        log("report written to %s" % report_path)
        log("done")


main()
