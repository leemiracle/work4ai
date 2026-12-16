<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 5 Testing and CI/CD · fetched 2026-11-16 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_decomp_objects.py](tests/test_decomp_objects.py)
- [tests/test_filesystem_objects.py](tests/test_filesystem_objects.py)

</details>



The testing and CI/CD subsystem of Pyrrha ensures correctness across multiple disassembler backends (IDA and Ghidra), tracks code coverage, and automates container image building and releasing. The test suite combines unit tests for data models and mappers with functional CLI tests using both `CliRunner` and isolated subprocesses.

For details on test suite organization, see [Test Suite Structure](#5.1).
For details on test binaries and firmware samples, see [Test Firmware Fixtures](#5.2).
For details on CI pipelines and Docker configurations, see [CI Pipelines and Container Images](#5.3).
For details on packaging and documentation, see [Packaging, Docs Site and Contributing](#5.4).

## Test Suite Layout and Execution

The test suite resides in the `tests/` directory and is driven by `pytest`. Custom command-line options such as `--backend` are registered in `tests/conftest.py` [tests/conftest.py:28-36]() to select between `Backend.IDA` and `Backend.GHIDRA`. Artifact collection hooks are also defined to capture output databases and exports into a designated directory when `PYTEST_ARTIFACTS_DIR` is set [tests/conftest.py:38-75]().

Unit tests validate Pydantic data models such as `FileSystem`, `Binary`, `Symbol`, and `Symlink` [tests/test_filesystem_objects.py:16-165]() as well as decompilation export objects [tests/test_decomp_objects.py:16-107](). Functional CLI tests verify command usage and execution using `CliRunner` or `run_pyrrha_subprocess` [tests/test_cli.py:55-92](), which is required for Ghidra-backed tests to avoid JVM initialization conflicts within the coverage-instrumented pytest process.

Title: Test Suite Architecture and Fixtures
```mermaid
graph TD
    CP[ConftestSetup] -->|RegistersOption| BE[BackendParam]
    CP -->|CollectsArtifacts| AR[PYTEST_ARTIFACTS_DIR]
    
    TS[TestRunner] -->|InProcess| CR[CliRunner]
    TS -->|Subprocess| SP[run_pyrrha_subprocess]
    
    UT[UnitTests] -->|ValidatesModels| OB[FileSystem Binary Symbol Symlink]
    UT -->|ValidatesDecomp| DO[ExportedDecompilation ExportedFunction]
    
    subgraph "Code Entity Space"
        CP["tests/conftest.py"]
        CR["tests/test_cli.py:CliRunner"]
        SP["tests/test_cli.py:run_pyrrha_subprocess"]
        OB["tests/test_filesystem_objects.py"]
        DO["tests/test_decomp_objects.py"]
    end
```
Sources: `tests/conftest.py:28-76`, `tests/test_cli.py:55-92`, `tests/test_filesystem_objects.py:16-165`, `tests/test_decomp_objects.py:16-107`

## Test Firmware Fixtures

Test cases involving filesystem mapping, inter-image call graphs, and decompilation rely on a dedicated set of sample binaries, shared libraries, symlinks, and SONAME test cases located under the `tests/test_fw/` directory. These include C++ consumer binaries (`/bin/consumer`) and libraries (`/lib/libtest.1.0`) containing specific mangled symbols, tail-call thunks, templates, and static methods [tests/test_cli.py:134-177]().

For details on the firmware layout and sample cases, see [Test Firmware Fixtures](#5.2).

Sources: `tests/test_cli.py:134-177`

## CI Pipelines and Container Images

Pyrrha uses GitLab CI pipelines defined in `.gitlab-ci.yml` [.gitlab-ci.yml:1-6]() to build container images, execute test suites across multiple backends, and aggregate coverage reports. The pipeline stages include:
- `build`: Builds Docker images for IDA and Ghidra using Docker-in-Docker [.gitlab-ci.yml:20-134]().
- `test`: Runs data structure and CLI unit tests [.gitlab-ci.yml:137-198]().
- `test-backend`: Executes backend-specific mapper tests.
- `coverage`: Combines coverage data files from parallel jobs.
- `notify`: Finalizes pipeline reporting.

GitHub workflows complement this by handling release publication and documentation deployment.

Title: GitLab CI Pipeline Stages
```mermaid
graph TD
    BL[build_image] -->|BuildsBackendMatrix| T1[test_data_structures]
    T1 -->|Depends| T2[test_decomp_objects]
    T2 -->|Depends| T3[test_decomp]
    T1 -->|Depends| T4[test_cli]
    
    subgraph "CI Stage Space"
        BL[".gitlab-ci.yml:build_image"]
        T1[".gitlab-ci.yml:test_data_structures"]
        T2[".gitlab-ci.yml:test_decomp_objects"]
        T3[".gitlab-ci.yml:test_decomp"]
        T4[".gitlab-ci.yml:test_cli"]
    end
```
Sources: `.gitlab-ci.yml:1-198`

## Packaging, Docs Site and Contributing

Project packaging and dependency definitions are centered around `pyproject.toml`, which specifies metadata, build requirements, dependencies, and entrypoints. Additional distribution control is managed via `MANIFEST.in` and type-checking support via `py.typed`. The documentation site is configured through `zensical.toml` with sources in the `docs/` directory, supported by contributing guides such as `dev_mapper`.

For details on packaging, documentation, and contribution guidelines, see [Packaging, Docs Site and Contributing](#5.4).

Sources: `.gitlab-ci.yml:1-198`

---

