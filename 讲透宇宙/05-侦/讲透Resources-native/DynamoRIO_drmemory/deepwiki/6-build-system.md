<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [drmemory/docs/release.dox](drmemory/docs/release.dox)
- [drmemory/docs/using.dox](drmemory/docs/using.dox)
- [drmemory/frontend.c](drmemory/frontend.c)
- [drsymcache/CMakeLists.txt](drsymcache/CMakeLists.txt)
- [drsyscall/CMakeLists.txt](drsyscall/CMakeLists.txt)
- [make/rccheck.cmake](make/rccheck.cmake)
- [make/resources.rc](make/resources.rc)
- [tools/verinfo.c](tools/verinfo.c)
- [umbra/CMakeLists.txt](umbra/CMakeLists.txt)

</details>



This document covers Dr. Memory's CMake-based build system, including platform configuration, dependency management, tool selection, and output generation. For information about the testing infrastructure that integrates with this build system, see [Testing Infrastructure](#7). For details about the standalone tools built by this system, see [Standalone Tools](#5).

## Overview

Dr. Memory uses CMake as its primary build system to support cross-platform compilation across Windows, Linux, macOS, and Android. The build system manages complex configurations including multiple architectures (x86, x64, ARM), different tools (Dr. Memory, Dr. Heapstat), and integration with the DynamoRIO platform.

```mermaid
graph TD
    subgraph "Build Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Main Build Configuration"]
        POLICIES["make/policies.cmake<br/>Build Policies"]
        PLATFORM_DETECT["Platform Detection<br/>Windows/Linux/macOS/Android"]
        ARCH_DETECT["Architecture Detection<br/>x86/x64/ARM"]
    end
    
    subgraph "Tool Selection"
        TOOL_SELECT["Tool Selection Logic"]
        DRMEMORY_BUILD["Dr. Memory Build"]
        DRHEAPSTAT_BUILD["Dr. Heapstat Build"]
    end
    
    subgraph "Component Builds"
        FRONTEND["drmemory/frontend.c<br/>Frontend Executable"]
        DRSYSCALL_CMAKE["drsyscall/CMakeLists.txt<br/>System Call Extension"]
        UMBRA_CMAKE["umbra/CMakeLists.txt<br/>Shadow Memory Extension"]
        DRSYMCACHE_CMAKE["drsymcache/CMakeLists.txt<br/>Symbol Cache Extension"]
    end
    
    subgraph "DynamoRIO Integration"
        DR_CONFIG["DynamoRIO Configuration"]
        DR_LOCAL["Local DR Build"]
        DR_EXTERNAL["External DR Package"]
    end
    
    subgraph "Output Generation"
        BIN_OUTPUT["bin/ directory<br/>Executables"]
        LIB_OUTPUT["lib/ directory<br/>Libraries"]
        RESOURCES["resources.rc<br/>Version Information"]
    end
    
    CMAKE_MAIN --> POLICIES
    CMAKE_MAIN --> PLATFORM_DETECT
    CMAKE_MAIN --> ARCH_DETECT
    CMAKE_MAIN --> TOOL_SELECT
    
    TOOL_SELECT --> DRMEMORY_BUILD
    TOOL_SELECT --> DRHEAPSTAT_BUILD
    
    CMAKE_MAIN --> FRONTEND
    CMAKE_MAIN --> DRSYSCALL_CMAKE
    CMAKE_MAIN --> UMBRA_CMAKE
    CMAKE_MAIN --> DRSYMCACHE_CMAKE
    
    CMAKE_MAIN --> DR_CONFIG
    DR_CONFIG --> DR_LOCAL
    DR_CONFIG --> DR_EXTERNAL
    
    CMAKE_MAIN --> BIN_OUTPUT
    CMAKE_MAIN --> LIB_OUTPUT
    CMAKE_MAIN --> RESOURCES
```

**Build System Architecture Overview**

Sources: [CMakeLists.txt:1-1200](), [make/policies.cmake:1-50]()

## Platform and Architecture Configuration

The build system automatically detects the target platform and architecture, setting appropriate compilation flags and library dependencies for each environment.

### Platform Detection

