<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 9 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/clean.yml](.github/workflows/clean.yml)

</details>



This document provides technical guidance for contributing to the NPatch project, covering issue reporting, the development workflow, build infrastructure, and coding standards.

---

## Overview

NPatch is an open-source project that welcomes community contributions. The project follows a structured workflow for bug reports, feature requests, and code submissions to maintain stability across its multi-component architecture.

| Contribution Type | Primary Channel | Documentation |
|------------------|-----------------|---------------|
| Bug Reports | GitHub Issues | [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.yml:1-85)() |
| Feature Requests | GitHub Issues | [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.yml:1-25)() |
| Questions | GitHub Discussions | [Issue Config](.github/ISSUE_TEMPLATE/config.yml:1-9)() |
| Code Changes | Pull Requests | [Code Contribution Section](#submitting-a-pull-request) |

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-9](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]()

---

## Issue Reporting

### Bug Reports

Bug reports are handled via a structured YAML template to ensure developers receive actionable data.

**Required Information:**
- **Steps to reproduce**: Clear sequence of actions leading to the failure [[.github/ISSUE_TEMPLATE/bug_report.yml:18-24]()]
- **NPatch version**: Must be the 4-digit version string (e.g., `1.0.6.733`), not "latest" [[.github/ISSUE_TEMPLATE/bug_report.yml:45-48]()]
- **Environment**: Android version and Shizuku version (if applicable) [[.github/ISSUE_TEMPLATE/bug_report.yml:51-59]()]
- **Logs**: A log zip from the Manager or an Android `bugreport` for activation issues [[.github/ISSUE_TEMPLATE/bug_report.yml:74-84]()]

### Feature Requests

Feature requests should describe the problem being solved and the proposed solution [[.github/ISSUE_TEMPLATE/feature_request.yml:7-20]()]. Maintainers use these to evaluate the roadmap for the patching engine and Manager UI.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-85](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-25]()

---

## Development Workflow

### Branching and Versioning
NPatch utilizes specific branching and file attributes to maintain a consistent environment:
- **`master`**: The primary development branch.
- **`miuix`**: A dedicated branch for UI and versioning logic.
- **Line Endings**: The project enforces `LF` line endings for all text files via `.gitattributes`, while specifically allowing `CRLF` for `.cmd` and `.bat` files [[.gitattributes:1-6]()].
- **Binary Files**: `.so`, `.dex`, and `.jar` files are explicitly marked as binary to prevent corruption during git operations [[.gitattributes:8-12]()].

### Code Style and Standards
The project spans multiple languages and standards:
- **Java**: Java 21 (Zulu distribution preferred) [[.github/workflows/build.yml:46-50]()].
- **Kotlin**: Used for the `:manager` module and Gradle scripts.
- **C++**: Native components utilize modern C++ standards and CMake.
- **CMake**: Version `4.1.1` is used for native builds [[.github/workflows/build.yml:63-67]()].

**Sources:** [.gitattributes:1-12](), [.github/workflows/build.yml:46-67]()

---

## Build System and CI

### CI Pipeline (`build.yml`)
The GitHub Actions workflow automates the validation of Pull Requests and pushes to `master`.

**System to Code Mapping: CI Execution Flow**

```mermaid
graph TD
    subgraph "CI_Environment_Setup"
        [Actions_Runner] --> [Checkout_Code]
        [Checkout_Code] --> [Recursive_Submodules]
        [Actions_Runner] --> [Java_21_Zulu]
        [Actions_Runner] --> [CMake_4.1.1]
    end

    subgraph "Signing_Logic"
        [Secret_KEY_STORE] -->|base64_decode| [key_jks]
        [key_jks] --> [gradle_properties]
    end

    subgraph "Build_Process"
        [gradlew_buildAll] --> [Release_Artifacts]
        [gradlew_buildAll] --> [Debug_Artifacts]
        [gradlew_buildAll] --> [Mapping_Files]
    end

    subgraph "Storage"
        [Release_Artifacts] -->|upload| [out_release]
        [Debug_Artifacts] -->|upload| [out_debug]
        [Mapping_Files] -->|upload| [patch_loader_mapping]
    end
```

**Key Steps in CI:**
1. **Setup**: Configures Java 21 (Zulu), CMake 4.1.1, and Ninja 1.12.1 [[.github/workflows/build.yml:46-67]()].
2. **Submodule Initialization**: CI fetches submodules recursively to ensure `core` and `apksigner` are available [[.github/workflows/build.yml:24-25]()].
3. **Signing**: If secrets are present (on `master` branch), the CI writes `key.jks` and populates `gradle.properties` with signing credentials [[.github/workflows/build.yml:35-44]()].
4. **Build Execution**: Runs `./gradlew buildAll` [[.github/workflows/build.yml:79]()].
5. **Artifact Retention**: 
    - Release artifacts: 14 days [[.github/workflows/build.yml:86]()].
    - Debug artifacts: 7 days [[.github/workflows/build.yml:93]()].
    - Mappings and Symbols: Retained for debugging native crashes [[.github/workflows/build.yml:95-108]()].

### Cache Maintenance (`clean.yml`)
A manual workflow exists to purge CI caches and artifacts if the environment becomes corrupted.
- **Artifacts**: Deletes all GitHub Actions artifacts for the repo [[.github/workflows/clean.yml:13-33]()].
- **Local Caches**: Purges `.gradle/caches`, `.m2/repository`, and `.ccache` [[.github/workflows/clean.yml:35-42]()].

**Sources:** [.github/workflows/build.yml:1-108](), [.github/workflows/clean.yml:1-43]()

---

## Submitting a Pull Request

### PR Checklist
1. **Fork and Clone**: Ensure submodules are initialized (`git submodule update --init --recursive`).
2. **Implement**: Follow existing patterns in the relevant module (`:patch`, `:manager`, `:patch-loader`).
3. **Test Locally**: Run `./gradlew buildAll` to ensure all modules compile.
4. **Issue Link**: Reference the relevant `[Bug]` or `[Feature Request]` issue in the PR description.

### Technical Entity Association

```mermaid
classDiagram
    class IssueTemplates {
        <<directory: .github/ISSUE_TEMPLATE>>
        +bug_report.yml
        +feature_request.yml
    }
    class Workflows {
        <<directory: .github/workflows>>
        +build.yml
        +clean.yml
    }
    class GitConfig {
        <<file: .gitattributes>>
        +binary_so
        +binary_dex
    }
    
    Workflows ..> IssueTemplates : references in PRs
    GitConfig ..> Workflows : ensures correct line endings for scripts
```

**Sources:** [.github/workflows/build.yml:1-10](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.gitattributes:1-12]()

---

