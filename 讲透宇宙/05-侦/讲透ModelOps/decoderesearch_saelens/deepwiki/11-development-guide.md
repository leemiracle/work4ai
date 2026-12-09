<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 11 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [docs/dashboard_screenshot.png](docs/dashboard_screenshot.png)
- [makefile](makefile)
- [tests/conftest.py](tests/conftest.py)
- [tests/saes/test_temporal_sae.py](tests/saes/test_temporal_sae.py)
- [tests/training/test_activations_store.py](tests/training/test_activations_store.py)
- [tests/training/test_config.py](tests/training/test_config.py)
- [tests/training/test_load_model.py](tests/training/test_load_model.py)
- [tutorials/mamba_train_example.py](tutorials/mamba_train_example.py)

</details>



This guide provides information for developers contributing to SAE Lens, including environment setup, development workflows, testing practices, CI/CD pipelines, and documentation systems. For end-user installation instructions, see [Installation](#2.1). For guidelines on contributing code changes, see [Contributing](#11.1).

## Overview

SAE Lens is developed using modern Python tooling with an emphasis on code quality, comprehensive testing, and automated CI/CD. The development workflow leverages Poetry for dependency management, Ruff for linting/formatting, Pyright for type checking, and pytest for testing.

**Sources:** [.github/workflows/build.yml:1-152](), [makefile:1-24]()

---

## Development Environment Setup

### Prerequisites

The project requires:
- Python 3.10 or higher
- [Poetry](https://python-poetry.org/) for dependency management
- Git for version control

### Local Setup

```bash
# Clone the repository
git clone https://github.com/decoderesearch/saelens.git
cd saelens

# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install --no-interaction

# Activate the virtual environment
poetry shell
```

Poetry creates a virtual environment in `.venv` within the project directory and installs all development dependencies defined in `pyproject.toml`.

**Sources:** [.github/workflows/build.yml:54-70]()

### Environment Variables

The following environment variables may be useful during development:

| Variable | Purpose | Default |
|----------|---------|---------|
| `HF_TOKEN` | HuggingFace authentication token | None |
| `SPARSIFY_DISABLE_TRITON` | Disable Triton kernels (useful in CI) | Not set |
| `TRACK_DISK_USAGE` | Enable per-test disk usage tracking | Not set |
| `CI` | Indicates CI environment | Not set |

**Sources:** [tests/conftest.py:18-19](), [.github/workflows/build.yml:92-93]()

---

## Code Quality Tools

### Development Commands

The `makefile` provides convenient commands for common development tasks:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make format` | Auto-format code and fix linting issues | `ruff format` + `ruff check --fix-only` |
| `make check-format` | Check formatting and linting without changes | `ruff check` + `ruff format --check` |
| `make check-type` | Run type checking | `pyright` |
| `make test` | Run test suite with coverage | `pytest` with coverage reporting |
| `make check-ci` | Run all checks (format, type, test) | Sequential execution of above |
| `make docstring-coverage` | Check documentation coverage | `docstr-coverage` |
| `make docs-serve` | Serve documentation locally | `mkdocs serve` |

**Sources:** [makefile:1-24]()

### Linting and Formatting

The project uses [Ruff](https://github.com/astral-sh/ruff) for both linting and code formatting. Ruff is configured in `pyproject.toml` and provides:

- Fast Python linting (replaces flake8, isort, etc.)
- Automatic code formatting (replaces black)
- Import sorting

```bash
# Format code
poetry run ruff format .

# Check for linting issues
poetry run ruff check .

# Auto-fix linting issues
poetry run ruff check --fix-only .
```

**Sources:** [.github/workflows/build.yml:81-84](), [makefile:1-7]()

### Type Checking

The project uses [Pyright](https://github.com/microsoft/pyright) for static type checking. Type checking ensures that function signatures, class definitions, and type hints are consistent throughout the codebase.

```bash
# Run type checking
poetry run pyright
```

Type errors will cause CI to fail, so all code should be type-checked before committing.

**Sources:** [.github/workflows/build.yml:85-86](), [makefile:9-10]()

---

## Testing Infrastructure

### Test Structure

Tests are organized in the `tests/` directory, mirroring the structure of the main `sae_lens/` package:

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── saes/                    # Tests for SAE architectures
│   ├── test_temporal_sae.py
│   └── ...
├── training/                # Tests for training infrastructure
│   ├── test_activations_store.py
│   ├── test_config.py
│   ├── test_load_model.py
│   └── ...
└── helpers.py               # Test utilities
```

**Sources:** [tests/training/test_activations_store.py:1-935](), [tests/training/test_config.py:1-116]()

### Running Tests

```bash
# Run all tests with coverage
make test

# Run tests with verbose output
poetry run pytest -v

# Run specific test file
poetry run pytest tests/training/test_activations_store.py

# Run specific test function
poetry run pytest tests/training/test_activations_store.py::test_activations_store_save

# Run tests matching a pattern
poetry run pytest -k "activations_store"
```

**Sources:** [makefile:12-13](), [.github/workflows/build.yml:87-93]()

### Test Fixtures and Reproducibility

The test suite uses pytest fixtures defined in `conftest.py` to ensure reproducibility and provide common test resources:

| Fixture | Purpose |
|---------|---------|
| `reproducibility` | Sets random seeds for deterministic test runs |
| `ts_model` | Cached TinyStories model for testing |
| `gpt2_res_jb_l4_sae` | Cached pretrained SAE for testing |
| `cleanup_tmp_path` | Cleans up temporary directories after each test |
| `set_grad_enabled` | Ensures gradients are enabled before tests |

```mermaid
graph TB
    subgraph "Test Execution Flow"
        Start["Test Start"]
        AutoFixtures["Autouse Fixtures<br/>reproducibility<br/>cleanup_tmp_path<br/>set_grad_enabled"]
        SpecificFixtures["Test-Specific Fixtures<br/>ts_model<br/>gpt2_res_jb_l4_sae"]
        TestRun["Test Execution"]
        Cleanup["Cleanup<br/>Remove temp files<br/>Track disk usage"]
        End["Test End"]
    end
    
    Start --> AutoFixtures
    AutoFixtures --> SpecificFixtures
    SpecificFixtures --> TestRun
    TestRun --> Cleanup
    Cleanup --> End
    
    style AutoFixtures fill:#f9f9f9
    style TestRun fill:#e8f5e9
    style Cleanup fill:#fff4e1
```

**Sources:** [tests/conftest.py:22-125]()

### Disk Space Management

Tests in CI are monitored for disk usage due to limited space in GitHub Actions runners. The `print_disk_space_after_test_in_CI` fixture tracks disk usage changes for each test:

```python
# Enabled via environment variable in CI
TRACK_DISK_USAGE=1 pytest
```

Tests that consume significant disk space (>5MB) will have their usage printed in CI logs.

**Sources:** [tests/conftest.py:81-116](), [.github/workflows/build.yml:71-111]()

### Parameterized Testing

The test suite makes extensive use of pytest parameterization to test multiple configurations efficiently:

```python
@pytest.mark.parametrize("context_size", [11, 12, 13])
def test_activations_store__get_batch_tokens__fills_the_context_separated_by_bos(
    ts_model: HookedTransformer, context_size: int
):
    # Test implementation
```

This pattern is used throughout the codebase to test different SAE architectures, model types, and configuration options.

**Sources:** [tests/training/test_activations_store.py:204-236]()

---

## CI/CD Pipeline

### Build Workflow

The main CI workflow (`.github/workflows/build.yml`) runs on every push to `main` and on pull requests:

```mermaid
graph TB
    subgraph "Build Job"
        Checkout["Checkout Code<br/>actions/checkout@v4"]
        SetupPython["Setup Python 3.10<br/>actions/setup-python@v5"]
        CacheRestore["Restore Caches<br/>HuggingFace<br/>Poetry<br/>venv"]
        InstallPoetry["Install Poetry<br/>snok/install-poetry@v1"]
        InstallDeps["Install Dependencies<br/>poetry install"]
        Lint["Linting<br/>ruff check"]
        Format["Format Check<br/>ruff format --check"]
        TypeCheck["Type Checking<br/>pyright"]
        Tests["Run Tests<br/>pytest with coverage"]
        UploadCoverage["Upload Coverage<br/>codecov"]
    end
    
    subgraph "Release Job"
        CheckRelease["Check if release needed<br/>semantic-release"]
        PublishPyPI["Publish to PyPI<br/>gh-action-pypi-publish"]
        PublishGH["Publish to GitHub Releases<br/>upload-to-gh-release"]
    end
    
    Checkout --> SetupPython
    SetupPython --> CacheRestore
    CacheRestore --> InstallPoetry
    InstallPoetry --> InstallDeps
    InstallDeps --> Lint
    Lint --> Format
    Format --> TypeCheck
    TypeCheck --> Tests
    Tests --> UploadCoverage
    
    UploadCoverage -.->|"On main branch<br/>No chore(release) commit"| CheckRelease
    CheckRelease --> PublishPyPI
    PublishPyPI --> PublishGH
    
    style Tests fill:#e8f5e9
    style PublishPyPI fill:#fff4e1
```

**Sources:** [.github/workflows/build.yml:1-152]()

### Caching Strategy

The CI pipeline implements aggressive caching to minimize build times and HuggingFace API requests:

| Cache | Key Components | Purpose |
|-------|---------------|---------|
| HuggingFace | `huggingface-{CACHE_VERSION}-{OS}-{python}-{pyproject.toml}` | Model and dataset downloads |
| Poetry | `poetry-{OS}-{python}-{CACHE_VERSION}` | Poetry installation |
| venv | `venv-{CACHE_VERSION}-{OS}-{python}-{pyproject.toml}` | Python dependencies |
| SAE Config | `sae-config-cache-{pretrained_saes.yaml}` | Pre-computed SAE configurations |

The `CACHE_VERSION` environment variable (currently 9) can be incremented to invalidate all caches.

**Sources:** [.github/workflows/build.yml:26-67](), [.github/workflows/deploy_docs.yml:42-56]()

### Python Version Matrix

While the codebase supports Python 3.10+, CI currently only tests Python 3.10 to avoid excessive API requests to HuggingFace:

```yaml
strategy:
  matrix:
    python-version: ["3.10"]  # Limited to reduce HF load
```

**Sources:** [.github/workflows/build.yml:22-24]()

### Semantic Release

The project uses [Python Semantic Release](https://python-semantic-release.readthedocs.io/) for automated versioning and releases. When commits are pushed to `main` (excluding `chore(release):` commits), the release job:

1. Analyzes commit messages following [Conventional Commits](https://www.conventionalcommits.org/)
2. Determines version bump (major, minor, patch)
3. Updates version in `pyproject.toml`
4. Creates a Git tag
5. Publishes to PyPI
6. Creates a GitHub release

**Sources:** [.github/workflows/build.yml:117-151]()

---

## Documentation System

### Documentation Architecture

SAE Lens uses [MkDocs](https://www.mkdocs.org/) with the [Material theme](https://squidfunk.github.io/mkdocs-material/) for documentation, and [mike](https://github.com/jimporter/mike) for version management:

```mermaid
graph LR
    subgraph "Documentation Sources"
        Markdown["Markdown Files<br/>docs/*.md"]
        Notebooks["Jupyter Notebooks<br/>tutorials/*.ipynb"]
        Docstrings["Code Docstrings<br/>sae_lens/**/*.py"]
    end
    
    subgraph "Build Process"
        MkDocs["MkDocs Build<br/>mkdocs.yml"]
        Mike["Mike Version<br/>gh-pages branch"]
    end
    
    subgraph "Deployment Targets"
        DevDocs["Development Docs<br/>main alias"]
        ReleaseDocs["Release Docs<br/>version tag"]
        LatestDocs["Latest Docs<br/>latest alias"]
    end
    
    Markdown --> MkDocs
    Notebooks --> MkDocs
    Docstrings --> MkDocs
    
    MkDocs --> Mike
    
    Mike --> DevDocs
    Mike --> ReleaseDocs
    Mike --> LatestDocs
    
    style MkDocs fill:#e8f5e9
    style Mike fill:#fff4e1
```

**Sources:** [.github/workflows/deploy_docs.yml:1-149]()

### Documentation Deployment Triggers

The documentation deployment workflow (`.github/workflows/deploy_docs.yml`) triggers on:

1. **Push to main**: Deploys development docs with `dev` and `main` aliases
2. **Release events**: Deploys versioned docs with the release tag
3. **Workflow run completion**: Deploys docs after successful build workflow
4. **Pull requests**: Builds docs to verify they compile (no deployment)

**Sources:** [.github/workflows/deploy_docs.yml:2-22]()

### Version Management

Mike manages multiple documentation versions on the `gh-pages` branch:

```bash
# Deploy development version
poetry run mike deploy --push dev main

# Deploy release version
poetry run mike deploy --push v1.2.3

# Set default version
poetry run mike set-default --push latest

# Update latest alias for stable releases
poetry run mike alias -u --push v1.2.3 latest
```

Stable releases (without `alpha`, `beta`, or `rc` identifiers) are aliased to `latest` and set as the default version.

**Sources:** [.github/workflows/deploy_docs.yml:112-142]()

### Local Documentation Server

During development, you can serve documentation locally:

```bash
# Serve docs with live reload
make docs-serve

# Or directly with mkdocs
poetry run mkdocs serve
```

This starts a local server at `http://127.0.0.1:8000/` with live reloading as you edit files.

**Sources:** [makefile:23-24]()

---

## Development Workflow Diagram

The following diagram shows the complete development workflow from local changes to production deployment:

```mermaid
graph TB
    subgraph "Local Development"
        LocalChange["Code Changes"]
        LocalFormat["make format<br/>Auto-format code"]
        LocalCheck["make check-ci<br/>Run all checks"]
        Commit["git commit<br/>Conventional commit"]
        Push["git push"]
    end
    
    subgraph "Pull Request"
        PRCreate["Create PR<br/>on GitHub"]
        PRChecks["CI Checks<br/>build workflow"]
        PRReview["Code Review"]
        PRMerge["Merge to main"]
    end
    
    subgraph "Main Branch CI"
        MainBuild["Build Job<br/>Tests + Linting"]
        MainDocs["Deploy Docs<br/>dev version"]
        SemanticRelease["Semantic Release<br/>Version bump"]
        PyPIPublish["Publish to PyPI"]
        GHRelease["GitHub Release"]
    end
    
    subgraph "Post-Release"
        ReleaseDocsCheck["Check Release Event"]
        ReleaseDocs["Deploy Versioned Docs"]
        UpdateLatest["Update latest alias"]
    end
    
    LocalChange --> LocalFormat
    LocalFormat --> LocalCheck
    LocalCheck --> Commit
    Commit --> Push
    
    Push --> PRCreate
    PRCreate --> PRChecks
    PRChecks --> PRReview
    PRReview --> PRMerge
    
    PRMerge --> MainBuild
    MainBuild --> MainDocs
    MainBuild --> SemanticRelease
    SemanticRelease -->|"If version bump"| PyPIPublish
    PyPIPublish --> GHRelease
    
    GHRelease --> ReleaseDocsCheck
    ReleaseDocsCheck --> ReleaseDocs
    ReleaseDocs -->|"If stable"| UpdateLatest
    
    style LocalCheck fill:#e8f5e9
    style PRChecks fill:#fff4e1
    style PyPIPublish fill:#ffe1e1
```

**Sources:** [.github/workflows/build.yml:1-152](), [.github/workflows/deploy_docs.yml:1-149](), [makefile:1-24]()

---

## Configuration Files

### Key Configuration Files

| File | Purpose |
|------|---------|
| `pyproject.toml` | Poetry dependencies, tool configurations |
| `mkdocs.yml` | Documentation site configuration |
| `.github/workflows/build.yml` | Main CI workflow |
| `.github/workflows/deploy_docs.yml` | Documentation deployment workflow |
| `makefile` | Development command shortcuts |
| `tests/conftest.py` | Pytest configuration and fixtures |

**Sources:** [.github/workflows/build.yml:1-152](), [.github/workflows/deploy_docs.yml:1-149](), [makefile:1-24](), [tests/conftest.py:1-125]()

### Poetry Configuration

The project uses Poetry's standard configuration in `pyproject.toml`, with virtual environments created in-project (`.venv/`) for easier caching in CI:

```bash
# Poetry is configured with:
virtualenvs-create: true
virtualenvs-in-project: true
installer-parallel: true
```

**Sources:** [.github/workflows/build.yml:56-59]()

---

## Best Practices

### Code Organization

1. **Mirror test structure**: Test files should mirror the structure of the code they test
2. **Use fixtures**: Leverage pytest fixtures for common test setup
3. **Parameterize tests**: Use `@pytest.mark.parametrize` for testing multiple scenarios
4. **Type hints**: All functions should have complete type hints
5. **Docstrings**: Public APIs should have comprehensive docstrings

**Sources:** [tests/training/test_activations_store.py:1-935](), [tests/training/test_config.py:1-116]()

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/) for semantic versioning:

```
feat: Add new SAE architecture
fix: Resolve activation caching issue
docs: Update training guide
test: Add tests for BatchTopK SAE
chore: Update dependencies
```

The commit type determines the version bump:
- `feat:` → Minor version bump
- `fix:` → Patch version bump
- Breaking changes (indicated by `!` or `BREAKING CHANGE:`) → Major version bump

**Sources:** [.github/workflows/build.yml:123-151]()

### CI Performance

To keep CI builds fast and avoid rate limiting:

1. Use caching for HuggingFace models/datasets
2. Skip expensive tests in CI when possible (`@pytest.mark.skipif`)
3. Clean up temporary files in tests
4. Avoid downloading large models unnecessarily

**Sources:** [tests/conftest.py:51-61](), [.github/workflows/build.yml:40-46]()

---

For more specific guidance on contributing code changes, see [Contributing](#11.1). For detailed information about the test suite, see [Testing](#11.2).

---

