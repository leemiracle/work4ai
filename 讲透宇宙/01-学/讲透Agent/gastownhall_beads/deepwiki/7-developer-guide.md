<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 7 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [engdocs/CI_CLEANUP_PLAN.md](engdocs/CI_CLEANUP_PLAN.md)
- [engdocs/LINTING.md](engdocs/LINTING.md)
- [npm-package/scripts/postinstall.js](npm-package/scripts/postinstall.js)
- [npm-package/test/integration.test.js](npm-package/test/integration.test.js)
- [scripts/README.md](scripts/README.md)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/ci/fmt-check.sh](scripts/ci/fmt-check.sh)
- [scripts/ci/pr-lint.sh](scripts/ci/pr-lint.sh)
- [scripts/pr-preflight.sh](scripts/pr-preflight.sh)
- [scripts/pr_preflight_test.go](scripts/pr_preflight_test.go)
- [scripts/prlintmake/prlintmake_test.go](scripts/prlintmake/prlintmake_test.go)
- [scripts/test.sh](scripts/test.sh)
- [scripts/test_script_test.go](scripts/test_script_test.go)
- [scripts/upgrade-smoke-test.sh](scripts/upgrade-smoke-test.sh)

</details>



The **Beads** (`bd`) codebase is a Go-based system designed for high-performance issue tracking and AI agent coordination. It leverages a dual-layer architecture: a CLI frontend built with Cobra and a specialized Dolt (SQL-with-Git) storage backend.

This guide provides a high-level overview aimed at contributors, covering the project structure, build system, testing philosophy, CI/CD pipelines, release process, and observability. For detailed instructions on each area, see the linked child pages.

---

## Development Environment

Beads requires **Go 1.26+** (as specified in `go.mod` [Makefile:79-82]() and enforced by `GOTOOLCHAIN` in the build system [Makefile:81-82]()) and utilizes **CGO** for its embedded database engine to interact with Dolt efficiently [Makefile:73-73]().

### System Dependencies

- **C Compiler:** Required for the embedded Dolt database engine. Unix-like systems typically use `gcc` or `clang`, while Windows requires a MinGW-w64 toolchain [Makefile:73-73](), [Makefile:95-120]().
- **ICU Policy:** Production builds use the `gms_pure_go` build tag [Makefile:89-89]() to substitute ICU-backed regex with Go's standard library. This eliminates shared-library runtime dependencies, making release binaries portable across Linux distros [Makefile:84-88](), [Makefile:129-134]().
- **Git:** Required for running the test suite, as many integration tests manipulate repositories directly [AGENT_INSTRUCTIONS.md:65-72]().

### Build System

The build is managed via a `Makefile`, which abstracts platform nuances and enforces build flags for consistency:

- `make build` compiles the `bd` binary with build tag `gms_pure_go` and embeds the git commit hash [Makefile:93-127]().
- `make install` compiles and installs the binary locally to `~/.local/bin` (or `$USERPROFILE/.local/bin` on Windows) [Makefile:55-62]().
- `make doctor-build` diagnoses the local environment for common build traps, such as missing C compilers or incorrect `GOFLAGS` [Makefile:135-158]().

#### Development Environment Diagram: Mapping Natural Language Intents to Build Commands

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["Build bd CLI"]
        ["Run Tests"]
        ["Check Environment"]
    end

    subgraph "Code-Entity-Space"
        ["Makefile: build target"]
        ["Makefile: test target"]
        ["Makefile: doctor-build target"]
        ["go build -tags gms_pure_go ./cmd/bd"]
        ["scripts/test.sh"]
        ["go env GOFLAGS"]
    end

    ["Build bd CLI"] -->|invokes| ["Makefile: build target"]
    ["Run Tests"] -->|invokes| ["Makefile: test target"]
    ["Check Environment"] -->|invokes| ["Makefile: doctor-build target"]

    ["Makefile: build target"] -->|executes| ["go build -tags gms_pure_go ./cmd/bd"]
    ["Makefile: test target"] -->|executes| ["scripts/test.sh"]
    ["Makefile: doctor-build target"] -->|checks| ["go env GOFLAGS"]
