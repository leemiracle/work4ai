<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 7 Development & Testing · fetched 2026-11-19 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_addon_manager.py](tests/test_addon_manager.py)
- [tests/test_hunyuan_import_security.py](tests/test_hunyuan_import_security.py)
- [tests/test_server_threading.py](tests/test_server_threading.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the development workflow, Python package configuration, asset bundling, and test architecture for `mcp-for-blender`. For detailed information regarding package layout, dependency management, or test suite design, refer to the child pages:
- [Packaging & Dependencies](#7.1)
- [Test Suite](#7.2)

Sources: `pyproject.toml:1-40` [pyproject.toml:1-39](), `tests/conftest.py:1-12` [tests/conftest.py:1-11]()

---

## 7.1 Packaging & Dependencies
`mcp-for-blender` uses modern Python packaging standards governed by `pyproject.toml` [pyproject.toml:1-39](). It relies on `setuptools` as the build backend and requires Python `>=3.10` [pyproject.toml:6-29](). 

Key packaging aspects include:
- **Source Layout:** Python source files are organized under `src/blender_mcp/` [pyproject.toml:31-32]().
- **Bundled Assets:** The addon code (`addon.py`), documentation guides (`guides/*.md`), and viewport apps (`apps/*.html`) are bundled directly into the package data using `[tool.setuptools.package-data]` [pyproject.toml:34-35]().
- **Console Scripts:** The entry point script `mcp-for-blender` invokes `blender_mcp.server:main` [pyproject.toml:20-21]().

For full details on dependency locks, workspace setup, and console scripts, see [Packaging & Dependencies](#7.1).

### Packaging & Entry Point Mapping

Title: "Packaging & Console Script Entry Mapping"
```mermaid
graph LR
    PyProject["pyproject.toml"] -->|"project.scripts"| ScriptEntry["mcp-for-blender = blender_mcp.server:main"]
    PyProject -->|"tool.setuptools.package-data"| BundledData["bundled/addon.py, apps/*.html, guides/*.md"]
    ScriptEntry --> ServerModule["src/blender_mcp/server.py"]
    BundledData --> AddonMgr["src/blender_mcp/addon_manager.py"]
```
Sources: `pyproject.toml:20-22` [pyproject.toml:20-22](), `pyproject.toml:34-35` [pyproject.toml:34-35]()

Sources: `pyproject.toml:1-40` [pyproject.toml:1-39]()

---

## 7.2 Test Suite
The test suite validates server behavior, threading correctness, security guards, and addon installation mechanics without requiring a live Blender executable in standard unit tests. Tests reside in the `tests/` directory and use `pytest` [pyproject.toml:23-25]().

Highlights of the testing architecture include:
- **AST Server Lifting & Stubs:** Tests like `tests/test_server_threading.py` parse `addon.py` via AST (`_load_server_class()`) and execute `BlenderMCPServer` against mocked `bpy` modules to check thread safety and queue drainage [tests/test_server_threading.py:38-94]().
- **Addon Handshake & Versioning:** `tests/test_addon_manager.py` verifies protocol version synchronization (`EXPECTED_ADDON_PROTOCOL_VERSION`) and addon installation workflows [tests/test_addon_manager.py:1-65]().
- **Security & Sandboxing:** Regression tests like `tests/test_hunyuan_import_security.py` ensure safe handling of external assets and path traversal (zip-slip) protections [tests/test_hunyuan_import_security.py:1-150]().

For comprehensive details on test harnesses, conftest fakes, and mock patterns, see [Test Suite](#7.2).

### Test Execution Architecture

Title: "Test Execution Architecture & AST Server Lifting"
```mermaid
graph TD
    Root["REPO_ROOT"] --> AddonFile["addon.py"]
    TestFile["tests/test_server_threading.py"] -->|"_load_server_class()"| ASTParser["ast.parse()"]
    ASTParser --> ClassDef["BlenderMCPServer"]
    ClassDef --> StubNamespace["exec() with bpy Stubs"]
    StubNamespace --> TestCases["test_client_thread_never_registers_a_timer()"]
    StubNamespace --> QueueTests["test_command_is_queued_not_executed_on_client_thread()"]
```
Sources: `tests/test_server_threading.py:38-94` [tests/test_server_threading.py:38-94](), `tests/conftest.py:10-11` [tests/conftest.py:10-11]()

Sources: `tests/test_server_threading.py:1-202` [tests/test_server_threading.py:1-202](), `tests/test_addon_manager.py:1-191` [tests/test_addon_manager.py:1-191](), `tests/test_hunyuan_import_security.py:1-151` [tests/test_hunyuan_import_security.py:1-150]()

---

