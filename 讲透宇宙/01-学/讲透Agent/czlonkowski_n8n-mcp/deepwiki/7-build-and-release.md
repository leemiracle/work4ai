<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 7 Build and Release · fetched 2026-11-13 -->

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/n8n-mcp-tester.md](.claude/agents/n8n-mcp-tester.md)
- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/AUTOMATED_RELEASES.md](docs/AUTOMATED_RELEASES.md)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/extract-changelog.js](scripts/extract-changelog.js)
- [scripts/prepare-release.js](scripts/prepare-release.js)
- [scripts/publish-npm-quick.sh](scripts/publish-npm-quick.sh)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [scripts/test-release-automation.js](scripts/test-release-automation.js)

</details>



This document describes the automated build and release process for n8n-mcp, including CI/CD pipelines, version detection, package publishing to npm, multi-architecture Docker image building, and release automation workflows.

For deployment-specific configuration, see [Configuration](#6). For Docker deployment details, see [Docker Deployment](#3.1). For Railway-specific deployment, see [Railway Platform Deployment](#3.4).

## Overview

The n8n-mcp project uses fully automated release workflows triggered by version changes in `package.json`. When a version bump is detected on the `main` branch, GitHub Actions automatically:

1. Detects and validates the version change [.github/workflows/release.yml:27-113]()
2. Generates release notes from commit history [.github/workflows/release.yml:115-182]()
3. Creates a GitHub release with Git tags [.github/workflows/release.yml:184-256]()
4. Builds and verifies the project via `npm run build` and `typecheck` [.github/workflows/release.yml:268-304]()
5. Publishes to npm registry as `n8n-mcp` using Trusted Publishers [.github/workflows/release.yml:337-402]()
6. Builds and pushes multi-architecture Docker images (AMD64/ARM64) [.github/workflows/docker-build.yml:109-121]()
7. Updates documentation badges [.github/workflows/release.yml:569-617]()

The entire release process requires no manual intervention beyond bumping the version number and merging to `main`.

**Sources:** [.github/workflows/release.yml:1-673](), [.github/workflows/docker-build.yml:1-121]()

## Release Pipeline Architecture

The following diagram maps the high-level release flow to the specific GitHub Action jobs and scripts defined in the codebase.

```mermaid
graph TB
    subgraph "Trigger"
        Push["Push to main branch<br/>package.json modified"]
    end
    
    subgraph "Version Detection Job [release.yml]"
        Detect["detect-version-change"]
        CheckVersion["Compare package.json<br/>HEAD vs HEAD~1"]
        ValidateNPM["Validate against<br/>npm registry"]
        IsPrerelease["Check for<br/>alpha/beta/rc/dev"]
        
        Detect --> CheckVersion
        CheckVersion --> ValidateNPM
        ValidateNPM --> IsPrerelease
    end
    
    subgraph "Parallel Jobs - Requires Version Change"
        GenNotes["generate-release-notes<br/>scripts/generate-release-notes.js"]
        BuildVerify["build-and-verify<br/>npm ci + build + typecheck"]
    end
    
    subgraph "Release Creation"
        CreateRelease["create-release<br/>softprops/action-gh-release"]
    end
    
    subgraph "Parallel Publishing"
        PublishNPM["publish-npm<br/>scripts/publish-npm.sh"]
        BuildDocker["build-docker<br/>Dockerfile + Dockerfile.railway"]
    end
    
    subgraph "Post-Release"
        UpdateDocs["update-documentation<br/>Update badges"]
        Notify["notify-completion<br/>GitHub Step Summary"]
    end
    
    Push --> Detect
    
    IsPrerelease -->|version-changed=true| GenNotes
    IsPrerelease -->|version-changed=true| BuildVerify
    
    GenNotes --> CreateRelease
    
    CreateRelease --> PublishNPM
    BuildVerify --> PublishNPM
    
    CreateRelease --> BuildDocker
    BuildVerify --> BuildDocker
    
    PublishNPM --> UpdateDocs
    BuildDocker --> UpdateDocs
    
    UpdateDocs --> Notify
```

**Sources:** [.github/workflows/release.yml:26-661](), [scripts/publish-npm.sh:1-107]()

## Version Detection and Validation

### Version Change Detection
The `detect-version-change` job compares the current `package.json` version with the previous commit's version using Node.js evaluation [.github/workflows/release.yml:45-56]().

The job outputs:
- `version-changed`: Boolean indicating if version changed [.github/workflows/release.yml:63-63]()
- `new-version`: The new version number [.github/workflows/release.yml:64-64]()
- `previous-version`: The previous version number [.github/workflows/release.yml:65-65]()
- `is-prerelease`: Boolean for alpha/beta/rc/dev versions [.github/workflows/release.yml:68-72]()

### NPM Registry Validation
Before proceeding, the workflow validates the new version against the npm registry [.github/workflows/release.yml:83-113](). It ensures the version does not already exist and follows semantic versioning increment rules.

**Sources:** [.github/workflows/release.yml:27-113]()

## Release Notes Generation

### Commit-Based Release Notes
Release notes are generated automatically from commit history using specialized Node.js scripts. The workflow determines if it is an initial release or an incremental update based on existing tags [.github/workflows/release.yml:142-162]().

- **Initial Release:** Uses `scripts/generate-initial-release-notes.js` [.github/workflows/release.yml:146-146]()
- **Incremental Release:** Uses `scripts/generate-release-notes.js` to extract commits between the previous tag and `HEAD` [.github/workflows/release.yml:166-166]()

**Sources:** [.github/workflows/release.yml:115-182]()

## Build and Verification

### Build Pipeline
The `build-and-verify` job runs `npm ci`, `npm run build`, and `npm run typecheck` [.github/workflows/release.yml:268-304]().

**Critical Design Decision:** The database is NOT rebuilt during CI to prevent memory pressure. The `data/nodes.db` file must be built locally and committed to the repository [Dockerfile:50-50]().

**Sources:** [.github/workflows/release.yml:268-304](), [Dockerfile:50-50]()

## NPM Publishing Process

### Package Transformation
The project maintains two separate `package.json` files to ensure a minimal runtime footprint. The `scripts/publish-npm.sh` script handles the transformation from the development structure to the optimized npm package [scripts/publish-npm.sh:12-82]().

| File | Purpose |
|------|---------|
| `package.json` | Development environment with full devDependencies [.github/workflows/release.yml:45-45]() |
| `package.runtime.json` | Production runtime with only essential dependencies [Dockerfile:35-35]() |

The publishing job uses **NPM Trusted Publishers** (OIDC), eliminating the need for a persistent `NPM_TOKEN` secret [.github/workflows/release.yml:337-402]().

**Sources:** [scripts/publish-npm.sh:1-107](), [package.runtime.json:1-40]()

## Docker Build Process

### Multi-Architecture Build Strategy
The project builds optimized Docker images using `docker/setup-buildx-action` [.github/workflows/docker-build.yml:84-86]().

| Image | Registry Path | Platforms | Purpose |
|-------|--------------|-----------|---------|
| **Standard** | `ghcr.io/czlonkowski/n8n-mcp` | `linux/amd64`, `linux/arm64` | General deployment [Dockerfile:1-98]() |
| **Railway** | `ghcr.io/czlonkowski/n8n-mcp-railway` | `linux/amd64` | Railway.app optimization [Dockerfile.railway:1-96]() |

### Native Module Compilation
The `Dockerfile` uses a multi-stage build. It installs `python3`, `make`, and `g++` to compile `better-sqlite3` natively for the specific target architecture, then removes them to keep the image small [Dockerfile:37-43]().

```mermaid
graph LR
    subgraph "Dockerfile Stages"
        Builder["Stage 1: Builder [node:22-alpine]<br/>tsc compilation"]
        Runtime["Stage 2: Runtime [node:22-alpine]<br/>better-sqlite3 native build"]
    end
    
    Builder -- "dist/" --> Runtime
    Runtime -- "apk del python3 make g++" --> Final["Final Image<br/>~280MB"]
```

**Sources:** [Dockerfile:1-98](), [.github/workflows/docker-build.yml:109-114]()

## Testing Infrastructure

The test suite is executed in CI via `.github/workflows/test.yml` (referenced in workflow logic).

| Test Type | Configuration |
|-----------|---------------|
| **Unit/Integration** | Managed via `vitest` |
| **Release Validation** | `scripts/test-release-automation.js` validates structure [scripts/test-release-automation.js:54-210]() |
| **Docker Testing** | `test-image` job verifies container health and `N8N_MODE` [.github/workflows/docker-build-n8n.yml:99-157]() |

**Sources:** [scripts/test-release-automation.js:1-210](), [.github/workflows/docker-build-n8n.yml:99-157]()

## Child Pages

For more technical details on specific build components, refer to the following child pages:

- [CI/CD Pipeline](#7.1) — Detailed breakdown of GitHub Actions workflows, automated release detection, and version validation.
- [Docker Build Process](#7.2) — Technical details on the multi-stage `Dockerfile`, `better-sqlite3` native compilation, and image optimization strategies.
- [NPM Publishing](#7.3) — Information on the `package.runtime.json` structure, package transformation for minimal deployments, and the versioning strategy.

---

