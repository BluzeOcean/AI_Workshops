# Vault index — every entry, one row

**The map of `.vault/`.** An agent that wants to fetch wisdom reads **this file**, picks the
row, and opens only that entry. **Never read the vault end to end** — grep it (see
`../AGENTS.md` §5) or read this index.

**`Status` is the first column to read.** Only `active` rows are worth opening. A
`superseded` row names its replacement. A `stale` row was once true and no longer is.

| Status | Entry | What it saves you |
|---|---|---|
| active | `model-notes/2026-11-17-rigby2d-install-and-control-surface.md` | where Rigby2D is installed, its 45-tool MCP surface, the `rigby` CLI as the scriptable path, and how the MCP server is registered |
| active | `model-notes/2026-11-17-see-through-install-and-control-surface.md` | where See-Through lives, why the system Python is the wrong one, and that its weights are repo-relative |
| active | `lessons/2026-11-17-bone-channel-conventions.md` | translate is in the parent's frame, scale is along the bone's own axes — guessing them moves the artwork sideways |
| active | `lessons/2026-11-17-slot-names-with-spaces-break-spine-runtimes.md` | a space in an atlas region name breaks third-party Spine runtimes, with no error from Rigby2D |
| active | `lessons/2026-11-17-moving-an-install-breaks-its-internal-links.md` | a moved checkout keeps its old absolute link targets — and how to spot a broken Windows junction, which `islink()` does not see |
| active | `decisions/2026-11-17-third-party-tools-live-in-06-app.md` | why Rigby2D and See-Through live in `V:\06_App` and not inside a project, and how they are resolved instead |
| active | `decisions/2026-11-18-no-links-in-the-tree-or-the-install.md` | nothing is reached through a symlink or junction — skills are opened by path, and content that is needed twice is copied |

**Seven entries.** The vault was empty on 2026-11-17 and was filled by the first real job
run through it — one illustration in, a 67-bone rigged and animated character out.

The research contract in `../AGENTS.md` §4 is what fills this table: find the install, find
the control surface, probe the API, find where output goes, verify one real trap. Each
answer goes in a file under the matching folder, and each file gets a row here **in the
same commit**.

The `skills` have their own index: `.skills/skill_catalog.md`. The two indexes together are
the whole workshop: **one map of procedures, one map of memory.**

---

## Rules for this index

1. **Every entry has a row here, added in the same commit that created the file.** A vault
   file that is not in this index **does not exist** — no agent will find it, and the prune
   will delete it. If you wrote an entry and it is not in the index, the entry is unfinished.
2. **A row says enough to decide whether to open the file.** If the row is longer than the
   entry behind it, the entry is unnecessary — fold the row's content back and shorten it.
3. **The status changes when the fact changes.** Revoking a decision is a four-step
   write-back — `../AGENTS.md` §5, *Revoking a decision*.
4. **The index is pruned with the vault, never after it.** A prune pass that ends with an
   index that still lists a deleted file is a failed prune.
