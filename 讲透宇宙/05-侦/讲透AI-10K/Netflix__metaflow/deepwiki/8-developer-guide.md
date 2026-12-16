<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 8 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADOPTERS.md](ADOPTERS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/metaflow.svg](docs/metaflow.svg)
- [docs/multicloud.png](docs/multicloud.png)
- [docs/prototype-to-prod.png](docs/prototype-to-prod.png)
- [metaflow/py.typed](metaflow/py.typed)
- [metaflow/pylint_wrapper.py](metaflow/pylint_wrapper.py)
- [setup.py](setup.py)
- [test_runner](test_runner)
- [tox.ini](tox.ini)

</details>



This guide provides technical information for developers contributing to Metaflow. It covers the contribution workflow, environment setup, package structure, testing infrastructure, and CI/CD processes.

## Overview

Metaflow's development infrastructure consists of four main components:

| Component | Description | Detail Page |
|-----------|-------------|-------------|
| **Development Environment** | Minikube/Tilt local stack + `metaflow-dev` CLI | Page 8.1 |
| **Type Stubs** | `StubGenerator` for IDE type annotations | Page 8.2 |
| **Testing Framework** | `MetaflowTest` + unit/integration/data test suites | Page 8.3 |
| **CI/CD Pipeline** | GitHub Actions for testing, stubs, and PyPI publishing | Page 8.4 |

Developer Infrastructure Map:
```mermaid
graph TB
    subgraph DevEnv["Development Environment (8.1)"]
        make_wrapper["metaflow/cmd/make_wrapper.py\nmetaflow-dev CLI"] --> Makefile["devtools/Makefile"]
        Makefile --> Minikube["Minikube + Docker"]
        Makefile --> Tilt["devtools/Tiltfile\nTilt Orchestration"]
        Tilt --> MinIO["MinIO (S3)"]
        Tilt --> Postgres["PostgreSQL (metadata)"]
        Tilt --> Argo["Argo Workflows"]
    end

    subgraph Testing["Testing (8.3)"]
        UnitTests["test/unit/\npytest unit tests"]
        IntegTests["test/core/\nMetaflowTest framework"]
        DataTests["test/data/\nS3/storage tests"]
    end

    subgraph Stubs["Type Stubs (8.2)"]
        StubGenerator["metaflow/cmd/develop/stub_generator.py\nStubGenerator"]
        StubsCLI["metaflow develop stubs"]
    end

    subgraph CICD["CI/CD (8.4)"]
        TestYml[".github/workflows/test.yml"]
        PublishYml[".github/workflows/publish.yml"]
        TestStubsYml[".github/workflows/test-stubs.yml"]
    end

    DevEnv --> Testing
    Testing --> CICD
    Stubs --> CICD
```

Sources:
- [metaflow/cmd/make_wrapper.py:34-49]()
- [setup.py:59-63]()
- [CONTRIBUTING.md:1-50]()

## Contribution Workflow

The standard workflow for contributing to Metaflow:

Contribution Process:
```mermaid
flowchart LR
    Fork["Fork + Clone\ngithub.com/Netflix/metaflow"] --> Install["pip install -e .\nEditable install"]
    Install --> PreCommit["pre-commit install\nAuto-formatting (black)"]
    PreCommit --> Develop["Develop + Write Tests"]
    Develop --> UnitTest["cd test/unit\npython -m pytest -v"]
    UnitTest --> PR["Pull Request\n.github/pull_request_template.md"]
    PR --> CI["GitHub Actions\ntest.yml + test-stubs.yml"]
    CI --> Review["Code Review\n2-7 business days"]
    Review --> Merge["Merge to master"]
    Merge --> Release["Tagged Release"]
    Release --> Publish["publish.yml\nPyPI deploy"]
```

### Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/metaflow.git
cd metaflow
pip install -e .
pip install pre-commit && pre-commit install
cd test/unit && python -m pytest -v
```

For cloud features (S3, Kubernetes), a full local stack is available via the `metaflow-dev` CLI backed by `devtools/Makefile`. See page 8.1 for full setup instructions.

### PR Requirements

| Requirement | Details |
|-------------|---------|
| **Bug fixes** | Must include a regression test |
| **New features** | Tests expected |
| **Code style** | `black` formatter via `pre-commit` |
| **PR description** | Use `.github/pull_request_template.md` |
| **AI disclosure** | Disclose AI tool usage in PR template |

### Core Runtime Areas

Changes to the following paths have a higher acceptance bar and require an issue link, minimal reproduction, and technical rationale:

| Area | Paths |
|------|-------|
| Execution engine | `metaflow/runtime.py`, `metaflow/task.py`, `metaflow/flowspec.py` |
| Subprocess management | `metaflow/runner/metaflow_runner.py`, `metaflow/runner/subprocess_manager.py` |
| CLI plumbing | `metaflow/cli.py`, `metaflow/cli_components/`, `metaflow/runner/click_api.py` |
| Datastore | `metaflow/datastore/`, `metaflow/plugins/datastores/` |
| Metadata | `metaflow/metadata_provider/`, `metaflow/plugins/metadata_providers/` |
| Config/parameters | `metaflow/metaflow_config.py`, `metaflow/parameters.py`, `metaflow/user_configs/` |
| Decorators (core) | `metaflow/decorators.py` |
| Graph/DAG | `metaflow/graph.py` |
| Orchestrator plugins | `metaflow/plugins/argo/`, `metaflow/plugins/aws/batch/`, `metaflow/plugins/kubernetes/` |

Core Runtime changes are subtle because Metaflow executes user code across subprocess and worker-process boundaries. A fix that appears to work in simple testing may fail silently in production (e.g., Kubernetes, Batch, Argo) where output must propagate across these boundaries.

### Code Style

Metaflow uses [black](https://black.readthedocs.io/) for Python formatting and [numpydoc](https://numpydoc.readthedocs.io/) style for docstrings. `pre-commit install` handles formatting automatically on commit.

Sources:
- [CONTRIBUTING.md:24-44]()
- [CONTRIBUTING.md:86-142]()
- [CONTRIBUTING.md:239-295]()
- [.github/pull_request_template.md:1-94]()

## Testing

Metaflow has three test suites targeting different layers of the system:

Test Suite Structure:
```mermaid
graph TB
    subgraph Unit["test/unit/ — Unit Tests"]
        UnitPytest["pytest\nFast, isolated component tests"]
    end

    subgraph Integration["test/core/ — Integration Tests"]
        RunTests["run_tests.py\ntest runner"]
        MetaflowTest["MetaflowTest\nbase class"]
        FlowFormatter["FlowFormatter\ngenerates flow source code"]
        CliCheck["CliCheck\nvalidates via CLI commands"]
        MetadataCheck["MetadataCheck\nvalidates via Client API"]
        RunTests --> MetaflowTest
        MetaflowTest --> FlowFormatter
        MetaflowTest --> CliCheck
        MetaflowTest --> MetadataCheck
    end

    subgraph Data["test/data/ — Data Tests"]
        DataPytest["pytest + benchmark\nS3/storage layer tests"]
    end
```

### Running Tests Locally

| Test Suite | Command |
|------------|---------|
| Unit tests | `cd test/unit && python -m pytest -v` |
| Integration tests | `cd test/core && PYTHONPATH=$(pwd)/../../ python run_tests.py --debug --contexts dev-local` |
| Specific integration test | `python run_tests.py --debug --contexts dev-local --tests YourTestName` |
| Data/S3 tests | `cd test/data && python -m pytest -x -s -v --benchmark-skip` |

### Test Requirements

| Change Type | Testing Requirement |
|-------------|---------------------|
| Bug fix | **Mandatory** — test that reproduces the bug |
| New feature | **Expected** — tests covering the functionality |
| Refactoring | **Required** — existing tests must pass |
| Documentation | Not required (unless code examples) |

Full details of the `MetaflowTest` framework, `CliCheck`, `MetadataCheck`, `FlowFormatter`, and how integration tests are structured are documented in page 8.3.

Sources:
- [CONTRIBUTING.md:159-195]()
- [test_runner:1-31]()
- [tox.ini:1-6]()

## CI/CD Pipeline

Metaflow uses three GitHub Actions workflows:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `test.yml` | push to master, pull_request | Runs pre-commit, Python 3.7–3.13 matrix tests, R tests via `tox` |
| `test-stubs.yml` | pull_request | Validates type stubs with `mypy` across Python versions |
| `publish.yml` | release published | Calls test workflows, generates stubs via `StubGenerator`, publishes to PyPI |

CI/CD Workflow Relationships:
```mermaid
flowchart TD
    PR["pull_request event"] --> test_yml[".github/workflows/test.yml"]
    PR --> test_stubs_yml[".github/workflows/test-stubs.yml"]
    Push["push to master"] --> test_yml
    Release["release published"] --> publish_yml[".github/workflows/publish.yml"]
    publish_yml --> CallTest["calls test.yml"]
    publish_yml --> CallStubs["calls test-stubs.yml"]
    publish_yml --> DeployJob["deploy job"]
    DeployJob --> StubGen["StubGenerator.write_out()"]
    StubGen --> BuildMetaflow["setup.py sdist bdist_wheel\nmetaflow"]
    StubGen --> BuildStubs["stubs/setup.py sdist bdist_wheel\nmetaflow-stubs"]
    BuildMetaflow --> PyPI["pypa/gh-action-pypi-publish"]
    BuildStubs --> PyPI
