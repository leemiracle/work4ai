<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [bin/plugins/apilist.txt](bin/plugins/apilist.txt)
- [doc/fix-stack.md](doc/fix-stack.md)
- [doc/struct-shape.md](doc/struct-shape.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ida_plugin.cmake](src/ida_plugin.cmake)
- [src/opt.h](src/opt.h)

</details>



This document provides detailed instructions for building, installing, and configuring the HRTNG (Hex-Rays Tools Next Generation) plugin for IDA Pro. The page covers prerequisites, building the plugin from source, and installing it correctly to ensure all functionality works as expected.

For information about the plugin's features and capabilities, see [Overview](#1). For developer-focused technical documentation, see [Developer Reference](#6).

## Requirements

HRTNG has the following requirements:

- IDA Pro with Hex-Rays decompiler
- IDA SDK version 7.3 or higher (recommended SDK 9.1+)
- A C++ compiler compatible with your IDA SDK version
- CMake (3.10 or higher)
- Git (for cloning the repository and submodules)

```mermaid
flowchart LR
    subgraph "Prerequisites"
        direction TB
        IDA["IDA Pro with\nHex-Rays Decompiler"]
        SDK["IDA SDK ≥ 7.3"]
        CMake["CMake ≥ 3.10"]
        Compiler["C++ Compiler"]
    end
    
    subgraph "Build Tools"
        direction TB
        Git["Git"]
        BuildDir["Build Directory"]
    end
    
    Prerequisites --> BuildTools
    BuildTools --> Build
    
    Build --> Install
```

Sources: [README.md:13-14](), [src/CMakeLists.txt:1-3]()

## Building from Source

### Clone the Repository

First, clone the HRTNG repository with its submodules:

```bash
git clone --depth=1 --recurse-submodules --shallow-submodules https://github.com/KasperskyLab/hrtng.git
```

The `--recurse-submodules` flag is important as HRTNG depends on the `cryptopp-cmake` submodule [README.md:114-115](). If you downloaded the repository without this flag, you can initialize the submodule with:

```bash
cd hrtng
git submodule update --init --recursive
```

Sources: [README.md:114-118]()

### Configure the Build

1. **SDK Setup**: 

   - For IDA-SDK older version 8.5, copy `IDA_DIR/plugins/hexrays_sdk/include/hexrays.hpp` file to the `include` directory of the IDA SDK [README.md:120-121]().
   
   - The `src/CMakeLists.txt` file defines the `IDASDK_VER` and `IDASDK_DIR` variables [src/CMakeLists.txt:5-6](). You can set these via CMake command line or GUI tools. For example, to build for IDA SDK 9.4:

   ```bash
   cmake -B build -S src -D IDASDK_VER=94 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
   ```
   The `IDASDK_VER` variable is used to determine the IDA SDK version, which influences compilation flags and library linking [src/CMakeLists.txt:11-15](), [src/ida_plugin.cmake:107-122]().

2. **Create a build directory and configure the project**:

   ```bash
   mkdir bld && cd bld
   cmake -B build -S src -D IDASDK_VER=94 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
   ```

   You can specify a different SDK version during the CMake configuration by using the `-D IDASDK_VER=<version>` flag.

Sources: [README.md:120-124](), [src/CMakeLists.txt:5-6](), [src/ida_plugin.cmake:11-15](), [src/ida_plugin.cmake:107-122]()

### SDK Modification for Older Versions

**Note**: This step is only required for IDA SDK versions before 9.1.

On the first build attempt with earlier SDK versions, you may encounter an error like:

```
hrtng/src/deob.cpp:912:60: error: 'class rangeset_t' has no member named 'as_rangevec'
    fc.create("tmpfc2", ranges.as_rangevec(), 0);//!!! add line into range.hpp, class rangeset_t: "const rangevec_t &as_rangevec() const { return bag; }"
```

To fix this, edit the `IDA_SDK/include/range.hpp` file, adding the `as_rangevec` function implementation to the `class rangeset_t` declaration:

