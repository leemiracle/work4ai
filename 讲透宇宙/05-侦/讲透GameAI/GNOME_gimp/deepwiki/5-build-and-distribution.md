<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 5 Build and Distribution · fetched 2026-11-12 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- INSTALL.in
- app-tools/meson.build
- app/meson.build
- app/operations/gimpoperationborder.c
- app/operations/gimpoperationshrink.c
- app/sanity.c
- app/tests/meson.build
- app/tests/test-save-and-export.py
- app/widgets/gimplanguagestore.c
- build/linux/appimage/3_dist-gimp-goappimage.sh
- build/linux/appimage/AppRun
- build/linux/flatpak/1_build-deps-flatpakbuilder.sh
- build/linux/flatpak/2_build-gimp-flatpakbuilder.sh
- build/linux/flatpak/3_dist-gimp-flatpakbuilder.sh
- build/linux/flatpak/README.md
- build/linux/flatpak/org.gimp.GIMP-nightly.json
- build/linux/snap/1_build-deps-snapcraft.sh
- build/linux/snap/2_build-gimp-snapcraft.sh
- build/linux/snap/3_dist-gimp-snapcraft.sh
- build/linux/snap/README.md
- build/linux/snap/snapcraft.yaml
- build/windows/1_build-deps-msys2.ps1
- build/windows/2_build-gimp-msys2.ps1
- build/windows/2_bundle-gimp-uni_base.py
- build/windows/all-deps-uni.txt
- build/windows/installer/3_dist-gimp-inno.ps1
- build/windows/patches/0001-Disable-poppler-which-requires-C-23.patch
- build/windows/patches/0001-Disable-some-things-due-to-lack-of-packages.patch
- build/windows/store/3_dist-gimp-winsdk.ps1
- build/windows/store/README.md
- docs/meson.build
- meson.build
- meson_options.txt
- plug-ins/script-fu/interpreter/meson.build
- plug-ins/script-fu/server/meson.build
- tools/gen-languages.c
- tools/man2md.py
- tools/meson.build

</details>



This document describes the systems and processes used to build GIMP from source code and package it for distribution across different platforms. It covers the Meson build system, the GitLab CI/CD pipeline, and platform-specific packaging workflows for Windows, Linux, and macOS.

## CI/CD Pipeline

GIMP uses GitLab CI/CD for continuous integration, automated testing, and delivery. The pipeline is defined in `.gitlab-ci.yml` and manages a multi-stage workflow from dependency resolution to final installer creation.

### Pipeline Stages

The pipeline consists of four sequential stages:

```mermaid
flowchart LR
    "dependencies"["dependencies (Docker images & core deps)"] 
    "build"["build (GIMP & plugins)"]
    "analysis"["analysis (Static/Dynamic tests)"]
    "distribution"["distribution (Installers & Bundles)"]

    "dependencies" --> "build"
    "build" --> "analysis"
    "analysis" --> "distribution"
```

Sources: [.gitlab-ci.yml:104-109]()

### Pipeline Types and Triggers

The CI system identifies five distinct pipeline types based on the source of the event:

| Pipeline Type | Trigger Condition | Primary Tasks |
|:---|:---|:---|
| **Merge Request** | `$CI_PIPELINE_SOURCE == "merge_request_event"` | Abbreviated Linux build, static analysis, `clang-format`. |
| **Commit** | Push to branch (no MR, no tag) | Full Linux build, source tarball, developer documentation. |
| **Release** | `$CI_COMMIT_TAG != null` | Source tarball, AppImage, Windows Installer, MS Store upload. |
| **Custom/Scheduled** | Web GUI, API, or Cron | Regular distribution builds and slow test suites. |
| **Labeled MR** | Specific GitLab labels | Trigger platform-specific packaging for testing. |

Sources: [.gitlab-ci.yml:32-78]()

