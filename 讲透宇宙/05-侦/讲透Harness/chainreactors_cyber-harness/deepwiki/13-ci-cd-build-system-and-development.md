<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 13 CI/CD, Build System, and Development · fetched 2026-11-13 -->

# CI/CD, Build System, and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/native/sdk.sh](.github/native/sdk.sh)
- [.github/native/versions.env](.github/native/versions.env)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/go-release.yml](.github/workflows/go-release.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [Makefile](Makefile)
- [docs/changelog.md](docs/changelog.md)
- [docs/record.md](docs/record.md)
- [docs/v1.0.0.md](docs/v1.0.0.md)

</details>



This page provides a high-level overview of the Continuous Integration/Continuous Deployment (CI/CD) pipelines, the build system, and the development practices for the Cyber Harness project. It outlines how code changes are validated, tested, and released, and introduces the tools and configurations that govern these processes. Detailed information on specific workflows and development guidelines can be found in the linked child pages.

## CI/CD Workflows

The project leverages GitHub Actions for its CI/CD processes, ensuring code quality, functionality, and release readiness. These workflows encompass various stages, from basic checks and unit tests to end-to-end (E2E) and functional scanner tests. The release process is automated and driven by Git tags, facilitating consistent and verifiable builds across multiple platforms and architectures.

For details, see [CI Workflows and Release Pipelines](#13.1).

### CI Workflow Overview

The primary CI workflow, defined in `.github/workflows/ci.yml` [ci.yml:1-504](), includes several jobs:

-   **`checks`**: Performs static analysis, `go mod tidy` verification [ci.yml:35-78](), architectural governance tests [ci.yml:80-82](), `go vet` [ci.yml:133-134](), and `golangci-lint` [ci.yml:156-161](). It also ensures that the standard CLI does not depend on `libcstx` [ci.yml:91-108]() and checks for proper submodule pinning [ci.yml:141-144]().
-   **`test`**: Executes unit tests with race detection and coverage analysis [ci.yml:183-193](), enforcing a minimum coverage floor [ci.yml:194-205](). It also runs tests for the `aop` module [ci.yml:184-188]().
-   **`windows-test`**: Runs native Windows package tests, specifically for `agent`, `pkg/runner`, and `pkg/web` [ci.yml:255-256]().

### Release Pipeline Overview

The release pipeline, orchestrated by `.github/workflows/go-release.yml` [go-release.yml:1-191](), is triggered by Git tags (e.g., `v*.*.*`) or manually via `workflow_dispatch` [go-release.yml:3-23](). It involves:

-   **`prepare`**: Resolves the release tag, verifies that a successful CI run exists for the target commit [go-release.yml:87-95](), and creates the Git tag if it doesn't already exist [go-release.yml:96-101]().
-   **`build`**: Calls the `release-build.yml` workflow [go-release.yml:107-111]() to perform the actual cross-compilation and artifact generation.
-   **`release`**: Downloads the built artifacts, generates a changelog from `docs/changelog.md` [go-release.yml:131-165](), and creates or updates a GitHub release [go-release.yml:168-191]().

#### Release Build Matrix

The `release-build.yml` workflow [release-build.yml:1-372]() defines a comprehensive build matrix for various platforms and architectures, including:

-   **`aiscan` (standard)**: Pure Go builds for Linux, macOS, and Windows (amd64, arm64) [release-build.yml:70-72]().
-   **`aiscan-full`**: Builds for Linux, macOS, and Windows (amd64, arm64 where supported), including features like Web UI, Playwright, and SQLite [release-build.yml:73-75]().
-   **`cyber-audit`**: Builds for Linux, macOS, and Windows (amd64, arm64) [release-build.yml:76-78]().
-   Cross-compilation for macOS on Linux is handled by `goreleaser` [release-build.yml:141-152]().
-   UPX compression is applied to Windows amd64 binaries [release-build.yml:203-209]().

The `.goreleaser.yml` [goreleaser.yml:1-92]() configuration drives the final packaging and checksum generation for these builds. It defines build profiles for `aiscan`, `aiscan-full`, and `cyber-audit`, specifying `CGO_ENABLED=0` for all of them, and uses build tags from `editions.env` [goreleaser.yml:45-46]().

**Release Build Process**
```mermaid
graph TD
    A[Push Tag vX.Y.Z or Workflow Dispatch] --> B(go-release.yml:prepare)
    B --> C{CI Run for Commit Successful?}
    C -- No --> D[Fail]
    C -- Yes --> E(go-release.yml:build)
    E --> F(release-build.yml:frontend)
    F --> G(release-build.yml:build Matrix)
    G -- Builds: aiscan, aiscan-full, cyber-audit --> H(Artifacts Uploaded)
    H --> I(go-release.yml:release)
    I --> J(Generate Changelog)
    J --> K(Create/Update GitHub Release)
    K --> L(Upload Artifacts to Release)
```
Sources:
- [.github/workflows/ci.yml:1-503]()
- [.github/workflows/go-release.yml:1-191]()
- [.github/workflows/release-build.yml:1-371]()
- [.goreleaser.yml:1-91]()
- [docs/changelog.md:1-1151]()

## Build System, Architecture Tests, and Development Guide

The project's build system is primarily managed through `Makefile` [Makefile:1-230]() targets and the `.github/native/sdk.sh` [sdk.sh:1-201]() script. These tools facilitate various build profiles, from standard pure-Go binaries to full-featured versions with CGO-enabled components.

For details, see [Build System, Architecture Tests, and Development Guide](#13.2).

### Build Targets

The `Makefile` [Makefile:1-230]() provides several targets for building different versions of the `aiscan` binary:

-   **`standard`**: Builds the `aiscan` binary with `CGO_ENABLED=0` and specific build tags (e.g., `forceposix`, `emptytemplates`, `noembed`, `osusergo`, `netgo`) [Makefile:50-51](). This results in a pure-Go binary.
-   **`agent`**: Builds the minimal `agent` binary [Makefile:46]().
-   **`full`**: Builds the `aiscan-full` binary with `CGO_ENABLED=0` and additional tags (e.g., `full`, `sqlite`) [Makefile:51-52](). This version includes features like the Web UI, Playwright, and SQLite. It first runs the `frontend` target to build the web assets [Makefile:119]().
-   **`record`**: Builds a `record`-enabled version of `aiscan`, which requires `CGO_ENABLED=1` and the native recorder SDK [Makefile:45](). This target depends on `record-native` to fetch or build the SDK [Makefile:110-112]().
-   **`audit`**: Builds the `cyber-audit` binary, optionally embedding tools [Makefile:174]().
-   **`proto-gen`**: Regenerates all AOP and Cyber protobuf bindings [Makefile:127]().
-   **`frontend`**: Builds the web frontend using `npm` [Makefile:119]().

The `editions.env` file [Makefile:50]() is the source of truth for build tags, which are then used by the `Makefile` and CI workflows. The `record` edition specifically requires `CGO_ENABLED=1` and the native SDK, which is downloaded and verified by `.github/native/sdk.sh` [sdk.sh:1-201]() based on versions pinned in `.github/native/versions.env` [versions.env:1-16]().

### Architectural Governance Tests

The codebase enforces strict architectural rules through tests run during the `checks` CI job [ci.yml:80-82]() and explicitly via `make check-architecture` [Makefile:155-157](). These tests ensure:

-   **Unidirectional Imports**: Prevents circular dependencies between core layers (e.g., `core` should not import `agent` or `tools`) [ci.yml:84-89]().
-   **AOP Isolation**: The `aop` protocol layer must not have runtime dependencies on other first-party modules like `agent`, `core`, or `pkg`.
-   **Runner/Web Boundaries**: The `pkg/runner` module must not depend on `pkg/web` or `pkg/rpc`.
-   **CGO Mode Validation**: Checks that the `aiscan` binary does not unexpectedly depend on `libcstx` [ci.yml:91-108]() and that the full edition builds with and without CGO [ci.yml:128-131]().
-   **Native Extension Ownership**: Ensures native libraries are from pinned modules and `libcstx` is only imported by `pkg/exts/cstx` [ci.yml:110-126]().

**Architectural Governance**
```mermaid
graph TD
    A[aop] --> B[agent]
    A --> C[core]
    A --> D[pkg]
    A --> E[tools]
    A --> F[cmd]

    B --> C
    B --> D
    B --> E
    B --> F

    C --> D
    C --> E
    C --> F

    D --> E
    D --> F

    E --> F

    subgraph "Forbidden Imports"
        B -- X --> A
        C -- X --> A
        C -- X --> B
        D -- X --> A
        D -- X --> B
        D -- X --> C
        E -- X --> A
        E -- X --> B
        E -- X --> C
        E -- X --> D
        F -- X --> A
        F -- X --> B
        F -- X --> C
        F -- X --> D
        F -- X --> E
    end

    subgraph "Specific Rules"
        cmd_agent[cmd/agent] -- X --> product_features[scanner, search, proxy, ioa, browser, record, web]
        aiscan[cmd/aiscan] -- X --> libcstx[github.com/chainreactors/libcstx/go]
        libcstx_imports[github.com/chainreactors/libcstx/go] -- X --> non_pkg_exts_cstx[other than pkg/exts/cstx]
        record_ext[pkg/exts/record] -- X --> direct_ffi[go-astiav, #cgo pkg-config]
    end
```
Sources:
- [ci.yml:84-89]()
- [ci.yml:91-108]()
- [ci.yml:110-126]()
- [ci.yml:128-131]()
- [Makefile:155-157]()

### Development Guide

The development guide covers how to extend `aiscan` with new functionalities:

-   **Pseudo-commands**: These are built-in commands that behave like shell commands but are handled internally by `aiscan`.
-   **Extensions and Skills**: The system uses an extension lifecycle (`core/extension`) and typed resource `Points` for capability contribution. Skills (`SKILL.md`) guide AI agent behavior and tool usage.
-   **Proto/Schema Definitions and Code Generation**: Protocol buffers (`.proto` files) define message schemas, and code generation (`make proto-gen` [Makefile:127]()) creates Go bindings for these definitions.
-   **Linting**: The project uses `golangci-lint` [ci.yml:156-161]() with a configuration defined in `.golangci.yml` to enforce code style and quality.
-   **Integration Tests**: The `cmd/harness` [Makefile:141-154]() package provides infrastructure for running integration tests, including scenarios with real LLMs (`make harness-llm`).

Sources:
- [Makefile:1-230]()
- [Makefile:141-154]()
- [Makefile:127]()
- [ci.yml:156-161]()
- [docs/record.md:58-88]()

---