```cpp
class rangeset_t
{
  rangevec_t bag;
  ...
  public:
  const rangevec_t &as_rangevec() const { return bag; }
  ...
};
```

Sources: [README.md:108-126](), [src/deob.cpp:971-971]()

### Build the Plugin

After configuring the project, build the plugin:

```bash
cmake --build build --config Release
```

This will compile all necessary files and produce the plugin binaries. The build process is configured to use Link Time Optimization (`-flto`) on non-MSVC compilers to reduce binary size [src/CMakeLists.txt:58-60]().

For detailed information on the build system, including CI/CD configurations, refer to [Build System and CI](#2.1).

Sources: [README.md:128-129](), [src/CMakeLists.txt:58-60]()

## Installation

Once the build process completes successfully, you need to install the plugin files to your IDA Pro installation. The runtime layout expects plugin binaries and data files in specific locations.

1.  **Plugin Binaries**: Copy the built plugin binaries (e.g., `hrtng.dll`, `hrtng64.dll` on Windows; `hrtng.so`, `hrtng64.so` on Linux; `hrtng.dylib`, `hrtng64.dylib` on macOS) to the `plugins` directory of your IDA Pro installation. The GitHub Actions workflow renames binaries for specific architectures (e.g., `_x86_64.dylib` for macOS Intel, `_arm64.so` for Linux ARM, `_arm64.dll` for Windows ARM) [build.yml:101-121]().

2.  **Data Files**: Copy the supporting data files `apilist.txt` and `literal.txt` from the `bin/plugins` directory of the HRTNG source to the `plugins` directory of your IDA Pro installation [build.yml:168](). These files are crucial for features like API hash resolution and literal/enum recognition.

```mermaid
flowchart TB
    subgraph "Build Process"
        direction LR
        Clone["Clone Repository\nwith Submodules"]
        ConfigCMake["Configure CMake"]
        ModifySDK["Modify SDK\n(pre-9.1 only)"]
        Build["Build Plugin"]
        
        Clone --> ConfigCMake
        ConfigCMake --> Build
        ModifySDK -.- Build
    end
    
    subgraph "Installation"
        direction LR
        CopyBin["Copy Plugin Binaries\nto IDA plugins dir"]
        CopySupport["Copy Support Files\napilist.txt, literal.txt"]
        
        CopyBin --> CopySupport
    end
    
    Build --> CopyBin
```

For a detailed explanation of the runtime data files and their purpose, see [Runtime Data Files](#2.2).

Sources: [build.yml:101-121](), [build.yml:168](), [bin/plugins/apilist.txt:1-319]()

## Plugin Architecture

The HRTNG plugin integrates deeply with IDA Pro and the Hex-Rays decompiler through multiple components:

```mermaid
graph TD
    subgraph "HRTNG Plugin Integration"
        Plugin["hrtng Plugin"]
        SDK["IDA SDK"]
        HexRays["Hex-Rays Decompiler"]
        
        Plugin -->|Uses| SDK
        Plugin -->|Extends| HexRays
    end
    
    subgraph "Build Dependencies"
        CMake["CMake Build System"]
        CryptoPP["Crypto++ Library"]
    end
    
    CMake -->|Configures| Plugin
    CryptoPP -->|Provides Cryptography| Plugin
```

Sources: [src/CMakeLists.txt:62-70](), [README.md:114-115]()

## Verification and Testing

After installing the plugin, you can verify it's working correctly by:

1. Starting IDA Pro
2. Loading a binary file
3. Looking for HRTNG menu items integrated throughout IDA Pro's menus

HRTNG does not have a centralized menu - its features are distributed throughout IDA's menus to be closer to related functionality. Menu items from the plugin are marked with an "`[hrt]`" prefix [README.md:20-21]().

Some basic features to test:
- Try decompiling a function (Alt+F5) 
- Look for "`[hrt]`" prefixed menu items in context menus within Hex-Rays views
- Check for "`[hrt]`" messages in the output window

Sources: [README.md:20-21]()

## Troubleshooting

### Common Issues

#### Build Error with as_rangevec
If you encounter the error about `as_rangevec()` not being a member of `rangeset_t`, make sure you've followed the SDK modification step for older SDK versions. This issue was noted in `src/deob.cpp` [src/deob.cpp:971-971]().

#### Missing Crypto++ Library
If you see errors related to missing Crypto++ headers or functions, ensure you cloned the repository with the `--recurse-submodules` flag or manually initialized the submodule. The `cryptopp-cmake` submodule is added in `src/CMakeLists.txt` [src/CMakeLists.txt:64]().

#### Incompatible IDA SDK Version
The plugin is designed for IDA SDK 7.3 and higher [README.md:14](). Using an older SDK version may result in build errors or runtime issues. The `IDASDK_VER` variable in `src/CMakeLists.txt` controls which SDK version is targeted [src/CMakeLists.txt:5]().

#### Plugin Not Loading
If the plugin isn't loading in IDA Pro:
- Check the IDA Pro console for error messages
- Verify you've copied both the plugin binary and the supporting files (`apilist.txt` and `literal.txt`)
- Ensure your IDA Pro installation includes the Hex-Rays decompiler
- Check that the plugin architecture (32/64-bit) matches your IDA Pro installation. The `ida_plugin.cmake` script handles the generation of 32-bit and 64-bit binaries based on the `UNI64` flag [src/ida_plugin.cmake:8-11](), [src/ida_plugin.cmake:124-132]().

Sources: [README.md:14](), [src/deob.cpp:971-971](), [src/CMakeLists.txt:5](), [src/CMakeLists.txt:64](), [src/ida_plugin.cmake:8-11](), [src/ida_plugin.cmake:124-132]()

## Advanced Configuration

### Building with Different Compile Options

You can modify the build process by adjusting the CMake options:

1.  **Change SDK Version**:
    ```bash
    cmake -B build -S src -D IDASDK_VER=85 -D IDASDK_DIR="/path/to/your/ida-sdk/src"
    ```
    The `IDASDK_VER` variable is explicitly set in `src/CMakeLists.txt` [src/CMakeLists.txt:5]().

2.  **Enable/Disable LTO (Link Time Optimization)**:
    The plugin uses LTO on non-MSVC compilers by default [src/CMakeLists.txt:58-60](). This is controlled by the `add_compile_options(-flto)` line.

3.  **Custom Crypto++ Configuration**:
    The plugin uses a default configuration for Crypto++ via the `cryptopp-cmake` submodule. You can customize its build options, for example, by setting `CRYPTOPP_BUILD_TESTING` to `OFF` [src/CMakeLists.txt:63]().

Sources: [src/CMakeLists.txt:5](), [src/CMakeLists.txt:58-60](), [src/CMakeLists.txt:63]()

## Platform-Specific Notes

### Windows

-   Visual Studio is the recommended compiler for Windows builds. The GitHub Actions workflow uses `microsoft/setup-msbuild` and `TheMrMilchmann/setup-msvc-dev` for Windows builds [build.yml:66-75]().
-   The `ida_plugin.cmake` script sets specific flags for MSVC builds, including defining `__NT__` [src/ida_plugin.cmake:25]().

### Linux/macOS

-   GCC or Clang can be used for building.
-   The `ida_plugin.cmake` script sets platform-specific flags like `__MAC__` or `__LINUX__` and compiler-specific options for GCC/Clang [src/ida_plugin.cmake:36](), [src/ida_plugin.cmake:49]().
-   Post-build renaming steps are included in the GitHub Actions workflow for macOS Intel and Linux ARM to append architecture suffixes to the plugin files [build.yml:101-110]().

Sources: [build.yml:66-75](), [build.yml:101-110](), [src/ida_plugin.cmake:25](), [src/ida_plugin.cmake:36](), [src/ida_plugin.cmake:49]()

With this guide, you should be able to successfully build, install, and configure the HRTNG plugin for IDA Pro. Once installed, the plugin provides numerous features to enhance your reverse engineering workflow.

---

