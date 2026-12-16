<!-- source: DeepWiki mcp.deepwiki.com · repo ssut/payload-dumper-go · page 5 Build and Release · fetched 2026-11-16 -->

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/goreleaser.yml](.github/workflows/goreleaser.yml)
- [.goreleaser.yml](.goreleaser.yml)

</details>



This page documents the build and release process for payload-dumper-go, covering the automated cross-platform build system, release workflow, and platform support. For information about installing and using the pre-built binaries, see [Getting Started](#2).

## Overview

payload-dumper-go uses GitHub Actions and GoReleaser to automate builds and releases across multiple platforms and architectures. The system creates statically linked binaries for Windows, Linux, and macOS on different architectures, enabling broad platform compatibility.

```mermaid
flowchart TD
    A["Git Tag Push"] --> B["GitHub Actions Workflow"]
    B --> C["MacOS SDK Preparation"]
    B --> D["Cross-Compilation Setup"]
    C --> E["GoReleaser Execution"]
    D --> E
    E --> F["Build Binaries"]
    F --> G["Generate Checksums"]
    G --> H["Create GitHub Release"]

    subgraph "Supported Platforms"
        F --> I["Windows (AMD64)"]
        F --> J["Linux (AMD64)"]
        F --> K["Linux (ARMv7)"]
        F --> L["Linux (ARM64)"]
        F --> M["macOS (AMD64)"]
        F --> N["macOS (ARM64)"]
    end
```

Sources: [.github/workflows/goreleaser.yml:1-146](), [.goreleaser.yml:1-72]()

## Workflow Architecture

The build and release process consists of two main GitHub Actions workflows:

1. **CI Build** - Triggered on every push and pull request
2. **Release** - Triggered when a tag is pushed to the repository

### CI Build Workflow

The CI build workflow is a simple process that builds the project on Ubuntu to verify that changes compile successfully.

```mermaid
flowchart LR
    A["Push/Pull Request"] --> B["Install Dependencies"]
    B --> C["Build Project"]
```

Sources: [.github/workflows/build.yml:1-19]()

### Release Workflow

The release workflow is more complex and is designed to create cross-platform binaries:

```mermaid
flowchart TD
    A["Tag Push"] --> B["GitHub Actions Trigger"]
    
    B --> C["macos-sdk Job"]
    C --> C1["Package MacOSX SDK"]
    C1 --> C2["Upload SDK Artifact"]
    
    C2 --> D["goreleaser Job"]
    D --> D1["Install Dependencies"]
    D --> D2["Setup Cross-Compilation"]
    D2 --> D2a["Linux ARMv7 Environment"]
    D2 --> D2b["Linux ARM64 Environment"]
    D2 --> D2c["Darwin AMD64 Environment"]
    D2 --> D2d["Darwin ARM64 Environment"]
    D --> D3["Run GoReleaser"]
    D3 --> E["Create GitHub Release"]
```

Sources: [.github/workflows/goreleaser.yml:1-146]()

## Supported Platforms

The build system produces binaries for the following platforms and architectures:

| OS | Architecture | Compiler | Static Linking |
|----|--------------|----------|----------------|
| Windows | AMD64 | x86_64-w64-mingw32-gcc | Yes |
| Linux | AMD64 | Native GCC | Yes |
| Linux | ARMv7 | arm-linux-gnueabi-gcc | Yes |
| Linux | ARM64 | aarch64-linux-gnu-gcc | Yes |
| macOS | AMD64 | o64-clang (osxcross) | Partial |
| macOS | ARM64 | oa64-clang (osxcross) | Partial |

Sources: [.goreleaser.yml:6-71]()

## Cross-Compilation Environment

The release workflow uses a Fedora container to set up cross-compilation environments for all target platforms:

```mermaid
graph TD
    subgraph "Fedora Container"
        A["Install Dependencies"]
        B["Setup Linux ARMv7 Toolchain"]
        C["Setup Linux ARM64 Toolchain"]
        D["Setup osxcross (macOS SDK)"]
        E["Build XZ Libraries for All Platforms"]

        A --> B
        A --> C
        A --> D
        B --> E
        C --> E
        D --> E
    end

    E --> F["GoReleaser"]
    F --> G["Platform-Specific Builds"]
```

Sources: [.github/workflows/goreleaser.yml:31-133]()

### Cross-Compilation Setup Details

The build system sets up specialized environments for each target platform:

1. **Linux ARMv7**: Uses Fedora's COPR repository for ARM toolchain and builds XZ library statically
2. **Linux ARM64**: Uses Fedora's COPR repository for AArch64 toolchain and builds XZ library statically
3. **macOS (Darwin)**: Uses osxcross to provide cross-compilation capabilities for macOS targets

For macOS compilation, the workflow has these specific steps:

1. Package MacOSX SDK on a macOS runner
2. Cache the SDK to speed up future builds
3. Download and build osxcross with the SDK
4. Use osxcross to compile XZ libraries for both AMD64 and ARM64 macOS targets

Sources: [.github/workflows/goreleaser.yml:9-133]()

## GoReleaser Configuration

GoReleaser handles the actual build process using the prepared cross-compilation environments. The configuration specifies multiple build targets with platform-specific settings:

```mermaid
classDiagram
    class GoReleaserConfig {
        checksum
        env
        builds
    }
    
    class Build {
        id
        env
        goos
        goarch
        ldflags
    }
    
    GoReleaserConfig "1" -- "6" Build : contains
    
    class WindowsAMD64Build {
        id: "build-windows-amd64"
        env: CC=x86_64-w64-mingw32-gcc
        goos: "windows"
        goarch: "amd64"
    }
    
    class LinuxAMD64Build {
        id: "build-linux-amd64"
        goos: "linux"
        goarch: "amd64"
    }
    
    class LinuxARMv7Build {
        id: "build-linux-armv7"
        env: CC=arm-linux-gnueabi-gcc
        goos: "linux"
        goarch: "arm"
        goarm: "7"
    }
    
    class LinuxARM64Build {
        id: "build-linux-arm64"
        env: CC=aarch64-linux-gnu-gcc
        goos: "linux"
        goarch: "arm64"
    }
    
    class DarwinAMD64Build {
        id: "build-darwin-amd64"
        env: CC=o64-clang
        goos: "darwin"
        goarch: "amd64"
    }
    
    class DarwinARM64Build {
        id: "build-darwin-arm64"
        env: CC=oa64-clang
        goos: "darwin"
        goarch: "arm64"
    }
    
    Build <|-- WindowsAMD64Build
    Build <|-- LinuxAMD64Build
    Build <|-- LinuxARMv7Build
    Build <|-- LinuxARM64Build
    Build <|-- DarwinAMD64Build
    Build <|-- DarwinARM64Build
```

Sources: [.goreleaser.yml:1-72]()

Key aspects of the GoReleaser configuration:

1. **Static Linking**: Windows and Linux builds use static linking to maximize portability
2. **Environment Variables**: Each build target sets environment variables to:
   - Specify the cross-compiler (CC/CXX)
   - Set include and library paths for dependencies
   - Configure PATH for tools like osxcross
3. **Checksum Generation**: SHA256 checksums are generated for all release files

Sources: [.goreleaser.yml:1-72]()

## Release Workflow Trigger

The release process is triggered automatically when a Git tag is pushed to the repository:

```mermaid
sequenceDiagram
    actor Developer
    participant Git
    participant GitHub
    participant Actions
    participant Release

    Developer->>Git: git tag v1.2.3
    Developer->>Git: git push origin v1.2.3
    Git->>GitHub: Push tag
    GitHub->>Actions: Trigger workflow on tag
    Actions->>Actions: Run macos-sdk job
    Actions->>Actions: Run goreleaser job
    Actions->>Release: Create GitHub release
    Release->>Release: Upload binaries
    Release->>Release: Generate checksums
```

Sources: [.github/workflows/goreleaser.yml:3-6]()

## Build Dependencies

The build system requires various development tools and libraries to create cross-platform binaries:

| Dependency Type | Purpose | Examples |
|-----------------|---------|----------|
| Compilers | Cross-compilation | GCC, Clang, mingw |
| Build Tools | Code generation and compilation | Autoconf, Make, CMake |
| Libraries | Dependencies for payload processing | XZ, openssl |
| Packaging | Platform-specific packaging | osxcross |

Sources: [.github/workflows/goreleaser.yml:38-44]()

## Build Artifacts

Each release produces the following artifacts:

1. Platform-specific binaries (Windows .exe, Linux and macOS executables)
2. A checksums file (`payload-dumper-go_sha256checksums.txt`)
3. Source code archives (automatically generated by GitHub)

Sources: [.goreleaser.yml:1-3]()

## Caching Strategy

To optimize build performance, the workflow uses GitHub Actions caching:

1. **MacOS SDK Cache**: Caches the packaged MacOSX SDK used by osxcross
2. **osxcross Target Cache**: Caches the built osxcross toolchain

This approach significantly reduces build times for subsequent releases by reusing previously built components.

Sources: [.github/workflows/goreleaser.yml:12-16](), [.github/workflows/goreleaser.yml:84-88]()

## Conclusion

The build and release system for payload-dumper-go is designed to support a wide range of platforms with minimal manual intervention. Through the combination of GitHub Actions and GoReleaser, the project automatically produces optimized, platform-specific binaries whenever a new tag is pushed to the repository.

---

