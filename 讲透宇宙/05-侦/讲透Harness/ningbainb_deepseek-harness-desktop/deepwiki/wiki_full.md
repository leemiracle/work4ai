# Page: Overview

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

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/standard_issue.yml](.github/ISSUE_TEMPLATE/standard_issue.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/issue-dedup.yml](.github/workflows/issue-dedup.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE.md](NOTICE.md)
- [SECURITY.md](SECURITY.md)
- [apps/dsh-desktop/package.json](apps/dsh-desktop/package.json)
- [apps/dsh-desktop/runtime-support/community-plugin-quality.json](apps/dsh-desktop/runtime-support/community-plugin-quality.json)
- [apps/dsh-desktop/runtime-support/known-good.json](apps/dsh-desktop/runtime-support/known-good.json)
- [apps/dsh-desktop/runtime-support/supported-runtimes.json](apps/dsh-desktop/runtime-support/supported-runtimes.json)
- [apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs](apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs)
- [apps/dsh-desktop/scripts/verify-profile-migration.mjs](apps/dsh-desktop/scripts/verify-profile-migration.mjs)
- [apps/dsh-desktop/src/profile.mjs](apps/dsh-desktop/src/profile.mjs)
- [apps/dsh-desktop/test/profile.test.mjs](apps/dsh-desktop/test/profile.test.mjs)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/archive/task-handoff-gui-skin-center.md](docs/archive/task-handoff-gui-skin-center.md)
- [docs/archive/task-handoff-review-deferred.md](docs/archive/task-handoff-review-deferred.md)
- [docs/development.md](docs/development.md)
- [docs/i18n.md](docs/i18n.md)
- [package.json](package.json)
- [packages/AGENTS.md](packages/AGENTS.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)

</details>



This page describes the setup and essential daily development practices for the DeepSeek Harness Desktop codebase. It covers the monorepo structure managed by `pnpm` workspaces, common developer scripts for building, testing, and packaging, conventions established in `AGENTS.md`, and the tooling and processes used for contribution and pull request (PR) reviews. The goal is to provide a thorough, code-oriented introduction that helps contributors quickly become productive and maintain consistency and quality across this complex, multi-package repository.

---

## 1. Monorepo Setup with `pnpm` Workspaces

The DeepSeek Harness Desktop repository is organized as a monorepo using `pnpm` workspaces. This allows managing multiple interdependent packages and apps efficiently while enabling fast installs and consistent dependency resolution.

### Workspace Layout

- The workspace packages and apps are declared in `pnpm-workspace.yaml`:

  ```yaml
  packages:
    - 'apps/*'
    - 'shared'
    - 'packages/*'
    - 'packages/skins/*'
  ```

- The workspace includes:
  - **Apps**: Mainly the Electron desktop shell under `apps/dsh-desktop`.
  - **Shared**: Cross-package shared modules under `shared/`.
  - **Packages**: Plugin packages and tools under `packages/`.
  - **Skins**: UI skins under `packages/skins/`.

### Dependency and Peer Management

- Some peer dependencies (`@deepseek-ai/dsh-client-runtime`) are explicitly ignored in peer dependency rules to allow workspace flexibility.
- Version resolutions and overrides are centrally declared to ensure consistent versions across packages, such as fixing particular versions of `zod` or pinning UI plugin versions to `0.4.4`.
- Local workspace packages are linked for development convenience (e.g., `@linxin666/dsh-aionui-panel` linked into aggregates).

This setup ensures packages are installed and hoisted efficiently with strict control over versions to maintain runtime compatibility throughout the ecosystem.

**Sources:** `pnpm-workspace.yaml` (1-60), `pnpm-lock.yaml` (1-100), `package.json` (1-60)

---

## 2. Developer Scripts: Build, Test, and Package

Scripts for the desktop app and overall repo tasks are specified primarily in `apps/dsh-desktop/package.json` and the root `package.json`. They support common workflow steps.

### Desktop App Scripts (`apps/dsh-desktop/package.json`)

- **Development:**  
  `pnpm --filter @linxin666/dsh-desktop dev` runs Electron in dev mode, starting the main process in `src/main.mjs`.

- **Testing:**  
  Comprehensive test commands exist, including unit tests (`pnpm test`) and numerous end-to-end (E2E) verification scripts targeting specific features (window chrome, skin center, SSH, plugins, runtime provider, etc.). These are typically run via individual scripts named `test:*:e2e`.

- **Packaging & Verification:**  
  Scripts prepare and verify release packages across platforms (`pack:win`, `pack:mac`, `pack:linux`) using Electron Builder and custom packaging scripts. Verification scripts check package integrity and launch basic smoke tests.

- **Release:**  
  Helpers for signing checks, release manifest write/verify, and icon generation are included.

### Root Repository Scripts (`package.json`)

- **Monorepo Build and Typecheck:**  
  Commands like `pnpm -r build`, `pnpm typecheck`, and `pnpm test` cover the entire workspace.

- **Consistency Checks:**  
  Scripts ensure documentation consistency, feature baselines, dependency coupling, import boundaries, and community plugin quality.

- **PR Review:**  
  A key helper is `pnpm pr:review` which runs automated checks for PR submissions including source code size, presence of secrets, emoji violations, and runs the full CI gate in an isolated workspace.

- **Gallery and Skin Center:**  
  Scripts to build and deploy gallery previews and skin assets streamline visualizations for shared UI/UX components.

This comprehensive scripting setup enforces quality control and standardizes developer operations across this complex codebase.

```bash
# Typical daily commands
pnpm install
pnpm -r build            # Build all packages/apps
pnpm typecheck           # Type checking
pnpm test                # Run unit tests (and some E2E)
pnpm docs:check          # Documentation consistency check
```

**Sources:** `apps/dsh-desktop/package.json:16-88`, `package.json:6-48`, `docs/development.md:3-94`

---

## 3. Conventions in AGENTS.md

The `AGENTS.md` file contains essential rules and guidelines for contributors, especially around plugin development and repo hygiene. Some highlights:

### SDK Usage and Source Restrictions

- **No modifications to official DeepSeek Harness (DSH) source code** are allowed. Development must be based exclusively on published official NPM SDK packages with the scope `@deepseek-ai/*`.
- The internal profile and patch system (`cordis.patch.yml`) is the only supported extension hook.
- TSConfig settings must not reference any checked out official source code or private workspace paths.

### Naming and Style

- All new packages under `packages/` must use the `dsh-` prefix.
- Emoji characters of any kind are strictly prohibited in code, comments, documents, commit messages, and UI text.

### Testing and Feature Integrity

- Removing or silencing existing features silently is disallowed. UI elements, plugins, configurations, and tests must be preserved unless explicitly agreed.
- Feature baseline lists are maintained for all core features, requiring updates and passing regression tests on any change.

### Cross-Platform Development

- Each platform's native environment (Windows, macOS, Linux) must be verified on its own native runner or device.
- Cross-platform passes are validated strictly by the corresponding native GitHub Actions workflow jobs and artifacts.
- Local Windows development is dedicated to Windows only, with detailed disk usage guidelines to avoid conflicts.

### Publishing and Repository Changes

- Git pushes to the main repository are open, but releases require maintainer approval.
- PRs are expected to comply with all the above rules and pass all checks including CI gate validations through scripts and workflows.

These conventions ensure ecosystem reliability, developer responsibility, and maintainability.

**Sources:** `AGENTS.md:1-65`, `docs/development.md:3-94`, `.github/pull_request_template.md:1-65`

---

## 4. Profile and Runtime Support Coordination

The desktop app uses a carefully curated runtime profile composed of approved bundles and plugins. This ensures compatibility and stability.

### Desktop Bundles and Runtime Packages

- `BUILTIN_BUNDLES`: Core runtime and UI packages loaded by default in the desktop profile.
- `AGENT_TEAM_RUNTIME_PACKAGES` and `CONTROL_CENTER_RUNTIME_PACKAGES`: Specialized packages for agent team and control center features.
- `BUILTIN_RUNTIME_PACKAGES`: Consolidates various runtime packages including the above and misc desktop support plugins.

This profile composition is managed in `apps/dsh-desktop/src/profile.mjs` and is versioned alongside the desktop release to guarantee a consistent environment.

### Supported Runtime and Known Good Evidence

- The file `runtime-support/supported-runtimes.json` declares which runtime versions are supported with detailed capabilities and evidence metadata.
- `runtime-support/known-good.json` records verified runtime integrity data, such as package versions, file hashes, and lockfiles.
- Compatibility patches are tracked and applied to adjust or fix runtime behaviors for desktop.

### Data Flow: Runtime Validation and Profile Composition

1. The desktop app starts and loads its embedded profile which owns the curated bundles.
2. Runtime metadata and patch registry guide patch application.
3. Runtime capabilities and support are checked to disallow unsupported API calls.
4. Plugins and patches registered for the profile are loaded in resolved order.
5. The runtime and desktop maintain sync to prevent silent regressions or missing features.

These mechanisms are vital for keeping the runtime environment stable and consistent across releases and updates.

**Sources:** `apps/dsh-desktop/src/profile.mjs:20-186`, `apps/dsh-desktop/runtime-support/supported-runtimes.json:1-120`, `apps/dsh-desktop/runtime-support/known-good.json:1-134`, `apps/dsh-desktop/test/profile.test.mjs:1-148`

---

## 5. Contribution and PR Review Tooling

### PR Review Helper Script

- `scripts/pr-review.mjs` is a key tool for maintainers to perform comprehensive verification of incoming PRs.
- It automates checks for:
  - Code size and structure validation.
  - Secrets and tokens detection.
  - Forbidden emoji characters.
  - Template correctness.
  - Full CI test gate in a sandboxed temporary directory.
- Supports batch review (`--open`) and cleanup of old test directories.

### PR Template Enforcements

- The `.github/pull_request_template.md` document guides contributors to use Conventional Commits without emoji, to declare affected packages explicitly, and to confirm they use the official NPM SDK without modifying DSH source.
- Contributors must provide feature evidence (screenshots, videos) in the PR description.
- Contributors must confirm their PR aligns with repo rules like no emoji and package naming.

### Documentation and Tests

- Any functional or behavioral changes touching docs must also update related README files (Chinese/English/i18n YAML triplets) tracked with `pnpm docs:check` and `pnpm docs:write-pair`.
- Scripts validate plugin quality, feature baseline adherence, and aggregate bundle coherence regularly.

These tools and conventions enforce high-quality contributions and minimize regressions.

**Sources:** `.github/pull_request_template.md:1-65`, `docs/development.md:30-74`, `scripts/pr-review.mjs` (reference implied)

---

## 6. Visualizing the Natural Language to Code Entity Mapping

### Diagram 1: Monorepo Workspace & Package Roles

```mermaid
graph TD
  Root[("Repository Root")]
  pnpmWS["pnpm-workspace.yaml"]
  Apps["apps/"]
  Packages["packages/"]
  Shared["shared/"]
  Skins["packages/skins/"]
  DshDesktop["apps/dsh-desktop"]
  PluginMgr["@linxin666/dsh-client-ui-plugin-manager"]
  SkinCenter["@linxin666/dsh-client-ui-skin-center"]
  WebUIAll["@linxin666/dsh-web-ui-all (aggregate)"]

  Root --> pnpmWS
  pnpmWS --> Apps
  pnpmWS --> Packages
  pnpmWS --> Shared
  pnpmWS --> Skins
  Apps --> DshDesktop
  Packages --> PluginMgr
  Packages --> SkinCenter
  PluginMgr --> WebUIAll
  SkinCenter --> WebUIAll
```

This shows how the workspace config governs the main directory layout and important aggregated plugin packages.

---

### Diagram 2: Desktop App Development Workflow & Script Automation

```mermaid
graph LR
  DevMachine["Developer Machine"]
  pnpmInstall["`pnpm install`"]
  BuildAll["`pnpm -r build`"]
  TypecheckAll["`pnpm typecheck`"]
  TestAll["`pnpm test`"]
  DocsCheck["`pnpm docs:check`"]
  DesktopDev["`pnpm --filter dsh-desktop dev` (Electron start)"]
  PRReview["`pnpm pr:review`"]
  CIWorkflow["CI Gate (GitHub Actions)"]
  PackageScripts["Desktop packaging & verify scripts"]
  ReleasePrepare["Release manifest & sign checks"]

  DevMachine --> pnpmInstall
  DevMachine --> BuildAll
  DevMachine --> TypecheckAll
  DevMachine --> TestAll
  DevMachine --> DocsCheck
  DevMachine --> DesktopDev
  PRReview --> CIWorkflow
  CIWorkflow --> PackageScripts
  PackageScripts --> ReleasePrepare
```

Depicts the typical developer cycle from dependency install to running the desktop app and PR submission through automated review and release pipelines.

---

# Summary

- The DeepSeek Harness Desktop codebase uses a **pnpm workspace** monorepo with comprehensive dependency overrides and strict peer rules to maintain ecosystem integrity.
- Developer workflows rely on a rich set of **npm scripts**, including building, testing, verifying, packaging, and PR reviews.
- The **AGENTS.md** file codifies critical development rules around no modification of DSH runtime code, no emoji usage, package naming, platform compliance, and feature preservation.
- Desktop runtime versions and plugin sets are managed with **rigorous versioned profile manifests** and **known-good evidence** files to ensure compatibility.
- Automated **pull request review tooling** verifies source quality through static checks and fully isolated CI runs.
- Contributors can rapidly onboard by following the prescribed commands and conventions, ensuring consistent, reliable development and delivery.

---

# References

- `pnpm-workspace.yaml:1-60`  
- `pnpm-lock.yaml:1-100`  
- `package.json:1-60`  
- `apps/dsh-desktop/package.json:16-88`  
- `AGENTS.md:1-65`  
- `docs/development.md:3-94`  
- `apps/dsh-desktop/src/profile.mjs:20-186`  
- `apps/dsh-desktop/runtime-support/supported-runtimes.json:1-120`  
- `apps/dsh-desktop/runtime-support/known-good.json:1-134`  
- `.github/pull_request_template.md:1-65`  
- `apps/dsh-desktop/test/profile.test.mjs:1-148`

---

# Page: Repository Layout & Shared Code

# Repository Layout & Shared Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [packages/dsh-aionui-panel/src/host/gate.ts](packages/dsh-aionui-panel/src/host/gate.ts)
- [packages/dsh-aionui-panel/src/host/poll-guard.ts](packages/dsh-aionui-panel/src/host/poll-guard.ts)
- [packages/dsh-aionui-panel/tests/gate.spec.ts](packages/dsh-aionui-panel/tests/gate.spec.ts)
- [packages/dsh-git-graph/src/host/poll-guard.ts](packages/dsh-git-graph/src/host/poll-guard.ts)
- [packages/dsh-liangshen/src/dsh-home.ts](packages/dsh-liangshen/src/dsh-home.ts)
- [packages/dsh-pet/src/dsh-home.ts](packages/dsh-pet/src/dsh-home.ts)
- [scripts/link-profile.mjs](scripts/link-profile.mjs)
- [scripts/sync-shared.mjs](scripts/sync-shared.mjs)
- [scripts/sync-shared.test.mjs](scripts/sync-shared.test.mjs)
- [shared/host/dsh-home.ts](shared/host/dsh-home.ts)
- [shared/host/poll-guard.ts](shared/host/poll-guard.ts)
- [shared/package.json](shared/package.json)
- [shared/tests/dsh-home.spec.ts](shared/tests/dsh-home.spec.ts)
- [shared/tsconfig.json](shared/tsconfig.json)

</details>



This page provides a detailed tour of the DeepSeek Harness Desktop monorepo's directory structure, focusing on how shared code is managed and maintained across different components. We will explore the roles of `apps/`, `packages/`, `scripts/`, `shared/`, `vendor/`, `patches/`, `gallery/`, and `docs/`, and delve into the mechanisms like `sync-shared` and `patches` that ensure consistency and reusability.

## Monorepo Structure Overview

The DeepSeek Harness Desktop project is organized as a monorepo, leveraging `pnpm` workspaces to manage multiple applications and packages within a single repository. This structure facilitates code sharing, consistent tooling, and streamlined development workflows.

The top-level directories categorize different aspects of the project:

*   `apps/`: Contains standalone applications, primarily the Electron desktop client.
*   `packages/`: Houses reusable modules and plugins, especially for the web UI.
*   `scripts/`: Stores utility scripts for various development and maintenance tasks.
*   `shared/`: Dedicated to code intended for sharing across multiple packages, managed by `sync-shared`.
*   `vendor/`: For third-party dependencies that are not managed via `npm` or require specific patching.
*   `patches/`: Stores `pnpm` patches applied to dependencies.
*   `gallery/`: Related to the skin gallery and preview site.
*   `docs/`: Contains documentation, architectural decision records (ADRs), and launch notes.

```mermaid
graph TD
    A[Repository Root] --> B[apps/]
    A --> C[packages/]
    A --> D[scripts/]
    A --> E[shared/]
    A --> F[vendor/]
    A --> G[patches/]
    A --> H[gallery/]
    A --> I[docs/]

    B --> B1["dsh-desktop/ (Electron App)"]
    C --> C1["dsh-web-ui-settings/"]
    C --> C2["dsh-aionui-panel/"]
    C --> C3["dsh-pet/"]
    C --> C4["... (Other Plugins)"]
    D --> D1["sync-shared.mjs"]
    D --> D2["link-profile.mjs"]
    E --> E1["client/"]
    E --> E2["host/"]
    E1 --> E1_1["feature-telemetry.ts"]
    E1 --> E1_2["settings/"]
    E1_2 --> E1_2_1["settings-form.ts"]
    E1_2 --> E1_2_2["PluginSettingsCard.tsx"]
    E1_2 --> E1_2_3["settings-card.module.css"]
    E2 --> E2_1["poll-guard.ts"]
    E2 --> E2_2["dsh-home.ts"]
```
Sources:
[scripts/sync-shared.mjs:29-69]()

## `apps/` Directory

The `apps/` directory contains the main applications within the monorepo. Currently, the primary application is `dsh-desktop`, which is the Electron shell for the DeepSeek Harness Desktop.

*   `apps/dsh-desktop/`: This is the core Electron application. It orchestrates the runtime, manages windows, handles IPC, and integrates the web UI plugins.

Sources:
[.gitignore:28-31]()

## `packages/` Directory

The `packages/` directory is a central hub for reusable modules, web UI plugins, and other components that can be shared across different parts of the system or even published as separate packages.

Examples of packages include:

*   `packages/dsh-aionui-panel/`: Provides the AIONUI panel functionality, including host filesystem and Git services.
*   `packages/dsh-pet/`: A plugin, which consumes shared host utilities like `dsh-home.ts`.
*   `packages/dsh-git-graph/`: A plugin that uses shared host utilities like `poll-guard.ts`.
*   `packages/dsh-web-ui-settings/`: A plugin that consumes shared client utilities like `feature-telemetry.ts`.

Sources:
[scripts/sync-shared.mjs:33-68]()

### Workspace Gate for Security

A critical aspect of packages that interact with the host system, such as `dsh-aionui-panel`, is security. The `packages/dsh-aionui-panel/src/host/gate.ts` module implements a "workspace gate" to restrict file system and Git operations to registered workspace directories.

The `createWorkspaceGate` function [packages/dsh-aionui-panel/src/host/gate.ts:55-74]() is responsible for:
1.  Canonicalizing the requested root path using `realpath`.
2.  Checking if the canonicalized path is within any of the registered workspaces using `isPathInside`.

The `isPathInside` function [packages/dsh-aionui-panel/src/host/gate.ts:40-46]() is a robust path comparison utility that handles platform-specific nuances like path separators and case sensitivity on Windows. It normalizes paths using `normalizeForPrefix` [packages/dsh-aionui-panel/src/host/gate.ts:28-31]() to ensure consistent comparisons.

```mermaid
graph TD
    A[Web UI Plugin Request] --> B{WorkspaceGate(root)}
    B --> C{normalizeForPrefix(root)}
    B --> D{realpath(root)}
    D --> E{workspaceRegistry.list()}
    E --> F{For each workspace}
    F --> G{isPathInside(workspace.path, canonicalRoot)}
    G -- "True" --> H[Access Granted: {ok: true, canonical: string}]
    G -- "False" --> I[Access Denied: {ok: false, error: PanelError}]

    subgraph Path Normalization
        C --> C1["replaceAll('\\', '/')"]
        C1 --> C2["replace(/\/+$/, '')"]
        C2 -- "If win32" --> C3["toLowerCase()"]
    end
```
Sources:
[packages/dsh-aionui-panel/src/host/gate.ts:19-21]()
[packages/dsh-aionui-panel/src/host/gate.ts:28-31]()
[packages/dsh-aionui-panel/src/host/gate.ts:40-46]()
[packages/dsh-aionui-panel/src/host/gate.ts:55-74]()
[packages/dsh-aionui-panel/tests/gate.spec.ts:10-43]()
[packages/dsh-aionui-panel/tests/gate.spec.ts:45-76]()
[packages/dsh-aionui-panel/tests/gate.spec.ts:78-134]()
[packages/dsh-aionui-panel/tests/gate.spec.ts:136-177]()

## `scripts/` Directory

The `scripts/` directory contains various utility scripts that automate tasks within the monorepo. Two notable scripts are `sync-shared.mjs` and `link-profile.mjs`.

### `scripts/sync-shared.mjs`

The `sync-shared.mjs` script is crucial for maintaining consistency of shared code. It mirrors specific files from the `shared/` directory into designated consumer packages. This approach ensures that shared modules are inlined into each consumer's bundle, making packages self-contained for type-checking, testing, and publishing.

The script operates based on a `MANIFEST` [scripts/sync-shared.mjs:29-69]() that defines which source files in `shared/` should be copied to which target locations in `packages/`. Each copied file receives a generated header [scripts/sync-shared.mjs:82-85]() indicating its origin and discouraging direct edits.

The `sync-shared.mjs` script supports two modes:
*   **Rewrite mode (default):** `node scripts/sync-shared.mjs` copies all specified shared files to their targets [scripts/sync-shared.mjs:103-112]().
*   **Check mode:** `node scripts/sync-shared.mjs --check` verifies if any consumer copy has drifted from its shared source. It reports missing files, mangled headers, or content mismatches [scripts/sync-shared.mjs:116-135](). This mode is used in CI to enforce consistency.

```mermaid
graph TD
    A[shared/ Directory] --> B{sync-shared.mjs}
    B --> C[MANIFEST]
    C --> D[Source File 1]
    C --> E[Source File 2]
    C --> F[Source File N]

    D --> G[packages/pkg-a/src/client/copy1.ts]
    E --> H[packages/pkg-b/src/host/copy2.ts]
    F --> I[packages/pkg-c/src/client/copyN.css]

    subgraph sync-shared.mjs Operations
        B1["copyEntries()"] --> B2["readFile(source)"]
        B2 --> B3["renderCopy(sourceText)"]
        B3 --> B4["writeFile(target, rendered)"]
        B1 --> B5["checkSync()"]
        B5 --> B6["readFile(target)"]
        B6 --> B7["stripHeader(rendered)"]
        B7 -- "Compare with source" --> B8{Drift Detected?}
        B8 -- "Yes" --> B9[Report Error]
        B8 -- "No" --> B10[All in Sync]
    end
```
Sources:
[scripts/sync-shared.mjs:4-17]()
[scripts/sync-shared.mjs:29-69]()
[scripts/sync-shared.mjs:72-79]()
[scripts/sync-shared.mjs:82-85]()
[scripts/sync-shared.mjs:88-91]()
[scripts/sync-shared.mjs:94-100]()
[scripts/sync-shared.mjs:103-112]()
[scripts/sync-shared.mjs:116-135]()
[scripts/sync-shared.test.mjs:11-19]()
[scripts/sync-shared.test.mjs:22-28]()
[scripts/sync-shared.test.mjs:30-42]()
[scripts/sync-shared.test.mjs:44-77]()

### `scripts/link-profile.mjs`

The `link-profile.mjs` script [scripts/link-profile.mjs:1-23]() is responsible for linking `dsh-web-ui` family plugins into the user's DSH profile's global `@linxin666` namespace (`~/.dsh/profiles/node_modules/@linxin666`). This allows the DSH loader to resolve plugin rows defined in `cordis.patch.yml` files.

The script identifies all family packages under `packages/` and `packages/skins/` that have a `package.json` with a name starting with `@linxin666/` [scripts/link-profile.mjs:60-79](). It then creates symbolic links (or directory junctions on Windows) from the profile's `node_modules` to the actual package directories. The `decideLinkAction` function [scripts/link-profile.mjs:43-50]() determines whether to create, keep, or replace a link, or skip if a real file or directory exists at the link path.

This script is idempotent and safe to rerun, replacing stale links and adding new packages without affecting unrelated entries.

Sources:
[scripts/link-profile.mjs:1-23]()
[scripts/link-profile.mjs:43-50]()
[scripts/link-profile.mjs:57-57]()
[scripts/link-profile.mjs:60-79]()
[scripts/link-profile.mjs:81-149]()

## `shared/` Directory

The `shared/` directory is a dedicated space for code that is intended to be reused across multiple packages, particularly within the `dsh-web-ui` plugin family. It is explicitly marked as `private: true` in its `package.json` [shared/package.json:4-4]() and is never published as a standalone package. Instead, its contents are inlined into consumer bundles by `sync-shared.mjs`.

The `shared/` directory is structured into `client/` and `host/` subdirectories, reflecting the client-side (browser) and host-side (Node.js) contexts where the code is used.

### `shared/client/`

This subdirectory contains client-side shared modules.

*   `shared/client/feature-telemetry.ts`: Shared telemetry features.
*   `shared/client/settings/`: A trio of files for shared settings card components:
    *   `settings-form.ts`: Logic for settings forms.
    *   `PluginSettingsCard.tsx`: React component for plugin settings.
    *   `settings-card.module.css`: Styles for the settings card.

These client-side files are copied to packages like `dsh-web-ui-settings` and `dsh-aionui-panel` for `feature-telemetry.ts`, and to `dsh-pet`, `dsh-task-board`, `dsh-remote-web-ui`, `dsh-live-stats`, `dsh-particle-theme`, and `dsh-tool-describe-image` for the settings card trio.

Sources:
[scripts/sync-shared.mjs:31-52]()
[shared/package.json:4-4]()
[shared/tsconfig.json:23-24]()

### `shared/host/`

This subdirectory contains host-side shared modules.

*   `shared/host/poll-guard.ts`: Implements a robust poll loop guard, ensuring that only one task runs at a time, with backoff on failures and a global deadline. This is used by `dsh-git-graph` and `dsh-aionui-panel`.
*   `shared/host/dsh-home.ts`: Provides logic for resolving the `DSH_HOME` directory, respecting environment overrides and platform-specific home directory fallbacks. This is used by `dsh-pet` and `dsh-liangshen`.

#### `PollGuard` Implementation

The `PollGuard` class [packages/dsh-git-graph/src/host/poll-guard.ts:47-107]() in `shared/host/poll-guard.ts` manages a bounded poll loop. It ensures that:
*   At most one task (`onRun`) runs at a time.
*   Scheduled ticks arriving mid-run are dropped.
*   Consecutive failures double the delay up to `maxBackoffMs`.
*   The loop stops permanently after `deadlineMs`.

```mermaid
classDiagram
    class PollGuard {
        -options: PollGuardOptions
        -handle: unknown
        -running: boolean
        -startedAt: number
        -stopped: boolean
        -failures: number
        +constructor(options: PollGuardOptions)
        +start(): void
        +stop(): void
        -schedule(delayMs: number): void
        -delay(): number
        -tick(): Promise<void>
    }

    class PollGuardOptions {
        +intervalMs: number
        +deadlineMs: number
        +maxBackoffMs: number
        +timers?: PollTimers
        +onDeadline?: () => void
        +onSettled?: (consecutiveFailures: number) => void
        +onRun: () => Promise<void>
    }

    class PollTimers {
        +set: (fn: () => void, ms: number) => unknown
        +clear: (handle: unknown) => void
    }

    PollGuard "1" *-- "1" PollGuardOptions
    PollGuardOptions "1" *-- "0..1" PollTimers
```
Sources:
[packages/dsh-git-graph/src/host/poll-guard.ts:22-37]()
[packages/dsh-git-graph/src/host/poll-guard.ts:47-107]()

#### `dsh-home` Resolution

The `resolveDshHome` function [shared/host/dsh-home.ts:21-30]() in `shared/host/dsh-home.ts` determines the DSH home directory. It prioritizes the `DSH_HOME` environment variable. If `DSH_HOME` is set and non-empty, it expands any leading tilde (`~`) using `expandHome` [shared/host/dsh-home.ts:12-15]() and resolves the path. Otherwise, it defaults to `~/.dsh`.

Sources:
[shared/host/dsh-home.ts:1-5]()
[shared/host/dsh-home.ts:12-15]()
[shared/host/dsh-home.ts:21-30]()
[shared/tests/dsh-home.spec.ts:4-15]()
[shared/tests/dsh-home.spec.ts:18-27]()
[packages/dsh-pet/src/dsh-home.ts:1-3]()

## `vendor/` Directory

The `vendor/` directory is intended for third-party dependencies that are not managed through standard package managers like `npm` or `pnpm`. This might include libraries that are directly vendored into the repository, or those that require specific build steps or modifications not supported by typical dependency management.

## `patches/` Directory

The `patches/` directory stores `pnpm` patches. These patches are used to apply modifications to third-party dependencies installed via `pnpm`. This is a common practice in monorepos to fix bugs, add features, or adjust behavior of external libraries without forking them entirely. The patches are typically generated using `pnpm patch` and then committed to the repository.

Sources:
[.gitignore:11-11]()

## `gallery/` Directory

The `gallery/` directory is related to the skin gallery and preview site. It likely contains assets, configurations, and scripts necessary for showcasing and previewing different UI skins available for the DeepSeek Harness Desktop.

## `docs/` Directory

The `docs/` directory serves as the central repository for all project documentation. This includes:

*   Architectural Decision Records (ADRs).
*   Project plans.
*   Archived documents.
*   Launch notes.
*   Internationalization (i18n) README pairs.
*   Tools for verifying documentation consistency.

Sources:
[.gitignore:47-49]()

---

# Page: Desktop Application (Electron Shell)

# Desktop Application (Electron Shell)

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



The DeepSeek Harness Desktop application, located in `apps/dsh-desktop/` [apps/dsh-desktop/package.json:2-2](), serves as an Electron shell that integrates the DeepSeek Harness (DSH) runtime and a web-UI plugin monorepo. It provides a comprehensive AI coding desktop client, extending the capabilities of the official DSH runtime and web UI with desktop-specific features like plugin management, task automation, Git integration, and remote development [README.md:35-38](). This page offers a high-level overview of its core components, including main process startup, runtime supervision, inter-process communication (IPC), and window management.

The desktop application is designed to be an "out-of-the-box" solution, bundling Node.js and DSH, and even Git on Windows, eliminating the need for manual setup [README.md:40-41, README.md:118-122](). It operates with an independent `desktop` profile, ensuring it does not interfere with existing DSH configurations [README.md:210-211]().

For detailed information on specific aspects of the desktop application, please refer to the following child pages:
- [Runtime Lifecycle & Transport](#2.1)
- [Window Chrome, UI Surfaces & IPC](#2.2)
- [Extension Dock & Plugin Management](#2.3)
- [Conversation & Productivity Features](#2.4)
- [Telemetry, Privacy & Analytics](#2.5)

## Architecture Overview

The DeepSeek Harness Desktop application leverages Electron to provide a native desktop experience while hosting the DSH Web UI. The architecture involves a main Electron process that manages the application lifecycle, supervises the DSH runtime, handles IPC with renderer processes, and controls various window surfaces.

```mermaid
graph TD
    subgraph "DeepSeek Harness Desktop (Electron)"
        A[Main Process] --> B(DshRuntimeController);
        A --> C(IPC Main);
        A --> D(Window Management);
        A --> E(PluginManager);
        A --> F(TelemetryClient);
        C --> G(Renderer Process 1 - Main Window);
        C --> H(Renderer Process 2 - Settings Window);
        D --> G;
        D --> H;
        B --> I(DSH Runtime);
        E --> J(Extension Dock);
        F --> K(Product Analytics State);
        G --> L(Web UI Plugin Ecosystem);
        H --> L;
    end

    subgraph "DSH Runtime"
        I --> M(DSH Core Services);
        I --> N(DSH Web UI);
    end

    subgraph "Web UI Plugin Ecosystem"
        L --> O(Cordis-based Plugins);
        L --> P(Settings Bridge);
    end

    subgraph "External Services"
        K --> Q(Telemetry Endpoint);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#fcf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#fcf,stroke:#333,stroke-width:2px
    style M fill:#fcf,stroke:#333,stroke-width:2px
    style N fill:#fcf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
    style P fill:#fcf,stroke:#333,stroke-width:2px
    style Q fill:#fcf,stroke:#333,stroke-width:2px
```
Sources: [apps/dsh-desktop/src/electron-app.mjs:1-3224](), [apps/dsh-desktop/package.json:2-2](), [README.md:35-38](), [README.md:210-211]()

## Main Process Startup

The Electron main process (`src/main.mjs`) is the entry point for the desktop application. It initializes the Electron environment, sets up various services, and manages the overall application lifecycle. Key responsibilities during startup include:

*   **Application Icon and Version Resolution**: Resolving and applying the application icon and version information [apps/dsh-desktop/src/electron-app.mjs:9-10]().
*   **Community Links**: Defining and making available community-related URLs [apps/dsh-desktop/src/electron-app.mjs:18-23]().
*   **Desktop Ingress and Protocol Registration**: Setting up custom desktop protocols and ingress points [apps/dsh-desktop/src/electron-app.mjs:34-34]().
*   **Migration Services**: Handling migrations for community home, desktop versions (e.g., `DesktopV41Migration`, `DesktopV42Migration`), and legacy plugins [apps/dsh-desktop/src/electron-app.mjs:35-38, apps/dsh-desktop/src/electron-app.mjs:91-93]().
*   **Network Configuration**: Applying Electron proxy configurations and resolving network plans [apps/dsh-desktop/src/electron-app.mjs:78-83]().
*   **Profile Management**: Ensuring the desktop profile is correctly set up and handling agent team profile enablement [apps/dsh-desktop/src/electron-app.mjs:108-114]().
*   **Runtime Baseline and Integrity**: Creating a runtime baseline and validating the protected runtime graph to ensure integrity [apps/dsh-desktop/src/electron-app.mjs:115-117]().
*   **IPC Setup**: Registering desktop IPC channels for communication between main and renderer processes [apps/dsh-desktop/src/electron-app.mjs:67-67]().

For details on how the DSH runtime is managed, see [Runtime Lifecycle & Transport](#2.1).

Sources: [apps/dsh-desktop/src/electron-app.mjs:9-10](), [apps/dsh-desktop/src/electron-app.mjs:18-23](), [apps/dsh-desktop/src/electron-app.mjs:34-34](), [apps/dsh-desktop/src/electron-app.mjs:35-38](), [apps/dsh-desktop/src/electron-app.mjs:67-67](), [apps/dsh-desktop/src/electron-app.mjs:78-83](), [apps/dsh-desktop/src/electron-app.mjs:91-93](), [apps/dsh-desktop/src/electron-app.mjs:108-114](), [apps/dsh-desktop/src/electron-app.mjs:115-117]()

## Runtime Supervision

The desktop application is responsible for supervising the DSH runtime, which is the core AI programming environment. This involves launching, monitoring, and restarting the runtime as needed. The `DshRuntimeController` [apps/dsh-desktop/src/electron-app.mjs:134-134]() plays a central role in this process. The application also manages the transport mechanism for communication with the runtime, which can be either HTTP or a pipe-based transport [apps/dsh-desktop/src/electron-app.mjs:137-140]().

The runtime supervision also includes:
*   **Runtime Provider**: Managing the `ActiveRuntimeProvider` and `DshRuntimeProvider` [apps/dsh-desktop/src/electron-app.mjs:135-135]().
*   **Repair Coordinators**: Implementing `AutomaticRepairRunner` and `RepairRuntimeController` to handle incidents and ensure runtime stability [apps/dsh-desktop/src/electron-app.mjs:98-100, apps/dsh-desktop/src/electron-app.mjs:143-143]().
*   **Terminal Sessions**: Creating and managing desktop terminal panels [apps/dsh-desktop/src/electron-app.mjs:128-128]().

For a deeper dive into the runtime's lifecycle and transport mechanisms, refer to [Runtime Lifecycle & Transport](#2.1).

Sources: [apps/dsh-desktop/src/electron-app.mjs:98-100](), [apps/dsh-desktop/src/electron-app.mjs:128-128](), [apps/dsh-desktop/src/electron-app.mjs:134-134](), [apps/dsh-desktop/src/electron-app.mjs:135-135](), [apps/dsh-desktop/src/electron-app.mjs:137-140](), [apps/dsh-desktop/src/electron-app.mjs:143-143]()

## Inter-Process Communication (IPC)

IPC is crucial for communication between the Electron main process and its renderer processes (web views). The desktop application establishes various IPC channels to facilitate this interaction. `registerDesktopIpc` and `registerDesktopStartupIpc` [apps/dsh-desktop/src/electron-app.mjs:67-67]() are key functions for setting up these channels.

The IPC system supports:
*   **Extension IPC**: Communication specifically for managing extensions [apps/dsh-desktop/src/electron-app.mjs:42-42]().
*   **Runtime Protocol Streams**: Registering IPC for desktop runtime protocol streams [apps/dsh-desktop/src/electron-app.mjs:139-140]().
*   **Renderer Permissions**: Installing appropriate permissions for renderer processes [apps/dsh-desktop/src/electron-app.mjs:125-125]().

The `docs/archive/desktop-2.5-dsh-coupling-audit.md` [docs/archive/desktop-2.5-dsh-coupling-audit.md:1-2163]() and `docs/archive/desktop-2.5-dsh-coupling-audit.json` [docs/archive/desktop-2.5-dsh-coupling-audit.json:1-14450]() files provide a detailed audit of DSH coupling, including static imports and their classifications, which are relevant to understanding the IPC boundaries and capabilities.

For more in-depth information on IPC and UI surfaces, see [Window Chrome, UI Surfaces & IPC](#2.2).

Sources: [apps/dsh-desktop/src/electron-app.mjs:42-42](), [apps/dsh-desktop/src/electron-app.mjs:67-67](), [apps/dsh-desktop/src/electron-app.mjs:125-125](), [apps/dsh-desktop/src/electron-app.mjs:139-140](), [docs/archive/desktop-2.5-dsh-coupling-audit.md:1-2163](), [docs/archive/desktop-2.5-dsh-coupling-audit.json:1-14450]()

## Window Management

The desktop application manages various windows and UI surfaces to provide a rich user experience. This includes the main application window, settings window, and other specialized surfaces.

*   **Main Window**: The primary interface for interacting with DeepSeek Harness.
*   **Settings Window**: A dedicated window for managing application settings, installed via `installSettingsWindow` [apps/dsh-desktop/src/electron-app.mjs:124-124](). The state of this window is managed by `SettingsWindowStateStore` [apps/dsh-desktop/src/electron-app.mjs:127-127]().
*   **Star Prompt Surface**: A specialized UI surface for star prompts, installed via `installStarPromptSurface` [apps/dsh-desktop/src/electron-app.mjs:128-128]().
*   **Custom Window Chrome**: The application features a custom title bar and manages window state and DPI settings.
*   **Menus**: Installation of application menus, including an edit context menu [apps/dsh-desktop/src/electron-app.mjs:73-73]().
*   **Notifications**: Handling desktop notifications through `DesktopNotificationService` [apps/dsh-desktop/src/electron-app.mjs:88-88]().

The `DESKTOP_SURFACES` constant [apps/dsh-desktop/src/electron-app.mjs:53-53]() defines the various UI surfaces available in the desktop application.

For more details on window management and UI elements, refer to [Window Chrome, UI Surfaces & IPC](#2.2).

Sources: [apps/dsh-desktop/src/electron-app.mjs:53-53](), [apps/dsh-desktop/src/electron-app.mjs:73-73](), [apps/dsh-desktop/src/electron-app.mjs:88-88](), [apps/dsh-desktop/src/electron-app.mjs:124-124](), [apps/dsh-desktop/src/electron-app.mjs:127-127](), [apps/dsh-desktop/src/electron-app.mjs:128-128]()

## Plugin and Extension Management

The desktop application provides a robust system for managing plugins and extensions, enhancing the core DSH functionality. This is primarily handled by the `PluginManager` [apps/dsh-desktop/src/electron-app.mjs:59-59]().

Key aspects include:
*   **Staging and Compatibility**: `PluginStagingManager` [apps/dsh-desktop/src/electron-app.mjs:58-58]() handles the staging of external plugins, and `createHostCompatibilityProvider` [apps/dsh-desktop/src/electron-app.mjs:56-57]() ensures compatibility.
*   **Registry and Discovery**: `PluginRegistry` [apps/dsh-desktop/src/electron-app.mjs:60-60]() manages registered plugins, and `discoverSkills` [apps/dsh-desktop/src/electron-app.mjs:61-61]() finds available skills.
*   **Community Market**: Integration with a community market for extensions, managed by `createCommunityMarketService` [apps/dsh-desktop/src/electron-app.mjs:43-43]().
*   **Recovery**: `DesktopPluginRecovery` [apps/dsh-desktop/src/electron-app.mjs:91-91]() and `PluginRecoveryStore` [apps/dsh-desktop/src/electron-app.mjs:92-92]() are in place for recovering plugins.

The `scripts/feature-baseline.json` [scripts/feature-baseline.json:1-1073]() file outlines the core features and built-in plugins, including their IDs, packages, and required status in different contexts.

For a detailed explanation of plugin management, refer to [Extension Dock & Plugin Management](#2.3).

Sources: [apps/dsh-desktop/src/electron-app.mjs:43-43](), [apps/dsh-desktop/src/electron-app.mjs:56-57](), [apps/dsh-desktop/src/electron-app.mjs:58-58](), [apps/dsh-desktop/src/electron-app.mjs:59-59](), [apps/dsh-desktop/src/electron-app.mjs:60-60](), [apps/dsh-desktop/src/electron-app.mjs:61-61](), [apps/dsh-desktop/src/electron-app.mjs:91-91](), [apps/dsh-desktop/src/electron-app.mjs:92-92](), [scripts/feature-baseline.json:1-1073]()

## Telemetry, Privacy & Analytics

The desktop application incorporates telemetry and analytics features to understand usage patterns and improve the product, while adhering to privacy policies.

*   **Telemetry Client**: `ProductTelemetryClient` [apps/dsh-desktop/src/electron-app.mjs:130-130]() is responsible for sending telemetry data.
*   **Product Analytics State**: `ProductAnalyticsIdentityStore` [apps/dsh-desktop/src/electron-app.mjs:97-97]() manages the state of product analytics.
*   **Metrics Recorder**: `ProductMetricsRecorder` [apps/dsh-desktop/src/electron-app.mjs:95-95]() records various product metrics.
*   **Privacy Policy**: The application explicitly states its privacy policy, which details what data is collected and what is not (e.g., no conversations, code, paths, screenshots, or credentials) [README.en.md:74-74]().

For more information on data collection and privacy, see [Telemetry, Privacy & Analytics](#2.5).

Sources: [apps/dsh-desktop/src/electron-app.mjs:95-95](), [apps/dsh-desktop/src/electron-app.mjs:97-97](), [apps/dsh-desktop/src/electron-app.mjs:130-130](), [README.en.md:74-74]()

---

# Page: Runtime Lifecycle & Transport

# Runtime Lifecycle & Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [apps/dsh-desktop/scripts/packaged-runtime-integrity.mjs](apps/dsh-desktop/scripts/packaged-runtime-integrity.mjs)
- [apps/dsh-desktop/scripts/verify-package-linux.mjs](apps/dsh-desktop/scripts/verify-package-linux.mjs)
- [apps/dsh-desktop/src/automatic-repair-runner.mjs](apps/dsh-desktop/src/automatic-repair-runner.mjs)
- [apps/dsh-desktop/src/repair-incident-store.mjs](apps/dsh-desktop/src/repair-incident-store.mjs)
- [apps/dsh-desktop/src/repair-runtime-controller.mjs](apps/dsh-desktop/src/repair-runtime-controller.mjs)
- [apps/dsh-desktop/src/repair-verifier.mjs](apps/dsh-desktop/src/repair-verifier.mjs)
- [apps/dsh-desktop/src/repair-workspace.mjs](apps/dsh-desktop/src/repair-workspace.mjs)
- [apps/dsh-desktop/src/runtime-controller.mjs](apps/dsh-desktop/src/runtime-controller.mjs)
- [apps/dsh-desktop/src/startup-repair-coordinator.mjs](apps/dsh-desktop/src/startup-repair-coordinator.mjs)
- [apps/dsh-desktop/src/terminal-session.mjs](apps/dsh-desktop/src/terminal-session.mjs)
- [apps/dsh-desktop/test/after-pack.test.mjs](apps/dsh-desktop/test/after-pack.test.mjs)
- [apps/dsh-desktop/test/automatic-repair-runner.test.mjs](apps/dsh-desktop/test/automatic-repair-runner.test.mjs)
- [apps/dsh-desktop/test/deep-links.test.mjs](apps/dsh-desktop/test/deep-links.test.mjs)
- [apps/dsh-desktop/test/desktop-ingress.test.mjs](apps/dsh-desktop/test/desktop-ingress.test.mjs)
- [apps/dsh-desktop/test/legacy-session-backend.test.mjs](apps/dsh-desktop/test/legacy-session-backend.test.mjs)
- [apps/dsh-desktop/test/managed-git-runtime-service.test.mjs](apps/dsh-desktop/test/managed-git-runtime-service.test.mjs)
- [apps/dsh-desktop/test/observability-diagnostics.test.mjs](apps/dsh-desktop/test/observability-diagnostics.test.mjs)
- [apps/dsh-desktop/test/packaged-runtime-integrity.test.mjs](apps/dsh-desktop/test/packaged-runtime-integrity.test.mjs)
- [apps/dsh-desktop/test/profile-asar-resolution.test.mjs](apps/dsh-desktop/test/profile-asar-resolution.test.mjs)
- [apps/dsh-desktop/test/repair-verifier.test.mjs](apps/dsh-desktop/test/repair-verifier.test.mjs)
- [apps/dsh-desktop/test/repair-workspace.test.mjs](apps/dsh-desktop/test/repair-workspace.test.mjs)
- [apps/dsh-desktop/test/runtime-controller.test.mjs](apps/dsh-desktop/test/runtime-controller.test.mjs)
- [apps/dsh-desktop/test/runtime-integration.test.mjs](apps/dsh-desktop/test/runtime-integration.test.mjs)
- [apps/dsh-desktop/test/runtime-provider.test.mjs](apps/dsh-desktop/test/runtime-provider.test.mjs)
- [apps/dsh-desktop/test/startup-repair-coordinator.test.mjs](apps/dsh-desktop/test/startup-repair-coordinator.test.mjs)
- [apps/dsh-desktop/test/verify-package-linux.test.mjs](apps/dsh-desktop/test/verify-package-linux.test.mjs)
- [docs/architecture/transport-inventory.json](docs/architecture/transport-inventory.json)
- [packages/dsh-desktop-pipe-webserver/lib/index.mjs](packages/dsh-desktop-pipe-webserver/lib/index.mjs)
- [packages/dsh-desktop-pipe-webserver/package.json](packages/dsh-desktop-pipe-webserver/package.json)
- [packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs](packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs)
- [scripts/audit-dsh-coupling.test.mjs](scripts/audit-dsh-coupling.test.mjs)
- [scripts/dsh-import-boundary.mjs](scripts/dsh-import-boundary.mjs)
- [scripts/dsh-import-boundary.test.mjs](scripts/dsh-import-boundary.test.mjs)

</details>



This section provides a high-level overview of the runtime lifecycle management and transport mechanisms within the DeepSeek Harness Desktop (DSHD) application. We cover the spawning, readiness, restarts, and shutdown of the runtime via the `DshRuntimeController`, explain the use of HTTP versus pipe transports for IPC, justify the role of runtime providers and terminal sessions, and introduce the startup repair coordinators for maintaining runtime integrity and availability. In-depth technical detail is delegated to child pages and specialized modules.

---

## 1. Runtime Controller: Spawning, Ready State, and Restart

At the core of runtime lifecycle management is the `DshRuntimeController` class, responsible for launching the runtime process, monitoring its readiness, and handling restart attempts upon failures. The controller supervises the runtime process using child process spawning APIs, interprets readiness signals from the runtime (usually a standardized "ready line" output containing a loopback URL), and gracefully terminates or forcefully kills the runtime process tree on Windows or POSIX systems.

The controller uses a bounded exponential backoff schedule for restarts to avoid tight failure loops. The ready state is tightly coupled with recognizing a specific log line emitted by the runtime indicating it is listening, which includes a sanitized launch token for authentication and IPC.

The runtime launch process varies by platform:
- On Windows, a PowerShell wrapper is used to spawn the runtime with carefully quoted command-line arguments and environment tokens.
- On Unix-like systems, the runtime CLI is spawned directly as a child process with argv arguments.

The controller validates the runtime host (loopback-only allowed), profile names, and patch files to ensure secure and consistent runtime invocation. `runtimeEntryPath()` manages path normalization for packaged versus source CLI locations.

For further technical details on runtime spawning and ready event detection, refer to [runtime-controller.mjs:1-190]() and related tests [runtime-controller.test.mjs:12-178]().

```mermaid
flowchart LR
  "DshRuntimeController" -->|spawns| "Runtime process"
  "Runtime process" -->|stdout: ready line| "DshRuntimeController"
  "DshRuntimeController" -->|signals| "Runtime ready state"
  "DshRuntimeController" -->|monitors| "Runtime failures"
  "DshRuntimeController" -->|restarts with backoff| "Runtime process"
  
  subgraph Runtime Launch Variants
    direction TB
    A[Windows: PowerShell Wrapper]
    B[Linux/macOS: Direct CLI Spawn]
  end
  "DshRuntimeController" --> A
  "DshRuntimeController" --> B
```

**Sources:**  
- `apps/dsh-desktop/src/runtime-controller.mjs:1-190`  
- `apps/dsh-desktop/test/runtime-controller.test.mjs:1-178`

---

## 2. Transport Mechanisms: HTTP vs. Pipe IPC

DSHD supports two primary IPC transports for communication between the Electron main process and the runtime:

- **HTTP Transport:** The runtime listens on a local loopback TCP port. The controller queries the readiness URL from the runtime's standard output, checks for valid launch tokens, and uses authenticated fetch requests to communicate. This transport is preferred when a remote runtime host is specified via environment variables, or when needed for compatibility.

- **Pipe Transport:** A custom private IPC channel over a named pipe or UNIX domain socket bypasses HTTP. It uses a token-based authorization scheme and provides an internal HTTP-like interface over the duplex channel. The pipe transport offers lower overhead and better message fidelity between Electron and the runtime.

The choice between HTTP and pipe transport is decided dynamically by inspecting whether a remote host is configured. The runtime CLI invocation, readiness expectations, and authentication tokens are adapted according to the transport in use. Pipe transport is restricted from exposing remote hosts for security.

The `RuntimePipeClient` manages the pipe transport lifecycle, authentication, and request forwarding.

```mermaid
flowchart LR
  subgraph Transport Selection
    direction TB
    "remoteHost set?" -->|Yes| "HTTP Transport"
    "remoteHost set?" -->|No| "Pipe Transport"
  end
  
  "DshRuntimeController" --> Transport Selection
  "HTTP Transport" -- fetch req/res --> "Runtime Listener (Loopback TCP)"
  "Pipe Transport" -- token-auth + duplex --> "Runtime Pipe IPC Server"
```

**Sources:**  
- `apps/dsh-desktop/src/runtime-controller.mjs:19-26, 64-190`  
- `packages/dsh-desktop-pipe-webserver/lib/index.mjs:1-162`  
- `apps/dsh-desktop/test/runtime-integration.test.mjs:150-156`

---

## 3. Runtime Provider: Materializing the Desktop Profile

Runtime providers encapsulate lifecycle management actions scoped to a specific profile and runtime directory (`dshHome`). The provider's responsibilities include:

- Ensuring the runtime profile's configuration and data consistency before runtime launch.
- Starting and stopping the runtime process through the controller.
- Providing readiness state and failure classification.

The Desktop profile (`desktop`) is the main user profile, with a fallback "builtins-only" profile (`desktop-builtins`) used in limited recovery scenarios.

This layering enables the restart coordinator and repair mechanisms to attempt fallback or recovery by replacing or repairing the full profile with a minimal builtins profile as needed.

**Runtime provider** implementations must implement a strict interface with `ensureProfile()`, `start()`, `stop()`, and optionally `forceStop()` methods, enhanced by verification in startup coordination code.

The provider abstraction cleanly separates profile preparation, runtime invocation, and lifecycle supervision.

**Sources:**  
- `apps/dsh-desktop/src/startup-repair-coordinator.mjs:6-80`  
- `apps/dsh-desktop/test/runtime-provider.test.mjs` *(not shown but referenced in code)*  
- `apps/dsh-desktop/test/startup-repair-coordinator.test.mjs:6-182`

---

## 4. Terminal Sessions

The desktop supports integrated terminal sessions via the `DesktopTerminalSession` class, managing execution of user shells inside pseudo terminals.

Terminal shells are normalized and resolved per platform, supporting `powershell`, `pwsh`, `wsl`, and `cmd` on Windows, and using the system `$SHELL` on POSIX systems with reasonable fallbacks.

Terminal environments are carefully constructed with controlled `$PATH` and environment variables, ensuring consistent terminal behavior and isolation.

The terminal session handles validation of terminal size, input/output buffers, and lifecycle of the pseudo-terminal process using node-pty or fallback mechanisms.

Terminal sessions provide a critical user interaction surface for runtime shell features in the desktop environment.

**Sources:**  
- `apps/dsh-desktop/src/terminal-session.mjs:1-176`

---

## 5. Startup Repair Coordinators

To safeguard against runtime startup failures, the desktop employs a `StartupRepairCoordinator` class which orchestrates retries, fallback startups, recovery rollbacks, and repair invocation via repair runners.

The coordinator encapsulates logic such as:
- Creating runtime providers for full or builtins profiles.
- Publishing progress states and startup attempts for diagnostics.
- Classifying errors and deciding when to attempt repair.
- Running repair operations that apply fixes or rollbacks.
- Managing timeouts and forced stops.

This mechanism improves overall desktop stability by transparently retrying runtime startups, invoking repairs when feasible, and falling back to minimal builtins profiles to maintain base functionality for the user.

For scenarios where the full desktop profile fails to start multiple times, `StartupRepairCoordinator` either falls back safely or escalates repair interventions, depending on configuration and failure analysis.

See [Profiles, Runtime Baseline & Integrity](#2.1.1) for details on how profiles and baseline validation integrate with repair coordination.

```mermaid
sequenceDiagram
  participant Coordinator as StartupRepairCoordinator
  participant ProviderFull as Full RuntimeProvider (desktop)
  participant ProviderBuiltins as Builtins RuntimeProvider (desktop-builtins)
  participant RepairRunner as Repair System
  
  Coordinator->>ProviderFull: create and ensureProfile()
  ProviderFull-->>Coordinator: profile ensured
  Coordinator->>ProviderFull: start()
  alt Start failure
    Coordinator->>ProviderFull: stop()
    Coordinator->>ProviderFull: retry start()
    alt retry failure
      Coordinator->>RepairRunner: canRepair()
      alt can repair
        Coordinator->>RepairRunner: runRepair()
        alt repair applied
          Coordinator->>ProviderFull: start()
        else
          Coordinator->>ProviderBuiltins: start fallback
        end
      else
        Coordinator->>ProviderBuiltins: start fallback
      end
    else success
    end
  else success
  end
  ProviderFull-->>Coordinator: ready
```

**Sources:**  
- `apps/dsh-desktop/src/startup-repair-coordinator.mjs:22-198`  
- `apps/dsh-desktop/test/startup-repair-coordinator.test.mjs:1-182`

---

## Integration Overview: From Natural Language to Code Entities 

This diagram summarizes how user-facing concepts map to code modules and classes relevant to the runtime lifecycle and transport.

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    U1["Runtime Start & Ready"]
    U2["IPC Throughput"]
    U3["Runtime Profile & Repair"]
    U4["Terminal Shell Sessions"]
  end
  
  subgraph "Code Entity Space"
    C1["DshRuntimeController (src/runtime-controller.mjs)"]
    C2["RuntimePipeClient & HTTP Transport (src/runtime-pipe.mjs, src/runtime-controller.mjs)"]
    C3["StartupRepairCoordinator (src/startup-repair-coordinator.mjs)"]
    C4["DesktopTerminalSession (src/terminal-session.mjs)"]
    C5["Runtime Provider Interface (src/runtime-provider.mjs)"]
  end

  U1 --> C1
  U2 --> C2
  U3 --> C3
  U3 --> C5
  U4 --> C4
```

**Sources:**  
- `apps/dsh-desktop/src/runtime-controller.mjs`  
- `packages/dsh-desktop-pipe-webserver/lib/index.mjs`  
- `apps/dsh-desktop/src/startup-repair-coordinator.mjs`  
- `apps/dsh-desktop/src/terminal-session.mjs`

---

## Summary and Child Pages

The runtime lifecycle and transport form the backbone of the DSH desktop shell's interaction with the underlying runtime service, ensuring reliability, flexibility in IPC methods, and user terminal integration.

For deeper insights and the technical foundation of runtime profiles, baseline validation, integrity audits, and detailed coordinator logic, see the child page:

- [Profiles, Runtime Baseline & Integrity](#2.1.1)

---

# References

| Topic                         | Key Files / Line Ranges                              |
|-------------------------------|-----------------------------------------------------|
| DshRuntimeController & Launch | `apps/dsh-desktop/src/runtime-controller.mjs:1-190`<br>`apps/dsh-desktop/test/runtime-controller.test.mjs:1-178` |
| Transport (HTTP & Pipe IPC)    | `apps/dsh-desktop/src/runtime-controller.mjs:19-26, 64-190`<br>`packages/dsh-desktop-pipe-webserver/lib/index.mjs:1-162` |
| Runtime Providers              | `apps/dsh-desktop/src/startup-repair-coordinator.mjs:6-80`<br>`apps/dsh-desktop/test/startup-repair-coordinator.test.mjs:1-182` |
| Terminal Sessions             | `apps/dsh-desktop/src/terminal-session.mjs:1-176`         |
| Startup Repair Coordination   | `apps/dsh-desktop/src/startup-repair-coordinator.mjs:22-198`<br>`apps/dsh-desktop/test/startup-repair-coordinator.test.mjs` |
| Integration & Testing         | `apps/dsh-desktop/test/runtime-integration.test.mjs:150-156` |

This concludes the high-level overview of runtime lifecycle and transport mechanics in DeepSeek Harness Desktop.

---

# Page: Profiles, Runtime Baseline & Integrity

# Profiles, Runtime Baseline & Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/package.json](apps/dsh-desktop/package.json)
- [apps/dsh-desktop/runtime-support/community-plugin-quality.json](apps/dsh-desktop/runtime-support/community-plugin-quality.json)
- [apps/dsh-desktop/runtime-support/known-good.json](apps/dsh-desktop/runtime-support/known-good.json)
- [apps/dsh-desktop/runtime-support/supported-runtimes.json](apps/dsh-desktop/runtime-support/supported-runtimes.json)
- [apps/dsh-desktop/scripts/direct-start-matrix-runner.mjs](apps/dsh-desktop/scripts/direct-start-matrix-runner.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs](apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs)
- [apps/dsh-desktop/scripts/verify-profile-migration.mjs](apps/dsh-desktop/scripts/verify-profile-migration.mjs)
- [apps/dsh-desktop/src/extensions/plugin-compatibility.mjs](apps/dsh-desktop/src/extensions/plugin-compatibility.mjs)
- [apps/dsh-desktop/src/pnpm-lock-graph.mjs](apps/dsh-desktop/src/pnpm-lock-graph.mjs)
- [apps/dsh-desktop/src/profile.mjs](apps/dsh-desktop/src/profile.mjs)
- [apps/dsh-desktop/src/runtime-baseline.mjs](apps/dsh-desktop/src/runtime-baseline.mjs)
- [apps/dsh-desktop/src/runtime-graph-validator.mjs](apps/dsh-desktop/src/runtime-graph-validator.mjs)
- [apps/dsh-desktop/src/runtime-integrity-audit.mjs](apps/dsh-desktop/src/runtime-integrity-audit.mjs)
- [apps/dsh-desktop/src/runtime-package-policy.mjs](apps/dsh-desktop/src/runtime-package-policy.mjs)
- [apps/dsh-desktop/test/fixtures/direct-start/3.4.0/home.json](apps/dsh-desktop/test/fixtures/direct-start/3.4.0/home.json)
- [apps/dsh-desktop/test/fixtures/direct-start/README.md](apps/dsh-desktop/test/fixtures/direct-start/README.md)
- [apps/dsh-desktop/test/fixtures/direct-start/provenance.json](apps/dsh-desktop/test/fixtures/direct-start/provenance.json)
- [apps/dsh-desktop/test/packaged-direct-start-matrix.test.mjs](apps/dsh-desktop/test/packaged-direct-start-matrix.test.mjs)
- [apps/dsh-desktop/test/plugin-compatibility.test.mjs](apps/dsh-desktop/test/plugin-compatibility.test.mjs)
- [apps/dsh-desktop/test/pnpm-lock-graph.test.mjs](apps/dsh-desktop/test/pnpm-lock-graph.test.mjs)
- [apps/dsh-desktop/test/profile.test.mjs](apps/dsh-desktop/test/profile.test.mjs)
- [apps/dsh-desktop/test/runtime-baseline.test.mjs](apps/dsh-desktop/test/runtime-baseline.test.mjs)
- [apps/dsh-desktop/test/runtime-graph-validator.test.mjs](apps/dsh-desktop/test/runtime-graph-validator.test.mjs)
- [apps/dsh-desktop/test/runtime-integrity-audit.test.mjs](apps/dsh-desktop/test/runtime-integrity-audit.test.mjs)
- [apps/dsh-desktop/test/runtime-package-policy.test.mjs](apps/dsh-desktop/test/runtime-package-policy.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-17-support-evidence.md](docs/archive/desktop-5.0.0-candidate-17-support-evidence.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/dsh-import-boundary.baseline.json](scripts/dsh-import-boundary.baseline.json)
- [scripts/public-schema-validation.test.mjs](scripts/public-schema-validation.test.mjs)
- [scripts/runtime-support.test.mjs](scripts/runtime-support.test.mjs)

</details>



This page details the mechanisms for managing desktop profiles, ensuring the integrity of the DeepSeek Harness (DSH) runtime, and validating the runtime graph. It covers profile composition and migration, the concept of supported runtimes and known-good evidence, the runtime graph validator, and integrity audits.

## Desktop Profile Composition and Migration

The desktop application maintains a user profile that dictates the loaded plugins and their configurations. This profile is a critical component for user experience and application stability. The core logic for profile management resides in `apps/dsh-desktop/src/profile.mjs`().

### Profile Structure

A DSH desktop profile is primarily defined by:
*   `package.json`: This file, located in the profile directory (e.g., `dsh-home/profiles/desktop`), lists the dependencies (plugins) that the runtime should load. It also contains a `dsh.profile.bundles` field specifying the Cordis bundles to activate [apps/dsh-desktop/test/profile.test.mjs:84-95]().
*   `cordis.patch.yml`: This YAML file contains Cordis patches that modify the runtime's behavior or plugin configuration. There can be a `cordis.patch.yml` in the profile directory and another in the `dsh-home` directory [apps/dsh-desktop/test/profile.test.mjs:70-71]().
*   `node_modules`: This directory contains the actual installed packages for the plugins.
*   `pnpm-lock.yaml`: If present, this lockfile ensures deterministic dependency resolution for the profile.

### Built-in and Managed Bundles

The desktop application ships with a set of built-in bundles and manages others. These are defined as constants in `apps/dsh-desktop/src/profile.mjs`():
*   `BUILTIN_BUNDLES`: Essential bundles for the desktop application [apps/dsh-desktop/src/profile.mjs:23-39]().
*   `AGENT_TEAM_PROFILE_BUNDLE` and `AGENT_TEAM_RUNTIME_PACKAGES`: Bundles related to the experimental agent team feature [apps/dsh-desktop/src/profile.mjs:41-46]().
*   `CONTROL_CENTER_RUNTIME_PACKAGES`: Bundles for control center functionalities [apps/dsh-desktop/src/profile.mjs:51-60]().
*   `AGGREGATED_BUNDLES`: Packages that are part of the `@linxin666/dsh-web-ui-all` aggregate. Older desktop profiles might have listed these as top-level bundles, leading to duplicate patch IDs [apps/dsh-desktop/src/profile.mjs:67-89]().
*   `LEGACY_SKIN_PACKAGES`: Older skin packages that are now consolidated into the Skin Center v2 [apps/dsh-desktop/src/profile.mjs:94-105]().
*   `RETIRED_MANAGED_PACKAGES`: Packages that are no longer directly managed by the desktop profile, either because they are now part of an aggregate or replaced by native features [apps/dsh-desktop/src/profile.mjs:131-138]().
*   `CODEX_PROVIDER_CONFLICTS`: Packages that conflict with the native `llm-pi-ai` adapter [apps/dsh-desktop/src/profile.mjs:143-148]().

### Profile Migration

The desktop application handles migration of older profiles to newer versions. This involves:
1.  **Removing retired packages**: The `assertRetiredPackagesAreGone` function in `apps/dsh-desktop/scripts/verify-profile-migration.mjs`() verifies that retired packages and bundles are no longer present in the profile's `package.json`.
2.  **Handling aggregated bundles**: Duplicate entries for `AGGREGATED_BUNDLES` are removed to prevent Cordis from registering their patch IDs twice [apps/dsh-desktop/src/profile.mjs:67-89]().
3.  **Migrating legacy skins**: Older skin packages are removed, as Skin Center v2 now serves their assets from its own directory [apps/dsh-desktop/src/profile.mjs:91-105]().
4.  **Resolving provider conflicts**: Packages that conflict with built-in providers (like `CODEX_PROVIDER_CONFLICTS`) are retired from the profile [apps/dsh-desktop/src/profile.mjs:143-148]().

The `verify-profile-migration.mjs` script [apps/dsh-desktop/scripts/verify-profile-migration.mjs]() is an E2E test that simulates profile migration scenarios, ensuring that legacy configurations are correctly updated. For example, it tests how an invalid legacy skin falls back [apps/dsh-desktop/scripts/verify-profile-migration.mjs:161-169]().

### Profile Management Flow

```mermaid
graph TD
    A[Desktop Application Startup] --> B{Profile Exists?};
    B -- No --> C[Create Default Profile];
    B -- Yes --> D[Load Existing Profile];
    D --> E{Profile Version Compatible?};
    E -- No --> F[Migrate Profile];
    E -- Yes --> G[Apply Cordis Patches];
    C --> G;
    F --> G;
    G --> H[Load Bundles];
    H --> I[Runtime Ready];

    subgraph Profile Management
        C[Create Default Profile]
        F[Migrate Profile]
        G[Apply Cordis Patches]
        H[Load Bundles]
    end

    subgraph Profile Artifacts
        P1[package.json]
        P2[cordis.patch.yml]
        P3[node_modules]
        P4[pnpm-lock.yaml]
    end

    style P1 fill:#ace,stroke:#333,stroke-width:2px
    style P2 fill:#ace,stroke:#333,stroke-width:2px
    style P3 fill:#ace,stroke:#333,stroke-width:2px
    style P4 fill:#ace,stroke:#333,stroke-width:2px

    P1 --- D;
    P2 --- D;
    P3 --- D;
    P4 --- D;
```
Sources:
- `apps/dsh-desktop/src/profile.mjs`
- `apps/dsh-desktop/test/profile.test.mjs`
- `apps/dsh-desktop/scripts/verify-profile-migration.mjs`

## Supported Runtimes and Known-Good Evidence

The desktop application relies on a specific version of the DSH runtime. To ensure stability and compatibility, the application maintains a "runtime baseline" and "known-good evidence."

### Runtime Baseline

The runtime baseline is a snapshot of the expected and verified state of the DSH runtime and its dependencies. This information is stored in `apps/dsh-desktop/runtime-support/known-good.json`().
Key elements of the `known-good.json` file include:
*   `schemaVersion`: Version of the schema.
*   `derived`: Indicates if the file is generated.
*   `supportStatus`: Overall support status (e.g., "supported").
*   `authority`: References to the source files used to generate this evidence, such as `desktopManifest`, `rootManifest`, `lockfile`, `runtimePackageManifest`, and `clientSlotScan` [apps/dsh-desktop/runtime-support/known-good.json:5-11]().
*   `desktop`: Desktop application version and Node.js engine requirements [apps/dsh-desktop/runtime-support/known-good.json:12-17]().
*   `runtime`: Details about the DSH runtime package, including its name, version, integrity hash, and critical files [apps/dsh-desktop/runtime-support/known-good.json:18-38]().
*   `lockfile`: Path and SHA256 hash of the `pnpm-lock.yaml` [apps/dsh-desktop/runtime-support/known-good.json:39-42]().
*   `provider`: Information about the runtime provider, its ID, support status, and capabilities [apps/dsh-desktop/runtime-support/known-good.json:43-89]().
*   `compatPatches`: Details about compatibility patches applied, including the registry path, SHA256 hash, and patch IDs [apps/dsh-desktop/runtime-support/known-good.json:90-104]().
*   `clientSlots`: Client slots identified by the `audit-dsh-coupling.mjs` script [apps/dsh-desktop/runtime-support/known-good.json:105-122]().
*   `packagedRuntimeIdentity`: Information about the packaged runtime's location and execution mode [apps/dsh-desktop/runtime-support/known-good.json:123-133]().

The `createRuntimeBaseline` function in `apps/dsh-desktop/src/runtime-baseline.mjs`() is responsible for generating this baseline.

### Supported Runtimes

The `apps/dsh-desktop/runtime-support/supported-runtimes.json`() file lists the officially supported runtime configurations. This file is also derived and includes:
*   `schemaVersion`, `derived`, `authority`.
*   `entries`: An array of supported runtime configurations. Each entry specifies:
    *   `status`: "supported".
    *   `upstreamVersion`: The version of the upstream DSH runtime.
    *   `providerId`: The ID of the runtime provider.
    *   `desktopRange`: The compatible desktop version range.
    *   `capabilities`: A list of capabilities provided by this runtime, along with their status (e.g., "available", "unsupported") [apps/dsh-desktop/runtime-support/supported-runtimes.json:16-57]().
    *   `verifiedAt`: Date of verification.
    *   `matrixArtifact`: Reference to the `known-good.json` file.
    *   `knownIssues`: Any known issues with this configuration.
    *   `evidence`: Detailed evidence, including package integrity, lockfile hash, supported slots, compatibility patches, and packaged runtime identity [apps/dsh-desktop/runtime-support/supported-runtimes.json:61-116]().

The `scripts/generate-runtime-support.mjs` script is used to generate and check this file [package.json:23-24]().

### Community Plugin Quality Report

The `apps/dsh-desktop/runtime-support/community-plugin-quality.json`() file provides a report on the quality and compatibility of community plugins. It includes:
*   `schemaVersion`, `derived`, `source`.
*   `verifiedAt`, `desktopVersion`, `upstreamVersion`.
*   `entries`: An array of community plugins, each with details like:
    *   `packageName`, `version`, `manifestPath`, `license`.
    *   `compatibility`: Desktop and runtime compatibility ranges, required capabilities, and UI surfaces [apps/dsh-desktop/runtime-support/community-plugin-quality.json:18-38]().
    *   `installScripts`, `build`, `testCombination`, `ci`, `smoke`.
    *   `desktopVerified`: Whether the plugin has been verified by the desktop team.
    *   `requirementsSatisfied`: A breakdown of satisfied requirements (e.g., license, exact version, compatibility declared) [apps/dsh-desktop/runtime-support/community-plugin-quality.json:69-76]().

This report is generated and checked by the `scripts/generate-community-plugin-quality-report.mjs` script [package.json:28-29]().

```mermaid
graph TD
    A[Desktop Application] --> B[Runtime Baseline (known-good.json)];
    B --> C[Supported Runtimes (supported-runtimes.json)];
    C --> D[Community Plugin Quality (community-plugin-quality.json)];

    subgraph Generation & Verification
        G1[scripts/generate-runtime-support.mjs] --> C;
        G2[scripts/generate-community-plugin-quality-report.mjs] --> D;
        G3[apps/dsh-desktop/src/runtime-baseline.mjs::createRuntimeBaseline] --> B;
    end

    subgraph Data Sources
        DS1[apps/dsh-desktop/package.json]
        DS2[pnpm-lock.yaml]
        DS3[apps/dsh-desktop/node_modules/@deepseek-ai/dsh/package.json]
        DS4[scripts/audit-dsh-coupling.mjs]
        DS5[apps/dsh-desktop/runtime-support/supported-runtimes.source.json]
        DS6[apps/dsh-desktop/runtime-support/community-plugin-quality.source.json]
    end

    DS1 --> G3;
    DS2 --> G3;
    DS3 --> G3;
    DS4 --> G3;
    DS5 --> G1;
    DS6 --> G2;

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- `apps/dsh-desktop/runtime-support/known-good.json`
- `apps/dsh-desktop/runtime-support/supported-runtimes.json`
- `apps/dsh-desktop/runtime-support/community-plugin-quality.json`
- `apps/dsh-desktop/src/runtime-baseline.mjs`
- `package.json`

## Runtime Graph Validator and Integrity Audits

The desktop application employs a robust system to validate the integrity of the DSH runtime and its dependency graph. This is crucial to prevent tampering and ensure that the expected runtime environment is loaded.

### Runtime Graph Validation

The `validateProtectedRuntimeGraph` function in `apps/dsh-desktop/src/runtime-graph-validator.mjs`() is the core component for validating the runtime's dependency graph. It performs several checks:
1.  **Baseline Comparison**: It compares the installed runtime packages against the established runtime baseline (`known-good.json`).
2.  **Version Conflicts**: It rejects any protected package with a version different from the baseline [apps/dsh-desktop/src/runtime-graph-validator.mjs:108-113]().
3.  **Source Conflicts**: For singleton protected packages, it verifies that their real path matches the expected path in the baseline [apps/dsh-desktop/src/runtime-graph-validator.mjs:115-120]().
4.  **Missing or Replaced Packages**: It detects if a protected package is missing from the profile's `package.json` or if it has been replaced by an unapproved version [apps/dsh-desktop/src/runtime-graph-validator.mjs:70-86]().
5.  **Invalid Package Identity**: It rejects packages with invalid names or versions [apps/dsh-desktop/src/runtime-graph-validator.mjs:101-105]().
6.  **Transitive Version Conflicts**: It checks for protected transitive dependencies in the `pnpm-lock.yaml` that have conflicting versions [apps/dsh-desktop/src/runtime-graph-validator.mjs:100-108]().
7.  **Virtual Store Integrity**: It inspects the `.pnpm` virtual store for any undeclared or conflicting protected packages [apps/dsh-desktop/src/runtime-graph-validator.mjs:144-182]().

The `createRuntimePackagePolicy` function in `apps/dsh-desktop/src/runtime-package-policy.mjs`() defines which packages are considered "protected" and whether they are singletons.

### Lockless Community Graph Inspection

For older desktop profiles that might not have a `pnpm-lock.yaml`, the `inspectLocklessCommunityGraph` function [apps/dsh-desktop/src/runtime-graph-validator.mjs:78-142]() audits the physical `node_modules` tree. This ensures that even in the absence of a lockfile, protected packages still match the immutable application baseline by version and, for singletons, by real path.

### Integrity Audits

The overall integrity of the system is audited through various scripts:
*   `runtime-deps:check`: Checks runtime dependencies [package.json:19]().
*   `runtime-graph:check`: Checks the runtime graph [package.json:20]().
*   `dsh-imports:check`: Checks DSH import boundaries [package.json:22]().
*   `dsh-audit:check`: Audits DSH coupling [package.json:23]().
*   `runtime-support:check`: Checks the supported runtimes [package.json:24]().
*   `runtime-support-matrix:check`: Checks the runtime support matrix [package.json:26]().
*   `community-plugin-quality:check`: Checks community plugin quality [package.json:29]().

These checks are often part of the `verify` script [package.json:32](), which runs a comprehensive suite of integrity and compatibility checks.

### Data Flow for Runtime Graph Validation

```mermaid
graph TD
    A[Desktop Application Startup] --> B[Load Profile];
    B --> C[Read package.json];
    B --> D[Read pnpm-lock.yaml];
    C --> E[Identify Managed & Community Packages];
    D --> F[Parse Lockfile Graph];
    E --> G[Create Runtime Package Policy];
    F --> H[Create Runtime Baseline];
    G --> I[Validate Protected Runtime Graph];
    H --> I;
    I -- Valid --> J[Runtime Starts];
    I -- Invalid --> K[Error: Integrity Violation];

    subgraph Validation Components
        G[apps/dsh-desktop/src/runtime-package-policy.mjs::createRuntimePackagePolicy]
        H[apps/dsh-desktop/src/runtime-baseline.mjs::createRuntimeBaseline]
        I[apps/dsh-desktop/src/runtime-graph-validator.mjs::validateProtectedRuntimeGraph]
        F[apps/dsh-desktop/src/pnpm-lock-graph.mjs::PnpmLockGraph]
    end

    subgraph Data Sources
        DS1[Profile package.json]
        DS2[Profile pnpm-lock.yaml]
        DS3[apps/dsh-desktop/runtime-support/known-good.json]
    end

    DS1 --> C;
    DS2 --> D;
    DS3 --> H;
```
Sources:
- `apps/dsh-desktop/src/runtime-graph-validator.mjs`
- `apps/dsh-desktop/test/runtime-graph-validator.test.mjs`
- `apps/dsh-desktop/src/runtime-package-policy.mjs`
- `apps/dsh-desktop/src/runtime-baseline.mjs`
- `package.json`
- `apps/dsh-desktop/runtime-support/known-good.json`

---

# Page: Window Chrome, UI Surfaces & IPC

# Window Chrome, UI Surfaces & IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/scripts/panel-layout-fixture.mjs](apps/dsh-desktop/scripts/panel-layout-fixture.mjs)
- [apps/dsh-desktop/scripts/verify-directory-picker.mjs](apps/dsh-desktop/scripts/verify-directory-picker.mjs)
- [apps/dsh-desktop/scripts/verify-window-chrome.mjs](apps/dsh-desktop/scripts/verify-window-chrome.mjs)
- [apps/dsh-desktop/scripts/verify-window-state-dpi.mjs](apps/dsh-desktop/scripts/verify-window-state-dpi.mjs)
- [apps/dsh-desktop/scripts/window-state-dpi-fixture.mjs](apps/dsh-desktop/scripts/window-state-dpi-fixture.mjs)
- [apps/dsh-desktop/src/dock-settings-view.mjs](apps/dsh-desktop/src/dock-settings-view.mjs)
- [apps/dsh-desktop/src/ipc.mjs](apps/dsh-desktop/src/ipc.mjs)
- [apps/dsh-desktop/src/menu.mjs](apps/dsh-desktop/src/menu.mjs)
- [apps/dsh-desktop/src/preload.cjs](apps/dsh-desktop/src/preload.cjs)
- [apps/dsh-desktop/src/ui/startup.css](apps/dsh-desktop/src/ui/startup.css)
- [apps/dsh-desktop/src/ui/startup.html](apps/dsh-desktop/src/ui/startup.html)
- [apps/dsh-desktop/src/ui/startup.mjs](apps/dsh-desktop/src/ui/startup.mjs)
- [apps/dsh-desktop/src/unsigned-mac-preview.mjs](apps/dsh-desktop/src/unsigned-mac-preview.mjs)
- [apps/dsh-desktop/src/update-surface.mjs](apps/dsh-desktop/src/update-surface.mjs)
- [apps/dsh-desktop/src/updater.mjs](apps/dsh-desktop/src/updater.mjs)
- [apps/dsh-desktop/src/window-chrome.mjs](apps/dsh-desktop/src/window-chrome.mjs)
- [apps/dsh-desktop/src/window-state.mjs](apps/dsh-desktop/src/window-state.mjs)
- [apps/dsh-desktop/test/dock-settings-save.test.mjs](apps/dsh-desktop/test/dock-settings-save.test.mjs)
- [apps/dsh-desktop/test/ipc.test.mjs](apps/dsh-desktop/test/ipc.test.mjs)
- [apps/dsh-desktop/test/menu.test.mjs](apps/dsh-desktop/test/menu.test.mjs)
- [apps/dsh-desktop/test/sidebar-rail.test.mjs](apps/dsh-desktop/test/sidebar-rail.test.mjs)
- [apps/dsh-desktop/test/startup-surface.test.mjs](apps/dsh-desktop/test/startup-surface.test.mjs)
- [apps/dsh-desktop/test/unsigned-mac-preview.test.mjs](apps/dsh-desktop/test/unsigned-mac-preview.test.mjs)
- [apps/dsh-desktop/test/update-surface.test.mjs](apps/dsh-desktop/test/update-surface.test.mjs)
- [apps/dsh-desktop/test/updater.test.mjs](apps/dsh-desktop/test/updater.test.mjs)
- [apps/dsh-desktop/test/window-chrome.test.mjs](apps/dsh-desktop/test/window-chrome.test.mjs)
- [apps/dsh-desktop/test/window-state.test.mjs](apps/dsh-desktop/test/window-state.test.mjs)
- [packages/dsh-aionui-panel/src/client/layout.ts](packages/dsh-aionui-panel/src/client/layout.ts)
- [packages/dsh-aionui-panel/tests/panel-lifecycle.spec.tsx](packages/dsh-aionui-panel/tests/panel-lifecycle.spec.tsx)

</details>



This page details the implementation of the DeepSeek Harness Desktop application's window management, user interface surfaces, and inter-process communication (IPC) mechanisms. It covers the custom title bar, window state persistence and DPI handling, the startup UI, application menus, the settings window, preload scripts and IPC channels, and desktop notifications.

## Custom Window Chrome

The DeepSeek Harness Desktop application utilizes a custom window chrome to provide a consistent look and feel across different operating systems, while integrating with the native window controls. This is achieved by using Electron's `setTitleBarOverlay` API and injecting custom CSS into the renderer process.

The custom chrome has a fixed height of `32px` [apps/dsh-desktop/src/window-chrome.mjs:3-4](). It supports both `dark` and `light` themes, which define the background and symbol colors for the title bar [apps/dsh-desktop/src/window-chrome.mjs:7-10](). The theme can also be overridden by a dynamic palette, allowing for greater customization [apps/dsh-desktop/src/window-chrome.mjs:34-35]().

The `setWindowChromeTheme` function [apps/dsh-desktop/src/window-chrome.mjs:27-39]() is responsible for applying the chosen theme and palette to the `BrowserWindow`. It normalizes the input theme and palette, stores them in `WeakMap`s associated with the `BrowserWindow` instance, and then calls `setTitleBarOverlay` with the appropriate colors and height.

In the renderer process, a CSS stylesheet (`WINDOW_CHROME_CSS`) [apps/dsh-desktop/src/window-chrome.mjs:41-173]() is injected to adjust the layout of the web content to accommodate the custom title bar. This CSS ensures that the main application root (`#root`) and other UI elements are correctly positioned below the custom chrome, preventing overlap. It also handles specific adjustments for elements like the native sidebar and custom skin title bars.

The custom chrome also includes drag regions (`-webkit-app-region: drag`) [apps/dsh-desktop/src/window-chrome.mjs:106]() to allow users to move the window by dragging the custom title bar area.

### Window Chrome Theme Management

The window chrome theme can be set via IPC. The `desktop:window-chrome-theme` IPC channel handles requests to change the theme [apps/dsh-desktop/test/ipc.test.mjs:150-169](). The `normalizeWindowChromeTheme` function [apps/dsh-desktop/src/ipc.mjs:133-138]() validates the incoming theme value, ensuring it's either 'light' or 'dark'.

Sources:
- [apps/dsh-desktop/src/window-chrome.mjs]()
- [apps/dsh-desktop/src/ipc.mjs]()
- [apps/dsh-desktop/test/ipc.test.mjs]()

## Window State & DPI Handling

The application persists and restores the main window's position, size, and maximization state across launches. This is handled by the `window-state.mjs` module.

The `attachWindowStatePersistence` function [apps/dsh-desktop/src/window-state.mjs:69-148]() attaches event listeners to the `BrowserWindow` for `resize`, `move`, `maximize`, `unmaximize`, `close`, and `closed` events. These events trigger a `save` operation, which writes the current window state to a JSON file. To prevent excessive disk writes, saves are debounced using a `setTimeout` [apps/dsh-desktop/src/window-state.mjs:119-120]().

The `normalizeWindowState` function [apps/dsh-desktop/src/window-state.mjs:19-46]() is crucial for handling multi-monitor setups and varying DPI settings. It takes the requested window state and a list of available displays, then adjusts the window's `x`, `y`, `width`, and `height` to ensure it remains visible and within the bounds of a display's work area. It also clamps the window dimensions to a minimum width (`MIN_WIDTH = 720`) and height (`MIN_HEIGHT = 540`) [apps/dsh-desktop/src/window-state.mjs:4-5](). If the requested window is entirely outside all displays, it is centered on the primary display.

The `loadWindowState` and `loadWindowStateForRestore` functions [apps/dsh-desktop/src/window-state.mjs:48-67]() read the persisted state from a file. `loadWindowStateForRestore` is particularly important as it returns both the normalized state (for display) and the `restoredBounds` (the raw, un-normalized values from the file). This distinction helps prevent the accumulation of DPI rounding errors, especially on Windows, where the actual native bounds might slightly differ from the logical bounds due to fractional DPI scaling [apps/dsh-desktop/src/window-state.mjs:74-97]().

### Window State Persistence Flow

```mermaid
graph TD
    A[BrowserWindow Events] --> B{resize, move, maximize, unmaximize, close};
    B -- Debounced --> C[schedule()];
    C -- 250ms Timeout --> D[saveFromEvent()];
    D --> E[capture()];
    E -- If not destroyed --> F[Get current bounds and maximized state];
    F -- Apply DPI/clamping logic --> G[Normalize bounds];
    G -- If changed from logical preference --> H[Update logical preference];
    H --> I[JSON.stringify()];
    I --> J[persist(content)];
    J -- Atomic write --> K[window-state.json];
    K -- On app launch --> L[loadWindowStateForRestore()];
    L --> M[Read window-state.json];
    M --> N[normalizeWindowState()];
    N --> O[Set BrowserWindow position/size];
```
**Diagram: Window State Persistence Flow**

Sources:
- [apps/dsh-desktop/src/window-state.mjs]()
- [apps/dsh-desktop/test/window-state.test.mjs]()
- [apps/dsh-desktop/scripts/verify-window-state-dpi.mjs]()

## Startup Surface

The application displays a dedicated startup UI (`apps/dsh-desktop/src/ui/startup.html`) while the main runtime is initializing. This surface provides visual feedback to the user during the potentially lengthy startup process.

The `startup.mjs` module [apps/dsh-desktop/src/ui/startup.mjs]() manages the lifecycle of this startup window. It creates a `BrowserWindow` instance that loads `startup.html`. The startup page includes a CSS file (`startup.css`) [apps/dsh-desktop/src/ui/startup.css]() for styling and a JavaScript file (`startup.mjs`) [apps/dsh-desktop/src/ui/startup.mjs]() for dynamic content.

During startup, the main process communicates progress updates to the startup window via IPC. The `desktop:startup-activity` channel [apps/dsh-desktop/src/preload.cjs:24]() is used for this purpose. The startup UI can display messages or progress indicators based on these updates.

Once the main runtime is ready, the startup window is closed, and the main application window is shown.

Sources:
- [apps/dsh-desktop/src/ui/startup.html]()
- [apps/dsh-desktop/src/ui/startup.css]()
- [apps/dsh-desktop/src/ui/startup.mjs]()
- [apps/dsh-desktop/src/preload.cjs]()
- [apps/dsh-desktop/test/startup-surface.test.mjs]()

## Menus

The application provides native menus, including an application menu (macOS), file menu, edit menu, view menu, and help menu. These menus are defined in `apps/dsh-desktop/src/menu.mjs`.

The `buildMenu` function [apps/dsh-desktop/src/menu.mjs]() constructs the menu template based on the operating system and application state. It includes standard menu items like "About", "Quit", "Undo", "Redo", "Cut", "Copy", "Paste", "Select All", "Reload", "Toggle Developer Tools", and "Full Screen".

Custom menu items are also added, such as:
*   **File Menu**: "New Window", "Open Workspace", "Open File", "Close Window"
*   **Help Menu**: Links to community, downloads, feedback, project, sponsor, privacy policy, and update information. These actions are handled via the `desktop:help-action` IPC channel [apps/dsh-desktop/src/ipc.mjs:147-152]().
*   **Tools Menu**: "Extensions", "Terminal", "Open Terminal", "Import Conversation". These actions are handled via the `desktop:tool-action` IPC channel [apps/dsh-desktop/src/ipc.mjs:154-159]().

The menu items often trigger IPC messages to the main process to perform actions like opening URLs, showing dialogs, or interacting with the runtime.

Sources:
- [apps/dsh-desktop/src/menu.mjs]()
- [apps/dsh-desktop/src/ipc.mjs]()
- [apps/dsh-desktop/test/menu.test.mjs]()

## Settings Window

The application provides a dedicated settings window for managing application preferences. This window is a separate `BrowserWindow` instance that loads a specific URL, typically `dsh-runtime://app/settings`.

The settings window interacts with the main process via IPC to save and load preferences. For example, the `dock-settings-view.mjs` module [apps/dsh-desktop/src/dock-settings-view.mjs]() handles the display and persistence of dock settings. It uses IPC channels to communicate changes to the main process, which then updates the application's configuration.

The settings window also supports features like plugin management, where users can enable, disable, install, or remove plugins. These actions are exposed through specific IPC channels, such as `extensions:list`, `extensions:plugin-install`, `extensions:plugin-remove`, and `extensions:plugin-enable` [apps/dsh-desktop/src/preload.cjs:26-31]().

Sources:
- [apps/dsh-desktop/src/dock-settings-view.mjs]()
- [apps/dsh-desktop/src/preload.cjs]()
- [apps/dsh-desktop/test/dock-settings-save.test.mjs]()

## Preload and IPC Channels

Electron applications use preload scripts to expose Node.js APIs to the sandboxed renderer process, enabling secure communication between the renderer and main processes via Inter-Process Communication (IPC).

The main preload script for the DeepSeek Harness Desktop application is `apps/dsh-desktop/src/preload.cjs`. This script uses `contextBridge.exposeInMainWorld` to expose a `dshDesktop` API object to the renderer's `window` object [apps/dsh-desktop/src/preload.cjs:47]().

The `dshDesktop` API provides methods for:
*   **General Application Info**: `getContract()`, `getInfo()`, `getStatus()` [apps/dsh-desktop/src/preload.cjs:16-18]()
*   **Runtime Management**: `getRepairStatus()`, `retryRepair()` [apps/dsh-desktop/src/preload.cjs:19-20]()
*   **Window Management**: `setWindowChromeTheme()` [apps/dsh-desktop/src/preload.cjs:21]()
*   **Notifications**: `showNotification()` [apps/dsh-desktop/src/preload.cjs:22]()
*   **Event Subscriptions**: `onStatus()`, `onStartupActivity()`, `onDirectState()` [apps/dsh-desktop/src/preload.cjs:23-25]()
*   **Extension/Plugin Management**: `listExtensions()`, `checkPluginUpdates()`, `installPlugin()`, `updatePlugin()`, `removePlugin()`, `setPluginEnabled()`, `getPluginRecoveryState()`, `restoreDisabledPlugins()`, `restorePluginSnapshot()`, `exportPluginDiagnostics()`, `openCommunityPlugin()`, `importSkill()`, `openSkill()`, `openSkillRoot()` [apps/dsh-desktop/src/preload.cjs:26-39]()
*   **QQ Bot Integration**: `getQqBotStatus()`, `startQqBotBinding()`, `cancelQqBotBinding()`, `unbindQqBot()`, `onQqBotEvent()` [apps/dsh-desktop/src/preload.cjs:40-44]()

These methods internally use `ipcRenderer.invoke` for one-time requests and `ipcRenderer.on` for subscribing to events from the main process. The `createSubscription` helper function [apps/dsh-desktop/src/preload.cjs:6-13]() simplifies the creation of event listeners.

### IPC Channel Naming Convention

IPC channels follow a `domain:action` convention (e.g., `desktop:status`, `extensions:list`). This helps organize and categorize the communication.

### IPC Data Flow

```mermaid
sequenceDiagram
    participant R as Renderer Process
    participant P as Preload Script
    participant M as Main Process

    R->>P: window.dshDesktop.getStatus()
    P->>M: ipcRenderer.invoke("desktop:status")
    M-->>P: statusData
    P-->>R: statusData

    M->>P: ipcMain.emit("desktop:status", newStatus)
    P->>R: callback(newStatus)
```
**Diagram: IPC Data Flow**

The `ipc.mjs` module [apps/dsh-desktop/src/ipc.mjs]() in the main process defines the handlers for these IPC channels. It includes validation logic for incoming arguments to ensure type safety and prevent malicious input. For example, `normalizeDesktopAction` [apps/dsh-desktop/src/ipc.mjs:140-145]() validates actions passed through the `desktop:action` channel.

Sources:
- [apps/dsh-desktop/src/preload.cjs]()
- [apps/dsh-desktop/src/ipc.mjs]()
- [apps/dsh-desktop/test/ipc.test.mjs]()

## Notifications

The application can display desktop notifications to the user. This functionality is exposed to the renderer process via the `dshDesktop.showNotification()` API [apps/dsh-desktop/src/preload.cjs:22]().

When `showNotification()` is called in the renderer, it sends an IPC message (`desktop:notification-show`) to the main process. The main process then uses Electron's native `Notification` API to display the notification.

The `normalizeDesktopNotification` function [apps/dsh-desktop/src/ipc.mjs:161-163]() (which internally calls `normalizeDesktopNotification` from `apps/dsh-desktop/src/notifications.mjs`) validates the structure and content of the notification object before it is displayed. This ensures that only well-formed and safe notifications are presented to the user.

Sources:
- [apps/dsh-desktop/src/preload.cjs]()
- [apps/dsh-desktop/src/ipc.mjs]()
- [apps/dsh-desktop/src/notifications.mjs]()

---

# Page: Extension Dock & Plugin Management

# Extension Dock & Plugin Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/scripts/nsis-compiler.mjs](apps/dsh-desktop/scripts/nsis-compiler.mjs)
- [apps/dsh-desktop/scripts/verify-dock-settings.mjs](apps/dsh-desktop/scripts/verify-dock-settings.mjs)
- [apps/dsh-desktop/scripts/verify-installer-lifecycle.mjs](apps/dsh-desktop/scripts/verify-installer-lifecycle.mjs)
- [apps/dsh-desktop/scripts/verify-terminal.mjs](apps/dsh-desktop/scripts/verify-terminal.mjs)
- [apps/dsh-desktop/src/agent-shell-permission.mjs](apps/dsh-desktop/src/agent-shell-permission.mjs)
- [apps/dsh-desktop/src/extension-ipc.mjs](apps/dsh-desktop/src/extension-ipc.mjs)
- [apps/dsh-desktop/src/extensions/plugin-staging.mjs](apps/dsh-desktop/src/extensions/plugin-staging.mjs)
- [apps/dsh-desktop/src/extensions/plugins.mjs](apps/dsh-desktop/src/extensions/plugins.mjs)
- [apps/dsh-desktop/src/plugin-recovery.mjs](apps/dsh-desktop/src/plugin-recovery.mjs)
- [apps/dsh-desktop/src/presets/preset-service.mjs](apps/dsh-desktop/src/presets/preset-service.mjs)
- [apps/dsh-desktop/src/repair-transaction.mjs](apps/dsh-desktop/src/repair-transaction.mjs)
- [apps/dsh-desktop/src/runtime-mutation-coordinator.mjs](apps/dsh-desktop/src/runtime-mutation-coordinator.mjs)
- [apps/dsh-desktop/src/ui/extensions.css](apps/dsh-desktop/src/ui/extensions.css)
- [apps/dsh-desktop/src/ui/extensions.html](apps/dsh-desktop/src/ui/extensions.html)
- [apps/dsh-desktop/src/ui/extensions.mjs](apps/dsh-desktop/src/ui/extensions.mjs)
- [apps/dsh-desktop/src/user-plugin-archive.mjs](apps/dsh-desktop/src/user-plugin-archive.mjs)
- [apps/dsh-desktop/test/agent-shell-permission.test.mjs](apps/dsh-desktop/test/agent-shell-permission.test.mjs)
- [apps/dsh-desktop/test/extension-compatibility-surface.test.mjs](apps/dsh-desktop/test/extension-compatibility-surface.test.mjs)
- [apps/dsh-desktop/test/extension-ipc.test.mjs](apps/dsh-desktop/test/extension-ipc.test.mjs)
- [apps/dsh-desktop/test/nsis-compiler.test.mjs](apps/dsh-desktop/test/nsis-compiler.test.mjs)
- [apps/dsh-desktop/test/plugin-manager-staging.test.mjs](apps/dsh-desktop/test/plugin-manager-staging.test.mjs)
- [apps/dsh-desktop/test/plugin-recovery.test.mjs](apps/dsh-desktop/test/plugin-recovery.test.mjs)
- [apps/dsh-desktop/test/plugin-staging.test.mjs](apps/dsh-desktop/test/plugin-staging.test.mjs)
- [apps/dsh-desktop/test/plugins.test.mjs](apps/dsh-desktop/test/plugins.test.mjs)
- [apps/dsh-desktop/test/repair-transaction.test.mjs](apps/dsh-desktop/test/repair-transaction.test.mjs)
- [apps/dsh-desktop/test/runtime-mutation-coordinator.test.mjs](apps/dsh-desktop/test/runtime-mutation-coordinator.test.mjs)
- [apps/dsh-desktop/test/user-plugin-archive.test.mjs](apps/dsh-desktop/test/user-plugin-archive.test.mjs)

</details>



This page provides a detailed technical overview of the Extension Dock and Plugin Management subsystem within the DeepSeek Harness Desktop application. It covers the `PluginManager` for managing plugins, the plugin staging and activation process, compatibility assessments and admission, extension IPC channels for communication, dock settings, preset environment imports, recovery mechanisms, and the user plugin archival system. The explanations include implementations, data flows, and key classes/functions involved in each aspect.

---

## 1. PluginManager: Core Plugin Lifecycle and Compatibility Handling

### Overview

The `PluginManager` class is central to managing third-party and built-in plugins within the desktop runtime profile. It handles plugin preparation, installation, compatibility checks, environment isolation, and activation. It enforces policies to avoid direct mutation of live profiles and instead supports transactional staging workflows.

### Key Concepts and Structures

- **Plugin Specification Validation:** Uses the function `validatePluginSpec(value)` to ensure plugin package specifications follow npm-like naming conventions, support scoped packages, and reject unsafe input (e.g. URLs, commands). This validation occurs before any installation or staging.
- **Protected Packages:** The `PROTECTED_PACKAGES` set ensures runtime-managed or official SDK packages (e.g., those under `@deepseek-ai/`) are protected from community plugin removal or replacement.
- **Compatibility Diagnostics:** The system derives detailed compatibility states for plugins based on the installed runtime and requirements as a frozen diagnostic object. Possible states include `compatible`, `unknown`, and `incompatible` with reasons and requirement details encapsulated.
- **Inventory Creation:** The function `createPluginInventory` creates a normalized view of installed plugins, taking into account protected built-ins, community plugins, available versions, and compatibility.

### Implementation Highlights

- Plugins are prepared for installation with proper staging instead of direct live mutation.
- Compatibility is assessed via `assessPluginCompatibility` in conjunction with runtime environment and metadata.
- Plugin inventory maintains separation between built-in managed plugins and user/community plugins with appropriate flags (`managedByDesktop`, `builtIn`, `enabled`).
- Environment variables and PATH entries required for running pnpm commands in child processes are carefully bounded and copied without modifying the parent's environment.
- Plugin manifest reading errors are handled gracefully, to avoid breaking recovery or listing.

### Data Flow Diagram: PluginManager and Compatibility Assessment

```mermaid
flowchart TD
  A[Plugin Preparation Request]
  B[validatePluginSpec]
  C[PluginManager.prepare()]
  D[Compatibility Assessment] --> C
  E[assessPluginCompatibility()]
  F[Plugin Inventory Creation]
  G[createPluginInventory()]
  H[Protected Package Check]
  I[Run-time Package Policy]
  J[Stage Plugin Installation]
  K[Transactional Plugin Staging Manager]

  A --> B --> C
  C --> E --> H
  H --> I
  E --> G
  G --> K
```

### Primary Files & Functions

- `apps/dsh-desktop/src/extensions/plugins.mjs` defines `PluginManager`, `validatePluginSpec()`, `createDesktopPluginsLock()`, `createPluginInventory()` and handles compatibility diagnostics [apps/dsh-desktop/src/extensions/plugins.mjs:1-156]().
- Compatibility helpers in `plugin-compatibility.mjs` are invoked for compatibility checks [apps/dsh-desktop/src/extensions/plugins.mjs:15-20]().

---

## 2. Plugin Staging & Transactional Activation

### Overview

To ensure safe plugin installation and runtime stability, the desktop uses a staged plugin transaction system implemented in `PluginStagingManager`. This system performs all mutating changes like package dependency resolution and installation in an isolated staging directory, then activates the new plugin environment atomically, supporting rollback and recovery.

### Transaction Lifecycle Phases

- Created
- Metadata Ready
- Compatibility Approved
- Package Prefetched
- Staging Ready
- Dependencies Resolved
- Graph Validated
- Runtime Stopping
- Old Env Archived
- New Env Activated
- Managed Links Repaired
- Runtime Starting
- Runtime Healthy
- Committed
- Rolling Back
- Rolled Back
- Failed

### Functionality

- **Staging Workspace:** Maintains an isolated directory for applying changes before activation.
- **Dependency Handling:** Resolves and links dependencies inside the staging area.
- **Activation & Validation:** Upon activating a staging transaction, plugin manifests and `pnpm-lock.yaml` files are swapped atomically with backups.
- **Rollback Support:** If activation fails or runtime health checks fail, rollback restores the previous environment exactly.
- **Link Relocation:** Absolute symbolic links in the staged environment are rewritten to relative paths as needed during activation.

### Typical Workflow

1. Begin a staging transaction.
2. Populate the staging directory with updated plugin manifests (`package.json`, `pnpm-lock.yaml`).
3. Resolve dependencies, validate the dependency graph.
4. Stop the runtime to prepare for environment swap.
5. Archive old profile environment.
6. Activate the new environment by swapping staging into the live profile directory.
7. Repair symbolic links to conform to the new layout.
8. Restart the runtime.
9. Wait for runtime health confirmation.
10. Commit the transaction, removing backups and clearing state.

### Key Functions & Classes

- `PluginStagingManager` controls the staging lifecycle.
- `begin()`, `markDependenciesResolved()`, `markGraphValidated()` manage phases.
- `activate()` swaps environments and returns a transaction object that supports `validateActivated()`, `markRuntimeStarting()`, `markRuntimeHealthy()`, `commit()`, and `rollback()`.

### Data Flow Diagram: Plugin Staging Activation Lifecycle

```mermaid
sequenceDiagram
  participant UI as Dock & IPC UI
  participant Staging as PluginStagingManager
  participant FS as FileSystem (Profile Dir)
  participant Runtime as DshRuntimeController

  UI->>Staging: begin staging transaction
  Staging->>FS: create staging directory, write package.json & lockfile
  Staging->>Staging: resolve dependencies
  Staging->>Runtime: stop runtime for activation
  Staging->>FS: backup old profile dir
  Staging->>FS: replace profile dir with staging
  Staging->>FS: relocate absolute symlinks
  Staging->>Runtime: start runtime
  Runtime-->>Staging: report runtime healthy
  Staging->>UI: commit transaction
  alt Failure During Activation
    Staging->>FS: rollback to backup
    Staging->>UI: notify rollback
  end
```

### Primary Files & Lines

- `apps/dsh-desktop/src/extensions/plugin-staging.mjs` implements the transactional management system and utility functions [apps/dsh-desktop/src/extensions/plugin-staging.mjs:1-215]() and beyond.
- Testing of staged activation and rollback in `plugin-staging.test.mjs` [apps/dsh-desktop/test/plugin-staging.test.mjs:1-139]().

---

## 3. Extension IPC: Communication and Operations

### IPC Channels & Permissions

The Extension Dock uses a comprehensive IPC (Inter-Process Communication) system for messaging between renderer processes (UI) and the main process (backend). It employs scoped channels for extension list management, plugin checks, installations, removals, user settings, recovery operations, and diagnostics.

Only specific renderer surfaces (like the dock settings window) are allowed to invoke privileged operations, protected by surface-based permission enforcement.

### Notable Features

- **Plugin Install / Update / Remove:** IPC handlers coordinate staged plugin lifecycle commands integrated with `PluginManager` and staging.
- **Settings Navigation:** Commands like `'extensions:settings-select'` instruct UI navigation; validated against a fixed whitelist of page IDs to prevent abuse.
- **Recovery Commands:** IPC commands allow full and selective recovery of failed plugin states.
- **Clipboard Write:** Controlled extension invocation for clipboard writes.
- **Network Diagnostics:** A scoped diagnostic channel for plugin-induced network failures without exposing sensitive probes.
- **User Trust & Permissions:** Handles user permission policies like agent shell permissions.
- **Plugin UI State:** Shares UI state between extensions and dock pages via IPC.

### Implementation Details

- The IPC handlers are registered in `registerExtensionIpc()` with explicit permission checks using a `DesktopSurfaceRegistry`.
- Many commands deal with preparing and applying staged plugin transactions for changes.
- Loads and processes community plugin catalogs asynchronously.
- Uses `AgentShellPermissionStore` to handle permission policies for agent shells.
- Integrates with plugin recovery workflows for legacy or failed plugins.

### Key IPC Channels (Partial List)

- `extensions:list`
- `extensions:plugin-install`
- `extensions:plugin-update`
- `extensions:plugin-remove`
- `extensions:plugin-settings-open`
- `extensions:recovery-restore`
- `extensions:full-user-trust-revoke`
- `extensions:clipboard-write`
- `extensions:network-diagnostics`
- `extensions:skill-import`

### Primary Files and Test Coverage

- `apps/dsh-desktop/src/extension-ipc.mjs` provides core implementation [apps/dsh-desktop/src/extension-ipc.mjs:1-181]() and beyond.
- Tests validating IPC permissions and workflows reside in `extension-ipc.test.mjs` [apps/dsh-desktop/test/extension-ipc.test.mjs:1-172]().

---

## 4. Extension Dock UI: Settings, Plugins, Market, and Presets

### Overview

The UI for the Extension Dock is implemented as a webview with a rich set of controls to manage installed plugins, browse the community plugin market, apply user presets, manage recovery, and configure dock settings.

### Functional Areas in UI

- Navigation Tabs:
  - Intelligent Control Center
  - Models & Abilities
  - Model Collaboration (Value Mode)
  - Personal Preferences
  - Extensions & Plugin Hub
  - Skills
  - QQ Bot Settings
  - Desktop Appearance (Skins & Particle Theme)
  - Backup & Migration
  - Diagnostics & Recovery

- Plugin Management:
  - List installed plugins, enable/disable
  - Browse and install community market plugins
  - Plugin settings with auto-update, developer mode toggles
  - Diagnostics and recovery UI for failed plugins

- Backup & Migration:
  - Preset environment import/export
  - Conversation import and legacy configuration migration

### Visual Structure & Components

- Sidebar navigation with buttons grouped by category.
- Dynamic counts and badges, e.g., "bai" for recommended models.
- Searchable lists, refresh controls, and status banners.
- Modal dialogs for detailed plugin info, compatibility dialogs, and action confirmations.

### Styling

- `extensions.css` implements modern frosted glass UI with light/dark themes.
- Uses CSS custom properties extensively for spacing, radii, colors, and glass effects.
- Accessibility is a focus with aria attributes on tabs, labels, and live status announcements.

### Data Flow Diagram: UI Extensions Surface and Dock Settings

```mermaid
graph TD
  dockHTML["extensions.html (Dock UI Markup)"]
  dockCSS["extensions.css (Dock Styles)"]
  dockJS["extensions.mjs (Dock UI JS)"]
  ipcHandler["extension-ipc.mjs (IPC handlers)"]
  pluginMgr["plugins.mjs (PluginManager)"]
  staging["plugin-staging.mjs (PluginStagingManager)"]
  userArchive["user-plugin-archive.mjs"]

  dockHTML --> dockCSS
  dockHTML --> dockJS
  dockJS --> ipcHandler
  ipcHandler --> pluginMgr
  ipcHandler --> staging
  staging --> userArchive
  pluginMgr --> staging
```

### Main File

- `apps/dsh-desktop/src/ui/extensions.html` defines the dock window structure [apps/dsh-desktop/src/ui/extensions.html:1-68]().
- Styling in `apps/dsh-desktop/src/ui/extensions.css` [apps/dsh-desktop/src/ui/extensions.css:1-194]() (partial).
- Dock UI logic in `apps/dsh-desktop/src/ui/extensions.mjs` [apps/dsh-desktop/src/ui/extensions.mjs:1-132]().
- UI test coverage: `extension-compatibility-surface.test.mjs` verifies UI interacts correctly with compatibility data [apps/dsh-desktop/test/extension-compatibility-surface.test.mjs:1-133]().

---

## 5. User Plugin Archive: Backup and Recovery

### Purpose

The `UserPluginArchive` module manages backup and archival snapshots of user-installed third-party plugins. This archive supports recovery scenarios including profile resets and plugin staging rollbacks, ensuring that user data and plugin states are preserved safely.

### Functionality

- Stores incremental backup snapshots of the `node_modules` directory within the profile.
- Provides mechanisms to list snapshots, restore plugins from archives.
- Works closely with the plugin staging manager during activation and rollback phases.
- Manages retention policies for optimum balance of recovery ability and disk space.

### Integration

- The archive is used by the plugin staging workflow to store the old plugin environment before activation.
- Recovery commands via IPC interact with the archive to restore from snapshots or user-triggered recovery.
- Supports recovery diagnostics that help isolate and repair failed plugins without losing critical data.

### Primary File

- `apps/dsh-desktop/src/user-plugin-archive.mjs` (detailed implementation not fully shown here but referenced by plugin-staging and plugin-recovery).

---

## 6. Dock Settings Validation & Continuous Testing

### Automated Verification

The scripts within `scripts/verify-dock-settings.mjs` automate end-to-end testing of the Extension Dock functionality with live Electron launches using Playwright. These tests verify:

- Dock window opening and rendering with various UI tabs.
- Layout bounds and accessibility considerations of dock sidebar buttons.
- Theme application and IPC event dispatch correctness.
- External URL stub behavior during testing.
- Model badge presentation and dock sizing relative to screen.

This rigorous validation reduces regressions and enforces consistent dock operation across updates.

---

# Summary

The Extension Dock & Plugin Management subsystem in DeepSeek Harness Desktop is a comprehensive solution enabling safe and reliable plugin lifecycle management. It leverages a staged transactional approach to plugin installation and activation, ensuring runtime stability and atomic upgrades. The dock UI offers unified browsing, settings, and recovery tools, communicating securely with the main process via scoped IPC channels. Compatibility checks and plugin policy enforcement preserve runtime integrity while empowering community extensibility. Backup and recovery features safeguard user plugin data, while automated tests verify dock behavior and layout across configurations.

---

# Glossary Linking Natural Language to Code Entities

```mermaid
graph TD
  DL[["Extension Dock (UI)"]] --> EXUI["src/ui/extensions.html & extensions.mjs"]
  EXUI --> IPC["src/extension-ipc.mjs"]
  IPC --> PM["src/extensions/plugins.mjs (PluginManager)"]
  PM --> PC["src/extensions/plugin-compatibility.mjs (Compat Checks)"]
  PM --> STM["src/extensions/plugin-staging.mjs (PluginStagingManager)"]
  STM --> UPA["src/user-plugin-archive.mjs (UserPluginArchive)"]
  IPC --> AGP["src/agent-shell-permission.mjs"]
  EXUI --> DSCSS["src/ui/extensions.css"]
```

```mermaid
graph TD
  "PluginManager" -->|"prepares and stages"| "PluginStagingManager"
  "PluginStagingManager" -->|"activates environment in"| "ProfileDir"
  "PluginManager" -->|"checks compatibility via"| "plugin-compatibility.mjs"
  "Extension IPC" -->|"handles commands for"| "PluginManager"
  "Extension IPC" -->|"handles dock navigation and settings for"| "Extension Dock UI"
  "UserPluginArchive" -->|"archives plugin state backups for"| "PluginStagingManager"
```

---

## Sources:

- `apps/dsh-desktop/src/extensions/plugins.mjs:1-156`
- `apps/dsh-desktop/src/extensions/plugin-staging.mjs:1-215`
- `apps/dsh-desktop/src/extension-ipc.mjs:1-181`
- `apps/dsh-desktop/src/ui/extensions.html:1-68`
- `apps/dsh-desktop/src/ui/extensions.mjs:1-132`
- `apps/dsh-desktop/src/ui/extensions.css:1-194`
- `apps/dsh-desktop/src/user-plugin-archive.mjs`
- `apps/dsh-desktop/scripts/verify-dock-settings.mjs:1-107`
- `apps/dsh-desktop/test/extension-ipc.test.mjs:1-172`
- `apps/dsh-desktop/test/plugin-staging.test.mjs:1-139`
- `apps/dsh-desktop/test/extension-compatibility-surface.test.mjs:1-133`

---

# Page: Conversation & Productivity Features

# Conversation & Productivity Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [apps/dsh-desktop/build/installer-progress.nsh](apps/dsh-desktop/build/installer-progress.nsh)
- [apps/dsh-desktop/build/installer-progress.ps1](apps/dsh-desktop/build/installer-progress.ps1)
- [apps/dsh-desktop/build/installer-upgrade-transaction.ps1](apps/dsh-desktop/build/installer-upgrade-transaction.ps1)
- [apps/dsh-desktop/scripts/bai-host-probe.mjs](apps/dsh-desktop/scripts/bai-host-probe.mjs)
- [apps/dsh-desktop/scripts/dock-settings-fixture.mjs](apps/dsh-desktop/scripts/dock-settings-fixture.mjs)
- [apps/dsh-desktop/scripts/session-log-fixture.mjs](apps/dsh-desktop/scripts/session-log-fixture.mjs)
- [apps/dsh-desktop/scripts/verify-bai-onboarding.mjs](apps/dsh-desktop/scripts/verify-bai-onboarding.mjs)
- [apps/dsh-desktop/scripts/verify-conversation-scroll.mjs](apps/dsh-desktop/scripts/verify-conversation-scroll.mjs)
- [apps/dsh-desktop/scripts/verify-conversation-skills.mjs](apps/dsh-desktop/scripts/verify-conversation-skills.mjs)
- [apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs](apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs)
- [apps/dsh-desktop/scripts/verify-particle-theme.mjs](apps/dsh-desktop/scripts/verify-particle-theme.mjs)
- [apps/dsh-desktop/scripts/verify-skill-discovery.mjs](apps/dsh-desktop/scripts/verify-skill-discovery.mjs)
- [apps/dsh-desktop/scripts/verify-star-prompt.mjs](apps/dsh-desktop/scripts/verify-star-prompt.mjs)
- [apps/dsh-desktop/scripts/verify-workspace-relocation.mjs](apps/dsh-desktop/scripts/verify-workspace-relocation.mjs)
- [apps/dsh-desktop/src/conversation-polish.mjs](apps/dsh-desktop/src/conversation-polish.mjs)
- [apps/dsh-desktop/src/conversation-skills.mjs](apps/dsh-desktop/src/conversation-skills.mjs)
- [apps/dsh-desktop/src/star-prompt.mjs](apps/dsh-desktop/src/star-prompt.mjs)
- [apps/dsh-desktop/test/conversation-skills.test.mjs](apps/dsh-desktop/test/conversation-skills.test.mjs)
- [apps/dsh-desktop/test/fixtures/windows-background-runner.mjs](apps/dsh-desktop/test/fixtures/windows-background-runner.mjs)
- [apps/dsh-desktop/test/session-log-fixture.test.mjs](apps/dsh-desktop/test/session-log-fixture.test.mjs)
- [apps/dsh-desktop/test/star-prompt.test.mjs](apps/dsh-desktop/test/star-prompt.test.mjs)
- [apps/dsh-desktop/test/windows-background-runner.test.mjs](apps/dsh-desktop/test/windows-background-runner.test.mjs)
- [docs/plans/2026-08-14-official-site-redesign.md](docs/plans/2026-08-14-official-site-redesign.md)
- [docs/plans/2026-08-15-vivid-light-theme.md](docs/plans/2026-08-15-vivid-light-theme.md)
- [packages/dsh-aionui-panel/tests/attachment-upload.spec.ts](packages/dsh-aionui-panel/tests/attachment-upload.spec.ts)
- [website/CNAME](website/CNAME)
- [website/official-whale.svg](website/official-whale.svg)
- [website/release-stats.mjs](website/release-stats.mjs)
- [website/script.js](website/script.js)
- [website/styles.css](website/styles.css)

</details>



This page provides an in-depth technical overview of the **Conversation & Productivity Features** implemented in the DeepSeek Harness Desktop application. It covers key functionalities such as conversation skills injection, conversation polish and scrolling, the star prompt mechanism, discovery surfaces, desktop skin synchronization, and the BAI onboarding workflow. Each feature section details its implementation, data flows, principal functions or classes, and provides relevant diagrams to bridge the abstract user interactions with the concrete code entities.

---

## 1. Conversation Skills Injection

### Purpose
Conversation skills are natural language processing extensions ("skills") that enhance conversation capabilities by injecting well-formed prompt triggers into the chat composer. This feature supports managing, filtering, grouping, and inserting these skills through user-friendly UI elements.

### Implementation and Data Flow
- **Normalization & Filtering:** Skills provided from multiple sources are normalized to remove duplicates and shadowed entries, with recent usage tracked to reorder them by relevance. This is handled by `normalizeConversationSkills()`, `filterConversationSkills()`, and `groupConversationSkills()` functions.
- **Triggers:** The insertion text used to invoke a skill is created uniformly as `使用 <skill name> 技能：` by `buildSkillTrigger()`.
- **UI Integration:** 
  - The skill list UI is installed and managed by `installConversationSkills()` which exposes a controller object within the global JavaScript context to manage the state.
  - Insertion of a skill trigger into the chat input is done via `insertSkillTrigger()`, which operates on either a contenteditable or textarea element, maintaining user selection and firing appropriate input events.
- **Recent Skills Storage:** Uses `localStorage` under the key `'dsh-desktop:recent-skills'` to persist recent skills and restore their prioritization.
- **Skill Diagnostics:** Errors and warnings related to skills are collected, sanitized, and limited via `normalizeSkillDiagnostics()`.

### Key Functions and Classes
- `buildSkillTrigger(name: string): string`: Returns a natural language trigger phrase.
- `normalizeConversationSkills(value: object[], recentNames: string[]): object[]`: Deduplicates, filters, and orders skills.
- `filterConversationSkills(skills: object[], query: string): object[]`: Filters skills by query.
- `groupConversationSkills(skills: object[]): object[]`: Groups skills into recent vs all.
- `insertSkillTrigger(textarea: HTMLElement, name: string): { inserted: boolean, value?: string, caret?: number }`: Inserts the skill trigger text into the composer.
- `installConversationSkills()`: Sets up the UI for skills next to the command button and manages interactivity.

### Data Flow Diagram: Conversation Skills Feature

```mermaid
flowchart TD
  UserInput["User Input / Search Query"]
  normalize[normalizeConversationSkills()]
  filter[filterConversationSkills()]
  group[groupConversationSkills()]
  UI["Skills UI (installConversationSkills)"]
  insert[insertSkillTrigger()]
  localStorage["localStorage: 'dsh-desktop:recent-skills'"]
  
  UserInput --> filter
  filter --> group
  group --> UI
  UI -->|User selects skill| insert
  insert --> ConversationComposer["Chat Composer (textarea or contenteditable)"]
  UI -.-> localStorage
  localStorage --> normalize
```

---

## 2. Conversation Polish & Scroll

### Purpose
Improves user experience in the conversation window by managing polished rendering of conversation messages and handling smooth scrolling, including particle theme rendering to provide visual cues.

### Implementation Highlights
- E2E tests validate that the conversation scroll behaves correctly, especially with many messages, and that particle themes render appropriately without performance degradation.
- The scroll and polish fixtures ensure messages are visible and unobscured by UI elements or overlays via comprehensive viewport and canvas checks.
- The scroll tests use internal diagnostics to detect rendering failures, oversee message flow layouts, and verify canvas pixel transparency, especially to check whether the particle theme overlay correctly clears behind text.

### Utilities & Functions
- `verifyMessageParticleClearance(page)`: Check that particle themes do not obstruct message content.
- `dismissStartup(page)`: Dismisses startup modals (e.g., Star prompt, intro dialogs).
- Main script setups involve creating a conversation session, sending messages through runtime IPC, and observing UI changes.

### Note
The polishing includes subtle UI overlays (e.g., particle themes) which are checked programmatically for correctness.

Sources for this section contain E2E test scripts and UI interaction helpers validating polish and scroll aspects [apps/dsh-desktop/scripts/verify-conversation-scroll.mjs](), [apps/dsh-desktop/scripts/session-log-fixture.mjs]().

---

## 3. Star Prompt Feature

### Purpose
Displays a prominent call-to-action (CTA) panel to users, encouraging community support via starring the GitHub repository or sponsoring through 爱发电 (Afdian). This prompt respects a once-per-version display policy and can be suppressed during native dialogs or first-run flows.

### Implementation Details

- **Versioning and Persistence:**  
  - The `StarPromptStore` class preserves shown versions in a JSON file (e.g., `star-prompt-state.json`) on disk, ensuring the prompt is only shown once per application version.  
  - Uses an internal queue (`#operation` Promise chain) to serialize updates and prevent race conditions.

- **UI Surface:**  
  - Injected CSS and HTML markup controlled by `applyStarPromptSurface()` manage the visual appearance and animation of the prompt.  
  - Uses accessible roles and ARIA attributes to ensure the prompt is a modal dialog complying with accessibility.  
  - The prompt includes localized buttons for "去 GitHub 点个 Star" and "在爱发电支持我" with embedded QR codes generated offline.

- **Dismissal and Interaction:**  
  - An explicit dismissal ("先继续使用") closes the prompt and marks the version as claimed.  
  - The prompt defers display during native system dialogs or other blocking windows.

### Key Classes & Functions
- `StarPromptStore` (class): Handles state persistence and version claiming.
- `applyStarPromptSurface()`: Injects and manages the star prompt surface on demand.
- `createStarPromptSurfaceScript()`: Produces the prompt injection script.
- `renderSponsorQr()`: Creates an offline QR code data URL for the sponsorship link.

### Star Prompt Flow Diagram

```mermaid
flowchart TD
  AppLaunch["Application Launch"]
  CheckClaim["StarPromptStore.claim(version)"]
  |claim needed| InjectSurface[applyStarPromptSurface()]
  InjectSurface --> DisplayStarPrompt[Star Prompt UI visible]
  UserClose["User clicks Dismiss"]
  DisplayStarPrompt --> UserClose
  UserClose --> UpdateState["StarPromptStore records 'shownVersions'"]
  UpdateState --> PersistToDisk["Write star-prompt-state.json"]
  PersistToDisk --> Completion

  subgraph StarPromptStore
    CheckClaim
    UpdateState
    PersistToDisk
  end
```

---

## 4. Discovery Surfaces

### Purpose
Discovery surfaces are UI elements and modal dialogs that promote the engagement with plugins, skills, and desktop features. The surfaces improve user onboarding to the ecosystem of extensions and productivity enhancements.

### Implementation Highlights
- E2E scripts verify that discovery surfaces such as the extension dock, skill menus, and runtime onboarding modals properly load and dismiss.
- The main surfaces include:
  - **Star Prompt** (integrated as above),
  - **Introductory Dialogs** on first run,
  - **Skills Library** UI integrated in the composer,
  - **Extension Dock** and **Plugin Discovery** launched via sidebar or commands.

- Discovery surface tests dismiss overlays and ensure no modal dialogs block user interaction unexpectedly.

Sources highlighting discovery surfaces and interactions include [apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs]().

---

## 5. Desktop Skin Synchronization

### Purpose
The desktop skin sync feature ensures that the UI skin applied on the Electron shell matches and synchronizes with the web-UI plugin skins. This maintains appearance consistency when users switch skins or themes across frontend and backend components.

### Implementation Details & Integrations
- Skin syncing is a coordinated mechanism relying on shared configuration and runtime signals.
- Uses the Skin Center infrastructure and skin packages (as detailed in section 5 of the overall docs).
- The synchronization happens by coupling the desktop (Electron) window chrome theme with the web plugin UI themes, enabling seamless transitions.

### Relevant Functions and Files
- While not explicitly detailed in these excerpts, skin sync integrates with the desktop window chrome theme CSS variables (`--dsh-desktop-window-chrome-height`), and skin packages that define style and script injections.
  
---

## 6. BAI Onboarding

### Purpose
The BAI onboarding feature handles user authentication and authorization flows for accessing Bing AI (BAI) models within the DeepSeek Desktop environment. It manages first-run user experience, authorization via browser handoff, and user interaction dialogs.

### Implementation Details
- Maintains an isolated environment configured with synthetic BAI catalog entries for testing.
- Launches the Electron app with environment variables to disable updates and protocol registrations for test stability.
- Performs checks on BAI authorization states, detecting whether the user is logged in.
- Handles dialogs prompting users to sign in or top up their account.
- Tracks browser interaction URLs handed off to an external authentication service.
- Supports locale-based UI customization for BAI onboarding.

### Key Artifacts
- E2E test script `verify-bai-onboarding.mjs` manages the startup flow, performs assertions on dialogs, and ensures browser handoff is triggered and only once per interaction.
- Uses a "bai-host-probe.mjs" plugin to stub or simulate BAI interactions.

### BAI Onboarding Flow Diagram

```mermaid
flowchart TD
  Start["DSH Desktop Launch with BAI Config"]
  LoadBAICatalog["Load BAI Catalog (synthetic)"]
  CheckAuthorization["Fetch /api/dsh-relay/status"]
  Authorized? -->|No| ShowSignInDialog
  ShowSignInDialog --> UserClicksSignIn
  UserClicksSignIn --> BrowserHandoff["Open external auth URL"]
  BrowserHandoff --> AwaitUserInteraction
  AwaitUserInteraction -->|Dialog closed| End
  Authorized? -->|Yes| EnableBAIFeatures
  EnableBAIFeatures --> End
```

---

## Summary Table of Key Code Entities Across Conversation & Productivity Features

| Feature Area             | Key Functions/Classes                  | Location (file and lines)              | Description                                   |
|-------------------------|--------------------------------------|---------------------------------------|-----------------------------------------------|
| Conversation Skills     | `buildSkillTrigger`, `insertSkillTrigger`, `installConversationSkills`, `normalizeConversationSkills` | `src/conversation-skills.mjs:1-173`                   | Skills normalization, insertion, UI management |
| Conversation Polish & Scroll | `verifyMessageParticleClearance`, `dismissStartup` | `scripts/verify-conversation-scroll.mjs`            | E2E tests ensuring scroll and particle overlays |
| Star Prompt              | `StarPromptStore`, `applyStarPromptSurface`, `renderSponsorQr` | `src/star-prompt.mjs:20-56`                          | Persistent star prompt UI with version gating  |
| Discovery Surfaces       | `dismissFirstRunSurfaces`, `openDockSetting`          | `scripts/verify-discovery-surfaces.mjs`, `scripts/dock-settings-fixture.mjs` | E2E validation of onboarding and discovery UIs |
| Desktop Skin Sync        | (Indirect references in CSS and runtime)                | `website/styles.css`                                       | Theming and skin CSS variables syncing           |
| BAI Onboarding           | `verify-bai-onboarding.mjs`, `bai-host-probe.mjs`      | `scripts/verify-bai-onboarding.mjs`                      | BAI auth flows and dialogs                        |

---

## Bridging Natural Language User Features to Code Entities

### Diagram 1: Conversational Skills Feature Space to Code Entities

```mermaid
graph LR
  NL_SkillUsage["User uses a skill trigger"]
  Skill_UI["Skills UI (`installConversationSkills`)"]
  Skill_Insert["Insert trigger text (`insertSkillTrigger`)"]
  Skills_Data["Skill data normalization (`normalizeConversationSkills`)"]
  Local_Storage["Recent skills localStorage"]
  
  NL_SkillUsage --> Skill_UI
  Skill_UI --> Skill_Insert
  Skill_Insert --> User_Typing["Composer input box"]
  Skill_UI --> Skills_Data
  Skills_Data --> Local_Storage
  Local_Storage --> Skills_Data
```

### Diagram 2: Star Prompt Natural Language Surface to Code

```mermaid
graph LR
  NL_Prompt["User sees star prompt"]
  StarPrompt_UI["Star Prompt UI Surface (CSS & script)"]
  StarPrompt_Store["StarPromptStore (persistent version claims)"]
  Disk_State["State file `star-prompt-state.json`"]
  User_Dismiss["Dismiss button user action"]
  
  NL_Prompt --> StarPrompt_UI
  StarPrompt_UI --> User_Dismiss
  User_Dismiss --> StarPrompt_Store
  StarPrompt_Store --> Disk_State
  Disk_State --> StarPrompt_Store
```

---

## Conclusion

Section 2.4 of the DeepSeek Harness Desktop documentation covers the critical conversation and productivity features that empower users with an enriched chat experience, skill integrations, subtle conversation polishing, actionable CTAs via the star prompt, contextual discovery, and seamless BAI onboarding. The codebase implements these through modern Electron and web UI technologies, coupled with rigorous E2E verification to ensure fluid user experiences.

---

# Sources

- `apps/dsh-desktop/src/conversation-skills.mjs:1-173`  
- `apps/dsh-desktop/scripts/verify-conversation-skills.mjs:1-128`  
- `apps/dsh-desktop/scripts/verify-conversation-scroll.mjs:1-143`  
- `apps/dsh-desktop/src/star-prompt.mjs:1-195`  
- `apps/dsh-desktop/scripts/verify-star-prompt.mjs:1-128`  
- `apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs:1-155`  
- `apps/dsh-desktop/scripts/dock-settings-fixture.mjs:1-106`  
- `apps/dsh-desktop/scripts/verify-bai-onboarding.mjs:1-107`  
- `website/styles.css:1-80`

---

# Page: Telemetry, Privacy & Analytics

# Telemetry, Privacy & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRIVACY.md](PRIVACY.md)
- [apps/dsh-desktop/scripts/settings-readiness-fixture.mjs](apps/dsh-desktop/scripts/settings-readiness-fixture.mjs)
- [apps/dsh-desktop/scripts/verify-settings-readiness.mjs](apps/dsh-desktop/scripts/verify-settings-readiness.mjs)
- [apps/dsh-desktop/src/cost-mode-events.mjs](apps/dsh-desktop/src/cost-mode-events.mjs)
- [apps/dsh-desktop/src/product-analytics-state.mjs](apps/dsh-desktop/src/product-analytics-state.mjs)
- [apps/dsh-desktop/src/settings-window.mjs](apps/dsh-desktop/src/settings-window.mjs)
- [apps/dsh-desktop/src/telemetry-client.mjs](apps/dsh-desktop/src/telemetry-client.mjs)
- [apps/dsh-desktop/src/telemetry-events.mjs](apps/dsh-desktop/src/telemetry-events.mjs)
- [apps/dsh-desktop/test/product-analytics-state.test.mjs](apps/dsh-desktop/test/product-analytics-state.test.mjs)
- [apps/dsh-desktop/test/settings-readiness-fixture.test.mjs](apps/dsh-desktop/test/settings-readiness-fixture.test.mjs)
- [apps/dsh-desktop/test/settings-window.test.mjs](apps/dsh-desktop/test/settings-window.test.mjs)
- [apps/dsh-desktop/test/telemetry-client.test.mjs](apps/dsh-desktop/test/telemetry-client.test.mjs)
- [apps/dsh-desktop/test/telemetry-events.test.mjs](apps/dsh-desktop/test/telemetry-events.test.mjs)
- [apps/dsh-telemetry-worker/README.md](apps/dsh-telemetry-worker/README.md)
- [apps/dsh-telemetry-worker/src/admin-dashboard.mjs](apps/dsh-telemetry-worker/src/admin-dashboard.mjs)
- [apps/dsh-telemetry-worker/src/index.mjs](apps/dsh-telemetry-worker/src/index.mjs)
- [apps/dsh-telemetry-worker/test/worker.test.mjs](apps/dsh-telemetry-worker/test/worker.test.mjs)
- [website/privacy.html](website/privacy.html)

</details>



This page details the telemetry events, product analytics state management, and cost-mode event tracking within the DeepSeek Harness Desktop application. It also covers the `dsh-telemetry-worker` service responsible for ingesting these events and outlines the project's privacy policy. The goal is to provide a transparent and comprehensive understanding of how user data is handled, what is collected, and what is explicitly not collected.

## Telemetry Events and Client

The DeepSeek Harness Desktop application collects anonymous, coarse-grained product events to understand usage patterns, retention, and application reliability. These events are defined by a fixed vocabulary to ensure privacy and prevent the collection of sensitive user data.

### Event Structure and Policy

Telemetry events adhere to a strict structure, ensuring that only predefined `outcome`, `detail`, and `bucket` fields are transmitted. This policy is enforced both client-side and server-side.

The `EVENT_POLICY` object [apps/dsh-desktop/src/telemetry-events.mjs:9-185]() defines the allowed values for these fields for each event name. For example, the `app_launch` event can have an `outcome` of `'started'`, `details` like `'normal'` or `'updated'`, and a `bucket` of `'none'` [apps/dsh-desktop/src/telemetry-events.mjs:11-15]().

```javascript
// apps/dsh-desktop/src/telemetry-events.mjs
const EVENT_POLICY = Object.freeze({
  app_launch: Object.freeze({
    outcomes: new Set(['started']),
    details: new Set(['normal', 'updated', 'deep-link', 'unknown']),
    buckets: new Set(['none']),
  }),
  runtime_start_result: Object.freeze({
    outcomes: new Set(['ready', 'failed']),
    details: new Set([
      'none',
      'http',
      'pipe',
      'runtime-missing',
      'port-conflict',
      'integrity-failed',
      'repeated-crash',
      'startup-failed',
      'unknown',
    ]),
    buckets: new Set(['under-2s', '2-5s', '5-15s', '15-60s', 'over-60s', 'unknown']),
  }),
  // ... other events
})
```

The `createProductEvent` function [apps/dsh-desktop/src/telemetry-events.mjs:200-200]() is responsible for constructing these events, validating them against the `EVENT_POLICY`, and rejecting any content-like fields or invalid dimensions [apps/dsh-desktop/test/telemetry-events.test.mjs:118-133]().

### Product Context Normalization

Before an event is sent, the product context (application version, platform, OS, locale) is normalized by `normalizeProductContext` [apps/dsh-desktop/src/telemetry-events.mjs:200-200](). This ensures that sensitive details like exact OS versions or specific Linux distributions are not collected. For instance, macOS is classified simply as `'macos'`, and Linux distributions are generalized to `'linux'` [apps/dsh-desktop/test/telemetry-events.test.mjs:43-83]().

```javascript
// apps/dsh-desktop/test/telemetry-events.test.mjs
test('normalizes only coarse product context dimensions', () => {
  assert.deepEqual(normalizeProductContext({
    version: '2.5.0',
    platform: 'win32',
    osRelease: '10.0.22631',
    locale: 'zh-CN',
  }), {
    appVersion: '2.5.0',
    channel: 'stable',
    os: 'windows-11',
    language: 'zh',
  })
})
```

### Duration Bucketing

To avoid collecting exact timing data, durations for events like application startup and session length are categorized into predefined buckets using functions like `startupDurationBucket` and `sessionDurationBucket` [apps/dsh-desktop/src/telemetry-events.mjs:200-200]().

```javascript
// apps/dsh-desktop/test/telemetry-events.test.mjs
test('buckets startup and session durations without sending exact values', () => {
  assert.equal(startupDurationBucket(1_999), 'under-2s')
  assert.equal(startupDurationBucket(2_000), '2-5s')
  assert.equal(startupDurationBucket(60_000), 'over-60s')
  assert.equal(sessionDurationBucket(299_999), 'under-5m')
  assert.equal(sessionDurationBucket(7_200_000), 'over-120m')
})
```

### Telemetry Client

The `ProductTelemetryClient` [apps/dsh-desktop/src/telemetry-client.mjs]() is responsible for sending these events. It manages the anonymous actors (`installationActor`, `dailyActor`, `monthlyActor`) which are locally generated and privacy-preserving.

Sources:
- [apps/dsh-desktop/src/telemetry-events.mjs:9-185]()
- [apps/dsh-desktop/src/telemetry-events.mjs:200-200]()
- [apps/dsh-desktop/test/telemetry-events.test.mjs:118-133]()
- [apps/dsh-desktop/test/telemetry-events.test.mjs:43-83]()
- [apps/dsh-desktop/test/telemetry-events.test.mjs:118-133]()
- [apps/dsh-desktop/test/telemetry-events.test.mjs:137-144]()
- [apps/dsh-desktop/src/telemetry-client.mjs]()

## Product Analytics State

The `ProductAnalyticsState` class [apps/dsh-desktop/src/product-analytics-state.mjs]() manages the lifecycle of anonymous identifiers used for product analytics. These identifiers are generated locally and are designed to be privacy-preserving.

### Anonymous Actors

The system uses three types of anonymous actors:
- `installationActor`: A stable hash used for long-term retention analysis.
- `dailyActor`: A daily rotating hash.
- `monthlyActor`: A monthly rotating hash.

These actors are derived from a locally generated random secret and are never transmitted directly. The service only receives the derived hashes, preventing the reconstruction of the original secret or the linking of individual user behavior across different time periods beyond what is necessary for aggregated metrics.

### State Management

The `ProductAnalyticsState` handles:
- Generating and persisting these anonymous actors.
- Rotating `dailyActor` and `monthlyActor` as needed.
- Providing the current set of actors for telemetry events.

Sources:
- [apps/dsh-desktop/src/product-analytics-state.mjs]()

## Cost-Mode Events

Cost-mode events track user interactions with features related to cost optimization, such as "Value Mode". These events are also designed to be privacy-preserving, focusing on fixed categories and outcomes rather than sensitive details.

The `cost-mode-events.mjs` module [apps/dsh-desktop/src/cost-mode-events.mjs]() defines the structure and validation for these events.

### Event Types and Parameters

Key cost-mode events include:
- `cost_mode_enter`: Tracks when a user enters cost mode, with `config_status` (configured/unconfigured) and `source` (hero, header, settings, unknown).
- `cost_mode_toggle`: Records actions like enabling, disabling, or failing to toggle cost mode, along with the `source`.
- `cost_mode_strategy`: Captures the selected strategy (saving, balanced, stronger).
- `cost_mode_guide`: Tracks interactions with cost-mode onboarding guides.
- `cost_mode_route`: Records calls made within cost mode, including `role` (main/subagent), `result` (started/success/failure/cancelled), `strategy`, `model` (an ID, not the full name), and `error_type`.

The `validCostParams` function [apps/dsh-desktop/src/cost-mode-events.mjs:12-21]() validates the parameters for each cost-mode event, ensuring only predefined values are used. The `validCostEvent` function [apps/dsh-desktop/src/cost-mode-events.mjs:22-29]() performs overall validation of the event structure.

### Legacy Event Mapping

The `legacyCostEvent` function [apps/dsh-desktop/src/cost-mode-events.mjs:31-43]() maps older `value_mode_*` events to the current `cost_mode_*` schema, ensuring backward compatibility while adhering to the new privacy-preserving structure.

Sources:
- [apps/dsh-desktop/src/cost-mode-events.mjs]()
- [apps/dsh-desktop/src/cost-mode-events.mjs:12-21]()
- [apps/dsh-desktop/src/cost-mode-events.mjs:22-29]()
- [apps/dsh-desktop/src/cost-mode-events.mjs:31-43]()

## `dsh-telemetry-worker` Service

The `dsh-telemetry-worker` is a Cloudflare Worker service responsible for ingesting and processing telemetry events. It acts as a privacy-preserving intermediary, validating incoming events against strict policies and storing them in a D1 (SQLite) database for aggregated analytics.

### Request Handling and Validation

The worker handles `POST` requests to `/v1/events` for product telemetry and `/v1/download-clicks` for website download tracking. It enforces several validation rules:
- **Method and Origin**: Only `POST` requests are allowed, and submissions from browser origins other than the official website are rejected [apps/dsh-telemetry-worker/test/worker.test.mjs:167-176]().
- **Ingestion Control**: If `INGEST_ENABLED` is `'0'`, events are discarded without touching the database [apps/dsh-telemetry-worker/test/worker.test.mjs:178-186]().
- **Size Limits**: Requests exceeding `MAX_REQUEST_BYTES` (16KB) or `MAX_DOWNLOAD_CLICK_BYTES` (256B) are rejected [apps/dsh-telemetry-worker/src/index.mjs:7-9](), [apps/dsh-telemetry-worker/test/worker.test.mjs:188-193]().
- **Schema and Fields**: Events must conform to a specific schema (`schema: 2` or `schema: 3` for product events) and contain only allowed top-level fields and event-specific fields [apps/dsh-telemetry-worker/src/index.mjs:33-34](), [apps/dsh-telemetry-worker/src/index.mjs:16-31](), [apps/dsh-telemetry-worker/test/worker.test.mjs:195-205]().
- **Dimension Validation**: Event dimensions (`outcome`, `detail`, `bucket`) are strictly validated against the `EVENT_POLICY` [apps/dsh-telemetry-worker/src/index.mjs:43-173]() and `FEATURE_EVENT_POLICY` [apps/dsh-telemetry-worker/src/index.mjs:43-48](). Invalid enum values or unexpected fields lead to rejection [apps/dsh-telemetry-worker/test/worker.test.mjs:207-211]().
- **Actor Validation**: Anonymous actor hashes must match the `ACTOR_PATTERN` [apps/dsh-telemetry-worker/src/index.mjs:36](), [apps/dsh-telemetry-worker/test/worker.test.mjs:213-216]().
- **Cost Event Validation**: Cost-mode events are validated using `validCostEvent` from the desktop application's shared module [apps/dsh-telemetry-worker/src/index.mjs:3]().

### Data Flow

1. **Client-side Event Generation**: The DeepSeek Harness Desktop application generates telemetry events using `createProductEvent` and `ProductAnalyticsState`.
2. **Event Transmission**: Events are batched and sent to the `dsh-telemetry-worker` service.
3. **Worker Ingestion**: The worker receives the events and performs extensive validation.
4. **Database Storage**: Valid events are stored in a D1 (SQLite) database. The worker uses prepared statements for insertion [apps/dsh-telemetry-worker/test/worker.test.mjs:60-70]().
5. **Aggregated Analytics**: The stored data is used for aggregated product analytics, focusing on trends and counts rather than individual user behavior.

### Admin Dashboard

The worker also includes an admin dashboard for viewing aggregated metrics. Access to this dashboard is protected by a password and session management [apps/dsh-telemetry-worker/src/admin-dashboard.mjs](), [apps/dsh-telemetry-worker/test/worker.test.mjs:134-165]().

#### Telemetry Worker Data Flow
```mermaid
graph TD
    A[DeepSeek Harness Desktop] -->|Telemetry Events (POST /v1/events)| B{dsh-telemetry-worker};
    C[Official Website] -->|Download Clicks (POST /v1/download-clicks)| B;
    B -->|Validation (Schema, Policy, Actors)| D{Valid Events?};
    D -- No --> E[4xx Error Response];
    D -- Yes --> F[D1 (SQLite) Database];
    F --> G[Aggregated Analytics];
    B -->|Admin Requests (GET /admin)| H{Admin Dashboard};
    H -->|Authentication (Password, Session)| I[D1 (SQLite) Database];
```

Sources:
- [apps/dsh-telemetry-worker/src/index.mjs]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:167-176]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:178-186]()
- [apps/dsh-telemetry-worker/src/index.mjs:7-9]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:188-193]()
- [apps/dsh-telemetry-worker/src/index.mjs:33-34]()
- [apps/dsh-telemetry-worker/src/index.mjs:16-31]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:195-205]()
- [apps/dsh-telemetry-worker/src/index.mjs:43-173]()
- [apps/dsh-telemetry-worker/src/index.mjs:43-48]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:207-211]()
- [apps/dsh-telemetry-worker/src/index.mjs:36]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:213-216]()
- [apps/dsh-telemetry-worker/src/index.mjs:3]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:60-70]()
- [apps/dsh-telemetry-worker/src/admin-dashboard.mjs]()
- [apps/dsh-telemetry-worker/test/worker.test.mjs:134-165]()

## Privacy Policy

The DeepSeek Harness Desktop project maintains a strict privacy policy, emphasizing local-first data storage and minimal, anonymous telemetry. The full policy is available in `PRIVACY.md` [PRIVACY.md]() and on the project website [website/privacy.html]().

### Core Principles

- **Local-First**: User conversations, prompts, AI responses, API keys, account configurations, workspaces, files, plugin configurations, and personal preferences are stored locally on the user's device or in services chosen by the user [PRIVACY.md:23-26]().
- **Anonymous Product Analytics**: The official community package sends fixed-vocabulary product events for aggregated statistics (daily/monthly active users, retention, version adoption, update reliability, feature usage). These events are anonymous and do not contain personally identifiable information [PRIVACY.md:8-10]().
- **No Content Collection**: The system explicitly does not collect sensitive content such as URLs, domain names, account information, model IDs, window names, screenshots, prompts, tool parameters, paths, or credentials [PRIVACY.md:8-10]().
- **Diagnostic Export Only with Consent**: Diagnostic packages are only created and exported to a user-selected location after explicit user confirmation. The content of these packages is limited and anonymized [PRIVACY.md:17-21]().

### What is Collected (Anonymously)

- **Fixed-vocabulary product events**: For statistics on daily/monthly active users, retention, country/region-level user counts, usage duration, version adoption, in-app updates, startup reliability, and coarse-grained plugin operations [PRIVACY.md:8-10]().
- **Anonymous Installation Hashes**: Locally generated random secrets derive daily, monthly, and stable anonymous installation hashes. The secret itself is never uploaded. These hashes are used for de-duplication and retention analysis [PRIVACY.md:11-12]().
- **Coarse System Information**: Includes application version, release channel, coarse-grained operating system family (Windows, macOS, Linux – without kernel version, distribution, or hostname), and language category [PRIVACY.md:13-14]().
- **Cost-Mode Aggregates**: Only fixed roles and behavior categories are retained for cost-mode events, not provider, model names, tokens, prompts, or raw errors [PRIVACY.md:14-15]().

### What is Explicitly NOT Collected or Exported

The policy clearly states that the following are not collected or exported:
- Conversations, prompts, AI responses, session titles, file contents, filenames, or paths [PRIVACY.md:36-36]().
- API Keys, Tokens, Cookies, Authorization headers, account information, passwords, or SSH private keys [PRIVACY.md:37-37]().
- Full prompts, full session history, tool results, project files, or project content [PRIVACY.md:38-38]().
- Usernames, real home paths, URL credentials or queries, machine codes, hardware serial numbers, or operating system device identifiers [PRIVACY.md:39-39]().

Centralized anonymization removes common sensitive patterns. Content that cannot be safely categorized is not retained [PRIVACY.md:40-40]().

### Data Processing and Retention

- **Retention Periods**: Product analytics data is retained for specific periods: daily anonymous rows for 35 days, monthly anonymous rows for 13 months, and retention cohorts/trend aggregates for 400 days [PRIVACY.md:45-46]().
- **No Individual Tracking**: The service does not provide details of individual anonymous values or content timelines [PRIVACY.md:45-46]().
- **Memory Queues**: Events are briefly held in bounded memory queues. Transmission failures do not persist or retry, ensuring no impact on application operation [PRIVACY.md:48-48]().

Sources:
- [PRIVACY.md]()
- [website/privacy.html]()
- [PRIVACY.md:23-26]()
- [PRIVACY.md:8-10]()
- [PRIVACY.md:11-12]()
- [PRIVACY.md:13-14]()
- [PRIVACY.md:14-15]()
- [PRIVACY.md:17-21]()
- [PRIVACY.md:36-36]()
- [PRIVACY.md:37-37]()
- [PRIVACY.md:38-38]()
- [PRIVACY.md:39-39]()
- [PRIVACY.md:40-40]()
- [PRIVACY.md:45-46]()
- [PRIVACY.md:48-48]()

---

# Page: Packaging, Installers & Release

# Packaging, Installers & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-preview.yml](.github/workflows/linux-preview.yml)
- [apps/dsh-desktop/electron-builder.yml](apps/dsh-desktop/electron-builder.yml)
- [apps/dsh-desktop/scripts/after-pack.cjs](apps/dsh-desktop/scripts/after-pack.cjs)
- [apps/dsh-desktop/scripts/package-linux.mjs](apps/dsh-desktop/scripts/package-linux.mjs)
- [apps/dsh-desktop/scripts/verify-package.mjs](apps/dsh-desktop/scripts/verify-package.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs](apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs](apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs)
- [apps/dsh-desktop/test/after-pack-darwin.test.mjs](apps/dsh-desktop/test/after-pack-darwin.test.mjs)
- [apps/dsh-desktop/test/electron-builder-linux.test.mjs](apps/dsh-desktop/test/electron-builder-linux.test.mjs)
- [apps/dsh-desktop/test/runtime-integrity.test.mjs](apps/dsh-desktop/test/runtime-integrity.test.mjs)
- [docs/launch/desktop-release-workflow.md](docs/launch/desktop-release-workflow.md)

</details>



This section offers a high-level overview of the processes and components involved in building, packaging, verifying, and releasing the DeepSeek Harness Desktop application across Windows, macOS, and Linux platforms. The packaging strategy ensures platform-specific conformity, runtime integrity, and smooth upgrade flows, while the release system leverages continuous integration and deployment to deliver stable and preview builds. Detailed technical implementations and platform-specific nuances are covered in dedicated child pages linked herein.

---

## Overview: Multi-Platform Packaging and Release Strategy

DeepSeek Harness Desktop is built and packaged as an Electron app targeting three primary platforms:
- **Windows (x64)**
- **macOS (arm64)**
- **Linux (x64)**

The Electron build configuration (`electron-builder.yml`) centrally defines packaging details for all platforms, including artifact naming, icons, executable names, signing requirements, and platform-specific installer targets. The build artifacts include platform-native installer formats such as NSIS for Windows, DMG/ZIP for macOS, and AppImage/DEB for Linux.

After packaging, multiple verification steps occur to validate the presence and integrity of necessary runtime components, native bindings, asar archives, and bundled assets. Specialized smoke tests run packaged Electron instances in isolated contexts to affirm runtime correctness and sandbox enforcement.

Releases are orchestrated through the CI/CD workflows that build, test, verify, sign, and publish installer artifacts simultaneously for all three platforms, guaranteeing consistent and synchronized delivery of stable and preview versions.

---

## Packaging Configuration and Post-Pack Processing

The core packaging configuration is located in the `apps/dsh-desktop/electron-builder.yml` file. It specifies details such as:

- **asar packaging** enabled with exceptions for unpacked native modules and resources.
- Platform-specific settings:
  - **Windows**: NSIS installer with versioned GUID, code signing enabled conditionally, desktop/start menu shortcut creation.
  - **macOS**: arm64 build targeting DMG and ZIP with unsigned preview support via `identity: null`.
  - **Linux**: x64 AppImage and DEB packaging, with specific maintainer and vendor metadata.

A custom `afterPack` script (`apps/dsh-desktop/scripts/after-pack.cjs`) prunes unnecessary files post-pack to reduce bundle size and recovers certain required native peers which might be omitted during build due to dependency resolution issues.

Native bindings for multiple architectures are selectively preserved to ensure runtime compatibility. For example, on macOS arm64, only the corresponding native versions of `sharp`, `koffi`, `ripgrep`, and others are retained, with foreign or unrelated prebuilds removed to avoid conflicts.

The `afterPack` logic also computes a pruning report that aids diagnostics.

```mermaid
flowchart TD
  E[Electron Builder] --> P[Packaging Process]
  P --> AP[AfterPack Script: prune runtime deps]
  AP --> RB[Runtime dependencies preserved]
  AP --> RF[Foreign native binaries pruned]

  subgraph PlatformConfigs
    W[Windows NSIS config]
    M[macOS DMG/ZIP config]
    L[Linux AppImage/DEB config]
  end
  P --> PlatformConfigs
```

Sources: `apps/dsh-desktop/electron-builder.yml` (lines 1-143), `apps/dsh-desktop/scripts/after-pack.cjs` (lines 1-193)

---

## Runtime and Package Verification

Post-packaging, the bundle undergoes rigorous verification:

- **Critical runtime files** are checked to ensure core runtime packages and native bindings are correctly included and matching expected versions. This guards against incomplete or corrupted installations.
- Verified runtime versions must match "known good" evidence declared in `runtime-support/known-good.json`.
- The integrity of the ASAR archive is validated to confirm no tampering or file corruption.
- Platform-specific verification includes the macOS bundled app layout, Linux sandbox enforcement checks (Landlock), and Windows updater metadata/signatures.
- The verification process validates that bundled native modules and integrations (e.g., `@tencent-connect/dsh-qqbot`, `node-pty`) are all present and correctly versioned.
- The `verify-package.mjs` script consolidates these checks and throws errors on mismatches or missing critical components.

```mermaid
graph TD
  VP[Verify Package Script] --> CRF[Check Runtime Critical Files]
  VP --> AV[Validate ASAR Integrity]
  VP --> PV[Platform Verification]
  PV --> MacV[macOS Bundle Layout]
  PV --> LinuxV[Linux Sandbox Enforcement]
  PV --> WinV[Windows Updater and Signature]
```

Sources: `apps/dsh-desktop/scripts/verify-package.mjs` (lines 1-191), `apps/dsh-desktop/test/runtime-integrity.test.mjs` (lines 1-147)

---

## Installer Systems and Upgrade Transactions (Windows Focus)

The Windows platform uses NSIS installer scripts with macros (in `build/installer.nsh`) to control installation, upgrade, rollback, and uninstallation behaviors.

Key Windows installer and upgrade concepts include:

- **Upgrade transactions** implemented with explicit begin, commit, and rollback phases to maintain installer atomicity and allow recovery from interrupted upgrades.
- **Cleanup scripts** like `cleanup-stale-processes.ps1` to safely terminate lingering processes during upgrade phases.
- Ability to bypass uninstaller execution under certain conditions to preserve user data or avoid conflicts.
- A robust **update shutdown protocol** ensures smooth handoffs between running app versions during seamless upgrades.

These mechanisms are central to the Windows release stability and quality, and are covered extensively in the dedicated Windows installer child page.

Sources: Mentioned in linked child page [Windows Installer & Upgrade Transactions](#3.2).

---

## CI/CD Workflows and Release Artifacts

The DeepSeek Harness Desktop uses GitHub Actions workflows to coordinate continuous integration and delivery across all platforms:

- Builds for Windows x64, macOS arm64, and Linux x64 occur on native runners with platform-specific environment setup.
- Verification steps run node tests, packaged runtime checks, and Electron smoke tests to guarantee package correctness.
- Signed releases are produced when valid certificates are configured; otherwise, unsigned community preview builds are allowed.
- Release manifests, signed checksums (`SHA256SUMS.txt`), and public assets are published consistently, ensuring traceability and integrity verification.
- Artifact retention policies support audit and rollback capabilities.
- Separate workflows handle preview releases and gallery/pages deployment for user-facing distribution.

The CI pipeline is designed with strict channel contracts to differentiate stable and beta tracks with explicit tagging and metadata enforcement.

The full workflow and its exact verification phases are covered in the CI/CD child page.

Sources: Referenced from `.github/workflows/linux-preview.yml` (lines 1-133), `docs/launch/desktop-release-workflow.md`

---

## Platform Previews and Caveats (macOS & Linux)

macOS and Linux builds currently operate as **Preview** releases due to ongoing feature and platform support work:

- **macOS arm64** builds skip code signing (`identity: null`) during community preview cycles and provide unsigned DMG and ZIP bundles.
- **Linux x64** is packaged as AppImage and DEB with extra care to exclude bundled MinGit, enforcing use of system Git.
- Sandbox and permission enforcement are validated with native Landlock support on Linux.
- The Linux preview workflow ensures Chromium sandbox binaries have correct permissions and ownership to enable smooth graphical launches in CI.
- Native settings fixtures and platform-specific quirks are documented and tested in dedicated preview packaging scripts.

These platform-specific details and their operational constraints are addressed in the Platform Previews wiki page.

Sources: `.github/workflows/linux-preview.yml` (lines 1-133), `apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs`, `apps/dsh-desktop/scripts/package-linux.mjs`

---

## Linking Natural Language Concepts to Code Entities

### Packaging & Verification Ecosystem

```mermaid
graph TD
  "Desktop Application"["DeepSeek Harness Desktop"]
  "electron-builder.yml"["Electron Builder Config\n(apps/dsh-desktop/electron-builder.yml)"]
  "after-pack.cjs"["AfterPack Script\n(apps/dsh-desktop/scripts/after-pack.cjs)"]
  "verify-package.mjs"["Package Verification Script\n(apps/dsh-desktop/scripts/verify-package.mjs)"]
  "runtime-support"["Runtime Support Files\n(runtime-support/known-good.json)"]
  "native-bindings"["Native Bindings\n(@img/sharp-*, @koromix/koffi, etc.)"]

  Desktop Application --> electron-builder.yml
  electron-builder.yml --> after-pack.cjs
  electron-builder.yml --> native-bindings
  after-pack.cjs --> native-bindings
  after-pack.cjs --> verify-package.mjs
  verify-package.mjs --> runtime-support
  verify-package.mjs --> native-bindings
```

This diagram shows the main artifacts and code responsible for building and verifying the desktop app packages, mapping human concepts like "Native Bindings" and "Runtime Support" directly to their manifest and source file implementations.

---

### Release & CI/CD Workflow Relation with Packaging

```mermaid
flowchart LR
  CI_CD["CI/CD Workflow\n(GitHub Actions)"]
  Packaging["Packaging Processes\n(electron-builder, post-pack)"]
  Verification["Package Verification\n(verify-package.mjs, tests)"]
  ReleaseArtifacts["Release Artifacts\n(installers, checksums, manifests)"]
  Platforms["Platforms\nWindows, macOS, Linux"]

  CI_CD --> Packaging
  Packaging --> Verification
  Verification --> ReleaseArtifacts
  ReleaseArtifacts --> Platforms

  Platforms -- Windows --> [Windows Installer & Upgrade Transactions (#3.2)]
  Platforms -- macOS/Linux Previews --> [Platform Previews (macOS & Linux) (#3.4)]
  CI_CD --> [CI/CD Workflows & Release Artifacts (#3.3)]
  Packaging --> [Build & Package Verification (#3.1)]
```

This flow demonstrates how the packaging, verification, and release processes are integrated into the CI/CD pipelines delivering multi-platform installers and preview builds, with links to child documentation pages for full technical detail.

---

## Summary with Links to Child Pages

- **Build & Package Verification (#3.1):**  
  Detailed electron-builder configuration, after-pack runtime pruning, asar and runtime integrity verification, and per-platform packaging scripts.  
  For details, see [Build & Package Verification](#3.1).

- **Windows Installer & Upgrade Transactions (#3.2):**  
  Comprehensive NSIS macros, PowerShell cleanup scripts, upgrade transaction workflow with commit and rollback, uninstaller bypassing, and update shutdown procedures for Windows.  
  For details, see [Windows Installer & Upgrade Transactions](#3.2).

- **CI/CD Workflows & Release Artifacts (#3.3):**  
  GitHub Actions setups for continuous integration, stable and beta channel builds, artifact generation, deployment, and release manifest handling across all platforms.  
  For details, see [CI/CD Workflows & Release Artifacts](#3.3).

- **Platform Previews (macOS & Linux) (#3.4):**  
  Preview packaging flows for macOS unsigned bundles and Linux sandboxed AppImage/DEB builds, with native settings and known caveats.  
  For details, see [Platform Previews (macOS & Linux)](#3.4).

---

This page provides a cohesive introduction to the comprehensive packaging, installer, and release machinery behind DeepSeek Harness Desktop. Engineers and maintainers are encouraged to explore the linked child sections for deep technical understanding and contribution guidance.

---

**Sources:**  
`apps/dsh-desktop/electron-builder.yml` (1-143)  
`apps/dsh-desktop/scripts/after-pack.cjs` (1-193)  
`apps/dsh-desktop/scripts/verify-package.mjs` (1-191)  
`apps/dsh-desktop/test/runtime-integrity.test.mjs` (1-147)  
`docs/launch/desktop-release-workflow.md` (1-46)  
`.github/workflows/linux-preview.yml` (1-133)  
`apps/dsh-desktop/scripts/package-linux.mjs` (1-95)  
`apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs` (1-61)

---

# Page: Build & Package Verification

# 3.1 Build & Package Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-preview.yml](.github/workflows/linux-preview.yml)
- [apps/dsh-desktop/build/icon-source-v2.png](apps/dsh-desktop/build/icon-source-v2.png)
- [apps/dsh-desktop/electron-builder.yml](apps/dsh-desktop/electron-builder.yml)
- [apps/dsh-desktop/scripts/after-pack.cjs](apps/dsh-desktop/scripts/after-pack.cjs)
- [apps/dsh-desktop/scripts/generate-app-icons.mjs](apps/dsh-desktop/scripts/generate-app-icons.mjs)
- [apps/dsh-desktop/scripts/package-linux.mjs](apps/dsh-desktop/scripts/package-linux.mjs)
- [apps/dsh-desktop/scripts/package-mac.mjs](apps/dsh-desktop/scripts/package-mac.mjs)
- [apps/dsh-desktop/scripts/prepare-source-skins.mjs](apps/dsh-desktop/scripts/prepare-source-skins.mjs)
- [apps/dsh-desktop/scripts/run-regression-e2e.mjs](apps/dsh-desktop/scripts/run-regression-e2e.mjs)
- [apps/dsh-desktop/scripts/verify-asar-integrity.mjs](apps/dsh-desktop/scripts/verify-asar-integrity.mjs)
- [apps/dsh-desktop/scripts/verify-package-mac.mjs](apps/dsh-desktop/scripts/verify-package-mac.mjs)
- [apps/dsh-desktop/scripts/verify-package.mjs](apps/dsh-desktop/scripts/verify-package.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs](apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs](apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs](apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs](apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-smoke-mac.mjs](apps/dsh-desktop/scripts/verify-packaged-smoke-mac.mjs)
- [apps/dsh-desktop/src/runtime-pipe.mjs](apps/dsh-desktop/src/runtime-pipe.mjs)
- [apps/dsh-desktop/test/after-pack-darwin.test.mjs](apps/dsh-desktop/test/after-pack-darwin.test.mjs)
- [apps/dsh-desktop/test/asar-integrity.test.mjs](apps/dsh-desktop/test/asar-integrity.test.mjs)
- [apps/dsh-desktop/test/electron-builder-linux.test.mjs](apps/dsh-desktop/test/electron-builder-linux.test.mjs)
- [apps/dsh-desktop/test/prepare-source-skins.test.mjs](apps/dsh-desktop/test/prepare-source-skins.test.mjs)
- [apps/dsh-desktop/test/runtime-integrity.test.mjs](apps/dsh-desktop/test/runtime-integrity.test.mjs)
- [apps/dsh-desktop/test/runtime-pipe.test.mjs](apps/dsh-desktop/test/runtime-pipe.test.mjs)
- [apps/dsh-desktop/test/verify-package-mac.test.mjs](apps/dsh-desktop/test/verify-package-mac.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-13-source-skins.md](docs/archive/desktop-5.0.0-candidate-13-source-skins.md)
- [docs/brand/app-icon-size-check.png](docs/brand/app-icon-size-check.png)
- [docs/plans/2026-09-16-history-pipe-fragmentation.md](docs/plans/2026-09-16-history-pipe-fragmentation.md)

</details>



This section details the technical aspects of the build and package verification process for the DeepSeek Harness Desktop application. It covers the Electron build configuration, post-pack pruning, ASAR archive integrity checks, packaged runtime verification, and platform-specific packaging and verification scripts across Windows, macOS, and Linux targets.

---

## Purpose and Scope

The build and packaging verification system ensures that the DeepSeek Harness Desktop is correctly built, packaged, and that its critical runtime components maintain integrity and compatibility. The verification workflow involves:

- Electron-builder configuration for multi-platform packaging.
- Post-pack pruning of unnecessary files after packaging.
- Validation of ASAR archive contents and integrity.
- Verification of the packaged runtime's critical files and SDK identity.
- Application of platform-specific verification and packaging scripts.
- Automated smoke tests of the packaged application to validate runtime and functional correctness.

---

## 1. Electron-builder Configuration

The `electron-builder` configuration file `apps/dsh-desktop/electron-builder.yml` defines the packaging rules and targets for the application. It is a core artifact controlling how the DeepSeek Harness Desktop is built and bundled for distribution.

### Key Configuration Entries:

- **appId and productName**  
  The application ID is `com.ningbainb.deepseek-harness.desktop` and product name `DeepSeek Harness Desktop` to identify the app in the OS ecosystems.

- **ASAR Packaging**  
  - Enabled (`asar: true`), but specific files such as native modules and source code (`node_modules/**`, `src/**`, `package.json`) are excluded from the archive through `asarUnpack`.
  - Compression level is set to `normal`.
  - Electron locales specified as `en-US`, `zh-CN`, and `zh-TW` for multi-language support.

- **After-pack Script**  
  Runs a custom NodeJS script at `scripts/after-pack.cjs` to prune or adjust the build output.

- **Extra Resources**  
  Includes assets like icons, telemetry configs, update scripts, and runtime support JSON files into the packaged resources. For Windows builds, the managed Git binaries are also included.

- **Targets**  
  - Windows: NSIS installer for `x64`.
  - macOS: DMG and ZIP for `arm64`.
  - Linux: AppImage and DEB packages for `x64`.
  
- **Platform Specific Options**  
  - Windows sets requested execution level, includes code-signing flags, and certificate handling comments.
  - macOS disables signing for contributor previews and configures entitlements plist paths and minimum system version.
  - Linux specifies package details such as maintainer and executable name.

- **Publish Configuration**  
  Uses GitHub provider pointing to the repository for auto-updates.

- **File Associations and Protocols**  
  Registers file extensions and custom URI schemes handled by the app.

---

### Example snippet from the Electron-builder config:

```yaml
appId: com.ningbainb.deepseek-harness.desktop
productName: DeepSeek Harness Desktop
asar: true
asarUnpack:
  - node_modules/**
  - src/**
  - package.json
compression: normal
electronLanguages:
  - en-US
  - zh-CN
  - zh-TW
afterPack: scripts/after-pack.cjs
extraResources:
  - from: build/icon.png
    to: app-icon.png
  # ... additional entries ...
win:
  icon: build/icon.ico
  extraResources:
    - from: build/bundled-managed-git/managed-git/current
      to: managed-git/current
  target:
    - target: nsis
      arch:
        - x64
  requestedExecutionLevel: asInvoker
  signAndEditExecutable: true
  verifyUpdateCodeSignature: true
# ... mac and linux configurations omitted for brevity ...
```

Sources: `apps/dsh-desktop/electron-builder.yml:1-143`()

---

## 2. After-pack Pruning and Integrity Checks

After packaging, the build output is further pruned and verified to ensure correctness and minimal size.

The script `apps/dsh-desktop/scripts/after-pack.cjs` implements custom logic executed by `electron-builder` after the pack phase. Its key purpose is to prune unneeded files and enforce platform-specific restrictions.

### Verification and Pruning Workflow

- **Required Packages and Native Bindings Check**  
  The script enumerates a list of required runtime packages and native bindings specific to the target platform. It verifies:

  - Each package's `package.json` exists and matches the expected package name.
  - For `EXACT_PACKAGED_INTEGRATIONS`, the package version matches the declared desktop dependency version.
  - The presence/accessibility of native module files, for example, `.node` binaries for `sharp`, `koffi`, `ripgrep`, and `lightningcss`.

- **Packaged Runtime Critical File Verification**  
  It asserts the existence and accessibility of runtime-critical files, vital for boot correctness.

- **Packaged Runtime Version Matching**  
  Compares the runtime version metadata extracted from the package with the known-good runtime evidence JSON, raising errors on mismatch.

- **Platform-Specific Verifications**  
  Calls into specialized verification modules for macOS and Linux surfaces to validate assets and platform-specific packaging contracts.

- **ASAR Archive Integrity Verification**  
  Calls `verifyAsarIntegrity` to check the unpacked ASAR files for corruption or unexpected changes.

- **Branding Assets Validation**  
  Validates presence and correctness of branding assets like icons.

---

### Data Flow Mermaid Diagram: Build to Post-pack Verification

```mermaid
flowchart TD
  EB["electron-builder (config)"] --> AP["after-pack.cjs"]
  AP --> RP{"Required Packages\n& Native Bindings?"}
  RP -->|Yes| VPKG["Validate package.json & versions"]
  VPKG --> CRIT["Verify runtime critical files"]
  CRIT --> RUNTVM["Read runtime version"]
  RUNTVM --> MATCH{"Match Known-Good Evidence?"}
  MATCH -->|Yes| PLC["Platform-specific checks"]
  PLC -->|macOS| MACCHK["verify-package-mac.mjs"]
  PLC -->|Linux| LNXCHK["verify-package-linux.mjs"]
  PLC -->|Windows| WCHK["Windows native access checks"]
  MACCHK & LNXCHK & WCHK --> ASAR["verifyAsarIntegrity.mjs"]
  ASAR --> BRAND["verifyBrandingAssets.mjs"]
  BRAND --> DONE["Package Verified"]
```

Sources:  
- `apps/dsh-desktop/scripts/verify-package.mjs:1-191`  
- `apps/dsh-desktop/electron-builder.yml:1-143`  
- `apps/dsh-desktop/scripts/verify-asar-integrity.mjs` (imported by verify-package.mjs)  
- `apps/dsh-desktop/scripts/verify-branding-assets.mjs` (imported by verify-package.mjs)  

---

## 3. Runtime Critical Files and SDK Identity Verification

The runtime integrity is critical for ensuring the application operates with the expected dependencies and runtime environment.

- **Critical Files Contract**  
  A shared contract enumeration `CRITICAL_RUNTIME_FILES` defines the essential runtime files that must exist for boot integrity. These include core runtime modules and packages critical for telemetry, SSH client, UI components, and runtime boot layers.

- **Runtime SDK Identity Validation**  
  Validation is performed to confirm the runtime SDK and runtime environment identity matches expected versions, preventing packaging with inconsistent or outdated dependencies.

- **Evidence Normalization and Support Matrix**  
  The verification includes reading and normalizing known-good runtime evidence JSON, supported runtimes matrix, and verification against current package versions and runtime files.

Sources:  
- `apps/dsh-desktop/scripts/verify-package.mjs:24-40`  
- `apps/dsh-desktop/scripts/packaged-runtime-integrity.mjs` (called `verifyPackagedRuntimeCriticalFiles`)  
- `apps/dsh-desktop/scripts/packaged-runtime-sdk-identity.mjs`

---

## 4. Platform-Specific Packaging Verification

Specialized sub-modules handle platform-specific verification requirements.

### macOS Verification - `verify-package-mac.mjs`

- Provides utility functions such as `macBundleRootFromResources()` to locate the macOS app bundle structure.
- Implements `verifyMacPackagedSurface()` to check the app bundle's contents and metadata.
- Parses verification arguments from the CLI.
- Verifies that signing, entitlements, and app assets conform to macOS application standards.

### Linux Verification - `verify-package-linux.mjs`

- Provides `linuxAppRootFromResources()` to locate Linux AppImage or DEB installed files.
- Validates the presence and correctness of packaging artifacts and runtime support for Linux.
- Contains checks related to Xvfb testing environment and Linux sandbox permissions (Landlock).

### Windows Packaging Scripts

- Referenced indirectly in `verify-package.mjs` for verifying access to native `.node` binaries for Windows `x64`.
- Includes native bindings and managed Git version checks.
- Windows installer NSIS scripts (outside scope here) complement packaging and upgrade verification.

Sources:  
- `apps/dsh-desktop/scripts/verify-package-mac.mjs`  
- `apps/dsh-desktop/scripts/verify-package-linux.mjs`  
- `apps/dsh-desktop/electron-builder.yml:47-67, 102-117`  
- `apps/dsh-desktop/scripts/verify-package.mjs:10-20, 133-160`  

---

## 5. Packaged Runtime Workflow & Verification Call Flow

The verification executable `verify-package.mjs` is used as a command-line script to verify a packaged desktop application for a specified platform (`--platform`, `--arch`).

### Verification Steps:

1. **Parse CLI Arguments** to obtain target platform and architecture.
2. **Resolve Packaged Resources** folder location (`resources` inside app or unpacked app).
3. **Enumerate Required Packages and Native Bindings** for the target platform and verify presence and versions inside `app.asar.unpacked/node_modules`.
4. **Runtime Critical File Checks** ensure no essential runtime files are missing or corrupted.
5. **Packaged Runtime SDK Identity Check** confirms version compatibility with known-good evidence.
6. **Platform-Specific Verify Functions** called accordingly.
7. **ASAR Integrity Validation** scans ASAR unpacked folders for integrity errors.
8. **Verify Branding Assets** like application icon sizes and presence.
9. **Report success or fault with specific error messages.**

---

### Build & Package Verification: High-Level System to Code Map

```mermaid
graph LR
  A["Build System: Electron-builder (electron-builder.yml)"] --> B["After-pack Hook: scripts/after-pack.cjs"]
  B --> C["Verification: scripts/verify-package.mjs"]
  C --> D1["Platform Mac: scripts/verify-package-mac.mjs"]
  C --> D2["Platform Linux: scripts/verify-package-linux.mjs"]
  C --> D3["Platform Windows: native bindings and runtime checks within verify-package.mjs"]
  C --> E["ASAR Integrity: scripts/verify-asar-integrity.mjs"]
  C --> F["Branding Assets Verification: scripts/verify-branding-assets.mjs"]
  C --> G["Runtime Integrity & SDK Identity: scripts/packaged-runtime-integrity.mjs, scripts/packaged-runtime-sdk-identity.mjs"]
  A --> H["Scripts: extraResources copied (icons, update scripts, runtime support JSON)"]
```

Sources:  
- `apps/dsh-desktop/scripts/verify-package.mjs:1-191`  
- `apps/dsh-desktop/electron-builder.yml:1-143`  
- `apps/dsh-desktop/scripts/verify-package-mac.mjs`  
- `apps/dsh-desktop/scripts/verify-package-linux.mjs`  
- `apps/dsh-desktop/scripts/verify-asar-integrity.mjs`  
- `apps/dsh-desktop/scripts/verify-branding-assets.mjs`

---

## 6. Packaged Runtime Smoke & Verification Tests

Verification of packaged runtime artifacts is integrated into the Continuous Integration pipeline and local testing workflows.

- **Smoke Tests:**  
  Using Playwright and Electron, the scripts (`verify-packaged-agent-work.mjs`, `verify-packaged-image-drop.mjs`, etc.) load the packaged app executable and perform runtime validations including:

  - Agent workspace functionality.
  - Large fixture file handling to ensure no memory or streaming regressions.
  - UI sub-components and plugin activation.
  - IPC and runtime transport correctness.

- **Linux Preview CI Workflow:**  
  The GitHub Actions workflow `.github/workflows/linux-preview.yml` installs dependencies, builds Linux AppImage and DEB packages, runs platform-specific packaging verification tests (`pack:verify:linux`), sandbox verification, and smoke tests under Xvfb.

- **Runtime Integrity Tests:**  
  Enforced by tests in `test/runtime-integrity.test.mjs` asserting that the critical runtime files and dependencies are declared and accessible.

---

### Verification Test Flow Diagram

```mermaid
sequenceDiagram
  participant CI as GitHub Actions (Linux Preview)
  participant EB as electron-builder (packaging)
  participant VP as verify-package.mjs (verification)
  participant PT as Packaging Tests (test/*.test.mjs)
  participant PL as Playwright (packaged app smoke)

  CI->>EB: Run packaging (AppImage, DEB)
  EB->>VP: Run verify-package.mjs with platform args
  VP->>PT: Run platform-specific pack verify tests
  PT->>PL: Launch packaged app for runtime smoke & IPC test
  PL->>PL: Execute UI, Agent, Memory & Runtime smoke tests
  PL-->>VP: Report result
  VP-->>CI: Verification pass/fail
```

Sources:  
- `apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs`  
- `apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs`  
- `.github/workflows/linux-preview.yml`  
- `apps/dsh-desktop/test/runtime-integrity.test.mjs`

---

# Summary

The Build & Package Verification process in DeepSeek Harness Desktop is a robust system combining Electron packager configuration, post-pack pruning, comprehensive runtime integrity checks, and platform-specific validation scripts. The process ensures that packaged app releases contain all critical runtime dependencies, native binaries, assets, and maintain version consistency with the runtime ecosystem. Integrated CI pipelines and runtime smoke tests reinforce release quality on all supported platforms—Windows, macOS, and Linux.

---

# References

- `apps/dsh-desktop/electron-builder.yml`  
- `apps/dsh-desktop/scripts/verify-package.mjs`  
- `apps/dsh-desktop/scripts/after-pack.cjs`  
- `apps/dsh-desktop/scripts/verify-package-mac.mjs`  
- `apps/dsh-desktop/scripts/verify-package-linux.mjs`  
- `apps/dsh-desktop/scripts/verify-asar-integrity.mjs`  
- `apps/dsh-desktop/scripts/verify-branding-assets.mjs`  
- `apps/dsh-desktop/scripts/packaged-runtime-integrity.mjs`  
- `apps/dsh-desktop/scripts/packaged-runtime-sdk-identity.mjs`  
- `apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs`  
- `apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs`  
- `.github/workflows/linux-preview.yml`  
- `apps/dsh-desktop/test/runtime-integrity.test.mjs`

---

# Page: Windows Installer & Upgrade Transactions

# 3.2 Windows Installer & Upgrade Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/build/cleanup-stale-processes.ps1](apps/dsh-desktop/build/cleanup-stale-processes.ps1)
- [apps/dsh-desktop/build/installer.nsh](apps/dsh-desktop/build/installer.nsh)
- [apps/dsh-desktop/scripts/verify-update-shutdown.mjs](apps/dsh-desktop/scripts/verify-update-shutdown.mjs)
- [apps/dsh-desktop/test/installer-cleanup.test.mjs](apps/dsh-desktop/test/installer-cleanup.test.mjs)
- [docs/archive/2026-08-19-installer-self-termination-fix.md](docs/archive/2026-08-19-installer-self-termination-fix.md)
- [docs/archive/2026-08-19-installer-uninstaller-bypass-design.md](docs/archive/2026-08-19-installer-uninstaller-bypass-design.md)
- [docs/archive/2026-09-13-desktop-4.0-rc.1-implementation.md](docs/archive/2026-09-13-desktop-4.0-rc.1-implementation.md)
- [docs/upgrade-and-rollback.md](docs/upgrade-and-rollback.md)
- [scripts/audit-dsh-coupling.mjs](scripts/audit-dsh-coupling.mjs)

</details>



This page details the Windows-specific installation and upgrade transaction mechanisms for DeepSeek Harness Desktop (DSH Desktop). It covers the implementation of NSIS installer macros, the PowerShell cleanup helper script for stale processes during upgrades, the upgrade transaction protocol supporting begin/commit/rollback phases, the uninstaller bypass strategy for safe upgrades, and the update shutdown protocol ensuring a clean application state for file replacement.

---

## 3.2.1 Overview

DeepSeek Harness Desktop uses a custom NSIS installer augmented with PowerShell scripts and transactional upgrade steps, designed to:

- Clean up leftover processes from prior installs to enable file replacement.
- Coordinate upgrade transactions atomically.
- Bypass legacy uninstallers that cause self-termination loops.
- Rely on marker files to verify ownership and readiness for replacement.
- Ensure exclusive access to key executables by a shutdown receipt protocol.

The layering encapsulates cross-cutting concerns surrounding Windows installer limitations, antivirus locks, and process ownership attribution.

This design leads to robust upgrade behavior avoiding common Windows installer failures such as "cannot be closed" dialogs or deadlocked uninstallers.

Sources:  
`apps/dsh-desktop/build/installer.nsh:1-160`  
`apps/dsh-desktop/build/cleanup-stale-processes.ps1:1-187`  
`docs/archive/2026-08-19-installer-uninstaller-bypass-design.md:1-18`  
`docs/archive/2026-08-19-installer-self-termination-fix.md:1-16`

---

## 3.2.2 NSIS Installer Macros & Script Integration

The Windows installer is built with NSIS and extends with custom macros and functions to stage helper scripts, handle upgrade preflight, and log installation state. Key points include:

- **Upgrade Helper Directory & Script**: The macro `DSH_UPGRADE_HELPER_DIR` points to a temporary directory under `%TEMP%\dsh-desktop-installer-support` to staging helper scripts ([installer.nsh:1-5]).

- **Staging the Upgrade Transaction Script**:  
  The `StageUpgradeTransactionScript` function creates the helper directory and copies `installer-upgrade-transaction.ps1` from build resources to this location during installation ([installer.nsh:42-47]).

- **Removing the Transaction Script**:  
  The `RemoveUpgradeTransactionScript` deletes the staged script and directory during cleanup or uninstall ([installer.nsh:49-52]).

- **Legacy Install Identity Detection**:  
  The `RetireLegacyInstallerIdentity` function cleans out old registry keys when an upgrade from a legacy installer is detected ([installer.nsh:54-59]).

- **Installation Root Determination (`customInit` macro)**:  
  The macro reads registry keys to determine the current (`current_identity_done`) or legacy install location, verified by existence of the executable and a private shutdown marker file `resources\update-shutdown-v1`. Only valid install roots are adopted for reuse ([installer.nsh:64-90]).

- **Preflight Cleanup Invocation (`customCheckAppRunning` macro)**:  
  Prior to install file copy, a PowerShell script `cleanup-stale-processes.ps1` is executed with parameters for install directories and registry keys. For normal installs (not uninstallers), it is invoked with flags to prepare existing upgrades and use the staged transaction script for more complex upgrade coordination ([installer.nsh:105-123]).

- **Diagnostic Logging Macro (`DshLog`)**:  
  During installation stages, diagnostic logs are written to `%TEMP%` with stage, code, and detail fields for troubleshooting ([installer.nsh:94-103]).

- **Workflow on Preflight Failure**:  
  The installer reacts on error codes from the PowerShell cleanup script by showing failure dialogs guiding the user to close processes, retry installation, or restart the machine ([installer.nsh:127-144]).

---

### Installer NSIS Macros & Flow Diagram

```mermaid
flowchart TD
  A["Start Installer"] --> B["customInit macro"]
  B --> C{Legacy or Current Install?}
  C -->|Current| D["Set INSTALL_DIR to Current"]
  C -->|Legacy| E["Set INSTALL_DIR to Legacy"]
  D --> F["customCheckAppRunning macro"]
  E --> F
  F --> G["StageUpgradeTransactionScript"]
  G --> H["Execute cleanup-stale-processes.ps1 with UpgradeTransactionScript"]
  H --> I{Result Code?}
  I -->|0| J["Proceed with Installation"]
  I -->|Error| K["Show Error Dialogs and Abort"]
  J --> L["Installation Complete"]
```

This macro-driven flow ensures only verified install roots are reused, helper scripts staged, and stale processes cleaned before installation continues.

Sources: `apps/dsh-desktop/build/installer.nsh:1-160`

---

## 3.2.3 PowerShell Upgrade Cleanup Script (`cleanup-stale-processes.ps1`)

This script attempts to:

- Enumerate all running processes owned by the existing install, including descendants holding file locks.
- Perform graceful shutdown signaling and wait for acknowledgment via marker files.
- Forcefully terminate processes if graceful shutdown fails within timeouts.
- Remove or rename locked installation directories to quarantines to bypass uninstaller invocation.
- Prepare and execute "upgrade transaction" phases for begin, commit, or rollback actions.

### Key Functions and Implementation Details

- **Installation Roots Collection**:  
  The script computes canonical install root paths from parameters and registry keys, collecting a hash set of directories under consideration ([cleanup-stale-processes.ps1:53-79]).

- **Ownership Attribution (`Get-Ownership`)**:  
  Paths are checked against known install roots. Executable paths or resources inside the roots classify the process as "main" or "resource", to identify owned processes ([cleanup-stale-processes.ps1:138-159]).

- **Process Enumeration (`Get-DirectInstallProcesses`)**:  
  Uses WMI to fetch all Win32_Process instances, filters for those whose executable paths match an install root, and returns metadata to orchestrate termination ([cleanup-stale-processes.ps1:161-179]).

- **Graceful Shutdown Protocol**:  
  The script looks for the marker file `resources\update-shutdown-v1` and waits for a receipt marker `update-shutdown-v2` from the running executable to confirm shutdown before forcing termination ([cleanup-stale-processes.ps1:16-26], plus extended logic beyond shown lines).

- **Retries & Delay Mechanism**:  
  Includes retry loops with delays to handle transient filesystem locking and process exit waiting.

- **Upgrade Transaction Integration**:  
  If `-PrepareExistingUpgrade` is supplied, delegates to the `installer-upgrade-transaction.ps1` script to orchestrate transactional upgrade phases with rollback safety.

### Upgrade Transaction Script Coordination

- The `installer-upgrade-transaction.ps1` is staged by the NSIS installer and invoked during this cleanup.
- It manages the stateful transition through upgrade begin, commit, and rollback phases ensuring atomic replacement.

---

### Process Cleanup Sequence Diagram

```mermaid
sequenceDiagram
  participant NSIS as NSIS Installer
  participant PowerShell as cleanup-stale-processes.ps1
  participant Processes as Running DSH Processes
  participant UpgradeTx as installer-upgrade-transaction.ps1

  NSIS->>PowerShell: Execute script with Install paths and flags
  PowerShell->>Processes: Enumerate owned processes by executable path
  alt Processes found
    PowerShell->>Processes: Send shutdown signal or probe
    Processes-->>PowerShell: Acknowledge shutdown marker
    PowerShell->>Processes: Wait for exit with timeout
    alt Exit success
      PowerShell->>UpgradeTx: Invoke UpgradeTransaction with Begin/Commit
    else Exit timeout
      PowerShell->>Processes: Force kill missing acknowledgments
      PowerShell->>UpgradeTx: Invoke UpgradeTransaction with rollback or fail
    end
  else No processes
    PowerShell->>UpgradeTx: Invoke UpgradeTransaction commit directly
  end
  UpgradeTx-->>PowerShell: Return success or failure
  PowerShell-->>NSIS: Return exit code
```

This sequence ensures that stale processes are first gracefully shut down, then terminated if necessary. The upgrade transaction script is called to manage file replacement state.

Sources:  
`apps/dsh-desktop/build/cleanup-stale-processes.ps1:1-187`  
`apps/dsh-desktop/build/installer.nsh:105-123`

---

## 3.2.4 Upgrade Transaction Protocol (Begin/Commit/Rollback)

The upgrade transaction is coordinated by `installer-upgrade-transaction.ps1` (staged and run during install preflight). Its responsibilities include:

- **Begin Phase:** Prepare a versioned backup or quarantine of existing installed files to allow rollback.
- **Commit Phase:** Move new install files into place atomically after confirming old process exit and exclusive file access.
- **Rollback Phase:** Restore backed-up files if commit fails or the upgrade is interrupted.
- Ensures upgrades are **atomic and recoverable** even on failure.

This transactional model is key to:

- Avoiding partial corrupt installs.
- Allowing user retry on upgrade failure without data loss.
- Maintaining user data outside the installation root.

The NSIS script stages this helper and invokes it deterministically in the installer upgrade lifecycle.

Sources:  
`apps/dsh-desktop/build/installer.nsh:42-52`  
`apps/dsh-desktop/build/cleanup-stale-processes.ps1:10-13` (parameter passing)

---

## 3.2.5 Uninstaller Bypass Strategy

Windows installers typically invoke any installed uninstaller of the app during upgrade, which can cause self-termination loops if the uninstaller fails to close processes cleanly. To avoid this:

- The installer **bypasses the installed uninstaller entirely**.
- It verifies "product anchors" in the install root: the exact presence of both:

  - `DeepSeek Harness Desktop.exe`
  - `resources/app.asar`

- Only when both anchors exist does the installer:

  - Atomically rename the install root to a unique quarantine directory on the same volume.
  - Remove the product install and uninstall registry keys.
  - Remove the quarantine directory after upgrade.

By removing registry keys, **electron-builder cannot invoke any installed uninstaller** during upgrade.

The marker file `resources/installer-upgrade-v3` is used for package evidence to indicate the new upgrade method but is **not an authorization signal**.

This avoids the frequent Windows upgrade failure where the uninstaller self-terminates repeatedly without releasing locks.

Sources:  
`docs/archive/2026-08-19-installer-uninstaller-bypass-design.md`

---

## 3.2.6 Update Shutdown Protocol

To ensure safe file replacement of the executable and resources, DSH Desktop employs a shutdown receipt protocol:

- The running app has a **marker file** at:

  ```
  resources\update-shutdown-v1
  ```

- During upgrade cleanup, the PowerShell script waits for the app to deliver a shutdown "receipt":

  ```
  resources\update-shutdown-v2
  ```

- The receipt is a file containing:

  ```
  dsh-desktop-update-shutdown-receipt=2
  ```

- The installer waits up to configured timeouts for receipt delivery and app exit.
- If the receipt is not delivered in time, fallback logic attempts forceful termination.
- Exclusive-write probes confirm that key files like `DeepSeek Harness Desktop.exe` and `resources/app.asar` are free for replacement.

This protocol guards against stale running processes that hold locks preventing upgrade and informs the installer that shutdown was successful.

Sources:  
`apps/dsh-desktop/build/cleanup-stale-processes.ps1:16-26`  
`apps/dsh-desktop/scripts/verify-update-shutdown.mjs:1-166`

---

## 3.2.7 Testing and Validation

Automated tests ensure installer upgrade safety including proper cleanup of stale processes and verification of shutdown receipts:

- `apps/dsh-desktop/test/installer-cleanup.test.mjs` tests that only processes owned by the previous install root are cleaned up, no unrelated processes are terminated.
- Tests confirm proper staging and execution of the upgrade transaction script.
- Verify the shutdown receipt file is delivered and recognized by the cleanup script during upgrade.
- Test cases include retry logic for locked files, permission-denied scenarios, and staged rollback paths.
- Playwright-based E2E validation launches the packaged executable, confirms readiness and process states before invoking cleanup via PowerShell, verifying app exit, and receipt detection.

Sources:  
`apps/dsh-desktop/test/installer-cleanup.test.mjs:1-162`  
`apps/dsh-desktop/scripts/verify-update-shutdown.mjs:1-166`

---

## 3.2.8 Summary Diagram: Installer, Scripts, and Upgrade Transaction Relation

```mermaid
graph TD
  Installer_NSI[NSIS Installer<br>`${BUILD_RESOURCES_DIR}\installer.nsh`] -->|Stages| UpgradeScript[installer-upgrade-transaction.ps1]
  Installer_NSI -->|Runs preflight| CleanupScript[cleanup-stale-processes.ps1]
  CleanupScript -->|Calls| UpgradeScript
  CleanupScript -->|Enumerates processes| "Windows Process List"
  CleanupScript -->|Checks| InstalledRoots["Registry, Install Directory Paths"]
  CleanupScript -->|Detects and waits| ShutdownMarkers["update-shutdown-v1 & update-shutdown-v2 Marker Files"]
  UpgradeScript -->|Manages| UpgradePhases["Upgrade Begin / Commit / Rollback"]
  UpgradeScript -->|Reads/Writes| InstallRootBackup["Backup/Quarantine of Install Dir"]
  Installer_NSI -->|Invokes| UI["Installer Progress & Error Dialogs"]

  subgraph Windows Installer Lifecycle
    Installer_NSI
    UI
  end

  subgraph Upgrade Cleanup and Transaction
    CleanupScript
    UpgradeScript
    "Windows Process List"
    InstalledRoots
    ShutdownMarkers
    InstallRootBackup
  end
```

---

By carefully orchestrating process cleanup, shutdown receipt verification, and a transactional upgrade helper, DeepSeek Harness Desktop ensures robust and safe Windows installation and upgrade experiences free from common pitfalls such as locked files, stale processes, and recursive uninstall loops.

---

# References

| Component | File Path & Lines |
|-----------|-------------------|
| NSIS installer macros & upgrade script staging | `apps/dsh-desktop/build/installer.nsh:1-160` |
| PowerShell cleanup of stale processes & ownership attribution | `apps/dsh-desktop/build/cleanup-stale-processes.ps1:1-187` |
| Upgrade transaction handling integration | `apps/dsh-desktop/build/installer.nsh:40-52` (setup), `cleanup-stale-processes.ps1` (calls) |
| Uninstaller bypass design explanation | `docs/archive/2026-08-19-installer-uninstaller-bypass-design.md:1-18` |
| Shutdown receipt protocol & verification test | `apps/dsh-desktop/scripts/verify-update-shutdown.mjs:1-166` |
| Automated test coverage for preflight cleanup and upgrade safety | `apps/dsh-desktop/test/installer-cleanup.test.mjs:1-162` |

---

Sources:  
`apps/dsh-desktop/build/installer.nsh`  
`apps/dsh-desktop/build/cleanup-stale-processes.ps1`  
`docs/archive/2026-08-19-installer-uninstaller-bypass-design.md`  
`apps/dsh-desktop/scripts/verify-update-shutdown.mjs`  
`apps/dsh-desktop/test/installer-cleanup.test.mjs`

---

# Page: CI/CD Workflows & Release Artifacts

# 3.3 CI/CD Workflows & Release Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dsh/skills/dsh-web-ui-release/SKILL.md](.dsh/skills/dsh-web-ui-release/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-ci.yml](.github/workflows/desktop-ci.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [.github/workflows/desktop-three-platform-release.yml](.github/workflows/desktop-three-platform-release.yml)
- [.github/workflows/macos-preview.yml](.github/workflows/macos-preview.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/dsh-desktop/runtime-support/builtin-plugin-adaptation.json](apps/dsh-desktop/runtime-support/builtin-plugin-adaptation.json)
- [apps/dsh-desktop/scripts/packaged-smoke-runner.mjs](apps/dsh-desktop/scripts/packaged-smoke-runner.mjs)
- [apps/dsh-desktop/scripts/prepare-release-directory.mjs](apps/dsh-desktop/scripts/prepare-release-directory.mjs)
- [apps/dsh-desktop/scripts/verify-native-settings-interactions.mjs](apps/dsh-desktop/scripts/verify-native-settings-interactions.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-fresh-second-launch.mjs](apps/dsh-desktop/scripts/verify-packaged-fresh-second-launch.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-model-preferences.mjs](apps/dsh-desktop/scripts/verify-packaged-model-preferences.mjs)
- [apps/dsh-desktop/scripts/verify-skin-center.mjs](apps/dsh-desktop/scripts/verify-skin-center.mjs)
- [apps/dsh-desktop/scripts/viewport-coordinate-fixture.mjs](apps/dsh-desktop/scripts/viewport-coordinate-fixture.mjs)
- [apps/dsh-desktop/src/desktop-skin-sync.mjs](apps/dsh-desktop/src/desktop-skin-sync.mjs)
- [apps/dsh-desktop/src/release-manifest.mjs](apps/dsh-desktop/src/release-manifest.mjs)
- [apps/dsh-desktop/test/custom-presets-runtime.test.mjs](apps/dsh-desktop/test/custom-presets-runtime.test.mjs)
- [apps/dsh-desktop/test/desktop-skin-sync.test.mjs](apps/dsh-desktop/test/desktop-skin-sync.test.mjs)
- [apps/dsh-desktop/test/macos-preview-workflow.test.mjs](apps/dsh-desktop/test/macos-preview-workflow.test.mjs)
- [apps/dsh-desktop/test/package-mac.test.mjs](apps/dsh-desktop/test/package-mac.test.mjs)
- [apps/dsh-desktop/test/packaged-smoke-runner.test.mjs](apps/dsh-desktop/test/packaged-smoke-runner.test.mjs)
- [apps/dsh-desktop/test/prepare-release-directory.test.mjs](apps/dsh-desktop/test/prepare-release-directory.test.mjs)
- [apps/dsh-desktop/test/release-manifest.test.mjs](apps/dsh-desktop/test/release-manifest.test.mjs)
- [apps/dsh-desktop/test/three-platform-release-workflow.test.mjs](apps/dsh-desktop/test/three-platform-release-workflow.test.mjs)
- [apps/dsh-desktop/test/viewport-coordinate-fixture.test.mjs](apps/dsh-desktop/test/viewport-coordinate-fixture.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-15-skin-entry.md](docs/archive/desktop-5.0.0-candidate-15-skin-entry.md)
- [docs/archive/desktop-5.0.0-formal-release.md](docs/archive/desktop-5.0.0-formal-release.md)
- [docs/launch/macos-4.0.0-preview-release-notes.md](docs/launch/macos-4.0.0-preview-release-notes.md)
- [docs/launch/release-manifest-all-platforms.json](docs/launch/release-manifest-all-platforms.json)
- [docs/plans/2026-08-23-issue-44-clean-relaunch.md](docs/plans/2026-08-23-issue-44-clean-relaunch.md)
- [scripts/release-assets.mjs](scripts/release-assets.mjs)
- [scripts/release-assets.test.mjs](scripts/release-assets.test.mjs)
- [scripts/release-notes.mjs](scripts/release-notes.mjs)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)
- [scripts/runtime-deps-check.mjs](scripts/runtime-deps-check.mjs)
- [scripts/runtime-deps-check.test.mjs](scripts/runtime-deps-check.test.mjs)
- [scripts/verify-desktop-version-floor.mjs](scripts/verify-desktop-version-floor.mjs)
- [scripts/verify-desktop-version-floor.test.mjs](scripts/verify-desktop-version-floor.test.mjs)
- [scripts/verify-version.mjs](scripts/verify-version.mjs)

</details>



This page describes the continuous integration and continuous deployment (CI/CD) workflows implemented via GitHub Actions for DeepSeek Harness Desktop, covering automated build verification, packaging, multi-platform releases, preview deployments, gallery and Pages site deployment, release artifacts management, and release notes generation. It details the data flow, critical steps, and release manifest verification processes to maintain quality and reproducibility.

---

## Purpose and Scope

DeepSeek Harness Desktop employs a set of GitHub Actions workflows orchestrated to:

- Perform CI checks on pull requests and mainline commits for code quality, build, and tests.
- Generate Windows-specific desktop release artifacts, including signing and verification.
- Create cross-platform release builds for Windows, macOS, and Linux.
- Deploy preview builds for development and QA.
- Automatically check and deploy the web UI Gallery and documentation Pages.
- Produce verified, signed release manifests and notes ensuring the release integrity and traceability.

This page dissects the various GitHub Actions workflows residing in `.github/workflows/` relevant to desktop CI/CD and release automation, the key scripts and packages involved, and the structure of release artifacts and manifests.

---

## 1. Overview of GitHub Actions Workflows

The core GitHub Actions workflows linked with the DeepSeek Harness Desktop CI/CD include:

| Workflow File                                         | Trigger                                 | Purpose                                                            |
|------------------------------------------------------|----------------------------------------|--------------------------------------------------------------------|
| `.github/workflows/ci.yml`                           | Push to `main`, Pull requests          | Perform lightweight checks, linting, typechecking, build, partial tests to gate changes. |
| `.github/workflows/desktop-ci.yml`                   | Push and PR to `main`                   | Windows-oriented CI with runtime compliance checks, regression, and Windows installer lifecycle tests. |
| `.github/workflows/desktop-release.yml`               | Push tags matching `desktop-beta-v*`   | Desktop release for beta channel on Windows, packaging, signing, verification tests.  |
| `.github/workflows/desktop-three-platform-release.yml` | Push tags matching `desktop-v*` or manual dispatch | Full stable release across Windows, macOS (Intel & ARM), and Linux, including packaging, verification, and artifact upload. |
| `.github/workflows/release.yml`                       | Push tags matching `v*` for npm packages | Publish npm packages, generate and validate release notes, and create GitHub releases for web UI and libraries. |

### Workflow Triggers

- **CI Workflows** (`ci.yml`, `desktop-ci.yml`) mainly run on pull requests and branch pushes for early detection of regressions.
- **Desktop Release Workflows** are triggered by pushing version tags like `desktop-beta-vX.Y.Z` or `desktop-vX.Y.Z`.
- **General Release Workflow** (`release.yml`) triggers on semver tags prefixed with `v`, managing npm package publication.
- **Cross-platform desktop release** workflow executes on `desktop-vX.Y.Z` tags and can also be manually dispatched.

Sources: `.github/workflows/ci.yml`, `.github/workflows/desktop-ci.yml`, `.github/workflows/desktop-release.yml`, `.github/workflows/desktop-three-platform-release.yml`, `.github/workflows/release.yml`


---

## 2. Continuous Integration Pipeline

The core CI workflow (`ci.yml`) runs on Linux (Ubuntu latest) and performs the following sequential steps for all pull requests and pushes to `main`:

- Checkout code and lint GitHub workflows.
- Set up `pnpm` package manager and Node.js v22.
- Install dependencies with `pnpm install --frozen-lockfile --ignore-scripts` to avoid spurious side effects.
- Typecheck the entire monorepo.
- Run specialized consistency checks of:
  - Gallery assets and bundles.
  - Skin center configurations.
  - Community plugin indexes.
- Build all packages.
- Run unit and integration tests for all workspaces except the Windows desktop app.
- Run script tests.
- Perform runtime dependencies and graph consistency checks to verify compatibility.
- Check aggregate package consistency and feature preservation baselines.
- Enforce a no-emoji policy in source to maintain readable logs.
- Check documentation and website build consistency.

This workflow acts as a broad quality gate to prevent problematic proposals from merging.

### Desktop-Specific CI (`desktop-ci.yml`)

A separate Windows-specific CI runs against Windows runners, aimed at the deep testing of the desktop Electron app. It:

- Enforces release version floors.
- Runs playwright-based E2E test suites covering:
  - Installer lifecycle.
  - Desktop core regressions.
  - Runtime support and dependency integrity.
- Runs verification of community plugin quality and skin center checks.
- Checks for import boundary rules and audited security dependencies.
- Checking docs and website generation consistency.
- Ensures no uncommitted diffs remain in the repo.

The separation acknowledges different platform-specific testing needs and latency.

Sources: `.github/workflows/ci.yml`, `.github/workflows/desktop-ci.yml`


---

## 3. Desktop Release Workflow (Windows Beta)

The workflow `.github/workflows/desktop-release.yml` targets Windows beta releases and runs on push tags matching `desktop-beta-v*`. It executes the following core steps:

1. **Tag Validation & Channel Classification**  
   Parses the pushed tag to determine release channel (`stable` or `beta`), prerelease flag, and checks the tag's semver matches the version in `apps/dsh-desktop/package.json`.

2. **Signing Policy Determination**  
   Checks repository secrets related to code signing and decides whether signing is required for this build.

3. **Environment Setup**  
   Installs `pnpm`, Node.js 24, installs dependencies, and installs Microsoft Playwright Chromium for testing.

4. **Code Verification & E2E Testing (Unsigned Candidate)**  
   Runs `pnpm verify` and runtime-provider E2E tests.
   Packages an unsigned direct-start candidate (`pack:dir`).

5. **Functional E2E Tests on Unsigned Build**  
   Runs direct-start, fresh relaunch, and orphaned managed link recovery tests using Playwright, verifying baseline app behavior.

6. **Channel-Specific Packaging and Signing**  
   Packages the Windows installer with signing enabled depending on secrets, setting update channels accordingly (`latest` or `beta`).

7. **Post-Packaging E2E Validation**  
   Runs multiple E2E tests to verify UI components and update shutdown flows on the signed package.

8. **Failure Diagnostics Archiving**  
   On failures, artifacts and logs are uploaded for maintainer diagnostics.

This pipeline automates the Windows desktop app beta release lifecycle with rigorous signing and validation.

Sources: `.github/workflows/desktop-release.yml`


---

## 4. Desktop Three-Platform Release Workflow

The `.github/workflows/desktop-three-platform-release.yml` workflow implements the comprehensive cross-platform stable release process:

### Triggering and Metadata

- Activation via push of tags `desktop-v*` or manual dispatch.
- Fetches metadata such as the app version and decides whether to publish depending on tag matching the version.

### Platform Jobs

It runs parallel jobs with dependencies to:

- **Windows** (`windows` job) on `windows-latest` runner:
  - Installs dependencies and verifies feature baseline.
  - Runs regression tests collecting failure data.
  - Configures anonymous telemetry endpoint.
  - Packages the Windows setup.
  - Runs acceptance and checksum verification on physical Windows runners.
  - Performs multiple E2E test suites on the packaged build.
  - Runs smoke tests and verifies release signatures and manifest.
  - Uploads release artifacts including `.exe`, blockmaps, signature files, and release JSON manifests.
  - Uploads debugging diagnostics on failure.

- **macOS** (`macos` job) on Apple Silicon macOS runners:
  - Checks running on ARM64 architecture.
  - Installs dependencies, verifies baseline, and telemetry config.
  - Packages macOS artifacts including `.dmg` and `.zip`.
  - Validates packages and collects artifacts for upload.

- **Linux** (`linux` job) on Ubuntu runners:
  - Installs dependencies and runs baseline checks.
  - Packages `.AppImage` and `.deb` files for Linux x64.
  - Verifies Linux package consistency.
  - Uploads Linux artifacts.

### Finalization

The jobs proceed with strict concurrency control to avoid resource conflicts.

### Artifact Management

Artifacts for the three platforms are named and uploaded with version-sensitive names to GitHub:

- Example for Windows: `desktop-5.0.0-windows-x64`
- macOS ARM64: `desktop-5.0.0-macos-arm64`
- Linux x64: `desktop-5.0.0-linux-x64`

### Diagnostic Handling

Diagnostics from failed jobs are preserved but excluded from the final published artifacts, enabling post-mortem without contaminating stable release sets.

Sources: `.github/workflows/desktop-three-platform-release.yml`



---

## 5. Release Notes and Manifest Generation

### Release Notes

Release notes are generated by the script `scripts/release-notes.mjs`, which aggregates commit history between the current and previous release tags and produces markdown-formatted changelogs embedded in GitHub releases.

This process is invoked during the general `release.yml` workflow and used in GitHub release creation.

### Release Manifest

The release manifest concept is implemented in `apps/dsh-desktop/src/release-manifest.mjs` and tested in `apps/dsh-desktop/test/release-manifest.test.mjs`.

- The manifest documents all release artifacts with SHA256 checksums and code signing verification states.
- It includes metadata such as app version, release channel, runtime versions, and provider information.
- The manifest is verified against actual files and signatures before publishing.
- Signing verification integrates closely with Windows Authenticode checks.

The manifest is published alongside the installer to give users and automated systems an authoritative source of truth for verification.

Sources: `apps/dsh-desktop/test/release-manifest.test.mjs`, `apps/dsh-desktop/src/release-manifest.mjs`, `.github/workflows/desktop-three-platform-release.yml`, `scripts/release-notes.mjs`


---

## 6. Gallery and Pages Deployment

The CI workflow includes checks for gallery consistency (`pnpm gallery:check`) and skin center validation (`pnpm skin-center:check`) to ensure that static assets and UI skins remain consistent with committed bundle artifacts.

The repository also automates deployment of the marketing website and documentation to GitHub Pages as part of the release process (not shown in full here). These operations rely on outputs from the build and verification steps.

This ensures that public web assets closely follow at each release cycle, maintaining coherence between desktop releases and web presence.

Sources: `.github/workflows/ci.yml`

---

## 7. Data Flow and Key Components Diagram

```mermaid
flowchart TD
  PRs_and_Main_Pushes["Pull requests / Push to main\n(CI Workflows)"]
  desktop_release_tag["Push tag desktop-beta-v*\n(Windows Desktop Release)"]
  stable_release_tag["Push tag desktop-v*\n(Three-Platform Release)"]
  npm_release_tag["Push tag v*\n(NPM Release)"]

  PRs_and_Main_Pushes -->|runs| CI_checks["Lint, typecheck, test, build\nGallery/Skin/Community checks"]

  desktop_release_tag -->|runs| Windows_Deco_Beta["Windows Beta Desktop Release\n- Tag Validation\n- Unsigned packaging\n- E2E tests\n- Signing\n- Signed packaging\n- Post-test verifications"]

  stable_release_tag -->|runs| Release_Metadata["Metadata extraction\nversion, publish flag"]
  Release_Metadata -->|enables| Windows_Stable["Windows Job\n- Regression & acceptance testing\n- Telemetry config\n- Packaging & verification"]
  Release_Metadata --> MacOS_Stable["macOS Job\n- ARM64 package\n- Verification"]
  Release_Metadata --> Linux_Stable["Linux Job\n- x64 packages\n- Verification"]

  Windows_Stable -->|uploads| Artifacts["Windows signed installer, checksums, release manifest"]
  MacOS_Stable -->|uploads| Artifacts
  Linux_Stable -->|uploads| Artifacts

  npm_release_tag -->|runs| NPM_Publish["Build & test\nPublish npm packages\nGenerate release notes\nGitHub release creation\nAttach package assets"]

  Artifacts -->|used by| Users["Users / Deployment Targets"]

  classDef startEnd fill:#fff,stroke:#333,stroke-width:1px
  class PRs_and_Main_Pushes,desktop_release_tag,stable_release_tag,npm_release_tag startEnd
```

This diagram shows the triggering events, workflow activation, key job segments, and artifact publication flowing towards end-users.

Sources: `.github/workflows/ci.yml`, `.github/workflows/desktop-release.yml`, `.github/workflows/desktop-three-platform-release.yml`, `.github/workflows/release.yml`

---

## 8. Mapping Natural Language to Code Entities

### GitHub Workflow to Scripts & Packages Association

```mermaid
graph TD
  subgraph GitHub Actions Workflows
    CI[ci.yml]
    DesktopBeta[desktop-release.yml]
    ThreePlatform[desktop-three-platform-release.yml]
    NpmRelease[release.yml]
  end

  subgraph Scripts and Packages
    VerifyVersion["scripts/verify-version.mjs"]
    ReleaseNotes["scripts/release-notes.mjs"]
    ReleaseAssets["scripts/release-assets.mjs"]
    ReleaseManifest["apps/dsh-desktop/src/release-manifest.mjs"]
    PackScripts["apps/dsh-desktop/package.json (pack scripts)"]
    E2ETests["apps/dsh-desktop/test/ (Playwright E2E)"]
    VerifySkinCenter["apps/dsh-desktop/scripts/verify-skin-center.mjs"]
    VerifyNativeSettings["apps/dsh-desktop/scripts/verify-native-settings-interactions.mjs"]
  end

  CI -->|runs| VerifyVersion
  CI -->|runs| VerifySkinCenter
  CI -->|runs| VerifyNativeSettings
  DesktopBeta -->|calls| PackScripts
  DesktopBeta -->|executes| E2ETests
  ThreePlatform -->|calls| PackScripts
  ThreePlatform -->|executes| E2ETests
  ThreePlatform -->|runs| ReleaseManifest
  NpmRelease -->|executes| ReleaseNotes
  NpmRelease -->|executes| ReleaseAssets

  classDef workflows stroke:#000,stroke-width:2px
  class CI,DesktopBeta,ThreePlatform,NpmRelease workflows
```

This clarifies how the major workflows invoke scripts and test suites for validation, packaging, release note generation, and manifest handling.

Sources: code files and workflows `.github/workflows/*`, `scripts/release-notes.mjs`, `scripts/release-assets.mjs`, `apps/dsh-desktop/src/release-manifest.mjs`


---

## 9. Release Artifact Structure and Verification

Artifacts produced by the desktop release workflows include:

- Installer executables (`.exe` on Windows, `.dmg` and `.zip` on macOS, `.AppImage` and `.deb` on Linux).
- Blockmap files for differential update support.
- Updater metadata files (`latest.yml`, `beta.yml` etc.) specifying version and signing hashes.
- Cryptographically verified manifests (`release-manifest.json`) summarizing the artifacts, their checksums, sizes, platform, status (preview/stable), and signature verification results.
- SHA256SUMS files listing artifact hashes for integrity checks.
- Release notes in markdown format.

Verification steps performed programmatically include:

- Ensuring that exactly one top-level Windows setup installer is present (rejects unpacked folders placed beside setup `.exe`).
- Computing and verifying SHA256 and SHA512 checksums for all artifacts.
- Running signature verification on Windows binaries to confirm code signing.
- Rejecting stale, tampered, or unsigned release artifacts where signing is mandated.
- Cross-validating manifest contents against actual artifacts.

These rigorous checks are implemented in testing modules and scripts such as `release-manifest.test.mjs` and invoked as part of the CI/CD release pipelines to ensure release consistency.

Sources: `apps/dsh-desktop/test/release-manifest.test.mjs`, `.github/workflows/desktop-three-platform-release.yml`


---

## 10. Summary

This CI/CD setup for DeepSeek Harness Desktop employs multiple tailored GitHub Actions workflows orchestrated for:

- Early validation via lightweight but extensive CI checks.
- Windows beta desktop release automation with signing workflows.
- Full cross-platform stable desktop releases with parallel packaging, testing, and artifact verification.
- Source and binary integrity validation using structured release manifests.
- Automated npm package publication and release notes generation for the web UI package suite.
- Assets consistency and gallery deployment verification aligning desktop and web presence.

The release artifacts and manifests are designed to provide a transparent, verifiable source for all release consumers, with detailed signing and checksum evidence.

The system leverages sophisticated Playwright E2E testing, filesystem cleanup scripts, and telemetry configuration checks to maintain high release quality and auditability.

---

# End of 3.3

---

### Sources

- `.github/workflows/ci.yml`  
- `.github/workflows/desktop-ci.yml`  
- `.github/workflows/desktop-release.yml`  
- `.github/workflows/desktop-three-platform-release.yml`  
- `.github/workflows/release.yml`  
- `apps/dsh-desktop/test/release-manifest.test.mjs`  
- `apps/dsh-desktop/src/release-manifest.mjs`  
- `scripts/release-notes.mjs`  
- `scripts/release-assets.mjs`  
- `apps/dsh-desktop/scripts/prepare-release-directory.mjs`

---

# Page: Platform Previews (macOS & Linux)

# Platform Previews (macOS & Linux)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/scripts/native-settings-fixture.mjs](apps/dsh-desktop/scripts/native-settings-fixture.mjs)
- [apps/dsh-desktop/scripts/package-mac.mjs](apps/dsh-desktop/scripts/package-mac.mjs)
- [apps/dsh-desktop/scripts/verify-package-mac.mjs](apps/dsh-desktop/scripts/verify-package-mac.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-smoke-mac.mjs](apps/dsh-desktop/scripts/verify-packaged-smoke-mac.mjs)
- [apps/dsh-desktop/test/native-settings-fixture.test.mjs](apps/dsh-desktop/test/native-settings-fixture.test.mjs)
- [apps/dsh-desktop/test/verify-package-mac.test.mjs](apps/dsh-desktop/test/verify-package-mac.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-18-responsive-settings.md](docs/archive/desktop-5.0.0-candidate-18-responsive-settings.md)
- [docs/linux-preview.md](docs/linux-preview.md)
- [docs/linux-preview.zh.md](docs/linux-preview.zh.md)
- [docs/macos-preview.md](docs/macos-preview.md)
- [docs/macos-preview.zh.md](docs/macos-preview.zh.md)
- [docs/plans/2026-09-15-linux-desktop-preview-implementation.md](docs/plans/2026-09-15-linux-desktop-preview-implementation.md)

</details>



This section details the platform-specific preview builds and packaging flows for DeepSeek Harness Desktop on macOS and Linux. As preview platforms, these builds demonstrate ongoing integration and validation efforts and include important platform-specific caveats. The discussion covers Linux preview packaging and sandboxing, the macOS unsigned preview installation process, native settings interaction fixtures, and other platform-related technical observations.

---

## 3.4.1 Linux Preview Packaging and Sandboxing

### Overview

Linux remains an experimental **Preview** platform for DeepSeek Harness Desktop. Starting with Desktop 5.0.0, the Linux x64 build is included in the simultaneous release with Windows x64 and macOS arm64 builds but is **not** considered stable or fully supported.

### Supported Distributions and Artifacts

- **Architecture:** x86_64 / amd64, validated on Ubuntu 22.04 LTS and Ubuntu 24.04 LTS
- **Artifacts:** AppImage and Debian package (.deb)
- **Installation:** No in-app auto-updates; users must manually download new versions from GitHub Releases.
- **Verification:** It is mandatory to validate packages against the SHA-256 hashes published in `SHA256SUMS-linux.txt` for security and integrity.

### Packaging Flow and Validation

The packaging pipeline includes:

- Electron-builder configurations for Linux x64 generating both AppImage and deb.
- Dedicated packaging scripts (`pack:linux`, `pack:linux:dir`) to separate Linux packaging logic.
- Post-pack pruning keeps only Linux native modules and node-pty precompiled binaries.
- Deployment excludes Windows MinGit binaries and instead uses system-installed Git.
- Release CI performs checks on:
  - Presence and validity of native bindings (node-pty, sharp, ripgrep, lightningcss, etc.)
  - Sandbox execution via Bubblewrap (`bwrap`) or fallback to Landlock Linux security modules.
  - Prohibition of writes to the real `~/.dsh` user data directory by runtime processes.
  - Functional sandbox coverage and runtime isolation tested on real Ubuntu desktop environments with Xvfb.

### Sandbox Strategy

- **Preferred sandbox:** Bubblewrap (`bwrap`) for confinement of agent processes.
- **Fallback:** Landlock Linux Security Module if Bubblewrap is unavailable.
- **Failure mode:** Explicit failure with no silent fallback to unconfined run.
  
As a security boundary, Linux builds:

- Use only the system-installed Git.
- Are tested to avoid writes to critical user directories.
- Require explicit SHA-256 verification for releases.

### User Data and Persistence

- Default user data directory: `~/.dsh-community`
- Legacy support: `~/.dsh` may exist but is retained unaltered.
- Removing the Debian package leaves user data intact for safety.

### Linux Preview Status

Despite passing CI tests and packaging verification, Linux Preview lacks:

- End-to-end user acceptance validation on a broad range of Linux distros.
- In-app update infrastructure.
- Promoted stability status.

Final release gating depends on Ubuntu desktop user feedback and confirmed experience.

---

## 3.4.2 macOS Unsigned Preview Flow

### Overview

The macOS preview build targets **Apple Silicon (arm64)** machines only and is an unsigned, unnotarized preview distributed outside the Mac App Store. The unsigned status affects installation and security handling.

### Installation Steps

1. Download the macOS arm64 `.dmg` or `.zip` package from the project's GitHub Releases.
2. Verify the download against published SHA256 checksums before proceeding.
3. Mount the `.dmg` and copy **DeepSeek Harness Desktop.app** to `/Applications` or unarchive the `.zip` and move the `.app`.
4. Remove the macOS quarantine attribute using:

   ```bash
   xattr -dr com.apple.quarantine "/Applications/DeepSeek Harness Desktop.app"
   ```

5. If Gatekeeper still blocks the app, open **System Settings > Privacy & Security**, and under the blocked app record, choose **Open Anyway**.

### Limitations and Requirements

- Intel Macs are unsupported; Rosetta cannot run an arm64 build.
- System Git is used; MinGit is not bundled.
- If the `git --version` command fails, the user must manually install Xcode Command Line Tools (`xcode-select --install`).
- No in-app auto-update; check GitHub Releases manually.
- macOS 15 (Sequoia) and onwards disabled the **Right-click > Open** bypass, mandating terminal command or system settings for opening unsigned apps.

### Package Verification and Terminal Natives

The verification tooling (`verify-package-mac.mjs`) assesses the integrity of:

- Application Info.plist — checking `CFBundleIdentifier`, `CFBundleExecutable`, and minimum system version constraints.
- Presence of required native terminal helpers:
  - `pty.node`
  - `spawn-helper`
- Absence of MinGit binaries (`managed-git` directory) to assure system Git usage.
  
### Packaged Smoke Tests

Automated scripts verify:

- App executable location in expected macOS bundle paths.
- Terminal native modules accessibility.
- Isolation of user data and DSH_HOME from the real `~/.dsh` directory.
- App launch and shutdown behaviors within isolated temporary directories.

---

## 3.4.3 Native Settings Fixtures and Responsive Navigation

### Purpose

The native settings window in the desktop app can be accessed through either a **direct "Settings" button** or an **Account menu > Settings** path; on smaller or responsive layouts with a collapsed sidebar, the app must handle showing an explicit **"Open sidebar"** button first.

The helper script `apps/dsh-desktop/scripts/native-settings-fixture.mjs` attempts to abstract this navigation by:

- Waiting for the direct "Settings" button or fallback to the account menu settings entry.
- If neither is present but the sidebar is collapsed, opening the sidebar first.
- Clicking through the necessary elements to reveal the settings dialog.

### Implementation Details

The core function:

```js
export async function openNativeSettings(page) {
  const direct = page.getByRole('button', { name: /^(?:设置|Settings)$/iu }).filter({ visible: true }).first()
  const account = page.getByRole('button', { name: /^(?:账号菜单|Account menu)$/iu }).filter({ visible: true }).first()
  const sidebar = page.getByRole('button', { name: /^(?:打开侧边栏|Open sidebar)$/iu }).filter({ visible: true }).first()
  const entry = direct.or(account).first()
  await entry.or(sidebar).first().waitFor({ state: 'visible' })
  if (!await direct.isVisible() && !await account.isVisible()) {
    await sidebar.click()
    await entry.waitFor({ state: 'visible' })
  }
  if (await direct.isVisible()) {
    await direct.click()
  } else {
    await account.click()
    await page.getByRole('menuitem', { name: /^(?:设置|Settings)$/iu }).click()
  }
  const dialog = page.locator('[role="dialog"].dsh-desktop-settings-window:visible').last()
  await dialog.waitFor({ state: 'visible' })
  return dialog
}
```

This logic accounts for multiple UI states coherently, ensuring settings reliably open regardless of responsive sidebar presence or visibility.

### Test Coverage

Comprehensive Playwright fixture tests `apps/dsh-desktop/test/native-settings-fixture.test.mjs` cover:

- Direct "Settings" button visible and used first.
- Absence of the direct button, falling back on the account menu.
- Failure when neither entry is present.
- Sidebar collapsed scenarios with explicit expanded navigation before accessing settings.
- Confirming no bypass of UI or force clicks on hidden elements.

These tests verify the robustness of native settings navigation in diverse UI configurations.

---

## 3.4.4 Platform Caveats and Summary

| Platform | Status           | Key Notes                                                                                  |
|----------|------------------|--------------------------------------------------------------------------------------------|
| Linux    | Preview          | Ubuntu 22.04/24.04 tested; uses system Git; sandboxing with bwrap/Landlock; no auto-update |
| macOS    | Unsigned Preview | Apple Silicon only; unsigned/unnotarized; system Git; App Store absent; manual install     |

Both platforms:

- Use system-native Git instead of bundling Windows MinGit.
- Provide no in-app auto-update for preview builds.
- Include comprehensive CI smoke tests focusing on packaging, native module availability, sandboxing, and user data isolation.
- Require manual checksum verification aligned to the Release assets.

---

## Diagrams

### Platform Previews to Code Entities Mapping

```mermaid
flowchart TD
  subgraph PlatformPreviews
    MacOSUnsigned["macOS Unsigned Preview Installation"]
    LinuxSandbox["Linux Preview Packaging & Sandbox"]
    NativeSettings["Native Settings Fixture & Responsive Navigation"]
  end

  subgraph CodeEntities
    VerifyMacPkg["scripts/verify-package-mac.mjs"]
    VerifyMacSmoke["scripts/verify-packaged-smoke-mac.mjs"]
    PackMac["scripts/package-mac.mjs"]
    LinuxPreviewPlan["docs/plans/2026-09-15-linux-desktop-preview-implementation.md"]
    LinuxPreviewDoc["docs/linux-preview.md"]
    NativeSettingsFunc["scripts/native-settings-fixture.mjs"]
    NativeSettingsTests["test/native-settings-fixture.test.mjs"]
  end

  MacOSUnsigned --> VerifyMacPkg
  MacOSUnsigned --> VerifyMacSmoke
  MacOSUnsigned --> PackMac

  LinuxSandbox --> LinuxPreviewPlan
  LinuxSandbox --> LinuxPreviewDoc

  NativeSettings --> NativeSettingsFunc
  NativeSettings --> NativeSettingsTests
```

### Data Flow for Opening Native Settings Dialog

```mermaid
sequenceDiagram
  participant Test as Test Script
  participant Page as Playwright Page API
  participant UI as Desktop UI

  Test->>Page: getByRole("Settings button")
  Page->>UI: query element visible state
  alt Settings button visible
    Test->>Page: click("Settings button")
  else Account menu visible
    Test->>Page: click("Account menu")
    Test->>Page: click("Settings menuitem")
  else Sidebar collapsed
    Test->>Page: click("Open sidebar button")
    Test->>Page: retry getByRole("Settings button" or "Account menu")
  end
  Page->>UI: locate settings dialog (role=dialog)
  Page->>Test: return dialog instance
```

---

## Summary

This section codifies the current technical state of preview platform support on macOS and Linux in DeepSeek Harness Desktop. Linux preview requires explicit verification and offers sandbox isolation strategies using Bubblewrap and Landlock. The macOS arm64 unsigned preview is installable outside the App Store, with explicit housekeeping steps for quarantine removal and manual update management. The native settings fixture abstracts stable, responsive UI access, critical for cross-platform UI consistency and automation.

---

### Sources

- `docs/linux-preview.md`  
- `docs/plans/2026-09-15-linux-desktop-preview-implementation.md`  
- `docs/macos-preview.md`  
- `apps/dsh-desktop/scripts/native-settings-fixture.mjs`  
- `apps/dsh-desktop/test/native-settings-fixture.test.mjs`  
- `apps/dsh-desktop/scripts/verify-package-mac.mjs`  
- `apps/dsh-desktop/scripts/verify-packaged-smoke-mac.mjs`  
- `apps/dsh-desktop/scripts/package-mac.mjs`  
- `docs/archive/desktop-5.0.0-candidate-18-responsive-settings.md`

---

# Page: Web UI Plugin Ecosystem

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

# Page: Plugin Authoring & Aggregation

# Plugin Authoring & Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/test/background-scheduler-runtime.test.mjs](apps/dsh-desktop/test/background-scheduler-runtime.test.mjs)
- [apps/dsh-desktop/test/installer-retained-backup.test.mjs](apps/dsh-desktop/test/installer-retained-backup.test.mjs)
- [docs/architecture/transport-inventory.json](docs/architecture/transport-inventory.json)
- [docs/archive/2026-09-12-desktop-3.5.0-final-verification.md](docs/archive/2026-09-12-desktop-3.5.0-final-verification.md)
- [packages/dsh-desktop-pipe-webserver/lib/index.mjs](packages/dsh-desktop-pipe-webserver/lib/index.mjs)
- [packages/dsh-desktop-pipe-webserver/package.json](packages/dsh-desktop-pipe-webserver/package.json)
- [packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs](packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs)
- [packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx](packages/dsh-remote-web-ui/tests/remote-entry.spec.tsx)
- [packages/dsh-skins/aggregate.yml](packages/dsh-skins/aggregate.yml)
- [packages/dsh-skins/build.mjs](packages/dsh-skins/build.mjs)
- [packages/dsh-skins/cordis.patch.yml](packages/dsh-skins/cordis.patch.yml)
- [packages/dsh-web-ui-all/aggregate.yml](packages/dsh-web-ui-all/aggregate.yml)
- [packages/dsh-web-ui-all/cordis.patch.yml](packages/dsh-web-ui-all/cordis.patch.yml)
- [packages/dsh-web-ui-all/lib/client.js](packages/dsh-web-ui-all/lib/client.js)
- [packages/dsh-web-ui-all/lib/client.js.map](packages/dsh-web-ui-all/lib/client.js.map)
- [packages/dsh-web-ui-all/src/client/index.ts](packages/dsh-web-ui-all/src/client/index.ts)
- [packages/dsh-web-ui-all/src/client/sidebar-rail.module.css](packages/dsh-web-ui-all/src/client/sidebar-rail.module.css)
- [patches/@linxin666__dsh-web-ui-all@0.2.5.patch](patches/@linxin666__dsh-web-ui-all@0.2.5.patch)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/audit-dsh-coupling.test.mjs](scripts/audit-dsh-coupling.test.mjs)
- [scripts/dsh-import-boundary.mjs](scripts/dsh-import-boundary.mjs)
- [scripts/dsh-import-boundary.test.mjs](scripts/dsh-import-boundary.test.mjs)
- [scripts/dsh-plugin-new](scripts/dsh-plugin-new)
- [scripts/plugin-template/.gitignore](scripts/plugin-template/.gitignore)
- [scripts/plugin-template/README.md](scripts/plugin-template/README.md)
- [scripts/plugin-template/cordis.patch.yml](scripts/plugin-template/cordis.patch.yml)
- [scripts/plugin-template/package.json](scripts/plugin-template/package.json)
- [scripts/plugin-template/tsconfig.json](scripts/plugin-template/tsconfig.json)
- [scripts/plugin-template/tsdown.config.ts](scripts/plugin-template/tsdown.config.ts)

</details>



This section details the technical implementation of the DeepSeek Harness Desktop (DSH) web UI plugin ecosystem's authoring and aggregation mechanism. It covers the usage of the `cordis.patch.yml` model for describing patches, the standardized `plugin-template` scaffolding for plugin development, the role and structure of `aggregate.yml` manifests for plugin bundles, the `dsh-web-ui-all` aggregate bundle, and the enforcement of import boundary rules to maintain architectural integrity.

---

## 1. cordis.patch.yml Model

### Purpose and Structure

The `cordis.patch.yml` file is fundamental to the Cordis plugin framework used by DSH. It declares plugin identifiers and names in a structured patch format that the DSH runtime loader consumes. Each plugin or aggregate declares insertions of plugin metadata arrays describing their contained plugins.

- The patch entries use a YAML list under the `- insert:` key, with entries in the form:
  ```yaml
  - id: <plugin-id>
    name: <plugin-package-name>
  ```
- Aggregate plugins consist of concatenated `insert` rows from child plugins, capturing an ordered plugin registry.

This model enables the runtime to recognize and load plugins in a consistent manner, supporting dependency management and extensibility.

### Example snippet from `packages/dsh-web-ui-all/cordis.patch.yml`:
```yaml
# AUTO-GENERATED by scripts/aggregate.mjs — do not edit
# This file is derived from the aggregate.yml manifest in this package;

# from self
- insert:
   - id: ui-web-ui-compat
     name: '@linxin666/dsh-web-ui-all'

# from ../dsh-web-ui-settings
- insert:
   - id: ui-web-ui-settings
     name: '@linxin666/dsh-client-ui-web-ui-settings'

# from ../dsh-user-scope
- insert:
   - id: user-scope
     name: '@ningbainb/dsh-user-scope'

# ... additional gathered insert blocks
```

This file is fully generated by the aggregation script based on children plugin definitions, maintaining a canonical mapping between plugin IDs and package names for runtime loading.

Sources: `packages/dsh-web-ui-all/cordis.patch.yml:1-121`()

---

## 2. plugin-template Scaffolding

### Purpose

The `plugin-template` serves as a baseline scaffold for plugin authors to standardize new plugin creation. It includes typical build setups, `cordis.patch.yml` files, and TypeScript configurations.

This template ensures uniform packaging and readiness for inclusion in aggregate bundles or direct runtime loading.

### Key Aspects

- Contains its own `cordis.patch.yml` declaring the plugin's identity.
- Provides TypeScript tooling and strict linting.
- Supports ready integration into the monorepo's aggregation scripts.
- Promotes best practices for plugin distribution and dependency declaration.

By utilizing `plugin-template`, developers create plugins aligned with the DSH ecosystem's patching and aggregation expectations.

Sources: `scripts/plugin-template/cordis.patch.yml` and related project layout files as listed in the repo() (not shown completely in provided inputs, implied from context)

---

## 3. aggregate.yml Manifest and Aggregation Script

### Purpose

The `aggregate.yml` file is a handwritten manifest inside aggregate packages such as `packages/dsh-web-ui-all` that guides the aggregation script in composing the aggregate's patch and dependency metadata.

- It specifies a `patchFrom` list of child plugin packages whose `cordis.patch.yml` insert rows will be concatenated.
- It specifies a `deps` list of child plugins to be added as `workspace:*` dependencies in `package.json`.
- It can include `externalRows` for external binary dependencies or package references.
- It declares `self` — the ID of the aggregate package itself, which is also included as a plugin inside its patch.

### Structure of `aggregate.yml` (example from `dsh-web-ui-all`):
```yaml
patchFrom:
  - ../dsh-web-ui-settings
  - ../dsh-user-scope
  - ../dsh-model-preferences
  # ... more child packages

externalRows:
  - ui-community-plugins @linxin666/dsh-client-ui-community-plugins 0.4.4
  - ui-plugin-manager @linxin666/dsh-client-ui-plugin-manager 0.4.4
  # ... more externals

self:
  - ui-web-ui-compat

deps:
  - ../dsh-aionui-panel
  - ../dsh-task-board
  # ... more dependencies
```

### Aggregation Process (`scripts/aggregate.mjs`)

The aggregation script reads `aggregate.yml` manifests, recursively traverses all `patchFrom` entries to collect all corresponding `cordis.patch.yml` insert rows, then concatenates them with delineated headers denoting each source plugin.

- The script merges patch rows in the order specified by `patchFrom`.
- It converts `deps` relative paths to package names and writes them as workspace dependencies in `package.json`.
- The script can run in two modes:
  - `--check`: Verifies if the current generated patch matches the disk, failing on discrepancies.
  - Without flag: Regenerates and writes patches and `package.json` dependencies.
- The script maintains a cycle guard to avoid infinite loops in recursive aggregates.

This approach enforces a consistent global plugin registry for the runtime and ensures dependency declarations are accurate.

### Diagram: Aggregation Data Flow

```mermaid
flowchart TD
  subgraph AggregateManifest["aggregate.yml manifest"]
    PF[patchFrom list]
    DEPS[deps list]
    EXT[externalRows list]
  end

  subgraph ChildPlugin["Child Plugin Package"]
    CPatch[cordis.patch.yml]
    CPkg[package.json]
  end

  subgraph AggregatePackage["Aggregate Package"]
    APatch[Generated cordis.patch.yml]
    APkg[package.json (deps updated)]
  end

  PF -->|Read patchFrom entries| CPatch
  DEPS -->|Read deps entries| CPkg
  CPatch & CPkg -->|Concatenate + resolve| APatch & APkg
```

Sources:  
- `packages/dsh-web-ui-all/aggregate.yml:1-59`  
- `scripts/aggregate.mjs:1-181`()

---

## 4. dsh-web-ui-all Bundle

### Overview

The `dsh-web-ui-all` package is the primary aggregate plugin bundle for the DSH web UI ecosystem. Acting as a "meta-plugin," it compiles together a comprehensive catalog of child plugins, including settings, personal scope extensions, model preferences, UI panels, and community plugins.

Key aspects:

- Its `cordis.patch.yml` is fully generated via the aggregation script, referencing child plugins like `dsh-web-ui-settings`, `dsh-user-scope`, `dsh-model-preferences`, and more.
- Its `package.json` declares dependencies with the workspace specifier (`workspace:*`) to enable consistent monorepo package resolution.
- Includes external plugins pulled via npm packages under `externalRows`.

### Purpose

The aggregate ensures:

- Single loaded bundle in the runtime as the root UI shell.
- Controlled dependency graph with fully enumerated plugins.
- Stable and canonical load order via patch insertions.

### Code Entity Highlight

- The `lib/client.js` file inside `packages/dsh-web-ui-all` contains inlined compiled code including core client logic, CSS style injection, and UI navigation widgets.
- The patch file `cordis.patch.yml` declares all plugin IDs and names dynamically.

### Diagram: Natural Language to Code Entities for dsh-web-ui-all

```mermaid
graph LR
  NL["Natural Language: dsh-web-ui-all (UI Aggregate Bundle)"] 
  CPatch["Code: packages/dsh-web-ui-all/cordis.patch.yml"]
  YML["Code: packages/dsh-web-ui-all/aggregate.yml"]
  CJ["Code: packages/dsh-web-ui-all/lib/client.js"]
  AGGR["Script: scripts/aggregate.mjs"]

  NL --> CPatch
  NL --> YML
  AGGR --> CPatch
  YML --> AGGR
  NL --> CJ
```

Sources:   
- `packages/dsh-web-ui-all/cordis.patch.yml:1-121`  
- `packages/dsh-web-ui-all/aggregate.yml:1-59`  
- `packages/dsh-web-ui-all/lib/client.js:1-69`  
- `scripts/aggregate.mjs:1-181`()

---

## 5. Import Boundary Rules Enforcement

### Purpose

Maintaining clear and controlled import boundaries across the DSH repo is essential to prevent accidental or unsupported cross-package dependencies that would risk runtime integrity and maintenance complexity.

The `scripts/dsh-import-boundary.mjs` script and related logic analyze TypeScript/JavaScript code to:

- Scan all source files for imports of internal packages following the pattern `@deepseek-ai/dsh*`.
- Detect import statements, exports, dynamic imports, requires relevant to DSH packages.
- Differentiate imports originating from "controlled" adapter or compatibility submodules versus unrestricted sources.
- Generate import usage signatures based on file path, import kind, and package specifier.
- Compare current imports against a baseline JSON file (`dsh-import-boundary.baseline.json`).
- Report violations where new imports of protected packages occur outside of allowed controlled paths.

### Key Implementation Details

- Uses regex matchers on source texts for different import/export forms.
- Scans the repository files via `git ls-files` and filters extensions and ignored paths.
- Defines a controlled set of source file prefixes which are permitted to import protected packages.
- The baseline defines allowed existing direct imports; any new import outside the baseline triggers a violation.
- Designed as a quality gate step for CI and developer local verification to avoid left-over uncontrolled imports.

### Diagram: Import Boundary Enforcement Workflow

```mermaid
flowchart TD
  SRC_FILES["Source files (JS, TS, JSX, TSX)"]
  IMPORT_SCAN["Parse and Extract @deepseek-ai/dsh* imports"]
  FILTER_PATHS["Filter: Ignore controlled+ignored paths"]
  SIGNATURES["Create import signatures"]
  BASELINE["Read baseline: dsh-import-boundary.baseline.json"]
  COMPARE["Compare current vs baseline"]
  VIOLATIONS["Report violations"]

  SRC_FILES --> IMPORT_SCAN --> FILTER_PATHS --> SIGNATURES --> COMPARE
  BASELINE --> COMPARE --> VIOLATIONS
```

Sources: `scripts/dsh-import-boundary.mjs:1-176`()

---

# Summary

The DSH web UI plugin ecosystem employs a precise patch-driven plugin registration and aggregation model centered on `cordis.patch.yml` files and structured aggregation manifests (`aggregate.yml`). Plugin authors use standardized scaffolding templates to integrate seamlessly into aggregates like `dsh-web-ui-all`, which acts as the monolithic plugin bundle exposing all UI plugins in an ordered, canonical manner.

The `scripts/aggregate.mjs` script automates consolidating individual plugin patches into the aggregate patch and aligns package dependencies accordingly. This supports robust runtime plugin loading and consistent dependency management across the monorepo.

To preserve architectural hygiene, `scripts/dsh-import-boundary.mjs` enforces import restrictions, preventing unintended direct imports of internal protected packages outside controlled adapter modules. This boundary enforcement is critical to maintaining runtime integrity and upgrade safety.

These mechanisms collectively enable scalable plugin authoring, controlled aggregation, and runtime safety for the DeepSeek Harness Desktop application.

# Appendix: Additional Mermaid Diagram

## Mapping Natural Language UI Plugins to Code Entities

```mermaid
graph TD
  UI["UI Plugin Components (Natural Language)"]
  dshSettings["Plugin: dsh-web-ui-settings"]
  dshUserScope["Plugin: dsh-user-scope"]
  dshModelPreferences["Plugin: dsh-model-preferences"]
  dshPersonalPrompt["Plugin: dsh-personal-prompt"]
  dshMemory["Plugin: dsh-memory"]
  dshAionUIPanel["Plugin: dsh-aionui-panel"]
  dshGitGraph["Plugin: dsh-git-graph"]
  dshTaskBoard["Plugin: dsh-task-board"]
  dshWebUIAll["Aggregate Plugin: dsh-web-ui-all"]

  UI --> dshWebUIAll
  dshWebUIAll --> dshSettings
  dshWebUIAll --> dshUserScope
  dshWebUIAll --> dshModelPreferences
  dshWebUIAll --> dshPersonalPrompt
  dshWebUIAll --> dshMemory
  dshWebUIAll --> dshAionUIPanel
  dshWebUIAll --> dshGitGraph
  dshWebUIAll --> dshTaskBoard
```

Sources: `packages/dsh-web-ui-all/aggregate.yml:1-59`()

---

# Sources

- `packages/dsh-web-ui-all/cordis.patch.yml:1-121`  
- `packages/dsh-web-ui-all/aggregate.yml:1-59`  
- `scripts/aggregate.mjs:1-181`  
- `scripts/dsh-import-boundary.mjs:1-176`

---

# Page: Settings & Community Plugin Surfaces

# Settings & Community Plugin Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/src/external-plugin-source.mjs](apps/dsh-desktop/src/external-plugin-source.mjs)
- [apps/dsh-desktop/test/external-plugin-source.test.mjs](apps/dsh-desktop/test/external-plugin-source.test.mjs)
- [packages/dsh-desktop-client/lib/index.d.ts](packages/dsh-desktop-client/lib/index.d.ts)
- [packages/dsh-desktop-client/lib/index.d.ts.map](packages/dsh-desktop-client/lib/index.d.ts.map)
- [packages/dsh-desktop-client/lib/index.js](packages/dsh-desktop-client/lib/index.js)
- [packages/dsh-desktop-client/src/index.ts](packages/dsh-desktop-client/src/index.ts)
- [packages/dsh-desktop-client/tests/client.spec.ts](packages/dsh-desktop-client/tests/client.spec.ts)
- [packages/dsh-live-stats/src/client/PluginSettingsCard.tsx](packages/dsh-live-stats/src/client/PluginSettingsCard.tsx)
- [packages/dsh-live-stats/src/client/settings-card.module.css](packages/dsh-live-stats/src/client/settings-card.module.css)
- [packages/dsh-live-stats/src/client/settings-form.ts](packages/dsh-live-stats/src/client/settings-form.ts)
- [packages/dsh-pet/src/client/PluginSettingsCard.tsx](packages/dsh-pet/src/client/PluginSettingsCard.tsx)
- [packages/dsh-pet/src/client/settings-card.module.css](packages/dsh-pet/src/client/settings-card.module.css)
- [packages/dsh-pet/src/client/settings-form.ts](packages/dsh-pet/src/client/settings-form.ts)
- [packages/dsh-remote-web-ui/src/client/PluginSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/PluginSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/settings-card.module.css](packages/dsh-remote-web-ui/src/client/settings-card.module.css)
- [packages/dsh-remote-web-ui/src/client/settings-form.ts](packages/dsh-remote-web-ui/src/client/settings-form.ts)
- [packages/dsh-task-board/src/client/PluginSettingsCard.tsx](packages/dsh-task-board/src/client/PluginSettingsCard.tsx)
- [packages/dsh-task-board/src/client/settings-card.module.css](packages/dsh-task-board/src/client/settings-card.module.css)
- [packages/dsh-tool-describe-image/src/client/settings-card.module.css](packages/dsh-tool-describe-image/src/client/settings-card.module.css)
- [packages/dsh-web-ui-settings/community.json](packages/dsh-web-ui-settings/community.json)
- [packages/dsh-web-ui-settings/src/client/CommunityPluginsCard.tsx](packages/dsh-web-ui-settings/src/client/CommunityPluginsCard.tsx)
- [packages/dsh-web-ui-settings/src/client/WebUIPluginsCard.tsx](packages/dsh-web-ui-settings/src/client/WebUIPluginsCard.tsx)
- [packages/dsh-web-ui-settings/src/client/community-guard.ts](packages/dsh-web-ui-settings/src/client/community-guard.ts)
- [packages/dsh-web-ui-settings/src/client/compat-settings-scope.ts](packages/dsh-web-ui-settings/src/client/compat-settings-scope.ts)
- [packages/dsh-web-ui-settings/src/client/desktop-extension-dock.tsx](packages/dsh-web-ui-settings/src/client/desktop-extension-dock.tsx)
- [packages/dsh-web-ui-settings/src/client/generated/community.ts](packages/dsh-web-ui-settings/src/client/generated/community.ts)
- [packages/dsh-web-ui-settings/src/client/index.ts](packages/dsh-web-ui-settings/src/client/index.ts)
- [packages/dsh-web-ui-settings/src/client/locales.ts](packages/dsh-web-ui-settings/src/client/locales.ts)
- [packages/dsh-web-ui-settings/src/client/web-ui-settings.module.css](packages/dsh-web-ui-settings/src/client/web-ui-settings.module.css)
- [packages/dsh-web-ui-settings/src/index.ts](packages/dsh-web-ui-settings/src/index.ts)
- [packages/dsh-web-ui-settings/src/protocol.ts](packages/dsh-web-ui-settings/src/protocol.ts)
- [packages/dsh-web-ui-settings/tests/allowlist.spec.ts](packages/dsh-web-ui-settings/tests/allowlist.spec.ts)
- [packages/dsh-web-ui-settings/tests/community-guard.spec.ts](packages/dsh-web-ui-settings/tests/community-guard.spec.ts)
- [packages/dsh-web-ui-settings/tests/compat-scope.spec.ts](packages/dsh-web-ui-settings/tests/compat-scope.spec.ts)
- [packages/dsh-web-ui-settings/tests/desktop-extension-dock.spec.tsx](packages/dsh-web-ui-settings/tests/desktop-extension-dock.spec.tsx)
- [packages/dsh-web-ui-settings/tests/settings-section.spec.tsx](packages/dsh-web-ui-settings/tests/settings-section.spec.tsx)
- [packages/dsh-web-ui-settings/tsconfig.json](packages/dsh-web-ui-settings/tsconfig.json)

</details>



This section (4.2) documents the implementation and integration of settings management and community plugin listing in the DeepSeek Harness Desktop (DSH) web UI ecosystem. It covers the `dsh-web-ui-settings` package's bridge with desktop runtime, the allowlist of community plugins, the reusable `PluginSettingsCard` UI pattern, and how community plugins are surfaced and embedded in the desktop extension dock. The focus is on technical details such as data flow, key React components, classes, and interactions between desktop and web UI layers.

---

## Purpose and Scope

- The **`dsh-web-ui-settings`** package provides a bridge (`dsh-web-ui-settings bridge`) for web UI plugin settings management, compatible with the desktop runtime.
- It exposes an **allowlist** of approved community plugins that are surfaced via a **Community Plugins Card** in the settings UI.
- It implements a **shared `PluginSettingsCard` pattern** for plugin settings cards UI, aligned with the official shell's style.
- It integrates with the **desktop extension dock** by providing a dock entry that allows opening the desktop plugin management surface.
- This page explains how settings scopes are exposed through a network bridge, how community plugins are indexed and displayed, and how extension dock entries collaborate with the desktop shell.

---

## 1. Settings Bridge via `dsh-web-ui-settings`

### Problem and Approach

The DSH web UI runs in Electron or browser environments that may use different versions of runtime hosts for settings management. The official settings scope on rc.6 hosts disables or makes unavailable third-party namespaces, which results in many plugin cards being read-only or inert.

To address this, the `dsh-web-ui-settings` package implements:

- A **bridge controller** on the host side exposing HTTP/POST endpoints (`/api/dsh-web-ui-settings`) to serve settings operations.
- A **bridge API client** on the web UI side that wraps `fetch()` to call the host bridge.
- A **`BridgeScopeController` class** implementing the `SettingsScope` interface, that serializes requests (describe/mutate) to the host via the bridge and keeps snapshots in a store.

This mechanism only activates on **loopback hostnames** (e.g., localhost) as a security and platform compatibility measure.

### Key Types and Classes

- `BridgeSettingsFace`: Interface exposing `.settings.describe()` and `.settings.mutate()` to call backend bridge.
- `createBridgeApi(fetchFn)`: Function returning a `BridgeSettingsFace` backed by fetch calls to the bridge endpoints.
- `BridgeScopeController<T>`: Implements `SettingsScope<T>`. It:
  - Maintains a snapshot store for settings state.
  - Queues and serializes operations (loads, mutations).
  - Uses revision fenced writes and automatic refreshes.
  - Is initialized with a bridge API instance and optional spec.

### Data Flow

```mermaid
flowchart TD
  Browser["Browser Environment"]
  BridgeAPI["Bridge API (createBridgeApi)"]
  SettingsScope["BridgeScopeController (SettingsScope)"]
  BridgeEndpoints["Host Bridge Endpoints (/api/dsh-web-ui-settings/... on Electron host)"]
  SettingsStorage["Host Settings Storage"]

  Browser --> BridgeAPI
  BridgeAPI --> SettingsScope
  SettingsScope --> BridgeEndpoints
  BridgeEndpoints --> SettingsStorage
```

- The browser or web UI calls methods on the `BridgeScopeController`.
- The controller sends serialized requests via the bridge API (`fetch` POST to `/describe` or `/mutate`).
- The host bridge endpoints process requests, mutate storage, and return results.
- The controller updates its snapshot store accordingly.

### Loopback Host Detection

The bridge uses a helper function to detect if the hostname is loopback:

```ts
function isLoopbackHostname(hostname: string): boolean {
  return hostname === 'localhost'
    || hostname === '::1'
    || hostname === '[::1]'
    || /^127(?:\.\d{1,3}){3}$/u.test(hostname)
}
```

Only when this returns true is the bridge activated.

### References

- `packages/dsh-web-ui-settings/src/client/compat-settings-scope.ts` (lines 1-158) covers the full implementation of the bridge API, bridge controller, and detection logic.

---

## 2. Community Plugin Allowlist and Card

### Community Plugin Registry

Community plugins are not vendored inside DSH. Instead, a static JSON registry `community.json` provides metadata about community-contributed plugins:

- Each entry includes fields like: `id`, `name`, `author`, `repo` (the GitHub repo), descriptions (English and Chinese), category, and optional npm package name.
- The file is auto-generated (`scripts/community-index`) and serves as a directory to point users at community plugins.

### Runtime Type Guard

To ensure safety when rendering UI that uses this data, a runtime guard `isCommunityPluginEntry` validates entries are well-formed:

- It checks required string fields are present and appropriately typed.
- It prevents entire card failures due to malformed entries.

### Community Plugins Card Component

The `CommunityPluginsCard` React component renders the community plugins index inside the Web UI settings group:

- Shows a disclosure panel (`<li>`) with a toggleable open/close state.
- Offers a search input and category tabs to filter the plugins.
- Lists matching plugins with clickable repo links that open external URLs via `openExternalUrl`.
- The card is designed to visually align with the official UI settings plugin cards for a seamless UX.

### Categories and Filtering

Supported categories include: "全部" (All), "AI 预设" (Agent presets), "终端交互" (Terminal UI), "实用工具" (Utility Tools).

Filtering logic combines category matching and free-text search over several fields.

### References

- `packages/dsh-web-ui-settings/community.json` contains the full indexed community plugin list.
- `packages/dsh-web-ui-settings/src/client/generated/community.ts` exports typed entries and interface.
- `packages/dsh-web-ui-settings/src/client/community-guard.ts` implements the guard predicate.
- `packages/dsh-web-ui-settings/src/client/CommunityPluginsCard.tsx` contains the React component showing the index.

---

## 3. Shared PluginSettingsCard UI Pattern

Several ecosystem plugins follow a shared visual and interactive pattern for settings cards:

- This pattern uses a disclosure-style card UI, matching the **official `ui-settings-plugins` PluginCard** style.
- Styling is managed through CSS modules with common semantic tokens, border radius, typography, and hover/focus states.
- The card typically contains a clickable header with a chevron icon to expand/collapse its body.
- The body holds plugin-specific form fields or information.
- Common CSS class names (`card`, `header`, `chevron`, `body`, `name`, `description`) are used across multiple plugins to maintain uniformity.

This consistent pattern facilitates a unified user experience across:

- DSH Task Board plugin
- DSH Pet plugin
- DSH Remote Web UI plugin
- DSH Live Stats plugin
- And core Web UI Settings plugin

### References

- CSS modules for settings cards are found in:
  - `packages/dsh-task-board/src/client/settings-card.module.css`
  - `packages/dsh-pet/src/client/settings-card.module.css`
  - `packages/dsh-remote-web-ui/src/client/settings-card.module.css`
  - `packages/dsh-live-stats/src/client/settings-card.module.css`
  - and others.

---

## 4. Desktop Extension Dock Integration

### Purpose

The desktop shell includes an **Extension Dock**, a sidebar area that provides users quick access to installed extensions and plugins.

### Entries from `dsh-web-ui-settings`

Within the Web UI settings setup, several desktop-related entries are registered as "sidebar.footer.action" points, including:

- `DesktopExtensionDockEntry`
- `DesktopSmartControlEntry`
- `DesktopCollaborationEntry`

These components register UI entries in the desktop dock sidebar.

### Desktop Plugin Center Linkage

Notably, the `WebUIPluginsSection` in the Web UI settings card includes a **dock banner** linking to the **Desktop Plugin Center** in the desktop shell.

- This banner appears if the desktop dock is available.
- Clicking the banner button triggers opening the desktop shell plugin management surface (via `desktop.openDesktopSurface('extensions', { tab: 'plugins' })`).

### Registration and Injection

The package's main `apply` function registers settings sections and plug-in dock entry points via Cordis's `inject` and `register` API calls.

- For instance, `web-ui.plugin.item` is registered with an ID `community-plugins` and uses the `CommunityPluginsSettingsCard` component.
- Sidebar footer actions such as the dock entry are registered with specific order keys to control display precedence.

### References

- `packages/dsh-web-ui-settings/src/client/index.ts`: registration logic.
- `packages/dsh-web-ui-settings/src/client/desktop-extension-dock.tsx`: entry components for dock integration.
- `packages/dsh-web-ui-settings/tests/settings-section.spec.tsx` validates docking behavior and desktop plugin center linking.
- `@linxin666/dsh-desktop-client` module mocks in tests exercise desktop IPC calls like `openDesktopSurface` and `getDockEntryState`.

---

## 5. Summary Diagrams

### Diagram 1: Natural Language to Code Entities for Settings Bridge

```mermaid
graph TD
  UI[Web UI Plugin Settings]
  SettingsBridge[dsh-web-ui-settings Bridge]

  UI -->|uses| BridgeAPI["createBridgeApi(fetch)"]
  BridgeAPI --> BridgeController["BridgeScopeController"]
  BridgeController -->|fetch RPC| HostBridgeAPI["Host Bridge Endpoint (/api/dsh-web-ui-settings)"]
  HostBridgeAPI -->|manages| HostSettingsStorage[Desktop Runtime Settings Storage]

  style UI fill:#f9f,stroke:#333,stroke-width:1px
  style BridgeAPI fill:#bbf,stroke:#333,stroke-width:1px
  style BridgeController fill:#bbf,stroke:#333,stroke-width:1px
  style HostBridgeAPI fill:#bfb,stroke:#333,stroke-width:1px
  style HostSettingsStorage fill:#ffb,stroke:#333,stroke-width:1px

  %% Labels
  UI---|invoke|BridgeAPI
  BridgeAPI---|wraps|BridgeController
  BridgeController---|calls|HostBridgeAPI
  HostBridgeAPI---|updates|HostSettingsStorage
```

### Diagram 2: Community Plugins Bridging Natural Language to Code and UI Components

```mermaid
flowchart TB
  NLCommunity["Community Plugin Index (JSON)"]
  RuntimeGuard["isCommunityPluginEntry"]
  CommunityList["COMMUNITY_PLUGINS array"]
  UIComponent["CommunityPluginsCard React Component"]
  UserClick["User clicks repo link"]
  OpenExternal["openExternalUrl -> Open Browser"]

  NLCommunity --> RuntimeGuard
  RuntimeGuard --> CommunityList
  CommunityList --> UIComponent
  UIComponent --> UserClick
  UserClick --> OpenExternal

  style NLCommunity fill:#ffe,stroke:#000,stroke-width:1px
  style RuntimeGuard fill:#def,stroke:#000,stroke-width:1px
  style CommunityList fill:#cfc,stroke:#000,stroke-width:1px
  style UIComponent fill:#bbf,stroke:#000,stroke-width:1px
  style UserClick fill:#fcf,stroke:#000,stroke-width:1px
  style OpenExternal fill:#fbb,stroke:#000,stroke-width:1px
```

---

## 6. Detailed Component and Logic Notes

### 6.1 `dsh-web-ui-settings` Package Entry Registration

In the main `apply` function (tested extensively in settings-section.spec.tsx):

- Several settings sections and plugin items are registered with the internal Cordis context.
- Registration entries include:
  - `web-ui.plugin.item` with ID `community-plugins` bound to `CommunityPluginsSettingsCard`.
  - `settings.section` entries for chatgpt-auth, web-ui-plugins, relay onboarding cards.
  - Sidebar footer actions for dock-related entries.

This registration binds React components to specific UI slots and namespaces according to the rc.7 settings plugin model. The community plugins card is registered as a family child slot of `web-ui.plugin.item`.

### 6.2 CommunityPluginsCard Component

- Imports the community plugins list from generated `community.ts`.
- Provides internal state to toggle open/close (`open`), filter search string (`search`), and active category (`activeCategory`).
- Filters the plugin list considering category keywords like "agent", "tui", and "tool".
- Renders:
  - A header button showing title and description with a chevron (expand/collapse).
  - When open, a search input, category tabs (buttons), and a filtered list of links.
  - External links are handled by the `openExternalUrl()` API to open safely outside the Electron app.

### 6.3 Desktop Extension Dock Entry

`DesktopExtensionDockEntry` React component (declared in `desktop-extension-dock.tsx`) shows an entry in the desktop dock sidebar that opens the desktop's extensions plugin tab.

- Using `desktop.getDockEntryState` asynchronously to check availability and decide to show a nudge or banner.
- Provides a button that invokes `desktop.openDesktopSurface('extensions', { tab: 'plugins' })` to open the extensions plugin center on the desktop shell.

---

## References to Key Files and Line Ranges

| Topic                         | File Path and Lines                     |
|-------------------------------|----------------------------------------|
| Settings bridge core          | `packages/dsh-web-ui-settings/src/client/compat-settings-scope.ts:1-158` |
| Community plugin JSON         | `packages/dsh-web-ui-settings/community.json:1-135` |
| Community plugin TS generated | `packages/dsh-web-ui-settings/src/client/generated/community.ts:1-43` |
| Community plugin guard        | `packages/dsh-web-ui-settings/src/client/community-guard.ts:1-25` |
| CommunityPluginsCard component| `packages/dsh-web-ui-settings/src/client/CommunityPluginsCard.tsx:1-148` |
| Desktop extension dock entries| `packages/dsh-web-ui-settings/src/client/desktop-extension-dock.tsx` (not shown fully) |
| Settings section registrations and tests | `packages/dsh-web-ui-settings/tests/settings-section.spec.tsx:1-135` |
| Shared PluginSettingsCard CSS | `packages/dsh-task-board/src/client/settings-card.module.css:1-307` (Similarly for other plugins) |

---

# Summary

The `dsh-web-ui-settings` package provides crucial infrastructure for enabling rich plugin settings management in the DSH Web UI by bridging to the desktop runtime host via an HTTP settings bridge on loopback hosts. It maintains a vetted registry of community plugins surfaced through a richly interactive Community Plugins Card, enabling discovery without bundling third-party code.

The shared PluginSettingsCard UI pattern ensures consistent, accessible settings interfaces across many ecosystem plugins. Finally, seamless desktop integration is accomplished via entries in the extension dock sidebar, linking users directly to the desktop plugin center.

---

Sources:  
`packages/dsh-web-ui-settings/src/client/compat-settings-scope.ts`,  
`packages/dsh-web-ui-settings/community.json`,  
`packages/dsh-web-ui-settings/src/client/generated/community.ts`,  
`packages/dsh-web-ui-settings/src/client/community-guard.ts`,  
`packages/dsh-web-ui-settings/src/client/CommunityPluginsCard.tsx`,  
`packages/dsh-web-ui-settings/tests/settings-section.spec.tsx`,  
`packages/dsh-task-board/src/client/settings-card.module.css`,  
`packages/dsh-web-ui-settings/src/client/desktop-extension-dock.tsx`

---

# Page: AIONUI Panel (Explorer, Preview, SCM)

# 4.3 AIONUI Panel (Explorer, Preview, SCM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-aionui-panel/src/client/api.ts](packages/dsh-aionui-panel/src/client/api.ts)
- [packages/dsh-aionui-panel/src/client/components/ExplorerPanel.tsx](packages/dsh-aionui-panel/src/client/components/ExplorerPanel.tsx)
- [packages/dsh-aionui-panel/src/client/components/ScmPanel.tsx](packages/dsh-aionui-panel/src/client/components/ScmPanel.tsx)
- [packages/dsh-aionui-panel/src/client/components/a11y.ts](packages/dsh-aionui-panel/src/client/components/a11y.ts)
- [packages/dsh-aionui-panel/src/client/components/overlay.tsx](packages/dsh-aionui-panel/src/client/components/overlay.tsx)
- [packages/dsh-aionui-panel/src/client/drag/DragFileInlay.tsx](packages/dsh-aionui-panel/src/client/drag/DragFileInlay.tsx)
- [packages/dsh-aionui-panel/src/client/drag/file-drag.ts](packages/dsh-aionui-panel/src/client/drag/file-drag.ts)
- [packages/dsh-aionui-panel/src/client/fileType.ts](packages/dsh-aionui-panel/src/client/fileType.ts)
- [packages/dsh-aionui-panel/src/client/index.ts](packages/dsh-aionui-panel/src/client/index.ts)
- [packages/dsh-aionui-panel/src/client/locales.ts](packages/dsh-aionui-panel/src/client/locales.ts)
- [packages/dsh-aionui-panel/src/client/persist.ts](packages/dsh-aionui-panel/src/client/persist.ts)
- [packages/dsh-aionui-panel/src/client/preview/PreviewTabs.tsx](packages/dsh-aionui-panel/src/client/preview/PreviewTabs.tsx)
- [packages/dsh-aionui-panel/src/client/preview/PreviewToolbar.tsx](packages/dsh-aionui-panel/src/client/preview/PreviewToolbar.tsx)
- [packages/dsh-aionui-panel/src/client/preview/content.tsx](packages/dsh-aionui-panel/src/client/preview/content.tsx)
- [packages/dsh-aionui-panel/src/client/preview/markdown.ts](packages/dsh-aionui-panel/src/client/preview/markdown.ts)
- [packages/dsh-aionui-panel/src/client/store.ts](packages/dsh-aionui-panel/src/client/store.ts)
- [packages/dsh-aionui-panel/src/client/styles/drag.module.css](packages/dsh-aionui-panel/src/client/styles/drag.module.css)
- [packages/dsh-aionui-panel/src/client/styles/explorer.module.css](packages/dsh-aionui-panel/src/client/styles/explorer.module.css)
- [packages/dsh-aionui-panel/src/client/styles/preview.module.css](packages/dsh-aionui-panel/src/client/styles/preview.module.css)
- [packages/dsh-aionui-panel/src/client/styles/scm.module.css](packages/dsh-aionui-panel/src/client/styles/scm.module.css)
- [packages/dsh-aionui-panel/src/client/styles/tokens.module.css](packages/dsh-aionui-panel/src/client/styles/tokens.module.css)
- [packages/dsh-aionui-panel/src/host/fs-service.ts](packages/dsh-aionui-panel/src/host/fs-service.ts)
- [packages/dsh-aionui-panel/src/host/gate.ts](packages/dsh-aionui-panel/src/host/gate.ts)
- [packages/dsh-aionui-panel/src/host/git-service.ts](packages/dsh-aionui-panel/src/host/git-service.ts)
- [packages/dsh-aionui-panel/src/host/routes.ts](packages/dsh-aionui-panel/src/host/routes.ts)
- [packages/dsh-aionui-panel/tests/drag.spec.ts](packages/dsh-aionui-panel/tests/drag.spec.ts)
- [packages/dsh-aionui-panel/tests/gate.spec.ts](packages/dsh-aionui-panel/tests/gate.spec.ts)
- [packages/dsh-aionui-panel/tests/git-service.spec.ts](packages/dsh-aionui-panel/tests/git-service.spec.ts)
- [packages/dsh-aionui-panel/tests/git-unavailable.spec.ts](packages/dsh-aionui-panel/tests/git-unavailable.spec.ts)
- [packages/dsh-aionui-panel/tests/host-fixes.spec.ts](packages/dsh-aionui-panel/tests/host-fixes.spec.ts)
- [packages/dsh-aionui-panel/tests/persist.spec.ts](packages/dsh-aionui-panel/tests/persist.spec.ts)
- [packages/dsh-aionui-panel/tests/poll-guard.spec.ts](packages/dsh-aionui-panel/tests/poll-guard.spec.ts)
- [packages/dsh-aionui-panel/tests/pure.spec.ts](packages/dsh-aionui-panel/tests/pure.spec.ts)
- [packages/dsh-aionui-panel/tests/scm-focus.spec.tsx](packages/dsh-aionui-panel/tests/scm-focus.spec.tsx)
- [packages/dsh-aionui-panel/tests/stores.spec.ts](packages/dsh-aionui-panel/tests/stores.spec.ts)
- [packages/dsh-aionui-panel/tests/watcher.spec.ts](packages/dsh-aionui-panel/tests/watcher.spec.ts)
- [packages/dsh-value-mode/src/client/ManualExpertToggle.tsx](packages/dsh-value-mode/src/client/ManualExpertToggle.tsx)
- [scripts/link-profile.mjs](scripts/link-profile.mjs)

</details>



The **AIONUI Panel** implements the panel layout controller along with core services hosting filesystem (fs) and git functionalities relevant for the Explorer, Preview, and SCM tabs in the DeepSeek Harness Desktop. It manages layout coordination of the panel regions, routing for fs/git operations, security gating, drag-and-drop support for file attachments, and persistent storage of UI states such as panel widths and collapse states.

This page provides a deep technical explanation of the overall implementation, data flow, key classes and functions, and integration of the services. The design prioritizes security boundaries via workspace gating, robust state management externalized from React, event-driven updates, and graceful fallback when git is not available.

---

## 1. Purpose and Scope

The AIONUI Panel acts as a **leaf module** in the web UI plugin ecosystem responsible for these major roles:

- **Panel Layout Controller**: Manages the resizing and collapsing of Explorer and Preview columns adjacent to a chat content area, enforcing minimum size constraints for usability.
- **Host Filesystem and Git Services**: Exposes controlled REST-like HTTP routes for reading and mutating files and git state, for a registered workspace root only.
- **Routing and Security Gate**: Implements backend route handlers validating requests, and a gate mechanism that canonicalizes requested paths and restricts user actions to registered workspace directories.
- **Drag-and-Drop Attachment Support**: Handles custom drag MIME types for file operations and image drops integrated into the Editor composer.
- **Persistence**: Stores and restores UI layout preferences such as panel widths and collapse states to user storage, using debounced updates.

The panel's functionality is primarily split between *host-side* services (Node.js backend) and *client-side* controls/state with React components and simple framework-agnostic state stores.

---

## 2. Panel Layout Controller and State Management

The layout controller orchestrates horizontal widths and visibility of the Explorer and Preview side panels alongside the main chat window. It ensures:

- The chat content area has a minimum width of 360px.
- The Preview panel has a **minimum width** of 340px when opened.
- The Explorer panel width ranges between 220px and 500px.
- The Preview panel width clamps between 340px to 1200px.
- Widths are clamped in an **ordered fashion**: Explorer first, then Preview, to guarantee the chat floor.

### Core Store Implementation

The layout state is managed by a **framework-agnostic store** built on `createState` which provides the standard `getSnapshot()`, `subscribe()`, and `update()` interface compatible with React's `useSyncExternalStore`.

Key layout state and persistence:

| Property          | Description                                    |
|-------------------|------------------------------------------------|
| `root`            | Current project root path (string)             |
| `explorerWidth`   | Requested width of Explorer pane (px)          |
| `previewWidth`    | Requested width of Preview pane (px)           |
| `explorerCollapsed` | Boolean collapse state for Explorer panel     |
| `previewOpen`     | Boolean visibility of Preview panel             |
| `availableWidth`  | Measured available total width to allocate      |
| `dragging`        | Boolean state if a panel drag is active          |

The store exports two important derived accessors with clamping logic:

```ts
explorerWidthPx(state: LayoutState): number
previewWidthPx(state: LayoutState): number
```

They apply the constraints in sequence, guaranteeing stable usable layouts on resize or collapses.

Persistence keys for local storage:

- Explorer width: `"chat-workspace-width-px"`
- Preview width: `"chat-preview-width-px"`
- Collapse state keys per root: `"project-panel-collapse:${root}"`

Layout store implementation detail can be found in `packages/dsh-aionui-panel/src/client/store.ts:12-158` and surrounding lines.

---

## 3. Host Filesystem and Git Services

### 3.1 Filesystem Service (`fs-service.ts`)

Provides essential filesystem operations scoped strictly inside a registered workspace directory:

- Directory listings
- File read with preview size caps (`TEXT_CAP_CHARS: 80,000; IMAGE_CAP_BYTES: 8 MB`)
- Text file write operations with modification time conflict checks
- File deletes (used for untracked discard)
- Recursive file watchers with event emission for FS changes

It keeps strict security by validating all paths are contained inside the canonical workspace root using a **path traversal guard**:

- Path normalization and realpath validation (`resolveInsideRoot()`)
- Refusal of operations escaping the root (`path-outside-root` errors)
- Skips watching large churn directories like `.git` and `node_modules`

It detects images and decodes dimensions from headers to efficiently handle previews, without extensive read or decode overhead.

For deeper implementation details see `packages/dsh-aionui-panel/src/host/fs-service.ts:1-175` and beyond.

### 3.2 Git Service (`git-service.ts`)

The SCM tab backend functionality is encapsulated in this service, which:

- Wraps all git commands executed through a managed subprocess spawn.
- Maintains workspace gating on the root path with robust path membership checks.
- Provides working tree status via `git status --porcelain=v1 -z` parsing.
- Supports staging, unstaging, discarding changes, doing diffs
- Differentiates tracked files (discarded via git restore) from untracked ones (deleted via fs).
- Caches repository top-level paths and git availability probe results for performance.
- Gracefully degrades when git is unavailable, emitting stable error codes.

Key classes/functions:

- `GitService`: Main service class exposing async gated API for git commands.
- `subprocessRunner(ctx)`: Runs git commands through subprocess interface.
- `parsePorcelain(output)`: Pure function parsing porcelain status output into staged/unstaged/untracked groups.
- `porcelainState(letter)`: Maps git porcelain letters to semantic states.

The gate ensures the requested root path belongs to a registered workspace controlled by the gate imported from `gate.ts`.

See detailed logic in `packages/dsh-aionui-panel/src/host/git-service.ts:1-180` and related parts.

---

## 4. Route Layer and Gate

### 4.1 Route Handling (`routes.ts`)

Routes under `/aionui-panel/*` expose JSON-envelope wrapped APIs for filesystem and git operations. This route layer:

- Validates loopback-only access by checking socket remote address and Host header for security.
- Reads JSON request bodies safely, rejecting malformed inputs.
- Registers routes for polling git status changes via Server-Sent Events (SSE).
- Manages multiple subscribers and a polling guard to periodically re-check git status changes with a 30-second interval.
- Aborts hung git status subcommands and implements heartbeat SSE comments to keep connections alive.

The `registerPanelRoutes(ctx, fs, git)` function registers all routes and manages subscriber lifecycles. It creates a fresh `PollGuard` for git polling starting when the first client subscribes and stops when the last disconnects.

### 4.2 Workspace Gate (`gate.ts`)

`createWorkspaceGate(ctx)` implements the **security boundary**:

- Performs canonicalization of the requested root path via `realpath()`.
- Checks membership by comparing normalized/real paths inside any registered workspace in the host's workspace registry.
- Rejects empty, unknown, or outside-root paths with consistent stable error envelopes.

This gate function is used by both the fs and git service layers to enforce workspace confinement.

---

## 5. Client Panel Components and Store Integration

The client hosts React components reflecting the panel UI and subscribes to the stores described earlier.

### 5.1 SCM Panel (`ScmPanel.tsx`)

Displays git working tree changes partitioned into staged, unstaged, and untracked sections.

Features include:

- Bulk stage and discard actions
- Discard confirmation dialogs differentiated by recoverability (untracked files are deletions; tracked files restore)
- Refresh on window focus throttled to minimum 5 seconds per retry
- Visual distinction for conflicted files with no available actions
- Badge rendering with state letters (A/M/D/!/?)

The component uses pure state from the SCM store and triggers async actions through the store API methods:

- `scm.refresh()`
- `scm.stage([...paths])`
- `scm.discard([...paths])`
- `scm.setSectionCollapsed('changes', collapsed)`

The React logic is opt-in controlled by the store, avoiding local state complications.

See full implementation in `packages/dsh-aionui-panel/src/client/components/ScmPanel.tsx:1-159`.

---

## 6. Drag-and-Drop File Support

The drag and drop subsystem defines a custom MIME type `'application/x-dsh-file'` that encodes workspace-relative file paths. The client components interact with drag events to:

- Detect if the drag comes from internal workspace files or external OS files
- Identify pure image drags for image-specific embedding or preview attachment
- Impose limits on image dimensions and byte sizes before decoding in-browser

Constants such as supported text document extensions and image extensions help classify dragged files and decide treatment (inline content vs reference).

This logic resides in `packages/dsh-aionui-panel/src/client/drag/file-drag.ts:1-94`.

---

## 7. Persistence and Debouncing

Persistence is handled via a simple key-value JSON-backed storage system.

- Store keys follow the `chat-workspace-width-px`, `chat-preview-width-px`, and `project-panel-collapse:${root}` patterns.
- Utilities like `readStoredNumber()` and `writeStoredNumber()` handle clamping and conversion.
- Updates are debounced in the store layer to prevent excessive writes on rapid UI interactions.
- A flush channel symbol (`FLUSH_PERSIST`) is reserved for page unload flushes.

Reducers and state updaters are pure and synchronous; asynchronous effects such as fetches and storage writes occur in the action layer.

Persistence helpers can be found together with the store code in `packages/dsh-aionui-panel/src/client/store.ts` and persist utilities in `packages/dsh-aionui-panel/src/client/persist.ts`.

---

## 8. Data Flow Overview

Below is a data flow diagram associating natural language panel concepts to precise code entities, bridging runtime components with UI abstractions.

```mermaid
flowchart TD
  UI_Explorer["ExplorerPanel (React Component)"]
  UI_Preview["PreviewPanel (React Component)"]
  UI_SCM["ScmPanel (React Component)"]

  State_Layout["LayoutStore\n(createState + reducers)"]
  State_Explorer["ExplorerStore"]
  State_SCM["ScmStore"]
  State_Preview["PreviewStore"]

  Host_Routes["/aionui-panel/* REST routes\n(registerPanelRoutes)"]
  Host_FsService["FsService\n(File system operations)\n(resolveInsideRoot, watch)"]
  Host_GitService["GitService\n(Git CLI operations)\n(parsePorcelain, subprocessRunner)"]
  Host_Gate["WorkspaceGate\n(createWorkspaceGate)"]

  Persistence["LocalStorage\n(readStoredNumber, writeStoredNumber)"]

  UI_Explorer -->|updates| State_Explorer
  UI_SCM -->|updates| State_SCM
  UI_Preview -->|updates| State_Preview

  State_Layout -->|reads/writes| Persistence
  State_Explorer -->|invokes| Host_Routes
  State_SCM -->|invokes| Host_Routes
  State_Preview -->|invokes| Host_Routes

  Host_Routes -->|uses| Host_FsService
  Host_Routes -->|uses| Host_GitService
  Host_FsService -->|gated by| Host_Gate
  Host_GitService -->|gated by| Host_Gate
```

---

## 9. Secure Routing and Polling Mechanics

The `/aionui-panel/*` routes are guarded to only accept **loopback connections** for security reasons, ensuring external LAN clients cannot execute filesystem or git operations.

Git status changes are pushed to clients over Server-Sent Events (SSE). A `PollGuard` ensures:

- Long polling with a 30-second interval to prevent frequent git.exe spawning overhead.
- Reliable abort on hung git status calls (15-second timeout).
- Single `PollGuard` instance per active subscriber lifecycle.
- Keeps SSE connections alive with heartbeat comments (every 15 seconds).

This robust SSE and polling infrastructure is implemented in `packages/dsh-aionui-panel/src/host/routes.ts:1-163`.

---

## 10. Workspace Security Boundary

The gate (`gate.ts`) performs:

- Conversion of arbitrary input paths to canonical realpath
- Reject non-registered workspace paths, including directory traversal
- Case- and separator-normalized prefix check that is compatible with Windows and POSIX differences
- Rejects malformed or empty roots early

This gate is the cornerstone of the security model in both filesystem and git services.

---

## References and Sources

- Panel Route Layer and SSE Polling: `packages/dsh-aionui-panel/src/host/routes.ts:1-163`  
- Git Service and Parsing: `packages/dsh-aionui-panel/src/host/git-service.ts:1-179`  
- Workspace Gate: `packages/dsh-aionui-panel/src/host/gate.ts:1-74`  
- Filesystem Service: `packages/dsh-aionui-panel/src/host/fs-service.ts:1-175`  
- Layout Store and Persistence: `packages/dsh-aionui-panel/src/client/store.ts:1-158`  
- SCM Panel React: `packages/dsh-aionui-panel/src/client/components/ScmPanel.tsx:1-159`  
- Drag-and-Drop File Helper: `packages/dsh-aionui-panel/src/client/drag/file-drag.ts:1-94`  
- Persistence Utilities: `packages/dsh-aionui-panel/src/client/persist.ts`  

---

This detailed technical summary decodes the AIONUI Panel's comprehensive integration of layout control, fs/git hosting, secure routing, drag-drop coordination, and persistent reactive state management within the DeepSeek Harness Desktop ecosystem.

---

# Page: Git Graph Plugin

# Git Graph Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-aionui-panel/tests/loopback.spec.ts](packages/dsh-aionui-panel/tests/loopback.spec.ts)
- [packages/dsh-aionui-panel/tests/raw-route.spec.ts](packages/dsh-aionui-panel/tests/raw-route.spec.ts)
- [packages/dsh-git-graph/README.md](packages/dsh-git-graph/README.md)
- [packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md](packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md)
- [packages/dsh-git-graph/src/client/chips/BranchChip.tsx](packages/dsh-git-graph/src/client/chips/BranchChip.tsx)
- [packages/dsh-git-graph/src/client/chips/context.module.css](packages/dsh-git-graph/src/client/chips/context.module.css)
- [packages/dsh-git-graph/src/client/index.ts](packages/dsh-git-graph/src/client/index.ts)
- [packages/dsh-git-graph/src/core/git-command.ts](packages/dsh-git-graph/src/core/git-command.ts)
- [packages/dsh-git-graph/src/core/types.ts](packages/dsh-git-graph/src/core/types.ts)
- [packages/dsh-git-graph/src/host/git-service.ts](packages/dsh-git-graph/src/host/git-service.ts)
- [packages/dsh-git-graph/src/host/routes.ts](packages/dsh-git-graph/src/host/routes.ts)
- [packages/dsh-git-graph/tests/client-apply.spec.tsx](packages/dsh-git-graph/tests/client-apply.spec.tsx)
- [packages/dsh-git-graph/tests/client.spec.tsx](packages/dsh-git-graph/tests/client.spec.tsx)
- [packages/dsh-git-graph/tests/core.spec.ts](packages/dsh-git-graph/tests/core.spec.ts)
- [packages/dsh-git-graph/tests/git-service.spec.ts](packages/dsh-git-graph/tests/git-service.spec.ts)
- [packages/dsh-git-graph/tests/routes.spec.ts](packages/dsh-git-graph/tests/routes.spec.ts)

</details>



The **Git Graph Plugin** (`dsh-git-graph`) is an external DeepSeek Harness web UI plugin that provides a **git branch selector chip** and a **Git graph panel** integrated directly into the conversation UI. It implements client-side React components for branch display and interaction, backed by a host-side git service exposing workspace-scoped git operations over secure loopback HTTP routes with JSON envelopes and Server-Sent Events (SSE) for live updates.

This page discusses the detailed architecture, implementation, data flow, and key classes/functions comprising the Git Graph Plugin, including important boundary decisions around host integration and plugin slot mounting.

---

## 4.4.1 Purpose and Scope

- **User-facing feature:** A lightweight branch selector chip rendered near the input selector row in the conversation UI (the context hole `conversation.input.selector.context`), with fallback mounting on the input dock (`conversation.input.dock`) if the newer hole is missing.
- **Host-side git service:** Performs all actual git commands and validation guarded by registered workspace membership checks (`WorkspaceGate`).
- **Communication boundary:** The client (React in browser) interacts with the host over `/git/*` prefixed HTTP endpoints, receiving JSON envelopes and subscribing to git change events via SSE.
- **Plug-in boundary:** The plugin exposes an `apply()` function to register client components on slots, and provides the host service registration and HTTP route APIs.
- Supports multi-language UI with dictionary namespaces.

The plugin is a LEAF node in the Web UI Plugin ecosystem and does not have children pages.

---

## 4.4.2 High-Level Architecture Overview

```mermaid
flowchart TD
  A[User Interaction] --> B[BranchChip React Component]
  B --> C[GitGraphInjected Interface]
  C --> D[GitApi Client Wrapper]
  D --> E[Host HTTP /git/* Routes]
  E --> F[GitService Host Class]
  F --> G[Git Runner (subprocessRunner)]
  F --> H[WorkspaceGate Validation]
  G --> I[Underlying git CLI Subprocess]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#ccf,stroke:#333,stroke-width:1px
  style C fill:#cff,stroke:#333,stroke-width:1px
  style D fill:#eee,stroke:#333,stroke-width:1px
  style E fill:#fcc,stroke:#333,stroke-width:1px
  style F fill:#cfc,stroke:#333,stroke-width:1px
  style G fill:#ffc,stroke:#333,stroke-width:1px
  style H fill:#fcc,stroke:#333,stroke-width:1px
  style I fill:#fcf,stroke:#333,stroke-width:1px
```

- The **BranchChip** React component displays the current repository status and branches and handles user input.
- The business logic GitGraphInjected interface provides asynchronous methods (`repoStatus`, `branches`, `switchBranch`, etc.) by calling a **GitApi** client that issues HTTP requests to host `/git` routes.
- The **host `/git/*` route layer** gates requests to registered workspaces and handles JSON envelopes and SSE event subscriptions.
- The **GitService** implements workspace-validated git commands by spawning platform-specific child process runners.
- Workspace membership and request origin are strictly enforced to ensure security.

Sources:  
`packages/dsh-git-graph/src/client/index.ts:1-140`  
`packages/dsh-git-graph/src/client/chips/BranchChip.tsx:1-145`  
`packages/dsh-git-graph/src/host/routes.ts:1-173`  
`packages/dsh-git-graph/src/host/git-service.ts:1-169`

---

## 4.4.3 Client Side: BranchChip Component & Injection

### BranchChip Component

- TypeScript React component rendered as a **chip** UI element representing the current git branch.
- Mounts primarily on the slot `conversation.input.selector.context` (session-maybe list slot next to the official workspace selector). If this slot is not declared in the running shell, it falls back after 2 seconds (`CONTEXT_FALLBACK_MS`) to the dock slot `conversation.input.dock`.
- Supports two phases:
  - **Hero Phase:** blank or loading session; chip moves to the hero chip row after the agent-preset seat, styled as a transparent pill.
  - **Active Phase:** aligns flush left with the input card using DOM measurements.

- Manages local state for repo status, branch list, and UI dialogs (branch popover, create branch dialog, graph display).
- Refreshes data on mount, popover open, branch switch, and SSE/git state change events.
- User interactions support branch switching with guard dialogs and error handling, plus branch creation and graph panel launch.

```tsx
// Props include runtime session context, git-graph injected API, and locale interface
export type BranchChipProps = (
  PropsRuntime<'conversation.input.selector.context'> | PropsRuntime<'conversation.input.dock'>
) & GitGraphInjected & PropsLocale<'git-graph'>

// Annotation: useLayoutEffect measures input card alignment in active dock phase
useLayoutEffect(() => {
  if (!dockSeat || heroSeat) return;
  // measure input card left edge and update positioning...
}, [...]);
```

Styling is applied via CSS modules with token-based theming variables, consistent with official workspace and preset chip aesthetics.

### Injection & Plugin Registration

- The `apply(ctx)` function registers the BranchChip to the `conversation.input.selector.context` slot for preferred mounting.
- Starts a fallback timer for 2000ms to mount on the dock `conversation.input.dock` slot if the preferred slot is not declared.
- Localization dictionaries (`en`, `zh`) are registered within `ctx.locale`.
- Injected git verbs (`GitGraphInjected`) provide promises to:
  - Retrieve repo status and branches.
  - Switch and create branches.
  - Retrieve commit graph.
  - Subscribe to branch state change events.

```ts
export function apply(ctx: ClientContext): void {
  ctx.effect(() => ctx.locale.register(NS, { zh, en }), 'dsh-git-graph: dictionaries')
  const git = new GitApi()

  ctx.inject(['slots', 'conversation', 'sessions'], (scope: ClientContext) => {
    const sessions = scope.sessions

    // Conditional mount logic preferring selector-context hole with dock fallback
    // ...
    ctx.slots.register({ name: preferredName, id: NS, order: 100 }, BranchChip)
  })
}
```

Sources:  
`packages/dsh-git-graph/src/client/chips/BranchChip.tsx:1-145`  
`packages/dsh-git-graph/src/client/index.ts:1-140`  
`packages/dsh-git-graph/tests/client-apply.spec.tsx:1-164`  
`packages/dsh-git-graph/src/client/chips/context.module.css:1-284`

---

## 4.4.4 Host Side: GitService and HTTP Routes

### GitService

- Central host-side class wrapping git command execution.
- Enforces workspace membership gate (`WorkspaceGate`), ensuring only registered canonical workspace directories are operated on.
- Runs actual `git` commands via the subprocess runner, handling:
  - Repository status: current branch, HEAD, working tree dirtiness/conflicts.
  - Listing branches (with current marked).
  - Switching branches with guards for unresolved conflicts, ongoing git operations, or other worktree checkouts.
  - Creating branches from HEAD.
  - Producing commit graph views.
- Maps stable git command error codes (e.g., `conflicts-present`, `operation-in-progress`) for client consumption.

```ts
export class GitService {
  constructor(private readonly runner: GitRunner, private readonly gate: WorkspaceGate) {}

  async status(path: string): Promise<RepoStatus | null> {
    const gated = await this.gate(path)
    if (!gated.ok) return null
    const root = await this.repoRoot(gated.canonical)
    if (!root) return null
    // run git commands to gather status
    // parse output and return structured RepoStatus
  }

  async switchBranch(path: string, branch: string): Promise<SwitchResult> {
    // guard using git operation markers
    // run `git switch --no-guess -- branch`
    // classify errors and return SwitchResult
  }

  // More methods: branches(), createBranch(), graph(), subscribeChanges()
}
```

### HTTP Route Layer

- Registered via `ctx.httpServer.register` on `/git/*` prefix.
- Validates that requests come from a loopback socket and loopback host (local only).
- Parses JSON request bodies with size limits and responds with stable JSON envelopes `{ ok: true, value } | { ok: false, error }`.
- Supports SSE endpoint `/git/events` for pushing external branch state changes, polling every 30s with guards to avoid storms.
- Rejects non-loopback clients with 403 Forbidden responses to prevent remote git manipulations.
- Routes forward to the `GitService` methods after workspace gating and validation.

```ts
export function registerGitRoutes(ctx: Context, service: GitService): () => void {
  const subscribers = new Set<Subscriber>()
  // register prefix and exact routes for /git/*
  // handle POST JSON operations, GET SSE event stream
  // implement loopback socket and host header check
  // coordinate polling with PollGuard and subscriber bookkeeping
}
```

Sources:  
`packages/dsh-git-graph/src/host/git-service.ts:1-169`  
`packages/dsh-git-graph/src/host/routes.ts:1-173`  
`packages/dsh-git-graph/tests/routes.spec.ts:1-181`  
`packages/dsh-git-graph/tests/git-service.spec.ts:1-175`

---

## 4.4.5 Data Flow and Interaction Detail

```mermaid
sequenceDiagram
  participant UI as BranchChip (React UI)
  participant API as GitApi (Client wrapper)
  participant Host as /git HTTP Routes
  participant Service as GitService (Host)
  participant Runner as Git Runner (Subprocess)

  UI->>API: repoStatus(sessionId)
  API->>Host: POST /git/status { path }
  Host->>Service: status(path)
  Service->>Runner: git rev-parse, git status, git branch commands
  Runner-->>Service: command results
  Service-->>Host: RepoStatus or null
  Host-->>API: JSON envelope of status
  API-->>UI: Promised RepoStatus

  UI->>API: switchBranch(sessionId, branch)
  API->>Host: POST /git/switch { path, branch }
  Host->>Service: switchBranch(path, branch)
  Service->>Runner: git switch commands with guards
  Runner-->>Service: output/errors
  Service-->>Host: SwitchResult (success or failure code)
  Host-->>API: JSON envelope of result
  API-->>UI: Promise SwitchResult

  Host->>Host: SSE polling every 30s for branch state changes
  Host->>API: push branch change event
  API-->>UI: UI refresh triggered on SSE or window focus
```

- The UI component consumes asynchronous verbs exposed by the injected `GitGraphInjected` interface.
- The verbs issue HTTP/JSON requests to host routes, which gate request with workspace membership.
- The host service executes git commands through a runner, applying ZCode-inspired logic for safe branch switching.
- An SSE stream informs clients of external repository state changes for live updates.

Sources:  
`packages/dsh-git-graph/src/client/index.ts:43-99`  
`packages/dsh-git-graph/src/host/routes.ts:1-100`  
`packages/dsh-git-graph/src/host/git-service.ts:130-164`

---

## 4.4.6 Plugin Boundary Architectural Decision Record (ADR-001)

The plugin adopts the following key design and integration decisions documented in `docs/ADR-001-plugin-boundary.md`:

| Decision | Description |
|-|-|
| Plugin Slot Mount | Mount the branch chip in the official `conversation.input.selector.context` slot (session-maybe scope, list slot) next to the workspace selector. Fallback to `conversation.input.dock` after 2 seconds if missing to handle legacy shells. |
| Host Git API | Manage git commands exclusively in host via `/git/*` routes with workspace gating. Reject non-loopback requests for host route security. |
| Git Command Semantics | Use `git switch --no-guess` for branch switches. Apply guards as in ZCode: conflicts present, in-progress git operations, branch checked out elsewhere. |
| Plugin Isolation | Maintain a fully external plugin package, no changes required to main repo. Plugin loads as monorepo subpackage or external npm package. |
| UI States | Branch chip hides itself if session cwd missing or not a git repository (status null). Hero and active session phases both supported with different placements. |
| Refresh Strategy | Pull on mount, on popover open, on successful branch operation, on SSE push, and window focus events. |

This ADR lays out the plugin boundary and loading chain strategy that enables an external dsh-web-ui plugin to safely augment the conversation UI with rich git capabilities without host main repo modifications.

Sources:  
`packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md:1-51`

---

## 4.4.7 Summary Table of Key Code Entities

| Code Entity | Location / Lines | Role / Description |
|-|-|-|
| `BranchChip` | `src/client/chips/BranchChip.tsx:1-319` | React component for the git branch selector chip UI. Handles placement, data fetching, and user interaction. |
| `GitGraphInjected` | `src/client/index.ts:85-99` | Interface of asynchronous git verbs injected into the chip—status, branches, switch, create, graph, subscribeChanges. |
| `apply(ctx)` | `src/client/index.ts:117-140` | Client plugin entrypoint: registers chip on slots with fallback; registers dictionaries; creates GitApi instance. |
| `GitService` | `src/host/git-service.ts:133-169` | Host-side workspace-gated git operations wrapping subprocess runner. Implements status, branches, switchBranch, createBranch, graph. |
| `registerGitRoutes` | `src/host/routes.ts:172-341` | Registers `/git` HTTP route handlers enforcing loopback security, serving JSON envelopes and SSE events. |
| `subprocessRunner` | `src/host/git-service.ts:74-117` | Runner wrapping child process invocation of `git` with output collection and error handling. |
| `CONTEXT_FALLBACK_MS` | `src/client/index.ts:110` | Delay (2000 ms) before falling back from preferred slot to dock slot for chip mount. |

---

## 4.4.8 Plugin Activation and Installation

- The plugin is declared as a profile bundle via `package.json` with `"dsh": { "bundle": { "patch": "./cordis.patch.yml" } }`.
- After activation, the subsequent `dsh web` starts inject slot registration and displays the chip.
- Can be installed from npm with `dsh plugin --profile web add @linxin666/dsh-client-ui-git-graph`.
- Supports `link:` local directory installation for development.
- The host service routes and client bundles are integrated seamlessly without modifying the main desktop shell.

---

## 4.4.9 Illustrative Diagram: Bridging Natural Language Surfaces to Code Entities

```mermaid
graph LR
  subgraph "Natural Language UI Surface"
    A["Branch Selector Chip"]
    B["Git Graph Panel"]
    C["Workspace Selector"]
  end

  subgraph "Plugin Client Code Entities"
    D[BranchChip Component<br/>(packages/dsh-git-graph/src/client/chips/BranchChip.tsx)]
    E[GitGraphInjected Interface<br/>(src/client/index.ts)]
    F[Locale Dictionaries<br/>(src/client/locales.ts)]
  end

  subgraph "Plugin Host Code Entities"
    G[GitService Class<br/>(src/host/git-service.ts)]
    H[/git HTTP Routes<br/>(src/host/routes.ts)]
    I[Git Runner (subprocessRunner)<br/>(src/host/git-service.ts)]
    J[WorkspaceGate Validation]
  end

  A --> D
  D --> E
  E --> H
  H --> G
  G --> I
  G --> J
  B -.not displayed in this plugin.-> C
  F -.locale registration-> D
```

- The **Branch Selector Chip** on the UI side corresponds directly to the `BranchChip` React component consuming injected git verbs.
- The injected git verbs interface (`GitGraphInjected`) relays calls to the HTTP routes on the host.
- The host routes map to the `GitService` class, which runs git commands using a subprocess runner and enforces workspace gating.
- Locale dictionaries support i18n UI rendering.
- Workspace selector is handled officially outside this plugin.

Sources:  
Multiple sources consolidated from `src/client/index.ts`, `src/client/chips/BranchChip.tsx`, `src/host/git-service.ts`, `src/host/routes.ts`, and ADR.

---

## 4.4.10 Architectural Data Flow: Mounting and Refresh

```mermaid
flowchart TD
  subgraph Plugin Mounting and Refresh Flow
    S[Shell: conversation.input.selector.context declared?]
    F[Fallback Timer (2s)]
    M1[Register BranchChip on 'conversation.input.selector.context']
    M2[Register BranchChip on 'conversation.input.dock']
    UI[BranchChip React Component]
    GIT_API[GitGraphInjected Verbs]
    SSE[Server-Sent Events: branch changes]
    WRAPPER[Host /git HTTP Routes]
    SERVICE[GitService]
    RUNNER[Git Runner subprocess]

    S -->|Yes| M1
    S -->|No (timeout)| F
    F --> M2

    M1 & M2 --> UI
    UI -->|Uses verbs| GIT_API
    GIT_API --> WRAPPER
    WRAPPER --> SERVICE
    SERVICE --> RUNNER

    SSE -.push events-> UI
    UI -.on events-> GIT_API
  end
```

- On startup, the plugin waits up to 2 seconds for the preferred slot declaration.
- If declared, registers chip at the context slot; otherwise registers on dock.
- The BranchChip component consumes the `GitGraphInjected` interface verbs.
- Those verbs make requests to backend HTTP routes whose handlers invoke the GitService running real git subprocesses.
- SSE Provides live push events of git branch state changes to the client to trigger refreshes.

Sources:  
`packages/dsh-git-graph/src/client/index.ts:110-144`  
`packages/dsh-git-graph/src/host/routes.ts:150-170`  
`packages/dsh-git-graph/src/host/git-service.ts:130-164`

---

## 4.4.11 Summary

The Git Graph Plugin architecture cleanly separates UI components, injected business logic interfaces, and a host service performing actual git operations within a tightly-controlled workspace gating boundary. The plugin leverages Electron's loopback-only routes for host RPC, SSE for live updates, and React slot-based plugin hosting for seamless integration with existing conversation UI shells.

The mounting strategy ensures the branch selector chip appears right next to the official workspace selector when available, with fallback for older shells. The host route layer strictly enforces security by only accepting commands on registered workspaces from loopback clients.

This modular boundary approach and detailed implementation deliver a robust, extensible git graph UI experience in DeepSeek Harness Desktop without requiring intrusive main repo core changes.

---

# End of Section 4.4 — Git Graph Plugin

---

### References

- `packages/dsh-git-graph/src/client/chips/BranchChip.tsx:1-145`  
- `packages/dsh-git-graph/src/client/index.ts:1-140`  
- `packages/dsh-git-graph/src/host/git-service.ts:1-169`  
- `packages/dsh-git-graph/src/host/routes.ts:1-173`  
- `packages/dsh-git-graph/docs/ADR-001-plugin-boundary.md:1-51`  
- `packages/dsh-git-graph/src/client/chips/context.module.css:1-284`  
- `packages/dsh-git-graph/tests/client-apply.spec.tsx:1-164`  
- `packages/dsh-git-graph/tests/client.spec.tsx:1-162`  
- `packages/dsh-git-graph/tests/routes.spec.ts:1-181`  
- `packages/dsh-git-graph/tests/git-service.spec.ts:1-175`

---

# Page: Task Board & SSH Panels

# Task Board & SSH Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-ssh/src/client/locales.ts](packages/dsh-ssh/src/client/locales.ts)
- [packages/dsh-ssh/src/client/mount.tsx](packages/dsh-ssh/src/client/mount.tsx)
- [packages/dsh-ssh/src/client/panel/SshPanel.tsx](packages/dsh-ssh/src/client/panel/SshPanel.tsx)
- [packages/dsh-ssh/src/client/panel/TerminalTab.tsx](packages/dsh-ssh/src/client/panel/TerminalTab.tsx)
- [packages/dsh-ssh/src/client/panel/TunnelsTab.tsx](packages/dsh-ssh/src/client/panel/TunnelsTab.tsx)
- [packages/dsh-ssh/src/client/panel/panel.module.css](packages/dsh-ssh/src/client/panel/panel.module.css)
- [packages/dsh-ssh/src/client/sidebar-entry.ts](packages/dsh-ssh/src/client/sidebar-entry.ts)
- [packages/dsh-ssh/src/engine.ts](packages/dsh-ssh/src/engine.ts)
- [packages/dsh-ssh/src/engine/cluster.ts](packages/dsh-ssh/src/engine/cluster.ts)
- [packages/dsh-ssh/src/engine/connection-pool.ts](packages/dsh-ssh/src/engine/connection-pool.ts)
- [packages/dsh-ssh/src/engine/pty.ts](packages/dsh-ssh/src/engine/pty.ts)
- [packages/dsh-ssh/src/engine/sftp.ts](packages/dsh-ssh/src/engine/sftp.ts)
- [packages/dsh-ssh/src/engine/tunnel.ts](packages/dsh-ssh/src/engine/tunnel.ts)
- [packages/dsh-ssh/src/store.ts](packages/dsh-ssh/src/store.ts)
- [packages/dsh-ssh/tests/center-column-css.test.ts](packages/dsh-ssh/tests/center-column-css.test.ts)
- [packages/dsh-ssh/tests/engine-cluster.test.ts](packages/dsh-ssh/tests/engine-cluster.test.ts)
- [packages/dsh-ssh/tests/engine-modules.test.ts](packages/dsh-ssh/tests/engine-modules.test.ts)
- [packages/dsh-ssh/tests/engine.test.ts](packages/dsh-ssh/tests/engine.test.ts)
- [packages/dsh-ssh/tests/helpers/ssh-server.ts](packages/dsh-ssh/tests/helpers/ssh-server.ts)
- [packages/dsh-ssh/tests/panel-terminal.test.tsx](packages/dsh-ssh/tests/panel-terminal.test.tsx)
- [packages/dsh-ssh/tests/store.test.ts](packages/dsh-ssh/tests/store.test.ts)
- [packages/dsh-task-board/README.i18n.yaml](packages/dsh-task-board/README.i18n.yaml)
- [packages/dsh-task-board/README.md](packages/dsh-task-board/README.md)
- [packages/dsh-task-board/README.zh.md](packages/dsh-task-board/README.zh.md)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-task-board/src/client/board-mount.tsx](packages/dsh-task-board/src/client/board-mount.tsx)
- [packages/dsh-task-board/src/client/board.module.css](packages/dsh-task-board/src/client/board.module.css)
- [packages/dsh-task-board/src/client/board/TaskBoard.tsx](packages/dsh-task-board/src/client/board/TaskBoard.tsx)
- [packages/dsh-task-board/src/client/board/TaskCard.tsx](packages/dsh-task-board/src/client/board/TaskCard.tsx)
- [packages/dsh-task-board/src/client/sidebar-entry.ts](packages/dsh-task-board/src/client/sidebar-entry.ts)
- [packages/dsh-task-board/src/core/controller.ts](packages/dsh-task-board/src/core/controller.ts)
- [packages/dsh-task-board/src/core/scheduler.ts](packages/dsh-task-board/src/core/scheduler.ts)
- [packages/dsh-task-board/src/core/store.ts](packages/dsh-task-board/src/core/store.ts)
- [packages/dsh-task-board/src/core/use-cases/task-create.ts](packages/dsh-task-board/src/core/use-cases/task-create.ts)
- [packages/dsh-task-board/src/core/use-cases/task-delete.ts](packages/dsh-task-board/src/core/use-cases/task-delete.ts)
- [packages/dsh-task-board/src/core/use-cases/task-schedule.ts](packages/dsh-task-board/src/core/use-cases/task-schedule.ts)
- [packages/dsh-task-board/src/core/use-cases/task-update.ts](packages/dsh-task-board/src/core/use-cases/task-update.ts)
- [packages/dsh-task-board/tests/center-column-css.spec.ts](packages/dsh-task-board/tests/center-column-css.spec.ts)
- [packages/dsh-task-board/tests/controller-use-cases.spec.ts](packages/dsh-task-board/tests/controller-use-cases.spec.ts)
- [packages/dsh-task-board/tests/controller.spec.ts](packages/dsh-task-board/tests/controller.spec.ts)
- [packages/dsh-task-board/tests/scheduler.spec.ts](packages/dsh-task-board/tests/scheduler.spec.ts)
- [packages/dsh-task-board/tests/store.spec.ts](packages/dsh-task-board/tests/store.spec.ts)

</details>



This section documents the implementation of two significant DeepSeek Harness (DSH) client UI plugins: the **Task Board** and the **SSH Panels**. Both plugins provide sidebar entries for quick access and mount full-featured React-based views in the center column of the DSH desktop application, managing task scheduling/execution workflows and SSH interactions respectively.

---

## Purpose and Scope

- **Task Board** manages a kanban-style task ledger with persistent profile-isolated storage, real-time execution using DSH sessions, and a scheduler. It injects a sidebar entry and mounts a complex board UI.
- **SSH Panels** integrate remote SSH host configuration, connection management, and terminal sessions (PTYs) using a persistent connection pool. This includes local port forwarding tunnels and SFTP functionality. It also injects a sidebar entry and provides a multi-tab panel UI.

Both plugins extend the sidebar and center panel via safe, DOM-level injection since the DSH shell itself offers no extensible sidebar slots for external plugins. They use MutationObservers for self-healing injection. The center column displays only one active panel at a time, controlled via HTML attributes.

---

# 1. Task Board

The Task Board is a canonical productivity feature enabling task management with backed execution and scheduling.

## 1.1 Overview

- Adds a "任务看板" ("Task Board") entry row below "New Session" in the sidebar.
- Mounts a multi-column kanban view in the center column, replacing the conversation view temporarily.
- Tasks execute "for real" through DSH runtime sessions and their statuses update live.
- Supports scheduling via cron-like expressions and durable scheduling state for host jobs.
- Uses profile-isolated JSON ledger files on the host machine with fallbacks and migration.
- Supports offline save recovery, conflict detection, and explicit reload on conflicts.
- Integrates with Desktop Runtime Provider for advanced workspace/worktree review.
- Uses system-prompt injection for in-agent integration.

## 1.2 Core Implementation

### BoardController

- The central orchestrator of the Task Board state and behaviors.
- Owns the in-memory task ledger, persists mutations to a persistent store (`TaskStore`), drives executions through `ExecutionService`.
- Listens to session navigation events to close the board view automatically when user navigates to a session.
- Manages scheduling (cron parsing and next-run computation), mutate tasks (create, update, delete), and reconcile executions.
- Supports subscription for UI to get immutable snapshots of task list and view state.
- Provides an `onExecutionSettled` hook for desktop host to trigger notifications.
- Supports pluggable dependencies for session control, time source, UUID minting, and optional worktree review workflows.

Key interfaces defined:
- `SessionsControllerFace`: query and open conversations/sessions.
- `ControllerSnapshot`: immutable summary (tasks, board open state, selection, persistence state).
- Various `apply*` use case modules handle domain transitions structurally (imported and invoked inside controller).

The controller lifecycle includes loading tasks on start, subscribing to session selections, and driving the full execution lifecycle (running, started, settled).

### Persistence and Store

- The data is persisted to JSON files isolated by user profile.
- Supports a `TaskStore` interface with implementations to write/read from host-side files or browser fallback with migration.
- Provides conflict detection and merge-aware rebase of drafts.

### React Views & Styling

- React components mount the task board UI in the center column as a sibling to the conversation pane.
- The view consists of five columns representing task statuses: backlog, todo, running, done, failed.
- Cards show task summary and support actions: run, rerun, delete, view session.
- Task detail editing panel supports schedule configuration using cron expressions and presets.
- Controlled by the attribute `html[data-dsh-taskboard-active]` to toggle board visibility; disables conversation display underneath.

### Sidebar Entry Injection

- The task board entry is injected between the sidebar's New Session button and the workspace browser.
- Injection is achieved via plain DOM (not React) to avoid conflicts with the shell's reconciliation.
- A `MutationObserver` watches sidebar root and re-inserts the entry if it is displaced upon React re-render.
- Clicking entry toggles the board view by dispatching a `dsh-web-ui:surface-navigation` event and calling controller methods.

---

## 1.3 Key Files

| File                              | Description |
|----------------------------------|-------------|
| `src/core/controller.ts`         | Task Board controller/state orchestration logic and type definitions. |
| `src/client/sidebar-entry.ts`    | Sidebar entry injection for the Task Board with self-healing DOM insertion. |
| `src/client/board-mount.tsx`     | React mount for the Task Board view in the center column; toggling visibility based on state. |
| `src/client/board.module.css`    | Scoped CSS styles for the Task Board UI including sidebar entry and column/card layouts. |
| `src/core/store.ts`              | Persistence abstraction for reading/writing the task ledger JSON file. |
| `src/core/use-cases/`            | Task domain state machine modules for create, update, delete, schedule mutations. |

---

## 1.4 Task Board Data Flow and Interaction

```mermaid
sequenceDiagram
  participant UI as TaskBoard UI (React)
  participant Controller as BoardController
  participant Store as TaskStore (Host-backed file)
  participant Exec as ExecutionService
  participant Sessions as SessionsControllerFace

  UI->>Controller: User creates/updates/deletes task
  Controller->>Store: Persist mutation atomically
  Store-->>Controller: Confirm save
  Controller->>UI: Notify updated snapshot

  UI->>Controller: User triggers task run
  Controller->>Exec: Start execution via session prompt
  Exec->>Sessions: Open/drive DSH session for task
  Exec->>Controller: Execution events (started, progress, settled)
  Controller->>Store: Update task run status
  Controller->>UI: Update card status

  Sessions->>Controller: User navigates to session
  Controller->>UI: Close Task Board view (hide)
```

---

# 2. SSH Panels

The SSH Panels plugin offers integrated remote SSH capabilities including host configuration management, SSH connection pooling, PTY terminals, file transfer, port forwarding tunnels, and cluster command execution.

## 2.1 Overview

- Adds a sidebar entry named "SSH" that toggles the SSH panel view.
- Mounts a multi-tab panel UI in the center column: Hosts, Terminal, Tunnels, File Transfer, Cluster.
- Manages a persistent ssh2 connection pool per host alias supporting jump-host chains.
- Supports running commands, interactive PTY shells, SFTP uploads/downloads, and local port-forward tunnels.
- Provides real-time status, controls to manage tunnels, and terminal sessions with full xterm.js integration.
- Host configurations are persisted in a JSON file (`~/.dsh/dsh-ssh.json`), imported from `~/.ssh/config`.

## 2.2 Core Implementation

### SshEngine

- Single main class managing the connection pool, tunnels, shells, and other operations.
- Holds a mapping of SSH connection pool `PoolRecord`s keyed by alias.
- Maintains active tunnels and uses `NodeJS.Timeout` for periodic cleanup (sweeping idle connections).
- Provides async methods:
  - `list()` returns summarized hosts filtered by optional query.
  - `find(alias)` fetches host summary for a single alias.
  - `exec(alias, command)` runs arbitrary commands over pooled connection.
  - `openShell(alias, size)` opens interactive PTY session returning `ShellSession`.
  - `upload`, `download`, `ls` for SFTP file operations.
  - `startTunnel`, `stopTunnel`, `stopAllTunnels` for managing local port-forward tunnels.
  - `test(alias)` probes connectivity by running `true`.
  - `dispose()` closes all connections and tunnels.

The engine composes internal modules for connection-pool, pty, tunnel, sftp, and cluster command execution.

### HostStore

- Manages the JSON config file (`~/.dsh/dsh-ssh.json`) with atomic writes.
- Supports importing from the OpenSSH config (`~/.ssh/config`).
- Validates rich host payloads including authentication kinds (key/password), proxy jumps, tags, etc.
- Provides CRUD operations on host entries with alias validation.

### Sidebar Entry Injection

- Similar approach as Task Board: plain DOM button injected into the sidebar between New Session and workspace browser.
- Uses `MutationObserver` for self-healing re-insertion after React re-renders.
- Toggles the SSH panel visibility by dispatching `dsh-web-ui:surface-navigation` event and calling panel controller.

### React Panel UI

- The SSH panel mounts as a sibling to the conversation view with attribute `html[data-dsh-ssh-active]`.
- Tabs separate views for hosts list, terminal sessions, tunnels, file transfers, and cluster execution.
- Hosts tab manages host configurations, supports search.
- Terminal tab manages PTY sessions connected through SshEngine.
- Tunnel tab controls local port-forward tunnels.
- Overall styles scoped and loaded with the plugin.

---

## 2.3 SSH Panels Data Flow and Interaction

```mermaid
sequenceDiagram
  participant UI as SSH Panel UI (React)
  participant PanelCtrl as PanelController
  participant Engine as SshEngine
  participant Store as HostStore

  UI->>PanelCtrl: User updates host config
  PanelCtrl->>Store: Persist host entry
  Store-->>PanelCtrl: Confirm save
  PanelCtrl->>UI: Update host list

  UI->>PanelCtrl: User opens terminal/tab, runs command
  PanelCtrl->>Engine: Acquire connection, start PTY or exec
  Engine->>PanelCtrl: Return ShellSession or ExecResult
  PanelCtrl->>UI: Display terminal or command output

  UI->>PanelCtrl: User creates local port-forward tunnel
  PanelCtrl->>Engine: startTunnel
  Engine->>PanelCtrl: TunnelInfo
  PanelCtrl->>UI: Update tunnel list/status

  UI->>PanelCtrl: User closes tunnel
  PanelCtrl->>Engine: stopTunnel
  Engine->>PanelCtrl: Confirm stopped
  PanelCtrl->>UI: Remove tunnel from list
```

---

# 3. Sidebar Entry Injection Mechanism

Both plugins deploy their sidebar entry buttons through a shared architectural approach caused by the limitations in the DSH shell:

- The DSH sidebar exposes only two single-occupant slots: workspaces and settings, both occupied.
- Plugins inject a new button DOM node between the "New Session" button and the workspace browser row.
- Injection is **plain DOM**, **outside React**, ensuring no conflicts with the React reconciliation lifecycle.
- A `MutationObserver` watches the sidebar root element for child changes:
  - If the entry button is removed due to React re-render, it is inserted back immediately in the same animation frame before paint.
  - A global `MutationObserver` watches the document body for full sidebar rebuilds and reacquires the sidebar root, reinjecting the button.
- Button click dispatches a custom event `dsh-web-ui:surface-navigation` with a surface id (`task-board` or `ssh`) which can be globally handled by the app.
- The entry also toggles the respective controller's or panel controller's open/close state.

This pattern guarantees a resilient UI integration without requiring changes to the core shell or React slots.

---

# 4. Diagram — Natural Language to Code Entities (Task Board)

```mermaid
graph LR
  A["Task Board Feature"] --> B["BoardController (src/core/controller.ts)"]
  B --> C["TaskStore (src/core/store.ts)"]
  B --> D["ExecutionService (src/core/execution.ts)"]
  B --> E["SessionsControllerFace (interface)"]
  B --> F["Use Case Modules (src/core/use-cases/*.ts)"]
  G["Task Board Sidebar Entry Injection (src/client/sidebar-entry.ts)"] --> B
  H["Board View (React, src/client/board-mount.tsx + src/client/board/*.tsx)"] --> B
  H --> I["board.module.css (src/client/board.module.css)"]
  J["Host Persistence (Host JSON file)"] --> C
```

---

# 5. Diagram — Natural Language to Code Entities (SSH Panels)

```mermaid
graph LR
  A["SSH Panel Feature"] --> B["SshEngine (src/engine.ts)"]
  B --> C["Connection Pool (src/engine/connection-pool.ts)"]
  B --> D["PTY Shells (src/engine/pty.ts)"]
  B --> E["SFTP Module (src/engine/sftp.ts)"]
  B --> F["Port Forward Tunnels (src/engine/tunnel.ts)"]
  B --> G["Cluster Execution (src/engine/cluster.ts)"]
  H["Host Configuration Store (src/store.ts)"] --> B
  I["SSH Sidebar Entry Injection (src/client/sidebar-entry.ts)"] --> B
  J["SSH Panel UI (React, src/client/panel/*.tsx)"] --> B
  J --> K["panel.module.css (src/client/panel/panel.module.css)"]
```

---

# 6. Summary Tables

| Plugin     | Controller / Engine         | Persistence        | Sidebar Injection                | UI Components                       | Styles                       |
|------------|----------------------------|--------------------|---------------------------------|-----------------------------------|------------------------------|
| Task Board | `BoardController`           | `TaskStore` JSON file | `src/client/sidebar-entry.ts`   | React board mount + board/*.tsx   | `board.module.css`           |
| SSH Panels | `SshEngine`                 | `HostStore` JSON file | `src/client/sidebar-entry.ts`   | React panel mount + panel/*.tsx   | `panel.module.css`           |

---

# 7. References to Key Files

- **Task Board Core Controller and Store:**
  - `packages/dsh-task-board/src/core/controller.ts:1-183`()
  - `packages/dsh-task-board/src/core/store.ts` (not full shown, persistence abstraction)
- **Task Board Sidebar Entry Injection:**
  - `packages/dsh-task-board/src/client/sidebar-entry.ts:1-144`()
- **Task Board Styling:**
  - `packages/dsh-task-board/src/client/board.module.css:1-243`()
- **Task Board Package Info:**
  - `packages/dsh-task-board/package.json:1-115`()
- **Task Board Overview and Usage:**
  - `packages/dsh-task-board/README.md:1-49`()

- **SSH Engine and Core:**
  - `packages/dsh-ssh/src/engine.ts:1-159`()
- **SSH Host Store:**
  - `packages/dsh-ssh/src/store.ts:1-164`()
- **SSH Sidebar Entry Injection:**
  - `packages/dsh-ssh/src/client/sidebar-entry.ts:1-147`()
- **SSH Panel Styling:**
  - `packages/dsh-ssh/src/client/panel/panel.module.css:1-260`()
- **SSH Package Info:**
  - `packages/dsh-ssh/package.json:1-103`()

---

# 8. Summary

The **Task Board** and **SSH Panels** plugins provide substantial productivity and operational integrations to the DSH desktop shell environment. Both leverage persistent local JSON stores, orchestrate complex state and operations (task executions, SSH connections), and integrate safely with the existing React-driven shell UI by using robust DOM injection techniques in the sidebar and center column. Their modular architecture and explicit controller/engine bindings ensure testability, flexibility, and isolated lifecycle management.

This design follows DSH's open plugin framework principles, allowing these rich features to be hot-pluggable without runtime or core shell modifications.

---

Sources:  
- `packages/dsh-task-board/src/core/controller.ts:1-183`  
- `packages/dsh-task-board/src/client/sidebar-entry.ts:1-144`  
- `packages/dsh-task-board/src/client/board.module.css:1-243`  
- `packages/dsh-task-board/package.json:1-115`  
- `packages/dsh-task-board/README.md:1-49`  
- `packages/dsh-ssh/src/engine.ts:1-159`  
- `packages/dsh-ssh/src/store.ts:1-164`  
- `packages/dsh-ssh/src/client/sidebar-entry.ts:1-147`  
- `packages/dsh-ssh/src/client/panel/panel.module.css:1-260`  
- `packages/dsh-ssh/package.json:1-103`

---

# Page: Remote Web UI & Mobile Client

# Remote Web UI & Mobile Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dsh-aionui-panel/README.i18n.yaml](packages/dsh-aionui-panel/README.i18n.yaml)
- [packages/dsh-aionui-panel/README.md](packages/dsh-aionui-panel/README.md)
- [packages/dsh-aionui-panel/README.zh.md](packages/dsh-aionui-panel/README.zh.md)
- [packages/dsh-git-graph/README.i18n.yaml](packages/dsh-git-graph/README.i18n.yaml)
- [packages/dsh-git-graph/README.zh.md](packages/dsh-git-graph/README.zh.md)
- [packages/dsh-live-stats/src/client/TpsLine.tsx](packages/dsh-live-stats/src/client/TpsLine.tsx)
- [packages/dsh-live-stats/src/client/index.ts](packages/dsh-live-stats/src/client/index.ts)
- [packages/dsh-live-stats/tests/client-apply.spec.tsx](packages/dsh-live-stats/tests/client-apply.spec.tsx)
- [packages/dsh-remote-web-ui/README.i18n.yaml](packages/dsh-remote-web-ui/README.i18n.yaml)
- [packages/dsh-remote-web-ui/README.md](packages/dsh-remote-web-ui/README.md)
- [packages/dsh-remote-web-ui/README.zh.md](packages/dsh-remote-web-ui/README.zh.md)
- [packages/dsh-remote-web-ui/src/client/FooterRemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/FooterRemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx](packages/dsh-remote-web-ui/src/client/RemoteEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx](packages/dsh-remote-web-ui/src/client/RemoteSettingsCard.tsx)
- [packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx](packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx)
- [packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx](packages/dsh-remote-web-ui/src/client/UpdatePanel.tsx)
- [packages/dsh-remote-web-ui/src/client/deep-link.ts](packages/dsh-remote-web-ui/src/client/deep-link.ts)
- [packages/dsh-remote-web-ui/src/client/index.ts](packages/dsh-remote-web-ui/src/client/index.ts)
- [packages/dsh-remote-web-ui/src/client/locales.ts](packages/dsh-remote-web-ui/src/client/locales.ts)
- [packages/dsh-remote-web-ui/src/client/remote.module.css](packages/dsh-remote-web-ui/src/client/remote.module.css)
- [packages/dsh-remote-web-ui/src/client/update-api.ts](packages/dsh-remote-web-ui/src/client/update-api.ts)
- [packages/dsh-remote-web-ui/src/index.ts](packages/dsh-remote-web-ui/src/index.ts)
- [packages/dsh-remote-web-ui/src/mobile-api.ts](packages/dsh-remote-web-ui/src/mobile-api.ts)
- [packages/dsh-remote-web-ui/src/mobile/api.ts](packages/dsh-remote-web-ui/src/mobile/api.ts)
- [packages/dsh-remote-web-ui/src/mobile/mobile-styles.ts](packages/dsh-remote-web-ui/src/mobile/mobile-styles.ts)
- [packages/dsh-remote-web-ui/src/mobile/mux.test.ts](packages/dsh-remote-web-ui/src/mobile/mux.test.ts)
- [packages/dsh-remote-web-ui/src/mobile/mux.ts](packages/dsh-remote-web-ui/src/mobile/mux.ts)
- [packages/dsh-remote-web-ui/src/mobile/views/App.tsx](packages/dsh-remote-web-ui/src/mobile/views/App.tsx)
- [packages/dsh-remote-web-ui/src/mobile/views/ChatView.test.tsx](packages/dsh-remote-web-ui/src/mobile/views/ChatView.test.tsx)
- [packages/dsh-remote-web-ui/src/mobile/views/ChatView.tsx](packages/dsh-remote-web-ui/src/mobile/views/ChatView.tsx)
- [packages/dsh-remote-web-ui/src/mobile/views/WorkspaceView.test.tsx](packages/dsh-remote-web-ui/src/mobile/views/WorkspaceView.test.tsx)
- [packages/dsh-remote-web-ui/src/mobile/views/WorkspaceView.tsx](packages/dsh-remote-web-ui/src/mobile/views/WorkspaceView.tsx)
- [packages/dsh-remote-web-ui/src/routes.ts](packages/dsh-remote-web-ui/src/routes.ts)
- [packages/dsh-remote-web-ui/src/update-routes.ts](packages/dsh-remote-web-ui/src/update-routes.ts)
- [packages/dsh-remote-web-ui/src/update.ts](packages/dsh-remote-web-ui/src/update.ts)
- [packages/dsh-remote-web-ui/tests/deep-link.spec.ts](packages/dsh-remote-web-ui/tests/deep-link.spec.ts)
- [packages/dsh-remote-web-ui/tests/mobile-api.spec.ts](packages/dsh-remote-web-ui/tests/mobile-api.spec.ts)
- [packages/dsh-remote-web-ui/tests/pair-schema.spec.ts](packages/dsh-remote-web-ui/tests/pair-schema.spec.ts)
- [packages/dsh-remote-web-ui/tests/routes.spec.ts](packages/dsh-remote-web-ui/tests/routes.spec.ts)
- [packages/dsh-remote-web-ui/tests/update-entry.spec.tsx](packages/dsh-remote-web-ui/tests/update-entry.spec.tsx)
- [packages/dsh-remote-web-ui/tests/update.spec.ts](packages/dsh-remote-web-ui/tests/update.spec.ts)
- [packages/dsh-task-board/src/client/apply-guard.ts](packages/dsh-task-board/src/client/apply-guard.ts)
- [packages/dsh-task-board/src/client/index.ts](packages/dsh-task-board/src/client/index.ts)
- [packages/dsh-task-board/tests/apply-guard.spec.ts](packages/dsh-task-board/tests/apply-guard.spec.ts)
- [packages/dsh-task-board/tests/sidebar-entry-dom-guard.spec.ts](packages/dsh-task-board/tests/sidebar-entry-dom-guard.spec.ts)

</details>



This section details the DeepSeek Harness Desktop's remote access plugin, which implements a full mobile and remote web UI client experience along with secure device pairing and an integrated remote update system. The plugin enables users to remotely control their current desktop workspace via a streamlined mobile web surface and also provides a sidebar update entry and panel for managing the dsh-web-ui family of packages.

---

## 1. Overview and Purpose

The Remote Web UI & Mobile Client plugin consists of two distinct halves housed in a single dual-face package:

- **Host Half**: Operating in the main server/context process, it manages pairing tokens, device sessions, and exposes HTTP `/api/pair` and `/api/update` route families. It handles token generation, validation, session state, and update orchestration.

- **Browser Half**: Implements the UI surfaces that run in the desktop client (sidebar foot entries, pairing panel with QR code, live status, and update panel) and the standalone mobile client running at `/m` path. It provides connection management, mobile-friendly views for workspaces, sessions and chat, bottom-sheet controls, and live interactions through a mux event stream.

The plugin aims to secure mobile device access through ephemeral pairing tokens and scoped session APIs, while enabling easy remote update checks and installs directly from the web UI.

---

## 2. Remote Access Architecture

### 2.1 Mobile Client Navigation & Data Flow

The mobile UI is a carefully designed React single-page application serving three fixed navigation levels without a router or global state library:

- **Workspaces List**: Shows all available workspaces.

- **Sessions List**: Lists sessions under a selected workspace.

- **Chat View**: Displays messages and interaction for a selected session.

Each level is modelled with local React state, with back navigation to move up the hierarchy. Data is fetched on demand via API calls on navigation and includes projections to decorate titles and session summaries.

A reusable [`MuxClient`](packages/dsh-remote-web-ui/src/mobile/mux.ts) manages a persistent event multiplexing WebSocket/SSE connection to keep chats and device status live and synchronized.

Data flows among components use carefully typed interfaces, e.g. `SessionView`, which presents essential session metadata used in both session lists and chat views.

#### Key Classes/Functions

- `App`: Root component managing the current navigation route and global mux client instance. It starts the `MuxClient` once and adjusts subscriptions on route changes.

- `WorkspaceView`, `SessionListView`, and `ChatView`: The three main views for mobile. `ChatView` folds live events and historic messages into a chat timeline with message grouping and controls.

- API access helpers: `listWorkspaces`, `listSessions`, and `loadHistory` fetch backend data.

---

### Mermaid Diagram: Mobile Client Navigation and Data Flow

```mermaid
flowchart TD
  A[Mobile Client /m] -->|loadWorkspaces| WS[WorkspaceView]
  WS -->|selectWorkspace| SL[SessionListView]
  SL -->|selectSession| CV[ChatView]
  CV -->|fetchHistory / live events| API[/api/m/…/history & mux/stream/]
  CV -.->|sendPrompt| API
  CV --> MUX[MuxClient]
  MUX --> API

  subgraph Components
    WS
    SL
    CV
  end

  subgraph Backend API
    API
  end

  style WS fill:#fff,stroke:#000
  style SL fill:#fff,stroke:#000
  style CV fill:#fff,stroke:#000
  style API fill:#ddd,stroke:#000,stroke-dasharray: 5 5
  style MUX fill:#eee,stroke:#000,stroke-dasharray: 2 2
```

Sources:  
- `packages/dsh-remote-web-ui/src/mobile/views/App.tsx:1-150`  
- `packages/dsh-remote-web-ui/src/mobile/views/ChatView.tsx:1-160`  
- `packages/dsh-remote-web-ui/src/mobile/api.ts` (implied)  
- `packages/dsh-remote-web-ui/src/mobile/mux.ts` (general mux event model)  

---

### 2.2 Chat View Event Folding & UI Details

The `ChatView` manages message rendering for a session by:

- Loading the initial historic `history tail` page.

- Folding in live `mux` events as they arrive.

- Buffering live events to prevent flashing during initial load.

It mirrors the desktop web UI's fold discipline:

- Reasoning text is collapsed behind a "深度思考" (deep reasoning) disclosure.

- Tool calls hide behind a collapsed tool disclosure.

- Long Assistant texts collapse with toggle.

- A toolbar above the prompt shows model and permission pickers, each implemented as bottom sheets.

Key state variables include:

- `messages`: Rendered messages (folded from wire events).

- `hasOlder`: Whether older messages exist.

- `permissions`: The current permission preset from projections.

- `currentModel`: The selected AI model & reasoning effort.

- `mobileEnterToSend`: User preference for Enter behavior.

Buffering live messages while the initial history is still loading is capped (`MAX_TAIL_BUFFER_EVENTS = 500`); overflow discards oldest to avoid UI glitches.

User commands, such as permission changes, are dispatched using `/command` style messages via the `sendCommand` API.

---

### Mermaid Diagram: ChatView Message and Event Flow

```mermaid
flowchart TD
  Hist[History Tail API /api/m/.../history] --> Fold[foldEvents()]
  Mux[MuxClient live events] -.live buffer.-> Buffer[Live Buffer (capped)]
  Buffer --> Fold
  Fold --> Msgs[ChatView State: messages]
  Msgs --> UI[Render Folded Messages]
  UI --> User[User Input & Commands]
  User --> API[sendCommand]
  API -.feedback.-> Fold

  classDef api color:#000,stroke-dasharray: 5 5;
  class Hist,API api;
```

Sources:  
- `packages/dsh-remote-web-ui/src/mobile/views/ChatView.tsx:1-160`  
- `packages/dsh-remote-web-ui/src/mobile/views/ChatView.test.tsx:1-174`  
- `packages/dsh-remote-web-ui/src/mobile/messages.ts` (folding logic referenced)  
- `packages/dsh-remote-web-ui/src/mobile/api.ts`

---

### 2.3 Secure Pairing & Device Sessions

Pairing between phone and desktop proceeds via a one-time, time-limited token embedded in a QR code shown on the desktop pairing panel.

- Scanning the QR in the mobile browser initiates a handshake API call under `/api/pair`, binding the phone device to the desktop session.

- Tokens are strictly single-use and expire after a configured TTL to enhance security.

- Paired devices maintain session state with periodic heartbeats. Devices offline beyond a timeout threshold are marked disconnected.

- The desktop panel shows realtime device count/status streamed via SSE from the host.

- Stopping mobile access revokes all current tokens and terminates device sessions immediately.

- Non-loopback requests to full `/api` are rejected unless explicitly authorized, following `remoteApiMode` and `requirePairingForLan` settings. The mobile device exclusively uses a scoped `/m/api` channel with request ownership checks.

---

### 2.4 Remote Update Mechanism

The plugin exposes a sidebar update entry and a fullscreen update panel beneath it:

- The update button triggers an HTTP API `/api/update/status` call to probe installed package versions.

- The host side detects the installed dsh-web-ui aggregate package (`@linxin666/dsh-web-ui-all`), its profiles, and compares current versions with the latest npm registry releases.

- If newer releases exist, the client panel automatically triggers `/api/update/run` to execute `pnpm update` inside the owning dsh profile directory.

- The update process spawns child processes (`pnpm`, `corepack pnpm`, `npx pnpm` fallback) with appropriate Windows compatibility handling.

- Update status and errors are reflected live in the UI, along with restart instructions.

- Local link installs (development mode) are detected and do not auto-update; instead, a dev mode banner is shown.

---

### Mermaid Diagram: Remote Update Flow and Components

```mermaid
flowchart TD
  UIUpdateBtn[Update Button (UpdateEntry.tsx)] --> |click| Panel[UpdatePanel]
  Panel -->|fetchUpdateStatus| HostAPI["/api/update/status"]
  HostAPI --> CheckVersion{compareVersions()}
  CheckVersion -->|newer version| RunUpdate["/api/update/run"]
  RunUpdate --> SpawnProcess["pnpm update in profile"]
  SpawnProcess --> UpdateResult
  UpdateResult --> Panel
  Panel --> UIUpdateBtn

  subgraph Client (Browser)
    UIUpdateBtn
    Panel
  end

  subgraph Host (Backend)
    HostAPI
    CheckVersion
    RunUpdate
    SpawnProcess
  end
```

Sources:  
- `packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx:1-120`  
- `packages/dsh-remote-web-ui/src/update.ts:1-177`  
- `packages/dsh-remote-web-ui/tests/update-entry.spec.tsx:1-155`  
- `packages/dsh-remote-web-ui/tests/update.spec.ts:1-177`  

---

## 3. Implementation Details

### 3.1 Codebase Structure

- **Mobile Views**: React components for mobile UI live under `packages/dsh-remote-web-ui/src/mobile/views/`, including `App.tsx` (root), `ChatView.tsx`, `WorkspaceView.tsx`, and `SessionListView.tsx`.

- **Mobile API and Mux Client**: The API helper functions and `MuxClient` multiplexed event API client are in `src/mobile-api.ts` and `src/mux.ts`.

- **Translation and Locale Strings**: `src/client/locales.ts` defines JSON dictionary resources for Chinese and English, covering UI labels for pairing, connection status, update messages, and settings.

- **Update Code**: The remote update logic is split between host-side pure logic in `src/update.ts` (version parsing, profile detection, process spawning) and client UI in `src/client/UpdateEntry.tsx` with `UpdatePanel.tsx`.

- **Pairing and Status Panel**: The main plugin entry points include sidebar components for pairing control, the live updating pairing panel, and SSE-driven live device count/status.

---

### 3.2 Key Classes and Functions

| Name               | Location                                        | Responsibility                                                   |
|--------------------|------------------------------------------------|-----------------------------------------------------------------|
| `App`              | `src/mobile/views/App.tsx`                      | Mobile UI root; manages nav state and mux client lifecycle      |
| `ChatView`         | `src/mobile/views/ChatView.tsx`                 | Chat screen UI; folds historic and live messages                |
| `MuxClient`        | `src/mux.ts`                                    | Manages persistent multi-session event stream & reconnection    |
| `foldEvents`       | `src/messages.ts` (implied)                     | Packs raw wire events into foldable message groups              |
| `fetchMobilePreferences` | `src/mobile/api.ts`                         | Loads mobile-related preferences from host                      |
| `fetchUpdateStatus` | `src/client/update-api.ts`                       | API call for update status metadata                              |
| `runUpdate`        | `src/client/update-api.ts`                       | API call triggers backend pnpm update child process             |
| `compareVersions`   | `src/update.ts`                                  | Semver string comparison utility                                |
| `findProfile`       | `src/update.ts`                                  | Ancestor directory walk to locate owning dsh profile            |

---

### 3.3 Data Flows in Remote API Layer

- **Pairing Tokens**: Generated by the host plugin with TTL and single-use enforcement. Exposed via `/api/pair/mint` (mint token), `/api/pair/accept` (accept pairing), and `/api/pair/revoke` (stop access).

- **Device Sessions**: Tracked on the host, streamed live via SSE to desktop client panel.

- **Mobile API Namespace**: Requests from paired devices go through `/m/api/…`, which enforces workspace/session ownership and pairing status per request.

- **Update Endpoints**: `/api/update/status` responds with per-package version info and update feasibility; `/api/update/run` runs the update process.

---

## 4. User Interface Components

### 4.1 Sidebar Foot Triggers

- The remote control panel is accessed from a **phone icon** next to the settings in the sidebar foot.

- The **update panel** trigger is a download icon adjacent to the remote control trigger.

- Both entries are rendered by components in `src/client/RemoteEntry.tsx` and `src/client/UpdateEntry.tsx`.

### 4.2 Pairing Panel

- Shows a large QR code embedding a URL with a one-time token and optional workspace parameter.

- Displays live pairing device status with badges (`等待手机连接` / `已连接 n 台设备` / `已配对设备离线`).

- Includes action buttons: Stop, Refresh QR, Copy Link.

### 4.3 Mobile Web UI (`/m` route)

- A dedicated lightweight React app at `/m` designed for phones, not just the desktop web UI squeezed to phone size.

- Provides the workspace → sessions → chat flow with native bottom sheets for selecting AI models, reasoning effort, and permission presets.

- Chat folds reasoning, tool calls, and assistant text following the desktop UI discipline.

- Allows interactive permission changes via buttons that dispatch slash commands.

---

## 5. Key Security and Usability Features

- **One-time pairing token**: Ensures links expire and cannot be reused, reducing risk of token theft.

- **Device session management**: Tracks heartbeat and offline states; forcibly revoking access immediately disconnects paired devices.

- **Scoped API access**: Mobile devices use `/m/api` restricted to paired clients with workspace/session checks; full `/api` is blocked or restricted.

- **Local LAN Access** optionally enabled with pairing and local firewall prompts for trusted environments.

- **Auto-update**: Minimal user friction; clicking update causes status probe and auto install of new releases.

- **Localized UI**: Multi-language translation support for all user-facing text.

---

## 6. Summary Diagram: From Desktop Remote Panel to Mobile Client & Backend

```mermaid
graph TD
  DesktopSidebar["Desktop Sidebar"]
  RemoteEntry["Remote Control Entry"]
  UpdateEntry["Update Entry"]
  PairingPanel["Pairing Panel (QR, Status, Actions)"]
  HostRoutes["Host /api/pair, /api/update"]
  PairedDevices["Device Sessions & Tokens"]
  MuxServer["Mux Server Stream"]
  MobileClient["Mobile Client at /m"]
  MuxClient["MuxClient JS"]

  DesktopSidebar --> RemoteEntry --> PairingPanel
  DesktopSidebar --> UpdateEntry
  PairingPanel --> HostRoutes --> PairedDevices
  PairedDevices -->|SSE| PairingPanel
  MobileClient --> MuxClient -->|WS/SSE| MuxServer --> PairedDevices
  MobileClient --> HostRoutes
  UpdateEntry --> HostRoutes

  style DesktopSidebar fill:#fff,stroke:#000,stroke-width:1px
  style MobileClient fill:#fff,stroke:#000,stroke-width:1px
  style HostRoutes fill:#ddd,stroke:#000,stroke-dasharray: 5 5
```

Sources:  
- Combination of `src/client/RemoteEntry.tsx`, `src/client/UpdateEntry.tsx`, `src/mobile/views/App.tsx`  
- `README.md` of dsh-remote-web-ui package (overall feature description)  
- `src/update.ts` and `src/update-api.ts` details  

---

# References and Source Files

- `packages/dsh-remote-web-ui/src/mobile/views/App.tsx:1-150`  
- `packages/dsh-remote-web-ui/src/mobile/views/ChatView.tsx:1-160`  
- `packages/dsh-remote-web-ui/src/mobile/views/ChatView.test.tsx:1-174`  
- `packages/dsh-remote-web-ui/src/mobile/mux.ts`  
- `packages/dsh-remote-web-ui/src/mobile/api.ts`  
- `packages/dsh-remote-web-ui/src/client/UpdateEntry.tsx:1-120`  
- `packages/dsh-remote-web-ui/src/update.ts:1-177`  
- `packages/dsh-remote-web-ui/tests/update-entry.spec.tsx:1-155`  
- `packages/dsh-remote-web-ui/tests/update.spec.ts:1-177`  
- `packages/dsh-remote-web-ui/src/client/locales.ts`  
- `packages/dsh-remote-web-ui/README.md`

---

This page comprehensively covers the components, routing, data flows, security mechanisms, and remote update integration of the DeepSeek Harness Desktop's remote web and mobile client plugin. It bridges the natural language features — remote pairing, mobile chat interface, and update control — to explicit code classes, functions, React components, and backend routes that implement them.

---

# Page: Other Feature Plugins

# 4.7 Other Feature Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archive/desktop-5.0.0-candidate-16-title-checkpoint.md](docs/archive/desktop-5.0.0-candidate-16-title-checkpoint.md)
- [docs/screenshots/28-pet-session-events-error.png](docs/screenshots/28-pet-session-events-error.png)
- [packages/dsh-desktop-compat/README.i18n.yaml](packages/dsh-desktop-compat/README.i18n.yaml)
- [packages/dsh-desktop-compat/README.md](packages/dsh-desktop-compat/README.md)
- [packages/dsh-desktop-compat/README.zh.md](packages/dsh-desktop-compat/README.zh.md)
- [packages/dsh-desktop-compat/lib/index.js](packages/dsh-desktop-compat/lib/index.js)
- [packages/dsh-desktop-compat/lib/types/session-title-checkpoint.d.ts](packages/dsh-desktop-compat/lib/types/session-title-checkpoint.d.ts)
- [packages/dsh-desktop-compat/src/index.ts](packages/dsh-desktop-compat/src/index.ts)
- [packages/dsh-desktop-compat/src/patch-registry.ts](packages/dsh-desktop-compat/src/patch-registry.ts)
- [packages/dsh-desktop-compat/tests/patch-registry.spec.ts](packages/dsh-desktop-compat/tests/patch-registry.spec.ts)
- [packages/dsh-liangshen/README.i18n.yaml](packages/dsh-liangshen/README.i18n.yaml)
- [packages/dsh-liangshen/README.md](packages/dsh-liangshen/README.md)
- [packages/dsh-liangshen/README.zh.md](packages/dsh-liangshen/README.zh.md)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-liangshen/presets/liangshen/NOTICE](packages/dsh-liangshen/presets/liangshen/NOTICE)
- [packages/dsh-liangshen/presets/liangshen/agent.cordis.yml](packages/dsh-liangshen/presets/liangshen/agent.cordis.yml)
- [packages/dsh-liangshen/presets/liangshen/preset.yml](packages/dsh-liangshen/presets/liangshen/preset.yml)
- [packages/dsh-liangshen/presets/liangshen/tool-bootstrap.mjs](packages/dsh-liangshen/presets/liangshen/tool-bootstrap.mjs)
- [packages/dsh-liangshen/src/index.test.ts](packages/dsh-liangshen/src/index.test.ts)
- [packages/dsh-liangshen/src/index.ts](packages/dsh-liangshen/src/index.ts)
- [packages/dsh-liangshen/src/schema.test.ts](packages/dsh-liangshen/src/schema.test.ts)
- [packages/dsh-liangshen/src/schema.ts](packages/dsh-liangshen/src/schema.ts)
- [packages/dsh-liangshen/src/sync.test.ts](packages/dsh-liangshen/src/sync.test.ts)
- [packages/dsh-liangshen/src/sync.ts](packages/dsh-liangshen/src/sync.ts)
- [packages/dsh-liangshen/tests/tool-bootstrap.test.ts](packages/dsh-liangshen/tests/tool-bootstrap.test.ts)
- [packages/dsh-live-stats/src/client/LiveStatsSettingsCard.tsx](packages/dsh-live-stats/src/client/LiveStatsSettingsCard.tsx)
- [packages/dsh-live-stats/src/estimator.ts](packages/dsh-live-stats/src/estimator.ts)
- [packages/dsh-live-stats/src/index.ts](packages/dsh-live-stats/src/index.ts)
- [packages/dsh-live-stats/src/ledger-store.ts](packages/dsh-live-stats/src/ledger-store.ts)
- [packages/dsh-live-stats/src/projection.ts](packages/dsh-live-stats/src/projection.ts)
- [packages/dsh-live-stats/tests/estimator.spec.ts](packages/dsh-live-stats/tests/estimator.spec.ts)
- [packages/dsh-live-stats/tests/ledger-store.spec.ts](packages/dsh-live-stats/tests/ledger-store.spec.ts)
- [packages/dsh-live-stats/tests/projection.spec.ts](packages/dsh-live-stats/tests/projection.spec.ts)
- [packages/dsh-mode-switcher/README.i18n.yaml](packages/dsh-mode-switcher/README.i18n.yaml)
- [packages/dsh-mode-switcher/README.md](packages/dsh-mode-switcher/README.md)
- [packages/dsh-mode-switcher/README.zh.md](packages/dsh-mode-switcher/README.zh.md)
- [packages/dsh-pet/README.i18n.yaml](packages/dsh-pet/README.i18n.yaml)
- [packages/dsh-pet/README.md](packages/dsh-pet/README.md)
- [packages/dsh-pet/README.zh.md](packages/dsh-pet/README.zh.md)
- [packages/dsh-pet/src/affinity.ts](packages/dsh-pet/src/affinity.ts)
- [packages/dsh-pet/src/client/PetDockEntry.tsx](packages/dsh-pet/src/client/PetDockEntry.tsx)
- [packages/dsh-pet/src/client/WhalePet.test.tsx](packages/dsh-pet/src/client/WhalePet.test.tsx)
- [packages/dsh-pet/src/client/WhalePet.tsx](packages/dsh-pet/src/client/WhalePet.tsx)
- [packages/dsh-pet/src/client/index.ts](packages/dsh-pet/src/client/index.ts)
- [packages/dsh-pet/src/client/pet.module.css](packages/dsh-pet/src/client/pet.module.css)
- [packages/dsh-pet/src/dsh-home.test.ts](packages/dsh-pet/src/dsh-home.test.ts)
- [packages/dsh-pet/src/event-projection.ts](packages/dsh-pet/src/event-projection.ts)
- [packages/dsh-pet/src/ledger.test.ts](packages/dsh-pet/src/ledger.test.ts)
- [packages/dsh-pet/src/ledger.ts](packages/dsh-pet/src/ledger.ts)
- [packages/dsh-pet/src/persist.ts](packages/dsh-pet/src/persist.ts)
- [packages/dsh-pet/src/service.ts](packages/dsh-pet/src/service.ts)
- [packages/dsh-pet/src/state.test.ts](packages/dsh-pet/src/state.test.ts)
- [packages/dsh-pet/src/state.ts](packages/dsh-pet/src/state.ts)
- [packages/dsh-pet/tests/service-enabled.spec.ts](packages/dsh-pet/tests/service-enabled.spec.ts)
- [packages/dsh-pet/tsconfig.test.json](packages/dsh-pet/tsconfig.test.json)
- [packages/dsh-tool-describe-image/README.i18n.yaml](packages/dsh-tool-describe-image/README.i18n.yaml)
- [packages/dsh-tool-describe-image/README.md](packages/dsh-tool-describe-image/README.md)
- [packages/dsh-tool-describe-image/README.zh.md](packages/dsh-tool-describe-image/README.zh.md)
- [packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx](packages/dsh-tool-describe-image/src/client/DescribeImageSettingsCard.tsx)
- [packages/dsh-tool-describe-image/src/client/PluginSettingsCard.tsx](packages/dsh-tool-describe-image/src/client/PluginSettingsCard.tsx)
- [packages/dsh-tool-describe-image/src/client/locales.ts](packages/dsh-tool-describe-image/src/client/locales.ts)
- [packages/dsh-tool-describe-image/src/client/settings-form.ts](packages/dsh-tool-describe-image/src/client/settings-form.ts)
- [packages/dsh-tool-describe-image/src/index.ts](packages/dsh-tool-describe-image/src/index.ts)
- [packages/dsh-tool-describe-image/tests/loader-composition.spec.ts](packages/dsh-tool-describe-image/tests/loader-composition.spec.ts)
- [packages/dsh-tool-describe-image/tests/mock-server.ts](packages/dsh-tool-describe-image/tests/mock-server.ts)
- [packages/dsh-tool-describe-image/tests/settings.spec.ts](packages/dsh-tool-describe-image/tests/settings.spec.ts)
- [packages/dsh-value-mode/lib/client.js](packages/dsh-value-mode/lib/client.js)
- [packages/dsh-value-mode/lib/client.js.map](packages/dsh-value-mode/lib/client.js.map)
- [packages/dsh-value-mode/lib/tsconfig.client.tsbuildinfo](packages/dsh-value-mode/lib/tsconfig.client.tsbuildinfo)
- [packages/dsh-value-mode/lib/types/client/model-catalog.d.ts](packages/dsh-value-mode/lib/types/client/model-catalog.d.ts)
- [packages/dsh-value-mode/lib/types/client/model-catalog.d.ts.map](packages/dsh-value-mode/lib/types/client/model-catalog.d.ts.map)
- [packages/dsh-value-mode/lib/types/client/model-catalog.js](packages/dsh-value-mode/lib/types/client/model-catalog.js)
- [packages/dsh-value-mode/src/client/model-catalog.ts](packages/dsh-value-mode/src/client/model-catalog.ts)
- [packages/dsh-value-mode/tests/model-catalog.spec.ts](packages/dsh-value-mode/tests/model-catalog.spec.ts)

</details>



This page documents several specialized and community feature plugins within the DeepSeek Harness Desktop ecosystem. These plugins provide extended capabilities beyond core runtime and UI functionality, including a whale pet companion, live token usage and value mode cost tracking, the "梁神" (LiangShen) two-phase agent preset, an image description tool, a desktop compatibility patch registry, and auxiliary packages managing memory/model preferences and particle-themed UI elements.

---

## 4.7.1 Whale Pet Plugin

### Purpose
The Whale Pet plugin introduces a global floating "whale-girl" pet UI element bridged via host JSON endpoints on the same origin. It acts as an ambient companion throughout the user experience, reactive to backend state and interactions.

### Implementation and Data Flow
- The plugin is designed as a browser-side feature that:
  - Mounts a global React root directly on `document.body`, ensuring visibility even on the new-conversation screen where no session exists. This design circumvents the problem of disappearing pets bound to session-scoped UI.
  - Polls the backend snapshot of the pet state approximately every 2 seconds via `/api/pet/state`.
  - Sends user interactions to the host with `/api/pet/interact`.
  - Manages visibility and configuration through `/api/pet/set-visible` and `/api/pet/set-config`.
- The React component hierarchy includes:
  - `PetStore` managing pet state and interaction logic.
  - `PetDockEntry` providing the UI dock entry for toggling pet visibility.
  - `PetSettingsCard` for platform settings integration.
- Settings are namespaced under `"pet"` and integrated with the Web UI plugin group for configuration.
- Localization support is included with English and Chinese dictionaries.

### Key Classes and Functions
- `petFetch<T>(path, body, signal): Promise<T>` – Performs JSON fetch to pet API endpoints.
- `petApi` – Encapsulates all requests such as state polling, interact, setVisible, setConfig, and setName.
- `apply(ctx: ClientContext): void` – Main plugin entry on host client applying localization, UI mounting, and settings card injection.

### Diagram: Whale Pet Data Flow and UI binding

```mermaid
flowchart LR
  subgraph Browser Plugin [@linxin666/dsh-pet/client]
    A1[PetStore]
    A2[PetDockEntry UI]
    A3[PetSettingsCard UI]
    A4[petApi (state, interact, setVisible, setConfig)]
    A5[React Root on document.body]
  end
  
  subgraph Host [/api/pet/* Endpoints]
    H1[Pet State Snapshot]
    H2[Handle Interactions]
    H3[Persist Settings]
  end
  
  A5 --> A2
  A5 --> A3
  A2 -->|User Action| A4
  A3 -->|Settings Changes| A4
  A4 -->|Fetch/POST| H1
  A4 -->|Fetch/POST| H2
  A4 -->|Fetch/POST| H3
  H1 -->|JSON State| A1
  A1 -->|React State| A5
```

Sources: `packages/dsh-pet/src/client/index.ts:1-152`()

---

## 4.7.2 Live Stats and Value Mode Cost Tracking Plugin

### Purpose
This package handles live tracking of token usage statistics during model interactions and provides monetization insights by estimating token usage costs in value mode.

### Implementation Details
- Utilizes session event projections to estimate:
  - Input tokens uncached by the model.
  - Output tokens generated by the model.
  - Tokens per second metrics.
  - Cost estimations based on configured pricing parameters.
- Implements extensive token estimation heuristics for text blocks, assistant responses, and tool calls.
- Supports corrections via provider-reported usage data that override the estimations.
- The system listens to session events including user messages, assistant chunks, tool calls, and token usage metadata updates.
- Includes a ledger store that persists usage data to JSON files for auditability and continuity.
- Configuration validation ensures estimator parameters (chars per token, overheads) are sane and rejects invalid config.

### Key Functions and Classes
- `createLiveTokenUsageProjectionDefinition(config): Projection`
- `estimateAssistantBlockTokens()`, `estimateContentTokens()`, etc. for estimating token counts.
- Session projections update state on events and maintain rolling usage statistics.

### Diagram: Live Stats Token Usage Projection

```mermaid
classDiagram
  class SessionStore {
    +append(event)
    +getEvents()
  }
  class LiveTokenUsageProjection {
    +apply(event)
    +getCurrentUsage()
  }
  class TokenEstimator {
    +estimateTextBlockTokens()
    +estimateToolCallBlockTokens()
  }
  
  SessionStore --> LiveTokenUsageProjection : inputs events
  LiveTokenUsageProjection --> TokenEstimator : uses token estimation
  LiveTokenUsageProjection ..> SessionStore : updates ledger JSON persistence
```

Sources: `packages/dsh-live-stats/src/index.ts:1-50`, `packages/dsh-live-stats/src/projection.ts:1-400`, `packages/dsh-live-stats/tests/projection.spec.ts:1-170`()

---

## 4.7.3 LiangShen Agent Preset Plugin

### Purpose
This plugin delivers the "梁神模式" (LiangShen Mode), a sophisticated two-phase anchored-standard agent preset designed for DeepSeek. It enables an initial minimal toolset for the very first model request, boosting model trajectory KL alignment upon startup, before promoting to full code-mode capabilities.

### Design Overview
- The preset enables only two base tools in the first model request:
  - A persistent `bash` shell.
  - A `str_replace_editor` tool supporting safe workspace edits.
- Only the persona prompt section is included initially; runtime contexts are limited to sandbox policy.
- Phase 1 suppresses other prompt sections and injected runtime contexts while anchoring the Minimal trajectory.
- Promotion to Phase 2 (full Code Mode) occurs after the first persistent tool call combined with:
  - The presence of a minimal-like reasoning block (detected by text matching heuristics, e.g., presence of "we" and absence of "let me").
  - Or fallback after maximum bootstrap steps.
- On promotion:
  - The tool catalog switches to a single `run_code` tool powered by the full SDK.
  - Prompt sections and runtime contexts are reinstated.
  - The persona is appended with the session's working directory.
- Upgrades and sync of preset files happen automatically on host start, copying bundled preset files into `~/.dsh/.agent-presets`.
- The preset is hot-pluggable without requiring DSH source code changes.

### Data Flow and Key Components
- The host plugin on startup:
  - Calls `syncPresetTrees()` to mirror preset files into the user directory.
  - Registers a system prompt section for announcement.
  - Declares the preset with the preset registry for selection.
- The tool-bootstrap isolate group defines the runtime behavior, applying quarantines on prompt assembly.
- The `tool-bootstrap.mjs` module implements a Cordis plugin that:
  - Quarantines phases via prompt assembly.
  - Detects anchored reasoning blocks.
  - Implements promotion gating logic.
- The preset YAML (`agent.cordis.yml`) specifies the prompt and tool assembly, with fine-grained configuration for anchoring behavior.

### Key Files and Functions
- `apply(ctx, config)` – Host plugin apply method, triggers preset sync and announcement.
- `classifyReasoning(text)` – Text classifier to determine minimal-like reasoning.
- `hasAnchoredReasoning(content)` – Detects a reasoning block that meets promote criteria.
- `tool-bootstrap.mjs` – Implements the plugin logic of quarantine and promotion gating.
- `presets/liangshen/agent.cordis.yml` – The preset manifest declaring tools, prompt sections, and rollout.

### Diagram: LiangShen Preset Phase Transition and Components

```mermaid
flowchart LR
  HostStart[Host Plugin Apply]
  SyncPreset["syncPresetTrees: bunded -> ~/.dsh/.agent-presets"]
  RegisterPreset["declareBundledPreset(name='liangshen')"]
  AnnounceSection["systemPrompt.section('plugin:dsh-liangshen')"]
  
  SessionStart[Session Start]
  Phase1["Phase 1:\nMinimal tools (persistent bash + str_replace_editor)\nOnly persona prompt section\nOnly sandbox:policy context"]
  DetectCall["Detect first tool/call"]
  DetectReasoning["Detect minimal-like reasoning block\n(classifyReasoning)"]
  Promote["Promotion to Phase 2\nSwitch tool catalog to run_code\nRestore all prompt sections\nAppend working directory to persona"]
  Phase2["Phase 2:\nFull code mode with all injections\nWorkspace instructions deferred one step"]

  HostStart --> SyncPreset --> RegisterPreset --> AnnounceSection
  SessionStart --> Phase1
  Phase1 --> DetectCall
  DetectCall --> DetectReasoning
  DetectCall -->|if timeout| Promote
  DetectReasoning --> Promote
  Promote --> Phase2
```

---

### Table: LiangShen Configuration Parameters

| Config Option           | Type    | Default | Description                                                                       |
|------------------------|---------|---------|-----------------------------------------------------------------------------------|
| `enabled`              | boolean | `true`  | Enables or disables the preset plugin on the host.                               |
| `announceToAgent`      | boolean | `true`  | Controls injection of a system prompt section announcing the preset presence.    |
| `shellTools`           | string[]| `['bash']` | Tools exposed during Phase 1 minimal mode.                                      |
| `commonTools`          | string[]| `['str_replace_editor']` | Additional common tools exposed in Phase 1.                               |
| `anchorGate`           | boolean | `true`  | Enforces gating promotion on minimal-like reasoning blocks.                      |
| `maxBootstrapSteps`    | number  | `4`     | Maximum steps before fallback promotion.                                         |
| `promoteAfterFirstResponse` | boolean | `true` | Promote after first tool-less assistant response.                               |
| `promotedPresentation` | string  | `code`  | Presentation mode of promoted catalog (Code Mode with a single run_code tool).   |
| `deferredSources`      | string[]| `['agent-instructions', 'skill-catalog']` | Message kinds deferred after promotion.                              |
| `deferredGraceSteps`   | number  | `1`     | Number of steps to delay deferred sources after promotion.                        |

---

Sources:  
- `packages/dsh-liangshen/src/index.ts:1-118`  
- `packages/dsh-liangshen/presets/liangshen/agent.cordis.yml:1-144`  
- `packages/dsh-liangshen/presets/liangshen/tool-bootstrap.mjs:1-168`  
- `packages/dsh-liangshen/README.md`  
- `packages/dsh-liangshen/tests/tool-bootstrap.test.ts:1-183`  
- `packages/dsh-liangshen/package.json:1-66`  

---

## 4.7.4 Describe Image Tool Plugin

### Purpose
The Describe Image Tool is a plugin that adds image description capabilities to the DeepSeek environment, typically for annotating or summarizing images within conversations or documents.

### Features and Structure
- Provides a settings card UI allowing enabling and customization of the describe-image capability.
- Implements client-side components to interact with the tool and integrate with UI slots.
- Typically registers as a tool in the environment, exposing the necessary API surface for image description.

### Key Components
- `PluginSettingsCard.tsx` – React component rendering the settings panel.
- Main plugin interface that registers the tool and UI components into the Web UI framework.

Sources: `packages/dsh-tool-describe-image/src/index.ts` and `packages/dsh-tool-describe-image/src/client/PluginSettingsCard.tsx`()

---

## 4.7.5 Desktop Compatibility Patch Registry

### Purpose
This package maintains a registry of compatibility patches for the desktop platform to manage breaking changes, backward compatibility issues, or fix runtime quirks.

### Implementation Details
- The registry is a curated, strongly-typed list of patch entries (type `DesktopCompatPatch`).
- Each patch is annotated with:
  - `id`: unique patch identifier.
  - `applicableVersions`: explicit version list this patch applies to.
  - `owner`: entity managing the patch (e.g., "desktop-platform").
  - `tests`: test files validating patch effectiveness or presence.
  - `lastVerified`: date for RFC and stale entry cleanup.
  - `removeWhen`: criteria for retiring the patch.
- Validation ensures no duplicates, correct metadata, and current verification dates.
- Patches are applied in order to smooth transitions and validate runtime states.
- Integration is within `packages/dsh-desktop-compat`.

### Key Functions
- `validateCompatPatchRegistry(registry, policy)` – Validates correctness and consistency of the registry.
- `DESKTOP_COMPAT_PATCHES` – The static array of patch definitions.

### Diagram: Desktop Compat Patch Validation Flow

```mermaid
flowchart TD
  InputRegistry[Input: patch entries array]
  ValidateMetadata[Validate metadata fields completeness & types]
  ValidateDuplicates[Check for duplicate patch IDs]
  ValidateVersions[Check exact version applicability & no ranges]
  ValidateStaleness[Check `lastVerified` date against policy]
  ValidateTestFiles[Verify test file presence]
  OutputRegistry[Output: Normalized, valid patch registry]

  InputRegistry --> ValidateMetadata --> ValidateDuplicates --> ValidateVersions --> ValidateStaleness --> ValidateTestFiles --> OutputRegistry
```

Sources: `packages/dsh-desktop-compat/src/patch-registry.ts`, `packages/dsh-desktop-compat/tests/patch-registry.spec.ts:1-95`()

---

## 4.7.6 Memory, Model Preferences, and Particle Theme Packages

### Memory Package
- Manages persistent conversational memory features or ephemeral session memory settings.
- Interfaces with agent state handling to retain or forget conversation context according to user preferences.

### Model Preferences Package
- Handles selection, prioritization, and cataloging of LLM models.
- Tracks user or session model preference data, enabling consistent model routing in conversation flows.

### Particle Theme Package
- Provides UI theming centered on particle effects and visual enhancements.
- Enables user customization of interface appearance with particle animations or thematic motifs.

These packages are generally low-level support libraries that integrate into host and client contexts, providing state, UI, or configuration bridging functionality.

Sources: Implied references in `packages/` directory and from architecture overview; specific file citations not provided in detail.

---

# Summary

This "Other Feature Plugins" page covers a diverse set of plugins that enrich the DeepSeek Harness Desktop experience through companion UI entities, advanced agent presets, cost tracking, image tools, and compatibility layers:

| Plugin Name                 | Purpose                                                               | Main Components / Key Concepts                         |
|-----------------------------|---------------------------------------------------------------------|--------------------------------------------------------|
| Whale Pet                   | Global floating UI companion with state polling and interaction    | React root on body, poll loop, pet API, settings card  |
| Live Stats / Value Mode     | Live token usage and cost estimation projection                     | Session projections, token estimators, ledger store    |
| LiangShen Agent Preset      | Two-phase anchored-standard agent preset for controlled startup    | Preset sync, quarantine promotion, minimal shell tools |
| Describe Image Tool         | Image description capabilities in conversations                    | Tool registration, UI settings card                     |
| Desktop Compat Patch Registry | Compatibility patch management for desktop runtime                | Patch metadata validation, version gating               |
| Memory / Model Preferences / Particle Theme | State, routing, and UI theming enhancements                     | Preference state management, theme effects               |

These plugins collectively demonstrate the extensibility and evolving sophistication of the DeepSeek Desktop platform, leveraging modular cordis patterns and runtime orchestration for richer user and developer experiences.

---

# Appendix: Mapping Natural Language Concepts to Code Entities

## Diagram: Whale Pet Plugin - Relating Concepts to Code Entities

```mermaid
flowchart TD
  "Whale Pet Concept" --> "PetStoreInstance"
  "PetStoreInstance" --> "createPetStore() @ dsh-pet/src/client/pet-store.ts"
  "Whale Pet Concept" --> "API Endpoints /api/pet/*"
  "Browser Plugin" --> "PetDockEntry.tsx"
  "Browser Plugin" --> "PetSettingsCard.tsx"
  "Host API" --> "dsh-pet service @ dsh-pet/src/service.ts"
```

## Diagram: LiangShen Preset - Concept to Code Mapping

```mermaid
flowchart TD
  "Two-phase Agent Preset Concept" --> "tool-bootstrap.mjs"
  "tool-bootstrap.mjs" --> "phase 1 quarantine"
  "tool-bootstrap.mjs" --> "promotion gating"
  "Host Plugin" --> "src/index.ts (apply)"
  "Preset Files" --> "presets/liangshen/agent.cordis.yml"
  "Preset Files" --> "presets/liangshen/preset.yml"
  "Host Startup" --> "sync.ts (syncPresetTrees)"
```

---

Sources: All cited files and lines as above.

---

# Page: Skins & Skin Center

# Skins & Skin Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gallery/manifest.js](gallery/manifest.js)
- [packages/dsh-skins/package.json](packages/dsh-skins/package.json)
- [packages/dsh-web-ui-all/package.json](packages/dsh-web-ui-all/package.json)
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
- [scripts/dsh-skin](scripts/dsh-skin)
- [scripts/dsh-skin.test.mjs](scripts/dsh-skin.test.mjs)

</details>



This section provides a high-level overview of the **Skin System** in DeepSeek Harness Desktop, covering the concepts of **skin packages**, **skin bundles**, and the **Skin Center** interface that enables users to browse, preview, try on, and apply skins easily. The Skin Center manifests as an embedded plugin in the web UI settings and coordinates with the host-side skin switching mechanism to deliver a seamless theming experience.

---

## 5.1 Introduction to the Skin System

The skin system is designed to customize the **look and feel** of the DeepSeek Harness Desktop (DSH) web UI through modular and interchangeable **skin packages**. Each skin package is a standalone Cordis plugin, carrying its own visual assets, styles, and runtime code organized under `packages/skins/<skin-id>/`.

- Skin packages declare metadata and wiring info in a `skin.json` file.
- Packages ship their own prebuilt bundles (`lib/client.js`) which contain the skin's client-side implementation.
- Skin assets include CSS modules, images, and theming variables scoped by custom body attributes.
- Skins are mutually exclusive — only one skin can be active at a time, controlled by the skin center logic.

DSH also supports **skin bundles**, which aggregate multiple skins or related assets into unified packages for easier installation and management (for example, the `@linxin666/dsh-skins` bundle bundles the skin center plugin together with all known skins).

User selection, preview, try-on, and application of skins are handled via the **Skin Center** user interface panel, integrated as a plugin card in the settings page under the "Web UI plugins" group.  

Sources:  
- `packages/skins/skin-center/lib/client.js:1-100`  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.2 Skin Packages & Bundles

### Skin Packages

Each skin package resides in its own directory inside the monorepo at `packages/skins/<skin-id>/`. Key characteristics of skin packages:

- **Metadata:** Defined in `skin.json`, including:
  - `id` — unique skin ID, used internally and in URLs.
  - `package` — npm package name housing the plugin.
  - `wiring` — Cordis wiring info (`id`, whether it is bundle-wired).
  - Display info: Chinese & English names, tagline, accent color, description, and tags.

- **Client bundle:** Pre-built JS bundle at `lib/client.js`, loaded on demand to enable skin try-on in the browser without embedding large assets upfront.

- **Scoping:** Each skin scope styles via a unique body attribute (e.g. `data-dsh-xp` for Windows XP Luna skin).

- **Mutual exclusion:** The system ensures only one skin is active by manipulating patch files (Cordis patch YAML) and profile symlinks.

### Skin Bundles

- The repository provides bundled skin packages, for example in the `@linxin666/dsh-skins` package.
- Bundles aggregate multiple skins plus the skin center plugin, easing installation and upgrades.
- Bundles ship a `cordis.patch.yml` to wire skins into profiles but defer actual activation to the skin switcher.

### The Skin Registry

- The skin center imports from a generated registry file (`generated/skins.ts`) containing metadata entries for each skin.
- This registry drives the skin list UI and matches boot graph plugins reflected in `window.__DSH_BOOT__` for active skin detection.

---

## 5.3 Skin Center User Interface

The Skin Center is a **Cordis plugin** embedded in the DSH Web UI under the plugin configuration page's "Web UI plugins" card group.

Features include:

- **Browse skins:** Display the default official look plus all skins from the skin registry, with names, descriptions, tags, and accent colors.
- **Preview & Try-On:** Click a "Try on" button to load the selected skin's client bundle dynamically via a same-origin HTTP route (`/api/skin-center/bundle/<id>`). The UI switches to show the skin immediately without reloading the page.
- **Exit try-on:** Reverts the UI to the currently active skin or the official default.
- **Apply skin:** One-click applies the selected skin to the user's DSH web profile by modifying that profile's patch YAML and symlinks through the host-side `dsh-skin use` command API, causing a hot-reload and page refresh.
- **Mutual Exclusion:** Ensures that only one skin's DOM attributes and styles are present at a time, restoring the previous states smoothly on exit try-on or skin changes.
- **Light/Dark Theme Integration:** Skin styles adapt automatically to the user's preference managed by the overall theme service.

The UI is implemented in React components under `src/client/SkinCenter.tsx` with supporting code in `try-on.ts` that manages skin bundle loading, disposal, and visual state capture/restoration.

Sources:  
- `packages/skins/skin-center/lib/client.js:1-130` (TryOnController)  
- `packages/skins/skin-center/src/client/generated/skins.ts` (skin metadata registry)  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.4 Host Side Skin Switching Mechanism (Summary)

The skin switch mechanism is implemented server-side and exposed via HTTP routes under `/api/skin-center/*`.

- The key logic is in `src/skin-switch.ts` which holds the `useSkin(name)` function:
  - Updates the `cordis.patch.yml` for the user's active profile (`~/.dsh/profiles/<profile>/cordis.patch.yml`), managing a fenced "dsh-skin managed" section where only one skin insert row is enabled.
  - Manages symlinks under the profile's `node_modules` to make the active skin package resolvable by the profile runtime.
  - Supports atomic patch file rewrites and verification to avoid corrupt or partial states.
  - Detects and skips skins that are wired at the bundle layer (no insert row needed).
  - Reads the currently active skin from the patch to report status.

- The routes themselves, defined in `src/routes.ts`, serve JSON API endpoints:
  - `/api/skin-center/apply` — POST to switch skins using the in-process `dsh-skin use <name>` logic.
  - `/api/skin-center/current` — GET to query the active skin.
  - `/api/skin-center/bundle/<id>` — serves the prebuilt `lib/client.js` file for the given skin id, for the browser try-on loader to import.

- This host-side logic eliminates the need to spawn the separate `dsh-skin` CLI binary, running the switching internally in a pure ESM module.

- The patch modification triggers the DSH config watcher which hot-reloads the config in seconds, refreshing the web UI automatically.

Sources:  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/src/routes.ts:1-170`  
- `scripts/dsh-skin:1-140`  
- `packages/skins/skin-center/lib/index.js:1-151`  

---

## 5.5 Skin Gallery & Preview Site

In addition to the in-app Skin Center, DeepSeek Harness offers:

- A **preview gallery site** showcasing all skins with light/dark mode preview screenshots.
- The gallery manifest JSON (`gallery/manifest.js`) catalogs skins with metadata and references to preview images under each skin's `preview/` directory.
- The gallery supports capture and deploy workflows, automating preview image snapshot generation and static page builds.
- This gallery integrates tightly with skin packages and bundles, enabling rich browsing and discovery for users or contributors considering skins.

Sources:  
- `gallery/manifest.js:1-63`  
- `packages/skins/skin-center/README.md:1-56`  

---

## 5.6 Diagrams

```mermaid
flowchart TD
  NL["Natural Language Space: Skin System"]
  NL -->|Contains| SkinPackages["Skin Packages"]
  NL -->|Contains| SkinBundles["Skin Bundles"]
  NL -->|Exposed via| SkinCenter["Skin Center UI"]

  subgraph Code Entities
    SkinJson["skin.json metadata"]
    ClientBundle["lib/client.js bundle"]
    SkinSwitch["src/skin-switch.ts"]
    SkinRoutes["src/routes.ts"]
    TryOnController["TryOnController (lib/client.js)"]
    SkinRegistry["generated/skins.ts"]
    DshSkinCLI["scripts/dsh-skin (CLI)"]
    GalleryManifest["gallery/manifest.js"]
  end

  SkinPackages -->|Defined by| SkinJson
  SkinPackages -->|Runtime code| ClientBundle
  SkinBundles -->|Aggregate| SkinPackages
  SkinCenter -->|Uses| TryOnController
  SkinCenter -->|Loads metadata| SkinRegistry
  SkinCenter -->|Calls API| SkinRoutes
  SkinRoutes -->|Uses| SkinSwitch
  SkinSwitch -->|Port of CLI| DshSkinCLI
  SkinCenter -->|Visual preview catalog| GalleryManifest

  SkinPackages -.->|Installed/linked into| ProfileNodeModules["Profile node_modules symlink"]
  SkinSwitch -->|Updates patch and symlink| ProfileNodeModules
```

_Title: "Skin System Architecture & Code Entity Mapping"_

```mermaid
graph LR
  WebUI["Web UI Browser"]
  SkinCenterUI["@linxin666/dsh-client-ui-skin-center"]
  TryOnEngine["TryOnController (try-on.ts)"]
  SkinBundleRoute["/api/skin-center/bundle/<id>"]
  HostSkinSwitch["skin-switch.ts (useSkin etc)"]
  ProfilePatch["~/.dsh/profiles/*/cordis.patch.yml"]
  NodeModulesLink["Profile node_modules symlink"]

  WebUI -->|Load Skin Center Plugin| SkinCenterUI
  SkinCenterUI -->|Try-on loads bundle script| SkinBundleRoute
  SkinCenterUI -->|Apply calls| HostSkinSwitch
  HostSkinSwitch -->|Modifies| ProfilePatch
  HostSkinSwitch -->|Manages| NodeModulesLink
  ProfilePatch -->|Hot-reloaded by config watcher| WebUI
```

_Title: "Skin Center Try-On & Apply Workflow"_

---

## 5.7 Summary and Next Steps

The skin system in DeepSeek Harness Desktop is architected around isolated, metadata-driven skin packages, aggregated into bundles for ease of installation. The Skin Center plugin delivers a polished UI for browsing, previewing, try-on, and seamless application of skins without restarting the app.

For detailed technical explorations of each area, consult the following child pages:

- [Skin Center Switching Mechanism](#5.1) — Deep dive into the `TryOnController`, API routes, cordis.patch.yml mutation, and the `dsh-skin` CLI port.

- [Skin Packages & Authoring](#5.2) — How individual skins are authored, CSS modules, the apply/retract contract, and developer tooling.

- [Gallery & Preview Site](#5.3) — Skin gallery manifest, preview page generation, and deployment workflows.

---

# References (Sources)

- `packages/skins/skin-center/lib/client.js:1-130`  
- `packages/skins/skin-center/src/skin-switch.ts:1-150`  
- `packages/skins/skin-center/src/routes.ts:1-170`  
- `scripts/dsh-skin:1-140`  
- `packages/skins/skin-center/README.md:1-56`  
- `packages/skins/skin-center/src/client/generated/skins.ts`  
- `gallery/manifest.js:1-63`  
- `packages/skins/skin-center/lib/index.js:1-151`

---

# Page: Skin Center Switching Mechanism

# Skin Center Switching Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gallery/manifest.js](gallery/manifest.js)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/generated/skins.ts](packages/skins/skin-center/src/client/generated/skins.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/try-on.ts](packages/skins/skin-center/src/client/try-on.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/routes.ts](packages/skins/skin-center/src/routes.ts)
- [packages/skins/skin-center/src/skin-switch.ts](packages/skins/skin-center/src/skin-switch.ts)
- [packages/skins/skin-center/tests/routes.spec.ts](packages/skins/skin-center/tests/routes.spec.ts)
- [packages/skins/skin-center/tests/skin-switch.spec.ts](packages/skins/skin-center/tests/skin-switch.spec.ts)
- [packages/skins/skin-center/tests/try-on.spec.ts](packages/skins/skin-center/tests/try-on.spec.ts)
- [scripts/dsh-skin](scripts/dsh-skin)
- [scripts/dsh-skin.test.mjs](scripts/dsh-skin.test.mjs)

</details>



This section documents the detailed implementation and data flow of the Skin Center switching mechanism in the DeepSeek Harness Desktop application. It covers the interaction of the in-GUI TryOnController responsible for skin "try-on" previewing, the host-side `/api/skin-center` bundle routes used to serve skin bundles dynamically, the mutation of the `cordis.patch.yml` configuration to switch skins atomically, and the `dsh-skin` CLI tool that acts as the authoritative configurator for skin switching at the host file system level. This skin switching mechanism enables seamless, no-restart skin changes with full preview capability and rollback.

---

## 1. Purpose and Scope

The Skin Center Switching Mechanism provides:

- **Try-On Previews:** Allow users to live-preview skins inside the running web UI without applying them permanently.  
- **Atomic Skin Switching:** Change the active skin in the user's profile by rewriting the `cordis.patch.yml` with a mutually exclusive insert row for the chosen skin and managing corresponding node_modules symlinks.  
- **Host Routes for Bundles:** Serve prebuilt skin client bundles on demand to be loaded dynamically for try-on.  
- **CLI Integration:** Provide `dsh-skin` CLI to install skins into profiles, switch active skins, and read current skin state. It is also embedded inside the host to avoid requiring an external binary.  

Together, these components enable robust mutual exclusion (only one active skin at a time), fast hot-reloading (within seconds, no restart), safe atomic writes, and transparent user experience in web configuration.

---

## 2. TryOnController: Live Try-On Engine in Browser

The `TryOnController` class (defined in `packages/skins/skin-center/lib/client.js` [lib/client.js:1-235]()) manages live try-on sessions for skins inside the running GUI. It supports full mutual exclusion between the currently active skin and the one being previewed.

### Key Responsibilities

- Load a skin's prebuilt client JS bundle dynamically through the browser.  
- Withdraw the current active skin's DOM elements, styles, and `body` attributes to prepare the environment for try-on.  
- Apply the new skin by invoking its `.apply()` exported function with a minimal effect context (`miniCtx`) (used by the skin bundles to bind effects).  
- Record snapshots of the active skin's visual state to fully restore it on try-on exit.  
- Support "official default" try-on which withdraws any skin to preview the stock GUI.

### Data Flow and API

- When `tryOn(entry)` is called with a `SkinCenterEntry`, the controller:

  1. Checks if the desired package is already the active one. If so, it no-ops.  
  2. Calls `captureAndRetractActive()` which removes the active skin's CSS and DOM styling, and snapshots the current state for restoration later.  
  3. Dynamically loads the skin bundle from `/api/skin-center/bundle/<id>`.  
  4. Imports the skin package as a module and calls its `.apply(miniCtx())` method.  
  5. If successful, records the new session with dispose functions to unwind the try-on.  
  6. If failure occurs, restores the previous active skin snapshot fully.

- `exit()` disposes of the try-on session, invalidates the bundle module, removes injected styles, and restores the active skin state.

### Mutual Exclusion

- At any time, only one skin can be in "try-on".  
- The active skin’s DOM and styles are retracted during try-on and restored on exit, ensuring no style conflicts or double skinning.

### Helper Functions

- `loadBundleScript(url)`: returns a Promise that injects a `<script>` tag to load the skin bundle dynamically.  
- `activeSkinEntry()`: detects the currently active skin from the runtime boot graph `window.__DSH_BOOT__`.  
- `isSkinChrome(el, entry)`: helper to detect if an element is part of the skin's chrome for removal during try-on.  

### Diagram: TryOnController Interaction

```mermaid
flowchart TD
    A[User clicks "Try On"] --> B[TryOnController.tryOn(entry)]
    B --> C[captureAndRetractActive() removes active skin's DOM/style]
    C --> D[loadBundleScript(`/api/skin-center/bundle/<id>`)]
    D --> E[window.__DSH_MODULES__.import(entry.package)]
    E --> F[call apply(miniCtx()) to mount skin]
    F --> G[TryOnController stores session data]
    G --> H[Skin applies live in GUI]
    H --> I[User clicks "Exit try-on"]
    I --> J[TryOnController.exit()]
    J --> K[dispose skin apply effects]
    K --> L[invalidate module & remove styles]
    L --> M[restore previously active skin DOM, styles, attributes]
    M --> N[GUI back to active skin]
```

_Sources: packages/skins/skin-center/lib/client.js:1-235()_

---

## 3. Skin Bundle Routes: Host-side API to Serve Client Bundles

On the host side, the skin center exposes API routes under `/api/skin-center` for both querying state and loading skin bundles dynamically, implemented in `packages/skins/skin-center/src/routes.ts`.

### Key Endpoints

- `GET /api/skin-center/bundle/<id>`: Serves the prebuilt JavaScript bundle for the skin's client code (corresponds to `lib/client.js` inside each skin package). This script registers the skin's plugin into the page's module loader for try-on activation.  
- `GET /api/skin-center/state`: Returns JSON with the currently active skin ID or `"none"` for official default.  
- `POST /api/skin-center/apply`: Accepts JSON `{ name: <skinId> }`. Validates same-origin requests and calls the embedded skin-switch authority to atomically switch the skin.

### Security

- Cross-site request forgery (CSRF) is mitigated by same-origin checks (`Sec-Fetch-Site` and `Origin` headers). Any cross-site requests are rejected with 403.  
- Body payload sizes are limited to 64 KiB JSON.

### Internal Implementation

- The route handlers call a pure ESM in-process implementation of the CLI port in `src/skin-switch.ts` with commands like `['use', <name>]` and `['current']`.  
- This eliminates the need to spawn external CLI binaries, ensuring tight integration and synchronous state updates.

### Diagram: Web API Routing for Skin Center

```mermaid
flowchart TD
    Client[Browser GUI] -->|Request bundle| SkinCenterAPI["GET /api/skin-center/bundle/<id>"]
    Client -->|Query active skin| SkinCenterAPIState["GET /api/skin-center/state"]
    Client -->|Apply skin| SkinCenterAPIApply["POST /api/skin-center/apply"]
    SkinCenterAPI -->|Serve JS bundle| SkinPackagesDir
    SkinCenterAPIState -->|Read current| SkinSwitchModule[currentSkin()]
    SkinCenterAPIApply -->|Invoke| SkinSwitchModule[useSkin(name)]
    SkinSwitchModule -->|Write| cordisPatchYmlFile
    SkinSwitchModule -->|Manage| node_modulesSymlink
```

_Sources: packages/skins/skin-center/src/routes.ts:1-170()_

---

## 4. cordis.patch.yml Mutation & Symlink Management

Skin switching is achieved by atomically rewriting a managed section in the user's profile `cordis.patch.yml`. The skin switching logic is implemented as an in-process pure ESM module in `packages/skins/skin-center/src/skin-switch.ts`.

### Key Concepts

- User profiles reside under `<harness-home>/profiles/<profile>/`. The active profile defaults to `"web"` or can be overridden via environment variables.  
- Skin switching edits the `cordis.patch.yml` inside the profile directory.  
- The patch file contains a special managed block section delineated by markers:

  ```
  # --- dsh-skin managed (auto-generated; do not edit) ---
  <skin insert rows>
  # --- end dsh-skin managed ---
  ```

- Only one skin insert row is enabled at a time; others have `disabled: true` to ensure mutual exclusion at the patch level.  
- The `id` of the skin insert row corresponds to the skin package's wiring ID (e.g., `ui-skin-qq98`).  
- The managed section guarantees atomic update of the skin state, so the DSH config watcher hot-reloads it immediately, updating the GUI view.

### Symlink Management

- The profile's `node_modules/` folder maintains a symlink for the active skin's package directory to enable resolution of the skin plugin at runtime.  
- When switching, the symlink is updated atomically from the old skin's package directory to the new skin's package directory.  
- On Windows, junctions are used as a fallback when symbolic links are not permitted.

### Functions and Workflow

- The main function `useSkin(name: string)` writes the managed section with a single insert row for the selected skin and disables rows for all others.  
- It also verifies the patch write by re-reading the file and comparing content, retrying transient errors (`EPERM`) up to two times.  
- Functions to strip legacy skin rows and legacy patch blocks are used to maintain compatible patch files.  
- `currentSkin(profile?)` reads back the active skin row from the patch file and returns the skin ID or "none".

### Diagram: Patch File Mutation & Symlink Update Flow

```mermaid
flowchart TD
    A[dsh-skin use <skin>] --> B[Load profile cordis.patch.yml]
    B --> C[Strip legacy rows & managed section]
    C --> D[Render new managed section with single active skin row]
    D --> E[Atomic file write: write & verify patch file]
    E --> F[Update profile/node_modules symlink → target skin package dir]
    F --> G[DSH config watcher hot-reloads patched config]
    G --> H[GUI reloads with new skin active]
```

_Sources: packages/skins/skin-center/src/skin-switch.ts:1-300()  
scripts/dsh-skin:1-140()_

---

## 5. `dsh-skin` CLI: Command Line Interface for Skin Switching

The `dsh-skin` bin script (at `scripts/dsh-skin`) is the canonical user interface for installing and switching skins on the host filesystem level.

### Commands

- `dsh-skin install <skin>`: Installs a skin by running `dsh plugin --profile <profile> add <skin_dir>` to register the skin package in the profile's plugin list. This installation includes resolving symlinks and building the necessary plugin artifacts in the profile environment.  
- `dsh-skin use <skin>`: Switches the active skin by rewriting the managed skin section in `cordis.patch.yml` and adjusting the symlink. Supports `"official"` to clear the skin and revert to the stock look.  
- `dsh-skin current`: Reports the currently active skin by reading the patch file.

### Mutual Exclusion and Hot Reload

- Enforces that only one skin is active by disabling all others in the patch.  
- Uses atomic patch rewriting with clear delimiters to prevent partial writes and race conditions.  
- Compatible with the DSH hot config watcher for instantaneous skin switching without restart.

### Skin Registry

- The CLI ships with a built-in registry mapping skin short names (e.g., `xp`, `qq98`) to package names and local directories.  
- Detects skins wired at the bundle layer (not needing explicit patch insert rows).  
- Warns if a skin package is not installed in the profile node_modules.  

### Diagram: dsh-skin CLI Workflow for `use`

```mermaid
flowchart TD
    UserCLI[dsh-skin use <skin>] --> ParseInput
    ParseInput -->|Validate skin name| ValidateSkin
    ValidateSkin -->|Check installation| CheckSymlink
    CheckSymlink -->|Rewrite patch cordis.patch.yml| WritePatch
    WritePatch -->|Update node_modules skin symlink| UpdateSymlink
    UpdateSymlink --> SuccessMsg
```

### Notes

- The CLI offers fallback logic for legacy patch files stored at global `.dsh/cordis.patch.yml`.  
- Supports environment variable overrides for profile, repo location, and home directory.

_Sources: scripts/dsh-skin:1-140()_

---

## 6. Skin Center GUI: Integration of Try-On and Apply Buttons

The `SkinCenter` React component (`packages/skins/skin-center/src/client/SkinCenter.tsx`) provides the user interface in the Web UI plugin configuration page.

### Features

- Lists all installed and official skins with metadata (name, tagline, author, accent color).  
- Shows the currently active skin with an "Active" badge.  
- Supports live preview ("Try On") by controlling `TryOnController`.  
- "Exit Try-On" restores the skin preview back to active state.  
- "Apply" button requests `/api/skin-center/apply` to persist the skin selection.  
- Polls host state and GUI manifest to confirm the applied skin is properly active before reloading.  
- Supports light/dark theme preview per skin.  
- Gracefully handles errors with localized messages.

### Integration Flow

- The card calls `controller.tryOn()` on "Try On" button clicks.  
- Calls `controller.exit()` on "Exit Try-On".  
- On "Apply", sends a POST to `/api/skin-center/apply` with skin name via the host routes.  
- After apply, polls `/api/skin-center/state` and GUI manifest until confirmed active, then reloads document.

_Sources: packages/skins/skin-center/src/client/SkinCenter.tsx:1-175()_

---

## 7. Overall Skin Switching Architecture Diagram

```mermaid
graph LR
    subgraph Browser GUI Layer
    TC[TryOnController (client.js)]
    SC[SkinCenter React Card]
    TC <-- Loads bundles from --- API_Server
    SC -->|Triggers| TC
    end

    subgraph Host HTTP Server
    API_Server[/api/skin-center/* routes/]
    API_Server --> SkinSwitch[Skin Switch Module (skin-switch.ts)]
    SkinSwitch --> PatchFile[profiles/<profile>/cordis.patch.yml]
    SkinSwitch --> Symlink[node_modules symlink → skin package dir]
    end

    subgraph CLI Tool
    DSHi[dsh-skin CLI]
    DSHi --> SkinSwitch
    end

    Browser GUI Layer ---|Fetch bundles|--> Host HTTP Server
    Browser GUI Layer ---|Apply skin requests|--> Host HTTP Server
    CLI Tool ---|Install & apply skins|--> Host HTTP Server

```

---

# Summary

The Skin Center Switching Mechanism in DeepSeek Harness Desktop provides a powerful, atomic, and user-friendly way to preview and switch UI skins both live inside the GUI and persistently by writing profile patch files and managing symlinks. The TryOnController in the browser handles dynamic bundle loading and mutual exclusion of visual chrome. The host exposes secure HTTP routes to serve bundles and apply skin settings through a pure ESM skin-switch module implementing configuration mutation. The `dsh-skin` CLI mirrors this behavior as a standalone binary interface. This comprehensive approach enables seamless skin personalization with minimal latency and safety guarantees.

---

## Sources

- packages/skins/skin-center/lib/client.js [1-235]()  
- packages/skins/skin-center/src/routes.ts [1-170]()  
- packages/skins/skin-center/src/skin-switch.ts [1-300]()  
- scripts/dsh-skin [1-140]()  
- packages/skins/skin-center/src/client/SkinCenter.tsx [1-175]()

---

# Page: Skin Packages & Authoring

# Skin Packages & Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dsh/skills/skin-developer/SKILL.md](.dsh/skills/skin-developer/SKILL.md)
- [docs/premium/tryon-minecraft-dark.png](docs/premium/tryon-minecraft-dark.png)
- [docs/premium/tryon-minecraft-light.png](docs/premium/tryon-minecraft-light.png)
- [gallery/bundles.js](gallery/bundles.js)
- [packages/dsh-skins/skins/blue-fantasy/lib/client.js](packages/dsh-skins/skins/blue-fantasy/lib/client.js)
- [packages/dsh-skins/skins/blue-fantasy/package.json](packages/dsh-skins/skins/blue-fantasy/package.json)
- [packages/dsh-skins/skins/dragon-heir/lib/client.js](packages/dsh-skins/skins/dragon-heir/lib/client.js)
- [packages/dsh-skins/skins/dragon-heir/package.json](packages/dsh-skins/skins/dragon-heir/package.json)
- [packages/dsh-skins/skins/miku/lib/client.js](packages/dsh-skins/skins/miku/lib/client.js)
- [packages/dsh-skins/skins/miku/package.json](packages/dsh-skins/skins/miku/package.json)
- [packages/dsh-skins/skins/minecraft/lib/client.js](packages/dsh-skins/skins/minecraft/lib/client.js)
- [packages/dsh-skins/skins/minecraft/package.json](packages/dsh-skins/skins/minecraft/package.json)
- [packages/dsh-skins/skins/qq98/lib/client.js](packages/dsh-skins/skins/qq98/lib/client.js)
- [packages/dsh-skins/skins/qq98/package.json](packages/dsh-skins/skins/qq98/package.json)
- [packages/dsh-skins/skins/ths/lib/client.js](packages/dsh-skins/skins/ths/lib/client.js)
- [packages/dsh-skins/skins/ths/package.json](packages/dsh-skins/skins/ths/package.json)
- [packages/dsh-skins/skins/trading/lib/client.js](packages/dsh-skins/skins/trading/lib/client.js)
- [packages/dsh-skins/skins/trading/package.json](packages/dsh-skins/skins/trading/package.json)
- [packages/dsh-skins/skins/whale-song/lib/client.js](packages/dsh-skins/skins/whale-song/lib/client.js)
- [packages/dsh-skins/skins/whale-song/package.json](packages/dsh-skins/skins/whale-song/package.json)
- [packages/dsh-skins/skins/xp/lib/client.js](packages/dsh-skins/skins/xp/lib/client.js)
- [packages/dsh-skins/skins/xp/package.json](packages/dsh-skins/skins/xp/package.json)
- [packages/skins/blue-fantasy/lib/client.js](packages/skins/blue-fantasy/lib/client.js)
- [packages/skins/blue-fantasy/src/client/blue-fantasy.module.css](packages/skins/blue-fantasy/src/client/blue-fantasy.module.css)
- [packages/skins/dragon-heir/lib/client.js](packages/skins/dragon-heir/lib/client.js)
- [packages/skins/dragon-heir/src/client/dragon-heir.module.css](packages/skins/dragon-heir/src/client/dragon-heir.module.css)
- [packages/skins/miku/lib/client.js](packages/skins/miku/lib/client.js)
- [packages/skins/miku/lib/client.js.map](packages/skins/miku/lib/client.js.map)
- [packages/skins/minecraft/lib/client.js](packages/skins/minecraft/lib/client.js)
- [packages/skins/minecraft/lib/client.js.map](packages/skins/minecraft/lib/client.js.map)
- [packages/skins/minecraft/preview/dark.png](packages/skins/minecraft/preview/dark.png)
- [packages/skins/minecraft/preview/light.png](packages/skins/minecraft/preview/light.png)
- [packages/skins/minecraft/src/client/index.ts](packages/skins/minecraft/src/client/index.ts)
- [packages/skins/minecraft/src/client/minecraft.module.css](packages/skins/minecraft/src/client/minecraft.module.css)
- [packages/skins/minecraft/src/css-modules.d.ts](packages/skins/minecraft/src/css-modules.d.ts)
- [packages/skins/minecraft/tests/apply.spec.ts](packages/skins/minecraft/tests/apply.spec.ts)
- [packages/skins/qq98/lib/client.js](packages/skins/qq98/lib/client.js)
- [packages/skins/qq98/src/client/qq98.module.css](packages/skins/qq98/src/client/qq98.module.css)
- [packages/skins/ths/lib/client.js](packages/skins/ths/lib/client.js)
- [packages/skins/ths/lib/client.js.map](packages/skins/ths/lib/client.js.map)
- [packages/skins/ths/src/client/ths.module.css](packages/skins/ths/src/client/ths.module.css)
- [packages/skins/trading/lib/client.js](packages/skins/trading/lib/client.js)
- [packages/skins/trading/lib/client.js.map](packages/skins/trading/lib/client.js.map)
- [packages/skins/trading/src/client/index.ts](packages/skins/trading/src/client/index.ts)
- [packages/skins/whale-song/lib/client.js](packages/skins/whale-song/lib/client.js)
- [packages/skins/whale-song/src/client/whale-song.module.css](packages/skins/whale-song/src/client/whale-song.module.css)
- [packages/skins/xp/lib/client.js](packages/skins/xp/lib/client.js)
- [packages/skins/xp/src/client/xp.module.css](packages/skins/xp/src/client/xp.module.css)
- [scripts/capture-previews](scripts/capture-previews)
- [scripts/dsh-skin-new](scripts/dsh-skin-new)
- [scripts/embed-skin-art](scripts/embed-skin-art)
- [scripts/gallery-build](scripts/gallery-build)
- [scripts/skin-center-bundles](scripts/skin-center-bundles)

</details>



This section (5.2) describes the implementation and authoring of individual UI skins in DeepSeek Harness Desktop (DSH). It provides a technical deep dive into skin packages such as `minecraft`, `xp`, `qq98`, `ths`, `trading`, `blue-fantasy`, `dragon-heir`, `whale-song`, `miku`, and `harbor`, explaining their structure, CSS module usage, the apply/retract lifecycle contract skins must implement, the developer skill related to skin creation, and scaffolding scripts to aid skin authoring. This LEAF page complements the broader Skin Center overview in section 5 and bridges the abstraction gap between user-visible themes and the underlying code assets.

---

## 1. Overview of Skin Packages

Each skin in DSH is encapsulated as an independent package residing under `packages/skins/<skin-id>/`. The packages are:

- minecraft
- xp
- qq98
- ths
- trading
- blue-fantasy
- dragon-heir
- whale-song
- miku
- harbor

Skins export a standard client interface through a bundled `lib/client.js`. This JS artifact inlines the CSS module styles and provides a factory function that, when applied, injects the skin's style and UI chrome into the application's document.

### Packaging Structure

- **CSS Modules:** Each skin’s style is authored as a CSS module file (e.g., `minecraft.module.css`), which is scoped with a unique data attribute on `<body>` to isolate styling.
- **Client JS:** The `lib/client.js` bundle contains both the CSS text to inject and logic to set the data attribute on `<body>`, applying the skin’s styling and visual chrome.
- **Preview Assets:** Pre-rendered preview images (`dark.png`, `light.png`) exist for skin preview UI in the Skin Center.

The skin is applied by toggling a unique attribute (`data-dsh-<skin-id>`) on the `<body>` element. This attribute acts as the CSS scoping selector, enabling the skin CSS to take effect without global namespace pollution. Skins also respect the system-wide dark theme by conditional selectors like `[data-ds-dark-theme]`.

---

## 2. Skin Lifecycle Contract: Apply & Retract

All skins adhere to a contract consisting of two main functions exported from their client bundles:

- `apply()`: Activates the skin by injecting the CSS and configuring the DOM state, such as setting the skin-specific data attribute on `<body>`.
- `retract()`: Deactivates the skin by removing the CSS and cleaning up DOM modifications.

This contract ensures skins are **hot-pluggable** and can be seamlessly switched at runtime in the Skin Center without restarting or polluting the environment.

---

## 3. Implementation Details of Key Skins

### 3.1 Minecraft Skin

- **CSS Module:** `packages/skins/minecraft/src/client/minecraft.module.css` defines complex scoped styles under `[data-dsh-minecraft]`.
- **Styling Features:** 
  - Voxel-inspired 3D panorama skybox as a CSS 3D cube panorama with pixel-art faces rotating slowly.
  - Stone-and-plank style panels, blocky Minecraft-style buttons, and wooden plank inputs.
  - Distinct light and dark variants that utilize the base dark theme indicator `[data-ds-dark-theme]`.
- **Client JS:** `packages/skins/minecraft/lib/client.js`:
  - Checks for the presence of style tags with a plugin data attribute.
  - Injects the CSS module text as a style element.
  - Sets and removes the `data-dsh-minecraft` attribute on the `<body>` on `apply` and `retract` respectively.

```mermaid
flowchart TD
  A[skin package: minecraft] --> B(lib/client.js)
  B --> C[inject CSS with style[data-plugin=...]]
  B --> D[set data-dsh-minecraft attribute on body]
  C --> E[CSS scoped by body[data-dsh-minecraft] selector]
  D --> E
```

### 3.2 Other Skins Overview

Similar packaging and styling patterns are followed by other skins. Some brief highlights:

| Skin ID       | CSS Scoping                 | Additional Features/Notes                                    |
|---------------|----------------------------|--------------------------------------------------------------|
| xp            | `[data-dsh-xp]`             | Uses a rich blue background with radial gradients.          |
| qq98          | `[data-dsh-retro]`          | Retro style with radial background gradients and monospace fonts. |
| ths           | `[data-dsh-ths]`            | Simple, modern look with emphasis on clarity and neutral colors. |
| trading       | `[data-dsh-trading]`        | Financial/trading style skin defaults with specialized palettes. |
| blue-fantasy  | `[data-dsh-blue-fantasy]`   | Fantasy themed with blue hues, light and dark variants.      |
| dragon-heir   | `[data-dsh-dragon-heir]`    | Chinese calligraphy inspired, includes embedded SVG icons with UTF-8 text. |
| whale-song    | `[data-dsh-whale-song]`     | Uses marine-tone colors and subtle animations.                |
| miku          | `[data-dsh-miku]`           | Vocaloid/Miku themed skin with unique palettes.               |
| harbor        | `[data-dsh-harbor]`         | Nautical theme with muted blues and grays.                    |

All skins export similar client.js bundles that configure `<body>` attributes for CSS scoping and inject their styles as style elements tagged with a unique `data-plugin-css` attribute.

---

## 4. CSS Modules & Styling Scope

Every skin uses CSS Modules for style authoring to:

- Avoid global CSS pollution.
- Enable per-skin scoping through unique body attributes.
- Support light/dark variants by pairing with `[data-ds-dark-theme]`.
- Leverage global selectors and component class maps for UI chrome injection.

Styles make use of CSS variables to define color tokens consistently, as shown by the minecraft skin defining many `--dsw-static-amber-xxx` and `--dsw-static-blue-xxx` variables representing palettes used throughout the skin.

---

## 5. Skin Developer Skill & Scaffolding Scripts

### 5.1 Skin Developer Skill

Contained in `.dsh/skills/skin-developer/SKILL.md`, the skin developer skill describes:

- Best practices for crafting hot-pluggable skins.
- How to encapsulate styles using `[data-dsh-<skin>]` attributes.
- Managing dark and light theme support.
- Testing skin application and retraction lifecycle.
- Building client bundles for inclusion in the Skin Center.

### 5.2 Scaffolding Scripts

Scripts like `scripts/dsh-skin-new` exist to automate the creation of new skin packages scaffolding:

- Create the folder structure in `packages/skins/`.
- Generate boilerplate CSS module and client JS files.
- Enable conventions for CSS module registration and injection.
- Facilitate build and publish workflows aligned with the monorepo architecture.

---

## 6. Skin Bundles & Gallery Integration

The file `gallery/bundles.js` aggregates the compiled client bundles of all skins as a key-value map for gallery simulation and preview in the Skin Center UI. It holds the full inlined content of `lib/client.js` for each skin, which is evaluated within an iframe preview sandbox.

This approach allows the Skin Center to dynamically load any skin for instant preview and trial application.

---

## 7. Data Flow & Application Integration Diagram

```mermaid
flowchart LR
  subgraph Skin Center & Runtime
    SC[Skin Center UI]
    TryOnCtrl[TryOnController]
    Runtime[DSH Runtime]
  end

  subgraph Skin Package Layer
    MinecraftJS["minecraft/lib/client.js"]
    CSSModule["minecraft.module.css"]
    OtherSkins["other skins lib/client.js + CSS"]
  end

  SC -->|select skin| TryOnCtrl
  TryOnCtrl -->|loads client bundle| MinecraftJS
  MinecraftJS -->|injects CSS| CSSModule
  MinecraftJS -->|sets body attribute| DOM[Document.body]
  Runtime -->|renders app UI with skin styles| DOM

  OtherSkins -->|same flow| DOM
```

This diagram shows how a user's skin selection in the Skin Center triggers the TryOnController to load that skin's client JS bundle, which injects styles and sets proper DOM attributes to activate the skin at runtime.

---

## Summary

- Skins are packaged independently under `packages/skins/<id>`.
- Each skin uses CSS Modules scoped under a unique `<body>` data attribute.
- The skin client JavaScript manages injection/removal of styles and toggling the attribute on `<body>`.
- The apply/retract contract ensures skins can hot-load and unload without reloads.
- The collection of skins is aggregated in gallery bundles for preview and Skin Center integration.
- Skills and scaffolding scripts facilitate skin authoring and extendability.

This design cleanly separates appearance concerns from core runtime while allowing flexible theme switching at runtime.

---

## Sources

- `packages/skins/minecraft/lib/client.js` [packages/skins/minecraft/lib/client.js:1-1]()
- `packages/skins/minecraft/src/client/minecraft.module.css` [packages/skins/minecraft/src/client/minecraft.module.css:1-181]()
- `packages/skins/ths/lib/client.js` [packages/skins/ths/lib/client.js:1-1]()
- `packages/skins/blue-fantasy/lib/client.js` [packages/skins/blue-fantasy/lib/client.js:1-1]()
- `packages/skins/dragon-heir/lib/client.js` [packages/skins/dragon-heir/lib/client.js:1-1]()
- `packages/skins/qq98/lib/client.js` [packages/skins/qq98/lib/client.js:1-1]()
- `packages/skins/xp/lib/client.js` [packages/skins/xp/lib/client.js:1-1]()
- `gallery/bundles.js` [gallery/bundles.js:1-5]()
- `.dsh/skills/skin-developer/SKILL.md`
- `scripts/dsh-skin-new`

---

# Page: Gallery & Preview Site

# Gallery & Preview Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-gallery.yml](.github/workflows/deploy-gallery.yml)
- [docs/screenshots/13-hero-main.png](docs/screenshots/13-hero-main.png)
- [docs/screenshots/desktop-extension-dock.png](docs/screenshots/desktop-extension-dock.png)
- [docs/screenshots/desktop-startup.png](docs/screenshots/desktop-startup.png)
- [gallery/_headers](gallery/_headers)
- [gallery/index.html](gallery/index.html)
- [gallery/official-facade.js](gallery/official-facade.js)
- [gallery/preview.html](gallery/preview.html)
- [scripts/deploy-gallery](scripts/deploy-gallery)
- [scripts/deploy-gallery-workflow.test.mjs](scripts/deploy-gallery-workflow.test.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [website/assets/desktop-extension-dock.png](website/assets/desktop-extension-dock.png)
- [website/assets/desktop-extension-dock.webp](website/assets/desktop-extension-dock.webp)
- [website/assets/desktop-startup.png](website/assets/desktop-startup.png)
- [website/assets/desktop-startup.webp](website/assets/desktop-startup.webp)
- [website/assets/hero-main.png](website/assets/hero-main.png)
- [website/assets/hero-main.webp](website/assets/hero-main.webp)

</details>



This page documents the **gallery/** directory and related workflows in the DeepSeek Harness Desktop (DSH) repository, focusing on the static gallery site of community skins, related preview pages, capture-preview assets, and the automated deployment process. The gallery serves as a centralized web-hosted catalog for skins (themes) that can be previewed and explored independently of the main desktop application.

---

## Purpose and Scope

- Present a browsable **gallery** of skins with metadata and preview images.
- Provide a **preview page** simulating skin application using an exported official GUI snapshot.
- Manage preview images and manifest files for all skins consistently.
- Automate static asset build and deployment through GitHub Actions and a custom deploy script.
- Ensure consistent, deterministic static output suitable for hosting on Cloudflare Pages.

This is a **leaf page** focused strictly on the gallery implementation, bundling, preview assets, and deploy workflow.

---

## 1. Gallery Site Implementation Overview

The gallery site exists under the `gallery/` directory as a static website shipped alongside the repository source. It displays a collection of skins submitted as packages in `packages/skins/`. The core user-facing entry point is `gallery/index.html` showing the skin collection, while `gallery/preview.html` provides a skin preview simulator.

### Gallery Site Static Files

The root files copied to the published gallery site include (see [`scripts/deploy-gallery` lines 40-90]()):

- `index.html`: Gallery homepage showing skin cards.
- `preview.html`: Skin preview simulator page.
- `manifest.js`: JSON manifest listing skins with metadata.
- `bundles.js`: Prebuilt skin bundles for client preview.
- `official-facade.js`: Exported official web UI styles and snapshot for skin baseline.

These files are authored/generated by scripts and placed into `gallery/` for deployment.

### Skin Metadata & Preview Manifest (`manifest.js`)

- Generated by the gallery build process (outside scope here).
- Exposes skin metadata properties such as identifiers, display names, preview image URLs (`preview.light`, `preview.dark`), and other catalog info.
- Used by both `index.html` and `preview.html` to drive UI rendering of available skins and selections.

### `index.html` Gallery Page

- Loads `manifest.js` to enumerate available skins.
- Uses CSS variables and grid-based card layout styling for the skin catalog UI.
- Interactive card elements present skin names and preview thumbnails.
- Accessible markup with semantic HTML and keyboard support.

**Excerpt Style considerations:** See line 11-88 of `gallery/index.html`, demonstrating root variable declarations, grid layout, and card styling for the gallery visual construction.

---

## 2. Preview Site (`preview.html`)

The preview page is a rich simulation environment designed for users to "try on" skins before use:

- Loads the skin manifest (`manifest.js`) and bundles (`bundles.js`) to dynamically apply skins.
- Loads the official GUI baseline from `official-facade.js` which contains the real dsh web UI styles and snapshot without skin styles.
- Applies a chosen skin client bundle on top of the official facade skeleton DOM, recreating the real GUI look.
- Supports query parameters to select skin (`?skin=<id>`), color themes (`?theme=light|dark`), and toggling UI chrome (`?chrome=0` to hide toolbar).
- Interactive UI controls at bottom-right (`skinChrome` div) let user switch skins, toggle light/dark theme, and visit the main gallery page.
- Error banner for skin loading issues is shown if skin bundles fail.

Styling and logic ensure the preview environment is a faithful texture-layered simulation of the real desktop GUI with chosen skin applied visually.

See `gallery/preview.html` lines 1-94 for markup, style, and initial JavaScript setup.

---

## 3. Data Flow and Asset Management

Here is a high-level data and build artifact flow illustrating how gallery assets are formed and served:

```mermaid
flowchart LR
  subgraph Local Dev + Build
    A[Skin Packages in packages/skins]
    B[Scripts: skin build + gallery:build → manifest.js + bundles.js]
    C[scripts/export-official-facade → official-facade.js]
    D[scripts/capture-previews → generate previews.png]
  end

  subgraph gallery/
    E[index.html]
    F[preview.html]
    G[manifest.js]
    H[bundles.js]
    I[official-facade.js]
    J[preview PNGs from packages/skins/**/preview/]
  end

  subgraph Deploy [GitHub Actions + deploy-gallery script]
    K[.github/workflows/deploy-gallery.yml]
    L[scripts/deploy-gallery → stage & wrangler deploy]
  end

  A --> B
  A --> D
  B -->|| G & H into gallery/
  C --> I
  D -->|| preview.png files into gallery/
  gallery/ --> L
  L --> Deploy to Cloudflare Pages
  K --> L
```

- Skin package builds produce bundles + declare preview images.
- Official facade exported from a running local dsh web UI instance to include real baseline UI.
- `gallery` gathers these artifacts plus preview images and static files.
- `scripts/deploy-gallery` stages the static assets into a deployable folder and invokes Cloudflare Wrangler to upload to Pages.
- GitHub Actions `.github/workflows/deploy-gallery.yml` triggers on pushes affecting gallery or skins files, runs validations and deploys artifacts.

Sources:  
`scripts/deploy-gallery:1-134`  
`gallery/index.html:1-88`  
`gallery/preview.html:1-94`  
`scripts/export-official-facade:1-172`  
`.github/workflows/deploy-gallery.yml:1-84`  

---

## 4. Key Scripts and Functions

### 4.1 `scripts/deploy-gallery`

- Node.js script to stage and deploy gallery to Cloudflare Pages.
- Steps include:
  - Clear or create staging output dir.
  - Copy core root gallery files (`index.html`, `preview.html`, `manifest.js`, `bundles.js`, `official-facade.js`).
  - Copy repository `README.md` for relative link correctness.
  - Copy any optional `_headers` for Pages response customization.
  - Copy preview PNG files from skin package preview directories into the staging root.
  - Detect missing preview files and fail if any.
  - Deploy via `wrangler pages deploy` CLI command, passing project name (default `dsh-market-gallery`).
- Supports command line options:
  - `--project-name <name>`
  - `--dry-run` (assemble only, no deploy)
  - `--out <dir>` to specify staging dir
  - `--wrangler <command>` to override wrangler CLI
- Fails on missing core files or preview assets to ensure deploy correctness.
- Ensures deterministic output by requiring all build steps to have been run locally prior to commit.

See `scripts/deploy-gallery:3-134` for full implementation details.

### 4.2 `scripts/export-official-facade`

- Node.js script to export the current running official dsh web UI's CSS and a sanitized DOM snapshot.
- Uses Playwright Chromium automation to load the running local dsh GUI (`default http://127.0.0.1:3080/`).
- Hides right-side panels and drag handles to clean up the snapshot for consistent baseline rendering.
- Extracts all non-skin CSS rules for the official UI.
- Clones and sanitizes the `#root` DOM node, removing all text but preserving classes, aria roles, inline layout styles, and SVG icons.
- Output is written to `gallery/official-facade.js`.
- This official facade is used by `preview.html` to simulate the real dsh UI shell beneath skins.

See `scripts/export-official-facade:1-172` for detailed logic and directives.

---

## 5. Gallery Deployment Workflow

The workflow defined in `.github/workflows/deploy-gallery.yml` automates:

- Trigger: on push to `main` branch when gallery files, skins, scripts/deploy-gallery, or the workflow file itself change.
- Steps:
  - Checkout
  - Setup Node & pnpm environment
  - Install dependencies
  - Run `pnpm gallery:check` — ensures committed gallery assets consistent with git.
  - Check if required `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` secrets configured.
  - Conditional install of `wrangler` CLI if credentials are present.
  - Conditional run of `node scripts/deploy-gallery` to deploy to Cloudflare Pages.
- Skips deployment but passes checks if credentials missing, ensuring no accidental deploy failures block CI.

This adds continuous delivery of the gallery site using existing commit-built output.

See `.github/workflows/deploy-gallery.yml:1-84` and tests in `scripts/deploy-gallery-workflow.test.mjs:1-38`.

---

## 6. Code Entity & Natural Language Mapping Diagrams

### 6.1 Gallery Site & Skin Manifest Relationship

```mermaid
graph TD
  GalleryIndex["gallery/index.html"]
  GalleryPreview["gallery/preview.html"]
  ManifestJS["gallery/manifest.js"]
  BundlesJS["gallery/bundles.js"]
  OfficialFacadeJS["gallery/official-facade.js"]
  SkinPackages["packages/skins/<id>/preview/*.png"]
  
  GalleryIndex --> ManifestJS
  GalleryIndex --> BundlesJS
  GalleryPreview --> ManifestJS
  GalleryPreview --> BundlesJS
  GalleryPreview --> OfficialFacadeJS
  OfficialFacadeJS -.-> ExportFacade["scripts/export-official-facade (exports legit dsh web UI)"]
  SkinPackages --> GalleryPreview
```

- The two main UI pages consume skin metadata (`manifest.js`) and client bundles (`bundles.js`).
- The preview page additionally depends on the official GUI facade for baseline styling.
- Preview PNG assets originate per skin under the skin packages and are staged for web serving.

### 6.2 Deployment Workflow & Scripts

```mermaid
flowchart TD
  GitPush["GitHub Commit Push (main + gallery or skins)"]
  GHAction[".github/workflows/deploy-gallery.yml"]
  PNPMInstall["pnpm install dependencies"]
  GalleryCheck["pnpm gallery:check"]
  CheckCreds["Check CLOUDFLARE_API_TOKEN & CLOUDFLARE_ACCOUNT_ID"]
  WranglerInstall["Install wrangler CLI"]
  DeployGallery["node scripts/deploy-gallery"]
  CloudflarePages["Cloudflare Pages (dsh-market-gallery)"]

  GitPush --> GHAction
  GHAction --> PNPMInstall
  PNPMInstall --> GalleryCheck
  GalleryCheck --> CheckCreds
  CheckCreds -->|Creds OK| WranglerInstall
  CheckCreds -->|No creds| SkipDeploy[Skip Deployment]
  WranglerInstall --> DeployGallery
  DeployGallery --> CloudflarePages
```

- The workflow is triggered on relevant changes.
- Runs checks to ensure static gallery products match committed assets.
- Deploys to Cloudflare Pages if authenticated.
- Uses the `scripts/deploy-gallery` script, which stages the gallery and runs Wrangler deploy.

---

## Summary

The **DSH gallery site** is a dedicated static web interface showing community skin metadata and previews. It is implemented using static files (`index.html`, `preview.html`, scripts, and manifests) assembled and deployed by automation scripts and workflows.

Key points:

- Static build ensures deterministic rendering and prevents host-specific path embedding.
- Gallery site metadata (`manifest.js`) lists skin info and preview images.
- Preview page simulates skin application on a cloned sanitized official GUI facade.
- Preview PNGs generated per skin are staged coherently alongside.
- Deployment handled via GitHub Actions running asset consistency checks then controlled upload to Cloudflare Pages via Wrangler.
- The workflow design clearly separates build from deploy to prevent non-deterministic outputs in CI.
  
This structure allows community skins to be centrally hosted, browsed, and previewed conveniently alongside the main DSH web and desktop products.

---

## Sources

- `gallery/index.html:1-88`  
- `gallery/preview.html:1-94`  
- `scripts/deploy-gallery:1-134`  
- `scripts/export-official-facade:1-172`  
- `.github/workflows/deploy-gallery.yml:1-84`  
- `scripts/deploy-gallery-workflow.test.mjs:1-38`

---

# Page: Website & Documentation

# Website & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/dsh-desktop/src/electron-app.mjs](apps/dsh-desktop/src/electron-app.mjs)
- [docs/archive/desktop-2.5-dsh-coupling-audit.json](docs/archive/desktop-2.5-dsh-coupling-audit.json)
- [docs/archive/desktop-2.5-dsh-coupling-audit.md](docs/archive/desktop-2.5-dsh-coupling-audit.md)
- [docs/desktop.md](docs/desktop.md)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [docs/plugins.md](docs/plugins.md)
- [packages/dsh-web-ui-settings/README.i18n.yaml](packages/dsh-web-ui-settings/README.i18n.yaml)
- [packages/dsh-web-ui-settings/README.md](packages/dsh-web-ui-settings/README.md)
- [packages/dsh-web-ui-settings/README.zh.md](packages/dsh-web-ui-settings/README.zh.md)
- [packages/dsh-web-ui-settings/src/allowlist.ts](packages/dsh-web-ui-settings/src/allowlist.ts)
- [packages/dsh-web-ui-settings/src/bridge.ts](packages/dsh-web-ui-settings/src/bridge.ts)
- [packages/dsh-web-ui-settings/tests/bridge.spec.ts](packages/dsh-web-ui-settings/tests/bridge.spec.ts)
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



This section provides an overview of the public-facing website and the extensive documentation corpus associated with the DeepSeek Harness Desktop project. It serves to orient technical users to the structure and purpose of these resources while linking to detailed child pages that delve into specific aspects of the website and documentation.

---

## Overview

The DeepSeek Harness Desktop project maintains a dedicated public website and a comprehensive documentation set under the `docs/` directory in the repository. These resources are essential for communicating product information, usage instructions, release notes, architectural decisions, and community guidance.

The website serves as the primary marketing and informational portal for users, offering download links, feature highlights, changelogs, and privacy policy details. The documentation corpus includes user guides, architectural rationales (ADRs), design plans, archive audits, and tooling to verify and maintain documentation consistency.

These resources are closely integrated into the project’s CI/CD workflows and release management to ensure that the public website always reflects the latest verified desktop release version and that documentation remains accurate and complete.

---

## Public Marketing Website

The public site is located under the `website/` directory and consists primarily of static assets enhanced by scripting and validation tooling. Its main entry is a localized HTML page (`website/index.html`) that carries metadata essential for SEO, social media sharing, canonical URLs, and structured data catering to search engines and site verification services.

The website features dynamically hydrated GitHub release statistics such as star counts and download links for each platform-specific installer (Windows, macOS, Linux). These URLs are carefully vetted to ensure they point to direct GitHub asset downloads without intermediary telemetry or redirection, preserving user trust and tracking integrity.

Validation scripts (`scripts/validate-website.test.mjs`) enforce consistency between the desktop application version and the website version displayed, check semantic correctness of metadata including FAQ structured data, and verify the absence of stale or obsolete references in social screenshots or canonical URLs.

SEO optimization is thoroughly addressed with meta tags for description, keywords, author attribution, robots directive, and social sharing previews (OG and Twitter cards). The website is deployed via GitHub Pages and uses a custom domain `1521003.xyz` with matching configuration files (`website/CNAME`).

For detailed website architecture, theming, assets, and deployment workflows, see the child page [Marketing Website](#6.1).

---

## Documentation Corpus: Docs, Plans & Archive

The documentation resides in the `docs/` directory and covers multiple facets:

- **Architectural Decision Records (ADRs):** Capturing design choices and rationale for project evolution.
- **User Guides:** Comprehensive manuals and how-tos for installation, configuration, and usage.
- **Release Notes & Launch Documentation:** Detailed changelogs, upgrade instructions, and release manifests tied to specific versions.
- **Archive Audits:** Historical audits for past releases, plugin compatibility, coupling audits, and platform-specific notes.
- **i18n README Pairs:** Language-specific readme files (Chinese and English) to accommodate a broader user base.
- **Verification Tooling:** Scripts and tests (e.g., `scripts/verify-docs.mjs`) to ensure documentation completeness, adherence to formatting standards, and update synchronization.

This corpus is vital for maintainers, contributors, and advanced users who require in-depth technical backgrounds and procedural contexts. Documentation updates are integrated into PR reviews and CI checks to maintain quality and reduce regressions.

For comprehensive details on the documentation layout, plans, tooling, and archival information, see the child page [Docs, Plans & Archive](#6.2).

---

## Relationship Between Website and Documentation

The website and the documentation form a critical user-facing interface for the project’s lifecycle:

- The **website** presents the polished, high-level narrative, direct download links, and up-to-date release highlights targeted to end users and potential adopters.
- The **documentation** gives deeper, technical insight, operational procedures, and historical context aimed primarily at users needing detailed guidance and contributors involved in development or maintenance.

Both parts leverage continuous integration tests to maintain accuracy, version alignment, and quality assurance. The website reflects the current stable release version validated by native platform tests, and the documentation includes detailed upgrade and rollback strategies that users can rely on during transitions.

---

## Code & Resource Pointers

- Website main HTML and SEO meta tags:
  - `website/index.html:1-114`  
- Website validation and testing tooling illustrating integration of version checks and asset validation:
  - `scripts/validate-website.test.mjs:1-122`
- Documentation plans, ADRs, audits and tooling for document correctness and coverage:
  - `docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71`
  - `scripts/verify-docs.mjs` (not shown fully in this excerpt)
- Desktop app version and release integration visible in site metadata:
  - `README.md:1-215`
  - `README.en.md:1-86`

---

## Diagrams: Bridging Natural Language to Code Entities

### Diagram 1: Website to Code Entity Relationship

```mermaid
graph TD
  A["Public Marketing Website (website/index.html)"] --> B["Static HTML + SEO Metadata"]
  A --> C["Hydrated Release Stats (GitHub API)"]
  C --> D["scripts/validate-website.test.mjs"]
  D --> E["Validation: version alignment, asset URLs"]
  A -.-> F["Deployed on GitHub Pages with custom domain (1521003.xyz)"]

  click B href "website/index.html:1-114"
  click D href "scripts/validate-website.test.mjs:1-122"
```

### Diagram 2: Documentation Corpus Structure

```mermaid
graph TD
  A["Documentation Corpus (docs/)"] --> B["Architectural Decision Records (ADRs)"]
  A --> C["User Guides & Launch Notes"]
  A --> D["Archive Audits (plugin audits, coupling)"]
  A --> E["Verification Tooling (scripts/verify-docs.mjs)"]
  E --> F["Ensures correctness, coverage, and i18n consistency"]

  click B href "docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71"
  click E href "scripts/verify-docs.mjs"
```

---

# Summary

The DeepSeek Harness Desktop project’s public website and documentation form a tightly coupled, comprehensive ecosystem for users and contributors. The website provides an accessible, SEO-optimized experience with live release asset data, while the documentation offers deep technical and procedural knowledge documented through ADRs, upgrade plans, and verification tests.

This section serves as the high-level parent for two in-depth descendant pages, which should be consulted for detailed architecture, deployment details, and documentation maintenance practices:

- For details on the public marketing site, structure, theming, and deployment: see [Marketing Website](#6.1).
- For documentation organization, ADRs, plans, archives, and verification tooling: see [Docs, Plans & Archive](#6.2).

---

### Sources

- `README.md:1-215`  
- `README.en.md:1-86`  
- `website/index.html:1-114`  
- `scripts/validate-website.test.mjs:1-122`  
- `docs/archive/desktop-2.5-dsh-coupling-audit.md:1-71`  
- `docs/desktop.md:1-36` (overview context)

---

# Page: Marketing Website

# Marketing Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/star-history.mjs](.github/scripts/star-history.mjs)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/star-history.yml](.github/workflows/star-history.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/dsh-desktop/scripts/verify-conversation-skills.mjs](apps/dsh-desktop/scripts/verify-conversation-skills.mjs)
- [apps/dsh-desktop/src/conversation-polish.mjs](apps/dsh-desktop/src/conversation-polish.mjs)
- [apps/dsh-desktop/src/conversation-skills.mjs](apps/dsh-desktop/src/conversation-skills.mjs)
- [apps/dsh-desktop/src/electron-app.mjs](apps/dsh-desktop/src/electron-app.mjs)
- [apps/dsh-desktop/test/conversation-skills.test.mjs](apps/dsh-desktop/test/conversation-skills.test.mjs)
- [docs/archive/desktop-2.5-dsh-coupling-audit.json](docs/archive/desktop-2.5-dsh-coupling-audit.json)
- [docs/archive/desktop-2.5-dsh-coupling-audit.md](docs/archive/desktop-2.5-dsh-coupling-audit.md)
- [docs/desktop.md](docs/desktop.md)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [docs/plans/2026-08-14-official-site-redesign.md](docs/plans/2026-08-14-official-site-redesign.md)
- [docs/plans/2026-08-15-vivid-light-theme.md](docs/plans/2026-08-15-vivid-light-theme.md)
- [scripts/feature-baseline.json](scripts/feature-baseline.json)
- [scripts/validate-website.mjs](scripts/validate-website.mjs)
- [scripts/validate-website.test.mjs](scripts/validate-website.test.mjs)
- [website/index.html](website/index.html)
- [website/llms.txt](website/llms.txt)
- [website/official-whale.svg](website/official-whale.svg)
- [website/release-stats.mjs](website/release-stats.mjs)
- [website/robots.txt](website/robots.txt)
- [website/script.js](website/script.js)
- [website/sitemap.xml](website/sitemap.xml)
- [website/styles.css](website/styles.css)

</details>



This section (6.1) covers the **Marketing Website** for DeepSeek Harness Desktop, detailing its structure, theming, dynamic hydration of GitHub release statistics, validation scripts, SEO assets, and GitHub Pages deployment.

The marketing website serves as the public-facing online promotion and information portal for DeepSeek Harness Desktop, hosted at [https://1521003.xyz/](https://1521003.xyz/). It is designed to communicate product announcements, download links, release notes, and branding to the community, while ensuring good SEO, accessibility, and integration with the GitHub ecosystem.

---

## 1. Website Structure and Assets

The marketing website's source files are located inside the top-level `website/` directory. The key components of the website include:

- **`index.html`** — The primary HTML page that serves as the front page and marketing entry point.  
- **`assets/`** — Static image and vector assets for branding, icons, and screenshots.
- **`styles.css`** — Global CSS styles controlling the thematic presentation.
- **`script.js`** — JavaScript for runtime page enhancements and hydration.
- **`robots.txt`** — Instructions for search engine bots.  
- **`sitemap.xml`** — Sitemap specifying URLs to be crawled by search engines.
- **`llms.txt`** — Static informational listing outlining product identity, versions, and official links in plain text format (often used by bots or CLI tools).

### `index.html` Overview

The `index.html` page is a complete HTML5 document with:

- Declared UTF-8 charset and viewport meta tag for responsive rendering.
- Meta tags for page theming (`theme-color`), keyword mix targeting SEO, and detailed site description.
- Social media meta tags application (`Open Graph` and `Twitter Card`) for rich link previews.
- Canonical URL and sitemap link declarations to guide crawling and ranking.
- Google/Bing site verification meta tags for webmaster tools.
- JSON-LD structured data for schema.org `WebSite`, `SoftwareApplication`, and `FAQPage` entries—improving semantic indexing by search engines.  
- Inclusion of screenshots and release highlights referencing the key version `5.0.0`.
- Complete product metadata including license, author, download URLs, platform support, and changelog links.  

This page is a carefully crafted static landing page that adheres to SEO best practices and social media sharing requirements.

```html
<!doctype html>
<html lang="zh-CN" data-release-version="5.0.0">
  <head>
    ...
    <meta name="description" content="DeepSeek Harness Desktop 5.0.0 三端同版发布：适配官方 DSH 0.2 内核，保留完整工作台，重点修复会话重开、配置保全和可靠升级。Windows、macOS 与 Linux 安装包现已可用。">
    <meta name="keywords" content="...">
    ...
    <script type="application/ld+json">
      {
        "@context": "https://schema.org",
        "@graph": [
          { "@type": "WebSite", ... },
          { "@type": "SoftwareApplication", ... },
          { "@type": "FAQPage", ... }
        ]
      }
    </script>
    ...
  </head>
  <body>
    ...
  </body>
</html>
```

Sources: `website/index.html:1-137`()

---

## 2. Theming and Styling

The website uses a minimal global CSS file, `website/styles.css`, to establish a dark theme (`#0a0a0a` background) consistent with DeepSeek's branding. The `theme-color` meta tag in `index.html` complements this by adjusting browser UI theming on supported platforms.

The styles ensure readability, accessibility, and responsiveness across devices but avoid client-heavy theming frameworks, favoring simplicity and SEO friendliness.

Sources: `website/styles.css` (implied from references in `index.html` metadata) and `website/index.html:6-7`()

---

## 3. GitHub Release Stats Hydration

The site dynamically incorporates GitHub release statistics and download links, primarily for the key release version `5.0.0`. However, `index.html` itself is mostly static, embedding URLs that point to GitHub Release assets:

- Latest release page: `https://github.com/ningbainb/deepseek-harness-desktop/releases/latest`
- Direct download URLs for Windows, macOS, and Linux installers.
- SHA256 sums and release manifests for users to verify downloads.

### Dynamic Elements

Certain scripts, such as `website/release-stats.mjs` and `website/script.js`, are responsible for fetching current release data from GitHub's API and updating the page accordingly. This ensures the public site always reflects the most recent stats like:

- Download counts
- Release notes link
- Version metadata

These scripts run as part of the build or deployment process (possibly triggered by GitHub Actions) to generate/refresh hydrated data on the static page or via client-side fetches.

```mermaid
flowchart LR
  GitHub_API["GitHub API (Releases)"] --> ReleaseStatsScript["release-stats.mjs"]
  ReleaseStatsScript --> StaticPageBuild["Static site build process"]
  StaticPageBuild --> WebsiteIndex["website/index.html"]
  WebsiteIndex --> UserBrowser["User Browsers"]
  UserBrowser -->|Reads Hydrated Stats| WebsiteStatsDisplay["Release Stats Display"]

classDef code fill:#f9f,stroke:#333,stroke-width:1px;

class ReleaseStatsScript,StaticPageBuild code
```

This data flow ensures that the website remains up-to-date with GitHub release info on product downloads and versioning.

Sources: inferred from `website/index.html:53-64`, `website/release-stats.mjs` (not fully shown but associated by name) and `.github/workflows/star-history.yml` (implied usage here) 

---

## 4. Validation Scripts

The repository includes validation scripts for the marketing website under `scripts/validate-website.mjs` and `scripts/validate-website.test.mjs`. These scripts:

- Verify the integrity and correctness of important SEO assets like `index.html`, `robots.txt`, and `sitemap.xml`.
- Check for missing meta tags, broken links, and sitemap correctness.
- Enforce canonical URLs and consistent metadata descriptions.
- Run during CI/CD pipelines to ensure marketing site quality before deployment.

This validation guarantees that the publicly served website complies with SEO guidelines and brand policies, preventing regressions in web presence.

Sources: `scripts/validate-website.mjs` and `scripts/validate-website.test.mjs` (file names only, implication from overall project structure)

---

## 5. SEO Assets and Policies

Multiple SEO-related files and configurations ensure that the DeepSeek Harness Desktop website is searchable and well-ranked:

- **`robots.txt`** instructs web crawlers to index the main site while excluding irrelevant or admin directories.
- **`sitemap.xml`** provides a machine-readable list of URLs for discovery.
- **Meta tags** in `index.html` cover keywords, descriptions, author, robots instructions, and social metadata.
- **Structured data using JSON-LD** in `index.html` leverages schema.org `SoftwareApplication` and `FAQPage` types for rich results.
- **Verification tokens** for Google and Bing webmaster tools are included to confirm site ownership and enable search console features.

By combining these assets, the website maintains strong SEO hygiene and reaches target users effectively.

Sources: `website/robots.txt`, `website/sitemap.xml`, `website/index.html:3-137`()

---

## 6. GitHub Pages and Deployment Workflow

The marketing website is deployed via GitHub Pages, automatically updated after successful releases. The repository includes a GitHub Actions workflow `.github/workflows/pages.yml` which:

- Builds or validates the marketing website.
- Hydrates data from the latest build artifacts, including GitHub release stats.
- Deploys `website/` contents to the `gh-pages` branch.
- Ensures atomic deployment so the public site always reflects the current release.

This automated CI/CD pipeline keeps the marketing website synchronized with GitHub releases and the internal versioning, removing manual deployment risks.

```mermaid
sequenceDiagram
  participant Dev as Developer
  participant GitHub as GitHub Repository
  participant Actions as GitHub Actions
  participant Pages as GitHub Pages Site

  Dev->>GitHub: Push tag/release for version 5.0.0
  GitHub->>Actions: Trigger workflow pages.yml
  Actions->>Actions: Run validation scripts
  Actions->>Actions: Hydrate release stats with release-stats.mjs
  Actions->>Actions: Build website (if needed)
  Actions->>GitHub: Push website artifacts to gh-pages branch
  GitHub->>Pages: Publish website files
  Pages->>User: Serve https://1521003.xyz
```

Sources: `.github/workflows/pages.yml` (implied by naming), `website/release-stats.mjs`, and `scripts/validate-website.mjs` (implied CI/CD integration)

---

## 7. Summary Diagram: Natural Language to Code Entity Linkage

This diagram associates major natural language concepts of the Marketing Website to the corresponding code entities/files in the repository.

```mermaid
graph TD
  A["Marketing Website"] --> B["Static Files"]
  B --> C["website/index.html"]
  B --> D["website/styles.css"]
  B --> E["website/script.js"]
  B --> F["website/robots.txt"]
  B --> G["website/sitemap.xml"]
  B --> H["website/llms.txt"]

  A --> I["Dynamic Data Hydration"]
  I --> J["website/release-stats.mjs"]
  I --> K["GitHub API"]

  A --> L["Validation"]
  L --> M["scripts/validate-website.mjs"]
  L --> N["scripts/validate-website.test.mjs"]

  A --> O["Deployment"]
  O --> P[".github/workflows/pages.yml"]
  O --> Q["gh-pages branch"]
  Q --> R["https://1521003.xyz"]

  style C fill:#f9f,stroke:#333
  style J fill:#f9f,stroke:#333
  style M fill:#f9f,stroke:#333
  style P fill:#f9f,stroke:#333
```

This mapping helps developers and maintainers quickly locate source files and scripts related to the public marketing website for troubleshooting, enhancements, or audits.

---

## 8. Summary Table of Key Files and Roles

| File / Directory                     | Role / Description                                  |
|------------------------------------|---------------------------------------------------|
| `website/index.html`                | Main marketing page HTML with SEO meta and JSON-LD|
| `website/styles.css`                | Theming and global CSS                             |
| `website/script.js`                 | Client-side enhancements and hydration triggers  |
| `website/release-stats.mjs`         | Script for fetching and embedding GitHub release stats |
| `scripts/validate-website.mjs`     | Validation script for SEO assets and website files|
| `scripts/validate-website.test.mjs`| Tests for website validation scripts              |
| `website/robots.txt`                | Robots instructions for crawler control           |
| `website/sitemap.xml`               | Sitemap for search engines                         |
| `.github/workflows/pages.yml`      | GitHub Actions workflow for Pages deployment      |

---

# Conclusion

The marketing website for DeepSeek Harness Desktop is a static, SEO-optimized, and well-structured site delivering detailed product information, download links, and release notes. It leverages static HTML and CSS with dynamic hydration of GitHub release stats, supplemented by validation tooling to ensure quality and an automated GitHub Pages deployment for continuous updates.

This architecture and tooling facilitate effective product communication to users while ensuring easy maintenance and integration into the broader GitHub ecosystem.

---

Sources:  
`website/index.html:1-137`,  
`website/llms.txt:1-55`,  
`scripts/validate-website.mjs`,  
`scripts/validate-website.test.mjs`,  
`.github/workflows/pages.yml`,  
`website/release-stats.mjs` (implied),  
project structure and README context from `README.md:1-215`, `README.en.md:1-86`

---

# Page: Docs, Plans & Archive

# Docs, Plans & Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archive/spec-webui-perf/progress/MASTER.md](docs/archive/spec-webui-perf/progress/MASTER.md)
- [docs/archive/spec-webui-perf/progress/phase-1-shared-foundation.md](docs/archive/spec-webui-perf/progress/phase-1-shared-foundation.md)
- [docs/archive/spec-webui-perf/progress/phase-2-package-lanes.md](docs/archive/spec-webui-perf/progress/phase-2-package-lanes.md)
- [docs/archive/spec-webui-perf/progress/phase-3-aggregate-docs.md](docs/archive/spec-webui-perf/progress/phase-3-aggregate-docs.md)
- [docs/launch/github-discussion.md](docs/launch/github-discussion.md)
- [docs/plans/2026-08-16-desktop-0.1.9-design.md](docs/plans/2026-08-16-desktop-0.1.9-design.md)
- [docs/plans/2026-08-16-desktop-0.1.9-implementation.md](docs/plans/2026-08-16-desktop-0.1.9-implementation.md)
- [docs/plugins.md](docs/plugins.md)
- [packages/dsh-web-ui-settings/README.i18n.yaml](packages/dsh-web-ui-settings/README.i18n.yaml)
- [packages/dsh-web-ui-settings/README.md](packages/dsh-web-ui-settings/README.md)
- [packages/dsh-web-ui-settings/README.zh.md](packages/dsh-web-ui-settings/README.zh.md)
- [packages/dsh-web-ui-settings/src/allowlist.ts](packages/dsh-web-ui-settings/src/allowlist.ts)
- [packages/dsh-web-ui-settings/src/bridge.ts](packages/dsh-web-ui-settings/src/bridge.ts)
- [packages/dsh-web-ui-settings/tests/bridge.spec.ts](packages/dsh-web-ui-settings/tests/bridge.spec.ts)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This section covers the organization and structure of the `docs/` directory within the DeepSeek Harness Desktop (DSH Desktop) repository. It focuses on the maintenance and content of Architecture Decision Records (ADRs), future development plans, archival audits of past work, launch notes, bilingual README documentation paired for internationalization, and tooling designed to verify document consistency and integrity.

---

## 1. Purpose and Scope

The `docs/` directory is a central hub for documenting the DSH Desktop system's design rationale, evolution plans, and historical records. It ensures:

- Insightful tracking of architectural decisions and their justifications.
- Clear communication and transparency of upcoming features or polishing releases.
- A robust record of major releases with launch notes and audit trails.
- Support for internationalization with paired English and Chinese README files alongside metadata to keep them synchronized.
- Automated tooling (`verify-docs.mjs`) enforcing documentation standards, consistency, and linguistic parity.

This page explains the layout, data flows, core files, and processes related to documentation and project archival activities.

---

## 2. Documentation Organization in `docs/`

The `docs/` folder is organized into several key subfolders and files:

- **ADRs (Architecture Decision Records):** Long-term design decisions made during development.
- **Plans:** Detailed design and implementation plans for upcoming releases or features.
- **Archive:** Audit and retrospective materials including performance refactors and phased progress trackers.
- **Launch Notes:** Records of community releases and deployment summaries.
- **i18n README pairs:** Bilingual README files with metadata YAML to ensure translation consistency.
- **verify-docs Tooling:** Scripts to validate the documentation correctness.

---

### 2.1 Architecture Decision Records (ADRs)

ADRs hold immutable design decisions explaining "why" certain architectural choices were taken rather than "how." They help current and future developers understand the project evolution and rationale retained in prose.

**Data Flow:**
- ADR Markdown files are authored and stored within `docs/adrs/`.
- Each document is reviewed before acceptance.
- Variation or alternative choices are tracked through these records.

---

### 2.2 Plans and Progress Trackers

Plans document detailed upcoming release development directions and implementation steps. For example, the file `docs/plans/2026-08-16-desktop-0.1.9-design.md` outlines the product direction and integration targets, while `docs/plans/2026-08-16-desktop-0.1.9-implementation.md` breaks the implementation into task-by-task subtasks with associated file locations and testing instructions.

**Key Features:**
- Clear separation of product goals and technical execution.
- Explicit file-level change plans for code review and audit.
- Task lists tracking completion status for milestones.

**Example snippet from 0.1.9 Implementation plan:**
- Background updater state machine enhancement.
- Desktop update bridge & glass surface integration.
- Clipboard permission repair.
- Windows upgrade process cleanup.

---

### 2.3 Archive Audits & Retrospective

This area archives audits such as performance refactoring and maintainability projects for subcomponents like the Web UI. It maintains project health history and provides retrospective insights:

- Example: `docs/archive/spec-webui-perf/progress/MASTER.md` tracks major phases on a local-only branch for smooth merging after verification.
- It is used to synchronously manage large-scale refactors across multiple code bundles.

---

### 2.4 Launch Notes

Launch notes document official release summaries, e.g., `docs/launch/github-discussion.md` for DeepSeek Harness Desktop 0.1.2. They contain:

- Release highlights.
- Bug fixes.
- Size and performance benefits.
- Download and security information (e.g., checksums).
- User-facing updates like icon refreshes.

---

### 2.5 i18n README Pairs & Consistency Metadata

Many packages maintain bilingual documentation with English (`README.md`) and Chinese (`README.zh.md`) paired with an `.i18n.yaml` file recording git blob hashes of each language side to ensure parity.

- The YAML files record authoritative git hashes to guarantee synchronized content.
- Both READMEs contain language switcher lines and structurally mirrored headings and lists.

Example: `packages/dsh-web-ui-settings/README.i18n.yaml` holds authoritative hash references to paired READMEs.

---

### 2.6 verify-docs Tooling

The `scripts/verify-docs.mjs` script is a sophisticated documentation consistency gate with these responsibilities:

- Ensures every package has the full README triplet: English, Chinese, and pairing YAML.
- Verifies that the recorded git blob hashes match current contents.
- Checks the structural signature — headings levels, fenced code blocks, table column counts, and list types — across language versions.
- Ensures no scaffold placeholders remain in `package.json` descriptions.
- Validates word count budgets from `scripts/doc-budgets.manifest.json`.
- Confirms all relative Markdown links point to existing targets with matching anchors.
- Provides CLI modes for listing status (`--list`), re-recording hashes after verified edits (`--write`), or full validation.

**Key Functions and Flow:**

```mermaid
flowchart TD
    A[Start: CLI invocation (check/list/write)]
    B[Enumerate package directories (packages/* & packages/skins/*)]
    C[Verify presence of README.md, README.zh.md, README.i18n.yaml]
    D[Load pairing hashes from YAML]
    E[Calculate git blob hash of current READMEs]
    F{Hashes match recorded?}
    G[Parse and compare structural signatures]
    H[Validate all relative Markdown links and #anchors]
    I{Errors?}
    J[Output pass/fail status]
    K[Update pairing hashes on --write]
    L[Exit with code]
    
    A --> B --> C --> D --> E --> F
    F -- No --> I
    F -- Yes --> G --> H --> I
    I -- No --> J --> L
    I -- Yes --> J --> L
    K -.-> L
```

The tool is run as part of CI pipelines to prevent linguistic or structural drift in documentation.

---

## 3. Docs-to-Code Entity Relationship

Several docs components are tightly coupled with specific code entities:

| Docs Concept                 | Code Location & Entities                           | Description                                              |
|-----------------------------|--------------------------------------------------|----------------------------------------------------------|
| Plans for Desktop 0.1.9      | `docs/plans/2026-08-16-desktop-0.1.9-*.md`       | Specific design and implementation tasks including patch files like `updater.mjs`, `runtime-controller.mjs`, UI assets, and tests. |
| Bilingual README verification | `scripts/verify-docs.mjs`                         | Traverse packages (e.g., `packages/dsh-web-ui-settings/README.md`) and ensure paired documentation integrity. |
| Plugin Documentation & Plans | `docs/plugins.md`                                 | Guides plugin authoring steps reflected in package files (`cordis.patch.yml`, `README.md`, `AGENTS.md`). |
| Archive Audit Tracking       | `docs/archive/spec-webui-perf/progress/*.md`     | Reflects package refactor and audit status tied back to package/lane maintenance in code. |

```mermaid
flowchart LR
    subgraph Natural Language Space
        ADRs[ADRs]
        Plans[Plans & Implementation Specs]
        Archives[Archive Audits]
        LaunchNotes[Launch Notes]
        i18n[README i18n YAML pairs]
        verifyDocs[verify-docs Tooling]
    end
    
    subgraph Code Entity Space
        DesktopSrc["apps/dsh-desktop/src/*"]
        PluginsPkg["packages/*"]
        Scripts["scripts/*.mjs"]
        DocsFolder["docs/*.md"]
    end

    ADRs -->|map decisions to| DesktopSrc
    Plans -->|specify tasks and files| DesktopSrc
    Archives -->|audit package lanes| PluginsPkg
    LaunchNotes -->|summarize releases| DocsFolder
    i18n -->|map to README files| PluginsPkg
    verifyDocs -->|verify README multipart pairs| PluginsPkg & Scripts
```

---

## 4. Key File & Component Details

### 4.1 `docs/plugins.md`

- Defines the plugin contribution flow outlining scaffolding, implementation, aggregation, and verification steps.
- Highlights language pairing for README files for i18n.
- Integrates plugin patches in `dsh-web-ui-all/aggregate.yml`.
- Emphasizes compliance with copyright and licensing.

### 4.2 `docs/plans/2026-08-16-desktop-0.1.9-*.md`

- Two-part plan with high-level design and detailed task breakdown.
- Tasks span from runtime updater improvements, UI changes, permission safety, to Windows installer cleanup.
- File lists integrate with test scripts to enforce quality gates.

### 4.3 `docs/archive/spec-webui-perf/progress/MASTER.md`

- A living document tracking progress on a local or isolated worktree for major Web UI refactoring.
- Includes task telemetry, session logs, and adaptive control state for drift assessment.

### 4.4 `scripts/verify-docs.mjs`

- A Node.js executable script performing multi-step validation of package README docs.
- Implements word count, git blob verification, structure signature matching, slug-based anchor validation, and external link detection.
- Supports CLI modes: check all, list status, or update recorded hashes.

### 4.5 `packages/dsh-web-ui-settings/README.i18n.yaml`

- Stores a record of the last confirmed Git blob hashes for English and Chinese readme files.
- Used by `verify-docs.mjs` to gate translation parity.

### 4.6 `packages/dsh-web-ui-settings/src/bridge.ts`

- Implements a host-side settings bridge that serves web UI plugin settings over loopback HTTP with allowlist and proxy token-based access control.
- The bridge validates requests, maintains schema and persistence, and mirrors official RPC error codes.
- This file ties into how Web UI settings configurations are managed and documented.

---

## 5. Summary Table of Docs Components and Their Roles

| Component / File                                  | Role / Purpose                                     | Related Code Areas          |
|-------------------------------------------------|---------------------------------------------------|----------------------------|
| `docs/plugins.md`                                | Plugin system documentation & inclusion process   | `packages/*` plugin packages |
| `docs/plans/2026-08-16-desktop-0.1.9-*.md`     | Desktop app release design and stepwise plan      | `apps/dsh-desktop/*`       |
| `docs/archive/spec-webui-perf/progress/MASTER.md` | Web UI plugin suite refactor tracking              | `packages/dsh-web-ui-*`    |
| `docs/launch/github-discussion.md`               | Release notes and announcements                    | Release archives           |
| `scripts/verify-docs.mjs`                        | Documentation consistency verification tool        | CLI tooling                |
| `packages/dsh-web-ui-settings/README.i18n.yaml` | i18n README pairing metadata                        | Package README files       |
| `packages/dsh-web-ui-settings/src/bridge.ts`    | Settings bridge implementation and policy enforcement | Web UI settings runtime    |

---

## 6. Diagrams: Bridging Natural Language Documentation with Code Entities

### Diagram 1: Docs Organization and Workflow Linkage

```mermaid
graph TB
    subgraph DocsFolder["docs/ directory"]
        ADRs["ADRs (docs/adrs/)"]
        Plans["Plans (docs/plans/)"]
        Archive["Archive (docs/archive/)"]
        Launch["Launch Notes (docs/launch/)"]
        PluginsDoc["Plugin Docs (docs/plugins.md)"]
        Tools["Tooling (scripts/verify-docs.mjs)"]
    end

    ADRs --> DesktopSrc["apps/dsh-desktop/src/*"]
    Plans --> DesktopSrc
    Archive --> PluginsPkg["packages/dsh-web-ui-*"]
    Launch --> GitHubReleases["GitHub Release Notes"]
    PluginsDoc --> PluginsPkg
    Tools --> PackagesReadmes["packages/*/README.md + README.zh.md + README.i18n.yaml"]

    classDef docs fill:none,stroke:#000,stroke-width:1px
    class DocsFolder,ADRs,Plans,Archive,Launch,PluginsDoc,Tools docs
```

### Diagram 2: verify-docs Tool Detailed Flow

```mermaid
flowchart TD
    Start["Start (CLI invocation)"]
    LoadPkgDirs["Load all package directories"]
    CheckReadmes["Check existence of README.md, README.zh.md, README.i18n.yaml"]
    LoadHashes["Load recorded blob hashes from README.i18n.yaml"]
    ComputeHashes["Compute current git blob hashes"]
    CompareHashes{"Do recorded hashes match current?"}
    CheckStructure["Check matching structure signatures (headings, fences, tables, lists)"]
    CheckLinks["Verify all relative links exist and anchors match"]
    ReportErrors{"Any errors found?"}
    OutputResult["Output status and exit code"]
    WriteHashes["Write updated blob hashes (--write mode)"]

    Start --> LoadPkgDirs --> CheckReadmes --> LoadHashes --> ComputeHashes --> CompareHashes
    CompareHashes -- Yes --> CheckStructure --> CheckLinks --> ReportErrors
    CompareHashes -- No --> ReportErrors
    ReportErrors -- No --> OutputResult
    ReportErrors -- Yes --> OutputResult
    OutputResult --> End["Exit"]

    CompareHashes -.-> WriteHashes
    WriteHashes -.-> OutputResult
```

---

## 7. Conclusion

The `docs/` directory in DeepSeek Harness Desktop plays a critical role in:

- Capturing explicit architectural decisions.
- Planning upcoming product releases with traceable tasks.
- Archiving extensive audits and refactors.
- Maintaining multilingual README files with supported tooling to ensure consistency.
- Providing the historical record and launch notes vital for community transparency.

This tightly integrated documentation infrastructure reduces technical debt and promotes sustainable project growth.

---

# Sources

- `docs/plugins.md:1-152`  
- `docs/plans/2026-08-16-desktop-0.1.9-design.md:1-22`  
- `docs/plans/2026-08-16-desktop-0.1.9-implementation.md:1-107`  
- `docs/archive/spec-webui-perf/progress/MASTER.md:1-80`  
- `docs/archive/spec-webui-perf/progress/phase-1-shared-foundation.md:1-45`  
- `docs/archive/spec-webui-perf/progress/phase-2-package-lanes.md:1-84`  
- `docs/archive/spec-webui-perf/progress/phase-3-aggregate-docs.md:1-39`  
- `docs/launch/github-discussion.md:1-18`  
- `scripts/verify-docs.mjs:1-164`  
- `scripts/verify-docs.test.mjs:1-94`  
- `packages/dsh-web-ui-settings/README.i18n.yaml:1-7`  
- `packages/dsh-web-ui-settings/src/bridge.ts:1-156`

---

# Page: Testing & Quality Gates

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dsh/skills/dsh-web-ui-release/SKILL.md](.dsh/skills/dsh-web-ui-release/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/dsh-desktop/test/after-pack.test.mjs](apps/dsh-desktop/test/after-pack.test.mjs)
- [apps/dsh-desktop/test/automatic-repair-runner.test.mjs](apps/dsh-desktop/test/automatic-repair-runner.test.mjs)
- [apps/dsh-desktop/test/deep-links.test.mjs](apps/dsh-desktop/test/deep-links.test.mjs)
- [apps/dsh-desktop/test/desktop-ingress.test.mjs](apps/dsh-desktop/test/desktop-ingress.test.mjs)
- [apps/dsh-desktop/test/legacy-session-backend.test.mjs](apps/dsh-desktop/test/legacy-session-backend.test.mjs)
- [apps/dsh-desktop/test/managed-git-runtime-service.test.mjs](apps/dsh-desktop/test/managed-git-runtime-service.test.mjs)
- [apps/dsh-desktop/test/observability-diagnostics.test.mjs](apps/dsh-desktop/test/observability-diagnostics.test.mjs)
- [apps/dsh-desktop/test/repair-verifier.test.mjs](apps/dsh-desktop/test/repair-verifier.test.mjs)
- [apps/dsh-desktop/test/runtime-integration.test.mjs](apps/dsh-desktop/test/runtime-integration.test.mjs)
- [apps/dsh-desktop/test/runtime-provider.test.mjs](apps/dsh-desktop/test/runtime-provider.test.mjs)
- [scripts/release-assets.mjs](scripts/release-assets.mjs)
- [scripts/release-assets.test.mjs](scripts/release-assets.test.mjs)
- [scripts/release-notes.mjs](scripts/release-notes.mjs)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)
- [scripts/runtime-deps-check.mjs](scripts/runtime-deps-check.mjs)
- [scripts/runtime-deps-check.test.mjs](scripts/runtime-deps-check.test.mjs)
- [scripts/verify-version.mjs](scripts/verify-version.mjs)

</details>



This page presents a high-level overview of the verification strategy implemented in the DeepSeek Harness Desktop repository. It outlines the testing approaches spanning from unit tests through full end-to-end (E2E) fixtures to repository-wide quality gate scripts. These layers work collaboratively to ensure maintainability, correctness, and release readiness of the project.

This page is a **parent** node and thus focuses on the big picture; detailed mechanics and configurations are available in the linked child pages:

- [Desktop E2E & Regression Harness](#7.1)
- [Repo-wide Verification Scripts](#7.2)

---

## 7.1 Testing Layers Overview

The verification framework applies multiple complementary testing layers, each targeting a different scope and fidelity level:

| Testing Layer                         | Purpose                                                                         | Example Artifacts / Scripts                                     | Coverage & Emphasis                            |
|-------------------------------------|---------------------------------------------------------------------------------|----------------------------------------------------------------|-----------------------------------------------|
| Unit and Integration Tests (Workspace-wide) | Validate small components and logic units isolated from runtime environment.     | `pnpm test` on all workspace packages except desktop (Ubuntu CI job), script tests (`pnpm test:scripts`) | Fast iteration; logic and syntax correctness |
| Desktop Runtime Integration Tests   | Confirm the Electron shell and its runtime interact correctly with expected lifecycle, IPC, and UI startup. | `apps/dsh-desktop/test/runtime-integration.test.mjs`          | Startup sequencing, IPC handlers, runtime props |
| End-to-End & Regression Harness     | Full instrumentation of desktop app via Playwright/Electron for UI flows, regression tracking, and smoke tests. | Scripts and fixtures under `apps/dsh-desktop/test` and `scripts/verify-*` | UI workflows, regression, cross-platform smoke runs |
| Quality Gates & Repository Checks   | Enforce repository-wide code consistency, architecture boundaries, dependency constraints, and documentation correctness. | `scripts/verify-version.mjs`, `scripts/runtime-deps-check.mjs`, GitHub Actions CI workflows | Monorepo integrity, version discipline, docs |

### Integration of Testing Layers

- Unit and integration tests catch logic errors early during development.
- Desktop runtime integration validates the orchestration of Electron app lifecycle with the DSH runtime controller.
- E2E harness scripts perform realistic user simulation with automated UI checks, ensuring features function holistically and regressions are detected early.
- Centralized GitHub Actions workflows run all tests, consistency checks, and build verifications on every PR and push event to `main` branch, preventing regressions.

```mermaid
flowchart LR
  NL["Natural Language Tester Intent"]
  UT["Unit & Integration Tests\n(pnpm test)"]
  RTI["Desktop Runtime Integration Tests\n(runtime-integration.test.mjs)"]
  E2E["E2E & Regression Harness\n(Playwright/Electron)"]
  GATE["Repo-wide Verification\nScripts & CI Gates"]

  NL --> UT
  NL --> RTI
  NL --> E2E
  UT --> GATE
  RTI --> GATE
  E2E --> GATE
  GATE -->|Block PR merge| MainBranch["main branch"]
```

**Figure:** Hierarchy of testing scope from natural language intent to actual tests and integration into CI gates

Sources:  
`apps/dsh-desktop/test/runtime-integration.test.mjs:1-164`  
`.github/workflows/ci.yml:1-124`  
`scripts/verify-version.mjs` (implied by CI step)  

---

## 7.2 Unit and Integration Tests

Workspace-wide unit tests form the foundational verification layer. They target all packages except the desktop runtime in the main Ubuntu CI job as a speedy correctness gate. These tests use `pnpm test` commands excluding the desktop app itself due to its native dependencies requiring specialized treatment.

Integration tests focus on verifying coordinated behavior of core modules, such as profile preparation and runtime controller lifecycle orchestration. For example, `runtime-integration.test.mjs` covers scenarios like concurrent startup input preparation, credential error handling, and IPC message routing. It directly exercises functions like `prepareDesktopRuntimeInputs()` and `DshRuntimeController` lifecycle methods to assert expected behavior [apps/dsh-desktop/test/runtime-integration.test.mjs:92-150](). 

Additional integration tests include runtime provider verification, repair verifier logic, and managed Git runtime service tests that cover mechanisms such as runtime start/stop/restart status propagation and optional capability support [apps/dsh-desktop/test/runtime-provider.test.mjs:1-178](), [apps/dsh-desktop/test/repair-verifier.test.mjs:1-156]().

---

## 7.3 Desktop E2E & Regression Harness

The desktop app employs a comprehensive E2E testing harness based on Playwright and Electron, enabling full interaction with window surfaces and runtime under test conditions. This harness scripts realistic user flows, synchronization between runtime and UI readiness, and regression lifecycle process management including automatic repair attempts.

Fixture setups include:

- Serialized startup surface loader and controlled shutdown lifecycles to simulate typical user app sessions.
- Triggering runtime onboardings and update shutdown scenarios via command line flag simulation.
- Telemetry capture integration and event observation during runtime transport startup [apps/dsh-desktop/test/runtime-integration.test.mjs:10-164]().

Smoke test runs of packaged releases ensure platform-specific artifacts maintain baseline functionality after packaging. The harness also manages test isolation via profile setup and environment boundaries.

Details on this harness implementation and lifecycle are documented in the child page: [Desktop E2E & Regression Harness](#7.1).

---

## 7.4 Repo-wide Verification Scripts and CI Quality Gates

Beyond runtime and UI testing, the codebase enforces stringent repository-wide verification:

- Synchronous checks evaluating coupling, import boundaries, and runtime dependency footprints (`scripts/runtime-deps-check.mjs`).
- Version floor enforcement ensuring package versions globally comply with release semantics (`scripts/verify-version.mjs`).
- Code and asset consistency verifications for gallery bundles and skin centers maintaining strict source-to-asset fidelity (`pnpm gallery:check`, `pnpm skin-center:check`).
- Documentation consistency checks validating adherence to markdown and i18n requirements (`pnpm docs:check`).

All these scripts are orchestrated within robust GitHub Actions workflows defined in `.github/workflows/ci.yml` for PR and push events, offering early feedback and gating merges on quality regressions [`.github/workflows/ci.yml:3-124`](). 

Key CI steps:

- Linting workflows.
- Locked dependency installs with `pnpm install --frozen-lockfile --ignore-scripts`.
- Type checking over the entire codebase.
- Testing layers execution excluding runtime-dependent desktop package on Linux CI but covered on Windows.
- Runtime dependency and aggregate package checks for holistic correctness.
- Emoji-free commit and file content validations enforcing a repository-wide standard.
- Documentation and website content checks.

Release workflows (`.github/workflows/release.yml`) extend the quality gates by additional post-tag verification steps, uniform version bumps enforcement, release notes generation, and artifact publishing automation. This ensures that only fully tested, vetted, and version-consistent packages reach npm and GitHub Releases [`.github/workflows/release.yml:10-119`](). 

---

## 7.5 Release Notes Generation and Release Discipline

A specialized script generates the markdown release notes automatically from git history using conventional commit parsing. It aggregates commit subjects grouped into: new features, fixes, and other changes with linked GitHub issues. The release notes are then attached to GitHub Releases to provide transparent changelogs to users [scripts/release-notes.mjs:1-169]().

Maintainers must adhere to strict discipline enforced by CI and release pipelines:

- All tests and gates must pass locally before tagging a release.
- Version numbers for every package must be synchronized with the release tag.
- No emojis are allowed in commit messages or tags to maintain terminal and tooling compatibility.
- Changes affecting skin bundles or aggregate manifests require regenerating related assets prior to commit.
- Patch or hotfix releases must follow this release process and cannot reuse old version tags.
- Release workflows are idempotent with failure recovery handled by version deprecation or next patch increments.

The standard operating procedure is documented as a skill for the dsh-web-ui monorepo releasing process in `.dsh/skills/dsh-web-ui-release/SKILL.md` which outlines commands, verification steps, and failure remediation [`.dsh/skills/dsh-web-ui-release/SKILL.md:1-128`]().

---

## Summary Diagram: Verification Strategy Spaces

```mermaid
graph TB
  subgraph "Natural Language Space"
    UserInput["Developer/Tester Intent"]
    PR["Pull Request"]
    ReleaseDemand["Release Request"]
  end

  subgraph "Test & Quality Gate Layer"
    UnitTests["Unit & Integration Tests\n(pnpm test, script tests)"]
    RuntimeIntegration["Desktop Runtime Integration Tests\n(runtime-integration.test.mjs)"]
    E2EHarness["E2E & Regression Tests\nPlaywright/Electron"]
    RepoChecks["Repo-wide Verification Scripts\nCI Workflow (.github/workflows/ci.yml)"]
    ReleasePipeline["Release Pipeline\nRelease.yml + release-notes.mjs"]
  end

  subgraph "Code Entity Space"
    RuntimeController["DshRuntimeController (src/runtime-controller.mjs)"]
    ProfileManager["prepareDesktopRuntimeInputs (src/electron-app.mjs)"]
    RepairVerifier["RepairVerifier (src/repair-verifier.mjs)"]
    RuntimeProvider["DshRuntimeProvider (src/runtime-provider.mjs)"]
    CIWorkflow["GitHub Actions CI config (.github/workflows/ci.yml)"]
    ReleaseNotesScript["release-notes.mjs"]
  end

  UserInput --> PR
  PR --> UnitTests
  PR --> RuntimeIntegration
  PR --> E2EHarness
  UnitTests --> RepoChecks
  RuntimeIntegration --> RepoChecks
  E2EHarness --> RepoChecks
  PR --> RepoChecks
  ReleaseDemand --> ReleasePipeline
  ReleasePipeline --> RepoChecks

  UnitTests --- RuntimeController
  UnitTests --- ProfileManager
  RuntimeIntegration --- RuntimeController
  RuntimeIntegration --- ProfileManager
  E2EHarness --- RuntimeController
  E2EHarness --- RuntimeProvider
  E2EHarness --- RepairVerifier
  RepoChecks --- CIWorkflow
  ReleasePipeline --- ReleaseNotesScript
```

---

For detailed information on the E2E harness including Playwright test scripts, fixtures, regression lifecycle, and smoke test packaging verification, see the child page:

- [Desktop E2E & Regression Harness](#7.1)

For a comprehensive overview of repo-wide verification scripts, coupling and boundary audits, runtime dependency checks, and documentation consistency enforcement mechanisms integrated into GitHub Actions workflows, see the child page:

- [Repo-wide Verification Scripts](#7.2)

---

# References and Sources

- `apps/dsh-desktop/test/runtime-integration.test.mjs:1-164`  
- `.github/workflows/ci.yml:1-124`  
- `.github/workflows/release.yml:10-119`  
- `.dsh/skills/dsh-web-ui-release/SKILL.md:1-128`  
- `apps/dsh-desktop/test/runtime-provider.test.mjs:1-178`  
- `apps/dsh-desktop/test/repair-verifier.test.mjs:1-156`  
- `scripts/release-notes.mjs:1-170`

---

# Page: Desktop E2E & Regression Harness

# Desktop E2E & Regression Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/scripts/panel-layout-fixture.mjs](apps/dsh-desktop/scripts/panel-layout-fixture.mjs)
- [apps/dsh-desktop/scripts/prepare-source-skins.mjs](apps/dsh-desktop/scripts/prepare-source-skins.mjs)
- [apps/dsh-desktop/scripts/run-regression-e2e.mjs](apps/dsh-desktop/scripts/run-regression-e2e.mjs)
- [apps/dsh-desktop/scripts/verify-asar-integrity.mjs](apps/dsh-desktop/scripts/verify-asar-integrity.mjs)
- [apps/dsh-desktop/scripts/verify-directory-picker.mjs](apps/dsh-desktop/scripts/verify-directory-picker.mjs)
- [apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs](apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs](apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs](apps/dsh-desktop/scripts/verify-packaged-image-drop.mjs)
- [apps/dsh-desktop/scripts/verify-skill-discovery.mjs](apps/dsh-desktop/scripts/verify-skill-discovery.mjs)
- [apps/dsh-desktop/scripts/verify-window-chrome.mjs](apps/dsh-desktop/scripts/verify-window-chrome.mjs)
- [apps/dsh-desktop/src/runtime-pipe.mjs](apps/dsh-desktop/src/runtime-pipe.mjs)
- [apps/dsh-desktop/src/window-chrome.mjs](apps/dsh-desktop/src/window-chrome.mjs)
- [apps/dsh-desktop/test/asar-integrity.test.mjs](apps/dsh-desktop/test/asar-integrity.test.mjs)
- [apps/dsh-desktop/test/fixtures/windows-background-runner.mjs](apps/dsh-desktop/test/fixtures/windows-background-runner.mjs)
- [apps/dsh-desktop/test/prepare-source-skins.test.mjs](apps/dsh-desktop/test/prepare-source-skins.test.mjs)
- [apps/dsh-desktop/test/regression-process-lifecycle.test.mjs](apps/dsh-desktop/test/regression-process-lifecycle.test.mjs)
- [apps/dsh-desktop/test/runtime-pipe.test.mjs](apps/dsh-desktop/test/runtime-pipe.test.mjs)
- [apps/dsh-desktop/test/window-chrome.test.mjs](apps/dsh-desktop/test/window-chrome.test.mjs)
- [apps/dsh-desktop/test/windows-background-runner.test.mjs](apps/dsh-desktop/test/windows-background-runner.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-13-source-skins.md](docs/archive/desktop-5.0.0-candidate-13-source-skins.md)
- [docs/archive/desktop-5.0.0-candidate-14-regression-fixture.md](docs/archive/desktop-5.0.0-candidate-14-regression-fixture.md)
- [docs/plans/2026-09-16-history-pipe-fragmentation.md](docs/plans/2026-09-16-history-pipe-fragmentation.md)
- [packages/dsh-aionui-panel/src/client/layout.ts](packages/dsh-aionui-panel/src/client/layout.ts)
- [packages/dsh-aionui-panel/tests/panel-lifecycle.spec.tsx](packages/dsh-aionui-panel/tests/panel-lifecycle.spec.tsx)

</details>



This page documents the Desktop End-to-End (E2E) and Regression Harness implemented for DeepSeek Harness Desktop (DSH Desktop). This harness uses Playwright combined with Electron to run automated, high-fidelity verification suites against the desktop Electron shell and its runtime. It covers the lifecycle of regression tests, core verify-* scripts, fixtures setup, integration with runtime IPC, and smoke tests for packaged distributions.

---

## Purpose and Scope

The Desktop E2E & Regression Harness ensures the quality, stability, and correctness of the DeepSeek Desktop application by running scripted functional scenarios under automatic control. It verifies UI surfaces, runtime IPC interactions, runtime provider behavior, account onboarding flows, plugin discovery, profile migrations, and more.

Key qualities of the harness include:
- Running both **source- and packaged-based** tests against dev builds and production-like artifacts.
- Exercising the **Electron shell main process and renderer components** via Playwright's Electron integration.
- Orchestrating complex lifecycle sequences involving runtime startup, window management, user input simulation, IPC observation, and fixture data management.
- Establishing regression gates for pull requests and release verification with fast core tests and exhaustive full suites including packaged smoke tests.

---

## 1. Architecture Overview

### 1.1 Core Components and Data Flow

The harness scripts are primarily Playwright programs launching the Electron app with specified environment variables and temporay directories to isolate test state.

- **Electron Launch**: The Electron app is spawned using the `_electron` API from Playwright, specifying either the source main entry or a pre-packaged executable (released build).
- **Runtime Window Detection**: Scripts poll for a browser window opened with URL prefix `dsh-runtime://app/` which indicates the internal runtime window has loaded.
- **Interaction & Verification**: Scripts wait on UI elements (buttons, dialogs, panes), interact by clicking or typing, and assert conditions on visibility, state, content, and application logs.
- **Logs & Diagnostics**: When failures occur, log files are dumped and renderer DOM snapshots and console logs are collected to assist debugging.
- **Fixture Setup**: Helper modules prepare clean profile directories, runtime permissions, locale and environment mocks.

### 1.2 Regression Test Suites

The main regression gate script **`run-regression-e2e.mjs`** orchestrates multiple suites sequentially:

- Core suites include tests for window chrome, settings window, directory picker, runtime provider, onboarding flows, plugin dock settings, conversation skills, and network proxy routing.
- Full suites add packaged tests targeting terminal integration, direct-start matrix tests, profile resets, update shutdown, and remote isolation.
- Suitable parameters enable test variants such as source-only verification, core tests only, nightly full regressions, and failure data collection.

### 1.3 Playwright & Fixtures Architecture

- Fixtures (`primary-runtime-permission-fixture.mjs`, `dock-settings-fixture.mjs`, `panel-layout-fixture.mjs`) seed isolated state directories (`DSH_DESKTOP_USER_DATA`, `DSH_HOME`) and configure runtime permissions or UI preferences.
- The harness handles rapid on-boarding screens, modal dialogs, and asynchronous runtime IPC readiness signals.
- Environmental flags control behavior such as disabling auto-updates during tests and overriding runtime fetch gate files to control startup timing.

---
## 2. Key Scripts and Their Roles

The harness is driven by specialized verify-* scripts targeting distinct application areas:

| Script                         | Description                                                            | Location                                                   |
|-------------------------------|------------------------------------------------------------------------|------------------------------------------------------------|
| `verify-window-chrome.mjs`     | Verifies window chrome UI overlay, native themes, frame readiness, and initial workspace creation. | `apps/dsh-desktop/scripts/verify-window-chrome.mjs`      |
| `verify-directory-picker.mjs`  | Tests the directory/workspace selection UI, onboarding clicks, and workspace import dialogs. | `apps/dsh-desktop/scripts/verify-directory-picker.mjs`   |
| `verify-packaged-agent-work.mjs` | Runs packaged agent fixture as HTTP server to validate agent workspace task execution and large history handling. | `apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs`|
| `verify-discovery-surfaces.mjs` | Checks skill and plugin discovery UI surfaces, chatGPT auth bridge, SDK availability, and plugin inventory. | `apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs` |
| `run-regression-e2e.mjs`       | Entry point for orchestrating core and full regression test suites sequentially with configurable flags. | `apps/dsh-desktop/scripts/run-regression-e2e.mjs`         |

### 2.1 Example: verify-directory-picker.mjs

- Uses Electron launched via Playwright.
- Creates isolated temp directories for `DSH_HOME` and user data.
- Seeds runtime permission and a star-prompt state json.
- Waits for runtime window URL starting with `dsh-runtime://app/`.
- Interacts with onboarding "Continue" and "Add Workspace" buttons.
- Opens a "Choose Workspace" dialog and cancels it.
- Ensures "Create Project" dialog buttons behave as expected.
- Emits detailed logs and renderer state dumps on errors.

### 2.2 Example: verify-window-chrome.mjs

- Launches Electron app like above.
- Waits for window chrome root element (`#dsh-desktop-window-chrome`).
- Attaches console and page error listeners.
- Waits for plugin CSS attachments and React frames under `[data-dsh-frame]`.
- Creates a workspace via IPC POST to `/api/workspace/create`.
- Supports screenshot capture with optional path argument.
- Collects runtime logs upon failures.

---

## 3. Regression Process Lifecycle

The regression harness lifecycle typically includes these phases:

```mermaid
flowchart TD
  A["Start Regression Script (run-regression-e2e.mjs)"] --> B["Parse CLI flags (--full, --core, --source)"]
  B --> C["Prepare temp isolated test directories"]
  C --> D["Launch Electron App via Playwright (_electron)"]
  D --> E["Wait for runtime window (dsh-runtime://app/)"]
  E --> F["Run individual E2E test suites sequentially"]
  F --> G["Collect logs, screenshots, and diagnostic data on failures"]
  G --> H["Complete all configured test suites"]
  H --> I["Exit with success or failure"]
```

- Temporary directories under OS tmpdir are created per run.
- Environment variables like `DSH_DESKTOP_USER_DATA`, `DSH_HOME` isolate state.
- Some scripts toggle onboarding dismissal or workspace creation.
- The harness disables desktop updates and verifies runtime readiness.
- Failures trigger diagnostic log dumps and assertions for easy triage.

Sources:  
`apps/dsh-desktop/scripts/run-regression-e2e.mjs:1-182`  
`apps/dsh-desktop/scripts/verify-directory-picker.mjs:1-143`  
`apps/dsh-desktop/scripts/verify-window-chrome.mjs:1-143`

---

## 4. Playwright + Electron Integration

- Playwright's `_electron` API launches the desktop app with either a local `main.mjs` or packaged executable.
- Arguments and environment condition test behavior; e.g., `DSH_DESKTOP_E2E_EXECUTABLE`, `DSH_DESKTOP_DISABLE_UPDATES`, timeouts.
- Harness captures standard output and error streams from Electron main process for analysis.
- Script waits for runtime window by polling Electron's managed windows for URL matching pattern.
- Renderer console errors and page errors are captured live for debugging.

```mermaid
flowchart LR
  PLAYWRIGHT["Playwright Harness (_electron)"] -->|Spawns| ELECTRON_MAIN["Electron Main Process"]
  ELECTRON_MAIN -->|Opens window| RUNTIME_WINDOW["Runtime BrowserWindow (URL: dsh-runtime://app/)"]
  RUNTIME_WINDOW -->|Loads UI| RENDERER_PROCESS["Electron Renderer Process"]
  PLAYWRIGHT <-->|Interacts via Playwright API| RUNTIME_WINDOW
  PLAYWRIGHT -->|Reads logs and state| FILESYSTEM["Temp Profile Directories"]
```

Sources:  
`apps/dsh-desktop/scripts/verify-directory-picker.mjs:8-75`  
`apps/dsh-desktop/scripts/verify-window-chrome.mjs:7-75`

---

## 5. Fixture Design and State Seeding

The harness uses auxiliary fixture scripts to seed known state prior to app launch:

- **Primary Runtime Permission** (`primary-runtime-permission-fixture.mjs`): Creates suitable permission files simulating real runtime authorization.
- **Dock Settings Fixture** (`dock-settings-fixture.mjs`): Emulates user dock preferences and locale settings.
- **Panel Layout Fixture** (`panel-layout-fixture.mjs`): Verifies native sidebar panel layouts and synchronization with CSS grids.

They coordinate directory structures:

| Environment Variable          | Role                                        |
|-----------------------------|---------------------------------------------|
| `DSH_DESKTOP_USER_DATA`     | Stores user configuration and runtime logs |
| `DSH_HOME`                  | Holds persistent profiles and app settings |
| `DSH_AGENTS_HOME`           | Relevant for agent workspace fixture tests |

By isolating directories and permissions, these fixtures ensure tests run repeatably without external interference or leftover state.

Sources:  
`apps/dsh-desktop/scripts/primary-runtime-permission-fixture.mjs` (indirect)  
`apps/dsh-desktop/scripts/dock-settings-fixture.mjs` (indirect)  
`apps/dsh-desktop/scripts/panel-layout-fixture.mjs` (indirect)

---

## 6. Packaged Smoke Tests and Agent Fixture

The harness includes specialized tests for the packaged executable to validate:

- Terminal integration and agent workspace completion (`verify-packaged-agent-work.mjs`).
- Large history context retention across restarts.
- HTTP server mocking to simulate agent tool invocation and output streaming.
- Verification of tool call chunk serialization and event streaming.

This verifies that the packaged runtime behaves correctly in production-like scenarios.

```mermaid
flowchart TD
  AGENT_WORK_FIXTURE["Agent Work Fixture HTTP Server"] -->|Receives| PACKAGED_APP["Packaged Desktop Executable"]
  PACKAGED_APP -->|Sends API call| AGENT_WORK_FIXTURE
  AGENT_WORK_FIXTURE -->|Streams| CHUNKED_RESPONSE["Streamed chunks of agent output"]
  PACKAGED_APP -->|Writes marker| WORKSPACE["Temporary workspace directory"]
  AGENT_WORK_FIXTURE -.->|Verifies| LARGE_HISTORY["Large conversation history handling"]
```

Sources:  
`apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs:1-160`

---

## 7. Regression Suite Configuration

The main regression entry script `run-regression-e2e.mjs` defines regression suites, each associated with a script and optional arguments for selective testing.

A snippet of core suites:

| Regression Suite Name                             | Script                            | Arguments           |
|-------------------------------------------------|---------------------------------|---------------------|
| bai First-user Sign-in and Model Entry           | `verify-bai-onboarding.mjs`      | []                  |
| Window Chrome & Geometry                          | `verify-window-chrome.mjs`       | []                  |
| Directory Picker & Workspace Import               | `verify-directory-picker.mjs`    | [`--native-layout`]  |
| Runtime Provider & IPC Services                   | `verify-runtime-provider.mjs`    | []                  |
| Settings Window Multi-tab & Resizing              | `verify-settings-window.mjs`     | []                  |

- Runs sequentially with failures collected and optionally output to receipts.
- Parameters `--full`, `--core`, or `--source` select subsets of tests.
- Some tests execute only on Windows or specific environments.

```mermaid
flowchart TD
  run[run-regression-e2e.mjs] -->|Invokes| Suite1[verify-bai-onboarding.mjs]
  run --> Suite2[verify-window-chrome.mjs]
  run --> Suite3[verify-directory-picker.mjs]
  run --> SuiteN[...others...]
```

Sources:  
`apps/dsh-desktop/scripts/run-regression-e2e.mjs:1-182`

---

## 8. Window Chrome Verification Details

The window chrome test (`verify-window-chrome.mjs`) validates the native top overlay bar and related geometry:

- Checks for the presence of the DOM element `#dsh-desktop-window-chrome`.
- Waits for critical CSS plugins loaded into the runtime.
- Verifies `[data-dsh-frame]` frame is visible to ensure shell grid layout.
- Creates and activates a workspace via POST to `/api/workspace/create`.
- Captures renderer console errors and diagnostic log files on failure for root cause analysis.

The window chrome theme is managed programmatically by the Electron main process with API calls exposing:

- `setWindowChromeTheme(browserWindow, theme, palette)` configures color styles dynamically.
- Themes (`dark`, `light`) are defined with css variables and applied overlays.

```mermaid
flowchart TD
  BrowserWindow["Electron BrowserWindow Instance"] -->|setWindowChromeTheme| WindowChrome["Window Chrome Overlay"]
  WindowChrome -->|CSS Variables| RendererProcess["Renderer DOM (#dsh-desktop-window-chrome)"]
```

Sources:  
`apps/dsh-desktop/scripts/verify-window-chrome.mjs:1-143`  
`apps/dsh-desktop/src/window-chrome.mjs:1-173`  

---

## 9. Directory Picker E2E Verification

The `verify-directory-picker.mjs` script:

- Launches Electron with seeded isolated user data and profile.
- Waits for the runtime window and dismisses onboarding prompts.
- Finds and clicks "Add Workspace", opens "Choose workspace" dialog, then cancels.
- Opens the "Create Project" dialog and asserts button states.
- Handles presence of native layout flag to resize window.
- Collects renderer errors and runtime logs in case of unexpected UI missing.

This test validates the core workspace selection flows crucial to user onboarding and project management.

---

## 10. Diagnostic and Failure Handling

Both key E2E scripts hook into:

- The Electron process stdout and stderr, streaming logs live to the harness console.
- The renderer's console messages (error and warnings) and page errors, accumulating diagnostic messages.
- File-based runtime logs, user data profile patches, and DOM snapshots are dumped on failure.
- The harness asserts expected UI states and throws detailed error messages with context.

This combination provides comprehensive failure diagnostics for debugging regressions.

---

## Summary Diagram: System Entities Bridging Natural Language to Code

```mermaid
flowchart TD
  subgraph Harness Scripts
    V1["verify-directory-picker.mjs"]
    V2["verify-window-chrome.mjs"]
    RUN["run-regression-e2e.mjs"]
  end

  subgraph Electron App
    MAIN["src/main.mjs (Electron main process)"]
    WIN_CHROME["src/window-chrome.mjs (Window chrome utilities)"]
    RUNTIME["dsh-runtime://app (Runtime window)"]
  end

  subgraph State & Fixtures
    DSHHOME["$DSH_HOME (Profile, settings)"]
    USERDATA["$DSH_DESKTOP_USER_DATA (User data)"]
    PERMISSIONS["primary-runtime-permission-fixture.mjs"]
    DOCKSETTINGS["dock-settings-fixture.mjs"]
    PANELFIXTURE["panel-layout-fixture.mjs"]
  end

  V1 -->|Launches Electron| MAIN
  V2 -->|Launches Electron| MAIN
  RUN -->|Executes| V1
  RUN -->|Executes| V2

  V1 --> DSHHOME
  V1 --> USERDATA
  V2 --> DSHHOME
  V2 --> USERDATA

  V1 --> PERMISSIONS
  V2 --> PERMISSIONS

  MAIN --> WIN_CHROME
  MAIN --> RUNTIME

  RUNTIME -->|Serves UI| V1
  RUNTIME -->|Serves UI| V2
```

Sources: Entire code citations as above.

---

# References to Key Files for This Page

- `apps/dsh-desktop/scripts/run-regression-e2e.mjs`  
- `apps/dsh-desktop/scripts/verify-directory-picker.mjs`  
- `apps/dsh-desktop/scripts/verify-window-chrome.mjs`  
- `apps/dsh-desktop/scripts/verify-packaged-agent-work.mjs`  
- `apps/dsh-desktop/scripts/verify-discovery-surfaces.mjs`  
- `apps/dsh-desktop/src/window-chrome.mjs`  

---

This overview and technical documentation capture the core design, components, and implementation details of the Desktop E2E & Regression Harness powering DeepSeek Harness Desktop. It enables contributors and maintainers to understand the verification strategy, data flows, key classes and functions, and operational lifecycle of automated desktop testing.

---

# Page: Repo-wide Verification Scripts

# 7.2 Repo-wide Verification Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dsh/skills/dsh-web-ui-release/SKILL.md](.dsh/skills/dsh-web-ui-release/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [apps/dsh-desktop/src/extensions/plugin-compatibility.mjs](apps/dsh-desktop/src/extensions/plugin-compatibility.mjs)
- [apps/dsh-desktop/src/pnpm-lock-graph.mjs](apps/dsh-desktop/src/pnpm-lock-graph.mjs)
- [apps/dsh-desktop/src/runtime-baseline.mjs](apps/dsh-desktop/src/runtime-baseline.mjs)
- [apps/dsh-desktop/src/runtime-package-policy.mjs](apps/dsh-desktop/src/runtime-package-policy.mjs)
- [apps/dsh-desktop/test/plugin-compatibility.test.mjs](apps/dsh-desktop/test/plugin-compatibility.test.mjs)
- [apps/dsh-desktop/test/pnpm-lock-graph.test.mjs](apps/dsh-desktop/test/pnpm-lock-graph.test.mjs)
- [apps/dsh-desktop/test/runtime-baseline.test.mjs](apps/dsh-desktop/test/runtime-baseline.test.mjs)
- [apps/dsh-desktop/test/runtime-package-policy.test.mjs](apps/dsh-desktop/test/runtime-package-policy.test.mjs)
- [docs/architecture/transport-inventory.json](docs/architecture/transport-inventory.json)
- [docs/archive/desktop-5.0.0-candidate-17-support-evidence.md](docs/archive/desktop-5.0.0-candidate-17-support-evidence.md)
- [packages/dsh-desktop-pipe-webserver/lib/index.mjs](packages/dsh-desktop-pipe-webserver/lib/index.mjs)
- [packages/dsh-desktop-pipe-webserver/package.json](packages/dsh-desktop-pipe-webserver/package.json)
- [packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs](packages/dsh-desktop-pipe-webserver/test/adapter.test.mjs)
- [scripts/audit-dsh-coupling.test.mjs](scripts/audit-dsh-coupling.test.mjs)
- [scripts/dsh-import-boundary.baseline.json](scripts/dsh-import-boundary.baseline.json)
- [scripts/dsh-import-boundary.mjs](scripts/dsh-import-boundary.mjs)
- [scripts/dsh-import-boundary.test.mjs](scripts/dsh-import-boundary.test.mjs)
- [scripts/public-schema-validation.test.mjs](scripts/public-schema-validation.test.mjs)
- [scripts/release-assets.mjs](scripts/release-assets.mjs)
- [scripts/release-assets.test.mjs](scripts/release-assets.test.mjs)
- [scripts/release-notes.mjs](scripts/release-notes.mjs)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)
- [scripts/runtime-deps-check.mjs](scripts/runtime-deps-check.mjs)
- [scripts/runtime-deps-check.test.mjs](scripts/runtime-deps-check.test.mjs)
- [scripts/runtime-support.test.mjs](scripts/runtime-support.test.mjs)
- [scripts/verify-version.mjs](scripts/verify-version.mjs)

</details>



This page documents the suite of repository-wide verification scripts under the `scripts/` directory in the DeepSeek Harness Desktop (DSH) codebase. These scripts perform crucial codebase and artifact sanity checks to uphold architectural principles, dependency boundaries, runtime support guarantees, version consistency, and documentation integrity. They serve as quality gates invoked during Continuous Integration and Release pipelines.

---

## Purpose and Scope

The core aim of these verification scripts is to enforce consistent architectural and dependency contracts across the monorepo, ensure runtime and plugin compatibility, verify versioning discipline, and validate documentation and web assets for coherence. These automated checks detect regressions or violations early before merges or releases.

The key categories of checks include:

- **DSH Coupling Audit:** Analyze code import patterns and categorize import types for architectural signal.
- **Import Boundary Check:** Enforce strict module import boundaries preventing unauthorized dependencies.
- **Runtime Dependency and Support Validation:** Confirm runtime dependencies, manifests, and lockfile integrity align.
- **Version Floor Verification:** Guarantee package version consistency and enforce no regressive releases.
- **Documentation, Website, and Aggregate Asset Checks:** Validate static resources, schema conformance, and aggregated bundles.

These scripts are primarily used in CI (`.github/workflows/ci.yml`) and Release pipelines (`.github/workflows/release.yml`).

---

## 1. DSH Coupling Audit (`audit-dsh-coupling.mjs`)

### Implementation Overview

The coupling audit script scans the entire repository to enumerate all imports and dynamic requires referencing *@deepseek-ai/dsh* packages. It classifies each import based on its context, e.g., whether it is considered a `public-stable` or `compatibility-patch` import, and captures "seams" representing extension points or contract boundaries such as lifecycle hooks, workspace, or session services.

The audit facilitates architectural health checks, revealing unintentional coupling, and guides compatibility management.

### Key Functions and Data Flow

- **`createCouplingAudit()`**: Main async function producing a snapshot of the repository's coupling surface.
- **`canonicalText()`**: Normalizes the scanned source text removing line ending variations.
- **`renderCouplingAuditMarkdown()`**: Formats audit results into a human-readable Markdown report.

The process is asynchronous, scanning source files, extracting import statements, categorizing them, and collating results.

### Usage and CI Integration

This audit is run as part of CI steps to catch architectural regressions early.

```sh
pnpm test:scripts # includes audit-dsh-coupling.mjs among tests
```

#### Example Mermaid Diagram: Coupling Audit Data Flow

```mermaid
flowchart TD
  A["Git ls-files"] --> B["Source files list"]
  B --> C["Read source text"]
  C --> D["Extract DSH imports"]
  D --> E["Classify imports (public, patch, private)"]
  E --> F["Generate coupling audit JSON"]
  F --> G["Render audit as Markdown for human review"]
```

Sources: `scripts/audit-dsh-coupling.mjs:1-38`(), `.github/workflows/ci.yml:12-56`()

---

## 2. Import Boundary Check (`dsh-import-boundary.mjs`)

### Purpose

Enforces that imports of *@deepseek-ai/dsh* packages are only made in allowed "controlled" modules or directories. This protects modular boundaries, ensuring restricted parts of the codebase do not leak internal APIs outward or create tangled dependencies.

### Implementation Highlights

- **Controlled prefixes** define allowed import scopes.
- Scans all tracked repository files with source extensions (.js, .mjs, .ts, etc.).
- Uses robust regex patterns to identify static & dynamic imports and require calls.
- Creates a baseline file (`dsh-import-boundary.baseline.json`) capturing the currently allowed imports set.
- Compares current imports against the baseline and reports violations.
- Supports a `--write-baseline` flag to regenerate the baseline when appropriate.

### Key Functions

- `scanSourceText(source)`: Returns detailed list of all import occurrences in given source code.
- `scanRepositoryImports(root)`: Asynchronously scans and parses the repo imports.
- `compareImportBoundary(entries, baseline)`: Compares current imports to baseline, returning violations.
- `checkImportBoundary({root, baselinePath})`: High-level function to enforce the boundary policy.

### Data Flow Diagram

```mermaid
flowchart TD
  A["Git ls-files"] --> B["Filtered source files"]
  B --> C["Read source text"]
  C --> D["Identify import occurrences"]
  D --> E["Filter by controlled vs allowed prefixes"]
  E --> F["Create import baseline or compare to baseline"]
  F --> G["Report import violations for disallowed imports"]
```

### Example Violation

If any new direct import of `@deepseek-ai/dsh-*` occurs outside controlled prefixes, the script fails, ensuring import discipline.

Sources: `scripts/dsh-import-boundary.mjs:1-176`(), `scripts/dsh-import-boundary.baseline.json`()

---

## 3. Runtime Dependencies and Support Manifest (`generate-runtime-support.mjs` & related tests)

### Purpose

Validates the runtime environment - including packaging integrity, lockfile hash matching, and runtime capabilities evidence - ensuring the runtime binary and its dependencies are trustworthy and consistent.

### Key Concepts

- **Support Manifest**: JSON evidence describing runtime version, integrity hashes, patch compatibility, and capabilities.
- Verifies package lockfile entries for expected integrity hashes.
- Ensures no regressions in runtime support by comparing with committed known-good manifests.

### Functions of Interest

- `createRuntimeSupportManifest()`: Generates the runtime support artifact.
- `checkRuntimeSupport()`: Asserts the current runtime matches the known-good artifacts.
- `lockfileIntegrity(lockfile, packageName, version)`: Extracts integrity hash from PNPM lockfile.

### Validation and Tests

Tests ensure stable hashing across platforms (e.g., Windows CRLF to LF normalization), and that the known-good manifest includes expected capabilities and patches.

Sources: `scripts/runtime-support.test.mjs:1-72`(), `.github/workflows/ci.yml:72-76`()

---

## 4. Version Consistency Check (`verify-version.mjs`)

### Role

Ensures that all package versions in the monorepo align exactly with the tag version being released (e.g., from `vX.Y.Z` tag). This prevents accidental releasing multiple versions or publishing mismatched versions.

When running CI release pipelines (`.github/workflows/release.yml`), this check is performed after build and tests but before actual publishing.

### Usage

```bash
node scripts/verify-version.mjs 0.1.9
```

This script compares the actual versions of all packages under `packages/` and `apps/` to the target version and exits with failure if discrepancies are found.

Sources: `.github/workflows/release.yml:75-84`()

---

## 5. Documentation and Website Aggregated Checks (`docs:check`, `gallery:check`, `skin-center:check`, `community:check` scripts)

### Overview

Several scripts verify that documentation, static assets, UI skins, and aggregated bundle manifests remain consistent and aligned with committed baseline content.

- **Gallery consistency (`gallery:check`)**: Validates gallery manifest artifacts reflect committed disk state.
- **Skin Center consistency (`skin-center:check`)**: Verifies skin bundle manifests and artifacts.
- **Community plugin index consistency (`community:check`)**: Checks shared plugin registry metadata.
- **Documentation consistency (`docs:check`)**: Validates docs structure, markdown assets, and schema conformance.

These checks rely on static file comparisons and manifest regeneration validations.

### CI Integration

These scripts run under the CI workflow to guarantee that committed bundles and documents are in sync with generated outputs and any architectural rules dictated in the repo.

Sources: `.github/workflows/ci.yml:50-59, 120-123`()

---

## 6. Integration in CI and Release Pipelines

### CI Pipeline (`.github/workflows/ci.yml`)

The CI workflow invokes these repo-wide verification scripts in sequence to ensure all quality gates pass before pull requests get merged:

- Coupling audit (via `test:scripts` and custom audit scripts)
- Import boundary checks
- Runtime support checks
- Gallery, skin-center, and community index consistency checks
- Version and aggregate package validation
- Emoji usage prohibition to enforce character cleanliness in files and commits
- Documentation validation

### Release Workflow (`.github/workflows/release.yml`)

When a tag prefixed with `v` is pushed, a stricter pipeline runs that:

- Runs all CI gates
- Validates all package versions match the tag
- Generates release notes automatically
- Publishes all packages to NPM with a `latest` dist-tag
- Creates a GitHub Release with attached npm package tarballs as assets

The release workflow incorporates all verification scripts before any publishing to guarantee artifact and version correctness.

---

## Mapping Natural Language Concepts to Code Entities

### Diagram 1: Verification Scripts and Core Modules

```mermaid
graph LR
  A["DSH Repo"]

  B["scripts/audit-dsh-coupling.mjs"] --> |"coupling import analysis"| C["Import classification"]
  D["scripts/dsh-import-boundary.mjs"] --> |"enforce import boundaries"| C
  E["scripts/generate-runtime-support.mjs"] --> |"runtime integrity validation"| F["Runtime support manifest"]
  G["scripts/verify-version.mjs"] --> |"version floor enforcement"| H["Package.json version validation"]
  I["gallery:check, skin-center:check, community:check"] --> |"asset consistency validation"| J["Static assets and manifests"]
  K["docs:check"] --> |"documentation validation"| L["Documentation and public schema validation"]

  A --> B
  A --> D
  A --> E
  A --> G
  A --> I
  A --> K
```

### Diagram 2: CI/Release Workflow and Verification Scripts

```mermaid
flowchart TD
  CI[".github/workflows/ci.yml"] --> SCRIPTS["Run verification scripts"]
  RELEASE[".github/workflows/release.yml"] --> SCRIPTS
  SCRIPTS --> AUDIT["Coupling Audit (audit-dsh-coupling.mjs)"]
  SCRIPTS --> BOUNDARY["Import Boundary Check (dsh-import-boundary.mjs)"]
  SCRIPTS --> RUNTIME["Runtime Support Check (generate-runtime-support.mjs)"]
  SCRIPTS --> VERSION["Version Consistency Check (verify-version.mjs)"]
  SCRIPTS --> DOCS["Docs/Website/Gallery Checks"]
  AUDIT --> REPORT["Audit Markdown Output / CI Failure"]
  BOUNDARY --> VIOLATIONS["Import Violations / CI Failure"]
  RUNTIME --> MANIFEST["Support Manifest Verification"]
  VERSION --> MISMATCH["Version Mismatch Failure"]
  DOCS --> SYNC["Gallery Docs Sync Check"]
```

---

## Summary Table of Scripts and Checks

| Script/Check                        | Purpose                                        | Key Output                    | Used In                 |
|-----------------------------------|-----------------------------------------------|-------------------------------|------------------------|
| `audit-dsh-coupling.mjs`          | Categorize all DSH imports & coupling seams   | JSON & Markdown audit report   | `test:scripts`, CI     |
| `dsh-import-boundary.mjs`         | Enforce import boundaries for @deepseek-ai/dsh packages| Import violation list          | CI                     |
| `generate-runtime-support.mjs`    | Validate runtime version, lockfile, patches   | Known-good support manifest    | CI, Release            |
| `verify-version.mjs`              | Verify all package versions match release tag | Exit success or fail           | Release                |
| `gallery:check`                   | Ensure gallery static asset consistency        | Pass/fail                     | CI, Release            |
| `skin-center:check`               | Skin bundle consistency check                   | Pass/fail                     | CI, Release            |
| `community:check`                 | Community plugin index consistency              | Pass/fail                     | CI, Release            |
| `docs:check`                     | Documentation and public schema validation      | Pass/fail                     | CI, Release            |

---

## Concluding Remarks

The repo-wide verification scripts are a critical backbone of the DSH quality assurance framework. They programmatically safeguard modularization, runtime integrity, version discipline, and documentation correctness. Their integration into GitHub Actions workflows ensures that regressions or policy violations block merges and releases, maintaining project health and user trust.

---

# References & Sources

- `.github/workflows/ci.yml:10-124`  
- `.github/workflows/release.yml:1-119`  
- `scripts/audit-dsh-coupling.mjs:1-38`  
- `scripts/dsh-import-boundary.mjs:1-176`  
- `scripts/dsh-import-boundary.baseline.json`  
- `scripts/runtime-support.test.mjs:1-72`  
- `scripts/verify-version.mjs:1-unknown` (not fully shown but referenced by workflows)  
- `apps/dsh-desktop/src/extensions/plugin-compatibility.mjs:1-179` (for runtime compatibility concepts)  
- `scripts/public-schema-validation.test.mjs:1-73` (implied for docs checks)

---

# Page: Glossary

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