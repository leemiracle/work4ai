<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 2 Installation and Setup · fetched 2026-11-28 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile.service](docker/Dockerfile.service)
- [docker/Dockerfile.service.dev](docker/Dockerfile.service.dev)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/legacy/utils/visualizations.py](src/evidently/legacy/utils/visualizations.py)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [ui/README.md](ui/README.md)
- [ui/package.json](ui/package.json)
- [ui/packages/evidently-ui-lib/package.json](ui/packages/evidently-ui-lib/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/pnpm-workspace.yaml](ui/pnpm-workspace.yaml)
- [ui/service/package.json](ui/service/package.json)
- [ui/standalone/package.json](ui/standalone/package.json)
- [ui/tsconfig.base.ui.json](ui/tsconfig.base.ui.json)

</details>



This document covers installation procedures, dependency management, and development environment setup for the Evidently framework. It includes basic installation methods, optional feature sets, development workflows, and build system configuration using `hatchling`.

For information about using the CLI after installation, see [Command Line Interface](#7). For details on setting up a local development environment, see [Development Environment](#2.1). For production and Docker deployment, see [Docker and Production Deployment](#2.2).

## Basic Installation

Evidently supports installation through multiple package managers with Python 3.10+ compatibility [pyproject.toml:14]().

### PyPI Installation

```bash
pip install evidently
```

### Conda Installation  

```bash
conda install -c conda-forge evidently
```

The base installation includes core functionality for reports, test suites, and basic metrics.

**Installation Options Diagram**

```mermaid
graph TD
    A["pip install evidently"] --> B["Base Package"]
    C["pip install evidently[llm]"] --> D["LLM Evaluation"]
    E["pip install evidently[dev]"] --> F["Development Tools"]
    G["pip install evidently[spark]"] --> H["Apache Spark Support"] 
    I["pip install evidently[fsspec]"] --> J["Cloud Storage"]
    
    B --> K["Core Dependencies"]
    K --> L["plotly>=5.10.0"]
    K --> M["pandas[parquet]>=1.3.5"]
    K --> N["scikit-learn>=1.1.1"]
    K --> O["litestar>=2.19.0"]
    
    D --> P["openai>=1.16.2"]
    D --> Q["transformers[torch]>=4.39.3"]
    D --> R["sentence-transformers>=2.7.0"]
    
    F --> S["pytest==7.4.4"]
    F --> T["mypy==1.1.1"]
    F --> U["ruff==0.3.7"]
    
    H --> V["pyspark>=3.4.0"]
    
    J --> W["s3fs>=2024.9.0"]
    J --> X["gcsfs>=2024.9.0"]
```

Sources: [pyproject.toml:30-57](), [pyproject.toml:59-110]()

## Installation Options and Extras

Evidently provides several optional feature sets through `project.optional-dependencies` [pyproject.toml:59]().

### Available Extras

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `llm` | LLM evaluation and text analysis | `openai`, `evaluate`, `transformers`, `sentence-transformers`, `litellm` |
| `dev` | Development and testing tools | `pytest`, `mypy`, `ruff`, `pre-commit`, `pip-audit` |
| `spark` | Apache Spark integration | `pyspark>=3.4.0` |
| `fsspec` | Cloud storage backends | `s3fs`, `gcsfs` |
| `sql` | SQL storage for the UI service | `sqlalchemy`, `psycopg2-binary`, `alembic` |

### Combined Installation

```bash
# Install multiple extras
pip install evidently[llm,dev,spark,fsspec,sql]

# Development with all features
pip install -e .[dev,spark,fsspec,llm]
```

### Core Dependencies

The base installation requires these essential packages:

- **Data Processing**: `pandas[parquet]>=1.3.5`, `numpy>=1.23.0`, `scipy>=1.10.0` [pyproject.toml:34-37]()
- **ML Libraries**: `scikit-learn>=1.1.1`, `statsmodels>=0.14.0`, `nltk>=3.6.7` [pyproject.toml:31-36]()
- **Visualization**: `plotly>=5.10.0` [pyproject.toml:31]()
- **Web Framework**: `litestar>=2.19.0`, `uvicorn[standard]>=0.22.0` [pyproject.toml:41-43]()
- **Utilities**: `pydantic>=1.10.16`, `typer>=0.3`, `rich>=13`, `dynaconf>=3.2.4` [pyproject.toml:40-48]()

Sources: [pyproject.toml:30-57](), [requirements.min.txt:1-30]()

## Development Setup

### Environment Preparation

Evidently requires Python 3.10 or higher [CONTRIBUTING.md:43-44]().

```bash
# Clone repository
git clone https://github.com/evidentlyai/evidently.git
cd evidently

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
```

### Development Installation

To use the local copy as an editable dependency:

```bash
pip install -e .[dev,llm]
```

For details on setting up the React-based UI workspace, see [Development Environment](#2.1).

### Development Workflow

The project uses `pre-commit` for automated checks and `ruff` for linting [CONTRIBUTING.md:89-104]().

```mermaid
graph LR
    A["Local Development"] --> B["pre-commit install"]
    B --> C["ruff check & format"]
    C --> D["mypy"]
    D --> E["pytest tests/"]
    
    F["GitHub Push"] --> G["GitHub Actions CI"]
    G --> H["changed_files job"]
    H --> I["linter job"]
    H --> J["test jobs"]
    
    I --> K["pre-commit run --all"]
    I --> L["mypy"]
    
    J --> M["test-minimal (min reqs)"]
    J --> N["Example Tests (notebooks)"]
```

Sources: [CONTRIBUTING.md:87-121](), [.github/workflows/main.yml:31-187]()

## Dependencies and Requirements

### Minimum Requirements

The project maintains exact version specifications for reproducible builds in `requirements.min.txt` [requirements.min.txt:1-36]().

### Version Constraints

Core dependencies use lower-bound constraints in `pyproject.toml` but exact versions in `requirements.min.txt` for CI/CD consistency:

- `pandas[parquet]>=1.3.5` [pyproject.toml:34]() vs `pandas[parquet]==1.3.5` [requirements.min.txt:5]()
- `plotly>=5.10.0,<6` [pyproject.toml:31]() vs `plotly==5.10.0` [requirements.min.txt:2]()

### Python Version Support

- **Minimum**: Python 3.10 [pyproject.toml:14]()
- **Tested**: Python 3.10, 3.11, 3.12, 3.13 [pyproject.toml:25-28]()
- **Platforms**: Ubuntu, Windows, macOS [.github/workflows/main.yml:151]()

Sources: [pyproject.toml:14-29](), [requirements.min.txt:1-36]()

## Build System and Package Structure

The build system transitioned to `hatchling` [pyproject.toml:1-3]().

**Build System Structure**

```mermaid
graph TD
    A["pyproject.toml"] --> B["hatchling.build"]
    A --> C["tool.hatch.version"]
    C --> D["src/evidently/_version.py"]
    
    E["package structure"] --> F["src/evidently/"]
    F --> G["nbextension/static/"]
    F --> H["legacy/ui/assets/"]
    F --> I["ui/service/assets/"]
    F --> J["ui/service/storage/sql/migrations/"]
    
    K["project.scripts"] --> L["evidently = evidently.cli:app"]
```

### Package Data and Assets

Hatch is configured to include static assets for various UI components in the wheel [pyproject.toml:121-125]():

- **Jupyter Extension**: `src/evidently/nbextension/static`
- **Legacy UI**: `src/evidently/legacy/ui/assets`
- **Current UI Service**: `src/evidently/ui/service/assets`
- **Database Migrations**: `src/evidently/ui/service/storage/sql/migrations`

Sources: [pyproject.toml:1-132](), [src/evidently/_version.py]()

## Verification and Testing

### Installation Verification

```python
import evidently
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset

print(f"Evidently version: {evidently.__version__}")
```

### Running Tests

```bash
# Run unit tests
pytest -v tests

# Run smoke tests (examples)
python example_test.py
```

For details on running the full CI suite, see [Development Environment](#2.1).

Sources: [CONTRIBUTING.md:115-133](), [.github/workflows/examples.yml:48-50]()

---

