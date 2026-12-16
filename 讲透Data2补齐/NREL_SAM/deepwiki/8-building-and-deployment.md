<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 8 Building and Deployment · fetched 2026-11-22 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.lgtm.yml](.lgtm.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/CMakeLists.txt](api/CMakeLists.txt)
- [api/api_autogen/CMakeLists.txt](api/api_autogen/CMakeLists.txt)
- [api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json](api/api_autogen/library/defaults/Utilityrate5_MSPTIPHSingleOwner.json)
- [api/api_autogen/ui_form_extractor.cpp](api/api_autogen/ui_form_extractor.cpp)
- [api/api_autogen/ui_form_extractor.h](api/api_autogen/ui_form_extractor.h)
- [api/include/SAM_Grid.h](api/include/SAM_Grid.h)
- [api/include/SAM_MsptSfAndRecIsolated.h](api/include/SAM_MsptSfAndRecIsolated.h)
- [api/modules/SAM_MsptSfAndRecIsolated.cpp](api/modules/SAM_MsptSfAndRecIsolated.cpp)
- [api/test/CMakeLists.txt](api/test/CMakeLists.txt)
- [api/test/GenericSystem-External.h](api/test/GenericSystem-External.h)
- [api/test/SystemLoader.h](api/test/SystemLoader.h)
- [api/test/test.cpp](api/test/test.cpp)
- [deploy/dummy.sam](deploy/dummy.sam)
- [src/pvuncertainty.cpp](src/pvuncertainty.cpp)
- [src/pvuncertainty.h](src/pvuncertainty.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/Run defaults diff.ipynb](test/Run defaults diff.ipynb)
- [test/main.cpp](test/main.cpp)
- [test/requirements.txt](test/requirements.txt)
- [test/run_defaults_diff.py](test/run_defaults_diff.py)
- [test/variables_test.cpp](test/variables_test.cpp)

</details>



This document explains how to build the SAM (System Advisor Model) project from source code and deploy it across different platforms. The build system uses CMake to manage the build process across Windows, macOS, and Linux platforms. This page covers the build dependencies, compilation process, and continuous integration system.

