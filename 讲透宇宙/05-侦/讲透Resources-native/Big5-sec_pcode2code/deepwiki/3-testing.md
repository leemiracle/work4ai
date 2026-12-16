<!-- source: DeepWiki mcp.deepwiki.com · repo Big5-sec/pcode2code · page 3 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/integration/integration_tests.py](tests/integration/integration_tests.py)
- [tests/integration_tests2.py](tests/integration_tests2.py)

</details>



The testing framework for `pcode2code` relies on a fixture-driven integration test strategy [tests/integration/integration_tests.py:6-80] that validates decompiled output against expected VBA syntax. Because `pcode2code` translates low-level VBA p-code into readable high-level source code, integration tests ensure semantic correctness across various language constructs, control flow statements, and intrinsic operations.

For detailed information on specific testing components, refer to the child pages:
- [Integration Test Harness](#3.1)
- [Test Fixtures and Corpora](#3.2)
- [Office Document Samples](#3.3)

---

## Test Architecture Overview

The integration testing infrastructure is driven by standard `unittest` cases [tests/integration/integration_tests.py:82-96] that discover feature-specific subdirectories, pass raw p-code input streams into the decompiler engine, and evaluate the resulting text line-by-line against gold-standard expected outputs [tests/integration/integration_tests.py:65-79].

```mermaid
graph TD
    subgraph "Test Framework"
        A["tests/integration/integration_tests.py:TestOutput"] -->|initializes| B["tests/integration/integration_tests.py:Processor"]
        B -->|walks directories| C["os.walk"]
        C -->|reads feature fixtures| D["expected / input"]
    end
    subgraph "Decompilation Execution"
        B -->|calls| E["pcode2code.process"]
        E -->|returns output| F["Processor.check_output"]
        F -->|scores line diffs| G["Assertion / Results"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `tests/integration/integration_tests.py:6-96`

---

## Sub-Topics and Child Pages

### 3.1 Integration Test Harness
The test harness consists of core processing logic implemented in `tests/integration/integration_tests.py` alongside an experimental variant `tests/integration_tests2.py`. The `Processor` class handles directory traversal, invocation of `pcode2code.process()`, and calculation of defect scores via line-by-line comparison [tests/integration/integration_tests.py:6-80]. 

For details, see [Integration Test Harness](#3.1).

Sources: `tests/integration/integration_tests.py:6-80`, `tests/integration_tests2.py:6-70`

### 3.2 Test Fixtures and Corpora
Feature-specific test fixtures isolate distinct language features (such as assertions, loops, macro structures, and select cases). Each fixture directory contains input streams and corresponding `expected` output files used by the test runner.

For details, see [Test Fixtures and Corpora](#3.2).

Sources: `tests/integration/integration_tests.py:65-79`

### 3.3 Office Document Samples
End-to-end validation utilizes real-world `.xlsm` and `.docm` macro-enabled Office documents in both normal and `_EvilClippy` VBA-stomped states. These samples confirm the pipeline's ability to handle raw binary OLE2 structures and stripped project streams.

For details, see [Office Document Samples](#3.3).

Sources: `tests/__init__.py:1-1`

---

