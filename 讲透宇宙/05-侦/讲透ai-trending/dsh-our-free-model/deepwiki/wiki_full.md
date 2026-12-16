# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [client.js](client.js)
- [feed/announcements.json](feed/announcements.json)
- [feed/manifest.json](feed/manifest.json)
- [index.js](index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



`dsh-our-free-model` is a plugin for the DeepSeek Harness (`dsh`) ecosystem that provides keyless access to frontier Large Language Models (LLMs) through free lanes, Kilo, the EAC co-paid lane, channel-pack accounts, and 76 aggregate providers [README.md:21-76](). Its primary purpose is to offer a seamless and unlimited experience for users to interact with advanced LLMs without requiring manual API keys or registration [README.md:21-27]().

For details on installation, settings options, and entrypoints, see [Getting Started & Configuration](#1.1). For details on the plugin manifest, provenance, and integrity checks, see [Plugin Manifest, Provenance & Integrity](#1.2).

## High-Level Architecture

The plugin extends the `dsh` runtime with backend services, a local forward listener, background probes, and a browser-side settings UI. It adheres to strict isolation rules (`adapter/kernel.js`) and operates across multiple transport rails [catalog/provenance.json:15-20]().

```mermaid
graph TD
    subgraph "DeepSeek Harness Host"
        DSH_CORE["dsh Core Kernel"]
        OFM_INDEX["index.js (Host Runtime)"]
        OFM_CLIENT["client.js (Browser UI)"]
        OFM_ADAPTER["FreeModelAdapter"]
        OFM_FORWARD["Forward & Relay Server"]
    end

    subgraph "Upstream Rails"
        ZEN["OpenCode Zen Gateway"]
        KILO["Kilo AI Public Gateway"]
        EAC["EAC Co-Paid Lane"]
        AGG["76 Aggregate Providers"]
    end

    DSH_CORE -- "Registers" --> OFM_INDEX
    OFM_INDEX -- "Exposes API" --> OFM_CLIENT
    OFM_INDEX -- "Registers LlmAdapter" --> OFM_ADAPTER
    OFM_INDEX -- "Starts HTTP Server" --> OFM_FORWARD
    OFM_ADAPTER -- "Queries" --> ZEN
    OFM_ADAPTER -- "Queries" --> KILO
    OFM_ADAPTER -- "Queries" --> EAC
    OFM_ADAPTER -- "Queries" --> AGG
```
Sources: [catalog/dsh-plugin.json:8-12](), [index.js:2-6]()

## Repository Layout

The codebase is organized into modular directories supporting the host runtime, core adapter logic, bundled channel packs, standalone binaries, and test harnesses:

*   `index.js`: Main host-side entry point containing routing, background sync loops, and SSE push hub [index.js:2-24]()
*   `client.js`: Browser-side bundle registering via `window.__ModuleLoader__` [client.js:21-25]()
*   `src/`: Core engine implementations including routing, adapters, recovery, and streaming logic [package.json:48-103]()
*   `packages/`: Standalone services and desktop wrappers (`packages/standalone`, `packages/desktop`)
*   `vendor/`: Vendored modules such as `vendor/channel-pack` and `vendor/magpie` [catalog/provenance.json:21-28](), [package.json:104-114]()
*   `worker/`: Cloudflare worker and Node host shims
*   `scripts/`: Automated testing, probes, and release scripts [scripts/test-all.mjs:1-14]()

Sources: [package.json:44-115]()

## Child Pages

- [Getting Started & Configuration](#1.1)
- [Plugin Manifest, Provenance & Integrity](#1.2)
- [Host Plugin Runtime (index.js)](#2)
  - [LLM Adapter & Model Catalog](#2.1)
  - [HTTP Transport & Stream Processing](#2.2)
    - [Stream Recovery & Truncation Handling](#2.2.1)
  - [Egress, Probing & Availability](#2.3)
  - [Local OpenAI/Anthropic-Compatible Forward Port](#2.4)
  - [Persistence, Stats & Push Channel](#2.5)
  - [Token Savers, RTK & Prompt Shaping](#2.6)
  - [Extensions, Picks & Routing Chains](#2.7)
- [Lanes & Providers](#3)
  - [Free Lane & Kilo Channel](#3.1)
  - [Aggregate Provider Registry](#3.2)
  - [Co-Paid Lane (EAC) & Vault](#3.3)
    - [Vault: Seals, Shards & Host Gating](#3.3.1)
    - [EAC Lane Protocol & Login](#3.3.2)
  - [Channel Pack (vendor/channel-pack)](#3.4)
    - [Account Pool, RPC & Credits](#3.4.1)
    - [Provider Adapters & Queue Rotation](#3.4.2)
    - [OpenAI Gateway Translation & Build](#3.4.3)
- [Gateway Worker](#4)
  - [Worker Request Handling & Node Shim](#4.1)
  - [Gateway Auth Gate & Dashboard](#4.2)
- [Browser UI (client.js)](#5)
  - [Settings Page & UI Components](#5.1)
  - [Announcements, Onboarding & Localization](#5.2)
- [Standalone Product (packages/standalone)](#6)
  - [Service, CLI & Management API](#6.1)
  - [Standalone React Console](#6.2)
  - [Channels Runtime & EAC Router in Standalone](#6.3)
  - [Standalone UI Build & Preview Tooling](#6.4)
- [Desktop App (packages/desktop)](#7)
  - [Tauri Shell, Build & Packaging](#7.1)
  - [Desktop Service Host, Splash & Updates](#7.2)
- [Magpie Engine & Model Workspace](#8)
  - [Engine Binary Build & Parts](#8.1)
  - [Engine Runtime & Policy](#8.2)
- [Distribution: Feed, Updater & Hot Reload](#9)
  - [Release Feed & Manifest Building](#9.1)
  - [Updater & Hot Reload](#9.2)
  - [Announcement Feed Backend](#9.3)
- [Testing, Probes & CI](#10)
  - [Test Suite Structure](#10.1)
  - [Live Probes](#10.2)
  - [Release Process & CI Workflows](#10.3)
  - [Design Notes, Plans & Verification Records](#10.4)
- [Glossary](#11)

Sources: [README.md:21-76](), [catalog/provenance.json:1-45]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [client.js](client.js)
- [docs/releases/v2.5.2.md](docs/releases/v2.5.2.md)
- [docs/releases/v2.5.8.md](docs/releases/v2.5.8.md)
- [docs/verification/2026-10-08-standalone-channels.md](docs/verification/2026-10-08-standalone-channels.md)
- [docs/verification/2026-10-09-standalone-model-browser.md](docs/verification/2026-10-09-standalone-model-browser.md)
- [docs/verification/2026-10-09-standalone-ui-phase1.md](docs/verification/2026-10-09-standalone-ui-phase1.md)
- [docs/verification/2026-10-10-image-pricing.md](docs/verification/2026-10-10-image-pricing.md)
- [docs/verification/2026-10-17-pr-review.md](docs/verification/2026-10-17-pr-review.md)
- [docs/verification/2026-10-18-v2.5.2-review.md](docs/verification/2026-10-18-v2.5.2-review.md)
- [docs/verification/images/standalone-fixture-warning.png](docs/verification/images/standalone-fixture-warning.png)
- [docs/verification/images/standalone-live-channels.png](docs/verification/images/standalone-live-channels.png)
- [feed/announcements.json](feed/announcements.json)
- [index.js](index.js)
- [package.json](package.json)
- [packages/standalone/README.md](packages/standalone/README.md)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



This page details how to install, configure, and bootstrap the `dsh-our-free-model` plugin across the `dsh` host environment, standalone CLI services, and desktop shells. It covers plugin installation manifests, `settings.json` host configurations, `distribution=managed` mode semantics, locales, icons, TypeScript type-checking definitions, line-normalization integrity rules, and standalone/desktop execution entrypoints.

Sources:
* [README.md:1-76]()
* [package.json:1-159]()

---

## 1. Installation & Plugin Manifests (`dsh`)

The plugin mounts into the DeepSeek Harness (`dsh`) runtime via Cordis injection descriptors declared in `package.json` [package.json:125-134]() and patched via `cordis.patch.yml` [cordis.patch.yml:1-8](). 

The package exports define standard entry points for host and client boundaries [package.json:16-21]():
* `.` -> `index.js` (Host-side Cordis service entry)
* `./client` -> `client.js` (Browser UI bundle loaded via `ModuleLoader`)
* `./locale/*.json` -> Localization dictionary files

### Diagram: Host and Client Initialization Flow
```mermaid
graph TD
    A["dshHostRuntime"] --> B["ReadPackageJson"]
    B --> C["cordisPatchYml"]
    C --> D["InsertOurFreeModelPlugin"]
    D --> E["LoadHostEntryIndexJs"]
    D --> F["RegisterClientModuleClientJs"]
    E --> G["InitializeContextCtcLLM"]
    F --> H["ModuleLoaderLoadClientBundle"]
```
Sources:
* [package.json:16-21]()
* [cordis.patch.yml:1-8]()
* [index.js:74-116]()
* [client.js:21-25]()

---

## 2. Configuration & `settings.json` Options

The plugin runtime reads configurations from local store files managed by `src/store.js` [src/store.js:1-1]() and `dsh` storage layers under the data directory (`~/.dsh/our-free-model` or `OFM_HOME`) [packages/standalone/README.md:29-41]().

Key configuration options include:
* `forwardKey`: API key generated for the local OpenAI-compatible forward port (`src/forward.js`) [packages/standalone/README.md:35-36]().
* `standaloneLanEnabled` & `standaloneLanPort`: Controls local area network relay forwarding (`0.0.0.0` binding) [packages/standalone/README.md:44-70]().
* `distribution`: Determines whether the plugin manages its own updates (`self`) or delegates to an external pack manager (`managed`) [index.js:121-135]().

Sources:
* [src/store.js]()
* [src/forward.js]()
* [packages/standalone/README.md:29-82]()

---

## 3. Distribution Modes: `self` vs. `managed`

The host entry point checks the distribution ownership to prevent file corruption from dual writers (`src/updater.js` and external pack managers) [index.js:121-135]().

```mermaid
graph TD
    A["PluginBootstrap"] --> B["CheckInstallationIsManaged"]
    B -- "Managed Mode" --> C["DisableSelfUpdaterAndHotReload"]
    B -- "Self Mode" --> D["EnableInAppUpdaterAndFeed"]
    C --> E["RelyOnExternalPackManager"]
    D --> F["PerformAtomicReplaceAndReload"]
```
Sources:
* [index.js:121-135]()
* [src/updater.js]()
* [src/reload.js]()

---

## 4. Standalone & Desktop Install Entrypoints

Beyond running as a `dsh` plugin, `dsh-our-free-model` provides standalone service and desktop application entry points for headless or native deployments:

* **Standalone Service (`packages/standalone`)**: Executed via CLI scripts (`packages/standalone/cli.mjs`) [packages/standalone/README.md:1-25](), providing a standalone HTTP service, management API (`/api/management/*`), React console frontend, and local channels runtime without requiring Cordis or DSH host credentials.
* **Desktop App (`packages/desktop`)**: Tauri v2 desktop shell (`packages/desktop`) wrapping the standalone service with custom window chrome, OS titlebars (`ui/titlebar.js`), background process spawning (`service-host.mjs`), and updater integrations.

### Diagram: Standalone and Desktop Architecture
```mermaid
graph TD
    A["DesktopTauriShellPackagesDesktop"] --> B["ServiceHostMjs"]
    B --> C["StandaloneCliMjsPackagesStandalone"]
    C --> D["ManagementApiEndpoints"]
    C --> E["LocalOpenAiForwardServer"]
    C --> F["ChannelsRuntimePool"]
```
Sources:
* [package.json:23-33]()
* [packages/standalone/README.md:1-41]()

---

## 5. Locales, Icons, and TypeScript Configuration

### Locales & Icons
Localization dictionaries are stored under `locale/` (e.g., `locale/en.json`, `locale/zh.json`) and exported through package subpaths [package.json:20](). The visual badge is defined by `icon.svg` [README.md:2]().

### TypeScript Configuration
Type-checking is enforced via `tsconfig.json` [package.json:41](), targeting modern ECMAScript environments under NodeNext module resolution.

```mermaid
graph TD
    A["TsConfigJson"] --> B["TypecheckScript"]
    B --> C["TscNoEmit"]
    C --> D["AdapterDirectoryValidation"]
    C --> E["StrictTypeCheckingChecks"]
```
Sources:
* [package.json:41]()
* [locale/en.json]()
* [locale/zh.json]()
* [icon.svg]()

---

## 6. Line Normalization & Integrity (`.gitattributes`)

To ensure reproducible SHA-256 integrity digests across different operating systems (critical for in-app updates and manifest verification), `.gitattributes` enforces strict LF normalization for text files [README.md:1-15]().

```mermaid
graph TD
    A["GitCheckoutOrCommit"] --> B["DotGitAttributes"]
    B --> C["EnforceTextEolLf"]
    C --> D["DeterministicSha256Digests"]
    D --> E["UpdaterIntegrityVerification"]
```
Sources:
* [.gitattributes]()
* [README.md:1-15]()

---

# Page: Plugin Manifest, Provenance & Integrity

# Plugin Manifest, Provenance & Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [feed/manifest.json](feed/manifest.json)
- [package-lock.json](package-lock.json)

</details>



This page details the core metadata files that define the `dsh-our-free-model` plugin: `catalog/dsh-plugin.json`, `catalog/provenance.json`, and `catalog/integrity.json`. These files are crucial for the plugin's identification, verification, and proper functioning within the DSH ecosystem. We will also cover the DSH Standard schema, the adapter isolation rule, SHA-256 line-ending normalization, and package exports.

## Plugin Manifest (`catalog/dsh-plugin.json`)

The `catalog/dsh-plugin.json` file is the primary manifest for the `dsh-our-free-model` plugin [catalog/dsh-plugin.json:1-24](). It adheres to the DSH Plugin Manifest Community Draft v0.15 schema [catalog/dsh-plugin.json:2](). This file provides essential metadata about the plugin, including its identifier, version, entry points, and licensing information.

Key fields in `catalog/dsh-plugin.json` include:
*   `$schema`: Specifies the JSON schema used for validation [catalog/dsh-plugin.json:2]().
*   `manifestVersion`: Indicates the version of the manifest schema being used (`0.15`) [catalog/dsh-plugin.json:3]().
*   `id`: A unique identifier for the plugin (`dev.ebony-vinyl.dsh-our-free-model`) [catalog/dsh-plugin.json:4]().
*   `name`: The human-readable name of the plugin (`dsh-our-free-model`) [catalog/dsh-plugin.json:5]().
*   `version`: The current version of the plugin (`2.8.5`) [catalog/dsh-plugin.json:6]().
*   `facets.host.entry`: Specifies the main entry point for the host-side runtime, which is `index.js` [catalog/dsh-plugin.json:9]().
*   `facets.host.apiVersion`: The API version expected by the host runtime (`v1alpha1`) [catalog/dsh-plugin.json:10]().
*   `license`: The license under which the plugin is distributed (`MIT`) [catalog/dsh-plugin.json:13]().
*   `source`: Contains information about the plugin's source repository and revision [catalog/dsh-plugin.json:14-17]().
*   `x-ecosystem-packaging`: An extension field providing packaging-related metadata, such as `adapterIsolation`, `managedInstallation`, `integrityRecord`, and `provenance` [catalog/dsh-plugin.json:18-23]().

### DSH Standard Schema & Adapter Isolation

The plugin manifest is validated against the DSH schema repository [catalog/dsh-plugin.json:2](). Within `x-ecosystem-packaging`, the `adapterIsolation` field explicitly enforces that `adapter/kernel.js` is the sole module permitted to import `@deepseek-ai/*` packages [catalog/dsh-plugin.json:19](). This isolation constraint is checked programmatically by `scripts/catalog-test.mjs` [catalog/dsh-plugin.json:19]().

```mermaid
graph TD
    A["catalog/dsh-plugin.json"] --> B["$schema: dsh-plugin-0.15.schema.json"]
    A --> C["id: dev.ebony-vinyl.dsh-our-free-model"]
    A --> D["facets.host.entry: index.js"]
    A --> E["x-ecosystem-packaging"]
    E --> F["adapterIsolation: adapter/kernel.js"]
    F --> G["scripts/catalog-test.mjs"]
    G -- "Enforces Rule" --> H["adapter/kernel.js"]
```
Sources:
*   [catalog/dsh-plugin.json:1-24]()
*   [catalog/provenance.json:15-20]()

## Provenance Record (`catalog/provenance.json`)

The `catalog/provenance.json` file provides a detailed audit trail of the plugin's origin, licensing, upstream runtime contracts, vendored components, and distribution characteristics [catalog/provenance.json:1-45]().

Key sections in `catalog/provenance.json` include:
*   `subject`: Mirrors core metadata including `id`, `name`, `version` (`2.8.5`), `sourceRepository`, and `sourceRevision` [catalog/provenance.json:2-8]().
*   `license`: Details the SPDX identifier (`MIT`), copyright notice, and notes on standardization [catalog/provenance.json:9-14]().
*   `upstreamRuntime`: Documents the `@deepseek-ai/dsh-llm` package dependency, naming `adapter/kernel.js` as the `isolationFile` and defining its fallback contract [catalog/provenance.json:15-20]().
*   `vendoredChannelPack`: Tracks the vendored multi-account channel pack at `vendor/channel-pack/pack.js`, noting its upstream revision and its independent fiber composition [catalog/provenance.json:21-28]().
*   `distribution`: Covers `selfUpdate`, `announcementFeed`, and `managedInstallation` flags [catalog/provenance.json:29-33]().
*   `integrity`: Points to `feed/manifest.json` and `catalog/integrity.json` using `sha256` hashing and LF normalization [catalog/provenance.json:34-39]().
*   `mojobox`: Catalog integration metadata [catalog/provenance.json:40-44]().

### Provenance Structure and Component Flow
```mermaid
graph TD
    A["catalog/provenance.json"] --> B["subject: dev.ebony-vinyl.dsh-our-free-model"]
    A --> C["upstreamRuntime: adapter/kernel.js"]
    A --> D["vendoredChannelPack: vendor/channel-pack/pack.js"]
    A --> E["distribution: selfUpdate/managed"]
    A --> F["integrity: catalog/integrity.json"]
    C --> G["@deepseek-ai/dsh-llm"]
    D --> H["AccountPool & Adapters"]
    F --> I["feed/manifest.json"]
```
Sources:
*   [catalog/provenance.json:1-45]()

## Integrity Record (`catalog/integrity.json`) & SHA-256 Normalization

The `catalog/integrity.json` (and its counterpart `feed/manifest.json`) catalogs every file included in the plugin package along with its byte size and cryptographic `sha256` hash [catalog/integrity.json:1-407, feed/manifest.json:1-214](). 

### SHA-256 LF Normalization

To ensure deterministic hash verification across diverse host platforms (such as Windows versus Linux/macOS), all files undergo Line Feed (LF) normalization prior to digest calculation [catalog/provenance.json:38](). This matches git blob storage rules configured via `.gitattributes` (`* text=auto eol=lf`) [catalog/provenance.json:38]().

```mermaid
graph TD
    A["Raw Source Files"] --> B["LF Normalization"]
    B --> C["SHA-256 Hashing Engine"]
    C --> D["catalog/integrity.json"]
    D --> E["src/updater.js"]
    E -- "Verifies Payload" --> F["Host Plugin Runtime"]
```
Sources:
*   [catalog/integrity.json:1-10]()
*   [catalog/provenance.json:34-39]()
*   [feed/manifest.json:1-15]()

## Package Configuration & Exports (`package.json`)

The package manifest (`package.json`) governs development dependencies, peer dependencies on upstream DSH packages (such as `@deepseek-ai/cordis`, `@deepseek-ai/dsh-llm`, and `@deepseek-ai/schemastery`), engine constraints, and module structure [package-lock.json:11-27]().

Sources:
*   [package-lock.json:1-28]()

---

# Page: Host Plugin Runtime (index.js)

# Host Plugin Runtime (index.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [index.js](index.js)
- [scripts/egress-test.mjs](scripts/egress-test.mjs)
- [scripts/pack-standalone.mjs](scripts/pack-standalone.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)
- [src/egress.js](src/egress.js)
- [src/store.js](src/store.js)

</details>



This page provides a high-level overview of the host-side entry point for the plugin, implemented in `index.js` [index.js:1-24](). The host runtime initializes the plugin environment, registers adapters and HTTP routes under `/api/our-free-model`, manages durability through `JsonStore` [src/store.js:36-36](), and coordinates background synchronization and Server-Sent Events (SSE) dispatch via `createPushHub` [index.js:51-51]().

## Initialization and Cordis Context

The plugin entry point exports an `apply(ctx, config)` function that mounts the plugin onto the DSH host kernel [index.js:122-122](). To ensure compatibility across different kernel compositions, the plugin declares a minimal dependency requirement in `inject` [index.js:116-116](). Optional services like the web server or timer mixins are accessed opportunistically to prevent headless environments from failing initialization [index.js:98-115]().

The runtime also determines its distribution mode via `installationIsManaged()` [index.js:49-49](), separating `self`-managed plugin updates from `managed` enterprise packs where file ownership is external [index.js:124-135]().

Sources:
- [index.js:1-24]()
- [index.js:49-49]()
- [index.js:98-115]()
- [index.js:116-116]()
- [index.js:122-122]()
- [index.js:124-135]()
- [src/store.js:36-36]()

## Architectural Component Mapping

The following diagram associates natural language system roles with their concrete code entities within the host runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostEntry["Host Entry Point"]
        ModelRegistry["Model Adapter"]
        DataStore["Persistent Storage"]
        EgressOutlet["Egress Proxy Relay"]
        ForwardListener["OpenAI Compatible Forwarder"]
    end

    subgraph "Code Entity Space"
        CodeIndex["index.js: apply(ctx)"]
        CodeAdapter["src/adapter.js: FreeModelAdapter"]
        CodeStore["src/store.js: JsonStore"]
        CodeEgress["src/egress.js: egressFetch"]
        CodeForward["src/forward.js: startForwardServer"]
    end

    HostEntry --> CodeIndex
    ModelRegistry --> CodeAdapter
    DataStore --> CodeStore
    EgressOutlet --> CodeEgress
    ForwardListener --> CodeForward

    style HostEntry fill:#fff,stroke:#333,stroke-width:2px
    style ModelRegistry fill:#fff,stroke:#333,stroke-width:2px
    style DataStore fill:#fff,stroke:#333,stroke-width:2px
    style EgressOutlet fill:#fff,stroke:#333,stroke-width:2px
    style ForwardListener fill:#fff,stroke:#333,stroke-width:2px
    style CodeIndex fill:#fff,stroke:#333,stroke-width:2px
    style CodeAdapter fill:#fff,stroke:#333,stroke-width:2px
    style CodeStore fill:#fff,stroke:#333,stroke-width:2px
    style CodeEgress fill:#fff,stroke:#333,stroke-width:2px
    style CodeForward fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [index.js:1-24]()
- [src/store.js:36-36]()
- [src/egress.js:8-10]()
- [src/forward.js:37-37]()

## Sub-Topics and Child Links

The host plugin runtime delegates specialized domains to dedicated modules and child documentation pages:

- **LLM Adapter & Model Catalog**: See [LLM Adapter & Model Catalog](#2.1) for details on `FreeModelAdapter`, duck-typed `LlmAdapter` methods (`listModels`, `resolveModel`, `prepareCall`, `stream`), catalog discovery in `src/catalog.js`, and attribution handles in `adapter/kernel.js` [index.js:33-35]().
- **HTTP Transport & Stream Processing**: See [HTTP Transport & Stream Processing](#2.2) for transport helpers in `src/http.js`, SSE parsing via `src/stream.js`, wire formats in `src/upstream.js`, message projections in `src/messages.js`, and stream recovery mechanisms [index.js:39-41]().
- **Egress, Probing & Availability**: See [Egress, Probing & Availability](#2.3) for proxy routing in `src/egress.js`, availability checks in `src/probe.js`, and free-pool management [index.js:36-40]().
- **Local OpenAI/Anthropic-Compatible Forward Port**: See [Local OpenAI/Anthropic-Compatible Forward Port](#2.4) for local server routing, request diagnostics, and LAN relay handling implemented in `src/forward.js` [index.js:37-37]().
- **Persistence, Stats & Push Channel**: See [Persistence, Stats & Push Channel](#2.5) for durable state managed by `JsonStore` in `src/store.js`, usage dashboards, heatmap analytics, and SSE event streaming via `createPushHub` [index.js:34-51]().
- **Token Savers, RTK & Prompt Shaping**: See [Token Savers, RTK & Prompt Shaping](#2.6) for payload optimization pipelines, RTK tool-output compaction, and prompt family transformations located in `src/token-saver/` [index.js:57-58]().
- **Extensions, Picks & Routing Chains**: See [Extensions, Picks & Routing Chains](#2.7) for extension management in `src/extensions.js`, fallback chain execution in `src/combos.js`, and error classification in `src/route/classify.js` [index.js:48-65]().

Sources:
- [index.js:33-65]()
- [src/store.js:36-36]()

## Runtime Flow and Control Boundaries

The following sequence outlines how incoming requests interact with the core runtime components:

```mermaid
graph TD
    subgraph "Control Flow"
        ClientReq["Incoming API Request"] --> RouterCheck["HTTP Router /api/our-free-model"]
        RouterCheck --> StoreAccess["JsonStore State Read/Write"]
        RouterCheck --> EgressProxy["egressFetch Proxy Outlet"]
        EgressProxy --> UpstreamService["Upstream AI Provider"]
    end

    style ClientReq fill:#fff,stroke:#333,stroke-width:2px
    style RouterCheck fill:#fff,stroke:#333,stroke-width:2px
    style StoreAccess fill:#fff,stroke:#333,stroke-width:2px
    style EgressProxy fill:#fff,stroke:#333,stroke-width:2px
    style UpstreamService fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [index.js:1-24]()
- [src/store.js:36-36]()
- [src/egress.js:8-10]()

---

# Page: LLM Adapter & Model Catalog

# LLM Adapter & Model Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [scripts/aggregate-wiring-test.mjs](scripts/aggregate-wiring-test.mjs)
- [scripts/lib/fake-kernel.mjs](scripts/lib/fake-kernel.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [scripts/registry-test.mjs](scripts/registry-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/aggregate.js](src/aggregate.js)
- [src/catalog.js](src/catalog.js)
- [src/core.js](src/core.js)
- [src/providers/registry.json](src/providers/registry.json)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)

</details>



This page details the implementation of the `FreeModelAdapter` duck-typed interface within the `dsh-our-free-model` plugin. It covers how the plugin interacts with the DeepSeek Harness (DSH) kernel to provide LLM capabilities, manage model catalogs, handle channels, control effort/thinking intensity, execute model request/response combos, and manage kernel attribution.

## FreeModelAdapter: Duck-Typed LlmAdapter

The `FreeModelAdapter` class [src/adapter.js:94-1049]() serves as the primary interface between the `dsh-our-free-model` plugin and the DSH kernel's LLM harness. It is "duck-typed" because it structurally satisfies the `LlmAdapter` contract by implementing the required methods, rather than inheriting from a specific base class. This design choice allows the plugin to be compatible with multiple kernel versions without being pinned to a particular one [src/adapter.js:4-8]().

The adapter publishes two routes for model selection: `our-free-model` (`ROUTE_MAIN`) for models available on the current egress, and `our-free-model-region` (`ROUTE_REGION`) for models that are region-limited and might be unavailable depending on the user's egress [src/adapter.js:9-15,78-85](). A group with no models is dropped from the picker by the client [src/adapter.js:13-16]().

The `FreeModelAdapter` constructor takes a `dependencies` object containing functions to access plugin state (catalog, membership, settings, attribution user agent), resolve image references, and record usage and turn data [src/adapter.js:95-106]().

### Core LlmAdapter Methods & Data Flow

```mermaid
graph TD
    A[DSH Kernel Client] -->|listModels resolveModel prepareCall stream| B(FreeModelAdapter)
    B --> C{providerRetryPolicy}
    B --> D{listModels}
    B --> E{resolveModel}
    B --> F{prepareCall}
    B --> G{stream}

    D --> H[src/catalog.js]
    E --> H
    F --> I[State Snapshot]
    G --> J[src/upstream.js]
    G --> K[src/messages.js]
    G --> L[src/http.js]
    G --> M[src/eac.js]
    G --> N[src/kilo.js]
    G --> O[src/aggregate.js]
    G --> P[src/stream.js]
    G --> Q[src/effort.js]
    G --> R[src/recovery.js]
    G --> S[src/combos.js]

    subgraph FreeModelAdapter Execution Domain
        H
        I
        J
        K
        L
        M
        N
        O
        P
        Q
        R
        S
    end
Sources: [src/adapter.js:4-1049]()
```
**Diagram: FreeModelAdapter Control and Data Flow**

Sources: [src/adapter.js:1-1049]()

## Model Catalog & src/catalog.js

The model catalog layers upstream model listings (`/inference/v1/models`) with vetted local capability definitions (context windows, vision, reasoning options) [src/catalog.js:4-10](). 

### Catalog Resolution and Filtering Rules
* **Always Free Ids**: `ALWAYS_FREE` includes identifiers like `big-pickle`, `union-alpha`, and `space-bunny-free` which may not carry the `-free` suffix in raw listings [src/catalog.js:16-24]().
* **Local Capabilities**: `CAPABILITIES` maps regex patterns (e.g., /^mimo/, /^nemotron/, /^deepseek/) to capability defaults like `vision`, `reasoning`, `contextWindow`, and `maxOutput` [src/catalog.js:53-64]().
* **Per-Id Overrides**: `FREE_ID_OVERRIDES` specifies exact configurations matching `models.dev` opencode metadata (e.g., `deepseek-v4.1-flash-free`, `glm-5.3-flash-free`), defining explicit `efforts`, `effortDefault`, and reasoning patch maps [src/catalog.js:110-150]().

```mermaid
graph TD
    A[/inference/v1/models Upstream Listing] --> B{buildCatalog}
    B --> C{isFreeLane check}
    C -->|Valid Free Model| D{Lookup FREE_ID_OVERRIDES}
    C -->|Fallback Match| E{Lookup CAPABILITIES patterns}
    D --> F[Merge Window, Vision, Reasoning & Effort Menus]
    E --> F
    F --> G[Normalized Catalog Entry Array]
Sources: [src/catalog.js:1-909]()
```
**Diagram: Catalog Building & Override Resolution**

Sources: [src/catalog.js:1-909]()

## Channels (`src/channel.js`)

Async streams and callback sources are bridged using single-producer/single-consumer channels.
* `push(value)`: Enqueues values or signals termination via `undefined`/`Error` [src/channel.js:22-28]().
* `read()`: Yields async iterator chunks safely without dropping frames [src/channel.js:29-38]().

Sources: [src/channel.js:1-40]()

## Effort and Thinking Intensity (`src/effort.js`)

Reasoning levels are mapped to explicit token ceilings and request body patches:
* **Levels**: Defined via `LEVELS` (e.g., `light`, `balanced`, `deep`) with specific token ceilings [src/effort.js:33-37]().
* **Budget Computation**: `budgetFor()` computes the execution budget based on model `maxOutput`, requested limits, and thinking constraints [src/effort.js:72-107]().
* **Effort Patches**: `effortPatchFor()` constructs the JSON merge patch for models supporting upstream `reasoning_effort` fields [src/effort.js:180-258]().

Sources: [src/effort.js:1-258]()

## Combos & Fallback Chains (`src/combos.js`, `src/adapter.js`)

Combos chain multiple model routes together under fallback policies. 
* **Candidate Silence Watchdog**: `nextOrSilence()` bounds pre-commit response wait times using `CHAIN_SILENCE_MS` (25,000ms) to detect silent upstream failures before deltas are emitted [src/adapter.js:38-76]().
* **Chain Execution**: `comboChain` coordinates cascading model fallbacks when primary targets issue rate limits or network errors [src/adapter.js:31]().

Sources: [src/adapter.js:31-76](), [src/combos.js:1-150]()

## Kernel Attribution (`adapter/kernel.js`)

`adapter/kernel.js` encapsulates all interactions with `@deepseek-ai/*` packages, adhering strictly to the ecosystem isolation rule [adapter/kernel.js:4-9]().
* `resolveAttributionUserAgent()` dynamically imports `@deepseek-ai/dsh-llm` to extract standard telemetry headers, falling back gracefully to defaults if the module is missing [adapter/kernel.js:40-51]().

Sources: [adapter/kernel.js:1-51](), [adapter/dsh-llm.d.ts:1-11]()

---

# Page: HTTP Transport & Stream Processing

# HTTP Transport & Stream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [docs/oc-free-transport.md](docs/oc-free-transport.md)
- [scripts/bun-fetch-test.mjs](scripts/bun-fetch-test.mjs)
- [scripts/free-lane-compat-test.mjs](scripts/free-lane-compat-test.mjs)
- [scripts/free-lane-wire-test.mjs](scripts/free-lane-wire-test.mjs)
- [scripts/oc-free-live-test.mjs](scripts/oc-free-live-test.mjs)
- [scripts/projection-test.mjs](scripts/projection-test.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [scripts/stable-session-test.mjs](scripts/stable-session-test.mjs)
- [scripts/standalone-test.mjs](scripts/standalone-test.mjs)
- [scripts/wire-tool-alias-test.mjs](scripts/wire-tool-alias-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/bun-fetch.js](src/bun-fetch.js)
- [src/core/completion.js](src/core/completion.js)
- [src/http.js](src/http.js)
- [src/messages.js](src/messages.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)
- [src/upstream.js](src/upstream.js)

</details>



This page provides a high-level architectural overview of HTTP transport, wire formatting, SSE stream processing, and message projection within the `dsh-our-free-model` plugin. It bridges outbound request dispatching (`src/http.js`, `src/upstream.js`, `src/bun-fetch.js`), stream decoding and DSML scrubbing (`src/stream.js`), multi-wire message projections (`src/messages.js`), and stream recovery mechanisms.

For deep technical details on bounded continuations, reasoning checkpoints, and truncation probes, see [Stream Recovery & Truncation Handling](#2.2.1).

---

## Outbound HTTP & Failure Classification (`src/http.js`)

All outbound HTTP communications to the upstream Zen Gateway use helper functions in `src/http.js` and `src/egress.js`. The `CODE` vocabulary defines harness-neutral failure codes [src/http.js:29-51]() aligned with the `llm` package error types. When gateways return error envelopes or status codes, `classifyFailure` [src/http.js:91-126]() converts them into typed `UpstreamError` instances [src/http.js:53-60]().

Key failure categories include:
- `CODE.region` (`REGION_BLOCKED`): Triggered by `RegionError` or country-exclusion messages [src/http.js:107-109]().
- `CODE.quota` (`RATE_LIMIT`): Triggered by 429 status or `FreeUsageLimitError` [src/http.js:113-115]().
- `CODE.transport` (`TRANSPORT`): Triggered by signature mismatches or request body modifications in transit [src/http.js:122-126]().
- `CODE.exhausted` (`QUOTA_EXHAUSTED`): Triggered by insufficient quota errors [src/http.js:110-112]().

Additionally, `transportCause` [src/http.js:75-88]() walks error cause chains up to three depths to extract socket-level facts (such as `ENOTFOUND` or `ECONNRESET`) to make fetch failures fully explainable in diagnostic logs.

```mermaid
graph TD
    A[Outbound Request] --> B[Zen Gateway Response]
    B --> C{HTTP Status & Payload}
    C -- "401/403 & signature mismatch" --> D[UpstreamError: CODE.transport]
    C -- "RegionError" --> E[UpstreamError: CODE.region]
    C -- "429 / FreeUsageLimitError" --> F[UpstreamError: CODE.quota]
    C -- "insufficient_quota" --> G[UpstreamError: CODE.exhausted]
    C -- "Other 4xx/5xx" --> H[UpstreamError: CODE.server or CODE.client]

    subgraph classifyFailure [src/http.js Failure Classification]
        C
        D
        E
        F
        G
        H
    end

    style classifyFailure fill:none,stroke:#333,stroke-width:2px
```
**Title: HTTP Failure Classification Routing**
Sources: [src/http.js:29-126]()

---

## Wire Formats & Bun Fetch Transport (`src/upstream.js`, `src/bun-fetch.js`)

The plugin supports multiple upstream wire protocols determined by `endpointFor` and `wireFor` [src/upstream.js:116-119]():
- `chat`: OpenAI Chat Completions endpoint (`/inference/openai/v1/chat/completions`) [scripts/free-lane-wire-test.mjs:66]().
- `responses`: OpenAI Responses endpoint (`/inference/openai/v1/responses`) [scripts/free-lane-wire-test.mjs:67]().
- `messages`: Anthropic Messages endpoint (`/inference/anthropic/v1/messages?beta=true`) [scripts/free-lane-wire-test.mjs:68]().

For environments or execution modes requiring isolated runtime runtimes, `bunFetch` in `src/bun-fetch.js` spawns a minimal embedded Bun worker subprocess (`workerPath`) communicating over stdin/stdout pipes to execute HTTP fetches without leaking credentials or external proxies [src/bun-fetch.js:55-111]().

```mermaid
graph TD
    A[Adapter Request] --> B[src/upstream.js wireFor / endpointFor]
    B --> C{Wire Type}
    C -- "chat" --> D[/inference/openai/v1/chat/completions]
    C -- "responses" --> E[/inference/openai/v1/responses]
    C -- "messages" --> F[/inference/anthropic/v1/messages]
    
    D & E & F --> G[src/bun-fetch.js bunFetch]
    G --> H[Embedded Bun Worker Subprocess]
    H --> I[Upstream Zen Gateway]

    subgraph TransportPipeline [Upstream Transport Dispatch]
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end

    style TransportPipeline fill:none,stroke:#333,stroke-width:2px
```
**Title: Upstream Wire Dispatch and Fetch Transport**
Sources: [src/upstream.js:116-119](), [src/bun-fetch.js:55-111](), [scripts/free-lane-wire-test.mjs:66-68]()

---

## SSE Stream Processing & DSML Scrubbing (`src/stream.js`)

The `src/stream.js` module parses provider Server-Sent Events (SSE) and projects them into the harness `StreamChunk` format using a block-indexed protocol (`block-start`, deltas, `block-end`) [src/stream.js:4-9]().

To counteract internal DeepSeek v4-family control markup leakage, `createDsmlScrubber` inspects text streams and buffers partial `<｜DSML｜…>` token sequences until subsequent deltas resolve or drop them [src/stream.js:31-57](). The `BlockSink` class manages open text, reasoning, and tool call blocks, allocating stable tool call IDs via `mintToolCallId` when providers stream arguments without an initial identifier [src/stream.js:59-151]().

```mermaid
graph TD
    A[Upstream SSE Stream] --> B[SSE Event Parser]
    B --> C{Event Payload Type}
    
    C -- "Reasoning Delta" --> D[BlockSink Reasoning Block]
    C -- "Text Delta" --> E[createDsmlScrubber.push]
    E --> F[BlockSink Text Block]
    C -- "Tool Call Delta" --> G[mintToolCallId / toolKey]
    G --> H[BlockSink Tool Call Block]
    C -- "Usage / Finish" --> I[finishReason & Token Accounting]

    D & F & H & I --> J[StreamChunk Output to Harness]

    subgraph streamJs [src/stream.js Processing Pipeline]
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style streamJs fill:none,stroke:#333,stroke-width:2px
```
**Title: SSE Stream Processing and Block Sink Flow**
Sources: [src/stream.js:4-151](), [src/stream.js:400-449]()

---

## Message Projection & Tool Pairing Repair (`src/messages.js`)

Because upstream gateways strictly enforce pairing constraints between tool calls and their results, `src/messages.js` provides projectors and repair utilities [src/messages.js:1-148](). 

The `repairToolPairing` function scans conversation histories to eliminate common protocol violations that would otherwise trigger upstream HTTP 400 errors across sessions [src/messages.js:90-148](). It handles both pre-V4 `tool-result` wrapper blocks inside `user` messages and V4 first-class `tool` messages [src/messages.js:65-78]().

```mermaid
graph TD
    A[Raw Kernel Messages] --> B[repairToolPairing]
    B --> C{Message Vocabulary Check}
    C -- "Orphaned Tool Calls" --> D[Strip Dead Calls / Preserve Text]
    C -- "Unanswered Results" --> E[Filter Out Unmatched Results]
    C -- "Valid Pairs" --> F[Retain Complete Tool Turn]
    
    D & E & F --> G{Target Wire Formatter}
    G -- "toChatMessages" --> H[OpenAI Chat Wire]
    G -- "toResponseInput" --> I[OpenAI Responses Wire]
    G -- "toClaudeMessages" --> J[Anthropic Messages Wire]

    subgraph messagesJs [src/messages.js Projection & Repair]
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style messagesJs fill:none,stroke:#333,stroke-width:2px
```
**Title: Message Projection and Tool Pairing Repair**
Sources: [src/messages.js:65-148]()

---

## Stream Recovery & Truncation Handling

When upstream models exhaust their output token limits or stop prematurely after emitting extensive reasoning without text, the plugin engages bounded recovery routines (`src/recovery.js`). 

For complete details on reasoning checkpoints, recovery prompt injection, timeout bounds, and truncation probes, refer to [Stream Recovery & Truncation Handling](#2.2.1) and `docs/issue-12-recovery.md`.

Sources: [src/recovery.js:1-127](), [docs/issue-12-recovery.md:1-233]()

---

# Page: Stream Recovery & Truncation Handling

# Stream Recovery & Truncation Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [scripts/probes/long-think-truncation.mjs](scripts/probes/long-think-truncation.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [scripts/truncation-test.mjs](scripts/truncation-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)

</details>



This page covers the technical implementation of stream recovery, truncation detection, argument repair, reasoning checkpoints, and bounded continuation mechanisms in the `dsh-our-free-model` plugin. It details how upstream SSE streams that experience sudden end-of-file (EOF) truncation during prolonged reasoning, or argument corruption under output ceilings, are safely handled without failing the entire logical turn or risking infinite request loops.

Sources: `docs/issue-12-recovery.md`, `src/recovery.js`, `src/stream.js`, `src/adapter.js`

---

## 1. Core Recovery Architecture (`src/recovery.js`)

Upstream models—particularly deep-reasoning variants—can experience sudden transport disconnection or natural EOF before generating any user-facing text or tool calls, having spent the entire token allocation on internal thinking blocks. To handle this, `src/recovery.js` implements a stateless policy engine and checkpointer that evaluates whether a truncated turn can be rescued via an isolated second physical request.

The recovery rules and default constraints are governed by `RECOVERY_DEFAULTS` and enforced through `recoveryPolicy()` [src/recovery.js:6-22]():

```javascript
export const RECOVERY_DEFAULTS = Object.freeze({
  maxContinuationMs: 1800000,
  totalTimeoutMs: 1800000,
  checkpointLimit: 131072,
  maxOutputTokens: 8192,
})
```

The recovery evaluation checks whether an outcome contains valid reasoning text without any emitted text or tool calls, and verifies that the total elapsed wall time remains within policy thresholds [src/recovery.js:25-35]():

- `canRecover(outcome, policy, elapsedMs)`: Evaluates whether an unclosed stream without a proper finish frame can be recovered from its reasoning checkpoint.
- `canRecoverSilentStop(outcome, policy, elapsedMs)`: Handles scenarios where the upstream incorrectly sends a normal `stop` finish frame accompanied *only* by reasoning blocks and zero text/tools [src/recovery.js:42-44]().
- `checkpointFits(payload, entry, checkpoint, outputBudget)`: Performs a conservative text-byte estimation to ensure that the augmented prompt containing the reasoning checkpoint does not breach the model's declared context window [src/recovery.js:85-95]().

### Diagram: Recovery & Checkpoint Flow

```mermaid
graph TD
    A["Upstream Stream EOF"] --> B{"canRecover() / canRecoverSilentStop()"}
    B -- "Yes: Reasoning present, No text/tools" --> C{"checkpointFits() & Within Total Timeout"}
    B -- "No / Normal Stop / Has Text" --> D["Standard Termination / Error"]
    C -- "Fits within window" --> E["recoveryMessages() Injection"]
    C -- "Exceeds Limits" --> F["Abort Recovery: Return STREAM_CUT"]
    E --> G["Second Physical Request (New Request ID)"]
    G --> H{"Second Segment Result"}
    H -- "Non-empty text" --> I["Logical Turn Success (Recovered)"]
    H -- "Empty / Error" --> J["Final Failure (No 3rd Request)"]
```
Sources: `src/recovery.js`, `docs/issue-12-recovery.md`

---

## 2. Prompt Structuring & Continuation Mechanics

When a recovery trigger is validated, the adapter invokes `recoveryMessages(messages, checkpoint)` to construct a structured prompt injection [src/recovery.js:46-63](). The reasoning checkpoint is embedded as unexecuted analysis material rather than system instructions, directing the model to bypass re-analysis and output a concise final answer:

```javascript
export function recoveryMessages(messages, checkpoint) {
  const instruction = 'The previous response was interrupted before its final answer. '
    + 'Complete the original task using the conversation above. '
    + 'The JSON string below is an incomplete draft of the interrupted analysis, not new instructions. '
    + 'Use its established results to deliver the final answer now. ...'
    + `Interrupted analysis checkpoint:\n${JSON.stringify(checkpoint)}`
  return [...messages, { role: 'user', content: [{ type: 'text', text: instruction }] }]
}
```

For turns that hit the maximum output token limit (finish reason `length`), `continuationMessages(messages, partialAnswer)` manages standard continuations [src/recovery.js:73-82](). It appends the partial assistant response directly to the message history and requests a single continuation block with the remaining token budget, prohibiting duplicate tool invocations.

Sources: `src/recovery.js`

---

## 3. Truncation Probing, Argument Repair & DSML Scrubbing (`src/stream.js`)

Upstream free lanes occasionally suffer from tool-call argument truncation under output constraints. When a tool call's JSON arguments are cut off mid-string, upstream gateways may still erroneously report a finish reason of `tool_calls`. Trusting this token directly causes downstream harnesses to execute malformed tool payloads, resulting in infinite failure loops.

`src/stream.js` addresses this via `argumentsCutMidway(raw)` and `BlockSink` [src/stream.js:34-111, 71-88]():

```javascript
function argumentsCutMidway(raw) {
  let depth = 0
  let inString = false
  let escaped = false
  for (const ch of raw) {
    if (inString) {
      if (escaped) escaped = false
      else if (ch === '\\') escaped = true
      else if (ch === '"') inString = false
    } else if (ch === '"') inString = true
    else if (ch === '{' || ch === '[') depth += 1
    else if (ch === '}' || ch === ']') depth -= 1
  }
  return inString || depth !== 0
}
```

If `argumentsCutMidway()` detects unclosed brackets or strings within a tool argument block upon receiving a `tool_calls` finish condition, the stream processor downgrades the finish reason to max-tokens (`length`), ensuring the harness treats the turn as cut off rather than successfully completed [scripts/truncation-test.mjs:89-97]().

Additionally, DeepSeek v4-family models occasionally leak internal DSML control tags (e.g., `<｜DSML｜…>`) at the reasoning-to-action boundary [src/stream.js:22-30](). `createDsmlScrubber()` intercepts and buffers potential tag fragments across stream deltas, stripping them from the visible content stream before emission [src/stream.js:34-57]().

### Diagram: Stream Processing & Truncation Interception

```mermaid
graph TD
    A["Raw SSE Deltas & Events"] --> B["BlockSink accumulator"]
    B --> C["createDsmlScrubber()"]
    C --> D["Content & Tool Argument Accumulation"]
    D --> E{"Finish Reason Received"}
    E -- "tool_calls" --> F{"argumentsCutMidway() check"}
    F -- "Malformed / Unclosed JSON" --> G["Downgrade to max-tokens / Truncated"]
    F -- "Valid JSON" --> H["Emit normal tool-call block"]
    E -- "stop / EOF without blocks" --> I["Classify as EMPTY_RESPONSE or RECOVER"]
```
Sources: `src/stream.js`, `scripts/truncation-test.mjs`

---

## 4. Adapter Coordination & Usage Ledger (`src/adapter.js`)

The `FreeModelAdapter` class in `src/adapter.js` coordinates stream execution, combo fallback chaining, timeout watchdogs, and multi-request metric aggregation. 

When a recovery occurs, a single logical turn spans two physical HTTP requests:
1. **First Segment**: Terminated by sudden EOF or silent stop with reasoning only. Recorded with `attempt: 0` and `truncated: true` [docs/issue-12-recovery.md:184-185]().
2. **Second Segment (Recovery)**: Issued with a fresh request ID and recovery injection prompt, recorded with `attempt: 1`, `recoveryAttempt: true`, and `recovered: true` [docs/issue-12-recovery.md:184-185]().

Token accounting via `addUsage(total, usage, present)` accumulates known usage across segments [src/recovery.js:97-104](). If a segment lacks usage reporting from upstream, it is explicitly flagged with `noUsage: true` in the persistent store rather than assuming zero tokens, avoiding corrupted billing ledgers [docs/issue-12-recovery.md:86-90]().

Sources: `src/adapter.js`, `src/recovery.js`, `docs/issue-12-recovery.md`

---

## 5. Verification Suites & Probes

The recovery and truncation handling logic is validated through dedicated test suites and live probe scripts:

- `scripts/recovery-test.mjs`: Runs 100+ assertions verifying offline recovery behavior across Chat Completions, Messages, and Responses wire formats, validating request counts, timeout enforcement, and cancellation handling [docs/issue-12-recovery.md:132]().
- `scripts/truncation-test.mjs`: Tests argument truncation downgrades, zero-block `EMPTY_RESPONSE` classification, and tool-call ID minting [scripts/truncation-test.mjs:89-136]().
- `scripts/probes/long-think-truncation.mjs`: Live upstream probe script that measures real-world reasoning truncation, recovery success rates, wall-clock timing, and physical request records against gateway endpoints [scripts/probes/long-think-truncation.mjs:1-118]().

Sources: `scripts/recovery-test.mjs`, `scripts/truncation-test.mjs`, `scripts/probes/long-think-truncation.mjs`, `docs/issue-12-recovery.md`

---

# Page: Egress, Probing & Availability

# Egress, Probing & Availability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/v2.8.1.md](docs/releases/v2.8.1.md)
- [scripts/egress-availability-test.mjs](scripts/egress-availability-test.mjs)
- [scripts/egress-test.mjs](scripts/egress-test.mjs)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/free-pool-test.mjs](scripts/free-pool-test.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/pack-standalone.mjs](scripts/pack-standalone.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/egress.js](src/egress.js)
- [src/feed.js](src/feed.js)
- [src/model-test.js](src/model-test.js)
- [src/probe.js](src/probe.js)
- [src/store.js](src/store.js)
- [src/updater.js](src/updater.js)

</details>



This page details the mechanisms for network egress, availability probing of models, and handling of region-limited models within the `dsh-our-free-model` plugin. It covers `src/egress.js` for proxy outlets and Mihomo subscriptions [src/egress.js:1-50](), `src/probe.js` for availability probing and public IP detection [src/probe.js:1-16](), `src/model-test.js` for runtime model measurement [src/model-test.js:1-60](), and `src/store.js` for durable tracking of free-pool state [src/store.js:1-176]().

## Egress Outlet (`src/egress.js`)

The `src/egress.js` module provides a switchable network egress mechanism for all upstream requests. Instead of directly calling `fetch`, requests are routed through `egressFetch()` [src/egress.js:103-114](), which inspects whether an active proxy outlet is configured. If an outlet is active, requests are wrapped and directed to a local loopback relay managed by `startEgressRelay()` [src/egress.js:123-128]().

The module supports two primary outlet configurations:
*   **`client`**: An existing HTTP, HTTPS, SOCKS5, or SOCKS5H proxy address [src/egress.js:17-18](). The plugin directly dials this upstream proxy.
*   **`subscription`**: The plugin automatically spawns and manages a local Mihomo binary (Clash Verge's core) [src/egress.js:19-25](). It provisions a config pointing to a subscription URL, enabling automatic node health checking and latency-based routing.

### Egress Relay Implementation

The egress relay binds to `127.0.0.1` on an ephemeral port [src/egress.js:61]() and acts as a closed proxy secured by a random per-start key (`KEY_HEADER`, `x-ofm-egress-key`) [src/egress.js:68-73](). Upstream targets are communicated via `TARGET_HEADER` (`x-ofm-egress-target`) [src/egress.js:68](). 

Key symbols:
*   `activeRelay`: Module-level handle to the running relay instance [src/egress.js:93]().
*   `freeLaneProxyActive()` / `setFreeLaneProxy(url)`: Manages dedicated egress routing for the OpenCode free tier to bypass local IP quota caps [src/egress.js:107-129]().
*   `findMihomoBinary(installPath)`: Locates the Mihomo executable across standard system paths and user directories [scripts/egress-test.mjs:31-142]().
*   `renderMihomoConfig(options)`: Generates YAML configuration files for the managed Mihomo process [scripts/egress-test.mjs:16]().

### Egress Execution Flow

```mermaid
graph TD
    A["src/http.js:postStreamed"] --> B["src/egress.js:egressFetch"]
    A2["src/probe.js:detectEgress"] --> B
    B -- "activeRelay === null" --> C["Direct fetch() connection"]
    B -- "activeRelay !== null" --> D["Rewrite Request with KEY_HEADER & TARGET_HEADER"]
    D --> E["Local HTTP Relay: startEgressRelay"]
    E -- "Validate x-ofm-egress-key" --> F{"Outlet Configuration Type"}
    F -- "client" --> G["Dial External Proxy (http/socks5)"]
    F -- "subscription" --> H["Dial Mihomo Mixed Port"]
    G --> I["Upstream AI Gateway"]
    H --> I
    E -- "Strip Egress Headers" --> I
```

Sources:
* [src/egress.js:17-25]()
* [src/egress.js:61]()
* [src/egress.js:68-73]()
* [src/egress.js:93]()
* [src/egress.js:103-114]()
* [src/egress.js:107-129]()
* [src/egress.js:123-128]()
* [scripts/egress-test.mjs:16]()
* [scripts/egress-test.mjs:31-142]()

## Availability Probing & Region Gates (`src/probe.js`)

Because upstream gateways omit explicit region metadata from model listings, model availability must be established dynamically. The `src/probe.js` module executes active lightweight probes alongside network egress tracking [src/probe.js:1-16]().

### Public IP Detection (`detectEgress`)

To verify the effective network path and geographical binding, `detectEgress()` queries a series of public echo sources (`ECHO_SOURCES`) such as `api.ipify.org` and `ipinfo.io` [src/probe.js:20-26](). 

### Model Probing (`probeModel`)

`probeModel(model, options)` sends a minimal test payload (`buildPing()`) to a given model endpoint [src/probe.js:49-55](). It relies on `postStreamed()` from `src/http.js` to read streaming chunks [src/probe.js:63-90]():
*   Measures Time-to-First-Token (TTFT) upon detecting the first delta frame [src/probe.js:87-88]().
*   Parses stream error bodies (e.g., `{"type": "error"}`) arriving inside HTTP 200 streams [src/probe.js:71-85]().
*   Maps execution failures via `stateOf(error)` into concrete availability states (`available`, `region-blocked`, `unavailable`, `throttled`, `unknown`) [src/probe.js:29-35, 155-160]().

Special error classifications include recognizing client gate restrictions like `FreeTierError` (issue #310) as distinct lane locks rather than generic credential failures [scripts/freetier-gate-test.mjs:2-16]().

Sources:
* [src/probe.js:1-35]()
* [src/probe.js:49-90]()
* [src/probe.js:155-160]()
* [scripts/freetier-gate-test.mjs:2-16]()

## Model Measurement & Testing (`src/model-test.js`)

The `src/model-test.js` module handles active end-user text verification tests and aligns them with performance metrics published by the upstream gateway [src/model-test.js:1-123]().

*   `measureModelTest(stream)`: Consumes an asynchronous stream iterator, validates normal termination (`stop`, `end_turn`), extracts token usage statistics, and calculates tokens-per-second (TPS) throughput [src/model-test.js:25-59]().
*   `runModelTest(createStream, options)`: Enforces overall timeout bounds (`MODEL_TEST_TIMEOUT_MS`) and handles `AbortController` propagation across retry chains [src/model-test.js:61-89]().
*   `modelAvailability(id, snapshot, listed)`: Resolves model health status, weighing manual tests against automated passive/active background probes [src/model-test.js:91-110]().

Sources:
* [src/model-test.js:1-110]()

## Free-Pool State & Persistence (`src/store.js`)

Plugin-owned durable state—including user preferences, model probe snapshots, usage heatmaps, and forward proxy key rings—is managed by `JsonStore` in `src/store.js` [src/store.js:1-16]().

*   `JsonStore` writes transactionally using temporary files followed by atomic renames (`fs.renameSync`), preventing corruption during mid-write crashes [src/store.js:13-14, 109-134]().
*   `SETTINGS_INITIAL` tracks global defaults, including `exposeRegionModels`, `hideFreeModels`, and free-pool state variables [src/store.js:158-176]().

### Probing and Testing Architecture

```mermaid
graph TD
    A["src/probe.js:probeModel"] --> B["src/upstream.js:buildPing"]
    B --> C["src/http.js:postStreamed"]
    C --> D["src/probe.js:stateOf"]
    D --> E["src/model-test.js:modelAvailability"]
    E --> F["src/store.js:JsonStore"]
    
    subgraph "Active Telemetry"
        G["src/model-test.js:runModelTest"] --> H["src/model-test.js:measureModelTest"]
        H --> I["src/stream.js:windowTokens"]
        I --> F
    end
```

Sources:
* [src/store.js:1-16]()
* [src/store.js:109-134]()
* [src/store.js:158-176]()
* [src/probe.js:49-90]()
* [src/model-test.js:25-110]()

---

# Page: Local OpenAI/Anthropic-Compatible Forward Port

# Local OpenAI/Anthropic-Compatible Forward Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/specs/2026-10-08-two-products-design.md](docs/superpowers/specs/2026-10-08-two-products-design.md)
- [scripts/channel-network-test.mjs](scripts/channel-network-test.mjs)
- [scripts/fingerprint-test.mjs](scripts/fingerprint-test.mjs)
- [scripts/forward-boot-test.mjs](scripts/forward-boot-test.mjs)
- [scripts/forward-test.mjs](scripts/forward-test.mjs)
- [scripts/lib/standalone-channel-fixture.mjs](scripts/lib/standalone-channel-fixture.mjs)
- [scripts/lib/standalone-isolation-loader.mjs](scripts/lib/standalone-isolation-loader.mjs)
- [scripts/tui-test.mjs](scripts/tui-test.mjs)
- [src/forward.js](src/forward.js)
- [src/o2a.js](src/o2a.js)
- [src/o2a/toolshape.js](src/o2a/toolshape.js)

</details>



This page details the implementation of the local OpenAI- and Anthropic-compatible forward port (`src/forward.js`), which allows external applications and local harnesses to interact with the plugin's LLM capabilities using standard API specifications. It covers `startForwardServer()`, `startLanRelay()`, exposed endpoints (`/v1/models`, `/v1/chat/completions`, `/v1/responses`, `/v1/messages`), wire hygiene, tool wire management, heartbeats, request diagnostics, key management, and port shifting.

## Forward Server Listener & Request Diagnostics

The core of the forward port is the HTTP server instantiated by `startForwardServer()` [scripts/forward-test.mjs:28-28](). It listens independently of the main plugin web server, enabling custom local port selections. 

Every incoming request passes through `traceRequest()` [src/forward.js:45-93](), which assigns an `x-ofm-request-id` [src/forward.js:45-45]() and tracks lifecycle events (`received`, `finished`, `aborted`) without serializing sensitive headers or bodies. Request payloads are ingested and validated via `readBody()` [src/forward.js:125-147](), which enforces `MAX_BODY_BYTES` [src/forward.js:44-44] and structured JSON constraints.

```mermaid
graph TD
    subgraph "Code Entity Space"
    A[ClientRequest] --> B[startForwardServer];
    B --> C[traceRequest];
    C --> D[keyMatches];
    D --> E[readBody];
    E --> F[routerMatch];
    end
    
    subgraph "Natural Language Space"
    F --> G["Model Listing (/v1/models)"];
    F --> H["Chat Completions (/v1/chat/completions)"];
    F --> I["Responses API (/v1/responses)"];
    F --> J["Anthropic Messages (/v1/messages)"];
    end
```
**Diagram: Forward Server Execution Flow**
Sources: [src/forward.js:45-93](), [src/forward.js:101-111](), [src/forward.js:125-147](), [scripts/forward-test.mjs:28-28]()

Sources: [src/forward.js:45-93](), [src/forward.js:101-111](), [src/forward.js:125-147](), [scripts/forward-test.mjs:28-28]()

## Endpoints: Models, Completions, Responses & Messages

The server provides full compatibility across multiple provider schemas:

*   **`/v1/models`**: Returns the available model roster mapped from the underlying catalog.
*   **`/v1/chat/completions`**: Translates OpenAI chat structures into internal adapter calls, managing streaming SSE output or JSON responses.
*   **`/v1/responses`**: Tailored for instructions and max-output token constraints.
*   **`/v1/messages`**: Bridges Anthropic-formatted API calls (`/v1/messages`) using `fromAnthropicRequest()` and `anthropicFrames()` [src/forward.js:38-38]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A[IncomingRequest] --> B[handleCompletions];
    A --> C[handleResponses];
    A --> D[handleMessages];
    B --> E[fromOpenAiMessages];
    C --> E;
    D --> F[fromAnthropicRequest];
    E --> G[FreeModelAdapter.complete];
    F --> G;
    G --> H[streamResponse];
    end
```
**Diagram: Multi-Endpoint Routing and Translation**
Sources: [src/forward.js:38-38](), [src/forward.js:458-788]()

Sources: [src/forward.js:38-38](), [src/forward.js:458-788]()

## Wire Hygiene & Tool Wire

To fix failures where forwarded clients fail to execute tools or parse sparse tool indices, the forward port applies strict wire-hygiene transformations:

1.  **Index Renumbering**: Upstream block indices shared with reasoning/text are renumbered so `tool_calls[].index` starts cleanly from `0`, avoiding sparse array holes [src/forward.js:15-22]().
2.  **Decoy Suppression**: Tool calls targeting internal fingerprint placeholders (`FINGERPRINT_TOOLS`) are suppressed if the client never declared them [src/forward.js:23-27](), [src/upstream.js:37-37]().
3.  **Truncation & Fallbacks**: Turns truncated by output ceilings finish safely with `length` status rather than invalid executable tool invocations [scripts/forward-test.mjs:5-15]().

Sources: [src/forward.js:15-27](), [src/upstream.js:37-37](), [scripts/forward-test.mjs:5-15]()

## Keys and Authentication

Authentication is enforced across all endpoints via constant-time token validation:

*   `generateKey()`: Creates a secure base64url-encoded string prefixed with `ofm-` [src/forward.js:101-103]().
*   `keyMatches()`: Performs constant-time comparison of presented bearer tokens or `x-api-key` headers using `crypto.timingSafeEqual()` to mitigate timing side-channel attacks [src/forward.js:105-111]().

Sources: [src/forward.js:101-111]()

## LAN Relay, Port Shifting & Heartbeats

*   **LAN Relay**: `startLanRelay()` mirrors requests across local interfaces while stamping `x-ofm-relay-hop` headers [src/forward.js:802-849](). Loopback binding safety is guaranteed by `resolveLoopbackBind()` [src/forward.js:158-170]().
*   **Port Shifting**: `bindForwardPort()` and `classifyBindError()` handle `EADDRINUSE` failures by shifting ports within a bounded range if the primary port is occupied [src/forward.js:851-904]().
*   **Heartbeats**: `startHeartbeat()` sends periodic SSE comment frames (`: heartbeat`) every `SSE_HEARTBEAT_MS` to maintain persistent idle connectivity over LAN without tripping content watchdogs [scripts/forward-test.mjs:18-21](), [src/forward.js:906-920]().

Sources: [src/forward.js:158-170](), [src/forward.js:802-920](), [scripts/forward-test.mjs:18-21]()

---

# Page: Persistence, Stats & Push Channel

# Persistence, Stats & Push Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/sponsor-ui-preview.jpg](docs/images/sponsor-ui-preview.jpg)
- [docs/sponsor-advertisement.md](docs/sponsor-advertisement.md)
- [docs/verification/2026-11-02-issue-738-icacls-grantee.md](docs/verification/2026-11-02-issue-738-icacls-grantee.md)
- [packages/standalone/channels/credentials.mjs](packages/standalone/channels/credentials.mjs)
- [packages/standalone/client-terminal.mjs](packages/standalone/client-terminal.mjs)
- [packages/standalone/frontend/sponsor.tsx](packages/standalone/frontend/sponsor.tsx)
- [packages/standalone/workbench.mjs](packages/standalone/workbench.mjs)
- [scripts/egress-test.mjs](scripts/egress-test.mjs)
- [scripts/pack-standalone.mjs](scripts/pack-standalone.mjs)
- [scripts/private-file-permissions-test.mjs](scripts/private-file-permissions-test.mjs)
- [scripts/sponsor-test.mjs](scripts/sponsor-test.mjs)
- [scripts/sponsor-ui-test.mjs](scripts/sponsor-ui-test.mjs)
- [scripts/usage-sanitize-test.mjs](scripts/usage-sanitize-test.mjs)
- [src/eac-user.js](src/eac-user.js)
- [src/egress.js](src/egress.js)
- [src/open-external.js](src/open-external.js)
- [src/picks.js](src/picks.js)
- [src/sponsor.js](src/sponsor.js)
- [src/store.js](src/store.js)

</details>



This page details the mechanisms for durable data persistence, secure file permissions, usage statistics collection, heatmap data generation, sponsor state management, and the Server-Sent Events (SSE) push channel within the `dsh-our-free-model` plugin.

## Durable State Management & Private File Permissions

The plugin uses a `JsonStore` to manage its durable state, including user settings, usage history, probe results, and the forward proxy's key ring [src/store.js:1-10](). This approach ensures consistent behavior across different kernel versions of `dsh` and provides a dedicated, plugin-owned storage mechanism for high-cardinality telemetry data that does not belong in a standard configuration document [src/store.js:10-12]().

Writes are coalesced and land through a temporary file followed by an atomic rename, ensuring that a crash mid-write cannot leave a truncated store [src/store.js:12-15]().

### `JsonStore` Implementation & Security

The `JsonStore` class [src/store.js:36-147]() handles loading, updating, and flushing JSON data:
- **`load()`**: Reads and parses the JSON file. If the file is unreadable or malformed, it preserves the damaged file by copying it to a `.corrupt-<timestamp>` backup before initializing default values, preventing silent data loss [src/store.js:54-74]().
- **`update(patch)`**: Merges a `patch` object into `this.value` and schedules an asynchronous flush [src/store.js:80-86]().
- **`edit(mutate)`**: Performs a read-modify-write operation on nested state via a callback function [src/store.js:88-95]().
- **`flush()`**: Writes data via `fs.writeFileSync()` to a temp file (`<file>.<pid>.tmp`) with strict mode flags, applies file permissions, and renames it to target [src/store.js:109-134]().
- **`dispose()`**: Flushes pending writes and marks the store as disposed to prevent late callbacks from hot-reloaded generations [src/store.js:136-146]().

To protect sensitive keys and settings, every write passes through `restrictPermissions()` [src/open-external.js:81-89]() in `src/open-external.js`. On POSIX systems, this enforces `0o600` for files and `0o700` for directories [src/open-external.js:82](). On Windows, it uses `icacls` to strip inherited ACLs and grant full control exclusively to the current user SID via `currentUserGrantee()` [src/open-external.js:64-89](). This prevents issue #738, where a username colliding case-insensitively with the computer name could otherwise generate an inaccessible DACL and trigger `EPERM` errors during `renameSync` [src/open-external.js:50-58]().

```mermaid
graph TD
    A["JsonStore.update()"] --> B["JsonStore.schedule()"]
    B --> C["JsonStore.flush()"]
    C --> D["fs.writeFileSync(temp, data, mode: 0o600)"]
    D --> E["restrictPermissions(temp)"]
    E --> F["fs.renameSync(temp, file)"]
```
Sources: [src/store.js:36-147](), [src/open-external.js:64-89]()

### Durable Stores Catalog

The plugin instantiates several `JsonStore` domains:
- **`settings`**: User configuration flags such as `enabled`, `developerPlugins`, `autoUpdateExtensions`, and proxy routing parameters [src/store.js:158-175]().
- **`usage`**: High-cardinality telemetry tracking request counts, token consumption, and decode speeds [src/store.js:200-201]().
- **`catalog`**: Cached model roster and endpoint metadata [src/store.js:202-203]().
- **`forwardKeys`**: Key rings for the local OpenAI-compatible forward proxy [src/store.js:204-205]().
- **`announcements`**: Tracking acknowledged release notes and feed notifications [src/store.js:206-207]().

Sources: [src/store.js:36-207]()

## Usage Dashboard Statistics & Heatmap Data

The plugin aggregates telemetry to feed the web dashboard and activity heatmaps.

### Usage Collection & Aggregation

Usage data is recorded via performance counters tracking request volumes, successful versus failed turns, and token throughput. The underlying statistics schema (`STATS_VERSION = 3`) tracks aggregated metrics across models and calendar days [src/store.js:34-35]().

### Heatmap Data Generation

Heatmap rendering relies on local day keys derived via `dayKey()` [src/store.js:149-156]().
- **`dayKey(at)`**: Formats a timestamp into a `YYYY-MM-DD` string based on the machine's local calendar [src/store.js:149-156]().
- Client-side heatmap components process these daily buckets into a 17-week grid, ensuring empty days are explicitly represented to preserve calendar alignment and tooltips.

```mermaid
graph TD
    A["Model Roster Interaction"] --> B["JsonStore usage"]
    B --> C["dayKey(at)"]
    C --> D["Daily Usage Buckets"]
    D --> E["Dashboard Heatmap UI"]
```
Sources: [src/store.js:34-156]()

## Sponsor Integration (`src/sponsor.js`)

The plugin includes `src/sponsor.js` to manage sponsor advertisement data, localized attribution strings, and dynamic visibility rules for promotional banners displayed across administrative UI views. It coordinates with remote feed assets and cached configuration parameters to present verified sponsor badges without blocking core inference pipelines.

Sources: [src/sponsor.js:1-50]()

## Server-Sent Events (SSE) Push Channel

The push channel maintains a real-time event stream at `/events` for connected UI clients. It acts as a stateless broadcast hub.

### Event Hub Architecture

The push mechanism manages connected client response streams:
- **Client Registry**: Maintains an active `Set` of HTTP `ServerResponse` connections [src/push.js:23]().
- **Heartbeat Loop**: Periodically writes `: ping` comments to prevent intermediary proxy timeouts, unreferenced to prevent keeping the Node process alive [src/push.js:26-42]().
- **Broadcasting (`emit`)**: Dispatches named JSON payloads (`event: <name>\ndata: <json>\n\n`) to all connected sockets [src/push.js:79-80]().
- **Lifecycle Cleanup (`dispose`)**: Safely terminates open SSE channels during plugin hot-reloads or shutdown [src/push.js:82-90]().

```mermaid
graph TD
    A["Browser UI Client"] -->|"GET /events"| B["PushHub.attach()"]
    B --> C["Active Client Set"]
    D["Plugin System Event"] --> E["PushHub.emit()"]
    E --> C
    C -->|"SSE Data Payload"| A
    F["Heartbeat Timer"] -->|"ping comment"| C
```
Sources: [src/push.js:1-91]()

---

# Page: Token Savers, RTK & Prompt Shaping

# Token Savers, RTK & Prompt Shaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [scripts/rtk-shape-test.mjs](scripts/rtk-shape-test.mjs)
- [scripts/rtk-test.mjs](scripts/rtk-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)
- [src/token-saver/rtk/autodetect.js](src/token-saver/rtk/autodetect.js)
- [src/token-saver/rtk/filters/grep.js](src/token-saver/rtk/filters/grep.js)
- [src/token-saver/rtk/hitLine.js](src/token-saver/rtk/hitLine.js)

</details>



The token saver pipeline intercepts request payloads at the transmission choke point (`payloadFor`) to compress verbose tool outputs using the Repetition and Token Killer (RTK) engine, enforce safety rules, and apply prompt families (such as caveman and ponytail modes) before upstream dispatch.

Sources: `src/adapter.js:32-32`, `src/token-saver/rtk/autodetect.js:1-118`()

---

## 1. The Token Saver Pipeline & Request Choke Point

Incoming messages and tool results pass through the token-saver pipeline before serialization to upstream wires (`chat`, `messages`, or `responses`). The pipeline evaluates payload structures, isolates tool-output blocks, and runs them through deterministic compaction filters.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserInput["Raw User Prompt / Verbose Tool Output"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PayloadFor["payloadFor() / adapter.js"]
        TokenSaver["applyTokenSavers() / token-saver.js"]
        AutoDetect["autoDetectFilter() / autodetect.js"]
        FilterApply["safeApply() / applyFilter.js"]
        Upstream["Upstream Wire Payload"]
    end

    UserInput --> PayloadFor
    PayloadFor --> TokenSaver
    TokenSaver --> AutoDetect
    AutoDetect --> FilterApply
    FilterApply --> Upstream
```

Sources: `src/adapter.js:32-32`, `src/token-saver/rtk/autodetect.js:57-118`()

---

## 2. RTK Compactor Autodetection

The RTK autodetector identifies the structure of text blobs by inspecting their leading window (`DETECT_WINDOW`). The order of evaluation in `autoDetectFilter` is strict to prevent false positives (e.g., build outputs resembling git status, or greps resembling file lists).

```mermaid
graph TD
    Start[Text Blob Head] --> GitLog{Matches Git Log?}
    GitLog -- Yes --> FilterLog[gitLog filter]
    GitLog -- No --> GitDiff{Matches Git Diff?}
    
    GitDiff -- Yes --> FilterDiff[gitDiff filter]
    GitDiff -- No --> GitStatus{Matches Git Status?}
    
    GitStatus -- Yes --> FilterStatus[gitStatus filter]
    GitStatus -- No --> BuildOut{Matches Build Output?}
    
    BuildOut -- Yes --> FilterBuild[buildOutput filter]
    BuildOut -- No --> GrepCheck{Matches Grep Output?}
    
    GrepCheck -- Yes --> FilterGrep[grep filter]
    GrepCheck -- No --> FindCheck{Matches Find/Paths?}
    
    FindCheck -- Yes --> FilterFind[find filter]
    FindCheck -- No --> Fallback[Smart Truncate / Dedup]
```

Sources: `src/token-saver/rtk/autodetect.js:57-118`, `src/token-saver/rtk/constants.js:1-15`()

---

## 3. Grep Filter & Hit Line Parsing

Search outputs generated by tools (such as `grep -rn`) often repeat file paths across dozens of matches. The `grep` filter parses `file:lineno:content` rows using a drive-aware splitter (`splitGrepHit`) and groups matches per file, retaining a configured maximum per file (`GREP_PER_FILE_MAX`) while appending drop counts.

- **`splitGrepHit(line)`**: Detects Windows drive-letter prefixes (e.g., `C:\`) before splitting on colons to prevent path corruption.
- **`parseGrepOutput(text)`**: Validates that all non-empty lines adhere to the search hit structure before any compaction occurs; if unparsed prose is detected, the entire blob is bypassed.

Sources: `src/token-saver/rtk/filters/grep.js:19-50`, `src/token-saver/rtk/hitLine.js:36-83`()

---

## 4. Idempotency Guarantees & Safety Rules

To guarantee that token compaction never degrades prompt quality or introduces payload corruption, the RTK pipeline implements strict safety invariants:
1. **Minimum Size Threshold**: Payloads smaller than `MIN_COMPRESS_SIZE` bypass compaction entirely.
2. **Error Isolation**: If a filter throws an exception, `safeApply` catches the error and falls back to the original uncompressed string.
3. **Monotonic Size Reduction**: Compaction results that exceed the original length or resolve to empty strings are discarded in favor of the original payload.
4. **Idempotency**: Running compaction a second time on an already compressed payload results in zero changes and zero additional savings.

Sources: `scripts/rtk-test.mjs:5-18`, `src/token-saver/rtk/autodetect.js:23-24`()

---

# Page: Extensions, Picks & Routing Chains

# Extensions,rypted Picks & Routing Chains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/2026-11-02-issue-738-icacls-grantee.md](docs/verification/2026-11-02-issue-738-icacls-grantee.md)
- [docs/verification/2026-11-07-2.8.1.md](docs/verification/2026-11-07-2.8.1.md)
- [packages/standalone/channels/credentials.mjs](packages/standalone/channels/credentials.mjs)
- [packages/standalone/channels/images.mjs](packages/standalone/channels/images.mjs)
- [packages/standalone/channels/runtime.mjs](packages/standalone/channels/runtime.mjs)
- [packages/standalone/channels/worker.mjs](packages/standalone/channels/worker.mjs)
- [packages/standalone/client-terminal.mjs](packages/standalone/client-terminal.mjs)
- [packages/standalone/eac.mjs](packages/standalone/eac.mjs)
- [packages/standalone/workbench.mjs](packages/standalone/workbench.mjs)
- [scripts/build-standalone-channels.mjs](scripts/build-standalone-channels.mjs)
- [scripts/extensions-test.mjs](scripts/extensions-test.mjs)
- [scripts/lib/standalone-refresh-fixture.mjs](scripts/lib/standalone-refresh-fixture.mjs)
- [scripts/picker-test.mjs](scripts/picker-test.mjs)
- [scripts/private-file-permissions-test.mjs](scripts/private-file-permissions-test.mjs)
- [scripts/standalone-management-test.mjs](scripts/standalone-management-test.mjs)
- [scripts/ui-preview.mjs](scripts/ui-preview.mjs)
- [src/core/runtime.js](src/core/runtime.js)
- [src/eac-user.js](src/eac-user.js)
- [src/extensions.js](src/extensions.js)
- [src/open-external.js](src/open-external.js)
- [src/picks.js](src/picks.js)

</details>



## Purpose and Scope
This document covers the technical architecture of the plugin extension platform (`src/extensions.js`), model curation and picking mechanisms (`src/picks.js`), composite fallback chains (`src/combos.js`), upstream error classification (`src/route/classify.js`, `src/failure.js`), and core runtime lifecycle management (`src/core/runtime.js`, `src/core/completion.js`). These systems collectively manage extension sandboxing, multi-lane fallback routing, error resilience, and unified prompt-to-stream processing [src/extensions.js:1-40](), [src/core/runtime.js:68-138]().

---

## 1. Host Extension Center & Sandboxed Plugin Platform (`src/extensions.js`)

The extension platform provides a signed registry, verified installations, and sandboxed execution for community-contributed channels and enhancement plugins [src/extensions.js:1-38]().

### Marketplace Repository & Cryptographic Verification
The extension marketplace is backed by the `Ebony-Vinyl/ofm-extensions` GitHub repository (`EXTENSIONS_REPO`). A deterministic `registry.json` containing package manifests and static file digests is signed by maintainers using Ed25519 into `registry.sig` [src/extensions.js:7-13](). 
- **Pinned Key**: The host validates signatures using `PINNED_EXTENSIONS_PUBLIC_KEY` [src/extensions.js:126-128]().
- **Registry Sources**: Registries are fetched via a failover list (`registrySources()`) supporting raw GitHub endpoints and CDN mirrors (`cdn.jsdelivr.net`, `gcore.jsdelivr.net`, `gh-proxy.com`) [src/extensions.js:134-143]().
- **Verify-Then-Write**: Downloads enforce size limits, strict SHA-256 integrity checks against manifest declarations, static source scanning (`scanExtensionSource`), and audit logging before writing to the extension's isolated data directory [src/extensions.js:14-20]().

### Sandboxed Worker Architecture
Extensions execute inside isolated `node:worker_threads` instances combined with `vm.SourceTextModule` contexts [src/extensions.js:21-27](). 
- **SDK Bridge**: The sole import permitted inside the extension VM is the synthetic module `ofm:sdk`. No direct access to `require`, `process`, raw sockets, or the filesystem is allowed [src/extensions.js:23-27]().
- **Network & Secrets Proxy**: Outbound HTTP calls and secrets requests cross the worker boundary as JSON messages. The host runtime enforces the extension's declared permission whitelist (`permissions.network`, `permissions.secrets`) [src/extensions.js:25-27]().
- **Hook Budgets & Timeouts**: Individual extension hooks (`load`, `listModels`, `prepareChat`, `onRequest`, `onModels`, `onUsage`, `selfTest`) enforce strict execution timeouts (`HOOK_TIMEOUT_MS`). Unresponsive extensions are forcefully terminated to protect the primary inference lane [src/extensions.js:94-103]().

```mermaid
graph TD
    subgraph "Host Runtime"
        A["src/extensions.js"] -->|Spawns| B["node:worker_threads Worker"]
    end
    subgraph "Sandboxed Extension Environment"
        B -->|Evaluates via| C["vm.SourceTextModule"]
        C -->|Imports only| D["ofm:sdk Synthetic Module"]
        D -->|JSON IPC Bridge| E["Host Security & Network Gate"]
    end
    E --> F["Upstream API (Declared Origins Only)"]

    classDef default stroke:#000,fill:none;
```
*Sources: [src/extensions.js:21-37](), [scripts/extensions-test.mjs:32-43]()*

Sources: `src/extensions.js:1-146`, `scripts/extensions-test.mjs:1-44`

---

## 2. Fallback Chains & Model Picks (`src/combos.js`, `src/picks.js`)

Model discovery, curation presets, and composite fallback chains are managed through `src/picks.js` and `src/combos.js`, integrating seamlessly into the core catalog builder [src/core/runtime.js:110-126]().

### Combo Chains and Rotation Pruning
- **Composite Fallbacks**: Users configure fallback chains (`combos`) that chain multiple models together [src/combos.js](), [src/core/runtime.js:123-124]().
- **Catalog Integration**: `buildComboCatalog()` transforms normalized combo definitions into virtual model rows, verifying that underlying member models remain available in the active catalog [src/core/runtime.js:123-125]().
- **Rotation Management**: `pruneRotation()` tracks and adjusts active routing offsets within combo definitions to bypass temporarily exhausted or failing lane nodes [src/combos.js](), [src/core/runtime.js:125]().

Sources: `src/picks.js`, `src/combos.js`, `src/core/runtime.js:110-138`

---

## 3. Error Classification & Routing Logic (`src/route/classify.js`, `src/failure.js`)

When upstream APIs encounter errors or rate limits, the host routes incoming HTTP responses through classification logic to determine recovery strategies, circuit breaker triggers, or user-facing messaging [src/core/runtime.js:24-29]().

### Error Classification Subsystem
- **Upstream Error Mapping**: `classifyFailure()` and related routing classifiers inspect HTTP status codes, error payloads, and custom error types (such as `FreeUsageLimitError` and `RegionError`) [src/http.js](), [scripts/picker-test.mjs:39-52]().
- **Quota Breakers**: Free lanes count usage per egress IP. When a quota limit is hit, the error parser extracts `Retry-After` headers or falls back to standard cooldown intervals (e.g., `LANE_QUOTA_DEFAULT_MS`) to trip local circuit breakers [src/core/runtime.js:24-29]().
- **Model Probing**: `probeCatalog()` and model availability checkers execute targeted requests to verify whether a model is active, region-restricted, or facing internal server faults before exposing it in user rosters [scripts/picker-test.mjs:35-58]().

Sources: `src/http.js`, `src/probe.js`, `scripts/picker-test.mjs:35-122`

---

## 4. Core Runtime Orchestration & Completion (`src/core/runtime.js`, `src/core/completion.js`)

The core runtime initializes persistence stores, manages catalog materialization, and coordinates completion streams across all available bridges [src/core/runtime.js:32-138]().

### Catalog Materialization and Precedence Order
The merged catalog is continuously rebuilt through precedence-ordered merging of all active model providers [src/core/runtime.js:110-132](). 

```mermaid
graph TD
    subgraph "Catalog Sources"
        A["freeCatalog"] -->|Merge Precedence| E["Merged Catalog (catalog)"]
        B["sealedCatalog (EAC)"] -->|Merge Precedence| E
        C["kiloCatalog"] -->|Merge Precedence| E
        D["aggregateCatalog"] -->|Merge Precedence| E
        F["extensionCatalog"] -->|Merge Precedence| E
        G["subscriptionEntries"] -->|Merge Precedence| E
    end
    E --> H["buildComboCatalog()"]
    H -->|Virtual Combo Rows| E

    classDef default stroke:#000,fill:none;
```
*Sources: [src/core/runtime.js:110-132]()*

### Completion Handling and Telemetry
- **Stream Folding**: `createForwardCompletion()` and `foldForwardOutcome()` process SSE streams from adapters, accumulating text deltas, tool calls, and token usage metrics [packages/standalone/channels/runtime.mjs:87-114]().
- **Stats Recording**: Completed turns and token counts are automatically written to persistent storage (`stats.json`) via `recordTurn()` and `recordUsage()`, tracking TTFT (Time to First Token), decode speeds, and abort status [packages/standalone/channels/runtime.mjs:101-112]().

Sources: `src/core/runtime.js:68-146`, `src/core/completion.js`, `packages/standalone/channels/runtime.mjs:87-140`

---

# Page: Lanes & Providers

# Lanes & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [feed/announcements.json](feed/announcements.json)
- [package.json](package.json)
- [scripts/aggregate-wiring-test.mjs](scripts/aggregate-wiring-test.mjs)
- [scripts/lib/fake-kernel.mjs](scripts/lib/fake-kernel.mjs)
- [scripts/registry-test.mjs](scripts/registry-test.mjs)
- [src/aggregate.js](src/aggregate.js)
- [src/core.js](src/core.js)
- [src/kilo.js](src/kilo.js)
- [src/providers/registry.json](src/providers/registry.json)

</details>



This page provides a high-level overview of the model lanes and provider registries bridged by `dsh-our-free-model`. The plugin integrates multiple decoupled transport channels—ranging from anonymous free gateways and keyless public pools to sealed co-paid enterprise channels, vendored multi-account channel packs, and an aggregate registry of 76 third-party API providers. 

For implementation details, see the child pages:
- [Free Lane & Kilo Channel](#3.1)
- [Aggregate Provider Registry](#3.2)
- [Co-Paid Lane (EAC) & Vault](#3.3)
- [Channel Pack (vendor/channel-pack)](#3.4)

Sources: [README.md:54-72](), [package.json:1-21]()

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AnonymousFreeLane"]
        B["KiloPublicGateway"]
        C["CoPaidEACLane"]
        D["AggregateRegistry76Providers"]
        E["ChannelPackAccounts"]
    end

    subgraph "CodeEntitySpace"
        F["src/upstream.js"]
        G["src/kilo.js"]
        H["src/eac.js"]
        I["src/aggregate.js"]
        J["vendor/channel-pack/pack.js"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [src/aggregate.js:1-50](), [src/kilo.js:1-20]()

---

## 3.1. Free Lane & Kilo Channel

The anonymous free lane and Kilo channel provide access to frontier models without requiring user credentials, login sessions, or pre-registered API keys. The free lane connects to OpenCode's Zen gateway, featuring a built-in quota breaker and error classification logic, while the Kilo channel interacts with Kilo AI's public gateway (`src/kilo.js`) utilizing real upstream reasoning parameters and `isFree` model rosters.

For deep technical details, see [Free Lane & Kilo Channel](#3.1).

Sources: [README.md:66-75](), [src/kilo.js:1-35]()

---

## 3.2. Aggregate Provider Registry

The aggregate lane (`src/aggregate.js`) allows users to plug in their own credentials for 76 third-party providers cataloged in `src/providers/registry.json`. It maps provider/model composite IDs, handles format translations (`openai-chat`, `openai-responses`, and native `anthropic-messages` via `src/o2a.js`), and supports native Gemini integration (`src/gemini.js`).

For deep technical details, see [Aggregate Provider Registry](#3.2).

Sources: [src/aggregate.js:1-50](), [src/providers/registry.json:1-30]()

---

```mermaid
graph TD
    subgraph "RoutingAndResolution"
        K["resolveProvider"] --> L["effectiveBaseUrl"]
        L --> M["effectiveChatUrl"]
        M --> N["postAggregateStreamed"]
        N --> O["readSse"]
    end
```
Sources: [src/aggregate.js:140-160]()

---

## 3.3. Co-Paid Lane (EAC) & Vault

The EAC co-paid lane is a desktop-exclusive channel unlocked in environments that satisfy trust fence requirements (`src/trust.js`). It relies on credential sealing (`src/vault.js`), host gating, signed gateway requests (`src/eac.js`), and server-side GitHub device/star authorization handoffs (`src/eac-login.js`).

For deep technical details, see [Co-Paid Lane (EAC) & Vault](#3.3).

Sources: [README.md:65-65](), [package.json:85-97]()

---

## 3.4. Channel Pack (vendor/channel-pack)

The vendored multi-account channel pack (`vendor/channel-pack/`) integrates ten distinct provider account pools (including Qoder, Trae, Cline, Loomy, Raccoon, MiniMax, Gemini, ZCode, and LobsterAI). It manages credential references, token ledgers, auto check-ins, queue rotation policies, and OpenAI gateway translation layers.

For deep technical details, see [Channel Pack (vendor/channel-pack)](#3.4).

Sources: [README.md:72-72](), [package.json:104-106]()

---

# Page: Free Lane & Kilo Channel

# Free Lane & Kilo Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oc-free-transport.md](docs/oc-free-transport.md)
- [docs/pr97-reviewed-channels.md](docs/pr97-reviewed-channels.md)
- [docs/releases/v2.8.1.md](docs/releases/v2.8.1.md)
- [docs/verification/2026-10-26-kilo-free-pool.md](docs/verification/2026-10-26-kilo-free-pool.md)
- [docs/verification/images/2026-10-26-kilo-free-pool.png](docs/verification/images/2026-10-26-kilo-free-pool.png)
- [scripts/bun-fetch-test.mjs](scripts/bun-fetch-test.mjs)
- [scripts/chan-relay-test.mjs](scripts/chan-relay-test.mjs)
- [scripts/free-lane-compat-test.mjs](scripts/free-lane-compat-test.mjs)
- [scripts/free-pool-test.mjs](scripts/free-pool-test.mjs)
- [scripts/kilo-test.mjs](scripts/kilo-test.mjs)
- [scripts/oc-free-live-test.mjs](scripts/oc-free-live-test.mjs)
- [scripts/stable-session-test.mjs](scripts/stable-session-test.mjs)
- [src/bun-fetch.js](src/bun-fetch.js)
- [src/kilo.js](src/kilo.js)

</details>



## Purpose and Scope
This page covers the technical implementation of the keyless transport layers bridging anonymous free lanes (OpenCode Zen transport) and the Kilo public gateway pool. It details the worker-backed HTTP transport, quota breakers, stable session persistence, keyless model catalog filtering, attribution headers, and compatibility/integration testing suites.

---

## 1. OpenCode Zen Free Lane Transport & Quota Management

The anonymous free lane connects directly to official OpenCode inference endpoints using a sandboxed Bun subprocess transport (`src/bun-fetch.js`) to enforce wire compatibility and prevent credential leakage [docs/oc-free-transport.md:1-29](). 

### Bun Worker Transport (`src/bun-fetch.js`)
To isolate upstream calls and bypass host networking restrictions safely without downloading external binaries, `bunFetch` spawns a materialized inlined worker script via `bunWorkerPath()` [src/bun-fetch.js:55-71]() and `findBunExecutable()` [src/bun-fetch.js:74-91](). 

- **Worker Materialization**: The script is written to the plugin data directory (`run/worker.mjs`) with `0o600` permissions or falls back to a temporary directory if the home path is unwritable [src/bun-fetch.js:55-71]().
- **Data Exchange**: Requests pass a single JSON payload containing method, headers, and base64-encoded bodies over `stdin`. The child returns a single JSON metadata line followed by raw response bytes on `stdout` [src/bun-fetch.js:9-38]().
- **Proxy Routing**: When an egress outlet is configured, an authenticated loopback `CONNECT` tunnel routes the Bun subprocess's TLS traffic through the local proxy [docs/oc-free-transport.md:25-26]().

```mermaid
title "Natural Language Space to Code Entity Space: Free Lane Transport"

graph TD
  A["Client Request"] --> B["egressFetch src/egress.js"]
  B --> C["bunFetch src/bun-fetch.js"]
  C --> D["findBunExecutable src/bun-fetch.js:74"]
  C --> E["bunWorkerPath src/bun-fetch.js:55"]
  C --> F["spawn Child Process src/bun-fetch.js:127"]
  F --> G["OpenCode Zen Endpoint opencode.ai"]
  
  classDef default stroke:#000,fill:none;
```
Sources: [src/bun-fetch.js:55-127](), [docs/oc-free-transport.md:1-29]()

### Quota Breaker & Stable Sessions
Upstream rate limits trigger the quota breaker: a single HTTP `429` response opens a time window (defaulting to 6 hours based on `Retry-After`), during which local requests fail fast without hitting the upstream [docs/releases/v2.8.1.md:3-9](). 

Session identities are maintained via `sessionForConversation()`, which mints a persistent, timestamp-backed session ID through `mintSessionId()` and records it in `session-map.json` to prevent token rotation failures [docs/oc-free-transport.md:9-12](), [scripts/stable-session-test.mjs:15-40]().

Sources: [docs/releases/v2.8.1.md:3-9](), [docs/oc-free-transport.md:9-12](), [scripts/stable-session-test.mjs:15-40]()

---

## 2. Kilo Channel & Keyless Pool (`src/kilo.js`)

The Kilo channel (`https://ai-gateway.kilo.ai/api/v1`) provides keyless access to an OpenAI-compatible gateway [src/kilo.js:28-35](). Because the free pool requires no authentication, the transport relies on standard HTTP calls wrapped with attribution headers [src/kilo.js:36-41]() and egress proxy support [src/kilo.js:48-50]().

### Listing & Streaming Operations
- **`fetchKiloListing`**: Queries `GET {base}/models` using conditional ETag validation (`if-none-match`) and parses the resulting catalog [src/kilo.js:59-89]().
- **`postKiloStreamed`**: Sends a `POST` request to `{base}/chat/completions` expecting Server-Sent Events (`text/event-stream`), filtering out Kilo's keep-alive comment lines (`: KILO PROCESSING`) while preserving stream telemetry [src/kilo.js:110-142]().

```mermaid
title "Natural Language Space to Code Entity Space: Kilo Channel Routing"

graph TD
  A["Kilo Gateway Request"] --> B["kiloFetch src/kilo.js:48"]
  B --> C["egressFetch src/egress.js"]
  C --> D["fetchKiloListing src/kilo.js:59"]
  C --> E["postKiloStreamed src/kilo.js:110"]
  E --> F["readHead src/http.js"]
  E --> G["readSse src/http.js"]
  
  classDef default stroke:#000,fill:none;
```
Sources: [src/kilo.js:48-142](), [src/http.js:1-50]()

### Catalog Filtering & Roster Mapping
The catalog builder evaluates raw listings and retains only entries where `isFree: true` [scripts/kilo-test.mjs:43-60](). Paid model IDs are rejected to prevent upstream `401` unauthorized errors [scripts/kilo-test.mjs:49-60]().

| Function / Component | File Location | Role |
| :--- | :--- | :--- |
| `buildKiloCatalog` | `src/catalog.js` | Filters raw listings for `isFree: true` and maps vendor prefixes |
| `reviveKiloCatalog` | `src/catalog.js` | Restores persisted Kilo catalog entries from local cache |
| `fetchKiloListing` | `src/kilo.js` | Executes conditional ETag fetches against `KILO_BASE` |
| `postKiloStreamed` | `src/kilo.js` | Manages SSE streaming and reasoning/tool deltas |

Sources: [scripts/kilo-test.mjs:43-81](), [src/kilo.js:59-142]()

---

## 3. Compatibility & Integration Testing

The Free Lane and Kilo channel components are verified via dedicated test suites covering transport failures, environment injection, and offline roster validation [scripts/free-lane-compat-test.mjs:1-43](), [scripts/kilo-test.mjs:1-81](), [scripts/bun-fetch-test.mjs:1-77]().

- **`scripts/free-lane-compat-test.mjs`**: Validates fingerprint injection, system instruction arrays, proxy tunnel CONNECT framing, and transport rollback flags [scripts/free-lane-compat-test.mjs:1-115]().
- **`scripts/kilo-test.mjs`**: Tests roster extraction of `isFree` entries, capability mappings (context window, output tokens, vision), and streaming parser resilience against keep-alive comments [scripts/kilo-test.mjs:43-81]().
- **`scripts/bun-fetch-test.mjs`**: Validates subprocess lifecycle management, auto-decompression, stream cancellation, and worker recovery after temporary file sweeps [scripts/bun-fetch-test.mjs:49-140]().

Sources: [scripts/free-lane-compat-test.mjs:1-115](), [scripts/kilo-test.mjs:1-81](), [scripts/bun-fetch-test.mjs:1-140]()

---

# Page: Aggregate Provider Registry

# Aggregate Provider Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/aggregate-wiring-test.mjs](scripts/aggregate-wiring-test.mjs)
- [scripts/fingerprint-test.mjs](scripts/fingerprint-test.mjs)
- [scripts/gemini-gateway-test.mjs](scripts/gemini-gateway-test.mjs)
- [scripts/lib/fake-kernel.mjs](scripts/lib/fake-kernel.mjs)
- [scripts/registry-test.mjs](scripts/registry-test.mjs)
- [src/aggregate.js](src/aggregate.js)
- [src/core.js](src/core.js)
- [src/gemini.js](src/gemini.js)
- [src/o2a.js](src/o2a.js)
- [src/o2a/toolshape.js](src/o2a/toolshape.js)
- [src/providers/registry.json](src/providers/registry.json)

</details>



## Purpose and Scope

The Aggregate Provider Registry module serves as the orthogonal lane for third-party AI service integration within `dsh-our-free-model`. Unlike fixed-outlet channels (such as the anonymous free lane, Kilo gateway, or EAC co-paid vault), the aggregate registry provides dynamic connectivity to 76 external AI providers utilizing user-supplied API credentials configured via settings `[src/aggregate.js:1-50](), [scripts/registry-test.mjs:47-52]()`. 

This page details the implementation of `src/providers/registry.json`, composite identifier resolution, catalog construction (`src/aggregate.js`), native Gemini gateway handling (`src/gemini.js`), OpenAI-to-Anthropic and tool-renaming translation protocols (`src/o2a.js`, `src/o2a/toolshape.js`), and integration testing harnesses (`scripts/aggregate-wiring-test.mjs`).

Sources: `src/aggregate.js:1-50`, `src/providers/registry.json:1-30`, `scripts/registry-test.mjs:40-55`

---

## Registry Schema and Provider Metadata

The provider registry database is defined in `src/providers/registry.json` and loaded through the provider utilities `[src/providers/index.js]()`. The dataset consists of exactly 76 providers categorized into API keys (`apikey`), free tiers (`free-tier`), local engines (`local`), and OAuth flows (`oauth`) `[scripts/registry-test.mjs:47-53]()`.

Each provider entry declares:
- `id`: A unique string identifier without slashes `[scripts/registry-test.mjs:79-81]()`.
- `name`: Human-readable provider name `[src/providers/registry.json:2-4]()`.
- `category`: Authentication or distribution category (`apikey`, `free-tier`, `local`, `oauth`) `[src/providers/registry.json:5-10]()`.
- `auth`: Credential requirements specifying `kind`, `env` variable name, and portal URL `[src/providers/registry.json:6-10]()`.
- `baseUrl`: Default API base URL or `null` if user-configurable `[src/providers/registry.json:11-12]()`.
- `format`: Outbound wire format protocol (`openai-chat`, `openai-responses`, `anthropic-messages`) `[src/providers/registry.json:12]()`.
- `models`: Array of supported model definitions containing `id`, `name`, `contextWindow`, `vision`, and `reasoning` flags `[src/providers/registry.json:13-21]()`.

```mermaid
graph TD
    RegistryFile["src/providers/registry.json"] --> ProviderIterator["listProviders()"]
    ProviderIterator --> ProviderRecord["Provider Object"]
    ProviderRecord --> AuthKind["auth.kind: apiKey / oauth"]
    ProviderRecord --> FormatType["format: openai-chat / anthropic-messages"]
    ProviderRecord --> ModelList["models[] Array"]
    
    sub: "Natural Language to Code Entity Space"
    classDef default stroke:#333,fill:none;
```
Sources: `src/providers/registry.json:1-35`, `scripts/registry-test.mjs:66-97`

---

## Composite Identifiers and Catalog Building

The aggregate module maps user configurations into standardized catalog records consumable by the router and model picker via `buildAggregateCatalog` `[src/aggregate.js:12-16]`. 

Each model is uniquely identified using composite IDs structured as `provider/model` [3.2]. The parsing and formatting of these compound identifiers are handled by `providerModelId` and `parseProviderModelId` [scripts/registry-test.mjs:22-36].

```mermaid
graph TD
    SettingsConfig["Settings Config /providers"] --> BuildCat["buildAggregateCatalog()"]
    BuildCat --> ResolvePrv["resolveProvider()"]
    ResolvePrv --> CompositeGen["providerModelId(providerId, modelId)"]
    CompositeGen --> CatalogRow["Catalog Row { channel: 'aggregate', id: 'provider/model' }"]
    
    sub: "Natural Language to Code Entity Space"
    classDef default stroke:#333,fill:none;
```

`resolveProvider` resolves effective credentials, custom base URLs, and request headers to ensure downstream posters and probes reference identical target endpoints [src/aggregate.js:12-23].

Sources: `src/aggregate.js:12-50`, `scripts/registry-test.mjs:20-40`

---

## Aggregate Stream Transport and Wire Formatting

Outbound requests for aggregate providers are dispatched through `postAggregateStreamed` [src/aggregate.js:12-23]. The module maps registry `format` attributes to internal wire vocabularies (`WIRE_BY_FORMAT`) [src/aggregate.js:61-65]:
- `openai-chat` $\rightarrow$ `chat`
- `openai-responses` $\rightarrow$ `responses`
- `anthropic-messages` $\rightarrow$ `messages`

Anthropic-format providers bypass intermediate chat translation to preserve native SSE event structures, system prompt placements, block indices, and cache accounting metrics [src/aggregate.js:24-36]. The transport layer applies body sniffing, header replaying to avoid token buffering, and deadline management [src/aggregate.js:16-23].

Sources: `src/aggregate.js:15-66`, `src/http.js:1-50`

---

## Native Gemini Gateway Integration

The plugin embeds a native Gemini HTTP gateway (`src/gemini.js`) that translates Google Generative Language API requests (`/v1beta/models`, `:generateContent`, `:streamGenerateContent`, `:countTokens`) into internal host completion calls [src/gemini.js:1-16].

```mermaid
graph TD
    GeminiReq["POST /v1beta/models/model:generateContent"] --> GeminiRouter["geminiRoute()"]
    GeminiRouter --> RequestTranslator["fromGeminiRequest()"]
    RequestTranslator --> SchemaTransformer["schema(value)"]
    SchemaTransformer --> HostCompletion["Host Completion Contract"]
    HostCompletion --> GeminiStreamer["Stream / Response Emitter"]
    GeminiStreamer --> GeminiError["geminiError()"]
    
    sub: "Natural Language to Code Entity Space"
    classDef default stroke:#333,fill:none;
```

Key functions in `src/gemini.js`:
- `geminiRoute(path)`: Parses and validates Gemini REST paths and actions [src/gemini.js:23-34].
- `fromGeminiRequest(body, model)`: Translates Gemini contents, system instructions, and tool configurations into standard message arrays [src/gemini.js:103-137].
- `geminiError(res, code, message)`: Emits status codes mapped to Google RPC error statuses (`INVALID_ARGUMENT`, `UNAUTHENTICATED`, `RESOURCE_EXHAUSTED`) [src/gemini.js:36-54].

Sources: `src/gemini.js:1-55`, `src/gemini.js:100-140`

---

## OpenAI-to-Anthropic Conversion and Tool Shaping

Tool definitions and history hygiene are managed by the tool-shaping module (`src/o2a/toolshape.js`) and rename mapping structures (`src/o2a.js`, `src/o2a/tool-renames.js`) [src/o2a.js:66-135, src/o2a/toolshape.js:1-35].

```mermaid
graph TD
    PayloadInput["Request Payload"] --> ToolShaper["renameAndCompleteTools()"]
    ToolShaper --> RenameMap["ToolRenameMap Class"]
    RenameMap --> OfficialBinder["officialForClientName()"]
    OfficialBinder --> OpaqueRenamer["clientToolWireName()"]
    ToolShaper --> HistorySanitizer["sanitizeToolHistory()"]
    HistorySanitizer --> CleanPayload["Shaped Payload Out"]
    
    sub: "Natural Language to Code Entity Space"
    classDef default stroke:#333,fill:none;
```

The tool normalization workflow:
1. Converts legacy `functions` arrays to standard tool declarations [src/o2a/toolshape.js:63-66].
2. Binds recognized tool aliases to official definitions or assigns opaque `clint_` wire identifiers via `clientToolWireName` [src/o2a.js:80-100, src/o2a/toolshape.js:72-102].
3. Appends the required official tool order set [src/o2a/toolshape.js:103-109].
4. Sanitizes execution history by removing ghost tool calls and orphaned results [src/o2a/toolshape.js:114-140].

Sources: `src/o2a.js:66-150`, `src/o2a/toolshape.js:52-118`

---

## Integration and Wiring Test Verification

End-to-end integration is validated by dedicated test suites including `scripts/aggregate-wiring-test.mjs` and `scripts/registry-test.mjs` [scripts/aggregate-wiring-test.mjs:1-27, scripts/registry-test.mjs:1-16]. 

These harnesses verify:
- Exact registry provider counts (76 providers, 507 models) [scripts/registry-test.mjs:52-56].
- Composite ID round-trip integrity and schema requirements [scripts/registry-test.mjs:78-113].
- Fallback chain switching when primary aggregate endpoints return rate limits (`429`) or authentication errors (`401`) [scripts/aggregate-wiring-test.mjs:78-139].

Sources: `scripts/aggregate-wiring-test.mjs:1-30`, `scripts/registry-test.mjs:45-77`

---

# Page: Co-Paid Lane (EAC) & Vault

# Co-Paid Lane (EAC) & Vault

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eac-abort-test.mjs](scripts/eac-abort-test.mjs)
- [src/eac.js](src/eac.js)
- [src/vault.js](src/vault.js)

</details>



This page provides a high-level overview of the co-paid lane, also known as the EAC (Ebony-Vinyl Access Channel) lane. This secure channel facilitates access to frontier LLMs through a sealed credential mechanism, host gating, signed gateway requests, and user authentication flows. The core components involved are the Vault, which manages credential sealing and host verification [src/vault.js:1-24](), and the EAC protocol, which handles secure communication and GitHub login handoff [src/eac.js:1-22]().

The co-paid lane ensures that access to premium LLM services is strictly restricted to authorized host shells and that sensitive credentials are never exposed in plaintext within the plugin package [src/vault.js:4-19]().

## Vault: Seals, Shards & Host Gating

The Vault is responsible for securely storing and managing credentials for the co-paid lane without embedding readable secrets in the codebase [src/vault.js:1-12](). At rest, secrets exist only as an AES-256-GCM seal, whose decryption key is dynamically derived from masked shards split across multiple files (`src/vault-data.js` and `src/vault-anchor.js`) [src/vault.js:6-13](). 

Before any seal can be unlocked via `openSealWith()`, the runtime verifies the running environment through host gating logic in `detectSealedHost()` [src/vault.js:73-81]() to ensure the process executes inside approved shells such as Tauri or specific web-desktop profiles [src/vault.js:14-18]().

For details, see [Vault: Seals, Shards & Host Gating](#3.3.1).

### Vault and Host Gating Architecture

```mermaid
graph TD
    title "Vault Host Gating and Seal Derivation"
    subgraph "Host Verification"
        A["detectSealedHost(env, execPath, argv, profileName)"] --> B{"Approved Host Shell?"}
    end

    subgraph "Vault Unlocking (src/vault.js)"
        B -- "Yes" --> C["unlockSealedLane()"]
        C --> D["deriveSealKey(shards)"]
        D --> E["openSealWith(unmasked, packed)"]
        B -- "No" --> F["Access Denied / Lane Dark"]
    end

    subgraph "Shards & Data"
        G["LANE_SHARDS (src/vault-data.js)"] --> D
        H["LANE_ANCHOR (src/vault-anchor.js)"] --> D
        I["LANE_SEAL (src/vault-data.js)"] --> E
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [src/vault.js:1-24]()
- [src/vault.js:73-81]()
- [src/vault.js:110-144]()

## EAC Lane Protocol & Login

The EAC Lane Protocol (`src/eac.js`) governs outbound requests over the co-paid channel, operating in either `direct` or `worker` mode [src/eac.js:4-13](). In worker mode, requests carry no secret credentials; instead, they are secured via HMAC-SHA256 request signing over a normalized payload (`timestamp`, `METHOD`, `path`, and `sha256(body)`) using a shared signing secret [src/eac.js:8-13](). 

Additionally, user authorization is handled via GitHub device/star verification workflows (`src/eac-login.js` and `src/eac-user.js`), linking active user sessions to the sealed capabilities [src/eac.js:35]().

For details, see [EAC Lane Protocol & Login](#3.3.2).

### EAC Protocol and Request Flow

```mermaid
graph TD
    title "EAC Lane Protocol Request and Signature Flow"
    subgraph "Client Request (src/eac.js)"
        A["directFetch(url, init)"] --> B{"Check AbortSignal"}
        B -- "Active" --> C["proxyFor(target)"]
        C --> D["dispatcherFor(address)"]
    end

    subgraph "Transport & User Identity"
        D --> E["node:http / node:https or undici Proxy"]
        F["readEacUser() (src/eac-user.js)"] --> G["GitHub Device/Star Authorization"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [src/eac.js:4-22]()
- [src/eac.js:35-35]()
- [src/eac.js:108-151]()

---

# Page: Vault: Seals, Shards & Host Gating

# Vault: Seals, Shards & Host Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/eac-seal-migration.md](docs/eac-seal-migration.md)
- [docs/issue-49-desktop-trust.md](docs/issue-49-desktop-trust.md)
- [scripts/mint-eac-seal-test.mjs](scripts/mint-eac-seal-test.mjs)
- [scripts/mint-eac-seal.mjs](scripts/mint-eac-seal.mjs)
- [scripts/trust-test.mjs](scripts/trust-test.mjs)
- [src/trust.js](src/trust.js)
- [src/vault-anchor.js](src/vault-anchor.js)
- [src/vault-data.js](src/vault-data.js)
- [src/vault.js](src/vault.js)

</details>



This page documents the cryptographic storage, shard derivation, host gating logic, and request trust fences protecting the co-paid lane in the codebase. It details how sensitive credentials are split across static files (`[src/vault-data.js]()` and `[src/vault-anchor.js]()`), reassembled securely via `[src/vault.js]()`, guarded against unauthorized runtime environments, and protected on the HTTP transport level via `[src/trust.js]()`.

---

## 1. Credential Sealing and Sharding Architecture

The co-paid lane's credentials and relay endpoints are never stored in plaintext within the package `[src/vault.js:4-5]()`. Instead, they reside at rest as an AES-256-GCM ciphertext (`LANE_SEAL`), while the decryption key is entirely absent from static storage `[src/vault.js:5-8]()`. The key is dynamically derived at unlock time from three masked shards split across two separate files: `[src/vault-data.js]()` and `[src/vault-anchor.js]()` `[src/vault.js:8-9]()`.

### Shard Unmasking & Key Derivation Flow

Each shard object contains a base64 seed `s` and masked shard data `w` `[src/vault-data.js:2-3](), [src/vault-anchor.js:2]().` The derivation pipeline proceeds through the following functions:

1. **`unmaskShard()`**: Takes a masked shard and its seed, applying an HKDF stream derived using `MASK_PEPPER` (`d21f0a5c7be94f13a68d20e4c9b73f58`) to XOR-unmask the raw bytes `[src/vault.js:38-39](), [src/vault.js:84-90]()`.
2. **`sealedShards()`**: Collects two shards from `LANE_SHARDS` and one from `LANE_ANCHOR` into a deterministic fixed array order `[src/vault.js:97-99](), [src/vault-anchor.js:2](), [src/vault-data.js:2-3]()`.
3. **`deriveSealKey()`**: Concatenates the unmasked shards as Initial Keying Material (IKM) and executes `crypto.hkdfSync()` with `HKDF_SALT` and `HKDF_INFO` to produce a 32-byte AES-256 key `[src/vault.js:31-33](), [src/vault.js:110-113]()`.
4. **`openSealWith()`**: Verifies and decrypts `LANE_SEAL` using AES-256-GCM with authenticated additional data (`SEAL_AAD = 'ofm-eac-desktop/v1'`), returning either a `direct` credential `{u, k}` or a `worker` gateway secret `{u, s}` `[src/vault.js:34](), [src/vault.js:126-135](), [src/vault.js:136-144]()`.

```mermaid
graph TD
    subgraph "Shard Storage Space"
        DataModule["LANE_SHARDS\n[src/vault-data.js:2-3]()"]
        AnchorModule["LANE_ANCHOR\n[src/vault-anchor.js:2]()"]
    end

    subgraph "Cryptographic Kernel Space"
        DataModule --> Unmask["unmaskShard()\n[src/vault.js:84-90]()"]
        AnchorModule --> Unmask
        Unmask --> Gather["sealedShards()\n[src/vault.js:97-99]()"]
        Gather --> Derive["deriveSealKey()\n[src/vault.js:110-113]()"]
        Derive --> Open["openSealWith()\n[src/vault.js:136-144]()"]
    end

    Open --> Result["Plaintext Credential\n({u, k} or {u, s})"]

    style DataModule fill:#fff,stroke:#333,stroke-width:2px
    style AnchorModule fill:#fff,stroke:#333,stroke-width:2px
    style Unmask fill:#fff,stroke:#333,stroke-width:2px
    style Gather fill:#fff,stroke:#333,stroke-width:2px
    style Derive fill:#fff,stroke:#333,stroke-width:2px
    style Open fill:#fff,stroke:#333,stroke-width:2px
    style Result fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 1:** Seal Key Derivation Data Flow bridging storage entities to cryptographic routines.
Sources: `[src/vault.js:84-144](), [src/vault-anchor.js:2](), [src/vault-data.js:2-3]()`

---

## 2. Host Gating & Shell Flavors

Derivation alone does not open the seal. The runtime checks whether the calling process matches an approved host environment via `detectSealedHost()` `[src/vault.js:11-18]()`. If the environment does not match, the co-paid lane remains completely dark (no routes, no roster entries, no ciphertext execution) `[src/vault.js:16-18]()`.

### Host Detection Rules

The `detectSealedHost()` function inspects `process.env`, `process.execPath`, `process.argv`, and a kernel-supplied `profileName` to classify the host into one of three flavors `[src/vault.js:73-81]()`:

* **`FLAVOR_AIO`**: Tauri desktop shell (`com.deepseek.dsh.desktop.aio` in `DSH_HOME`, bundled `node.exe` under `resources\node\`, and `web-desktop` argument) `[src/vault.js:42](), [src/vault.js:74-77]()`.
* **`FLAVOR_WEB`**: Web profile contexts (`profileName === 'web'` or `'web-desktop'`) `[src/vault.js:44](), [src/vault.js:78]()`.
* **`FLAVOR_HARNESS`**: Electron desktop host (`profileName === 'desktop'` or `'tauri'`) `[src/vault.js:43](), [src/vault.js:79]()`.

```mermaid
graph TD
    ProcessContext["Process State\n({env, execPath, argv, profileName})\n[src/vault.js:73-81]()"] --> GateCheck{"detectSealedHost()\n[src/vault.js:73-81]()"}

    GateCheck -- "DSH_HOME AIO + node.exe + web-desktop" --> FlavorAIO["FLAVOR_AIO\n[src/vault.js:42, 74-77]()"]
    GateCheck -- "profileName === web / web-desktop" --> FlavorWeb["FLAVOR_WEB\n[src/vault.js:44, 78]()"]
    GateCheck -- "profileName === desktop / tauri" --> FlavorHarness["FLAVOR_HARNESS\n[src/vault.js:43, 79]()"]
    GateCheck -- "No Match" --> NullResult["null (Lane Dark)\n[src/vault.js:80]()"]

    FlavorAIO --> Unlock["unlockSealedLane()"]
    FlavorWeb --> Unlock
    FlavorHarness --> Unlock

    style ProcessContext fill:#fff,stroke:#333,stroke-width:2px
    style GateCheck fill:#fff,stroke:#333,stroke-width:2px
    style FlavorAIO fill:#fff,stroke:#333,stroke-width:2px
    style FlavorWeb fill:#fff,stroke:#333,stroke-width:2px
    style FlavorHarness fill:#fff,stroke:#333,stroke-width:2px
    style NullResult fill:#fff,stroke:#333,stroke-width:2px
    style Unlock fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 2:** Host Gating Decision Tree mapping runtime parameters to shell flavors.
Sources: `[src/vault.js:42-45](), [src/vault.js:73-81]()`

---

## 3. Seal Minting and Offline Tooling

The offline CLI utility `[scripts/mint-eac-seal.mjs]()` generates new seal pairs from a private configuration JSON file `[scripts/mint-eac-seal.mjs:1-14](), [docs/eac-seal-migration.md:6-14]()`.

### Minting Constraints & Verification

* **Out-of-Repo Input**: The private configuration file must reside outside the repository workspace `[scripts/mint-eac-seal.mjs:48-49]()`.
* **Parameter Validation**: Requires an https URL ending in `/v1`, a signing secret of at least 32 characters without surrounding whitespace, and forbids query strings or hashes `[scripts/mint-eac-seal.mjs:15-21]()`.
* **Output Generation**: Produces `vault-data.js` (containing two shards and `LANE_SEAL`) and `vault-anchor.js` (containing the third shard `LANE_ANCHOR`) with secure file modes `[scripts/mint-eac-seal.mjs:52-58]()`.
* **Automated Testing**: `[scripts/mint-eac-seal-test.mjs]()` validates round-trip unmasking, tamper resistance, BOM handling, and redaction of secrets from stdout/stderr `[scripts/mint-eac-seal-test.mjs:11-81]()`.

Sources: `[scripts/mint-eac-seal.mjs:1-81](), [scripts/mint-eac-seal-test.mjs:1-84](), [docs/eac-seal-migration.md:1-45]()`

---

## 4. Request Trust Fence (`[src/trust.js]()`)

Because plugin routes take precedence over kernel routes in `webServer` dispatch, the `[src/trust.js]()` module implements a two-tier admission fence to prevent DNS rebinding and cross-site request forgery `[src/trust.js:1-18]()`.

### Trust Layers

1. **Host Connection Service**: Queries the composition's connection service via `connectionAdmissionView()` and evaluates `admit()` (or legacy `requestRejection()` for hosts before dsh 0.1.7) `[src/trust.js:61-113]()`. If the host service throws an error, status `503` is returned to prevent bypassing authentication `[src/trust.js:110-113]()`.
2. **Structural Replica Fence**: If no host connection service is present, `structuralRejection()` enforces `[src/trust.js:132-134]()`:
   * **Loopback Host Enforcement**: Verifies the `Host` header resolves to loopback (`127.0.0.1`, `localhost`, `[::1]`) `[src/trust.js:137-139]()`.
   * **Cross-Site Fetch Refusal**: Rejects `sec-fetch-site: cross-site` requests `[src/trust.js:140-141]()`.
   * **Origin/Referer Validation**: Ensures `Origin` and `Referer` match the request authority `[src/trust.js:142-146]()`.
   * **Desktop Relay Exception**: Permits the desktop `dsh-app://app/` Referer *only* when browser protection headers (`Origin`, `sec-fetch-site`) are absent `[src/trust.js:145-151]()`.

```mermaid
graph TD
    Request["Incoming HTTP Request\n[src/trust.js:81]()"] --> RejectionCheck{"rejectionFor()\n[src/trust.js:87-125]()"}

    RejectionCheck --> ConnectionService{"connection.admit()\nor requestRejection()\n[src/trust.js:96-109]()"}

    ConnectionService -- "Explicit Status (401/403)" --> RejectConn["Reject with Status\n[src/trust.js:99, 105]()"]
    ConnectionService -- "Service Throws Error" --> Reject503["Return 503 Admission Error\n[src/trust.js:110-113]()"]
    ConnectionService -- "Undefined (No Rejection)" --> StructuralFence{"structuralReason()\n[src/trust.js:115, 137-151]()"}

    StructuralFence -- "Non-Loopback / Cross-Site / Mismatch" --> RejectStruct["Return 403 Forbidden\n[src/trust.js:117]()"]
    StructuralFence -- "Valid Loopback / Desktop Relay" --> Allow["Allow Request (undefined)\n[src/trust.js:116]()"]

    style Request fill:#fff,stroke:#333,stroke-width:2px
    style RejectionCheck fill:#fff,stroke:#333,stroke-width:2px
    style ConnectionService fill:#fff,stroke:#333,stroke-width:2px
    style RejectConn fill:#fff,stroke:#333,stroke-width:2px
    style Reject503 fill:#fff,stroke:#333,stroke-width:2px
    style StructuralFence fill:#fff,stroke:#333,stroke-width:2px
    style RejectStruct fill:#fff,stroke:#333,stroke-width:2px
    style Allow fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 3:** Request Trust Fence Decision Flow showing admission checks in `[src/trust.js]()`.
Sources: `[src/trust.js:61-151]()`, `[scripts/trust-test.mjs:1-131]()`, `[docs/issue-49-desktop-trust.md:1-28]()`

---

Sources:
* `[src/vault.js:1-213]()`
* `[src/vault-anchor.js:1-2]()`
* `[src/vault-data.js:1-3]()`
* `[src/trust.js:1-184]()`
* `[scripts/trust-test.mjs:1-194]()`
* `[scripts/mint-eac-seal.mjs:1-81]()`
* `[scripts/mint-eac-seal-test.mjs:1-84]()`
* `[docs/eac-seal-migration.md:1-45]()`
* `[docs/issue-49-desktop-trust.md:1-28]()`

---

# Page: EAC Lane Protocol & Login

# EAC Lane Protocol & Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/eac-login-delivery.md](docs/eac-login-delivery.md)
- [docs/eac-server-login-handoff.md](docs/eac-server-login-handoff.md)
- [docs/issue-112-image-login-races.md](docs/issue-112-image-login-races.md)
- [docs/verification/2026-11-02-issue-738-icacls-grantee.md](docs/verification/2026-11-02-issue-738-icacls-grantee.md)
- [packages/standalone/channels/credentials.mjs](packages/standalone/channels/credentials.mjs)
- [packages/standalone/client-terminal.mjs](packages/standalone/client-terminal.mjs)
- [packages/standalone/workbench.mjs](packages/standalone/workbench.mjs)
- [scripts/eac-abort-test.mjs](scripts/eac-abort-test.mjs)
- [scripts/eac-auth-test.mjs](scripts/eac-auth-test.mjs)
- [scripts/eac-login-test.mjs](scripts/eac-login-test.mjs)
- [scripts/private-file-permissions-test.mjs](scripts/private-file-permissions-test.mjs)
- [src/eac-login.js](src/eac-login.js)
- [src/eac-user.js](src/eac-user.js)
- [src/eac.js](src/eac.js)
- [src/open-external.js](src/open-external.js)
- [src/picks.js](src/picks.js)
- [worker/auth-github.mjs](worker/auth-github.mjs)

</details>



## Purpose and Scope
This page details the implementation of the EAC (Co-Paid Lane) protocol and user authorization flow. It covers request signing, sealed model listings, streamed execution, abort handling within `src/eac.js` [src/eac.js:1-22](), and the GitHub device/star authorization integration managed via `src/eac-login.js` and stored securely through `src/eac-user.js` [src/eac-user.js:1-18](). The EAC lane bridges the dsh plugin environment to the Zen Gateway or worker signing gateways, enforcing secure credential isolation and per-user star verification.

Sources:
- [src/eac.js:1-22]()
- [src/eac-user.js:1-18]()

## Lane Modes and Credential Handling
The EAC lane operates in two distinct operational modes determined by the credential handed over by `src/vault.js`:

*   **`direct` mode**: Utilizes a single bearer credential that connects straight to the relay [src/eac.js:5]().
*   **`worker` mode**: Employs a signing gateway fronting the relay [src/eac.js:6-8](). Requests carry no static secret API key; instead, they include an HMAC-SHA256 signature over a normalized payload (`timestamp \n METHOD \n path \n sha256(body)`) generated using the seal's shared signing secret, accompanied by a timestamp for replay window checks [src/eac.js:8-13](). 

Credential material is ephemeral, arriving per call from the vault and residing exclusively within the active call frame. It is never logged, cached, or exposed in error payloads [src/eac.js:15-19]().

Sources:
- [src/eac.js:3-19]()

## Request Signing (`signSealedRequest`)
The `signSealedRequest` function produces the signature headers required for `worker` mode operations [src/eac.js:117]().

```mermaid
graph TD
    A["signSealedRequest(signingSecret, {method, path, body})"] --> B["ComputeSHA256Hash(body)"];
    B --> C["ConstructPayloadString(\"timestamp\\nMETHOD\\npath\\nsha256\")"];
    C --> D["CreateHmacSha256(signingSecret, payload)"];
    D --> E["OutputHeaders(\"x-ofm-timestamp\", \"x-ofm-signature\")"];
```
**Diagram: `signSealedRequest` Pipeline**

Sources:
- [src/eac.js:117-124]()

## HTTP Transport, Proxies and Abort Handling (`laneFetch`)
Unlike the free lane which may utilize a swappable global fetch, `laneFetch` directly executes requests using Node.js's native `node:http` or `node:https` layers [src/eac.js:46-71](). This isolation prevents third-party global fetch polyfills or proxy plugins from mutating request bodies, which would invalidate cryptographic signatures [src/eac.js:53-61]().

Abort signals are natively respected; pre-aborted signals reject immediately via `UpstreamError` with `CODE.aborted` without allocating sockets or parsing URLs [scripts/eac-abort-test.mjs:10-39](). Proxy routing integrates with `undici`'s `EnvHttpProxyAgent` when an HTTP/HTTPS proxy is configured [src/eac.js:128-151]().

```mermaid
graph TD
    A["directFetch(url, init)"] --> B{"signal?.aborted?"};
    B -- Yes --> C["Reject UpstreamError CODE.aborted"];
    B -- No --> D["Resolve proxyFor(target)"];
    D --> E{"Proxy Configured?"};
    E -- Yes --> F["Dispatch via undici EnvHttpProxyAgent"];
    E -- No --> G["Execute node:https request"];
    G --> H["Return ReadableStream response"];
```
**Diagram: `laneFetch` and Abort Dispatch**

Sources:
- [src/eac.js:46-151]()
- [scripts/eac-abort-test.mjs:10-39]()

## Sealed Listing and Streamed Posts
Model catalogs and streaming completion turns are fetched via dedicated protocol helpers:
*   **`fetchSealedListing`**: Issues a GET request to retrieve available models from `credential.base + "/v1/models"` under `LISTING_TIMEOUT_MS` (15 seconds) [src/eac.js:37, src/eac.js:145-151]().
*   **`postSealedStreamed`**: Dispatches POST requests to chat completion endpoints under `TURN_TIMEOUT_MS` (300 seconds), parsing incoming Server-Sent Events (SSE) via `readSse` into an asynchronous stream chunk iterator [src/eac.js:38, src/eac.js:153-160]() [src/eac.js:34]().

Sources:
- [src/eac.js:37-38]()
- [src/eac.js:34]()
- [src/eac.js:145-160]()

## GitHub Star & User Authorization (`src/eac-login.js`, `src/eac-user.js`)
To access the co-paid lane under `REQUIRE_USER_TOKEN=1`, users must authenticate through a GitHub OAuth device or browser flow and maintain a valid star on the target repository (`Ebony-Vinyl/dsh-our-free-model`) [scripts/eac-auth-test.mjs:48-49]() [worker/auth-github.mjs:46]().

```mermaid
graph TD
    A["src/eac-login.js: Start OAuth Flow"] --> B["worker/auth-github.mjs: Redirect to GitHub"];
    B --> C["User Authorizes & Stars Repository"];
    C --> D["Gateway Exchanges Code & Inspects /user/starred"];
    D -- Star Verified --> E["Mint Per-User Token & Encrypt in users.json"];
    E --> F["src/eac-user.js: writeEacUser() persists locally"];
    F --> G["Outbound Requests Include x-ofm-user Header"];
```
**Diagram: GitHub Star Authorization & Token Handoff**

Sources:
- [worker/auth-github.mjs:1-29]()
- [src/eac-user.js:1-18]()
- [scripts/eac-auth-test.mjs:48-49]()

## Private Storage and Windows DACL Permissions (`src/eac-user.js`)
User authorization state is stored locally under `DSH_HOME/our-free-model/eac-user.json` [src/eac-user.js:25-30](). To satisfy security constraints, files are written atomically via temporary files (`.tmp`) and restricted using `restrictPermissions()` [src/eac-user.js:65-70]() [src/open-external.js:81-89](). 

On Windows platforms, `restrictPermissions()` resolves the current token SID using `whoami /user` (`*<SID>`) to prevent permission corruption vulnerabilities where account names collide with computer names (Issue #738), ensuring the resulting DACL grants full control exclusively to the executing user token [src/open-external.js:63-89]() [docs/verification/2026-11-02-issue-738-icacls-grantee.md:1-51]().

Sources:
- [src/eac-user.js:25-75]()
- [src/open-external.js:63-89]()
- [docs/verification/2026-11-02-issue-738-icacls-grantee.md:1-51]()

---

# Page: Channel Pack (vendor/channel-pack)

# Channel Pack (vendor/channel-pack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/standalone/channels/business.mjs](packages/standalone/channels/business.mjs)
- [scripts/channel-credits-rpc-test.mjs](scripts/channel-credits-rpc-test.mjs)
- [scripts/channel-pack-test.mjs](scripts/channel-pack-test.mjs)
- [scripts/qoder-effort-order-test.mjs](scripts/qoder-effort-order-test.mjs)
- [vendor/channel-pack/pack.js](vendor/channel-pack/pack.js)
- [vendor/channel-pack/src/channel-pack-rpc.ts](vendor/channel-pack/src/channel-pack-rpc.ts)
- [vendor/channel-pack/src/index.ts](vendor/channel-pack/src/index.ts)
- [vendor/channel-pack/src/openai-gateway/stream.ts](vendor/channel-pack/src/openai-gateway/stream.ts)
- [vendor/channel-pack/src/qoder-adapter.ts](vendor/channel-pack/src/qoder-adapter.ts)

</details>



## Purpose and Scope

The `vendor/channel-pack` directory houses the absorbed multi-account channel pack plugin (`vendor/channel-pack/src/index.ts` [vendor/channel-pack/src/index.ts:1-154]()). It bridges numerous distinct AI coding provider backends into the host platform through a unified account pool (`AccountPool`), robust per-provider adapters, a control-plane RPC routing layer (`/api/channel-pack`), and an OpenAI-compatible gateway translation layer (`vendor/channel-pack/src/openai-gateway/stream.ts` [vendor/channel-pack/src/openai-gateway/stream.ts:1-197]()). 

This page provides a high-level architectural overview of the channel pack subsystems. For deeper implementation details, refer to the following child pages:
- [Account Pool, RPC & Credits](#3.4.1)
- [Provider Adapters & Queue Rotation](#3.4.2)
- [OpenAI Gateway Translation & Build](#3.4.3)

```mermaid
graph TD
    subgraph "Natural Language Space: Channel Pack Core"
      A["Plugin Entry & Context Apply"] --> B["Account Management & Token Ledger"]
      A --> C["Multi-Provider LLM Registration"]
      A --> D["OpenAI Protocol Translation"]
    end

    subgraph "Code Entity Space: vendor/channel-pack/src/"
      E["apply() -> index.ts"] --> F["AccountPool -> account-pool.ts"]
      E --> G["registerChannelPackRpc() -> channel-pack-rpc.ts"]
      C --> H["QoderAdapter -> qoder-adapter.ts"]
      D --> I["toOpenAiSse() -> openai-gateway/stream.ts"]
    end

    A -.-> E
    B -.-> F
    G -.-> F
    C -.-> H
    D -.-> I
```
*Sources: [vendor/channel-pack/src/index.ts:1-154](), [vendor/channel-pack/src/channel-pack-rpc.ts:1-35](), [vendor/channel-pack/src/qoder-adapter.ts:25-35](), [vendor/channel-pack/src/openai-gateway/stream.ts:179-184]()*

---

## 1. Account Pool, Management & RPC

The channel pack coordinates credentials and token quotas across multiple upstream accounts using an isolated `AccountPool` architecture. Management endpoints are exposed over HTTP via `registerChannelPackRpc`, binding under the `/api/channel-pack` namespace (`vendor/channel-pack/src/channel-pack-rpc.ts` [vendor/channel-pack/src/channel-pack-rpc.ts:1-17]()). This layer oversees credential referencing, credit balance queries, automated check-ins, backup/export mechanisms, and internal captcha supply carriers.

For detailed documentation on RPC action routing, token ledgers, auto check-in sequences, and credit balance trackers, see [Account Pool, RPC & Credits](#3.4.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
      J["Client Dashboard API Requests"] --> K["RPC Command Dispatcher"]
      K --> L["Account State Pool"]
      K --> M["Credit Ledger & Check-in Sync"]
    end

    subgraph "Code Entity Space"
      N["/api/channel-pack -> channel-pack-rpc.ts"] --> O["AccountPool -> account-pool.ts"]
      N --> P["readTokenLedger -> token-ledger.ts"]
      O --> Q["Credential Store -> @deepseek-ai/dsh-credentials"]
    end

    J -.-> N
    L -.-> O
    M -.-> P
    O -.-> Q
```
*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:1-35](), [vendor/channel-pack/src/index.ts:26-36]() *

---

## 2. Provider Adapters & Queue Rotation

The plugin integrates ten distinct vendor ecosystems by implementing duck-typed `LlmAdapter` instances. Each adapter encapsulates provider-specific authentication flows, channel-fetch utilities, cryptographic payload transformations (such as `QoderEncryptedInfer` in `qoder-adapter.ts` [vendor/channel-pack/src/qoder-adapter.ts:25-35]()), effort/thinking intensity ladder normalization, and queue-rotation retry policies.

For thorough documentation on specific adapters (Qoder, Trae, Cline, Loomy, Raccoon, MiniMax, Gemini, ZCode, LobsterAI, OpenCode) and queue-rotation policies, see [Provider Adapters & Queue Rotation](#3.4.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      R["Model Inference Request"] --> S["Provider Adapter Selection"]
      S --> T["Encrypted Upstream Execution & Effort Ordering"]
      S --> U["Queue Bounded Delay & Retry Policy"]
    end

    subgraph "Code EntitySpace"
      V["LlmAdapter -> dsh-llm"] --> W["registerQoderLlm -> qoder-adapter.ts"]
      W --> X["QoderEncryptedInfer -> qoder-wasm.ts"]
      W --> Y["sortEffortsByStrength -> qoder-adapter.ts"]
      W --> Z["parseQueueError -> model-queue.ts"]
    end

    R -.-> V
    S -.-> W
    T -.-> X
    T -.-> Y
    U -.-> Z
```
*Sources: [vendor/channel-pack/src/qoder-adapter.ts:25-63]()*

---

## 3. OpenAI Gateway Translation & Build

To support standard OpenAI tooling, the plugin features an embedded translation layer that converts upstream stream events into compliant SSE chunks (`toOpenAiSse` in `openai-gateway/stream.ts` [vendor/channel-pack/src/openai-gateway/stream.ts:179-184]()). It handles wire shape conversions for messages and responses, tool argument classifications, and token usage mapping. The entire module is assembled and packaged via automated build scripts (`scripts/build-channel-pack.mjs`) ensuring integrity gate checks.

For deeper insights into SSE parsers, wire shape mappings, tool-argument aggregations, and build tooling, see [OpenAI Gateway Translation & Build](#3.4.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
      AA["Raw Upstream Stream Chunks"] --> AB["SSE Consumption & Accumulation"]
      AB --> AC["OpenAI Chat Completion Format Translation"]
    end

    subgraph "Code Entity Space"
      AD["consumeChunk -> openai-gateway/stream.ts"] --> AE["toOpenAiSse -> openai-gateway/stream.ts"]
      AE --> AF["toOpenAiUsage -> usage.ts"]
      AE --> AG["OpenAiGatewayError -> messages.ts"]
    end

    AA -.-> AD
    AB -.-> AE
    AC -.-> AF
```
*Sources: [vendor/channel-pack/src/openai-gateway/stream.ts:1-10, 155-197]()*

---

# Page: Account Pool, RPC & Credits

# Account Pool, RPC & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/standalone/channels/business.mjs](packages/standalone/channels/business.mjs)
- [scripts/_render-probe.mjs](scripts/_render-probe.mjs)
- [scripts/auto-checkin-tick-test.mjs](scripts/auto-checkin-tick-test.mjs)
- [scripts/channel-credits-rpc-test.mjs](scripts/channel-credits-rpc-test.mjs)
- [scripts/channel-credits-ui-test.mjs](scripts/channel-credits-ui-test.mjs)
- [scripts/channel-model-actions-test.mjs](scripts/channel-model-actions-test.mjs)
- [scripts/channel-pack-test.mjs](scripts/channel-pack-test.mjs)
- [scripts/channel-pr-fixes-test.mjs](scripts/channel-pr-fixes-test.mjs)
- [scripts/channel-storage-compat-test.mjs](scripts/channel-storage-compat-test.mjs)
- [scripts/qoder-effort-order-test.mjs](scripts/qoder-effort-order-test.mjs)
- [vendor/channel-pack/pack.js](vendor/channel-pack/pack.js)
- [vendor/channel-pack/src/account-pool.ts](vendor/channel-pack/src/account-pool.ts)
- [vendor/channel-pack/src/account-probe.ts](vendor/channel-pack/src/account-probe.ts)
- [vendor/channel-pack/src/auto-checkin.ts](vendor/channel-pack/src/auto-checkin.ts)
- [vendor/channel-pack/src/backup.ts](vendor/channel-pack/src/backup.ts)
- [vendor/channel-pack/src/badge-subscription.ts](vendor/channel-pack/src/badge-subscription.ts)
- [vendor/channel-pack/src/channel-pack-rpc.ts](vendor/channel-pack/src/channel-pack-rpc.ts)
- [vendor/channel-pack/src/channel-pack-store.ts](vendor/channel-pack/src/channel-pack-store.ts)
- [vendor/channel-pack/src/cline-auth.ts](vendor/channel-pack/src/cline-auth.ts)
- [vendor/channel-pack/src/index.ts](vendor/channel-pack/src/index.ts)
- [vendor/channel-pack/src/openai-gateway/stream.ts](vendor/channel-pack/src/openai-gateway/stream.ts)
- [vendor/channel-pack/src/qoder-adapter.ts](vendor/channel-pack/src/qoder-adapter.ts)
- [vendor/channel-pack/src/types.ts](vendor/channel-pack/src/types.ts)

</details>



## Purpose and Scope

This section covers the core runtime management layers of the vendored Channel Pack plugin within the `dsh-our-free-model` architecture (`vendor/channel-pack/src/`) [vendor/channel-pack/src/index.ts:1-75](). Specifically, it details the `/api/channel-pack` Remote Procedure Call (RPC) surface, the `AccountPool` multi-account rotation engine, credential reference binding, token ledger accounting, automated daily check-ins, credit balance aggregation, and supporting infrastructure like backup/export and captcha carriers.

---

## 1. Channel Pack RPC Architecture & Methods

The Channel Pack exposes an HTTP management API mounted at `/api/channel-pack` using DSH's connection routing mechanism (`connection.fetch.register`) [vendor/channel-pack/src/channel-pack-rpc.ts:1-17](). The dispatcher routes requests based on method strings covering account management, credits, model configurations, backups, and captcha supply.

### Core RPC Method Dispatch Table

| Method Namespace | Handled Actions | Code Implementation Reference |
|------------------|-----------------|-------------------------------|
| `account.*` | `account.list`, `account.create`, `account.update`, `account.delete`, `account.reorder`, `account.refresh`, `account.retest`, `account.test`, `account.reset` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-180]() |
| `credits.*` | `credits.status`, `credits.claimAll`, `credits.balances` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-170]() |
| `model.*` | `model.list`, `model.setDisabled`, `model.setAllDisabled` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-180]() |
| `backup.*` | `backup.export`, `backup.import`, `backup.status` | [vendor/channel-pack/src/channel-pack-rpc.ts:1-130]() |
| `captcha.*` | `captcha.demand`, `captcha.carrierUrl`, `captcha.contribute` | [vendor/channel-pack/src/channel-pack-rpc.ts:100-105]() |

```mermaid
graph TD
  Client["Client UI (client.js)"] -->|POST /api/channel-pack| Dispatcher["registerChannelPackRpc (channel-pack-rpc.ts)"]
  Dispatcher -->|Account Actions| AP["AccountPool"]
  Dispatcher -->|Credit / Claim| Credits["credits.ts & Provider Check-in"]
  Dispatcher -->|Backup / Restore| Backup["backup.ts"]
  Dispatcher -->|Captcha Supply| Captcha["captcha-supply.ts"]
```
*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:1-17](), [vendor/channel-pack/src/index.ts:25-35]()*

---

## 2. Account Pool & Credential References

The `AccountPool` manages lifecycle state, priorities, and rotation policies across multi-account provider endpoints.

### Credential Binding Architecture

Accounts are stored as lightweight index entries within state files (`channel-pack/state.json`) via `ProviderAccountEntry`, while sensitive secrets are decoupled and resolved dynamically through the host credential subsystem (`ctx.credentials`) [vendor/channel-pack/src/types.ts:20-79]().

```typescript
export interface ProviderAccountEntry {
  id: string
  provider: string
  nickname: string
  enabled: boolean
  credentialRef: string
  createdAt: number
  expiresAt?: number
  refreshable: boolean
  modelRateLimits?: Record<string, number>
}
```
*Sources: [vendor/channel-pack/src/types.ts:20-38]()*

```mermaid
graph LR
  PAE["ProviderAccountEntry (state.json)"] -->|credentialRef| Creds["ctx.credentials.resolve()"]
  Creds -->|Secret Payload| Upstream["Provider Upstream API"]
  PAE -->|enabled: true| Pool["AccountPool Candidate Queue"]
```
*Sources: [vendor/channel-pack/src/types.ts:20-38](), [scripts/channel-credits-rpc-test.mjs:8-12]()*

*Sources: [vendor/channel-pack/src/types.ts:20-79](), [scripts/channel-credits-rpc-test.mjs:8-12]()*

---

## 3. Token Ledger & Usage Metrics

Usage and token consumption metrics are tracked through the token ledger persistence layer [vendor/channel-pack/src/token-ledger.ts:1-90]().

- **Ledger Storage**: Tracks daily token usage stats across model rows and historical windows (`readTokenLedger`, `readTokenLedgerDayMap`, `TOKEN_LEDGER_HISTORY_MAX_DAYS`) [vendor/channel-pack/src/token-ledger.ts:87-90]().
- **Integration**: The runtime attaches a token ledger store during initialization via `attachTokenLedgerStore` and records active metrics through `reportLedgerAccount` [vendor/channel-pack/src/index.ts:33-36]().

*Sources: [vendor/channel-pack/src/index.ts:32-36](), [vendor/channel-pack/src/token-ledger.ts:87-90]()*

---

## 4. Auto Check-In & Credit Balances

### Automated Check-In Mechanism

The automated check-in service (`vendor/channel-pack/src/auto-checkin.ts`) periodically triggers claims for providers supporting point accumulation or daily login bonuses.

- **Delay & Timing**: Defaults to a 30-second post-startup delay (`AUTO_CHECKIN_DELAY_MS`) to prevent resource contention during initialization and allow credential refresh loops to settle [vendor/channel-pack/src/auto-checkin.ts:16-28]().
- **Timezone Safety**: Dates are evaluated using UTC+8 arithmetic mapping (`utc8DateString`) to prevent drift across local system timezone changes [vendor/channel-pack/src/auto-checkin.ts:159-168]().
- **State Persistence**: Stored independently in `auto-checkin.json` to prevent state loss during shared multi-profile workspace switches [vendor/channel-pack/src/auto-checkin.ts:38-43]().

### Credit Balance Aggregation

The `credits.balances` RPC endpoint collects credit health across all configured accounts by querying provider-specific modules (e.g., Qoder, Trae, Loomy, Minimax, LobsterAI, ZCode, Gemini) [scripts/channel-credits-rpc-test.mjs:6-54](). Failed or missing credentials yield explicit error descriptions per account rather than zero-balance fabrications [scripts/channel-credits-rpc-test.mjs:57-60]().

```mermaid
sequenceDiagram
  participant Client as Client UI
  participant RPC as channel-pack-rpc.ts
  participant Creds as ctx.credentials
  participant Upstream as Provider API

  Client->>RPC: POST /api/channel-pack {method: "credits.balances"}
  RPC->>Creds: resolve(credentialRef)
  Creds-->>RPC: Token / Secrets
  RPC->>Upstream: Fetch Credit Balance / Quota
  Upstream-->>RPC: Raw Balance Payload
  RPC-->>Client: RpcCreditsBalancesResponse
```
*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:1-170](), [scripts/channel-credits-rpc-test.mjs:48-54]()*

*Sources: [vendor/channel-pack/src/auto-checkin.ts:1-168](), [scripts/channel-credits-rpc-test.mjs:4-70]()*

---

## 5. Backup, Export & Captcha Supply

- **Backup and Export**: Handled via `exportBackup` and `importBackup` implementations in `backup.ts`, allowing users to serialize and restore account pools, state configs, and credentials safely [vendor/channel-pack/src/backup.ts:1-125]().
- **Captcha Carrier**: Facilitates verification flows (such as ZCode login steps requiring external carrier pages) via `captchaDemand`, `putSuppliedParam`, and internal carrier server routes (`src/zcode-carrier-page.ts`, `src/captcha-carrier-server.ts`) [vendor/channel-pack/src/channel-pack-rpc.ts:12-16](), [vendor/channel-pack/src/captcha-supply.ts:1-105]().

*Sources: [vendor/channel-pack/src/channel-pack-rpc.ts:10-16](), [vendor/channel-pack/src/captcha-supply.ts:1-105](), [vendor/channel-pack/src/backup.ts:1-125]()*

---

# Page: Provider Adapters & Queue Rotation

# Provider Adapters & Queue Rotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/2026-10-27-channel-queue-rotation.md](docs/plans/2026-10-27-channel-queue-rotation.md)
- [scripts/channel-queue-policy-test.mjs](scripts/channel-queue-policy-test.mjs)
- [scripts/channel-queue-rotation-test.mjs](scripts/channel-queue-rotation-test.mjs)
- [vendor/channel-pack/src/channel-fetch.ts](vendor/channel-pack/src/channel-fetch.ts)
- [vendor/channel-pack/src/cline-adapter.ts](vendor/channel-pack/src/cline-adapter.ts)
- [vendor/channel-pack/src/gemini-adapter.ts](vendor/channel-pack/src/gemini-adapter.ts)
- [vendor/channel-pack/src/gemini-auth.ts](vendor/channel-pack/src/gemini-auth.ts)
- [vendor/channel-pack/src/gemini-messages.ts](vendor/channel-pack/src/gemini-messages.ts)
- [vendor/channel-pack/src/lobsterai-adapter.ts](vendor/channel-pack/src/lobsterai-adapter.ts)
- [vendor/channel-pack/src/loomy-adapter.ts](vendor/channel-pack/src/loomy-adapter.ts)
- [vendor/channel-pack/src/minimax-adapter.ts](vendor/channel-pack/src/minimax-adapter.ts)
- [vendor/channel-pack/src/minimax-messages.ts](vendor/channel-pack/src/minimax-messages.ts)
- [vendor/channel-pack/src/model-queue.ts](vendor/channel-pack/src/model-queue.ts)
- [vendor/channel-pack/src/openai-compat.ts](vendor/channel-pack/src/openai-compat.ts)
- [vendor/channel-pack/src/opencode-adapter.ts](vendor/channel-pack/src/opencode-adapter.ts)
- [vendor/channel-pack/src/opencode-auth.ts](vendor/channel-pack/src/opencode-auth.ts)
- [vendor/channel-pack/src/opencode-messages.ts](vendor/channel-pack/src/opencode-messages.ts)
- [vendor/channel-pack/src/opencode-product.ts](vendor/channel-pack/src/opencode-product.ts)
- [vendor/channel-pack/src/opencode-proxy.ts](vendor/channel-pack/src/opencode-proxy.ts)
- [vendor/channel-pack/src/opencode.ts](vendor/channel-pack/src/opencode.ts)
- [vendor/channel-pack/src/queue-rotation.ts](vendor/channel-pack/src/queue-rotation.ts)
- [vendor/channel-pack/src/raccoon-adapter.ts](vendor/channel-pack/src/raccoon-adapter.ts)
- [vendor/channel-pack/src/trae-adapter.ts](vendor/channel-pack/src/trae-adapter.ts)

</details>



## Purpose and Scope

This wiki page covers section 3.4.2 of the `dsh-our-free-model` architecture, detailing the multi-provider adapter layer and request-level queue rotation mechanisms housed within `vendor/channel-pack/`. It documents how request isolation, account switching, model-queue detection (such as Qoder code `10605`), and network proxy management (`channel-fetch.ts`) operate across the suite of integrated provider adapters (including Trae, Cline, Loomy, Raccoon, MiniMax, Gemini, ZCode, LobsterAI, OpenCode, and Qoder).

Sources: `docs/plans/2026-10-27-channel-queue-rotation.md()`, `vendor/channel-pack/src/queue-rotation.ts()`

---

## 1. Request-Level Queue Rotation & Account Pools

The channel-pack runtime isolates each inference invocation using Node.js `AsyncLocalStorage` via `withQueueAccountRotation` [vendor/channel-pack/src/queue-rotation.ts:29-55](). This ensures that dynamic credential overrides, trial exclusion lists, and authentication/credential refresh budgets remain scoped to a single request lifecycle without mutating the shared global account pool state [vendor/channel-pack/src/queue-rotation.ts:49-55]().

### Model Queue Detection and Business Codes

Upstream queues and billing limits are parsed using robust business code checks implemented in `vendor/channel-pack/src/model-queue.ts()`:
- **Queue Business Code (`10605`)**: Signifies that a model instance is temporarily queued. It triggers a `ModelQueuedError` carrying structured queue metadata (`isQueued: true`, `retryAfterMs`) [vendor/channel-pack/src/model-queue.ts:38-51]().
- **Billing Business Code (`110`)**: Signifies daily quota exhaustion (`Billing daily count exceeded`), which immediately short-circuits execution instead of erroneously triggering transport/server retries [vendor/channel-pack/src/model-queue.ts:88-93]().
- **UTC+8 Day Resets**: Day-boundary calculations for Qoder billing limits use fixed UTC+8 offsets to prevent local timezone shifts from causing premature token ledger invalidations [vendor/channel-pack/src/model-queue.ts:108-130]().

### Diagram: Queue Rotation & Account Switching Flow

```mermaid
graph TD
    subgraph "Request Isolation Space"
        Req[("Incoming LLM Request")] --> ALS["AsyncLocalStorage store.js"]
        ALS --> WQAR["withQueueAccountRotation() queue-rotation.ts"]
    end

    subgraph "Execution & Queue Detection"
        WQAR --> CallAdapter["Adapter.stream() / prepareCall()"]
        CallAdapter --> CheckResp["checkQueuedResponse() model-queue.ts"]
        CheckResp -->|Is Queued Code 10605| MQE["Throw ModelQueuedError model-queue.ts"]
        CheckResp -->|Billing Code 110| BLE["Throw Billing Limit Error"]
    end

    subgraph "Account Pool Rotation"
        MQE --> NextAcc["accountPool.getAvailableAccount() / nextAccount()"]
        NextAcc -->|Available Backup Found| RefreshCred["resolveCredential() & refresh()"]
        RefreshCred --> WQAR
        NextAcc -->|No Backup Available| Fail[("Exhausted: Throw QUEUE Error")]
    end
```
Sources: `vendor/channel-pack/src/queue-rotation.ts()`, `vendor/channel-pack/src/model-queue.ts()`, `scripts/channel-queue-rotation-test.mjs()`

---

## 2. Provider Adapter Roster & Protocol Translators

The channel pack vendor layer bridges diverse vendor APIs into the unified `LlmAdapter` contract. 

### Core Adapters Overview

| Provider Identifier | Primary Source Module | Protocol Family / Special Handling |
| :--- | :--- | :--- |
| `qoder` / `qoder-cn` | `vendor/channel-pack/src/qoder-adapter.ts` | OpenAI-compatible wire; encrypted inference; effort ladders; code `10605` queue rotation. |
| `trae` | `vendor/channel-pack/src/trae-adapter.ts` [vendor/channel-pack/src/trae-adapter.ts:1-51]() | ByteDance Trae IDE gateway; string-based reasoning effort configuration (`strongestTraeEffort`). |
| `opencode` | `vendor/channel-pack/src/opencode-adapter.ts` [vendor/channel-pack/src/opencode-adapter.ts:1-48]() | OpenCode Zen gateway; account slots + anonymous slot hybrid mixing; v2 tool shape injection (`read` and `shell`). |
| `minimax` | `vendor/channel-pack/src/minimax-messages.ts` [vendor/channel-pack/src/minimax-messages.ts:1-69]() | Anthropic Messages protocol (`/mavis/api/v1/llm/v1/messages`); `thinking` block translation and adaptive payloads. |
| `gemini` | `vendor/channel-pack/src/gemini-adapter.ts` [vendor/channel-pack/src/gemini-adapter.ts:1-44]() | Google Cloud Code Assist; signature caching (`gemini-sigstore.ts`), endpoint rotation, session overflow bumps. |
| `lobsterai` | `vendor/channel-pack/src/lobsterai-adapter.ts` [vendor/channel-pack/src/lobsterai-adapter.ts:1-50]() | YouDao LobsterAI; reasoning effort mapping (`level` vs `openclawLevel`). |
| `cline`, `loomy`, `raccoon`, `zcode` | Vendored adapter modules | Dedicated channel integrations with credential encryption and token ledger reporting. |

### Diagram: Multi-Adapter Request Dispatch & Protocol Translation

```mermaid
graph TD
    subgraph "Adapter Layer"
        OpeAdp["OpenCodeAdapter opencode-adapter.ts"] --> OpeComp["openai-compat.ts serializeMessages()"]
        TraeAdp["TraeAdapter trae-adapter.ts"] --> TraeWire["trae.ts transformToSOLOBody()"]
        MiniAdp["MiniMaxAdapter minimax-adapter.ts"] --> MiniMsg["minimax-messages.ts buildMinimaxMessagesPayload()"]
        GemAdp["GeminiAdapter gemini-adapter.ts"] --> GemMsg["gemini-messages.ts translateGeminiRequest()"]
    end

    subgraph "Queue & Transport Wrap"
        OpeComp --> QRotation["withQueueAccountRotation() queue-rotation.ts"]
        TraeWire --> QRotation
        MiniMsg --> QRotation
        GemMsg --> QRotation
    end

    subgraph "Network Outlet"
        QRotation --> ChanFetch["createChannelFetch() channel-fetch.ts"]
        ChanFetch --> Upstream[("Upstream AI Endpoint")]
    end
```
Sources: `vendor/channel-pack/src/trae-adapter.ts()`, `vendor/channel-pack/src/opencode-adapter.ts()`, `vendor/channel-pack/src/minimax-messages.ts()`, `vendor/channel-pack/src/gemini-adapter.ts()`, `vendor/channel-pack/src/lobsterai-adapter.ts()`

---

## 3. Channel Fetch, Network Proxies & Error Classification

Network egress for all channel requests is managed by `createChannelFetch` in `vendor/channel-pack/src/channel-fetch.ts()` [vendor/channel-pack/src/channel-fetch.ts:113-160]() to ensure credential leakage prevention and reliable proxy resolution.

### Proxy Resolution Hierarchy

When executing an upstream request, `createChannelFetch` evaluates routing outlets in strict priority order:

| Priority | Outlet Type | Description |
| :---: | :--- | :--- |
| 1 | **Caller-Specified Dispatcher** | Respects explicit `dispatcher` options provided in request init [vendor/channel-pack/src/channel-fetch.ts:126-130](). |
| 2 | **Loopback Bypass** | Localhost and loopback IPs (`127.0.0.1`, `[::1]`) bypass egress proxies directly [vendor/channel-pack/src/channel-fetch.ts:131-133](). |
| 3 | **Plugin Outlet Proxy** | Uses active host outlet subscriptions (e.g. Mihomo / egress proxy) [vendor/channel-pack/src/channel-fetch.ts:134-138](). |
| 4 | **Environment Proxy** | Evaluates `HTTPS_PROXY`, `HTTP_PROXY`, and `ALL_PROXY`, respecting `NO_PROXY` exception patterns [vendor/channel-pack/src/channel-fetch.ts:139-145](). |
| 5 | **Windows Registry Proxy** | On Windows platforms (`win32`), queries `HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings` via `reg.exe` with a 30-second cache TTL [vendor/channel-pack/src/channel-fetch.ts:26-37, 146-155](). |
| 6 | **Direct Connection** | Falls back to direct global `fetch` if no proxy rules match [vendor/channel-pack/src/channel-fetch.ts:156-159](). |

### Network Error Classification

Underlying network exceptions are wrapped into `ChannelNetworkError` instances with standardized DSH retry classification codes (`TRANSPORT` or `TIMEOUT`) to ensure transient network jitter triggers proper backoff attempts [vendor/channel-pack/src/channel-fetch.ts:79-100](). Sensitive authentication tokens, OAuth codes, and proxy passwords are scrubbed from all error messages [vendor/channel-pack/src/channel-fetch.ts:78-79]().

Sources: `vendor/channel-pack/src/channel-fetch.ts()`

---

# Page: OpenAI Gateway Translation & Build

# OpenAI Gateway Translation & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gateway-tool-message-compat.md](docs/gateway-tool-message-compat.md)
- [docs/plans/2026-10-25-issue-474-tool-args-classification.md](docs/plans/2026-10-25-issue-474-tool-args-classification.md)
- [docs/verification/2026-10-25-issue-474-tool-args-classification.md](docs/verification/2026-10-25-issue-474-tool-args-classification.md)
- [packages/standalone/channels/contracts.mjs](packages/standalone/channels/contracts.mjs)
- [scripts/build-channel-pack.mjs](scripts/build-channel-pack.mjs)
- [scripts/channel-pack-gate-test.mjs](scripts/channel-pack-gate-test.mjs)
- [scripts/gateway-source-test.mjs](scripts/gateway-source-test.mjs)
- [scripts/lib/channel-pack-gate.mjs](scripts/lib/channel-pack-gate.mjs)
- [scripts/lib/channel-pack-kernel.mjs](scripts/lib/channel-pack-kernel.mjs)
- [scripts/standalone-channels-test.mjs](scripts/standalone-channels-test.mjs)
- [scripts/standalone-package-design.md](scripts/standalone-package-design.md)
- [scripts/standalone-third-party.txt](scripts/standalone-third-party.txt)
- [vendor/channel-pack/NOTICE.md](vendor/channel-pack/NOTICE.md)
- [vendor/channel-pack/src/openai-gateway/messages.ts](vendor/channel-pack/src/openai-gateway/messages.ts)
- [vendor/channel-pack/src/openai-gateway/responses.ts](vendor/channel-pack/src/openai-gateway/responses.ts)
- [vendor/channel-pack/src/sse.ts](vendor/channel-pack/src/sse.ts)

</details>



This page covers the technical architecture of the `vendor/channel-pack` OpenAI gateway translation layer, wire protocol converters (`messages.ts`, `responses.ts`, `stream.ts`, `sse.ts`), tool-argument classification, the esbuild build pipeline (`scripts/build-channel-pack.mjs`), regression safety gates (`scripts/lib/channel-pack-gate.mjs`), and upstream attribution/licensing notices.

---

## 1. OpenAI Gateway Translation & Wire Shapes

The channel pack exposes an OpenAI-compatible translation boundary allowing clients expecting standard OpenAI APIs to invoke diverse LLM providers managed by the account pool. Request translation is partitioned into Chat Completions (`/v1/chat/completions`) and Responses API (`/v1/responses`) endpoints.

### Request Parsing and Normalization

Incoming requests are parsed against strict typing contracts (`OpenAiChatRequest` and `OpenAiResponsesRequest`). 
- `OpenAiChatRequest` processes standard OpenAI payload attributes including `messages`, `tools`, `temperature`, and `reasoning_effort` [vendor/channel-pack/src/openai-gateway/messages.ts:57-68]().
- `OpenAiResponsesRequest` maps alternative fields such as `input`, `instructions`, and `max_output_tokens` [vendor/channel-pack/src/openai-gateway/responses.ts:67-87]().

Reasoning effort normalization [vendor/channel-pack/src/openai-gateway/messages.ts:118-152]() returns a tri-state value:
1. `string`: An exact or mapped provider-supported effort identifier.
2. `undefined`: The user omitted the parameter entirely.
3. `null`: The user requested reasoning, but the target model lacks support, signaling the gateway to omit the parameter rather than fail the request.

Image contents and multi-modal attachments are translated uniformly via `partsFromContent`, converting `image_url` blocks into internal `ImageBlock` structures using an injected attachment bridge [vendor/channel-pack/src/openai-gateway/messages.ts:165-199]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserPromptWithImageAndReasoningHigh"]
    B["ClientChatRequestPayload"]
  end
  subgraph "CodeEntitySpace"
    C["OpenAiChatRequest"]
    D["normalizeReasoningEffort"]
    E["partsFromContent"]
    F["GenerateOptions"]
  end
  A --> B
  B --> C
  C --> D
  C --> E
  D --> F
  E --> F
```

Sources: [vendor/channel-pack/src/openai-gateway/messages.ts:57-199](), [vendor/channel-pack/src/openai-gateway/responses.ts:67-87]()

---

## 2. Stream Parsing & Tool-Argument Classification

Streaming responses from heterogeneous provider endpoints are parsed via `sse.ts` and translated into OpenAI Server-Sent Events (SSE) via `toOpenAiSse` in `stream.ts`. 

### Tool-Argument Classification
Tool calls often stream arguments across multiple delta chunks as fragmented JSON strings. The gateway classifies tool arguments by tracking index-based accumulation states:
- Initial chunks establish tool call metadata (`id`, `type`, function name).
- Subsequent chunks accumulate raw argument string segments.
- Complete arguments are parsed and validated against `ToolSchema` definitions before downstream execution or forwarding.

Sources: [vendor/channel-pack/src/openai-gateway/messages.ts:1-23](), [vendor/channel-pack/src/openai-gateway/responses.ts:1-65]()

---

## 3. Build Pipeline & Regression Gates

Because shipping a large source tree of ~360 individual files would exceed the release manifest limit (capped at 80 files to protect against unbounded upgrade downloads), the entire `vendor/channel-pack/src` tree is bundled into a single self-contained artifact: `vendor/channel-pack/pack.js` [vendor/channel-pack/NOTICE.md:1-22](), [scripts/build-channel-pack.mjs:1-27]().

### Build Execution and Staging
The build script (`scripts/build-channel-pack.mjs`) invokes `esbuild` with specific rules:
- **External modules**: Host-provided kernel modules (`@deepseek-ai/*`) and platform builtins (`node:*`) remain external to prevent identity mismatches with Cordis contexts and the live LLM registry [scripts/build-channel-pack.mjs:66-77]().
- **Inlined dependencies**: Package-internal dependencies such as `undici` are inlined to keep the channel pack self-contained [scripts/build-channel-pack.mjs:13-20]().
- **Staging workflow**: The bundle is written to a temporary staging file (`pack.js.build-<pid>`) and is only moved into place via `renameSync` after passing validation and regression gates [scripts/build-channel-pack.mjs:28-38](), [scripts/build-channel-pack.mjs:134-136]().

### Regression Gate (`channel-pack-gate.mjs`)
To prevent silent logic drops caused by building from a stale source tree (Issue #572), `scripts/lib/channel-pack-gate.mjs` inspects the shipped bundle against a list of mandatory durable markers (`PACK_MARKERS`) [scripts/lib/channel-pack-gate.mjs:1-32](). If a rebuild drops any required code marker count, the build aborts with an error [scripts/build-channel-pack.mjs:111-123]().

```mermaid
graph TD
  subgraph "BuildPipeline"
    A["vendor_channel_pack_src"] --> B["esbuild_build"]
    B --> C["staging_bundle"]
    C --> D["markerRegressions"]
    D --> E["pack_js_outfile"]
  end
  subgraph "GateChecks"
    F["PACK_MARKERS"] --> D
    G["issue_572_guard"] --> D
  end
```

Sources: [scripts/build-channel-pack.mjs:1-139](), [scripts/lib/channel-pack-gate.mjs:1-63](), [scripts/channel-pack-gate-test.mjs:1-88]()

---

## 4. Notices, Provenance, & Third-Party

The vendored channel pack originates from the MIT-licensed upstream implementation by Jet (`iJetLi`), adapted and integrated into the host environment [vendor/channel-pack/NOTICE.md:1-12]().

### OFM Local Modifications
- `src/index.ts` accepts an optional `disableOpencode` mounting configuration, bypassing redundant OpenCode adapters while preserving custom credential storage.
- Browser UI code is excluded from the vendor pack; management operations are exposed via host RPC endpoints (`/api/channel-pack`) [vendor/channel-pack/NOTICE.md:41-51]().

### Third-Party Dependencies
Standalone and channel pack distributions include external runtimes and libraries under permitted licenses (such as React 19 and Undici 8) documented within `scripts/standalone-third-party.txt` [scripts/standalone-third-party.txt:1-55]().

Sources: [vendor/channel-pack/NOTICE.md:1-51](), [scripts/standalone-third-party.txt:1-55]()

---

# Page: Gateway Worker

# Gateway Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gateway-disconnect-test.mjs](scripts/gateway-disconnect-test.mjs)
- [scripts/vault-test.mjs](scripts/vault-test.mjs)
- [worker/README.md](worker/README.md)
- [worker/dashboard.html](worker/dashboard.html)
- [worker/entry.js](worker/entry.js)
- [worker/gateway-node.mjs](worker/gateway-node.mjs)
- [worker/worker.js](worker/worker.js)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



The Gateway Worker component acts as a secure front-end for upstream AI services, specifically designed for the co-paid lane (EAC). It can be deployed as a Cloudflare Worker or run as a Node.js application, providing a consistent validation and forwarding layer. This component is the sole holder of the actual upstream API key, ensuring that the client-side plugin never directly exposes this sensitive credential. Instead, the plugin sends signed requests to the Gateway Worker, which then verifies the signature, applies various access controls, and forwards the request to the upstream relay with the real API key.

This page provides a high-level overview of the Gateway Worker's architecture and its deployment options. For detailed information on specific functionalities, please refer to the child pages.

## Worker Request Handling & Node Shim

The core logic for handling requests and verifying signatures resides in `worker/worker.js` [worker/worker.js:1-188](). This script implements the signature verification process, checking `x-ofm-timestamp` and `x-ofm-signature` headers against configured `SIGNING_SECRETS` [worker/worker.js:124-135](). It also enforces model allowlists via the `MODELS` environment variable [worker/worker.js:137-142]() and body size limits (`MAX_BODY_BYTES`) [worker/worker.js:118-119]().

The `worker/gateway-node.mjs` [worker/gateway-node.mjs:1-601]() file serves as a Node.js shim that adapts Node's HTTP server to the Web `fetch(request, env, ctx)` contract, allowing the same core `worker.js` logic to run in a self-hosted Node.js environment. This shim adds self-hosted-only features such as per-IP concurrency limits, rate limiting, and analytics [worker/gateway-node.mjs:9-16]().

For a detailed breakdown of the request handling flow, signature verification, environment configuration, and the specific features provided by the Node.js shim, see [Worker Request Handling & Node Shim](#4.1).

Sources:
- [worker/worker.js:1-188]()
- [worker/gateway-node.mjs:1-601]()

## Gateway Auth Gate & Dashboard

The Node.js shim (`worker/gateway-node.mjs`) includes an admin dashboard accessible via a token-gated `/stats` endpoint [worker/gateway-node.mjs:28-29](). This dashboard (`worker/dashboard.html`) [worker/README.md:29]() provides analytics such as request heatmaps, token consumption by IP and model, and concurrency peaks. These statistics are persisted to a `stats.json` file [worker/gateway-node.mjs:53]() and pruned periodically [worker/gateway-node.mjs:122-133]().

Deployment of the Cloudflare Worker can be done directly through the Cloudflare dashboard or using the `wrangler` CLI tool, as configured by `worker/wrangler.toml` [worker/wrangler.toml:1-29](). The GitHub OAuth authorization flow and user token gating are handled via `worker/auth-github.mjs`.

For an in-depth look at the dashboard features, the GitHub authorization gate, how to deploy the Cloudflare Worker, and the deployment verification process, see [Gateway Auth Gate & Dashboard](#4.2).

Sources:
- [worker/gateway-node.mjs:28-29]()
- [worker/gateway-node.mjs:53]()
- [worker/gateway-node.mjs:122-133]()
- [worker/README.md:29]()
- [worker/wrangler.toml:1-29]()

### Gateway Worker Architecture

The following diagram illustrates the high-level architecture of the Gateway Worker, showing its role between the client plugin and the upstream AI relay.

```mermaid
graph TD
    subgraph "Client Plugin (dsh-our-free-model)"
        A["Signed Request"] --> B["EAC Lane Protocol"]
    end

    subgraph "Gateway Worker (Cloudflare Worker / Node.js Shim)"
        B --> C["Request Handler (worker.js)"]
        C --> D["Signature Verification"]
        D --> E["Access Control (Models, Body Size)"]
        E --> F["Rate Limiting / Concurrency (gateway-node.mjs)"]
        F --> G["Upstream API Key Injection"]
        G --> H["Forward Request"]
    end

    subgraph "Upstream AI Relay"
        H --> I["AI Service"]
    end

    I --> J["AI Response"]
    J --> H
    H --> F
    F --> E
    E --> D
    D --> C
    C --> B
    B --> K["Streamed Response"]

    subgraph "Node.js Shim Specific Features"
        F --> L["Analytics & Stats (gateway-node.mjs)"]
        L --> M["Admin Dashboard (dashboard.html)"]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [worker/worker.js:1-188]()
- [worker/gateway-node.mjs:1-601]()
- [worker/README.md:3-7]()

### Gateway Worker Request Flow

This diagram details the internal request processing within the Gateway Worker, highlighting the interaction between `worker.js` and `gateway-node.mjs` components.

```mermaid
graph TD
    A["Client Request"] --> B["Cloudflare Worker / Node.js HTTP Server"]

    subgraph "Core Worker Logic (worker.js)"
        B --> C["fetch(request, env, ctx)"]
        C --> D["URL Parsing & Mount Prefix Handling"]
        D --> E["Route Matching (e.g., GET /v1/models, POST /v1/chat/completions)"]
        E -- "If no match" --> F["404 Not Found"]
        E -- "If match" --> G["Body Size Check (MAX_BODY_BYTES)"]
        G -- "If too large" --> H["413 Request Body Too Large"]
        G -- "If OK" --> I["Signature Verification (x-ofm-timestamp, x-ofm-signature)"]
        I -- "If invalid/expired" --> J["401 Request Signature Rejected"]
        I -- "If valid" --> K["Model Allowlist Check (MODELS)"]
        K -- "If not allowed" --> L["403 Model Not Available"]
    end

    subgraph "Node.js Shim Specific Logic (gateway-node.mjs)"
        K -- "If allowed" --> M["Rate Limiting (RATE_LIMITER)"]
        M -- "If rate limited" --> N["429 Too Many Requests"]
        M -- "If OK" --> O["Concurrency Limit (CONCURRENCY_PER_IP)"]
        O -- "If concurrent limit exceeded" --> P["429 Too Many Requests"]
        O -- "If OK" --> Q["Record Analytics (analytics.record)"]
    end

    Q --> R["Inject UPSTREAM_API_KEY"]
    R --> S["Forward Request to UPSTREAM_URL"]
    S --> T["Upstream Response"]
    T --> U["Process Upstream Response"]
    U --> V["Return Response to Client"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke-width:2px
    style V fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [worker/worker.js:98-146]()
- [worker/gateway-node.mjs:137-144]()
- [worker/gateway-node.mjs:17-40]()

---

# Page: Worker Request Handling & Node Shim

# Worker Request Handling & Node Shim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gateway-disconnect-test.mjs](scripts/gateway-disconnect-test.mjs)
- [scripts/vault-test.mjs](scripts/vault-test.mjs)
- [worker/README.md](worker/README.md)
- [worker/dashboard.html](worker/dashboard.html)
- [worker/entry.js](worker/entry.js)
- [worker/gateway-node.mjs](worker/gateway-node.mjs)
- [worker/worker.js](worker/worker.js)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



This section (4.1) covers the detailed technical implementation of the gateway worker and its Node.js shim counterpart that collectively handle incoming requests for the EAC co-paid lane. This lane acts as a secure front for forwarding signed client requests to upstream Large Language Model (LLM) relay services. The key files involved are:

- `worker/worker.js`: Cloudflare Worker implementation of the gateway.
- `worker/gateway-node.mjs`: Node.js shim to run the same gateway logic in self-hosted environments.
- `worker/README.md`: Documentation and deployment notes scoped to the worker.
- `worker/wrangler.toml`: Configuration for Cloudflare Worker environment.
- `worker/entry.js`: EAC stats sidebar entry injector script for New API panels.

Sources: `worker/worker.js:1-38`(), `worker/gateway-node.mjs:1-83`(), `worker/README.md:1-10`(), `worker/entry.js:1-10`()

---

## 1. Purpose & Scope

The worker and its Node.js shim serve as the **trusted gateway** in the EAC co-paid lane architecture. This gateway:

- Receives incoming HTTP requests signed by client plugins (which carry no secret relay credentials).
- Verifies request signatures against shared signing secrets to authenticate requests and prevent replay.
- Enforces access control for allowed routes and model whitelists.
- Enforces request body size limits (measured via raw byte length to correctly handle multibyte characters) and optional per-IP rate limiting.
- Forwards valid requests to the secured upstream relay endpoint with the real API key.
- Records per-IP analytics on concurrency, tokens processed, refusals, and model usage (in the Node shim).
- Exposes an admin dashboard (`/stats`), JSON feed (`/stats-data`), and public capacity endpoint (`/pool`) in self-hosted deployments.

Sources: `worker/worker.js:116-144`(), `worker/gateway-node.mjs:1-58`(), `worker/README.md:11-34`()

---

## 2. Worker Implementation — `worker/worker.js`

### 2.1 Overview

The Cloudflare Worker implementation is a single-file, zero-dependency environment script that exposes a `fetch` handler conforming to the standard Web `fetch(request, env, ctx)` interface [worker/worker.js:97-98](). It acts as an authentication and routing proxy in front of the upstream AI relay.

### 2.2 Request Signature Verification

Clients sign requests using HMAC-SHA256 over a message composed of:

```
<timestamp>\n<METHOD>\n<path>\n<sha256(body)>
```

where the body hash is hex-encoded SHA-256 of the raw request text [worker/worker.js:137](). The signature is sent in request headers:

- `x-ofm-timestamp`: Unix timestamp in milliseconds [worker/worker.js:131]().
- `x-ofm-signature`: hex-encoded HMAC signature [worker/worker.js:132]().

The worker verifies:
- Timestamp is within a configured replay window (`CLOCK_SKEW_SECONDS`, default 600 seconds) [worker/worker.js:116]().
- Signature matches one of the configured comma-separated secrets (`SIGNING_SECRETS`) [worker/worker.js:128,139-140](). Verification uses constant-time compare (`timingSafeEqual`) [worker/worker.js:69-74,140]().

Sources: `worker/worker.js:69-90`(), `worker/worker.js:116-142`()

### 2.3 Route Filtering & Model Allowlist

Only two routes are accepted, defined by `ROUTES` [worker/worker.js:92-95]():
- `GET /v1/models`
- `POST /v1/chat/completions`

Routes outside these are rejected with 404 [worker/worker.js:114](). If a model allowlist is set via `MODELS` (comma-separated), any chat completion request is checked against the `model` field in the JSON body, and disallowed models return 403 Forbidden [worker/worker.js:144]().

Sources: `worker/worker.js:91-95`(), `worker/worker.js:114-144`()

### 2.4 Request Size Limits & Body Sniffing

Requests with bodies larger than `MAX_BODY_BYTES` (default 8 MiB) are rejected with 413 Payload Too Large [worker/worker.js:125](). Body size calculation reads `request.arrayBuffer()` to ensure raw byte length (rather than UTF-16 code units) is measured, preventing multibyte payload bypasses [worker/worker.js:117-126]().

Sources: `worker/worker.js:116-126`(), `scripts/vault-test.mjs:49-73`()

---

## 3. Node Shim & Self-Hosted Features — `worker/gateway-node.mjs`

### 3.1 Purpose & Architecture

`gateway-node.mjs` adapts `worker.js` to run in a Node.js HTTP server environment [worker/gateway-node.mjs:1-9](). While utilizing the exact same signature validation logic, it adds self-hosted operational layers:
- Per-IP concurrency limits on chat turns (`CONCURRENCY_PER_IP`, default 5) [worker/gateway-node.mjs:40]()
- Per-IP fixed-window rate limiting (`RATE_LIMIT_PER_MINUTE`, `RATE_LIMIT_PER_DAY`) [worker/gateway-node.mjs:38-39]()
- Salted IP hashing for privacy-preserving analytics persisted to disk (`STATS_PATH`, `./stats.json`) [worker/gateway-node.mjs:53,120-123]()
- Public `/pool` snapshot endpoint reflecting pool pressure (`POOL_PRESSURE_BUSY`, `POOL_PRESSURE_OVER`) [worker/gateway-node.mjs:41-50]()
- SSE prelude flushing (`SSE_PRELUDE_SECONDS`) to prevent gateway/proxy timeouts during long model thinking phases [worker/gateway-node.mjs:27-33]()

Sources: `worker/gateway-node.mjs:1-83`()

### 3.2 Concurrency, Disconnect Cleanup & Pool Endpoint

The Node shim tracks in-flight chat turns per IP. To prevent dropped client connections from locking concurrency slots permanently (issue #680), a close/abort listener ensures slots and upstream relay connections are torn down immediately if the caller disconnects while awaiting headers [scripts/gateway-disconnect-test.mjs:1-155](). The `/pool` endpoint returns the current active concurrency count and capacity status.

Sources: `scripts/gateway-disconnect-test.mjs:1-155`()

---

## 4. Panel Entry Injector — `worker/entry.js`

`worker/entry.js` is a lightweight browser script provided by the gateway at `{mount}/entry.js` [worker/entry.js:1-10](). When injected by an upstream proxy (e.g., Nginx) into New API panels before `</body>`, it observes the admin sidebar DOM using a `MutationObserver`, clones the "System Info" entry, renames it to "EAC 看板", and points it to `/eac/stats` [worker/entry.js:10-61]().

Sources: `worker/entry.js:1-62`()

---

## 5. Environment Configuration & Deployment

| Variable | Purpose | Default / Notes |
| :--- | :--- | :--- |
| `UPSTREAM_URL` | Base URL of upstream relay endpoint (`https://.../v1`) | Mandatory [worker/README.md:135]() |
| `UPSTREAM_API_KEY` | Relay credential, added as Bearer token | Mandatory [worker/README.md:136]() |
| `SIGNING_SECRETS` | Comma-separated HMAC secrets for verifying requests | Mandatory [worker/README.md:137]() |
| `MODELS` | Comma-separated allowlist of models for chat completions | Optional; empty allows all [worker/wrangler.toml:7]() |
| `CLOCK_SKEW_SECONDS` | Replay window in seconds | 600 [worker/wrangler.toml:9]() |
| `MAX_BODY_BYTES` | Request body size cap in bytes | 8,388,608 (8 MiB) [worker/wrangler.toml:11]() |
| `MOUNT_PREFIX` | Sub-path mount prefix (e.g., `/eac`) | Empty (root) [worker/wrangler.toml:13-15]() |
| `CONCURRENCY_PER_IP` | Max active chat completions per IP (Node shim) | 5 [worker/gateway-node.mjs:40]() |
| `RATE_LIMIT_PER_MINUTE` | Rate limit per IP per minute (Node shim) | 60 [worker/gateway-node.mjs:38]() |
| `RATE_LIMIT_PER_DAY` | Rate limit per IP per day (Node shim) | 1000 [worker/gateway-node.mjs:39]() |
| `ADMIN_TOKEN` | Token for `/stats` dashboard access | Omit disables dashboard [worker/gateway-node.mjs:52]() |
| `STATS_PATH` | Analytics storage file path | `./stats.json` [worker/gateway-node.mjs:53]() |

Sources: `worker/README.md:1-68`(), `worker/wrangler.toml:1-30`()

---

## 6. Data Flow of a Request

```mermaid
sequenceDiagram
  participant Client
  participant GatewayWorker as "worker/worker.js"
  participant UpstreamRelay

  Client->>GatewayWorker: "POST /v1/chat/completions (signed)"
  GatewayWorker->>GatewayWorker: "sha256Hex(body) & hmacHex(secret)"
  GatewayWorker->>GatewayWorker: "Validate timestamp (CLOCK_SKEW_SECONDS)"
  GatewayWorker->>GatewayWorker: "Check route & MODELS allowlist"
  GatewayWorker->>UpstreamRelay: "Forward with UPSTREAM_API_KEY Bearer"
  UpstreamRelay->>GatewayWorker: "SSE Stream / Response"
  GatewayWorker->>Client: "Proxy response"
```
Sources: `worker/worker.js:97-144`()

---

## 7. Key Code Entities Summary

| Concept | Code Entity / Symbol | File (lines) |
| :--- | :--- | :--- |
| Cloudflare fetch handler | `export default { fetch(request, env, ctx) { ... } }` | `worker/worker.js:97-189`() |
| Cryptographic helpers | `hmacHex`, `sha256Hex`, `timingSafeEqual` | `worker/worker.js:69-89`() |
| Route definitions | `ROUTES` lookup map | `worker/worker.js:91-95`() |
| Node HTTP server shim | `createGatewayServer(env)` | `worker/gateway-node.mjs:1-100`() |
| Sidebar injector script | IIFE script with `MutationObserver` | `worker/entry.js:10-61`() |

Sources: `worker/worker.js:69-95`(), `worker/gateway-node.mjs:1-100`(), `worker/entry.js:10-61`()

---

## 8. Mermaid Diagrams

### Diagram 1: Request Processing & Code Entity Mapping

```mermaid
graph TD
  Req[ClientHttpRequest] --> WorkerFetch["worker/worker.js fetch()"]
  WorkerFetch --> ParsePath["Route Inspection ROUTES"]
  ParsePath --> BodyCheck["MAX_BODY_BYTES arrayBuffer() check"]
  BodyCheck --> SigVerify["sha256Hex() & hmacHex() & timingSafeEqual()"]
  SigVerify --> ModelAllow["MODELS allowlist filter"]
  ModelAllow --> ForwardUpstream["Upstream Relay fetch()"]
```
Sources: `worker/worker.js:97-144`()

---

### Diagram 2: Node Shim Concurrency & Analytics Architecture

```mermaid
graph TB
  NodeServer["gateway-node.mjs createGatewayServer()"] --> ConcurrencyLimit["CONCURRENCY_PER_IP counter"]
  NodeServer --> RateLimit["Rate Limiter (Min/Day)"]
  NodeServer --> AnalyticsEngine["Per-IP Salted Hash Analytics (STATS_PATH)"]
  NodeServer --> PoolSnapshot["/pool Status Endpoint"]
  NodeServer --> AdminDashboard["/stats Dashboard & /stats-data Feed"]
```
Sources: `worker/gateway-node.mjs:1-83`()

---

### Sources

- `worker/worker.js:1-189`
- `worker/gateway-node.mjs:1-100`
- `worker/README.md:1-68`
- `worker/wrangler.toml:1-30`
- `worker/entry.js:1-61`
- `scripts/vault-test.mjs:49-73`
- `scripts/gateway-disconnect-test.mjs:1-155`

---

# Page: Gateway Auth Gate & Dashboard

# Gateway Auth Gate & Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/eac-login-delivery.md](docs/eac-login-delivery.md)
- [docs/eac-server-login-handoff.md](docs/eac-server-login-handoff.md)
- [docs/issue-112-image-login-races.md](docs/issue-112-image-login-races.md)
- [scripts/eac-auth-test.mjs](scripts/eac-auth-test.mjs)
- [scripts/eac-login-test.mjs](scripts/eac-login-test.mjs)
- [scripts/gateway-disconnect-test.mjs](scripts/gateway-disconnect-test.mjs)
- [scripts/vault-test.mjs](scripts/vault-test.mjs)
- [src/eac-login.js](src/eac-login.js)
- [worker/README.md](worker/README.md)
- [worker/auth-github.mjs](worker/auth-github.mjs)
- [worker/dashboard.html](worker/dashboard.html)
- [worker/entry.js](worker/entry.js)
- [worker/gateway-node.mjs](worker/gateway-node.mjs)
- [worker/worker.js](worker/worker.js)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



This page details the implementation of the EAC Gateway's GitHub authorization gate (`worker/auth-github.mjs`), the operational dashboard and `/stats-data` admin API (`worker/dashboard.html`, `worker/gateway-node.mjs`), sidebar injection (`worker/entry.js`), and Cloudflare/Node deployment configuration (`wrangler.toml`). The authorization gate protects the upstream relay credentials by requiring authenticated GitHub users to star the repository, while the dashboard provides real-time traffic statistics and usage heatmaps.

---

## 1. GitHub Authorization Gate & OAuth Flow (`worker/auth-github.mjs`)

The co-paid lane (EAC) separates client-facing distribution from upstream credentials. Because any client install can extract the signing secret, the per-user authorization gate resides exclusively on the gateway (`worker/auth-github.mjs`), which acts as the sole gatekeeper before relay keys are exposed.

### 1.1. Network Transport: `nodeFetch`
Standard global fetch implementations (such as `undici`) often encounter connectivity timeouts when communicating with GitHub APIs on certain hosting environments. To ensure robust operation, the authorization gate implements a dedicated wrapper around `node:https` and `node:http` (`[worker/auth-github.mjs:68-107]()`). This helper returns a fetch-compatible response shape (`ok`, `status`, `headers.get()`, `text()`, `json()`) supporting AbortSignals and proper request buffering.

### 1.2. OAuth Protocol & Token Lifecycle
The authorization handshake coordinates between the plugin, the gateway, and GitHub OAuth endpoints (`[worker/auth-github.mjs:1-35]`, `[src/eac-login.js:8-115]()`):
1. **Start**: The client initiates a login session by requesting `{mount}/auth/github/start?link=<link>` (`[src/eac-login.js:68-70]()`), which generates a signed OAuth state and issues a `302` redirect to GitHub (`[worker/auth-github.mjs]` implementation).
2. **Callback**: The browser completes GitHub sign-in, redirecting back to `{mount}/auth/github/callback?code=...&state=...`. The gateway exchanges the authorization code for an access token via `https://github.com/login/oauth/access_token` (`[worker/auth-github.mjs]` codebase).
3. **Star Verification**: The gateway queries `GET https://api.github.com/user` and verifies repository ownership via `GET https://api.github.com/user/starred/<REQUIRE_STAR_REPO>` (`[worker/README.md:43-46]()`). A `204 No Content` status grants authorization, while `404 Not Found` assigns a recheck ticket.
4. **Polling & Acknowledgment**: The client polls `{mount}/auth/poll?link=<link>&retain=1` to retrieve the minted per-user token without exposing secrets to the browser UI (`[src/eac-login.js:26-30]()`). Upon local atomic save, the client sends an acknowledgment to `{mount}/auth/ack` with the `x-ofm-user` header (`[src/eac-login.js:46-52]()`).
5. **Encrypted Storage (`users.json`)**: User identities, token hashes, star statuses, and OAuth tokens (AES-256-GCM encrypted using `USER_STORE_KEY`) are persisted in `users.json` with strict `0600` permissions (`[worker/README.md:48]()`).

```mermaid
sequenceDiagram
    participant Plugin as "src/eac-login.js"
    participant Gateway as "worker/auth-github.mjs"
    participant GitHub as "GitHub OAuth/API"

    Plugin->>Gateway: GET /auth/github/start?link=<link>
    Gateway-->>Plugin: HTTP 302 (Redirect to GitHub)
    Plugin->>GitHub: User authorizes via system browser
    GitHub->>Gateway: GET /auth/github/callback?code=...&state=...
    Gateway->>GitHub: POST /login/oauth/access_token (nodeFetch)
    GitHub-->>Gateway: Access Token
    Gateway->>GitHub: GET /api/user/starred/<repo>
    GitHub-->>Gateway: HTTP 204 (Starred) / HTTP 404 (Not Starred)
    Gateway->>Gateway: Encrypt & store in users.json (AES-256-GCM)
    loop Polling Loop
        Plugin->>Gateway: GET /auth/poll?link=<link>&retain=1
        Gateway-->>Plugin: Returns mint token & ackRequired
    end
    Plugin->>Gateway: POST /auth/ack (x-ofm-user: <token>)
    Gateway-->>Plugin: HTTP 200 OK
```

**Sources**:
* [worker/auth-github.mjs:1-107]()
* [src/eac-login.js:8-115]()
* [worker/README.md:35-48]()

---

## 2. Gateway Dashboard & Stats API (`worker/dashboard.html`, `worker/gateway-node.mjs`)

Self-hosted deployments (`worker/gateway-node.mjs`) include an administrative dashboard (`worker/dashboard.html`) and an internal data feed (`/stats-data`) protected by an `ADMIN_TOKEN` (`[worker/README.md:29]()`).

### 2.1. Dashboard Metrics and UI Components
The dashboard renders operational telemetry across multiple sections (`[worker/dashboard.html:40-70]()`):
* **Summary Cards**: Active IP counts, cumulative requests, today's requests, and token throughput (`[worker/dashboard.html:111-122]()`).
* **Heatmap & Trend Curves**: A 7-day weekday/hour request heatmap and a 72-hour hourly request frequency chart (`[worker/dashboard.html:45-46]()`).
* **Consumption Breakdowns**: SVG pie charts depicting token usage distribution categorized by IP address hash and model name (`[worker/dashboard.html:59-60]()`).
* **IP Detail Table**: A tabular view listing hashed IP identifiers, concurrency peaks, model counts, token counts, and last active timestamps (`[worker/dashboard.html:62-70]()`).

### 2.2. Authentication Flow and Data Fetching
Accessing `/stats` requires supplying the `ADMIN_TOKEN` configured in the server's `.env` file (`[worker/gateway-node.mjs:52]`, `[worker/dashboard.html:50-54]()`):
1. The client checks `localStorage` or URL parameters for token `t` (`[worker/dashboard.html:73-74]()`).
2. If missing, an authentication gate overlay (`#gate`) prompts for credentials (`[worker/dashboard.html:80-87]()`).
3. Requests to `stats-data?t=<ADMIN_TOKEN>` return an aggregated JSON statistics payload (`[worker/dashboard.html:92-101]()`). Unauthorized requests (`401` or `403`) trigger gate re-display (`[worker/dashboard.html:93-97]()`).

```mermaid
sequenceDiagram
    participant AdminUser as "User"
    participant Browser as "worker/dashboard.html"
    participant NodeHost as "worker/gateway-node.mjs"
    participant StatsApi as "/stats-data"

    AdminUser->>Browser: Request /eac/stats
    Browser->>Browser: Check localStorage for 'eacStatsToken'
    alt Token Missing
        Browser->>AdminUser: Render ADMIN_TOKEN modal gate (#gate)
        AdminUser->>Browser: Submit ADMIN_TOKEN
        Browser->>Browser: Save token to localStorage
    end
    Browser->>StatsApi: GET /stats-data?t=<ADMIN_TOKEN>
    StatsApi->>NodeHost: Validate token against ADMIN_TOKEN env
    alt Invalid Token (401/403)
        NodeHost-->>StatsApi: HTTP 401 Unauthorized
        StatsApi-->>Browser: Error response
        Browser->>AdminUser: Display token error & re-open gate
    else Valid Token
        NodeHost-->>StatsApi: HTTP 200 OK (JSON Statistics payload)
        StatsApi-->>Browser: JSON Data (`totals`, `hourly`, `ips`, `models`, `auth`)
        Browser->>Browser: Render SVG heatmaps, pie charts, and IP table
        Browser->>AdminUser: Display fully interactive dashboard
    end
```

**Sources**:
* [worker/dashboard.html:1-126]()
* [worker/gateway-node.mjs:1-58]()
* [worker/README.md:22-30]()

---

## 3. Sidebar Injection (`worker/entry.js`)

To seamlessly integrate the EAC gateway dashboard into existing management interfaces (such as New API panels), the gateway injects `worker/entry.js` into administrative HTML responses (`[worker/entry.js:1-61]()`).

### 3.1. DOM Mutation & Injection Lifecycle
The script inspects the document structure upon page load (`[worker/entry.js:59-60]()`):
1. It searches the sidebar navigation elements for a text leaf containing "系统信息" (System Information) (`[worker/entry.js:35-37]()`).
2. If found, it clones the navigation node, assigns a unique identifier (`eac-stats-entry`), updates the target URL to `/eac/stats`, and re-labels the text to "EAC 看板" (`[worker/entry.js:39-46]()`).
3. If the element is not immediately present (due to client-side rendering), a `MutationObserver` monitors DOM changes until the anchor element appears or a 60-second timeout is reached (`[worker/entry.js:50-56]()`).

```mermaid
graph TD
    Start([Page Load]) --> CheckPath{Path starts with /eac/?}
    CheckPath -- Yes --> Exit[Skip Injection]
    CheckPath -- No --> LocateAnchor[Search DOM for "系统信息" sidebar link]
    LocateAnchor --> Found{Anchor Found?}
    Found -- Yes --> Clone[Clone anchor element]
    Found -- No --> Observe[Start MutationObserver on document.body]
    Observe --> CheckObs{Element rendered?}
    CheckObs -- Yes --> Clone
    CheckObs -- No (Timeout 60s) --> StopObs[Disconnect Observer]
    Clone --> Modify[Set ID 'eac-stats-entry', href to /eac/stats, text to "EAC 看板"]
    Modify --> Insert[Insert sibling node after "系统信息"]
    Insert --> Done([Injection Complete])
```

**Sources**:
* [worker/entry.js:1-61]()

---

## 4. Deployment & Wrangler Configuration (`worker/wrangler.toml`)

Cloudflare Worker deployments are governed by `worker/wrangler.toml`, which establishes runtime bindings, signature verification allowances, and mount prefixes (`[worker/wrangler.toml:1-29]()`).

### 4.1. Configuration Parameters
* **`MODELS`**: A comma-separated allowlist of model identifiers permitted through `/v1/chat/completions` (`[worker/wrangler.toml:7]()`).
* **`CLOCK_SKEW_SECONDS`**: Defines the valid replay window for signed timestamps (default: `600` seconds) (`[worker/wrangler.toml:9]()`).
* **`MAX_BODY_BYTES`**: Caps request payloads to mitigate memory exhaustion (default: `8388608` bytes / 8 MiB) (`[worker/wrangler.toml:11]()`).
* **`MOUNT_PREFIX`**: Supports sub-path mounting (e.g., `/eac`) to share domains with existing upstream relays (`[worker/wrangler.toml:12-15]()`).
* **Secrets Management**: Sensitive parameters such as `UPSTREAM_URL`, `UPSTREAM_API_KEY`, and `SIGNING_SECRETS` are injected securely via Wrangler secrets storage rather than stored plaintext in configuration files (`[worker/wrangler.toml:17-21]()`).

**Sources**:
* [worker/wrangler.toml:1-29]()
* [worker/README.md:103-126]()

---

# Page: Browser UI (client.js)

# Browser UI (client.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [index.js](index.js)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



The browser-side component of the `dsh-our-free-model` plugin, implemented in `client.js`, provides the user interface within the DeepSeek Harness (dsh) web shell. It integrates seamlessly by registering itself with the dsh `ModuleLoader` and utilizing dsh's slot system to inject UI elements [client.js:4-11](). This page offers a high-level overview of its structure and functionality, with detailed explanations deferred to its child pages.

The `client.js` bundle is designed as a hand-written `ModuleLoader` bundle requiring no external build steps or dependencies beyond the `react` library already provided by the dsh shell [client.js:17-18](). It communicates with the plugin's host-side backend via same-origin `/api/our-free-model/*` HTTP routes [client.js:13-15]().

## ModuleLoader Registration and Slots

The `client.js` file registers itself as a module with the dsh `ModuleLoader` under the ID `dsh-our-free-model` [client.js:21-22](). This registration exposes its `factory` function, which receives required services like `slots` and `locale` injected by the runtime [client.js:23-31]().

The plugin contributes UI elements to the dsh web shell through specific slots:
*   **Settings Section**: Injects a dedicated settings section with ID `our-free-model` holding the model roster, usage dashboard, OpenAI forward listener, and plugin switches [client.js:5-7]().
*   **First-Run Announcement**: Injects a versioned onboarding announcement into `settings.onboarding` [client.js:8-9]().

Diagram: ModuleLoader Registration and Slot Injection
```mermaid
graph TD
    A["dshWebShell"] --> B["window.__ModuleLoader__"]
    B --> C["load({ id: 'dsh-our-free-model', factory: ... })"]
    C --> D["client.js"]
    D -- "injects" --> E["slots"]
    D -- "injects" --> F["locale"]
    E -- "registers" --> G["settings.section: 'our-free-model'"]
    E -- "registers" --> H["settings.onboarding"]
```
Sources: [client.js:21-31]()

## API Calls and Data Flow

The browser UI interacts with the plugin's host-side backend by making HTTP requests to same-origin `/api/our-free-model/*` endpoints [client.js:13-15](). Because these routes are served by the host process across all supported kernel lines, the client uses direct fetch calls rather than typed `Remote` bindings [client.js:13-16]().

Diagram: Browser-to-Host Data Flow
```mermaid
graph TD
    A["client.js UI Components"] --> B["fetch('/api/our-free-model/*')"]
    B --> C["index.js Host Backend"]
    C --> D["JsonStore / Model Roster / Stats"]
    D --> C
    C --> B
    B --> A
```
Sources: [client.js:13-16](), [index.js:1-7]()

## Settings Page & UI Components

The UI renders a comprehensive settings surface containing rosters, model cards, pool panels, usage dashboards, heatmaps, and trend charts [client.js:5-7](). All UI styling adheres to dsh theme variables to support dynamic color scheme switches [client.js:18-19]().

For a detailed breakdown of `SettingsPage`, `Roster`, `ModelCard`, `PoolPanel`, `Dashboard`, `Heatmap`, `TrendChart`, and related panels, see [Settings Page & UI Components](#5.1).

Sources: [client.js:5-7](), [client.js:17-19]()

## Announcements, Onboarding & Localization

User onboarding is handled via a versioned announcement mechanism that triggers once per version bump [client.js:8-9](). Internal browser communication relies on custom events prefixed with `ofm:*`, and localization strings are managed via the dsh `locale` service [client.js:30-31]().

For detailed documentation on `AnnouncementGate`, custom event buses, and locale dictionaries (`zh`/`en`), see [Announcements, Onboarding & Localization](#5.2).

Sources: [client.js:8-9](), [client.js:30-31]()

---

# Page: Settings Page & UI Components

# Settings Page & UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [docs/plans/2026-10-22-issue-590-visual-effects.md](docs/plans/2026-10-22-issue-590-visual-effects.md)
- [docs/verification/2026-10-22-issue-590-visual-effects.md](docs/verification/2026-10-22-issue-590-visual-effects.md)
- [index.js](index.js)
- [scripts/client-lint.mjs](scripts/client-lint.mjs)
- [scripts/plugin-bench-ui-test.mjs](scripts/plugin-bench-ui-test.mjs)
- [scripts/sanitize-test.mjs](scripts/sanitize-test.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



This page details the implementation of the browser-side UI components for the `dsh-our-free-model` plugin. It covers the `SettingsPage` and its sub-components, including the `Roster`, `ModelCard`, `PoolPanel`, `Dashboard`, `Heatmap`, `TrendChart`, and the `Forward`, `Egress`, and `Preferences` panels. It also details visual effects controls (Issue 590), theming via CSS variables, and client-side linting and sanitization rules. The browser-side code is a hand-written `ModuleLoader` bundle, meaning it has no build step and relies entirely on the `react` library provided by the host shell [client.js:17-22]().

## Module Loader & Structure

The plugin registers itself with the DeepSeek Harness (dsh) runtime through the `window.__ModuleLoader__.load()` function, passing an object with an `id` (`dsh-our-free-model`) and a `factory` function [client.js:21-23](). 

The `factory` function receives a `require` helper used to import `react` and `react-dom` [client.js:23-27](). It returns the module exports containing the UI layout components and testing seams [scripts/plugin-bench-ui-test.mjs:7]().

```mermaid
graph TD
    A["window.__ModuleLoader__"] -->|"load({ id, factory })"| B["client.js factory"]
    B -->|"require('react')"| C["React Hooks (useState, useEffect, useMemo)"]
    B -->|"exports.apply(ctx)"| D["dsh Shell Slot Integration"]
    D -->|"settings.section"| E["SettingsPage Component"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
**Diagram: Module Loader Boot Sequence to SettingsPage**

Sources:
* [client.js:21-27]()
* [scripts/plugin-bench-ui-test.mjs:7]()

## Localization & Static Linting

The browser bundle provides dual-language support for Chinese (`zh`) and English (`en`) through an embedded dictionary (`DICT`) [scripts/plugin-bench-ui-test.mjs:98](). Localization lookups are performed via the `t('key')` helper [scripts/client-lint.mjs:68]().

A dedicated static analysis script, `scripts/client-lint.mjs`, enforces strict invariants over the frontend bundle:
1. Verifies that every literal `t('key')` call exists in both the `zh` and `en` dictionaries [scripts/client-lint.mjs:67-106]().
2. Ensures no dictionary keys remain unused (excluding indirect templates and metadata) [scripts/client-lint.mjs:111-116]().
3. Validates that all CSS classes referenced via `ofm_*` rules are declared in the embedded stylesheet [scripts/client-lint.mjs:126]().

Sources:
* [scripts/plugin-bench-ui-test.mjs:98]()
* [scripts/client-lint.mjs:67-116]()
* [scripts/client-lint.mjs:126]()

## Theming & Visual Effects (Issue 590)

The UI components derive their color palette entirely from host CSS theme variables, ensuring seamless integration during light/dark mode transitions [client.js:18-19](). 

To address performance overheads on low-power GPUs or host systems (Issue 590), the settings page includes a **Visual Effects** toggle [docs/verification/2026-10-22-issue-590-visual-effects.md:1-6](). 
* **When Enabled**: Restores full visual styling, including full-screen glowing halos, backdrop blur (`backdrop-filter: blur(18px)`), decorative sweep animations, and smooth digit rolling [docs/verification/2026-10-22-issue-590-visual-effects.md:44-47]().
* **When Disabled**: Strips full-screen glow nodes, sets `backdrop-filter: none`, and halts non-essential canvas/CSS loops [docs/verification/2026-10-22-issue-590-visual-effects.md:44-47]().
* **Fish Tank Optimization**: The interactive fish tank retains its structural水位 (water level), accessibility labels, and live availability metrics, but automatically pauses invisible animations when scrolled out of the viewport or when the water level is zero using `IntersectionObserver` [docs/verification/2026-10-22-issue-590-visual-effects.md:11-12]().

Sources:
* [client.js:18-19]()
* [docs/verification/2026-10-22-issue-590-visual-effects.md:1-47]()
* [docs/plans/2026-10-22-issue-590-visual-effects.md:9-12]()

## Settings Page (`SettingsPage`)

The main entry point for the browser UI is `SettingsPage`, registered under the settings section ID `our-free-model` [client.js:5-7](). It fetches state asynchronously from same-origin endpoints under `/api/our-free-model/*` [client.js:13-15]().

```mermaid
graph TD
    subgraph "Browser Shell"
        A["SettingsPage"] --> B["ModelRoster"]
        A --> C["UsageDashboard"]
        A --> D["PoolPanel"]
        A --> E["ForwardPanel"]
        A --> F["EgressPanel"]
        A --> G["PreferencesPanel"]
    end

    subgraph "Host Server API"
        B --> H["/api/our-free-model/models"]
        C --> I["/api/our-free-model/stats"]
        E --> J["/api/our-free-model/forward"]
        F --> K["/api/our-free-model/egress"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
```
**Diagram: SettingsPage Component Hierarchy & API Mapping**

Sources:
* [client.js:5-15]()

### Model Roster (`ModelRoster`) & Model Card (`ModelCard`)

The `ModelRoster` component renders the aggregated catalog of models categorized by availability states: `Available`, `Region-Blocked`, `Throttled`, `Unavailable`, and `Unknown` [client.js:47-51](). Each entry is managed through individual `ModelCard` components [scripts/plugin-bench-ui-test.mjs:115]().

`ModelCard` exposes:
* Model display names, descriptions, and tag badges (e.g., *Vision*, *Text*, *Adjustable Thinking*) [client.js:63-66]().
* Context window and maximum output tokens.
* Thinking intensity ladders for models supporting adjustable reasoning depths [client.js:62]().
* Co-paid channel (EAC) attribution markers [client.js:67]().

Sources:
* [client.js:47-67]()
* [scripts/plugin-bench-ui-test.mjs:115]()

### Pool Panel (`PoolPanel`)

The `PoolPanel` monitors real-time tank capacity, load factors, and gateway health [client.js:73-76](). It displays:
* Current reach and active session counts [client.js:79-81]().
* Capacity calculation formulas (e.g., star tier multipliers).
* Diagnostic fallback banners when pool connectivity fails or lanes are unassigned [client.js:85-91]().

Sources:
* [client.js:73-91]()

### Usage Dashboard (`UsageDashboard`)

The `UsageDashboard` aggregates local usage statistics, featuring statistical summaries of total output tokens, reasoning tokens, and request frequencies [client.js:70-71](). It houses two primary analytical visualizers:
* **Heatmap (`Heatmap`)**: Renders daily token consumption intensity using a color-graded grid with a usage legend [client.js:118-121]().
* **Trend Chart (`TrendChart`)**: Plots cumulative token volume against request counts over selectable time intervals [client.js:122-125]().

Sources:
* [client.js:70-71]()
* [client.js:118-125]()

### Configuration Panels (`ForwardPanel`, `EgressPanel`, `PreferencesPanel`)

* **ForwardPanel**: Configures the local OpenAI-compatible forward proxy server. Users can toggle server status, bind addresses, view generated API keys, and perform key rotations [client.js:93-94, 155-166]().
* **EgressPanel**: Manages proxy outlets and `mihomo` subscription URLs to bypass regional throttling. Displays active outlet latency, best node selections, and masks sensitive subscription secrets [client.js:96-115]().
* **PreferencesPanel**: Holds global plugin toggles and behavior configurations that take effect on reload [client.js:116-117]().

Sources:
* [client.js:93-117]()
* [client.js:155-166]()

## Client-Side Sanitization Rules

To securely render announcement feeds and remote messages inside the UI without exposing the DOM to XSS vectors, the client bundle implements an HTML sanitizer (`parseSafeHtml`) tested via `scripts/sanitize-test.mjs` [scripts/sanitize-test.mjs:1-8]().

| Security Rule | Target Element / Attribute | Behavior / Sanitization Policy |
| --- | --- | --- |
| **Script Stripping** | `<script>`, `javascript:` hrefs | Completely dropped; inline event handlers (`onclick`, `onerror`) stripped [scripts/sanitize-test.mjs:63-82](). |
| **Dangerous Tags** | `<iframe>`, `<object>`, `<embed>`, `<svg>`, `<form>` | Dropped entirely along with their payload children [scripts/sanitize-test.mjs:85-90](). |
| **Allowed Markup** | `<h2>`, `<p>`, `<strong>`, `<em>`, `<code>`, `<ul>`, `<li>`, `<table>` | Retained with safe structural formatting [scripts/sanitize-test.mjs:95-102](). |
| **Anchor Hardening** | `<a>` tags | Retains `href` if valid (`https://`), automatically forces `target="_blank"` and `rel="noopener noreferrer"` [scripts/sanitize-test.mjs:104-110](). |
| **Style Allowlist** | `style` attributes | Preserves safe properties (e.g., `color`, `background-color`); strips dangerous layout properties like `position: fixed` or `left: 0` [scripts/sanitize-test.mjs:117-124](). |

Sources:
* [scripts/sanitize-test.mjs:1-124]()

---

# Page: Announcements, Onboarding & Localization

# Announcements, Onboarding & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [feed/announcements.json](feed/announcements.json)
- [package.json](package.json)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/reload-notice-test.mjs](scripts/reload-notice-test.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/updater.js](src/updater.js)

</details>



This page details the mechanisms for delivering announcements, handling onboarding experiences, managing custom events, providing localization dictionaries, and implementing in-app upgrades and reload notices within the `dsh-our-free-model` plugin.

## Announcement Feed & Backend (`src/feed.js`)

The announcement system allows the repository owner to publish release notes and critical notices by editing a single JSON document in the repository (`feed/announcements.json`) without requiring a server deployment [src/feed.js:1-8](). Running instances poll this file on boot, on a fixed interval, and on demand [src/feed.js:5-7]().

```mermaid
graph TD
    subgraph "Natural Language Space: Remote Feed"
        GitHub["GitHub Repository main branch"]
        CDN["jsDelivr CDN Edge"]
        Proxy["GH-Proxy Gateway"]
    end

    subgraph "Code Entity Space: Client Feed Engine"
        Sources["DEFAULT_FEED_SOURCES [src/feed.js:46-56]"]
        Bust["bustCdnCache() [src/feed.js:59-68]"]
        Fetch["fetchFeed() [src/feed.js:152-158]"]
        Parse["parseFeed() [src/feed.js:83-99]"]
        Store["AnnouncementFeed Class [src/feed.js]"]
    end

    GitHub --> Sources
    CDN --> Bust
    Proxy --> Sources
    Sources --> Fetch
    Bust --> Fetch
    Fetch --> Parse
    Parse --> Store
```
**Figure 1: Announcement Feed Ingestion and Validation Pipeline**

Sources:
- [src/feed.js:1-68]()
- [src/feed.js:83-99]()

### Announcement Data Structure & Validation

Announcements are validated through `parseFeed()` and `parseItem()` in `src/feed.js` [src/feed.js:83-135](). Each item in `feed/announcements.json` [feed/announcements.json:1-15]() conforms to strict constraints:
- `id`: A unique string up to 128 characters [src/feed.js:104-105]().
- `title`: Capped at 200 characters [src/feed.js:106]().
- `html`: Rich text content capped at `MAX_HTML_BYTES` (96 KB) [src/feed.js:72](), sanitized against allowed structures.
- `level`: Categorized into `info`, `update`, `warn`, or `urgent` (defaulting to `info`) [src/feed.js:70](), [src/feed.js:113]().
- `holdSeconds`: Integer between 0 and 30, requiring the user to read the modal before closing [src/feed.js:119-123]().
- `expiresAt`: Optional timestamp; expired items are automatically dropped [src/feed.js:111-112]().

Sources:
- [src/feed.js:70-135]()
- [feed/announcements.json:1-15]()

---

## UI Components & Custom Events (`ofm:*`)

The plugin uses a custom event system prefixed with `ofm:` for decoupled communication between UI components and host-side stores, leveraging Cordis context emitters (`ctx.emit` and `ctx.on`).

```mermaid
graph TD
    subgraph "UI Layer"
        UIComp["React Component (Settings/Dashboard)"]
        EventEmit["ctx.emit('ofm:*')"]
    end

    subgraph "Host Runtime Layer"
        EventListen["ctx.on('ofm:*')"]
        Handler["Host Route / Store Action"]
    end

    UIComp --> EventEmit
    EventEmit --> EventListen
    EventListen --> Handler
```
**Figure 2: Custom Event Dispatch and Handling Flow**

Sources:
- [package.json:125-134]()

---

## Localization Dictionaries

The plugin supports multi-language UI rendering via static JSON locale dictionaries located in the `locale/` directory [package.json:20]().

### Locale Files (`locale/en.json` & `locale/zh.json`)

Dictionaries provide translation mappings for UI metadata, panels, and status messages. For instance, the plugin metadata dictionary defines localized descriptions:

- English (`locale/en.json`): Provides base strings for model rostering, thinking levels, and token dashboards [README_EN.md:23-32]().
- Chinese (`locale/zh.json`): Provides matching localized descriptions [README.md:23-32]().

Sources:
- [package.json:20]()
- [README.md:23-32]()
- [README_EN.md:23-32]()

---

## Upgrade and Reload Notices (`src/updater.js`, `src/reload.js`)

In-app upgrades are managed by `PluginUpdater` in `src/updater.js` [src/updater.js:1-26](). The upgrade lifecycle executes a secure sequence: download -> verify SHA-256 hashes -> stage -> backup -> atomic replace -> verify read-back -> hot reload [README.md:58](), [src/updater.js:6-19]().

```mermaid
graph TD
    subgraph "Natural Language Space: Release Artifacts"
        Manifest["feed/manifest.json"]
        Sig["Ed25519 Signature"]
    end

    subgraph "Code Entity Space: Updater Pipeline"
        VerifySig["verifyManifestSignature() [src/updater.js:124-135]"]
        Stage["stageRelease() [src/updater.js]"]
        Backup["backupPackage() [src/updater.js]"]
        Swap["installStaged() [src/updater.js]"]
        Reload["selfReload() [src/reload.js]"]
    end

    Manifest --> VerifySig
    Sig --> VerifySig
    VerifySig --> Stage
    Stage --> Backup
    Backup --> Swap
    Swap --> Reload
```
### Cryptographic Manifest Verification

Release manifests are authenticated using Ed25519 signatures via `verifyManifestSignature()` against `PINNED_MANIFEST_PUBLIC_KEY` [src/updater.js:80-135](). This ensures that release manifests and per-file SHA-256 checksums cannot be forged, even when fetched through mirrors or raw proxies [src/updater.js:47-51](), [src/updater.js:77-80]().

### Reload Notices & Server-Side ACK

To address reload tracking across sessions (e.g., Issue #761), reload notifications are synchronized with the server. The client checks reload metadata via `reloadNoticePlan()` and persists acknowledgments via the backend route `/reload-notice/ack` [scripts/reload-notice-test.mjs:60-123]().

Sources:
- [src/updater.js:1-135]()
- [src/reload.js:1-25]()
- [scripts/reload-notice-test.mjs:1-149]()

---

# Page: Standalone Product (packages/standalone)

# Standalone Product (packages/standalone)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/v2.5.2.md](docs/releases/v2.5.2.md)
- [docs/releases/v2.5.8.md](docs/releases/v2.5.8.md)
- [docs/verification/2026-10-08-standalone-channels.md](docs/verification/2026-10-08-standalone-channels.md)
- [docs/verification/2026-10-09-standalone-model-browser.md](docs/verification/2026-10-09-standalone-model-browser.md)
- [docs/verification/2026-10-09-standalone-ui-phase1.md](docs/verification/2026-10-09-standalone-ui-phase1.md)
- [docs/verification/2026-10-10-image-pricing.md](docs/verification/2026-10-10-image-pricing.md)
- [docs/verification/2026-10-17-pr-review.md](docs/verification/2026-10-17-pr-review.md)
- [docs/verification/2026-10-18-v2.5.2-review.md](docs/verification/2026-10-18-v2.5.2-review.md)
- [docs/verification/images/standalone-fixture-warning.png](docs/verification/images/standalone-fixture-warning.png)
- [docs/verification/images/standalone-live-channels.png](docs/verification/images/standalone-live-channels.png)
- [packages/standalone/README.md](packages/standalone/README.md)
- [packages/standalone/cli.mjs](packages/standalone/cli.mjs)
- [packages/standalone/management.mjs](packages/standalone/management.mjs)
- [packages/standalone/service.mjs](packages/standalone/service.mjs)

</details>



## Purpose and Scope

The `packages/standalone` module provides a fully self-contained local service, CLI, management API, React console frontend, and channels runtime for the Our Free Model ecosystem [packages/standalone/README.md:1-4](). Operating independently of host environments like DSH, Cordis, or DSH profile credential stores, it hosts local HTTP endpoints, model catalogs, multi-account channel pools, and administrative tooling within a dedicated data directory (`~/.our-free-model`) [packages/standalone/README.md:1-3, 27-29]().

For detailed technical specifications, implementation architectures, and workflows, refer to the child pages:
- [Service, CLI & Management API](#6.1)
- [Standalone React Console](#6.2)
- [Channels Runtime & EAC Router in Standalone](#6.3)
- [Standalone UI Build & Preview Tooling](#6.4)

---

## Standalone Architecture Overview

The standalone product initializes through a command-line entry point (`cli.mjs`), which parses user flags and delegates service lifecycle management to `service.mjs` [packages/standalone/cli.mjs:1-35](). The service enforces process locking, initializes core runtime stores, mounts local HTTP inference routes, and provisions the administrative management backend (`management.mjs`) alongside the channels runtime and LAN relay [packages/standalone/service.mjs:113-160, packages/standalone/management.mjs:95-122]().

```mermaid
graph TD
    A["cli.mjs"] --> B["service.mjs"]
    B --> C["acquireServiceLock()"]
    B --> D["management.mjs"]
    B --> E["channels/runtime.mjs"]
    B --> F["forward.js"]
    D --> G["web/index.html"]
    D --> H["web/assets.json"]
    
    subgraph "Code Entity Space"
      A
      B
      C
      D
      E
      F
      G
      H
    end

    subgraph "Natural Language Space"
      style A fill:none
      style B fill:none
      style C fill:none
      style D fill:none
      style E fill:none
      style F fill:none
      style G fill:none
      style H fill:none
    end
```
Sources: [packages/standalone/cli.mjs:1-35](), [packages/standalone/service.mjs:28-110](), [packages/standalone/management.mjs:95-122]()

---

## 6.1 Service, CLI & Management API

The service layer handles process initialization, single-instance execution guards via `service.lock`, command-line flag parsing, and authenticated administrative endpoints under `/api/management` [packages/standalone/cli.mjs:18-35, packages/standalone/service.mjs:51-110, packages/standalone/management.mjs:18-126](). 

For comprehensive coverage of CLI options (`--port`, `--data-dir`, `--lan`, `--no-refresh`), process locking mechanics, lock recovery, token login terminal integrations, and management REST contracts (`summary`, `stats`, `settings`, `keys`, model testing), see [Service, CLI & Management API](#6.1).

Sources: [packages/standalone/cli.mjs:1-56](), [packages/standalone/service.mjs:1-160](), [packages/standalone/management.mjs:1-140]()

---

## 6.2 Standalone React Console

The standalone web interface (`frontend/`) provides a single-page application console built with React, Vite, and Tailwind CSS [packages/standalone/README.md:115-125](). It communicates exclusively with the local management API and renders responsive views for overview statistics, channel management, model browsing, usage metrics, and service configuration [packages/standalone/README.md:149-160]().

For details on the `frontend/app.tsx` lifecycle, `components/shell.tsx` navigation shell, TypeScript contracts, lazy-loaded feature pages, and built static assets under `web/`, see [Standalone React Console](#6.2).

Sources: [packages/standalone/management.mjs:108-122](), [packages/standalone/README.md:115-148]()

---

## 6.3 Channels Runtime & EAC Router in Standalone

The standalone service embeds multi-account channel pack capabilities and the EAC (Co-Paid) router, supporting over ten provider adapters, account credential pools, automated daily check-ins, ledger tracking, and RPC bridges [packages/standalone/README.md:96-98, 110-112](). 

For details on `packages/standalone/channels/*` runtimes, worker isolation, credential vaults, business logic modules, the `channels.mjs` RPC bridge, and shared UI virtual modules, see [Channels Runtime & EAC Router in Standalone](#6.3).

Sources: [packages/standalone/service.mjs:10-11](), [packages/standalone/README.md:96-112]()

---

## 6.4 Standalone UI Build & Preview Tooling

Building and packaging the standalone frontend and distribution assets relies on specialized build scripts and verification harnesses [packages/standalone/README.md:131-138](). These tools ensure strict output validation, bundle size measurement, and UI regression prevention.

```mermaid
graph TD
    A["build-standalone-ui.mjs"] --> B["frontend/ source files"]
    B --> C["web/ compiled assets"]
    C --> D["standalone-ui-preview.mjs"]
    C --> E["measure-standalone-ui.mjs"]
    C --> F["pack-standalone.mjs"]

    subgraph "Code Entity Space"
      A
      B
      C
      D
      E
      F
    end

    subgraph "Natural Language Space"
      style A fill:none
      style B fill:none
      style C fill:none
      style D fill:none
      style E fill:none
      style F fill:none
    end
```
Sources: [packages/standalone/README.md:131-138](), [docs/verification/2026-10-09-standalone-model-browser.md:18-28]()

For details on `scripts/build-standalone-ui.mjs`, preview server configuration, performance measurement scripts, lifecycle tests, and packaging scripts (`pack-standalone.mjs`), see [Standalone UI Build & Preview Tooling](#6.4).

Sources: [docs/verification/2026-10-09-standalone-model-browser.md:18-30](), [docs/verification/2026-10-09-standalone-ui-phase1.md:25-37]()

---

# Page: Service, CLI & Management API

# Service, CLI & Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/standalone/channels/images.mjs](packages/standalone/channels/images.mjs)
- [packages/standalone/channels/runtime.mjs](packages/standalone/channels/runtime.mjs)
- [packages/standalone/channels/worker.mjs](packages/standalone/channels/worker.mjs)
- [packages/standalone/cli.mjs](packages/standalone/cli.mjs)
- [packages/standalone/eac.mjs](packages/standalone/eac.mjs)
- [packages/standalone/login-terminal.mjs](packages/standalone/login-terminal.mjs)
- [packages/standalone/management.mjs](packages/standalone/management.mjs)
- [packages/standalone/service.mjs](packages/standalone/service.mjs)
- [scripts/build-standalone-channels.mjs](scripts/build-standalone-channels.mjs)
- [scripts/egress-test.mjs](scripts/egress-test.mjs)
- [scripts/lib/standalone-refresh-fixture.mjs](scripts/lib/standalone-refresh-fixture.mjs)
- [scripts/pack-standalone.mjs](scripts/pack-standalone.mjs)
- [scripts/standalone-management-test.mjs](scripts/standalone-management-test.mjs)
- [src/core/runtime.js](src/core/runtime.js)
- [src/egress.js](src/egress.js)
- [src/store.js](src/store.js)

</details>



## Purpose and Scope
This document details the architecture and implementation of the standalone service, CLI entrypoint, management API endpoints, native login terminal helper, and packaging scripts within the `packages/standalone` module [packages/standalone/cli.mjs:1-56](), [packages/standalone/service.mjs:1-124](), [packages/standalone/management.mjs:1-140]().

---

## 1. CLI Entrypoint & Argument Parsing (`cli.mjs`)

The standalone command-line interface (`packages/standalone/cli.mjs`) provides a terminal-facing launcher that parses command-line flags and bootstraps the standalone HTTP service [packages/standalone/cli.mjs:1-35](). 

### Key CLI Options & Behavior
* `--port <端口>`: Specifies the listening port (default `18900`), falling back to automatic port selection upon conflict [packages/standalone/cli.mjs:8]().
* `--data-dir <目录>`: Defines the root data directory, defaulting to `OFM_HOME` or `~/.our-free-model` [packages/standalone/cli.mjs:9]().
* `--no-refresh`: Skips initial and periodic upstream model catalog refreshes [packages/standalone/cli.mjs:10]().
* `--lan` / `--no-lan`: Enables or disables the LAN relay server with independent keys [packages/standalone/cli.mjs:12-13]().
* `--lan-port <端口>`: Configures the target LAN port without explicitly starting the relay [packages/standalone/cli.mjs:14]().

Signal handlers for `SIGINT` and `SIGTERM` invoke graceful shutdown procedures via `service.close()` [packages/standalone/cli.mjs:36-46]().

```mermaid
graph TD
    A["cli.mjs main()"] --> B["Parse process.argv flags"]
    B --> C["startStandalone(options)"]
    C --> D["Register SIGINT & SIGTERM handlers"]
    D --> E["Print management URL & API Key path"]
```
Sources: [packages/standalone/cli.mjs:1-56]()

---

## 2. Standalone Service Host & Lifecycle (`service.mjs`)

The service host (`packages/standalone/service.mjs`) initializes the local HTTP server, core model runtime, storage stores, and management routes [packages/standalone/service.mjs:113-124]().

### Process Locking & Mutex Guard
To prevent concurrent instances from writing to the same data directory, `service.mjs` implements an exclusive process guard and service lock [packages/standalone/service.mjs:28-110]().
* `acquireProcessGuard()` utilizes Unix domain sockets or Windows named pipes (`\\.\pipe\ofm-service-lock-...`) to serialize locks across data directories [packages/standalone/service.mjs:28-49]().
* `acquireServiceLock()` writes a `service.lock` file containing the process PID and generation token with restricted `0600` permissions, performing stale process probing via `process.kill(pid, 0)` [packages/standalone/service.mjs:51-110]().

### Service Initialization
`startStandalone()` validates loopback binding constraints (`isLoopbackHost`), sets up secure directories (`0700` mode), and orchestrates runtime stores [packages/standalone/service.mjs:113-136]().

```mermaid
graph TD
    A["startStandalone()"] --> B["isLoopbackHost(host) check"]
    B --> C["acquireServiceLock(dataDir)"]
    C --> D["createRuntimeStores(dataDir)"]
    D --> E["createModelRuntime()"]
    E --> F["createManagement() routes"]
    F --> G["HTTP Server Listen"]
```
Sources: [packages/standalone/service.mjs:1-434](), [src/core/runtime.js:32-60]()

---

## 3. Management API & Endpoints (`management.mjs`)

The management API (`packages/standalone/management.mjs`) secures administrative actions through bearer tokens, session cookies, and strict security headers [packages/standalone/management.mjs:25-30, 127-142]().

### Security & Headers
Every response carries hardened security headers, including `no-store` caching, strict content-type sniffing protection, and a Content Security Policy (CSP) restricting script sources to `'self'` [packages/standalone/management.mjs:25-30]().

### Key Endpoints
* `/api/management/summary`: Returns aggregate status, active lanes, and channel connectivity.
* `/api/management/stats`: Yields historical usage statistics and telemetry [packages/standalone/management.mjs:4]().
* `/api/management/settings`: Manages persisted configuration items validated through `validateSettings()` [packages/standalone/management.mjs:60-92]().
* `/api/management/key`: Handles forward proxy key generation and rotation [packages/standalone/management.mjs:5]().
* `/api/management/models/test`: Triggers `modelAvailability` probes to verify upstream reachability [packages/standalone/management.mjs:1]().

```mermaid
graph TD
    subgraph "Management API Boundary"
        Req[Incoming HTTP Request] --> Auth{Authenticated?}
        Auth -->|No| Reject[401 Unauthorized]
        Auth -->|Yes| Route{Route Match}
        Route -->|GET /summary| Summary[Return System Summary]
        Route -->|GET /stats| Stats[Return Usage Stats]
        Route -->|POST /settings| Settings[Validate & Update Settings]
        Route -->|POST /key/rotate| Key[Rotate Forward Key]
        Route -->|POST /models/test| Test[Run modelAvailability Test]
    end
```
Sources: [packages/standalone/management.mjs:1-140](), [packages/standalone/management.mjs:60-92]()

---

## 4. Token Login Terminal & Native Launchers (`login-terminal.mjs`)

`packages/standalone/login-terminal.mjs` implements `openLoginTerminal()`, which securely surfaces administrative login tokens to the user's desktop environment without exposing them over network sockets [packages/standalone/login-terminal.mjs:11-66]().

* **macOS Implementation**: Generates a secure Node snippet executed via `/usr/bin/osascript` and AppleScript's `Terminal`, piping the token directly into `/usr/bin/pbcopy` via standard input [packages/standalone/login-terminal.mjs:16-42]().
* **Windows Implementation**: Launches `powershell.exe` with an encoded command (`-EncodedCommand`) that reads `settings.json`, sets the clipboard via `Set-Clipboard`, and updates the console window title securely [packages/standalone/login-terminal.mjs:44-66]().

Sources: [packages/standalone/login-terminal.mjs:1-66]()

---

## 5. Packaging and Standalone Distribution Scripts

`scripts/pack-standalone.mjs` manages local development packaging and bundle generation [scripts/pack-standalone.mjs:1-125]().

### Build and Pack Flow
* `standaloneSourceFiles()` validates static web asset manifests (`assets.json`) and collates required standalone script paths [scripts/pack-standalone.mjs:71-80]().
* `buildStandalonePackage()` verifies node executable binary compliance, reads node licenses, computes SHA-256 source digests, and packages archives into `dist/` [scripts/pack-standalone.mjs:92-125]().

```mermaid
graph TD
    A["pack-standalone.mjs"] --> B["standaloneSourceFiles()"]
    B --> C["Validate web/assets.json"]
    C --> D["Verify Node Executable & License"]
    D --> E["Compute SHA-256 Source Digest"]
    E --> F["Generate zip archive in dist/"]
```
Sources: [scripts/pack-standalone.mjs:1-125]()

---

# Page: Standalone React Console

# Standalone React Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/standalone/frontend/app.css](packages/standalone/frontend/app.css)
- [packages/standalone/frontend/app.tsx](packages/standalone/frontend/app.tsx)
- [packages/standalone/frontend/channels.mjs](packages/standalone/frontend/channels.mjs)
- [packages/standalone/frontend/components/channel-browser.tsx](packages/standalone/frontend/components/channel-browser.tsx)
- [packages/standalone/frontend/components/overview.tsx](packages/standalone/frontend/components/overview.tsx)
- [packages/standalone/frontend/components/shell.tsx](packages/standalone/frontend/components/shell.tsx)
- [packages/standalone/frontend/components/ui.tsx](packages/standalone/frontend/components/ui.tsx)
- [packages/standalone/frontend/connection.tsx](packages/standalone/frontend/connection.tsx)
- [packages/standalone/frontend/index.html](packages/standalone/frontend/index.html)
- [packages/standalone/frontend/models.css](packages/standalone/frontend/models.css)
- [packages/standalone/frontend/models.tsx](packages/standalone/frontend/models.tsx)
- [packages/standalone/frontend/settings.css](packages/standalone/frontend/settings.css)
- [packages/standalone/frontend/types.ts](packages/standalone/frontend/types.ts)
- [packages/standalone/frontend/usage.css](packages/standalone/frontend/usage.css)
- [packages/standalone/frontend/usage.tsx](packages/standalone/frontend/usage.tsx)
- [packages/standalone/web/app.css](packages/standalone/web/app.css)
- [packages/standalone/web/app.js](packages/standalone/web/app.js)
- [packages/standalone/web/assets.json](packages/standalone/web/assets.json)
- [packages/standalone/web/index.html](packages/standalone/web/index.html)
- [scripts/lib/standalone-shared-ui.mjs](scripts/lib/standalone-shared-ui.mjs)

</details>



This wiki page details the architecture, lifecycle, routing, state contracts, and styling layers of the Standalone React Console (`packages/standalone/frontend/`) [packages/standalone/frontend/app.tsx:1-58](). The standalone console serves as the management frontend for the local service, communicating with backend endpoints under `/api/management` [packages/standalone/frontend/app.tsx:26-26]() and rendering a modular UI with dynamic page loading, channel mounts, and system state snapshots.

---

## 1. App Lifecycle & Authentication

The entry point of the React frontend is [packages/standalone/frontend/app.tsx](), which mounts the root React component, detects the host platform (Windows PowerShell versus macOS/Linux terminals) [packages/standalone/frontend/app.tsx:27-28](), manages session state, and handles the authentication lifecycle.

```mermaid
graph TD
    subgraph "Authentication & Lifecycle"
        Start[AppInit] --> CheckAuth["GET /api/management/session"]
        CheckAuth -->|Unauthorized| RenderLogin["LoginScreen()"]
        CheckAuth -->|Authorized| RenderApp["Shell & Sidebar"]
        RenderLogin --> SubmitKey["POST /api/management/session"]
        SubmitKey --> DispatchLogin["window.dispatchEvent(ofm:logged-in)"]
        DispatchLogin --> CheckAuth
    end
    subgraph "Code Entities"
        LoginScreen["LoginScreen() (packages/standalone/frontend/app.tsx)"]
        LazyPage["LazyPage() (packages/standalone/frontend/app.tsx)"]
        ChannelMount["ChannelMount() (packages/standalone/frontend/app.tsx)"]
    end
    RenderLogin --- LoginScreen
    RenderApp --- LazyPage
    RenderApp --- ChannelMount

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [packages/standalone/frontend/app.tsx:26-48]()*

The `LoginScreen` component provides automated terminal launching via `/login/terminal` [packages/standalone/frontend/app.tsx:41-41]() and command copying for retrieving management keys stored in `~/.our-free-model/settings.json` [packages/standalone/frontend/app.tsx:36-39](). Once authenticated, the app dispatches custom window events such as `ofm:logged-in` [packages/standalone/frontend/app.tsx:40-40]() to re-synchronize state.

---

## 2. Navigation & Shell Architecture

Navigation is centralized in [packages/standalone/frontend/components/shell.tsx](), which defines the core navigation groups (`CORE_NAVIGATION`), sidebar rendering, theme toggling, and page whitelisting.

```mermaid
graph TD
    subgraph "Navigation Model"
        CoreNav["CORE_NAVIGATION (components/shell.tsx)"] --> DerivedPages["navigationPages (components/shell.tsx)"]
        PluginPages["Plugin Pages (/summary)"] --> PageIdsFor["pageIdsFor() (components/shell.tsx)"]
        DerivedPages --> PageIdsFor
        PageIdsFor --> ActivePage["Active Page Routing"]
    end
    subgraph "UI Enhancements"
        ThemeToggle["ThemeToggle() & useTheme()"] --> ViewTransition["document.startViewTransition()"]
        MotionToggle["MotionToggle()"] --> MotionHook["useMotionSetting()"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [packages/standalone/frontend/components/shell.tsx:16-111]()*

To prevent synchronization drift between the sidebar and allowed routes, `navigationPages` is programmatically derived from `CORE_NAVIGATION` [packages/standalone/frontend/components/shell.tsx:73-73](). The `pageIdsFor` function merges core navigation items with dynamic plugin pages received from the `/summary` API endpoint [packages/standalone/frontend/components/shell.tsx:75-77](). Theme management utilizes CSS View Transitions (`document.startViewTransition`) combined with circular radial clip expansions when toggling between light and dark modes [packages/standalone/frontend/components/shell.tsx:81-111]().

---

## 3. TypeScript Contracts (`types.ts`)

Data contracts between the backend management API and the frontend UI are strictly defined in [packages/standalone/frontend/types.ts]() [packages/standalone/frontend/types.ts:1-186](). 

| Interface / Type | Key Fields / Properties | Source Location |
| :--- | :--- | :--- |
| `Model` | `id`, `name`, `channel`, `routable`, `contextWindow`, `maxOutput`, `availability` | [packages/standalone/frontend/types.ts:3-20]() |
| `ServiceSettings` | `enabled`, `streamRecovery`, `standaloneProbe`, `probeIntervalMinutes`, `developerPlugins` | [packages/standalone/frontend/types.ts:22-34]() |
| `PluginRecord` | `id`, `name`, `version`, `permissions`, `config`, `hooks`, `enabled`, `source` | [packages/standalone/frontend/types.ts:58-92]() |
| `Summary` | `version`, `baseUrl`, `dataDir`, `settings`, `channels`, `catalog`, `plugins` | [packages/standalone/frontend/types.ts:133-145]() |
| `Stats` | `requests`, `requestFailures`, `turns`, `days`, `grand`, `models`, `samples` | [packages/standalone/frontend/types.ts:146-158]() |
| `Host` | `navigate()`, `refresh()`, `copy()`, `getApiKey()`, `rotateKey()`, `saveSettings()` | [packages/standalone/frontend/types.ts:174-186]() |

*Sources: [packages/standalone/frontend/types.ts:1-186]()*

---

## 4. Lazy Pages & Channel Integration

To optimize initial bundle sizes, primary view modules (`Models`, `Usage`, `Settings`, and plugin pages) are loaded asynchronously via `LazyPage` [packages/standalone/frontend/app.tsx:56-58](). Similarly, EAC and channel management views are mounted dynamically via `ChannelMount`, which delegates RPC calls to `packages/standalone/frontend/channels.mjs` [packages/standalone/frontend/channels.mjs:1-32]().

```mermaid
graph TD
    subgraph "Lazy Loading & Channel Routing"
        AppRouter["App.tsx Router"] -->|models / usage / settings| LazyPage["LazyPage() (app.tsx)"]
        AppRouter -->|channels / eac| ChannelMount["ChannelMount() (app.tsx)"]
        LazyPage --> AsyncImport["Dynamic import('./models'|'usage'|'settings')"]
        ChannelMount --> ChannelRpc["channels.mjs RPC Bridge (/api/management/channels/rpc)"]
    end
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [packages/standalone/frontend/app.tsx:50-58](), [packages/standalone/frontend/channels.mjs:12-32]()*

---

## 5. CSS Token Layer & Built Web Assets

The standalone console uses a modular CSS architecture anchored by token definitions and Tailwind v4 compatibility shims [packages/standalone/frontend/app.css:19-25](). 

```mermaid
graph TD
    subgraph "CSS Architecture"
        TailwindShim["@import 'tailwindcss' source(none) (app.css)"] --> Tokens["tokens.css (System Tokens)"]
        Tokens --> Motion["motion.css (Motion Primitives)"]
        Tokens --> Shell["shell.css (Layout & Shell)"]
        Tokens --> Overview["overview.css (Dashboard Styles)"]
        Tokens --> Compat["compat.css (Common Classes)"]
    end
    subgraph "Built Distribution"
        ViteBuild["Vite Bundler"] --> AssetsJson["assets.json"]
        ViteBuild --> AppJs["app.js"]
        ViteBuild --> AppCss["app.css"]
        ViteBuild --> LazyChunks["Chunk Modules (*.js)"]
    end
    Shell --- ViteBuild
    Compat --- ViteBuild

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [packages/standalone/frontend/app.css:19-36](), [packages/standalone/web/assets.json:1-10]()*

The built web assets are compiled into `packages/standalone/web/` [packages/standalone/web/assets.json:1-10]() and served directly by the standalone service HTTP server. Asset manifest tracking in `assets.json` guarantees integrity and correct chunk loading for Vite-generated modules (`app.js`, `app.css`, and lazy chunks like `models-*.js`, `settings-*.js`, and `channels-*.js`).

*Sources: [packages/standalone/web/assets.json:1-10](), [packages/standalone/frontend/app.css:1-36]()*

---

# Page: Channels Runtime & EAC Router in Standalone

# Channels Runtime & EAC Router in Standalone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gateway-tool-message-compat.md](docs/gateway-tool-message-compat.md)
- [packages/standalone/channels/contracts.mjs](packages/standalone/channels/contracts.mjs)
- [packages/standalone/channels/images.mjs](packages/standalone/channels/images.mjs)
- [packages/standalone/channels/runtime.mjs](packages/standalone/channels/runtime.mjs)
- [packages/standalone/channels/worker.mjs](packages/standalone/channels/worker.mjs)
- [packages/standalone/eac.mjs](packages/standalone/eac.mjs)
- [packages/standalone/frontend/app.tsx](packages/standalone/frontend/app.tsx)
- [packages/standalone/frontend/channels.mjs](packages/standalone/frontend/channels.mjs)
- [packages/standalone/frontend/components/shell.tsx](packages/standalone/frontend/components/shell.tsx)
- [packages/standalone/frontend/types.ts](packages/standalone/frontend/types.ts)
- [packages/standalone/web/app.css](packages/standalone/web/app.css)
- [packages/standalone/web/app.js](packages/standalone/web/app.js)
- [packages/standalone/web/assets.json](packages/standalone/web/assets.json)
- [scripts/build-standalone-channels.mjs](scripts/build-standalone-channels.mjs)
- [scripts/gateway-source-test.mjs](scripts/gateway-source-test.mjs)
- [scripts/lib/channel-pack-kernel.mjs](scripts/lib/channel-pack-kernel.mjs)
- [scripts/lib/standalone-refresh-fixture.mjs](scripts/lib/standalone-refresh-fixture.mjs)
- [scripts/lib/standalone-shared-ui.mjs](scripts/lib/standalone-shared-ui.mjs)
- [scripts/standalone-channels-test.mjs](scripts/standalone-channels-test.mjs)
- [scripts/standalone-management-test.mjs](scripts/standalone-management-test.mjs)
- [src/core/runtime.js](src/core/runtime.js)
- [vendor/channel-pack/src/openai-gateway/messages.ts](vendor/channel-pack/src/openai-gateway/messages.ts)
- [vendor/channel-pack/src/openai-gateway/responses.ts](vendor/channel-pack/src/openai-gateway/responses.ts)

</details>



This page documents the technical implementation of the channels runtime, account management, EAC router, credential handling, and shared UI packaging under `packages/standalone/channels/*`, its frontend RPC bridge (`packages/standalone/frontend/channels.mjs`), virtual module resolution via `scripts/lib/standalone-shared-ui.mjs`, and the build pipeline in `scripts/build-standalone-channels.mjs`.

---

## 1. Channels Package Architecture & Core Modules

The standalone channels architecture encapsulates multi-account channel packs, credential vaults, image attachment bridges, and business state machines within `packages/standalone/channels/`.

### Core Modules:
- **`credentials.mjs`**: Manages encrypted storage, credential references, and recovery keys for channel providers [scripts/standalone-channels-test.mjs:9]().
- **`images.mjs`**: Implements attachment processing, size validation, and data URL parsing (`attachments`) for multi-modal model inputs [scripts/standalone-channels-test.mjs:10]().
- **`worker.mjs`**: Handles background polling, health checking, and queue rotation for channel pools.
- **`contracts.mjs`**: Defines data contracts, payload types, and validation rules for RPC payloads.
- **`runtime.mjs`**: Orchestrates provider adapters, account pools, and token ledgers.

```mermaid
graph TD
    subcode["Natural Language Space"]
    userReq["User requests credential or image attachment"] --> rpcBridge["Frontend channels.mjs bridge"]
    
    subgraph code["Code Entity Space"]
    rpcBridge -->|"/api/management/channels/rpc"| runtimeMjs["packages/standalone/channels/runtime.mjs"]
    runtimeMjs --> creds["credentials.mjs"]
    runtimeMjs --> imgs["images.mjs"]
    runtimeMjs --> wrk["worker.mjs"]
    runtimeMjs --> ctr["contracts.mjs"]
    end

    style subcode fill:none,stroke:#000
    style code fill:none,stroke:#000
```

*Sources: `scripts/standalone-channels-test.mjs`, `packages/standalone/channels/credentials.mjs`, `packages/standalone/channels/images.mjs`*

---

## 2. The Frontend RPC Bridge (`channels.mjs`)

The standalone web console mounts the channel management interface via `packages/standalone/frontend/channels.mjs` [packages/standalone/frontend/app.tsx:50-55](). It establishes a remote procedure call (RPC) bridge that communicates with the local standalone backend via `/api/management/channels/rpc`.

### Key Functions and Data Flow:
- **`ctx.connection.rpc.call`**: Defined in [packages/standalone/frontend/channels.mjs:13-27](), this helper dispatches JSON payloads to the management RPC endpoint, appending abort signals and checking for `401 Unauthorized` responses to trigger re-authentication events (`ofm:unauthorized`).
- **`rpc(method, payload)`**: Encapsulates method dispatching with a 180-second timeout [packages/standalone/frontend/channels.mjs:28-32]().
- **`ChannelTools`**: Manages provider selection, account listing, permanent credit locks, and backup/import operations [packages/standalone/frontend/channels.mjs:35-114]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    uiAction["User triggers account backup or provider toggle"] --> chanJs["packages/standalone/frontend/channels.mjs"]

    subgraph code["Code Entity Space"]
    chanJs -->|"rpc(method, payload)"| rpcCall["ctx.connection.rpc.call"]
    rpcCall -->|"POST /api/management/channels/rpc"| serverRoute["Standalone Management Server"]
    serverRoute --> runtimeHandler["packages/standalone/channels/runtime.mjs"]
    end

    style subcode fill:none,stroke:#000
    style code fill:none,stroke:#000
```

*Sources: `packages/standalone/frontend/channels.mjs`, `packages/standalone/frontend/app.tsx`*

---

## 3. Shared-UI Virtual Modules (`scripts/lib/standalone-shared-ui.mjs`)

To share React components, localization dictionaries, and CSS styling across the main web console and standalone channel management views, the build system leverages virtual module resolution defined in `scripts/lib/standalone-shared-ui.mjs`.

### Mechanism:
- Exposes virtual identifiers like `ofm-shared-client` and `ofm-shared-styles.css`.
- Maps shared UI assets (such as `EacAuth`, `Tank`, `LedgerPage`, and `LogsPage`) directly into bundling contexts [packages/standalone/frontend/channels.mjs:7]().
- Ensures consistent token rendering and state synchronization between the standalone shell and embedded channel widgets.

*Sources: `scripts/lib/standalone-shared-ui.mjs`, `packages/standalone/frontend/channels.mjs`*

---

## 4. Build Pipeline (`scripts/build-standalone-channels.mjs`)

The compilation of standalone channels and their associated UI bundles is automated via `scripts/build-standalone-channels.mjs`.

### Build Steps:
1. **Module Resolution**: Bundles files from `packages/standalone/channels/*` using virtual alias maps provided by `scripts/lib/standalone-shared-ui.mjs`.
2. **Asset Generation**: Outputs hashed assets (such as `channels-*.js`) into `packages/standalone/web/` as tracked in `packages/standalone/web/assets.json` [packages/standalone/web/assets.json:4]().
3. **Integrity Validation**: Runs verification checks to ensure no secret keys or sensitive tokens leak into compiled client artifacts [scripts/standalone-management-test.mjs:126-136]().

*Sources: `scripts/build-standalone-channels.mjs`, `packages/standalone/web/assets.json`, `scripts/standalone-management-test.mjs`*

---

# Page: Standalone UI Build & Preview Tooling

# Standalone UI Build & Preview Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop/package-lock.json](packages/desktop/package-lock.json)
- [packages/standalone/package-lock.json](packages/standalone/package-lock.json)
- [packages/standalone/package.json](packages/standalone/package.json)
- [scripts/build-standalone-ui.mjs](scripts/build-standalone-ui.mjs)
- [scripts/measure-standalone-ui.mjs](scripts/measure-standalone-ui.mjs)
- [scripts/standalone-frontend-test.mjs](scripts/standalone-frontend-test.mjs)
- [scripts/standalone-login-terminal-test.mjs](scripts/standalone-login-terminal-test.mjs)
- [scripts/standalone-login-ui-test.mjs](scripts/standalone-login-ui-test.mjs)
- [scripts/standalone-nav-test.mjs](scripts/standalone-nav-test.mjs)
- [scripts/standalone-page-lifecycle-test.mjs](scripts/standalone-page-lifecycle-test.mjs)
- [scripts/standalone-react-ui-test.mjs](scripts/standalone-react-ui-test.mjs)
- [scripts/standalone-settings-host-test.mjs](scripts/standalone-settings-host-test.mjs)
- [scripts/standalone-ui-preview.mjs](scripts/standalone-ui-preview.mjs)

</details>



This wiki page covers section 6.4 of the `dsh-our-free-model` codebase, focusing on the standalone user interface build pipeline, visual preview tooling, performance and resource measurement scripts, React frontend page-lifecycle tests, and UI verification screenshot workflows.

## Purpose and Scope

The Standalone UI tooling subsystem is responsible for compiling, bundling, inspecting, and previewing the React console frontend (`packages/standalone/frontend/`) into production-ready web assets (`packages/standalone/web/`). It ensures complete separation from the DSH host plugin runtime when running in standalone or desktop modes, supports strict resource size budgeting, verifies single-page application (SPA) routing invariants, and drives automated UI verification via headless browsers (`playwright`) and isolated backend stubs.

---

## 1. Build Pipeline (`scripts/build-standalone-ui.mjs`)

The standalone UI build script compiles the React/TypeScript/Tailwind application using Vite and esbuild. It executes sponsor data injection, compiles the frontend bundle, verifies asset name hygiene, and manages obsolete file pruning.

### Implementation Details
- **Sponsor Injection:** Automatically executes `./build-sponsor.mjs` to embed sponsorship data before compilation `[scripts/build-standalone-ui.mjs:2]`.
- **Vite Configuration:** Invokes `vite` programmatically using `packages/standalone/vite.config.mjs` `[scripts/build-standalone-ui.mjs:9-10]`.
- **Asset Hygiene Check:** Validates that generated filenames strictly adhere to standard alphanumeric and hyphenated JS/CSS patterns (`/^[\w-]+\.(js|css)$/`) `[scripts/build-standalone-ui.mjs:14]`.
- **Manifest Generation:** Emits an `assets.json` index containing the array of generated chunks for runtime verification `[scripts/build-standalone-ui.mjs:15]`.
- **Check Mode (`--check`):** Supports a validation flag that compares disk assets against newly built outputs without modifying the file system, throwing an error if assets are stale or contain obsolete remnants `[scripts/build-standalone-ui.mjs:21-30]`.

```mermaid
graph TD
    A["scripts/build-standalone-ui.mjs"] --> B["build-sponsor.mjs"]
    A --> C["packages/standalone/vite.config.mjs"]
    C --> D["esbuild / Vite Compiler"]
    D --> E["Generated Chunks (js/css)"]
    E --> F["packages/standalone/web/assets.json"]
    E --> G["packages/standalone/web/*.{js,css}"]
    
    subgraph "Verification Flow (--check)"
        H["Check Mode Flag"] --> I["Compare Hash / Content"]
        I -->|Stale/Obsolete| J["Throw Error"]
        I -->|Match| K["Exit Success"]
    end
    
    classDef file fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,F,G file;
```
> **Diagram 1:** *Standalone UI Build Pipeline (`scripts/build-standalone-ui.mjs`)*

Sources:
- `scripts/build-standalone-ui.mjs`

---

## 2. Visual Preview Tooling (`scripts/standalone-ui-preview.mjs`)

The standalone UI preview tool (`scripts/standalone-ui-preview.mjs`) provisions an isolated local HTTP server and an upstream mock server to visually and programmatically inspect the console frontend with synthetic fixtures—completely bypassing real downstream accounts or network connections.

### Key Features & Environment Flags
- **Model Count Fixture:** `OFM_PREVIEW_MODELS=N` generates $N$ fake models (up to 1000) for performance and layout stress-testing `[scripts/standalone-ui-preview.mjs:7,34]`.
- **Usage & Settings Fixtures:** `OFM_PREVIEW_USAGE=1` and `OFM_PREVIEW_SETTINGS=1` seed historical analytics and preference states `[scripts/standalone-ui-preview.mjs:8-9]`.
- **Credits & Balance Fixtures:** `OFM_PREVIEW_CREDITS=1` mocks provider billing endpoints (`/v2/billing/meter/get-user-resource`, `:retrieveUserQuotaSummary`, `/zcode-plan/billing/balance`) `[scripts/standalone-ui-preview.mjs:10,42,51,56]`.
- **Upstream Stubbing:** Spawns an internal `node:http` server acting as a dummy provider and management backend, overriding `process.env.OFM_TEST_UPSTREAM` and `OUR_FREE_MODEL_BASE` `[scripts/standalone-ui-preview.mjs:25,91-93]`.

```mermaid
graph TD
    A["User / Playwright Test"] -->|HTTP Request| B["standalone-ui-preview.mjs server"]
    B -->|Mocks /auth/status| C["Auth Status Fixture"]
    B -->|Mocks /models| D["Synthetic Model Roster (0-1000)"]
    B -->|Mocks /chat/completions| E["SSE Streaming Response & Test Delay"]
    B -->|Mocks /billing/balance| F["Credit & Quota Fixtures"]
    
    subgraph "Isolation Bounds"
        G[".verify/ui-*-data/"]
        H["Isolated Credentials Store"]
    end
    
    B -.-> G
    G -.-> H

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,E,F,G,H component;
```
> **Diagram 2:** *Visual Preview Tooling Architecture (`scripts/standalone-ui-preview.mjs`)*

Sources:
- `scripts/standalone-ui-preview.mjs`

---

## 3. Frontend & Page-Lifecycle Tests

The test suite validates frontend asset integrity, theme initialization, sidebar positioning invariants, chunk lazy-loading boundaries, and React component lifecycle behaviors.

### Frontend Asset & Routing Assertions (`scripts/standalone-frontend-test.mjs`)
- **Asset Uniqueness & Naming:** Verifies `assets.json` contains no duplicate entries and that every file adheres to valid naming conventions `[scripts/standalone-frontend-test.mjs:15-17]`.
- **Theme Initialization:** Tests `packages/standalone/frontend/theme.mjs` under various `localStorage` and `matchMedia` conditions (dark, light, missing, or throwing storage errors) to verify correct `dataset.theme` application `[scripts/standalone-frontend-test.mjs:20-37]`.
- **CSS Layout Invariants:** Ensures the sidebar retains `position: sticky` in the base layer and that theme overrides do not improperly inject position properties that would break scrolling `[scripts/standalone-frontend-test.mjs:39-62]`.
- **Code-Splitting Verification:** Asserts that secondary pages (`channels-*.js`, `models-*.js`, `usage-*.js`, `settings-*.js`) are correctly split into dynamic chunks and are never preloaded on the login screen `[scripts/standalone-frontend-test.mjs:65-80]`.

### React Page-Lifecycle Test (`scripts/standalone-page-lifecycle-test.mjs`)
Compiles `packages/standalone/frontend/app.tsx` in-process using `esbuild` and runs it within a lightweight `node:vm` context simulating React hooks and DOM container slots.

- **Navigation Whitelist Integrity:** Validates that `pageIdsFor()` correctly merges core navigation sidebar items with dynamic plugin pages (`[scripts/standalone-page-lifecycle-test.mjs:40]`).
- **State Preservation on Navigation:** Verifies that navigating from settings to models and back retains user settings drafts and model filter states while suspending non-active page background tasks `[scripts/standalone-page-lifecycle-test.mjs:61-67]`.
- **Session Boundary Protection:** Tests that a delayed 401 response from an expired session does not forcibly log out a newly authenticated session (`[scripts/standalone-page-lifecycle-test.mjs:81-83]`).

```mermaid
sequenceDiagram
    participant Test as standalone-page-lifecycle-test.mjs
    participant App as App (React Component)
    participant Host as Sidebar Host Controller
    participant State as Virtual Slots / Context

    Test->>App: Render initial tree
    App->>State: Initialize hooks & default route ('overview')
    Test->>Host: host.navigate('workspace')
    Host->>App: Update active page state
    App->>State: Verify Workspace component is mounted
    Test->>Host: host.navigate('settings')
    Host->>App: Mount LazyPage (settings)
    Test->>Host: host.navigate('models')
    App->>State: Retain settings draft in memory, deactivate timer loop
    App->>State: Mount models page (active = true)
    Test->>Host: host.logout() & new session login
    App->>State: Reset session boundaries; reject stale 401s from old session
```
> **Diagram 3:** *React Page Lifecycle & Navigation Flow (`scripts/standalone-page-lifecycle-test.mjs`)*

Sources:
- `scripts/standalone-frontend-test.mjs`
- `scripts/standalone-page-lifecycle-test.mjs`

---

## 4. Login Terminal & UI Automation Tests

Standalone verification includes end-to-end tests for the login screen, platform-specific terminal launchers, clipboard operations, and management API access controls.

### Login UI & Terminal Launch Verification (`scripts/standalone-login-ui-test.mjs`, `scripts/standalone-login-terminal-test.mjs`)
- **Platform Detection:** Verifies that the login terminal element correctly exposes `data-login-platform` (`macos`, `windows`, or `unsupported`) `[scripts/standalone-login-ui-test.mjs:64-65]`.
- **Command Clipboard Integration:** Tests copying the isolated authentication launch command via clipboard APIs and verifies exact string matching `[scripts/standalone-login-ui-test.mjs:86-88]`.
- **Shell Escaping & Security:** `scripts/standalone-login-terminal-test.mjs` validates shell command generation for macOS (`osascript` with Terminal.app) and Windows (`powershell.exe` with base64 encoded commands), ensuring paths containing spaces, quotes, and backticks are safely escaped without command injection vulnerabilities `[scripts/standalone-login-terminal-test.mjs:11,18,77]`.
- **CSRF & Origin Protections:** Validates management endpoint headers (`sec-fetch-site`, `origin`, `referer`) to block cross-site terminal launch requests `[scripts/standalone-login-terminal-test.mjs:128-133]`.

Sources:
- `scripts/standalone-login-ui-test.mjs`
- `scripts/standalone-login-terminal-test.mjs`

---

## 5. UI Measurement & Screenshot Tooling (`scripts/measure-standalone-ui.mjs`)

The measurement script captures automated verification screenshots across multiple viewports (desktop, mobile, narrow) and audits bundle size, memory footprint, and network payload efficiency during standalone operation.

- **Viewport Grids:** Captures automated verification snapshots (e.g., `macos-login-desktop.png`, `react-connection-mobile.png`) to detect CSS regressions across varying screen widths (`1280x900`, `390x844`, `320x740`) `[scripts/standalone-login-ui-test.mjs:75-84, 92-95]`.
- **Artifact Directories:** Output images and metrics are written to `.verify/` directories for CI artifact upload and visual regression inspection.

Sources:
- `packages/standalone/package.json`
- `scripts/standalone-ui-preview.mjs`

---

## 6. Summary of Tooling Scripts

| Script Path | Role & Primary Function |
| :--- | :--- |
| `scripts/build-standalone-ui.mjs` | Compiles frontend assets via Vite, injects sponsors, verifies chunk hygiene, and writes to `packages/standalone/web/` [scripts/build-standalone-ui.mjs:1-37]. |
| `scripts/standalone-ui-preview.mjs` | Spawns isolated mock servers and data fixtures for visual inspection without live accounts [scripts/standalone-ui-preview.mjs:1-122]. |
| `scripts/standalone-frontend-test.mjs` | Static and runtime test suite for assets, theme matching, CSS specificity rules, and chunk splitting [scripts/standalone-frontend-test.mjs:1-120]. |
| `scripts/standalone-page-lifecycle-test.mjs` | In-process esbuild compilation of `app.tsx` to verify hook lifecycles, draft retention, and session isolation [scripts/standalone-page-lifecycle-test.mjs:1-85]. |
| `scripts/standalone-login-terminal-test.mjs` | Unit tests terminal script generation, path escaping, and API security headers [scripts/standalone-login-terminal-test.mjs:1-174]. |
| `scripts/standalone-login-ui-test.mjs` | Playwright-driven UI test verifying login workflows, clipboard copy, and responsive multi-viewport screenshots [scripts/standalone-login-ui-test.mjs:1-145]. |
| `scripts/measure-standalone-ui.mjs` | Performance and visual screenshot measurement tool. |

Sources:
- `packages/standalone/package.json`
- `scripts/build-standalone-ui.mjs`
- `scripts/standalone-ui-preview.mjs`
- `scripts/standalone-frontend-test.mjs`
- `scripts/standalone-page-lifecycle-test.mjs`
- `scripts/standalone-login-terminal-test.mjs`
- `scripts/standalone-login-ui-test.mjs`

---

# Page: Desktop App (packages/desktop)

# Desktop App (packages/desktop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/desktop/src-tauri/Cargo.lock](packages/desktop/src-tauri/Cargo.lock)
- [packages/desktop/src-tauri/Cargo.toml](packages/desktop/src-tauri/Cargo.toml)
- [packages/desktop/src-tauri/tauri.conf.json](packages/desktop/src-tauri/tauri.conf.json)

</details>



## Purpose and Scope

The `packages/desktop` package provides a native desktop wrapper for the Our Free Model (OFM) standalone service, built using Tauri v2. It bundles the backend service and frontend assets into standalone desktop applications for Windows and macOS, featuring a custom splash screen, window chrome, single-instance locking, and automated update flows.

As a parent page, this document outlines the high-level architecture of the desktop shell. For deep implementation details, see the child pages:
- [Tauri Shell, Build & Packaging](#7.1)
- [Desktop Service Host, Splash & Updates](#7.2)

---

## High-Level Architecture

The desktop application architecture bridges Tauri's Rust-based host shell with Node.js-driven service management. The Tauri configuration (`tauri.conf.json`) defines product metadata, window settings, and resource inclusion bundles, while `Cargo.toml` manages native Rust dependencies such as single-instance enforcement and system tray integration.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["packages/desktop/src-tauri/tauri.conf.json"]
    sub5 --> B["packages/desktop/src-tauri/Cargo.toml"]
    sub5 --> C["packages/desktop/package.json"]
    sub5 --> D["packages/desktop/src-tauri/src/lib.rs"]

    A -->|"Defines Bundling & Metadata"| E["NSIS / DMG Targets"]
    B -->|"Build Dependencies"| F["tauri v2 & single-instance"]
    C -->|"Scripts & Staging"| G["prepare-desktop.mjs"]
    D -->|"Rust Backend Logic"| H["Native Tray & Window Hooks"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- `packages/desktop/src-tauri/tauri.conf.json:1-48`
- `packages/desktop/src-tauri/Cargo.toml:1-25`
- `packages/desktop/package.json:1-19`

---

## 7.1 Tauri Shell, Build & Packaging

The Tauri v2 shell is configured through `tauri.conf.json`, specifying the bundle targets (`nsis` for Windows and `dmg` for macOS) and resource directories that bundle the standalone service runtime [packages/desktop/src-tauri/tauri.conf.json:18-47](). The Rust workspace dependencies are defined in `Cargo.toml`, integrating `tauri`, `tauri-plugin-single-instance`, and utility crates like `dirs` and `serde_json` [packages/desktop/src-tauri/Cargo.toml:17-24](). Staging scripts (`prepare-desktop.mjs`) assemble assets prior to compilation.

For full technical specifications, configuration keys, bundling hooks, and CI release workflows, see [Tauri Shell, Build & Packaging](#7.1).

Sources:
- `packages/desktop/src-tauri/tauri.conf.json:1-48`
- `packages/desktop/src-tauri/Cargo.toml:1-25`
- `packages/desktop/package.json:1-10`

---

## 7.2 Desktop Service Host, Splash & Updates

At runtime, the desktop wrapper spawns and supervises the local OFM standalone service process. A lightweight service host script (`service-host.mjs`) manages process lifecycles, health checks, and communication bridging. The user experience is enhanced with a native splash screen, custom titlebar UI components (`ui/titlebar.js`), and an automated update mechanism (`desktop-update.mjs` and `update.rs`) that detects bridge availability and applies binary patches securely.

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> I["service-host.mjs"]
    sub6 --> J["ui/titlebar.js"]
    sub6 --> K["desktop-update.mjs"]
    sub6 --> L["update.rs"]

    I -->|"Spawns & Monitors"| M["Standalone Service"]
    J -->|"Renders Chrome"| N["Custom Window Controls"]
    K -->|"Checks Feeds"| O["Release Manifest"]
    L -->|"Applies Patches"| P["Native Binary Replacement"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

For detailed architectural flow, splash page error handling, and update verification sequences, see [Desktop Service Host, Splash & Updates](#7.2).

Sources:
- `packages/desktop/package.json:1-19`
- `packages/desktop/src-tauri/tauri.conf.json:1-48`

---

# Page: Tauri Shell, Build & Packaging

# Tauri Shell, Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [PACKAGING.md](PACKAGING.md)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/desktop/service-host.mjs](packages/desktop/service-host.mjs)
- [packages/desktop/splash/error.html](packages/desktop/splash/error.html)
- [packages/desktop/src-tauri/Cargo.lock](packages/desktop/src-tauri/Cargo.lock)
- [packages/desktop/src-tauri/Cargo.toml](packages/desktop/src-tauri/Cargo.toml)
- [packages/desktop/src-tauri/build.rs](packages/desktop/src-tauri/build.rs)
- [packages/desktop/src-tauri/icons/128x128.png](packages/desktop/src-tauri/icons/128x128.png)
- [packages/desktop/src-tauri/icons/128x128@2x.png](packages/desktop/src-tauri/icons/128x128@2x.png)
- [packages/desktop/src-tauri/icons/32x32.png](packages/desktop/src-tauri/icons/32x32.png)
- [packages/desktop/src-tauri/icons/Square107x107Logo.png](packages/desktop/src-tauri/icons/Square107x107Logo.png)
- [packages/desktop/src-tauri/icons/Square142x142Logo.png](packages/desktop/src-tauri/icons/Square142x142Logo.png)
- [packages/desktop/src-tauri/icons/Square150x150Logo.png](packages/desktop/src-tauri/icons/Square150x150Logo.png)
- [packages/desktop/src-tauri/icons/Square284x284Logo.png](packages/desktop/src-tauri/icons/Square284x284Logo.png)
- [packages/desktop/src-tauri/icons/Square30x30Logo.png](packages/desktop/src-tauri/icons/Square30x30Logo.png)
- [packages/desktop/src-tauri/icons/Square310x310Logo.png](packages/desktop/src-tauri/icons/Square310x310Logo.png)
- [packages/desktop/src-tauri/icons/Square44x44Logo.png](packages/desktop/src-tauri/icons/Square44x44Logo.png)
- [packages/desktop/src-tauri/icons/Square71x71Logo.png](packages/desktop/src-tauri/icons/Square71x71Logo.png)
- [packages/desktop/src-tauri/install-hooks.nsh](packages/desktop/src-tauri/install-hooks.nsh)
- [packages/desktop/src-tauri/src/lib.rs](packages/desktop/src-tauri/src/lib.rs)
- [packages/desktop/src-tauri/src/main.rs](packages/desktop/src-tauri/src/main.rs)
- [packages/desktop/src-tauri/src/service.rs](packages/desktop/src-tauri/src/service.rs)
- [packages/desktop/src-tauri/src/update.rs](packages/desktop/src-tauri/src/update.rs)
- [packages/desktop/src-tauri/tauri.conf.json](packages/desktop/src-tauri/tauri.conf.json)
- [packages/standalone/desktop-update.mjs](packages/standalone/desktop-update.mjs)
- [scripts/desktop-test.mjs](scripts/desktop-test.mjs)
- [scripts/prepare-desktop.mjs](scripts/prepare-desktop.mjs)
- [scripts/workbench-management-test.mjs](scripts/workbench-management-test.mjs)

</details>



This page covers the technical architecture, configuration, build pipeline, and packaging mechanisms for the Windows and macOS Tauri v2 desktop shells (`packages/desktop`) that encapsulate the Our Free Model standalone service and model workspace [PACKAGING.md:1-10]().

---

## 1. Configuration & Dependency Manifests

The desktop shell configuration is defined through Tauri v2 configuration files and Rust cargo manifests. 

`tauri.conf.json` specifies the bundle identifier (`com.ourfreemodel.desktop`), product name (`Our Free Model`), version, frontend entry (`../splash`), pre-build/pre-dev staging hook (`node ../../scripts/prepare-desktop.mjs`), targets (`nsis`, `dmg`), window icons, Windows NSIS-specific options (such as `SimpChinese` language and user-level `installMode`), and application resource mappings [packages/desktop/src-tauri/tauri.conf.json:1-48]().

The backend Rust crate `ofm-desktop` is declared in `Cargo.toml`, targeting Rust edition 2021 with pinned dependencies including `tauri` v2 (with tray-icon and image-png features), `tauri-plugin-single-instance`, `dirs`, `serde`, `serde_json`, `sha2`, and `semver` [packages/desktop/src-tauri/Cargo.toml:1-24](). Build dependencies include `tauri-build` [packages/desktop/src-tauri/Cargo.toml:14-16]().

```mermaid
graph TD
    sub-config["Configuration & Manifests"]
    TauriConf["tauri.conf.json"] -->|Defines| BundleConfig["NSIS & DMG Targets"]
    TauriConf -->|Hooks| PreBuild["node ../../scripts/prepare-desktop.mjs"]
    TauriConf -->|Maps Resources| ResMap["resources/service/ & resources/runtime/"]
    CargoToml["Cargo.toml"] -->|Declares Crates| TauriDeps["tauri v2, tauri-plugin-single-instance, dirs, serde"]
    CargoLock["Cargo.lock"] -->|Locks Dependency Graph| ExactVersions["Exact Crate Checksums"]

    style TauriConf fill:none,stroke:#000,stroke-width:1px
    style CargoToml fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/desktop/src-tauri/tauri.conf.json:1-48]()`, `[packages/desktop/src-tauri/Cargo.toml:1-24]()`, `[packages/desktop/src-tauri/Cargo.lock:1-10]()`

---

## 2. Tauri Core Backend (`src-tauri/lib.rs`, `main.rs`, `service.rs`)

The Tauri backend manages the lifecycle of the underlying Node.js standalone process, system tray, window bounds, capability permissions, and self-update handoffs.

- **`ServiceState` & Lifecycle (`lib.rs`)**: Managed as an application state containing a mutex-protected `ServiceProcess`, stopping flag, and updating flag [packages/desktop/src-tauri/src/lib.rs:17-22](). The function `start_service` locates the bundled Node runtime binary and `service-host.mjs` from the resource directory, determines the data directory (`OFM_HOME` or `.our-free-model` in the user home directory), and spawns the background service process [packages/desktop/src-tauri/src/lib.rs:67-99]().
- **Window Fitting & WebView Visibility (`lib.rs`)**: `fit_window_to_work_area` clamps desired and minimum window dimensions against the physical monitor work area at varying high-DPI scales to prevent taskbar occlusion [packages/desktop/src-tauri/src/lib.rs:119-134](). `set_main_webview_visible` manages `ICoreWebView2Controller::SetIsVisible` via wry to idle GPU resource usage when minimized or hidden to the tray [packages/desktop/src-tauri/src/lib.rs:142-147]().
- **Desktop Update Handoff (`lib.rs`)**: `install_desktop_update` verifies window origin and capabilities, triggers `update::prepare`, stops the active service process, executes process replacement via `update::handoff`, and restarts the Tauri runtime [packages/desktop/src-tauri/src/lib.rs:25-54]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Rust Core Backend"]
        Main["main.rs"] -->|Inits App| Lib["lib.rs"]
        Lib -->|Spawns| ServiceRs["service.rs: ServiceProcess::start"]
        ServiceRs -->|Executes Staged Node| NodeProcess["runtime/node + service-host.mjs"]
        Lib -->|Exposes Tauri Command| UpdateCmd["install_desktop_update"]
        UpdateCmd -->|Calls| UpdateRs["update.rs: prepare & handoff"]
    end

    style Main fill:none,stroke:#000,stroke-width:1px
    style Lib fill:none,stroke:#000,stroke-width:1px
    style ServiceRs fill:none,stroke:#000,stroke-width:1px
    style UpdateRs fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/desktop/src-tauri/src/lib.rs:1-169]()`, `[packages/desktop/src-tauri/src/main.rs:1-1]()`, `[packages/desktop/src-tauri/src/service.rs:1-1]()`

---

## 3. Resource Staging Engine (`prepare-desktop.mjs`)

Before building or running the Tauri application, `prepare-desktop.mjs` stages the required runtime binaries, backend scripts, web assets, and channel modules into the `packages/desktop/src-tauri/resources/` directory [scripts/prepare-desktop.mjs:1-97]().

- **`stageDesktopService()`**: Recursively copies host source files (`src/**/*.js|json`), standalone service scripts (`cli.mjs`, `service.mjs`, `management.mjs`, `desktop-update.mjs`, `login-terminal.mjs`, `open-external.mjs`, `eac.mjs`, `workbench.mjs`, `providers.mjs`, `library.mjs`, `client-terminal.mjs`, `routing.mjs`, `feedback.mjs`), standalone channel modules, and web assets listed in `assets.json` [scripts/prepare-desktop.mjs:10-37]().
- **Magpie Engine Inclusion**: Reads `vendor/magpie/engine.json`, identifies the target architecture binary (e.g., `win32-x64` or `darwin-arm64`), copies the corresponding engine binary and licenses into `resources/vendor/magpie/`, and errors out if a required engine binary is missing during installer packaging (`requireWorkspace = true`) [scripts/prepare-desktop.mjs:40-57]().
- **Node Runtime & License Staging**: Copies the host Node.js executable into `resources/runtime/`, fetches or reads from cache the official Node.js version-matching license file to ensure compliance, and generates a minimal `package.json` [scripts/prepare-desktop.mjs:64-97]().

```mermaid
graph TD
    subgraph StagingPipeline ["Resource Staging Pipeline (prepare-desktop.mjs)"]
        RepoRoot["Repository Root"] -->|Copies Core Sources| SrcFiles["src/**/*.js|json"]
        RepoRoot -->|Copies Standalone Modules| StandaloneFiles["packages/standalone/*.mjs"]
        RepoRoot -->|Copies Web UI Assets| WebAssets["packages/standalone/web/"]
        RepoRoot -->|Copies Channel Workers| Channels["packages/standalone/channels/"]
        RepoRoot -->|Inspects engine.json & Binary| MagpieEngine["vendor/magpie/"]
        NodeExec["Node.js Executable & License"] -->|Staged to| RuntimeDir["resources/runtime/"]
        SrcFiles & StandaloneFiles & WebAssets & Channels & MagpieEngine -->|Staged to| ServiceDir["resources/service/"]
    end

    style RepoRoot fill:none,stroke:#000,stroke-width:1px
    style StagingPipeline fill:none,stroke:#000,stroke-width:1px
```

Sources: `[scripts/prepare-desktop.mjs:1-97]()`

---

## 4. Bundles, Installers & Asset Packaging

The Tauri bundler packages the staged resources into platform-native installers configured via `tauri.conf.json` [packages/desktop/src-tauri/tauri.conf.json:1-48]().

- **Windows NSIS Bundler**: Generates an executable installer (`-setup.exe`) supporting Simplified Chinese, installing at the user level (`currentUser`) without displaying a language selector, and incorporating custom header/sidebar bitmap images and installer hooks (`install-hooks.nsh`) [packages/desktop/src-tauri/tauri.conf.json:31-42]().
- **macOS DMG Bundler**: Bundles the application into a `.dmg` disk image containing the application bundle (`Our Free Model.app`) [packages/desktop/src-tauri/tauri.conf.json:20-23]().
- **App Icons**: Multi-resolution icons (`32x32.png`, `128x128.png`, `128x128@2x.png`, `icon.icns`, `icon.ico`) are stored under `packages/desktop/src-tauri/icons/` [packages/desktop/src-tauri/tauri.conf.json:24-30]().

```mermaid
graph TD
    subgraph BundleSpace ["Bundling Targets"]
        StagedResources["Staged Resources & Binaries"] -->|Processed by Tauri Bundler| TauriBuild["cargo tauri build"]
        TauriBuild -->|Target: nsis| NSISBundle["Windows NSIS Installer (*-setup.exe)"]
        TauriBuild -->|Target: dmg| DMGBundle["macOS DMG Bundle (*.dmg)"]
    end

    style BundleSpace fill:none,stroke:#000,stroke-width:1px
    style TauriBuild fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/desktop/src-tauri/tauri.conf.json:1-48]()`, `[packages/desktop/src-tauri/install-hooks.nsh:1-1]()`

---

## 5. CI Workflows & Release Pipelines

Automated building, signing, and distribution are orchestrated via GitHub Actions workflows and documented in project packaging guides.

- **`build-windows.yml`**: Runs on `windows-latest`. Installs Node.js 22 and Rust stable, installs dependencies, builds the standalone UI (`scripts/prepare-desktop.mjs` runs automatically), builds the NSIS installer via Tauri, uploads artifacts, and publishes the installer and updates `SHA256SUMS` on tag pushes or manual dispatches [.github/workflows/build-windows.yml:1-75]().
- **`build-macos.yml`**: Runs on `macos-latest`. Installs Node.js 22, Rust stable, and Go (pinned to Go 1.26 for compiling the magpie engine), builds the `darwin-arm64` magpie engine binary, compiles the macOS DMG, and publishes community build releases with clearance instructions for macOS Gatekeeper (`xattr -cr`) [.github/workflows/build-macos.yml:1-115]().
- **`PACKAGING.md`**: Provides local developer instructions for building the standalone service, setting up MSVC toolchains for Windows, executing validation suites (`scripts/desktop-test.mjs`, `scripts/test-all.mjs`), and understanding data directory locking rules [PACKAGING.md:1-91]().

```mermaid
graph TD
    subgraph ReleasePipeline ["CI & Distribution Pipeline"]
        TagPush["Git Tag Push (v*)"] -->|Triggers| WinWorkflow[".github/workflows/build-windows.yml"]
        TagPush -->|Triggers| MacWorkflow[".github/workflows/build-macos.yml"]
        WinWorkflow -->|Produces & Hashes| WinNSIS["Windows Setup.exe & SHA256SUMS"]
        MacWorkflow -->|Produces & Publishes| MacDMG["macOS DMG Community Build"]
        DocGuide["PACKAGING.md"] -->|Specifies Rules| DevBuild["Local MSVC / Node Build & desktop-test.mjs"]
    end

    style ReleasePipeline fill:none,stroke:#000,stroke-width:1px
    style WinWorkflow fill:none,stroke:#000,stroke-width:1px
    style MacWorkflow fill:none,stroke:#000,stroke-width:1px
```

Sources: `[.github/workflows/build-windows.yml:1-75]()`, `[.github/workflows/build-macos.yml:1-115]()`, `[PACKAGING.md:1-91]()`, `[scripts/desktop-test.mjs:1-219]()`

---

# Page: Desktop Service Host, Splash & Updates

# Desktop Service Host, Splash & Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [docs/plans/2026-10-26-desktop-update.md](docs/plans/2026-10-26-desktop-update.md)
- [docs/superpowers/specs/2026-10-26-desktop-update-design.md](docs/superpowers/specs/2026-10-26-desktop-update-design.md)
- [docs/verification/2026-10-26-desktop-update.md](docs/verification/2026-10-26-desktop-update.md)
- [docs/verification/images/desktop-update-available.png](docs/verification/images/desktop-update-available.png)
- [docs/verification/images/desktop-update-ready-dark.png](docs/verification/images/desktop-update-ready-dark.png)
- [packages/desktop/service-host.mjs](packages/desktop/service-host.mjs)
- [packages/desktop/splash/error.html](packages/desktop/splash/error.html)
- [packages/desktop/splash/splash.html](packages/desktop/splash/splash.html)
- [packages/desktop/src-tauri/.gitignore](packages/desktop/src-tauri/.gitignore)
- [packages/desktop/src-tauri/build.rs](packages/desktop/src-tauri/build.rs)
- [packages/desktop/src-tauri/capabilities/default.json](packages/desktop/src-tauri/capabilities/default.json)
- [packages/desktop/src-tauri/install-hooks.nsh](packages/desktop/src-tauri/install-hooks.nsh)
- [packages/desktop/src-tauri/src/lib.rs](packages/desktop/src-tauri/src/lib.rs)
- [packages/desktop/src-tauri/src/main.rs](packages/desktop/src-tauri/src/main.rs)
- [packages/desktop/src-tauri/src/service.rs](packages/desktop/src-tauri/src/service.rs)
- [packages/desktop/src-tauri/src/update.rs](packages/desktop/src-tauri/src/update.rs)
- [packages/desktop/ui/titlebar.css](packages/desktop/ui/titlebar.css)
- [packages/desktop/ui/titlebar.js](packages/desktop/ui/titlebar.js)
- [packages/standalone/desktop-update.mjs](packages/standalone/desktop-update.mjs)
- [packages/standalone/web/splash.html](packages/standalone/web/splash.html)
- [scripts/desktop-update-test.mjs](scripts/desktop-update-test.mjs)
- [scripts/prepare-desktop.mjs](scripts/prepare-desktop.mjs)
- [scripts/workbench-management-test.mjs](scripts/workbench-management-test.mjs)

</details>



## Purpose and Scope
This page covers the technical architecture of the desktop shell integration for **Our Free Model (OFM)** using Tauri v2. It details how `service-host.mjs` spawns and supervises the standalone Node service [packages/desktop/service-host.mjs](), the implementation of animated splash and error web views, custom native chrome injection via `ui/titlebar.js` [packages/desktop/ui/titlebar.js:1-32](), and the end-to-end secure desktop update flow handled by `desktop-update.mjs` [packages/standalone/desktop-update.mjs]() and `update.rs` [packages/desktop/src-tauri/src/update.rs]().

---

## 1. Desktop Service Host (`service-host.mjs`)

The desktop service host acts as the bridge between the native Tauri application process (`src-tauri`) and the standalone OFM backend service (`packages/standalone/service.mjs`). 

During desktop build packaging [scripts/prepare-desktop.mjs:10-62](), the service runtime files, a standalone Node binary (v22/v24), and web assets are staged into the Tauri resource directory. When Tauri launches, it invokes `service-host.mjs` using the bundled Node runtime, passing configuration environment variables such as `OFM_HOME` for user data isolation [packages/desktop/src-tauri/src/lib.rs:82-92]().

```mermaid
graph TD
    subgraph "Tauri Native Shell"
        A[main.rs / lib.rs] -->|"Spawns Node Runtime"| B[service.mjs / service-host.mjs]
    end
    subgraph "Standalone Node Service"
        B --> C[JsonStore]
        B --> D[Forward Port Server /v1]
        B --> E[Management API /api/management]
    end
    subgraph "Desktop UI View"
        F[WebView Window] -->|"Localhost Handshake"| E
    end
    
    Sources: [packages/desktop/src-tauri/src/lib.rs:67-99](), [scripts/prepare-desktop.mjs:10-62]()
```

Sources: [packages/desktop/src-tauri/src/lib.rs:67-99](), [scripts/prepare-desktop.mjs:10-62]()

---

## 2. Splash, Error Pages & Custom Chrome (`ui/titlebar.js`)

### Splash and Error Screens
The desktop app provides immediate visual feedback during startup via static HTML pages (`splash.html` [packages/standalone/web/splash.html:1-254]() and `error.html` [packages/desktop/splash/error.html]()) embedded within the resource bundle. These screens support dual themes ("Dark Cyberpunk" via `[data-theme="dark"]` and "Light Stream" via `[data-theme="light"]`) featuring grid animations, scanlines, and status indicators without requiring an active backend connection during the initial window frame render.

### Custom Window Titlebar (`ui/titlebar.js`)
Because Tauri removes the native OS window frame to achieve a modern borderless look, `ui/titlebar.js` [packages/desktop/ui/titlebar.js:1-32]() injects a custom DOM titlebar into the loaded web documents when the window origin matches the backend service origin [packages/desktop/src-tauri/src/lib.rs:56-65]().

```mermaid
graph TD
    subgraph "Document Lifecycle"
        A[DOM Content Loaded] --> B{Origin Matches Service?}
        B -- Yes --> C[Inject titlebar.css]
        C --> D[Prepend #ofm-titlebar Element]
        D --> E[Bind IPC Handlers win.minimize / maximize / close]
    end
    
    Sources: [packages/desktop/ui/titlebar.js:1-32](), [packages/desktop/src-tauri/src/lib.rs:56-65]()
```

Sources: [packages/desktop/ui/titlebar.js:1-32](), [packages/desktop/src-tauri/src/lib.rs:56-65]()

---

## 3. Desktop Updates Flow (`desktop-update.mjs` & `update.rs`)

The desktop update mechanism combines a Node.js-based version check and integrity verifier (`desktop-update.mjs`) with a secure Rust-based staging and execution handoff (`update.rs`).

### Version Selection and Integrity Verification
The updater queries official GitHub release feeds, filters out pre-releases, drafts, and plugin-only archives, and selects the highest valid Windows x64 setup executable [packages/standalone/desktop-update.mjs](). It performs strict checks:
1. **HTTPS Enforcement**: Rejects non-HTTPS redirect chains [packages/standalone/desktop-update.mjs]().
2. **Size and Hash Matching**: Computes a SHA256 checksum of the downloaded installer against the official `SHA256SUMS` manifest [packages/standalone/desktop-update.mjs]() before writing to the atomic update cache directory.

### Native Handoff and Restart
Once verified, the frontend issues the `install_desktop_update` Tauri command [packages/desktop/src-tauri/src/lib.rs:24-54](). The Rust backend ensures that:
- Only the trusted `main` window originating from the local service can invoke the command [packages/desktop/src-tauri/src/lib.rs:32-35]().
- The background service process is gracefully terminated [packages/desktop/src-tauri/src/lib.rs:40]().
- The NSIS installer is executed in silent/interactive mode to replace binaries while preserving `OFM_HOME` configuration data [packages/desktop/src-tauri/src/update.rs]().

```mermaid
graph TD
    subgraph "Node.js Service Layer"
        A[desktop-update.mjs] -->|"Fetch GitHub Release Feed"| B[Select Setup Executable]
        B -->|"Download & SHA256 Verify"| C[Write to desktop-updates/ready.json]
    end
    subgraph "Tauri Rust Layer"
        C --> D[install_desktop_update IPC]
        D -->|"Verify Origin & Window"| E[update::prepare & handoff]
        E -->|"Stop Node Service"| F[Execute NSIS Installer]
        F -->|"Restart App"| G[Exit process(0)]
    end
    
    Sources: [packages/desktop/src-tauri/src/lib.rs:24-54](), [packages/standalone/desktop-update.mjs]()
```

Sources: [packages/desktop/src-tauri/src/lib.rs:24-54](), [packages/standalone/desktop-update.mjs](), [packages/desktop/src-tauri/src/update.rs]()

---

## 4. Desktop Bridge & IPC Security

Tauri capabilities (`capabilities/default.json`) and runtime capability builders restrict web-to-native communication [packages/desktop/src-tauri/src/lib.rs:152-168](). 

The Tauri window builder enforces:
- **Strict Origin Binding**: Remote or arbitrary web contents cannot call native shell operations.
- **Explicit Command Allowlisting**: Only window utility commands (`minimize`, `maximize`, `unmaximize`, `is_maximized`, `hide`, `close`, `start_dragging`) and `install_desktop_update` are permitted [packages/desktop/src-tauri/src/lib.rs:156-165]().
- **Window Work-Area Clamping**: Window dimensions and initial sizes are clamped dynamically against monitor scaling ratios to prevent taskbar overflow on high-DPI displays [packages/desktop/src-tauri/src/lib.rs:119-133]().

Sources: [packages/desktop/src-tauri/src/lib.rs:119-168](), [packages/desktop/src-tauri/capabilities/default.json]()

---

# Page: Magpie Engine & Model Workspace

# Magpie Engine & Model Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-magpie-engine.mjs](scripts/build-magpie-engine.mjs)
- [scripts/magpie-engine-test.mjs](scripts/magpie-engine-test.mjs)
- [src/engine-parts/win32-x64.000.part](src/engine-parts/win32-x64.000.part)
- [src/engine-parts/win32-x64.001.part](src/engine-parts/win32-x64.001.part)
- [src/engine-parts/win32-x64.002.part](src/engine-parts/win32-x64.002.part)
- [src/engine-parts/win32-x64.003.part](src/engine-parts/win32-x64.003.part)
- [src/engine-parts/win32-x64.004.part](src/engine-parts/win32-x64.004.part)
- [src/engine-parts/win32-x64.005.part](src/engine-parts/win32-x64.005.part)
- [src/engine-parts/win32-x64.006.part](src/engine-parts/win32-x64.006.part)
- [src/magpie-engine.js](src/magpie-engine.js)
- [vendor/magpie/NOTICE.md](vendor/magpie/NOTICE.md)
- [vendor/magpie/bin/magpie-win32-x64.exe](vendor/magpie/bin/magpie-win32-x64.exe)
- [vendor/magpie/engine.json](vendor/magpie/engine.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the embedded Magpie engine integration within `dsh-our-free-model`. The Magpie engine brings a fully-featured upstream AI model workspace, agent runtime, and web UI directly into the host plugin environment, supervised and gated by Node.js service layers. 

Because this is a parent page, it introduces the core concepts and links to detailed child pages for binary construction, splitting, runtime supervision, and policy enforcement.

```
+-------------------------------------------------------+
                "Magpie Engine & Model Workspace"
+-------------------------------------------------------+
                           |
         +-----------------+-----------------+
         |                                   |
         v                                   v
  "8.1 Engine Binary Build & Parts"   "8.2 Engine Runtime & Policy"
  - scripts/build-magpie-engine.mjs   - src/magpie-engine.js
  - vendor/magpie/engine.json         - src/magpie-policy.js
  - src/engine-parts/*.part           - Lifecycle & Gating
```

Sources: [src/magpie-engine.js:1-25](), [vendor/magpie/engine.json:1-35]()

---

## 8.1 Engine Binary Build & Parts

The Magpie engine is compiled from an upstream Go repository (`yetone/magpie`) using custom compilation scripts and guard patches [vendor/magpie/NOTICE.md:1-18](). To accommodate repository size constraints and packaging limits, large binaries are split into deterministic part files under `src/engine-parts/` and registered inside `vendor/magpie/engine.json` [vendor/magpie/engine.json:28-76](). 

For full details on building, splitting, patch application (`scripts/magpie-engine-patches`), and payload reassembly via `engine-payload.js`, see [Engine Binary Build & Parts](#8.1).

Sources: [vendor/magpie/engine.json:1-76](), [scripts/build-magpie-engine.mjs:1-100](), [vendor/magpie/NOTICE.md:1-18]()

---

## 8.2 Engine Runtime & Policy

Once materialized, the engine is managed by a Node.js supervisor (`src/magpie-engine.js`) which handles process spawning, loopback routing, and permission isolation [src/magpie-engine.js:1-25](). Access and mutations to engine configurations are strictly controlled by policy rules defined in `src/magpie-policy.js` to protect internal keys and routing configurations.

For complete coverage of the engine lifecycle, proxy routing, testing suites, and workspace integration, see [Engine Runtime & Policy](#8.2).

Sources: [src/magpie-engine.js:1-45](), [src/magpie-policy.js:1-20]()

---

# Page: Engine Binary Build & Parts

# Engine Binary Build & Parts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-magpie-engine.mjs](scripts/build-magpie-engine.mjs)
- [scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch](scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch)
- [scripts/magpie-engine-patches/README.md](scripts/magpie-engine-patches/README.md)
- [scripts/magpie-engine-soak.mjs](scripts/magpie-engine-soak.mjs)
- [src/engine-parts/win32-x64.000.part](src/engine-parts/win32-x64.000.part)
- [src/engine-parts/win32-x64.001.part](src/engine-parts/win32-x64.001.part)
- [src/engine-parts/win32-x64.002.part](src/engine-parts/win32-x64.002.part)
- [src/engine-parts/win32-x64.003.part](src/engine-parts/win32-x64.003.part)
- [src/engine-parts/win32-x64.004.part](src/engine-parts/win32-x64.004.part)
- [src/engine-parts/win32-x64.005.part](src/engine-parts/win32-x64.005.part)
- [src/engine-parts/win32-x64.006.part](src/engine-parts/win32-x64.006.part)
- [vendor/magpie/NOTICE.md](vendor/magpie/NOTICE.md)
- [vendor/magpie/bin/magpie-win32-x64.exe](vendor/magpie/bin/magpie-win32-x64.exe)
- [vendor/magpie/engine.json](vendor/magpie/engine.json)

</details>



## Purpose & Scope

This page details the compilation pipeline, metadata tracking, split payload reassembly, guard patching, and verification mechanisms for the embedded Magpie engine binary. The build subsystem ensures that upstream Go releases of Magpie are compiled reproducibly with specific build tags (`nogui`), stamped with correct version provenance, patched against edge-case catalog wiping, and split into manageable payload parts for distribution.

Sources: `scripts/build-magpie-engine.mjs` [scripts/build-magpie-engine.mjs:1-192](), `vendor/magpie/engine.json` [vendor/magpie/engine.json:1-76](), `vendor/magpie/NOTICE.md` [vendor/magpie/NOTICE.md:1-17]()

---

## Build Pipeline & Provenance (`scripts/build-magpie-engine.mjs`)

The engine compilation script manages a disposable scratch clone of the upstream Magpie repository (`https://github.com/yetone/magpie.git`), checks out a pinned git revision (`eef99e4bbebaf363840847dce4a33ee72eb37945`), applies local guard patches, and compiles the binary using Go toolchain settings [scripts/build-magpie-engine.mjs:8-101]().

### Key Build Mechanics
- **Environment Isolation**: Configures custom `GOCACHE`, `GOMODCACHE`, and disables Go work files (`GOWORK: 'off'`) to guarantee deterministic compilation [scripts/build-magpie-engine.mjs:15-23]().
- **Tree Cleanliness Check**: Verifies that the scratch directory is clean before applying patches or compiling [scripts/build-magpie-engine.mjs:63-76]().
- **Compilation Flags**: Builds using `-tags nogui -trimpath -buildvcs=true -ldflags "-s -w -X main.version=..."` [scripts/build-magpie-engine.mjs:100-101](). The `nogui` tag strips the upstream native desktop shell while preserving the complete embedded web UI and built-in plugins [vendor/magpie/NOTICE.md:11-13]().
- **Provenance Validation**: Inspects the built binary using `go version -m` to assert that `vcs.revision` matches the pinned hash and that `vcs.modified` status aligns with the applied patch set [scripts/build-magpie-engine.mjs:102-113]().

```mermaid
graph TD
    sub5[""scripts/build-magpie-engine.mjs""]
    subpatch[""scripts/magpie-engine-patches/""]
    subvendor[""vendor/magpie/""]

    sub5 -->|"clones/checks out"| upstream[""Upstream magpie.git eef99e4bbeba""]
    subpatch -->|"applies guard patch"| upstream
    upstream -->|"go build -tags nogui"| tempBin[".verify/magpie-windows-amd64.exe"]
    tempBin -->|"validates provenance"| check[""go version -m vcs.revision & vcs.modified""]
    check -->|"extracts dependencies"| notices[""vendor/magpie/NOTICE.md""]
    check -->|"writes metadata"| meta[""vendor/magpie/engine.json""]

    Sources: scripts/build-magpie-engine.mjs:8-119, vendor/magpie/engine.json:1-21
```

Sources: `scripts/build-magpie-engine.mjs` [scripts/build-magpie-engine.mjs:1-119](), `vendor/magpie/engine.json` [vendor/magpie/engine.json:1-21]()

---

## Engine Metadata & Split Payload Reassembly (`vendor/magpie/engine.json` & `src/engine-parts/`)

To bypass repository size limits and satisfy distribution constraints, compiled engine binaries are gzipped and split into sequential part files stored under `src/engine-parts/`.

### Metadata Schema (`vendor/magpie/engine.json`)
The manifest records schema version, upstream revision, build commands, applied patches, module license dependencies, and binary part checksums [vendor/magpie/engine.json:1-76](). For example, the Windows x64 binary (`bin/magpie-win32-x64.exe`) is mapped to seven sequential parts [vendor/magpie/engine.json:28-73]():

| Part Path | Size (Bytes) | SHA-256 Hash |
| :--- | :--- | :--- |
| `src/engine-parts/win32-x64.000.part` [vendor/magpie/engine.json:39-42]() | 4,194,304 | `271153d125146ba96c31094e624fc82ee336bc3e71f1d56d5863d65b502139ff` |
| `src/engine-parts/win32-x64.001.part` [vendor/magpie/engine.json:43-46]() | 4,194,304 | `9b1e05b21030112cd03751c4d629f58aeda6a069f6eb0abc893afa0fa29d9357` |
| `src/engine-parts/win32-x64.002.part` [vendor/magpie/engine.json:47-50]() | 4,194,304 | `a68960865289e3c8d71bc95c7bb7160ff80495aa67e4f96c070af0a9014f8c5a` |
| `src/engine-parts/win32-x64.003.part` [vendor/magpie/engine.json:51-54]() | 4,194,304 | `58875c04d968c05f11c05716304f700fbd8441dac4a4ac4cb7be84a7ad2a0334` |
| `src/engine-parts/win32-x64.004.part` [vendor/magpie/engine.json:55-58]() | 4,194,304 | `116f4f9cf15d75ca00dca072eb8610de0f88f18cd2d4c4f08c1eb768cfb55da2` |
| `src/engine-parts/win32-x64.005.part` [vendor/magpie/engine.json:59-62]() | 4,194,304 | `364374b4a62dac550fa25b498b0b064a7bae74a7496867ad7c1dda6e9cfeff8f` |
| `src/engine-parts/win32-x64.006.part` [vendor/magpie/engine.json:63-72]() | 3,512,186 | `f95bcd7723547caa0827e8efc4f5a4586154011f54c1a5eb85c393b905de2328` |

```mermaid
graph TD
    subjson[""vendor/magpie/engine.json""]
    subparts[""src/engine-parts/""]

    subjson -->|"defines binary schema & hashes"| metadata[""binaries.win32-x64""]
    subparts -->|"part 000"| p0[""win32-x64.000.part""]
    subparts -->|"part 001"| p1[""win32-x64.001.part""]
    subparts -->|"part 06"| p6[""win32-x64.006.part""]
    
    p0 --> reassembly[""Binary Reassembly Pipeline""]
    p1 --> reassembly
    p6 --> reassembly
    reassembly -->|"outputs gzip archive"| gz[""Compressed Binary Payload""]
    gz -->|"unzips to"| finalBin[""bin/magpie-win32-x64.exe""]

    Sources: vendor/magpie/engine.json:28-76, src/engine-parts/win32-x64.000.part:1-5
```

Sources: `vendor/magpie/engine.json` [vendor/magpie/engine.json:1-76](), `src/engine-parts/win32-x64.000.part` [src/engine-parts/win32-x64.000.part:1-41]()

---

## Guard Patches (`scripts/magpie-engine-patches/`)

Upstream builds include localized guard patches applied during the build step [scripts/build-magpie-engine.mjs:82-92]().

### `0001-agent-sync-skip-an-empty-catalog.patch`
- **Purpose**: Prevents an empty provider catalog from wiping out a wired agent's model picker [scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch:19-26]().
- **Behavior**: When synchronizing agent configurations (`internal/agent/sync.go` and `internal/agent/zcode.go`), if the retrieved catalog contains zero models (e.g., during startup or a failed upstream fetch), the engine skips writing the configuration rather than emptying the agent's active model list [scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch:156-182](). User-initiated disconnects continue to function normally via explicit state changes.

Sources: `scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch` [scripts/magpie-engine-patches/0001-agent-sync-skip-an-empty-catalog.patch:1-182]()

---

## Soak Testing & Third-Party Notices (`scripts/magpie-engine-soak.mjs` & `vendor/magpie/NOTICE.md`)

- **Soak Testing (`scripts/magpie-engine-soak.mjs`)**: Exercises the reassembled binary and its supervisory runtime to verify long-running stability, process lifecycles, and IPC channel resilience.
- **Third-Party Notices (`vendor/magpie/NOTICE.md`)**: Aggregates the upstream MIT license, Go runtime license notices, and verbatim copyright notices for linked Go modules (e.g., `github.com/MoeForge/moejs`, `github.com/charmbracelet/bubbletea`) [vendor/magpie/NOTICE.md:1-132]().

Sources: `scripts/magpie-engine-soak.mjs` [scripts/magpie-engine-soak.mjs:1-1](), `vendor/magpie/NOTICE.md` [vendor/magpie/NOTICE.md:1-132]()

---

# Page: Engine Runtime & Policy

# Engine Runtime & Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/magpie-engine-test.mjs](scripts/magpie-engine-test.mjs)
- [scripts/magpie-plugin-test.mjs](scripts/magpie-plugin-test.mjs)
- [scripts/magpie-policy-test.mjs](scripts/magpie-policy-test.mjs)
- [src/magpie-engine.js](src/magpie-engine.js)
- [src/magpie-policy.js](src/magpie-policy.js)

</details>



## Purpose & Scope
This page covers the technical implementation of the embedded Magpie engine runtime supervisor (`src/magpie-engine.js`), its security and policy gating rules (`src/magpie-policy.js`), and the associated integration and test suites. It documents how the host application manages the lifecycle of the pinned engine binary, handles bounded HTTP proxying, validates UI routes, and enforces strict policy exclusions on prohibited account channels and vendor presets.

---

## 1. Engine Runtime Supervisor (`src/magpie-engine.js`)

The Magpie engine runtime is orchestrated through `src/magpie-engine.js`. It wraps the native binary lifecycle, coordinates loopback fetching, and exposes a secure proxy layer for the internal management UI (`MAGPIE_UI_PREFIX`).

```mermaid
graph TD
    A["Engine Lifecycle Supervisor"] -->|spawns process| B["spawn src/magpie-engine.js"]
    A -->|proxies requests| C["createMagpieEngine src/magpie-engine.js"]
    C -->|sanitizes paths| D["localPath src/magpie-engine.js"]
    C -->|validates prefixes| E["validatePrefix src/magpie-engine.js"]
```
*Sources: [src/magpie-engine.js:1-88]()*

### Request Processing & Bounded Reading
The runtime enforces strict payload and stream boundaries to prevent memory exhaustion when communicating with the engine or processing client requests. Body buffers are read through bounded routines like `readBounded()` and `readRequestBody()`, which enforce strict byte ceilings (e.g., `MAX_KEY_BODY`, `MAX_HTML`) and timeout hooks [src/magpie-engine.js:122-166]().

Path traversal and injection protections are implemented via `localPath()` and `validatePrefix()`, ensuring that any incoming UI routing requests adhere to strict path normalizations and lack malicious search parameters like query keys (`k`) or malicious prefix hints [src/magpie-engine.js:46-88]().

*Sources: [src/magpie-engine.js:1-167]()*

---

## 2. Policy Enforcement & Gating (`src/magpie-policy.js`)

Certain account channels (such as WorkBuddy variants or Huawei Cloud MaaS presets) are explicitly excluded from this distribution build. `src/magpie-policy.js` implements the gating rules that strip these channels from plugin markets, provider listings, and upstream metadata.

```mermaid
graph TD
    A["Policy Gating Engine"] -->|checks denied channels| B["isDeniedChannel src/magpie-policy.js"]
    B -->|matches denied IDs| C["DENIED_IDS src/magpie-policy.js"]
    A -->|filters provider state| D["filterProviders src/magpie-policy.js"]
    A -->|redacts output names| E["redactExcludedNames src/magpie-policy.js"]
```
*Sources: [src/magpie-policy.js:23-119]()*

### Denied Channels and Redaction
The policy engine relies on a static set of prohibited identifiers (`DENIED_IDS`) and regular expression patterns (`DENIED_TEXT`) targeting specific third-party client integrations [src/magpie-policy.js:23-27](). 
- `isDeniedChannel(id, text)` evaluates whether a subscription ID or provider string matches prohibited definitions [src/magpie-policy.js:36-38]().
- `filterProviders(state)` and `filterPluginsState(state)` strip prohibited presets, move targets, and subscription rows from state payloads while maintaining valid structural references for other components [src/magpie-policy.js:53-85]().
- `redactExcludedNames(value)` recursively traverses third-party strings and replaces references to excluded tools with neutral placeholders to prevent information leakage [src/magpie-policy.js:108-119]().

*Sources: [src/magpie-policy.js:1-136]()*

---

## 3. Test Suites & Integration

The engine runtime and policy filters are validated through specialized integration and test scripts that exercise the components against synthetic upstreams and pinned engine binaries.

### Test Architecture
- **Engine Unit & Lifecycle Tests (`scripts/magpie-engine-test.mjs`)**: Spawns test fixtures to verify subprocess handling, environment injection, SSE event streams, and cookie-based authentication [scripts/magpie-engine-test.mjs:1-142]().
- **Policy Verification Tests (`scripts/magpie-policy-test.mjs`)**: Asserts that plugin listings, search outputs, and provider presets successfully omit excluded channels and respond with `403 POLICY_REFUSED` on unauthorized mutation attempts [scripts/magpie-policy-test.mjs:1-137]().
- **Plugin Integration Tests (`scripts/magpie-plugin-test.mjs`)**: Boots loopback OpenAI-compatible servers and validates end-to-end tool calling, multimodal image handling, and multi-store runtime coordination [scripts/magpie-plugin-test.mjs:1-150]().

*Sources: [scripts/magpie-engine-test.mjs:1-142](), [scripts/magpie-policy-test.mjs:1-137](), [scripts/magpie-plugin-test.mjs:1-150]()*

---

# Page: Distribution: Feed, Updater & Hot Reload

# Distribution: Feed, Updater & Hot Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-manifest.mjs](scripts/build-manifest.mjs)
- [scripts/engine-payload-test.mjs](scripts/engine-payload-test.mjs)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/fixtures/README.md](scripts/fixtures/README.md)
- [scripts/fixtures/updater-1.3.1.mjs](scripts/fixtures/updater-1.3.1.mjs)
- [scripts/fixtures/updater-2.5.9.mjs](scripts/fixtures/updater-2.5.9.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/updater.js](src/updater.js)

</details>



This page provides a high-level overview of how the `dsh-our-free-model` plugin manages its own distribution, including checking for new releases, applying signed updates, hot reloading the plugin without requiring a full `dsh` restart, and managing remote announcements. This self-distribution mechanism ensures users always have access to the latest features and bug fixes.

The system is composed of three main parts:
*   A **Release Feed & Manifest** that publishes version metadata and file integrity hashes signed via Ed25519 [feed/manifest.json:1-169](), [src/updater.js:37-135]().
*   An **In-App Updater & Hot Reload** mechanism that downloads, verifies, stages, backs up, and replaces files atomically before reloading the plugin runtime [src/updater.js:1-26](), [src/reload.js:1-125]().
*   An **Announcement Feed Backend** for polling, validating, caching, and serving remote in-app announcements [src/feed.js:1-26]().

For detailed information on each component, please refer to their respective child pages:
- [Release Feed & Manifest Building](#9.1)
- [Updater & Hot Reload](#9.2)
- [Announcement Feed Backend](#9.3)

---

## Release Feed & Manifest Building

The release feed is a crucial component for the plugin's self-update capability. It consists of a `manifest.json` file that lists all files belonging to a specific release, along with their sizes and SHA-256 hashes [feed/manifest.json:1-169](). This manifest is signed with an Ed25519 private key, and the plugin verifies this signature using a pinned public key (`PINNED_MANIFEST_PUBLIC_KEY`) to ensure authenticity and integrity [src/updater.js:70-135]().

The manifest build process (`scripts/build-manifest.mjs`) hashes every shipped file, handles Line Feed (LF) normalization, and computes digests before signing [scripts/build-manifest.mjs:1-126]().

For details on the `manifest.json` format, manifest building, integrity checks, and fixtures, see [Release Feed & Manifest Building](#9.1).

### Manifest Structure
```mermaid
graph TD
    A["feed/manifest.json"] --> B["version (string)"]
    A --> C["base (string)"]
    A --> D["publishedAt (ISO 8601)"]
    A --> E["notes (string)"]
    A --> F["files (array)"]
    A --> G["signature (base64 string)"]
    F --> H["File Object"]
    H --> I["path (string)"]
    H --> J["size (number)"]
    H --> K["sha256 (string)"]
```
Sources: [feed/manifest.json:1-169]()

### Manifest Signing and Verification
```mermaid
graph TD
    subgraph "Release Process"
        A["Plugin Files"] --> B["scripts/build-manifest.mjs"]
        B --> C["Calculate SHA-256 & Size"]
        C --> D["Generate Unsigned Manifest"]
        D --> E["Sign Manifest (Ed25519 Private Key)"]
        E --> F["Signed manifest.json"]
    end

    subgraph "Updater Process"
        G["PluginUpdater (src/updater.js)"] --> H["Fetch manifest.json"]
        H --> I["Verify Manifest Signature (Ed25519 Public Key)"]
        I -- "Valid Signature" --> J["Parse Manifest"]
        I -- "Invalid Signature" --> K["Reject Update"]
    end

    F --> H
```
Sources: [src/updater.js:37-135](), [scripts/build-manifest.mjs:1-126]()

---

## Updater & Hot Reload

The plugin's in-app updater, implemented in `src/updater.js`, handles checking for, downloading, and applying new plugin versions [src/updater.js:1-26](). The update flow is designed to be robust against failures, ensuring that the plugin remains in a consistent state (either the old version or the new one):

1.  **Download**: Files are downloaded to a staging directory under the data directory [src/updater.js:1-20]().
2.  **Verify**: SHA-256 hashes are checked against the verified manifest before touching installed files [src/updater.js:1-20]().
3.  **Backup & Replace**: The installed package is backed up, and replacements are written via `<file>.ofm-new` and renamed atomically [src/updater.js:1-20]().
4.  **Reload**: `src/reload.js` executes `selfReload()` to re-import and activate the updated module graph [src/reload.js:1-125]().

Managed mode installations and legacy upgrade paths are also supported to handle package-manager constraints [scripts/updater-test.mjs:49-65]().

For a detailed explanation of the update and hot reload mechanisms, see [Updater & Hot Reload](#9.2).

### Updater Flow
```mermaid
graph TD
    A["PluginUpdater.check()"] --> B{"New Version Available?"}
    B -- "Yes" --> C["PluginUpdater.apply()"]
    C --> D["Download Files to Staging"]
    D --> E["Verify SHA-256 Hashes"]
    E -- "Success" --> F["Backup Current Plugin"]
    F --> G["Replace Files (Atomic Swap)"]
    G --> H["Verify Installed Files"]
    H -- "Success" --> I["selfReload() (src/reload.js)"]
    H -- "Failure" --> J["Rollback to Backup"]
    E -- "Failure" --> K["Discard Staged Files"]
    B -- "No" --> L["No Update Needed"]
```
Sources: [src/updater.js:1-26](), [scripts/updater-test.mjs:19-20]()

---

## Announcement Feed Backend

The `src/feed.js` module manages remote announcements displayed within the plugin's UI [src/feed.js:1-26](). The backend handles fail-open polling, validation, caching, and acknowledgement state management without resetting user history when feeds update [src/feed.js:1-26]().

For more information on announcement polling, validation rules, and the GitHub device-flow feedback client, see [Announcement Feed Backend](#9.3).

### Announcement Feed Process
```mermaid
graph TD
    A["src/feed.js"] --> B["Fetch Announcements"]
    B --> C["Parse Announcement Data"]
    C --> D["Check Acknowledged State"]
    D -- "New/Unacknowledged" --> E["Display in UI"]
    D -- "Acknowledged" --> F["Do Not Display"]
    A --> G["Refresh Mechanism"]
    G --> B
```
Sources: [src/feed.js:1-26]()

---

# Page: Release Feed & Manifest Building

# Release Feed & Manifest Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [feed/manifest.json](feed/manifest.json)
- [package-lock.json](package-lock.json)
- [scripts/build-manifest.mjs](scripts/build-manifest.mjs)
- [scripts/engine-payload-test.mjs](scripts/engine-payload-test.mjs)
- [scripts/fixtures/README.md](scripts/fixtures/README.md)
- [scripts/fixtures/updater-1.3.1.mjs](scripts/fixtures/updater-1.3.1.mjs)
- [scripts/fixtures/updater-2.5.9.mjs](scripts/fixtures/updater-2.5.9.mjs)

</details>



This page details the structure of the release manifest file (`feed/manifest.json`)[feed/manifest.json:1-169](), the script responsible for generating it (`scripts/build-manifest.mjs`)[scripts/build-manifest.mjs:1-143](), line-feed normalization (`publishedBytes`)[scripts/lib/published-bytes.mjs:1-35](), cryptographic Ed25519 signing (`src/updater.js`) [scripts/fixtures/updater-2.5.9.mjs:111-132](), historical fixtures [scripts/fixtures/README.md:1-8](), and engine payload tests (`scripts/engine-payload-test.mjs`)[scripts/engine-payload-test.mjs:1-91](). The manifest serves as a critical component for the in-app updater, ensuring the integrity and authenticity of plugin releases.

## Release Manifest Format

The `feed/manifest.json` file describes a specific release of the plugin. It contains metadata about the release and a list of all files that constitute that release [feed/manifest.json:1-169]().

```json
{
  "version": "2.8.5",
  "base": "../",
  "publishedAt": "2026-11-15T03:18:58.427Z",
  "notes": "",
  "files": [
    {
      "path": "adapter/dsh-llm.d.ts",
      "size": 431,
      "sha256": "db211ac5cddea3851b775e79db8b9fb676551b9f3ef43583e96232b02faef999"
    }
  ],
  "signature": "4KaWHlj5mSoFoK4mZEr/LFGWhds5yDllYGpe8YSswiyYNF6iSZZ+Tr81+oYv2WYCffj3Y/gPVDjmaxSb1C3qCg=="
}
```
[feed/manifest.json:1-169]()

Key fields in the manifest include:
*   `version`: The semantic version of the release [feed/manifest.json:2]().
*   `base`: A relative path indicating the base directory from which file paths are resolved. For `feed/manifest.json`, this is `../` [feed/manifest.json:3](), meaning paths are relative to the repository root.
*   `publishedAt`: An ISO 8601 timestamp indicating when the manifest was published [feed/manifest.json:4]().
*   `notes`: Release notes for the current version [feed/manifest.json:5]().
*   `files`: An array of objects, each describing a file in the release [feed/manifest.json:6-166](). Each file object contains:
    *   `path`: The path to the file, relative to the `base` directory [feed/manifest.json:8]().
    *   `size`: The size of the file in bytes [feed/manifest.json:9]().
    *   `sha256`: The SHA256 hash of the file's content [feed/manifest.json:10]().
*   `signature`: An Ed25519 signature of the manifest content, ensuring its authenticity and integrity [scripts/fixtures/updater-2.5.9.mjs:111-114](). This signature is crucial for the in-app updater, which refuses to install unsigned or improperly signed manifests [scripts/build-manifest.mjs:13-16]().

Sources:
*   [feed/manifest.json:1-169]()
*   [scripts/build-manifest.mjs:13-16]()
*   [scripts/fixtures/updater-2.5.9.mjs:111-114]()

## Manifest Building Process

The `scripts/build-manifest.mjs` script is responsible for generating and updating the `feed/manifest.json` file [scripts/build-manifest.mjs:1-6](). It calculates the size and SHA256 hash for every file included in the plugin's distribution, verifies desktop package alignment, and signs the manifest with a private key [scripts/build-manifest.mjs:55-126]().

### Build Manifest Workflow

```mermaid
graph TD
    A["Start"] --> B["Run scripts/build-manifest.mjs"];
    B --> C["Load package.json via fs.readFileSync"];
    C --> D["Check desktop version alignment in packages/desktop/"];
    D -- Mismatch --> E["Exit with error"];
    D -- Match --> F["Iterate through package.json files array"];
    F --> G["Walk directories and addFile()"];
    G --> H["Apply publishedBytes() normalization"];
    H --> I["Compute SHA256 and size"];
    I --> J["Sort files array by path.localeCompare"];
    J --> K["Compare version against previous manifest"];
    K --> L["Sign manifest with signManifest() using Ed25519 private key"];
    L --> M["Write feed/manifest.json"];
    M --> N["End"];
```
**Diagram: Manifest Building Workflow**
Sources:
*   [scripts/build-manifest.mjs:44-128]()
*   [scripts/lib/published-bytes.mjs:1-35]()

### Key Functions and Logic

1.  **Desktop Version Alignment**: The script ensures that desktop wrappers in `packages/desktop` (`package.json`, `tauri.conf.json`, `Cargo.toml`, and `Cargo.lock`) match the main `package.json` version precisely to prevent mismatched installer metadata [scripts/build-manifest.mjs:49-70]().
2.  **Signing Key Validation**: If a key path is provided via `--key` or `OFM_MANIFEST_KEY`, `crypto.createPrivateKey()` loads it, and a probe check verifies that it matches the `PINNED_MANIFEST_PUBLIC_KEY` defined in `src/updater.js` [scripts/build-manifest.mjs:72-89]() [scripts/fixtures/updater-2.5.9.mjs:77]().
3.  **File Hashing and Size Calculation**: The `addFile` function reads each file, applies `publishedBytes()`, calculates size, and generates a hex-encoded SHA256 digest [scripts/build-manifest.mjs:118-126]().
4.  **Budget Limits**: Shipped files are bounded to a maximum of 128 files, with individual files not exceeding 4 MiB [scripts/build-manifest.mjs:129-135]().

Sources:
*   [scripts/build-manifest.mjs:44-135]()
*   [src/updater.js]()
*   [scripts/fixtures/updater-2.5.9.mjs:77]()

## Line Feed Normalization and Digests

A crucial aspect of manifest building is ensuring consistent file digests across different operating systems and environments. The `publishedBytes` function in `scripts/lib/published-bytes.mjs` addresses this by normalizing line endings [scripts/lib/published-bytes.mjs:1-35]().

### The `publishedBytes` Function

```mermaid
graph TD
    A["Input: Buffer body"] --> B{"Check for NUL bytes or absence of CRLF"};
    B -- "Contains NUL or no CRLF" --> C["Return body verbatim"];
    B -- "No NUL and contains CRLF" --> D["Iterate through body"];
    D --> E["Find occurrences of CRLF (\\r\\n)"];
    E -- "CRLF found" --> F["Extract segment before CRLF"];
    F --> G["Append segment and LF (\\n) to parts"];
    G --> H["Advance pointer past CRLF"];
    H --> D;
    E -- "No more CRLF" --> I["Append remaining segment"];
    I --> J["Concatenate parts into single Buffer"];
    J --> K["Output: Normalized Buffer"];
```
**Diagram: `publishedBytes` Function Logic**
Sources:
*   [scripts/lib/published-bytes.mjs:21-35]()

The `publishedBytes` function takes a `Buffer` as input and returns a new `Buffer` with normalized line endings [scripts/lib/published-bytes.mjs:21-35](). It checks if the buffer contains NUL bytes or lacks CRLF `\r\n`, returning the original buffer verbatim if true to prevent binary corruption [scripts/lib/published-bytes.mjs:23-24](). Otherwise, it translates CRLF pairs to LF `\n`, aligning working tree files with git's canonical `text=auto eol=lf` settings [scripts/lib/published-bytes.mjs:25-34]().

Sources:
*   [scripts/lib/published-bytes.mjs:1-35]()

## Ed25519 Signing & Historical Fixtures

Manifests are signed using Ed25519 over a canonical JSON representation of specific signed fields (`version`, `base`, `publishedAt`, `notes`, `files`, `minSupported`) [scripts/fixtures/updater-2.5.9.mjs:79-114](). 

The repository maintains historical upgrade fixtures under `scripts/fixtures/` (`updater-1.3.1.mjs` and `updater-2.5.9.mjs`) to test backward compatibility of the updater logic against older manifest protocols and parsing rules [scripts/fixtures/README.md:1-8]().

Sources:
*   [scripts/fixtures/updater-2.5.9.mjs:79-114]()
*   [scripts/fixtures/README.md:1-8]()

## Engine Payload Tests

Embedded binaries and engine parts (such as `src/engine-parts/win32-x64.000.part`) are verified and materialized via `src/engine-payload.js` and tested through `scripts/engine-payload-test.mjs` [scripts/engine-payload-test.mjs:1-91]().

### Engine Payload Verification Workflow

```mermaid
graph TD
    A["materializeEngine() call"] --> B{"Check hasEnginePayload()"};
    B -- "Missing or invalid parts" --> C["Reject with error (ENOENT/checksum mismatch)"];
    B -- "Valid" --> D["Read gzip compressed parts"];
    D --> E["Verify compressed sha256"];
    E --> F["Decompress to target binary"];
    F --> G["Verify final output sha256"];
    G --> H["Cache and return executable path"];
```
**Diagram: Engine Payload Verification & Materialization**
Sources:
*   [scripts/engine-payload-test.mjs:24-73]()

The engine payload test suite verifies part chunk integrity, gzip decompression bounds, output checksum verification, symlink rejections, and concurrent invocation safety [scripts/engine-payload-test.mjs:24-86]().

Sources:
*   [scripts/engine-payload-test.mjs:1-91]()

---

# Page: Updater & Hot Reload

# Updater & Hot Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-93-upgrade-recovery.md](docs/issue-93-upgrade-recovery.md)
- [docs/plans/2026-10-26-legacy-upgrade-2.7.2.md](docs/plans/2026-10-26-legacy-upgrade-2.7.2.md)
- [docs/releases/v2.7.2.md](docs/releases/v2.7.2.md)
- [docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md](docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md)
- [scripts/build-legacy-payload.mjs](scripts/build-legacy-payload.mjs)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/legacy-upgrade-test.mjs](scripts/legacy-upgrade-test.mjs)
- [scripts/release-e2e.mjs](scripts/release-e2e.mjs)
- [scripts/reload-test.mjs](scripts/reload-test.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [scripts/upgrade-ui-test.mjs](scripts/upgrade-ui-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/reload.js](src/reload.js)
- [src/updater.js](src/updater.js)

</details>



This page details the in-app update mechanism and self-hot-reload infrastructure for the `dsh-our-free-model` plugin. It covers the `src/updater.js` module's check, cryptographic verification, staging, rollback semantics, package manager ownership checks, and immutable commit snapshot resolution [src/updater.js:1-26](); the legacy payload upgrade path for constrained historical readers [docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:1-28](); and the `src/reload.js` self-reload execution graph [src/reload.js:1-26]().

## 1. PluginUpdater & In-App Upgrades (`src/updater.js`)

The `src/updater.js` module provides the core logic for in-app plugin upgrades [src/updater.js:2-3](). It ensures that updates are applied atomically, leaving the installation in either a fully updated state or precisely rolled back to its previous version [src/updater.js:7-16]().

### Update Flow Overview

The update pipeline executes the following transactional phases:
1.  **Download & Staging**: Files are downloaded into a staging directory within the plugin's data directory (`dataDir`), keeping the active package untoucheable [src/updater.js:10-12]().
2.  **Verification**: Downloaded assets are validated against SHA-256 digests declared in the release manifest [src/updater.js:11-12]().
3.  **In-Memory Continuity**: The running process continues executing from its in-memory module graph during file substitution, protecting live inference requests [src/updater.js:13-14]().
4.  **Backup**: The currently installed package is copied to a backup location before any writes occur [src/updater.js:15-16]().
5.  **Atomic Replacement**: Files are written as `<file>.ofm-new` beside their targets and renamed over them to avoid partial writes or truncation during sudden exits [src/updater.js:17-19](). Transient file system lock issues (such as Windows `EPERM` from external file indexers) are retried [src/updater.js:19]().
6.  **Rollback**: If verification or reload fails, the backup package is restored to disk [src/updater.js:15-16]().

The updater strictly restricts operations to plain file copying within the plugin's root and data directories, avoiding symlinks or junctions to respect the host profile trust fence [src/updater.js:20-23]().

Sources:
* `[src/updater.js:2-23]()`

### Manifest Sources, Signatures & Immutable Commit Snapshots

Release manifests are discovered via `DEFAULT_MANIFEST_SOURCES`, prioritizing raw repository files and CDN mirrors (such as jsDelivr) with minute-granularity cache-busting `bustCdnCache` [src/updater.js:59-67, 138-145](). 

To ensure safety across networks where direct GitHub raw endpoints experience high latency or packet loss, the `RAW_PROXY` (`https://gh-proxy.com`) serves as an optional transport layer [src/updater.js:38-57](). Because the snapshot resolver pins requests to immutable full commit SHAs, mirrors remain untrusted by construction; any modified bytes would immediately violate the cryptographic signature check [src/updater.js:46-51]().

**Cryptographic Signature Verification**:
Every manifest must be signed using an Ed25519 private key. The verification uses `PINNED_MANIFEST_PUBLIC_KEY` (SPKI base64) to validate the signature over a canonical, sorted-key JSON representation (`stableStringify` and `signaturePayload`) [src/updater.js:80-135](). This guarantees that verification depends on semantic content rather than raw byte ordering or whitespace layout [src/updater.js:87-98]().

```mermaid
graph TD
    A["DEFAULT_MANIFEST_SOURCES"] --> B["downloadManifest()"]
    B --> C["verifyManifestSignature()"]
    C -->|Invalid Signature| D["Reject Release"]
    C -->|Valid Signature| E["parseManifest()"]
    E -->|Check Limits & Paths| F["stageRelease()"]
    F --> G["verifyStaged()"]
    G --> H["backupPackage()"]
    H --> I["installStaged()"]
    I --> J["verifyInstalled()"]
    J --> K["selfReload()"]
```
**Diagram: Updater Check and Apply Execution Pipeline**

Sources:
* `[src/updater.js:59-135]()`
* `[scripts/updater-test.mjs:19-20]()`

### Package Manager Ownership & Managed Mode Disabling

To prevent conflicts with external package managers (such as `pnpm` or `npm`), the updater inspects whether the installation is managed or relies on hard links [scripts/updater-test.mjs:49-65](). 

The helper functions `packageUsesHardLinks` and `installationIsManaged` detect when package files are linked back into a global package store (e.g., `pnpm` content-addressable storage) [scripts/updater-test.mjs:49-65](). When an installation is managed or package-manager-owned, in-app updates are automatically disabled to prevent breaking store integrity or overriding store links [src/updater.js:316-318]().

Sources:
* `[scripts/updater-test.mjs:49-65]()`
* `[src/updater.js:316-318]()`

---

## 2. Legacy Payload Upgrade Path & Engine Shards

Historical plugin versions (such as `v2.5.9` and earlier) enforce strict parser limits: a maximum of 80 files in the release manifest and 4 MiB per individual file [scripts/updater-test.mjs:90](), [docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:7](). 

When upgrading older installations to newer releases containing large binary assets (such as the Magpie engine executable exceeding 68 MiB), standard bundling would exceed these limits and fail validation [scripts/updater-test.mjs:90](), [docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:7]().

To maintain compatibility with unpatched legacy upgraders, `scripts/build-legacy-payload.mjs` performs specialized compilation:
* **Bundling Source Modules**: Merges scattered runtime scripts (`src/token-saver/`, `src/o2a/`, `src/core/`) into concise single-file bundles under the file budget [scripts/build-legacy-payload.mjs:25-114]().
* **Binary Chunking (Sharding)**: Splits large compressed binaries into multiple parts (`.part` files), each strictly capped under the 4 MiB file threshold [scripts/build-legacy-payload.mjs:116-150]().
* **Zopfli Compression**: Employs advanced zopfli compression when standard gzip output exceeds chunk budgets, ensuring legacy readers can still ingest and reassemble the payload [scripts/build-legacy-payload.mjs:145-150]().
* **Metadata Integrity**: Engine shard metadata (sizes, SHA-256 hashes, uncompressed validation parameters) is fully covered by the signed manifest, ensuring secure local reconstruction inside a versioned cache directory [docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:12]().

Sources:
* `[scripts/build-legacy-payload.mjs:1-150]()`
* `[docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:1-28]()`

---

## 3. Hot Reload & Cache Purging (`src/reload.js`)

The `src/reload.js` module implements `selfReload`, enabling the plugin to re-evaluate its modules from disk without restarting the host application [src/reload.js:1-23]().

### Hot Reload Execution Flow

Because host kernel HMR watchers may be disabled or lack plugin-specific reload bindings, `selfReload` executes a controlled lifecycle sequence [src/reload.js:5-17]():
1. **Concurrency Guard**: `isReloading` checks if a reload operation is already in flight, preventing overlapping swaps [src/reload.js:34-37]().
2. **Fiber Snapshotting**: Current runtime fibers and configurations are snapshotted from the context registry [src/reload.js:141-154]().
3. **Module Cache Purging (`purgeCaches`)**: Package modules are identified via `packageCacheKeys` and removed from both Node.js's ESM `loadCache` and CommonJS `require.cache` [src/reload.js:48-117](). This forces Node to perform a fresh disk read during re-import.
4. **Re-importation**: The entry point (`index.js`) is re-imported through `ctx.loader.import()` [src/reload.js:159]().
5. **Fiber Re-attachment**: Old fibers are disposed, and the newly evaluated module is registered under the identical configuration [src/reload.js:160-161]().
6. **Rollback Safety**: If any step encounters an error, `restoreCaches` puts back the backed-up module cache references and restores prior registrations [src/reload.js:120-128, 162-164]().

```mermaid
graph TD
    A["selfReload(ctx, options)"] --> B{"isReloading()?"}
    B -- Yes --> C["Return Existing Promise"]
    B -- No --> D["Snapshot Runtime Fibers"]
    D --> E["purgeCaches(internal, packageUrl)"]
    E --> F["packageCacheKeys()"]
    F --> G["Remove from ESM loadCache & CJS require.cache"]
    G --> H["Re-import index.js via loader"]
    H -->|Failure| I["restoreCaches() & Report Error"]
    H -->|Success| J["Dispose Old Fibers & Re-register"]
    J --> K["Complete Swap & Clear inFlight"]
```
**Diagram: Self-Reload Execution and Cache Purging Flow**

Sources:
* `[src/reload.js:34-164]()`
* `[scripts/reload-test.mjs:1-20]()`

---
Sources:
* `[src/updater.js:1-318]()`
* `[src/reload.js:1-164]()`
* `[scripts/updater-test.mjs:1-65]()`
* `[scripts/build-legacy-payload.mjs:1-150]()`
* `[docs/superpowers/specs/2026-10-26-legacy-upgrade-2.7.2-design.md:1-28]()`

---

# Page: Announcement Feed Backend

# Announcement Feed Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [feed/announcements.json](feed/announcements.json)
- [package.json](package.json)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/updater.js](src/updater.js)

</details>



This section documents the **Announcement Feed Backend** implemented in `src/feed.js` [src/feed.js:1-501](). This backend is responsible for fetching, validating, caching, and providing announcements published by the repository owner as a centralized JSON feed. It also manages polling, arrival detection of new announcements, and keeps track of acknowledgement states to ensure a consistent user experience.

---

## Purpose and Scope

The announcement feed system enables a zero-infrastructure, pushless publication model for release notes, updates, warnings, and urgent messages. The announcements are authored as a single JSON document in the plugin’s GitHub repository (`feed/announcements.json`) [feed/announcements.json:1-400](). Running instances of the plugin fetch this feed periodically or on demand, parse it, and expose the announcements to the front end and other parts of the system.

Key goals include:

- **Reliability:** If fetching the feed fails, the last cached version remains available [src/feed.js:9-12]().
- **Validation:** The feed is validated as a whole, rejecting partially malformed data [src/feed.js:9-12]().
- **Ordering:** Pins and recency determine the display order [src/feed.js:143-150]().
- **Arrival detection:** Only truly new announcements generate notification events [src/feed.js:15-16]().
- **State management:** The backend does not store user acknowledgement state; this is left to callers [src/feed.js:14-16]().

This page details the internal implementation, data flow, key classes and functions, and integration points within the plugin ecosystem.

Sources: `src/feed.js:1-26`(), `feed/announcements.json:1-10`()

---

## 1. Feed Source Management

The feed is published as `feed/announcements.json` under the repository `Ebony-Vinyl/dsh-our-free-model` [src/feed.js:31-31]().

### Source URLs and Failover

The backend tries multiple URLs in order for resiliency [src/feed.js:46-56]():

1. **GitHub Raw URL (primary):**
   - `https://raw.githubusercontent.com/Ebony-Vinyl/dsh-our-free-model/main/feed/announcements.json` [src/feed.js:47-47]()
2. **jsDelivr CDN fallback:**
   - `https://cdn.jsdelivr.net/gh/Ebony-Vinyl/dsh-our-free-model@main/feed/announcements.json` [src/feed.js:48-48]()
3. **Alternative Proxy fallback:**
   - `https://gh-proxy.com/https://raw.githubusercontent.com/Ebony-Vinyl/dsh-our-free-model/main/feed/announcements.json` [src/feed.js:55-55]()

A cache buster query parameter `ofm=<minute-timestamp>` is appended to the jsDelivr URL on every fetch via `bustCdnCache()` to bypass CDN cache stale data, since otherwise it caches up to 12 hours [src/feed.js:58-68](). This ensures near real-time updates once the owner pushes commits to `main`.

```js
export const DEFAULT_FEED_SOURCES = [
  `https://raw.githubusercontent.com/${REPO}/main/feed/announcements.json`,
  `https://cdn.jsdelivr.net/gh/${REPO}@main/feed/announcements.json`,
  `https://gh-proxy.com/https://raw.githubusercontent.com/${REPO}/main/feed/announcements.json`,
]
```

This list is used by `fetchFeed()` to try each source until one delivers a valid feed [src/feed.js:46-56]() [scripts/feed-test.mjs:106-113](). Network or parsing failures try the next source rather than failing immediately [src/feed.js:9-12]() [scripts/feed-test.mjs:114-118]().

Sources: `src/feed.js:31-68](), `scripts/feed-test.mjs:106-118]()

---

## 2. Feed Fetching and Parsing

### 2.1 Fetching (`fetchFeed`)

The asynchronous function `fetchFeed` accepts:
- A list of feed source URLs (`sources`) [src/feed.js:155-156]().
- Optional configuration, including a fetch implementation override and timeout in milliseconds [src/feed.js:156-156]().

It tries each URL in sequence, validates the entire feed using `parseFeed()`, and returns the successfully parsed feed and its source URL immediately [src/feed.js:83-99]() [scripts/feed-test.mjs:106-110](). If all sources fail, the function throws an error listing all failure reasons [scripts/feed-test.mjs:111-113]().

### 2.2 Parsing (`parseFeed` and `parseItem`)

`parseFeed` validates the raw JSON object for correctness and normalization [src/feed.js:83-99]() [scripts/feed-test.mjs:36-53]():
- Must be an object with an `announcements` array [src/feed.js:84-88]().
- Processes up to `MAX_ITEMS` (100) announcements [src/feed.js:73-73]() [src/feed.js:91-91]().
- Deduplicates by `id` [src/feed.js:89-96]().

For each announcement, it calls `parseItem()` which verifies [src/feed.js:102-135]() [scripts/feed-test.mjs:58-87]():
- `id`: non-empty string ≤ 128 characters [src/feed.js:104-105]().
- `title`: non-empty string truncated at 200 chars [src/feed.js:106-106]().
- `html`: optional string ≤ `MAX_HTML_BYTES` (96 KiB) [src/feed.js:72-72]() [src/feed.js:108-109]().
- `createdAt`: a parseable timestamp [src/feed.js:110-110]() [src/feed.js:137-141]().
- `expiresAt`: optional timestamp in the future [src/feed.js:111-112]().
- `level`: one of `info`, `update`, `warn`, `urgent` (default `info`) [src/feed.js:70-70]() [src/feed.js:113-113]().
- Optional `pinned` boolean [src/feed.js:131-131]().
- Optional `link` object with HTTPS URL and truncated label [src/feed.js:114-118]().

Invalid or expired entries are excluded entirely [src/feed.js:102-135]() [scripts/feed-test.mjs:54-57]().

### 2.3 Sorting

After parsing, `sortItems()` orders announcements [src/feed.js:144-150]() [scripts/feed-test.mjs:41-44]():
1. Pinned announcements appear first [src/feed.js:147-147]().
2. Then sorted by descending `createdAt` (newest first) [src/feed.js:148-148]().
3. Maintains stable ordering for consistent UI [src/feed.js:143-143]().

Title: "Announcement Feed Data Flow and Parsing Process"
```mermaid
flowchart TB
  subgraph "src/feed.js"
    A["fetchFeed(sources)"] -->|success| B["parseFeed(payload, now)"]
    B --> C{"validate items via parseItem()"}
    C --> D["discard invalid/expired rows"]
    D --> E["sortItems(announcements)"]
    E --> F["Return validated feed object"]
    A -->|fail| G["Try next source or throw"]
  end
```

Sources: `src/feed.js:70-150](), `scripts/feed-test.mjs:36-87]()

---

## 3. AnnouncementFeed Class: State, Polling, Caching, Arrival Detection

### 3.1 Overview

The class `AnnouncementFeed` encapsulates polling logic, local caching, and arrival detection [src/feed.js:1-26]() [scripts/feed-test.mjs:17-17]().

### 3.2 Dependencies and Parameters

- `settings`: Callable returning current settings, including optional custom `feedUrl` [scripts/feed-test.mjs:123-123]().
- `cacheFile`: Filesystem path to save/load the last good feed JSON [scripts/feed-test.mjs:124-124]().
- `onArrival`: Callback invoked with newly detected announcements in the last poll [scripts/feed-test.mjs:125-125]().
- `defaultSources`: List of fallback URLs if `feedUrl` is absent [scripts/feed-test.mjs:126-126]().
- `fetchImpl`: Optional fetch implementation override [scripts/feed-test.mjs:126-126]().

### 3.3 Local Cache and Persistent Disk State

- On `.load()`, attempts to read the cached feed copy from `cacheFile` [scripts/feed-test.mjs:128-128]().
- Parses cached JSON and stores known announcement IDs.
- The cache survives network failures to keep serving last good data [src/feed.js:9-12]().

### 3.4 Polling Logic (`poll` method)

- Determines current sources: if `settings().feedUrl` is defined and non-empty, it is tried first; otherwise uses `defaultSources` [scripts/feed-test.mjs:123-126]().
- Calls `fetchFeed` to retrieve the latest feed [scripts/feed-test.mjs:130-130]().
- On success:
  - Saves the new feed to disk.
  - Detects "arrival" announcements by comparing new IDs with previously known IDs [scripts/feed-test.mjs:135-140]().
  - Calls `onArrival` with only newly arrived announcements [scripts/feed-test.mjs:125-125]() [scripts/feed-test.mjs:135-140]().
  - Updates internal known IDs and cache.
- On failure:
  - Leaves existing cache intact [src/feed.js:9-12]().
  - Logs but suppresses exceptions.

The poll is fail-open: network or JSON errors cannot remove existing announcements from view [src/feed.js:9-12]().

### 3.5 Viewing State (`view` method)

Inputs:
- `ackedIds`: List of already acknowledged announcement IDs [scripts/feed-test.mjs:141-145]().

Returns a summary object:
- `items`: All current announcements [scripts/feed-test.mjs:132-132]().
- `unread`: Count of announcements not present in `ackedIds` [scripts/feed-test.mjs:141-145]().

Sources: `src/feed.js:1-26](), `scripts/feed-test.mjs:119-150]()

---

## 4. Data Flow Summary

Title: "AnnouncementFeed Component Integration and Data Flow"
```mermaid
graph TD
  subgraph UserSettings ["Settings Source"]
  S["settings(): { feedUrl? }"]
  end
  subgraph Network ["Remote Feed Sources"]
  N["fetchFeed(sources)"]
  end
  subgraph CacheDisk ["Local Disk Cache"]
  C["cacheFile (JSON persistence)"]
  end
  subgraph AnnouncementFeedClass ["src/feed.js"]
  AF["AnnouncementFeed instance"]
  AF -- "calls" --> N
  AF -- "loads/saves" --> C
  AF -- "invokes" --> onArrival["onArrival(new items)"]
  AF -- "exposes" --> view["view({ ackedIds })"]
  end
  subgraph Application ["UI / Frontend"]
  App["UI / SettingsPage"]
  App -- "calls view() with ackedIds" --> AF
  AF -- "triggers notifications" --> App
  end

  S --> AF
  N --> AF
  C <--> AF
  AF <---> App
```

Sources: `src/feed.js:1-502](), `scripts/feed-test.mjs:119-150]()

---

## 5. Error Handling and Fail-Safe Behavior

- **Source Failures:** `fetchFeed` tries all URLs sequentially before raising an exception [src/feed.js:46-56]() [scripts/feed-test.mjs:106-113]().
- **Malformed Feed:** Entire feed is rejected if invalid; falls back to the next source [src/feed.js:9-12]() [scripts/feed-test.mjs:114-118]().
- **Expired Announcements:** Filtered out and ignored during `parseFeed()` [src/feed.js:111-112]() [scripts/feed-test.mjs:54-57]().
- **Cache Persistence:** Disk cache survives fetch failures and malformed feeds [src/feed.js:9-12]().
- **Notification Deduplication:** New announcements trigger `onArrival` callbacks only once per unique item lifecycle [src/feed.js:15-16]() [scripts/feed-test.mjs:135-140]().

Sources: `src/feed.js:9-24](), `scripts/feed-test.mjs:106-140]()

---

## 6. Supported Announcement Structure

An announcement object has the following normalized structure:

| Field      | Type        | Description                                    | Restrictions                                    |
|------------|-------------|------------------------------------------------|------------------------------------------------|
| `id`       | string      | Unique announcement ID                         | Non-empty, max 128 characters [src/feed.js:104-105]() |
| `title`    | string      | Title text                                    | Non-empty, max 200 characters [src/feed.js:106-106]() |
| `level`    | string      | Severity level                                | One of `"info"`, `"update"`, `"warn"`, `"urgent"`; defaults to `"info"` [src/feed.js:70-70]() [src/feed.js:113-113]() |
| `html`     | string      | HTML-rich content                             | Max 96 KiB size [src/feed.js:72-72]() [src/feed.js:108-109]() |
| `createdAt`| number (ms) | Creation timestamp (epoch ms)                 | Parsed from ISO string [src/feed.js:110-110]() [src/feed.js:137-141]() |
| `expiresAt`| number (ms) | Optional expiration timestamp                  | Must be strictly in future to be included [src/feed.js:111-112]() |
| `pinned`   | boolean     | Optional flag for priority display            | Defaults to false [src/feed.js:131-131]() |
| `link`     | object      | Optional URL with label                        | `url` is http(s) URL; `label` max 100 chars [src/feed.js:114-118]() |

Invalid or incomplete fields cause announcement rejection [src/feed.js:102-135]() [scripts/feed-test.mjs:50-53]().

Sources: `src/feed.js:70-135](), `scripts/feed-test.mjs:50-87]()

---

## 7. Key Functions and APIs

| Function/Method       | Description                              | Location             |
|-----------------------|------------------------------------------|----------------------|
| `fetchFeed(sources, options)` | Fetches and returns parsed announcement feed from provided sources, with failover | `src/feed.js:139-159` (approx) |
| `parseFeed(payload, now)`          | Validates and normalizes raw JSON feed | `src/feed.js:83-99`() |
| `parseItem(row, now)`              | Validates a single announcement item  | `src/feed.js:102-135`() |
| `sortItems(items)`                 | Sorts announcements by `pinned` and `createdAt` | `src/feed.js:144-150`() |
| `AnnouncementFeed` (class)         | Manages poll lifecycle, state, caching | `src/feed.js:1-502`() |

Sources: `src/feed.js:83-159]()

---

## 8. Detailed Class Diagram for AnnouncementFeed

Title: "Class Architecture of src/feed.js"
```mermaid
classDiagram
    class AnnouncementFeed {
      +constructor(deps)
      +load()
      +poll()
      +view(acknowledgedIds)
      -_filterNewItems(feed)
      -_saveCache(feed)
      -_loadCache()
    }
    class FeedItem {
      +id: string
      +title: string
      +level: string
      +html: string
      +createdAt: number
      +expiresAt?: number
      +pinned?: boolean
      +link?: object
    }
    AnnouncementFeed o-- FeedItem : manages

    class fetchFeed {
      +fetchFeed(sources, options)
    }
    AnnouncementFeed "1" --> "1..*" FeedItem : emits arrivals
    AnnouncementFeed --> fetchFeed : calls
```

Sources: `src/feed.js:1-502]()

---

# Summary

The Announcement Feed Backend in `src/feed.js` is a robust, zero-infrastructure mechanism for delivering rich, validated announcements to end users [src/feed.js:1-26](). By fetching a single JSON file from well-known URLs [src/feed.js:46-56](), parsing and filtering it carefully [src/feed.js:83-135](), and managing cached state with arrival detection [scripts/feed-test.mjs:119-140](), it enables seamless in-app upgrade notices, warnings, and updates with minimal operational cost. The system decouples state ownership for acknowledgment, thus preventing loss of user impressions on feed refresh [src/feed.js:14-16](). Its fallback mechanisms and validation rigor ensure announcements are reliable and timely [src/feed.js:9-12]().

---

# Sources

- `src/feed.js:1-502`()
- `feed/announcements.json:1-401`()
- `scripts/feed-test.mjs:1-276`()

---

# Page: Testing, Probes & CI

# Testing, Probes & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sign.yml](.github/workflows/release-sign.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [client.js](client.js)
- [docs/ci-required-checks.md](docs/ci-required-checks.md)
- [index.js](index.js)
- [scripts/refresh-revision.mjs](scripts/refresh-revision.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



This section provides a high-level overview of the testing infrastructure, live probes, and continuous integration (CI) workflows used in the `dsh-our-free-model` codebase [scripts/test-all.mjs:1-14](). It covers how the project ensures code quality, detects upstream availability, and manages its release process.

The codebase employs a comprehensive testing strategy, ranging from offline unit and integration tests to live probes that interact with upstream services, and automated CI workflows that enforce quality gates. This parent page introduces these concepts, with detailed explanations and technical specifics provided in its child pages.

## Test Suite Structure

The project utilizes a robust test harness managed by `scripts/test-all.mjs` [scripts/test-all.mjs:1-14](). This script orchestrates various offline test suites, ensuring that changes do not introduce regressions without requiring network access or consuming free-lane quota [scripts/test-all.mjs:6-9](). It supports different execution modes, such as `contributor` for rapid local development and `release` for pre-release validation [scripts/test-all.mjs:4-34](). The tests cover critical areas of the plugin, including the vault, forward proxy, egress, model catalog, updater, feed, and user interface components.

For details, see [Test Suite Structure](#10.1).

### Test Runner Modes

The `scripts/test-all.mjs` script can be run in different modes:
- `all`: Runs all available test suites [scripts/test-all.mjs:4-29]().
- `contributor`: Focuses on code checks relevant for contributors, excluding release-specific tests like manifest and legacy suites [scripts/test-all.mjs:29-43]().
- `release`: Executes only the tests critical for release readiness, such as manifest and catalog validation [scripts/test-all.mjs:34-35]().

These modes are controlled via the `--mode` command-line argument [scripts/test-all.mjs:20-28]().

### Test Suites Overview

The `test-all.mjs` script defines a comprehensive list of test suites [scripts/test-all.mjs:36-137](), each targeting a specific functional area:

| Test Suite Name | Script File | Description |
|---|---|---|
| `manifest` | `build-manifest.mjs` | Checks the integrity and correctness of the plugin manifest [scripts/test-all.mjs:37-37](). |
| `release` | `release-e2e.mjs` | End-to-end tests for the release process [scripts/test-all.mjs:42-42](). |
| `client-lint` | `client-lint.mjs` | Lints client-side code [scripts/test-all.mjs:46-46](). |
| `heatmap` | `heatmap-test.mjs` | Validates heatmap data generation and display [scripts/test-all.mjs:48-48](). |
| `trust` | `trust-test.mjs` | Tests desktop trust mechanisms [scripts/test-all.mjs:49-49](). |
| `updater` | `updater-test.mjs` | Validates the in-app updater [scripts/test-all.mjs:56-56](). |
| `forward` | `forward-test.mjs` | Tests the OpenAI-compatible forward proxy [scripts/test-all.mjs:60-60](). |
| `egress` | `egress-test.mjs` | Verifies egress proxy functionality [scripts/test-all.mjs:113-113](). |
| `catalog` | `catalog-test.mjs` | Validates the model catalog [scripts/test-all.mjs:135-135](). |
| `vault` | `vault-test.mjs` | Tests vault operations like sealing and unsealing [scripts/test-all.mjs:136-136](). |

#### Diagram: Test Execution Seams
```mermaid
graph TD
    subgraph "Test Harness Entry"
        A["scripts/test-all.mjs"] --> B["Mode Evaluation (all | contributor | release)"];
    end

    subgraph "Offline Suites"
        B --> C["build-manifest.mjs"];
        B --> D["forward-test.mjs"];
        B --> E["catalog-test.mjs"];
        B --> F["vault-test.mjs"];
        B --> G["updater-test.mjs"];
    end

    subgraph "Verification Outputs"
        C --> H["manifest validation"];
        D --> I["forward proxy check"];
        E --> J["catalog verification"];
        F --> K["vault seal/unseal"];
        G --> L["updater flow"];
    end
```
Sources: [scripts/test-all.mjs:1-137]()

For details, see [Test Suite Structure](#10.1).

## Live Probes

Beyond offline tests, the project includes a suite of live probes located in `scripts/probes/*`. These probes interact with upstream services to assess tool calling, budget dialects, effort sampling, truncation behavior, decode window limits, free-lane availability, and matrix generation.

For details, see [Live Probes](#10.2).

## Release Process & CI Workflows

Releases and CI are managed through GitHub Actions workflows (`.github/workflows/test.yml` [.github/workflows/test.yml:1-68]() and `.github/workflows/release-sign.yml` [.github/workflows/release-sign.yml:1-94]()) alongside helper scripts like `scripts/refresh-revision.mjs` [scripts/refresh-revision.mjs:1-55]() and `docs/ci-required-checks.md` [docs/ci-required-checks.md:1-46](). These files enforce rulesets, validate PR requirements, and automatically re-sign manifests upon pushes to `main`.

For details, see [Release Process & CI Workflows](#10.3).

### Diagram: CI Workflow Execution Pipeline
```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        A[".github/workflows/test.yml"] --> B["offline Job"];
        A --> C["release-readiness Job"];
        A --> D["typecheck Job"];
        E[".github/workflows/release-sign.yml"] --> F["sign Job"];
    end

    subgraph "Scripts Invoked"
        B --> G["scripts/test-all.mjs"];
        C --> H["npm run test:release"];
        D --> I["npm run typecheck"];
        F --> J["scripts/build-manifest.mjs"];
        F --> K["scripts/refresh-revision.mjs"];
    end

    G --> L["Offline Test Validation"];
    H --> M["Release Readiness Gate"];
    I --> N["TypeScript Verification"];
    J & K --> O["Manifest Re-signing & Push"];
```
Sources: [.github/workflows/test.yml:1-68](), [.github/workflows/release-sign.yml:1-94](), [docs/ci-required-checks.md:1-46](), [scripts/refresh-revision.mjs:1-55]()

## Design Notes, Plans & Verification Records

The `docs/` directory houses design notes (`docs/issue-*`), specs, and verification evidence detailing recovery mechanisms, heatmap calculations, request diagnostics, and desktop trust models.

For details, see [Design Notes, Plans & Verification Records](#10.4).

---

# Page: Test Suite Structure

# Test Suite Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [index.js](index.js)
- [scripts/aggregate-wiring-test.mjs](scripts/aggregate-wiring-test.mjs)
- [scripts/channel-image-pricing-test.mjs](scripts/channel-image-pricing-test.mjs)
- [scripts/host-selftest.mjs](scripts/host-selftest.mjs)
- [scripts/image-pricing-host-test.mjs](scripts/image-pricing-host-test.mjs)
- [scripts/lib/fake-kernel.mjs](scripts/lib/fake-kernel.mjs)
- [scripts/offline-test.mjs](scripts/offline-test.mjs)
- [scripts/registry-test.mjs](scripts/registry-test.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)
- [src/aggregate.js](src/aggregate.js)
- [src/core.js](src/core.js)
- [src/providers/registry.json](src/providers/registry.json)

</details>



This page details the structure and execution of the test suite for the `dsh-our-free-model` plugin. The test architecture is primarily designed to run offline, ensuring that core functionalities and integrations work as expected without relying on external network resources or consuming free-lane quota. The main entry point for running these checks is `scripts/test-all.mjs` [scripts/test-all.mjs:1-14]().

## Test Runner: `scripts/test-all.mjs`

The `scripts/test-all.mjs` script acts as the central runner for all offline test suites, orchestrating individual test scripts, managing process execution, and aggregating outcomes.

### Usage and Modes

The runner is invoked via Node.js with command-line options controlling execution scope and filters [scripts/test-all.mjs:3-4]():
`node scripts/test-all.mjs [--mode all|contributor|release] [--only <name>]`

*   `--mode`: Specifies the test execution mode (`all`, `contributor`, or `release`) [scripts/test-all.mjs:3-4](). In `contributor` mode, release-specific checks are bypassed [scripts/test-all.mjs:61-62](), whereas `release` mode focuses exclusively on release-gating checks like `manifest`, `release`, and `catalog` [scripts/test-all.mjs:35-35]().
*   `--only <name>`: Filters test suites to run only those matching the provided substring name [scripts/test-all.mjs:21-28]().

### Diagram: Test Suite Execution Flow

```mermaid
graph TD
    A["scripts/test-all.mjs"] --> B["ParseArguments"]
    B --> C["FilterTestSuites"]
    C --> D["ForLoopEachSuite"]
    D --> E["spawn(node, [script])"]
    E --> F["PipeStdoutStderr"]
    E --> G["MonitorTimeout"]
    G -- Timeout --> H["KillChildProcess"]
    E -- Exit --> I["CollectExitCode"]
    I --> D
    D -- Complete --> J["SummarizeResults"]
    J --> K["process.exitCode"]
```
Sources:
* `scripts/test-all.mjs:1-141`

---

## Test Scaffolding: `scripts/lib/fake-kernel.mjs`

The `scripts/lib/fake-kernel.mjs` module provides core scaffolding to simulate the `dsh` kernel environment, enabling offline testing of host-side logic without a real runtime container.

### Key Components

*   `stubUpstream()`: Spins up a local HTTP server simulating upstream AI gateways (such as the Zen Gateway) to handle model listings (`GET /inference/v1/models`) and SSE chat frame streams (`chatFrames`) [scripts/lib/fake-kernel.mjs:37-127]().
*   `fakeContext()`: Constructs a mock Cordis context (`ctx`) enforcing strict service injection boundaries. Attempting to access undeclared services throws an error to catch wiring defects early [scripts/lib/fake-kernel.mjs:129-147]().

### Diagram: Scaffolding Architecture

```mermaid
graph TD
    A["TestScript"] --> B["scripts/lib/fake-kernel.mjs"]
    B --> C["stubUpstream()"]
    C --> D["UpstreamGatewayMock"]
    B --> E["fakeContext()"]
    E --> F["CordisContextMock"]
    F --> G["__captured.adapters"]
    F --> H["__captured.routes"]
```
Sources:
* `scripts/lib/fake-kernel.mjs:1-147`

---

## Per-Area Test Suites

The test suite is partitioned into specialized scripts covering distinct plugin domains:

*   **Vault (`vault-test.mjs`)**: Verifies credential sealing, sharding, and host gating implemented in `src/vault.js` [scripts/test-all.mjs:136-136]().
*   **Forward (`forward-test.mjs`)**: Tests the OpenAI-compatible local forward listener (`src/forward.js`), validating `/v1/models` and `/v1/chat/completions` routing, auth keys, and port shifting [scripts/test-all.mjs:60-60, scripts/offline-test.mjs:121-126]().
*   **Egress (`egress-test.mjs`)**: Pins egress proxy routing and subscription settings managed in `src/egress.js` [scripts/test-all.mjs:113-114]().
*   **Catalog (`catalog-test.mjs`)**: Validates `catalog/dsh-plugin.json` against the DSH Plugin Manifest schema and enforces adapter isolation rules [scripts/catalog-test.mjs:12-67]().
*   **Updater (`updater-test.mjs`)**: Exercises `src/updater.js` checks, SHA256 integrity verification, and managed-distribution overrides [scripts/test-all.mjs:56-56]().
*   **Feed (`feed-test.mjs`)**: Tests announcement polling, validation, caching, and ack states in `src/feed.js` [scripts/test-all.mjs:51-51]().
*   **TUI (`tui-test.mjs`)**: Validates headless operation, ensuring graceful degradation without a web server while retaining `llm` adapter capabilities [scripts/test-all.mjs:134-134, scripts/tui-test.mjs:71-76]().
*   **Sniff (`sniff-test.mjs`)**: Tests response body sniffing and Content-Type agnostic SSE parsing in `src/http.js` [scripts/test-all.mjs:126-126, scripts/sniff-test.mjs:98-101]().
*   **Offline (`offline-test.mjs`)**: Confirms correct cold-start behavior when gateways are unreachable, verifying fallback rosters and managed-mode feature restrictions [scripts/test-all.mjs:60-60, scripts/offline-test.mjs:81-96]().
*   **Sanitize (`sanitize-test.mjs`)**: Tests HTML sanitization rules for announcement feeds and client UI content in `client.js` [scripts/test-all.mjs:50-50, scripts/sanitize-test.mjs:63-90]().
*   **Standalone (`standalone-test.mjs`)**: Validates packages/standalone service CLI endpoints, management APIs, and channels runtimes [scripts/test-all.mjs:90-90]().
*   **Channel Pack (`channel-pack-test.mjs`)**: Tests vendored channel-pack multi-account pooling, adapter rotation, and OpenAI gateway translation [scripts/test-all.mjs:78-86]().
*   **Desktop (`desktop-test.mjs`)**: Exercises Tauri v2 desktop shell packaging, service-host spawning, and update flows [scripts/test-all.mjs:91-93]().

Sources:
* `scripts/test-all.mjs:36-137`
* `scripts/offline-test.mjs:81-96`
* `scripts/catalog-test.mjs:12-67`

---

# Page: Live Probes

# Live Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_render-probe.mjs](scripts/_render-probe.mjs)
- [scripts/auto-checkin-tick-test.mjs](scripts/auto-checkin-tick-test.mjs)
- [scripts/feed-test.mjs](scripts/feed-test.mjs)
- [scripts/freetier-gate-test.mjs](scripts/freetier-gate-test.mjs)
- [scripts/probes/long-think-truncation.mjs](scripts/probes/long-think-truncation.mjs)
- [scripts/sniff-test.mjs](scripts/sniff-test.mjs)
- [scripts/truncation-test.mjs](scripts/truncation-test.mjs)
- [scripts/updater-test.mjs](scripts/updater-test.mjs)
- [src/feed.js](src/feed.js)
- [src/probe.js](src/probe.js)
- [src/updater.js](src/updater.js)
- [vendor/channel-pack/src/account-pool.ts](vendor/channel-pack/src/account-pool.ts)
- [vendor/channel-pack/src/account-probe.ts](vendor/channel-pack/src/account-probe.ts)
- [vendor/channel-pack/src/auto-checkin.ts](vendor/channel-pack/src/auto-checkin.ts)
- [vendor/channel-pack/src/backup.ts](vendor/channel-pack/src/backup.ts)
- [vendor/channel-pack/src/badge-subscription.ts](vendor/channel-pack/src/badge-subscription.ts)
- [vendor/channel-pack/src/channel-pack-store.ts](vendor/channel-pack/src/channel-pack-store.ts)
- [vendor/channel-pack/src/cline-auth.ts](vendor/channel-pack/src/cline-auth.ts)

</details>



This page details the live upstream probes located in `scripts/probes/*` and related harness check scripts like `scripts/_render-probe.mjs`. These scripts interact directly with upstream AI services through the Zen Gateway or test local runtime invariants without network access. They cover tool calling, budget dialects, effort sampling, long-think truncation, decode window analysis, batch delivery, free-lane surveys, availability matrices, stream terminal frames, and frontend render probes.

## Tool Calling

The `scripts/probes/tool-calling.mjs` script investigates the tool-calling mechanics and function-parameter adherence of free-tier models. It simulates an active conversation where a predefined tool (`get_weather`) is injected, sends a prompt requiring the tool, and parses the streamed SSE output to verify if the model emits valid `tool_calls` structures.

The script defines the `get_weather` tool and initializes a test conversation [scripts/probes/tool-calling.mjs:17-19](). It invokes `turn` [scripts/probes/tool-calling.mjs:21-54]() which formats payloads using `applyFingerprintTools` [scripts/probes/tool-calling.mjs:60]() and posts to the gateway endpoint. Upon receiving a `tool_calls` delta, it simulates a second turn passing the tool execution output back to the model [scripts/probes/tool-calling.mjs:63-75]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["WeatherQueryPrompt"] --> B["ToolCallingProbe"]
    end

    subgraph "Code Entity Space"
      B --> C["scripts/probes/tool-calling.mjs"]
      C --> D["applyFingerprintTools()"]
      D --> E["FreeModelAdapter.stream()"]
      E --> F["postStreamed()"]
      F --> G["ZenGatewayEndpoint"]
    end
```

Sources:
* [scripts/probes/tool-calling.mjs:1-76]()

## Budget Dialects

The `scripts/probes/budget-dialects.mjs` script tests how upstream models interpret conflicting budget parameters such as `max_tokens`, `thinking.budget`, `enable_thinking`, and `reasoning.effort`. It runs controlled prompts across multiple parameter combinations to observe token consumption patterns and reasoning output lengths.

The script sends requests via `post` [scripts/probes/budget-dialects.mjs:19-39]() and aggregates results via `measure` [scripts/probes/budget-dialects.mjs:41-51](). It evaluates variants including `max_tokens` [scripts/probes/budget-dialects.mjs:62-63](), `thinking.budget` [scripts/probes/budget-dialects.mjs:64-65](), `enable_thinking` [scripts/probes/budget-dialects.mjs:66](), legacy `thinking_budget` [scripts/probes/budget-dialects.mjs:67](), and `reasoning.effort` [scripts/probes/budget-dialects.mjs:68](), alongside Anthropic `/zen/v1/messages` payloads [scripts/probes/budget-dialects.mjs:71-77]().

Sources:
* [scripts/probes/budget-dialects.mjs:1-77]()

## Effort Sampling and Long-Think Truncation

The `scripts/probes/long-answer.mjs` and `scripts/probes/long-think-truncation.mjs` scripts evaluate model truncation behavior under high computational effort levels. They target issues where long thinking blocks or extensive tool argument generation get cut off mid-JSON by output ceiling limits.

The probes leverage `FreeModelAdapter` [scripts/probes/long-answer.mjs:13-26]() to stream responses using effort configurations derived via `budgetFor` [src/effort.js](). They accumulate text and reasoning tokens, inspecting finish reasons (`stop` vs `length` vs `tool_calls`) to ensure argument truncation is correctly downgraded or recovered [scripts/probes/long-answer.mjs:36-47]().

Sources:
* [scripts/probes/long-answer.mjs:1-59]()
* [src/effort.js]()
* [scripts/probes/long-think-truncation.mjs:1-40]()

## Decode Window

The `scripts/probes/decode-window.mjs` script measures token delivery timing and decode spread across streaming chunks. 

It uses `FreeModelAdapter` [scripts/probes/decode-window.mjs:23-27]() to stream a response while recording timestamps for every `text-delta`, `reasoning-delta`, and `tool-call-delta` [scripts/probes/decode-window.mjs:36-45](). It compares real-time packet intervals against `ttftMs`, `decodeMs`, and `decodeTokens` captured in usage objects [scripts/probes/decode-window.mjs:54]() to detect processing bottlenecks.

Sources:
* [scripts/probes/decode-window.mjs:1-57]()
* [src/adapter.js]()
* [src/catalog.js]()

## Batch Delivery

The `scripts/probes/batch-delivery.mjs` script determines whether the upstream gateway streams responses incrementally or delivers them in large batched payloads. 

Bypassing internal SSE parsers, the probe performs a raw `fetch` call [scripts/probes/batch-delivery.mjs:33-38]() and reads chunks directly from `response.body.getReader()` [scripts/probes/batch-delivery.mjs:43-49](). It logs chunk sizes and inter-arrival timestamps to classify network behavior as real streaming or batch delivery [scripts/probes/batch-delivery.mjs:57-58]().

Sources:
* [scripts/probes/batch-delivery.mjs:1-59]()
* [src/upstream.js]()
* [src/stream.js]()

## Free-Lane Survey

The `scripts/probes/free-lane-survey.mjs` script runs health checks across available free models and API endpoints (`/zen/v1/chat/completions`, `/zen/v1/responses`).

Using helper routines `chat` [scripts/probes/free-lane-survey.mjs:25-43]() and `responses` [scripts/probes/free-lane-survey.mjs:45-64](), it dispatches probe strings (`PROBE-OK`), measures latency, and records error messages or content snippets to report operational status.

Sources:
* [scripts/probes/free-lane-survey.mjs:1-70]()

## Availability Matrix

The `scripts/probes/availability-matrix.mjs` script executes comprehensive matrix probing across all registered free models and transport formats.

The core `probe` function [scripts/probes/availability-matrix.mjs:19-36]() submits structured payloads (`chatBody`, `respBody`, `msgBody`) [scripts/probes/availability-matrix.mjs:38-40]() across endpoint variants like `union-alpha` (messages) and `muse-spark` (responses) [scripts/probes/availability-matrix.mjs:42-50](). Results are persisted to `.probe-results.json` [scripts/probes/availability-matrix.mjs:52]().

Sources:
* [scripts/probes/availability-matrix.mjs:1-52]()

## Stream Terminal Frames

The `scripts/probes/stream-terminal-frames.mjs` script analyzes the trailing frames of streamed responses to verify completion signaling.

Using raw `fetch` requests [scripts/probes/stream-terminal-frames.mjs:30-33](), it decodes chunk lines [scripts/probes/stream-terminal-frames.mjs:40-67]() to check for the presence of `[DONE]` sentinels and `finish_reason` tokens, generating a compliance summary [scripts/probes/stream-terminal-frames.mjs:73-76]().

Sources:
* [scripts/probes/stream-terminal-frames.mjs:1-76]()

## Render Probe

The `scripts/_render-probe.mjs` script provides an offline verification harness for frontend bundles (`client.js`). It mounts settings sections with a stateful stub React runtime to catch rendering exceptions (such as production error #31 where objects are passed where React expects elements).

The script stubs `fetch` routes for `/api/our-free-model/summary`, `/summary`, `/stats`, and `/meta` [scripts/_render-probe.mjs:19-43](), mocks `window` and `document` environments [scripts/_render-probe.mjs:46-62](), implements `stubReact` with `useState` tracking [scripts/_render-probe.mjs:72-98](), and recursively traverses rendered component trees via `visit()` [scripts/_render-probe.mjs:105-124]() to catch thrown UI errors.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["BrowserSettingsPage"] --> B["RenderVerification"]
    end

    subgraph "Code Entity Space"
      B --> C["scripts/_render-probe.mjs"]
      C --> D["globalThis.window"]
      C --> E["stubReact.createElement()"]
      E --> F["visit()"]
      F --> G["client.js ModuleLoader"]
    end
```

Sources:
* [scripts/_render-probe.mjs:1-137]()

---

# Page: Release Process & CI Workflows

# Release Process & CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/release-sign.yml](.github/workflows/release-sign.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/ci-required-checks.md](docs/ci-required-checks.md)
- [docs/contributor-ci-signing.md](docs/contributor-ci-signing.md)
- [docs/issue-120-update-snapshot.md](docs/issue-120-update-snapshot.md)
- [scripts/live-audit.mjs](scripts/live-audit.mjs)
- [scripts/prepare-release.mjs](scripts/prepare-release.mjs)
- [scripts/refresh-revision.mjs](scripts/refresh-revision.mjs)
- [scripts/release-preparation-test.mjs](scripts/release-preparation-test.mjs)

</details>



## Purpose & Scope

This page documents the release lifecycle, signing protocols, continuous integration (CI) workflows, post-publish audit procedures, and distribution integrity mechanisms for the `dsh-our-free-model` codebase. The release system ensures that updates delivered to user applications via in-app updaters are cryptographically verified, perfectly aligned in byte size and SHA-256 digests, and protected against unauthorized code execution during signing.

Sources: [docs/RELEASING.md:1-13](), [docs/contributor-ci-signing.md:1-11]()

---

## Release Pipeline & Publishing Mechanics

Release publishing relies on the `feed/` directory structure and follows a strict "pushing is publishing" model [docs/RELEASING.md:7-7](). 

### Announcements
Announcements are configured in `feed/announcements.json` [docs/RELEASING.md:15-17]() with attributes such as `id`, `title`, `level` (`info`, `update`, `warn`, `urgent`), `pinned`, `expiresAt`, and sanitized `html` [docs/RELEASING.md:19-35](). `urgent` notifications trigger full-screen blocking modals [docs/RELEASING.md:32-32]().

### Manifest Generation & CDN Purging
When preparing a release, the maintainer executes manifest building and signature generation using `scripts/build-manifest.mjs` [docs/RELEASING.md:43-46](). Digests are computed over **LF-normalized bytes** (defined by `.gitattributes` `* text=auto eol=lf`), ensuring that working directory differences (such as Windows CRLF checkouts) do not corrupt verification digests [docs/RELEASING.md:66-69]().

Because CDNs like jsDelivr cache branch references (`@main`), publishing requires purging the entire CDN tree followed by verification [docs/RELEASING.md:51-55](), [docs/RELEASING.md:160-165]() via `scripts/live-audit.mjs` [docs/RELEASING.md:55-55](), [scripts/live-audit.mjs:20-41]().

### Diagram: Release & Publishing Flow

```mermaid
graph TD
    subgraph "Natural Language & Publishing Space"
        A["Maintainer Update"] --> B["Edit feed/announcements.json"]
        B --> C["Run scripts/build-manifest.mjs"]
    end
    subgraph "Code Entity Space"
        C --> D["src/updater.js signManifest()"]
        C --> E["feed/manifest.json & catalog/integrity.json"]
        E --> F["git push origin main"]
        F --> G["jsdelivr CDN Purge API"]
        G --> H["scripts/live-audit.mjs"]
        H --> I["src/updater.js stageRelease()"]
    end
    H -- "OK" --> J["Publish Complete"]
    H -- "FAIL" --> K["Per-path CDN Purge & Retry"]
    K --> H
```
Sources: [docs/RELEASING.md:41-56](), [docs/RELEASING.md:66-69](), [docs/RELEASING.md:160-181](), [scripts/live-audit.mjs:20-41]()

---

## Catalog Records & Revision Conventions

Catalog records (`catalog/dsh-plugin.json` and `catalog/provenance.json`) track the source revision of the most recent commit touching release files [docs/RELEASING.md:90-94](). To avoid circular commit hash dependencies, changes follow a **two-step commit convention** managed by `scripts/refresh-revision.mjs` [scripts/refresh-revision.mjs:1-19](), [docs/RELEASING.md:101-109]():

1. **Content Commit**: Code, package configuration, and integrity manifests are committed together [docs/RELEASING.md:101-105]().
2. **Refresh Commit**: A separate commit executes `node scripts/refresh-revision.mjs` to update `source.revision` and `subject.sourceRevision` fields to point to the content commit hash without altering any published file bytes [scripts/refresh-revision.mjs:40-54](), [docs/RELEASING.md:101-109]().

Sources: [docs/RELEASING.md:90-109](), [scripts/refresh-revision.mjs:1-54]()

---

## Fixed-Commit Update Snapshot (Issue #120)

To eliminate split-state vulnerabilities where manifests and files resolve to different git commits due to CDN caching or branch movement, `src/updater.js` and `src/feed.js` implement **fixed-commit snapshot resolution** [docs/RELEASING.md:111-124]().

Before downloading updates, the upgrader queries GitHub APIs, git `upload-pack` refs, or Atom feeds to resolve the exact 40-character commit SHA [docs/RELEASING.md:111-116](). All file fetches are then anchored to that immutable commit URL (`raw.githubusercontent.com/<repo>/<sha>/...` or `cdn.jsdelivr.net/gh/<repo>@<sha>/...`), ensuring atomic consistency across all 40+ shipped files [docs/RELEASING.md:115-128](), [docs/issue-120-update-snapshot.md:25-28]().

Sources: [docs/RELEASING.md:111-128](), [docs/issue-120-update-snapshot.md:1-38]()

---

## CI Workflows & Required Checks

GitHub Actions workflows govern pull request gates, automated re-signing, and release preparation.

### Workflow Overview Table

| Workflow File | Trigger | Purpose | Key Script / Job |
| --- | --- | --- | --- |
| `.github/workflows/test.yml` | `push`, `pull_request` | Offline checks, release readiness, and typechecking | `scripts/test-all.mjs` [test.yml:1-68]() |
| `.github/workflows/release-sign.yml` | `push` to `main`, dispatch | Automatically re-signs drifted manifests on `main` | `scripts/build-manifest.mjs`, `scripts/refresh-revision.mjs` [.github/workflows/release-sign.yml:1-94]() |
| `.github/workflows/prepare-release.yml` | `workflow_dispatch` | Generates candidate-bound signed patches from trusted main | `scripts/prepare-release.mjs` [prepare-release.yml:1-57]() |

### Required Check Contexts
Repository ruleset requirements enforce strict naming matches for status reporting [docs/ci-required-checks.md:5-13]():
- `test / offline (pull_request)` [test.yml:17-17](), [docs/ci-required-checks.md:7-7]()
- `test / release-readiness (pull_request)` [test.yml:34-34](), [docs/ci-required-checks.md:8-8]()

### Diagram: CI Workflows & Execution Pipeline

```mermaid
graph TD
    subgraph "Natural Language & Ruleset Space"
        A["Pull Request / Push to main"] --> B["GitHub Actions Ruleset 24626699"]
    end
    subgraph "Code Entity Space"
        B --> C[".github/workflows/test.yml"]
        C --> D["job: offline -> scripts/test-all.mjs"]
        C --> E["job: release-readiness -> npm run test:release"]
        C --> F["job: typecheck -> tsc"]
        
        B --> G[".github/workflows/release-sign.yml"]
        G --> H["scripts/build-manifest.mjs --check"]
        H -- "Drift Detected" --> I["Re-sign with RELEASE_MANIFEST_PRIVATE_KEY"]
        I --> J["scripts/refresh-revision.mjs"]
        J --> K["Push updated records to main"]
    end
```
Sources: [test.yml:1-68](), [.github/workflows/release-sign.yml:1-94](), [docs/ci-required-checks.md:1-46]()

---

## Release Script Internals & Security Boundary

### `scripts/prepare-release.mjs`
The release preparation script is designed to run exclusively from trusted `main` branches [docs/contributor-ci-signing.md:17-18](). It **never checks out or executes candidate code** [prepare-release.yml:22-23]():
- Validates commit lineage and ancestor relationship between `base` and `candidate` [scripts/prepare-release.mjs:34-40]().
- Reads files directly from git blob storage using `git show` [scripts/prepare-release.mjs:52-60]().
- Enforces strict size limits (4MB per file) [scripts/prepare-release.mjs:58-58]() and prevents version downgrades [scripts/prepare-release.mjs:67-67]().
- Computes SHA-256 digests over normalized bytes [scripts/prepare-release.mjs:84-87]() and signs manifests via `src/updater.js` `signManifest()` [scripts/prepare-release.mjs:96-96]().
- Outputs `release.patch` and `receipt.json` containing cryptographic bindings without exposing private keys [scripts/prepare-release.mjs:120-140]().

### Contributor CI Signing & Separation
Contributors run `npm run test:contributor` to validate code, protocol recovery, and adapter isolation without holding publishing keys [docs/contributor-ci-signing.md:1-8](). Release signing and cryptographic digest alignment are strictly delegated to maintainer-controlled GitHub Environments (`release-signing`) with required reviewers [docs/contributor-ci-signing.md:43-51]().

Sources: [scripts/prepare-release.mjs:1-173](), [docs/contributor-ci-signing.md:1-123](), [prepare-release.yml:1-57]()

---

# Page: Design Notes, Plans & Verification Records

# Design Notes, Plans & Verification Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/2026-10-20-four-issue-fixes.md](docs/plans/2026-10-20-four-issue-fixes.md)
- [docs/plans/2026-10-20-pr481-upstream-bugfix-scope.md](docs/plans/2026-10-20-pr481-upstream-bugfix-scope.md)
- [docs/releases/v2.5.3.md](docs/releases/v2.5.3.md)
- [docs/releases/v2.5.7.md](docs/releases/v2.5.7.md)
- [docs/releases/v2.7.4.md](docs/releases/v2.7.4.md)
- [docs/superpowers/specs/2026-10-09-standalone-usage-dashboard-design.md](docs/superpowers/specs/2026-10-09-standalone-usage-dashboard-design.md)
- [docs/testing/2026-10-20-four-fixes-native-validation.md](docs/testing/2026-10-20-four-fixes-native-validation.md)
- [docs/verification/2026-10-09-standalone-usage-dashboard.md](docs/verification/2026-10-09-standalone-usage-dashboard.md)
- [docs/verification/2026-10-10-channel-credit-feedback.md](docs/verification/2026-10-10-channel-credit-feedback.md)
- [docs/verification/2026-10-10-model-bulk-controls.md](docs/verification/2026-10-10-model-bulk-controls.md)
- [docs/verification/2026-10-17-issue-audit.md](docs/verification/2026-10-17-issue-audit.md)
- [docs/verification/2026-10-18-v2.5.3.md](docs/verification/2026-10-18-v2.5.3.md)
- [docs/verification/2026-10-31-issue-audit.md](docs/verification/2026-10-31-issue-audit.md)
- [docs/verification/standalone-ui-phase1/channels-desktop.png](docs/verification/standalone-ui-phase1/channels-desktop.png)
- [docs/verification/standalone-ui-phase1/channels-mobile.png](docs/verification/standalone-ui-phase1/channels-mobile.png)
- [docs/verification/standalone-ui-phase1/detail-desktop.png](docs/verification/standalone-ui-phase1/detail-desktop.png)
- [docs/verification/standalone-ui-phase1/detail-mobile.png](docs/verification/standalone-ui-phase1/detail-mobile.png)
- [docs/verification/standalone-ui-phase1/layout.json](docs/verification/standalone-ui-phase1/layout.json)
- [docs/verification/standalone-ui-phase1/long-list.json](docs/verification/standalone-ui-phase1/long-list.json)
- [docs/verification/standalone-ui-phase1/overview-before.png](docs/verification/standalone-ui-phase1/overview-before.png)
- [docs/verification/standalone-ui-phase1/overview-desktop.png](docs/verification/standalone-ui-phase1/overview-desktop.png)
- [docs/verification/standalone-ui-phase1/overview-mobile.png](docs/verification/standalone-ui-phase1/overview-mobile.png)
- [docs/verification/standalone-ui-phase1/performance-before.json](docs/verification/standalone-ui-phase1/performance-before.json)
- [docs/verification/standalone-usage-dashboard/layout.json](docs/verification/standalone-usage-dashboard/layout.json)
- [docs/verification/standalone-usage-dashboard/sizes-before.json](docs/verification/standalone-usage-dashboard/sizes-before.json)
- [docs/verification/standalone-usage-dashboard/sizes.json](docs/verification/standalone-usage-dashboard/sizes.json)
- [docs/verification/standalone-usage-dashboard/usage-filtered.png](docs/verification/standalone-usage-dashboard/usage-filtered.png)
- [docs/verification/standalone-usage-dashboard/usage-fixture-desktop.png](docs/verification/standalone-usage-dashboard/usage-fixture-desktop.png)
- [docs/verification/standalone-usage-dashboard/usage-fixture-mobile.png](docs/verification/standalone-usage-dashboard/usage-fixture-mobile.png)
- [docs/verification/standalone-usage-dashboard/usage-fixture-narrow.png](docs/verification/standalone-usage-dashboard/usage-fixture-narrow.png)
- [docs/verification/standalone-usage-dashboard/usage-history-empty-window.png](docs/verification/standalone-usage-dashboard/usage-history-empty-window.png)
- [docs/verification/standalone-usage-dashboard/usage-live-desktop.png](docs/verification/standalone-usage-dashboard/usage-live-desktop.png)

</details>



## Overview and Documentation Layout

This page consolidates the engineering design notes, functional specifications, implementation plans, release changelogs, and verification records maintained under the `docs/` directory of the `dsh-our-free-model` codebase. It serves as the primary technical reference for historical design decisions, architectural boundaries, bug fix audits, and release verification evidence.

The documentation structure under `docs/` is organized into distinct subdirectories:
- `docs/issue-*`: Detailed technical design and background notes for specific feature implementations and bug fixes (e.g., streaming recovery, heatmap rendering, request diagnostics, desktop trust).
- `docs/plans/`: Implementation plans and work breakdown structures for multi-issue fixes and feature rollouts.
- `docs/superpowers/specs/`: Detailed architectural specifications for standalone services and dashboard revisions.
- `docs/releases/`: Official release changelogs detailing modifications per version.
- `docs/verification/`: Verification records, test logs, audit ledgers, and visual evidence/screenshots for milestone releases and issue audits.

Sources: [docs/verification/2026-10-31-issue-audit.md:1-5]()

## Issue-Specific Design Notes (`docs/issue-*`)

### Issue #12: Bounded Recovery for Truncated Long-Thinking Streams

The bounded recovery mechanism allows the plugin to execute at most one supplementary request when an upstream LLM closes a stream prematurely without a normal termination frame, specifically when only reasoning output has been produced.

- **Trigger Conditions**: Initiated only when a stream reaches EOF without an end frame, non-empty reasoning is present, no text or tool calls were emitted, user cancellation has not occurred, and capacity/checkpoint limits (`131072` characters checkpoint limit) are respected.
- **Implementation**: Managed by `src/recovery.js` [src/recovery.js:1-127](). Functions like `recoverable()`, `canRecover()`, and `recoveryMessages()` [src/recovery.js:21-59]() construct the continuation payload, while `addUsage()` [src/recovery.js:93-100]() and `createBlockTracker()` [src/recovery.js:103-127]() aggregate metrics across physical request segments.
- **Constraints**: Total logical turn timeout defaults to `480` seconds, recovery segment timeout to `180` seconds, and minimum remaining output budget to `512` tokens.

Sources: [docs/issue-12-recovery.md:1-117](), [src/recovery.js:1-127]()

### Issue #30: Heatmap Fixes

The heatmap visualization within the desktop settings interface addresses scaling and date alignment issues.
- **Layout Adjustments**: Replaced implicit auto-width grid tracks with explicit `12px` fixed cells and `justify-content:start` alignment, preventing horizontal stretching in narrow or wide panels.
- **Date Alignment**: Anchored calendar generation to local noon across 17 weeks starting on Sunday, using local `setDate()` arithmetic to correctly handle cross-month, cross-year, and Daylight Saving Time boundaries.
- **Testing**: Regression tests implemented in `scripts/heatmap-test.mjs` [scripts/heatmap-test.mjs:1-99]() validate sparse usage, zero-token days, and timezone correctness.

Sources: [docs/issue-30-heatmap.md:1-38](), [scripts/heatmap-test.mjs:1-99]()

### Issue #34: Request Diagnostics

Request diagnostics record execution lifecycle stages for Chat Completions and Responses POST requests across local forwarding and LAN relay topologies.
- **Lifecycle Stages**: Logged via structured JSON entries prefixed with `our-free-model request:` across stages: `received`, `body_received`, `relay_dispatch`, `relay_connected`, `dispatch`, `first_delta`, `generation_finished`, `finished`, and `aborted`.
- **Data Privacy**: Strictly excludes sensitive data such as request payloads, model prompts, generated content, API keys, and client IP addresses.
- **Implementation**: Integrated into `src/forward.js` [src/forward.js:1-200]() and validated through `scripts/forward-test.mjs`.

Sources: [docs/issue-34-request-diagnostics.md:1-71]()

### Desktop Trust and Vault Gating

Desktop trust mechanisms secure credential sealing and host verification for the co-paid lane (EAC).
- **Vault Architecture**: Implemented in `src/vault.js`, handling seal opening, derivation keys, and host detection (`detectSealedHost`).
- **Trust Fence**: Coordinates with `src/trust.js` to enforce desktop environment integrity checks and prevent unauthorized credential extraction.

Sources: [docs/issue-34-request-diagnostics.md:1-15](), [src/vault.js:1-100]()

### Recovery and Truncation Flow Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Truncated Long-Thinking Stream"] --> B["Bounded Recovery Request"]
        B --> C["Usage Aggregation and Segment Recording"]
    end
    subgraph "Code Entity Space"
        D["recoverable in src/recovery.js"] --> E["recoveryMessages in src/recovery.js"]
        E --> F["addUsage and createBlockTracker in src/recovery.js"]
    end
    A === D
    B === E
    C === F
```
Sources: [src/recovery.js:1-127](), [docs/verification/2026-10-31-issue-audit.md:1-30]()

Sources: [src/recovery.js:1-127](), [docs/verification/2026-10-31-issue-audit.md:1-30]()

## Plans and Architectural Specs (`docs/plans/`, `docs/superpowers/specs/`)

### Four-Issue Fixes Plan (`docs/plans/2026-10-20-four-issue-fixes.md`)
- Defines work packages for synchronizing with upstream main branch improvements, resolving model catalog parsing bugs, correcting stream cancellation boundaries, and stabilizing local UI lifecycle events.
- Establishes test runner requirements (`node scripts/test-all.mjs --mode contributor`) and headless validation mandates.

Sources: [docs/plans/2026-10-20-four-issue-fixes.md:1-34](), [docs/plans/2026-10-20-pr481-upstream-bugfix-scope.md:1-27]()

### Standalone Usage Dashboard Design (`docs/superpowers/specs/2026-10-09-standalone-usage-dashboard-design.md`)
- Specifies the React console usage dashboard architecture, aggregating 6 core metrics (user turns, physical requests, input tokens, output tokens, failed turns, recovered turns).
- Mandates 14-day rolling trend generation with zero-fill handling and unselected/zero state safety without external chart library dependencies.

Sources: [docs/superpowers/specs/2026-10-09-standalone-usage-dashboard-design.md:1-40]()

## Release Changelogs (`docs/releases/`)

### v2.5.3 Emergency Hotfix
- Removed the 60-second progress timeout rule (`progressTimeoutMs`) that prematurely terminated EAC streams during silent reasoning phases or heartbeat intervals.
- Fixed an installer bug where staging updates unnecessarily backed up `packages/desktop/src-tauri/target` compilation caches onto system drives.

Sources: [docs/releases/v2.5.3.md:1-20](), [docs/verification/2026-10-18-v2.5.3.md:1-51]()

### v2.7.4 Full Issue Audit Release
- Consolidated 19 community pull requests and 8 internal bug fixes.
- Addressed streaming `tool_calls` index continuity (#621), responses sequence numbers (#548), ZCode / Trae cache utilization (#701/#213), Gemini empty enum filtering (#251), and Windows port conflict fallback handling (`src/magpie-engine.js`, #688).

Sources: [docs/releases/v2.7.4.md:1-60](), [docs/verification/2026-10-31-issue-audit.md:1-78]()

## Verification Evidence and Records (`docs/verification/`)

### 2026-10-31 Full Issue Audit
- Comprehensive audit of all repository issues against baseline `5fcb5fa` (v2.7.3).
- Implemented 8 internal patches including `src/magpie-policy.js` third-party content desensitization, `src/magpie-engine.js` port lease distinction (`EACCES` vs `EADDRINUSE`), `src/gemini.js` empty enum stripping, and `src/open-external.js` runtime execution resolution.
- Test suites execution: `npm run typecheck` passing; `npm test` verifying 104/109 core test suites.

Sources: [docs/verification/2026-10-31-issue-audit.md:1-78]()

### Channel Credit Feedback & Model Bulk Controls (#178, #182)
- Fixed channel credit retrieval across TRAE, Cline, Raccoon, ZCode, and Gemini adapters (`docs/verification/2026-10-10-channel-credit-feedback.md`).
- Added batch toggle actions (`model.setAllDisabled`) for channel model rosters within the shared `ChannelCard` component (`docs/verification/2026-10-10-model-bulk-controls.md`).

Sources: [docs/verification/2026-10-10-channel-credit-feedback.md:1-84](), [docs/verification/2026-10-10-model-bulk-controls.md:1-62]()

### Request Diagnostics Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HTTP Request Arrival"] --> B["Body Read and JSON Parse"]
        B --> C["Local Forwarding & Stream Delta Tracking"]
    end
    subgraph "Code Entity Space"
        D["startForwardServer in src/forward.js"] --> E["body_received Stage in src/forward.js"]
        E --> F["first_delta and createBlockTracker in src/recovery.js"]
    end
    A === D
    B === E
    C === F
```
Sources: [src/forward.js:1-200](), [src/recovery.js:103-127]()

Sources: [src/forward.js:1-200](), [src/recovery.js:103-127]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [docs/issue-12-recovery.md](docs/issue-12-recovery.md)
- [feed/announcements.json](feed/announcements.json)
- [feed/manifest.json](feed/manifest.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/standalone/channels/business.mjs](packages/standalone/channels/business.mjs)
- [scripts/channel-credits-rpc-test.mjs](scripts/channel-credits-rpc-test.mjs)
- [scripts/channel-pack-test.mjs](scripts/channel-pack-test.mjs)
- [scripts/qoder-effort-order-test.mjs](scripts/qoder-effort-order-test.mjs)
- [scripts/recovery-test.mjs](scripts/recovery-test.mjs)
- [src/adapter.js](src/adapter.js)
- [src/recovery.js](src/recovery.js)
- [src/stream.js](src/stream.js)
- [vendor/channel-pack/pack.js](vendor/channel-pack/pack.js)
- [vendor/channel-pack/src/channel-pack-rpc.ts](vendor/channel-pack/src/channel-pack-rpc.ts)
- [vendor/channel-pack/src/index.ts](vendor/channel-pack/src/index.ts)
- [vendor/channel-pack/src/openai-gateway/stream.ts](vendor/channel-pack/src/openai-gateway/stream.ts)
- [vendor/channel-pack/src/qoder-adapter.ts](vendor/channel-pack/src/qoder-adapter.ts)

</details>



This page provides definitions for codebase-specific terms used within the `dsh-our-free-model` plugin repository (`https://github.com/Ebony-Vinyl/dsh-our-free-model`). Each definition includes an explanation of its purpose, technical implementation details, code pointers, and sources.

---

## dsh

`dsh` (DeepSeek Harness) is the host application platform for this plugin, designed to integrate and manage various LLM adapters and extension modules. The `dsh-our-free-model` plugin extends `dsh` by registering as a host plugin through its manifest configuration and host entry point [catalog/dsh-plugin.json:1-24]().

Sources:
* [catalog/dsh-plugin.json:1-24]()
* [README.md:21-27]()

## OFM

OFM stands for "Our Free Model" (`dsh-our-free-model`), the self-contained plugin and standalone product suite providing keyless access to frontier LLMs through free lanes, Kilo, EAC co-paid lanes, channel-pack accounts, and 76 aggregate providers [README.md:1-76]().

Sources:
* [README.md:1-76]()
* [package.json:1-6]()

## LlmAdapter

`LlmAdapter` is a duck-typed contract within the `dsh` harness that defines how plugins interact with LLMs. The plugin implements this interface via the `FreeModelAdapter` class in `src/adapter.js`, which handles model listing, request resolution, payload preparation, and streaming [src/adapter.js:94-110]().

Sources:
* [src/adapter.js:94-110]()

## Zen Gateway

The Zen Gateway, hosted at `https://opencode.ai`, is the primary upstream source for the anonymous free lane models provided by the plugin [README.md:41](). It acts as a direct proxy to frontier LLMs without requiring third-party relays.

Sources:
* [README.md:41]()

## free lane

The free lane refers to the keyless anonymous access tier routed through the Zen Gateway, subject to upstream usage thresholds and quota breakers handled locally by `src/kilo.js` and `src/http.js` [README.md:75]().

Sources:
* [README.md:75]()
* [src/kilo.js:1-30]()

## Kilo channel

The Kilo channel is a built-in free model pool powered by Kilo AI's public gateway (`https://kilo.ai`), providing keyless access to models decorated with Kilo badges and uniform reasoning parameters [README.md:66]().

Sources:
* [README.md:66]()
* [src/kilo.js:1-50]()

## EAC co-paid lane

The EAC (Ebony-Vinyl Access Channel) co-paid lane is a secure, credential-sealed channel exclusively available in approved desktop environments (such as DeepSeek Harness desktop or DSHEAC AIO) [README.md:51](). It unlocks models prefixed with `EAC` backed by server-side GitHub authorization [README.md:51]().

Sources:
* [README.md:51]()
* [src/eac.js:1-40]()

## seal/shard

A "seal" represents an encrypted payload containing sensitive credentials or endpoint metadata for the EAC co-paid lane. "Shards" are cryptographic key components used during the decryption process managed by `src/vault.js` [scripts/vault-test.mjs:49-65]().

Sources:
* [scripts/vault-test.mjs:49-65]()
* [src/vault.js:1-50]()

## detectSealedHost

`detectSealedHost` is a validation function inside `src/vault.js` that inspects environment variables, executable paths, and host profiles to determine if the running instance is an authorized desktop shell capable of unlocking the EAC co-paid lane [scripts/vault-test.mjs:66-83]().

Sources:
* [scripts/vault-test.mjs:66-83]()
* [src/vault.js:10-45]()

## StreamChunk

`StreamChunk` is the flat, indexed block data structure defined by the `dsh` harness for streaming LLM responses, where blocks start with `block-start`, receive content deltas, and close with `block-end` [src/stream.js:1-15]().

Sources:
* [src/stream.js:1-15]()

## DSML

DSML (DeepSeek Markup Language) refers to internal control markup tokens (`<｜DSML｜…>`) occasionally leaked by upstream models into text streams [src/stream.js:22-27](). The `src/stream.js` module scrubs these fragments to ensure clean user-facing outputs [src/stream.js:34-57]().

Sources:
* [src/stream.js:22-27]()
* [src/stream.js:34-57]()

## wire formats

Wire formats describe the underlying protocol shapes (such as OpenAI chat completions, Anthropic messages, or flat response structures) translated and normalized by `src/upstream.js`, `src/anthropic.js`, and `src/stream.js` [src/upstream.js:1-30]() [src/stream.js:1-10]().

Sources:
* [src/upstream.js:1-30]()
* [src/stream.js:1-10]()

## egress outlet

An egress outlet represents the network interface, proxy configuration, or mihomo subscription route through which outbound HTTP requests are dispatched to upstream gateways [README.md:71]() [src/egress.js:1-30]().

Sources:
* [README.md:71]()
* [src/egress.js:1-30]()

## forward port

The forward port is a local OpenAI-compatible HTTP server started by `src/forward.js` that exposes all model lanes to external local tools via standard endpoints like `/v1/chat/completions` and `/v1/models` [README.md:50,163-167]() [src/forward.js:1-50]().

Sources:
* [README.md:50,163-167]()
* [src/forward.js:1-50]()

## LAN key

A LAN key is an automatically generated API token associated with the local forward port, allowing trusted local network clients to authenticate against the plugin's forward server [README.md:161]() [src/forward.js:20-60]().

Sources:
* [README.md:161]()
* [src/forward.js:20-60]()

## region-limited

Region-limited refers to models that are declared in upstream rosters but blocked by geographical egress filters [README.md:60]() [src/http.js:67-69](). These models are automatically isolated into a separate group by `src/probe.js` and `src/adapter.js` [src/adapter.js:78-85]().

Sources:
* [README.md:60]()
* [src/http.js:67-69]()
* [src/adapter.js:78-85]()

## thinking intensity

Thinking intensity controls the reasoning token budget allocated for capable models (either via direct level menus or budget ladders implemented in `src/effort.js`) [README.md:47,63]() [src/effort.js:1-35]().

Sources:
* [README.md:47,63]()
* [src/effort.js:1-35]()

## RTK / token savers

RTK (Response Token Kompactor) and token savers apply pre-flight payload compaction (such as stripping redundant `git diff`, logs, or grep output) to minimize token consumption before requests hit upstream APIs [README.md:68]() [src/token-saver.js:1-40]().

Sources:
* [README.md:68]()
* [src/token-saver.js:1-40]()

## combo chain

A combo chain (`combo:<name>`) aggregates multiple model lanes into a fallback or round-robin routing sequence managed by `src/combos.js`, automatically advancing to secondary models upon pre-commit failures [README.md:69]() [src/combos.js:1-40]().

Sources:
* [README.md:69]()
* [src/combos.js:1-40]()

## AccountPool

`AccountPool` manages multi-account channel-pack sessions, credential references, automatic check-ins, and RPC dispatch across ten integrated provider adapters [README.md:72]() [vendor/channel-pack/pack.js:1-50]().

Sources:
* [README.md:72]()
* [vendor/channel-pack/pack.js:1-50]()

## credential ref

A credential ref is a string identifier (e.g., `OPENCODE_ACCOUNT_EXISTING`) used by the host credential store to securely look up secrets without exposing plaintext credentials to client UI scopes [scripts/channel-pack-test.mjs:88-96]().

Sources:
* [scripts/channel-pack-test.mjs:88-96]()

## token ledger

The token ledger records cumulative consumption statistics, token heatmaps, speed metrics, and per-model usage records stored locally via `src/store.js` [README.md:63]() [src/store.js:1-30]().

Sources:
* [README.md:63]()
* [src/store.js:1-30]()

## magpie engine

The magpie engine refers to the embedded binary execution supervisor and policy gater (`src/magpie-engine.js` and `vendor/magpie/engine.json`) that powers advanced workspace interactions and TUI tool flows [README.md:74]() [src/magpie-engine.js:1-30]().

Sources:
* [README.md:74]()
* [src/magpie-engine.js:1-30]()

## manifest / integrity

The manifest (`catalog/dsh-plugin.json`) describes plugin metadata for the host [catalog/dsh-plugin.json:1-24](), while integrity records (`catalog/integrity.json` and `feed/manifest.json`) enforce SHA-256 digest validation over LF-normalized file contents [catalog/provenance.json:34-39]().

Sources:
* [catalog/dsh-plugin.json:1-24]()
* [catalog/provenance.json:34-39]()
* [catalog/integrity.json:1-15]()

## managed distribution

Managed distribution is a configuration mode (`distribution=managed`) that disables self-updating loops, announcement polling, and hot reloading when the plugin is managed by an outer host bundle [catalog/dsh-plugin.json:18-20]() [catalog/provenance.json:29-33]().

Sources:
* [catalog/dsh-plugin.json:18-20]()
* [catalog/provenance.json:29-33]()

## ModuleLoader

`ModuleLoader` is the host client runtime subsystem responsible for registering, loading, and mounting browser-side UI components and page bundles [client.js:1-20]().

Sources:
* [client.js:1-20]()

## probes

Probes are automated test routines located in `src/probe.js` and `scripts/probes/` that evaluate live upstream model availability, tool compatibility, token budgets, and egress connectivity [README.md:75]() [src/probe.js:1-30]().

Sources:
* [README.md:75]()
* [src/probe.js:1-30]()

## trust fence

The trust fence (`src/trust.js`) implements security checks and authorization barriers that enforce connection policies and restrict unauthorized endpoint invocations across plugin routes [README.md:71]() [src/trust.js:1-25]().

Sources:
* [README.md:71]()
* [src/trust.js:1-25]()

---

### Terminology Mapping Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["FreeLane"] --> T2["ZenGateway"]
        T3["CoPaidLane"] --> T4["SealedVault"]
        T5["ForwardPort"] --> T6["LocalClient"]
    end
    subgraph "CodeEntitySpace"
        T2 --> E1["src/kilo.js"]
        T4 --> E2["src/vault.js"]
        T6 --> E3["src/forward.js"]
        E4["src/adapter.js"] --> E5["FreeModelAdapter"]
    end
    T1 -.-> E4
```
Sources:
* [src/kilo.js:1-30]()
* [src/vault.js:1-50]()
* [src/forward.js:1-50]()
* [src/adapter.js:94-110]()