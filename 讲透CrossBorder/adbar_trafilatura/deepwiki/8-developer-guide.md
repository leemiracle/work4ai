<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 8 Developer Guide · fetched 2026-11-17 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [trafilatura/__init__.py](trafilatura/__init__.py)

</details>



## Purpose and Scope

This guide provides an overview for developers working on the trafilatura codebase. It covers high-level information about the development setup, testing framework, continuous integration, and packaging workflows. Detailed technical coverage for testing is available under [Testing and Evaluation](#8.1), while build and release processes are described in [Building and Packaging](#8.2).

The goal is to familiarize contributors with the project's structure, tools, and automation pipelines, to facilitate code contributions, debugging, and maintenance.

---

## Development Environment Setup

### Python Version and Dependency Management

Trafilatura targets modern Python versions from 3.10 through 3.14, with all supported versions defined in the packaging metadata [`pyproject.toml:12-45`](). The project employs PEP 518/621 standards for build configuration and package metadata.

Development dependencies are organized as optional extras in `pyproject.toml`:

- **`dev` group:** includes linters, type checkers, test frameworks, and typing stubs.
- **`all` group:** includes optional runtime dependencies for advanced features like language detection, compression formats, and HTTP clients.

This modular dependency design allows users and developers to tailor installations depending on use cases.

```bash
# install development environment with testing and linting dependencies
pip install -e ".[dev]"

# install all optional dependencies (full feature set)
pip install -e ".[all]"
```

Sources: [`pyproject.toml:12-113`]().

---

## Project Structure and Configuration

### Repository Layout Overview

The codebase organizes core source code under the `trafilatura/` directory, with configurations and data resources alongside. Tests reside in the parallel `tests/` directory, which includes test scripts and resource data (excluding cached files).

The main configuration files impacting developer workflows are:

- `pyproject.toml`: build system, project metadata, dependencies, entry points.
- `MANIFEST.in`: explicit inclusion and exclusion rules for source distributions.
- `.coveragerc`: test coverage tool settings.
- CI workflows under `.github/workflows/`.

```mermaid
graph TB
  Root["Repo Root"]
  Root --> Source["trafilatura/"]
  Root --> Tests["tests/"]
  Root --> Config["Config files"]
  Root --> CI[".github/workflows/"]

  Config --> PyProject["pyproject.toml"]
  Config --> Manifest["MANIFEST.in"]
  Config --> Coverage[".coveragerc"]

  Source --> Core["core.py etc."]
  Source --> Data["data/ (tei_corpus.dtd)"]
  Source --> Settings["settings.cfg"]

  Tests --> TestScripts["*test*.py"]
  Tests --> TestData["resources/"]

  CI --> TestsWorkflow["tests.yml"]
  CI --> CodeQLWorkflow["codeql.yml"]
```

Sources: [`MANIFEST.in:1-14`]( ), [`pyproject.toml:1-113`]( )

---

## Testing Infrastructure

### Test Suite Overview

The test hierarchy is located in the `tests/` directory with pytest as the runner. Test files match `*test*.py` patterns configured in `pyproject.toml`.

Key testing files include:
- Unit and integration tests (e.g., `unit_tests.py`, `cli_tests.py`, `metadata_tests.py`, `xml_tei_tests.py`).
- Benchmark and evaluation scripts (`evaldata.py`, `evaluate.py`, `comparison_small.py`).
- Test data and cached fixtures under resource folders (not distributed).

Running the entire test suite with coverage reporting integrates with CI workflows and ensures code quality:

```bash
pytest --cov=trafilatura --cov-report=term-missing
```

Individual test files or directories can be targeted directly for rapid feedback.

Sources: [`tests/__init__.py`]( ), [`pyproject.toml:115-117`]( ), [`MANIFEST.in:6-10`]( )

---

## Continuous Integration

### GitHub Actions Pipelines

Trafilatura uses GitHub Actions to automate testing, linting, typing, and security analysis:

- **Tests workflow (`tests.yml`)** runs on multiple OSes, Python versions, and environment configurations (minimal or full deps).
- **CodeQL workflow (`codeql.yml`)** performs weekly and on-push static analysis for security vulnerabilities.

The CI pipeline is orchestrated as follows:

```mermaid
flowchart LR
  subgraph "Developer Commit"
    CodeChange["Code Changes"]
    LintCheck["flake8 Linting"]
    TypeCheck["mypy Type Checking"]
    UnitTests["pytest Unit Tests"]
  end
  CodeChange --> LintCheck
  CodeChange --> TypeCheck
  CodeChange --> UnitTests

  subgraph "GitHub Actions"
    Checkout["Checkout Code"]
    SetupPython["Setup Python"]
    InstallDeps["Install Dependencies"]
    RunLint["Run flake8"]
    RunType["Run mypy"]
    RunTests["Run pytest with coverage"]
    UploadCoverage["Upload coverage to Codecov"]
    CodeQL["Security Scan (CodeQL)"]
  end

  LintCheck --> Commit["Git Commit & Push"]
  TypeCheck --> Commit
  UnitTests --> Commit

  Commit --> Checkout
  Checkout --> SetupPython --> InstallDeps
  InstallDeps --> RunLint --> RunType --> RunTests --> UploadCoverage
  Commit --> CodeQL

  RunLint -->|Pass| End1["Proceed"]
  RunType -->|Pass| End1
  RunTests -->|Pass| End1
  CodeQL -->|Pass| End1
```

This multi-step process ensures changes meet quality and security standards before merging.

Sources: [`.github/workflows/tests.yml:1-98`]( ), [`.github/workflows/codeql.yml:1-62`]( )

---

## Build and Packaging

### Packaging Configuration

Trafilatura uses setuptools with a modern `pyproject.toml` build-system and declarative metadata. Key packaging elements include:

- Package data files such as `tei_corpus.dtd` and `settings.cfg` included via `[tool.setuptools.package-data]`.
- Console script entry point defined as `trafilatura = "trafilatura.cli:main"` enabling CLI usage after installation.
- Development, full, evaluation, and documentation optional dependencies configured under `[project.optional-dependencies]`.

### Source Distribution Manifest

`MANIFEST.in` specifies explicit file includes and excludes to create clean source archives:

- Includes code, documentation, configuration, type stubs, and tests (excluding real-world tests and test caches).
- Excludes bytecode and caches.

### Building Distributions

Typical build commands:

```bash
python -m build
```

Creates source tarball (`sdist`) and wheel package (`bdist_wheel`) ready for upload.

### Release Process and Versioning

Maintained in `HISTORY.md`, releases track major changes, fixes, and dependency updates. Versioning is single-sourced from `trafilatura.__version__` per PEP 621 standard in `pyproject.toml`.

Sources: [`pyproject.toml:1-92, 75-83, 81-83`]( ), [`MANIFEST.in:1-14`]( ), [`HISTORY.md:1-186`]( )

---

## Summary Diagrams Mapping Natural Language to Code Entities

### Overview of Developer Toolchain Components

```mermaid
flowchart TD
  Natural["Natural Language Concepts"]
  CodeEntities["Codebase Entities"]
  
  Natural -->|"Testing Framework"| CodeEntities
  Natural -->|Build System| CodeEntities
  Natural -->|CI/CD Pipeline| CodeEntities
  
  %% Testing
  Natural --> UT["Unit Tests"]
  UT --> TFiles["tests/*test*.py"]
  UT --> EvalFramework["evaluate.py / evaldata.py"]
  UT --> BenchmarkData["tests/eval/ and tests/cache/"]

  %% Build
  Natural --> BuildConfig["pyproject.toml"]
  Natural --> Manifest["MANIFEST.in"]
  Natural --> EntryPoint["trafilatura.cli:main"]

  %% CI
  Natural --> CIWorkflows["GitHub Actions workflows"]
  CIWorkflows --> TestsYML[".github/workflows/tests.yml"]
  CIWorkflows --> CodeQLYML[".github/workflows/codeql.yml"]
  
  %% Connect code entities groups
  TFiles -.-> UT
  EvalFramework -.-> UT
  BenchmarkData -.-> UT
  
  BuildConfig -.-> Manifest
  Manifest -.-> EntryPoint
  
  TestsYML -.-> UT
  CodeQLYML -.-> SecurityAnalysis["CodeQL"]
```

---

### Core Developer Workflow from Code to Release

```mermaid
flowchart LR
  DevLocal["Developer Local Environment"]
  VersionControl["Git & GitHub"]
  CI["Continuous Integration"]
  Release["Release & Packaging"]
  
  DevLocal --> Commit["Commit & Push Code"]
  Commit --> VersionControl
  VersionControl --> CI
  CI --> QualityChecks["Linting, Tests, Type Checks, CodeQL"]
  QualityChecks -->|Pass| Merge["Merge Pull Request"]
  Merge --> Release
  Release --> BuildDist["Build Distributions"]
  Release --> Publish["Publish to PyPI / GitHub"]
  
  %% Detail Dev Local
  DevLocal --> Setup["Setup virtualenv & install deps"]
  DevLocal --> Develop["Develop Features & Fixes"]
  DevLocal --> TestLocal["Run local tests (pytest)"]

  Setup --> Develop
  Develop --> TestLocal

  %% links
  BuildDist -.-> pyprojectTOML["pyproject.toml"]
  BuildDist -.-> ManifestIN["MANIFEST.in"]
  Publish -.-> HISTORYMD["HISTORY.md"]
```

Sources: [`pyproject.toml`]( ), [`MANIFEST.in`]( ), [`.github/workflows/tests.yml`]( ), [`.github/workflows/codeql.yml`]( ), [`HISTORY.md`]( )

---

## Further Reading

For detailed, technical deep dives into automated testing and evaluation frameworks, see [Testing and Evaluation](#8.1).

For comprehensive explanations of the packaging setup, dependency management, and CI/CD release pipeline, refer to [Building and Packaging](#8.2).

---

