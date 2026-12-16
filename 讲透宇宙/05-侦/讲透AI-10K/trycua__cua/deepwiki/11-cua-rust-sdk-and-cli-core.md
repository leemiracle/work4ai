<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 11 cua Rust SDK and CLI Core · fetched 2026-11-19 -->

# cua Rust SDK and CLI Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/openkoalabot-example-tauri/src-tauri/Cargo.lock](examples/openkoalabot-example-tauri/src-tauri/Cargo.lock)
- [examples/streaming/rust/Cargo.lock](examples/streaming/rust/Cargo.lock)
- [libs/cua/Cargo.lock](libs/cua/Cargo.lock)
- [libs/cua/crates/cua-cli/Cargo.toml](libs/cua/crates/cua-cli/Cargo.toml)
- [libs/cua/crates/cua-cli/jobs-runtime/cua/__init__.py](libs/cua/crates/cua-cli/jobs-runtime/cua/__init__.py)
- [libs/cua/crates/cua-cli/jobs-runtime/tests/test_cua.py](libs/cua/crates/cua-cli/jobs-runtime/tests/test_cua.py)
- [libs/cua/crates/cua-cluster/Cargo.toml](libs/cua/crates/cua-cluster/Cargo.toml)
- [libs/cua/crates/cua-cluster/src/batch.rs](libs/cua/crates/cua-cluster/src/batch.rs)
- [libs/cua/crates/cua-cluster/src/model.rs](libs/cua/crates/cua-cluster/src/model.rs)
- [libs/cua/crates/cua-daemon/Cargo.toml](libs/cua/crates/cua-daemon/Cargo.toml)
- [libs/cua/crates/cua-sdk/Cargo.toml](libs/cua/crates/cua-sdk/Cargo.toml)
- [libs/cua/crates/cua-snapshot-sync/Cargo.toml](libs/cua/crates/cua-snapshot-sync/Cargo.toml)
- [libs/cua/crates/cua-snapshot-sync/src/fallback.rs](libs/cua/crates/cua-snapshot-sync/src/fallback.rs)
- [libs/cua/crates/cua-spaces-cli/Cargo.toml](libs/cua/crates/cua-spaces-cli/Cargo.toml)
- [libs/cua/crates/cua-spaces-ffi/Cargo.toml](libs/cua/crates/cua-spaces-ffi/Cargo.toml)
- [libs/cua/crates/cua-spaces/Cargo.toml](libs/cua/crates/cua-spaces/Cargo.toml)
- [tests/e2e/cua-sdk/rust/Cargo.lock](tests/e2e/cua-sdk/rust/Cargo.lock)
- [tests/e2e/local-runtimes/Cargo.lock](tests/e2e/local-runtimes/Cargo.lock)

</details>



This page provides a high-level overview of the core Rust components within the `libs/cua` directory, which power the `cua` CLI, sandbox and Space management, language bindings, media streaming, teleport, and mesh networking. For detailed information on each sub-topic, please refer to the linked child pages.

## Core Crates and the cua CLI

The `libs/cua` directory contains the foundational Rust crates forming the backbone of the Cua platform workspace. These crates handle CLI command surfaces (`cua-cli`), programmatic APIs (`cua-sdk`), sandbox core logic (`cua-sandbox-core`), daemons (`cua-daemon`), host setup (`cua-host`), virtual machine management (`cua-vmm`), disks/images/volumes (`cua-disk`, `cua-image`, `cua-volume`), authentication (`cua-auth`), and logging/telemetry (`cua-logging`, `cua-telemetry`) [libs/cua/crates/cua-cli/Cargo.toml:1-121](), [libs/cua/crates/cua-sdk/Cargo.toml:1-126]().

Title: Bridging Natural Language CLI Actions to Rust Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        CLICommand["CLI Command Surface"]
        HostSetup["Host and Relay Setup Flow"]
    end

    subgraph CodeEntitySpace
        CuaCli["cua-cli binary (libs/cua/crates/cua-cli/src/main.rs)"]
        CuaSdk["cua-sdk crate (libs/cua/crates/cua-sdk/src/lib.rs)"]
        CuaHost["cua-host crate (libs/cua/crates/cua-host/src/host.rs)"]
        CuaDaemon["cua-daemon crate (libs/cua/crates/cua-daemon/src/lib.rs)"]
    end

    CLICommand --> CuaCli
    CuaCli --> CuaSdk
    HostSetup --> CuaHost
    CuaSdk --> CuaDaemon
