<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 9 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [tests/binaries/hello_world](tests/binaries/hello_world)
- [tests/binaries/infinite_loop](tests/binaries/infinite_loop)
- [tests/binaries/qemu_arm_test](tests/binaries/qemu_arm_test)
- [tests/test_gdbplugin.py](tests/test_gdbplugin.py)
- [tests/test_gdbprotocol.py](tests/test_gdbprotocol.py)
- [tests/test_inceptionprotocol.py](tests/test_inceptionprotocol.py)
- [tests/test_qemutarget.py](tests/test_qemutarget.py)
- [tests/test_remote_memoryprotocol.py](tests/test_remote_memoryprotocol.py)

</details>



The Avatar² framework includes a comprehensive test suite designed to ensure the reliability of its multi-target orchestration capabilities. The suite covers everything from low-level protocol implementations to complex integration scenarios involving hardware-in-the-loop and peripheral emulation.

Testing is primarily driven by `pytest` and integrated into a CI/CD workflow that validates changes across multiple Python versions and architectures.

### Test Categories

The test suite is divided into several functional areas:

*   **Unit Tests**: Validate individual components like protocols (`GDBProtocol`, `RemoteMemoryProtocol`) and architecture definitions in isolation.
*   **Integration Tests**: Focus on the interaction between the `Avatar` orchestrator and specific targets, such as `QemuTarget` or `PyPandaTarget`.
*   **Smoke Tests**: High-level scripts that execute basic firmware samples to ensure the entire pipeline (loading, execution, and state transfer) is functional.
*   **Peripheral Tests**: Specialized tests for `pyperipheral` integration, ensuring Python-defined peripherals correctly handle I/O from emulated targets.

### Code Entity Mapping

The following diagram illustrates how the test suite interacts with the core Avatar² components.

**Test Suite to Core Component Mapping**
```mermaid
graph TD
    subgraph "Test Suite"
        A["pytest / unittest"]
        B["tests/test_qemutarget.py"]
        C["tests/test_gdbprotocol.py"]
        D["tests/test_remote_memoryprotocol.py"]
    end

    subgraph "Avatar² Core"
        E["avatar2.Avatar"]
        F["avatar2.targets.QemuTarget"]
        G["avatar2.protocols.gdb.GDBProtocol"]
        H["avatar2.protocols.remote_memory.RemoteMemoryProtocol"]
    end

    B -->|Instantiates| E
    B -->|Tests| F
    C -->|Tests| G
    D -->|Tests| H
    F -->|Uses| G
    F -->|Uses| H
```
**Sources:** [tests/test_qemutarget.py:9-14](), [tests/test_gdbprotocol.py:10-11](), [tests/test_remote_memoryprotocol.py:9-12]()

---

### CI Workflow

Avatar² uses GitHub Actions for Continuous Integration. The workflow automates the environment setup, including the compilation of `avatar-qemu` and `PANDA`, before running the test matrix.

| Step | Description | Key Commands / Files |
| :--- | :--- | :--- |
| **Dependency Setup** | Installs `cmake`, `libcapstone`, and `gdb-multiarch`. | [.github/workflows/continuous_integration.yml:30-37]() |
| **Target Build** | Compiles the custom QEMU and PANDA endpoints. | [.github/workflows/continuous_integration.yml:52-57]() |
| **Execution** | Runs tests across Python 3.7, 3.8, and 3.9. | [.github/workflows/continuous_integration.yml:21-21]() |
| **Architecture Coverage** | Explicitly tests `ARM` and `MIPS` targets. | [.github/workflows/continuous_integration.yml:70-93]() |

**Sources:** [.github/workflows/continuous_integration.yml:1-131]()

---

### Unit & Integration Tests

These tests verify the core mechanics of target control and protocol communication.

*   **QemuTarget Lifecycle**: Tests found in `test_qemutarget.py` verify target initialization, single-stepping, and memory R/W operations [tests/test_qemutarget.py:128-165]().
*   **Protocol Integrity**: `test_gdbprotocol.py` ensures that `GDBProtocol` correctly handles register access and breakpoint management [tests/test_gdbprotocol.py:77-122]().
*   **Remote Memory**: `test_remote_memoryprotocol.py` validates the POSIX message queue-based IPC used for forwarding memory requests between targets [tests/test_remote_memoryprotocol.py:25-53]().

For details, see [Unit & Integration Tests](#9.1).

---

### Smoke Tests & PyPeripheral Tests

Smoke tests provide a "big picture" validation by running actual binaries.

*   **Binary Testing**: The suite uses pre-compiled binaries like `hello_world` and `infinite_loop` to verify that GDB plugins and server components can attach and control execution [tests/test_gdbplugin.py:84-147]().
*   **PyPeripheral Integration**: Validates the ability to attach Python-based peripheral models to a `QemuTarget` using the `avatar-rmemory` device [tests/test_qemutarget.py:93-95]().
*   **Hardware Simulation**: `test_inceptionprotocol.py` uses a `FakeCortexM3` class to simulate hardware responses for testing the Inception protocol without requiring physical debuggers [tests/test_inceptionprotocol.py:15-81]().

For details, see [Smoke Tests & PyPeripheral Tests](#9.2).

### Test Environment Layout

The test suite relies on a specific directory structure for binaries and temporary files.

**Test Resource Relationship**
```mermaid
graph LR
    subgraph "Filesystem"
        BIN["tests/binaries/"]
        TMP["/tmp/testava/"]
    end

    subgraph "Tests"
        QT["QemuTargetTestCase"]
        GP["GdbPluginTestCase"]
    end

    QT -->|Loads| BIN
    QT -->|Writes Firmware| TMP
    GP -->|Spawns| BIN
```
**Sources:** [tests/test_qemutarget.py:18-20](), [tests/test_gdbplugin.py:24-31]()

---

