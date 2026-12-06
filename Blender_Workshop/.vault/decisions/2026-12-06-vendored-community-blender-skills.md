# Vendored community Blender AI-modeling skill packs into `.skills/`

**Date:** 2026-12-06

**Decision:** `.skills/` now carries 133 community skills for AI-driven Blender modeling,
vendored verbatim (text only) from five MIT-licensed packs at the pinned commits below.
Installed on user request after a "build this model from this picture" task produced a
blocky stack-of-primitives result that missed the reference; the community packs carry the
workflows that close that gap (reference matching with screenshot-compare loops, numeric
dimension/silhouette gates, visual gating against a concept target, robust bpy scripting).

**Provenance (repo @ commit, license MIT):**

| Pack | Commit | Skills | Installed as |
|---|---|---|---|
| github.com/arjun988/blender-skills | 904f095 | 94 (`.claude/skills/`) | folder per skill name |
| github.com/EL4CTEO/blender-skills | 9e2c3aa | 28 (`skills/`) | folder per skill name |
| github.com/colinurbs/claude-modeling-skills | cbdac4f | 5 (`skills/`) | folder per skill name |
| github.com/oh-ashen-one/blender-agent-skills | e45ebb2 | 5 (top-level dirs) | folder per skill name |
| github.com/MartinRapcan/blender-claude-skill | ae55304 | 1 (`blender/`) | `.skills/blender/` |

**Exclusions applied at install:** binary media (png/jpg/gif/webp/mp4/glb/fbx/obj/blend/
zip/npz/ply/stl — none were present), `.claude/` and `.cursor/` client configs, `.mcp.json`,
repo-level docs/site/assets (pack indexes stay on GitHub). No name collisions occurred.

**Entry points:** `blender-director` (router), `reference-modeling` and
`concept-target-visual-gate` (reference-image workflows), `blender-core` (EL4CTEO base),
`blender` (MartinRapcan scripting base). The `.skills/README.md` table indexes them.

**Updating:** re-clone a pack at a newer commit, diff against the vendored folders, replace
the changed skill folders, and bump the pinned commit in this file and the README table.
Never edit vendored folders in place — the tree is a rendering of the upstream pack, so an
in-place fix is lost on the next update.

**Consumption model (decided 2026-12-06):** vendored skills are **not pinned** into the
Hermes profile. The user feeds `.skills/README.md` (or points the agent at it) at the start
of a Blender task; the agent reads that index, then opens only the chosen `SKILL.md` and its
`references/`. Rationale: 133 description lines in every session is idle cost; near-duplicate
auto-discovery triggers mis-route; and pinning creates a second copy that drifts from this
tree. Revisit only if per-task feeding becomes a bottleneck — then pin 2-3 entry points
(`blender-director`, `reference-modeling`, `concept-target-visual-gate`), never the full set.

**Applies when:** adding, updating, or pruning vendored skills; when an agent picks a
modeling workflow for a reference-image task; when auditing `.skills/` provenance.