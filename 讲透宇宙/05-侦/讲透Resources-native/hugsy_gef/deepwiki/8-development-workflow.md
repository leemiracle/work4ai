<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 8 Development Workflow · fetched 2026-11-16 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.pylintrc](.pylintrc)
- [.python-version](.python-version)
- [docs/testing.md](docs/testing.md)

</details>



This document provides an overview of the complete development and contribution workflow for GEF. It describes the multi-stage quality assurance process from initial development through to merge, including automated validation, testing, and documentation generation.

Related pages:
- [Development Environment Setup](8.1) - Setting up pre-commit hooks and dependencies
- [Code Quality Tools](8.2) - Linting and formatting tools
- [CI/CD Pipeline](8.3) - Automated workflows
- [Contribution Process](8.4) - Pull request and review process

## Workflow Overview

GEF's development workflow implements a multi-stage quality gate system that validates code at three levels: local pre-commit validation, automated CI checks on pull requests, and automated documentation generation on merge.

### Development Workflow Diagram

```mermaid
flowchart TD
    DEV["Developer"]
    FORK["Fork Repository"]
    SETUP["Setup Environment<br/>pre-commit install"]
    CODE["Write Code"]
    PRECOMMIT["Pre-commit Hooks<br/>ruff, pylint, editorconfig"]
    LOCALTEST["Local Testing<br/>pytest"]
    PR["Submit Pull Request"]
    
    VALIDATE["validate.yml<br/>Pre-commit checks<br/>Link validation"]
    COVERAGE["coverage.yml<br/>pytest with coverage<br/>Post PR comment"]
    
    REVIEW["Code Review"]
    MERGE["Merge to main"]
    
    GENDOCS["generate-docs.yml<br/>generate-api-docs.sh<br/>generate-settings-docs.sh<br/>generate-coverage-docs.sh<br/>mkdocs gh-deploy"]
    
    GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
    
    DEV --> FORK
    FORK --> SETUP
    SETUP --> CODE
    CODE --> PRECOMMIT
    PRECOMMIT -->|Pass| LOCALTEST
    PRECOMMIT -->|Fail| CODE
    LOCALTEST -->|Pass| PR
    LOCALTEST -->|Fail| CODE
    
    PR --> VALIDATE
    PR --> COVERAGE
    VALIDATE -->|Pass| REVIEW
    VALIDATE -->|Fail| CODE
    COVERAGE --> REVIEW
    
    REVIEW -->|Changes Requested| CODE
    REVIEW -->|Approved| MERGE
    
    MERGE --> GENDOCS
    GENDOCS --> GHPAGES
```

The workflow uses three GitHub Actions workflows located in `.github/workflows/`:
- `validate.yml` - Runs pre-commit hooks and link validation
- `coverage.yml` - Executes test suite with coverage reporting
- `generate-docs.yml` - Generates and deploys documentation

Sources: [.github/workflows/validate.yml:1-33](), [.github/workflows/coverage.yml:1-65](), [.github/workflows/generate-docs.yml:1-36]()

## Local Development Cycle

Before submitting a pull request, developers work through a local development cycle with immediate feedback from pre-commit hooks and local testing.

### Local Validation Steps

| Stage | Tool/Command | Purpose | Configuration File |
|-------|--------------|---------|-------------------|
| Pre-commit | `pre-commit run --all-files` | Code formatting and linting | `.pre-commit-config.yaml` |
| Linting | `pylint --rcfile .pylintrc gef.py` | Python code quality | `.pylintrc` |
| Formatting | `ruff` (via pre-commit) | Code style enforcement | `.editorconfig` |
| Testing | `pytest -v -k "not benchmark" tests` | Unit and integration tests | `tests/requirements.txt` |
| Benchmarking | `pytest -k benchmark` | Performance regression detection | `tests/perf/benchmark.py` |

