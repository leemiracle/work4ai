<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 5 Testing and Quality Assurance · fetched 2026-11-17 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo-audit.yml](.github/workflows/cargo-audit.yml)
- [.github/workflows/ci-cron-trigger.yml](.github/workflows/ci-cron-trigger.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/publish-artifacts.yml](.github/workflows/publish-artifacts.yml)
- [.github/workflows/publish-to-cratesio.yml](.github/workflows/publish-to-cratesio.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [ci/build-src-tarball.sh](ci/build-src-tarball.sh)
- [ci/build-tarballs.sh](ci/build-tarballs.sh)
- [ci/merge-artifacts.sh](ci/merge-artifacts.sh)
- [ci/trigger-release-branch-ci.rs](ci/trigger-release-branch-ci.rs)
- [ci/wasmtime.wxs](ci/wasmtime.wxs)
- [crates/fuzzing/Cargo.toml](crates/fuzzing/Cargo.toml)
- [crates/fuzzing/src/generators.rs](crates/fuzzing/src/generators.rs)
- [crates/fuzzing/src/lib.rs](crates/fuzzing/src/lib.rs)
- [crates/fuzzing/src/oracles.rs](crates/fuzzing/src/oracles.rs)
- [crates/fuzzing/src/oracles/dummy.rs](crates/fuzzing/src/oracles/dummy.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/spectest.rs](crates/wast/src/spectest.rs)
- [crates/wast/src/wast.rs](crates/wast/src/wast.rs)
- [docs/contributing-ci.md](docs/contributing-ci.md)
- [docs/contributing-release-process.md](docs/contributing-release-process.md)
- [docs/examples-profiling-perf.md](docs/examples-profiling-perf.md)
- [docs/examples-profiling-vtune.md](docs/examples-profiling-vtune.md)
- [docs/stability-tiers.md](docs/stability-tiers.md)
- [docs/stability-wasm-proposals.md](docs/stability-wasm-proposals.md)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/fuzz_targets/compile.rs](fuzz/fuzz_targets/compile.rs)
- [fuzz/fuzz_targets/instantiate-many.rs](fuzz/fuzz_targets/instantiate-many.rs)
- [fuzz/fuzz_targets/instantiate.rs](fuzz/fuzz_targets/instantiate.rs)
- [src/commands/compile.rs](src/commands/compile.rs)
- [src/commands/wast.rs](src/commands/wast.rs)
- [tests/wast.rs](tests/wast.rs)

</details>



Wasmtime employs a multi-layered testing and quality assurance strategy to ensure correctness, security, and reliability across all components. The testing infrastructure combines automated fuzzing, specification compliance validation, compiler correctness testing, continuous integration across platforms, and supply chain security auditing.

This page provides an overview of how these systems integrate to form comprehensive quality gates. Detailed documentation for each subsystem is available in the child pages:

- **[Fuzzing Infrastructure](#5.1)** — Detail the fuzzing system architecture, OSS-Fuzz integration, fuzzing targets, and coverage metrics
- **[Cranelift Testing](#5.2)** — Overview of Cranelift-specific testing infrastructure including filetests and the interpreter
- **[CI/CD Pipeline](#5.3)** — Detail GitHub Actions workflows, matrix testing strategy, platform coverage, and release automation
- **[Supply Chain Security](#5.4)** — Explain cargo-vet integration, dependency auditing, cargo-deny policies, and security practices

## Testing Infrastructure Layers

Wasmtime's testing infrastructure operates at multiple levels, from low-level compiler correctness to high-level runtime behavior:

| Testing Layer | Scope | Implementation | Purpose |
|--------------|-------|----------------|---------|
| **Unit Tests** | Individual functions/modules | `#[cfg(test)]` modules | Component isolation |
| **Spec Tests** | WebAssembly conformance | `wasmtime-wast` + `.wast` files | Standard compliance |
| **Integration Tests** | Multi-component workflows | `tests/` directories | End-to-end validation |
| **Fuzzing** | Random input exploration | OSS-Fuzz + `wasmtime-fuzzing` | Bug discovery |
| **Compiler Tests** | Cranelift correctness | Filetests + interpreter | Code generation validation |
| **CI/CD** | Cross-platform validation | GitHub Actions | Platform compatibility |
| **Supply Chain** | Dependency security | `cargo-vet` | Security auditing |

### Test Execution Architecture

```mermaid
graph TB
    subgraph "Input_Sources"
        OSS_Fuzz["OSS-Fuzz<br/>(24/7 fuzzing)"]
        SpecRepo["spec/ directory<br/>(.wast files)"]
        DevTests["tests/<br/>(integration)"]
        Filetests["*.clif files<br/>(Cranelift)"]
    end
    
    subgraph "Test_Execution"
        OSS_Fuzz --> FuzzHarness["fuzz/fuzz_targets/*"]
        SpecRepo --> WastRunner["tests/wast.rs"]
        DevTests --> CargoTest["cargo test"]
        Filetests --> ClifUtil["clif-util"]
        
        FuzzHarness --> Oracles["wasmtime_fuzzing::oracles"]
        WastRunner --> WastContext["wasmtime_wast::WastContext"]
    end
    
    subgraph "Validation"
        Oracles --> DiffEngines["Differential Testing<br/>(Wasmi, V8, Spec)"]
        WastContext --> SpecAssert["Spec Assertions<br/>(assert_return, etc)"]
        CargoTest --> TestAssert["Test Macros"]
        ClifUtil --> Interpreter["cranelift_interpreter"]
        
        DiffEngines --> Results["Result Comparison"]
        SpecAssert --> Results
        TestAssert --> Results
        Interpreter --> Results
    end
    
    subgraph "Quality_Gates"
        Results --> CI["GitHub Actions CI"]
        CI --> Matrix["Test Matrix<br/>(platforms × features)"]
        Matrix --> Approval["Merge Approval"]
    end
```

Sources: [crates/fuzzing/src/oracles.rs:1-39](), [crates/wast/src/wast.rs:17-38](), [fuzz/Cargo.toml:54-128]()

### Test Organization in Repository

```mermaid
graph LR
    subgraph "Top_Level"
        tests_dir["tests/"]
        fuzz_dir["fuzz/"]
    end
    
    subgraph "Crate_Level"
        fuzzing_crate["crates/fuzzing/"]
        wast_crate["crates/wast/"]
        test_util["crates/test-util/"]
    end
    
    subgraph "Test_Types"
        tests_dir --> IntegTests["Integration Tests"]
        fuzz_dir --> FuzzTargets["Fuzz Targets<br/>(differential.rs, etc)"]
        
        fuzzing_crate --> Oracles["Test Oracles<br/>(oracles.rs)"]
        fuzzing_crate --> Generators["Input Generators<br/>(generators.rs)"]
        
        wast_crate --> WastImpl["WAST Executor<br/>(wast.rs)"]
        test_util --> Helpers["Test Helpers"]
    end
```

Sources: [fuzz/Cargo.toml:1-128](), [crates/fuzzing/Cargo.toml:1-84](), [crates/wast/Cargo.toml:1-29](), [crates/fuzzing/src/lib.rs:1-14]()

## Test Oracles and Validation Strategies

Test oracles are functions that determine whether a test case reveals a bug by evaluating outputs against expected behavior or reference implementations. The primary oracle functions are defined in `crates/fuzzing/src/oracles.rs`.

### Oracle Types and Their Functions

| Oracle Function | Purpose | Key Validation |
|----------------|---------|----------------|
| `instantiate()` | Module loading and setup | No panics, valid instantiation [crates/fuzzing/src/oracles.rs:192-226]() |
| `differential()` | Multi-engine comparison | Identical execution results [fuzz/fuzz_targets/differential.rs:133-141]() |
| `log_wasm()` | Debugging support | Writes testcase.wasm/wat to disk [crates/fuzzing/src/oracles.rs:48-73]() |
| `check_stacks()` | Stack safety | Validates stack overflow handling [crates/fuzzing/src/oracles.rs:31-31]() |

### Resource Limiting During Testing

To prevent test timeouts and excessive resource consumption, the `StoreLimits` struct implements `ResourceLimiter` to bound memory and table allocations [crates/fuzzing/src/oracles.rs:153-172]():

*   **Memory Limits**: Up to 1GB of total memory allocation allowed (`MAX_MEMORY`) [crates/fuzzing/src/oracles.rs:91-91]().
*   **Copy Allowance**: Up to 4GB of bytes can be copied during memory growth operations (`MAX_MEMORY_MOVED`) [crates/fuzzing/src/oracles.rs:95-95]().
*   **OOM Tracking**: The `oom` flag tracks when allocation limits are hit to distinguish legitimate resource exhaustion from bugs [crates/fuzzing/src/oracles.rs:86-86]().
*   **Timeout Mechanisms**: Three strategies are supported: `None`, `Fuel`, and `Epoch` [crates/fuzzing/src/oracles.rs:182-192]() (corrected from [crates/fuzzing/src/oracles.rs:175-186]()).

Sources: [crates/fuzzing/src/oracles.rs:75-186]()

## Differential Testing with Multiple Engines

Differential testing executes the same WebAssembly module across multiple engine implementations and compares results. This approach is implemented in `fuzz/fuzz_targets/differential.rs` and the `oracles` modules.

### Supported Engines for Comparison

| Engine | Implementation | Implementation Class |
|--------|---------------|----------------------|
| **Wasmtime** | Native JIT/AOT | `WasmtimeInstance` [crates/fuzzing/src/oracles/diff_wasmtime.rs:1-42]() |
| **Wasmi** | Interpreter | `WasmiEngine` [crates/fuzzing/src/oracles/diff_wasmi.rs:8-41]() |
| **V8** | Google's Engine | `V8Engine` (Unix only) [crates/fuzzing/src/oracles/diff_v8.rs:1-42]() |
| **Spec** | OCaml Reference | `SpecInterpreter` [crates/fuzzing/src/oracles/diff_spec.rs:1-35]() |

### Differential Execution Workflow

The differential fuzzer coordinates the comparison process [fuzz/fuzz_targets/differential.rs:57-141]():
1.  **LHS Engine Selection**: Randomly selects a reference engine (e.g., `wasmi`, `spec`, `v8`).
2.  **Module Generation**: Generates a Wasm module using `wasm-smith` or `single-inst` strategies [fuzz/fuzz_targets/differential.rs:96-119]().
3.  **Instantiation**: Instantiates the module in both the LHS engine and Wasmtime (RHS).
4.  **Comparison**: Invokes exported functions and compares return values, memories, and globals [fuzz/fuzz_targets/differential.rs:144-172]().

Sources: [fuzz/fuzz_targets/differential.rs:1-172](), [crates/fuzzing/src/oracles/engine.rs:1-60]()

## Test Case Generators

Generators create structured test inputs from raw fuzzer data using the `Arbitrary` trait. The system includes generators for WebAssembly modules, runtime configurations, and API call sequences.

### Configuration Generation

The `Config` struct in `crates/fuzzing/src/generators/config.rs` guides Wasmtime engine configuration and module generation:

*   **Differential Config**: `set_differential_config()` constrains settings (e.g., canonicalizing NaNs, requiring max memory sizes) to ensure deterministic behavior across different engines [crates/fuzzing/src/generators/config.rs:34-104]().
*   **Wast Compliance**: `make_wast_test_compliant()` updates configurations to support specific Wasm proposals required by spec tests [crates/fuzzing/src/generators/config.rs:126-172]().
*   **Module Generation**: Wraps `wasm-smith` to generate valid `.wasm` binaries based on the `ModuleConfig` [crates/fuzzing/src/generators/config.rs:112-118]().

Sources: [crates/fuzzing/src/generators/config.rs:19-172](), [crates/fuzzing/src/generators.rs:1-40]()

## Spec Test Execution with wasmtime-wast

The `wasmtime-wast` crate implements the WebAssembly specification test runner, executing `.wast` format tests that validate conformance to the standard.

### WastContext Test Runner

The `WastContext` manages the execution state for a script [crates/wast/src/wast.rs:17-38]():
*   **`core_store`**: The primary `Store` used for core Wasm tests [crates/wast/src/wast.rs:30-30]().
*   **`core_linker`**: Handles imports and instance linking, allowing shadowing for spec compliance [crates/wast/src/wast.rs:118-120]() (corrected from [crates/wast/src/wast.rs:21-21]()).
*   **`instantiate_module`**: Handles the compilation and instantiation of modules defined within the script [crates/wast/src/wast.rs:206-211]() (corrected from [crates/wast/src/wast.rs:197-209]()).

Spec tests require specific host imports provided by the `spectest` module, including print functions, globals, and memories [crates/wast/src/spectest.rs:1-38]().

Sources: [crates/wast/src/wast.rs:101-215](), [crates/wast/src/spectest.rs:1-38]()

## Quality Assurance Processes

Wasmtime employs several quality assurance processes to maintain code quality and security:

### Tiered Support Model

Wasmtime categorizes targets and features into support tiers [docs/stability-tiers.md:1-15]():
*   **Tier 1**: Fully supported with continuous CI and fuzzing (e.g., `x86_64-unknown-linux-gnu`) [docs/stability-tiers.md:21-53]().
*   **Tier 2**: Supported but may lack continuous fuzzing or a clear owner [docs/stability-tiers.md:82-94]() (corrected from [docs/stability-tiers.md:74-90]()).
*   **Tier 3**: Community-maintained or lacking CI testing [docs/stability-tiers.md:106-115]() (corrected from [docs/stability-tiers.md:103-112]()).

### Proposal Stability

The project tracks the implementation status of Wasm proposals, requiring tests and fuzzing for a proposal to reach Tier 1 status [docs/stability-wasm-proposals.md:1-20](). Proposals like `bulk-memory` and `simd` are fully supported, while others like `gc` are in-progress [docs/stability-wasm-proposals.md:22-54]().

Sources: [docs/stability-tiers.md:1-112](), [docs/stability-wasm-proposals.md:1-118]()

---

