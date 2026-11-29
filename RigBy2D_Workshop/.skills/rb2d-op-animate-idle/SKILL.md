---
name: rb2d-op-animate-idle
description: Use when animating a Rigby2D rig — authoring a seamless looping idle clip from a declarative motion spec (breathing on the spine, a lagging head tilt, phase-delayed secondary motion down hair and clothing chains, an arm sway and a timed eye blink), applying it atomically with batch_edit, and proving the loop closes. Captures the two channel conventions that silently produce sideways or horizontal motion when guessed, and the rule that makes a loop seamless. Skip for the rig build, the mesh pass, or non-looping one-shot animations.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# rb2d-op-animate-idle — a seamless looping idle clip

## Step

```bash
# 1. the operations
node scripts/make_idle.mjs --rigby <checkout> --project rigged.rigby \
    --spec references/example-idle-spec.json --out idle_ops.json

# 2. apply them in one atomic transaction
node <checkout>/bin/rigby.js call batch_edit --args-file idle_ops.json

# 3. prove the loop
node scripts/verify_loop.mjs --rigby <checkout> --project rigged.rigby --animation idle
```

`batch_edit` loads the project once, applies every operation, checks the
result and saves once. A hundred keys take milliseconds and either all land or
none do — a partial animation is worse than none.

## The two conventions that bite

### A bone's translate is in its PARENT's frame

Not in world space. The runtime does:

```
x = setup.x + sampledTranslateX
y = setup.y + sampledTranslateY
world = parentWorld * that
```

So a translate key of `(0, 5)` on a bone whose parent points **up** moves it
sideways, not up. A world-space offset has to be rotated into the parent's
frame:

```
local = R(-parentWorldRotation) * worldOffset
```

`make_idle.mjs` does this conversion for you. If you write keys by hand, do
the conversion too.

### A bone's scale is along its OWN axes

The x axis runs along the bone, the y axis across it. A spine bone points
up, so **its vertical scale is `scale.x`**. Scaling `scale.y` stretches the
torso horizontally.

The eye bones lie across the face with a rotation of zero, so for them the
vertical axis *is* `y` — which is why a blink scales `y` and the breathing
scales `x`. There is no universal answer; it depends on the bone's rotation.

### Check, do not assume

```bash
node bin/rigby.js pose project.rigby --animation idle --time 1.5 --json
```

The JSON reports the world transform of every bone. The field names are
`scaleX` and `scaleY`, not `scale_x` and `scale_y` — reading the wrong name
gives you a default of 1 and hides the problem.

## What makes a loop seamless

**Every curve's period must divide the clip's length.**

A sine of period `T` sampled over a clip of length `L` closes if `L` is a
whole number of periods. With `L = 3 s` and `T = 3 s` the pose at `t = 3` is
the pose at `t = 0`.

**A phase delay does not break the loop.** A delayed curve is still a curve
of the same period: `f(t + L) = f(t)` for any phase. That is what makes the
secondary motion work — each bone down a hair strand can be delayed by a
different amount and the loop still closes.

**The last key should land on the clip's end** with the same value as the
first, so the interpolation is continuous right up to the wrap.

## The motion in the example spec

| Element | What it does |
| --- | --- |
| `breath` | the chest rises 5 units and stretches 1.5% along its length, the spine 3 units and 0.75%, both peaking at the clip's midpoint |
| `head` | a ±2° tilt, a vertical bob lagging the chest by 0.15 s, and a small counter-rotation on the neck and head that offsets the chest rising |
| `chains` | hair, skirt and ribbon chains on phase-delayed sines, 0.20 s per bone down the chain, so the motion travels down the strand |
| `arms` | the shoulder and upper arm sway together, giving ±2.5° of world rotation at the hand |
| `blink` | close over 0.08 s, hold 0.04 s, open over 0.10 s |

The chain delays per bone should be **0.15–0.25 s**. Below that the motion
looks like the whole strand moving as one; above it the strand looks like it
is snapping.

## The blink

Scaling the eye bones to 4% collapses the eye white and the iris onto the
eye's centre, which reads as a closed eye. Scale the **eye white and the
iris** but not the lashes if you want the lash line to stay put — or scale
the lashes too, and they collapse with the eye, which also reads correctly
and is simpler.

## Verifying

```bash
node scripts/verify_loop.mjs --rigby <checkout> --project rigged.rigby \
    --animation idle --render --frames ./_loop_frames
```

The pose check proves the mathematics; `--render` also compares the first and
last rendered frames pixel by pixel, which is what the viewer shows. A good
result is a maximum channel difference of 1 (8-bit rounding) and **zero**
channels off by more than 2.

## Gotchas

- The key format differs per channel: `rotate` takes `value`, `translate`
  and `scale` take `x` and `y`. Sending `value` to a translate key fails
  with "A translate key needs 'x' and/or 'y'".
- The missing axis defaults to **0** for translate and **1** for scale.
- `batch_edit` refuses to save anything if one operation fails, and names
  the operation that failed.
- An IK constraint overrides the keys on the bones it drives. An arm you key
  directly will not move as keyed while an IK constraint is live.
