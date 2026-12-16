<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/anvil/Cargo.toml](crates/anvil/Cargo.toml)
- [crates/anvil/core/Cargo.toml](crates/anvil/core/Cargo.toml)
- [crates/anvil/core/src/eth/mod.rs](crates/anvil/core/src/eth/mod.rs)
- [crates/anvil/core/src/eth/serde_helpers.rs](crates/anvil/core/src/eth/serde_helpers.rs)
- [crates/anvil/core/src/eth/transaction/mod.rs](crates/anvil/core/src/eth/transaction/mod.rs)
- [crates/anvil/core/src/types.rs](crates/anvil/core/src/types.rs)
- [crates/anvil/src/cmd.rs](crates/anvil/src/cmd.rs)
- [crates/anvil/src/config.rs](crates/anvil/src/config.rs)
- [crates/anvil/src/eth/api.rs](crates/anvil/src/eth/api.rs)
- [crates/anvil/src/eth/backend/executor.rs](crates/anvil/src/eth/backend/executor.rs)
- [crates/anvil/src/eth/backend/fork.rs](crates/anvil/src/eth/backend/fork.rs)
- [crates/anvil/src/eth/backend/mem/mod.rs](crates/anvil/src/eth/backend/mem/mod.rs)
- [crates/anvil/src/eth/backend/mem/storage.rs](crates/anvil/src/eth/backend/mem/storage.rs)
- [crates/anvil/src/eth/sign.rs](crates/anvil/src/eth/sign.rs)
- [crates/anvil/src/lib.rs](crates/anvil/src/lib.rs)
- [crates/anvil/tests/it/anvil_api.rs](crates/anvil/tests/it/anvil_api.rs)
- [crates/anvil/tests/it/api.rs](crates/anvil/tests/it/api.rs)
- [crates/anvil/tests/it/fork.rs](crates/anvil/tests/it/fork.rs)
- [crates/anvil/tests/it/traces.rs](crates/anvil/tests/it/traces.rs)
- [crates/anvil/tests/it/transaction.rs](crates/anvil/tests/it/transaction.rs)
- [crates/cast/Cargo.toml](crates/cast/Cargo.toml)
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
- [crates/chisel/Cargo.toml](crates/chisel/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/transactions/builder.rs](crates/common/src/transactions/builder.rs)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/config/src/endpoints.rs](crates/config/src/endpoints.rs)
- [crates/config/src/etherscan.rs](crates/config/src/etherscan.rs)
- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/core/src/backend/cow.rs](crates/evm/core/src/backend/cow.rs)
- [crates/evm/core/src/backend/mod.rs](crates/evm/core/src/backend/mod.rs)
- [crates/evm/core/src/backend/snapshot.rs](crates/evm/core/src/backend/snapshot.rs)
- [crates/evm/core/src/fork/database.rs](crates/evm/core/src/fork/database.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/evm/src/inspectors/stack.rs](crates/evm/evm/src/inspectors/stack.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/evm/symbolic/README.md](crates/evm/symbolic/README.md)
- [crates/evm/symbolic/src/executor/calls.rs](crates/evm/symbolic/src/executor/calls.rs)
- [crates/evm/symbolic/src/executor/cheatcodes.rs](crates/evm/symbolic/src/executor/cheatcodes.rs)
- [crates/evm/symbolic/src/runtime/cheatcodes.rs](crates/evm/symbolic/src/runtime/cheatcodes.rs)
- [crates/evm/symbolic/src/runtime/expressions.rs](crates/evm/symbolic/src/runtime/expressions.rs)
- [crates/evm/symbolic/src/tests.rs](crates/evm/symbolic/src/tests.rs)
- [crates/forge/Cargo.toml](crates/forge/Cargo.toml)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs](crates/forge/tests/cli/test_cmd/symbolic_false_pass_prevention.rs)
- [crates/lint/README.md](crates/lint/README.md)
- [crates/lint/docs/non-reentrant-not-first.md](crates/lint/docs/non-reentrant-not-first.md)
- [crates/lint/docs/tautological-compare.md](crates/lint/docs/tautological-compare.md)
- [crates/lint/src/sol/med/mod.rs](crates/lint/src/sol/med/mod.rs)
- [crates/lint/src/sol/med/non_reentrant_not_first.rs](crates/lint/src/sol/med/non_reentrant_not_first.rs)
- [crates/lint/src/sol/med/tautological_compare.rs](crates/lint/src/sol/med/tautological_compare.rs)
- [crates/lint/testdata/NonReentrantNotFirst.sol](crates/lint/testdata/NonReentrantNotFirst.sol)
- [crates/lint/testdata/NonReentrantNotFirst.stderr](crates/lint/testdata/NonReentrantNotFirst.stderr)
- [crates/lint/testdata/TautologicalCompare.sol](crates/lint/testdata/TautologicalCompare.sol)
- [crates/script-sequence/src/transaction.rs](crates/script-sequence/src/transaction.rs)
- [crates/script/Cargo.toml](crates/script/Cargo.toml)
- [crates/script/src/broadcast.rs](crates/script/src/broadcast.rs)
- [crates/script/src/build.rs](crates/script/src/build.rs)
- [crates/script/src/execute.rs](crates/script/src/execute.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/runner.rs](crates/script/src/runner.rs)
- [crates/script/src/simulate.rs](crates/script/src/simulate.rs)
- [crates/script/src/transaction.rs](crates/script/src/transaction.rs)
- [testdata/utils/Vm.sol](testdata/utils/Vm.sol)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, jargon, and domain concepts used throughout the Foundry repository.