The pre-commit framework (configured via `.pre-commit-config.yaml`) runs automatically before each commit when installed via `pre-commit install`. It executes:
- `ruff` for linting
- `pylint` for additional code quality checks
- `.editorconfig` validation for consistent formatting

Sources: [docs/testing.md:134-189](), [.pylintrc:1-55](), [.editorconfig:1-25]()

### Python Version Compatibility

GEF requires Python 3.10+ and must be tested with the same Python version that GDB was compiled against. The project specifies Python 3.10.14 in `.python-version`. To determine GDB's Python version:

```bash
gdb -q -nx -ex "pi print('.'.join(map(str, sys.version_info[:2])))" -ex quit
```

This version detection command is also used in the CI pipeline at [.github/workflows/coverage.yml:34]().

Sources: [.python-version:1](), [docs/testing.md:27-32](), [.github/workflows/coverage.yml:34]()

## CI/CD Pipeline Execution

Pull requests trigger two automated workflows that validate changes before they can be merged. A third workflow executes after merge to regenerate documentation.

### CI Workflow Architecture

```mermaid
graph TB
    PR["Pull Request Event<br/>on: pull_request"]
    
    subgraph "Parallel CI Jobs"
        VALIDATE["validate.yml<br/>Job: pre_commit"]
        COVERAGE["coverage.yml<br/>Job: coverage"]
    end
    
    subgraph "validate.yml Execution"
        V_CHECKOUT["actions/checkout@v3"]
        V_PYTHON["Setup Python 3.8"]
        V_PRECOMMIT["pre-commit/action@v3.0.1"]
        V_LINKCHECK["lycheeverse/lychee-action@v2.0.2"]
    end
    
    subgraph "coverage.yml Execution"
        C_CHECKOUT["actions/checkout@v4"]
        C_SETUP["Install gdb-multiarch<br/>python3-dev, gdbserver<br/>qemu-user"]
        C_PYTEST["Run pytest with coverage<br/>bash scripts/generate-coverage-docs.sh"]
        C_COMPARE["Compare coverage scores<br/>current vs new"]
        C_COMMENT["Post PR comment<br/>actions/github-script@v7"]
    end
    
    PR --> VALIDATE
    PR --> COVERAGE
    
    VALIDATE --> V_CHECKOUT
    V_CHECKOUT --> V_PYTHON
    V_PYTHON --> V_PRECOMMIT
    V_PRECOMMIT --> V_LINKCHECK
    
    COVERAGE --> C_CHECKOUT
    C_CHECKOUT --> C_SETUP
    C_SETUP --> C_PYTEST
    C_PYTEST --> C_COMPARE
    C_COMPARE --> C_COMMENT
```

### Coverage Reporting

The `coverage.yml` workflow generates a detailed coverage report and posts the results as a comment on the pull request. The workflow:

1. Fetches the current coverage score from the deployed documentation at `https://hugsy.github.io/gef/coverage/gef_py.html`
2. Runs `pytest` with coverage collection via `scripts/generate-coverage-docs.sh`
3. Compares the new score against the current score
4. Posts a formatted comment showing the coverage delta

The coverage threshold is configured in the workflow:
- `MIN_COVERAGE: 70` - Minimum acceptable coverage percentage
- `ALLOWED_MARGIN: 0.01` - Acceptable margin for coverage decrease

Sources: [.github/workflows/validate.yml:1-33](), [.github/workflows/coverage.yml:1-65](), [.github/workflows/coverage.yml:28-45]()

### Documentation Generation Workflow

On merge to `main`, the `generate-docs.yml` workflow regenerates all documentation and deploys it to GitHub Pages:

