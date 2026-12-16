<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 2 Aggregate Package (@linxin666/dsh-web-all) · fetched 2026-11-13 -->

# Aggregate Package (@linxin666/dsh-web-all)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [packages/dsh-i18n/src/client/ru/task-board.ts](packages/dsh-i18n/src/client/ru/task-board.ts)
- [packages/dsh-pet/src/client/gameplay-hud.test.tsx](packages/dsh-pet/src/client/gameplay-hud.test.tsx)
- [packages/dsh-pet/src/client/gameplay-hud.tsx](packages/dsh-pet/src/client/gameplay-hud.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.test.ts](packages/dsh-pet/src/persist.test.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-task-board/src/client/board/EditTaskModal.tsx](packages/dsh-task-board/src/client/board/EditTaskModal.tsx)
- [packages/dsh-task-board/src/client/board/TaskForm.tsx](packages/dsh-task-board/src/client/board/TaskForm.tsx)
- [packages/dsh-task-board/src/client/locales.ts](packages/dsh-task-board/src/client/locales.ts)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/lib/client.js](packages/dsh-web-all/lib/client.js)
- [packages/dsh-web-all/lib/client.js.map](packages/dsh-web-all/lib/client.js.map)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/lib-artifact-fingerprints.json](scripts/lib-artifact-fingerprints.json)

</details>



## Purpose and Scope

The aggregate package [`@linxin666/dsh-web-all`]() serves as the primary distribution carrier for the `dsh-web` ecosystem [packages/dsh-web-all/package.json:1-6](). Instead of forcing users to install dozens of individual functional plugins manually, the aggregate package bundles all feature modules, skin centers, and compatibility layers into a single install target for DeepSeek Harness (`dsh web`) and DSH Desktop [README.md:5-44](). 

This page provides a high-level overview of the aggregate bundle's architecture, its manifest compilation pipeline, and its fault-isolation mechanism. Detailed technical guides are available in the child pages.

Sources: [packages/dsh-web-all/package.json:1-6](), [README.md:5-44]()

---

## Aggregate Bundle Architecture

The package relies on two core integration mechanisms: a dependency manifest in `package.json` that pulls in all ecosystem plugins using `workspace:*` specifiers [packages/dsh-web-all/package.json:84-106](), and a unified patch file (`cordis.patch.yml`) that registers all plugins into the Cordis container tree [packages/dsh-web-all/package.json:38-40]().

```mermaid
graph TD
  subgraph "Code Entity Space: @linxin666/dsh-web-all"
    A["package.json"] -->|WorkspaceDeps| B["Workspace Packages"]
    C["aggregate.yml"] -->|CompileScript| D["scripts/aggregate.mjs"]
    D -->|Generates| E["cordis.patch.yml"]
    E -->|Mounts| F["lib/shells/shell.js"]
  end
```
Sources: [packages/dsh-web-all/package.json:1-106](), [scripts/aggregate.mjs:1-55]()

---

## 2.1. aggregate.mjs Manifest Compilation

The aggregate bundle's configuration is driven by a human-maintained manifest [`aggregate.yml`](), which specifies source blocks (`patchFrom`), dependencies (`deps`), external plugin rows (`rows`), and overrides (`patches`) [scripts/aggregate.mjs:17-55](). The build-time script [`scripts/aggregate.mjs`]() compiles this file into [`cordis.patch.yml`]() [scripts/aggregate.mjs:13-16]().

Key responsibilities of the compilation script include:
- **Namespacing**: Automatically prefixes all row identifiers with `web-ui-` (e.g., `web-ui-task-board`) to prevent collision with standalone package installations [scripts/aggregate.mjs:78-81]().
- **Drift Verification**: Supports a `--check` flag (`node scripts/aggregate.mjs --check`) used in CI gates to verify that generated patches match source definitions without drift [scripts/aggregate.mjs:14-16]().
- **Artifact Fingerprints**: Coordinates with integrity scripts and file fingerprinting to ensure reproducible builds across releases [scripts/lib-artifact-fingerprints.json:1-6]().

For details, see [aggregate.mjs Manifest Compilation](#2.1).

Sources: [scripts/aggregate.mjs:1-81](), [scripts/lib-artifact-fingerprints.json:1-6]()

---

## 2.2. Fault-Isolation Shell & Family Rows

To prevent a single misbehaving plugin from crashing the entire Web GUI boot sequence, the aggregate package implements a fault-isolation shell architecture [scripts/aggregate.mjs:108-118](). Instead of directly mounting raw plugin entry points, family rows mount per-family subpath exports of [`@linxin666/dsh-web-all`]([packages/dsh-web-all/package.json]()) (e.g., `@linxin666/dsh-web-all/usage`, `@linxin666/dsh-web-all/pet`) [scripts/aggregate.mjs:98-107]().

```mermaid
graph TD
  subgraph "Runtime Fault Isolation"
    G["Cordis Container"] -->|Mounts Subpath| H["@linxin666/dsh-web-all/<family>"]
    H -->|Resolves To| I["lib/shells/shell.js"]
    I -->|Try/Catch Guard| J["Target Plugin Module"]
    J -->|Failure Caught| K["Degraded Shell UI / Fallback Route"]
  end
```

Each family subpath points to a shared shell wrapper (`lib/shells/shell.js`) that safely catches import and activation errors, rendering a degraded route or isolation card rather than tearing down the parent application container [scripts/aggregate.mjs:114-122](). It also includes settings compatibility bridges (`src/client/compat-settings-scope.ts`) to handle fallback telemetry and legacy protocol mappings [packages/dsh-web-all/lib/client.js:77-100]().

For details, see [Fault-Isolation Shell & Family Rows](#2.2).

Sources: [scripts/aggregate.mjs:98-122](), [packages/dsh-web-all/lib/client.js:77-100]()

---

