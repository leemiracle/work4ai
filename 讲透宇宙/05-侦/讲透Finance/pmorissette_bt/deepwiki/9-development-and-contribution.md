<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 9 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development and contribution process for bt. It covers initial setup, contribution guidelines, and project organization. For detailed information on specific aspects of development, see the subpages:

- **Page 9.1**: Development Workflow - Makefile targets, code quality tools, and local development process
- **Page 9.2**: Testing and CI/CD - Test framework, GitHub Actions workflows, and continuous integration
- **Page 9.3**: Building and Distribution - Cython compilation, wheel creation, and PyPI deployment

## Quick Start for Contributors

```bash
# Clone the repository
git clone https://github.com/pmorissette/bt.git
cd bt

# Install in development mode with all dependencies
make develop

# Run linting and tests
make lint
make test

# Build Cython extensions for local development
make build_dev
```

Sources: [Makefile:7-8](), [Makefile:13-15](), [Makefile:10-11](), [Makefile:46-47]()

## Development Environment Setup

### Prerequisites

The bt project requires the following for development:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.9 - 3.13 | Core runtime |
| Git | Any recent version | Source control |
| C compiler | Platform-specific | Cython compilation |
| pip | Latest | Package installation |

Sources: [.github/workflows/deploy.yml:18-23]()

### Installation Process

The `make develop` command executes `pip install -e .[dev]`, which:

1. Installs bt in editable mode (`-e` flag)
2. Installs all development dependencies defined in `setup.py` under the `[dev]` extra
3. Includes testing tools (pytest, pytest-cov), linting tools (ruff), build tools (cython, wheel, twine), and documentation tools (sphinx, matplotlib, jupyter)

```bash
make develop
```

This installs the package in development mode, allowing you to modify code without reinstalling.

Sources: [Makefile:7-8]()

### Building Cython Extensions

The bt.core module can be compiled with Cython for performance optimization. For local development:

```bash
make build_dev
```

This executes `python setup.py build_ext --inplace`, compiling `bt/core.py` to a platform-specific extension module (`.so` on Unix, `.pyd` on Windows).

Sources: [Makefile:46-47]()

#### Development Environment Flow

```mermaid
flowchart TD
    Clone["git clone"] --> Develop["make develop"]
    Develop --> InstallEditable["pip install -e .[dev]"]
    InstallEditable --> DevDeps["Install dev dependencies:<br/>pytest, ruff, cython, sphinx"]
    DevDeps --> BuildExt["make build_dev<br/>(optional)"]
    BuildExt --> Compile["python setup.py build_ext --inplace"]
    Compile --> Ready["Development environment ready"]
    
    InstallEditable -.-> SkipBuild["Skip Cython build<br/>for pure Python mode"]
    SkipBuild --> Ready
```

Sources: [Makefile:7-8](), [Makefile:46-47]()

## Development Workflow Overview

The bt project provides Makefile targets for common development tasks. For detailed workflow information, see **Page 9.1: Development Workflow**.

### Common Makefile Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `develop` | `pip install -e .[dev]` | Install in development mode |
| `lint` | `ruff check` + `ruff format --check` | Check code style |
| `fix` | `ruff check --fix` + `ruff format` | Auto-fix style issues |
| `test` | `pytest` with coverage | Run test suite |
| `build_dev` | `python setup.py build_ext --inplace` | Build Cython extensions |
| `dist` | `python setup.py sdist` | Build source distribution |
| `clean` | Remove build artifacts | Clean workspace |
| `docs` | `make -C docs/ html` | Build documentation |
| `upload` | `twine upload dist/*` | Upload to PyPI |

Sources: [Makefile:1-61]()

### Typical Development Cycle

```mermaid
flowchart LR
    Edit["Edit source files"] --> Lint["make lint"]
    Lint --> Fix["make fix<br/>(if needed)"]
    Fix --> Test["make test"]
    Test --> Commit["git commit"]
    Commit --> Push["git push"]
    Push --> PR["Create PR"]
```

Sources: [Makefile:10-19]()

## Testing and CI/CD Overview

The bt project uses pytest for testing and GitHub Actions for continuous integration. For detailed information, see **Page 9.2: Testing and CI/CD**.

### Testing Locally

The `make test` target runs the full test suite with coverage reporting:

```bash
make test
```

This executes `pytest -vvv tests --cov=bt --junitxml=python_junit.xml --cov-report=xml --cov-branch --cov-report term`, producing coverage reports and JUnit XML for CI integration.

Sources: [Makefile:10-11]()

### CI/CD Workflows

The project uses three GitHub Actions workflows:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `build.yml` | Push to master, PRs | Fast feedback: lint, test, build wheels (Python 3.11, 3 OS) |
| `regression.yml` | Push to master, PRs | Version compatibility testing (pandas/numpy matrix) |
| `deploy.yml` | Tag push (`v*`) | Build 15 platform-specific wheels + sdist for release |

