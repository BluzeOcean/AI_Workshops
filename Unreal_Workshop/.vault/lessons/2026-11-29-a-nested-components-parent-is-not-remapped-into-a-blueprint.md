# A component's child component is not remapped into a Blueprint instance

**Status:** active

**Date:** 2026-11-29
**Symptom:** An `ensure` at spawn time, on every instance of the Blueprint:

```
LogOutputDevice: Error: === Handled ensure: ===
LogOutputDevice: Error: Ensure condition failed: false  [File:.../Components/SceneComponent.cpp] [Line: 240]
LogOutputDevice: Error: Template Mismatch during attachment. Attaching instanced
component to template component. Parent 'OrderVisuals' (Owner 'Default__BP_Irn_CameraPawn_C')
Self 'PathLine' (Owner 'BP_Irn_CameraPawn_C_0').
```

The engine *refuses* the attachment and returns false, so the child ends up
parented to nothing. Nothing else is wrong: the game runs, the world comes up,
and the error is in the log and nowhere else.

**Cause:** A scene component that creates another scene component as its own
default subobject stores the parent **by pointer** — `SetupAttachment(this)`
inside the child's own constructor. That pointer is remapped when the owning
class is duplicated into a Blueprint's CDO, but it is **not** remapped again
when the actor is instantiated from that CDO. So the instance's child tries to
attach to the CDO's component, and `USceneComponent::AttachToComponent`
refuses it:

```cpp
// if our template type doesn't match
if (Parent->IsTemplate() != IsTemplate())
{
    ensureMsgf(false, TEXT("Template Mismatch during attachment. ..."));
    return false;
}
```

**Fix:** Do not store the parent. Let the engine resolve it at registration
time, against the instance's own owner:

```cpp
// NO SetupAttachment(this) here.
//
// The ribbon and the ring are world objects: they are made ABSOLUTE in
// BeginPlay, so their world transform is their own and the parent is never
// read. Leaving the parent unset costs nothing and avoids the template
// mismatch.
PathLine = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("PathLine"));
DestinationMarker = CreateDefaultSubobject<UDecalComponent>(TEXT("DestinationMarker"));
```

This is only free when the children are absolute (or otherwise independent of
their parent). A child that *must* inherit its parent's transform has to be
attached some other way — create it at runtime with `NewObject` and attach it
there, or keep it at the actor's level, which is what Unreal's own templates do.

**Applies when:** a native C++ class creates a scene component as a subobject
of one of its own scene components, and the class is subclassed by a Blueprint.
The engine's own advice points the same way: primitives normally belong to the
**actor**, not to a component inside it.

**Related:** the sibling trap in
[`2026-11-29-a-pawn-has-no-root-component.md`](2026-11-29-a-pawn-has-no-root-component.md),
which fires at the same moment and in the same class of actor.
