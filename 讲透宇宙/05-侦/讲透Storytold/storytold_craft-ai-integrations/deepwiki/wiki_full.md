# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [docs/LAYOUT.md](docs/LAYOUT.md)
- [docs/STATUS.md](docs/STATUS.md)

</details>



## Purpose and Scope

The `craft-ai-integrations` workspace provides a shared AI integration layer for all Craft applications [README.md:3-7](). Its primary objective is to allow a user to configure a tool and its associated model once—either centrally in the launcher or natively within any participating app—so that every app equipped with that tool can utilize it without repetitive setup [README.md:3-6](). 

The repository functions as the runtime half of the Craft AI layer, housing provider adapters, secret storage backends, the app-facing client, local execution runtimes, and theme-neutral user interface widgets [README.md:9-10]().

Sources: [README.md:1-17]()

---

## High-Level Architecture

The architecture separates core data structures from transport mechanisms, state management, and provider-specific adapters. The system links applications to underlying models through a centralized client and a set of shared registries.

```mermaid
graph TD
  subgraph "Natural Language Space: App Integration"
    A["Craft App"] --> B["Client Integration Layer"]
  end

  subgraph "Code Entity Space: Core & Client"
    B --> C["AiClient (crates/ai-client/src/client.rs)"]
    C --> D["ToolDesk (crates/ai-client/src/tools.rs)"]
    C --> E["ConnectionManager (crates/ai-client/src/manage.rs)"]
    C --> F["ProviderFactory (crates/ai-client/src/factory.rs)"]
  end

  subgraph "Code Entity Space: Adapters & Native"
    F --> G["AiOpenAiAdapter (crates/ai-openai)"]
    F --> H["AiComfyUiAdapter (crates/ai-comfyui)"]
    E --> I["SharedStore & SecretStore (crates/ai-native)"]
  end

  classDef default stroke:#000,fill:#fff,color:#000;
```
Sources: [README.md:9-15](), [crates/ai-client/src/lib.rs:60-68]()

---

## Crate Map and Workspace Layout

The workspace is organized into a collection of specialized crates under the `crates/` directory [README.md:19-36](). These crates maintain strict boundaries regarding I/O safety, async runtimes, and target architectures (such as `wasm32-unknown-unknown` compatibility for core domain models) [README.md:23]().

| Crate Name | Primary Role & Scope |
| --- | --- |
| `craft-ai-core` | Data models, capabilities, and the abstract `Provider` trait. Serde-only with no I/O or async runtime dependencies [README.md:23](). |
| `craft-ai-native` | Desktop-specific storage: OS keychain, passphrase-encrypted files, environment variables, locked atomic shared store writer [README.md:24](). |
| `craft-ai-client` | App-facing client coordinator managing `AiClient`, `ToolDesk`, `ConnectionManager`, and the `ProviderFactory` registry [README.md:25](). |
| `craft-ai-features` | Wasm-safe tool catalogue defining tool locations, hardware requirements, and recipe sources [README.md:26](). |
| `craft-ai-http` | Centralized TLS configuration enforcing platform certificate checks across all hosted calls and downloads [README.md:27](). |
| `craft-ai-media` | Local ephemeral caching and verification for hosted media links [README.md:28](). |
| `craft-ai-openai` & Siblings | Provider adapters including `craft-ai-openai`, `craft-ai-bfl`, `craft-ai-vertex`, `craft-ai-seedance`, `craft-ai-artcraft`, and `craft-ai-declarative` [README.md:29-31](). |
| `craft-ai-comfyui` & `craft-ai-sam3` | Local ComfyUI workflow management and SAM 3 segmentation bindings [README.md:32](). |
| `craft-ai-engine` | Local execution runner contract, registry, and generic local model provider [README.md:33](). |
| `craft-ai-comfy-env` | Discovery, model file inventory, and downloader for existing ComfyUI Desktop installations [README.md:34](). |
| `craft-ai-egui` | Theme-neutral `egui` widgets for statuses, model pickers, consent prompts, and connection panels [README.md:35](). |

For a detailed walk-through of the directory structure and app-facing boundaries, see [Workspace Layout and Crate Map](#1.1).

Sources: [README.md:19-36](), [docs/LAYOUT.md:10-18]()

---

## Application Execution Lifecycle

Applications interact with the AI integration layer through a well-defined lifecycle managed by `AiClient` [crates/ai-client/src/lib.rs:3-6](). Every feature invocation flows through status verification, execution planning, user consent validation, job initiation, and asynchronous polling [crates/ai-client/src/lib.rs:3-6]().

```mermaid
graph TD
  subgraph "Natural Language Space: Execution Flow"
    NL1["Check if Role is Available"] --> NL2["Plan Request Payload"]
    NL2 --> NL3["Verify User Consent"]
    NL3 --> NL4["Start Execution Job"]
    NL4 --> NL5["Poll Job Progress"]
  end

  subgraph "Code Entity Space: AiClient Lifecycle"
    NL1 -->|Calls| CE1["AiClient::status (crates/ai-client/src/client.rs)"]
    NL2 -->|Calls| CE2["AiClient::plan (crates/ai-client/src/client.rs)"]
    NL3 -->|Checks| CE3["Plan::needs_consent / ConsentLedger"]
    NL4 -->|Calls| CE4["AiClient::start (crates/ai-client/src/client.rs)"]
    NL5 -->|Returns| CE5["Job / Finished (crates/ai-client/src/client.rs)"]
  end

  classDef default stroke:#000,fill:#fff,color:#000;
```

For step-by-step integration guides and concrete examples, see [Getting Started and Integration Guide](#1.2).

Sources: [crates/ai-client/src/lib.rs:3-33](), [crates/ai-client/src/client.rs]()

---

## Project Status and Platform Contract

The workspace explicitly segregates features based on their verification tier: components tested against local scripted servers versus those executed live or unverified [docs/STATUS.md:3-6](). Adopting parties must review the platform contract to understand safety limitations, threading models, and security boundaries.

For current implementation matrices, verified versus live-tested boundaries, and adoption guidelines, see [Project Status and Platform Contract](#1.3).

Sources: [docs/STATUS.md:1-24](), [README.md:62-71]()

---

# Page: Workspace Layout and Crate Map

# Workspace Layout and Crate Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/ai-artcraft/Cargo.toml](crates/ai-artcraft/Cargo.toml)
- [crates/ai-client/Cargo.toml](crates/ai-client/Cargo.toml)
- [crates/ai-media/Cargo.toml](crates/ai-media/Cargo.toml)
- [crates/ai-openai/Cargo.toml](crates/ai-openai/Cargo.toml)
- [docs/LAYOUT.md](docs/LAYOUT.md)

</details>



## Purpose and Scope

This section outlines the directory structure, crate organization, and architectural boundaries of the `craft-ai-integrations` workspace (`Cargo.toml:1-3`). The workspace acts as the shared runtime layer for Craft applications, providing unified management of AI connections, models, tool-to-model bindings, model pickers, consent ledgers, and execution jobs (`README.md:3-7`, `docs/LAYOUT.md:1-6`). Applications retain control over their specific user interfaces while delegating backend operations and protocol handling to these shared crates (`README.md:5-6`).

Sources: `README.md:1-18`, `Cargo.toml:1-4`, `docs/LAYOUT.md:1-7`

---

## Crate Taxonomy and Functional Groupings

The workspace is organized into a flat `crates/` directory layout containing specialized modules (`docs/LAYOUT.md:10-21`). Every crate enforces strict workspace-level rules: Rust edition 2024, dual licensing (`MIT OR Apache-2.0`), forbidden `unsafe` code, and explicit denial of `unwrap`, `expect`, and `panic` in library entry points (`README.md:16-17`, `Cargo.toml:5-19`).

| Functional Group | Crates | Primary Responsibility |
|---|---|---|
| **Core** | `craft-ai-core`, `craft-ai-native`, `craft-ai-client`, `craft-ai-features` | Wasm-safe data models, provider traits, secret stores, shared file storage, consent/history ledgers, and the app-facing client interface (`README.md:23-26`, `docs/LAYOUT.md:12`). |
| **Adapters** | `craft-ai-openai`, `craft-ai-bfl`, `craft-ai-vertex`, `craft-ai-artcraft`, `craft-ai-seedance`, `craft-ai-comfyui`, `craft-ai-sam3`, `craft-ai-declarative` | Protocol-specific adapters mapping external and local provider APIs into unified request structures registered via `ProviderFactory` (`README.md:29-32`, `docs/LAYOUT.md:13`). |
| **HTTP Layer** | `craft-ai-http` | Centralized TLS configuration, certificate validation, and environment proxy behaviors enforced across all network calls (`README.md:27`, `docs/LAYOUT.md:14`). |
| **Engines** | `craft-ai-engine` | Local model runners, execution registries, and unified bridging for executing models directly on local hardware (`README.md:33`, `docs/LAYOUT.md:15`). |
| **Local Runtime** | `craft-ai-comfy-env`, `craft-ai-media` | ComfyUI installation discovery, model downloading with checksum validation, node pack inventory, and durable local media copies (`README.md:28,34`, `docs/LAYOUT.md:16`). |
| **Widgets** | `craft-ai-egui` | Theme-neutral `egui` components (status indicators, model pickers, consent prompts, job progress bars, connection panels) (`README.md:35`, `docs/LAYOUT.md:17`). |

Sources: `README.md:16-36`, `Cargo.toml:1-19`, `docs/LAYOUT.md:10-18`

---

## Diagram: Workspace Crate Map and Dependencies

The following diagram bridges system architectural concepts to specific workspace code entities, mapping functional groups to their respective crates and dependency flows.

```mermaid
graph TD
    sub-core["Core Domain & Client"]
        Core["craft-ai-core"]
        Native["craft-ai-native"]
        Client["craft-ai-client"]
        Features["craft-ai-features"]
    end

    sub-adapters["Provider Adapters"]
        OpenAI["craft-ai-openai"]
        BFL["craft-ai-bfl"]
        Vertex["craft-ai-vertex"]
        Comfy["craft-ai-comfyui"]
        Decl["craft-ai-declarative"]
    end

    sub-runtime["Runtime & Utilities"]
        HTTP["craft-ai-http"]
        Media["craft-ai-media"]
        Engine["craft-ai-engine"]
        ComfyEnv["craft-ai-comfy-env"]
        Egui["craft-ai-egui"]
    end

    Client --> Core
    Client --> Native
    Client --> Features
    Client --> OpenAI
    Client --> BFL
    Client --> Vertex
    Client --> Comfy
    Client --> Decl
    Client --> Engine
    Client --> Media
    Client --> ComfyEnv

    OpenAI --> HTTP
    BFL --> HTTP
    Vertex --> HTTP
    Media --> HTTP
    ComfyEnv --> HTTP
```

Sources: `README.md:21-36`, `crates/ai-client/Cargo.toml:11-26`, `docs/LAYOUT.md:10-18`

---

## App-Facing Boundaries and Integration Contract

The shared layer interacts with host applications exclusively through well-defined boundaries. Applications are identified via an `AppId` string and interact with the integration layer using client operations exposed by `craft-ai-client` (`README.md:25`, `docs/LAYOUT.md:34-47`). 

1. **Role Declaration**: Applications declare requirements using tool identifiers associated with catalog features (e.g., `select-subject`) (`docs/LAYOUT.md:39-40`).
2. **Status Checking**: Applications query `AiClient::status` to determine if a tool is ready, unconfigured, or missing a model, ensuring UI elements like prompt bars or action buttons are appropriately enabled or greyed out (`docs/LAYOUT.md:41-42`).
3. **Global vs Local Bindings**: User choices affecting the entire suite are managed through `ToolDesk::choose`, while individual application overrides are configured via `AiClient::bind` (`docs/LAYOUT.md:45-47`).

Sources: `docs/LAYOUT.md:34-47`

---

## Diagram: App-to-Client Architecture and Data Flow

This diagram links conceptual application integration workflows to specific code APIs and modules within `craft-ai-client` and `craft-ai-core`.

```mermaid
graph TD
    AppCode["App Repository (e.g. PhotoCraft)"] -->|Calls| ClientAPI["craft-ai-client::AiClient"]
    
    sub-ai-client["craft-ai-client Crate"]
        ClientAPI -->|Resolves Role| ToolDesk["craft-ai-client::ToolDesk"]
        ClientAPI -->|Manages Secrets & Connections| ConnMgr["craft-ai-client::ConnectionManager"]
        ClientAPI -->|Dispatches Execution| Factory["craft-ai-client::ProviderFactory"]
    end

    sub-ai-core["craft-ai-core & native"]
        ToolDesk -->|Reads Shared Store| Store["craft-ai-native::shared"]
        ConnMgr -->|Fetches Keys| SecretStore["craft-ai-native::SecretStore"]
        Factory -->|Instantiates Adapters| ProviderTrait["craft-ai-core::Provider"]
    end
```

Sources: `README.md:21-36`, `crates/ai-client/Cargo.toml:11-26`, `docs/LAYOUT.md:10-18`

---

# Page: Getting Started and Integration Guide

# Getting Started and Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/examples/custom_tool.rs](crates/ai-client/examples/custom_tool.rs)
- [crates/ai-client/examples/live_openai.rs](crates/ai-client/examples/live_openai.rs)
- [crates/ai-client/tests/custom_tool_conformance.rs](crates/ai-client/tests/custom_tool_conformance.rs)
- [crates/ai-client/tests/flow.rs](crates/ai-client/tests/flow.rs)
- [crates/ai-client/tests/history.rs](crates/ai-client/tests/history.rs)
- [crates/ai-client/tests/support/describe_tool.rs](crates/ai-client/tests/support/describe_tool.rs)
- [crates/ai-client/tests/third_party_adoption.rs](crates/ai-client/tests/third_party_adoption.rs)
- [docs/ADOPT-A-TOOL.md](docs/ADOPT-A-TOOL.md)
- [docs/PLATFORM-CONTRACT.md](docs/PLATFORM-CONTRACT.md)

</details>



This guide details how an application integrates with `craft-ai-client`, declares custom roles and tools, initializes an `AiClient`, and executes the mandatory status, plan, consent, start, and poll lifecycle. All integration patterns are backed by test harnesses and runnable examples located in `crates/ai-client/examples/` and `crates/ai-client/tests/`.

Sources: `docs/ADOPT-A-TOOL.md:1-82()`, `docs/PLATFORM-CONTRACT.md:1-26()`

---

## 1. Client Initialization and Dependencies

An application depends on `craft-ai-client` to coordinate interactions between local/remote AI providers, stored credentials, and execution state. To construct an instance of `AiClient`, an application provides an `AppId`, a shared configuration backend (`SharedStore`), and a secret backend (`SecretStore`) [crates/ai-client/tests/flow.rs:130-132].

```rust
let client = AiClient::new(
    AppId::new("wordcraft").unwrap(),
    shared_store,
    secret_store,
);
```
*Source: [crates/ai-client/tests/flow.rs:130-132]*

### Diagram: Client Initialization Architecture
```mermaid
graph TD
    sub5["AppId"] --> AiClient["craft_ai_client::AiClient"]
    SharedStore["craft_ai_native::shared::SharedStore"] --> AiClient
    SecretStore["craft_ai_native::secrets::SecretStore"] --> AiClient
    AiClient --> ToolDesk["craft_ai_client::ToolDesk"]
    AiClient --> ProviderFactory["craft_ai_client::ProviderFactory"]
```
*Sources: [crates/ai-client/tests/flow.rs:130-132](), [crates/ai-client/tests/custom_tool_conformance.rs:52-68]*

Sources: `crates/ai-client/tests/flow.rs:130-132()`, `crates/ai-client/tests/custom_tool_conformance.rs:52-68()`

---

## 2. Declaring Roles and Custom Tools

Applications or suite launchers declare custom capabilities by registering a `Role` struct in the shared persistence layer using `ToolDesk` [docs/PLATFORM-CONTRACT.md:15-18]. A `Role` defines a stable `RoleId`, a display label, a `CapabilityId`, and a set of required `InputRole`s [crates/ai-client/tests/support/describe_tool.rs:37-44].

```rust
let role = Role {
    id: RoleId::new("describe-photo").unwrap(),
    label: "Describe photograph".into(),
    capability: CapabilityId::parse("image.describe").unwrap(),
    inputs: vec![InputRole::Source],
};
desk.register_tool(role.clone()).unwrap();
desk.choose(&role, &connection_id, &model_id).unwrap();
```
*Sources: [crates/ai-client/tests/support/describe_tool.rs:37-44](), [crates/ai-client/tests/third_party_adoption.rs:125-131]*

### Diagram: Tool Registration Flow
```mermaid
graph TD
    RoleDef["craft_ai_core::Role"] --> ToolDesk["craft_ai_client::ToolDesk"]
    ToolDesk --> SharedStore["craft_ai_native::shared::SharedStore"]
    SharedStore --> Binding["craft_ai_core::Binding"]
    Binding --> AiClientStatus["AiClient::status"]
```
*Sources: [docs/PLATFORM-CONTRACT.md:15-18](), [crates/ai-client/tests/support/describe_tool.rs:37-44](), [crates/ai-client/tests/custom_tool_conformance.rs:45-48]*

Sources: `docs/PLATFORM-CONTRACT.md:15-18()`, `crates/ai-client/tests/support/describe_tool.rs:37-44()`, `crates/ai-client/tests/custom_tool_conformance.rs:45-48()`

---

## 3. The End-to-End Application Lifecycle

The execution lifecycle comprises five distinct phases: checking readiness (`status`), evaluating payloads (`plan`), acquiring consent (`ConsentLedger`), initiating execution (`start`), and monitoring progress (`wait` / `poll`) [docs/ADOPT-A-TOOL.md:63-68].

| Lifecycle Phase | Associated API Method | Description |
|---|---|---|
| **Status** | `client.status(&role)` | Verifies whether the selected connection and model are ready and supported [crates/ai-client/tests/flow.rs:169]. |
| **Plan** | `client.plan(&role, request)` | Validates request parameters and checks if user consent is required [crates/ai-client/tests/flow.rs:145]. |
| **Consent** | `plan.needs_consent(&ledger)` | Evaluates the `ConsentLedger` to determine if a disclosure prompt must be shown [crates/ai-client/tests/flow.rs:199]. |
| **Start** | `client.start(&plan, &ledger)` | Re-verifies consent, resolves secrets from the secret store, and submits the job [crates/ai-client/tests/flow.rs:146]. |
| **Poll / Wait** | `job.wait(interval, timeout)` | Polls the underlying provider until a terminal `JobState` (`Succeeded`, `Failed`, or `Cancelled`) is reached [crates/ai-client/tests/flow.rs:147-148]. |

### Lifecycle Execution Flow
```rust
let status = client.status(&role);
let plan = client.plan(&role, request)?;
let mut ledger = ConsentLedger::default();

if plan.needs_consent(&ledger) {
    ledger.grant(plan.disclosure());
}

let job = client.start(&plan, &ledger)?;
let finished = job.wait(Duration::from_millis(5), Duration::from_secs(10))?;
```
*Sources: [crates/ai-client/tests/flow.rs:144-149](), [crates/ai-client/examples/live_openai.rs:168-180]*

Sources: `crates/ai-client/tests/flow.rs:144-149()`, `crates/ai-client/examples/live_openai.rs:168-180()`, `docs/ADOPT-A-TOOL.md:63-68()`

---

## 4. Provider Factory and Adapter Wiring

Third-party integrations and local engines register custom provider adapters through `ProviderFactory` [docs/ADOPT-A-TOOL.md:30-36]. An adapter implements the `Provider` trait and is bound to a provider name string [crates/ai-client/tests/third_party_adoption.rs:73-78].

```rust
let mut factory = ProviderFactory::standard();
factory.register("acme", move |connection, secret| {
    Ok(acme_adapter(script.clone()))
});
let client = AiClient::new(app_id, shared_store, keychain).with_factory(factory);
```
*Source: [crates/ai-client/tests/third_party_adoption.rs:73-81]*

Sources: `crates/ai-client/tests/third_party_adoption.rs:73-81()`, `docs/ADOPT-A-TOOL.md:30-36()`

---

## 5. History Recording and Audit Logs

`AiClient` instances can be configured with a `HistoryFile` backend to log invocation metadata, cost estimates, token usage, and outcomes [crates/ai-client/tests/history.rs:137-140].

```rust
let history_file = HistoryFile::new(dir.path().join("jobs.jsonl"));
let client = AiClient::new(app_id, shared_store, secret_store)
    .with_history(history_file.clone());
```
*Source: [crates/ai-client/tests/history.rs:137-140]*

Sources: `crates/ai-client/tests/history.rs:137-140()`, `crates/ai-client/examples/live_openai.rs:124-130()`

---

# Page: Project Status and Platform Contract

# Project Status and Platform Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [crates/ai-client/tests/custom_tool_conformance.rs](crates/ai-client/tests/custom_tool_conformance.rs)
- [crates/ai-client/tests/flow.rs](crates/ai-client/tests/flow.rs)
- [crates/ai-client/tests/history.rs](crates/ai-client/tests/history.rs)
- [crates/ai-client/tests/third_party_adoption.rs](crates/ai-client/tests/third_party_adoption.rs)
- [docs/ADOPT-A-TOOL.md](docs/ADOPT-A-TOOL.md)
- [docs/PLATFORM-CONTRACT.md](docs/PLATFORM-CONTRACT.md)
- [docs/STATUS.md](docs/STATUS.md)
- [docs/custom-connections-and-sources.md](docs/custom-connections-and-sources.md)

</details>



## Purpose and Scope

This page outlines the implementation status, testing boundaries, verification levels, and platform contracts for the `craft-ai-integrations` workspace. It acts as the definitive adoption reference for third-party application maintainers and service providers integrating into the shared AI layer. 

The workspace divides verification into three distinct tiers: scripted-server tests, live hardware execution, and unverified components [docs/STATUS.md:1-50](). It also formalizes the suite-wide contract governing the ownership boundary between shared crates and host applications [docs/PLATFORM-CONTRACT.md:1-12]().

Sources: `docs/STATUS.md:1-50`, `docs/PLATFORM-CONTRACT.md:1-12`

---

## Implementation Status Matrix

The codebase enforces strict separation between components verified purely via mock/scripted servers, those tested against live local hardware, and those that remain unverified in production configurations.

| Verification Tier | Components / Crates | Scope & Implementation Notes |
|---|---|---|
| **Scripted & Mock Tested** | `craft-ai-openai`, `craft-ai-bfl`, `craft-ai-seedance`, `craft-ai-vertex`, `craft-ai-artcraft`, `craft-ai-media`, `craft-ai-comfyui`, `craft-ai-engine`, `craft-ai-declarative`, `craft-ai-core`, `craft-ai-native` | Tested against local mock servers (`Server::start`), temporary file systems, and deterministic payload handlers without reaching external networks [docs/STATUS.md:6-24](). |
| **Live-Tested** | `craft-ai-sam3` (via `ai-sam3` loopback bridge and `ai-comfyui` sam3_session modules) | Verified with point, box, text, candidate masks, grounding instances, and hover sessions against a headless ComfyUI runtime on Windows [docs/STATUS.md:25-30](). |
| **Unverified** | External hosted providers, TLS intercepting proxies, macOS/Linux native keychains (ignored in CI), Hugging Face model downloads, default `catalog.json` | Not validated against live external endpoints or platform-specific secure enclaves in automated pipelines [docs/STATUS.md:32-50](). |

Sources: `docs/STATUS.md:1-50`

### Diagram: Verification Tiers and Runtime Boundaries

```mermaid
graph TD
    sub5["NaturalLanguageSpace:ScriptedServerTests"] -->|"(uses)"| code5["crates/ai-openai/tests/support/mod.rs"]
    sub6["NaturalLanguageSpace:LiveSam3Execution"] -->|"(runs)"| code6["crates/ai-comfyui/src/sam3_session.rs"]
    sub7["NaturalLanguageSpace:UnverifiedHostedAPIs"] -->|"(bypasses)"| code7["crates/ai-client/src/client.rs"]
```
Sources: `docs/STATUS.md:1-50`, `crates/ai-client/src/client.rs:1-60`

---

## Platform Contract and Ownership Boundaries

The platform contract defines a strict operational boundary between shared infrastructure crates (`craft-ai-core`, `craft-ai-native`, `craft-ai-client`) and host applications (such as WordCraft or PhotoCraft) [docs/PLATFORM-CONTRACT.md:5-14]().

```mermaid
graph TD
    sub1["NaturalLanguageSpace:SharedInfrastructureLayer"] -->|"(manages)"| code1["crates/ai-native/src/shared.rs"]
    sub2["NaturalLanguageSpace:HostApplicationLayer"] -->|"(invokes)"| code2["crates/ai-client/src/lib.rs"]
    sub3["NaturalLanguageSpace:SecureCredentialStore"] -->|"(protects)"| code3["crates/ai-native/src/secrets.rs"]
    sub4["NaturalLanguageSpace:ModelExecutionEngine"] -->|"(executes)"| code4["crates/ai-core/src/conformance.rs"]
```
Sources: `docs/PLATFORM-CONTRACT.md:5-14`, `crates/ai-client/src/lib.rs:1-76`, `crates/ai-native/src/shared.rs:1-50`

### Shared vs Application Responsibilities

1. **Shared Crates (`craft-ai-core`, `craft-ai-native`)**: Maintain versioned connections, model specifications, suite defaults, per-app overrides in a single `SharedStore`, binding resolution logic, consent ledger structures, and job orchestration contracts [docs/PLATFORM-CONTRACT.md:7-10]().
2. **App / Launcher (`AiClient`)**: Handle application-specific tool UIs, prompt construction, document mutation, rendering result payloads, and supplying a compatible registered execution adapter [docs/PLATFORM-CONTRACT.md:7-10]().

A registered tool represents a **declaration**, not executable code [docs/PLATFORM-CONTRACT.md:13](). Host applications must fail explicitly (`ErrorKind::Unsupported`) when a selected execution adapter is missing, rather than performing silent engine substitutions [docs/PLATFORM-CONTRACT.md:13](), as demonstrated in client lifecycle tests [crates/ai-client/tests/third_party_adoption.rs:127-157]().

Sources: `docs/PLATFORM-CONTRACT.md:5-14`, `crates/ai-client/tests/third_party_adoption.rs:127-157`

---

## Third-Party Adoption & Tool Registration Flow

Third-party vendors can introduce custom tools, external services, and proprietary adapters without modifying core repository code [docs/ADOPT-A-TOOL.md:1-16](). The end-to-end adoption workflow relies on declaring a `Role`, registering a `Provider` via `ProviderFactory`, and evaluating client execution states [docs/ADOPT-A-TOOL.md:17-69]().

### Adoption Lifecycle Steps

1. **Service Integration**: Implement the `Provider` trait (handling `models`, `submit`, `poll`, and `cancel`) and pass the shared conformance suite (`run_lifecycle`, `run_cancel`, `run_rejects`, `run_unknown_job`) [docs/ADOPT-A-TOOL.md:17-29]().
2. **Factory Registration**: Register the provider constructor function under a unique namespace in the client's `ProviderFactory` [docs/ADOPT-A-TOOL.md:30-37]().
3. **Tool Declaration**: Define a `Role` containing a stable `RoleId`, a human-readable display label, a unique `CapabilityId`, and mandatory `InputRole` vector elements [docs/ADOPT-A-TOOL.md:42-56]().
4. **App Client Execution**: Execute the standard validation lifecycle through `AiClient`:
   * `AiClient::status` — Checks if the app supports the designated model and adapter [crates/ai-client/src/lib.rs:19-22]()
   * `AiClient::plan` — Generates a validated execution `Plan` and checks consent requirements [crates/ai-client/src/lib.rs:23-29]()
   * `AiClient::start` — Dispatches the job only after verifying user consent and fetching secrets [crates/ai-client/src/lib.py:30]()

Sources: `docs/ADOPT-A-TOOL.md:1-82`, `crates/ai-client/src/lib.rs:9-33`

---

# Page: Core Domain Model (craft-ai-core)

# Core Domain Model (craft-ai-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-core/src/spec.rs](crates/ai-core/src/spec.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)

</details>



The `craft-ai-core` crate provides the shared data model and foundational abstractions for AI capabilities across all Craft applications [crates/ai-core/src/lib.rs:1-6]. Designed to be completely Wasm-safe, it contains no I/O operations and no asynchronous runtime dependencies [crates/ai-core/src/lib.rs:4-5]. It defines the core types, strongly typed identifiers, error structures, and validation logic that applications and adapters build against [crates/ai-core/src/lib.rs:1-30].

```mermaid
graph TD
  sub0["Natural Language Space"] --> sub1["Code Entity Space"]
  sub1 --> A[""IDs & Secrets""]
  sub1 --> B[""Connections & Specs""]
  sub1 --> C[""Jobs & Payloads""]
  sub1 --> D[""Picks & Store""]

  A --> A1[""crate::ids (AppId, ConnectionId, JobId, ModelId, RoleId, SecretRef)""]
  A --> A2[""crate::secret (SecretString)""]
  B --> B1[""crate::connection (Connection, Auth, Billing, Locality)""]
  B --> B2[""crate::spec (Spec, Flow, Call)""]
  C --> C1[""crate::provider (Provider trait)""]
  C --> C2[""crate::job (JobSnapshot, JobState, Event)""]
  C --> C3[""crate::payload (Payload, PayloadHandle)""]
  D --> D1[""crate::picks (Catalog, Pick)""]
  D --> D2[""crate::store (StoreFile)""]
```
*Diagram 1: Bridging high-level domain concepts to `craft-ai-core` modules and structs.*

**Sources:**
- `crates/ai-core/src/lib.rs:1-30`

---

## 2.1 Provider Trait, Jobs and Payloads

The primary integration contract for executing AI tasks is defined by the `Provider` trait alongside asynchronous job lifecycles and media payload handling abstractions [crates/ai-core/src/lib.rs:17,20,28]. Providers process `Request` inputs and track progress through state machines emitting `Event` streams [crates/ai-core/src/lib.rs:17,20]. Payloads manage different data formats—ranging from inline text and binary buffers to deferred `PayloadHandle` references [crates/ai-core/src/lib.rs:17].

For a detailed technical breakdown of provider capabilities, model declarations, error classifications, and job snapshot structures, see [Provider Trait, Jobs and Payloads](#2.1).

**Sources:**
- `crates/ai-core/src/lib.rs:17-20`
- `crates/ai-core/src/lib.rs:28`

---

## 2.2 Connections, Drafts and Endpoint Specs

External services and local runtimes are configured via `Connection` objects, which bundle authentication methods (`Auth`), billing details (`Billing`), and locality markers (`Locality`) [crates/ai-core/src/lib.rs:21-22]. User-facing modifications are managed through validated `ConnectionDraft` structures [crates/ai-core/src/lib.rs:67]. Furthermore, non-OpenAI compliant APIs are supported via a declarative spec engine defined in `spec.rs` and the `spec/` module [crates/ai-core/src/lib.rs:27].

For detailed information regarding connection validation rules, strict endpoint parsing, loopback security, and declarative spec definitions, see [Connections, Drafts and Endpoint Specs](#2.2).

**Sources:**
- `crates/ai-core/src/lib.rs:21-27`
- `crates/ai-core/src/lib.rs:67`

---

## 2.3 Model Folders, Picks and Store Abstractions

Application workflows require curated selections of models and persistent state representations. The `picks` module handles model presets and curated catalogs (`Catalog` and `Pick`), while `model_folders.rs` defines folder discovery rules (`ModelFolder`) [crates/ai-core/src/lib.rs:25-26,73,75]. The launcher's versioned shared state is governed by `StoreFile` schemas defined in `store.rs` [crates/ai-core/src/lib.rs:25].

For specifics on folder scanning heuristics, pick resolution logic, and persistent store file schemas, see [Model Folders, Picks and Store Abstractions](#2.3).

**Sources:**
- `crates/ai-core/src/lib.rs:25-26`
- `crates/ai-core/src/lib.rs:73-75`

---

```mermaid
graph TD
  sub0["Natural Language Space"] --> sub1["Code Entity Space"]
  sub1 --> REQ[""Request (crates/ai-core/src/request.rs)""]
  sub1 --> PROV[""Provider::start (crates/ai-core/src/provider.rs)""]
  sub1 --> SNAP[""JobSnapshot (crates/ai-core/src/job.rs)""]
  sub1 --> STOR[""StoreFile (crates/ai-core/src/store.rs)""]
  sub1 --> PICK[""Catalog (crates/ai-core/src/picks.rs)""]

  REQ -->|"passed to"| PROV
  PROV -->|"returns"| SNAP
  STOR -->|"configures"| PROV
  PICK -->|"filters via"| REQ
```
*Diagram 2: Core domain data flow linking request generation, provider execution, and persistence stores.*

**Sources:**
- `crates/ai-core/src/lib.rs:20-28`
- `crates/ai-core/src/lib.rs:55-61`

---

# Page: Provider Trait, Jobs and Payloads

# Provider Trait, Jobs and Payloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-core/src/store.rs](crates/ai-core/src/store.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)

</details>



## Purpose and Scope

This page documents the core domain models defined in `craft-ai-core`, which serves as the Wasm-safe, synchronous, and I/O-free foundation for all AI integrations across Craft applications [crates/ai-core/src/lib.rs:1-6](). The domain model standardizes how providers are invoked, how background work is tracked via jobs and events, how binary or text data is transferred through payloads, and how models and capabilities are described.

Sources: [crates/ai-core/src/lib.rs:1-6]()

---

## The Provider Trait and Execution Abstraction

The `Provider` trait is the primary abstraction implemented by hosted, local, and declarative provider adapters. It defines the interface for generating completions, streaming responses, and managing model interactions without tying the core business logic to specific network protocols or SDKs.

```mermaid
graph TD
    NaturalLanguageSpace["Hosted or Local AI Model Endpoint"] --> CodeEntitySpace["craft_ai_core::provider::Provider"];
    CodeEntitySpace --> RequestHandling["Request Execution & Validation"];
    RequestHandling --> JobGeneration["JobSnapshot & Event Stream"];

    subgraph "Code Entities"
        ProviderTrait["Provider"]
        RequestStruct["Request"]
        JobSnap["JobSnapshot"]
    end

    CodeEntitySpace --> ProviderTrait;
    RequestHandling --> RequestStruct;
    JobGeneration --> JobSnap;
```

*Diagram 1: Bridging Natural Language concept of model providers to the `Provider` trait code entity.*

Sources: [crates/ai-core/src/lib.rs:28](), [crates/ai-core/src/lib.rs:76]()

---

## Jobs, JobSnapshot, and Events

Long-running or streaming tasks are coordinated through asynchronous job tracking primitives. A job is identified by a `JobId` and yields snapshots and events representing its lifecycle progression (`JobState`, `Event`, `Usage`, `CostEstimate`) [crates/ai-core/src/lib.rs:70-71]().

```mermaid
graph TD
    JobConcept["Background AI Execution Task"] --> JobIdCode["craft_ai_core::ids::JobId"];
    JobIdCode --> SnapshotCode["craft_ai_core::job::JobSnapshot"];
    SnapshotCode --> StateCode["craft_ai_core::job::JobState"];
    SnapshotCode --> EventCode["craft_ai_core::job::Event"];

    subgraph "Job Module Entities"
        JobIdCode
        SnapshotCode
        StateCode
        EventCode
    end
```

*Diagram 2: Bridging the natural language notion of execution tracking to `JobId`, `JobSnapshot`, and `Event` code entities.*

Sources: [crates/ai-core/src/lib.rs:70-71]()

---

## Payloads and PayloadHandles

Data passed to and from models—such as text prompts, images, audio, or binary streams—is encapsulated using the `Payload` abstraction. Payloads support inline representation, text chunks, and reference-counted or stream-backed handles via `PayloadHandle`, governed by strict size and type limits (`Limits`, `MediaType`, `PayloadKind`) [crates/ai-core/src/lib.rs:74]().

- **`Payload`**: Represents input or output content variants (text, inline bytes, handles).
- **`PayloadHandle`**: References external or buffered media data safely across boundaries.
- **`Limits`**: Enforces maximum sizing constraints on requests and responses.

Sources: [crates/ai-core/src/lib.rs:74]()

---

## Capabilities and Model Information

Models and their supported features are strongly typed using capability definitions. This allows runtime negotiation between application requirements and provider offerings.

- **`Modality` & `CapabilityId`**: Classifies operations such as text generation, image inpainting (`image.inpaint`), or transcription [crates/ai-core/src/lib.rs:63]().
- **`ModelInfo` & `CapabilitySpec`**: Describes specific model parameters, supported input roles (`InputRole`), features (`Features`), and pricing tiers (`Pricing`) [crates/ai-core/src/lib.rs:72]().

Sources: [crates/ai-core/src/lib.rs:63](), [crates/ai-core/src/lib.rs:72]()

---

## Error Kinds and AiError

To ensure robust error handling across Wasm and native hosts, all domain operations report errors through `AiError`, categorized by actionable `ErrorKind` variants [crates/ai-core/src/lib.rs:68](). This decouples low-level system failures from application-level UI feedback.

Sources: [crates/ai-core/src/lib.rs:68]()

---

# Page: Connections, Drafts and Endpoint Specs

# Connections, Drafts and Endpoint Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-core/src/spec.rs](crates/ai-core/src/spec.rs)
- [crates/ai-core/tests/custom_connection.rs](crates/ai-core/tests/custom_connection.rs)
- [crates/ai-core/tests/spec_calls.rs](crates/ai-core/tests/spec_calls.rs)
- [crates/ai-core/tests/spec_rules.rs](crates/ai-core/tests/spec_rules.rs)

</details>



## Purpose and Scope

This section covers the core domain models and validation rules for connections, user-editable connection drafts, and the declarative endpoint spec engine located within `craft-ai-core`. These components provide a Wasm-safe specification layer for defining provider endpoints, authentication headers, validation boundaries, and declarative request/response flows without executing arbitrary runtime code.

Sources:
- `crates/ai-core/src/spec.rs` [crates/ai-core/src/spec.rs:1-19]()
- `crates/ai-core/tests/custom_connection.rs` [crates/ai-core/tests/custom_connection.rs:1-6]()

---

## Connection Validation and ConnectionDraft

The application boundary accepts user input through `ConnectionDraft` templates, which are validated and prepared into concrete `Connection` structs via `ConnectionDraft::prepare` [crates/ai-core/tests/custom_connection.rs:7-14](). 

Custom connections allow integration with arbitrary OpenAI-compatible endpoints or custom-header gateways. Security hardening enforces strict rules on header names and network topologies:
- Plain HTTP is explicitly rejected for remote hosts, allowing it only for local/loopback testing (`http://127.0.0.1` or `localhost`) [crates/ai-core/tests/custom_connection.rs:105-131]().
- Header names susceptible to request smuggling or protocol corruption (e.g., `Host`, `Content-Length`, `Cookie`, `Transfer-Encoding`, `Authorization`, or any header containing spaces, colons, control characters, or non-ASCII characters) are strictly rejected with `Field::KeyHeader` errors [crates/ai-core/tests/custom_connection.rs:61-86]().
- Ordinary custom headers (`x-api-key`, `api-key`, `X-Goog-Api-Key`, `apikey`, `x_token`) are validated and preserved through serialization round-trips [crates/ai-core/tests/custom_connection.rs:38-58,89-101]().

```mermaid
graph TD
    UserDraft["User Input (ConnectionDraft)"] --> CheckCustom["ConnectionDraft::custom()"]
    CheckCustom --> Prep["ConnectionDraft::prepare(&[])"]
    Prep --> ValHeader{"Header Name Safe?"}
    ValHeader -- No --> ErrHeader["Refuse: Field::KeyHeader"]
    ValHeader -- Yes --> ValScheme{"Scheme is HTTPS or Loopback HTTP?"}
    ValScheme -- No --> ErrAddr["Refuse: Field::Address"]
    ValScheme -- Yes --> ValidConn["Produce Connection Struct"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Connection and ConnectionDraft Validation Flow bridging intent to `ConnectionDraft::prepare` and `Connection::validate`.*

Sources:
- `crates/ai-core/tests/custom_connection.rs` [crates/ai-core/tests/custom_connection.rs:1-131]()

---

## Declarative Endpoint Spec Engine (`spec.rs`)

The declarative spec engine (`crates/ai-core/src/spec.rs`) defines a data-driven structure for calling non-OpenAI-shaped APIs [crates/ai-core/src/spec.rs:1-7](). Specs are strictly evaluated under safety bounds to run entirely within Wasm environments without native side effects.

### Core Spec Constants and Limits
To prevent denial-of-service via malformed or maliciously large specs, strict limits are enforced during parsing via `Spec::parse`:
- `SPEC_VERSION`: Locked to `1` [crates/ai-core/src/spec.rs:34-35].
- `MAX_SPEC_BYTES`: Maximum size of `32 * 1024` bytes [crates/ai-core/src/spec.rs:36-37].
- `MAX_MODELS`: At most `16` models per spec [crates/ai-core/src/spec.rs:38-39].
- `MAX_TEMPLATE_BYTES`: Rendered/stored template limit of `4 * 1024` bytes [crates/ai-core/src/spec.rs:40-41].
- `MAX_POINTER_DEPTH`: JSON pointer depth limit of `8` [crates/ai-core/src/spec.rs:42-43].
- `MAX_STATES`: Status table entries limited to `16` [crates/ai-core/src/spec.rs:44-45].
- `MAX_PATH_BYTES`: Path or query value maximum length of `256` bytes [crates/ai-core/src/spec.rs:46-47].

### Spec Data Structures
- `SpecAuth`: Determines how authentication keys are transmitted (`Bearer`, `Header { name }`, or `None`) [crates/ai-core/src/spec.rs:50-59].
- `Call`: Represents a single HTTP request containing `Method` (`Get`, `Post`, `Delete`), `path`, `query` parameters, and an optional `body` (`serde_json::Value`) [crates/ai-core/src/spec.rs:61-79].
- `Flow`: Defines execution patterns, distinguishing between direct `RequestResponse` calls and asynchronous `Queue` patterns (`submit`, `poll`, and optional `cancel`) [crates/ai-core/src/spec.rs:133-145].
- `Extract`: Uses RFC 6901 JSON pointers (`at`), extraction types (`Base64`, `Url`, `Text`), and optional `media_type` to parse responses [crates/ai-core/src/spec.rs:93-102].

```mermaid
graph TD
    RawFile["Raw Spec Data (<= 32KiB)"] --> SpecParse["Spec::parse(&str)"]
    SpecParse --> CheckBytes["Verify Size & Version (SPEC_VERSION = 1)"]
    CheckBytes --> CheckBase["Validate Base URL & Scheme"]
    CheckBase --> CheckFlows["Validate Flow Definitions (RequestResponse / Queue)"]
    CheckFlows --> CheckModels["Validate Model Array (<= 16 Models)"]
    CheckModels --> ValidSpec["Result: Validated Spec"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Declarative Spec Parsing and Invariant Verification Flow (`Spec::parse`).*

Sources:
- `crates/ai-core/src/spec.rs` [crates/ai-core/src/spec.rs:1-206]()
- `crates/ai-core/tests/spec_rules.rs` [crates/ai-core/tests/spec_rules.rs:1-198]()

---

## Template Substitution Rules

Declarative specifications support safe variable substitutions within query strings and request bodies. The templating engine enforces strict constraints:
- `{prompt}`, `{model}`, and `{job_id}` are the only allowed placeholders [crates/ai-core/src/spec.rs:12-15].
- `{job_id}` is restricted exclusively to request paths for polling or cancellation calls, and is disallowed where no job has been created yet [crates/ai-core/tests/spec_calls.rs:10-31].
- Unsupported placeholder patterns (such as `{seed}` or `{param.size}`) are explicitly rejected by name rather than ignored [crates/ai-core/tests/spec_calls.rs:34-54].
- JSON keys cannot contain braces or act as templates [crates/ai-core/tests/spec_calls.rs:56-66].
- Literal braces must be escaped by doubling them (`{{not a slot}}`), while unclosed braces trigger parse errors [crates/ai-core/tests/spec_calls.rs:152-164].

Sources:
- `crates/ai-core/src/spec.rs` [crates/ai-core/src/spec.rs:1-15]()
- `crates/ai-core/tests/spec_calls.rs` [crates/ai-core/tests/spec_calls.rs:1-164]()

---

## Conformance Test Suites

Verification of the spec and connection modules is handled by comprehensive test suites in `craft-ai-core`:
- `crates/ai-core/tests/custom_connection.rs`: Validates custom endpoint configurations, custom key headers, refusal of dangerous headers, and local-versus-remote locality checks [crates/ai-core/tests/custom_connection.rs:1-131].
- `crates/ai-core/tests/spec_calls.rs`: Ensures template substitutions obey path/body/query rules, size restrictions, and escape constraints [crates/ai-core/tests/spec_calls.rs:1-164].
- `crates/ai-core/tests/spec_rules.rs`: Verifies global spec invariants, including file size caps, base URL restrictions (`https://` or loopback `http://`), model declaration limits, and JSON pointer depth limits [crates/ai-core/tests/spec_rules.rs:1-198].

Sources:
- `crates/ai-core/tests/custom_connection.rs` [crates/ai-core/tests/custom_connection.rs:1-131]()
- `crates/ai-core/tests/spec_calls.rs` [crates/ai-core/tests/spec_calls.rs:1-164]()
- `crates/ai-core/tests/spec_rules.rs` [crates/ai-core/tests/spec_rules.rs:1-198]()

---

# Page: Model Folders, Picks and Store Abstractions

# Model Folders, Picks and Store Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-core/src/model_folders.rs](crates/ai-core/src/model_folders.rs)
- [crates/ai-core/src/store.rs](crates/ai-core/src/store.rs)

</details>



## Purpose and Scope

This page details the core persistence and configuration validation logic defined in `crates/ai-core/src/model_folders.rs` and `crates/ai-core/src/store.rs`. These modules provide pure-data, Wasm-safe abstractions for shared application state, versioned launcher documents (`StoreFile`), secure path validations, and local model folder mappings. They establish the contract between launchers, shared multi-app backends, and tool-to-model choices without directly performing native disk I/O.

---

## 1. Shared Store and Versioned Documents (`store.rs`)

The shared store represents the centralized, versioned document written by the launcher and read by client applications [crates/ai-core/src/store.rs:1-13](). It manages persistent connections, default tool bindings, per-app override settings (`AppSettings`), custom user tools, and registered model folders [crates/ai-core/src/store.rs:28-53]().

### Key Constants and Limits
- `SCHEMA_VERSION`: Defines the expected schema version (`1`), checked before full deserialization to ensure older binary readers do not corrupt newer format specifications [crates/ai-core/src/store.rs:22-23]().
- `MAX_STORE_BYTES`: Caps the acceptable size of an incoming store file at `1024 * 1024` bytes (1 MB) to prevent denial-of-service vectors via memory exhaustion [crates/ai-core/src/store.rs:24-25]().

### Core Structs
- `AppSettings`: Contains role bindings that override launcher defaults for a specific application instance [crates/ai-core/src/store.rs:27-33]().
- `StoreFile`: The root document containing `schema_version`, `connections`, `defaults`, `apps` mapping (`BTreeMap<AppId, AppSettings>`), `custom_tools`, and `model_folders` [crates/ai-core/src/store.rs:35-53]().
- `StoreError`: Enumerates failure modes during store parsing and validation, including `TooLarge`, `Syntax`, `TooNew`, `BadVersion`, `DuplicateConnection`, `DuplicateTool`, `TooManyTools`, `InvalidTool`, `Invalid`, and `Folders` [crates/ai-core/src/store.rs:55-78]().

### Parsing and Validation Pipeline
The function `StoreFile::parse()` enforces strict safety invariants:
1. Verifies that the text size does not exceed `MAX_STORE_BYTES` [crates/ai-core/src/store.rs:121-127]().
2. Peels the `schema_version` using a lightweight peek structure (`Head`) to immediately reject files written by newer unsupported schema versions (`TooNew`) [crates/ai-core/src/store.rs:130-144]().
3. Deserializes the full `StoreFile` via `serde_json` and invokes `StoreFile::validate()` [crates/ai-core/src/store.rs:145-148]().
4. `StoreFile::validate()` validates model folder configurations through `crate::model_folders::validate_folders()` and checks custom tool limits (maximum 64 tools, unique IDs, non-empty labels, and valid input parameters) [crates/ai-core/src/store.rs:152-176]().

### Diagram: Store Parsing and Validation Architecture

```mermaid
graph TD
    TextInput["Raw Store String"] --> CheckSize["StoreFile::parse() size check"]
    CheckSize -->|Exceeds MAX_STORE_BYTES| ErrLarge["StoreError::TooLarge"]
    CheckSize -->|Valid Size| PeekHead["Deserialize Head schema_version"]
    PeekHead -->|Found > SCHEMA_VERSION| ErrNew["StoreError::TooNew"]
    PeekHead -->|Supported Version| ParseFull["serde_json::from_str::<StoreFile>()"]
    ParseFull -->|Syntax Error| ErrSyntax["StoreError::Syntax"]
    ParseFull -->|Success| CallValidate["StoreFile::validate()"]
    CallValidate --> ValFolders["model_folders::validate_folders()"]
    CallValidate --> ValTools["Custom Tools & Limits Check"]
    ValFolders -->|Error| ErrFolder["StoreError::Folders"]
    ValTools -->|Error| ErrTool["StoreError::InvalidTool / DuplicateTool"]
    ValFolders -->|Ok| FinalOk["Valid StoreFile"]
    ValTools -->|Ok| FinalOk
```
Sources: `crates/ai-core/src/store.rs:121-176]()`, `crates/ai-core/src/model_folders.rs:144-182()`

---

## 2. Model Folders and Path Validation (`model_folders.rs`)

The `model_folders` module defines pure-data structures and validation rules for identifying directories on a host machine where model files reside [crates/ai-core/src/model_folders.rs:1-10](). The suite treats registered folders as read-only or origin-tracked assets and never mutates disk contents [crates/ai-core/src/model_folders.rs:3-10]().

### Limits and Supported Model Kinds
- `MAX_FOLDERS`: Caps the maximum number of registered model folders at `32` [crates/ai-core/src/model_folders.rs:23-24]().
- `MAX_DIRS_PER_KIND`: Limits the sub-folders listed per model kind to `64` [crates/ai-core/src/model_folders.rs:25-26]().
- `KINDS`: Standard ComfyUI-compatible folder names recognized by the suite: `"checkpoints"`, `"diffusion_models"`, `"text_encoders"`, `"vae"`, `"loras"`, `"controlnet"`, `"clip_vision"`, `"upscale_models"`, `"embeddings"`, `"sam3"`, and `"background_removal"` [crates/ai-core/src/model_folders.rs:28-41]().

### Data Types
- `FolderOrigin`: Indicates whether a folder was explicitly `Chosen` by the user or read-only from another program (`ComfyUi`) [crates/ai-core/src/model_folders.rs:43-52]().
- `ModelFolder`: Represents a single registered directory containing an `id`, human-readable `label`, absolute `path`, `default` download flag, `origin`, and a mapping (`kinds`) of model categories to relative sub-folder paths [crates/ai-core/src/model_folders.rs:54-69]().
- `FolderError`: Details validation failures including `TooMany`, `BadId`, `DuplicateId`, `BadLabel`, `NotAbsolute`, `BadKind`, `BadSubfolder`, `TooManyDirs`, and `SeveralDefaults` [crates/ai-core/src/model_folders.rs:71-83]().

### Validation Helpers
- `is_kind(name: &str)`: Verifies that a model kind matches lowercase ASCII naming rules and length constraints [crates/ai-core/src/model_folders.rs:113-119]().
- `is_subfolder(sub: &str)`: Ensures sub-folder paths are relative, use `/` separators, do not contain `..`, `.`, backslashes, control characters, or colons [crates/ai-core/src/model_folders.rs:121-130]().
- `looks_absolute(path: &str)`: Heuristically verifies whether a text string represents an absolute path across Unix (`/`), Windows drive letters (`C:\`), or UNC network shares (`\\`) [crates/ai-core/src/model_folders.rs:132-141]().
- `validate_folders(folders: &[ModelFolder])`: Iterates through a slice of folders, checking size bounds, uniqueness of IDs, single default constraints, absolute path criteria, and valid kind and sub-folder mappings [crates/ai-core/src/model_folders.rs:144-182]().

### Diagram: Model Folder Validation and Data Flow

```mermaid
graph TD
    FoldersInput["&[ModelFolder] slice"] --> CheckCount["validate_folders() count <= MAX_FOLDERS"]
    CheckCount -->|Too many| ErrTooMany["FolderError::TooMany"]
    CheckCount -->|Valid count| CheckDefaults["Count default flags == 1"]
    CheckDefaults -->|Multiple defaults| ErrDefaults["FolderError::SeveralDefaults"]
    CheckDefaults -->|Single or zero default| LoopFolders["Iterate ModelFolder elements"]
    
    LoopFolders --> ValidateId["Check id format (lowercase, digits, '-')"]
    ValidateId -->|Invalid id| ErrId["FolderError::BadId"]
    ValidateId -->|Duplicate id| ErrDup["FolderError::DuplicateId"]
    ValidateId -->|Valid id| ValidatePath["looks_absolute(&folder.path)"]
    
    ValidatePath -->|Not absolute| ErrPath["FolderError::NotAbsolute"]
    ValidatePath -->|Absolute| LoopKinds["Iterate folder.kinds (kind, dirs)"]
    
    LoopKinds --> CheckKind["is_kind(kind)"]
    CheckKind -->|Invalid kind| ErrKind["FolderError::BadKind"]
    CheckKind -->|Valid kind| CheckSub["is_subfolder(sub) for dir in dirs"]
    
    CheckSub -->|Invalid subfolder| ErrSub["FolderError::BadSubfolder"]
    CheckSub -->|All valid| OkFolders["Ok(())"]
```
Sources: `crates/ai-core/src/model_folders.rs:144-182()`

---

## 3. Picks, Bindings and Tool-to-Model Choices

While `model_folders.rs` manages where physical files are stored on disk, and `store.rs` governs persistent schema storage, tool-to-model routing relies on binding abstractions. 

- **Role Bindings**: The store holds `defaults` and app-specific `overrides` as collections of `Binding` objects [crates/ai-core/src/store.rs:30-43](). These bindings associate a abstract `RoleId` with concrete backend selections or model references.
- **Custom Tools**: Users can define runtime tool contracts via `custom_tools` inside `StoreFile`, which are registered globally across applications without requiring built-in adapter recompilation [crates/ai-core/src/store.rs:46-48]().
- **Integration with Model Folders**: Client components query registered `ModelFolder` entries from `StoreFile::model_folders` to match local engine execution requirements with available local weights (such as checkpoints, loras, and `sam3` models) without violating read-only safety invariants.

---

## Sources
- `crates/ai-core/src/model_folders.rs` [crates/ai-core/src/model_folders.rs:1-182]()
- `crates/ai-core/src/store.rs` [crates/ai-core/src/store.rs:1-176]()

---

# Page: AiClient Application Layer

# AiClient Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/ai-client/src/client.rs](crates/ai-client/src/client.rs)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [docs/STATUS.md](docs/STATUS.md)

</details>



The `crates/ai-client` crate serves as the app-facing entry point and in-process coordination layer for all Craft AI integrations [crates/ai-client/src/lib.rs:1-7](). It unifies connection persistence, secret management, tool declarations, model pickers, local routing, and provider execution into a single coherent client API (`AiClient`) [crates/ai-client/src/lib.rs:3-6](). 

An application declares its required capabilities and roles, instantiates an `AiClient`, and interacts with the AI layer through a standardized lifecycle (`status`, `plan`, `consent`, `start`, and job polling) [crates/ai-client/src/lib.rs:3-6](). Everything underneath—including the shared store, secret backends, and provider adapters—is coordinated directly through this layer [crates/ai-client/src/lib.rs:5-6]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0_app["App Feature Request"] --> sub1_client["AiClient::status / plan / start"]
    sub0_conn["User Connections & Secrets"] --> sub1_mgr["ConnectionManager"]
    sub0_tools["Tool-to-Model Mappings"] --> sub1_desk["ToolDesk"]
    sub0_routing["Local & Hosted Engine Routing"] --> sub1_factory["ProviderFactory / LocalRoute"]
    sub0_folders["Model File Directories"] --> sub1_folders["FolderDesk"]

    sub1_client --> sub1_mgr
    sub1_client --> sub1_desk
    sub1_client --> sub1_factory
    sub1_client --> sub1_folders

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging natural language application requirements to concrete `AiClient` subsystem components.*

Sources: `crates/ai-client/src/lib.rs:1-7`, `crates/ai-client/src/client.rs:1-18`

---

## 3.1 Execution Flow: Status, Plan, Consent, Job

The core execution flow managed by `AiClient` follows a strict four-step contract designed to ensure safety, predictability, and user consent before any data leaves the local machine [crates/ai-client/src/client.rs:3-17](). First, apps query `AiClient::status()` to verify if a role is usable or if it lacks configuration (such as a missing model or switched-off connection) [crates/ai-client/src/client.rs:5-7](). Second, `AiClient::plan()` inspects the request against the chosen model and generates a `Disclosure` object detailing what will be transmitted [crates/ai-client/src/client.rs:8-9](). Third, the app checks the `ConsentLedger` via `Plan::needs_consent()` and prompts the user if required [crates/ai-client/src/client.rs:10-11](). Finally, `AiClient::start()` re-verifies consent, retrieves secrets securely for the duration of adapter creation, and returns a pollable `Job` [crates/ai-client/src/client.rs:12-17]().

For deep technical details on the lifecycle methods, `RoleStatus`, `Plan`, `Job`, `Finished` states, history recording, and end-to-end flow integration tests, see [Execution Flow: Status, Plan, Consent, Job](#3.1).

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0_check["Feature Usability Check"] --> sub1_status["AiClient::status"]
    sub0_inspect["Request Inspection & Disclosure"] --> sub1_plan["AiClient::plan"]
    sub0_consent["User Agreement Check"] --> sub1_needs["Plan::needs_consent"]
    sub0_execute["Job Execution & Polling"] --> sub1_start["AiClient::start -> Job"]

    sub1_status --> sub1_plan
    sub1_plan --> sub1_needs
    sub1_needs --> sub1_start

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping high-level request lifecycle states to execution methods in `client.rs`.*

Sources: `crates/ai-client/src/client.rs:1-190`, `crates/ai-client/src/lib.rs:60`

---

## 3.2 Connection Management and Secrets

The `ConnectionManager` component handles the persistence, validation, and lifecycle testing of user connections and their associated credentials [crates/ai-client/src/lib.rs:65-68](). It coordinates saving, deleting, and testing connection targets while managing slot generation and `KeyState` tracking [crates/ai-client/src/lib.rs:65-68](). To maintain security, `ConnectionManager` implements race-safety guarantees between operating system keychains and shared file stores.

For implementation details regarding the connection pipeline, slot generation, `KeyState`, and shared store concurrency safety, see [Connection Management and Secrets](#3.2).

Sources: `crates/ai-client/src/lib.rs:65-68`

---

## 3.3 Tool Desk, Bindings and Picker Logic

The `ToolDesk` provides global tool-to-model mapping capabilities, enforcing binding rules and single-binding constraints across the application layer [crates/ai-client/src/lib.rs:75](). Working alongside `ToolDesk`, the picker modules provide views, groups, and presets that power user interface model selectors and handle missing-model popup states (`MissingModel`) [crates/ai-client/src/lib.rs:69-73]().

For further information on global tool mappings, single-binding rules, picker state management, and missing-model popups, see [Tool Desk, Bindings and Picker Logic](#3.3).

Sources: `crates/ai-client/src/lib.rs:69-75`

---

## 3.4 Provider Factory and Local Routing

The `ProviderFactory` and its registry of `BuildFn` builders decouple concrete provider instantiations from the client core [crates/ai-client/src/lib.rs:62](). Local execution routing (`LocalRoute` and `engines.rs`) handles local-first model execution paths and integrates declarative adapter wiring directly into the client runtime [crates/ai-client/src/lib.rs:46-48,64]().

For details on the provider factory registry, local routing configuration, and declarative adapter bindings, see [Provider Factory and Local Routing](#3.4).

Sources: `crates/ai-client/src/lib.rs:46-48,62,64`

---

## 3.5 Model Folders and Folder Desk

The `FolderDesk` manages local model file directories, providing operations to add, rescan, remove, and designate default search paths [crates/ai-client/src/lib.rs:63](). It handles the rendering of `extra_model_paths.yaml` configurations and integrates folder scanning capabilities with downstream engine environments [docs/STATUS.md:21-22]().

For complete details on folder management operations, schema rendering, and folder scan integration tests, see [Model Folders and Folder Desk](#3.5).

Sources: `crates/ai-client/src/lib.rs:63`, `docs/STATUS.md:21-22`

---

# Page: Execution Flow: Status, Plan, Consent, Job

# Execution Flow: Status, Plan, Consent, Job

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-artcraft/src/lib.rs](crates/ai-artcraft/src/lib.rs)
- [crates/ai-artcraft/src/provider.rs](crates/ai-artcraft/src/provider.rs)
- [crates/ai-artcraft/tests/provider.rs](crates/ai-artcraft/tests/provider.rs)
- [crates/ai-client/src/client.rs](crates/ai-client/src/client.rs)
- [crates/ai-client/src/history.rs](crates/ai-client/src/history.rs)
- [crates/ai-client/tests/custom_tool_conformance.rs](crates/ai-client/tests/custom_tool_conformance.rs)
- [crates/ai-client/tests/flow.rs](crates/ai-client/tests/flow.rs)
- [crates/ai-client/tests/history.rs](crates/ai-client/tests/history.rs)
- [crates/ai-client/tests/plain_text.rs](crates/ai-client/tests/plain_text.rs)
- [crates/ai-client/tests/third_party_adoption.rs](crates/ai-client/tests/third_party_adoption.rs)
- [docs/ADOPT-A-TOOL.md](docs/ADOPT-A-TOOL.md)
- [docs/PLATFORM-CONTRACT.md](docs/PLATFORM-CONTRACT.md)

</details>



This page details the application-facing client layer defined in `crates/ai-client/src/client.rs` [crates/ai-client/src/client.rs:1-199] and implemented across the shared AI integration layer. It covers the four-step execution lifecycle (`status`, `plan`, consent, `start`), core domain types (`RoleStatus`, `Plan`, `Job`, `Finished`), non-blocking history recording (`crates/ai-client/src/history.rs`) [crates/ai-client/src/history.rs:1-166], and validation through end-to-end flow tests [crates/ai-client/tests/flow.rs:1-210].

Sources: `crates/ai-client/src/client.rs`, `crates/ai-client/src/history.rs`, `crates/ai-client/tests/flow.rs`

---

## 1. The `AiClient` Lifecycle and Core Entities

The `AiClient` struct (`crates/ai-client/src/client.rs`) [crates/ai-client/src/client.rs:193-199] coordinates connection lookups, secret access, provider factories, and audit logging for an individual Craft application (identified by an `AppId`). The execution lifecycle enforces a strict separation between state inspection, request planning, consent verification, and credential resolution.

The four phases of execution are:
1. **`status` (`AiClient::status`)**: Determines if a feature/role is usable [crates/ai-client/src/client.rs:5-7]. It evaluates whether a model is chosen, connections are active, and an adapter is registered, returning a [`RoleStatus`] enum (`RoleStatus::Ready` or `RoleStatus::Unavailable`) [crates/ai-client/src/client.rs:43-50].
2. **`plan` (`AiClient::plan`)**: Resolves the role, checks request parameters against model specifications, and builds a [`Disclosure`] object detailing what data would leave the machine [crates/ai-client/src/client.rs:8-10]. No secrets are read and no network requests are made during planning.
3. **Consent Check**: The application checks [`Plan::needs_consent`] against its [`ConsentLedger`] [crates/ai-client/src/client.rs:10-12]. If required, the disclosure is presented to the user, and agreement is recorded.
4. **`start` (`AiClient::start`)**: Re-checks consent to ensure it cannot be bypassed, reads the secret key from the credential backend, constructs the provider instance via [`ProviderFactory`], and submits the job [crates/ai-client/src/client.rs:12-14].

```mermaid
title "Natural-Language-To-Code-Lifecycle-Bridge"
graph TD
    subgraph "NaturalLanguageSpace"
        A["App Feature UI"]
        B["User Consent Prompt"]
    end
    subgraph "CodeEntitySpace"
        C["AiClient::status(role)"] --> D{"RoleStatus"}
        D -->|Ready| E["AiClient::plan(role, request)"]
        D -->|Unavailable| Z["Show plain reason"]
        E --> F["Plan::needs_consent(ledger)"]
        F -->|True| B
        F -->|False| G["AiClient::start(plan, ledger)"]
        B -->|Agreed| G
        G --> H["Job"]
    end
    A --> C
```

Sources: `crates/ai-client/src/client.rs`

---

## 2. Job Execution, Polling, and Completion

Once `AiClient::start` succeeds, it yields a [`Job`] struct containing a shared provider reference (`Arc<dyn Provider>`), a [`JobId`], and an optional audit recorder (`Option<Arc<Recorder>>`) [crates/ai-client/src/client.rs:126-132].

The `Job` interface provides primitives for interacting with active asynchronous operations:
- [`Job::poll`]: Queries the underlying provider for a [`JobSnapshot`] and observers state transitions via the history recorder [crates/ai-client/src/client.rs:153-159].
- [`Job::cancel`]: Requests cancellation from the provider [crates/ai-client/src/client.rs:161-163].
- [`Job::wait`]: Blocks while polling at regular intervals until completion, timeout, or failure [crates/ai-client/src/client.rs:165-189].

```mermaid
title "Code-Entity-Space-Job-Poll-Flow"
graph TD
    subgraph "ExecutionSpace"
        J["Job::poll()"] --> P["Provider::poll(JobId)"]
        P --> S["JobSnapshot"]
        S --> T{"Recorder::observe()"}
        T -->|TerminalState| F["Finished"]
        T -->|Running| U["Return Snapshot"]
    end
```

Sources: `crates/ai-client/src/client.rs`

---

## 3. History Recording and Audit Trail

Audit logging is managed by `crates/ai-client/src/history.rs` [crates/ai-client/src/history.rs:1-166]. To prevent disk I/O failures from disrupting core app functionality, history logging uses a non-blocking, defensive design where write errors are caught and dropped [crates/ai-client/src/history.rs:4-5].

Key components in history recording include:
- [`begin`]: Appends a [`StartRecord`] to the history file when a job is successfully submitted, returning a active [`Recorder`] [crates/ai-client/src/history.rs:141-152].
- [`Recorder::observe`]: Intercepts polled job states (`JobState::Succeeded`, `JobState::Failed`, `JobState::Cancelled`) and appends an [`EndRecord`] once upon reaching a terminal state [crates/ai-client/src/history.rs:103-116].
- [`refused`]: Records a coupled start/end audit entry when a request is rejected before a provider job can be instantiated [crates/ai-client/src/history.rs:155-166].

Sources: `crates/ai-client/src/history.rs`

---

## 4. End-to-End Flow and Adoption Tests

The execution flow contract is verified by comprehensive integration test suites located in `crates/ai-client/tests/flow.rs` [crates/ai-client/tests/flow.rs:1-210] and `crates/ai-client/tests/third_party_adoption.rs` [crates/ai-client/tests/third_party_adoption.rs:1-174].

| Test Suite File | Focus Area | Key Invariants Verified |
| --- | --- | --- |
| `crates/ai-client/tests/flow.rs` [crates/ai-client/tests/flow.rs:1-210] | End-to-end client lifecycle | Missing connections yield safe unavailable statuses; local models execute without consent; overrides correctly supersede defaults [crates/ai-client/tests/flow.rs:162-204]. |
| `crates/ai-client/tests/third_party_adoption.rs` [crates/ai-client/tests/third_party_adoption.rs:1-174] | Third-party vendor integration | Independent apps share store files but maintain isolated consent ledgers; missing adapters fail gracefully at plan time without reading credentials [crates/ai-client/tests/third_party_adoption.rs:154-174]. |

Sources: `crates/ai-client/tests/flow.rs`, `crates/ai-client/tests/third_party_adoption.rs`

---

# Page: Connection Management and Secrets

# Connection Management and Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/manage.rs](crates/ai-client/src/manage.rs)
- [crates/ai-client/src/manage/slot.rs](crates/ai-client/src/manage/slot.rs)
- [crates/ai-client/tests/manage.rs](crates/ai-client/tests/manage.rs)
- [crates/ai-client/tests/manage_race.rs](crates/ai-client/tests/manage_race.rs)
- [crates/ai-egui/src/consent.rs](crates/ai-egui/src/consent.rs)
- [crates/ai-egui/src/progress.rs](crates/ai-egui/src/progress.rs)
- [crates/ai-egui/src/status.rs](crates/ai-egui/src/status.rs)
- [crates/ai-native/src/secrets/env.rs](crates/ai-native/src/secrets/env.rs)

</details>



The `ConnectionManager` coordinates the lifecycle of user connections, api keys, and local/remote endpoint configurations across craft applications. It serves as the single transactional writer to both the shared store file (`SharedStore`) and the underlying secret backend (`SecretStore`), ensuring secrets never leak into plain-text configuration files or logs.

Sources: `crates/ai-client/src/manage.rs:1-19`()

---

## 1. Core Components and KeyState

The connection management layer exposes high-level status types and structures consumed by both launchers and fallback configuration screens.

- `KeyState`: Represents whether a connection's required secret is present. Variants include `NotNeeded`, `Saved`, `Missing`, and `Unreadable` [crates/ai-client/src/manage.rs:38-48]().
- `ConnectionView`: Bundles a core `Connection` object, its resolved `KeyState`, and the number of active `bindings` [crates/ai-client/src/manage.rs:50-57]().
- `ConnectionManager`: The main entry point containing the `SharedStore`, a thread-safe `SecretStore` trait object, and a `ProviderFactory` used for probing endpoints [crates/ai-client/src/manage.rs:107-122]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CM["ConnectionManager\ncrates/ai-client/src/manage.rs"]
        SS["SharedStore\ncrates/ai-native/src/shared.rs"]
        SStore["SecretStore\ncrates/ai-native/src/secrets/mod.rs"]
        KS["KeyState\ncrates/ai-client/src/manage.rs"]
    end
    
    CM -->|"reads/writes"| SS
    CM -->|"reads/writes"| SStore
    CM -->|"evaluates"| KS
```
*Figure 1: Core connection management entities.*

Sources: `crates/ai-client/src/manage.rs:38-122]()`

---

## 2. The Save Pipeline and Slot Generation

When saving a connection draft via `ConnectionManager::save`, keys are written to isolated, newly generated slots *before* any shared file lock is acquired. This design prevents slow keychain prompts from blocking concurrent file access.

1. **Draft Validation**: The draft is validated using `ConnectionDraft::prepare` [crates/ai-client/src/manage.rs:183-186]().
2. **Slot Generation**: If a key is required, a unique `SecretRef` slot is generated using process IDs, wall-clock time, and an atomic counter via `craft_ai_client::manage::slot::fresh` [crates/ai-client/src/manage/slot.rs:12-23]() without accessing disk.
3. **Secret Store Write**: The key is committed to the `SecretStore` with no file locks held [crates/ai-client/src/manage.rs]().
4. **Shared Store Commit**: The shared configuration file is updated under a lock to point the connection ID to the new `SecretRef`.
5. **Cleanup**: The previously used secret slot is deleted. If a failure occurs during file writing, the newly written slot is dropped, leaving existing state intact.

```mermaid
sequenceDiagram
    participant NLE["Draft Input Space"]
    participant CM as "ConnectionManager::save\ncrates/ai-client/src/manage.rs"
    participant Slot as "slot::fresh\ncrates/ai-client/src/manage/slot.rs"
    participant Secrets as "SecretStore::set\ncrates/ai-native/src/secrets"
    participant File as "SharedStore::update\ncrates/ai-native/src/shared.rs"

    NLE->>CM: "Submit ConnectionDraft"
    CM->>Slot: "Generate fresh SecretRef"
    Slot-->>CM: "Return un-locked slot reference"
    CM->>Secrets: "Write key to slot (no file lock)"
    Secrets-->>CM: "Key stored"
    CM->>File: "Acquire file lock & update pointer"
    File-->>CM: "File updated successfully"
    CM->>Secrets: "Delete retired slot key"
```
*Figure 2: Save pipeline data flow and function mapping.*

Sources: `crates/ai-client/src/manage.rs:183-200](), [crates/ai-client/src/manage/slot.rs:12-23]()`

---

## 3. Delete and Test Pipelines

### Deletion Pipeline
The `ConnectionManager::delete` method removes a connection entry and cascades changes to clear dependent application tool bindings in a single locked atomic file transaction. Afterward, it attempts to remove the corresponding secret from the `SecretStore` unless another connection references the same locator string [crates/ai-client/src/manage.rs]() (tested in `crates/ai-client/tests/manage.rs`) [crates/ai-client/tests/manage.rs:1-201]().

### Test Pipeline
The `ConnectionManager::test` pipeline invokes a lightweight HTTP probe against the target endpoint using short timeouts without modifying persistence stores or writing keys to disk [crates/ai-client/src/manage.rs](). It leverages the `ProviderFactory` to construct an appropriate adapter runner and returns a `TestReport` containing available models and latency metrics [crates/ai-client/src/manage.rs:96-105]().

Sources: `crates/ai-client/src/manage.rs:96-105](), [crates/ai-client/tests/manage.rs:1-201]()`

---

## 4. Race-Safety and Keychain-Store Isolation

To ensure multiple processes or threads can save credentials simultaneously without race conditions or deadlocks, `ConnectionManager` enforces strict lock boundaries:

- **Lock Scope**: The `SharedStore` file lock is **never** held while calling external secret backends (`SecretStore::set` or `SecretStore::delete`), as OS keychains can block on background daemons or user biometric prompts [crates/ai-client/src/manage.rs:176-182]().
- **Unique Slot Isolation**: Concurrent saves generate distinct non-overlapping slot references (`SecretRef`), preventing one thread from accidentally overwriting or deleting another thread's credentials mid-save.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        TC["test: the_file_lock_is_free_while_the_keychain_is_written\ncrates/ai-client/tests/manage_race.rs"]
        Hook["SecretStore Hook\ncrates/ai-client/tests/manage_race.rs"]
        SS_Upd["SharedStore::update\ncrates/ai-native/src/shared.rs"]
    end
    
    TC -->|"intercepts before_set"| Hook
    Hook -->|"spawns concurrent thread"| SS_Upd
    SS_Upd -->|"succeeds immediately while keychain write is pending"| TC
```
*Figure 3: Race-safety verification mapping for file lock isolation during keychain writes.*

Sources: `crates/ai-client/tests/manage_race.rs:1-178]()`

---

# Page: Tool Desk, Bindings and Picker Logic

# Tool Desk, Bindings and Picker Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/picker.rs](crates/ai-client/src/picker.rs)
- [crates/ai-client/src/picker_presets.rs](crates/ai-client/src/picker_presets.rs)
- [crates/ai-client/src/popup.rs](crates/ai-client/src/popup.rs)
- [crates/ai-client/src/tools.rs](crates/ai-client/src/tools.rs)
- [crates/ai-client/tests/one_binding.rs](crates/ai-client/tests/one_binding.rs)
- [crates/ai-client/tests/picker_presets.rs](crates/ai-client/tests/picker_presets.rs)
- [crates/ai-client/tests/picks.rs](crates/ai-client/tests/picks.rs)
- [crates/ai-client/tests/popup.rs](crates/ai-client/tests/popup.rs)
- [crates/ai-client/tests/recommended.rs](crates/ai-client/tests/recommended.rs)
- [crates/ai-egui/src/picker.rs](crates/ai-egui/src/picker.rs)
- [crates/ai-egui/tests/picker_view.rs](crates/ai-egui/tests/picker_view.rs)
- [crates/ai-native/src/catalog_file.rs](crates/ai-native/src/catalog_file.rs)
- [crates/ai-native/src/lib.rs](crates/ai-native/src/lib.rs)

</details>



This leaf page details the implementation of the launcher-side `ToolDesk`, global suite-wide bindings, single-binding rules, model picker data structures, grouping states, presets, and the missing-model popup state within the `craft-ai-client` and `craft-ai-egui` crates.

---

## 1. ToolDesk and Global Tool-to-Model Mappings

The `ToolDesk` struct (`[crates/ai-client/src/tools.rs:71-75]()`) provides the launcher's administrative interface over AI features. It coordinates role resolution, suite-wide default bindings, and sample executions across multiple applications.

A tool corresponds to a `Role` whose identifier maps to specific capabilities and input parameters (e.g., `select-subject`) (`[crates/ai-client/src/tools.rs:1-8]()`). The suite-wide choice is maintained as a launcher default binding inside the shared persistence store (`[crates/ai-client/src/tools.rs:111-123]()`). Any application declaring the same role inherits this default automatically unless an explicit per-app override is registered (`[crates/ai-client/tests/one_binding.rs:1-10]()`).

Key methods on `ToolDesk`:
- `ToolDesk::new`: Initializes the desk with an `AiClient` proxy, `SharedStore`, and optional `ConsentFile` (`[crates/ai-client/src/tools.rs:78-84]`).
- `ToolDesk::choose`: Validates that a model can satisfy the role requirements before recording a new default binding atomically (`[crates/ai-client/src/tools.rs:127-150]`).
- `ToolDesk::auto_bind`: Iterates over unassigned roles, selecting local models first or falling back to the first available hosted connection (`[crates/ai-client/src/tools.rs:156-174]`).

```mermaid
graph TD
    UserAction["PersonSelectsModel"] -->|Calls| ToolDeskChoose["ToolDesk::choose"]
    ToolDeskChoose -->|Locks| SharedStoreLock["SharedStore::update"]
    SharedStoreLock -->|Executes| CheckTool["Store::check_tool"]
    CheckTool -->|Validates| ResolveRole["craft_ai_core::role::resolve"]
    ResolveRole -->|Writes| SetDefaultBinding["set_default"]
    SetDefaultBinding -->|Updates| StoreFile["StoreFile defaults"]

    Sources: crates/ai-client/src/tools.rs:127-150
```

Sources: `crates/ai-client/src/tools.rs:71-150`, `crates/ai-client/tests/one_binding.rs:1-10`

---

## 2. Bindings and Single-Binding Rules

The architecture enforces a "one binding, every app" model. The suite maintains a single shared store file (`StoreFile`) containing a `defaults` vector of `Binding` items (`[crates/ai-client/tests/one_binding.rs:101-106]()`). 

The single-binding invariant relies on the following logic:
1. When an application queries its `AiClient::status(role)`, it inspects local overrides first, then falls back to the suite default defined by the launcher (`[crates/ai-client/tests/one_binding.rs:90-106]()`).
2. Race safety between multiple concurrent processes (e.g., `photocraft`, `lightcraft`, and `launcher`) is guaranteed by wrapping store updates in `SharedStore::update`, which executes file-level locking and atomic write mechanics (`[crates/ai-client/src/tools.rs:138-148]()`).
3. An app can declare its own override via `AiClient::bind`, which creates an entry in `StoreFile::apps` without disturbing the global launcher default (`[crates/ai-client/tests/one_binding.rs:129-149]()`).

```mermaid
graph TD
    NaturalLanguageSpace_AppCall["AppStatusRequest"] --> CodeEntitySpace_AiClientStatus["AiClient::status"]
    CodeEntitySpace_AiClientStatus --> CodeEntitySpace_LoadStore["SharedStore::load"]
    CodeEntitySpace_LoadStore --> CodeEntitySpace_ResolveBinding{"Has App Override?"}
    CodeEntitySpace_ResolveBinding -->|Yes| CodeEntitySpace_AppOverride["Return App Binding"]
    CodeEntitySpace_ResolveBinding -->|No| CodeEntitySpace_SuiteDefault["Return Launcher Default Binding"]

    Sources: crates/ai-client/tests/one_binding.rs:90-150
```

Sources: `crates/ai-client/tests/one_binding.rs:1-150`, `crates/ai-client/src/tools.rs:138-148`

---

## 3. Picker Views, Groups, and Presets

The picker maps a tool-first model selection workflow (`[crates/ai-client/src/picker.rs:1-10]()`). `AiClient::picker` constructs a `PickerView` containing current choices, computed presets, and categorized provider groups (`[crates/ai-client/src/picker.rs:91-133]()`).

### Group States (`GroupState`)
Providers and their underlying connections are categorized into distinct execution states (`[crates/ai-client/src/picker.rs:19-31]()`):
- `GroupState::Ready`: Models are fully configured, authenticated, and ready for execution.
- `GroupState::NeedsAdapter`: The backend engine lacks a compatible adapter binary or crate.
- `GroupState::NeedsKey`: The connection is established, but an authentication secret is missing from the secret store.
- `GroupState::SwitchedOff`: The connection is explicitly disabled in the configuration store.
- `GroupState::NotSetUp`: Uninstalled local runtimes or unconfigured cloud services.

### Presets and Reasons (`PickerPreset`)
Presets highlight optimal models based on capability rules (`[crates/ai-client/src/picker_presets.rs:11-21]`). The pricing unit (`PriceUnit`) adjusts dynamically depending on whether the capability targets images (`PriceUnit::Image`), video clips (`PriceUnit::Each`), or token-based text completions (`PriceUnit::MillionTokens`) (`[crates/ai-client/src/picker_presets.rs:26-41]()`). Reasons are formatted strictly from catalog metadata or provider assertions (e.g., lowest reported price or release date) (`[crates/ai-client/src/picker_presets.rs:43-65]()`).

```mermaid
graph TD
    ClientPicker["AiClient::picker"] --> LoadStore["SharedStore::load"]
    LoadStore --> CheckTool["Store::check_tool"]
    CheckTool --> GetBinding["binding_for"]
    GetBinding --> BuildGroups["connection_groups + unset_groups"]
    BuildGroups --> SortGroups["Sort by GroupState"]
    SortGroups --> ComputePresets["AiClient::presets_for"]
    ComputePresets --> ReturnView["PickerView struct"]

    Sources: crates/ai-client/src/picker.rs:107-133
```

Sources: `crates/ai-client/src/picker.rs:1-163`, `crates/ai-client/src/picker_presets.rs:1-96`, `crates/ai-egui/src/picker.rs:1-50`

---

## 4. Missing-Model Popup State

When a tool or role cannot run due to an unassigned binding or an invalid connection, `ToolDesk::missing_model` generates a popup state structure (`[crates/ai-client/src/tools.rs:94-109]()`).

The `MissingModel` struct packages:
- The target `RoleId` and human-readable title (`[crates/ai-client/src/tools.rs:103-105]()`).
- The failure reason string derived from `RoleStatus::Unavailable` (`[crates/ai-client/src/tools.rs:99-101]()`).
- A fully populated `PickerView` instance providing remediation paths, setup options, and setup links (`[crates/ai-client/src/tools.rs:106-107]()`).

```mermaid
graph TD
    AppExecution["App Execution / Status Check"] -->|Returns| RoleUnavailable["RoleStatus::Unavailable"]
    RoleUnavailable -->|Triggered| MissingModelQuery["ToolDesk::missing_model"]
    MissingModelQuery -->|Calls| ClientPicker["AiClient::picker"]
    ClientPicker -->|Returns| PickerViewData["PickerView (Groups & Presets)"]
    PickerViewData -->|Wraps| MissingModelStruct["MissingModel struct"]
    MissingModelStruct -->|Renders| EguiPopup["egui Popup Widget"]

    Sources: crates/ai-client/src/tools.rs:94-109, crates/ai-client/tests/popup.rs:148-170
```

Sources: `crates/ai-client/src/tools.rs:94-109`, `crates/ai-client/tests/popup.rs:1-217`

---

# Page: Provider Factory and Local Routing

# Provider Factory and Local Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/declarative.rs](crates/ai-client/src/declarative.rs)
- [crates/ai-client/src/engine.rs](crates/ai-client/src/engine.rs)
- [crates/ai-client/src/engines.rs](crates/ai-client/src/engines.rs)
- [crates/ai-client/src/factory.rs](crates/ai-client/src/factory.rs)
- [crates/ai-client/src/local.rs](crates/ai-client/src/local.rs)
- [crates/ai-client/src/picker_groups.rs](crates/ai-client/src/picker_groups.rs)
- [crates/ai-client/tests/declarative.rs](crates/ai-client/tests/declarative.rs)
- [crates/ai-client/tests/engine_advice.rs](crates/ai-client/tests/engine_advice.rs)
- [crates/ai-client/tests/engines.rs](crates/ai-client/tests/engines.rs)
- [crates/ai-client/tests/local.rs](crates/ai-client/tests/local.rs)
- [crates/ai-client/tests/local_burn.rs](crates/ai-client/tests/local_burn.rs)
- [crates/ai-client/tests/local_routes.rs](crates/ai-client/tests/local_routes.rs)
- [crates/ai-client/tests/picker.rs](crates/ai-client/tests/picker.rs)
- [crates/ai-declarative/src/lib.rs](crates/ai-declarative/src/lib.rs)
- [crates/ai-declarative/tests/direct.rs](crates/ai-declarative/tests/direct.rs)
- [crates/ai-engine/Cargo.toml](crates/ai-engine/Cargo.toml)
- [crates/ai-engine/src/job.rs](crates/ai-engine/src/job.rs)
- [crates/ai-engine/src/lib.rs](crates/ai-engine/src/lib.rs)
- [crates/ai-engine/src/provider.rs](crates/ai-engine/src/provider.rs)

</details>



## Purpose and Scope

This page documents the instantiation and routing layer of `craft-ai-client`, covering how saved connections are mapped to working provider instances via `ProviderFactory` and `BuildFn` [crates/ai-client/src/factory.rs:1-28](), how local model runners are integrated via `engines.rs` [crates/ai-client/src/engines.rs:1-11](), how local routes and native weights are configured via `local.rs` [crates/ai-client/src/local.rs:1-31](), and how UI picker groups are constructed in `picker_groups.rs` [crates/ai-client/src/picker_groups.rs:1-13]().

---

## 1. ProviderFactory and BuildFn Registry

The `ProviderFactory` struct maps string-based provider names (such as `openai`, `ollama`, `artcraft-omni`, `bfl`, and `comfyui`) to concrete adapter instantiation functions (`BuildFn`) [crates/ai-client/src/factory.rs:27-57](). 

### Key Types and Structures

- `BuildFn`: A type alias for a thread-safe closure that accepts a `Connection` reference and an optional `SecretString` token, producing a thread-safe `Provider` trait object wrapped in an `Arc`, or an `AiError` [crates/ai-client/src/factory.rs:27-28]().
- `ProviderFactory`: Manages the builder registry, accelerator configurations (`GpuVendor`), ComfyUI workflow paths, declarative spec directories, media persistence configurations, and network request timeouts [crates/ai-client/src/factory.rs:42-57]().

```
graph TD
    subcode["craft_ai_client::factory"]
    PF["ProviderFactory"] --> BF["BuildFn"]
    PF --> OF["OPENAI_FAMILY"]
    PF --> AC["ArtCraftProvider"]
    PF --> BFL["BflProvider"]
    PF --> SD["SeedanceProvider"]
    PF --> VX["VertexProvider"]
    OF --> OP["OpenAiProvider"]
```
*Diagram 1: ProviderFactory Registry Architecture linking configuration names to code entity space.*

Sources: `[crates/ai-client/src/factory.rs:27-57]()`

---

## 2. Engine Integration and Lifecycle (`engines.rs`)

Local execution engines (such as `candle` or `burn`) require a mechanism to translate saved connection records into long-lived `EngineProvider` instances [crates/ai-client/src/engines.rs:11-37]().

### The `Kept` Cache

Because loading model weights into memory is resource-intensive and stateful (e.g., SAM 3 retains feature maps between runs), the client avoids reinstantiating providers on every single job execution [crates/ai-client/src/engines.rs:40-46](). The `Kept` structure maintains a synchronized map of active providers per connection, validating weight file signatures before reusing existing instances [crates/ai-client/src/engines.rs:47-76]().

```
graph TD
    Client["AiClient"] -->|Calls build| PF["ProviderFactory"]
    PF -->|Delegates to Kept| K["Kept"]
    K -->|Checks shape & hash| EP["EngineProvider"]
    EP -->|Loads weights once| MR["ModelRunner"]
```
*Diagram 2: Engine Provider Caching Data Flow mapping execution requests to code entities.*

Sources: `[crates/ai-client/src/engines.rs:11-76]()`

---

## 3. Local Routing and Tool Activation (`local.rs`)

The `local.rs` module provides methods on `ToolDesk` to register local loopback connections (such as ComfyUI instances) or native model weights (`candle`, `burn`) and bind tools automatically if no explicit user choice exists [crates/ai-client/src/local.rs:42-149]().

### Core Structs

- `LocalRoute`: Represents the precise local connection, model ID, provider name, endpoint URL, and optional weights file for an app-run model [crates/ai-client/src/local.rs:23-31]().
- `LocalEnabled`: Returned by `ToolDesk::enable_local` or `ToolDesk::enable_native`, indicating whether the tool was bound immediately or left untouched because an existing preference was present [crates/ai-client/src/local.rs:34-40]().

```
graph TD
    TD["ToolDesk::enable_local"] -->|Validates recipe| L["LocalRoute"]
    TD -->|Registers connection| SS["SharedStore"]
    TD -->|Binds role if unset| B["Binding"]
    AC["AiClient::local_file_for"] -->|Queries route| L
```
*Diagram 3: Local Routing and Tool Binding interactions.*

Sources: `[crates/ai-client/src/local.rs:22-149]()`

---

## 4. Picker Groups and View Construction (`picker_groups.rs`)

The `picker_groups.rs` module contains pure functions over the shared store that assemble UI model picker views [crates/ai-client/src/picker_groups.rs:1-13]().

### Key Functions

- `binding_لل` / `binding_for`: Resolves the active binding for a role by checking per-app overrides before falling back to launcher defaults [crates/ai-client/src/picker_groups.rs:16-26]().
- `connection_groups`: Iterates over store connections, filtering models that satisfy capability requirements (`fits`), and determines group states (`GroupState::Ready`, `GroupState::NeedsKey`, `GroupState::SwitchedOff`) [crates/ai-client/src/picker_groups.rs:39-95]().
- `unset_groups`: Evaluates setup options from feature catalogues to expose unconfigured remote services or local installs as greyed-out options (`GroupState::NotSetUp`) [crates/ai-client/src/picker_groups.rs:99-151]().

Sources: `[crates/ai-client/src/picker_groups.rs:1-151]()`

---

# Page: Model Folders and Folder Desk

# Model Folders and Folder Desk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-core/src/model_folders.rs](crates/ai-core/src/model_folders.rs)

</details>



This page details the model folder management architecture within `craft-ai-integrations`. It covers the core data model (`craft-ai-core`), the application-level control plane via `FolderDesk` (`crates/ai-client`), read-only folder scanning heuristics and safety limits (`crates/ai-comfy-env`), and `extra_model_paths.yaml` serialization for external runtime integration.

---

## 1. Core Data Structures and Invariants

Model folders represent directories on the local host where a user stores AI weights (checkpoints, VAEs, LoRAs, etc.). The core crate defines pure data structures and validation rules that compile safely for WebAssembly targets without touching the file system.

- [`ModelFolder`]: Represents a registered folder, its unique identifier, absolute path, origin (`FolderOrigin::Chosen` vs `FolderOrigin::ComfyUi`), default download status, and a map of model kinds (`KINDS`) to their relative sub-folders [crates/ai-core/src/model_folders.rs:43-69]().
- [`FolderError`]: Enumeration of validation failures checked by [`validate_folders`], ensuring absolute paths, unique IDs, size caps (`MAX_FOLDERS`), and sub-folder confinement (`is_subfolder`) [crates/ai-core/src/model_folders.rs:71-182]().

```mermaid
graph TD
    subgraph "Core Entity Space"
        A["ModelFolder"/.src/model_folders.rs:56/] --> B["FolderOrigin"/.src/model_folders.rs:46/]
        A --> C["KINDS"/.src/model_folders.rs:29/]
        D["FolderError"/.src/model_folders.rs:73/] --> E["validate_folders"/.src/model_folders.rs:144/]
    end
    
    Sources: crates/ai-core/src/model_folders.rs:29-182
```
*Sources: `crates/ai-core/src/model_folders.rs:29-182`*

---

## 2. Folder Desk Operations and Client API

The `FolderDesk` struct manages the orchestration of adding, scanning, updating defaults, and removing folders through the persistent [`SharedStore`] [crates/ai-client/src/folders.rs:22-176]().

### Key Functions and Control Flow

- `FolderDesk::add`: Registers an absolute path, executes a read-only scan via `scan()`, assigns a unique identifier, and persists the entry [crates/ai-client/src/folders.rs:36-86]().
- `FolderDesk::add_new`: Creates missing parent directories on disk using `std::fs::create_dir_all` before delegating to `add()` [crates/ai-client/src/folders.rs:90-100]().
- `FolderDesk::rescan`: Re-runs discovery on an existing folder ID, updating the `kinds` mapping in-place without touching physical files [crates/ai-client/src/folders.rs:102-113]().
- `FolderDesk::set_default`: Designates the active download target, enforcing that read-only `FolderOrigin::ComfyUi` mounts cannot receive downloads [crates/ai-client/src/folders.rs:115-128]().
- `FolderDesk::remove`: Drops a folder from registry and automatically reassigns the default flag to the next available chosen folder [crates/ai-client/src/folders.rs:130-146]().

```mermaid
sequenceDiagram
    participant App as "Application Layer"
    participant Desk as "FolderDesk"
    participant Scan as "scan_model_folder"
    participant Store as "SharedStore"

    App->>Desk: "add(path, label)" [crates/ai-client/src/folders.rs:36]
    Desk->>Scan: "scan(path)" [crates/ai-client/src/folders.rs:45]
    Scan-->>Desk: "FolderScan" [crates/ai-comfy-env/src/model_folder_scan.rs:56]
    Desk->>Store: "update(|store| store.model_folders.push(...))" [crates/ai-client/src/folders.rs:55]
    Store-->>Desk: "ModelFolder added"
    Desk-->>App: "FolderAdded { folder, scan }" [crates/ai-client/src/folders.rs:82]
```
*Sources: `crates/ai-client/src/folders.rs:36-146`, `crates/ai-comfy-env/src/model_folder_scan.rs:56-65`*

---

## 3. Folder Scanning and Heuristics

The `ai-comfy-env` crate implements recursive, read-only directory scanning to categorize model files into known ComfyUI subfolder categories (`checkpoints`, `vae`, `loras`, etc.) [crates/ai-comfy-env/src/model_folder_scan.rs:1-158]().

### Basis of Categorization

When a file is encountered, its classification is determined on a descending priority of evidence (`Basis`) [crates/ai-comfy-env/src/model_folder_scan.rs:3-9]:
1. [`Basis::Recipe`]: The filename and exact byte size match a known registry item [crates/ai-comfy-env/src/model_folder_scan.rs:40].
2. [`Basis::FolderName`]: Parent directories contain known tokens (e.g., `vae`, `loras`, `unet`) [crates/ai-comfy-env/src/model_folder_scan.rs:41,81].
3. [`Basis::FileHeader`]: For `.safetensors` files, the JSON header tensor names are parsed (up to `MAX_HEADER_BYTES`) to infer architecture [crates/ai-comfy-env/src/model_folder_scan.rs:42,100].

```mermaid
graph TD
    Start["Found Model File"] --> CheckRecipe{"Matches KnownFile Recipe?"}
    CheckRecipe -- Yes --> BasisRecipe["Basis::Recipe"]
    CheckRecipe -- No --> CheckFolder{"Parent Folder Matches Known Kind?"}
    CheckFolder -- Yes --> BasisFolder["Basis::FolderName"]
    CheckFolder -- No --> CheckHeader{"Safetensors Header Tensor Match?"}
    CheckHeader -- Yes --> BasisHeader["Basis::FileHeader"]
    CheckHeader -- No --> Unrecognized["Unrecognised (Ignored)"]

    Sources: crates/ai-comfy-env/src/model_folder_scan.rs:38-43,81-146
```
*Sources: `crates/ai-comfy-env/src/model_folder_scan.rs:38-43`, `crates/ai-comfy-env/src/model_folder_scan.rs:81-146`*

### Safety Limits
To prevent denial-of-service vectors when scanning arbitrary user drives, bounds are strictly enforced [crates/ai-comfy-env/src/model_folder_scan.rs:12-14]:
- `MAX_DEPTH`: 6 sub-directory levels [crates/ai-comfy-env/src/model_folder_scan.rs:22].
- `MAX_FILES`: 2,000 model files [crates/ai-comfy-env/src/model_folder_scan.rs:23].
- `MAX_ENTRIES`: 200,000 total file system entries [crates/ai-comfy-env/src/model_folder_scan.rs:24].
- `MAX_HEADER_BYTES`: 16 MiB read cap on `.safetensors` headers [crates/ai-comfy-env/src/model_folder_scan.rs:25].

---

## 4. Extra Model Paths Rendering and YAML Integration

To share the suite's model directories with external ComfyUI runtimes without mutating user configuration files, `FolderDesk::write_extra_paths` renders an `extra_model_paths.yaml` configuration file [crates/ai-client/src/folders.rs:150-168]().

- [`render_extra_paths`]: Iterates over `FolderOrigin::Chosen` entries, outputting safe YAML nodes containing `base_path`, `is_default`, and sub-folder routing mappings [crates/ai-comfy-env/src/extra_paths.rs:18-56].
- [`parse_extra_paths`]: Parses the custom YAML subset back into memory, validating path boundaries and rejecting parent traversal components (`..`) [crates/ai-comfy-env/src/detect.rs:106-165].

```mermaid
graph LR
    Folders["Vec<ModelFolder>"] --> Render["render_extra_paths()"/.src/extra_paths.rs:18/]
    Render --> File["extra_model_paths.yaml"/.src/folders.rs:151/]
    File --> ComfyUI["ComfyUI Runtime (--extra-model-paths-config)"]
    File --> Parse["parse_extra_paths()"/.src/detect.rs:106/]
    Parse --> Validation["Round-Trip Verification"]

    Sources: crates/ai-comfy-env/src/extra_paths.rs:18-56, crates/ai-comfy-env/src/detect.rs:106-165
```
*Sources: `crates/ai-comfy-env/src/extra_paths.rs:18-56`, `crates/ai-comfy-env/src/detect.rs:106-165`*

---

## 5. Integration Tests and Behavioral Contracts

Comprehensive integration tests in `crates/ai-client/tests/folders.rs` verify the end-to-end correctness of `FolderDesk` and storage semantics:

- `a_folder_is_read_stored_and_the_first_becomes_the_default`: Asserts correct ID generation (`my-models`), origin tagging, kind extraction (`vae`, `loras`), and multi-app store sharing [crates/ai-client/tests/folders.rs:59-72]().
- `nothing_in_the_folder_is_changed_by_adding_rescanning_or_removing`: Verifies that folder operations remain strictly read-only relative to physical disk assets [crates/ai-client/tests/folders.rs:74-83]().
- `the_same_folder_cannot_be_added_twice_however_it_is_spelled`: Tests canonical normalization and duplicate registration refusal [crates/ai-client/tests/folders.rs:85-94]().
- `the_extra_paths_file_matches_the_folders_and_is_replaced_not_added_to`: Validates atomic replacement via `.tmp` file staging and round-trip parsing [crates/ai-client/tests/folders.rs:171-206]().

Sources: `crates/ai-client/tests/folders.rs:1-207`

---

# Page: Provider Adapters

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-bfl/Cargo.toml](crates/ai-bfl/Cargo.toml)
- [crates/ai-bfl/src/http.rs](crates/ai-bfl/src/http.rs)
- [crates/ai-comfyui/src/http.rs](crates/ai-comfyui/src/http.rs)
- [crates/ai-sam3/Cargo.toml](crates/ai-sam3/Cargo.toml)
- [crates/ai-sam3/src/lib.rs](crates/ai-sam3/src/lib.rs)
- [crates/ai-seedance/Cargo.toml](crates/ai-seedance/Cargo.toml)
- [crates/ai-seedance/src/http.rs](crates/ai-seedance/src/http.rs)
- [crates/ai-vertex/Cargo.toml](crates/ai-vertex/Cargo.toml)
- [crates/ai-vertex/src/lib.rs](crates/ai-vertex/src/lib.rs)

</details>



The provider adapters layer bridges the abstract `Provider` interface defined in `craft-ai-core` with concrete remote hosted APIs and local runtimes. All adapters share uniform hardening conventions—such as centralized TLS configuration, explicit proxy routing, disabled HTTP redirects, and bounded response body reading—enforced through `craft-ai-http`. 

As a parent overview, this page summarizes the hosted and local provider families. For implementation specifics, consult the per-adapter child pages.

```mermaid
graph TD
    ProviderTrait["craft-ai-core::Provider"] --> OpenAi["craft-ai-openai"]
    ProviderTrait --> Vertex["craft-ai-vertex::VertexProvider"]
    ProviderTrait --> Bfl["craft-ai-bfl::Http"]
    ProviderTrait --> Seedance["craft-ai-seedance::Http"]
    ProviderTrait --> Declarative["craft-ai-declarative"]
    OpenAi --> HttpLayer["craft-ai-http"]
    Vertex --> HttpLayer
    Bfl --> HttpLayer
    Seedance --> HttpLayer
    Declarative --> HttpLayer
```
Sources: `crates/ai-vertex/src/lib.rs:1-94`, `crates/ai-seedance/src/http.rs:1-27`, `crates/ai-bfl/src/http.rs:1-29`

---

## 4.1 OpenAI-Compatible Adapter
The `ai-openai` crate provides standard chat and completion capabilities compatible with OpenAI and OpenAI-like endpoints (`chat.rs`, `jobs.rs`, `http.rs`). It supports custom endpoint overrides, custom headers, and is accompanied by the sibling `ai-artcraft` adapter.

For details, see [OpenAI-Compatible Adapter](#4.1).

Sources: `crates/ai-openai/Cargo.toml:1-22`

---

## 4.2 Image and Video Providers (Vertex, BFL, Seedance)
Specialized media generation adapters handle multimodal and image/video pipelines:
- **Google Vertex (`ai-vertex`)**: Express-mode Gemini image generation using `x-goog-api-key` headers [crates/ai-vertex/src/lib.rs:1-122] with strict API address validation [crates/ai-vertex/src/lib.rs:66-75].
- **Black Forest Labs (`ai-bfl`)**: FLUX image and video integration authenticating via `x-key` headers [crates/ai-bfl/src/http.rs:1-64].
- **BytePlus ModelArk (`ai-seedance`)**: Seedance video generation using bounded Bearer-auth HTTP requests [crates/ai-seedance/src/http.rs:1-77].

All three adapters enforce strict response size ceilings (e.g., 48MB for Vertex images [crates/ai-vertex/src/lib.rs:138-146], 1MB for BFL/Ark replies [crates/ai-seedance/src/http.rs:45-54]) and reject automatic redirection.

For details, see [Image and Video Providers (Vertex, BFL, Seedance)](#4.2).

```mermaid
graph TD
    Req["Request"] --> Validate["Endpoint::parse & Address Check"]
    Validate --> Ureq["ureq::AgentBuilder"]
    Ureq --> Tls["craft-ai-http::tls_config()"]
    Ureq --> Prox["craft-ai-http::proxy_for()"]
    Ureq --> NoRedir["max_redirects(0)"]
    NoRedir --> BoundedRead["take(limit).read_to_end()"]
```
Sources: `crates/ai-vertex/src/lib.rs:54-94`, `crates/ai-seedance/src/http.rs:11-27`, `crates/ai-bfl/src/http.rs:13-29`

---

## 4.3 Declarative Adapters
The `ai-declarative` crate allows providers to be described entirely through data files (`flow.rs`, `http.rs`), defining endpoints, parameters, and transformation rules without writing custom Rust boilerplate per provider.

For details, see [Declarative Adapters](#4.3).

Sources: `crates/ai-declarative/Cargo.toml:1-22`

---

## 4.4 Shared HTTP Layer (`craft-ai-http`)
Centralizes all HTTP client initialization across adapters. It manages root TLS certificates (`tls_config()`), environment proxy resolution (`proxy_for()`), and enforces workspace-wide security invariants like disabled redirect following and strict content length limits.

For details, see [Shared HTTP Layer (craft-ai-http)](#4.4).

Sources: `crates/ai-vertex/src/lib.rs:76-86`, `crates/ai-seedance/src/http.rs:13-21`, `crates/ai-bfl/src/http.rs:15-23`

---

# Page: OpenAI-Compatible Adapter

# OpenAI-Compatible Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-artcraft/src/http.rs](crates/ai-artcraft/src/http.rs)
- [crates/ai-openai/src/chat.rs](crates/ai-openai/src/chat.rs)
- [crates/ai-openai/src/http.rs](crates/ai-openai/src/http.rs)
- [crates/ai-openai/src/jobs.rs](crates/ai-openai/src/jobs.rs)
- [crates/ai-openai/tests/custom.rs](crates/ai-openai/tests/custom.rs)
- [crates/ai-openai/tests/provider.rs](crates/ai-openai/tests/provider.rs)

</details>



The `ai-openai` crate provides a robust, production-grade adapter for any API conforming to the OpenAI Chat and Completions specification (including OpenAI itself, OpenRouter, and local engines like Ollama or LM Studio exposed via OpenAI-compatible endpoints). Its sibling crate, `ai-artcraft`, provides a parallel specialized adapter for ArtCraft's Omni API (`ai-artcraft/src/http.rs`). 

The adapter enforces strict security guarantees: zero redirect following, isolated credential handling, mandatory body size caps, and error redaction.

---

## 1. HTTP Layer and Security Hardening

The HTTP transport layer is encapsulated in `crates/ai-openai/src/http.rs` using a configured `ureq::Agent`. It guarantees that security credentials are never leaked via redirects or error messages.

### Key Architectural Behaviors
- **Redirects Disabled**: `max_redirects(0)` is strictly configured [crates/ai-openai/src/http.rs:42-43] so that an untrusted server cannot redirect an authenticated request (and its bearer token) to a malicious third-party host.
- **Credential Isolation**: Secrets are transmitted exclusively via the `Authorization: Bearer <key>` header [crates/ai-openai/src/http.rs:90-93], or via a custom header name when configured via `with_key_header` [crates/ai-openai/src/http.rs:57-60, 88-89].
- **Error Redaction**: Any error messages returned by remote servers pass through `Http::scrub()` to ensure raw API keys are stripped via `craft_ai_core::secret::redact` [crates/ai-openai/src/http.rs:170-172, 182-187].
- **Body Caps**: Success bodies are capped at `MAX_BODY` (128 MB) [crates/ai-openai/src/http.rs:21] and error bodies at `MAX_ERROR_BODY` (64 KB) [crates/ai-openai/src/http.rs:19] to mitigate denial-of-service vectors.
- **OpenRouter Cost Trust**: Cost fields reported in server responses are only trusted if `is_openrouter()` matches the exact host `openrouter.ai` [crates/ai-openai/src/http.rs:63-78, 175-180].

```mermaid
graph TD
    subgraph "Natural Language Space: Secure Transport & Redaction"
      A["Incoming API Request"] --> B["Http::post"]
      B --> C["ureq::Agent with max_redirects(0)"]
      C --> D["Inject Authorization / Custom Key Header"]
      D --> E["Remote OpenAI-Compatible Endpoint"]
      E --> F["Error Response with Leaked Key"]
      F --> G["Http::scrub via craft_ai_core::secret::redact"]
      G --> H["Cleaned AiError Returned to Application"]
    end
```
*Sources: `crates/ai-openai/src/http.rs:31-187`*

---

## 2. Chat Completions and Request Planning

Pure request formatting and response parsing reside in `crates/ai-openai/src/chat.rs`. This module contains zero I/O operations, making it fully testable via pure unit tests.

### Request Planning Flow (`chat.rs`)
1. **Input Validation & Message Ordering**: `plan()` iterates over request inputs (`req.inputs`) [crates/ai-openai/src/chat.rs:47]. Inputs mapped to `InputRole::System` are collected separately and hoisted to the front of the messages array [crates/ai-openai/src/chat.rs:45-73], preventing local chat template rejections. Non-text payloads are explicitly rejected [crates/ai-openai/src/chat.rs:58-62].
2. **Parameter Passthrough**: Whitelisted parameters (`temperature`, `top_p`, `max_tokens`, `seed`, `stop`, `frequency_penalty`, `presence_penalty`, `tools`, `tool_choice`, `response_format`) are copied directly into the JSON body [crates/ai-openai/src/chat.rs:23-34, 80-84].
3. **Structured Output**: If `response_format` is provided, `structured` mode is enabled [crates/ai-openai/src/chat.rs:89, 93], enforcing `application/json` parsing invariants on the completion text [crates/ai-openai/src/chat.rs:181-186].

```mermaid
graph TD
    subgraph "Code Entity Space: Request Planning"
      I1["Request Inputs & Params"] --> P1["chat::plan"]
      P1 --> M1["System Message Hoisting"]
      M1 --> P2["PASS_THROUGH Filter"]
      P2 --> CP["ChatPlan Struct (body, stream, structured)"]
    end
```
*Sources: `crates/ai-openai/src/chat.rs:36-95`*

---

## 3. Job Lifecycle, Worker Threads, and Registries

The `crates/ai-openai/src/jobs.rs` module manages asynchronous job execution adhering to the `Provider` contract (`submit`, `poll`, `cancel`).

### Concurrency Architecture
- **Worker Isolation**: Each submitted request spawns an independent worker thread named `craft-ai-<id>` via `Registry::spawn()` [crates/ai-openai/src/jobs.rs:143-178].
- **`JobCell` State Management**: Communication between the background worker thread and the main thread occurs through an `Arc<JobCell>` protected by a `Mutex<Inner>` [crates/ai-openai/src/jobs.rs:40-42]. Terminal states (`Succeeded`, `Failed`, `Cancelled`) are final; subsequent writes are dropped [crates/ai-openai/src/jobs.rs:59-102].
- **Registry Limits**: Active concurrent jobs are bounded by `max_active` [crates/ai-openai/src/jobs.rs:116-120, 150-155], and finished jobs are pruned when exceeding `KEEP_FINISHED` (64 entries) [crates/ai-openai/src/jobs.rs:25, 157-164].
- **Cancellation**: Calling `JobCell::cancel()` marks the state as `JobState::Cancelled` and purges pending events, terminating streamed loops early [crates/ai-openai/src/jobs.rs:96-102].

```mermaid
graph TD
    subgraph "Natural Language Space: Asynchronous Job Lifecycle"
      ClientCall["App calls Provider::submit"] --> RegistrySpawn["Registry::spawn creates JobCell & Thread"]
      RegistrySpawn --> WorkerThread["Worker runs run() -> run_chat() / run_image()"]
      WorkerThread --> PushEvents["Push Event / Output / TextDelta to JobCell"]
      ClientPoll["App polls Provider::poll"] --> SnapshotRead["JobCell::snapshot reads state and drains events"]
      UserCancel["App calls Provider::cancel"] --> CellCancel["JobCell::cancel halts thread output"]
    end
```
*Sources: `crates/ai-openai/src/jobs.rs:40-191`*

---

## 4. Custom Endpoint Support & Provider Conformance

Custom unlisted OpenAI-shaped servers are verified via `crates/ai-openai/tests/custom.rs` and standard conformance suites in `crates/ai-openai/tests/provider.rs`.

### Custom Endpoints Capabilities
- **Named Key Headers**: Allows alternate authentication headers (e.g., `x-api-key` or `api-key`) via `OpenAiConfig::with_key_header` while maintaining security invariants against redirection and token leakage [crates/ai-openai/tests/custom.rs:33-111].
- **Raw Model Listing**: `list_models` retrieves raw provider model catalogs without making arbitrary assumptions about chat capability mapping [crates/ai-openai/tests/custom.rs:133-151].
- **Conformance Rig**: Providers are validated using `craft_ai_core::conformance::run_lifecycle_paced`, ensuring compliance across text completions, streaming, structured JSON output, and cancellation [crates/ai-openai/tests/custom.rs:6-14, 78-86].

*Sources: `crates/ai-openai/tests/custom.rs:1-193`, `crates/ai-openai/tests/provider.rs:1-198*

---

## 5. Sibling Adapter (`ai-artcraft`)

The `ai-artcraft` crate provides a specialized adapter interacting with ArtCraft's Omni API endpoints (`crates/ai-artcraft/src/http.rs`).

### Key Differences from `ai-openai`
- **Single-Origin Base**: Interacts directly with ArtCraft's proprietary endpoint layout rather than generic OpenAI paths.
- **Strict Response Size Limits**: Responses are capped precisely at 1 MB (`1024 * 1024 + 1` bytes) to prevent memory exhaustion [crates/ai-artcraft/src/http.rs:46-63].
- **Error Mapping**: HTTP status codes are mapped to core domain error kinds (`Auth`, `Quota`, `RateLimited`, `InvalidRequest`, `Provider`) [crates/ai-artcraft/src/http.rs:33-40].

```mermaid
graph TD
    subgraph "Code Entity Space: Sibling Adapter Decoding"
      Req["ArtCraft Http::get / Http::post"] --> Call["ureq::Agent Call"]
      Call --> Decode["Http::decode Response"]
      Decode --> CheckStatus["Check status is_success()"]
      CheckStatus -->|401/403| ErrAuth["ErrorKind::Auth"]
      CheckStatus -->|402| ErrQuota["ErrorKind::Quota"]
      CheckStatus -->|429| ErrRate["ErrorKind::RateLimited"]
      CheckStatus -->|Success| ReadBytes["Read capped to 1MB"]
      ReadBytes --> ParseJSON["serde_json::from_slice"]
    end
```
*Sources: `crates/ai-artcraft/src/http.rs:29-86`*

---

# Page: Image and Video Providers (Vertex, BFL, Seedance)

# Image and Video Providers (Vertex, BFL, Seedance)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-bfl/src/http.rs](crates/ai-bfl/src/http.rs)
- [crates/ai-bfl/src/lib.rs](crates/ai-bfl/src/lib.rs)
- [crates/ai-bfl/tests/provider.rs](crates/ai-bfl/tests/provider.rs)
- [crates/ai-comfyui/src/http.rs](crates/ai-comfyui/src/http.rs)
- [crates/ai-sam3/src/lib.rs](crates/ai-sam3/src/lib.rs)
- [crates/ai-seedance/src/http.rs](crates/ai-seedance/src/http.rs)
- [crates/ai-seedance/src/lib.rs](crates/ai-seedance/src/lib.rs)
- [crates/ai-seedance/tests/provider.rs](crates/ai-seedance/tests/provider.rs)
- [crates/ai-vertex/src/lib.rs](crates/ai-vertex/src/lib.rs)

</details>



## Purpose and Scope

This page documents the technical implementation, security boundaries, and data flow for specialized media generation provider adapters in the workspace: **Vertex** (express-mode Gemini images), **BFL** (FLUX 3 image and video generation), and **Seedance** (text-to-video via BytePlus ModelArk). 

These adapters implement the core `Provider` trait from `craft-ai-core` while enforcing strict hardening rules: custom API key placement headers (`x-goog-api-key`, `x-key`, and Bearer tokens), strict endpoint allowlisting, zero redirect-following to prevent credential leakage, and bounded response body sizes to protect against memory exhaustion attacks.

Sources: `[crates/ai-vertex/src/lib.rs:1-40]`, `[crates/ai-bfl/src/lib.rs:1-31]`, `[crates/ai-seedance/src/lib.rs:1-31]`

---

## Shared Hardening Conventions

All three adapters share common security invariants implemented via custom HTTP layers or explicit configuration validations:
1. **Key Sanitization**: API keys are validated at construction time to ensure they are single-line strings free of control characters or whitespace [(`crates/ai-vertex/src/lib.rs:53-65`)] [(`crates/ai-seedance/src/lib.rs:46-57`)] [(`crates/ai-bfl/src/lib.rs:48-58`)].
2. **Redirect Prohibition**: HTTP agents are configured with `max_redirects(0)` to ensure that credentials are never leaked across domains following an HTTP redirect [(`crates/ai-vertex/src/lib.rs:76-86`)] [(`crates/ai-seedance/src/http.rs:12-27`)] [(`crates/ai-bfl/src/http.rs:14-29`)].
3. **Response Bounding**: Payloads read from remote services are strictly bounded using `.take()` readers to prevent excessive memory allocation [(`crates/ai-vertex/src/lib.rs:134-146`)] [(`crates/ai-seedance/src/http.rs:42-54`)] [(`crates/ai-bfl/src/http.rs:44-53`)].

```mermaid
graph TD
  A["ClientRequest"] --> B["VertexProvider"]
  A --> C["BflProvider"]
  A --> D["SeedanceProvider"]
  B --> E["UreqAgentNoRedirects"]
  C --> E
  D --> E
  E --> F["StrictBoundedBodyReader"]
  F --> G["ParsedPayloadOrError"]

  sub5["Sources: crates/ai-vertex/src/lib.rs, crates/ai-bfl/src/http.rs, crates/ai-seedance/src/http.rs"]
  style sub5 fill:none,stroke:none
```
Sources: `[crates/ai-vertex/src/lib.rs:76-86]`, `[crates/ai-seedance/src/http.rs:12-27]`, `[crates/ai-bfl/src/http.rs:14-29]`

---

## Vertex Express-Mode Gemini Images (`ai-vertex`)

The `ai-vertex` crate provides an adapter for Google Cloud Vertex AI's express-mode image generation using the `gemini-2.5-flash-image` model [(`crates/ai-vertex/src/lib.rs:1-23`)]. 

### Key Handling and Endpoints
Unlike full OAuth service-account integrations, express-mode relies strictly on an API key sent via the `x-goog-api-key` header [(`crates/ai-vertex/src/lib.rs:102-111`)]. The base URL is constrained to either loopback addresses (for testing) or the official endpoint (`https://aiplatform.googleapis.com/v1`) [(`crates/ai-vertex/src/lib.rs:66-75`)].

```mermaid
graph TD
  VConfig["VertexConfig"] -->|validate| VProv["VertexProvider::new"]
  VProv -->|POST generateContent| VApi["GoogleAIEndpoint"]
  VApi -->|x-goog-api-key| VHeader["HeaderValidation"]
  VHeader -->|BoundedRead 48MB| VPayload["Payload::Inline"]

  sub4["Sources: crates/ai-vertex/src/lib.rs"]
  style sub4 fill:none,stroke:none
```
Sources: `[crates/ai-vertex/src/lib.rs:53-94]`, `[crates/ai-vertex/src/lib.rs:102-123]`

Sources: `[crates/ai-vertex/src/lib.rs:1-171]`

---

## BFL FLUX Image and Video Providers (`ai-bfl`)

The `ai-bfl` crate supports Black Forest Labs (BFL) FLUX 3 asynchronous image (`flux-3-image`) and video (`flux-3-video`) generation endpoints [(`crates/ai-bfl/src/lib.rs:1-14`)].

### Authentication and Request Flow
Authentication uses the `x-key` header [(`crates/ai-bfl/src/http.rs:57-76`)]. Job submission returns a remote task ID, which is tracked locally in a thread-safe `Mutex<HashMap<JobId, Job>>` [(`crates/ai-bfl/src/lib.rs:39-42`)]. During polling, the adapter queries the origin using the stored remote identifier without following redirect URLs provided by external servers [(`crates/ai-bfl/src/lib.rs:171-184`)].

```mermaid
graph TD
  Req["Request"] -->|submit| BflP["BflProvider"]
  BflP -->|POST flux-3-image/video| BflApi["BFL API"]
  BflApi -->|Returns JobID| BflStore["job_lock HashMap"]
  BflStore -->|poll| BflPoll["GET get_result"]
  BflPoll -->|Succeeded| BflOut["Payload::Handle"]

  sub3["Sources: crates/ai-bfl/src/lib.rs, crates/ai-bfl/src/http.rs"]
  style sub3 fill:none,stroke:none
```
Sources: `[crates/ai-bfl/src/lib.rs:110-170]`, `[crates/ai-bfl/src/http.rs:57-76]`

Sources: `[crates/ai-bfl/src/lib.rs:1-184]`, `[crates/ai-bfl/src/http.rs:1-76]`

---

## Seedance Video via BytePlus ModelArk (`ai-seedance`)

The `ai-seedance` crate implements text-to-video generation using BytePlus ModelArk asynchronous tasks via the `dreamina-seedance-2-0-260128` model [(`crates/ai-seedance/src/lib.rs:1-14`)].

### ModelArk Integration Rules
The adapter restricts base URLs to the official BytePlus endpoint (`https://ark.ap-southeast.bytepluses.com/api/v3`) or loopback addresses [(`crates/ai-seedance/src/lib.rs:58-67`)]. Authentication is performed using Bearer tokens [(`crates/ai-seedance/src/http.rs:58-77`)]. Result URLs returned by ModelArk are ephemeral; callers must persist assets using media persistence layers if long-term storage is required [(`crates/ai-seedance/src/lib.rs:1-2`)].

```mermaid
graph TD
  SReq["Request video.generate"] -->|submit| SProv["SeedanceProvider"]
  SProv -->|POST contents/generations/tasks| SArk["ModelArk API"]
  SArk -->|Returns TaskID| SJobs["jobs Mutex"]
  SJobs -->|poll| SStatus["GET tasks/remote_id"]
  SStatus -->|Succeeded| SVideo["Payload::Handle video_url"]

  sub2["Sources: crates/ai-seedance/src/lib.rs, crates/ai-seedance/src/http.rs"]
  style sub2 fill:none,stroke:none
```
Sources: `[crates/ai-seedance/src/lib.rs:102-161]`, `[crates/ai-seedance/src/http.rs:58-77]`

Sources: `[crates/ai-seedance/src/lib.rs:1-183]`, `[crates/ai-seedance/src/http.rs:1-78]`

---

# Page: Declarative Adapters

# Declarative Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/declarative.rs](crates/ai-client/src/declarative.rs)
- [crates/ai-client/tests/declarative.rs](crates/ai-client/tests/declarative.rs)
- [crates/ai-comfy-env/src/source/resolve/api.rs](crates/ai-comfy-env/src/source/resolve/api.rs)
- [crates/ai-declarative/src/http.rs](crates/ai-declarative/src/http.rs)
- [crates/ai-declarative/src/lib.rs](crates/ai-declarative/src/lib.rs)
- [crates/ai-declarative/tests/direct.rs](crates/ai-declarative/tests/direct.rs)
- [crates/ai-declarative/tests/fixtures/mod.rs](crates/ai-declarative/tests/fixtures/mod.rs)
- [crates/ai-http/Cargo.toml](crates/ai-http/Cargo.toml)
- [crates/ai-http/src/lib.rs](crates/ai-http/src/lib.rs)
- [crates/ai-http/tests/every_agent_uses_it.rs](crates/ai-http/tests/every_agent_uses_it.rs)
- [docs/design/declarative-adapter.md](docs/design/declarative-adapter.md)

</details>



The `craft-ai-declarative` crate provides a generic provider implementation that talks to external AI services whose APIs are defined purely by data files (`Spec`) rather than dedicated Rust code [docs/design/declarative-adapter.md:8-11](). This page details the implementation of data-file-described providers, the HTTP transport hardening in `http.rs`, the request/response and queue execution flows, and integration with `AiClient`.

Sources: [docs/design/declarative-adapter.md:1-22](), [crates/ai-declarative/src/lib.rs:1-11]()

---

## 1. Declarative Specification and Design

The declarative system is governed by a versioned JSON schema (`Spec`) validated at load time [docs/design/declarative-adapter.md:22-25](). No dynamic code, scripts, loops, or condition evaluators execute within a spec; it is strictly data [docs/design/declarative-adapter.md:15-16]().

### Spec Structure
A spec defines provider metadata, base endpoints, authentication requirements, model capabilities, and execution flow types (`request_response` or `queue`) [docs/design/declarative-adapter.md:27-42]().

```json
{
  "spec_version": 1,
  "id": "example-images",
  "label": "Example Images",
  "base": "https://api.example.com/v2",
  "auth": { "kind": "header", "name": "x-api-key" },
  "models": [
    { "id": "img-1", "label": "Image 1", "capability": "image.generate",
      "accepts": { "prompt": 1 }, "max_outputs": 1 }
  ],
  "flow": { "kind": "request_response", "..." : "..." },
  "limits": { "poll_interval_ms": 1000, "max_polls": 600 }
}
```

Sources: [docs/design/declarative-adapter.md:27-42](), [crates/ai-declarative/tests/fixtures/mod.rs:21-38]()

---

## 2. Natural Language to Code Entity Mapping

To bridge high-level declarative provider operations to the underlying Rust implementation, the following diagram maps system abstractions to code entities across `ai-declarative`, `ai-core`, and `ai-client`.

```mermaid
graph TD
    SpecFile["specs/example.json"] -->|Parsed by| SpecParser["craft_ai_core::spec::Spec"]
    ConnectionObj["craft_ai_core::Connection"] -->|Loaded via| ClientDecl["craft_ai_client::declarative::build"]
    ClientDecl -->|Validates Base Match| EndpointCheck["craft_ai_core::endpoint::Endpoint"]
    ClientDecl -->|Instantiates Config| DeclConfig["craft_ai_declarative::DeclarativeConfig"]
    DeclConfig -->|Passed to| DeclProvider["craft_ai_declarative::DeclarativeProvider"]
    DeclProvider -->|Executes Calls| HttpEngine["craft_ai_declarative::http::Http"]
    HttpEngine -->|Relies On| AiHttp["craft_ai_http::tls_config & proxy_for"]
```

Sources: [crates/ai-declarative/src/lib.rs:33-52](), [crates/ai-client/src/declarative.rs:29-67](), [crates/ai-http/src/lib.rs:32-74]()

---

## 3. HTTP Layer and Hardening (`http.rs`)

The `Http` struct manages bounded, same-origin HTTP calls for declarative routes [crates/ai-declarative/src/http.rs:1-21](). It enforces strict security boundaries:
- **TLS & Proxy Settings**: Configured using shared policies from `craft_ai_http` [crates/ai-declarative/src/http.rs:32-40](), ensuring operating system trust roots and correct loopback versus hosted proxy handling [crates/ai-http/src/lib.rs:1-74]().
- **Redirect Prohibition**: Disables all redirects (`max_redirects(0)`) to prevent credential leakage or SSRF bypass [crates/ai-declarative/src/http.rs:36-37]().
- **Bounded Responses**: Limits reply sizes to `MAX_REPLY` (32 MiB) to prevent memory exhaustion [crates/ai-declarative/src/http.rs:12-13]().
- **Credential Isolation**: Secrets are inserted *only* into the specific header named by the spec (`auth`), never logged, and stripped from error messages [crates/ai-declarative/src/http.rs:62-69]().

```mermaid
graph TD
    Req["Declarative Request"] -->|Method, Path, Query, Body| HttpCall["craft_ai_declarative::http::Http::call"]
    HttpCall -->|Agent Config| UreqAgent["ureq::Agent"]
    UreqAgent -->|Applies TLS| TlsConf["craft_ai_http::tls_config"]
    UreqAgent -->|Applies Proxy| ProxyConf["craft_ai_http::proxy_for"]
    HttpCall -->|Evaluates Auth Header| AuthHeader["Http::key_header"]
    HttpCall -->|Checks Response Status| StatusCheck["Http::reply"]
    StatusCheck -->|Bounded Read 32MB Max| ReadBytes["std::io::Read::take"]
    ReadBytes -->|Returns JSON Value| OutputVal["serde_json::Value"]
```

Sources: [crates/ai-declarative/src/http.rs:15-156](), [crates/ai-http/src/lib.rs:32-74]()

---

## 4. Provider Implementation and Job Flows (`lib.rs` and `flow.rs`)

`DeclarativeProvider` implements the core `Provider` trait for data-described services [crates/ai-declarative/src/lib.rs:72-78](). It tracks active jobs up to a limit of `MAX_JOBS` (128), discarding finished entries oldest-first [crates/ai-declarative/src/lib.rs:30-31, 164-184]().

### Flow Mechanics
1. **Request-Response Flow**: Executes a single billable call on the first poll (`submit` records intent, first `poll` triggers the HTTP request) [crates/ai-declarative/src/lib.rs:8-10]() with automatic single-attempt protection so failing calls are never automatically retried [crates/ai-declarative/tests/direct.rs:68-78]().
2. **Queue Flow**: Submits a job to obtain a remote job identifier (`job_id_at`), then periodically polls status endpoints (`status_at`), mapping server status words to standard `JobState` variants (`queued`, `running`, `succeeded`, `failed`) [docs/design/declarative-adapter.md:66-76]().

Sources: [crates/ai-declarative/src/lib.rs:30-78](), [crates/ai-declarative/tests/direct.rs:68-78](), [docs/design/declarative-adapter.md:55-76]()

---

## 5. Client Integration and Factory Wiring (`ai-client`)

The `craft-ai-client` crate bridges stored connection records to declarative providers through `craft_ai_client::declarative::build` [crates/ai-client/src/declarative.rs:39-67]().

### Security and Address Validation
Before instantiating a `DeclarativeProvider`, the factory enforces that the connection's endpoint address matches the spec's `base` fingerprint [crates/ai-client/src/declarative.rs:49-60](). This ensures that consent and loopback isolation rules determined at the connection boundary cannot be subverted by an external spec file [crates/ai-client/src/declarative.rs:4-7]().

Sources: [crates/ai-client/src/declarative.rs:1-67](), [crates/ai-client/tests/declarative.rs:1-106]()

---

# Page: Shared HTTP Layer (craft-ai-http)

# Shared HTTP Layer (craft-ai-http)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfy-env/src/download.rs](crates/ai-comfy-env/src/download.rs)
- [crates/ai-comfy-env/src/download/transport.rs](crates/ai-comfy-env/src/download/transport.rs)
- [crates/ai-comfy-env/src/source/resolve/api.rs](crates/ai-comfy-env/src/source/resolve/api.rs)
- [crates/ai-declarative/src/http.rs](crates/ai-declarative/src/http.rs)
- [crates/ai-http/Cargo.toml](crates/ai-http/Cargo.toml)
- [crates/ai-http/README.md](crates/ai-http/README.md)
- [crates/ai-http/src/lib.rs](crates/ai-http/src/lib.rs)
- [crates/ai-http/tests/environment_proxy.rs](crates/ai-http/tests/environment_proxy.rs)
- [crates/ai-http/tests/every_agent_uses_it.rs](crates/ai-http/tests/every_agent_uses_it.rs)

</details>



The `craft-ai-http` crate establishes a unified HTTP configuration layer across all workspace crates by centralizing TLS root certificate verification and proxy routing policies. By enforcing a single point of definition for `ureq` agent builders, it prevents misconfigurations such as bundled root fallback failures behind corporate proxies or accidental leakage of local loopback traffic to network proxies.

Sources: `crates/ai-http/Cargo.toml:1-17` [crates/ai-http/Cargo.toml:1-16](), `crates/ai-http/src/lib.rs:1-26` [crates/ai-http/src/lib.rs:1-26]()

---

## Centralized TLS Configuration

The crate mandates that all outbound HTTPS requests delegate certificate validation to the operating system's platform verifier rather than a bundled static list of roots. 

The core function `tls_config()` is defined in `crates/ai-http/src/lib.rs:35-39`:
```rust
pub fn tls_config() -> TlsConfig {
    TlsConfig::builder()
        .root_certs(RootCerts::PlatformVerifier)
        .build()
}
```

### Motivation and Trade-offs
* **Corporate & Antivirus Proxies:** Environments utilizing deep packet inspection or TLS interception inject custom root certificates into the local OS store. Bundled root lists (such as `ureq`'s default WebPKI roots) reject these certificates, breaking network calls. Using `RootCerts::PlatformVerifier` ensures compatibility with managed desktop deployments [crates/ai-http/src/lib.rs:7-13]().
* **Security Trade-off:** System-installed roots are fully trusted, meaning locally installed software or proxies can intercept and read HTTPS traffic, including API keys. This trade-off is accepted for desktop client applications acting directly on behalf of a local user [crates/ai-http/src/lib.rs:13-16]().

Sources: `crates/ai-http/src/lib.rs:32-39` [crates/ai-http/src/lib.rs:32-39]()

---

## Proxy Policies and Routing

The crate defines three distinct proxy resolution functions to handle local loopback calls versus external hosted provider requests.

```mermaid
graph TD
    A["Endpoint URL Input"] --> B{{"Endpoint::parse(base)"}}
    B -->|Is Loopback| C["craft_ai_http::loopback_proxy() -> None"]
    B -->|Is Hosted| D["craft_ai_http::hosted_proxy() -> Proxy::try_from_env()"]
    B -->|Explicit Base| E["craft_ai_http::proxy_for(base)"]
    E --> C
    E --> D

    sub:CodeSpace ["Code Entity Space"]
    C -.-> F["crates/ai-http/src/lib.rs:46-48"]
    D -.-> G["crates/ai-http/src/lib.rs:54-56"]
    E -.-> H["crates/ai-http/src/lib.rs:68-74"]
```
*Figure 1: Proxy selection routing architecture mapping target URLs to specific `craft_ai_http` proxy combinators.*

Sources: `crates/ai-http/src/lib.rs:41-74` [crates/ai-http/src/lib.rs:41-74]()

### Proxy Functions
* **`loopback_proxy()`**: Returns `None` [crates/ai-http/src/lib.rs:46-48](). Used for agents communicating with local runtimes (e.g., ComfyUI, local Ollama models). This prevents cleartext local traffic and auth tokens from being inadvertently routed to an environment proxy [crates/ai-http/src/lib.rs:16-19]().
* **`hosted_proxy()`**: Wraps `Proxy::try_from_env()` [crates/ai-http/src/lib.rs:54-56](). Used for agents communicating with hosted external APIs (e.g., OpenAI, Vertex). It honors `HTTP_PROXY`, `HTTPS_PROXY`, and `ALL_PROXY` variables configured in corporate environments [crates/ai-http/src/lib.rs:19-22]().
* **`proxy_for(base: &str)`**: Inspects a base URL via `Endpoint::parse(base)` [crates/ai-http/src/lib.rs:68-74](). If the endpoint evaluates as loopback, it returns `loopback_proxy()`; otherwise, it falls back to `hosted_proxy()` [crates/ai-http/src/lib.rs:68-74](). Used by declarative adapters (`ai-declarative`) to configure client agents per route [crates/ai-declarative/src/http.rs:32-40]().

Sources: `crates/ai-http/src/lib.rs:41-74` [crates/ai-http/src/lib.rs:41-74](), `crates/ai-declarative/src/http.rs:32-40` [crates/ai-declarative/src/http.rs:32-40]()

---

## The Invariant Test (`every_agent_uses_it.rs`)

To ensure no downstream crate bypasses central configuration, an automated integration test scans all workspace source files for `ureq` agent initializations.

```mermaid
graph TD
    A["Cargo Workspace Files"] --> B["every_agent_uses_the_shared_settings"]
    B --> C["rust_files() scan src//**/*.rs"]
    C --> D["after_builder() extracts config blocks"]
    D --> E{{"Contains .tls_config() AND .proxy()?"}}
    E -->|No| F["Assert Fail: missing settings"]
    E -->|Yes| G["Test Pass"]

    sub:CodeSpace ["Code Entity Space"]
    B -.-> H["crates/ai-http/tests/every_agent_uses_it.rs:46-78"]
    D -.-> I["crates/ai-http/tests/every_agent_uses_it.rs:32-43"]
    E -.-> J["crates/ai-http/tests/every_agent_uses_it.rs:65-68"]
```
*Figure 2: Static analysis validation pipeline enforcing workspace-wide HTTP configuration rules.*

Sources: `crates/ai-http/tests/every_agent_uses_it.rs:10-78` [crates/ai-http/tests/every_agent_uses_it.rs:10-78]()

### Implementation Details
The test parses Rust source files, locates every instance of `ureq::Agent::config_builder()`, and extracts the method chain preceding `.build()` [crates/ai-http/tests/every_agent_uses_it.rs:31-43](). It asserts that:
1. The builder immediately invokes `.tls_config(craft_ai_http::tls_config())` [crates/ai-http/tests/every_agent_uses_it.rs:65-67]().
2. The builder configures a proxy via `.proxy(craft_ai_http::...)` before building [crates/ai-http/tests/every_agent_uses_it.rs:65-67]().

If any crate constructs an agent without these calls, the test fails, preventing regressions from propagating to customer environments [crates/ai-http/tests/every_agent_uses_it.rs:1-9]().

Sources: `crates/ai-http/tests/every_agent_uses_it.rs:45-78` [crates/ai-http/tests/every_agent_uses_it.rs:45-78]()

---

## Environment Proxy Behaviour (`environment_proxy.rs`)

Because mutating process-wide environment variables (`std::env::set_var`) is unsafe in Rust, environment proxy behavior is verified by spawning the test binary itself as a child process with specific proxy environment variables injected [crates/ai-http/tests/environment_proxy.rs:1-10]().

### Test Assertions
When spawned with `ALL_PROXY="http://127.0.0.1:9"`:
* `loopback_proxy()` resolves to `None` [crates/ai-http/tests/environment_proxy.rs:15-16]().
* `hosted_proxy()` returns `Some(...)` [crates/ai-http/tests/environment_proxy.rs:16]().
* `proxy_for("http://127.0.0.1:8188")` and `proxy_for("http://localhost:11434/v1")` resolve to `None` [crates/ai-http/tests/environment_proxy.rs:17-18]().
* `proxy_for("https://api.example.com/v1")` returns `Some(...)` [crates/ai-http/tests/environment_proxy.rs:19]().

Sources: `crates/ai-http/tests/environment_proxy.rs:11-40` [crates/ai-http/tests/environment_proxy.rs:11-40]()

---

# Page: ComfyUI Integration

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-comfyui/Cargo.toml](crates/ai-comfyui/Cargo.toml)
- [crates/ai-comfyui/src/lib.rs](crates/ai-comfyui/src/lib.rs)
- [crates/ai-comfyui/src/sam3_point.rs](crates/ai-comfyui/src/sam3_point.rs)
- [crates/ai-comfyui/src/sam3_session.rs](crates/ai-comfyui/src/sam3_session.rs)
- [crates/ai-comfyui/tests/sam3_point.rs](crates/ai-comfyui/tests/sam3_point.rs)
- [crates/ai-comfyui/tests/sam3_session.rs](crates/ai-comfyui/tests/sam3_session.rs)
- [crates/ai-openai/tests/support/mod.rs](crates/ai-openai/tests/support/mod.rs)

</details>



## Purpose and Scope

The ComfyUI integration tier within `craft-ai-integrations` bridges Craft applications to local ComfyUI installations, executing API-format workflow graphs, managing local segmentation models, discovering installations, scanning model folders, and downloading verified model weights. 

This capability is split across two specialized native-only crates:
- **`ai-comfyui`**: Handles runtime provider integration, API workflow execution, media input/output mapping, durability, and the SAM 3 interactive segmentation sessions (`Sam3Session`).
- **`ai-comfy-env`**: Handles ComfyUI installation discovery (`ComfyInstall`), extra model paths parsing (`parse_extra_paths`), hardware scanning, folder scans (`scan_model_folder`), resumable downloads, and file verification.

This is a parent wiki page. For deep technical specifications, consult the child pages linked throughout.

```mermaid
graph TD
    subgraph "Natural Language Space: ComfyUI Ecosystem"
      Env["Environment Discovery"] --> Install["ComfyInstall Detection"]
      Install --> Scan["Model Folder Scan"]
      WorkflowEngine["Workflow Engine"] --> Provider["ComfyProvider Execution"]
      Segmentation["SAM 3 Interactive Sessions"] --> Session["Sam3Session State"]
    end

    subgraph "Code Entity Space: ComfyUI Crates"
      CE["craft-ai-comfy-env"] --> CI["ComfyInstall (crates/ai-comfy-env/src/detect.rs:14-20)"]
      CE --> FS["scan_model_folder (crates/ai-comfy-env/src/model_folder_scan.rs:156-158)"]
      CU["craft-ai-comfyui"] --> CP["ComfyProvider (crates/ai-comfyui/src/provider.rs)"]
      CU --> SS["Sam3Session (crates/ai-comfyui/src/sam3_session.rs:52-62)"]
    end

    Install -.-> CI
    Scan -.-> FS
    WorkflowEngine -.-> CP
    Segmentation -.-> SS

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfy-env/src/lib.rs:1-32`, `crates/ai-comfy-env/src/detect.rs:14-20`, `crates/ai-comfy-env/src/model_folder_scan.rs:156-158`, `crates/ai-comfyui/src/lib.rs:23-32`, `crates/ai-comfyui/src/sam3_session.rs:52-62`

---

## 5.1 ComfyUI Provider and Workflows

The `ai-comfy-ui` crate implements a local API-format graph execution provider (`ComfyProvider`) and workflow mapper (`Workflow`) [crates/ai-comfyui/src/lib.rs:1-33](). It converts generic job payloads into ComfyUI queue requests, manages image/video media inputs and outputs, and supports workflow library path/hash reconciliation.

For full implementation details, see [ComfyUI Provider and Workflows](#5.1).

Sources: `crates/ai-comfyui/Cargo.toml:1-34`, `crates/ai-comfyui/src/lib.rs:1-34`

---

## 5.2 SAM 3 Segmentation Sessions

The SAM 3 segmentation component provides low-latency image embedding preparation, point/text prompt collectors, candidates, hover states, and slot lease mechanisms (`Sam3Session`) [crates/ai-comfyui/src/sam3_session.rs:52-62](). It interacts strictly over loopback interfaces (`127.0.0.1`), enforces slot limitations via file-system locks, and provides live test suites for segmentation tasks [crates/ai-comfyui/tests/sam3_point.rs:84-121]().

For detailed architectures and session lifecycles, see [SAM 3 Segmentation Sessions](#5.2).

```mermaid
graph TD
    Client["Application Thread"] -->|"prepare(image)"| Session["Sam3Session (crates/ai-comfyui/src/sam3_session.rs:52)"]
    Session -->|"SlotLease::acquire"| LockDir["Lock Directory (craft-ai-sam3)"]
    Session -->|"POST /prompt"| ComfyServer["Local ComfyUI Loopback Server"]
    ComfyServer -->|"Mask Output"| Session
    Session -->|"Sam3Canceller"| Interrupt["Targeted /interrupt"]

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfyui/src/sam3_session.rs:52-185`, `crates/ai-comfyui/tests/sam3_point.rs:40-72`

For full details, see [SAM 3 Segmentation Sessions](#5.2).

---

## 5.3 Environment Detection and Hardware Scan

The `ai-comfy-env` crate discovers existing ComfyUI installations by parsing desktop config files (`config.json`), handling extra model paths (`parse_extra_paths`), and scanning model directories (`scan_model_folder`) [crates/ai-comfy-env/src/detect.rs:24-38,106-165, crates/ai-comfy-env/src/model_folder_scan.rs:156-158](). It operates entirely read-only, ensuring local files are never modified during discovery.

```mermaid
graph TD
    Config["config.json / extra_models_config.yaml"] -->|"parse"| Discover["ComfyInstall::discover_in (crates/ai-comfy-env/src/detect.rs:29)"]
    Discover -->|"Build Model Dirs"| BaseInstall["ComfyInstall (crates/ai-comfy-env/src/detect.rs:14)"]
    BaseInstall -->|"scan_model_folder"| FolderScan["FolderScan (crates/ai-comfy-env/src/model_folder_scan.rs:57)"]
    FolderScan -->|"Basis: Recipe / FolderName / FileHeader"| Inventory["Inventory / Analysis"]

    classDef default stroke:#000,fill:none;
```
Sources: `crates/ai-comfy-env/src/detect.rs:14-38`, `crates/ai-comfy-env/src/model_folder_scan.rs:37-65`, `crates/ai-client/src/folders.rs:31-86`

For detailed heuristic rules and scanner limits, see [Environment Detection and Hardware Scan](#5.3).

---

## 5.4 Model Downloads and Verification

To acquire missing weights safely, `ai-comfy-env` provides resumable downloads (`Downloader`) supporting `.part` temporary files, token scoping restricted to non-storage hosts, strict redirect/proxy policies, and cryptographic hash checks (`verify_file`) [crates/ai-comfy-env/src/lib.rs:5-6,24-31]().

For download configuration options and verification flows, see [Model Downloads and Verification](#5.4).

Sources: `crates/ai-comfy-env/src/lib.rs:1-32`

---

## 5.5 Model Sources and Node Packs

The `source/` module manages model resolution APIs, third-party registries, licenses, install flows, node pack operational status, and robust archive-safety defenses against path traversal vulnerabilities [crates/ai-comfy-env/src/lib.rs:19]().

For registry specifications and security boundaries, see [Model Sources and Node Packs](#5.5).

Sources: `crates/ai-comfy-env/src/lib.rs:1-32`

---

# Page: ComfyUI Provider and Workflows

# ComfyUI Provider and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/tests/comfyui.rs](crates/ai-client/tests/comfyui.rs)
- [crates/ai-comfyui/src/input.rs](crates/ai-comfyui/src/input.rs)
- [crates/ai-comfyui/src/library.rs](crates/ai-comfyui/src/library.rs)
- [crates/ai-comfyui/src/output.rs](crates/ai-comfyui/src/output.rs)
- [crates/ai-comfyui/src/provider.rs](crates/ai-comfyui/src/provider.rs)
- [crates/ai-comfyui/src/workflow.rs](crates/ai-comfyui/src/workflow.rs)
- [crates/ai-comfyui/tests/durable.rs](crates/ai-comfyui/tests/durable.rs)
- [crates/ai-comfyui/tests/library.rs](crates/ai-comfyui/tests/library.rs)
- [crates/ai-comfyui/tests/media_checks.rs](crates/ai-comfyui/tests/media_checks.rs)
- [crates/ai-comfyui/tests/provider.rs](crates/ai-comfyui/tests/provider.rs)
- [crates/ai-declarative/src/flow.rs](crates/ai-declarative/src/flow.rs)
- [crates/ai-declarative/tests/queue.rs](crates/ai-declarative/tests/queue.rs)

</details>



This page details the runtime integration of local ComfyUI instances within the `ai-comfyui` crate. It covers `ComfyProvider` execution mechanics (`provider.rs`), graph representation and binding rules (`workflow.rs`), persistent workflow library management and specification parsing (`library.rs`), secure source/mask input processing (`input.rs`), and robust output media retrieval, validation, and durability (`output.rs`).

---

## 1. ComfyProvider Architecture and Configuration

The `ai-comfyui` provider bridges the unified `Provider` trait to a local or loopback ComfyUI server. Configuration is managed via `ComfyConfig`, which defines connection parameters, resource boundaries, and timeouts [crates/ai-comfyui/src/provider.rs:16-33]().

### Configuration Parameters

*   `base_url`: Target ComfyUI HTTP endpoint. Must resolve to a local loopback address without path prefixes [crates/ai-comfyui/src/provider.rs:96-105]().
*   `workflows`: Vector of registered `Workflow` instances acting as models [crates/ai-comfyui/src/provider.rs:18]().
*   `output_dir`: App-owned directory for durable file persistence. If unconfigured, outputs remain inline (capped at 32 MiB) [crates/ai-comfyui/src/provider.rs:19]().
*   `max_output_bytes`: Download limit for persisted media (default 1 GiB) [crates/ai-comfyui/src/provider.rs:21,40]().
*   `max_upload_bytes`: Upper bound for source/mask uploads (default 32 MiB, hard cap 256 MiB) [crates/ai-comfyui/src/provider.rs:23-25,41]().
*   `targeted_interrupt`: Enables prompt-id-scoped cancellation [crates/ai-comfyui/src/provider.rs:26]().

### Security Invariants

`ComfyProvider::new` validates that the target endpoint strictly uses a loopback origin with no path components, preventing path traversal or proxy redirection attacks [crates/ai-comfyui/src/provider.rs:96-105](). Duplicate workflow identifiers are rejected upon initialization [crates/ai-comfyui/src/provider.rs:106-113]().

```mermaid
graph TD
    A["ComfyConfig"] --> B["ComfyProvider::new"]
    B --> C["Endpoint::parse"]
    C --> D{"Is Loopback & Clean?"}
    D -- "No" --> E["Err(AiError::invalid)"]
    D -- "Yes" --> F["Http::new"]
    F --> G["ComfyProvider"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [crates/ai-comfyui/src/provider.rs:16-129]()*

Model probing queries `/system_stats` to verify connectivity and `/object_info` to inspect installed node definitions, validating every configured workflow graph against the server's capabilities [crates/ai-comfyui/src/provider.rs:154-165]().

Sources: [crates/ai-comfyui/src/provider.rs:1-165]()

---

## 2. Workflow Representation and Library Reconciliation

Workflows represent executable API-format graph templates mapped to abstract capabilities (`image.generate`, `video.generate`, `image.inpaint`) [crates/ai-comfyui/src/workflow.rs:1-63]().

### Workflow Specifications and Bindings

A `Binding` explicitly links an input role (such as `prompt`) to a specific node ID, node class type, and input field [crates/ai-comfyui/src/workflow.rs:12-31]().

```mermaid
graph TD
    A["WorkflowSpec"] -->|parse| B["WorkflowSpec::parse"]
    B --> C["WorkflowSpec::to_workflow"]
    C --> D["Workflow::import"]
    D --> E["Workflow"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [crates/ai-comfyui/src/library.rs:48-120](), [crates/ai-comfyui/src/workflow.rs:45-122]()*

### The Shared Workflow Library (`library.rs`)

`WorkflowLibrary` manages JSON files stored within a shared application directory [crates/ai-comfyui/src/library.rs:1-26](). 
*   **API-Format Enforcement**: Stored files containing a top-level `nodes` array without a `graph` field are identified as browser UI-format exports and explicitly rejected [crates/ai-comfyui/src/library.rs:128-139]().
*   **Bare Graphs**: Bare API node maps are automatically wrapped with inferred metadata and default identifiers derived from file names [crates/ai-comfyui/src/library.rs:140-165]().
*   **Inpainting Support**: Inpainting workflows require explicit `source` and `mask` bindings mapping to `LoadImage` and `LoadImageMask` nodes connected to the execution graph [crates/ai-comfyui/src/workflow.rs:125-157]().

Sources: [crates/ai-comfyui/src/library.rs:1-171](), [crates/ai-comfyui/src/workflow.rs:1-188]()

---

## 3. Input Media Handling

Source and mask images submitted to ComfyUI (`image.inpaint` or image-to-image workflows) pass through rigorous validation before transit [crates/ai-comfyui/src/input.rs:1-8]().

### Input Processing Steps (`input.rs`)

1.  **Payload Resolution**: Payloads arrive either inline (`Payload::Inline`) or as a local file handle (`Payload::Handle`) [crates/ai-comfyui/src/input.rs:24-29](). Web addresses or non-local file URIs are strictly refused [crates/ai-comfyui/src/input.rs:56-66]().
2.  **Size Enforced Bounds**: Files are read with bounded length checks (`DEFAULT_MAX_UPLOAD_BYTES` at 32 MiB, up to `HARD_MAX_UPLOAD_BYTES` at 256 MiB) [crates/ai-comfyui/src/input.rs:14-15,73-88](). Reading halts immediately if size limits are breached.
3.  **Magic Byte Sniffing**: The leading bytes of the payload are analyzed via `craft_ai_media::sniff` to guarantee that the file format matches its declared media type [crates/ai-comfyui/src/input.rs:33-38](). Mismatched files (e.g., text files or HTML error pages renamed to `.png`) are rejected before transmission [crates/ai-comfyui/src/input.rs:4-5]().

Sources: [crates/ai-comfyui/src/input.rs:1-88]()

---

## 4. Output Media Handling and Durability

Once a ComfyUI job completes, the output parser inspects historical execution records to retrieve generated media [crates/ai-comfyui/src/output.rs:1-17].

### Output Parsing and Retrieval (`output.rs`)

*   **Node Mapping**: `output::fetch` scans target output nodes for media payloads across category keys (`images`, `videos`, `gifs`) [crates/ai-comfyui/src/output.rs:11-38](). Animated video outputs from `SaveVideo` or `SaveWEBM` nodes are correctly flagged via nested boolean pointers (`/animated/0`) [crates/ai-comfyui/src/output.rs:18-25]().
*   **Path Sanitization**: Filenames and subfolders returned by ComfyUI are validated using `safe_path` to prevent traversal attacks (`..`, control characters, directory separators) [crates/ai-comfyui/src/output.rs:39-53, 146-152]().

### Durability and Ephemeral Caching

```mermaid
graph TD
    A["output::fetch"] --> B{"output_dir configured?"}
    B -- "Yes" --> C["Create tempfile in output_dir"]
    C --> D["http.get_media_to"]
    D --> E["sniff::media_type check_bytes"]
    E --> F["temp.keep() for durability"]
    F --> G["Payload::handle"]
    B -- "No" --> H["http.get_media_limited"]
    H --> I["sniff::media_type check_bytes"]
    I --> J["Payload::inline"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [crates/ai-comfyui/src/output.rs:80-125]()*

When an `output_dir` is specified in `ComfyConfig`, media is streamed securely into a unique temporary file within that directory [crates/ai-comfyui/src/output.rs:80-89](). After downloading, the file's header bytes are sniffed (`check_bytes`) to ensure content integrity [crates/ai-comfyui/src/output.rs:97-104](). The temporary file is retained (`temp.keep()`) only after validation passes, yielding a durable file handle (`Payload::Handle`) [crates/ai-comfyui/src/output.rs:110-114](). If no output directory is configured, the media is loaded inline up to a 32 MiB threshold (`Payload::Inline`) [crates/ai-comfyui/src/output.rs:115-125]().

Sources: [crates/ai-comfyui/src/output.rs:1-152]()

---

# Page: SAM 3 Segmentation Sessions

# SAM 3 Segmentation Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfyui/src/sam3_candidates.rs](crates/ai-comfyui/src/sam3_candidates.rs)
- [crates/ai-comfyui/src/sam3_detect.rs](crates/ai-comfyui/src/sam3_detect.rs)
- [crates/ai-comfyui/src/sam3_lease.rs](crates/ai-comfyui/src/sam3_lease.rs)
- [crates/ai-comfyui/src/sam3_lifecycle.rs](crates/ai-comfyui/src/sam3_lifecycle.rs)
- [crates/ai-comfyui/src/sam3_session/candidates.rs](crates/ai-comfyui/src/sam3_session/candidates.rs)
- [crates/ai-comfyui/src/sam3_session/hover.rs](crates/ai-comfyui/src/sam3_session/hover.rs)
- [crates/ai-comfyui/src/sam3_session/instances.rs](crates/ai-comfyui/src/sam3_session/instances.rs)
- [crates/ai-comfyui/src/sam3_session/prompt.rs](crates/ai-comfyui/src/sam3_session/prompt.rs)
- [crates/ai-comfyui/src/sam3_session/queue.rs](crates/ai-comfyui/src/sam3_session/queue.rs)
- [crates/ai-comfyui/tests/sam3_candidate_inputs.rs](crates/ai-comfyui/tests/sam3_candidate_inputs.rs)
- [crates/ai-comfyui/tests/sam3_candidates.rs](crates/ai-comfyui/tests/sam3_candidates.rs)
- [crates/ai-comfyui/tests/sam3_leases.rs](crates/ai-comfyui/tests/sam3_leases.rs)
- [crates/ai-comfyui/tests/sam3_lifecycle.rs](crates/ai-comfyui/tests/sam3_lifecycle.rs)
- [crates/ai-comfyui/tests/sam3_live_sessions.rs](crates/ai-comfyui/tests/sam3_live_sessions.rs)
- [crates/ai-comfyui/tests/sam3_masks_live.rs](crates/ai-comfyui/tests/sam3_masks_live.rs)

</details>



This page documents the implementation of SAM 3 segmentation sessions in the `craft-ai-comfyui` crate. It covers geometric prompts, candidate generation, interactive hover previews, OS-backed slot leases, revision lifecycles, scoped cancellation, and live test suites.

---

## 1. Geometric Prompts and Input Specifications

SAM 3 operations are driven by geometric user inputs encapsulated in `sam3::Prompt`. A prompt can combine positive points, negative points, and a single bounding box defined in pixel coordinates of the prepared image.

Prompt structures are converted into ComfyUI graph inputs via `Prompt::store` [crates/ai-comfyui/src/sam3_session/prompt.rs:28-44](). The candidate graph generation function `candidates_graph` [crates/ai-comfyui/src/sam3_session/candidates.rs:40-74]() constructs workflows containing `LoadImage`, `LoadSAM3Model`, `SAM3PointCollector`, `SAM3Segmentation`, `MaskToImage`, `SaveImage`, `StringConcatenate`, and `PreviewAny` nodes. If a bounding box is present, `SAM3CreateBox` and `SAM3CombineBoxes` nodes are injected into the graph wiring.

Similarly, text grounding graphs are generated by `grounding_graph` [crates/ai-comfyui/src/sam3_session/instances.rs:40-58](), which wires `SAM3Grounding` outputs through `StringConcatenate` and `PreviewAny` nodes to capture boxes and scores independently of prompt caching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Geometric Prompt"] --> B["Positive / Negative Points"]
        A --> C["Optional Bounding Box"]
    end
    subgraph "Code Entity Space"
        B --> D["sam3::Prompt" / crates/ai-comfyui/src/sam3_session/prompt.rs:7-12]
        C --> D
        D --> E["candidates_graph()" / crates/ai-comfyui/src/sam3_session/candidates.rs:40-74]
        D --> F["grounding_graph()" / crates/ai-comfyui/src/sam3_session/instances.rs:40-58]
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for SAM 3 prompts.*

Sources:
- `crates/ai-comfyui/src/sam3_session/prompt.rs`
- `crates/ai-comfyui/src/sam3_session/candidates.rs`
- `crates/ai-comfyui/src/sam3_session/instances.rs`

---

## 2. Hover Previews, Interactive Segments, and Commits

Hover functionality allows low-latency visual feedback during pointer movement without queuing full ComfyUI execution graphs. 

`Sam3Session::preview` [crates/ai-comfyui/src/sam3_session/hover.rs:11-45]() and `Sam3Session::preview_prompt` [crates/ai-comfyui/src/sam3_session/hover.rs:65-106]() issue direct HTTP `POST` requests to the ComfyUI endpoint `/sam3/interactive_segment_one`. These endpoints utilize the server-side cached image embedding tied to the session's allocated slot node ID. The response returns a base64-encoded JPEG overlay, which is verified for valid JPEG headers and maximum size bounds (24MB).

Conversely, `Sam3Session::commit` [crates/ai-comfyui/src/sam3_session/hover.rs:48-62]() and `Sam3Session::commit_prompt` [crates/ai-comfyui/src/sam3_session/hover.rs:109-114]() build and queue an exact execution graph to fetch precise uncompressed grayscale PNG masks via `MaskToImage` and `SaveImage` nodes.

Sources:
- `crates/ai-comfyui/src/sam3_session/hover.rs`

---

## 3. Slot Leases and Concurrency Control

Because ComfyUI's interactive SAM 3 node caches exactly one image per node ID with no automatic eviction or owner validation, concurrent Craft applications or documents running on the same ComfyUI instance would overwrite each other's cache entries.

To prevent collisions while bounding resource usage, `SlotLease` [crates/ai-comfyui/src/sam3_lease.rs:19-22]() manages exclusive ownership of one among a fixed pool of slots (`SLOTS = 4`) [crates/ai-comfyui/src/sam3_lease.rs:16](). 

`SlotLease::acquire` [crates/ai-comfyui/src/sam3_lease.rs:26-49]() iterates over lock files (`slot-{server}-{slot}.lock`) in the configured lock directory, attempting non-blocking operating-system file locks (`File::try_lock`) [crates/ai-comfyui/src/sam3_lease.rs:36](). If the holding process crashes, the OS automatically releases the file lock, preventing deadlocks or leaked slots. Each slot maps to a distinct graph node ID (`craft_ai_sam3_{slot}`) [crates/ai-comfyui/src/sam3_lease.rs:56-58]().

Sources:
- `crates/ai-comfyui/src/sam3_lease.rs`

---

## 4. Lifecycle Management and Scoped Cancellation

Session state and asynchronous execution are controlled via revision tracking and request-scoped cancellation handles.

`Revision` [crates/ai-comfyui/src/sam3_lifecycle.rs:10-21]() numbers every prepared image. Every subsequent operation (`prepare`, failed `prepare`, or `release`) increments the revision counter, ensuring that asynchronous results computed from older images are rejected as stale.

`Sam3Canceller` [crates/ai-comfyui/src/sam3_lifecycle.rs:26-42]() provides thread-safe cancellation. When a worker thread executes `Sam3Session::queue` [crates/ai-comfyui/src/sam3_session/queue.rs:19-90](), it records a cancellation marker. If `cancel()` is invoked, the polling loop detects the mismatch, deletes the specific prompt from the server queue via `drop_prompt` (`POST /queue` with `{"delete": [id]}`) [crates/ai-comfyui/src/sam3_session/queue.rs:12-17](), and optionally interrupts execution if targeted interruption is enabled (`POST /interrupt`) [crates/ai-comfyui/src/sam3_session/queue.rs:14-16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Requests Operation"] --> B["Trigger Cancellation"]
        B --> C["Reject Stale Results"]
    end
    subgraph "Code Entity Space"
        B --> D["Sam3Canceller::cancel()" / crates/ai-comfyui/src/sam3_lifecycle.rs:30-32]
        D --> E["Sam3Session::queue()" / crates/ai-comfyui/src/sam3_session/queue.rs:19-90]
        E --> F["drop_prompt()" / crates/ai-comfyui/src/sam3_session/queue.rs:12-17]
        C --> G["Revision" / crates/ai-comfyui/src/sam3_lifecycle.rs:10-21]
    end
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for session lifecycle and cancellation.*

Sources:
- `crates/ai-comfyui/src/sam3_lifecycle.rs`
- `crates/ai-comfyui/src/sam3_session/queue.rs`

---

## 5. Candidates and Grounding Detection

When generating alternative segmentation candidates or grounding text instances, ComfyUI history caching can omit unchanged output nodes. To prevent missing history entries, `stamp()` [crates/ai-comfyui/src/sam3_session/instances.rs:18-29]() generates a unique request prefix combined with `StringConcatenate` nodes.

Resulting text outputs are stripped and validated via `unstamped()` [crates/ai-comfyui/src/sam3_session/instances.rs:32-36](). Bounding boxes and scores are parsed and validated against image dimensions through `Metadata::parse` [crates/ai-comfyui/src/sam3_detect.rs:141-178](), while candidate alternative masks and quality scores are assembled via `Sam3Candidates::assemble` [crates/ai-comfyui/src/sam3_candidates.rs:90-118]().

Sources:
- `crates/ai-comfyui/src/sam3_detect.rs`
- `crates/ai-comfyui/src/sam3_candidates.rs`
- `crates/ai-comfyui/src/sam3_session/instances.rs`

---

## 6. Live Test Suites and Verification

The `ai-comfyui` crate includes comprehensive unit tests and ignored live test suites verifying multi-session isolation, slot limits, and scoped cancellations.

- **`sam3_leases.rs`**: Tests multi-session slot separation, slot bound enforcement (refusing a 5th concurrent session), automatic lock release upon session drop, and server-isolated pools [crates/ai-comfyui/tests/sam3_leases.rs:82-166]().
- **`sam3_lifecycle.rs`**: Validates revision increments, stale result rejection, and prompt-targeted cancellation [crates/ai-comfyui/tests/sam3_lifecycle.rs:41-194]().
- **`sam3_live_sessions.rs`**: Executes end-to-end verifications against real ComfyUI instances using public test fixtures, confirming that concurrent sessions maintain stable, independent hovers [crates/ai-comfyui/tests/sam3_live_sessions.rs:49-146]().

Sources:
- `crates/ai-comfyui/tests/sam3_leases.rs`
- `crates/ai-comfyui/tests/sam3_lifecycle.rs`
- `crates/ai-comfyui/tests/sam3_live_sessions.rs`

---

# Page: Environment Detection and Hardware Scan

# Environment Detection and Hardware Scan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/Cargo.toml](crates/ai-comfy-env/Cargo.toml)
- [crates/ai-comfy-env/examples/detect.rs](crates/ai-comfy-env/examples/detect.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/hardware.rs](crates/ai-comfy-env/src/hardware.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-comfy-env/src/portable.rs](crates/ai-comfy-env/src/portable.rs)
- [crates/ai-comfy-env/src/scan.rs](crates/ai-comfy-env/src/scan.rs)
- [crates/ai-comfy-env/src/system.rs](crates/ai-comfy-env/src/system.rs)
- [crates/ai-comfy-env/tests/portable.rs](crates/ai-comfy-env/tests/portable.rs)
- [crates/ai-egui/Cargo.toml](crates/ai-egui/Cargo.toml)
- [crates/ai-egui/src/popup.rs](crates/ai-egui/src/popup.rs)

</details>



## Purpose and Scope

This page covers the implementation of environment discovery, configuration parsing, secure archive extraction, hardware probing, and heuristic model folder scanning inside the `craft-ai-comfy-env` and `craft-ai-client` crates [crates/ai-comfy-env/src/lib.rs:1-8](), [crates/ai-client/src/folders.rs:1-7](). 

The subsystem operates under strict safety invariants: it is native-only, read-only regarding existing user installations, performs no destructive modifications, runs no untrusted binaries during scan phases, and defends against path traversal and resource exhaustion attacks when parsing foreign files or archives.

Sources:
- `crates/ai-comfy-env/src/lib.rs:1-8`
- `crates/ai-client/src/folders.rs:1-7`

---

## 1. ComfyUI Installation Discovery (`ComfyInstall`)

The `ComfyInstall` struct represents an existing ComfyUI deployment on the host machine [crates/ai-comfy-env/src/detect.rs:12-20](). It locates ComfyUI Desktop configurations or standalone checkouts, inventories standard subdirectories under `models/`, and parses extra path configurations [crates/ai-comfy-env/src/detect.rs:22-60]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User ComfyUI Desktop Config"] --> B["Locate Base Folder"]
        B --> C["Scan Subdirectories"]
        C --> D["Parse Extra Model YAML"]
    end
    subgraph "Code Entity Space"
        E["ComfyInstall::discover"] --> F["ComfyInstall::discover_in"]
        F --> G["ComfyInstall::at"]
        G --> H["ComfyInstall::models_dir_for"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
*Figure 1: Discovery Mapping from User Environment to `ComfyInstall` API*

Sources:
- `crates/ai-comfy-env/src/detect.rs:12-82`

---

## 2. Extra Model Paths Parsing and Rendering (`extra_paths.rs`)

ComfyUI accepts custom model directories via an `extra_model_paths.yaml` file when launched with `--extra-model-paths-config`. The `ai-comfy-env` crate implements a specialized, restricted YAML parser (`parse_extra_paths`) and renderer (`render_extra_paths`) to handle this schema safely without pulling in heavy general-purpose YAML engines [crates/ai-comfy-env/src/detect.rs:102-165](), [crates/ai-comfy-env/src/extra_paths.rs:1-56]().

- `parse_extra_paths`: Reads top-level section blocks, extracts `base_path` and folder-to-path mappings, rejects paths containing parent directory components (`..`), and verifies directory existence [crates/ai-comfy-env/src/detect.rs:106-165]().
- `render_extra_paths`: Serializes `ModelFolder` entities into the subset of YAML expected by ComfyUI, skipping folders with malicious characters or external origins (`FolderOrigin::ComfyUi`) [crates/ai-comfy-env/src/extra_paths.rs:18-56]().

Sources:
- `crates/ai-comfy-env/src/detect.rs:102-165`
- `crates/ai-comfy-env/src/extra_paths.rs:18-56`

---

## 3. Portable Install and Secure Archive Extraction (`portable.rs`)

When a user elects to install a portable ComfyUI build, the `ai-comfy-env` package fetches and unpacks official 7-zip archives (`.7z`) [crates/ai-comfy-env/src/portable.rs:1-110](). Extraction treats the incoming archive as strictly hostile via `extract_7z` [crates/ai-comfy-env/src/portable.rs:104-187]().

### Security Invariants for Extraction
1. **Path Traversal Defense (`safe_relative`)**: Rejects absolute paths, drive letters, parent traversals (`..`), null bytes, and Windows reserved device names (`con`, `aux`, `nul`, etc.) [crates/ai-comfy-env/src/portable.rs:70-95]().
2. **Case Collision Defense**: Ensures no two files differ only in case, preventing silent overwrites on case-insensitive filesystems [crates/ai-comfy-env/src/portable.rs:141-143]().
3. **Resource Bounds (`ExtractLimits`)**: Enforces strict caps on total extracted files (`max_files`), total extracted bytes (`max_bytes`), and individual file sizes (`max_file`) [crates/ai-comfy-env/src/portable.rs:36-51]().
4. **Link and Anti-Item Rejection**: Discards symlinks, hard links, and deletion entries (`is_anti_item`) [crates/ai-comfy-env/src/portable.rs:128-137]().

Sources:
- `crates/ai-comfy-env/src/portable.rs:1-187`

---

## 4. System and Hardware Probing (`hardware.rs`, `system.rs`)

The `hardware.rs` and `system.rs` modules provide low-level probing routines to assess available system resources, disk space, and GPU VRAM capacity [crates/ai-comfy-env/src/lib.rs:15-20]().

- `free_disk_bytes`: Queries available partition space for target directories.
- `parse_nvidia_smi` & `vram_mb`: Parses command-line utility output to determine NVIDIA VRAM availability for local inference engine planning.

Sources:
- `crates/ai-comfy-env/src/hardware.rs:1-50`
- `crates/ai-comfy-env/src/system.rs:1-40`

---

## 5. Model Folder Scan Heuristics (`model_folder_scan.rs`)

Model folder scanning inspects a directory tree without modifying files, categorizing assets by model kind (`checkpoints`, `vae`, `loras`, etc.) [crates/ai-comfy-env/src/model_folder_scan.rs:1-65]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model File on Disk"] --> B["Check Known Recipes"]
        B -->|Match Name & Size| C["Basis::Recipe"]
        B -->|No Match| D["Inspect Parent Folders"]
        D -->|Recognised Subdir| E["Basis::FolderName"]
        D -->|Unrecognised| F["Read Safetensors Header"]
        F -->|Tensor Names Match| G["Basis::FileHeader"]
        F -->|No Match| H["Unrecognised / Ignored"]
    end
    subgraph "Code Entity Space"
        I["scan_model_folder"] --> J["KnownFile lookup"]
        I --> K["kind_for_folder_name"]
        I --> L["guess_from_header"]
    end
    A --> I
    C --> J
    E --> K
    G --> L
```
*Figure 2: Heuristic Model Categorization Data Flow and Code Mapping*

### Basis Hierarchy
1. `Basis::Recipe`: The file name and size match a known entry in the feature catalogue (`KnownFile`) [crates/ai-comfy-env/src/model_folder_scan.rs:31-43]().
2. `Basis::FolderName`: Parent directories match known ComfyUI taxonomy folders (e.g., `vae`, `unet`, `loras`) [crates/ai-comfy-env/src/model_folder_scan.rs:80-98]().
3. `Basis::FileHeader`: For `.safetensors` files, the first up to 16 MiB of header JSON is parsed to inspect tensor keys (`model.diffusion_model`, `lora_down`, `encoder`, etc.) without reading weight payloads [crates/ai-comfy-env/src/model_folder_scan.rs:25-26](), [crates/ai-comfy-env/src/model_folder_scan.rs:101-146]().

Sources:
- `crates/ai-comfy-env/src/model_folder_scan.rs:1-180`

---

## 6. FolderDesk Integration (`craft-ai-client/src/folders.rs`)

The `FolderDesk` struct bridges raw directory scans with application-level persistence via `SharedStore` [crates/ai-client/src/folders.rs:22-30](). It coordinates adding, rescanning, and removing folders across shared state files accessible by all workspace apps [crates/ai-client/src/folders.rs:31-176]().

| Operation | Function Signature | Description |
| :--- | :--- | :--- |
| **List Folders** | `pub fn list(&self) -> Result<Vec<ModelFolder>, AiError>` | Loads all registered model folders from the shared store [crates/ai-client/src/folders.rs:31-33](). |
| **Add Folder** | `pub fn add(&self, path: &Path, label: Option<&str>) -> Result<FolderAdded, AiError>` | Validates path strings, scans contents via `scan_model_folder`, and registers the folder as active [crates/ai-client/src/folders.rs:36-86](). |
| **Rescan** | `pub fn rescan(&self, id: &str) -> Result<FolderScan, AiError>` | Re-reads a registered folder path and updates stored model kinds [crates/ai-client/src/folders.rs:103-113](). |
| **Default Assignment**| `pub fn set_default(&self, id: &str) -> Result<(), AiError>` | Designates the primary folder for new downloads, enforcing read-only checks for external origins [crates/ai-client/src/folders.rs:116-128](). |
| **Export Extra Paths**| `pub fn write_extra_paths(&self, file: &Path) -> Result<(), AiError>` | Renders and atomically writes `extra_model_paths.yaml` for companion ComfyUI instances [crates/ai-client/src/folders.rs:150-168](). |

Sources:
- `crates/ai-client/src/folders.rs:22-176`

---

# Page: Model Downloads and Verification

# Model Downloads and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfy-env/src/download.rs](crates/ai-comfy-env/src/download.rs)
- [crates/ai-comfy-env/src/download/transport.rs](crates/ai-comfy-env/src/download/transport.rs)
- [crates/ai-comfy-env/src/verify.rs](crates/ai-comfy-env/src/verify.rs)
- [crates/ai-comfy-env/tests/download_sources.rs](crates/ai-comfy-env/tests/download_sources.rs)
- [crates/ai-http/tests/environment_proxy.rs](crates/ai-http/tests/environment_proxy.rs)

</details>



## Purpose and Scope
Section 5.4 covers the implementation of model downloads and verification within the `ai-comfy-env` crate (`crates/ai-comfy-env/src/download.rs`). The subsystem is designed to download model files securely, resumably, and robustly into ComfyUI model directories. It enforces strict invariants: atomic file staging via `.part` files, token scoping to prevent credential leakage across domain redirects, proxy isolation for loopback addresses, and mandatory size/checksum verification.

Sources: `crates/ai-comfy-env/src/download.rs:1-17`

---

## Downloader Configuration and Invariants

The download architecture relies on `DownloadConfig` to parameterize network tolerances, redirect limits, and security boundaries.

| Field | Type | Default Value | Role / Description |
| :--- | :--- | :--- | :--- |
| `connect_timeout` | `Duration` | `15s` | Maximum time allowed to establish a TCP/TLS connection. |
| `body_timeout` | `Duration` | `1800s` (30m) | Longest duration a single connection body transfer may take before flagging an interruption. |
| `max_redirects` | `u8` | `5` | Maximum number of HTTP redirects followed manually. |
| `max_resumes` | `u8` | `5` | Maximum consecutive resumption attempts after interruptions that made progress. |
| `retry_delay` | `Duration` | `2s` | Delay between retry attempts. |
| `auth_host` | `String` | `"huggingface.co"` | The sole host authorized to receive authentication tokens. |
| `allowed_hosts` | `Option<Vec<String>>` | `None` | Optional strict whitelist of permitted host patterns (exact or `.host` subdomains). |
| `allow_loopback` | `bool` | `false` | Enables loopback connections for testing environments. |

Sources: `crates/ai-comfy-env/src/download.rs:45-77`

---

## Network Transport and Security Boundaries

Network operations are handled by the transport module (`crates/ai-comfy-env/src/download/transport.rs`), which implements manual redirect chasing, URL safety validation, and credential scoping.

### Token Scoping and Redirects
The `Downloader::open` method processes each HTTP hop manually rather than delegating redirection to the underlying HTTP client. This ensures that:
1. Every hop is checked against link security policies via `links::check(&url, self.config.allow_loopback)` [crates/ai-comfy-env/src/download/transport.rs:127]().
2. The `Authorization` `Bearer` token is attached **only** if the target host matches `auth_host` exactly (case-insensitively). Redirects to storage backends (e.g., AWS S3 or CDN nodes serving the actual binary bytes) receive no credentials [crates/ai-comfy-env/src/download/transport.rs:152-158]().
3. Host white-listing via `allowed_hosts` is enforced at every redirection hop [crates/ai-comfy-env/src/download/transport.rs:128-136]().

### Proxy Policy
The HTTP agent is configured with `craft_ai_http::loopback_proxy()` to isolate local addresses. Non-loopback requests evaluate environment proxies dynamically via `craft_ai_http::hosted_proxy()` [crates/ai-comfy-env/src/download/transport.rs:140-148](). Live tests confirm that loopback bases refuse environment proxies (`ALL_PROXY`), while hosted bases accept them [crates/ai-http/tests/environment_proxy.rs:11-40]().

Sources: `crates/ai-comfy-env/src/download/transport.rs:1-167`, `crates/ai-http/tests/environment_proxy.rs:11-40`

---

## Resumption and Checksum Verification

### Resumable `.part` Transfers
Downloads write data into a temporary file suffixed with `.part` (e.g., `model.safetensors.part`). 
- Interrupted transfers retain the `.part` file. Subsequent attempts issue an HTTP `Range` request starting from the current file length [crates/ai-comfy-env/src/download.rs:4-7]().
- If the server ignores the `Range` header and responds without partial content support, the download restarts from zero.
- The file is renamed into its final destination filename only after successful size and SHA-256 validation [crates/ai-comfy-env/src/download.rs:4-5]().

### Verification Subsystem
The verification logic resides in `crates/ai-comfy-env/src/verify.rs`. It provides two primary functions:
- `verify_file`: Compares file size against `ModelFile::size_bytes` without reading if dimensions mismatch, then streams the file through `hash_file` to validate the lower-case hex SHA-256 digest against `ModelFile::sha256` [crates/ai-comfy-env/src/verify.rs:14-33]().
- `fetch_unverified`: Used when a source publishes no checksum. It enforces expected size constraints and returns the *observed* SHA-256 hash computed during transit [crates/ai-comfy-env/src/download.rs:134-142]().

Sources: `crates/ai-comfy-env/src/download.rs:1-17`, `crates/ai-comfy-env/src/verify.rs:1-76`

---

## Architectural Data Flow Diagrams

### Diagram 1: Download and Verification Pipeline

```mermaid
graph TD
    Start["ModelFile"] -->|Downloader::fetch| CheckTarget["Check target file existence & size"]
    CheckTarget -->|Size matches| ReturnPath["Return PathBuf"]
    CheckTarget -->|Missing or partial| OpenPart["Open .part File"]
    OpenPart --> TransportLoop["Downloader::attempt"]
    TransportLoop -->|Range Request / Resume| StreamBytes["Stream Bytes into .part"]
    StreamBytes -->|Transfer Complete| VerifyPhase["verify::verify_file"]
    VerifyPhase -->|Size & SHA-256 Match| RenamePart["Atomic Rename .part to Target"]
    RenamePart --> Success["Return Final PathBuf"]
```

Sources: `crates/ai-comfy-env/src/download.rs:118-178`, `crates/ai-comfy-env/src/verify.rs:14-33`

### Diagram 2: Transport Security and Redirect Flow

```mermaid
graph TD
    CallOpen["transport::open"] --> ParseURL["Url::parse"]
    ParseURL --> CheckLinks["links::check"]
    CheckLinks --> CheckAllowed["allowed_hosts match check"]
    CheckAllowed --> SelectProxy["Proxy Selection: loopback vs hosted"]
    SelectProxy --> ApplyRange["Attach Range Header if resuming"]
    ApplyRange --> CheckAuthHost["url host equals auth_host?"]
    CheckAuthHost -->|Yes| AttachToken["Attach Authorization: Bearer token"]
    CheckAuthHost -->|No| SendRequest["ureq::Agent request.call()"]
    AttachToken --> SendRequest
    SendRequest --> InspectResponse["Inspect HTTP Status"]
    InspectResponse -->|300..400 Redirect| IncrementHop["Increment hops count <= max_redirects"]
    IncrementHop --> ParseURL
    InspectResponse -->|200 / 206 OK| ReturnResponse["Return Response Body"]
```

Sources: `crates/ai-comfy-env/src/download/transport.rs:116-167`

---

# Page: Model Sources and Node Packs

# Model Sources and Node Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfy-env/src/source/install.rs](crates/ai-comfy-env/src/source/install.rs)
- [crates/ai-comfy-env/src/source/mod.rs](crates/ai-comfy-env/src/source/mod.rs)
- [crates/ai-comfy-env/src/source/pack/archive.rs](crates/ai-comfy-env/src/source/pack/archive.rs)
- [crates/ai-comfy-env/src/source/pack/mod.rs](crates/ai-comfy-env/src/source/pack/mod.rs)
- [crates/ai-comfy-env/src/source/pack/status.rs](crates/ai-comfy-env/src/source/pack/status.rs)
- [crates/ai-comfy-env/src/source/registry.rs](crates/ai-comfy-env/src/source/registry.rs)
- [crates/ai-comfy-env/src/source/registry/licences.rs](crates/ai-comfy-env/src/source/registry/licences.rs)
- [crates/ai-comfy-env/tests/nodepack.rs](crates/ai-comfy-env/tests/nodepack.rs)
- [crates/ai-comfy-env/tests/nodepack_archive.rs](crates/ai-comfy-env/tests/nodepack_archive.rs)
- [crates/ai-comfy-env/tests/nodepack_rig/mod.rs](crates/ai-comfy-env/tests/nodepack_rig/mod.rs)
- [crates/ai-comfy-env/tests/nodepack_status.rs](crates/ai-comfy-env/tests/nodepack_status.rs)
- [crates/ai-comfy-env/tests/source_basics.rs](crates/ai-comfy-env/tests/source_basics.rs)
- [crates/ai-comfy-env/tests/source_install.rs](crates/ai-comfy-env/tests/source_install.rs)
- [crates/ai-comfy-env/tests/source_licences.rs](crates/ai-comfy-env/tests/source_licences.rs)
- [crates/ai-comfy-env/tests/source_resolve.rs](crates/ai-comfy-env/tests/source_resolve.rs)

</details>



## Purpose and Scope
This page documents the `source/` module within `crates/ai-comfy-env`, which provides the core infrastructure for model source resolution, hosted/local registry state tracking, licence acceptance management, download workflows, and secure node pack unpacking [crates/ai-comfy-env/src/source/mod.rs:1-33](). The system enforces strict security invariants: models and node packs are validated against explicit host restrictions, archive structures are heavily scrutinized against path traversal and directory escape attacks, and no execution (such as running setup scripts or loading pickle code without explicit consent) occurs during installation [crates/ai-comfy-env/src/source/pack/mod.rs:1-19]().

Sources: `crates/ai-comfy-env/src/source/mod.rs:1-34`

---

## Resolution API and Spec Parsing
The resolution layer parses user-supplied URLs or specifications into typed domain objects (`SourceSpec` or `PackSpec`), matching them against authorized hosts and pinning revisions before any network requests occur [crates/ai-comfy-env/src/source/mod.rs:1-33](). 

The `parse` function handles URLs from HuggingFace, GitHub Releases, and Civitai, translating them into corresponding variants of `SourceSpec` [crates/ai-comfy-env/tests/source_basics.rs:132-184](). Similarly, `parse_pack` validates GitHub repository URLs, ensuring scheme enforcement (`https` only), absence of embedded credentials, and valid owner/repository naming conventions [crates/ai-comfy-env/src/source/pack/mod.rs:53-86]().

```mermaid
graph TD
    UserURL["User Input URL"] -->|parse_pack / parse| SpecDecision{"Spec Type"}
    SpecDecision -->|GitHub Repo| PackSpec["PackSpec { owner, repo, reference }"]
    SpecDecision -->|HF / GitHub Release / Civitai| SourceSpec["SourceSpecVariant"]
    PackSpec -->|Resolver::resolve_pack| PackCandidate["PackCandidate { commit, archive_url, licence }"]
    SourceSpec -->|Resolver::resolve| Candidate["Candidate { pin, url, format, licence }"]

    subCodeEntity["Code Entity Mapping"]
    classDef codeClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class UserURL,SpecDecision,PackSpec,SourceSpec,PackCandidate,Candidate codeClass;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for model and node pack resolution.*

Sources: `crates/ai-comfy-env/src/source/mod.rs:12-20`, `crates/ai-comfy-env/src/source/pack/mod.rs:53-86`, `crates/ai-comfy-env/tests/source_basics.rs:132-184`

---

## Registry, Entries, and Licence Tracking
Installed files and accepted licences are tracked in a persistent JSON document managed via `Registry` [crates/ai-comfy-env/src/source/registry.rs:1-76](). 

The `Registry` struct interacts with a JSON file, protecting against corruption and partial writes by writing to a temporary file (`.tmp`) and executing an atomic `std::fs::rename` operation [crates/ai-comfy-env/src/source/registry.rs:78-193](). 

```mermaid
graph TD
    RegistryCall["Registry::record / accept_licence"] --> ReadDoc["Registry::read Document"]
    ReadDoc --> ValidateSize["Verify MAX_FILE_BYTES & MAX_ENTRIES"]
    ValidateSize --> MutateVec["Modify entries / packs / licences Vec"]
    MutateVec --> SerializeJson["serde_json::to_string_pretty"]
    SerializeJson --> WriteTemp["std::fs::write to path.tmp"]
    WriteTemp --> AtomicRename["std::fs::rename to target path"]
    AtomicRename -->|Crash Safety| OldFilePreserved["Old registry remains intact if crash occurs"]

    subRegistryCode["Registry Code Entities"]
    classDef entityStyle fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class RegistryCall,ReadDoc,ValidateSize,MutateVec,SerializeJson,WriteTemp,AtomicRename entityStyle;
```
*Figure 2: Atomic write data flow in `Registry`.*

Licence acceptances are recorded separately from installed file entries via `LicenceRecord` [crates/ai-comfy-env/src/source/registry/licences.rs:1-30](). An acceptance binds to a specific source kind, pinned version (`pin`), licence name, and URL, ensuring that updates to model terms or version increments trigger re-consent prompts [crates/ai-comfy-env/src/source/registry/licences.rs:32-40]().

Sources: `crates/ai-comfy-env/src/source/registry.rs:1-201`, `crates/ai-comfy-env/src/source/registry/licences.rs:1-116`

---

## Installation Flow and Validation
The `Installer` struct coordinates downloading, pre-flight checking, verification, staging, and final placement of model files into ComfyUI directories [crates/ai-comfy-env/src/source/install.rs:89-119]().

Pre-flight validation occurs via `Installer::check`, which returns a `Result<PathBuf, Refusal>` [crates/ai-comfy-env/src/source/install.rs:133-184](). It inspects:
- Folder validity under `models` [crates/ai-comfy-env/src/source/install.rs:140]()
- File type and plain name compliance [crates/ai-comfy-env/src/source/install.rs:143-147]()
- Size limits (`MAX_FILE_BYTES`) [crates/ai-comfy-env/src/source/install.rs:148-150]()
- Explicit consents for pickle formats (which can execute code on load), unverified checksums, and licence agreements [crates/ai-comfy-env/src/source/install.rs:151-169]()
- Disk space availability (including `MARGIN_BYTES`) [crates/ai-comfy-env/src/source/install.rs:173-182]()

Sources: `crates/ai-comfy-env/src/source/install.rs:1-198`

---

## Node Packs: Discovery, Spec, and Status
Node packs represent third-party Python extensions fetched from GitHub repositories and placed in ComfyUI's `custom_nodes` directory [crates/ai-comfy-env/src/source/pack/mod.rs:1-19](). 

The `pack_status` function evaluates whether expected node packs are present, missing, or installed by the application versus installed manually by the user [crates/ai-comfy-env/src/source/pack/status.rs:47-89](). It reads directory entries within `custom_nodes`, ignoring hidden files and `__pycache__`, and compares folder names case-insensitively against registered packs [crates/ai-comfy-env/src/source/pack/status.rs:53-112]().

```mermaid
graph TD
    RecipeWanted["NodePack Recipe Definition"] --> PackStatusFn["pack_status(install, registry, wanted)"]
    CustomNodesDir["Read custom_nodes dir"] --> FilterFolders["Filter real dirs and symlink dirs"]
    RegistryPacks["Registry::packs()"] --> MatchLogic{"Match Folder & Record"}
    
    PackStatusFn --> FilterFolders
    PackStatusFn --> RegistryPacks
    MatchLogic -->|Found & Installed by App| InstalledHere["PackStatus::InstalledHere { commit }"]
    MatchLogic -->|Found on Disk, Not Recorded| Installed["PackStatus::Installed"]
    MatchLogic -->|No Matching Folder| Missing["PackStatus::Missing"]

    subStatusCode["Status Module Entities"]
    classDef statusClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class RecipeWanted,PackStatusFn,CustomNodesDir,RegistryPacks,MatchLogic,InstalledHere,Installed,Missing statusClass;
```
*Figure 3: Data flow and status determination for node packs in `pack_status`.*

Sources: `crates/ai-comfy-env/src/source/pack/mod.rs:1-34`, `crates/ai-comfy-env/src/source/pack/status.rs:1-112`

---

## Archive Safety and Path Traversal Defenses
Node pack archives are treated as hostile until fully parsed and verified [crates/ai-comfy-env/tests/nodepack_archive.rs:1-4](). The unpacking logic (`archive.rs` / `unpack`) enforces strict archive-safety invariants:
- **Path Traversal Defenses**: Paths containing parent directory references (`..`), absolute paths, backslashes, device names (e.g., `nul.py`), or trailing dots are immediately rejected with `PackRefusal::Unsafe` [crates/ai-comfy-env/tests/nodepack_archive.rs:13-39]()
- **Link Prohibitions**: Hard links and symbolic links within archives are refused [crates/ai-comfy-env/tests/nodepack_archive.rs:94-110]()
- **Special Files**: Device files and unsupported header formats (like PAX size extensions not accepted) are rejected [crates/ai-comfy-env/tests/nodepack_archive.rs:40-46, 112-115]()
- **Case Collision Checks**: Multiple entries differing only in case are rejected to prevent overwrite vulnerabilities on case-insensitive filesystems [crates/ai-comfy-env/tests/nodepack_archive.rs:53-86]()
- **Resource Limits**: Strict enforcement of maximum download sizes, total expanded uncompressed sizes, maximum individual file sizes, entry counts, and directory nesting depth (`PackLimits`) [crates/ai-comfy-env/src/source/pack/mod.rs:134-152]().

Sources: `crates/ai-comfy-env/src/source/pack/mod.rs:1-34`, `crates/ai-comfy-env/tests/nodepack_archive.rs:1-155`

---

# Page: Local Execution Engines

# Local Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-engine/src/registry.rs](crates/ai-engine/src/registry.rs)
- [docs/ADD-AN-ENGINE.md](docs/ADD-AN-ENGINE.md)

</details>



This page provides an overview of local model execution within the workspace via `craft-ai-engine`. Local execution engines allow applications to run models directly on the user's hardware using weights files (e.g., via engines like Candle or Burn), bridging local execution capabilities with the standard `Provider` and `AiClient` lifecycles.

For deep technical details, implementation specifics, and guides, refer to the child pages:
- **Engine Registry and Runners** ([Engine Registry and Runners](#6.1)) — Details on `EngineRegistry`, `ModelRunner`, `RunContext`, `job.rs`, provider bridging, testing helpers, and adding a new engine.
- **Feature Catalogue and Recipes** ([Feature Catalogue and Recipes](#6.2)) — Details on `craft-ai-features`, Wasm-safe tool catalogues, recipes (size, SHA, source, licence), setup steps, options, and engine requirements.
- **Custom and Third-Party Tools** ([Custom and Third-Party Tools](#6.3)) — Details on adopting custom tools, declarations, conformance tests, third-party integration, and custom connections/sources.

Sources: `crates/ai-engine/src/registry.rs:1-13`, `docs/ADD-AN-ENGINE.md:1-13`

---

## 6.1 Engine Registry and Runners

The local engine subsystem is anchored by `EngineRegistry`, which serves as a centralized collection of available model runners (`[crates/ai-engine/src/registry.rs:10-13]()`). App launchers or host environments register runners into an `EngineRegistry`, which is then supplied to the provider factory (`[docs/ADD-AN-ENGINE.md:112-119]()`).

A `ModelRunner` defines metadata for a model, its capabilities, input roles, and how to load its weights into a `LoadedModel` instance (`[docs/ADD-AN-ENGINE.md:16-42]()`). Execution occurs via `LoadedModel::run`, which interacts with `RunContext` to handle cancellation and progress reporting (`[docs/ADD-AN-ENGINE.md:46-56]()`). The testing utility `check_runner` provides a shared conformance harness to validate runner lifecycles, cancellation, and error handling (`[docs/ADD-AN-ENGINE.md:64-99]()`).

For detailed implementation patterns, provider bridging, and instructions on adding an engine, see [Engine Registry and Runners](#6.1).

```mermaid
title "Local Model Execution to Code Entities"
graph TD
    A["NaturalLanguage: "RegisterEngine""] --> B["CodeEntity: EngineRegistry::register()"]
    B --> C["CodeEntity: ModelRunner::load()"]
    C --> D["CodeEntity: LoadedModel::run()"]
    D --> E["CodeEntity: RunContext::check_cancelled()"]
    D --> F["CodeEntity: RunContext::progress()"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/ai-engine/src/registry.rs:1-94`, `docs/ADD-AN-ENGINE.md:1-127`

---

## 6.2 Feature Catalogue and Recipes

The `craft-ai-features` crate maintains the tool catalogue and declarative recipes required to expose models and tools to the application layer. Recipes specify metadata including file size, SHA hashes, source URLs, licensing details, setup steps, optional configurations, and execution engine requirements (`[docs/ADD-AN-ENGINE.md:124-126]()`).

To surface a local model in the UI launcher, a corresponding `NativeRoute` pointing to the engine name and model ID must be registered in the feature catalogue (`[docs/ADD-AN-ENGINE.md:124-126]()`). 

For complete documentation on Wasm-safe tool catalogues, recipe structures, and setup workflows, see [Feature Catalogue and Recipes](#6.2).

Sources: `docs/ADD-AN-ENGINE.md:124-126`

---

## 6.3 Custom and Third-Party Tools

Extending the system beyond built-in models involves adopting custom and third-party tools. This includes authoring custom tool declarations, executing conformance tests against runner implementations, configuring custom connection adapters, and integrating external data sources.

The architecture ensures that third-party integrations adhere to the same contract boundaries as core engine models, maintaining uniform handling of capabilities, request validation, and error translation.

For guidance on adopting tools, running conformance checks, and setting up custom connections, see [Custom and Third-Party Tools](#6.3).

Sources: `docs/ADD-AN-ENGINE.md:1-127`

```mermaid
title "Local Engine Integration Architecture"
graph TD
    Registry["EngineRegistry"] --> Runner["ModelRunner"]
    Runner --> Loaded["LoadedModel"]
    Loaded --> Context["RunContext"]
    FeatureCat["Feature Catalogue"] --> Recipe["Model Recipe"]
    Recipe --> NativeRoute["NativeRoute"]

    style Registry fill:none,stroke:#000,stroke-width:1px
    style Runner fill:none,stroke:#000,stroke-width:1px
    style Loaded fill:none,stroke:#000,stroke-width:1px
    style Context fill:none,stroke:#000,stroke-width:1px
    style FeatureCat fill:none,stroke:#000,stroke-width:1px
    style Recipe fill:none,stroke:#000,stroke-width:1px
    style NativeRoute fill:none,stroke:#000,stroke-width:1px
```

Sources: `crates/ai-engine/src/registry.rs:10-81`, `docs/ADD-AN-ENGINE.md:16-56`, `docs/ADD-AN-ENGINE.md:124-126`

---

# Page: Engine Registry and Runners

# Engine Registry and Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-engine/src/registry.rs](crates/ai-engine/src/registry.rs)
- [crates/ai-engine/src/runner.rs](crates/ai-engine/src/runner.rs)
- [crates/ai-engine/src/testing.rs](crates/ai-engine/src/testing.rs)
- [crates/ai-engine/tests/provider.rs](crates/ai-engine/tests/provider.rs)
- [docs/ADD-AN-ENGINE.md](docs/ADD-AN-ENGINE.md)

</details>



## Purpose and Scope
This page details the local model execution architecture within the `craft-ai-engine` crate. It covers how local inference runners are discovered, managed, and executed via `EngineRegistry`, how model authors implement `ModelRunner` and `LoadedModel`, how `RunContext` handles cancellation and progress tracking, and how conformance testing bridges runners to the core `Provider` interface.

---

## Engine Registry Architecture

The `EngineRegistry` struct maintains a collection of thread-safe model runners (`Arc<dyn ModelRunner>`), serving as the single source of truth for all local engines and models available in an application build [crates/ai-engine/src/registry.rs:1-13](). 

Key behaviors of `EngineRegistry`:
- **Registration & Replacement**: The `register` and `register_arc` methods insert a runner or overwrite any existing runner sharing the same engine name (case-insensitive) and model identifier [crates/ai-engine/src/registry.rs:20-33]().
- **Chaining**: The `with` method enables builder-pattern chaining during initialization [crates/ai-engine/src/registry.rs:35-39]().
- **Bulk Extension**: The `extend` method ingests collections of runners provided by engine crates [crates/ai-engine/src/registry.rs:41-47]().
- **Lookup & Query**: Methods like `find`, `engines`, and `runners_of` query registered runtimes using case-insensitive engine names [crates/ai-engine/src/registry.rs:49-76]().

```mermaid
graph TD
  A["ClientApp"] -->|Calls| B["EngineRegistry::register_arc"]
  B --> C["EngineRegistry"]
  C -->|Stores| D["Vec<Arc<dyn ModelRunner>>"]
  D -->|Queried by| E["EngineRegistry::find"]
  D -->|Enumerated by| F["EngineRegistry::engines"]
  
  sub5["Code Entity Space"]
  click C href "crates/ai-engine/src/registry.rs:11" "EngineRegistry"
  click D href "crates/ai-engine/src/registry.rs:12" "runners"
  click E href "crates/ai-engine/src/registry.rs:50" "find"
  click F href "crates/ai-engine/src/registry.rs:58" "engines"
```
Sources: `crates/ai-engine/src/registry.rs:1-81`

---

## Model Runners and Loading Lifecycle

Model execution is separated into two primary traits defined in `crates/ai-engine/src/runner.rs`: `ModelRunner` and `LoadedModel` [crates/ai-engine/src/runner.rs:1-48]().

- **`ModelRunner`**: Represents an unweighted description of a model on a specific engine (e.g., `candle`, `burn`) [crates/ai-engine/src/runner.rs:12-16]()]. It exposes metadata (`engine`, `model`, `accelerators`) and a `load` function that reads weights from disk once [crates/ai-engine/src/runner.rs:16-35]().
- **`LoadedModel`**: Represents weights loaded into memory and ready for inference [crates/ai-engine/src/runner.rs:37-41](). Because jobs for a single model run sequentially, `run` takes `&mut self` for scratch buffer mutation without requiring internal synchronization [crates/ai-engine/src/runner.rs:39-48]().

```mermaid
graph TD
  A["ModelWeightsPath"] -->|Passed to| B["ModelRunner::load"]
  B -->|Produces| C["Box<dyn LoadedModel>"]
  C -->|Executes request via| D["LoadedModel::run"]
  D -->|Yields| E["Vec<Output>"]

  sub6["Code Entity Space"]
  click B href "crates/ai-engine/src/runner.rs:34" "load"
  click C href "crates/ai-engine/src/runner.rs:34" "LoadedModel"
  click D href "crates/ai-engine/src/runner.rs:47" "run"
```
Sources: `crates/ai-engine/src/runner.rs:1-48`

---

## Execution Context and Cancellation

The `RunContext` struct bridges running jobs to core monitoring and control facilities, allowing a `LoadedModel` to report progress, surface notices, and check for cancellation [crates/ai-engine/src/runner.rs:50-108]().

- **Cancellation Checks**: `RunContext::is_cancelled` and `RunContext::check_cancelled` inspect an `AtomicBool` flag to abort inference steps promptly [crates/ai-engine/src/runner.rs:80-92]().
- **Progress Reporting**: `RunContext::progress` updates job progress percentages atomically (`0` to `99`) [crates/ai-engine/src/runner.rs:94-98]().
- **Non-Error Notices**: `RunContext::notice` appends diagnostic events (such as fallback notifications) to the job event log [crates/ai-engine/src/runner.rs:100-107]().

Sources: `crates/ai-engine/src/runner.rs:50-108`

---

## Provider Bridging and Conformance Testing

The `craft-ai-engine` crate provides test helpers and reference runners in `crates/ai-engine/src/testing.rs` to validate engine implementations against the core `Provider` contract [crates/ai-engine/src/testing.rs:1-196]().

- **`FakeRunner`**: A scriptable mock implementing `ModelRunner` and `LoadedModel` with configurable steps, failure modes (`Behaviour::Fail`), and panic behavior (`Behaviour::Panic`) [crates/ai-engine/src/testing.rs:37-138]().
- **`check_runner` / `check_runner_paced`**: Wires a runner into `EngineProvider` and executes the shared conformance suite covering job lifecycles, cancellation propagation, request rejection, and weights caching [crates/ai-engine/src/testing.rs:144-196]().

```mermaid
graph TD
  A["FakeRunner"] -->|Wrapped by| B["EngineProvider"]
  B -->|Drives conformance suite| C["check_runner_paced"]
  C -->|Validates| D["run_lifecycle_paced"]
  C -->|Validates| E["run_cancel_paced"]
  C -->|Validates| F["run_rejects"]

  sub7["Code Entity Space"]
  click A href "crates/ai-engine/src/testing.rs:37" "FakeRunner"
  click B href "crates/ai-engine/src/provider.rs" "EngineProvider"
  click C href "crates/ai-engine/src/testing.rs:163" "check_runner_paced"
```
Sources: `crates/ai-engine/src/testing.rs:1-196`, `crates/ai-engine/tests/provider.rs:1-204`

---

## Process for Adding a New Engine

Adding a new local model or engine requires implementing the `ModelRunner` and `LoadedModel` traits, verifying correctness with conformance utilities, and registering the runner [docs/ADD-AN-ENGINE.md:1-126]().

1. **Implement `ModelRunner`**: Define the engine name, model identity, capability requirements, and weights loader [docs/ADD-AN-ENGINE.md:10-42]().
2. **Implement `LoadedModel`**: Handle request decoding, invocation loops, progress updates, and cancellation checks within `RunContext` [docs/ADD-AN-ENGINE.md:44-57]().
3. **Verify with `check_runner`**: Invoke the test harness within the engine crate's test suite to ensure robust error handling and lifecycle compliance [docs/ADD-AN-ENGINE.md:62-100]().
4. **Register with `EngineRegistry`**: Expose the runners via an engine module function and register them into the client application's provider factory [docs/ADD-AN-ENGINE.md:102-126]().

Sources: `docs/ADD-AN-ENGINE.md:1-127`

---

# Page: Feature Catalogue and Recipes

# Feature Catalogue and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/tests/custom_tools.rs](crates/ai-client/tests/custom_tools.rs)
- [crates/ai-client/tests/local_native.rs](crates/ai-client/tests/local_native.rs)
- [crates/ai-features/src/catalogue.rs](crates/ai-features/src/catalogue.rs)
- [crates/ai-features/src/engine.rs](crates/ai-features/src/engine.rs)
- [crates/ai-features/src/lib.rs](crates/ai-features/src/lib.rs)
- [crates/ai-features/src/options.rs](crates/ai-features/src/options.rs)
- [crates/ai-features/src/recipe.rs](crates/ai-features/src/recipe.rs)
- [crates/ai-features/src/setup.rs](crates/ai-features/src/setup.rs)
- [crates/ai-features/tests/engine.rs](crates/ai-features/tests/engine.rs)
- [crates/ai-features/tests/features.rs](crates/ai-features/tests/features.rs)
- [crates/ai-features/tests/options.rs](crates/ai-features/tests/options.rs)
- [crates/ai-features/tests/setup.rs](crates/ai-features/tests/setup.rs)

</details>



## Purpose and Scope

The `craft-ai-features` crate (`crates/ai-features/`) provides a pure-data and logic integration layer that compiles cleanly to WebAssembly (Wasm). It acts as the canonical source of truth for what Craft applications (`PhotoCraft`, `LightCraft`, `EffectCraft`, `DesignCraft`, `FilmCraft`) can accomplish with AI, mapping abstract user capabilities to concrete local recipes, model weights, node packs, and hosted cloud options. 

The core responsibilities of this module include:
- Defining the Wasm-safe built-in feature catalogue (`craft_ai_features::builtin`) [crates/ai-features/src/catalogue.rs:94-96]().
- Managing recipes consisting of immutable model file definitions (`ModelFile`), cryptographic SHA-256 hashes, source endpoints (`Source`), and licence restrictions (`Licence`) [crates/ai-features/src/recipe.rs:1-130]().
- Constructing interactive setup offers (`SetupOffer`) and validating inventory states (`Inventory`) to compute missing files, disk requirements, and hardware blockers [crates/ai-features/src/setup.rs:100-116]().
- Deriving unified setup options (`SetupOption`) for the launcher UI and app-level popups [crates/ai-features/src/options.rs:42-86]().
- Evaluating system hardware profiles (`SystemProfile`, `Gpu`, `EngineOffer`) to render deterministic engine advice (`EngineAdvice`) [crates/ai-features/src/engine.rs:53-129]().

Sources:
- `crates/ai-features/src/lib.rs:1-37`
- `crates/ai-features/src/catalogue.rs:94-96`
- `crates/ai-features/src/recipe.rs:1-131`
- `crates/ai-features/src/setup.rs:100-116`
- `crates/ai-features/src/options.rs:42-86`
- `crates/ai-features/src/engine.rs:53-129`

---

## Wasm-Safe Tool Catalogue and Core Types

The feature catalogue groups AI functionalities by unique feature identifiers (`id`), human-readable titles, user summaries, and associated capability IDs (`CapabilityId`) [crates/ai-features/src/catalogue.rs:30-41](). Each feature declares which application roles it powers (`AppUse`) and the required input roles (`InputRole`) such as `Source`, `Mask`, or `Prompt` [crates/ai-features/src/catalogue.rs:12-20, 110]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    C["craft_ai_features::builtin()"] --> F["Feature struct"]
    F --> |"capability"| CID["CapabilityId (\"image.segment\")"]
    F --> |"local"| LR["LocalRecipe"]
    F --> |"cloud"| CO["Vec<CloudOption>"]
    
    subnl ["Natural Language Space"]
    N1["\"Select subject\" tool in PhotoCraft"] --> C
    N2["\"SAM 3\" local model execution"] --> LR
    N3["\"OpenAI image editing\" cloud service"] --> CO

    style C fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

The primary catalogue function `builtin()` initializes and returns all static feature definitions, verified by test assertions ensuring stable count and valid capability bindings [crates/ai-features/src/catalogue.rs:94-96](), [crates/ai-features/tests/features.rs:31-54]().

Sources:
- `crates/ai-features/src/catalogue.rs:1-112`
- `crates/ai-features/src/feature.rs:1-50`
- `crates/ai-features/tests/features.rs:31-54`

---

## Recipes: Models, Sources, Licences, and Node Packs

When a feature can execute locally, its `LocalRecipe` structure specifies the exact model files (`ModelFile`), required ComfyUI custom node packs (`NodePack`), minimum VRAM requirements (`min_vram_mb`), and optional native runtime routes (`NativeRoute`) [crates/ai-features/src/recipe.rs:91-108]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    LR2["LocalRecipe"] --> MF["ModelFile"]
    LR2 --> NP["NodePack"]
    LR2 --> NR["NativeRoute"]
    MF --> SRC["Source enum (HuggingFace / Url)"]
    MF --> LIC["Licence struct"]
    
    subnl ["Natural Language Space"]
    NL1["\"SAM 3\" model weights"] --> MF
    NL2["\"ComfyUI-SAM3\" custom node directory"] --> NP
    NL3["\"Meta SAM License\" gating terms"] --> LIC

    style LR2 fill:none,stroke:#000,stroke-width:1px
    style MF fill:none,stroke:#000,stroke-width:1px
```

### Model File Validation and Verification

Every `ModelFile` contains precise sizing data and a lowercase hex-encoded SHA-256 checksum [crates/ai-features/src/recipe.rs:53-64](). Unit tests validate that checksum string formats conform strictly to 64 hex characters and point exclusively to secure https endpoints [crates/ai-features/tests/features.rs:57-72]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `folder` | `String` | Subdirectory under ComfyUI `models/` (e.g., `sam3`) [crates/ai-features/src/recipe.rs:56]() |
| `filename` | `String` | Exact target filename (e.g., `sam3.safetensors`) [crates/ai-features/src/recipe.rs:58]() |
| `size_bytes` | `u64` | Expected file size in bytes for progress tracking and disk checks [crates/ai-features/src/recipe.rs:59]() |
| `sha256` | `String` | Lowercase 64-character SHA-256 hash verified post-download [crates/ai-features/src/recipe.rs:60]() |
| `source` | `Source` | Origin specification (`HuggingFace` with pinned revision or direct `Url`) [crates/ai-features/src/recipe.rs:11-21]() |
| `licence` | `Licence` | Distribution terms, acceptance flags, and notes [crates/ai-features/src/recipe.rs:41-51]() |

Sources:
- `crates/ai-features/src/recipe.rs:1-131`
- `crates/ai-features/tests/features.rs:57-88`

---

## Setup Steps, Offers, and Portable Bundles

The `setup_offer()` function evaluates a target feature against a system profile (`SystemProfile`) and local inventory (`Inventory`) to generate a step-by-step installation plan (`SetupOffer`) [crates/ai-features/src/setup.rs:100-116](). 

On Windows platforms, the module inspects available graphics hardware via `portable_for()` to select the appropriate pinned ComfyUI portable release archive (such as `ComfyUI_windows_portable_nvidia.7z` or older GTX CUDA variants) [crates/ai-features/src/setup.rs:129-158]().

| StepKind | Title / Purpose | Download Source / Action |
| :--- | :--- | :--- |
| `StepKind::ComfyUi` | Install ComfyUI runtime | Pinned GitHub Release archive (`COMFYUI_TAG`) [crates/ai-features/src/setup.rs:25, 51]() |
| `StepKind::Tools` | Install Custom Node Packs | Git clone or archive extraction into `custom_nodes/` [crates/ai-features/src/setup.rs:52]() |
| `StepKind::Model` | Download Model Weights | Https download into designated model subdirectory [crates/ai-features/src/setup.rs:53]() |
| `StepKind::Finish` | Finalize setup state | Local validation and flag recording [crates/ai-features/src/setup.rs:54]() |

Sources:
- `crates/ai-features/src/setup.rs:1-323`
- `crates/ai-features/tests/setup.rs:1-206`

---

## Derived Setup Options and Route Mapping

To maintain strict consistency between the launcher's main configuration screen and app-level "missing model" popups, setup options are derived dynamically via `setup_options()` from the core feature catalogue [crates/ai-features/src/options.rs:1-6]().

- **Local Routes**: Generated from features possessing a `LocalRecipe`, mapping to `Route::Local { feature }` [crates/ai-features/src/options.rs:14-16]().
- **Service Routes**: Generated from `CloudOption` presets (`craft_ai_core::PRESETS`), mapping to `Route::Service { preset }` and aggregating all features unlocked by that service [crates/ai-features/src/options.rs:17-18, 59-82]().

Sources:
- `crates/ai-features/src/options.rs:1-86`
- `crates/ai-features/tests/options.rs:1-102`

---

## Engine Requirements, Advice, and System Profiling

The engine advice submodule (`craft_ai_features::engine`) ranks available local execution engines (`comfyui`, `candle`, `burn`) based on operating system, detected GPU vendor, dedicated VRAM, and application-level adapter capabilities [crates/ai-features/src/engine.rs:1-19]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    SP["SystemProfile"] --> AD["advise() function"]
    EO["Vec<EngineOffer>"] --> AD
    AD --> EA["Vec<EngineAdvice>"]
    EA --> PACE["Pace enum (Gpu / Unsure / Cpu)"]

    subnl ["Natural Language Space"]
    NL1["\"NVIDIA RTX 3090 Ti\" hardware detection"] --> SP
    NL2["\"Should use your graphics card\" recommendation"] --> EA

    style SP fill:none,stroke:#000,stroke-width:1px
    style AD fill:none,stroke:#000,stroke-width:1px
    style EA fill:none,stroke:#000,stroke-width:1px
```

The evaluation logic compares GPU specifications against minimum VRAM thresholds and sorts candidates by performance pace (`Pace::Gpu` > `Pace::Unsure` > `Pace::Cpu`), preferring built-in engines over separate server runtimes when hardware support is confirmed [crates/ai-features/src/engine.rs:99-129]().

Sources:
- `crates/ai-features/src/engine.rs:1-240`
- `crates/ai-features/tests/engine.rs:1-210`

---

# Page: Custom and Third-Party Tools

# Custom and Third-Party Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/examples/custom_tool.rs](crates/ai-client/examples/custom_tool.rs)
- [crates/ai-client/tests/custom.rs](crates/ai-client/tests/custom.rs)
- [crates/ai-client/tests/support/describe_tool.rs](crates/ai-client/tests/support/describe_tool.rs)
- [crates/ai-client/tests/tools.rs](crates/ai-client/tests/tools.rs)
- [docs/custom-connections-and-sources.md](docs/custom-connections-and-sources.md)

</details>



## Purpose and Scope

This page covers the technical mechanisms for adopting and declaring custom tools, custom OpenAI-compatible connections, remote model sources, local files, and GitHub node packs within the `craft-ai-integrations` ecosystem. It details the data flow, validation constraints, security boundaries, and conformance patterns required when integrating third-party components into the shared AI layer.

Sources:
- `docs/custom-connections-and-sources.md:1-77`
- `crates/ai-client/examples/custom_tool.rs:1-78`
- `crates/ai-client/tests/support/describe_tool.rs:1-159`

---

## Custom Tool Declarations and Conformance Pipeline

Adding a custom tool to the shared AI layer involves four core moving parts orchestrated across `AiClient`, `ToolDesk`, and a `ProviderFactory`:
1. **Tool Declaration (`Role`)**: A suite-wide identifier, a user-facing label, a parsing capability string, and required input roles (`InputRole`) [crates/ai-client/tests/support/describe_tool.rs:36-44]().
2. **Model Offering (`ModelInfo`)**: Models capable of executing the tool's capability spec [crates/ai-client/tests/support/describe_tool.rs:46-50]().
3. **Connection (`Connection`)**: Endpoint descriptors defining local or remote localities, authentication mechanisms, and bound models [crates/ai-client/tests/support/describe_tool.rs:52-63]().
4. **Provider Adapter**: Registered via `ProviderFactory` to translate abstract requests into concrete engine or network calls [crates/ai-client/tests/support/describe_tool.rs:141-157]().

```mermaid
graph TD
  sub5[""NaturalLanguage:ToolDefinition""] -->|RoleId| nodeA[""craft_ai_core::Role""]
  sub6[""NaturalLanguage:Registry""] -->|ToolDeskAPI| nodeB[""craft_ai_client::ToolDesk""]
  sub7[""NaturalLanguage:SharedPersistence""] -->|JSONStore| nodeC[""craft_ai_native::shared::SharedStore""]
  sub8[""NaturalLanguage:AdapterFactory""] -->|RegistryFn| nodeD[""craft_ai_client::ProviderFactory""]

  nodeA --> nodeB
  nodeB --> nodeC
  nodeD --> nodeB
```
*Diagram 1: Bridging Natural Language Tool Concepts to Code Entities (`Role`, `ToolDesk`, `SharedStore`, `ProviderFactory`)*

Sources:
- `crates/ai-client/examples/custom_tool.rs:26-44`
- `crates/ai-client/tests/support/describe_tool.rs:36-157`

---

## Custom OpenAI-Compatible Connections and Probes

Custom OpenAI-compatible endpoints are established using `ConnectionDraft::custom()` [crates/ai-client/tests/custom.rs:52-59]() and validated through `ConnectionManager::test_draft()` [crates/ai-client/tests/custom.rs:78-84](). 

The connection validation pipeline executes the following checks:
1. **Endpoint Security**: Remote addresses must enforce HTTPS. HTTP is exclusively permitted for loopback addresses (`127.0.0.1` or `[::1]`) [docs/custom-connections-and-sources.md:13-14]().
2. **Key Header Configuration**: Optional API keys default to `Authorization: Bearer`. Custom headers such as `x-api-key` are supported via `ConnectionDraft::key_header` [docs/custom-connections-and-sources.md:10-11](), [crates/ai-client/tests/custom.rs:56-57]().
3. **Probe Mechanics**: The `Test` action requests the `/models` endpoint using the supplied key, then repeats the request without a key [docs/custom-connections-and-sources.md:16-18](), [crates/ai-client/tests/custom.rs:127-137](). An authentication error (`401 Unauthorized`) on the second request confirms that the server enforces key validation (`Confirmed::KeyAccepted`) [docs/custom-connections-and-sources.md:16-17](), [crates/ai-client/tests/custom.rs:93-96]().

```mermaid
graph TD
  sub9[""NaturalLanguage:ConnectionForm""] -->|DraftInput| nodeE[""craft_ai_core::ConnectionDraft""]
  sub10[""NaturalLanguage:ConnectionValidator""] -->|TestDraft| nodeF[""craft_ai_client::ConnectionManager""]
  sub11[""NaturalLanguage:SecretPersistence""] -->|StoreSecret| nodeG[""craft_ai_native::secrets::SecretStore""]

  nodeE --> nodeF
  nodeF --> nodeG
```
*Diagram 2: Bridging Connection Configuration Concepts to Code Entities (`ConnectionDraft`, `ConnectionManager`, `SecretStore`)*

Sources:
- `docs/custom-connections-and-sources.md:6-25`
- `crates/ai-client/tests/custom.rs:52-137`

---

## Local and Remote Model Sources & Security Constraints

Model sources support Hugging Face repository files, GitHub release assets, Civitai model versions, and direct local files [docs/custom-connections-and-sources.md:27-36]().

### Source Resolution and Verification

| Source Type | Size Resolution | Checksum / Digest Mechanism |
| --- | --- | --- |
| **Hugging Face** | Repository API | Published LFS SHA-256 (when present) [docs/custom-connections-and-sources.md:33]() |
| **GitHub Release** | Asset Metadata | Published `sha256:` digest (when present) [docs/custom-connections-and-sources.md:34]() |
| **Civitai** | Download Response | Version metadata SHA-256 (when present) [docs/custom-connections-and-sources.md:35]() |
| **Local File** | Filesystem Stat | Computed SHA-256 hash during staging [docs/custom-connections-and-sources.md:36]() |

When remote sources do not publish a cryptographic digest, installation is marked as **observed, not verified** [docs/custom-connections-and-sources.md:38-39](). Explicit user consent is required before unverified installations proceed [docs/custom-connections-and-sources.md:40]().

### File Format Security

Files are filtered by extension to mitigate arbitrary code execution risks:
- **Safe Formats**: `.safetensors`, `.gguf`, `.onnx` are classified as non-pickle formats [docs/custom-connections-and-sources.md:49-50]().
- **Unsafe / Pickle Formats**: `.ckpt`, `.pt`, `.pth`, `.bin`, `.pkl`, and `.pickle` can execute code upon loading and require explicit user consent [docs/custom-connections-and-sources.md:50-52](). The installer inspects file magic bytes for known signatures without executing deserialization parsers [docs/custom-connections-and-sources.md:51-53]().

Sources:
- `docs/custom-connections-and-sources.md:26-54`

---

## GitHub Node Packs and Archive Defense

Node packs reference public repositories on `github.com` via HTTPS, optionally pinned to specific tags, branches, or full commit SHAs [docs/custom-connections-and-sources.md:57-58](). Consent is bound strictly to the resolved commit SHA [docs/custom-connections-and-sources.md:58-60]().

### Hostile Archive Defenses
When expanding downloaded node pack tarballs, the archive reader implements strict defensive rules:
- Refuses symbolic links, device files, and special file descriptors [docs/custom-connections-and-sources.md:62]().
- Rejects paths traversing outside a single top-level folder [docs/custom-connections-and-sources.md:62-63]().
- Enforces size, file-count, and depth limits to prevent resource exhaustion [docs/custom-connections-and-sources.md:64-65]().
- Creates entries strictly as non-executable ordinary files; existing destination directories are never overwritten [docs/custom-connections-and-sources.md:65-66]().
- **No Code Execution**: Manifest files such as `requirements.txt`, `install.py`, or `setup.py` are indexed for informational presence only; python packages are not installed and installation scripts are never executed [docs/custom-connections-and-sources.md:68-70]().

Sources:
- `docs/custom-connections-and-sources.md:55-70`

---

# Page: Persistence, Secrets and Consent (craft-ai-native)

# Persistence, Secrets and Consent (craft-ai-native)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/tools.rs](crates/ai-client/src/tools.rs)
- [crates/ai-client/tests/picks.rs](crates/ai-client/tests/picks.rs)
- [crates/ai-client/tests/recommended.rs](crates/ai-client/tests/recommended.rs)
- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-native/src/catalog_file.rs](crates/ai-native/src/catalog_file.rs)
- [crates/ai-native/src/lib.rs](crates/ai-native/src/lib.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)

</details>



This page provides a high-level overview of `craft-ai-native`, the desktop-only persistence, secret management, and consent tracking crate within the `craft-ai-integrations` workspace [crates/ai-native/src/lib.rs:1-4](). Because this crate performs direct file system and operating system API calls, it is strictly isolated from Wasm targets [crates/ai-native/src/lib.rs:1-3] and relies on `craft-ai-core` for pure data models. 

For full technical specifications, file schemas, and concurrency implementation details, refer to the child pages:
- [Shared Store and Atomic File Writes](#7.1)
- [Secret Stores and Consent Ledger](#7.2)

```mermaid
graph TD
    subcode["Code Entity Space"]
        PR["paths::ai_dir()"] --> ST["shared::SharedStore"]
        PR --> CF["catalog_file::CatalogFile"]
        ST --> SF["store.rs (StoreFile)"]
        CF --> CT["picks::Catalog"]
    end
    
    subnl["Natural Language Space"] --> subcode
```
**Figure 1:** *Bridge from conceptual file layout to code structures in `craft-ai-native`.*

Sources: `crates/ai-native/src/paths.rs:31-36`, `crates/ai-native/src/shared.rs:74-78`, `crates/ai-native/src/catalog_file.rs:27-31`

---

## 7.1 Shared Store and Atomic File Writes

The `craft-ai-native` crate manages filesystem path resolution via `paths.rs` [crates/ai-native/src/paths.rs:1-14] and coordinates multi-process access to the launcher's connection database using `SharedStore` [crates/ai-native/src/shared.rs:1-15]. Paths adapt to operating system standards (`%LOCALAPPDATA%` on Windows, `Application Support` on macOS, and `$XDG_CONFIG_HOME` on Linux) with support for the `CRAFT_AI_DIR` environment override [crates/ai-native/src/paths.rs:4-13].

Writes to the shared store and related log files are serialized using file locks and atomic file replacement strategies (writing to a temporary file before renaming) to ensure that partial writes, crashes, or concurrent updates from multiple apps never corrupt state [crates/ai-native/src/lib.rs:15-22, crates/ai-native/src/shared.rs:6-9]. 

For comprehensive coverage of path resolution rules, locked updates, rotation policies for `HistoryFile`, and concurrency tests, see [Shared Store and Atomic File Writes](#7.1).

Sources: `crates/ai-native/src/paths.rs:1-75`, `crates/ai-native/src/shared.rs:1-146`, `crates/ai-native/src/lib.rs:15-23`

---

## 7.2 Secret Stores and Consent Ledger

Secrets (such as API keys) and privacy consents are handled via pluggable backends and local ledgers. The `secrets` module provides the `SecretStore` trait alongside implementations for OS keychains, passphrase-encrypted files, environment variables, in-memory test stores, and layered chains [crates/ai-native/src/lib.rs:9]. A strict invariant prevents secret values from leaking into logs, error messages, or cleartext files [crates/ai-native/src/lib.rs:15-18].

```mermaid
graph TD
    subcode["Code Entity Space"]
        SS["secrets::SecretStore"] --> OS["secrets::KeychainStore"]
        SS --> FS["secrets::EncryptedFileStore"]
        SS --> MS["secrets::MemoryStore"]
        SS --> LS["secrets::LayeredStore"]
        CL["ConsentFile"] --> CORE["consent::ConsentLedger"]
    end

    subnl["Secret & Consent Architecture"] --> subcode
```
**Figure 2:** *Mapping secret store implementations and consent ledgers to code entities.*

Sources: `crates/ai-native/src/lib.rs:9-12`, `crates/ai-native/src/secrets.rs:1-1` (impls in module), `crates/ai-native/src/consent_file.rs:1-10`

The consent ledger (`ConsentFile`) tracks user permissions and disclosures per application [crates/ai-native/src/lib.rs:11]. Damage to the consent file forces the application to re-prompt the user rather than failing catastrophically [crates/ai-native/src/lib.rs:11].

For detailed implementation patterns of `SecretStore` backends and the exact consent ledger file format, see [Secret Stores and Consent Ledger](#7.2).

Sources: `crates/ai-native/src/lib.rs:9-12`, `crates/ai-native/src/consent_file.rs:1-15`

---

# Page: Shared Store and Atomic File Writes

# Shared Store and Atomic File Writes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/tools.rs](crates/ai-client/src/tools.rs)
- [crates/ai-client/tests/picks.rs](crates/ai-client/tests/picks.rs)
- [crates/ai-client/tests/recommended.rs](crates/ai-client/tests/recommended.rs)
- [crates/ai-core/src/lib.rs](crates/ai-core/src/lib.rs)
- [crates/ai-native/src/catalog_file.rs](crates/ai-native/src/catalog_file.rs)
- [crates/ai-native/src/lib.rs](crates/ai-native/src/lib.rs)
- [crates/ai-native/src/paths.rs](crates/ai-native/src/paths.rs)
- [crates/ai-native/src/shared.rs](crates/ai-native/src/shared.rs)
- [crates/ai-native/tests/shared_store.rs](crates/ai-native/tests/shared_store.rs)

</details>



## Purpose and Scope
This page details the implementation of persistent state management in `craft-ai-native`, focusing on file path resolution (`paths.rs`) [crates/ai-native/src/paths.rs:1-128](), the locked atomic store writer (`shared.rs`) [crates/ai-native/src/shared.rs:1-179](), catalog overrides (`catalog_file.rs`) [crates/ai-native/src/catalog_file.rs:1-82](), and concurrency safety guarantees.

---

## Path Resolution (`paths.rs`)
The `paths` module establishes standard operating system file locations for configuration, connections, secrets, request logs, curated model catalogs, workflows, and service specifications [crates/ai-native/src/paths.rs:1-74]().

### Operating System Conventions
The root configuration directory resolves per platform via `paths::ai_dir()` [crates/ai-native/src/paths.rs:31-36]():
* **Windows**: `%LOCALAPPDATA%\ArtCraft\ai` [crates/ai-native/src/paths.rs:6]()
* **macOS**: `~/Library/Application Support/ArtCraft/ai` [crates/ai-native/src/paths.rs:7]()
* **Linux**: `$XDG_CONFIG_HOME/ArtCraft/ai` (defaulting to `~/.config/ArtCraft/ai`) [crates/ai-native/src/paths.rs:8]()

### Environment Override
The environment variable `CRAFT_AI_DIR` (`paths::DIR_ENV`) overrides the base directory for headless runs, testing, or portable installations [crates/ai-native/src/paths.rs:13-18](). The helper `paths::pick_dir()` handles precedence, ignoring empty overrides [crates/ai-native/src/paths.rs:38-43]().

### Managed File Constants
Functions map specific file and directory paths inside the AI configuration root:
* `paths::store_path()` returns `connections.json` (`paths::STORE_FILE`) [crates/ai-native/src/paths.rs:20, 45-48]()
* `paths::secrets_path()` returns `secrets.enc.json` (`paths::SECRETS_FILE`) [crates/ai-native/src/paths.rs:22, 50-53]()
* `paths::catalog_path()` returns `catalog.json` (`paths::CATALOG_FILE`) [crates/ai-native/src/paths.rs:25, 55-58]()
* `paths::history_path()` returns `jobs.jsonl` (`paths::HISTORY_FILE`) [crates/ai-native/src/paths.rs:24, 60-63]()
* `paths::workflow_dir()` returns the `workflows` directory [crates/ai-native/src/paths.rs:27-28, 65-69]()
* `paths::specs_dir()` returns the `specs` directory [crates/ai-native/src/paths.rs:71-74]()
* `paths::suggested_models_dir()` proposes a sibling `models` directory next to the `ai` folder [crates/ai-native/src/paths.rs:76-91]()

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        OS["OS Local Config Dir"]
        Env["Environment Override (CRAFT_AI_DIR)"]
    end
    subgraph CodeSpace["Code Entity Space"]
        Pick["paths::pick_dir()"]
        AiDir["paths::ai_dir()"]
        Store["paths::store_path() -> connections.json"]
        Secrets["paths::secrets_path() -> secrets.enc.json"]
        Catalog["paths::catalog_path() -> catalog.json"]
        History["paths::history_path() -> jobs.jsonl"]
        Workflow["paths::workflow_dir() -> workflows/"]
    end
    OS --> Pick
    Env --> Pick
    Pick --> AiDir
    AiDir --> Store
    AiDir --> Secrets
    AiDir --> Catalog
    AiDir --> History
    AiDir --> Workflow
```
Sources: `crates/ai-native/src/paths.rs`

---

## The Shared Store Implementation (`shared.rs`)
The `SharedStore` struct manages the launcher's connection and default binding state (`connections.json`), shared across multiple client applications [crates/ai-native/src/shared.rs:1-78]().

### Error Handling and Types
Failures are captured in `SharedError`, mapping underlying `io::Error` and `StoreError` types [crates/ai-native/src/shared.rs:29-38](). Schema version mismatches where the file is newer than supported map to `ErrorKind::Unsupported` via `From<SharedError> for AiError` [crates/ai-native/src/shared.rs:64-72]().

### Read, Update, and Replace Mechanics
* `SharedStore::load()` reads the file, falling back to an empty `StoreFile` if the file is absent [crates/ai-native/src/shared.rs:96-101]().
* `SharedStore::load_existing()` returns `None` if the file does not exist [crates/ai-native/src/shared.rs:103-107]().
* `SharedStore::update()` executes a read-modify-write cycle under an exclusive file lock (`fsutil::with_lock`) [crates/ai-native/src/shared.rs:109-122, 144-146](). It validates the modified store before committing [crates/ai-native/src/shared.rs:170]().
* `SharedStore::replace()` overwrites the store completely while retaining unknown top-level JSON fields and backing up corrupted files to `<path>.corrupt` [crates/ai-native/src/shared.rs:125-142]().

```mermaid
sequenceDiagram
    participant Caller as "ToolDesk / Client"
    participant Store as "SharedStore"
    participant Lock as "fsutil::with_lock"
    participant Disk as "connections.json"

    Caller->>Store: update(closure)
    Store->>Lock: with_lock(&path, ...)
    Lock->>Disk: Acquire exclusive lock
    Store->>Disk: read_raw() (size-capped)
    Note over Store: Parse StoreFile & preserve unknown top-level keys
    Store->>Store: Execute closure(store)
    Store->>Store: store.validate()
    alt Validation Succeeds
        Store->>Disk: Atomic write (serialize & rename)
        Disk-->>Store: Commit OK
        Store-->>Lock: Release lock
        Lock-->>Caller: Ok(Result)
    else Validation Fails
        Store->>Lock: Release lock
        Lock-->>Caller: Err(SharedError)
    end
```
Sources: `crates/ai-native/src/shared.rs`, `crates/ai-native/src/fsutil.rs`

---

## Catalog and History Support (`catalog_file.rs`)
Model presets and recommendations depend on `CatalogFile`, which overlays dynamic user updates on top of the built-in catalog [crates/ai-native/src/catalog_file.rs:1-25]().

### Catalog Loading and Fallbacks
`CatalogFile::load_over()` implements a defensive loading strategy [crates/ai-native/src/catalog_file.rs:48-81]():
1. Reads the file with a strict size cap (`MAX_CATALOG_BYTES`) via `fsutil::read_capped` [crates/ai-native/src/catalog_file.rs:60]().
2. Falls back to the built-in catalog if the file is missing [crates/ai-native/src/catalog_file.rs:61-66]().
3. Intercepts oversized, damaged, or unparseable files, returning the built-in catalog alongside a user-facing string description of the problem (`CatalogLoad::problem`) [crates/ai-native/src/catalog_file.rs:68-80]().

Sources: `crates/ai-native/src/catalog_file.rs`

---

## Concurrency and Integrity Tests
Verification suites in `crates/ai-native/tests/shared_store.rs` establish concurrency safety, corruption recovery, and schema protection invariants.

### Key Test Scenarios
* **Concurrent Writers**: Multiple threads execute `SharedStore::update` simultaneously against a single file path; all mutations land correctly without data loss (`concurrent_writers_all_land`) [crates/ai-native/tests/shared_store.rs:51-67]().
* **Schema Refusal**: Files declaring a future `schema_version` (e.g., version 99) trigger a `StoreError::TooNew` error on read and refuse write operations (`newer_schema_is_refused_for_reads_and_never_overwritten`) [crates/ai-native/tests/shared_store.rs:70-83]().
* **Unknown Field Retention**: Unrecognized top-level JSON attributes added by newer launcher versions survive app rewrites (`unknown_top_level_fields_survive_a_rewrite`) [crates/ai-native/tests/shared_store.rs:86-100]().
* **Transactional Rollback on Invalid Changes**: Changes failing validation (such as duplicate connections) abort before writing to disk, leaving the existing file untouched (`an_invalid_change_writes_nothing`) [crates/ai-native/tests/shared_store.rs:103-114]().

Sources: `crates/ai-native/tests/shared_store.rs`

---

# Page: Secret Stores and Consent Ledger

# Secret Stores and Consent Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-egui/src/consent.rs](crates/ai-egui/src/consent.rs)
- [crates/ai-egui/src/progress.rs](crates/ai-egui/src/progress.rs)
- [crates/ai-egui/src/status.rs](crates/ai-egui/src/status.rs)
- [crates/ai-egui/src/text.rs](crates/ai-egui/src/text.rs)
- [crates/ai-egui/tests/widgets.rs](crates/ai-egui/tests/widgets.rs)
- [crates/ai-native/src/consent_file.rs](crates/ai-native/src/consent_file.rs)
- [crates/ai-native/src/secrets/env.rs](crates/ai-native/src/secrets/env.rs)

</details>



## Purpose and Scope
This page details the implementation of native secret stores (`SecretStore`, `EnvStore`) and the consent ledger storage mechanism (`ConsentFile`, `ConsentLedger`) within `craft-ai-native` and related egui workflow crates. It covers disk persistence rules, fail-closed security properties, app-specific file naming conventions, secret variable resolution, and user-facing consent disclosures.

---

## 1. Consent Ledger File Format and Storage

Each application manages its own consent ledger on disk to track explicit user permissions for sending payloads to remote destinations. Consent records are stored under the AI directory at `consent/<app>.json` [crates/ai-native/src/consent_file.rs:3-6]. 

The persistence layer is implemented in `ConsentFile` [crates/ai-native/src/consent_file.rs:20-24]. To guarantee security against disk corruption or tampering, the system **fails closed**:
- A missing consent file evaluates to an empty ledger (no prior agreements) [crates/ai-native/src/consent_file.rs:7-9, 44-45].
- A damaged or oversized file (exceeding `MAX_BYTES` of `256 * 1024` bytes) returns an `AiError` on `load()` [crates/ai-native/src/consent_file.rs:7-9, 17-18, 41-49].
- `load_or_empty()` swallows parsing errors, forcing the application to re-prompt the user rather than bypassing consent checks [crates/ai-native/src/consent_file.rs:7-9, 53-55].

```mermaid
graph TD
    Start["ConsentFile::load()"] --> Read["fsutil::read_capped()"]
    Read --> CheckBytes{"Bytes Exist?"}
    CheckBytes -->|No| Empty["Return Default ConsentLedger"]
    CheckBytes -->|Yes| Parse["serde_json::from_slice()"]
    Parse -->|Success| ReturnLedger["Return ConsentLedger"]
    Parse -->|Failure/Damage| FailClosed["Return AiError (Fail Closed)"]
    
    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    classDef codeclass font-family:monospace;
    class Start,Read,Parse,ReturnLedger,FailClosed codeclass
```
*Figure 1: Fail-closed loading flow in `ConsentFile` [crates/ai-native/src/consent_file.rs:40-55]()*

App IDs may contain arbitrary path characters (such as `/`, `.`, or `:`). To prevent path traversal vulnerabilities while maintaining uniqueness, `file_name()` sanitizes the string and appends an FNV-1a hash (`0x811c_9dc5`) [crates/ai-native/src/consent_file.rs:69-89]:

```rust
fn file_name(app: &AppId) -> String { ... }
```

Sources: `[crates/ai-native/src/consent_file.rs:1-89]()`

---

## 2. Secret Store Implementations

The `SecretStore` trait abstracts underlying credential storage backends. The `EnvStore` implementation provides read-only secret resolution for headless runs, CI environments, and containerized deployments [crates/ai-native/src/secrets/env.rs:1-10].

`EnvStore` maps a `SecretRef` to an environment variable prefixed with `CRAFT_AI_SECRET_` [crates/ai-native/src/secrets/env.rs:15-16]:
- Punctuation and non-alphanumeric characters in `SecretRef` strings are converted to underscores (`_`) and upper-cased [crates/ai-native/src/secrets/env.rs:39-52].
- For example, `conn_01/key.v2` maps to `CRAFT_AI_SECRET_CONN_01_KEY_V2` [crates/ai-native/src/secrets/env.rs:97-102].
- Because `EnvStore` is designed for fallback and headless execution, mutation methods (`set` and `delete`) return `ErrorKind::Unsupported` [crates/ai-native/src/secrets/env.rs:78-84].

```mermaid
graph TD
    SecretRefInput["SecretRef: conn_01/key.v2"] --> VarName["EnvStore::var_name()"]
    VarName --> UpperCase["Uppercase & Replace Non-Alphanumeric with _"]
    UpperCase --> EnvVar["CRAFT_AI_SECRET_CONN_01_KEY_V2"]
    EnvVar --> Lookup["EnvStore::get() Lookup Function"]
    Lookup --> Result["Option<SecretString>"]

    subEntities["Code Entities"]
    style subEntities fill:none,stroke:none
    classDef codeclass font-family:monospace;
    class SecretRefInput,VarName,EnvStoreGet,Result codeclass
```
*Figure 2: Environment secret resolution pipeline in `EnvStore` [crates/ai-native/src/secrets/env.rs:39-76]()*

Sources: `[crates/ai-native/src/secrets/env.rs:1-85]()`

---

## 3. Data Flow: Consent Prompt to Ledger and Secret Retrieval

When an application invokes an AI operation, the request passes through user consent and credential retrieval boundaries before dispatching to adapters.

| Component | Role / Responsibility | Code File |
| :--- | :--- | :--- |
| `ConsentFile` | Reads, writes, and validates app-specific consent ledgers atomically on disk. | `[crates/ai-native/src/consent_file.rs:20-63]()` |
| `EnvStore` | Resolves `SecretRef` keys to environment variables for headless environments. | `[crates/ai-native/src/secrets/env.rs:21-85]()` |
| `consent_prompt` | Renders disclosure metadata (`Disclosure`, payload sizes, localities) in egui. | `[crates/ai-egui/src/consent.rs:25-53]()` |
| `text` helpers | Generates plain-language strings summarizing outbound data without leaking credentials. | `[crates/ai-egui/src/text.rs:1-61]()` |

Sources: `[crates/ai-native/src/consent_file.rs:20-63](), [crates/ai-native/src/secrets/env.rs:21-85](), [crates/ai-egui/src/consent.rs:25-53](), [crates/ai-egui/src/text.rs:1-61]()`

---

# Page: Media Persistence (craft-ai-media)

# Media Persistence (craft-ai-media)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/ai-artcraft/Cargo.toml](crates/ai-artcraft/Cargo.toml)
- [crates/ai-media/Cargo.toml](crates/ai-media/Cargo.toml)
- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-openai/Cargo.toml](crates/ai-openai/Cargo.toml)

</details>



The `craft-ai-media` crate provides durable local copies of media items (images, videos, and audio) that hosted AI providers return as short-lived, ephemeral URLs [crates/ai-media/src/lib.rs:1-7](). Because hosted provider links expire and often embed sensitive signed tokens, the application needs a secure, native-only mechanism to download, inspect, sanitize, and store these assets locally [crates/ai-media/src/lib.rs:1-15, crates/ai-media/Cargo.toml:3](). 

The crate is structured around two main sub-systems: wrapping providers and intercepting poll outcomes via `PersistingProvider` and `MediaStore` [crates/ai-media/src/lib.rs:37-88](), and enforcing strict security boundaries, network safety rules, and bounded retry logic via `url_rules.rs` and the `MediaStore` fetch loop [crates/ai-media/src/store.rs:116-157, crates/ai-media/src/url_rules.rs:20-119]().

```mermaid
graph TD
    User["Application Code"] -->|Calls Poll| PP["PersistingProvider\ncrates/ai-media/src/lib.rs"]
    PP -->|Delegates Poll| IP["Inner Provider\ncraft_ai_core::Provider"]
    PP -->|Checks Remote Handle| MS["MediaStore\ncrates/ai-media/src/store.rs"]
    MS -->|Validates URL & Rules| UR["url_rules\ncrates/ai-media/src/url_rules.rs"]
    MS -->|Sniffs & Bounded Write| Disk["App-Owned Media Directory"]
```
Sources: [crates/ai-media/src/lib.rs:37-88](), [crates/ai-media/src/store.rs:1-157](), [crates/ai-media/src/url_rules.rs:20-119]()

---

## 8.1. PersistingProvider and MediaStore

`PersistingProvider` wraps any implementation of the `craft_ai_core::Provider` trait [crates/ai-media/src/lib.rs:37-47](). During job polling (`Provider::poll`), it inspects output events for remote HTTP or HTTPS payloads [crates/ai-media/src/lib.rs:66-78](). When a remote link is detected, it invokes `MediaStore::save` to download the file into an application-owned absolute directory [crates/ai-media/src/lib.rs:79-84, crates/ai-media/src/store.rs:27-31](). 

If a download fails due to network issues, expired tokens, or invalid formats, the job is not failed—the provider has already completed the paid generation work [crates/ai-media/src/lib.rs:8-11](). Instead, the original link remains, and an `Event::Notice` is appended to the job snapshot to inform the application without leaking signed tokens [crates/ai-media/src/lib.rs:8-11, 81-86](). 

For full details on wrapping providers, content sniffing, temporary files, and atomic file replacement strategies, see [PersistingProvider and MediaStore](#8.1).

```mermaid
graph TD
    Poll["Provider::poll\ncrates/ai-media/src/lib.rs"] --> Check{"Is Remote Handle?"}
    Check -->|Yes| Save["MediaStore::save\ncrates/ai-media/src/store.rs"]
    Check -->|No| Pass["Pass Through Unchanged"]
    Save --> Success{Download OK?}
    Success -->|Yes| FileHandle["Replace with file: Handle"]
    Success -->|No| Notice["Append Event::Notice"]
```
Sources: [crates/ai-media/src/lib.rs:37-93](), [crates/ai-media/src/store.rs:116-137]()

Sources: [crates/ai-media/src/lib.rs:1-93](), [crates/ai-media/src/store.rs:1-157]()

---

## 8.2. URL Rules, SSRF Defence and Retries

To prevent Server-Side Request Forgery (SSRF) and security leaks, every fetched URL and redirect target passes through strict validation checks defined in `url_rules.rs` [crates/ai-media/src/url_rules.rs:1-12](). These checks refuse credentials in URLs, block private, link-local, or internal IP ranges (IPv4 and IPv6), and ensure that redirects never downgrade from HTTPS to plain HTTP (unless loopback exceptions are explicitly enabled for local development or testing) [crates/ai-media/src/url_rules.rs:20-96]().

Additionally, `MediaStore` incorporates a robust retry budget and backoff algorithm [crates/ai-media/src/store.rs:116-137](). Temporary failures (such as connection cuts or server overload errors like 408, 429, or 503) trigger exponential backoff up to configured limits, while permanent failures or budget expirations abort immediately [crates/ai-media/src/store.rs:12-17, 116-137]().

For detailed coverage of address refusal rules, redirect downgrade verification, loopback permissions, and retry budgeting, see [URL Rules, SSRF Defence and Retries](#8.2).

```mermaid
graph TD
    Fetch["Fetch URL\ncrates/ai-media/src/store.rs"] --> Rules["url_rules::check_resolved\ncrates/ai-media/src/url_rules.rs"]
    Rules --> Validate{"Safe & Public IP?"}
    Validate -->|No| Refuse["Return AiError::Provider"]
    Validate -->|Yes| Execute["Execute HTTP Request via ureq"]
    Execute --> Redirect{Redirect Found?}
    Redirect -->|Yes| Target["url_rules::redirect_target"]
    Target --> Rules
    Redirect -->|No| Complete["Download & Sniff Content"]
```
Sources: [crates/ai-media/src/store.rs:116-157](), [crates/ai-media/src/url_rules.rs:20-96]()

Sources: [crates/ai-media/src/store.rs:1-157](), [crates/ai-media/src/url_rules.rs:1-182]()

---

# Page: PersistingProvider and MediaStore

# PersistingProvider and MediaStore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-media/tests/persist.rs](crates/ai-media/tests/persist.rs)
- [crates/ai-media/tests/retry.rs](crates/ai-media/tests/retry.rs)

</details>



## Purpose and Scope

Hosted image, video, and audio AI providers typically return finished job outputs as signed, short-lived HTTP(S) links pointing to external delivery servers. These links expire rapidly and often embed sensitive tokens. The `craft-ai-media` crate provides durable local caching of these media links by wrapping any `craft_ai_core::Provider` with `PersistingProvider` and managing secure downloads via `MediaStore`.

Sources: `[crates/ai-media/src/lib.rs:1-15](), [crates/ai-media/src/store.rs:1-18]()`

---

## PersistingProvider and Job Polling Interception

`PersistingProvider` wraps an inner provider (`Arc<dyn Provider>`) and an instance of `MediaStore` (`Arc<MediaStore>`) [crates/ai-media/src/lib.rs:37-47](). It passes most provider methods (`models`, `estimate`, `submit`, `cancel`) straight through to the underlying provider implementation [crates/ai-media/src/lib.rs:49-93](). 

The core interception logic occurs inside the `poll` method [crates/ai-media/src/lib.rs:66-88](). When a job snapshot is retrieved, `PersistingProvider` inspects the event stream for `Event::Output` variants containing remote `Payload::Handle` URIs.

```mermaid
graph TD
    A["JobPollRequest"] --> B["PersistingProvider::poll"]
    B --> C["inner::poll"]
    C --> D["JobSnapshot"]
    D --> E["ExtractEventOutput"]
    E --> F["MediaStore::is_remote"]
    F -->|True| G["MediaStore::save"]
    G -->|Success| H["ReplacePayloadHandle"]
    G -->|Failure| I["PushEventNotice"]
    F -->|False| J["PassThroughPayload"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for polling interception.*

Sources: `[crates/ai-media/src/lib.rs:31-93]()`

---

## MediaStore and Download Pipeline

`MediaStore` downloads remote media links synchronously inside the worker thread during job polling [crates/ai-media/src/lib.rs:14](). It is configured via `MediaStoreConfig`, which specifies the target absolute directory, size limits (`max_bytes`), timeouts, redirect limits, and retry policies [crates/ai-media/src/store.rs:27-63]().

The download procedure follows strict security and durability invariants:
1. **Credential Striping**: Requests carry no authorization headers, cookies, or provider keys [crates/ai-media/src/store.rs:4-5]().
2. **Redirect Validation**: Redirects are followed manually (`max_redirects`), with each hop passing through URL verification rules without downgrading from `https` [crates/ai-media/src/store.rs:6-7]() (`[crates/ai-media/src/url_rules.rs:88-96]()`).
3. **Atomic File Writes**: Responses are written to temporary files within the target directory. Failures leave no partial files behind [crates/ai-media/src/store.rs:8-9]().
4. **Content Sniffing**: Media types are identified via their magic bytes (`crate::sniff`) rather than trusting the server's `Content-Type` header [crates/ai-media/src/store.rs:8-11]().

Sources: `[crates/ai-media/src/store.rs:1-105]()`

---

## Security, Credentials and SSRF Defenses (URL Rules)

To prevent Server-Side Request Forgery (SSRF) and credential leaks when fetching untrusted provider links, `craft-ai-media` evaluates every destination URL through `url_rules` [crates/ai-media/src/url_rules.rs:1-11]() before initiating HTTP connections.

```mermaid
graph TD
    A["RemoteUrlInput"] --> B["url_rules::check"]
    B --> C["ValidateSchemeAndUserInfo"]
    C --> D["url_rules::is_loopback"]
    D -->|Not Loopback| E["CheckInternalIpv4AndIpv6"]
    E --> F["url_rules::check_resolved"]
    F --> G["SocketAddressLookup"]
    G --> H["RefusePrivateOrLocalIps"]
    H --> I["SafeHttpConnection"]
```
*Figure 2: Security validation pipeline mapping validation steps to `url_rules` functions.*

`url_rules::check()` ensures that:
- The URL scheme is `https` (or `http` only if loopback connections are explicitly permitted) [crates/ai-media/src/url_rules.rs:26-31]().
- No username or password credentials are embedded in the URI [crates/ai-media/src/url_rules.rs:22-24]().
- The target host does not resolve to private, link-local, loopback, or unspecified network ranges (`internal_v4`, `internal_v6`, `private_name`) [crates/ai-media/src/url_rules.rs:39-51]().

Sources: `[crates/ai-media/src/url_rules.rs:1-135]()`

---

## Retries, Backoff and Retry Budget

`MediaStore::save()` incorporates a robust retry mechanism for handling transient network failures or busy media servers without locking workers indefinitely [crates/ai-media/src/store.rs:116-137]().

```rust
// Conceptual structure of the retry loop in MediaStore::save
```

- **Retryable Errors**: Only transient errors such as network disconnects, timeouts, or HTTP status codes `408`, `429`, `500`, `502`, `503`, and `504` trigger retries [crates/ai-media/src/store.rs:12-14](). Permanent errors (such as `401`, `403`, `404`, `410`, or invalid media types) fail immediately without retrying [crates/ai-media/tests/retry.rs:114-148]().
- **Exponential Backoff**: Pause durations double with each failed attempt (`retry_delay * 1^(attempt - 1)`), respecting any `Retry-After` header if provided, up to the configured `retry_budget` [crates/ai-media/src/store.rs:127-133]().

Sources: `[crates/ai-media/src/store.rs:116-137](), [crates/ai-media/tests/retry.rs:1-188]()`

---

# Page: URL Rules, SSRF Defence and Retries

# URL Rules, SSRF Defence and Retries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/tests/media.rs](crates/ai-client/tests/media.rs)
- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-media/tests/persist.rs](crates/ai-media/tests/persist.rs)
- [crates/ai-media/tests/retry.rs](crates/ai-media/tests/retry.rs)

</details>



This page covers the implementation details of URL validation, Server-Side Request Forgery (SSRF) defence, redirect policies, HTTP agent isolation, and retry/backoff mechanisms located in the `ai-media` crate (`crates/ai-media/src/url_rules.rs` and `crates/ai-media/src/store.rs`).

---

## 1. URL Rules and SSRF Defence (`url_rules.rs`)

When hosted AI providers return ephemeral media links, these links are treated as untrusted input. The `url_rules` module inspects each URL before any network connection is established, ensuring protection against local resource access and private network probing.

### Validation Pipeline
The validation entry points are `url_rules::check` and `url_rules::check_resolved`:
- `url_rules::check` inspects the URL scheme, credentials, and host [crates/ai-media/src/url_rules.rs:21-52](). Plain `http` is rejected unless `allow_loopback` is enabled and the target is recognized as a loopback host [crates/ai-media/src/url_rules.rs:26-31](). URLs containing embedded user info or passwords are unconditionally refused [crates/ai-media/src/url_rules.rs:22-24]().
- `url_rules::check_resolved` extends `check` by performing a DNS lookup via `ToSocketAddrs` to verify that domain names do not resolve to private or loopback IP addresses, mitigating common DNS rebinding vectors [crates/ai-media/src/url_rules.rs:60-77]().

### Address Classification
Private and internal IP ranges are filtered through `internal_v4` and `internal_v6` helpers [crates/ai-media/src/url_rules.rs:162-182](). IPv6 addresses are inspected for embedded IPv4 formats (such as IPv4-mapped, compatible, NAT64, and 6to4 prefixes) using `embedded_v4` to prevent bypasses via IPv6 representations [crates/ai-media/src/url_rules.rs:138-160](). Additionally, internal domain name suffixes (such as `.local`, `.internal`, `.corp`, and `.home.arpa`) are intercepted by `private_name` [crates/ai-media/src/url_rules.rs:104-119]().

### Redirect Downgrade Rules
During manual redirect traversal, `url_rules::redirect_target` resolves the `Location` header against the current URL [crates/ai-media/src/url_rules.rs:88-91](). It enforces that a redirect cannot downgrade from `https` to an insecure scheme [crates/ai-media/src/url_rules.rs:92-94]().

Title: "URL Validation and SSRF Check Flow"
```mermaid
graph TD
    A["PayloadHandle"] --> B["PersistingProvider::poll"]
    B --> C["MediaStore::save"]
    C --> D["MediaStore::fetch_once"]
    D --> E["url_rules::check"]
    E --> F["url_rules::check_resolved"]
    F --> G{"Is Domain?"}
    G -- Yes --> H["std::net::ToSocketAddrs"]
    H --> I{"Resolved IP Internal?"}
    I -- Yes --> J["AiError::Provider (Refused)"]
    I -- No --> K["Proceed to HTTP Get"]
    G -- No --> K
```
Sources: [crates/ai-media/src/url_rules.rs:1-182](), [crates/ai-media/src/lib.rs:66-88](), [crates/ai-media/src/store.rs:139-157]()

---

## 2. Media Download Execution and HTTP Agent (`store.rs`)

The `MediaStore` struct coordinates secure downloading, temporary file generation, and atomic persistence of hosted media links into an app-owned directory [crates/ai-media/src/store.rs:65-105]().

### Credential and Proxy Isolation
Invariants enforced by `MediaStore` state that no authorization headers, cookies, or provider keys are transmitted with media download requests [crates/ai-media/src/store.rs:3-5](). 
- The underlying `ureq::Agent` is constructed with centralized TLS configuration from `craft_ai_http::tls_config()` [crates/ai-media/src/store.rs:95]().
- Redirects are disabled at the agent level (`max_redirects(0)`) so that every redirect hop is explicitly caught, validated against `url_rules`, and handled step-by-step [crates/ai-media/src/store.rs:98-99]() [crates/ai-media/src/store.rs:143-146]().
- Loopback requests bypass the environment proxy via `craft_ai_http::loopback_proxy()`, whereas hosted links use `craft_ai_http::hosted_proxy()` [crates/ai-media/src/store.rs:96]().

### Pipeline Integration
`PersistingProvider` wraps any standard `Provider` implementation [crates/ai-media/src/lib.rs:38-47](). During `poll`, it intercepts any `Event::Output` carrying an `http` or `https` payload handle [crates/ai-media/src/lib.rs:66-78](). It delegates retrieval to `MediaStore::save` [crates/ai-media/src/lib.rs:79](). If the download fails due to expiration, size limits, or network errors, the original link is preserved and an `Event::Notice` is added to the snapshot rather than failing the job [crates/ai-media/src/lib.rs:8-11]().

Sources: [crates/ai-media/src/store.rs:1-157](), [crates/ai-media/src/lib.rs:1-93]()

---

## 3. Retry Budgets, Backoff and Error Recovery (`store.rs`)

To handle transient network conditions or busy media delivery servers, `MediaStore` incorporates a robust retry budget and exponential backoff strategy [crates/ai-media/src/store.rs:12-17]().

### Retry Logic and Error Filtering
Within `MediaStore::save`, execution loops up to `max_attempts` (clamped between 1 and 5) [crates/ai-media/src/store.rs:90] [crates/ai-media/src/store.rs:116-137](). 
- Failures are inspected via `error.is_retryable()` [crates/ai-media/src/store.rs:124]().
- Non-retryable conditions—such as explicit authorization failures (401/403), permanent removals (404/410), oversized files, or refused addresses—fail immediately without retries [crates/ai-media/src/store.rs:13-14]() [crates/ai-media/tests/retry.rs:114-148]().
- Retryable failures include connection drops, timeouts, and status codes such as 408, 429, 500, 502, 503, and 504 [crates/ai-media/src/store.rs:13]().

### Backoff and Budget Enforcement
When a retryable error occurs:
1. The backoff delay is calculated using exponential scaling: `self.config.retry_delay.saturating_mul(1 << (attempt - 1))` [crates/ai-media/src/store.rs:127]().
2. If the server provides a `Retry-After` header, the wait duration is set to the maximum of the calculated exponential backoff and the requested seconds [crates/ai-media/src/store.rs:128-130]().
3. Total elapsed time plus the pending wait duration is checked against `retry_budget` [crates/ai-media/src/store.rs:131](). If the pause would exceed the budget, the store halts retries and returns the error rather than locking worker threads [crates/ai-media/src/store.rs:15-17] [crates/ai-media/src/store.rs:131-133]().

Title: "MediaStore Retry and Backoff Evaluation Loop"
```mermaid
graph TD
    A["MediaStore::save"] --> B["MediaStore::fetch_once"]
    B --> C{"Fetch Result"}
    C -- Success --> D["Return file: PayloadHandle"]
    C -- Error --> E{"Error Retryable & attempts < max?"}
    E -- No --> F["Return AiError"]
    E -- Yes --> G["Compute Exponential Backoff & Retry-After"]
    G --> H{"Elapsed + Wait > retry_budget?"}
    H -- Yes --> F
    H -- No --> I["std::thread::sleep(wait)"]
    I --> B
```
Sources: [crates/ai-media/src/store.rs:116-137](), [crates/ai-media/tests/retry.rs:1-188]()

---

# Page: egui Widget Library

# egui Widget Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfy-env/Cargo.toml](crates/ai-comfy-env/Cargo.toml)
- [crates/ai-comfy-env/src/portable.rs](crates/ai-comfy-env/src/portable.rs)
- [crates/ai-comfy-env/tests/portable.rs](crates/ai-comfy-env/tests/portable.rs)
- [crates/ai-egui/Cargo.toml](crates/ai-egui/Cargo.toml)
- [crates/ai-egui/examples/picker_demo.rs](crates/ai-egui/examples/picker_demo.rs)
- [crates/ai-egui/src/lib.rs](crates/ai-egui/src/lib.rs)
- [crates/ai-egui/src/popup.rs](crates/ai-egui/src/popup.rs)
- [crates/ai-egui/tests/popup_view.rs](crates/ai-egui/tests/popup_view.rs)

</details>



The `craft-ai-egui` crate provides a unified suite of shared `egui` widgets for Craft AI applications, ensuring that user experiences remain consistent across the application suite [crates/ai-egui/src/lib.rs:1-16](). These widgets handle rendering and report user intent, while the host application executes actions through `AiClient` [crates/ai-egui/src/lib.rs:14-14](). All user-facing strings are centralized in plain text functions (`text` and `history_text` modules) to support alternative UI implementations [crates/ai-egui/src/lib.rs:15-16](). Visual styling inherits entirely from the active `egui` theme without hard-coded color values [crates/ai-egui/src/lib.rs:16-16]().

### Diagram: Widget Interaction & Action Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks Setup, Choose Model, or Cancel"]
    end
    subgraph "Code Entity Space"
        Widgets["missing_model_popup / model_picker / job_progress"]
        ActionEnums["PopupAction / PickerAction / ProgressAction"]
        ClientLayer["AiClient / ToolDesk"]
    end
    UserAction --> Widgets
    Widgets --> ActionEnums
    ActionEnums --> ClientLayer
```
Sources: `[crates/ai-egui/src/lib.rs:38-54](), [crates/ai-egui/src/popup.rs:21-34]()`

## Core Widget Architecture

The library exposes status indicators, consent dialogs, execution progress bars, connection configuration panels, and history logs [crates/ai-egui/src/lib.rs:6-13](). These components interact with core domain models provided by `craft-ai-core` and client orchestration layers in `craft-ai-client` [crates/ai-egui/Cargo.toml:11-13]().

### Diagram: Crate Dependency and Widget Hierarchy

```mermaid
graph TD
    HostApp["Host egui Application"] --> AiEgui["craft-ai-egui"]
    AiEgui --> AiClient["craft-ai-client"]
    AiEgui --> AiFeatures["craft-ai-features"]
    AiClient --> AiCore["craft-ai-core"]
    AiFeatures --> AiCore
```
Sources: `[crates/ai-egui/Cargo.toml:11-26]()`

Sources: `[crates/ai-egui/src/lib.rs:1-16](), [crates/ai-egui/Cargo.toml:11-26]()`

## Child Pages and Specialized Topics

This page serves as a high-level overview. For deep technical specifications and usage patterns, refer to the following child pages:

- **Model Picker and Missing-Model Popup** (#9.1) — Covers `picker.rs` and `popup.rs` widgets, `GroupState`, `SetupLink`, `PickerAction`/`PopupAction`, and the `picker_demo` runnable example [crates/ai-egui/src/lib.rs:32-33,45-52]().
- **Connection Panel, Forms and Status Widgets** (#9.2) — Covers `ConnectionPanel`/`PanelEvent`, `connection_form`, `ai_status`, `job_progress`, `consent_prompt`, `history_view`, and shared text helper modules [crates/ai-egui/src/lib.rs:27-31,34-36,38-44,53-54]().

Sources: `[crates/ai-egui/src/lib.rs:27-54]()`

---

# Page: Model Picker and Missing-Model Popup

# Model Picker and Missing-Model Popup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-client/src/picker.rs](crates/ai-client/src/picker.rs)
- [crates/ai-client/src/popup.rs](crates/ai-client/src/popup.rs)
- [crates/ai-client/tests/popup.rs](crates/ai-client/tests/popup.rs)
- [crates/ai-egui/examples/picker_demo.rs](crates/ai-egui/examples/picker_demo.rs)
- [crates/ai-egui/src/lib.rs](crates/ai-egui/src/lib.rs)
- [crates/ai-egui/src/picker.rs](crates/ai-egui/src/picker.rs)
- [crates/ai-egui/tests/picker_view.rs](crates/ai-egui/tests/picker_view.rs)
- [crates/ai-egui/tests/popup_view.rs](crates/ai-egui/tests/popup_view.rs)

</details>



This page details the implementation of the model picker and missing-model popup widgets within the `craft-ai-egui` crate. These widgets provide a user interface for selecting AI models for specific tools and for guiding users through the setup process when a required model is unavailable. The `picker.rs` module in `craft-ai-client` defines the data structures that back these UI elements, while `picker.rs` and `popup.rs` in `craft-ai-egui` implement the actual egui widgets.

## Model Picker Data Model (`craft-ai-client/src/picker.rs`)

The `craft-ai-client/src/picker.rs` module defines the data structures that represent the state and options presented in the model picker UI. This separation ensures that the UI is driven by a clear, application-agnostic data model.

### Key Data Structures

*   **`GroupState`**: An enum indicating the readiness of a provider group [crates/ai-client/src/picker.rs:19-31](). It can be `Ready`, `NeedsAdapter`, `NeedsKey`, `SwitchedOff`, or `NotSetUp`. This state determines how the provider is displayed in the UI (e.g., greyed out) and what setup actions are available.
*   **`SetupLink`**: An enum describing how to resolve a provider's `GroupState` [crates/ai-client/src/picker.rs:34-39](). It can be `New` for setting up a new provider (e.g., installing a local model) or `Fix` for addressing issues with an existing connection (e.g., adding a missing API key).
*   **`PickerModel`**: Represents a single AI model within a provider group [crates/ai-client/src/picker.rs:43-52](). It includes the `ConnectionId`, `ModelId`, a `label`, a `description`, and a `selected` flag to indicate if it's the currently chosen model.
*   **`PickerGroup`**: Represents a group of models offered by a specific provider [crates/ai-client/src/picker.rs:55-69](). It contains a `title`, `locality`, its `GroupState`, a `note` explaining its state, a list of `PickerModel`s, a `suggested` flag, an optional `SetupLink`, and `size_bytes` for models requiring download.
*   **`PickerPreset`**: Represents a recommended model for a tool, often based on pricing or other criteria [crates/ai-client/src/picker.rs:73-79](). It includes the `Pick` (the chosen model and connection), a `reason` for its recommendation, and the `PickerModel` itself.
*   **`CurrentChoice`**: Describes the model currently selected for a tool, including any `problem` if it's no longer functional [crates/ai-client/src/picker.rs:82-89]().
*   **`PickerView`**: The top-level data structure for the model picker, encapsulating all information needed to render the UI for a specific tool [crates/ai-client/src/picker.rs:92-101](). It includes the `RoleId` of the tool, its `title`, the `current` choice, a list of `presets`, and the `groups` of available models.

### `AiClient::picker` Function

The `AiClient::picker` method is responsible for constructing a `PickerView` for a given `Role` [crates/ai-client/src/picker.rs:103-133](). It queries the `SharedStore` for connections and bindings, determines the `GroupState` for each provider, and populates the `PickerGroup`s and `PickerModel`s. It also identifies the `current` choice and any `problem` with it. The `presets_for` helper method [crates/ai-client/src/picker.rs:136-162]() filters and formats recommended models.

```mermaid
graph TD
    subgraph "craft-ai-client"
        A[AiClient::picker(role, options)] --> B{Load SharedStore};
        B --> C{Check tool validity};
        C --> D[Get current binding for role];
        D --> E[Call picker_groups::connection_groups];
        E --> F[Call picker_groups::unset_groups];
        F --> G{Sort groups by GroupState};
        G --> H[Determine CurrentChoice status];
        H --> I[Call AiClient::presets_for];
        I --> J[Return PickerView];
    end

    subgraph "Data Structures"
        K[PickerView]
        L[PickerPreset]
        M[PickerGroup]
        N[PickerModel]
        O[GroupState]
        P[SetupLink]
        Q[CurrentChoice]
    end

    J --> K;
    K --> L;
    K --> M;
    M --> N;
    M --> O;
    M --> P;
    K --> Q;
```
**Diagram 1: `AiClient::picker` Data Flow**

Sources:
* [crates/ai-client/src/picker.rs:19-31]()
* [crates/ai-client/src/picker.rs:34-39]()
* [crates/ai-client/src/picker.rs:43-52]()
* [crates/ai-client/src/picker.rs:55-69]()
* [crates/ai-client/src/picker.rs:73-79]()
* [crates/ai-client/src/picker.rs:82-89]()
* [crates/ai-client/src/picker.rs:92-101]()
* [crates/ai-client/src/picker.rs:103-133]()
* [crates/ai-client/src/picker.rs:136-162]()

## Model Picker Widget (`craft-ai-egui/src/picker.rs`)

The `craft-ai-egui/src/picker.rs` module implements the egui widget for the model picker. It takes a `PickerView` as input and renders the UI, allowing users to select models or initiate setup actions.

### `PickerAction` Enum

The `PickerAction` enum defines the possible actions a user can take within the model picker widget [crates/ai-egui/src/picker.rs:40-49]():
*   `Choose { connection: ConnectionId, model: ModelId }`: Indicates that the user has selected a specific model.
*   `SetUp(SetupLink)`: Indicates that the user wants to initiate a setup process, either for a new provider or to fix an existing connection.

### `model_picker` Function

The `model_picker` function is the main entry point for rendering the model picker UI [crates/ai-egui/src/picker.rs:51-70](). It displays a heading, the tool's title, and any problem with the current choice. It then calls `provider_list` to render the actual list of providers and models.

### `provider_list` Function

This function renders the scrollable list of `PickerPreset`s and `PickerGroup`s [crates/ai-egui/src/picker.rs:73-100]().
*   If `view.presets` is not empty, it displays a "Suggested" heading and iterates through `preset_ui` for each preset.
*   It then displays an "All models" heading and iterates through `group_ui` for each provider group.
*   If `view.groups` is empty, it displays a "Nothing here can do this tool yet." message [crates/ai-egui/src/picker.rs:75]().

### `group_ui` and `model_row` Functions

*   `group_ui` renders a single `PickerGroup` [crates/ai-egui/src/picker.rs:122-162](). It displays the group's title, locality, suggestion status, download size (if applicable), and a setup button if `group.setup` is present. Models within a group are rendered using `model_row`. If a group is not `Ready`, its models are displayed but cannot be selected.
*   `model_row` renders a single `PickerModel` [crates/ai-egui/src/picker.rs:165-197](). It displays the model's label and description. If the model is `selected`, it appends "(in use)" to the label. Clicking a model row returns a `PickerAction::Choose` if the provider group is `Ready`.

```mermaid
graph TD
    subgraph "craft-ai-egui"
        A[model_picker(ui, view)] --> B[Display Heading & Tool Title];
        B --> C{Check for CurrentChoice problem};
        C --> D[Display Problem (if any)];
        D --> E[provider_list(ui, view)];
        E --> F{Check if view.groups is empty};
        F -- Yes --> G[Display "NOTHING" message];
        F -- No --> H{Check if view.presets is empty};
        H -- No --> I[Display "SUGGESTED" heading];
        I --> J[Loop preset_ui for each PickerPreset];
        J --> K[Display "ALL_MODELS" heading];
        K --> L[Loop group_ui for each PickerGroup];
        L --> M[Return PickerAction (if any)];
    end

    subgraph "Data Structures"
        N[PickerView]
        O[PickerPreset]
        P[PickerGroup]
        Q[PickerModel]
        R[PickerAction]
        S[SetupLink]
    end

    A -- Input --> N;
    J -- Input --> O;
    L -- Input --> P;
    P -- Input --> Q;
    M -- Output --> R;
    P -- Output --> S;
```
**Diagram 2: `model_picker` Widget Flow**

Sources:
* [crates/ai-egui/src/picker.rs:40-49]()
* [crates/ai-egui/src/picker.rs:51-70]()
* [crates/ai-egui/src/picker.rs:73-100]()
* [crates/ai-egui/src/picker.rs:122-162]()
* [crates/ai-egui/src/picker.rs:165-197]()

## Missing-Model Popup (`craft-ai-client/src/popup.rs` and `craft-ai-egui/src/popup.rs`)

The missing-model popup is a specialized UI that appears when a tool requires a model but none is currently selected or the selected model is unavailable. It leverages the `PickerView` data model to offer solutions.

### `MissingModel` Data Structure

The `craft-ai-client/src/popup.rs` module defines the `MissingModel` struct [crates/ai-client/src/popup.rs:15-24](). This struct holds the `RoleId` of the tool, its `title`, a `reason` why it cannot run, and a `PickerView` which presents the available models and setup options.

### `ToolDesk::missing_model`

The `ToolDesk::missing_model` method (not shown in provided code, but referenced in [crates/ai-client/tests/popup.rs:143-145]()) is responsible for generating the `MissingModel` data. It determines if a tool needs a model, why, and then constructs the `PickerView` using `AiClient::picker`.

### `PopupAction` Enum

The `craft-ai-egui/src/lib.rs` module defines the `PopupAction` enum [crates/ai-egui/src/lib.rs:49-52](), which represents user interactions with the missing-model popup:
*   `Choose { connection: ConnectionId, model: ModelId }`: User selected a model.
*   `SetUp(SetupLink)`: User clicked a setup link.
*   `NotNow`: User dismissed the popup without making a choice.
*   `InstallComfyUi(ComfyInstallBuild)`: User agreed to install ComfyUI (specific to ComfyUI integration).

### `missing_model_popup` and `missing_model_popup_with_install` Functions

The `craft-ai-egui/src/popup.rs` module (not fully shown, but referenced in [crates/ai-egui/src/lib.rs:50-52]()) provides the egui widget for the missing-model popup.
*   `missing_model_popup` renders the core popup, displaying the `MissingModel`'s title, reason, and the embedded `PickerView`. It also includes a "Not now" button.
*   `missing_model_popup_with_install` (used in [crates/ai-egui/tests/popup_view.rs:58]()) extends the basic popup to include options for installing ComfyUI if a `SetupOffer` is provided. This allows users to install necessary local infrastructure directly from the popup.

### Interaction Flow

When a tool cannot run because no model is chosen or the current choice is broken, the application calls `ToolDesk::missing_model` to get a `MissingModel` struct. If a `MissingModel` is returned, the application displays the `missing_model_popup` widget. User actions within the popup (choosing a model, clicking a setup link, or dismissing) result in a `PopupAction` being returned to the application.

*   Choosing a model (`PopupAction::Choose`) leads to `ToolDesk::choose` being called, which binds the model for all applications [crates/ai-client/tests/popup.rs:122-124]().
*   Clicking a setup link (`PopupAction::SetUp`) instructs the application to open the launcher or the add-connection panel.
*   Clicking "Not now" (`PopupAction::NotNow`) dismisses the popup, leaving the tool off [crates/ai-egui/tests/popup_view.rs:140-145]().

```mermaid
graph TD
    subgraph "Application"
        A[Tool needs model] --> B[Call ToolDesk::missing_model];
        B --> C{MissingModel returned?};
        C -- Yes --> D[Display missing_model_popup];
        C -- No --> E[Tool is ready, no popup];
    end

    subgraph "craft-ai-client"
        B --> F[ToolDesk::missing_model];
        F --> G[AiClient::picker];
        G --> H[MissingModel data];
    end

    subgraph "craft-ai-egui"
        D --> I[missing_model_popup(ui, MissingModel)];
        I --> J[Render PickerView];
        I --> K[Render "Not now" button];
        I --> L[Return PopupAction];
    end

    subgraph "Data Structures"
        H[MissingModel]
        M[PickerView]
        N[PopupAction]
        O[SetupLink]
    end

    H --> M;
    L --> N;
    N --> O;

    L -- Choose --> P[Call ToolDesk::choose];
    L -- SetUp --> Q[Open Launcher/Connection Panel];
    L -- NotNow --> R[Dismiss popup];
```
**Diagram 3: Missing-Model Popup Interaction Flow**

Sources:
* [crates/ai-client/src/popup.rs:15-24]()
* [crates/ai-client/tests/popup.rs:122-124]()
* [crates/ai-client/tests/popup.rs:143-145]()
* [crates/ai-egui/src/lib.rs:49-52]()
* [crates/ai-egui/src/lib.rs:50-52]()
* [crates/ai-egui/tests/popup_view.rs:58]()
* [crates/ai-egui/tests/popup_view.rs:140-145]()

## Example Usage (`crates/ai-egui/examples/picker_demo.rs`)

The `picker_demo.rs` example provides a standalone application to visualize and interact with the model picker and missing-model popup [crates/ai-egui/examples/picker_demo.rs:1-11](). It sets up a temporary `SharedStore` and `MemoryStore` for secrets, populates them with sample connections and models, and then uses `AiClient` to generate `PickerView` data. The egui UI then renders either the `model_picker` or `missing_model_popup` based on the application's state.

This example demonstrates:
*   How to construct sample `Connection` and `ModelInfo` objects [crates/ai-egui/examples/picker_demo.rs:26-58]().
*   How to initialize `AiClient` with a `SharedStore` and `SecretStore` [crates/ai-egui/examples/picker_demo.rs:156-161]().
*   How to refresh the `PickerView` data [crates/ai-egui/examples/picker_demo.rs:164-169]().
*   How to display the `missing_model_popup` in a window [crates/ai-egui/examples/picker_demo.rs:175-195]().
*   How to handle `PopupAction`s, such as calling `ToolDesk::choose` to bind a model [crates/ai-egui/examples/picker_demo.rs:197-199]().

Sources:
* [crates/ai-egui/examples/picker_demo.rs:1-11]()
* [crates/ai-egui/examples/picker_demo.rs:26-58]()
* [crates/ai-egui/examples/picker_demo.rs:156-161]()
* [crates/ai-egui/examples/picker_demo.rs:164-169]()
* [crates/ai-egui/examples/picker_demo.rs:175-195]()
* [crates/ai-egui/examples/picker_demo.rs:197-199]()

---

# Page: Connection Panel, Forms and Status Widgets

# Connection Panel, Forms and Status Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/ai-egui/src/consent.rs](crates/ai-egui/src/consent.rs)
- [crates/ai-egui/src/form.rs](crates/ai-egui/src/form.rs)
- [crates/ai-egui/src/panel.rs](crates/ai-egui/src/panel.rs)
- [crates/ai-egui/src/progress.rs](crates/ai-egui/src/progress.rs)
- [crates/ai-egui/src/status.rs](crates/ai-egui/src/status.rs)
- [crates/ai-egui/src/text.rs](crates/ai-egui/src/text.rs)
- [crates/ai-egui/tests/panel.rs](crates/ai-egui/tests/panel.rs)
- [crates/ai-egui/tests/widgets.rs](crates/ai-egui/tests/widgets.rs)
- [crates/ai-native/src/consent_file.rs](crates/ai-native/src/consent_file.rs)
- [crates/ai-native/src/secrets/env.rs](crates/ai-native/src/secrets/env.rs)

</details>



This page details the implementation of several `egui` widgets within the `craft-ai-egui` crate, focusing on user interaction for managing AI connections and displaying job status. These widgets include the `ConnectionPanel` for adding and editing connections, `connection_form` for the underlying UI logic, `ai_status` for displaying the status of AI roles, `job_progress` for showing job execution progress, `consent_prompt` for handling user consent, and `history_view` (not explicitly detailed in provided files but implied by the context of other widgets). It also covers shared text helpers used across these widgets.

## ConnectionPanel and PanelEvent

The `ConnectionPanel` struct [crates/ai-egui/src/panel.rs:38-45]() provides a complete UI for adding or editing AI connections. It encapsulates the `ConnectionFormState` [crates/ai-egui/src/panel.rs:41]() and integrates with `ConnectionManager` [crates/ai-egui/src/panel.rs:39]() and `TestRunner` [crates/ai-egui/src/panel.rs:40]() from `craft-ai-client` to handle connection saving and testing.

The panel's lifecycle is managed by the application that instantiates it. When an `ai_status` widget reports `StatusAction::AddConnection`, the application can create a `ConnectionPanel`. The `show` method [crates/ai-egui/src/panel.rs:63-118]() is called every frame while the panel is open.

The `PanelEvent` enum [crates/ai-egui/src/panel.rs:29-35]() communicates the outcome of user interaction with the panel:
*   `PanelEvent::Saved(ConnectionId)`: Indicates a connection was successfully saved.
*   `PanelEvent::Closed`: Indicates the panel was closed, typically by cancelling.

### Implementation Details

The `ConnectionPanel::new` function [crates/ai-egui/src/panel.rs:48-50]() creates a new panel for adding a connection, while `ConnectionPanel::with_form` [crates/ai-egui/src/panel.rs:53-60]() can be used to pre-populate the form for editing an existing connection.

The `show` method [crates/ai-egui/src/panel.rs:63-118]() orchestrates the UI logic:
1.  It polls the `TestRunner` [crates/ai-egui/src/panel.rs:64]() for test results if a test is running. If a result arrives and the endpoint hasn't changed, it updates the `form.test` state [crates/ai-egui/src/panel.rs:75-88]() and `form.draft.models` [crates/ai-egui/src/panel.rs:80]().
2.  It requests a repaint if a test is still running [crates/ai-egui/src/panel.rs:91-93]().
3.  It calls `connection_form` [crates/ai-egui/src/panel.rs:94]() to draw the actual form UI.
4.  Based on the `FormEvent` returned by `connection_form`, it performs actions:
    *   `FormEvent::Cancel`: Returns `PanelEvent::Closed` [crates/ai-egui/src/panel.rs:95]().
    *   `FormEvent::Test`: Sets `form.test` to `TestLine::Running` [crates/ai-egui/src/panel.rs:97](), clears any previous errors, stores the endpoint being tested in `self.testing` [crates/ai-egui/src/panel.rs:99](), and starts the `TestRunner` [crates/ai-egui/src/panel.rs:100-101]().
    *   `FormEvent::Save`: Calls `self.manager.save` [crates/ai-egui/src/panel.rs:104]() to persist the connection. On success, it returns `PanelEvent::Saved` [crates/ai-egui/src/panel.rs:105](). On failure, it updates `form.error` [crates/ai-egui/src/panel.rs:107-116]() to display validation or save errors.

### Connection Panel Data Flow

```mermaid
graph TD
    A[Application] -- "Instantiates ConnectionPanel" --> B(ConnectionPanel::new / with_form)
    B -- "Calls show(ui) every frame" --> C{connection_form(ui, &mut form, testing)}
    C -- "FormEvent::Cancel" --> D[PanelEvent::Closed]
    C -- "FormEvent::Test" --> E[TestRunner::start]
    E -- "Polls TestRunner" --> B
    C -- "FormEvent::Save" --> F[ConnectionManager::save]
    F -- "Ok(ConnectionId)" --> G[PanelEvent::Saved(ConnectionId)]
    F -- "Err(SaveError)" --> H[Update form.error]
    D -- "Returns PanelEvent" --> A
    G -- "Returns PanelEvent" --> A
    H -- "Returns None" --> A
```
Sources: [crates/ai-egui/src/panel.rs:38-118](), [crates/ai-egui/tests/panel.rs:24-50]()

## connection_form

The `connection_form` function [crates/ai-egui/src/form.rs:129-261]() is responsible for rendering the UI elements of the connection form. It takes a mutable `ConnectionFormState` [crates/ai-egui/src/form.rs:131]() and a `testing` boolean [crates/ai-egui/src/form.rs:132]() (to disable the "Test" button during an active test) and returns a `FormEvent` [crates/ai-egui/src/form.rs:133]() when a user action occurs.

### ConnectionFormState

The `ConnectionFormState` struct [crates/ai-egui/src/form.rs:61-66]() holds all the data and state related to the connection form:
*   `draft`: A `ConnectionDraft` [crates/ai-egui/src/form.rs:62]() which represents the connection being edited or created.
*   `error`: An `Option<DraftError>` [crates/ai-egui/src/form.rs:63]() to display validation errors.
*   `test`: A `TestLine` [crates/ai-egui/src/form.rs:64]() enum indicating the status of the connection test.
*   `preset`: An `Option<&'static str>` [crates/ai-egui/src/form.rs:65]() to track the currently selected preset.

The `ConnectionFormState::new` [crates/ai-egui/src/form.rs:70-72]() and `ConnectionFormState::edit` [crates/ai-egui/src/form.rs:89-97]() methods initialize the state for adding a new connection or editing an existing one, respectively. `ConnectionFormState::switch_preset` [crates/ai-egui/src/form.rs:84-87]() handles changing the connection type based on predefined presets.

### FormEvent

The `FormEvent` enum [crates/ai-egui/src/form.rs:121-126]() represents user actions within the form:
*   `FormEvent::Save`: The user clicked the "Save" button.
*   `FormEvent::Test`: The user clicked the "Test" button.
*   `FormEvent::Cancel`: The user clicked the "Cancel" button.

### UI Elements and Logic

The `connection_form` function [crates/ai-egui/src/form.rs:129-261]() renders:
*   A heading indicating whether a connection is being added or edited [crates/ai-egui/src/form.rs:135-141]().
*   For new connections, a combo box to select a preset provider (e.g., OpenAI, Ollama) [crates/ai-egui/src/form.rs:142-172]().
*   Input fields for "Name" (`state.draft.label`) [crates/ai-egui/src/form.rs:185-186]() and "Address" (`state.draft.endpoint`) [crates/ai-egui/src/form.rs:187-193]().
*   A locality badge ("Data sent to this connection stays on this computer." or "Leaves this computer.") [crates/ai-egui/src/form.rs:196-202]().
*   An input field for the "Key" (`state.draft.key`) [crates/ai-egui/src/form.rs:210-215](), which is a password input.
*   "Test", "Save", and "Cancel" buttons [crates/ai-egui/src/form.rs:239-250]().
*   Error messages for invalid fields [crates/ai-egui/src/form.rs:175-183]().
*   The result of the connection test (`state.test`) [crates/ai-egui/src/form.rs:230-237]().

The `words` module [crates/ai-egui/src/form.rs:12-48]() provides all the static text strings used in the form, facilitating consistent wording and unit testing.

Sources: [crates/ai-egui/src/form.rs:1-261](), [crates/ai-egui/tests/panel.rs:103-188]()

## ai_status

The `ai_status` function [crates/ai-egui/src/status.rs:63-111]() displays the status of an AI role (feature) and allows users to interact with it. It takes a `StatusView` [crates/ai-egui/src/status.rs:63]() and returns a `StatusAction` [crates/ai-egui/src/status.rs:63]() if the user performs an action.

### StatusView

The `StatusView` struct [crates/ai-egui/src/status.rs:40-51]() bundles all the necessary information for the `ai_status` widget:
*   `label`: The name of the feature (e.g., "Generative Fill") [crates/ai-egui/src/status.rs:42]().
*   `status`: The `RoleStatus` [crates/ai-egui/src/status.rs:43]() of the feature, indicating if it's `Ready` or `Unavailable`.
*   `choices`: A list of `Choice` [crates/ai-egui/src/status.rs:45]() objects, representing available models for this role.
*   `has_override`: A boolean indicating if the app has overridden the default model choice [crates/ai-egui/src/status.rs:47]().
*   `can_add_here`: A boolean indicating if the app can offer to add a connection directly within its UI [crates/ai-egui/src/status.rs:49-51]().

### StatusAction

The `StatusAction` enum [crates/ai-egui/src/status.rs:17-30]() represents the actions a user can take:
*   `StatusAction::OpenLauncher`: User wants to open the ArtCraft Launcher.
*   `StatusAction::Pick { connection, model }`: User selected a specific model for the role.
*   `StatusAction::UseDefault`: User wants to revert to the default model choice.
*   `StatusAction::AddConnection`: User wants to add a new connection directly.

### UI Elements and Logic

The `ai_status` function [crates/ai-egui/src/status.rs:63-111]() renders:
*   A status line generated by `text::status_line` [crates/ai-egui/src/status.rs:66]().
*   Buttons:
    *   "Open Launcher" [crates/ai-egui/src/status.rs:68-72]() if the role is `Unavailable`.
    *   "Add a connection here" [crates/ai-egui/src/status.rs:73-78]() if the role is `Unavailable` and `can_add_here` is true.
    *   "Use default" [crates/ai-egui/src/status.rs:105-107]() if `has_override` is true.
*   A `ComboBox` [crates/ai-egui/src/status.rs:84-103]() to select a model if `choices` is not empty.

```mermaid
graph TD
    A[Application] -- "Provides StatusView" --> B(ai_status(ui, &view))
    B -- "Renders status line" --> C[text::status_line]
    B -- "RoleStatus::Unavailable" --> D{Open Launcher Button}
    D -- "Clicked" --> E[StatusAction::OpenLauncher]
    B -- "RoleStatus::Unavailable & can_add_here" --> F{Add Connection Button}
    F -- "Clicked" --> G[StatusAction::AddConnection]
    B -- "choices is not empty" --> H{Model ComboBox}
    H -- "Model selected" --> I[StatusAction::Pick { connection, model }]
    B -- "has_override" --> J{Use Default Button}
    J -- "Clicked" --> K[StatusAction::UseDefault]
    E --> L[Returns StatusAction]
    G --> L
    I --> L
    K --> L
    L --> A
```
Sources: [crates/ai-egui/src/status.rs:1-111](), [crates/ai-egui/tests/widgets.rs:107-209]()

## job_progress

The `job_progress` function [crates/ai-egui/src/progress.rs:20-57]() displays the progress of an AI job, including a progress bar or spinner, the job's state, and an optional cost estimate. It returns a `ProgressAction` [crates/ai-egui/src/progress.rs:20]() if the user interacts with it.

### ProgressAction

The `ProgressAction` enum [crates/ai-egui/src/progress.rs:10-13]() currently has one variant:
*   `ProgressAction::Cancel`: The user clicked the "Cancel" button.

### UI Elements and Logic

The `job_progress` function [crates/ai-egui/src/progress.rs:20-57]() renders:
*   The job's state label, generated by `text::state_label` [crates/ai-egui/src/progress.rs:27]().
*   A `ProgressBar` [crates/ai-egui/src/progress.rs:35-39]() if `text::progress_fraction` [crates/ai-egui/src/progress.rs:29]() returns a value (i.e., the job reports a percentage).
*   A spinner [crates/ai-egui/src/progress.rs:43]() if the job is running but doesn't report a percentage.
*   A "Cancel" button [crates/ai-egui/src/progress.rs:48]() if the job is not in a terminal state.
*   An optional cost estimate, formatted by `text::cost_text` [crates/ai-egui/src/progress.rs:53]().

Sources: [crates/ai-egui/src/progress.rs:1-57](), [crates/ai-egui/tests/widgets.rs:211-260]()

## consent_prompt

The `consent_prompt` function [crates/ai-egui/src/consent.rs:25-53]() presents a disclosure to the user about data being sent to an AI provider and asks for their consent. It returns a `ConsentChoice` [crates/ai-egui/src/consent.rs:25]() when the user makes a decision.

### ConsentChoice

The `ConsentChoice` enum [crates/ai-egui/src/consent.rs:14-17]() represents the user's decision:
*   `ConsentChoice::Allow`: User agrees to send the data.
*   `ConsentChoice::Deny`: User refuses to send the data.

### UI Elements and Logic

The `consent_prompt` function [crates/ai-egui/src/consent.rs:25-53]() renders:
*   A locality badge ("Stays on this computer" or "Leaves this computer"), with a warning color for remote connections [crates/ai-egui/src/consent.rs:32-37]().
*   A headline generated by `text::consent_headline` [crates/ai-egui/src/consent.rs:38]().
*   A bulleted list of items being sent, generated by `text::disclosure_lines` [crates/ai-egui/src/consent.rs:39-41]().
*   "Allow" and "Don't send" buttons [crates/ai-egui/src/consent.rs:44-49]().

The `ConsentFile` [crates/ai-native/src/consent_file.rs:21-24]() in `craft-ai-native` handles the persistence of consent decisions. It ensures that a missing or damaged consent file is treated as an empty ledger, preventing accidental data transmission without explicit consent.

Sources: [crates/ai-egui/src/consent.rs:1-53](), [crates/ai-egui/tests/widgets.rs:56-103](), [crates/ai-native/src/consent_file.rs:1-153]()

## Shared Text Helpers

The `crates/ai-egui/src/text.rs` module [crates/ai-egui/src/text.rs:1-257]() provides pure functions for formatting text displayed in the UI. These functions ensure consistent wording and formatting across different widgets and allow for unit testing of the displayed text.

Key functions include:
*   `bytes(n: u64)`: Formats a byte count into a human-readable string (e.g., "1.5 KB") [crates/ai-egui/src/text.rs:12-25]().
*   `kind_label(kind: PayloadKind)`: Returns a label for a `PayloadKind` (e.g., "text", "image") [crates/ai-egui/src/text.rs:27-36]().
*   `disclosure_lines(d: &Disclosure)`: Generates a list of strings describing the items and settings in a `Disclosure` [crates/ai-egui/src/text.rs:47-56]().
*   `consent_headline(d: &Disclosure, app_label: &str)`: Creates the headline for the consent prompt [crates/ai-egui/src/text.rs:59-61]().
*   `locality_badge(l: Locality)`: Returns a string indicating whether data stays local or leaves the computer [crates/ai-egui/src/text.rs:63-68]().
*   `billing_label(b: Billing)`: Returns a label for a `Billing` type (e.g., "free", "billed per use") [crates/ai-egui/src/text.rs:70-76]().
*   `cost_text(c: &CostEstimate)`: Formats a `CostEstimate` into a readable string (e.g., "about 1.25 USD (billed per use)") [crates/ai-egui/src/text.rs:80-93]().
*   `status_line(label: &str, status: &RoleStatus)`: Generates a single line describing the status of an AI role [crates/ai-egui/src/text.rs:96-107]().
*   `progress_fraction(state: &JobState)`: Calculates the progress fraction for a job, if available [crates/ai-egui/src/text.rs:110-116]().
*   `state_label(state: &JobState)`: Returns a label for the current `JobState` [crates/ai-egui/src/text.rs:118-128]().

These helpers ensure that sensitive information is not accidentally displayed and that financial figures are presented accurately.

Sources: [crates/ai-egui/src/text.rs:1-257]()

---

# Page: Quality, CI and Contribution

# Quality, CI and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/mutation.yml](.github/workflows/mutation.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [deny.toml](deny.toml)

</details>



This page provides a high-level overview of the quality assurance, continuous integration (CI), and contribution guidelines for the `craft-ai-integrations` codebase. It outlines the verification strategy, including CI jobs, dependency policies, mutation testing, and rules for contributing to the project.

## CI Pipeline and Dependency Policy

The project employs a robust CI pipeline to ensure code quality and maintainability. This pipeline includes automated checks for code formatting, linting, and compilation for specific targets like WebAssembly (Wasm). It also enforces a strict dependency policy using `cargo-deny` to manage advisories, licenses, and source origins.

For details, see [CI Pipeline and Dependency Policy](#10.1).

### CI Workflow Overview

```mermaid
graph TD
    A[Push to main / Pull Request] --> B{GitHub Actions Trigger};
    B --> C[Lint Job];
    C --> C1[Format Check];
    C --> C2[Clippy Warnings];
    C --> C3[Wasm Target Check: craft-ai-core];
    C --> C4[Wasm Target Check: craft-ai-features];
    B --> D[Test Job];
    D --> D1[Run all workspace tests on Ubuntu];
    D --> D2[Run all workspace tests on Windows];
    D --> D3[Run all workspace tests on macOS];
    B --> E[Deny Job];
    E --> E1[Check Advisories];
    E --> E2[Check Licenses];
    E --> E3[Check Sources];
    C1 & C2 & C3 & C4 & D1 & D2 & D3 & E1 & E2 & E3 --> F{All Checks Pass?};
    F -- Yes --> G[Merge to main / PR Approved];
    F -- No --> H[Failure Notification];

    subgraph "CI Jobs (.github/workflows/ci.yml)"
        C; D; E;
    end
```
Sources: [.github/workflows/ci.yml:1-62]()

### Dependency Policy Enforcement

The `deny.toml` configuration [deny.toml:1-45]() defines the rules for `cargo-deny`. This includes:
*   **Advisories**: Denying yanked crates and ignoring specific known issues [deny.toml:6-12]().
*   **Licenses**: Allowing a predefined set of open-source licenses [deny.toml:14-36]().
*   **Sources**: Restricting allowed registries to `crates.io-index` [deny.toml:42-45]().

## Mutation Testing Harness

To ensure the effectiveness of the test suite, the project utilizes a mutation testing harness. This system deliberately introduces small, "mutant" changes (bugs) into the codebase and verifies that existing tests fail as a result. This helps identify areas where tests might be insufficient. The `tools/mutation/mutation_check.py` script orchestrates these checks, grouping them into specific cases.

For details, see [Mutation Testing Harness](#10.2).

### Mutation Testing Workflow

```mermaid
graph TD
    A[Developer Triggers Workflow] --> B{Select Mutation Group};
    B -- e.g., "u3" --> C[Checkout Code];
    C --> D[Install Rust Toolchain];
    D --> E[Restore Rust Cache];
    E --> F[Run tools/mutation/mutation_check.py];
    F -- Passes --> G[Mutation Caught];
    F -- Fails --> H[Mutant Survived];
    G --> I[Test Suite is Robust];
    H --> J[Improve Test Coverage];

    subgraph "Mutation Workflow (.github/workflows/mutation.yml)"
        B; C; D; E; F;
    end
```
Sources: [.github/workflows/mutation.yml:1-35]()

## Testing Conventions and Contributing

This section outlines the conventions for writing tests and the general rules for contributing to the project. It covers various test rig patterns, how ignored live tests are handled, coding standards, panic policies, and the process for reporting security vulnerabilities.

For details, see [Testing Conventions and Contributing](#10.3).

### Contribution Guidelines

Key contribution rules include:
*   **Test First**: Write failing tests before implementing new logic [CONTRIBUTING.md:30-32]().
*   **Deliberate-Bug Checks**: Safety rules must be verified with mutation tests [CONTRIBUTING.md:33-34]().
*   **Small Files**: Keep files under 500 lines to maintain readability and focus [CONTRIBUTING.md:35-37]().
*   **Wasm-Safe `ai-core`**: The `craft-ai-core` crate must remain small, Wasm-compatible, and free of I/O or async runtimes [CONTRIBUTING.md:38-40]().
*   **No Unsafe Code**: The workspace explicitly forbids `unsafe` Rust code [CONTRIBUTING.md:41]().
*   **Secret Handling**: No secrets in the repository or logs; use `ai-native` secret stores [CONTRIBUTING.md:42-43]().
*   **Clear Verification**: Explicitly state what was tested (live, scripted, or not at all) [CONTRIBUTING.md:44-45]().

### Security Reporting

Security vulnerabilities should be reported privately through GitHub's security advisory feature [SECURITY.md:7-9](). This ensures sensitive information is not exposed publicly. The project is particularly interested in issues related to API key handling, consent management, file downloads, network requests, and TLS configuration [SECURITY.md:16-24]().
Sources: [CONTRIBUTING.md:1-59](), [SECURITY.md:1-27](), [.github/ISSUE_TEMPLATE/config.yml:1-5]()

---

# Page: CI Pipeline and Dependency Policy

# CI Pipeline and Dependency Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/mutation.yml](.github/workflows/mutation.yml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [clippy.toml](clippy.toml)
- [deny.toml](deny.toml)

</details>



This page details the Continuous Integration (CI) pipeline and dependency management policies for the `craft-ai-integrations` codebase. The CI pipeline ensures code quality, correctness, and adherence to project standards through automated linting, testing, and dependency checks. The dependency policy, enforced by `cargo-deny` and `Dependabot`, governs the use of third-party crates, focusing on security advisories, licensing compliance, and source integrity.

## CI Pipeline Overview

The CI pipeline is defined in [.github/workflows/ci.yml](). It consists of three main jobs: `lint`, `test`, and `deny`. These jobs are triggered on `push` to the `main` branch, `pull_request` events, and manually via `workflow_dispatch` [.github/workflows/ci.yml:3-7]().

### CI Workflow Diagram

```mermaid
graph TD
    A[Push to main / Pull Request / Workflow Dispatch] --> B{CI Workflow Trigger};

    B --> C[Lint Job];
    C --> C1[Format Check];
    C --> C2[Clippy Analysis];
    C --> C3[Wasm Target Check: craft-ai-core];
    C --> C4[Wasm Target Check: craft-ai-features];

    B --> D[Test Job];
    D --> D1[Run Tests (Ubuntu)];
    D --> D2[Run Tests (Windows)];
    D --> D3[Run Tests (macOS)];

    B --> E[Deny Job];
    E --> E1[Check Advisories];
    E --> E2[Check Licenses];
    E --> E3[Check Sources];

    C --> F{All Jobs Pass?};
    D --> F;
    E --> F;
    F -- Yes --> G[Build/Deploy (Future)];
    F -- No --> H[Fail CI];

    subgraph Lint Job
        C1(cargo fmt --all --check)
        C2(cargo clippy --workspace --all-targets --locked -- -D warnings)
        C3(cargo check -p craft-ai-core --target wasm32-unknown-unknown --locked)
        C4(cargo check -p craft-ai-features --target wasm32-unknown-unknown --locked)
    end

    subgraph Test Job
        D1(cargo test --workspace --locked)
        D2(cargo test --workspace --locked)
        D3(cargo test --workspace --locked)
    end

    subgraph Deny Job
        E1(cargo deny check advisories)
        E2(cargo deny check licenses)
        E3(cargo deny check sources)
    end
```
Sources: [.github/workflows/ci.yml:1-62]()

### Lint Job

The `lint` job performs code style and static analysis checks [.github/workflows/ci.yml:21-39]().

*   **Format Check**: `cargo fmt --all --check` ensures that all Rust code adheres to the project's formatting standards [.github/workflows/ci.yml:32]().
*   **Clippy Analysis**: `cargo clippy --workspace --all-targets --locked -- -D warnings` runs Clippy, a Rust linter, across the entire workspace. It treats all warnings as errors (`-D warnings`) and enforces a strict policy against `unwrap`, `expect`, and `panic` in shipped code [.github/workflows/ci.yml:34](). This policy is configured in `clippy.toml` to allow these in tests [clippy.toml:1-3]().
*   **Wasm Target Checks**:
    *   `cargo check -p craft-ai-core --target wasm32-unknown-unknown --locked` verifies that the `craft-ai-core` crate compiles successfully for the `wasm32-unknown-unknown` target [.github/workflows/ci.yml:36](). This is crucial as `craft-ai-core` is designed to be Wasm-safe.
    *   `cargo check -p craft-ai-features --target wasm32-unknown-unknown --locked` similarly checks the `craft-ai-features` crate for Wasm compatibility, as it represents the tool catalogue read by web launchers [.github/workflows/ci.yml:38]().

Sources: [.github/workflows/ci.yml:21-39](), [clippy.toml:1-3]()

### Test Job

The `test` job executes all unit and integration tests across the workspace on multiple operating systems [.github/workflows/ci.yml:40-54]().

*   **Multi-OS Testing**: Tests are run on `ubuntu-latest`, `windows-latest`, and `macos-latest` to ensure cross-platform compatibility [.github/workflows/ci.yml:44-45]().
*   **Command**: `cargo test --workspace --locked` runs all tests in the workspace, using the exact versions specified in `Cargo.lock` [.github/workflows/ci.yml:53]().

Sources: [.github/workflows/ci.yml:40-54]()

## Dependency Policy with `cargo-deny`

The `deny` job enforces the project's dependency policy using `cargo-deny` [.github/workflows/ci.yml:55-62](). This tool checks for security advisories, license compliance, and source integrity. The configuration for `cargo-deny` is defined in `deny.toml`.

### `cargo-deny` Checks

The `cargo-deny` action runs three main checks: `advisories`, `licenses`, and `sources` [.github/workflows/ci.yml:62]().

*   **Advisories**: This check scans for known security vulnerabilities in direct and transitive dependencies.
    *   `yanked = "deny"`: Prevents the use of yanked versions of crates, which are typically removed due to critical issues [deny.toml:7]().
    *   `ignore`: Specific advisories can be ignored with a reason. For example, `RUSTSEC-2026-0370`, `RUSTSEC-2026-0371`, and `RUSTSEC-2026-0372` are ignored because they relate to unmaintained dependencies of `keyring`'s Linux backend, for which no safe upgrade currently exists [deny.toml:8-12]().
*   **Licenses**: This check ensures that all dependencies use approved licenses.
    *   `confidence-threshold = 0.93`: Sets a minimum confidence level for license detection [deny.toml:15]().
    *   `allow`: A whitelist of permitted licenses, including common open-source licenses like MIT, Apache-2.0, BSD, and others [deny.toml:16-36](). This includes specific licenses for fonts bundled by `egui`'s `epaint` [deny.toml:33-34](). The project itself is licensed under MIT [LICENSE-MIT:1-21]() and Apache 2.0 [LICENSE-APACHE:1-126]().
*   **Sources**: This check verifies the origin of dependencies.
    *   `unknown-registry = "deny"`: Disallows crates from unknown registries [deny.toml:43]().
    *   `unknown-git = "deny"`: Disallows crates from unknown Git sources [deny.toml:44]().
    *   `allow-registry = ["https://github.com/rust-lang/crates.io-index"]`: Explicitly permits dependencies from the official `crates.io` registry [deny.toml:45]().
*   **Bans**:
    *   `multiple-versions = "warn"`: Warns if multiple versions of the same crate are used, which can increase build times and binary size [deny.toml:39]().
    *   `wildcards = "allow"`: Allows wildcard dependencies [deny.toml:40]().

### `cargo-deny` Configuration Flow

```mermaid
graph TD
    A[CI Deny Job] --> B{cargo-deny check advisories licenses sources};

    B --> C[Advisories Check];
    C --> C1{Yanked Crates?};
    C1 -- Yes --> C2[Deny];
    C1 -- No --> C3{Ignored Advisories?};
    C3 -- Yes --> C4[Allow];
    C3 -- No --> C5[Check for New Advisories];
    C5 -- Found --> C2;
    C5 -- None --> C4;

    B --> D[Licenses Check];
    D --> D1{License Confidence >= 0.93?};
    D1 -- No --> D2[Deny];
    D1 -- Yes --> D3{License in Allowed List?};
    D3 -- No --> D2;
    D3 -- Yes --> D4[Allow];

    B --> E[Sources Check];
    E --> E1{Unknown Registry?};
    E1 -- Yes --> E2[Deny];
    E1 -- No --> E3{Unknown Git Source?};
    E3 -- Yes --> E2;
    E3 -- No --> E4{Registry is crates.io?};
    E4 -- No --> E2;
    E4 -- Yes --> E5[Allow];

    B --> F[Bans Check];
    F --> F1{Multiple Versions?};
    F1 -- Yes --> F2[Warn];
    F1 -- No --> F3[Allow];
    F --> F4{Wildcard Dependencies?};
    F4 -- Yes --> F3;
    F4 -- No --> F3;

    C2 & D2 & E2 --> G[Fail Deny Job];
    C4 & D4 & E5 & F2 & F3 --> H[Pass Deny Job];
```
Sources: [deny.toml:1-45](), [.github/workflows/ci.yml:62]()

## Dependabot for Dependency Updates

Dependabot is configured to automatically check for and propose updates to both Rust/Cargo dependencies and GitHub Actions workflows [.github/dependabot.yml:1-30]().

*   **Cargo Dependencies**:
    *   Scans the root directory (`/`) for `cargo` dependencies [.github/dependabot.yml:4-5]().
    *   Runs daily at 06:00 New York time [.github/dependabot.yml:7-9]().
    *   Groups all cargo dependency updates into a single pull request, using the commit message prefix `chore(deps)` [.github/dependabot.yml:11-16]().
*   **GitHub Actions Workflows**:
    *   Scans the root directory (`/`) for `github-actions` dependencies [.github/dependabot.yml:19-20]().
    *   Runs daily at 06:00 New York time [.github/dependabot.yml:22-24]().
    *   Groups all GitHub Actions updates into a single pull request, using the commit message prefix `ci(deps)` [.github/dependabot.yml:26-30]().

This automation helps keep dependencies up-to-date, reducing the risk of security vulnerabilities and ensuring access to the latest features and bug fixes.

Sources: [.github/dependabot.yml:1-30]()

---

# Page: Mutation Testing Harness

# Mutation Testing Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/mutation.yml](.github/workflows/mutation.yml)
- [crates/ai-comfy-env/tests/download.rs](crates/ai-comfy-env/tests/download.rs)
- [crates/ai-vertex/tests/provider.rs](crates/ai-vertex/tests/provider.rs)
- [deny.toml](deny.toml)
- [tools/mutation/README.md](tools/mutation/README.md)
- [tools/mutation/mutation_check.py](tools/mutation/mutation_check.py)

</details>



This page details the mutation testing harness used in the `craft-ai-integrations` codebase, focusing on the `tools/mutation/mutation_check.py` script. It covers the purpose, workflow, key concepts like "caught" and "survivor" mutants, scrubbing of sensitive information, and timeout mechanisms. The mutation testing process is designed to identify gaps in the test suite by deliberately introducing small, single-point "bugs" (mutations) into the source code and verifying that existing tests fail as expected.

## Purpose and Scope

The mutation testing harness, primarily driven by `tools/mutation/mutation_check.py` [tools/mutation/mutation_check.py:1-2](), is a critical component of the quality assurance strategy for the `craft-ai-integrations` project. Its main goal is to ensure the robustness and completeness of the test suite. By systematically introducing deliberate "bugs" (mutations) into the source code, the harness verifies that the existing tests are capable of detecting these changes. This process helps to identify "test gaps" – areas of the code that are not adequately covered by tests.

The `mutation_check.py` script focuses on several key crates, including `ai-core`, `ai-openai`, `ai-client`, and `ai-comfy-env` [tools/mutation/mutation_check.py:1-2](). It covers various functionalities such as connection management, model source handling, node packs, media processing, client flows, declarative adapters, and workflow libraries. A separate script, `sam3_mutation_check.py`, handles mutation testing for SAM 3 related modules [tools/mutation/README.md:14]().

## Mutation Testing Workflow

The mutation testing workflow involves several steps for each defined mutation case:

1.  **Introduce Mutation**: A specific safety rule in the source code is deliberately broken by modifying a small part of the code [tools/mutation/README.md:3]().
2.  **Run Targeted Test**: Only the test (or a small group of tests) that is expected to detect this specific mutation is executed [tools/mutation/README.md:3]().
3.  **Check Test Outcome**:
    *   **Caught**: If the mutated code compiles successfully and the targeted test fails, the mutation is considered "caught" [tools/mutation/README.md:4](). This indicates that the test suite successfully detected the introduced bug.
    *   **Not Caught (Survivor)**: If the mutated code compiles but the test *passes*, the mutation is a "survivor" [tools/mutation/README.md:5](). This highlights a "test gap" that needs to be addressed (either by fixing the test or the mutant itself).
    *   **Not Caught (Bad Mutant)**: If the mutated code fails to compile, it's also considered "not caught" [tools/mutation/README.md:5](). These are "bad mutants" that don't represent a realistic bug and might need to be refined.
4.  **Restore Source**: After the test run, the original source code is restored [tools/mutation/README.md:3]().

This process is repeated for all defined mutation cases. The `cargo` command is used to run tests serially, targeting specific packages with `-p` and utilizing `-j 8` for parallel compilation [tools/mutation/README.md:6]().

### Mutation Workflow Diagram

```mermaid
graph TD
    A[Start Mutation Testing] --> B{Select Mutation Group};
    B --> C{For Each Mutation Case in Group};
    C --> D[Backup Original Source Code];
    C --> E[Apply Mutation to Source File];
    E --> F{Attempt to Compile Mutated Code};
    F -- "Compilation Fails" --> G[Log as "Not Caught (Bad Mutant)"];
    F -- "Compilation Succeeds" --> H[Run Targeted Test(s)];
    H -- "Test Fails" --> I[Log as "Caught"];
    H -- "Test Passes" --> J[Log as "Not Caught (Survivor)"];
    I --> K[Restore Original Source Code];
    J --> K;
    G --> K;
    K --> C;
    C -- "All Cases Processed" --> L[Generate Report];
    L --> M[End Mutation Testing];
```
Sources: [tools/mutation/README.md:3-6]()

## `mutation_check.py` Script Details

The `mutation_check.py` script [tools/mutation/mutation_check.py]() is the core orchestrator for mutation testing.

### Key Components and Data Flow

The script defines several constants for file paths and crate names [tools/mutation/mutation_check.py:25-53](). The most important data structure is the list of mutation cases, represented as tuples [tools/mutation/mutation_check.py:58](). Each tuple contains:

*   `name`: A descriptive name for the mutation.
*   `file`: The path to the source file to be mutated.
*   `old`: The string pattern to be replaced.
*   `new`: The replacement string (the mutation).
*   `package`: The Rust package (`-p` argument for `cargo`).
*   `test target`: The specific test module or function to run.
*   `test filter`: A filter string for `cargo test` to narrow down the tests.

The script iterates through these cases, performs the file modifications, executes the `cargo test` command, and logs the outcome.

### Example Mutation Cases

The script contains numerous mutation cases. Here are a few examples from the `U1` group:

| Name                          | File                               | Old Value                                                              | New Value                                                              | Package           | Test Target         | Test Filter           |
| :---------------------------- | :--------------------------------- | :--------------------------------------------------------------------- | :--------------------------------------------------------------------- | :---------------- | :------------------ | :-------------------- |
| `header-length-unchecked`     | `crates/ai-core/src/connection.rs` | `if name.is_empty() || name.len() > MAX_KEY_HEADER_BYTES {`            | `if false {`                                                           | `craft-ai-core`   | `custom_connection` | `header_names_that`   |
| `redirects-followed`          | `crates/ai-openai/src/http.rs`     | `.max_redirects(0)`                                                    | `.max_redirects(5)`                                                    | `craft-ai-openai` | `custom`            | `redirect_never_carries` |
| `list-cut-disabled`           | `crates/ai-openai/src/probe.rs`    | `if ids.len() >= MAX_LISTED && !ids.contains(id) {`                    | `if false {`                                                           | `craft-ai-openai` | `custom`            | `huge_list`           |
| `control-request-carries-key` | `crates/ai-client/src/manage/probe.rs` | `match list_models(&config) {`                                         | `match list_models(&keyed) {`                                          | `craft-ai-client` | `custom`            | `control_request_none` |

Sources: [tools/mutation/mutation_check.py:60-87]()

### Groups and Execution

The script supports running specific groups of mutations, identified by labels like `u1`, `u3`, `u4`, `p4`, `p10`, `v1`, `v2`, `v3`, `sd`, `vx`, `lc`, `lr`, `nr`, `ct`, `u2`, `wf` [tools/mutation/mutation_check.py:9](). These groups are historical labels, and their coverage is described in the `tools/mutation/README.md` [tools/mutation/README.md:10-14]().

To run a specific group, the script is invoked with the group name as an argument:
`python tools/mutation/mutation_check.py u2` [tools/mutation/README.md:17]()

It also supports filtering cases within a group by a name substring:
`python tools/mutation/mutation_check.py u2 stale` [tools/mutation/README.md:18]()

### Scrubbing Sensitive Information

The mutation testing logs are processed by `scrub.py` [tools/mutation/mutation_check.py:21]() to remove sensitive information, such as Windows or Unix profile folder names. This ensures that no account names are written to the logs, which are saved in `tools/mutation/verification/` [tools/mutation/README.md:26-27]().

### Timeouts

The mutation testing jobs in the CI pipeline have a `timeout-minutes` setting of 120 minutes [tools/mutation/.github/workflows/mutation.yml:23](). This prevents individual mutation runs from hanging indefinitely.

## Caught vs. Survivor Semantics

The distinction between "caught" and "survivor" is central to mutation testing:

*   **Caught Mutant**: A mutant is "caught" if, after introducing the mutation, the code compiles, and the relevant test(s) fail. This is the desired outcome, indicating that the test suite is effective in detecting the specific type of bug introduced by the mutation.
*   **Survivor Mutant**: A mutant is a "survivor" if, after introducing the mutation, the code compiles, but the relevant test(s) *still pass*. This signifies a "test gap" – the existing tests are not sufficient to detect the introduced bug. Survivors indicate areas where new tests or improvements to existing tests are needed.

A mutant that fails to compile is considered "not caught" and is often referred to as a "bad mutant" because it doesn't represent a realistic bug that could occur in valid code. The goal is to minimize survivors and bad mutants, aiming for a high percentage of caught mutants.

## CI Integration

The mutation testing harness is integrated into the project's CI pipeline, specifically in the `.github/workflows/mutation.yml` workflow [tools/mutation/.github/workflows/mutation.yml:1-2](). This workflow is designed to be run manually via `workflow_dispatch` [tools/mutation/.github/workflows/mutation.yml:7-8](), allowing developers to specify which mutation group to execute. This manual trigger is due to the time-consuming nature of mutation testing, which makes it unsuitable for every push [tools/mutation/.github/workflows/mutation.yml:3-4]().

The CI job runs on `ubuntu-latest` and `macos-latest` operating systems [tools/mutation/.github/workflows/mutation.yml:26-27](), ensuring cross-platform verification.

### CI Workflow Diagram

```mermaid
graph TD
    A[Developer Triggers Workflow Dispatch] --> B{Select Mutation Group};
    B --> C[CI Job: mutation];
    C --> D[Checkout Repository];
    D --> E[Setup Rust Toolchain];
    E --> F[Restore Rust Cache];
    F --> G[Run python3 tools/mutation/mutation_check.py "$GROUP"];
    G --> H[Collect and Log Results];
    H --> I[Job Timeout: 120 minutes];
    I --> J[End CI Job];
```
Sources: [.github/workflows/mutation.yml:1-35]()

---

# Page: Testing Conventions and Contributing

# Testing Conventions and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [crates/ai-client/tests/custom_tool_conformance.rs](crates/ai-client/tests/custom_tool_conformance.rs)
- [crates/ai-client/tests/flow.rs](crates/ai-client/tests/flow.rs)
- [crates/ai-client/tests/history.rs](crates/ai-client/tests/history.rs)
- [crates/ai-client/tests/third_party_adoption.rs](crates/ai-client/tests/third_party_adoption.rs)
- [crates/ai-comfyui/Cargo.toml](crates/ai-comfyui/Cargo.toml)
- [crates/ai-comfyui/src/lib.rs](crates/ai-comfyui/src/lib.rs)
- [crates/ai-comfyui/src/sam3_point.rs](crates/ai-comfyui/src/sam3_point.rs)
- [crates/ai-comfyui/src/sam3_session.rs](crates/ai-comfyui/src/sam3_session.rs)
- [crates/ai-comfyui/tests/sam3_point.rs](crates/ai-comfyui/tests/sam3_point.rs)
- [crates/ai-comfyui/tests/sam3_session.rs](crates/ai-comfyui/tests/sam3_session.rs)
- [crates/ai-openai/tests/support/mod.rs](crates/ai-openai/tests/support/mod.rs)
- [docs/ADOPT-A-TOOL.md](docs/ADOPT-A-TOOL.md)
- [docs/PLATFORM-CONTRACT.md](docs/PLATFORM-CONTRACT.md)

</details>



This page details the testing conventions, coding standards, and contribution guidelines for the `craft-ai-integrations` codebase. It covers test rig patterns, how live tests are handled, general coding standards, the panic policy, and security reporting procedures.

## Test Rig Patterns

The codebase employs several patterns for testing, including mock servers, a `range_server` (not explicitly detailed in provided files but implied by `support/mod.rs`), and `egui_kittest` (not explicitly detailed in provided files). These patterns ensure that tests are fast, reliable, and isolated from external dependencies.

### Mock Servers

Mock servers are used extensively to simulate external API interactions without making actual network requests. This is crucial for testing providers and client-side logic. The `crates/ai-openai/tests/support/mod.rs` module provides a `Server` struct that acts as a lightweight HTTP server for testing purposes.

The `Server` struct binds to `127.0.0.1:0` (a free local port) and records every incoming request. It can be configured with a handler function that determines the `Reply` for each `Recorded` request [crates/ai-openai/tests/support/mod.rs:59-81]().

**Server Request Handling Flow**
```mermaid
graph TD
    A[Test Case] --> B{Server::start(handler)};
    B --> C[TcpListener binds to 127.0.0.1:0];
    C --> D[New thread spawned for incoming connections];
    D --> E{Incoming TcpStream};
    E --> F[read_request(stream) parses HTTP request];
    F --> G[Recorded request stored in Arc<Mutex<Vec<Recorded>>>];
    G --> H{handler(recorded_request) generates Reply};
    H --> I{write_json/write_sse/write_raw based on Reply type};
    I --> J[Response written to TcpStream];
    J --> K[Client receives response];
```
Sources:
- [crates/ai-openai/tests/support/mod.rs:59-81]()
- [crates/ai-openai/tests/support/mod.rs:100-143]()
- [crates/ai-openai/tests/support/mod.rs:146-182]()

The `Recorded` struct captures details of an incoming HTTP request, including method, path, headers, and body [crates/ai-openai/tests/support/mod.rs:13-18](). This allows tests to assert on the exact requests made by the client under test.

**Example Usage:**
In `crates/ai-client/tests/flow.rs`, a `Server` is used to simulate an OpenAI-compatible adapter:
```rust
let server = Server::start(|_| Reply::Json(200, completion("Hello from local")));
// ... client interacts with server.url ...
assert_eq!(server.recorded()[0].body_json()["model"], "llama3");
```
This snippet demonstrates setting up a mock server that always returns a specific JSON completion and then asserting on the content of the request received by the mock server [crates/ai-client/tests/flow.rs:181-203]().

Sources:
- [crates/ai-openai/tests/support/mod.rs:13-18]()
- [crates/ai-client/tests/flow.rs:181-203]()

### `AiClient` Flow Tests

The `crates/ai-client/tests/flow.rs` module contains end-to-end tests for the `AiClient` lifecycle. These tests use mock providers and the `Server` utility to simulate various scenarios, such as local model execution, remote service interaction, and consent handling.

A `World` struct is used to set up a test environment, including `SharedStore` for connections and bindings, and a `Counting` `SecretStore` to track secret access [crates/ai-client/tests/flow.rs:106-110]().

**`AiClient` End-to-End Flow**
```mermaid
graph TD
    A[World::new] --> B[SharedStore initialized with connections/bindings];
    B --> C[Counting SecretStore initialized];
    C --> D[AiClient::new(app, shared, secrets)];
    D --> E[client.status(&role)];
    E --> F[client.plan(&role, request)];
    F{Needs Consent?} -- Yes --> G[ConsentLedger::grant(disclosure)];
    F{Needs Consent?} -- No --> H[client.start(&plan, &ledger)];
    H --> I[job.wait(...)];
    I --> J[Finished job state and events asserted];
```
Sources:
- [crates/ai-client/tests/flow.rs:106-110]()
- [crates/ai-client/tests/flow.rs:130-131]()
- [crates/ai-client/tests/flow.rs:144-148]()

### Custom Tool Conformance Tests

The `crates/ai-client/tests/custom_tool_conformance.rs` and `crates/ai-client/tests/third_party_adoption.rs` modules focus on testing the platform contract for custom tools and third-party adoption. These tests ensure that:
- A declared tool is correctly read by multiple app clients.
- Apps without the necessary adapter report unavailability gracefully.
- Remote services require consent before accessing secrets or executing.
- Job cancellation works without affecting other app's jobs.
- Older connection files remain compatible.

The `Rig` struct in `crates/ai-client/tests/custom_tool_conformance.rs` provides a factory for mock providers and records requests, similar to the `Server` but for provider-level interactions [crates/ai-client/tests/custom_tool_conformance.rs:24]().

**Custom Tool Adoption Flow**
```mermaid
graph TD
    A[World::chosen(remote)] --> B[tempfile::tempdir];
    B --> C[SharedStore initialized];
    C --> D[ToolDesk::register_tool(tool())];
    D --> E[ToolDesk::choose(tool, connection_id, model_id)];
    E --> F[client("photocraft", rig_a.factory())];
    E --> G[client("lightcraft", rig_b.factory())];
    F --> H[photocraft.status(&tool)];
    G --> I[lightcraft.status(&tool)];
    H --> J[photocraft.plan(&tool, request)];
    I --> K[lightcraft.plan(&tool, request)];
    J --> L[photocraft.start(&plan, &ConsentLedger)];
    K --> M[lightcraft.start(&plan, &ConsentLedger)];
    L --> N[finish(job)];
    M --> O[finish(job)];
    N --> P[Assert results and recorded requests];
    O --> P;
```
Sources:
- [crates/ai-client/tests/custom_tool_conformance.rs:33-49]()
- [crates/ai-client/tests/custom_tool_conformance.rs:87-103]()
- [crates/ai-client/tests/custom_tool_conformance.rs:24]()

### History Recording Tests

The `crates/ai-client/tests/history.rs` module verifies that `AiClient` correctly records job history in `jobs.jsonl`. It uses a `Fake` provider to simulate various job outcomes and ensures that sensitive information (like prompts) is handled according to privacy requirements.

The `Fake` provider implements the `Provider` trait and can be configured with a `Behaviour` struct to simulate different job outcomes, usage, and cost estimates [crates/ai-client/tests/history.24-31]().

**History Recording Flow**
```mermaid
graph TD
    A[World::new(how, configure)] --> B[SharedStore and MemoryStore initialized];
    B --> C[ProviderFactory registered with Fake provider];
    C --> D[AiClient::new(...).with_history(log)];
    D --> E[client.plan(&role, request)];
    E --> F[client.start(&plan, &agreed())];
    F --> G[job.wait(...)];
    G --> H[Assert HistoryFile content];
    H --> I[Assert prompt truncation];
```
Sources:
- [crates/ai-client/tests/history.rs:24-31]()
- [crates/ai-client/tests/history.rs:45-80]()
- [crates/ai-client/tests/history.rs:101-140]()
- [crates/ai-client/tests/history.rs:158-162]()

### `sam3_point` Tests

The `crates/ai-comfyui/tests/sam3_point.rs` module tests the `Sam3Point` functionality, which interacts with a local ComfyUI instance for image segmentation. These tests also use the `support::Server` to mock the ComfyUI API.

**`Sam3Point` Test Flow**
```mermaid
graph TD
    A[Server::start(handler)] --> B[Sam3Point::new(server.url)];
    B --> C[p.segment(image, x, y)];
    C --> D{Server receives /object_info request};
    D -- Missing SAM nodes --> E[Error: Unsupported];
    D -- All SAM nodes present --> F{Server receives /upload/image request};
    F --> G{Server receives /prompt request};
    G --> H{Server receives /history/prompt-id request};
    H --> I{Server receives /view request for mask};
    I --> J[Assert returned mask and recorded requests];
```
Sources:
- [crates/ai-comfyui/tests/sam3_point.rs:19-38]()
- [crates/ai-comfyui/tests/sam3_point.rs:40-72]()

## Ignored Live Tests

Some tests require interaction with real external services or specific local environments (e.g., a running ComfyUI instance). These tests are marked with `#[ignore]` and are not run as part of the standard CI pipeline. They are intended for manual execution by developers to verify integration with live systems.

For example, `crates/ai-comfyui/tests/sam3_point.rs` contains a test `existing_comfyui_segments_the_disc_at_its_centre` that is ignored and requires the `CRAFT_TEST_COMFYUI_URL` environment variable to be set [crates/ai-comfyui/tests/sam3_point.rs:84-87](). This ensures that the test only runs when a developer explicitly intends to test against a live ComfyUI instance.

Similarly, tests that touch the real OS keychain are ignored and run on request [CONTRIBUTING.md:53-54]().

Sources:
- [crates/ai-comfyui/tests/sam3_point.rs:84-87]()
- [CONTRIBUTING.md:53-54]()

## Coding Standards

The project adheres to several coding standards to maintain code quality and consistency:

- **Test First:** New logic, especially pure functions, should be accompanied by failing tests before the code is written [CONTRIBUTING.md:31-32]().
- **Safety Rules and Mutation Testing:** Critical safety rules are verified with deliberate-bug checks and mutation testing. No surviving mutant is ignored [CONTRIBUTING.md:33-34]().
- **Small Files:** Files should generally be under 500 lines, with a hard limit of 700 lines. Larger files indicate a need for refactoring and splitting responsibilities [CONTRIBUTING.md:35-37]().
- **`craft-ai-core` Constraints:** The `craft-ai-core` crate must remain small, use only `serde`, have no I/O or async runtime, and compile for Wasm. Desktop-specific code belongs in `craft-ai-native` [CONTRIBUTING.md:38-40]().
- **No Unsafe Code:** The entire workspace forbids the use of `unsafe` code [CONTRIBUTING.md:41]().
- **No Secrets in Repo/Logs:** Secrets must be handled via `ai-native`'s secret stores and never committed to the repository or logged directly [CONTRIBUTING.md:42-43]().
- **Clear Test Scope:** Documentation and tests must clearly state what was tested live, against a scripted server, or is merely proposed [CONTRIBUTING.md:44-45]().
- **Linting:** The `craft-ai-comfyui` crate, for example, explicitly denies `clippy::unwrap_used`, `clippy::expect_used`, `clippy::panic`, `clippy::unimplemented`, `clippy::todo`, and `clippy::unreachable` [crates/ai-comfyui/src/lib.rs:3-10](). This indicates a general policy of avoiding common pitfalls and explicit error handling.

Sources:
- [CONTRIBUTING.md:31-32]()
- [CONTRIBUTING.md:33-34]()
- [CONTRIBUTING.md:35-37]()
- [CONTRIBUTING.md:38-40]()
- [CONTRIBUTING.md:41]()
- [CONTRIBUTING.md:42-43]()
- [CONTRIBUTING.md:44-45]()
- [crates/ai-comfyui/src/lib.rs:3-10]()

## Panic Policy

The explicit `#![deny(clippy::panic)]` in crates like `craft-ai-comfyui` [crates/ai-comfyui/src/lib.rs:3-10]() indicates a policy against using `panic!` for recoverable errors. Instead, errors should be handled gracefully using `Result` types. This promotes robust error handling and prevents unexpected program termination.

Sources:
- [crates/ai-comfyui/src/lib.rs:3-10]()

## Security Reporting

The project includes a `SECURITY.md` file (not provided in full, but its existence is noted) which typically outlines the process for reporting security vulnerabilities. This is a standard practice for open-source projects to ensure that security issues can be responsibly disclosed and addressed.

Sources:
- `SECURITY.md` (existence noted)

## Contributing

Contributions are welcome and follow a standard GitHub pull request workflow:

1.  **Branching:** Create short-lived, focused branches off `main` [CONTRIBUTING.md:10]().
2.  **Pull Requests:** Open a pull request to `main`, clearly explaining changes and how they were tested [CONTRIBUTING.md:11-12]().
3.  **Reviews:** Address all review comments before merging [CONTRIBUTING.md:13]().
4.  **Merging:** Merge using squash or rebase to maintain a linear history [CONTRIBUTING.md:14]().
5.  **Cleanup:** Delete the branch after merging [CONTRIBUTING.md:15]().

Commit messages should use a conventional prefix, including the crate name where applicable (e.g., `feat(ai-client): ...`) [CONTRIBUTING.md:20-23]().

Contributors agree that their work is licensed under MIT or Apache-2.0 [CONTRIBUTING.md:57-59]().

Sources:
- [CONTRIBUTING.md:10]()
- [CONTRIBUTING.md:11-12]()
- [CONTRIBUTING.md:13]()
- [CONTRIBUTING.md:14]()
- [CONTRIBUTING.md:15]()
- [CONTRIBUTING.md:20-23]()
- [CONTRIBUTING.md:57-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [crates/ai-client/src/folders.rs](crates/ai-client/src/folders.rs)
- [crates/ai-client/src/lib.rs](crates/ai-client/src/lib.rs)
- [crates/ai-client/tests/folders.rs](crates/ai-client/tests/folders.rs)
- [crates/ai-comfy-env/src/detect.rs](crates/ai-comfy-env/src/detect.rs)
- [crates/ai-comfy-env/src/extra_paths.rs](crates/ai-comfy-env/src/extra_paths.rs)
- [crates/ai-comfy-env/src/lib.rs](crates/ai-comfy-env/src/lib.rs)
- [crates/ai-comfy-env/src/model_folder_scan.rs](crates/ai-comfy-env/src/model_folder_scan.rs)
- [crates/ai-comfy-env/src/model_folder_scan_tests.rs](crates/ai-comfy-env/src/model_folder_scan_tests.rs)
- [crates/ai-comfy-env/tests/download.rs](crates/ai-comfy-env/tests/download.rs)
- [crates/ai-media/src/lib.rs](crates/ai-media/src/lib.rs)
- [crates/ai-media/src/store.rs](crates/ai-media/src/store.rs)
- [crates/ai-media/src/url_rules.rs](crates/ai-media/src/url_rules.rs)
- [crates/ai-vertex/tests/provider.rs](crates/ai-vertex/tests/provider.rs)
- [docs/LAYOUT.md](docs/LAYOUT.md)
- [docs/STATUS.md](docs/STATUS.md)
- [tools/mutation/README.md](tools/mutation/README.md)
- [tools/mutation/mutation_check.py](tools/mutation/mutation_check.py)

</details>



This page defines terms specific to the `storytold/craft-ai-integrations` codebase. It aims to clarify concepts, data structures, and components for developers working within this AI integration layer.

## Role

A `Role` represents a specific AI capability an application wants to use, such as "rewrite text" or "generate image." It defines the `CapabilityId` (e.g., `text.complete`), a human-readable `label`, and the expected `inputs` [crates/ai-client/src/lib.rs:10-18](). Roles are declared by applications to interact with the `AiClient` [crates/ai-client/src/lib.rs:12-13]().

Sources:
* [crates/ai-client/src/lib.rs:10-18]()

## AppId

An `AppId` is a unique identifier for an application using the AI integration layer. It's used to scope certain operations, such as consent, to a specific application [crates/ai-client/src/lib.rs:12-13]().

Sources:
* [crates/ai-client/src/lib.rs:12-13]()

## ToolDesk

The `ToolDesk` is a central component within `craft-ai-client` that manages the mapping between declared tools (roles) and the models that fulfill them [crates/ai-client/src/lib.rs:25](). It allows applications to query which models are available for a given tool and to establish bindings. A person's choice for the entire suite is managed by `ToolDesk::choose`, while `AiClient::bind` allows an app to override this for its own specific use [docs/LAYOUT.md:44-46]().

Sources:
* [crates/ai-client/src/lib.rs:25]()
* [docs/LAYOUT.md:44-46]()

## binding

A "binding" refers to the association between a `Role` (a tool's capability) and a specific `ModelId` or `ConnectionId` that can fulfill that role. This allows the `AiClient` to route requests for a given tool to the appropriate provider and model. The `ToolDesk` manages these bindings [crates/ai-client/src/lib.rs:75]().

Sources:
* [crates/ai-client/src/lib.rs:75]()

## Consent Ledger

The `ConsentLedger` is a record of user consent for various AI operations. It tracks what data can be used, for which purpose, by which application, and for how long. Before starting a job, the `AiClient` checks if the `Plan` for that job `needs_consent` against the current `ConsentLedger` [crates/ai-client/src/lib.rs:27-29](). Consent is scoped to the app, connection, destination, and capability [docs/STATUS.md:23]().

Sources:
* [crates/ai-client/src/lib.rs:27-29]()
* [docs/STATUS.md:23]()

## FolderDesk

The `FolderDesk` in `craft-ai-client` manages user-defined model folders. It allows adding, rescanning, removing, and setting a default folder for model files. It integrates with the `extra_model_paths.yaml` rendering and folder scan functionalities [crates/ai-client/src/lib.rs:63]().

Sources:
* [crates/ai-client/src/lib.rs:63]()

## Basis

The `Basis` enum in `craft-ai-comfy-env` describes the origin or type of a model file, such as whether it's a checkpoint, a LoRA, or a VAE. This helps in categorizing and managing model files within `model_folder_scan` [crates/ai-comfy-env/src/lib.rs:28]().

Sources:
* [crates/ai-comfy-env/src/lib.rs:28]()

## KnownFile

A `KnownFile` represents a model file that has been identified and categorized during a folder scan. It includes information like its `Basis` (type), path, and other metadata. This is used by `model_folder_scan` to build an inventory of available models [crates/ai-comfy-env/src/lib.rs:28]().

Sources:
* [crates/ai-comfy-env/src/lib.rs:28]()

## SharedStore

The `SharedStore` is a mechanism for shared persistence across Craft applications. It uses a locked atomic writer to ensure safe concurrent access to configuration and data files, such as the catalog and history files. This is part of the `craft-ai-native` crate [docs/LAYOUT.md:12]().

Sources:
* [docs/LAYOUT.md:12]()

## SecretRef/SecretString

`SecretString` is a type used to hold sensitive information, such as API keys, ensuring it is handled securely and not accidentally logged or exposed. `SecretRef` is a reference to such a string. The codebase uses these to manage API keys and other credentials, often redacting them from error messages [tools/mutation/mutation_check.py:76]().

Sources:
* [tools/mutation/mutation_check.py:76]()

## slot

In the context of `craft-ai-sam3`, a "slot" refers to a resource or state associated with a SAM 3 segmentation session. This could involve managing concurrent requests or specific session data. The mutation testing for SAM 3 includes cases related to slots [tools/mutation/README.md:14]().

Sources:
* [tools/mutation/README.md:14]()

## Plan/Job/Finished

These terms describe the lifecycle of an AI request within the `AiClient`:
*   **Plan**: Represents the proposed execution of an AI request, including which model will be used, estimated costs, and any consent requirements. The `AiClient::plan` method generates this [crates/ai-client/src/lib.rs:26]().
*   **Job**: Once a `Plan` is approved (and consent granted if needed), `AiClient::start` initiates a `Job`. A `Job` represents an ongoing AI operation [crates/ai-client/src/lib.rs:29-30]().
*   **Finished**: The final state of a `Job`, indicating completion (success or failure) and containing the results [crates/ai-client/src/lib.rs:60]().

Sources:
* [crates/ai-client/src/lib.rs:26]()
* [crates/ai-client/src/lib.rs:29-30]()
* [crates/ai-client/src/lib.rs:60]()

## express key

An "express key" refers to a specific type of API key, particularly mentioned in the context of Vertex AI. For Gemini images, an express-mode key is noted as not being a full-project Vertex credential and lacking a free key probe [docs/STATUS.md:15](). This implies a more limited scope or functionality compared to a standard API key.

Sources:
* [docs/STATUS.md:15]()

## auth_host

The `auth_host` parameter in `DownloadConfig` specifies a host for which authentication tokens are scoped. This ensures that tokens are only sent to the intended host during model downloads, preventing accidental leakage to other hosts [crates/ai-comfy-env/tests/download.rs:48]().

Sources:
* [crates/ai-comfy-env/tests/download.rs:48]()

## .part file

A `.part` file is a temporary file used during downloads to store partially downloaded content. The `Downloader` in `craft-ai-comfy-env` can resume interrupted downloads from these `.part` files, making the download process more robust [crates/ai-comfy-env/tests/download.rs:146-152]().

Sources:
* [crates/ai-comfy-env/tests/download.rs:146-152]()

## node pack

A "node pack" refers to a collection of custom nodes for ComfyUI. The `craft-ai-comfy-env` crate is responsible for inventorying these node packs and managing their installation status [docs/LAYOUT.md:16](). Mutation testing also covers node pack status [tools/mutation/README.md:11]().

Sources:
* [docs/LAYOUT.md:16]()
* [tools/mutation/README.md:11]()

## recipe

A "recipe" in `craft-ai-features` describes how a specific AI tool can run on a machine. It includes details about model files (size, SHA-256, source, license), setup steps, options, and engine requirements. This forms part of the Wasm-safe tool catalogue [docs/LAYOUT.md:12]().

Sources:
* [docs/LAYOUT.md:12]()

## declarative adapter

A "declarative adapter" is a provider whose behavior is described by a small data file rather than being hardcoded in Rust. The `craft-ai-declarative` crate implements this, supporting request/response and queue flows for prompt-only inputs [docs/LAYOUT.md:31]().

Sources:
* [docs/LAYOUT.md:31]()

## PayloadHandle

A `PayloadHandle` is a reference to a piece of data, often a URI, that represents the input or output of an AI operation. In `craft-ai-media`, `PayloadHandle`s are used to identify remote media links that need to be downloaded and persisted locally [crates/ai-media/src/lib.rs:73-76]().

Sources:
* [crates/ai-media/src/lib.rs:73-76]()

## Notice event

A `Notice` event is an `Event` type used to communicate non-critical information or warnings during an AI job. For example, if `PersistingProvider` fails to save a local copy of media, it adds a `Notice` event to the job snapshot, indicating that no local copy was saved without failing the entire job [crates/ai-media/src/lib.rs:81-83]().

Sources:
* [crates/ai-media/src/lib.rs:81-83]()

## GroupState

`GroupState` is a component within the `ai-egui` crate, specifically used in model picker widgets. It manages the state of groups of models or choices, facilitating the display and interaction with different categories of AI models [crates/ai-client/src/lib.rs:70]().

Sources:
* [crates/ai-client/src/lib.rs:70]()

## SetupLink

`SetupLink` is another element found in the `ai-egui` crate's model picker widgets. It likely provides a way for users to initiate setup processes or navigate to configuration options related to missing or unconfigured models [crates/ai-client/src/lib.rs:70]().

Sources:
* [crates/ai-client/src/lib.rs:70]()

## mutant/caught/survivor

These terms are used in the context of mutation testing:
*   **Mutant**: A deliberately introduced bug or change in the source code [tools/mutation/README.md:3]().
*   **Caught**: A mutant is "caught" if the mutated code compiles and the relevant test fails, indicating that the test successfully detected the introduced bug [tools/mutation/README.md:4]().
*   **Survivor**: A mutant that is "not caught" (either because it didn't compile or the test still passed). A survivor indicates either a test gap (the test needs to be improved) or a bad mutant (the introduced bug was not meaningful) [tools/mutation/README.md:5]().

Sources:
* [tools/mutation/README.md:3]()
* [tools/mutation/README.md:4]()
* [tools/mutation/README.md:5]()

## loopback rule

The "loopback rule" refers to specific URL validation logic that determines if a given URL points to the local machine (e.g., `localhost` or `127.0.0.1`). This rule is crucial for security, as it dictates whether `http` links are allowed (only if `allow_loopback` is true) and prevents private addresses from being accessed by untrusted links [crates/ai-media/src/url_rules.rs:28-29](). It also influences proxy behavior, ensuring that loopback requests do not use an external proxy [crates/ai-media/src/url_rules.rs:121-123]().

Sources:
* [crates/ai-media/src/url_rules.rs:28-29]()
* [crates/ai-media/src/url_rules.rs:121-123]()

## bounded response

A "bounded response" refers to the practice of limiting the size of data received from external sources, particularly for media downloads. The `MediaStore` ensures that downloaded media bodies are bounded to a maximum size (default 1 GiB) to prevent resource exhaustion or malicious large file transfers [crates/ai-media/src/store.rs:8]().

Sources:
* [crates/ai-media/src/store.rs:8]()

## feature catalogue

The "feature catalogue" (implemented in `craft-ai-features`) is a Wasm-safe collection of AI tools. It describes what each tool is, how it would appear, how it can run on a machine (including model files, their sizes, SHA-256 hashes, sources, and licenses), and what additional components a machine might need. This catalogue is a curated decision and is currently empty in the codebase [docs/STATUS.md:42-43]().

Sources:
* [docs/STATUS.md:42-43]()

## Natural Language to Code Entity Mapping

### Diagram: AI Client Lifecycle

```mermaid
graph TD
    subgraph "Application (Natural Language)"
        A[Declare AI Role] --> B(Check Status)
        B --> C{Is Role Available?}
        C -- Yes --> D(Plan Request)
        C -- No --> E(Show Unavailable Reason)
        D --> F{Needs Consent?}
        F -- Yes --> G(Show Consent Prompt)
        G --> H(Grant Consent)
        F -- No / H --> I(Start Job)
        I --> J(Poll Job Progress)
        J --> K(Receive Finished Job)
    end

    subgraph "Code Entities (craft-ai-client)"
        AiClient_standard[AiClient::standard()]
        Role_struct[Role struct]
        AiClient_status[AiClient::status(&Role)]
        RoleStatus_enum[RoleStatus::Unavailable]
        Request_new[Request::new()]
        AiClient_plan[AiClient::plan(&Role, Request)]
        Plan_struct[Plan struct]
        ConsentLedger_default[ConsentLedger::default()]
        Plan_needs_consent[Plan::needs_consent(&ConsentLedger)]
        ConsentLedger_grant[ConsentLedger::grant(Disclosure)]
        AiClient_start[AiClient::start(&Plan, &ConsentLedger)]
        Job_struct[Job struct]
        Job_poll[Job::poll()]
        Finished_struct[Finished struct]
    end

    A --> Role_struct
    Role_struct --> AiClient_status
    AiClient_status --> RoleStatus_enum
    B --> AiClient_status
    D --> AiClient_plan
    AiClient_plan --> Plan_struct
    F --> Plan_needs_consent
    G --> ConsentLedger_grant
    I --> AiClient_start
    AiClient_start --> Job_struct
    J --> Job_poll
    Job_poll --> Finished_struct
```
Sources:
* [crates/ai-client/src/lib.rs:10-33]()
* [crates/ai-client/src/lib.rs:60]()

### Diagram: Media Persistence Flow

```mermaid
graph TD
    subgraph "Provider Interaction (Natural Language)"
        A[Provider Returns Media Link] --> B(Client Polls Job)
        B --> C(Media Link Detected)
        C --> D(Attempt Local Save)
        D --> E{Save Successful?}
        E -- Yes --> F(Replace Link with File Handle)
        E -- No --> G(Keep Original Link)
        G --> H(Add Notice Event)
        F --> I(Job Continues)
        H --> I
    end

    subgraph "Code Entities (craft-ai-media)"
        Provider_trait[craft_ai_core::Provider trait]
        PersistingProvider_struct[PersistingProvider struct]
        PersistingProvider_poll[PersistingProvider::poll()]
        JobSnapshot_struct[craft_ai_core::JobSnapshot]
        Event_Output[Event::Output]
        Payload_Handle[Payload::Handle]
        PayloadHandle_struct[craft_ai_core::PayloadHandle]
        MediaStore_is_remote[MediaStore::is_remote(&PayloadHandle)]
        MediaStore_save[MediaStore::save(&PayloadHandle)]
        Payload_Handle_file[Payload::Handle (file:)]
        Event_Notice[Event::Notice]
    end

    Provider_trait -- wraps --> PersistingProvider_struct
    PersistingProvider_poll -- calls --> Provider_trait.poll()
    PersistingProvider_poll -- processes --> JobSnapshot_struct
    JobSnapshot_struct -- contains --> Event_Output
    Event_Output -- contains --> Payload_Handle
    Payload_Handle -- is --> PayloadHandle_struct
    PayloadHandle_struct -- checked by --> MediaStore_is_remote
    MediaStore_is_remote -- if remote --> MediaStore_save
    MediaStore_save -- success --> Payload_Handle_file
    MediaStore_save -- failure --> Event_Notice
```
Sources:
* [crates/ai-media/src/lib.rs:38-93]()
* [crates/ai-media/src/lib.rs:73-76]()
* [crates/ai-media/src/lib.rs:81-83]()
* [crates/ai-media/src/store.rs:107-112]()