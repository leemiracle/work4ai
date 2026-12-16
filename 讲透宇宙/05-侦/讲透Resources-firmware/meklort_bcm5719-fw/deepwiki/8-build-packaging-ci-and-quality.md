<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 8 Build, Packaging, CI and Quality · fetched 2026-11-16 -->

# Build, Packaging, CI and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins.groovy](.jenkins.groovy)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ape/uswid.ini.in](ape/uswid.ini.in)
- [build.sh](build.sh)
- [cmake/arm.cmake](cmake/arm.cmake)
- [cmake/compiler.cmake](cmake/compiler.cmake)
- [cmake/compiler.uswid.ini.in](cmake/compiler.uswid.ini.in)
- [cmake/mips.cmake](cmake/mips.cmake)

</details>



## Purpose and Scope

This page provides a high-level overview of the build orchestration, toolchain integration, packaging, continuous integration (CI), and code quality enforcement for the `bcm5719-fw` project. The build system is anchored by CMake [CMakeLists.txt:1-70]() and orchestrated via shell automation [build.sh:1-114]() to support cross-compilation for MIPS (Stage1) and ARM Cortex-M3 (APE) targets, alongside host-side utilities and simulators. 

For deep technical details on versioning, fwupd packaging, and LVFS distribution, see [Versioning, fwupd and Packaging](#8.1). For details on static analysis, linting, formatting rules, and Jenkins pipeline stages, see [Code Quality, Lint and CI Pipeline](#8.2).

```mermaid
graph TD
    subgraph "Build Orchestration"
        BS[("build.sh")] --> CM["CMakeLists.txt"]
        CM --> CC["cmake/compiler.cmake"]
        CM --> AC["cmake/arm.cmake"]
        CM --> MC["cmake/mips.cmake"]
    end
    subgraph "Targets & Packages"
        AC -->|"arm_add_executable"| APE["APE Firmware"]
        MC -->|"mips_add_executable"| ST1["Stage1 Firmware"]
        CM --> PKG["CPack / fwupd .cab"]
    end
    BS -->|"check-format & test"| QA["Quality Gates"]
```
*Figure 1: High-level build and packaging flow showing core CMake modules and orchestration scripts.*

Sources: `CMakeLists.txt:45-71`, `build.sh:46-115`, `cmake/arm.cmake:45-101`, `cmake/mips.cmake:60-91`, `cmake/compiler.cmake:45-58`

---

## 8.1 Versioning, fwupd and Packaging

The project utilizes automated version discovery, software identification tagging (`uSWID`), and packaging modules to generate release artifacts, source tarballs, and firmware update packages (`.cab`) compatible with `fwupd` and the Linux Vendor Firmware Service (LVFS) [README.md:33-65](). 

Version variables are initialized through CMake modules like `cmake/version.cmake` [CMakeLists.txt:48](), feeding into CPack configuration files and fwupd metadata generators. Executables are embedded with uSWID metadata blocks via helper functions defined in `cmake/uswid.cmake` [CMakeLists.txt:49]() and target-specific configuration templates (e.g., `ape/uswid.ini.in`).

For comprehensive information regarding version scheme injection, CPack archive rules, `fwupd` metainfo/changelog generation, and LVFS distribution workflows, refer to the child page:
*   [Versioning, fwupd and Packaging](#8.1)

Sources: `README.md:33-65`, `CMakeLists.txt:48-53`, `cmake/arm.cmake:72-88`, `ape/uswid.ini.in:1-26`

---

## 8.2 Code Quality, Lint and CI Pipeline

Code standards, formatting compliance, and static analysis are strictly enforced across the codebase using dedicated CMake modules and automated CI stages [.jenkins.groovy:45-129](). 

The build pipeline leverages `clang-format` and static analysis hooks initialized in top-level files such as `cmake/clang-format.cmake` and `cmake/clang-analyzer.cmake` [CMakeLists.txt:55-56](). Target-specific linter configuration files (e.g., `.clang-arm.lnt` and `.clang-mips.lnt`) are dynamically generated during CMake configuration to validate architecture-specific code constraints [cmake/arm.cmake:61](), [cmake/mips.cmake:59](). Continuous integration is managed via `.jenkins.groovy` [.jenkins.groovy:1-129](), executing parallel builds across multiple host environments (`ubuntu-23.10-ppc64le`, `ubuntu-24.04-arm64`, and `freebsd14-arm64`) [.jenkins.groovy:122-129]().

```mermaid
graph TD
    subgraph "CI Pipeline [.jenkins.groovy]"
        ND["node()"] --> PL["parallel()"]
        PL --> UPP["ubuntu-23.10-ppc64le"]
        PL --> UAP["ubuntu-24.04-arm64"]
        PL --> FBP["freebsd14-arm64"]
    end
    subgraph "Quality & Test Stages"
        UPP --> BS["do_build()"]
        BS --> SH["build.sh"]
        SH --> CF["check-format"]
        SH --> CA["clang-analyzer"]
        SH --> TST["cmake --build . --target test"]
    end
```
*Figure 2: Jenkins CI execution pipeline and quality gates.*

For comprehensive documentation on linter integration, banned function headers (`include/banned.h`), test target definitions, and Jenkins stage breakdowns, refer to the child page:
*   [Code Quality, Lint and CI Pipeline](#8.2)

Sources: `.jenkins.groovy:45-130`, `CMakeLists.txt:45-58`, `build.sh:105-110`, `cmake/arm.cmake:61-61`, `cmake/mips.cmake:59-59`

---

