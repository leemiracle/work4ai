<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/dsh-desktop/package.json](apps/dsh-desktop/package.json)
- [apps/dsh-desktop/runtime-support/community-plugin-quality.json](apps/dsh-desktop/runtime-support/community-plugin-quality.json)
- [apps/dsh-desktop/runtime-support/known-good.json](apps/dsh-desktop/runtime-support/known-good.json)
- [apps/dsh-desktop/runtime-support/supported-runtimes.json](apps/dsh-desktop/runtime-support/supported-runtimes.json)
- [apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs](apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs)
- [apps/dsh-desktop/scripts/verify-profile-migration.mjs](apps/dsh-desktop/scripts/verify-profile-migration.mjs)
- [apps/dsh-desktop/src/electron-app.mjs](apps/dsh-desktop/src/electron-app.mjs)
- [apps/dsh-desktop/src/profile.mjs](apps/dsh-desktop/src/profile.mjs)
- [apps/dsh-desktop/test/profile.test.mjs](apps/dsh-desktop/test/profile.test.mjs)
- [docs/archive/desktop-2.5-dsh-coupling-audit.json](docs/archive/desktop-2.5-dsh-coupling-audit.json)
- [docs/archive/desktop-2.5-dsh-coupling-audit.md](docs/archive/desktop-2.5-dsh-coupling-audit.md)
- [docs/desktop.md](docs/desktop.md)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [docs/plugins.md](docs/plugins.md)
- [gallery/manifest.js](gallery/manifest.js)
- [package.json](package.json)
- [packages/dsh-web-ui-settings/README.i18n.yaml](packages/dsh-web-ui-settings/README.i18n.yaml)
- [packages/dsh-web-ui-settings/README.md](packages/dsh-web-ui-settings/README.md)
- [packages/dsh-web-ui-settings/README.zh.md](packages/dsh-web-ui-settings/README.zh.md)
- [packages/dsh-web-ui-settings/src/allowlist.ts](packages/dsh-web-ui-settings/src/allowlist.ts)
- [packages/dsh-web-ui-settings/src/bridge.ts](packages/dsh-web-ui-settings/src/bridge.ts)
- [packages/dsh-web-ui-settings/tests/bridge.spec.ts](packages/dsh-web-ui-settings/tests/bridge.spec.ts)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/generated/skins.ts](packages/skins/skin-center/src/client/generated/skins.ts)
- [packages/skins/skin-center/src/client/try-on.ts](packages/skins/skin-center/src/client/try-on.ts)
- [packages/skins/skin-center/src/routes.ts](packages/skins/skin-center/src/routes.ts)
- [packages/skins/skin-center/src/skin-switch.ts](packages/skins/skin-center/src/skin-switch.ts)
- [packages/skins/skin-center/tests/routes.spec.ts](packages/skins/skin-center/tests/routes.spec.ts)
- [packages/skins/skin-center/tests/skin-switch.spec.ts](packages/skins/skin-center/tests/skin-switch.spec.ts)
- [packages/skins/skin-center/tests/try-on.spec.ts](packages/skins/skin-center/tests/try-on.spec.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/dsh-skin](scripts/dsh-skin)
- [scripts/dsh-skin.test.mjs](scripts/dsh-skin.test.mjs)
- [scripts/feature-baseline.json](scripts/feature-baseline.json)
- [scripts/validate-website.mjs](scripts/validate-website.mjs)
- [scripts/validate-website.test.mjs](scripts/validate-website.test.mjs)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)
- [website/index.html](website/index.html)
- [website/llms.txt](website/llms.txt)
- [website/robots.txt](website/robots.txt)
- [website/sitemap.xml](website/sitemap.xml)

</details>



This glossary defines DeepSeek Harness Desktop (DSH)-specific terms, concepts, and components essential for understanding the codebase and architecture. Each term includes technical details on its implementation, data flow, and references to key functions, classes, or files. Some entries contain diagrams associating natural language domain terms with their corresponding code entities.

---

## DSH Runtime

The **DSH Runtime** is the official AI runtime environment that DeepSeek Harness Desktop hosts and manages. It runs as a separate process and exposes APIs to power the desktop application’s AI functionalities.

- **Implementation**: Managed and supervised primarily by the `DshRuntimeController` class in `apps/dsh-desktop/src/runtime-controller.mjs`. This controller handles lifecycle commands like spawn, ready, restart, and shutdown. DSH Runtime binaries and packages come from the pinned version `0.2.0-rc.2` of the official npm package `@deepseek-ai/dsh`.

