<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page Multi-Environment Testing with Tox · fetched 2026-11-16 -->

# Multi-Environment Testing with Tox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the tox-based multi-environment testing infrastructure in pyhwp, which enables automated testing across multiple Python interpreters (CPython 2.7, 3.5-3.8, PyPy, PyPy3, and Jython 2.7). For information about individual test types, see [Unit Testing](#7.4.1), [CLI Testing](#7.4.2), and [XSLT Testing](#7.4.3). For CI automation details, see [Continuous Integration](#7.6).

The tox system orchestrates test execution across different Python versions, manages isolated virtual environments, collects coverage data, and validates code quality through linting and documentation builds.

Sources: [tox.ini:1-45](), [.travis.yml:1-54]()

---

## Tox Configuration Structure

The pyhwp project uses tox 4.4.11+ to manage multi-environment testing. The configuration defines environment groups for different purposes: testing across Python versions, documentation builds, and code quality checks.

```mermaid
graph TD
    TOX["tox.ini<br/>min_version=4.4.11"]
    
    subgraph "Test Environments"
        PY27["py27<br/>Python 2.7"]
        PY35["py35<br/>Python 3.5"]
        PY36["py36<br/>Python 3.6"]
        PY37["py37<br/>Python 3.7"]
        PY38["py38<br/>Python 3.8"]
        PYPY["pypy<br/>PyPy 2.x"]
        PYPY3["pypy3<br/>PyPy 3.x"]
        JY27["jy27<br/>Jython 2.7"]
    end
    
    subgraph "Special Environments"
        DOCS["docs<br/>Documentation Build"]
        LINT["lint<br/>Code Quality"]
    end
    
    subgraph "Dependencies"
        TEST_DEPS["requirements/test.txt<br/>coverage>=7.2.3"]
        DOCS_DEPS["requirements/docs.txt<br/>sphinx>=3.0"]
        LINT_DEPS["requirements/lint.txt<br/>flake8, pyroma"]
    end
    
    TOX --> PY27
    TOX --> PY35
    TOX --> PY36
    TOX --> PY37
    TOX --> PY38
    TOX --> PYPY
    TOX --> PYPY3
    TOX --> JY27
    TOX --> DOCS
    TOX --> LINT
    
    PY27 -.-> TEST_DEPS
    PY35 -.-> TEST_DEPS
    PY36 -.-> TEST_DEPS
    PY37 -.-> TEST_DEPS
    PY38 -.-> TEST_DEPS
    PYPY -.-> TEST_DEPS
    PYPY3 -.-> TEST_DEPS
    JY27 -.-> TEST_DEPS
    DOCS -.-> DOCS_DEPS
    LINT -.-> LINT_DEPS
```

**Tox Environment Matrix**

Sources: [tox.ini:1-45](), [requirements/test.txt:1-19](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32]()

---

## Environment Configuration

### Standard Test Environments

All Python test environments follow the same execution pattern defined in the `[testenv]` section:

| Configuration | Value |
|---------------|-------|
| Working Directory | `{envtmpdir}` |
| Dependencies | `requirements/test.txt` |
| Environment Variables | `COLUMNS=80` |
| Test Commands | unittest discover + clitest |

The standard test environments execute two test suites:

1. **Unit Tests**: `coverage run --rcfile={toxinidir}/.coveragerc --parallel -m unittest discover {toxinidir}/tests`
2. **CLI Tests**: `env LANG=C {toxinidir}/bin/clitest --prefix 3 {toxinidir}/tests/cli_tests/*.txt`

Sources: [tox.ini:5-17]()

### PyPy Environments

The PyPy environments (`pypy` and `pypy3`) use identical configuration to standard CPython environments but run on PyPy interpreters:

```mermaid
graph LR
    PYPY["[testenv:pypy]"]
    PYPY3_IMPLICIT["pypy3<br/>uses default config"]
    TEST_TXT["requirements/test.txt"]
    
    PYPY --> TEST_TXT
    PYPY3_IMPLICIT -.default.-> TEST_TXT
```

**PyPy Test Environment Configuration**

Sources: [tox.ini:19-21]()

### Jython Environment

The Jython 2.7 environment requires special configuration because Jython must be installed separately:

```mermaid
graph TD
    JY27_ENV["[testenv:jy27]"]
    BASEPYTHON["basepython<br/>{toxinidir}/parts/jython2.7/bin/jython"]
    JYTHON_INSTALL["Makefile: install-jython<br/>jip + java -jar installer"]
    JYTHON_BIN["/parts/jython2.7/bin/jython"]
    
    JY27_ENV --> BASEPYTHON
    BASEPYTHON -.requires.-> JYTHON_BIN
    JYTHON_INSTALL --> JYTHON_BIN
```

**Jython Installation and Configuration**

