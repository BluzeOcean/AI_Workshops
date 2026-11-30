# A plugin outside the project must sit directly under the listed directory, or it cooks wrong

**Status:** active

**Date:** 2026-11-30

**Symptom:** A plugin living outside the project - consumed through the `.uproject`'s
`AdditionalPluginDirectories` - is found by the editor and compiles and runs. Then it
fails to cook: the plugin's **content** does not load in the packaged build, the mount
points do not match, and the staged package paths point at the wrong directory.

**Cause:** `AdditionalPluginDirectories` is searched **recursively** by the editor, so a
plugin nested at `<dir>/Sub/Plugin/Plugin.uplugin` is discovered and looks fine. The
packaging path is not recursive in the same way: `FCookSandbox`'s remap of additional
plugin content into `/RemappedPlugins/<PluginName>/...` does **not** preserve the
intermediate subdirectory. The staging code does preserve it, so the mount point ends
up at one path and the package paths point at another.

**Fix:** the plugins must sit **directly** inside a listed entry, so the layout is:

```
<framework root>/Plugins/<PluginA>/<PluginA>.uplugin
<framework root>/Plugins/<PluginB>/<PluginB>.uplugin
```

and the `.uproject` lists the one directory:

```json
"AdditionalPluginDirectories": [ "../../<framework root>/Plugins" ]
```

**Give the path relative to the project, not absolute.** The engine normalises an
absolute path to a project-relative one when it saves the `.uproject`, so writing the
relative form keeps the descriptor portable. A relative path resolves against the
**project root**, not against the `.uproject`'s folder: from `D:/UE/Game` to
`D:/UE/Framework/Plugins` is `../Framework/Plugins`.

**Two more facts about the same mechanism:**

- **Project plugins are enabled by default.** A plugin found in the project tree or in
  an additional directory needs no entry in the `.uproject`'s `Plugins` array;
  `SetPluginEnabled` on one writes nothing and reports that no restart is needed. The
  entry is only needed to *disable* one or to set a target allow list.
- **The editor's plugin registry holds a stale descriptor path after a plugin moves.**
  Creating a plugin, moving its folder, and rescanning leaves the registry pointing at
  the old path - `GetPluginInfo` still reports the deleted directory - while the other
  plugins update. Removing the directory from `AdditionalPluginDirectories` and adding
  it back forces the rescan; a restart is the reliable answer.
