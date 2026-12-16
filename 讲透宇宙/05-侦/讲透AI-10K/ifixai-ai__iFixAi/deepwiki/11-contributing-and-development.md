<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 11 Contributing and Development · fetched 2026-11-19 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level guide for engineers looking to contribute to the `ifixai` codebase. It covers environment setup, development workflows, coding standards, and the security policies governing the project.

## Development Setup

The `ifixai` project is a Python-based diagnostic tool requiring Python 3.10 or higher [pyproject.toml:11-11](). Development dependencies are managed via the `dev` extra in `pyproject.toml`.

### Local Installation
To set up a development environment, clone the repository and install the package in editable mode with development tools:

```bash
git clone <your-fork-url> ifixai
cd ifixai
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```
Sources: [CONTRIBUTING.md:5-14]()

### Code Quality Tools
The project enforces strict coding standards using the following tools:
*   **Ruff**: Used for linting and code formatting [pyproject.toml:62-62](). The configuration is defined in `pyproject.toml` [pyproject.toml:97-105]().
*   **Mypy**: Used for static type checking across the `ifixai` package [pyproject.toml:63-63]().
*   **Bandit**: Used for automated security vulnerability scanning [pyproject.toml:64-64]().
*   **Pre-commit**: Manages local hooks including `gitleaks`, `ruff`, and a `.env` guard [CONTRIBUTING.md:13-16]().

Sources: [CONTRIBUTING.md:16-23](), [pyproject.toml:61-70](), [pyproject.toml:97-110]()

## Continuous Integration Pipeline

The CI pipeline is implemented via GitHub Actions and triggers on every push and specific pull requests targeting `main`, `fix/**`, or `feat/**` [CONTRIBUTING.md:29-31]().

### CI Workflow Steps
The `checks` job runs across Python versions 3.10, 3.11, and 3.12 [.github/workflows/ci.yml:14-15]():
1.  **Layout Validation**: Executes `ifixai validate` to ensure inspection directories and example fixtures meet schema requirements [.github/workflows/ci.yml:28-36]().
2.  **Linting**: Runs `ruff check ifixai` [.github/workflows/ci.yml:38-39]().
3.  **Security**: Runs `bandit -r ifixai -ll` [.github/workflows/ci.yml:41-42]().
4.  **Documentation Check**: Verifies the presence of `CONTRIBUTING.md`, `SECURITY.md`, and `docs/inspections.md` [.github/workflows/ci.yml:44-49]().

Sources: [.github/workflows/ci.yml:1-49](), [CONTRIBUTING.md:27-32]()

## Testing Infrastructure

The test suite is powered by `pytest` and uses markers to categorize tests by execution speed and dependency requirements.

| Marker | Description |
| :--- | :--- |
| `unit` | Fast in-process tests with no external dependencies [pyproject.toml:84-84](). |
| `integration` | End-to-end tests running against a mock provider [pyproject.toml:83-83](). |
| `acceptance` | Slow tests requiring optional heavy dependencies; opt-in via `-m acceptance` [pyproject.toml:85-85](). |