The Jython interpreter is installed via the Makefile target `install-jython`, which:
1. Downloads jython-installer-2.7.1.jar using jip
2. Runs the installer in silent mode: `java -jar jython-installer-2.7.1.jar -s -d $(PWD)/parts/jython2.7`

Sources: [tox.ini:23-26](), [Makefile:139-145]()

---

## Test Execution Workflow

The test execution workflow in tox follows a multi-stage process for each environment:

```mermaid
graph TD
    START["tox invocation"]
    ENV_CREATE["Create virtual environment<br/>python -m venv"]
    INSTALL_DEPS["Install dependencies<br/>pip install -r requirements/test.txt"]
    CHANGE_DIR["Change to {envtmpdir}"]
    SYMLINK["Create samples symlink<br/>ln -sf {toxinidir}/samples"]
    
    subgraph "Test Execution"
        UNITTEST["coverage run --parallel<br/>-m unittest discover<br/>{toxinidir}/tests"]
        CLITEST["env LANG=C clitest<br/>--prefix 3<br/>cli_tests/*.txt"]
    end
    
    COVERAGE_FILE[".coverage.{envname}<br/>in {envtmpdir}"]
    
    START --> ENV_CREATE
    ENV_CREATE --> INSTALL_DEPS
    INSTALL_DEPS --> CHANGE_DIR
    CHANGE_DIR --> SYMLINK
    SYMLINK --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> COVERAGE_FILE
```

**Test Execution Pipeline per Environment**

### Key Execution Details

**Working Directory**: Tests run in `{envtmpdir}` (temporary directory created by tox) rather than the project root. This ensures test isolation and prevents pollution of the source tree.

**Sample Symlink**: The command `ln -sf {toxinidir}/samples` creates a symlink to the samples directory, allowing tests to access sample HWP files without copying them to each environment.

**Environment Variables**: `COLUMNS=80` is set to ensure consistent terminal width for CLI output tests.

**Coverage Parallel Mode**: The `--parallel` flag with coverage causes each environment to write to a separate `.coverage.{envname}` file, enabling coverage data to be combined later.

Sources: [tox.ini:8-17]()

---

## Special Environment Details

### Documentation Environment

The `docs` environment builds both HTML and PDF documentation:

```mermaid
graph LR
    DOCS_ENV["[testenv:docs]"]
    SPHINX["make -C docs<br/>html latexpdf"]
    HTML_OUTPUT["docs/.build/html"]
    PDF_OUTPUT["docs/.build/latex/*.pdf"]
    
    DOCS_ENV --> SPHINX
    SPHINX --> HTML_OUTPUT
    SPHINX --> PDF_OUTPUT
```

**Documentation Build Environment**

Configuration:
- **changedir**: `{toxinidir}` (stays in project root)
- **deps**: `requirements/docs.txt` (Sphinx 3.0.3, sphinx-intl, etc.)
- **whitelist_externals**: `make` (allows calling make command)

Sources: [tox.ini:28-35]()

### Lint Environment

The `lint` environment runs three code quality checks:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `check-manifest` | Verify MANIFEST.in completeness | Checks if all files are included in sdist |
| `pyroma` | Rate package quality | Analyzes setup.py and project metadata |
| `flake8` | Style and syntax checking | PEP 8 compliance on pyhwp directory |

```mermaid
graph TD
    LINT_ENV["[testenv:lint]"]
    
    subgraph "Quality Checks"
        CHECK_MANIFEST["check-manifest<br/>Verify packaging"]
        PYROMA["pyroma .<br/>Rate package quality"]
        FLAKE8["flake8 pyhwp<br/>Code style"]
    end
    
    PASS["All checks pass"]
    FAIL["Lint failures reported"]
    
    LINT_ENV --> CHECK_MANIFEST
    LINT_ENV --> PYROMA
    LINT_ENV --> FLAKE8
    
    CHECK_MANIFEST --> PASS
    PYROMA --> PASS
    FLAKE8 --> PASS
    
    CHECK_MANIFEST -.fails.-> FAIL
    PYROMA -.fails.-> FAIL
    FLAKE8 -.fails.-> FAIL
```

**Lint Environment Execution Flow**

Sources: [tox.ini:37-44]()

---

## Coverage Collection and Reporting

Coverage data is collected separately for each test environment and then combined for comprehensive reporting:

