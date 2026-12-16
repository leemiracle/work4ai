<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 2 Build System and Project Setup · fetched 2026-11-12 -->

# Build System and Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .github/workflows/bump_year.yml
- .github/workflows/main.yml
- .github/workflows/website.yml
- CMakeLists.txt
- Docs/GettingStarted.dox
- Docs/Reference.dox
- Docs/Urho3D.dox
- README.md
- Source/CMakeLists.txt
- Source/Extras/CMakeLists.txt
- Source/ThirdParty/.clang-tidy
- Source/ThirdParty/SDL/CMakeLists.txt
- Source/Tools/CMakeLists.txt
- Source/Tools/PackageTool/CMakeLists.txt
- Source/Tools/Urho3DPlayer/CMakeLists.txt
- Source/Urho3D/CMakeLists.txt
- android/launcher-app/CMakeLists.txt
- cmake/Modules/FindReadline.cmake
- cmake/Modules/FindVideoCore.cmake
- cmake/Modules/UrhoCommon.cmake
- licenses/dviglo/LICENSE
- rakefile
- script/.build-options
- script/.env-file
- script/cmake_vs.bat
- script/dockerized.sh

</details>



This page documents Urho3D's build system architecture, project configuration, and setup procedures. It covers how to build the engine from source, configure build options, and integrate Urho3D into your own projects. For information about platform-specific requirements, see [Building](#1).

## Build System Architecture

Urho3D uses CMake as its primary build system tool, with additional support scripts to simplify the build process across different platforms. The build system is designed to be flexible, supporting numerous build options and cross-platform compilation.

```mermaid
flowchart TD
    subgraph "User Interface"
        scripts["Build Scripts (.sh/.bat)"]
        rake["Rake Tasks"]
        direct["Direct CMake Commands"]
    end

    subgraph "Build System Core"
        cmake["CMake Configuration"]
        docker["Dockerized Builds"]
        modules["CMake Modules"]
    end

    subgraph "Platform Targets"
        windows["Windows (VS/MinGW)"]
        macos["macOS/iOS/tvOS (Xcode)"]
        linux["Linux/RPI/ARM"]
        android["Android"]
        web["Web (Emscripten)"]
    end

    scripts --> cmake
    rake --> cmake
    rake --> docker
    direct --> cmake
    docker --> cmake

    cmake --> modules
    cmake --> windows
    cmake --> macos
    cmake --> linux
    cmake --> android
    cmake --> web
```

The build system consists of several key components:

1. **CMake Configuration**: The core build system that handles dependency resolution, compiler configuration, and build file generation
2. **Build Scripts**: Shell scripts and batch files that simplify the CMake invocation
3. **Rake Tasks**: Ruby-based build tasks for high-level build operations
4. **Dockerized Builds**: Container-based builds for cross-platform compilation

Sources: [CMakeLists.txt](), [Source/CMakeLists.txt](), [rakefile](), [script/dockerized.sh]()

## Build Scripts and Command-Line Tools

Urho3D provides several scripts in the `script` directory to simplify the build process. These scripts configure CMake with appropriate settings for different platforms and generators.

| Script Name | Purpose |
|-------------|---------|
| `cmake_generic.sh` / `.bat` | Auto-detect and use default generator |
| `cmake_vs*.bat` | Configure for Visual Studio |
| `cmake_xcode.sh` | Configure for Xcode |
| `cmake_ninja.sh` / `.bat` | Configure for Ninja build system |
| `cmake_eclipse.sh` | Configure for Eclipse CDT |
| `cmake_mingw.bat` | Configure for MinGW toolchain |
| `cmake_rpi.sh` | Configure for Raspberry Pi cross-compilation |
| `cmake_arm.sh` | Configure for generic ARM cross-compilation |

Basic usage:
```
<script-name> /path/to/build-tree [build-options]
```

For example:
```
./script/cmake_generic.sh build -DURHO3D_LUA=1 -DURHO3D_OPENGL=1
```

For cross-platform builds, the `dockerized.sh` script provides a containerized build environment:

```
./script/dockerized.sh linux|mingw|android|rpi|arm|web [command]
```

Sources: [rakefile](), [script/dockerized.sh](), [Docs/GettingStarted.dox:74-97]()

## Rake Build Tasks

The `rakefile` provides high-level tasks for common build operations, which abstract the underlying build commands:

| Task | Description |
|------|-------------|
| `rake cmake` | Invokes CMake to configure and generate build files |
| `rake build` | Builds the project |
| `rake clean` | Cleans the build tree |
| `rake test` | Runs tests |
| `rake doc` | Generates documentation |
| `rake install` | Installs the built artifacts |
| `rake package` | Creates distribution packages |
| `rake new` | Creates a new project based on Urho3D |

The Rake tasks automatically handle environment setup and can be used with the Dockerized build system:

```
./script/dockerized.sh android rake build
```

