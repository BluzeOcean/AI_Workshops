# Moving an install breaks the links inside it

**Status:** active
**Date:** 2026-11-17
**Symptom:** after See-Through was moved from the project to `V:\06_App\See-Through`,
the repo-root `assets` entry was still a link to the **old** absolute path
(`V:\04_Projects\2DRigging\workspace\tools\see-through\common\assets`). The real
files were present the whole time at `common/assets/` — the link pointed at nothing,
so `assets/` resolved to an empty directory.
**Cause:** the link was created with an absolute target when the checkout was made.
Moving the checkout moves the *contents* of the link but not the *target* it names.
**Fix:** after moving a checkout, **delete every link inside it and replace it with
real content** — see [[no-links-in-the-tree-or-the-install]]. For See-Through that
means `assets/` becomes a copy of `common/assets/`, not a link to it.
**Applies when:** moving any tool install, and when a script reports a missing file
that is visibly present in the same folder.

**How to spot it:** a broken junction is invisible to most checks. `ls` shows it as a
normal entry, `os.path.exists()` is `False` because it follows the link, and
`os.path.islink()` is also `False` on Windows because Python only reports *file*
symlinks — a **directory junction** reports `islink() == False` and `isdir() == False`.
The reliable tests are `os.path.lexists()` (the entry itself) and
`st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT` (is it a link at all).
Remove one with `os.rmdir()`, never `shutil.rmtree()`, or you will follow it into
the target.
