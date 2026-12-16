<!-- source: DeepWiki mcp.deepwiki.com · repo elm/compiler · page 5 Installation and Distribution · fetched 2026-11-17 -->

# Installation and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [installers/linux/Dockerfile](installers/linux/Dockerfile)
- [installers/npm/.gitignore](installers/npm/.gitignore)
- [installers/npm/PUBLISHING.md](installers/npm/PUBLISHING.md)
- [installers/npm/bin/elm](installers/npm/bin/elm)
- [installers/npm/binary.js](installers/npm/binary.js)
- [installers/npm/install.js](installers/npm/install.js)
- [installers/npm/package.json](installers/npm/package.json)

</details>



This document explains how the Elm compiler is packaged, distributed, and installed across different platforms. It covers the architecture of the installation system, the npm package structure, and the binary distribution process.

For details about package publishing and the package registry, see [Package Publishing](#3.4).

## 1. Distribution Architecture Overview

The Elm compiler is distributed through two primary methods:
1. Pre-built binaries for different platforms via GitHub releases
2. An npm package system that downloads the appropriate binary for the user's platform

The distribution system aims to make installation as simple as possible while supporting multiple platforms (macOS x64/ARM, Linux x64/ARM, Windows x64).

```mermaid
flowchart TD
    subgraph "Distribution Architecture"
        A["GitHub Release"] --> B1["Linux Binary"]
        A --> B2["macOS Intel Binary"]
        A --> B3["macOS ARM Binary"]
        A --> B4["Windows Binary"]
        
        B1 --> C1["@elm_binaries/linux_x64"]
        B2 --> C2["@elm_binaries/darwin_x64"]
        B3 --> C3["@elm_binaries/darwin_arm64"]
        B4 --> C4["@elm_binaries/win32_x64"]
        
        C1 --> D["Main NPM Package (elm)"]
        C2 --> D
        C3 --> D
        C4 --> D
        
        D --> E["Global 'elm' Command"]
    end
```

Sources: [installers/npm/package.json](), [installers/npm/PUBLISHING.md:1-84]()

## 2. Binary Package System

The Elm distribution uses a two-tier npm package system consisting of:

1. A main `elm` package that contains the installer logic
2. Platform-specific binary packages that contain the actual Elm executable

### 2.1 Binary Packages

Each binary package is scoped under `@elm_binaries` and named according to the platform it supports:

| Binary Package | Platform | CPU Architecture |
|----------------|----------|------------------|
| `@elm_binaries/darwin_arm64` | macOS | ARM64 (Apple Silicon) |
| `@elm_binaries/darwin_x64` | macOS | x64 (Intel) |
| `@elm_binaries/linux_x64` | Linux | x64 |
| `@elm_binaries/win32_x64` | Windows | x64 |

Each binary package specifies its OS and CPU compatibility in its package.json, ensuring that npm only installs the appropriate package for the user's platform.

Sources: [installers/npm/package.json:37-43](), [installers/npm/PUBLISHING.md:7-26]()

### 2.2 Main npm Package Structure

The main `elm` npm package has the following structure:

```mermaid
graph TD
    subgraph "Main npm Package (elm)"
        A["package.json"] --> B["install.js"]
        B --> C["binary.js"]
        A --> D["bin/elm"]
        C --> D
    end
```

Key files:
- `package.json`: Declares the package metadata and optional dependencies on binary packages
- `install.js`: A simple entry point that runs the binary setup logic
- `binary.js`: Core logic for platform detection and binary setup
- `bin/elm`: Script that serves as the entry point for running the Elm compiler

Sources: [installers/npm/package.json:1-44](), [installers/npm/install.js](), [installers/npm/binary.js](), [installers/npm/bin/elm]()

## 3. NPM Installation Process

The npm installation process is designed to handle different platforms and provide helpful error messages when installation fails.

```mermaid
flowchart TD
    subgraph "NPM Installation Process"
        A["npm install elm"] --> B["Run install.js"]
        B --> C["Call binary.js"]
        C --> D{"Platform\nSupported?"}
        
        D -- "No" --> E["Show Error\nwith Platform Info"]
        D -- "Yes" --> F["Find Binary\nPackage"]
        
        F --> G{"Package\nFound?"}
        G -- "No" --> H["Show Error\nabout Missing Package"]
        G -- "Yes" --> I{"Platform is\nWindows?"}
        
        I -- "Yes" --> J["Return Binary Path"]
        I -- "No" --> K["Replace JS script\nwith Hard Link\nto Binary"]
    end
```

### 3.1 Platform Detection

The installation process first checks if the user's platform is supported by examining the platform and architecture:

```javascript
var subPackageName = '@elm_binaries/' + process.platform + '_' + process.arch;
```

The function `verifyPlatform()` checks if this combination exists in the `optionalDependencies` section of package.json. If not, it displays an error message recommending alternative installation methods.

Sources: [installers/npm/binary.js:16-90]()

### 3.2 Binary Setup

For supported platforms, the system:

1. Determines the filename (`elm` or `elm.exe` for Windows)
2. Finds the path to the binary in the installed binary package
3. For non-Windows platforms:
   - Creates a hard link to the binary in the `bin` directory
   - This optimization reduces startup time by directly executing the native binary instead of going through the Node.js script

Sources: [installers/npm/binary.js:21-66]()

### 3.3 Binary Execution

The `bin/elm` script serves as the entry point for the Elm command. It handles platform-specific differences:

- On Mac and Linux, after the first run, npm's symlink will point directly to the hard-linked binary
- On Windows, the script is always executed first and then calls the actual binary

This ensures consistent behavior across platforms while optimizing for performance where possible.

Sources: [installers/npm/bin/elm:1-28]()

## 4. Building Platform-Specific Binaries

The Elm compiler is built for different platforms to create the binaries distributed through GitHub releases and the npm packages.

### 4.1 Linux Build Process

For Linux, a Docker-based build process is used:

```mermaid
flowchart TD
    subgraph "Linux Build Process"
        A["Alpine Linux\nDocker Image"] --> B["Install GHC and\nBuild Dependencies"]
        B --> C["Copy Elm Source Code"]
        C --> D["Build with Cabal"]
        D --> E["Create Statically\nLinked Binary"]
        E --> F["Strip Debug Symbols"]
        F --> G["Export Binary from\nDocker Container"]
        G --> H["Compress with gzip"]
    end
```

The Linux build uses Alpine Linux with GHC 8.6.5, creating a statically linked binary that works across different Linux distributions. Debug symbols are stripped to reduce the file size.

Sources: [installers/linux/Dockerfile:1-40](), [.travis.yml:1-22]()

### 4.2 Continuous Integration

Travis CI is used to automate the Linux build and release process:

1. When a tag is pushed to the master branch, Travis builds the Linux binary using Docker
2. The binary is compressed with gzip
3. The compressed binary is automatically deployed to GitHub releases

The automated process ensures consistency in the build environment and simplifies releasing new versions.

Sources: [.travis.yml:1-29]()

## 5. Publishing Process

The process of publishing new Elm versions involves several steps to ensure that all platforms are properly supported.

### 5.1 GitHub Release Creation

First, a GitHub release is created with binary files for all supported platforms:

1. `binary-for-mac-64-bit.gz`
2. `binary-for-mac-arm-64-bit.gz`
3. `binary-for-linux-64-bit.gz`
4. `binary-for-linux-arm-64-bit.gz`
5. `binary-for-windows-64-bit.gz`

Each binary is created by compressing the executable for that platform using gzip.

Sources: [installers/npm/PUBLISHING.md:31-41]()

### 5.2 Binary Package Publishing

Next, each binary package is updated and published:

1. Place the correct binary file in each package directory
2. Update the version of each binary package
3. Update the main package's `optionalDependencies` to point to the new binary package versions
4. Publish each binary package to npm with `--access=public`

This staged approach allows for individually updating specific platform binaries if needed.

Sources: [installers/npm/PUBLISHING.md:42-84]()

### 5.3 Main Package Publishing

Finally, the main `elm` package is published:

1. A beta version is published first for testing
2. After validation, the final version is published
3. A version tag (e.g., `latest-0.19.1`) is created to provide a stable reference for that major version

This process ensures that users can easily install the latest version or a specific previous version if needed.

Sources: [installers/npm/PUBLISHING.md:85-132]()

## 6. Alternative Installation Methods

While the npm installer is the most common installation method, direct binary downloads are also supported:

1. Users can download the appropriate binary from GitHub releases
2. Platform-specific installation methods (e.g., package managers) may be available

These alternative methods are useful for:
- Users with platforms not supported by the npm installer
- Development environments where npm is not available or preferred
- Users who need multiple Elm versions installed

Sources: [README.md:10-14](), [installers/npm/binary.js:96-108]()

---

