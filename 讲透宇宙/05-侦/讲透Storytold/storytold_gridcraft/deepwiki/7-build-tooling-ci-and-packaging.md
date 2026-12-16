<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 7 Build Tooling, CI and Packaging · fetched 2026-11-16 -->

# Build Tooling, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/releasing.md](docs/releasing.md)

</details>



This page provides a high-level overview of GridCraft's build tooling, Continuous Integration (CI) workflows, and multi-platform packaging strategies. It covers the `xtask` automation suite, the structure and purpose of CI pipelines, and the methods used to package GridCraft for various operating systems and the web. Detailed explanations for each topic are provided in dedicated child pages.

## xtask Automation

GridCraft leverages `cargo xtask` for a variety of automation tasks, streamlining development and ensuring code quality. These tasks range from enforcing architectural layering to managing versioning and generating documentation. `xtask` commands act as quality gates, ensuring that the codebase adheres to defined standards before integration or release. For details, see [xtask Automation](#7.1).

Sources:
- [docs/releasing.md:48-50]()
- [docs/releasing.md:67-69]()

## CI Workflows

The Continuous Integration system for GridCraft is defined by GitHub Actions workflows, primarily `release.yml`. This workflow orchestrates the build, testing, and packaging process for all supported platforms upon pushes to the `release` branch. It incorporates environment-specific policies for secrets management and ensures that artifacts are signed and notarized where applicable. Other workflows handle specific platform builds or linting tasks. For details, see [CI Workflows](#7.2).

### Release Workflow Overview

The `release.yml` workflow is central to GridCraft's CI/CD pipeline. It defines a Directed Acyclic Graph (DAG) of jobs that execute sequentially or in parallel, ensuring all necessary steps are completed for a release.

```mermaid
graph TD
    A[Trigger: Push to `release` branch or manual dispatch] --> B{Resolve Version};
    B --> C[macOS Build, Sign, Notarize];
    B --> D[Windows x64 Build, Sign, Package];
    B --> E[Windows x86 Build, Sign, Package];
    B --> F[Windows ARM64 Cross-compile, Sign, Package];
    B --> G[Linux x86_64 Build & Package];
    B --> H[Linux aarch64 Build & Package];
    B --> I[Flatpak x86_64 Build];
    B --> J[Flatpak aarch64 Build];
    B --> K[FreeBSD x86_64 Build];
    B --> L[Web Build];

    C --> M[Upload macOS Artifacts];
    D --> N[Upload Windows x64 Artifacts];
    E --> O[Upload Windows x86 Artifacts];
    F --> P[Upload Windows ARM64 Artifacts];
    G --> Q[Upload Linux x86_64 Artifacts];
    H --> R[Upload Linux aarch64 Artifacts];
    I --> S[Upload Flatpak x86_64 Artifacts];
    J --> T[Upload Flatpak aarch64 Artifacts];
    K --> U[Upload FreeBSD Artifacts];
    L --> V[Upload Web Artifacts];

    M & N & O & P & Q & R & S & T & U & V --> W[Create/Update Draft GitHub Release];

    subgraph "Signing and Notarization (Release Environment)"
        C; D; E; F; W;
    end
```
Sources:
- [.github/workflows/release.yml:1-386]()
- [docs/releasing.md:3-6]()

## Platform Packaging

GridCraft is designed for multi-platform deployment, with dedicated packaging scripts for each target environment. This includes generating macOS `.app` bundles and `.dmg` installers with notarization, Windows WiX MSI installers, various Linux packages (AppImage, deb, rpm, Flatpak), FreeBSD archives, and a web bundle. Each packaging process is tailored to the platform's conventions and requirements, often incorporating application icons and other assets. For details, see [Platform Packaging](#7.3).

### Packaging Artifacts Overview

GridCraft produces a comprehensive set of artifacts for various platforms and architectures, ensuring broad compatibility.

| Platform | Artifacts | Built on |
|---|---|---|
| macOS 11+ (universal: Apple silicon + Intel) | `gridcraft-<v>-macos-universal.dmg`, `gridcraft-cli-<v>-macos-universal.zip` | `macos-15` |
| Windows 10+ x64 | `gridcraft-<v>-windows-x64.msi`, `gridcraft-<v>-windows-x64-portable.zip` | `windows-latest` |
| Windows 10+ x86 (32-bit) | `gridcraft-<v>-windows-x86.msi`, `gridcraft-<v>-windows-x86-portable.zip` | `windows-latest` |
| Windows 11 ARM64 | `gridcraft-<v>-windows-arm64.msi`, `…-portable.zip` (cross-compiled, signed like x64) | `windows-latest`; installed and run on `windows-11-arm` by `windows-arm64.yml` |
| Linux x86_64 | `gridcraft-<v>-linux-x86_64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04` |
| Linux aarch64 | `gridcraft-<v>-linux-aarch64.{AppImage,AppImage.zsync,deb,rpm,tar.gz}` | `ubuntu-22.04-arm` |
| Flatpak x86_64, aarch64 | `gridcraft-<v>-linux-<arch>.flatpak` (repackages the Linux tarball) | `ubuntu-24.04`, `ubuntu-24.04-arm` |
| FreeBSD 14 x86_64 | `gridcraft-<v>-freebsd-x86_64.tar.gz` | FreeBSD 14.3 VM (`freebsd.yml`, called by `release.yml`) |
| Web | `gridcraft-web-<v>.zip` (static site; see `packaging/web/README.md`) | `ubuntu-latest` |

Sources:
- [docs/releasing.md:77-87]()

## Release Process

The release process for GridCraft follows a defined playbook, ensuring consistency and reliability. This involves specific steps such as version bumping, merging code into the `release` branch, verifying generated artifacts, and publishing draft releases on GitHub. The process is designed to be robust, with mechanisms for testing release candidates and handling signing and notarization requirements. For details, see [Release Process](#7.4).

### Release Playbook

```mermaid
graph TD
    A[Developer bumps version on `main` branch using `cargo xtask version set`] --> B{Commit and Merge to `main`};
    B --> C[Merge `main` into `release` branch];
    C --> D{GitHub Actions `release.yml` workflow triggered};
    D --> E[Build, Sign, Notarize for macOS];
    D --> F[Build, Sign, Package for Windows (x64, x86, ARM64)];
    D --> G[Build and Package for Linux (AppImage, deb, rpm, tar.gz)];
    D --> H[Build and Package for Flatpak];
    D --> I[Build and Package for FreeBSD];
    D --> J[Build Web Bundle];
    E & F & G & H & I & J --> K[Upload all artifacts];
    K --> L[Create/Update Draft GitHub Release `GridCraft v<version>`];
    L --> M{Maintainer reviews draft release: artifacts, checksums, parity delta};
    M -- "Issues found" --> N[Push to `release` again to rebuild/replace assets];
    M -- "No issues" --> O[Maintainer publishes draft release on GitHub];
    O --> P[Tag `v<version>` created];
```
Sources:
- [docs/releasing.md:43-74]()

---

