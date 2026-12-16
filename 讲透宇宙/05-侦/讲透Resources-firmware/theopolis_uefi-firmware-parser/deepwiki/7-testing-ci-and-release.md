<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 7 Testing, CI and Release · fetched 2026-11-16 -->

# Testing, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_dump_paths.py](tests/test_dump_paths.py)

</details>



This page provides an overview of the quality infrastructure, test suite design, continuous integration (CI) workflows, and automated release pipeline for `uefi-firmware-parser`. The project uses automated testing and cross-platform CI pipelines to ensure correctness across diverse firmware binary structures, C extension modules, and safety controls.

For deep technical details on specific components, refer to the following child pages:
- **[Test Suite](#7.1)** — Covers the unit and regression test suite under `tests/`, including compression tests (`test_compression.py`), Aptio capsule fixtures (`test_capsule.py`), path traversal security checks (`test_dump_paths.py`), and public sample integration tests.
- **[CI/CD and Packaging Pipeline](#7.2)** — Covers GitHub Actions automation (`ci.yml`, `release.yml`), `cibuildwheel` matrix builds across multiple operating systems and architectures, `setuptools_scm` versioning, and PyPI trusted publishing.

---

## Quality Infrastructure Overview

The quality and release infrastructure spans automated test execution on pull requests, multi-architecture wheel compilation, and secure publishing. The relationship between code entities, test suites, and CI workflows is illustrated below.

### Diagram: CI/CD Pipeline and Workflow Structure

```mermaid
graph TD
    PR[PullRequestOrPush] --> CIWorkflow["ci.yml (.github/workflows/ci.yml)"]
    Tag[GitTagPush] --> ReleaseWorkflow["release.yml (.github/workflows/release.yml)"]

    subgraph CI["Continuous Integration"]
        CIWorkflow --> SetupPy["SetupPython (python-version: 3.12)"]
        SetupPy --> InstallDeps["InstallDependencies (pip install .[tests])"]
        InstallDeps --> CloneSamples["CloneSamples (uefi-firmware-samples)"]
        CloneSamples --> RunUnit["RunUnitTests (unittest discover)"]
        CloneSamples --> RunSamples["RunSampleTests (test_samples.py)"]
    end

    subgraph Release["Release Pipeline"]
        ReleaseWorkflow --> BuildSdist["build_sdist (python -m build -s)"]
        ReleaseWorkflow --> BuildWheels["build_wheels (cibuildwheel matrix)"]
        BuildSdist --> PublishPyPI["publish_pypi (gh-action-pypi-publish)"]
        BuildWheels --> PublishPyPI
    end
```
*Sources: [.github/workflows/ci.yml:1-46](), [.github/workflows/release.yml:1-86]()*

---

## Test Suite Architecture

The test suite validates both pure Python parsing logic and the `efi_compressor` C extension. Tests are organized as standard Python `unittest` modules located in the `tests/` directory.

### Diagram: Test Suite Entity Map

```mermaid
graph TD
    TestRunner["unittest Discover"] --> TestComp["test_compression.py"]
    TestRunner --> TestCapsule["test_capsule.py"]
    TestRunner --> TestPaths["test_dump_paths.py"]
    TestRunner --> InitTests["tests/__init__.py"]

    subgraph SecurityChecks["Path Safety & Utilities"]
        TestPaths --> DumpPathTest["DumpPathTest"]
        DumpPathTest --> SafePath["safe_path() / safe_path_component()"]
        DumpPathTest --> DumpData["dump_data()"]
    end

    subgraph CompressionValidation["Compression & Round-trips"]
        TestComp --> Abi3Check["ABI3 / Limited API Checks"]
        TestComp --> RoundTrip["Compression / Decompression Round-trips"]
    end
```
*Sources: [tests/__init__.py:1-2](), [tests/test_dump_paths.py:1-28]()*

For further details on test implementation specifics, fixture management, and path traversal validation, see [Test Suite](#7.1).

---

## CI/CD and Packaging Pipeline

Packaging and distribution are fully automated via GitHub Actions. The release process builds source distributions (`sdist`) and binary wheels for Linux, macOS, and Windows across multiple architectures (`x86_64`, `i686`, `aarch64`, `ARM64`) using `cibuildwheel`. Versioning is dynamically managed via `setuptools_scm`, and final distribution artifacts are pushed to PyPI using secure OIDC trusted publishing.

For configuration details and matrix definitions, see [CI/CD and Packaging Pipeline](#7.2).

---

