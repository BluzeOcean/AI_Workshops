---
name: rb2d-op-install-editor
description: Use when installing, re-installing or repairing the open-source Rigby2D 2D skeletal animation editor and its MCP server — clones jaisurya-dev-art/rigby2d, runs npm install for the PSD and Python-script support, fetches the Windows release binary, registers the stdio MCP server in a .mcp.json so its 45 tools are available, and proves the server with a real initialize + tools/list handshake. Also covers the `rigby` CLI, which runs the identical tool implementations and is the scriptable path. Skip for Rigby2D projects that are already installed and healthy, or for other 2D rigging tools (Spine, Live2D, DragonBones).
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# rb2d-op-install-editor — install Rigby2D and bring up its MCP server

Rigby2D is the editor, the runtime and the MCP server in one codebase. Once
this skill has run, a project can be rigged, animated, exported and rendered
from the command line, and the same operations are reachable from an AI
assistant over MCP.

## What gets installed

```
V:/06_App/Rigby2D/          the repo (default branch: develop)
V:/06_App/Rigby2D/node_modules/
V:/06_App/Rigby2D/Rigby2D_<version>_x64_portable.exe   the release binary
<project>/.mcp.json                 the MCP registration
```

The tools live outside the project, in `V:\06_App`. The location comes from
`--repo`, else `$RIGBY2D_HOME`, else the `toolsRoot` var in the pipeline
recipe (`V:/06_App`), else - only for a checkout that has not been
restructured yet - the nearest ancestor directory containing `tools/rigby2d`.

## Steps

Run `scripts/setup_rigby2d.mjs`, which is idempotent:

```bash
node scripts/setup_rigby2d.mjs --workspace <workspace> --project <project-root> [--repo V:/06_App/Rigby2D]
```

It clones (or updates) the repo, runs `npm install`, downloads the Windows
release binary, writes the `.mcp.json` entry, and then calls
`scripts/mcp_handshake.mjs` to prove the server answers.

Verify by hand at any time:

```bash
node V:/06_App/Rigby2D/bin/rigby.js --help
node V:/06_App/Rigby2D/src/mcp/server.js --help
```

## The MCP server

- Entry point: `src/mcp/server.js`, speaks MCP over **stdio**.
- Register it with `claude mcp add --scope project rigby2d -- node <abs>/src/mcp/server.js --root <abs>/workspace`.
  `--root` is repeatable and bounds what the tools may touch; relative paths
  in tool arguments resolve against the first root.
- The project `.mcp.json` this skill writes is the same thing, hand-editable.
  **The session that wrote it will not see the new tools** — the user has to
  reconnect the MCP server (or restart Claude Code) before the tools appear.

### Verifying the server for real

`scripts/mcp_handshake.mjs` spawns the server, sends `initialize`, then
`notifications/initialized`, then `tools/list`, and prints the tool names. A
server that merely starts is not enough — this is the check that proves the
stdio framing and the protocol version actually work:

```bash
node scripts/mcp_handshake.mjs --workspace <workspace>
```

Expected: `initialize -> {"name":"rigby2d",...} protocol 2024-11-05` and a
`tools/list -> 45 tools` line.

## The `rigby` CLI is the same tools

`bin/rigby.js` exposes every MCP tool as a subcommand. **Prefer the CLI for
scripted work** — it is the same implementation, but takes a `--json` flag,
takes absolute paths without the `--root` sandbox, and `batch_edit` applies
hundreds of edits in one atomic transaction instead of hundreds of round
trips.

```bash
node bin/rigby.js tools                       # list the tools
node bin/rigby.js call inspect_project --path proj.rigby --json
node bin/rigby.js call batch_edit --args-file edits.json
node bin/rigby.js export proj.rigby --out build/hero.json
```

Every command takes `--json`, and exit code `1` means "failed" (or
`validate` found problems), `2` means wrong usage.

## Gotchas

- **`npm install` is not optional.** Without it the PSD import (`ag-psd`) and
  the `run_script` tool (Pyodide) are unavailable; everything else still
  works. The MCP server catches the missing package and says so.
- **The release asset name uses an underscore**: `Rigby2D_0.5.1_x64_portable.exe`,
  not `...-portable.exe`. A hyphen 404s with a 9-byte "Not Found" body.
- **The desktop app's render mode needs 0.6 or newer.** The latest release
  may be older; that only affects the `app` render engine. The `chromium`
  engine (Playwright + ffmpeg) works with any version — see
  `rb2d-op-export-runtime`.
- **Node 20 or newer** is required.
- The repo's default branch is `develop`; a shallow clone is enough.
