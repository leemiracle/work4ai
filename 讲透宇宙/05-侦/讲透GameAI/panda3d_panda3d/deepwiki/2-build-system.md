<!-- source: DeepWiki mcp.deepwiki.com · repo panda3d/panda3d · page 2 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/macros/BuildMetalib.cmake
- cmake/macros/Interrogate.cmake
- cmake/macros/PackageConfig.cmake
- cmake/macros/Python.cmake
- cmake/templates/win32_python/__init__.py
- direct/CMakeLists.txt
- direct/src/directbase/CMakeLists.txt
- dtool/CMakeLists.txt
- dtool/CompilerFlags.cmake
- dtool/Config.cmake
- dtool/LocalSetup.cmake
- dtool/Package.cmake
- dtool/dtool_config.h.in
- dtool/metalibs/dtool/CMakeLists.txt
- dtool/src/dconfig/CMakeLists.txt
- dtool/src/dtoolbase/CMakeLists.txt
- dtool/src/dtoolutil/CMakeLists.txt
- dtool/src/interrogatedb/CMakeLists.txt
- dtool/src/prc/CMakeLists.txt
- makepanda/installer.nsi
- makepanda/installpanda.py
- makepanda/makepackage.py
- makepanda/makepanda.py
- makepanda/makepandacore.py
- makepanda/makewheel.py
- makepanda/pstats.desktop
- panda/CMakeLists.txt
- panda/src/audio/CMakeLists.txt
- panda/src/display/CMakeLists.txt
- panda/src/downloader/CMakeLists.txt
- panda/src/express/CMakeLists.txt
- panda/src/grutil/CMakeLists.txt
- panda/src/movies/CMakeLists.txt
- panda/src/ode/CMakeLists.txt
- panda/src/pandabase/CMakeLists.txt
- panda/src/pgraph/CMakeLists.txt
- panda/src/pipeline/CMakeLists.txt
- panda/src/pnmimage/CMakeLists.txt
- panda/src/putil/CMakeLists.txt
- pandatool/src/deploy-stub/deploy-stub.c
- samples/asteroids/requirements.txt
- samples/asteroids/setup.py
- tests/build_samples.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py

</details>



Panda3D features two complete, actively maintained build systems: a custom Python-based system called **makepanda** and a more standard **CMake**-based system. This page documents how these build systems work, their structure, key components, and differences between them.

