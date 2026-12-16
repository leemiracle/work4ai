<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 10 Development and CI · fetched 2026-11-12 -->

# Development and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- .github/scripts/unpublished-crates.sh
- .github/workflows/action-on-PR-labeled.yml
- .github/workflows/ci-comment-failures.yml
- .github/workflows/ci.yml
- .github/workflows/dependencies.yml
- .github/workflows/docs.yml
- .github/workflows/example-run-report.yml
- .github/workflows/example-run.yml
- .github/workflows/post-release.yml
- .github/workflows/release.yml
- .github/workflows/security-static-analysis.yml
- .github/workflows/send-screenshots-to-pixeleagle.yml
- .github/workflows/update-caches.yml
- .github/workflows/validation-jobs.yml
- .github/workflows/welcome.yml

</details>



This document describes Bevy's continuous integration and development infrastructure, including GitHub Actions workflows, testing strategies, cache management, and automated tooling. This covers the technical implementation of CI/CD pipelines, validation jobs, and developer feedback systems.

For information about the project structure and feature flags, see [Project Structure and Features](#1.1).

## Overview

Bevy's CI/CD infrastructure is implemented using GitHub Actions workflows located in `.github/workflows/`, with a custom CI tool located at `tools/ci/` that encapsulates common test and lint commands [[.github/workflows/ci.yml:56](), [.github/workflows/ci.yml:90]()]. The system is designed to:

- Validate code changes across multiple platforms (Linux, macOS, Windows) [[.github/workflows/ci.yml:29-30]()]
- Test against multiple Rust toolchains (stable, nightly, MSRV) [[.github/workflows/update-caches.yml:50-66]()]
- Verify compilation for diverse targets (WASM, no_std, mobile platforms) [[.github/workflows/validation-jobs.yml:54](), [.github/workflows/validation-jobs.yml:92](), [.github/workflows/validation-jobs.yml:114](), [.github/workflows/ci.yml:158]()]
- Run visual regression tests using Pixel Eagle [[.github/workflows/example-run.yml:88-96](), [.github/workflows/example-run.yml:101-102]()]
- Provide automated feedback to pull request authors [[.github/workflows/example-run-report.yml:118-127]()].
- Manage build caches to optimize CI performance [[.github/workflows/update-caches.yml:134-143]()].
- Deploy documentation automatically [[.github/workflows/docs.yml:96-98]()].

The CI system uses a hierarchical caching strategy that builds and maintains caches daily to ensure fast feedback on pull requests [[.github/workflows/update-caches.yml:10-16]()].

Sources: [.github/workflows/ci.yml](), [.github/workflows/update-caches.yml](), [.github/workflows/validation-jobs.yml]()

## CI/CD Pipeline

For detailed documentation on GitHub Actions workflows, core CI jobs, and cache management strategies, see [CI/CD Pipeline](#10.1).

The main `ci.yml` workflow triggers on pull requests, merge groups, and pushes to release branches [[.github/workflows/ci.yml:6-11]()]. It orchestrates parallel jobs for building, testing, linting, and validation. Validation jobs run primarily in merge groups to reduce CI load on individual PRs while ensuring comprehensive pre-merge verification [[.github/workflows/validation-jobs.yml:28](), [.github/workflows/validation-jobs.yml:60](), [.github/workflows/validation-jobs.yml:104]()].

Title: Bevy CI/CD Trigger and Job Flow
```mermaid
graph TB
    subgraph "Trigger_Events"
        PR["Pull Request"] --> Build["Build Job"]
        MergeGroup["Merge Group"] --> BuildIOS["Build iOS"]
        PushMain["Push to main"] --> DeployDocs["Deploy Docs"]
        Schedule["Scheduled"] --> BuildCaches["Build Caches"]
    end
    
    subgraph "Core_CI_Workflow"
        Build --> CheckCompiles["Check Compiles"]
        CILints["CI Lints"] --> CheckCompiles
        Miri["Miri Job"]
        CheckCompilesNoStd["Check Compiles No Std"]
    end
    
    subgraph "Validation_Jobs"
        BuildIOS --> ValidationIOS["iOS Validation"]
        BuildAndroid["Build Android"] --> ValidationAndroid["Android Validation"]
        RunWASM["Run WASM Examples"] --> ValidationWASM["WASM Validation"]
        CheckUnusedDeps["Check Unused Dependencies"]
    end
    
    subgraph "Example_Testing"
        RunMacOS["Run MacOS Examples"] --> PixelEagle["Pixel Eagle"]
        RunLinux["Run Linux Examples"] --> PixelEagle
        PixelEagle --> ExampleRunReport["Example Run Report"]
    end

    Build --> RunMacOS
    BuildIOS --> ValidationIOS
    BuildAndroid --> ValidationAndroid
    RunWASM --> ValidationWASM
```

Title: Mapping CI Workflows to Code and Configuration Entities
```mermaid
graph LR
    subgraph "Natural_Language_Pipelines"
        CIWorkflow["Main CI Workflow"] -->|invokes| CIJob["Cargo Run CI Tool"]
        CacheWorkflow["Cache Update Workflow"] -->|restores| ActionCache["Actions Cache"]
        ValidationJob["iOS Validation Job"] -->|builds| MobileExample["Mobile Example"]
    end

    subgraph "Code_Entity_Space"
        CIWorkflow -.-> workflow_ci[".github/workflows/ci.yml"]
        CacheWorkflow -.-> workflow_caches[".github/workflows/update-caches.yml"]
        ValidationJob -.-> workflow_validation[".github/workflows/validation-jobs.yml"]
        CIJob -.-> tools_ci_main["tools/ci/src/main.rs"]
        MobileExample -.-> mobile_dir["examples/mobile/"]
    end
```

Sources: [.github/workflows/ci.yml:1-182](), [.github/workflows/validation-jobs.yml:1-197](), [.github/workflows/update-caches.yml:1-183]()

## Testing and Validation

For detailed documentation on validation workflows, Pixel Eagle visual regression, ambiguity detection, compile-fail tests, and benchmark configurations, see [Testing and Validation](#10.2).

Bevy validates mobile, web, and desktop support through specialized integration and validation jobs, alongside visual regression testing via Pixel Eagle [[.github/workflows/example-run.yml:24](), [.github/workflows/example-run.yml:99]()]. Examples capture screenshots using the `bevy_ci_testing` feature [[.github/workflows/example-run.yml:55]()], which are then compared against the `main` branch to catch unintended graphical regressions.

Title: Mapping Testing and Validation to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Testing"
        VisualRegression["Visual Regression Testing"] -->|uploads| PixelEagleAPI["Pixel Eagle API Client"]
        CiTesting["CI Testing Feature"] -->|captures| ScreenshotOutput["Screenshot Output"]
    end

    subgraph "Code_Entity_Space"
        VisualRegression -.-> pixeleagle_yml[".github/workflows/send-screenshots-to-pixeleagle.yml"]
        CiTesting -.-> example_run_yml[".github/workflows/example-run.yml"]
        ScreenshotOutput -.-> example_run_report[".github/workflows/example-run-report.yml"]
    end
```

Sources: [.github/workflows/validation-jobs.yml](), [.github/workflows/example-run.yml](), [.github/workflows/send-screenshots-to-pixeleagle.yml]()

## Development Tools

For detailed documentation on `tools/ci`, the example showcase runner, WASM build tooling, templated page generation, and macro utilities, see [Development Tools](#10.3).

The codebase includes dedicated helper tools located in `tools/` that standardize building, testing, and documentation tasks across developer machines and CI runners.

Title: Mapping Development Tools to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Systems"
        CITool["CI Runner"] -->|executes| CargoTest["cargo test"]
        CITool -->|executes| CargoClippy["cargo clippy"]
        Showcase["Example Showcase Runner"] -->|runs| BevyCiTesting["bevy_ci_testing feature"]
        WasmBuilder["WASM Build Tooling"] -->|compiles| WasmRunner["WASM Runner"]
    end

    subgraph "Code_Entity_Space"
        CITool -.-> tools_ci["tools/ci/src/main.rs"]
        WasmBuilder -.-> tools_build_wasm_example["tools/build-wasm-example"]
        BevyCiTesting -.-> bevy_ci_testing_feature["bevy_ci_testing feature flag"]
        Showcase -.-> tools_example_showcase["tools/example-showcase"]
    end
```

Sources: [.github/workflows/ci.yml:56](), [.github/workflows/ci.yml:90]()

## Error Codes and Contribution Guidelines

For detailed documentation on engine error codes (`B0001`-`B0006`), contribution guidelines, release migration guides in `_release-content/`, and style guides, see [Error Codes and Contribution Guidelines](#10.4).

Bevy maintains strict standards for code quality, formatting, breaking change migration management, and architecture documentation. Automated workflows monitor pull requests for required migration guides and release notes when specific labels are applied [[.github/workflows/action-on-PR-labeled.yml:18-79]()].

Sources: [.github/workflows/action-on-PR-labeled.yml:1-79]()

## Examples Catalog

For a comprehensive guide to the `examples/` directory categories (including stress tests and large scenes), registration in `Cargo.toml` and `README.md`, and execution instructions, see [Examples Catalog](#10.5).

The repository hosts an extensive suite of examples demonstrating everything from core ECS features to advanced PBR rendering, UI layout, and compute shaders. These examples double as validation targets in CI/CD pipelines and visual regression test beds.

Sources: [.github/workflows/example-run.yml:51-61]()

---

