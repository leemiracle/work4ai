<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 3 Testing Framework · fetched 2026-11-19 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/fuzz.rs](crates/config/src/fuzz.rs)
- [crates/config/src/invariant.rs](crates/config/src/invariant.rs)
- [crates/evm/evm/src/executors/corpus.rs](crates/evm/evm/src/executors/corpus.rs)
- [crates/evm/evm/src/executors/fuzz/mod.rs](crates/evm/evm/src/executors/fuzz/mod.rs)
- [crates/evm/evm/src/executors/invariant/error.rs](crates/evm/evm/src/executors/invariant/error.rs)
- [crates/evm/evm/src/executors/invariant/mod.rs](crates/evm/evm/src/executors/invariant/mod.rs)
- [crates/evm/evm/src/executors/invariant/replay.rs](crates/evm/evm/src/executors/invariant/replay.rs)
- [crates/evm/evm/src/executors/invariant/result.rs](crates/evm/evm/src/executors/invariant/result.rs)
- [crates/evm/evm/src/executors/invariant/shrink.rs](crates/evm/evm/src/executors/invariant/shrink.rs)
- [crates/evm/evm/src/executors/mod.rs](crates/evm/evm/src/executors/mod.rs)
- [crates/evm/fuzz/src/lib.rs](crates/evm/fuzz/src/lib.rs)
- [crates/forge/src/cmd/test/mod.rs](crates/forge/src/cmd/test/mod.rs)
- [crates/forge/src/multi_runner.rs](crates/forge/src/multi_runner.rs)
- [crates/forge/src/result.rs](crates/forge/src/result.rs)
- [crates/forge/src/runner.rs](crates/forge/src/runner.rs)
- [crates/forge/tests/cli/test_cmd/invariant/common.rs](crates/forge/tests/cli/test_cmd/invariant/common.rs)
- [crates/forge/tests/cli/test_cmd/invariant/handler.rs](crates/forge/tests/cli/test_cmd/invariant/handler.rs)
- [crates/forge/tests/cli/test_cmd/invariant/mod.rs](crates/forge/tests/cli/test_cmd/invariant/mod.rs)
- [crates/forge/tests/cli/test_cmd/invariant/storage.rs](crates/forge/tests/cli/test_cmd/invariant/storage.rs)
- [crates/forge/tests/cli/test_cmd/invariant/target.rs](crates/forge/tests/cli/test_cmd/invariant/target.rs)
- [crates/forge/tests/cli/test_cmd/mod.rs](crates/forge/tests/cli/test_cmd/mod.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_invariant.rs](crates/forge/tests/cli/test_cmd/symbolic_invariant.rs)
- [crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs](crates/forge/tests/cli/test_cmd/symbolic_parity/crytic.rs)
- [crates/forge/tests/fixtures/invariant_traces.svg](crates/forge/tests/fixtures/invariant_traces.svg)

</details>



This page provides a conceptual overview of Foundry's testing framework: how `forge test` discovers contracts, deploys them, and runs test functions — including unit tests, fuzz tests, invariant tests, symbolic tests, and mutation tests — and how cheatcodes, tracing, and coverage integrate into that execution flow.