```mermaid
flowchart LR
    MERGE["Merge to main"]
    TRIGGER["generate-docs.yml<br/>on: push (main)"]
    
    PREREQ["Install Prerequisites<br/>gdb-multiarch<br/>python3<br/>docs/requirements.txt<br/>tests/requirements.txt"]
    
    GDBINIT["Setup ~/.gdbinit<br/>source gef.py"]
    
    API["bash scripts/generate-api-docs.sh<br/>Uses lazydocs"]
    SETTINGS["bash scripts/generate-settings-docs.sh<br/>Extracts GEF settings"]
    COVDOCS["bash scripts/generate-coverage-docs.sh<br/>Generates HTML coverage"]
    
    MKDOCS["mkdocs gh-deploy --force<br/>Build and deploy to gh-pages"]
    
    GHPAGES["GitHub Pages<br/>hugsy.github.io/gef"]
    
    MERGE --> TRIGGER
    TRIGGER --> PREREQ
    PREREQ --> GDBINIT
    GDBINIT --> API
    GDBINIT --> SETTINGS
    GDBINIT --> COVDOCS
    API --> MKDOCS
    SETTINGS --> MKDOCS
    COVDOCS --> MKDOCS
    MKDOCS --> GHPAGES
```

The workflow uses three shell scripts located in `scripts/`:
- `generate-api-docs.sh` - Generates API documentation from Python docstrings
- `generate-settings-docs.sh` - Extracts and documents GEF configuration settings
- `generate-coverage-docs.sh` - Runs pytest with coverage and generates HTML reports

Sources: [.github/workflows/generate-docs.yml:1-36](), [.github/workflows/generate-docs.yml:26-31]()

## Testing in the Development Workflow

Testing is integrated at both the local development stage and the CI pipeline. The test suite uses `pytest` as the test runner and `RemoteGefUnitTestGeneric` as the base class for all tests.

### Test Execution Commands

```bash
# Run all functional tests (excluding benchmarks)
python3 -m pytest -v -k "not benchmark" tests

# Run only benchmark tests
pytest -k benchmark

# Run with PDB debugger on failure
pytest --pdb tests/commands/mycommand.py
```

### Test Infrastructure Dependencies

The test suite requires specific system packages installed by the CI workflow:

| Package | Purpose | Used In |
|---------|---------|---------|
| `gdb-multiarch` | Multi-architecture GDB | All tests |
| `python3-dev` | Python development headers | Test compilation |
| `gdbserver` | Remote debugging target | `gdbserver_session` tests |
| `qemu-user` | User-mode QEMU emulation | `qemuuser_session` tests |
| Python packages | `rpyc`, `pytest`, `pytest-benchmark` | Test framework |

The CI workflow installs these dependencies at [.github/workflows/coverage.yml:22-26]() and [.github/workflows/generate-docs.yml:20-25]().

### Test Base Class

Tests inherit from `RemoteGefUnitTestGeneric` (defined in `tests/utils.py`), which provides:
- `self._gdb` - Remote access to GDB API via rpyc
- `self._gef` - Remote access to GEF singleton object
- `self._conn` - rpyc connection object
- Test target management via `debug_target()` function

Example test structure:

```python
from tests.utils import RemoteGefUnitTestGeneric

class MyCommandTest(RemoteGefUnitTestGeneric):
    def test_cmd_my_command(self):
        gdb = self._gdb
        gef = self._gef
        
        # Execute GDB command and verify output
        output = gdb.execute("my-command", to_string=True)
        assert "expected output" in output
```

For detailed information on writing tests, see page [7.3 Writing Tests](7.3).

Sources: [docs/testing.md:1-106](), [docs/testing.md:16-24](), [docs/testing.md:54-93]()

## Quality Gate Requirements

Pull requests must pass all quality gates before they can be merged. These gates ensure code quality, test coverage, and documentation completeness.

### Automated Quality Checks

