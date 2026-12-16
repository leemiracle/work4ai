<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 1 Overview · fetched 2026-11-13 -->

# 1. Overview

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
- [docs/dsh-web-ui-banner.png](docs/dsh-web-ui-banner.png)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/feature-baseline.json](scripts/feature-baseline.json)
- [scripts/validate-website.mjs](scripts/validate-website.mjs)
- [scripts/validate-website.test.mjs](scripts/validate-website.test.mjs)
- [website/index.html](website/index.html)
- [website/llms.txt](website/llms.txt)
- [website/robots.txt](website/robots.txt)
- [website/sitemap.xml](website/sitemap.xml)

</details>



## Purpose and Scope

DeepSeek Harness Desktop (DSH Desktop) is a community-maintained, open-source Electron-based desktop client that wraps the official DeepSeek Harness (DSH) runtime with a comprehensive, integrated web-UI plugin and skin monorepo. It consolidates publicly released official DSH components—runtime, web UI, and desktop capability boundaries—into a cross-platform desktop application with Windows (x64), macOS (Apple Silicon arm64 Preview), and Linux (x64 Preview) support.

This application is **not** the official DeepSeek client but an independent, community-driven project to enable a full-featured AI programming workbench on desktop environments. It adds features like a plugin ecosystem, Skills management, task automation, Git and remote development support, multiple desktop skins, and usability enhancements not yet in the official product.

This overview page introduces the high-level architecture, how the Electron shell encapsulates the DSH runtime, the plugin and skin ecosystems, and the monorepo structure. Deep technical details, setup instructions, and inner workings are delegated to child wiki pages for clarity.

---

## What is DeepSeek Harness Desktop?

- **Community Electron Shell:** Acts as a native desktop container that supervises and interacts with the official DSH runtime process. This shell manages lifecycle, IPC channels, runtime transport layers (HTTP or pipe), and runtime supervision features like restart policies and repair mechanisms.

- **Complete dsh-web-ui Plugin Monorepo:** Bundles all web UI plugins and skins as modular cordis plugins for highly customizable user experiences. The desktop application integrates these plugins into dock panels, sidebars, and conversation surfaces, with plugin staging, compatibility admission, and extension IPC.

- **Cross-Platform Support:** Builds deployable installers and packages for Windows, macOS, and Linux, with platform-specific capabilities such as native menus, window state persistence, and tray icons.

- **Rich Feature Set:** Supports AI model collaboration (Agent Team), unified Skills catalog, task boards with automation, Git integration, SSH and remote development panels, image description tools, and AI-driven terminal emulation.

- **Privacy and Telemetry:** Provides anonymous usage analytics respecting user data, with telemetry clients separated from conversation and code contents, configurable in desktop settings.

- **Open Source & BSD-3-Clause License:** Encourages open contribution and community-driven development.

---

## High-Level Architecture

```mermaid
graph TB
  subgraph ElectronApp["Electron App (apps/dsh-desktop)"]
    direction TB
    mainProcess["Main Process"]
    renderer["Renderer Process"]
  end

  subgraph DSHRuntime["DeepSeek Harness Runtime (@deepseek-ai/dsh)"]
    runtimeCore["DSH Core Runtime"]
  end

  subgraph WebUI["Web UI Plugins (packages/dsh-web-ui-*)"]
    pluginManager["PluginManager"]
    dock["Extension Dock"]
    conversation["Conversation Surface"]
    skills["Skills & Plugin Discovery"]
  end

  subgraph SkinSystem["Skin Packages (packages/dsh-skins)"]
    skinManager["Skin Center & Skins"]
  end

  mainProcess -->|Launch & supervise| runtimeCore
  mainProcess -->|IPC & Protocol| renderer
  renderer -->|Uses| pluginManager
  pluginManager --> dock
  pluginManager --> conversation
  pluginManager --> skills
  renderer --> skinManager
```

- The **Electron app** in `apps/dsh-desktop` contains a main process that launches, monitors, and communicates with the official DSH runtime. It registers IPC handlers, manages windows, and handles system integrations.

- The **DSH runtime** is embedded as a separate process running the official DSH runtime `0.2.0-rc.2` with no modifications. It exposes APIs to the Electron shell over HTTP or IPC pipes.

- The **Web UI plugins** (under `packages/dsh-web-ui-*`) implement UI features such as conversation input/output, extension dock, skills management, Git panels, task boards, and remote web UI clients. They are integrated and coordinated by the PluginManager.

- The **Skin system** under `packages/dsh-skins` provides desktop themes and visual skins the user can switch between using the Skin Center. Skins are individual plugins with CSS modules and theming contracts.

---

## Repository Layout and Structure

The codebase is a pnpm workspace monorepo with multiple top-level directories:

