# Framing a matte-painting billboard: solve z-anchors from screen fraction, not from world guesswork

**Date:** 2026-11-15
**What was run:** Blender 5.3.0 GUI (DSH bridge), reference-image environment build.
Billboard = one flat emissive plane behind the scene, mapped from a cropped band of the
reference plate.

## The method that worked

1. Pick the **screen fraction** you want a landmark to sit at (e.g. "the viaduct should be
   15 % down the frame"). Do not guess a world-space size.
2. Convert to an elevation angle from the camera axis: `elev = (0.5 - frac) * vfov`,
   with `vfov = 2*atan(sensor_h/2 / lens)` and `sensor_h = 36 * res_y/res_x`.
3. Convert to world z at the billboard's distance `d`:
   `z = cam_z + d * tan(elev + axis_tilt)` where `axis_tilt` is the camera's own pitch.
4. Anchor the image's UV v=0 and v=1 to two such z values. Aspect then *determines* the
   plane's width: `width = height * image_aspect`. Do not choose width independently —
   that is what silently stretches the matte.
5. Make the geometry extend *past* both image edges (v < 0 and v > 1) and let
   `Texture extension = EXTEND` smear, with a haze ramp over the v<0 region. That hides
   the hard bottom edge inside atmospheric haze and guarantees the frame top is covered.
6. Verify by rendering, not by arithmetic: the whole loop above still needed 4 camera/matte
   retunes before the plate's proportions matched.

## The mistake that cost the most iterations

Crop-and-scale was done first, then the plane was sized to "look right", and the matte was
magnified **4x** — it read as pixel blocks. Magnification is fixed by the source:

    magnification = res_x / (visible_fraction * source_px_width)

At a 28 mm lens / 65° hfov, a 1024 px plate filling the frame is magnified ~1.9x **at best**.
Anything beyond that must come from upsampling. A Lanczos-3 4x upsample (separable
resampling matrices in numpy) removes the block artefacts and reads as intentional painterly
softness once haze is applied.

## Also worth keeping

- A **rotated tile grid with a square-on camera** gives the reference's diagonal plaza seams
  without yawing the camera — and keeps the backdrop symmetric so a narrower matte still
  covers the frame. Rotate the grid coordinates and pass the same z-rotation to every tile;
  rotating each tile about its own centre instead makes the corners overlap.
- A heightfield cliff wanting **stacked rock shelves** needs a **constant** quantisation
  step. A noise-modulated step destroys the parallel shelves. Then shade by slope
  (`tanh(|∇h|)`) so ledges read light and risers read dark — that single trick turns a smooth
  grey hill into layered rock.
- **Reuse when:** any scene needs a painted background to sit behind real geometry with the
  horizon aligned, or a reference plate's proportions must be reproduced from a fixed camera.

## Failure that is not obvious

`blender_rt_do` **silently degrades to a headless worker session** when the GUI call fails,
and returns that session's result. A runner script that reads `sys.argv` for stage filters
then finds Blender's own args and skips every stage — so the receipt reads
`BUILD_ALL_DONE objects: 3` (a factory scene) while the real GUI file was left half-built.
Pinned fix: only accept argv tokens that are known stage names, and drive GUI work through
`blender_rt_cmd(execute_code)` when the result must land in the user's open file.
