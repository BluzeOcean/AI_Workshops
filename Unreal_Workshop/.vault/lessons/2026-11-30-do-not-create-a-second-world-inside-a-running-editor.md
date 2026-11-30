# Do not create a second world inside a running editor - it crashes the editor

**Status:** active

**Date:** 2026-11-30

**Symptom:** An automation test created a world for itself:

```cpp
UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
FWorldContext& Context = GEngine->CreateNewWorldContext(EWorldType::Game);
Context.SetCurrentWorld(World);
World->InitializeNewWorld(UWorld::InitializationValues()...);
```

The test then spawned an actor into it, and the **editor died**:

```
LogWindows: Error: Cannot generate unique name for 'WorldSettings' in level 'Level /Temp/Untitled_1.Untitled:PersistentLevel'.
...
LogExit: Executing StaticShutdownAfterError
```

**Cause:** the new world takes the default name `Untitled_1`, and the editor's own open
level is already called `Untitled_1`. The world's persistent level cannot create its
`WorldSettings` actor because the name is taken, and the failure is fatal rather than a
handled error. This is specific to the **editor** context: in a headless commandlet
there is no second level, so the same code does not fail.

**Fix: do not create a world in an editor-context test.** Ask what the test actually
needs. A test of a squad's roster and morale needs *objects*, not a world, and
`NewObject<T>()` on a concrete class is enough:

```cpp
ARTSTestUnit* Unit = NewObject<ARTSTestUnit>();
```

Two things to know about `NewObject` on an Actor-derived class:

- **It returns null for an abstract class**, with an ensure: *"Class which was marked
  abstract was trying to be loaded"*. A framework's base classes are usually abstract,
  so the test needs a **concrete fixture** - a small `UCLASS` subclass of its own,
  declared in the test's folder.
- **The actor has no world.** `GetWorld()` returns null, `BeginPlay` never runs, and
  the actor's location is its root component's transform - zero by default. That is
  enough for rules that are about data, and not enough for rules that are about
  behaviour in a world.

**The rule:** an editor-context test that needs actors is a test that wants a fixture,
not a world. Reach for a world only in a headless run, where it is safe.

---

**A second rule from the same build, worth its own line:** *a module must declare every
engine module its own headers expose.* A plugin module whose public header mentions
`FGameplayTagContainer` must list `GameplayTags` in its own `PublicDependencyModuleNames`.
Relying on it arriving through another module works in the **game** target, where every
module links into one executable, and fails in the **editor** target, where every module
is its own DLL:

```
Module.RTSEntities.cpp.obj : error LNK2019: unresolved external symbol
  "__declspec(dllimport) class UScriptStruct * __cdecl Z_Construct_UScriptStruct_FGameplayTag(...)"
```

The build that shows it is the editor build; the game build is green. **Always build
both targets** - the editor target is the one that catches the missing import.
