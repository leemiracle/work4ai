<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 10 Build and Distribution · fetched 2026-11-12 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql-analysis.yml
- .github/workflows/docs.yml
- .github/workflows/macos-latest.yml
- .github/workflows/packages.yml
- .github/workflows/ubuntu.yml
- .mailmap
- .travis.yml
- AUTHORS
- README.md
- appveyor.yml
- dist/distribute.qbs
- dist/linux/push-to-itch.sh
- dist/macos/push-to-itch.sh
- dist/win/Custom_InstallDir.wxs
- dist/win/Custom_InstallDirDlg.wxs
- dist/win/installer.qbs
- dist/win/installer.wxs
- qbs/imports/TiledPlugin.qbs
- qbs/imports/TiledQtGuiApplication.qbs
- qbs/imports/TiledTest.qbs
- snap/snapcraft.yaml
- src/karchive/karchive.qbs
- src/libtiled/compression.cpp
- src/libtiled/compression.h
- src/libtiled/libtiled.qbs
- src/libtiledquick/libtiledquick.qbs
- src/plugins/rpmap/rpmap.qbs
- src/qtsingleapplication/qtsingleapplication.qbs
- src/tiledquick/tiledquick.qbs
- src/tiledquickplugin/tiledquickplugin.qbs
- translations/translations.qbs

</details>



This document provides an overview of Tiled's build system and distribution methods across supported platforms. It covers how to build Tiled from source, the CI infrastructure used for automated builds, and how releases are packaged and distributed.

## Build System Overview

Tiled uses the Qbs build system (replacing the previously supported qmake) to build the application across all supported platforms: Windows, macOS, and Linux. The project also maintains several CI pipelines for automated building and packaging.

```mermaid
flowchart TD
    subgraph "Source Code"
        Source["Tiled Source Code"]
    end

    subgraph "Build System"
        Qbs["Qbs Build System"]
    end

    subgraph "CI Pipelines"
        GH["GitHub Actions"]
        AV["AppVeyor"]
    end

    subgraph "Package Formats"
        Windows["Windows (.msi, .zip)"]
        macOS["macOS (.zip, .app)"]
        Linux["Linux (AppImage, snap)"]
    end

    Source --> Qbs
    Qbs --> GH
    Qbs --> AV
    GH --> Windows
    GH --> macOS
    GH --> Linux
    AV --> Windows
```

Sources: [tiled.qbs](), [.github/workflows/packages.yml](), [appveyor.yml]()

## Build Configuration

The main project is configured in `tiled.qbs`, which defines build options and references to subprojects.

### Key Build Properties

| Property | Description | Default |
|----------|-------------|---------|
| `version` | Tiled version | Environment variable or "1.11.2" |
| `snapshot` | Whether this is a snapshot build | Environment variable |
| `release` | Whether this is a release build | Environment variable |
| `libDir` | Library directory | "lib" |
| `windowsInstaller` | Build Windows installer | false |
| `staticZstd` | Use static Zstd library | false |
| `sentry` | Enable Sentry crash reporting | false |
| `dbus` | Enable D-Bus integration | true |

Sources: [tiled.qbs:9-22]()

### Project Structure

The Qbs project includes multiple subprojects for components like:

- Core libraries (libtiled, libtiledquick)
- Main application (tiledapp)
- Plugins (src/plugins)
- Command-line tools (tmxrasterizer, tmxviewer)
- Tests

Sources: [tiled.qbs:23-46]()

## CI and Build Automation

Tiled uses multiple CI systems for building and distributing packages.

```mermaid
flowchart TB
    subgraph "CI Trigger"
        Push["Git Push/Tag"]
    end

    subgraph "GitHub Actions"
        Versioning["Determine Version"]
        LinuxBuild["Linux Build"]
        macOSBuild["macOS Build"]
        WindowsBuild["Windows Build"]
        SnapBuild["Snap Build"]
        GitHubRelease["GitHub Release"]
        SentryRelease["Sentry Release"]
    end

    subgraph "AppVeyor"
        AVBuild["Windows Build"]
        SignPath["SignPath Signing"]
        FTP["FTP Upload"]
    end

    Push --> Versioning
    Versioning --> LinuxBuild
    Versioning --> macOSBuild
    Versioning --> WindowsBuild
    Versioning --> SnapBuild
    
    LinuxBuild --> GitHubRelease
    macOSBuild --> GitHubRelease
    WindowsBuild --> GitHubRelease
    
    Versioning --> SentryRelease
    
    Push --> AVBuild
    AVBuild --> SignPath
    SignPath --> FTP
```

Sources: [.github/workflows/packages.yml](), [appveyor.yml]()

### GitHub Actions

GitHub Actions is the primary CI system used for building packages for all platforms. The workflow is defined in [.github/workflows/packages.yml](). The workflow performs the following steps:

1. **Version Determination**: Tag-based (`v1.x.y` → `1.x.y`) or date-based (`YYYY.MM.DD`) for snapshots
2. **Build for Multiple Platforms**:
   - Windows: Qt 5.15.2 32-bit MinGW (`Windows-7-8_x86`) and Qt 6.10.1 64-bit MinGW (`Windows-10+_x86_64`)
   - Linux: AppImage using Qt 6.10.1, x86_64
   - macOS: Qt 5.15.2 x86_64 (`10.13-10.15`) and Qt 6.10.1 universal x86_64+arm64 (`11+`)
   - Linux Snap package