```mermaid
graph TD
    subgraph "Platform Detection Logic"
        PLATFORM_CHECK["Platform Detection"]
        WINDOWS["WIN32<br/>Windows Platform"]
        LINUX["UNIX && !APPLE<br/>Linux Platform"]
        MACOS["APPLE<br/>macOS Platform"]
        ANDROID["CMAKE_SYSTEM_NAME=Android<br/>Android Platform"]
    end
    
    subgraph "Platform-Specific Configuration"
        WIN_CONFIG["Windows Configuration<br/>- Visual Studio flags<br/>- dbghelp.dll detection<br/>- DDK/WDK paths"]
        LINUX_CONFIG["Linux Configuration<br/>- GCC flags<br/>- libunwind detection<br/>- Visibility settings"]
        MAC_CONFIG["macOS Configuration<br/>- Clang flags<br/>- DWARF settings<br/>- dsymutil integration"]
        ANDROID_CONFIG["Android Configuration<br/>- NDK toolchain<br/>- Device copy support<br/>- SELinux handling"]
    end
    
    PLATFORM_CHECK --> WINDOWS
    PLATFORM_CHECK --> LINUX
    PLATFORM_CHECK --> MACOS
    PLATFORM_CHECK --> ANDROID
    
    WINDOWS --> WIN_CONFIG
    LINUX --> LINUX_CONFIG
    MACOS --> MAC_CONFIG
    ANDROID --> ANDROID_CONFIG
```

**Platform Configuration Flow**

The build system sets platform-specific defines and configurations:

- **Windows**: Configures Visual Studio compiler flags, locates debug libraries (`dbghelp.dll`, `symsrv.dll`), and sets up Windows-specific resource compilation
- **Linux**: Sets up GCC warning flags, libunwind detection, and position-independent code compilation
- **macOS**: Configures Clang-specific settings, DWARF debug format preferences, and `dsymutil` integration for debug symbols
- **Android**: Handles NDK cross-compilation, device deployment via ADB, and SELinux considerations

Sources: [CMakeLists.txt:70-76](), [CMakeLists.txt:484-670](), [CMakeLists.txt:302-482]()

### Architecture Configuration

```mermaid
graph TD
    subgraph "Architecture Detection"
        ARCH_CHECK["CMAKE_SYSTEM_PROCESSOR"]
        ARM_DETECT["arm* processors"]
        X86_DETECT["Other processors"]
    end
    
    subgraph "Architecture Settings"
        ARM_CONFIG["ARM Configuration<br/>SET(ARM 1)<br/>armv7-a flags<br/>NEON support"]
        X86_CONFIG["X86 Configuration<br/>SET(X86 1)<br/>32/64-bit detection"]
        BITNESS["CMAKE_SIZEOF_DATA_PTR<br/>Pointer size detection"]
        X64_SET["X64=ON, LIB_ARCH=lib64<br/>BIN_ARCH=bin64"]
        X32_SET["X64=OFF, LIB_ARCH=lib32<br/>BIN_ARCH=bin"]
    end
    
    ARCH_CHECK --> ARM_DETECT
    ARCH_CHECK --> X86_DETECT
    
    ARM_DETECT --> ARM_CONFIG
    X86_DETECT --> X86_CONFIG
    X86_CONFIG --> BITNESS
    BITNESS --> X64_SET
    BITNESS --> X32_SET
```

**Architecture-Specific Build Configuration**

Sources: [CMakeLists.txt:99-105](), [CMakeLists.txt:262-271](), [CMakeLists.txt:330-345]()

## Tool Selection and Configuration

The build system supports building different memory debugging tools from the same codebase through CMake options.

### Tool Selection Logic

```mermaid
graph TD
    subgraph "Tool Selection"
        TOOL_OPTION["TOOL_DR_HEAPSTAT option"]
        DRMEMORY_PATH["Dr. Memory Path<br/>toolname=drmemory<br/>TOOL_DR_MEMORY=ON"]
        DRHEAPSTAT_PATH["Dr. Heapstat Path<br/>toolname=drheapstat<br/>TOOL_DR_HEAPSTAT=ON"]
    end
    
    subgraph "Tool-Specific Configuration"
        DRMEM_DEFINES["Dr. Memory Defines<br/>-DTOOL_DR_MEMORY<br/>toolname_cap='Dr. Memory'"]
        DRHEAP_DEFINES["Dr. Heapstat Defines<br/>-DTOOL_DR_HEAPSTAT<br/>-DUSE_MD5 (optional)<br/>toolname_cap='Dr. Heapstat'"]
    end
    
    subgraph "Common Configuration"
        SHARED_SETTINGS["Shared Settings<br/>Version numbers<br/>Build directories<br/>Common defines"]
    end
    
    TOOL_OPTION --> DRMEMORY_PATH
    TOOL_OPTION --> DRHEAPSTAT_PATH
    
    DRMEMORY_PATH --> DRMEM_DEFINES
    DRHEAPSTAT_PATH --> DRHEAP_DEFINES
    
    DRMEM_DEFINES --> SHARED_SETTINGS
    DRHEAP_DEFINES --> SHARED_SETTINGS
```

