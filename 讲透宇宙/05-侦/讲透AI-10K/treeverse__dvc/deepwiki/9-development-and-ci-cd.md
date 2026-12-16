<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 9 Development and CI/CD · fetched 2026-11-19 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmarks.yaml](.github/workflows/benchmarks.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/plugin_tests.yaml](.github/workflows/plugin_tests.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [CITATION.cff](CITATION.cff)
- [README.rst](README.rst)
- [dvc/commands/init.py](dvc/commands/init.py)
- [dvc/repo/init.py](dvc/repo/init.py)

</details>



## Purpose and Scope

This document describes DVC's development workflows, continuous integration, and continuous deployment infrastructure. It covers the automated testing matrix, build processes, package publication, and development environment setup. For information about the package structure and entry points that result from the build process, see [Package Structure and Entry Points](#8).

## CI/CD Architecture Overview

DVC uses GitHub Actions for all continuous integration and deployment tasks. The CI/CD pipeline consists of multiple specialized workflows that run on different triggers (push, pull request, release, schedule).

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull Request"]
        Release["Release published"]
        Schedule["Scheduled (daily)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        Tests["tests.yaml<br/>Main test suite"]
        Build["build.yaml<br/>Package building"]
        Bench["benchmarks.yaml<br/>Performance testing"]
        Plugin["plugin_tests.yaml<br/>Plugin compatibility"]
        CodeQL["codeql.yml<br/>Security analysis"]
    end
    
    subgraph "Outputs"
        Coverage["codecov.io<br/>Coverage reports"]
        TestPyPI["test.pypi.org<br/>Development packages"]
        PyPI["pypi.org<br/>Release packages"]
        Slack["Slack notifications<br/>Failure alerts"]
    end
    
    Push --> Tests
    Push --> Build
    PR --> Tests
    PR --> Bench
    PR --> Plugin
    PR --> CodeQL
    Release --> Build
    Schedule --> Tests
    Schedule --> CodeQL
    Manual --> Tests
    Manual --> Bench
    Manual --> Plugin
    Manual --> Build
    
    Tests --> Coverage
    Tests --> Slack
    Build --> TestPyPI
    Build --> PyPI
```

**Sources:** [.github/workflows/tests.yaml:1-180](), [.github/workflows/build.yaml:1-96](), [.github/workflows/benchmarks.yaml:1-45](), [.github/workflows/plugin_tests.yaml:1-56](), [.github/workflows/codeql.yml:1-41]()

### Workflow Triggers and Concurrency

All workflows implement concurrency control to prevent resource waste when new commits are pushed to a PR:

| Workflow | Concurrency Group | Cancel In Progress |
|----------|------------------|-------------------|
| `tests.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |
| `benchmarks.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |
| `plugin_tests.yaml` | `${{ github.workflow }}-${{ github.head_ref \|\| github.run_id }}` | Yes |

This pattern ensures that when a new commit is pushed to a PR, previous CI runs for that PR are cancelled automatically.

**Sources:** [.github/workflows/tests.yaml:11-13](), [.github/workflows/benchmarks.yaml:4-6](), [.github/workflows/plugin_tests.yaml:7-9]()

## Testing Infrastructure

### Main Test Suite Architecture

The `tests.yaml` workflow executes the comprehensive test suite across multiple operating systems and Python versions. The workflow consists of three main jobs: `lint`, `tests`, and `check`.

```mermaid
graph LR
    subgraph "lint Job"
        LintSetup["Setup<br/>Python 3.14<br/>uv package manager"]
        LintCache["Cache mypy results"]
        PreCommit["pre-commit/action@v3.0.1<br/>Run all pre-commit hooks"]
        
        LintSetup --> LintCache
        LintCache --> PreCommit
    end
    
    subgraph "tests Job"
        TestSetup["Setup<br/>Python 3.9-3.14<br/>Matrix strategy"]
        InstallDeps["uv pip install<br/>-e '.[dev]' pytest-split"]
        RunTests["pytest<br/>-n=logical --dist=worksteal<br/>--cov --timeout=300"]
        UploadCov["Upload to<br/>codecov.io"]
        
        TestSetup --> InstallDeps
        InstallDeps --> RunTests
        RunTests --> UploadCov
    end
    
    subgraph "check Job"
        AllsGreen["re-actors/alls-green<br/>Verify all tests passed"]
    end
    
    subgraph "notify Job"
        SlackNotify["Slack notification<br/>On main branch failure"]
    end
    
    LintSetup --> TestSetup
    TestSetup --> AllsGreen
    TestSetup --> SlackNotify
```

**Sources:** [.github/workflows/tests.yaml:19-180]()

### Test Matrix Configuration

The test matrix uses different strategies for different operating systems to optimize CI resource usage:

| Operating System | Python Versions | Test Splitting |
|-----------------|----------------|----------------|
| `ubuntu-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No (runs all tests) |
| `macos-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | No (runs all tests) |
| `windows-latest` | 3.9, 3.10, 3.11, 3.12, 3.13, 3.14 | Yes (4 groups per version) |

Windows tests are split into 4 parallel groups using `pytest-split` with the `least_duration` algorithm. Each Python version on Windows spawns 4 separate jobs, each running a different test group:

```mermaid
graph TB
    WindowsPy39["windows-latest<br/>Python 3.9"]
    WindowsPy310["windows-latest<br/>Python 3.10"]
    WindowsPy314["windows-latest<br/>Python 3.14"]
    
    Win39G1["Group 1<br/>--splits 4 --group 1"]
    Win39G2["Group 2<br/>--splits 4 --group 2"]
    Win39G3["Group 3<br/>--splits 4 --group 3"]
    Win39G4["Group 4<br/>--splits 4 --group 4"]
    
    WindowsPy39 --> Win39G1
    WindowsPy39 --> Win39G2
    WindowsPy39 --> Win39G3
    WindowsPy39 --> Win39G4
    
    Note["Similar splitting<br/>for other Python versions"]
    WindowsPy310 -.-> Note
    WindowsPy314 -.-> Note
```

This splitting strategy reduces Windows CI time by running tests in parallel. Test durations are cached in `.github/.test_durations` to optimize group distribution.

**Sources:** [.github/workflows/tests.yaml:54-131](), [.github/workflows/tests.yaml:156]()

### Test Execution Configuration

Tests are executed with the following pytest configuration:

```
pytest ${{ matrix.pytestargs }} \
  -n=logical \                    # Parallel execution using logical CPU count
  --dist=worksteal \              # Dynamic work distribution
  --timeout=300 \                 # 5-minute timeout per test
  --durations=0 \                 # Report all test durations
  --cov \                         # Coverage measurement
  --cov-report=xml \              # XML coverage report for codecov
  --cov-report=term \             # Terminal coverage report
  --durations-path=./.github/.test_durations  # Duration cache for splitting
```

The test environment sets:
- `COVERAGE_CORE=sysmon` - Uses system monitoring for coverage
- `PYTHONUTF8=1` - Ensures UTF-8 encoding on Windows
- `DVC_NO_ANALYTICS=true` - Disables analytics during testing (lint job)

**Sources:** [.github/workflows/tests.yaml:149-157](), [.github/workflows/tests.yaml:22-23]()

### Lint Job Configuration

The lint job runs pre-commit hooks across all platforms to ensure code quality:

1. **Python 3.14** is used for linting (latest version)
2. **uv** package manager installs development dependencies
3. **mypy cache** is preserved across runs using GitHub Actions cache
4. **pre-commit hooks** are executed via `pre-commit/action@v3.0.1`

The mypy cache key includes the OS, Python location, and `pyproject.toml` hash to ensure proper cache invalidation:

```
key: mypy-${{ runner.os }}-${{ env.pythonLocation }}-${{ hashFiles('pyproject.toml') }}
```

**Sources:** [.github/workflows/tests.yaml:19-49]()

## Benchmark Testing

The benchmarks workflow compares performance between the PR branch and the base branch to detect performance regressions.

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Base as Base Branch
    participant PR as PR Branch
    participant PyTest as pytest-benchmark
    
    GH->>Base: Checkout base branch SHA
    GH->>Base: Install dependencies
    Base->>PyTest: Run benchmarks --benchmark-autosave
    PyTest->>PyTest: Save baseline results
    
    GH->>PR: Checkout PR branch
    GH->>PR: Install dependencies (clean=false)
    PR->>PyTest: Run benchmarks --benchmark-compare
    PyTest->>PyTest: Compare with baseline
    PyTest->>GH: Fail if >5% regression (min:5%)
```

The benchmark workflow executes two specific benchmark tests:
- `test_init` - Repository initialization performance
- `test_help` - CLI help command performance

Benchmarks are grouped by name and compared with a 5% minimum threshold using `--benchmark-compare-fail=min:5%`. This means the build fails if any benchmark regresses by more than 5%.

**Sources:** [.github/workflows/benchmarks.yaml:1-45]()

## Plugin Compatibility Testing

The `plugin_tests.yaml` workflow verifies compatibility between DVC and its storage plugins by testing plugin test suites against the current DVC PR.

```mermaid
graph TB
    Checkout1["Checkout DVC PR<br/>to ./dvc"]
    Checkout2["Checkout plugin repo<br/>to ./$plugin"]
    Install["Install DVC@PR + plugin<br/>uv pip install ./dvc[testing]<br/>uv pip install -e ./$plugin[tests]"]
    RunTests["Run plugin tests<br/>pytest -v -n=auto<br/>working-directory: $plugin"]
    
    Checkout1 --> Checkout2
    Checkout2 --> Install
    Install --> RunTests
```

Currently configured plugins:
- **dvc-s3** - Amazon S3 storage backend

The workflow clones both the DVC repository and the plugin repository, installs DVC from the PR branch along with the plugin's test dependencies, then runs the plugin's test suite. This ensures that DVC changes don't break plugin functionality.

**Sources:** [.github/workflows/plugin_tests.yaml:1-56]()

## Security Analysis

CodeQL performs static security analysis on the Python codebase:

| Configuration | Value |
|--------------|-------|
| Language | `python` |
| Queries | `security-extended` |
| Schedule | Weekly (Tuesday 19:32 UTC) |
| Triggers | Push to main, PR to main, manual dispatch |

The workflow runs CodeQL initialization, analysis, and uploads results to GitHub Security tab for review.

**Sources:** [.github/workflows/codeql.yml:1-41]()

## Build and Release Process

### Package Building Workflow

The `build.yaml` workflow handles package creation and distribution to PyPI repositories.

```mermaid
graph TB
    subgraph "Build Job"
        Checkout["Checkout with<br/>fetch-depth: 0"]
        SetupPy["Setup Python 3.14<br/>Setup uv"]
        VersionOverride["Conditional:<br/>Set SETUPTOOLS_SCM_OVERRIDES_FOR_DVC<br/>if push to main"]
        BuildPkg["Build package<br/>echo 'PKG = \"pip\"' > dvc/_build.py<br/>uv build"]
        CheckDist["uv tool run twine check<br/>--strict dist/*"]
        UploadArtifact["Upload artifact<br/>name: Packages"]
        
        Checkout --> SetupPy
        SetupPy --> VersionOverride
        VersionOverride --> BuildPkg
        BuildPkg --> CheckDist
        CheckDist --> UploadArtifact
    end
    
    subgraph "test-pypi-publish Job"
        DownloadTest["Download Packages artifact"]
        PublishTest["pypa/gh-action-pypi-publish<br/>repository-url: test.pypi.org<br/>skip-existing: true"]
        
        DownloadTest --> PublishTest
    end
    
    subgraph "pypi-publish Job"
        DownloadProd["Download Packages artifact"]
        PublishProd["pypa/gh-action-pypi-publish<br/>Production PyPI"]
        
        DownloadProd --> PublishProd
    end
    
    UploadArtifact --> DownloadTest
    UploadArtifact --> DownloadProd
```

**Sources:** [.github/workflows/build.yaml:1-96]()

### Version Management

DVC uses `setuptools-scm` for automatic version management based on Git tags. The version scheme varies by context:

| Context | Version Scheme | Environment Variable |
|---------|---------------|---------------------|
| Release (tagged) | Standard semantic version (e.g., `1.2.3`) | None |
| Development (main) | Version with local scheme omitted | `SETUPTOOLS_SCM_OVERRIDES_FOR_DVC='{local_scheme="no-local-version"}'` |

For pushes to main (development builds), the local version scheme is disabled to allow uploads to Test PyPI. This is configured at [.github/workflows/build.yaml:32-34]().

Before building, the workflow creates `dvc/_build.py` with `PKG = "pip"` to indicate the package manager used for installation. This file is used by DVC's analytics system.

**Sources:** [.github/workflows/build.yaml:32-39]()

### Publishing Strategy

The build workflow implements a multi-stage publishing strategy with environment protection:

```mermaid
graph LR
    Build["build job<br/>Always runs"]
    
    TestPyPI["test-pypi-publish<br/>Environment: test-pypi<br/>Condition: push to main OR release"]
    
    PyPI["pypi-publish<br/>Environment: pypi<br/>Condition: release only"]
    
    Build --> TestPyPI
    Build --> PyPI
    
    TestPyPI -.->|"skip-existing: true"| TestPyPIRepo[("test.pypi.org")]
    PyPI --> PyPIRepo[("pypi.org")]
```

Publishing conditions:
- **test-pypi-publish**: Runs on release published OR (repository is 'treeverse/dvc' AND push to main)
- **pypi-publish**: Runs only on release published

Both publishing jobs use trusted publishing with `id-token: write` permissions for secure authentication without API tokens.

**Sources:** [.github/workflows/build.yaml:50-96]()

## Development Environment Setup

### Installing for Development

To set up a development environment:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/treeverse/dvc
   cd dvc
   ```

2. **Install with development dependencies:**
   ```bash
   uv pip install -e ".[dev]" --system
   ```
   
   The `[dev]` extra includes all testing and development dependencies defined in `pyproject.toml`.

3. **Install pre-commit hooks:**
   ```bash
   pre-commit install
   ```

The CI workflows use `uv` as the package manager for fast, reliable dependency installation. On Windows, symlinks are used instead of hardlinks:
```
UV_LINK_MODE: ${{ runner.os == 'Windows' && 'symlink' || 'hardlink' }}
```

**Sources:** [.github/workflows/tests.yaml:40-42](), [README.rst:166-170]()

### Running Tests Locally

To run the test suite locally with the same configuration as CI:

```bash
# Run all tests with coverage
pytest -n=logical --dist=worksteal --timeout=300 --cov --cov-report=term

# Run specific test module
pytest tests/unit/test_config.py -v

# Run with benchmark comparison
pytest --benchmark-compare --benchmark-compare-fail=min:5% dvc/testing/benchmarks/
```

The test suite uses:
- `pytest-xdist` for parallel execution (`-n=logical`)
- `pytest-timeout` for test timeouts (`--timeout=300`)
- `pytest-cov` for coverage measurement (`--cov`)
- `pytest-split` for test group splitting (Windows CI only)

**Sources:** [.github/workflows/tests.yaml:154-156](), [.github/workflows/benchmarks.yaml:41-44]()

### Repository Initialization for Testing

The test suite frequently initializes temporary DVC repositories using the `init` function from `dvc.repo.init`. The initialization process:

1. Creates `.dvc` directory structure
2. Initializes configuration via `Config.init(dvc_dir)`
3. Creates `.dvcignore` file via `init_dvcignore(root_dir)`
4. Tracks DVC files in SCM via `scm_context`

The `init` function supports several modes:
- **`no_scm=True`**: Initialize without SCM (sets `core.no_scm` config)
- **`force=True`**: Override existing `.dvc` directory
- **`subdir=True`**: Initialize in subdirectory of parent SCM repo

**Sources:** [dvc/repo/init.py:15-96](), [dvc/commands/init.py:38-56]()

## Continuous Feedback Mechanisms

### Failure Notifications

The test workflow includes a notification job that alerts the team when tests fail on the main branch:

```mermaid
graph LR
    TestsFail["tests job<br/>Fails on main"]
    CheckNeeds["notify job<br/>if: github.ref == 'refs/heads/main' && failure()"]
    Slack["rtCamp/action-slack-notify<br/>Message: 'CI Failed on main :boom:'"]
    
    TestsFail --> CheckNeeds
    CheckNeeds --> Slack
```

The Slack notification includes:
- **Webhook**: `${{ secrets.SLACK_WEBHOOK }}`
- **Color**: Determined by job status
- **Username**: `DVC-CI`

**Sources:** [.github/workflows/tests.yaml:167-179]()

### Coverage Reporting

Test coverage is automatically uploaded to codecov.io after each test run:

```yaml
- name: upload coverage report
  uses: codecov/codecov-action@v5
```

Coverage badges are displayed in the README showing current test coverage percentage.

**Sources:** [.github/workflows/tests.yaml:157-158](), [README.rst:255-257]()

### Status Checks

The `check` job uses the `re-actors/alls-green` action to provide a single status check that summarizes all test results:

```yaml
check:
  if: always()
  needs: [tests]
  runs-on: ubuntu-latest
  steps:
    - uses: re-actors/alls-green@release/v1
      with:
        jobs: ${{ toJSON(needs) }}
```

This creates a single required status check that passes only if all matrix jobs pass, simplifying branch protection rules.

**Sources:** [.github/workflows/tests.yaml:159-166]()

---

