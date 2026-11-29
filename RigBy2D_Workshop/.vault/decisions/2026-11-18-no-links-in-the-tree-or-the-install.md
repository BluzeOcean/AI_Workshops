# No links: everything is a real file at a real path

**Date:** 2026-11-18
**Status:** active
**Decision:** nothing in this workshop, in the projects it serves, or in the tool
installs it drives may be reached through a symlink or a junction. Every skill is a
real directory at `.skills/<app>-op-<verb-noun>/` and is opened **by path**. Where a
tool needs the same content in two places, the content is copied and the copy is kept
in sync by the tool's own setup script.
**Reason:** a link is a promise about a path that only holds on one machine. The
whole point of the restructure is that this setup can be cloned onto another
computer — and a link either breaks there or drags a machine-specific path along with
it. The cost of no links is a little duplication (See-Through's `assets/` is a copy of
`common/assets/`, ~104 small files) and skills being opened by path instead of
auto-discovered. Both are cheaper than a setup that only works where it was built.

**What this replaced, on 2026-11-17:**

- `RigBy2D_Workshop\.claude\skills\<9 junctions>` — one per skill, so Claude Code
  would auto-discover them. Replaced by opening the skill by path.
- `RigBy2D_Workshop\.claude\skills$n` — a dead link from an unexpanded shell variable.
- `2DRigging\.claude\skills\2drigging` → `workspace\.skills`. The viewer skill is
  opened by path too.
- `V:\06_App\See-Through\assets` → `common\assets` — the setup script now copies.

**Consequences:**

1. A skill is opened by its path: `node .skills/rb2d-op-build-rig/scripts/rig_build.mjs`.
   The catalog (`.skills/skill_catalog.md`) is how an agent finds the right one.
2. `setup_see_through.py` copies `common/assets` → `assets/` and refreshes any file
   that is missing or older than its source, so a `git pull` cannot leave a stale copy.
3. Upstream gitignores `/assets`, so the copy never appears in `git status`.

**Supersedes:** nothing.
**Superseded by:** —
