<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · extra page Cluster Testkit and Network Simulation · fetched 2026-11-19 -->

# Cluster Testkit and Network Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cluster-nightly.yml](.github/workflows/cluster-nightly.yml)
- [src/exo/master/deployments.py](src/exo/master/deployments.py)
- [src/exo/master/tests/test_deployments_running_master.py](src/exo/master/tests/test_deployments_running_master.py)
- [src/exo/routing/wire.py](src/exo/routing/wire.py)
- [src/exo/routing/wire_schema.json](src/exo/routing/wire_schema.json)
- [src/exo/routing/wire_versions.txt](src/exo/routing/wire_versions.txt)
- [src/exo/shared/types/deployments.py](src/exo/shared/types/deployments.py)
- [src/exo/testkit/README.md](src/exo/testkit/README.md)
- [src/exo/testkit/__init__.py](src/exo/testkit/__init__.py)
- [src/exo/testkit/cluster.py](src/exo/testkit/cluster.py)
- [src/exo/testkit/netsim.py](src/exo/testkit/netsim.py)
- [src/exo/testkit/network_table.py](src/exo/testkit/network_table.py)
- [src/exo/testkit/node.py](src/exo/testkit/node.py)
- [src/exo/testkit/tests/test_deployment_scenarios.py](src/exo/testkit/tests/test_deployment_scenarios.py)
- [src/exo/testkit/tests/test_scenarios.py](src/exo/testkit/tests/test_scenarios.py)
- [src/exo/worker/tests/unittests/test_runner/test_exit_with_parent.py](src/exo/worker/tests/unittests/test_runner/test_exit_with_parent.py)

</details>



## Purpose and Scope
This page documents the technical implementation of `src/exo/testkit/`, which provides a rigorous multi-node cluster test harness and network simulation engine (`cluster.py`, `node.py`, `netsim.py`, `network_table.py`, `ports.py`, and `stub/`) [src/exo/testkit/cluster.py:1-7](). The testkit allows developers to spin up multiple real `exo` nodes as isolated subprocesses on a single machine without requiring GPUs or the MLX runtime [src/exo/testkit/README.md:1-6](). It forms the backbone of scenario integration tests, deployment preservation tests, and the nightly cluster CI pipelines [src/exo/testkit/README.md:16-19]().

---

## 1. Testkit Architecture and Node Lifecycle

