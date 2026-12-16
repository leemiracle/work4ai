<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 4 Web UI Plugin Ecosystem · fetched 2026-11-13 -->

# Web UI Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins.md](docs/plugins.md)
- [packages/dsh-aionui-panel/package.json](packages/dsh-aionui-panel/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-live-stats/package.json](packages/dsh-live-stats/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-skins/aggregate.yml](packages/dsh-skins/aggregate.yml)
- [packages/dsh-skins/build.mjs](packages/dsh-skins/build.mjs)
- [packages/dsh-web-ui-all/aggregate.yml](packages/dsh-web-ui-all/aggregate.yml)
- [packages/dsh-web-ui-all/cordis.patch.yml](packages/dsh-web-ui-all/cordis.patch.yml)
- [packages/dsh-web-ui-settings/README.i18n.yaml](packages/dsh-web-ui-settings/README.i18n.yaml)
- [packages/dsh-web-ui-settings/README.md](packages/dsh-web-ui-settings/README.md)
- [packages/dsh-web-ui-settings/README.zh.md](packages/dsh-web-ui-settings/README.zh.md)
- [packages/dsh-web-ui-settings/package.json](packages/dsh-web-ui-settings/package.json)
- [packages/dsh-web-ui-settings/src/allowlist.ts](packages/dsh-web-ui-settings/src/allowlist.ts)
- [packages/dsh-web-ui-settings/src/bridge.ts](packages/dsh-web-ui-settings/src/bridge.ts)
- [packages/dsh-web-ui-settings/tests/bridge.spec.ts](packages/dsh-web-ui-settings/tests/bridge.spec.ts)
- [packages/skins/blue-fantasy/package.json](packages/skins/blue-fantasy/package.json)
- [packages/skins/dragon-heir/package.json](packages/skins/dragon-heir/package.json)
- [packages/skins/minecraft/package.json](packages/skins/minecraft/package.json)
- [packages/skins/qq98/package.json](packages/skins/qq98/package.json)
- [packages/skins/ths/package.json](packages/skins/ths/package.json)
- [packages/skins/xp/package.json](packages/skins/xp/package.json)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This section provides a high-level overview of the Web UI Plugin Ecosystem in the DeepSeek Harness Desktop (DSH) project. It focuses on the architecture and organization of web UI plugins under the `packages/` directory, which primarily uses the cordis plugin model. The ecosystem includes individual cordis-based web UI plugins, aggregation bundles that unify these plugins for easier consumption, and a settings bridge that manages configuration and community plugin surfaces.

This page serves as a parent overview and links to detailed child pages covering plugin authoring and aggregation, settings and community plugin surfaces, as well as various feature-specific plugins and UI panels.

---

## 1. Cordis-Based Web UI Plugins

The ecosystem is centered around **cordis**, a patch-based runtime plugin system leveraging declarative `cordis.patch.yml` files to specify plugin insertions and integrations.

### Plugin Structure

Each plugin typically resides in its own package folder under `packages/` and follows a standard scaffold:

- A `cordis.patch.yml` file declares the plugin's insertion points with plugin IDs and npm package names using the `insert` YAML directive.
- `package.json` contains metadata including `dsh.bundle.patch` pointing to the cordis patch file and `dsh.client` declaring the client-side runtime dependencies and platform (always "web" for web UI plugins).
- Source code is split into two halves:
  - `src/index.ts` runs in the host/node process handling backend/host responsibilities.
  - `src/client.ts` contains the browser/client-side UI logic, injected at runtime by the DSH web UI loader.

Plugin code depends exclusively on publicly available `@deepseek-ai/*` SDK packages, with no source code checkout dependencies. The development tooling, like `tsdown`, vitest configurations and module loading, align with this scoped and isolated approach.

Example structure snippet:
```
packages/<plugin-name>/
├── cordis.patch.yml       # cordis plugin declaration
├── package.json           # metadata for dsh bundles and client injection
├── src/
│   ├── index.ts           # host-side plugin logic
│   └── client.ts          # browser-side UI
├── tsconfig.json
├── README.md              # plugin docs
└── AGENTS.md              # optional AI instruction guide
```

