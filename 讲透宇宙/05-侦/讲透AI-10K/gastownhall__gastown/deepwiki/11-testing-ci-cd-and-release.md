<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 11 Testing, CI/CD, and Release · fetched 2026-11-19 -->

# Testing, CI/CD, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-stale-needs.yml](.github/workflows/close-stale-needs.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/nightly-integration.yml](.github/workflows/nightly-integration.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/remove-needs-info.yml](.github/workflows/remove-needs-info.yml)
- [.github/workflows/remove-needs-triage.yml](.github/workflows/remove-needs-triage.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [.github/workflows/windows-ci.yml](.github/workflows/windows-ci.yml)
- [Makefile](Makefile)
- [docs/design/dog-infrastructure.md](docs/design/dog-infrastructure.md)
- [docs/design/plugin-system.md](docs/design/plugin-system.md)
- [internal/cmd/stale.go](internal/cmd/stale.go)
- [internal/doctor/stale_binary_check.go](internal/doctor/stale_binary_check.go)
- [internal/testutil/doltserver.go](internal/testutil/doltserver.go)
- [internal/testutil/doltserver_windows.go](internal/testutil/doltserver_windows.go)
- [internal/version/stale.go](internal/version/stale.go)
- [plugins/rebuild-gt/plugin.md](plugins/rebuild-gt/plugin.md)
- [scripts/check-install-path_test.sh](scripts/check-install-path_test.sh)

</details>



This page provides a high-level overview of the Gas Town testing strategy, the automated CI/CD pipelines, the model evaluation framework, and the release process for distributing binaries. Gas Town employs a multi-layered testing approach, ranging from unit tests to full end-to-end (e2e) containerized environments, ensuring stability across its complex agent orchestration and Dolt-backed data layers.

## Testing Strategy

The Gas Town codebase is validated through three primary testing tiers:

1.  **Unit Tests**: Standard Go tests targeting individual packages. These are executed with the `-short` flag and `-race` detection in CI to bypass long-running operations while ensuring thread safety [.github/workflows/ci.yml:94-97]().
2.  **Integration Tests**: Tests that require external dependencies, primarily the **Dolt** database server. These tests use the `integration` build tag [.github/workflows/ci.yml:195-195]() and leverage a running Dolt instance, often pre-pulled in CI as a Docker image [.github/workflows/ci.yml:170-170]().
3.  **End-to-End (e2e) Tests**: Full system simulations, such as verifying the complete installation and rig lifecycle. These are run daily within an isolated Docker environment defined in `Dockerfile.e2e` to ensure filesystem and process isolation [.github/workflows/e2e.yml:1-24]().

### Test Infrastructure Components

The `testutil` package provides the backbone for integration testing, specifically managing the lifecycle of Dolt containers via `testcontainers-go` [.internal/testutil/doltserver.go:17-23]().

| Component | Role | File |
| :--- | :--- | :--- |
| `RequireDoltContainer` | Helper to ensure a shared Dolt container is running for a test suite. | [internal/testutil/doltserver.go:168-181]() |
| `StartIsolatedDoltContainer` | Spawns a unique Dolt instance per-test for total isolation. | [internal/testutil/doltserver.go:124-152]() |
| `TerminateDoltContainer` | Stops and removes the shared Dolt container after `TestMain`. | [internal/testutil/doltserver.go:195-200]() |
| `check-forward-only` | Makefile target to prevent rebuilding to a commit that is not a descendant of the current binary. | [Makefile:73-92]() |

For details on writing and running these tests, see **[Test Infrastructure and Integration Tests (#11.1)]**.

**Sources**: [internal/testutil/doltserver.go:1-201](), [.github/workflows/ci.yml:94-195](), [.github/workflows/e2e.yml:1-24](), [Makefile:73-92]()

## CI/CD Workflows

Gas Town uses GitHub Actions to automate validation across multiple operating systems and architectures.

### Primary Pipelines

*   **Linux CI**: Executes linting (`golangci-lint`), unit tests with coverage, and integration tests using `gotestsum` [.github/workflows/ci.yml:62-204]().
*   **Windows CI**: Validates the build and runs unit tests on `windows-latest`, using MSYS2 for ICU4C dependencies [.github/workflows/windows-ci.yml:1-50]().
*   **Nightly Integration**: Runs a full suite of integration tests daily (06:00 UTC) to catch regressions in long-running agent flows [.github/workflows/nightly-integration.yml:1-65]().

### CI Safety Guards
The CI includes specific "Guard" jobs to prevent common breakage:
*   **Reject Replace Directives**: Ensures `go.mod` does not contain `replace` lines, which break `go install` for users [.github/workflows/ci.yml:15-37]().
*   **Reject issues.jsonl**: Enforces the migration to Dolt by blocking the legacy JSONL backend [.github/workflows/ci.yml:39-61]().
*   **Triage Automation**: Automatically labels new issues and PRs with `status/needs-triage` and manages label removal upon response [.github/workflows/triage-label.yml:1-31](), [.github/workflows/remove-needs-info.yml:1-62]().

**Sources**: [.github/workflows/ci.yml:1-204](), [.github/workflows/windows-ci.yml:1-50](), [.github/workflows/nightly-integration.yml:1-65](), [.github/workflows/triage-label.yml:1-31]()

## Model Evaluation Framework (gt-model-eval)

The **gt-model-eval** framework is used to benchmark the performance of different LLMs when acting as Gas Town agents. It utilizes a `promptfoo`-based configuration to run automated test suites.

*   **Class A (Reasoning)**: Tests complex task planning and multi-step execution.
*   **Class B (Directive)**: Tests strict adherence to Gas Town protocols (ZFC/GUPP).

For details on running evaluations and interpreting results, see **[Model Evaluation Framework (gt-model-eval) (#11.2)]**.

## Release and Distribution

The release process is triggered by Git tags (`v*`) and automated via **GoReleaser** [.github/workflows/release.yml:1-62]().

### Distribution Channels

1.  **Binaries**: Cross-compiled for Linux (amd64/arm64), macOS (amd64/arm64), and Windows. Release includes `gt`, `gt-proxy-server`, and `gt-proxy-client` [Makefile:35-38]().
2.  **Homebrew**: Automated formula updates for the `gastownhall/homebrew-gastown` tap [.github/workflows/release.yml:115-171]().
3.  **SBOM & Attestation**: Every release includes a generated SBOM (SPDX) and GitHub artifact attestations for supply chain security [.github/workflows/release.yml:63-114]().

### Staleness and Versioning
The `internal/version` package provides logic to detect if a running binary is stale relative to the repository HEAD [internal/version/stale.go:75-150](). The `Makefile` uses `check-version-tag` to ensure that the hardcoded `Version` constant in the binary matches the Git tag being released [Makefile:153-158]().

For details on the release checklist and distribution specifics, see **[Release Process and Distribution (#11.3)]**.

**Sources**: [.github/workflows/release.yml:1-171](), [Makefile:35-158](), [internal/version/stale.go:1-212]()

## System Mapping: Testing to Code Entities

### Integration Test Environment Mapping
This diagram shows how the testing infrastructure bridges the gap between the Go test runner and the required system entities like the Dolt server.

```mermaid
graph TD
    subgraph "Natural Language: Integration Test"
        A["Test Logic"]
        B["Isolated Database"]
        C["Environment Setup"]
    end

    subgraph "Code Entity Space"
        A -->|Calls| D["testutil.RequireDoltContainer"]
        D -->|Uses| E["testcontainers.Run"]
        E -->|Spawns| F["dolthub/dolt-sql-server:2.0.7"]
        C -->|Sets| G["GT_DOLT_PORT"]
        C -->|Sets| H["BEADS_DOLT_PORT"]
        B -->|Represented by| F
        A -->|Cleanup| I["testutil.TerminateDoltContainer"]
        I -->|Stops| F
    end
```
**Sources**: [internal/testutil/doltserver.go:23-119](), [internal/testutil/doltserver.go:168-191]()

### CI Pipeline and Safety Guards
This diagram maps CI requirements to the specific GitHub Action entities and code files that enforce them.

```mermaid
graph LR
    subgraph "Natural Language: CI Requirements"
        Req1["No local code replaces"]
        Req2["Must build on Windows"]
        Req3["No legacy data files"]
        Req4["Forward-only upgrades"]
    end

    subgraph "Code Entity Space"
        Req1 -->|Enforced by| G1[".github/workflows/ci.yml: check-no-replace-directives"]
        Req2 -->|Enforced by| G2[".github/workflows/windows-ci.yml"]
        Req3 -->|Enforced by| G3[".github/workflows/ci.yml: check-no-issues-jsonl"]
        Req4 -->|Enforced by| G4["Makefile: check-forward-only"]
        
        G1 -->|Checks| F1["go.mod"]
        G3 -->|Checks| F2[".beads/issues.jsonl"]
        G4 -->|Calls| F3["gt version --verbose"]
        G4 -->|Uses| F4["internal/version/stale.go: CheckStaleBinary"]
    end
```
**Sources**: [.github/workflows/ci.yml:15-61](), [.github/workflows/windows-ci.yml:1-50](), [Makefile:73-92](), [internal/version/stale.go:75-150]()

---

