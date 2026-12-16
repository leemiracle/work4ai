<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 8 Build & Release · fetched 2026-11-19 -->

# Build & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/git-owner/owner.py](.github/actions/git-owner/owner.py)
- [.github/actions/postgres-conformance/action.yml](.github/actions/postgres-conformance/action.yml)
- [.github/actions/setup-node-env/action.yml](.github/actions/setup-node-env/action.yml)
- [.github/workflows/android-store-release.yml](.github/workflows/android-store-release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ios-release-e2e.yml](.github/workflows/ios-release-e2e.yml)
- [.github/workflows/ios-store-release.yml](.github/workflows/ios-store-release.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/postgres-conformance-weekly.yml](.github/workflows/postgres-conformance-weekly.yml)
- [apps/android/VERSIONING.md](apps/android/VERSIONING.md)
- [apps/android/fastlane/Fastfile](apps/android/fastlane/Fastfile)
- [apps/android/scripts/build-release-artifacts.ts](apps/android/scripts/build-release-artifacts.ts)
- [apps/ios/VERSIONING.md](apps/ios/VERSIONING.md)
- [apps/ios/fastlane/Fastfile](apps/ios/fastlane/Fastfile)
- [apps/ios/fastlane/SETUP.md](apps/ios/fastlane/SETUP.md)
- [apps/ios/fastlane/watch_runtime_admission.rb](apps/ios/fastlane/watch_runtime_admission.rb)
- [config/test-lines-allocations/android-root-admission.txt](config/test-lines-allocations/android-root-admission.txt)
- [config/test-lines-allocations/ios-release-source-packages.txt](config/test-lines-allocations/ios-release-source-packages.txt)
- [config/test-lines-allocations/ios-screenshot-headroom.txt](config/test-lines-allocations/ios-screenshot-headroom.txt)
- [config/test-lines-allocations/ios-screenshot-host-indexing.txt](config/test-lines-allocations/ios-screenshot-host-indexing.txt)
- [config/test-lines-allocations/ios-watch-runtime-admission.txt](config/test-lines-allocations/ios-watch-runtime-admission.txt)
- [config/test-lines-allocations/ios-watch-runtime-deleting.txt](config/test-lines-allocations/ios-watch-runtime-deleting.txt)
- [config/test-lines-allocations/mobile-release-history.txt](config/test-lines-allocations/mobile-release-history.txt)
- [docs/ci.md](docs/ci.md)
- [docs/ci/runners.md](docs/ci/runners.md)
- [docs/plugins/sdk-migration/removed-surfaces.md](docs/plugins/sdk-migration/removed-surfaces.md)
- [docs/plugins/sdk-subpaths.md](docs/plugins/sdk-subpaths.md)
- [docs/plugins/sdk-testing.md](docs/plugins/sdk-testing.md)
- [extensions/acpx/package.json](extensions/acpx/package.json)
- [extensions/codex/package.json](extensions/codex/package.json)
- [extensions/cua-computer/package.json](extensions/cua-computer/package.json)
- [extensions/file-transfer/package.json](extensions/file-transfer/package.json)
- [extensions/llama-cpp/package.json](extensions/llama-cpp/package.json)
- [extensions/matrix/package.json](extensions/matrix/package.json)
- [extensions/memory-core/package.json](extensions/memory-core/package.json)
- [extensions/migrate-claude/package.json](extensions/migrate-claude/package.json)
- [extensions/openshell/package.json](extensions/openshell/package.json)
- [extensions/qa-lab/package.json](extensions/qa-lab/package.json)
- [extensions/signal/package.json](extensions/signal/package.json)
- [extensions/tsconfig.package-boundary.paths.json](extensions/tsconfig.package-boundary.paths.json)
- [extensions/xai/tsconfig.json](extensions/xai/tsconfig.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/android-native-tls-trust.sh](scripts/android-native-tls-trust.sh)
- [scripts/bench-android-release-history.mts](scripts/bench-android-release-history.mts)
- [scripts/ci-build-manifest.mjs](scripts/ci-build-manifest.mjs)
- [scripts/github/labeler-labels.d.mts](scripts/github/labeler-labels.d.mts)
- [scripts/github/labeler-labels.mjs](scripts/github/labeler-labels.mjs)
- [scripts/ios-release-e2e.ts](scripts/ios-release-e2e.ts)
- [scripts/ios-resource-timeline.mjs](scripts/ios-resource-timeline.mjs)
- [scripts/lib/ios-release-e2e-native.ts](scripts/lib/ios-release-e2e-native.ts)
- [scripts/lib/ios-simulator-headroom.ts](scripts/lib/ios-simulator-headroom.ts)
- [scripts/lib/mobile-release-notes.ts](scripts/lib/mobile-release-notes.ts)
- [scripts/lib/plugin-sdk-entries.mts](scripts/lib/plugin-sdk-entries.mts)
- [scripts/lib/plugin-sdk-entrypoints.json](scripts/lib/plugin-sdk-entrypoints.json)
- [scripts/lib/plugin-sdk-private-local-only-subpaths.json](scripts/lib/plugin-sdk-private-local-only-subpaths.json)
- [scripts/mobile-release.mjs](scripts/mobile-release.mjs)
- [scripts/perf/ci-preflight-checkout-measure.mjs](scripts/perf/ci-preflight-checkout-measure.mjs)
- [src/infra/package-dist-inventory.ts](src/infra/package-dist-inventory.ts)
- [src/infra/package-local-overrides-capture.ts](src/infra/package-local-overrides-capture.ts)
- [test/scripts/android-access-workflow.test.ts](test/scripts/android-access-workflow.test.ts)
- [test/scripts/android-release-artifacts.test.ts](test/scripts/android-release-artifacts.test.ts)
- [test/scripts/ci-webkit-selection.test.ts](test/scripts/ci-webkit-selection.test.ts)
- [test/scripts/ci-workflow-guards.test.ts](test/scripts/ci-workflow-guards.test.ts)
- [test/scripts/ci-workflow-planning.test.ts](test/scripts/ci-workflow-planning.test.ts)
- [test/scripts/ios-release-e2e.test.ts](test/scripts/ios-release-e2e.test.ts)
- [test/scripts/ios-release-fastlane-gates.test.ts](test/scripts/ios-release-fastlane-gates.test.ts)
- [test/scripts/ios-resource-timeline.test.ts](test/scripts/ios-resource-timeline.test.ts)
- [test/scripts/ios-simulator-headroom.test.ts](test/scripts/ios-simulator-headroom.test.ts)
- [test/scripts/labeler-label-cap.test.ts](test/scripts/labeler-label-cap.test.ts)
- [test/scripts/mobile-release-ci.test.ts](test/scripts/mobile-release-ci.test.ts)
- [test/scripts/mobile-release-notes.test.ts](test/scripts/mobile-release-notes.test.ts)
- [test/scripts/mobile-release.test.ts](test/scripts/mobile-release.test.ts)
- [test/scripts/mobile-store-release-routing.test.ts](test/scripts/mobile-store-release-routing.test.ts)
- [test/scripts/setup-node-env-transform-cache.test.ts](test/scripts/setup-node-env-transform-cache.test.ts)
- [test/vitest-performance-config.test.ts](test/vitest-performance-config.test.ts)
- [test/vitest/vitest.performance-config.ts](test/vitest/vitest.performance-config.ts)
- [ui/src/lib/solid-bridge-view.tsx](ui/src/lib/solid-bridge-view.tsx)
- [ui/src/lib/solid-bridge.ts](ui/src/lib/solid-bridge.ts)

