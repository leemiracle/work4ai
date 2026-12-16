<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [src/lib/src/entities_dbg.cpp](src/lib/src/entities_dbg.cpp)

</details>



This section provides guidance for developers contributing to or extending IDASQL. It covers the build system architecture, continuous integration pipeline, testing infrastructure, and repository organization.

For instructions on building IDASQL for end-user deployment, see [Building from Source](#2.2). For extending IDASQL with custom virtual tables, see [Custom Virtual Tables](#6.6).

---

## Overview

IDASQL uses CMake as its build system, with multi-platform support for Linux, macOS, and Windows [CMakeLists.txt:1-5](). The project is structured as a header-only core library with separate executable targets for the CLI and IDA plugin. Continuous integration runs on GitHub Actions, performing automated builds and tests across all supported platforms before packaging releases [.github/workflows/build.yml:18-125]().

**Sources:** [CMakeLists.txt:1-20](), [.github/workflows/build.yml:1-125]()

---

## Development Workflow

```mermaid
graph TB
    DEV["Developer"]
    CLONE["git clone + submodule init"]
    SETUP["Set IDASDK environment"]
    CMAKE["cmake -B build"]
    BUILD["cmake --build build"]
    TEST["ctest --test-dir build"]
    COMMIT["git commit + push"]
    
    subgraph "Local Development"
        CLONE --> SETUP
        SETUP --> CMAKE
        CMAKE --> BUILD
        BUILD --> TEST
        TEST --> COMMIT
    end
    
    subgraph "CI/CD Automation"
        COMMIT --> GHA["GitHub Actions Trigger"]
        GHA --> BUILD_JOBS["build-linux<br/>build-macos<br/>build-windows"]
        BUILD_JOBS --> ARTIFACTS["Build Artifacts<br/>plugin-*, cli-*"]
        ARTIFACTS --> TAG_CHECK{"Tag Push?"}
        TAG_CHECK -->|refs/tags/v*| RELEASE["publish-release job"]
        TAG_CHECK -->|No| DONE["Build Complete"]
        RELEASE --> ZIP["Create release zips"]
        ZIP --> GH_RELEASE["GitHub Release"]
    end
    
    DEV --> CLONE
```

**Figure 1: Complete Development and Release Workflow**

The typical development cycle involves cloning the repository, configuring the build with CMake, and building the targets. Upon pushing commits, GitHub Actions automatically builds across all platforms [.github/workflows/build.yml:4-9](). Tagged releases trigger automated packaging and deployment [.github/workflows/build.yml:126-193]().

**Sources:** [CMakeLists.txt:1-13](), [.github/workflows/build.yml:3-16](), [.github/workflows/build.yml:126-193]()

---

## Build System Architecture

### CMake Configuration

The root `CMakeLists.txt` defines the project structure and build options:

| Component | CMake Target | Output Location | Description |
|-----------|--------------|-----------------|-------------|
| Core Library | Header-only | `src/lib/include` | Header-only IDA API wrappers [CMakeLists.txt:78]() |
| CLI Executable | `idasql` | `build/bin/` | Standalone command-line tool [CMakeLists.txt:16]() |
| IDA Plugin | `idasql` | `${IDASDK}/src/bin/plugins/` | In-process IDA plugin [.github/workflows/build.yml:45]() |
| MCP Server | `fastmcpp_core` | Linked into plugin | Optional MCP support [CMakeLists.txt:110]() |

**Sources:** [CMakeLists.txt:16-19](), [CMakeLists.txt:78](), [CMakeLists.txt:110](), [.github/workflows/build.yml:45]()

### Build Options

```mermaid
graph LR
    CMAKE_CONFIG["cmake -B build"]
    
    subgraph "CMake Options"
        BUILD_TYPE["-DCMAKE_BUILD_TYPE=Release"]
        MCP_SUPPORT["-DIDASQL_WITH_MCP=ON"]
        BUILD_EXAMPLES["-DIDASQL_BUILD_EXAMPLES=ON"]
    end
    
    subgraph "Environment Variables"
        IDASDK_ENV["IDASDK=path/to/ida-sdk"]
    end
    
    subgraph "Dependency Resolution"
        LIBXSQL["xsql::xsql target"]
        FASTMCPP["fastmcpp_core target"]
        IDA_CMAKE["ida_cmake"]
    end
    
    CMAKE_CONFIG --> BUILD_TYPE
    CMAKE_CONFIG --> MCP_SUPPORT
    CMAKE_CONFIG --> BUILD_EXAMPLES
    
    IDASDK_ENV --> CMAKE_CONFIG
    
    MCP_SUPPORT --> FASTMCPP
    CMAKE_CONFIG --> LIBXSQL
    CMAKE_CONFIG --> IDA_CMAKE
```

**Figure 2: CMake Configuration and Options**

The build system supports the following configuration options:

- **`IDASQL_WITH_MCP`**: Build with MCP server support via `fastmcpp` (default: ON) [CMakeLists.txt:84]().
- **`IDASQL_BUILD_EXAMPLES`**: Build IDASQL example programs as integration tests (default: ON) [CMakeLists.txt:147]().
- **`XSQL_WITH_THINCLIENT`**: Enables HTTP server support in the underlying `libxsql` [CMakeLists.txt:49]().

**Sources:** [CMakeLists.txt:49-52](), [CMakeLists.txt:84-115](), [CMakeLists.txt:147-150]()

### Dependency Resolution Strategy

```mermaid
graph TB
    START["CMake Configure"]
    
    subgraph "libxsql Resolution"
        CHECK_TARGET{"TARGET xsql::xsql?"}
        CHECK_SIBLING{"Sibling ../libxsql?"}
        FETCH_GH["FetchContent from GitHub"]
        
        ADD_SIBLING["add_subdirectory ../libxsql"]
    end
    
    subgraph "IDA SDK"
        FETCH_IDA_CMAKE["FetchContent ida-cmake"]
        BOOTSTRAP["include bootstrap.cmake"]
        FIND_SDK["find_package idasdk REQUIRED"]
    end
    
    START --> CHECK_TARGET
    CHECK_TARGET -->|Yes| FETCH_IDA_CMAKE
    CHECK_TARGET -->|No| CHECK_SIBLING
    CHECK_SIBLING -->|Yes| ADD_SIBLING
    CHECK_SIBLING -->|No| FETCH_GH
    
    ADD_SIBLING --> FETCH_IDA_CMAKE
    FETCH_GH --> FETCH_IDA_CMAKE
    
    FETCH_IDA_CMAKE --> BOOTSTRAP
    BOOTSTRAP --> FIND_SDK
```

**Figure 3: Dependency Resolution Logic**

The build system resolves dependencies in the following order:

1. **libxsql**: Checks for an existing target, then a sibling directory, and finally fetches from GitHub via `FetchContent` [CMakeLists.txt:58-74]().
2. **IDA SDK**: Bootstraps using `ida-cmake` (fetched from GitHub) to find the IDA SDK installation [CMakeLists.txt:26-35]().
3. **fastmcpp**: Fetched automatically if `IDASQL_WITH_MCP` is enabled [CMakeLists.txt:99-103]().

**Sources:** [CMakeLists.txt:26-35](), [CMakeLists.txt:58-74](), [CMakeLists.txt:99-103]()

### Version Synchronization

The project maintains a single source of truth for versioning in `src/common/idasql_version.hpp` [CMakeLists.txt:121](). The CMake script parses this file to:
1. Set `TOOL_VERSION_MAJOR/MINOR/PATCH` variables [CMakeLists.txt:123-128]().
2. Generate the `ida-plugin.json` manifest used by IDA Pro [CMakeLists.txt:138-141]().
3. Apply `VERSIONINFO` resources to Windows binaries [CMakeLists.txt:133]().

**Sources:** [CMakeLists.txt:118-141]()

---

## CI/CD Pipeline

### GitHub Actions Jobs

The `.github/workflows/build.yml` workflow defines the following jobs:

| Job Name | Runner | Purpose | Artifacts |
|----------|--------|---------|-----------|
| `build-linux` | ubuntu-latest | Build CLI and plugin for Linux | `plugin-linux`, `cli-linux` |
| `build-macos` | macos-latest | Build CLI and plugin for macOS | `plugin-macos`, `cli-macos` |
| `build-windows` | windows-latest | Build CLI and plugin for Windows | `plugin-windows`, `cli-windows` |
| `publish-release` | ubuntu-latest | Package and publish release | Release zips |

**Sources:** [.github/workflows/build.yml:19-125](), [.github/workflows/build.yml:126-193]()

### Build Job Structure

Each platform-specific build job follows the same pattern:
1. Checkout repository and recursive submodules [.github/workflows/build.yml:25-29]().
2. Clone IDA SDK from `HexRaysSA/ida-sdk` [.github/workflows/build.yml:32]().
3. Configure and build using CMake in `Release` mode [.github/workflows/build.yml:35-38]().
4. Upload artifacts (plugin and CLI binaries) [.github/workflows/build.yml:40-52]().

**Sources:** [.github/workflows/build.yml:22-53]()

### Release Automation

The `publish-release` job triggers on tag pushes (e.g., `v1.0.0`) [.github/workflows/build.yml:128](). It aggregates binaries from all platforms, organizes them into a standard directory structure, and creates two primary ZIP archives: `idasql_plugin-{tag}.zip` and `idasql_cli-{tag}.zip` [.github/workflows/build.yml:174-182](). These are then uploaded to a GitHub Release [.github/workflows/build.yml:184-192]().

**Sources:** [.github/workflows/build.yml:126-193]()

---

## Repository Configuration

### Directory Structure

```
idasql/
├── CMakeLists.txt             # Root build configuration
├── CMakePresets.json          # Standard build presets [CMakePresets.json:1-15]
├── src/
│   ├── include/               # Public headers
│   ├── lib/                   # Core library implementation
│   │   ├── include/           # Internal headers [CMakeLists.txt:78]
│   │   └── src/               # Virtual table definitions [src/lib/src/entities_dbg.cpp:96]
│   ├── cli/                   # CLI tool source
│   ├── plugin/                # IDA plugin source
│   └── common/                # Shared versioning and utils [CMakeLists.txt:121]
├── examples/                  # Integration tests/examples [CMakeLists.txt:149]
└── .github/workflows/         # CI/CD pipeline [build.yml:1-193]
```

**Sources:** [CMakeLists.txt:77-78](), [CMakeLists.txt:121](), [CMakeLists.txt:144-149](), [CMakePresets.json:1-15]()

---

## Next Steps

For detailed information on specific development topics, see:

- [Build System](#7.1) — Detailed CMake configuration and FetchContent management.
- [CI/CD Pipeline](#7.2) — GitHub Actions workflows and release automation.
- [Testing](#7.3) — Integration tests and the `examples/` directory harness.
- [Repository Configuration](#7.4) — Workspace settings and Git configuration.

---

