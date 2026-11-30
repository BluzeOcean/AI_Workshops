# The engine's movement components do not fit a Pawn

**Status:** active

**Date:** 2026-12-01

**Symptom:** An RTS unit — a `Pawn`, not a `Character` — was given a
`UCharacterMovementComponent`. It never moved, and every spawned unit logged:

```
LogCharacterMovement: Error: UnrealCharacterMovement owned by ARTSUnit must update a
component owned by a Character
```

**Cause:** `UCharacterMovementComponent` requires an `ACharacter` as its owner.
`SetUpdatedComponent` refuses anything else and returns early:

```cpp
const ACharacter* NewCharacterOwner = Cast<ACharacter>(NewUpdatedComponent->GetOwner());
if (NewCharacterOwner == nullptr)
{
    UE_LOGF(LogCharacterMovement, Error, "%ls owned by %ls must update a component owned by a Character", ...);
    return;
}
```

Assigning `UpdatedComponent` directly — as `ACharacter` itself does — skips the check but
not the consequence: `CharacterOwner` stays null, `HasValidData()` is
`UpdatedComponent && IsValid(CharacterOwner)` and so is false, and `TickComponent` returns
before it simulates anything. **The component is inert.** `GetPawnCapsuleExtent` also has a
bare `check(CharacterOwner)` — a crash in a Development build.

`UFloatingPawnMovement` is valid on a `Pawn`, but it only moves a pawn that has a **local
controller**:

```cpp
const AController* Controller = PawnOwner->GetController();
if (Controller && Controller->IsLocalController())
{
    // ... this is where the pawn moves ...
}
```

**An AI-driven pawn with no controller does not move either.**

**And the reason this is easy to get wrong:** `UCrowdFollowingComponent` is *not* a
movement component. It is a **path following** component — `UPathFollowingComponent` plus
`ICrowdAgentInterface` — and it lives on an `AAIController`. It is the crowd's agent; it
drives whatever pawn it is following. It does not require
`UCharacterMovementComponent`, and `UCharacterMovementComponent::bUseRVOAvoidance` — a
different and older system, through `UAvoidanceManager` — is **off by default** and
unreachable from a `Pawn`.

**Fix:** write the movement component yourself, deriving from `UPawnMovementComponent`.
It derives from `UNavMovementComponent`, so it still implements `INavAgentInterface` and
path following and Detour Crowd work with it unchanged — and it needs no controller:

```cpp
UCLASS()
class URTSMovementComponent : public UPawnMovementComponent
{
    // accelerate towards the input, sweep the capsule, turn to face the way it goes
};
```

Two things to decide deliberately: **one controller per unit is a thousand controllers**,
and **a ground unit needs a ground**. Neither follows from the engine; both are the
design's job.

**Applies when:** a `Pawn` will not move; a movement component's `UpdatedComponent` is
set by hand; an actor logs "must update a component owned by a Character"; crowd
avoidance is expected to come from the movement component.
