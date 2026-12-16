<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 9 Infrastructure and CI/CD · fetched 2026-11-16 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.fallowrc.json](.fallowrc.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [fallow-baselines/health.json](fallow-baselines/health.json)
- [packages/host-kit/package.json](packages/host-kit/package.json)
- [packages/host-kit/src/archive.fixtures.ts](packages/host-kit/src/archive.fixtures.ts)
- [packages/host-kit/src/internal/archive-extraction-tar.test.ts](packages/host-kit/src/internal/archive-extraction-tar.test.ts)
- [packages/host-kit/src/internal/archive-extraction-zip.test.ts](packages/host-kit/src/internal/archive-extraction-zip.test.ts)
- [packages/host-kit/src/internal/archive-extraction.test.ts](packages/host-kit/src/internal/archive-extraction.test.ts)
- [packages/platform-android/src/__tests__/emulator-lifecycle.test.ts](packages/platform-android/src/__tests__/emulator-lifecycle.test.ts)
- [packages/platform-android/src/emulator-lifecycle.ts](packages/platform-android/src/emulator-lifecycle.ts)
- [packages/platform-apple/src/core/__tests__/install-artifact.test.ts](packages/platform-apple/src/core/__tests__/install-artifact.test.ts)
- [packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts](packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts](packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-files.test.ts](packages/platform-apple/src/core/__tests__/physical-device-files.test.ts)
- [packages/platform-apple/src/core/config.ts](packages/platform-apple/src/core/config.ts)
- [packages/platform-apple/src/core/physical-device-coredevice.ts](packages/platform-apple/src/core/physical-device-coredevice.ts)
- [packages/platform-apple/src/os/macos/host-provider.test.ts](packages/platform-apple/src/os/macos/host-provider.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts)
- [packages/platform-linux/src/__tests__/snapshot.test.ts](packages/platform-linux/src/__tests__/snapshot.test.ts)
- [scripts/coverage-crap/model.test.ts](scripts/coverage-crap/model.test.ts)
- [scripts/coverage-crap/model.ts](scripts/coverage-crap/model.ts)
- [scripts/coverage-crap/run.test.ts](scripts/coverage-crap/run.test.ts)
- [scripts/coverage-crap/run.ts](scripts/coverage-crap/run.ts)
- [scripts/coverage-crap/stamp.test.ts](scripts/coverage-crap/stamp.test.ts)
- [scripts/coverage-crap/stamp.ts](scripts/coverage-crap/stamp.ts)
- [scripts/lib/repo-path.test.ts](scripts/lib/repo-path.test.ts)
- [scripts/lib/repo-path.ts](scripts/lib/repo-path.ts)
- [scripts/vitest-coverage-run-stamp-reporter.test.ts](scripts/vitest-coverage-run-stamp-reporter.test.ts)
- [scripts/vitest-coverage-run-stamp-reporter.ts](scripts/vitest-coverage-run-stamp-reporter.ts)
- [src/commands/schema/cli-help-overview.ts](src/commands/schema/cli-help-overview.ts)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `agent-device` infrastructure encompasses a multi-platform build system, a comprehensive GitHub Actions CI suite, architecture governance tooling, and specialized release pipelines. The system is designed to handle the complexity of cross-platform automation, involving TypeScript, Swift (iOS/macOS), and Java/Kotlin (Android) components.

For details, see [Build System and Tooling](#9.1), [Architecture Governance and Static Analysis](#9.2), [CI Workflows and Release Pipelines](#9.3), and [Testing Strategy and Integration Tests](#9.4).

---

## Build System and Tooling

The codebase utilizes `pnpm` workspaces for dependency management and `tsdown` for high-performance TypeScript compilation [CONTRIBUTING.md:17-19](). The build configuration defines multiple entry points for the CLI, Daemon, and various utility workers [tsdown.config.ts:94-117](). 

Native helpers and automated test bundles—such as XCTest runner components and Android helper APKs—are compiled using specialized shell scripts and package commands that interface with host native toolchains.

For details, see [Build System and Tooling](#9.1).

Sources: [CONTRIBUTING.md:17-19](), [tsdown.config.ts:94-117]()

---

## Architecture Governance and Static Analysis

To maintain architectural integrity and code quality, the infrastructure includes rigorous static analysis tools and governance ratchets:
- **Layering Guards**: Automated checks enforcing package boundaries, zone definitions, and ownership rules [.github/workflows/ci.yml:91-116]().
- **Fallow Audit**: Dead-code analysis configured via `.fallowrc.json` to track unused exports and maintain code hygiene [.fallowrc.json:3-48]().
- **Coverage-CRAP Gating**: Dynamic analysis scripts combining Istanbul coverage reports with Fallow complexity metrics to block PRs introducing untested, complex code [scripts/coverage-crap/run.ts:1-15](), [scripts/coverage-crap/stamp.ts:1-20]().

For details, see [Architecture Governance and Static Analysis](#9.2).

Sources: [.github/workflows/ci.yml:91-116](), [.fallowrc.json:3-48](), [scripts/coverage-crap/run.ts:1-15](), [scripts/coverage-crap/stamp.ts:1-20]()

---

## CI Workflows and Release Pipelines

The project employs a robust GitHub Actions strategy that shards testing across different operating systems, alongside release workflows that handle npm publishing and native binary packaging [CONTRIBUTING.md:86-112]().

### Infrastructure to Code Mapping: CI Execution

The following diagram shows how GitHub Action workflows map to underlying TypeScript entry points and build scripts.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CIWorkflow["GitHub CI Workflow"]
    IosWorkflow["iOS Runner Pipeline"]
    AndroidWorkflow["Android Helper Pipeline"]
  end

  subgraph "CodeEntitySpace"
    CliBin["src/bin.ts (runCli)"]
    BuildScript["tsdown.config.ts"]
    XcuitestScript["scripts/package-ios-simulator-runner.sh"]
    AndroidPkg["pnpm package:android-snapshot-helper:npm"]
  end

  CIWorkflow -->|"executes"| CliBin
  IosWorkflow -->|"calls"| XcuitestScript
  AndroidWorkflow -->|"calls"| AndroidPkg
  CliBin -.->|"compiled by"| BuildScript
```
Sources: [.github/workflows/ci.yml:1-151](), [tsdown.config.ts:94-117]()

### Infrastructure to Code Mapping: Release Pipeline

This diagram illustrates the flow from a GitHub Release event to the packaging of native platform helpers.

```mermaid
graph LR
  subgraph "TriggerSpace"
    ReleaseEvent["GitHub Release Published"]
  end

  subgraph "AutomationSpace"
    Workflow["release-ios-runner.yml"]
    PackageScript["scripts/package-ios-simulator-runner.sh"]
  end

  subgraph "ArtifactSpace"
    RunnerZip["AgentDeviceRunner.zip"]
    ManifestJson["manifest.json"]
  end

  ReleaseEvent -->|"triggers"| Workflow
  Workflow -->|"invokes"| PackageScript
  PackageScript -->|"produces"| RunnerZip
  PackageScript -->|"produces"| ManifestJson
```
Sources: [CONTRIBUTING.md:86-112]()

For details, see [CI Workflows and Release Pipelines](#9.3).

---

## Testing Strategy and Integration Tests

The testing suite is structured around Vitest projects, hermetic environment setups, and provider-backed scenarios [fallow-baselines/health.json:1-123](). It includes `check:affected` dependency routing, live-device E2E harnesses, and mutation testing configurations.

For details, see [Testing Strategy and Integration Tests](#9.4).

Sources: [fallow-baselines/health.json:1-123]()

---

