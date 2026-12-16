<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 5 Building Keystone · fetched 2026-11-16 -->

# Building Keystone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakeUninstall.in](CMakeUninstall.in)
- [docs/COMPILE-NIX.md](docs/COMPILE-NIX.md)
- [docs/COMPILE-WINDOWS.md](docs/COMPILE-WINDOWS.md)
- [llvm/keystone/CMakeLists.txt](llvm/keystone/CMakeLists.txt)
- [make-common.sh](make-common.sh)
- [make-lib.sh](make-lib.sh)
- [make-share.sh](make-share.sh)
- [nmake-dll.bat](nmake-dll.bat)
- [nmake-lib.bat](nmake-lib.bat)
- [pkg-config.pc.cmake](pkg-config.pc.cmake)

</details>



This document provides comprehensive instructions for building the Keystone assembler engine from source code across different platforms. It covers the build system architecture, dependencies, build options, and platform-specific instructions.

## Build System Overview

Keystone uses CMake as its build system infrastructure, with specialized scripts for different platforms and build configurations. These scripts provide convenient wrappers around the CMake commands with appropriate defaults.

```mermaid
graph TD
    SourceCode["Keystone Source Code"] --> BuildSystem["Build System"]
    BuildSystem --> CMake["CMake Configuration"]
    BuildSystem --> BuildScripts["Build Scripts"]
    
    BuildScripts --> UnixScripts["Unix Scripts"]
    BuildScripts --> WindowsScripts["Windows Scripts"]
    
    UnixScripts --> MakeShare["make-share.sh<br>Shared Library"]
    UnixScripts --> MakeLib["make-lib.sh<br>Static Library"]
    UnixScripts --> MakeCommon["make-common.sh<br>Common Build Logic"]
    
    WindowsScripts --> NMakeDLL["nmake-dll.bat<br>Windows DLL"]
    WindowsScripts --> NMakeLib["nmake-lib.bat<br>Windows LIB"]
    
    CMake --> MainCMake["Root CMakeLists.txt"]
    CMake --> LLVMCMake["llvm/keystone/CMakeLists.txt"]
    
    BuildSystem --> BuildOutput["Build Output"]
    BuildOutput --> Libraries["Libraries<br>keystone.dll/lib"]
    BuildOutput --> KSTool["kstool Utility"]
```

Sources: [make-share.sh](), [make-lib.sh](), [make-common.sh](), [nmake-dll.bat](), [nmake-lib.bat](), [CMakeLists.txt](), [llvm/keystone/CMakeLists.txt]()

## Build Dependencies

### Required Software

* **CMake** (version 2.8.7 or later) - Required for all platforms
* **C++ Compiler with C++11 support**:
  * GCC on Linux
  * Clang on macOS
  * Microsoft Visual Studio on Windows (2013 or newer)
* **Python** - Required for Windows builds

### Platform-Specific Dependencies

| Platform | Dependencies |
|----------|--------------|
| Linux    | GNU Make or equivalent |
| macOS    | Xcode Command Line Tools, optionally Homebrew for installing CMake |
| Windows  | Microsoft Visual Studio 2013 or newer |

Sources: [docs/COMPILE-NIX.md:6-16](), [docs/COMPILE-WINDOWS.md:5-14]()

## Build Options

The Keystone build system provides several configurable options:

```mermaid
graph TD
    BuildOptions["Build Options"] --> LibraryType["Library Type"]
    BuildOptions --> BuildType["Build Type"]
    BuildOptions --> TargetArch["Target Architectures"]
    BuildOptions --> PlatformSpecific["Platform-Specific Options"]
    
    LibraryType --> Shared["Shared Library<br>BUILD_SHARED_LIBS=ON"]
    LibraryType --> Static["Static Library<br>BUILD_SHARED_LIBS=OFF"]
    
    BuildType --> Release["Release Build<br>CMAKE_BUILD_TYPE=Release"]
    BuildType --> Debug["Debug Build<br>CMAKE_BUILD_TYPE=Debug"]
    
    TargetArch --> AllArch["All Architectures<br>LLVM_TARGETS_TO_BUILD=all"]
    TargetArch --> SelectedArch["Selected Architectures<br>e.g., AArch64;X86"]
    
    PlatformSpecific --> MacOSUniversal["macOS Universal<br>CMAKE_OSX_ARCHITECTURES"]
    PlatformSpecific --> Lib64["Linux lib64<br>(lib64 option)"]
```

