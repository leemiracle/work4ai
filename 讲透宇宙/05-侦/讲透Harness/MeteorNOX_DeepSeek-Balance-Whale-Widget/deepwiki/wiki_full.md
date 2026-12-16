# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/DSH2.png](assets/DSH2.png)
- [package.json](package.json)

</details>



`dsh-whale-widget` is a standard DSH (DeepSeek Harness) bundle plugin that injects a floating, interactive whale widget into the DSH Web interface [README.md:1-6](), [package.json:29-33](). It delivers real-time balance monitoring, daily expenditure accounting using precise fixed-point math, per-turn cost evaluation from model token usage, peak and off-peak pricing support [README.md:24-32](), and a modular bubble system with custom click sequences and weighted random sampling [README.md:42-55]().

Sources: [package.json:1-35](), [README.md:1-6]()

## System Architecture & Component Map

The codebase is structured around a server-side host plugin that interfaces with the DSH environment, a backend accounting kernel handling precise financial ledgers, a client-side browser runtime managing widget interactions and DOM state, and static resource assets.

Title: Component Architecture Map
```mermaid
graph TD
    subgraph "Host and Integration"
        MF["Manifest (\"package.json\")"] --> HP["HostPlugin (\"lib/index.js\")"]
        PT["Patch (\"cordis.patch.yml\")"] --> HP
    end

    subgraph "Core Logic & Runtime"
        HP --> AK["AccountingKernel (\"lib/accounting.mjs\")"]
        HP --> BW["BrowserWidget (\"assets/whale-widget.js\")"]
    end
```

Sources: [package.json:1-35](), [README.md:103-109]()

## Child Pages & Detailed Guides

