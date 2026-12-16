<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/scripts/build_sdist_and_wheel.sh](.github/scripts/build_sdist_and_wheel.sh)
- [.github/workflows/release_pypi.yaml](.github/workflows/release_pypi.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_api_models.yml](.github/workflows/tests_api_models.yml)
- [docs/community/contribute.md](docs/community/contribute.md)
- [docs/community/feedback.md](docs/community/feedback.md)
- [docs/community/index.md](docs/community/index.md)

</details>



This document provides an overview of the development workflow for contributing to Outlines, including environment setup, code organization, testing procedures, and documentation practices. It serves as the entry point for developers who want to contribute to the project.

For detailed information on specific topics:
- Testing infrastructure and running tests locally: See [Testing Framework](#8.1)
- Documentation building and contribution guidelines: See [Documentation System](#8.2)
- Versioning and release procedures: See [Versioning and Releases](#8.3)

## Development Environment Setup

Outlines uses `uv` as its dependency manager and build tool. The project requires Python 3.10 or higher.

### Prerequisites

**Required Tools:**
- Python 3.10+
- `uv` package manager [docs/community/contribute.md:28-34]()
- Git
- Ollama (for local model testing) [.github/workflows/tests.yml:42-46]()

**Installation Steps:**

```bash
# Clone the repository
git clone git@github.com:dottxt-ai/outlines.git
cd outlines

# Install uv and sync dependencies
pip install uv
uv sync --no-group test-gpu --extra test

# Install pre-commit hooks
pre-commit install
```

The project uses optional dependency groups defined in `pyproject.toml`:
- `test`: Testing dependencies (pytest, coverage) [.github/workflows/tests.yml:51]()
- `test-gpu`: GPU-specific testing dependencies (excluded from standard CI) [docs/community/contribute.md:55-59]()
- Model-specific extras: `vllm`, `openai`, `anthropic`, etc. [docs/community/contribute.md:63-67]()

**Sources:** [docs/community/contribute.md:17-67](), [.github/workflows/tests.yml:47-51]()

## Project Structure

```mermaid
graph TB
    subgraph "Core Modules"
        outlines["outlines/"]
        models["outlines/models/"]
        types["outlines/types/"]
        generate["outlines/generate/"]
    end
    
    subgraph "Model Integrations"
        transformers["models/transformers.py"]
        openai["models/openai.py"]
        mistral["models/mistral.py"]
        anthropic["models/anthropic.py"]
        gemini["models/gemini.py"]
        llamacpp["models/llamacpp.py"]
    end
    
    subgraph "Testing Infrastructure"
        tests["tests/"]
        test_models["tests/models/"]
        workflows[".github/workflows/"]
    end
    
    subgraph "Documentation"
        docs["docs/"]
        mkdocs["mkdocs.yml"]
    end
    
    models --> transformers
    models --> openai
    models --> mistral
    models --> anthropic
    models --> gemini
    models --> llamacpp
    
    tests --> test_models
    
    workflows --> tests_yml[".github/workflows/tests.yml"]
    workflows --> api_tests_yml[".github/workflows/tests_api_models.yml"]
```

**Key Directories:**

| Directory | Purpose |
|-----------|---------|
| `outlines/models/` | Model integrations (OpenAI, Mistral, Transformers, etc.) |
| `outlines/generate/` | Generator implementations and logic |
| `tests/` | Test suite mirroring source structure |
| `docs/` | MkDocs documentation source files |
| `.github/workflows/` | CI/CD pipeline definitions |

**Sources:** [.github/workflows/tests.yml:72](), [docs/community/contribute.md:146-151]()

## Contribution Workflow

### CI/CD Pipeline

```mermaid
graph LR
    subgraph "Pull Request Triggers"
        PR["Pull Request to main"]
        Push["Push to main"]
    end
    
    subgraph "Style Check Job"
        PreCommit["pre-commit/action@v3.0.0"]
    end
    
    subgraph "Tests Job"
        Setup["Setup Python"]
        InstallOllama["Install Ollama & tinyllama"]
        RunTests["pytest -m 'not api_call'"]
    end
    
    subgraph "Coverage Job"
        CombineCoverage["coverage combine"]
        EnforceThreshold["Fail if <100%"]
    end
    
    PR --> PreCommit
    Push --> PreCommit
    PR --> Setup
    Push --> Setup
    
    Setup --> InstallOllama
    InstallOllama --> RunTests
    RunTests --> CombineCoverage
    CombineCoverage --> EnforceThreshold
```

The CI/CD pipeline defined in [.github/workflows/tests.yml]() runs on every pull request and push to `main`.

**1. Style Check (`style` job)**
- Runs `pre-commit` hooks to enforce code style [.github/workflows/tests.yml:10-18]()
- Includes linting and formatting checks.

**2. Tests (`tests` job)**
- Installs Ollama and pulls `tinyllama` model for local integration testing [.github/workflows/tests.yml:42-46]()
- Excludes API call tests (`-m 'not api_call'`) [.github/workflows/tests.yml:72]()
- Runs with coverage tracking in parallel mode [.github/workflows/tests.yml:72]()

**3. Coverage (`coverage` job)**
- Combines coverage data from different Python versions [.github/workflows/tests.yml:107]()
- **Enforces 100% coverage threshold**; the build fails if coverage is lower [.github/workflows/tests.yml:110]()

**Sources:** [.github/workflows/tests.yml:1-110]()

### API Model Testing

API model tests are separated into a distinct workflow ([.github/workflows/tests_api_models.yml]()) because they require secrets and incur costs.

- **Trigger:** Manual workflow dispatch [.github/workflows/tests_api_models.yml:4]()
- **Credentials:** Uses secrets for OpenAI, Anthropic, Gemini, and Dottxt [.github/workflows/tests_api_models.yml:11-14]()
- **Execution:** Runs tests marked with `api_call` [.github/workflows/tests_api_models.yml:73]()

**Sources:** [.github/workflows/tests_api_models.yml:1-76]()

## Code Quality Standards

### Pull Request Guidelines

Before submitting a PR, ensure:
- The PR title is descriptive enough to understand the change [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:5]()
- You have linked all relevant issues and discussions [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:8]()
- Branch is rebased on the latest `main` commit [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:9]()
- Docstrings follow the **NumPy style guide** [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:13]()
- `pre-commit` has been run locally [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:14]()

### Benchmarking

Outlines uses `asv` (Airspeed Velocity) for performance tracking.
- Run locally: `asv run --config benchmarks/asv.conf.json` [docs/community/contribute.md:112]()
- Benchmarks fail if performance degrades by more than 10% [docs/community/contribute.md:143]()

**Sources:** [docs/community/contribute.md:105-144](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-16]()

## Documentation System Overview

The documentation system uses **MkDocs** with the **Material** theme.

- **Dependencies:** Install via `pip install -r requirements-doc.txt` [docs/community/contribute.md:151]()
- **Local Preview:** Run `mkdocs serve` to view changes in real-time [docs/community/contribute.md:157]()
- **Versioning:** Managed via `mike` [docs/community/contribute.md:8.2]()

For detailed documentation contribution guidelines, see [Documentation System](#8.2).

**Sources:** [docs/community/contribute.md:146-162]()

## Release Process Overview

Releases are triggered by GitHub release creation.
- **Workflow:** [.github/workflows/release_pypi.yaml]()
- **Process:** Builds SDist and Wheel, verifies the version matches the release tag, and publishes to PyPI [.github/workflows/release_pypi.yaml:18-27]()
- **Script:** Uses `./.github/scripts/build_sdist_and_wheel.sh` for the build process [.github/workflows/release_pypi.yaml:19]()

For complete release procedures, see [Versioning and Releases](#8.3).

**Sources:** [.github/workflows/release_pypi.yaml:1-28](), [.github/scripts/build_sdist_and_wheel.sh:1-23]()

---

