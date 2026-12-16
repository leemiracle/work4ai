<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 13 CI/CD, Release Engineering, and Supply Chain Security · fetched 2026-11-16 -->

# CI/CD, Release Engineering, and Supply Chain Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pipelines/esrp-publish.yml](.github/pipelines/esrp-publish.yml)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/policy-validation.yml](.github/workflows/policy-validation.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sbom.yml](.github/workflows/sbom.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secret-scanning.yml](.github/workflows/secret-scanning.yml)
- [.github/workflows/supply-chain-check.yml](.github/workflows/supply-chain-check.yml)
- [.github/workflows/weekly-security-audit.yml](.github/workflows/weekly-security-audit.yml)
- [CHARTER.md](CHARTER.md)
- [agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py](agent-governance-python/agent-os/src/agent_os/cli/cmd_sign.py)
- [agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py](agent-governance-python/agent-os/src/agent_os/mcp_auth_enforcement.py)
- [scripts/check_dependency_scorecard.py](scripts/check_dependency_scorecard.py)
- [scripts/check_lockfile_integrity.py](scripts/check_lockfile_integrity.py)
- [scripts/extract_workflow_shell.py](scripts/extract_workflow_shell.py)
- [scripts/tests/test_check_dependency_scorecard.py](scripts/tests/test_check_dependency_scorecard.py)
- [scripts/tests/test_check_lockfile_integrity.py](scripts/tests/test_check_lockfile_integrity.py)
- [tests/ci/__init__.py](tests/ci/__init__.py)
- [tests/ci/fixtures/workflow.yml](tests/ci/fixtures/workflow.yml)
- [tests/ci/test_extract_workflow_shell.py](tests/ci/test_extract_workflow_shell.py)

</details>



The Agent Governance Toolkit employs a robust CI/CD infrastructure designed to ensure the integrity, security, and reliability of its multi-language monorepo. This infrastructure is split between **GitHub Actions** for continuous integration and AI-augmented developer workflows, and **Azure DevOps (ESRP)** for secure, Microsoft-compliant release publishing. The system integrates automated security scanning, SBOM generation, and specialized supply chain checks to maintain high governance standards across all packages.

## CI/CD Infrastructure Overview

The toolkit's automation strategy is divided into three primary domains:
1.  **Continuous Integration (GitHub):** Validates code quality, security, and cross-framework compatibility on every pull request [.github/workflows/ci.yml:1-124]().
2.  **Supply Chain Protection:** Implements rigorous dependency pinning gates, release-age cooling-off periods, and SBOM generation [.github/workflows/supply-chain-check.yml:1-167]().
3.  **Release Engineering (ESRP):** A hardened publishing pipeline that handles signing and distribution to PyPI, npm, and NuGet via Microsoft's Engineering Software Repository Platform [.github/pipelines/esrp-publish.yml:1-18]().

### System Component Mapping

The following table and diagram bridge the high-level CI/CD concepts to the specific workflow files and pipeline entities used in the codebase.

| Domain | GitHub Workflow / Pipeline | Primary Responsibility |
| :--- | :--- | :--- |
| **CI Core** | `ci.yml` | Path-based filtering, `ruff` linting, `pytest`, .NET/Rust/Go tests [.github/workflows/ci.yml:19-33]() |
| **Policy Guard** | `policy-validation.yml` | Validates YAML policy schema using `agent_os.policies.cli` [.github/workflows/policy-validation.yml:61-74]() |
| **Publishing** | `publish.yml` | Artifact building, Sigstore signing, and SLSA provenance [.github/workflows/publish.yml:145-160]() |
| **ESRP** | `esrp-publish.yml` | Official Microsoft release to PyPI, npm, and NuGet via `EsrpRelease` task [.github/pipelines/esrp-publish.yml:1-18]() |
| **Security Audit** | `weekly-security-audit.yml` | Scans for dependency confusion, weak crypto, and CI injection [.github/workflows/weekly-security-audit.yml:1-132]() |
| **Supply Chain** | `supply-chain-check.yml` | Trip-wire for co-modification and 7-day cooling-off checks [.github/workflows/supply-chain-check.yml:49-167]() |

### Workflow Entity Relationships

This diagram maps the CI/CD logical flow to the specific GitHub Action jobs and Azure DevOps stages defined in the repository.

```mermaid
graph TD
    subgraph "GitHub_Actions_ci_yml"
        ["changes_job"] -- "dorny/paths-filter" --> ["lint_job"]
        ["changes_job"] -- "dorny/paths-filter" --> ["test_job"]
        ["changes_job"] -- "dorny/paths-filter" --> ["test_dotnet_job"]
    end

    subgraph "GitHub_Actions_publish_yml"
        ["resolve-python-matrix"] --> ["build-python"]
        ["build-python"] -- "actions/attest-build-provenance" --> ["attest_job"]
    end

    subgraph "Azure_DevOps_esrp_publish_yml"
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["pypiPackages"]
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["npmPackages"]
        ["Unified_ESRP_Release"] -- "parameter:target" --> ["rustPackages"]
    end

    subgraph "Security_Pipeline"
        ["supply_chain_check_yml"] -- "scripts/check_release_age.py" --> ["cooling_off_gate"]
        ["anchore_sbom_action_sbom_yml"]
        ["dependency_review_action_dependency_review_yml"]
        ["github_codeql_action_codeql_yml"]
    end

    ["attest_job"] -.-> ["pypiPackages"]
    ["test_job"] -.-> ["resolve-python-matrix"]
```

