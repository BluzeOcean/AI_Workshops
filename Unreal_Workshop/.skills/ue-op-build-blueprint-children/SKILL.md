---
name: ue-op-build-blueprint-children
description: Use when a project gives a native C++ class its Blueprint child, or wires a game mode's class slots (DefaultPawnClass, PlayerControllerClass, HUDClass, GameStateClass) to those children — creates them headlessly from a script, verifies the slots, and points a level's override at the result. Skip for a live-editor Blueprint edit (use ue-op-create-blueprint), and skip when only the class slot needs changing (use ue-op-setup-game-mode).
---

# ue-op-build-blueprint-children — a class set, headlessly

A project's shell is usually a set of native C++ classes, each `UCLASS(abstract)`,
each with exactly one Blueprint child — the concrete class a designer places.
The game mode then points its class slots at those children.

This does that **without the editor GUI and without MCP**, so it can be run and
re-run unattended, and it reports what it did as JSON.

It is a **build** step: the same script is the thing that produces the assets,
so re-running it is how you find out whether the tree is still right.

---

## Procedure

### 1. Resolve the engine — do not assume it

```powershell
Get-ChildItem "C:\Program Files\Epic Games\UE_*\Engine\Build\Build.version" |
  ForEach-Object {
    $v = Get-Content $_.FullName -Raw | ConvertFrom-Json
    [pscustomobject]@{ Engine = $_.Directory.Parent.Parent.FullName
                       Version = [version]"$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)" }
  } | Sort-Object Version -Descending | Select-Object -First 1
```

Take the first row. **Never read the launcher registry** — it does not list
every install.

### 2. Write the spec

The spec says which native class gets which Blueprint child, where the child
lives, which game mode gets which slots, and which level's override to point
at it. `scripts/build_blueprint_children.py` reads it from the environment
variable `BLUEPRINT_SPEC`, or from `spec.json` beside the script.

```json
{
  "children": [
    { "name": "BP_MyGameMode", "folder": "/Game/MyGame/Core",
      "parent": "/Script/MyGame.MyGameMode" },
    { "name": "BP_MyPawn", "folder": "/Game/MyGame/Core",
      "parent": "/Script/MyGame.MyPawn" }
  ],
  "game_mode": {
    "asset": "/Game/MyGame/Core/BP_MyGameMode",
    "slots": { "default_pawn_class": "/Game/MyGame/Core/BP_MyPawn" }
  },
  "level_override": {
    "level": "/Game/MyGame/Maps/MyMap",
    "game_mode": "/Game/MyGame/Core/BP_MyGameMode"
  }
}
```

**The parent path is the class's OBJECT name, not its C++ name.** Unreal
strips the type letter from the object name: the C++ class `AMyGameMode` is
`/Script/MyGame.MyGameMode`, and `MyGameMode_C` is the generated class a
Blueprint produces.

### 3. Run it

```powershell
$env:BLUEPRINT_SPEC = "<path to the spec.json>"
& "<engine>\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" `
  "<project>\<Project>.uproject" -run=pythonscript `
  -script="<path to build_blueprint_children.py>" -unattended -nosplash -NullRHI
```

It writes `<spec>_report.json` beside the spec. **Every step in the report
says `ok`: true or false, and the report is written even when the script
fails** — a run that produced nothing and said nothing is the run that costs
the most.

### 4. Read the report, then verify

The report says what it wrote and what it read back. It does not replace a
real run: the thing that catches a slot that silently kept its inherited value
is the read-back **after the compile**, which the script does and a human
checking by eye will not.

---

## Failure modes

| What you see | What it means | What to do |
|---|---|---|
| `AttributeError: 'Blueprint' object has no attribute 'get_parent_class'` | the method was renamed | use `get_blueprint_parent_class()` |
| `AttributeError: module 'unreal' has no attribute 'KismetEditorLibrary'` | the library was renamed | use `BlueprintEditorLibrary` — the script tries both |
| `AttributeError: 'Class' object has no attribute 'has_any_class_flags'` | the Python `Class` object has no flags API at all | check `CLASS_Abstract` in C++, in an automation test |
| `AttributeError: 'Level' object has no attribute 'get_world_settings'` | you have the level, not the world | `unreal.EditorLevelLibrary.get_editor_world().get_world_settings()` |
| The slot read back as the OLD value | the compile discarded the class default | write → compile → read back, in that order |
| The script reported success and no file appeared | nothing was saved | a commandlet exits without flushing; the script calls `save_dirty_packages` — if you changed it, save explicitly |
| The Blueprint will not load, or its parent is `None` | the native class was **renamed** | the asset still imports the old class name. Add a class redirect to `DefaultEngine.ini` (`+ActiveClassRedirects=(OldClassName="...",NewClassName="...")`) and reload, or reparent the Blueprint in the editor |
| The level still plays the old game mode | the override was not updated | the level override beats the project default and lives in the `.umap` — it is not the ini. The script sets it; check that it saved |

---

## Rules that keep it from rotting

- **One child per class.** The point of the Blueprint child is that it is
  *the* concrete class. Two children of the same native class means one of
  them is a second asset with one job.
- **A slot points at a generated class**, `BP_Name_C`, never at the asset.
- **The child lives in the folder the source tree mirrors.** `Character/`
  in the source, `Blueprints/Character/` in the content.
- **Re-running is free.** The script is idempotent: it re-reads what is there
  and re-verifies it, and changes nothing that is already right.

---

## Related

- `.vault/model-notes/2026-11-29-the-unreal-python-api-in-ue-5-9.md` — the
  names that moved in 5.9
- `.vault/lessons/2026-11-26-uht-rejects-a-uproperty-of-an-unreflected-type.md`
  — the other two errors that wear a C++ error's clothes
- `ue-op-create-blueprint` — the live-editor, MCP-driven equivalent
- `ue-op-setup-game-mode` — binding a pawn to a level in a running editor