```mermaid
graph TD
    subgraph "Individual Environments"
        PY27_COV[".coverage.py27<br/>in .tox/py27/tmp"]
        PY38_COV[".coverage.py38<br/>in .tox/py38/tmp"]
        PYPY_COV[".coverage.pypy<br/>in .tox/pypy/tmp"]
        OTHER_COV["Other environment<br/>coverage files"]
    end
    
    COMBINE["coverage combine<br/>.tox/*/tmp"]
    
    subgraph "Combined Reports"
        COVERAGE_DATA[".coverage<br/>Combined data file"]
        TERM_REPORT["coverage report<br/>Terminal output"]
        HTML_REPORT["coverage html<br/>htmlcov/"]
        XML_REPORT["coverage xml<br/>coverage.xml"]
    end
    
    PY27_COV --> COMBINE
    PY38_COV --> COMBINE
    PYPY_COV --> COMBINE
    OTHER_COV --> COMBINE
    
    COMBINE --> COVERAGE_DATA
    COVERAGE_DATA --> TERM_REPORT
    COVERAGE_DATA --> HTML_REPORT
    COVERAGE_DATA --> XML_REPORT
```

**Coverage Collection and Reporting Pipeline**

### Coverage Configuration

The `.coveragerc` file (referenced by `--rcfile={toxinidir}/.coveragerc`) configures coverage behavior:

- **Parallel Mode**: Each environment writes `.coverage.{envname}` to avoid conflicts
- **Source Tracking**: Coverage tracks both `hwp5` package and `hwp5_tests` test module
- **Data Location**: Coverage files are written to `{envtmpdir}` within each tox environment

### Combining Coverage

The Makefile provides the `test-report` target for coverage aggregation:

```bash
coverage combine .tox/*/tmp
coverage report
coverage html
coverage xml
```

This command:
1. Searches all `.tox/*/tmp` directories for `.coverage.*` files
2. Combines them into a single `.coverage` database
3. Generates terminal, HTML, and XML reports

Sources: [tox.ini:12-12](), [Makefile:127-132](), [.travis.yml:51-52]()

---

## Local Development Usage

### Running All Tests

To run tests across all environments:

```bash
tox
```

This executes tests in all environments defined in `envlist`: docs, lint, py27, py35, py36, py37, py38, pypy, pypy3, jy27.

### Running Specific Environments

To test specific Python versions:

```bash
# Test only Python 2.7 and 3.8
tox -e py27,py38

# Run lint checks only
tox -e lint

# Build documentation only
tox -e docs
```

### Parallel Execution

The Makefile provides a parallel test target:

```bash
make test
```

This runs: `tox --parallel 2 -e py27,py38`, executing two environments simultaneously for faster feedback during development.

Sources: [Makefile:123-125]()

### Recreating Environments

To force recreation of virtual environments:

```bash
tox -r -e py38
```

This is useful when dependencies change or environments become corrupted.

---

## Travis CI Integration

Travis CI uses tox for matrix-based testing across platforms:

```mermaid
graph TD
    TRAVIS[".travis.yml<br/>Build Matrix"]
    
    subgraph "Matrix Jobs"
        M_LINT["python: 3.8<br/>TOXENV=lint"]
        M_PY27["python: 2.7<br/>TOXENV=py27"]
        M_PY35["python: 3.5<br/>TOXENV=py35"]
        M_PY36["python: 3.6<br/>TOXENV=py36"]
        M_PY37["python: 3.7<br/>TOXENV=py37"]
        M_PY38["python: 3.8<br/>TOXENV=py38"]
        M_PYPY["python: pypy<br/>TOXENV=pypy"]
        M_PYPY3["python: pypy3<br/>TOXENV=pypy3"]
        M_JY27["python: 2.7<br/>TOXENV=jy27"]
    end
    
    BEFORE["before_install:<br/>apt-get install<br/>libxml2-utils xsltproc"]
    INSTALL["install:<br/>pip install tox coverage<br/>buildout<br/>make install-jython"]
    SCRIPT["script:<br/>tox"]
    AFTER["after_success:<br/>coverage combine<br/>coveralls"]
    
    TRAVIS --> M_LINT
    TRAVIS --> M_PY27
    TRAVIS --> M_PY35
    TRAVIS --> M_PY36
    TRAVIS --> M_PY37
    TRAVIS --> M_PY38
    TRAVIS --> M_PYPY
    TRAVIS --> M_PYPY3
    TRAVIS --> M_JY27
    
    M_LINT --> BEFORE
    M_PY27 --> BEFORE
    BEFORE --> INSTALL
    INSTALL --> SCRIPT
    SCRIPT --> AFTER
```

**Travis CI Build Matrix with Tox**

### Matrix Configuration

The Travis build matrix creates separate jobs for each Python version, with special handling:

| Environment | Python Version | Distribution | Allow Failure |
|-------------|---------------|--------------|---------------|
| lint | 3.8 | default | No |
| py27 | 2.7 | default | No |
| py35 | 3.5 | default | No |
| py36 | 3.6 | default | No |
| py37 | 3.7 | xenial | No |
| py38 | 3.8 | xenial | No |
| pypy | pypy | default | Yes |
| pypy3 | pypy3 | default | Yes |
| jy27 | 2.7 | default | Yes |

