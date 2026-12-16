<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RpcView/CMakeLists.txt](RpcView/CMakeLists.txt)
- [appveyor.yml](appveyor.yml)

</details>



This document provides a detailed explanation of the build system used in RpcView, including the CMake configuration, continuous integration setup, and the processes for building and packaging the application for different Windows architectures.

## Overview

RpcView employs a CMake-based build system that supports building for both 32-bit (x86) and 64-bit (x64) Windows architectures. The build system includes configuration for Visual Studio projects and AppVeyor continuous integration.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        A["CMakeLists.txt"] --> B["RpcView CMakeLists.txt"]
        A --> C["RpcDecompiler CMakeLists.txt"]
        A --> D["RpcCore CMakeLists.txt"]
        E["appveyor.yml"] --> F["CI/CD Pipeline"]
    end
    
    subgraph "Build Process"
        F --> G["x64 Build"]
        F --> H["x86 Build"]
        
        G --> I["RpcView64.exe"]
        G --> J["x64 Libraries"]
        H --> K["RpcView32.exe"]
        H --> L["x86 Libraries"]
    end
    
    subgraph "Packaging"
        I --> M["windeployqt"]
        J --> M
        M --> N["RpcView64.7z"]
        
        K --> O["windeployqt"]
        L --> O
        O --> P["RpcView32.7z"]
    end
```

Sources: [CMakeLists.txt:1-39](), [appveyor.yml:1-59]()

## CMake Configuration

The main CMake configuration is defined in the root `CMakeLists.txt` file. It sets the project properties, compiler flags, and include directories, and organizes the build structure.

### Project Structure

The RpcView project consists of three main components, each with its own subdirectory and CMakeLists.txt file:

1. **RpcView** - The main application GUI
2. **RpcDecompiler** - The library for decompiling RPC interfaces
3. **RpcCore** - The core functionality for RPC analysis

```mermaid
graph TD
    A["CMakeLists.txt (Root)"] --> B["add_subdirectory(RpcView)"]
    A --> C["add_subdirectory(RpcDecompiler)"]
    A --> D["add_subdirectory(RpcCore)"]
    
    B --> E["RpcView/CMakeLists.txt"]
    C --> F["RpcDecompiler/CMakeLists.txt"]
    D --> G["RpcCore/CMakeLists.txt"]
    
    E --> H["RpcView.exe"]
    F --> I["RpcDecompiler.dll"]
    G --> J["RpcCore.dll"]
```

Sources: [CMakeLists.txt:36-39]()

### Version Configuration

The version information is defined in the root CMakeLists.txt file and is used to generate a header file with version constants.

| Version Component | Value |
|-------------------|-------|
| MAJOR             | 0     |
| MINOR             | 3     |
| RELEASE           | 1     |
| BUILD             | From AppVeyor build number or 0 |

The version information is configured into a header file `RpcViewVersion.h` that is included in the build.

Sources: [CMakeLists.txt:5-18]()

### Compiler and Linker Settings

The build system defines specific compiler and linker flags for both debug and release configurations:

#### Debug Configuration
```
CMAKE_CXX_FLAGS_DEBUG: /W4 /WX /MDd /EHsc /Zi
CMAKE_C_FLAGS_DEBUG:   /W4 /WX /MDd /EHsc /Zi
```

#### Release Configuration
```
CMAKE_CXX_FLAGS_RELEASE: /W4 /WX /O2 /Oi /Ot /Gy /MD /EHsc /MP
CMAKE_C_FLAGS_RELEASE:   /W4 /WX /O2 /Oi /Ot /Gy /MD /EHsc /MP
```

The linker flags are set to optimize the final executable:
```
CMAKE_EXE_LINKER_FLAGS: /INCREMENTAL:NO /OPT:REF /OPT:ICF
```

Sources: [CMakeLists.txt:27-33]()

### Output Paths

The build system defines standard paths for executables and libraries:

```
EXECUTABLE_OUTPUT_PATH: ${PROJECT_BINARY_DIR}/bin
LIBRARY_OUTPUT_PATH:    ${PROJECT_BINARY_DIR}/bin
```

Sources: [CMakeLists.txt:24-25]()

## RpcView Application Configuration

The RpcView main application has its own CMakeLists.txt file that defines the executable and its dependencies.

### Qt Integration

RpcView uses Qt for its GUI, and the CMake configuration includes the necessary settings to find and use Qt libraries:

```
set(CMAKE_INCLUDE_CURRENT_DIR ON)
set(CMAKE_AUTOMOC ON)
find_package(Qt5Widgets)
```

The application links against Qt5Widgets and Qt5WinExtras libraries.

Sources: [RpcView/CMakeLists.txt:7-14](), [RpcView/CMakeLists.txt:50]()

### RpcView Executable Components

The RpcView executable is composed of several source files organized into different categories:

```mermaid
graph TD
    subgraph "RpcView Executable"
        A["RpcView.exe"] --> B["GUI Components"]
        A --> C["Visitor Pattern Classes"]
        A --> D["Common Utilities"]
        A --> E["Core Management"]
    end
    
    subgraph "GUI Components"
        B --> F["MainWindow.cpp"]
        B --> G["DecompilationWidget.cpp"]
        B --> H["EndpointsWidget.cpp"]
        B --> I["InterfacesWidget.cpp"]
        B --> J["ProcessWidget.cpp"]
        B --> K["Other widgets..."]
    end
    
    subgraph "Visitor Pattern Classes"
        C --> L["ConfigurationVisitor.cpp"]
        C --> M["EndpointSelectedVisitor.cpp"]
        C --> N["ProcessSelectedVisitor.cpp"]
        C --> O["RefreshVisitor.cpp"]
        C --> P["Other visitors..."]
    end
    
    subgraph "Common Utilities"
        D --> Q["../RpcCommon/Misc.c"]
        D --> R["../RpcCommon/ntdll.c"]
        D --> S["Pdb.c"]
    end
    
    subgraph "Core Management"
        E --> T["RpcCoreManager.c"]
    end