Sources: [.github/workflows/build.yml:1-60](), [.github/workflows/regression.yml:1-49](), [.github/workflows/deploy.yml:1-160]()

#### CI Pipeline Flow

```mermaid
flowchart TD
    Trigger["Push/PR"] --> BuildWorkflow["build.yml"]
    BuildWorkflow --> Checkout["actions/checkout@v6"]
    Checkout --> SetupPython["actions/setup-python@v6"]
    SetupPython --> MakeDevelop["make develop"]
    MakeDevelop --> MakeLint["make lint"]
    MakeLint --> MakeTest["make test"]
    MakeTest --> MakeDist["make dist"]
    MakeDist --> Cibuildwheel["cibuildwheel<br/>cp311-*"]
    Cibuildwheel --> TwineCheck["twine check dist/*"]
    TwineCheck --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:22-59]()

## Building and Distribution Overview

The bt project uses `cibuildwheel` to build platform-specific wheels and supports Cython compilation for performance. For detailed information, see **Page 9.3: Building and Distribution**.

### Build System Configuration

The build system is configured in `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools", "wheel", "cython>=0.29.25"]
```

Sources: [pyproject.toml:1-2]()

### Distribution Targets

The deployment workflow builds:

- **15 binary wheels**: Python 3.9-3.13 × (Linux-x86_64, macOS-x86_64, macOS-arm64, Windows-amd64)
- **1 source distribution**: Pure Python fallback

Sources: [.github/workflows/deploy.yml:10-108]()

### Local Building

```bash
# Build source distribution
make dist

# Clean build artifacts
make clean
```

Sources: [Makefile:21-23](), [Makefile:49-54]()

## Documentation

Documentation is built using Sphinx and can be generated locally or published to GitHub Pages.

### Documentation Commands

| Command | Purpose |
|---------|---------|
| `make docs` | Build HTML documentation in `docs/build/html/` |
| `make serve` | Serve documentation on `http://localhost:9087` |
| `make notebooks` | Launch Jupyter for editing example notebooks |
| `make pages` | Build and push documentation to `gh-pages` branch |

The `pages` target clones the `gh-pages` branch to `/tmp/docs/bt`, copies built HTML, commits, and pushes automatically.

Sources: [Makefile:28-44](), [Makefile:59-61]()

#### Documentation Build Process

```mermaid
flowchart LR
    Source["docs/source/"] --> SphinxBuild["make -C docs/ html"]
    SphinxBuild --> HTML["docs/build/html/"]
    HTML --> Serve["make serve<br/>http://localhost:9087"]
    HTML --> Pages["make pages"]
    Pages --> Clone["git clone -b gh-pages"]
    Clone --> Copy["cp -r docs/build/html/*"]
    Copy --> Commit["git commit + push"]
    Commit --> GHPages["GitHub Pages"]
```

Sources: [Makefile:28-40]()

## Project Structure

The bt repository follows a standard Python package structure:

```
bt/
├── .github/
│   ├── workflows/
│   │   ├── build.yml          # CI: lint, test, build
│   │   ├── deploy.yml         # CD: multi-platform wheels
│   │   └── regression.yml     # Version compatibility tests
│   └── dependabot.yml         # Automated dependency updates
├── bt/
│   ├── __init__.py            # Public API exports
│   ├── core.py                # Node, Strategy, Security (Cython-optimizable)
│   ├── algos.py               # Algo library
│   └── backtest.py            # Backtest execution engine
├── tests/                     # pytest test suite
├── docs/                      # Sphinx documentation
├── examples/                  # Jupyter notebook examples
├── Makefile                   # Development orchestration
├── setup.py                   # Package metadata
└── pyproject.toml             # Build system + tool config
```

Sources: [Makefile:1-61](), [.github/workflows/build.yml:1](), [.github/workflows/deploy.yml:1](), [.github/workflows/regression.yml:1](), [pyproject.toml:1-8]()

#### Repository Component Mapping

```mermaid
graph TB
    subgraph "Source Code"
        BtCore["bt/core.py<br/>Node, StrategyBase, SecurityBase"]
        BtAlgos["bt/algos.py<br/>Algo classes"]
        BtBacktest["bt/backtest.py<br/>Backtest, Result, run()"]
    end
    
    subgraph "Build System"
        SetupPy["setup.py<br/>Package metadata"]
        PyProject["pyproject.toml<br/>Build requirements"]
        Makefile["Makefile<br/>Development commands"]
    end
    
    subgraph "CI/CD Infrastructure"
        BuildYml[".github/workflows/build.yml<br/>Fast feedback loop"]
        DeployYml[".github/workflows/deploy.yml<br/>Release pipeline"]
        RegressionYml[".github/workflows/regression.yml<br/>Compatibility matrix"]
    end
    
    subgraph "Quality Assurance"
        Tests["tests/<br/>pytest suite"]
        Ruff["ruff<br/>(via pyproject.toml)"]
    end
    
    BtCore -.-> SetupPy
    PyProject --> BtCore
    Makefile --> Tests
    Makefile --> Ruff
    BuildYml --> Makefile
    DeployYml --> Makefile
    RegressionYml --> Tests
```