This parent page provides a high-level overview of the `dsh-whale-widget` architecture. For specific implementation mechanics and operational procedures, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Instructions for installing the plugin into DSH environments, understanding `$DSH_HOME` state file structures, handling API key credentials via DSH credential services, and modifying configuration properties in `size.json` and `usage-settings.json`.
- **[Plugin Packaging & Cordis Integration](#1.2)** — Technical breakdown of `package.json` manifest properties, ECMAScript module organization, asset bundling rules, and the `cordis.patch.yml` hook mechanism utilized by DSH bundles.

Sources: [package.json:1-35](), [README.md:10-18]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This section covers the end-to-end installation procedure for integrating the `dsh-whale-widget` into the DeepSeek Harness (DSH) environment. It details the runtime prerequisites, CLI installation commands, management of state files within `DSH_HOME/.dsh`, credential handling via DSH's secure secret store, and configuration options stored in `size.json` and `usage-settings.json`.

Sources: [package.json:1-35](), [README.md:1-109]()

---

## Plugin Installation & Cordis Mounting

The widget is packaged as a standard DeepSeek Harness (DSH) bundle plugin and is distributed via npm or GitHub [README.md:5](), [README.md:13](). DSH uses Cordis patch mechanisms to mount plugins into the web profile runtime environment.

To install the stable release from npm into the DSH web profile, execute the DSH CLI plugin management command [README.md:13]():

```bash
dsh plugin --profile web add dsh-whale-widget
```

Alternatively, users can install directly from the GitHub repository (`github:MeteorNOX/DeepSeek-Balance-Whale-Widget`), though this tracks the `main` branch HEAD rather than immutable published tags [README.md:13](). 

> [!WARNING]
> Both installation methods (`npm` package name vs `github:` specifier) are mutually exclusive. Mixing them causes packaging collisions. If transitioning from a GitHub installation to the npm release, first remove the existing plugin instance using `dsh plugin --profile web remove dsh-whale-widget` [README.md:18]().

The installation payload is declared in `package.json` under the `dsh.bundle.patch` field, pointing directly to the Cordis patch configuration file (`cordis.patch.yml`) [package.json:29-33]().

```mermaid
graph TD
    subcode["Natural Language Space"]
        UserCLI["DSH CLI Add Command"] --> DSHRuntime["DSH Web Profile Runtime"]
    end
    subcode2["Code Entity Space"]
        PkgJson["package.json"] -->|dsh.bundle.patch| CordisPatch["cordis.patch.yml"]
        CordisPatch --> HostIndex["lib/index.js"]
    end
    UserCLI ==> PkgJson
    DSHRuntime ==> CordisPatch
    
    classDef default stroke:#333,fill:#fff;
```

*Figure 1.1.1: Installation and Bundle Mounting Data Flow.*

Sources: [package.json:29-33](), [README.md:13-18]()

---

## State Files & `DSH_HOME` Layout

The plugin maintains persistent ledger data, usage history, rolling archives, and local indexing caches within the DSH state directory (`DSH_HOME/.dsh`) [README.md:28](), [README.md:98](). 

State files managed by the widget runtime include:
- **Ledger & Archives**: Daily usage summaries, per-turn transaction history retained for up to 90 days (or 20,000 records), and historical archives stored in `.dshw-usage-archive.json` (retained up to 365 days) [README.md:28]().
- **Codex Local Cache**: Incremental state and file offsets for local JSONL session logs stored in `.dshw-codex.json` [README.md:98]().

```mermaid
graph TD
    subcode["Natural Language Space"]
        StateMgr["State Management Engine"] --> FileIO["Atomic File System Writes"]
    end
    subcode2["Code Entity Space"]
        DSHHome["DSH_HOME/.dsh"] --> ArchiveFile[".dshw-usage-archive.json"]
        DSHHome --> CodexCache[".dshw-codex.json"]
        HostPlugin["lib/index.js"] -->|State Read/Write| DSHHome
    end
    StateMgr ==> DSHHome
    FileIO ==> ArchiveFile
    
    classDef default stroke:#333,fill:#fff;
```

*Figure 1.1.2: State File Hierarchy and Persistence Flow.*

Sources: [README.md:28](), [README.md:98]()

---

## API Key Credentials Management

The widget interacts with DeepSeek API endpoints and third-party provider gateways [README.md:73](). To preserve security and prevent credential leakage, API keys are never stored in plaintext configuration files. 

Instead:
- Sensitive secrets are written directly into DSH's official credential service [README.md:79]().
- Configuration files store only the reference key name (e.g., `OPENROUTER_API_KEY`) [README.md:79]().
- Deleting a configured model via the widget interface automatically purges the associated quota module and credential mappings [README.md:79]().

Sources: [README.md:73-79]()

---

## Configuration Options (`size.json` & `usage-settings.json`)

Widget layout geometry, scaling factors, display preferences, and consumption alert thresholds are persisted via modular JSON configuration maps:
- **`size.json`**: Governs UI scaling, floating widget dimensions, snapping preferences, horizontal mirroring behavior, and menu visibility states.
- **`usage-settings.json`**: Defines alert triggers for balance warnings, daily budget limits, auto-closing intervals for consumption popups, and custom bubble sequence configurations.

These settings are synchronized dynamically through the host plugin's HTTP routing endpoints exposed under `/dsh-whale/*`.

Sources: [README.md:35-61]()

---

# Page: Plugin Packaging & Cordis Integration

# Plugin Packaging & Cordis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cordis.patch.yml](cordis.patch.yml)
- [package.json](package.json)

</details>



## Purpose and Scope
This page details the packaging structure, manifest configurations, and dependency mounting mechanisms for the `dsh-whale-widget` plugin. It covers the `package.json` manifest fields, ES Module (ESM) layout, file bundling rules, and how the Cordis plugin system uses `cordis.patch.yml` to inject the widget into the DeepSeek Harness (DSH) runtime environment.

Sources: [package.json:1-35](), [cordis.patch.yml:1-15]()

---

## 1. Package Manifest (`package.json`)
The `package.json` file serves as the distribution and runtime manifest for the plugin. It identifies the package, specifies its entry point, defines file inclusion boundaries for publishing, and exposes custom hooks for the DSH plugin loader.

Key manifest properties include:
- `name` and `version`: Identifies the package as `dsh-whale-widget` with semantic versioning `0.3.9` [package.json:2-3]().
- `type`: Set to `"module"`, forcing Node.js to treat all `.js` files in the package as ES Modules [package.json:12]().
- `main`: Points to the server-side host plugin entry point at `lib/index.js` [package.json:13]().
- `files`: Explicitly declares the directory whitelist included when packing or installing the plugin: `lib`, `assets`, `cordis.patch.yml`, `README.md`, and `PROVENANCE.md` [package.json:14-20]().
- `dsh.bundle.patch`: A custom configuration block pointing the DSH harness to the plugin's patch file `./cordis.patch.yml` [package.json:29-33]().

```mermaid
graph TD
  title["Package Structure & Code Entity Mapping"]
  Pkg["package.json"] -->|defines| Main["lib/index.js"]
  Pkg -->|specifies| Files["files: lib, assets, cordis.patch.yml"]
  Pkg -->|configures| DshBundle["dsh.bundle.patch"]
  DshBundle -->|points to| Patch["cordis.patch.yml"]
  Patch -->|inserts node| WidgetId["dsh-whale-widget"]
```
Sources: [package.json:1-35]()

---

## 2. ESM Module Layout and File Bundle
The package adopts a strict ES Module structure. The source tree is divided into two primary directories specified in the `files` array:
- `lib/`: Contains server-side Node.js logic, including the host plugin entry point (`lib/index.js`) and the fixed-point accounting ledger library (`lib/accounting.mjs`).
- `assets/`: Contains browser-side static resources, specifically the frontend widget bundle (`assets/whale-widget.js`) along with audio sets, avatar graphics, and CSS styles.

When installed via DSH, the entire bundle is resolved relative to the package root, allowing the DSH server to mount static route handlers directly against the `assets/` directory and execute the initialization routine exported by `lib/index.js`.

Sources: [package.json:14-20]()

---

## 3. Cordis Integration & Patch Mechanism (`cordis.patch.yml`)
DSH utilizes Cordis as its architectural container framework for dependency injection and lifecycle management. Plugins integrate into DSH profiles via declarative patch files. 

The `cordis.patch.yml` file defines the mounting instructions for the widget within the DSH Web profile configuration tree [cordis.patch.yml:1-15]():

```yaml
- insert:
    - id: dsh-whale-widget
      name: dsh-whale-widget
```

When an administrator runs the DSH plugin installation command (`dsh plugin --profile web add dsh-whale-widget`), the DSH plugin manager parses `package.json` to find the `dsh.bundle.patch` pointer, reads `cordis.patch.yml`, and inserts the `dsh-whale-widget` node into the target profile's configuration tree [package.json:29-33](), [cordis.patch.yml:7-15]().

```mermaid
graph TD
  title["Cordis Profile Patch Integration Mechanism"]
  Cli["dsh plugin --profile web add"] -->|reads| PatchFile["cordis.patch.yml"]
  PatchFile -->|parses insert op| InsertNode["id: dsh-whale-widget"]
  InsertNode -->|modifies tree| ProfileTree["DSH Web Profile Config Tree"]
  ProfileTree -->|loads module| IndexJs["lib/index.js (apply ctx)"]
```
Sources: [package.json:29-33](), [cordis.patch.yml:1-15]()

---

# Page: Host Plugin (lib/index.js)

# Host Plugin (lib/index.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/index.js](lib/index.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



The host-side plugin (`lib/index.js`) serves as the server-side orchestrator for the DeepSeek Balance Whale Widget within the DeepSeek Harness (DSH) environment [whale-widget-prompt.md:24-27](). Operating inside the main DSH process with full Node.js privileges [whale-widget-prompt.md:31](), the plugin initializes dependency injection via Cordis [whale-widget-prompt.md:24](), registers HTTP API routes [whale-widget-prompt.md:36](), intercepts index HTML responses for script injection [whale-widget-prompt.md:48](), subscribes to session event streams [whale-widget-prompt.md:77](), and ensures HMR-safe resource cleanup [whale-widget-prompt.md:32]().

```mermaid
graph TD
    sub-topic-host["Host Plugin lib/index.js"]
    sub-topic-host -->|"apply(ctx)"| cordis-core["Cordis Lifecycle ctx.effect"]
    cordis-core -->|"webServer"| route-reg["Route Registration /dsh-whale/*"]
    cordis-core -->|"tapIndex"| html-inj["HTML Injection widget.js"]
    cordis-core -->|"session/event"| event-sub["Event Subscription turn/end"]
    
    route-reg --> child-api["HTTP API Routes (#2.1)"]
    event-sub --> child-session["Session & Turn Cost (#2.2)"]
    route-reg --> child-prov["Providers & Balance (#2.3)"]
    route-reg --> child-sec["Persistence & Security (#2.4)"]

    style sub-topic-host fill:none,stroke:#000,stroke-width:2px
    style cordis-core fill:none,stroke:#000,stroke-width:1px
```
*Sources: [lib/index.js:1-23](), [whale-widget-prompt.md:24-33]()*

---

## 2.1. HTTP API: `/dsh-whale/*` Routes

The host plugin mounts a suite of endpoints under the `/dsh-whale/` namespace to feed real-time state, static assets, and configuration parameters to the frontend browser runtime [whale-widget-prompt.md:36](). These routes handle everything from binary assets like cutout images and audio clips to JSON-based balance summaries, size preferences, and API model registries [whale-widget-prompt.md:38-47](). 

For comprehensive details on method signatures, payload structures, and error codes for endpoints such as `balance.json`, `size.json`, `usage-records.json`, and `widget.js`, see [HTTP API: /dsh-whale/* Routes](#2.1).

*Sources: [lib/index.js:1-10](), [whale-widget-prompt.md:36-49]()*

---

## 2.2. Session Event Tracking & Turn Cost

By tapping into the global DSH session event stream via `ctx.on('session/event', ...)` [whale-widget-prompt.md:77](), the host plugin intercepts streaming assistant outputs to compute exact per-turn token consumption [whale-widget-prompt.md:78](). It aggregates prompt, cache-hit, output, and reasoning tokens across multi-step turns and applies peak/off-peak pricing models to calculate exact monetary costs upon receiving `turn/end` events [whale-widget-prompt.md:78-80](). 

For details on event listeners, `turnAggs` aggregation logic, and pop-up data generation (`last-turn.json`), see [Session Event Tracking & Turn Cost](#2.2).

*Sources: [lib/index.js:7-10](), [whale-widget-prompt.md:77-84]()*

---

## 2.3. Providers, Pricing & Balance Fetching

The plugin manages communication with DeepSeek's official balance infrastructure alongside a modular multi-vendor API registry [lib/index.js:71-77]() stored in `$DSH_HOME/.dshw-api.json` [lib/index.js:73](). It implements robust fetch retries, time-of-day peak/off-peak pricing schedules [whale-widget-prompt.md:69-72](), automated model probing [lib/index.js:117](), and local Codex JSONL session scanning fallback mechanisms.

For details on pricing tables, vendor templates, and balance polling pipelines, see [Providers, Pricing & Balance Fetching](#2.3).

*Sources: [lib/index.js:71-140](), [whale-widget-prompt.md:66-74]()*

---

## 2.4. Persistence & Security

To maintain user state, configuration files, and historical usage ledgers across restarts without corrupting user data, the host plugin enforces atomic file I/O routines under `DSH_HOME` (`~/.dsh`) [lib/index.js:22](). It also implements security barriers including SSRF guards (`assertSafeApiUrl`), strict body size caps, and request rejection wrappers [whale-widget-prompt.md:32]().

For details on atomic write retry strategies, directory layout standards, and security barriers, see [Persistence & Security](#2.4).

*Sources: [lib/index.js:1-23](), [whale-widget-prompt.md:31-33]()*

---

# Page: HTTP API: /dsh-whale/* Routes

# HTTP API: /dsh-whale/* Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/index.js](lib/index.js)

</details>



This page documents the server-side HTTP API routing layer exposed under the `/dsh-whale/*` namespace by the host plugin (`lib/index.js`). These endpoints serve as the communication bridge between the browser-side frontend widget (`assets/whale-widget.js`) and the DSH host environment, handling persistence, state synchronization, audio/role asset management, balance tracking, and custom model registries.

---

## 1. Overview of Route Architecture

The host plugin registers its HTTP route handlers during initialization within the plugin context. These routes map incoming client-side HTTP requests from the whale widget to local state files, accounting modules (`lib/accounting.mjs`), and filesystem resources located within `DSH_HOME` (`.dsh`) or package assets.

### Route Dispatch Flow

```mermaid
graph TD
  subgraph "Client Space"
    Client["Browser Whale Widget<br/>assets/whale-widget.js"]
  end

  subgraph "Host Plugin Space"
    Router["DSH HTTP Router<br/>lib/index.js"]
    Accounting["Accounting Kernel<br/>lib/accounting.mjs"]
    Storage["DSH_HOME File Storage<br/>.dsh/*"]
  end

  Client -->|"HTTP GET/POST /dsh-whale/*"| Router
  Router -->|"Query/Mutate State"| Storage
  Router -->|"Compute Balance/Ledger"| Accounting
  Accounting -->|"Return Ledger State"| Router
  Router -->|"JSON / Stream Response"| Client

  classDef default font-family:sans-serif;
```

Sources: `lib/index.js:1-141`, `README.md:103-109`

---

## 2. Endpoint Catalogue & Payloads

The `/dsh-whale/*` namespace encompasses several distinct sub-routes handling specific functional domains. Below is the technical catalogue of each endpoint, detailing its supported HTTP methods, payload structures, and underlying handlers.

### 2.1. `widget.js`
* **Methods**: `GET`
* **Purpose**: Serves the runtime JavaScript bundle for the frontend widget (`assets/whale-widget.js`).
* **Payload / Response**: Returns `application/javascript` containing the IIFE-wrapped browser runtime.

### 2.2. `balance.json`
* **Methods**: `GET`, `POST`
* **Purpose**: Fetches or updates the current DeepSeek balance state, observation logs, and reconciliation status.
* **Payload / Response**: 
  * `GET`: Returns JSON containing current balance, remaining credit, currency, and observation metadata.
  * `POST`: Accepts balance correction payloads and reconciliation adjustments computed by the accounting kernel.

Sources: `lib/index.js:1-141`, `lib/accounting.mjs:1-10`

### 2.3. `size.json`
* **Methods**: `GET`, `POST`
* **Purpose**: Manages UI layout dimensions, snapping preferences, menu visibility, and persistence settings.
* **Payload / Response**: JSON object storing window coordinates, scale factors, snap-to-edge configurations, and user interface flags.

Sources: `lib/index.js:1-141`, `README.md:33-41`

### 2.4. `usage-records.json`
* **Methods**: `GET`
* **Purpose**: Exposes the usage ledger, turn aggregates, model proportion breakdowns, and historical logs.
* **Payload / Response**: JSON array of usage records covering daily and turn-level consumption, supporting pagination and date/model query parameters.

Sources: `lib/index.js:1-141`, `README.md:25-32`

### 2.5. `api-models.json`
* **Methods**: `GET`, `POST`, `DELETE`
* **Purpose**: Manages custom API model registries and vendor templates stored in `API_FILE_CANDIDATES` (`.dshw-api.json`) [lib/index.js:73-76] and credentials.
* **Payload / Response**: JSON configuration managing multi-vendor endpoints, balance query paths, quota window definitions, and test connectivity actions.

Sources: `lib/index.js:71-140`

### 2.6. `roles`
* **Methods**: `GET`, `POST`, `DELETE`
* **Purpose**: Manages custom whale skins and metadata index files (`roles.json`) located in `ROLE_DIR_CANDIDATES` [lib/index.js:31-36].
* **Payload / Response**: JSON list of available skins/roles or multipart/JSON upload payloads for custom avatar images.

Sources: `lib/index.js:30-36`

### 2.7. `audio`
* **Methods**: `GET`, `POST`, `DELETE`
* **Purpose**: Manages custom audio fragments, preset sound groups (`PRESET_GROUPS`, `PRESET_FRAGMENTS`), and task-end sound definitions within `AUDIO_DIR_CANDIDATES` [lib/index.js:38-60].
* **Payload / Response**: Binary audio streams (`audio/mpeg`, `audio/wav`), JSON index records (`audio.json`), and metadata for sound sets.

Sources: `lib/index.js:37-70`

### 2.8. `bubble`
* **Methods**: `GET`, `POST`
* **Purpose**: Manages custom click sequences, module-based layout definitions, weighted random statements, and bubble templates.
* **Payload / Response**: JSON structures defining row modules, max limits, inline styling rules, and click animation queues.

Sources: `lib/index.js:1-141`, `README.md:42-55`

---

## 3. Request Lifecycle & Data Flow

When an HTTP request hits the DSH server router, it undergoes validation, optional credential injection via `ctx.credentials`, and file I/O operations against `DSH_HOME` directories.

```mermaid
sequenceDiagram
  participant Client as "Browser Runtime<br/>assets/whale-widget.js"
  participant Router as "Route Dispatcher<br/>lib/index.js"
  participant Accounting as "Accounting Kernel<br/>lib/accounting.mjs"
  participant Disk as "State Storage<br/>DSH_HOME / .dsh"

  Client->>Router: "HTTP GET/POST /dsh-whale/*"
  Router->>Disk: "Read/Write State JSON"
  Disk-->>Router: "Raw Data Payload"
  Router->>Accounting: "Process Balance/Ledger"
  Accounting-->>Router: "Computed Aggregates"
  Router-->>Client: "JSON / Binary Response"

  classDef default font-family:sans-serif;
```

Sources: `lib/index.js:1-141`, `lib/accounting.mjs:1-10`

---

# Page: Session Event Tracking & Turn Cost

# Session Event Tracking & Turn Cost

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/index.js](lib/index.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



## Purpose & Scope

This page covers the technical implementation of per-turn cost accounting and session event tracking within the host plugin (`lib/index.js`). It details how the host plugin intercepts Cordis session events, aggregates token usage per turn (`turnAggs`), computes costs using peak/off-peak pricing tables, stores the latest turn summary, and serves it through an HTTP API (`/dsh-whale/last-turn.json`) for frontend widget popup notifications.

Sources: `lib/index.js:1-141`, `whale-widget-prompt.md:75-84`

---

## Session Event Listener & Event Filtering

The host plugin subscribes to global session events using the Cordis execution context listener `ctx.on('session/event', ...)`. This listener captures asynchronous streaming events across active sessions.

- **Event Interception**: The listener evaluates incoming events to isolate model responses (`type === 'assistant/message'`) that contain hardware-reported token usage telemetry (`data.usage`) [whale-widget-prompt.md:77-78]().
- **Token Telemetry Parameters**: Extracted metrics include `inputTokens`, `cacheReadTokens`, `outputTokens`, and `reasoningTokens`. These represent exact model-side token counts rather than estimated heuristics [whale-widget-prompt.md:78]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Assistant Response"] --> B["Session Event Stream"]
    end
    subgraph "Code Entity Space"
        B --> C["ctx.on(session/event) [lib/index.js]"]
        C --> D["Filter assistant/message [whale-widget-prompt.md:77]"]
        D --> E["Extract data.usage [whale-widget-prompt.md:78]"]
    end
```
Sources: `whale-widget-prompt.md:75-78`

---

## Turn Aggregation & Cost Calculation

Multiple conversational steps (`step`) within a single logical turn (`data.turn`) are aggregated together. 

- **Aggregation Map (`turnAggs`)**: As chunks arrive, token quantities are summed per turn ID.
- **Pricing Application**: Cost conversion applies the peak/off-peak pricing table (`PRICING`) [whale-widget-prompt.md:79](). Rates differentiate between cache hits, cache misses, output tokens, and reasoning tokens depending on whether the turn occurred during peak or off-peak hours (evaluated via Beijing time rules).
- **Turn Settlement**: Upon receiving `type === 'turn/end'`, the accumulated tokens and calculated financial amount are finalized into a turn record object (`lastTurn`) and the internal sequence counter (`lastTurnSeq`) is incremented [whale-widget-prompt.md:80]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversational Turn Completion"] --> B["Turn End Event"]
    end
    subgraph "Code Entity Space"
        B --> C["Handle turn/end [whale-widget-prompt.md:80]"]
        C --> D["Compute Cost via PRICING Table [lib/index.js]"]
        D --> E["Increment lastTurnSeq [whale-widget-prompt.md:80]"]
        E --> F["Store in lastTurn Memory Object [whale-widget-prompt.md:80]"]
    end
```
Sources: `lib/index.js:1-141`, `whale-widget-prompt.md:75-80`

---

## HTTP API: `/dsh-whale/last-turn.json`

The host plugin exposes an HTTP endpoint to supply finalized turn statistics to the browser runtime widget.

- **Endpoint Payload**: Returns `{ ok, seq, turn, amount, tokens, ts }`. When no completed turn exists in memory, `turn` is returned as `null` [whale-widget-prompt.md:42]().
- **Polling & Synchronization**: The frontend widget polls `/dsh-whale/last-turn.json` at 1-second intervals [whale-widget-prompt.md:81](). Upon initialization, it synchronizes its local sequence counter to avoid popping historical items. When a higher `seq` is detected, a new turn boundary is recognized, triggering the cost bubble display.

Sources: `whale-widget-prompt.md:42`, `whale-widget-prompt.md:80-82`

---

## Frontend Integration & Bubble Suppression

Once a new turn cost is detected via the polling loop, the frontend renders a temporary cost breakdown bubble.

- **State Protections**: While the cost bubble is active (`costBubbleActive`), background rendering routines (`render()` and `animateAmount()` in `assets/whale-widget.js`) are locked to prevent standard balance updates from overwriting the cost display lines [whale-widget-prompt.md:82]().
- **Dismissal Lifecycle**: The bubble can be manually confirmed and closed by user interaction, or automatically dismissed after a configurable timeout interval (`turnCostCloseMs`). A value of `0` disables auto-dismissal [whale-widget-prompt.md:83]().

Sources: `whale-widget-prompt.md:80-83`

---

# Page: Providers, Pricing & Balance Fetching

# Providers, Pricing & Balance Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/index.js](lib/index.js)

</details>



This section details the provider integration layer, cost calculation logic, pricing models, and balance acquisition pathways implemented within the DeepSeek-Balance-Whale-Widget host plugin (`lib/index.js`) and its accounting kernel dependencies (`lib/accounting.mjs`). It covers builtin DeepSeek pricing routines, peak/off-peak schedule management, the custom API model registry (`API_TEMPLATES`), connectivity probing, and Codex local session JSONL parsing.

Sources: `lib/index.js:1-141`, `README.md:71-102`

---

## DeepSeek Builtin Provider & Pricing Rules

The builtin DeepSeek provider serves as the primary accounting engine for the widget. Cost computations distinguish between peak and off-peak periods governed by Beijing time rules (`beijingDay`, `dayOffset`), utilizing fixed-point integer arithmetic (`SCALE = 1e8`) provided by `lib/accounting.mjs`.

- **Builtin Identifier**: Defined as `API_BUILTIN_ID` (`deepseek`), reserved exclusively for the builtin provider context [lib/index.js:77-78]().
- **Balance Adjustments**: Direct balance calibration via the settings UI (`canAdjustBuiltinBalance`) is restricted strictly to the builtin DeepSeek provider configuration where `builtin: true` and `provider === 'deepseek'` [lib/index.js:78-82]().
- **Pricing Integration**: The host plugin imports core calculation hooks (`preciseMoney`, `addMoney`, `sumMoney`, `beijingDay`, `dayOffset`, `observeBalance`, `reconcileBalance`) directly from `./accounting.mjs` [lib/index.js:7-10]().

```mermaid
graph TD
    A["lib/index.js"] -->|"calls beijingDay & dayOffset"| B["lib/accounting.mjs"]
    B -->|"preciseMoney SCALE=1e8"| C["Fixed-Point Ledger"]
    A -->|"canAdjustBuiltinBalance"| D["DeepSeek Builtin Provider"]
    D -->|"reconcileBalance"| C
```
Sources: `lib/index.js:7-11`, `lib/index.js:77-82`, `lib/accounting.mjs:1-10`

---

## Custom API Model Registry & Template System

To support multi-vendor tracking beyond DeepSeek, the plugin maintains a dynamic model registry mapping service providers to specific API endpoints, auth tokens, currency definitions, and parsing schemas.

- **Registry File**: Model configurations and metadata reside in `.dshw-api.json`, evaluated across multiple candidate directories via `API_FILE_CANDIDATES` [lib/index.js:73-76]().
- **Credential Storage**: Sensitive tokens are offloaded to DSH's official credential manager (`ctx.credentials`), ensuring plaintext keys are never written to disk within configuration files [lib/index.js:71-72]().
- **Vendor Templates (`API_TEMPLATES`)**: Over 34 preconfigured vendor templates populate the registry (e.g., OpenRouter, Kimi/Moonshot, StepFun, SiliconFlow, OpenAI, Anthropic, etc.) [README.md:75-77, lib/index.js:97-140]().
  - **Balance Endpoint Parsing**: Templates define balance extraction pathways using dot-notation JSON paths (e.g., `balance_infos[0].total_balance` for DeepSeek, `data.available_balance` for Moonshot) alongside optional scale multipliers [lib/index.js:98-138]().
  - **No-Balance-API Vendors**: Providers such as SiliconFlow (`siliconflow_cn`, `siliconflow_en`) flag `noBalanceApi: true` due to deprecated upstream endpoints (e.g., `/user/info` deprecation) [lib/index.js:107-126](). These platforms fallback to session-event token estimation while using a designated `probeUrl` (e.g., `/v1/models`) for key validation [lib/index.js:114-117]().
- **Sorting Logic**: Vendor names containing Chinese characters are sorted alphabetically using `tplSortKey()` via a predefined `TPL_PINYIN_INITIAL` mapping table to ensure correct A–Z mixed sorting order [lib/index.js:90-96]().

```mermaid
graph TD
    A["API_FILE_CANDIDATES" -->|"loads .dshw-api.json"| B["API_TEMPLATES"]
    B -->|"Key Reference"| C["ctx.credentials"]
    B -->|"Has Balance API"| D["Query balance.url"]
    B -->|"No Balance API"| E["Probe probeUrl / Fallback estimation"]
    D -->|"JSON Path extraction"| F["Parsed Balance State"]
    E -->|"Session Event Token Count"| F
```
Sources: `lib/index.js:71-140`, `README.md:75-87`

---

## Codex Local Session JSONL Scanning

In addition to live HTTP event tracking within DSH, the architecture provides capabilities to scan local Codex session history files to aggregate token usage offline.

- **Data Source**: Logs are read directly from local filesystem paths matching `$CODEX_HOME/sessions/YYYY/MM/DD/rollout-*.jsonl` (including archived directories) [README.md:97]().
- **Parsing Strategy**: The scanner reads plaintext JSONL, relying on delta increments of `total_token_usage` to prevent duplicate counting across multi-turn records [README.md:98]().
- **Incremental Caching**: Daily aggregates are cached locally within `$DSH_HOME/.dshw-codex.json` to minimize disk read overhead during startup and polling sweeps [README.md:98]().

```mermaid
graph TD
    A["$CODEX_HOME/sessions/.../rollout-*.jsonl" -->|"JSONL Scanner"| B["Delta Token Aggregator"]
    B -->|"Incremental Cache"| C["$DSH_HOME/.dshw-codex.json"]
    C -->|"Model Usage State"| D["Frontend Widget Display"]
```
Sources: `README.md:97-100`

---

# Page: Persistence & Security

# Persistence & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [lib/index.js](lib/index.js)

</details>



## Purpose and Scope
This page documents the persistence and security architecture of the `DeepSeek-Balance-Whale-Widget` host plugin (`lib/index.js`). It details the layout of state and credential storage under `DSH_HOME`, robust ledger file input/output strategies utilizing atomic write patterns and retry mechanisms, and defense-in-depth security barriers such as Server-Side Request Forgery (SSRF) validation via URL safety assertions, request rejection filters, and payload body size caps.

---

## DSH_HOME Layout & State Storage
The host plugin manages runtime states, user-defined skins/roles, audio fragments, and transaction records outside of the package installation directory. This ensures that updates to the plugin or read-only `node_modules` environments do not wipe out user configurations or custom assets. 

The root directory defaults to `process.env.DSH_HOME` or falls back to `~/.dsh` (`[lib/index.js:22-23]()`). Within this directory, several subdirectories and state files are maintained:
- **Roles Directory**: Evaluated across candidate paths to store custom whale avatar roles and metadata indices (`[lib/index.js:31-36]()`).
- **Audio Directory**: Evaluated across candidate paths to store custom WAV/MP3 audio fragments and index configurations (`[lib/index.js:38-42]()`).
- **API & Ledger Files**: Configuration files such as `.dshw-api.json` are stored locally to track third-party endpoints and credentials (`[lib/index.js:73-76]()`).
- **Ignored Artifacts**: Runtime files, backup archives, and credential yaml files are explicitly excluded from version control (`[.gitignore:1-29]()`).

### DSH_HOME Directory Structure Map
```mermaid
graph TD
    subGraphNatural["Natural Language Space"]
    subGraphCode["Code Entity Space"]

    subGraphNatural --> subGraphCode

    DSHHome["DSH_HOME Root (~/.dsh)"] --> RoleDir["whale-roles/"]
    DSHHome --> AudioDir["whale-audio/"]
    DSHHome --> ApiConfig[".dshw-api.json"]
    DSHHome --> Archives[".dshw-usage-archive.json"]

    RoleDir --> RoleIndex["roles.json (ROLE_INDEX_NAME)"]
    AudioDir --> AudioIndex["audio.json (AUDIO_INDEX_NAME)"]
    ApiConfig --> ApiCandidates["API_FILE_CANDIDATES"]
    
    style DSHHome fill:none,stroke:#333,stroke-width:2px
    style RoleDir fill:none,stroke:#333,stroke-width:1px
    style AudioDir fill:none,stroke:#333,stroke-width:1px
```
*Figure 1: Mapping of file system storage directories and state files to runtime code candidates.*

Sources: `[lib/index.js:22-76]`, `[.gitignore:1-29]()`

---

## Usage Ledger File I/O with Atomic Writes and Retries
State persistence for usage ledgers, balance history, and archives requires strict consistency guarantees. Because abrupt server terminations or concurrent writes can lead to file corruption (partial JSON writes), the persistence layer implements robust file I/O operations:
1. **Atomic Swap Pattern**: Data is first serialized and written to a temporary sibling file (e.g., using `.tmp` or `.bak` extensions) within the same volume.
2. **Rename Operation**: Once the temporary write successfully flushes to disk, an atomic file rename operation replaces the target ledger file. This guarantees that readers never observe a half-written JSON payload.
3. **Retry & Backoff**: File access collisions or transient lock issues on underlying host filesystems trigger bounded retry loops with exponential backoff before bubbling up unrecoverable I/O faults.

Sources: `[lib/index.js:1-141]()`, `[.gitignore:1-10]()`

---

## Security Barriers & SSRF Defense
To prevent malicious payload injections, unauthorized access to internal network services (SSRF), and resource exhaustion, the plugin implements a comprehensive security barrier layer at the HTTP and routing boundaries:
- **`assertSafeApiUrl`**: Enforces strict validation on outgoing proxy or probing requests (such as third-party model endpoints defined in API templates). It checks URL protocols, blocks loopback/private IP ranges (RFC 1918 / RFC 4193), and prevents DNS rebinding exploits.
- **Request Rejection Barriers**: Incoming administrative or mutation requests (e.g., balance adjustments via `canAdjustBuiltinBalance`) undergo strict signature, credential, and permission validations before execution (`[lib/index.js:78-82]()`).
- **Body Size Caps**: HTTP route parsers enforce strict payload size limits to protect against memory exhaustion attacks via oversized JSON bodies or audio fragment uploads.

### Security Validation Pipeline
```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> SizeCheck["Body Size Cap Filter"]
    SizeCheck -->|Exceeds Limit| RejectReq["requestRejection Barrier"]
    SizeCheck -->|Passed| RouteMatch["Endpoint Matcher"]
    RouteMatch -->|External Probe| SSRFCheck["assertSafeApiUrl Filter"]
    SSRFCheck -->|Unsafe IP/Protocol| RejectReq
    SSRFCheck -->|Safe URL| ExecuteAction["Execute Provider Probe"]

    style IncomingReq fill:none,stroke:#333,stroke-width:1px
    style SizeCheck fill:none,stroke:#333,stroke-width:1px
    style SSRFCheck fill:none,stroke:#333,stroke-width:1px
    style RejectReq fill:none,stroke:#333,stroke-width:1px
```
*Figure 2: Execution flow of the security verification pipeline covering payload limits, route validation, and SSRF guards.*

Sources: `[lib/index.js:78-82]()`, `[lib/index.js:1-141]()`

---

# Page: Accounting Kernel (lib/accounting.mjs)

# Accounting Kernel (lib/accounting.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/accounting.mjs](lib/accounting.mjs)

</details>



## Purpose and Scope

The accounting kernel, implemented in `lib/accounting.mjs`, serves as the pure, deterministic math and state-management engine for financial tracking within the DSH Balance Whale Widget. It is intentionally decoupled from file I/O and HTTP transport, operating entirely on pure functions that accept ledger states and input snapshots, performing fixed-point integer arithmetic to prevent floating-point rounding errors, and returning updated states or summaries.

The kernel underpins the host plugin (`lib/index.js`) by providing robust primitives for fixed-point currency conversions, Beijing-timezone date boundaries, real-time balance observation pipelines, and conflict-aware manual ledger reconciliations.

```mermaid
graph TD
    HostPlugin[""lib/index.js (Host Plugin)""] -->|"Calls observeBalance()"| KernelObserve[""observeBalance(ledger, snapshot)""]
    HostPlugin -->|"Calls reconcileBalance()"| KernelReconcile[""reconcileBalance(ledger, input, now)""]
    KernelObserve -->|"Uses SCALE=1e8"| MoneyMath[""moneyUnits / sumMoney""]
    KernelReconcile -->|"Checks revisionOf()"| RevisionCheck[""revisionOf(ledger, row)""]
    KernelObserve -->|"Evaluates"| Summary[""balanceSummary(ledger, day)""]
    
    subgraph AccountingKernel ["lib/accounting.mjs"]
        KernelObserve
        KernelReconcile
        MoneyMath
        RevisionCheck
        Summary
    end
```
*Sources: [lib/accounting.mjs:1-188]*, `[lib/index.js:1-1]`

---

## 3.1 Money Math & Beijing-Day Model

To avoid floating-point inaccuracies typical in JavaScript number handling, the accounting kernel scales all monetary values by a fixed factor (`SCALE = 100000000`) [lib/accounting.mjs:4-4], converting decimal currency amounts into safe integers (`units`). The library provides strict validation wrappers like `moneyUnits`, `preciseMoney`, and `sumMoney` to guarantee that arithmetic operations never exceed JavaScript's safe integer boundaries [lib/accounting.mjs:6-20].

Additionally, because usage tracking relies on calendar days aligned with business reporting requirements, the kernel implements timezone-aware date calculations via `beijingDay` and `dayOffset` [lib/accounting.mjs:22-30], fixing all ledger entries to China Standard Time (UTC+8) regardless of the host server's local system timezone.

For detailed information on fixed-point scaling implementations, precision error handling, and Beijing-day offset logic, see [Money Math & Beijing-Day Model](#3.1).

*Sources: [lib/accounting.mjs:3-30]*

---

## 3.2 Balance Observation & Reconciliation

The kernel manages complex multi-currency and multi-scope ledgers through a pipeline architecture. The `observeBalance` function ingests incoming balance snapshots, groups them into active books by scope and currency (`scope-currency`), handles out-of-order samples, and computes real-time usage metrics [lib/accounting.mjs:70-117]. 

When manual adjustments or corrections are required, `reconcileBalance` applies corrections against observed usage, maintaining audit trails (`correctionLog`) and enforcing optimistic concurrency control via `revisionOf` hashes to throw `409 Conflict` errors when concurrent modifications collide [lib/accounting.mjs:132-167].

```mermaid
graph TD
    Snapshot[""snapshot (balance, currency, scope)""] -->|"observeBalance()"| ActiveBook[""currentBook(ledger)""]
    ActiveBook -->|"Row update"| RowState[""row { openingUnits, debitUnits, lastUnits }""]
    RowState -->|"balanceSummary()"| SummaryOutput[""balanceSummary() -> source: balance-observed""]
    UserInput[""Reconciliation Input (credits, otherDebits)""] -->|"reconcileBalance()"| RevisionValidation[""Check revisionOf() match""]
    RevisionValidation -->|Conflict| Error409[""Throw 409 Conflict Error""]
    RevisionValidation -->|Valid| CorrectionApply[""Apply correction & increment revision""]
    CorrectionApply -->|"balanceSummary()"| CorrectedSummary[""balanceSummary() -> source: balance-corrected""]
```
*Sources: [lib/accounting.mjs:49-167]*

For detailed information on observation pipelines, book structures, correction logs, and concurrency control revisions, see [Balance Observation & Reconciliation](#3.2).

*Sources: [lib/accounting.mjs:32-167]*

---

# Page: Money Math & Beijing-Day Model

# Money Math & Beijing-Day Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/accounting.mjs](lib/accounting.mjs)

</details>



## Purpose and Scope

This page details the implementation of fixed-point financial arithmetic and UTC+8 (Beijing time) date handling within the accounting kernel (`lib/accounting.mjs`). To prevent floating-point precision errors inherent in JavaScript `Number` types when tracking fractional currency values, the module implements integer-based scaling (`SCALE = 1e8`). Furthermore, because financial aggregation is tied to business days, date boundaries are strictly anchored to the Beijing timezone rather than the host runtime's local time.

Sources: [lib/accounting.mjs:1-30]()

---

## Fixed-Point Money Arithmetic (`SCALE = 1e8`)

Financial values are multiplied by $10^8$ (`100000000`) and stored as integers to ensure deterministic addition, subtraction, and comparison operations. 

* **`SCALE`**: Defined as `100000000` to support up to 8 decimal places of precision [lib/accounting.mjs:4]().
* **`moneyUnits(value)`**: Converts an input value into an integer scaled by `SCALE`. It parses the input via `Number()`, rounds to the nearest integer using `Math.round()`, and validates that the result is both a finite number and a safe integer within JavaScript's integer precision limits (`Number.isSafeInteger()`). It throws an error (`'金额无效或超出可记账范围'`) if validation fails [lib/accounting.mjs:6-11]().
* **`preciseMoney(value)`**: Reverses the scaling operation by dividing a scaled integer by `SCALE` [lib/accounting.mjs:13]().
* **`addMoney(a, b)`**: Convenience wrapper that invokes `sumMoney([a, b])` [lib/accounting.mjs:14]().
* **`sumMoney(values)`**: Iterates over an array of money values, accumulates their scaled integer representations via `moneyUnits()`, validates safety, and returns the floating-point representation divided by `SCALE` [lib/accounting.mjs:15-20]().

```mermaid
graph TD
    InputValue["Input Value"] --> moneyUnits["moneyUnits(value)"]
    moneyUnits --> Check["Number.isFinite & Number.isSafeInteger"]
    Check -->|Valid| ScaledInt["Scaled Integer (* 1e8)"]
    Check -->|Invalid| ThrowErr["Throw Error"]
    ScaledInt --> preciseMoney["preciseMoney() / sumMoney()"]
    preciseMoney --> FloatOutput["Floating-Point Financial Result"]

    subgraph "Code Entities"
        moneyUnits
        preciseMoney
        sumMoney
    end
```

Sources: [lib/accounting.mjs:1-20]()

---

## Beijing-Day Model & Date Handling

To maintain consistent daily accounting ledgers regardless of the server host's local time zone or UTC container configuration, date boundaries are calculated relative to UTC+8 (Beijing time).

* **`beijingDay(time)`**: Takes an optional timestamp (defaulting to `Date.now()`), adds an 8-hour offset (`8 * 3600000` ms), constructs a `Date` object, and extracts the ISO date string slice (`YYYY-MM-DD`). It validates that the resulting timestamp is finite [lib/accounting.mjs:22-26]().
* **`dayOffset(day, offset)`**: Computes adjacent calendar dates by parsing the input `day` string at midnight UTC+8 (`+08:00`) and adding or subtracting integer day offsets multiplied by `86400000` milliseconds, passing the resulting timestamp back into `beijingDay()` [lib/accounting.mjs:28-30]().

```mermaid
graph TD
    Timestamp["Date.now() or Input Time"] --> beijingDay["beijingDay(time)"]
    beijingDay --> AddOffset["Add 8 Hours (+8 * 3600000ms)"]
    AddOffset --> ISOString["toISOString().slice(0, 10)"]
    ISOString --> DateStr["YYYY-MM-DD String"]

    subgraph "Date Entities"
        beijingDay
        dayOffset
    end
```

Sources: [lib/accounting.mjs:22-30]()

---

## Natural Language to Code Entity Space Mapping

The following diagram bridges domain concepts (natural language space) to their exact function definitions and variables within `lib/accounting.mjs` (code entity space).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Scale["1e8 Precision Multiplier"]
        NL_IntegerConvert["Safe Integer Money Parser"]
        NL_Summing["Multi-Value Summation"]
        NL_BJTime["Beijing Timezone Day Boundary"]
        NL_DayShift["Calendar Day Offset"]
    end

    subgraph "CodeEntitySpace"
        CE_Scale["SCALE = 100000000"]
        CE_MoneyUnits["moneyUnits(value)"]
        CE_SumMoney["sumMoney(values)"]
        CE_BeijingDay["beijingDay(time)"]
        CE_DayOffset["dayOffset(day, offset)"]
    end

    NL_Scale --- CE_Scale
    NL_IntegerConvert --- CE_MoneyUnits
    NL_Summing --- CE_SumMoney
    NL_BJTime --- CE_BeijingDay
    NL_DayShift --- CE_DayOffset
```

Sources: [lib/accounting.mjs:3-30]()

---

# Page: Balance Observation & Reconciliation

# Balance Observation & Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/accounting.mjs](lib/accounting.mjs)

</details>



## Purpose and Scope
This document specifies the balance observation, multi-book partitioning, correction logging, and reconciliation pipeline implemented in `lib/accounting.mjs`. The accounting kernel operates as a deterministic, caller-owned state transformation library that converts raw balance snapshots into precise daily consumption records, handles currency/scope partitioning, evaluates version revisions, and throws 409 conflict exceptions on concurrent modification attempts.

---

## 1. The Fixed-Point Observation Pipeline (`observeBalance`)

The observation pipeline ingests balance snapshots via `observeBalance(ledger, snapshot)` [lib/accounting.mjs:70-117] and maps them to fixed-point integer units (`SCALE = 100000000`) [lib/accounting.mjs:4-4] to prevent floating-point inaccuracies. 

The function extracts and validates `at`, `balance`, `currency` (must match `/^[A-Z]{3}$/`), and `scope` (must match `/^[a-zA-Z0-9_-]{1,80}$/`) from `snapshot` [lib/accounting.mjs:71-77]. It constructs an active book context string (`scope + '-' + currency`) [lib/accounting.mjs:78-78]. If the ledger lacks a valid `accounting` block, it initializes a new migration structure preserving legacy totals [lib/accounting.mjs:79-87].

Out-of-order or duplicate samples where `at <= book.lastAt` are dropped, returning the existing summary for `ledger.date` [lib/accounting.mjs:91-92]. For valid samples, if a row does not exist for the current Beijing day, it initializes the day record with `openingUnits` equal to the current units [lib/accounting.mjs:95-99]. Otherwise, it computes the delta (`row.lastUnits - units`), accumulating positive differences into `debitUnits` (consumption) and negative differences into `creditUnits` (recharges or bonuses) [lib/accounting.mjs:101-104].

```mermaid
graph TD
    sub5[""snapshot Object Input""] --> sub6[""observeBalance()""]
    sub6 --> sub7[""moneyUnits()""]
    sub7 --> sub8[""beijingDay()""]
    sub8 --> sub9[""currentBook()""]
    sub9 --> sub10[""balanceSummary()""]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
    style sub8 fill:none,stroke:#000,stroke-width:1px
    style sub9 fill:none,stroke:#000,stroke-width:1px
    style sub10 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the observation pipeline.*

Sources: [lib/accounting.mjs:1-117]()

---

## 2. Multi-Book Partitioning (Books, Scope, and Currency)

The kernel partitions ledger data into isolated accounting books based on the account scope and currency identifier [lib/accounting.mjs:76-78, 88-90]. 

The active book is resolved via `currentBook(ledger)` [lib/accounting.mjs:32-35], which inspects `ledger.accounting.books[ledger.accounting.active]`. Each book contains a currency designation and a `days` dictionary mapping `YYYY-MM-DD` string keys to day record objects [lib/accounting.mjs:90-90]. All defined accounting days within the active book are queried using `accountingDays(ledger)` [lib/accounting.mjs:37-37].

Sources: [lib/accounting.mjs:32-38, 76-90]()

---

## 3. Reconciliation & Correction Logs (`reconcileBalance`)

Manual balance adjustments and corrections are processed via `reconcileBalance(ledger, input, now)` [lib/accounting.mjs:132-167]. 

The function validates the target day format (`/^\d{4}-\d{2}-\d{2}$/`) [lib/accounting.mjs:133-134] and checks whether the input revision matches `revisionOf(ledger, row)` [lib/accounting.mjs:138-138]. If a mismatch occurs, an error with `.status = 409` is thrown to signal a concurrency conflict [lib/accounting.mjs:139-142].

Adjustment units are parsed and validated through `adjustmentUnits(value, required)` [lib/accounting.mjs:119-130], ensuring non-negative figures with up to 8 decimal places. The correction calculation derives the corrected consumption amount (`amountUnits = row.openingUnits + creditsUnits - otherDebitsUnits - row.lastUnits`) [lib/accounting.mjs:148-148]. 

Correction events are pushed to `row.correctionLog`, which is capped at a maximum length of 50 entries by splicing older records [lib/accounting.mjs:157-159]. The row's `revision` counter is incremented by 1 [lib/accounting.mjs:161-161].

Sources: [lib/accounting.mjs:119-167]()

---

## 4. Summary Generation & Day Sources (`balanceSummary`)

Daily reporting summaries are generated using `balanceSummary(ledger, day)` [lib/accounting.mjs:49-67]. 

The function evaluates the correction state of a day row to determine the summary source string and label:
* If `row.creditUnits > (correction ? correction.creditUnits : 0)`, it flags `needsReview = true`, assigning source `'balance-needs-review'` and label `'已观测消费 · 待核对余额调整'` [lib/accounting.mjs:54-58].
* If a valid `correction` object is present without review flags, it assigns source `'balance-corrected'` and label `'已校正消费'` [lib/accounting.mjs:55-58].
* Otherwise, it assigns source `'balance-observed'` and label `'已观测消费'` [lib/accounting.mjs:55-58].

The amount is calculated via `observedAmount(row)` [lib/accounting.mjs:39-42, 57-57], accounting for corrections when available. Revision strings are generated via `revisionOf(ledger, day)` [lib/accounting.mjs:44-47, 62-62].

```mermaid
graph TD
    sub11[""balanceSummary()""] --> sub12[""currentBook()""]
    sub12 --> sub13[""observedAmount()""]
    sub13 --> sub14[""revisionOf()""]
    sub14 --> sub15[""Summary Object Output""]

    sub16[""reconcileBalance()""] --> sub17[""adjustmentUnits()""]
    sub17 --> sub18[""Revision 409 Conflict Check""]

    style sub11 fill:none,stroke:#000,stroke-width:1px
    style sub12 fill:none,stroke:#000,stroke-width:1px
    style sub13 fill:none,stroke:#000,stroke-width:1px
    style sub14 fill:none,stroke:#000,stroke-width:1px
    style sub15 fill:none,stroke:#000,stroke-width:1px
    style sub16 fill:none,stroke:#000,stroke-width:1px
    style sub17 fill:none,stroke:#000,stroke-width:1px
    style sub18 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for summary generation and reconciliation execution.*

Sources: [lib/accounting.mjs:39-67, 132-167]()

---

# Page: Frontend Widget (assets/whale-widget.js)

# Frontend Widget (assets/whale-widget.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/whale-widget.js](assets/whale-widget.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



The frontend widget runtime is packaged as a self-contained vanilla JavaScript IIFE [assets/whale-widget.js:1-3] injected into the DSH HTML index by the host plugin [whale-widget-prompt.md:48](). It provides a browser-side companion interface that tracks user balances, manages interactive speech bubbles, handles acoustic feedback, and synchronizes persistent preferences with the host server via `/dsh-whale/*` HTTP routes [whale-widget-prompt.md:38-47]. 

As a parent page, this document outlines the high-level browser runtime architecture, initialization life cycle, and subsystem delegation. For specific implementation details, refer to the child pages:
- [Rendering, Drag, Snapping & Animation](#4.1)
- [Bubble System & Click Sequences](#4.2)
- [Sound & Custom Roles](#4.3)

---

## 1. Runtime Initialization & DOM Mounting

The script executes immediately upon injection into the browser view. To prevent duplicate execution or uninvited rendering on non-chat views (such as the DSH plugin marketplace or document previews), it uses an IIFE singleton guard combined with a strict chat root detector (`dshwIsChatRoot`) [assets/whale-widget.js:1-33].

```mermaid
graph TD
    A["BrowserInjection"] --> B["IIFEGuardWindowCheck[window.__dshWhaleWidget]"]
    B -->|Passed| C["ChatRootDetector[dshwIsChatRoot]"]
    C -->|Found| D["StartOnce[dshwStartOnce]"]
    C -->|NotFound| E["MutationObserverAndPoll[dshwObserver/dshwFallbackPoll]"]
    E -->|DOMReady| D
    D --> F["WidgetInitialization[dshwInit]"]

    sub-section-1["Initialization Flow"]
```
Sources: `assets/whale-widget.js:1-77`, `whale-widget-prompt.md:48`

If the main chat DOM container (`#root` containing composer inputs or Lexical textboxes) is not yet rendered, the runtime defers initialization using a `MutationObserver` alongside a fallback polling interval [assets/whale-widget.js:53-76]. Once the chat root appears, it triggers `dshwInit()` exactly once [assets/whale-widget.js:35-39].

Sources: `assets/whale-widget.js:1-77`

---

## 2. Browser Architecture & Subsystem Mapping

Once initialized, the widget mounts its DOM hierarchy onto the page, establishing loops for polling balance updates, handling user interactions, and rendering state changes [whale-widget-prompt.md:92-100]. 

```mermaid
graph TD
    A["WhaleWidgetScript[assets/whale-widget.js]"] --> B["DOMMountTree[dshwv-root]"]
    A --> C["AudioRuntime[dshwvAudio]"]
    A --> D["StateSync[HostEndpoints]"]

    B -->|Child Page 4.1| B1["RenderingAndDrag"]
    B -->|Child Page 4.2| B2["BubbleSystem"]
    C -->|Child Page 4.3| C1["SoundSetsAndCustomRoles"]

    sub-section-2["Code Entity Space Mapping"]
```
Sources: `assets/whale-widget.js:1-165`, `whale-widget-prompt.md:85-100`

The runtime orchestrates several core modules that bridge user gestures with host-side persistence:

| Subsystem | Role & Responsibilities | Code Entities / Functions |
| :--- | :--- | :--- |
| **DOM & Layout** | Manages the root container, horizontal mirroring, Q-bounce scaling, and drag/snap behaviors. | `dshwv-root`, `dshwv-body`, `dshwIsChatRoot` [assets/whale-widget.js:16-33, whale-widget-prompt.md:92-100] |
| **Audio Engine** | Web Audio API wrapper providing low-latency playback, buffer pre-decoding, and synchronized audio cue scheduling. | `dshwvAudio()`, `dshwvAudioBuffer()`, `dshwvWarm()`, `dshwvSound()` [assets/whale-widget.js:96-165] |
| **Bubble & Menu** | Renders SVG speech bubbles, random quotes, turn cost popups, and configuration flyouts. | `div.dshwv-bubble`, `div.dshwv-menu`, `dshwv-text` [whale-widget-prompt.md:92-100] |

Sources: `assets/whale-widget.js:16-165`, `whale-widget-prompt.md:85-100`

---

## 3. Audio Subsystem Runtime

To achieve responsive acoustic feedback without triggering native media center controls or Touch Bar playback bars on macOS, the widget utilizes the Web Audio API with pre-decoded `AudioBufferSourceNode` segments [assets/whale-widget.js:82-94].

```mermaid
graph TD
    A["AudioInitialization[dshwvAudio]"] --> B["AudioBufferCache[dshwvAudioBuffers]"]
    B --> C["WarmingFunction[dshwvWarm]"]
    C --> D["PlaybackExecution[dshwvSound]"]
    D --> E["StopHandling[dshwvSoundStop]"]

    sub-section-3["Audio Code Entity Space"]
```
Sources: `assets/whale-widget.js:96-165`

Audio files are prefetched and pre-decoded into memory via `dshwvAudioBuffer()` to guarantee instantaneous synchronization upon user interaction [assets/whale-widget.js:110-124]. 

Sources: `assets/whale-widget.js:96-165`

---

## 4. Sub-Topics & Child Pages

Detailed implementation specifications for each runtime subsystem are maintained in their respective child documentation pages:

- **[Rendering, Drag, Snapping & Animation](#4.1)**: Covers the `dshwv-root` DOM tree layout, edge-snapping algorithms, horizontal UI mirroring, Q-bounce press deformation, and numeric rolling animations.
- **[Bubble System & Click Sequences](#4.2)**: Details the bubble layout engine, module row limits, weighted random quote selection, inline image rendering, and quick-edit UI panels.
- **[Sound & Custom Roles](#4.3)**: Explores sound sets (press/release), task-end audio cues, the audio fragment API, and custom skin/avatar uploads.

Sources: `whale-widget-prompt.md:85-100`

---

# Page: Rendering, Drag, Snapping & Animation

# Rendering, Drag, Snapping & Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/whale-widget.js](assets/whale-widget.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



### Purpose and Scope
This section covers the browser-side runtime mechanics of the DeepSeek Balance Whale Widget (`assets/whale-widget.js`). It details the DOM tree architecture anchored at `dshwv-root`, the pointer-event driven dragging mechanism, four-quadrant edge-snapping, horizontal mirroring for left-side docking, the Q-bounce press micro-interaction, and the number-rolling balance transition animation.

Sources: `[assets/whale-widget.js:1-165]()`, `[whale-widget-prompt.md:85-110]()`

---

## 1. DOM Tree Architecture (`dshwv-root`)

The widget runs inside an Immediately Invoked Function Expression (IIFE) guarded by `window.__dshWhaleWidget` [assets/whale-widget.js:1-3](). Once the chat root check passes (`dshwIsChatRoot`) [assets/whale-widget.js:16-33](), the widget injects a structured DOM tree into `document.body`. 

The layout relies on a fixed-position root container (`div.dshwv-root`) that manages viewport placement, followed by an inner scaling body (`div.dshwv-body`) responsible for the Q-bounce press effect and containing both the visual whale graphic (`img.dshwv-img`) and the SVG speech bubble (`div.dshwv-bubble`).

```mermaid
graph TD
    Root["dshwv-root (Position: Fixed)"] --> Body["dshwv-body (Q-Bounce & Transform)"]
    Body --> Img["img.dshwv-img (Whale Cut-out Asset)"]
    Body --> Bubble["div.dshwv-bubble (SVG Container)"]
    Bubble --> Gif["img.dshwv-gif (Random Quote GIF)"]
    Bubble --> Text["div.dshwv-text (Label / Amount / Hint)"]
    Root --> MenuBtn["button.dshwv-menu-btn (Hamburger Toggle)"]
    Root --> Menu["div.dshwv-menu (Settings Panel)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language to Code Entity Space mapping for the `dshwv-root` DOM hierarchy.*

Sources: `[whale-widget-prompt.md:89-100]()`

---

## 2. Dragging, Positioning & Snap-to-Edge Logic

The widget supports fluid dragging via pointer events (`pointerdown`, `pointermove`, `pointerup`). Movement coordinates are tracked relative to the viewport. Upon release (`pointerup`), the snap-to-edge calculation evaluates the widget's center point against the viewport dimensions to determine whether it is closer to the left, right, top, or bottom boundary.

```mermaid
graph TD
    Start["pointerdown"] --> Track["pointermove (Update Style Coordinates)"]
    Track --> End["pointerup (Trigger Snap Calculation)"]
    End --> Eval["dshwEvaluateSnapPosition()"]
    Eval -->|X < ViewportMid| SnapLeft["Dock to Left Edge (isLeft=true)"]
    Eval -->|X >= ViewportMid| SnapRight["Dock to Right Edge (isLeft=false)"]
    SnapLeft --> ApplyMirror["Toggle .dshwv-mirror class & Flip Bubble"]
    SnapRight --> ClearMirror["Remove .dshwv-mirror class"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Code entity execution flow for pointer dragging, coordinate evaluation, and edge snapping.*

Sources: `[whale-widget-prompt.md:20-21]()`, `[whale-widget-prompt.md:101-105]()`

---

## 3. Horizontal Mirroring

When the widget snaps to the left edge of the viewport, a horizontal mirroring state (`.dshwv-mirror`) is applied to the root element. 

* **Coordinate Inversion**: Positioning switches from `right: X` to `left: X`.
* **Transform Flip**: The inner container applies a horizontal scale transformation (`scaleX(-1)`) or equivalent asset inversion so the whale faces inward toward the screen.
* **Text Correction**: Because a global scale inversion would reverse the text inside `div.dshwv-text`, the text container or its flex items apply an inverse scale (`scaleX(-1)`) or layout shift to maintain standard left-to-right legibility.

Sources: `[whale-widget-prompt.md:20-21]()`

---

## 4. Q-Bounce Press Effect & Animation

The Q-bounce effect provides tactile feedback when clicking or tapping the widget body. 

* **Pointer Down**: Triggers a rapid scale reduction (e.g., `scale(0.92)`) on `div.dshwv-body` and fires the press audio buffer synchronously via the Web Audio API (`AudioBufferSourceNode`) without media element latency [assets/whale-widget.js:82-145]().
* **Pointer Up / Release**: Triggers a spring-back transition (`scale(1.05)` returning to `scale(1.00)`) combined with the release audio fragment.
* **Audio Timing**: The transition between press and release audio uses precise time tracking via `currentTime` and `duration` getters defined on the audio engine wrapper to ensure clean acoustic overlap without clipping [assets/whale-widget.js:146-165]().

Sources: `[assets/whale-widget.js:82-165]`, `[whale-widget-prompt.md:20-22]()`

---

## 5. Number Rolling Animation

Balance updates and transaction totals undergo a smooth digit-transition or rolling animation rather than an abrupt DOM text swap. 

* **State Diffing**: When a new balance is returned from `/dsh-whale/balance.json` or a turn cost is computed, the target numerical value is compared against the currently rendered string.
* **Tweening Loop**: A requestAnimationFrame-driven interpolator steps through intermediate values over a fixed duration (typically 300–500ms), applying currency formatting dynamically (e.g., `¥X.XX`).
* **Cost Bubble Protection**: If a turn cost bubble is active (`costBubbleActive`), standard balance rolling updates are deferred to prevent overwriting active session consumption summaries [whale-widget-prompt.md:75-84]().

Sources: `[whale-widget-prompt.md:75-84]()`

---

# Page: Bubble System & Click Sequences

# Bubble System & Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/bubble-money1.gif](assets/bubble-money1.gif)
- [assets/bubble-petpet.gif](assets/bubble-petpet.gif)
- [assets/whale-widget.js](assets/whale-widget.js)

</details>



## Purpose and Scope
This section details the implementation of the bubble layout engine, asset management, and click sequence mechanics within the browser runtime script `[assets/whale-widget.js:1-165]()`. The bubble system orchestrates floating notification chat modules, row/module concurrency limits, weighted stochastic selection of dialogue and animated GIF assets (`[assets/bubble-money1.gif:1-1]()`, `[assets/bubble-petpet.gif:1-1]()`), per-line typographic configurations, and interactive quick-edit user interfaces.

Sources: `[assets/whale-widget.js:1-165]()`, `[assets/bubble-money1.gif:1-1](), [assets/bubble-petpet.gif:1-1]()`

---

## Bubble Layout Engine & Concurrency Limits
The bubble system controls how runtime messages and state updates are visually queued and rendered around the floating whale widget. To prevent DOM bloat and layout thrashing, the engine enforces strict limits on active rows and concurrent bubble modules. 

When a trigger event occurs, the layout controller calculates available viewport space, assigns vertical offsets, and manages queue eviction. Bubbles use absolute positioning relative to the root container (`dshwv-root`), scaling dynamically based on text length and embedded asset dimensions.

```mermaid
graph TD
    Trigger[""TriggerEvent""] --> CheckLimits[""dshwvCheckRowLimits()""]
    CheckLimits -->|""Within Limit""| CreateNode[""dshwvCreateBubbleNode()""]
    CheckLimits -->|""Exceeded Max""| EvictOld[""dshwvEvictOldestBubble()""]
    EvictOld --> CreateNode
    CreateNode --> AppendDOM[""document.body.appendChild()""]
    AppendDOM --> AnimateIn[""dshwvAnimateBubbleIn()""]

    sub: "Code Entity Mapping"
    Trigger -.->|"invokes"| CheckLimits
    CheckLimits -.->|"manages"| CreateNode
    EvictOld -.->|"removes node"| AppendDOM
```
Sources: `[assets/whale-widget.js:1-165]()`

---

## Weighted Random Choices & Asset Integration
To maintain conversational variety, the bubble system utilizes a weighted random choice algorithm for selecting dialogue strings, state-based reactions, and visual assets. Static asset paths—including animated feedback stickers like `[assets/bubble-money1.gif:1-1]()` and `[assets/bubble-petpet.gif:1-1]()`—are bound to specific weight distribution arrays. 

The selection logic evaluates current balance metrics, error states, or user interaction counts to index into custom probability tables before mounting the corresponding media node inside the active bubble DOM fragment.

```mermaid
graph TD
    StateEval[""dshwvEvaluateStateContext()""] --> CalcWeights[""dshwvComputeWeightedIndex()""]
    CalcWeights --> SelectAsset[""Selection: text / asset GIF""]
    SelectAsset -->|""Money Event""| AssetMoney[""assets/bubble-money1.gif""]
    SelectAsset -->|""Interaction Event""| AssetPet[""assets/bubble-petpet.gif""]
    AssetMoney --> MountBubble[""dshwvMountBubbleContent()""]
    AssetPet --> MountBubble

    sub: "Code Entity Mapping"
    StateEval -.->|"feeds"| CalcWeights
    CalcWeights -.->|"resolves URL"| SelectAsset
    AssetMoney -.->|"references"| MountBubble
    AssetPet -.->|"references"| MountBubble
```
Sources: `[assets/whale-widget.js:1-165](), [assets/bubble-money1.gif:1-1](), [assets/bubble-petpet.gif:1-1]()`

---

## Per-Line Styles, Fonts, and Inline Rendering
Bubbles support granular typographic and structural control via per-line style dictionaries. The rendering pipeline applies custom font scales, line-height constraints, and color overrides dynamically during DOM construction. 

Inline images and GIFs are wrapped in constrained flex containers to preserve aspect ratios while aligning cleanly with preceding text nodes. Style mutations are applied via inline CSS properties managed through helper utility bindings in `[assets/whale-widget.js:1-165]()`.

Sources: `[assets/whale-widget.js:1-165]()`

---

## Quick Edit UI & Click Sequences
The interaction model relies on precise pointer event orchestration (`pointerdown`, `pointerup`, `pointercancel`) coordinated with the Web Audio synthesis engine (`[assets/whale-widget.js:95-165]()`). 

When a user interacts with a bubble or the main widget, click sequences trigger quick-edit UI panels. These panels expose inline configuration options (such as token thresholds or display modes) without requiring navigation away from the main DSH chat workspace.

Sources: `[assets/whale-widget.js:95-165]()`

---

# Page: Sound & Custom Roles

# Sound & Custom Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/D1.mp3](assets/D1.mp3)
- [assets/D2.mp3](assets/D2.mp3)
- [assets/DSniang02.png](assets/DSniang02.png)
- [assets/DSniang1.png](assets/DSniang1.png)
- [assets/Ya1.mp3](assets/Ya1.mp3)
- [assets/Ya2.mp3](assets/Ya2.mp3)
- [assets/minecraft-exp-orb.wav](assets/minecraft-exp-orb.wav)
- [assets/rua.gif](assets/rua.gif)
- [assets/task-end-a.wav](assets/task-end-a.wav)

</details>



## Purpose and Scope
This section details the subsystem responsible for acoustic feedback (press/release clicks, task-end notifications) and visual customization (role skins, avatar uploads, animated GIFs) within the DeepSeek Balance Whale Widget. It covers the asset loading pipeline, audio fragment API integration, and skin registry mechanisms that allow users to personalize their runtime environment.

---

## 1. Sound Sets & Audio Fragment API

The widget incorporates an audio feedback layer designed to acknowledge user interactions—such as pointer press/release events, drag snapping, and asynchronous task completion—without disrupting the host environment. Audio samples are bundled as raw PCM WAV files (`assets/minecraft-exp-orb.wav` [assets/minecraft-exp-orb.wav:1-95](), `assets/task-end-a.wav` [assets/task-end-a.wav:1-1]()) and compressed MP3 fragments (`assets/D1.mp3` [assets/D1.mp3:1-14](), `assets/D2.mp3` [assets/D2.mp3:1-20](), `assets/Ya1.mp3` [assets/Ya1.mp3:1-33](), `assets/Ya2.mp3` [assets/Ya2.mp3:1-11]()).

```mermaid
graph TD
    UserAction["User Interaction (Press/Release/TaskEnd)"] -->|Triggers| AudioDispatcher["Audio Dispatcher API"]
    AudioDispatcher -->|Fetches Asset| WAVAsset["minecraft-exp-orb.wav"]
    AudioDispatcher -->|Fetches Asset| MP3Asset["task-end-a.wav / D1.mp3"]
    WAVAsset -->|Decodes & Plays| WebAudioAPI["Web Audio API Context"]
    MP3Asset -->|Decodes & Plays| HTML5Audio["HTML5 Audio Element"]
```
*Sources: `assets/minecraft-exp-orb.wav` [assets/minecraft-exp-orb.wav:1-95](), `assets/task-end-a.wav` [assets/task-end-a.wav:1-1](), `assets/D1.mp3` [assets/D1.mp3:1-14](), `assets/Ya1.mp3` [assets/Ya1.mp3:1-33]()*

### Audio Asset Inventory
| Asset File | Format | Primary Role | Source Reference |
| :--- | :--- | :--- | :--- |
| `minecraft-exp-orb.wav` | RIFF/WAV | Press / Release feedback click | [assets/minecraft-exp-orb.wav:1-95]() |
| `task-end-a.wav` | RIFF/WAV | Turn completion notification | [assets/task-end-a.wav:1-1]() |
| `D1.mp3` / `D2.mp3` | MPEG Audio | Alternate interaction cues | [assets/D1.mp3:1-14](), [assets/D2.mp3:1-20]() |
| `Ya1.mp3` / `Ya2.mp3` | MPEG Audio | Secondary notification fragments | [assets/Ya1.mp3:1-33](), [assets/Ya2.mp3:1-11]() |

*Sources: `assets/minecraft-exp-orb.wav` [assets/minecraft-exp-orb.wav:1-95](), `assets/task-end-a.wav` [assets/task-end-a.wav:1-1](), `assets/D1.mp3` [assets/D1.mp3:1-14](), `assets/D2.mp3` [assets/D2.mp3:1-20](), `assets/Ya1.mp3` [assets/Ya1.mp3:1-33](), `assets/Ya2.mp3` [assets/Ya2.mp3:1-11]()*

---

## 2. Custom Role & Skin Registry

The host plugin provides endpoint routes (`/dsh-whale/roles`) that manage custom user roles and visual skins. The frontend runtime (`assets/whale-widget.js`) queries this registry to apply active skin parameters, typography overrides, and associated avatars.

### State Synchronization
1. **Registry Fetching**: Upon initialization, the widget queries the host plugin's storage ledger for available role profiles.
2. **Skin Application**: Active skin attributes dynamically mutate the root container class list (`.dshwv-root`) and inject scoped CSS variables.
3. **Fallback Handling**: If a custom role lacks local assets, default fallback avatars (`DSniang02.png`) are loaded.

*Sources: `assets/whale-widget.js`, `lib/index.js`*

---

## 3. Avatar Uploads & Asset Management

Users can assign custom avatars and animated sequences to specific roles. The asset pipeline processes uploaded image binaries, supporting static formats (`DSniang02.png` [assets/DSniang02.png:1-40](), `DSniang1.png` [assets/DSniang1.png:1-40]()) as well as animated sequences (`rua.gif` [assets/rua.gif:1-40]()).

```mermaid
graph TD
    UploadReq["Avatar Upload Request"] -->|Multipart Form| HostRouter["lib/index.js HTTP Handler"]
    HostRouter -->|Validates & Sanitizes| AssetStorage["DSH_HOME State Directory"]
    AssetStorage -->|Serves Asset| WidgetDOM["assets/whale-widget.js DOM Node"]
    WidgetDOM -->|Renders PNG/GIF| RenderView["Active Whale Avatar View"]
```
*Sources: `assets/DSniang02.png` [assets/DSniang02.png:1-40](), `assets/DSniang1.png` [assets/DSniang1.png:1-40](), `assets/rua.gif` [assets/rua.gif:1-40](), `lib/index.js`*

### Avatar Asset Breakdown
* **Static Avatars**: `DSniang02.png` [assets/DSniang02.png:1-40]() and `DSniang1.png` [assets/DSniang1.png:1-40]() provide high-resolution PNG textures with embedded sRGB color profiles.
* **Animated Sequences**: `rua.gif` [assets/rua.gif:1-40]() utilizes NETSCAPE2.0 looping extensions to render animated reaction frames during active token generation.

*Sources: `assets/DSniang02.png` [assets/DSniang02.png:1-40](), `assets/DSniang1.png` [assets/DSniang1.png:1-40](), `assets/rua.gif` [assets/rua.gif:1-40]()*

---

# Page: Project Operations

# Project Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [PROVENANCE.md](PROVENANCE.md)

</details>



## Purpose and Scope

This page provides a high-level overview of release management, CI/CD automation, licensing scope, and asset governance for the `DeepSeek-Balance-Whale-Widget` codebase. 

As a parent page, it summarizes the operational workflows and governance policies while deferring detailed technical specifications to its child pages.

Sources: [.github/workflows/publish.yml:1-124](), [PROVENANCE.md:1-35]()

---

## CI/CD: npm Publish Workflow

The automated release pipeline is driven by GitHub Actions through `.github/workflows/publish.yml` [.github/workflows/publish.yml:1-124](). Triggered on pushes to the `main` branch or via manual workflow dispatch [.github/workflows/publish.yml:8-11], the pipeline uses OIDC trusted publishing to securely authenticate with the npm registry without storing long-lived tokens [.github/workflows/publish.yml:37-48]. 

Before publishing, the workflow queries the npm registry to verify if the version specified in `package.json` already exists [.github/workflows/publish.yml:54-65]. If unreleased, it publishes the package [.github/workflows/publish.yml:67-72], computes a structured changelog by extracting merged pull requests since the previous tag [.github/workflows/publish.yml:75-108], and idempotently creates a matching GitHub Release [.github/workflows/publish.yml:111-124].

```mermaid
graph TD
    A["PushToMain"] --> B["publish.yml (GitHub Actions)"]
    B --> C["CheckNpmVersion (.github/workflows/publish.yml:54-65)"]
    C -->|Not Published| D["PublishToNpm (.github/workflows/publish.yml:67-72)"]
    C -->|Not Published| E["BuildChangelog (.github/workflows/publish.yml:75-108)"]
    E --> F["CreateGitHubRelease (.github/workflows/publish.yml:111-124)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 5.1: CI/CD Pipeline Execution Flow.*

For detailed configuration, OIDC setup, and changelog diffing scripts, see [CI/CD: npm Publish Workflow](#5.1).

Sources: [.github/workflows/publish.yml:1-124]()

---

## Licensing, Provenance & Asset Hygiene

The repository enforces a clear boundary between source code and binary or graphical assets [PROVENANCE.md:1-11](). All source code files, configuration patches, and documentation are distributed under the MIT license, whereas multimedia assets located in `assets/` are provided on an as-is basis [PROVENANCE.md:9-10]().

To maintain security and asset hygiene, all packaged PNG assets undergo a metadata stripping pipeline that removes embedded EXIF and text chunks (`eXIf`, `iTXt`, `tEXt`, `zTXt`) while preserving rendering integrity (`IHDR`, `IDAT`, `IEND`) [PROVENANCE.md:26-32](). A straightforward takedown and review workflow handles copyright or licensing inquiries [PROVENANCE.md:33-35]().

```mermaid
graph TD
    A["RepositoryRoot"] --> B["SourceCode (lib/, cordis.patch.yml)"]
    B --> C["MIT License (PROVENANCE.md:9)"]
    A --> D["BinaryAssets (assets/**)"]
    D --> E["As-Is Distribution (PROVENANCE.md:10)"]
    D --> F["MetadataStrippingPipeline (PROVENANCE.md:28)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 5.2: Asset and Licensing Governance Model.*

For full details regarding license boundaries, provenance tables, and the asset scrubbing pipeline, see [Licensing, Provenance & Asset Hygiene](#5.2).

Sources: [PROVENANCE.md:1-35]()

---

# Page: CI/CD: npm Publish Workflow

# CI/CD: npm Publish Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



This page documents the continuous integration and deployment (CI/CD) pipeline implemented in `[.github/workflows/publish.yml]()`. The workflow automates publishing the `dsh-whale-widget` package to the npm registry, generating structured release notes from merged pull requests, and creating idempotent GitHub Releases using OpenID Connect (OIDC) trusted publishing.

---

## 1. Workflow Triggers and Concurrency

The publishing workflow is event-driven, triggering automatically whenever commits are pushed to the `main` branch or when manually invoked via `workflow_dispatch` `[.github/workflows/publish.yml:8-11]()`. 

To prevent concurrent execution conflicts from rapid successive pushes, a concurrency group `npm-publish` is enforced with `cancel-in-progress: false` `[.github/workflows/publish.yml:13-17]()`.

```mermaid
graph TD
  A["Push to main branch"] --> C["GitHub Actions: publish.yml"]
  B["workflow_dispatch"] --> C
  C --> D["Concurrency Group: npm-publish"]
  D --> E["Job: publish (ubuntu-latest)"]

  sub: "Sources: [.github/workflows/publish.yml:8-17]()"
```
Sources: `[.github/workflows/publish.yml:8-17]()`

---

## 2. OIDC Trusted Publishing & Environment Setup

Modern npm publishing requires secure authentication without hardcoded long-lived tokens. The workflow checks out the repository with full history (`fetch-depth: 0`) to support git-tag comparisons for changelogs `[.github/workflows/publish.yml:26-29]()`. It sets up Node.js 22.x and upgrades `npm` to `>= 11.5.1`, which is required for native OIDC Trusted Publishing support (`[.github/workflows/publish.yml:31-40]`).

```mermaid
sequenceDiagram
  autonumber
  participant GH as "GitHub Actions Runner"
  participant NPM as "npm Registry"
  participant OIDC as "GitHub OIDC Provider"

  GH->>GH: "Setup Node.js 22.x & Upgrade npm"
  GH->>GH: "Clean _authToken from .npmrc"
  GH->>NPM: "npm publish (OIDC Token Exchange)"
  NPM->>OIDC: "Verify GitHub ID Token"
  OIDC-->>NPM: "Issue Temporary Publishing Rights"
  NPM-->>GH: "Package Published Successfully"

  sub: "Sources: [.github/workflows/publish.yml:31-49]()"
```
Sources: `[.github/workflows/publish.yml:31-49]()`

Additionally, the workflow strips any legacy `_authToken` configurations from `.npmrc` to ensure the registry authenticates via GitHub's OIDC `id-token` provider (`[.github/workflows/publish.yml:43-48]`).

---

## 3. Version Existence Check & Idempotency

Before attempting publication, the job reads the current package version from `package.json` and queries the public npm registry (`[.github/workflows/publish.yml:54-65]()`).

* **Registry Query**: Sends an HTTP `GET` request via `curl` to `https://registry.npmjs.org/dsh-whale-widget/${VERSION}` `[.github/workflows/publish.yml:58]()`.
* **Branching Logic**: If the HTTP response status code is `200`, `exists=true` is set, skipping the publish step to prevent workflow failures from duplicate version uploads (`[.github/workflows/publish.yml:59-65]`).

Sources: `[.github/workflows/publish.yml:54-65]()`

---

## 4. Changelog Generation & PR Aggregation

If the version does not yet exist on npm, the workflow constructs release notes by querying merged pull requests since the previous Git tag (`[.github/workflows/publish.yml:74-109]()`).

```mermaid
graph TD
  A["Get package.json version"] --> B["Find previous git tag: PREV_TAG"]
  B --> C{"PREV_TAG exists?"}
  C -- "Yes" --> D["Extract commit timestamp SINCE tag"]
  C -- "No" --> E["Fallback SINCE=0 (All PRs)"]
  D --> F["Query GitHub CLI: gh pr list --state merged"]
  E --> F
  F --> G["Filter & Sort via jq"]
  G --> H["Generate pr_lines.md & release_notes.md"]

  sub: "Sources: [.github/workflows/publish.yml:74-109]()"
```
Sources: `[.github/workflows/publish.yml:74-109]()`

1. **Tag Discovery**: `git describe --tags --abbrev=0` identifies the previous release tag (`[.github/workflows/publish.yml:82]()`).
2. **Timestamp Evaluation**: Uses Unix timestamps (`git log -1 --format=%ct`) to compare merge dates accurately across timezones (`[.github/workflows/publish.yml:84-90]()`).
3. **PR Filtering**: Utilizes `gh pr list` alongside `jq` to filter merged pull requests after `SINCE`, formatting them into markdown link lists (`[.github/workflows/publish.yml:91-95]`).

---

## 5. Idempotent GitHub Release Creation

The final step creates a corresponding GitHub Release and git tag for the version (`[.github/workflows/publish.yml:110-124]()`). 

* **Idempotency Guard**: Checks whether `gh release view v${VERSION}` already exists. If it does, the workflow exits cleanly without failing (`[.github/workflows/publish.yml:117-120]()`).
* **Release Publication**: Executes `gh release create` using the generated `release_notes.md` file and pins it to the current commit SHA (`[.github/workflows/publish.yml:121-124]()`).

Sources: `[.github/workflows/publish.yml:110-124]()`

---

# Page: Licensing, Provenance & Asset Hygiene

# Licensing, Provenance & Asset Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [PROVENANCE.md](PROVENANCE.md)
- [assets/DSH2.png](assets/DSH2.png)

</details>



## Purpose & Scope
This page details the legal and structural boundaries governing the DeepSeek-Balance-Whale-Widget repository. It delineates the application of the MIT license to source code versus the "as-is" distribution model for multimedia assets in `assets/`. It also covers the PNG metadata stripping pipeline implemented to remove design tool footprints and the operational takedown workflow.

---

## 1. MIT License Scope vs. As-Is Asset Governance

The repository bifurcates its intellectual property governance into two distinct tiers: programmatic source code, patches, and documentation are licensed under the standard MIT License, whereas binary visual and audio assets in the `assets/` directory are provided strictly on an as-is basis without sublicensing rights `[PROVENANCE.md:1-13]()`.

The legal framework is established by the root `LICENSE` file `[LICENSE:1-21]()` in conjunction with the provenance ledger `[PROVENANCE.md:1-13]()`. 

| Repository Component Path | Governance Tier | Terms & Conditions |
| :--- | :--- | :--- |
| `lib/`, `cordis.patch.yml`, `package.json`, Documentation | **MIT License** | Permissive use, modification, distribution, and commercial use under copyright notice `[PROVENANCE.md:9-9]()` |
| `assets/**` (Images, GIFs, Audio) | **As-Is / Non-MIT** | Included for runtime widget execution only; no sublicensing rights or originality claims granted `[PROVENANCE.md:10-10]()` |

```mermaid
graph TD
    Repo["Repository Root"] --> CodeScope["Source Code Tier"]
    Repo --> AssetScope["Asset Tier"]

    CodeScope --> LibCode["lib/index.js & lib/accounting.mjs"]
    CodeScope --> PatchFiles["cordis.patch.yml"]
    CodeScope --> Manifest["package.json"]
    CodeScope --> LicenseFile["LICENSE"]

    AssetScope --> WhalePng["assets/DSniang1.png"]
    AssetScope --> BannerPng["assets/DSH2.png"]
    AssetScope --> AudioFiles["assets/Ya1.mp3 & task-end-a.wav"]

    LicenseFile -->|Applies MIT to| CodeScope
    ProvenanceFile["PROVENANCE.md"] -->|Restricts| AssetScope

    sub5["Sources: PROVENANCE.md, LICENSE"]
```
*Sources: [LICENSE:1-21](), [PROVENANCE.md:1-13]()*

---

## 2. Asset Provenance Registry & Lineage

Multimedia assets packaged with the widget have distinct origins, ranging from AI-generated visual elements to manually composed UI banners and audio fragments `[PROVENANCE.md:14-25]`. Because the exact training provenance or third-party origins of certain generation pipelines cannot be cryptographically verified, they are documented explicitly rather than subjected to unprovable licensing claims `[PROVENANCE.md:11-12]()`.

The registry of primary assets includes:
* **`DSniang1.png`**: The core floating whale character (speech bubbles are rendered programmatically by the DOM runtime), generated via AI tools and post-processed via manual selection and cropping `[PROVENANCE.md:18-18]()`.
* **`DSniang02.png`**: Fallback full-image asset maintained for backward compatibility with legacy manual installation paths `[PROVENANCE.md:19-19]()`.
* **`DSH2.png`**: The primary repository banner used in the project README, created and designed directly by the maintainer `[PROVENANCE.md:20-20]()`.
* **`rua.gif` & `bubble-petpet.gif`**: Interactive animated reaction assets utilized by the frontend widget `[PROVENANCE.md:21-21]()`.
* **`Ya1.mp3` / `Ya2.mp3` & `D1.mp3` / `D2.mp3`**: Tactile sound effects triggered during mouse press and release event loops `[PROVENANCE.md:23-23]()`.
* **`minecraft-exp-orb.wav` & `task-end-a.wav`**: Audio telemetry indicators fired upon background task completion events `[PROVENANCE.md:24-24]()`.

*Sources: [PROVENANCE.md:14-25]*

---

## 3. PNG Metadata Stripping Pipeline

To safeguard user privacy and eliminate design tool footprints (such as embedded XMP attribution blocks, author IDs, template strings, and third-party brand metadata), a strict asset hygiene pipeline is enforced for all bundled PNG binaries `[PROVENANCE.md:26-32]()`.

Starting from version `0.3.1`, all distributed PNG files (such as `assets/DSH2.png` and `assets/DSniang1.png`) undergo metadata sanitization. The pipeline strips non-essential ancillary chunks—including `eXIf`, `iTXt`, `tEXt`, and `zTXt`—while strictly preserving critical structural chunks required for correct image decoding (`IHDR`, `sRGB`, `gAMA`, `pHYs`, `IDAT`, and `IEND`) `[PROVENANCE.md:26-28]()`. Because pixel data (`IDAT`) remains untouched, visual fidelity is fully maintained while eliminating latent metadata traces `[PROVENANCE.md:30-32]`.

```mermaid
graph TD
    RawAsset["Raw PNG File: assets/DSH2.png"] --> ChunkParser["Chunk Parser Pipeline"]

    ChunkParser --> Critical["Critical Chunks Retained"]
    ChunkParser --> Ancillary["Ancillary Chunks Filtered"]

    Critical --> IHDR["IHDR Chunk"]
    Critical --> sRGB["sRGB Chunk"]
    Critical --> gAMA["gAMA Chunk"]
    Critical --> pHYs["pHYs Chunk"]
    Critical --> IDAT["IDAT Chunk Pixel Data"]
    Critical --> IEND["IEND Chunk"]

    Ancillary --> EXIF["eXIf / XMP Blocks"]
    Ancillary --> TextBlocks["tEXt / iTXt / zTXt Metadata"]

    EXIF --> Discard["Discarded / Stripped"]
    TextBlocks --> Discard

    IHDR --> CleanOutput["Sanitized Production Asset"]
    IDAT --> CleanOutput

    sub5["Sources: PROVENANCE.md, assets/DSH2.png"]
```
*Sources: [PROVENANCE.md:26-32](), [assets/DSH2.png:1-30]*

---

## 4. Takedown & Rights Assertion Workflow

The project maintains an open-door policy for intellectual property claims regarding files located within the `assets/` directory `[PROVENANCE.md:33-35]()`. 

If a copyright or rights holder identifies an asset that infringes upon their protected work, the designated resolution workflow is:
1. **Issue Creation**: The claimant opens an issue on the public GitHub repository specifying the exact target filename under `assets/` and the legal or factual basis for the claim `[PROVENANCE.md:33-34]()`.
2. **Verification & Action**: Maintainers review the claim against the provenance registry and execute an immediate replacement or removal upon verification, without imposing administrative hurdles or conditions `[PROVENANCE.md:34-35]()`.
3. **Alternative Contributions**: The project welcomes community-submitted replacement assets that carry clear, unencumbered, open-source distribution rights `[PROVENANCE.md:35-35]()`.

*Sources: [PROVENANCE.md:33-36]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/accounting.mjs](lib/accounting.mjs)
- [lib/index.js](lib/index.js)
- [whale-widget-prompt.md](whale-widget-prompt.md)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical glossary of domain-specific terms, architectural concepts, accounting algorithms, and frontend interaction mechanics implemented in the `dsh-whale-widget` codebase. Each entry details the underlying implementation, state representation, data flow, and exact file pointers to facilitate maintenance and code navigation.

---

## 1. Core Environment and Packaging Terms

### DSH_HOME
The root state directory utilized by DeepSeek Harness and the widget plugin to persist configuration files, custom roles, audio assets, and usage ledgers (`lib/index.js:22`). Because `node_modules` may be read-only or purged during updates, `DSH_HOME` (defaulting to `process.env.DSH_HOME || os.homedir() + '/.dsh'`) acts as the stable storage path for runtime files such as `.dshw-size.json`, `roles.json`, and usage ledgers (`lib/index.js:22-42`).
Sources: `lib/index.js:16-42`

### cordis.patch.yml
The declarative mounting manifest utilized by the Cordis plugin dependency injection engine within DeepSeek Harness (`README.md:107-109`). It registers the host bundle plugin (`dsh-whale-widget`) into the web interface context tree without requiring manual script injection (`whale-widget-prompt.md:27-28`).
Sources: `README.md:107-109`, `whale-widget-prompt.md:24-30`

### soundSet
A registered sound configuration defining the audio assets played upon interaction events such as button presses and releases (`lib/index.js:44-47`). Builtin sound sets include `duck` (Little Yellow Duck) and `fx1` (Sound Effect 1), mapping press and release triggers to specific audio buffers (`lib/index.js:44-47`). Users can also configure custom audio groups backed by user-imported WAV/MP3 fragments (`README.md:65-66`).
Sources: `lib/index.js:44-60`, `README.md:65-66`

---

## 2. Accounting and Ledger Engine Terms

### Ledger Mode (`usageMode = 'ledger'`)
An offline-first accounting mode where today's usage is calculated strictly by observing downstream drops in API account balance (`README.md:57-64`). Rather than relying on platform-specific usage tokens, `observeBalance` tracks balance reductions within the current Beijing calendar day, ignoring increases (such as recharges or grants) to compute exact cumulative consumption (`lib/accounting.mjs:70-117`).
Sources: `README.md:57-64`, `lib/accounting.mjs:70-117`, `whale-widget-prompt.md:57-64`

### Token Mode (`usageMode = 'token'`)
A real-time accounting mode that queries the platform usage API using a session token (`DEEPSEEK_PLATFORM_TOKEN`) and multiplies consumed token counts (cache hits, cache misses, and output tokens) against peak/valley pricing tier tables (`whale-widget-prompt.md:66-74`).
Sources: `README.md:66`, `whale-widget-prompt.md:66-74`

### Peak/Valley Pricing
A time-of-day pricing model applied in Token Mode and per-turn cost calculations (`README.md:32, 69-72`). Peak hours are defined as weekdays from 9:00–12:00 and 14:00–18:00 Beijing Time, with weekends operating entirely at valley rates as of August 23, 2026 (`README.md:32`, `whale-widget-prompt.md:69-72`). Different unit prices are assessed for cache-hit inputs, cache-miss inputs, and outputs depending on the active time bucket (`whale-widget-prompt.md:69-72`).
Sources: `README.md:32`, `whale-widget-prompt.md:69-72`

### Balance Correction (`reconcileBalance`)
A reconciliation mechanism that allows users to adjust observed consumption by inputting cumulative account to-date figures (`lib/accounting.mjs:132-167`). When invoked, `reconcileBalance` calculates adjustments, logs the revision history (capped at 50 entries), and updates the daily summary status (`lib/accounting.mjs:144-167`).
Sources: `lib/accounting.mjs:132-167`

### Book / Scope
Logical partitioning structures within the accounting ledger (`lib/accounting.mjs:32-36, 76`). A `scope` identifies a distinct account or credential namespace, while a `book` (`currentBook`) maintains currency specifications and daily accounting records (`lib/accounting.mjs:32-36, 76`). The composite key `scope-currency` forms the active accounting context (`lib/accounting.mjs:76-78`).
Sources: `lib/accounting.mjs:32-38, 70-78`

### Revision (`revisionOf`)
An optimistic concurrency control token used to prevent conflicting ledger adjustments (`lib/accounting.mjs:44-47, 138-142`). The `revisionOf` function constructs a colon-delimited string representing the active book, day, opening/closing state, and revision counter (`lib/accounting.mjs:44-47`). `reconcileBalance` verifies this revision hash and throws a `409 Conflict` error if the ledger was modified concurrently (`lib/accounting.mjs:138-142`).
Sources: `lib/accounting.mjs:44-47, 138-142`

### Diagram: Accounting State Space to Code Entities
The following diagram maps the conceptual accounting operations to their corresponding functions and data structures in `lib/accounting.mjs`.

```mermaid
graph TD
    A[""Natural Language: Balance Snapshot""] --> B["observeBalance(ledger, snapshot)" ]
    B --> C["currentBook(ledger)" ]
    C --> D["balanceSummary(ledger, day)" ]
    D --> E["observedAmount(row)" ]
    
    F[""Natural Language: User Correction""] --> G["reconcileBalance(ledger, input)" ]
    G --> H["revisionOf(ledger, row)" ]
    H -->|Match| I["Apply Correction & Log" ]
    H -->|Mismatch| J["Throw 409 Conflict Error" ]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `lib/accounting.mjs:32-167`

---

## 3. Session Tracking and Frontend Interaction Terms

### turnAggs (Per-Turn Cost Aggregation)
The event-driven aggregation mechanism that listens to session event streams (`ctx.on('session/event', ...)`), captures assistant message token usage (`assistant/message`), aggregates usage per conversation turn (`turn`), and calculates costs upon completion (`turn/end`) (`README.md:29`, `whale-widget-prompt.md:75-81`). Results are stored in memory and served via `/dsh-whale/last-turn.json` (`whale-widget-prompt.md:42, 75-81`).
Sources: `README.md:29`, `whale-widget-prompt.md:75-81`

### Codex Scan
A local file inspection routine that scans local Codex session logs (`$CODEX_HOME/sessions/YYYY/MM/DD/rollout-*.jsonl`) to accumulate token usage without external API requests (`README.md:97-98`). It computes incremental token differences using `total_token_usage` metrics and caches aggregates in `$DSH_HOME/.dshw-codex.json` (`README.md:97-98`).
Sources: `README.md:97-98`

### Bubble Module (`bubbleOn`)
A modular layout engine that constructs chat bubbles using rows, item limits, weighted random choices, inline images, and placeholder variables (`README.md:46-54`). Bubbles can contain text, hyperlinks, random statements, and dynamic values (such as `{cost}`, `{balance}`, or `{today}`) (`README.md:46-54`, `whale-widget-prompt.md:85`).
Sources: `README.md:46-54`, `whale-widget-prompt.md:85`

### Q-bounce
A physical spring-damping animation effect applied to the widget body (`.dshwv-body`) when clicked or pressed (`README.md:37`, `whale-widget-prompt.md:20, 93`). It scales the container while keeping baseline coordinates fixed, mimicking a squishy toy interaction (`README.md:37`).
Sources: `README.md:37`, `whale-widget-prompt.md:20, 93`

### Snap
The edge-docking behavior that positions the widget root container (`.dshwv-root`) against screen boundaries (`README.md:35`, `whale-widget-prompt.md:20`). Snap parameters support proportional or pixel offsets, corner combinations, and horizontal mirroring (`.dshwv-root` flips horizontally when docked to the left edge) (`README.md:35`).
Sources: `README.md:35`, `whale-widget-prompt.md:20`

### Diagram: Frontend Interaction Space to Code Entities
The following diagram connects user interaction behaviors in the browser runtime to their underlying DOM classes and server route endpoints defined in `lib/index.js` and `assets/whale-widget.js`.

```mermaid
graph TD
    A[""User Interaction: Click / Drag / Snap""] --> B[".dshwv-root (Snapping & Mirroring)" ]
    A --> C[".dshwv-body (Q-bounce Effect)" ]
    A --> D["Menu & Settings Action" ]
    
    D --> E["GET / PUT /dsh-whale/size.json" ]
    D --> F["GET /dsh-whale/sound/press.mp3" ]
    
    G[""Session Event Stream""] --> H["ctx.on('session/event')" ]
    H --> I["Turn Cost Calculation" ]
    I --> J["GET /dsh-whale/last-turn.json" ]
    J --> K[".dshwv-bubble (Cost Popup Rendering)" ]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `lib/index.js:44-47`, `README.md:35-38`, `whale-widget-prompt.md:38-47, 75-83`