Sources: [rakefile](), [.github/workflows/main.yml]()

## CMake Structure and Organization

```mermaid
flowchart TD
    root["CMakeLists.txt (Root)"] --> common["UrhoCommon.cmake"]
    root --> source["Source/CMakeLists.txt"]
    
    source --> thirdparty["Source/ThirdParty/CMakeLists.txt"]
    source --> engine["Source/Urho3D/CMakeLists.txt"]
    source --> tools["Source/Tools/CMakeLists.txt"]
    source --> samples["Source/Samples/CMakeLists.txt"]
    source --> extras["Source/Extras/CMakeLists.txt (Optional)"]
    
    engine --> coreSystems["Core Systems\n(Container, Core, etc.)"]
    engine --> graphicsSystems["Graphics Systems\n(Graphics, Renderer, etc.)"]
    engine --> scriptSystems["Scripting Systems\n(AngelScript, Lua, etc.)"]
    engine --> otherSystems["Other Optional Systems\n(Physics, Network, etc.)"]
    
    tools --> assetImporter["AssetImporter"]
    tools --> packageTool["PackageTool"]
    tools --> player["Urho3DPlayer"]
    tools --> other["Other Tools"]
```

The CMake configuration is organized hierarchically:

1. **Root CMakeLists.txt**: Sets up project-wide configuration, includes the UrhoCommon module, and sets SDK install destinations
2. **UrhoCommon.cmake**: Defines common functions, macros, and settings used throughout the build system
3. **Source/CMakeLists.txt**: Configures main components (ThirdParty, Urho3D library, Tools, Samples)
4. **Source/Urho3D/CMakeLists.txt**: Configures the Urho3D engine library with its subsystems
5. **Source/Tools, Samples, Extras**: Configure additional components based on build options

Sources: [CMakeLists.txt](), [Source/CMakeLists.txt](), [Source/Urho3D/CMakeLists.txt](), [Source/Tools/CMakeLists.txt](), [cmake/Modules/UrhoCommon.cmake]()

## Build Options

Urho3D provides numerous build options to customize the engine configuration. Options can be passed to the build scripts or set directly in CMake with `-D` command-line arguments.

### Core Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| URHO3D_LIB_TYPE | STRING | STATIC | Library type (STATIC or SHARED) |
| URHO3D_64BIT | BOOL | * | Enable 64-bit build (default based on compiler) |
| CMAKE_BUILD_TYPE | STRING | Release | Build configuration (Release, RelWithDebInfo, Debug) |
| URHO3D_PCH | BOOL | ON | Enable precompiled headers |
| URHO3D_THREADING | BOOL | ON | Enable multithreading support |

### Feature Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| URHO3D_ANGELSCRIPT | BOOL | ON | Enable AngelScript scripting |
| URHO3D_LUA | BOOL | ON | Enable Lua scripting |
| URHO3D_NETWORK | BOOL | ON | Enable networking support |
| URHO3D_PHYSICS | BOOL | ON | Enable 3D physics (Bullet) |
| URHO3D_PHYSICS2D | BOOL | ON | Enable 2D physics (Box2D) |
| URHO3D_NAVIGATION | BOOL | ON | Enable navigation mesh/crowd system |
| URHO3D_URHO2D | BOOL | ON | Enable 2D graphics components |
| URHO3D_IK | BOOL | ON | Enable inverse kinematics |

### Platform-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| IOS | BOOL | OFF | Configure for iOS platform |
| TVOS | BOOL | OFF | Configure for tvOS platform |
| ANDROID | BOOL | OFF | Configure for Android platform |
| WEB | BOOL | OFF | Configure for Web platform |
| RPI | BOOL | OFF | Configure for Raspberry Pi |
| ARM | BOOL | OFF | Configure for generic ARM |
| URHO3D_OPENGL | BOOL | ON | Enable OpenGL rendering (Windows) |
| URHO3D_D3D11 | BOOL | ON | Enable Direct3D 11 (Windows) |

See [script/.build-options]() for the complete list of available options.

Sources: [script/.build-options](), [Docs/GettingStarted.dox:99-186]()

## Build Process

### Native Build Process

The native build process involves two main steps:

1. **Generation**: Using CMake to generate the build files appropriate for your platform/toolchain
2. **Compilation**: Using the generated build system to compile the code

Example for Unix-like systems:
```bash
# Generate build files
./script/cmake_generic.sh build

# Build the project
cd build && make

# Run tests (optional)
make test

# Install (optional)
make install
```

For IDE-based builds (Visual Studio, Xcode):
1. Generate project files using the appropriate script
2. Open the generated project in the IDE
3. Build using the IDE's build command

Sources: [Docs/GettingStarted.dox:190-227]()

### Cross-Platform Build Process

For cross-platform builds, Urho3D provides a Dockerized build environment:

