<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 7 Platform Support · fetched 2026-11-17 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document describes ReScript's multi-platform architecture and distribution strategy. ReScript supports multiple operating systems and CPU architectures through a sophisticated package distribution system.

## Overview

ReScript is designed to run on multiple platforms including macOS (Intel and ARM), Linux (x64 and ARM64), and Windows. The compiler toolchain is distributed through a main package with platform-specific binaries delivered via optional dependencies.

```mermaid
graph TB
    subgraph "Main Package"
        A["rescript npm package"]
        A --> B["Platform Detection<br/>optionalDependencies"]
    end
    
    subgraph "Platform-Specific Packages"
        B --> C["@rescript/darwin-arm64<br/>macOS ARM64"]
        B --> D["@rescript/darwin-x64<br/>macOS Intel"]
        B --> E["@rescript/linux-arm64<br/>Linux ARM64"]
        B --> F["@rescript/linux-x64<br/>Linux x64"]
        B --> G["@rescript/win32-x64<br/>Windows x64"]
    end
    
    subgraph "Binary Distribution"
        C --> H["Binaries<br/>bsc.exe, rescript.exe<br/>rescript-tools.exe<br/>ninja.exe, etc."]
        D --> H
        E --> H
        F --> H
        G --> H
    end
```

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json](), [packages/@rescript/darwin-x64/package.json](), [packages/@rescript/linux-arm64/package.json](), [packages/@rescript/linux-x64/package.json](), [packages/@rescript/win32-x64/package.json]()

## Platform-Specific Packages

ReScript uses a modern npm distribution approach with platform-specific packages. Instead of bundling all platform binaries in a single package (which would result in large download sizes), ReScript uses npm's `optionalDependencies` feature to automatically download only the binaries needed for the user's platform.

### Supported Platforms

ReScript officially supports the following platforms:

| Package Name | Operating System | Architecture | npm Package |
|--------------|------------------|--------------|-------------|
| darwin-arm64 | macOS | ARM64 (Apple Silicon) | @rescript/darwin-arm64 |
| darwin-x64 | macOS | x86_64 (Intel) | @rescript/darwin-x64 |
| linux-arm64 | Linux | ARM64 | @rescript/linux-arm64 |
| linux-x64 | Linux | x86_64 | @rescript/linux-x64 |
| win32-x64 | Windows | x86_64 | @rescript/win32-x64 |

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json:44-49](), [packages/@rescript/darwin-x64/package.json:44-49](), [packages/@rescript/linux-arm64/package.json:44-49](), [packages/@rescript/linux-x64/package.json:44-49](), [packages/@rescript/win32-x64/package.json:44-49]()

### Package Structure

Each platform-specific package follows the same structure:

```mermaid
graph TD
    A["@rescript/{platform}-{arch}"] --> B["bin.js<br/>Entry point"]
    A --> C["bin.d.ts<br/>TypeScript definitions"]
    A --> D["bin/<br/>Directory containing binaries"]
    D --> E["bsc.exe<br/>Core compiler"]
    D --> F["rescript.exe<br/>CLI tool"]
    D --> G["rescript-tools.exe<br/>Developer tools"]
    D --> H["rescript-editor-analysis.exe<br/>Editor integration"]
    D --> I["ninja.exe<br/>Build system"]
    D --> J["rescript-legacy.exe<br/>Legacy build system"]
    D --> K["bsb_helper.exe<br/>Build system helper"]
```

Sources: [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/@rescript/darwin-arm64/package.json:50-54]()

## Installation and Platform Detection

When a user installs the `rescript` npm package, npm automatically detects the user's platform and installs the appropriate platform-specific package as an optional dependency. This approach significantly reduces download size since users only download binaries for their specific platform.

### Platform Detection Flow

