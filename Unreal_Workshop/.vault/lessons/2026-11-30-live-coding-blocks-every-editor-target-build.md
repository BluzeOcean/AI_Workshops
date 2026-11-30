# Live Coding blocks every editor-target build, not just the one it was started for

**Status:** active

**Date:** 2026-11-30

**Symptom:** A build of an editor target fails before compiling anything, with:

```
Unable to build while Live Coding is active. Exit the editor and game, or press Ctrl+Alt+F11 if iterating on code in the editor or game

Result: Failed (OtherCompilationError)
```

The surprising part is **which** builds it blocks. The check is not about the project
being built: it looks up a mutex named after the *editor executable's full path*, and
the editor executable is the engine's `UnrealEditor.exe` for **every** project. So a
build of a throwaway scratch copy of a project, in a different folder, for a different
project name, is blocked by a Live Coding session running against a third project.

The guard is in `UnrealBuildTool/System/HotReload.cs`, `CheckForLiveCodingSessionActive`,
and it fires when `BuildConfiguration.bAllowHotReloadFromIDE` is true (the default) and
the target is not a foreign plugin.

**Cause:** the guard exists so that UBT cannot overwrite object files and module DLLs
that a running Live Coding session has already loaded. It is a blunt instrument: it
keys off a process-wide mutex rather than off the files that are actually locked.

**Fix:** UBT has a command-line switch for exactly this — `-NoHotReloadFromIDE` — which
sets `bAllowHotReloadFromIDE` to false and skips the guard:

```
Build.bat <Target> Win64 Development -Project="<project>.uproject" -NoHotReloadFromIDE
```

**Use it with the scratch-copy pattern, never against a project whose editor is
running.** The guard is usually right: the editor has the module DLLs open and the
linker cannot overwrite them. The combination that works without touching the user's
editor:

1. Copy the project's `.uproject`, `Config/` and `Source/` to a scratch folder
   (`Saved/LinkCheck/` is the established name for this).
2. Point the scratch `.uproject`'s `AdditionalPluginDirectories` at **absolute** paths,
   because the relative paths that work in the real project resolve elsewhere.
3. Build the editor target there with `-NoHotReloadFromIDE`. The outputs land in the
   scratch project's `Binaries/`, and the plugin modules land in the plugin's own
   `Binaries/` — neither of which the running editor has open, because the running
   editor never loaded them.
4. Run the commandlet against the **scratch** project:

   ```
   UnrealEditor-Cmd.exe "<scratch>/<project>.uproject" -ExecCmds="Automation RunTests <Filter>;Quit" -unattended -nosplash -nullrhi
   ```

**Two traps in the scratch copy.** The scratch project has no `Content/`, so anything
that needs a map will fail - pure-logic automation tests do not care. And
`[BuildConfiguration] bAllowHotReloadFromIDE=false` in an ini does **not** reach this
guard: the ini is read by `ShouldDoHotReloadFromIDE`, a different function, while the
guard reads the C# `BuildConfiguration` property, which only the command-line switch
and `BuildConfiguration.xml` set.

**A game target is not a substitute.** Building the game target is not blocked by the
guard - it links into the executable rather than into a module DLL - but the game
binary cannot run uncooked: it dies with *"Failed to load premade asset registry"*
followed by an assertion in `BufferReader`. Automation tests need the editor target.
