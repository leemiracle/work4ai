<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · page 7 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go-dev.yml](.github/workflows/go-dev.yml)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [install.sh](install.sh)

</details>



This section provides a high-level overview of the development lifecycle for `poryscript`, including the local build environment, testing strategies, and the automated pipelines that handle cross-platform distribution.

## Build System

The `poryscript` build system is designed to integrate seamlessly into Pokémon decompilation projects (such as `pokeemerald`) while maintaining a simple standalone interface for developers. It uses a `Makefile` to orchestrate the Go compiler.

The build process identifies core logic within specific sub-packages: `ast`, `emitter`, `lexer`, and `parser` [Makefile:13-13](). The `Makefile` logic automatically filters out test files (`*_test.go`) from the production build to ensure a lean binary [Makefile:15-15](). It also handles cross-platform naming conventions, appending `.exe` when building on Windows [Makefile:8-10]().

For details, see [Build System](#7.1).

### Development Environment Map
The following diagram illustrates how the build system transforms source files into the final executable.

**Build Artifact Generation**
```mermaid
graph TD
    subgraph "Source Files"
        "main.go"["main.go"]
        "pkg_src"["*.go (in ast, emitter, lexer, parser)"]
        "pkg_tests"["*_test.go (excluded)"]
    end

    subgraph "Build Orchestration"
        "Makefile"["Makefile (target: all)"]
        "GoCompiler"["go build"]
    end

    subgraph "Output"
        "Binary"["poryscript / poryscript.exe"]
    end

    "main.go" --> "Makefile"
    "pkg_src" --> "Makefile"
    "Makefile" -- "filters out pkg_tests" --> "GoCompiler"
    "GoCompiler" --> "Binary"
```
**Sources:** [Makefile:7-25](), [go.mod:1-4]()

## CI/CD and Release Pipeline

`poryscript` utilizes GitHub Actions to maintain high code quality and automate the distribution of releases across Linux, macOS, and Windows.

### Automated Testing and Quality
Every push and pull request to the `master` branch triggers a comprehensive suite of tests [ .github/workflows/go-dev.yml:2-10](). The Linux runner specifically executes tests with the `-race` flag to detect concurrency issues and generates a `coverage.txt` report for Codecov [ .github/workflows/go-dev.yml:34-35]().

### Release Bundling
When a new Git tag is pushed, the CI/CD pipeline transitions into a release mode [ .github/workflows/go-dev.yml:38-38](). It compiles the binary for all three major operating systems and bundles them with essential configuration files (`font_config.json`, `command_config.json`) and documentation [ .github/workflows/go-dev.yml:40-45]().

### Deployment
For local installation into a decompilation project, an `install.sh` script is provided. It automates the creation of the `tools/poryscript` directory and ensures both the binary and the required JSON configurations are placed correctly for the compiler to function [install.sh:3-14]().

For details, see [CI/CD and Release Pipeline](#7.2).

### Release Pipeline Flow
This diagram maps the GitHub Action jobs to the resulting release assets.

**Workflow to Artifact Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions (go-dev.yml)"
        "JobLinux"["build-linux"]
        "JobMac"["build-mac"]
        "JobWin"["build-windows"]
    end

    subgraph "Release Bundles"
        "AssetLinux"["poryscript-linux.zip"]
        "AssetMac"["poryscript-mac.zip"]
        "AssetWin"["poryscript-windows.zip"]
    end

    subgraph "Required Configs"
        "FC"["font_config.json"]
        "CC"["command_config.json"]
    end

    "JobLinux" -- "tags/*" --> "AssetLinux"
    "JobMac" -- "tags/*" --> "AssetMac"
    "JobWin" -- "tags/*" --> "AssetWin"
    "FC" -. "Included in all" .-> "Release Bundles"
    "CC" -. "Included in all" .-> "Release Bundles"
```
**Sources:** [.github/workflows/go-dev.yml:12-145](), [install.sh:1-18]()

---