```
Sources: [Makefile:93-127](), [Makefile:135-158](), [CONTRIBUTING.md:19-30]()

---

## Testing Philosophy and Conformance

Beads applies a multi-tiered testing strategy designed to maintain data integrity, architectural correctness, and cross-platform stability.

- **Fast CLI Testing:** The test suite utilizes in-process testing patterns to achieve high coverage without the overhead of repeated process spawning [AGENT_INSTRUCTIONS.md:78-82]().
- **Isolation:** Developers are strictly instructed to use disposable working directories and `t.TempDir()` to prevent polluting production databases [AGENT_INSTRUCTIONS.md:31-62]().
- **Test Runner:** The `scripts/test.sh` script is the canonical entry point, handling build flags, environment isolation via `beads_test_env_enter`, and automatic skipping of known broken tests listed in `.test-skip` [scripts/test.sh:1-29](), [scripts/test.sh:180-194]().
- **Backend Conformance:** Storage backends implement strict contract suites (`backend/` and `issueops/`) verifying role bundles and operations.

For comprehensive testing practices including build tags (`gms_pure_go`/CGO), unit/integration/Dolt tests, testutil helpers, the regression framework, Oracle A differential harness, and backend conformance suites, see [Building and Testing](#7.1).
Sources: [AGENT_INSTRUCTIONS.md:31-82](), [scripts/test.sh:1-195](), [scripts/README.md:22-34](), [CONTRIBUTING.md:132-135]()

---

## CI/CD and Release Process

The project uses automated pipelines on GitHub Actions paired with GoReleaser for packaging and distribution.

- **CI Pipelines:** Execute core logic tests, policy checks, and package validation for MCP (Python) and npm [Makefile:46-48](), [scripts/README.md:5-20]().
- **Release Automation:** Routine releases are handled via the `beads-release` formula or release scripts, which automate versioning, tagging, and multi-channel publishing [RELEASING.md:29-41](), [scripts/bump-version.sh:1-38]().
- **Multi-Platform Packaging:** Binaries and packages are published for GitHub releases, Homebrew, PyPI (`beads-mcp`), npm (`@beads/bd`), and Nix/Winget integration paths [RELEASING.md:20-28]().
- **Package Gates:** Release critical package gates (`make ci-package-mcp` and `make ci-package-npm`) must pass before publishing artifacts to PyPI or npm [RELEASING.md:173-183](), [scripts/README.md:40-48]().

For detailed GitHub Actions workflows, GoReleaser configurations, version bumping scripts, packaging targets, release gates, and the complete release checklist, see [CI/CD and Release Process](#7.2).
Sources: [RELEASING.md:1-240](), [scripts/README.md:91-154](), [npm-package/scripts/postinstall.js:1-150]()

---

## Observability and Telemetry

Beads integrates OpenTelemetry to provide insight into its runtime behavior and storage operations.

- **Metrics Export:** Metrics can be enabled via OTLP by setting the `BD_OTEL_METRICS_URL` environment variable.
- **Metric Types:** Available metrics include storage operation counts, command latency, and resource utilization.
- **Audit Logging:** Structured audit logs capture sensitive command execution and state mutations.

Further configuration, metric definitions, OTLP exporters, and the recommended local observability stack are detailed in [Observability and Telemetry](#7.3).
Sources: [cmd/bd/onboard.go:9-10]()

---

## Documentation, Examples, and Library Usage

Beads maintains comprehensive documentation and examples to support developers embedding the tool or building extensions:

- **Docs Site:** Built with Mintlify using source files in `docs/` and metadata in `docs.json`, accompanied by tooling in `tools/docsmint` and internal developer docs under `engdocs/`.
- **Examples Directory:** Contains reference formulas, agent patterns, Go extension samples, and library embedding examples via `beads.go`.

For full details on the docs site generation, engdocs, the `examples/` directory, and programmatic embedding of Beads as a Go library, see [Docs Site, Examples, and Library Usage](#7.4).
Sources: [README.md:13-15](), [AGENT_INSTRUCTIONS.md:17-25]()

---

## Project Structure and Code Entity Mapping

### Code Entity Mapping: Build and Release Infrastructure

This diagram bridges conceptual release requirements to the specific implementation entities in the codebase:

```mermaid
graph LR
    subgraph "Natural-Language-Space"
        ["Version Bumping"]
        ["Binary Packaging"]
        ["Package Validation"]
    end

    subgraph "Code-Entity-Space"
        ["scripts/update-versions.sh"]
        ["beads-release formula"]
        ["GoReleaser"]
        ["make ci-package-mcp"]
        ["make ci-package-npm"]
    end

    ["Version Bumping"] -->|handled by| ["scripts/update-versions.sh"]
    ["Version Bumping"] -->|orchestrated by| ["beads-release formula"]
    ["Binary Packaging"] -->|managed by| ["GoReleaser"]
    ["Package Validation"] -->|executed via| ["make ci-package-mcp"]
    ["Package Validation"] -->|executed via| ["make ci-package-npm"]
```
Sources: [scripts/bump-version.sh:1-38](), [RELEASING.md:43-52](), [Makefile:47-47](), [scripts/README.md:40-48]()

---

## Summary and Next Steps for Contributors

- **Environment Setup:** Run `make build` and `make doctor-build` to verify your toolchain [Makefile:93-158]().
- **Testing:** Use `make test` for general verification. Ensure you have `git` and a C compiler available [CONTRIBUTING.md:14-14]().
- **Coding Standards:** Follow `go.mod` requirements and ensure `make ci-pr-lint` passes with zero findings [AGENT_INSTRUCTIONS.md:9-15](), [CONTRIBUTING.md:62-81]().
- **Maintainer Policy:** Before triaging or merging PRs, review the [Maintainer PR Guidelines](PR_MAINTAINER_GUIDELINES.md) to ensure contributor protection and attribution [PR_MAINTAINER_GUIDELINES.md:1-28]().

For detailed technical instructions and scripts, please follow the links to the child pages:

- [Building and Testing](#7.1)
  - [Backend Conformance Suite](#7.1.1)
- [CI/CD and Release Process](#7.2)
- [Observability and Telemetry](#7.3)
- [Docs Site, Examples, and Library Usage](#7.4)

---

