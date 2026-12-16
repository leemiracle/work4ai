<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 3 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor.yml](appveyor.yml)
- [xAnalyzer/xAnalyzer.vcxproj](xAnalyzer/xAnalyzer.vcxproj)

</details>



This document provides comprehensive information for developers who want to build, modify, or extend xAnalyzer. It covers the build system architecture, development environment setup, dependency management, and the automated CI/CD pipeline.

For information about the runtime plugin architecture, see [Plugin Architecture](#2.2). For details about extending the API definition system, see [API Definition System](#2.3).

## Development Environment Setup

xAnalyzer requires a Windows development environment with specific toolchain components for building both 32-bit and 64-bit plugin binaries.

### Required Tools

| Component | Version | Purpose |
|-----------|---------|---------|
| Visual Studio | 2017+ | Primary build toolchain |
| Platform Toolset | v141 | C++ compiler and linker |
| Windows SDK | 10.0.17763.0 | Target platform APIs |
| MSBuild | 15.0+ | Build automation |

### Development Workflow

```mermaid
graph TD
    DEV_SETUP["Development Setup"]
    CLONE["Clone Repository"]
    BUILD_DEBUG["Build Debug Configuration"]
    BUILD_RELEASE["Build Release Configuration"]
    TEST_X32["Test x32dbg Integration"]
    TEST_X64["Test x64dbg Integration"]
    
    DEV_SETUP --> CLONE
    CLONE --> BUILD_DEBUG
    BUILD_DEBUG --> BUILD_RELEASE
    BUILD_RELEASE --> TEST_X32
    BUILD_RELEASE --> TEST_X64
    
    subgraph "Build Outputs"
        DP32["xAnalyzer.dp32"]
        DP64["xAnalyzer.dp64"] 
        API_DEF["apis_def/"]
    end
    
    BUILD_RELEASE --> DP32
    BUILD_RELEASE --> DP64
    BUILD_RELEASE --> API_DEF
```

The development workflow follows a standard pattern where developers build both debug and release configurations before testing integration with the target debuggers.

**Sources:** [appveyor.yml:1-44](), [xAnalyzer/xAnalyzer.vcxproj:1-370]()

## Build System Architecture

The build system uses MSBuild with a complex dependency matrix supporting multiple architectures and configurations.

### Project Configuration Matrix

```mermaid
graph LR
    subgraph "Build Configurations"
        DEBUG_WIN32["Debug|Win32"]
        RELEASE_WIN32["Release|Win32"]
        DEBUG_X64["Debug|x64"]
        RELEASE_X64["Release|x64"]
    end
    
    subgraph "Output Directories"
        BIN_X32D["bin/x32d/"]
        BIN_X32["bin/x32/"]
        BIN_X64D["bin/x64d/"]
        BIN_X64["bin/x64/"]
    end
    
    subgraph "Target Extensions"
        DP32_DEBUG[".dp32 (Debug)"]
        DP32_RELEASE[".dp32 (Release)"]
        DP64_DEBUG[".dp64 (Debug)"]
        DP64_RELEASE[".dp64 (Release)"]
    end
    
    DEBUG_WIN32 --> BIN_X32D
    RELEASE_WIN32 --> BIN_X32
    DEBUG_X64 --> BIN_X64D
    RELEASE_X64 --> BIN_X64
    
    BIN_X32D --> DP32_DEBUG
    BIN_X32 --> DP32_RELEASE
    BIN_X64D --> DP64_DEBUG
    BIN_X64 --> DP64_RELEASE
```

The build system generates distinct output files for each architecture and configuration combination, with debug builds placed in separate directories for development isolation.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:72-87]()

### Source File Organization

The project contains a focused set of core implementation files alongside an extensive external dependency tree:

| File Type | Files | Purpose |
|-----------|-------|---------|
| Core Source | `pluginmain.cpp`, `plugin.cpp`, `xanalyzer.cpp` | Plugin implementation |
| Configuration | `ini.cpp`, `ini.h` | Settings management |
| Resources | `xAnalyzer.rc`, `icons.h` | UI resources |
| Plugin SDK | `pluginsdk/*` | x64dbg integration headers |

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:160-165]()

