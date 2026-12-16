<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 8 Build System & Tooling · fetched 2026-11-16 -->

# Build System & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/PR_check.yml](.github/workflows/PR_check.yml)
- [.github/workflows/build_base.yml](.github/workflows/build_base.yml)
- [.github/workflows/generate-changelog.yml](.github/workflows/generate-changelog.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshots.yml](.github/workflows/snapshots.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope
This page provides a high-level overview of the CMake-driven build system, external submodules, development environment setup, and CI/CD pipelines used in PiCCANTE. The build configuration targets both Raspberry Pi Pico (`rp2040`) and Pico 2 (`rp2350-arm-s`) platforms, handling multi-board compilation matrices, conditional WiFi asset inclusion, compile definitions, and release packaging.

For deep technical specifics, consult the respective child pages:
- [CMake Configuration & Options](#8.1)
- [Filesystem Image Generation](#8.2)
- [External Dependencies & USB Config](#8.3)
- [CI/CD & Contributing](#8.4)

***

## Build System Architecture
The build setup centers around CMake and the Raspberry Pi Pico SDK, orchestrating target executables, compile definitions, and source filtering based on hardware capabilities (such as detecting `pico_w` or `pico2_w` variants).

Title: Build System Target Mapping
```mermaid
graph TD
    subgraph "Configuration Files"
        CMake["CMakeLists.txt"]
        Ver["version.cmake"]
        SdkImport["pico_sdk_import.cmake"]
    end
    subgraph "Compilation Targets"
        Target["PiCCANTE (add_executable)"]
        SrcFiles["src/*.cpp / src/*.c"]
    end
    CMake -->|includes| Ver
    CMake -->|invokes| SdkImport
    CMake -->|scans and filters| SrcFiles
    SrcFiles -->|linked to| Target
```
Sources: `CMakeLists.txt:1-65`, `CMakeLists.txt:172-200`

***

## 8.1 CMake Configuration & Options
The root configuration parses environment variables and sets sensible defaults for board types, hardware platforms, CAN transceiver GPIO pins, and queue parameters. It supports conditional compilation flags such as `PICO_BOARD`, `PICO_PLATFORM`, and `WIFI_ENABLED`.

For configuration parameters, pin definitions, and SDK integration details, see [CMake Configuration & Options](#8.1).

Sources: `CMakeLists.txt:30-167`

***

## 8.2 Filesystem Image Generation
PiCCANTE embeds static assets (such as the SvelteKit web frontend and default system files) into a LittleFS flash region. The build system integrates image generation tools to pack filesystem contents into binary formats compatible with the Pico flash layout.

For details on LittleFS image generation scripts and flash partitioning, see [Filesystem Image Generation](#8.2).

Sources: `CMakeLists.txt:172-200`

***

## 8.3 External Dependencies & USB Config
External libraries—including `can2040`, `tinyusb`, `FreeRTOS-Kernel`, `littlefs`, `pico-extras`, and `FreeRTOS-FAT-CLI`—are managed as Git submodules inside the `ext/` directory. USB stack behavior and descriptors are configured via custom TinyUSB headers and integration hooks.

For submodule paths, TinyUSB configuration options, and USB descriptor setups, see [External Dependencies & USB Config](#8.3).

Sources: `CMakeLists.txt:44-55`

***

## 8.4 CI/CD & Contributing
Continuous integration and release workflows are driven by GitHub Actions. These workflows handle automated PR checks, matrix builds across multiple board targets (`pico`, `pico_w`, `pico2`, `pico2_w`), snapshot generation, automated changelog compilation from commit footers, and release asset tagging.

Title: CI/CD Workflow Architecture
```mermaid
graph TD
    subgraph "GitHub Workflows"
        PR["PR_check.yml"]
        Snap["snapshots.yml"]
        Rel["release.yml"]
        Base["build_base.yml"]
        Changelog["generate-changelog.yml"]
    end
    subgraph "Artifacts & Releases"
        Binaries["PiCCANTE-*.uf2 / .elf"]
        GitHubRelease["GitHub Pre-Release / Release"]
    end
    PR -->|calls| Base
    Snap -->|calls| Base
    Rel -->|calls| Base
    Snap -->|calls| Changelog
    Rel -->|calls| Changelog
    Base -->|produces| Binaries
    Binaries -->|packaged into| GitHubRelease
    Changelog -->|attaches notes to| GitHubRelease
```
For CI workflows, formatting guidelines, and contribution instructions, see [CI/CD & Contributing](#8.4).

Sources: `.github/workflows/release.yml:1-30`, `.github/workflows/snapshots.yml:1-27`, `.github/workflows/build_base.yml:55-68`, `.github/workflows/generate-changelog.yml:1-25`

---

