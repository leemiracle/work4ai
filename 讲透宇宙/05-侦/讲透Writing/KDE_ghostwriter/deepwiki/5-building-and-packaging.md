<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 5 Building and Packaging · fetched 2026-11-12 -->

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CONTRIBUTING.md
- README.md
- doc/CMakeLists.txt
- doc/man-ghostwriter.1.docbook
- src/CMakeLists.txt
- src/markdown/memoryarena.cpp
- src/spelling/spellcheckdecorator.cpp

</details>



This page documents the build system and packaging process for Ghostwriter, a distraction-free Markdown editor. It covers the build dependencies, platform-specific build instructions, and the continuous integration setup. For information about contributing to Ghostwriter, see [Contributing to ghostwriter](#6).

## Overview of the Build System

Ghostwriter uses CMake as its build system and relies on several external dependencies including Qt 6 and KDE Frameworks 6. The project is structured to support cross-platform development with platform-specific configurations for Linux, Windows, macOS, and FreeBSD.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CMakeConfig["CMakeLists.txt"]
        SrcCMake["src/CMakeLists.txt"]
        DocCMake["doc/CMakeLists.txt"]
    end

    subgraph "External Dependencies"
        Qt6["Qt 6.5+"]
        KF6["KDE Frameworks 6"]
        CMarkGFM["cmark-gfm Library"]
    end

    subgraph "Build Process"
        Configure["cmake .."]
        Build["make/ninja"]
        Install["make install"]
    end

    CMakeConfig --> SrcCMake
    CMakeConfig --> DocCMake
    CMakeConfig --> CMarkGFM
    
    SrcCMake --> CMarkGFM
    
    Configure --> Build
    Build --> Install
    
    Qt6 --> Configure
    KF6 --> Configure
    CMarkGFM --> Configure
```

Sources: [CMakeLists.txt:1-150](), [src/CMakeLists.txt:1-137]()

## Dependencies

Ghostwriter requires the following dependencies to build:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| Qt | 6.5.0 | Core UI framework |
| KDE Frameworks | 6.0.0 | Additional UI components and services |
| CMake | 3.16 | Build system |
| C++ Compiler | C++20 support | Core development |

### Required Qt Components

- Qt::Concurrent
- Qt::Core
- Qt::Gui
- Qt::Svg
- Qt::WebChannel
- Qt::WebEngineWidgets
- Qt::Widgets

### Required KDE Framework Components

- KF6::ConfigCore
- KF6::ConfigWidgets
- KF6::CoreAddons
- KF6::SonnetCore (for spell checking)
- KF6::SonnetUi
- KF6::XmlGui

### Built-in Dependencies

The project includes the cmark-gfm library (CommonMark with GitHub Flavored Markdown extensions) that's compiled as part of the build process.

```mermaid
graph TD
    subgraph "Ghostwriter Application"
        MainApp["ghostwriter executable"]
        
        subgraph "Core Components"
            MarkdownEditor["MarkdownEditor"]
            DocumentManager["DocumentManager"]
            HtmlPreview["HtmlPreview"]
        end
        
        subgraph "Supporting Components"
            SpellCheck["SpellCheckDecorator"]
            MarkdownParser["MarkdownAST"]
        end
    end
    
    subgraph "Build Dependencies"
        CMake["CMake Build System"]
        Qt6["Qt 6 Framework"]
        KF6["KDE Frameworks 6"]
        CMarkGFM["cmark-gfm Library"]
    end
    
    CMake --> MainApp
    Qt6 --> MainApp
    KF6 --> MainApp
    CMarkGFM --> MarkdownParser
    MarkdownParser --> MainApp
    
    KF6 --> SpellCheck
```

Sources: [CMakeLists.txt:21-27](), [src/CMakeLists.txt:80-130]()

## Build Instructions

### General Build Process

The general build process follows these steps:

1. Configure the build with CMake
2. Compile the source code
3. Install the application

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant Compiler
    participant System
    
    User->>CMake: cmake ..
    CMake->>CMake: Configure build
    CMake->>CMake: Find dependencies
    CMake->>Compiler: Generate build files
    User->>Compiler: make/ninja
    Compiler->>Compiler: Compile sources
    Compiler->>Compiler: Link libraries
    User->>System: make install
    System->>System: Install application
```

Sources: [README.md:47-112](), [CMakeLists.txt:5-45]()

### Platform-Specific Build Instructions

#### Linux

To build on Linux distributions like Debian/Ubuntu:

1. Install the dependencies:
```
sudo apt install g++ qtbase5-dev libqt5svg5-dev qtmultimedia5-dev qtwebengine5-dev libqt5concurrent5 qttools5-dev-tools qttools5-dev libkf5coreaddons-dev libkf5xmlgui-dev libkf5configwidgets-dev libkf5sonnet-dev libkf5doctools5 libkf5doctools-dev cmake extra-cmake-modules
```

2. Clone the repository and build:
```
mkdir build
cd build
cmake ..
make
sudo make install
```

For Fedora:
```
sudo dnf install qt-devel qt5-qtbase-devel qt5-qtsvg-devel qt5-qtmultimedia-devel qt5-qtwebengine-devel qt5-linguist kf5-kcoreaddons-devel kf5-kwidgetsaddons-devel kf5-kconfigwidgets-devel kf5-kxmlgui-devel kf5-sonnet-devel kf5-kdoctools kf5-kdoctools-devel cmake extra-cmake-modules
```

Sources: [README.md:64-85]()

#### Windows

Building on Windows requires Visual Studio and follow general KDE application Windows build instructions. When building against Qt 6, there are specific considerations regarding OpenGL rendering:

- The default OpenGL implementation in Qt 6 for Windows can cause issues in full-screen mode
- Consider using the `--disable-gpu` option when launching the application

Sources: [README.md:53-61](), [README.md:113-125]()

#### macOS

Building on macOS requires installing Qt 6 via Homebrew and following the KDE development guide for building KDE applications on macOS.

Sources: [README.md:86-89]()

#### FreeBSD

To build on FreeBSD:

1. Install dependencies:
```
sudo pkg install cmake ninja kf6-extra-cmake-modules kf6-kconfigwidgets kf6-kcoreaddons kf6-kdoctools kf6-kwidgetsaddons kf6-kxmlgui kf6-sonnet qt6-base qt6-svg qt6-tools qt6-webengine
```

2. Clone and build:
```
git clone https://invent.kde.org/office/ghostwriter
cd ghostwriter
mkdir build
cd build
cmake ..
make
sudo make install
```

Sources: [README.md:90-111]()

## CMake Build System

The CMake build system is configured through several key files:

1. Root `CMakeLists.txt` - Main build configuration
2. `src/CMakeLists.txt` - Application source build configuration
3. `doc/CMakeLists.txt` - Documentation build configuration

### Root CMakeLists.txt

The root CMakeLists.txt file defines:

- Minimum CMake version (3.16)
- Qt and KDE Frameworks dependencies
- C++ standard (C++20)
- Version information from KDE Release Service
- Icon installation
- Documentation building when KF6DocTools is available

Sources: [CMakeLists.txt:5-27](), [CMakeLists.txt:70-83]()

### Source Build Configuration

The src/CMakeLists.txt file defines:

- Application executable target
- Source files to be compiled
- Qt and KDE Framework components needed
- Library linking configuration
- Platform-specific executable properties

For MSVC builds, there's a specific configuration for linking with cmark-gfm:

```
if (MSVC)
    set(CMARK_LIBS
        libcmark-gfm
        libcmark-gfm-extensions
    )
else()
    set(CMARK_LIBS
        libcmark-gfm_static
        libcmark-gfm-extensions_static
    )
endif()
```

Sources: [src/CMakeLists.txt:80-113](), [src/CMakeLists.txt:132-136]()

### Documentation Build

The documentation build is managed by KDocTools which creates the man page from the DocBook XML source:

```
kdoctools_create_manpage(man-ghostwriter.1.docbook 1 INSTALL_DESTINATION ${KDE_INSTALL_MANDIR})
```

Sources: [doc/CMakeLists.txt:1-5](), [doc/man-ghostwriter.1.docbook:1-91]()

## Continuous Integration

Ghostwriter uses continuous integration to ensure the application builds correctly on different platforms.

```mermaid
flowchart TD
    subgraph "CI Platforms"
        GH["GitHub Actions"]
        KDE_CI["KDE CI System"]
    end
    
    subgraph "Build Process"
        CheckoutCode["Checkout Code"]
        InstallDeps["Install Dependencies"]
        Configure["Configure with CMake"]
        Build["Build Application"]
        Test["Run Tests"]
        Package["Create Packages"]
    end
    
    subgraph "Outputs"
        Binaries["Application Binaries"]
        Installers["Platform Installers"]
    end
    
    GH --> CheckoutCode
    KDE_CI --> CheckoutCode
    
    CheckoutCode --> InstallDeps
    InstallDeps --> Configure
    Configure --> Build
    Build --> Test
    Test --> Package
    
    Package --> Binaries
    Package --> Installers
```

Sources: [CONTRIBUTING.md:92-98](), [README.md:15-17]()

### KDE Binary Factory

The KDE Binary Factory provides automated builds for:

- Windows nightly builds
- Future macOS builds (planned)

Sources: [README.md:15-17](), [README.md:43-45]()

### Testing

The CMake configuration includes a BUILD_TESTING option to enable the building and running of automated tests:

```
if (NOT BUILD_TESTING)
    set (BUILD_TESTING OFF)
endif()

if(BUILD_TESTING)
   add_subdirectory(autotest)
endif()
```

Sources: [CMakeLists.txt:15-17](), [CMakeLists.txt:101-103]()

## Packaging

### Desktop Integration

Ghostwriter installs desktop integration files for Linux:

- Application desktop file: `org.kde.ghostwriter.desktop`
- AppStream metadata: `org.kde.ghostwriter.metainfo.xml`
- Application icons in various sizes

```
install(
    PROGRAMS ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.desktop
    DESTINATION ${KDE_INSTALL_APPDIR}
)

install(
    FILES ${CMAKE_CURRENT_SOURCE_DIR}/resources/linux/org.kde.ghostwriter.metainfo.xml
    DESTINATION ${KDE_INSTALL_METAINFODIR}
)
```

Sources: [CMakeLists.txt:129-143]()

### macOS Bundle

For macOS, the CMake configuration creates an application bundle with appropriate metadata:

```
if(APPLE)
    string(TIMESTAMP CURRENT_YEAR "%Y")

    set_property(
        TARGET ghostwriter
        PROPERTY MACOSX_BUNDLE_INFO_PLIST ${CMAKE_CURRENT_SOURCE_DIR}/resources/mac/MacOSBundleInfo.plist.in
    )

    # These are substituted by CMake into MacOSBundleInfo.plist.in.
    set(MACOSX_BUNDLE_DISPLAY_NAME "ghostwriter")
    set(MACOSX_BUNDLE_GUI_IDENTIFIER "org.kde.ghostwriter")
    set(MACOSX_BUNDLE_BUNDLE_NAME "ghostwriter")
    set(MACOSX_BUNDLE_DISPLAY_NAME "ghostwriter")
    set(MACOSX_BUNDLE_INFO_STRING "ghostwriter - A Markdown Editor")
    set(MACOSX_BUNDLE_LONG_VERSION_STRING "ghostwriter ${RELEASE_SERVICE_VERSION}")
    set(MACOSX_BUNDLE_SHORT_VERSION_STRING "${RELEASE_SERVICE_VERSION_MAJOR}.${RELEASE_SERVICE_VERSION_MINOR}")
    set(MACOSX_BUNDLE_BUNDLE_VERSION "${RELEASE_SERVICE_VERSION}")
    set(MACOSX_BUNDLE_COPYRIGHT "2014-${CURRENT_YEAR} the ghostwriter authors")
endif()
```

Sources: [CMakeLists.txt:106-125]()

### Windows Executable

For Windows, the executable is configured as a Windows application rather than a console application:

```
set_target_properties(ghostwriter PROPERTIES
    WIN32_EXECUTABLE ON
    MACOSX_BUNDLE ON
)
```

Sources: [src/CMakeLists.txt:132-135]()

## Version Management

Ghostwriter uses the KDE Release Service versioning scheme:

```
set(RELEASE_SERVICE_VERSION_MAJOR "25")
set(RELEASE_SERVICE_VERSION_MINOR "07")
set(RELEASE_SERVICE_VERSION_MICRO "70")
set(RELEASE_SERVICE_VERSION "${RELEASE_SERVICE_VERSION_MAJOR}.${RELEASE_SERVICE_VERSION_MINOR}.${RELEASE_SERVICE_VERSION_MICRO}")
```

This version information is embedded in the application:

```
target_compile_definitions(ghostwriter PRIVATE APPVERSION="${RELEASE_SERVICE_VERSION}")
```

Sources: [CMakeLists.txt:33-39](), [src/CMakeLists.txt:12-12]()

## Additional Markdown Processors

While the application includes the cmark-gfm processor by default, it can also detect and use other Markdown processors if they are installed and available in the system's PATH:

- Pandoc
- MultiMarkdown
- cmark

These additional processors provide more options for HTML preview and export.

Sources: [README.md:127-129]()

---

