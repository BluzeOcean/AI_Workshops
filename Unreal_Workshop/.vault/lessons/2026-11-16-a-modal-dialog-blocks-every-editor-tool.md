# A modal dialog blocks every editor tool, and nothing says so

**Date:** 2026-11-16
**Updated:** 2026-12-02
**Status:** active

## Symptom

A Python script run through the MCP bridge was deleting and recreating material
instances. The levels had been stamped with those instances a minute earlier, so:

- `EditorAssetLibrary.delete_asset` quietly refused (still referenced),
- `create_asset` with the same name raised Slate's **"Overwrite Existing Object?"**
  dialog,
- the script stopped inside that call, and the dialog stayed up.

From the outside every editor tool then answered a single canned line:

    Not run: the Unreal Editor is showing a modal dialog, which blocks editor tools.

No tool raised, no log line appeared, and the tool that "refused" had in fact not
run at all. A script that is mid-call is paused, so one dialog per asset is queued
behind the first.

## What did not work

- `SendKeys("{ESC}")` after `AppActivate` — the dialog stayed up (focus landed on the
  editor frame, not the Slate modal).
- Waiting. Nothing times out; the bridge simply declines every call.

## What worked, in order of preference

1. **Do not create over a referenced asset.** Load it, set its parameters, call
   `update_material_instance`, save. "Delete then create" is only safe while nothing
   points at the asset — which stops being true the moment a level is stamped.
2. If a dialog is already up: `AppActivate` the editor and send `{ENTER}` about twice
   per queued asset (the default button is the affirmative one). Here 14 presses
   cleared ten queued overwrites, and the next `GetCurrentLevel` call answered
   normally.

## Prevention

- Treat "delete + recreate" as a **first-run-only** script shape. A script that will
  be re-run must be idempotent by **editing in place**.
- When a tool call suddenly returns "not run", read it literally: a modal is up. Ask
  the user, or clear it, before diagnosing the script.

---

# The same block wears a second mask: "running a slow task"

**Added 2026-12-02.** The plugin's guard has more than one canned line, and the second
one does not mention a dialog at all:

    Not run: the Unreal Editor is running a slow task, which blocks editor tools.

That is what a **startup recovery modal** produces. After an editor crash, the next launch
opens a **"Restore Packages"** dialog before the main window exists, and every tool call is
declined with the "slow task" wording. An agent that reads that line literally — "the editor
is busy with something long" — waits forever for a task that will never finish, because the
thing that is running is a dialog waiting for a click.

## Find the blocker by looking at the editor's windows

The editor's visible top-level windows are the diagnosis. The main window is titled
`<Project> - Unreal Editor`; **any other visible window is the blocker**. Enumerate them with
`EnumWindows` filtered on the editor's PID, and read each window's title with `GetWindowText`.

A Slate dialog has **no child HWNDs** — it draws its own text and buttons — so the message and
the buttons cannot be read through Win32. Read what the modal is offering from the recovery
file instead:

    Saved/Autosaves/PackageRestoreData.json     # UTF-16; the packages and their autosave paths
    Saved/Autosaves/Game/<path>_Auto1.umap       # the autosave it would restore

## "Restore Packages" overwrites the user's save

This is the part that costs work. **Restore copies the autosave over the package on disk**,
and the autosave is routinely *newer* than the last explicit save — so it silently replaces a
version the user saved deliberately with an intermediate one. The package's mtime and hash
change; the content changes with them.

An autosave is a disposable recovery copy, not a destination. Restoring one over the user's
work is the editor's call, made on a dialog the agent never saw.

## What to do, in order

1. **Copy the package aside before the dialog is dismissed.** The autosave path is in the
   recovery file; the on-disk package is next to it. One `cp` each into the project's `Saved/`
   folder (engine-owned and disposable) makes the decision reversible. Do this **before**
   clearing the modal — afterwards the pre-restore state is gone.
2. **Record the hash and mtime of the package** before and after. If they changed, the restore
   did overwrite something, and the pre-restore copy is the only way back.
3. **Let the user decide.** Restore (recover the newer autosaved state, lose the explicit
   save) and discard (keep the explicit save, lose the newer autosave) are both lossy, in
   opposite directions. Ask, and offer the backup either way.
4. **Then dismiss it** — `AppActivate` plus `{ENTER}`, as above, or by hand if the user is at
   the machine.

## Prevention

- A crash leaves a recovery modal on the **next launch**, hours before anyone asks the agent
  to connect. Check the editor's windows early when every call is declined, rather than
  retrying a call that cannot succeed.
- When the "slow task" line appears and no long task is visible in the log, suspect a modal.
  The log is the tell: a modal dialog is not logged as a task, and the editor's log goes
  **silent** from the moment it opens until it closes.
