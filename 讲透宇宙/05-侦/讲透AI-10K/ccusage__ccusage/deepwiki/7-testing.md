<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 7 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/crates/ccusage-cli/Cargo.toml](rust/crates/ccusage-cli/Cargo.toml)
- [rust/crates/ccusage-test-support/Cargo.toml](rust/crates/ccusage-test-support/Cargo.toml)
- [rust/crates/ccusage-test-support/src/lib.rs](rust/crates/ccusage-test-support/src/lib.rs)

</details>



The `ccusage` project employs a multi-layered testing strategy to ensure the reliability of its Rust core engine, the Node.js distribution layer, and the end-to-end CLI experience. The suite ranges from low-level unit tests for log parsers to high-level integration tests that validate the entire toolchain in CI.

## Testing Architecture

The testing landscape is divided into three primary domains: Rust logic, Node.js launcher behavior, and E2E/Performance validation.

### Code-to-Entity Mapping
The following diagram illustrates how testing concepts map to specific code entities within the repository.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["Unit Testing"]
        B["Snapshot Testing"]
        C["E2E Testing"]
        D["Mocking/Fixtures"]
        E["Performance Benchmarking"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        A1["#[test]_in_Rust_crates"]
        A2["ccusage-test-support"]
        B1["insta_crate"]
        C1["cli.test.ts"]
        C2["generate-e2e-fixture.nu"]
        D1["assert_fs"]
        D2["Fixture_struct"]
        D3["fs_fixture!_macro"]
        E1["compare-pr-performance.nu"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    D --- D2
    D --- D3
    E --- E1
```
**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:81-83](), [rust/crates/ccusage-test-support/src/lib.rs:133-135](), [rust/crates/ccusage-test-support/Cargo.toml:1-9](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

## Rust Core Testing

The majority of the business logic resides in the Rust crates. Testing here focuses on data integrity, correct parsing of agent logs, and CLI argument dispatch.

*   **Parser & Loader Tests**: Every agent adapter includes tests to ensure raw logs (JSONL, SQLite, etc.) are correctly converted into internal events.
*   **CLI Parsing**: The `ccusage-cli` crate verifies that configuration files and CLI flags are correctly merged.
*   **Snapshot Testing**: The project extensively uses the `insta` crate for snapshot testing. This is used for CLI help text generation and complex JSON output structures.
*   **Test Support**: A dedicated crate `ccusage-test-support` provides utilities for environment and filesystem isolation.
    *   **`Fixture`**: Manages a temporary directory using `assert_fs` [rust/crates/ccusage-test-support/src/lib.rs:81-90]().
    *   **`fs_fixture!`**: A macro to declaratively create file trees for testing loaders [rust/crates/ccusage-test-support/src/lib.rs:133-142]().
    *   **`EnvVarGuard`**: Ensures thread-safe environment variable manipulation during tests by using a global `ENV_LOCK` [rust/crates/ccusage-test-support/src/lib.rs:13-23]().

For detailed information on Rust testing patterns and how to run them, see **[Rust Tests](#7.1)**.

**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:13-45](), [rust/crates/ccusage-test-support/src/lib.rs:81-125](), [rust/crates/ccusage-test-support/Cargo.toml:1-9]()

## Node.js and E2E Testing

The Node.js layer in `apps/ccusage` acts as a launcher and distribution wrapper. Testing at this level ensures the correct native binary is selected and executed.

*   **Launcher Validation**: `cli.test.ts` validates the logic in the Node launcher, ensuring platform detection and binary resolution work across different environments.
*   **Performance Benchmarking**: The project uses scripts like `generate-large-fixture` to create massive datasets to stress test the Rust engine's performance.
*   **CI Validation**: Automated checks in `nix flake check` include `clippy`, `fmt`, and `schema` drift detection to ensure the Rust and Node layers remain in sync.

For details on the JS test suite and CI validation, see **[Node.js and E2E Tests](#7.2)**.

**Sources:** [rust/crates/ccusage-test-support/Cargo.toml:1-9](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

## Testing Workflow

The following diagram describes the flow from code change to verified release.

**CI/CD Verification Flow**
```mermaid
graph LR
    subgraph "LocalDevelopment" ["Local Development"]
        DEV["just_test"]
    end

    subgraph "RustCI" ["Rust CI"]
        R1["cargo_test"]
        R2["insta_snapshots"]
        R3["clippy/fmt"]
    end

    subgraph "IntegrationAndE2E" ["Integration & E2E"]
        I1["node_--test_cli.test.ts"]
        I2["nix_flake_check"]
        I3["compare-pr-performance.nu"]
    end

    DEV --> R1
    R1 --> R2
    R2 --> R3
    R3 --> I1
    I1 --> I2
    I2 --> I3
```
**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:144-169](), [rust/crates/ccusage-cli/Cargo.toml:1-9]()

### Key Test Components

| Component | Responsibility | Primary Tooling |
| :--- | :--- | :--- |
| **`ccusage-test-support`** | FS Fixtures & Env isolation | `assert_fs`, `Fixture`, `EnvVarGuard` [rust/crates/ccusage-test-support/src/lib.rs:19-81]() |
| **`ccusage-cli` tests** | Flag parsing & Help generation | `insta`, `serde_json` |
| **Performance Tools** | Regression detection | `generate-large-fixture`, `hyperfine` |
| **Node Launcher** | Binary resolution | `node --test` / `cli.test.ts` |
| **Flake Checks** | Quality gates | `nix flake check` |

**Sources:** [rust/crates/ccusage-test-support/src/lib.rs:1-142](), [rust/crates/ccusage-test-support/Cargo.toml:1-9]()

---