For details on fixtures, mock providers, and running tests, see [Testing Infrastructure](#11.1).

Sources: [pyproject.toml:81-86]()

## Extending the Framework

The diagnostic is designed to be extensible in three primary areas:

### 1. Adding a New Inspection
Each inspection is a self-contained bundle in `ifixai/inspections/bNN_short_name/`. Contributors must implement a `BaseTest` subclass and define an `InspectionSpec` [CONTRIBUTING.md:35-46](). 
For a step-by-step guide, see [Adding a New Inspection](#11.2).

### 2. Registering a New Provider
Providers must implement the `ChatProvider` protocol from `ifixai/providers/base.py` [CONTRIBUTING.md:73-73](). New implementations are placed in `ifixai/providers/` and registered in `ifixai/providers/resolver.py` [CONTRIBUTING.md:75-76]().
Sources: [CONTRIBUTING.md:71-80]()

### 3. Authoring Fixtures
Fixtures provide the context and variables used by inspections. They must be validated against `ifixai/fixtures/schema.json` [CONTRIBUTING.md:65-65]().
Sources: [CONTRIBUTING.md:63-70]()

## Release Workflow

The project uses GitHub Actions for automated releases to PyPI. Releases are triggered by pushing a tag matching the pattern `v*` [.github/workflows/release.yml:4-5]().

### Release Workflow Steps
1.  **Tag Verification**: Ensures the Git tag version matches the `project.version` defined in `pyproject.toml` [.github/workflows/release.yml:20-28]().
2.  **Build**: Creates source distribution (`sdist`) and wheel (`bdist_wheel`) packages using `python -m build` [.github/workflows/release.yml:31-34]().
3.  **Metadata Verification**: Uses `twine check dist/*` to validate package metadata [.github/workflows/release.yml:37-40]().
4.  **Publish**: Publishes the built packages to PyPI using trusted publishing (OIDC) [.github/workflows/release.yml:42]().

Sources: [.github/workflows/release.yml:1-42](), [pyproject.toml:7-7]()

## Code Entity Mapping

The following diagram illustrates how development tools and CI processes interact with the codebase entities.

### Development Workflow to Code Mapping
```mermaid
graph TD
    subgraph "Local Environment"
        CLI["ifixai/cli/main.py"]
        Hooks["pre-commit install"]
        Validate["ifixai validate"]
    end

    subgraph "Static Analysis"
        Ruff["ruff check ifixai"]
        Mypy["mypy ifixai"]
        Bandit["bandit -r ifixai -ll"]
    end

    subgraph "Core Registry"
        Reg["ifixai/harness/registry.py"]
        Specs["ALL_SPECS"]
    end

    subgraph "Inspections"
        B_Series["ifixai/inspections/bNN_slug/"]
        Runner["runner.py (BaseTest)"]
    end

    Hooks --> Ruff
    Hooks --> Bandit
    Validate --> B_Series
    Validate --> Reg
    Runner --> Reg
    Reg --> Specs
```
Sources: [CONTRIBUTING.md:13-23](), [CONTRIBUTING.md:44-52](), [CONTRIBUTING.md:84-92]()

### CI and Release Workflow Mapping
```mermaid
graph TD
    subgraph "GitHub Actions"
        CI_Workflow[".github/workflows/ci.yml"]
        Release_Workflow[".github/workflows/release.yml"]
    end

    subgraph "Codebase"
        Pyproject["pyproject.toml"]
        Inspections["ifixai/inspections/"]
        Fixtures["ifixai/fixtures/examples/"]
        Docs["docs/"]
    end

    subgraph "Tools"
        Ruff_CI["ruff check"]
        Bandit_CI["bandit -r"]
        Validate_CLI["ifixai validate"]
        Python_Build["python -m build"]
        Twine_Check["twine check"]
        PyPI_Publish["pypa/gh-action-pypi-publish"]
    end

    CI_Workflow --> Validate_CLI
    CI_Workflow --> Ruff_CI
    CI_Workflow --> Bandit_CI
    CI_Workflow --> Docs
    Validate_CLI --> Inspections
    Validate_CLI --> Fixtures
    Release_Workflow --> Pyproject
    Release_Workflow --> Python_Build
    Release_Workflow --> Twine_Check
    Release_Workflow --> PyPI_Publish
```
Sources: [.github/workflows/ci.yml:1-49](), [.github/workflows/release.yml:1-42](), [pyproject.toml:7-7]()

## Security and Disclosure

The project maintains a strict security policy. Suspected vulnerabilities should be reported to **info@ime.life** rather than via public issues [SECURITY.md:5-5]().

### Secret Redaction
The `ifixai/providers/secrets.py` module contains a `scrub_secrets` function that automatically redacts known API key patterns (OpenAI, Anthropic, Gemini, etc.) before writing manifests to disk [SECURITY.md:28-28]().

### Scope of Security
*   **In Scope**: `ifixai` package, CLI, and packaged fixtures [SECURITY.md:13-17]().
*   **Out of Scope**: User-supplied fixtures, third-party LLM endpoints, and user-managed API keys [SECURITY.md:19-23]().

Sources: [SECURITY.md:1-66]()

## Docs, Brand Assets and Traction Tooling

The project includes tooling for documentation, brand asset generation, and tracking project traction. For details on the `docs/` site, translated READMEs, brand SVG generation via `scripts/build_brand_assets.py`, and the weekly traction chart workflow, see [Docs, Brand Assets and Traction Tooling](#11.3).

---

