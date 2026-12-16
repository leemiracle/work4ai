<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 6 Release & Distribution · fetched 2026-11-19 -->

# Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/assert_windows_audio_rms.ps1](.github/scripts/assert_windows_audio_rms.ps1)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/release-app.yml](.github/workflows/release-app.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/windows-integration-test.yml](.github/workflows/windows-integration-test.yml)
- [apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts](apps/screenpipe-app-tauri/scripts/eval-pi-extensions.ts)
- [crates/screenpipe-core/examples/pi-settings-migrate.rs](crates/screenpipe-core/examples/pi-settings-migrate.rs)

</details>



## Purpose and scope

This page gives a high-level map of how Screenpipe release workflows relate to the desktop app, CLI/MCP packages, enterprise Windows distribution, and release infrastructure. For build-system details, see [Build System](#7.2); for validation workflows, see [CI/CD Pipeline](#7.4). [The desktop release workflow is manually dispatchable and selects platform runners; the CLI workflow supports tag pushes and manual dispatch.]() [The workflows define these triggers and runner selections.]()

Sources: [.github/workflows/release-app.yml:10-30](), [.github/workflows/release-app.yml:125-144](), [.github/workflows/release-cli.yml:10-26]()

## Scope

The release channels are split by artifact and audience: the Tauri desktop application, CLI/MCP packages, and enterprise Windows deployment. Their workflows share a multi-platform build context, but use distinct triggers and publishing paths. See [Desktop App Release](#6.1), [CLI & MCP Release](#6.2), and [Enterprise Windows Release](#6.3) for channel-specific details. [The app workflow accepts a selected commit and validates its version against the app Cargo manifest and lockfile; the CLI workflow can be triggered by a `v*` tag or manual dispatch.]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-cli.yml:12-25]()

## Release Workflow Triggers

The app and CLI workflows use different release controls. The desktop workflow resolves and validates a release revision before proceeding; the CLI workflow is configured for version-tag pushes and manual runs, with optional smoke-only and npm-only modes. For channel-specific trigger and publishing behavior, see [Desktop App Release](#6.1) and [CLI & MCP Release](#6.2). [.github/workflows/release-app.yml:11-30]() [.github/workflows/release-cli.yml:12-25]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-cli.yml:12-25]()

### Release routing at a glance

**Diagram: Release workflow entry points and code entities**

```mermaid
flowchart LR
    Manual["workflow_dispatch"] --> AppWorkflow[".github/workflows/release-app.yml"]
    AppWorkflow --> Resolve["check_commit / Resolve and validate release revision"]
    Resolve --> AppVersion["apps/screenpipe-app-tauri/src-tauri/Cargo.toml"]
    Resolve --> AppLock["apps/screenpipe-app-tauri/src-tauri/Cargo.lock"]
    AppWorkflow --> RunnerSelect["Select release runners"]
    RunnerSelect --> AppBuild["Platform-specific desktop build jobs"]

    Tag["refs/tags/v*"] --> CliWorkflow[".github/workflows/release-cli.yml"]
    CliManual["workflow_dispatch: smoke_only / npm_only"] --> CliWorkflow
    CliWorkflow --> CliCheck["check_commit"]
    CliCheck --> CliBuild["build-macos / build-windows / build-linux"]
    CliBuild --> CliPublish["publish-npm / release"]
```

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144](), [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:38-74](), [.github/workflows/release-cli.yml:76-84]()

### Desktop app release

The desktop workflow supports manual release dispatch, optional commit and version inputs, community-testing selection, runner selection, and dry-run mode. Its initial checks resolve the requested commit and verify the app version before platform build jobs are selected. For packaging, signing, and distribution details, see [Desktop App Release](#6.1). [.github/workflows/release-app.yml:11-30]() [.github/workflows/release-app.yml:58-94]() [.github/workflows/release-app.yml:125-144]()

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144]()

**Diagram: Desktop release control flow**

```mermaid
flowchart TD
    Dispatch["workflow_dispatch"] --> Inputs["commit_hash / version / needs_testing / force_github_runners / dry_run"]
    Inputs --> Check["check_commit"]
    Check --> Resolve["Resolve and validate release revision"]
    Resolve --> VersionCheck["Cargo.toml version matches Cargo.lock"]
    VersionCheck --> Select["Select release runners"]
    Select --> Targets["macOS ARM64 / macOS x64 / Windows / Linux"]
    Targets --> Publish["Release artifact path"]
```

Sources: [.github/workflows/release-app.yml:11-30](), [.github/workflows/release-app.yml:38-53](), [.github/workflows/release-app.yml:58-94](), [.github/workflows/release-app.yml:125-144]()

### CLI & MCP release

The CLI workflow runs for `v*` tag pushes or manual dispatch. Its manual inputs can constrain a run to Windows launch-smoke checks or npm package publication without updating the rolling GitHub CLI release. The workflow defines macOS build targets in the shown build job; see [CLI & MCP Release](#6.2) for the full platform matrix and publishing flow. [.github/workflows/release-cli.yml:12-25]() [.github/workflows/release-cli.yml:76-84]()

Sources: [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:76-84]()

**Diagram: CLI release workflow entities**

```mermaid
flowchart LR
    TagPush["push: tags v*"] --> Workflow[".github/workflows/release-cli.yml"]
    Manual["workflow_dispatch"] --> Options["smoke_only / npm_only"]
    Options --> Workflow
    Workflow --> Check["check_commit"]
    Check --> Mac["build-macos"]
    Mac --> Targets["x86_64-apple-darwin / aarch64-apple-darwin"]
    Mac --> Engine["screenpipe-engine"]
    Engine --> Symbols["Sentry debug-files upload"]
    Workflow --> Npm["publish-npm"]
    Workflow --> Github["GitHub release"]
```

Sources: [.github/workflows/release-cli.yml:12-25](), [.github/workflows/release-cli.yml:38-74](), [.github/workflows/release-cli.yml:76-84](), [.github/workflows/release-cli.yml:135-157]()

## Enterprise Windows Release

Enterprise Windows distribution is a separate release channel in this wiki’s release map. It complements the general desktop and CLI channels with organization-focused deployment. For workflow triggers, signing, packaging, and deployment details, see [Enterprise Windows Release](#6.3).

Sources: [.github/workflows/release-app.yml:8-30](), [.github/workflows/release-cli.yml:10-25]()

## Distribution Channels & Release Infrastructure

The release workflows connect platform builds to their respective distribution and operational services. The app workflow exposes Cloudflare R2-related release context in its header and identifies R2-based releases in its draft job; the CLI workflow sets up a shared R2 compile cache and uploads debug symbols to Sentry. For the infrastructure and channel inventory, see [Distribution Channels & Release Infrastructure](#6.4). [.github/workflows/release-app.yml:5-8]() [.github/workflows/release-app.yml:146-160]() [.github/workflows/release-cli.yml:98-107]() [.github/workflows/release-cli.yml:151-157]()

Sources: [.github/workflows/release-app.yml:5-8](), [.github/workflows/release-app.yml:146-160](), [.github/workflows/release-cli.yml:98-107](), [.github/workflows/release-cli.yml:151-157]()

## Release and validation relationship

Release workflows build and distribute artifacts; CI and integration workflows provide separate validation paths. The Rust CI workflow runs workspace tests on Ubuntu and has Windows-specific test jobs; E2E and Windows integration workflows are independently configured. See [CI/CD Pipeline](#7.4) for validation workflow details. [.github/workflows/ci.yml:9-23]() [.github/workflows/e2e-test.yml:5-18]() [.github/workflows/windows-integration-test.yml:5-15]()

Sources: [.github/workflows/ci.yml:9-23](), [.github/workflows/e2e-test.yml:5-18](), [.github/workflows/windows-integration-test.yml:5-15]()

---

