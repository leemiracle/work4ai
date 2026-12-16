<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/ghidra-headless-mcp · page 3 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



The `ghidra-headless-mcp` project employs a multi-tier testing strategy designed to balance developer velocity with rigorous integration validation. Because Ghidra requires a Java Virtual Machine (JVM) and significant initialization time, the infrastructure allows for testing the MCP protocol and tool logic using a simulated environment before promoting tests to a live Ghidra instance.

### Multi-Tier Strategy

The testing strategy is divided into three primary tiers, managed via `pytest` markers defined in [pyproject.toml:46-50]():

1.  **Fake Backend (Unit/Functional):** Uses `FakeGhidraBackend` [ghidra_headless_mcp/fake_ghidra.py:12-13]() to test tool registration, argument parsing, and state transitions without a JVM.
2.  **Socket/Protocol:** Validates the JSON-RPC framing and server lifecycle over TCP localhost connections.
3.  **Live Ghidra (Integration):** Uses `GhidraBackend` [ghidra_headless_mcp/backend.py:53-54]() and `pyghidra` to execute tools against real binaries, ensuring semantic correctness.

### Testing Architecture Overview

The following diagram illustrates how the testing entities interact with the system under test (SUT).

**Test Environment and Component Mapping**

```mermaid
graph TD
    subgraph "Test Space"
        A["pytest"] --> B["conftest.py"]
        B --> C["tool_harness.py"]
        D["fuzzer.py"] --> C
    end

    subgraph "Code Entity Space (SUT)"
        C --> E["SimpleMcpServer"]
        E --> F["GhidraBackend (Live)"]
        E --> G["FakeGhidraBackend (Sim)"]
        F --> H["pyghidra / JVM"]
        G --> I["_FakeSession (State)"]
    end

    subgraph "Data Space"
        J["hello.c / hello (Fixture)"]
        K["Seed State / Context"]
    end

    B -.-> J
    D -.-> K
```

Sources: [tests/conftest.py:14-71](), [ghidra_headless_mcp/server.py:19-21](), [ghidra_headless_mcp/fake_ghidra.py:12-30]()

### Test Fixtures and Harness

The testing infrastructure relies on a centralized set of fixtures in `conftest.py` to manage backend lifecycles. 

*   **`fake_server`**: Provides a `SimpleMcpServer` backed by `FakeGhidraBackend` [tests/conftest.py:39-40]().
*   **`real_server`**: Provides a server backed by a live `GhidraBackend`, requiring `GHIDRA_INSTALL_DIR` [tests/conftest.py:69-70]().
*   **`sample_binary_path`**: Automatically compiles `tests/fixtures/hello.c` into a target binary for integration tests [tests/conftest.py:15-30]().

A specialized `tool_harness.py` provides helpers like `call_tool` and `call_tool_content` to abstract the JSON-RPC request/response cycle, allowing tests to focus on tool logic rather than protocol framing.

For details, see [Test Fixtures and Harness](#3.1).

Sources: [tests/conftest.py:14-71]()

### Test Suites

The codebase includes several specialized test modules to ensure comprehensive coverage:

| Test Module | Purpose | Target |
| :--- | :--- | :--- |
| `test_server.py` | Protocol and JSON-RPC compliance | `SimpleMcpServer` |
| `test_all_tools_smoke.py` | Parametrized check that all 212 tools can be invoked | Both Backends |
| `test_fake_backend_categories.py` | Validates simulated logic for listing, memory, etc. | `FakeGhidraBackend` |
| `test_backend_integration.py` | Real-world binary analysis and modification | `GhidraBackend` |
| `test_registry_consistency.py` | Ensures tool metadata and categories are synced | `ToolRegistry` |

For details, see [Test Suites](#3.2).

Sources: [pyproject.toml:71-75](), [CHANGELOG.md:15-16]()

### Fuzzer and Fuzz Support

To handle the complexity of 212 tools, the project includes a `fuzzer.py` and `fuzz_support.py`. This tier performs automated exploration of the tool space by generating valid and semi-valid arguments based on `ToolContext` and `LiveSeedState` [ghidra_headless_mcp/fuzzer.py]().

**Fuzzing Data Flow**

```mermaid
graph LR
    subgraph "Fuzz Engine"
        A["fuzzer.py"] --> B["Mutation Engine"]
        B --> C["tool_arguments()"]
    end

    subgraph "State Management"
        D["LiveSeedState"] --> E["seed_live_state()"]
        E --> F["Template Project"]
        F --> G["Cloned Session"]
    end

    C --> H["SimpleMcpServer.call_tool()"]
    G --> H
```

The fuzzer uses a "template-and-clone" pattern for live tests, ensuring that each fuzzing round starts from a clean, known state of the Ghidra database without re-analyzing the binary.

For details, see [Fuzzer and Fuzz Support](#3.3).

Sources: [ghidra_headless_mcp/fuzzer.py:73-75]()

---

