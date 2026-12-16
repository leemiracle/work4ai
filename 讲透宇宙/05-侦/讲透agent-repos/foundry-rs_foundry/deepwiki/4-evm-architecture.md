<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 4 EVM Architecture · fetched 2026-11-19 -->

# EVM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cheatcodes/Cargo.toml](crates/cheatcodes/Cargo.toml)
- [crates/cheatcodes/assets/cheatcodes.json](crates/cheatcodes/assets/cheatcodes.json)
- [crates/cheatcodes/assets/cheatcodes.schema.json](crates/cheatcodes/assets/cheatcodes.schema.json)
- [crates/cheatcodes/spec/src/cheatcode.rs](crates/cheatcodes/spec/src/cheatcode.rs)
- [crates/cheatcodes/spec/src/vm.rs](crates/cheatcodes/spec/src/vm.rs)
- [crates/cheatcodes/src/crypto.rs](crates/cheatcodes/src/crypto.rs)
- [crates/cheatcodes/src/evm.rs](crates/cheatcodes/src/evm.rs)
- [crates/cheatcodes/src/evm/mock.rs](crates/cheatcodes/src/evm/mock.rs)
- [crates/cheatcodes/src/evm/prank.rs](crates/cheatcodes/src/evm/prank.rs)
- [crates/cheatcodes/src/fs.rs](crates/cheatcodes/src/fs.rs)
- [crates/cheatcodes/src/inspector.rs](crates/cheatcodes/src/inspector.rs)
- [crates/cheatcodes/src/script.rs](crates/cheatcodes/src/script.rs)
- [crates/cheatcodes/src/utils.rs](crates/cheatcodes/src/utils.rs)
- [crates/evm/core/Cargo.toml](crates/evm/core/Cargo.toml)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/core/src/fork/multi.rs](crates/evm/core/src/fork/multi.rs)
- [crates/evm/core/src/lib.rs](crates/evm/core/src/lib.rs)
- [crates/evm/core/src/opts.rs](crates/evm/core/src/opts.rs)
- [crates/evm/evm/Cargo.toml](crates/evm/evm/Cargo.toml)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/evm/src/lib.rs](crates/evm/evm/src/lib.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



Foundry's EVM architecture is built on **revm**, a high-performance Rust implementation of the Ethereum Virtual Machine. The architecture consists of three primary components: the **Backend** (state management), the **Executor** (transaction orchestration), and the **InspectorStack** (observation and modification). These components work together to provide a complete EVM simulation environment for testing, scripting, and local node services.

## Architecture Overview

Foundry abstracts the standard REVM execution flow to support advanced features like forking, cheatcodes, and persistent state across test runs. It leverages the `alloy-evm` and `revm` ecosystems to provide a flexible, network-agnostic execution layer through the `FoundryEvmNetwork` trait.

**Component Interaction Diagram**
```mermaid
graph TB
    Executor["Executor<br/>(crates/evm/evm/src/executors/mod.rs)"]
    Backend["Backend<br/>(crates/evm/core/src/backend/mod.rs)"]
    InspectorStack["InspectorStack<br/>(crates/evm/evm/src/inspectors/stack.rs)"]
    REVM["revm Engine"]
    
    Executor -->|"backend: Backend"| Backend
    Executor -->|"inspector: InspectorStack"| InspectorStack
    Executor -->|"calls transact"| REVM
    REVM -->|"queries state"| Backend
    REVM -->|"triggers hooks"| InspectorStack
    
    Backend -->|"implements"| DatabaseExt["DatabaseExt trait"]
    InspectorStack -->|"implements"| Inspector["revm::Inspector trait"]
```

Sources: [crates/evm/evm/src/executors/mod.rs:92-139](), [crates/evm/core/src/backend/mod.rs:82-115](), [crates/evm/evm/src/inspectors/stack.rs:27-41]()

## Core Components

The architecture is composed of these primary entities:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Executor** | `Executor` | Orchestrates transaction calls, deployments, and test setups. |
| **Backend** | `Backend` | Manages the underlying database, forking state, and snapshots. |
| **InspectorStack** | `InspectorStack` | A collection of `revm::Inspector` implementations (Cheatcodes, Tracing, etc.). |
| **FoundryEvm** | `FoundryEvm` | A wrapper around the `revm::Evm` instance configured with Foundry's stack. |
| **FoundryEvmNetwork** | `FoundryEvmNetwork` | Trait defining network-specific types (Spec, Block, Tx) and factories. |

Sources: [crates/evm/evm/src/executors/mod.rs:92-108](), [crates/evm/core/src/backend/mod.rs:1-15](), [crates/evm/evm/src/inspectors/stack.rs:27-41](), [crates/evm/core/src/backend/in_memory_db.rs:51-51](), [crates/evm/core/src/backend/mod.rs:7-9]()

## Executor: Transaction Orchestration

The `Executor` is the high-level entry point for all EVM interactions. It wraps a `Backend` and an `InspectorStack` to execute transactions against a specific `EvmEnv` (block and configuration environment).

- **Deployment**: Uses `deploy()` to put contracts on chain, handling constructor arguments and salt for CREATE2.
- **Testing**: Uses `setup()` to initialize test contracts and `transact()` to execute test functions.
- **Raw Execution**: `call_raw()` and `transact_raw()` allow executing arbitrary calldata without high-level ABI encoding.

For details, see [Executor & Backend](#4.1).

Sources: [crates/evm/evm/src/executors/mod.rs:441-453](), [crates/evm/evm/src/executors/mod.rs:538-559]()

## Backend: State & Forking

The `Backend` acts as the `revm::Database`. It manages state transitions and provides the `DatabaseExt` interface for Foundry-specific state manipulations.

- **Forking**: Supports multiple remote RPC forks via `MultiFork`. It can swap between forks mid-execution using `select_fork` [crates/evm/core/src/backend/mod.rs:177-183]().
- **Snapshots**: Captures the entire state of the DB and `JournaledState` to allow reverting to a previous point in time via `snapshot_state` and `revert_state` [crates/evm/core/src/backend/mod.rs:91-116]().
- **Persistence**: Tracks "persistent accounts" that survive fork swaps, essential for shared state in multi-chain tests [crates/evm/core/src/backend/mod.rs:68-70]().
- **Optimization**: Uses `CowBackend` (Clone-on-Write) during fuzzing to share a base state across thousands of iterations without expensive re-allocations [crates/evm/core/src/backend/cow.rs:39-47]().

For details, see [Forking System](#4.2).

Sources: [crates/evm/core/src/backend/mod.rs:82-135](), [crates/evm/core/src/backend/cow.rs:48-56](), [crates/evm/core/src/backend/snapshot.rs:1-15]()

## Inspector System

Foundry uses an `InspectorStack` to hook into the EVM's execution loop. This allows for observation (tracing, logging) and modification (cheatcodes).

- **Cheatcodes**: The `Cheatcodes` inspector intercepts calls to the `CHEATCODE_ADDRESS` (`0x7109...`) to perform environment surgery (e.g., `warp`, `roll`, `prank`) [crates/cheatcodes/src/inspector.rs:35-45]().
- **Tracing**: The `TracingInspector` records every opcode execution and call frame into a `CallTraceArena` [crates/evm/evm/src/inspectors/stack.rs:26-26]().
- **Coverage**: The `LineCoverageCollector` tracks program counter (PC) hits to map execution back to source code lines [crates/evm/evm/src/inspectors/stack.rs:73-74]().
- **Fuzzer**: Integrated into the stack to provide randomness and state validation during property-based tests [crates/evm/evm/src/inspectors/stack.rs:64-65]().

For details, see [Inspector System](#4.3).

Sources: [crates/evm/evm/src/inspectors/stack.rs:47-89](), [crates/evm/evm/src/inspectors/stack.rs:112-212]()

## Transaction Processing

Transactions enter the system through builders that resolve senders, gas prices, and chain-specific requirements (like EIP-1559 or EIP-4844 blobs).

- **Transaction Construction**: `CastTxBuilder` constructs transaction envelopes based on specified types (legacy, EIP-1559, blob) [crates/cheatcodes/src/inspector.rs:23-29]().
- **Authorization**: Supports EIP-7702 delegation through `attachDelegation` and `signDelegation` cheatcodes [crates/cheatcodes/src/script.rs:42-96]().

For details, see [Transaction Processing](#4.4).

Sources: [crates/cheatcodes/src/evm.rs:1-12](), [crates/cheatcodes/src/script.rs:98-165]()

## EVM Construction Pipeline

The following diagram bridges the high-level logic to the specific code entities used to build a functional EVM instance.

**Foundry EVM Construction**
```mermaid
flowchart TD
    Init["Executor::new(backend, env)"]
    BuildStack["InspectorStackBuilder::build()"]
    
    subgraph Construction ["FoundryEvmFactory::create_foundry_evm"]
        CreateFactory["FEN::EvmFactory::create_foundry_evm_with_inspector"]
        WrapContext["FoundryContextFor<'db, FEN>"]
        Inject["NetworkConfigs::inject_precompiles"]
    end
    
    Init --> BuildStack
    BuildStack --> Construction
    Construction --> FinalEvm["revm::Evm&lt;'db, I, DB&gt;"]
```

Sources: [crates/evm/evm/src/inspectors/stack.rs:112-212](), [crates/cheatcodes/src/inspector.rs:170-185](), [crates/evm/core/src/backend/mod.rs:82-85]()

## Sub-pages
- [Executor & Backend](#4.1) — Backend state management, snapshots, and Executor execution methods.
- [Forking System](#4.2) — Multi-forking, `ForkedDatabase`, and remote RPC state management.
- [Inspector System](#4.3) — `InspectorStack`, cheatcode interception, and tracing.
- [Transaction Processing](#4.4) — Transaction flow, EIP-7702 delegations, and Anvil mining.
- [Custom Networks & Hardforks](#4.5) — `FoundryEvmNetwork` trait and network-specific precompiles.

---

