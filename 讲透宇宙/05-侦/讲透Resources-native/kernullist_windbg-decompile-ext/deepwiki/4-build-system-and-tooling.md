<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · page 4 Build System and Tooling · fetched 2026-11-16 -->

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [scripts/Build.ps1](scripts/Build.ps1)

</details>



This page provides an overview of the build system and toolchain orchestration for `windbg-decompile-ext`, covering CMake configuration targets, PowerShell build automation scripts, and automated snapshot testing. The codebase relies entirely on a CMake-driven C++20 build pipeline tailored for Windows targets, coordinated via helper PowerShell modules.

For detailed technical breakdowns of targets, scripting logic, and test harnesses, refer to the child pages:
- [CMake Targets and Dependency Resolution](#4.1)
- [Build Scripts](#4.2)
- [Snapshot Testing](#4.3)

---

## Build System Architecture

The build infrastructure bridges developer invocation via PowerShell scripts down to CMake targets, third-party vendored dependencies (such as Zydis and DbgEng SDK headers), and automated verification suites.

```mermaid
graph TD
    PS["PowerShell Scripts<br/>scripts/Build.ps1"] -->|Invokes| CMake["CMake Configuration<br/>CMakeLists.txt"]
    CMake -->|Resolves| Zydis["Zydis Dependency<br/>third_party/zydis"]
    CMake -->|Resolves| DbgEng["DbgEng SDK<br/>third_party/dbgeng"]
    CMake -->|Generates Version| RC["Version Resource<br/>generated/decomp_version.rc"]
    CMake -->|Builds Targets| Targets["Build Targets<br/>decomp_shared / decomp_extension / decomp_snapshot_tests"]
    Targets -->|Verified By| Tests["Snapshot Tests<br/>tests/snapshot_tests.cpp"]

    subgraph CodeEntitySpace
        PS
        CMake
        Zydis
        DbgEng
        RC
        Targets
        Tests
    end
```

Sources: [CMakeLists.txt:1-181](), [scripts/Build.ps1:1-121]()

---

## 4.1. CMake Targets and Dependency Resolution

The root `CMakeLists.txt` establishes the project structure, enforces C++20 requirements (`CMAKE_CXX_STANDARD 20`), applies strict MSVC compilation warnings (`/W4`, `/EHsc`, `/permissive-`), and manages external dependencies [CMakeLists.txt:1-97](). 

Key aspects handled by the configuration include:
- **Target Distribution**: Defining libraries and executables like `decomp_shared`, `decomp_extension`, and `decomp_snapshot_tests`.
- **Zydis Integration**: Supporting `auto`, `vendor`, or `fetch` resolution strategies for the Zydis disassembler [CMakeLists.txt:13-58]().
- **DbgEng SDK Path Resolution**: Automatically locating Windows Debugging Tools headers (`dbgeng.h`) and import libraries across standard registry paths, environment variables (`DEBUGGERS_ROOT`), or vendored trees [CMakeLists.txt:81-180]().
- **Version Resource Generation**: Reading version strings from `version.txt` to dynamically generate Windows resource files (`decomp_version.rc`) [CMakeLists.txt:60-80]().

For detailed target breakdowns and fallback logic, see [CMake Targets and Dependency Resolution](#4.1).

Sources: [CMakeLists.txt:1-181]()

---

## 4.2. Build Scripts

To simplify local development and continuous integration, a suite of PowerShell scripts under `scripts/` orchestrates environment setup, CMake invocation, build configurations, and release packaging [scripts/Build.ps1:1-121]().

The primary scripts include:
- **`Build.ps1`**: The main orchestration entrypoint handling generator selection, architecture configuration (`x64`), debug/release types, and symbol API options [scripts/Build.ps1:1-121]().
- **`BuildCommon.ps1`**: Shared helper functions for path resolution, CMake discovery, and process logging.
- **`Build-Legacy.ps1` & `Configure-VisualStudio.ps1`**: Specialized helpers for legacy toolchains and IDE environment initialization.
- **`Invoke-ReleaseBuild.ps1`**: Packaging script for distribution artifacts.

For parameters, script usage, and automation workflows, see [Build Scripts](#4.2).

Sources: [scripts/Build.ps1:1-121]()

---

## 4.3. Snapshot Testing

The build ecosystem includes regression validation through snapshot tests (`decomp_snapshot_tests`). These tests verify prompt serialization, analyzer output consistency, and client mock transport behavior against known good references without needing a live WinDbg instance attached.

For details on test harnesses, implementation files (`tests/snapshot_tests.cpp`), and test execution, see [Snapshot Testing](#4.3).

Sources: [.gitignore:1-15]()

---