Sources: [Makefile:1-61](), [.github/workflows/build.yml:34-54](), [.github/workflows/deploy.yml:82-124](), [pyproject.toml:1-8]()

## Contribution Guidelines

### Submitting Changes

1. **Fork and clone** the repository
2. **Create a feature branch** from `master`
3. **Make changes** following code style guidelines
4. **Add tests** for new functionality in `tests/`
5. **Run checks locally**:
   ```bash
   make lint    # Check code style
   make test    # Run test suite
   ```
6. **Commit and push** to your fork
7. **Create a pull request** to `pmorissette/bt:master`

### Pull Request Requirements

- All tests in `build.yml` must pass (lint, test, package)
- Code coverage should not decrease
- New features require documentation updates
- Breaking changes require discussion in an issue first
- Commit messages should be clear and descriptive

Sources: [.github/workflows/build.yml:14-59]()

### Code Style Requirements

The project uses `ruff` for linting and formatting with configuration in `pyproject.toml`:

- Line length: 180 characters
- `__init__.py` files: Allow F401 (unused imports) and F403 (wildcard imports) for re-exports

All code must pass `make lint` before merging.

Sources: [pyproject.toml:4-8](), [Makefile:13-15]()

#### Contribution Workflow Diagram

```mermaid
flowchart TD
    Fork["Fork repository"] --> Clone["git clone your-fork"]
    Clone --> Branch["git checkout -b feature-name"]
    Branch --> Edit["Edit code"]
    Edit --> Local["make lint<br/>make test"]
    Local --> FixIssues{"All checks<br/>pass?"}
    FixIssues -->|No| Edit
    FixIssues -->|Yes| Commit["git commit"]
    Commit --> Push["git push origin feature-name"]
    Push --> PR["Create Pull Request"]
    PR --> CI["GitHub Actions CI"]
    CI --> Review["Code review"]
    Review --> Approve{"Approved?"}
    Approve -->|Changes requested| Edit
    Approve -->|Yes| Merge["Merge to master"]
```

Sources: [.github/workflows/build.yml:14-59]()

## Dependency Management

The project uses Dependabot for automated dependency updates:

| Ecosystem | Update Frequency | Configuration |
|-----------|------------------|---------------|
| GitHub Actions | Weekly | `.github/dependabot.yml` |
| Python (pip) | Monthly | `.github/dependabot.yml` |

Dependabot automatically creates pull requests when dependencies have updates available. These PRs trigger the CI pipeline for validation.

Sources: [.github/dependabot.yml:1-12]()

## Development Tools

The following tools are automatically installed by `make develop`:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Test framework with coverage | `Makefile` test target |
| `pytest-cov` | Coverage reporting | Generates XML and terminal reports |
| `ruff` | Linting and formatting | `pyproject.toml` |
| `twine` | PyPI package upload | Used in `make upload` |
| `cython` | C extension compilation | `pyproject.toml` build-system |
| `sphinx` | Documentation generation | `docs/` directory |
| `matplotlib` | Plot generation for docs/tests | Optional dependency |
| `jupyter` | Interactive notebook examples | `examples/` directory |

Sources: [Makefile:7-8](), [Makefile:10-11](), [pyproject.toml:1-2](), [pyproject.toml:4-8]()

### Tool Configuration Overview

```mermaid
graph LR
    subgraph "Configuration Files"
        PyProject["pyproject.toml"]
        SetupPy["setup.py"]
        Makefile["Makefile"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff<br/>(lint/format)"]
        Pytest["pytest<br/>(testing)"]
        Cython["cython<br/>(compilation)"]
        Sphinx["sphinx<br/>(docs)"]
    end
    
    PyProject -->|line-length=180<br/>per-file-ignores| Ruff
    Makefile -->|pytest -vvv --cov| Pytest
    PyProject -->|build-system requires| Cython
    Makefile -->|make -C docs/ html| Sphinx
```

Sources: [pyproject.toml:1-8](), [Makefile:10-30]()

## Troubleshooting Common Issues

### Build Failures

If you encounter build failures:

1. Make sure you have a compatible Python version installed
2. Ensure you have the required build tools for your platform
3. Check that all dependencies are installed correctly
4. Run `make clean` before rebuilding

### Test Failures

If tests are failing:

1. Run tests with verbose output: `python -m pytest -vvv tests`
2. Check if your changes conflict with existing functionality
3. Ensure your environment has all the necessary dependencies

---

