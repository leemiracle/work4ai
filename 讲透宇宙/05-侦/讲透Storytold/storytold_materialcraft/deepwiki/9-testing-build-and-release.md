<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 9 Testing, Build and Release · fetched 2026-11-16 -->

# Testing, Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [crates/ui-egui/src/view2d.rs](crates/ui-egui/src/view2d.rs)
- [crates/ui-egui/tests/snapshot.rs](crates/ui-egui/tests/snapshot.rs)
- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/flatpak-oci.sh](packaging/linux/flatpak-oci.sh)

</details>



This page provides a high-level overview of the quality assurance, cross-platform packaging, and distribution pipelines for MaterialCraft. The system relies on automated UI testing via `egui_kittest` harnesses, multi-platform packaging scripts, and GitHub Actions-driven releases orchestrated through workspace tooling.

For deep technical details, see the child pages:
- [Test Strategy and Snapshot Testing](#9.1)
- [Packaging per Platform](#9.2)
- [Release Process](#9.3)

Sources: [README.md:27-35](), [docs/releasing.md:1-5]()

---

## 9.1 Test Strategy and Snapshot Testing

MaterialCraft utilizes a multi-layered testing strategy encompassing unit tests, engine integration tests, and visual snapshot testing for the user interface. The UI snapshot harness is built on `egui_kittest`, simulating user inputs, pointer actions, and frame stepping to verify rendering outcomes and interaction correctness without manual intervention [crates/ui-egui/tests/snapshot.rs:37-52](). 

Continuous integration workflows handle cross-platform test execution, while code quality and static analysis are enforced via external scanners like SonarCloud [README.md:33](). For details on test harnesses, test suites, and CI pipeline topologies, see [Test Strategy and Snapshot Testing](#9.1).

Sources: [crates/ui-egui/tests/snapshot.rs:37-94](), [README.md:33]()

---

## 9.2 Packaging per Platform

The distribution pipeline targets multiple operating systems and environments, building native desktop packages as well as web builds. Platform-specific packaging logic—such as AppImage, Flatpak, and OCI container layout generation for Linux [packaging/linux/flatpak-oci.sh:1-66](), MSI/ZIP bundles for Windows, DMG bundles for macOS, FreeBSD archives, and WebAssembly packages via Trunk—is encapsulated under the `packaging/` directory [docs/releasing.md:97-109]().

Each packaging script performs smoke tests, verifying that binary entrypoints like `materialcraft` and `materialcraft-cli` execute correctly and report their version strings [docs/releasing.md:110-115](). For complete instructions on platform-specific packaging parameters, icons, and signing setups, see [Packaging per Platform](#9.2).

Sources: [docs/releasing.md:97-115](), [packaging/linux/flatpak-oci.sh:1-39]()

---

## 9.3 Release Process

Releases are managed through workspace versioning commands (`cargo xtask version`) [docs/releasing.md:43-46](), explicit branch promotion to the `release` branch [docs/releasing.md:53-58](), and automated GitHub Actions workflows defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-11]() [docs/releasing.md:3-4](). 

The release pipeline handles code signing, platform notarization (such as Apple `notarytool` integration and Windows Azure Trusted Signing) [docs/releasing.md:28-31](), artifact creation, and publication of draft GitHub Releases. For step-by-step release manager checklists and secret configurations, see [Release Process](#9.3).

Sources: [.github/workflows/release.yml:1-54](), [docs/releasing.md:3-65]()

---

### Pipeline and Distribution Architecture

```mermaid
graph TD
    subgraph "Workspace & QA"
        A[CargoWorkspace] -->|cargo xtask| B[MaterialCraftApp]
        B -->|egui_kittest Harness| C[snapshot.rs]
    end
    
    subgraph "CI & Release Pipelines"
        D[release.yml] -->|Build & Test| E[Platform Packaging Scripts]
        E -->|packaging/linux/flatpak-oci.sh| F[Flatpak/OCI Container]
        E -->|packaging/macos/package.sh| G[macOS DMG & CLI Zip]
        E -->|packaging/windows/package.ps1| H[Windows MSI & Portable]
    end

    C -.->|Validates UI State| D
    
    classDef default stroke:#000,fill:#fff;
```
Sources: [.github/workflows/release.yml:1-54](), [crates/ui-egui/tests/snapshot.rs:37-52](), [packaging/linux/flatpak-oci.sh:1-40](), [docs/releasing.md:97-109]()

---