| Check | Workflow | Status Required | Configuration |
|-------|----------|----------------|---------------|
| Pre-commit validation | `validate.yml` | ✓ Pass | `.pre-commit-config.yaml` |
| Code formatting | `validate.yml` | ✓ Pass | `.editorconfig`, `ruff` |
| Linting | `validate.yml` | ✓ Pass | `.pylintrc` |
| Documentation links | `validate.yml` | Advisory | `lychee-action` config |
| Test coverage | `coverage.yml` | Advisory | MIN_COVERAGE: 70 |
| Coverage delta | `coverage.yml` | Advisory | Posted as comment |

The `validate.yml` workflow runs on all pull requests and enforces code style. The `coverage.yml` workflow runs in parallel and posts coverage metrics but does not block merge.

### Pylint Configuration

The `.pylintrc` file configures Python code quality checks. Key settings:

| Setting | Value | Description |
|---------|-------|-------------|
| `py-version` | 3.10 | Minimum Python version |
| `max-line-length` | 200 | Maximum line length |
| `max-module-lines` | 15000 | Maximum module size |
| `enable` | `F, E, ...` | Enabled error categories |
| `disable` | `all` (with specific enables) | Conservative approach |

The configuration enables critical checks (F=fatal, E=error) and selects specific warnings while disabling the verbose default set. This is defined at [.pylintrc:412-431]().

### Editor Configuration

The `.editorconfig` file enforces consistent formatting across editors:

```ini
[*.py]
indent_style = space
indent_size = 4

[*]
end_of_line = lf
insert_final_newline = true
charset = utf-8
trim_trailing_whitespace = true
```

These settings are validated by pre-commit hooks before code is committed.

Sources: [.github/workflows/validate.yml:9-33](), [.github/workflows/coverage.yml:28-33](), [.pylintrc:54-55](), [.pylintrc:412-431](), [.editorconfig:1-25]()

## Documentation Updates

Documentation must be updated when contributing changes to GEF. The documentation system uses MkDocs with automated generation scripts for API documentation, settings documentation, and coverage reports.

### When to Update Documentation

| Change Type | Documentation Required | Location |
|-------------|------------------------|----------|
| New command | Command documentation | `docs/commands/` |
| New API function | API documentation via docstrings | In Python code |
| New setting | Auto-generated by workflow | N/A |
| Architecture support | Architecture section | `docs/` |
| New feature | Feature documentation | `docs/` |
| Behavior change | Update existing docs | Relevant `docs/` file |

### Documentation Generation Process

The documentation generation workflow executes three shell scripts that extract information from the codebase:

1. **API Documentation** (`scripts/generate-api-docs.sh`)
   - Uses `lazydocs` to parse Python docstrings
   - Generates `docs/api/gef.md` and related files
   - Extracts class and function signatures

2. **Settings Documentation** (`scripts/generate-settings-docs.sh`)
   - Loads GEF into GDB and introspects configuration objects
   - Extracts setting names, types, and descriptions
   - Generates settings reference documentation

3. **Coverage Documentation** (`scripts/generate-coverage-docs.sh`)
   - Runs `pytest` with coverage plugin
   - Generates HTML coverage reports
   - Creates `docs/coverage/` directory with detailed reports

All three scripts are executed sequentially by the `generate-docs.yml` workflow at [.github/workflows/generate-docs.yml:26-31]() after a merge to `main`.

### MkDocs Deployment

After generation scripts complete, the workflow runs:

```bash
mkdocs gh-deploy --force
```

This command:
- Builds the static site from `docs/` and `mkdocs.yml`
- Pushes to the `gh-pages` branch
- Deploys to `https://hugsy.github.io/gef/`

The workflow configures git credentials at [.github/workflows/generate-docs.yml:34-35]() to enable the push to `gh-pages`.

Sources: [.github/workflows/generate-docs.yml:26-36]()

## License and Attribution

All contributions to GEF are released under the MIT license. By submitting a pull request, you agree to release your code under this license.

```
By contributing to `gef` code through the _Pull Requests_ mechanism, you accept to release the code
written by you under the MIT license.
```

Sources: [.github/CONTRIBUTING.md:3-9]()

---