```bash
# Build for Android
./script/dockerized.sh android rake build

# Build for Web
./script/dockerized.sh web rake build

# Build for Raspberry Pi
./script/dockerized.sh rpi rake build
```

Each platform has specific setup requirements and build considerations:

* **Android**: Uses Gradle wrapper with CMake integration
* **iOS/tvOS**: Uses Xcode project generation with specific toolchain options
* **Web**: Uses Emscripten toolchain with specific memory and optimization settings
* **Raspberry Pi**: Uses cross-compilation toolchain with specific ARM options

Sources: [Docs/GettingStarted.dox:228-286](), [.github/workflows/main.yml]()

## Continuous Integration

Urho3D uses GitHub Actions for continuous integration, testing builds across multiple platforms and configurations:

```mermaid
flowchart TD
    ci["CI/CD Workflow"] --> checkChanges["Check Changes"]
    checkChanges --> |"Source files changed"| matrix["Matrix Build Strategy"]
    
    matrix --> linux["Linux Builds"]
    matrix --> macos["macOS Builds"]
    matrix --> windows["Windows Builds"]
    matrix --> web["Web Builds"]
    matrix --> android["Android Builds"]
    
    subgraph "Per Configuration"
        config["Configuration Matrix\n- Library Type (Shared/Static)\n- Architecture (32/64-bit)\n- Build Type (Debug/Release)\n- Graphics API (OpenGL/D3D11)"]
    end
    
    linux --> config
    macos --> config
    windows --> config
    web --> config
    android --> config
    
    config --> cmake["CMake Configure"]
    cmake --> build["Build Step"]
    build --> test["Test Step"]
    test --> package["Package Step"]
    package --> upload["Upload Artifacts"]
```

The CI system builds and tests many combinations of:
- Platforms (Linux, macOS, Windows, Web, Android)
- Architectures (32-bit, 64-bit)
- Library types (static, shared)
- Build types (debug, release)
- Graphics APIs (OpenGL, D3D11)

Sources: [.github/workflows/main.yml]()

## Project Setup

### Creating a New Project

Urho3D provides a Rake task to scaffold a new project:

```bash
rake new[MyGame,~/projects,false]
```

Arguments:
1. Project name (default: UrhoApp)
2. Parent directory (default: ~/projects)
3. Whether to copy files instead of creating symbolic links (default: false)

The generated project includes:
- CMakeLists.txt with proper Urho3D integration
- Basic directory structure
- Starter code that shows a simple 3D scene

### Integration with Existing Projects

To use Urho3D in an existing CMake project:

1. Find the Urho3D package:
   ```cmake
   # Set URHO3D_HOME if Urho3D is not installed in standard locations
   set(URHO3D_HOME /path/to/urho3d/installation)
   find_package(Urho3D REQUIRED)
   ```

2. Include Urho3D directories and link with the library:
   ```cmake
   include_directories(${URHO3D_INCLUDE_DIRS})
   target_link_libraries(YourTarget ${URHO3D_LIBRARIES})
   ```

3. Setup resources and runtime directory:
   ```cmake
   file(COPY ${URHO3D_RESOURCE_PATH}/CoreData DESTINATION ${CMAKE_RUNTIME_OUTPUT_DIRECTORY})
   ```

Sources: [rakefile:140-163](), [Source/Tools/Urho3DPlayer/CMakeLists.txt]()

## SDK Structure

When Urho3D is built and installed, it creates an SDK structure that can be used by other projects:

```
<install-prefix>/
  ├── include/
  │   └── Urho3D/             # Public headers
  │       ├── Core/           # Core system headers
  │       ├── Graphics/       # Graphics system headers
  │       ├── ...             # Other system headers
  │       └── ThirdParty/     # Third-party library headers
  │
  ├── lib/ or lib64/          # Libraries
  │   └── Urho3D/
  │       ├── libUrho3D.a     # Static library (or .lib on Windows)
  │       └── libUrho3D.so    # Shared library (if built as shared)
  │
  ├── share/
  │   └── Urho3D/
  │       ├── cmake/          # CMake modules for finding and using Urho3D
  │       └── scripts/        # Build scripts
  │
  └── bin/                    # Executables and tools
      ├── Urho3DPlayer        # The player application
      ├── AssetImporter       # Asset importing tool
      └── ...                 # Other tools
```

Sources: [CMakeLists.txt:35-69]()

## Package Generation

Urho3D can generate packages for distribution:

```bash
rake package
```

This creates platform-specific packages (ZIP, TAR.GZ, DEB, RPM) containing:
- Urho3D library (static or shared)
- Header files
- CMake modules
- Tools
- Documentation (if built)

Platform-specific packages include:
- Windows: ZIP files
- macOS/Linux: TAR.GZ files
- Linux: DEB/RPM packages (where applicable)
- Android: AAR library packages

Sources: [CMakeLists.txt:70-159](), [rakefile:124-130]()

---

