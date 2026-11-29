# Rigby2D install and control surface

**Status:** active
**Recorded:** 2026-11-17

## The install

| | |
|---|---|
| Where | `V:\06_App\Rigby2D` — **not** inside any project |
| Source | `https://github.com/jaisurya-dev-art/rigby2d.git`, branch `develop`, HEAD `db59320` |
| Desktop editor | `Rigby2D_0.5.1_x64_portable.exe` (30 MB, self-contained) |
| Node deps | `node_modules/` present — required, the PSD and PNG paths need it |

The checkout is clean apart from `package-lock.json` (npm install churn), so it is
reproducible with a clone plus `npm install`.

## How to talk to it — two surfaces, same code

1. **The stdio MCP server** — `src/mcp/server.js`. It declares **45 tools**, and they
   are the editor's own implementations, not a wrapper: `inspect_project`,
   `describe_rig`, `sample_pose`, `validate_project`, `batch_edit`, `autorig`,
   `convert_project`, `export_sprite_sheet`, `export_defold_model`, `run_script`,
   and the rest.
2. **The `rigby` CLI** — `bin/rigby.js`. It runs the *identical* tool
   implementations, so `node bin/rigby.js call <tool> --args-file …` is the
   scriptable and atomic path. `batch_edit` applied 667 operations in one
   transaction this way.

The CLI is the one to reach for in a pipeline: same behaviour, no MCP handshake,
runs from any directory.

## Registering the MCP server

The client definition lives in the **project's** `.mcp.json`, not in this tree:

```json
"rigby2d": {
  "type": "stdio",
  "command": "node",
  "args": ["V:/06_App/Rigby2D/src/mcp/server.js", "--root", "<the project's workspace>"],
  "env": { "RIGBY2D_HOME": "V:/06_App/Rigby2D", "SEE_THROUGH_HOME": "V:/06_App/See-Through" }
}
```

`--root` is what lets the tools reach the `.rigby` work files under the project. It
is the **project's** directory, not the install's — point it at the folder holding
the rig, and leave it alone when the install moves.

## Where output goes

A `.rigby` work file is a ZIP holding `project.json` plus `images/*.png`. The
project owns it. The install owns nothing.

## Resolving the version

**Never hardcode it.** Resolve `RIGBY2D_HOME` (or an explicit `--rigby`), then read
`package.json` for the version. The checkout is a moving target: the branch is
`develop`, and `db59320` was current on 2026-11-17.
