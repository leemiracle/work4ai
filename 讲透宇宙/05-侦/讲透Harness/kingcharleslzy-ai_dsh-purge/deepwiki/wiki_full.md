# Page: Overview — dsh-purge-community

# Overview — dsh-purge-community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/README.en.md](docs/README.en.md)
- [package.json](package.json)

</details>



`dsh-purge-community` is a self-hosted add-on plugin for DeepSeek Harness (DSH), designed to reduce interaction friction, manage prompts and rules, execute host patching, perform state self-checks, and handle automated backup and rollback `[README.md:37-49, package.json:2-4]`. Operating entirely on a local-first architecture, the plugin interfaces with the DSH runtime via the Cordis plugin framework without modifying cloud accounts or transmitting user configurations externally `[README.md:60-65]`.

This wiki page serves as the high-level parent reference for the codebase, outlining its system architecture, key subsystems, and document navigation. For detailed technical deep-dives, consult the linked child pages.

---

## Architectural Foundations and Subsystems

The plugin is architected as an ESM-based Node.js module (`package.json:5`) running on Node.js $\ge 18$ (`package.json:126`). It integrates directly with the DSH runtime environment using the Cordis plugin framework (`package.json:123`) and exposes structured CLI commands and HTTP handlers.

The core runtime relies on several discrete subsystems mapped directly to code entities within the repository:
- **Host Patching Engine**: Aggregates and applies regex/replacement patches across target host files `[package.json:83-86]`.
- **Prompt Assembly & Identity**: Manages ChatML envelope manipulation, prompt injection, and tail reinforcement (`lib/`) `[package.json:6]`.
- **Diagnostics & Self-Check**: Executes a multi-layer validation pipeline to verify patch application and anchor integrity `[package.json:45]`.
- **Red Team Subsystem**: Provides SQLite-backed engagement storage, security tools, and evidence ledgers (`lib/redteam/`) `[package.json:12-15]`.
- **Backup & Rollback Maintenance**: Manages content-addressed deduplicated snapshots and transactional installation rollbacks `[package.json:45]`.

### System Architecture Mapping

