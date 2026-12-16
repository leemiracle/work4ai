<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 5 Build System and Development · fetched 2026-11-12 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/osx/Info.plist

</details>



This document describes the build infrastructure, dependency management, continuous integration, and packaging systems for TreeSheets. The build system uses CMake as the configuration layer, FetchContent for dependency management, GitHub Actions for CI/CD automation, and CPack for multi-platform package generation.

For information about external dependencies themselves (wxWidgets and Lobster), see [Dependencies](#5.2). For platform-specific compilation details, see [Cross-Platform Considerations](#5.5).

## Overview

TreeSheets uses a modern CMake-based build system (minimum version 3.25) that handles:

- **Configuration**: Project settings, compiler flags, and build options via [CMakeLists.txt:1-243]()
- **Dependency Management**: Automatic fetching of wxWidgets 3.3.3 and Lobster v2026.4 via `FetchContent` [CMakeLists.txt:67-86]()
- **Compilation**: Multi-platform support for Windows (x64, ARM64), macOS (Universal Binary), and Linux (x64, ARM64) [.github/workflows/build.yml:12-169]()
- **Packaging**: Platform-specific installers (.deb, .exe, .dmg, .zip) via CPack [CMakeLists.txt:245-281]()
- **CI/CD**: Automated builds and releases through GitHub Actions [.github/workflows/build.yml:1-169]()

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt"]
        Version["TREESHEETS_VERSION<br/>timestamp or github.run_number"]
        Options["Build Options<br/>ENABLE_LOBSTER<br/>ENABLE_CLANG_TIDY<br/>ENABLE_IPO"]
    end
    
    subgraph "Dependency Fetching"
        FetchContent["FetchContent Module"]
        wxDeclare["FetchContent_Declare(wxwidgets)"]
        lobDeclare["FetchContent_Declare(lobster)"]
        wxMake["FetchContent_MakeAvailable(wxwidgets)"]
        lobMake["FetchContent_MakeAvailable(lobster)"]
    end
    
    subgraph "Library Targets"
        lobsterLib["lobster STATIC<br/>VM + compiler + builtins"]
        lobsterImpl["lobster-impl STATIC<br/>TreeSheets script bindings"]
        wxLibs["wx::aui wx::adv<br/>wx::core wx::xml wx::net"]
    end
    
    subgraph "Executable Target"
        TreeSheets["TreeSheets executable"]
        MainCpp["src/main.cpp"]
        StdAfx["target_precompile_headers<br/>src/stdafx.h"]
        Resources["Platform Resources<br/>treesheets.rc<br/>App.icns<br/>Info.plist"]
    end
    
    subgraph "Installation"
        BinDir["TREESHEETS_BINDIR"]
        DocDir["TREESHEETS_DOCDIR"]
        DataDir["TREESHEETS_PKGDATADIR"]
        LocaleDir["Translation Files"]
    end
    
    subgraph "Packaging"
        CPack["CPack Module"]
        DEB["CPACK_GENERATOR=DEB"]
        NSIS["CPACK_GENERATOR=NSIS"]
        ZIP["CPACK_GENERATOR=ZIP"]
        DMG["CPACK_GENERATOR=DragNDrop"]
    end
    
    CMakeLists --> Version
    CMakeLists --> Options
    CMakeLists --> FetchContent
    
    FetchContent --> wxDeclare
    FetchContent --> lobDeclare
    wxDeclare --> wxMake
    lobDeclare --> lobMake
    
    wxMake --> wxLibs
    lobMake --> lobsterLib
    lobsterLib --> lobsterImpl
    
    CMakeLists --> TreeSheets
    MainCpp --> TreeSheets
    TreeSheets --> StdAfx
    Resources --> TreeSheets
    
    wxLibs --> TreeSheets
    lobsterImpl --> TreeSheets
    
    TreeSheets --> BinDir
    TreeSheets --> DocDir
    TreeSheets --> DataDir
    TreeSheets --> LocaleDir
    
    BinDir --> CPack
    DEB --> CPack
    NSIS --> CPack
    ZIP --> CPack
    DMG --> CPack
```

**Sources**: [CMakeLists.txt:1-243](), [.github/workflows/build.yml:1-169]()

## Project Configuration

The root [CMakeLists.txt:1-243]() defines the project structure and all build rules. Key configuration elements:

### Version Management

```cmake
if("${TREESHEETS_VERSION}" STREQUAL "")
    string(TIMESTAMP TREESHEETS_VERSION "%y%m%d.%H%M" UTC)
endif()
```

The version defaults to a UTC timestamp [CMakeLists.txt:7-12]() but is overridden by CI/CD with `github.run_number` for release builds [.github/workflows/build.yml:47](). This version is:
- Embedded as `PACKAGE_VERSION` macro at [CMakeLists.txt:129]()
- Used in macOS bundle properties at [CMakeLists.txt:162]()
- Passed to the project definition at [CMakeLists.txt:17]()

**Sources**: [CMakeLists.txt:5-17](), [CMakeLists.txt:129](), [.github/workflows/build.yml:47]()

### Compiler Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `CMAKE_CXX_STANDARD` | 20 | Modern C++ features [CMakeLists.txt:21]() |
| `CMAKE_EXPORT_COMPILE_COMMANDS` | ON | IDE/tooling support [CMakeLists.txt:22]() |
| `CMAKE_INTERPROCEDURAL_OPTIMIZATION` | TRUE | Enable IPO/LTO [CMakeLists.txt:29]() |
| `CMAKE_MSVC_RUNTIME_LIBRARY` | MultiThreaded | Static runtime on Windows [CMakeLists.txt:41]() |
| GCC flags | `-Wno-array-bounds ...` | Suppress false positives [CMakeLists.txt:47-50]() |

**Sources**: [CMakeLists.txt:21-50]()

### Build Options

User-configurable options control build behavior:

```cmake
option(ENABLE_LOBSTER "Enable Lobster scripting" ON)
option(ENABLE_IPO "Enable interprocedural/link time optimization" ON)
option(ENABLE_CLANG_TIDY "Run clang-tidy linter" OFF)
option(ENABLE_ASAN "Enable AddressSanitizer" OFF)
```

When `ENABLE_LOBSTER` is OFF:
- The `lobster` and `lobster-impl` targets are skipped at [CMakeLists.txt:91-121]()
- `ENABLE_LOBSTER=1` macro is not defined at [CMakeLists.txt:141-143]()
- Used for Windows ARM64 builds due to tinycc limitations at [.github/workflows/build.yml:83]()

**Sources**: [CMakeLists.txt:23-35](), [CMakeLists.txt:91-121](), [.github/workflows/build.yml:83]()

## Dependency Management

TreeSheets uses CMake's `FetchContent` module to automatically download dependencies:

### Dependency Configuration

```mermaid
graph LR
    subgraph "FetchContent_Declare"
        wxDeclare["wxwidgets<br/>github.com/wxWidgets/wxWidgets<br/>v3.3.3"]
        lobDeclare["lobster<br/>github.com/aardappel/lobster<br/>v2026.4"]
    end
    
    subgraph "FetchContent_MakeAvailable"
        wxFetch["Download wxWidgets"]
        lobFetch["Download Lobster"]
    end
    
    subgraph "Build Configuration"
        wxOptions["wxBUILD_SHARED=OFF<br/>wxUSE_WEBVIEW=FALSE<br/>wxUSE_MEDIACTRL=FALSE"]
        lobOptions["LOBSTER_ENGINE=0"]
    end
    
    subgraph "Library Targets Created"
        wxTargets["wx::aui<br/>wx::adv<br/>wx::core<br/>wx::xml<br/>wx::net"]
        lobTarget["lobster STATIC"]
        lobImplTarget["lobster-impl STATIC"]
    end
    
    wxDeclare --> wxFetch
    lobDeclare --> lobFetch
    
    wxFetch --> wxOptions
    lobFetch --> lobOptions
    
    wxOptions --> wxTargets
    lobOptions --> lobTarget
    lobTarget --> lobImplTarget
    
    wxTargets --> TreeSheetsLink["target_link_libraries(TreeSheets)"]
    lobImplTarget --> TreeSheetsLink
```

**Sources**: [CMakeLists.txt:67-86](), [CMakeLists.txt:180-183]()

### wxWidgets Configuration

The wxWidgets dependency is declared with a specific version and hash:

```cmake
FetchContent_Declare(
    wxwidgets
    URL https://github.com/wxWidgets/wxWidgets/releases/download/v3.3.3/wxWidgets-3.3.3.tar.bz2
    URL_HASH SHA256=81b09d6dd9f1ed9301f8c55a968a488d0491f264dc2bab19a7e407ac67009482
    FIND_PACKAGE_ARGS 3.3.3 NAMES wxWidgets
)
```

Unused wxWidgets modules are disabled to reduce build time and binary size at [CMakeLists.txt:54-65](). The build links against five components at [CMakeLists.txt:183]():
- `wx::aui` - Advanced User Interface (tab notebook)
- `wx::adv` - Advanced controls
- `wx::core` - Core GUI framework
- `wx::xml` - XML parsing
- `wx::net` - Network functionality

**Sources**: [CMakeLists.txt:71-77](), [CMakeLists.txt:183]()

### Lobster Integration

When `ENABLE_LOBSTER` is ON, the Lobster scripting engine is fetched (v2026.4) and compiled as a static library:

1. **lobster**: Core VM and compiler at [CMakeLists.txt:92-116]()
   - FlatBuffers parser (`idl_parser.cpp`, `util.cpp`) [CMakeLists.txt:93-95]()
   - Lobster VM (`vm.cpp`, `vmdata.cpp`) [CMakeLists.txt:101-102]()
   - TinyCC binding (`tccbind.cpp`, `libtcc.c`) [CMakeLists.txt:103-104]()
   - Windows-only: StackWalker for debugging at [CMakeLists.txt:105-109]()

2. **lobster-impl**: TreeSheets script bindings at [CMakeLists.txt:119-120]()
   - Contains `src/lobster_impl.cpp` implementation
   - Links against `lobster` to access the VM

**Sources**: [CMakeLists.txt:79-86](), [CMakeLists.txt:91-121]()

## Target Configuration

### TreeSheets Executable

```cmake
add_executable(TreeSheets src/main.cpp src/stdafx.cpp)
target_compile_definitions(TreeSheets PRIVATE "PACKAGE_VERSION=\"${TREESHEETS_VERSION}\"")
target_precompile_headers(TreeSheets PUBLIC src/stdafx.h)
```

**Compile Definitions**:
- `PACKAGE_VERSION` - Project version string [CMakeLists.txt:129]()
- `ENABLE_LOBSTER=1` - Conditional compilation [CMakeLists.txt:142]()
- `TREESHEETS_PKGDATADIR`, `TREESHEETS_DOCDIR` - Linux-specific paths [CMakeLists.txt:199-200]()

**Sources**: [CMakeLists.txt:125-143](), [CMakeLists.txt:199-200]()

### Platform Resources

- **macOS**: Bundle properties and `Info.plist` template [CMakeLists.txt:158-167](), [platform/osx/Info.plist:1-63]()
- **Windows**: Resource file `platform/win/treesheets.rc` [CMakeLists.txt:169-170]()

**Sources**: [CMakeLists.txt:158-175](), [platform/osx/Info.plist:1-63]()

## CI/CD Pipeline

The GitHub Actions workflow at [.github/workflows/build.yml:1-169]() implements a matrix build strategy:

### Build Matrix

| Job | OS | Architecture | Key Flags |
|-----|----|--------------|-----------|
| `build-linux` | `ubuntu-latest` | x64 | `-DwxBUILD_SHARED=OFF` |
| `build-linux` | `ubuntu-24.04-arm` | arm64 | Native ARM build |
| `build-windows` | `windows-latest` | x64 | `-A x64` |
| `build-windows` | `windows-11-vs2026-arm` | arm64 | `-A ARM64 -DENABLE_LOBSTER=OFF` |
| `build-mac` | `macos-latest` | Universal | `arm64;x86_64` |

**Sources**: [.github/workflows/build.yml:12-169]()

### Workflow Steps

1. **Environment Setup**: Install dependencies like `libgtk-3-dev` and OpenGL on Linux [.github/workflows/build.yml:32-37]()
2. **Caching**: Uses `actions/cache@v5` for `_build/_deps` (Linux/Mac) or `_build` (Windows) to speed up subsequent builds [.github/workflows/build.yml:26-31](), [.github/workflows/build.yml:88-93]()
3. **Build & Package**: Executes `cmake --build _build --target package` to create installers [.github/workflows/build.yml:49](), [.github/workflows/build.yml:106]()
4. **Release**: Automatically creates a GitHub Release on pushes to master [.github/workflows/build.yml:54-62]()

**Sources**: [.github/workflows/build.yml:24-70]()

## Packaging and Installation

### CPack Generators

CPack generates platform-specific installers [CMakeLists.txt:245-281] (not shown in snippet but referenced in workflow):
- **Linux**: `DEB` packages [.github/workflows/build.yml:62]()
- **Windows**: `NSIS` for installers and `ZIP` for portable versions [.github/workflows/build.yml:115]()
- **macOS**: `DragNDrop` (DMG) disk images [.github/workflows/build.yml:160]()

### Installation Paths

The installation layout varies by platform to follow conventions:

| Platform | Binary | Resources/Data |
|----------|--------|----------------|
| **Linux (FHS)** | `/usr/bin` | `/usr/share/treesheets` |
| **macOS Bundle** | `TreeSheets.app/Contents/MacOS` | `TreeSheets.app/Contents/Resources` |
| **Windows/Portable**| `.` | `.` |

**Sources**: [CMakeLists.txt:189-202](), [.github/workflows/build.yml:41-42]()

## Development Workflow

### Local Build Commands

1. **Clone**: `git clone https://github.com/aardappel/treesheets` [README.md:63]()
2. **Configure**: `cmake -S . -B _build -DCMAKE_BUILD_TYPE=Release` [README.md:76]()
3. **Build**: `cmake --build _build -j` [README.md:79]()
4. **Install**: `cmake --install _build` [README.md:80]()
5. **Package**: `cmake --build _build --target package -j` [README.md:77]()

### Contributing

Contributors are encouraged to follow the "non-redundant" style of the codebase [README.md:84-90](). Pull requests are validated by the CI pipeline across all supported platforms.

**Sources**: [README.md:55-98]()

---

