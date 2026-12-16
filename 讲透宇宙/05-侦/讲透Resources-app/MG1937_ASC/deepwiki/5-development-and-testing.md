<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · page 5 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__init__.py](src/__init__.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page covers the development layout, test harness orchestration, and packaging conventions for the Droid ASC codebase. Development and testing infrastructure centers around automated regression validation via end-to-end command-line tests and a structured source hierarchy separating client-side orchestration from core analysis engines.

For comprehensive details on running validation suites, see [Test Harness](#5.1). For details on source tree organization and packaging initialization, see [Package Layout and Ignore Rules](#5.2).

---

## 5.1 Test Harness

The test harness is implemented in `tests/run_tests.py` and automates end-to-end validation of the tool by executing CLI commands against a test APK [tests/run_tests.py:1-51](). The harness configures workspace paths, locates the CLI entry point `agent_operator.py`, and invokes specific decompilation tasks such as resolving class definitions [tests/run_tests.py:6-18]().

```mermaid
title "Test Harness Execution Flow"
graph TD
    A["MainEntrypoint" /tests/run_tests.py:35-51/] --> B["CleanTempDirectory" /tests/run_tests.py:36-39/]
    B --> C["LocateMeituanApk" /tests/run_tests.py:9-48/]
    C --> D["ExecuteRunTest" /tests/run_tests.py:12-33/]
    D --> E["SubprocessRunAgent" /tests/run_tests.py:18-22/]
    E --> F["VerifyOutputAndReturnCode" /tests/run_tests.py:28-33/]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```

Sources: [tests/run_tests.py:1-51]()

For detailed documentation on how to write new tests, configure environment variables, and interpret failure codes, refer to [Test Harness](#5.1).

---

## 5.2 Package Layout and Ignore Rules

The source tree is divided into distinct packages under the `src/` directory, separating client-side UI and APK extraction logic from core analysis and DEX reconstruction algorithms. Package namespaces are initialized using module files such as `src/__init__.py` [src/__init__.py:1-1](). 

```mermaid
title "Source Package Hierarchy"
graph TD
    Root["WorkspaceRoot" /src/__init__.py:1-1/] --> Client["AscClientPackage" /src/asc_client/]
    Root --> Core["AscCorePackage" /src/asc_core/]
    Client --> ApkHandler["ApkAccessAndUI" /src/asc_client/]
    Core --> DexEngine["MinimalDexReconstruction" /src/asc_core/]

    style Root fill:none
    style Client fill:none
    style Core fill:none
    style ApkHandler fill:none
    style DexEngine fill:none
```

Sources: [src/__init__.py:1-1]()

For detailed specifications regarding module exports, internal package boundaries, and version control exclusion rules, refer to [Package Layout and Ignore Rules](#5.2).

---

