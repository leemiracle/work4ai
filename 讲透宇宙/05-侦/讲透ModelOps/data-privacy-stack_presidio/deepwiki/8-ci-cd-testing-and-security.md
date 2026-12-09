<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 8 CI/CD, Testing, and Security · fetched 2026-11-28 -->

# CI/CD, Testing, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/label-external.yml](.github/workflows/label-external.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/presidio_V2.md](docs/presidio_V2.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh)
- [docs/samples/docker/index.md](docs/samples/docker/index.md)
- [docs/tutorial/01_deny_list.md](docs/tutorial/01_deny_list.md)
- [docs/tutorial/13_allow_list.md](docs/tutorial/13_allow_list.md)

</details>



This page provides a high-level overview of the automated quality assurance and security infrastructure for the Presidio project. The pipeline is designed to ensure that every change to the PII detection and anonymization engines meets strict accuracy, security, and compatibility standards across multiple Python versions and deployment environments.

---

## Automated Workflows

Presidio utilizes GitHub Actions to orchestrate its CI/CD processes. The pipeline is divided into continuous integration (triggered on PRs and pushes to `main`) and formal release workflows.

### Continuous Integration (CI)
The CI pipeline focuses on rapid feedback for developers. It executes linting using `ruff` [.github/workflows/ci.yml:21-40](), performs dependency reviews for security vulnerabilities in pull requests [.github/workflows/ci.yml:41-60](), and runs a comprehensive test matrix. This matrix ensures compatibility across Python versions 3.10 through 3.14 for all core packages: `presidio-analyzer`, `presidio-anonymizer`, `presidio-image-redactor`, `presidio-cli`, and `presidio-structured` [.github/workflows/ci.yml:61-91](). The CI environment uses `uv` for high-performance dependency management and caching [.github/workflows/ci.yml:113-130]().

### Release Process
The release workflow is a managed process that handles artifact distribution. It uses **Trusted Publishing** to securely upload wheels and source distributions to PyPI [.github/workflows/release.yml:70-115](). Simultaneously, it builds multi-platform Docker images (supporting `linux/amd64` and `linux/arm64`) for the main services, generating Software Bill of Materials (SBOM) and provenance attestations for every container [.github/workflows/release.yml:116-171]().

For details, see [CI/CD Workflows](#8.1).

---

## Testing Strategy

Presidio maintains a rigorous testing strategy to prevent regressions in PII detection accuracy and transformation logic. The project enforces a **90% code coverage threshold** [.github/workflows/ci.yml:93]().

### Test Levels
*   **Unit Tests**: Located within each package directory (e.g., `presidio-analyzer/tests`), focusing on individual recognizers and operators.
*   **Integration Tests**: Validate the interaction between components, such as the `AnalyzerEngine` communicating with the `RecognizerRegistry`.
*   **End-to-End (E2E) Tests**: Validates the entire stack, often running against live Docker containers to ensure REST API endpoints and multi-service flows work as expected.

### PII Accuracy Validation
Because Presidio deals with sensitive data, testing includes specialized validation for every recognizer. For example, the `presidio-image-redactor` tests include system-level dependencies like `tesseract-ocr` to validate OCR-based detection [.github/workflows/ci.yml:131-136]().

For details, see [Testing Strategy](#8.2).

---

## Security and Code Quality

Security is a primary pillar of the Presidio development lifecycle. The project integrates several automated scanning tools to detect vulnerabilities in code, dependencies, and infrastructure templates.

### Security Scanning Pipeline

**Security Scanning Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PythonSourceCode"]
        B["IaCTemplates"]
        C["PackageManifests"]
    end

    subgraph "CodeEntitySpace"
        D["CodeQLAdvanced"]
        E["CheckovIaC"]
        F["TrivyVulnerability"]
        G["DependencyReviewAction"]
    end

    subgraph "QualityGates"
        H["UploadSarifAction"]
        I["GitHubActionsPRChecks"]
    end

    A --> D
    B --> E
    C --> G
    A & B & C --> F
    D & E & F --> H
    H & G --> I
```
Sources: [.github/workflows/defender-for-devops.yml:47-60](), [.github/workflows/codeql-analysis.yml:67-101](), [.github/workflows/ci.yml:41-60]()

### Tooling Stack
*   **Microsoft Defender for DevOps (MSDO)**: Integrates `checkov` for Infrastructure-as-Code scanning and `trivy` for container/dependency vulnerability scanning [.github/workflows/defender-for-devops.yml:47-56]().
*   **CodeQL**: Performs semantic analysis to find potential security vulnerabilities like injection flaws or insecure data handling [.github/workflows/codeql-analysis.yml:98-101]().
*   **Dependabot**: Monitors dependencies for security updates with a cooldown to mitigate zero-day injection attacks.

For details, see [Security Scanning and Code Quality](#8.3).

---

## Workflow to Code Entity Mapping

The CI/CD system interacts directly with specific code entities to build and validate the project. The diagram below maps CI jobs to the underlying package structures they manage.

**CI Job to Package Mapping**
```mermaid
graph LR
    subgraph "GitHubActionsWorkflows"
        J1["ci.yml_TestMatrix"]
        J2["release.yml_PyPIPublish"]
        J3["release.yml_DockerBuild"]
    end

    subgraph "CodeEntitySpace"
        P1["presidio-analyzer"]
        P2["presidio-anonymizer"]
        P3["presidio-image-redactor"]
        P4["presidio-structured"]
        P5["presidio-cli"]
    end

    J1 --> P1
    J1 --> P2
    J1 --> P3
    J1 --> P4
    J1 --> P5

    J2 --> P1
    J2 --> P2
    J2 --> P3
    J2 --> P4

    J3 --> P1
    J3 --> P2
    J3 --> P3
```
Sources: [.github/workflows/ci.yml:71-91](), [.github/workflows/release.yml:78-89](), [.github/workflows/release.yml:127]()

---

## Additional Resources
*   **Release Management**: See how versions are extracted from `pyproject.toml` files during the build process [.github/workflows/release.yml:31-46]().
*   **PR Automation**: External contributors are automatically labeled to facilitate maintainer review [.github/workflows/label-external.yml:13-70]().
*   **Contributing and Code of Conduct**: Review contribution guidelines in `CONTRIBUTING.md` and code of conduct policies in `CODE_OF_CONDUCT.md`.

---

