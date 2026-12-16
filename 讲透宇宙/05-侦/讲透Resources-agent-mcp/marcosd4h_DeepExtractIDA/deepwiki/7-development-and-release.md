<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 7 Development and Release · fetched 2026-11-16 -->

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/extractor_core.py](deep_extract/extractor_core.py)
- [deep_extract/imports_globals_helpers.py](deep_extract/imports_globals_helpers.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the testing infrastructure, continuous integration (CI), and release packaging workflows for the DeepExtractIDA codebase. Because DeepExtractIDA integrates deeply with IDA Pro's proprietary runtime environment, testing requires architectural separation to execute unit and smoke tests independently of the GUI or headless IDA binary. 

For deep technical details, see the respective child pages:
- [Test Suite](#7.1) — pytest layout, conftest IDA stubs, smoke/unit tests per module.
- [CI and Release Workflow](#7.2) — GitHub Actions release.yml packaging, .gitignore, licensing, assets.

---

## 7.1 Test Suite
The DeepExtractIDA test suite is structured around pytest and utilizes a custom bootstrap configuration to isolate IDA-free modules [tests/conftest.py:1-12](). Because the main package initialization imports IDA-bound modules like `pe_context_extractor.py` and `gui_dialog.py`, standard imports outside an active IDA Pro session would fail [tests/conftest.py:1-10](). 

To overcome this, `tests/conftest.py` establishes a lightweight package stub in `sys.modules` and dynamically loads IDA-free submodules using `importlib.util` [tests/conftest.py:21-37](). This allows core data-processing and serialization utilities—such as `imports_globals_helpers.py`, `schema.py`, and generator modules—to be thoroughly unit-tested under standard CI runners without requiring an IDA Pro license or binary installation [tests/conftest.py:40-51]().

```mermaid
graph TD
    A["pytest_runner"] --> B["tests/conftest.py"]
    B --> C["_ensure_pkg_stub"]
    C --> D["sys_modules_deep_extract"]
    D --> E["_load_isolated_logging_utils"]
    D --> F["_load_isolated_schema"]
    D --> G["_load_isolated_imports_globals_helpers"]
    G --> H["Unit_Tests"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Test isolation and dynamic module loading architecture.*

Sources: [tests/conftest.py:1-51](), [deep_extract/imports_globals_helpers.py:1-12]()

For details, see [Test Suite](#7.1).

---

## 7.2 CI and Release Workflow
Automated release packaging and continuous integration are driven through GitHub Actions workflows (such as `release.yml`). These workflows manage code linting, test execution via pytest, and the bundling of release assets. Packaging tasks assemble the required IDA plugin manifest (`ida-plugin.json`), vendor dependencies (such as `pefile`), and core Python scripts into a clean distribution layout while respecting `.gitignore` exclusions.

The release pipeline ensures that generated archives contain all necessary components for deployment into an IDA Pro user directory, including bundled configuration files (`apisets.json`, `dangerous_apis.json`) and output generation templates.

```mermaid
graph TD
    A["Git_Tag_Push"] --> B["GitHub_Actions_Workflow_release_yml"]
    B --> C["Run_Pytest_Suite"]
    C --> D["Bundle_Assets_and_Manifest"]
    D --> E["Publish_GitHub_Release"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: CI release pipeline and artifact packaging flow.*

Sources: [tests/conftest.py:1-51](), [deep_extract/extractor_core.py:72-100]()

For details, see [CI and Release Workflow](#7.2).

---