## Core Domain Terms

### Anvil Backend
The core state management and block production engine for the Anvil development node. It implements the `revm::Database` and manages the transition between mined blocks and the pending state.

*   **Implementation**: Located in `crates/anvil/src/eth/backend/mem/mod.rs`.
*   **Key Entity**: `Backend<N: Network>` which holds the `BlockchainStorage` and `Pool`.
*   **Data Flow**: Transactions from the `Pool` are processed by the `Miner`, which interacts with the `Backend` to commit new states to the `Blockchain`.

**Anvil Backend Architecture**
```mermaid
graph TD
    subgraph "Anvil Node"
        API["EthApi (crates/anvil/src/eth/api.rs)"]
        Pool["Pool (crates/anvil/src/eth/pool/mod.rs)"]
        Backend["Backend (crates/anvil/src/eth/backend/mem/mod.rs)"]
        Miner["Miner (crates/anvil/src/eth/miner/mod.rs)"]
        DB["AnvilCacheDB / StateDb"]
    end

    API -->|submit_transaction| Pool
    Miner -->|request_txs| Pool
    Miner -->|execute| Backend
    Backend -->|commit_state| DB
```
Sources: [crates/anvil/src/eth/backend/mem/mod.rs:182-183](), [crates/anvil/src/eth/api.rs:116-145]()

### Cheatcodes
Special instructions intercepted by the Foundry EVM inspectors that allow developers to manipulate the state of the blockchain, environment, or filesystem during tests and scripts.

*   **Address**: All cheatcodes are triggered by calling the magic address `0x7109709ECfa91a80626fF3989D68f67F5b1DD12D`, defined as `CHEATCODE_ADDRESS`.
*   **Dispatcher**: The `Cheatcodes` inspector implements `revm::Inspector`. When a call to the `CHEATCODE_ADDRESS` is detected, it dispatches the call to the appropriate Rust handler in `crates/cheatcodes/src/inspector.rs`.
*   **Context**: Handlers use `CheatsCtxt` to access the EVM environment and database.

Sources: [crates/cheatcodes/src/inspector.rs:1-40](), [crates/cheatcodes/spec/src/vm.rs:18-21](), [crates/evm/core/src/backend/mod.rs:5-5]()

### Inspector Stack
A composite structure that allows multiple `revm::Inspector` implementations to run concurrently during a single EVM execution.

*   **Logic**: The `InspectorStack` iterates through its registered inspectors (Tracing, Cheatcodes, Coverage, Fuzzer, etc.) and calls the corresponding hook (e.g., `step`, `call`) on each.
*   **Builder**: `InspectorStackBuilder` is used to configure which features are active (e.g., `trace_mode`, `line_coverage`).

Sources: [crates/evm/evm/src/inspectors/stack.rs:49-89](), [crates/evm/evm/src/inspectors/stack.rs:112-212]()

### Tempo Network
A specialized Layer-2 network integration within Foundry that supports account abstraction, sponsored transactions, and 2D nonces.

*   **Implementation**: Integration points exist in `AnvilStorageProvider` and `TempoEvmNetwork`.
*   **Key Entity**: `TempoOpts` and `TempoHardfork` manage network-specific behaviors like `TIP-20` fee tokens.

