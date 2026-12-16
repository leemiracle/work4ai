<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 4 Loadable Modules & the tiny* Vendor Libraries · fetched 2026-11-19 -->

# Loadable Modules & the tiny* Vendor Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/openhuman-core/src/agent/harness/session/transcript/jsonl.rs](crates/openhuman-core/src/agent/harness/session/transcript/jsonl.rs)
- [crates/openhuman-core/src/agent/tinyagents/turn_runner.rs](crates/openhuman-core/src/agent/tinyagents/turn_runner.rs)
- [crates/openhuman-core/src/integrations/composio/catalog_tests.rs](crates/openhuman-core/src/integrations/composio/catalog_tests.rs)
- [crates/openhuman-core/src/integrations/composio/tools_tests.rs](crates/openhuman-core/src/integrations/composio/tools_tests.rs)
- [crates/openhuman-core/src/mcp/registry/schemas/setup_handlers.rs](crates/openhuman-core/src/mcp/registry/schemas/setup_handlers.rs)
- [crates/openhuman-core/src/memory/guard/families/types.rs](crates/openhuman-core/src/memory/guard/families/types.rs)
- [crates/openhuman-core/src/memory/guard/test_support/fixtures.rs](crates/openhuman-core/src/memory/guard/test_support/fixtures.rs)
- [crates/openhuman-core/src/memory/sources/rpc_tests.rs](crates/openhuman-core/src/memory/sources/rpc_tests.rs)
- [crates/openhuman-core/src/memory/sync/composio/bus_tests.rs](crates/openhuman-core/src/memory/sync/composio/bus_tests.rs)
- [crates/openhuman-core/src/modules/memory/provider.rs](crates/openhuman-core/src/modules/memory/provider.rs)
- [crates/openhuman-core/src/search/tools/tavily/extract_tool.rs](crates/openhuman-core/src/search/tools/tavily/extract_tool.rs)
- [crates/openhuman-core/src/search/tools/tavily/search_tool.rs](crates/openhuman-core/src/search/tools/tavily/search_tool.rs)
- [crates/openhuman-core/src/security/policy/policy_command/classification.rs](crates/openhuman-core/src/security/policy/policy_command/classification.rs)
- [crates/openhuman-core/src/voice/realtime_harness/agent.rs](crates/openhuman-core/src/voice/realtime_harness/agent.rs)

</details>



OpenHuman implements a pluggable native-module architecture that decouples heavy domain logic—such as vector memory engines, agent execution harnesses, workflow engines, and cryptographic wallets—from the core application shell. These domains are compiled as dynamic shared libraries (`.cdylib`) and loaded securely at runtime via a high-performance synchronous inter-module binary ABI called `tinybus`.

For a comprehensive breakdown of the core mechanics, refer to the child pages:
- **Module Host, Registry & Admission**: See [Module Host, Registry & Admission](#4.1) for details on the `ModuleRecord` registry, platform asset selection, `ModuleHost` broker, runtime isolation, and resolution slots (`[crates/openhuman-core/src/modules/memory/provider.rs:1-68]()`).
- **Vendored tiny* Libraries & Bus Contracts**: See [Vendored tiny* Libraries & Bus Contracts](#4.2) for details on the `vendor/` submodules (`[.gitmodules:1-53]()`) and their synchronous bus contracts.

---

## Architecture Overview

The core application engine acts as a host broker, managing the download, cache verification, cryptographic digest pinning, and dynamic instantiation of module libraries. When domains (e.g., `tinymemory`, `tinyagents`) are invoked, requests traverse the type-safe `tinybus` contract boundaries.

```mermaid
graph TD
    subgraph OpenHumanCore ["OpenHuman Core (crates/openhuman-core)"]
        CoreBuilder["CoreBuilder / ServiceSet"]
        ModuleHost["ModuleHost Broker"]
        MemoryBinding["MemoryBinding / ModuleMemoryProvider"]
    end

    subgraph BinaryABI ["Inter-Module Communication"]
        TinyBus["tinybus ABI Contract"]
    end

    subgraph VendorModules ["Vendored tiny* Submodules (.cdylib)"]
        TinyMemory["tinymemory"]
        TinyAgents["tinyagents"]
        TinyWallet["tinywallet"]
    end

    CoreBuilder --> ModuleHost
    ModuleHost -->|Digest Verification| TinyBus
    ModuleMemoryProvider -->|RPC / Bus Calls| TinyMemory
    TinyBus --> TinyMemory
    TinyBus --> TinyAgents
    TinyBus --> TinyWallet

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: `[.gitmodules:1-53]()`, `[crates/openhuman-core/src/modules/memory/provider.rs:1-68]()`*

---

## 4.1. Module Host, Registry & Admission

The module hosting subsystem (`crates/openhuman-core/src/modules`) manages the lifecycle of native modules. It handles:
- **Registry & Digests**: Maintaining `ModuleRecord` entries that pair module identifiers with platform-specific cryptographic digests and download URLs.
- **Resolution & Admission**: Verifying binary integrity via `ensure_loaded`, enforcing configuration policies (`[crates/openhuman-core/src/modules/memory/provider.rs:36-57]()`), and handling loading timeouts or fallback behavior.
- **Dedicated Runtime**: Isolating module execution in dedicated worker threads and handling host halves for domains like documents, wallet, and voice.

For full technical specifications, configuration options, and RPC namespace integrations, see [Module Host, Registry & Admission](#4.1).

*Sources: `[crates/openhuman-core/src/modules/memory/provider.rs:1-185]()`*

---

## 4.2. Vendored tiny* Libraries & Bus Contracts

The OpenHuman workspace relies on a collection of vendored git submodules located under the `vendor/` directory (`[.gitmodules:1-53]()`). These repositories provide decoupled subsystems and their corresponding synchronous bus contract crates:

```mermaid
graph LR
    subgraph VendorDirectory ["vendor/ Submodules"]
        TM["tinymemory"]
        TA["tinyagents"]
        TF["tinyflows"]
        TC["tinychannels"]
        TW["tinywallet"]
        TJ["tinyjuice"]
        TMCP["tinymcp"]
        TD["tinydocs"]
        TR["tinyruntime"]
        TV["tinyvoice"]
        TH["tinyhosts"]
        TB["tinybus"]
        TSDK["tinyhumans-sdk"]
    end

    subgraph Contracts ["Bus & SDK Contracts"]
        TB --> TM
        TB --> TA
        TSDK --> TF
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: `[.gitmodules:1-53]()`*

Each submodule is strictly pinned to ensure version monotonicity across builds. Submodule synchronization scripts validate commit hashes and prevent drift between the main repository and vendored dependencies.

For a complete breakdown of each vendor submodule's API surface and bus contract implementation, see [Vendored tiny* Libraries & Bus Contracts](#4.2).

*Sources: `[.gitmodules:1-53]()`*

---

