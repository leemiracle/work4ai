<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 7 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline_sanitizers.py](.buildkite/pipeline_sanitizers.py)
- [docs/ballooning.md](docs/ballooning.md)
- [docs/initrd.md](docs/initrd.md)
- [docs/snapshotting/network-for-clones.md](docs/snapshotting/network-for-clones.md)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/framework/artifacts.py](tests/framework/artifacts.py)
- [tests/framework/microvm.py](tests/framework/microvm.py)
- [tests/framework/microvm_helpers.py](tests/framework/microvm_helpers.py)
- [tests/framework/properties.py](tests/framework/properties.py)
- [tests/framework/utils.py](tests/framework/utils.py)
- [tests/framework/utils_imdsv2.py](tests/framework/utils_imdsv2.py)
- [tests/framework/vm_config.json](tests/framework/vm_config.json)
- [tests/host_tools/network.py](tests/host_tools/network.py)
- [tests/host_tools/udp_offload.py](tests/host_tools/udp_offload.py)
- [tests/integration_tests/build/test_sanitizers.py](tests/integration_tests/build/test_sanitizers.py)
- [tests/integration_tests/functional/test_api.py](tests/integration_tests/functional/test_api.py)
- [tests/integration_tests/functional/test_balloon.py](tests/integration_tests/functional/test_balloon.py)
- [tests/integration_tests/functional/test_cmd_line_parameters.py](tests/integration_tests/functional/test_cmd_line_parameters.py)
- [tests/integration_tests/functional/test_metrics.py](tests/integration_tests/functional/test_metrics.py)
- [tests/integration_tests/functional/test_mmds.py](tests/integration_tests/functional/test_mmds.py)
- [tests/integration_tests/functional/test_net.py](tests/integration_tests/functional/test_net.py)
- [tests/integration_tests/functional/test_snapshot_basic.py](tests/integration_tests/functional/test_snapshot_basic.py)
- [tools/sandbox.py](tools/sandbox.py)
- [tools/test.sh](tools/test.sh)

</details>



The Firecracker testing framework provides a Python-based infrastructure for writing integration and performance tests. It centers around the `Microvm` abstraction, which encapsulates the lifecycle of a Firecracker microVM instance, including spawning with the jailer, configuring via API, starting, snapshotting, and cleanup. The framework is built on `pytest` and provides fixtures, utilities, and helpers that make it easy to test various aspects of Firecracker functionality.

The testing system is designed to run inside a Docker container via the `tools/devtool` script, which handles artifact downloads and environment setup [tests/README.md:8-11]().