**Tool Configuration Variables**

The build system uses these key variables for tool selection:
- `toolname`: Base name used for executables and directories
- `toolname_cap`: Capitalized tool name for display
- `TOOL_DR_MEMORY`/`TOOL_DR_HEAPSTAT`: Preprocessor defines for conditional compilation

Sources: [CMakeLists.txt:134-154](), [CMakeLists.txt:117-126]()

## Version Management

Dr. Memory uses a sophisticated version numbering system that incorporates source control information for unique build identification.

```mermaid
graph TD
    subgraph "Version Source Detection"
        VCS_CHECK["Version Control Check"]
        SVN_PATH["SVN Repository<br/>.svn directory"]
        GIT_PATH["Git Repository<br/>.git directory"]
        FALLBACK["No VCS<br/>Default timestamp"]
    end
    
    subgraph "Version Number Generation"
        SVN_REV["SVN Revision<br/>svn info command"]
        GIT_TIMESTAMP["Git Timestamp<br/>git log -n 1 --format=%ct"]
        DATE_FALLBACK["System Date<br/>date +%s command"]
        DAYCOUNT_CALC["Daycount Calculation<br/>timestamp / (60*60*24)"]
    end
    
    subgraph "Version Assembly"
        PATCH_LEVEL["VERSION_NUMBER_PATCHLEVEL"]
        FULL_VERSION["TOOL_VERSION_NUMBER<br/>2.6.{patchlevel}"]
        BUILD_NUMBER["TOOL_BUILD_NUMBER<br/>Formula from version"]
        VERSION_DEFINES["Version Defines<br/>-DVERSION_NUMBER<br/>-DVERSION_STRING<br/>-DBUILD_NUMBER"]
    end
    
    VCS_CHECK --> SVN_PATH
    VCS_CHECK --> GIT_PATH
    VCS_CHECK --> FALLBACK
    
    SVN_PATH --> SVN_REV
    GIT_PATH --> GIT_TIMESTAMP
    FALLBACK --> DATE_FALLBACK
    
    GIT_TIMESTAMP --> DAYCOUNT_CALC
    DATE_FALLBACK --> DAYCOUNT_CALC
    
    SVN_REV --> PATCH_LEVEL
    DAYCOUNT_CALC --> PATCH_LEVEL
    
    PATCH_LEVEL --> FULL_VERSION
    FULL_VERSION --> BUILD_NUMBER
    BUILD_NUMBER --> VERSION_DEFINES
```

**Version Number Calculation**

For Git repositories, the build system calculates a day count from the most recent commit timestamp to create a monotonically increasing version number that remains stable for the same commit across different build environments.

Sources: [CMakeLists.txt:156-253]()

## DynamoRIO Integration

Dr. Memory builds on top of DynamoRIO, and the build system handles both local DynamoRIO builds and external DynamoRIO installations.

### DynamoRIO Configuration

```mermaid
graph TD
    subgraph "DynamoRIO Detection"
        DR_DIR_CHECK["DynamoRIO_DIR variable"]
        USER_SPECIFIED["User-specified Path<br/>External DynamoRIO"]
        LOCAL_BUILD["Local Build Path<br/>Git submodule"]
    end
    
    subgraph "External DynamoRIO"
        DR_FIND["find_package(DynamoRIO)"]
        VERSION_CHECK["Version validation<br/>DynamoRIO_VERSION_REQUIRED"]
        CONFIG_IMPORT["Import DynamoRIOConfig.cmake"]
    end
    
    subgraph "Local DynamoRIO Build"
        SUBMODULE["Git Submodule<br/>dynamorio/"]
        DR_OPTIONS["DynamoRIO Build Options<br/>BUILD_DOCS=OFF<br/>BUILD_SAMPLES=OFF"]
        INSTALL_CONFIG["Installation Configuration<br/>DO_DR_INSTALL=OFF<br/>DO_DR_INSTALL_TARGETS=ON"]
    end
    
    subgraph "Common Configuration"
        DR_FLAGS["DynamoRIO Flags<br/>-disable_traces<br/>-bb_single_restore_prefix<br/>-max_bb_instrs 256"]
        CLIENT_CONFIG["Client Configuration<br/>configure_DynamoRIO_client()"]
    end
    
    DR_DIR_CHECK --> USER_SPECIFIED
    DR_DIR_CHECK --> LOCAL_BUILD
    
    USER_SPECIFIED --> DR_FIND
    DR_FIND --> VERSION_CHECK
    VERSION_CHECK --> CONFIG_IMPORT
    
    LOCAL_BUILD --> SUBMODULE
    SUBMODULE --> DR_OPTIONS
    DR_OPTIONS --> INSTALL_CONFIG
    
    CONFIG_IMPORT --> CLIENT_CONFIG
    INSTALL_CONFIG --> CLIENT_CONFIG
    CLIENT_CONFIG --> DR_FLAGS
```

