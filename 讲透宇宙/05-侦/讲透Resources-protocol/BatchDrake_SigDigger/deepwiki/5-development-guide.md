<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/win32deps/action.yml](.github/actions/win32deps/action.yml)
- [.github/workflows/build-stable-release.yml](.github/workflows/build-stable-release.yml)
- [.github/workflows/ci-linuxonly.yml](.github/workflows/ci-linuxonly.yml)
- [.github/workflows/ci-nowindows.yml](.github/workflows/ci-nowindows.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/develop-release-amateurdsn.yml](.github/workflows/develop-release-amateurdsn.yml)
- [.github/workflows/develop-release-linuxonly.yml](.github/workflows/develop-release-linuxonly.yml)
- [.github/workflows/develop-release-nowindows.yml](.github/workflows/develop-release-nowindows.yml)
- [.github/workflows/develop-release.yml](.github/workflows/develop-release.yml)
- [Scripts/SigDigger.appdata.xml](Scripts/SigDigger.appdata.xml)
- [Scripts/build-all-centos7.sh](Scripts/build-all-centos7.sh)
- [Scripts/dist-appimage.sh](Scripts/dist-appimage.sh)
- [Scripts/dist-common.sh](Scripts/dist-common.sh)
- [Scripts/dist-dmg.sh](Scripts/dist-dmg.sh)
- [Scripts/dist-mingw32.sh](Scripts/dist-mingw32.sh)

</details>



This document provides technical guidance for developers who want to build, modify, or extend SigDigger. It covers the build system, CI/CD pipeline, and extensibility mechanisms.

