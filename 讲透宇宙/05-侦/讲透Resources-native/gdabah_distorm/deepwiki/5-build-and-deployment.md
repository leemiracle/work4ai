<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 5 Build and Deployment · fetched 2026-11-16 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddk/dummy.c](examples/ddk/dummy.c)
- [examples/ddk/main.c](examples/ddk/main.c)
- [examples/linux/main.c](examples/linux/main.c)
- [examples/tests/tests.sln](examples/tests/tests.sln)
- [examples/tests/tests.vcxproj](examples/tests/tests.vcxproj)
- [make/linux/Makefile](make/linux/Makefile)
- [make/mac/Makefile](make/mac/Makefile)
- [make/win32/cdistorm.vcxproj](make/win32/cdistorm.vcxproj)
- [make/win32/cdistorm.vcxproj.filters](make/win32/cdistorm.vcxproj.filters)
- [make/win32/resource.h](make/win32/resource.h)
- [make/win32/resource.rc](make/win32/resource.rc)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)

</details>



This page documents the process of building and deploying the diStorm3 disassembler library across different platforms. It covers compilation options, build systems, and deployment considerations for each supported environment. For information about using the library in your code, see [API Documentation](#3).

## Overview

diStorm3 offers multiple build configurations and can be compiled as:
- A static library (`.a`, `.lib`)
- A dynamic/shared library (`.so`, `.dll`, `.dylib`)
- A Python extension module

The library supports building on Windows, Linux, macOS, and includes cross-platform build tools.

```mermaid
flowchart TD
    subgraph "Source Code"
        srcFiles["C Source Files<br>(src/*.c)"]
        headers["Header Files<br>(include/*.h, src/*.h)"]
    end
    
    subgraph "Build Systems"
        setup["Python setup.py"]
        linuxMake["Linux Makefile"]
        winVS["Visual Studio Project"]
        macMake["macOS Makefile"]
    end
    
    subgraph "Build Artifacts"
        staticLib["Static Library<br>(distorm3.a, distorm.lib)"]
        sharedLib["Shared Library<br>(libdistorm3.so, distorm3.dll, libdistorm3.dylib)"]
        pyModule["Python Extension<br>(_distorm3.so, _distorm3.pyd)"]
    end
    
    srcFiles --> setup
    srcFiles --> linuxMake
    srcFiles --> winVS
    srcFiles --> macMake
    headers --> setup
    headers --> linuxMake
    headers --> winVS
    headers --> macMake
    
    setup --> pyModule
    setup --> sharedLib
    
    linuxMake --> staticLib
    linuxMake --> sharedLib
    
    winVS --> staticLib
    winVS --> sharedLib
    
    macMake --> staticLib
    macMake --> sharedLib
```

Sources: [setup.py:14-19](), [make/linux/Makefile:5-17](), [make/mac/Makefile:5-15](), [make/win32/cdistorm.vcxproj:13-19]()

## Build Configuration Options

diStorm3 supports several build-time configuration options that affect its functionality:

| Option | Description | Impact |
|--------|-------------|--------|
| `SUPPORT_64BIT_OFFSET` | Enables 64-bit offset support | Increases memory usage but allows addressing larger binaries |
| `DISTORM_DYNAMIC` | Configures for dynamic library build | Export symbols for shared library usage |
| `DISTORM_STATIC` | Configures for static library build | No symbol exporting |
| `DISTORM_LIGHT` | Excludes text formatting functionality | Reduces library size but removes `distorm_decode()` and `distorm_format()` functions |

These options are typically defined in the build system files or as compiler flags.

Sources: [src/config.h:23-45](), [setup.py:18](), [make/linux/Makefile:8](), [make/win32/cdistorm.vcxproj:110](), [make/win32/cdistorm.vcxproj:163]()

## Platform-Specific Build Instructions

### Building on Linux

The Linux build uses a standard Makefile system and creates both static and shared libraries.

```bash
# Navigate to the Linux Makefile directory
cd make/linux

# Build both static and shared libraries
make

# Install the libraries (optional, may require sudo)
sudo make install
```

The default installation location is `/usr/local/lib`. You can change this by setting the `PREFIX` variable:

```bash
make install PREFIX=/custom/path
```

The Makefile creates:
- A shared library: `libdistorm3.so.3.4.0` with a symbolic link to `libdistorm3.so`
- A static library: `distorm3.a`

Sources: [make/linux/Makefile:1-35]()

### Building on macOS

The macOS build system is similar to Linux but creates a dylib instead:

```bash
# Navigate to the macOS Makefile directory
cd make/mac

# Build the library (dynamic by default)
make

# For a static library build
make DISTORM_MODE=DISTORM_STATIC

# For a universal binary (x86_64 and i386)
make DISTORM_FAT=1
```

The macOS build creates:
- A dynamic library: `libdistorm3.dylib`
- A static library (if requested): `distorm3.a`

Sources: [make/mac/Makefile:1-32]()

### Building on Windows

Windows builds use Visual Studio project files for compilation:

```mermaid
flowchart LR
    subgraph "Visual Studio Configurations"
        dll32["dll | Win32<br>(32-bit DLL)"]
        dll64["dll | x64<br>(64-bit DLL)"]
        clib32["clib | Win32<br>(32-bit Static Library)"]
        clib64["clib | x64<br>(64-bit Static Library)"]
    end
    
    subgraph "Outputs"
        distorm3dll["distorm3.dll"]
        distorm3lib64["distorm.lib (x64)"]
        distorm3lib32["distorm.lib (x86)"]
    end
    
    dll32 --> distorm3dll
    dll64 --> distorm3dll
    clib32 --> distorm3lib32
    clib64 --> distorm3lib64
```

To build the library on Windows:

1. Open the Visual Studio solution: `make/win32/cdistorm.vcxproj`
2. Select the desired configuration:
   - `dll` for a dynamic library (creates `distorm3.dll`)
   - `clib` for a static library (creates `distorm.lib`)
3. Select the target platform (Win32 or x64)
4. Build the solution

For command-line builds with MSBuild:

```cmd
msbuild make\win32\cdistorm.vcxproj /p:Configuration=dll /p:Platform=x64
```

Sources: [make/win32/cdistorm.vcxproj:1-241]()

## Python Package

The diStorm3 Python package can be built and installed using standard Python setuptools mechanisms.

```mermaid
flowchart TD
    subgraph "Python Package Structure"
        setuppy["setup.py"]
        pyModule["python/python_module_init.c"]
        srcFiles["src/*.c Files"]
        distorm3pkg["python/distorm3/ Package"]
    end
    
    setuppy --> build["Build Process"]
    pyModule --> build
    srcFiles --> build
    distorm3pkg --> build
    
    build --> install["Installation"]
    install --> sitePackages["site-packages/distorm3/"]
    install --> extModule["_distorm3 Extension Module"]
```

To build and install the Python package:

```bash
# Install directly
pip install .

# Or using setuptools
python setup.py install
```

Key features of the Python package build:

1. Creates a C extension module named `_distorm3`
2. Combines all C source files from `src/` with Python bindings
3. Configures with `SUPPORT_64BIT_OFFSET` and `DISTORM_DYNAMIC` flags
4. Works on Windows, Linux, and macOS
5. Current version: 3.5.3

Sources: [setup.py:1-65]()

## Building the Examples

The repository includes several example programs demonstrating library usage:

### Windows Example

To build the tests example on Windows:
1. Open `examples/tests/tests.sln` in Visual Studio
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution

Sources: [examples/tests/tests.sln:1-32](), [examples/tests/tests.vcxproj:1-148]()

### Linux Example

A Linux example is available in `examples/linux/main.c`, which can be compiled with:

```bash
gcc -o disasm examples/linux/main.c -I. -L. -ldistorm3
```

Sources: [examples/linux/main.c:1-182]()

### Kernel Mode Example

For Windows device driver developers, there's a DDK example showing how to use diStorm3 in kernel mode:

```bash
# Using the Windows DDK build environment
cd examples/ddk
build
```

Sources: [examples/ddk/main.c:1-92](), [examples/ddk/dummy.c:1-16]()

## Continuous Integration and Distribution

The repository doesn't contain explicit CI/CD configuration files, but the build tools are structured to support automated builds.

For packaging diStorm3:

1. **Linux/macOS**: Create standard packages (DEB, RPM, Homebrew) using the Makefiles
2. **Windows**: Create an installer or include as a binary dependency
3. **Python**: The package is available on PyPI and can be installed with `pip install distorm3`

## Version Information

Version numbers are defined in multiple places:

1. **Python package**: Version 3.5.3 in `setup.py`
2. **Windows resources**: Version 3.5.3.0 in `resource.rc`
3. **Linux Makefile**: Version 3.4.0 (note: this appears outdated)
4. **C header**: Version 0x030503 (3.5.3) in `config.h`

When updating the library, ensure all version references are synchronized.

Sources: [setup.py:30](), [make/win32/resource.rc:105-106](), [make/linux/Makefile:14](), [src/config.h:16]()

## Configuration Macros

The file `src/config.h` defines important macros that control library behavior:

```mermaid
flowchart TD
    subgraph "Configuration Macros"
        version["__DISTORMV__<br>Library Version"]
        offsets["SUPPORT_64BIT_OFFSET<br>64-bit Offset Support"]
        dynamic["DISTORM_DYNAMIC<br>Dynamic Library Export"]
        light["DISTORM_LIGHT<br>Exclude Text Formatting"]
        endian["BE_SYSTEM<br>Big Endian Support"]
    end
    
    subgraph "Compiler Detection"
        gcc["GCC"]
        msvc["MSVC"]
        watcom["Watcom"]
        dmc["DMC"]
        tinyc["TinyC"]
    end
    
    gcc --> endian
    msvc --> endian
    
    gcc --> platformDefs["Platform-specific Definitions"]
    msvc --> platformDefs
    watcom --> platformDefs
    dmc --> platformDefs
    tinyc --> platformDefs
    
    platformDefs --> macros["_DLLEXPORT_, _FASTCALL_, _INLINE_"]
```

These macros affect how the library is compiled and which features are included.

Sources: [src/config.h:1-182]()

---