## External Dependencies

xAnalyzer integrates multiple external libraries with architecture-specific linking configurations.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core xAnalyzer"
        MAIN_CPP["pluginmain.cpp"]
        PLUGIN_CPP["plugin.cpp"] 
        XANALYZER_CPP["xanalyzer.cpp"]
    end
    
    subgraph "x64dbg Plugin SDK"
        BRIDGE_MAIN["bridgemain.h"]
        PLUGINS_H["_plugins.h"]
        SCRIPTAPI["_scriptapi*.h"]
    end
    
    subgraph "Disassembly & Analysis"
        CAPSTONE["Capstone Engine"]
        CAPSTONE_X86["capstone_x86.lib"]
        CAPSTONE_X64["capstone_x64.lib"]
    end
    
    subgraph "Pattern Matching & Debug"
        YARA["Yara Engine"]
        YARA_X86["yara_x86.lib"]
        YARA_X64["yara_x64.lib"]
        TITAN["TitanEngine"]
        TITAN_X86["TitanEngine_x86.lib"]
        TITAN_X64["TitanEngine_x64.lib"]
    end
    
    subgraph "Data Processing"
        JANSSON["JSON Processing"]
        JANSSON_X86["jansson_x86.lib"]
        JANSSON_X64["jansson_x64.lib"]
        XED["XEDParse"]
        XED_X86["XEDParse_x86.lib"]
        XED_X64["XEDParse_x64.lib"]
    end
    
    MAIN_CPP --> BRIDGE_MAIN
    PLUGIN_CPP --> PLUGINS_H
    XANALYZER_CPP --> SCRIPTAPI
    
    XANALYZER_CPP --> CAPSTONE
    CAPSTONE --> CAPSTONE_X86
    CAPSTONE --> CAPSTONE_X64
    
    XANALYZER_CPP --> YARA
    YARA --> YARA_X86
    YARA --> YARA_X64
    
    XANALYZER_CPP --> TITAN
    TITAN --> TITAN_X86
    TITAN --> TITAN_X64
    
    PLUGIN_CPP --> JANSSON
    JANSSON --> JANSSON_X86
    JANSSON --> JANSSON_X64
    
    XANALYZER_CPP --> XED
    XED --> XED_X86
    XED --> XED_X64
```

Each external library maintains separate builds for x86 and x64 architectures, with the build system automatically selecting the appropriate version based on the target platform configuration.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:252-359]()

### Library Linking Configuration

The project uses conditional library inclusion based on build configuration:

```mermaid
graph LR
    subgraph "Win32 Builds"
        WIN32_LIBS["capstone_x86.lib<br/>yara_x86.lib<br/>TitanEngine_x86.lib<br/>jansson_x86.lib<br/>XEDParse_x86.lib<br/>x32bridge.lib<br/>x32dbg.lib"]
    end
    
    subgraph "x64 Builds"
        X64_LIBS["capstone_x64.lib<br/>yara_x64.lib<br/>TitanEngine_x64.lib<br/>jansson_x64.lib<br/>XEDParse_x64.lib<br/>x64bridge.lib<br/>x64dbg.lib"]
    end
    
    subgraph "Build Configurations"
        DEBUG_WIN32_CONFIG["Debug|Win32"]
        RELEASE_WIN32_CONFIG["Release|Win32"]
        DEBUG_X64_CONFIG["Debug|x64"]
        RELEASE_X64_CONFIG["Release|x64"]
    end
    
    DEBUG_WIN32_CONFIG --> WIN32_LIBS
    RELEASE_WIN32_CONFIG --> WIN32_LIBS
    DEBUG_X64_CONFIG --> X64_LIBS
    RELEASE_X64_CONFIG --> X64_LIBS
