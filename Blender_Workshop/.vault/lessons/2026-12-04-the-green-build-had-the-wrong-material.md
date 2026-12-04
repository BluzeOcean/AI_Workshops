# A checker that only tests membership will pass a part with the wrong material

**Date:** 2026-12-04
**Symptom:** the tower's brazier flame rendered dull brown instead of glowing. The cause was
not the shader: the `glow` part of five models (town hall, barracks, farm, tower, gold mine)
had been created without `glow=True`, so the kit gave it `mat_painted` — an unlit-looking
painted material. The whole pipeline was **green**: the validator printed
`{ "models": 14, "mask_path": "alpha", "problems": [] }`, the build report was complete, and
every test passed. Nothing but a render showed the problem.

**Cause:** the validator's material check was a membership test over an allowed set:

```js
const MATERIALS = ['mat_painted', 'mat_glow', 'mat_team'];
if (!MATERIALS.includes(mat)) fail(`${name}.${partName}: unexpected material "${mat}"`);
```

That proves the material is *one of the permitted ones*. It says nothing about which material
the part's role requires — a `glow` part and a `body` part are checked by the same rule, so
swapping them is invisible. The mistake was a single missing keyword at the call site
(`model.part('glow')` instead of `model.part('glow', glow=True)`), and the pipeline had no way
to notice.

**Fix:** check the **mapping**, not the set — assert which material a given role must carry, and
that no other role may carry it:

```js
if (partName === 'glow' && mat !== 'mat_glow') fail(`${name}.${partName}: the glow part must use mat_glow, got "${mat}"`);
if (partName !== 'glow' && mat === 'mat_glow') fail(`${name}.${partName}: only the glow part may use mat_glow`);
```

Two more rules that came with it:

- **Render once before calling the model done.** A green pipeline is a statement about the
  checks you wrote, not about the art. Every rule the checker does not encode is a rule that
  only your eyes enforce.
- **When a check misses a real fault, add the check to the pipeline, not to the reviewer's
  notes.** The finding was closed by editing the checker, so every later model is covered
  automatically.

**Applies when:** a build validates "the value is one of the allowed ones" while the value's
correctness depends on **the role it plays** — a part, a slot, a layer, a channel, a file in a
set, a name in a namespace. Membership is not meaning.

**Related:** the pipeline this came from is recorded in
`../recipes/2026-12-04-ember-vale-model-pipeline.md`; its caveat list names the same gap as
"a green pipeline is not a correct model".