- **Transport**: Communication with the runtime can occur over HTTP or via a **pipe transport** (secure named pipes/Unix domain sockets), managed in `runtime-electron-transport.mjs`. The pipe transport is preferred for lower latency and more secure local-machine communication compared against HTTP.

- **Runtime Baseline**: At startup, a "runtime baseline" artifact is generated/fetched by `createRuntimeBaseline` (in `runtime-baseline.mjs`). This baseline ensures the runtime environment is consistent and its package dependencies are validated against allowed versions.

- **Integrity**: The integrity of the runtime is continuously audited by `auditRuntimeIntegrity` and the runtime dependency graph is validated by `validateProtectedRuntimeGraph` in `runtime-integrity-audit.mjs` and `runtime-graph-validator.mjs`, preventing runtime incompatibilities or security risks.

### Diagram - DSH Runtime Lifecycle & Interaction

```mermaid
flowchart LR
  subgraph Desktop [DeepSeek Harness Desktop]
    direction LR
    DshRuntimeController["DshRuntimeController (runtime-controller.mjs)"]
    RuntimeTransport["Runtime Transport (runtime-electron-transport.mjs)"]
    ProfileManager["Profile & Baseline Manager (profile.mjs, runtime-baseline.mjs)"]
  end

  subgraph DSHRuntime["DSH Runtime"]
    RuntimeProcess["Runtime Process"]
  end

  Desktop -->|Start/Stop/Restart| DshRuntimeController
  DshRuntimeController -->|IPC via Pipe or HTTP| RuntimeTransport
  RuntimeTransport --> RuntimeProcess
  ProfileManager -.-> DshRuntimeController
  ProfileManager -.-> RuntimeProcess
```

Sources: `apps/dsh-desktop/src/runtime-controller.mjs:1-145`, `runtime-electron-transport.mjs:1-80`, `runtime-baseline.mjs:1-60`, `runtime-graph-validator.mjs:1-60`, `runtime-integrity-audit.mjs:1-40`


---

## Cordis

**Cordis** is the underlying plugin and UI module loader framework used by DeepSeek Harness Desktop to organize its web UI surfaces and plugins.

- **Cordis Patch (`cordis.patch.yml`)**: This YAML manifest defines patches or mutations to the main cordis plugin graph to disable, enable, or reconfigure plugins dynamically, e.g., for skin switching or feature toggling. These patches are applied by the cordis runtime loader.

- Cordis core code is imported from the npm package `@deepseek-ai/cordis` and related plugins such as `cordis-plugin-hmr`, `cordis-plugin-group`, and `cordis-plugin-include`, as seen in `apps/dsh-desktop/package.json`.

- The desktop application interacts with Cordis through the web UI bundles, notably `dsh-web-ui-all` and patches defined in `cordis.patch.yml` files located at the root or in skin packages.

- Plugins, including community bundles, skills, and skins, are loaded via Cordis and follow its conventions for setup and lifecycle.

Sources: `apps/dsh-desktop/package.json:70-100`, `scripts/feature-baseline.json:1-80`, `docs/plugins.md`

---

## Profile

A **Profile** refers to the desktop user configuration collection that includes active plugins, skins, model providers, and user settings.

- Profile management routines reside in `apps/dsh-desktop/src/profile.mjs`, where functions like `ensureDesktopProfile()` manage loading, migration, validation, and activation.

- Profiles maintain configuration state for runtime selection, plugin enablement, and UI preferences. They also safeguard user data during upgrades and support rollback.

- Profiles survive upgrades through versioned backups and are validated against supported runtime baselines (`runtime-baseline.mjs`) and known-good package evidence.

- The "desktop profile" keeps the desktop’s independent settings separate from official DSH configurations.

Sources: `apps/dsh-desktop/src/profile.mjs:1-120`, `runtime-baseline.mjs:10-60`, `docs/upstream-web-sync.md`

---

## cordis.patch.yml

This YAML file format defines patches or mutations applied to a Cordis plugin aggregation bundle. Usage includes:

- Enabling/disabling plugins or modifying plugin routes.

- Switching skins by replacing plugin sets or injecting skin bundles.

- Facilitating feature toggling or runtime adaptations.