```mermaid
sequenceDiagram
    participant User
    participant npm
    participant rescript
    participant PlatformPackage
    
    User->>npm: npm install rescript
    npm->>rescript: Install main package
    npm->>npm: Detect platform/architecture
    alt macOS ARM64
        npm->>PlatformPackage: Install @rescript/darwin-arm64
    else macOS Intel
        npm->>PlatformPackage: Install @rescript/darwin-x64
    else Linux ARM64
        npm->>PlatformPackage: Install @rescript/linux-arm64
    else Linux x64
        npm->>PlatformPackage: Install @rescript/linux-x64
    else Windows x64
        npm->>PlatformPackage: Install @rescript/win32-x64
    end
    PlatformPackage->>User: Platform-specific binaries available
```

Sources: [package.json:78-84]()

## Version Synchronization

All platform-specific packages are versioned in sync with the main `rescript` package. This ensures compatibility between the main package and the platform-specific binaries.

```mermaid
graph TD
    A["yarn.config.cjs<br/>Version enforcement"] --> B["package.json<br/>Main package version"]
    A --> C["compiler/common/bs_version.ml<br/>OCaml compiler version"]
    A --> D["rewatch/Cargo.toml<br/>Rust build system version"]
    A --> E["Platform packages<br/>@rescript/*/package.json"]
    
    B --> F["CI/CD Validation"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Release Process"]
```

Sources: [yarn.config.cjs:16-95](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

## System Requirements

ReScript has the following system requirements:

| Requirement | Minimum Version |
|-------------|----------------|
| Node.js | 20.11.0 or later |
| Operating System | macOS, Linux, or Windows |
| Architecture | x86_64 or ARM64 (platform dependent) |

Sources: [package.json:37-39](), [packages/@rescript/darwin-arm64/package.json:41-43]()

## Building from Source

For information about building ReScript from source for different platforms, see [Development and Building](#6).

## Troubleshooting Platform Issues

If you encounter issues with platform-specific binaries, check the following:

1. Ensure you're using a supported platform and architecture
2. Verify that Node.js meets the minimum version requirement (20.11.0+)
3. Check that the appropriate platform package was installed correctly

If the platform package is missing, you may see an error message indicating that the platform binaries could not be found. This can happen if:

- You're using an unsupported platform
- npm failed to detect your platform correctly
- The platform package failed to download or install

Sources: [CHANGELOG.md:78-80]()

## Platform-Specific Considerations

### macOS

- Both Intel (x64) and Apple Silicon (arm64) are supported
- Native performance on Apple Silicon requires the arm64 package

### Linux

- Both x64 and arm64 architectures are supported
- Requires glibc compatibility

### Windows

- Only x64 architecture is currently supported
- Uses Windows-specific executable extensions

Sources: [packages/@rescript/darwin-arm64/package.json](), [packages/@rescript/darwin-x64/package.json](), [packages/@rescript/linux-arm64/package.json](), [packages/@rescript/linux-x64/package.json](), [packages/@rescript/win32-x64/package.json]()

## Package Distribution Architecture

The platform-specific package approach was introduced to significantly reduce download sizes. Previously, all platform binaries were included in a single package, resulting in unnecessarily large downloads.

```mermaid
graph TB
    subgraph "Before v12"
        A1["rescript npm package"] --> B1["All platform binaries<br/>bundled together"]
        B1 --> C1["Large download size<br/>Unused binaries"]
    end
    
    subgraph "After v12"
        A2["rescript npm package"] --> B2["Platform detection<br/>optionalDependencies"]
        B2 --> C2["Only required binaries<br/>downloaded"]
        C2 --> D["Smaller download size"]
        C2 --> E["Faster installation"]
    end
```

Sources: [CHANGELOG.md:273-274]()

## Conclusion

ReScript's platform support strategy ensures efficient distribution of binaries while supporting multiple operating systems and architectures. The use of platform-specific packages as optional dependencies allows for smaller downloads and faster installation, while maintaining compatibility across all supported platforms.

---

