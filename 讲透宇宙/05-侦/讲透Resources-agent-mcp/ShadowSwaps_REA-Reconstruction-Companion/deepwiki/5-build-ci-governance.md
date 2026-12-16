<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 5 Build, CI & Governance · fetched 2026-11-16 -->

# Build, CI & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the build tooling, continuous integration pipelines, and governance frameworks that govern the lifecycle of `REA-Reconstruction-Companion`. The system relies on local dependency-free scripts, automated security analysis, and a strict owner-gated release model. 

For detailed information on specific subsystems, see the child pages:
- [Manifest Generation & Release Build](#5.1) — Details on `scripts/manifest.mjs` and `scripts/build_release.py`.
- [CI Workflows](#5.2) — Details on `test.yml` and `codeql.yml` workflows.
- [Contribution & Release Governance](#5.3) — Details on `CONTRIBUTING.md`, `CODEOWNERS`, and release gates.

---

## Tooling & Release Pipeline Overview

The repository utilizes minimal, dependency-free tooling residing in the `scripts/` directory to prepare distributions and verify codebase integrity [`CONTRIBUTING.md:9-16`]. Local verification requires Node.js 20 or newer and Python 3.10+ for building release archives [`CONTRIBUTING.md:9`, `CONTRIBUTING.md:46`].

```mermaid
graph TD
    sub51["Natural Language Space: Manifest & Release Build"]
    sub52["Code Entity Space: Build Scripts"]
    
    ManifestConcept["Manifest Generation"] --> ManifestScript["scripts/manifest.mjs"]
    ReleaseConcept["Release Packaging"] --> ReleaseScript["scripts/build_release.py"]
    
    sub51 --- sub52
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging Natural Language build concepts to code entities in `scripts/`.*

- **Manifest Generation**: The `scripts/manifest.mjs` utility computes cryptographic SHA-256 traversal hashes to update package manifests, ensuring integrity checks before any installation or deployment [`CONTRIBUTING.md:12`, `CONTRIBUTING.md:16`].
- **Release Packaging**: The `scripts/build_release.py` script packages the distribution into standardized archives alongside `.sha256` checksum files using only Python's standard library [`CONTRIBUTING.md:46`].

For detailed mechanics, see [Manifest Generation & Release Build](#5.1).

---

## Continuous Integration & Security Scanning

Automated validation runs on standard public runners to maintain build health and detect vulnerabilities without incurring financial charges or introducing external dependencies [`CONTRIBUTING.md:20-28`].

```mermaid
graph TD
    sub53["Natural Language Space: Continuous Integration"]
    sub54["Code Entity Space: Workflow Files"]
    
    TestConcept["Node Test Runner"] --> TestWorkflow[".github/workflows/test.yml"]
    SecurityConcept["Multi-language Security Scan"] --> CodeQLWorkflow[".github/workflows/codeql.yml"]
    
    sub53 --- sub54
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Bridging CI concepts to GitHub Actions workflows.*

- **Test Workflow**: The `node --test` pipeline executes unit and installation tests within isolated temporary directories to verify behavioral stability [`CONTRIBUTING.md:13`, `CONTRIBUTING.md:18`].
- **Security Scanning**: The CodeQL workflow performs automated analysis across JavaScript/TypeScript, Python, and workflow configurations on pull requests and pushes to `main`, utilizing GitHub's restricted token policy for fork submissions [`CONTRIBUTING.md:24-28`].

For detailed workflows and configuration properties, see [CI Workflows](#5.2).

---

## Contribution & Release Governance

Contributions are processed through public pull requests and reviewed under strict ownership controls defined in `CONTRIBUTING.md` and `CODEOWNERS` [`CONTRIBUTING.md:3-40`]. 

```mermaid
graph TD
    sub55["Natural Language Space: Governance & Approval"]
    sub56["Code Entity Space: Governance Controls"]
    
    ContribConcept["Local Checks & Contributions"] --> ContribDoc["CONTRIBUTING.md"]
    OwnershipConcept["Repository Path Ownership"] --> CodeOwnersFile["CODEOWNERS"]
    
    sub55 --- sub56
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: Governance policies mapped to repository files.*

- **Local Verification**: Contributors execute local checks (`node scripts/manifest.mjs` and `node --test`) prior to submission [`CONTRIBUTING.md:9-14`].
- **Owner-Gated Releases**: All repository paths are assigned to **@ShadowSwaps** via `CODEOWNERS` [`CONTRIBUTING.md:40`]. Automated tools, bots, and pull requests cannot self-approve or publish releases; explicit human review and owner approval are strictly required before tags or release artifacts are published [`CONTRIBUTING.md:36`].

For detailed contribution workflows and release criteria, see [Contribution & Release Governance](#5.3).

---
Sources:
- `CONTRIBUTING.md:1-51`

---

