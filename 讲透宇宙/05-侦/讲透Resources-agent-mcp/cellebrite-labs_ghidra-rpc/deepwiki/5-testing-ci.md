<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 5 Testing & CI · fetched 2026-11-16 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_integration.py](tests/test_integration.py)

</details>



## Purpose and Scope

This page provides an overview of the test strategy used in `ghidra-rpc`. The test suite balances fast, isolated unit tests using mocks with comprehensive integration tests running against a real, live Ghidra headless daemon. Continuous integration (CI) workflows automate running unit tests across multiple operating systems and Python versions, as well as validating real dependency installs and CLI entrypoints.

For technical details, see the child pages:
- [Unit Tests](#5.1) — covers `test_cli.py`, `test_client.py`, `test_protocol.py`, `test_session_registry.py`, `test_address_format.py`, `test_search_decompiled.py`, `test_gui_context.py`, and `conftest` fixtures.
- [Integration Test Suite](#5.2) — covers the module-scoped daemon fixture, RPC surface coverage, write-op cleanup, and transaction wedge regressions in `tests/test_integration.py` [tests/test_integration.py:1-41]().
- [CI Workflows & Release Notes](#5.3) — covers GitHub Actions workflows (`tests.yml`, `integration.yml`), changelog conventions, and contributor documentation (`AGENTS.md`/`CLAUDE.md`).

---

## High-Level Test Strategy

The testing architecture is split into two primary layers:
1. **Unit Tests**: Run instantly without a Ghidra installation or JVM runtime. They rely on standard mocking and check wire protocol serialization, client CLI commands, address formatting, and session registries.
2. **Integration Tests**: Execute against a background headless Ghidra daemon instance loading a real compiled test binary (`tests/fixtures/testapp`) [tests/test_integration.py:1-41]().

```mermaid
graph TD
    subgraph "Unit Test Suite (No JVM)"
        UT[pytest tests/ --ignore=tests/test_integration.py]
        UT --> TC[test_cli.py]
        UT --> TClient[test_client.py]
        UT --> TP[test_protocol.py]
        UT --> TSR[test_session_registry.py]
        UT --> TAF[test_address_format.py]
    end

    subgraph "Integration Test Suite (Live JVM)"
        IT[GHIDRA_INSTALL_DIR=/path/to/ghidra pytest tests/test_integration.py]
        IT --> Daemon[Headless Ghidra Daemon]
        Daemon --> Bin[tests/fixtures/testapp]
        Daemon --> RPC[Full RPC Surface Coverage]
    end

    Sources: [.github/workflows/tests.yml:38-60(), tests/test_integration.py:1-41()]
```

---

## Unit Tests vs. Integration Tests

| Dimension | Unit Tests | Integration Tests |
| :--- | :--- | :--- |
| **Dependencies** | Python, `click`, `pytest` | Full Ghidra 11+ suite, `pyghidra`, `jpype1` |
| **Environment** | Any OS / Python version (`ubuntu`, `macos`, `windows`, Py 3.11-3.13) | Requires `GHIDRA_INSTALL_DIR` set [tests/test_integration.py:54-70()] |
| **Execution Speed** | Seconds (`--ignore=tests/test_integration.py`) [.github/workflows/tests.yml:60()] | Several minutes (JVM startup & analysis) [tests/test_integration.py:74-76()] |
| **Scope** | CLI parsing, protocol framing, client state, mocks | Real analysis, decompilation, memory reads/writes, transactions |

Sources: [.github/workflows/tests.yml:19-61(), tests/test_integration.py:52-79()]

---

## Continuous Integration Workflows

CI is managed through GitHub Actions workflows under `.github/workflows/` [.github/workflows/tests.yml:1-91()]. 

1. **Unit Job**: Runs across `ubuntu-latest`, `macos-latest`, and `windows-latest` for Python 3.11, 3.12, and 3.13 [.github/workflows/tests.yml:19-28()]. Explicitly avoids installing `pyghidra` and `jpype1` to mechanically enforce that no tool modules import JVM libraries at the top-level scope [.github/workflows/tests.yml:36-43()].
2. **Install Job**: Uses `astral-sh/setup-uv` to verify that real package dependencies (`pyghidra`, `jpype1`) install cleanly, console scripts resolve, and instance discovery operates correctly on clean state directories [.github/workflows/tests.yml:62-91()].

For further details on CI pipelines, see [CI Workflows & Release Notes](#5.3).

Sources: [.github/workflows/tests.yml:1-91()]

---

