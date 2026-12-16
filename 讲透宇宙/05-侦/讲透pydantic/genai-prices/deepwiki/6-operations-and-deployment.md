<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 6 Operations and Deployment · fetched 2026-11-25 -->

# Operations and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [RELEASE.md](RELEASE.md)
- [package.json](package.json)

</details>



This document covers the CI/CD pipeline, automated testing framework, and release processes for the `genai-prices` project. It explains how the system ensures code quality, manages multi-language testing, and automates package distribution to PyPI and npm registries.

For information about the development workflow and build system, see [Build System and Testing](#5.2). For details about continuous integration implementation, see [Continuous Integration](#6.1). For release workflow specifics, see [Release Management](#6.2).

## CI/CD Pipeline Overview

The `genai-prices` project implements a comprehensive GitHub Actions-based CI/CD pipeline that handles testing, quality assurance, and automated publishing across multiple programming languages and package ecosystems.

### Pipeline Architecture

```mermaid
flowchart TD
    A["Push/PR Trigger"] --> B["pre-commit Job"]
    A --> C["test-python Job"]
    A --> D["test-js Job"]
    
    C --> E["coverage Job"]
    
    B --> F["check Job"]
    C --> F
    E --> F
    D --> F
    
    F --> G{"Tag Push?"}
    G -->|Yes| H["release-pypi Job"]
    G -->|Yes| I["release-npm Job"]
    G -->|No| J["End"]
    
    H --> K["PyPI Distribution"]
    I --> L["npm Distribution"]
```

The pipeline is triggered by three events as defined in [.github/workflows/ci.yml:2-8]():
- Push to `main` branch
- Push of any tag
- Pull request creation

**Sources:** [.github/workflows/ci.yml:2-8]()

### Environment Configuration

The CI environment uses specific configurations to ensure reproducibility:

| Variable | Value | Purpose |
|----------|-------|---------|
| `COLUMNS` | `150` | Terminal width for consistent output formatting |
| `UV_PYTHON` | `3.13` | Default Python version for uv operations |
| `UV_FROZEN` | `1` | Prevents dependency resolution changes |

**Sources:** [.github/workflows/ci.yml:10-13]()

## Automated Testing Framework

### Multi-Language Testing Matrix

The system implements parallel testing across multiple environments and languages:

```mermaid
graph TB
    subgraph "Python Testing Matrix"
        P1["Python 3.9<br/>test-python Job"]
        P2["Python 3.10<br/>test-python Job"]
        P3["Python 3.11<br/>test-python Job"] 
        P4["Python 3.12<br/>test-python Job"]
        P5["Python 3.13<br/>test-python Job"]
    end
    
    subgraph "JavaScript Testing"
        JS["Node.js 22.x<br/>test-js Job"]
    end
    
    subgraph "Quality Checks"
        QC["pre-commit Job<br/>Format, Lint, Type Check"]
    end
    
    subgraph "Coverage Analysis"
        COV["coverage Job<br/>Combine & Report"]
    end
    
    P1 --> COV
    P2 --> COV
    P3 --> COV
    P4 --> COV
    P5 --> COV
    
    P1 --> CHECK["check Job"]
    P2 --> CHECK
    P3 --> CHECK
    P4 --> CHECK
    P5 --> CHECK
    JS --> CHECK
    QC --> CHECK
    COV --> CHECK
```

**Sources:** [.github/workflows/ci.yml:15-107]()

### Python Testing Configuration

The `test-python` job [.github/workflows/ci.yml:34-61]() uses a matrix strategy with `fail-fast: false` to ensure all Python versions are tested even if one fails. Key aspects:

- **Dependency Management**: Uses `uv sync --frozen --all-packages --all-extras` to install exact dependency versions [.github/workflows/ci.yml:48]().
- **Test Execution**: Runs `make test` which coordinates the Python test suite [.github/workflows/ci.yml:49]().
- **Lowest Resolution**: Verifies compatibility with the oldest supported dependencies using `uv sync --resolution lowest-direct` [.github/workflows/ci.yml:60-61]().
- **Coverage Collection**: Stores coverage files with Python version-specific naming using `COVERAGE_FILE: coverage/.coverage.py${{ matrix.python-version }}` [.github/workflows/ci.yml:51]().

### JavaScript Testing Process  

The `test-js` job [.github/workflows/ci.yml:90-103]() handles TypeScript/JavaScript validation:

- **Node Version**: Fixed to Node.js 22.x for consistency [.github/workflows/ci.yml:97]().
- **Dependency Management**: Uses `npm install` and cache based on `npm` [.github/workflows/ci.yml:98-100]().
- **Test Commands**: Executes `npm run ci` which runs the build and test pipeline defined in the root [package.json:16]().

### Pre-commit Quality Gates

The `pre-commit` job [.github/workflows/ci.yml:16-32]() enforces code quality standards:

- **Multi-language Setup**: Installs both Python (via uv) and Node.js environments [.github/workflows/ci.yml:20-25]().
- **Cache Optimization**: Uses pre-commit cache keyed by Python version and config hash [.github/workflows/ci.yml:26-29]().
- **Quality Tools**: Runs formatting, linting, and type checking across all files via `uvx pre-commit run` [.github/workflows/ci.yml:30]().

**Sources:** [.github/workflows/ci.yml:16-103](), [package.json:16]()

## Coverage Reporting System

### Coverage Aggregation Workflow

```mermaid
flowchart TD
    A["test-python Jobs<br/>(5 Python versions)"] --> B["Upload Artifacts<br/>coverage-$version"]
    B --> C["coverage Job<br/>Download All Artifacts"]
    C --> D["coverage combine<br/>Merge .coverage files"]
    D --> E["coverage html<br/>Generate Report"]
    D --> F["coverage report<br/>Enforce 95% Threshold"]
    E --> G["Store HTML Report<br/>coverage-html artifact"]
    F --> H{"Coverage >= 95%?"}
    H -->|No| I["Fail Build"]
    H -->|Yes| J["Continue Pipeline"]
```

The coverage system [.github/workflows/ci.yml:63-88]() implements several sophisticated features:

- **Multi-version Aggregation**: Downloads coverage artifacts from all Python test matrix jobs [.github/workflows/ci.yml:71-75]().
- **Deep Git History**: Uses `fetch-depth: 0` for potential diff-cover analysis capabilities [.github/workflows/ci.yml:70]().
- **Contextual Reporting**: Generates HTML reports with `--show-contexts` for detailed analysis [.github/workflows/ci.yml:81]().
- **Strict Enforcement**: Requires 95% coverage threshold with `coverage report --fail-under 95` [.github/workflows/ci.yml:88]().

**Sources:** [.github/workflows/ci.yml:52-88]()

## Release Management Process

### Automated Release Pipeline

The release process activates when tags are pushed, triggering parallel publication to both package registries:

```mermaid
graph LR
    A["Tag Push<br/>refs/tags/**"] --> B["check Job Success"]
    B --> C["release-pypi Job"]
    B --> D["release-npm Job"]
    
    subgraph "PyPI Release Flow"
        C --> C1["check-python-version Action<br/>packages/python/pyproject.toml"]
        C1 --> C2["uv build --package genai-prices"]
        C2 --> C3["uv publish --trusted-publishing"]
        C3 --> C4["PyPI Distribution"]
    end
    
    subgraph "npm Release Flow" 
        D --> D1["check-python-version Action<br/>packages/js/package.json"]
        D1 --> D2["npm install"]
        D2 --> D3["npm publish --workspace=packages/js"]
        D3 --> D4["npm Registry"]
    end
    
    C --> E["Environment: release-pypi<br/>OIDC Token Required"]
    D --> F["Environment: release-npm<br/>OIDC Token Required"]
```

### Release Job Configuration

Both release jobs use identical security and environment patterns:

**PyPI Release** [.github/workflows/ci.yml:115-141]():
- **Environment Protection**: Uses `release-pypi` environment with URL tracking [.github/workflows/ci.yml:119-121]().
- **OIDC Authentication**: Requires `id-token: write` permission for trusted publishing [.github/workflows/ci.yml:123]().
- **Version Validation**: Uses `samuelcolvin/check-python-version@v5` on `packages/python/pyproject.toml` [.github/workflows/ci.yml:133-136]().
- **Build Process**: Executes `uv build --package genai-prices` [.github/workflows/ci.yml:138]().

**npm Release** [.github/workflows/ci.yml:142-168]():
- **Environment Protection**: Uses `release-npm` environment [.github/workflows/ci.yml:146-148]().
- **Version Pattern Matching**: Custom regex pattern for `packages/js/package.json` [.github/workflows/ci.yml:159-163]().
- **Workspace Publishing**: Uses `npm publish --workspace=packages/js` for monorepo publishing [.github/workflows/ci.yml:167]().

### Manual Release Workflow

The [RELEASE.md:1-8]() file documents the manual release process:

1. **Version Update**: Run `./uprev.sh <new-version>` script [.RELEASE.md:5]().
2. **Code Integration**: Commit changes and merge with `main` branch [.RELEASE.md:6]().
3. **Release Creation**: Create a GitHub release and generate a changelog [.RELEASE.md:7]().

**Sources:** [.github/workflows/ci.yml:115-168](), [RELEASE.md:1-8]()

## Quality Gates and Branch Protection

### Comprehensive Check System

The `check` job [.github/workflows/ci.yml:105-114]() implements the "alls-green" pattern for branch protection:

- **Conditional Execution**: Always runs regardless of upstream job failures using `if: always()` [.github/workflows/ci.yml:106]().
- **Dependency Aggregation**: Requires successful completion of `[pre-commit, test-python, coverage, test-js]` [.github/workflows/ci.yml:107]().
- **Status Evaluation**: Uses `re-actors/alls-green@release/v1` to evaluate overall pipeline status [.github/workflows/ci.yml:111-113]().
- **Release Gating**: Both release jobs depend on `check` job success [.github/workflows/ci.yml:116, 143]().

**Sources:** [.github/workflows/ci.yml:105-143]()

## Package Distribution Infrastructure

### Monorepo Workspace Configuration

The project uses npm workspaces [package.json:7-9]() to coordinate multi-language package management:

```mermaid
graph TB
    ROOT["genai-prices-root<br/>package.json"] --> JS["packages/js<br/>JavaScript Package Workspace"]
    
    ROOT --> SCRIPTS["Root Scripts<br/>format, lint, typecheck, build, test, ci"]
    
    SCRIPTS --> JS_SCRIPTS["JavaScript Scripts<br/>npm run build/test"]
    
    subgraph "Distribution Targets"
        PYPI["PyPI<br/>genai-prices"]
        NPM["npm Registry<br/>@pydantic/genai-prices"]
    end
    
    JS_SCRIPTS --> NPM
```

### Trusted Publishing Security

Both package registries use OpenID Connect (OIDC) trusted publishing:

- **PyPI Configuration**: Uses `uv publish --trusted-publishing always` [.github/workflows/ci.yml:140]().
- **npm Configuration**: Leverages GitHub's OIDC token for authentication via `id-token: write` [.github/workflows/ci.yml:149-150]().
- **Environment Protection**: Uses GitHub environments for additional security controls [.github/workflows/ci.yml:119, 146]().

This eliminates the need for long-lived API tokens and provides audit trails for all releases.

**Sources:** [.github/workflows/ci.yml:115-168](), [package.json:7-17]()

---

