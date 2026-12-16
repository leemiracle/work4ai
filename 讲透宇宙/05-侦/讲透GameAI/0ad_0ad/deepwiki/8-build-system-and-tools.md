<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 8 Build System and Tools · fetched 2026-11-12 -->

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/_test.minimal/fonts/console.fnt
- binaries/data/mods/_test.minimal/fonts/console.tga
- build/bin/perl58.dll
- build/coverage/gen.sh
- build/premake/cxxtest/README.md
- build/premake/cxxtest/cxxtest.lua
- build/premake/extern_libs5.lua
- build/premake/pkgconfig/README.md
- build/premake/pkgconfig/pkgconfig.lua
- build/premake/premake5.lua
- build/workspaces/clean-workspaces.sh
- build/workspaces/update-workspaces.bat
- build/workspaces/update-workspaces.sh
- libraries/osx/build-osx-libs.sh
- source/collada/Decompose.h
- source/collada/precompiled.cpp
- source/graphics/tests/test_TextureConverter.h
- source/lib/file/disabled_tests/test_path.h
- source/lib/file/vfs/tests/test_vfs_tree.h
- source/pch/test/precompiled.cpp
- source/tools/entdocs/build.sh

</details>



## Purpose and Scope

This document describes the build system architecture and related tools used in 0 A.D. The build system is responsible for managing dependencies, generating platform-specific project files, and facilitating the compilation process across Windows, macOS, and Linux/BSD platforms. It covers dependency management, workspace generation, platform-specific build processes, and the testing infrastructure.