**DynamoRIO Build Integration**

The build system automatically configures DynamoRIO with optimal settings for Dr. Memory, including disabling traces for better shadow memory performance and setting appropriate instrumentation limits.

Sources: [CMakeLists.txt:816-948](), [CMakeLists.txt:108-116]()

## Component Build System

Dr. Memory's modular architecture is reflected in its component-based build system, where each major component has its own CMakeLists.txt file.

### Component Configuration Pattern

```mermaid
graph TD
    subgraph "Component Build Pattern"
        COMPONENT_CMAKE["Component CMakeLists.txt"]
        MACRO_CONFIG["configure_{component}_target<br/>Common configuration"]
        MACRO_EXPORT["export_{component}_target<br/>Export configuration"]
        
        SHARED_LIB["Shared Library Target<br/>Public API export"]
        STATIC_LIB["Static Library Target<br/>Side-by-side static"]
        INTERNAL_LIB["Internal Library Target<br/>Debug infrastructure"]
    end
    
    subgraph "Configuration Steps"
        PIC_FLAGS["Position Independent Code<br/>-fPIC on Unix"]
        DEFINES_CONFIG["Preprocessor Defines<br/>DEFINES_NO_D"]
        DR_EXTENSIONS["DynamoRIO Extensions<br/>drmgr, drcontainers, drsyms"]
        EXPORT_SETUP["Export Target Setup<br/>INTERFACE_LINK_LIBRARIES"]
    end
    
    COMPONENT_CMAKE --> MACRO_CONFIG
    COMPONENT_CMAKE --> MACRO_EXPORT
    
    MACRO_CONFIG --> SHARED_LIB
    MACRO_CONFIG --> STATIC_LIB
    MACRO_CONFIG --> INTERNAL_LIB
    
    MACRO_CONFIG --> PIC_FLAGS
    MACRO_CONFIG --> DEFINES_CONFIG
    MACRO_CONFIG --> DR_EXTENSIONS
    MACRO_EXPORT --> EXPORT_SETUP
```

**Component Build Examples**

Each Dr. Memory Framework (DRMF) component follows this pattern:

- **drsyscall**: System call monitoring framework with Windows-specific syscall tables
- **umbra**: Shadow memory framework with architecture-specific implementations
- **drsymcache**: Symbol caching for performance optimization

Sources: [drsyscall/CMakeLists.txt:86-115](), [umbra/CMakeLists.txt:53-78](), [drsymcache/CMakeLists.txt:49-77]()

## Resource and Metadata Management

The build system handles Windows resource compilation and version information embedding across all built binaries.

### Resource Compilation System

```mermaid
graph TD
    subgraph "Resource Configuration"
        RESOURCE_RC["make/resources.rc<br/>Common resource template"]
        RC_DEFINES["RC_IS_* Defines<br/>Binary-specific configuration"]
        VERSION_VARS["Version Variables<br/>VERSION_STRING<br/>VERSION_COMMAS<br/>BUILD_NUMBER"]
    end
    
    subgraph "Binary-Specific Resources"
        FRONTEND_RC["RC_IS_FRONTEND<br/>drmemory.exe"]
        TOOLLIB_RC["RC_IS_TOOLLIB<br/>drmemorylib.dll"]
        DRSYSCALL_RC["RC_IS_DRSYSCALL<br/>drsyscall.dll"]
        UMBRA_RC["RC_IS_UMBRA<br/>umbra.dll"]
    end
    
    subgraph "Resource Content"
        FILE_VERSION["File Version Info<br/>FILEVERSION/PRODUCTVERSION"]
        FILE_DESC["File Description<br/>Tool-specific descriptions"]
        COMPANY_INFO["Company Information<br/>Copyright notices"]
    end
    
    subgraph "Validation"
        VERINFO_TOOL["tools/verinfo.c<br/>Version validation utility"]
        RCCHECK_CMAKE["make/rccheck.cmake<br/>Resource verification"]
    end
    
    RESOURCE_RC --> RC_DEFINES
    RC_DEFINES --> FRONTEND_RC
    RC_DEFINES --> TOOLLIB_RC
    RC_DEFINES --> DRSYSCALL_RC
    RC_DEFINES --> UMBRA_RC
    
    VERSION_VARS --> FILE_VERSION
    RC_DEFINES --> FILE_DESC
    FILE_VERSION --> COMPANY_INFO
    
    COMPANY_INFO --> VERINFO_TOOL
    VERINFO_TOOL --> RCCHECK_CMAKE
```

