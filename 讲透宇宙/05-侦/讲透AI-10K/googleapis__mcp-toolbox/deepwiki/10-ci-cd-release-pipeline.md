<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 10 CI/CD & Release Pipeline · fetched 2026-11-19 -->

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/continuous.release.cloudbuild.yaml](.ci/continuous.release.cloudbuild.yaml)
- [.ci/generate_release_table.sh](.ci/generate_release_table.sh)
- [.ci/npm_retry.cloudbuild.yaml](.ci/npm_retry.cloudbuild.yaml)
- [.ci/publish_pypi_to_ar.sh](.ci/publish_pypi_to_ar.sh)
- [.ci/pypi_retry.cloudbuild.yaml](.ci/pypi_retry.cloudbuild.yaml)
- [.ci/trigger_exit_gate.sh](.ci/trigger_exit_gate.sh)
- [.ci/versioned.release.cloudbuild.yaml](.ci/versioned.release.cloudbuild.yaml)
- [.github/release-please.yml](.github/release-please.yml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/sync-labels.yaml](.github/workflows/sync-labels.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/tests_fallback.yaml](.github/workflows/tests_fallback.yaml)
- [Dockerfile](Dockerfile)
- [npm/server-darwin-arm64/scripts/downloadBinary.js](npm/server-darwin-arm64/scripts/downloadBinary.js)
- [npm/server-darwin-x64/scripts/downloadBinary.js](npm/server-darwin-x64/scripts/downloadBinary.js)
- [npm/server-linux-x64/scripts/downloadBinary.js](npm/server-linux-x64/scripts/downloadBinary.js)
- [npm/server-win32-arm64/README.md](npm/server-win32-arm64/README.md)
- [npm/server-win32-arm64/scripts/downloadBinary.js](npm/server-win32-arm64/scripts/downloadBinary.js)
- [npm/server-win32-x64/scripts/downloadBinary.js](npm/server-win32-x64/scripts/downloadBinary.js)
- [npm/server/bin/run.js](npm/server/bin/run.js)
- [pypi/setup.py](pypi/setup.py)
- [pypi/tests/__init__.py](pypi/tests/__init__.py)
- [pypi/tests/test_main.py](pypi/tests/test_main.py)

</details>



The MCP Toolbox repository employs a comprehensive automated pipeline designed to streamline continuous integration (CI), continuous delivery (CD), and release management. This ensures all code changes are rigorously tested across multiple platforms, built efficiently with cross-compilation techniques, packaged as multi-architecture Docker containers and language-specific distributions, and safely published to registries including the MCP Registry.

This page provides a high-level overview of the key CI/CD components — GitHub Actions workflows, Cloud Build pipelines, cross-platform Docker and binary builds, npm and PyPI distribution, and MCP Registry publication. Detailed technical descriptions and configurations for each area are covered in their respective child pages.

---

## Pipeline Architecture Overview

The end-to-end lifecycle of a change begins as a pull request is submitted, runs through various automated quality checks, moves to main for semantic version release automation, and culminates in multi-platform binaries, container images, and published packages.

### Code to Artifact Lifecycle

```mermaid
graph TD
    PR["Pull Request"] --> LINT["lint.yaml (golangci-lint)"]
    PR --> TEST["tests.yaml (go test -race)"]

    MERGE["Merge to main"] --> RP["release-please-action"]
    RP -->|New Version Tag| CB["versioned.release.cloudbuild.yaml"]

    subgraph "Cloud Build Pipeline"
        ZIG["Zig CC Cross-Compilation"]
        BINARY["go build (ldflags -X commitSha, buildType)"]
        DOCKER["docker buildx (multi-arch)"]
        ZIG --> BINARY
    end

    CB --> DOCKER
    CB --> BINARY

    DOCKER --> AR["Google Artifact Registry (multi-arch Docker)"]
    BINARY --> GS["Google Cloud Storage (signed binaries)"]

    AR -->|Poll Manifest| PUB["publish-mcp.yml GitHub Actions"]
    PUB -->|mcp-publisher login github-oidc| REG["MCP Registry"]

    style PR stroke-dasharray: 5 5
```

This diagram shows the transition from GitHub Actions CI workflows testing pull requests, through the release automation triggered on main branch merges. The release uses Google Cloud Build pipelines to generate platform-specific Go binaries with Zig-assisted CGO cross-compilation and to produce multi-architecture Docker images using `docker buildx`. Binaries are stored signed in Google Cloud Storage (GCS). Released container images are stored in Artifact Registry.

An additional GitHub Actions workflow listens for new manifests in Artifact Registry and authorizes publication to the MCP Registry via `mcp-publisher` using GitHub OIDC authentication.

**Sources:**  
- [.github/workflows/tests.yaml:15-95]()  
- [.ci/versioned.release.cloudbuild.yaml:14-180]()  
- [.github/workflows/publish-mcp.yml:65-78]()  
  
---

## Continuous Integration (CI) Workflows

The repository employs GitHub Actions workflows to validate all changes early and across supported platforms.

- **Multi-Platform Testing:** The `tests.yaml` workflow runs unit and integration tests on a matrix with `ubuntu-latest`, `macos-latest`, and `windows-latest` runners. It runs tests with `-race` flags and coverage instrumentation, enforcing a minimum coverage threshold of 40% to maintain code quality [.github/workflows/tests.yaml:38-95]().

- **Static Analysis:** The `lint.yaml` workflow runs `go mod tidy` verification and `golangci-lint` to catch style and error-prone code issues before merge [.github/workflows/lint.yaml:48-58]().

- **Documentation and Link Checking:** Separate link checking workflows ensure documentation links remain valid and conformant.

- **Labels and Project Governance:** The `sync-labels.yaml` workflow synchronizes GitHub issue and PR labels based on centralized configuration [.github/workflows/sync-labels.yaml:15-39]().

