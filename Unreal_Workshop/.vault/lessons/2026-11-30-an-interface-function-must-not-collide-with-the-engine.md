# An interface function's name must not collide with the engine's, and it must be called through Execute_

**Status:** active

**Date:** 2026-11-30

**Symptom:** A framework interface declared `bool IsSelectable() const;` as a
`BlueprintNativeEvent`. The class implementing it also inherits from `AActor`, and
every call to `Unit->IsSelectable()` failed to compile:

```
error C2385: ambiguous access of 'IsSelectable'
```

**Cause:** **`AActor` already owns `IsSelectable()`** (`Engine/Classes/GameFramework/Actor.h`,
`ENGINE_API virtual bool IsSelectable() const;`). Two inherited declarations of the same
name, from unrelated bases, and any unqualified use of the name is ambiguous. The error
names neither culprit, so it reads like a mistake in the caller's code rather than in the
interface's.

The second rule is the same mistake wearing a different hat. **An interface function is
called through `Execute_`, never by name:**

```cpp
IRTSSelectable::Execute_CanBeSelected(Unit);   // right
Unit->CanBeSelected();                          // reaches the interface's own declaration
```

The interface's declaration is not a forwarding stub. `PURE_VIRTUAL` expands to `= 0` when
`CHECK_PUREVIRTUALS` is on, and otherwise to a body that calls
`LowLevelFatalError(TEXT("Pure virtual not implemented (%s)"))` — so calling it by name
is a crash waiting for a shipping build, and in a Development build it is the fatal
error itself.

**Fix, and the rule that came out of it:**

- **Check the engine before naming an interface function.** `grep` the engine header for
  the name you want. `AActor` already owns `IsSelectable`, `GetActorLocation`,
  `GetActorBounds`, `GetActorRotation`, `SetActorLocation` and more.
- **Call it through `Execute_`** — but see the next lesson before you rely on it.
  `Execute_` is the engine's dispatch for a *Blueprint* event, and it does not
  necessarily deliver a **native** implementation:
  [`2026-12-01-an-interface-event-does-not-reach-a-native-implementation.md`](2026-12-01-an-interface-event-does-not-reach-a-native-implementation.md).
  A rule that has to be right asks for the C++ implementation.
- **An implementing class does not re-declare the function.** It overrides
  `CanBeSelected_Implementation()` and reads its own state directly — never by calling
  the interface function it is implementing, which would recurse.

**A fourth rule, from the same class of mistake:** a `UFUNCTION` parameter cannot shadow
a member of the base class, and Unreal Build Tool treats the shadowing warning as an
error. `void SetSelected_Implementation(bool bSelected)` inside a class that has a
`bSelected` member fails with `error C4458: declaration of 'bSelected' hides class
member`. Rename the member (`bIsSelected`) rather than the parameter, because the
parameter's name is fixed by the interface's declaration.