Sources: [make-common.sh](), [CMakeLists.txt:10-15](), [docs/COMPILE-NIX.md:36-43](), [docs/COMPILE-WINDOWS.md:27-34]()

### Library Types

* **Shared Library** (`BUILD_SHARED_LIBS=ON`):
  * DLL on Windows, `.so` on Linux, `.dylib` on macOS
  * More efficient when multiple programs use the library
  * Can be updated without recompiling applications

* **Static Library** (`BUILD_SHARED_LIBS=OFF`):
  * `.lib` on Windows, `.a` on Unix systems
  * No runtime dependencies on the Keystone library
  * Can be linked directly into applications

### Build Types

* **Release Build** (`CMAKE_BUILD_TYPE=Release`): Optimized for performance
* **Debug Build** (`CMAKE_BUILD_TYPE=Debug`): Includes debug symbols and assertions

### Target Architectures

By default, Keystone builds support for all architectures:

```
AArch64, ARM, Hexagon, Mips, PowerPC, Sparc, SystemZ, X86, RISCV
```

You can specify a subset of architectures to reduce build time and binary size.

Sources: [llvm/keystone/CMakeLists.txt:13-21](), [docs/COMPILE-NIX.md:36-43]()

## Build Workflow

The typical build workflow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant BuildScripts
    participant CMake
    participant Compiler
    participant LinkStep
    
    User->>BuildScripts: Execute build script
    Note right of User: make-share.sh, make-lib.sh,<br>nmake-dll.bat, or nmake-lib.bat
    BuildScripts->>CMake: Configure with options
    Note right of BuildScripts: Sets BUILD_SHARED_LIBS,<br>CMAKE_BUILD_TYPE, etc.
    CMake->>Compiler: Generate build files
    Compiler->>Compiler: Compile source files
    Note right of Compiler: LLVM modules,<br>keystone components
    Compiler->>LinkStep: Link object files
    LinkStep->>User: Return built libraries
    Note right of LinkStep: keystone.dll/.so/.lib/.a