**Resource Management Process**

The build system uses a single resource template that generates appropriate version information for each binary based on preprocessor defines. This ensures consistent versioning across all Dr. Memory components.

Sources: [make/resources.rc:1-209](), [tools/verinfo.c:30-76](), [make/rccheck.cmake:25-54]()

## Build Output Structure

The build system organizes outputs in a standardized directory structure that matches the installation layout.

### Output Directory Organization

| Directory | Content | Purpose |
|-----------|---------|---------|
| `bin/` or `bin64/` | Frontend executables | Primary user-facing tools |
| `bin/{debug,release}/` | Debug/release libraries | Tool implementation libraries |
| `drmf/` | Framework libraries | Reusable DRMF components |
| `dynamorio/` | DynamoRIO binaries | Core instrumentation platform |
| `docs/` | Generated documentation | HTML API documentation |
| `logs/` | Runtime logs | Default log output directory |

The build system configures output directories based on architecture and build type:

```cmake
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/${BUILD_LIB}")
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_LIBRARY_OUTPUT_DIRECTORY}")
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/${BUILD_BIN}")
```

Sources: [CMakeLists.txt:697-726](), [CMakeLists.txt:672-710]()

## Compiler Configuration

The build system applies comprehensive compiler configuration to ensure optimal performance and compatibility across platforms.

### Cross-Platform Compiler Settings

```mermaid
graph TD
    subgraph "Unix Compiler Configuration"
        UNIX_FLAGS["Base Flags<br/>-Wall -Werror<br/>-Wno-strict-aliasing"]
        GCC_SPECIFIC["GCC-Specific<br/>-Wno-format-truncation<br/>-Wno-string-compare"]
        VISIBILITY["Symbol Visibility<br/>-fvisibility=internal/hidden"]
        CXX_STD["C++ Standard<br/>-std=c++11"]
    end
    
    subgraph "Windows Compiler Configuration"
        MSVC_FLAGS["Base Flags<br/>/W2 /WX /GS-<br/>/MP (parallel build)"]
        RUNTIME_CHECKS["Runtime Check Removal<br/>/GZ removal<br/>/EHsc exception handling"]
        OPTIMIZATION["Optimization<br/>/Ob2 (full inlining)<br/>/Oy- (frame pointers)"]
        FS_FLAG["File System<br/>/FS (VS2013+)"]
    end
    
    subgraph "Architecture-Specific"
        ARM_FLAGS["ARM Flags<br/>-mthumb -march=armv7-a<br/>-mfloat-abi=softfp"]
        X86_FLAGS["x86 Flags<br/>Standard x86/x64 settings"]
        MACOS_FLAGS["macOS Flags<br/>-mmacosx-version-min=10.9<br/>-gdwarf-4"]
    end
    
    UNIX_FLAGS --> GCC_SPECIFIC
    GCC_SPECIFIC --> VISIBILITY
    VISIBILITY --> CXX_STD
    
    MSVC_FLAGS --> RUNTIME_CHECKS
    RUNTIME_CHECKS --> OPTIMIZATION
    OPTIMIZATION --> FS_FLAG
    
    CXX_STD --> ARM_FLAGS
    FS_FLAG --> ARM_FLAGS
    ARM_FLAGS --> X86_FLAGS
    X86_FLAGS --> MACOS_FLAGS
```

**Compiler Optimization Strategy**

The build system applies different optimization strategies based on build type:
- **Debug builds**: Enable statistics and debugging features with `-DDEBUG -DSTATISTICS`
- **Release builds**: Use `RelWithDebInfo` to maintain debug symbols while optimizing performance
- **Platform-specific**: Apply platform-appropriate optimization flags and security features

Sources: [CMakeLists.txt:273-283](), [CMakeLists.txt:302-359](), [CMakeLists.txt:359-418]()

---

