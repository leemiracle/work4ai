<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 18 CI/CD Pipeline · fetched 2026-11-16 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apple-meta.yml](.github/workflows/apple-meta.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/depsreview.yaml](.github/workflows/depsreview.yaml)
- [.github/workflows/discord.yml](.github/workflows/discord.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-entitlements-db.yml](.github/workflows/update-entitlements-db.yml)
- [.github/workflows/update-fcs-keys.yml](.github/workflows/update-fcs-keys.yml)
- [.github/workflows/webkit-meta.yml](.github/workflows/webkit-meta.yml)

</details>



The purpose of this page is to provide a complete overview of the GitHub Actions automation infrastructure used by the `ipsw` codebase. The project utilizes over 10 specialized workflows that handle continuous integration, multi-platform releases, container publishing, security auditing, and daily automated updates of firmware decryption keys, entitlements, and repository metadata.

For information about the underlying build system and GoReleaser configuration, see [Build and Release System](#17). For Docker-specific automation, see [Docker Deployment](#2.3).

## Pipeline Overview

The CI/CD system implements an automation strategy spanning development, release, and operational workflows. All workflows are defined in `.github/workflows/` and utilize runners across Ubuntu, macOS, and Windows.

### Workflow Orchestration

```mermaid
graph TD
    subgraph "CI & Quality"
        GO["go.yml<br/>(Build & Test)"]
        CODEQL["codeql.yml<br/>(Security Scan)"]
        DEPS["depsreview.yaml<br/>(License Check)"]
    end
    
    subgraph "Release & Distribution"
        REL["release.yml<br/>(GoReleaser)"]
        DOCKER["docker-image.yml<br/>(Registry Push)"]
    end
    
    subgraph "Data Automation"
        FCS["update-fcs-keys.yml<br/>(AEA Keys)"]
        ENT["update-entitlements-db.yml<br/>(Supabase)"]
        AMETA["apple-meta.yml<br/>(Git Tags)"]
        WMETA["webkit-meta.yml<br/>(WebKit Tags)"]
    end

    subgraph "Monitoring"
        DISC["discord.yml<br/>(WebKit/OSS Watch)"]
    end

    %% Triggers
    PUSH_MASTER["Push to master"] --> GO
    PR["Pull Request"] --> GO
    PR --> CODEQL
    PR --> DEPS
    TAG["Git Tag v*"] --> REL
    TAG --> DOCKER
    
    %% Scheduled
    CRON_30M["Every 30m"] --> DISC
    CRON_DAILY["Daily/2x Daily"] --> FCS
    CRON_DAILY --> ENT
    CRON_DAILY --> AMETA
    CRON_DAILY --> WMETA
```
Sources: [.github/workflows/go.yml:1-20](), [.github/workflows/release.yml:1-5](), [.github/workflows/discord.yml:3-13](), [.github/workflows/apple-meta.yml:3-5](), [.github/workflows/update-fcs-keys.yml:3-5](), [.github/workflows/update-entitlements-db.yml:3-5](), [.github/workflows/codeql.yml:14-17]()

### System to Code Mapping

This diagram illustrates how GitHub Action workflows map to specific CLI commands and internal modules.

```mermaid
graph LR
    subgraph "GitHubActionsSpace"
        W_FCS["update-fcs-keys.yml"]
        W_ENT["update-entitlements-db.yml"]
        W_DISC["discord.yml"]
        W_META["apple-meta.yml"]
    end

    subgraph "CodeEntitySpace"
        C_DL["ipsw_download_appledb"]
        C_DL_IPSW["ipsw_download_ipsw"]
        C_WATCH["ipsw_watch"]
        C_GIT["ipsw_download_git"]
        P_AEA["pkg/aea/data/fcs-keys.json"]
    end

    W_FCS -- "calls" --> C_DL
    W_FCS -- "updates" --> P_AEA
    W_ENT -- "calls" --> C_DL_IPSW
    W_DISC -- "calls" --> C_WATCH
    W_META -- "calls" --> C_GIT
```
Sources: [.github/workflows/update-fcs-keys.yml:46-50](), [.github/workflows/update-entitlements-db.yml:59-73](), [.github/workflows/discord.yml:35-41](), [.github/workflows/apple-meta.yml:35-35]()

## Continuous Integration Workflows

The primary CI workflow verifies code integrity across the supported platform matrix. It ensures that changes to the core logic do not break complex build requirements or system integrations.

For details, see [Continuous Integration Workflows](#18.1).

### Build and Test Matrix
The `go.yml` workflow triggers on pushes and pull requests affecting Go source files or build configurations [.github/workflows/go.yml:2-20](). It tests compatibility across `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/go.yml:51-55](). On Linux, it builds the `apfs-fuse` dependency to ensure filesystem mounting capabilities are validated [.github/workflows/go.yml:132-140]().

### Security and Quality Checks
- **CodeQL**: Automatically scans the Go codebase for vulnerabilities and semantic errors on every pull request and push to main [.github/workflows/codeql.yml:14-17]() using `github/codeql-action/analyze` [.github/workflows/codeql.yml:43]().
- **Dependency Review**: Scans pull requests for vulnerable dependencies and ensures compliance with allowed licenses like BSD, MIT, and Apache-2.0 [.github/workflows/depsreview.yaml:1-14]().

Sources: [.github/workflows/go.yml:2-55](), [.github/workflows/go.yml:132-140](), [.github/workflows/codeql.yml:14-43](), [.github/workflows/depsreview.yaml:1-14]()

## Release Automation

Release automation is tag-driven and handles cross-compiling the `ipsw` binary and publishing container images to container registries.

For details, see [Release Automation](#18.2).

### GoReleaser and Docker
The `release.yml` workflow executes `goreleaser` using platform-specific configurations such as `hack/goreleaser/linux.yml` [.github/workflows/release.yml:64-71](). It installs dependencies like `unicorn` and `libusb` to support specialized emulation and device features [.github/workflows/release.yml:38-49](). Docker images for both the CLI and the `ipswd` daemon are built and pushed to Docker Hub and GHCR upon tag creation [.github/workflows/docker-image.yml:45-71]().

Sources: [.github/workflows/release.yml:38-71](), [.github/workflows/docker-image.yml:45-71]()

## Automated Data Collection

Because Apple frequently updates firmware and security metadata, `ipsw` uses scheduled workflows to keep its internal databases and remote storage synchronized.

For details, see [Automated Data Collection](#18.3).

### Key and Entitlement Sync
- **FCS Keys**: The `update-fcs-keys.yml` workflow runs daily to probe for new iOS, macOS, and visionOS builds using `ipsw download appledb` [.github/workflows/update-fcs-keys.yml:32-61](). If new builds are detected via fingerprint comparison [.github/workflows/update-fcs-keys.yml:116-137](), it executes `make update_fcs_keys_release` to refresh the embedded key database [.github/workflows/update-fcs-keys.yml:140-146]().
- **Entitlements DB**: The `update-entitlements-db.yml` workflow runs daily at 19:00 UTC [.github/workflows/update-entitlements-db.yml:5](). It determines latest IPSW URLs via `ipsw dl ipsw --urls` [.github/workflows/update-entitlements-db.yml:59-73](), extracts components, and updates the database records.

Sources: [.github/workflows/update-fcs-keys.yml:32-146](), [.github/workflows/update-entitlements-db.yml:5-73]()

## Repository Monitoring and Notifications

The project maintains a high-frequency monitoring system to track changes in Apple's open-source repositories.

For details, see [Repository Monitoring and Notifications](#18.4).

### Discord Integration
The `discord.yml` workflow runs every 30 minutes [.github/workflows/discord.yml:10-12](). It uses the `ipsw watch` command to monitor the `WebKit/WebKit` repository for security patterns like "Lockdown Mode" or "Memory Tagging" [.github/workflows/discord.yml:35-41](). It also monitors `apple-oss-distributions/distribution-macOS` for new tags [.github/workflows/discord.yml:52-61]().

Sources: [.github/workflows/discord.yml:10-75]()

## Metadata Collection Workflows

These workflows maintain the `apple_meta` branch, which acts as a structured JSON index of Apple developer-facing metadata.

For details, see [Metadata Collection Workflows](#18.5).

- **AppleMETA/WebKitMETA**: These workflows run twice daily to execute `ipsw download git --json` [.github/workflows/apple-meta.yml:33-35](). They use the `jd` utility to patch and update `tag_links.json` and `webkit_tags.json` within the repository [.github/workflows/apple-meta.yml:41-44](), [.github/workflows/webkit-meta.yml:41-44]().

Sources: [.github/workflows/apple-meta.yml:33-44](), [.github/workflows/webkit-meta.yml:33-44]()

## Documentation Site Automation

The project documentation is automatically deployed to GitHub Pages to ensure that technical guides remain synchronized with codebase changes.

For details, see [Documentation Site](#19).

The `docs.yml` workflow triggers on pushes to the `master` branch that modify the `www/` directory [.github/workflows/docs.yml:4-9](). It uses `pnpm` to build the Docusaurus-based site and `actions/deploy-pages` to publish the resulting build artifacts [.github/workflows/docs.yml:36-64]().

Sources: [.github/workflows/docs.yml:4-64]()

---