For details on specific subsystems, see these child pages:
- [Test Runner](#3.1) — `MultiContractRunner` and `ContractRunner` internals, test discovery, filtering, and parallel execution.
- [Cheatcodes](#3.2) — the `Vm` interface, `CHEATCODE_ADDRESS` interception, cheatcode dispatch, and major cheatcode categories.
- [Fuzzing & Invariant Testing](#3.3) — `FuzzedExecutor`, `InvariantExecutor`, corpus management, parallel fuzzing workers, shrinking and replay.
- [Symbolic Testing](#3.4) — `forge test --symbolic`, symbolic execution engine, SMT solver integration, path exploration strategies.
- [Mutation Testing](#3.5) — `forge test --mutate`, mutation orchestrator and handlers, parallel runners, caching and reporting.
- [Coverage Analysis](#3.6) — end-to-end source AST analysis, coverage item kinds, bytecode mapping, and reports (LCOV, summary).
- [Scripting](#3.7) — `forge script` execution pipeline, broadcastable transactions, multi-chain support, and deployment verification.
- [Tracing & Debugging](#3.8) — trace decoding, call trace arenas, trace identifiers, interactive TUI debugger.

---

## Overview

Foundry's testing framework primarily lives in Rust crates `forge` and `evm`. It treats Solidity test contracts like standard contracts, discovered from compiled project output. Tests are Solidity functions whose names follow conventions (e.g., prefixed with `test`, `fuzz`, `invariant`, or `check`).

At runtime, Forge:

- Deploys contracts into an in-process EVM implemented by `revm`.
- Executes each test function according to its test kind:
  - Unit tests: simple calls that should pass or fail.
  - Fuzz tests: parameterized calls executed repeatedly with randomized inputs.
  - Invariant tests: sequences of random calls to stress check invariant functions.
  - Symbolic tests: SMT-based analysis to prove properties or find counterexamples.
  - Mutation tests: systematic source mutations to verify test robustness.

Special executors wrap the EVM to enable fuzzing, invariant testing, symbolic execution, or mutation analysis, incorporating cheatcodes for enhanced test control and intercepting state changes or logging events.

---

## Test Discovery and Contract Filtering

Forge collects all compiled contracts as `DeployableContracts` — a mapping from artifact IDs to contracts with their ABIs and bytecode. The `MultiContractRunner` is responsible for discovering, filtering, and running tests from these contracts.

Filtering criteria:

| Filter Type                  | Config Field        | CLI Flag                          |
|------------------------------|---------------------|----------------------------------|
| Test function name regex      | `test_pattern`      | `--match-test` / `--no-match-test` |
| Contract name regex           | `contract_pattern`  | `--match-contract` / `--no-match-contract` |
| Source file glob pattern      | `path_pattern`      | `--match-path` / `--no-match-path` |

Matching contracts are those that have test functions by name and signature conventions recognized via `TestFunctionExt`.

Test function kinds:

| Naming prefix               | Test kind                    |
|----------------------------|------------------------------|
| `test`                     | Unit test (should succeed)    |
| `testFail`                 | Unit test (expected to revert)|
| `fuzz` or other parametric | Fuzz test                    |
| `invariant` or `statefulFuzz` | Invariant test               |
| `check` or `prove`         | Symbolic test                |

---

## High-Level Execution Flow

```mermaid
flowchart TD
    CLI["forge test (CLI)"]
    MCR["MultiContractRunner::test()"]
    SPAWN["Backend::spawn()"]
    FILTER["matching_contracts() filter"]
    PARALLEL["par_iter (rayon)"]
    CRUN["ContractRunner::run_tests()"]
    SETUP["ContractRunner::setup()"]
    DEPLOY["Executor::deploy()"]
    KIND_CHECK{"Test kind?"}
    UNIT["run_unit_test()"]
    FUZZ["run_fuzz_test()"]
    INV["run_invariant_test()"]
    SYMBOLIC["run_symbolic_test()"]
    MUTATE["run_mutation_test()"]
    SUITE_RES["SuiteResult"]
    OUTCOME["TestOutcome"]

    CLI --> MCR
    MCR --> SPAWN
    MCR --> FILTER
    FILTER --> PARALLEL
    PARALLEL --> CRUN
    CRUN --> SETUP
    SETUP --> DEPLOY
    CRUN --> KIND_CHECK
    KIND_CHECK -->|unit| UNIT
    KIND_CHECK -->|fuzz| FUZZ
    KIND_CHECK -->|invariant| INV
    KIND_CHECK -->|symbolic| SYMBOLIC
    KIND_CHECK -->|mutation| MUTATE
    UNIT --> SUITE_RES
    FUZZ --> SUITE_RES
    INV --> SUITE_RES
    SYMBOLIC --> SUITE_RES
    MUTATE --> SUITE_RES
    SUITE_RES --> OUTCOME
```

The `MultiContractRunner` initializes the environment and backend EVM, filters contracts and tests, and executes tests concurrently. Each test kind branches to specialized executors that implement the test logic. Results are aggregated in `SuiteResult` collections and finally into the `TestOutcome` that the CLI formats.

---

## The `setUp()` Function

Before running any individual test function in a contract, the testing framework attempts to call a special `setUp()` function if it exists. This function allows tests to prepare shared state once per contract.

Steps during setup:

1. **Backend Spawn**: `Backend::spawn()` creates an in-memory EVM state for testing [crates/forge/src/multi_runner.rs:189-200]().

2. **Library Deployment**: External libraries are deployed at deterministic addresses using a special deployer `LIBRARY_DEPLOYER` to avoid nonce conflicts [crates/forge/src/runner.rs:71-76]().

3. **Contract Deployment**: The test contract is deployed in this backend.

4. **Execute `setUp()`**: If the contract ABI contains a `setUp()` function, it is called via a transaction. If it fails or reverts, the entire contract test suite will fail immediately.

5. **Fuzz Fixtures Collection**: If fuzzing or invariant tests are present, the setup gathers fixtures (e.g., literals, enums) from the contract to guide input generation.

```mermaid
sequenceDiagram
    participant MCR as "MultiContractRunner"
    participant CRUN as "ContractRunner"
    participant EX as "Executor"
    participant EVM as "revm Backend"

    MCR->>CRUN: "build ExecutorBuilder"
    CRUN->>EX: "deploy LIBRARY_DEPLOYER for libs"
    EX->>EVM: "CREATE for libs"
    CRUN->>EX: "deploy test contract"
    EX->>EVM: "CREATE"
    CRUN->>EX: "call setUp() if exists"
    EX->>EVM: "CALL for setUp()"
    CRUN->>MCR: "collect FuzzFixtures"
```

---

## Unit Tests

Unit tests are simple Solidity functions with no parameters beginning with `test`, or prefixed with `testFail` to indicate expected failure (revert).

The test runner calls these functions and considers the test:

- **Passed** if it completes without reverting (or if it reverts for `testFail`).
- **Failed** otherwise.

Tests run in isolation after `setUp()`. Outcomes are collected into `SuiteResult` and detailed `TestResult` records [crates/forge/src/result.rs:40-70]().

---

## Fuzz Tests

Fuzz tests declare one or more typed input parameters. The fuzzing system generates random inputs guided by a literals dictionary and type-aware strategies, driving many iterations until a failure is found or a timeout occurs.

Key components:

- Uses Rust [`proptest::TestRunner`](https://docs.rs/proptest/latest/proptest/test_runner/struct.TestRunner.html) internally for input generation and test repetition [crates/evm/evm/src/executors/fuzz/mod.rs:180-196]().

- A `LiteralsDictionary` seeded from source code literals biases input towards likely valid values [crates/forge/src/multi_runner.rs:73-75]().

- Multiple fuzz workers run in parallel, syncing corpus entries for coverage-guided mutation and exploration.

- Failures record counterexamples that can be replayed with `--rerun` [crates/forge/src/cmd/test/mod.rs:135-145]().

---

## Invariant Tests

Invariant testing executes long sequences of random calls to check that certain properties (invariants) always hold after every call or after the sequence.

Features:

- Invariant depth controls the sequence length; each iteration executes many calls to stress-test the contract state [crates/evm/evm/src/executors/invariant/mod.rs:180-203]().

- Handler contracts implement invariant conditions, with assertion failures tracked and minimized via shrinking [crates/evm/evm/src/executors/invariant/error.rs:20-58](), [crates/evm/evm/src/executors/invariant/shrink.rs:23-114]().

- AfterInvariant functions can run after each sequence to confirm global conditions.

- Multiple workers run campaigns in parallel to find invariant violations efficiently.

If failures are detected, the framework attempts to revert to the smallest failing input sequence.

---

## Symbolic and Mutation Testing

- **Symbolic Testing** leverages symbolic execution engines integrated into Forge to automatically check properties or find counterexamples by exploring program paths symbolically. It's invoked by `forge test --symbolic`. It includes SMT solver integration with portfolio scheduling and supports replaying counterexamples.

- **Mutation Testing** (`forge test --mutate`) automatically generates mutants (source modifications) and runs tests against them to evaluate test effectiveness. It uses mutation handlers and parallel runners, caching results by source fingerprints.

For full details, see the respective child pages.

---

## Cheatcodes Integration

Cheatcodes provide enhanced test control by intercepting calls to a special `CHEATCODE_ADDRESS` contract implemented as an EVM inspector.

- The `Cheatcodes` inspector listens for calls to `CHEATCODE_ADDRESS` and dispatches handlers implementing cheats such as `warp`, `roll`, `prank`, `deal`, mocked calls, expected reverts, filesystem access, and cryptography operations [crates/forge/src/multi_runner.rs:30-33](), [crates/evm/evm/src/executors/mod.rs:135-146]().

- Cheatcode permissions are managed via `CheatsConfig`. They grant fine-grained access controls in the testing environment.

- These cheatcodes augment the EVM during execution but do not persist beyond the test runtime.

---

## Traces and Coverage

The framework supports rich tracing and coverage features integrated into test execution:

- **Tracing**: On demand, the `TracingExecutor` collects call traces (via `CallTraceArena`), recording function calls, opcode details, and logs. Traces help debug failing tests and reveal execution flow [crates/forge/src/multi_runner.rs:33-34](), [crates/forge/src/result.rs:45-50]().

- **Coverage**: Running under `forge coverage` enables collecting structured coverage data mapping bytecode execution to source lines, branches, functions. This data produces LCOV and other reports showing test coverage metrics [crates/forge/src/multi_runner.rs:60-67]().

- Traces are decoded with `CallTraceDecoder` and enriched by `RevertDecoder` for human-readable fault reasons.

Together, these tools assist in diagnosing test failures and improving test quality.

---

## Summary

The Foundry testing framework is a sophisticated system blending contract compilation, layered executors, and specialized test engines for unit, fuzz, invariant, symbolic, and mutation testing. It orchestrates parallel execution, introduces cheatcodes for test control, and integrates powerful tracing and coverage mechanisms for comprehensive analysis, all accessible via the `forge test` command.

---

Sources:  
- `crates/forge/src/multi_runner.rs:50-200, 129-210`  
- `crates/forge/src/runner.rs:60-90, 70-80`  
- `crates/evm/evm/src/executors/mod.rs:81-88, 125-180`  
- `crates/evm/evm/src/executors/fuzz/mod.rs:180-196`  
- `crates/evm/evm/src/executors/invariant/mod.rs:180-205`  
- `crates/evm/evm/src/executors/invariant/error.rs:20-60`  
- `crates/evm/evm/src/executors/invariant/shrink.rs:23-114`  
- `crates/forge/src/cmd/test/mod.rs:120-140`  
- `crates/forge/src/result.rs:40-70`

---

