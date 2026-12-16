<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 7 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The testing suite for ReAgent ensures the correctness of binary analysis integration, agent orchestration loops, candidate overlay safety, and configuration loaders. This is a parent page providing a high-level overview of test organization, shared fixtures, and regression guarantees. 

For granular implementation details, refer to the child pages:
- [Test Layout and Fixtures](#7.1)
- [Regression and Safety Tests](#7.2)

---

## Test Suite Architecture and Organization

ReAgent utilizes `pytest` to coordinate unit, integration, and safety evaluations. The test suite is organized around the core domains of the application, including configuration loading, backend abstraction, candidate overlay compilation, and LLM orchestration. 

Shared test fixtures are centralized in `tests/conftest.py`, providing paths to common static inputs such as configuration templates, source snippets, and hook definitions [tests/conftest.py:1-28]().

```mermaid
graph TD
    A["Test Suite Root"] --> B["tests/conftest.py"]
    B --> C["fixtures_dir fixture"]
    B --> D["sample_config_path fixture"]
    B --> E["sample_source_path fixture"]
    B --> F["sample_hooks_path fixture"]
    
    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
```
*Sources: [tests/conftest.py:1-28]()*

---

## Test Layout and Fixtures

The `tests/` directory houses modular test suites corresponding to internal subsystem boundaries. Shared test assets—such as sample YAML configurations, decompiled source mocks, and CSV hook definitions—are loaded via standard `pytest` fixtures defined in `tests/conftest.py` [tests/conftest.py:1-28](). Furthermore, the suite employs custom test markers (such as `llm` and `ghidra`) to cleanly separate offline unit tests from integration tests requiring external runtime dependencies or local Ghidra installations.

For detailed documentation on directory layout, fixture providers, and custom marker configurations, see [Test Layout and Fixtures](#7.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Test Scope & Organization"]
        N1["Configuration Tests"]
        N2["Backend Integration"]
        N3["Overlay Safety"]
    end
    subgraph CodeEntitySpace["Code Artifacts"]
        C1["tests/conftest.py"]
        C2["tests/fixtures/sample_config.yaml"]
        C3["tests/fixtures/sample_source.cpp"]
        C4["tests/fixtures/sample_hooks.csv"]
    end
    N1 --> C1
    N1 --> C2
    N2 --> C3
    N3 --> C4
    
    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:1px
```
*Sources: [tests/conftest.py:1-28]()*

---

## Regression and Safety Tests

ReAgent enforces strict verification and safety boundaries, particularly when executing candidate overlays, compiling patched binaries, or running diagnostic hooks. Regression suites guard against audit failures, validate evidence gap detection logic, and verify that shell commands adhere to portable execution policies.

For specific coverage regarding regression scripts, safety sandboxing, and overlay invariants, see [Regression and Safety Tests](#7.2).

```mermaid
graph TD
    subgraph ExecutionBoundaries["Safety & Regression Domains"]
        S1["Audit Regressions"]
        S2["Evidence Gap Checks"]
        S3["Portable Commands"]
        S4["Overlay Sandbox"]
    end
    
    style ExecutionBoundaries fill:none,stroke:#333,stroke-width:2px
```
*Sources: [tests/conftest.py:1-28]()*

---

