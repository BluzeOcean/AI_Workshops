# A fortress is not a mech — the studio backdrop does not apply to it

**Date:** 2026-12-03
**Symptom:** The house style in `AGENTS.md` §5 is a **character** concept sheet: a seamless
silver-grey studio backdrop, a floor lit evenly, a relaxed upright pose, the machine alone in
the frame. Applied to a **colossal moving fortress**, that recipe is wrong in three ways: a
fortress is a low horizontal mass, not a standing figure; it is a building-scale machine that
belongs to a world, not an object on a turntable; and its whole silhouette — tracks, towers,
stacks, smoke — is read against the ground it stands on.
**Cause:** The house rules were written for humanoid mech sheets on a studio backdrop. They
are not a general style guide, and the warning already in `AGENTS.md` §5 ("a hangar or a
ruined street gives the model permission to build a machine that belongs to that place")
is aimed at the *character* case, where the studio backdrop is what protects the category.
**Fix:** For a fortress, or any building-scale machine: keep the **style lock** (one shared
`styleSuffix` — palette, lighting, camera, finish — and no colour, material or finish word in
any concept sentence), keep the **archetype rule** (five different archetypes in a set, never
one twice), keep the **parts-not-labels** rule, and keep the **negative prompt**. Replace the
studio backdrop with a **world backdrop**: a `backdropDesc` describing the landscape, a
**second layout box for the ground strip** (so the terrain gets its own instruction and does
not inherit a pool of light), and a **WIDE subject box** — a fortress is wider than it is
tall, and the box shape sets the subject's build. No pose language: a fortress is never
"relaxed" or "upright", it is *standing* or *moving*. Weapons are only ever **hard-mounted**
(the house ban is on hand-held weapons; a fortress's turrets and furnace mouths are part of
its silhouette, exactly as the `r04_02` spine barrel cluster was).
**Applies when:** the subject is a vehicle, a building, a fortress, or anything whose
silhouette is read against the ground — i.e. anything that is not a standing character.