### Third-Party Plugins and Compliance

Community and third-party plugins are welcomed but must comply with strict sourcing, licensing, and code boundary requirements to ensure quality and maintainability. Plugins must be installed and managed through the DSH Desktop plugin staging process, with settings and user data stored separately from plugin code.

---

## 2. Aggregation Bundles

To simplify consumption and deployment, many plugins are aggregated into meta-bundles, most notably:

- **`dsh-web-ui-all`**: An aggregation bundle that consolidates the individual plugins as dependencies and collates their cordis patches into a unified patch.

The aggregation bundle is configured by listing plugin package paths in `packages/dsh-web-ui-all/aggregate.yml` under two keys:

- `patchFrom`: Lists plugin packages whose `cordis.patch.yml` inserts are merged into the aggregate patch.
- `deps`: Lists plugin packages to be declared as dependencies in the aggregate's `package.json`, enabling them to be installed transitively.

The aggregate bundle supports consistent linking into user profiles, CI-driven patch validation, and release packaging.

### Aggregation Workflow

Adding a new plugin to the aggregation bundle typically involves:

1. Generating the plugin scaffold using the package creation script.
2. Developing host and client logic under the established API boundaries.
3. Registering the plugin's package path into the `patchFrom` and `deps` sections of `aggregate.yml`.
4. Running the aggregation script to regenerate the amalgamated cordis patch and dependencies.
5. Building and verifying the aggregate package before publishing or local testing.

This ensures tight compatibility and coherent plugin composability within the desktop environment.

---

## 3. Settings Bridge and Community Plugin Surfaces

The `dsh-web-ui-settings` package acts as a central settings bridge for the Web UI plugins:

- It exposes a first-level settings section dedicated to the entire Web UI plugin family.
- It manages toggles and configuration forms for each plugin, exposing a uniform and extensible interface in the main settings page.
- It provides a keyed slot `plugins.row.config` for plugin-owned configuration cards, which coexist with the official `web-ui.plugin.item` slot.

This package injects numerous dependencies on SDK components for UI rendering, conversation, model preferences, and workspace state, making it a crucial bridge between the plugin ecosystem and the desktop host environment.

Community plugins are surfaced alongside official plugins via a dedicated community plugins card UI injected by the settings bridge, facilitating discovery and management.

---

## 4. Overview of Core Web UI Plugin Families (Child Pages)

The plugin ecosystem is modularized across multiple specialized packages. For detailed documentation on each category, see their dedicated pages:

| Child Page                                       | Description                                                        |
|-------------------------------------------------|--------------------------------------------------------------------|
| [Plugin Authoring & Aggregation](#4.1)      | Plugin scaffolding, the cordis.patch.yml model, aggregate.yml bundle, and import boundary rules. |
| [Settings & Community Plugin Surfaces](#4.2) | `dsh-web-ui-settings` bridge, allowlist control, community plugins card, and shared settings UI patterns. |
| [AIONUI Panel (Explorer, Preview, SCM)](#4.3) | Right-panel system with file explorer, multi-format preview, host file system and git integration, and panel persistence. |
| [Git Graph Plugin](#4.4)                     | Git branch selector and graph integrated in conversation header, host git-service with operation guards. |
| [Task Board & SSH Panels](#4.5)              | Task controller, scheduler, SSH engine, terminal PTY with store and sidebar panel integration. |
| [Remote Web UI & Mobile Client](#4.6)        | Mobile remote control plugin with pairing, update panel, and session management. |
| [Other Feature Plugins](#4.7)                 | Miscellaneous plugins including Whale pet, live stats tracking, describe-image tool, memory/model preferences, and particle-themed UI. |

---

## 5. Relationship Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
  NL_Cordis["Natural Language: Cordis Web UI Plugins"]
  NL_Aggregate["Natural Language: Aggregation Bundle"]
  NL_SettingsBridge["Natural Language: Settings Bridge"]

  Code_Packages["Code: packages/ folder"]
  Code_Plugin["Code: cordis.patch.yml in individual plugins"]
  Code_AggregateYml["Code: packages/dsh-web-ui-all/aggregate.yml"]
  Code_SettingsPkg["Code: packages/dsh-web-ui-settings"]
  Code_SettingsBridgeSrc["Code: dsh-web-ui-settings/src/bridge.ts"]

  NL_Cordis --> Code_Plugin
  NL_Aggregate --> Code_AggregateYml
  NL_SettingsBridge --> Code_SettingsPkg
  Code_SettingsPkg --> Code_SettingsBridgeSrc

  Code_Packages --> Code_Plugin
  Code_Packages --> Code_AggregateYml
  Code_Packages --> Code_SettingsPkg
```

This diagram maps user-facing concepts of cordis plugins, aggregation bundles, and the settings bridge to their respective code repository artifacts in the `packages/` folder and key files used for configuration and implementation.

---

## 6. Diagram: Plugin Ecosystem Composition and Aggregation Flow

```mermaid
graph LR
  subgraph Individual Plugins (packages/)
    P1["dsh-task-board"]
    P2["dsh-git-graph"]
    P3["dsh-aionui-panel"]
    P4["dsh-remote-web-ui"]
    P5["dsh-pet"]
    P6["dsh-live-stats"]
    P7["dsh-web-ui-settings"]
    P8["dsh-ssh"]
    P9["dsh-tool-describe-image"]
  end

  subgraph Aggregation Bundle
    Agg["dsh-web-ui-all"]
    AggAggregateYml["aggregate.yml"]
    AggPatch["Consolidated cordis.patch.yml"]
  end

  subgraph User Profile
    Profile["Desktop Profile (node_modules)"]
  end

  P1 --> Agg
  P2 --> Agg
  P3 --> Agg
  P4 --> Agg
  P5 --> Agg
  P6 --> Agg
  P7 --> Agg
  P8 --> Agg
  P9 --> Agg

  AggAggregateYml --> AggPatch
  AggPatch --> Profile
  Agg --> Profile
```

This diagram illustrates how individual plugins under `packages/` are referenced by `dsh-web-ui-all` in its aggregation manifest `aggregate.yml`. The aggregation process consolidates `cordis.patch.yml` patches into a unified patch file deployed through the profile.

---

## Summary

- The Web UI Plugin Ecosystem in DeepSeek Harness Desktop is based on the cordis plugin model using declarative patch files (`cordis.patch.yml`) combined with a well-defined development scaffold.
- Individual plugins can run independently or in aggregated form bundled by `dsh-web-ui-all` for consistent runtime resolution and version management.
- The `dsh-web-ui-settings` package acts as the central settings bridge, embedding plugin configuration and community plugin discovery into the desktop settings UI.
- Multiple specialized plugin packages implement key features such as the AIONUI panel, Git graph, task board, SSH panels, remote control, and fun/utility plugins like the Whale pet or live token stats.
- This page links to detailed child pages for deeper authoring, aggregation, settings, and feature plugin specifics.

For writing and adding new plugins, managing aggregation, and configuring settings, please see the linked child pages for comprehensive technical instructions and architecture discussions.

---

Sources:  
- `docs/plugins.md:1-152`  
- `packages/dsh-web-ui-all/aggregate.yml:1-59`  
- `packages/dsh-web-ui-settings/package.json:1-91`  
- `packages/dsh-web-ui-settings/src/bridge.ts`  
- `packages/dsh-aionui-panel/package.json`  
- `packages/dsh-git-graph/package.json`  
- `packages/dsh-remote-web-ui/package.json`  
- `packages/dsh-pet/package.json`  
- `packages/dsh-live-stats/package.json`  
- `packages/skins/minecraft/package.json`

---

