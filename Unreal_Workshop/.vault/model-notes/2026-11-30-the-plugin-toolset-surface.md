# The PluginToolset surface: what the Unreal MCP can and cannot do about plugins

**Status:** active

**Date:** 2026-11-30

**Verified against:** UE 5.9, the `PluginToolset.PluginToolset` toolset on the MCP bridge.

The bridge can create and manage plugins. The toolset is:

`CreatePlugin`, `ValidateNewPluginNameAndLocation`, `GetPluginTemplateDescriptions`,
`UpdatePluginDescriptor`, `GetPluginDescriptor`, `GetPluginInfo`, `GetPluginForAsset`,
`ListDiscoveredPlugins`, `ListEnabledPlugins`, `IsEnabled`, `IsPluginCreationAllowed`,
`IsPluginModificationAllowed`, `SetPluginEnabled`, `AddPluginDependency`,
`UpdatePluginDependency`, `RemovePluginDependency`, `GetPluginDependencies`,
`GetPluginDependents`, `AddDisallowedPlugin`, `RemoveDisallowedPlugin`,
`GetDisallowedPlugins`, `AddAdditionalPluginDirectory`,
`RemoveAdditionalPluginDirectory`, `GetAdditionalPluginDirectories`.

**The one real gap: there is no "add module" tool.** `CreatePlugin` writes a
descriptor with **no `Modules` array at all** - the plugin exists, has a `Source/` tree
and a `Build.cs`, and will not compile until the descriptor is hand-edited to register
the module:

```json
"Type": "Runtime",
"Modules": [ { "Name": "<Module>", "Type": "Runtime", "LoadingPhase": "Default" } ]
```

The template also writes `"CanContainContent": true` and `"Category": "Other"`, which
are usually not what a code-only plugin wants.

**The shape that avoids the gap entirely: one module per plugin.** The *Blank* template
already produces a module named after the plugin, with `Public/` and `Private/` split,
so a project of single-module plugins needs no hand-edited descriptor at all.

**Other facts worth knowing:**

- `CreatePlugin` takes `relativePluginLocation` as a subdirectory of the **game**
  plugins folder, so a plugin can be created into a folder that is later moved
  elsewhere - but the editor's registry keeps the old descriptor path afterwards (see
  the additional-plugin-directories lesson).
- `SetPluginEnabled` **saves the `.uproject`** and returns whether the editor must
  restart. For a project plugin it writes no entry, because project plugins are
  enabled by default.
- `AddAdditionalPluginDirectory` **saves the `.uproject` and rescans**, so plugins in
  that directory are discovered without a restart.
- The engine plugins `StateTree`, `GameplayStateTree`, `EnhancedInput`, `Niagara` and
  `CommonUI` must be named in a plugin's own `Plugins` array when a module depends on
  them; otherwise UBT prints *"Plugin 'X' does not list plugin 'Y' as a dependency"*.
