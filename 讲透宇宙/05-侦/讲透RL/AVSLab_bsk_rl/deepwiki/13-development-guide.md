<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 13 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build/action.yml](.github/actions/build/action.yml)
- [.github/workflows/commit_checks.yml](.github/workflows/commit_checks.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/publish-wheels.yml](.github/workflows/publish-wheels.yml)
- [.github/workflows/pull_request_closed.yml](.github/workflows/pull_request_closed.yml)
- [.github/workflows/version_bumper.sh](.github/workflows/version_bumper.sh)

</details>



This document provides technical information for developers contributing to the `bsk_rl` project. It covers the development environment setup, code quality standards, testing practices, CI/CD workflows, and documentation generation processes.

For installation instructions, see [Installation and Setup](#1.1). For example usage and tutorials, see [Examples and Tutorials](#12).

---

## Development Workflow Overview

The `bsk_rl` project follows a Git-based workflow with automated quality checks and continuous integration. All contributions must pass linting, formatting, testing, and documentation build checks before being merged.

```mermaid
graph TB
    subgraph "Local Development"
        CLONE["Clone Repository"]
        BRANCH["Create Feature Branch"]
        CODE["Write Code"]
        LOCAL_TEST["Run Local Tests"]
        COMMIT["Commit with Format"]
    end
    
    subgraph "Pull Request"
        PR["Create Pull Request"]
        
        subgraph "Automated Checks"
            RUFF["Ruff Linting"]
            ISORT["isort Formatting"]
            COMMIT_CHECK["Commit Message Check"]
            PYTEST["pytest on 3.10, 3.11"]
            DOC_BUILD["Documentation Build"]
        end
        
        REVIEW["Code Review"]
    end
    
    subgraph "Merge and Release"
        MERGE["Merge to develop"]
        VERSION_BUMP["Auto Version Bump"]
        TAG["Create Tag"]
        PUBLISH["Publish to PyPI"]
        DOCS_DEPLOY["Deploy Docs to GitHub Pages"]
    end
    
    CLONE --> BRANCH
    BRANCH --> CODE
    CODE --> LOCAL_TEST
    LOCAL_TEST --> COMMIT
    COMMIT --> PR
    
    PR --> RUFF
    PR --> ISORT
    PR --> COMMIT_CHECK
    PR --> PYTEST
    PR --> DOC_BUILD
    
    RUFF --> REVIEW
    ISORT --> REVIEW
    COMMIT_CHECK --> REVIEW
    PYTEST --> REVIEW
    DOC_BUILD --> REVIEW
    
    REVIEW --> MERGE
    MERGE --> VERSION_BUMP
    VERSION_BUMP --> TAG
    TAG --> PUBLISH
    MERGE --> DOCS_DEPLOY
```

**Sources:** [.github/workflows/commit_checks.yml:1-65](), [.github/workflows/pull_request_closed.yml:1-40](), [.github/workflows/publish-wheels.yml:1-59]()

---

## Setting Up the Development Environment

### Editable Installation

Install `bsk_rl` in editable mode to enable local code changes without reinstallation:

```bash
pip install -e '.[all]'
```

This installs all optional dependencies. For specific dependency groups:

```bash
pip install -e '.[rllib,docs]'  # Install RLlib and documentation dependencies
```

### Installing Basilisk Large Data

After installation, fetch the Basilisk large data files required for simulation:

```bash
bskLargeData
```

This command is executed automatically in CI/CD workflows via [.github/actions/build/action.yml:24-26]().

### Development Dependencies

The following optional dependency groups are available:

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `rllib` | Ray RLlib integration for distributed training | `ray[rllib]` |
| `docs` | Documentation generation | `sphinx`, `sphinx-rtd-theme`, `myst-parser` |
| `all` | All optional dependencies | All of the above |

**Sources:** [.github/actions/build/action.yml:1-27]()

---

## Code Quality Standards

### Linting and Formatting

The project enforces code quality using two tools:

1. **Ruff** - Fast Python linter and formatter
2. **isort** - Import statement sorting

These checks run automatically on pull requests via [.github/workflows/commit_checks.yml:5-11]().

#### Running Locally

Before committing, run formatting checks:

```bash
ruff check .
ruff format .
isort .
```

### Commit Message Format

All commit messages must follow a strict format enforced by [.github/workflows/commit_checks.yml:13-34]():

**Required Format:**
```
Issue #XXX: Brief description
```
or
```
[#XXX] Brief description
```

**Special Prefixes:**
- `[MINOR]` - Minor changes that don't require an issue
- `[AUTO]` - Automated commits (e.g., version bumps)
- `[RELEASE]` - Release-related commits

**Constraints:**
- First line must not exceed 72 characters [.github/workflows/commit_checks.yml:26-34]()
- Pattern must match for all commits in a pull request [.github/workflows/commit_checks.yml:21]()

**Example Valid Commit:**
```
Issue #42: Add support for custom observation components
```

**Sources:** [.github/workflows/commit_checks.yml:13-34]()

---

## Testing

### Test Execution

Tests are written using `pytest` and run automatically on pull requests. The CI/CD system tests against multiple Python versions to ensure compatibility.

```mermaid
graph LR
    subgraph "Test Matrix"
        PY310["Python 3.10"]
        PY311["Python 3.11"]
    end
    
    subgraph "Test Phases"
        CHECKOUT["Checkout Code"]
        BUILD["Build Environment"]
        PYTEST["Run pytest"]
    end
    
    PY310 --> CHECKOUT
    PY311 --> CHECKOUT
    
    CHECKOUT --> BUILD
    BUILD --> PYTEST
    
    subgraph "pytest Configuration"
        VERBOSE["-v: Verbose output"]
        SHOW_SUMMARY["-s: Show print statements"]
        REPORT_ALL["-ra: Report all outcomes"]
        TRACEBACK["--tb=long: Full tracebacks"]
        LOG_CLI["-o log_cli=true: Show logs"]
        LOG_LEVEL["-o log_level=DEBUG: Debug logging"]
    end
    
    PYTEST --> VERBOSE
    PYTEST --> SHOW_SUMMARY
    PYTEST --> REPORT_ALL
    PYTEST --> TRACEBACK
    PYTEST --> LOG_CLI
    PYTEST --> LOG_LEVEL
```

### Running Tests Locally

Execute the full test suite:

```bash
pytest -v -s -ra --tb=long -o log_cli=true -o log_level=DEBUG
```

The options used in CI are defined in [.github/workflows/commit_checks.yml:49]():
- `-v`: Verbose output showing each test
- `-s`: Show print statements and logging output
- `-ra`: Report all test outcomes (passed, failed, skipped, etc.)
- `--tb=long`: Full traceback on failures
- `-o log_cli=true`: Enable CLI logging
- `-o log_level=DEBUG`: Set log level to DEBUG

### Test Organization

Tests are located in the `tests/` directory and organized by component. Each test file should correspond to a module or class being tested.

**Sources:** [.github/workflows/commit_checks.yml:36-49]()

---

## CI/CD Workflows

The project uses GitHub Actions for continuous integration and deployment. Three main workflows orchestrate the development pipeline.

### Commit Checks Workflow

**File:** [.github/workflows/commit_checks.yml:1-65]()

**Trigger:** Pull requests

**Jobs:**

| Job | Purpose | Tools |
|-----|---------|-------|
| `formatting` | Enforce code style | `ruff`, `isort` |
| `check-commit-message` | Validate commit format | `gsactions/commit-message-checker` |
| `run-pytest` | Execute test suite | `pytest` on Python 3.10 and 3.11 |
| `check-doc-build` | Verify documentation builds | `sphinx`, `pandoc` |

```mermaid
graph TB
    PR["Pull Request Opened/Updated"]
    
    subgraph "Parallel Jobs"
        FORMATTING["formatting<br/>Linting and Formatting"]
        COMMIT["check-commit-message<br/>Commit Format Validation"]
        PYTEST["run-pytest<br/>Test Suite on Python 3.10, 3.11"]
        DOC["check-doc-build<br/>Documentation Build Test"]
    end
    
    PR --> FORMATTING
    PR --> COMMIT
    PR --> PYTEST
    PR --> DOC
    
    FORMATTING --> PASS["All Checks Pass"]
    COMMIT --> PASS
    PYTEST --> PASS
    DOC --> PASS
    
    PASS --> MERGE["Ready to Merge"]
```

The test matrix in [.github/workflows/commit_checks.yml:39-42]() ensures compatibility across Python versions:

```yaml
strategy:
  fail-fast: false
  matrix:
    python-version: ["3.10", "3.11"]
```

### Documentation Workflow

**File:** [.github/workflows/documentation.yml:1-38]()

**Trigger:** Pushes to `develop` branch

**Steps:**
1. Install `pandoc` for documentation conversion
2. Build environment with Python 3.11 and `docs` dependencies
3. Run `sphinx` to generate HTML documentation
4. Deploy to GitHub Pages using `peaceiris/actions-gh-pages`

The workflow uses [.github/workflows/documentation.yml:31-37]() to deploy:

```yaml
- name: Deploy
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./docs/build/html
    force_orphan: true
```

**Permissions:** The workflow requires special GitHub token permissions defined in [.github/workflows/documentation.yml:9-12]().

### Pull Request Closed Workflow

**File:** [.github/workflows/pull_request_closed.yml:1-40]()

**Trigger:** Pull request merged to `develop` branch

**Automated Actions:**
1. **Version Bump:** Increments patch version in `pyproject.toml` using [.github/workflows/version_bumper.sh:1-43]()
2. **Commit:** Commits the version change with `[AUTO]` prefix
3. **Tag Creation:** Creates a Git tag with the new version number

**Version Bumping Logic:**

The [.github/workflows/version_bumper.sh:3-34]() script uses regex to extract and increment the patch version:

```bash
regex='([0-9]+\.[0-9]+\.)([0-9]+)'
# Extracts X.Y.Z, increments Z, updates pyproject.toml
```

**Sources:** [.github/workflows/documentation.yml:1-38](), [.github/workflows/pull_request_closed.yml:1-40](), [.github/workflows/version_bumper.sh:1-43]()

---

## Release and Publishing

### Package Publishing Workflow

**File:** [.github/workflows/publish-wheels.yml:1-59]()

**Trigger:** Git tags matching `v[0-9]*` (e.g., `v1.2.3`) or `test*` (for testing)

**Build Process:**

```mermaid
graph TB
    TAG["Git Tag Created<br/>v*.*.* or test*"]
    
    subgraph "Build Job"
        CHECKOUT["Checkout Code"]
        SETUP_PY["Setup Python 3.12"]
        BUILD["Build Wheel and sdist"]
        UPLOAD["Upload Artifacts"]
    end
    
    subgraph "Publish Job"
        DOWNLOAD["Download Artifacts"]
        CHECK_TAG{"Tag Type?"}
        TEST_PYPI["Publish to TestPyPI"]
        PYPI["Publish to PyPI"]
    end
    
    TAG --> CHECKOUT
    CHECKOUT --> SETUP_PY
    SETUP_PY --> BUILD
    BUILD --> UPLOAD
    
    UPLOAD --> DOWNLOAD
    DOWNLOAD --> CHECK_TAG
    
    CHECK_TAG -->|"test*"| TEST_PYPI
    CHECK_TAG -->|"v*.*.*"| PYPI
```

### Publishing Targets

| Tag Pattern | Destination | Repository URL |
|-------------|-------------|----------------|
| `test*` | TestPyPI | `https://test.pypi.org/legacy/` |
| `v[0-9]*` | PyPI | Production PyPI |

**Test Publishing:** Tags starting with `test` publish to TestPyPI for validation [.github/workflows/publish-wheels.yml:45-52]()

**Production Publishing:** Tags matching `v*.*.*` pattern publish to production PyPI [.github/workflows/publish-wheels.yml:54-58]()

### Release Process

1. **Merge to Develop:** Pull request is merged
2. **Auto Version Bump:** [.github/workflows/pull_request_closed.yml:23-39]() increments version
3. **Tag Creation:** New version tag is pushed
4. **Wheel Build:** [.github/workflows/publish-wheels.yml:22-25]() builds distribution packages
5. **PyPI Upload:** Package is published to PyPI

**Sources:** [.github/workflows/publish-wheels.yml:1-59](), [.github/workflows/pull_request_closed.yml:1-40]()

---

## Documentation Generation

### Local Documentation Build

Generate documentation locally using Sphinx:

```bash
cd docs
make html
```

The built documentation is output to `docs/build/html/`.

### Documentation Dependencies

Required packages (installed with `pip install -e '.[docs]'`):
- `sphinx` - Documentation generation framework
- `sphinx-rtd-theme` - Read the Docs theme
- `myst-parser` - Markdown parsing for Sphinx
- `pandoc` - Document conversion (system package)

### Documentation Workflow Integration

The documentation build is tested on every pull request via [.github/workflows/commit_checks.yml:51-64]():

```yaml
check-doc-build:
  name: Test Documentation Build
  runs-on: ubuntu-latest
  steps:
    - uses: pandoc/actions/setup@main
    - uses: actions/checkout@v4
    - uses: ./.github/actions/build
      with:
        python-version: 3.11
        pip-options: all,rllib,docs
    - name: Sphinx build
      run: |
        cd docs
        make html
```

On merge to `develop`, documentation is automatically deployed to GitHub Pages via [.github/workflows/documentation.yml:1-38]().

**Sources:** [.github/workflows/commit_checks.yml:51-64](), [.github/workflows/documentation.yml:1-38]()

---

## Reusable Build Action

### Custom GitHub Action

**File:** [.github/actions/build/action.yml:1-27]()

The project defines a reusable composite action for environment setup that is used across all workflows:

**Inputs:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `python-version` | string | `"3.11"` | Python version to install |
| `pip-options` | string | `"all"` | Dependency groups to install |

**Steps:**
1. Setup Python using `actions/setup-python` [.github/actions/build/action.yml:17-20]()
2. Install `bsk_rl` in editable mode with specified dependencies [.github/actions/build/action.yml:21-23]()
3. Fetch Basilisk large data [.github/actions/build/action.yml:24-26]()

**Usage Example:**

```yaml
- uses: ./.github/actions/build
  with:
    python-version: 3.11
    pip-options: all,rllib,docs
```

This action centralizes environment setup logic and ensures consistency across all workflows.

**Sources:** [.github/actions/build/action.yml:1-27]()

---

## CI/CD Architecture

The following diagram shows how the GitHub Actions workflows interact with the repository and external services:

```mermaid
graph TB
    subgraph "Repository Events"
        PR_OPEN["Pull Request Opened/Updated"]
        PUSH_DEV["Push to develop"]
        PR_MERGE["Pull Request Merged"]
        TAG_PUSH["Tag Pushed"]
    end
    
    subgraph "commit_checks.yml"
        CHECKS_TRIGGER["on: pull_request"]
        LINT_JOB["formatting job"]
        COMMIT_JOB["check-commit-message job"]
        TEST_JOB["run-pytest job"]
        DOC_JOB["check-doc-build job"]
    end
    
    subgraph "documentation.yml"
        DOCS_TRIGGER["on: push to develop"]
        DOCS_BUILD["Sphinx Build"]
        DOCS_DEPLOY["Deploy to GitHub Pages"]
    end
    
    subgraph "pull_request_closed.yml"
        CLOSED_TRIGGER["on: pull_request closed"]
        VERSION_BUMP["Run version_bumper.sh"]
        COMMIT_VERSION["Commit Version Change"]
        CREATE_TAG["Create Git Tag"]
    end
    
    subgraph "publish-wheels.yml"
        PUBLISH_TRIGGER["on: tag push"]
        BUILD_WHEEL["Build Wheel and sdist"]
        UPLOAD_PYPI["Publish to PyPI"]
        UPLOAD_TEST["Publish to TestPyPI"]
    end
    
    subgraph "build Action"
        BUILD_ACTION["Setup Python<br/>Install bsk_rl<br/>Fetch Basilisk Data"]
    end
    
    PR_OPEN --> CHECKS_TRIGGER
    CHECKS_TRIGGER --> LINT_JOB
    CHECKS_TRIGGER --> COMMIT_JOB
    CHECKS_TRIGGER --> TEST_JOB
    CHECKS_TRIGGER --> DOC_JOB
    
    LINT_JOB --> BUILD_ACTION
    TEST_JOB --> BUILD_ACTION
    DOC_JOB --> BUILD_ACTION
    
    PUSH_DEV --> DOCS_TRIGGER
    DOCS_TRIGGER --> DOCS_BUILD
    DOCS_BUILD --> DOCS_DEPLOY
    DOCS_BUILD --> BUILD_ACTION
    
    PR_MERGE --> CLOSED_TRIGGER
    CLOSED_TRIGGER --> VERSION_BUMP
    VERSION_BUMP --> COMMIT_VERSION
    COMMIT_VERSION --> CREATE_TAG
    
    CREATE_TAG --> TAG_PUSH
    TAG_PUSH --> PUBLISH_TRIGGER
    PUBLISH_TRIGGER --> BUILD_WHEEL
    BUILD_WHEEL --> UPLOAD_PYPI
    BUILD_WHEEL --> UPLOAD_TEST
```

**Key Integration Points:**

1. **Pull Request Flow:** All code changes must pass linting, formatting, testing, and documentation build checks
2. **Merge Flow:** Successful merge triggers automatic version bumping and tagging
3. **Tag Flow:** Version tags trigger package building and PyPI publishing
4. **Documentation Flow:** Pushes to `develop` trigger documentation regeneration and deployment

**Sources:** [.github/workflows/commit_checks.yml:1-65](), [.github/workflows/documentation.yml:1-38](), [.github/workflows/pull_request_closed.yml:1-40](), [.github/workflows/publish-wheels.yml:1-59](), [.github/actions/build/action.yml:1-27]()

---

