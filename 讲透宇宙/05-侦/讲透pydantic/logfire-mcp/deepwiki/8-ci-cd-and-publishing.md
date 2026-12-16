<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 8 CI/CD and Publishing · fetched 2026-11-25 -->

# CI/CD and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the automated continuous integration, release, and publishing infrastructure for the logfire-mcp project. It covers the GitHub Actions workflows that enforce code quality, run tests across multiple Python versions, and publish packages to PyPI.

For information about local development and code quality tools, see [Code Quality and Linting](#6.3). For details on the dependency management system that underpins the build process, see [Dependency Management](#7).

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for all automation. Two primary workflows orchestrate the CI/CD pipeline: `main.yml` handles continuous integration on every push and pull request, while `publish.yml` handles the release and publishing process when a GitHub release is created.

**CI/CD Pipeline Flow**

```mermaid
flowchart TB
    subgraph "Triggers"
        PUSH["Push to main branch"]
        PR["Pull Request"]
        RELEASE["GitHub Release Created"]
    end
    
    subgraph "CI Workflow (.github/workflows/main.yml)"
        LINT["lint job<br/>Ubuntu Latest<br/>Python 3.12"]
        TEST["test job<br/>Matrix: 3.11, 3.12, 3.13"]
        CHECK["check job<br/>alls-green verification"]
    end
    
    subgraph "Lint Job Steps"
        L1["actions/checkout@v4"]
        L2["astral-sh/setup-uv@v6"]
        L3["uv sync"]
        L4["uvx pre-commit run"]
    end
    
    subgraph "Test Job Steps"
        T1["actions/checkout@v4"]
        T2["astral-sh/setup-uv@v6<br/>matrix python version"]
        T3["uv sync --frozen"]
        T4["uv run pytest"]
    end
    
    subgraph "Publish Workflow (.github/workflows/publish.yml)"
        BUILD["build job<br/>Build distribution"]
        PUBLISH["pypi-publish job<br/>Upload to PyPI"]
    end
    
    subgraph "Build Job Steps"
        B1["actions/checkout@v4"]
        B2["astral-sh/setup-uv@v6"]
        B3["uv build"]
        B4["Upload artifacts"]
    end
    
    subgraph "Publish Job Steps"
        P1["Download artifacts"]
        P2["astral-sh/setup-uv@v6"]
        P3["uv publish --trusted-publishing"]
    end
    
    PUSH --> LINT
    PR --> LINT
    PUSH --> TEST
    PR --> TEST
    
    LINT --> L1 --> L2 --> L3 --> L4
    TEST --> T1 --> T2 --> T3 --> T4
    
    LINT --> CHECK
    TEST --> CHECK
    
    RELEASE --> BUILD
    BUILD --> B1 --> B2 --> B3 --> B4
    BUILD --> PUBLISH
    PUBLISH --> P1 --> P2 --> P3
```

Sources: [.github/workflows/main.yml:1-61](), [.github/workflows/publish.yml:1-44]()

---

## Version Management

The project uses `uv-dynamic-versioning` to automatically generate version numbers from Git history. This eliminates manual version management and ensures that every build has a unique, PEP 440-compliant version identifier.

### Build System Configuration

The build system is configured in `pyproject.toml` with three key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `hatchling` | Build backend | Specified in `[build-system]` |
| `uv-dynamic-versioning` | Version generation | Configured in `[tool.uv-dynamic-versioning]` |
| Dynamic version field | Tells hatchling to use dynamic versioning | Set in `[project]` |

**Version Generation Configuration**

```mermaid
graph LR
    GIT["Git Repository<br/>Tags & Commits"]
    UDV["uv-dynamic-versioning"]
    HATCH["hatchling"]
    PKG["Built Package<br/>wheel & sdist"]
    
    GIT -->|"vcs = 'git'"| UDV
    UDV -->|"style = 'pep440'<br/>bump = true"| HATCH
    HATCH -->|"source = 'uv-dynamic-versioning'"| PKG
```

The versioning configuration in `pyproject.toml` specifies:
- `vcs = "git"`: Use Git as the version control system
- `style = "pep440"`: Generate PEP 440-compliant versions
- `bump = true`: Automatically increment the version

Sources: [pyproject.toml:1-11]()

### Version Format

The generated versions follow these patterns:

| Git State | Example Version | Description |
|-----------|----------------|-------------|
| Tagged commit | `1.2.3` | Clean release from a Git tag |
| Post-tag commit | `1.2.4.dev5+g1234567` | Development version after tag |
| Untagged commit | `0.0.0.dev8+g7654321` | Development version without tag |

Sources: [pyproject.toml:8-11]()

---

## Continuous Integration

The CI workflow is defined in `.github/workflows/main.yml` and runs on every push to the `main` branch and on all pull requests.

### Environment Configuration

The workflow sets global environment variables that control `uv` behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `COLUMNS` | `150` | Terminal width for output formatting |
| `UV_PYTHON` | `3.12` | Default Python version for lint job |
| `UV_FROZEN` | `1` | Enforce frozen dependency resolution |

Sources: [.github/workflows/main.yml:9-12]()

### Lint Job

The lint job runs on Ubuntu with Python 3.12 and executes all pre-commit hooks to enforce code quality standards.

**Lint Job Execution Flow**

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions Runner"
    participant UV as "uv Package Manager"
    participant CACHE as "Pre-commit Cache"
    participant HOOKS as "Pre-commit Hooks"
    
    GHA->>GHA: actions/checkout@v4
    GHA->>UV: astral-sh/setup-uv@v6<br/>enable-cache: true
    UV->>UV: uv sync<br/>Install dependencies
    
    GHA->>CACHE: actions/cache@v4<br/>key: pre-commit|3.12|hash
    
    GHA->>HOOKS: uvx pre-commit run<br/>--all-files --verbose
    Note over HOOKS: SKIP: no-commit-to-branch
    
    HOOKS->>HOOKS: ruff linting
    HOOKS->>HOOKS: ruff formatting
    HOOKS->>HOOKS: pyright type checking
    HOOKS->>HOOKS: Other hooks
    
    HOOKS-->>GHA: Exit code (0 = pass)
```

The lint job performs these steps:

1. **Checkout**: Clones the repository with `actions/checkout@v4`
2. **Setup uv**: Installs the `uv` package manager with caching enabled
3. **Sync dependencies**: Runs `uv sync` to install all dependencies from the lock file
4. **Cache pre-commit**: Caches pre-commit hook environments to speed up subsequent runs
5. **Run hooks**: Executes `uvx pre-commit run --color=always --all-files --verbose`

The `SKIP: no-commit-to-branch` environment variable excludes the branch protection hook, which only applies to local commits.

Sources: [.github/workflows/main.yml:15-33]()

### Test Job

The test job uses a matrix strategy to test against three Python versions: 3.11, 3.12, and 3.13.

**Test Matrix Strategy**

```mermaid
graph TB
    TEST["test job"]
    
    subgraph "Python 3.11"
        T11_1["actions/checkout@v4"]
        T11_2["setup-uv with 3.11"]
        T11_3["uv sync --frozen"]
        T11_4["uv run pytest"]
    end
    
    subgraph "Python 3.12"
        T12_1["actions/checkout@v4"]
        T12_2["setup-uv with 3.12"]
        T12_3["uv sync --frozen"]
        T12_4["uv run pytest"]
    end
    
    subgraph "Python 3.13"
        T13_1["actions/checkout@v4"]
        T13_2["setup-uv with 3.13"]
        T13_3["uv sync --frozen"]
        T13_4["uv run pytest"]
    end
    
    TEST --> T11_1 --> T11_2 --> T11_3 --> T11_4
    TEST --> T12_1 --> T12_2 --> T12_3 --> T12_4
    TEST --> T13_1 --> T13_2 --> T13_3 --> T13_4
```

Each matrix job performs these steps:

1. **Checkout**: Clones the repository
2. **Setup uv**: Installs `uv` with the specific Python version from the matrix
3. **Sync dependencies**: Runs `uv sync --frozen` to ensure exact dependency versions
4. **Run tests**: Executes `uv run pytest` to run the test suite

The `--frozen` flag ensures that the exact versions from `uv.lock` are used, preventing any unexpected dependency updates during CI.

Sources: [.github/workflows/main.yml:35-50]()

### Branch Protection Check

The `check` job ensures all required CI jobs pass before allowing merges. It uses the `alls-green` action to verify that both `lint` and `test` jobs succeeded.

**Branch Protection Flow**

```mermaid
graph LR
    LINT["lint job"]
    TEST["test job<br/>All matrix variants"]
    CHECK["check job<br/>re-actors/alls-green"]
    MERGE["Merge Allowed"]
    
    LINT -->|"needs: [lint, test]"| CHECK
    TEST -->|"needs: [lint, test]"| CHECK
    CHECK -->|"all green"| MERGE
    CHECK -.->|"any failure"| BLOCKED["Merge Blocked"]
```

The `check` job configuration:

- `if: always()`: Runs even if previous jobs fail, allowing it to report the overall status
- `needs: [lint, test]`: Waits for both lint and test jobs to complete
- Uses `re-actors/alls-green@release/v1` to verify all dependencies passed
- Provides a single status check for branch protection rules

Sources: [.github/workflows/main.yml:52-61]()

---

## Release and Publishing

The publishing workflow is defined in `.github/workflows/publish.yml` and triggers when a GitHub release is published. It builds distribution packages and publishes them to PyPI using trusted publishing.

### Build Job

The build job creates both wheel (`.whl`) and source distribution (`.tar.gz`) packages.

**Build Process**

```mermaid
sequenceDiagram
    participant GH as "GitHub Release"
    participant RUNNER as "Ubuntu Runner"
    participant UV as "uv build"
    participant UDV as "uv-dynamic-versioning"
    participant HATCH as "hatchling"
    participant ARTIFACTS as "GitHub Artifacts"
    
    GH->>RUNNER: Trigger on release: [published]
    RUNNER->>RUNNER: actions/checkout@v4
    RUNNER->>UV: astral-sh/setup-uv@v6
    
    RUNNER->>UV: uv build
    UV->>UDV: Get version from Git
    UDV->>UV: Return PEP 440 version
    UV->>HATCH: Build with version
    HATCH->>HATCH: Create wheel package
    HATCH->>HATCH: Create sdist package
    HATCH-->>UV: dist/logfire_mcp-*.whl<br/>dist/logfire-mcp-*.tar.gz
    
    UV->>ARTIFACTS: actions/upload-artifact@v4<br/>name: release-dists
```

The build job steps:

1. **Checkout**: Clones the repository at the release tag
2. **Setup uv**: Installs the `uv` package manager with caching enabled
3. **Build**: Runs `uv build` which:
   - Invokes `uv-dynamic-versioning` to generate version from Git tags
   - Uses `hatchling` to build both wheel and source distributions
   - Places artifacts in the `dist/` directory
4. **Upload artifacts**: Uploads the `dist/` directory contents as `release-dists` artifact

Sources: [.github/workflows/publish.yml:8-25]()

### PyPI Publishing Job

The PyPI publishing job uses OpenID Connect (OIDC) trusted publishing to securely authenticate with PyPI without requiring long-lived credentials.

**Trusted Publishing Flow**

```mermaid
graph TB
    BUILD["build job<br/>Creates artifacts"]
    DOWNLOAD["Download artifacts"]
    SETUP["Setup uv"]
    PUBLISH["uv publish<br/>--trusted-publishing always"]
    
    subgraph "GitHub OIDC"
        TOKEN["id-token: write<br/>permission"]
        OIDC["OIDC token generation"]
    end
    
    subgraph "PyPI"
        VERIFY["Verify OIDC token"]
        INDEX["Package Index"]
    end
    
    BUILD -->|"needs: [build]"| DOWNLOAD
    DOWNLOAD --> SETUP
    SETUP --> PUBLISH
    
    TOKEN --> OIDC
    OIDC -->|"OIDC token"| PUBLISH
    PUBLISH -->|"Authenticate"| VERIFY
    VERIFY -->|"Upload packages"| INDEX
```

The PyPI publishing job configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `environment` | `release` | GitHub environment for deployment protection |
| `needs` | `[build]` | Waits for build job to complete |
| `permissions.id-token` | `write` | Required for OIDC trusted publishing |

The job steps:

1. **Download artifacts**: Retrieves the `release-dists` artifact from the build job
2. **Setup uv**: Installs the `uv` package manager
3. **Publish**: Runs `uv publish --trusted-publishing always` which:
   - Obtains an OIDC token from GitHub
   - Authenticates with PyPI using the token
   - Uploads both wheel and source distribution packages

The `--trusted-publishing always` flag instructs `uv` to use OIDC authentication instead of requiring a PyPI token.

Sources: [.github/workflows/publish.yml:27-44]()

### Trusted Publishing Configuration

Trusted publishing is configured in the PyPI project settings (not in the repository). The configuration links:

- Repository: `pydantic/logfire-mcp`
- Workflow: `.github/workflows/publish.yml`
- Environment: `release`

This configuration ensures that only the official release workflow from the main repository can publish packages.

Sources: [.github/workflows/publish.yml:30-33]()

---

## Deployment Protection

The publishing process includes multiple layers of protection:

| Protection Layer | Implementation | Purpose |
|------------------|----------------|---------|
| Branch protection | `check` job in CI | Prevents merging broken code |
| Release gating | Manual GitHub release creation | Requires explicit release action |
| Environment protection | `environment: release` | Can add required reviewers |
| Trusted publishing | OIDC authentication | Prevents credential theft |
| Build separation | Separate build and publish jobs | Isolates build process |

**Complete CI/CD Protection Flow**

```mermaid
flowchart TD
    PR["Pull Request"]
    LINT["lint job"]
    TEST["test job<br/>3 Python versions"]
    CHECK["check job"]
    MERGE["Merge to main"]
    TAG["Create Git Tag"]
    RELEASE["Publish GitHub Release"]
    BUILD["build job<br/>Create packages"]
    REVIEW["Environment Review<br/>(optional)"]
    PUBLISH["pypi-publish job"]
    PYPI["PyPI Package Index"]
    
    PR --> LINT
    PR --> TEST
    LINT --> CHECK
    TEST --> CHECK
    CHECK -->|"All pass"| MERGE
    CHECK -.->|"Any fail"| BLOCKED["Merge Blocked"]
    
    MERGE --> TAG
    TAG --> RELEASE
    RELEASE --> BUILD
    BUILD --> REVIEW
    REVIEW --> PUBLISH
    PUBLISH --> PYPI
```

Sources: [.github/workflows/main.yml:52-61](), [.github/workflows/publish.yml:30]()

---

## Summary

The logfire-mcp CI/CD pipeline provides:

1. **Automated Quality Enforcement**: Every pull request is linted and tested across Python 3.11, 3.12, and 3.13
2. **Branch Protection**: The `check` job ensures all CI jobs pass before allowing merges
3. **Dynamic Versioning**: Git tags automatically generate PEP 440-compliant version numbers
4. **Secure Publishing**: OIDC trusted publishing eliminates the need for long-lived PyPI tokens
5. **Reproducible Builds**: The `UV_FROZEN=1` environment variable and `--frozen` flag ensure consistent dependency resolution

The workflows use modern tools (`uv`, trusted publishing) and best practices (matrix testing, artifact uploads, OIDC) to provide a robust and maintainable release process.

Sources: [.github/workflows/main.yml:1-61](), [.github/workflows/publish.yml:1-44](), [pyproject.toml:1-11]()

---

