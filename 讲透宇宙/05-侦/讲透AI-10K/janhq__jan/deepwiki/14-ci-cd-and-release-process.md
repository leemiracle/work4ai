<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 14 CI/CD and Release Process · fetched 2026-11-19 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-engine-toolchain/action.yml](.github/actions/setup-engine-toolchain/action.yml)
- [.github/workflows/engine-build.yml](.github/workflows/engine-build.yml)
- [.github/workflows/jan-tauri-build-flatpak.yaml](.github/workflows/jan-tauri-build-flatpak.yaml)
- [.github/workflows/jan-tauri-build-nightly-external.yaml](.github/workflows/jan-tauri-build-nightly-external.yaml)
- [.github/workflows/jan-tauri-build-nightly.yaml](.github/workflows/jan-tauri-build-nightly.yaml)
- [.github/workflows/jan-tauri-build.yaml](.github/workflows/jan-tauri-build.yaml)
- [.github/workflows/template-tauri-build-linux-x64-external.yml](.github/workflows/template-tauri-build-linux-x64-external.yml)
- [.github/workflows/template-tauri-build-linux-x64-flatpak.yml](.github/workflows/template-tauri-build-linux-x64-flatpak.yml)
- [.github/workflows/template-tauri-build-linux-x64.yml](.github/workflows/template-tauri-build-linux-x64.yml)
- [.github/workflows/template-tauri-build-macos-external.yml](.github/workflows/template-tauri-build-macos-external.yml)
- [.github/workflows/template-tauri-build-macos.yml](.github/workflows/template-tauri-build-macos.yml)
- [.github/workflows/template-tauri-build-windows-arm64.yml](.github/workflows/template-tauri-build-windows-arm64.yml)
- [.github/workflows/template-tauri-build-windows-x64-external.yml](.github/workflows/template-tauri-build-windows-x64-external.yml)
- [.github/workflows/template-tauri-build-windows-x64.yml](.github/workflows/template-tauri-build-windows-x64.yml)
- [scripts/download-bin.mjs](scripts/download-bin.mjs)
- [src-tauri/build-utils/check-engine-toolchain.sh](src-tauri/build-utils/check-engine-toolchain.sh)
- [src-tauri/build-utils/sign-engine.sh](src-tauri/build-utils/sign-engine.sh)

</details>



This document provides an overview of Jan's automated build, test, and release pipeline powered by GitHub Actions and the Makefile-based build orchestration system. It summarizes the continuous integration workflows, multi-platform build processes, release channels, and distribution mechanisms.

For details on toolchain setup, parallelization, and caching strategies, see [Build Pipeline](#14.1). For information on release configurations and versioning, see [Release Channels](#14.2). For details on update manifests and distribution channels, see [Distribution](#14.3).

## Overview

Jan's CI/CD pipeline is built around GitHub Actions workflows that orchestrate the entire software lifecycle from code validation to artifact distribution. The system supports continuous testing across Windows, Linux, and macOS, multi-platform builds for desktop, and automated distribution to multiple channels.

### Release Pipeline Architecture

The following diagram illustrates the flow from code changes to distributed artifacts, mapping GitHub Actions workflows to the underlying build tools.

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["push to main"]
        PullRequest["pull_request"]
        TagPush["push tag v*"]
        Schedule["cron: 0 20 * * 1,2,3"]
    end
    
    subgraph "GitHub Actions Workflows"
        LinterTest["jan-linter-and-test.yml"]
        GetVersion["template-get-update-version.yml"]
        TauriBuildNightly["jan-tauri-build-nightly.yaml"]
        TauriBuildTag["jan-tauri-build.yaml"]
    end
    
    subgraph "Build Logic (Makefile & CLI)"
        MakeBuild["make build"]
        YarnTauri["yarn tauri build"]
        Ctoml["ctoml (version patching)"]
        Jq["jq (config patching)"]
    end
    
    subgraph "Artifacts & Distribution"
        S3["AWS S3 (delta.jan.ai)"]
        GitHubRel["GitHub Releases"]
        LatestJson["latest.json (Update Manifest)"]
    end
    
    PushMain --> LinterTest
    PullRequest --> LinterTest
    TagPush --> TauriBuildTag
    Schedule --> TauriBuildNightly
    
    TauriBuildTag --> GetVersion
    TauriBuildNightly --> GetVersion
    
    GetVersion --> MakeBuild
    MakeBuild --> YarnTauri
    YarnTauri --> Ctoml
    YarnTauri --> Jq
    
    Jq --> LatestJson
    YarnTauri --> GitHubRel
    YarnTauri --> S3
    LatestJson --> S3
```
Sources: [.github/workflows/jan-tauri-build-nightly.yaml:1-38](), [.github/workflows/jan-tauri-build.yaml:1-6](), [.github/workflows/template-tauri-build-windows-x64.yml:98-140](), [.github/workflows/template-tauri-build-linux-x64.yml:108-146]()

---

## 14.1. Build Pipeline

The build pipeline automates the validation, linting, unit testing, and packaging of Jan across multiple target architectures. Orchestrated via GitHub Actions workflows and the root `Makefile`, the system manages complex toolchain setups for local inference engines (such as `llama.cpp` with Vulkan, CUDA, or Metal backends) alongside frontend and Tauri backend compilation.

For full technical details on toolchain setup, parallelization, caching strategies, and platform-specific compilation steps, see [Build Pipeline](#14.1).

Sources: [Makefile:120-168](), [.github/workflows/jan-linter-and-test.yml:1-125](), [.github/workflows/engine-build.yml:1-55]()

---

## 14.2. Release Channels

Jan maintains three distinct release channels—`stable`, `nightly`, and `beta`—to balance stability and release velocity. Each channel uses specific versioning schemes, release drafting automation, icon branding, and dedicated update endpoints. Version numbers and metadata are dynamically patched across configuration files during the build phase using tools like `jq` and `ctoml`.

For details on channel configurations, version numbering schemes, and branding differences, see [Release Channels](#14.2).

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:4-5](), [.github/workflows/template-tauri-build-linux-x64.yml:151-170](), [.github/workflows/template-tauri-build-windows-x64.yml:80-84]()

---

## 14.3. Distribution

Compiled application artifacts are distributed through multiple channels including GitHub Releases, AWS S3 (`delta.jan.ai`), Microsoft Store, and Flathub. The distribution system compiles platform-specific installers (`.exe`, `.msi`, `.dmg`, `.deb`, `.AppImage`) and generates automated update manifests (`latest.json`) to power the built-in Tauri updater.

```mermaid
graph LR
    subgraph "Platform Outputs"
        Win["WIN_SIG / FILE_NAME"]
        Lin["APPIMAGE_SIG / APPIMAGE_FILE_NAME"]
        Mac["MAC_UNIVERSAL_SIG / TAR_NAME"]
    end
    
    subgraph "Manifest Creation"
        Template["src-tauri/latest.json.template"]
        JqProc["jq merge metadata"]
        Final["latest.json"]
    end
    
    Win --> JqProc
    Lin --> JqProc
    Mac --> JqProc
    Template --> JqProc
    JqProc --> Final
```

For details on artifact formats, publishing pipelines, and update manifests, see [Distribution](#14.3).

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:130-162](), [.github/workflows/template-tauri-build-windows-x64.yml:54-62](), [.github/workflows/template-tauri-build-linux-x64.yml:50-55](), [.github/workflows/template-tauri-build-macos.yml:54-62]()

---

