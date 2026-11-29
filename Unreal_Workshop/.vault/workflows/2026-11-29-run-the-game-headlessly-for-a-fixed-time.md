# Run the game headlessly for a fixed number of game seconds

**Status:** active

**Date:** 2026-11-29

The known-good command sequence for proving a game **runs** — no editor GUI, no
MCP, no focus stolen, and a bounded wall-clock time.

```powershell
& "<engine>\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" `
  "<project>\<Project>.uproject" `
  "/Game/<Folder>/<Map>" `
  -game -RenderOffscreen -nullrhi -unattended -nosplash `
  -benchmark "-seconds=15"
```

| Flag | What it does |
|---|---|
| `/Game/...` | the map to open. **From Git Bash put `MSYS_NO_PATHCONV=1` in front of the command** — see the lesson. |
| `-game` | run the game, not the editor |
| `-RenderOffscreen` | no window on the desktop |
| `-nullrhi` | no rendering at all. The game's logic runs either way, and this keeps the run independent of the machine's GPU |
| `-unattended` | no prompts — a prompt in unattended mode is a hang |
| `-benchmark -seconds=N` | run **N seconds of game time** and quit. `-benchmark` runs as fast as the CPU allows, so 15 seconds of game time takes about 7 seconds of wall clock |

The process exits with code 0, and the log says what happened:

```
LogLoad: Game class is 'BP_Irn_GameMode_C'
LogWorld: Bringing World /Game/.../MyMap up for play (max tick rate 0)
[2026.11.28-16.57.50:730][451]LogCore: Engine exit requested (reason: Win RequestExit)
```

The number in the second bracket is the **frame counter** — it is the measure
of how much of the game actually ran, and it is the most useful number in the
log.

**The log's noise, so it is not mistaken for a failure.** Every 5.9 startup
writes these three lines, from the engine's own error-handling self-test:

```
LogTemp: Error test: UE::UnifiedErrorTest::Empty: [Empty error]
LogTemp: Error with param: UE::UnifiedErrorTest::WithInt: [Error with int -7]
LogTemp: Error with context: UE::UnifiedErrorTest::Empty: [Empty error]
```

They are **not** the project's errors. Count the project's own lines — the
`Log<Project>: Error` ones — and not every `: Error` in the file. The startup
also writes `LogWindows: Failed to load 'aqProf.dll'`, `VtuneApi.dll` and
friends: those are profiler DLLs that are not installed, and they are harmless.

**Applies when:** a change has to be *executed* to count as verified, and the
machine's editor is busy or the user is working. This is the fourth of the
project's four checks, and the one that catches what a build cannot: a missing
root component, a broken component hierarchy, a game mode that is not the
project's.

**Related:**
[`ue-op-run-headless`](../../.skills/ue-op-run-headless/SKILL.md) covers the
commandlets and the Python runner this builds on.