For specific instructions on how to build Panda3D from source on different platforms, see [Building Panda3D](#1).

## Overview of Build Systems

The Panda3D build systems are responsible for:

1. Compiling the C++ code into libraries and executables
2. Generating Python bindings (using a tool called "Interrogate")
3. Creating distributable packages (wheels, installers)
4. Managing dependencies on third-party libraries

```mermaid
graph TD
    A["Panda3D Build Systems"] --> B["makepanda System"]
    A --> C["CMake System"]
    
    B --> B1["makepanda.py"]
    B --> B2["makewheel.py"]
    B --> B3["makepackage.py"]
    B --> B4["installpanda.py"]
    
    C --> C1["CMakeLists.txt"]
    C --> C2["dtool/Config.cmake"]
    C --> C3["dtool/Package.cmake"]
    C --> C4["cmake/macros/*.cmake"]
    
    B1 --> D["Built/ Directory"]
    C1 --> E["Build/ Directory"]
    
    D --> F["Python Modules"]
    D --> G["Libraries"]
    D --> H["Binaries"]
    
    E --> F
    E --> G
    E --> H
    
    B2 --> I["Python Wheel (.whl)"]
    B3 --> J["Installers (.exe, .deb, .rpm)"]
    B4 --> K["System Installation"]
```

Sources: [makepanda/makepanda.py](), [CMakeLists.txt]()

## makepanda Build System

The makepanda system is a custom Python-based build solution specifically designed for Panda3D. It was the original build system and is still used to create official releases.

### Key Components

The system consists of several Python scripts:

1. **makepanda.py**: Main build script that orchestrates the entire process
   - Parses command-line options [makepanda/makepanda.py:168-335]()
   - Locates SDKs and dependencies [makepanda/makepanda.py:531-548]()
   - Sets build environment variables [makepanda/makepanda.py:569-570]()

2. **makepandacore.py**: Core functionality used by all makepanda scripts
   - Platform detection [makepandacore.py:278-466]()
   - Dependency tracking [makepandacore.py:763-837]()
   - Command execution tools [makepandacore.py:664-720]()

3. **makewheel.py**: Creates Python wheel packages (.whl files)
   - Used with `--wheel` option to makepanda

4. **makepackage.py**: Creates installers for various platforms
   - Windows installer (NSIS-based)
   - Debian/Ubuntu packages (.deb)
   - RPM packages (.rpm)
   - macOS disk images (.dmg)

5. **installpanda.py**: Handles direct installation to the system

### Build Process Flow

```mermaid
graph TD
    A["makepanda.py"] --> B["Parse Options"]
    B --> C["Configure Build Environment"]
    C --> D["Locate Dependencies"]
    D --> E["Compile Components"]
    E --> F["Generate Python Bindings"]
    F --> G["Link Libraries"]
    G --> H["Create Output"]
    
    H --> I["built/ Directory"]
    
    subgraph "Optional"
        I --> J["makewheel.py"]
        I --> K["makepackage.py"]
        I --> L["installpanda.py"]
        
        J --> M["Python Wheel (.whl)"]
        K --> N["Platform Installers"]
        L --> O["System Installation"]
    end

    subgraph "Dependency Detection"
        P["SdkLocateDirectX()"]
        Q["SdkLocateMacOSX()"]
        R["SdkLocatePython()"]
        S["SdkLocateWindows()"]
        T["SdkLocateAndroid()"]
    end

    D --> P
    D --> Q
    D --> R
    D --> S
    D --> T
```

Sources: [makepanda/makepanda.py:531-548](), [makepanda/makepandacore.py:664-720]()

### Package System

makepanda uses a modular package system that allows enabling or disabling specific features:

```python
PkgListSet(["PYTHON", "DIRECT",                        # Python support
  "GL", "GLES", "GLES2"] + DXVERSIONS + ["TINYDISPLAY", "NVIDIACG", # 3D graphics
  "EGL",                                               # OpenGL (ES) integration
  "EIGEN",                                             # Linear algebra acceleration
  "OPENAL", "FMODEX",                                  # Audio playback
  # ... many more packages ...
])
```

Each package can be enabled with `--use-X` or disabled with `--no-X`, where X is the package name. For example:
- `--use-opengl` / `--no-opengl`
- `--use-python` / `--no-python`

Sources: [makepanda/makepanda.py:80-105]()

### Basic Usage

```bash
# Build with default options
python makepanda/makepanda.py

# Build with all available features
python makepanda/makepanda.py --everything

# Build optimized with installer
python makepanda/makepanda.py --everything --optimize 4 --installer

# Build a Python wheel
python makepanda/makepanda.py --everything --wheel

# Get help with all options
python makepanda/makepanda.py --help
```

Platform-specific examples:

```bash
# Windows with MSVC 2022
python makepanda/makepanda.py --everything --msvc-version=14.3 --windows-sdk=10

# macOS universal binary (Intel and Apple Silicon)
python makepanda/makepanda.py --everything --universal

# Android arm64
python makepanda/makepanda.py --everything --target android-21 --arch arm64
```

Sources: [makepanda/makepanda.py](), [README.md:50-134]()

## CMake Build System

The CMake build system is a more standard solution that provides better integration with IDEs and existing toolchains.

### Key Components

The system consists of several CMake files:

1. **CMakeLists.txt**: Root build file
   - Defines build targets [CMakeLists.txt:106-133]()
   - Includes component build files [CMakeLists.txt:134-166]()

2. **dtool/Config.cmake**: Core configuration
   - Defines compilation options [dtool/Config.cmake:9-220]()
   - Configures Python and Interrogate [dtool/Config.cmake:224-317]()

3. **dtool/Package.cmake**: Third-party library management
   - Detects system architecture [dtool/Package.cmake:1-40]()
   - Finds and configures dependencies [dtool/Package.cmake:62-153]()

4. **cmake/macros/**: Helper macros and functions
   - **BuildMetalib.cmake**: Handles Panda3D's "metalib" system [cmake/macros/BuildMetalib.cmake]()
   - **Interrogate.cmake**: Manages Python binding generation [cmake/macros/Interrogate.cmake]()
   - **PackageConfig.cmake**: Handles package options [cmake/macros/PackageConfig.cmake]()

### Build Process Flow

```mermaid
graph TD
    A["cmake .."] --> B["Configure Project"]
    B --> C["Find Dependencies"]
    C --> D["Define Build Targets"]
    D --> E["cmake --build ."]
    E --> F["Compile Code"]
    F --> G["Generate Python Bindings"]
    G --> H["Link Libraries"]
    H --> I["Create Output"]
    
    I --> J["Build Directory"]
    J --> K["cmake --install ."]
    
    subgraph "Key CMake Files"
        L["CMakeLists.txt"] --> M["dtool/Config.cmake"]
        L --> N["dtool/Package.cmake"]
        L --> O["cmake/macros/*.cmake"]
    end
    
    B --> L
```

Sources: [CMakeLists.txt](), [dtool/Config.cmake](), [dtool/Package.cmake]()

### Metalib System

Panda3D uses "metalibs" - libraries that combine multiple smaller libraries for easier linking. The CMake system handles these through `add_metalib()`:

```cmake
add_metalib(p3direct INIT init_libdirect direct.h COMPONENTS
  p3dcparser p3deadrec p3interval p3motiontrail p3showbase)
```

This creates a combined library from the components, making it easier for applications to link against Panda3D.

Sources: [cmake/macros/BuildMetalib.cmake](), [panda/CMakeLists.txt:76-84](), [direct/CMakeLists.txt:26-28]()

### Basic Usage

```bash
# Create a build directory
mkdir build && cd build

# Configure with default options
cmake ..

# Build
cmake --build .

# Install
cmake --install .
```

Advanced configuration:

```bash
# Configure a release build with Python support
cmake -DCMAKE_BUILD_TYPE=Release -DINTERROGATE_PYTHON_INTERFACE=ON ..

# Configure with specific features disabled
cmake -DHAVE_GL=OFF -DHAVE_EGG=OFF ..

# Configure for a specific Python version
cmake -DWANT_PYTHON_VERSION=3.9 ..

# List all available options
cmake -LA ..
```

Sources: [README.md:135-176](), [dtool/Config.cmake:184-218]()

## Python Binding Generation

Both build systems use Interrogate to generate Python bindings. Interrogate scans C++ headers and generates wrapper code that allows Python to call C++ functions.

```mermaid
graph TD
    A["C++ Headers"] --> B["interrogate Tool"]
    B --> C["Intermediate .in Files"]
    C --> D["interrogate_module Tool"]
    D --> E["C++ Wrapper Code"]
    E --> F["Compilation"]
    F --> G["Python Extension Module"]
    
    subgraph "CMake Functions"
        H["target_interrogate()"]
        I["interrogate_sources()"]
        J["add_python_module()"]
    end
    
    H --> B
    I --> B
    J --> D
```

In the CMake system, the process is managed by functions in [cmake/macros/Interrogate.cmake](). The makepanda system handles it directly in the build scripts.

Sources: [cmake/macros/Interrogate.cmake](), [dtool/Config.cmake:224-317]()

## Dependency Management

Both build systems handle third-party dependencies, but with different approaches.

### makepanda Dependencies

makepanda looks for dependencies in:
1. System paths
2. The `thirdparty/` directory with platform-specific subdirectories:
   ```
   thirdparty/
   ├── win-libs-vc14/      # Windows libraries
   ├── darwin-libs-a/      # macOS libraries
   └── linux-libs-x64/     # Linux libraries
   ```
3. Custom paths specified via command-line options (`--X-incdir=` and `--X-libdir=`)

It automatically detects and configures many common libraries like OpenGL, OpenAL, Python, etc.

Sources: [makepanda/makepanda.py:531-548](), [makepanda/makepanda.py:577-799]()

### CMake Dependencies

CMake uses the standard `find_package()` system, enhanced with custom macros:

```cmake
find_package(OpenSSL COMPONENTS SSL Crypto QUIET)

package_option(OpenSSL
  DEFAULT ON
  "Enable OpenSSL support"
  IMPORTED_AS OpenSSL::SSL OpenSSL::Crypto)
```

The `package_option()` macro [cmake/macros/PackageConfig.cmake:14-32]() creates a unified interface for enabling/disabling packages and integrates with CMake's native dependency system.

The `dtool/Package.cmake` file handles platform detection and sets up the appropriate search paths for dependencies.

Sources: [dtool/Package.cmake:62-175](), [cmake/macros/PackageConfig.cmake]()

## Build Output and Structure

Both build systems produce similar output, but in different locations and formats.

### makepanda Output

makepanda creates a `built/` directory containing:

```
built/
├── bin/           # Executable files
├── etc/           # Configuration files
├── include/       # Header files
├── lib/           # Library files
├── models/        # Built-in models
├── pandac/        # Python support files
└── python/        # Python modules
```

### CMake Output

The CMake output structure depends on the generator, but typically includes:

```
build/
├── bin/           # Executable files
├── include/       # Header files
├── lib/           # Library files
├── panda3d/       # Python modules
└── etc/           # Configuration files
```

After installation (`cmake --install .`), files are placed in standard system locations or a custom prefix.

## Creating Distributable Packages

Both build systems can create distributable packages.

### makepanda Packages

makepanda can create:
- Windows installers (NSIS) [makepanda/installer.nsi]()
- Python wheels [makepanda/makewheel.py]()
- Debian packages (.deb) [makepanda/makepackage.py:116-183]()
- RPM packages (.rpm) [makepanda/makepackage.py:184-277]()
- macOS disk images (.dmg) [makepanda/makepackage.py:278-361]()

Commands:
```bash
# Create an installer
python makepanda/makepanda.py --everything --installer

# Create a wheel
python makepanda/makepanda.py --everything --wheel
```

Sources: [makepanda/makepackage.py](), [makepanda/makewheel.py](), [makepanda/installer.nsi]()

### CMake Packages

The CMake system uses CPack for packaging:

```cmake
# From root CMakeLists.txt
include(CPack)

set(CPACK_PACKAGE_NAME "panda3d")
set(CPACK_PACKAGE_VENDOR "Panda3D")
```

Commands:
```bash
# Create a package (type depends on platform)
cmake --build . --target package

# Create a specific package type
cpack -G DEB
```

## Comparison Table

| Feature | makepanda | CMake |
|---------|-----------|-------|
| Ease of use for simple builds | Very simple | Requires CMake knowledge |
| IDE integration | Limited | Excellent (Visual Studio, Xcode, etc.) |
| Cross-compilation | Built-in support | Via toolchain files |
| Platform coverage | All major platforms | All major platforms |
| Fine-grained control | Good | Excellent |
| Packaging | Built-in | Via CPack |
| Python requirement | Required to build | Optional |
| Documentation | Command-line help | CMake documentation |

Sources: [makepanda/makepanda.py](), [CMakeLists.txt](), [.github/workflows/ci.yml]()

## Integration with CI/CD

Both build systems are tested in Panda3D's continuous integration:

```mermaid
graph TD
    A["GitHub Actions CI"] --> B["makepanda Tests"]
    A --> C["CMake Tests"]
    
    B --> D["Linux makepanda"]
    B --> E["Windows makepanda"]
    B --> F["macOS makepanda"]
    
    C --> G["Linux CMake"]
    C --> H["Windows CMake"]
    C --> I["macOS CMake"]
    
    G --> J["Multiple Python versions"]
    H --> J
    I --> J
    
    J --> K["Run test suite"]
```

The CI configuration [.github/workflows/ci.yml:9-352]() tests various configurations across platforms, ensuring both build systems remain functional.

Sources: [.github/workflows/ci.yml]()

## Conclusion

Panda3D provides two robust build systems that cater to different needs:

- **makepanda** is simpler to use and designed specifically for Panda3D. It's ideal for users who want a straightforward build experience without learning CMake.

- **CMake** provides better integration with industry-standard tools and practices. It's better for users who need IDE integration or are incorporating Panda3D into larger projects.

Both systems can build the complete Panda3D engine with all its components and are actively maintained.

Sources: [makepanda/makepanda.py](), [CMakeLists.txt](), [dtool/Config.cmake](), [dtool/Package.cmake]()

---

