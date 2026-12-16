<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 3 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .gitattributes
- .github/workflows/main.yml
- 3rdparty/native_app_glue/android_native_app_glue.c
- 3rdparty/native_app_glue/android_native_app_glue.h
- 3rdparty/stb/LICENSE
- LICENSE
- README.md
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/common/args.h
- makefile
- scripts/bgfx.lua
- scripts/example-common.lua
- scripts/genie.lua
- scripts/geometryc.lua
- scripts/geometryv.lua
- scripts/texturec.lua
- scripts/texturev.lua
- src/amalgamated.cpp

</details>



This page documents the build system used in the bgfx rendering library. It explains how project files are generated, how to build the library for different platforms, and how to customize the build process according to your needs.

## Overview

bgfx uses [GENie](https://github.com/bkaradzic/genie) as its project generator to create platform-specific project files. GENie can generate project files for a variety of IDEs and build systems including Visual Studio, Xcode, and GNU Makefiles. The build system’s configuration is mainly defined using Lua scripts in the `scripts` directory, with the primary configuration script being `scripts/genie.lua`. This script sets up options and targets for the build process [scripts/genie.lua:1-96](), [makefile:38-51]().

## Architecture

The build system is organized around several Lua scripts that define how the various components of the codebase, tools, and examples are built. These scripts control which files are included, compilation flags, platform-specific dependencies, and linking.

### Build Logic Flow

Below is a high-level flow diagram illustrating how bgfx’s build configuration scripts and project generators interact to create platform-native project files and ultimately produce compiled binaries and tools:

```mermaid
flowchart TD
    subgraph "Configuration Scripts"
        genie["scripts/genie.lua"]
        bgfx_lua["scripts/bgfx.lua"]
        tools_lua["Tools scripts\nshaderc.lua, texturec.lua, etc."]
        examples_lua["scripts/example-common.lua"]
    end

    subgraph "GENie Binary"
        genie_bin["genie.exe / genie (binary)"]
    end

    subgraph "Generated Project Files"
        vs["Visual Studio (.sln)"]
        xcode["Xcode (.xcodeproj)"]
        gmake["GNU Makefiles"]
    end

    subgraph "Build Outputs"
        core_lib["bgfx library (static or shared)"]
        tools_bin["Tools binaries (shaderc, texturec, texturev, geometryc, etc.)"]
        examples_bin["Example executables"]
    end

    genie --> genie_bin
    bgfx_lua --> genie_bin
    tools_lua --> genie_bin
    examples_lua --> genie_bin

    genie_bin --> vs
    genie_bin --> xcode
    genie_bin --> gmake

    vs --> core_lib
    vs --> tools_bin
    vs --> examples_bin

    xcode --> core_lib
    xcode --> tools_bin
    xcode --> examples_bin

    gmake --> core_lib
    gmake --> tools_bin
    gmake --> examples_bin
```

Sources: [makefile:28-51](), [scripts/genie.lua:134-160](), [scripts/bgfx.lua:227-235]()

## Dependencies

The bgfx build system depends on two sibling repositories that must be cloned alongside bgfx for a successful build:

- **`bx`**: The foundational base library providing platform abstractions and containing the GENie tool. The GENie binary used to generate projects is located in `bx/tools/bin/` [scripts/genie.lua:171-174]().
- **`bimg`**: An image processing library used for texture decoding and encoding which bgfx depends on [scripts/bgfx.lua:48-49]().

For details on setting these up and how they relate to the bgfx build, see the child page [GENie Project Configuration](#3.1).

Sources: [scripts/genie.lua:165-191](), [scripts/bgfx.lua:97-98]()

## Configuration Options

bgfx’s build can be configured via command-line options passed to GENie, enabling or disabling components as needed. Some commonly used options include:

| Option                | Description                                                  | Code Reference              |
|-----------------------|--------------------------------------------------------------|-----------------------------|
| `--with-tools`         | Build the toolchain components (shaderc, texturec, etc.)     | [scripts/genie.lua:34-36]() |
| `--with-examples`      | Build example applications individually                      | [scripts/genie.lua:44-46]() |
| `--with-combined-examples` | Build all examples merged into a single executable        | [scripts/genie.lua:39-41]() |
| `--with-shared-lib`    | Build bgfx as a shared/dynamic library                       | [scripts/genie.lua:29-31]() |
| `--with-sdl`           | Enable SDL2 integration for entry/examples                   | [scripts/genie.lua:14-16]() |
| `--with-glfw`          | Enable GLFW integration for entry/examples                   | [scripts/genie.lua:19-21]() |
| `--with-amalgamated`   | Use amalgamated single-source-file build                      | [scripts/genie.lua:9-11]()  |
| `--with-profiler`      | Build with internal intrusive profiler enabled               | [scripts/genie.lua:24-26]() |

These options allow fine-grained control over what gets built and how, facilitating builds optimized for particular platforms or use cases.

Sources: [scripts/genie.lua:8-51](), [scripts/bgfx.lua:191-210]()

## Project Generation

Project file generation is typically done via the `makefile` wrapper which invokes GENie with proper parameters and platform-specific toolchain configuration. Alternatively, GENie can be run directly using the binary present in the `bx` repo.

The steps look like this:

```mermaid
sequenceDiagram
    participant User
    participant Makefile as Makefile
    participant GENie
    participant Toolchain as bx/scripts/toolchain.lua
    
    User->>Makefile: make projgen
    Makefile->>GENie: genie [options] [platform/config]
    GENie->>Toolchain: toolchain config(bgfx build dir, third-party dirs)
    Toolchain-->>GENie: Toolchain setup complete
    GENie->>GENie: run scripts/bgfx.lua (and others)
    GENie-->>User: generate .build/projects/ with native project files
```

Sources: [makefile:38-51](), [scripts/genie.lua:193-196](), [scripts/bgfx.lua:227-235]()

## Build Targets

Several key buildable targets are defined within the build system:

- **bgfx library**: The core rendering library, which can be built as a static or shared library. Shared library builds include extra platform linker requirements and defines (`BGFX_SHARED_LIB_BUILD=1`) [scripts/bgfx.lua:42-45]().
- **texturec**: The texture compiler tool, which depends on `bimg` and includes platform-specific linking options (e.g., linking to Cocoa on macOS or system libraries on Windows) [scripts/texturec.lua:6-40]().
- **example-common**: A static library containing shared common code for examples, including utilities like meshoptimizer, ImGui, and platform entry glue [scripts/example-common.lua:23-43]().
- **Tools**: Other tools such as `shaderc`, `geometryc`, and `texturev` follow similar inclusion patterns for building and linking.

The library and tools rely on the `bx` build toolchain and include platform-specific configurations for Linux, Windows, macOS, iOS, Android, etc.

For details on how shaders and assets are built and embedded during compilation, see the child page [Shader and Asset Build Pipeline](#3.2).

Sources: [scripts/bgfx.lua:227-235](), [scripts/texturec.lua:1-34](), [scripts/example-common.lua:23-43]()

## Amalgamated Build

For easier integration with other build systems or to simplify build complexity, bgfx supports an amalgamated build mode. In this mode, all core source files are merged into a single large `.cpp` file, `src/amalgamated.cpp` (or `.mm` on Apple platforms), which is compiled as one unit.

This is controlled by the `--with-amalgamated` option to GENie. If enabled, individual source files are excluded from the project file, preventing multiple symbol definitions [scripts/bgfx.lua:191-210](), [src/amalgamated.cpp:1-29]().

This build approach is common in embedding scenarios or when integrating bgfx into engines without managing large project structures.

Sources: [scripts/genie.lua:9-11](), [scripts/bgfx.lua:191-210](), [src/amalgamated.cpp:1-29]()

## Continuous Integration / Continuous Deployment (CI/CD)

bgfx employs GitHub Actions to perform cross-platform build and test automation. The CI workflow builds bgfx for multiple configurations, including:

- Windows using MSVC 2022 and MinGW (GCC and Clang)
- Linux using GCC and Clang
- macOS using Apple Clang
- Android using Android NDK toolchain
- WebAssembly (Wasm) using Emscripten

The CI runs the makefile targets, which invoke GENie to generate projects and then build via native tools, verifying build health and executable tool versions as a smoke test [.github/workflows/main.yml:12-214]().

Sources: [.github/workflows/main.yml:1-214]()

## Further Reading

More detailed and platform-specific documentation is available in child pages, which cover the following topics:

- **[GENie Project Configuration](#3.1):** A comprehensive explanation of the GENie build scripts (`scripts/genie.lua`, `scripts/bgfx.lua`), how various platforms and IDEs are supported, build options available, handling dependencies like SDL2 or GLFW, and CI/CD pipeline integration.

- **[Shader and Asset Build Pipeline](#3.2):** Documentation on the makefile-driven shader compilation pipeline that converts `.sc` shader files into embedded binary headers, the mechanisms to build assets like textures and geometry, and how these are included in the bgfx library and examples.

These pages provide deeper insights into configuring, extending, and troubleshooting the bgfx build system.

---

This overview should help orient developers to how bgfx builds are generated and managed using GENie and associated Lua scripts, enabling efficient compilation across diverse platforms and toolchains.

Sources:  
[scripts/genie.lua](), [makefile](), [scripts/bgfx.lua](), [scripts/texturec.lua](), [scripts/example-common.lua](), [src/amalgamated.cpp](), [.github/workflows/main.yml]()

---

