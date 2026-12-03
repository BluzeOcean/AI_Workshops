# Round 01 — five moving fortresses, one locked art style

**Date:** 2026-12-03
**What was run:** `node tools/build-moss-set.mjs --recipe .vault/recipes/moss-fortress-r01-set.json --out work/fortress-r01-set.json`,
then `node D:\ComfyUI\harness\comfyctl.mjs submit work/fortress-r01-set.json`.

- **Model:** MOSS-Image (`moss_image_sft_bf16.safetensors`) + the 8-step LoRA
  (`MOSS-Image-8-step\lora.safetensors`), `SkipLayerGuidanceDiTSimple` layer 22, `0 → 0.5`.
- **Settings:** 8 steps, cfg 2.5, `er_sde` / `simple`, 1344×768 (16:9).
- **Layout:** three boxes per concept — full-frame `BACKDROP`, a ground strip
  (`y 0.72, h 0.28`), and a **wide** `SUBJECT` box, `characterBoxes: ["3"]`.
- **Destination:** `V:\03_Vault\PKO\2026-11-26_ironpath\concept-art-raw`.

**Result:** five fortresses in one consistent painterly grimdark style — a tracked gothic
citadel, a living carapace on crab legs, a spider walker, a hovering slab hulk and a rolling
foundry — each on its own seed, each reading as the same manufacturer. The art direction was
taken from the owner's own mock concepts (`V:\04_Projects\WFC_Mock\assets\mock_concept art`),
so the shared `styleSuffix` describes that look: painterly late-1990s strategy-game
illustration, olive-grey and rust palette, one amber accent, cold overcast sky, rusted rail
lines under the machine, tiny infantry figures for scale.

**What made it work:** the **style lock** — every concept sentence describes archetype,
construction and pose only, and the palette, finish, camera, lighting and backdrop live
solely in the shared `styleSuffix`. Nothing in the five prompts mentions a colour, a material
or a finish. The **wide subject box** gave every fortress a low horizontal mass; a tall box
would have produced a standing tower. The **ground box** gave the terrain its own
instruction, and no render shows a pool of light on it.

**Reuse when:** the subject is a colossal machine that stands on the ground rather than a
character on a backdrop. See `lessons/2026-12-03-a-fortress-is-not-a-mech.md` for the rule
this round proved.
