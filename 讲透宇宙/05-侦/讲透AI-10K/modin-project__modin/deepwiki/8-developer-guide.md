<!-- source: DeepWiki mcp.deepwiki.com · repo modin-project/modin · page 8 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/mamba-env/action.yml](.github/actions/mamba-env/action.yml)
- [.github/actions/python-only/action.yml](.github/actions/python-only/action.yml)
- [.github/actions/upload-coverage/action.yml](.github/actions/upload-coverage/action.yml)
- [.github/workflows/ci-notebooks.yml](.github/workflows/ci-notebooks.yml)
- [.github/workflows/ci-required.yml](.github/workflows/ci-required.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/fuzzydata-test.yml](.github/workflows/fuzzydata-test.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [docs/release_notes/release_notes-0.14.0.rst](docs/release_notes/release_notes-0.14.0.rst)
- [setup.cfg](setup.cfg)

</details>



This guide provides information for developers contributing to the Modin codebase. It covers development environment setup, testing infrastructure, and the CI/CD pipeline. For information about the architecture and system design, see [Architecture Overview](#1.1). For details on implementing specific features, see the relevant component pages.

## Scope

This page covers:
- Setting up a development environment with required dependencies
- Configuration of development tools (pytest, flake8, mypy, coverage)
- Organization of the test suite and testing utilities
- CI/CD workflows and test execution strategies
- Code quality checks and release processes

---

## Development Environment Setup

### Core Dependencies

Modin's development environment is managed through conda/mamba and pip. The primary environment file is `environment-dev.yml`, which includes all dependencies needed for development and testing.

**Key dependency categories:**

| Category | Tools | Purpose |
|----------|-------|---------|
| Test Framework | pytest, pytest-cov, pytest-xdist | Test execution and parallelization |
| Code Quality | flake8, black, isort, mypy, pydocstyle | Linting and formatting |
| Documentation | sphinx, numpydoc | Doc generation and validation |
| Engines | ray, dask, unidist, mpi4py | Distributed execution backends |

### Installation Methods

```mermaid
graph TB
    DEV[Developer] --> CHOICE{Installation Type}
    
    CHOICE -->|Full Environment| CONDA[Conda/Mamba Install]
    CHOICE -->|Minimal| PIP[Pip Install]
    
    CONDA --> ENV_FILE["environment-dev.yml<br/>All engines + dev tools"]
    ENV_FILE --> MAMBA["mamba env create"]
    MAMBA --> INSTALL_MODIN["pip install -e ."]
    
    PIP --> REQUIREMENTS["requirements-dev.txt<br/>Basic dev tools"]
    REQUIREMENTS --> PIP_INSTALL["pip install -r requirements-dev.txt<br/>pip install -e '.[all]'"]
    
    CHOICE -->|Engine-Specific| ENGINE_ENV["Engine Environment"]
    ENGINE_ENV --> UNIDIST_LINUX["requirements/env_unidist_linux.yml"]
    ENGINE_ENV --> UNIDIST_WIN["requirements/env_unidist_win.yml"]
    
    INSTALL_MODIN --> VERIFY["Verify Installation:<br/>import modin.pandas as pd"]
    PIP_INSTALL --> VERIFY
    UNIDIST_LINUX --> VERIFY
    UNIDIST_WIN --> VERIFY
```

**Sources:** [environment-dev.yml](), [requirements-dev.txt](), [requirements/env_unidist_linux.yml](), [setup.cfg:1-71]()

### Version Management

Modin uses `versioneer` for automatic version management based on git tags. The version configuration is defined in `setup.cfg`:

```
[versioneer]
VCS = git
style = pep440
versionfile_source = modin/_version.py
versionfile_build = modin/_version.py
tag_prefix =
parentdir_prefix = modin-
```

Version information is automatically generated at build time and stored in `modin/_version.py`.

**Sources:** [setup.cfg:6-12](), [versioneer.py:18]()

---

## Development Tools Configuration

### pytest Configuration

The test framework is configured in `setup.cfg` with the following key settings:

```ini
[tool:pytest]
addopts = --cov-config=setup.cfg --cov=modin --cov-append --cov-report= -m "not exclude_by_default"
xfail_strict=true
markers =
    exclude_in_sanity
    exclude_by_default
filterwarnings =
    error:.*defaulting to pandas.*:UserWarning
```

**Key features:**
- **Coverage tracking:** Automatically collects coverage data for all test runs
- **Strict xfail:** Tests marked as expected to fail will fail the build if they pass
- **Custom markers:** `exclude_in_sanity` for slow tests, `exclude_by_default` for special tests
- **Warning filters:** Treats "defaulting to pandas" warnings as errors to catch unimplemented operations

**Sources:** [setup.cfg:14-21]()

### Code Quality Tools

```mermaid
graph TB
    subgraph "Linting Pipeline"
        CODE[Source Code] --> FLAKE8["flake8<br/>Style checking"]
        CODE --> MYPY["mypy<br/>Type checking"]
        CODE --> BLACK["black<br/>Code formatting"]
        CODE --> ISORT["isort<br/>Import sorting"]
        CODE --> PYDOC["pydocstyle<br/>Docstring validation"]
    end
    
    subgraph "Configuration Files"
        SETUP["setup.cfg"]
        MYPY_INI["mypy.ini"]
    end
    
    SETUP --> FLAKE8_CFG["[flake8]<br/>max-line-length=88<br/>ignore=E203,E266,E501,W503"]
    SETUP --> ISORT_CFG["[isort]<br/>profile=black"]
    SETUP --> COV_CFG["[coverage:run]<br/>parallel=True<br/>relative_files=true"]
    
    MYPY_INI --> MYPY
    FLAKE8_CFG --> FLAKE8
    ISORT_CFG --> ISORT
    
    FLAKE8 --> PASS{All Checks Pass?}
    MYPY --> PASS
    BLACK --> PASS
    ISORT --> PASS
    PYDOC --> PASS
    
    PASS -->|Yes| CI_SUCCESS[CI Success]
    PASS -->|No| CI_FAIL[CI Failure]
```

**flake8 configuration:**
- Max line length: 88 (matching black)
- Ignored codes: E203, E266, E501, W503 (black compatibility)
- Selected checkers: B, C, E, F, W, T, B9, NIC
- Per-file ignores for specific patterns

**isort configuration:**
- Profile: `black` (ensures compatibility with black formatting)

**mypy configuration:**
- Type checking enforcement on annotated code
- Configuration in `mypy.ini`

**Sources:** [setup.cfg:23-35](), [.github/workflows/ci.yml:49-75](), [.github/workflows/ci-required.yml:96-106]()

### Coverage Configuration

```mermaid
graph TB
    subgraph "Coverage Collection"
        TEST1["Test Run 1"] --> COV1[".coverage.uuid1"]
        TEST2["Test Run 2"] --> COV2[".coverage.uuid2"]
        TEST3["Test Run N"] --> COV3[".coverage.uuidN"]
    end
    
    subgraph "Coverage Configuration"
        SOURCE["[coverage:run]<br/>source=modin/*"]
        OMIT["omit=<br/>modin/sql/*<br/>modin/tests/*<br/>modin/_version.py"]
        PARALLEL["parallel=True"]
        RELATIVE["relative_files=true"]
    end
    
    COV1 --> MERGE["coverage combine"]
    COV2 --> MERGE
    COV3 --> MERGE
    
    SOURCE --> COV1
    OMIT --> COV1
    PARALLEL --> COV1
    RELATIVE --> COV1
    
    MERGE --> REPORT["coverage xml"]
    REPORT --> CODECOV["Upload to Codecov"]
    
    subgraph "Exclusions"
        EXCLUDE["[coverage:report]<br/>exclude_lines=<br/>pragma: no cover<br/>raise NotImplementedError<br/>raise AssertionError"]
    end
    
    EXCLUDE --> REPORT
```

**Key configuration details:**
- **Parallel mode:** Enables concurrent test execution with separate coverage files
- **Relative files:** Required for cross-platform coverage merging (Linux/Windows)
- **Omitted paths:** Experimental APIs, tests, and generated files
- **Excluded patterns:** Defensive code and abstract methods

**Sources:** [setup.cfg:37-71](), [.github/workflows/ci.yml:788-828]()

---

## Testing Infrastructure

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["modin/tests/"]
        
        TESTS --> PANDAS["pandas/<br/>API compatibility tests"]
        TESTS --> CORE["core/<br/>Internal implementation tests"]
        TESTS --> CONFIG["config/<br/>Configuration tests"]
        TESTS --> NUMPY["numpy/<br/>NumPy API tests"]
        TESTS --> EXPERIMENTAL["experimental/<br/>Experimental features"]
        TESTS --> INTERCHANGE["interchange/<br/>Dataframe protocol tests"]
        
        PANDAS --> DF_TESTS["dataframe/<br/>test_*.py"]
        PANDAS --> SERIES["test_series.py"]
        PANDAS --> IO["test_io.py"]
        PANDAS --> GROUPBY["test_groupby.py"]
        PANDAS --> API["test_api.py"]
        
        CORE --> STORAGE["storage_formats/<br/>base/test_internals.py<br/>pandas/test_internals.py"]
        CORE --> DISPATCHER["test_dispatcher.py"]
        
        EXPERIMENTAL --> XGBOOST["xgboost/<br/>test_*.py"]
        EXPERIMENTAL --> PIPELINE["test_pipeline.py"]
        EXPERIMENTAL --> FUZZY["test_fuzzydata.py"]
    end
    
    subgraph "Test Categories"
        CAT1["API Compatibility<br/>Compare Modin vs pandas"]
        CAT2["Internals<br/>Partition management"]
        CAT3["I/O Operations<br/>read_*/to_* functions"]
        CAT4["Engine-Specific<br/>Ray/Dask/Unidist"]
    end
    
    PANDAS --> CAT1
    CORE --> CAT2
    IO --> CAT3
    XGBOOST --> CAT4
```

**Sources:** [.github/workflows/ci.yml:459-541]()

### Test Utility Functions

```mermaid
graph LR
    subgraph "Test Creation"
        CREATE["create_test_dfs()"]
        CREATE_SERIES["create_test_series()"]
    end
    
    subgraph "Comparison Utilities"
        EVAL["eval_general()<br/>Execute on Modin & pandas"]
        EQUALS["df_equals()<br/>Compare results"]
        ASSERT["Custom assertions"]
    end
    
    subgraph "Test Patterns"
        PATTERN1["1. Generate paired objects<br/>create_test_dfs()"]
        PATTERN2["2. Execute operation<br/>eval_general()"]
        PATTERN3["3. Compare results<br/>df_equals()"]
    end
    
    CREATE --> MODIN_DF["Modin DataFrame"]
    CREATE --> PANDAS_DF["pandas DataFrame"]
    
    MODIN_DF --> EVAL
    PANDAS_DF --> EVAL
    
    EVAL --> MODIN_RESULT["Modin Result"]
    EVAL --> PANDAS_RESULT["pandas Result"]
    
    MODIN_RESULT --> EQUALS
    PANDAS_RESULT --> EQUALS
    
    EQUALS --> CHECK{Match?}
    CHECK -->|Yes| PASS["Test Pass"]
    CHECK -->|No| FAIL["Test Fail:<br/>Values/dtype/index/columns differ"]
    
    PATTERN1 --> PATTERN2
    PATTERN2 --> PATTERN3
```

**Key utilities:**
- **`create_test_dfs(data)`:** Creates both Modin and pandas DataFrames with identical data
- **`create_test_series(data)`:** Creates both Modin and pandas Series with identical data
- **`eval_general(modin_obj, pandas_obj, operation)`:** Executes the same operation on both objects
- **`df_equals(modin_df, pandas_df)`:** Comprehensive comparison checking values, dtypes, index, columns

**Sources:** [.github/workflows/ci.yml:488-515]()

### Test Markers and Filtering

The test suite uses pytest markers to categorize tests:

| Marker | Purpose | Usage |
|--------|---------|-------|
| `exclude_in_sanity` | Tests that are too slow for sanity checks | Quick validation on PRs |
| `exclude_by_default` | Special tests (e.g., requires external services) | Run only when needed |

**Sanity test pattern:**
```bash
pytest -m "not exclude_in_sanity" modin/tests/pandas/test_series.py
```

**Sources:** [setup.cfg:17-19](), [.github/workflows/ci.yml:676-677]()

---

## CI/CD Workflows

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main"]
        SCHEDULE["Scheduled<br/>(Wed/Thu)"]
    end
    
    subgraph "Required Checks (ci-required.yml)"
        TITLE["PR Title Validation<br/>FEAT/FIX/DOCS/REFACTOR/TEST/PERF-#N:"]
        DOCS["Build Docs<br/>sphinx-build"]
        PYDOC["Pydocstyle<br/>Docstring validation"]
        BLACK["Black + isort<br/>Code formatting"]
    end
    
    subgraph "Main Test Suite (ci.yml)"
        FILTER["execution-filter<br/>Path-based engine selection"]
        LINT["Linting<br/>mypy + flake8"]
        NO_ENGINE["No-engine tests<br/>test_api.py, test_headers.py"]
        INTERNALS["Internal tests<br/>test_dispatcher.py, config/"]
        
        FILTER --> FULL_MATRIX["Full Test Matrix"]
        FILTER --> SANITY["Sanity Tests"]
    end
    
    subgraph "Specialized Tests"
        NOTEBOOKS["ci-notebooks.yml<br/>Tutorial validation"]
        FUZZY["fuzzydata-test.yml<br/>Fuzzy data testing"]
        CODEQL["codeql.yml<br/>Security analysis"]
    end
    
    PR --> TITLE
    PR --> FILTER
    PUSH --> FULL_MATRIX
    SCHEDULE --> FULL_MATRIX
    
    TITLE --> DOCS
    DOCS --> PYDOC
    PYDOC --> BLACK
    
    FILTER --> DECISION{Engine Changed?}
    DECISION -->|Yes| FULL_MATRIX
    DECISION -->|No| SANITY
```

**Sources:** [.github/workflows/ci.yml:1-31](), [.github/workflows/ci-required.yml:1-21]()

### Test Matrix Strategy

The main CI workflow (`ci.yml`) uses a multi-dimensional test matrix:

```mermaid
graph TB
    subgraph "Test Matrix Dimensions"
        OS["Operating System<br/>ubuntu | windows"]
        PYTHON["Python Version<br/>3.9 | 3.10 | 3.11"]
        ENGINE["Engine<br/>python | ray | dask | native"]
        GROUP["Test Group<br/>group_1 | group_2 | group_3 | group_4"]
    end
    
    subgraph "Matrix Generation"
        EVENT{Event Type}
        EVENT -->|push| ALL["All Engines<br/>[python, ray, dask, native]"]
        EVENT -->|pull_request| FILTER["execution-filter job"]
        
        FILTER --> PATHS{Changed Paths}
        PATHS -->|modin/core/execution/ray/**| ADD_RAY["Add ray"]
        PATHS -->|modin/core/execution/dask/**| ADD_DASK["Add dask"]
        PATHS -->|modin/core/execution/unidist/**| ADD_UNIDIST["Add unidist"]
        PATHS -->|Other| BASE["[python, native]"]
        
        ADD_RAY --> ENGINES["engines = [python, native, ray]"]
        ADD_DASK --> ENGINES
        BASE --> ENGINES
    end
    
    subgraph "Optimization"
        ENGINES --> EXCLUSIONS["Exclude Combinations:<br/>python + group_2/3/4<br/>native + group_2/3/4"]
        EXCLUSIONS --> FINAL["Final Matrix:<br/>~24 jobs (push)<br/>~6 jobs (PR)"]
    end
    
    OS --> FINAL
    PYTHON --> FINAL
    GROUP --> FINAL
```

**Matrix optimization strategies:**

1. **Path-based filtering:** Only test engines affected by code changes
2. **Engine-specific grouping:** `python` and `native` engines run all tests in one job
3. **Conditional exclusions:** Skip unnecessary matrix combinations
4. **Scheduled variations:** Different Python versions on different days

**Sources:** [.github/workflows/ci.yml:259-294](), [.github/workflows/ci.yml:369-397]()

### execution-filter Job

The `execution-filter` job analyzes changed files to determine which engines need full testing:

```mermaid
graph TB
    CHECKOUT["Checkout Code"] --> PATHS["dorny/paths-filter@v3"]
    
    PATHS --> FILTER_DEF["Filter Definition"]
    
    subgraph "Path Patterns"
        SHARED["shared:<br/>modin/core/execution/dispatching/**"]
        RAY["ray:<br/>shared + modin/core/execution/ray/**"]
        DASK["dask:<br/>shared + modin/core/execution/dask/**"]
        UNIDIST["unidist:<br/>shared + modin/core/execution/unidist/**"]
        EXP["experimental:<br/>modin/experimental/**"]
    end
    
    FILTER_DEF --> SHARED
    FILTER_DEF --> RAY
    FILTER_DEF --> DASK
    FILTER_DEF --> UNIDIST
    FILTER_DEF --> EXP
    
    SHARED --> OUTPUT["Output Variables:<br/>ray: true/false<br/>dask: true/false<br/>unidist: true/false<br/>experimental: true/false"]
    RAY --> OUTPUT
    DASK --> OUTPUT
    UNIDIST --> OUTPUT
    
    OUTPUT --> ENGINES["engines = python + native<br/>+ (ray if ray=true)<br/>+ (dask if dask=true)"]
    
    ENGINES --> CONSUMER["test-all job<br/>test-sanity job<br/>test-all-unidist job"]
```

**Logic:**
- If files in `modin/core/execution/ray/**` changed → test Ray engine
- If files in `modin/core/execution/dask/**` changed → test Dask engine
- If files in `modin/core/execution/unidist/**` changed → test Unidist engine
- Otherwise → only test `python` and `native` engines (fast)

**Sources:** [.github/workflows/ci.yml:259-294]()

### Test Execution Patterns

#### Full Tests (test-all)

```mermaid
graph TB
    START["test-all job"] --> SETUP["Environment Setup"]
    
    SETUP --> SERVICES["Docker Services:<br/>moto (S3 mock)<br/>postgres"]
    SERVICES --> ENGINE_CONFIG["Set Engine:<br/>MODIN_ENGINE=${{matrix.engine}}"]
    
    ENGINE_CONFIG --> CHECKS{Engine Type}
    
    CHECKS -->|native| NATIVE_FORMAT["MODIN_STORAGE_FORMAT=Native"]
    CHECKS -->|ray on ubuntu| RAY_MEMORY["MODIN_MEMORY=1000000000"]
    CHECKS -->|ray on windows| RAY_CLUSTER["Start ray cluster<br/>MODIN_RAY_CLUSTER=True"]
    
    NATIVE_FORMAT --> TESTS
    RAY_MEMORY --> TESTS
    RAY_CLUSTER --> TESTS
    
    subgraph "Test Execution Sequence"
        TESTS["Partitioned Tests<br/>test_benchmark_mode.py<br/>test_partition_api.py<br/>xgboost tests"]
        
        TESTS --> GROUP{Test Group}
        
        GROUP -->|python/native| ALL_GROUPS["All Tests<br/>One Job"]
        GROUP -->|ray/dask| CURRENT_GROUP["Current Group Only<br/>group_1/2/3/4"]
        
        ALL_GROUPS --> ADDITIONAL["Additional Tests<br/>test_io.py<br/>interchange protocol<br/>integrations"]
        CURRENT_GROUP --> ADDITIONAL
        
        ADDITIONAL --> COVERAGE["Upload Coverage"]
    end
    
    COVERAGE --> CLEANUP["Cleanup:<br/>Stop ray cluster (if windows)"]
```

**Test groups breakdown:**
- **group_1:** Core dataframe operations (binary, default, iter, reduce, udf, window, pickle)
- **group_2:** Series operations, metadata, rolling, expanding
- **group_3:** Reshape, general functions, concat
- **group_4:** I/O operations, interchange protocol, integrations

**Sources:** [.github/workflows/ci.yml:369-551]()

#### Sanity Tests (test-sanity)

Sanity tests run a subset of tests for engines where full testing is skipped:

```bash
# Example sanity test execution
MODIN_ENGINE=ray python -m pytest -m "not exclude_in_sanity" modin/tests/pandas/test_series.py
```

**Sanity test selection:**
- DataFrame core operations: binary, default, iter, reduce, udf, window, pickle
- Series tests (marked subset)
- NumPy API tests
- I/O tests (marked subset)
- Interchange protocol tests

**Sources:** [.github/workflows/ci.yml:552-708]()

### Coverage Collection Pipeline

```mermaid
graph TB
    subgraph "Test Execution"
        JOB1["Job 1: test-internals"] --> COV1["Upload .coverage.uuid1"]
        JOB2["Job 2: test-all ubuntu ray"] --> COV2["Upload .coverage.uuid2"]
        JOB3["Job 3: test-all windows dask"] --> COV3["Upload .coverage.uuid3"]
        JOBN["Job N: ..."] --> COVN["Upload .coverage.uuidN"]
    end
    
    COV1 --> ARTIFACT1["Artifact: coverage-data-uuid1"]
    COV2 --> ARTIFACT2["Artifact: coverage-data-uuid2"]
    COV3 --> ARTIFACT3["Artifact: coverage-data-uuid3"]
    COVN --> ARTIFACTN["Artifact: coverage-data-uuidN"]
    
    subgraph "Coverage Aggregation"
        ARTIFACT1 --> MERGE["merge-coverage-artifacts job"]
        ARTIFACT2 --> MERGE
        ARTIFACT3 --> MERGE
        ARTIFACTN --> MERGE
        
        MERGE --> COMBINED["Single Artifact:<br/>coverage-data"]
    end
    
    subgraph "Coverage Upload"
        COMBINED --> DOWNLOAD["Download coverage-data"]
        DOWNLOAD --> COMBINE["python -m coverage combine"]
        COMBINE --> XML["python -m coverage xml"]
        XML --> CODECOV["Upload to codecov.io"]
    end
    
    subgraph "UUID Generation"
        UUID["Generate UUID:<br/>python -c 'import uuid; print(uuid.uuid4())'"]
        UUID --> RENAME["mv .coverage .coverage.$UUID"]
    end
    
    RENAME --> COV1
    RENAME --> COV2
    RENAME --> COV3
```

**UUID strategy rationale:**
- Each job generates a unique coverage file name to avoid conflicts
- Artifacts are uploaded separately to prevent race conditions
- Merge job combines all artifacts into a single downloadable artifact
- Upload job combines coverage data and sends to Codecov

**Sources:** [.github/actions/upload-coverage/action.yml:1-19](), [.github/workflows/ci.yml:788-828]()

### Environment Setup Actions

Modin uses reusable GitHub Actions for environment setup:

#### mamba-env Action

```yaml
# Usage in workflows
- uses: ./.github/actions/mamba-env
  with:
    environment-file: environment-dev.yml
    python-version: ${{matrix.python-version}}
```

**Features:**
- Caches conda packages by week and environment file hash
- Uses Miniforge3 with mamba for faster package resolution
- Installs Modin in development mode (`pip install .`)
- Lists installed packages for debugging

**Sources:** [.github/actions/mamba-env/action.yml:1-49]()

#### python-only Action

```yaml
# Usage for simple tasks
- uses: ./.github/actions/python-only
  with:
    python-version: "3.9"
```

**Features:**
- Minimal Python installation for linting/docs
- Caches pip packages
- Used for tasks that don't need full environment

**Sources:** [.github/actions/python-only/action.yml:1-16]()

---

## Release Process

### PyPI Publishing Workflow

```mermaid
graph TB
    subgraph "Trigger Conditions"
        SCHEDULE["Scheduled:<br/>Wed 00:42 UTC"]
        TAG["Git Tag Push"]
        MANUAL["Manual Dispatch"]
    end
    
    SCHEDULE --> RELEASE["publish-to-pypi.yml"]
    TAG --> RELEASE
    MANUAL --> RELEASE
    
    subgraph "Build Process"
        RELEASE --> CHECKOUT["Checkout Code<br/>fetch-depth=0"]
        CHECKOUT --> TAG_CHECK{Event Type}
        
        TAG_CHECK -->|push| LATEST_TAG["Checkout latest tag:<br/>git describe --tags"]
        TAG_CHECK -->|other| CURRENT["Use current commit"]
        
        LATEST_TAG --> PYTHON["Set up Python 3.9"]
        CURRENT --> PYTHON
        
        PYTHON --> BUILD["Build Distribution:<br/>python setup.py sdist bdist_wheel"]
        BUILD --> WHEEL["modin-*.whl<br/>modin-*.tar.gz"]
    end
    
    subgraph "Publication"
        WHEEL --> ARTIFACT["Upload Artifact:<br/>modin-wheel-and-source-tarball"]
        ARTIFACT --> CONDITION{Event == 'push'?}
        
        CONDITION -->|Yes| PYPI["Publish to PyPI:<br/>pypa/gh-action-pypi-publish"]
        CONDITION -->|No| SKIP["Skip Publication"]
        
        PYPI --> TRUSTED["Trusted Publishing<br/>(id-token: write)"]
    end
```

**Publishing strategy:**
1. **Scheduled builds:** Weekly builds on Wednesday (testing)
2. **Tag-based releases:** When a tag is pushed, build and publish to PyPI
3. **Manual dispatch:** Allows on-demand builds without publishing

**Security:**
- Uses PyPI trusted publishing (no manual token management)
- Requires `id-token: write` permission
- Only publishes on tag push events

**Sources:** [.github/workflows/publish-to-pypi.yml:1-46]()

---

## Additional Testing Workflows

### Notebook Testing

```mermaid
graph TB
    TRIGGER["PR with changes to:<br/>modin/** or examples/tutorial/**"] --> MATRIX["Test Matrix"]
    
    subgraph "Matrix Configuration"
        MATRIX --> EXEC["Execution Modes:<br/>pandas_on_ray<br/>pandas_on_dask<br/>pandas_on_unidist"]
    end
    
    subgraph "Environment Setup"
        EXEC --> CACHE["Cache datasets:<br/>taxi.csv"]
        CACHE --> DEPS["Install dependencies:<br/>requirements.txt"]
        DEPS --> KERNEL["Setup kernel (unidist only):<br/>mpi4py configuration"]
    end
    
    subgraph "Test Execution"
        KERNEL --> FORMAT["Format Check:<br/>black + flake8"]
        FORMAT --> PYTEST["pytest on notebooks:<br/>nbconvert execution"]
        PYTEST --> VALIDATE["Validate output cells"]
    end
```

**Key aspects:**
- Tests tutorial notebooks for all execution modes
- Uses cached datasets to avoid repeated downloads
- Validates that notebooks execute without errors
- Checks code formatting in test files

**Sources:** [.github/workflows/ci-notebooks.yml:1-80]()

### Fuzzy Data Testing

```mermaid
graph TB
    TRIGGER["PR with changes to core code"] --> MATRIX["Engine Matrix:<br/>ray, dask"]
    
    MATRIX --> RUN["pytest modin/tests/experimental/test_fuzzydata.py"]
    
    subgraph "Fuzzy Testing"
        RUN --> GENERATE["Generate random DataFrames"]
        GENERATE --> OPERATIONS["Apply random operations"]
        OPERATIONS --> COMPARE["Compare Modin vs pandas"]
        COMPARE --> LOG["Log results to file"]
    end
    
    LOG --> ARTIFACT["Upload log artifact:<br/>fuzzydata-test-workflow-{engine}"]
    
    subgraph "Test Configuration"
        WARN["Ignore UserWarnings:<br/>-Wignore::UserWarning"]
        VERBOSE["Log level: INFO"]
    end
    
    WARN --> RUN
    VERBOSE --> RUN
```

**Purpose:** Find edge cases and unexpected behavior through randomized testing.

**Sources:** [.github/workflows/fuzzydata-test.yml:1-52]()

### Security Analysis

CodeQL workflow provides automated security scanning:

```mermaid
graph TB
    EVENT["Push/PR to main"] --> INIT["Initialize CodeQL"]
    
    INIT --> CONFIG["Load config:<br/>.github/workflows/codeql/codeql-config.yml"]
    CONFIG --> QUERIES["Queries:<br/>security-and-quality"]
    
    QUERIES --> BUILD["Autobuild"]
    BUILD --> ANALYZE["Perform Analysis"]
    ANALYZE --> RESULTS["Security Results:<br/>Visible in GitHub Security tab"]
```

**Sources:** [.github/workflows/codeql.yml:1-48]()

---