</details>



This page documents OpenClaw's multi-platform build system, continuous integration and delivery (CI/CD) infrastructure, and release processes. It offers a high-level perspective on building TypeScript into distributable JavaScript, producing native iOS/macOS/Android/Linux apps, validating builds through CI pipelines, and publishing releases to npm, Docker registries, and app distribution platforms.

For development workflows and local environment setup, refer to [Development](#9).

---

## Purpose and Scope

OpenClaw builds and releases software artifacts across multiple platforms and channels to support diverse deployment targets and end-user environments:

- **Node.js package** (`openclaw` on npm): Contains the CLI and Gateway server runtime [package.json:22-24]().
- **Docker images** on GitHub Container Registry (GHCR): For server deployments with multi-architecture support [test/scripts/package-acceptance-workflow.test.ts:45-46]().
- **macOS app**: Menubar application featuring Sparkle-based auto-update functionality [.github/workflows/ci.yml:101-101]().
- **iOS/watchOS apps**: Native mobile and wearable clients [.github/workflows/ci.yml:128-128]().
- **Android app**: Native Android client delivered via APK/AAB [.github/workflows/ci.yml:102-102]().
- **Linux app**: Tauri-based companion app with system tray and canvas support [.github/workflows/ci.yml:130-130]().

The build system fulfills key roles:
1. Compile TypeScript source into optimized JavaScript bundles for Node.js and Docker runtimes using `tsdown` [tsdown.config.ts:1-5]().
2. Generate native app binaries for iOS/macOS and Android [.github/workflows/ci.yml:123-130]().
3. Validate build and release artifacts before publication using comprehensive smoke tests [.github/workflows/openclaw-release-checks.yml:1-3]().
4. Support incremental CI builds with intelligent code scope detection to reduce cycle times via `preflight` [.github/workflows/ci.yml:80-128]().

Sources: [package.json:22-24](), [test/scripts/package-acceptance-workflow.test.ts:45-46](), [.github/workflows/ci.yml:80-130](), [tsdown.config.ts:1-5](), [.github/workflows/openclaw-release-checks.yml:1-3]()

---

## 8.1 Multi-Platform Build System

OpenClaw utilizes tailored build toolchains per platform, all coordinated under a `pnpm` workspace [pnpm-workspace.yaml:1-8](). The Node.js build is orchestrated by `tsdown` [tsdown.config.ts:1-5](), while native platforms utilize ecosystem tools like XcodeGen for iOS/macOS and Gradle for Android [test/scripts/ci-workflow-guards.test.ts:39-39](). For Linux, Tauri and Cargo manage the Rust-based backend and frontend bundling.

The build system handles tsdown builds, build-all orchestration, declaration writers, Bun standalone bundles, worker/extension boundary artifacts, knip dead-code configuration, and dependency pinning/patches [tsdown.config.ts:1-42]().

**Diagram: Build Flow from Source to Artifacts**
```mermaid
graph TB
    subgraph "Source_Files" ["Source Files"]
        TS["src/index.ts"]
        Swift["apps/ios-macos/*.swift"]
        Kotlin["apps/android/*.kt"]
        Rust["apps/linux/src-tauri/*.rs"]
    end
    
    subgraph "Build_Pipeline" ["Build Pipeline"]
        TSDown["tsdown.config.ts (Node.js Build)"]
        XcodeGen["XcodeGen (iOS/macOS)"]
        Gradle["Gradle (Android)"]
        Tauri["Tauri/Cargo (Linux)"]
    end
    
    subgraph "Artifacts" ["Artifacts"]
        DistMain["dist/ (npm)"]
        AppBundle[".app / .ipa"]
        APK[".apk / .aab"]
        AppImage["AppImage / .deb"]
    end
    
    TS --> TSDown
    Swift --> XcodeGen
    Kotlin --> Gradle
    Rust --> Tauri
    
    TSDown --> DistMain
    XcodeGen --> AppBundle
    Gradle --> APK
    Tauri --> AppImage
```
Sources: [tsdown.config.ts:1-42](), [.github/workflows/ci.yml:123-130](), [scripts/ci-changed-scope.mjs:53-53](), [test/scripts/ci-workflow-guards.test.ts:39-39]()

For details, see [Multi-Platform Build System](#8.1).

---

## 8.2 CI/CD Pipeline

OpenClaw leverages GitHub Actions workflows integrated with custom scripts to maintain code quality and release readiness. The pipeline implements preflight scope detection via `scripts/ci-changed-scope.mjs` to bypass unmodified verification lanes, and shard planning via `scripts/lib/ci-node-test-plan.mts` to distribute Vitest workloads across runners [.github/workflows/ci.yml:77-128]().

Runners execute within isolated or Blacksmith-hosted environments supported by caching actions [.github/actions/setup-node-env/action.yml:120-137](). Workflows enforce PR guardrails, git-owner checkouts, and triage automation. Performance workflows monitor and prevent performance regressions [test/scripts/package-acceptance-workflow.test.ts:76-76]().

**Diagram: High-Level CI/CD Pipeline**
```mermaid
graph TB
    subgraph "Preflight_Phase" ["Preflight (.github/workflows/ci.yml)"]
        Scope["scripts/ci-changed-scope.mjs"]
    end

    subgraph "Verification_Phase" ["Verification (Parallel)"]
        Fast["security-fast"]
        NodeTests["scripts/lib/ci-node-test-plan.mts"]
        Native["macos-swift / android-job"]
        Performance["openclaw-performance.yml"]
    end

    subgraph "Release_Validation" ["Release Validation"]
        FullVal[".github/workflows/full-release-validation.yml"]
        LiveChecks[".github/workflows/openclaw-live-and-e2e-checks-reusable.yml"]
    end

    Scope --> Fast
    Scope --> NodeTests
    Scope --> Native
    Scope --> Performance
    NodeTests --> FullVal
    FullVal --> LiveChecks
```
Sources: [.github/workflows/ci.yml:77-128](), [.github/workflows/full-release-validation.yml:1-10](), [scripts/lib/ci-node-test-plan.mts:1-10](), [.github/actions/setup-node-env/action.yml:120-137](), [test/scripts/package-acceptance-workflow.test.ts:76-76]()

For details, see [CI/CD Pipeline](#8.2).

---

## 8.3 Release Process

OpenClaw follows Calendar Versioning (CalVer) across multiple user-facing update channels [apps/ios/VERSIONING.md:20-20](). Releases are governed by a state machine validated through Full Release Validation workflows before publication [.github/workflows/full-release-validation.yml:1-10]().

Publication tasks are managed via GitHub Actions release workflows and related scripts, handling npm distribution, ClawHub registration, multi-architecture Docker container builds on GHCR, and downstream native app releases [apps/ios/VERSIONING.md:45-55]().

**Diagram: Release Process Overview**
```mermaid
graph TD
    A[CalVer Versioning] --> B{Full Release Validation};
    B --> C{Publication Decision};
    C -- "npm/ClawHub" --> D[openclaw-release-publish.yml];
    C -- "Docker" --> D;
    C -- "Native Apps" --> E[Platform-Specific Releases];
    D --> F[CHANGELOG Records];
    D --> G[Install Smoke Tests];
    E --> F;
    E --> G;
    G --> H[Release Complete];

    subgraph "Validation Details"
        B -- "scripts/full-release-validation-at-sha.mjs" --> B_Detail[Validation State Machine];
    end

    subgraph "Publication Details"
        D -- "scripts/lib/release-publish-children.sh" --> D_Children[Child Dispatch/Approval];
        D_Children -- "plugin-clawhub-release.yml" --> ClawHub[ClawHub Publication];
        D_Children -- "plugin-npm-release.yml" --> Npm[npm Publication];
    end
```
Sources: [apps/ios/VERSIONING.md:20-55](), [.github/workflows/full-release-validation.yml:1-10](), [test/scripts/package-acceptance-workflow.test.ts:24-24]()

For details, see [Release Process](#8.3).

---

## 8.4 Testing Strategy

Testing is structured around Vitest projects and sharded execution pipelines [scripts/lib/ci-node-test-plan.mts:1-10](). The `test-projects.test-support.mts` script provides helpers for test-project planning, including building Vitest run plans and resolving changed test targets [test/scripts/ci-workflow-planning.test.ts:38-38](). End-to-end smoke testing, upgrade-survivor verification, and containerized regression suites validate packaging integrity across environments [.github/workflows/openclaw-live-and-e2e-checks-reusable.yml:1-30]().

For details, see [Testing Strategy](#8.4).

Sources: [scripts/lib/ci-node-test-plan.mts:1-10](), [.github/workflows/openclaw-live-and-e2e-checks-reusable.yml:1-30](), [test/scripts/package-acceptance-workflow.test.ts:21-40](), [test/scripts/ci-workflow-planning.test.ts:38-38]()

---

## 8.5 QA Lab & Scenario Packs

The QA Lab subsystem provides integrated validation using mock AI provider servers (OpenAI/Anthropic), repository-backed scenario packs under `./qa`, and maturity scores [test/scripts/package-acceptance-workflow.test.ts:123-123](). Live credential leasing is coordinated through the Convex credential broker to securely execute multi-platform messaging integration tests [test/scripts/package-acceptance-workflow.test.ts:123-123]().

For details, see [QA Lab & Scenario Packs](#8.5).

Sources: [test/scripts/package-acceptance-workflow.test.ts:123-123]()

---

# Bridging Natural Language to Code Entities

**Diagram: CI/CD Logic Mapping to Code Entities**
```mermaid
flowchart TB
  subgraph "Natural_Language_Space" ["Natural Language Space"]
    NL_Scope["Scope Detection"]
    NL_I18N["I18N Inventory"]
    NL_Sharding["Test Sharding"]
    NL_Guards["Workflow Guards"]
    NL_BuildOrchestration["Build Orchestration"]
    NL_DeclarationWriters["Declaration Writers"]
    NL_ValidationPolicy["Validation Policy Engine"]
  end

  subgraph "Code_Entity_Space" ["Code Entity Space"]
    ScopeScript["scripts/ci-changed-scope.mjs"]
    I18NScript["scripts/native-i18n-locales.ts"]
    ShardingLogic["scripts/lib/ci-node-test-plan.mts"]
    GuardsTest["test/scripts/ci-workflow-guards.test.ts"]
    BuildAllScript["scripts/build-all.mts"]
    PrepareBoundaryArtifacts["scripts/prepare-extension-package-boundary-artifacts.mts"]
    ValidationPolicy["scripts/full-release-validation-policy.mjs"]
  end

  NL_Scope --> ScopeScript
  NL_I18N --> I18NScript
  NL_Sharding --> ShardingLogic
  NL_Guards --> GuardsTest
  NL_BuildOrchestration --> BuildAllScript
  NL_DeclarationWriters --> PrepareBoundaryArtifacts
  NL_ValidationPolicy --> ValidationPolicy
```
Sources: [scripts/ci-changed-scope.mjs:1-8](), [test/scripts/ci-workflow-guards.test.ts:32-32](), [scripts/lib/ci-node-test-plan.mts:5-10](), [scripts/build-all.mts:1-3](), [scripts/prepare-extension-package-boundary-artifacts.mts:1-3](), [scripts/full-release-validation-policy.mjs:1-10]()

---

**Diagram: Release Workflow Mapping to Code Entities**
```mermaid
flowchart LR
  subgraph "Pipeline_Entities" ["Pipeline Entities"]
    RelChecks[".github/workflows/openclaw-release-checks.yml"]
    RelPublish[".github/workflows/openclaw-release-publish.yml"]
    FullVal[".github/workflows/full-release-validation.yml"]
    PackageAcceptance[".github/workflows/package-acceptance.yml"]
    PluginNPMRelease[".github/workflows/plugin-npm-release.yml"]
    PluginClawHubRelease[".github/workflows/plugin-clawhub-release.yml"]
  end

  subgraph "Release_Artifacts" ["Release Artifacts"]
    NPM_Pkg["npm publish"]
    Docker_Img["GHCR Multi-arch Image"]
    ClawHub_Reg["ClawHub Registry"]
    BuildAllCache["Build-All Cache"]
    VitestCache["Vitest Cache"]
  end

  FullVal -- "Triggers" --> RelChecks
  RelChecks -- "Validates" --> PackageAcceptance
  RelPublish -- "Publishes" --> NPM_Pkg
  RelPublish -- "Generates" --> Docker_Img
  PluginNPMRelease -- "Publishes" --> NPM_Pkg
  PluginClawHubRelease -- "Publishes" --> ClawHub_Reg
  RelPublish -- "Coordinates" --> BuildAllCache
  RelPublish -- "Coordinates" --> VitestCache
```
Sources: [.github/workflows/openclaw-release-checks.yml:1-35](), [.github/workflows/openclaw-release-publish.yml:1-35](), [.github/workflows/full-release-validation.yml:1-10](), [.github/workflows/plugin-npm-release.yml:1-35](), [.github/workflows/plugin-clawhub-release.yml:1-35]()

---

- [Multi-Platform Build System](#8.1)
- [CI/CD Pipeline](#8.2)
- [Release Process](#8.3)
- [Testing Strategy](#8.4)
- [QA Lab & Scenario Packs](#8.5)

Sources: [.github/workflows/ci.yml:1-130](), [apps/ios/VERSIONING.md:1-50](), [test/scripts/package-acceptance-workflow.test.ts:1-117](), [.github/workflows/full-release-validation.yml:1-170]()

---