- **apps/**: Contains Electron app targets, primarily `apps/dsh-desktop` which is the desktop shell application integrating the runtime and web UI. Also includes scripts for packaging, testing, and diagnostics.

- **packages/**: Contains shared libraries and plugin packages, organized by feature:

  - `dsh-web-ui-*` — Web UI plugin components such as plugin manager, skill explorer, aionui panels, task board, git graph, and remote UI support.
  
  - `dsh-skins` — Individual skin packages, each a standalone plugin conforming to the skin contract.
  
  - `dsh-pet` — Desktop pet and widget plugins.
  
  - `dsh-remote-web-ui` — Plugins for mobile and remote browser UI access.
  
  - `dsh-ssh`, `dsh-git-graph`, `dsh-task-board`, `dsh-tool-describe-image` and more — Specialized functionality plugins.

- **scripts/**: Build, test, verification, packaging, and capture scripts for automated workflows and CI.

- **shared/**: Shared code resources common across apps and packages, including utility libraries and type definitions.

- **vendor/**: Bundled third-party dependencies or patches needed for interoperability.

- **patches/**: Custom patches applied to some dependencies to maintain compatibility or fix security issues.

- **gallery/**: Static assets and manifests for the skin and plugin gallery and preview site.

- **docs/**: Documentation files, design notes, audit logs, launch plans, and architectural summaries.

- **website/**: Public-facing marketing website assets and SEO metadata.

---

## How the Pieces Fit Together

The desktop app in `apps/dsh-desktop` serves as the orchestrator: it launches the official DSH runtime, hosts a Chromium-based renderer process that loads the web UI plugins, and exposes native desktop APIs and windows.

The renderer process dynamically loads the plugin ecosystem from the `packages/dsh-web-ui-*` packages, enabling features like:

- Conversation input and AI response rendering

- Extension dock with plugin management and plugin lifecycle events

- Skills explorer and skill insertion UX

- Git graph visualization and SCM workflows integration

- Task boards and automation job schedulers

- Remote web UI and mobile client pairings

Meanwhile, the Skin Center system (contained inside skin packages within `packages/dsh-skins`) provides a consistent theming and styling mechanism for both UI and skin assets, which the renderer applies dynamically.

The entire monorepo landscape supports synchronous development workflows with pnpm workspaces, shared versioning, code reuse patterns, and transitional states like runtime baselines and plugin staging to ensure stability and integrity.

---

## Child Pages and Further Reading

This page is a high-level overview. For detailed information on specific areas, consult the child pages:

- **[Getting Started & Development Workflow](#1.1)**  
  Learn about monorepo setup with pnpm workspaces, development scripts (`dev`, `test`, `pack`), AGENTS.md conventions, and contribution guidelines including PR review tooling.

- **[Repository Layout & Shared Code](#1.2)**  
  Explore in detail the folder layout (`apps/`, `packages/`, `scripts/`, etc.), shared code usage, and how `sync-shared` and patches maintain consistency across packages.

- **Other child pages** (2 through 8) cover the detailed Electron shell architecture, runtime lifecycle, UI surfaces, extension dock, telemetry, packaging, plugin authoring, skins, website documentation, testing, and glossary.

---

## Summary

DeepSeek Harness Desktop is a community-driven desktop AI development client that integrates the official DeepSeek runtime and web UI plugins under a native Electron shell. It offers a polished cross-platform desktop experience with advanced features such as model collaboration, skills and plugin management, task automation, skinning, and remote access.

The monorepo structure organizes the core shell (`apps/dsh-desktop`), a rich ecosystem of web UI plugins (`packages/dsh-web-ui-*`), and skin packages (`packages/dsh-skins`) for modular development and deployment.

Together these components create a full-featured, extensible AI programming workbench that balances usability, native desktop capabilities, open community development, and alignment with official DSH runtime releases.

For more details on getting started and repo structure, see [Getting Started & Development Workflow](#1.1) and [Repository Layout & Shared Code](#1.2).

---

## Detailed Code Entity Mapping Diagrams

### Diagram 1: From "Natural Language Space" to "Code Entities" - Main Desktop Application Concept

```mermaid
graph TD
  A["DeepSeek Harness Desktop (Native App)"] --> B["Electron Main Process"]
  B --> C["DSH Runtime Manager"]
  B --> D["IPC Handlers"]
  B --> E["Window / UI Lifecycle"]
  D --> F["Renderer Process (Web UI)"]
  F --> G["PluginManager (src/extensions/plugins.mjs)"]
  G --> H["Web UI Plugins (packages/dsh-web-ui-*)"]
  F --> I["Skin Center (packages/dsh-skins)"]
  B -.launches & supervises.-> J["Official DSH Runtime Process"]
```

- **Electron Main Process** implemented in `apps/dsh-desktop/src/electron-app.mjs`.  
- **DSH Runtime Manager** involves classes like `DshRuntimeController` in `src/runtime-controller.mjs`.  
- **IPC Handlers** and registrations done in `src/ipc.mjs`.  
- **PluginManager** logic in `src/extensions/plugins.mjs`.  
- **Web UI Plugins** are individual packages under `packages/dsh-web-ui-*`.  
- **Skin Center** is managed via individual skin packages under `packages/dsh-skins`.  
- **DSH Runtime** process is standard official runtime (`@deepseek-ai/dsh@0.2.0-rc.2`) managed as a child process.

---

### Diagram 2: Runtime Transport and Profiles

```mermaid
graph LR
  R["Renderer Process"] -.IPC via-> T["Runtime Transport Layer"]
  T --> RP["DshRuntimeController (runtime-controller.mjs)"]
  RP --> RT["Run official DSH Runtime Process"]
  RP --> P["Desktop Profile (src/profile.mjs)"]
  P --> BG["Known Good Evidence (runtime-support/known-good.json)"]
  P --> SB["Supported Runtimes (runtime-support/supported-runtimes.json)"]
  RP --> VGV["Runtime Graph Validator (runtime-graph-validator.mjs)"]
  RP --> RIA["Runtime Integrity Audit (runtime-integrity-audit.mjs)"]
```

- `DshRuntimeController` handles runtime process launching and IPC transport.  
- Profiles manage runtime versions and plugin states, defined in `src/profile.mjs`.  
- Known good runtime package versions watched in JSON baseline files.  
- Validators and audits enforce trusted dependency graphs and runtime integrity.

---

## Sources

- [README.md:1-215]()
- [README.en.md:1-90]()
- [apps/dsh-desktop/package.json:1-119]()
- [apps/dsh-desktop/src/electron-app.mjs:1-144]()
- [docs/launch/release-notes.md:1-78]()
- [scripts/feature-baseline.json:1-187]()
- [package.json:1-60]()

---