These workflows run on pull requests and pushes to main, blocking merges on failures.

For an in-depth explanation of all CI workflows including fallback, nightly reports, conformance, and heuristics, see [Continuous Integration Workflows](#10.1).

**Sources:**  
- [.github/workflows/tests.yaml:15-95]()  
- [.github/workflows/lint.yaml:15-58]()  
- [.github/workflows/sync-labels.yaml:1-39]()  

---

## Release & Deployment (CD) Pipeline

Release automation revolves around `release-please` managing semantic version tags based on conventional commits. Upon tagging, Google Cloud Build pipelines orchestrate the following:

### Cross-Compilation & Binary Builds

- **Zig as CGO Compiler:** The pipeline installs Zig for CGO cross-compilation enabling multi-architecture builds on Linux workers targeting Linux amd64/arm64 and darwin arm64 (Apple Silicon) platforms [.ci/versioned.release.cloudbuild.yaml:75-140]().

- **Multi-Architecture Docker Releases:** Using Docker Buildx, the pipeline produces and pushes manifest-aware images for supported platforms (linux/amd64, linux/arm64) tagged with version and optionally `latest` [.ci/versioned.release.cloudbuild.yaml:48-70]().

- **Signed Binary Distribution:** Built binaries for platforms (Linux, macOS arm64/amd64, Windows amd64/arm64) are uploaded to GCS buckets, where they are signed and published for external use [.ci/generate_release_table.sh]().

### Language-Specific Package Releases

- **npm Packages:** Platform-specific Node.js binary packages under `@toolbox-sdk/server` are published to npmjs.org for easy installation.

- **PyPI Packages:** The Python `toolbox-server` package is built as wheels and published to PyPI.

Special retry pipelines `.ci/npm_retry.cloudbuild.yaml` and `.ci/pypi_retry.cloudbuild.yaml` exist to recover npm and PyPI publishes independently if failures occur after Go binaries are successfully uploaded [.ci/npm_retry.cloudbuild.yaml:10-60](), [.ci/pypi_retry.cloudbuild.yaml:20-76]().

### MCP Registry Publication

A dedicated GitHub Actions workflow `publish-mcp.yml` reacts to building artifacts in Artifact Registry and uses `mcp-publisher` with GitHub OIDC login to publish official MCP server images to the MCP Registry. This enables seamless MCP server deployment from official releases [.github/workflows/publish-mcp.yml:65-78]().

For full details, including multi-arch container builds, deployment targets, version tagging, and platform support, see [Release & Deployment Pipeline](#10.2).

**Sources:**  
- [.ci/versioned.release.cloudbuild.yaml:15-180]()  
- [.ci/npm_retry.cloudbuild.yaml:1-60]()  
- [.ci/pypi_retry.cloudbuild.yaml:1-76]()  
- [.github/release-please.yml:1-105]()  
- [.github/workflows/publish-mcp.yml:65-78]()  
- [.ci/generate_release_table.sh:1-94]()  

---

## Documentation Site (Hugo)

Documentation building and deployment is automated via Hugo static site generator with custom configurations:

- **Building:** Hugo builds the documentation with `hugo.toml` and `hugo.cloudflare.toml` to produce site assets and supports search indexing with `pagefind`.

- **Deployment:** The site is deployed to Cloudflare Pages using `peaceiris/actions-gh-pages` GitHub action which publishes to a dedicated deployment branch triggering Cloudflare.

- **Preview & Versioned Docs:** Pull request previews and versioned production documentation deployments are handled by separate GitHub workflows triggered by specific labels and release tags [.github/workflows/docs_preview_build_cf.yaml:31-80](), [.github/workflows/deploy_versioned_docs_to_cf.yaml:15-109]().

For detailed documentation deployment workflows, templates, and tooling, see [Documentation Site (Hugo)](#10.3).

**Sources:**  
- [.github/workflows/docs_preview_build_cf.yaml:30-80]()  
- [.github/workflows/deploy_versioned_docs_to_cf.yaml:15-109]()  

---

# Summary

The MCP Toolbox CI/CD and release pipeline integrates GitHub Actions workflows and Google Cloud Build pipelines to provide:

- Fast feedback loops on PRs via multi-platform testing and linting  
- Comprehensive multi-architecture build pipelines, leveraging Zig for CGO cross-compilation  
- Multi-platform signed binary distribution and Docker multi-arch images  
- npm and PyPI package publishing with retry pipelines  
- Automated MCP Registry publication via secure GitHub OIDC workflows  
- Robust document site building and deployment on Cloudflare Pages  
- Repository governance automation via label syncing  

This modular pipeline allows efficient iteration and trusted releases of the MCP Toolbox server, SDK packages, and tooling.

For technical deep-dives on each sub-component, please refer to:  

- [Continuous Integration Workflows](#10.1)  
- [Release & Deployment Pipeline](#10.2)  
- [Documentation Site (Hugo)](#10.3)  

---

**Sources:**  
- [.github/workflows/tests.yaml]()  
- [.github/workflows/lint.yaml]()  
- [.github/workflows/sync-labels.yaml]()  
- [.ci/versioned.release.cloudbuild.yaml]()  
- [.ci/continuous.release.cloudbuild.yaml]()  
- [.github/release-please.yml]()  
- [.ci/npm_retry.cloudbuild.yaml]()  
- [.ci/pypi_retry.cloudbuild.yaml]()  
- [.github/workflows/publish-mcp.yml]()  
- [.ci/generate_release_table.sh]()  
- [.github/workflows/docs_preview_build_cf.yaml]()  
- [.github/workflows/deploy_versioned_docs_to_cf.yaml]()  
- [Dockerfile]()

---