For information about the game engine architecture itself, see [Engine Core](#2).

## Build System Overview

The 0 A.D. build system is built around Premake 5, a meta-build tool that generates platform-specific project files from Lua-based configuration scripts. The primary components include dependency management scripts, Premake configuration files, platform-specific build processes, and testing support.

### Build System Flow

```mermaid
flowchart TD
    A["Dependency Management"] --> B["Workspace Generation"]
    B --> C["Compilation"]
    C --> D["Testing"]
    
    subgraph "Dependency Scripts"
        A1["build-osx-libs.sh (macOS)"]
        A2["extern_libs5.lua"]
    end
    
    subgraph "Workspace Generation"
        B1["premake5.lua"]
        B2["update-workspaces.sh/.bat"]
    end
    
    subgraph "Platform Build Tools"
        C1["make (Linux/BSD/macOS)"]
        C2["Visual Studio (Windows)"]
        C3["Xcode (macOS)"]
    end
    
    subgraph "Test Framework"
        D1["CxxTest"]
    end
    
    A1 --> A
    A2 --> A
    
    B1 --> B
    B2 --> B
    
    C1 --> C
    C2 --> C
    C3 --> C
    
    D1 --> D
```

Sources:
- [build/workspaces/update-workspaces.sh]()
- [build/premake/premake5.lua]()
- [libraries/osx/build-osx-libs.sh]()

## Dependency Management

The 0 A.D. build system manages two types of dependencies: bundled (included in the source tree) and external (provided by the system or built separately).

### Bundled Dependencies

Three key libraries are bundled with the 0 A.D. source code:

| Library | Purpose |
|---------|---------|
| SpiderMonkey | JavaScript engine used for game scripting |
| NVTT | NVIDIA Texture Tools for texture compression |
| FCollada | Library for handling Collada 3D files |

These bundled libraries are built automatically during the workspace update process, as seen in the `update-workspaces.sh` script [build/workspaces/update-workspaces.sh:93-102]().

### External Dependencies

Platform-specific approaches handle external dependencies:

#### macOS Dependencies

On macOS, the `build-osx-libs.sh` script downloads and builds all required dependencies. The script defines library versions [libraries/osx/build-osx-libs.sh:22-51]() and handles downloading, configuring, and building each library.

Key libraries managed by this script include:

| Library | Version | Purpose |
|---------|---------|---------|
| zlib | 1.2.11 | Compression library |
| curl | 7.71.0 | HTTP client library |
| SDL2 | 2.0.18 | Cross-platform media layer |
| boost | 1.76.0 | C++ utility libraries |
| wxWidgets | 3.1.4 | GUI framework (for Atlas editor) |
| freetype | 2.10.4 | Font rendering library |
| enet | 1.3.17 | Network communication library |
| miniupnpc | 2.2.2 | UPnP client library |
| fmt | 7.1.3 | String formatting library |

#### Windows Dependencies

On Windows, pre-built binaries are stored in the `libraries/win32/` directory and referenced during the build process.

#### Linux/BSD Dependencies

On Linux and BSD systems, dependencies are typically installed via system package managers and detected using pkg-config.

### External Library Configuration

The `extern_libs5.lua` script defines how external libraries are integrated into the build system with a consistent structure:

```mermaid
flowchart TD
    A["extern_libs5.lua"] --> B["Library Definition Structure"]
    
    B --> C["compile_settings()"]
    C --> C1["Include Paths"]
    C --> C2["Preprocessor Defines"]
    
    B --> D["link_settings()"]
    D --> D1["Library Paths"]
    D --> D2["Library Names"]
    D --> D3["Link Flags"]
    
    B --> E["Platform Detection"]
    E --> E1["Windows-specific code"]
    E --> E2["macOS-specific code"]
    E --> E3["Linux/BSD-specific code"]
    
    A --> F["Helper Functions"]
    F --> F1["add_default_include_paths()"]
    F --> F2["add_default_lib_paths()"]
    F --> F3["add_default_links()"]
    F --> F4["pkgconfig.add_includes()"]
    F --> F5["pkgconfig.add_links()"]
```

Sources:
- [build/premake/extern_libs5.lua:20-56]()
- [build/premake/extern_libs5.lua:147-205]()
- [build/premake/extern_libs5.lua:207-718]()

## Workspace Generation

Premake 5 is used to generate platform-specific workspaces from a common configuration.

### Premake Configuration Structure

The Premake configuration is structured hierarchically with a main configuration file and supporting modules:

```mermaid
flowchart TD
    A["premake5.lua"] --> B["extern_libs5.lua"]
    A --> C["Project Configuration Functions"]
    A --> D["Engine Static Libraries"]
    
    C --> C1["project_create()"]
    C --> C2["project_set_target()"]
    C --> C3["project_set_build_flags()"]
    C --> C4["project_add_contents()"]
    C --> C5["project_add_extern_libs()"]
    
    B --> E["Library Definitions"]
    E --> E1["boost"]
    E --> E2["sdl"]
    E --> E3["zlib"]
    E --> E4["spidermonkey"]
    E --> E5["etc."]
    
    D --> D1["network"]
    D --> D2["simulation2"]
    D --> D3["scriptinterface"]
    D --> D4["engine"]
    D --> D5["graphics"]
    D --> D6["gui"]
    D --> D7["lib"]
```

Sources:
- [build/premake/premake5.lua:127-135]()
- [build/premake/premake5.lua:149-166]()
- [build/premake/premake5.lua:408-527]()
- [build/premake/premake5.lua:542-607]()

### Premake Options

The Premake configuration supports numerous command-line options to customize the build process:

| Option | Description |
|--------|-------------|
| `--atlas` | Include Atlas scenario editor projects |
| `--coverage` | Enable code coverage data collection |
| `--without-lobby` | Disable the use of gloox and the multiplayer lobby |
| `--without-nvtt` | Disable use of NVTT |
| `--without-pch` | Disable generation and usage of precompiled headers |
| `--without-tests` | Disable generation of test projects |
| `--bindir` | Directory for executables |
| `--datadir` | Directory for data files |
| `--libdir` | Directory for libraries |

Sources:
- [build/premake/premake5.lua:1-36]()
- [build/workspaces/update-workspaces.sh:47-56]()

### Engine Components Organization

The engine is split into multiple static libraries to improve build times, reduce dependencies, and support different configurations:

```mermaid
flowchart TD
    A["Main Executable"] --> B["Static Libraries"]
    
    B --> B1["network (networking)"]
    B --> B2["rlinterface (reinforcement learning)"]
    B --> B3["simulation2 (game simulation)"]
    B --> B4["scriptinterface (JavaScript bridge)"]
    B --> B5["engine (core systems)"]
    B --> B6["graphics (rendering)"]
    B --> B7["gui (user interface)"]
    B --> B8["lib (utility functions)"]
    
    B5 --> C1["ps (game systems)"]
    B5 --> C2["soundmanager"]
    B5 --> C3["maths"]
    B5 --> C4["i18n (internationalization)"]
    
    B6 --> D1["graphics"]
    B6 --> D2["renderer"]
    B6 --> D3["renderer/backend"]
    
    B8 --> E1["file"]
    B8 --> E2["adts"]
    B8 --> E3["sysdep"]
```

Sources:
- [build/premake/premake5.lua:618-903]()

### Updating Workspaces

Workspace files are generated using platform-specific scripts:

- **Linux/macOS/BSD**: `update-workspaces.sh`
- **Windows**: `update-workspaces.bat`

The update process includes:

1. Building bundled external libraries if needed [build/workspaces/update-workspaces.sh:88-103]()
2. Building or using system Premake [build/workspaces/update-workspaces.sh:107-115]() 
3. Running Premake to generate workspace files [build/workspaces/update-workspaces.sh:123-128]()
4. Platform-specific configurations (e.g., macOS Xcode project generation) [build/workspaces/update-workspaces.sh:126-128]()

Sources:
- [build/workspaces/update-workspaces.sh]()
- [build/workspaces/update-workspaces.bat]()

## Platform-specific Build Processes

The build system supports multiple platforms with platform-specific configurations and processes.

### Platform Detection

The build system automatically detects the target platform and compiler:

```mermaid
flowchart TD
    A["Platform Detection (build/premake/premake5.lua)"] --> B["Compiler Selection"]
    A --> C["Architecture Detection"]
    
    B --> B1["Windows: MSVC"]
    B --> B2["macOS: Clang"]
    B --> B3["Linux: GCC/Clang"]
    B --> B4["BSD: Clang/GCC"]
    
    C --> C1["x86"]
    C --> C2["amd64"]
    C --> C3["arm"]
    C --> C4["aarch64"]
    C --> C5["ppc64"]
    C --> C6["e2k"]
    
    A --> D["Output Format"]
    D --> D1["Windows: Visual Studio"]
    D --> D2["macOS: Xcode/Makefiles"]
    D --> D3["Linux/BSD: Makefiles"]
```

Sources:
- [build/premake/premake5.lua:41-111]()

### Build Configuration

Common build flags are applied across all platforms, with platform-specific adjustments:

| Configuration | Settings |
|---------------|----------|
| **Debug** | `DEBUG` define, symbols, minimal optimization |
| **Release** | `NDEBUG` and `CONFIG_FINAL=1` defines, speed optimization |
| **All** | C++17 standard, visibility control on Unix |
| **Windows** | `/std:c++17`, SSE2 support, MultiProcessorCompile |
| **macOS** | `-mmacosx-version-min`, architecture-specific flags |
| **Linux/BSD** | `-fPIC`, warning flags, security features |

Sources:
- [build/premake/premake5.lua:169-406]()
- [libraries/osx/build-osx-libs.sh:62-118]()

## Testing Infrastructure

The 0 A.D. build system includes support for automated testing using the CxxTest framework.

### CxxTest Integration

CxxTest is integrated via a custom Premake module in `build/premake/cxxtest/cxxtest.lua` that:

1. Generates the test root file that serves as the entry point
2. Processes test header files to generate test source files
3. Integrates tests into the build process

```mermaid
flowchart TD
    A["Test System"] --> B["CxxTest Integration"]
    
    B --> C["cxxtest.lua Module"]
    C --> C1["setpath() - Configure executable path"]
    C --> C2["init() - Configure CxxTest"]
    C --> C3["configure_project() - Set up test project"]
    
    B --> D["Test Project Setup"]
    D --> D1["Add test headers"]
    D --> D2["Generate test_root.cpp"]
    D --> D3["Generate .cpp files from test headers"]
    
    B --> E["Test Execution"]
    E --> E1["Build test executable"]
    E --> E2["Run tests"]
    
    B --> F["Code Coverage"]
    F --> F1["coverage/gen.sh"]
    F --> F2["lcov integration"]
```

Sources:
- [build/premake/cxxtest/cxxtest.lua]()
- [build/coverage/gen.sh]()
- [source/graphics/tests/test_TextureConverter.h]()

## Additional Build Tools

The build system includes several utility tools to support development:

### Clean Workspaces

The `clean-workspaces.sh` script removes generated files and build artifacts:

```bash
# Clean bundled third-party dependencies
(cd ../../libraries/source/fcollada/src && rm -rf ./output)
(cd ../../libraries/source/fcollada && rm -f .already-built)
(cd ../../libraries/source/nvtt/src && rm -rf ./build)
# ... and more
```

This script helps ensure clean rebuilds when configuration changes occur.

Sources:
- [build/workspaces/clean-workspaces.sh:30-83]()

### Code Coverage Generation

The `coverage/gen.sh` script integrates with lcov to generate code coverage reports:

```bash
# Run tests with coverage instrumentation
(cd ../../binaries/system/; ./test_dbg)

# Generate coverage report
lcov -r app.info '/usr/*' -o app.info
lcov -r app.info '*/libraries/*' -o app.info
lcov -r app.info '*/third_party/*' -o app.info

# Generate HTML output
rm -rf output
mkdir output
(cd output; genhtml ../app.info)
```

Sources:
- [build/coverage/gen.sh]()

## Conclusion

The 0 A.D. build system provides a flexible, cross-platform approach to building the game. By using Premake as a meta-build system, it generates platform-appropriate project files while maintaining a consistent configuration across platforms. The modular architecture, with separate static libraries for different components, allows for efficient builds and good separation of concerns.

When working with the build system, the typical workflow is:
1. Update dependencies if needed (platform-specific)
2. Run the appropriate update-workspaces script for your platform
3. Build using the generated project files (Visual Studio, Xcode, or Makefiles)
4. Run tests to verify functionality

---