```

The MSBuild configuration uses `ExcludedFromBuild` conditions to ensure only architecture-appropriate libraries are linked for each target platform.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:252-359]()

## Continuous Integration Pipeline

The project uses AppVeyor for automated building and deployment with GitHub integration.

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger Conditions"
        CODE_CHANGE["Code Changes"]
        API_CHANGE["API Definition Changes"]
        PROJECT_CHANGE["Project File Changes"]
    end
    
    subgraph "AppVeyor Build Process"
        APPVEYOR_START["AppVeyor Triggered"]
        BUILD_WIN32["MSBuild Win32 Release"]
        BUILD_X64["MSBuild x64 Release"]
        COLLECT_ARTIFACTS["Collect Build Artifacts"]
    end
    
    subgraph "Build Artifacts"
        ARTIFACT_DP32["xAnalyzer.dp32"]
        ARTIFACT_DP64["xAnalyzer.dp64"]
        ARTIFACT_APIS["apis_def directory"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASE["GitHub Release Creation"]
        VERSION_TAG["Version Tag: 2.5.{build}"]
        EMAIL_NOTIFY["Email Notification"]
    end
    
    CODE_CHANGE --> APPVEYOR_START
    API_CHANGE --> APPVEYOR_START
    PROJECT_CHANGE --> APPVEYOR_START
    
    APPVEYOR_START --> BUILD_WIN32
    APPVEYOR_START --> BUILD_X64
    BUILD_WIN32 --> COLLECT_ARTIFACTS
    BUILD_X64 --> COLLECT_ARTIFACTS
    
    COLLECT_ARTIFACTS --> ARTIFACT_DP32
    COLLECT_ARTIFACTS --> ARTIFACT_DP64
    COLLECT_ARTIFACTS --> ARTIFACT_APIS
    
    ARTIFACT_DP32 --> GITHUB_RELEASE
    ARTIFACT_DP64 --> GITHUB_RELEASE
    ARTIFACT_APIS --> GITHUB_RELEASE
    GITHUB_RELEASE --> VERSION_TAG
    GITHUB_RELEASE --> EMAIL_NOTIFY
```

The CI pipeline automatically triggers on changes to source files, API definitions, or project configuration files, ensuring consistent builds and releases.

**Sources:** [appveyor.yml:1-44]()

### Build Commands

The AppVeyor configuration executes specific MSBuild commands for each architecture:

```bash
msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=Win32
msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=x64
```

These commands target the Release configuration for both platforms, producing the final distributable plugin files.

**Sources:** [appveyor.yml:17-20]()

## Compiler Configuration

The build system uses specific compiler settings optimized for plugin development:

| Setting | Value | Purpose |
|---------|-------|---------|
| `ConfigurationType` | `DynamicLibrary` | Generates DLL output |
| `PlatformToolset` | `v141` | Visual Studio 2017 compiler |
| `CharacterSet` | `MultiByte` | ANSI character support |
| `RuntimeLibrary` | `MultiThreaded` | Static runtime linking |
| `WholeProgramOptimization` | `true` | Release build optimization |

The Release configuration uses static runtime linking (`MultiThreaded`) to eliminate external runtime dependencies, ensuring the plugin can load in any x64dbg environment.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:28-55](), [xAnalyzer/xAnalyzer.vcxproj:88-139]()

## Development Best Practices

### Building from Source

1. Clone the repository with all submodules
2. Open `xAnalyzer.sln` in Visual Studio 2017 or later
3. Build both Win32 and x64 Release configurations
4. Copy output files to x64dbg plugin directories:
   - `xAnalyzer.dp32` → `x32dbg/plugins/`
   - `xAnalyzer.dp64` → `x64dbg/plugins/`
   - `apis_def/` → Both plugin directories

### Testing Integration

The plugin requires testing in both x32dbg and x64dbg environments to ensure compatibility across architectures. The development process should include verification of:

- Plugin loading and initialization
- Menu integration and command registration
- Analysis engine functionality
- API definition file loading

**Sources:** [appveyor.yml:21-27]()

---