For information about the SAM architecture and core components, see [Architecture Overview](#1.1). For information about API generation, see [Code Generation and API](#6.3).

## Table of Contents
- [Build Dependencies](#build-dependencies)
- [Build System Overview](#build-system-overview)
- [Building on Different Platforms](#building-on-different-platforms)
- [Continuous Integration](#continuous-integration)
- [Automated Testing](#automated-testing)
- [Deployment Process](#deployment-process)

## Build Dependencies

Before building SAM, you'll need to ensure you have the following dependencies installed:

### Required Tools
- **CMake** (minimum version 3.24)
- **C++ Compiler** (supporting C++11)
  - Windows: Visual Studio 2017 or newer
  - macOS: Xcode Command Line Tools
  - Linux: GCC or Clang

### External Libraries
- **wxWidgets** (version 3.2.6 recommended)
- **cURL** development libraries
- **OpenGL** development libraries
- **GTK2** development libraries (Linux only)
- **Mesa** development libraries (Linux only)
- **Google Test** (for running unit tests)

### SAM Component Dependencies
SAM requires three sibling repositories:

1. **LK**: The scripting language engine
2. **WEX**: User interface components and extensions to wxWidgets
3. **SSC**: SAM Simulation Core (computational engine)

These components must be built and available before building the main SAM application.

Sources: [CMakeLists.txt:30-31](), [.github/workflows/ci.yml:26-32]()

## Build System Overview

SAM uses CMake as its build system. The CMake configuration is organized into several files that manage different aspects of the build process.

```mermaid
flowchart TD
    subgraph "Main Build Configuration"
        CMakeLists["CMakeLists.txt"] --> API_CMake["api/CMakeLists.txt"]
        CMakeLists --> Test_CMake["test/CMakeLists.txt"]
        API_CMake --> AutoGen_CMake["api/api_autogen/CMakeLists.txt"]
    end

    subgraph "External Dependencies"
        Ext_Deps["External Libraries"]
        LK["LK Repository"]
        WEX["WEX Repository"]
        SSC["SSC Repository"]
    end

    CMakeLists -->|"depends on"| Ext_Deps
    CMakeLists -->|"depends on"| LK
    CMakeLists -->|"depends on"| WEX
    CMakeLists -->|"depends on"| SSC
    
    subgraph "Build Outputs"
        SAM_App["SAM Application"]
        SAM_API["SAM API"]
        Tests["Test Executables"]
    end
    
    CMakeLists -->|"generates"| SAM_App
    API_CMake -->|"generates"| SAM_API
    Test_CMake -->|"generates"| Tests
```

The build system is organized into several key components:

1. **Main CMakeLists.txt**: Defines the main SAM application build
2. **api/CMakeLists.txt**: Builds the SAM API library
3. **api/api_autogen/CMakeLists.txt**: Generates API code based on SAM components
4. **test/CMakeLists.txt**: Builds test executables

Sources: [CMakeLists.txt:6-26](), [api/CMakeLists.txt:5-26](), [api/api_autogen/CMakeLists.txt:5-23](), [test/CMakeLists.txt:5-22]()

### CMake Options

The SAM build system provides several CMake options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `SAMAPI_EXPORT` | Export SSC binaries to the SAM_api directory | ON |
| `SAM_SKIP_AUTOGEN` | Skip automatic regeneration of SAMAPI files | ON |
| `CMAKE_BUILD_TYPE` | Build type (Release, Debug, RelWithDebInfo) | Release |
| `CMAKE_OSX_DEPLOYMENT_TARGET` | Minimum macOS version (macOS only) | 12 |

Sources: [CMakeLists.txt:20-22](), [api/CMakeLists.txt:11]()

## Building on Different Platforms

### Directory Structure Setup

Before building, set up your directory structure as follows:

```
parent_directory/
├── lk/             # LK scripting engine repository
├── wex/            # WEX UI components repository 
├── ssc/            # SAM Simulation Core repository
└── sam/            # SAM main repository (this repository)
```

Set environment variables to point to these repositories:

```
LKDIR=/path/to/lk
WEXDIR=/path/to/wex
SSCDIR=/path/to/ssc
SAMNTDIR=/path/to/sam
```

Sources: [.github/workflows/ci.yml:26-36]()

### Building on Linux

1. **Install dependencies**:
   ```bash
   sudo apt-get update --fix-missing
   sudo apt-get install -y \
     freeglut3-dev \
     libcurl4-openssl-dev \
     libfontconfig-dev \
     libgl1-mesa-dev \
     libgtk2.0-dev \
     mesa-common-dev
   ```

2. **Install wxWidgets**:
   ```bash
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   ./configure --prefix=$HOME/wx-3.2.6 --enable-shared=no --enable-debug=no --with-gtk=2 --with-libjpeg=builtin --with-libpng=builtin --with-regex=builtin --with-libtiff=builtin --with-zlib=builtin --with-expat=builtin --without-libjbig --without-liblzma --without-gtkprint --with-libnotify=no --with-libmspack=no --with-gnomevfs=no --with-opengl=yes --with-sdl=no --with-cxx=11
   make -j4
   make install
   ```

3. **Build LK, WEX, and SSC**:
   ```bash
   cd $LKDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $WEXDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $SSCDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0
   cmake --build build -j4 --target ssc
   ```

4. **Build SAM**:
   ```bash
   cd $SAMNTDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=Release -DSAMAPI_EXPORT=0
   cmake --build build -j4
   ```

Sources: [.github/workflows/ci.yml:39-52](), [.github/workflows/ci.yml:138-165]()

### Building on Windows

1. **Install wxWidgets**:
   ```cmd
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   msbuild build/msw/wx_vc17.sln /t:Build /p:Configuration=Release /p:Platform=x64
   mkdir %WXMSW3%
   cp -r include %WXMSW3%
   cp -r lib %WXMSW3%
   ```

2. **Build LK, WEX, and SSC**:
   ```cmd
   cd %LKDIR%
   mkdir build
   cd build
   cmake .. -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TOOLS=1
   MSBuild.exe .\lk.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\lk.sln /t:Build /p:Configuration=Debug
   
   cd %WEXDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TOOLS=1 ..
   MSBuild.exe .\wex.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\wex.sln /t:Build /p:Configuration=Debug
   
   cd %SSCDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release;Debug" -DCMAKE_SYSTEM_VERSION=10 -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0 ..
   MSBuild.exe .\sam_simulation_core.sln /t:Build /p:Configuration=Release
   MSBuild.exe .\sam_simulation_core.sln /t:Build /p:Configuration=Debug
   ```

3. **Build SAM**:
   ```cmd
   cd %SAMNTDIR%
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -DCMAKE_CONFIGURATION_TYPES="Release" -DCMAKE_SYSTEM_VERSION=10 -DSAMAPI_EXPORT=0 ..
   MSBuild.exe .\samos.sln /t:Build /p:Configuration=Release
   ```

Sources: [.github/workflows/ci.yml:236-243](), [.github/workflows/ci.yml:322-368]()

### Building on macOS

1. **Install wxWidgets**:
   ```bash
   curl -L https://github.com/wxWidgets/wxWidgets/releases/download/v3.2.6/wxWidgets-3.2.6.tar.bz2 -o wxWidgets-3.2.6.tar.bz2
   tar jxf wxWidgets-3.2.6.tar.bz2
   cd wxWidgets-3.2.6
   ./configure --prefix=$HOME/wx-3.2.6 --enable-stl=yes --enable-shared=no --disable-debug_flag --with-cocoa --enable-universal_binary=x86_64,arm64 --enable-unicode --enable-webview --disable-mediactrl --with-cxx=11 --with-macosx-version-min=10.15 --with-libjpeg=builtin --with-libpng=builtin --with-regex=builtin --with-libtiff=builtin --with-zlib=builtin --with-expat=builtin
   make -j3
   make install
   ```

2. **Build LK, WEX, and SSC**:
   ```bash
   cd $LKDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $WEXDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TOOLS=1
   cmake --build build -j4
   
   cd $SSCDIR
   cmake -Bbuild -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAM_SKIP_TESTS=1 -DSAM_SKIP_TOOLS=1 -DSAMAPI_EXPORT=0
   cmake --build build -j4 --target ssc
   ```

3. **Build SAM**:
   ```bash
   cd $SAMNTDIR
   mkdir build
   cd build
   cmake .. -DCMAKE_BUILD_TYPE=$BUILD_TYPE -DSAMAPI_EXPORT=0 && make -j4
   ```

Sources: [.github/workflows/ci.yml:455-462](), [.github/workflows/ci.yml:535-562]()

## Continuous Integration

SAM uses GitHub Actions for continuous integration. The CI workflow builds and tests the project on Ubuntu, Windows, and macOS.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        direction LR
        Start["GitHub Push/PR"] --> Checkout["Checkout Code"]
        Checkout --> SetupEnvironment["Setup Build Environment"]
        SetupEnvironment --> BuildDependencies["Build Dependencies\n(LK, WEX, SSC)"]
        BuildDependencies --> BuildSAM["Build SAM"]
        BuildSAM --> RunTests["Run Tests"]
        RunTests --> CheckDefaults["Check SSC Variable\nand SAM Defaults"]
        CheckDefaults --> PublishArtifacts["Publish Test Results"]
    end

    subgraph "Build Platforms"
        Ubuntu["Ubuntu Latest"]
        Windows["Windows Latest"]
        MacOS["macOS (Intel & ARM)"]
    end

    SetupEnvironment -.- Ubuntu
    SetupEnvironment -.- Windows
    SetupEnvironment -.- MacOS
```

The CI workflow performs the following steps:

1. **Checkout Code**: Gets the SAM code and dependent repositories
2. **Setup Environment**: Installs dependencies and sets up build environment
3. **Build Dependencies**: Builds LK, WEX, and SSC libraries
4. **Build SAM**: Builds the main SAM application
5. **Run Tests**: Executes test scripts
6. **Check Defaults**: Compares SSC variables and SAM defaults between versions
7. **Publish Results**: Uploads test results and artifacts

Sources: [.github/workflows/ci.yml:1-196](), [.github/workflows/ci.yml:199-419](), [.github/workflows/ci.yml:420-582]()

### Branch Management

The CI system automatically determines which branches to use for dependent repositories. If a matching branch (same name as the SAM branch) exists in LK, WEX, or SSC, it will be used. Otherwise, it falls back to the default branch (specified as `patch`).

```mermaid
flowchart TD
    subgraph "Branch Selection Logic"
        SAMBranch["SAM Branch"] --> CheckLK["Check for matching\nbranch in LK"]
        SAMBranch --> CheckWEX["Check for matching\nbranch in WEX"]
        SAMBranch --> CheckSSC["Check for matching\nbranch in SSC"]
        
        CheckLK --> BranchExists{"Branch\nExists?"}
        BranchExists -->|"Yes"| UseSameBranch["Use same branch name"]
        BranchExists -->|"No"| UseDefaultBranch["Use default branch"]
    end
```

This allows coordinated development across all repositories when making changes that affect multiple components.

Sources: [.github/workflows/ci.yml:69-80](), [.github/workflows/ci.yml:251-271](), [.github/workflows/ci.yml:467-485]()

## Automated Testing

SAM includes an automated testing system that is run as part of the CI pipeline. The tests verify that the system works correctly across all supported platforms.

### Test System Components

1. **Unit Tests**: Tests for individual components using Google Test
2. **Integration Tests**: Tests for component interactions
3. **Default Comparison Tests**: Compares SSC variables and SAM defaults between versions

### Running the Default Comparison Tests

The default comparison test script (`run_defaults_diff.py`) checks for any changes in default values or configuration files between the current version and the last release. This helps track API changes that might affect users when upgrading.

The script:
1. Downloads the previous release
2. Extracts default configuration files
3. Compares them with the current default files
4. Reports new, removed, or modified variables and configurations

The output is saved as `version_diff.json` and uploaded as an artifact from the CI process.

Sources: [test/run_defaults_diff.py:1-328](), [.github/workflows/ci.yml:187-196]()

## Deployment Process

The deployment process involves packaging the built application and its dependencies for distribution.

### Runtime Dependencies

SAM bundles the following dependencies at runtime:

1. **Libraries**: SSC, wxWidgets, cURL
2. **Runtime Files**: Help documentation, resource files
3. **External Tools**: Sandia's LHS and stepwise binaries

### Platform-Specific Deployment

#### Linux Deployment

For Linux, the deployment process:
1. Creates a `linux_64` directory
2. Copies runtime files and libraries
3. Packages everything into a self-extracting installer

Sources: [CMakeLists.txt:330-370]()

#### macOS Deployment

For macOS, the deployment process:
1. Creates a macOS .app bundle
2. Copies runtime files into the app bundle
3. Sets up appropriate bundle information (Info.plist)
4. Uses `install_name_tool` to adjust library paths

Sources: [CMakeLists.txt:299-328]()

#### Windows Deployment

For Windows, the deployment process:
1. Copies DLLs to the deployment directory
2. Ensures all runtime dependencies are available
3. Copies necessary Visual C++ runtime files

Sources: [CMakeLists.txt:372-412]()

### API Generation and Deployment

The SAM API is generated by the `export_config` tool in the `api/api_autogen` directory. This tool:

1. Parses SAM configuration files
2. Extracts variable definitions
3. Generates C, C#, Python, and MATLAB API files

The generated files are used by external applications to interface with SAM.

When `SAMAPI_EXPORT` is enabled, the build system:
1. Builds the `export_config` tool
2. Runs it to generate API files
3. Copies the generated libraries to the appropriate locations

Sources: [api/api_autogen/CMakeLists.txt:186-206](), [api/CMakeLists.txt:148-167]()

## Conclusion

This document has covered the build and deployment process for SAM across multiple platforms. By following these instructions, you should be able to build SAM from source and deploy it for testing or distribution.

For more information about the SAM architecture, see [Architecture Overview](#1.1). For information about using the SAM API, see [Code Generation and API](#6.3).

---

