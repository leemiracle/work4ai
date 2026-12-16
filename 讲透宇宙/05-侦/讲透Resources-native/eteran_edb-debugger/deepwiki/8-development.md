<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 8 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document provides comprehensive information for developers wanting to build, extend, or contribute to the edb debugger project. It covers the build system architecture, plugin development framework, and contribution workflow.

For information about the core architecture and plugin interfaces, see [Core Architecture](#3). For specific plugin implementation details, see [Plugin Reference](#7).

## Build System Architecture

The edb project uses CMake as its primary build system, providing cross-platform support for Linux, Windows, FreeBSD, OpenBSD, and macOS. The build system is modular, supporting multiple architectures and platform-specific implementations.

### CMake Structure and Dependencies

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>Root Configuration"] --> MAIN_APP["src/CMakeLists.txt<br/>Main Application Build"]
    ROOT --> PLUGINS["plugins/CMakeLists.txt<br/>Plugin System Build"]
    ROOT --> LIBS["lib/CMakeLists.txt<br/>External Libraries"]
    
    ROOT --> DEPS_CHECK["Dependency Detection<br/>Qt5, Capstone, Graphviz"]
    ROOT --> PLATFORM_CONFIG["Platform Configuration<br/>TARGET_PLATFORM_*"]
    ROOT --> ARCH_CONFIG["Architecture Configuration<br/>TARGET_ARCH_*"]
    
    MAIN_APP --> QT_DEPS["Qt5 Dependencies<br/>Widgets, Xml, XmlPatterns, Svg"]
    MAIN_APP --> CAPSTONE_LIB["Capstone Integration<br/>CAPSTONE_LIBRARIES"]
    MAIN_APP --> QHEXVIEW["QHexView Submodule<br/>src/qhexview"]
    
    PLUGINS --> DEBUGGER_CORE["DebuggerCore Plugin<br/>plugins/DebuggerCore"]
    PLUGINS --> UI_PLUGINS["UI Plugins<br/>ODbgRegisterView, Analyzer"]
    PLUGINS --> UTIL_PLUGINS["Utility Plugins<br/>References, SymbolViewer"]
    
    DEBUGGER_CORE --> PLATFORM_IMPL["Platform Implementations<br/>unix/linux, win32, unix/freebsd"]
    DEBUGGER_CORE --> ARCH_IMPL["Architecture Implementations<br/>arch/x86-generic, arch/arm-generic"]
```

**Sources:** [CMakeLists.txt:1-110](), [src/CMakeLists.txt:1-316](), [plugins/CMakeLists.txt:1-33](), [plugins/DebuggerCore/CMakeLists.txt:1-176]()

### Build Configuration and Targets

The root `CMakeLists.txt` establishes the build environment with version detection, dependency checking, and platform-specific configuration. Key configuration variables include:

| Variable | Purpose | Source |
|----------|---------|---------|
| `TARGET_PLATFORM_*` | Platform detection (Linux, Windows, FreeBSD) | [CMakeLists.txt:63-70]() |
| `TARGET_ARCH_*` | Architecture detection (x86, x64, ARM32, ARM64) | [CMakeLists.txt:72-92]() |
| `DEFAULT_PLUGIN_DIR` | Plugin installation directory | [src/CMakeLists.txt:278-281]() |
| `CMAKE_INSTALL_PREFIX` | Installation prefix for system-wide install | [CMakeLists.txt:12]() |

**Sources:** [CMakeLists.txt:1-110](), [src/CMakeLists.txt:278-284]()

### Dependency Management

```mermaid
graph LR
    subgraph "Required Dependencies"
        QT5["Qt5 Framework<br/>find_package(Qt5 5.0.0)"]
        CAPSTONE["Capstone Engine<br/>find_package(Capstone)"]
        CMAKE_MIN["CMake 3.15+<br/>cmake_minimum_required"]
    end
    
    subgraph "Optional Dependencies"
        GRAPHVIZ["Graphviz<br/>pkg_check_modules(GRAPHVIZ)"]
        DOUBLE_CONV["Double Conversion<br/>check_include_file_cxx"]
        GDTOA["GDTOA Library<br/>pkg_check_modules(GDTOA)"]
    end
    
    subgraph "Git Submodules"
        QHEXVIEW_SUB["qhexview<br/>src/qhexview/.git"]
        GDTOA_SUB["gdtoa-desktop<br/>lib/gdtoa-desktop/.git"]
    end
    
    QT5 --> BUILD_PROCESS["Build Process"]
    CAPSTONE --> BUILD_PROCESS
    CMAKE_MIN --> BUILD_PROCESS
    
    GRAPHVIZ -.-> GRAPH_FEATURE["Graph Visualization<br/>ENABLE_GRAPH"]
    DOUBLE_CONV -.-> FLOAT_PRECISION["Enhanced Float Display<br/>HAVE_DOUBLE_CONVERSION"]
    
    QHEXVIEW_SUB --> QHEXVIEW_LIB["QHexView Library"]
    GDTOA_SUB --> GDTOA_LIB["GDTOA Library"]
```

**Sources:** [CMakeLists.txt:32-57](), [CMakeLists.txt:6-8](), [src/CMakeLists.txt:8-9]()

## Plugin Development Framework

The plugin system uses a standardized CMake configuration pattern that enables modular development and platform-specific implementations.

### Plugin Build Pattern

```mermaid
graph TB
    PLUGIN_CMAKE["Plugin CMakeLists.txt<br/>set(PLUGIN_NAME)"] --> PLUGIN_SOURCES["Plugin Sources<br/>set(PluginSources)"]
    PLUGIN_CMAKE --> PLATFORM_DETECTION["Platform Detection<br/>TARGET_PLATFORM_*"]
    PLUGIN_CMAKE --> ARCH_DETECTION["Architecture Detection<br/>TARGET_ARCH_*"]
    
    PLUGIN_SOURCES --> COMMON_SOURCES["Common Sources<br/>Base classes, interfaces"]
    PLATFORM_DETECTION --> PLATFORM_SOURCES["Platform Sources<br/>unix/linux, win32, unix/freebsd"]
    ARCH_DETECTION --> ARCH_SOURCES["Architecture Sources<br/>arch/x86-generic, arch/arm-generic"]
    
    COMMON_SOURCES --> LIBRARY_TARGET["add_library(PLUGIN_NAME SHARED)"]
    PLATFORM_SOURCES --> LIBRARY_TARGET
    ARCH_SOURCES --> LIBRARY_TARGET
    
    LIBRARY_TARGET --> INCLUDE_DIRS["target_include_directories"]
    LIBRARY_TARGET --> LINK_LIBS["target_link_libraries<br/>Qt5::Widgets edb"]
    LIBRARY_TARGET --> INSTALL_TARGET["install(TARGETS)<br/>CMAKE_INSTALL_LIBDIR/edb"]
    
    INCLUDE_DIRS --> PLUGIN_INCLUDES["PLUGIN_INCLUDES<br/>Platform/Arch specific paths"]
```

**Sources:** [plugins/DebuggerCore/CMakeLists.txt:8-176](), [plugins/ODbgRegisterView/CMakeLists.txt:8-101]()

### Platform-Specific Plugin Configuration

The DebuggerCore plugin demonstrates the platform-specific build pattern used throughout the plugin system:

```cmake
if(TARGET_PLATFORM_LINUX)
    set(PLUGIN_INCLUDES
        ${PLUGIN_INCLUDES}
        unix/linux
        unix
    )
    set(DebuggerCore_SRCS
        ${DebuggerCore_SRCS}
        unix/linux/DebuggerCore.cpp
        unix/linux/PlatformProcess.cpp
        # ... additional Linux-specific sources
    )
elseif(TARGET_PLATFORM_WINDOWS)
    # Windows-specific configuration
elseif(TARGET_PLATFORM_FREEBSD)
    # FreeBSD-specific configuration
endif()
```

**Sources:** [plugins/DebuggerCore/CMakeLists.txt:17-95]()

## CI/CD Pipeline and Testing

The project maintains continuous integration across multiple platforms using Travis CI for Linux builds and AppVeyor for Windows builds.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Source Control"
        GIT_REPO["GitHub Repository<br/>eteran/edb-debugger"]
        SUBMODULES["Git Submodules<br/>qhexview, gdtoa-desktop"]
    end
    
    subgraph "Linux CI - Travis"
        TRAVIS_CONFIG[".travis.yml<br/>Ubuntu Bionic"]
        TRAVIS_DEPS["Package Dependencies<br/>libcapstone-dev, qt5-default"]
        TRAVIS_BUILD["Build Process<br/>mkdir build && cmake .. && make"]
    end
    
    subgraph "Windows CI - AppVeyor"
        APPVEYOR_CONFIG["appveyor.yml<br/>Visual Studio 2017"]
        CAPSTONE_DOWNLOAD["Capstone Download<br/>capstone-3.0.5-rc2-win64"]
        WIN_BUILD["MSBuild Process<br/>edb.sln"]
    end
    
    subgraph "Package Generation"
        DEB_SCRIPT["create-deb-qt5.sh<br/>Debian Package Creation"]
        INSTALL_PROCESS["make install<br/>DESTDIR packaging"]
    end
    
    GIT_REPO --> TRAVIS_CONFIG
    GIT_REPO --> APPVEYOR_CONFIG
    SUBMODULES --> TRAVIS_BUILD
    SUBMODULES --> WIN_BUILD
    
    TRAVIS_DEPS --> TRAVIS_BUILD
    CAPSTONE_DOWNLOAD --> WIN_BUILD
    
    TRAVIS_BUILD --> DEB_SCRIPT
    DEB_SCRIPT --> INSTALL_PROCESS
```

**Sources:** [.travis.yml:1-35](), [appveyor.yml:1-36](), [pkg/deb/create-deb-qt5.sh:1-64]()

### Build Environment Configuration

The Travis CI configuration demonstrates the Linux build environment setup:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Distribution | `bionic` | Ubuntu 18.04 LTS base |
| Compiler | `gcc` | GNU Compiler Collection |
| Build Jobs | `MAKEFLAGS="-j2"` | Parallel build optimization |
| Dependencies | `build-essential`, `cmake`, `libcapstone-dev`, `qt5-default` | Required build tools and libraries |

**Sources:** [.travis.yml:3-34]()

### Windows Build Configuration

AppVeyor handles Windows builds with Visual Studio toolchain:

```yaml
environment:
  CAPSTONE_SDK: C:\capstone\sdk
  matrix:
    - APPVEYOR_BUILD_WORKER_IMAGE: Visual Studio 2017
      CMAKE_GENERATOR: Visual Studio 15 2017 Win64
      QT_BASEDIR: C:\Qt\5.9\msvc2017_64
```

**Sources:** [appveyor.yml:3-9]()

## Development Workflow

### Building from Source

The standard development build process follows these steps:

1. **Clone with Submodules:** `git clone --recursive https://github.com/eteran/edb-debugger.git`
2. **Create Build Directory:** `mkdir build && cd build`
3. **Configure with CMake:** `cmake ..`
4. **Build:** `make`
5. **Run:** `./edb`

For system installation: `cmake -DCMAKE_INSTALL_PREFIX=/usr/local/ .. && make install`

**Sources:** [README.md:57-73]()

### Plugin Development Process

To create a new plugin:

1. Create plugin directory under `plugins/`
2. Implement `CMakeLists.txt` following the standard pattern
3. Define `PLUGIN_NAME` and `PluginSources` variables
4. Add platform/architecture-specific sources as needed
5. Link against required libraries (`Qt5::Widgets`, `edb`)
6. Install to `${CMAKE_INSTALL_LIBDIR}/edb`

**Sources:** [plugins/ODbgRegisterView/CMakeLists.txt:8-100](), [plugins/DebuggerCore/CMakeLists.txt:8-164]()

### Package Creation

The Debian package creation process demonstrates the installation and packaging workflow:

```bash
# Build and install to temporary directory
cmake $SOURCE_DIR
make -j8
make DESTDIR=$DEB_DIR install

# Generate package metadata
find $DEB_DIR -type f | xargs md5sum > $DEB_DIR/DEBIAN/md5sums
dpkg-deb -b $DEB_DIR edb-debugger-qt5_${VERSION}_${ARCH}.deb
```

**Sources:** [pkg/deb/create-deb-qt5.sh:10-63]()

---

