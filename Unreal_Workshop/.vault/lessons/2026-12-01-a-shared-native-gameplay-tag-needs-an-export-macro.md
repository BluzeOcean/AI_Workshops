# A shared native gameplay tag needs an export macro

**Status:** active

**Date:** 2026-12-01

**Symptom:** A framework declared its native gameplay tags in one module and used them in
another. The **game** target linked. The **editor** target did not:

```
RTSUnit.cpp.obj : error LNK2001: unresolved external symbol
  "class FNativeGameplayTag TAG_RTS_Event_Unit_Damaged"
```

**Cause:** Unreal's `UE_DECLARE_GAMEPLAY_TAG_EXTERN` declares the variable with **no
export**:

```cpp
#define UE_DECLARE_GAMEPLAY_TAG_EXTERN(TagName) extern FNativeGameplayTag TagName;
```

In the game target every module links into one executable and the symbol is there. In the
editor target every module is its own DLL, and a variable with no `__declspec(dllexport)`
is invisible across the boundary.

This is the same family as *"a module declares every engine module its own headers
expose"* — a thing that is fine in one target and fatal in the other.

**Fix:** declare and define the tag with the module's own export macro. Wrap the engine's
two macros rather than copying their bodies, so the engine's own guards survive:

```cpp
// In the public header:
#define RTS_DECLARE_GAMEPLAY_TAG_EXTERN(TagName) RTSCORE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(TagName)

// In the private .cpp:
#define RTS_DEFINE_GAMEPLAY_TAG(TagName, Tag)   RTSCORE_API UE_DEFINE_GAMEPLAY_TAG(TagName, Tag)
```

**Always build both targets.** The game target being green means nothing here — the
editor target is the one that finds a missing export.

**Applies when:** a native gameplay tag is declared in one module and used in another;
the editor target fails to link on a `FNativeGameplayTag`; a symbol is missing from the
editor build but present in the game build.
