<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 9 Testing, CI and Release · fetched 2026-11-19 -->

# Testing, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/measure-upgrade.yml](.github/workflows/measure-upgrade.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [.github/workflows/security-nightly.yml](.github/workflows/security-nightly.yml)
- [.github/workflows/verify-nightly.yml](.github/workflows/verify-nightly.yml)
- [.github/workflows/verify.yml](.github/workflows/verify.yml)
- [SECURITY.md](SECURITY.md)
- [deploy/images/README.md](deploy/images/README.md)
- [deploy/single-machine/setup.py](deploy/single-machine/setup.py)
- [docs-site/run-quivr/security.mdx](docs-site/run-quivr/security.mdx)
- [docs/agents/testing.md](docs/agents/testing.md)
- [internal/content/registry_test.go](internal/content/registry_test.go)
- [plugins/rss/README.md](plugins/rss/README.md)
- [plugins/rss/parity_test.go](plugins/rss/parity_test.go)
- [plugins/rss/rss.go](plugins/rss/rss.go)
- [plugins/rss/rss_test.go](plugins/rss/rss_test.go)
- [scripts/image_smoke.py](scripts/image_smoke.py)
- [scripts/release_images.py](scripts/release_images.py)
- [scripts/release_scan.py](scripts/release_scan.py)
- [scripts/test_release_images.py](scripts/test_release_images.py)
- [scripts/test_release_scan.py](scripts/test_release_scan.py)
- [scripts/test_single_machine.py](scripts/test_single_machine.py)
- [tests/acceptance/connectors_rss_test.go](tests/acceptance/connectors_rss_test.go)

</details>



## Purpose and Scope
This page provides a high-level overview of the verification strategy, continuous integration (CI) workflows, supply chain security, and release automation for the Quivr 2 engine. Quivr employs a robust verification architecture spanning unit tests, PostgreSQL storage adapters, acceptance test suites, nightly correctness proofs, and automated container image releases signed with Cosign and inventoried with Syft/Grype.

