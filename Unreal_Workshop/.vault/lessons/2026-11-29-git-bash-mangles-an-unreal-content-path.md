# Git Bash rewrites a `/Game/...` argument into a Windows path

**Status:** active

**Date:** 2026-11-29
**Symptom:** The editor cannot find the map it was told to open, and the path it
reports is nonsense:

```
LogGlobalStatus: UEngine::Browse Started Browse: "C:/Program Files/Git/Game/IronPath/Maps/LVL_IronPathArena?Name=Player"
LogUObjectGlobals: Warning: LoadPackage can't find package C:/Program Files/Git/Game/IronPath/Maps/LVL_IronPathArena.
LogLoad: Error: Failed to enter C:/Program Files/Git/Game/IronPath/Maps/LVL_IronPathArena:
Failed to load package '...'.
Message dialog closed, result: Cancel, title: Message, text: The map specified on the
commandline 'C:/Program Files/Git/Game/IronPath/Maps/LVL_IronPathArena' could not be found.
```

The map is not missing. The **shell** rewrote the argument before the editor
ever saw it.

**Cause:** MSYS2 — which Git Bash is built on — converts any argument that looks
like a POSIX absolute path into a Windows path, so `/Game/...` becomes
`<git-bash-install-dir>/Game/...`. It does this because a leading `/` is a
mount point in MSYS's world. The editor is given `C:/Program Files/Git/Game/...`
and quite correctly reports that it does not exist.

**Fix:** Turn the conversion off for the command:

```bash
MSYS_NO_PATHCONV=1 UnrealEditor-Cmd.exe <project> /Game/Map/MyMap -game
```

or run the command from **PowerShell**, which does not do this. PowerShell is
also what the workshop's own recipes use, and it is the safer default for
anything with a `/Game/...` argument.

The failure is silent in the worst way: the process still exits with code 0,
because the engine opened the default map instead and then quit normally.

**Applies when:** a `/Game/...` path is passed on the command line from Git
Bash — a headless run, a commandlet, a map argument. Also any other
MSYS-style path that begins with `/` and is not meant to be a Windows path.

**Related:** the same shell rewrites `-D3D12TargetedShaderFormats=...`-style
arguments in some setups; when a flag comes out mangled, suspect the shell
before the engine.