```

Sources: [RpcView/CMakeLists.txt:16-44]()

## Continuous Integration with AppVeyor

RpcView uses AppVeyor for continuous integration. The configuration is defined in the `appveyor.yml` file.

### Build Configuration

AppVeyor is configured to build RpcView with Visual Studio 2019 but using the v140_xp toolset for Windows XP compatibility.

```mermaid
flowchart TD
    A["appveyor.yml"] --> B["Visual Studio 2019 Image"]
    B --> C["x64 Build"]
    B --> D["x86 Build"]
    
    C --> E["CMake Configure (x64)"] 
    E --> F["v140_xp Toolset"]
    F --> G["Release Build"]
    
    D --> H["CMake Configure (x86)"]
    H --> I["v140_xp Toolset"]
    I --> J["Release Build"]
```

Sources: [appveyor.yml:1-41]()

### Build Process

The AppVeyor build process consists of the following steps for each architecture:

1. Create a build directory
2. Set the Qt path
3. Configure CMake with the appropriate architecture and toolset
4. Build the project in release configuration
5. Package the output files

#### x64 Build Process

```
1. mkdir Build\x64
2. set CMAKE_PREFIX_PATH=C:\Qt\5.15.2\msvc2019_64
3. cmake ..\.. -A x64 -T"v140_xp"
4. cmake --build . --config release
```

#### x86 Build Process

```
1. mkdir Build\x86
2. set CMAKE_PREFIX_PATH=C:\Qt\5.15.2\msvc2019
3. cmake ..\.. -A win32 -T"v140_xp"
4. cmake --build . --config release
```

Sources: [appveyor.yml:3-41]()

### Packaging and Deployment

After building, the binaries are packaged into self-contained directories with all required dependencies:

```mermaid
flowchart TD
    subgraph "x64 Packaging"
        A["x64 Build Artifacts"] --> B["Create RpcView64 Directory"]
        B --> C["Copy .dll and .exe files"]
        C --> D["Run windeployqt"]
        D --> E["Create RpcView64.7z"]
    end
    
    subgraph "x86 Packaging"
        F["x86 Build Artifacts"] --> G["Create RpcView32 Directory"]
        G --> H["Copy .dll and .exe files"]
        H --> I["Run windeployqt"]
        I --> J["Create RpcView32.7z"]
    end
```

For x64:
```
1. mkdir RpcView64
2. copy *.dll RpcView64\
3. copy *.exe RpcView64\
4. C:\Qt\5.15.2\msvc2019_64\bin\windeployqt.exe --release RpcView64\
5. 7z a RpcView64.7z RpcView64
```

For x86:
```
1. mkdir RpcView32
2. copy *.exe RpcView32\
3. copy *.dll RpcView32\
4. C:\Qt\5.15.2\msvc2019\bin\windeployqt.exe --release RpcView32\
5. 7z a RpcView32.7z RpcView32
```

Sources: [appveyor.yml:17-54]()

### Build Artifacts

The AppVeyor configuration defines two artifacts that are uploaded after a successful build:

| Artifact Path | Name |
|---------------|------|
| Build\x64\bin\Release\RpcView64.7z | RpcView64 |
| Build\x86\bin\Release\RpcView32.7z | RpcView32 |

Sources: [appveyor.yml:55-59]()

## Building RpcView Locally

To build RpcView locally, follow these steps:

1. Install CMake (version 3.0.2 or later)
2. Install Qt (version 5.15.2 recommended)
3. Install Visual Studio (2019 recommended)
4. Clone the RpcView repository
5. Create build directories for each architecture
6. Configure and build the project

### Building for x64

```
mkdir Build\x64
cd Build\x64
set CMAKE_PREFIX_PATH=<path_to_qt>\msvc2019_64
cmake ..\.. -A x64 -T"v140_xp"
cmake --build . --config release
```

### Building for x86

```
mkdir Build\x86
cd Build\x86
set CMAKE_PREFIX_PATH=<path_to_qt>\msvc2019
cmake ..\.. -A win32 -T"v140_xp"
cmake --build . --config release
```

## Conclusion

The RpcView build system uses CMake to create a flexible and platform-independent configuration that can generate Visual Studio projects for both x86 and x64 architectures. The AppVeyor CI setup automates the build and packaging process, creating self-contained distributions for easy deployment.

---

