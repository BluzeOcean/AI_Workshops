# The Unreal Python API in UE 5.9 — the names that moved

**Status:** active

**Date:** 2026-11-29

The names below are the ones that cost time on this build. They were read off
the live module with `dir()`, not from documentation. Everything else in the
Python API is standard; this is the short list of what moved.

| The old name | The 5.9 name | Why it matters |
|---|---|---|
| `unreal.KismetEditorLibrary` | `unreal.BlueprintEditorLibrary` | The Blueprint compiler moved library. `compile_blueprint` lives on the new one. |
| `IAssetRegistry::Get(filter, out)` | `IAssetRegistry::GetAssets(filter, out)` | The old name is gone; `Get` is now a static accessor and the call does not resolve. |
| `unreal.Paths.convert_path(...)` | nothing — it does not exist | `unreal.Paths.project_dir()` already returns a usable path. |
| `Blueprint.get_parent_class()` | `Blueprint.get_blueprint_parent_class()` | The old one raises `AttributeError`. |
| `unreal.EditorAssetLibrary.save_loaded_assets(list)` | same name, **plural** | There is a batch form as well as the singular one; the singular takes one path. |
| `unreal.Class.has_any_class_flags(...)` | **not available** | The Python `Class` object exposes no flags API at all: no `has_any_class_flags`, no `is_abstract`, no `get_class_flags`, and there is no `unreal.ClassFlags`. To check `CLASS_Abstract` you need C++ — an automation test reading `Class->HasAnyClassFlags(CLASS_Abstract)`. |
| `level.get_world_settings()` | `world.get_world_settings()` | The world settings hang off the **World**, not off the PersistentLevel. `EditorLevelLibrary.get_editor_world()` gives the world; `LevelEditorSubsystem.get_current_level()` gives the level, and the level has no `get_world_settings`. |
| `unreal.EditorLevelLibrary` | still there, but `LevelEditorSubsystem` is the modern one | `EditorLevelLibrary` is deprecated and warns; `unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)` is the current form. |

Two more that are not renames but bite:

- **`unreal.Blueprint.generated_class`** is how you get the class a Blueprint
  produces. Casting the *asset* to `UClass` finds nothing: the asset is a
  `UBlueprint`, and `Blueprint->GeneratedClass` is the class.
- **`unreal.EditorAssetLibrary.list_assets(path, recursive=True,
  include_folder=False)`** returns asset paths, and `include_folder=False` is
  the default worth keeping — with it on, the folder entries come back too and
  every one of them fails to load.

**Applies when:** a Python script touches Blueprints, the asset registry,
class defaults or a level's WorldSettings, and an `AttributeError` or a
"function does not take N arguments" appears. Read the name off the live
module before assuming a capability is missing:

```python
import unreal
unreal.log("PROBE " + ", ".join(sorted(n for n in dir(unreal) if "Blueprint" in n)))
```

**Related:** the procedure that uses most of these is
[`ue-op-build-blueprint-children`](../../.skills/ue-op-build-blueprint-children/SKILL.md).