**Allow Failures**: PyPy and Jython environments are marked as `allow_failures` because they are experimental and may have compatibility issues.

Sources: [.travis.yml:6-36]()

### Build Lifecycle

1. **before_install**: Install system dependencies (libxml2-utils, xsltproc)
2. **install**: 
   - Install Python tools: setuptools, pip, wheel, jip, tox, coverage, python-coveralls
   - Run buildout to set up project environment
   - Install Jython (if `TOXENV=jy27`)
3. **script**: Run `tox` (which automatically selects the environment based on `$TOXENV`)
4. **after_success**: 
   - Combine coverage from `.tox/*/tmp`
   - Report coverage to terminal
   - Upload to coveralls service

Sources: [.travis.yml:37-53]()

---

## Dependency Management in Tox

Each tox environment installs dependencies from requirements files:

```mermaid
graph TD
    subgraph "Requirements Files"
        TEST_TXT["requirements/test.txt<br/>coverage>=7.2.3<br/>cryptography>=40.0.1<br/>lxml>=4.9.2<br/>olefile>=0.46"]
        DOCS_TXT["requirements/docs.txt<br/>sphinx>=3.0.3<br/>sphinx-intl<br/>sphinx-argparse"]
        LINT_TXT["requirements/lint.txt<br/>flake8<br/>pyroma<br/>check-manifest"]
        BASE_TXT["requirements.txt<br/>Core runtime deps"]
    end
    
    subgraph "Environment Dependencies"
        TESTENV_DEPS["[testenv] deps"]
        DOCS_DEPS["[testenv:docs] deps"]
        LINT_DEPS["[testenv:lint] deps"]
    end
    
    TEST_TXT --> TESTENV_DEPS
    DOCS_TXT --> DOCS_DEPS
    LINT_TXT --> LINT_DEPS
    
    BASE_TXT -.included in.-> TEST_TXT
```

**Tox Dependency Resolution**

### Platform-Specific Dependencies

The requirements files use environment markers to handle platform differences:

```python
cryptography==40.0.1 ; platform_python_implementation != "Jython"
lxml==4.9.2 ; platform_python_implementation != "Jython"
olefile==0.46 ; platform_python_implementation != "Jython"
```

These dependencies are skipped on Jython because they require C extensions that don't work on the JVM.

Sources: [requirements/test.txt:11-16](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32]()

---

## Tox Environment Directories

Tox creates isolated directory structures for each environment:

| Directory | Purpose | Example |
|-----------|---------|---------|
| `parts/tox` | Tox working directory | Configured via `toxworkdir` |
| `.tox/py38` | Virtual environment root | Contains bin/, lib/, etc. |
| `.tox/py38/bin` | Environment executables | python, pip, coverage, nosetests |
| `.tox/py38/lib` | Installed packages | Site-packages with dependencies |
| `.tox/py38/tmp` | Test temporary directory | Working dir for tests, coverage files |

The `toxworkdir` setting in tox.ini specifies: `toxworkdir={toxinidir}/parts/tox`, placing all tox-managed environments under `parts/tox/` to keep them organized alongside other build artifacts.

Sources: [tox.ini:2-2](), [tox.ini:8-8]()

---

## Common Workflows

### Pre-commit Development Workflow

```bash
# Quick test on primary Python versions
make test

# Run full lint checks
tox -e lint

# View combined coverage report
make test-report
```

### Pre-release Testing

```bash
# Test all environments
tox

# Rebuild documentation
tox -e docs

# Check packaging
tox -e lint
```

### Debugging Test Failures

```bash
# Run single environment with verbose output
tox -e py38 -- -v

# Keep environment for manual inspection
tox -e py38 --notest

# Manually run commands in environment
.tox/py38/bin/python
.tox/py38/bin/coverage run -m unittest discover tests
```

### Cleaning Environments

```bash
# Remove all tox environments
rm -rf .tox

# Remove coverage files
rm -f .coverage .coverage.*
rm -rf htmlcov
```

Sources: [Makefile:123-136]()

---

## Historical Context

### Legacy Configuration

The repository contains an older tox configuration file `tox.ini.in` that reveals the evolution of the testing infrastructure:

**Old Configuration**:
- Used `envlist = py26,py27,pypy` (Python 2.6 support)
- Managed wheel files manually in `wheelhouse/`
- Used nose for test discovery
- Had complex custom installation logic

**Current Configuration**:
- Modern tox 4.4.11+ with simpler syntax
- Broader Python version support (2.7, 3.5-3.8)
- Uses pip for dependency management directly from requirements files
- Uses stdlib `unittest discover` instead of nose
- Simplified command structure

This transition reflects the project's maturation and adoption of modern Python packaging practices.

Sources: [tox.ini.in:1-21](), [tox.ini:1-45]()

---

