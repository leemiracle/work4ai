<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 4 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-and-push.yaml](.github/workflows/docker-build-and-push.yaml)
- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.github/workflows/health-check-pr.yaml](.github/workflows/health-check-pr.yaml)
- [.github/workflows/health-check-reusable.yaml](.github/workflows/health-check-reusable.yaml)
- [.github/workflows/health-check.yaml](.github/workflows/health-check.yaml)
- [.github/workflows/keep-build-cache-small.yaml](.github/workflows/keep-build-cache-small.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



The Autoware CI/CD pipeline automates the building, testing, and publishing of Docker images to GitHub Container Registry (ghcr.io). The system uses GitHub Actions workflows and reusable composite actions to support multi-architecture builds (amd64, arm64) with optional CUDA acceleration.

## Pipeline Architecture

The CI/CD infrastructure consists of workflows that coordinate automated tasks across the development lifecycle, from code quality checks to complex multi-platform Docker builds.

**Title: CI/CD Workflow Organization**

```mermaid
graph TB
    subgraph "Core Build Workflows"
        dockerBuildPush["docker-build-and-push.yaml<br/>Main image builds"]
        dockerBuildPipeline["docker-build-pipeline.yaml<br/>Architecture-specific logic"]
        dockerManifest["docker-manifest.yaml<br/>Multi-arch manifest creation"]
    end
    
    subgraph "Validation Workflows"
        healthCheck["health-check.yaml<br/>Scheduled validation"]
        healthCheckPR["health-check-pr.yaml<br/>PR validation builds"]
        healthCheckReusable["health-check-reusable.yaml<br/>Reusable build logic"]
    end
    
    subgraph "Quality & Release"
        preCommit["pre-commit.yaml<br/>Code formatting"]
        githubRelease["github-release.yaml<br/>Automated release creation"]
        keepCacheSmall["keep-build-cache-small.yaml<br/>Cache maintenance"]
    end
    
    dockerBuildPush --> dockerBuildPipeline
    dockerBuildPush --> dockerManifest
    
    healthCheck --> healthCheckReusable
    healthCheckPR --> healthCheckReusable
```

Sources: [.github/workflows/docker-build-and-push.yaml:1-10](), [.github/workflows/health-check.yaml:1-15](), [.github/workflows/health-check-pr.yaml:1-15]()

## Trigger Mechanisms

The CI/CD pipeline responds to multiple event types that control when builds and checks execute:

| Event Type | Workflow | Trigger Condition |
|------------|----------|-------------------|
| `push` to `main` | `docker-build-and-push.yaml` | Automatic build on merge |
| Tag push (`*.*.*`) | `docker-build-and-push.yaml` | Release builds |
| `workflow_dispatch` | Multiple workflows | Manual trigger |
| `pull_request` | `health-check-pr.yaml` | PR validation (requires `run:health-check` label) |
| `schedule` (cron) | `health-check.yaml` | Daily validation at 12:00 UTC |

Sources: [.github/workflows/docker-build-and-push.yaml:3-10](), [.github/workflows/health-check.yaml:3-9](), [.github/workflows/health-check-pr.yaml:3-9]()

## Build Pipeline Flow

The primary workflow `docker-build-and-push.yaml` orchestrates a multi-stage build process. It first checks for changed files to determine if a build is necessary, then triggers parallel builds for `amd64` and `arm64` architectures.

**Title: docker-build-and-push.yaml Job Execution Flow**

```mermaid
flowchart TD
    trigger["Workflow Trigger<br/>(push/tag/manual)"]
    
    trigger --> changedFiles["changed-files job<br/>Checks docker/, ansible/, .repos"]
    
    changedFiles -->|should-build| amd64Build["humble-amd64<br/>(docker-build-pipeline)"]
    changedFiles -->|should-build| arm64Build["humble-arm64<br/>(docker-build-pipeline)"]
    
    amd64Build --> manifest["humble-manifest<br/>(docker-manifest)"]
    arm64Build --> manifest
    
    subgraph "Pipeline Logic"
        vcsImport["vcs import<br/>autoware.repos"]
        dockerBake["docker/bake-action<br/>targets: universe-devel"]
    end
```

Sources: [.github/workflows/docker-build-and-push.yaml:16-99](), [.github/workflows/health-check-reusable.yaml:102-107](), [.github/workflows/health-check-reusable.yaml:179-193]()

For details, see [Docker Build Workflows](#4.2).

## Reusable GitHub Actions

To maintain consistency, the pipeline utilizes reusable workflows and actions. The `health-check-reusable.yaml` workflow encapsulates the complex logic for setting up the environment, importing source code via `vcs`, and executing Docker builds using `docker/bake-action`.

Key components include:
- **`vcs import`**: Shallow clones repositories defined in `autoware.repos`.
- **`docker/bake-action`**: Uses `docker/docker-bake.hcl` to build specific targets like `universe-devel`.
- **`buildkit-cache-dance`**: Injects and extracts BuildKit cache mounts (apt, ccache, pip) to speed up subsequent runs.

For details, see [Reusable GitHub Actions](#4.1).

## Health Checks and Testing

Validation is performed via the `health-check` workflows. These validate that the current codebase can be built successfully in various configurations:
- **`main`**: Standard amd64 build.
- **`nightly`**: Build using `autoware-nightly.repos` to test against experimental upstream changes.
- **`main-arm64`**: Validation on ARM64 architecture using `ubuntu-24.04-arm` runners.

For details, see [Health Checks and Testing](#4.3).

Sources: [.github/workflows/health-check.yaml:16-37](), [.github/workflows/health-check-reusable.yaml:108-112]()

## Code Quality Automation

The repository enforces strict code quality through `pre-commit` hooks. These hooks run automatically on every PR and can be run locally.

| Tool | Purpose |
|------|---------|
| `clang-format` | C++/CUDA code formatting |
| `black` / `isort` | Python formatting and import sorting |
| `shellcheck` | Bash script linting |
| `hadolint` | Dockerfile linting |
| `markdownlint` | Documentation style |

For details, see [Code Quality Automation](#4.4).

Sources: [.pre-commit-config.yaml:76-87](), [.pre-commit-config.yaml:59-62](), [.pre-commit-config.yaml:117-122]()

## Release Management

Automated release management is handled by the `github-release.yaml` workflow. When a version tag (e.g., `1.0.0`) is pushed, the system:
1. Generates a changelog using `git-cliff` based on semantic commit messages.
2. Creates a draft release on GitHub with the generated notes.

Maintenance workflows like `keep-build-cache-small.yaml` ensure the GitHub Container Registry doesn't accumulate excessive build cache by deleting images that exceed defined size thresholds (e.g., 7GB-11GB depending on the image type).

For details, see [Release Management](#4.5).

Sources: [.github/workflows/github-release.yaml:43-48](), [.github/workflows/keep-build-cache-small.yaml:12-42]()

---