```

For details, see [Core Crates and the cua CLI](#11.1).

Sources:
- `libs/cua/crates/cua-cli/Cargo.toml`
- `libs/cua/crates/cua-sdk/Cargo.toml`

## Language Bindings for the cua SDK

The `cua-sdk` crate uses UniFFI and bindgen to expose the core Rust SDK to Python, TypeScript, Swift, and Kotlin [libs/cua/crates/cua-sdk/Cargo.toml:1-126](). These generated bindings reside in language-specific directories like `libs/cua/{python,typescript,swift,kotlin}` and `libs/spaces-sdk-swift`, providing seamless cross-language access to Cua operations.

Title: Bridging Language Bindings to Code Entity Modules
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        LanguageBindings["Multi-language SDK Integration"]
        FFIGeneration["UniFFI and Bindgen Binding Generation"]
    end

    subgraph CodeEntitySpace
        CuaSdkLib["cua-sdk (libs/cua/crates/cua-sdk/src/lib.rs)"]
        SpacesFFI["cua-spaces-ffi (libs/cua/crates/cua-spaces-ffi/src/lib.rs)"]
        PythonBindings["Python Bindings (libs/cua/python)"]
        SwiftBindings["Swift SDK (libs/spaces-sdk-swift)"]
    end

    LanguageBindings --> CuaSdkLib
    FFIGeneration --> SpacesFFI
    SpacesFFI --> PythonBindings
    SpacesFFI --> SwiftBindings
```

For details, see [Language Bindings for the cua SDK](#11.2).

Sources:
- `libs/cua/crates/cua-sdk/Cargo.toml`

## Media Streaming Stack

The media streaming stack provides low-latency streaming capabilities using `cua-media-protocol`, encoders/decoders, and transports [libs/cua/crates/cua-sdk/Cargo.toml:28-29](). Clients like `cua-viewer` and `cua-spacesd-html5` consume streams secured via ticket-based authentication.

Title: Media Streaming Architecture Stack
```mermaid
graph TD
    subgraph StreamingPipeline
        Capture["Desktop Capture"] --> Protocol["cua-media-protocol"]
        Protocol --> Codec["cua-codec"]
        Codec --> Transport["cua-transport"]
        Transport --> Server["cua-spacesd-server"]
    end
    Server --> Client["cua-client (Rust, Swift, Kotlin, Python, TS)"]
```

For details, see [Media Streaming Stack](#11.3).

Sources:
- `libs/cua/crates/cua-sdk/Cargo.toml`

## Teleport, Keyvault and Mesh

Teleport and keyvault subsystems handle migrating authenticated browser sessions, extracting chromium storage credentials, and managing secure key vaults. Peer networking is powered by `cua-mesh` node and engine components [libs/cua/crates/cua-spaces/Cargo.toml:80-81]().

Title: Teleport Keyvault and Mesh Integration
```mermaid
graph TD
    subgraph TeleportMesh
        Teleport["cua-teleport"] --> Keyvault["cua-keyvault"]
        Keyvault --> ChromiumStorage["cua-chromium-storage"]
        Mesh["cua-mesh node/engine"] --> Spaces["cua-spaces"]
    end
```

For details, see [Teleport, Keyvault and Mesh](#11.4).

Sources:
- `libs/cua/crates/cua-spaces/Cargo.toml`

## Durable Agents and Agent Setup

Durable agents run under `cua-agents` and the Agent Control Protocol (ACP) runner, supported by `cua-agent-threads`, `cua-agent-setup`, and cluster coordination pools [libs/cua/crates/cua-spaces/Cargo.toml:41-42]().

Title: Durable Agents and Cluster Coordination
```mermaid
graph TD
    subgraph AgentSystem
        Agents["cua-agents ACP Runner"] --> Threads["cua-agent-threads"]
        Agents --> Setup["cua-agent-setup Connectors"]
        Cluster["cua-spaces-cluster Coordinator"] --> Pools["Worker Pools"]
    end
```

For details, see [Durable Agents and Agent Setup](#11.5).

Sources:
- `libs/cua/crates/cua-spaces/Cargo.toml`

---