For comprehensive details on specific sub-topics, refer to the child pages:
- [Test Suites and Local Harness](#9.1) — covers `tests/acceptance`, `tests/fakes`, load scenarios, and `scripts/local.py`.
- [CI Workflows and Supply Chain Security](#9.2) — covers GitHub Actions (`verify.yml`, `release-images.yml`), `ci_select.py`, vulnerability scanning, and signing.
- [Versioning and Releases](#9.3) — covers Release Please configuration, `version.txt`, and rolling image aliases.
- [Search Quality Evaluation](#9.4) — covers `scripts/eval`, search trials, campaigns, and MLflow result tracking.

Sources:
- [.github/workflows/verify.yml:1-40]()
- [docs/agents/testing.md:1-42]()

---

## Verification and CI Architecture

Quivr's verification framework is designed to run fast feedback loops locally and comprehensive end-to-end matrix validations in GitHub Actions. The test runner infrastructure categorizes tests by boundary level—from pure unit rules up to live acceptance user journeys (`docs/agents/testing.md:28-38`).

Title: Verification and CI Pipeline Architecture
```mermaid
graph TD
    PR["PullRequestEvent"] --> PathsFilter["workflows/verify.yml paths-filter"]
    PathsFilter --> CiSelect["scripts/ci_select.py"]
    CiSelect --> MatrixJobs["check-group matrix"]
    MatrixJobs --> UnitTests["Go/Python Unit Tests"]
    MatrixJobs --> PostgresAdapters["make adapter-postgres"]
    MatrixJobs --> Acceptance["tests/acceptance local stack"]
    
    ReleaseEvent["ReleasePublishedEvent"] --> ReleaseWorkflow["workflows/release-images.yml"]
    ReleaseWorkflow --> ReleaseInv["scripts/release_images.py inventory"]
    ReleaseInv --> DockerBuild["docker/build-push-action"]
    DockerBuild --> SmokeTest["scripts/image_smoke.py"]
    SmokeTest --> SBOM["syft SPDX Generation"]
    SBOM --> GrypeScan["scripts/scan_image.sh grype"]
    GrypeScan --> CosignSign["scripts/sign_image.sh cosign"]
```
Sources:
- [.github/workflows/verify.yml:1-77]()
- [.github/workflows/release-images.yml:1-53]()
- [docs/agents/testing.md:28-38]()

---

## 9.1 Test Suites and Local Harness
The local verification harness coordinates multi-container test environments via `scripts/local.py` and supports targeted test execution through `make verify` [.github/workflows/verify-nightly.yml:33-33](). Tests are structured across multiple layers: pure unit checks, persistent PostgreSQL adapter storage tests, and acceptance suites (`tests/acceptance`) validating cross-component boundaries against a local stack.

For details on local test execution, `gotest.py` reporting, and acceptance harness rules, see [Test Suites and Local Harness](#9.1).

Sources:
- [.github/workflows/verify-nightly.yml:33-33]()
- [docs/agents/testing.md:28-43]()

---

## 9.2 CI Workflows and Supply Chain Security
Continuous integration is driven by GitHub Actions workflows including `verify.yml`, `verify-nightly.yml`, and `security-nightly.yml` [.github/workflows/verify.yml:1-13](), [.github/workflows/verify-nightly.yml:1-5](), [.github/workflows/security-nightly.yml:1-5](). When container images are published on release, `.github/workflows/release-images.yml` generates Syft Software Bills of Materials (SBOMs), scans containers using Grype (`scripts/scan_image.sh`), runs runtime smoke checks (`scripts/image_smoke.py`), and signs artifacts using Cosign (`scripts/sign_image.sh`) [.github/workflows/release-images.yml:100-150]().

For details on path filtering, `govulncheck`, SBOM generation, and cryptographic attestation, see [CI Workflows and Supply Chain Security](#9.2).

Sources:
- [.github/workflows/verify.yml:1-13]()
- [.github/workflows/release-images.yml:100-150]()
- [.github/workflows/security-nightly.yml:1-5]()

---

## 9.3 Versioning and Releases
Releases are managed via Release Please, tracking version manifests, `version.txt`, and conventional commit conventions [deploy/images/README.md:1-33](). First-party container images and runtime plugins are discovered dynamically (`scripts/release_images.py`), pushed to GitHub Container Registry (GHCR) with immutable digests, and tagged alongside rolling version aliases [deploy/images/README.md:34-57]().

Title: Container Release and Artifact Pipeline
```mermaid
graph TD
    ReleasePlease["Release-Please Manifest"] --> VersionFile["version.txt"]
    VersionFile --> ReleaseScript["scripts/release_images.py"]
    ReleaseScript --> ImageMatrix["Matrix of First-Party Images"]
    ImageMatrix --> GHCR["ghcr.io/the-vibe-company/*"]
    GHCR --> SyftSBOM["syft spdx json"]
    GHCR --> GrypeVerify["grype vulnerability rejection"]
    GHCR --> CosignSign["cosign/GitHub OIDC Attestation"]
    CosignSign --> ReleaseAssets["GitHub Release Assets & images.txt"]
```
Sources:
- [deploy/images/README.md:1-57]()
- [scripts/release_images.py:26-54]()

For details on version numbering, upgrade measurements, and compatibility docs, see [Versioning and Releases](#9.3).

Sources:
- [deploy/images/README.md:1-57]()
- [scripts/release_images.py:26-54]()

---

## 9.4 Search Quality Evaluation
Search relevance, latency, and cost trade-offs are evaluated using search trials and campaigns under `scripts/eval`. These evaluations utilize control and campaign stores, promotion gates, and MLflow result tracking to protect core search quality against regressions.

For details on search campaign setup, Modal runners, and bakeoff metrics, see [Search Quality Evaluation](#9.4).

Sources:
- [docs/agents/testing.md:36-37]()

---

