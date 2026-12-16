<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 10 Build, CI/CD and Deployment · fetched 2026-11-13 -->

# Build, CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [.github/workflows/docker-base.yaml](.github/workflows/docker-base.yaml)
- [.github/workflows/dogfood.yaml](.github/workflows/dogfood.yaml)
- [.github/workflows/eval-coder-agents.yaml](.github/workflows/eval-coder-agents.yaml)
- [.github/workflows/nightly-gauntlet.yaml](.github/workflows/nightly-gauntlet.yaml)
- [.github/workflows/pr-auto-assign.yaml](.github/workflows/pr-auto-assign.yaml)
- [.github/workflows/pr-cleanup.yaml](.github/workflows/pr-cleanup.yaml)
- [.github/workflows/pr-deploy.yaml](.github/workflows/pr-deploy.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/security.yaml](.github/workflows/security.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/weekly-docs.yaml](.github/workflows/weekly-docs.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [scripts/harbor-coder/README.md](scripts/harbor-coder/README.md)
- [scripts/harbor-coder/harbor_coder/__init__.py](scripts/harbor-coder/harbor_coder/__init__.py)
- [scripts/harbor-coder/harbor_coder/agent.py](scripts/harbor-coder/harbor_coder/agent.py)
- [scripts/harbor-coder/harbor_coder/bootstrap.py](scripts/harbor-coder/harbor_coder/bootstrap.py)
- [scripts/harbor-coder/harbor_coder/client.py](scripts/harbor-coder/harbor_coder/client.py)
- [scripts/harbor-coder/harbor_coder/compare.py](scripts/harbor-coder/harbor_coder/compare.py)
- [scripts/harbor-coder/harbor_coder/environment.py](scripts/harbor-coder/harbor_coder/environment.py)
- [scripts/harbor-coder/install.sh](scripts/harbor-coder/install.sh)
- [scripts/harbor-coder/pyproject.toml](scripts/harbor-coder/pyproject.toml)

</details>



This page provides a high-level overview of the build, continuous integration/continuous deployment (CI/CD), and deployment tooling and infrastructure assets used across the Coder codebase. It covers the structure and roles of GitHub Actions workflows, release processes, packaging and Helm chart management, code generation tools, and the testing infrastructure. Each major topic is a gateway to more detailed child pages.

## CI Pipelines and Release Automation

The Coder project uses GitHub Actions extensively to power CI workflows, release automation, security scanning, dogfooding workflows, and pull request deployment. These automated pipelines enforce code quality, accelerate iteration cycles, and maintain security and compliance by integrating multiple analysis and testing tools.

The primary CI workflow defined in [.github/workflows/ci.yaml:1-193]() triggers on pushes to `main` and `release/*` branches, pull requests, and manual dispatch events. A key feature is a `changes` job that detects which sub-areas of the codebase have been affected by changes, enabling targeted linting and testing, which reduces unnecessary runs and optimizes feedback cycles.

```mermaid
%% CI Workflow Overview
graph TD
    Trigger["workflow_dispatch / push / pull_request"] --> ChangesJob[".github/workflows/ci.yaml: changes"];
    ChangesJob -->|"docs changed"| LintDocs[".github/workflows/ci.yaml: lint-docs"];
    ChangesJob -->|"go changed"| GoLint[".github/workflows/ci.yaml: go"];
    ChangesJob -->|"site changed"| SiteLint[".github/workflows/ci.yaml: site"];
    ChangesJob -->|"k8s changed"| K8sLint[".github/workflows/ci.yaml: k8s"];
    ChangesJob -->|"db changed"| DbLint[".github/workflows/ci.yaml: db"];
    ChangesJob -->|"all changed"| GoTest[".github/workflows/ci.yaml: go-test"];
    LintDocs --> CIComplete["CI Complete"];
    GoLint --> CIComplete;
    SiteLint --> CIComplete;
    K8sLint --> CIComplete;
    DbLint --> CIComplete;
    GoTest --> CIComplete;
```

Release automation is orchestrated via [.github/workflows/release.yaml:1-180](), a manually triggerable workflow that validates permissions, confirms versioning adherence via `./scripts/version.sh`, and requires release notes before building and publishing binaries, container images, and other artifacts. It manages Docker image pushes to `ghcr.io`, artifact signing, SBOM generation, and Homebrew publishing.

```mermaid
%% Release Workflow Overview
graph TD
    Dispatch[".github/workflows/release.yaml: workflow_dispatch"] --> CheckPerms[".github/workflows/release.yaml: check-perms"];
    CheckPerms -->|"Maintainer or Admin"| ReleaseJob[".github/workflows/release.yaml: release"];
    ReleaseJob --> PrintVersion[".github/workflows/release.yaml: version"];
    ReleaseJob --> VerifyInput[".github/workflows/release.yaml: Verify release input"];
    ReleaseJob --> DockerLogin[".github/workflows/release.yaml: Docker Login"];
    ReleaseJob --> SetupMise[".github/workflows/release.yaml: Set up mise tools"];
    VerifyInput -->|"Valid"| Publish[".github/workflows/release.yaml: Build and publish"];
    VerifyInput -->|"Invalid"| Fail[".github/workflows/release.yaml: Fail workflow"];
```

Security scanning workflows [.github/workflows/security.yaml:1-139]() integrate CodeQL for static analysis and OSV-Scanner for container vulnerability assessments. These run on schedule and on manual triggers, reporting issues via GitHub’s security tab and Slack notifications on failure. OpenSSF Scorecard analysis is also performed weekly via [.github/workflows/scorecard.yml:1-52]().

```mermaid
%% Security Workflow Overview
graph TD
    Sched["Schedule or workflow_dispatch"] --> CodeQL[".github/workflows/security.yaml: codeql"];
    CodeQL --> InitCodeQL[".github/workflows/security.yaml: Initialize CodeQL"];
    CodeQL --> AnalyzeCodeQL[".github/workflows/security.yaml: Perform CodeQL Analysis"];
    CodeQL -->|"On Failure"| SlackFail1[".github/workflows/security.yaml: Send Slack notification"];

    Sched --> OSV[".github/workflows/security.yaml: osv-scanner"];
    OSV --> InstallOSV[".github/workflows/security.yaml: Install OSV-Scanner"];
    OSV --> PullImage[".github/workflows/security.yaml: Pull latest Coder preview image"];
    OSV --> RunScan[".github/workflows/security.yaml: Run OSV-Scanner vulnerability scan"];
    RunScan --> UploadSARIF[".github/workflows/security.yaml: Upload scan results"];
    OSV -->|"On Failure"| SlackFail2[".github/workflows/security.yaml: Send Slack notification"];

    Sched --> Scorecard[".github/workflows/scorecard.yml: analysis"];
    Scorecard --> RunScorecard[".github/workflows/scorecard.yml: Run analysis"];
    RunScorecard --> UploadScorecardArtifact[".github/workflows/scorecard.yml: Upload artifact"];
    RunScorecard --> UploadScorecardCodeScanning[".github/workflows/scorecard.yml: Upload to code-scanning"];
```

Dogfooding workflows [.github/workflows/dogfood.yaml:1-170]() build and validate dogfood images, which are internal base images for Coder’s tooling and environment, pushing validated builds to `ghcr.io` and Docker Hub. The PR deployment pipeline [.github/workflows/pr-deploy.yaml:1-188]() and [.github/workflows/deploy.yaml:1-127]() automatically deploy pull request branches to preview environments using Helm and Flux, validating PR status and change impact before deployment.

Additionally, the repository includes workflows for managing stale issues and branches [.github/workflows/stale.yaml:1-143]() and for automatically assigning PR authors [.github/workflows/pr-auto-assign.yaml]().

For detailed information, see [CI Pipelines and Release Automation](#10.1).

Sources:
[.github/workflows/ci.yaml:1-193](),
[.github/workflows/release.yaml:1-180](),
[.github/workflows/security.yaml:1-139](),
[.github/workflows/scorecard.yml:1-52](),
[.github/workflows/dogfood.yaml:1-170](),
[.github/workflows/pr-deploy.yaml:1-188](),
[.github/workflows/deploy.yaml:1-127](),
[.github/workflows/stale.yaml:1-143](),
[.github/workflows/pr-auto-assign.yaml]()

---

## Packaging, Helm Charts and Images

Coder supports multiple packaging formats for release and deployment. Central to this is the use of Docker images built from Dockerfiles maintained under `scripts/` (such as `scripts/Dockerfile.base`). The building and pushing of these base images for several CPU architectures is automated using the [.github/workflows/docker-base.yaml:1-113]() GitHub Actions workflow.

```mermaid
%% Docker Base Image Build Flow
graph TD
    BaseDockerfile["scripts/Dockerfile.base"] --> DepotBuild[".github/workflows/docker-base.yaml: depot/build-push-action"];
    DepotBuild --> PushRegistry[".github/workflows/docker-base.yaml: Push ghcr.io/coder/coder-base:latest"];
    PushRegistry --> VerifyManifests[".github/workflows/docker-base.yaml: Verify linux/amd64 and arm64 manifests"];
```

The Makefile coordinates the generation of binaries in both "fat" and "slim" configurations, creates release archives in `.zip` and `.tar.gz` formats, builds Linux packages (`apk`, `deb`, `rpm`), and generates Helm charts required for Kubernetes deployment.

```mermaid
%% High-Level Packaging Build Targets
graph TD
    MakeFile["Makefile"] --> BuildFat["Makefile: build-fat target"];
    MakeFile --> BuildSlim["Makefile: build-slim target"];
    MakeFile --> ReleaseArchives["Makefile: release target archives (.zip, .tar.gz)"];
    MakeFile --> LinuxPkgs["Makefile: Linux packages (apk, deb, rpm)"];
    MakeFile --> HelmCharts["Makefile: Helm charts (build/coder_helm.tgz)"];
```

For full details, see [Packaging, Helm Charts and Images](#10.2).

Sources:
[.github/workflows/docker-base.yaml:1-113](),
[Makefile:1-90]()

---

## Code Generation and Scripts

Coder automates much of its API surface and supporting documentation through code generation to improve maintainability and coherence across components.

The `scripts/` directory includes specialized generators for:
- API typings for the frontend (`apitypings`),
- API documentation (`apidocgen`),
- CLI documentation (`clidocgen`),
- Chat model options (`modeloptionsgen`),
- RBAC scope generation (`rbac`),
- Prometheus metrics documentation (`metricsdocgen`),
- Database migrations tooling.

The Makefile lists generated files as protected against deletion on interruption, underscoring their critical input role to the build processes and runtime.

```mermaid
%% Code Generation Artifacts and Scripts
graph TD
    subgraph "Code Generation Tools (scripts/)"
        Apitypings["scripts/apitypings"] --> TypesGenerated["site/src/api/typesGenerated.ts"];
        Apidocgen["scripts/apidocgen"] --> SwaggerJSON["coderd/apidoc/swagger.json"];
        Clidocgen["scripts/clidocgen"] --> CliJSON["docs/manifest/generated/cli.json"];
        Modeloptionsgen["scripts/modeloptionsgen"] --> ModelOptionsJSON["site/src/api/chatModelOptionsGenerated.json"];
        RbacGen["scripts/rbac scope generation"] --> ObjectGen["coderd/rbac/object_gen.go"];
        Metricsdocgen["scripts/metricsdocgen"] --> PrometheusMD["docs/admin/integrations/prometheus.md"];
        MigrationsTooling["scripts/migrations tooling"] --> DumpSQL["coderd/database/dump.sql"];
    end
```

For more details, refer to [Code Generation and Scripts](#10.3).

Sources:
[Makefile:46-90]()

---

## Testing Infrastructure

Testing infrastructure is comprehensive, spanning unit, integration, end-to-end, and UI testing, integrated tightly into CI pipelines.

Key components include:
- `coderdtest` and `dbtestutil` harnesses for server and database testing,
- `testutil` helper libraries used throughout,
- `pty` and `ptytest` packages for pseudo-terminal and shell emulation testing,
- Playwright-based end-to-end testing for the React web frontend,
- Storybook tests targeting UI components,
- `goleak` to detect goroutine leaks during tests.
- `harbor-coder` agent evaluations, as seen in [.github/workflows/eval-coder-agents.yaml](), which uses the Python scripts in `scripts/harbor-coder/` to compare agent behavior.

GitHub Actions workflows like [.github/workflows/ci.yaml:1-193]() and [.github/workflows/nightly-gauntlet.yaml:1-180]() run these tests across Linux, macOS, and Windows platforms, exercising extensive database integration tests and frontend end-to-end flows to ensure platform stability.

```mermaid
%% Testing Infrastructure Overview
graph TD
    GoTests["Go Test Suite"] --> Coderdtest["coderdtest harness"];
    GoTests --> DbTestUtil["dbtestutil harness"];
    GoTests --> TestUtil["testutil helpers"];
    GoTests --> PtyTest["pty/ptytest emulation"];
    Frontend["Web Frontend"] --> Playwright["Playwright e2e suite"];
    Frontend --> Storybook["Storybook tests"];
    CIWorkflows[".github/workflows/ci.yaml & nightly-gauntlet.yaml"] --> Goleak["goleak leak detection"];
    CIWorkflows --> ActionRunners["GitHub Actions test actions"];
    AgentEvals["Agent Evaluations"] --> HarborCoder["scripts/harbor-coder/harbor_coder"];
```

For full insight, see [Testing Infrastructure](#10.4).

Sources:
[.github/workflows/ci.yaml:1-193](),
[.github/workflows/nightly-gauntlet.yaml:1-180](),
[.github/workflows/eval-coder-agents.yaml](),
[scripts/harbor-coder/harbor_coder/__init__.py](),
[scripts/harbor-coder/harbor_coder/agent.py](),
[scripts/harbor-coder/harbor_coder/bootstrap.py](),
[scripts/harbor-coder/harbor_coder/client.py](),
[scripts/harbor-coder/harbor_coder/compare.py](),
[scripts/harbor-coder/harbor_coder/environment.py](),
[scripts/harbor-coder/install.sh](),
[scripts/harbor-coder/pyproject.toml](),
[scripts/harbor-coder/README.md]()

---

This page outlines the critical areas of build orchestration, CI/CD pipelines, release automation, packaging strategies, code generation, and testing. For comprehensive technical details and implementation specifics, please visit the corresponding child pages linked above.

---

