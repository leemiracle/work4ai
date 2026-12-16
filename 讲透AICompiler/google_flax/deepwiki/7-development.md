<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 7 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/flax_test.yml](.github/workflows/flax_test.yml)
- [contributing.md](contributing.md)
- [docs/README.md](docs/README.md)
- [flax/linen/kw_only_dataclasses.py](flax/linen/kw_only_dataclasses.py)
- [pyproject.toml](pyproject.toml)
- [tests/download_dataset_metadata.sh](tests/download_dataset_metadata.sh)
- [tests/linen/kw_only_dataclasses_test.py](tests/linen/kw_only_dataclasses_test.py)
- [tests/run_all_tests.sh](tests/run_all_tests.sh)

</details>



This page covers the development infrastructure, build system, testing framework, benchmarks, native extensions, and repository governance supporting the Flax neural network library. 

This is a parent page providing a high-level overview of development processes. For detailed documentation, please refer to the child pages:
- [Build Configuration and Dependencies](#7.1) — Project configuration (`pyproject.toml`), dependency management with `uv`, and publishing workflows.
- [Testing Infrastructure](#7.2) — Test organization (`tests/`), test runner execution (`tests/run_all_tests.sh`), CI workflows, and pre-commit hooks.
- [Benchmarks and flaxlib Native Extension](#7.3) — Performance benchmarks (`benchmarks/`) and the C++/pybind acceleration library (`flaxlib_src`).
- [Repository Analytics and Governance](#7.4) — Analytics scripts, issue/PR templates, and the FLIP design-proposal process.

Sources: [pyproject.toml:1-38](), [tests/run_all_tests.sh:1-159](), [.github/workflows/flax_test.yml:1-165]()

## Development Infrastructure and Build System

Flax uses a modern Python packaging stack configured via `pyproject.toml` [pyproject.toml:1-38]() and dependency resolution handled by `uv` [.github/workflows/flax_test.yml:73-78](). The build backend relies on `setuptools` combined with `setuptools-scm` for dynamic versioning [pyproject.toml:1-34]().

### Build System and Configuration Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        PyProj[""pyproject.toml""]
        SetuptoolsMeta[""setuptools.build_meta""]
        TestScript[""tests/run_all_tests.sh""]
        CIWorkflow[".github/workflows/flax_test.yml"]
    end

    subgraph "Natural Language Space"
        BuildSystem["Build & Packaging Configuration"]
        DepManagement["Dependency Resolution (uv)"]
        TestOrchestration["Test Orchestration"]
        CIService["Continuous Integration"]
    end

    BuildSystem --> PyProj
    BuildSystem --> SetuptoolsMeta
    DepManagement --> PyProj
    TestOrchestration --> TestScript
    CIService --> CIWorkflow
```

Sources: [pyproject.toml:1-38](), [tests/run_all_tests.sh:1-50](), [.github/workflows/flax_test.yml:1-25]()

For comprehensive details on pyproject options, optional dependency groups (testing, docs, dev), and tool configurations, see [Build Configuration and Dependencies](#7.1).

## Testing Infrastructure and CI/CD

Testing in Flax is coordinated by the test runner script `tests/run_all_tests.sh` [tests/run_all_tests.sh:1-50](), which manages doctests, unit tests via `pytest`, and static type checking through `mypy` and `pytype` [tests/run_all_tests.sh:87-156](). Continuous integration is enforced using GitHub Actions workflows `.github/workflows/flax_test.yml` [.github/workflows/flax_test.yml:1-20]().

### Testing and CI Architecture Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        RunScript[""tests/run_all_tests.sh""]
        Workflow["".github/workflows/flax_test.yml""]
        PytestConfig[""tool.pytest.ini_options""]
        KwOnlyTest[""tests/linen/kw_only_dataclasses_test.py""]
    end

    subgraph "Natural Language Space"
        TestRunner["Test Runner Script"]
        CIAction["GitHub Actions Pipeline"]
        TestOptions["Pytest Configuration"]
        UnitTesting["Unit & Dataclass Tests"]
    end

    TestRunner --> RunScript
    CIAction --> Workflow
    TestOptions --> PytestConfig
    UnitTesting --> KwOnlyTest
```

Sources: [tests/run_all_tests.sh:1-159](), [.github/workflows/flax_test.yml:83-134](), [pyproject.toml:158-194](), [tests/linen/kw_only_dataclasses_test.py:25-47]()

For details on test organization, test execution flags, coverage reports, and pre-commit hooks, see [Testing Infrastructure](#7.2).

## Benchmarks and flaxlib Native Extension

Flax includes dedicated performance benchmarking utilities under the `benchmarks/` directory to measure graph overhead, training iterations, and tracing speeds. Additionally, `flaxlib_src` provides a C++ and pybind-based acceleration library designed to optimize NNX graph operations and state manipulation.

For details on graph benchmarks, training throughput tests, and the `flaxlib` extension compilation, see [Benchmarks and flaxlib Native Extension](#7.3).

Sources: [pyproject.toml:100-103]()

## Repository Analytics and Governance

To maintain code health and structured contributions, Flax utilizes GitHub issue and pull request templates (such as `.github/pull_request_template.md`), automated analytics scripts, and the Flax Improvement Proposal (FLIP) governance framework.

For details on contribution guidelines, pull request limits, analytics scripts, and governance workflows, see [Repository Analytics and Governance](#7.4).

Sources: [.github/pull_request_template.md:1-25](), [contributing.md:1-3]()

---

