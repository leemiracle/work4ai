<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 8 CI/CD, Deployment, Testing & Security · fetched 2026-11-19 -->

# CI/CD, Deployment, Testing & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/requirements/security-scan-tools-overrides.txt](.github/requirements/security-scan-tools-overrides.txt)
- [.github/requirements/security-scan-tools.txt](.github/requirements/security-scan-tools.txt)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [osv-scanner.toml](osv-scanner.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-ci.txt](requirements-ci.txt)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the continuous integration and delivery automation, containerization and deployment strategies, test infrastructure, security scanning mechanisms, and dependency management embedded in the Semantica codebase. As a parent page, it summarizes the key components and links to dedicated child pages for deep technical details.

---

### Purpose and Scope

The CI/CD, deployment, testing, and security subsystems ensure the continuous correctness, security posture, and deployability of Semantica across its Python backend core (`semantica/`), React/TypeScript frontend (`explorer/`), and infrastructure layers. 

For detailed deep-dives, consult the child pages:
- [CI/CD Workflows & Release Pipeline](#8.1) — GitHub Actions workflows, security scanning, pinned requirements, and PyPI release with OIDC.
- [Deployment & Containerization](#8.2) — Dockerfile, docker-compose, and deployment targets (Kubernetes, Cloud Run, Azure Bicep, Fly.io, etc.).
- [Testing Infrastructure & Patterns](#8.3) — Test suite organization, smoke/regression tests, notebook simulations, and `docs_check.py`.
- [Benchmarks & Worked Examples](#8.4) — Performance runners, datasets, and worked examples in `examples/`.

Sources: [.github/workflows/ci.yml:1-150](), [.github/workflows/release.yml:1-96]()

---

### Automation Architecture Overview

Semantica utilizes GitHub Actions to automate continuous integration, documentation deployment, security scanning, benchmarking, and package releases. The automation suite coordinates tasks across both the Python backend core in `semantica/` and the React/TypeScript frontend workspace in `explorer/`, packaging assets into unified versioned releases.

#### Pipeline Flow: Source to Distributable Artifact

```mermaid
graph TD
    subgraph "SourceSpace"
        PythonSource["semantica/ Python Source"]
        ReactSource["explorer/ React TS Source"]
    end

    subgraph "CIPipeline"
        NPM_Build["explorer npm ci and npm run build Vite"]
        StaticAssets["semantica/static/ Build Artifacts"]
        PythonBuild["python -m build Wheel Creation"]
        WheelCheck["Wheel Content Verification"]
    end

    ReactSource --> NPM_Build
    NPM_Build --> StaticAssets
    PythonSource --> PythonBuild
    StaticAssets --> PythonBuild
    PythonBuild --> WheelCheck
```

The React frontend is compiled using Vite via npm commands (`explorer/package.json`), outputting static files directly into `semantica/static/`. These frontend assets are packaged inside the Python wheel during `python -m build`, after which verification checks confirm the inclusion of `index.html` and assets.

Sources: [.github/workflows/ci.yml:83-99](), [.github/workflows/release.yml:34-65](), [explorer/package.json:6-10]()

---

### CI/CD Workflows & Release Pipeline

The automation workflows handle specific lifecycle phases across the repository:
- **CI Workflows (`ci.yml`)**: Executes on pushes and pull requests to `main` (excluding documentation paths), validating Python dependencies, running frontend tests via Playwright, and building the wheel [.github/workflows/ci.yml:1-150]().
- **Documentation (`docs.yml`)**: Validates docs integrity using `docs_check.py` and deploys static exports via Mintlify to GitHub Pages [.github/workflows/docs.yml:1-68]().
- **Release Pipeline (`release.yml`)**: Triggered by version tags (`v*`), builds the package, validates asset inclusion, publishes to PyPI using Sigstore-attested OIDC credentials, and creates GitHub releases with SLSA provenance [.github/workflows/release.yml:1-96]().
- **Action Pin Verification (`verify-action-pins.yml`)**: Ensures all external GitHub Actions are pinned to immutable commit SHAs.
- **Dependency Management**: Automated updates and vulnerability checks are configured via `.github/dependabot.yml:1-182]().

For complete workflow definitions, requirements pinning rules, and release mechanics, see [CI/CD Workflows & Release Pipeline](#8.1).

Sources: [.github/workflows/ci.yml:1-150](), [.github/workflows/docs.yml:1-68](), [.github/workflows/release.yml:1-96](), [.github/dependabot.yml:1-181]()

---

### Deployment & Containerization

Semantica provides robust multi-stage containerization and cloud-native deployment configurations:
- **Dockerfile & .dockerignore**: Uses a multi-stage build starting from Python slim images (`python:3.13-slim`), copying frontend build outputs, installing pinned hash-verified requirements, and executing non-root runtime commands as user `semantica` [Dockerfile:26-130]().
- **Deployment Targets**: Integrates with Kubernetes Helm charts, GCP Cloud Run, Azure Bicep, Fly.io, Railway, and Render.
- **Container Scanning**: Automated Trivy scans inspect image layers for vulnerabilities and report findings in SARIF format [.github/workflows/container-scan.yml:1-75]().

For deployment templates, compose files, and cloud configurations, see [Deployment & Containerization](#8.2).

Sources: [Dockerfile:1-130](), [.github/workflows/container-scan.yml:1-75]()

---

### Testing Infrastructure & Patterns

Testing spans multiple integration levels to maintain correctness and prevent regressions:
- **Test Organization**: Mirrors the `semantica/` package structure under `tests/` covering unit tests, integration tests, smoke suites, and security checks.
- **Frontend & Core Verification**: Employs Playwright for React workspace verification [.github/workflows/ci.yml:86-96]() and tests core-only package installation limits [.github/workflows/ci.yml:116-123]().
- **Benchmarking & Docs Check**: Runs performance evaluations via `.github/workflows/benchmark.yml:1-77]()` and validates link and page consistency with `docs_check.py`.

For test harness details, patterns, and runner instructions, see [Testing Infrastructure & Patterns](#8.3).

Sources: [.github/workflows/ci.yml:86-123](), [.github/workflows/benchmark.yml:1-77]()

---

### Security Scanning & Compliance

Security enforcement relies on automated static analysis and dependency audits across pipelines:

```mermaid
graph LR
    subgraph "ScanEngines"
        PIPAUDIT["pip-audit Package Vulnerability Scan"]
        BANDIT["Bandit Python Security Linter"]
        SEMGREP["Semgrep Security Rule-based Scan"]
        CODEQL["CodeQL Semantic Analysis"]
        CHECKOV["Checkov IaC Scan"]
        MSDO_TOOLS["Microsoft Security DevOps ESLint, TemplateAnalyzer, Terrascan"]
        TRIVY["Trivy Container Image Scan"]
    end

    subgraph "Enforcement"
        FAIL_VULN_PIPAUDIT["Fail on found vulnerabilities"]
        FAIL_HIGH_BANDIT["Fail on Bandit HIGH severity"]
        UPLOAD_SARIF_SEMGREP["Upload Semgrep SARIF"]
        UPLOAD_SARIF_CODEQL["Upload CodeQL SARIF"]
        UPLOAD_SARIF_CHECKOV["Upload Checkov SARIF"]
        UPLOAD_SARIF_MSDO["Upload MSDO SARIF"]
        UPLOAD_SARIF_TRIVY["Upload Trivy SARIF"]
    end

    PIPAUDIT --> FAIL_VULN_PIPAUDIT
    BANDIT --> FAIL_HIGH_BANDIT
    SEMGREP --> UPLOAD_SARIF_SEMGREP
    CODEQL --> UPLOAD_SARIF_CODEQL
    CHECKOV --> UPLOAD_SARIF_CHECKOV
    MSDO_TOOLS --> UPLOAD_SARIF_MSDO
    TRIVY --> UPLOAD_SARIF_TRIVY
```

| Tool | Purpose | Enforcement | Workflow |
|-------|---------|-------------|----------|
| **pip-audit** | Audits installed Python packages for known vulnerabilities in pinned dependencies. | CI fails if vulnerabilities found. | `security-scan.yml` [.github/workflows/security-scan.yml:117-149]() |
| **Bandit** | Scans Python code for security issues. | CI fails on any HIGH severity issues. | `security-scan.yml` |
| **Semgrep** | Runs security-focused static analysis with custom rules. | Uploads detailed SARIF results, comments on PRs. | `security-scan.yml` |
| **CodeQL** | Performs semantic code analysis to find complex issues. | Scheduled weekly and on PRs, uploads SARIF. | `codeql.yml` [.github/workflows/codeql.yml:1-83]() |
| **Checkov** | Scans infrastructure-as-code frameworks for misconfigurations. | Runs with soft-fail but uploads SARIF for visibility. | `defender-for-devops.yml` [.github/workflows/defender-for-devops.yml:70-106]() |
| **Microsoft Security DevOps (MSDO)** | Runs ESLint, TemplateAnalyzer, Terrascan for static and IaC checks. | Uploads SARIF; integrated with GitHub Security tab. | `defender-for-devops.yml` [.github/workflows/defender-for-devops.yml:1-65]() |
| **Trivy** | Container vulnerability scanner on built Docker images. | Reports critical and high severity issues, uploads SARIF. | `container-scan.yml` [.github/workflows/container-scan.yml:53-68]() |

Sources: [.github/workflows/security-scan.yml:117-149](), [.github/workflows/codeql.yml:1-83](), [.github/workflows/defender-for-devops.yml:1-106](), [.github/workflows/container-scan.yml:53-68]()

---

### Bridging Natural Language & Code Entity Spaces in CI/CD

The automation pipeline connects natural language documentation, frontend UI components, and Python backend entities within a unified release process. The following diagram illustrates key system components in the workflow spanning from documentation and frontend assets ("Natural Language Space") through their packaging and testing in Python artifacts ("Code Entity Space").

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Docs["Markdown Docs docs/ and markdown files"]
        ReactSource["explorer React TS code"]
    end

    subgraph "CodeEntitySpace"
        PythonCore["semantica Python modules"]
        StaticAssets["semantica/static embedded frontend"]
        PythonWheel["Built Python Wheel whl"]
        PyPI["PyPI Release / GitHub Release"]
    end

    Docs --> DocsChecker["docs_check.py validation"]
    ReactSource --> NPMBuild["npm ci and build Vite"]
    NPMBuild --> StaticAssets
    PythonCore --> PythonWheel
    StaticAssets --> PythonWheel
    PythonWheel --> PyPI

    DocsChecker -. ensures doc correctness .-> PyPI
```

Sources: [.github/workflows/ci.yml:83-99](), [.github/workflows/release.yml:25-65]()

Another view focuses on security tools mapped to the components they scan and enforce on, bridging repository layers to security gates.

```mermaid
graph LR
    subgraph "RepositoryLayers"
        PythonCore["semantica Python code"]
        PipDeps["Pinned Python dependencies"]
        Containers["Docker container images Dockerfile"]
        IaC["Infrastructure as Code Helm Kubernetes Bicep"]
    end

    subgraph "SecurityTools"
        PipAudit["pip-audit"]
        Bandit["Bandit"]
        CodeQL["CodeQL"]
        Semgrep["Semgrep"]
        Checkov["Checkov"]
        MSDO["MSDO eslint TemplateAnalyzer Terrascan"]
        Trivy["Trivy"]
    end

    PipDeps --> PipAudit
    PythonCore --> Bandit
    PythonCore --> Semgrep
    PythonCore --> CodeQL
    IaC --> Checkov
    IaC --> MSDO
    Containers --> Trivy
```

Sources: [.github/workflows/security-scan.yml:117-149](), [.github/workflows/codeql.yml:1-83](), [.github/workflows/defender-for-devops.yml:40-106](), [.github/workflows/container-scan.yml:53-68]()

---

For detailed exploration of each sub-area, see the child pages:
- [CI/CD Workflows & Release Pipeline](#8.1)
- [Deployment & Containerization](#8.2)
- [Testing Infrastructure & Patterns](#8.3)
- [Benchmarks & Worked Examples](#8.4)

---

