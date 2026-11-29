# A git ignore pattern can swallow a folder you own

**Status:** active

**Date:** 2026-11-29
**Symptom:** `git add` refuses a file that the project owns:

```
$ git add Tools/build/build_arena.py
The following paths are ignored by one of your .gitignore files:
Tools/build
hint: Use -f if you really want to add them.
hint: Disable this message with `git config set advice.addIgnoredFile false`
```

The file is new, the folder is the project's own, and nothing about it is
generated.

**Cause:** The Unreal `.gitignore` ignores the engine's `Build/` folder. Git
matches ignore patterns **case-insensitively** on Windows (`core.ignorecase`),
so `Build/` also matches `Tools/build/` — a folder the project created for its
own scripts. A pattern with no slash matches at any depth, so the engine's
root-level folder and the project's own nested folder are the same pattern.

This one hides. `git add` refuses the file, and the refusal reads like a
mistake in the path rather than a rule in `.gitignore`. Worse, a file that was
already tracked is unaffected — so the folder can sit half-tracked, and the
next new script in it is silently absent from the repository.

**Fix:** Anchor the engine-generated folders to the project root, so they mean
what they were meant to mean:

```gitignore
/Binaries/
/Intermediate/
/Saved/
/DerivedDataCache/
/Build/
```

The leading slash says "the root of this repository". UE only ever puts those
folders at the root, so anchoring them changes nothing about them — and stops
them reaching anything else.

**Applies when:** a project has a folder whose name collides with something
the `.gitignore` already ignores, and the new name differs only in case or in
nesting. Check with `git check-ignore -v <path>` — it names the rule and the
line that matched.

**Related:** the same collision hid a folder in the IronPath repository while
the scripts inside it were being written, and the scripts' own `README.md`
documented a path the repository would not track.