For general usage instructions, see [Getting Started](#2). For detailed architecture information, see [Architecture](#3). For specific extension development, see [Extending SigDigger](#5.3).

## Development Environment Setup

SigDigger requires a C++ development environment with Qt6/Qt5, CMake, and several signal processing libraries. The build system supports Linux, macOS, and Windows platforms.

### Core Dependencies

The build system automatically handles dependency installation through platform-specific scripts:

| Platform | Script | Package Manager | Key Dependencies |
|----------|--------|-----------------|------------------|
| Linux | [.github/actions/linuxdeps]() | APT | Qt6, libsndfile, fftw3, volk, SoapySDR |
| macOS | [.github/actions/macosdeps]() | Homebrew | Qt6, libsndfile, fftw, volk, SoapySDR |
| Windows | [.github/actions/win32deps]() | MSys2/MinGW64 | Qt6, libsndfile, fftw, volk, SoapySDR |

The build process automatically clones and builds the required libraries:
- **sigutils**: Signal processing library
- **suscan**: Signal analysis engine  
- **SuWidgets**: Qt widget library for signal analysis

Sources: [.github/actions/linuxdeps/action.yml](), [.github/actions/macosdeps/action.yml](), [.github/actions/win32deps/action.yml]()

## Build System Architecture

SigDigger uses a multi-stage build system that handles dependency resolution, cross-compilation, and packaging.

### Build Flow Diagram

```mermaid
flowchart TD
    Source["Repository Checkout"] --> Dependencies["Platform Dependencies<br/>Qt, SoapySDR, FFTW, etc."]
    Dependencies --> Clone["Clone Dependencies<br/>sigutils, suscan, SuWidgets"]
    Clone --> BuildLibs["Build Libraries<br/>CMake + Make"]
    BuildLibs --> BuildSigDigger["Build SigDigger<br/>QMake + Make"]
    BuildSigDigger --> Package["Platform Packaging"]
    
    subgraph "Library Build Sequence"
        BuildLibs --> SigUtils["sigutils/build/<br/>CMake→libsigutils.so"]
        SigUtils --> Suscan["suscan/build/<br/>CMake→libsuscan.so"]
        Suscan --> SuWidgets["SuWidgets/<br/>QMake→suwidgets0.dll"]
        SuWidgets --> SigDiggerBuild["SigDigger/<br/>QMake→SigDigger.exe"]
    end
    
    subgraph "Platform Packages"
        Package --> AppImage["Linux: AppImage<br/>dist-appimage.sh"]
        Package --> DMG["macOS: DMG<br/>dist-dmg.sh"]
        Package --> ZIP["Windows: ZIP<br/>dist-mingw32.sh"]
    end
    
    BuildSigDigger --> Plugins["Plugin Build<br/>Optional Extensions"]
```

The main build orchestration happens in [Scripts/dist-common.sh:297-373](), which:

1. Sets up build environment and locates tools ([Scripts/dist-common.sh:194-265]())
2. Clones dependency repositories ([Scripts/dist-common.sh:325-328]())
3. Builds libraries in dependency order ([Scripts/dist-common.sh:330-367]())
4. Builds plugins if specified ([Scripts/dist-common.sh:267-295]())

### Build Configuration Variables

| Variable | Purpose | Default | Usage |
|----------|---------|---------|--------|
| `BUILDTYPE` | Build configuration | `Release` | Controls CMake build type |
| `BRANCH` | SigDigger branch | `master` | Git branch to build |
| `PKGVERSION` | Package version string | Empty | Embedded in binaries |
| `SIGDIGGER_EMBED_SOAPYSDR` | Include SoapySDR modules | Unset | Bundle SDR drivers |
| `SIGDIGGER_SKIPBUILD` | Skip build phase | Unset | For packaging-only runs |

Sources: [Scripts/dist-common.sh:35-46](), [Scripts/dist-common.sh:298-313]()

### Platform-Specific Build Scripts

Each platform has specialized deployment scripts that handle packaging:

**Linux AppImage**: [Scripts/dist-appimage.sh]()
- Creates portable AppImage using `linuxdeployqt` and `appimagetool`
- Bundles SoapySDR modules and dependencies ([Scripts/dist-appimage.sh:107-134]())
- Uses exclude list to avoid bundling system libraries ([Scripts/dist-appimage.sh:35-56]())

**macOS DMG**: [Scripts/dist-dmg.sh]()
- Creates app bundle with `macdeployqt` ([Scripts/dist-dmg.sh:204]())
- Fixes library paths using `install_name_tool` ([Scripts/dist-dmg.sh:156-181]())
- Embeds SoapySDR modules ([Scripts/dist-dmg.sh:107-147]())

**Windows ZIP**: [Scripts/dist-mingw32.sh]()
- Uses `windeployqt` for Qt dependency bundling ([Scripts/dist-mingw32.sh:65-75]())
- Discovers DLLs via `strace` analysis ([Scripts/dist-mingw32.sh:98-125]())
- Packages as ZIP archive ([Scripts/dist-mingw32.sh:127-138]())

Sources: [Scripts/dist-appimage.sh:28-180](), [Scripts/dist-dmg.sh:23-218](), [Scripts/dist-mingw32.sh:23-143]()

## CI/CD Pipeline

SigDigger uses GitHub Actions for automated building and deployment across all supported platforms.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to master"] --> MainCI["ci.yml"]
        PR["Pull Request"] --> MainCI
        Manual["Manual Dispatch"] --> DevRelease["develop-release.yml"]
        Manual --> StableRelease["build-stable-release.yml"]
    end
    
    subgraph "Build Matrix"
        MainCI --> LinuxBuild["build-linux-appimage<br/>ubuntu-20.04"]
        MainCI --> MacBuild["build-macos<br/>macos-latest"]
        MainCI --> WinBuild["build-windows<br/>windows-latest + msys2"]
    end
    
    subgraph "Dependency Actions"
        LinuxBuild --> LinuxDeps[".github/actions/linuxdeps<br/>APT packages + Qt"]
        MacBuild --> MacDeps[".github/actions/macosdeps<br/>Homebrew + Qt"]
        WinBuild --> WinDeps[".github/actions/win32deps<br/>MSys2 + Qt"]
    end
    
    subgraph "Build Execution"
        LinuxDeps --> LinuxDist["dist-appimage.sh<br/>→ *.AppImage"]
        MacDeps --> MacDist["dist-dmg.sh<br/>→ *.dmg"]
        WinDeps --> WinDist["dist-mingw32.sh<br/>→ *.zip"]
    end
    
    subgraph "Artifacts"
        LinuxDist --> AppImage["linux-latest-appimage"]
        MacDist --> DMG["macos-latest-dmg"] 
        WinDist --> ZIPFile["windows-latest-zip"]
    end
    
    DevRelease --> ReleaseJob["do_release<br/>GitHub Release Creation"]
    AppImage --> ReleaseJob
    DMG --> ReleaseJob
    ZIPFile --> ReleaseJob
```

### Main CI Workflow

The primary CI workflow [.github/workflows/ci.yml]() handles:

1. **Multi-platform builds** on push/PR to master ([.github/workflows/ci.yml:3-8]())
2. **Dependency installation** via composite actions ([.github/workflows/ci.yml:30-31]())
3. **Build execution** with environment variables ([.github/workflows/ci.yml:34-38]())
4. **Artifact collection** for download ([.github/workflows/ci.yml:41-45]())

Each platform job uses the same pattern:
```yaml
- name: Install dependencies
  uses: "./.github/actions/[platform]deps"
- name: Build & Distribute (SigDigger)  
  run: |
    cd Scripts
    SIGDIGGER_EMBED_SOAPYSDR=1 BUILDTYPE=Release BRANCH=master ./dist-[platform].sh
```

Sources: [.github/workflows/ci.yml:22-94]()

### Development Release Workflow

The [.github/workflows/develop-release.yml]() workflow creates automated releases:

- Triggered manually via `workflow_dispatch` ([.github/workflows/develop-release.yml:4]())
- Builds all platforms then creates GitHub release ([.github/workflows/develop-release.yml:141-162]())
- Uses `marvinpinto/action-automatic-releases` for release automation ([.github/workflows/develop-release.yml:153]())

Sources: [.github/workflows/develop-release.yml:1-163]()

### Interactive Debugging

All workflows support interactive debugging via `tmate`:

```yaml
- name: Setup interactive shell session
  uses: mxschmitt/action-tmate@v3
  if: ${{ github.event_name == 'workflow_dispatch' && github.event.inputs.debug_enabled }}
```

This allows developers to SSH into the CI runner for troubleshooting build issues.

Sources: [.github/workflows/ci.yml:26-28]()

## Build System Integration Points

### QMake Integration

SigDigger uses QMake for the main application build while dependencies use CMake. The integration happens through:

1. **Environment setup**: [Scripts/dist-common.sh:194-229]() locates Qt tools
2. **Library path configuration**: [Scripts/dist-common.sh:316-317]() sets `PKG_CONFIG_PATH` and `LD_LIBRARY_PATH`  
3. **QMake invocation**: [Scripts/dist-common.sh:364]() with prefix and configuration options

```bash
$QMAKE_CMD SigDigger.pro $QMAKE_SIGDIGGER_EXTRA_ARGS \
  "CONFIG += $QMAKE_BUILDTYPE" \
  SUWIDGETS_PREFIX="$DEPLOYROOT/usr" \
  PREFIX="$DEPLOYROOT/usr" \
  PKGVERSION="$PKGVERSION"
```

### Plugin Build System

The plugin system ([Scripts/dist-common.sh:267-295]()) supports building external plugins:

```mermaid
flowchart LR
    PluginList["PLUGINS Environment Variable"] --> CloneLoop["For each plugin"]
    CloneLoop --> GitClone["git clone https://github.com/BatchDrake/PLUGIN"]
    GitClone --> QMakeCheck["Check for PLUGIN.pro file"]
    QMakeCheck --> QMakeBuild["qmake + make + make install"]
    QMakeBuild --> PluginTarget["$DEPLOYROOT/usr/share/suscan/plugins"]
```

Plugins are specified as command-line arguments and must follow the naming convention of having a `.pro` file matching the repository name.

Sources: [Scripts/dist-common.sh:267-295]()

This development guide provides the foundation for building and extending SigDigger. For specific extension development patterns, see [Extending SigDigger](#5.3). For CI/CD details and deployment processes, see [CI/CD and Deployment](#5.2).

---

