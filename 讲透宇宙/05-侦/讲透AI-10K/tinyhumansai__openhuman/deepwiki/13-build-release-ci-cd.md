<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 13 Build, Release & CI/CD · fetched 2026-11-19 -->

# Build, Release & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/ci-full.yml](.github/workflows/ci-full.yml)
- [.github/workflows/ci-lite.yml](.github/workflows/ci-lite.yml)
- [.github/workflows/e2e-agent-review.yml](.github/workflows/e2e-agent-review.yml)
- [.github/workflows/e2e-reusable.yml](.github/workflows/e2e-reusable.yml)
- [.github/workflows/pr-quality.yml](.github/workflows/pr-quality.yml)
- [.github/workflows/promote-main-to-release.yml](.github/workflows/promote-main-to-release.yml)
- [.github/workflows/release-packages.yml](.github/workflows/release-packages.yml)
- [.github/workflows/release-production.yml](.github/workflows/release-production.yml)
- [.github/workflows/release-staging.yml](.github/workflows/release-staging.yml)
- [.github/workflows/test-reusable.yml](.github/workflows/test-reusable.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [app/package.json](app/package.json)
- [gitbooks/developing/release-policy.md](gitbooks/developing/release-policy.md)
- [package.json](package.json)
- [scripts/__tests__/generate-release-notes.test.mjs](scripts/__tests__/generate-release-notes.test.mjs)
- [scripts/kernel-floor.limits](scripts/kernel-floor.limits)
- [scripts/release/generate-release-notes.mjs](scripts/release/generate-release-notes.mjs)

</details>



This section provides a high-level overview of OpenHuman's release engineering and CI/CD pipeline. It covers the orchestration of GitHub Actions workflows, cross-platform build and signing processes, artifact packaging, and cloud/Docker deployment strategies. Detailed implementation and workflow specifics are covered in linked child pages.

---

## CI/CD Pipeline Overview

OpenHuman’s CI/CD infrastructure supports a multi-platform codebase comprising a Rust core, a Tauri-based desktop shell, and a React frontend. The overall pipeline is divided into three primary functional areas that work together to ensure code quality, build reproducibility, and reliable releases:

1. **Continuous Integration (CI)**  
   - Quick feedback lane (`ci-lite`) runs on pushes to `main` and PRs targeting `main` or `release`. It scopes tests and linting to changed files using coverage gating and enforces quality gates.  
   - Full validation lane (`ci-full`) triggers on pull requests and pushes to the long-lived `release` branch, performing the comprehensive suite including Rust integration, frontend unit tests, mock-backend E2E, Playwright web E2E, and desktop E2E matrix on Linux/macOS/Windows.  
   - Both lanes use shared reusable workflows to reduce duplication and speed iteration.  

2. **Release Orchestration**  
   - Controlled release workflows (`release-staging.yml` and `release-production.yml`) implement manual gating, version bumping, tagging, and build matrix execution.  
   - Production releases require manual approval in a protected environment and are cut from the `release` branch.  
   - The release process creates and uploads GitHub Release assets, publishes auto-update manifests, and notifies observability tools like Sentry.  

3. **Build Environment & Docker CI Image**  
   - A custom Docker image (`openhuman_ci`) contains the pinned Rust toolchain, Node.js, and vendored Chromium Embedded Framework (CEF) artifacts to ensure deterministic builds across platforms and jobs.  
   - Caching strategies for Rust build artifacts, pnpm modules, CEF binaries, and Appium dependencies significantly reduce CI time.  
   - A cancellation watchdog script ensures swift and cooperative cancellation of slow CI jobs.  

```mermaid
flowchart LR
    subgraph "CI Pipeline"
      LITE[ci-lite.yml] -->|changed-file scoped tests| QUICK_TESTS[Scoped Tests & Lints]
      FULL[ci-full.yml] -->|full suites| FULL_TESTS[Full Test Suites & E2E]
    end

    subgraph "Release Pipeline"
      STAGING[release-staging.yml] -->|QA cut| PREPROD_BUILDS[Build Matrix & Artifact Upload]
      PRODUCTION[release-production.yml] -->|manual approval| PROD_BUILDS[Signed Builds & Release Publish]
    end

    subgraph "Build Infrastructure"
      DOCKER[openhuman_ci Docker Image]
      DOCKER --> LITE
      DOCKER --> FULL
      DOCKER --> STAGING
      DOCKER --> PRODUCTION
    end
```

Sources:  
[.github/workflows/ci-lite.yml:1-155](), [.github/workflows/ci-full.yml:1-163](), [.github/workflows/release-production.yml:1-162](), [.github/workflows/test-reusable.yml:1-117](), [AGENTS.md:89-121]()

---

## Release Job Dependency Graph and Versioning Flow

The release workflows utilize a sequence of jobs and reusable workflows to produce and sign platform-specific artifacts. The key steps include:

- Manual approval gate on the `release-production.yml` workflow requiring reviewers before version bump and tagging.
- Preparation of the build context which commits a new version bump and push tags.
- A matrix build of desktop bundles for macOS (x86_64 and ARM64), Linux (amd64 and arm64), and Windows.
- Artifact signing, notarization (macOS), and uploading to GitHub Releases or Actions artifacts.
- Publishing the auto-updater manifest (`latest.json`) used by the Tauri updater plugin.
- Recording deployment events in Sentry for source map upload correlation.
- Cleanup jobs on failure to maintain repository state.

```mermaid
graph TD
    review_approval["Manual approval (Release-Approval environment)"] --> prepare_build["Prepare build context (version bump + tag)"]
    prepare_build --> build_desktop["Build desktop matrix (macOS/Linux/Windows)"]
    prepare_build --> build_docker["Build docker image (GHCR)"]

    subgraph DesktopBuildMatrix
      macos_arm64["macos-latest aarch64"]
      macos_x86_64["macos-latest x86_64"]
      linux_amd64["ubuntu-24.04 (deb & appimage)"]
      linux_arm64["ubuntu-24.04-arm (deb & appimage)"]
      windows_msvc["windows-latest MSVC"]
    end

    build_desktop --> macos_arm64
    build_desktop --> macos_x86_64
    build_desktop --> linux_amd64
    build_desktop --> linux_arm64
    build_desktop --> windows_msvc

    macos_arm64 --> publish_updater["Publish updater manifest (latest.json)"]
    macos_x86_64 --> publish_updater
    linux_amd64 --> publish_updater
    linux_arm64 --> publish_updater
    windows_msvc --> publish_updater

    publish_updater --> sentry_deploy["Record Sentry deploy info"]

    subgraph ScriptsAndWorkflows
      bump_script["scripts/release/bump-version.js"]
      build_wf[".github/workflows/build-desktop.yml (reusable)"]
      prod_wf[".github/workflows/release-production.yml"]
    end
```

Sources:  
[.github/workflows/release-production.yml:40-65](), [.github/workflows/build-desktop.yml:1-166]()

---

## GitHub Actions Workflows & CI Infrastructure

OpenHuman’s GitHub Actions setup uses a modular and reusable workflow architecture:

- `ci-lite.yml`: Fast lane pipeline triggered on `main` branch pushes and PRs targeting `main` or `release`. Uses path filtering to selectively run scoped linting and tests, including line-based coverage enforcement above 80%. Runs the frontend Vitest unit tests scoped to affected files, Rust unit tests, and relevant linters. It does **not** run integration or E2E suites.  
- `ci-full.yml`: Slow, comprehensive validation run on PRs targeting `release` and pushes to `release`. Runs the full set of frontend + Rust tests, minting mock-backend Rust E2E runs and Playwright and WDIO Appium desktop E2E tests on all platforms.  
- `test-reusable.yml`: A reusable workflow for frontend and Rust unit testing.  
- Custom caching layers using `Swatinem/rust-cache` for Rust compilations and dedicated caches for pnpm, CEF binaries, and Appium driver components speed up builds.  
- Cancellation watchdog scripts (`scripts/ci-cancel-aware.sh`) ensure that aborted runs inside Docker containers self-terminate promptly to save resources.

The workflows strategically share a pinned toolchain environment provided by the `openhuman_ci` Docker container to guarantee consistent builds across operating systems and jobs.

Sources:  
[.github/workflows/ci-lite.yml:1-155](), [.github/workflows/ci-full.yml:1-163](), [.github/workflows/test-reusable.yml:1-117](), [.github/workflows/e2e-reusable.yml:1-168]()

---

## macOS Signing, Notarization & Auto-Updater

The macOS release process includes specialized signing and notarization steps to satisfy Apple’s hardened runtime requirements for Electron/CEF apps and Rust binaries:

- Recursive signing is orchestrated via scripts invoked by the build matrix `.github/workflows/build-desktop.yml`. This includes signing the embedded Rust core dynamically linked libs and bundled frameworks.  
- Notarization uploads the signed build to Apple's notary service and re-packages the DMG installer with stapled ticket for Gatekeeper acceptance.  
- The build pipeline generates a `latest.json` manifest that includes Minisign signatures for all update artifacts. This is consumed by the Tauri `updater` plugin to support verified delta updates.  
- Production builds bake in minimum version keys (`VITE_MINIMUM_SUPPORTED_APP_VERSION`) to gate OAuth deep linking on non-deprecated versions of the app.

These steps ensure that macOS users receive secure and trusted installs and updates with seamless user experience.

For detailed step-by-step signing and updater manifest publishing, see the child page [Packaging, Signing & the Auto-Updater](#13.2).

Sources:  
[.github/workflows/build-desktop.yml:57-96](), [gitbooks/developing/release-policy.md:10-25]()

---

## Distribution Packages & Cloud Deployment

OpenHuman supports multiple delivery channels and runtime environments through modular package definitions and deployment recipes:

| Package Type             | Platform                  | Description / Tooling                                                     |
|-------------------------|---------------------------|--------------------------------------------------------------------------|
| Native Desktop Installers | macOS, Windows, Linux     | DMG for macOS, MSI or NSIS for Windows, DEB and AppImage for Linux built via Tauri bundler.  |
| Homebrew Formula         | macOS / Linux             | Brew formula maintained and updated via `scripts/release/update-homebrew.sh`.                |
| NPM Package CLI Wrapper  | Cross-platform            | CLI tool packaged as an `npm` package under `packages/`, wrappers for core CLI commands.    |
| Arch User Repository     | Linux (AUR)               | PKGBUILD maintained along with other Linux packages for Arch Linux users.                   |
| Docker Image             | Cloud / Headless          | Dockerfile and deployments configured for Fly.io and DigitalOcean for running the core headlessly. Contains cloud-ready builds and configurations.         |
| Tauri Push-To-Talk Plugin | Cross-platform (Tauri)    | NPM package `tauri-plugin-ptt` integration for voice input support in shells.                 |

Currently, the standalone CLI distribution via npm and Homebrew is limited and Docker images serve as the primary method for headless cloud deployments.

For full instructions and packaging details, see [Distribution Packages & Cloud Deploy](#13.3).

Sources:  
[package.json:1-85](), [.github/workflows/release-packages.yml:1-12](), [AGENTS.md:13-25]()

---

## Release Engineering Logic and Code Association

The release engineering spans several scripts and workflows working together to guarantee version alignment, build reproducibility, and artifact integrity:

```mermaid
graph LR
    SRC["Source Code (Git & Workspace)"] --> BUMP["scripts/release/bump-version.js (Version bump & tag commit)"]
    BUMP --> VERIFY["scripts/release/verify-version-sync.js (Cargo.toml / package.json sync checks)"]
    VERIFY --> LOCK["Cargo.lock update and verification"]
    LOCK --> BUILD[".github/workflows/build-desktop.yml (Reproducible cross-platform build, sign, package)"]
    BUILD --> ARTIFACTS["Built distributables (.app, .msi, .deb, appimage, docker images)"]
    ARTIFACTS --> UPLOAD["GitHub Release asset upload and Sentry debug info maps"]
    
    subgraph "Release Automation Environment"
        APP_ENV["OPENHUMAN_APP_ENV (production | staging)"]
        BOT_USER["OPENHUMAN_TELEGRAM_BOT_USERNAME (injected)"]
    end
    
    APP_ENV --> BUILD
    BOT_USER --> BUILD
    ARTIFACTS --> UPLOAD
```

This architecture ensures that every released artifact corresponds to an explicit version commit, with all registry files synchronized and verified before any build occurs. The environment variables allow feature gating and integration with messaging bots and observability platforms.

Sources:  
[.github/workflows/release-staging.yml:148-161](), [.github/workflows/build-desktop.yml:127-134](), [gitbooks/developing/release-policy.md:34-40]()

---

## Summary and Next Steps

This page provided the strategic outline of OpenHuman’s build, release, and CI/CD engineering:

- A two-tiered CI model (ci-lite / ci-full) enables fast feedback and thorough verification.  
- Multi-platform builds leverage tightly controlled Docker images and reusable workflows.  
- Signed macOS bundles and validated update manifests support seamless end-user updating.  
- Distribution channels cover native installers, package managers, npm CLI wrappers, and cloud Docker deployments.  
- Release workflows impose manual review and automated version management for stability.

For detailed configuration, job steps, scripts, and platform-specific instructions, refer to these child pages:

- [GitHub Actions Pipelines (ci-lite, ci-full, release)](#13.1)  
- [Packaging, Signing & the Auto-Updater](#13.2)  
- [Distribution Packages & Cloud Deploy](#13.3)  

---

# Navigating System Names to Code Entities

Below diagrams bridge the natural language concepts to their code entities and file locations:

```mermaid
flowchart TD
  CI["Continuous Integration (ci-lite.yml, ci-full.yml)"]
  RELEASE["Release Processes (release-staging.yml, release-production.yml)"]
  BUILD["Build Desktop Workflow (.github/workflows/build-desktop.yml)"]
  DOCKER["CI Docker Image 'openhuman_ci'"]
  SCRIPTS["Scripts (scripts/release/bump-version.js, verify-version-sync.js)"]
  FRONTEND["React Frontend (app/)"]
  RUST_CORE["Rust Core (crates/openhuman-core/)"]
  TAURI_APP["Tauri Shell (crates/openhuman-app/)"]

  CI --> |"Runs workflows"| FRONTEND
  CI --> |"Runs tests/build"| RUST_CORE
  RELEASE --> |"Trigger build"| BUILD
  BUILD --> |"Builds"| TAURI_APP
  BUILD --> |"Builds"| RUST_CORE
  SCRIPTS --> |"Versioning"| BUILD
  DOCKER --> |"Environment for"| CI
  DOCKER --> |"Environment for"| RELEASE
```

Sources: [AGENTS.md:49-75](), [.github/workflows/ci-lite.yml:1-155](), [.github/workflows/build-desktop.yml:1-166]()

```mermaid
flowchart TD
  MAC_SIGN["macOS Signing/Notarization"]
  UPDATER["Updater Manifest (latest.json)"]
  PACKAGE["Distribution Packages"]
  DOCKER_DEPLOY["Cloud Docker Deploy"]

  MAC_SIGN --> |"Script in"| ".github/workflows/build-desktop.yml"
  UPDATER --> |"Manifest published in"| "release-production.yml + build-desktop.yml"
  PACKAGE --> |"npm CLI, Homebrew, deb, AUR, AppImage workflows"| "scripts/release/"
  DOCKER_DEPLOY --> |"Dockerfile, fly.io digitalocean configuration"| "packages/docker/"

  MAC_SIGN --- UPDATER
  PACKAGE --- DOCKER_DEPLOY
```

Sources: [.github/workflows/build-desktop.yml:50-130](), [.github/workflows/release-production.yml:50-130](), [package.json:1-85]()

---

This page serves as the parent overview for OpenHuman's Build, Release & CI/CD topics. For deeper insights into specific workflows, signing, packaging, or deployment, consult the linked child pages.

---