- Located at the repository root and within skin packages (`packages/skins/skin-center/src/skin-switch.ts` manages skin switching logic related to these patches).

- The patch system allows the desktop shell to dynamically re-compose the web UI plugin graph without rebuilding the whole application.

Sources: `packages/skins/skin-center/src/skin-switch.ts:1-100`, `docs/plugins.md`

---

## Skin Center

The **Skin Center** is the desktop’s UI controller and manager for selecting, applying, previewing, and releasing UI skins/themes.

- Implemented chiefly in the `packages/skins/skin-center` package, it provides UI panels, client-side state management (`lib/client.js`), and skin lifecycle handling.

- The **TryOnController** (in `src/client/try-on.ts`) facilitates skin previewing by applying temporary CSS injection nodes, managing their reference count and release to avoid stale styles.

- Skins are Cordis plugins with their distinct bundles managed by the Skin Center. Skin switching employs `cordis.patch.yml` patch mutations.

- The Skin Center tracks skin activation state across windows and persists user choices without leaking remnant resources or cached styles.

### Diagram - Skin Center & Cordis Integration

```mermaid
flowchart TD
  SkinCenter["Skin Center (packages/skins/skin-center)"]
  TryOnController["TryOnController (client/try-on.ts)"]
  PatchFile["cordis.patch.yml"]
  CordisRuntime["Cordis Plugin Loader"]
  DesktopUI["Desktop Web UI Surface"]

  SkinCenter --> TryOnController
  SkinCenter --> PatchFile
  PatchFile --> CordisRuntime
  CordisRuntime --> DesktopUI
```

Sources: `packages/skins/skin-center/src/skin-switch.ts:1-100`, `packages/skins/skin-center/src/client/try-on.ts:1-80`

---

## Extension Dock

The **Extension Dock** is the side panel within the desktop UI to discover, install, and manage plugins and skills.

- Managed by the `PluginManager` class (`apps/dsh-desktop/src/extensions/plugins.mjs`) which handles plugin lifecycle: staging, compatibility validation, activation, and deactivation.

- The dock UI and plugin settings surface reside in the `dsh-web-ui-settings` and related plugin packages. These are aggregated into the `dsh-web-ui-all` bundle.

- Plugins are installed via atomic staging with integrity checks controlled by the `PluginStagingManager` (`extensions/plugin-staging.mjs`).

- Plugin source validation and recovery are handled by `ExternalPluginSourceResolver`, `LegacyPluginRecovery`, and `PluginRecoveryStore`.

- Plugins are grouped and managed through compatibility providers (`plugin-compatibility.mjs`) which gate plugin activation and ensure runtime-safe dependency graphs.

Sources: `apps/dsh-desktop/src/extensions/plugins.mjs:10-200`, `apps/dsh-desktop/src/extensions/plugin-staging.mjs`, `apps/dsh-desktop/src/extension-ipc.mjs`, `apps/dsh-desktop/src/extensions/plugin-compatibility.mjs`

---

## Value Mode

**Value Mode** is a specialized gating and telemetry mode in DSH Runtime and Desktop for cost/performance optimization of AI interactions.

- It uses a two-model architecture: an expert main model to understand, decompose, and synthesize tasks, and a worker sub-agent model that executes bounded subtasks.

- The telemetry and control data flows related to Value Mode are parsed by `parseValueModeRuntimeTelemetryLine` (`value-mode-telemetry.mjs`).

- Value Mode is a core user-facing feature with UI components and telemetry hooks integrated into conversation surfaces (`dsh-web-ui` packages).

Sources: `apps/dsh-desktop/src/value-mode-telemetry.mjs:1-50`, `README.md:81-85`

---

## Managed Git

**Managed Git** refers to Git operations and repository management encapsulated by the desktop, including isolated execution within worktrees.

- The `createManagedGitRuntimeService` in `managed-git-runtime-service.mjs` encapsulates Git command running using child processes within the runtime environment.

- Worktrees are used to isolate project environments, allowing safe parallel task executions and non-destructive history audits.

- This system integrates with the Git Graph Plugin and Task Board for interactive Git visualization and workflows.

Sources: `apps/dsh-desktop/src/managed-git-runtime-service.mjs:1-70`, `packages/dsh-git-graph/src/client/git-service.ts`

---

## Runtime Baseline

The **Runtime Baseline** is a snapshot of the verified DSH runtime packages and versions against which profile and runtime integrity are validated.