For details on specific areas, see the child pages:
- [Test Infrastructure](#7.1) — Detailed view of the `Microvm` class, `JailerContext`, and core fixtures.
- [Integration Tests](#7.2) — API testing patterns, functional tests, and device validation.
- [Performance Testing](#7.3) — Infrastructure for metrics collection and benchmarks.
- [A/B Testing and Regression Detection](#7.4) — Statistical analysis of performance across revisions.
- [CI/CD Pipelines](#7.5) — Buildkite pipeline generation and PR validation.
- [Code Coverage and Quality Tools](#7.6) — Style checking, coverage, and static analysis.

## Core Test Abstractions

The testing framework provides several key abstractions that associate high-level test logic with specific code entities.

### Microvm Class

The `Microvm` class ([tests/framework/microvm.py:195-203]()) is the central abstraction. It manages the Firecracker process, the API client, and jailed resources. It includes a `MicrovmHelpers` instance accessible via the `help` property for interactive debugging and guest setup [tests/framework/microvm.py:322-326]().

Title: Microvm Class Structure
```mermaid
graph TB
    subgraph "Microvm_Class_Structure"
        Microvm["<b>Microvm</b><br/>tests/framework/microvm.py"]
        
        subgraph "Core_Attributes"
            ID["_microvm_id<br/>unique identifier"]
            API["api: Api<br/>framework/http_api.py"]
            JAILER["jailer: JailerContext<br/>framework/jailer.py"]
            SSH["ssh: SSHConnection<br/>host_tools/network.py"]
            HELP["help: MicrovmHelpers<br/>framework/microvm_helpers.py"]
        end
        
        subgraph "Lifecycle_Methods"
            SPAWN["spawn()<br/>starts jailer+FC"]
            CONFIG["basic_config()<br/>PUT /machine-config"]
            START["start()<br/>InstanceStart action"]
            KILL["kill()<br/>SIGKILL + cleanup"]
        end
        
        subgraph "Snapshot_Operations"
            SNAP_FULL["snapshot_full()<br/>PUT /snapshot/create"]
            RESTORE["restore_from_snapshot()<br/>PUT /snapshot/load"]
        end
        
        Microvm --> ID
        Microvm --> API
        Microvm --> JAILER
        Microvm --> SSH
        Microvm --> HELP
        Microvm --> SPAWN
        Microvm --> CONFIG
        Microvm --> START
        Microvm --> KILL
        Microvm --> SNAP_FULL
        Microvm --> RESTORE
    end
```

**Sources**: [tests/framework/microvm.py:195-216](), [tests/framework/microvm.py:448-528](), [tests/framework/microvm.py:578-658](), [tests/framework/microvm_helpers.py:53-67]()

### Snapshot Abstraction

The `Snapshot` dataclass ([tests/framework/microvm.py:92-101]()) encapsulates a Firecracker snapshot, including its memory file, VM state, and disk paths. It provides methods like `rebase_snapshot` ([tests/framework/microvm.py:103-117]()) to handle differential snapshot chains. The `SnapshotType` enum defines supported modes such as `FULL`, `DIFF`, and `DIFF_MINCORE` [tests/framework/microvm.py:50-55]().

**Sources**: [tests/framework/microvm.py:50-185]()

## Pytest Integration and Fixtures

The framework leverages `pytest` fixtures defined in `tests/conftest.py` to provide reusable components. This includes handling artifact selection for guest kernels and rootfs images [tests/conftest.py:35-41]().

| Fixture | Scope | Purpose | Source |
|---------|-------|---------|--------|
| `microvm_factory` | Function | Creates and tracks `Microvm` instances for cleanup. | [tests/conftest.py:358-421]() |
| `uvm_plain` | Function | A spawned but unconfigured microVM. | [tests/conftest.py:534-541]() |
| `uvm_nano` | Function | A pre-configured (2 vCPU, 256MB) and started microVM. | [tests/conftest.py:544-564]() |
| `netns_factory` | Session | Manages network namespace pooling. | [tests/conftest.py:321-354]() |
| `reap_orphans` | Function | Reaps orphaned descendants after each test using `PR_SET_CHILD_SUBREAPER`. | [tests/conftest.py:147-155]() |

**Sources**: [tests/conftest.py:1-709](), [tests/framework/artifacts.py:55-72]()

## Network and SSH Infrastructure

The `SSHConnection` class ([tests/host_tools/network.py:20-30]()) manages communication with guest VMs using a persistent `ControlMaster` connection initialized in `_init_connection` ([tests/host_tools/network.py:99-141]()). It allows executing commands in the guest via `run()` [tests/host_tools/network.py:199-222]().

Title: Network Space Mapping
```mermaid
graph LR
    subgraph "Network_Space_Mapping"
        TEST["Pytest Function"]
        SSH_CONN["SSHConnection<br/>host_tools/network.py"]
        NETNS["NetNs<br/>host_tools/network.py"]
        TAP["Tap<br/>host_tools/network.py"]
        GUEST["Guest OS"]

        TEST -->|calls run()| SSH_CONN
        SSH_CONN -->|executes in| NETNS
        NETNS -->|contains| TAP
        TAP -->|connects to| GUEST
    end
```

**Sources**: [tests/host_tools/network.py:20-222](), [tests/host_tools/network.py:257-348]()

## Memory Monitoring

The framework provides tools to measure the memory utilization of the Firecracker process. `get_resident_memory` ([tests/framework/utils.py:136-146]()) returns current memory utilization in KiB, including used HugeTLBFS. Additionally, `MemoryMonitor` ([tests/host_tools/memory.py:26-31]()) tracks overhead by excluding guest memory regions based on the architecture's physical memory layout.

**Sources**: [tests/framework/utils.py:136-146](), [tests/host_tools/memory.py:26-167](), [tests/framework/microvm.py:211-217]()

## Jailer Integration

The `JailerContext` class ([tests/framework/jailer.py:21-41]()) manages the sandbox environment. It handles the creation of jailed resources via `jailed_path` ([tests/framework/jailer.py:146-174]()) and constructs the parameter list for the jailer binary in `construct_param_list` ([tests/framework/jailer.py:85-130]()).

**Sources**: [tests/framework/jailer.py:21-181](), [tests/framework/microvm.py:209-212]()

## Test Organization and Execution

Integration tests are located in `tests/integration_tests/` and are categorized by focus:
- `functional/`: Correctness of API and features (e.g., `test_api.py` [tests/integration_tests/functional/test_api.py:3-6](), `test_mmds.py` [tests/integration_tests/functional/test_mmds.py:3-30]()).
- `performance/`: Benchmarks for boot time, network, and block I/O.
- `security/`: Seccomp, jailer isolation, and vulnerability checks.
- `build/`: Sanitizer runs (e.g., `test_sanitizers.py` [tests/integration_tests/build/test_sanitizers.py:1-10]()).

### Rust Integration Tests
Alongside pytest, the `vmm` crate includes native-Rust integration tests in `src/vmm/tests/` [tests/README.md:104-108](). These exercise the programmatic API without the HTTP server and are executed via `cargo test --test integration_tests` [tests/README.md:113-114]().

### Sanitizers
Firecracker supports running Rust integration tests under sanitizers (e.g., AddressSanitizer) to detect memory safety issues [tests/README.md:143-150](). These are orchestrated by the `pipeline_sanitizers.py` Buildkite generator [.buildkite/pipeline_sanitizers.py:1-10]().

### Interactive Debugging
The `tools/sandbox.py` script allows developers to launch a microVM into an IPython REPL for interactive testing and debugging [tools/sandbox.py:7-20](). It supports attaching `gdbserver` or `lldbserver` to the Firecracker process via `MicrovmHelpers` [tests/framework/microvm_helpers.py:81-106]().

**Sources**: [tests/README.md:104-150](), [tools/sandbox.py:1-157](), [tests/framework/microvm_helpers.py:81-106]()

---

