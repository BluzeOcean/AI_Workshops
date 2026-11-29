# APawn creates no root component of its own

**Status:** active

**Date:** 2026-11-29
**Symptom:** A warning at spawn time, on every instance:

```
LogActor: Warning: BP_Irn_CameraPawn_C /Game/...:PersistentLevel.BP_Irn_CameraPawn_C_0
has natively added scene component(s), but none of them were set as the actor's
RootComponent - picking one arbitrarily
```

and the components are not attached to anything: the rig hangs in the world
where the actor is, not where the actor's transform says it should.

**Cause:** `APawn` does **not** create a root component. `ACharacter` does (the
capsule), `AActor` does not, and `APawn` — which sits between them — does not
either. A pawn that adds components of its own must add a root.

**Fix:** Create one, before anything is attached to it:

```cpp
AIrn_CameraPawn::AIrn_CameraPawn()
{
    // APawn creates no root of its own. An actor with components and no root
    // is an error the engine reports at spawn time.
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    ...
}
```

The guard that looks defensive — `if (RootComponent) { ... SetupAttachment(...) }` —
is what hides this: the attachment is silently skipped, the engine picks a
root "arbitrarily" later, and nothing says the attachment never happened.

**Applies when:** a native actor class other than `ACharacter` (or
`ADefaultPawn`, which makes its own) creates scene components. The symptom
names the actor, so it is easy to miss in a log full of spawn warnings.

**Related:** the sibling trap in
[`2026-11-29-a-nested-components-parent-is-not-remapped-into-a-blueprint.md`](2026-11-29-a-nested-components-parent-is-not-remapped-into-a-blueprint.md).
