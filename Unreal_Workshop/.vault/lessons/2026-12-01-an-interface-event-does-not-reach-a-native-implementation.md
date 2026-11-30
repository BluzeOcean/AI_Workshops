# An interface's `Execute_` does not reach a native implementation

**Status:** active

**Date:** 2026-12-01

**Symptom:** A framework declared its contracts as a `UInterface` with `BlueprintNativeEvent`
functions, and called them through Unreal's generated `Execute_`:

```cpp
if (!IRTSSelectable::Execute_CanBeSelected(Unit)) { return; }
```

The class implementing the interface overrode the `_Implementation` correctly, and the
implementation returned the right answer when called directly. But `Execute_` returned the
**interface's own default** — `false` — every time. A unit that was alive was reported
dead; a unit that could be picked was reported unpickable.

The same happened on an object with no world and on one standing in a world, so it was not
an artefact of the test fixture.

**Cause:** `Execute_` is the engine's dispatch for a **Blueprint** event. Unreal generates:

```cpp
bool IRTSEntity::Execute_IsAlive(const UObject* O)
{
    RTSEntity_eventIsAlive_Parms Parms;
    UFunction* const Func = O->FindFunction(NAME_URTSEntity_IsAlive);
    if (Func)
    {
        const_cast<UObject*>(O)->ProcessEvent(Func, &Parms);
    }
    else if (auto I = (const IRTSEntity*)(O->GetNativeInterfaceAddress(URTSEntity::StaticClass())))
    {
        Parms.ReturnValue = I->IsAlive_Implementation();
    }
    return Parms.ReturnValue;
}
```

The `ProcessEvent` branch is taken, and in this shape it does not deliver the native
implementation.

Everything that could be blamed was checked and ruled out:

| Checked | Result |
| --- | --- |
| The implementation itself | Right answer |
| The interface pointer | The object's own interface sub-object |
| The native interface address | Present, same place |
| The event's owner class | The interface, as it should be |
| The callspace | `Local` — `ProcessEvent` does not bail out there |

What is left is inside the engine's script dispatch. **Do not assume the engine's
generated `Execute_` reaches your C++.**

**Fix:** a rule that has to be right asks for the **C++ implementation**, through the
interface's own pointer:

```cpp
const IRTSEntity* Entity = static_cast<const IRTSEntity*>(Object);
Entity->IsAlive_Implementation();
```

or, where the concrete class is known, asks the class's plain method. Keep the
`BlueprintNativeEvent` for the Blueprint-facing surface — a Blueprint can still call the
contract and still override it — but do not make a framework rule depend on the dispatch.

There is a second reason to prefer the C++ path, and it is the practical one: `Execute_`
copies the parameters onto a stack frame **for every call**. A marquee over five hundred
units would pay that five hundred times.

**A test that records the engine's behaviour is worth writing.** Assert that the C++ path
works, and assert the engine's behaviour too — then a future engine that fixes this makes
the suite go red and says so.

**Applies when:** an interface's `Execute_` disagrees with the `_Implementation` you can
call directly; a rule that reads a contract's value returns the interface's default; a
hot path over many objects calls `Execute_` in a loop.
