<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 1 Overview · fetched 2026-11-16 -->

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