```

Full documentation of the `test.yml` matrix strategy, `test-stubs.yml` mypy validation, CodeQL security analysis, and publishing steps is in page 8.4.

Sources:
- [setup.py:59-63]()
- [CONTRIBUTING.md:296-330]()

## Package Structure

Metaflow is distributed as a Python package with specific configuration for dependencies, entry points, and included files.

Package Configuration and Structure:
```mermaid
graph TB
    subgraph PackageConfig["setup.py Configuration"]
        SetupPy["setup.py"] --> VersionExtraction["version extraction\nmetaflow/version.py"]
        SetupPy --> PackageDiscovery["find_packages()\nexclude metaflow_test"]
        SetupPy --> EntryPoints["Entry Points"]
        SetupPy --> PackageData["Package Data"]
        SetupPy --> DataFiles["Data Files"]
    end
    
    subgraph EntryPoints["Console Scripts"]
        MetaflowCLI["metaflow=metaflow.cmd.main_cli:start"]
        MetaflowDevCLI["metaflow-dev=metaflow.cmd.make_wrapper:main"]
    end
    
    subgraph PackageData["Included Package Data"]
        Tutorials["tutorials/*/*"]
        EnvEscapeConfigs["plugins/env_escape/configurations/*/*"]
        TypedMarker["py.typed"]
        StubFiles["**/*.pyi"]
    end
    
    subgraph DataFiles["Shared Data Files"]
        DevtoolsFiles["share/metaflow/devtools\nfind_devtools_files()"]
    end
    
    subgraph Dependencies["Package Dependencies"]
        CoreDeps["install_requires\nrequests, boto3"]
        ExtrasDeps["extras_require\nstubs: metaflow-stubs"]
    end
    
    PackageConfig --> EntryPoints
    PackageConfig --> PackageData
    PackageConfig --> DataFiles
    PackageConfig --> Dependencies
```

Sources:
- [setup.py:4-6]()
- [setup.py:46]()
- [setup.py:59-63]()
- [setup.py:50-57]()
- [setup.py:64-67]()

### Package Metadata and Configuration

The `setup.py` defines key package characteristics:

| Configuration | Value | Description |
|---------------|-------|-------------|
| Package Discovery | `find_packages(exclude=["metaflow_test"])` | Includes all packages except test suite |
| Python Support | 3.6, 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 | Supported Python versions |
| Core Dependencies | `requests`, `boto3` | Required for basic functionality |
| Optional Dependencies | `metaflow-stubs` | Type stubs for development |

### Included Files and Data

The package includes several types of non-Python files:

1. **Tutorials**: Pattern `tutorials/*/*` for user examples
2. **Environment Configurations**: `plugins/env_escape/configurations/*/*` 
3. **Type Information**: `py.typed` marker and `**/*.pyi` stub files
4. **Development Tools**: Files from `devtools/` directory via `find_devtools_files()`

The `find_devtools_files()` function recursively discovers development tools:

```python
def find_devtools_files():
    filepaths = []
    for path in glob.iglob("devtools/**/*", recursive=True):
        if os.path.isfile(path):
            filepaths.append(path)
    return filepaths
```

Sources:
- [setup.py:8-13]()
- [setup.py:50-57]()
- [setup.py:58]()
- [setup.py:26-39]()
- [metaflow/py.typed:1]()

## Conclusion

This guide provides an overview of the development workflow and tools for contributing to Metaflow. Remember to:

1. Set up the development environment with `metaflow-dev up`
2. Test your changes locally with `tox`
3. Create a pull request to the main repository
4. Address any issues found in CI or code review

For more detailed information, refer to:
- [Development Setup](#7.1)
- [Testing Framework](#7.2)
- [CI/CD Pipeline](#7.3)

---

