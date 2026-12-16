<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 5 Testing, Fuzzing and CI · fetched 2026-11-16 -->

# Testing, Fuzzing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope
This page provides an overview of the quality infrastructure for `binary-ninja-headless-mcp`, encompassing the mock licensing backend, feature fuzzers, wire-level lifecycle fuzzers, pytest test suites, and GitHub Actions continuous integration workflows. 

As a parent page, this document outlines the high-level architecture of the testing ecosystem. For detailed breakdowns, refer to the child pages:
- [Fake Binary Ninja Backend](#5.1)
- [Feature Fuzzer](#5.2)
- [Lifecycle Fuzzer and Adversarial Tests](#5.3)
- [Test Suite Organization and CI](#5.4)

---

## Quality Infrastructure Overview

The quality ecosystem ensures protocol conformance, robustness against malformed inputs, and license-free execution in headless environments. The system combines unit tests, integration tests against compiled fixtures, a complete mock Binary Ninja API (`fake_binja.py`), automated schema fuzzers, and a GitHub Actions CI runner.

```mermaid
graph TD
    subgraph "CI & Quality Workflow [.github/workflows/ci.yml]"
        CI[("GitHub Actions Job: quality")]
        Ruff[("Ruff Format & Lint")]
        Pytest[("Pytest Test Suite")]
    end

    subgraph "Test Execution Context [tests/conftest.py]"
        RealBackend["BinjaBackend (Real License)"]
        FakeBackend["BinjaBackend (fake_binja.py)"]
        Server["SimpleMcpServer"]
    end

    subgraph "Fuzzing & Adversarial"
        FeatureFuzz["McpFeatureFuzzer"]
        LifecycleFuzz["LifecycleFuzzer / WireClient"]
    end

    CI --> Ruff
    CI --> Pytest
    Pytest --> RealBackend
    Pytest --> FakeBackend
    Pytest --> FeatureFuzz
    Pytest --> LifecycleFuzz
    RealBackend --> Server
    FakeBackend --> Server

    classDef default font-family:monospace;
```
*Sources: [.github/workflows/ci.yml:1-33](), [tests/conftest.py:1-44]()*

---

## 5.1. Fake Binary Ninja Backend
To run tests and headless instances without requiring an active Binary Ninja commercial or personal license, the package includes a mock module architecture. This subsystem emulates core Binary Ninja data structures, views, functions, symbols, and low-level intermediate language (LLIL) objects.

For details, see [Fake Binary Ninja Backend](#5.1).
*Sources: [.github/workflows/ci.yml:10-11]()*

---

## 5.2. Feature Fuzzer
The feature fuzzer exercises the complete tool catalog systematically. Using `McpFeatureFuzzer` alongside `LocalMcpClient` and `FuzzState`, it performs catalog sweeps, generates randomized schema-driven arguments, tests various tool categories, and generates error reports against configurable thresholds.

For details, see [Feature Fuzzer](#5.2).
*Sources: [tests/conftest.py:1-44]()*

---

## 5.3. Lifecycle Fuzzer and Adversarial Tests
Adversarial testing validates state machine resilience, concurrent request handling, race conditions, and session cancellation. `LifecycleFuzzer` and `WireClient` drive state transitions, record execution traces in `trace.jsonl`, and utilize mock modules like `ControlledModule` and `ControlledView` to simulate faults and slow operations.

For details, see [Lifecycle Fuzzer and Adversarial Tests](#5.3).
*Sources: [tests/conftest.py:1-44]()*

---

## 5.4. Test Suite Organization and CI
The test suite resides in the `tests/` directory, leveraging pytest fixtures (such as `sample_binary_path`, `real_backend`, and `real_server`) compiled from source fixtures like `hello.c` and `binja_cli_native.c`. It runs AST-based registry consistency checks, CLI regression checks, and native coverage tests. 

```mermaid
graph TD
    subgraph "Test Suite [tests/]"
        Conftest["conftest.py\n- sample_binary_path()\n- real_backend()\n- real_server()"]
        Fixtures["fixtures/\n- hello.c\n- binja_cli_native.c"]
        Tests["Pytest Execution\n- Registry AST Tests\n- CLI Regression Tests"]
    end

    subgraph "CI Pipeline [.github/workflows/ci.yml]"
        Action["GitHub Actions\n- ubuntu-latest\n- Python 3.11\n- BINJA_NINJA_HEADLESS_MCP_FAKE_BACKEND=1"]
    end

    Action --> Tests
    Conftest --> Tests
    Fixtures --> Conftest

    classDef default font-family:monospace;
```
*Sources: [.github/workflows/ci.yml:1-33](), [tests/conftest.py:1-44]()*

For details, see [Test Suite Organization and CI](#5.4).

---