For details on Docker image management and specific job definitions, see [CI/CD Pipeline](#5.1).

## Build System Architecture

GIMP uses the **Meson** build system [meson.build:1-9](). The build process detects the host environment and configures the project accordingly.

### Host Detection and Platform Flags

The build system identifies the architecture and OS to set preprocessor definitions:

```mermaid
graph TD
    subgraph "Code Entities (meson.build)"
        host_os["host_machine.system()"]
        platform_win["platform_windows"]
        platform_osx["platform_osx"]
        platform_lin["platform_linux"]
        conf_data["configuration_data()"]
    end

    host_os -- "contains 'mingw'/'windows'" --> platform_win
    host_os -- "contains 'darwin'" --> platform_osx
    host_os -- "contains 'linux'" --> platform_lin

    platform_win -- "set" --> win_flag["PLATFORM_WINDOWS"]
    platform_osx -- "set" --> osx_flag["PLATFORM_OSX"]
    conf_data -- "GIMP_UNSTABLE" --> stable_logic["(minor % 2 != 0)"]
```

Sources: [meson.build:153-224](), [meson.build:97-104]()

### Dependency Management

GIMP requires several core libraries to be present or built first:
1. **babl**: Pixel format library.
2. **GEGL**: Graph-based image processing engine.
3. **GTK+ 3**: UI toolkit.
4. **GExiv2**: Metadata handling.

The Windows build system handles these via `vcpkg` or `MSYS2` packages [build/windows/1_build-deps-msys2.ps1:55-68](), while Linux builds rely on `apt-get` within Debian-based CI runners [.gitlab-ci.yml:173-188]().

## Platform-Specific Distribution

### Windows Build and Distribution
The Windows pipeline uses MSYS2/Clang environments to build GIMP. It supports creating both traditional installers and modern MSIX packages.
- **Installer**: Built using **Inno Setup** via `3_dist-gimp-inno.ps1` [build/windows/installer/3_dist-gimp-inno.ps1:51-53]().
- **MS Store**: Built using the **Windows SDK** and `msstore-cli` via `3_dist-gimp-winsdk.ps1` [build/windows/store/3_dist-gimp-winsdk.ps1:39-50]().
- **Bundling**: The `2_bundle-gimp-uni_base.py` script gathers DLLs from the MSYS2 prefix and GIMP prefix into a relocatable folder [build/windows/2_bundle-gimp-uni_base.py:43-47]().

For details, see [Windows Build System](#5.2).

### Linux Packaging
Linux distribution is handled via three primary formats:
- **Flatpak**: Defined by `org.gimp.GIMP-nightly.json`, using the GNOME SDK [build/linux/flatpak/org.gimp.GIMP-nightly.json:4-6]().
- **AppImage**: Created using `go-appimagetool`, bundling dependencies into an `AppDir` [build/linux/appimage/3_dist-gimp-goappimage.sh:43-50]().
- **Snap**: Configured via `snapcraft.yaml`, utilizing the `core24` base [build/linux/snap/snapcraft.yaml:1-6]().

For details, see [Linux Packaging](#5.3).

### macOS Build and Distribution
The macOS build utilizes `apple-clang` and standard macOS frameworks (Foundation, AppKit) [meson.build:216-224](). The process involves creating a `.app` bundle, signing the code, and packaging it into a DMG.

For details, see [macOS Build and Distribution](#5.4).

## Versioning and Release Management

GIMP's versioning logic is calculated within `meson.build`:
- **Stable vs Unstable**: Determined by the minor version (even is stable, odd is unstable) [meson.build:98-99]().
- **Release vs Git**: Determined by the micro version (even is release, odd is development) [meson.build:102-103]().
- **Interface Age**: Used for Libtool/SOVERSION calculations to maintain binary compatibility [meson.build:68-80]().

### Release Identification

```mermaid
flowchart TD
    "GIMP_VERSION"["GIMP_VERSION (e.g. 3.3.1)"]
    "GIMP_APP_VERSION_MINOR"["GIMP_APP_VERSION_MINOR"]
    "GIMP_APP_VERSION_MICRO"["GIMP_APP_VERSION_MICRO"]

    "GIMP_VERSION" --> "GIMP_APP_VERSION_MINOR"
    "GIMP_VERSION" --> "GIMP_APP_VERSION_MICRO"

    "GIMP_APP_VERSION_MINOR" -- "is even?" --> "STABLE"["GIMP_UNSTABLE = false"]
    "GIMP_APP_VERSION_MINOR" -- "is odd?" --> "UNSTABLE"["GIMP_UNSTABLE = 1"]

    "GIMP_APP_VERSION_MICRO" -- "is even?" --> "RELEASE"["GIMP_RELEASE = 1"]
    "GIMP_APP_VERSION_MICRO" -- "is odd?" --> "GIT"["GIMP_RELEASE = false"]
```

Sources: [meson.build:29-104]()

---

