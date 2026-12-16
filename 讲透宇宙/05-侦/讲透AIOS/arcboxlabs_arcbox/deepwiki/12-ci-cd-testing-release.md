<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 12 CI/CD, Testing & Release · fetched 2026-11-16 -->

# CI/CD, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-api-e2e.yml](.github/workflows/docker-api-e2e.yml)
- [.github/workflows/release-fleet-agent.yml](.github/workflows/release-fleet-agent.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [app/arcbox-api/README.md](app/arcbox-api/README.md)
- [app/arcbox-helper/src/server/fs_root.rs](app/arcbox-helper/src/server/fs_root.rs)
- [app/arcbox-helper/tests/e2e_fs_test.rs](app/arcbox-helper/tests/e2e_fs_test.rs)
- [fleet/arcbox-fleet-control-proto/buf.yaml](fleet/arcbox-fleet-control-proto/buf.yaml)
- [release-please-config.json](release-please-config.json)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/README.md](xtask/README.md)
- [xtask/src/commands/dev.rs](xtask/src/commands/dev.rs)
- [xtask/src/commands/macos.rs](xtask/src/commands/macos.rs)
- [xtask/src/commands/mod.rs](xtask/src/commands/mod.rs)
- [xtask/src/commands/release.rs](xtask/src/commands/release.rs)
- [xtask/src/commands/release/check_tool_updates.rs](xtask/src/commands/release/check_tool_updates.rs)
- [xtask/src/commands/release/fleet_asset.rs](xtask/src/commands/release/fleet_asset.rs)
- [xtask/src/commands/release/package_tarball.rs](xtask/src/commands/release/package_tarball.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page provides a high-level overview of the ArcBox automated pipelines, testing infrastructure, and release processes. The project utilizes GitHub Actions for continuous integration, cross-platform builds (macOS host and Linux guest), and automated code signing to ensure a seamless distribution of the ArcBox runtime.

## Automated Pipelines (CI/CD)

ArcBox employs a multi-track CI/CD strategy to handle the complexities of a macOS-based host application interacting with a Linux-based guest agent and a fleet management system.

### Continuous Integration
The primary CI workflow ensures code quality through standard Rust linting and unit testing. Due to the requirement for `Virtualization.framework`, these jobs run on Apple Silicon runners (`macos-26`) [.github/workflows/ci.yml:51]().
*   **Validation**: Runs `cargo fmt` and `cargo clippy` across the workspace, excluding the guest agent which requires cross-compilation [.github/workflows/ci.yml:80-89]().
*   **Proto Compatibility**: Uses `buf` to ensure that `arcbox-protocol` and `arcbox-fleet-control-proto` evolution remains wire-compatible and additive-only [.github/workflows/ci.yml:18-48](), [.github/workflows/ci.yml:118-144]().
*   **Testing**: Executes `cargo test` for all crates except the guest agent [.github/workflows/ci.yml:95]().
*   **Ad-hoc Signing**: For smoke testing within CI, the `arcbox-daemon` is signed with an ad-hoc signature and development entitlements [.github/workflows/ci.yml:97-101]().

### Release Pipelines
The release process is split into two independent tracks managed by `release-please` automation [.github/workflows/release-please.yml:1-30]():
1.  **Main Release**: Triggered by `v*` tags [.github/workflows/release.yml:1-6](). It builds macOS ARM64 host binaries (`abctl`, `arcbox-daemon`, `arcbox-helper`) and cross-compiles the guest agent (`arcbox-agent`) for `aarch64-unknown-linux-musl` [.github/workflows/release.yml:117-201]().
2.  **Fleet Agent Release**: Triggered by `fleet-agent-v*` tags [.github/workflows/release-fleet-agent.yml:1-13](). It builds and signs `arcbox-fleet-agent` for both macOS (ARM64/Intel) and Linux (AMD64/ARM64 musl) [.github/workflows/release-fleet-agent.yml:49-210]().

For details, see [CI/CD & Release Pipeline](#12.1).

**Sources:** [.github/workflows/ci.yml](), [.github/workflows/release.yml](), [.github/workflows/release-please.yml](), [.github/workflows/release-fleet-agent.yml]()

---

## Testing Infrastructure

ArcBox testing is divided into unit tests, integration tests for the virtualization stack, and end-to-end (E2E) compatibility tests.

### Docker API Compatibility
A dedicated workflow validates the `arcbox-daemon`'s Docker-compatible API. It starts the daemon in a headless mode (without a VM) to verify that HTTP endpoints respond correctly to standard Docker CLI requests [.github/workflows/docker-api-e2e.yml:53-58]().
*   **Endpoints Verified**: `/_ping`, `/version`, `/info`, and CRUD operations for `/volumes` and `/networks` [.github/workflows/docker-api-e2e.yml:75-184]().
*   **Tooling**: Validates interoperability with the official `docker` CLI tool [.github/workflows/docker-api-e2e.yml:186-202]().

### Development Orchestration (xtask)
The `xtask` crate serves as the repository-level automation entrypoint [xtask/README.md:1-6](). It provides commands for:
*   **Boot Assets**: Preparing `boot-assets/dev` from local checkouts or releases [xtask/src/main.rs:72-75](), [xtask/src/main.rs:129-130]().
*   **E2E Runner**: A stress runner for repeated E2E tests with artifact capture [xtask/src/main.rs:30-46]().
*   **Packaging**: The `package-tarball` command aggregates host and agent binaries into a signed distribution archive [xtask/src/commands/release/package_tarball.rs:10-67]().

For details, see [Test Infrastructure & E2E Testing](#12.2).

**Sources:** [.github/workflows/docker-api-e2e.yml](), [xtask/README.md](), [xtask/src/main.rs](), [xtask/src/commands/release/package_tarball.rs]()

---

## Code Signing & Security

Because ArcBox interacts with low-level system APIs and the macOS Hypervisor, all host binaries must be signed with specific identities and entitlements.

| Binary | Identifier | Entitlements | Role |
| :--- | :--- | :--- | :--- |
| `arcbox-daemon` | `com.arcboxlabs.desktop.daemon` | `arcbox.entitlements` | Required for `Virtualization.framework` [Makefile:83-88](). |
| `arcbox-helper` | `com.arcboxlabs.desktop.helper` | Standard | Privileged operations (routes, DNS) [Makefile:100-103](). |
| `abctl` | `com.arcboxlabs.desktop.cli` | Standard | User-facing CLI [Makefile:104-107](). |
| `arcbox-fleet-agent` | `com.arcboxlabs.fleet.agent` | Standard | Fleet runner service [.github/workflows/release-fleet-agent.yml:127-133](). |

The release pipeline automates the certificate import into a temporary keychain and signs binaries using the "Developer ID Application: ArcBox, Inc." identity [.github/workflows/release.yml:149-178]().

**Sources:** [Makefile](), [.github/workflows/release.yml](), [.github/workflows/release-fleet-agent.yml]()

---

## Code Entity Mapping

The following diagrams illustrate the relationship between CI/CD workflows and the resulting code artifacts.

### Build Artifact Flow
This diagram maps the `release.yml` and `release-fleet-agent.yml` jobs to the specific Cargo packages they produce.

```mermaid
graph TD
    subgraph "GitHub Actions Pipelines"
        MAIN_RELEASE["release.yml"]
        FLEET_RELEASE["release-fleet-agent.yml"]
    end

    subgraph "Cargo Workspace Packages"
        DAEMON_PKG["arcbox-daemon"]
        HELPER_PKG["arcbox-helper"]
        CLI_PKG["arcbox-cli"]
        AGENT_PKG["arcbox-agent"]
        FLEET_PKG["arcbox-fleet-agent"]
    end

    subgraph "Final Artifacts"
        MACOS_BUNDLE["arcbox-darwin-arm64.tar.gz"]
        LINUX_BIN["arcbox-fleet-agent-linux-musl"]
    end

    MAIN_RELEASE --> DAEMON_PKG
    MAIN_RELEASE --> HELPER_PKG
    MAIN_RELEASE --> CLI_PKG
    MAIN_RELEASE --> AGENT_PKG
    
    FLEET_RELEASE --> FLEET_PKG

    DAEMON_PKG --> MACOS_BUNDLE
    HELPER_PKG --> MACOS_BUNDLE
    CLI_PKG --> MACOS_BUNDLE
    AGENT_PKG --> MACOS_BUNDLE
    
    FLEET_PKG --> LINUX_BIN
```
**Sources:** [.github/workflows/release.yml:117-201](), [.github/workflows/release-fleet-agent.yml:49-154](), [xtask/src/commands/release/package_tarball.rs:17-36]()

### Test Harness Integration
This diagram bridges the E2E testing logic to the internal helper components that facilitate sandboxed testing.

```mermaid
graph LR
    subgraph "E2E Test Suite"
        E2E_FS["e2e_fs_test.rs"]
        FIXTURE["HelperFixture"]
    end

    subgraph "System Entities"
        HELPER_BIN["arcbox-helper (debug)"]
        TEST_ROOT["ARCBOX_HELPER_TEST_ROOT"]
    end

    subgraph "Helper Logic"
        FS_ROOT["FsRoot (server/fs_root.rs)"]
        CLIENT["arcbox-helper::client::Client"]
    end

    E2E_FS --> FIXTURE
    FIXTURE -- spawns --> HELPER_BIN
    FIXTURE -- configures --> TEST_ROOT
    HELPER_BIN -- uses --> FS_ROOT
    E2E_FS -- talks via --> CLIENT
    CLIENT -- RPC --> HELPER_BIN
```
**Sources:** [app/arcbox-helper/tests/e2e_fs_test.rs:27-88](), [app/arcbox-helper/src/server/fs_root.rs]()

---

