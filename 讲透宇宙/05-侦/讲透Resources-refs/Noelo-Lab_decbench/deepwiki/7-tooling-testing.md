<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/decbench · page 7 Tooling & Testing · fetched 2026-11-16 -->

# Tooling & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [docker/compile.Dockerfile](docker/compile.Dockerfile)
- [projects/sailr/libacl.toml](projects/sailr/libacl.toml)
- [scripts/compile_all.py](scripts/compile_all.py)
- [scripts/finalize_results.py](scripts/finalize_results.py)
- [scripts/rebuild_function_data.py](scripts/rebuild_function_data.py)
- [scripts/repair_decompiled_flags.py](scripts/repair_decompiled_flags.py)
- [tests/test_compile_all_driver.py](tests/test_compile_all_driver.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the operational scripts, container images, and testing infrastructure that drive the `decbench` binary decompiler benchmark. Decbench relies on a robust suite of containerized environments, standalone Python drivers, and regression tests to manage compilation, execution, and artifact verification across diverse decompiler backends.

For deep technical details, implementation specifics, and execution guides, refer to the child pages:
- Operational Scripts: See [Operational Scripts](#7.1)
- Docker Images: See [Docker Images](#7.2)
- Test Suite: See [Test Suite](#7.3)

---

## 7.1 Operational Scripts
Decbench provides orchestration scripts under the `scripts/` directory to handle bulk corpus compilation, result finalization, tree auditing, and flag repair. These drivers interface directly with core pipeline components to enable parallelized builds and reproducible scoreboards without manual intervention.

The compilation driver `scripts/compile_all.py` [scripts/compile_all.py:1-198]() manages parallel builds using a process pool [scripts/compile_all.py:153-157]() and persists binaries under structured output directories for subsequent decompiler evaluation stages. Results finalization and integrity auditing are handled by `scripts/finalize_results.py` [scripts/finalize_results.py:1-77](), while auxiliary repair tools like `scripts/repair_decompiled_flags.py` [scripts/repair_decompiled_flags.py:1-174]() and `scripts/rebuild_function_data.py` [scripts/rebuild_function_data.py:1-267]() maintain dataset consistency across overlay updates.

Diagram: Operational Scripts to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["BulkCompilationDriver"] -->|drives| CS1["compile_project"]
        NS2["ResultFinalizer"] -->|invokes| CS2["finalize_tree"]
        NS3["FlagRepairUtility"] -->|mutates| CS3["FunctionData"]
        NS4["DataRebuilder"] -->|reads| CS4["DiskReader"]
    end
    subgraph "CodeEntitySpace"
        CE1["scripts/compile_all.py"] -->|calls| CC1["decbench.pipeline.compile::compile_project"]
        CE2["scripts/finalize_results.py"] -->|calls| CC2["decbench.results_store::finalize_tree"]
        CE3["scripts/repair_decompiled_flags.py"] -->|updates| CC3["decbench.models.function_data::FunctionData"]
        CE4["scripts/rebuild_function_data.py"] -->|uses| CC4["DiskReader"]
    end
```
Sources: [scripts/compile_all.py:1-198](), [scripts/finalize_results.py:1-77](), [scripts/repair_decompiled_flags.py:1-38](), [scripts/rebuild_function_data.py:1-70]()

For details, see [Operational Scripts](#7.1).

---

## 7.2 Docker Images
To isolate build environments and decompiler dependencies, Decbench uses containerized tooling defined in the `docker/` directory. The compilation image `docker/compile.Dockerfile` [docker/compile.Dockerfile:1-42]() provides cross-compilation toolchains (including `gcc-arm-none-eabi` and `mingw-w64`) and build utilities without dragging in heavy static analysis frameworks like angr or Ghidra.

Containers mount the host repository workspace at runtime [docker/compile.Dockerfile:5-7]() to execute build verification tasks, compile target projects across multiple optimization tiers, and invoke backend-specific runner scripts.

Diagram: Container Environment Architecture
```mermaid
graph TD
    subgraph "ContainerEnvironment"
        DC["docker/compile.Dockerfile"] -->|configures| ENV["DEBIAN_FRONTEND=noninteractive"]
        ENV -->|installs| TC["gcc-arm-none-eabi & i686-w64-mingw32-gcc"]
        TC -->|mounts| WS["/workspace volume"]
        WS -->|executes| EX["scripts/compile_all.py"]
    end
```
Sources: [docker/compile.Dockerfile:1-42]()

For details, see [Docker Images](#7.2).

---

## 7.3 Test Suite
The test suite under `tests/` ensures functional correctness across benchmark drivers, compilation checks, and metric extraction pipelines. Tests are executed via `pytest` and validate helper routines such as binary output counting, PE/ELF magic validation, and task generation logic.

For instance, `tests/test_compile_all_driver.py` [tests/test_compile_all_driver.py:1-41]() verifies output counting mechanisms for PE binaries [tests/test_compile_all_driver.py:27-34]() and ensures optimization level constraints are correctly parsed from project TOML configurations [tests/test_compile_all_driver.py:36-41]().

Diagram: Test Suite Layout and Execution
```mermaid
graph TD
    subgraph "TestingInfrastructure"
        TP["tests/test_compile_all_driver.py"] -->|imports| DR["scripts/compile_all.py"]
        DR -->|tests| CO["_count_outputs"]
        DR -->|tests| BT["build_tasks"]
        TP -->|asserts| PE["_minimal_pe"]
    end
```
Sources: [tests/test_compile_all_driver.py:1-41]()

For details, see [Test Suite](#7.3).

---