The testkit orchestrates $N$ distinct `exo` nodes by spawning separate Python interpreter instances (`python -m exo.testkit.node`) [src/exo/testkit/cluster.py:1-4](). Each node runs within its own dedicated process group, utilizing isolated configuration directories (`EXO_HOME`), unique port leases, and a sanitized environment structure [src/exo/testkit/cluster.py:3-6]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test Execution Space"]
        TestDriver["Pytest Scenario Driver"]
        ClusterAPI["Cluster class (cluster.py)"]
    end

    subgraph CodeEntitySpace ["Process & IPC Management"]
        ClusterAPI -->|spawns| NodeProcess["Node Process (node.py)"]
        NodeProcess -->|leases ports| PortLease["PortLease (ports.py)"]
        NodeProcess -->|isolated home| ExoHome["Isolated EXO_HOME"]
        ClusterAPI -->|injects faults| FaultControl["Signal / Cut Controls"]
        FaultControl -->|SIGKILL sparing tracker| ResourceTracker["multiprocessing.resource_tracker"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging cluster orchestration concepts to underlying testkit classes and process modules.*

### Key Components
- **`Cluster` (`src/exo/testkit/cluster.py`)**: The central harness class that controls the lifecycle of all simulated nodes, manages network partitions, tracks master election states, and issues asynchronous chat requests [src/exo/testkit/README.md:86-101]().
- **`node.py` (`src/exo/testkit/node.py`)**: The entrypoint script executed for each node instance, initializing the node orchestration loop, API server, and routing components.
- **`PortLease` (`src/exo/testkit/ports.py`)**: Dynamically allocates unique TCP ports for discovery, Zenoh communication, and the FastAPI service for each node to prevent port collision on a single host.
- **Fault Injection & Resource Protection**: The harness supports `.kill()`, `.pause()`, `.resume()`, `.quit()`, and `.restart()` operations [src/exo/testkit/README.md:96](). Specifically, `.kill()` sends `SIGKILL` to the target node and its child runners while explicitly sparing Python's `multiprocessing.resource_tracker` so that named POSIX semaphores are unlinked correctly rather than leaking until system restart [src/exo/testkit/README.md:76-84]().

Sources: [src/exo/testkit/cluster.py:1-177](), [src/exo/testkit/README.md:1-101]()

---

## 2. Network Simulation and Routing Control

To test partition tolerance, split-brain recovery, and node dropouts without physical network hardware manipulation, `exo.testkit` incorporates a software-defined network simulation layer governed by `NetworkTable` and `NetSim` [src/exo/testkit/cluster.py:46-54]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Simulation Network View"]
        TestScenario["Test Scenario Scenario Setup"]
        RoutingController["NetworkTable (network_table.py)"]
    end

    subgraph CodeEntitySpace ["Simulated Transport Layer"]
        RoutingController -->|writes JSON state| EnvFile["EXO_TESTKIT_NETWORK Env Var"]
        EnvFile -->|reads on use| NetSim["NetSim (netsim.py)"]
        NetSim -->|intercepts frames| ZenohSwarm["Zenoh / P2P Swarm"]
        NetSim -->|applies rules| CutAction["CutMode: blackhole | reset"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow mapping from test scenario network commands to the simulated transport and `NetSim` inspection layer.*

### Network Table and Cuts
- **`NetworkTable` (`src/exo/testkit/network_table.py`)**: Maintains a real-time mapping of API ports, node binding addresses, and active network cuts (`Cut`) between node pairs [src/exo/testkit/network_table.py:31-40]().
- **Cut Modes (`CutMode`)**: 
  - `"blackhole"`: Packets vanish entirely, simulating a pulled cable or dropped Wi-Fi link where connections hang until TCP keepalive timeouts trigger [src/exo/testkit/network_table.py:19-21]().
  - `"reset"`: Connections are immediately refused and torn down with TCP RST flags [src/exo/testkit/network_table.py:20-21]().
- **Persistence**: Updates to the network topology are written atomically via temporary files to `EXO_TESTKIT_NETWORK`, allowing running node processes to poll and adapt to network changes instantaneously [src/exo/testkit/network_table.py:61-64]().

Sources: [src/exo/testkit/network_table.py:1-64](), [src/exo/testkit/cluster.py:46-54]()

---

## 3. Stub Engine Implementation

Because real MLX weights and hardware accelerators are absent in CI and test environments, `exo.testkit` substitutes the inference backend with a deterministic stub engine (`src/exo/testkit/stub/`) [src/exo/testkit/README.md:3-6]().

### Model Mocking and Directives
- **`StubModel` (`src/exo/testkit/cluster.py`)**: Generates custom model cards (e.g., `STUB_MODEL = ModelId("exo-testkit/stub-8l")`) with pre-configured layer counts, hidden sizes, and storage sizes [src/exo/testkit/cluster.py:64-144]().
- **File Pre-installation (`_install_model`)**: Automatically writes dummy model weights (`model.safetensors`) truncated to the required byte size and constructs valid HuggingFace-compatible manifests (`Manifest`) within each node's isolated `EXO_HOME` [src/exo/testkit/cluster.py:147-167]().
- **Directives (`expected_reply`)**: Test cases drive the stub engine using specific prompt directives (e.g., `[stub tokens=3000 rate=50]`) which dictate token generation speed, token count, and streaming behavior [src/exo/testkit/tests/test_scenarios.py:42-43]().

Sources: [src/exo/testkit/cluster.py:56-167](), [src/exo/testkit/tests/test_scenarios.py:41-45]()

---

## 4. Scenario and Deployment-Scenario Tests

The testkit suite is split into fast functional scenarios (`test_scenarios.py`) and long-running deployment resilience scenarios (`test_deployment_scenarios.py`) [src/exo/testkit/tests/test_scenarios.py:1-13](), [src/exo/testkit/tests/test_deployment_scenarios.py:1-24]().

| Test Suite File | Focus Area | Execution Target | Key Assertions |
| :--- | :--- | :--- | :--- |
| `test_scenarios.py` | Fast node coordination, master election, concurrent streaming chats, semaphore cleanup | Fast CI set (`pytest -m "cluster and not slow"`) [src/exo/testkit/README.md:11] | Every token arrives in order; killing nodes does not leak system semaphores [src/exo/testkit/tests/test_scenarios.py:141-181] |
| `test_deployment_scenarios.py` | Split-brain healing, deployment persistence, crash-loop limits, node restarts | Nightly suite (`pytest src/exo/testkit -m ""`) [src/exo/testkit/README.md:12] | Models launched by users survive network cuts, master changes, and recover consistency automatically [src/exo/testkit/tests/test_deployment_scenarios.py:85-114] |

Sources: [src/exo/testkit/tests/test_scenarios.py:1-181](), [src/exo/testkit/tests/test_deployment_scenarios.py:1-174]()

---

## 5. CI/CD Integration and Nightly Cluster Jobs

Cluster test execution is stratified across developer workflows and automated continuous integration:
1. **Pull Request CI (`pipeline.yml`)**: Runs the fast subset (`pytest -m "cluster and not slow"`) on Linux runners to validate core message routing, master failover, and basic inference streaming within roughly 5 minutes [src/exo/testkit/README.md:11-18]().
2. **Nightly CI (`cluster-nightly.yml`)**: Executes the complete scenario catalog (including `@pytest.mark.slow` deployment scenarios) across both macOS and Linux environments to uncover race conditions, timing sensitivities, and state divergence [src/exo/testkit/README.md:12-19]().
3. **Artifact Diagnosis**: Upon test failure, pytest preserves working directories (`tmp_path`) containing individual node logs (`exo.log`, `output.log`), timeline files (`timeline.log`), and diagnostics (`diagnose()`) detailing simulated network packets and active socket holders [src/exo/testkit/README.md:21-29]().

Sources: [src/exo/testkit/README.md:1-101]()

---