```

Sources: [make-share.sh](), [make-lib.sh](), [nmake-dll.bat](), [nmake-lib.bat]()

## Building on Unix-like Systems (Linux and macOS)

### Basic Build Process

1. Install dependencies:

   On Ubuntu:
   ```
   sudo apt-get install cmake
   ```

   On macOS with Homebrew:
   ```
   brew install cmake
   ```

2. Clone the Keystone repository and navigate to its directory.

3. Create a build directory and enter it:
   ```
   mkdir build
   cd build
   ```

4. Build a shared library:
   ```
   ../make-share.sh
   ```

   Or build a static library:
   ```
   ../make-lib.sh
   ```

5. Install Keystone:
   ```
   sudo make install
   ```

Sources: [docs/COMPILE-NIX.md:18-29](), [docs/COMPILE-NIX.md:44-53]()

### Unix Build Options

The `make-share.sh` and `make-lib.sh` scripts accept several options:

| Option | Description |
|--------|-------------|
| `debug` | Build with debug information |
| `lib32` | Build 32-bit libraries on a 64-bit system |
| `lib64` | Install libraries in the lib64 directory (for some Linux distributions) |
| `macos-universal` | Build universal binaries on macOS (for both i386 and x86_64) |
| `lib_only` | Build only the libraries, skip kstool utility |

Example:
```
../make-share.sh debug lib64
```

Sources: [make-share.sh:4-16](), [make-lib.sh:4-16](), [make-common.sh:1-37]()

### Custom Architecture Selection

To build only specific architectures, use the CMake command directly:

```
cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DLLVM_TARGETS_TO_BUILD="AArch64;X86" -G "Unix Makefiles" ..
make -j8
```

Sources: [docs/COMPILE-NIX.md:36-43](), [docs/COMPILE-NIX.md:62-73]()

## Building on Windows

### Using Visual Studio Command Prompt

1. Install dependencies:
   - CMake
   - Microsoft Visual Studio 2013 or newer
   - Python

2. Open the Visual Studio Command Prompt.

3. Clone the Keystone repository and navigate to its directory.

4. Create a build directory:
   ```
   mkdir build
   cd build
   ```

5. Build a DLL file:
   ```
   ..\nmake-dll.bat
   ```

   Or build a LIB file:
   ```
   ..\nmake-lib.bat
   ```

Sources: [docs/COMPILE-WINDOWS.md:17-34]()

### Windows Build Options

The `nmake-dll.bat` and `nmake-lib.bat` scripts accept parameters to specify which architectures to build:

```
..\nmake-dll.bat X86 ARM
```

If no architectures are specified, all architectures are built by default.

Sources: [nmake-dll.bat:6](), [nmake-lib.bat:6](), [docs/COMPILE-WINDOWS.md:30-33]()

### Build Outputs on Windows

* DLL file: `build\llvm\bin\keystone.dll`
* LIB file: `build\llvm\lib\keystone.lib`
* kstool utility (built with static library): `build\kstool\kstool.exe`

Sources: [docs/COMPILE-WINDOWS.md:46-50]()

## Installation

### Unix-like Systems

After building, install Keystone with:

```
sudo make install
```

This installs:
- Libraries to `/usr/local/lib` or `/usr/local/lib64`
- Header files to `/usr/local/include/keystone`
- kstool utility to `/usr/local/bin`
- pkg-config file to `/usr/local/lib/pkgconfig` or `/usr/local/lib64/pkgconfig`

On some Linux distributions, you may need to update the dynamic linker:

```
sudo ldconfig
```

Sources: [docs/COMPILE-NIX.md:76-85](), [CMakeLists.txt:86-108]()

### Windows

On Windows, there's no automated installation. You need to manually:
1. Copy the DLL/LIB files to your application's directory or a system directory
2. Copy the header files to your development environment

## Build Configuration Relationship

The following diagram shows how build script files relate to each other:

```mermaid
graph TD
    MakeCommon["make-common.sh"] --> MakeShare["make-share.sh"]
    MakeCommon --> MakeLib["make-lib.sh"]
    
    MakeShare --> CMake["cmake (shared)"]
    MakeLib --> CMake["cmake (static)"]
    
    NMakeDLL["nmake-dll.bat"] --> WinCMake["cmake (Windows DLL)"]
    NMakeLib["nmake-lib.bat"] --> WinCMake["cmake (Windows LIB)"]
    
    CMake --> RootCMake["CMakeLists.txt (root)"]
    WinCMake --> RootCMake
    
    RootCMake --> LLVMDir["llvm/ directory"]
    LLVMDir --> KeystoneCMake["llvm/keystone/CMakeLists.txt"]
    
    RootCMake --> PkgConfig["pkg-config.pc.cmake"]
    RootCMake --> Uninstall["CMakeUninstall.in"]
```

Sources: [make-common.sh](), [make-share.sh](), [make-lib.sh](), [nmake-dll.bat](), [nmake-lib.bat](), [CMakeLists.txt](), [llvm/keystone/CMakeLists.txt](), [pkg-config.pc.cmake](), [CMakeUninstall.in]()

## Verifying Your Build

Test your Keystone build with the kstool utility:

On Unix-like systems:
```
kstool x32 "add eax, ebx"
```

On Windows:
```
kstool.exe x32 "add eax, ebx"
```

If kstool returns the correct assembled bytes, your build is working correctly.

Sources: [docs/COMPILE-NIX.md:91-95](), [docs/COMPILE-WINDOWS.md:53-57]()

## Advanced Configuration

### Custom Installation Directories

Use the `CMAKE_INSTALL_PREFIX` variable to specify a custom installation directory:

```
cmake -DCMAKE_INSTALL_PREFIX=/custom/path -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON ..
```

Sources: [docs/COMPILE-NIX.md:68-73]()

### Additional CMake Variables

Other useful CMake variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Set to Release or Debug | Release |
| `LLVM_TARGETS_TO_BUILD` | Semicolon-separated list of target architectures | "all" |
| `BUILD_SHARED_LIBS` | ON for shared libraries, OFF for static libraries | Depends on script |
| `KEYSTONE_BUILD_STATIC_RUNTIME` | Embed static runtime | ON |
| `BUILD_LIBS_ONLY` | Build only libraries, skip kstool | 0 |

Sources: [CMakeLists.txt:10-15](), [make-common.sh:9-11]()

## Continuous Integration

Keystone uses Travis CI for automated building and testing across multiple platforms, ensuring build compatibility on Linux, macOS, and Windows. The CI configuration builds both static and shared libraries with different compilers.

Sources: [.travis.yml]()

---