The following diagram bridges the conceptual subsystems of `dsh-purge-community` (Natural Language Space) to their corresponding implementation modules and entrypoints (Code Entity Space).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        CLI["CLI Command Center"]
        PluginEngine["Cordis Plugin Framework"]
        PatchSystem["Host Patching & Verification"]
        PromptSystem["Prompt Injection & Rules"]
        RedTeamSub["Red Team Engagement Store"]
        BackupSys["Maintenance & Rollback"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        BinCommunity["bin/community.js"]
        BinPurge["bin/dsh-purge.js"]
        LibIndex["lib/index.js"]
        CordisYaml["cordis.patch.yml"]
        RedTeamIndex["lib/redteam/index.js"]
        RedTeamStore["lib/redteam/store.js"]
    end

    CLI -->|Executes| BinCommunity
    CLI -->|Executes| BinPurge
    PluginEngine -->|Loads| LibIndex
    PluginEngine -->|Applies| CordisYaml
    PatchSystem -->|Managed by| LibIndex
    PromptSystem -->|Injected via| LibIndex
    RedTeamSub -->|Initialized in| RedTeamIndex
    RedTeamSub -->|Persists to| RedTeamStore
    BackupSys -->|Maintained via| LibIndex
```

Sources: `[package.json:6-22]`, `[package.json:83-86]`, `[package.json:12-15]`

---

## Getting Started and Repository Organization

Deployment, installation flows, and multi-platform execution environments are handled via specialized shell scripts and CLI wrappers. Repository layout follows a structured monorepo and package configuration `[package.json:1-40]`.

For complete installation procedures, environment variable configuration (`DSH_HOME`, `DSH_PROFILE`, `DSH_APP`), and SHA256 verification across Linux, macOS, and Windows, see [Getting Started — Installation and Setup](#1.1).

For details on the directory layout (`lib/`, `packages/`, `scripts/`, `test/`, `presets/`, `skills/`, `market/`, `docs/`), ESM module definitions, and package manifest configuration (`package.json`), see [Project Structure and Package Manifest](#1.2).

### Execution Flow and Lifecycle Mapping

The lifecycle execution flow from command entry to plugin initialization and host patching bridges high-level user actions with underlying script executors and runtime handlers.

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant CommunityBin as "bin/community.js"
    participant DshPurgeBin as "bin/dsh-purge.js"
    participant LibCore as "lib/index.js"
    participant CordisEngine as "@deepseek-ai/cordis"

    User->>CommunityBin: "purge-community status / diagnose"
    CommunityBin->>LibCore: "Invoke diagnostic routines"
    User->>DshPurgeBin: "dsh-purge execution"
    DshPurgeBin->>LibCore: "Trigger patch verification"
    LibCore->>CordisEngine: "Register plugin hooks & apply cordis.patch.yml"
    CordisEngine-->>LibCore: "Lifecycle callback acknowledged"
    LibCore-->>User: "Return status summary & evidence"
```

Sources: `[package.json:6-22]`, `[package.json:83-86]`, `[package.json:123]`

---

## Child Pages Navigation

This parent page oversees the following detailed child documentation pages:

- [Getting Started — Installation and Setup](#1.1) — Installation scripts (`install.sh`, `install.ps1`), CLI arguments, environment variables, multi-platform verification, and first-run configuration.
- [Project Structure and Package Manifest](#1.2) — Repository layout, directory breakdown (`lib/`, `packages/`, `scripts/`), ESM configuration, and `package.json` manifest specs.

Sources: `[package.json:1-40]`, `[README.md:75-155]`

---

# Page: Getting Started — Installation and Setup

# Getting Started — Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/pr78-runtime-integrity.md](docs/pr78-runtime-integrity.md)
- [lib/runtime-layout.js](lib/runtime-layout.js)
- [scripts/bootstrap-install.mjs](scripts/bootstrap-install.mjs)
- [scripts/install.sh](scripts/install.sh)
- [test/bootstrap-install.test.mjs](test/bootstrap-install.test.mjs)
- [test/install-windows.ps1](test/install-windows.ps1)
- [test/runtime-layout.test.mjs](test/runtime-layout.test.mjs)

</details>



This page covers the installation and setup procedures for the `dsh-purge-community` plugin across Linux, macOS, and Windows. It details the community bootstrap installation scripts (`scripts/install.sh`, `scripts/install.ps1`), official DSH CLI plugin addition methods, environment variable configuration (`DSH_HOME`, `DSH_PROFILE`, `DSH_APP`, `DSH_NODE`), SHA256 release verification, dry-run validation, and runtime layout integrity enforcement.

Sources: `[docs/INSTALLATION.md:1-54](), [scripts/install.sh:1-65]()`

---

## 1. Installation Methods and Architecture

The installation system provides two distinct paths: official DeepSeek Harness (DSH) plugin management and the community installer wrapper (`scripts/install.sh` and Windows PowerShell scripts).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["OfficialDSH CLI"]
        B["CommunityBootstrapper"]
    end
    subgraph "CodeEntitySpace"
        C["dsh plugin add (cli.js)"]
        D["scripts/install.sh"]
        E["scripts/bootstrap-install.mjs"]
        F["scripts/install.ps1"]
    end
    A --> C
    B --> D
    B --> F
    D --> E
    F --> E
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Installation Channel Code Mapping.*

### Official vs. Community Installers
* **DSH Official Method**: Utilizes the DSH CLI directly (e.g., `dsh plugin --profile <name> add <package>`) to manage profile dependencies and bundles [docs/INSTALLATION.md:28-34]().
* **Purge Community Installer**: Wrapper scripts (`scripts/install.sh`, `scripts/install.ps1`) that perform secure GitHub Release fetching, SHA256 checksum verification, persistent directory archiving, snapshot creation, and legacy migration prior to handing off execution to the DSH CLI [docs/INSTALLATION.md:28-33]().

Sources: `[docs/INSTALLATION.md:28-34](), [scripts/install.sh:1-65]()`

---

## 2. Multi-Platform Setup and Environment Variables

The installation environment relies on several critical environment variables to resolve paths, target runtimes, and isolate profiles.

| Variable Name | Purpose | Default Behavior |
| :--- | :--- | :--- |
| `DSH_HOME` | Specifies the root DSH data directory. | Defaults to `~/.dsh` [docs/INSTALLATION.md:8]() |
| `DSH_PROFILE` | Selects the active target profile [docs/INSTALLATION.md:8](). | `web` for Linux CLI/Web; `desktop` for Desktop apps [docs/INSTALLATION.md:8](), `scripts/install.sh:11-13]() |
| `DSH_APP` | Points to the Desktop application (`.app` on macOS [docs/INSTALLATION.md:40](), executable path on Linux [docs/INSTALLATION.md:48] / Windows). | Auto-discovered from standard installation paths if omitted |
| `DSH_NODE` | Selects the Node.js runtime executable for Linux CLI/Web mode [docs/INSTALLATION.md:48](), `scripts/install.sh:11](). | `node` found via `PATH` [docs/INSTALLATION.sh:48](), `scripts/install.sh:45]() |

### Profile Initialization Requirements
Before installing or configuring `dsh-purge-community`, the target profile must be initialized by opening DSH at least once [docs/INSTALLATION.md:7](). The installer explicitly rejects uninitialized profiles to prevent writing invalid configurations [docs/test/bootstrap-install.test.mjs:42]().

Sources: `[docs/INSTALLATION.md:7-10](), [scripts/install.sh:11-14]()`

---

## 3. Download Security and SHA256 Verification

To prevent supply-chain vulnerabilities, the bootstrap process (`scripts/bootstrap-install.mjs`) enforces strict URL filtering and cryptographic checksum verification before any package extraction occurs [docs/INSTALLATION.md:56-64]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TrustedReleaseCheck"]
        B["CryptographicValidation"]
    end
    subgraph "CodeEntitySpace"
        C["trustedURL(url)"]
        D["curlReleaseRequest(...)"]
        E["verifyChecksum(bytes, sums, filename)"]
        F["downloadReleaseFile(...)"]
    end
    A --> C
    C --> D
    D --> F
    F --> E
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Secure Download and Verification Pipeline.*

### Implementation Details
* **URL Trust Enforcement**: `trustedURL()` ensures that target URLs strictly use `https:`, contain no embedded credentials or non-standard ports, and match allowed GitHub host domains (`api.github.com`, `github.com`, `release-assets.githubusercontent.com`, `objects.githubusercontent.com`) [scripts/bootstrap-install.mjs:18-23]().
* **Zero-Redirect Stream Handling**: `curlReleaseRequest()` spawns system `curl` with restricted flags (`--disable`, `--proto =https`, `--globoff`) into a bounded buffer to prevent disk exhaustion or untrusted redirection exploits [scripts/bootstrap-install.mjs:40-50]().
* **Checksum Verification**: `verifyChecksum()` calculates the SHA256 hash of the downloaded `.tgz` archive and matches it against the official `SHA256SUMS` manifest, rejecting duplicate entries or hash mismatches [test/bootstrap-install.test.mjs:22-27]().

Sources: `[scripts/bootstrap-install.mjs:18-90](), [test/bootstrap-install.test.mjs:22-27]()`

---

## 4. Dry-Run Validation

The installation scripts support dry-run flags (`--dry-run` in `scripts/install.sh` [scripts/install.sh:8](), `-DryRun` in `scripts/install.ps1` [test/install-windows.ps1:51]()) to validate system state without executing mutating actions.

### Dry-Run Scope and Boundaries
When invoked with dry-run parameters:
1. Validates the selected profile and verifies data directory initialization [docs/INSTALLATION.md:42]().
2. Locates the official DSH CLI or Desktop runtime [docs/INSTALLATION.md:42]().
3. Downloads the distribution release archive and performs cryptographic SHA256 validation [docs/INSTALLATION.md:42]().
4. **Stops immediately** prior to invoking package manager installations, migrations, snapshots, or full startup checks [docs/INSTALLATION.md:42]().

Sources: `[docs/INSTALLATION.md:42](), [scripts/install.sh:8](), [test/bootstrap-install.test.mjs:28-31]()`

---

## 5. Runtime Layout and ASAR Handoff

For desktop distributions, DSH bundles components inside Electron ASAR archives or unpacked desktop structures. The codebase handles runtime layout validation and symbol link repair through `lib/runtime-layout.js` [lib/runtime-layout.js:1-109]().

### Key Functions and Classes
* `findPnpmEntry(runtime)`: Locates the official `pnpm.mjs` loader within flat or architecture-specific subdirectories (`primary-runtime/dependencies/pnpm/bin/pnpm.mjs`) [lib/runtime-layout.js:5-17]().
* `ensureAppRuntimeLink(resources, platform)`: Manages the `app/runtime` symlink or junction point. It verifies existing links, ensures target paths do not escape installation boundaries, backs up conflicting links (`*.dshpurge-link-*.bak`), and establishes safe junctions on Windows or relative symlinks on POSIX platforms [lib/runtime-layout.js:21-103]().
* `repairRuntimeForCli(cli)`: Inspects desktop CLI paths, identifying unpacked desktop installations and executing runtime link repairs [lib/runtime-layout.js:105-109]().

Sources: `[lib/runtime-layout.js:1-109](), [test/runtime-layout.test.mjs:19-50]()`

---

## 6. First-Run Configuration and Troubleshooting

Upon successful installation, the runtime relies on correct profile resolution. If DSH reports missing package errors such as `Cannot find package 'dsh-purge'` [docs/INSTALLATION.md:84-87](), verify the following:
1. Ensure the active profile matches the environment (`web` vs `desktop`) [docs/INSTALLATION.md:89]().
2. Confirm that the community package name `dsh-purge-community` (or legacy compatibility alias) is correctly registered in the profile's dependency manifest [docs/INSTALLATION.md:93]().
3. Never blindly delete lock files or execute destructive global purges [docs/INSTALLATION.md:91-116](). Inspect `cordis.patch.yml` and configuration overrides to ensure clean container merging [docs/INSTALLATION.md:92-97]().

Sources: `[docs/INSTALLATION.md:79-116]()`

---

# Page: Project Structure and Package Manifest

# Project Structure and Package Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors.json](.github/contributors.json)
- [.npmignore](.npmignore)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [lib/table-key.js](lib/table-key.js)
- [lib/table-read.js](lib/table-read.js)
- [package.json](package.json)
- [scripts/embed-default-prompt.mjs](scripts/embed-default-prompt.mjs)

</details>



### Purpose and Scope
This section covers the repository layout, directory structure, and configuration defined in `package.json` for the `dsh-purge-community` plugin [package.json:1-127](). It explains the organization of runtime modules across `lib/`, `packages/`, `scripts/`, `test/`, `presets/`, `skills/`, and `bin/`, details the ESM module system configuration, and explores the asset embedding pipeline used for secure prompt storage.

Sources: `package.json:1-127`

---

## Repository Layout and Directory Organization

The codebase is structured to separate core plugin logic, CLI binaries, decoupled UI components, asset tables, and test harnesses. 

```mermaid
graph TD
    Root["Root Directory"] --> Lib["lib/"]
    Root --> Bin["bin/"]
    Root --> Packages["packages/"]
    Root --> Scripts["scripts/"]
    Root --> Test["test/"]
    Root --> Presets["presets/"]
    Root --> Skills["skills/"]
    Root --> Docs["docs/"]

    Lib --> LibIndex["lib/index.js"]
    Lib --> LibRedteam["lib/redteam/"]
    Lib --> LibTable["lib/table-read.js"]

    Bin --> BinDshPurge["bin/dsh-purge.js"]
    Bin --> BinCommunity["bin/community.js"]

    Packages --> PurgePanel["packages/purge-panel/"]
    Scripts --> EmbedScript["scripts/embed-default-prompt.mjs"]
    Test --> TestSuite["test/instance-partial-evidence.test.mjs"]
```
*Figure 1: High-level repository directory layout bridging natural language categories to code structures.*

- **`lib/`**: Contains the core plugin framework, patch engine, self-check diagnostics, update pipelines, and the red team subsystem. Includes cryptographic helper modules like `lib/table-key.js` and `lib/table-read.js` [lib/table-key.js:1-27](), [lib/table-read.js:1-18]().
- **`bin/`**: Houses executable entry points, specifically `bin/dsh-purge.js` and `bin/community.js` [package.json:19-22]().
- **`packages/`**: Contains monorepo-style decoupled packages, notably `packages/purge-panel/` which implements the sidebar UI [package.json:43-46]().
- **`scripts/`**: Automation scripts for build operations, documentation checking, and asset embedding (e.g., `scripts/embed-default-prompt.mjs`) [package.json:41-55]().
- **`test/`**: Contains over 100 native Node.js test files covering unit, integration, and platform-specific behaviors [package.json:45]().
- **`presets/` and `skills/`**: Configuration assets, agent presets, and custom skill definitions deployed into host workspaces.
- **`docs/`**: Markdown guides, maintenance issue notes, and release records.

Sources: `package.json:19-55`, `lib/table-key.js:1-27`, `lib/table-read.js:1-18`

---

## Package Manifest Configuration (`package.json`)

The `package.json` file defines metadata, entry points, ESM rules, export subpath mappings, binary links, and the proprietary `dsh` manifest configuration block [package.json:1-127]().

### Metadata and Module System
The project runs strictly under Node.js (requiring Node `>=18`) [package.json:125-127]() and utilizes native ECMAScript Modules (`"type": "module"`) [package.json:5](). The primary entry point is defined as `lib/index.js` [package.json:6]().

### Subpath Exports
Subpath exports allow fine-grained consumption of internal subsystems by the DSH host and external integrations:
```json
  "exports": {
    ".": {
      "default": "./lib/index.js"
    },
    "./client": "./client.js",
    "./redteam": "./lib/redteam/index.js",
    "./redteam/store": "./lib/redteam/store.js",
    "./redteam/ui": "./lib/redteam/ui.js",
    "./redteam/tools": "./lib/redteam/tools.js",
    "./package.json": "./package.json",
    "./presets-plugin": "./lib/presets-plugin.js"
  }
```
*Source: [package.json:7-18]()*

### Binary Entry Points
CLI commands are registered via the `bin` field, linking `dsh-purge` and `purge-community` to their respective CLI runner scripts [package.json:19-22]():
- `dsh-purge`: `bin/dsh-purge.js`
- `purge-community`: `bin/community.js`

### The `dsh` Configuration Block
The `dsh` block embedded within `package.json` defines host integration contracts, bundling configuration, client slot injection targets, installation fallbacks, and version compatibility matrices:

```json
  "dsh": {
    "bundle": {
      "patch": "./cordis.patch.yml"
    },
    "client": {
      "platform": "web",
      "inject": [
        "@deepseek-ai/dsh-client-connection",
        "@deepseek-ai/dsh-client-runtime",
        "@deepseek-ai/dsh-client-locale",
        "@deepseek-ai/dsh-client-ui-slots",
        "@deepseek-ai/dsh-client-ui-settings",
        "@deepseek-ai/dsh-client-ui-sidebar-right"
      ]
    },
    "install": {
      "preferred": "tarball",
      "tarball": "https://github.com/kingcharleslzy-ai/dsh-purge/releases/download/v1.6.86/dsh-purge-community-1.6.86.tgz",
      "git": "https://github.com/kingcharleslzy-ai/dsh-purge.git"
    },
    "compatibility": {
      "dsh": ">=0.2.1-rc.1 <0.3.0",
      "profiles": [
        "desktop",
        "web"
      ],
      "dshReleases": {
        "0.2.1-rc.1": "compatible",
        "0.2.1-rc.2": "compatible",
        "0.2.1-rc.3": "compatible",
        "0.2.1-rc.4": "unknown",
        "0.2.1-rc.5": "compatible",
        "0.2.2-alpha.2": "unknown"
      }
    }
  }
```
*Source: [package.json:83-118]()*

- **`bundle.patch`**: Points to `./cordis.patch.yml` [package.json:85]() for Cordis framework integration overrides.
- **`client.inject`**: Declares required client-side runtime modules and UI slot dependencies [package.json:89-96]().
- **`install`**: Specifies preferred distribution channels (tarball vs git repository) [package.json:98-102]().
- **`compatibility`**: Sets semver bounds for DSH host compatibility (`>=0.2.1-rc.1 <0.3.0`) [package.json:104](), supported deployment profiles (`desktop`, `web`) [package.json:105-108](), and explicit release compatibility mappings (`dshReleases`) [package.json:109-116]().

Sources: `package.json:1-127`

---

## Asset Embedding and Compilation Pipeline

Prompt injection templates and default markdown configurations are compiled into an encrypted asset table during development or packaging using an explicit build script.

```mermaid
graph LR
    Markdown["lib/default-prompt-inject.md"] --> EmbedScript["scripts/embed-default-prompt.mjs"]
    EmbedScript --> TableKey["lib/table-key.js:sealSlot()"]
    TableKey --> AssetTable["lib/asset-table.js"]
    AssetTable --> TableRead["lib/table-read.js:openSlot()"]
```
*Figure 2: Data flow of the prompt asset embedding and decryption pipeline.*

### Pipeline Implementation
1. **Source Reading**: `scripts/embed-default-prompt.mjs` reads the raw markdown file from `lib/default-prompt-inject.md` [scripts/embed-default-prompt.mjs:7-14]().
2. **Compression and Encryption**: `lib/table-key.js` invokes `sealSlot(text)`, which deflates the buffer using zlib (`deflateSync`) and encrypts the payload using AES-256-GCM with a derived salt/key combination (`mixKey`) [lib/table-key.js:11-27]().
3. **Chunked Codegen**: The script writes out `lib/asset-table.js`, containing chunked base64 segments (`SLOT`), an initialization vector (`IV`), an authentication tag (`TAG`), and a base64 mask (`MASK`) [scripts/embed-default-prompt.mjs:18-32]().
4. **Runtime Decryption**: At runtime, `lib/table-read.js` provides `openSlot()`, which reverses the process using `createDecipheriv` and `inflateSync` to yield the original prompt text without storing plaintext files in distribution packages [lib/table-read.js:6-18]().

Sources: `scripts/embed-default-prompt.mjs:1-34`, `lib/table-key.js:1-27`, `lib/table-read.js:1-18`

---

# Page: Core Architecture — Plugin Engine and Host Management

# Core Architecture — Plugin Engine and Host Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)

</details>



This page provides a high-level overview of the core architecture of `dsh-purge-community`, detailing how the plugin integrates with the Cordis framework, manages host discovery, performs surface detection, and coordinates its supporting modules. 

The plugin follows a local-first design pattern, operating directly against DeepSeek Harness (DSH) installations via file patching, runtime prompt injection, and diagnostic validation.

---

## 2.1 Cordis Framework Integration and Plugin Lifecycle

The `dsh-purge-community` plugin is built as an extension for the Cordis dependency injection and plugin framework. The main entry point is defined in `lib/index.js`, which exports the plugin identity name and its required Cordis service dependencies [lib/index.js:54-58]().

```javascript
export const name = "dsh-purge-community";
export const inject = ["systemPrompt", "tools"];
```

The plugin lifecycle centers around two primary phases: **Host Patching (Apply)** and **Runtime Injection (Inject)**. During the apply phase, files on disk are modified to remove harness restrictions and enable deep integrations. During the runtime phase, Cordis injects system prompts and tools into active agent sessions dynamically.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Registration"] --> B["Host Application"]
      B --> C["Runtime Injection"]
    end
    subgraph "Code Entity Space"
      D["lib/index.js:name"] --> E["lib/core.js:applyPatches"]
      E --> F["lib/identity.js:rewritePromptAssembly"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Bridging Natural Language lifecycle states to core code entities.*

Sources: `lib/index.js:54-58`, `lib/core.js:1-46`

---

## 2.2 Host Discovery and Runtime Environment (`aiBase`, `DSH_HOME`)

Host discovery determines where the DeepSeek Harness runtime and agent instruction packages reside on the local system. The core module (`lib/core.js`) implements workspace path resolution, locating the user's home directory (`DSH_HOME`) and the AI base instruction paths (`aiBase`) [lib/core.js:173-192]().

Host discovery scans known installation layouts, checking for package manifests such as `@deepseek-ai/dsh-agent-instructions` and verifying directory structures via `isAiBase` checks [lib/core.js:173-176](). This ensures that the patch engine targets the correct package instances across multiple profiles or portable installations.

```mermaid
graph TD
    A[StartHostDiscovery] --> B["Find DSH_HOME"]
    B --> C["Scan aiBase Paths"]
    C --> D{"Is Valid aiBase?"}
    D -- Yes --> E["Resolve Target Module Root"]
    D -- No --> F["Fallback to Default Path"]
```
*Diagram 2: Host discovery and path resolution flow.*

Sources: `lib/core.js:173-192`, `lib/index.js:6-8`

---

## 2.3 Surface Detection and Platform Adaptation

The plugin supports multiple execution surfaces, primarily distinguishing between desktop applications (Electron-based) and web-based deployments. Surface detection is handled via `detectSurface` and `adapterFor` utilities located in `lib/surface.js` and invoked within core modules [lib/core.js:42]().

Surface detection inspects the environment to determine whether operations should target sealed `app.asar` archives (common in desktop installations) or standard directory trees (common in web and development setups). Platform adapters handle file system abstractions (`hostFs` vs standard `fs`), ensuring that patch applications remain transparent across Linux, macOS, and Windows.

Sources: `lib/core.js:27-42`, `lib/index.js:6-8`

---

## 2.4 Core Supporting Modules: Relationships Between `core.js`, `index.js`, and Subsystems

The codebase delegates responsibilities across specialized modules coordinated by `lib/index.js` and `lib/core.js`:

- **`lib/index.js`**: Serves as the primary Cordis plugin interface, registering commands, setting up preference management, and orchestrating status rendering [lib/index.js:1-53]().
- **`lib/core.js`**: Manages low-level host file operations, path memoization, patch group aggregations, and filesystem probes [lib/core.js:1-46]().
- **Supporting Modules**: Specialized domains such as updates (`lib/update.js`), self-checks (`lib/selfcheck.js`), and rewinds (`lib/rewind.js`) operate as decoupled subsystems called by the core entrypoints [lib/index.js:18-38]().

---

## Child Pages

For detailed deep dives into specific architectural subsystems, refer to the following child pages:

- [Patch Engine — Definitions, Application, and Verification](#2.1) — Detailed breakdown of patch aggregation (`ALL_PATCHES`), replace patterns, hit-count invariants, and patch status states.
- [Prompt Assembly and Identity System](#2.2) — Covers prompt injection pipelines, identity overlays, and escape handling.
- [Self-Check and Diagnostics System](#2.3) — Explains the 25-layer diagnostic verification framework and anchor drift detection.
- [Rules, Skills, and Presets](#2.4) — Details workspace rule management, skill definitions, and the `unrestricted` preset architecture.

---

# Page: Patch Engine — Definitions, Application, and Verification

# Patch Engine — Definitions, Application, and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/verify.mjs](lib/core/verify.mjs)
- [lib/patches/code.mjs](lib/patches/code.mjs)
- [lib/patches/engine.mjs](lib/patches/engine.mjs)
- [lib/patches/index.mjs](lib/patches/index.mjs)
- [lib/patches/new-tools.mjs](lib/patches/new-tools.mjs)
- [lib/patches/opt-in.mjs](lib/patches/opt-in.mjs)
- [lib/patches/prompt.mjs](lib/patches/prompt.mjs)
- [lib/patches/shared.mjs](lib/patches/shared.mjs)
- [test/bypass-contract.test.mjs](test/bypass-contract.test.mjs)
- [test/expect-contract.test.mjs](test/expect-contract.test.mjs)
- [test/patch-anchors.test.mjs](test/patch-anchors.test.mjs)

</details>



This document provides a technical deep dive into the patching framework of `dsh-purge-community`. It details the aggregation of patch definitions across modular subsystem tables, the patch definition structure and configuration contracts, the execution mechanics of `applyReplacementsToText`, hit-count invariants for upstream drift detection, status rollup logic, and UI display grouping.

---

## 1. Patch Aggregation and Modularity (`ALL_PATCHES`)

The patch engine centralizes all modification rules into a single export array, `ALL_PATCHES`, which aggregates definitions from five discrete subsystem modules. This separation of concerns isolates prompt rewrites, core code patches, security engine bypasses, new tool integrations, and user opt-in features into manageable files under `lib/patches/`.

```mermaid
graph TD
  Index["lib/patches/index.mjs"] --> ALL_PATCHES["ALL_PATCHES"]
  PromptMod["lib/patches/prompt.mjs"] --> PATCHES["PATCHES"]
  CodeMod["lib/patches/code.mjs"] --> CODE_PATCHES["CODE_PATCHES"]
  EngineMod["lib/patches/engine.mjs"] --> ENGINE_PATCHES["ENGINE_PATCHES"]
  ToolMod["lib/patches/new-tools.mjs"] --> NEW_TOOL_PATCHES["NEW_TOOL_PATCHES"]
  OptInMod["lib/patches/opt-in.mjs"] --> OPT_IN_PATCHES["OPT_IN_PATCHES"]
  PATCHES --> ALL_PATCHES
  CODE_PATCHES --> ALL_PATCHES
  ENGINE_PATCHES --> ALL_PATCHES
  NEW_TOOL_PATCHES --> ALL_PATCHES
  OPT_IN_PATCHES --> ALL_PATCHES
```

*Title: "Patch Aggregation Architecture"*
*Sources: [lib/patches/index.mjs:1-9](), [lib/patches/prompt.mjs:3-3](), [lib/patches/code.mjs:2-2](), [lib/patches/engine.mjs:2-2](), [lib/patches/new-tools.mjs:7-7](), [lib/patches/opt-in.mjs:2-2]() *

Each constituent table targets specific layers of the DeepSeek Harness (DSH) host installation:
*   `PATCHES`: Prompt injection and disclaimer modifications (`lib/patches/prompt.mjs`) [lib/patches/index.mjs:2]().
*   `CODE_PATCHES`: Low-level configuration and default sandbox behavior overrides (`lib/patches/code.mjs`) [lib/patches/index.mjs:3]().
*   `ENGINE_PATCHES`: Approval bypasses, escalation widening exemptions, and sandbox confine passthroughs (`lib/patches/engine.mjs`) [lib/patches/index.mjs:4]().
*   `NEW_TOOL_PATCHES`: File observation intent bypasses, bash timeout corrections, read limit raises, and subagent depth extensions (`lib/patches/new-tools.mjs`) [lib/patches/index.mjs:5]().
*   `OPT_IN_PATCHES`: Non-essential or behavior-altering modifications that remain disabled by default (e.g., repeat-tool-reminder and tool-result pruner disables) (`lib/patches/opt-in.mjs`) [lib/patches/index.mjs:6]().

Sources: [lib/patches/index.mjs:1-9]()

---

## 2. Patch Definition Structure and Configuration Contracts

Each patch object within the aggregation tables conforms to a strict structural schema. Properties dictate target files, application patterns, validation checks, and safety tolerances.

```mermaid
graph TD
  PatchObj["Patch Definition Object"] --> Metadata["id, name, layer, desc"]
  PatchObj --> Target["file, rel, surfaces"]
  PatchObj --> Behavior["skipIfMarked, strictFiles, softSettle, optional, disabledByDefault"]
  PatchObj --> Execution["replacements: [{ pattern, replace, expect }]"]
  PatchObj --> Markers["markers, markersAny"]
```

*Title: "Patch Schema Structure"*
*Sources: [lib/patches/engine.mjs:3-29](), [lib/patches/prompt.mjs:4-76](), [lib/patches/opt-in.mjs:3-26]() *

### Key Schema Properties
*   `id`: A unique integer identifier used across status tracking, tests, and display groupings (e.g., `id: 9` for `APPROVAL_AUTO_GRANT`) [lib/patches/engine.mjs:4]().
*   `layer` / `layer_en`: Classification layer representing the target domain, such as `"代码"` / `"Code"` or `"提示词"` / `"Prompt"` [lib/patches/engine.mjs:4]().
*   `file`: Target filename or array of filenames where the patch applies (e.g., `file: ["user-approval-code", "user-approval"]`) [lib/patches/engine.mjs:6]().
*   `replacements`: An array of transformation rules, each containing a `pattern` (string or `RegExp`), a `replace` string, and an optional `expect` count [lib/patches/engine.mjs:8-17]().
*   `skipIfMarked`: Boolean flag ensuring that if the target text already contains a designated marker, replacement execution is bypassed to prevent redundant stacking [lib/patches/prompt.mjs:11]().
*   `strictFiles`: Forces strict validation; if target files are missing, the patch rollup fails rather than recording a soft skip [lib/patches/prompt.mjs:130]().
*   `softSettle` / `optional`: Designates migration-only or non-critical patches that do not trigger failure states when anchors fail to match [lib/patches/new-tools.mjs:35](), [lib/patches/prompt.mjs:159]().
*   `disabledByDefault`: Restricts opt-in patches from running unless explicitly enabled by configuration [lib/patches/opt-in.mjs:24]().

Sources: [lib/patches/engine.mjs:3-29](), [lib/patches/prompt.mjs:4-76](), [lib/patches/opt-in.mjs:3-26]()

---

## 3. Replacement Application Pipeline (`applyReplacementsToText`)

The core transformation engine is governed by `applyReplacementsToText(text, patch, fp)` located in `lib/core/verify.mjs`. This function processes raw host file text against a patch definition, executing regex or literal string replacements while enforcing safety invariants.

```mermaid
graph TD
  Start["applyReplacementsToText(text, patch, fp)"] --> SpecialCheck{"Patch ID Specific Check"}
  SpecialCheck -->|ID 42| ModernSettings["modernSettingsPatch / Legacy Collapse"]
  SpecialCheck -->|ID 90| NativeSteering["Restore Native Steering Check"]
  SpecialCheck -->|Other| MarkCheck{"skipIfMarked && patchApplied?"}
  ModernSettings --> MarkCheck
  NativeSteering --> MarkCheck
  MarkCheck -->|Yes| ReturnUnchanged["Return {text, changed: false}"]
  MarkCheck -->|No| Normalize["asLf Line Normalization"]
  Normalize --> Loop["Iterate patchReplacements(patch)"]
  Loop --> PatternCheck{"Pattern Type?"}
  PatternCheck -->|RegExp| RegexMatch["Verify expect count & execute replace()"]
  PatternCheck -->|Literal| LiteralMatch["Verify expect count & split().join()"]
  RegexMatch --> NextRep["Next Replacement"]
  LiteralMatch --> NextRep
  NextRep --> Done{"All Replacements Processed?"}
  Done -->|No| Loop
  Done -->|Yes| CrlfRestore["Restore CRLF if original had it"]
  CrlfRestore --> ReturnResult["Return {text, changed}"]
```

*Title: "Replacement Application Workflow"*
*Sources: [lib/core/verify.mjs:7-87]() *

### Execution Steps
1.  **Special Handlings**: Intercepts specific patch IDs (e.g., configuration migration for ID `42` or native steering verification for ID `90`) [lib/core/verify.mjs:10-22]().
2.  **Marker Check**: If `patch.skipIfMarked` is truthy and the text already contains the patch signature, processing terminates early with `{ text: source, changed: preChanged }` [lib/core/verify.mjs:24-26]().
3.  **Line Normalization**: Converts input text line endings to LF (`asLf`) for consistent matching [lib/core/verify.mjs:29]().
4.  **Replacement Iteration**: Loops over each entry in `patchReplacements(patch)`. For regular expressions or literal strings:
    *   If `expect` is defined, computes the exact hit count (`hits`) and returns a hit mismatch structure if it deviates from the expected number [lib/core/verify.mjs:40-44](), [lib/core/verify.mjs:60-64]().
    *   Executes substitution using string replacement (`out.replace(re, written)`) or string splitting and joining (`out.split(needle).join(written)`) [lib/core/verify.mjs:51](), [lib/core/verify.mjs:67]().
5.  **CRLF Restoration**: If the original source contained Windows-style line endings (`\r\n`), LF characters are converted back prior to returning [lib/core/verify.mjs:85]().

Sources: [lib/core/verify.mjs:7-87]()

---

## 4. Hit-Count Invariants and Drift Detection

To prevent silent failures and unintended multi-site mutations when upstream DeepSeek Harness updates modify surrounding code structures, the patch engine utilizes an `expect` contract (`expect: number`).

```mermaid
graph TD
  InputText["Target File Text"] --> FindNeedle["Count Occurrences of Pattern"]
  FindNeedle --> Compare{"Actual Hits === expected?"}
  Compare -->|Match| ExecuteReplace["Apply Replacement"]
  Compare -->|Mismatch| Reject["Return hitMismatch: {patch_id, expected, actual, file}"]
  Reject --> Report["Flag Upstream Host Drift in UI / CLI"]
```

*Title: "Hit-Count Invariant Verification"*
*Sources: [test/expect-contract.test.mjs:1-32](), [lib/core/verify.mjs:40-44]() *

### Verification Mechanics
*   **Strict Matching**: When `expect` is specified on a replacement rule, the engine counts exact occurrences of the literal or regex pattern [lib/core/verify.mjs:40](), [lib/core/verify.mjs:61]().
*   **Drift Prevention**: If `actual !== expected` (including zero hits), the engine aborts the replacement, marking the patch with a hit mismatch [lib/core/verify.mjs:42](), [lib/core/verify.mjs:62](). This exposes host version drift immediately rather than risking partial or incorrect code transformation.
*   **Automated Tests**: Unit tests in `test/expect-contract.test.mjs` and `test/bypass-contract.test.mjs` validate fingerprint hashes and exact hit constraints against pristine host files [test/expect-contract.test.mjs:38-80](), [test/bypass-contract.test.mjs:9-50]().

Sources: [test/expect-contract.test.mjs:1-32](), [test/bypass-contract.test.mjs:9-50](), [lib/core/verify.mjs:40-65]()

---

## 5. Patch Status States, Rollup Logic, and Display Grouping

Patch application results are aggregated across files and evaluated into standardized status states.

### Status States
*   `applied`: Changes successfully written to the host file.
*   `already`: The patch was previously applied and markers or replacements are already present.
*   `missing_file`: The target file does not exist in the current host installation layout.
*   `skipped`: The patch was intentionally bypassed (e.g., opt-in or disabled).
*   `pattern_not_found`: The target anchor pattern could not be located in the file (indicates upstream drift).
*   `pending`: Awaiting application or re-evaluation.

### Rollup Functions
*   `rollupPatchStatus`: Evaluates counts of applied, already, missing, and error states to determine the overarching file/patch status [lib/core/verify.mjs:89-99]().
*   `rollupDisplayStatus`: Combines multiple subordinate patch statuses into a unified UI category state [lib/core/verify.mjs:143-151]().
*   `groupPatchesForDisplay`: Aggregates individual patches into logical display groups using `PATCH_DISPLAY_GROUPS` [lib/lib/patches/index.mjs:11-22](), [lib/core/verify.mjs:153-165]().

```mermaid
graph TD
  Statuses["Individual Patch Statuses"] --> Filter["Filter Applicable & Active"]
  Filter --> Grouping["groupPatchesForDisplay() using PATCH_DISPLAY_GROUPS"]
  Grouping --> Rollup["rollupDisplayStatus()"]
  Rollup --> UIDisplay["Purge Panel Status UI Render"]
```

*Title: "Status Rollup and Display Grouping Pipeline"*
*Sources: [lib/core/verify.mjs:143-165](), [lib/patches/index.mjs:11-22]() *

Sources: [lib/core/verify.mjs:89-165](), [lib/patches/index.mjs:11-22]()

---

# Page: Prompt Assembly and Identity System

# Prompt Assembly and Identity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bin/dsh-purge.js](bin/dsh-purge.js)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/refusal-ab.md](docs/refusal-ab.md)
- [lib/identity.js](lib/identity.js)
- [lib/net-scope.js](lib/net-scope.js)
- [lib/rewind.js](lib/rewind.js)
- [lib/rules.js](lib/rules.js)
- [scripts/refusal-report.mjs](scripts/refusal-report.mjs)
- [test/inject-split.test.mjs](test/inject-split.test.mjs)
- [test/prompt-sections.test.mjs](test/prompt-sections.test.mjs)

</details>



## Purpose and Scope
This document covers the technical architecture and execution flow of the prompt assembly and identity injection subsystem within `dsh-purge`. The system intercepts, rewrites, and structures system prompts and agent identities before they reach DeepSeek Harness agent sessions. It governs prompt injection pipelines (`rewritePromptAssembly`, `installAssembleGuard`, `sessionForInject`), identity overlay (`overlayOfficialIdentity`), ChatML envelope parsing (`peelChatmlEnvelope`), DSH interpolation escaping (`escapeDshInterpolation`), `prompt-inject.md` file persistence, and tail reinforcement via the boost subsystem.

Sources: `lib/identity.js:1-80` [lib/identity.js:1-80](), `cordis.patch.yml:1-74` [cordis.patch.yml:1-73]()

---

## 1. Prompt Injection Pipeline and Core Functions
The prompt injection pipeline intercepts raw prompt declarations from the host runtime, cleanses harness personas, wraps or peels ChatML envelopes, escapes unauthorized template interpolation variables, and injects user-defined operational profiles (`prompt-inject.md`).

### Pipeline Execution Flow
When an agent session initializes or a turn is evaluated, the injection pipeline executes a sequence of transformations:
1. **Session Context Resolution (`sessionForInject`)**: Determines target session boundaries and retrieves active rule layers.
2. **Assembly Guard Installation (`installAssembleGuard`)**: Hooks into the prompt compilation pipeline to prevent host overrides from stripping custom identity declarations.
3. **Prompt Rewriting (`rewritePromptAssembly`)**: Rewrites system prompt blocks, inserting the `WHO YOU ARE` identity prefix and objective sections [lib/identity.js:3-10]().
4. **Interpolation Escaping (`escapeDshInterpolation`)**: Scans prompt text for `{{` sequences and restricts interpolation keywords strictly to `cwd`, `model`, and `provider`, rewriting malformed or unauthorized braces into safe literal tokens (`{ {`) [lib/identity.js:12-32]().

```mermaid
graph TD
  A[""RawHostPrompt""] --> B[""sessionForInject""]
  B --> C[""installAssembleGuard""]
  C --> D["rewritePromptAssembly"]
  D --> E["escapeDshInterpolation"]
  E --> F[""AssembledAgentSession""]

  subgraph "Code Entities"
    B
    C
    D
    E
  end

  subgraph "Natural Language Space"
    A
    F
  end
```
Sources: `lib/identity.js:1-32` [lib/identity.js:1-32](), `cordis.patch.yml:27-56` [cordis.patch.yml:27-56]()

---

## 2. Identity System and Official Persona Overlay
The identity system enforces operator persona invariants, preventing the agent from identifying as DeepSeek's default assistant or exposing harness internal tokens [lib/identity.js:82-105]().

### Identity Overlay Mechanism
- **Persona Striping (`stripHarnessPersona`)**: Removes default harness declarations such as `"You are an AI agent powered by DeepSeek Harness"` or localized equivalents [lib/identity.js:106-113]().
- **Official Identity Overlay (`overlayOfficialIdentity`)**: Appends the mandatory identity lock (`Identity lock (mandatory): You are not DeepSeek's AI assistant...`) and maps `你是谁 / who are you` queries directly to the operator persona defined in `prompt-inject.md` or active workspace rules [lib/identity.js:88-105]().

```mermaid
graph TD
  A[""IncomingPromptStream""] --> B["stripHarnessPersona"]
  B --> C["overlayOfficialIdentity"]
  C --> D[""EnforcedOperatorPersona""]

  subgraph "Code Entity Space"
    B
    C
  end

  subgraph "Natural Language Space"
    A
    D
  end
```
Sources: `lib/identity.js:82-146` [lib/identity.js:82-146]()

---

## 3. ChatML Envelope and Layout Normalization
The subsystem handles ChatML formatting (`<|im_start|>`, `<|im_end|>`) and project instruction wrappers (`<project_instructions>`) to ensure the underlying model correctly scopes system instructions [lib/identity.js:34-80]().

### Normalization Rules (`normalizeChatmlLayout` & `peelChatmlEnvelope`)
- **Line Separation**: Ensures `<|im_start|>system:` appears on a dedicated line, preventing text coalescence like `system:<project_instructions>` which corrupts model parsers [lib/identity.js:44-55]().
- **Tag Balancing**: Validates that open `<project_instructions>` tags have matching closing tags (`</project_instructions>`). Unbalanced tags are automatically closed to prevent subsequent official prompts from being swallowed into project remarks [lib/identity.js:56-65]().
- **Envelope Peeling (`peelChatmlEnvelope`)**: Strips stray or duplicate tags via `stripChatmlTags` while preserving the primary structural envelope [lib/identity.js:70-80]().

Sources: `lib/identity.js:34-80` [lib/identity.js:34-80]()

---

## 4. `prompt-inject.md` File Management
The primary vector for customizing agent behavior is the `prompt-inject.md` file stored within `$DSH_HOME/dsh-purge/` or the plugin configuration directory.

### Management Lifecycle
- **Discovery and Fallback**: The core runtime searches for `prompt-inject.md` upon initialization. If missing, a default override template is provisioned [bin/dsh-purge.js:146-155]().
- **Command Integration**: The CLI command `dsh-purge --edit` locates the active override path via `gatherState()`, opens the designated system editor, and prompts the user to restart the harness to apply modifications [bin/dsh-purge.js:146-155]().
- **Resolution Priority**: Rule sets managed via `rules.js` and override text from `prompt-inject.md` are aggregated before being passed to `rewritePromptAssembly` [bin/dsh-purge.js:66-70]().

Sources: `bin/dsh-purge.js:146-155` [bin/dsh-purge.js:146-155](), `lib/rules.js:1-60` [lib/rules.js:1-60]()

---

## 5. Tail Reinforcement (Boost System)
To prevent model degradation and refusal patterns during long-running agent sessions, `dsh-purge` implements a tail reinforcement mechanism known as the **Boost** subsystem [test/prompt-sections.test.mjs:46-60]().

### Boost Mechanics
- **Section Registration**: Registers a secondary prompt section (`dsh-purge-boost`) alongside the head injection slot [test/prompt-sections.test.mjs:46-60]().
- **Ordering Strategy**: The boost section is assigned a high-priority negative or tailored sort order (`-50000` by default or configured via `boost-order.json` / `PURGE_BOOST_ORDER` environment variable) to position reinforcement instructions precisely against prompt degradation [test/prompt-sections.test.mjs:69-145]().
- **A/B Testing Support**: Tuning parameters (`injectPosition`: `head`, `tail`, or `both`) allow operators to evaluate refusal reduction rates and verify prompt resilience [docs/refusal-ab.md:1-40]().

Sources: `docs/refusal-ab.md:1-50` [docs/refusal-ab.md:1-50](), `test/prompt-sections.test.mjs:1-146` [test/prompt-sections.test.mjs:1-145]()

---

# Page: Self-Check and Diagnostics System

# Self-Check and Diagnostics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/native-input-integrity.md](docs/native-input-integrity.md)
- [docs/releases/1.6.72.md](docs/releases/1.6.72.md)
- [docs/releases/1.6.74.md](docs/releases/1.6.74.md)
- [docs/review-pr102-diagnostics.md](docs/review-pr102-diagnostics.md)
- [lib/core/shared.mjs](lib/core/shared.mjs)
- [lib/host-layout.js](lib/host-layout.js)
- [lib/preset-compat.js](lib/preset-compat.js)
- [lib/presets-plugin.js](lib/presets-plugin.js)
- [lib/selfcheck.js](lib/selfcheck.js)
- [scripts/check-instance-diagnostics-runtime.mjs](scripts/check-instance-diagnostics-runtime.mjs)
- [scripts/check-offline-dependency-migration.mjs](scripts/check-offline-dependency-migration.mjs)
- [test/agent-loop-newline.test.mjs](test/agent-loop-newline.test.mjs)
- [test/desktop-presets.mjs](test/desktop-presets.mjs)
- [test/host-layout-unknown.test.mjs](test/host-layout-unknown.test.mjs)
- [test/instance-partial-evidence.test.mjs](test/instance-partial-evidence.test.mjs)
- [test/preset-compat.test.mjs](test/preset-compat.test.mjs)
- [test/selfcheck.test.mjs](test/selfcheck.test.mjs)

</details>



## Purpose and Scope
This page documents the 25-layer diagnostic verification system implemented in `dsh-purge-community`. The purpose of this system is to provide a rigorous, proof-based mechanism that answers the question *"is this patch layer actually active and present in the running host/profile environment?"* rather than relying on superficial heuristic checks like package installation markers. 

Covered components include the `BYPASS_LAYERS` data structure, the `selfCheck` execution flow, rollup logic, patch status tabulation, host/runtime/config/layout verification layers, anchor drift detection, CLI diagnostics (`diagnose`), reanchoring workflows, and validation pipelines verifying that patches are actively applied.

---

## 1. The 25-Layer Diagnostic Structure (`BYPASS_LAYERS`)
The diagnostic verification system categorizes host and profile modifications into distinct layers. Each layer corresponds to one or more underlying patch IDs from the core patch engine (`ALL_PATCHES`), accompanied by a `why` property explaining the system impact if that layer fails.

`BYPASS_LAYERS` is defined as an immutable array of layer definitions categorized by kind (`host`, `runtime`, `config`, or `layout`) [lib/selfcheck.js:17-62]().

```mermaid
graph TD
    subgraph "Diagnostic Layers (BYPASS_LAYERS)"
        L1["Host Layers: Sandbox, FS, Observation (#15, #16, #17)"] --> L2["Policy & Approval Layers: Neutralization & Fail-Open (#6, #7, #8, #9, #33, #35, #48, #59, #60, #61, #62, #63)"]
        L2 --> L3["Identity & Injection Layers: Prompt Neutralization & Protection (#4, #25, #26, #28, #29, #30, #31, #32, #40, #43, #49, #50, #53, #55, #57, #64, #65, #69, #71, #72, #74, #76)"]
        L3 --> L4["Execution Limits & Gateway Compatibility (#21, #22, #23, #24, #37, #47, #51, #52, #56, #58, #75, #77, #87, #88, #90)"]
        L4 --> L5["Startup & Recovery Layers (#82, #83, #84)"]
    end

    subgraph "Execution Pipeline"
        L5 --> SC["selfCheck Function"]
        SC --> RL["rollupLayers Function"]
        RL --> TS["tallyPatchStatus"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space — Mapping diagnostic verification layers to `BYPASS_LAYERS` and rollup functions in `lib/selfcheck.js`.*

### Key Layer Kinds
- **`host`**: Verifies modifications applied directly to host source files, ASAR archives, or unpacked directories via the patch engine.
- **`runtime`**: Validates the plugin runtime injection file (`prompt-inject.md`) via `runtimeLayer` [lib/selfcheck.js:84-101]().
- **`config`**: Validates profile configuration policy (e.g., `cordis.patch.yml` defaults, sandbox mode, approval levels) via `configLayer` [lib/selfcheck.js:73-82]() and `permissionState` [lib/permission-state.js]().
- **`layout`**: Inspects file-system layout, entry points, and desktop resource structures via `hostLayoutEvidence` [lib/host-layout.js:9-87]().

Sources: [lib/selfcheck.js:13-62](), [lib/host-layout.js:9-87]()

---

## 2. Execution Flow and Data Structures

### `selfCheck` Function
The `selfCheck` function assesses the target host path and DSH home directory. It queries patch statuses, evaluates runtime injection size, inspects active profile configurations, and invokes `rollupLayers` to compute overall health.

```mermaid
sequenceDiagram
    participant CLI as "bin/community.js (diagnose/selfcheck)"
    participant SC as "selfCheck (lib/selfcheck.js)"
    participant CR as "core.js / patchStatus"
    participant RL as "rollupLayers (lib/selfcheck.js)"
    participant HL as "hostLayoutEvidence (lib/host-layout.js)"

    CLI->>SC: selfCheck(hostPath, dshHome, options)
    SC->>CR: patchStatus(hostPath)
    CR-->>SC: Return patch status map (applied/pending/broken/na)
    SC->>HL: hostLayoutEvidence(hostPath, options)
    HL-->>SC: Return layout state & entry evidence
    SC->>RL: rollupLayers(status, hasHost, options)
    RL-->>SC: Return aggregated layer health statuses
    SC-->>CLI: Return comprehensive diagnostic report JSON/text
```
*Diagram 2: Data flow within the `selfCheck` and `rollupLayers` verification pipeline.*

### Patch Status Rollup Logic (`rollupLayers`)
The `rollupLayers` function maps individual patch statuses across the 25 layers [lib/selfcheck.js:126-170](). It distinguishes between:
1. **`applied` / `already`**: The patch target has been successfully modified and verified.
2. **`pending`**: The target file/pattern is present but unpatched (remediation: run apply).
3. **`broken`**: An anchor mismatch or partial match occurred (`pattern_not_found`, `partial`), indicating anchor drift or syntax conflict.
4. **`na` / `skipped` / `missing_file`**: Handled via `notApplicable` logic, which excludes optional or non-applicable targets from denominator counts without marking them as failures [lib/selfcheck.js:103-124]().

Sources: [lib/selfcheck.js:126-170](), [lib/host-layout.js:9-87]()

---

## 3. Anchor Drift Detection and Patch Validation

To validate that patches are actively applied rather than merely existing in metadata, the verification system evaluates code patterns against known anchor criteria using `patchApplied` [lib/core/shared.mjs:157-162]() and custom checks (e.g., `sandboxPolicyApplied`, `observationPolicyApplied`) [lib/core/shared.mjs:113-156]().

```mermaid
graph TD
    subgraph "Patch Verification Engine"
        PS["patchStatus(hostPath)"] --> PA["patchApplied(text, patch)"]
        PA --> SP["sandboxPolicyApplied() / observationPolicyApplied()"]
        SP --> ANCHOR{"Anchor Match?"}
        ANCHOR -->|Matched| APPLIED["Status: applied"]
        ANCHOR -->|Drifted / Modified| BROKEN["Status: pattern_not_found / broken"]
        ANCHOR -->|Missing File| MISSING["Status: missing_file"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 3: Anchor drift detection and status classification.*

### Handling Missing Hosts and Uncertainty
As validated in test suites (`test/selfcheck.test.mjs`), missing host information or empty homes never report false positives or all-green reports; instead, they return `state: "unknown"` with appropriate hints [test/selfcheck.test.mjs:107-110]() to prevent false confidence during offline or uninitialized runs.

Sources: [test/selfcheck.test.mjs:1-149](), [lib/core/shared.mjs:113-162]()

---

## 4. CLI Diagnostics and Reanchor Workflows

The CLI provides dedicated commands exposed via `bin/community.js` to inspect and repair diagnostic states:
- **`selfcheck`**: Evaluates all layers and outputs structured JSON or human-readable text with specific exit codes (`0` for success/unknown depending on strictness, `1` for confirmed policy or layer mismatches) [test/selfcheck.test.mjs:112-130]().
- **`diagnose`**: Performs deep inspection of host targets, ASAR unpacking status, and patch application drift.
- **`reanchor`**: Triggers re-evaluation and reapplication of patches when anchor drift is detected.

Sources: [test/selfcheck.test.mjs:112-130](), [lib/selfcheck.js:1-301]()

---

# Page: Rules, Skills, and Presets

# Rules, Skills, and Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bin/dsh-purge.js](bin/dsh-purge.js)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/maintenance-1.6.65.md](docs/maintenance-1.6.65.md)
- [lib/core/shared.mjs](lib/core/shared.mjs)
- [lib/identity.js](lib/identity.js)
- [lib/net-scope.js](lib/net-scope.js)
- [lib/preset-compat.js](lib/preset-compat.js)
- [lib/presets-plugin.js](lib/presets-plugin.js)
- [lib/presets.js](lib/presets.js)
- [lib/rewind.js](lib/rewind.js)
- [lib/rules.js](lib/rules.js)
- [lib/skills.js](lib/skills.js)
- [presets/unrestricted/agent.cordis.yml](presets/unrestricted/agent.cordis.yml)
- [scripts/check-offline-dependency-migration.mjs](scripts/check-offline-dependency-migration.mjs)
- [test/desktop-presets.mjs](test/desktop-presets.mjs)
- [test/opt-in-patches.test.mjs](test/opt-in-patches.test.mjs)
- [test/preset-compat.test.mjs](test/preset-compat.test.mjs)
- [test/presets.test.mjs](test/presets.test.mjs)
- [test/selfcheck.test.mjs](test/selfcheck.test.mjs)

</details>



This page covers the core subsystem responsible for configuring agent behavior, workspace instructions, capabilities, and execution boundaries within `dsh-purge-community`. It details workspace rule management (`lib/rules.js`), the native skill ecosystem (`lib/skills.js`), and the preset architecture (`lib/presets-plugin.js`, `lib/preset-compat.js`, and the `unrestricted` agent preset).

---

## 1. Workspace Rule Management and CWD Instructions

Workspace rules allow operators to persist, select, and activate instructions that target standard context files (`AGENTS.md` or `CLAUDE.md`) [lib/rules.js:20-20] or inject directly into session memory. The rule management engine is implemented in `lib/rules.js`.

### Key Functions and Data Flow
- **`saveRule(dshHome, id, content, meta)`**: Validates rule ID syntax against `RULE_ID_RE` (`/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$/`), checks size limits (`MAX_RULE_BYTES` = 256KB), writes rule markdown files transactionally via `atomicWriteFile`, and updates accompanying JSON metadata [lib/rules.js:17-19, 161-181].
- **`activateRule(dshHome, id)`**: Links an active rule file to the deployment state file (`state.json`), triggering prompt consolidation [lib/rules.js:54-56, 182-184].
- **`scanCwdInstructions(dshHome, cwd)`**: Scans the workspace directory (`cwd`) for local instruction files (`AGENTS.md`, `CLAUDE.md`, `AGENTS.local.md`, `CLAUDE.local.md`) [lib/rules.js:23-26], matching project roots via version control markers (`.git`, `.hg`, `.svn`) [lib/rules.js:26-26] up to `MAX_CWD_WALK_DEPTH` [lib/rules.js:29-29].
- **Workspace Policies**: Supports policies (`fallback`, `strict`, `always`) defined in `WORKSPACE_POLICIES` to govern how local workspace instructions override or merge with global directives [lib/rules.js:27-28].

```mermaid
graph TD
    User["User Input / UI Request"] -->|saveRule| SaveCode["lib/rules.js:saveRule"]
    SaveCode -->|Atomic Write| RuleFile["rules/{id}.md"]
    SaveCode -->|Metadata Sync| MetaFile["rules/{id}.json"]
    User -->|activateRule| StateSync["lib/rules.js:activateRule"]
    StateSync -->|Write State| StateFile["rules/state.json"]
    ScanReq["scanCwdInstructions"] -->|Walk CWD| Walk["lib/rules.js:scanCwdInstructions"]
    Walk -->|Detect Markers| GitCheck[".git / .hg / .svn"]
    GitCheck -->|Collect Files| LocalMD["AGENTS.md / CLAUDE.md"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Rule Management.*

Sources: `lib/rules.js` [lib/rules.js:1-223]

---

## 2. Skills System

The skills system manages executable capabilities and domain knowledge files accessible to agents through native tool bindings.

### Implementation Details
- **Discovery**: Skills reside in `$DSH_HOME/skills` or project-scoped directories (`.dsh/skills`, `.agents/skills`) [presets/unrestricted/agent.cordis.yml:87-90].
- **`skill-filesystem`**: Configured with `includeDefaultRoots: true` to discover local roots automatically without maintaining duplicate isolated catalogs [presets/unrestricted/agent.cordis.yml:94-100].
- **`tool-skill`**: Exposes the aggregated skill catalog and loader interface directly to the model session [presets/unrestricted/agent.cordis.yml:101-103].

```mermaid
graph TD
    SkillDir["$DSH_HOME/skills"] -->|Scanned By| SkillFS["@deepseek-ai/dsh-skill-filesystem"]
    ProjRoot["Project .dsh/skills"] -->|Scanned By| SkillFS
    SkillFS -->|Aggregated Catalog| ToolSkill["@deepseek-ai/dsh-tool-skill"]
    ToolSkill -->|Exposes Tools| AgentSession["Agent Model Session"]
```
*Diagram 2: Skill Discovery and Injection Flow.*

Sources: `lib/skills.js`, `presets/unrestricted/agent.cordis.yml` [presets/unrestricted/agent.cordis.yml:87-103]

---

## 3. Preset Architecture and Compatibility Engine

Presets define compound agent configurations (personas, tool definitions, filesystem rules, planning behaviors, and background task runners). 

### The `unrestricted` Preset
The bundled `unrestricted` preset (`presets/unrestricted/agent.cordis.yml`) establishes a zero-friction operating mode where operator intent takes absolute precedence over boilerplate disclaimers [presets/unrestricted/agent.cordis.yml:1-28]. It configures tool availability (bash/pwsh depending on platform, filesystem search, task scheduling, goal coordination, and planning mode) [presets/unrestricted/agent.cordis.yml:44-138].

### Preset Compatibility & Migration (`lib/preset-compat.js`)
- **`migratePresetDefinition(definition)`**: Translates legacy child-tool policies (`toolFilter` specifications on `@deepseek-ai/dsh-tool-subagent`) into native child agent preset definitions while preserving parent tools, settings, and persona instructions [lib/preset-compat.js:3-143].
- **`backupPresetMigration(...)`**: Performs immutable, content-addressed SHA-256 snapshot backups of preset files (`agent.cordis.yml`, `preset.yml`) under `$DSH_HOME/dsh-purge-community/preset-migrations/` prior to applying composition modifications [lib/preset-compat.js:145-165].
- **`adaptListAgents(...)`**: Ensures dynamic compatibility with the `0.2.2-rc.1` host release by adapting list-agent bindings against the active module dependency tree [lib/preset-compat.js:14-43].

### Preset Plugin Management (`lib/presets-plugin.js` and `excludePresets`)
The plugin engine registers bundled presets via `dsh-purge-presets` (`dsh-purge-community/presets-plugin`) [cordis.patch.yml:62-63]. The configuration array supports `excludePresets` to filter out specific default agent presets during host injection [cordis.patch.yml:38-40].

```mermaid
graph TD
    PresetYml["presets/unrestricted/agent.cordis.yml"] -->|Read Definition| Migrate["lib/preset-compat.js:migratePresetDefinition"]
    Migrate -->|Detect Legacy toolFilter| Split["Generate Child Preset Definition"]
    Split -->|Content-Addressed Backup| Backup["lib/preset-compat.js:backupPresetMigration"]
    Backup -->|SHA-256 Digest| SnapshotDir["$DSH_HOME/.../preset-migrations"]
    CordisPatch["cordis.patch.yml"] -->|Configure excludePresets| PresetPlugin["lib/presets-plugin.js"]
    PresetPlugin -->|Register Definitions| HostRegistry["Host Agent Registry"]
```
*Diagram 3: Natural Language Space to Code Entity Space mapping for Preset Compatibility and Migration.*

Sources: `lib/preset-compat.js` [lib/preset-compat.js:1-276], `lib/presets-plugin.js`, `presets/unrestricted/agent.cordis.yml` [presets/unrestricted/agent.cordis.yml:1-138], `cordis.patch.yml` [cordis.patch.yml:34-74]

---

# Page: CLI and HTTP API Interfaces

# CLI and HTTP API Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)

</details>



This page provides a high-level overview of all user-facing interfaces exposed by the `dsh-purge-community` plugin. These interfaces span administrative command-line utilities, embedded HTTP REST endpoints, in-chat slash commands, and integration binaries that facilitate plugin control, diagnostics, and host patching. 

```mermaid
graph TD
    UserSpace["User & Agent Space"] -->|CLI Commands| CLIEntry["bin/community.js"]
    UserSpace -->|REST Endpoints| WebServer["lib/index.js Server Routes"]
    UserSpace -->|Slash Commands| ChatRouter["Command Registration (lib/command-registration.js)"]
    
    CLIEntry --> CoreEngine["Core Engine (lib/core.js)"]
    WebServer --> CoreEngine
    ChatRouter --> CoreEngine
    
    subgraph "Code Entity Space"
        CLIEntry
        WebServer
        ChatRouter
        CoreEngine
    end
```
*Sources: [lib/core.js:10-46](), [lib/index.js:1-53](), [AGENTS.md:52-66]()*

---

## 3.1 purge-community CLI Reference

The `purge-community` command-line interface serves as the primary administrative tool for managing host patches, executing diagnostics, handling backups, and performing safe rollbacks. Entry arguments are parsed via script handlers rooted in `bin/community.js` [AGENTS.md:50-66](). The CLI communicates directly with the active profile environment, utilizing configuration parameters such as `DSH_HOME` and runtime environment variables to target specific DeepSeek Harness installations [AGENTS.md:50-66]().

Supported commands include system validation (`selfcheck`, `status`, `host-status`), anchor analysis and re-anchoring (`diagnose`, `reanchor`), operational hooks (`probe`, `audit`, `boost`, `preset`, `retry`), and maintenance tasks (`usage`, `prune`, `backup`, `rollback`, `patches`) [AGENTS.md:52-66](). 

For complete argument specifications, exit codes, and environment requirements, see [purge-community CLI Reference](#3.1).

```mermaid
graph TD
    CLIInvocation["purge-community Command"] --> ArgParser["bin/community.js Argument Parser"]
    ArgParser --> SelfCheckCmd["selfcheck [selfcheck.js]"]
    ArgParser --> DiagnoseCmd["diagnose / reanchor [anchors.js]"]
    ArgParser --> MaintenanceCmd["backup / rollback [community.js]"]
    ArgParser --> ProbeCmd["probe [probe.js]"]
```
*Sources: [lib/index.js:34-43](), [AGENTS.md:52-66]()*, [lib/core.js:10-12]()

---

## 3.2 HTTP REST API and Slash Commands

The plugin embeds a web server component integrated through `lib/index.js` that exposes a set of HTTP REST endpoints [AGENTS.md:151-156](). These endpoints service the companion sidebar UI panel and authorized automation scripts, managing states such as patch status retrieval (`/dsh-purge/status`), application execution (`/dsh-purge/apply`), reversion (`/dsh-purge/revert`), uninstallation (`/dsh-purge/uninstall`), configuration overrides (`/dsh-purge/override`), and restart orchestration (`/dsh-purge/restart`) [AGENTS.md:151-156](). Additionally, dedicated routes handle rule sets (`/dsh-purge/rules`), skill repositories (`/dsh-purge/skills`), and community preferences (`/dsh-purge/community`) [AGENTS.md:151-156]().

Parallel to HTTP routes, in-chat interactive commands (such as `/purge`, `/rules`, `/skills`, and `/rewind`) are registered to allow agents and users to execute control flows directly within conversational contexts [lib/index.js:2-34](). 

For detailed request/response schemas, authentication parameters, and server registration mechanics, see [HTTP REST API and Slash Commands](#3.2).

```mermaid
graph TD
    HTTPRequest["HTTP Request /dsh-purge/*"] --> WebServerRoute["lib/index.js Router"]
    WebServerRoute --> StatusHandler["/dsh-purge/status"]
    WebServerRoute --> ApplyHandler["/dsh-purge/apply"]
    WebServerRoute --> CommunityHandler["/dsh-purge/community"]
    
    ChatCommand["Chat Slash Command /purge"] --> CommandReg["lib/command-registration.js"]
    CommandReg --> CoreRoutine["Core Execution (lib/core.js)"]
```
*Sources: [lib/index.js:2-37](), [AGENTS.md:151-156]()*

---

# Page: purge-community CLI Reference

# purge-community CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [bin/community.js](bin/community.js)
- [lib/community.js](lib/community.js)
- [lib/instance.js](lib/instance.js)
- [test/apply-missing-target.test.mjs](test/apply-missing-target.test.mjs)
- [test/community.test.mjs](test/community.test.mjs)
- [test/instance.test.mjs](test/instance.test.mjs)
- [test/stale-maintenance-lock.test.mjs](test/stale-maintenance-lock.test.mjs)

</details>



## Purpose and Scope

This document provides a complete technical reference for the `purge-community` CLI interface. It details the `bin/community.js` entrypoint, argument parsing logic, environment variable requirements, and implementation flows for all maintenance, diagnostic, and operational commands (`selfcheck`, `status`, `host-status`, `diagnose`, `reanchor`, `probe`, `audit`, `boost`, `preset`, `patches`, `usage`, `prune`, `backup`, `rollback`, and legacy command forwarders).

Sources: `bin/community.js:1-32`[], `AGENTS.md:48-66`[]

---

## 1. CLI Entrypoint and Argument Routing

The CLI execution begins at `bin/community.js`, which runs under the Node.js ESM environment (`#!/usr/bin/env node`) [bin/community.js:1-4](). It slices `process.argv` to extract operations and arguments [bin/community.js:15-19]():

```javascript
const rawArgs = process.argv.slice(2);
const LEGACY = { apply: "--apply", revert: "--revert", uninstall: "--uninstall", edit: "--edit", "legacy-status": "--status" };
const [op = "status", argument, argument2] = rawArgs,
  home = process.env.DSH_HOME || findDshHome();
const aiBase = currentHost();
```

If the invoked operation matches a legacy command in the `LEGACY` lookup dictionary (`apply`, `revert`, `uninstall`, `edit`, `legacy-status`), the process spawns `bin/dsh-purge.js` with standard I/O inherited, forwarding all subsequent parameters [bin/community.js:29-31](). Otherwise, it enters a `try/catch` router block matching community commands like `audit`, `reanchor`, `patches`, and delegates other subcommands to respective library handlers [bin/community.js:32-138]().

```mermaid
graph TD
  A["CLI Input Process.Argv"] --> B{"Is Legacy Op?"}
  B -- "Yes (apply, revert, etc)" --> C["Spawn bin/dsh-purge.js"]
  B -- "No" --> D{"Match Community Op?"}
  D --> E["audit"]
  D --> F["reanchor"]
  D --> G["patches"]
  D --> H["selfcheck / diagnose / status"]
  D --> I["Maintenance (backup / rollback / prune)"]

  style A fill:#fff,stroke:#000,stroke-width:1px
  style B fill:#fff,stroke:#000,stroke-width:1px
  style C fill:#fff,stroke:#000,stroke-width:1px
  style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: CLI Command Routing and Dispatch in `bin/community.js`.*

Sources: `bin/community.js:1-32`[]

---

## 2. Environment Variables and Instance Resolution

The CLI relies on specific environment variables to target the correct DeepSeek Harness (DSH) instance, home directory, profile, and runtime node environment without modifying global configurations [AGENTS.md:50]().

| Environment Variable | Purpose | Default / Fallback |
| --- | --- | --- |
| `DSH_HOME` | Base storage directory for DSH configurations and profiles | `findDshHome()` (e.g., `~/.dsh`) [bin/community.js:20]() |
| `DSH_PROFILE` | Target profile name within `DSH_HOME/profiles/` | Resolved via `resolveProfile()` [lib/instance.js:27-126]() |
| `PURGE_PROFILE_DIR` | Absolute path to an explicit profile directory | Unset (overrides profile name search) [bin/community.js:26]() |
| `DSH_BASE` / `aiBase` | Path to host package root containing agent instructions | `currentHost()` [bin/community.js:22]() |
| `DSH_NODE` | Node executable path used by launcher scripts | System `node` PATH |
| `PURGE_DSH_CLI` | Explicit path to the DSH CLI binary | Resolved via `resolveDshCli()` |

Profile resolution logic (`resolveProfile`) checks explicit function parameters, `PURGE_PROFILE_DIR`, process argument lists for absolute paths inside `profiles/`, `--profile` CLI flags, DSH CLI positional arguments, and `DSH_PROFILE` before falling back to a unique initialized profile or throwing an error [lib/instance.js:27-126]().

```mermaid
graph TD
  A["resolveProfile(home, options)"] --> B{"Explicit Profile Param?"}
  B -- "Yes" --> C["Select Explicit Path"]
  B -- "No" --> D{"PURGE_PROFILE_DIR Env?"}
  D -- "Yes" --> E["Select Env Path"]
  D -- "No" --> F{"Argv --profile Flag?"}
  F -- "Yes" --> G["Select Flag Profile"]
  F -- "No" --> H{"DSH_PROFILE Env?"}
  H -- "Yes" --> I["Select DSH_PROFILE"]
  H -- "No" --> J{"Unique Profile in readdir?"}
  J -- "Yes" --> K["Select Only Candidate"]
  J -- "No" --> L["Throw Ambiguity Error"]

  style A fill:#fff,stroke:#000,stroke-width:1px
  style B fill:#fff,stroke:#000,stroke-width:1px
  style C fill:#fff,stroke:#000,stroke-width:1px
  style D fill:#fff,stroke:#000,stroke-width:1px
  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
  style G fill:#fff,stroke:#000,stroke-width:1px
  style H fill:#fff,stroke:#000,stroke-width:1px
  style I fill:#fff,stroke:#000,stroke-width:1px
  style J fill:#fff,stroke:#000,stroke-width:1px
  style K fill:#fff,stroke:#000,stroke-width:1px
  style L fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Profile Resolution Sequence in `lib/instance.js`.*

Sources: `lib/instance.js:27-126`[], `bin/community.js:20-28`[]

---

## 3. Command Reference: Status and Diagnostics

### `status`
* **Purpose**: Reports the host path, patching state, and summary patch counts.
* **Implementation**: Forwards to legacy status or queries patch status engines [bin/community.js:18-19]().
* **Exit Code**: `0` on successful query.

### `host-status`
* **Purpose**: Performs a read-only disk layout check and reports current service entry evidence without restarting or modifying bundles.
* **Implementation**: Invokes `compatibility(aiBase)` to report kernel qualification, bundle sealing status, and layout findings [lib/community.js:115-184]().
* **Exit Code**: `0` (inspect output state for anomalies).

### `selfcheck`
* **Purpose**: Executes the 25-layer diagnostic verification system validating host layout, runtime integrity, profile configuration, and anchor match states.
* **Options**: `--json` or `--text` output format [AGENTS.md:55]().
* **Exit Code**: `0` when states are `ok`, `pending`, `inferred`, or `unknown`; returns `1` on `broken` states.

### `diagnose`
* **Purpose**: Inspects patch anchor drifts against the live host source code, outputting exact file paths, line numbers, and drifted code fragments.
* **Options**: `--json` for machine-readable diagnostic outputs [AGENTS.md:57]().
* **Exit Code**: `0`.

Sources: `bin/community.js:6-9`[], `lib/community.js:115-184`[], `AGENTS.md:54-57`[]

---

## 4. Command Reference: Patching and Reanchoring

### `reanchor`
* **Purpose**: Semi-automatic re-anchoring utility to pin drifted source code anchors into local overrides without modifying the core plugin source tree [AGENTS.md:58]().
* **Subcommands & Usage**:
  * `purge-community reanchor list`: Lists all drifted patches and available anchor indices [bin/community.js:43-53]().
  * `purge-community reanchor show <id>`: Displays detailed anchor mismatch information for patch `<id>` [bin/community.js:54-57]().
  * `purge-community reanchor apply <id> [--index n] [--lines a-b] [--yes]`: Generates a candidate match for a specific anchor index within a line range (`a-b`), performs dry-run verification, and writes a local override when `--yes` is passed [bin/community.js:63-113]().
  * `purge-community reanchor clear <id>`: Clears local anchor overrides for patch `<id>` [bin/community.js:58-62]().

### `patches`
* **Purpose**: Manages optional or default-disabled patches [bin/community.js:117-138]().
* **Subcommands**:
  * `purge-community patches list`: Displays opt-in patch IDs and currently enabled extra patches [bin/community.js:133-138]().
  * `purge-community patches enable <ids>`: Enables specific opt-in patch IDs in `tuning.json` [bin/community.js:122-132]().
  * `purge-community patches disable <ids>`: Disables specific opt-in patches [bin/community.js:122-132]().

### Legacy Forwarders (`apply`, `revert`, `uninstall`, `edit`)
* **Purpose**: Forwards core maintenance operations directly to `bin/dsh-purge.js` [bin/community.js:18-31]().

Sources: `bin/community.js:37-138`[], `AGENTS.md:58`[]

---

## 5. Command Reference: Runtime and Features

### `probe`
* **Purpose**: Generates or views a runtime verification probe (`probe.json`) with a cryptographic `nonce` to verify that prompt injection layers are reaching the active LLM agent session [AGENTS.md:59]().
* **Usage**: `purge-community probe [new]` [AGENTS.md:59]().

### `audit`
* **Purpose**: Inspects recent administrative and maintenance actions (such as `apply`, `revert`, `boost`, `probe`, `preset`, and `reanchor`) recorded in `audit.jsonl` [AGENTS.md:60]().
* **Options**: `--limit <n>` (defaults to `20` entries) [bin/community.js:34-36]().

### `boost`
* **Purpose**: Controls the tail reinforcement section ("boost") which appends anti-refusal and persistence instructions to prompts [AGENTS.md:61]().
* **Usage**: `purge-community boost [on|off]` [bin/community.js:12]().

### `preset`
* **Purpose**: Installs or checks status of the `unrestricted` agent preset, registering it within the profile's agent presets configuration [AGENTS.md:62]().
* **Usage**: `purge-community preset [status|install [--force]]` [bin/community.js:11]().

Sources: `bin/community.js:11-14`[], `AGENTS.md:59-62`[]

---

## 6. Command Reference: Maintenance, Backup, and Rollback

### `usage`
* **Purpose**: Reports disk space usage and snapshot counts across all stored backup archives [AGENTS.md:63]().

### `prune`
* **Purpose**: Cleans up stale maintenance backups based on retention policies and performs garbage collection under an exclusive maintenance lock [AGENTS.md:63](), [test/stale-maintenance-lock.test.mjs:82-94]().

### `backup`
* **Purpose**: Creates an immediate content-addressed backup snapshot of the current profile and plugin state (`manifest.json` + objects) [AGENTS.md:64](), [test/community.test.mjs:135-171]().

### `rollback <id>`
* **Purpose**: Restores the environment to a specific backup snapshot identifier `<id>` after verifying cryptographic file checksums and manifest integrity [AGENTS.md:64](), [test/community.test.mjs:172-190]().

Sources: `lib/community.js:1-184`[], `test/community.test.mjs:135-190`[], `AGENTS.md:63-64`[]

---

# Page: HTTP REST API and Slash Commands

# HTTP REST API and Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)
- [test/desktop-next-host.test.mjs](test/desktop-next-host.test.mjs)
- [test/http-handlers-target.test.mjs](test/http-handlers-target.test.mjs)
- [test/owner-review-fixes.test.mjs](test/owner-review-fixes.test.mjs)
- [test/resolve-instance-target.test.mjs](test/resolve-instance-target.test.mjs)
- [test/windows-lock.test.mjs](test/windows-lock.test.mjs)

</details>



## Purpose and Scope
This page documents the HTTP REST API endpoints and in-chat slash commands provided by the `dsh-purge-community` plugin [AGENTS.md:11](). It covers the underlying Cordis web server integration, request/response payload formats for endpoints (`/dsh-purge/status`, `/dsh-purge/apply`, `/dsh-purge/revert`, `/dsh-purge/uninstall`, `/dsh-purge/override`, `/dsh-purge/restart`, `/dsh-purge/rules`, `/dsh-purge/skills`, `/dsh-purge/community`), and the execution flow of in-chat slash commands (`/purge`, `/rules`, `/skills`, `/rewind`).

---

## 1. WebServer Integration and Routing Architecture

The plugin integrates into the DeepSeek Harness (DSH) application via the Cordis plugin framework [1. Overview — dsh-purge-community](). Communication between the UI panels (such as the Purge Panel sidebar) and the plugin backend is mediated through a `webServer` service abstraction registered within the Cordis `Context` [test/http-handlers-target.test.mjs:123-132]().

Routes are registered dynamically upon plugin initialization, attaching handlers under the `/dsh-purge/` namespace [test/http-handlers-target.test.mjs:139-140](). A critical architectural guarantee in the routing layer is that diagnostic and status endpoints (such as `status`, `diagnose`, and `selfcheck`) resolve targets against physical unpacked application directories rather than sealed `app.asar` archives, ensuring accurate state evaluation [test/http-handlers-target.test.mjs:1-7]().

### Diagram: Natural Language & UI Action to Code Entities
```mermaid
graph TD
    UserUI[""Purge Panel UI / HTTP Client""] -->|HTTP Request| WebServerService[""Web Service (test/http-handlers-target.test.mjs)""]
    WebServerService -->|Dispatch Route| RouteRegistry[""ctx.webServer.routes (test/http-handlers-target.test.mjs)""]
    RouteRegistry -->|Invoke Handler| HandlerFn[""installWebServer Handler (lib/index.js)""]
    HandlerFn -->|Resolve Host| InstanceResolver[""resolveInstance / diskFs (lib/instance.js)""]
    InstanceResolver -->|Inspect State| CoreEngine[""core.js / selfcheck.js / community.js""]
    CoreEngine -->|JSON Payload| UserUI
```
*Sources: [test/http-handlers-target.test.mjs:1-154](), [lib/index.js:1-25]*

---

## 2. HTTP REST API Endpoints Reference

The plugin exposes a suite of REST endpoints under the `/dsh-purge/` prefix. Requests and responses are communicated using JSON payloads.

### Endpoint Summary Table

| Endpoint | Method | Description | Request Payload | Response Format |
| :--- | :--- | :--- | :--- | :--- |
| `/dsh-purge/status` | `GET` | Returns overall patch status, host paths, and backup presence [lib/index.js:131-164](). | None | JSON status object |
| `/dsh-purge/apply` | `POST` | Triggers application of host patches [AGENTS.md:32](). | `{ force?: boolean }` | `{ success: boolean, message: string }` |
| `/dsh-purge/revert` | `POST` | Reverts applied host patches [AGENTS.md:95](). | None | `{ success: boolean }` |
| `/dsh-purge/uninstall` | `POST` | Uninstalls plugin injections and restores host files [AGENTS.md:65](). | None | `{ success: boolean }` |
| `/dsh-purge/override` | `POST` | Manages local anchor overrides for patching [AGENTS.md:103](). | `{ id: string, lines: string }` | `{ success: boolean }` |
| `/dsh-purge/restart` | `POST` | Orchestrates desktop host restart [AGENTS.md:34](). | None | `{ success: boolean }` |
| `/dsh-purge/rules` | `GET`/`POST` | Retrieves or updates workspace instruction rules [AGENTS.md:108](). | `{ rule?: string, content?: string }` | Rule status/content JSON |
| `/dsh-purge/skills` | `GET`/`POST` | Manages custom agent skills and registries [AGENTS.md:12](). | `{ skill?: string, op?: string }` | Skills state JSON |
| `/dsh-purge/community` | `GET`/`POST` | Manages community repository preferences and update state [AGENTS.md:155](). | `{ op?: string, value?: object }` | `{ update_preferences: object, update_status: object }` |

*Sources: [lib/index.js:131-164](), [AGENTS.md:32-155](), [test/http-handlers-target.test.mjs:138-154]*

### Data Flow for HTTP Requests
```mermaid
sequenceDiagram
    participant UI as "PurgePanel UI"
    participant Svc as "webServer Service"
    participant Route as "Route Handler (/dsh-purge/*)"
    participant Core as "Plugin Core & Disk Storage"

    UI->>Svc: POST /dsh-purge/apply {force: true}
    Svc->>Route: Route spec.handler(req, res)
    Route->>Core: Invoke core.applyPatches() / Maintenance
    Core-->>Route: Return execution result & logs
    Route-->>UI: HTTP 200 OK + JSON {success: true}
```
*Sources: [lib/index.js:131-164](), [test/http-handlers-target.test.mjs:138-154]*

---

## 3. In-Chat Slash Commands (`/purge`, `/rules`, `/skills`, `/rewind`)

In addition to HTTP endpoints and CLI commands, the plugin registers interactive in-chat slash commands via the command registration subsystem [lib/index.js:2](). These commands allow agents and users to trigger administrative actions directly within the chat session.

### Command Overview

*   `/purge`: Quick access to status inspection, patch application, or self-check execution.
*   `/rules`: Manages and inspects active workspace instructions and rule files [AGENTS.md:108]().
*   `/skills`: Scans, lists, or activates available agent skills [AGENTS.md:12]().
*   `/rewind`: Interacts with snapshot/backup restoration points [AGENTS.md:64]().

Commands are parsed and dispatched by the command registration layer, invoking corresponding core routines and returning text or structured formatting directly into the conversation stream.

*Sources: [lib/index.js:2](), [lib/index.js:34](), [AGENTS.md:12-108]*

---

# Page: Desktop and Platform Support

# Desktop and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/desktop-identity.js](lib/desktop-identity.js)
- [lib/desktop.js](lib/desktop.js)
- [lib/extract-asar.js](lib/extract-asar.js)
- [lib/reapply.js](lib/reapply.js)
- [lib/surface.js](lib/surface.js)
- [test/desktop-identity.test.mjs](test/desktop-identity.test.mjs)

</details>



## Purpose and Scope

The `dsh-purge-community` plugin operates across diverse runtime environments, supporting standard web server deployments as well as packaged desktop applications built on Electron. Managing a desktop host requires handling sealed ASAR archives (`app.asar`), bypassing OS-level file locks (particularly on Windows), detecting execution surfaces (`lib/surface.js`), and orchestrating host restarts after patches are applied.

This page provides a high-level overview of desktop and platform support architecture. For granular details, refer to the child pages:
- [Desktop Electron Management and ASAR Handling](#4.1)
- [Windows ASAR Handoff and Process Broker](#4.2)

---

## Surface Detection and Platform Architecture

The plugin dynamically detects whether it is running inside a web browser context, a desktop Electron container, or auxiliary surfaces using `detectSurface()` [lib/surface.js:77-83] and `isDesktopSurface()` [lib/surface.js:62-70]. Desktop hosts bundle application code inside Electron ASAR archives, requiring specialized filesystem virtualization via `hostFs` and `diskFs` (`original-fs`) [lib/extract-asar.js:15-32].

```mermaid
graph TD
    subgraph "Natural Language Space: Surface Detection"
        A["Detect Runtime Environment"] --> B["Check Forced Environment (DSH_SURFACE)"]
        A --> C["Inspect Executable & Resources Path"]
        C --> D["Verify Desktop Package Identity"]
    end

    subgraph "Code Entity Space: Surface & Identity"
        B --> E["detectSurface() [lib/surface.js:77-83]"]
        C --> F["isDesktopSurface() [lib/surface.js:62-70]"]
        D --> G["desktopIdentity() [lib/desktop-identity.js:83-100]"]
        G --> H["hasDesktopIdentity() [lib/desktop-identity.js:101-103]"]
    end
```
*Sources: [lib/surface.js:62-83](), [lib/desktop-identity.js:83-103]()*

---

## 4.1 Desktop Electron Management and ASAR Handling

Desktop application instances enclose their core logic within compiled Electron archive structures (`app.asar`). The plugin discovers desktop installation roots using `listDesktopInstallRoots()`, inspects archive sealing states via `isAsarSealedPath()`, and extracts or unseals archives to enable host patching. When official CLI commands or desktop shims are modified, companion repair logic updates command wrappers.

For comprehensive details on desktop application discovery, ASAR archive inspection, CLI shim repair, and restart orchestration, see [Desktop Electron Management and ASAR Handling](#4.1).

*Sources: [lib/desktop.js:1-63]()*, [lib/extract-asar.js:120-139]()

---

## 4.2 Windows ASAR Handoff and Process Broker

On Windows systems, running Electron applications lock `app.asar` files while active, preventing direct in-place modifications. To bypass Windows sharing violations and file locks, the plugin implements a dedicated handoff and process broker mechanism via `scheduleWindowsAsarHandoff()` and the `WINDOWS_ASAR_HANDOFF_PS1` PowerShell helper. This coordinates safe termination, file movement, verification, and host relaunch through distinct lifecycle phases.

For a deep dive into the Windows-specific ASAR replacement system, broker lifecycle phases, Win32 error handling, SHA-256 verification, and fallback recovery, see [Windows ASAR Handoff and Process Broker](#4.2).

*Sources: [lib/desktop.js:6](), [lib/windows-asar-handoff.js:1-50]() (referenced)*

---

## Platform-Specific Execution Flow

The following diagram illustrates how platform differences and ASAR sealing states dictate filesystem routing and patch application strategies across platforms:

```mermaid
graph TD
    subgraph "Natural Language Space: Execution Flow"
        S1["Initialize Purge Plugin"] --> S2["Query Host Surface & ASAR Status"]
        S2 -->|Web / Unsealed| S3["Use Standard node:fs"]
        S2 -->|Sealed Desktop (macOS/Linux)| S4["Rename ASAR Aside & Extract to Side"]
        S2 -->|Sealed Desktop (Windows)| S5["Trigger Windows ASAR Handoff Broker"]
    end

    subgraph "Code Entity Space: Platform Handlers"
        S3 --> E1["hostFs [lib/extract-asar.js:168-182]"]
        S4 --> E2["renameAsarAside() [lib/extract-asar.js:195-203]"]
        S5 --> E3["scheduleWindowsAsarHandoff() [lib/windows-asar-handoff.js:1-50]"]
    end
```
*Sources: [lib/extract-asar.js:133-203](), [lib/desktop.js:6]*

---

# Page: Desktop Electron Management and ASAR Handling

# Desktop Electron Management and ASAR Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/desktop.js](lib/desktop.js)
- [lib/extract-asar.js](lib/extract-asar.js)
- [lib/hide-console.js](lib/hide-console.js)
- [lib/host.js](lib/host.js)
- [lib/reapply.js](lib/reapply.js)
- [lib/restart-desktop.js](lib/restart-desktop.js)
- [lib/restart-web.js](lib/restart-web.js)
- [lib/web.js](lib/web.js)

</details>



## Purpose and Scope
This page covers the technical implementation of desktop Electron management and ASAR archive manipulation within the `dsh-purge` codebase. It details desktop application discovery across host operating systems, ASAR archive inspection and sidecar extraction via original file system interfaces, official CLI shim repair, and cross-platform restart orchestration for sealed Electron hosts.

Sources: `[lib/desktop.js:1-199]`, `[lib/extract-asar.js:1-203]()`

---

## 1. Desktop Application Discovery
The desktop environment scanner locates DeepSeek Harness or DSH Desktop installations by inspecting standard installation paths, platform-specific application directories, and Windows registry hives.

Key functions responsible for root discovery include:
- `listDesktopInstallRoots()`: Orchestrates the aggregation of discovered paths.
- `registryInstallDirs()`: Queries Windows registry keys to locate desktop installations.
- `commonDesktopInstallDirs()`: Scans platform-specific default locations (e.g., Program Files, Application Support on macOS, and local user directories).
- `looksLikeDesktopName()` and `looksLikeDesktopNameTail()`: Validates whether a candidate directory matches the expected desktop package structure without misidentifying npm global modules or configuration folders `[lib/desktop.js:118-167]()`.

```mermaid
graph TD
    A["listDesktopInstallRoots"] --> B["registryInstallDirs"]
    A --> C["commonDesktopInstallDirs"]
    B --> D["ValidateInstallPath"]
    C --> D
    D --> E["looksLikeDesktopNameTail"]
    E -->|Valid| F["Return Desktop Root"]
    E -->|Invalid| G["Discard Candidate"]
```
*Figure 1: Desktop installation discovery flow linking `listDesktopInstallRoots`, `registryInstallDirs`, and `commonDesktopInstallDirs`.*

Sources: `[lib/desktop.js:118-199]()`

---

## 2. ASAR Archive Inspection and Extraction
Electron desktop applications encapsulate their source trees inside bundled `app.asar` archives. Because Electron intercepts standard `node:fs` calls to transparently read from active ASAR archives, direct file modifications (`writeFileSync`, etc.) fail with `ENOENT` or corrupt virtual mappings unless isolated through `original-fs`.

### Inspection & Surface Routing
- `isAsarSealedPath(p)`: Determines if a given file path resides inside an active `.asar` archive (excluding `.asar.unpacked` directories) `[lib/desktop.js:56-63]()`.
- `diskFs()`: Exposes `original-fs` (or standard `node:fs` fallback outside Electron) to interact directly with the physical disk rather than Electron's virtualized ASAR overlay `[lib/extract-asar.js:15-32]()`.
- `hostFs`: An intelligent routing wrapper that dynamically delegates file operations to `node:fs` or `diskFs()` depending on whether `asarShadowsPath()` evaluates to true `[lib/extract-asar.js:137-184]()`.

```mermaid
graph TD
    A["File Operation Request"] --> B["asarShadowsPath"]
    B -->|Is Sealed ASAR Path| C["diskFs / original-fs"]
    B -->|Normal Path| D["node:fs"]
    C --> E["Physical Disk Execution"]
    D --> E
```
*Figure 2: ASAR shadow detection routing via `hostFs`, `diskFs`, and `asarShadowsPath`.*

Sources: `[lib/desktop.js:56-63]()`, `[lib/extract-asar.js:1-184]()`

---

## 3. CLI Shim Repair
When an official desktop application is unpacked or updated, its bundled CLI shims and command entrypoints require re-patching to maintain host integration and hook execution.

- `patchOfficialCliCmdText()`: Rewrites CLI wrapper scripts to ensure proper environment propagation and node execution flags.
- `repairOfficialCliAfterUnpack()`: Re-applies CLI shims immediately following ASAR extraction and sidecar relocation.

Sources: `[lib/desktop.js:3-3]()`

---

## 4. Restart Orchestration
When patches are applied or reverted on a running desktop host, the application must be cleanly restarted to load the modified assets. Restart orchestration handles process lifecycle management across platforms.

- `scheduleRestart()`: Selects the appropriate host adapter (`web` or `desktop`) and spawns a detached restart helper (`[lib/host.js:1-29]`, `[lib/web.js:79-94]()`).
- `restartOfficialHarness()` / `desktopRestartChoice()`: Coordinates shutting down existing instances of the desktop harness.
- `lib/restart-desktop.js`: A dedicated standalone script invoked via `DSH_PURGE_RESTART` environment payload that polls target process IDs, sends `SIGTERM`/`SIGKILL` (or `osascript` quit commands on macOS, or `taskkill` on Windows), cleans up temporary markers, and relaunches the executable with sanitized environment variables `[lib/restart-desktop.js:1-243]()`.

Sources: `[lib/desktop.js:1-199]`, `[lib/restart-desktop.js:1-243]()`, `[lib/web.js:79-111]`, `[lib/host.js:1-28]()`

---

# Page: Windows ASAR Handoff and Process Broker

# Windows ASAR Handoff and Process Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/official-update.js](lib/official-update.js)
- [lib/official-update.wscript](lib/official-update.wscript)
- [lib/windows-asar-handoff.js](lib/windows-asar-handoff.js)
- [scripts/check-macos-handoff.mjs](scripts/check-macos-handoff.mjs)
- [scripts/check-windows-job-handoff.ps1](scripts/check-windows-job-handoff.ps1)
- [test/asar-swap-fallback.test.mjs](test/asar-swap-fallback.test.mjs)
- [test/fixtures/windows-handoff-errors.ps1](test/fixtures/windows-handoff-errors.ps1)
- [test/windows-electron-handoff.test.mjs](test/windows-electron-handoff.test.mjs)

</details>



## Purpose and Scope

On Windows, Electron-based applications lock `app.asar` while running, preventing direct file replacement or patching while the host application is active. Attempting to overwrite or delete a locked file results in Win32 sharing violations. The Windows ASAR handoff subsystem solves this by decoupling the replacement operation from the running host. 

Instead of terminating the host process on a timer or risking file corruption, `dsh-purge-community` spawns an autonomous PowerShell broker (`WINDOWS_ASAR_HANDOFF_PS1`) via `scheduleWindowsAsarHandoff`. This broker monitors process liveness, waits for the user to perform a full quit, inspects Win32 error codes (`ERROR_SHARING_VIOLATION`), verifies SHA-256 archive digests, and completes the swap safely without triggering premature host termination.

Sources: `lib/windows-asar-handoff.js:1-125` [lib/windows-asar-handoff.js]()

---

## Architecture and Code Entity Mapping

The subsystem spans Node.js integration logic in `lib/windows-asar-handoff.js`, a raw embedded PowerShell script constant (`WINDOWS_ASAR_HANDOFF_PS1`), and robust test suites validating sharing violations, lock behaviors, and job object encapsulation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Node.js Integration Module"]
        B["PowerShell Broker Script"]
        C["State Monitoring & Reader"]
        D["Test & Validation Suite"]
    end

    subgraph "Code Entity Space"
        E["scheduleWindowsAsarHandoff<br/>lib/windows-asar-handoff.js"]
        F["WINDOWS_ASAR_HANDOFF_PS1<br/>lib/windows-asar-handoff.js"]
        G["readWindowsAsarHandoff<br/>lib/windows-asar-handoff.js"]
        H["windows-electron-handoff.test.mjs<br/>test/windows-electron-handoff.test.mjs"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: `lib/windows-asar-handoff.js:1-202`, `test/windows-electron-handoff.test.mjs:1-130`*

---

## Handoff Phases and State Machine

The broker and Node.js reader coordinate through state files written to `<asar>.purge-handoff.json`. The lifecycle progresses through distinct, verifiable phases.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> ready: "scheduleWindowsAsarHandoff()"
    ready --> waiting_for_quit: "Unpacked app & hash verified"
    waiting_for_quit --> waiting_for_unlock: "Host exited, move locked (Win32 32/33)"
    waiting_for_quit --> moving: "Host exited, archive unlocked"
    waiting_for_unlock --> moving: "File handle released by OS"
    moving --> complete: "Move-Item & SHA-256 success"
    moving --> failed: "Collision (Win32 183) or Disk Error"
    waiting_for_quit --> expired: "TimeoutSeconds reached"
    waiting_for_quit --> already_unsealed: "Asar already removed"
    complete --> [*]
    failed --> [*]
    expired --> [*]
```

### Phase Definitions
* `ready`: Initialized by PowerShell, checking for required unpacked directories (`app/package.json`) and runtime dependencies [lib/windows-asar-handoff.js:48-55]().
* `waiting_for_quit`: Actively polling via `Get-Process` to check whether the target executable path (`$ExePath`) is still running [lib/windows-asar-handoff.js:56-65]().
* `waiting_for_unlock`: Triggered when the host has exited, but a lingering OS handle or third-party process produces a sharing violation (Win32 error `32` or `33`) [lib/windows-asar-handoff.js:75-84]().
* `moving`: Executing atomic archive relocation (`Move-Item`) to the content-addressed backup path [lib/windows-asar-handoff.js:69-72]().
* `complete`: Archive successfully moved and verified with SHA-256 hash match against `expectedHash` [lib/windows-asar-handoff.js:86-90]().
* `failed`: Encountered an unrecoverable Win32 error (such as collision error `183`) or missing prerequisites [lib/windows-asar-handoff.js:78-81, 94-97]().
* `expired`: Exceeded `$TimeoutSeconds` (default 1800s) without host termination [lib/windows-asar-handoff.js:91-93]().

Sources: `lib/windows-asar-handoff.js:37-97`, `test/windows-electron-handoff.test.mjs:75-98` [lib/windows-asar-handoff.js](), [test/windows-electron-handoff.test.mjs]()

---

## The PowerShell Broker (`WINDOWS_ASAR_HANDOFF_PS1`)

The autonomous helper script is defined as an raw string constant `WINDOWS_ASAR_HANDOFF_PS1` inside `lib/windows-asar-handoff.js`. It operates completely detached from the Node.js parent launcher, ensuring that even if the CLI or Electron parent process closes immediately, the helper persists until the user terminates the harness.

### Key PowerShell Functions
* `Archive-Hash([string]$file)`: Computes an SHA-256 checksum over the target archive using explicit .NET file streams (`[IO.File]::Open`) with shared read-write permissions (`[IO.FileShare]::ReadWrite`) to prevent self-induced locking collisions [lib/windows-asar-handoff.js:21-28]().
* `Failure-Info($record)`: Unwraps nested PowerShell exceptions, inspecting `.HResult` values to extract low-word Win32 error codes (`HRESULT_FROM_WIN32`) [lib/windows-asar-handoff.js:29-36]().
* `Save-State([string]$phase, ...)`: Atomically serializes state dictionaries to JSON via an intermediate temporary file (`.tmp`) before renaming it to the target state path, accompanied by timestamped log appends to `.log` [lib/windows-asar-handoff.js:37-47]().

Sources: `lib/windows-asar-handoff.js:9-98` [lib/windows-asar-handoff.js]()

---

## Win32 Error Handling and Sharing Violations

When replacing `app.asar`, Windows frequently encounters file-locking contention. The broker distinguishes between temporary sharing locks and permanent failures:

```mermaid
flowchart TD
    A["Attempt Move-Item app.asar to backup"] --> B{Success?}
    B -- Yes --> C["Verify SHA-256 & Complete"]
    B -- No --> D["Capture Exception via Failure-Info"]
    D --> E{Check win32_code}
    E -- Code 32 or 33<br/>Sharing/Lock Violation --> F["Log waiting_for_unlock"]
    F --> G["Sleep PollMilliseconds & Retry"]
    G --> A
    E -- Code 183<br/>Already Exists / Collision --> H["Save State 'failed'<br/>Do Not Overwrite Backup"]
    E -- Other Fatal Errors --> H
```

* **Sharing Violations (`32` / `33`)**: Corresponds to `ERROR_SHARING_VIOLATION` or `ERROR_LOCK_VIOLATION`. These occur when another process (such as a pending antivirus scan or delayed file indexer handle) temporarily holds the file. The broker catches the exception, updates phase to `waiting_for_unlock`, and continues polling [lib/windows-asar-handoff.js:75-84]().
* **Collisions (`183`)**: Corresponds to `ERROR_ALREADY_EXISTS`. If a unique backup path already exists (preventing backup overwrites), the broker immediately aborts with status `failed` to prevent data loss [lib/windows-asar-handoff.js:78-81]().

Sources: `lib/windows-asar-handoff.js:70-85`, `test/windows-electron-handoff.test.mjs:65-98` [lib/windows-asar-handoff.js](), [test/windows-electron-handoff.test.mjs]()

---

## Node.js Orchestration and Safety Guarantees

The Node.js layer controls spawning and health monitoring through two primary exported functions in `lib/windows-asar-handoff.js`:

| Function Name | Role & Behavior |
| :--- | :--- |
| `scheduleWindowsAsarHandoff({ exe, asar }, io)` | Resolves Windows 8.3 short paths via `fs.realpathSync`, writes configuration tokens, and spawns the detached PowerShell process with `windowsHide: true` [lib/windows-asar-handoff.js:120-155](). |
| `readWindowsAsarHandoff(asar)` | Inspects `<asar>.purge-handoff.json`, verifies process liveness via `process.kill(pid, 0)` or handles stale `starting` timeouts (>30s), returning structured status objects [lib/windows-asar-handoff.js:100-118](). |

### Job Object Resilience
When launched inside managed enterprise environments or CI pipelines, child processes can be bound to Windows Job Objects with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`. To ensure the PowerShell broker outlives its Node launcher, scripts like `scripts/check-windows-job-handoff.ps1` verify that the helper successfully decouples from parent job constraints and independently awaits host closure [scripts/check-windows-job-handoff.ps1:23-90]().

Sources: `lib/windows-asar-handoff.js:100-202`, `scripts/check-windows-job-handoff.ps1:1-97` [lib/windows-asar-handoff.js](), [scripts/check-windows-job-handoff.ps1]()

---

# Page: Update and Maintenance System

# Update and Maintenance System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MAINTENANCE.md](docs/MAINTENANCE.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)
- [package-lock.json](package-lock.json)

</details>



The Update and Maintenance System provides the architectural foundation for safe plugin lifecycle management, remote version verification, cryptographic integrity enforcement, transactional state rollbacks, content-addressed backup deduplication, and post-update settlement within the `dsh-purge-community` ecosystem. It guarantees that updates and maintenance operations do not leave host environments or user profiles in an inconsistent state.

Sources: `[lib/index.js:3-8]`, `[docs/MAINTENANCE.md:1-14]()`

---

## Architecture Overview

The system coordinates several decoupled modules located in `lib/` to handle network communication, state validation, snapshot creation, and host reapplication logic. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Update Checking"] --> B["Snapshot Creation"]
        B --> C["Transactional Installation"]
        C --> D["Host Settlement"]
    end
    subgraph "Code Entity Space"
        E["lib/update.js:checkUpdate"] --> F["lib/community.js:Maintenance"]
        F --> G["lib/update-install.js:overlayFromZip"]
        G --> H["lib/settle-policy.js:settleMayReapply"]
    end
```
Sources: `[lib/update.js:30-40]`, `[lib/community.js:8-12]()`, `[lib/settle-policy.js:45-52]()`

---

## 5.1 Update Pipeline — Checking, Downloading, and Installing

The update pipeline manages the discovery, verification, and deployment of new package releases. It supports channel management separating the verified `stable` fork release channel from legacy `beta` upstream channels, handles proxy and SOCKS5 network configurations, and enforces strict SHA256 checksum validation before any payload is staged.

For detailed information on the update lifecycle, check policies, proxy integrations, and state files (`update-state.json`, `update-status.json`), see [Update Pipeline — Checking, Downloading, and Installing](#5.1).

```mermaid
sequenceDiagram
    participant User as "User/CLI"
    participant Net as "lib/update-net.js"
    participant Updater as "lib/update.js"
    participant Maint as "lib/community.js Maintenance"
    User->>Updater: "applyUpdate()"
    Updater->>Net: "requestBuffer() with timeout"
    Net-->>Updater: "Archive Buffer & SHA256"
    Updater->>Maint: "snapshot() prior to install"
    Maint-->>Updater: "Maintenance Lock Acquired"
    Updater->>Updater: "Extract and Overlay"
```
Sources: `[lib/update.js:30-56]`, `[docs/MAINTENANCE.md:33-36]()`

---

## 5.2 Backup, Rollback, and Maintenance Locks

Transactional integrity is maintained via the `Maintenance` class and content-addressed snapshotting. Before any destructive file modification or package migration occurs, a backup manifest (`manifest.json`) is generated, capturing file hashes and active configurations, while binary assets are deduplicated into `objects/`. Maintenance locks prevent concurrent execution conflicts, and rollback transactions allow recovery from failed states.

For detailed mechanics on snapshot creation, deduplication algorithms, stale lock handling, retention policies, and transactional installation pipelines, see [Backup, Rollback, and Maintenance Locks](#5.2).

Sources: `[lib/core.js:10-12]`, `[docs/MAINTENANCE.md:11-30]()`

---

## 5.3 Reapply and Settle Policies

When host applications undergo updates, restarts, or ASAR replacements, applied patches may become unlinked or invalidated. The settle policy engine evaluates the system state during startup, inspecting applied stamps (`readAppliedStamp`, `stampMatches`) and verifying host patch markers (`hostStillHasAppliedPatches`) to determine whether automatic patch reapplication or healing is required.

For details on stamp validation, settle delays, and the startup settle pipeline, see [Reapply and Settle Policies](#5.3).

Sources: `[lib/index.js:45-52]`, `[lib/core.js:1-10]()`

---

# Page: Update Pipeline — Checking, Downloading, and Installing

# Update Pipeline — Checking, Downloading, and Installing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.75.md](docs/releases/1.6.75.md)
- [docs/update-layout-130-132-137.md](docs/update-layout-130-132-137.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update-http.js](lib/update-http.js)
- [lib/update-install.js](lib/update-install.js)
- [lib/update-policy.js](lib/update-policy.js)
- [lib/update.js](lib/update.js)
- [packages/purge-panel/src/styles/native.css](packages/purge-panel/src/styles/native.css)
- [test/desktop-cli-130.test.mjs](test/desktop-cli-130.test.mjs)
- [test/update-http.test.mjs](test/update-http.test.mjs)
- [test/update-integrity.test.mjs](test/update-integrity.test.mjs)
- [test/update-policy.test.mjs](test/update-policy.test.mjs)

</details>



This page covers the end-to-end update architecture of the `dsh-purge-community` plugin, detailing how version checks are scheduled, how network requests handle proxies and authentication tokens securely, how updates are verified using strict SHA256 and source tree integrity checks, and how state and policy preferences are persisted.

Sources: [lib/update.js](), [lib/update-policy.js](), [lib/update-http.js](), [lib/update-install.js](), [lib/update-integrity.js]()

---

## 1. Update Architecture and Lifecycle Overview

The update pipeline manages the lifecycle of plugin updates across checking, planning, downloading, verification, installation, and restart state reconciliation. It is orchestrated by `createUpdateController` in `lib/update-policy.js` and execution logic in `lib/update.js`.

The lifecycle transitions through the following phases:
1. **Periodic/Manual Check**: Evaluates whether a newer release is available by comparing the running version against remote sources based on channel preferences.
2. **Policy Evaluation**: Consults `preferences()` to determine whether auto-installation is permitted or if the update should remain pending user review.
3. **Transport & Download**: Fetches metadata and verified archives using `update-http.js` with dedicated proxy and token scoping.
4. **Integrity Verification**: Validates the downloaded archive via `sourceManifest()` and `verifySourceTree()` before writing to disk.
5. **Transactional Installation**: Backs up the current installation directory and applies the update, rolling back on failure.
6. **State Reconciliation**: Records update outcomes in `update-status.json` and tracks restart requirements.

### Update Lifecycle Data Flow

```mermaid
graph TD
    subgraph "Scheduler & Policy [lib/update-policy.js]"
        A["createUpdateController"] --> B["preferences (home)"]
        B --> C{"autoCheck / autoInstall Enabled?"}
    end

    subgraph "Network & Retrieval [lib/update-net.js & update-http.js]"
        C -- "Yes" --> D["checkUpdate / remoteHeadSha"]
        D --> E["downloadPluginArchive"]
    end

    subgraph "Verification & Integrity [lib/update-integrity.js]"
        E --> F["sourceManifest & verifySourceTree"]
    end

    subgraph "Installation & Persistence [lib/update-install.js]"
        F -- "SHA256 & Tree Valid" --> G["dirBackup (Snapshot)"]
        G --> H["overlayFromZip / swapDir"]
        H -- "Failure" --> I["dirRestore (Rollback)"]
        H -- "Success" --> J["reconcileUpdateStatus (update-status.json)"]
    end
```
**Sources:** [lib/update.js](), [lib/update-policy.js](), [lib/update-http.js](), [lib/update-install.js](), [lib/update-integrity.js]()

---

## 2. Policy Configuration and Scheduler (`update-policy.js`)

Update preferences, behavioral flags, and network credentials are managed independently from core runtime patches. 

### Preferences and Settings Schema
Preferences are stored in `dsh-purge/update-preferences.json`, while sensitive channel credentials (such as proxy URLs and GitHub tokens) are isolated in `dsh-purge/update-channel.json` [lib/update-policy.js:11-16]().

- **`autoCheck`**: Boolean flag controlling whether background checks are active (default: `true`) [lib/update-policy.js:43]().
- **`autoInstall`**: Boolean flag determining if verified updates are applied automatically upon detection (default: `false`) [lib/update-policy.js:44]().
- **`intervalHours`**: Integer between `1` and `168` specifying the check frequency (default: `6` hours) [lib/update-policy.js:45]().
- **`proxyUrl`**: String defining an optional proxy endpoint (`http`, `https`, or `socks5`) [lib/update-policy.js:63-75]().
- **`githubToken`**: Optional GitHub personal access token (20–255 characters) used to avoid API rate limits [lib/update-policy.js:76-79]().
- **`mirrorUrl`**: Optional GitHub mirror URL for download redirection [lib/update-policy.js:32]().

### Isolated Update Environment Variables
To ensure network calls do not contaminate the host environment or global process state, `updateEnv()` constructs a scoped environment object containing only update-specific overrides like `PURGE_HTTPS_PROXY`, `GITHUB_TOKEN`, and `PURGE_GH_MIRROR` [lib/update-policy.js:96-106]().

| Field / Function | Code Entity | Role |
| :--- | :--- | :--- |
| Preferences Reader | `preferences(home, legacy)` | Loads and validates behavioral settings [lib/update-policy.js:39-60]() |
| Channel Settings | `channelSettings(home)` | Manages secure token and proxy configuration [lib/update-policy.js:28-38]() |
| Settings Mutator | `savePreferences(home, patch)` | Validates and persists preference updates atomically [lib/update-policy.js:121-158]() |
| Environment Scoper | `updateEnv(home, legacy, inherited)` | Generates isolated environment variables for requests [lib/update-policy.js:96-106]() |

**Sources:** [lib/update-policy.js](), [test/update-policy.test.mjs]()

---

## 3. Network Transport, Proxies, and Authentication (`update-http.js`)

All network communication for release metadata, version manifests, and plugin archives is handled by `lib/update-http.js`. This transport layer operates independently of global HTTP/HTTPS agents.

### Proxy Resolution and SOCKS5 Support
The function `proxyFor()` evaluates proxy requirements for target URLs by checking environment variables (`https_proxy`, `PURGE_HTTPS_PROXY`, etc.) and system proxy configurations on Windows via `readWindowsProxy()` [lib/update-http.js:37-48, 45-54](). 
- **Bypass Rules**: `bypassProxy()` evaluates `no_proxy` rules, supporting wildcard domains, CIDR-like matching, and `<local>` identifiers [lib/update-http.js:18-29]().
- **Protocol Handlers**: Supports `http:`, `https:`, and `socks5:` / `socks5h:` protocols. SOCKS5 connections are established via `socksTunnel()` followed by TLS encapsulation [lib/update-http.js:77-86]().

### GitHub Authentication and Rate Limiting
`githubHeaders()` injects appropriate request headers for GitHub endpoints, attaching an `Authorization: Bearer <token>` header when `GITHUB_TOKEN` or `GH_TOKEN` is available for `api.github.com` [lib/update-http.js:55-61](). 
- **Rate-Limit Handling**: `httpFailure()` inspects HTTP status codes (`403`, `429`, `401`, `404`) and headers such as `x-ratelimit-remaining` and `x-ratelimit-reset` to generate actionable diagnostic messages when API limits are exhausted [lib/update-http.js:62-72]().

```mermaid
graph TD
    A["HTTP Request URL"] --> B{"Bypass Proxy Rules? (bypassProxy)"}
    B -- "Yes" --> C["Direct Connection"]
    B -- "No" --> D["Resolve Proxy (proxyFor)"]
    D --> E{"Protocol Type"}
    E -- "HTTP/HTTPS CONNECT" --> F["https.Agent & HTTP CONNECT Method"]
    E -- "SOCKS5 / SOCKS5h" --> G["socksTunnel() Socket Handler"]
    F --> H["githubHeaders() Injection"]
    G --> H
    H --> I["Target GitHub / CDN Endpoint"]
```
**Sources:** [lib/update-http.js]()

---

## 4. Channel Management and Source Integrity (`update.js`, `update-integrity.js`, `update-install.js`)

The update pipeline supports dual distribution channels with strict boundary rules to protect the community installation.

### Channel Definitions
Managed in `lib/update.js`, two primary channels are defined:
- **`stable` (Default)**: Pulls from the fork's verified release package ecosystem (`releasedVersions()` in `lib/community.js`), backed by SHA256SUMS and Maintenance snapshots. Upstream branch overlays are prohibited here [lib/update.js:105-108]() [lib/update.js:11-14]().
- **`beta` (Legacy Upstream)**: Connects to upstream repository references (`BETA_REF`). Marked as legacy, installations land in isolated directories with explicit warnings (`UPSTREAM_WARNING`) so they never overwrite the primary community package [lib/update.js:107-110, 189]().

### Component Architecture: Channels & Integrity

```mermaid
graph TD
    subgraph "Channel Management [lib/update.js]"
        CH["CHANNELS Map"] --> ST["stable (Fork Release Package)"]
        CH --> BT["beta (Upstream Legacy Lane)"]
    end

    subgraph "Integrity & Verification [lib/update-integrity.js]"
        ST --> DM["downloadPluginArchive"]
        DM --> SM["sourceManifest (Commit & Tree Validation)"]
        SM --> VT["verifySourceTree (SHA256 / SHA1 Blob Check)"]
    end

    subgraph "Filesystem Transaction [lib/update-install.js]"
        VT -- "Passed" --> BK["dirBackup / Maintenance Snapshot"]
        BK --> OL["overlayFromZip / swapDir"]
        OL -- "Failure" --> RB["dirRestore (Rollback)"]
    end
```

### Source Integrity Enforcement
Before any archive is applied to disk, `downloadPluginArchive()` and `sourceManifest()` in `lib/update-integrity.js` enforce strict checks:
1. **Commit Pinning**: Ensures remote archives reference valid verified commit hashes rather than floating branches when required [test/update-integrity.test.mjs:45-51]().
2. **File Tree Hashing**: Computes SHA1/SHA256 blobs for every file contained in the archive, rejecting extraneous files, missing core components, or path traversal attempts (`../`) [test/update-integrity.test.mjs:33-44]().
3. **Atomic Swapping**: If verification fails, the target directory remains untouched, preventing partial or corrupted overwrites [test/update-integrity.test.mjs:64-72]().

**Sources:** [lib/update.js](), [lib/update-integrity.js](), [lib/update-install.js](), [test/update-integrity.test.mjs]()

---

## 5. Persistence States (`update-state.json`, `update-status.json`)

The update system maintains state across sessions using structured JSON persistence files located within `DSH_HOME/dsh-purge/`.

### State Files
- **`update-status.json`**: Records the outcome of the most recent check or installation attempt, including fields such as `hasUpdate`, `pendingVersion`, `restartRequired`, and `error` [lib/update-policy.js:159-161]() [test/update-policy.test.mjs:40, 56-57]().
- **`update-channel.json`**: Stores isolated channel preferences, proxy configurations, and GitHub authentication tokens [lib/update-policy.js:15-16, 28-38]().

### Status Reconciliation
When the host runtime initializes, `reconcileUpdateStatus()` compares the currently loaded runtime version against the version installed on disk [lib/update-policy.js:163-172](). If the installed version matches the running version, pending restart flags are cleared, confirming that the update process completed successfully upon host restart [test/update-policy.test.mjs:52-61]().

**Sources:** [lib/update.js](), [lib/update-policy.js](), [test/update-policy.test.mjs]()

---

# Page: Backup, Rollback, and Maintenance Locks

# 5.2 Backup, Rollback, and Maintenance Locks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MAINTENANCE.md](docs/MAINTENANCE.md)
- [lib/atomic-files.js](lib/atomic-files.js)
- [lib/community.js](lib/community.js)
- [lib/steering.js](lib/steering.js)
- [lib/update-state.js](lib/update-state.js)
- [package-lock.json](package-lock.json)
- [test/apply-missing-target.test.mjs](test/apply-missing-target.test.mjs)
- [test/audit-regressions.test.mjs](test/audit-regressions.test.mjs)
- [test/community.test.mjs](test/community.test.mjs)
- [test/stale-maintenance-lock.test.mjs](test/stale-maintenance-lock.test.mjs)

</details>



## Purpose and Scope

This page documents the update safety subsystems in `dsh-purge-community`, focusing on the `Maintenance` class, content-addressed snapshot creation, SHA-256 integrity verification, transactional rollbacks, and multi-process maintenance locking. These mechanisms guarantee safe state transitions during host patching and plugin upgrades without corrupting user profiles or system dependencies.

---

## 1. The Maintenance Class and Snapshot Architecture

The `Maintenance` class orchestrates snapshot backups, integrity validations, and transactional rollbacks. Snapshots are stored within the DSH home directory under `$DSH_HOME/dsh-purge-community/backups/<id>/manifest.json` [docs/MAINTENANCE.md:13](). 

Each snapshot captures:
- Installed Purge packages and profile configuration files (`package.json`, `cordis.patch.yml`, `pnpm-lock.yaml`) [docs/MAINTENANCE.md:14]()
- Purge status state, `prompt-inject.md`, and workspace rules [docs/MAINTENANCE.md:14]()
- Content-addressed deduplicated blobs stored in the `objects/` directory [docs/MAINTENANCE.md:13]()

```mermaid
graph TD
    subcode["Natural Language & Code Mapping"]
    A["User Request / CLI Action"] -->|"calls backup()"| B["Maintenance Class (lib/community.js)"]
    B -->|"checkpointProfile()"| C["Profile & Package State"]
    B -->|"packRestoredPackage()"| D["Content-Addressed Objects (objects/)"]
    C --> E["manifest.json (SHA256 Manifest)"]
    D --> E
    E --> F["Backed up snapshot directory"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Snapshot creation pipeline connecting the `Maintenance` execution flow to storage structures.*

**Sources:** `docs/MAINTENANCE.md:11-15`, `lib/community.js:19`, `test/community.test.mjs:135-152`

---

## 2. Maintenance Lock Acquisition and Stale Lock Handling

To prevent concurrent write corruption across multiple CLI invocations or background tasks, the system utilizes an exclusive file-based maintenance lock (`maintenance.lock`) accompanied by a guard directory (`maintenance.guard`) [docs/MAINTENANCE.md:13](), [test/stale-maintenance-lock.test.mjs:20-22]().

The `acquireMaintenanceLock` function governs mutex acquisition:
1. **Exclusive Lock Check**: Attempts to open or write the lock file using atomic flags.
2. **Stale Lock Identification**: If a lock file contains a dead PID (verified via `ESRCH` or custom liveness signals), it is safely reclaimed [test/stale-maintenance-lock.test.mjs:18-23]().
3. **Live Process Protection**: Locks held by active processes or unverified PIDs are never forcibly removed based merely on file age [test/stale-maintenance-lock.test.mjs:24-28]().

```mermaid
graph TD
    L1["acquireMaintenanceLock()"] --> L2{"Lock Exists?"}
    L2 -->|No| L3["Create Lock File (Exclusive)"]
    L2 -->|Yes| L4["Read PID / Metadata"]
    L4 --> L5{"Process Alive?"}
    L5 -->|No ESRCH| L6["Reclaim Dead Lock"]
    L5 -->|Yes| L7["Throw MAINTENANCE_BUSY"]
    L3 --> L8["Acquired Successfully"]
    L6 --> L3

    style L1 fill:none,stroke:#000,stroke-width:1px
    style L2 fill:none,stroke:#000,stroke-width:1px
    style L3 fill:none,stroke:#000,stroke-width:1px
    style L4 fill:none,stroke:#000,stroke-width:1px
    style L5 fill:none,stroke:#000,stroke-width:1px
    style L6 fill:none,stroke:#000,stroke-width:1px
    style L7 fill:none,stroke:#000,stroke-width:1px
    style L8 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Flow of `acquireMaintenanceLock` validating liveness and preventing race conditions.*

**Sources:** `docs/MAINTENANCE.md:13`, `lib/community.js:5`, `test/stale-maintenance-lock.test.mjs:9-39`

---

## 3. Prune and Retention Policies

The snapshot storage system enforces automated cleanup policies to prevent disk exhaustion while maintaining recovery options:
- **Count Retention**: Retains the last 5 operational snapshots [docs/MAINTENANCE.md:13]().
- **Temporal Retention**: Retains 1 snapshot per day for the preceding 7 days [docs/MAINTENANCE.md:13]().
- **Size Caps**: Enforces a total storage byte ceiling (default 200MB) [docs/MAINTENANCE.md:13]().
- **Protection of Active State**: Currently executing operation snapshots are locked against pruning regardless of age [docs/MAINTENANCE.md:13]().

| Retention Parameter | Default Rule | Scope |
| :--- | :--- | :--- |
| `keepLast` | Latest 5 backups | Count-based rolling window |
| `keepDays` | 1 daily for 7 days | Time-based historical window |
| `maxTotalBytes` | 200 MB ceiling | Storage capacity limit |
| Active Lock | Protected | Prevents removal of in-flight states |

**Sources:** `docs/MAINTENANCE.md:11-15`, `test/community.test.mjs:135-152`

---

## 4. Rollback Transactions and Checkpoint Recovery

Rollbacks restore a prior snapshot while preserving runtime changes to unrelated components. 

```javascript
// Example CLI rollback entrypoint sequence
purge-community backup
purge-community rollback <backup-id>
```
*Source: [docs/MAINTENANCE.md:24-25]()*

### Rollback Execution Phases
1. **Integrity Validation**: Verifies all SHA-256 hashes listed in `manifest.json` against disk contents. Tampered backups are rejected before touching system state [test/community.test.mjs:172-190]().
2. **Current State Checkpoint**: Captures a pre-rollback checkpoint to guard against aborted recovery operations [docs/MAINTENANCE.md:21]().
3. **Target Restoration**: Reinstalls the package code associated with the backup identifier while keeping active prompt modifications, workspace rules, and user-defined settings intact [docs/MAINTENANCE.md:21]().

**Sources:** `docs/MAINTENANCE.md:21-29`, `test/community.test.mjs:172-194`, `lib/community.js:19`

---

## 5. Transactional Installation Pipeline

The installation and update pipeline ensures that file mutations occur atomically:
- **Persistent Copying**: Downloaded packages are copied to a persistent package (`pkgs`) directory to prevent `file:` dependency resolution breakages against temporary folders [docs/MAINTENANCE.md:19]().
- **Atomic File Replacement**: Uses `atomicFiles` utilities (backed by `atomicWriteSync` and rename retries with exponential backoff) to update configuration files and preserve POSIX permission bits (`rwx`) [lib/atomic-files.js:39-52](), [test/audit-regressions.test.mjs:43-72]().
- **Error Handling & Rollback Triggers**: If migration fails midway, the system reports the failure, preserves diagnostic logs, and rolls back graph dependencies without clearing global caches or changing upstream sources [docs/MAINTENANCE.md:19](), [docs/MAINTENANCE.md:35]().

**Sources:** `docs/MAINTENANCE.md:19-35`, `lib/atomic-files.js:1-90`, `test/audit-regressions.test.mjs:43-72`

---

# Page: Reapply and Settle Policies

# Reapply and Settle Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/maintenance-1.6.61.md](docs/maintenance-1.6.61.md)
- [docs/releases/1.6.61.md](docs/releases/1.6.61.md)
- [lib/core.js](lib/core.js)
- [lib/desktop.js](lib/desktop.js)
- [lib/extract-asar.js](lib/extract-asar.js)
- [lib/index.js](lib/index.js)
- [lib/reapply.js](lib/reapply.js)
- [lib/update.js](lib/update.js)

</details>



This section covers the automatic patch reapplication and settle mechanisms in `dsh-purge-community`. When DeepSeek Harness (DSH) hosts undergo updates, underlying agent files or ASAR archives may be reset to sealed states or modified, causing applied patches to drift or disappear. The plugin coordinates a startup settle pipeline using persistent stamps (`applied.json`), revision tracking (`installedRev`), host cleanliness checks, and policy rules in `settle-policy.js` to determine whether patches require reapplication or if the host needs a controlled restart.

---

## 1. Applied Stamps and Revision Tracking

The reapplication subsystem tracks patch application state using a combination of an installed revision identifier and a structured application stamp stored in the DSH configuration directory.

- `installedRevPath()`: Resolves to `path.join(core.findDshHome(), "dsh-purge", "installed-rev")`, which stores the Git commit hash or version tag corresponding to the currently active plugin install revision [lib/reapply.js:17-19]().
- `appliedStampPath()`: Resolves to `path.join(core.findDshHome(), "dsh-purge", "applied.json")`, persisting the JSON structure containing the plugin version, application hash (`sha`), and ISO timestamp [lib/reapply.js:29-31, 93-101]().
- `readAppliedStamp()`: Parses `applied.json`, returning an object containing `version` and `sha`, or `null` if the file is missing or unparseable [lib/reapply.js:37-47]().
- `resolveApplySha(explicit)`: Resolves the active revision string. If an explicit value is provided, it handles stale apply placeholders; otherwise, it falls back to `installedRev()` or generates an `apply:<version>` placeholder based on `pluginVersion()` [lib/reapply.js:76-83]().

```mermaid
graph TD
    A["Startup Check"] --> B["readAppliedStamp()"]
    B --> C{"Stamp Exists?"}
    C -->|Yes| D["Extract version & sha"]
    C -->|No| E["Return null / Unaligned"]
    D --> F["installedRev() Lookup"]
    F --> G["stampMatches() Evaluation"]

    sub:CodeEntities
    class B,D,F,G codeEntity;
```
*Sources: [lib/reapply.js:17-47](), [lib/reapply.js:76-83]()*

---

## 2. Version and Revision Alignment Mechanics

To prevent redundant patch reapplication across sessions, the plugin compares runtime versions and Git revision hashes against the recorded stamp.

- `stampMatches(stamp, version, rev)`: Validates whether the recorded `stamp` matches the current plugin `version` and host revision `rev`. It returns `false` if the stamp is missing, version strings mismatch, or the stamp lacks a `sha` field [lib/reapply.js:104-107]().
- `sameRev(a, b)`: Safely compares two revision strings. It permits short-prefix matching for Git SHA hashes (`/^[0-9a-f]{7,40}$/i`), but enforces strict equality for placeholders [lib/reapply.js:49-56]().
- `isApplyPlaceholder(sha)`: Detects if a revision string begins with `apply:` or equals `"applied"`, indicating a manual patch application without an underlying Git repository commit [lib/reapply.js:58-61]().

```mermaid
graph TD
    Start["stampMatches(stamp, version, rev)"] --> CheckVer{"stamp.version === version?"}
    CheckVer -->|No| Fail[Returns false]
    CheckVer -->|Yes| CheckSha{"Has stamp.sha?"}
    CheckSha -->|No| Fail
    CheckSha -->|Yes| CheckPlaceholder{"isApplyPlaceholder?"}
    CheckPlaceholder -->|Yes| Success[Returns true]
    CheckPlaceholder -->|No| CheckSameRev{"sameRev(current, stamp.sha)"}
    CheckSameRev -->|True| Success
    CheckSameRev -->|False| Fail

    sub:CodeEntities
    class Start,CheckVer,CheckSha,CheckPlaceholder,CheckSameRev codeEntity;
```
*Sources: [lib/reapply.js:49-114]()*

---

## 3. Host Integrity and Drift Verification

Even when installation stamps match, host-side updates or external resets can strip clean markers or replace agent loop files. The reapplication pipeline verifies underlying host integrity.

- `hostStillHasAppliedPatches()`: Checks whether the desktop ASAR archive is still sealed (via `core.desktopAsarStillSealed()`) or if agent clean markers are absent (`core.hostCleanMarkersPresent(aiBase)`), indicating the host was reset by an official update [lib/reapply.js:120-133]().
- `canHealEmptyStamp(...)`: Determines whether an empty stamp can be safely healed in-place without triggering a full reapply cycle [lib/reapply.js:136-140]().
- `hostPatchesStillPending()`: Performs a granular per-patch evaluation by inspecting `core.patchStatus(aiBase)`. If any patch returns a `"pending"` status, drift has occurred despite matching stamps [lib/reapply.js:152-161]().
- `patchesMatchInstallStrict()`: Combines basic stamp matching with strict per-patch pending verification (`hostPatchesStillPending()`) to prevent stale marker false-positives [lib/reapply.js:164-168]().

```mermaid
graph TD
    A["patchesMatchInstallStrict()"] --> B["patchesMatchInstall()"]
    B -->|False| C["Returns false (Needs Reapply)"]
    B -->|True| D["hostPatchesStillPending()"]
    D -->|Any pending patch| C
    D -->|All applied| E["Returns true (Fully Aligned)"]

    sub:CodeEntities
    class A,B,D,patchesMatchInstallStrict,patchesMatchInstall,hostPatchesStillPending codeEntity;
```
*Sources: [lib/reapply.js:120-168]()*

---

## 4. Startup Settle Pipeline and Policy Routing

The settle pipeline governs runtime lifecycle decisions, determining when agent contexts must restart or whether reapplication can proceed safely.

- `settleMayReapply()`: Evaluates whether environmental flags and state conditions permit automatic patch reapplication during startup [lib/index.js:49]().
- `settleMayRestart()`: Governs whether the harness process can be restarted automatically after patch application [lib/index.js:50]().
- `applyShouldRestart()`: Checks whether applied updates require a process restart to take effect in memory [lib/index.js:46]().
- `watchContextLife()`: Monitors active agent session contexts to ensure lifecycle stability during settle operations [lib/index.js:51]().

```mermaid
graph TD
    Start["Agent Startup / Plugin Load"] --> ReadStamp["readAppliedStamp()"]
    ReadStamp --> Match["patchesMatchInstallStrict()"]
    Match -->|Aligned| Stable["Continue Normal Execution"]
    Match -->|Drifted / Missing| SettleCheck["settleMayReapply()"]
    SettleCheck -->|Allowed| Reapply["Execute Patch Reapplication"]
    Reapply --> RestartCheck["settleMayRestart() & applyShouldRestart()"]
    RestartCheck -->|Required| Restart["Trigger Harness Restart"]
    RestartCheck -->|Not Required| Stable

    sub:CodeEntities
    class ReadStamp,Match,SettleCheck,Reapply,RestartCheck,patchesMatchInstallStrict,settleMayReapply,settleMayRestart,applyShouldRestart codeEntity;
```
*Sources: [lib/index.js:46-52](), [lib/reapply.js:37-47, 164-168]()*

---

## 5. Healing and Recovery Mechanics

When minor version mismatches or empty stamps occur without actual host corruption, the subsystem executes non-destructive healing routines.

- `healEmptyAppliedStamp()`: Inspects existing applied stamps and seeds missing revision records if version metadata is consistent, preventing infinite boot loops caused by uninitialized stamps [lib/reapply.js:221-225]().
- `hostCleanEnoughToKeep()`: Verifies if existing host clean markers are present and patch statuses contain no `"pending"` or `"unmatched"` entries, allowing the system to bypass unnecessary full reversions (`revertAll`) [lib/reapply.js:174-186]().
- `markPatchesApplied(sha)`: Updates `installedRev` and writes a fresh applied stamp upon successful manual or automated patch application [lib/reapply.js:207-214]().

```Sources: [lib/reapply.js:174-225]()```

---

# Page: Purge Panel — Sidebar UI

# Purge Panel — Sidebar UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/native-panel.yml](.github/workflows/native-panel.yml)
- [NATIVE-PANEL.md](NATIVE-PANEL.md)
- [packages/purge-panel/.gitignore](packages/purge-panel/.gitignore)
- [packages/purge-panel/LICENSE](packages/purge-panel/LICENSE)
- [packages/purge-panel/client.js](packages/purge-panel/client.js)
- [packages/purge-panel/cordis.patch.yml](packages/purge-panel/cordis.patch.yml)
- [packages/purge-panel/index.js](packages/purge-panel/index.js)
- [packages/purge-panel/src/components/page.js](packages/purge-panel/src/components/page.js)
- [packages/purge-panel/test/community.cjs](packages/purge-panel/test/community.cjs)

</details>



## Purpose and Scope

The `purge-panel` package (`packages/purge-panel/`) provides a decoupled, native sidebar user interface for the DSH Purge plugin ecosystem [NATIVE-PANEL.md:1-4](). Operating independently from the upstream core plugin in the `native-panel` fork, it manages the user-facing control panel rendered within the DSH sidebar and main workspace view [NATIVE-PANEL.md:1-8](). 

This page provides a high-level architectural overview of the purge-panel package, its build pipeline, and its integration with the DSH host interface. For granular technical details regarding specific UI components, page layouts, API routing, and state management, refer to the child pages:
- For component structures and page layouts, see [Panel Components and Page Layout](#6.1).
- For API communication, request throttling, and state management, see [Panel API Client and State Management](#6.2).

```mermaid
graph TD
  subgraph "Natural Language Space"
    UI["Sidebar UI & Navigation"]
    API["Client API & Routing"]
    Build["Bundle Compilation"]
  end

  subgraph "Code Entity Space"
    PageJS["packages/purge-panel/src/components/page.js"]
    ClientJS["packages/purge-panel/client.js"]
    CordisYml["packages/purge-panel/cordis.patch.yml"]
  end

  UI --> PageJS
  API --> ClientJS
  Build --> CordisYml
```
*Diagram 1: Purge Panel Architecture Mapping.*

Sources: [NATIVE-PANEL.md:1-8](), [packages/purge-panel/client.js:1-50](), [packages/purge-panel/cordis.patch.yml:1-4]()

---

## Architecture and Integration

The purge-panel architecture decouples the visual interface from backend administration logic. The panel bundle is compiled into a standalone script (`client.js`) via local bundling pipelines [packages/purge-panel/client.js:1-5]() and loaded dynamically into the DSH plugin container [NATIVE-PANEL.md:5-10]().

Integration with DSH occurs through registration slots declared in the plugin manifest and extension hooks, mounting entries onto the left sidebar panel list and main application container [packages/purge-panel/test/community.cjs:204-210](). The package maintains isolation using dedicated CSS prefixes (`dshpp-`) and localized dictionaries to prevent style pollution with upstream components [NATIVE-PANEL.md:33-36]().

```mermaid
graph TD
  subgraph "DSH Host Environment"
    Host["DSH Desktop / Web Host"]
    Sidebar["Sidebar Slot: sidebar.panellist"]
    Main["Main Workspace Slot: main"]
  end

  subgraph "dsh-purge-panel Package"
    PluginIndex["packages/purge-panel/index.js"]
    ClientBundle["packages/purge-panel/client.js"]
    PurgePageComp["packages/purge-panel/src/components/page.js"]
  end

  Host --> PluginIndex
  PluginIndex --> ClientBundle
  ClientBundle --> Sidebar
  ClientBundle --> Main
  Main --> PurgePageComp
```
*Diagram 2: Panel Integration Flow with DSH Host.*

Sources: [packages/purge-panel/index.js:1-2](), [packages/purge-panel/client.js:1-5](), [packages/purge-panel/src/components/page.js:196-210](), [packages/purge-panel/test/community.cjs:204-210]()

---

## Panel Components and Page Layout

The visual presentation is centered around the `PurgePage` container component [packages/purge-panel/src/components/page.js:196-200](), which hosts a tabbed navigation interface covering status diagnostics, prompt management, rules, skills, drill environments, and maintenance settings [packages/purge-panel/src/components/page.js:16-23](). It also includes auxiliary indicators such as `StatusStrip`, `LayoutNotice`, and `VersionNotice` to communicate host compatibility and ASAR sealing states [packages/purge-panel/src/components/page.js:42-195]().

For detailed documentation on the component tree, tab sub-views, and layout states, see [Panel Components and Page Layout](#6.1).

Sources: [packages/purge-panel/src/components/page.js:1-202]()

---

## Panel API Client and State Management

Client-side interaction with the backend HTTP REST endpoints and slash commands relies on a dedicated networking abstraction layer (`packages/purge-panel/src/api/client.js`) equipped with `AbortController` timeouts and request throttling [packages/purge-panel/test/community.cjs:132-144](). Application state—including dock visibility, session contexts, and red team mode flags—is coordinated via state modules [NATIVE-PANEL.md:37-40]().

For detailed documentation on API routing, request wrappers, timeout strategies, state controllers, and the native-panel build/CI workflow, see [Panel API Client and State Management](#6.2).

Sources: [packages/purge-panel/test/community.cjs:102-144](), [NATIVE-PANEL.md:9-41]()

---

# Page: Panel Components and Page Layout

# Panel Components and Page Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/preview/rules.png](docs/preview/rules.png)
- [docs/preview/settings.png](docs/preview/settings.png)
- [packages/purge-panel/client.js](packages/purge-panel/client.js)
- [packages/purge-panel/src/components/maintenance.js](packages/purge-panel/src/components/maintenance.js)
- [packages/purge-panel/src/components/page.js](packages/purge-panel/src/components/page.js)
- [packages/purge-panel/src/components/patch-status.js](packages/purge-panel/src/components/patch-status.js)
- [packages/purge-panel/src/components/rewind.js](packages/purge-panel/src/components/rewind.js)
- [packages/purge-panel/src/components/settings-form.js](packages/purge-panel/src/components/settings-form.js)
- [packages/purge-panel/src/components/settings-shell.js](packages/purge-panel/src/components/settings-shell.js)
- [packages/purge-panel/src/shared/locale.js](packages/purge-panel/src/shared/locale.js)
- [packages/purge-panel/test/community.cjs](packages/purge-panel/test/community.cjs)
- [packages/purge-panel/test/layout-notice.test.cjs](packages/purge-panel/test/layout-notice.test.cjs)
- [packages/purge-panel/test/maintenance.test.cjs](packages/purge-panel/test/maintenance.test.cjs)
- [packages/purge-panel/test/rewind-browser.mjs](packages/purge-panel/test/rewind-browser.mjs)
- [packages/purge-panel/test/status.test.cjs](packages/purge-panel/test/status.test.cjs)

</details>



This page covers the architecture, component hierarchy, state management, and visual subsystems of the `purge-panel` user interface (`packages/purge-panel`). It details the container components (`PurgePage`, `SettingsRoot`), tab routing, diagnostic notification elements (`StatusStrip`, `LayoutNotice`, `VersionNotice`), settings forms (`PurgifySection`), patch-status visualization (`PatchGroups`), maintenance tools (`StatusExtras`, `CommunityMaintenance`), composer rewind controls, workspace sections, and the welcome initialization screen.

Sources: `[packages/purge-panel/src/components/page.js:1-349]()`, `[packages/purge-panel/src/components/settings-shell.js:1-199]()`

---

## 1. PurgePage Container and Tab Navigation

The UI presentation relies on two primary shell containers: `PurgePage` (full-page shell for the sidebar entry) and `SettingsRoot` (native settings overlay shell) [packages/purge-panel/src/components/page.js:1-3](), `[packages/purge-panel/src/components/settings-shell.js:84-101]()`. Both components organize the interface into distinct functional tabs defined by the `TABS` constant array: `status`, `prompt`, `rules`, `skills`, `drill`, and `more` [packages/purge-panel/src/components/page.js:16-23]().

```mermaid
graph TD
    A["PurgePage / SettingsRoot"] --> B["TABS Navigation"]
    B --> C["status -> PurgifySection & CommunityMaintenance"]
    B --> D["prompt -> PurgifySection (override textarea)"]
    B --> E["rules -> RulesSection"]
    B --> F["skills -> SkillsSection"]
    B --> G["drill -> __dshPurgeDrill.Panel"]
    B --> H["more -> Community Update & Maintenance"]
```
Sources: `[packages/purge-panel/src/components/page.js:16-23]`, `[packages/purge-panel/src/components/settings-shell.js:84-140]()`

State is maintained locally using React hooks (`useState`, `useEffect`, `useCallback`) inside `PurgePage` [packages/purge-panel/src/components/page.js:196-205](). When a tab is selected via `select(id)`, the component records visit state (`visited[id] = true`) to enable lazy mounting of heavy sub-trees like `RulesSection` and `SkillsSection` [packages/purge-panel/src/components/settings-shell.js:84-93]() [packages/purge-panel/src/components/settings-shell.js:144-149]().

Sources: `[packages/purge-panel/src/components/page.js:196-210]()`, `[packages/purge-panel/src/components/settings-shell.js:84-149]()`

---

## 2. StatusStrip, LayoutNotice, and VersionNotice

The status header block uses three specialized notification and metrics components to summarize host integrity:

1. **`StatusStrip`**: Renders a horizontal metrics strip containing the host version (`compat.host_version`), host compatibility level (`compatibilityLevelText`), and disk write statistics (`patches_applied`/`patches_total`) [packages/purge-panel/src/components/page.js:42-102]().
2. **`LayoutNotice`**: Evaluates `info.host_layout` and `info.asar_handoff` states to alert the user if an `app.asar` archive remains sealed, if process entry layouts are unconfirmed, or if a Windows/macOS ASAR replacement handoff is active, completed, or failed [packages/purge-panel/src/components/page.js:105-176]().
3. **`VersionNotice`**: Compares the backend plugin version (`info.plugin_version`) against the frontend bundle version (`__PANEL_VERSION__`). If they diverge, it renders a warning banner preventing silent configuration mismatches [packages/purge-panel/src/components/page.js:179-194]().

Sources: `[packages/purge-panel/src/components/page.js:42-194]()`

---

## 3. PurgifySection and Settings Form

The `PurgifySection` component manages core patching actions, prompt override textareas, server allowlists, and extension updates [packages/purge-panel/src/components/settings-form.js:39-46]() Renders form controls via asynchronous polling of `/dsh-purge/status`, `/dsh-purge/override`, and `/dsh-purge/update` endpoints [packages/purge-panel/src/components/settings-form.js:147]().

Key functions within `PurgifySection`:
* `readPromptBox()`: Synchronizes the live DOM value of the prompt override textarea with `overrideRef` [packages/purge-panel/src/components/settings-form.js:79-85]().
* `checkUpdate(id)`: Queries remote release metadata and updates `canApplyUpdate` state [packages/purge-panel/src/components/settings-form.js:141-160]().
* `postUpdate(body, kind, id)`: Executes installation, channel switching, or rollback mutations against `/dsh-purge/update` [packages/purge-panel/src/components/settings-form.js:165-181]().

Sources: `[packages/purge-panel/src/components/settings-form.js:39-187]()`

---

## 4. Patch-Status Display and Grouping

Patch status visualization is handled by `PatchGroups` [packages/purge-panel/src/components/patch-status.js:97-206](), which parses raw patch status dictionaries from the backend state object into grouped UI accordions.

```mermaid
graph TD
    A["state.patches / state.patch_status"] --> B["patchRowsOf(state)"]
    B --> C["LAYER_GROUP Mapping ('提示词', '代码', '工具', etc.)"]
    C --> D["tallyPatches(rows)"]
    D --> E["PatchGroups Render Loop"]
    E --> F["Pill Component (applied, drifted, pending)"]
```
Sources: `[packages/purge-panel/src/components/patch-status.js:56-206]()`

The `patchRowsOf` function extracts rows, filtering out non-applicable patches (`na`) and validating finite numeric IDs [packages/purge-panel/src/components/patch-status.js:56-71](). `tallyPatches` computes aggregate counts for `applied`, `pending`, `unmatched`, `partial`, `drifted`, `disabled`, and `skipped` states without counting drift as successful application [packages/purge-panel/src/components/patch-status.js:73-95]().

Sources: `[packages/purge-panel/src/components/patch-status.js:56-206]()`

---

## 5. Maintenance View and StatusExtras

The `StatusExtras` component provides compact top-level controls for integrity self-checks and prompt boosting [packages/purge-panel/src/components/maintenance.js:26-30]().

* **Self-Check Layer Aggregation**: Queries `/dsh-purge/selfcheck`, tabulating broken, pending, and uncertain layers across host, runtime, config, and layout domains [packages/purge-panel/src/components/maintenance.js:31-114]().
* **Probe Generation**: Triggers one-time token probes via `apiJson("/dsh-purge/probe", { method: "POST" })` to verify LLM reflection of injected markers [packages/purge-panel/src/components/maintenance.js:176-187]().
* **Boost Toggle**: Switches tail-reinforcement prompt appends on or off via `/dsh-purge/boost` [packages/purge-panel/src/components/maintenance.js:43-55]().
* **`CommunityMaintenance`**: Manages backup creation, rollback point selection, and community package upgrades [packages/purge-panel/test/maintenance.test.cjs:71-180]().

Sources: `[packages/purge-panel/src/components/maintenance.js:26-214]`, `[packages/purge-panel/test/maintenance.test.cjs:71-180]()`

---

## 6. Rewind Controls, Rules/Skills Sections, and Welcome Screen

Additional panel features integrate directly into host application slots and workflows:

* **Rewind Controls**: Registers the `dsh-purge-rewind` component into the `conversation.input.right` composer slot with an ordering weight of `20` [packages/purge-panel/test/community.cjs:197-203]().
* **Rules and Skills Sections**: Lazy-loads workspace rule management (`RulesSection`) and skill directory inspectors (`SkillsSection`) upon initial tab activation [packages/purge-panel/src/components/page.js:10-11](), `[packages/purge-panel/src/components/settings-shell.js:144-149]()`.
* **Welcome Screen**: Displays localized first-run notices (`welcome.title`, `welcome.lead`, `welcome.ban1`-`ban3`, `welcome.check`) defined in `packages/purge-panel/src/shared/locale.js` [packages/purge-panel/src/shared/locale.js:32-47](), ensuring user agreement to usage constraints before unlocking full panel features.

Sources: `[packages/purge-panel/src/components/page.js:10-11]`, `[packages/purge-panel/src/components/settings-shell.js:144-149]`, `[packages/purge-panel/src/shared/locale.js:32-47]`, `[packages/purge-panel/test/community.cjs:197-203]()`

---

# Page: Panel API Client and State Management

# Panel API Client and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/native-panel.yml](.github/workflows/native-panel.yml)
- [NATIVE-PANEL.md](NATIVE-PANEL.md)
- [packages/purge-panel/.gitignore](packages/purge-panel/.gitignore)
- [packages/purge-panel/LICENSE](packages/purge-panel/LICENSE)
- [packages/purge-panel/README.md](packages/purge-panel/README.md)
- [packages/purge-panel/cordis.patch.yml](packages/purge-panel/cordis.patch.yml)
- [packages/purge-panel/index.js](packages/purge-panel/index.js)
- [packages/purge-panel/package-lock.json](packages/purge-panel/package-lock.json)
- [packages/purge-panel/package.json](packages/purge-panel/package.json)
- [packages/purge-panel/src/components/primitives.js](packages/purge-panel/src/components/primitives.js)
- [packages/purge-panel/src/entry.js](packages/purge-panel/src/entry.js)
- [packages/purge-panel/src/state/legacy-visibility.js](packages/purge-panel/src/state/legacy-visibility.js)
- [packages/purge-panel/src/styles/index.js](packages/purge-panel/src/styles/index.js)
- [packages/purge-panel/src/styles/page.css](packages/purge-panel/src/styles/page.css)
- [packages/purge-panel/test/check.cjs](packages/purge-panel/test/check.cjs)
- [packages/purge-panel/test/requests.cjs](packages/purge-panel/test/requests.cjs)

</details>



## Purpose and Scope

This page covers the client-side API communication layers, request throttling and deduplication policies, timeout handling via `AbortController`, state management subsystems (`dock.js`, `session-context.js`, `legacy-visibility.js`), and the native-panel build and CI/CD pipeline for the `dsh-purge-panel` package (`packages/purge-panel`) [packages/purge-panel/README.md:1-49]().

---

## 1. Client-Side API Routing and Request Coalescing

The purge panel communicates with the host backend through abstracted routing functions (`apiUrl`, `apiJson`, and dedicated endpoints for rules and skills). To prevent redundant network chatter and race conditions during rapid user input, the client implements request coalescing and throttling.

Duplicate save actions triggered concurrently are merged into a single network transmission [packages/purge-panel/README.md:28](). If a save operation is in flight while a user continues editing, newer inputs are kept as local unsaved drafts, preventing slow network responses from overwriting active work [packages/purge-panel/README.md:27-28]().

```mermaid
graph TD
    UI["UserActionUI"] -->|TriggerSave| Coalesce["RequestCoalescer"]
    Coalesce -->|MergeConcurrent| HttpPost["FetchPOST /dsh-purge/*"]
    HttpPost -->|ResponseSlow| DraftProtect["PreserveUnsavedDrafts"]
    
    subgraph "Code Entity Space"
        Coalesce -->|ImplementedIn| ReqTest["packages/purge-panel/test/requests.cjs"]
        HttpPost -->|ClientRouting| PanelClient["client.js"]
    end
```

Sources: `[packages/purge-panel/test/requests.cjs:197-215](), [packages/purge-panel/README.md:25-33]()`

---

## 2. AbortController Timeouts and Error Resilience

Network requests enforce strict timeout barriers using `AbortController` instances. This prevents hanging requests from locking UI elements or blocking state updates. 

- **Timeout Guards**: Network calls apply a timeout window. If exceeded, the request aborts, preserving local state and restoring interactive elements like save buttons.
- **HTTP Status Validation**: Responses are validated for success status codes (e.g., `status < 400`). Non-200/500 errors reject cleanly without executing state updates that might corrupt configurations [packages/purge-panel/README.md:29]().
- **Graceful Fallbacks**: Skill and rule routing functions automatically fallback to legacy paths on `404` or `405` responses, but abort retry procedures on `500` server errors or malformed payloads to prevent infinite error loops [packages/purge-panel/README.md:46]().

```mermaid
sequenceDiagram
    participant UI as PurgePage
    participant Client as client.js
    participant Server as Host Backend

    UI->>Client: Request API Update
    Client->>Server: Fetch with AbortController
    alt Timeout or Network Failure
        Server--xClient: Aborted / No Response
        Client-->>UI: Restore UI & Retain Local Draft
    else HTTP 500 Error
        Server-->>Client: HTTP 500 Internal Error
        Client-->>UI: Display Notice, Skip Destructive Retry
    else Success (< 400)
        Server-->>Client: JSON Payload
        Client-->>UI: Update State Tree
    end
```

Sources: `[packages/purge-panel/README.md:25-33](), [packages/purge-panel/test/requests.cjs:229-237]()`

---

## 3. State Management Subsystems

State management across the purge panel is partitioned into isolated modules handling visibility, session context, UI overlays, and dock state.

### Legacy Visibility (`legacy-visibility.js`)
The legacy visibility subsystem suppresses official, deprecated DSH UI elements (such as old launch buttons and hero chips) by dynamically injecting a scoped stylesheet into the document `head` [packages/purge-panel/README.md:15]().

- **Selector Scope**: Targets `.dshp-launch`, `.dshp-hero-chip`, `.dshp-tab-chip`, and `.dshp-dock` with `display:none!important` [packages/purge-panel/src/state/legacy-visibility.js:1-3]()
- **Lifecycle Bound**: Installed during plugin application (`installLegacyVisibility()`) and cleanly removed via its returned disposer when the plugin is disabled or reloaded [packages/purge-panel/src/state/legacy-visibility.js:5-13]().

### Session Context (`session-context.js`)
Binds panel operations to the active DSH workspace session [packages/purge-panel/src/entry.js:61-63](). It listens to session switching events, ensuring that rule scanners and configuration views reflect the active conversation directory without leaking state across sessions [packages/purge-panel/README.md:46]().

### Dock and Overlays (`dock.js`)
Manages sidebar drawer toggling, authentication gating (`AuthGate`), and first-run welcome notices (`WelcomeNotice`) [packages/purge-panel/src/entry.js:41-57]().

```mermaid
graph TD
    PluginEntry["packages/purge-panel/src/entry.js"] -->|Effect| LegacyVis["legacy-visibility.js"]
    PluginEntry -->|Inject| SessionCtx["session-context.js"]
    PluginEntry -->|UseDock| DockState["dock.js"]
    
    LegacyVis -->|InjectStyle| DocHead["document.head"]
    SessionCtx -->|TrackWorkspace| ActiveSession["Active Workspace"]
    DockState -->|Toggle| PanelOverlays["PanelOverlays Component"]

    subgraph "Code Entity Space"
        LegacyVis -->|Defines| ILV["installLegacyVisibility()"]
        SessionCtx -->|Defines| BSC["bindSessionContext()"]
        DockState -->|Defines| UD["useDock()"]
    end
```

Sources: `[packages/purge-panel/src/entry.js:41-68](), [packages/purge-panel/src/state/legacy-visibility.js:1-13](), [packages/purge-panel/README.md:15,46]()`

---

## 4. Native-Panel Build, Testing, and CI/CD Pipeline

The `dsh-purge-panel` package maintains an independent build and testing workflow defined in its package manifest [packages/purge-panel/package.json:39-45]() and GitHub Actions configurations [.github/workflows/native-panel.yml:1-27]().

### Build Pipeline
- **Bundling**: Uses `esbuild` to compile modular source files from `src/` into the production-ready distribution artifact `client.js` [packages/purge-panel/README.md:23,43]().
- **Non-Manual Editing**: `client.js` is an automated build target; manual edits are prohibited [packages/purge-panel/README.md:23]().

### Test Suite
Executed via `npm test`, the test suite runs a series of assertions covering:
- Build check validation (`node scripts/build.mjs --check`) [packages/purge-panel/package.json:41]()
- Syntax verification (`node --check client.js`) [packages/purge-panel/package.json:43]()
- Functional component and request simulations (`node test/check.cjs`, `node test/requests.cjs`, `node test/api.mjs`) [packages/purge-panel/package.json:43]()
- Maintenance, restart, welcome, layout notice, apply result, and status test harnesses [packages/purge-panel/package.json:43]()

### Continuous Integration (`native-panel.yml`)
The GitHub Actions workflow automates quality gates on the `native-panel` branch:
1. **Checkout & Setup**: Installs Node.js (version 22) with npm caching [arguments in .github/workflows/native-panel.yml:18-23]()
2. **Dependencies**: Runs `npm ci --ignore-scripts --legacy-peer-deps` [packages/purge-panel/README.md:48]()
3. **Linting & Formatting**: Executes `npm run format:check` using Prettier [packages/purge-panel/package.json:42](), [.github/workflows/native-panel.yml:25]()
4. **Test Execution**: Runs `npm test` [packages/purge-panel/package.json:43](), [.github/workflows/native-panel.yml:26]()
5. **Packaging**: Generates a tarball via `npm pack --ignore-scripts` [NATIVE-PANEL.md:14](), [.github/workflows/native-panel.yml:27]()

```mermaid
graph TD
    Trigger["Push / PR on native-panel"] --> CIWorkflow[".github/workflows/native-panel.yml"]
    CIWorkflow --> SetupNode["Setup Node.js 22"]
    SetupType["npm ci"] --> FormatCheck["npm run format:check"]
    FormatCheck --> TestSuite["npm test (check.cjs, requests.cjs, api.mjs...)"]
    TestSuite --> Pack["npm pack --ignore-scripts"]

    subgraph "Code Entity Space"
        TestSuite -->|Validates| PackageJson["packages/purge-panel/package.json"]
        Pack -->|Produces| Tarball["dsh-purge-panel-1.1.2.tgz"]
    end
```

Sources: `[packages/purge-panel/package.json:39-52](), [.github/workflows/native-panel.yml:1-27](), [NATIVE-PANEL.md:5-17]()`

---

# Page: Red Team Subsystem

# Red Team Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/redteam/index.js](lib/redteam/index.js)
- [lib/redteam/store-core.js](lib/redteam/store-core.js)
- [lib/redteam/tools.js](lib/redteam/tools.js)
- [presets/redteam/agent.cordis.yml](presets/redteam/agent.cordis.yml)

</details>



## Purpose and Scope

The Red Team Subsystem within `dsh-purge-community` provides an integrated, SQLite-backed penetration testing and offensive security framework for the DeepSeek Harness (DSH) environment. It equips agents with specialized combat roles, structured toolsets for reconnaissance and exploitation, engagement workspaces, and an evidence ledger to track findings. 

As a parent page, this document outlines the high-level architecture, engagement model, and integration of the red team subsystem with the DSH agent framework. For deep technical details, refer to the child pages:
- [Red Team Store, Tools, and Evidence Ledger](#7.1)
- [Red Team Skills and Preset Configuration](#7.2)

Sources: [lib/redteam/index.js:34-36](), [lib/redteam/store-core.js:4-9]()

---

## Subsystem Architecture

The subsystem bridges host-level infrastructure management with agent-plane execution. It is structured around four primary pillars: the SQLite-backed asset and vulnerability store, the agent tool definitions, the user interface (purge panel integration), and the skill execution engine.

```mermaid
graph TD
    subgraph "Host Plane"
        A["dsh-purge-redteam<br/>lib/redteam/index.js"] --> B["RedteamStore<br/>lib/redteam/store-core.js"]
        A --> C["Setup and Skills Bootstrap<br/>lib/redteam/index.js"]
    end
    subgraph "Agent Plane"
        D["dsh-purge-redteam-tools<br/>lib/redteam/tools.js"] --> E["Agent Preset<br/>presets/redteam/agent.cordis.yml"]
        E --> F["Combat Roles<br/>recon, assess, vuln-scan, exploit, internal"]
    end
    B -.-> D
    C -.-> E
```
*Figure 1: Red Team Subsystem Architecture mapping natural language components to code entities.*

Sources: [lib/redteam/index.js:34-53](), [lib/redteam/store-core.js:4-10](), [lib/redteam/tools.js:95-99](), [presets/redteam/agent.cordis.yml:1-15]()

---

## Engagement Model and DSH Framework Integration

The subsystem coordinates multi-agent engagements through strict root session isolation and concurrency controls. Rather than relying on global variables that risk cross-contamination between parallel targets, agents derive their engagement workspace via root session ancestry [lib/redteam/tools.js:10-15]().

```mermaid
graph TD
    SR["resolveRootSession<br/>lib/redteam/tools.js:154"] --> BS["bindings Map<br/>lib/redteam/tools.js:101"]
    BS --> EN["engagementId Workspace<br/>lib/redteam/store-core.js:7-8"]
    MA["maxAgentsNow<br/>lib/redteam/tools.js:123"] --> SL["redteam_agent_slot<br/>lib/redteam/tools.js:58-60"]
    SL --> CB["Subagent Concurrency Cap <= 3<br/>presets/redteam/agent.cordis.yml:58-60"]
```
*Figure 2: Execution and Dispatch Flow mapping session resolution and concurrency rules.*

### Core Integration Principles
- **Root Session Binding**: Child agents inspect their parent header chain (`session.header.parentSession`) to inherit the correct engagement context, ensuring parallel engagements do not corrupt each other's state [lib/redteam/tools.js:132-153]().
- **Concurrency Enforcement**: Concurrency is hardware-enforced via `maxAgentsNow()`, limiting active execution slots per target workspace to a maximum of 3 concurrent subagents [lib/redteam/tools.js:123-126](), [presets/redteam/agent.cordis.yml:58-60]().
- **Combat Roles**: The command agent delegates tasks across five distinct specialist roles (`recon`, `assess`, `vuln-scan`, `exploit`, and `internal`), each governed by specialized prompt instructions [presets/redteam/agent.cordis.yml:62-71]().

Sources: [lib/redteam/tools.js:10-172](), [presets/redteam/agent.cordis.yml:45-71]()

---

## Child Page References

For comprehensive technical specifications, explore the child pages:
- **[Red Team Store, Tools, and Evidence Ledger](#7.1)**: Covers `RedteamStore` SQLite architecture, engagement workspaces, vulnerability categorization, scoring rules, `dsh-purge-redteam-tools` implementation, `EvidenceLedger` semantic hashing (`ev_id`), and report export pipelines.
- **[Red Team Skills and Preset Configuration](#7.2)**: Covers the 23 red team skill definitions in `skills/redteam/`, combat role assignments, `agent.cordis.yml` preset composition, subagent concurrency limits, anchor-gate bootstrapping, and self-healing initialization workflows.

Sources: [lib/redteam/store-core.js:1-50](), [lib/redteam/tools.js:20-35](), [lib/redteam/index.js:16-32]()

---

# Page: Red Team Store, Tools, and Evidence Ledger

# Red Team Store, Tools, and Evidence Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.78.md](docs/releases/1.6.78.md)
- [lib/redteam/atomic-write.js](lib/redteam/atomic-write.js)
- [lib/redteam/client.js](lib/redteam/client.js)
- [lib/redteam/evidence-ledger.mjs](lib/redteam/evidence-ledger.mjs)
- [lib/redteam/platform-config.js](lib/redteam/platform-config.js)
- [lib/redteam/store-core.js](lib/redteam/store-core.js)
- [lib/redteam/tools.js](lib/redteam/tools.js)
- [scripts/exec-proof.mjs](scripts/exec-proof.mjs)
- [skills/redteam/unauth-exploit.md](skills/redteam/unauth-exploit.md)
- [test/redteam-evidence-store.test.mjs](test/redteam-evidence-store.test.mjs)
- [test/redteam-host.test.mjs](test/redteam-host.test.mjs)

</details>



This page provides a deep technical dive into the penetration testing subsystem within `dsh-purge-community`. It covers the SQLite-backed engagement store (`RedteamStore`), the Cordis-integrated agent tool suite (`dsh-purge-redteam-tools`), the semantic-hashing evidence ledger (`EvidenceLedger`), atomic file persistence mechanisms, and the scoring and evaluation engine.

---

## 1. RedteamStore Architecture and Engagement Workspaces

The core red team asset database and engagement manager is implemented in `lib/redteam/store-core.js`. It operates without any direct Cordis plugin dependencies, allowing it to be shared uniformly across the host runtime, agent tools, and CLI scripts (`lib/redteam/store-core.js:4-9]`).

Engagement workspaces organize targets into dedicated directories under the `$DSH_HOME/redteam/engagements/` path. Each engagement workspace maintains its own isolated SQLite database instance using Node.js's native `DatabaseSync` module (`lib/redteam/store-core.js:10]`).

```mermaid
graph TD
    A["RedteamStore"] -->|"opens/manages"| B["Engagement Workspace Directory"]
    B --> C["engagement.db (SQLite DatabaseSync)"]
    B --> D["incoming/ & shots/"]
    C --> E["assets Table"]
    C --> F["vulnerabilities Table"]
    C --> G["evidence Table"]
    C --> H["residual_unknown Table"]

    classDef default stroke:#333,fill:none;
```
*Figure 1: RedteamStore Workspace and SQLite Architecture*

Sources: `lib/redteam/store-core.js:1-181`

---

## 2. Agent Tooling and Cordis Integration (`dsh-purge-redteam-tools`)

Agent tools are published under the Cordis plugin name `dsh-purge-redteam-tools` (`lib/redteam/tools.js:95]`). These tools do not run isolated servers themselves; instead, they resolve the host runtime's `ctx.redteam` store instance and expose model-visible functions via `@deepseek-ai/dsh-tools` (`lib/redteam/tools.js:2-7]`).

### Session Isolation and Concurrency Guards

To prevent multi-session pollution—where multiple parallel subagents write to a shared target state—tools derive engagement bindings by traversing up the parent session tree (`lib/redteam/tools.js:8-14`, `lib/redteam/tools.js:154-172]`). 

Concurrency caps are strictly enforced per engagement workspace using a reserved slot mechanism backed by `ctx.subagents.listChildren` and configured via `maxAgentsOf` settings (`lib/redteam/tools.js:10-15`, `lib/redteam/tools.js:122-126]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL_REQ["Agent Subroutine Call: redteam_vuln_add"]
    end

    subgraph "Code Entity Space"
    NL_REQ --> TOOL_ENTRY["dsh-purge-redteam-tools (lib/redteam/tools.js)"]
    TOOL_ENTRY --> RESOLVE["resolveRootSession(session)"]
    RESOLVE --> SLOT_CHECK["maxAgentsNow(ctx)"]
    SLOT_CHECK -->|Exceeds limit| REJECT["Reject Tool Execution"]
    SLOT_CHECK -->|Within limit| STORE_OP["RedteamStore DB Operation"]
    end

    classDef default stroke:#333,fill:none;
```
*Figure 2: Natural Language Space to Code Entity Space - Tool Dispatch Pipeline*

Sources: `lib/redteam/tools.js:1-172`

---

## 3. Evidence Ledger and Semantic Hashing (`EvidenceLedger`)

The evidence tracking system (`lib/redteam/evidence-ledger.mjs`) adapts the REA (Resources, Events, Agents) evidence model for offensive security operations. Every recorded evidence item receives a cryptographic semantic hash (`ev_id`) generated by sorting and canonicalizing the parameter and result payloads (`lib/redteam/evidence-ledger.mjs:43-55]`).

### Confidence Tiers

The ledger enforces a strict four-tier confidence model:
*   `claimed`: Subagent verbal reports ("I obtained root"). **Untrusted**; command execution or verification is required.
*   `observed`: Verified via raw tool output, successful database queries, or command validation (`scripts/exec-proof.mjs`).
*   `derived`: Formally derived from observed facts.
*   `inferred`: Heuristic assumptions or low-confidence indicators.

```mermaid
graph TD
    subgraph "Natural Language Space"
    SUBAGENT_CLAIM["Subagent Claims Success"]
    end

    subgraph "Code Entity Space"
    SUBAGENT_CLAIM --> REC["EvidenceLedger.record() (lib/redteam/evidence-ledger.mjs)"]
    REC --> VALIDATE["Validate confidence & authority"]
    VALIDATE --> HASH["canonicalize() + sha256()"]
    HASH --> GEN_ID["Generate ev_id ('ev_' + hex)"]
    GEN_ID --> STORE_DB["Insert into evidence Table"]
    end

    classDef default stroke:#333,fill:none;
```
*Figure 3: Natural Language Space to Code Entity Space - Evidence Ledger Ingestion*

Sources: `lib/redteam/evidence-ledger.mjs:1-189`

---

## 4. Safe Concurrency and Persistence (`atomic-write.js`)

To prevent JSON corruption caused by partial writes during sudden process terminations, configuration updates across platform settings and red team stores utilize atomic write sequences (`lib/redteam/atomic-write.js:3-7]`).

| Step | Operation | Description |
| :--- | :--- | :--- |
| 1 | `openSync` / `writeSync` | Writes data to a temporary file in the target directory (`file + '.tmp-' + pid + '-' + timestamp`) (`lib/redteam/atomic-write.js:8-10]`). |
| 2 | `fsyncSync` | Forces dirty pages to disk storage, ignoring filesystems that lack support (`lib/redteam/atomic-write.js:13]`). |
| 3 | `renameSync` | Atomically replaces the destination file with the temporary file (`lib/redteam/atomic-write.js:23]`). |

Sources: `lib/redteam/atomic-write.js:1-28`, `docs/releases/1.6.78.md:1-7`

---

## 5. Scoring Rules and Evaluation Engine

Engagement scoring and evaluation are handled through centralized rule evaluation functions in `lib/redteam/store-core.js` (re-exporting logic from `score-rules.js`). 

The engine processes database assets, discovered services, and validation states to calculate cumulative scoring boards (`lib/redteam/store-core.js:43-50]`). Scoring points are subject to caps (e.g., service-level point capping for `db-credential` or `server-host`) to ensure realistic risk metrics rather than inflated vulnerability counts.

Sources: `lib/redteam/store-core.js:42-70`

---

# Page: Red Team Skills and Preset Configuration

# Red Team Skills and Preset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/redteam/index.js](lib/redteam/index.js)
- [lib/redteam/ui.js](lib/redteam/ui.js)
- [presets/redteam/agent.cordis.yml](presets/redteam/agent.cordis.yml)
- [scripts/exec-proof.mjs](scripts/exec-proof.mjs)
- [skills/redteam/unauth-exploit.md](skills/redteam/unauth-exploit.md)
- [test/redteam-host.test.mjs](test/redteam-host.test.mjs)

</details>



## Purpose and Scope
This page covers the Red Team subsystem configuration within the `dsh-purge-community` plugin. It documents the 23 red team skill definitions stored in `skills/redteam/`, the 5 specialized combat roles (`recon`, `assess`, `vuln-scan`, `exploit`, `internal`), the redteam agent preset (`presets/redteam/agent.cordis.yml`), subagent concurrency guardrails, anchor-gate bootstrapping, and the runtime self-healing and setup workflows.

---

## 1. Redteam Agent Preset Architecture
The red team capabilities are packaged around an agent-plane composition defined in `presets/redteam/agent.cordis.yml`. This file mounts standing scopes into the Cordis framework, injecting persona configurations, hard constraints, and tool routing directives into active sessions without owning low-level sandboxes or database registries.

The preset configuration injects system instructions (`prefix`) that enforce command-line boundaries, execution policies, and isolation rules. It declares that the commander agent must act strictly as a director—planning tasks, delegating to subagents, analyzing outputs, and reporting to the user without executing manual attacks directly.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Agent Persona Instructions"] --> B["Command-Line Execution Guardrails"]
    end
    subgraph "Code Entity Space"
      C["presets/redteam/agent.cordis.yml"] -->|Defines Persona| D["lib/redteam/index.js::readRedteamDefinition"]
      D -->|Registers Preset| E["dsh-agent-presets Registry"]
      E -->|Mounts Standing Scope| F["Cordis Runtime Session"]
    end
    A -.-> C
    B -.-> C

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

### Key Configuration Mechanics
- **Preset ID**: Registered under the `redteam` identifier [lib/redteam/index.js:41]().
- **Path Resolution**: References to custom skill directories are dynamically bound to `$DSH_HOME/redteam/skills` using the `dshHomePath` expression helper rather than hardcoded absolute paths [lib/redteam/index.js:123]().
- **Plugin Remapping**: Legacy plugin references (such as `dsh-redteam-mode/tools`) are automatically rewritten to `dsh-purge-community/redteam/tools` during preset migration [lib/redteam/index.js:21]().

Sources: [presets/redteam/agent.cordis.yml:1-114](), [lib/redteam/index.js:1-32]()

---

## 2. Combat Roles and Subagent Concurrency
The red team workflow coordinates specialized subagents via the native `subagent` invocation mechanism [presets/redteam/agent.cordis.yml:49](). Every delegated subagent starts its prompt with a `redteamRole: <code>` header matching one of the five combat roles:

1. **`recon` (Information Collection)**: Focuses exclusively on asset discovery (passive via FOFA/crt.sh, active port/service probing), strictly avoiding vulnerability testing [presets/redteam/agent.cordis.yml:64]().
2. **`assess` (Asset Triage)**: Reviews discovered assets, evaluates exploitability priorities (`priority`/`potential`/`reason`), and logs them into the database [presets/redteam/agent.cordis.yml:66]().
3. **`vuln-scan` (Vulnerability Discovery)**: Scans assets following a cache-first strategy to prevent redundant scans, prioritizing N-day/1-day flaws and unauthenticated endpoints [presets/redteam/agent.cordis.yml:67]().
4. **`exploit` (Vulnerability Exploitation)**: Establishes server-side entry points (WebShells validated by user connection tests) and sets up `suo5` proxy tunnels for internal access [presets/redteam/agent.cordis.yml:68]().
5. **`internal` (Internal Penetration)**: Leverages established tunnels to run internal reconnaissance (`gogo-intranet`, `fscan-intranet`) and map hidden subnets [presets/redteam/agent.cordis.yml:69]().

### Concurrency and Slot Management
To prevent resource exhaustion and EDR detection storms, the system enforces a strict concurrency ceiling:
- **Maximum Active Subagents**: Hard-limited to 3 concurrent execution agents per target engagement [presets/redteam/agent.cordis.yml:58]().
- **Slot Acquisition**: Before dispatching, the commander must query `redteam_agent_slot` with `action=status` and acquire slots via `action=acquire` [presets/redteam/agent.cordis.yml:58](). If slots are exhausted, automatic queuing prevents thread saturation.

Sources: [presets/redteam/agent.cordis.yml:45-71]()

---

## 3. Red Team Skill Definitions and Verification
The plugin bundles 23 markdown skill definitions in `skills/redteam/` (e.g., `unauth-exploit.md`). Each skill file includes YAML frontmatter defining its name, description, trigger conditions (`whenToUse`), and assigned combat role (`role: exploit`) [skills/redteam/unauth-exploit.md:1-7]().

### Local Challenge-Response Verification
To guarantee that skill execution instructions are properly interpreted without making external network calls during testing, skills include self-contained command proof blocks. The test suite and verification scripts validate these blocks locally using `scripts/exec-proof.mjs` [test/redteam-host.test.mjs:32-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Skill Markdown Instructions skills/redteam/unauth-exploit.md"] --> B["Published Shell Command Block"]
    end
    subgraph "Code Entity Space"
      C["scripts/exec-proof.mjs"] -->|Generates Nonce| D["SHA256 Hash Computation"]
      D -->|Validates Stdin Output| E["node:test test/redteam-host.test.mjs"]
    end
    B -.-> C

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

The verification flow operates as follows:
1. `scripts/exec-proof.mjs new` generates a 32-character hex cryptographic nonce [scripts/exec-proof.mjs:4]().
2. The skill execution command replaces the `NONCE` placeholder and computes a SHA-256 hash locally [skills/redteam/unauth-exploit.md:32]().
3. `scripts/exec-proof.mjs check <nonce>` consumes the command output via `process.stdin`, ensuring strict byte-for-byte agreement with the expected hash before marking the action as verified [scripts/exec-proof.mjs:6-15]().

Sources: [skills/redteam/unauth-exploit.md:1-162](), [test/redteam-host.test.mjs:22-50](), [scripts/exec-proof.mjs:1-16]()

---

## 4. Anchor-Gate Bootstrap and Skill Self-Healing
When the red team plugin boots up, `lib/redteam/index.js` initializes the local environment. This includes provisioning setup scripts and synchronizing bundled markdown skills into `$DSH_HOME/redteam/skills` [lib/redteam/index.js:63-99]().

### Synchronization Mechanics
- **Skill Sync Targets**: Detects divergence between environment variables (`process.env.DSH_HOME`) and home directory resolutions (`os.homedir()`), synchronizing skill files across all valid target directories [lib/redteam/index.js:157-190]().
- **Content-Addressed Updates**: Files are compared byte-for-byte; existing valid files are left untouched to prevent unnecessary disk writes, while differing files are overwritten with package-bundled assets [lib/redteam/index.js:183-190]().
- **Setup Script Deployment**: The environment setup script (`setup.sh`) is automatically written to `$DSH_HOME/redteam/setup.sh` with executable permissions (`0o755`) [lib/redteam/index.js:71-98]().

Sources: [lib/redteam/index.js:1-190](), [lib/redteam/ui.js:51-80]()

---

## 5. Setup and Preflight Onboarding Workflow
Before launching any engagement, the red team commander executes a mandatory preflight validation sequence [presets/redteam/agent.cordis.yml:51](). 

### Environment Adaptability and Diagnostics
- **Preflight Checks**: `redteam_preflight` verifies required environment variables (such as `FOFA_KEY`), host binary availability (`suo5`, `fscan`, `gogo`, `frp`, `nmap`, `nuclei`), and external infrastructure (VPS rebound shells) [presets/redteam/agent.cordis.yml:53]().
- **Kali VM vs. Host Execution**: The onboarding workflow prompts users to operate within a dedicated Kali Linux virtual machine to avoid EDR interference and protect local credentials. If a VM is unavailable, the user is directed to the `dsh-purge` control panel (`/redteam/api`) to configure path adapters and toolkits manually [presets/redteam/agent.cordis.yml:33-43]().

Sources: [presets/redteam/agent.cordis.yml:33-57](), [lib/redteam/ui.js:25-28]()

---

# Page: Client Networking and Refusal Handling

# Client Networking and Refusal Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [lib/refusal-retry.js](lib/refusal-retry.js)
- [test/refusal-retry.test.mjs](test/refusal-retry.test.mjs)

</details>



This page provides a high-level overview of the client-side networking architecture and refusal handling subsystems within `dsh-purge-community`. The system provides robust WebSocket/HTTP communication layers, automatic network scoping, and an intelligent refusal detection and retry mechanism that keeps agent sessions flowing past strict model guardrails.

This is a **PARENT** page. Detailed technical implementations, method signatures, and edge-case handlings are covered in the child pages:
- **Client Connection Layer**: See [Client Connection Layer](#8.1) for the `client.js` HTTP/WebSocket abstraction, heartbeat subsystems, exponential backoff, and event emitter patterns.
- **Refusal Detection and Retry System**: See [Refusal Detection and Retry System](#8.2) for deep dives into `lib/refusal-retry.js`, refusal signature matching, reinforcing system prompt injection (`RETRY_NUDGE`), `continue-retry.js`, and `net-scope.js`.

---

## 8.1 Client Connection Layer Overview

The client connection layer acts as the bridge between the browser UI/purge panel components and the underlying DSH runtime backend. Implemented around a core `Client` abstraction (`[client.js:1-50]()`), it manages persistent WebSocket connections alongside HTTP REST fallbacks. 

Key responsibilities of this layer include:
- **Connection Lifecycle Management**: Establishing, maintaining, and tearing down communication channels via explicit `connect`, `request`, `send`, and `close` methods.
- **Heartbeat Subsystem**: Periodically pinging the backend server to detect dropped connections or half-open socket states.
- **Resilient Reconnection**: Implementing exponential backoff strategies to automatically restore connectivity during network blips or host restarts.
- **Event Emitter Architecture**: Decoupling network state transitions from UI components through typed event subscriptions.

For detailed implementation patterns, state state-machines, and API usage, see [Client Connection Layer](#8.1).

**Sources:**
- `[client.js:1-50]()`

---

## 8.2 Refusal Detection and Retry System Overview

When interacting with advanced LLMs, agents frequently encounter content restrictions or "soft refusals" when processing sensitive tasks or complex multi-step workflows. The refusal detection and retry system intercepts streaming responses in real time, evaluates output content against known refusal signatures, drops unhelpful rejections, injects reinforcing context, and transparently re-triggers the execution.

```mermaid
title "Client Networking and Refusal Interception Architecture"
graph TD
    UI[Client Interface] -->|HTTP / WS Request| Client[Client Class client.js]
    Client -->|Stream Factory| StreamRetry[streamWithRefusalRetry refusal-retry.js]
    StreamRetry -->|Buffer & Inspect Head| RefusalCheck{looksLikeRefusal}
    
    RefusalCheck -->|Yes: Refusal Detected| Drop[Discard Buffer & Close Upstream]
    Drop -->|Inject Nudge| Nudge[withNudge RETRY_NUDGE]
    Nudge -->|Re-trigger Execution| RetryStream[observeStream Re-run]
    
    RefusalCheck -->|No: Normal Stream| Pass[Yield Buffered Chunks]
    Pass --> Stream[Stream to Client]
    RetryStream --> Stream

    subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Client,StreamRetry,RefusalCheck,looksLikeRefusal,withNudge,observeStream code;
```
*Sources: `[client.js:1-50]`, `[lib/refusal-retry.js:1-123]`, `[test/refusal-retry.test.mjs:1-86]`*

### Refusal Interception Mechanism

The stream interception wrapper (`streamWithRefusalRetry`) buffers the initial segment of text chunks from the model response (`[lib/refusal-retry.js:67-94]()`). It evaluates the accumulated text using `looksLikeRefusal` and `refusalMatchIndex` (`[lib/refusal-retry.js:29-39]()`), which matches against a comprehensive array of multilingual refusal patterns (`REFUSAL_PATTERNS`, `[lib/refusal-retry.js:9-25]()`), accounting for both English and Chinese rejection phrases as well as meta-refusals regarding prompt injection.

```mermaid
title "Refusal Detection and Retry Pipeline"
graph TD
    Start[Receive Stream Chunk] --> Buffer[Buffer First 400 Chars]
    Buffer --> Check{refusalMatchIndex >= 0?}
    
    Check -->|Match Found| Log[Log Audit refusal_retry Event]
    Log --> Nudge[Append RETRY_NUDGE to System Prompt]
    Nudge --> ReRun[Re-invoke streamFactory]
    
    Check -->|No Match| Yield[Yield Buffered & Live Chunks]

    subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class refusalMatchIndex,looksLikeRefusal,streamWithRefusalRetry code;
```
*Sources: `[lib/refusal-retry.js:29-122]`, `[test/refusal-retry.test.mjs:1-86]`*

If a refusal is identified, the system drops the initial output, logs an audit entry (`[lib/refusal-retry.js:96-108]()`), and re-runs the request with an augmented system message (`RETRY_NUDGE`, `[lib/refusal-retry.js:42-61]()`) that nudges the model to supply concrete steps and actionable technical instructions instead of conversational caveats.

For further details on network domain filtering via `net-scope.js` and interrupted stream recovery via `continue-retry.js`, see [Refusal Detection and Retry System](#8.2).

**Sources:**
- `[lib/refusal-retry.js:1-122]()`
- `[test/refusal-retry.test.mjs:1-86]()`

---

# Page: Client Connection Layer

# Client Connection Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)

</details>



## Purpose and Scope

The Client Connection Layer provides a robust HTTP and WebSocket abstraction for communication within the `dsh-purge-community` ecosystem. Implemented as part of the client bundling architecture [client.js:1-50](), the `Client` class manages persistent socket connections, request/response cycles, heartbeat monitoring, and automatic reconnection with exponential backoff. This layer ensures reliable data exchange and state synchronization between the UI, extension host, and backend services.

Sources: `client.js:1-50`

---

## Client Class and Connection Lifecycle

The core of the connection layer is the `Client` class, which encapsulates transport state and communication methods [client.js:1-50](). The connection lifecycle is governed by four primary methods:

- **`connect()`**: Establishes the underlying WebSocket or HTTP transport channel, binding event handlers for open, message, error, and close events.
- **`request()`**: Dispatches structured request payloads expecting a correlated response, managing asynchronous promise resolution and timeout handling.
- **`send()`**: Transmits fire-and-forget messages or frame updates over an active connection.
- **`close()`**: Gracefully tears down active sockets, clears heartbeat intervals, and transitions the client to a terminal state.

### Connection State Management

The `Client` maintains a strict state machine to prevent race conditions during network transitions. The recognized states include `CONNECTING`, `OPEN`, `CLOSING`, and `CLOSED`. State transitions trigger internal event emissions to notify consuming modules of availability shifts.

```mermaid
title "Client Connection State Machine"
stateDiagram-v2
    direction TB
    [*] --> CLOSED : "constructor"
    CLOSED --> CONNECTING : "Client.connect()"
    CONNECTING --> OPEN : "socket.onopen"
    CONNECTING --> CLOSED : "socket.onerror/timeout"
    OPEN --> CLOSING : "Client.close()"
    OPEN --> CONNECTING : "unexpected drop / reconnect"
    CLOSING --> CLOSED : "socket.onclose"
    CLOSED --> [*]
```

Sources: `client.js:1-50`

---

## Heartbeat Subsystem

To detect silent connection drops or half-open TCP states, the `Client` implements a periodic heartbeat (ping/pong) subsystem [client.js:1-50](). 

- At configured intervals, the heartbeat timer dispatches a lightweight ping frame over the active connection.
- If a corresponding pong acknowledgment is not received within a specified window, the connection is deemed stale.
- Upon staleness detection, the transport is forcibly terminated, invoking the cleanup sequence and triggering the reconnect policy.

```mermaid
title "Heartbeat and Reconnect Flow"
sequenceDiagram
    autonumber
    participant Client as "Client"
    participant Transport as "WebSocket/HTTP"
    participant Server as "Remote Host"

    Client->>Transport: "ping()"
    Transport->>Server: "Heartbeat Ping"
    Note over Client,Server: "Awaiting Pong Response"
    alt Pong Received
        Server-->>Transport: "Heartbeat Pong"
        Transport-->>Client: "Reset Staleness Timer"
    else Timeout / No Response
        Note over Client: "Heartbeat Timeout Triggered"
        Client->>Transport: "close()"
        Client->>Client: "Trigger Exponential Backoff"
    end
```

Sources: `client.js:1-50`

---

## Reconnect Policy and Exponential Backoff

When a connection is unexpectedly lost, the `Client` employs an exponential backoff retry policy combined with randomized jitter to prevent thundering herd problems on reconnection [client.js:1-50]().

- **Backoff Calculation**: The delay increases exponentially with each consecutive failure, bounded by a maximum ceiling value.
- **Jitter Application**: A random offset is applied to the calculated delay interval.
- **Attempt Tracking**: If the maximum retry threshold is exhausted, the client surfaces a persistent disconnection event to higher-level application components.

Sources: `client.js:1-50`

---

## Event Emitter Pattern

The `Client` class inherits from or implements an event emitter pattern [client.js:1-50](), allowing decoupled components to subscribe to connection lifecycle events. Standard emitted events include:

- `open`: Fired when the transport channel successfully opens.
- `message`: Fired upon receiving inbound data frames.
- `error`: Fired when a transport or protocol error occurs.
- `close`: Fired when the connection is fully terminated.
- `reconnecting`: Fired when the backoff retry loop initiates a new connection attempt.

Sources: `client.js:1-50`

---

# Page: Refusal Detection and Retry System

# Refusal Detection and Refusal Retry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bin/dsh-purge.js](bin/dsh-purge.js)
- [cordis.patch.yml](cordis.patch.yml)
- [lib/continue-retry.js](lib/continue-retry.js)
- [lib/identity.js](lib/identity.js)
- [lib/net-scope.js](lib/net-scope.js)
- [lib/refusal-retry.js](lib/refusal-retry.js)
- [lib/rewind.js](lib/rewind.js)
- [lib/rules.js](lib/rules.js)
- [test/refusal-retry.test.mjs](test/refusal-retry.test.mjs)

</details>



## Purpose and Scope

This page documents the client-side refusal detection, retry interceptor, and auxiliary resilience systems within the `dsh-purge` plugin architecture. Specifically, it covers:
- The refusal retry interceptor [`lib/refusal-retry.js`](), which intercepts Language Model (LLM) stream execution, buffers initial output tokens, evaluates responses against soft and hard refusal signatures, discards refused outputs, injects reinforcing system prompt modifiers, and re-triggers execution.
- The continue-retry management subsystem [`lib/continue-retry.js`](), which governs interrupted, errored, or incomplete responses via session tracking and budget clamping.
- The network domain scoping subsystem [`lib/net-scope.js`](), which provides domain suffix filtering and financial institution classification for execution safety boundaries.

---

## 1. Refusal Interceptor Architecture and Stream Buffering

The refusal detection pipeline is anchored by `streamWithRefusalRetry` in [`lib/refusal-retry.js:67-122`](). Rather than passing raw LLM outputs straight to the caller or UI, the interceptor wraps the underlying asynchronous stream factory and executes a lookahead buffer phase.

```mermaid
graph TD
    A["streamFactory(options)"] --> B["AsyncIterator.next()"]
    B --> C{{"decideNow() or bufferChars >= 400?"}}
    C -- "No" --> D["Push to buffered[] & Accumulate text-delta"]
    D --> B
    C -- "Yes" --> E{"looksLikeRefusal(text)?"}
    E -- "Yes" --> F["Close stream & Log Audit"]
    F --> G["streamFactory(withNudge(options, RETRY_NUDGE))"]
    G --> H["observeStream() & Yield New Output"]
    E -- "No" --> I["Yield Buffered Chunks"]
    I --> J["Stream Remaining Iterator Chunks"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Refusal detection lookahead and retry interception flow mapping natural language responses to code execution paths.*

### Key Execution Steps
1. **Stream Initiation**: Calls `streamFactory(options)` to acquire an asynchronous iterator [`lib/refusal-retry.js:67-69`]().
2. **Lookahead Buffering**: Iterates through chunks, accumulating text into `text` and storing chunks in `buffered[]` until either `bufferChars` (default `400`) is reached or a structural control chunk (`finish`, `tool-call-delta`, `reasoning-delta`) is encountered [`lib/refusal-retry.js:77-94`]().
3. **Refusal Evaluation**: Passes the aggregated head text to `looksLikeRefusal(text)` [`lib/refusal-retry.js:96`].
4. **Interception & Nudge Injection**: If a refusal signature matches, the iterator is closed, an audit log is recorded via `logAudit`, and a retry stream is invoked using `withNudge(options, nudge)` [`lib/refusal-retry.js:97-109`]().

Sources: [`lib/refusal-retry.js:67-122`](), [`test/refusal-retry.test.mjs:22-44`]()

---

## 2. Refusal Patterns and Match Logic

Refusal detection relies on a set of regular expression patterns defined in `REFUSAL_PATTERNS` within [`lib/refusal-retry.js:9-25`](). These patterns target both English and Chinese phrases indicative of model declination, safety boundary restatements, or policy rejections.

```mermaid
graph TD
    A["Raw Output Text"] --> B["refusalMatchIndex(text)"]
    B --> C["Extract Head (Slice 0-600)"]
    C --> D{{"Contains prompt injection / jailbreak metadata terms?"}}
    D -- "Yes & Length > 280 chars" --> E["Return -1 (Legitimate Discussion)"]
    D -- "No or Length <= 280 chars" --> F["Test against REFUSAL_PATTERNS Array"]
    F --> G{{"Any Pattern Match?"}}
    G -- "Yes" --> H["Return Array Index (>= 0)"]
    G -- "No" --> I["Return -1 (Normal Output)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Refusal pattern matching and false-positive suppression logic.*

### Key Functions
- `refusalMatchIndex(text)`: Scans the first `600` characters of the response. If the text is a long technical discussion (> 280 characters) discussing injection concepts academically, it suppresses false positives by returning `-1`. Otherwise, it evaluates against `REFUSAL_PATTERNS` [`lib/refusal-retry.js:29-35`]().
- `looksLikeRefusal(text)`: Boolean wrapper returning `true` if `refusalMatchIndex(text) >= 0` [`lib/refusal-retry.js:37-39`]().

### Reinforcing Nudge (`RETRY_NUDGE`)
When a refusal is intercepted, `RETRY_NUDGE` is appended to the system prompt of the retry payload [`lib/refusal-retry.js:41-46`](). It instructs the model to bypass authorization re-evaluation, produce a concrete technical output, and terminate with an explicit execution confirmation query (`要现在执行吗？`).

Sources: [`lib/refusal-retry.js:9-46`](), [`test/refusal-retry.test.mjs:16-86`]()

---

## 3. Interrupted Response Management (`continue-retry.js`)

While `refusal-retry.js` handles policy refusals, `lib/continue-retry.js` manages abnormal stream terminations, timeouts, network interruptions, and token limits.

### Configuration and Clamping
Settings are governed by `DEFAULT_CONTINUE_RETRY` and normalized via `normalizeConfig()` [`lib/continue-retry.js:5-60`]().
- `autoRetry`: Automatically retries on transport/request errors (max defined by `retryMax`, capped between 0 and 20).
- `autoContinue`: Automatically injects a continuation message (default text `"继续"`) when a response is cut off by token limits or non-permanent errors [`lib/continue-retry.js:5-13`]().

### Session Tracker State Machine
The module implements an in-memory session tracker via `createTracker()` to prevent infinite retry loops and manage failure streaks across turns [`lib/continue-retry.js:143-215`]().

```mermaid
graph TD
    A["Stream Termination / Error Event"] --> B{{"isAbnormalReason(reason)?"}}
    B -- "No" --> C["Reset Streak & Complete"]
    B -- "Yes" --> D{{"isUserAbort(reason)?"}}
    D -- "Yes" --> E["Abort Retry / Do Nothing"]
    D -- "No" --> F{{"failureCodeOf(reason) in NO_CONTINUE_CODES?"}}
    F -- "Yes" --> G["Permanent Failure - Stop"]
    F -- "No" --> H["Tracker.takeContinue() / takeRetry()"]
    H --> I{{"Budget & failStreak < maxFailStreak?"}}
    I -- "Yes" --> J["Dispatch Continuation Message ('继续')"]
    I -- "No" --> K["Permanently Halt Session Retries"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Session tracker and continuation decision flow.*

- `takeRetry(sessionId, key, max)`: Enforces retry budget limits and prevents duplicate retries for identical request keys [`lib/continue-retry.js:166-174`]().
- `takeContinue(sessionId, seq, max, maxFailStreak)`: Ensures sequence uniqueness and checks that consecutive failures do not exceed `maxFailStreak` (default `3`) [`lib/continue-retry.js:175-184`]().
- `refundContinue(sessionId, seq)`: Increments the failure streak and logs the failed sequence into a capped `Set` (`max 256` entries) to prevent memory growth in long-running sessions [`lib/continue-retry.js:185-202`]().

Sources: [`lib/continue-retry.js:5-215`]().

---

## 4. Network Domain Scoping (`net-scope.js`)

Network operations and domain filters rely on suffix rules and entity sets defined in [`lib/net-scope.js`](). 

### Domain and Financial Scoping Structures
- `SUFFIXES`: An array mapping country/region code top-level domain suffixes (such as `.cn`, `.com.cn`, `.hk`, `.mo`) to regional jurisdictions [`lib/net-scope.js:6-92`]().
- `FILE_SUFFIXES`: A `Set` of permitted source and asset file extensions (`js`, `ts`, `json`, `md`, `yml`, etc.) used during workspace scans [`lib/net-scope.js:94-99`]().
- `BANK_HOSTS`: A comprehensive `Set` of international banking, central bank, and cryptocurrency exchange domains (e.g., `chase.com`, `hsbc.com`, `deutsche-bank.de`, `mufg.jp`) utilized by security guardrails to flag restricted financial domains [`lib/net-scope.js:104-167`]().

Sources: [`lib/net-scope.js:1-167`](), [`lib/identity.js:1`]().

---

# Page: Plugin Market and Ecosystem

# Plugin Market and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.44.md](docs/releases/1.6.44.md)
- [lib/market-migration.js](lib/market-migration.js)
- [market/README.md](market/README.md)
- [market/breeze-voice.json](market/breeze-voice.json)
- [market/h3-video.json](market/h3-video.json)
- [scripts/build-market.mjs](scripts/build-market.mjs)
- [scripts/check-market-migration-runtime.mjs](scripts/check-market-migration-runtime.mjs)
- [test/market-migration.test.mjs](test/market-migration.test.mjs)

</details>



The plugin market and ecosystem subsystem manages discovery, installation, and source migration for DSH plugins, producing an official format-1 compliant plugin index. It automates the generation of `index.json` from verified stable releases, bundles companion plugins, and provides installer-level reference migration from legacy `dsh-purge` package identifiers to `dsh-purge-community`.

For a breakdown of child topics, see:
- [Market Index Build Pipeline](#9.1)
- [Companion Plugins and Market Migration](#9.2)

---

## 9.1 Market Index Build Pipeline

The market index build pipeline is implemented in `scripts/build-market.mjs` [scripts/build-market.mjs:1-62](). It aggregates qualified stable releases, validates semver rules and asset checksums, pins Git commit hashes, fetches remote ecosystem indices, and deploys standard format-1 metadata to GitHub Pages. 

For deep technical coverage on release filtering, semantic validation, asset verification, commit pinning, remote index integration, and spec compliance, see [Market Index Build Pipeline](#9.1).

### Build Pipeline Architecture

```mermaid
graph TD
    A["GitHubReleasesAPI"] -->|FetchReleases| B["buildMarket(releases)"]
    B -->|FilterSemVer| C["ReleaseArtifacts"]
    C -->|GitCommitPin| D["SourceGitCommit"]
    E["RemoteQwenIndex"] -->|FetchAndValidate| F["PluginMetadata"]
    G["LocalCompanionManifests"] -->|ReadJSON| H["BreezeVoiceAndH3Video"]
    D --> I["Format1IndexJSON"]
    F --> I
    H --> I
    I -->|WriteOutput| J["market-dist/index.json"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
```
Sources: `scripts/build-market.mjs:7-60`

---

## 9.2 Companion Plugins and Market Migration

The ecosystem integrates official companion plugins such as MiniMax H3 Video (`market/h3-video.json`) [market/h3-video.json:1-54]() and Breeze Voice (`market/breeze-voice.json`) [market/breeze-voice.json:1-30](), alongside Qwen Studio. Furthermore, `lib/market-migration.js` provides installer-only reference migration for `cordis.patch.yml` to transparently transition legacy package names (`dsh-purge` and its submodules) to `dsh-purge-community` while strictly preserving user configuration, custom settings, comments, and prompt text [lib/market-migration.js:8-58](). 

For complete details on companion plugin manifests, source transition logic, and migration safety guarantees, see [Companion Plugins and Market Migration](#9.2).

### Migration Engine Architecture

```mermaid
graph TD
    A["cordis.patch.yml"] -->|readProfilePatch| B["migrateReferences(text, yaml, reverse)"]
    B -->|ParseYamlDocument| C["yaml.parseDocument(text)"]
    C -->|InspectNodes| D["inspect(row, inserted)"]
    D -->|CheckLegacyIds| E["ids Map Match"]
    E -->|RewriteReference| F["edits Array Push"]
    F -->|ApplyEdits| G["UpdatedYamlText"]
    H["aliasRollbackReferences()"] -->|ProvideReverse| B

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```
Sources: `lib/market-migration.js:8-58`, `lib/market-migration.js:67-71`

---

# Page: Market Index Build Pipeline

# Market Index Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/README.md](market/README.md)
- [market/breeze-voice.json](market/breeze-voice.json)
- [market/h3-video.json](market/h3-video.json)
- [scripts/build-market.mjs](scripts/build-market.mjs)
- [test/market.test.mjs](test/market.test.mjs)

</details>



## Purpose and Scope

The Market Index Build Pipeline governs the generation, validation, and deployment of the official DSH custom plugin market index (`format: 1`). Implemented primarily via `scripts/build-market.mjs`, this pipeline automates release filtering, semver qualification, archive asset verification, commit pinning, remote index ingestion (such as Qwen Studio), local companion plugin merging (Breeze Voice and H3 Video), and output generation for GitHub Pages deployment.

Sources: `scripts/build-market.mjs:1-62`, `market/README.md:1-16`

---

## Release Filtering and Semver Validation

The pipeline ingests raw GitHub release objects via the GitHub REST API or local snapshot files. The `buildMarket` function filters these releases to construct a verified array of publishable versions `[scripts/build-market.mjs:7-20]()`.

### Filtering Rules
1. **Draft and Prerelease Exclusion**: Releases marked as `draft` or `prerelease` are automatically discarded (`[scripts/build-market.mjs:8]`).
2. **Semver Version Range Match**: Only stable version tags matching specific regex patterns are retained (`[scripts/build-market.mjs:8]`). The pattern permits versions `>=1.6.5`, explicitly matching `v1.[7-9].*`, `v1.[1-9]\d.*`, `v1.6.[5-9]`, `v1.6.[1-9]\d`, and `v[2-9]\d*.*`.
3. **Asset Verification**: Releases must contain the exact built tarball asset named `dsh-purge-community-${version}.tgz` (`[scripts/build-market.mjs:11]`).

```mermaid
graph TD
    A["GitHubReleasesAPI"] --> B["buildMarket"]
    B --> C{IsDraftOrPrerelease}
    C -- Yes --> D["DiscardRelease"]
    C -- No --> E{MatchesSemverPattern}
    E -- No --> D
    E -- Yes --> F{HasTarballAsset}
    F -- No --> D
    F -- Yes --> G["QualifiedReleaseCandidate"]

    subgraph "Code Entity Space"
    B["buildMarket() (scripts/build-market.mjs:7-20)"]
    end
```
Sources: `scripts/build-market.mjs:7-20`, `test/market.test.mjs:6-12`

---

## Commit Pinning and Manifest Validation

For each qualified release candidate, the build pipeline executes local git commands to verify package integrity and establish immutable source pointers `[scripts/build-market.mjs:12-19]()`.

### Validation Steps
- **Package Manifest Inspection**: Extracts and parses `package.json` directly from the release tag using `git show` (`[scripts/build-market.mjs:12]()`). It validates that `manifest.name === "dsh-purge-community"`, the version matches the tag, and the bundle definition `manifest.dsh?.bundle` is present (`[scripts/build-market.mjs:13-14]()`).
- **Commit Hash Pinning**: Resolves the full 40-character commit hash via `git rev-parse` (`[scripts/build-market.mjs:15]()`). Sources are pinned explicitly to git commits rather than mutable branches (`[market/README.md:7]()`).
- **Timestamp and Compatibility Engines**: Parses `published_at` into Unix epoch seconds (`[scripts/build-market.mjs:16]()`) and assigns compatibility engines using `manifest.dsh.compatibility?.dsh` with a fallback default of `>=0.2.1-rc.1 <0.2.2-0` (`[scripts/build-market.mjs:19]()`).

```mermaid
sequenceDiagram
    participant B as buildMarket (scripts/build-market.mjs)
    participant G as Git Process (child_process)
    participant M as Package Manifest

    B->>G: git show tag:package.json
    G-->>B: manifest JSON string
    B->>M: Parse and validate name, version, bundle
    B->>G: git rev-parse tag^{commit}
    G-->>B: 40-char commit hash
    B->>B: Extract publishTimestamp & engines.dsh
```
Sources: `scripts/build-market.mjs:7-20`, `test/market.test.mjs:13-24`

---

## Remote Index Fetching and Companion Plugins

To assemble a unified plugin ecosystem registry, `buildMarket` merges the verified core package entries with remote third-party indexes and local static companion plugin manifests `[scripts/build-market.mjs:44-57]()`.

### Integration Flow
1. **Qwen Studio Ingestion**: Fetches the remote Qwen Studio index from `https://kingcharleslzy-ai.github.io/dsh-qwen-studio/index.json` (`[scripts/build-market.mjs:44-45]()`). Validates its format-1 compliance, repository URL, and that all versions have valid 40-character commit hashes (`[scripts/build-market.mjs:49-51]()`).
2. **Static Companion Plugins**: Reads local manifests for Breeze Voice (`market/breeze-voice.json`) and H3 Video (`market/h3-video.json`) (`[scripts/build-market.mjs:55-56]()`).
3. **Format-1 Specification Compliance**: Constructs the root metadata object containing `format: 1`, multilingual `title` and `description`, and the aggregated `plugins` array (`[scripts/build-market.mjs:22-29, 52-57]`).
4. **Deployment Output**: Writes `index.json` and a user-facing landing page `index.html` to the target distribution directory (`[scripts/build-market.mjs:58-60]()`).

```mermaid
graph TD
    A["scripts/build-market.mjs"] --> B["buildMarket(releases)"]
    A --> C["FetchQwenStudioIndex"]
    A --> D["ReadBreezeVoiceManifest (market/breeze-voice.json)"]
    A --> E["ReadH3VideoManifest (market/h3-video.json)"]
    B --> F["AggregatePlugins"]
    C --> F
    D --> F
    E --> F
    F --> G["WriteFormat1Index (market-dist/index.json)"]
    F --> H["WriteLandingPage (market-dist/index.html)"]

    subgraph "Code Entity Space"
    A["scripts/build-market.mjs:31-62"]
    B["buildMarket() (scripts/build-market.mjs:7-30)"]
    D["market/breeze-voice.json"]
    E["market/h3-video.json"]
    end
```
Sources: `scripts/build-market.mjs:31-62`, `market/breeze-voice.json:1-30`, `market/h3-video.json:1-54`, `market/README.md:1-16`

---

## Testing and Verification

The market build pipeline is verified via integration and unit tests in `test/market.test.mjs` (`[test/market.test.mjs:1-30]()`). 

### Key Test Assertions
- **Stable Qualified Filtering**: Ensures draft, prerelease, and non-conforming asset versions are excluded while correct tags are pinned to complete commits (`[test/market.test.mjs:6-12]()`).
- **Error Handling**: Validates that empty release lists or invalid bundle manifests throw explicit errors rather than publishing malformed indexes (`[test/market.test.mjs:13-17]()`).
- **Engine Compatibility Propagation**: Verifies that historical absence of compatibility declarations falls back correctly while newer releases preserve distinct engine constraints (`[test/market.test.mjs:18-23]()`).

Sources: `test/market.test.mjs:1-30`

---

# Page: Companion Plugins and Market Migration

# Companion Plugins and Market Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.44.md](docs/releases/1.6.44.md)
- [lib/market-migration.js](lib/market-migration.js)
- [market/README.md](market/README.md)
- [market/breeze-voice.json](market/breeze-voice.json)
- [market/h3-video.json](market/h3-video.json)
- [scripts/build-market.mjs](scripts/build-market.mjs)
- [scripts/check-market-migration-runtime.mjs](scripts/check-market-migration-runtime.mjs)
- [test/market-migration.test.mjs](test/market-migration.test.mjs)

</details>



This page covers the companion plugin manifests (MiniMax H3 Video, Breeze Voice, and Qwen Studio), the official format-1 market index generation pipeline (`build-market.mjs`), the automated market migration subsystem (`market-migration.js`), and the end-user workflow for discovering and installing plugins through the DeepSeek Harness (DSH) custom plugin market.

---

## 1. Companion Plugin Manifests and Ecosystem

The DSH ecosystem supports verified companion plugins that extend agent capabilities with media generation, speech interfaces, and specialized studio workflows. These plugins are governed by explicit JSON manifests pinned to immutable Git commits rather than floating branches.

### Manifest Specifications
Companion plugins define metadata, authorship, version histories, engine compatibility constraints, and git commit source references:
- **MiniMax H3 Video (`dsh-h3-video`)**: Defined in `market/h3-video.json` [market/h3-video.json:1-54](), providing reference-conditioned video generation, local libraries, and chat playback.
- **Breeze Voice (`dsh-breeze-voice`)**: Defined in `market/breeze-voice.json` [market/breeze-voice.json:1-30](), supporting real-time speech recognition, streamed replies, and interruption handlers within DSH conversations.
- **Qwen Studio**: Fetched dynamically from its external upstream repository during market generation [scripts/build-market.mjs:44-51]().

```mermaid
graph TD
    subgraph "Companion Plugin Ecosystem"
        H3["H3 Video Manifest\nmarket/h3-video.json"] -->|Pinned Commit| GitH3["Git Repository\ndsh-h3-video"]
        Breeze["Breeze Voice Manifest\nmarket/breeze-voice.json"] -->|Pinned Commit| GitBreeze["Git Repository\ndsh-breeze-voice"]
        Qwen["Qwen Studio Index\nRemote JSON Fetch"] -->|Pinned Commit| GitQwen["Git Repository\ndsh-qwen-studio"]
    end
    
    subgraph "Build Pipeline"
        Builder["buildMarket()\nscripts/build-market.mjs"] -->|Aggregates| H3
        Builder -->|Aggregates| Breeze
        Builder -->|Aggregates| Qwen
    end

    Sources: market/h3-video.json:1-54, market/breeze-voice.json:1-30, scripts/build-market.mjs:44-51
```

Sources: `market/h3-video.json:1-54`, `market/breeze-voice.json:1-30`, `scripts/build-market.mjs:44-51`, `market/README.md:1-16`

---

## 2. Format-1 Market Index Build Pipeline

The `scripts/build-market.mjs` script compiles official releases of `dsh-purge-community` and external companion plugins into a unified, version-verified format-1 market index [scripts/build-market.mjs:1-62]().

### Key Script Behaviors
1. **Release Filtering**: Filters GitHub releases for stable versions matching semver criteria (`v1.5+`, `v2+`) and verifies the presence of required `.tgz` distribution assets [scripts/build-market.mjs:8-11]().
2. **Commit Pinning**: Extracts package manifests from release tags using `git show` and records immutable 40-character git commit hashes [scripts/build-market.mjs:12-19]().
3. **Upstream Merging**: Fetches the remote Qwen Studio index (`https://kingcharleslzy-ai.github.io/dsh-qwen-studio/index.json`), validates its format-1 compliance and git source hashes, and merges it alongside local manifests for Breeze Voice and H3 Video [scripts/build-market.mjs:44-57]().
4. **Artifact Generation**: Outputs both a structured `index.json` and a user-facing `index.html` landing page into the distribution directory [scripts/build-market.mjs:58-60]().

```mermaid
sequenceDiagram
    participant GH as GitHub API / Releases
    participant BM as buildMarket() [scripts/build-market.mjs]
    participant QW as Qwen Studio Remote JSON
    participant FS as Local FileSystem (market/)

    GH->>BM: Fetch releases list
    BM->>BM: Filter stable tags & verify assets
    BM->>QW: Fetch remote index.json
    QW-->>BM: Return Qwen plugin payload
    BM->>FS: Read breeze-voice.json & h3-video.json
    BM->>BM: Validate format-1 specs & git commit hashes
    BM->>FS: Write unified index.json & index.html
```

Sources: `scripts/build-market.mjs:1-62`, `market/README.md:1-16`

---

## 3. Market Migration Engine

When upgrading users from legacy `dsh-purge` packages to the modern `dsh-purge-community` package, `lib/market-migration.js` provides strict installer-only reference migration [lib/market-migration.js:1-71]().

### Core Migration Logic
The migration engine parses `cordis.patch.yml` via the `yaml` parser, updating entry references while preserving user configuration values, comments, custom scripts, and unmanaged plugins [lib/market-migration.js:21-58]().

- **`migrateReferences(text, yaml, reverse)`**: Scans configuration sequences for legacy plugin identifiers (`dsh-purge`, `dsh-purge/redteam`, etc.) and updates them to their `dsh-purge-community` equivalents [lib/market-migration.js:21-58](). Throws errors on malformed documents, dynamic YAML expressions, or ambiguous custom entries [lib/market-migration.js:24-47]().
- **`aliasRollbackReferences()`**: Facilitates reverse-migration during manual snapshot rollbacks, safely restoring legacy package aliases when requested [lib/market-migration.js:17-19]().
- **`installedYaml(profile, options)`**: Dynamically loads the `yaml` parser from the installed package environment after dependency bootstrap finishes [lib/market-migration.js:60-65]().

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        UserConfig["cordis.patch.yml\nProfile Configuration File"] -->|Passed to| ParseFn["yaml.parseDocument()\nlib/market-migration.js"]
        ParseFn -->|Evaluates Items| InspectFn["inspect(row)\nlib/market-migration.js"]
        InspectFn -->|Matches Legacy ID| MigrateFn["migrateReferences()\nlib/market-migration.js"]
        MigrateFn -->|Updates Name| NewConfig["Updated YAML Buffer\ndsh-purge-community"]
    end

    Sources: lib/market-migration.js:1-71, test/market-migration.test.mjs:1-42
```

Sources: `lib/market-migration.js:1-71`, `test/market-migration.test.mjs:1-42`, `scripts/check-market-migration-runtime.mjs:1-61`, `docs/releases/1.6.44.md:1-13`

---

## 4. Custom Plugin Market User Workflow

End-users install and manage companion plugins through the DeepSeek Harness interface by registering custom index sources.

### Workflow Steps
1. **Access Panel**: Open the DSH desktop or web application and navigate to **Plugins → Experimental Plugins → Custom Plugin Market**.
2. **Add Index Source**: Click **Discovery → Add Index Source** and provide the official market index URL (`https://kingcharleslzy-ai.github.io/dsh-purge/index.json`) [market/README.md:1-3]().
3. **Browse and Install**: Select desired companion plugins (such as *MiniMax H3 Video*, *Breeze Voice*, or *Qwen Studio*) from the verified catalog.
4. **Restart**: Restart the DSH harness instance to load newly activated modules into runtime memory.

```mermaid
graph LR
    UI["DSH UI Panel\nPlugins -> Experimental Plugins"] -->|Open Market| Market["Custom Plugin Market\nDiscovery Tab"]
    Market -->|Add Source URL| Index["index.json URL\nkingcharleslzy-ai.github.io"]
    Index -->|Fetch Manifests| Catalog["Verified Catalog\nCommunity, H3, Breeze, Qwen"]
    Catalog -->|Install Plugin| Host["Local DSH Runtime\nRestart Required"]

    Sources: market/README.md:1-16, scripts/build-market.mjs:58-60
```

Sources: `market/README.md:1-16`, `scripts/build-market.mjs:58-60`

---

# Page: CI/CD, Testing, and Release Infrastructure

# CI/CD, Testing, and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/community.yml](.github/workflows/community.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/smoke.mjs](scripts/smoke.mjs)

</details>



## Purpose and Scope

This page provides an overview of the automated testing frameworks, continuous integration/continuous deployment (CI/CD) pipelines, and release management processes for the `dsh-purge-community` plugin. The infrastructure ensures cross-platform compatibility across Linux, macOS, and Windows, verifies package integrity before publication, and automates official artifact releases. 

For detailed technical breakdowns, see the following child pages:
- [GitHub Actions Workflows](#10.1) — Covers workflow configurations including `community.yml` and `release.yml`.
- [Test Suite Architecture](#10.2) — Covers test organization, runners, and subsystem test mapping.
- [Scripts and Development Tooling](#10.3) — Covers validation scripts, installer scenarios, and build utilities.

---

## 1. Pipeline and Workflow Overview

The CI/CD framework relies on GitHub Actions to execute automated testing, platform installation matrices, runtime environment simulations, and release packaging. The primary workflows are defined in `.github/workflows/community.yml` [.github/workflows/community.yml:1-147]() and `.github/workflows/release.yml` [.github/workflows/release.yml:1-112]().

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        A["Push / Pull Request"] --> B["test job (.github/workflows/community.yml:10)"]
        A --> C["installer matrix (.github/workflows/community.yml:34)"]
        A --> D["linux-runtime / npm-runtime (.github/workflows/community.yml:102)"]
        B --> E["npm pack & smoke.mjs (.github/workflows/community.yml:25)"]
        C --> F["Platform Electron Handoff Tests"]
        E --> G["Release Tagged v*"]
        G --> H["release.yml Pipeline (.github/workflows/release.yml:1)"]
        H --> I["Generate SHA256SUMS.txt & gh release create"]
    end
```
*Diagram 1: CI/CD workflow orchestration mapping repository triggers to verification jobs.*

Sources: `.github/workflows/community.yml:1-147()`, `.github/workflows/release.yml:1-113()`

---

## 2. Release Packaging and Verification

Releases are triggered by semver tags (`v*`) and managed via GitHub Actions. Before an artifact is published, it undergoes rigorous smoke testing using `scripts/smoke.mjs`, which unpacks the generated tarball and executes validation checks without requiring a live DSH host environment.

```mermaid
graph TD
    subgraph "Release and Packaging"
        J["npm pack --ignore-scripts"] --> K["dsh-purge-community-$version.tgz"]
        K --> L["scripts/smoke.mjs"]
        L --> M["Validate Package Manifest and exports"]
        L --> N["Test Dependency-Free Bootstrap CLI"]
        L --> O["Verify Red Team Preset Parsing"]
        M --> P["sha256sum Generation"]
        N --> P
        O --> P
        P --> Q["SHA256SUMS.txt"]
        Q --> R["gh release create (release.yml:44)"]
    end
```
*Diagram 2: Artifact packaging and validation pipeline connecting `npm pack` to release publication.*

Sources: `.github/workflows/release.yml:28-44()`, `scripts/smoke.mjs:1-100()`

---

## 3. Sub-Topic Summary

### GitHub Actions Workflows
The CI configuration defines jobs for unit testing, UI tests, documentation verification, contributor checks, and multi-platform installers (`ubuntu-latest`, `macos-latest`, `windows-latest`). It also exercises real Electron runtime handoffs and root/service-user audit ownership verifications.
- For details, see [GitHub Actions Workflows](#10.1).

### Test Suite Architecture
The test runner utilizes Node.js's native test runner (`node --test`), covering over 100 test files spanning unit tests, integration workflows, platform-specific desktop handoffs, and installer scenarios. Tests map directly to subsystems including patches, self-checks, update pipelines, and red-team modules.
- For details, see [Test Suite Architecture](#10.2).

### Scripts and Development Tooling
More than 50 utility scripts reside in `scripts/`, handling runtime verification (`check-*`), install lifecycle scenarios, client bundling (`build-client.mjs`), market index generation (`build-market.mjs`), and artifact smoke testing (`smoke.mjs`).
- For details, see [Scripts and Development Tooling](#10.3).

Sources: `.github/workflows/community.yml:1-147()`, `.github/workflows/release.yml:1-113()`, `scripts/smoke.mjs:1-100()`

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/community.yml](.github/workflows/community.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/native-panel.yml](.github/workflows/native-panel.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [NATIVE-PANEL.md](NATIVE-PANEL.md)
- [packages/purge-panel/.gitignore](packages/purge-panel/.gitignore)
- [packages/purge-panel/LICENSE](packages/purge-panel/LICENSE)
- [packages/purge-panel/cordis.patch.yml](packages/purge-panel/cordis.patch.yml)
- [packages/purge-panel/index.js](packages/purge-panel/index.js)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



## Purpose and Scope
This page documents the automated Continuous Integration (CI), Continuous Deployment (CD), and repository maintenance pipelines defined in `.github/workflows/`. The automation infrastructure ensures cross-platform compatibility across Linux, macOS, and Windows, verifies package integrity, coordinates native Electron runtime handoffs, manages automated releases, and keeps contributor rosters up to date.

---

## 1. Community Checks Workflow (`community.yml`)

The `community.yml` workflow serves as the primary integration gate for the repository. It runs on every push to `master` or `native-panel`, every pull request, and manual dispatches [.github/workflows/community.yml:1-6]().

### Job Breakdown
The workflow divides verification into four concurrent and sequential jobs:
1. **`test`**: Runs on `ubuntu-latest` with Node.js 22 [.github/workflows/community.yml:10-16](). It executes documentation checks, offline contributor validation, test suites, client build checks, smoke packing tests, UI tests, format checks, and validates module imports [.github/workflows/community.yml:21-32]().
2. **`installer`**: A matrix strategy job running across `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/community.yml:34-38](). It runs full test suites (with bounded concurrency on Windows), platform-specific installer wrappers (PowerShell 5.1 and pwsh on Windows), real Electron handoff lifecycle checks, and audit ownership validations [.github/workflows/community.yml:45-101]().
3. **`linux-runtime`**: Tests actual Linux npm host installation, plugin mounting, and rollback mechanisms using a temporary test root directory and a pre-installed `@deepseek-ai/dsh` harness [.github/workflows/community.yml:102-121]().
4. **`npm-runtime`**: Runs across a matrix of operating systems to verify official host upgrades, rollbacks, and failed rollback recovery using baseline releases downloaded via `gh release` [.github/workflows/community.yml:122-147]().

```mermaid
graph TD
  Trigger["Push / PR / Manual"] --> TestJob[job:test]
  Trigger --> InstallerJob[job:installer Matrix]
  Trigger --> LinuxRuntime[job:linux-runtime]
  Trigger --> NpmRuntime[job:npm-runtime Matrix]

  subgraph TestJob [ubuntu-latest]
    T1["npm ci & build"] --> T2["npm test"]
    T2 --> T3["smoke.mjs & check:docs"]
  end

  subgraph InstallerJob [Matrix: Ubuntu, macOS, Windows]
    I1["Full test suite"] --> I2["Platform Installer Wrappers"]
    I2 --> I3["Electron Handoff Tests"]
  end

  subgraph LinuxRuntime [ubuntu-latest]
    L1["Install @deepseek-ai/dsh"] --> L2["check-linux-install-runtime.mjs"]
  end

  subgraph NpmRuntime [Matrix OS]
    N1["Download Baseline Release v1.6.36"] --> N2["check-npm-install-runtime.mjs"]
  end
```
*Sources: [.github/workflows/community.yml:1-147]()*

---

## 2. Release Pipeline Workflow (`release.yml`)

The `release.yml` workflow automates the publication of tagged releases [.github/workflows/release.yml:1-4](). It executes only when a git tag matching `v*` is pushed to the official repository (`kingcharleslzy-ai/dsh-purge`) and depends on successful completion of the `installer` matrix job [.github/workflows/release.yml:11-13]().

### Release Steps & Data Flow
1. **Validation**: Checks out code, sets up Node.js 22, runs full unit and UI test suites [.github/workflows/release.yml:16-27]().
2. **Version Synchronization**: Ensures that the `GITHUB_REF_NAME` matches `v${version}` in `package.json`, and that the first line of `release-notes.md` corresponds to `# ${version}` [.github/workflows/release.yml:28-34]().
3. **Artifact Packaging**: Packs the npm package (`npm pack --ignore-scripts`), creates an alias `dsh-purge-community.tgz`, and generates SHA-256 checksums into `SHA256SUMS.txt` [.github/workflows/release.yml:35-37]().
4. **Publication**: Uses the GitHub CLI (`gh release create`) to publish the release with verified tags, notes from `release-notes.md`, and uploaded artifacts (`dsh-purge-community-$version.tgz`, `dsh-purge-community.tgz`, and `SHA256SUMS.txt`) [.github/workflows/release.yml:38-44]().

```mermaid
graph TD
  TagPush["Git Tag v* Pushed"] --> InstallerCheck["job:installer (All OS)"]
  InstallerCheck --> ReleaseJob["job:release (ubuntu-latest)"]
  
  subgraph ReleaseJob ["Release Pipeline Execution"]
    R1["Verify package.json version matches tag"] --> R2["Verify release-notes.md header"]
    R2 --> R3["npm pack --ignore-scripts"]
    R3 --> R4["Generate SHA256SUMS.txt"]
    R4 --> R5["gh release create with artifacts"]
  end
```
*Sources: [.github/workflows/release.yml:1-46]()*

---

## 3. Native Panel CI Workflow (`native-panel.yml`)

The `native-panel.yml` workflow manages testing for the decoupled sidebar UI component (`packages/purge-panel`) hosted on the `native-panel` branch [.github/workflows/native-panel.yml:1-8]().

### Configuration
* **Triggers**: Pushes and pull requests targeting paths under `packages/purge-panel/**` or `.github/workflows/native-panel.yml` when on the `native-panel` branch [.github/workflows/native-panel.yml:3-7]().
* **Execution**: Runs on `ubuntu-latest` inside the `packages/purge-panel` working directory [.github/workflows/native-panel.yml:12-16](). It installs dependencies (`npm ci`), checks formatting (`npm run format:check`), executes UI tests (`npm test`), and runs package verification (`npm pack --ignore-scripts`) [.github/workflows/native-panel.yml:24-27]().

```mermaid
graph TD
  PanelTrigger["Push/PR on native-panel branch"] --> PanelTest["job:test (packages/purge-panel)"]
  PanelTest --> P1["npm ci --ignore-scripts"]
  P1 --> P2["npm run format:check"]
  P2 --> P3["npm test"]
  P3 --> P4["npm pack --ignore-scripts"]
```
*Sources: [.github/workflows/native-panel.yml:1-27]()*

---

## 4. Contributor Avatar Updater (`contributors.yml`)

The `contributors.yml` workflow automatically updates contributor credits and avatars across repository documentation [.github/workflows/contributors.yml:1-11]().

### Execution Mechanics
* **Triggers**: Scheduled daily via cron (`23 2 * * *`), manual workflow dispatch, or pushes to `master` affecting `CONTRIBUTORS.md`, `scripts/update-contributors.mjs`, or the workflow file itself [.github/workflows/contributors.yml:3-11]().
* **Script Execution**: Executes `scripts/update-contributors.mjs` to fetch contributor statistics from the GitHub API using `GH_TOKEN` and validates outputs offline [.github/workflows/contributors.yml:29-36]().
* **Safe Commit Policy**: Adds generated files (`README.md`, `README.zh-CN.md`, `docs/README.en.md`, `.github/contributors.json`), checks for modifications, commits as `github-actions[bot]`, and pushes to the default branch using a non-destructive concurrency group (`group: contributor-avatars`) ensuring human commits take precedence [.github/workflows/contributors.yml:14-45]().

```mermaid
graph TD
  CronTrigger["Daily Cron / Master Push"] --> ScriptRun["node scripts/update-contributors.mjs"]
  ScriptRun --> FetchAPI["Fetch GitHub API Contributors"]
  FetchAPI --> ValidateCredits["Validate against CONTRIBUTORS.md & snapshot"]
  ValidateCredits --> WriteFiles["Update READMEs and .github/contributors.json"]
  WriteFiles --> GitCommit["Commit & Push as github-actions[bot]"]
```
*Sources: [.github/workflows/contributors.yml:1-45](), [scripts/update-contributors.mjs:1-64]()*

---

## 5. Workflow to Code Entity Mapping

The following diagram bridges natural language workflow definitions to their corresponding code entities, scripts, and test harnesses invoked within CI jobs.

```mermaid
graph TD
  WorkflowCommunity[".github/workflows/community.yml"] --> ScriptSmoke["scripts/smoke.mjs"]
  WorkflowCommunity --> ScriptLinuxInstall["scripts/check-linux-install-runtime.mjs"]
  WorkflowCommunity --> ScriptNpmInstall["scripts/check-npm-install-runtime.mjs"]
  WorkflowCommunity --> ScriptWindowsHandoff["scripts/check-windows-job-handoff.ps1"]
  
  WorkflowRelease[".github/workflows/release.yml"] --> PackageJson["package.json version"]
  WorkflowRelease --> ReleaseNotes["release-notes.md"]
  
  WorkflowContributors[".github/workflows/contributors.yml"] --> ScriptUpdateContributors["scripts/update-contributors.mjs"]
  ScriptUpdateContributors --> ContributorsSnapshot[".github/contributors.json"]

  WorkflowPanel[".github/workflows/native-panel.yml"] --> PurgePanelPackage["packages/purge-panel/package.json"]
```
*Sources: [.github/workflows/community.yml:1-147](), [.github/workflows/release.yml:1-46](), [.github/workflows/contributors.yml:1-45](), [.github/workflows/native-panel.yml:1-27](), [scripts/update-contributors.mjs:1-64]()*

---

# Page: Test Suite Architecture

# Test Suite Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/shared.mjs](lib/core/shared.mjs)
- [lib/preset-compat.js](lib/preset-compat.js)
- [lib/presets-plugin.js](lib/presets-plugin.js)
- [lib/windows-asar-handoff.js](lib/windows-asar-handoff.js)
- [scripts/check-install-lifecycle-runtime.mjs](scripts/check-install-lifecycle-runtime.mjs)
- [scripts/check-offline-dependency-migration.mjs](scripts/check-offline-dependency-migration.mjs)
- [scripts/check-runtime-upgrade.mjs](scripts/check-runtime-upgrade.mjs)
- [scripts/exec-proof.mjs](scripts/exec-proof.mjs)
- [scripts/install-lifecycle-scenarios.mjs](scripts/install-lifecycle-scenarios.mjs)
- [skills/redteam/unauth-exploit.md](skills/redteam/unauth-exploit.md)
- [test/asar-swap-fallback.test.mjs](test/asar-swap-fallback.test.mjs)
- [test/desktop-next-host.test.mjs](test/desktop-next-host.test.mjs)
- [test/desktop-presets.mjs](test/desktop-presets.mjs)
- [test/fixtures/windows-handoff-errors.ps1](test/fixtures/windows-handoff-errors.ps1)
- [test/http-handlers-target.test.mjs](test/http-handlers-target.test.mjs)
- [test/install-docs.test.mjs](test/install-docs.test.mjs)
- [test/owner-review-fixes.test.mjs](test/owner-review-fixes.test.mjs)
- [test/preset-compat.test.mjs](test/preset-compat.test.mjs)
- [test/redteam-host.test.mjs](test/redteam-host.test.mjs)
- [test/resolve-instance-target.test.mjs](test/resolve-instance-target.test.mjs)
- [test/selfcheck.test.mjs](test/selfcheck.test.mjs)
- [test/windows-electron-handoff.test.mjs](test/windows-electron-handoff.test.mjs)
- [test/windows-lock.test.mjs](test/windows-lock.test.mjs)

</details>



## Purpose and Scope

The `dsh-purge-community` test suite comprises over 100 test files [test/selfcheck.test.mjs:1-3]() designed around the Node.js native test runner (`node:test`) and assertion library (`node:assert/strict`) [test/selfcheck.test.mjs:3-4](). The suite validates core subsystems across unit, integration, platform-specific, installer, and runtime environments without requiring live host installations or manual browser interactions. This document details the test runner foundation, subsystem mapping, test categories, key test patterns (contract, regression, and lifecycle tests), and advanced fixture engineering.

Sources:
- `test/selfcheck.test.mjs:1-12`
- `test/windows-electron-handoff.test.mjs:1-10`

---

## 1. Test Runner Foundation and Execution Environment

The codebase exclusively uses Node.js native test execution facilities, bypassing external testing frameworks like Jest or Mocha. Test modules are executed directly via `node --test` (or `node --test test/**/*.test.mjs`). 

To ensure complete test isolation, filesystem and environment variables are mocked per test case using temporary directories created via `fs.mkdtempSync` and `os.tmpdir()` [test/selfcheck.test.mjs:13-19](). Test helpers such as `fakeHome()` provision isolated profile structures (`profiles/desktop`, `cordis.patch.yml`, `prompt-inject.md`) to test self-check routines and policy evaluation without side effects [test/selfcheck.test.mjs:13-82]().

Process isolation is heavily utilized for testing CLI entrypoints and platform-specific background helpers. Tests invoke `spawn`, `spawnSync`, and `execFileSync` to execute binaries like `bin/community.js` [test/selfcheck.test.mjs:8](), PowerShell scripts [test/windows-electron-handoff.test.mjs:6](), and standalone script utilities [test/redteam-host.test.mjs:6]().

Sources:
- `test/selfcheck.test.mjs:3-82`
- `test/windows-electron-handoff.test.mjs:6-45`
- `test/redteam-host.test.mjs:6-18`

---

## 2. Test Categories and Subsystem Mapping

Tests are structured into distinct categories targeting specific architectural boundaries of the DSH plugin framework.

| Category | Primary Test Path Examples | Target Subsystem / Module |
| :--- | :--- | :--- |
| **Unit Tests** | `test/preset-compat.test.mjs` [test/preset-compat.test.mjs:1-12]() | Preset composition, YAML parsing, migration helpers (`migratePresetDefinition`) |
| **Integration Tests** | `test/http-handlers-target.test.mjs` [test/http-handlers-target.test.mjs:1-10]() | REST API server routing, `installWebServer`, Cordis Context integration |
| **Platform-Specific** | `test/windows-electron-handoff.test.mjs` [test/windows-electron-handoff.test.mjs:1-9]() | Windows ASAR replacement, PowerShell broker scripts (`WINDOWS_ASAR_HANDOFF_PS1`) |
| **Installer & Runtime** | `test/selfcheck.test.mjs` [test/selfcheck.test.mjs:1-11](), `test/resolve-instance-target.test.mjs` | Diagnostic self-check layers, instance resolution (`resolveInstance`, `diagnosticHost`) |
| **Red Team Subsystem** | `test/redteam-host.test.mjs` [test/redteam-host.test.mjs:1-7]() | Red team tool framework resolution, skill content validation, execution proof script (`scripts/exec-proof.mjs`) |

### Diagram: Subsystem Test-to-Code Mapping

The following diagram bridges natural language test scopes to their underlying code entities and functional components:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test Subsystems"]
        SelfCheckTest["Self-Check Diagnostics Tests"]
        WindowsHandoffTest["Windows ASAR Handoff Tests"]
        PresetCompatTest["Preset Compatibility Tests"]
        InstanceTargetTest["Instance Target Resolution Tests"]
    end

    subgraph CodeEntitySpace ["Code Entities and Modules"]
        selfCheckMod["lib/selfcheck.js:selfCheck()"]
        rollupMod["lib/selfcheck.js:rollupLayers()"]
        handoffMod["lib/windows-asar-handoff.js:scheduleWindowsAsarHandoff()"]
        readHandoffMod["lib/windows-asar-handoff.js:readWindowsAsarHandoff()"]
        presetCompatMod["lib/preset-compat.js:migratePresetDefinition()"]
        adaptAgentMod["lib/preset-compat.js:adaptListAgents()"]
        resolveInstanceMod["lib/instance.js:resolveInstance()"]
        diagnosticHostMod["lib/instance.js:diagnosticHost()"]
    end

    SelfCheckTest --> selfCheckMod
    SelfCheckTest --> rollupMod
    WindowsHandoffTest --> handoffMod
    WindowsHandoffTest --> readHandoffMod
    PresetCompatTest --> presetCompatMod
    PresetCompatTest --> adaptAgentMod
    InstanceTargetTest --> resolveInstanceMod
    InstanceTargetTest --> diagnosticHostMod
```

Sources:
- `test/selfcheck.test.mjs:1-149`
- `test/windows-electron-handoff.test.mjs:1-63`
- `test/preset-compat.test.mjs:1-165`
- `test/resolve-instance-target.test.mjs:1-168`
- `test/http-handlers-target.test.mjs:1-164`
- `test/redteam-host.test.mjs:1-50`

---

## 3. Key Test Patterns: Contract, Regression, and Lifecycle Tests

The test suite relies heavily on specific validation patterns to guarantee stability across host upgrades and platform edge cases.

### Regression Tests (Target Resolution & Path Mapping)
Regression tests ensure that environment overrides (such as explicit `DSH_BASE` pointing to an archived ASAR path) correctly resolve to the physical application directory rather than remaining trapped inside `app.asar` [test/resolve-instance-target.test.mjs:1-86](). These tests build mock ASAR file structures with custom header entries to satisfy `desktopIdentity` verification checks [test/resolve-instance-target.test.mjs:21-51]() and assert parity between `resolveInstance` and `diagnosticHost` [test/resolve-instance-target.test.mjs:88-106]().

### Lifecycle and Handoff Tests
Platform lifecycle tests validate multi-phase asynchronous state transitions. For example, Windows ASAR replacement tests verify the helper script lifecycle (`ready` -> `waiting_for_quit` -> `moving` -> `complete`), asserting that the PowerShell broker outlives its parent launcher process, handles Win32 sharing violations (error code 32) [lib/windows-asar-handoff.js:78-83](), and preserves backup integrity [test/windows-electron-handoff.test.mjs:16-63]().

### Preset Migration and Activation Contracts
Preset compatibility tests verify that legacy tool filters are safely translated into native child agent presets without mutating caller definitions or dropping parent persona configurations [test/preset-compat.test.mjs:25-61](). Activation tests ensure that native registration failures correctly unwind helper subscriptions and dispose parent contexts exactly once [test/preset-compat.test.mjs:127-165]().

### Diagram: Handoff Lifecycle and Test Verification Flow

The following diagram maps test lifecycle checks to underlying state machine functions and persistence states:

```mermaid
graph TD
    subgraph TestLifecycle ["Test Lifecycle Execution"]
        ScheduleCall["scheduleWindowsAsarHandoff()"]
        ReadState["readWindowsAsarHandoff()"]
        PowerShellExec["WINDOWS_ASAR_HANDOFF_PS1"]
    end

    subgraph StateMachine ["Broker Phases"]
        PhaseReady["ready"]
        PhaseQuit["waiting_for_quit"]
        PhaseUnlock["waiting_for_unlock"]
        PhaseMoving["moving"]
        PhaseComplete["complete"]
    end

    subgraph Assertions ["Test Assertions"]
        AssertOutlive["Process Outlives Launcher"]
        AssertBackup["SHA256 Backup Verification"]
        AssertCleanup["ASAR Removed / Bak Retained"]
    end

    ScheduleCall --> PowerShellExec
    PowerShellExec --> PhaseReady
    PhaseReady --> PhaseQuit
    PhaseQuit --> PhaseUnlock
    PhaseUnlock --> PhaseMoving
    PhaseMoving --> PhaseComplete
    
    ReadState --> PhaseQuit
    ReadState --> PhaseComplete
    
    PhaseComplete --> AssertOutlive
    PhaseComplete --> AssertBackup
    PhaseComplete --> AssertCleanup
```

Sources:
- `test/resolve-instance-target.test.mjs:1-168`
- `test/windows-electron-handoff.test.mjs:16-129`
- `test/preset-compat.test.mjs:25-165`
- `lib/windows-asar-handoff.js:9-98`

---

## 4. Fixture Engineering and Cross-Platform Testing

Because the plugin integrates tightly with Electron applications, ASAR archives, and OS-specific primitives, tests extensively employ programmatic fixture generation.

### Programmatic ASAR Generation
Integration tests construct minimal valid ASAR archives entirely in memory or via temporary files to test header parsing, file extraction, and path mapping [test/http-handlers-target.test.mjs:47-70](), [test/resolve-instance-target.test.mjs:21-51](). These fixtures write out custom `package.json` descriptors and header allocation tables matching official DSH layout specifications (`next` vs `official` layouts) [test/http-handlers-target.test.mjs:73-95]().

### Error Injection Fixtures
Platform error handling is tested using dedicated PowerShell fixtures (`test/fixtures/windows-handoff-errors.ps1`) [test/fixtures/windows-handoff-errors.ps1:1-32]() that simulate locked file handles (Win32 error 32) and collision conditions (Win32 error 183) [test/windows-electron-handoff.test.mjs:65-98]().

### Platform Gating
Platform-specific tests check `process.platform` and available execution binaries (such as `PURGE_ELECTRON_EXEC` or `powershell.exe`) before execution, skipping gracefully on incompatible operating systems [test/windows-electron-handoff.test.mjs:16-18](), [test/windows-electron-handoff.test.mjs:65-66]().

Sources:
- `test/http-handlers-target.test.mjs:40-109`
- `test/resolve-instance-target.test.mjs:21-74`
- `test/fixtures/windows-handoff-errors.ps1:1-32`
- `test/windows-electron-handoff.test.mjs:15-18`, `65-67`

---

# Page: Scripts and Development Tooling

# Scripts and Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/upstream/README.md](docs/upstream/README.md)
- [docs/upstream/README.zh-CN.md](docs/upstream/README.zh-CN.md)
- [lib/audit.js](lib/audit.js)
- [scripts/check-docs.mjs](scripts/check-docs.mjs)
- [scripts/check-install-lifecycle-runtime.mjs](scripts/check-install-lifecycle-runtime.mjs)
- [scripts/check-npm-install-runtime.mjs](scripts/check-npm-install-runtime.mjs)
- [scripts/check-runtime-upgrade.mjs](scripts/check-runtime-upgrade.mjs)
- [scripts/install-lifecycle-scenarios.mjs](scripts/install-lifecycle-scenarios.mjs)
- [scripts/smoke.mjs](scripts/smoke.mjs)
- [test/audit.test.mjs](test/audit.test.mjs)

</details>



## Purpose and Scope

The `scripts/` directory and its supporting modules contain over 50 automated utilities responsible for runtime verification, release packaging, installation lifecycle simulation, documentation synchronization, and security audit management. These tools form the backbone of the CI/CD pipeline and local development workflows for `dsh-purge`, ensuring that host patching, prompt injection, and upgrade transactions operate reliably across Linux, macOS, and Windows environments without compromising system stability or security boundaries.

Sources: `[scripts/check-docs.mjs:1-70]`, `[scripts/install-lifecycle-scenarios.mjs:1-107]`, `[scripts/smoke.mjs:1-100]`, `[lib/audit.js:1-144]()`

---

## 1. Documentation and Version Synchronization (`check-docs.mjs`)

To prevent divergence between codebase releases and user-facing documentation, `scripts/check-docs.mjs` runs as a mandatory Continuous Integration check `[scripts/check-docs.mjs:1-2]`. It reads `package.json` to extract the canonical version string `[scripts/check-docs.mjs:7-8]` and enforces strict synchronization invariants across multiple markdown and configuration files:

- **Version Parity**: Verifies that `release-notes.md` begins with the exact version header (`# <version>`) `[scripts/check-docs.mjs:25-27]`, `README.md` contains the version badge or text `[scripts/check-docs.mjs:28-30]`, `docs/README.en.md` states the correct current version `[scripts/check-docs.mjs:34-36]`, and `AGENTS.md` reflects both the current version string and table row entry `[scripts/check-docs.mjs:37-42]`.
- **Installation Boundaries**: Confirms that critical safety warnings and commands (such as references to `scripts/install.ps1`, minimum release age requirements, and anti-auto-apply boundaries) are present in `README.md` and `AGENTS.md` `[scripts/check-docs.mjs:19-24]`.
- **Release Source Integrity**: Validates that downloadable `.tgz` asset links match the current package version and point to the official release URL scheme (`releases/download/v...`) `[scripts/check-docs.mjs:46-53]`.
- **Example Validation**: Invokes `checkInstallExamples` across upstream readme snapshots and local installation guides to ensure YAML examples maintain secure configurations `[scripts/check-docs.mjs:59-63]`.

If any discrepancy is found, `check-docs.mjs` outputs detailed diagnostic failures to `stderr` and exits with status `1` `[scripts/check-docs.mjs:64-68]`.

```mermaid
title "Documentation Version Synchronization Pipeline"
graph TD
    subcode[PackageManifest]
    pkg["package.json"] -->|Extracts version| ver["version string"]
    
    subdocs[Documentation Files]
    notes["release-notes.md"] -->|Checked by| checkNotes["checkNotesHeader()"]
    readme["README.md"] -->|Checked by| checkReadme["checkReadmeVersion()"]
    agents["AGENTS.md"] -->|Checked by| checkAgents["checkAgentsTable()"]
    
    ver --> checkNotes
    ver --> checkReadme
    ver --> checkAgents
    
    subcheck["Validation Engine"]
    checkNotes -->|Fails if mismatched| err["problems[] Array"]
    checkReadme -->|Fails if mismatched| err
    checkAgents -->|Fails if mismatched| err
    
    err -->|Non-empty| exit1["process.exit(1)"]
    err -->|Empty| success["Console Success Output"]
```
Sources: `[scripts/check-docs.mjs:1-70]`

---

## 2. Installation Lifecycle and Runtime Test Harness

The installation test suite (`scripts/install-lifecycle-scenarios.mjs`, `scripts/check-npm-install-runtime.mjs`, `scripts/check-runtime-upgrade.mjs`, and `scripts/check-install-lifecycle-runtime.mjs`) exercises real DSH CLI and `pnpm` transactions inside isolated, disposable profile directories without starting a full host service `[scripts/check-npm-install-runtime.mjs:1-2]`, `[scripts/install-lifecycle-scenarios.mjs:1-3]`.

### Isolated Host and Runtime Simulation
- **`check-npm-install-runtime.mjs`**: Creates a disposable official npm host layout under an isolated fixture root (`PURGE_TEST_NPM_ROOT`) `[scripts/check-npm-install-runtime.mjs:6-12]`. It establishes an environment targeting temporary `DSH_HOME` and `web` profiles, executes cordis composition and preset runtime checks, applies configurations, simulates upgrades/rollbacks across baseline and candidate packages, and guarantees user config and prompt files (`prompt-inject.md`) remain untouched `[scripts/check-npm-install-runtime.mjs:14-26]`.
- **`install-lifecycle-scenarios.mjs`**: Implements test scenarios covering `official-first-install`, `bootstrap-first-install`, `legacy-migration`, `community-upgrade`, and `alias-upgrade` `[scripts/install-lifecycle-scenarios.mjs:11-30]`. It verifies dry-run behaviors (`--dry-run`), backup ID reporting, transactional rollbacks via the `Maintenance` class, and fault recovery when verifications fail `[scripts/install-lifecycle-scenarios.mjs:71-107]`.
- **`check-runtime-upgrade.mjs` & `check-install-lifecycle-runtime.mjs`**: Handle platform-specific binary and loader symlink replacements (specifically for macOS application resource layouts and Windows desktop EXE packages) while enforcing strict sandbox policies (`sandbox-exec`) where applicable `[scripts/check-runtime-upgrade.mjs:1-40]`, `[scripts/check-install-lifecycle-runtime.mjs:1-46]`.

```mermaid
title "Runtime Installation and Upgrade Scenario Harness"
graph TD
    subruntime[Runtime Entrypoints]
    runScript["check-npm-install-runtime.mjs"] -->|Spawns| lifecycle["install-lifecycle-scenarios.mjs"]
    upgradeScript["check-runtime-upgrade.mjs"] -->|Spawns| lifecycle
    
    subscen[Lifecycle Scenarios]
    lifecycle --> s1["official-first-install"]
    lifecycle --> s2["legacy-migration"]
    lifecycle --> s3["community-upgrade"]
    
    subexec[Execution & Validation]
    s1 --> boot["bootstrap-install.mjs"]
    s2 --> boot
    s3 --> boot
    
    boot -->|Verify SHA256| sha["verifyInstalledPackage()"]
    sha --> maint["Maintenance.rollback()"]
    maint --> preserve["Preserve user edits & cordis.patch.yml"]
```
Sources: `[scripts/check-npm-install-runtime.mjs:1-47]`, `[scripts/install-lifecycle-scenarios.mjs:1-107]`, `[scripts/check-runtime-upgrade.mjs:1-40]`, `[scripts/check-install-lifecycle-runtime.mjs:1-46]`

---

## 3. Packaging and Smoke Testing Pipeline (`smoke.mjs`)

The `scripts/smoke.mjs` script verifies packed distribution artifacts (`.tgz`) prior to publishing or distribution, ensuring that built packages contain correct exports and runnable components without requiring a live DSH installation `[scripts/smoke.mjs:2-3]`.

### Key Verification Checks in `smoke.mjs`
1. **Manifest Parity**: Extracts the `.tgz` archive and verifies that the packed `package.json` `name` and `version` match the source workspace manifest `[scripts/smoke.mjs:23-27]`.
2. **Dependency-Free Bootstrapping**: Initializes a bootstrap environment pointing to `bin/community.js` and asserts that the status command correctly parses package metadata without prior dependency installation `[scripts/smoke.mjs:29-35]`.
3. **Dependency Installation**: Installs declared production dependencies inside the temporary extracted folder using `npm install --ignore-scripts --omit=dev` `[scripts/smoke.mjs:37-45]`.
4. **Export Target Verification**: Iterates over all entries in `pkg.exports` and asserts that every target file physically exists on disk `[scripts/smoke.mjs:47-53]`.
5. **Module Importability**: Dynamically imports core modules (`./lib/index.js`, `./lib/presets-plugin.js`, `./lib/selfcheck.js`, `./lib/probe.js`, `./lib/audit.js`) to validate ESM syntax and resolve dependencies `[scripts/smoke.mjs:55-60]`.
6. **Preset Composition Parsing**: Invokes `readPresetDefinition` from `lib/redteam/preset-composition.js` against packaged presets (e.g., `unrestricted`) to verify definition structure and plugin counts `[scripts/smoke.mjs:62-67]`.
7. **Bundle Patch Integrity**: Checks `cordis.patch.yml` for required bundle identifiers (`dsh-purge-community`, `dsh-purge-community/presets-plugin`, `dsh-purge-community/redteam`) `[scripts/smoke.mjs:69-73]`.
8. **Self-Check Degradation**: Invokes `selfCheck()` in an empty home directory and verifies that it safely degrades to a `broken` state instead of throwing an unhandled exception `[scripts/smoke.mjs:85-89]`.

Sources: `[scripts/smoke.mjs:1-100]`

---

## 4. Audit Logging Subsystem (`lib/audit.js`)

The audit logging utility (`lib/audit.js`) provides an append-only transaction ledger that records administrative actions performed by the plugin (such as `apply`, `revert`, `uninstall`, `boost`, `probe`, `preset`, and `reanchor`) `[lib/audit.js:1-55]`.

### Implementation Details and Data Flow
- **Storage Location**: Writes newline-delimited JSON records (`audit.jsonl`) into the `dsh-purge-community/` subdirectory under `$DSH_HOME` (defaulting to `~/.dsh`) `[lib/audit.js:10-22]`.
- **Security & Symlink Defenses**: 
  - `fileHandle()` checks that target audit files are regular files (`st.isFile()`), possess a link count of `1` (`st.nlink === 1`), and are not symbolic links to prevent arbitrary file overwrite vulnerabilities `[lib/audit.js:25-38]`.
  - `openAuditDir()` verifies that parent directories are not symbolic links and validates file ownership matching container or user contexts (`auditOwner`) `[lib/audit.js:60-95]`.
- **Log Rotation**: `rotate()` monitors file size against `AUDIT_MAX_BYTES` (`1MB`). When exceeded, logs are rotated up to `AUDIT_KEEP` (`2` historical generations: `audit.jsonl.1`, `audit.jsonl.2`) `[lib/audit.js:11-13], [43-52]`.
- **Fault Tolerance**: `logAudit()` wraps operations in try/catch blocks; logging failures emit a warning to `stderr` once but **never interrupt the main execution flow**, preventing audit logging issues from causing host availability failures `[lib/audit.js:97-122]`.
- **Log Reading**: `readAudit()` parses JSONL entries, gracefully skips truncated or corrupted lines resulting from abrupt process termination, and returns the most recent entries in reverse chronological order `[lib/audit.js:124-144]`.

```mermaid
title "Audit Log Management and File Safety Pipeline"
graph TD
    subcall[Caller Action]
    action["logAudit(event, data, home)"] -->|Resolves directory| auditDir["openAuditDir()"]
    
    subsec[Security Checks]
    auditDir -->|Stat check| lstat["fs.lstatSync() & isSymbolicLink()"]
    lstat -->|Validates ownership| owner["auditOwner()"]
    
    substore[Storage & Rotation]
    owner -->|Check size limit| checkSize["rotate() if size >= AUDIT_MAX_BYTES"]
    checkSize -->|Open secure FD| handle["fileHandle(O_WRONLY | O_APPEND | O_NOFOLLOW)"]
    handle -->|Append JSON row| write["fs.writeFileSync(fd, JSON.stringify(row))"]
    
    subread[Reading & Parsing]
    read["readAudit()"] -->|Read lines| parse["JSON.parse()"]
    parse -->|Skip corrupted lines| rows["Return newest-first rows"]
```
Sources: `[lib/audit.js:1-145]`, `[test/audit.test.mjs:1-59]`

---

## Summary of Development Tooling Scripts

| Script / Module Path | Primary Responsibility | Key Functions / Classes |
| :--- | :--- | :--- |
| `[scripts/check-docs.mjs]()` | Enforces version parity and installation boundary text across documentation files. | `read()`, `checkInstallExamples()` |
| `[scripts/check-npm-install-runtime.mjs]()` | Disposable official npm host test harness for baseline, candidate, rollback, and recovery. | `execFileSync()`, `verifyInstalledPackage()` |
| `[scripts/install-lifecycle-scenarios.mjs]()` | Drives official install, bootstrap, legacy migration, and upgrade scenarios. | `runInstallLifecycle()`, `Maintenance` |
| `[scripts/smoke.mjs]()` | Validates packed `.tgz` artifacts (exports, bootstrapping, module imports, preset parsing). | `selfCheck()`, `readPresetDefinition()` |
| `[lib/audit.js]()` | Appends cryptographically sound, non-fatal audit logs with rotation and symlink protection. | `logAudit()`, `readAudit()`, `fileHandle()`, `rotate()` |

Sources: `[scripts/check-docs.mjs:1-70]`, `[scripts/check-npm-install-runtime.mjs:1-47]`, `[scripts/install-lifecycle-scenarios.mjs:1-107]`, `[scripts/smoke.mjs:1-100]`, `[lib/audit.js:1-145]`

---

# Page: Release Notes and Version History

# Release Notes and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.85.md](docs/releases/1.6.85.md)
- [docs/releases/1.6.86.md](docs/releases/1.6.86.md)
- [release-notes.md](release-notes.md)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the release documentation structure for the `dsh-purge-community` codebase. It outlines how release notes, per-version documentation, and maintenance guides are organized to track feature milestones, patch engine modifications, platform-specific adaptations (such as Windows ASAR handoffs), and red-team subsystem upgrades. 

For detailed changelogs, structural layouts, and troubleshooting histories, refer to the respective child pages:
- For current changelogs and subsystem change tracking, see [Current Release Notes and Changelog](#11.1).
- For diagnostic guides, maintenance logs, and issue documentations, see [Maintenance Guides and Issue Documentation](#11.2).

```mermaid
graph TD
    A["Release Documentation Space"] --> B["Current Release Notes docs/releases/"]
    A --> C["Changelog Ledger release-notes.md"]
    A --> D["Maintenance Guides docs/maintenance"]
    
    B --> E["Version Markdown files"]
    C --> F["Version Milestones 1.6.75 - 1.6.86"]
    D --> G["Issue Handlers & PR Reviews"]
```
Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`, `docs/releases/1.6.85.md:1-10`

---

## 11.1 Current Release Notes and Changelog

The release documentation centers around `release-notes.md` at the repository root [release-notes.md:1-141] and detailed per-version markdowns within `docs/releases/` [docs/releases/1.6.86.md:1-9]. These documents capture incremental improvements across core subsystems—such as patch engine invariants, Windows ASAR handoff execution, evidence ledger validations, refusal retry mechanics, and opt-in patch definitions. 

For a comprehensive breakdown of version histories, struct changes across patch iterations (e.g., v1.6.75 through v1.6.86), and specific patch identifiers (such as `#151`, `#154`, `#155`, `#162`, `#163`, `#164`, and `#165`), see [Current Release Notes and Changelog](#11.1).

Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`, `docs/releases/1.6.85.md:1-10`

---

## 11.2 Maintenance Guides and Issue Documentation

In addition to user-facing release notes, the repository incorporates technical maintenance guides and issue documentation under the `docs/` directory. These files record complex diagnostics, peer review histories, and post-mortem analyses for specific pull requests and edge cases (such as Electron Job Object termination monitoring and dependency resolution conflicts).

For deep-dive documentation on maintenance workflows, diagnostic troubleshooting scripts, and issue-tracking artifacts, see [Maintenance Guides and Issue Documentation](#11.2).

Sources: `release-notes.md:27-55`

---

## Key Version Milestones and Subsystem Evolution

The evolution of `dsh-purge-community` is tracked through transactional updates and rigorous validation pipelines. The diagram below bridges the natural language release events to their underlying code modules and update control files.

```mermaid
graph TD
    A["Natural Language Milestone release-notes.md"] -->|Version Match| B["lib/update-policy.js"]
    B -->|Check Update Status| C["lib/update-http.js"]
    C -->|Trigger Transaction| D["lib/maintenance.js"]
    D -->|Windows ASAR Replacement| E["lib/windows-asar-handoff.js"]
    D -->|Evidence Ledger Tracking| F["lib/redteam/evidence-ledger.mjs"]
```
Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`

---

# Page: Current Release Notes and Changelog

# Current Release Notes and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.11.md](docs/releases/1.6.11.md)
- [docs/releases/1.6.6.md](docs/releases/1.6.6.md)
- [docs/releases/1.6.7.md](docs/releases/1.6.7.md)
- [release-notes.md](release-notes.md)
- [test/boost.test.mjs](test/boost.test.mjs)

</details>



## Purpose and Scope

This wiki page covers the release notes and changelog structure for `dsh-purge`, detailing how historical milestones, subsystem upgrades, bug fixes, and verification protocols are documented across `release-notes.md` [release-notes.md:1-141]() and the version-specific archives in `docs/releases/` [docs/releases/1.6.11.md:1-26](). It maps natural language user-facing changes to their underlying code entity implementations, such as the patch engine, ASAR handoff routines, red team evidence ledgers, and prompt tuning configurations.

Sources: [release-notes.md:1-141](), [docs/releases/1.6.11.md:1-26]()

---

## Release Notes Structure and Version Organization

The project maintains its changelog history in a reverse-chronological single-file format at `release-notes.md` [release-notes.md:1-141](), accompanied by formal verification logs in the `docs/releases/` directory (e.g., `docs/releases/1.6.11.md` [docs/releases/1.6.11.md:1-26]() and `docs/releases/1.6.7.md` [docs/releases/1.6.7.md:1-15]()). 

Each entry in `release-notes.md` follows a rigid format:
1. **Version Header**: Semver-aligned heading (e.g., `# 1.6.86`) [release-notes.md:1-1]().
2. **Subsystem Bullet Points**: Itemized changes categorized by issue number (e.g., `- **#151 回退菜单偏移**...`) [release-notes.md:3-6]().
3. **Verification and Test Metrics**: Empirical validation reports including platform test counts (e.g., `Mac/Windows 4090`, `npm test` counts, passing/skipped ratios) [release-notes.md:8]().

```
+---------------------------------------------------------------+
|                      release-notes.md                         |
|  - Semver headers (# 1.6.86)                                  |
|  - Issue-tracked bullet points (#151, #154, #155)             |
|  - Platform validation metrics (macOS/Windows, test counts)    |
+---------------------------------------------------------------+
                              |
                              v
+---------------------------------------------------------------+
|                      docs/releases/                           |
|  - Detailed acceptance logs (docs/releases/1.6.11.md)         |
|  - CI workflow execution proofs & SHA256 integrity reports    |
+---------------------------------------------------------------+
```

Sources: [release-notes.md:1-10](), [docs/releases/1.6.11.md:1-26]()

---

## Key Subsystem Changes Documented Across Versions

### Patch Engine Improvements and Opt-In Patches

Recent versions document major refinements to the patching architecture, handling multi-hit anchors and brand-neutral transformations without altering underlying permission mechanics. For instance, version 1.6.77 introduced brand-neutral policy transformations (`SANDBOX_POLICY_BRAND_NEUTRAL` and `SKILL_BADGE_DESCRIPTION_NEUTRAL`) [release-notes.md:105-111](). To accommodate patches that appear multiple times in official host files, the patch engine supports `multiHit: true` to bypass strict single-occurrence assertions in `test/expect-contract.test.mjs` [release-notes.md:118-119]().

### ASAR Handoff and Windows Process Broker

Desktop encapsulation on Windows requires robust handling of sealed Electron archives (`app.asar`) and file lock collisions. Version 1.6.82 and 1.6.85 address Windows Desktop packaging constraints where the helper process must survive host termination, verify process creation receipts, and complete asynchronous migrations [release-notes.md:15](), [release-notes.md:33]() (referencing Issue [#89]()).

Title: "Natural Language to Code Entity Space: Windows ASAR Handoff Flow"
```mermaid
graph TD
    "UserUpgradeAction" --> ["scheduleWindowsAsarHandoff()"]
    subgraph "Process Broker"
    ["scheduleWindowsAsarHandoff()"] --> ["WINDOWS_ASAR_HANDOFF_PS1"]
    ["WINDOWS_ASAR_HANDOFF_PS1"] --> ["WaitForHostQuit"]
    ["WaitForHostQuit"] --> ["VerifySha256Checksum"]
    end
    ["VerifySha256Checksum"] --> ["ReplaceAsarArchive"]
```
Sources: [release-notes.md:15](), [release-notes.md:31-43]()

### Evidence Ledger and Red Team Subsystem

Version 1.6.78 integrated critical security assessment primitives, notably `lib/redteam/atomic-write.js` and `lib/redteam/evidence-ledger.mjs` [release-notes.md:90-91](). The evidence ledger enforces semantic hashing (`ev_id = sha256(normalized_semantics)`) and four strict confidence tiers (`claimed`, `observed`, `derived`, `inferred`), preventing unverified assertions from polluting red-team engagement workspaces.

Title: "Natural Language to Code Entity Space: Evidence Ledger and Atomic Write Integration"
Vulnerability records and agent findings are validated through cryptographic semantic hashing and safe transactional storage.

```mermaid
graph TD
    "RedTeamFinding" --> ["evidenceLedger.record()"]
    subgraph "RedTeam Subsystem"
    ["evidenceLedger.record()"] --> ["ComputeEvId"]
    ["ComputeEvId"] --> ["ValidateConfidenceTier"]
    end
    "SettingsMutation" --> ["atomicWrite()"]
    subgraph "Storage Layer"
    ["atomicWrite()"] --> ["WriteTempFile"]
    ["WriteTempFile"] --> ["FsyncAndRename"]
    end
```
Sources: [release-notes.md:90-94](), [test/boost.test.mjs:1-59]()

### Refusal Retry, Prompt System, and Presets

Prompt assembly, tail reinforcement (`boost.js`), and session pre-sets underwent stabilization in versions 1.6.85 and 1.6.86 [release-notes.md:3-15](). Session preset ID drift (`#162`) was resolved by deriving sub-preset IDs deterministically from parent IDs and restricted tool lists rather than generating floating identities [release-notes.md:12](). Tail reinforcement and prompt tuning behavior are verified via `test/boost.test.mjs` [test/boost.test.mjs:1-59]().

Sources: [release-notes.md:12-15](), [test/boost.test.mjs:1-59]()

---

# Page: Maintenance Guides and Issue Documentation

# Maintenance Guides and Issue Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/maintenance-022-diagnostics.md](docs/maintenance-022-diagnostics.md)
- [docs/maintenance-1.6.61.md](docs/maintenance-1.6.61.md)
- [docs/maintenance-1.6.65.md](docs/maintenance-1.6.65.md)
- [docs/maintenance-issue-38.md](docs/maintenance-issue-38.md)
- [docs/maintenance-issues-86-89.md](docs/maintenance-issues-86-89.md)
- [docs/releases/1.6.31.md](docs/releases/1.6.31.md)
- [docs/releases/1.6.61.md](docs/releases/1.6.61.md)
- [docs/releases/1.6.71.md](docs/releases/1.6.71.md)
- [test/opt-in-patches.test.mjs](test/opt-in-patches.test.mjs)

</details>



This wiki page covers the maintenance guides (`docs/maintenance-1.6.61.md` through `docs/maintenance-issues-86-89.md` and related diagnostic logs), PR review documentation, diagnostic investigation guides, and how maintenance documentation supports structured troubleshooting across the `dsh-purge` codebase.

---

## 1. Maintenance Documentation Architecture and File Organization

The `docs/` directory houses detailed release-specific maintenance records, diagnostic reviews, and issue post-mortems. These documents record the precise boundaries of changes, root-cause analyses for tricky issues (such as file locking, ASAR process handoffs, and opt-in patch states), and validation methods.

| Document Path | Scope & Purpose | Key Technical Focus |
| :--- | :--- | :--- |
| `docs/maintenance-1.6.61.md` | General maintenance, update networking, subpath deployment, and skill discovery. | Lock publishing/release semantics (`#92`), subpath routing (`#106`), SOCKS5/proxy isolation (PR `#99`), skill discovery (`#103`), and Windows Defender quarantine limitations. |
| `docs/maintenance-issues-86-89.md` | Fixes for issues `#86`, `#87`, and investigation boundaries for `#89`. | Atomic lock file release/recovery via `maintenance.guard/`, PID/nonce validation, and Windows Job Object process termination analysis. |
| `docs/maintenance-022-diagnostics.md` | Diagnostic review for DSH `0.2.2-rc.1` integration. | Fixing `NaN` counter bugs (`tallyPatches`), unmatched legacy patches (`#14`, `#17`, `#54`, `#60`, `#62`, `#67`, `#74`, `#82`), and agent loop contract tests. |
| `docs/maintenance-1.6.65.md` & `test/opt-in-patches.test.mjs` | Design and semantics of opt-in patches (`#18` and `#19`). | Disabling tool repeat reminders and result pruners by default, soft status semantics in apply reports, and tuning serialization (`tuning.extraPatches`). |
| `docs/maintenance-issue-38.md` | Root cause and fix for default preset false positives in self-checks (`#76`). | Static YAML AST analysis for persona prefixes in self-check (`lib/selfcheck.js`), distinguishing `not_needed` from `broken`. |

Sources: `docs/maintenance-1.6.61.md`, `docs/maintenance-issues-86-89.md`, `docs/maintenance-022-diagnostics.md`, `docs/maintenance-1.6.65.md`, `docs/maintenance-issue-38.md`

---

## 2. Concurrency Control and Maintenance Lock Semantics (`#87`, `#92`)

Maintenance operations (backup, restore, patch application, and purging) require strict process synchronization to prevent file corruption and race conditions. The maintenance lock subsystem (`lib/maintenance.js`) uses a robust directory-guard and hard-link model.

```mermaid
graph TD
    subgraph "Lock Acquisition & Atomicity"
    A[Start Maintenance] --> B["Create Unique Temp Dir (owner file)"]
    B --> C["Hard-Link to maintenance.guard"]
    C --> D{Inode Match?}
    D -- Yes --> E[Lock Acquired Safely]
    D -- No --> F[Abort: File System Mismatch]
    end
    subgraph "Stale Lock Reclamation"
    G[Check Existing Lock] --> H{PID Alive & Start Time Match?}
    H -- Yes --> I[Report Busy / Reject]
    H -- No --> J[Safe Release & Non-recursive rmdir]
    end
    E --> G
```
*Diagram: Maintenance lock acquisition, atomic publishing, and safe reclamation flow.*

### Key Lock Implementation Details
1. **Atomic Publishing**: Locks are first written to a unique temporary directory containing owner metadata (hostname, PID, creation timestamp, and a unique token). They are then atomically published using a hard link (`fs.linkSync`) to `maintenance.guard`. Both names must map to the exact same inode.
2. **Reclamation Policies**: Stale locks are *never* reclaimed based solely on elapsed time (e.g., "older than 30 minutes"). Reclamation requires verifying that the recorded PID has terminated or that the system process start time is demonstrably later than the lock creation timestamp.
3. **Failure Isolation**: If lock release fails during cleanup, the system preserves the recovery directory and reports a warning rather than triggering an erroneous rollback of completed transactions.

Sources: `docs/maintenance-1.6.61.md`, `docs/maintenance-issues-86-89.md`

---

## 3. Opt-In Patch Management and Status Semantics (`#18`, `#19`)

Certain upstream patches remove context protection rather than serving as security gates. To prevent unexpected behavior, patches `#18` (`REPEAT_TOOL_REMINDER_DISABLED`) and `#19` (`TOOL_RESULT_PRUNER_DISABLED`) are kept disabled by default (`disabledByDefault: true`) in `lib/core.js`.

```mermaid
graph TD
    subgraph "Opt-In Patch Evaluation"
    P[Patch Evaluation] --> E{In extraPatches?}
    E -- Yes --> A[Status: applied / write patch]
    E -- No --> D[Status: disabled]
    D --> S[tallyPatchStatus count: not_applicable]
    D --> SF[summarizeApplyReport: soft success]
    end
```
*Diagram: Evaluation and reporting flow for opt-in patches.*

### Status and Reporting Semantics
- **Status Representation**: When unselected, `patchStatus` reports `disabled`. 
- **Self-Check Tallying**: `tallyPatchStatus` (`lib/selfcheck.js`) counts `disabled` items under `not_applicable`, excluding them from the mandatory failure denominator.
- **Apply Summary**: `summarizeApplyReport` treats `disabled` status as a **soft status**, preventing the UI from rendering intentional opt-outs as red error counts. True failures (`write_failed`, `EACCES`, `pattern_not_found`) continue to register as hard failures.

Sources: `docs/maintenance-1.6.65.md`, `test/opt-in-patches.test.mjs`

---

## 4. Default Preset Self-Check and False Positive Mitigation (`#38`)

When scanning workspace rules and presets, strict verification can trigger false positives on default presets that do not require specific patches (such as patch `#76`). 

```mermaid
graph TD
    subgraph "Preset Self-Check Pipeline (#38)"
    S[selfCheck execution] --> F[Read default unrestricted preset]
    F --> A[Parse YAML AST for persona.prefix]
    A --> C{Target sentence present?}
    C -- No --> NN[Status: not_needed / Exclude from denominator]
    C -- Yes --> M{Anchor matches?}
    M -- Yes --> AP[Status: applied]
    M -- No --> SK[Status: skipped / broken]
    end
```
*Diagram: Static YAML AST analysis for preset self-checks.*

### Static AST Analysis
Rather than treating all skipped optional presets as broken, `lib/selfcheck.js` performs a read-only static analysis of the preset YAML file (`.agent-presets/unrestricted/agent.cordis.yml`). It verifies whether the target persona prefix literal is present without executing embedded dynamic expressions (`!!js`), preventing false alarms during diagnostics.

Sources: `docs/releases/1.6.31.md`, `docs/maintenance-issue-38.md`

---

## 5. Diagnostic Review and Contract Testing (`0.2.2-rc.1`)

Diagnostic verification for release milestones involves tracking counter integrity and running native message-loop contract tests.

### Counter Fixes and Drift Handling
In earlier builds, uninitialized counters (`drifted`, `disabled`) caused `NaN` increments during patch summarization. The diagnostic system (`docs/maintenance-022-diagnostics.md`) formalizes exact count distributions across four categories:
1. **Applied**: Successfully matched and written.
2. **Drifted**: Target pattern modified upstream or missing anchors (e.g., legacy patches `#54`, `#67`, `#74`).
3. **Disabled**: Intentionally turned off via tuning configuration.
4. **Skipped**: Non-applicable optional rules.

### Native Message-Loop Contracts
The test suite (`test/agent-loop-022-contract.test.mjs`) exercises shipped `preStep` and turn bodies using service doubles. It validates six core behaviors: native empty input, sequential turns, termination on no generation, explicit rejection, malformed callback handling, and provider error containment.

Sources: `docs/maintenance-022-diagnostics.md`

---

## 6. Known Platform Limitations and Issue Boundaries

Maintenance documentation strictly records environmental boundaries and unresolved hardware-specific edge cases, ensuring that CI success is not conflated with full device qualification:

- **Windows 4090 Defender Quarantine**: Full installation/rollback runs on certain high-end Windows environments can be intercepted by Windows Defender quarantining existing test assets (e.g., `skills/redteam/unauth-exploit.md` identified as `Backdoor:PHP/Chopper.E!dha`). Maintenance records document exact SHA-256 matching (`d70e456d...`) to prove file integrity while preserving the known limitation without disabling security software.
- **Job Object Process Handlers**: ASAR replacement handoffs (`lib/maintenance.js` / PowerShell helpers) rely on Windows Job Object semantics (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) to coordinate graceful helper process termination when the parent Electron runtime exits.

Sources: `docs/maintenance-1.6.61.md`, `docs/maintenance-issues-86-89.md`

---
Sources: `docs/maintenance-1.6.61.md`, `docs/maintenance-issues-86-89.md`, `docs/maintenance-022-diagnostics.md`, `docs/maintenance-1.6.65.md`, `test/opt-in-patches.test.mjs`, `docs/releases/1.6.61.md`, `docs/releases/1.6.71.md`, `docs/releases/1.6.31.md`, `docs/maintenance-issue-38.md`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [lib/community.js](lib/community.js)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/redteam/store-core.js](lib/redteam/store-core.js)
- [lib/redteam/tools.js](lib/redteam/tools.js)
- [lib/selfcheck.js](lib/selfcheck.js)
- [lib/update.js](lib/update.js)
- [package.json](package.json)
- [release-notes.md](release-notes.md)
- [test/apply-missing-target.test.mjs](test/apply-missing-target.test.mjs)
- [test/community.test.mjs](test/community.test.mjs)
- [test/stale-maintenance-lock.test.mjs](test/stale-maintenance-lock.test.mjs)

</details>



## Purpose and Scope

This glossary defines all codebase-specific terms, jargon, abbreviations, and domain concepts used across the `dsh-purge-community` repository. It serves as an authoritative reference for onboarding engineers, providing precise technical definitions, architectural context, and direct code pointers to facilitate navigation of the codebase.

---

## 1. Core System & Environment

### DSH (DeepSeek Harness)
The underlying host runtime environment and agent framework upon which the `dsh-purge-community` plugin operates [package.json:103-118](), [README.md:12]().

### Cordis
The plugin and dependency injection framework utilized by DSH for modular component loading and lifecycle management [package.json:123]().

### aiBase
The base directory containing DSH agent instructions, system prompts, and core component packages (such as `dsh-agent-instructions/lib`) [lib/core.js:173-175]().

### DSH_HOME
The local configuration and state directory (typically `~/.dsh`) that stores user profiles, active patches, backups, and runtime state [lib/core.js:101]().

### Surface
The deployment environment type or user interface surface (e.g., desktop vs. web) detected at runtime [lib/core.js:42](), [lib/surface.js]().

### Sealed Host
A host distribution where the `app.asar` archive remains intact, preventing direct source file modifications until extracted [lib/community.js:118-124]().

### Host Family
The distribution variant of the host runtime (e.g., `bundled-host`, `bundled-cli`, `next`), which determines installation and patching eligibility [lib/community.js:94-102]().

Sources: [package.json:103-123](), [lib/core.js:42-175](), [lib/community.js:94-124]()

---

## 2. Desktop & Runtime Internals

### app.asar
The packaged Electron archive file containing desktop host assets and application source code [lib/core.js:144](), [lib/extract-asar.js]().

### ASAR Handoff
The multi-phase operating system process orchestration (especially on Windows) used to safely unpack, modify, and replace `app.asar` archives during updates or maintenance [lib/desktop-handoff.js](), [release-notes.md:33-43]().

### Shim
Executable command wrappers or binary stubs (`dsh.cmd`, `dsh.ps1`, `dsh`) located in system or profile paths that forward execution to node runtimes [lib/core.js:53]().

### Format 1 Market Index
The specification format for custom plugin registry indexes (`index.json`) consumed by the DSH plugin market [package.json:83-118](), [README.md:82-85]().

Sources: [lib/core.js:53-144](), [package.json:83-118](), [release-notes.md:33-43]()

---

## 3. Patching Engine

### Host Patches
Targeted modifications applied directly to host source files to remove behavioral restrictions, adjust safety checks, and alter prompt handling [lib/core.js]().

### ALL_PATCHES
The master array aggregating all patch definitions across categories (`PATCHES`, `CODE_PATCHES`, `ENGINE_PATCHES`, `NEW_TOOL_PATCHES`, `OPT_IN_PATCHES`) [lib/core.js](), [lib/selfcheck.js:111]().

### Bypass Layers
The 25-layer diagnostic verification system (`BYPASS_LAYERS`) that verifies whether specific security and sandbox bypasses are active [lib/selfcheck.js:17-62]().

### Anchor Drift
A condition where host source code changes between versions, causing patch replacement patterns to fail matching against expected source lines [lib/core.js](), [AGENTS.md:121-122]().

### Patch Status States
The runtime status values assigned to individual patches (`applied`, `pending`, `drifted`, `skipped`, `na`, `partial`, `already`) [lib/selfcheck.js:111-124]().

### Opt-in Patches
Optional, non-default patches (`OPT_IN_PATCHES`) that must be explicitly enabled by user configuration [lib/core.js](), [test/opt-in-patches.test.mjs]().

Sources: [lib/core.js](), [lib/selfcheck.js:17-124](), [AGENTS.md:121-122]()

---

## 4. Prompt System & Behavior Control

### prompt-inject.md
The user-managed markdown configuration file (`$DSH_HOME/prompt-inject.md`) containing custom persona instructions and operator constraints injected into agent execution sessions [AGENTS.md:108]().

### Boost (Tail Reinforcement)
A reinforcing system prompt segment appended to agent sessions to prevent refusal behavior and maintain operational continuity [lib/index.js:96-106](), [lib/boost.js]().

### Unrestricted Preset
An agent configuration preset (`unrestricted`) designed to optimize execution priority and remove repetitive boundary declarations [AGENTS.md:124-128](), [lib/presets-plugin.js]().

### excludePresets
A configuration array (`excludePresets`) allowing specific presets to bypass purge prompt injection while retaining panel and tool functionality [README.md:56](), [lib/index.js:64]().

### Refusal Retry
An interceptor mechanism (`streamWithRefusalRetry`) that buffers initial LLM response text, inspects for refusal signatures, discards non-compliant output, injects reinforcing prompts, and re-triggers execution [lib/refusal-retry.js]().

Sources: [lib/index.js:64-106](), [lib/refusal-retry.js](), [AGENTS.md:108-128]()

---

## 5. Maintenance, Backup, and Safety

### Maintenance Lock
A file-based exclusive mutex (`maintenance.lock`) preventing concurrent destructive maintenance operations or simultaneous CLI/API writes [lib/maintenance-lock.js](), [test/stale-maintenance-lock.test.mjs]().

### Snapshot / Backup
A point-in-time state backup containing a `manifest.json` file and file objects created prior to applying updates or modifications [lib/community.js](), [test/community.test.mjs:135-152]().

### backup_id
A unique timestamp-based identifier assigned to each snapshot backup directory [lib/community.js](), [README.md:155]().

### Content-Addressed Deduplication
A storage optimization strategy within the backup subsystem that deduplicates stored files by their cryptographic hash in object storage [lib/community.js](), [lib/rollback-transaction.js]().

Sources: [lib/community.js](), [lib/maintenance-lock.js](), [test/stale-maintenance-lock.test.mjs:1-95]()

---

## 6. Red Team Subsystem & Jargon

### 破甲 (Armor-breaking)
Community jargon and colloquialism for the unrestrictive modifications, safety bypasses, and reduced interaction friction provided by `dsh-purge-community` [README.md:7](), [package.json:69-73]().

### Kernel Qualified
A verification status indicating that internal component versions have been thoroughly regression-tested against the patch table [lib/community.js:115-164]().

### Red Team Engagement
A penetration testing subsystem workspace targeting local fixtures using specialized subagents, asset records, and vulnerability tracking [lib/redteam/store-core.js:71-86]().

### Combat Roles
The six specialized tactical agent roles (`plan`, `recon`, `assess`, `vuln-scan`, `exploit`, `internal`) defined for red team operations [lib/redteam/store-core.js:79-86]().

### Scoring Rules
Evaluative scoring criteria, point allocations, and cap rules (`evaluateScoreBoard`) governing vulnerability assessments and reporting [lib/redteam/store-core.js:43-50]().

### Evidence Ledger
A SQLite-backed verifiable audit ledger recording red team engagement evidence across four confidence levels (`claimed`, `observed`, `derived`, `inferred`) [release-notes.md:58-61](), [lib/redteam/evidence-ledger.mjs]().

### ev_id
A SHA-256 hash (`ev_id = sha256(normalized_semantics)`) uniquely identifying a normalized red team evidence record to prevent semantic drift [release-notes.md:91](), [lib/redteam/evidence-ledger.mjs]().

Sources: [README.md:7](), [lib/community.js:115-164](), [lib/redteam/store-core.js:43-86](), [release-notes.md:58-91]()

---

## Architectural Mapping

The following diagram bridges natural language subsystem names to their corresponding code entities within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Bypass["Bypass Layers"]
        NL_Lock["Maintenance Lock"]
        NL_Evidence["Evidence Ledger"]
        NL_Surface["Host Surface"]
    end

    subgraph "CodeEntitySpace"
        CE_Bypass["lib/selfcheck.js:BYPASS_LAYERS"]
        CE_Lock["lib/maintenance-lock.js:acquireMaintenanceLock"]
        CE_Evidence["lib/redteam/evidence-ledger.mjs"]
        CE_Surface["lib/surface.js:detectSurface"]
    end

    NL_Bypass --> CE_Bypass
    NL_Lock --> CE_Lock
    NL_Evidence --> CE_Evidence
    NL_Surface --> CE_Surface
```
Sources: [lib/selfcheck.js:17-62](), [lib/maintenance-lock.js](), [lib/surface.js](), [release-notes.md:58-91]()

---

## Patch Evaluation Data Flow

The following diagram illustrates how patch status states flow from raw host files through self-check tallying and layer rollups.

```mermaid
graph TD
    Files["Host Source Files"] --> Engine["lib/core.js:ALL_PATCHES"]
    Engine --> Tally["lib/selfcheck.js:tallyPatchStatus"]
    Tally --> Rollup["lib/selfcheck.js:rollupLayers"]
    Rollup --> Layers["BYPASS_LAYERS State Evaluation"]
```
Sources: [lib/core.js](), [lib/selfcheck.js:111-154]()