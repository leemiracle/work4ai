<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 9 Plugin System · fetched 2026-11-13 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)

</details>



This page provides a high-level overview of the OpenCLI plugin system, which enables users and authors to extend the core CLI with third-party adapters and custom commands. Plugins are discovered at startup and treated as first-class commands, supporting the same features as built-in adapters, including multiple authentication strategies and output formats. 

For end-user installation and management commands, see [Installing and Managing Plugins](#9.1). For authoring guides, manifests, and scaffolding, see [Creating Plugins](#9.2).

---

## Plugin Lifecycle and Installation Pipeline

The plugin system manages the entire lifecycle of an external adapter, from source resolution to local execution. Plugins are stored in the `OPENCLI_HOME` directory, specifically within `~/.opencli/plugins/` [src/discovery.js:15]().

When installing or updating a plugin, OpenCLI executes a sequential pipeline to ensure the package is safely retrieved, validated, linked against the host, transpiled, and promoted.

**Installation Pipeline (Natural Language to Code Entity Space)**

```mermaid
graph TD
    Start["opencli plugin install <source>"]
    Parse["_parseSource()<br/>src/plugin.test.ts"]
    Clone["_cloneGitRepo() / _copyLocalDir()<br/>src/plugin.ts"]
    Validate["_validatePluginStructure()<br/>src/plugin.ts"]
    Deps["_installDependencies() (npm install)<br/>src/plugin.ts"]
    Link["linkHostOpencli()<br/>src/plugin-runtime.ts"]
    Transpile["_transpileTS() (esbuild)<br/>src/plugin.ts"]
    Promote["_promoteDir() (Move to plugins/)<br/>src/plugin.ts"]
    Lock["_writeLockFile()<br/>src/plugin.ts"]

    Start --> Parse
    Parse --> Clone
    Clone --> Validate
    Validate --> Deps
    Deps --> Link
    Link --> Transpile
    Transpile --> Promote
    Promote --> Lock
```

Sources: [src/plugin.ts:1330-1415](), [src/plugin.test.ts:48-174](), [src/plugin-runtime.ts:34-72]()

---

## Plugin Architecture and Monorepo Support

### Manifest and Version Tracking
Plugins can include an `opencli-plugin.json` manifest file at the root to declare metadata, descriptions, and compatibility ranges [docs/guide/plugins.md:51-62](). Installed versions, source descriptors, and commit hashes are tracked globally via a lock file located at `~/.opencli/plugins.lock.json` [src/plugin.ts:38-40](), [docs/guide/plugins.md:137-140]().

**Manifest and Lock Structure (Natural Language to Code Entity Space)**

```mermaid
classDiagram
    class PluginManifest {
        +String name
        +String version
        +String opencli
        +String description
        +Map~String, SubPluginEntry~ plugins
    }
    class SubPluginEntry {
        +String path
        +String version
        +String opencli
        +Boolean disabled
    }
    class LockEntry {
        +PluginSourceRecord source
        +String commitHash
        +String installedAt
    }
    PluginManifest *-- SubPluginEntry : "monorepo support"
    LockEntry --o PluginManifest : "tracked in plugins.lock.json"
```

Sources: [src/plugin.ts:38-57](), [docs/guide/plugins.md:51-71]()

### Monorepo Support
OpenCLI supports multi-plugin repositories (monorepos) where a single repository contains multiple distinct sub-plugins [docs/guide/plugins.md:74-82](). 
- The parent repository is cloned once into `~/.opencli/monorepos/` [src/plugin.ts:42-45](), [docs/guide/plugins.md:115]().
- Each active sub-plugin is symlinked into `~/.opencli/plugins/` based on its declarative path [docs/guide/plugins.md:116]().
- Safety checks in `managedPluginPath` ensure that plugin directory names and monorepo configurations cannot escape their managed roots [src/plugin-path.ts:5-17]().

Sources: [src/plugin.ts:42-45](), [src/plugin-path.ts:5-17](), [docs/guide/plugins.md:74-136]()

---

## Authoring and Host Integration

### Host Symlink Mechanism
To ensure that TypeScript and JavaScript plugins interact with the correct runtime interfaces of the host application, `linkHostOpencli` establishes a symlink from the host's `@jackwener/opencli` package root into the plugin's `node_modules/@jackwener/opencli` directory [src/plugin-runtime.ts:34-72](). This guarantees that registry imports like `import { cli } from '@jackwener/opencli/registry'` resolve correctly [docs/guide/plugins.md:191-199]().

Sources: [src/plugin-runtime.ts:34-72](), [src/plugin.test.ts:24-64]()

---

## Child Pages

- **[Installing and Managing Plugins](#9.1)** — End-user guide covering `opencli plugin install/list/update/uninstall`, lock files, `OPENCLI_HOME` layouts, and discovery.
- **[Creating Plugins](#9.2)** — Author guide covering scaffolding, `opencli-plugin.json` manifests, monorepo structures, esbuild transpilation, and safety rules.

---