- Created by `createRuntimeBaseline` (`runtime-baseline.mjs`) during startup from the installed desktop runtime directory.

- This baseline ensures stable, audited runtime support and prevents profile contamination from rogue or incompatible package versions.

- It maps versions of key DSH packages pinned in the running environment with semver constraints.

Sources: `apps/dsh-desktop/src/runtime-baseline.mjs:1-60`

---

## Known-Good Evidence

Known-good evidence is a curated whitelist or hash digest collection validating the integrity and trustworthiness of runtime packages, plugin bundles, or profiles.

- Stored in JSON manifests such as `runtime-support/supported-runtimes.json` and `runtime-support/known-good.json`.

- These artifacts are imported for validation during runtime graph integrity checks, plugin staging acceptance, and activation.

- Failures in this validation lead to automatic rollback or entering safe recovery modes.

Sources: `apps/dsh-desktop/runtime-support/supported-runtimes.json`, `runtime-integrity-audit.mjs`

---

## Staging Manager

The **Staging Manager** (`PluginStagingManager`) is responsible for atomic installation, update, and removal of plugins.

- It isolates the unpacking and integrity verification of plugins before activating them in the desktop runtime.

- Supports rollback on failure, offline dependency graph resolution, and ensures compatibility before promotion.

- Enforces policies defined in `runtime-package-policy.mjs` and integrates with `plugin-compatibility.mjs` for runtime-safe activation gating.

Sources: `apps/dsh-desktop/src/extensions/plugin-staging.mjs:1-100`, `runtime-package-policy.mjs:1-40`

---

## Upgrade Transaction

An **Upgrade Transaction** is the atomic procedure governing desktop installation upgrades:

- Backup of current profiles, plugins, runtime dependencies, and configuration occurs first.

- New installation overwrites or patches existing runtime packages and native components.

- On any failure, the transaction rolls back to the previous stable state to prevent data or runtime corruption.

- Managed through internal logic in installer lifecycle, with hooks in scripts like `scripts/package-win.mjs` and controlled by runtime startup code (`electron-app.mjs`).

Sources: `docs/upgrade-and-rollback.md`, `apps/dsh-desktop/src/electron-app.mjs:50-150`

---

## Asar Unpacked

**Asar unpacked** refers to files or directories deferred from the Electron application's ASAR archive for separate access.

- Used where direct native file access or dynamic loading is required, such as unpacked plugins or patched skins.

- The desktop packaging scripts produce asar archives with unpacked sections for node modules that must remain mutable (e.g., `node_modules` of plugins).

- Relevant in build and packaging (see `docs/3.1-build-package-verification.md` and Electron guidelines).

Sources: `docs/3.1-build-package-verification.md`, packaging scripts in `scripts/package-win.mjs`

---

## BAI (Baseline AI Interface)

**BAI** is a supplier of AI models unified in the desktop interface and model selection.

- The bai integration prioritizes real directories with `deepseek-flash` models as first-class providers.

- Supports browser authorization and token refresh via BAi user login flows with fallback.

- Managed via user profile model lists and exposed in desktop UI model pickers.

Sources: `README.md:107-115`, `apps/dsh-desktop/src/profile.mjs`

---

## Desktop Surfaces

**Desktop Surfaces** are distinct UI components or windows in the desktop application, such as main window, extension dock, notification popups, settings, or terminals.

- Registered and enumerated in `DESKTOP_SURFACES` from `desktop-contract.mjs`.

- `DesktopSurfaceRegistry` keeps track of open surfaces and manages their IPC and lifecycle.

- Each surface implements a contract (interface) as defined in `desktop-contract.mjs` to ensure consistent feature support with versioning.

Sources: `apps/dsh-desktop/src/desktop-contract.mjs:10-70`, `desktop-surfaces.mjs:1-50`

---

## Pipe Transport

**Pipe Transport** is an IPC mechanism used to communicate with the DSH runtime via local OS-level named pipes or Unix domain sockets rather than HTTP.

- Implemented in the `runtime-electron-transport.mjs` module.

- Supports higher throughput and secure end-to-end communication.

- Automatically selected by the runtime provider if supported.

Sources: `apps/dsh-desktop/src/runtime-electron-transport.mjs:1-80`

---

## Aggregate Bundle

