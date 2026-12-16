<!-- source: DeepWiki mcp.deepwiki.com · repo PyPortfolio/PyPortfolioOpt · page 6 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/help-needed.md](.github/ISSUE_TEMPLATE/help-needed.md)
- [.github/ISSUE_TEMPLATE/installation-error.md](.github/ISSUE_TEMPLATE/installation-error.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/About.rst](docs/About.rst)
- [docs/Contributing.rst](docs/Contributing.rst)
- [docs/Roadmap.rst](docs/Roadmap.rst)

</details>



## Purpose and Scope

This page provides comprehensive information for contributors and developers working on PyPortfolioOpt. It covers the complete development infrastructure including environment setup, tooling, workflows, quality assurance processes, and contribution guidelines. 

For detailed information on specific development subsystems, see the following child pages:
- Project configuration and dependencies: [Project Configuration](#6.1)
- Testing approach and test organization: [Testing Strategy](#6.2)
- GitHub Actions workflows and CI/CD: [CI/CD Pipeline](#6.3)
- Documentation build system: [Documentation System](#6.4)

**Sources:** [README.md:1-471](), [pyproject.toml:1-120](), [.github/workflows/main.yml:1-250](), [docs/index.rst:91-108]()

---

## Development Environment Setup

PyPortfolioOpt uses modern Python development tooling centered on **uv** for fast package management, **pytest** for testing, **ruff** for linting and formatting, and **Sphinx** for documentation generation.

### Installation for Development

The project supports three installation methods for development:

| Method | Command | Use Case |
|--------|---------|----------|
| **Standard editable install** | `pip install -e .` | Basic development with pip |
| **From source with dev dependencies** | `pip install -e ".[dev]"` | Development with testing tools |
| **Full development environment** | `uv pip install -e ".[all_extras,dev]"` | All optional dependencies included |

For contributors making significant modifications, clone the repository directly:

```bash
git clone https://github.com/PyPortfolio/PyPortfolioOpt.git
cd PyPortfolioOpt
```

The development environment requires C++ compiler support. On macOS, install XCode Command Line Tools. On Windows, install Visual Studio Build Tools.

### Development Tools Stack

The following diagram illustrates the primary tools and their interrelations in the development workflow:

```mermaid
graph TB
    subgraph "Package Management"
        UV["uv<br/>Fast package installer<br/>astral-sh/setup-uv@v7"]
    end
    
    subgraph "Code Quality"
        RUFF["ruff<br/>Linter & formatter<br/>tool.ruff in pyproject.toml"]
        PRECOMMIT["pre-commit<br/>Git hook framework<br/>.pre-commit-config.yaml"]
    end
    
    subgraph "Testing"
        PYTEST["pytest>=9.0.2<br/>Testing framework<br/>pyproject.toml:64"]
        COV["pytest-cov<br/>Coverage reporting<br/>pyproject.toml:76"]
        NBMAKE["nbmake<br/>Notebook testing<br/>pyproject.toml:70"]
    end
    
    subgraph "Documentation"
        SPHINX["sphinx<br/>Doc generation<br/>docs/conf.py"]
        RTD["ReadTheDocs<br/>Doc hosting<br/>readthedocs.io"]
    end
    
    subgraph "CI/CD"
        GHA["GitHub Actions<br/>.github/workflows/main.yml"]
    end
    
    UV --> PYTEST
    UV --> RUFF
    UV --> SPHINX
    
    PRECOMMIT --> RUFF
    
    PYTEST --> COV
    PYTEST --> NBMAKE
    
    GHA --> PRECOMMIT
    GHA --> PYTEST
    GHA --> SPHINX
    
    SPHINX --> RTD
```

This setup ensures fast dependency resolution, strict code quality checks, comprehensive test coverage including notebooks, automated documentation generation, and continuous integration workflows.

**Sources:** [pyproject.toml:63-77](), [.github/workflows/main.yml:23-34](), [.github/workflows/main.yml:66-70]()

---

## Development Workflow

The standard development workflow follows these stages:

```mermaid
graph LR
    A["Clone Repository<br/>git clone"] --> B["Create Branch<br/>git checkout -b"]
    B --> C["Make Changes<br/>Edit source files"]
    C --> D["Run pre-commit<br/>pre-commit run"]
    D --> E{"Quality<br/>Checks<br/>Pass?"}
    E -->|No| C
    E -->|Yes| F["Run Tests<br/>pytest ./tests"]
    F --> G{"Tests<br/>Pass?"}
    G -->|No| C
    G -->|Yes| H["Commit & Push<br/>git commit/push"]
    H --> I["Create PR<br/>GitHub Pull Request"]
    I --> J["CI/CD Pipeline<br/>GitHub Actions"]
    J --> K{"All Checks<br/>Pass?"}
    K -->|No| C
    K -->|Yes| L["Merge to main"]
```

### Pre-commit Quality Gates

PyPortfolioOpt enforces code quality through pre-commit hooks that run automatically before each commit. The hooks are configured in `.pre-commit-config.yaml` and execute **ruff** for linting and formatting.

The `ruff` configuration in `pyproject.toml` specifies:

| Configuration    | Value             | Purpose                             |
|------------------|-------------------|-----------------------------------|
| `line-length`    | 88                | Maximum line length (Black-compatible) |
| `target-version` | py311             | Target Python version for syntax  |
| `select`         | ["F", "I"]        | Enable pyflakes errors and import sorting |
| `quote-style`    | "double"          | Enforce double quotes             |
| `known-first-party` | ["pypfopt"]     | First-party package for import sorting |

This ensures consistent code style, error detection, and import organization before code is committed into the repository.

**Sources:** [pyproject.toml:96-120](), [.github/workflows/main.yml:32-51]()

---

## Quality Assurance Pipeline

PyPortfolioOpt implements multi-layered quality assurance through both local pre-commit hooks and comprehensive CI/CD checks:

```mermaid
graph TD
    subgraph "Local Development"
        CODE["Code Changes"]
        PRECOMMIT["pre-commit hooks<br/>ruff linting<br/>ruff formatting"]
        LOCAL_TEST["Local pytest run<br/>pytest ./tests"]
    end
    
    subgraph "GitHub Actions CI"
        TRIGGER["Push/PR Trigger<br/>main.yml:3-9"]
        
        QUALITY["code-quality job<br/>main.yml:16-51"]
        QUALITY_STEPS["• pre-commit on changed files<br/>• ruff linting<br/>• format validation"]
        
        NOSOFTDEPS["test-nosoftdeps job<br/>main.yml:53-92<br/>15 OS/Python combos"]
        
        ALLSOFTDEPS["test-full job<br/>main.yml:93-134<br/>15 OS/Python combos"]
        
        CODECOV["codecov job<br/>main.yml:136-180<br/>Coverage reporting"]
        
        NOTEBOOKS["run-notebook-examples<br/>main.yml:208-251<br/>Jupyter notebook tests"]
    end
    
    CODE --> PRECOMMIT
    PRECOMMIT --> LOCAL_TEST
    LOCAL_TEST --> TRIGGER
    
    TRIGGER --> QUALITY
    QUALITY --> QUALITY_STEPS
    
    QUALITY_STEPS --> NOSOFTDEPS
    QUALITY_STEPS --> CODECOV
    
    NOSOFTDEPS --> ALLSOFTDEPS
    
    QUALITY_STEPS --> NOTEBOOKS
```

This multi-layered pipeline integrates local checks with automated cloud CI workflows that cover:

- Code style and formatting enforcement
- Testing against multiple OS (Ubuntu, macOS, Windows)
- Testing against multiple Python versions (3.10 to 3.14)
- Testing with core and optional dependencies
- Code coverage reporting
- Execution of Jupyter notebook examples

### Test Execution Matrix

| Job               | Operating Systems         | Python Versions                  | Dependencies       | Purpose                       |
|-------------------|--------------------------|--------------------------------|--------------------|-------------------------------|
| `test-nosoftdeps` | ubuntu, macos, windows    | 3.10, 3.11, 3.12, 3.13, 3.14   | Core only          | Test without optional deps    |
| `test-full`       | ubuntu, macos, windows    | 3.10, 3.11, 3.12, 3.13, 3.14   | All extras         | Test full functionality       |
| `codecov`         | ubuntu                   | 3.12                           | Core + coverage tools | Generate coverage report      |
| `run-notebook-examples` | ubuntu             | 3.10-3.14                      | All + notebooks    | Test cookbook example notebooks |

This results in **30 test runs** plus notebook testing on 5 Python versions, ensuring comprehensive validation across environments.

**Sources:** [.github/workflows/main.yml:16-250](), [pyproject.toml:96-120]()

---

## Dependency Management

PyPortfolioOpt organizes dependencies into clearly separated groups defined in `pyproject.toml`:

### Core Dependencies

Core dependencies are minimal, stable, and necessary for basic functionality:

```toml
dependencies = [
    "cvxpy>=1.1.19",
    "numpy>=1.26.0,<3.0.0",
    "pandas>=1.0.0,<4.0.0",
    "scikit-base<0.14.0",
    "scikit-learn>=0.24.1",
    "scipy>=1.3.0",
]
```

### Optional Dependencies

These are grouped by functionality and use case, installed as extras:

| Group           | Dependencies                                 | Install Command                             | Purpose                           |
|-----------------|----------------------------------------------|---------------------------------------------|---------------------------------|
| `all_extras`    | matplotlib, plotly, ecos, cvxopt             | `pip install pyportfolioopt[all_extras]`   | Visualization & additional solvers |
| `dev`           | pytest, yfinance                              | `pip install pyportfolioopt[dev]`          | Development and testing tools   |
| `notebook_test` | nbmake, pytest-rerunfailures                  | `pip install pyportfolioopt[notebook_test]`| Testing Jupyter notebooks       |
| `cov`           | coverage, pytest-cov                          | `pip install pyportfolioopt[cov]`           | Coverage measurement tools      |

**Sources:** [pyproject.toml:33-78]()

---

## Project Metadata and Build System

The `pyproject.toml` file contains project metadata following PEP 621 standards and details the build backend as setuptools:

| Field             | Value                          | Purpose                     |
|-------------------|--------------------------------|-----------------------------|
| `name`            | "pyportfolioopt"               | PyPI package name            |
| `version`         | "1.6.0"                       | Current release version       |
| `requires-python` | ">=3.10,<3.15"                 | Supported Python versions     |
| `license`         | MIT (via LICENSE file)         | Licencing                    |
| `build-backend`   | setuptools.build_meta          | Build system backend          |
| `maintainers`     | Robert Andrew Martin           | Package maintainer            |

The project URLs provide references to resources and host locations:

```toml
[project.urls]
Documentation = "https://pyportfolioopt.readthedocs.io/en/latest/"
Download = "https://pypi.org/project/pyportfolioopt/#files"
Homepage = "https://pyportfolioopt.readthedocs.io/en/latest/"
Repository = "https://github.com/pyportfolio/pyportfolioopt"
```

**Sources:** [pyproject.toml:1-91]()

---

## Code Quality Standards

### Formatting and Linting

- **ruff** is used for both linting and formatting, configured for compatibility with **Black** defaults.
- Enforces max line length of 88 characters and uses double quotes for strings.
- Sorts imports with `isort`-compatible rules given `pypfopt` as the first-party package.
- Only specific rule sets are enabled (`F` for pyflakes and `I` for import sorting).
- Certain files are excluded from linting/formatting:
  - `tests/test_imports.py` (special import validation tests)
  - Jupyter notebooks in the `cookbook/` directory (these are tested separately)

### Type Checking

Although not enforced by CI currently, contributors are encouraged to add type hints to new code in adherence to PEP 484.

**Sources:** [pyproject.toml:96-120](), [README.md:406]()

---

## Testing Philosophy

PyPortfolioOpt follows rigorous testing principles, summarized in the README:

> "Everything that has been implemented should be tested."

The test suite targets near 100% code coverage and uses a realistic set of 20 stock tickers from various sectors and characteristics to verify robustness and correctness. The tickers emphasize:

- Reasonable liquidity
- Diversity in performance and volatility
- Varying lengths of data availability

The test tickers are:

```python
['GOOG', 'AAPL', 'FB', 'BABA', 'AMZN', 'GE', 'AMD', 'WMT', 'BAC', 'GM', 
 'T', 'UAA', 'SHLD', 'XOM', 'RRC', 'BBY', 'MA', 'PFE', 'JPM', 'SBUX']
```

This breadth ensures the testing suite covers edge cases and common real-world scenarios comprehensively.

**Sources:** [README.md:403-426]()

---

## Contribution Process

The contribution process encourages engagement, quality, and transparency through an iterative workflow:

```mermaid
graph TB
    START["Identify Issue<br/>or Feature"]
    
    DISCUSS["Discuss on GitHub Issues<br/>or Discord"]
    
    FORK["Fork Repository<br/>github.com/PyPortfolio/PyPortfolioOpt"]
    
    SETUP["Setup Dev Environment<br/>uv pip install -e '.[dev]'"]
    
    CODE["Implement Changes<br/>Follow code standards"]
    
    TEST["Write/Update Tests<br/>pytest ./tests"]
    
    DOCS["Update Documentation<br/>Docstrings + RST files"]
    
    PRECOMMIT["Run pre-commit<br/>pre-commit run --all-files"]
    
    PR["Create Pull Request<br/>Reference issue number"]
    
    REVIEW["Code Review<br/>Maintainer feedback"]
    
    CI["CI/CD Validation<br/>30+ test combinations"]
    
    MERGE["Merge to main<br/>Thank you!"]
    
    START --> DISCUSS
    DISCUSS --> FORK
    FORK --> SETUP
    SETUP --> CODE
    CODE --> TEST
    TEST --> DOCS
    DOCS --> PRECOMMIT
    PRECOMMIT --> PR
    PR --> REVIEW
    PR --> CI
    REVIEW --> CODE
    CI --> CODE
    REVIEW --> MERGE
    CI --> MERGE
```

Guidelines emphasize:

- Seeking early feedback by opening issues before coding
- Using Black formatting
- Writing unit tests using `pytest`
- Providing documentation consistent with PEP 257 and Sphinx syntax
- Reporting bugs with clear reproducible information

The project maintains a dedicated `CONTRIBUTING.md` file with more details.

**Sources:** [README.md:456-458](), [README.md:52](), [CONTRIBUTING.md:1-47](), [docs/Contributing.rst:1-83]()

---

## Docker Support

The project also offers Docker support for containerized development environments that ensure reproducibility and consistency, especially helpful for Windows users or team settings.

Required tools: `make`, `docker`, and `docker-compose`.

| Command      | Purpose                     |
|--------------|-----------------------------|
| `make build` | Build the Docker container   |
| `make test`  | Run the full test suite inside the container |

This allows developers to work in isolated, controlled environments with all dependencies correctly resolved.

**Sources:** [docs/index.rst:79-82]()

---

## Design Principles

PyPortfolioOpt adheres to key design principles that guide code development and project evolution:

1. **Modularity:** Components designed so they can be swapped out for proprietary or alternative implementations without affecting the whole.
2. **Usability over consistency:** Clear, self-explanatory APIs are preferred, even if some consistency is sacrificed.
3. **Practical applicability:** All features must function correctly with real asset price data.
4. **Comprehensive testing:** Every implemented feature is backed by rigorous testing.
5. **Documentation quality:** Inline documentation is good, but dedicated external documentation (docs, notebooks) is better.
6. **Automated formatting:** All code formatting is handled automatically via Black/ruff to avoid style debates.

This pragmatic approach helps maintain the library’s robustness, ease of contribution, and end-user friendliness.

**Sources:** [README.md:395-406](), [docs/index.rst:181-195]()

---

# Appendix: Linking Natural Language Concepts to Code Entities

### Development Tools and Their Configuration

```mermaid
graph LR
    UV["uv (astral-sh/setup-uv@v7)"] -->|Installs| PYPROJECT["pyproject.toml (dependencies, extras)"]
    UV --> PYTEST["pytest (testing)"]
    UV --> RUFF["ruff (linting/formatting)"]
    UV --> SPHINX["Sphinx (docs/conf.py)"]

    PRECOMMIT["pre-commit (.pre-commit-config.yaml)"] --> RUFF
    PYTEST --> COV["pytest-cov (coverage)"]
    PYTEST --> NBMAKE["nbmake (notebook testing)"]

    GHA["GitHub Actions (.github/workflows/main.yml)"] --> PRECOMMIT
    GHA --> PYTEST
    GHA --> SPHINX
    SPHINX --> RTD["ReadTheDocs Hosting"]
```

### Contribution Process Mapped to Code Entities and Files

```mermaid
graph LR
    ISSUE["GitHub Issues"] --> DISCUSS["Development Discussion"]
    DISCUSS --> FORK["Fork Repository"]
    FORK --> SETUP["Dev Environment Setup (pyproject.toml, uv)"]
    SETUP --> CODE["Code Implementation (src/pypfopt/*)"]
    CODE --> TEST["Write Tests (tests/*)"]
    TEST --> DOCS["Update Documentation (docstrings + docs/*.rst)"]
    DOCS --> PRECOMMIT["Run pre-commit (ruff, pre-commit-config.yaml)"]
    PRECOMMIT --> PR["Create Pull Request"]
    PR --> REVIEW["Code Review by Maintainer"]
    PR --> CI["CI run (.github/workflows/main.yml)"]
    CI --> MERGE["Merge to main branch"]
```

---

This high-level overview equips contributors and developers with the necessary context to effectively participate in PyPortfolioOpt’s development lifecycle, from environment setup to contribution and continuous integration.

# END OF PAGE 6

---

