<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [changelog](changelog)
- [host/cmake/set_release.cmake](host/cmake/set_release.cmake)
- [tools/RELEASENOTES](tools/RELEASENOTES)
- [tools/deploy-nightly.sh](tools/deploy-nightly.sh)
- [tools/ubertooth-release.sh](tools/ubertooth-release.sh)
- [tools/ubertooth-release.txt](tools/ubertooth-release.txt)

</details>



This page provides an overview of the development processes, tools, and workflows used in the Ubertooth project. It covers the essential information needed for developers who want to contribute to the project, understand the build systems, or work with the release process.

For detailed instructions on building the software from source, see [Building from Source](#6.1). For information about the contribution process and development workflow, see [Contributing and Development Workflow](#6.2). For details about how releases are created and deployed, see [Release Process](#6.3).

## Development Environment Overview

The Ubertooth project uses a multi-component development setup with separate build systems for firmware and host software. Development follows a standard GitHub-based workflow with automated testing and release processes.

### Development Workflow

```mermaid
graph TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Repository"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code"]
    CODE --> BUILD["Local Build & Test"]
    BUILD --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> CI["GitHub Actions CI"]
    CI --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Master"]
    MERGE --> RELEASE["Release Process"]
    
    BUILD --> HOSTBUILD["CMake Build (Host)"]
    BUILD --> FWBUILD["Make Build (Firmware)"]
    
    CI --> HOSTCI["Host Software Tests"]
    CI --> FWCI["Firmware Build Tests"]
```

Sources: [README.md:20-33](), [.github/workflows/build.yml:1-105]()

## Repository Structure and Version Control

The project is hosted on GitHub and uses Git for version control. The repository contains both firmware and host software components with their respective build systems.

### Version Management

The project uses a combination of release tags and Git commit hashes for version identification. The version string is managed through `set_release.cmake` which automatically determines the version based on the Git state.

```mermaid
graph LR
    GITREPO["Git Repository"] --> SETRELEASE["set_release.cmake"]
    SETRELEASE --> GITCOMMIT["Git Commit Hash"]
    SETRELEASE --> RELEASETAG["Release Tag"]
    SETRELEASE --> DIRTYFLAG["Dirty Flag"]
    
    GITCOMMIT --> VERSIONSTRING["Version String"]
    RELEASETAG --> VERSIONSTRING
    DIRTYFLAG --> VERSIONSTRING
    
    VERSIONSTRING --> HOSTBUILD["Host Software Build"]
    VERSIONSTRING --> FWBUILD["Firmware Build"]
```

Sources: [host/cmake/set_release.cmake:1-36]()

## Build Systems

The project employs two distinct build systems tailored for their respective components:

### Host Software Build System

The host software uses CMake for cross-platform builds. The build system handles dependency detection, version string generation, and library linking.

| Component | Build System | Key Files |
|-----------|--------------|-----------|
| libubertooth | CMake | `host/libubertooth/src/CMakeLists.txt` |
| ubertooth-tools | CMake | `host/ubertooth-tools/CMakeLists.txt` |
| Python tools | CMake + setuptools | `host/python/` |

### Firmware Build System

The firmware uses traditional Makefiles with support for multiple board targets and build configurations.

| Target | Build Configuration | Output |
|--------|-------------------|---------|
| UBERTOOTH_ONE | Default | `bluetooth_rxtx.hex`, `.bin`, `.dfu` |
| UBERTOOTH_ONE | RX_ONLY | `bluetooth_rx_only.*` |
| Bootloader | Default | `bootloader.*` |

Sources: [.github/workflows/build.yml:43-73](), [tools/ubertooth-release.sh:34-56]()

## Continuous Integration and Testing

The project uses GitHub Actions for automated building and testing across multiple platforms.

### CI/CD Pipeline

```mermaid
graph TD
    TRIGGER["Push/PR/Schedule"] --> MATRIX["Build Matrix"]
    MATRIX --> MACOS["macOS Build"]
    MATRIX --> UBUNTU["Ubuntu Build"]
    
    MACOS --> HOSTMAC["Host Software"]
    MACOS --> FWMAC["Firmware"]
    
    UBUNTU --> HOSTUBUNTU["Host Software"]
    UBUNTU --> FWUBUNTU["Firmware"]
    
    HOSTMAC --> LIBBTBB["Build libbtbb"]
    LIBBTBB --> CMAKE["CMake Configure"]
    CMAKE --> BUILDHOSTSW["Build Host Software"]
    
    FWMAC --> INSTALLDEPS["Install ARM Toolchain"]
    INSTALLDEPS --> MAKEFW["Make Firmware"]
```

The CI system automatically builds both host software and firmware on macOS and Ubuntu platforms, ensuring cross-platform compatibility.

Sources: [.github/workflows/build.yml:1-105]()

## USB API Versioning

The project implements USB API versioning to ensure compatibility between firmware and host software components. This prevents issues when firmware and host tools are mismatched.

### API Version Management

The USB API version is incremented when incompatible changes are made to the communication protocol between firmware and host software. As of the latest release, the API version is 1.07.

```mermaid
graph LR
    FIRMWARE["Firmware"] --> USBAPI["USB API v1.07"]
    HOSTTOOLS["Host Tools"] --> USBAPI
    USBAPI --> VERSIONCHECK["Version Check"]
    VERSIONCHECK --> COMPATIBLE["Compatible Operation"]
    VERSIONCHECK --> ERROR["Version Mismatch Error"]
```

Sources: [tools/RELEASENOTES:28-36](), [changelog:8]()

## Release Management

The project follows a structured release process with automated build generation and artifact creation. Releases are tagged with version numbers and include pre-compiled firmware binaries.

### Release Artifacts

Each release includes:
- Source code archive
- Pre-compiled firmware binaries for Ubertooth One
- Documentation
- Release notes

The release process is primarily automated through the `ubertooth-release.sh` script, which handles building firmware, generating documentation, and creating release archives.

Sources: [tools/ubertooth-release.sh:1-75](), [tools/ubertooth-release.txt:1-16]()

## Development Dependencies

### Host Software Dependencies

| Platform | Required Packages |
|----------|------------------|
| Ubuntu | `libfftw3-dev`, `libusb-1.0-0-dev` |
| macOS | `fftw` (via Homebrew) |
| Common | libbtbb (companion library) |

### Firmware Dependencies

| Platform | Required Packages |
|----------|------------------|
| Ubuntu | `gcc-arm-none-eabi`, `dfu-util` |
| macOS | `arm-none-eabi-gcc`, `dfu-util` (via Homebrew) |
| Common | PyYAML (for some build scripts) |

Sources: [.github/workflows/build.yml:33-98]()

## Support and Community

Development support is available through multiple channels:

- **GitHub Issues**: Primary venue for bug reports and feature requests
- **Discord**: Community discussions and development chat
- **Documentation**: Comprehensive documentation on Read the Docs

Technical support requests receive a two-week response time commitment from Great Scott Gadgets employees when labeled appropriately on GitHub.

Sources: [README.md:24-33]()

---