3. **Upload to GitHub Releases**: For tagged releases, creates a draft release with all artifacts
4. **Create Sentry Release**: For crash reporting integration

Sources: [.github/workflows/packages.yml:26-499]()

### AppVeyor

AppVeyor is used as an alternative CI system primarily for Windows builds. It supports:

1. Multiple Qt versions (5.15, 6.8)
2. Multiple compilers (MinGW, MSVC)
3. Digital signing via SignPath
4. FTP upload for snapshots

Sources: [appveyor.yml:1-125]()

## Platform-Specific Build Details

### Windows Builds

Tiled on Windows is built using both MinGW and MSVC compilers, with MSI installers created using the WiX Toolset.

#### Windows Installer Creation

The WiX-based installer:
- Packages Tiled application, libraries, and resources
- Includes Qt DLLs and plugins
- Configures file associations
- Creates Start Menu and optional Desktop shortcuts
- Installs examples and documentation

Sources: [dist/win/installer.wxs](), [dist/win/installer.qbs]()

### macOS Builds

The macOS build uses a matrix with two configurations:

| Suffix | Qt version | Architectures | Notes |
|--------|------------|---------------|-------|
| `10.13-10.15` | 5.15.2 | x86_64 | Intel only |
| `11+` | 6.10.1 | x86_64, arm64 | Universal binary; `qtimageformats` included |

Build process for each configuration:

1. Builds Zstandard as a static library with universal arch flags (`-arch arm64 -arch x86_64`)
2. Builds Tiled with Qbs using `qbs.architectures` for multi-arch targeting
3. Packages into a `.app` bundle with `macdeployqt`
4. Runs `dist/macos/fixup-install-names.rb` to correct library install names
5. If `SIGNING_ENABLED`: codesigns with `--options runtime`, notarizes via `xcrun notarytool`, staples ticket
6. Archives with `ditto -c -k --sequesterRsrc --keepParent`

Sources: [.github/workflows/packages.yml:201-324]()

### Linux Builds

Linux packages are created in two formats:

#### AppImage

1. Builds Tiled with Qbs using Qt 6.10.1 on Ubuntu 22.04
2. Uploads debug symbols and sources to Sentry (on `push` events)
3. Uses `linuxdeploy` and `linuxdeploy-plugin-qt` to bundle Qt dependencies
4. Produces a single `Tiled-VERSION_Linux_x86_64.AppImage` artifact

Sources: [.github/workflows/packages.yml:47-160]()

#### Snap Package

1. Uses the snapcraft system
2. Packages with desktop integration and confined permissions
3. Distributed through the Snap Store in beta/candidate channels

```mermaid
flowchart LR
    subgraph "Snap Package Structure"
        Tiled["Tiled (Plugin: make)"]
        QAseprite["QAseprite (Plugin: cmake)"]
        DesktopQt5["Desktop Qt5 (Plugin: make)"]
    end
    
    Tiled -->|depends on| DesktopQt5
    QAseprite -->|depends on| DesktopQt5
```

Sources: [snap/snapcraft.yaml](), [.github/workflows/packages.yml:176-214]()

## Versioning and Release Process

### Version Numbering

- **Release versions**: Extracted from git tag (e.g., `v1.11.2` → `1.11.2`)
- **Snapshot versions**: Uses date format (`YYYY.MM.DD`)
- **Windows MSI versions**: Uses `1.4.x` format for compatibility

Sources: [.github/workflows/packages.yml:34-39](), [appveyor.yml:45-49]()

### Release Workflow

1. Create a release tag starting with 'v' (e.g., `v1.11.2`)
2. GitHub Actions builds all packages
3. Artifacts are uploaded to GitHub release page as draft
4. Snap package is published to the candidate channel
5. Sentry release is created for error tracking
6. After review, the GitHub release is published

For snapshots:
1. Push to the snapshot branch
2. CI systems build the packages
3. AppVeyor uploads Windows installers via FTP
4. Snap package is published to the beta channel

Sources: [.github/workflows/packages.yml:451-499](), [appveyor.yml:88-124]()

## Dependencies and Requirements

Tiled has several external dependencies that are needed for building:

| Dependency | Use | Version (CI) |
|------------|-----|---------|
| Qt | UI framework | 5.15.2 or 6.10.1 |
| Qbs | Build system | 3.1.1 (GitHub Actions), 2.4.1 (AppVeyor) |
| CMake | Used to build Sentry and qaseprite | 3.31 |
| Zstandard | Tile data compression | Built from source (`facebook/zstd@release`) |
| Sentry Native | Crash reporting | 0.12.8 |
| qaseprite | Aseprite image format plugin | 1.0.3 |
| Python 3 | For Python plugin | 3.x dev headers |
| OpenSSL | Network encryption (Qt < 6.2 only) | 1.1.1 |
| WiX Toolset | Windows MSI installer | 3.x |

Sources: [.github/workflows/packages.yml:21-28](), [appveyor.yml:11-26]()

## Building Locally

To build Tiled locally:

1. Install Qt and Qbs
2. Clone the repository
3. Run Qbs build:
   ```
   qbs setup-toolchains --detect
   qbs config defaultProfile <your-profile>
   qbs build config:release
   ```

For specific platform instructions or additional build options, please refer to the README file included with the source code.

Sources: [.github/workflows/packages.yml:101-116](), [appveyor.yml:65-67]()

---

