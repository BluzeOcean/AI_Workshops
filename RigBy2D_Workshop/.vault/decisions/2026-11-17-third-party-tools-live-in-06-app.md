# Third-party tools live in `V:\06_App`; projects hold only your own work

**Date:** 2026-11-17
**Status:** active
**Decision:** Rigby2D and See-Through are installed in `V:\06_App\Rigby2D` and
`V:\06_App\See-Through`. They are **not** vendored inside `V:\04_Projects\2DRigging`.
The project's own code, its artifacts and its specs stay in the project.
**Reason:** the project folder was 16 GB, of which ~74 MB was our own work — 99.5% was
vendor software that is fully reproducible from git + pip + npm + a weights download.
Keeping it inside meant the project could not be committed, backed up or copied
cheaply, and it created a permanent exception to the machine's own convention. One
rule, no exceptions: **every application we did not make lives in `V:\06_App`.**
**Consequences:** the tools are resolved at run time, never by a hardcoded path —
`RIGBY2D_HOME` / `SEE_THROUGH_HOME`, or an explicit `--rigby` / `--see-through` /
`--repo` flag, or the `vars` block in the pipeline recipe. A new machine installs
the apps from their own repos; it does not receive a 16 GB folder.

**Supersedes:** nothing.
**Superseded by:** —
