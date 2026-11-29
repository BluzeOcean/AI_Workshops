---
name: rb2d-op-export-runtime
description: Use when publishing a rigged Rigby2D project — exporting the Spine-compatible skeleton JSON with a packed texture atlas and page image, the binary .skel, a sprite sheet of an animation, and a rendered MP4 preview. Covers the two render engines and which one works without the desktop app, the atlas format the runtime reads, and the checks to run on the exported files. Skip for the rigging or animation stages, or for exporting to a Defold-specific model.
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# rb2d-op-export-runtime — publish a rigged project

## Step

```bash
node scripts/export_all.mjs --rigby <checkout> --project rigged.rigby \
    --out exports --name anime_girl --animation idle \
    --fps 30 --width 640 --height 1120 --background "#eef0f4"
```

Produces:

| File | What it is |
| --- | --- |
| `anime_girl.json` | skeleton JSON, format 4.3 |
| `anime_girl.atlas` | the packed texture atlas |
| `anime_girl.png` | the texture page |
| `anime_girl.skel` | the binary skeleton, format 4.3 |
| `sprite_sheet/` | the animation as frames plus a hash JSON |
| `idle_preview.mp4` | the rendered preview |

## The two export commands are different tools

- `rigby export <project> --out <file.json>` writes the skeleton JSON **and**
  packs the atlas and the page next to it. The output extension picks the
  format: `.json` for the skeleton, `.skel` for the binary.
- `rigby convert <project> <out.skel>` writes the skeleton data only — it
  does not repack the atlas. That is what you want when you already have an
  atlas you do not want to repack.

## The atlas format

Rigby2D writes its own atlas layout:

```
anime_girl.png
size: 1024, 1024
filter: Linear, Linear
back_hair
bounds: 184, 2, 234, 454
```

A region name is a line of its own, followed by a `bounds:` line. Region
names may contain spaces in this format, but third-party Spine runtimes
often split a region line on whitespace — **rename the layers before
exporting** (see the `rb2d-op-build-rig` skill).

## Rendering

Two engines:

| Engine | What it uses | When |
| --- | --- | --- |
| `app` | the installed Rigby2D desktop app | the app is 0.6 or newer |
| `chromium` | headless Chromium via Playwright, MP4 by ffmpeg with NVIDIA NVENC | always available |

**The app's render mode needs version 0.6 or newer.** If the latest release is
older, the app engine is skipped and the chromium engine is used instead —
which is the default when no app is found. Pass `--engine chromium` to force
it.

The chromium engine needs:

- Playwright's Chromium installed (`npx playwright install chromium`),
- ffmpeg on the PATH with an H.264 encoder for MP4. On an NVIDIA card,
  `h264_nvenc` encodes on the GPU; point at it with `--ffmpeg <path>` or
  `RIGBY_FFMPEG` if it is somewhere unusual.

WebM, PNG sequences and GIF are encoded by the editor itself and need no
ffmpeg.

### MP4 has no alpha

Give the render a background colour. The project's own output settings
(`set_output`) hold the default; `--background` overrides it for one render.
Use `--background none` only for a format that keeps alpha.

## Checks on the exported files

```bash
# the skeleton is valid and round-trips
node bin/rigby.js validate exports/anime_girl.json

# the animation survived the export
node bin/rigby.js animation exports/anime_girl.json idle --json
```

`validate` reports `structure`, `images`, `jsonRoundTrip` and `binaryExport`
separately. **`jsonRoundTrip: changed` means the export lost something** —
a weighted mesh that lost its weights, or an attachment key that did not
survive. A project with weighted meshes should report `jsonRoundTrip: ok`.

`binaryExport` can fail on its own: a mesh with an inner contour (a hole) has
a triangle count that is not `2 x vertices - hull - 2`, which the binary format
cannot express. JSON export is unaffected.

## Sprite sheets

```bash
node bin/rigby.js export project.rigby --format spritesheet --out sheets \
    --animation idle --fps 30 --scale 0.5
```

Options: `--sheet json|defold|frames`, `--layout packed|grid`, `--padding`,
`--max-width`, `--pot`, `--no-trim`, `--no-dedupe`, `--no-loop`.
