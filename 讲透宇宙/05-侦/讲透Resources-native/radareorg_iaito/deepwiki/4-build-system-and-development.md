<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/iaito · page 4 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)
- [scripts/deploy_translations.sh](scripts/deploy_translations.sh)
- [src/Iaito.pro](src/Iaito.pro)
- [src/core/IaitoDescriptions.h](src/core/IaitoDescriptions.h)
- [src/org.radare.iaito.appdata.xml](src/org.radare.iaito.appdata.xml)
- [src/plugins/sample-cpp/IaitoSamplePlugin.h](src/plugins/sample-cpp/IaitoSamplePlugin.h)

</details>



This document covers the build infrastructure, configuration system, CI/CD pipeline, and development environment setup for iaito. For information about the application architecture and core components, see [Architecture](#2). For plugin development specifics, see [Plugin Development](#5.2).

## Build System Architecture

Iaito employs a multi-layered build system that supports several build tools and configuration methods to accommodate different platforms and development workflows.

### Build Tool Stack

```mermaid
graph TD
    configure["configure script<br/>(ACR-based)"]
    makefile["Makefile<br/>(wrapper)"]
    qmake["QMake<br/>(primary)"]
    meson["Meson<br/>(alternative)"]
    cmake["CMake<br/>(macOS bundling)"]
    
    configure --> config_mk["config.mk"]
    makefile --> qmake
    makefile --> meson
    config_mk --> makefile
    
    subgraph "Qt Project Files"
        iaito_pro["src/Iaito.pro<br/>(main project)"]
        lib_r2["lib_radare2.pri<br/>(radare2 integration)"]
    end
    
    qmake --> iaito_pro
    iaito_pro --> lib_r2
    
    subgraph "Build Outputs"
        linux_bin["build/iaito<br/>(Linux)"]
        macos_app["build/iaito.app<br/>(macOS)"]
        windows_exe["iaito.exe<br/>(Windows)"]
    end
    
    qmake --> linux_bin
    qmake --> macos_app
    meson --> windows_exe
```

**Sources:** [configure:1-537](), [Makefile:1-144](), [src/Iaito.pro:1-782]()

### Configuration System

The build system uses ACR (Another Configuration Script) to generate platform-specific configuration files. The `configure` script handles dependency detection, compiler configuration, and build option selection.

```mermaid
graph LR
    configure_acr["configure.acr<br/>(template)"]
    configure_script["configure<br/>(generated)"]
    config_mk["config.mk<br/>(output)"]
    
    subgraph "Configuration Options"
        qmake_detection["QMake Detection"]
        r2_detection["radare2 Detection"]
        pkg_config["pkg-config Setup"]
        platform_detection["Platform Detection"]
    end
    
    configure_acr --> configure_script
    configure_script --> qmake_detection
    configure_script --> r2_detection  
    configure_script --> pkg_config
    configure_script --> platform_detection
    
    qmake_detection --> config_mk
    r2_detection --> config_mk
    pkg_config --> config_mk
    platform_detection --> config_mk
```

The configuration process validates required dependencies and sets up build variables:

- **radare2 Core Library**: Detected via `pkg-config` for `r_core` [configure:407-418]()
- **Qt Framework**: Supports both Qt5 and Qt6, with automatic QMake detection [configure:419-480]()
- **Platform Detection**: Handles Linux, macOS, Windows, and BSD variants [configure:64-76]()

**Sources:** [configure.acr:1-45](), [configure:1-537]()

## CI/CD Pipeline

The GitHub Actions workflow provides comprehensive multi-platform building, testing, and release automation.

### Pipeline Architecture

```mermaid
graph TD
    trigger["Push/PR to master"]
    
    subgraph "Build Matrix"
        acr_linux["acr-linux<br/>(Ubuntu 22.04)"]
        acr_linux_r2git["acr-linux-r2git<br/>(latest r2)"]
        acr_macos_x64["acr-macos<br/>(x64)"]
        acr_macos_arm64["acr-macos<br/>(arm64)"]
        w64_meson["w64-meson<br/>(Windows)"]
        meson_ubuntu["meson<br/>(Ubuntu 22.04)"]
        indent_check["indent-check<br/>(clang-format)"]
    end
    
    subgraph "Packaging"
        deb_package["iaito_amd64.deb"]
        dmg_x64["iaito_x64.dmg"]
        dmg_arm64["iaito_arm64.dmg"]
        zip_windows["iaito-w64.zip"]
    end
    
    subgraph "Release Process"
        check_release["check_release<br/>(tag validation)"]
        github_release["GitHub Release<br/>(automated)"]
    end
    
    trigger --> acr_linux
    trigger --> acr_linux_r2git
    trigger --> acr_macos_x64
    trigger --> acr_macos_arm64
    trigger --> w64_meson
    trigger --> meson_ubuntu
    trigger --> indent_check
    
    acr_linux --> deb_package
    acr_macos_x64 --> dmg_x64
    acr_macos_arm64 --> dmg_arm64
    w64_meson --> zip_windows
    
    deb_package --> check_release
    dmg_x64 --> check_release
    dmg_arm64 --> check_release
    zip_windows --> check_release
    
    check_release --> github_release
```

**Sources:** [.github/workflows/ci.yml:1-317]()

### Build Job Details

| Job | Platform | Build System | radare2 Source | Output Format |
|-----|----------|--------------|----------------|---------------|
| `acr-linux-r2git` | Ubuntu 22.04 | ACR+QMake | Git (latest) | .deb package |
| `acr-linux` | Ubuntu 24.04 | ACR+QMake | Release 5.9.8 | .deb package |
| `acr-macos` | macOS (matrix) | ACR+QMake | Release 5.9.8 | .dmg bundle |
| `w64-meson` | Windows | Meson | Release 5.9.8 | .zip/.exe |
| `meson` | Ubuntu 22.04 | Meson | Git (latest) | Binary |

The CI system handles dependency installation, cross-platform compilation, and artifact generation automatically [.github/workflows/ci.yml:25-218]().

**Sources:** [.github/workflows/ci.yml:15-219]()

## Multi-Platform Support

### Platform-Specific Configuration

```mermaid
graph TD
    subgraph "Linux"
        linux_deps["Qt5/Qt6 + radare2<br/>via apt/pkg-config"]
        linux_build["QMake/Meson build"]
        linux_output["Binary + .deb packaging"]
    end
    
    subgraph "macOS"
        macos_deps["Qt via Homebrew<br/>radare2 .pkg installer"]
        macos_build["QMake + Bundle creation"]
        macos_output["iaito.app + .dmg"]
    end
    
    subgraph "Windows"
        windows_deps["Qt6 via jurplel/install-qt-action<br/>radare2 .zip download"]
        windows_build["Meson + MSVC toolchain"]
        windows_output["iaito.exe + dependencies"]
    end
    
    configure_detection["Platform Detection<br/>(configure script)"] --> linux_deps
    configure_detection --> macos_deps
    configure_detection --> windows_deps
```

### Build System Selection

The project provides multiple build system entry points:

- **Primary**: ACR configure + QMake for most platforms [Makefile:69-74]()
- **Alternative**: Direct Meson build for modern workflows [.github/workflows/ci.yml:169-174]()
- **Windows**: Batch scripts (`configure.bat`, `make.bat`) for MSVC [.github/workflows/ci.yml:202-207]()

**Sources:** [src/Iaito.pro:17-21](), [.github/workflows/ci.yml:108-131](), [Makefile:53-57]()

## Development Environment Setup

### Prerequisites

| Component | Version | Detection Method |
|-----------|---------|------------------|
| **radare2** | 5.9.8+ | `pkg-config r_core` |
| **Qt Framework** | 5.15+ or 6.0+ | `qmake`/`qmake6` in PATH |
| **C++ Compiler** | C++20 support | Auto-detected |
| **Build Tools** | make, ninja | Platform-dependent |

### Local Build Process

```mermaid
graph LR
    clone["git clone<br/>iaito repo"]
    configure_run["./configure<br/>(dependency check)"]
    make_build["make<br/>(build orchestration)"]
    
    subgraph "Configure Options"
        prefix["--prefix=/usr/local"]
        qmake6["--with-qmake6"]
        deps["Dependency validation"]
    end
    
    subgraph "Build Process"
        qmake_gen["QMake project generation"]
        compile["C++ compilation"]
        link["Qt/radare2 linking"]
    end
    
    clone --> configure_run
    configure_run --> prefix
    configure_run --> qmake6
    configure_run --> deps
    
    deps --> make_build
    make_build --> qmake_gen
    qmake_gen --> compile
    compile --> link
```

### Development Targets

The Makefile provides several development-oriented targets:

- **`make iaito`**: Standard debug build [Makefile:69-70]()
- **`make asan`**: Address Sanitizer build for debugging [Makefile:42-46]()
- **`make run`**: Execute with proper library paths [Makefile:115-116]()
- **`make indent`**: Code formatting with clang-format [Makefile:138-143]()
- **`make plugin`**: Build and install Core plugin [Makefile:36-40]()

**Sources:** [Makefile:24-144](), [src/Iaito.pro:9-10]()

### Version Management

Version information is centrally managed in the QMake project file and synchronized across build systems:

```cpp
IAITO_VERSION_MAJOR = 5
IAITO_VERSION_MINOR = 9  
IAITO_VERSION_PATCH = 9
```

The `autogen.sh` script coordinates version updates across multiple configuration files including the CI workflow and AppData metadata [autogen.sh:29-40]().

**Sources:** [src/Iaito.pro:5-7](), [autogen.sh:1-47]()

---