Sources: [.github/workflows/ci.yml:19-33](), [.github/workflows/publish.yml:145-160](), [.github/pipelines/esrp-publish.yml:1-18](), [.github/workflows/codeql.yml:1-45](), [.github/workflows/supply-chain-check.yml:149-167]()

## Continuous Integration and AI-Augmented Workflows

The CI pipeline provides exhaustive coverage for the monorepo's primary Python packages, the .NET SDK, and multi-language targets (Rust, Go, TypeScript). The pipeline uses path-based filtering via `dorny/paths-filter` to optimize execution time by only running jobs relevant to the changed files [.github/workflows/ci.yml:35-93]().

*   **Standard CI:** Executes `ruff` for linting, `pytest` for Python packages, and `dotnet test` for the `Microsoft.AgentGovernance` SDK [.github/workflows/ci.yml:142-160]().
*   **Policy Validation:** Automatically validates YAML/YML policy files using the `agent_os.policies.cli` and runs dedicated CLI tests to ensure schema compliance [.github/workflows/policy-validation.yml:107-117]().
*   **Weekly Audits:** A specialized workflow runs every Monday to detect dependency confusion, weak cryptography, and workflow security regressions (e.g., MSRC-111178) [.github/workflows/weekly-security-audit.yml:1-132]().
*   **Documentation Deployment:** The MkDocs site is automatically rebuilt and deployed to GitHub Pages upon changes to the `docs/` directory or `mkdocs.yml` config [.github/workflows/docs.yml:1-75]().

For details, see [Continuous Integration and AI-Augmented Workflows](#13.1).

Sources: [.github/workflows/ci.yml](), [.github/workflows/policy-validation.yml](), [.github/workflows/weekly-security-audit.yml](), [.github/workflows/docs.yml]()

## Release Engineering and ESRP

The toolkit follows a "Build in GitHub, Publish in Azure DevOps" model to comply with Microsoft's secure publishing requirements. While GitHub Actions builds the artifacts and generates provenance, the actual distribution to public registries is handled by the **Engineering Software Repository Platform (ESRP)** [.github/pipelines/esrp-publish.yml:4-5]().

*   **Artifact Integrity:** Python packages are built using `python -m build` within GitHub Actions [.github/workflows/publish.yml:158-160]().
*   **Provenance:** Every release includes SLSA build provenance attestation via `actions/attest-build-provenance` to ensure the artifact was built in the expected environment [.github/workflows/publish.yml:153-155]().
*   **ESRP Publishing:** The Azure DevOps pipeline publishes to PyPI, npm, NuGet, Rust, and Go using the official Microsoft publishing path [.github/pipelines/esrp-publish.yml:25-36]().
*   **Container Publishing:** Container images for core components (e.g., `trust-engine`, `policy-server`, `governance-sidecar`) are built and attested for GHCR [.github/workflows/publish-containers.yml:41-73]().

For details, see [Release Publishing and ESRP](#13.2).

Sources: [.github/workflows/publish.yml](), [.github/pipelines/esrp-publish.yml](), [.github/workflows/publish-containers.yml]()

## Supply Chain Security

The toolkit implements a multi-layered defense-in-depth strategy for supply chain security, focusing on dependency integrity and vulnerability discovery.

*   **SBOM Generation:** On every release, Software Bill of Materials (SBOMs) are automatically generated in SPDX and CycloneDX formats via `anchore/sbom-action` [.github/workflows/sbom.yml:25-40]().
*   **Trip-Wire Gate:** A specialized job refuses to let a PR modify both supply-chain scanner code and dependency manifests simultaneously, preventing attackers from bypassing gates [.github/workflows/supply-chain-check.yml:49-80]().
*   **7-Day Cooling-Off:** New dependency versions must be at least 7 days old before they can be merged, mitigating "blast-radius" effects of compromised package releases [.github/workflows/supply-chain-check.yml:149-167]().
*   **CodeQL and Scorecard:** Automated CodeQL analysis for Python and JS/TS [.github/workflows/codeql.yml:31-45]() and OpenSSF Scorecard monitoring to verify the repository's security posture [.github/workflows/scorecard.yml:14-40]().
*   **Dependency Review:** A mandatory scan on PRs blocks dependencies with `moderate` or higher severity vulnerabilities and enforces a strict license allowlist [.github/workflows/dependency-review.yml:23-50]().

For details, see [Supply Chain Security: SBOM, CodeQL, and Fuzzing](#13.3).

Sources: [.github/workflows/sbom.yml](), [.github/workflows/supply-chain-check.yml](), [.github/workflows/codeql.yml](), [.github/workflows/scorecard.yml](), [.github/workflows/dependency-review.yml]()

---

