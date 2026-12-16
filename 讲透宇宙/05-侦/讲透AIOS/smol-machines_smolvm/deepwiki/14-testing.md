<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 14 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vm/backend/libkrun.rs](src/vm/backend/libkrun.rs)
- [tests/README.md](tests/README.md)
- [tests/common.sh](tests/common.sh)
- [tests/run_tests.sh](tests/run_tests.sh)
- [tests/test_machine_packed.sh](tests/test_machine_packed.sh)
- [tests/test_network.sh](tests/test_network.sh)

</details>





The purpose of this section is to provide an overview of the multi-layered test infrastructure used in `smolvm` to validate microVM orchestration, OCI image integration, storage subsystems, and CLI/API surfaces [tests/README.md:1-4](). The framework comprises shell-based integration suites, Python end-to-end API verification, Rust unit tests, and performance benchmarks [tests/README.md:3-73]().

For detailed coverage of integration scripts, helpers, and Python suites, see [Integration Test Suite](#14.1). For performance profiling and cold-start metrics, see [Benchmarks and Performance](#14.2). For executable documentation and sample applications, see [Examples Gallery](#14.3).

### Test Infrastructure Overview

The testing environment is divided into three primary categories:
1.  **Unit Tests**: Standard Rust `#[test]` suites validating internal protocol framing, configuration parsing, and database transactions without invoking a hypervisor [tests/README.md:68-74]().
2.  **Integration Tests**: Shell scripts located in `tests/` that invoke the `smolvm` binary directly against real hypervisor contexts (`Hypervisor.framework` or KVM) [tests/README.md:3-4]().
3.  **Benchmarks**: Specialized execution timing scripts measuring microVM cold-start latency and command round-trip overhead [tests/bench_vm_startup.sh:1-6]().

The centralized orchestration script `tests/run_tests.sh` handles test group selection, pre-flight cleanups, sequential VM test execution to prevent host resource contention, and parallel execution for non-VM CLI validation suites [tests/run_tests.sh:82-147](). Shared utilities such as binary discovery via `find_smolvm` and runtime path configuration (`DYLD_LIBRARY_PATH`/`LD_LIBRARY_PATH`) are provided by `tests/common.sh` [tests/common.sh:27-87]().

Integration Test Orchestration Architecture
```mermaid
graph TD
    subgraph "Orchestration Space"
        RUNNER["run_tests.sh"]
        COMMON["common.sh"]
        SUITE["test_machine_bare.sh"]
    end

    subgraph "Host Entity Space"
        BIN["smolvmBinary"]
        DB["SmolvmDbSQLite"]
        AM["AgentManager"]
        CLIENT["AgentClient"]
    end

    subgraph "Guest Space"
        AGENT["smolvm-agent"]
    end

    RUNNER -->|invokes| SUITE
    SUITE -->|sources| COMMON
    COMMON -->|init_smolvm| BIN
    SUITE -->|executes| BIN
    BIN -->|manages| DB
    BIN -->|supervises| AM
    BIN -->|RPC via vsock| CLIENT
    CLIENT -->|communicates| AGENT
```
Sources: [tests/run_tests.sh:87-101](), [tests/common.sh:27-87](), [tests/test_machine_bare.sh:8-12]()

### Integration Test Suite

The integration test suite covers core lifecycle operations, volume mounts, networking rules, database persistence, and reliability constraints across multiple feature groups [tests/README.md:17-56](). Each suite targets specific components of the host-guest boundary and API server:

*   **Machine Lifecycle & Ephemeral Runs**: Validates `machine create`, `start`, `stop`, `exec`, and OCI image execution under `test_machine_bare.sh`, `test_machine_run.sh`, and `test_machine_packed.sh` [tests/README.md:21-32]().
*   **Networking & Egress**: Exercises egress filtering, DNS proxies, and CIDR allowlists via `test_network.sh` [tests/README.md:23]() and `tests/test_network.sh:35-65]().
*   **Volumes & Storage**: Tests `virtiofs` mount behaviors, `/workspace` path resolution, overlay persistence, and system-mount security checks in `test_volumes.sh` [tests/README.md:24]() and `tests/test_volumes.sh:22-184]().
*   **API & CLI Verification**: Ensures HTTP state coherence, deletion cleanup flows, and command-line argument parsing via extended suites like `test_api.sh`, `test_cli.sh`, and the dedicated Python campaign runner `tests/test_api_delete_cleanup.py` [tests/README.md:50-51,78-84]().

For detailed descriptions of all feature groups (`bare`, `db`, `network`, `volumes`, `ports`, `storage`, `resources`, `reliability`, `run`, `image`, `local-image`, `fork-base`, `packed`, `cli`, `api`, `virtio-net`, `smolfile`, `secrets`, `pack`, `gpu`, `scale`), see [Integration Test Suite](#14.1).

Sources: [tests/README.md:17-56](), [tests/test_volumes.sh:22-184](), [tests/test_api_delete_cleanup.py:1-12]()

### Benchmarks and Performance

Performance benchmarking measures microVM cold-start latency to ensure compliance with sub-200ms targets [tests/bench_vm_startup.sh:1-6](). The benchmarking harness `tests/bench_vm_startup.sh` tracks execution phases using millisecond resolution via bash builtins like `EPOCHREALTIME` [tests/bench_vm_startup.sh:24-32]().

MicroVM Startup Timing Flow
```mermaid
sequenceDiagram
    participant B as "bench_vm_startup.sh"
    participant H as "smolvmHost"
    participant G as "smolvm-agentGuest"

    B->>B: "now_ms() [Start]"
    B->>H: "machine start"
    H->>H: "krun_create_ctx()"
    H->>G: "Kernel Boot & Init"
    G->>H: "vsock ready signal"
    H->>B: "Command Returns"
    B->>B: "now_ms() [End]"
    Note over B: "Cold Start Duration = End - Start"
```
Sources: [tests/bench_vm_startup.sh:24-32](), [tests/bench_vm_startup.sh:89-93]()

The benchmarking infrastructure monitors startup overhead, vGPU context initialization, and elastic memory allocation behaviors. For deep-dive benchmarks, see [Benchmarks and Performance](#14.2).

### Examples Gallery

The `examples/` directory provides executable documentation containing complete configuration profiles (`Smolfile`) and setup patches for various runtime scenarios [tests/README.md:1-4](). These applications serve as functional templates and integration checks for Python apps, Node services, local LLM servers, browser automation, and desktop environments.

For a catalog of all example architectures, configuration structures, and deployment patterns, see [Examples Gallery](#14.3).

Sources: [tests/README.md:1-4]()

---