An **Aggregate Bundle** is a combined web UI plugin bundle that merges multiple plugins into a single loadable payload for efficiency.

- The main Desktop UI bundle, `dsh-web-ui-all`, is an aggregate bundle.

- Constructed using Cordis tooling and managed to respect import boundaries, plugin compatibility, and patching via `cordis.patch.yml`.

- Found in `packages/dsh-web-ui-all` folder with feature baseline rules defined in `scripts/feature-baseline.json`.

Sources: `packages/dsh-web-ui-all/README.md`, `scripts/feature-baseline.json:5-60`

---

## Summary Diagram - Linking Core Terms to Code Entities

```mermaid
flowchart LR
  Desktop[DeepSeek Harness Desktop (apps/dsh-desktop)]
  DSHRuntime["DSH Runtime (runtime-controller.mjs)"]
  CordisLoader["Cordis Loader (@deepseek-ai/cordis)"]
  ProfileMgr["Profile Manager (profile.mjs)"]
  SkinCenter["Skin Center (packages/skins/skin-center)"]
  PluginMgr["Plugin Manager (extensions/plugins.mjs)"]
  RuntimeTransport["Pipe Transport (runtime-electron-transport.mjs)"]
  StagingMgr["Plugin Staging Manager"]
  BaselineMgr["Runtime Baseline (runtime-baseline.mjs)"]

  Desktop -->|manages| DSHRuntime
  Desktop -->|loads via patches| CordisLoader
  Desktop -->|manages| ProfileMgr
  ProfileMgr -->|controls settings| PluginMgr
  PluginMgr -->|uses| StagingMgr
  Desktop -->|hosts UI| SkinCenter
  DSHRuntime -->|IPC via| RuntimeTransport
  ProfileMgr -->|validates| BaselineMgr

  subgraph Repo Layout
    DSHRuntime
    CordisLoader
    ProfileMgr
    SkinCenter
    PluginMgr
    RuntimeTransport
    StagingMgr
    BaselineMgr
  end
```

Sources: Aggregates from all sections above.

---

# Term Map Table

| Term                  | Definition Summary                        | Key Files/Classes                                            |
|-----------------------|------------------------------------------|--------------------------------------------------------------|
| DSH Runtime           | AI runtime environment managed by desktop | `runtime-controller.mjs` (`DshRuntimeController`), runtime packages |
| Cordis                | Plugin/module loader framework for UI   | `package.json` (deps), `cordis.patch.yml`, Cordis runtime packages |
| Profile               | Desktop user and plugin configuration    | `profile.mjs`                                                |
| cordis.patch.yml      | YAML patch manifest for Cordis bundles   | `skin-switch.ts`, root patches                               |
| Skin Center           | UI skin management and preview system    | `packages/skins/skin-center/src/skin-switch.ts`, `try-on.ts`|
| Extension Dock        | Plugin and skill management UI and logic | `extensions/plugins.mjs`, `plugin-staging.mjs`               |
| Value Mode            | Cost/performance optimization AI mode    | `value-mode-telemetry.mjs`                                   |
| Managed Git           | Encapsulated git command execution       | `managed-git-runtime-service.mjs`, `git-service.ts`          |
| Runtime Baseline      | Verified DSH runtime package snapshot     | `runtime-baseline.mjs`                                       |
| Known-good evidence   | Integrity hashes and whitelist for runtime & plugins | `runtime-support/known-good.json`                            |
| Staging Manager       | Atomic plugin installation/uninstallation| `plugin-staging.mjs`                                         |
| Upgrade Transaction   | Atomic desktop upgrade with rollback      | `electron-app.mjs`, installer scripts                        |
| Asar Unpacked         | Files in Electron unpacked outside ASAR  | Packaging scripts                                            |
| BAI                   | AI model providers and login integration  | `profile.mjs`, UI bind points                                |
| Desktop Surfaces      | Distinct UI windows and panes           | `desktop-contract.mjs`, `desktop-surfaces.mjs`               |
| Pipe Transport        | Runtime IPC over OS pipes                  | `runtime-electron-transport.mjs`                             |
| Aggregate Bundle      | Combined Cordis plugin bundle              | `packages/dsh-web-ui-all`, `feature-baseline.json`          |

---

This page serves as a technical reference to bridge domain-specific terminology with relevant code artifacts and concepts, facilitating better understanding and navigation of the DeepSeek Harness Desktop codebase.

# End of Glossary page 8