Sources: [crates/anvil/src/eth/backend/mem/mod.rs:22-22](), [crates/script/src/lib.rs:31-31](), [crates/anvil/src/config.rs:63-66]()

## Technical Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BC** | Broadcast. Usually refers to `vm.broadcast()` or the scripting broadcast logic. | [crates/cheatcodes/src/inspector.rs:12-12]() |
| **ForkId** | A unique identifier for a remote RPC state fork. | [crates/evm/core/src/backend/mod.rs:60-61]() |
| **Journal** | The `revm` state journal tracking account changes for reverts. | [crates/evm/core/src/backend/mod.rs:79-79]() |
| **PC** | Program Counter. Used extensively in `Coverage` and `Debugger`. | [crates/evm/evm/src/inspectors/stack.rs:163-165]() |
| **Prank** | Overriding `msg.sender` for the next call. | [crates/cheatcodes/src/evm/prank.rs:1-10]() |
| **REVM** | The Rust EVM implementation used as the execution engine. | [Cargo.toml:199-211]() |
| **Invariant** | A property that must hold true throughout a fuzzing campaign. | [crates/evm/evm/src/executors/invariant/mod.rs:32-37]() |

## Codebase Entities

### `Config`
The central configuration object for all Foundry tools, assembled from `foundry.toml`, environment variables, and CLI arguments using the `Figment` library.

*   **Profiles**: Supports multiple profiles (e.g., `default`, `ci`).
*   **Fields**: Includes `rpc_endpoints`, `etherscan`, and tool-specific settings like `fuzz` or `invariant`.

Sources: [crates/config/Cargo.toml:1-5](), [crates/anvil/src/config.rs:100-185]()

### `DatabaseExt`
An extension trait for `revm::Database` that adds Foundry-specific capabilities like state snapshotting and fork management.

*   **Key Methods**: `snapshot_state`, `revert_state`, `create_fork`, `select_fork`.
*   **Implementations**: `FoundryEvmInMemoryDB`, `ForkDB` (CacheDB over SharedBackend).

Sources: [crates/evm/core/src/backend/mod.rs:83-117](), [crates/evm/core/src/backend/mod.rs:159-185]()

### `ScriptRunner`
The orchestration engine for `forge script`. It handles the transition through preprocessed, compiled, and executed states.

*   **Execution**: Uses `ScriptRunner::run` to execute the script in a configured EVM.
*   **Persistence**: Manages `ScriptSequence` for broadcasting and verification.

Sources: [crates/script/src/lib.rs:15-15](), [crates/script/src/runner.rs:1-10]()

## System Mappings

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        C1["'I want to change the block timestamp'"]
        C2["'I want to see the call trace'"]
        C3["'I want to fork Mainnet'"]
        C4["'I want to run a script'"]
    end

    subgraph "Code Entity Space"
        E1["Vm::warp (crates/cheatcodes/spec/src/vm.rs)"]
        E2["TracingInspector (crates/evm/evm/src/inspectors/stack.rs)"]
        E3["MultiFork (crates/evm/core/src/backend/mod.rs)"]
        E4["ScriptRunner (crates/script/src/runner.rs)"]
    end

    C1 -.->|Implemented by| E1
    C2 -.->|Collected by| E2
    C3 -.->|Managed by| E3
    C4 -.->|Executed by| E4
```
Sources: [crates/cheatcodes/spec/src/vm.rs:21-25](), [crates/evm/evm/src/inspectors/stack.rs:1-5](), [crates/evm/core/src/backend/mod.rs:10-10](), [crates/script/src/runner.rs:1-10]()

**Config Resolution Flow**
```mermaid
graph TD
    subgraph "Provider Layer"
        TOML["foundry.toml (crates/config/Cargo.toml)"]
        ENV["Env Vars (foundry-config)"]
        CLI["CLI Flags (crates/cli/Cargo.toml)"]
    end

    subgraph "Figment Engine"
        Merge["Figment::merge"]
        Extract["Figment::extract::<Config>"]
    end

    subgraph "Resolved Entity"
        ConfigObj["Config Struct (crates/config/src/lib.rs)"]
    end

    TOML --> Merge
    ENV --> Merge
    CLI --> Merge
    Merge --> Extract
    Extract --> ConfigObj
```
Sources: [crates/config/Cargo.toml:1-15](), [crates/anvil/src/config.rs:36-45]()