<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 12 CI/CD and Release · fetched 2026-11-13 -->

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a high-level overview of the automation, build processes, and release strategies used in the `harnessclaw-engine` repository. It covers the local development lifecycle managed via the `Makefile`, the automated cross-platform build pipeline in GitHub Actions, and the specialized End-to-End (E2E) probe pattern used for local verification.

## Build and Development Lifecycle

The engine utilizes a standard `Makefile` to manage the development lifecycle, ensuring consistent build environments and quality checks. The primary build target compiles the core server binary into the `dist/` directory, which is excluded from version control `[.gitignore:19-20]()`.

### Local Build Targets
The `Makefile` defines several critical targets for developers:
*   **`build`**: Compiles the `harnessclaw-engine` binary from `cmd/server` `[Makefile:8-10]()`.
*   **`test` / `test-cover`**: Executes the test suite with race detection enabled `[Makefile:17-18]()`. The coverage target generates an HTML report for visual inspection `[Makefile:21-23]()`.
*   **`lint` / `vuln`**: Runs `golangci-lint` for code quality and `govulncheck` to identify known vulnerabilities in dependencies `[Makefile:26-27, 43-44]()`.

For details on testing procedures and local binary generation, see [Build and Test](#12.1).

### Development vs. Distribution
| Entity | Location | Purpose |
| :--- | :--- | :--- |
| **Main Binary** | `dist/harnessclaw-engine` | The production-ready server. |
| **E2E Probes** | `cmd/*_e2e/` | Local-only tools for testing specific engine behaviors (e.g., L3 sub-agents). |
| **Coverage** | `coverage.html` | Temporary artifact for analyzing test depth. |

**Sources:** `[Makefile:1-45]()`, `[.gitignore:1-32]()`.

---

## Release Automation

The engine uses GitHub Actions to automate the creation of cross-platform releases. The workflow is triggered by version tags (e.g., `v*`) or manual dispatch `[.github/workflows/release.yml:3-8]()`. It produces optimized, stripped binaries for Linux, macOS, and Windows across multiple architectures including `amd64` and `arm64` `[.github/workflows/release.yml:13-40]()`.

### The Release Pipeline
The pipeline consists of two primary stages:
1.  **Cross-Platform Build**: Uses a build matrix to compile the engine. It sets `CGO_ENABLED: "0"` for static linking and uses `-trimpath` and `-ldflags="-s -w"` to minimize binary size and remove sensitive path information `[.github/workflows/release.yml:49-57]()`.
2.  **GitHub Release**: Automatically extracts release notes from the `CHANGELOG.md` for the specific tag and attaches the compiled binaries as release artifacts `[.github/workflows/release.yml:73-94]()`.

For details on versioning rules and the GHA pipeline, see [Release Workflow](#12.2).

### Build Entity Mapping
The following diagram illustrates how the source code in `cmd/` is transformed into release artifacts.

**Source to Artifact Flow**
```mermaid
graph TD
    subgraph "Source_Space"
        ["cmd/server/main.go"]
        ["cmd/*_e2e/"]
    end

    subgraph "Build_Process_(Makefile/GHA)"
        ["go_build_-ldflags='-s_-w'"]
        ["Build_Matrix_(OS/Arch)"]
    end

    subgraph "Distribution_Space_(dist/)"
        ["harnessclaw-engine-linux-amd64"]
        ["harnessclaw-engine-darwin-arm64"]
        ["harnessclaw-engine-windows-amd64.exe"]
        ["Local_E2E_Binaries_(Git_Ignored)"]
    end

    ["cmd/server/main.go"] --> ["go_build_-ldflags='-s_-w'"]
    ["go_build_-ldflags='-s_-w'"] --> ["Build_Matrix_(OS/Arch)"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-linux-amd64"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-darwin-arm64"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-windows-amd64.exe"]
    
    ["cmd/*_e2e/"] -- "Local Only" --> ["Local_E2E_Binaries_(Git_Ignored)"]
```
**Sources:** `[.github/workflows/release.yml:13-64]()`, `[Makefile:8-10]()`, `[.gitignore:9-17]()`.

---

## E2E Probe Pattern

A unique aspect of the `harnessclaw-engine` CI/CD strategy is the use of local-only E2E probes. These are small, specialized command-line tools located in `cmd/` that are used to verify complex engine behaviors like event emission, L3 agent communication, and sub-agent spawning `[.gitignore:9-17]()`.

Unlike the main engine, these probes are:
*   **Excluded from Releases**: They are never bundled in the GitHub Release artifacts.
*   **Git Ignored**: Both the source directories (e.g., `cmd/ask_e2e/`, `cmd/l3_e2e/`) and their compiled counterparts are ignored to keep the repository clean and prevent the accidental commitment of environment-specific test code `[.gitignore:10-17]()`.

### CI/CD Component Relationship
This diagram shows the relationship between the different CI/CD components and their visibility.

**CI/CD Visibility and Scope**
```mermaid
graph LR
    subgraph "Local_Development"
        ["Makefile"]
        ["E2E_Probes_(cmd/*_e2e)"]
        ["golangci-lint"]
    end

    subgraph "GitHub_Actions_(CI)"
        ["go_test_-race"]
        ["govulncheck"]
    end

    subgraph "GitHub_Actions_(CD)"
        ["release.yml"]
        ["v*_Tag_Trigger"]
    end

    subgraph "Public_Release"
        ["dist/_Binaries"]
        ["Changelog_Notes"]
    end

    ["Makefile"] -.-> ["E2E_Probes_(cmd/*_e2e)"]
    ["Makefile"] --> ["go_test_-race"]
    ["v*_Tag_Trigger"] --> ["release.yml"]
    ["release.yml"] --> ["dist/_Binaries"]
    ["release.yml"] --> ["Changelog_Notes"]
```
**Sources:** `[Makefile:1-45]()`, `[.github/workflows/release.yml:1-94]()`, `[.gitignore:9-25]()`.

---

## Child Pages
*   **[Build and Test](#12.1)**: Detailed breakdown of Makefile targets, race detection, coverage reports, and the specific purposes of the `ask_e2e`, `emit_e2e`, `l3_e2e`, and `subagent_e2e` probes.
*   **[Release Workflow](#12.2)**: In-depth look at the `.github/workflows/release.yml` configuration, environment variables for CGO-less builds, and the `release-rules.md` documentation.

---

