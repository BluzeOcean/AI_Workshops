# `tools/` — the tool layer

The scripts that drive Rigby2D. Each one is a repeatable mechanical action that a skill
can call: start something, stop something, run a command, read a state.

## What belongs here

A tool is something that can be **run**, not read. If the answer to "how do I do it?" is a
paragraph, it is a skill. If it is a script with arguments, it is a tool.

| Tool | Purpose |
|---|---|
| _(none yet)_ | |

Nothing has needed a tool of its own yet, and that is not an oversight. The control surface
turned out to be wide enough that the skills call it directly: the `rigby` CLI
(`node <install>/bin/rigby.js call <tool> --args-file ...`) runs the same implementations
the MCP server exposes, so a script that needs an editor operation needs no wrapper. If a
procedure starts needing four or five decisions of its own, it becomes a tool.

## What Rigby2D specifically needs

**Probed on 2026-11-17.** Rigby2D exposes two surfaces, and they are the same code:

1. **The MCP server** — `src/mcp/server.js` in the install, stdio JSON-RPC, **45 tools**.
   These are the editor's own implementations, not a wrapper.
2. **The `rigby` CLI** — `bin/rigby.js`, which runs the identical implementations. It is
   the scriptable path: no handshake, works from any directory, and `call batch_edit`
   applies a whole operation list in one transaction.

Both are reached through the install at `V:\06_App\Rigby2D`, resolved at run
time from `RIGBY2D_HOME` or an explicit `--rigby` — never a hardcoded path. The client
definition for the MCP server belongs to the **project** that uses the app, because
`--root` has to point at that project's workspace.

See `.vault/model-notes/2026-11-17-rigby2d-install-and-control-surface.md` for the detail.

The generic rules below are inherited from the house shape. They hold whatever the answers
turn out to be.

## Rules every tool obeys

1. **Never kill something the user started.** If a tool starts Rigby2D, it records the
   PID and only ever stops *that* PID. An instance the user launched themselves is never
   touched. Restarting the app is the user's call.
2. **Never write into a live scene or session by accident.** A running instance may hold
   the user's real work. No tool resets it, clears it, or saves over it.
3. **The destination is required, not defaulted.** A tool that writes output takes the
   destination as an argument and refuses to guess one.
4. **Resolve the version, never pin it.** Find the newest install and use it; do not
   hardcode a version or a path that a later update invalidates.
5. **No media in the workspace.** Tools write into the destination. Scratch goes outside
   this tree. Nothing binary lands here.
6. **Fail loudly.** A tool that cannot reach Rigby2D says so and says what it tried. A
   tool that half-succeeded is worse than one that failed.

## Writing one

Keep it small and honest. A tool that wraps one command is fine; a tool that wraps forty
decisions is a skill in disguise.
