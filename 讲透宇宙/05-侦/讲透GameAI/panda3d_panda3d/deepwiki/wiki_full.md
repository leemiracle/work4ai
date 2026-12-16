# Page: Overview

# Overview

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
- direct/src/actor/Actor.py
- direct/src/directbase/CMakeLists.txt
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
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
- panda/src/display/displayRegion.I
- panda/src/display/displayRegion.cxx
- panda/src/display/displayRegion.h
- panda/src/display/graphicsBuffer.cxx
- panda/src/display/graphicsBuffer.h
- panda/src/display/graphicsEngine.I
- panda/src/display/graphicsEngine.cxx
- panda/src/display/graphicsEngine.h
- panda/src/display/graphicsOutput.I
- panda/src/display/graphicsOutput.cxx
- panda/src/display/graphicsOutput.h
- panda/src/display/graphicsStateGuardian.I
- panda/src/display/graphicsStateGuardian.cxx
- panda/src/display/graphicsStateGuardian.h
- panda/src/display/parasiteBuffer.cxx
- panda/src/display/parasiteBuffer.h
- panda/src/display/stereoDisplayRegion.cxx
- panda/src/display/stereoDisplayRegion.h
- panda/src/downloader/CMakeLists.txt
- panda/src/express/CMakeLists.txt
- panda/src/glstuff/glCgShaderContext_src.I
- panda/src/glstuff/glCgShaderContext_src.cxx
- panda/src/glstuff/glCgShaderContext_src.h
- panda/src/glstuff/glGraphicsBuffer_src.I
- panda/src/glstuff/glGraphicsBuffer_src.cxx
- panda/src/glstuff/glGraphicsBuffer_src.h
- panda/src/glstuff/glGraphicsStateGuardian_src.I
- panda/src/glstuff/glGraphicsStateGuardian_src.cxx
- panda/src/glstuff/glGraphicsStateGuardian_src.h
- panda/src/glstuff/glShaderContext_src.I
- panda/src/glstuff/glShaderContext_src.cxx
- panda/src/glstuff/glShaderContext_src.h
- panda/src/glstuff/glmisc_src.cxx
- panda/src/glstuff/glmisc_src.h
- panda/src/gobj/shader.I
- panda/src/gobj/shader.cxx
- panda/src/gobj/shader.h
- panda/src/grutil/CMakeLists.txt
- panda/src/gsgbase/graphicsStateGuardianBase.cxx
- panda/src/gsgbase/graphicsStateGuardianBase.h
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
- tests/display/test_glsl_shader.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py
- tests/showbase/test_PythonUtil.py

</details>



## Purpose and Scope

This document provides a high-level introduction to the Panda3D game engine architecture. It covers the major subsystems, architectural layers, and technologies that comprise the engine. For detailed information about specific subsystems, refer to the dedicated pages: build system ([2](#2)), graphics system ([3](#3)), Python integration ([4](#4)), application framework ([5](#5)), asset management ([6](#6)), deployment ([7](#7)), and configuration ([8](#8)).

## What is Panda3D?

Panda3D is a cross-platform game engine featuring:
- **C++ Core Engine**: High-performance rendering, scene graph, and graphics abstractions
- **Python Bindings**: Automatic wrapper generation via the interrogate tool
- **Application Framework**: High-level Python API (Direct framework) for rapid development
- **Build System**: Dual build paths (makepanda and CMake) for compilation and packaging
- **Cross-Platform Support**: Windows, macOS, Linux, Android, and web (Emscripten)

The engine follows a layered architecture where C++ provides performance-critical functionality and Python provides ease of development and rapid iteration.

## Architectural Layers

```mermaid
graph TB
    subgraph "Application Layer"
        UserApp["User Application<br/>(Python/C++)"]
        ShowBase["ShowBase<br/>direct/src/showbase/ShowBase.py"]
        DirectGUI["DirectGUI Components"]
        Actor["Actor System<br/>direct/src/actor/Actor.py"]
    end
    
    subgraph "Framework Layer"
        TaskMgr["TaskManager<br/>direct/src/task/Task.py"]
        Messenger["Messenger<br/>Event System"]
        Loader["Loader<br/>direct/src/showbase/Loader.py"]
        DistObj["DistributedObject System"]
    end
    
    subgraph "Python-C++ Bridge"
        PyPanda["panda3d.core module<br/>Generated by interrogate"]
        Interrogate["interrogate tool<br/>dtool/src/interrogate/"]
        VFSImporter["VFSImporter<br/>Python import hooks"]
    end
    
    subgraph "C++ Engine Core"
        SceneGraph["PandaNode/NodePath<br/>panda/src/pgraph/"]
        GraphicsEngine["GraphicsEngine<br/>panda/src/display/graphicsEngine"]
        GSG["GraphicsStateGuardian<br/>panda/src/glstuff/glGraphicsStateGuardian"]
        Geom["Geom/GeomVertexData<br/>panda/src/gobj/"]
    end
    
    subgraph "Platform Abstraction"
        GraphicsWindow["GraphicsWindow<br/>panda/src/display/"]
        WinWindow["WinGraphicsWindow<br/>panda/src/windisplay/"]
        X11Window["x11GraphicsWindow<br/>panda/src/x11display/"]
        GLBackend["OpenGL Backend<br/>panda/src/glstuff/"]
    end
    
    subgraph "Foundation"
        dtool["dtool<br/>Types, config, memory<br/>dtool/src/"]
        ConfigVars["Config System<br/>PRC files"]
    end
    
    UserApp --> ShowBase
    ShowBase --> TaskMgr
    ShowBase --> Loader
    ShowBase --> PyPanda
    DirectGUI --> PyPanda
    Actor --> PyPanda
    
    PyPanda --> SceneGraph
    PyPanda --> GraphicsEngine
    
    GraphicsEngine --> GSG
    GSG --> GLBackend
    SceneGraph --> Geom
    
    GraphicsWindow --> WinWindow
    GraphicsWindow --> X11Window
    WinWindow --> GSG
    X11Window --> GSG
    
    GraphicsEngine --> dtool
    SceneGraph --> dtool
    ConfigVars --> dtool
```

**Sources**: [makepanda/makepanda.py:1-335](), [direct/src/showbase/ShowBase.py:1-197](), [panda/src/display/graphicsEngine.cxx:1-68](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:1-90]()

## Core Components

### Build System

The engine provides two build paths:

| Component | Purpose | Location |
|-----------|---------|----------|
| **makepanda** | Legacy Python-based build system with full feature support | [makepanda/makepanda.py]() |
| **CMake** | Modern cross-platform build system | [CMakeLists.txt](), [dtool/Config.cmake]() |
| **interrogate** | C++ to Python wrapper generator | Installed via pip, invoked during build |

The build process compiles C++ source into libraries (`libpanda`, `libpandaexpress`), generates Python bindings, and packages for distribution. See [2](#2) for details.

**Sources**: [makepanda/makepanda.py:1-335](), [CMakeLists.txt:1-19](), [dtool/Config.cmake:1-145]()

### Graphics System

```mermaid
graph LR
    subgraph "Scene Organization"
        NodePath["NodePath API<br/>Python/C++ interface"]
        PandaNode["PandaNode<br/>Scene graph nodes"]
        GeomNode["GeomNode<br/>Renderable geometry"]
    end
    
    subgraph "Rendering Pipeline"
        GEngine["GraphicsEngine<br/>Frame orchestration<br/>panda/src/display/graphicsEngine.cxx"]
        GSG["GraphicsStateGuardian<br/>Backend abstraction<br/>panda/src/display/graphicsStateGuardian"]
        GLGSG["GLGraphicsStateGuardian<br/>OpenGL implementation<br/>panda/src/glstuff/glGraphicsStateGuardian_src"]
    end
    
    subgraph "Graphics Objects"
        Geom["Geom<br/>Vertex + primitive data<br/>panda/src/gobj/geom"]
        Texture["Texture<br/>Image data<br/>panda/src/gobj/texture"]
        Shader["Shader<br/>GLSL/Cg programs<br/>panda/src/gobj/shader"]
    end
    
    subgraph "Platform"
        GraphicsWindow["GraphicsWindow<br/>OS integration"]
        GLWindow["Platform-specific<br/>Win/X11/Cocoa"]
    end
    
    NodePath --> PandaNode
    PandaNode --> GeomNode
    GeomNode --> Geom
    GeomNode --> Texture
    GeomNode --> Shader
    
    GEngine --> GSG
    GSG --> GLGSG
    GLGSG --> GPU["GPU Hardware"]
    
    GraphicsWindow --> GLWindow
    GLWindow --> GLGSG
```

The graphics system manages rendering through:
- **Scene Graph**: Hierarchical `PandaNode` structure manipulated via `NodePath`
- **Graphics Engine**: `GraphicsEngine` orchestrates frame rendering across multiple windows
- **State Guardian**: `GraphicsStateGuardian` abstracts graphics API (OpenGL, DirectX)
- **Platform Windows**: OS-specific window implementations

See [3](#3) for graphics system details.

**Sources**: [panda/src/display/graphicsEngine.cxx:1-68](), [panda/src/display/graphicsStateGuardian.cxx:1-163](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:1-90]()

### Python Integration

```mermaid
graph TB
    subgraph "Source Code"
        CppHeaders["C++ Headers<br/>panda/**/*.h"]
    end
    
    subgraph "Build Time"
        Interrogate["interrogate<br/>Parses C++ headers<br/>dtool/src/interrogate/"]
        InterrogateModule["interrogate_module<br/>Generates module code"]
        Compiler["C++ Compiler"]
    end
    
    subgraph "Runtime"
        PyModule["panda3d.core<br/>Python extension module"]
        DtoolPy["Dtool_PyTypedObject<br/>dtool/src/interrogatedb/py_panda.h"]
        CppClasses["C++ Classes<br/>Wrapped instances"]
    end
    
    CppHeaders --> Interrogate
    Interrogate --> |"Generates .in files"| InterrogateModule
    InterrogateModule --> |"Generates _igate.cxx"| Compiler
    Compiler --> PyModule
    
    PyModule --> DtoolPy
    DtoolPy --> CppClasses
```

The `interrogate` tool:
1. Parses C++ header files to extract class definitions, methods, and properties
2. Generates wrapper code (`*_igate.cxx`) that bridges Python and C++
3. Creates Python extension modules (e.g., `panda3d.core`)

The `Dtool_PyTypedObject` system provides type mapping and method dispatch between Python and C++. See [4](#4) for Python integration details.

**Sources**: [dtool/src/interrogate/](), [dtool/src/interrogatedb/py_panda.h](), [makepanda/makepanda.py:565-622]()

### Application Framework

The Direct framework provides high-level abstractions:

| Component | Purpose | Location |
|-----------|---------|----------|
| **ShowBase** | Application initialization, window management, scene graph setup | [direct/src/showbase/ShowBase.py]() |
| **TaskManager** | Main loop, periodic task scheduling | [direct/src/task/Task.py]() |
| **Messenger** | Publish-subscribe event system | direct/src/showbase/Messenger.py |
| **Loader** | Asynchronous asset loading | [direct/src/showbase/Loader.py]() |
| **Actor** | Animated character system | [direct/src/actor/Actor.py]() |
| **DirectGUI** | 2D user interface widgets | direct/src/gui/ |

A typical application inherits from `ShowBase` or instantiates it directly:

```python
from direct.showbase.ShowBase import ShowBase

class MyApp(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)
        # ShowBase initializes window, scene graphs, managers
```

See [5](#5) for application framework details.

**Sources**: [direct/src/showbase/ShowBase.py:1-512](), [direct/src/task/Task.py:1-25](), [direct/src/actor/Actor.py:1-68]()

## Technology Stack

### Languages and Tools

| Technology | Usage |
|------------|-------|
| **C++** | Engine core, performance-critical systems |
| **Python** | Application layer, tools, build scripts |
| **CMake** | Cross-platform build configuration |
| **OpenGL** | Primary rendering backend (Desktop: 2.0+, ES: 1.0/2.0/3.0) |
| **DirectX 9** | Windows rendering backend |
| **GLSL/Cg** | Shader languages |
| **Bison/Flex** | Parser generation for interrogate |

**Sources**: [dtool/Config.cmake:1-145](), [panda/src/glstuff/]()

### Platform Support

```mermaid
graph TB
    subgraph "Desktop Platforms"
        Windows["Windows<br/>MSVC 2017+<br/>panda/src/windisplay/"]
        Linux["Linux<br/>GCC/Clang<br/>panda/src/x11display/"]
        macOS["macOS<br/>Clang<br/>panda/src/cocoadisplay/"]
    end
    
    subgraph "Mobile/Embedded"
        Android["Android<br/>NDK<br/>Target via --target android"]
        Emscripten["Web/Emscripten<br/>WebGL<br/>Via emcc toolchain"]
    end
    
    subgraph "Build System Support"
        Makepanda["makepanda.py<br/>Python build script"]
        CMakeBuild["CMake<br/>Modern build system"]
    end
    
    Makepanda --> Windows
    Makepanda --> Linux
    Makepanda --> macOS
    Makepanda --> Android
    
    CMakeBuild --> Windows
    CMakeBuild --> Linux
    CMakeBuild --> macOS
    CMakeBuild --> Emscripten
```

Platform-specific code is isolated in separate directories with abstract base classes providing uniform interfaces. The `GraphicsWindow`, `GraphicsStateGuardian`, and `GraphicsPipe` classes have platform-specific implementations.

**Sources**: [makepanda/makepanda.py:559-563](), [panda/src/windisplay/](), [panda/src/x11display/](), [panda/src/cocoadisplay/]()

## Data Flow: From Assets to Screen

```mermaid
graph LR
    subgraph "Asset Files"
        EggFile[".egg Model File"]
        TextureFile[".png/.jpg Texture"]
        ShaderFile[".glsl Shader"]
    end
    
    subgraph "Loading"
        Loader["Loader.loadModel<br/>direct/src/showbase/Loader.py"]
        EggLoader["EggLoader<br/>panda/src/egg2pg/eggLoader"]
        TexturePool["TexturePool<br/>panda/src/gobj/texturePool"]
    end
    
    subgraph "Scene Graph"
        NodePath["NodePath<br/>Scene hierarchy"]
        GeomNode["GeomNode<br/>Renderable geometry"]
        Geom["Geom<br/>Vertex data"]
    end
    
    subgraph "Rendering"
        GEngine["GraphicsEngine<br/>Per-frame processing"]
        CullTraverser["CullTraverser<br/>Visibility testing"]
        GSG["GSG.draw_geom<br/>Issue GPU commands"]
        GPU["GPU Execution"]
    end
    
    EggFile --> Loader
    TextureFile --> Loader
    ShaderFile --> Loader
    
    Loader --> EggLoader
    Loader --> TexturePool
    
    EggLoader --> GeomNode
    TexturePool --> GeomNode
    
    GeomNode --> NodePath
    GeomNode --> Geom
    
    NodePath --> GEngine
    GEngine --> CullTraverser
    CullTraverser --> GSG
    GSG --> GPU
```

**Asset Pipeline Flow**:
1. **Load**: `Loader` reads files from disk or VFS
2. **Convert**: Format-specific loaders (e.g., `EggLoader`) convert to internal structures
3. **Scene Graph**: Assets become `PandaNode` instances organized hierarchically
4. **Cull**: `CullTraverser` tests visibility, produces drawable list
5. **Draw**: `GraphicsStateGuardian` issues GPU commands
6. **Display**: Platform window presents framebuffer

See [6](#6) for asset management details.

**Sources**: [direct/src/showbase/Loader.py:1-6](), [panda/src/egg2pg/eggLoader.cxx](), [panda/src/display/graphicsEngine.cxx:1-68]()

## Distribution and Deployment

Panda3D applications can be distributed in multiple ways:

| Method | Tool | Output | Use Case |
|--------|------|--------|----------|
| **Wheel** | makewheel.py | `.whl` file | pip-installable Python package |
| **Installer** | makepackage.py | `.exe`, `.dmg`, `.deb`, `.rpm` | End-user installation |
| **Frozen App** | FreezeTool.py | Standalone executable | Distributable application |
| **Mobile** | makepanda + NDK | `.apk`, `.aab` | Android deployment |

The `deploy-stub` executable ([pandatool/src/deploy-stub/deploy-stub.c]()) provides a frozen Python interpreter for standalone applications.

See [7](#7) for deployment details.

**Sources**: [makepanda/makewheel.py:1-76](), [makepanda/makepackage.py:1-16](), [direct/src/dist/FreezeTool.py](), [pandatool/src/deploy-stub/deploy-stub.c:1-2]()

## Configuration System

Runtime behavior is controlled via PRC (Panda Runtime Configuration) files:

```mermaid
graph LR
    subgraph "Configuration Sources"
        PrcFiles[".prc Files<br/>Config variables"]
        EnvVars["Environment Variables<br/>PANDA_PRC_DIR"]
        CodeOverrides["Runtime Overrides<br/>ConfigVariable API"]
    end
    
    subgraph "Configuration System"
        ConfigPageMgr["ConfigPageManager<br/>Loads and merges config"]
        ConfigVar["ConfigVariable*<br/>Type-safe accessors"]
    end
    
    subgraph "Engine Systems"
        Graphics["Graphics Settings"]
        Audio["Audio Settings"]
        Display["Display/Window"]
        Performance["Performance Tuning"]
    end
    
    PrcFiles --> ConfigPageMgr
    EnvVars --> ConfigPageMgr
    CodeOverrides --> ConfigVar
    
    ConfigPageMgr --> ConfigVar
    ConfigVar --> Graphics
    ConfigVar --> Audio
    ConfigVar --> Display
    ConfigVar --> Performance
```

Common configuration points:
- `window-type`: Window mode (onscreen/offscreen/none)
- `audio-library-name`: Audio backend selection
- `gl-version`: Required OpenGL version
- `model-path`: Asset search paths

See [8](#8) for configuration details.

**Sources**: [dtool/Config.cmake:70-145](), [panda/src/display/graphicsStateGuardian.cxx:150-163]()

## Key File Locations

| System | Primary Location |
|--------|------------------|
| **Build Scripts** | [makepanda/](), [CMakeLists.txt]() |
| **C++ Core** | [panda/src/]() |
| **Python Framework** | [direct/src/]() |
| **Tools** | [pandatool/src/]() |
| **Foundation** | [dtool/src/]() |
| **Configuration** | [dtool/Config.cmake](), [dtool/LocalSetup.cmake]() |

The codebase follows a modular structure where each `src/` subdirectory represents a component library. The build system compiles these into either many small libraries or consolidated "metalibs" depending on the `BUILD_METALIBS` configuration.

**Sources**: [panda/CMakeLists.txt:1-36](), [makepanda/makepanda.py:1-335](), [dtool/Config.cmake:1-60]()

---

# Page: Build System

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

# Page: makepanda Build System

# makepanda Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- makepanda/installer.nsi
- makepanda/installpanda.py
- makepanda/makepackage.py
- makepanda/makepanda.py
- makepanda/makepandacore.py
- makepanda/makewheel.py
- makepanda/pstats.desktop
- pandatool/src/deploy-stub/deploy-stub.c
- samples/asteroids/requirements.txt
- samples/asteroids/setup.py
- tests/build_samples.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py

</details>



The makepanda build system is a custom Python-based build system for compiling Panda3D from source code. It provides a streamlined way to configure, build, and package Panda3D across multiple platforms, including Windows, macOS, Linux, FreeBSD, and Android. This system exists alongside the CMake build system (see [CMake Build Configuration](#2.2)) as an alternative method for building Panda3D.

## Architecture Overview

Makepanda consists of several Python modules working together to handle different aspects of the build process:

```mermaid
flowchart TD
    subgraph "Core Components"
        makepanda["makepanda.py\n(Main entry point)"]
        makepandacore["makepandacore.py\n(Shared utilities)"]
        makewheel["makewheel.py\n(Wheel creation)"]
        makepackage["makepackage.py\n(Installer creation)"]
        installpanda["installpanda.py\n(System installation)"]
    end
    
    makepanda --> makepandacore
    makepanda -- "build & package" --> makewheel
    makepanda -- "build & package" --> makepackage
    makepanda -- "system install" --> installpanda
    
    subgraph "Build Process"
        parseOpts["Parse Options"]
        detectPlatform["Detect Platform/Arch"]
        locateSDKs["Locate SDKs"]
        buildEnv["Setup Build Environment"]
        configLibs["Configure External Libraries"]
        compile["Compile Code"]
        bindPython["Generate Python Bindings"]
        package["Create Packages"]
    end
    
    makepanda --> parseOpts
    parseOpts --> detectPlatform
    detectPlatform --> locateSDKs
    locateSDKs --> buildEnv
    buildEnv --> configLibs
    configLibs --> compile
    compile --> bindPython
    bindPython --> package
```

Sources: [makepanda/makepanda.py:1-496](), [makepanda/makepandacore.py:1-200]()

## Command-Line Options

Makepanda provides numerous command-line options to control the build process. The most commonly used options include:

| Option | Description |
|--------|-------------|
| `--help` | Print help message |
| `--verbose` | Print more information during build |
| `--everything` | Enable all third-party packages |
| `--optimize X` | Set optimization level (1-4) |
| `--installer` | Build an installer package |
| `--wheel` | Build a pip-installable wheel |
| `--threads N` | Use multithreaded build (specify thread count) |
| `--version X` | Set Panda3D version number |
| `--outputdir X` | Specify output directory (default: built) |
| `--use-X` / `--no-X` | Enable/disable specific package X |

Sources: [makepanda/makepanda.py:122-166]()

## Build Process Flow

The build process involves several stages, from parsing arguments to creating the final packages:

```mermaid
flowchart TD
    start["makepanda.py"] --> parseArgs["Parse Arguments\nparseopts()"]
    parseArgs --> loadCache["Load Dependency Cache\nLoadDependencyCache()"]
    loadCache --> makeTree["Make Build Tree\nMakeBuildTree()"]
    makeTree --> locateSDKs["Locate SDKs\nSdkLocateDirectX()\nSdkLocateMacOSX()\nSdkLocatePython()\nSdkLocateWindows()"]
    locateSDKs --> setupEnv["Setup Build Environment\nSetupBuildEnvironment()"]
    setupEnv --> configInc["Configure Include Directories\nIncDirectory()"]
    configInc --> configLib["Configure Library Directories\nLibDirectory()"]
    configLib --> compile["Compile Source Files"]
    compile --> genBindings["Generate Python Bindings"]
    genBindings --> createPackage{"Create Package?"}
    createPackage -- "wheel" --> makeWheel["makewheel.py"]
    createPackage -- "installer" --> makePackage["makepackage.py"]
    createPackage -- "no" --> done["Done"]
    makeWheel --> done
    makePackage --> done
```

Sources: [makepanda/makepanda.py:510-535](), [makepanda/makepanda.py:577-617]()

## SDK & Dependency Management

Makepanda automatically locates and configures various SDKs needed for the build, including:

- DirectX SDK
- Windows SDK
- Python
- macOS frameworks
- Android NDK
- Third-party libraries

The system automatically selects appropriate dependency paths based on the platform and enabled packages.

Sources: [makepanda/makepanda.py:529-540]()

## Dependency Tracking System

One of makepanda's key features is its dependency tracking system, which determines which files need to be rebuilt:

```mermaid
flowchart TD
    build["Build File"] --> checkDep["Check Dependencies\nNeedsBuild()"]
    checkDep --> needsBuild{"Needs Rebuild?"}
    needsBuild -- "Yes" --> buildTarget["Build Target"]
    needsBuild -- "No" --> skipBuild["Skip Build"]
    
    buildTarget --> updateCache["Update Cache\nJustBuilt()"]
    skipBuild --> finish["Finish"]
    updateCache --> finish
    
    subgraph "Dependency Caches"
        timeCache["Timestamp Cache\nTIMESTAMPCACHE"]
        builtCache["Built From Cache\nBUILTFROMCACHE"]
        cxxCache["C++ Include Cache\nCXXINCLUDECACHE"]
    end
    
    checkDep -.-> timeCache
    checkDep -.-> builtCache
    checkDep -.-> cxxCache
    updateCache -.-> timeCache
    updateCache -.-> builtCache
```

The dependency tracking system works by:
1. Keeping a cache of file timestamps
2. Tracking which files depend on which other files
3. Recording when files are built and what their dependencies were
4. Comparing current file states with cached states to determine if a rebuild is needed

Sources: [makepanda/makepandacore.py:763-837](), [makepanda/makepandacore.py:859-888](), [makepanda/makepandacore.py:926-948]()

## Package Management

Makepanda lets you selectively enable or disable various packages and features using the `--use-X` and `--no-X` options. The available packages are grouped into categories:

```mermaid
flowchart TD
    pkgList["Package List"] --> gfx["Graphics\nGL, GLES, GLES2, TINYDISPLAY, NVIDIACG"]
    pkgList --> audio["Audio\nOPENAL, FMODEX, VORBIS, OPUS, FFMPEG"]
    pkgList --> physics["Physics\nODE, BULLET, PANDAPHYSICS"]
    pkgList --> formats["File Formats\nZLIB, PNG, JPEG, TIFF, OPENEXR, FCOLLADA, ASSIMP, EGG"]
    pkgList --> text["Text\nFREETYPE, HARFBUZZ"]
    pkgList --> platform["Platform\nX11, COCOA, GTK3"]
    pkgList --> tools["Tools\nPANDATOOL, PVIEW, DEPLOYTOOLS"]
```

The enabled packages determine which libraries and functionality will be included in your build.

Sources: [makepanda/makepanda.py:80-105]()

## Platform-Specific Support

Makepanda includes specialized handling for different platforms:

### Windows
- Supports Visual Studio 2017/2019/2022
- Creates NSIS installers
- Handles DirectX integration

### macOS
- Can build universal binaries with `--universal`
- Creates DMG installers
- Supports different minimum macOS versions

### Linux/FreeBSD
- Creates DEB/RPM packages on Linux
- Creates PKG packages on FreeBSD
- Handles ELF library dependencies

### Android
- Cross-compilation support with NDK
- Specialized ABI handling

Sources: [makepanda/makepanda.py:315-470](), [makepanda/makepackage.py:131-192]()

## Output Structure

The build system creates a structured output directory (default: `built`) with the following organization:

| Directory | Contents |
|-----------|----------|
| `bin/` | Executable binaries and DLLs |
| `include/` | C++ header files |
| `lib/` | Library files (.lib, .a, .so) |
| `panda3d/` | Python modules and extensions |
| `etc/` | Config files (Config.prc, etc.) |
| `models/` | Model files |
| `pandac/` | Support files for Python bindings |

Sources: [makepanda/installpanda.py:194-206]()

## Package Creation

Makepanda can create several types of packages:

### Python Wheels
- `--wheel` option activates this
- Uses `makewheel.py` to create a pip-installable .whl file
- Handles library dependencies and Python extensions

### Platform Installers
- `--installer` option activates this
- Windows: NSIS installers
- macOS: DMG packages
- Linux: DEB/RPM packages 
- FreeBSD: PKG packages

### Direct Installation
- `installpanda.py` can directly install to the system
- Primarily for Linux/FreeBSD

Sources: [makepanda/makewheel.py:637-708](), [makepanda/makepackage.py:131-250](), [makepanda/installpanda.py:180-292]()

## Common Usage Examples

### Basic build with all components:
```bash
python makepanda/makepanda.py --everything
```

### Build with specific optimization level:
```bash
python makepanda/makepanda.py --everything --optimize 3
```

### Build a pip-installable wheel:
```bash
python makepanda/makepanda.py --everything --wheel
```

### Build a Windows installer:
```bash
python makepanda/makepanda.py --everything --installer --msvc-version=14.3 --windows-sdk=10
```

### Build with multi-threading:
```bash
python makepanda/makepanda.py --everything --threads=4
```

Sources: [README.md:71-78](), [README.md:100-104]()

## Extending makepanda

While makepanda doesn't have a formal plugin system, it can be extended by:

1. Adding new third-party libraries to the PkgListSet in makepanda.py
2. Creating custom build scripts that call makepanda with specific options
3. Modifying the build system files directly if necessary

Sources: [makepanda/makepanda.py:80-105]()

## Conclusion

The makepanda build system provides a flexible and user-friendly way to build Panda3D from source, with support for various platforms, package configurations, and output formats. While it offers an alternative to the CMake build system, both approaches can produce fully functional Panda3D installations.

---

# Page: CMake Build Configuration

# CMake Build Configuration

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

</details>



This page documents the CMake build configuration system for Panda3D, including how configuration options are defined, how component libraries and metalibs are structured, and how third-party package dependencies are discovered and configured.

For information about the makepanda build system (the alternative build approach), see [makepanda Build System](#2.1). For information about using CMake to build the interrogate tool that generates Python bindings, see [Interrogate System](#4.1).

## Purpose and Scope

The CMake build system provides a modern, cross-platform approach to building Panda3D. This document covers:

- **Configuration Options**: PRC system settings, optional features, debugging flags, and memory allocators defined in [dtool/Config.cmake]()
- **Component Libraries**: The modular library structure where functionality is split into small libraries
- **Metalibs**: Aggregated libraries that bundle multiple component libraries together
- **Package Discovery**: How third-party dependencies (OpenGL, Python, audio libraries, etc.) are found and configured
- **Build Output Structure**: Where compiled artifacts are placed in the build directory

## Configuration Flow

The CMake configuration process follows a specific order to set up the build environment:

```mermaid
graph TD
    Root["CMakeLists.txt:1-201<br/>Root CMakeLists"]
    CompilerFlags["CompilerFlags.cmake:1-243<br/>Set compiler flags, output dirs"]
    PackageCMake["Package.cmake:1-924<br/>Discover packages"]
    ConfigCMake["Config.cmake:1-686<br/>Define configuration options"]
    LocalSetup["LocalSetup.cmake:1-237<br/>Generate dtool_config.h"]
    
    SubdirDtool["dtool/CMakeLists.txt"]
    SubdirPanda["panda/CMakeLists.txt"]
    SubdirDirect["direct/CMakeLists.txt"]
    
    Root -->|"include(dtool/CompilerFlags.cmake)"| CompilerFlags
    Root -->|"include(dtool/Package.cmake)"| PackageCMake
    Root -->|"include(dtool/Config.cmake)"| ConfigCMake
    Root -->|"add_subdirectory(dtool)"| SubdirDtool
    
    SubdirDtool -->|"include(LocalSetup.cmake)"| LocalSetup
    LocalSetup -->|"configure_file()"| dtoolconfig["dtool_config.h"]
    
    Root -->|"add_subdirectory(panda)"| SubdirPanda
    Root -->|"add_subdirectory(direct)"| SubdirDirect
    
    ConfigCMake -.->|"defines options"| LocalSetup
    PackageCMake -.->|"finds dependencies"| LocalSetup
```

**Sources**: [CMakeLists.txt:1-201](), [dtool/CompilerFlags.cmake:1-243](), [dtool/Package.cmake:1-924](), [dtool/Config.cmake:1-686](), [dtool/LocalSetup.cmake:1-237]()

## Configuration Options System

Panda3D uses a sophisticated configuration system defined primarily in `dtool/Config.cmake`. Options are organized into several categories:

### Build Type and Linking

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `BUILD_SHARED_LIBS` | Boolean | ON (OFF for Emscripten/WASI) | Build shared libraries vs static |
| `BUILD_METALIBS` | Boolean | ON | Bundle component libraries into metalibs |
| `CMAKE_BUILD_TYPE` | String | Standard | Build configuration: Standard, Release, RelWithDebInfo, Debug, MinSizeRel, Coverage |

**Sources**: [dtool/Config.cmake:32-47](), [CMakeLists.txt:14-23]()

### PRC Configuration System

The PRC (Panda Runtime Configuration) system controls runtime behavior through `.prc` files. These settings are compiled into the engine:

| Variable | Default | Description |
|----------|---------|-------------|
| `DEFAULT_PRC_DIR` | `<auto>etc` (Unix: `<auto>etc/panda3d`) | Default directory for Config.prc files |
| `PRC_DIR_ENVVARS` | `PANDA_PRC_DIR` | Environment variable for PRC directory |
| `PRC_PATH_ENVVARS` | `PANDA_PRC_PATH` | Environment variable for PRC search path |
| `PRC_PATTERNS` | `*.prc` | Filename patterns to search for |
| `PRC_ENCRYPTED_PATTERNS` | `*.prc.pe` | Encrypted PRC file patterns |
| `PRC_ENCRYPTION_KEY` | Empty | Encryption key for encrypted PRC files |

**Sources**: [dtool/Config.cmake:70-214]()

### Interrogate Configuration

Interrogate generates Python bindings from C++ code:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `INTERROGATE_PYTHON_INTERFACE` | Boolean | ON (if `HAVE_PYTHON`) | Generate Python bindings |
| `INTERROGATE_C_INTERFACE` | Boolean | OFF | Generate C bindings |
| `BUILD_INTERROGATE` | Boolean | Auto | Build interrogate from source or use installed |
| `INTERROGATE_OPTIONS` | String | `-fnames -string -refcount -assert` | Options passed to interrogate |
| `INTERROGATE_VERBOSE` | Boolean | OFF | Enable verbose interrogate output |

**Sources**: [dtool/Config.cmake:221-317]()

### Debugging and Profiling Options

Per-configuration options that can vary by build type:

| Option | Default Configs | Description |
|--------|----------------|-------------|
| `DO_MEMORY_USAGE` | Debug, Standard | Track memory usage for debugging |
| `DO_COLLISION_RECORDING` | Debug, Standard | Enable collision system debugging |
| `DO_PSTATS` | Debug, Standard | Enable PStats performance profiling |
| `DO_DCAST` | Debug, Standard | Add safe typecast checking (significant overhead) |
| `SIMULATE_NETWORK_DELAY` | Debug | Support min-lag/max-lag variables |
| `NOTIFY_DEBUG` | Debug, Standard | Include debug/spam notify messages |
| `PRC_SAVE_DESCRIPTIONS` | Debug, Standard | Save ConfigVariable descriptions |

**Sources**: [dtool/Config.cmake:323-356]()

### Memory Allocation Options

| Option | Type | Description |
|--------|------|-------------|
| `USE_MEMORY_MIMALLOC` | Boolean | Use mimalloc allocator (recommended on Windows) |
| `USE_MEMORY_DLMALLOC` | Boolean | Use dlmalloc alternative allocator |
| `USE_MEMORY_PTMALLOC2` | Boolean | Use ptmalloc2 alternative allocator |
| `MEMORY_HOOK_DO_ALIGN` | Boolean | Force 16-byte alignment with system malloc |
| `USE_DELETED_CHAIN` | Boolean | Fast memory reuse for frequently created objects |

**Sources**: [dtool/Config.cmake:360-426]()

### Optional Features

| Option | Default | Description |
|--------|---------|-------------|
| `WANT_NATIVE_NET` | ON | Build low-level native network implementation |
| `HAVE_NET` | ON | Build high-level network interface |
| `HAVE_EGG` | ON | Build egg model loader |
| `HAVE_AUDIO` | ON | Build audio interface |
| `USE_PANDAFILESTREAM` | ON | Enable PandaFileStream implementation |
| `COMPILE_IN_DEFAULT_FONT` | ON | Compile in default font |
| `STDFLOAT_DOUBLE` | OFF | Use double precision for most values |
| `DO_PIPELINING` | ON | Compile with pipelined rendering |
| `SUPPORT_FIXED_FUNCTION` | ON | Support fixed-function OpenGL pipeline |
| `SUPPORT_IMMEDIATE_MODE` | OFF | Support immediate-mode OpenGL |

**Sources**: [dtool/Config.cmake:570-686]()

### OpenGL Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `MIN_GL_VERSION` | `1 1` | Minimum OpenGL version (major minor, space-separated) |
| `HAVE_GLX` | Auto (ON if X11+OpenGL) | Enable GLX support |
| `HAVE_WGL` | Auto (ON if Windows+OpenGL) | Enable WGL support |
| `HAVE_COCOA` | Auto (ON if macOS) | Enable Cocoa support |
| `LINK_IN_GLXGETPROCADDRESS` | OFF | Link against glXGetProcAddress |

**Sources**: [dtool/Config.cmake:489-565]()

## Package Discovery System

Panda3D uses a custom package discovery system that wraps CMake's `find_package()` functionality. All discovered packages are exposed as `PKG::PACKAGENAME` imported targets.

```mermaid
graph TB
    FindPackage["find_package(OpenSSL)<br/>CMake standard discovery"]
    PackageOption["package_option(OpenSSL)<br/>PackageConfig.cmake:70-231"]
    PKGTarget["PKG::OPENSSL<br/>INTERFACE IMPORTED target"]
    UserCode["target_link_libraries(mylib PKG::OPENSSL)"]
    
    FindPackage -->|"Sets OpenSSL_FOUND<br/>OpenSSL_INCLUDE_DIRS<br/>OpenSSL_LIBRARIES"| PackageOption
    PackageOption -->|"Creates HAVE_OPENSSL option<br/>Creates imported target"| PKGTarget
    PKGTarget --> UserCode
    
    ThirdpartyDir["THIRDPARTY_DIRECTORY<br/>Optional makepanda-style dir"]
    ThirdpartyDir -.->|"Sets PackageName_ROOT"| FindPackage
    
    style PKGTarget fill:#f9f9f9
```

**Sources**: [cmake/macros/PackageConfig.cmake:1-504](), [dtool/Package.cmake:1-924]()

### Package Option Function

The `package_option()` function in [cmake/macros/PackageConfig.cmake:70-231]() creates configuration options for third-party packages:

**Syntax**:
```cmake
package_option(PackageName "Description"
               [DEFAULT ON|OFF]
               [FOUND_AS CMakeFindName]
               [IMPORTED_AS Target::Name]
               [LICENSE "license"])
```

**Behavior**:
1. Creates a `HAVE_PACKAGENAME` CMake option (visible in cmake-gui)
2. Creates a `PKG::PACKAGENAME` INTERFACE IMPORTED target
3. Handles include directories and libraries (hiding them from interrogate)
4. Validates that enabled packages are actually found
5. Checks license compatibility for distribution builds

### Major Package Categories

The following table shows key third-party packages and their configuration:

| Package | CMake Find Name | Description |
|---------|----------------|-------------|
| **Core Dependencies** |
| `PYTHON` | Python | Python interpreter and development libraries |
| `OPENSSL` | OpenSSL | SSL/TLS and cryptography |
| `ZLIB` | ZLIB | Compression library |
| **Image Formats** |
| `JPEG` | JPEG | JPEG image loading |
| `PNG` | PNG | PNG image loading |
| `TIFF` | TIFF | TIFF image loading |
| `OPENEXR` | OpenEXR | OpenEXR HDR image loading |
| `SQUISH` | LibSquish | DXT texture compression |
| **Math & Physics** |
| `EIGEN` | Eigen3 | Linear algebra with SSE2 support |
| `FFTW` | FFTW3 | Fast Fourier Transform for animation compression |
| `BULLET` | Bullet | Bullet physics engine |
| `ODE` | ODE | Open Dynamics Engine |
| **Audio & Video** |
| `FFMPEG` | FFMPEG | Audio/video decoding |
| `VORBIS` | VorbisFile | Ogg Vorbis audio |
| `OPUS` | OpusFile | Opus audio |
| `OPENAL` | OpenAL | OpenAL audio output |
| `FMODEX` | FMODEx | FMOD Ex audio (non-free) |
| **Rendering** |
| `GL` | OpenGL | OpenGL rendering |
| `GLES1` | OpenGLES1 | OpenGL ES 1.x |
| `GLES2` | OpenGLES2 | OpenGL ES 2.x |
| `DX9` | Direct3D9 | Direct3D 9 |
| `CG` | Cg | Nvidia Cg shaders |
| **Platform** |
| `X11` | X11 | X11 windowing (Linux) |
| `EGL` | EGL | EGL context management |
| `THREADS` | Threads | Threading support |

**Sources**: [dtool/Package.cmake:178-924](), [dtool/Config.cmake:476-686]()

### Thirdparty Directory

The `THIRDPARTY_DIRECTORY` variable points to a makepanda-style thirdparty directory structure:

```
thirdparty/
├── win-libs-vc14-x64/     # Windows 64-bit
│   ├── openssl/
│   ├── freetype/
│   ├── png/
│   └── ...
├── linux-libs-x64/        # Linux 64-bit
├── darwin-libs-a/         # macOS
└── ...
```

When set, Panda3D will prioritize packages from this directory over system packages by setting `PackageName_ROOT` variables.

**Sources**: [dtool/Package.cmake:1-150]()

## Component Libraries and Metalibs

Panda3D uses a two-tier library architecture:

### Component Libraries

Component libraries are small, focused libraries that implement specific functionality. They are created using `add_component_library()`:

**Syntax**:
```cmake
add_component_library(p3express SYMBOL BUILDING_PANDA_EXPRESS
  ${P3EXPRESS_HEADERS} ${P3EXPRESS_SOURCES})
```

**Properties**:
- When `BUILD_METALIBS=ON`: Built as `OBJECT` libraries (just compiled object files)
- When `BUILD_METALIBS=OFF`: Built as regular `SHARED` or `STATIC` libraries
- Each has an init function called when the containing metalib initializes
- Compile definitions propagate to consumers via `INTERFACE_COMPILE_DEFINITIONS`

**Sources**: [cmake/macros/BuildMetalib.cmake:8-125]()

### Metalibs

Metalibs bundle multiple component libraries into a single shared library. This reduces the number of library files and simplifies linking:

```mermaid
graph LR
    subgraph "Component Libraries (OBJECT)"
        p3dtoolbase["p3dtoolbase"]
        p3dtoolutil["p3dtoolutil"]
        p3prc["p3prc"]
        p3dconfig["p3dconfig"]
        p3express["p3express"]
        p3pandabase["p3pandabase"]
    end
    
    subgraph "Metalibs (SHARED/STATIC)"
        p3dtool["p3dtool<br/>(dtool metalib)"]
        pandaexpress["pandaexpress<br/>(panda metalib)"]
    end
    
    p3dtoolbase -->|"bundled into"| p3dtool
    p3dtoolutil -->|"bundled into"| p3dtool
    
    p3prc -.->|"separate library"| p3prc
    p3dconfig -.->|"interface only"| p3dconfig
    
    p3express -->|"bundled into"| pandaexpress
    p3pandabase -->|"bundled into"| pandaexpress
    
    UserApp["User Application"] -->|"links against"| p3dtool
    UserApp -->|"links against"| pandaexpress
```

**Primary Metalibs**:

| Metalib | Components | Description |
|---------|------------|-------------|
| `p3dtool` | `p3dtoolutil`, `p3dtoolbase` | Foundation types, config, utilities |
| `pandaexpress` | `p3express`, `p3downloader`, `p3event`, etc. | Core non-rendering functionality |
| `panda` | `p3pgraph`, `p3gobj`, `p3display`, `p3cull`, etc. | Scene graph and rendering |
| `pandagl` | `p3glstuff`, `p3glgsg` | OpenGL rendering backend |
| `pandaegg` | `p3egg`, `p3egg2pg` | Egg model format support |
| `pandaphysics` | `p3physics`, `p3particlesystem` | Physics and particle systems |
| `p3direct` | `p3dcparser`, `p3distributed`, `p3interval`, etc. | Direct framework components |

**Metalib Creation**:

The `add_metalib()` function in [cmake/macros/BuildMetalib.cmake:127-301]() generates an initialization file that calls each component's init function:

```cpp
// Generated by CMake
void init_libpandaexpress() {
  init_libexpress();
  init_libdownloader();
  init_libevent();
  // ... more components
}
```

**Sources**: [cmake/macros/BuildMetalib.cmake:127-301](), [panda/metalibs/pandaexpress/CMakeLists.txt](), [dtool/metalibs/dtool/CMakeLists.txt]()

### Build Mode Comparison

| Aspect | `BUILD_METALIBS=ON` | `BUILD_METALIBS=OFF` |
|--------|---------------------|----------------------|
| **Component Libraries** | OBJECT libraries (not installed) | SHARED/STATIC libraries (installed) |
| **Metalibs** | SHARED/STATIC libraries (installed) | Stub libraries linking components |
| **Link Count** | Few large libraries | Many small libraries |
| **Build Time** | Faster (fewer link steps) | Slower (more link steps) |
| **Development** | Less convenient (rebuild metalib) | More convenient (rebuild component) |

**Sources**: [cmake/macros/BuildMetalib.cmake:78-124]()

## Interrogate Integration

The CMake build integrates with the interrogate tool to generate Python bindings. The process is defined in [cmake/macros/Interrogate.cmake]():

```mermaid
graph LR
    Sources["Component Source Files<br/>*.h, *.cxx"]
    TargetInterrogate["target_interrogate(p3putil ALL)"]
    Interrogate["interrogate executable"]
    DbFiles["*.in database files"]
    IgateFiles["*_igate.cxx wrapper files"]
    InterrogateModule["interrogate_module executable"]
    ModuleFile["*_module.cxx"]
    PythonModule["Python Module<br/>panda3d.core"]
    
    Sources -->|"marked for scanning"| TargetInterrogate
    TargetInterrogate -->|"generates commands"| Interrogate
    Interrogate -->|"scans C++ headers"| DbFiles
    Interrogate -->|"generates"| IgateFiles
    
    DbFiles -->|"processed by"| InterrogateModule
    InterrogateModule -->|"generates"| ModuleFile
    
    IgateFiles -->|"compiled & linked"| PythonModule
    ModuleFile -->|"compiled & linked"| PythonModule
```

**Key Functions**:

| Function | Purpose |
|----------|---------|
| `target_interrogate(target [ALL] [sources...])` | Mark sources for interrogation |
| `interrogate_sources(target output database flags)` | Actually run interrogate |
| `add_python_module(module components...)` | Create Python extension module |

**Sources**: [cmake/macros/Interrogate.cmake:1-410](), [dtool/Config.cmake:221-317]()

## Build Output Structure

The build produces a structured output directory that mirrors what users will see after installation:

```
build/
├── cmake/                          # CMake cache and generated files
├── [config]/                       # Per-configuration dir (multi-config)
│   ├── bin/                        # Executables and DLLs (Windows)
│   │   ├── panda-*.exe
│   │   ├── panda.dll              # On Windows
│   │   └── ...
│   ├── lib/                        # Static libraries and shared libs (Unix)
│   │   ├── libpanda.so           # On Unix
│   │   ├── libp3dtool.so
│   │   └── ...
│   ├── models/                     # Built-in models (if BUILD_MODELS=ON)
│   ├── panda3d/                    # Python package
│   │   ├── __init__.py
│   │   ├── core.so/.pyd           # Python extension modules
│   │   ├── direct/
│   │   │   ├── __init__.py
│   │   │   ├── showbase/
│   │   │   └── ...
│   │   └── ...
│   └── include/                    # Headers (from build tree)
│       └── panda3d/
│           ├── dtool_config.h
│           ├── pandabase.h
│           └── ...
└── interrogate/                    # Built interrogate tool (if BUILD_INTERROGATE=ON)
```

**Output Directory Variables**:

| Variable | Value |
|----------|-------|
| `PANDA_OUTPUT_DIR` | `${PROJECT_BINARY_DIR}` or `${PROJECT_BINARY_DIR}/$<CONFIG>` |
| `CMAKE_RUNTIME_OUTPUT_DIRECTORY` | `${PANDA_OUTPUT_DIR}/bin` |
| `CMAKE_LIBRARY_OUTPUT_DIRECTORY` | `${PANDA_OUTPUT_DIR}/lib` (or `/bin` on Windows) |
| `CMAKE_ARCHIVE_OUTPUT_DIRECTORY` | `${PANDA_OUTPUT_DIR}/lib` |

**Sources**: [dtool/CompilerFlags.cmake:58-102]()

## Generated Configuration Files

The build generates several key configuration files:

### dtool_config.h

Generated from [dtool/dtool_config.h.in:1-255](), this header defines all compile-time configuration:

```cpp
#define HAVE_PYTHON
#define HAVE_OPENSSL
#define HAVE_THREADS
#define DO_PSTATS
#define BUILD_SHARED_LIBS
// ... many more
```

The generation happens in [dtool/LocalSetup.cmake:200-226]() using `configure_file()` with per-configuration support for multi-config generators.

**Sources**: [dtool/dtool_config.h.in:1-255](), [dtool/LocalSetup.cmake:200-226]()

### prc_parameters.h

Generated from [dtool/src/prc/prc_parameters.h.in](), this header contains PRC system configuration:

```cpp
#define DEFAULT_PRC_DIR "<auto>etc/panda3d"
#define PRC_DIR_ENVVARS "PANDA_PRC_DIR"
#define PRC_PATTERNS "*.prc"
// ...
```

**Sources**: [dtool/src/prc/CMakeLists.txt:65](), [dtool/Config.cmake:70-214]()

### Panda3DPackages.cmake

Generated by `export_packages()` in [cmake/macros/PackageConfig.cmake:303-433](), this file recreates all `PKG::*` targets for consumers of an installed Panda3D:

```cmake
# Create imported target PKG::OPENSSL
add_library(PKG::OPENSSL INTERFACE IMPORTED)
set_target_properties(PKG::OPENSSL PROPERTIES
  INTERFACE_LINK_LIBRARIES "/usr/lib/libssl.so;/usr/lib/libcrypto.so"
  INTERFACE_INCLUDE_DIRECTORIES "/usr/include"
)
```

**Sources**: [cmake/macros/PackageConfig.cmake:303-433](), [dtool/LocalSetup.cmake:232-236]()

## Platform-Specific Configuration

### Windows

- Uses Visual C++ runtime selection via `CMAKE_MSVC_RUNTIME_LIBRARY`
- Defines `_CRT_SECURE_NO_WARNINGS` to suppress warnings
- Sets `CMAKE_DEBUG_POSTFIX="_d"` for debug libraries
- Places DLLs in `bin/` directory, import libraries in `lib/`
- Requires mimalloc for good performance: `USE_MEMORY_MIMALLOC=ON`

**Sources**: [dtool/CompilerFlags.cmake:85-96](), [dtool/Config.cmake:369-380]()

### macOS

- Requires minimum CMake 3.16 for Objective-C++ support
- Sets `CMAKE_OSX_DEPLOYMENT_TARGET` (default "10.9")
- Uses `CMAKE_FIND_FRAMEWORK=LAST` when `THIRDPARTY_DIRECTORY` is set
- Enables Objective-C++ language for Cocoa integration

**Sources**: [CMakeLists.txt:25-42](), [dtool/Package.cmake:77-79]()

### Linux

- Checks for Video4Linux support
- Enables GLX for X11+OpenGL by default
- Detects manylinux compatibility for wheel building
- Uses pthread by default for threading

**Sources**: [dtool/Config.cmake:484-486](), [dtool/Package.cmake:404-425]()

### Android

- Requires `ANDROID_NDK_HOME` to be set
- Supports armeabi-v7a, arm64-v8a, x86, x86_64 architectures
- Uses `c++_shared` STL by default
- Minimum API level: android-14

**Sources**: [dtool/Config.cmake:442-468]()

### Emscripten/WASI

- Defaults to static linking (`BUILD_SHARED_LIBS=OFF`)
- Disables threading by default
- No mimalloc support

**Sources**: [dtool/Config.cmake:33-37](), [dtool/Config.cmake:634-638]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/mypy.yml
- BACKERS.md
- README.md
- cmake/macros/CompositeSources.cmake
- direct/src/distributed/CRCache.py
- direct/src/distributed/CRDataCache.py
- direct/src/distributed/CachedDOData.py
- direct/src/distributed/CartesianGridBase.py
- direct/src/distributed/DistributedCartesianGrid.py
- direct/src/distributed/DistributedCartesianGridAI.py
- direct/src/distributed/DistributedNode.py
- direct/src/distributed/DistributedNodeAI.py
- direct/src/distributed/DistributedNodeUD.py
- direct/src/distributed/DistributedObject.py
- direct/src/distributed/DistributedObjectAI.py
- direct/src/distributed/DistributedObjectBase.py
- direct/src/distributed/DistributedObjectOV.py
- direct/src/distributed/DistributedObjectUD.py
- direct/src/distributed/DoCollectionManager.py
- direct/src/distributed/DoInterestManager.py
- direct/src/distributed/TimeManagerAI.py
- direct/src/interval/IntervalGlobal.py
- direct/src/showbase/CMakeLists.txt
- mypy.ini

</details>



This document describes Panda3D's Continuous Integration (CI) system, which automates building, testing, and packaging the engine across multiple platforms, build systems, and Python versions using GitHub Actions. For information about the build systems themselves (makepanda and CMake), see [Build System](#2), [makepanda Build System](#2.1), and [CMake Build Configuration](#2.2).

## Overview

Panda3D uses GitHub Actions for continuous integration, with workflows defined in [.github/workflows/ci.yml:1-708](). The CI system validates every push and pull request by:

- Building with both CMake and makepanda on Linux, Windows, and macOS
- Testing against Python versions 3.8 through 3.13
- Executing the pytest test suite with code coverage tracking
- Building specialized targets for Emscripten (WebAssembly) and Android
- Generating platform-specific installers and packages

A secondary workflow [.github/workflows/mypy.yml:1-24]() performs static type checking using mypy on the Python codebase.

**Sources:** [.github/workflows/ci.yml:1-10](), [README.md:1]()

## CI Pipeline Architecture

```mermaid
graph TB
    Trigger["GitHub Event<br/>(push/pull_request)"]
    SkipCheck{"Skip CI?<br/>[skip ci] or [ci skip]"}
    
    Trigger --> SkipCheck
    
    SkipCheck -->|No| CMakeJob["cmake Job<br/>Matrix: 6 configurations"]
    SkipCheck -->|No| MakepandaJob["makepanda Job<br/>Matrix: 3 platforms"]
    SkipCheck -->|No| EmscriptenJob["emscripten Job<br/>WebAssembly build"]
    SkipCheck -->|No| AndroidJob["android Job<br/>Matrix: 4 ABIs"]
    
    SkipCheck -->|Yes| Skip["Skip all jobs"]
    
    CMakeJob --> CMakeBuild["Build C++<br/>Unity/Standard"]
    CMakeJob --> CMakeTest["Test Python 3.8-3.12<br/>pytest with coverage"]
    CMakeJob --> CMakeCoverage["Upload Coverage<br/>codecov"]
    
    MakepandaJob --> MakepandaBuild["Build Python 3.8-3.13<br/>Standard & double precision"]
    MakepandaJob --> MakepandaTest["Run pytest"]
    MakepandaJob --> MakepandaPackage["Generate Installers<br/>NSIS/DMG/DEB"]
    
    EmscriptenJob --> EmscriptenBuild["Build with Emscripten"]
    EmscriptenJob --> EmscriptenTest["Test in Node.js"]
    
    AndroidJob --> AndroidBuild["Build for Android"]
    AndroidJob --> AndroidTest["Test in Emulator<br/>(x86 only)"]
```

**Sources:** [.github/workflows/ci.yml:1-10](), [.github/workflows/ci.yml:371-496]()

## CMake Job Configuration

The `cmake` job [.github/workflows/ci.yml:5-370]() runs a matrix of 6 build configurations:

| Profile | OS | Generator | Unity Build | Metalibs | Python | Config | Notes |
|---------|----|--------------|-------------|----------|--------|--------|-------|
| `ubuntu-bionic-double-standard-unity-makefile` | ubuntu-22.04 | Unix Makefiles | YES | YES | YES | Standard | Double precision |
| `ubuntu-bionic-coverage-ninja` | ubuntu-22.04 | Ninja | NO | YES | YES | Coverage | Clang + coverage |
| `macos-nometa-standard-makefile` | macOS-15 | Unix Makefiles | NO | NO | YES | Standard | No metalibs |
| `windows-standard-unity-msvc` | windows-2022 | Visual Studio 17 2022 | YES | YES | YES | Standard | Unity build |
| `windows-nopython-nometa-standard-msvc` | windows-2022 | Visual Studio 17 2022 | NO | NO | NO | Standard | No Python |

**Sources:** [.github/workflows/ci.yml:12-86]()

### CMake Build Flow

```mermaid
graph TB
    Checkout["actions/checkout@v6<br/>Fetch repository"]
    
    SelfDestruct["selfdestruct.py<br/>Remove makepanda"]
    
    DepsMac["Install Dependencies<br/>macOS: thirdparty libs"]
    DepsUbuntu["Install Dependencies<br/>Ubuntu: apt packages"]
    DepsWin["Cache & Download<br/>Windows: thirdparty zip"]
    
    XcodeSetup["Set XCode Version<br/>macOS: Xcode 16"]
    
    CCache["Setup ccache<br/>Cache build artifacts"]
    
    Configure["cmake Configure<br/>-DCMAKE_UNITY_BUILD<br/>-DCMAKE_BUILD_TYPE<br/>-DBUILD_METALIBS<br/>-DHAVE_PYTHON"]
    
    BuildNoPython["cmake --build<br/>No Python variant"]
    
    SetupPython["actions/setup-python<br/>Python 3.8, 3.9, 3.10, 3.11, 3.12"]
    
    ConfigurePython["cmake Reconfigure<br/>-DWANT_PYTHON_VERSION=X.Y<br/>-DPython_ROOT"]
    
    BuildPython["cmake --build<br/>For each Python version"]
    
    RunTests["pytest<br/>requirements-test.txt<br/>PYTHONPATH=build"]
    
    Coverage["Upload Coverage<br/>llvm-cov + codecov"]
    
    Checkout --> SelfDestruct
    SelfDestruct --> DepsMac
    SelfDestruct --> DepsUbuntu
    SelfDestruct --> DepsWin
    
    DepsMac --> XcodeSetup
    XcodeSetup --> CCache
    DepsUbuntu --> CCache
    DepsWin --> CCache
    
    CCache --> Configure
    
    Configure --> BuildNoPython
    Configure --> SetupPython
    
    SetupPython --> ConfigurePython
    ConfigurePython --> BuildPython
    BuildPython --> RunTests
    RunTests --> Coverage
```

**Sources:** [.github/workflows/ci.yml:90-370]()

### CMake Configuration Details

The configure step [.github/workflows/ci.yml:152-185]() sets up CMake with key options:

- `CMAKE_UNITY_BUILD`: Controls whether to use unity builds (composite source files) via [cmake/macros/CompositeSources.cmake:18-19]()
- `CMAKE_BUILD_TYPE`: Standard, Coverage, or other configurations
- `BUILD_METALIBS`: Whether to combine component libraries into metalib shared objects
- `HAVE_PYTHON`: Enable Python binding generation via the interrogate system
- `STDFLOAT_DOUBLE`: Use double precision instead of single precision floats
- `CMAKE_C_COMPILER_LAUNCHER`/`CMAKE_CXX_COMPILER_LAUNCHER`: Set to `ccache` for build caching

The `selfdestruct.py` script [.github/workflows/ci.yml:95-96]() removes makepanda to ensure only the CMake build system is used.

**Sources:** [.github/workflows/ci.yml:152-185](), [cmake/macros/CompositeSources.cmake:18-24]()

### Python Version Matrix

For builds with Python enabled, the CI iterates through Python versions 3.8, 3.9, 3.10, 3.11, and 3.12 [.github/workflows/ci.yml:194-352](). For each version:

1. **Setup Python**: Uses `actions/setup-python@v6` [.github/workflows/ci.yml:195-198]()
2. **Reconfigure**: Runs `cmake` with `-DWANT_PYTHON_VERSION=X.Y` and `-DPython_ROOT=$pythonLocation` [.github/workflows/ci.yml:199-205]()
3. **Build**: Executes `cmake --build . --config $CONFIG --parallel 4` [.github/workflows/ci.yml:209-211]()
4. **Test**: Installs test dependencies and runs `pytest` [.github/workflows/ci.yml:212-224]()

The parallel builds for different Python versions work because CMake regenerates only the Python bindings (via interrogate) while reusing the already-built C++ core libraries.

**Sources:** [.github/workflows/ci.yml:194-352]()

### Coverage Collection

Coverage-enabled builds [.github/workflows/ci.yml:33-42]() use Clang and the Coverage build type. After all tests complete, the workflow:

1. Combines Python coverage files using `coverage combine` [.github/workflows/ci.yml:364-365]()
2. Merges LLVM profile data with `llvm-profdata merge` [.github/workflows/ci.yml:367]()
3. Generates coverage report with `llvm-cov show` [.github/workflows/ci.yml:368]()
4. Uploads to codecov [.github/workflows/ci.yml:369]()

The pytest runs set environment variables `COVERAGE_FILE=.coverage.$RANDOM` and `LLVM_PROFILE_FILE=$PWD/pid-%p.profraw` [.github/workflows/ci.yml:222]() to collect both Python and C++ coverage.

**Sources:** [.github/workflows/ci.yml:354-370]()

## makepanda Job Configuration

The `makepanda` job [.github/workflows/ci.yml:371-496]() tests the legacy makepanda build system on Linux, Windows, and macOS:

```mermaid
graph TB
    Checkout["actions/checkout@v6"]
    
    DepsUbuntu["apt-get install<br/>build-essential, libs"]
    DepsWin["Download thirdparty<br/>panda3d-1.10.16-tools-win64.zip"]
    DepsMac["Download thirdparty<br/>panda3d-1.10.16-tools-mac.tar.gz"]
    
    SetupPy313["setup-python@v6<br/>Python 3.13"]
    Build313["makepanda.py<br/>--everything --no-eigen<br/>--git-commit"]
    Test313["pytest"]
    
    SetupPy312["setup-python@v6<br/>Python 3.12"]
    Build312Dbl["makepanda.py<br/>--override STDFLOAT_DOUBLE=1<br/>built_dbl output"]
    Test312Dbl["pytest built_dbl"]
    MakeInstaller["makepackage.py<br/>--lzma NSIS/DMG/DEB"]
    
    SetupPy311["Python 3.11"]
    Build311["makepanda.py"]
    Test311["pytest"]
    
    SetupPy310["Python 3.10"]
    Build310["makepanda.py"]
    Test310["pytest"]
    
    SetupPy39["Python 3.9"]
    Build39["makepanda.py"]
    Test39["pytest"]
    
    SetupPy38["Python 3.8"]
    Build38["makepanda.py"]
    Test38["pytest"]
    
    MakeFinalInstaller["makepackage.py<br/>--lzma"]
    
    Checkout --> DepsUbuntu
    Checkout --> DepsWin
    Checkout --> DepsMac
    
    DepsUbuntu --> SetupPy313
    DepsWin --> SetupPy313
    DepsMac --> SetupPy313
    
    SetupPy313 --> Build313
    Build313 --> Test313
    Test313 --> SetupPy312
    
    SetupPy312 --> Build312Dbl
    Build312Dbl --> Test312Dbl
    Test312Dbl --> MakeInstaller
    MakeInstaller --> SetupPy311
    
    SetupPy311 --> Build311
    Build311 --> Test311
    Test311 --> SetupPy310
    
    SetupPy310 --> Build310
    Build310 --> Test310
    Test310 --> SetupPy39
    
    SetupPy39 --> Build39
    Build39 --> Test39
    Test39 --> SetupPy38
    
    SetupPy38 --> Build38
    Build38 --> Test38
    Test38 --> MakeFinalInstaller
```

**Sources:** [.github/workflows/ci.yml:371-496]()

### makepanda.py Invocation

Each `makepanda.py` invocation [.github/workflows/ci.yml:412]() includes:

- `--git-commit=${{github.sha}}`: Embeds the commit hash
- `--outputdir=built`: Specifies build output directory
- `--everything`: Builds all optional components
- `--no-eigen`: Skips Eigen library (speeds up MSVC builds)
- `--python-incdir="$pythonLocation/include"`: Python headers location
- `--python-libdir="$pythonLocation/lib"`: Python libraries location
- `--threads=4`: Parallel compilation
- `--windows-sdk=10` (Windows only): Target Windows 10 SDK
- `--msvc-version=14.3` (Windows only): Visual Studio 2022

The double-precision build [.github/workflows/ci.yml:426]() adds `--override STDFLOAT_DOUBLE=1` and uses `--outputdir=built_dbl` to avoid conflicts.

**Sources:** [.github/workflows/ci.yml:412-427]()

### Installer Generation

After building, `makepackage.py` [.github/workflows/ci.yml:434-435]() generates platform-specific installers:

- **Windows**: NSIS executable (.exe)
- **macOS**: DMG disk image (.dmg)
- **Linux**: DEB (.deb) and RPM (.rpm) packages

The `--lzma` flag enables LZMA compression for smaller installers.

**Sources:** [.github/workflows/ci.yml:433-495]()

## Emscripten Build

The `emscripten` job [.github/workflows/ci.yml:497-555]() builds Panda3D for WebAssembly using Emscripten:

```mermaid
graph TB
    Checkout["actions/checkout@v6"]
    
    InstallDeps["apt-get install<br/>ninja-build, bison, flex, nodejs"]
    
    SetupEmsdk["setup-emsdk@v14<br/>version: 4.0.2"]
    
    CachePython["Cache Python 3.12.8<br/>actions/cache@v5"]
    
    BuildPython["Build Python 3.12.8<br/>Tools/wasm/wasm_build.py<br/>emscripten-browser"]
    
    BuildPanda["makepanda.py<br/>--target emscripten<br/>--python-incdir/libdir<br/>--static --everything<br/>--no-pandatool --no-deploytools"]
    
    InstallTestDeps["pip install -t site-packages<br/>requirements-test.txt"]
    
    TestNode["node run_tests.js<br/>PYTHONHOME, PYTHONPATH"]
    
    Checkout --> InstallDeps
    InstallDeps --> SetupEmsdk
    SetupEmsdk --> CachePython
    CachePython --> BuildPython
    BuildPython --> BuildPanda
    BuildPanda --> InstallTestDeps
    InstallTestDeps --> TestNode
```

**Sources:** [.github/workflows/ci.yml:497-555]()

### Emscripten Dependencies

Emscripten builds require a specially-compiled Python 3.12 [.github/workflows/ci.yml:514-540](). The CI caches this built Python [.github/workflows/ci.yml:514-539]() using `actions/cache@v5` with key `cache-emscripten-python-3.12.8`. Building Python involves:

1. Download Python 3.12.8 source [.github/workflows/ci.yml:524]()
2. Run `python3 Tools/wasm/wasm_build.py emscripten-browser` with `EM_CONFIG=$EMSDK/.emscripten` [.github/workflows/ci.yml:526]()
3. Install to `~/python` directory [.github/workflows/ci.yml:527]()
4. Copy static libraries (libHacl_Hash_SHA2.a, libmpdec.a, libexpat.a) [.github/workflows/ci.yml:528-530]()

The makepanda invocation [.github/workflows/ci.yml:544]() uses `--target emscripten`, `--static`, and excludes `--no-pandatool --no-deploytools`.

**Sources:** [.github/workflows/ci.yml:521-544]()

### WebAssembly Testing

Tests run in Node.js [.github/workflows/ci.yml:551-554]() with:
- `PYTHONHOME=~/python/usr/local`
- `PYTHONPATH=built`
- `node built/bin/run_tests.js tests`

The `run_tests.js` wrapper loads the WebAssembly module and executes pytest.

**Sources:** [.github/workflows/ci.yml:551-554]()

## Android Build

The `android` job [.github/workflows/ci.yml:556-708]() cross-compiles for Android with a matrix of 4 ABIs:

| ABI | Architecture | Triple | Notes |
|-----|--------------|--------|-------|
| `arm64-v8a` | arm64 | aarch64-linux-android | 64-bit ARM |
| `armeabi-v7a` | arm | arm-linux-androideabi | 32-bit ARM |
| `x86_64` | x86_64 | x86_64-linux-android | 64-bit x86 |
| `x86` | x86 | i686-linux-android | 32-bit x86 |

**Sources:** [.github/workflows/ci.yml:562-586]()

### Android Build Pipeline

```mermaid
graph TB
    Checkout["actions/checkout@v6"]
    
    SetupSDK["setup-android@v3<br/>platforms;android-21<br/>ndk;29.0.14206865"]
    
    SetEnv["Set ANDROID_NDK_ROOT<br/>$ANDROID_SDK_ROOT/ndk/VERSION"]
    
    SetupPython["setup-python@v6<br/>Python 3.13"]
    
    CachePython["Cache Python 3.13.9<br/>key: abi + ndk version"]
    
    BuildPython["Build Python 3.13.9<br/>Android/android.py build<br/>sed triple/ndk_version"]
    
    CacheThirdparty["Cache thirdparty<br/>panda3d-thirdparty<br/>cmake android toolchain"]
    
    BuildThirdparty["Build thirdparty<br/>cmake -DCMAKE_TOOLCHAIN_FILE<br/>-DANDROID_ABI"]
    
    BuildPanda["makepanda.py<br/>--target android-21<br/>--arch $ARCH<br/>--everything"]
    
    InstallTestDeps["pip install requirements-test.txt"]
    
    CheckKVM{"ABI starts<br/>with x86?"}
    
    SetupEmulator["android-emulator-runner@v2<br/>api-level: 27"]
    
    PushFiles["adb push<br/>run_tests, libs, python,<br/>panda3d, direct, tests"]
    
    RunTests["adb shell<br/>LD_LIBRARY_PATH PYTHONPATH<br/>./run_tests tests"]
    
    Checkout --> SetupSDK
    SetupSDK --> SetEnv
    SetEnv --> SetupPython
    SetupPython --> CachePython
    CachePython --> BuildPython
    BuildPython --> CacheThirdparty
    CacheThirdparty --> BuildThirdparty
    BuildThirdparty --> BuildPanda
    BuildPanda --> InstallTestDeps
    InstallTestDeps --> CheckKVM
    CheckKVM -->|Yes| SetupEmulator
    CheckKVM -->|No| SkipTest["Skip test<br/>(ARM only)"]
    SetupEmulator --> PushFiles
    PushFiles --> RunTests
```

**Sources:** [.github/workflows/ci.yml:589-708]()

### Android Python Build

Python for Android requires patching and building from source [.github/workflows/ci.yml:612-621]():

1. Download Python 3.13.9 source [.github/workflows/ci.yml:615]()
2. Patch `android.py` to use the correct Android triple via `sed` [.github/workflows/ci.yml:617]()
3. Patch `android-env.sh` with the NDK version [.github/workflows/ci.yml:618]()
4. Run `python3 android.py build $ANDROID_TRIPLE` [.github/workflows/ci.yml:619]()
5. Copy build to `~/python-prefix` [.github/workflows/ci.yml:620]()

The cache key [.github/workflows/ci.yml:610]() includes both ABI and NDK version: `cache-android-python-3.13.9-$ABI-ndk$VERSION`.

**Sources:** [.github/workflows/ci.yml:605-629]()

### Android Third-Party Libraries

Third-party libraries are built from the `panda3d-thirdparty` repository [.github/workflows/ci.yml:642-659]():

1. Clone at specific revision `935c80380ca171e08587c570e9dad678d29db3c8` [.github/workflows/ci.yml:645]()
2. Configure with CMake using Android toolchain [.github/workflows/ci.yml:647-658]():
   - `-DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK_ROOT/build/cmake/android.toolchain.cmake`
   - `-DCMAKE_ANDROID_ARCH_ABI=$ABI`
   - `-DANDROID_PLATFORM=android-21`
   - `-DBUILD_FCOLLADA=OFF -DBUILD_OPENSSL=OFF -DBUILD_VRPN=OFF -DBUILD_ARTOOLKIT=OFF`
3. Build with `cmake --build build --config Release -j4` [.github/workflows/ci.yml:659]()

The built libraries are cached with key `cache-android-thirdparty-$REVISION-$ABI-ndk$VERSION` [.github/workflows/ci.yml:636]().

**Sources:** [.github/workflows/ci.yml:631-668]()

### Android Testing

Tests only run for x86 and x86_64 ABIs [.github/workflows/ci.yml:688]() because ARM emulation is too slow. The workflow:

1. Enables KVM for emulator acceleration [.github/workflows/ci.yml:680-685]()
2. Uses `reactivecircus/android-emulator-runner@v2` with API level 27 [.github/workflows/ci.yml:687-694]()
3. Pushes test files via `adb push` [.github/workflows/ci.yml:696-706]():
   - `run_tests` executable
   - Shared libraries (`built/lib/*.so`, `~/python-prefix/lib/*.so`)
   - Python standard library and site-packages
   - Panda3D modules (`built/panda3d`, `built/direct`)
   - Test suite (`tests`)
4. Executes tests in the emulator with `adb shell` [.github/workflows/ci.yml:707]()

**Sources:** [.github/workflows/ci.yml:687-707]()

## Type Checking Workflow

The `mypy` workflow [.github/workflows/mypy.yml:1-24]() runs static type checking on the Python codebase:

```mermaid
graph LR
    Trigger["push/pull_request"]
    
    Matrix["Matrix<br/>OS: ubuntu/macos/windows<br/>Python: 3.9, 3.13"]
    
    Checkout["actions/checkout@v6"]
    
    SetupPython["actions/setup-python@v6"]
    
    InstallMypy["pip install mypy==1.14.1"]
    
    RunMypy["python tests/run_mypy.py"]
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallMypy
    InstallMypy --> RunMypy
```

Configuration is in [mypy.ini:1-17](), which:
- Sets `explicit_package_bases = True` [mypy.ini:2]()
- Excludes `dist` and `directscripts` directories [mypy.ini:3]()
- Enables `warn_unused_ignores` [mypy.ini:4]()
- Ignores missing imports for C++ extension modules (`panda3d.*`, `wx.*`, `Pmw.*`) [mypy.ini:6-16]()

**Sources:** [.github/workflows/mypy.yml:1-24](), [mypy.ini:1-17]()

## Conditional Execution

Both CI workflows skip execution if the commit message contains `[skip ci]` or `[ci skip]` [.github/workflows/ci.yml:7](), [.github/workflows/ci.yml:372](), [.github/workflows/ci.yml:498](), [.github/workflows/ci.yml:557]():

```yaml
if: "!contains(github.event.head_commit.message, '[skip ci]') && !contains(github.event.head_commit.message, '[ci skip]')"
```

This allows developers to push documentation-only changes or work-in-progress commits without triggering expensive CI runs.

**Sources:** [.github/workflows/ci.yml:7](), [.github/workflows/ci.yml:372]()

## Cache Strategy

The CI uses `actions/cache@v5` extensively to speed up builds:

| Cache | Key Pattern | Path | Purpose |
|-------|-------------|------|---------|
| CMake thirdparty (Windows) | `ci-cmake-$OS-thirdparty-v1.10.15-r1` | `thirdparty` | Windows dependency libraries |
| CMake ccache | `ci-cmake-ccache-$PROFILE` | `ccache` | C++ compilation cache |
| Emscripten Python | `cache-emscripten-python-3.12.8` | `~/python` | Built Python for WebAssembly |
| Android Python | `cache-android-python-3.13.9-$ABI-ndk$VERSION` | `~/python-prefix` | Built Python for Android |
| Android thirdparty | `cache-android-thirdparty-$REV-$ABI-ndk$VERSION` | `./thirdparty` | Third-party libraries |

Caches are automatically invalidated when their keys change (e.g., when the NDK version or thirdparty revision updates).

**Sources:** [.github/workflows/ci.yml:128-150](), [.github/workflows/ci.yml:514-539](), [.github/workflows/ci.yml:605-668]()

## Test Execution

All builds execute the test suite using pytest. Tests are located in the `tests/` directory and installed dependencies are specified in `requirements-test.txt` (referenced at [.github/workflows/ci.yml:221](), [.github/workflows/ci.yml:416](), [.github/workflows/ci.yml:549](), [.github/workflows/ci.yml:678]()).

The pytest invocation varies by platform:
- **CMake builds**: `PYTHONPATH=$CONFIG python -m pytest ../tests --cov=.` [.github/workflows/ci.yml:223]()
- **makepanda builds**: `PYTHONPATH=built LD_LIBRARY_PATH=built/lib:$pythonLocation/lib DYLD_LIBRARY_PATH=built/lib python -m pytest` [.github/workflows/ci.yml:417]()
- **Emscripten**: `node built/bin/run_tests.js tests` [.github/workflows/ci.yml:554]()
- **Android**: `adb shell "cd /data/local/tmp/panda3d-tests && LD_LIBRARY_PATH=... PYTHONPATH=... ./run_tests -v tests"` [.github/workflows/ci.yml:707]()

**Sources:** [.github/workflows/ci.yml:212-224](), [.github/workflows/ci.yml:413-417](), [README.md:206-216]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/display/displayRegion.I
- panda/src/display/displayRegion.cxx
- panda/src/display/displayRegion.h
- panda/src/display/graphicsBuffer.cxx
- panda/src/display/graphicsBuffer.h
- panda/src/display/graphicsEngine.I
- panda/src/display/graphicsEngine.cxx
- panda/src/display/graphicsEngine.h
- panda/src/display/graphicsOutput.I
- panda/src/display/graphicsOutput.cxx
- panda/src/display/graphicsOutput.h
- panda/src/display/graphicsStateGuardian.I
- panda/src/display/graphicsStateGuardian.cxx
- panda/src/display/graphicsStateGuardian.h
- panda/src/display/parasiteBuffer.cxx
- panda/src/display/parasiteBuffer.h
- panda/src/display/stereoDisplayRegion.cxx
- panda/src/display/stereoDisplayRegion.h
- panda/src/glstuff/glCgShaderContext_src.I
- panda/src/glstuff/glCgShaderContext_src.cxx
- panda/src/glstuff/glCgShaderContext_src.h
- panda/src/glstuff/glGraphicsBuffer_src.I
- panda/src/glstuff/glGraphicsBuffer_src.cxx
- panda/src/glstuff/glGraphicsBuffer_src.h
- panda/src/glstuff/glGraphicsStateGuardian_src.I
- panda/src/glstuff/glGraphicsStateGuardian_src.cxx
- panda/src/glstuff/glGraphicsStateGuardian_src.h
- panda/src/glstuff/glShaderContext_src.I
- panda/src/glstuff/glShaderContext_src.cxx
- panda/src/glstuff/glShaderContext_src.h
- panda/src/glstuff/glmisc_src.cxx
- panda/src/glstuff/glmisc_src.h
- panda/src/gobj/config_gobj.cxx
- panda/src/gobj/config_gobj.h
- panda/src/gobj/geom.I
- panda/src/gobj/geom.cxx
- panda/src/gobj/geom.h
- panda/src/gobj/geomPrimitive.I
- panda/src/gobj/geomPrimitive.cxx
- panda/src/gobj/geomPrimitive.h
- panda/src/gobj/geomVertexArrayData.I
- panda/src/gobj/geomVertexArrayData.cxx
- panda/src/gobj/geomVertexArrayData.h
- panda/src/gobj/geomVertexData.I
- panda/src/gobj/geomVertexData.cxx
- panda/src/gobj/geomVertexData.h
- panda/src/gobj/shader.I
- panda/src/gobj/shader.cxx
- panda/src/gobj/shader.h
- panda/src/gobj/texture.I
- panda/src/gobj/texture.cxx
- panda/src/gobj/texture.h
- panda/src/gobj/vertexDataBuffer.I
- panda/src/gobj/vertexDataBuffer.cxx
- panda/src/gobj/vertexDataBuffer.h
- panda/src/gsgbase/graphicsStateGuardianBase.cxx
- panda/src/gsgbase/graphicsStateGuardianBase.h
- panda/src/pgraphnodes/sceneGraphAnalyzer.I
- panda/src/pgraphnodes/sceneGraphAnalyzer.cxx
- panda/src/pgraphnodes/sceneGraphAnalyzer.h
- tests/display/test_glsl_shader.py

</details>



## Purpose and Scope

The Graphics System provides the core rendering infrastructure for Panda3D. It manages the interface between high-level scene data (from the scene graph) and low-level graphics APIs (primarily OpenGL). This system handles graphics state management, texture operations, shader compilation, and platform-specific window creation.

For information about the scene graph hierarchy and node organization, see [Scene Graph and Actors](#5.3). For details about asset loading (models, textures), see [Asset Management](#6).

## Architecture Overview

The graphics system follows a multi-tier architecture that separates concerns across several abstraction levels:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ShowBase["ShowBase Framework"]
    end
    
    subgraph "Orchestration Layer"
        GEngine["GraphicsEngine<br/>Frame coordination"]
        GOutput["GraphicsOutput<br/>Render target base"]
    end
    
    subgraph "State Management Layer"
        GSG["GraphicsStateGuardian<br/>Backend-agnostic state"]
        PreparedObjects["PreparedGraphicsObjects<br/>Resource cache"]
    end
    
    subgraph "Graphics Objects Layer"
        Texture["Texture<br/>Image data"]
        Geom["Geom<br/>Geometry data"]
        Shader["Shader<br/>Shader programs"]
        VertexData["GeomVertexData<br/>Vertex attributes"]
    end
    
    subgraph "Backend Implementation Layer"
        GLGraphicsStateGuardian["GLGraphicsStateGuardian<br/>OpenGL state management"]
        GLShaderContext["GLShaderContext<br/>GLSL compilation"]
        GLTextureContext["TextureContext<br/>GPU texture handle"]
    end
    
    subgraph "Platform Layer"
        GraphicsWindow["GraphicsWindow<br/>Abstract window"]
        WinWindow["WinGraphicsWindow<br/>Win32"]
        X11Window["x11GraphicsWindow<br/>X11"]
        CocoaWindow["CocoaGraphicsWindow<br/>macOS"]
    end
    
    App --> ShowBase
    ShowBase --> GEngine
    GEngine --> GOutput
    GOutput --> GSG
    GEngine --> GraphicsWindow
    
    GSG --> PreparedObjects
    GSG --> GLGraphicsStateGuardian
    
    Texture --> PreparedObjects
    Geom --> PreparedObjects
    Shader --> PreparedObjects
    VertexData --> PreparedObjects
    
    GLGraphicsStateGuardian --> GLShaderContext
    GLGraphicsStateGuardian --> GLTextureContext
    
    GraphicsWindow --> WinWindow
    GraphicsWindow --> X11Window
    GraphicsWindow --> CocoaWindow
    
    WinWindow --> GLGraphicsStateGuardian
    X11Window --> GLGraphicsStateGuardian
    CocoaWindow --> GLGraphicsStateGuardian
```

**Sources:** [panda/src/display/graphicsEngine.cxx:1-196](), [panda/src/display/graphicsStateGuardian.cxx:1-315](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:680-762]()

## Core Components

### GraphicsEngine

The `GraphicsEngine` class orchestrates rendering across all active windows and manages the main rendering loop. It coordinates culling, draw execution, and frame synchronization.

**Key responsibilities:**
- Manages collection of `GraphicsOutput` objects (windows and buffers)
- Coordinates multi-threaded rendering based on `GraphicsThreadingModel`
- Drives the render-cull-flip cycle each frame
- Handles render-to-texture operations

**Key methods:**
- `render_frame()` - Execute one complete render cycle
- `make_output()` - Create new render targets
- `flip_frame()` - Swap buffers and present

**Sources:** [panda/src/display/graphicsEngine.cxx:154-195](), [panda/src/display/graphicsEngine.h:46-50]()

### GraphicsStateGuardian (GSG)

The `GraphicsStateGuardian` is the central abstraction for graphics backend state. Each graphics context has exactly one GSG that tracks the current graphics state and issues commands to the GPU.

```mermaid
graph LR
    subgraph "GraphicsStateGuardian Base"
        GSGBase["GraphicsStateGuardian<br/>graphicsStateGuardian.cxx"]
        PrepObj["PreparedGraphicsObjects"]
        StateCache["_state_mask<br/>_inv_state_mask"]
    end
    
    subgraph "OpenGL Implementation"
        GLGSG["GLGraphicsStateGuardian<br/>glGraphicsStateGuardian_src.cxx"]
        ExtMgr["Extension Manager<br/>_extensions"]
        FuncPtrs["GL Function Pointers<br/>_glUseProgram, etc"]
    end
    
    subgraph "Context Objects"
        TexCtx["TextureContext"]
        VBufCtx["VertexBufferContext"]
        ShaderCtx["ShaderContext"]
        FBO["Framebuffer Objects"]
    end
    
    GSGBase --> GLGSG
    GSGBase --> PrepObj
    GSGBase --> StateCache
    
    GLGSG --> ExtMgr
    GLGSG --> FuncPtrs
    GLGSG --> TexCtx
    GLGSG --> VBufCtx
    GLGSG --> ShaderCtx
    GLGSG --> FBO
```

**Key state tracked:**
- Current shader program (`_current_shader_context`)
- Texture bindings per stage (`_texture_binding_cache`)
- Vertex array state (`_current_vbuffer_index`)
- Render state cache (`_state_mask`)
- Active framebuffer (`_current_fbo`)

**Major capabilities queried:**
- `_max_texture_stages` - Maximum simultaneous textures
- `_max_lights` - Maximum active lights
- `_supports_geometry_shaders` - Shader model support
- `_supports_compute_shaders` - Compute shader support
- `_compressed_texture_formats` - Supported compression modes

**Sources:** [panda/src/display/graphicsStateGuardian.h:64-158](), [panda/src/display/graphicsStateGuardian.cxx:150-293](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:680-740]()

### Graphics Objects

Graphics objects represent renderable data and resources:

| Class | Purpose | File Location |
|-------|---------|---------------|
| `Texture` | Image data for texturing | [panda/src/gobj/texture.cxx:376-417]() |
| `Geom` | Geometry primitives and vertex data | [panda/src/gobj/geom.cxx]() |
| `GeomVertexData` | Vertex attribute arrays | [panda/src/gobj/geomVertexData.cxx]() |
| `Shader` | Shader source and compilation | [panda/src/gobj/shader.cxx:35-43]() |
| `Material` | Surface material properties | Referenced in shader context |
| `SamplerState` | Texture sampling parameters | [panda/src/gobj/texture.h:189-200]() |

**Sources:** [panda/src/gobj/texture.h:73-212](), [panda/src/gobj/shader.h:51-122]()

## Rendering Abstraction

### State Management

The GSG minimizes redundant state changes through aggressive caching:

```mermaid
graph TB
    subgraph "Application State"
        RenderState["RenderState<br/>Immutable attribute set"]
        TransformState["TransformState<br/>Immutable transform"]
    end
    
    subgraph "State Munging"
        StateMunger["StateMunger<br/>State transformation"]
        MungedState["_munged_states cache"]
    end
    
    subgraph "GSG State Tracking"
        CurrentState["_state_mask<br/>Active state bits"]
        StateCache["State comparison"]
        IssueCommands["Issue GL commands<br/>only on differences"]
    end
    
    subgraph "GPU State"
        GLState["OpenGL State Machine"]
    end
    
    RenderState --> StateMunger
    TransformState --> StateMunger
    StateMunger --> MungedState
    MungedState --> StateCache
    StateCache --> CurrentState
    CurrentState --> IssueCommands
    IssueCommands --> GLState
```

The `_state_mask` bitfield tracks which render state attributes are currently active, and `_inv_state_mask` defines which attributes the GSG cares about. On state changes, only differing attributes trigger GL calls.

**Sources:** [panda/src/display/graphicsStateGuardian.cxx:813-857](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:813-857]()

### Shader System

Panda3D supports multiple shader languages through an abstraction layer:

```mermaid
graph LR
    subgraph "Shader Source"
        CgShader["Cg Shader<br/>Legacy"]
        GLSLShader["GLSL Shader<br/>Primary"]
        HLSLShader["HLSL Shader<br/>DirectX"]
    end
    
    subgraph "Shader Class"
        ShaderBase["Shader<br/>shader.cxx<br/>Language-agnostic"]
        ShaderText["_text map<br/>Source per stage"]
        ShaderCaps["_shader_caps<br/>Feature requirements"]
    end
    
    subgraph "Context Objects"
        GLShaderCtx["GLShaderContext<br/>GLSL compilation"]
        CgShaderCtx["GLCgShaderContext<br/>Cg compilation"]
    end
    
    subgraph "GPU Programs"
        GLSLProgram["glCreateProgram<br/>_glsl_program"]
        CgProgram["cgCreateProgram<br/>_cg_program"]
    end
    
    CgShader --> ShaderBase
    GLSLShader --> ShaderBase
    HLSLShader --> ShaderBase
    
    ShaderBase --> ShaderText
    ShaderBase --> ShaderCaps
    
    ShaderBase --> GLShaderCtx
    ShaderBase --> CgShaderCtx
    
    GLShaderCtx --> GLSLProgram
    CgShaderCtx --> CgProgram
```

**Shader compilation flow:**
1. Application loads shader via `Shader::load()` or `Shader::make()`
2. Source stored in `_text` map indexed by `ShaderType` (vertex, fragment, geometry, etc.)
3. On first use, GSG calls `prepare()` to create backend-specific context
4. `GLShaderContext` constructor compiles and links GLSL program
5. Reflection extracts uniforms and attributes via `glGetActiveUniform()` and `glGetActiveAttrib()`
6. Context caches uniform locations and manages parameter binding

**Sources:** [panda/src/gobj/shader.cxx:35-175](), [panda/src/glstuff/glShaderContext_src.cxx:284-428]()

### Texture Management

Textures follow a prepare-upload-bind pattern:

```mermaid
graph TB
    subgraph "Texture Object"
        TexData["Texture<br/>texture.cxx"]
        RAMImage["_ram_image<br/>System memory"]
        Properties["Format, size, type<br/>_format, _x_size, etc"]
    end
    
    subgraph "Preparation Phase"
        Prepare["prepare()<br/>Create context"]
        TexContext["TextureContext<br/>GPU handle"]
        Upload["Upload to GPU<br/>glTexImage2D"]
    end
    
    subgraph "Usage Phase"
        Bind["Bind to texture unit<br/>glBindTexture"]
        Sampler["Apply sampler state<br/>glTexParameter"]
        Shader["Sample in shader"]
    end
    
    subgraph "Memory Management"
        ReleaseRAM["Release RAM image<br/>Optional"]
        Evict["Evict from VRAM<br/>LRU policy"]
    end
    
    TexData --> RAMImage
    TexData --> Properties
    TexData --> Prepare
    
    Prepare --> TexContext
    TexContext --> Upload
    Upload --> Bind
    Bind --> Sampler
    Sampler --> Shader
    
    Upload --> ReleaseRAM
    TexContext --> Evict
```

**Key texture properties:**
- `_texture_type` - 1D, 2D, 3D, cube map, array, buffer
- `_format` - RGB, RGBA, depth, compressed formats
- `_component_type` - unsigned byte, float, int, etc.
- `_compression` - Off, on, or specific algorithm (DXT, BC7, etc.)
- `_default_sampler` - Filtering, wrapping, anisotropy

**Texture loading supports:**
- Image files (PNG, JPG, DDS, KTX, etc.) via `read()`
- Render-to-texture via `GraphicsOutput::add_render_texture()`
- Procedural generation via `setup_texture()` and `modify_ram_image()`
- Mipmaps (auto-generated or explicit)

**Sources:** [panda/src/gobj/texture.cxx:376-547](), [panda/src/gobj/texture.h:73-212]()

## Platform Abstraction

### GraphicsWindow Hierarchy

Platform-specific windowing is abstracted through the `GraphicsWindow` base class:

```mermaid
graph TB
    subgraph "Abstract Interface"
        GWindow["GraphicsWindow<br/>graphicsWindow.h"]
        GOutput["GraphicsOutput<br/>Base render target"]
    end
    
    subgraph "Windows Platform"
        WinPipe["WinGraphicsPipe<br/>D3D or OpenGL"]
        WinWindow["WinGraphicsWindow<br/>HWND management"]
        WinInput["Win32 input handling"]
    end
    
    subgraph "X11 Platform"
        X11Pipe["x11GraphicsPipe<br/>Xlib display"]
        X11Window["x11GraphicsWindow<br/>XWindow management"]
        X11Input["XInput2 handling"]
    end
    
    subgraph "macOS Platform"
        CocoaPipe["CocoaGraphicsPipe<br/>Cocoa framework"]
        CocoaWindow["CocoaGraphicsWindow<br/>NSWindow wrapper"]
        CocoaInput["Cocoa event handling"]
    end
    
    GOutput --> GWindow
    
    GWindow --> WinWindow
    GWindow --> X11Window
    GWindow --> CocoaWindow
    
    WinPipe --> WinWindow
    WinWindow --> WinInput
    
    X11Pipe --> X11Window
    X11Window --> X11Input
    
    CocoaPipe --> CocoaWindow
    CocoaWindow --> CocoaInput
```

**Platform-specific responsibilities:**
- Window creation and destruction
- Event handling (resize, close, input)
- GL context creation and management
- Buffer swapping (vsync control)
- Fullscreen mode switching

**Sources:** [panda/src/display/graphicsOutput.h:1-50](), High-level diagram references

### GraphicsBuffer and FBOs

Off-screen rendering uses framebuffer objects (FBOs) on OpenGL:

```mermaid
graph LR
    subgraph "Buffer Creation"
        GBuffer["GraphicsBuffer<br/>Render target"]
        FBOSpec["Framebuffer spec<br/>Color/depth/stencil"]
    end
    
    subgraph "FBO Management"
        CreateFBO["glGenFramebuffers<br/>_fbo array"]
        Attachments["Attach textures<br/>glFramebufferTexture2D"]
        Renderbuffers["Or renderbuffers<br/>_rb array"]
    end
    
    subgraph "Rendering"
        BindFBO["glBindFramebuffer<br/>Make active"]
        RenderScene["Draw geometry"]
        Resolve["Blit multisample<br/>glBlitFramebuffer"]
    end
    
    subgraph "Output"
        BoundTexture["Bound texture<br/>Available to shader"]
        Screenshot["Screenshot<br/>glReadPixels"]
    end
    
    GBuffer --> FBOSpec
    FBOSpec --> CreateFBO
    CreateFBO --> Attachments
    CreateFBO --> Renderbuffers
    
    Attachments --> BindFBO
    Renderbuffers --> BindFBO
    BindFBO --> RenderScene
    RenderScene --> Resolve
    
    Resolve --> BoundTexture
    Resolve --> Screenshot
```

**FBO features:**
- Multiple color attachments (MRT)
- Depth and stencil buffers
- Multisample anti-aliasing
- Layered rendering (for array textures and cube maps)
- Shared depth buffers between FBOs

**Sources:** [panda/src/glstuff/glGraphicsBuffer_src.cxx:36-98](), [panda/src/glstuff/glGraphicsBuffer_src.cxx:369-500]()

## Resource Management

### PreparedGraphicsObjects

The `PreparedGraphicsObjects` class manages GPU resource lifecycle:

```mermaid
graph TB
    subgraph "CPU Resources"
        Texture["Texture"]
        VertexData["GeomVertexData"]
        Shader["Shader"]
    end
    
    subgraph "PreparedGraphicsObjects Cache"
        PrepObj["PreparedGraphicsObjects<br/>Per-GSG cache"]
        TexCache["_prepared_textures"]
        VBufCache["_prepared_vertex_buffers"]
        ShaderCache["_prepared_shaders"]
    end
    
    subgraph "GPU Contexts"
        TexCtx["TextureContext<br/>GL texture ID"]
        VBufCtx["VertexBufferContext<br/>GL VBO ID"]
        ShaderCtx["ShaderContext<br/>GL program ID"]
    end
    
    subgraph "Lifecycle"
        Enqueue["enqueue()"]
        Prepare["prepare()"]
        Release["release()"]
        GarbageCollect["Automatic eviction"]
    end
    
    Texture --> PrepObj
    VertexData --> PrepObj
    Shader --> PrepObj
    
    PrepObj --> TexCache
    PrepObj --> VBufCache
    PrepObj --> ShaderCache
    
    TexCache --> TexCtx
    VBufCache --> VBufCtx
    ShaderCache --> ShaderCtx
    
    TexCache --> Enqueue
    Enqueue --> Prepare
    Prepare --> TexCtx
    TexCtx --> Release
    TexCtx --> GarbageCollect
```

**Resource preparation:**
1. Application calls `texture->prepare(prepared_objects)` 
2. Returns `AsyncFuture` for async preparation
3. GSG calls `prepare_now()` when ready
4. Creates backend-specific context object
5. Uploads data to GPU
6. Caches context in `PreparedGraphicsObjects`

**Eviction policy:**
- Tracks active/inactive resident memory
- LRU-based eviction when memory pressure increases
- Released buffers can be cached for reuse (`_support_released_buffer_cache`)

**Sources:** [panda/src/display/graphicsStateGuardian.cxx:150-293](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:680-740]()

## Configuration Variables

Key configuration options affecting the graphics system:

| Variable | Default | Purpose |
|----------|---------|---------|
| `gl-version` | auto | Request specific OpenGL version |
| `gl-debug` | false | Enable OpenGL debug output |
| `gl-check-errors` | false | Call glGetError after operations |
| `gl-validate-shaders` | true | Validate shader programs |
| `compressed-textures` | false | Enable texture compression |
| `texture-quality-level` | normal | Texture quality override |
| `threading-model` | default | Graphics threading configuration |
| `gl-enable-memory-barriers` | true | Issue memory barriers for image access |

**Sources:** [panda/src/glstuff/glmisc_src.cxx:16-26](), [panda/src/gobj/config_gobj.cxx:1-100]()

## Related Systems

- **[Graphics Pipeline](#3.1)** - Details on frame rendering, culling, and draw execution
- **[OpenGL Implementation](#3.2)** - Deep dive into GLGraphicsStateGuardian specifics
- **[Graphics Objects](#3.3)** - Texture, Geom, and vertex data structures
- **[Shader Generation](#3.4)** - Automatic shader synthesis system
- **[Platform Windowing](#3.5)** - Platform-specific window implementations

---

# Page: Graphics Pipeline

# Graphics Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/display/displayRegion.I
- panda/src/display/displayRegion.cxx
- panda/src/display/displayRegion.h
- panda/src/display/graphicsBuffer.cxx
- panda/src/display/graphicsBuffer.h
- panda/src/display/graphicsEngine.I
- panda/src/display/graphicsEngine.cxx
- panda/src/display/graphicsEngine.h
- panda/src/display/graphicsOutput.I
- panda/src/display/graphicsOutput.cxx
- panda/src/display/graphicsOutput.h
- panda/src/display/graphicsStateGuardian.I
- panda/src/display/graphicsStateGuardian.cxx
- panda/src/display/graphicsStateGuardian.h
- panda/src/display/parasiteBuffer.cxx
- panda/src/display/parasiteBuffer.h
- panda/src/display/stereoDisplayRegion.cxx
- panda/src/display/stereoDisplayRegion.h
- panda/src/glstuff/glCgShaderContext_src.I
- panda/src/glstuff/glCgShaderContext_src.cxx
- panda/src/glstuff/glCgShaderContext_src.h
- panda/src/glstuff/glGraphicsBuffer_src.I
- panda/src/glstuff/glGraphicsBuffer_src.cxx
- panda/src/glstuff/glGraphicsBuffer_src.h
- panda/src/glstuff/glGraphicsStateGuardian_src.I
- panda/src/glstuff/glGraphicsStateGuardian_src.cxx
- panda/src/glstuff/glGraphicsStateGuardian_src.h
- panda/src/glstuff/glShaderContext_src.I
- panda/src/glstuff/glShaderContext_src.cxx
- panda/src/glstuff/glShaderContext_src.h
- panda/src/glstuff/glmisc_src.cxx
- panda/src/glstuff/glmisc_src.h
- panda/src/gobj/shader.I
- panda/src/gobj/shader.cxx
- panda/src/gobj/shader.h
- panda/src/gsgbase/graphicsStateGuardianBase.cxx
- panda/src/gsgbase/graphicsStateGuardianBase.h
- tests/display/test_glsl_shader.py

</details>



The Graphics Pipeline in Panda3D is responsible for rendering 3D scenes to windows or offscreen buffers. This page explains the core components of the pipeline, their relationships, and how they work together to render frames.

For information about specific graphics APIs like OpenGL or DirectX, see [OpenGL Implementation](#3.2) and [DirectX Implementation](#3.3). For window system details, see [ShowBase](#5.1).

## Core Components

The Graphics Pipeline is built around several key components that work together in a hierarchical structure:

```mermaid
graph TD
    GE["GraphicsEngine"] --> GO["GraphicsOutput"]
    GO --> GW["GraphicsWindow"]
    GO --> GB["GraphicsBuffer"]
    GW --> DR["DisplayRegion"]
    GB --> DR
    GE --> GSG["GraphicsStateGuardian"]
    DR --> GSG
```

Sources:
- [panda/src/display/graphicsEngine.h]()
- [panda/src/display/graphicsOutput.h]()
- [panda/src/display/graphicsWindow.h]()
- [panda/src/display/displayRegion.h]()

### GraphicsEngine

The `GraphicsEngine` is the central manager of the rendering process, coordinating all outputs and orchestrating the rendering pipeline.

Key responsibilities:
- Creating and managing windows and buffers
- Orchestrating the cull and draw processes
- Managing rendering threads
- Synchronizing frame rendering

```cpp
class GraphicsEngine {
  // Main rendering methods
  void render_frame();
  void open_windows();
  void sync_frame();
  void ready_flip();
  void flip_frame();
  
  // Window management methods
  GraphicsOutput *make_output(...);
  bool remove_window(GraphicsOutput *window);
};
```

The `GraphicsEngine` typically operates as a singleton, accessible via `GraphicsEngine::get_global_ptr()`.

Sources:
- [panda/src/display/graphicsEngine.h:57-64]()
- [panda/src/display/graphicsEngine.cxx:154-180]()

### GraphicsOutput

`GraphicsOutput` is the base class for rendering targets, including windows and offscreen buffers. It defines common functionality for all outputs.

Key methods:
- `begin_frame()`: Prepares the output for rendering
- `end_frame()`: Finalizes rendering for the frame
- `make_display_region()`: Creates a new display region in this output
- `get_display_regions()`: Gets all display regions for this output

`GraphicsOutput` is an abstract class; applications typically use concrete subclasses like `GraphicsWindow` or `GraphicsBuffer`.

Sources:
- [panda/src/display/graphicsOutput.h]()

### GraphicsWindow

`GraphicsWindow` extends `GraphicsOutput` to represent a window on screen. Platform-specific implementations include:
- `WinGraphicsWindow` for Windows
- `X11GraphicsWindow` for X11-based systems (Linux)

These handle:
- Window properties (size, position, fullscreen, etc.)
- Input events (mouse, keyboard)
- Window management (minimize, maximize, close)

```cpp
class GraphicsWindow : public GraphicsOutput {
  const WindowProperties get_properties() const;
  void request_properties(const WindowProperties &properties);
  virtual void process_events();
  virtual bool is_active() const;
};
```

Sources:
- [panda/src/windisplay/winGraphicsWindow.h:64-313]()
- [panda/src/x11display/x11GraphicsWindow.h:26-144]()
- [panda/src/display/graphicsWindow.h:40-311]()

### DisplayRegion

A `DisplayRegion` represents a rectangular region within a `GraphicsOutput` where rendering occurs. Multiple display regions can be created within a single output for effects like split-screen or overlays.

Each `DisplayRegion`:
- Has dimensions specified as fractions of the parent window (0-1)
- Is associated with a camera
- Can be independently enabled/disabled
- Has its own clear settings (color, depth)

```cpp
class DisplayRegion {
  void set_dimensions(PN_stdfloat l, PN_stdfloat r, PN_stdfloat b, PN_stdfloat t);
  void set_camera(const NodePath &camera);
  void set_active(bool active);
  void set_sort(int sort);
  void set_clear_color_active(bool active);
  void set_clear_depth_active(bool active);
};
```

Sources:
- [panda/src/display/displayRegion.h:57-560]()
- [panda/src/display/displayRegion.cxx:34-103]()
- [panda/src/display/displayRegion.I:18-124]()

### GraphicsStateGuardian (GSG)

The `GraphicsStateGuardian` is the interface between Panda3D and the underlying graphics API (OpenGL, DirectX). It handles the actual rendering commands.

The GSG:
- Manages graphics resources (textures, shaders, buffers)
- Translates Panda3D rendering commands to API calls
- Handles graphics state management
- Provides API-specific functionality

Each window or buffer has an associated GSG, and multiple windows can share the same GSG to share resources.

## Rendering Process Flow

The rendering process in Panda3D follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GE as "GraphicsEngine"
    participant GO as "GraphicsOutput"
    participant DR as "DisplayRegion"
    participant GSG as "GraphicsStateGuardian"
    
    App->>GE: render_frame()
    
    GE->>GO: begin_frame()
    GO->>GSG: make_current()
    
    GE->>DR: cull()
    DR->>GSG: setup_scene()
    DR->>GSG: traverse_scene()
    
    GE->>DR: draw()
    DR->>GSG: draw_objects()
    
    GE->>GO: end_frame()
    GO->>GSG: release_current()
    
    GE->>GO: flip_buffer()
    
    GE->>App: return
```

Sources:
- [panda/src/display/graphicsEngine.cxx:111-180]()
- [panda/src/display/graphicsEngine.cxx:231-279]()

The rendering process consists of these main stages:

### 1. Begin Frame

Initializes the rendering context and prepares for rendering:

```cpp
bool GraphicsWindow::begin_frame(FrameMode mode, Thread *current_thread) {
  // Reset the GSG state if this is the first time it has been used
  _gsg->reset_if_new();
  
  // Set up for rendering
  _gsg->set_current_properties(&get_fb_properties());
  return _gsg->begin_frame(current_thread);
}
```

This phase:
- Makes the graphics context current
- Resets the GSG state if necessary
- Prepares buffers for rendering

Sources:
- [panda/src/x11display/x11GraphicsWindow.cxx:231-257]()

### 2. Cull Phase

Determines which objects are visible and should be rendered:

```cpp
void GraphicsEngine::cull_to_bins(GraphicsOutput *win, GraphicsStateGuardian *gsg,
                                 DisplayRegion *dr, SceneSetup *scene_setup,
                                 CullResult *cull_result, Thread *current_thread) {
  // Set up cull traverser
  CullTraverser *trav = dr->get_cull_traverser();
  trav->set_scene(scene_setup, gsg, dr);
  
  // Traverse the scene graph
  trav->traverse_below(scene_setup->get_scene_root());
  
  // Get the resulting CullableObjects
  cull_result->finish_cull(trav, scene_setup, current_thread);
}
```

The cull phase:
- Sets up the scene based on the camera
- Traverses the scene graph
- Determines which objects are within the view frustum
- Sorts objects for rendering
- Creates CullableObjects for visible geometry

Sources:
- [panda/src/display/graphicsEngine.cxx:164-168]()

### 3. Draw Phase

Renders the visible objects to the display:

```cpp
void GraphicsEngine::draw_bins(const Windows &wlist, Thread *current_thread) {
  // For each window and display region...
  // Draw the sorted objects
  _draw_pcollector.start();
  dr->get_cull_result(current_thread)->draw(current_thread);
  _draw_pcollector.stop();
}
```

The draw phase:
- Binds the render target
- Sets the appropriate graphics state
- Issues draw commands for visible objects
- Processes any post-processing effects

Sources:
- [panda/src/display/graphicsEngine.cxx:168-169]()

### 4. End Frame

Finalizes rendering and prepares for buffer flip:

```cpp
void GraphicsWindow::end_frame(FrameMode mode, Thread *current_thread) {
  if (mode == FM_render) {
    // Copy to textures if needed
    copy_to_textures();
  }

  // End the frame in the GSG
  _gsg->end_frame(current_thread);

  if (mode == FM_render) {
    // Trigger a buffer flip
    trigger_flip();
  }
}
```

This phase:
- Completes all rendering operations
- Copies rendered content to textures if needed
- Releases the graphics context
- Signals that the frame is ready to be displayed

Sources:
- [panda/src/x11display/x11GraphicsWindow.cxx:264-280]()

### 5. Flip Buffer

Swaps the back and front buffers to display the rendered frame:

```cpp
void GraphicsWindow::trigger_flip() {
  // Platform-specific buffer flip operations
  // For Windows:
  InvalidateRect(_hWnd, nullptr, FALSE);
  
  // For X11:
  // The swap buffer operation is handled by the GSG
}
```

This phase:
- Swaps the back and front buffers (in double-buffered setups)
- Makes the rendered frame visible to the user

Sources:
- [panda/src/windisplay/winGraphicsWindow.cxx:499-515]()

## Threading Models

Panda3D supports different threading models for rendering:

```mermaid
graph TD
    subgraph "Single Threaded"
    ST["App, Cull & Draw"]
    end
    
    subgraph "Cull-Draw"
    CD_A["App Thread"]
    CD_CD["Cull & Draw Thread"]
    
    CD_A --> CD_CD
    end
    
    subgraph "App-Cull-Draw"
    ACD_A["App Thread"]
    ACD_C["Cull Thread"]
    ACD_D["Draw Thread"]
    
    ACD_A --> ACD_C
    ACD_A --> ACD_D
    ACD_C --> ACD_D
    end
```

The available threading models are:
- **Single Threaded**: Everything runs in one thread
- **Cull-Draw**: App thread separate from cull-draw thread
- **App-Cull-Draw**: Custom configuration with separate app, cull, and draw threads

```cpp
void GraphicsEngine::set_threading_model(const GraphicsThreadingModel &threading_model) {
  if (!Thread::is_threading_supported()) {
    if (!threading_model.is_single_threaded()) {
      display_cat.warning()
        << "Threading model " << threading_model
        << " requested but threading is not available. Ignoring.\n";
      return;
    }
  }
  
  ReMutexHolder holder(_lock);
  _threading_model = threading_model;
}
```

Sources:
- [panda/src/display/graphicsEngine.cxx:202-228]()
- [panda/src/display/graphicsEngine.h:276-337]()

## DisplayRegion Management

DisplayRegions can be created and configured within a GraphicsOutput:

```mermaid
graph TD
    GO["GraphicsOutput"]
    DR1["DisplayRegion 1<br>(0,1,0,0.5)"]
    DR2["DisplayRegion 2<br>(0,1,0.5,1)"]
    DR3["DisplayRegion 3<br>(0.8,1,0.8,1)"]
    
    GO --> DR1
    GO --> DR2
    GO --> DR3
    
    DR1 -- "Camera 1" --> SC1["Scene 1"]
    DR2 -- "Camera 2" --> SC2["Scene 2"]
    DR3 -- "HUD Camera" --> HUD["HUD Elements"]
```

DisplayRegions can be:
- Created with specific dimensions (as fractions of the window)
- Associated with different cameras
- Configured with different clear operations (color, depth)
- Layered for effects like HUDs, multiple viewports, etc.

```cpp
void DisplayRegion::set_dimensions(int i, const LVecBase4 &dimensions) {
  Thread *current_thread = Thread::get_current_thread();
  CDWriter cdata(_cycler, true, current_thread);

  cdata->_regions[i]._dimensions = dimensions;

  if (_window != nullptr && _window->has_size()) {
    do_compute_pixels(i, _window->get_fb_x_size(), _window->get_fb_y_size(), cdata);
  }
}
```

Sources:
- [panda/src/display/displayRegion.cxx:105-115]()
- [panda/src/display/displayRegion.h:69-83]()
- [panda/src/display/displayRegion.I:60-86]()

## Auto-Flip Feature

The GraphicsEngine provides an auto-flip feature that controls when buffer flips occur:

```cpp
void GraphicsEngine::set_auto_flip(bool auto_flip) {
  _auto_flip = auto_flip;
}
```

When auto-flip is enabled (the default):
- Windows flip buffers immediately after rendering completes
- This provides the fastest display update

When auto-flip is disabled:
- Windows wait until `flip_frame()` is explicitly called
- This allows synchronizing multiple windows to flip together

Sources:
- [panda/src/display/graphicsEngine.I:36-40]()

## Window Creation Process

Creating a window involves several steps:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GE as "GraphicsEngine"
    participant Pipe as "GraphicsPipe"
    participant Win as "GraphicsWindow"
    participant GSG as "GraphicsStateGuardian"
    
    App->>GE: make_output(pipe, properties)
    GE->>Pipe: make_output(properties)
    Pipe-->>GE: window
    GE->>Win: open_window()
    Win->>GSG: create_if_needed()
    Win-->>GE: success
    GE-->>App: window
```

The key method is the GraphicsEngine's `make_output()`:

```cpp
GraphicsOutput *GraphicsEngine::make_output(GraphicsPipe *pipe,
                                           const string &name, int sort,
                                           const FrameBufferProperties &fb_prop,
                                           const WindowProperties &win_prop,
                                           int flags,
                                           GraphicsStateGuardian *gsg,
                                           GraphicsOutput *host) {
  // Create window object through pipe
  PT(GraphicsOutput) window = pipe->make_output(name, fb_prop, win_prop, 
                                               flags, this, gsg, host);
  
  // Open window and initialize
  window->_sort = sort;
  do_add_window(window);
  open_windows();
  
  return window;
}
```

Sources:
- [panda/src/display/graphicsEngine.cxx:262-479]()

## Conclusion

The Panda3D Graphics Pipeline provides a flexible framework for rendering 3D scenes. Understanding the components and their interactions allows for effective management of rendering in Panda3D applications. This architecture supports features like multiple windows, offscreen rendering, display regions, and advanced effects through its modular design.

For more information on related topics:
- For texture management, see [Texture System](#3.4)
- For shader generation, see [Shader Generation](#3.5)
- For scene graph management, see [Scene Graph](#5.3)

---

# Page: OpenGL Implementation

# OpenGL Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/display/displayRegion.I
- panda/src/display/displayRegion.cxx
- panda/src/display/displayRegion.h
- panda/src/display/graphicsBuffer.cxx
- panda/src/display/graphicsBuffer.h
- panda/src/display/graphicsEngine.I
- panda/src/display/graphicsEngine.cxx
- panda/src/display/graphicsEngine.h
- panda/src/display/graphicsOutput.I
- panda/src/display/graphicsOutput.cxx
- panda/src/display/graphicsOutput.h
- panda/src/display/graphicsStateGuardian.I
- panda/src/display/graphicsStateGuardian.cxx
- panda/src/display/graphicsStateGuardian.h
- panda/src/display/parasiteBuffer.cxx
- panda/src/display/parasiteBuffer.h
- panda/src/display/stereoDisplayRegion.cxx
- panda/src/display/stereoDisplayRegion.h
- panda/src/glstuff/glCgShaderContext_src.I
- panda/src/glstuff/glCgShaderContext_src.cxx
- panda/src/glstuff/glCgShaderContext_src.h
- panda/src/glstuff/glGraphicsBuffer_src.I
- panda/src/glstuff/glGraphicsBuffer_src.cxx
- panda/src/glstuff/glGraphicsBuffer_src.h
- panda/src/glstuff/glGraphicsStateGuardian_src.I
- panda/src/glstuff/glGraphicsStateGuardian_src.cxx
- panda/src/glstuff/glGraphicsStateGuardian_src.h
- panda/src/glstuff/glShaderContext_src.I
- panda/src/glstuff/glShaderContext_src.cxx
- panda/src/glstuff/glShaderContext_src.h
- panda/src/glstuff/glmisc_src.cxx
- panda/src/glstuff/glmisc_src.h
- panda/src/gobj/shader.I
- panda/src/gobj/shader.cxx
- panda/src/gobj/shader.h
- panda/src/gsgbase/graphicsStateGuardianBase.cxx
- panda/src/gsgbase/graphicsStateGuardianBase.h
- tests/display/test_glsl_shader.py

</details>



This document provides a deep dive into `GLGraphicsStateGuardian`, the core class that implements Panda3D's OpenGL rendering backend. It covers OpenGL state management, extension loading, shader compilation, and resource contexts. For the general graphics architecture, see [Graphics Pipeline](#3.1), and for automatic shader generation, see [Shader Generation](#3.4).

## GLGraphicsStateGuardian Overview

`GLGraphicsStateGuardian` (CLP(GraphicsStateGuardian) in template form) is Panda3D's primary interface to OpenGL. It inherits from `GraphicsStateGuardian` and adds OpenGL-specific functionality including state caching, extension management, and resource context creation.

**Class Hierarchy and Key Classes**

```mermaid
graph TB
    GSG["GraphicsStateGuardian<br/>(base class)"]
    GLGSG["GLGraphicsStateGuardian<br/>(glGraphicsStateGuardian_src.cxx)"]
    
    GLGSG_h["Key Member Variables"]
    Extensions["_extensions<br/>set&lt;string&gt;"]
    StateCache["_state_mask<br/>_state_rs<br/>_inv_state_mask"]
    FunctionPtrs["Extension Function Pointers<br/>_glActiveTexture<br/>_glUseProgram<br/>_glBindFramebuffer<br/>etc."]
    
    GSG --> GLGSG
    GLGSG --> GLGSG_h
    GLGSG_h --> Extensions
    GLGSG_h --> StateCache
    GLGSG_h --> FunctionPtrs
    
    GLShaderCtx["GLShaderContext<br/>(glShaderContext_src.cxx)"]
    GLTexCtx["GLTextureContext<br/>(texture context)"]
    GLBufferCtx["GLBufferContext<br/>(buffer context)"]
    GLGeomCtx["GeomContext<br/>(geometry context)"]
    
    GLGSG --> GLShaderCtx
    GLGSG --> GLTexCtx
    GLGSG --> GLBufferCtx
    GLGSG --> GLGeomCtx
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.h:1-300](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:680-762](), [panda/src/display/graphicsStateGuardian.h:64-120]()

### Initialization Sequence

The `GLGraphicsStateGuardian` is initialized through a multi-stage process:

```mermaid
sequenceDiagram
    participant App
    participant Engine as GraphicsEngine
    participant GLGSG as GLGraphicsStateGuardian
    participant GL as OpenGL
    
    App->>Engine: make_output()
    Engine->>GLGSG: Create GSG
    GLGSG->>GLGSG: Constructor initialization
    Note over GLGSG: Set _error_count=0<br/>_check_errors=gl_check_errors<br/>_core_profile=true
    
    Engine->>GLGSG: reset()
    GLGSG->>GL: glGetString(GL_VERSION)
    GL-->>GLGSG: Version string
    GLGSG->>GLGSG: query_gl_version()
    GLGSG->>GLGSG: Parse _gl_version_major, _gl_version_minor
    
    GLGSG->>GL: Query extensions
    GLGSG->>GLGSG: save_extensions()
    GLGSG->>GLGSG: get_extra_extensions()
    
    GLGSG->>GLGSG: Load extension function pointers
    Note over GLGSG: get_extension_func() for each
    
    GLGSG->>GLGSG: Set capability flags
    Note over GLGSG: _supports_multisample<br/>_supports_glsl<br/>_max_texture_stages etc.
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:680-740](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:812-950]()

## Extension Loading and Function Pointer Management

Extension loading is critical to accessing modern OpenGL features. The `GLGraphicsStateGuardian` uses a two-stage approach: detecting available extensions and loading their function pointers.

**Extension Detection Flow**

```mermaid
flowchart TD
    A["reset() called"] --> B["query_gl_version()"]
    B --> C["glGetString(GL_VERSION)"]
    C --> D["Parse _gl_version_major<br/>_gl_version_minor"]
    
    D --> E{"OpenGL >= 3.0?"}
    E -->|Yes| F["Use glGetStringi()"]
    E -->|No| G["Use glGetString(GL_EXTENSIONS)"]
    
    F --> H["glGetIntegerv(GL_NUM_EXTENSIONS)"]
    H --> I["Loop: glGetStringi(GL_EXTENSIONS, i)"]
    I --> J["Insert into _extensions set"]
    
    G --> K["Parse space-separated string"]
    K --> J
    
    J --> L["get_extra_extensions()"]
    L --> M["report_extensions()"]
    M --> N["Load function pointers"]
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:860-894](), [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:812-866]()

### Extension Function Pointer Loading

The GSG maintains function pointers for all extension functions, initializing them with either real implementations or null stubs:

**Key Function Pointer Members**

| Category | Function Pointers | Purpose |
|----------|------------------|---------|
| Multitexture | `_glActiveTexture` | Texture unit selection |
| Shaders | `_glCreateShader`, `_glCompileShader`, `_glLinkProgram`, `_glUseProgram` | GLSL shader management |
| FBO | `_glGenFramebuffers`, `_glBindFramebuffer`, `_glFramebufferTexture2D` | Framebuffer objects |
| VBO | `_glGenBuffers`, `_glBindBuffer`, `_glBufferData` | Vertex/index buffers |
| VAO | `_glGenVertexArrays`, `_glBindVertexArray` | Vertex array objects |
| Query | `_glGenQueries`, `_glBeginQuery`, `_glEndQuery` | Occlusion/timer queries |
| Uniform Buffers | `_glBindBufferBase`, `_glUniformBlockBinding` | Uniform buffer objects |

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.h:800-1200]()

The GSG uses `get_extension_func()` to retrieve function pointers, falling back to null implementations when unavailable:

```cpp
// Example from glGraphicsStateGuardian_src.cxx
if (is_at_least_gl_version(1, 4)) {
  _supports_point_parameters = true;
  _glPointParameterfv = (PFNGLPOINTPARAMETERFVPROC)
    get_extension_func("glPointParameterfv");
} else {
  _glPointParameterfv = null_glPointParameterfv;
}
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:1071-1092]()

### Capability Detection

Based on version and extensions, the GSG sets capability flags that affect rendering behavior:

```mermaid
graph TD
    ExtCheck["Extension/Version Check"]
    
    ExtCheck --> MS["_supports_multisample"]
    ExtCheck --> GS["_supports_geometry_shaders"]
    ExtCheck --> TS["_supports_tessellation_shaders"]
    ExtCheck --> CS["_supports_compute_shaders"]
    ExtCheck --> UBO["_supports_uniform_buffers"]
    ExtCheck --> SSBO["_supports_shader_buffers"]
    ExtCheck --> DSA["_supports_direct_state_access"]
    ExtCheck --> BC["_supports_bindless_texture"]
    
    MS --> |"GL_ARB_multisample"| MSVal["true/false"]
    GS --> |"GL >= 3.2 or<br/>GL_ARB_geometry_shader4"| GSVal["true/false"]
    TS --> |"GL >= 4.0 or<br/>GL_ARB_tessellation_shader"| TSVal["true/false"]
    CS --> |"GL >= 4.3 or<br/>GL_ARB_compute_shader"| CSVal["true/false"]
    UBO --> |"GL >= 3.1 or<br/>GL_ARB_uniform_buffer_object"| UBOVal["true/false"]
    SSBO --> |"GL >= 4.3 or<br/>GL_ARB_shader_storage_buffer_object"| SSBOVal["true/false"]
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:1095-1300]()

## OpenGL State Management

State management is critical for performance. The `GLGraphicsStateGuardian` tracks OpenGL state to avoid redundant API calls.

**State Caching Architecture**

```mermaid
graph TB
    RSIn["RenderState (input)"]
    CachedState["Cached State<br/>_state_rs<br/>_state_mask"]
    
    RSIn --> Comp{"State Changed?"}
    Comp -->|No| Skip["Skip GL calls"]
    Comp -->|Yes| Diff["Compute Difference"]
    
    Diff --> Attribs["Check Individual Attribs"]
    Attribs --> ColorA["ColorAttrib"]
    Attribs --> TexA["TextureAttrib"]
    Attribs --> ShaderA["ShaderAttrib"]
    Attribs --> DepthA["DepthTestAttrib"]
    Attribs --> BlendA["ColorBlendAttrib"]
    
    ColorA --> |"Changed"| GLColor["glColor4f()"]
    TexA --> |"Changed"| GLTex["glBindTexture()"]
    ShaderA --> |"Changed"| GLShader["glUseProgram()"]
    DepthA --> |"Changed"| GLDepth["glDepthFunc()"]
    BlendA --> |"Changed"| GLBlend["glBlendFunc()"]
    
    GLColor --> UpdateCache["Update _state_rs"]
    GLTex --> UpdateCache
    GLShader --> UpdateCache
    GLDepth --> UpdateCache
    GLBlend --> UpdateCache
    
    UpdateCache --> Done["Ready for Draw"]
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:812-858]()

### State Tracking Members

The GSG maintains several members for state tracking:

| Member | Type | Purpose |
|--------|------|---------|
| `_state_rs` | `WCPT(RenderState)` | Currently applied RenderState |
| `_state_mask` | `BitMask` | Bits for state components that are set |
| `_inv_state_mask` | `BitMask` | Mask of components the GSG cares about |
| `_color_attrib` | `CPT(ColorAttrib)` | Cached color attribute |
| `_texture_attrib` | `CPT(TextureAttrib)` | Cached texture attribute |
| `_shader_attrib` | `CPT(ShaderAttrib)` | Cached shader attribute |

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.h:1800-1900]()

The `reset()` method initializes `_inv_state_mask` to indicate which state components the GSG tracks:

```cpp
// From glGraphicsStateGuardian_src.cxx reset()
_inv_state_mask.clear_bit(ShaderAttrib::get_class_slot());
_inv_state_mask.clear_bit(AntialiasAttrib::get_class_slot());
_inv_state_mask.clear_bit(ClipPlaneAttrib::get_class_slot());
_inv_state_mask.clear_bit(ColorAttrib::get_class_slot());
// ... etc
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:822-857]()

## Shader Context Management

`GLShaderContext` manages the lifecycle of GLSL shader programs. Each `Shader` object can have multiple `GLShaderContext` instances (one per GSG).

**GLShaderContext Class Structure**

```mermaid
classDiagram
    class ShaderContext {
        <<abstract>>
        +bind(gsg)
        +unbind()
        +issue_parameters(altered)
    }
    
    class GLShaderContext {
        -_glsl_program: GLuint
        -_glsl_shaders: GLSLShaders
        -_validated: bool
        -_enabled_attribs: BitMask32
        -_color_attrib_index: GLint
        -_transform_table_index: GLint
        -_mat_part_cache: LVecBase4f*
        +glsl_compile_and_link(): bool
        +reflect_attribute(i, name_buf, name_buflen)
        +reflect_uniform(i, name_buf, name_buflen)
        +reflect_uniform_block(i, block_name, ...)
        +bind(gsg)
        +issue_parameters(altered)
    }
    
    ShaderContext <|-- GLShaderContext
```

Sources: [panda/src/glstuff/glShaderContext_src.h:30-142]()

### GLSL Compilation and Linking

**Compilation Process**

```mermaid
flowchart TD
    A["GLShaderContext()"] --> B["glsl_compile_and_link()"]
    
    B --> C["For each ShaderType"]
    C --> D["glsl_compile_shader(type)"]
    
    D --> E["glCreateShader(type)"]
    E --> F["glShaderSource()"]
    F --> G["glCompileShader()"]
    G --> H["glGetShaderiv(GL_COMPILE_STATUS)"]
    
    H --> I{"Compiled?"}
    I -->|No| J["glsl_report_shader_errors()"]
    I -->|Yes| K["Store in _glsl_shaders"]
    
    J --> End1["Compilation Failed"]
    
    K --> L["All types compiled?"]
    L -->|No| C
    L -->|Yes| M["glCreateProgram()"]
    
    M --> N["For each shader:<br/>glAttachShader()"]
    N --> O["glLinkProgram()"]
    O --> P["glGetProgramiv(GL_LINK_STATUS)"]
    
    P --> Q{"Linked?"}
    Q -->|No| R["glsl_report_program_errors()"]
    Q -->|Yes| S["Reflect attributes/uniforms"]
    
    R --> End2["Link Failed"]
    S --> End3["Success"]
```

Sources: [panda/src/glstuff/glShaderContext_src.cxx:284-323]()

### Shader Reflection

After linking, the context reflects on the shader interface to discover inputs and outputs:

**Attribute Reflection**

```mermaid
flowchart LR
    A["glGetProgramiv(GL_ACTIVE_ATTRIBUTES)"] --> B["For each attribute"]
    B --> C["glGetActiveAttrib()"]
    C --> D["glGetAttribLocation()"]
    D --> E{"Has p3d_ prefix?"}
    
    E -->|Yes| F["Map to standard attribute<br/>p3d_Vertex -> vertex<br/>p3d_Normal -> normal<br/>p3d_Color -> color<br/>p3d_MultiTexCoord0 -> texcoord"]
    E -->|No| G["Custom attribute<br/>Create ShaderVarSpec"]
    
    F --> H["Add to _shader->_var_spec"]
    G --> H
```

Sources: [panda/src/glstuff/glShaderContext_src.cxx:434-613]()

**Uniform Reflection**

```mermaid
flowchart TD
    A["glGetProgramiv(GL_ACTIVE_UNIFORMS)"] --> B["For each uniform"]
    B --> C["glGetActiveUniform()"]
    C --> D["glGetUniformLocation()"]
    D --> E{"Has p3d_ prefix?"}
    
    E -->|Yes| F["Built-in uniform"]
    E -->|No| G["Custom uniform"]
    
    F --> H{"Matrix uniform?"}
    H -->|Yes| I["p3d_ModelViewProjectionMatrix<br/>p3d_ModelViewMatrix<br/>p3d_ProjectionMatrix<br/>etc."]
    H -->|No| J["Other p3d_ uniform"]
    
    I --> K["Create ShaderMatSpec<br/>Set transformation chain"]
    J --> L["Store in shader tables"]
    G --> M["Create ShaderTexSpec or<br/>add to parameter list"]
    
    K --> N["Add to _shader->_mat_spec"]
    M --> O["Add to _shader->_tex_spec or<br/>shader input bindings"]
```

Sources: [panda/src/glstuff/glShaderContext_src.cxx:784-1100]()

The reflection process also handles:
- **Uniform blocks** via `glGetActiveUniformBlock()` and related queries
- **Sampler uniforms** mapping them to texture stages
- **Shader storage blocks** (for compute shaders) via `glGetProgramResourceName()`

Sources: [panda/src/glstuff/glShaderContext_src.cxx:620-778]()

### Parameter Binding and Updates

When rendering, `issue_parameters()` updates shader uniforms based on the current state:

```cpp
// Simplified from glShaderContext_src.cxx
void GLShaderContext::issue_parameters(int altered) {
  // Update matrix uniforms
  for (auto &spec : _shader->_mat_spec) {
    LMatrix4 mat = compute_matrix(spec);
    _glgsg->_glUniformMatrix4fv(spec._id._seqno, 1, GL_FALSE, mat.get_data());
  }
  
  // Update vector uniforms
  for (auto &spec : _shader->_ptr_spec) {
    const ShaderInput *input = _shader_attrib->get_shader_input(spec._id._name);
    if (input) {
      // ... upload value via glUniform* ...
    }
  }
  
  // Update texture samplers
  // ... handled separately in update_shader_texture_bindings() ...
}
```

Sources: [panda/src/glstuff/glShaderContext_src.cxx:1200-1600]()

## Framebuffer Objects and Render-to-Texture

Panda3D uses OpenGL's Framebuffer Object (FBO) extension to implement render-to-texture functionality. This is primarily handled by the `GLGraphicsBuffer` class.

```mermaid
flowchart TD
    A["GLGraphicsBuffer"] --> B["Create FBOs"]
    B --> C{"Multisampling Needed?"}
    C -->|"Yes"| D["Create Multisample FBO"]
    C -->|"No"| E["Create Regular FBO"]
    D --> F["Attach Render Targets"]
    E --> F
    F --> G["Attach Color Textures"]
    F --> H["Attach Depth/Stencil"]
    G --> I["Check FBO Completeness"]
    H --> I
    I --> J["Bind for Rendering"]
    J --> K["Render Scene"]
    K --> L{"Using Multisample?"}
    L -->|"Yes"| M["Resolve Multisample"]
    L -->|"No"| N["Done"]
    M --> N
```

Sources: [panda/src/glstuff/glGraphicsBuffer_src.cxx:369-580]().

The FBO implementation supports:

1. Multiple color attachments
2. Depth and stencil attachments
3. Multisampling with automatic resolve
4. Various texture formats

```cpp
void CLP(GraphicsBuffer)::
rebuild_bitplanes() {
  // ...
  
  // Create FBOs
  if (_rbm[RTP_color] || _rbm[RTP_depth] || _rbm[RTP_stencil]) {
    if (_use_depth_stencil) {
      // Create combined depth-stencil renderbuffer
      _glgsg->_glGenRenderbuffers(1, &_rbm[RTP_depth_stencil]);
      _glgsg->_glBindRenderbuffer(GL_RENDERBUFFER, _rbm[RTP_depth_stencil]);
      _glgsg->_glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_STENCIL,
                                   _rb_size_x, _rb_size_y);
    } else {
      // Create separate depth and stencil renderbuffers
      // ...
    }
    
    // Create and bind the FBO
    _glgsg->_glGenFramebuffers(1, &_fbo[0]);
    _glgsg->_glBindFramebuffer(GL_FRAMEBUFFER, _fbo[0]);
    
    // Attach textures and renderbuffers
    // ...
  }
  
  // ...
}
```

Sources: [panda/src/glstuff/glGraphicsBuffer_src.cxx:500-580]().

## Texture Management

Texture management is a crucial part of the OpenGL implementation. The `GLGraphicsStateGuardian` class handles texture creation, binding, and updates.

```mermaid
flowchart TD
    A["Texture Creation"] --> B["Determine GL Texture Type"]
    B --> C["Create GL Texture"]
    C --> D["Set Texture Parameters"]
    D --> E["Upload Texture Data"]
    E --> F["Generate Mipmaps"]
    
    G["Texture Update"] --> H["Bind Texture"]
    H --> I["Check for Changes"]
    I --> J["Update Parameters if Changed"]
    I --> K["Update Image if Changed"]
    K --> L["Generate Mipmaps if Needed"]
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:2000-3000]().

The system supports various texture types:

1. 2D textures
2. 3D textures
3. Cube maps
4. 2D texture arrays
5. Buffer textures

And various texture parameters:

1. Filtering (nearest, linear, mipmapping)
2. Wrapping (repeat, clamp, mirror)
3. Border color
4. Anisotropic filtering

## Resource Contexts

The GSG manages OpenGL resources through context objects that handle GPU resource lifecycle.

**Context Object Hierarchy**

```mermaid
graph TB
    PreparedObjects["PreparedGraphicsObjects<br/>(base system)"]
    
    TexContext["TextureContext<br/>(GLTextureContext)"]
    VBContext["VertexBufferContext<br/>(GLVertexBufferContext)"]
    IBContext["IndexBufferContext<br/>(GLIndexBufferContext)"]
    ShaderContext["ShaderContext<br/>(GLShaderContext)"]
    BuffContext["BufferContext<br/>(GLBufferContext)"]
    GeomContext["GeomContext"]
    
    PreparedObjects --> TexContext
    PreparedObjects --> VBContext
    PreparedObjects --> IBContext
    PreparedObjects --> ShaderContext
    PreparedObjects --> BuffContext
    PreparedObjects --> GeomContext
    
    TexContext --> GLID1["_index: GLuint<br/>(texture ID)"]
    VBContext --> GLID2["_index: GLuint<br/>(VBO ID)"]
    IBContext --> GLID3["_index: GLuint<br/>(IBO ID)"]
    ShaderContext --> GLID4["_glsl_program: GLuint"]
    BuffContext --> GLID5["_index: GLuint<br/>(buffer ID)"]
```

Sources: [panda/src/gsgbase/graphicsStateGuardianBase.h](), [panda/src/display/graphicsStateGuardian.h]()

### Texture Contexts

`GLTextureContext` manages OpenGL texture objects:

**Texture Upload Process**

```mermaid
sequenceDiagram
    participant App
    participant GSG as GLGraphicsStateGuardian
    participant TexCtx as GLTextureContext
    participant GL as OpenGL
    
    App->>GSG: bind texture for draw
    GSG->>GSG: prepare_texture(Texture*)
    GSG->>TexCtx: Get or create context
    
    alt Texture not uploaded
        TexCtx->>GL: glGenTextures(1, &_index)
        TexCtx->>GL: glBindTexture(target, _index)
        TexCtx->>GL: glTexParameteri() (filtering, wrapping)
        
        alt Using glTexStorage
            TexCtx->>GL: glTexStorage2D(levels, format, w, h)
        else Legacy path
            TexCtx->>GL: glTexImage2D(level, format, w, h, data)
        end
        
        alt Has mipmaps
            TexCtx->>GL: glGenerateMipmap(target)
        end
    else Texture already uploaded
        TexCtx->>GL: glBindTexture(target, _index)
    end
    
    GSG->>GL: Draw using texture
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:2500-3500]()

### Buffer Contexts

`GLBufferContext` manages VBOs, IBOs, and SSBOs:

| Context Type | OpenGL Object | Usage |
|--------------|---------------|-------|
| VertexBufferContext | VBO (GL_ARRAY_BUFFER) | Vertex attribute data |
| IndexBufferContext | IBO (GL_ELEMENT_ARRAY_BUFFER) | Index data for indexed draws |
| BufferContext | SSBO/UBO (GL_SHADER_STORAGE_BUFFER) | Shader storage buffers |

**VBO Update Process**

```mermaid
flowchart LR
    A["GeomVertexData changed"] --> B["Mark buffer modified"]
    B --> C["Next draw call"]
    C --> D["prepare_vertex_buffer()"]
    D --> E{"Context exists?"}
    
    E -->|No| F["Create new context<br/>glGenBuffers()"]
    E -->|Yes| G{"Data changed?"}
    
    F --> H["glBindBuffer(GL_ARRAY_BUFFER)"]
    G -->|Yes| H
    G -->|No| Skip["Skip upload"]
    
    H --> I["glBufferData() or<br/>glBufferSubData()"]
    I --> J["Update context timestamp"]
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:4000-5000]()

### Geometry Contexts

`GeomContext` tracks the state of prepared geometry, including associated vertex and index buffer contexts:

```cpp
// GeomContext structure (conceptual)
class GeomContext {
  VertexBufferContext *_vbc;
  IndexBufferContext *_ibc;
  UpdateSeq _data_seq;  // Tracks when data last changed
  // ...
};
```

Sources: [panda/src/gsgbase/geomContext.h]()

## Performance Optimization

The GLGraphicsStateGuardian employs multiple strategies to optimize rendering performance.

### State Caching

Redundant OpenGL state changes are expensive. The GSG caches state to avoid them:

```cpp
// Example: Depth test state management
void GLGraphicsStateGuardian::do_issue_depth_test() {
  const DepthTestAttrib *target = _target_rs->get_depth_test();
  
  if (_depth_test != target) {
    _depth_test = target;
    
    if (_depth_test->get_mode() == DepthTestAttrib::M_none) {
      glDisable(GL_DEPTH_TEST);
    } else {
      glEnable(GL_DEPTH_TEST);
      glDepthFunc(get_depth_func(_depth_test->get_mode()));
    }
  }
}
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx]()

### Batching and Draw Call Reduction

The GSG batches primitives when possible:

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| Display Lists | `_display_list_*` (legacy) | Batch static geometry |
| Instancing | `glDrawElementsInstanced()` | Render multiple instances |
| Primitive Restart | `GL_PRIMITIVE_RESTART` | Batch triangle strips |
| Indirect Draw | `glDrawArraysIndirect()` | GPU-driven rendering |

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:6000-8000]()

### PStats Integration

The GSG includes extensive PStats collectors for performance profiling:

```cpp
// Key PStats collectors from glGraphicsStateGuardian_src.cxx
PStatCollector _load_display_list_pcollector;
PStatCollector _texture_update_pcollector;
PStatCollector _vertex_array_update_pcollector;
PStatCollector _fbo_bind_pcollector;
PStatCollector _memory_barrier_pcollector;
PStatCollector _wait_fence_pcollector;
```

These track:
- Texture uploads and updates
- Vertex array object bindings
- FBO bindings and checks
- Memory barriers for compute shaders
- Synchronization wait times

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:92-103]()

## Error Handling and Debugging

The OpenGL implementation includes robust error handling and debugging features, especially when `gl_debug` is enabled:

```cpp
void CLP(GraphicsStateGuardian)::
debug_callback(GLenum source, GLenum type, GLuint id, GLenum severity, 
               GLsizei length, const GLchar *message, GLvoid *userParam) {
  // Determine how to map the severity level
  NotifySeverity level;
  switch (severity) {
  case GL_DEBUG_SEVERITY_HIGH:
    level = NS_error;
    break;
  case GL_DEBUG_SEVERITY_MEDIUM:
    // ...
  }
  
  string msg_str(message, length);
  GLCAT.out(level) << msg_str << "\n";
  
  // Optionally abort on serious errors
  if (level >= gl_debug_abort_level.get_value()) {
    abort();
  }
}
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:768-807]().

## Configuration Options

The OpenGL implementation has numerous configuration options that can be set through the Config.prc file:

```
gl-version # Request a specific OpenGL version
gl-debug # Enable OpenGL debugging
gl-debug-synchronous # Make debug output synchronous
gl-debug-object-labels # Enable object labels for debugging
gl-force-depth-stencil # Force combined depth-stencil attachments
gl-support-fbo # Enable/disable FBO support
gl-support-shadow-filter # Enable/disable shadow filtering
```

Sources: [panda/src/glstuff/glmisc_src.cxx:16-86]().

## OpenGL ES Support

Panda3D supports OpenGL ES through specialized versions of the same classes. The implementation adapts to the limitations of OpenGL ES, such as:

1. Limited shader capabilities
2. No fixed-function pipeline in OpenGL ES 2+
3. Different extension support
4. Limited texture format support

This is primarily handled through preprocessor directives and compatibility macros:

```cpp
#ifdef OPENGLES_2
#define _glBlendEquation glBlendEquation
#define _glBlendEquationSeparate glBlendEquationSeparate
#define _glBlendFuncSeparate glBlendFuncSeparate
#define _glBlendColor glBlendColor
#else
static void APIENTRY
null_glBlendEquation(GLenum) {
}
// ...
#endif
```

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:152-170]().

The OpenGL implementation provides a robust and flexible rendering backend for Panda3D, supporting a wide range of hardware, platforms, and rendering techniques.

---

# Page: Graphics Objects

# Graphics Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/gobj/config_gobj.cxx
- panda/src/gobj/config_gobj.h
- panda/src/gobj/geom.I
- panda/src/gobj/geom.cxx
- panda/src/gobj/geom.h
- panda/src/gobj/geomPrimitive.I
- panda/src/gobj/geomPrimitive.cxx
- panda/src/gobj/geomPrimitive.h
- panda/src/gobj/geomVertexArrayData.I
- panda/src/gobj/geomVertexArrayData.cxx
- panda/src/gobj/geomVertexArrayData.h
- panda/src/gobj/geomVertexData.I
- panda/src/gobj/geomVertexData.cxx
- panda/src/gobj/geomVertexData.h
- panda/src/gobj/texture.I
- panda/src/gobj/texture.cxx
- panda/src/gobj/texture.h
- panda/src/gobj/vertexDataBuffer.I
- panda/src/gobj/vertexDataBuffer.cxx
- panda/src/gobj/vertexDataBuffer.h
- panda/src/pgraphnodes/sceneGraphAnalyzer.I
- panda/src/pgraphnodes/sceneGraphAnalyzer.cxx
- panda/src/pgraphnodes/sceneGraphAnalyzer.h

</details>



Graphics Objects are the fundamental data structures in Panda3D that represent renderable content. This document covers the four primary graphics object types: `Texture` (image data), `GeomVertexData` (vertex attributes), `Geom` (geometry containers), and `GeomPrimitive` (primitive definitions). These objects work together to define what gets rendered, how vertex data is structured, and how textures are applied.

For information about how these objects are used in the rendering pipeline, see [Graphics Pipeline](#3.1) and [OpenGL Implementation](#3.2).

## Overview and Architecture

The graphics objects form a hierarchy where each type serves a specific role in defining renderable content:

```mermaid
graph TD
    subgraph "Scene Graph Level"
        GeomNode["GeomNode"]
    end
    
    subgraph "Graphics Objects - gobj/"
        Geom["Geom\nContains primitives\nReferences vertex data"]
        GeomVertexData["GeomVertexData\nVertex attribute table\nHolds arrays"]
        GeomPrimitive["GeomPrimitive\nIndex lists\nPrimitive types"]
        Texture["Texture\nImage data\nSampling parameters"]
    end
    
    subgraph "Data Storage"
        GeomVertexArrayData["GeomVertexArrayData\nRaw vertex bytes"]
        VertexDataBuffer["VertexDataBuffer\nMemory allocation"]
        RamImage["RAM Image\nTexture pixels"]
    end
    
    subgraph "GPU Contexts"
        GeomContext["GeomContext"]
        VertexBufferContext["VertexBufferContext"]
        IndexBufferContext["IndexBufferContext"]
        TextureContext["TextureContext"]
    end
    
    GeomNode --> Geom
    GeomNode --> Texture
    Geom --> GeomVertexData
    Geom --> GeomPrimitive
    GeomVertexData --> GeomVertexArrayData
    GeomVertexArrayData --> VertexDataBuffer
    Texture --> RamImage
    
    Geom --> GeomContext
    GeomVertexArrayData --> VertexBufferContext
    GeomPrimitive --> IndexBufferContext
    Texture --> TextureContext
```

Sources: [panda/src/gobj/geom.h:46-54](), [panda/src/gobj/geomVertexData.h:46-68](), [panda/src/gobj/geomPrimitive.h:41-56](), [panda/src/gobj/texture.h:60-73]()

### Main Classes

1. **Geom**: Container that associates vertex data with one or more primitives. All primitives in a Geom share the same vertex data and are rendered together.

2. **GeomVertexData**: Manages the table of vertex attributes (positions, normals, colors, etc.) organized according to a `GeomVertexFormat`.

3. **GeomPrimitive**: Defines how vertices are connected to form primitives (triangles, lines, points). Contains index data or uses sequential vertices.

4. **Texture**: Represents image data used for texturing. Manages both RAM and GPU representations of texture images.

5. **GeomVertexArrayData**: Stores raw byte arrays of vertex attribute data. Multiple arrays can be used per `GeomVertexData`.

## Geom - Geometry Container

The `Geom` class serves as the primary container for renderable geometry. It associates a `GeomVertexData` object with one or more `GeomPrimitive` objects.

**Class Structure: Geom**

```mermaid
classDiagram
    class Geom {
        -CPT~GeomVertexData~ _data
        -vector~GeomPrimitive~ _primitives
        -PrimitiveType _primitive_type
        -ShadeModel _shade_model
        -int _geom_rendering
        +get_vertex_data() GeomVertexData*
        +modify_vertex_data() GeomVertexData*
        +set_vertex_data(data)
        +get_num_primitives() size_t
        +get_primitive(i) GeomPrimitive*
        +add_primitive(prim)
        +set_primitive(i, prim)
        +decompose_in_place()
        +unify_in_place()
        +prepare(GSG)
    }
    
    class CopyOnWriteObject {
    }
    
    class GeomContext {
        +prepare_now()
        +evict()
    }
    
    CopyOnWriteObject <|-- Geom
    Geom --> GeomContext: creates
    
    class PrimitiveType {
        <<enumeration>>
        PT_none
        PT_polygons
        PT_lines
        PT_points
        PT_patches
    }
    
    class ShadeModel {
        <<enumeration>>
        SM_uniform
        SM_smooth
        SM_flat_first_vertex
        SM_flat_last_vertex
    }
```

### Geom Key Features

- **Vertex Data Sharing**: All primitives within a Geom reference the same `GeomVertexData`, allowing efficient vertex reuse.
- **Primitive Type Consistency**: All primitives must be of the same fundamental type (polygons, lines, or points).
- **Copy-on-Write**: Inherits from `CopyOnWriteObject`, enabling efficient memory sharing until modification.
- **GPU Preparation**: Can be prepared for rendering on specific graphics devices via `GeomContext`.

Sources: [panda/src/gobj/geom.h:54-68](), [panda/src/gobj/geom.cxx:51-82](), [panda/src/gobj/geom.I:21-75]()

### Geom Operations

Common operations on Geom objects:

| Operation | Method | Description |
|-----------|--------|-------------|
| Access vertex data | `get_vertex_data()` | Get const pointer to vertices |
| Modify vertex data | `modify_vertex_data()` | Get writable pointer (copy-on-write) |
| Add primitive | `add_primitive(prim)` | Add a GeomPrimitive to the Geom |
| Set primitive | `set_primitive(i, prim)` | Replace primitive at index i |
| Decompose | `decompose_in_place()` | Convert composite primitives to simple |
| Unify | `unify_in_place(max_indices)` | Combine multiple primitives |
| Reverse | `reverse_in_place()` | Reverse winding order |
| Make non-indexed | `make_nonindexed()` | Expand indexed data to non-indexed |

Sources: [panda/src/gobj/geom.h:82-122](), [panda/src/gobj/geom.cxx:109-267]()

## GeomVertexData - Vertex Attribute Storage

`GeomVertexData` manages the table of vertex attributes according to a `GeomVertexFormat`. It contains one or more `GeomVertexArrayData` objects that hold the actual vertex data.

**Class Structure: GeomVertexData**

```mermaid
classDiagram
    class GeomVertexData {
        -string _name
        -CPT~GeomVertexFormat~ _format
        -vector~GeomVertexArrayData~ _arrays
        -CPT~TransformTable~ _transform_table
        -CPT~TransformBlendTable~ _transform_blend_table
        -CPT~SliderTable~ _slider_table
        -UsageHint _usage_hint
        +get_format() GeomVertexFormat*
        +set_format(format)
        +get_num_rows() int
        +set_num_rows(n)
        +get_array(i) GeomVertexArrayData*
        +modify_array(i) GeomVertexArrayData*
        +copy_from(source)
        +animate_vertices() GeomVertexData*
    }
    
    class CopyOnWriteObject {
    }
    
    class GeomVertexFormat {
        +get_num_arrays() size_t
        +get_array(i) GeomVertexArrayFormat*
        +has_column(name) bool
    }
    
    class GeomVertexArrayData {
        +get_num_rows() int
        +set_num_rows(n)
        +get_data_size_bytes() size_t
    }
    
    CopyOnWriteObject <|-- GeomVertexData
    GeomVertexData --> GeomVertexFormat: uses
    GeomVertexData --> GeomVertexArrayData: contains
```

### Vertex Data Organization

Vertex data is organized in arrays according to the format:

```mermaid
graph LR
    subgraph "GeomVertexData"
        Format["GeomVertexFormat\nDefines columns"]
        Array0["Array 0\nPosition, Normal"]
        Array1["Array 1\nColor, Texcoord"]
    end
    
    subgraph "Row 0 (Vertex 0)"
        A0R0["pos.x, pos.y, pos.z\nnorm.x, norm.y, norm.z"]
        A1R0["r, g, b, a\nu, v"]
    end
    
    subgraph "Row 1 (Vertex 1)"
        A0R1["pos.x, pos.y, pos.z\nnorm.x, norm.y, norm.z"]
        A1R1["r, g, b, a\nu, v"]
    end
    
    Format --> Array0
    Format --> Array1
    Array0 --> A0R0
    Array0 --> A0R1
    Array1 --> A1R0
    Array1 --> A1R1
```

Sources: [panda/src/gobj/geomVertexData.h:46-175](), [panda/src/gobj/geomVertexData.cxx:44-145](), [panda/src/gobj/geomVertexData.I:14-138]()

### Usage Hints

Each `GeomVertexData` has a `UsageHint` that indicates to the graphics backend how the data will be used:

| Usage Hint | Value | Description |
|------------|-------|-------------|
| UH_client | 0 | Data changes frequently, kept in RAM |
| UH_stream | 1 | Written once per frame, then discarded |
| UH_dynamic | 2 | Modified occasionally, cached on GPU |
| UH_static | 3 | Never or rarely modified, optimized for GPU |

Sources: [panda/src/gobj/geomEnums.h](), [panda/src/gobj/geomVertexData.cxx:203-218]()

## GeomVertexArrayData - Raw Data Arrays

`GeomVertexArrayData` stores the actual byte arrays for vertex attributes. It manages memory allocation, paging, and GPU upload.

**Class Structure: GeomVertexArrayData**

```mermaid
classDiagram
    class GeomVertexArrayData {
        -CPT~GeomVertexArrayFormat~ _array_format
        -VertexDataBuffer _buffer
        -UsageHint _usage_hint
        +get_array_format() GeomVertexArrayFormat*
        +get_num_rows() int
        +set_num_rows(n) bool
        +get_data_size_bytes() size_t
        +get_handle() GeomVertexArrayDataHandle*
        +modify_handle() GeomVertexArrayDataHandle*
        +prepare_now(GSG)
    }
    
    class CopyOnWriteObject {
    }
    
    class SimpleLruPage {
    }
    
    class VertexDataBuffer {
        -unsigned char* _resident_data
        -size_t _size
        +get_size() size_t
        +get_read_pointer() uchar*
        +get_write_pointer() uchar*
    }
    
    class GeomVertexArrayDataHandle {
        +get_read_pointer() uchar*
        +get_write_pointer() uchar*
        +set_num_rows(n) bool
        +copy_data_from(source)
    }
    
    CopyOnWriteObject <|-- GeomVertexArrayData
    SimpleLruPage <|-- GeomVertexArrayData
    GeomVertexArrayData --> VertexDataBuffer: contains
    GeomVertexArrayData --> GeomVertexArrayDataHandle: creates
```

### Memory Management

`GeomVertexArrayData` uses a sophisticated memory management system:

1. **Independent vs. Paged**: Small data is "independent" and allocated directly. Large data is "paged" through a `VertexDataBook` allocator.
2. **LRU Caching**: Implements `SimpleLruPage` for least-recently-used eviction.
3. **Handles**: Access to data is through `GeomVertexArrayDataHandle` which manages thread-safety and copy-on-write.

Sources: [panda/src/gobj/geomVertexArrayData.h:43-178](), [panda/src/gobj/geomVertexArrayData.cxx:57-116](), [panda/src/gobj/vertexDataBuffer.h:26-85]()

## GeomPrimitive - Primitive Definitions

`GeomPrimitive` is an abstract base class for primitive types (triangles, lines, points). It stores index data that references vertices in the associated `GeomVertexData`.

**Class Hierarchy: GeomPrimitive**

```mermaid
classDiagram
    class GeomPrimitive {
        <<abstract>>
        -CPT~GeomVertexArrayData~ _vertices
        -NumericType _index_type
        -int _first_vertex
        -int _num_vertices
        -ShadeModel _shade_model
        +get_primitive_type() PrimitiveType*
        +get_num_vertices() int
        +get_vertex(i) int
        +add_vertex(v)
        +add_consecutive_vertices(start, num)
        +close_primitive()
        +clear_vertices()
        +make_indexed()
        +make_nonindexed()
    }
    
    class CopyOnWriteObject {
    }
    
    class GeomTriangles {
        +make_copy() GeomPrimitive*
        +get_num_vertices_per_primitive() int
    }
    
    class GeomTristrips {
        +make_copy() GeomPrimitive*
        +decompose() GeomPrimitive*
    }
    
    class GeomLines {
        +make_copy() GeomPrimitive*
        +get_num_vertices_per_primitive() int
    }
    
    class GeomPoints {
        +make_copy() GeomPrimitive*
        +get_num_vertices_per_primitive() int
    }
    
    CopyOnWriteObject <|-- GeomPrimitive
    GeomPrimitive <|-- GeomTriangles
    GeomPrimitive <|-- GeomTristrips
    GeomPrimitive <|-- GeomLines
    GeomPrimitive <|-- GeomPoints
```

### Primitive Types

Panda3D supports various primitive types, divided into simple and composite categories:

**Simple Primitives** (fixed vertices per primitive):

| Type | Class | Vertices Per Primitive |
|------|-------|------------------------|
| Points | `GeomPoints` | 1 |
| Lines | `GeomLines` | 2 |
| Triangles | `GeomTriangles` | 3 |
| Patches | `GeomPatches` | Configurable (for tessellation) |

**Composite Primitives** (variable vertices per primitive):

| Type | Class | Description |
|------|-------|-------------|
| Line Strips | `GeomLinestrips` | Connected line segments |
| Triangle Strips | `GeomTristrips` | Connected triangle strip |
| Triangle Fans | `GeomTrifans` | Triangles sharing first vertex |

Sources: [panda/src/gobj/geomPrimitive.h:41-144](), [panda/src/gobj/geomPrimitive.cxx:46-99]()

### Indexed vs. Non-Indexed

Primitives can be either indexed or non-indexed:

**Non-Indexed** (`_vertices` is null):
```
Vertices: [0, 1, 2, 3, 4, 5]
Triangle 0: vertices 0, 1, 2
Triangle 1: vertices 3, 4, 5
```

**Indexed** (`_vertices` contains indices):
```
Vertices in GeomVertexData: [v0, v1, v2, v3]
Index buffer: [0, 1, 2, 0, 2, 3]
Triangle 0: v0, v1, v2
Triangle 1: v0, v2, v3
```

Methods to control indexing:
- `make_indexed()`: Convert to indexed representation
- `make_nonindexed()`: Convert to non-indexed by duplicating vertices

Sources: [panda/src/gobj/geomPrimitive.cxx:149-220](), [panda/src/gobj/geomPrimitive.I:93-122]()

### Index Type

The index type determines the range of vertex indices:

```mermaid
graph TD
    A["NumericType"] --> B["NT_uint8\n0-255"]
    A --> C["NT_uint16\n0-65535"]
    A --> D["NT_uint32\n0-4294967295"]
    
    E["add_vertex(v)"] --> F{"v > max?"}
    F -->|Yes| G["Elevate index type"]
    F -->|No| H["Store index"]
    
    G --> H
```

The index type is automatically elevated as needed when vertices are added.

Sources: [panda/src/gobj/geomPrimitive.h:84-86](), [panda/src/gobj/geomPrimitive.cxx:130-138]()

## Texture - Image Data

The `Texture` class represents image data used for texturing. It manages both 2D and 3D texture images, cube maps, and other texture types.

**Class Structure: Texture**

```mermaid
classDiagram
    class Texture {
        -TextureType _texture_type
        -int _x_size, _y_size, _z_size
        -ComponentType _component_type
        -Format _format
        -CompressionMode _compression
        -CPTA_uchar _ram_image
        -vector~CPTA_uchar~ _ram_images
        -bool _keep_ram_image
        -SamplerState _default_sampler
        +read(filename) bool
        +write(filename) bool
        +setup_2d_texture(x, y, type, format)
        +setup_cube_map(size, type, format)
        +get_ram_image() CPTA_uchar
        +set_ram_image(image)
        +generate_ram_mipmap_images()
        +prepare(GSG)
    }
    
    class TypedWritableReferenceCount {
    }
    
    class Namable {
    }
    
    TypedWritableReferenceCount <|-- Texture
    Namable <|-- Texture
    
    class TextureType {
        <<enumeration>>
        TT_1d_texture
        TT_2d_texture
        TT_3d_texture
        TT_2d_texture_array
        TT_cube_map
        TT_buffer_texture
        TT_cube_map_array
    }
    
    class Format {
        <<enumeration>>
        F_rgb
        F_rgba
        F_depth_component
        F_depth_stencil
        F_red
        F_rg
    }
    
    class ComponentType {
        <<enumeration>>
        T_unsigned_byte
        T_unsigned_short
        T_float
        T_int
        T_byte
        T_short
        T_half_float
    }
```

Sources: [panda/src/gobj/texture.h:73-244](), [panda/src/gobj/texture.cxx:376-419]()

### Texture Types and Formats

The `Texture` class supports multiple texture types and data formats:

| Texture Type | Description | Setup Method |
|--------------|-------------|--------------|
| 1D Texture | Single row of pixels | `setup_1d_texture()` |
| 2D Texture | Standard texture image | `setup_2d_texture()` |
| 3D Texture | Volume texture with depth | `setup_3d_texture()` |
| Cube Map | Six faces of a cube | `setup_cube_map()` |
| 2D Texture Array | Stack of 2D textures | `setup_2d_texture_array()` |
| Cube Map Array | Array of cube maps | `setup_cube_map_array()` |
| Buffer Texture | GPU buffer as texture | `setup_buffer_texture()` |

**Format** specifies the semantic meaning (RGB, RGBA, depth, etc.), while **ComponentType** specifies the data type (unsigned byte, float, etc.).

Sources: [panda/src/gobj/texture.h:77-86](), [panda/src/gobj/texture.h:88-98](), [panda/src/gobj/texture.h:100-175](), [panda/src/gobj/texture.I:50-216]()

### Texture File Formats

Panda3D supports multiple texture file formats:

- **Standard Images**: PNG, JPEG, TGA, BMP via PNMImage
- **DDS**: DirectDraw Surface, optimized for GPU texture formats
- **KTX**: Khronos Texture format, similar to DDS
- **TXO**: Panda3D's native format, stores complete texture state

Reading/writing methods:
- `read(filename)`: Load from image file
- `write(filename)`: Save to image file
- `read_dds()`, `read_ktx()`, `read_txo()`: Format-specific loading
- `write_txo()`: Save complete texture state

Sources: [panda/src/gobj/texture.cxx:551-970](), [panda/src/gobj/texture.h:282-303]()

## Copy-on-Write and Memory Sharing

Graphics objects use copy-on-write (COW) semantics for efficient memory management:

**Copy-on-Write Pattern**

```mermaid
sequenceDiagram
    participant A as "Object A"
    participant Data as "Shared Data"
    participant B as "Object B (copy)"
    
    Note over A,Data: A owns data
    A->>B: Copy constructor
    Note over A,Data: A and B share data
    B->>Data: Request modification
    Data->>Data: Create new copy
    Note over Data: Now two separate copies
    B->>Data: Modify new copy
```

Key points:
1. **Cheap Copying**: Creating a copy of a `Geom`, `GeomVertexData`, or `GeomPrimitive` only increments a reference count until modification.
2. **Automatic Duplication**: First modification triggers duplication of shared data.
3. **Thread Safety**: Managed through `PipelineCycler` for pipeline parallelism.

Classes implementing COW:
- `Geom` via `CopyOnWriteObject`
- `GeomVertexData` via `CopyOnWriteObject`
- `GeomVertexArrayData` via `CopyOnWriteObject`
- `GeomPrimitive` via `CopyOnWriteObject`

Sources: [panda/src/gobj/geom.h:54-56](), [panda/src/gobj/geomVertexData.h:68-72](), [panda/src/gobj/geomVertexArrayData.h:58-63](), [panda/src/gobj/geomPrimitive.h:56-59]()

## Memory Management: RAM and GPU

Graphics objects exist in both system memory (RAM) and GPU memory:

**Memory States**

```mermaid
stateDiagram-v2
    [*] --> RAMOnly: Create/Load
    RAMOnly --> GPUOnly: prepare() + evict RAM
    RAMOnly --> Both: prepare() + keep RAM
    Both --> GPUOnly: release RAM
    GPUOnly --> Both: reload from file
    GPUOnly --> [*]: release()
    Both --> [*]: release()
```

### Vertex Data Memory

For `GeomVertexData` and `GeomVertexArrayData`:

1. **Independent Storage**: Small data (<256KB default) allocated independently
2. **Paged Storage**: Large data allocated in pages via `VertexDataBook`
3. **LRU Eviction**: Least-recently-used pages evicted to disk when memory limited
4. **Resident Check**: `request_resident()` checks if data is in RAM

Configuration variables:
- `max-independent-vertex-data`: Size threshold for independent allocation
- `vertex-data-page-size`: Size of each page (default 256KB)

Sources: [panda/src/gobj/geomVertexArrayData.cxx:31-48](), [panda/src/gobj/vertexDataBuffer.h:26-68]()

### Texture Memory

For `Texture`:

1. **RAM Image**: `_ram_image` holds pixel data in system memory
2. **Mipmap Levels**: `_ram_images` vector holds mipmap levels
3. **Keep RAM Image**: `keep_ram_image` config/flag controls retention
4. **Async Loading**: `async_ensure_ram_image()` loads in background

Sources: [panda/src/gobj/texture.cxx:1035-1087](), [panda/src/gobj/texture.I:453-476](), [panda/src/gobj/config_gobj.cxx:113-120]()

## GPU Preparation and Contexts

Graphics objects must be "prepared" for rendering on a specific GPU device. This creates a context object that manages the GPU-side resources.

**GPU Context System**

```mermaid
graph TD
    subgraph "CPU Objects"
        Geom["Geom"]
        GVD["GeomVertexData"]
        GVAD["GeomVertexArrayData"]
        GP["GeomPrimitive"]
        Tex["Texture"]
    end
    
    subgraph "PreparedGraphicsObjects"
        PGO["PreparedGraphicsObjects\nPer-GSG resource manager"]
    end
    
    subgraph "GPU Contexts"
        GC["GeomContext"]
        VBC["VertexBufferContext"]
        IBC["IndexBufferContext"]
        TC["TextureContext"]
    end
    
    subgraph "GPU Resources"
        VAO["Vertex Array Object"]
        VBO["Vertex Buffer Object"]
        IBO["Index Buffer Object"]
        TexObj["Texture Object"]
    end
    
    Geom --> PGO
    GVD --> PGO
    GVAD --> PGO
    GP --> PGO
    Tex --> PGO
    
    PGO --> GC
    PGO --> VBC
    PGO --> IBC
    PGO --> TC
    
    GC --> VAO
    VBC --> VBO
    IBC --> IBO
    TC --> TexObj
```

### Context Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Obj as "Graphics Object"
    participant PGO as "PreparedGraphicsObjects"
    participant Ctx as "Context"
    participant GPU as "GPU"
    
    App->>PGO: prepare(object)
    PGO->>Obj: prepare_now(PGO, GSG)
    Obj->>Ctx: Create context
    Ctx->>GPU: Allocate GPU resources
    
    Note over Ctx,GPU: GPU resources ready
    
    App->>PGO: Object modified
    PGO->>Ctx: Mark dirty
    
    Note over Ctx: Next render
    Ctx->>GPU: Re-upload data
    
    App->>PGO: release(object)
    PGO->>Ctx: Release context
    Ctx->>GPU: Free GPU resources
```

### Preparation Methods

Each graphics object type has preparation methods:

| Object | Context Class | Prepare Method |
|--------|---------------|----------------|
| `Geom` | `GeomContext` | `prepare_now(PGO, GSG)` |
| `GeomVertexArrayData` | `VertexBufferContext` | `prepare_now(PGO, GSG)` |
| `GeomPrimitive` | `IndexBufferContext` | `prepare_now(PGO, GSG)` |
| `Texture` | `TextureContext` | `prepare_now(PGO, GSG)` |

Common methods:
- `prepare(PGO)`: Queue for preparation
- `is_prepared(PGO)`: Check if prepared
- `release(PGO)`: Release GPU resources
- `release_all()`: Release on all devices

Sources: [panda/src/gobj/geom.h:151-158](), [panda/src/gobj/geomVertexArrayData.h:104-106](), [panda/src/gobj/geomPrimitive.h:149-151](), [panda/src/gobj/texture.h:542-550]()

### PreparedGraphicsObjects

`PreparedGraphicsObjects` is a per-GSG manager that tracks all prepared resources:

1. **Resource Tracking**: Maintains registry of all contexts
2. **Memory Limits**: Enforces graphics memory budget via LRU eviction
3. **Queue Management**: Handles asynchronous preparation
4. **Cleanup**: Ensures resources released when GSG destroyed

Configuration:
- `graphics-memory-limit`: Maximum GPU memory (bytes)
- `released-vbuffer-cache-size`: Cache for recycling VBOs
- `released-ibuffer-cache-size`: Cache for recycling IBOs

Sources: [panda/src/gobj/config_gobj.cxx:399-415]()

## Data Flow: Creation to Rendering

The complete pipeline from object creation to GPU rendering:

**Complete Data Flow**

```mermaid
flowchart TD
    subgraph "1. Creation/Loading"
        File["File on Disk"] --> Loader["EggLoader/TexturePool"]
        Manual["Manual Creation"] --> Create["new Geom/Texture"]
        Loader --> Create
    end
    
    subgraph "2. CPU-Side Setup"
        Create --> GVD["GeomVertexData\nVertex attributes"]
        Create --> GP["GeomPrimitive\nIndex data"]
        Create --> Tex["Texture\nPixel data"]
        GVD --> Format["GeomVertexFormat\nColumn definition"]
        GVD --> GVAD["GeomVertexArrayData\nRaw bytes"]
    end
    
    subgraph "3. Geom Assembly"
        GVD --> Geom["Geom\nContainer"]
        GP --> Geom
        Tex --> Material["Material/RenderState"]
    end
    
    subgraph "4. Scene Graph"
        Geom --> GeomNode["GeomNode"]
        Material --> GeomNode
        GeomNode --> Scene["Scene Graph"]
    end
    
    subgraph "5. GPU Preparation"
        Scene --> Cull["Cull Traversal"]
        Cull --> Prepare["prepare_now()"]
        Prepare --> GC["GeomContext"]
        Prepare --> VBC["VertexBufferContext"]
        Prepare --> IBC["IndexBufferContext"]
        Prepare --> TC["TextureContext"]
    end
    
    subgraph "6. GPU Upload"
        GC --> Upload["Upload to GPU"]
        VBC --> Upload
        IBC --> Upload
        TC --> Upload
        Upload --> VBO["VBO"]
        Upload --> IBO["IBO"]
        Upload --> TexMem["Texture Memory"]
    end
    
    subgraph "7. Rendering"
        VBO --> Draw["Draw Call"]
        IBO --> Draw
        TexMem --> Draw
        Draw --> Pixels["Pixels on Screen"]
    end
```

### Step-by-Step Process

1. **Creation**: Objects created from files (via `EggLoader`, `TexturePool`) or manually
2. **Assembly**: Vertex data, primitives, and textures assembled into `Geom` objects
3. **Scene Graph**: `Geom` objects attached to `GeomNode` in scene graph
4. **Culling**: Cull traversal identifies visible objects
5. **Preparation**: First render triggers `prepare_now()`, creating GPU contexts
6. **Upload**: Data uploaded to GPU via contexts (VBO, IBO, texture memory)
7. **Rendering**: GPU draws primitives using uploaded resources

Sources: [panda/src/gobj/geom.cxx:51-82](), [panda/src/gobj/geomVertexData.cxx:64-137](), [panda/src/gobj/geomPrimitive.cxx:49-86](), [panda/src/gobj/texture.cxx:376-419]()

## Working with Graphics Objects

### Creating Geometry Programmatically

Example of creating a simple triangle:

```python
# Create vertex format
format = GeomVertexFormat.get_v3n3c4()

# Create vertex data
vdata = GeomVertexData("triangle", format, Geom.UH_static)
vdata.set_num_rows(3)

# Fill vertex data
vertex = GeomVertexWriter(vdata, "vertex")
normal = GeomVertexWriter(vdata, "normal")
color = GeomVertexWriter(vdata, "color")

# Vertex 0
vertex.add_data3(0, 0, 0)
normal.add_data3(0, 0, 1)
color.add_data4(1, 0, 0, 1)

# Vertex 1
vertex.add_data3(1, 0, 0)
normal.add_data3(0, 0, 1)
color.add_data4(0, 1, 0, 1)

# Vertex 2
vertex.add_data3(0, 1, 0)
normal.add_data3(0, 0, 1)
color.add_data4(0, 0, 1, 1)

# Create primitive
prim = GeomTriangles(Geom.UH_static)
prim.add_consecutive_vertices(0, 3)
prim.close_primitive()

# Create Geom and add to node
geom = Geom(vdata)
geom.add_primitive(prim)

node = GeomNode("triangle_node")
node.add_geom(geom)
```

Sources: [panda/src/gobj/geomVertexData.h:74-81](), [panda/src/gobj/geomPrimitive.cxx:149-303]()

### Modifying Existing Geometry

```python
# Get modifiable vertex data (copy-on-write)
vdata = geom.modify_vertex_data()

# Modify vertices
writer = GeomVertexRewriter(vdata, "vertex")
while not writer.is_at_end():
    vertex = writer.get_data3()
    # Modify vertex...
    writer.set_data3(modified_vertex)

# Modify primitives
prim = geom.modify_primitive(0)
prim.add_vertex(new_vertex_index)
prim.close_primitive()
```

### Creating Textures

```python
# Load from file
texture = loader.loadTexture("image.png")

# Create procedurally
texture = Texture("procedural")
texture.setup_2d_texture(256, 256, Texture.T_unsigned_byte, Texture.F_rgba)

# Fill with data
ram_image = texture.modify_ram_image()
# ... write pixel data to ram_image ...

# Or use PNMImage
pnm = PNMImage(256, 256)
# ... fill pnm ...
texture.load(pnm)
```

Sources: [panda/src/gobj/texture.h:282-308](), [panda/src/gobj/texture.I:357-410]()

## Configuration and Optimization

Graphics objects can be configured for performance and quality:

**Key Configuration Variables**

| Variable | Affects | Purpose | Default |
|----------|---------|---------|---------|
| `vertex-buffers` | Vertex data | Enable VBO usage | true |
| `vertex-arrays` | Vertex data | Enable vertex array rendering | true |
| `display-lists` | Geom | Use OpenGL display lists | false |
| `keep-texture-ram` | Texture | Keep RAM after GPU upload | false |
| `driver-compress-textures` | Texture | Hardware texture compression | false |
| `max-texture-dimension` | Texture | Maximum texture size | -1 (GPU limit) |
| `geom-cache-size` | Geom | Munged geometry cache size | 5000 |
| `vertex-data-page-size` | Vertex data | Page size for large arrays | 262144 |
| `released-vbuffer-cache-size` | Vertex data | VBO recycling cache | 1048576 |
| `released-ibuffer-cache-size` | Primitive | IBO recycling cache | 102400 |

Sources: [panda/src/gobj/config_gobj.cxx:80-415](), [panda/src/gobj/config_gobj.h:32-97]()

### Performance Tips

1. **Usage Hints**: Set appropriate `UsageHint` (UH_static, UH_dynamic, etc.) based on modification frequency
2. **Vertex Format**: Use compact vertex formats when possible
3. **Indexing**: Use indexed primitives to reduce vertex duplication
4. **Batching**: Combine multiple small `Geom` objects with `unify_in_place()`
5. **Texture Size**: Use appropriate texture sizes and mipmaps
6. **Memory Management**: Configure cache sizes based on available memory
7. **Copy-on-Write**: Avoid unnecessary modifications that trigger data duplication

Sources: [panda/src/gobj/geom.cxx:109-122](), [panda/src/gobj/geomVertexData.cxx:203-218]()

## Integration with Other Systems

### EggLoader Integration

When loading models, the EggLoader system converts EggTexture entries into Panda3D Texture objects:

```mermaid
flowchart LR
    A["EggData"] --> B["EggLoader"]
    B --> C["PandaNode"]
    
    D["EggTexture"] --> E["load_textures()"]
    E --> F["TexturePool"]
    F --> G["Texture"]
    
    B --> E
    G --> C
```

The EggLoader handles converting texture attributes like wrap modes, filters, and formats from Egg format to Panda3D's internal format.

Sources: [panda/src/egg2pg/eggLoader.cxx:176-177](), [panda/src/egg/eggTexture.h:30-34]()

### Shader Generator Integration

The ShaderGenerator analyzes TextureStages to generate appropriate shader code:

1. TextureStages with modes like M_normal and M_glow are detected
2. The appropriate shader code is generated for each texture type
3. Texture coordinates are properly set up for shader access
4. Lighting calculations incorporate texture information

This enables complex rendering effects with a high-level texture interface.

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:347-508](), [panda/src/pgraphnodes/shaderGenerator.h:93-169]()

## Common Use Cases

### Basic Texture Loading

```python
# Load and apply a basic texture
texture = loader.loadTexture("texture.png")
model.setTexture(texture)

# Access through TexturePool directly
texture = TexturePool.load_texture("texture.png")
```

### Multitexturing Setup

```python
# Create texture stages
base_ts = TextureStage("base")
base_ts.setMode(TextureStage.M_modulate)

detail_ts = TextureStage("detail")
detail_ts.setMode(TextureStage.M_modulate)
detail_ts.setSort(1)  # Apply after base texture

normal_ts = TextureStage("normal")
normal_ts.setMode(TextureStage.M_normal)
normal_ts.setSort(2)

# Apply the textures with their stages
model.setTexture(base_ts, loader.loadTexture("diffuse.png"))
model.setTexture(detail_ts, loader.loadTexture("detail.png"))
model.setTexture(normal_ts, loader.loadTexture("normal.png"))
```

### Manual Texture Creation

```python
# Create an empty texture and fill it
texture = Texture("custom")
texture.setup_2d_texture(256, 256, Texture.T_unsigned_byte, Texture.F_rgba)
data = texture.modify_ram_image()
# ... fill data buffer ...

# Or create a procedural texture
texture = Texture("procedural")
texture.setup_2d_texture(256, 256, Texture.T_unsigned_byte, Texture.F_rgb)
image = PNMImage(256, 256)
# ... modify image ...
texture.load(image)
```

## Performance Considerations

1. **Texture Size**: Smaller textures use less memory and may render faster
2. **Mipmapping**: Improves performance and quality for distant objects
3. **Compression**: Reduces memory usage but may reduce quality
4. **Pooling**: Use TexturePool to avoid duplicate textures
5. **RAM Image Management**: Control when RAM images are kept or released
6. **Asynchronous Loading**: Use `async_ensure_ram_image()` for background loading

Sources: [panda/src/gobj/texture.cxx:678-802](), [panda/src/gobj/config_gobj.cxx:80-140]()

---

# Page: Shader Generation

# Shader Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/ReleaseNotes
- panda/src/doc/eggSyntax.txt
- panda/src/egg/eggMesher.h
- panda/src/egg/eggMesherEdge.h
- panda/src/egg/eggMesherFanMaker.h
- panda/src/egg/eggMesherStrip.h
- panda/src/egg/eggTexture.cxx
- panda/src/egg/eggTexture.h
- panda/src/egg2pg/config_egg2pg.cxx
- panda/src/egg2pg/config_egg2pg.h
- panda/src/egg2pg/eggBinner.h
- panda/src/egg2pg/eggLoader.cxx
- panda/src/egg2pg/eggLoader.h
- panda/src/egg2pg/eggRenderState.h
- panda/src/egg2pg/eggSaver.cxx
- panda/src/egg2pg/eggSaver.h
- panda/src/gobj/textureStage.I
- panda/src/gobj/textureStage.cxx
- panda/src/gobj/textureStage.h
- panda/src/grutil/multitexReducer.cxx
- panda/src/pgraphnodes/shaderGenerator.cxx
- panda/src/pgraphnodes/shaderGenerator.h

</details>



The Shader Generation system in Panda3D automatically synthesizes shader programs based on a node's `RenderState`. This allows modern rendering features without requiring manual shader authoring. The system is implemented in the `ShaderGenerator` class and only available when Panda3D is built with Cg shader support (`HAVE_CG` defined).

## Overview

The `ShaderGenerator` analyzes a `RenderState` and produces a `Shader` object containing vertex and fragment shader code. This generated shader replaces the fixed-function pipeline and supports:

- Multiple light types: `AmbientLight`, `DirectionalLight`, `PointLight`, `Spotlight`
- Material properties via `MaterialAttrib` (diffuse, specular, emission, shininess)
- Texture effects: normal maps, gloss maps, glow maps, height maps
- `TextureStage` modes: `M_modulate`, `M_normal`, `M_gloss`, `M_glow`, `M_combine`, etc.
- Texture coordinate generation via `TexGenAttrib` modes
- Alpha testing via `AlphaTestAttrib`
- Fog via `FogAttrib` (linear, exponential, exponential squared)
- Clip planes via `ClipPlaneAttrib`
- Hardware skinning via `GeomVertexAnimationSpec`

**Shader Generation Pipeline Stages**

```mermaid
graph LR
    RS["RenderState"] --> analyze["analyze_renderstate()"]
    analyze --> SK["ShaderKey"]
    SK --> lookup["Cache Lookup"]
    lookup -->|miss| synth["synthesize_shader()"]
    synth --> code["Generate Cg Code"]
    code --> SA["ShaderAttrib"]
    lookup -->|hit| SA
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:707-723](), [panda/src/pgraphnodes/shaderGenerator.h:66-79]()

## Architecture

**ShaderGenerator Class Structure**

```mermaid
classDiagram
    class ShaderGenerator {
        +ShaderGenerator(GraphicsStateGuardianBase*)
        +synthesize_shader(RenderState*, GeomVertexAnimationSpec) ShaderAttrib
        +rehash_generated_shaders()
        +clear_generated_shaders()
        -analyze_renderstate(ShaderKey&, RenderState*)
        -reset_register_allocator()
        -alloc_vreg() const char*
        -alloc_freg() const char*
        -GeneratedShaders _generated_shaders
        -bool _use_generic_attr
        -bool _use_shadow_filter
    }
    
    class ShaderKey {
        +GeomVertexAnimationSpec _anim_spec
        +ColorAttrib::Type _color_type
        +int _material_flags
        +int _texture_flags
        +pvector~TextureInfo~ _textures
        +pvector~LightInfo~ _lights
        +bool _lighting
        +int _fog_mode
        +int _num_clip_planes
    }
    
    class TextureInfo {
        +InternalName* _texcoord_name
        +Texture::TextureType _type
        +TextureStage::Mode _mode
        +TexGenAttrib::Mode _gen_mode
        +int _flags
        +uint16_t _combine_rgb
        +uint16_t _combine_alpha
    }
    
    class LightInfo {
        +TypeHandle _type
        +int _flags
    }
    
    ShaderGenerator --> ShaderKey : analyzes to create
    ShaderKey *-- TextureInfo : contains
    ShaderKey *-- LightInfo : contains
    RenderState --> ShaderGenerator : analyzed by
    ShaderGenerator --> ShaderAttrib : produces
```

Sources: [panda/src/pgraphnodes/shaderGenerator.h:66-199](), [panda/src/pgraphnodes/shaderGenerator.cxx:81-122]()

### Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `ShaderGenerator` | Main shader synthesis engine | `synthesize_shader()`, `analyze_renderstate()` |
| `ShaderKey` | Unique identifier for shader configuration | Comparison operators, contains texture/light info |
| `GraphicsStateGuardianBase` | Owns the `ShaderGenerator` instance | Provides shader capabilities |
| `RenderState` | Contains all rendering attributes | References to `TextureAttrib`, `LightAttrib`, `MaterialAttrib`, etc. |

Sources: [panda/src/pgraphnodes/shaderGenerator.h:96-170]()

## Shader Generation Process

**Detailed Flow with Method Calls**

```mermaid
sequenceDiagram
    participant RS as "RenderState"
    participant SG as "ShaderGenerator"
    participant SK as "ShaderKey"
    participant Cache as "_generated_shaders"
    
    RS->>SG: synthesize_shader(rs, anim)
    SG->>SK: analyze_renderstate(key, rs)
    SK->>SK: Extract attributes
    Note over SK: AuxBitplaneAttrib<br/>AlphaTestAttrib<br/>ColorBlendAttrib<br/>TextureAttrib<br/>LightAttrib<br/>MaterialAttrib<br/>TexGenAttrib<br/>FogAttrib
    SK-->>SG: ShaderKey populated
    SG->>Cache: Lookup ShaderKey
    alt Cache hit
        Cache-->>SG: Return cached ShaderAttrib
    else Cache miss
        SG->>SG: reset_register_allocator()
        SG->>SG: Generate vertex shader code
        SG->>SG: Generate fragment shader code
        SG->>SG: Create Shader object
        SG->>Cache: Store ShaderAttrib
        Cache-->>SG: Return new ShaderAttrib
    end
    SG-->>RS: ShaderAttrib
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:707-733](), [panda/src/pgraphnodes/shaderGenerator.cxx:227-605]()

### analyze_renderstate() Method

The `analyze_renderstate()` method populates a `ShaderKey` by extracting render attributes:

**RenderState Attribute Extraction**

| Attribute Class | Fields Extracted | Purpose |
|----------------|------------------|---------|
| `AuxBitplaneAttrib` | `_outputs` | Determines auxiliary outputs (glow, normals) |
| `AlphaTestAttrib` | `_alpha_test_mode`, `_alpha_test_ref` | Alpha testing configuration |
| `ColorAttrib` | `_color_type` | Flat, vertex, or off color mode |
| `MaterialAttrib` | `_material_flags` | Which material components are active |
| `LightAttrib` | `_lights` vector | List of active lights by type |
| `TextureAttrib` | `_textures` vector | All texture stages and their properties |
| `TexGenAttrib` | `_gen_mode` per stage | Texture coordinate generation mode |
| `TexMatrixAttrib` | Texture matrix transforms | Whether each stage has a texture matrix |
| `FogAttrib` | `_fog_mode` | Fog type (linear, exp, exp2) |
| `ClipPlaneAttrib` | `_num_clip_planes` | Number of active clip planes |

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:228-605]()

### TextureInfo Flags

The `ShaderKey::TextureInfo` structure uses bit flags to encode texture properties:

```cpp
enum TextureFlags {
  TF_has_rgb      = 0x001,    // Texture has RGB channels
  TF_has_alpha    = 0x002,    // Texture has alpha channel
  TF_has_texscale = 0x004,    // Has texture scale (optimization)
  TF_has_texmat   = 0x008,    // Has full texture matrix
  TF_saved_result = 0x010,    // Result saved for later use
  TF_map_normal   = 0x020,    // Normal map
  TF_map_height   = 0x040,    // Height/parallax map
  TF_map_glow     = 0x080,    // Glow map
  TF_map_gloss    = 0x100,    // Gloss/specular map
  TF_map_emission = 0x001000000,  // Emission map
  TF_map_occlusion = 0x002000000, // Occlusion map
  // ... combine mode flags
};
```

Sources: [panda/src/pgraphnodes/shaderGenerator.h:103-128]()

### Register Allocation

The `ShaderGenerator` allocates vertex and fragment shader registers using:

- `alloc_vreg()`: Allocates vertex shader input registers (ATTR0-ATTR15 or TEXCOORD0-TEXCOORD7)
- `alloc_freg()`: Allocates fragment shader varying registers (TEXCOORD0-TEXCOORD15)

Register allocation differs between OpenGL (`_use_generic_attr = true`) and DirectX 9 (`_use_generic_attr = false`).

**Register Allocation Strategy**

```mermaid
graph TD
    start["reset_register_allocator()"] --> vreg["_vtregs_used = 0<br/>_vcregs_used = 0"]
    vreg --> freg["_ftregs_used = 0<br/>_fcregs_used = 0"]
    
    alloc_v["alloc_vreg()"] --> check_gl{_use_generic_attr?}
    check_gl -->|true| gl["ATTR8-ATTR15<br/>then ATTR3-ATTR7"]
    check_gl -->|false| dx["TEXCOORD0-TEXCOORD7<br/>then COLOR0-COLOR1"]
    
    alloc_f["alloc_freg()"] --> freg_alloc["TEXCOORD0-TEXCOORD15"]
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:128-221]()

## Texture Stage Processing

### TextureStage Mode Handling

Each `TextureStage::Mode` requires different shader code generation:

**Texture Stage Modes and Shader Generation**

| Mode | Enum | Shader Generation |
|------|------|-------------------|
| `M_modulate` | Default | Multiplies texture with incoming color |
| `M_normal` | Normal mapping | Transforms normals using tangent space |
| `M_normal_height` | Combined | Normal + parallax mapping (if `parallax_mapping_samples > 0`) |
| `M_glow` | Glow map | Writes to auxiliary glow output |
| `M_gloss` | Gloss map | Modulates specular highlights |
| `M_modulate_glow` | Combined | Modulates color and writes glow |
| `M_modulate_gloss` | Combined | Modulates color and specular |
| `M_normal_gloss` | Combined | Normal mapping with gloss |
| `M_height` | Height/parallax | Parallax occlusion mapping |
| `M_emission` | Emission | Additive contribution to final color |
| `M_combine` | Programmable | Uses combine mode equations |

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:366-500](), [panda/src/gobj/textureStage.h:43-72]()

### TexGen Mode Support

The shader generator supports various `TexGenAttrib::Mode` values for automatic texture coordinate generation:

```mermaid
graph TD
    TexGen["TexGenAttrib::Mode"]
    TexGen --> M_off["M_off: Use vertex texcoords"]
    TexGen --> M_eye_sphere_map["M_eye_sphere_map: Sphere mapping"]
    TexGen --> M_world_cube_map["M_world_cube_map: World-space cube map"]
    TexGen --> M_eye_cube_map["M_eye_cube_map: Eye-space cube map"]
    TexGen --> M_world_normal["M_world_normal: World-space normal"]
    TexGen --> M_eye_normal["M_eye_normal: Eye-space normal"]
    TexGen --> M_world_position["M_world_position: World-space position"]
    TexGen --> M_eye_position["M_eye_position: Eye-space position"]
    TexGen --> M_point_sprite["M_point_sprite: Point sprite coords"]
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:829-855]()

### Combine Mode Packing

For `TextureStage::M_combine`, the shader generator packs combine mode parameters into compact bit fields:

- `_combine_rgb`: 16-bit packed encoding of RGB combine sources and operands
- `_combine_alpha`: 16-bit packed encoding of alpha combine sources and operands

The packing function is `pack_combine()` at [panda/src/pgraphnodes/shaderGenerator.cxx:60-71]()

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:420-453]()

## Material and Lighting

### Material Flag Extraction

The `Material::get_flags()` method returns bit flags indicating which material components are specified:

```cpp
enum MaterialFlags {
  F_ambient   = 0x001,
  F_diffuse   = 0x002,
  F_specular  = 0x004,
  F_emission  = 0x008,
  F_shininess = 0x010,
  F_roughness = 0x020,
  F_metallic  = 0x040,
  F_refractive_index = 0x080,
  F_base_color = 0x100  // Affects ambient, diffuse, specular
};
```

When `F_base_color` is set, the shader generator expands it to include ambient, diffuse, and specular contributions.

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:284-295]()

### Light Type Processing

The shader generator categorizes lights by `TypeHandle`:

**Light Type Detection and Shader Code**

```mermaid
graph TD
    LA["LightAttrib"] --> iterate["Iterate on_lights"]
    iterate --> check_type{node->get_type()}
    
    check_type -->|is_ambient_light| ambient["Set have_ambient flag<br/>key._lighting = true"]
    check_type -->|LightLensNode| lens["Check shadow caster<br/>Store LightInfo"]
    check_type -->|DirectionalLight| dir["LightInfo: DirectionalLight"]
    check_type -->|PointLight| point["LightInfo: PointLight"]
    check_type -->|Spotlight| spot["LightInfo: Spotlight"]
    
    lens --> shadows{is_shadow_caster?}
    shadows -->|yes| set_flag["LightInfo._flags |= LF_has_shadows"]
    shadows -->|no| no_shadows["No shadow flag"]
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:298-335]()

### Separate Ambient Calculation

The shader generator determines whether to separate ambient from diffuse lighting based on:
- Presence of ambient lights
- Occlusion mapping (`TF_map_occlusion`)
- Material ambient vs. diffuse settings

When `_have_separate_ambient` is true, ambient and diffuse contributions are calculated separately in the fragment shader.

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:563-587]()

## Shader Code Generation

### Vertex Shader Structure

The generated vertex shader (`vshader()`) includes:

1. **Input declarations**: Vertex attributes (position, normal, color, texcoords, tangent/binormal)
2. **Output declarations**: Fragment shader varyings (transformed positions, normals, texcoords)
3. **Uniform declarations**: Transformation matrices, light positions, texture matrices
4. **Vertex transformation**: Applies model-view-projection matrix
5. **Lighting preparation**: Transforms normals, computes eye-space positions
6. **Texture coordinate generation**: Implements TexGen modes
7. **Hardware skinning**: Applies joint transforms if animated

**Example Vertex Shader Outline (Cg)**
```
void vshader(
  in float4 vtx_position : POSITION,
  in float3 vtx_normal : NORMAL,
  in float4 vtx_texcoord0 : TEXCOORD0,
  out float4 l_position : POSITION,
  out float3 l_normal : TEXCOORD0,
  out float4 l_texcoord0 : TEXCOORD1,
  uniform float4x4 mat_modelproj,
  uniform float4x4 trans_model_to_view
) {
  l_position = mul(mat_modelproj, vtx_position);
  l_normal = mul((float3x3)trans_model_to_view, vtx_normal);
  l_texcoord0 = vtx_texcoord0;
}
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:825-1200]()

### Fragment Shader Structure

The generated fragment shader (`fshader()`) includes:

1. **Input declarations**: Varyings from vertex shader
2. **Uniform declarations**: Material properties, light parameters, textures
3. **Texture sampling**: Samples all active texture stages
4. **Normal mapping**: Transforms normals if normal maps present
5. **Lighting calculations**: Computes diffuse and specular per light
6. **Material application**: Applies material colors and properties
7. **Fog application**: Applies fog if `FogAttrib` present
8. **Alpha testing**: Discards fragments if alpha test fails
9. **Output**: Writes final color to `o_color`

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:1200-3000]()

### Shader Caching

Generated shaders are cached in `_generated_shaders`, a hash map keyed by `ShaderKey`:

```cpp
typedef phash_map<ShaderKey, CPT(ShaderAttrib)> GeneratedShaders;
GeneratedShaders _generated_shaders;
```

Cache operations:
- **Lookup**: `_generated_shaders.find(key)` at [panda/src/pgraphnodes/shaderGenerator.cxx:717-722]()
- **Store**: `_generated_shaders[key] = shader_attrib`
- **Clear**: `clear_generated_shaders()` at [panda/src/pgraphnodes/shaderGenerator.cxx:660-677]()
- **Rehash**: `rehash_generated_shaders()` at [panda/src/pgraphnodes/shaderGenerator.cxx:617-652]()

Sources: [panda/src/pgraphnodes/shaderGenerator.h:172-173]()

## Configuration and Integration

### Constructor Variants

`ShaderGenerator` has two constructors:

1. **From GSG**: `ShaderGenerator(const GraphicsStateGuardianBase *gsg)`
   - Queries shadow filter support via `gsg->get_supports_shadow_filter()`
   - Determines `_use_generic_attr` based on HLSL support
   - Used at [panda/src/pgraphnodes/shaderGenerator.cxx:101-115]()

2. **From Capabilities**: `ShaderGenerator(const Shader::ShaderCaps &caps, bool use_shadow_filter)`
   - Uses provided Cg profile information
   - Determines attribute strategy from `caps._active_vprofile`
   - Used at [panda/src/pgraphnodes/shaderGenerator.cxx:81-94]()

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:81-115]()

### Conditional Compilation

The entire `ShaderGenerator` system is conditionally compiled:

```cpp
#ifdef HAVE_CG
  // Full ShaderGenerator implementation
#else
  // Stub implementation
#endif
```

Without Cg support, `synthesize_shader()` returns `nullptr`.

Sources: [panda/src/pgraphnodes/shaderGenerator.h:25-235]()

### State Rehashing

When certain state changes require regenerating all shaders:

- `GraphicsStateGuardianBase::mark_rehash_generated_shaders()`: Increments a global sequence number
- All `RenderState` objects with `_generated_shader` check this sequence
- Outdated shaders are regenerated on next use

This mechanism handles cases like:
- Material flags changing after `mark_used_by_auto_shader()` call
- TextureStage properties changing after `mark_used_by_auto_shader()` call
- LightLensNode shadow settings changing after `mark_used_by_auto_shader()` call

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:617-652]()

### RenderState Integration

Each `RenderState` object caches its generated shader:

```cpp
class RenderState {
  CPT(ShaderAttrib) _generated_shader;
  // ...
};
```

This cache is:
- Populated by `synthesize_shader()` after generation
- Cleared when the state is modified
- Checked before regeneration to avoid redundant work

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:627-643]()

## Usage

### Enabling Auto-Shader Generation

To enable auto-shader generation on a node:

```python
node_path.set_shader_auto()
```

This sets the ShaderAttrib with auto_shader=True on the node's state.

### Controlling Auto-Shader Features

Several nodepath methods control auto-shader features:

- `set_normal_map()`: Enables normal mapping with the specified texture
- `set_glow_map()`: Enables glow mapping
- `set_gloss_map()`: Enables gloss mapping

### Shader Generator Configuration

The ShaderGenerator itself can be configured through various config variables:

- `basic-shaders-only`: Limits generated shaders to basic functionality
- `shader-auto-normal-maps`: Controls normal mapping
- `shader-auto-glow-maps`: Controls glow mapping

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:104-125]()

## Debugging Generated Shaders

To debug auto-generated shaders:

1. Enable the `gl-debug` and `gl-debug-synchronous` config variables
2. Set the `shader-debug` variable to see generated shader code
3. Use `shader-dump` to save generated shaders to files

The shader generator adds helpful comments to identify different sections of the generated code, making it easier to understand and debug.

Sources: [panda/src/glstuff/glGraphicsStateGuardian_src.cxx:993-1026]()

## Conclusion

The Shader Generation system in Panda3D provides an elegant transition from the fixed-function pipeline to modern shader-based rendering while maintaining backward compatibility. It automatically handles complex rendering features without requiring developers to write manual shaders, though custom shaders can always be used when more control is needed.

This automatic shader generation is particularly valuable for:
- Legacy applications transitioning to modern rendering
- Rapid prototyping
- Applications where shader development resources are limited
- Maintaining consistent rendering across different hardware capabilities

---

# Page: Platform Windowing

# Platform Windowing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/display/get_x11.h
- panda/src/display/graphicsWindow.cxx
- panda/src/display/graphicsWindow.h
- panda/src/display/graphicsWindow_ext.cxx
- panda/src/display/graphicsWindow_ext.h
- panda/src/putil/buttonMap.I
- panda/src/putil/buttonMap.cxx
- panda/src/putil/buttonMap.h
- panda/src/putil/buttonRegistry.cxx
- panda/src/putil/buttonRegistry.h
- panda/src/windisplay/winGraphicsWindow.cxx
- panda/src/windisplay/winGraphicsWindow.h
- panda/src/x11display/config_x11display.cxx
- panda/src/x11display/config_x11display.h
- panda/src/x11display/x11GraphicsPipe.I
- panda/src/x11display/x11GraphicsPipe.cxx
- panda/src/x11display/x11GraphicsPipe.h
- panda/src/x11display/x11GraphicsWindow.cxx
- panda/src/x11display/x11GraphicsWindow.h

</details>



This page documents Panda3D's platform-specific window implementations and how they abstract operating system windowing APIs. It covers the `GraphicsWindow` base class and its platform-specific subclasses (`WinGraphicsWindow` for Windows, `x11GraphicsWindow` for X11/Linux), window creation and management, input device handling, and event processing.

For information about the rendering pipeline that uses these windows, see [Graphics Pipeline](#3.1). For details about how the application framework initializes windows, see [ShowBase](#5.1).

## Platform Abstraction Architecture

Panda3D abstracts platform-specific windowing through a class hierarchy rooted at `GraphicsWindow`. Each platform provides a concrete implementation that interfaces with the native OS windowing system.

```mermaid
graph TB
    subgraph "Application Layer"
        ShowBase["ShowBase<br/>direct/src/showbase"]
        App["Application Code"]
    end
    
    subgraph "Abstract Interface"
        GraphicsWindow["GraphicsWindow<br/>panda/src/display/graphicsWindow.h"]
        GraphicsOutput["GraphicsOutput"]
        WindowProperties["WindowProperties<br/>window configuration"]
    end
    
    subgraph "Windows Platform"
        WinGraphicsWindow["WinGraphicsWindow<br/>panda/src/windisplay/winGraphicsWindow.cxx"]
        WinGraphicsPipe["WinGraphicsPipe"]
        Win32API["Win32 API<br/>HWND, messages"]
    end
    
    subgraph "X11/Linux Platform"
        x11GraphicsWindow["x11GraphicsWindow<br/>panda/src/x11display/x11GraphicsWindow.cxx"]
        x11GraphicsPipe["x11GraphicsPipe"]
        XlibAPI["Xlib API<br/>Display, Window, XEvent"]
    end
    
    subgraph "Input Management"
        InputDevice["InputDevice"]
        GraphicsWindowInputDevice["GraphicsWindowInputDevice"]
        ButtonMap["ButtonMap<br/>keyboard mapping"]
    end
    
    App --> GraphicsWindow
    ShowBase --> GraphicsWindow
    GraphicsWindow --> WindowProperties
    GraphicsWindow -.inherits.- GraphicsOutput
    
    WinGraphicsWindow -.implements.- GraphicsWindow
    WinGraphicsWindow --> WinGraphicsPipe
    WinGraphicsWindow --> Win32API
    
    x11GraphicsWindow -.implements.- GraphicsWindow
    x11GraphicsWindow --> x11GraphicsPipe
    x11GraphicsWindow --> XlibAPI
    
    GraphicsWindow --> GraphicsWindowInputDevice
    GraphicsWindowInputDevice -.implements.- InputDevice
    GraphicsWindowInputDevice --> ButtonMap
```

**Sources:** [panda/src/display/graphicsWindow.h:40-193](), [panda/src/windisplay/winGraphicsWindow.h:14-313](), [panda/src/x11display/x11GraphicsWindow.h:14-145]()

## Base GraphicsWindow Class

`GraphicsWindow` extends `GraphicsOutput` to provide windowing-specific functionality. It manages window properties, input devices, and user event processing.

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| Window Properties | Current and requested window state | `get_properties()`, `request_properties()`, `set_properties_now()` |
| Input Devices | Mouse, keyboard, touch input | `get_input_device()`, `get_pointer()`, `move_pointer()` |
| Event Processing | Process OS messages | `process_events()` |
| Window Operations | Open, close, minimize, etc. | `open_window()`, `close_window()` |

The base class maintains three sets of properties:
- `_properties`: Current actual window properties
- `_requested_properties`: Properties to apply at next `process_events()`
- `_rejected_properties`: Properties that couldn't be applied

**Sources:** [panda/src/display/graphicsWindow.h:40-193](), [panda/src/display/graphicsWindow.cxx:32-681]()

## Windows Platform Implementation

`WinGraphicsWindow` implements windowing for Microsoft Windows using the Win32 API. It manages window creation, Win32 message processing, and Windows-specific input handling.

```mermaid
graph TB
    subgraph "WinGraphicsWindow Lifecycle"
        Create["open_window()<br/>winGraphicsWindow.cxx:547"]
        Register["register_window_class()<br/>Create WNDCLASS"]
        CreateWin["CreateWindow()<br/>Win32 API"]
        WndProc["window_proc()<br/>Message handler"]
        ProcessMsg["process_events()<br/>PeekMessage loop"]
        Close["close_window()<br/>DestroyWindow"]
    end
    
    subgraph "Message Processing"
        MSG["Win32 MSG"]
        WM_SIZE["WM_SIZE<br/>handle_reshape()"]
        WM_KEYDOWN["WM_KEYDOWN<br/>handle_keypress()"]
        WM_MOUSEMOVE["WM_MOUSEMOVE<br/>set_pointer_in_window()"]
        WM_CLOSE["WM_CLOSE<br/>throw close event"]
    end
    
    subgraph "Input Handling"
        RawInput["WM_INPUT<br/>raw mouse/keyboard"]
        IME["WM_IME_*<br/>international text"]
        Touch["WM_TOUCH<br/>multitouch"]
    end
    
    Create --> Register
    Register --> CreateWin
    CreateWin --> WndProc
    WndProc --> ProcessMsg
    ProcessMsg --> MSG
    MSG --> WM_SIZE
    MSG --> WM_KEYDOWN
    MSG --> WM_MOUSEMOVE
    MSG --> WM_CLOSE
    MSG --> RawInput
    MSG --> IME
    MSG --> Touch
    Close --> CreateWin
```

### Windows Window Creation

The window creation process involves several steps:

1. **Window Class Registration**: [panda/src/windisplay/winGraphicsWindow.cxx:1472-1520]() registers a `WNDCLASS` with Windows, specifying the window procedure and other attributes.

2. **Style Calculation**: [panda/src/windisplay/winGraphicsWindow.cxx:1081-1112]() in `make_style()` determines appropriate `WS_*` flags based on properties (fullscreen, undecorated, fixed size).

3. **Window Creation**: [panda/src/windisplay/winGraphicsWindow.cxx:1219-1254]() calls `CreateWindow()` or `CreateWindowEx()` to create the native window.

4. **Window Handle Storage**: [panda/src/windisplay/winGraphicsWindow.cxx:573]() stores the `HWND` in `_window_handles` map for message routing.

### Windows Message Processing

The message loop processes Win32 events in `process_events()`:

```mermaid
graph LR
    ProcessEvents["process_events()<br/>line 229"]
    PeekMessage["PeekMessage()<br/>check queue"]
    GetMessage["GetMessage()<br/>retrieve"]
    DispatchMessage["DispatchMessage()<br/>send to WndProc"]
    StaticWndProc["static_window_proc()<br/>line 1609"]
    InstanceWndProc["window_proc()<br/>virtual handler"]
    
    ProcessEvents --> PeekMessage
    PeekMessage -->|has message| GetMessage
    GetMessage --> DispatchMessage
    DispatchMessage --> StaticWndProc
    StaticWndProc --> InstanceWndProc
    PeekMessage -->|no message| ProcessEvents
```

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:228-257](), [panda/src/windisplay/winGraphicsWindow.cxx:1609-1751]()

### Windows Input Handling

| Input Type | Windows Message | Handler Method | Implementation |
|------------|-----------------|----------------|----------------|
| Keyboard | `WM_KEYDOWN`/`WM_KEYUP` | `handle_keypress()`/`handle_keyrelease()` | [winGraphicsWindow.cxx:1877-1951]() |
| Mouse Motion | `WM_MOUSEMOVE` | `handle_mouse_motion()` | [winGraphicsWindow.cxx:2081-2103]() |
| Mouse Buttons | `WM_LBUTTONDOWN` etc. | Button events via `_input` | [winGraphicsWindow.cxx:1783-1828]() |
| Raw Input | `WM_INPUT` | `handle_raw_input()` | [winGraphicsWindow.cxx:2142-2246]() |
| IME | `WM_IME_COMPOSITION` | International text input | [winGraphicsWindow.cxx:1999-2075]() |
| Touch | `WM_TOUCH` | Touch events | [winGraphicsWindow.cxx:1829-1876]() |

The `WinGraphicsWindow` maintains a static map `_window_handles` that maps `HWND` to `WinGraphicsWindow*` instances, allowing the static window procedure to route messages to the correct instance.

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:1609-2246](), [panda/src/windisplay/winGraphicsWindow.h:64-313]()

## X11/Linux Platform Implementation

`x11GraphicsWindow` implements windowing for X11-based systems (Linux, BSD) using Xlib. It handles X11 event processing, window management hints, and various X extensions.

```mermaid
graph TB
    subgraph "x11GraphicsWindow Lifecycle"
        Create["open_window()<br/>x11GraphicsWindow.cxx"]
        CreateX11["XCreateWindow()<br/>Xlib call"]
        SetWM["set_wm_properties()<br/>window manager hints"]
        MapWindow["XMapWindow()<br/>show window"]
        EventLoop["process_events()<br/>XCheckIfEvent loop"]
        Close["close_window()<br/>XDestroyWindow"]
    end
    
    subgraph "Event Processing"
        XEvent["XEvent"]
        ConfigureNotify["ConfigureNotify<br/>size/position change"]
        KeyPress["KeyPress/KeyRelease<br/>keyboard input"]
        ButtonPress["ButtonPress/Release<br/>mouse buttons"]
        MotionNotify["MotionNotify<br/>mouse movement"]
        ClientMessage["ClientMessage<br/>WM_DELETE_WINDOW"]
        FocusIn["FocusIn/FocusOut<br/>focus changes"]
    end
    
    subgraph "Extensions"
        XRandr["XRandr<br/>resolution control"]
        XInput2["XInput2<br/>raw mouse events"]
        XIM["XIM/XIC<br/>international input"]
        XCursor["XCursor<br/>custom cursors"]
    end
    
    Create --> CreateX11
    CreateX11 --> SetWM
    SetWM --> MapWindow
    MapWindow --> EventLoop
    EventLoop --> XEvent
    XEvent --> ConfigureNotify
    XEvent --> KeyPress
    XEvent --> ButtonPress
    XEvent --> MotionNotify
    XEvent --> ClientMessage
    XEvent --> FocusIn
    EventLoop --> XRandr
    EventLoop --> XInput2
    EventLoop --> XIM
    EventLoop --> XCursor
    Close --> CreateX11
```

### X11 Window Creation

The window creation sequence:

1. **Visual Selection**: The derived class (e.g., `glGraphicsWindow`) selects an appropriate `XVisualInfo`
2. **Colormap Setup**: [x11GraphicsWindow.cxx:setup_colormap()]() creates a colormap for the visual
3. **Window Creation**: Creates an X11 window with `XCreateWindow()`
4. **WM Hints**: [x11GraphicsWindow.cxx:set_wm_properties()]() sets window manager properties using atoms like `_NET_WM_STATE`
5. **Input Context**: Creates an `XIC` for international text input via `XCreateIC()`

### X11 Event Processing

The event loop uses `XCheckIfEvent()` with a custom predicate to filter events for this window:

```mermaid
graph LR
    ProcessEvents["process_events()<br/>line 290"]
    CheckEvent["XCheckIfEvent()<br/>with check_event()"]
    FilterEvent["XFilterEvent()<br/>for XIM"]
    HandleEvent["Switch on event.type"]
    
    ConfigureEvent["ConfigureNotify<br/>handle_reshape()"]
    KeyEvent["KeyPress/Release<br/>handle_keystroke()"]
    MouseEvent["Button/Motion<br/>update pointer"]
    PropertyEvent["PropertyNotify<br/>_NET_WM_STATE"]
    
    ProcessEvents --> CheckEvent
    CheckEvent -->|event matches| FilterEvent
    FilterEvent -->|not filtered| HandleEvent
    HandleEvent --> ConfigureEvent
    HandleEvent --> KeyEvent
    HandleEvent --> MouseEvent
    HandleEvent --> PropertyEvent
    CheckEvent -->|no more events| ProcessEvents
```

**Sources:** [panda/src/x11display/x11GraphicsWindow.cxx:289-680]()

### X11 Extensions Support

| Extension | Purpose | Configuration | Implementation |
|-----------|---------|---------------|----------------|
| **XRandr** | Resolution/fullscreen control | `x_support_xrandr` | [x11GraphicsPipe.cxx:191-256]() |
| **XInput2** | Raw mouse events | `x_support_xinput2` | [x11GraphicsPipe.cxx:258-297]() |
| **XF86DGA** | Direct graphics access (legacy) | `x_support_xf86dga` | [x11GraphicsPipe.cxx:123-151]() |
| **XCursor** | Custom cursor support | `x_support_xcursor` | [x11GraphicsPipe.cxx:153-188]() |
| **XIM** | Input method for intl. text | Always attempted | [x11GraphicsPipe.cxx:374-384]() |

These extensions are dynamically loaded at runtime using `dlopen()` and function pointers are stored in `x11GraphicsPipe`.

**Sources:** [panda/src/x11display/x11GraphicsPipe.cxx:36-448](), [panda/src/x11display/config_x11display.cxx:28-136]()

### X11 Window Manager Interaction

X11 windows communicate with the window manager via properties and client messages:

| Atom | Purpose | Usage |
|------|---------|-------|
| `WM_DELETE_WINDOW` | User closes window | [x11GraphicsWindow.cxx:491-510]() |
| `_NET_WM_STATE` | Fullscreen, maximized state | [x11GraphicsWindow.cxx:627-664]() |
| `_NET_WM_NAME` | UTF-8 window title | Set via `set_wm_properties()` |
| `_NET_WM_PING` | Responsiveness check | [x11GraphicsWindow.cxx:511-517]() |
| `_NET_STARTUP_ID` | Application launch notification | [x11GraphicsPipe.cxx:469-538]() |

**Sources:** [panda/src/x11display/x11GraphicsWindow.cxx:290-680](), [panda/src/x11display/x11GraphicsPipe.h:171-190]()

## Input Device Management

Each `GraphicsWindow` maintains a vector of `InputDevice` objects, typically containing at least one `GraphicsWindowInputDevice` for the system keyboard and mouse.

```mermaid
graph TB
    GraphicsWindow["GraphicsWindow<br/>_input_devices vector"]
    Device0["Device 0<br/>GraphicsWindowInputDevice<br/>system keyboard+mouse"]
    Device1["Device 1<br/>Raw mouse 1<br/>(if enabled)"]
    Device2["Device 2<br/>Raw mouse 2<br/>(if enabled)"]
    
    InputDevice["InputDevice<br/>base class"]
    PointerData["PointerData<br/>x, y, in_window"]
    ButtonState["Button States<br/>down/up events"]
    
    GraphicsWindow --> Device0
    GraphicsWindow --> Device1
    GraphicsWindow --> Device2
    
    Device0 -.implements.- InputDevice
    Device1 -.implements.- InputDevice
    Device2 -.implements.- InputDevice
    
    Device0 --> PointerData
    Device0 --> ButtonState
```

### Keyboard Input Processing

Keyboard input flows through several layers:

1. **Raw Button Events**: Platform-specific key codes generate raw button events
2. **Button Mapping**: `ButtonMap` translates raw buttons to virtual buttons
3. **Key Events**: Virtual buttons generate Panda events (e.g., "arrow_left")

**Windows Keyboard Flow:**
```mermaid
graph LR
    WM_KEYDOWN["WM_KEYDOWN<br/>wparam=VK_*"]
    lookup_key["lookup_key()<br/>VK to ButtonHandle"]
    handle_keypress["handle_keypress()<br/>generate event"]
    button_down["_input->button_down()"]
    
    WM_KEYDOWN --> lookup_key
    lookup_key --> handle_keypress
    handle_keypress --> button_down
```

**X11 Keyboard Flow:**
```mermaid
graph LR
    KeyPress["KeyPress<br/>keycode"]
    map_button["map_button()<br/>XKeycodeToKeysym"]
    handle_keystroke["handle_keystroke()<br/>with XIM support"]
    button_down["_input->button_down()"]
    
    KeyPress --> map_button
    map_button --> handle_keystroke
    handle_keystroke --> button_down
```

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:1877-1951](), [panda/src/x11display/x11GraphicsWindow.cxx:440-451]()

### Mouse Input Modes

Panda3D supports three mouse modes specified by `WindowProperties::MouseMode`:

| Mode | Description | Windows Implementation | X11 Implementation |
|------|-------------|------------------------|-------------------|
| `M_absolute` | Standard cursor | Default behavior | Default behavior |
| `M_relative` | Relative motion only | Raw Input API | XInput2 or XF86DGA |
| `M_confined` | Cursor confined to window | `ClipCursor()` | `XGrabPointer()` |

**Relative Mouse Mode (Windows):**
```mermaid
graph LR
    RequestRelative["set_properties_now()<br/>M_relative"]
    EnableRawInput["enable_raw_input()<br/>RegisterRawInputDevices"]
    WM_INPUT["WM_INPUT message"]
    handle_raw_input["handle_raw_input()<br/>RAWINPUT struct"]
    UpdatePointer["set_pointer_in_window()<br/>delta x, y"]
    
    RequestRelative --> EnableRawInput
    EnableRawInput --> WM_INPUT
    WM_INPUT --> handle_raw_input
    handle_raw_input --> UpdatePointer
```

**Relative Mouse Mode (X11):**
```mermaid
graph LR
    RequestRelative["set_properties_now()<br/>M_relative"]
    EnableRaw["enable_raw_mouse()<br/>XISelectEvents"]
    GenericEvent["GenericEvent<br/>XI_RawMotion"]
    ParseRaw["Parse XIRawEvent<br/>raw_values"]
    UpdatePointer["set_pointer_in_window()<br/>delta x, y"]
    
    RequestRelative --> EnableRaw
    EnableRaw --> GenericEvent
    GenericEvent --> ParseRaw
    ParseRaw --> UpdatePointer
```

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:739-759](), [panda/src/windisplay/winGraphicsWindow.cxx:2142-2246](), [panda/src/x11display/x11GraphicsWindow.cxx:411-438](), [panda/src/x11display/x11GraphicsPipe.cxx:543-591]()

### Touch Input (Windows)

Windows 7+ supports multitouch via `WM_TOUCH` messages:

1. **Registration**: [winGraphicsWindow.cxx:653-655]() calls `RegisterTouchWindow()` after window creation
2. **Event Handling**: [winGraphicsWindow.cxx:1829-1876]() processes `WM_TOUCH` and extracts `TOUCHINPUT` array
3. **Touch Info**: Stores up to 20 simultaneous touches in `_touches[MAX_TOUCHES]`
4. **Access**: `get_touch_info(index)` retrieves individual touch data

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:639-655](), [panda/src/windisplay/winGraphicsWindow.cxx:1829-1876]()

## Window Properties Management

Window properties are managed through a request-apply-notify cycle to handle asynchronous updates.

```mermaid
graph TB
    subgraph "Application Thread"
        Request["request_properties()<br/>add to _requested_properties"]
    end
    
    subgraph "Window Thread"
        ProcessEvents["process_events()<br/>called by GraphicsEngine"]
        SetNow["set_properties_now()<br/>apply properties"]
        OpenClose["open_window() or<br/>close_window()"]
        Reshape["do_reshape_request()<br/>resize/move"]
        SetProp["Platform-specific<br/>property setting"]
    end
    
    subgraph "OS Events"
        OSEvent["OS Window Event<br/>(resize, move, etc)"]
        HandleReshape["handle_reshape()<br/>or similar"]
        SystemChanged["system_changed_properties()<br/>update _properties"]
    end
    
    subgraph "Application Query"
        GetProperties["get_properties()<br/>return current _properties"]
        WindowEvent["throw 'window-event'<br/>with window as param"]
    end
    
    Request --> ProcessEvents
    ProcessEvents --> SetNow
    SetNow --> OpenClose
    SetNow --> Reshape
    SetNow --> SetProp
    
    OSEvent --> HandleReshape
    HandleReshape --> SystemChanged
    SystemChanged --> WindowEvent
    
    WindowEvent -.notify.-> GetProperties
```

### Property Application Flow

| Property | Windows Method | X11 Method | Notes |
|----------|----------------|------------|-------|
| **Size** | `SetWindowPos()` | `XConfigureWindow()` | [winGraphicsWindow.cxx:833](), [x11GraphicsWindow.cxx:888]() |
| **Origin** | `SetWindowPos()` | `XMoveWindow()` | [winGraphicsWindow.cxx:833](), [x11GraphicsWindow.cxx:895]() |
| **Title** | `SetWindowTextW()` | `XSetWMName()` | [winGraphicsWindow.cxx:362](), via `set_wm_properties()` |
| **Fullscreen** | `ChangeDisplaySettings()` | `XRRSetScreenConfig()` | [winGraphicsWindow.cxx:969](), [x11GraphicsWindow.cxx:767]() |
| **Minimized** | `ShowWindow(SW_MINIMIZE)` | `XIconifyWindow()` | [winGraphicsWindow.cxx:425]() |
| **Cursor Hidden** | `ShowCursor(FALSE)` | `XGrabPointer()` with hidden cursor | [winGraphicsWindow.cxx:379]() |
| **Z-Order** | `SetWindowPos()` with `HWND_TOPMOST` | `_NET_WM_STATE_ABOVE` atom | [winGraphicsWindow.cxx:1446]() |

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:273-493](), [panda/src/x11display/x11GraphicsWindow.cxx:694-939]()

### Fullscreen Mode

Fullscreen mode requires changing display resolution and window styling:

**Windows Fullscreen:**
1. `find_acceptable_display_mode()` searches for compatible resolution
2. `ChangeDisplaySettings()` switches to fullscreen mode
3. Window style changed to `WS_POPUP | WS_SYSMENU`
4. Window positioned at (0,0) covering entire screen

**X11 Fullscreen:**
1. `_XRRGetScreenInfo()` queries available resolutions via XRandr
2. `_XRRSetScreenConfig()` changes screen resolution if needed
3. `_NET_WM_STATE_FULLSCREEN` atom set on window
4. Window positioned and sized to cover CRTC

**Sources:** [panda/src/windisplay/winGraphicsWindow.cxx:945-992](), [panda/src/windisplay/winGraphicsWindow.cxx:998-1058](), [panda/src/x11display/x11GraphicsWindow.cxx:717-820]()

## Thread Safety and Synchronization

Platform windowing operations must execute on specific threads:

| Platform | Preferred Thread | Reason | Configuration |
|----------|------------------|--------|---------------|
| **Windows** | Draw thread | OpenGL context creation requires draw thread | `get_preferred_window_thread()` returns `PWT_draw` |
| **X11** | App thread | Xlib not fully thread-safe | `get_preferred_window_thread()` returns `PWT_app` |

**X11 Mutex Protection:**
X11 operations are protected by `x11GraphicsPipe::_x_mutex` (a `LightReMutex`):
- All Xlib calls must hold this mutex
- Used in: `process_events()`, `set_properties_now()`, rendering calls
- See [x11GraphicsWindow.cxx:291](), [x11GraphicsWindow.cxx:705]()

**Windows Message Synchronization:**
Windows uses a static map to route messages to correct instances:
- `_window_handles` maps `HWND` → `WinGraphicsWindow*`
- `_creating_window` handles messages during `CreateWindow()`
- See [winGraphicsWindow.cxx:573](), [winGraphicsWindow.cxx:1609-1622]()

**Sources:** [panda/src/x11display/x11GraphicsPipe.cxx:657-675](), [panda/src/x11display/x11GraphicsPipe.h:275](), [panda/src/windisplay/winGraphicsWindow.cxx:53-54](), [panda/src/windisplay/winGraphicsWindow.cxx:206-208]()

## Configuration Variables

Platform windowing behavior is controlled via PRC configuration:

**X11 Configuration:**
| Variable | Default | Purpose |
|----------|---------|---------|
| `display` | `$DISPLAY` | X display connection string |
| `x-init-threads` | `false` | Call `XInitThreads()` on startup |
| `x-support-xcursor` | `true` | Enable XCursor for custom cursors |
| `x-support-xinput2` | `true` | Enable XInput2 for raw mouse |
| `x-support-xf86dga` | `true` | Enable XF86DGA for relative mouse |
| `x-support-xrandr` | `true` | Enable XRandr for resolution changes |
| `x-cursor-size` | `-1` (auto) | Custom cursor size in pixels |
| `x-wm-class` | `""` | WM_CLASS property for window manager |
| `x-detectable-auto-repeat` | `true` | Enable detectable key auto-repeat |

**Sources:** [panda/src/x11display/config_x11display.cxx:32-118](), [panda/src/x11display/config_x11display.h:14-47]()

**General Configuration:**
| Variable | Default | Purpose |
|----------|---------|---------|
| `win-unexposed-draw` | config-dependent | Draw even when window is hidden |
| `pixel-zoom` | `1.0` | Pixel scaling factor |

**Sources:** [panda/src/display/graphicsWindow.cxx:66-67]()

---

# Page: Python Integration

# Python Integration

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
- dtool/src/interrogatedb/py_compat.h
- dtool/src/interrogatedb/py_panda.I
- dtool/src/interrogatedb/py_panda.h
- dtool/src/prc/CMakeLists.txt
- panda/CMakeLists.txt
- panda/src/audio/CMakeLists.txt
- panda/src/display/CMakeLists.txt
- panda/src/downloader/CMakeLists.txt
- panda/src/egg/eggNode_ext.cxx
- panda/src/express/CMakeLists.txt
- panda/src/grutil/CMakeLists.txt
- panda/src/movies/CMakeLists.txt
- panda/src/ode/CMakeLists.txt
- panda/src/pandabase/CMakeLists.txt
- panda/src/pgraph/CMakeLists.txt
- panda/src/pipeline/CMakeLists.txt
- panda/src/pnmimage/CMakeLists.txt
- panda/src/putil/CMakeLists.txt
- panda/src/putil/typedWritable_ext.cxx

</details>



This document provides an overview of how Panda3D integrates with Python, allowing developers to use Python to create applications with the Panda3D engine. Panda3D is primarily written in C++, but its Python integration allows for high-level scripting while maintaining the performance benefits of the C++ engine.

For information about specific Python modules included with Panda3D, see [Application Framework](#5) and its subpages. For information about extending Panda3D with your own Python code, see [Deployment and Distribution](#7).

## Overview of Python Integration

Panda3D's Python integration consists of several key components that work together to provide a seamless experience for Python developers:

1. **Interrogate System** - A build-time tool that automatically generates Python bindings for C++ code
2. **C++/Python Bridge** - A runtime system that handles conversion between Python and C++ objects
3. **Virtual File System (VFS) Integration** - Python modules for interfacing with Panda3D's VFS
4. **Python Convenience Modules** - Various Python modules providing high-level APIs for the engine

Together, these components allow Python code to interact with Panda3D's C++ engine naturally, making it easier to develop 3D applications without sacrificing performance.

```mermaid
graph TD
    subgraph "Python Integration Architecture"
        PyCode["Python User Code"]
        Bridge["C++/Python Bridge"]
        Engine["Panda3D C++ Engine"]
        
        PyCode --> Bridge
        Bridge --> Engine
        Engine --> Bridge
        Bridge --> PyCode
        
        VFSImp["VFS Importer"]
        StdPy["Standard Python Replacements"]
        
        PyCode --> VFSImp
        PyCode --> StdPy
        VFSImp --> Engine
        StdPy --> Engine
    end
```

Sources: direct/src/showbase/ShowBase.py:118-151, dtool/src/interrogatedb/py_panda.h:39-48, direct/src/showbase/VFSImporter.py:1-16

## Interrogate System

The Interrogate system is Panda3D's binding generator that automatically creates Python interfaces for C++ classes. During the build process, it analyzes C++ header files and generates appropriate Python wrapper code.

```mermaid
graph LR
    subgraph "Interrogate Binding Generation"
        CPP["C++ Classes"]
        Headers["C++ Headers"]
        Interrogate["Interrogate Tool"]
        Parser["parse_file"]
        Module["interrogate_module"]
        Bindings["Python Bindings"]
        
        CPP --> Headers
        Headers --> Parser
        Parser --> Interrogate
        Interrogate --> Module
        Module --> Bindings
    end
```

The generated bindings include:

1. Python classes that match C++ classes
2. Python methods that call C++ methods
3. Type conversion between Python and C++ data types
4. Memory management for C++ objects owned by Python

When you import Panda3D modules in Python, you're actually accessing these auto-generated Python bindings, which seamlessly connect to the C++ implementation.

Sources: direct/src/showbase/ShowBase.py:30-37, dtool/src/interrogatedb/py_panda.h:80-90

## C++/Python Bridge

The C++/Python bridge is the runtime component that handles the interaction between Python objects and C++ objects. It consists of key structures defined in `py_panda.h`.

### Core Structures

The two main structures in the bridge are:

1. **Dtool_PyInstDef** - A Python object that contains a pointer to a C++ object
2. **Dtool_PyTypedObject** - Represents a Python class that wraps a C++ class

```mermaid
graph TD
    subgraph "Python/C++ Object Relationship"
        PyObj["Python Object<br>(Dtool_PyInstDef)"]
        CPPObj["C++ Object"]
        PyType["Python Type<br>(Dtool_PyTypedObject)"]
        CPPType["C++ Class Type"]
        
        PyObj -->|"_ptr_to_object"| CPPObj
        PyObj -->|"_My_Type"| PyType
        PyType -->|"_type"| CPPType
    end
```

When Python code creates or accesses Panda3D objects, it's working with these `Dtool_PyInstDef` instances that wrap and manage the underlying C++ objects.

### Creating Python Instances

The function `DTool_CreatePyInstance` is responsible for creating Python objects that wrap C++ objects:

```
DTool_CreatePyInstance(void *cpp_object, Dtool_PyTypedObject &class_type, 
                       bool memory_rules, bool is_const)
```

It takes a pointer to a C++ object, information about the Python type, and metadata about memory management, and returns a Python object that wraps the C++ object.

Sources: dtool/src/interrogatedb/py_panda.h:50-70, dtool/src/interrogatedb/py_panda.h:73-87, dtool/src/interrogatedb/py_panda.h:281-285

## Python Extensions

Beyond the basic binding mechanism, Panda3D provides several Python extensions to improve integration with the engine.

### Virtual File System Integration

The `VFSImporter` module allows Python to import modules directly from Panda3D's Virtual File System, including files inside mounted archives.

```mermaid
graph LR
    subgraph "VFS Python Integration"
        PyImport["Python import"]
        VFSImp["VFSImporter"]
        VFS["VirtualFileSystem"]
        MountPoint["Mounted Files<br>(.mf archives, etc.)"]
        
        PyImport -->|"uses"| VFSImp
        VFSImp -->|"reads from"| VFS
        VFS -->|"accesses"| MountPoint
        VFS -->|"returns"| PyModule["Python Module"]
        PyModule -->|"loaded by"| PyImport
    end
```

This allows developers to package Python modules alongside other assets in archive files, which can be mounted and accessed through the VFS.

### Standard Python Replacements

Panda3D provides replacements for several standard Python modules in the `direct/src/stdpy` directory:

- **file.py** - Reimplements Python's file I/O with Panda3D's VFS
- **threading.py** - Uses Panda3D's threading instead of OS threads
- **glob.py** - File pattern matching using the VFS
- **thread.py** - Low-level threading using Panda3D's threads

These modules allow Python code to use familiar syntax while working with Panda3D's systems rather than the operating system's.

Sources: direct/src/showbase/VFSImporter.py:41-105, direct/src/stdpy/file.py:1-16, direct/src/stdpy/threading.py:1-19

## Python Runtime Integration

Panda3D's `ShowBase` class sets up many components and makes them available globally to Python code.

```mermaid
graph TD
    subgraph "ShowBase Python Integration"
        SB["ShowBase"]
        Builtins["Python Builtins"]
        
        SB -->|"populates"| Builtins
        
        Builtins --> Base["base"]
        Builtins --> Render["render"]
        Builtins --> Camera["camera"]
        Builtins --> Loader["loader"]
        Builtins --> TaskMgr["taskMgr"]
        Builtins --> Messenger["messenger"]
    end
```

When a Panda3D application initializes `ShowBase`, it adds several objects to the Python built-in namespace, making them globally accessible without requiring imports. This includes:

- **base** - The ShowBase instance itself
- **render** - The root of the 3D scene graph
- **camera** - The main camera
- **loader** - For loading models, textures, etc.
- **taskMgr** - The task manager for scheduling code
- **messenger** - The event messaging system

While convenient for prototyping, larger projects might avoid using these global variables and maintain explicit object references instead.

Sources: direct/src/showbase/ShowBase.py:522-559, direct/src/showbase/ShowBaseGlobal.py:8-32

## Task System and Python

Panda3D's task system allows scheduling Python functions to be called periodically or in the future. The `Task` module provides a Python wrapper around Panda3D's C++ `AsyncTaskManager`.

```mermaid
graph TD
    subgraph "Task System Integration"
        UserCode["Python User Code"]
        TaskManager["TaskManager"]
        PyTask["Python Task"]
        CPPTask["C++ AsyncTask"]
        
        UserCode -->|"taskMgr.add()"| TaskManager
        TaskManager -->|"creates"| PyTask
        PyTask -->|"wraps"| CPPTask
        CPPTask -->|"calls"| PyFunc["Python Function"]
    end
```

Python functions can be added to the task manager, which will call them according to the specified schedule. The Task module also supports Python coroutines, allowing for asynchronous code.

Sources: direct/src/task/Task.py:1-16, direct/src/task/Task.py:146-177

## Extensions and Helpers

Panda3D provides helper functions to extend native classes from Python:

```python
def Dtool_funcToMethod(func, cls, method_name=None):
    """Adds func to class so it is an accessible method"""
    func.__func__ = func
    func.__self__ = None
    if not method_name:
        method_name = func.__name__
    cls.DtoolClassDict[method_name] = func
```

This allows adding new methods to C++ classes from Python, extending their functionality without modifying the C++ code.

### NodePath Extensions

A key example is NodePath, which has many Python extensions that provide additional functionality beyond the C++ implementation. These extensions are registered at import time:

```python
# Register the extension methods for NodePath.
from direct.extensions_native import NodePath_extensions
```

Sources: direct/src/extensions_native/extension_native_helpers.py:1-19, direct/src/showbase/ShowBase.py:122

## Common Python Usage Patterns

The following table illustrates common Python patterns when working with Panda3D:

| Pattern | Python Code | What Happens |
|---------|-------------|--------------|
| Creating objects | `model = loader.loadModel("model.egg")` | Python calls into C++ through bindings to load a model |
| Assigning properties | `model.setPos(1, 2, 3)` | Python method calls corresponding C++ method on NodePath |
| Event handling | `self.accept("mouse1", self.onClick)` | Python function is registered as a callback for a C++ event |
| Task scheduling | `taskMgr.add(self.update, "update")` | Python function is wrapped as an AsyncTask in C++ |
| Loading from VFS | `from direct.gui import DirectGui` | VFSImporter finds the module in the VFS and imports it |

This tight integration between Python and C++ allows for rapid development with Python while maintaining the performance benefits of C++.

Sources: direct/src/showbase/Loader.py:184-235, direct/src/actor/Actor.py:130-187

## Conclusion

Panda3D's Python integration is a sophisticated system that allows developers to use Python's ease of use while retaining C++'s performance. The Interrogate system automatically generates Python bindings, the C++/Python bridge handles runtime interactions, and additional Python modules provide high-level access to the engine's features.

Understanding how this integration works can help developers make the most of Panda3D, whether they're creating simple prototypes or complex applications.

---

# Page: Interrogate System

# Interrogate System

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
- dtool/src/interrogatedb/py_compat.h
- dtool/src/interrogatedb/py_panda.I
- dtool/src/interrogatedb/py_panda.h
- dtool/src/prc/CMakeLists.txt
- panda/CMakeLists.txt
- panda/src/audio/CMakeLists.txt
- panda/src/display/CMakeLists.txt
- panda/src/downloader/CMakeLists.txt
- panda/src/egg/eggNode_ext.cxx
- panda/src/express/CMakeLists.txt
- panda/src/grutil/CMakeLists.txt
- panda/src/movies/CMakeLists.txt
- panda/src/ode/CMakeLists.txt
- panda/src/pandabase/CMakeLists.txt
- panda/src/pgraph/CMakeLists.txt
- panda/src/pipeline/CMakeLists.txt
- panda/src/pnmimage/CMakeLists.txt
- panda/src/putil/CMakeLists.txt
- panda/src/putil/typedWritable_ext.cxx

</details>



The Interrogate System is Panda3D's build-time tool for automatically generating Python bindings from C++ code. It parses C++ header files, extracts type information, and generates wrapper code that bridges Python and C++.

## Overview

Interrogate operates in two phases during the build process:

1. **Component-level interrogation**: The `interrogate` tool parses C++ headers for each library component, generating wrapper code and a database file
2. **Module generation**: The `interrogate_module` tool combines multiple component databases into a Python module initialization file

The generated wrapper code is then compiled into Python extension modules (`.so`/`.pyd` files) that can be imported from Python.

**High-Level Build Flow**

```mermaid
graph TB
    CppHeaders["C++ Header Files<br/>(*.h)"] --> interrogate["interrogate tool"]
    interrogate --> WrapperCxx["Component Wrapper<br/>(target_igate.cxx)"]
    interrogate --> DatabaseIn["Component Database<br/>(target.in)"]
    
    DatabaseIn --> interrogate_module["interrogate_module tool"]
    interrogate_module --> ModuleCxx["Module Initialization<br/>(module_module.cxx)"]
    
    WrapperCxx --> Compiler["C++ Compiler"]
    ModuleCxx --> Compiler
    Compiler --> ExtensionModule["Python Extension Module<br/>(module.so/pyd)"]
    
    ExtensionModule --> Python["Python Runtime"]
```

Sources:
- [cmake/macros/Interrogate.cmake:134-282]()
- [cmake/macros/Interrogate.cmake:292-409]()

## Build System Configuration

### Interrogate Tool Setup

The build system must first obtain the `interrogate` and `interrogate_module` executables. This is configured in [dtool/Config.cmake:221-317]():

**Configuration Options**

| Option | Description | Default |
|--------|-------------|---------|
| `INTERROGATE_PYTHON_INTERFACE` | Generate Python bindings | ON (if HAVE_PYTHON) |
| `INTERROGATE_C_INTERFACE` | Generate C bindings | OFF |
| `BUILD_INTERROGATE` | Build interrogate from source | ON (if needed) |
| `INTERROGATE_OPTIONS` | Additional flags passed to interrogate | `-fnames;-string;-refcount;-assert` |
| `INTERROGATE_VERBOSE` | Enable verbose interrogate output | OFF |

When `BUILD_INTERROGATE` is enabled, CMake uses `ExternalProject_Add` to build interrogate from the separate interrogate repository [dtool/Config.cmake:264-288]().

**Interrogate Flags**

The base interrogate flags are defined in [cmake/macros/Interrogate.cmake:12-41]():

```
IGATE_FLAGS = 
  -DCPPPARSER 
  -D__cplusplus 
  -Dvolatile 
  -Dmutable
  -D_LP64  (on 64-bit)
  + platform-specific defines (WIN32, MSVC_VER, etc.)
```

Sources:
- [dtool/Config.cmake:221-317]()
- [cmake/macros/Interrogate.cmake:12-41]()

## CMake Integration

### target_interrogate Function

The `target_interrogate()` function marks which source files should be scanned by interrogate [cmake/macros/Interrogate.cmake:56-121]():

```cmake
target_interrogate(p3display ALL EXTENSIONS ${P3DISPLAY_IGATEEXT})
```

This function:
1. Accepts `ALL` keyword to interrogate all target sources, or specific source files
2. Accepts `EXTENSIONS` keyword to add extension files (Python-specific implementations)
3. Filters out files matching `INTERROGATE_EXCLUDE_REGEXES` (`.I`, `.N`, `.c`, `.lxx`, `.yxx`, `_src.*`)
4. Stores the absolute paths of files to interrogate in the target's `IGATE_SOURCES` property
5. Also stores `TARGET_SRCDIR` and `TARGET_BINDIR` properties for use during interrogation

**File Exclusion Rules**

Files matching these patterns are excluded from interrogation [cmake/macros/Interrogate.cmake:24-31]():

| Pattern | Description |
|---------|-------------|
| `.*\.I$` | Inline implementation files |
| `.*\.N$` | Interrogate directive files |
| `.*\.c$` | Pure C files |
| `.*\.lxx$` | Flex source files |
| `.*\.yxx$` | Bison source files |
| `.*_src\..*` | Source template files |

Sources:
- [cmake/macros/Interrogate.cmake:56-121]()
- [panda/src/display/CMakeLists.txt:107]()

### interrogate_sources Function

The `interrogate_sources()` function runs the interrogate tool on a target [cmake/macros/Interrogate.cmake:134-282]():

**Command Structure**

```
interrogate
  -oc ${output_cxx_file}
  -od ${database_file}
  -srcdir ${source_directory}
  -library ${target_name}
  ${INTERROGATE_OPTIONS}
  ${IGATE_FLAGS}
  ${language_flags}
  ${define_flags}
  -S ${parser_include_dirs}
  -I ${include_directories}
  ${source_files}
```

**Key Parameters**

- `-oc`: Output C++ wrapper file path (`target_igate.cxx`)
- `-od`: Output database file path (`target.in`)
- `-srcdir`: Base directory for relative paths
- `-library`: Library name for the database
- `-S`: Parser include directories (interrogate's substitute headers)
- `-I`: Normal include directories from the target
- Language flags: `-python-native -module ${module_name}` for Python bindings

The function extracts include directories and compile definitions from the target using generator expressions, then invokes interrogate as a custom command that produces the wrapper file and database file.

Sources:
- [cmake/macros/Interrogate.cmake:134-282]()

### add_python_module Function

The `add_python_module()` function orchestrates the complete module generation process [cmake/macros/Interrogate.cmake:292-409]():

**Usage Example**

```cmake
add_python_module(panda3d.core 
  p3chan p3char p3collide p3display
  LINK panda 
  IMPORT panda3d.core 
  INIT init_libpandaexpress)
```

**Process Steps**

```mermaid
graph TD
    ComponentTargets["Component Targets<br/>(p3chan, p3char, etc.)"] --> interrogate_sources["interrogate_sources()"]
    
    interrogate_sources --> CompWrappers["Component Wrappers<br/>(p3chan_igate.cxx, etc.)"]
    interrogate_sources --> CompDatabases["Component Databases<br/>(p3chan.in, etc.)"]
    
    CompDatabases --> interrogate_module_cmd["interrogate_module command"]
    
    interrogate_module_cmd --> ModuleWrapper["Module Wrapper<br/>(panda3d.core_module.cxx)"]
    
    CompWrappers --> add_python_target["add_python_target()"]
    ModuleWrapper --> add_python_target
    
    add_python_target --> ExtModule["Extension Module<br/>(panda3d/core.so)"]
```

The function:
1. Calls `interrogate_sources()` for each component target
2. Invokes `interrogate_module` to combine all `.in` databases into a module wrapper
3. Calls `add_python_target()` to create the final Python extension module
4. Links against the specified libraries (via `LINK` keyword)
5. Sets up module imports (via `IMPORT` keyword)

**interrogate_module Command**

```
interrogate_module
  -oc ${module_module.cxx}
  -module ${module_name}
  -library ${base_name}
  ${import_flags}
  ${INTERROGATE_MODULE_OPTIONS}
  ${IMOD_FLAGS}
  ${database_files}
```

Sources:
- [cmake/macros/Interrogate.cmake:292-409]()
- [panda/CMakeLists.txt:110]()

## Example: Building panda3d.core Module

**Component Interrogation**

The panda3d.core module combines multiple component libraries [panda/CMakeLists.txt:86-110]():

```cmake
set(CORE_MODULE_COMPONENTS
  p3chan p3char p3collide p3cull p3device p3dgraph p3display
  p3downloader p3event p3express p3gobj p3grutil p3gsgbase p3linmath
  # ... etc
)

add_python_module(panda3d.core ${CORE_MODULE_COMPONENTS} 
  LINK panda 
  INIT pyenv_init)
```

Each component (e.g., `p3display`) was previously marked for interrogation in its `CMakeLists.txt`:

```cmake
# panda/src/display/CMakeLists.txt
target_interrogate(p3display ALL EXTENSIONS ${P3DISPLAY_IGATEEXT})
```

**Generated Files**

For `p3display`, this produces:
- `build/panda/src/display/p3display_igate.cxx` - Wrapper functions for all interrogated classes/methods
- `build/panda/src/display/p3display.in` - Binary database of type information

**Module Combination**

The `add_python_module()` call then generates:
- `build/panda3d.core_module.cxx` - Module initialization code that imports all component databases

**Final Compilation**

All wrapper files are compiled together:
- `p3display_igate.cxx`
- `p3chan_igate.cxx`
- ... (all other components)
- `panda3d.core_module.cxx`

These are linked with `libpanda` to produce `panda3d/core.so` (or `.pyd` on Windows).

Sources:
- [panda/CMakeLists.txt:86-110]()
- [panda/src/display/CMakeLists.txt:107]()

## Extension Files

Extension files provide Python-specific implementations that interrogate cannot generate automatically. These files are added via the `EXTENSIONS` keyword to `target_interrogate()`.

**Common Extension Types**

| Extension | Purpose | Example |
|-----------|---------|---------|
| `*_ext.h` | Python-specific method declarations | [panda/src/display/graphicsWindow_ext.h]() |
| `*_ext.cxx` | Python-specific method implementations | [panda/src/display/graphicsWindow_ext.cxx]() |
| `*_ext.I` | Python-specific inline implementations | [panda/src/ode/odeBody_ext.I]() |

**Example: graphicsWindow_ext**

```cpp
// Declared in graphicsWindow_ext.h
class Extension<GraphicsWindow> {
public:
  PyObject *get_properties() const;
  // ... more Python-specific methods
};
```

These extensions are compiled into the same module and provide additional functionality beyond what interrogate can automatically generate from the C++ headers.

Sources:
- [panda/src/display/CMakeLists.txt:71-84]()
- [cmake/macros/Interrogate.cmake:97-100]()

## Parser Include Directories

Interrogate uses substitute header files instead of the real system headers to avoid platform-specific complications. These are passed with the `-S` flag [cmake/macros/Interrogate.cmake:269-271]():

**Standard Parser Includes**

- `${PROJECT_SOURCE_DIR}/dtool/src/interrogatedb` - Core interrogate runtime types
- `${PROJECT_SOURCE_DIR}/dtool/src/parser-inc` - Substitute standard library headers
- `${PYTHON_INCLUDE_DIRS}` - Python header directory (for Python.h)

The `parser-inc` directory contains simplified versions of standard headers (e.g., `<string>`, `<vector>`) that interrogate can parse more reliably than the actual compiler headers.

Sources:
- [cmake/macros/Interrogate.cmake:269-271]()

## Generated Wrapper Code Structure

The wrapper code generated by interrogate creates Python-callable functions that invoke the underlying C++ code. While the exact structure is complex, the general pattern is:

**Class Wrapper Pattern**

```
Dtool_PyTypedObject Dtool_ClassName = {
  PyTypeObject with tp_name, tp_methods, etc.
  TypeHandle reference
  Upcast/downcast function pointers
};

PyObject* ClassName_method_wrapper(PyObject* self, PyObject* args) {
  // Extract C++ pointer from self
  // Parse arguments from args tuple
  // Call C++ method
  // Wrap and return result
}
```

**Module Initialization**

The module wrapper generated by `interrogate_module` initializes the module and registers all types:

```
PyMODINIT_FUNC PyInit_modulename(void) {
  // Create module
  // Register all types from component databases
  // Register all methods
  // Return module object
}
```

The actual generated code is quite verbose and includes extensive error checking, type conversion, and memory management logic. See [C++/Python Bridge](#4.2) for details on the runtime structures used by this generated code.

Sources:
- [cmake/macros/Interrogate.cmake:254-276]()
- [cmake/macros/Interrogate.cmake:365-376]()

## Interrogate Directives (.N Files)

Some C++ headers have corresponding `.N` files that provide directives to interrogate. These files are not parsed as C++, but instead contain special commands that control how interrogate processes the header [cmake/macros/Interrogate.cmake:171-180]().

Common directives include:
- Renaming functions or parameters for Python
- Marking functions as Python-only or C++-only
- Specifying alternative return policies
- Controlling how arguments are handled

The `.N` files are automatically detected and added as dependencies to the interrogate command, so that changes to them trigger re-interrogation.

Sources:
- [cmake/macros/Interrogate.cmake:171-180]()

## Summary

The Interrogate System is the critical bridge between Python and C++ in Panda3D. It automatically generates bindings at build time and provides the runtime infrastructure for Python and C++ interoperability. This system allows developers to use Python for high-level game logic while maintaining access to the performance of the C++ engine.

---

# Page: C++/Python Bridge

# C++/Python Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- dtool/src/interrogatedb/py_compat.h
- dtool/src/interrogatedb/py_panda.I
- dtool/src/interrogatedb/py_panda.h
- panda/src/egg/eggNode_ext.cxx
- panda/src/putil/typedWritable_ext.cxx

</details>



This document details the low-level bridge between C++ and Python in Panda3D, focusing on the mechanisms for type conversion, memory management, and cross-language communication. The bridge enables seamless interaction between Python scripts and the C++ engine core.

For information about how Python bindings are automatically generated from C++ code, see the [Interrogate System](#4.1).

## Core Architecture

The C++/Python Bridge provides a bidirectional interface between Python code and the Panda3D C++ engine. It enables Python code to instantiate, access and manipulate C++ objects while preserving type safety, memory management, and C++ inheritance relationships.

```mermaid
graph TD
    subgraph "Python Layer"
        PyCode["Python Code"]
        PyObj["Python Objects"]
    end

    subgraph "Bridge Layer"
        PyInst["Dtool_PyInstDef"]
        PyType["Dtool_PyTypedObject"]
        TypeConv["Type Conversion"]
        MemMgmt["Memory Management"]
        ErrorHandle["Error Handling"]
    end

    subgraph "C++ Layer"
        CppCode["C++ Engine"]
        CppObj["C++ Objects"]
        TypeRegistry["TypeRegistry"]
    end

    PyCode --> PyObj
    PyObj <--> PyInst
    PyInst <--> CppObj
    PyInst --> PyType
    PyType <--> TypeRegistry
    PyType --> CppObj
    PyInst --> MemMgmt
    PyInst --> TypeConv
    PyInst --> ErrorHandle
```

Sources:
- [dtool/src/interrogatedb/py_panda.h:39-48]()
- [dtool/src/interrogatedb/py_panda.h:73-87]()

## Instance Container - Dtool_PyInstDef

The `Dtool_PyInstDef` structure is the core container that wraps C++ objects for use in Python. It extends the standard Python object header and maintains critical information about the wrapped C++ object.

```mermaid
graph TD
    PyInst["Dtool_PyInstDef"] --> Head["PyObject_HEAD"]
    PyInst --> MyType["_My_Type: Dtool_PyTypedObject*"]
    PyInst --> PtrObj["_ptr_to_object: void*"]
    PyInst --> Sign["_signature: PY_PANDA_SIGNATURE"]
    PyInst --> MemRules["_memory_rules: bool"]
    PyInst --> IsConst["_is_const: bool"]

    MemRules --> Owner["true: Python owns memory"]
    MemRules --> NonOwner["false: External ownership"]
    
    IsConst --> Const["true: Const C++ object"]
    IsConst --> NonConst["false: Non-const object"]
    
    PtrObj --> CppInstance["C++ object instance"]
    MyType --> TypeInfo["C++ type information"]
```

Key members of this structure:
- `_ptr_to_object`: Pointer to the actual C++ object
- `_My_Type`: Pointer to the type object that defines the C++ class
- `_memory_rules`: Flag determining ownership of the C++ object
- `_is_const`: Flag indicating if the C++ object is const
- `_signature`: Value set to PY_PANDA_SIGNATURE for validation

Sources:
- [dtool/src/interrogatedb/py_panda.h:50-70]()
- [dtool/src/interrogatedb/py_panda.h:169-179]()

## Type Container - Dtool_PyTypedObject

Each C++ class exposed to Python has a corresponding `Dtool_PyTypedObject` that contains type information and function pointers necessary to manage type conversions and inheritance.

```mermaid
graph TD
    TypeObj["Dtool_PyTypedObject"] --> PyType["_PyType: PyTypeObject"]
    TypeObj --> TypeHnd["_type: TypeHandle"]
    TypeObj --> ModInit["_Dtool_ModuleClassInit"]
    TypeObj --> UpFnc["_Dtool_UpcastInterface"]
    TypeObj --> WrapFnc["_Dtool_WrapInterface"]
    TypeObj --> ConstFnc["_Dtool_ConstCoerce"]
    TypeObj --> CoerceFnc["_Dtool_Coerce"]

    PyType --> PythonTypeSystem["Python Type System"]
    TypeHnd --> CppTypeSystem["C++ Type System"]
    UpFnc --> InheritanceSupport["C++ Inheritance"]
    WrapFnc --> ObjectWrapping["C++ to Python Conversion"]
    ConstFnc --> ConstCoercion["Const Object Handling"]
    CoerceFnc --> TypeCoercion["Type Conversion"]
```

Key members of this structure:
- `_PyType`: The standard Python type object
- `_type`: The C++ TypeHandle for runtime type identification
- `_Dtool_UpcastInterface`: Function pointer for upcasting in inheritance hierarchy
- `_Dtool_WrapInterface`: Function pointer for wrapping C++ objects in Python
- `_Dtool_ConstCoerce`/`_Dtool_Coerce`: Function pointers for type coercion

Sources:
- [dtool/src/interrogatedb/py_panda.h:73-87]()
- [dtool/src/interrogatedb/py_panda.h:166-180]()

## Object Creation and Wrapping

When a C++ object needs to be exposed to Python, a wrapping process occurs that creates a Python object to represent the C++ object.

```mermaid
sequenceDiagram
    participant PythonCode
    participant DTool as DTool_CreatePyInstance
    participant PyInst as Dtool_PyInstDef
    participant TypeReg as TypeRegistry
    participant Cpp as C++Object

    PythonCode->>DTool: Request wrapper for C++ object
    DTool->>TypeReg: Get type info for C++ type
    TypeReg-->>DTool: Return Dtool_PyTypedObject
    DTool->>PyInst: Create Python wrapper object
    DTool->>PyInst: Set _ptr_to_object to C++ pointer
    DTool->>PyInst: Set _My_Type to type info
    DTool->>PyInst: Set _memory_rules according to ownership
    DTool->>PyInst: Set _is_const flag
    DTool->>PyInst: Set _signature to PY_PANDA_SIGNATURE
    DTool-->>PythonCode: Return Python wrapper object
    
    PythonCode->>PyInst: Call method on wrapper
    PyInst->>Cpp: Forward call to C++ object
    Cpp-->>PyInst: Return result
    PyInst->>PyInst: Convert result to Python
    PyInst-->>PythonCode: Return Python result
```

The `DTool_CreatePyInstance` family of functions handles the creation of Python wrappers for C++ objects:

Sources:
- [dtool/src/interrogatedb/py_panda.h:281-292]()
- [dtool/src/interrogatedb/py_panda.I:122-156]()
- [dtool/src/interrogatedb/py_panda.I:161-168]()

## Memory Management

One of the most critical aspects of the bridge is memory management across language boundaries. The `_memory_rules` flag in `Dtool_PyInstDef` determines ownership of the C++ object.

```mermaid
graph TD
    Wrapper["Python Wrapper"] --> PyRefCount["Python Reference Count"]
    Wrapper --> InstDef["Dtool_PyInstDef"]
    InstDef --> MemRules["_memory_rules"]
    InstDef --> ObjPtr["_ptr_to_object"]
    
    PyRefCount -- "RefCount = 0" --> Delete["Python Object Deleted"]
    Delete --> CheckRules["Check _memory_rules"]
    
    CheckRules -- "true" --> DeleteCpp["Delete C++ Object"]
    CheckRules -- "false" --> KeepCpp["C++ Object Preserved"]
    
    subgraph "Define_Dtool_FreeInstance Variants"
        Free1["Define_Dtool_FreeInstance"]
        Free2["Define_Dtool_FreeInstanceRef"]
        Free3["Define_Dtool_FreeInstance_Private"]
    end
    
    Free1 --> DeletePattern["delete (TYPE*)ptr"]
    Free2 --> UnrefPattern["unref_delete((TYPE*)ptr)"]
```

Memory management implementations:
- `Define_Dtool_FreeInstance`: Deletes C++ object with `delete`
- `Define_Dtool_FreeInstanceRef`: Deletes reference-counted objects with `unref_delete`
- `Define_Dtool_FreeInstance_Private`: Debug version with leak detection

Sources:
- [dtool/src/interrogatedb/py_panda.h:112-158]()
- [dtool/src/interrogatedb/py_panda.h:65-66]()

## Type Conversions

The bridge implements comprehensive type conversion between C++ and Python types:

| C++ Type | Python Type | Conversion Function |
|----------|-------------|---------------------|
| `int` | `int` | `Dtool_WrapValue(int)` |
| `unsigned int` | `int` | `Dtool_WrapValue(unsigned int)` |
| `double` | `float` | `Dtool_WrapValue(double)` |
| `bool` | `bool` | `Dtool_WrapValue(bool)` |
| `std::string` | `str` | `Dtool_WrapValue(const std::string &)` |
| `const char*` | `str` | `Dtool_WrapValue(const char *)` |
| `vector_uchar` | `bytes` | `Dtool_WrapValue(const vector_uchar &)` |
| C++ classes | Python objects | `DTool_CreatePyInstance<T>` |

These conversion functions allow Python code to seamlessly interact with C++ functions, automatically converting arguments and return values.

Sources:
- [dtool/src/interrogatedb/py_panda.h:396-414]()
- [dtool/src/interrogatedb/py_panda.I:190-351]()

## Type Checking and Extraction

The bridge provides mechanisms to verify object types and extract C++ pointers from Python objects:

```mermaid
graph TD
    Check["DtoolInstance_Check(obj)"] -- "true" --> Extract["Extract C++ pointer"]
    Check -- "false" --> Invalid["Invalid object type"]
    
    Extract --> GetPointer["DtoolInstance_GetPointer<T>"]
    GetPointer --> CheckType["Check object's _My_Type"]
    CheckType -- "Compatible" --> Upcast["DtoolInstance_UPCAST"]
    CheckType -- "Exact match" --> DirectAccess["Direct pointer access"]
    CheckType -- "Incompatible" --> TypeError["Return nullptr"]
    
    Upcast --> ValidPtr["Valid C++ pointer"]
    DirectAccess --> ValidPtr
```

Key functions:
- `DtoolInstance_Check`: Validates if an object is a Panda3D wrapper
- `DtoolInstance_GetPointer<T>`: Extracts a typed C++ pointer from a Python object
- `DtoolInstance_UPCAST`: Handles upcasting for inheritance hierarchies

Sources:
- [dtool/src/interrogatedb/py_panda.h:170-179]()
- [dtool/src/interrogatedb/py_panda.I:19-60]()

## Error Handling

The bridge provides specialized error handling to propagate exceptions between C++ and Python:

```mermaid
graph TD
    CppError["C++ Error"] --> RaisePyErr["Raise Python Exception"]
    
    RaisePyErr --> TypeErr["Dtool_Raise_TypeError"]
    RaisePyErr --> AttrErr["Dtool_Raise_AttributeError"]
    RaisePyErr --> ArgErr["Dtool_Raise_ArgTypeError"]
    RaisePyErr --> BadArgErr["Dtool_Raise_BadArgumentsError"]
    
    ReturnPath["Function Return Path"] --> CheckErr["Dtool_CheckErrorOccurred()"]
    CheckErr -- "Error detected" --> ReturnNull["Return nullptr"]
    CheckErr -- "No error" --> ReturnValue["Return normal value"]
```

Error handling functions:
- `Dtool_Raise_TypeError`: Raises a Python TypeError with a message
- `Dtool_Raise_AttributeError`: Raises a Python AttributeError for missing attributes
- `Dtool_Raise_ArgTypeError`: Raises a TypeError for incorrect argument types
- `Dtool_CheckErrorOccurred`: Checks if a Python error has occurred

Sources:
- [dtool/src/interrogatedb/py_panda.h:225-251]()
- [dtool/src/interrogatedb/py_panda.h:256-266]()

## Python-Subclassable C++ Classes

The bridge supports Python classes inheriting from C++ classes through a proxy mechanism:

```mermaid
graph TD
    PythonSubclass["Python Subclass"] --> Override["Override C++ Methods"]
    
    Override --> ProxyMechanism["C++ Proxy Mechanism"]
    ProxyMechanism --> TypedWritableProxy["TypedWritableProxy"]
    TypedWritableProxy --> DtoolProxy["DtoolProxy"]
    
    DtoolProxy --> Self["_self: PyObject*"]
    DtoolProxy --> TypeHandle["_type: TypeHandle"]
    
    MethodCall["C++ Method Call"] --> CheckRecursion["Check for Recursion"]
    CheckRecursion --> AcquireGIL["Acquire Python GIL"]
    AcquireGIL --> CallPyMethod["Call Python Method"]
    CallPyMethod --> ReleaseGIL["Release Python GIL"]
```

The `TypedWritableProxy` example demonstrates this by:
1. Maintaining a reference to the Python object (`_self`)
2. Overriding virtual methods to redirect calls to Python
3. Managing the Python GIL when calling Python code
4. Preventing infinite recursion for parent class calls

Sources:
- [panda/src/putil/typedWritable_ext.cxx:34-126]()
- [dtool/src/interrogatedb/py_panda.h:196-204]()

## Python Version Compatibility

The bridge includes a compatibility layer that ensures consistent behavior across different Python versions:

```mermaid
graph LR
    PandaCode["Panda3D C++ Code"] --> CompLayer["Compatibility Layer"]
    CompLayer --> PyVersions["Python Version Check"]
    
    PyVersions --> Py2["Python 2.x Support"]
    PyVersions --> Py3["Python 3.x Support"]
    
    CompLayer --> Polyfills["Function Polyfills"]
    CompLayer --> MacroRemap["API Macro Remapping"]
    CompLayer --> TypeCompat["Type Compatibility"]
    
    Polyfills --> PyAPI["Python C API"]
    MacroRemap --> PyAPI
    TypeCompat --> PyAPI
```

The compatibility layer provides:
1. Polyfills for functions introduced in newer Python versions
2. Macros that adapt to API changes between versions
3. Type compatibility definitions
4. Consistent behavior for reference counting and memory management

Sources:
- [dtool/src/interrogatedb/py_compat.h:14-19]()
- [dtool/src/interrogatedb/py_compat.h:42-114]()
- [dtool/src/interrogatedb/py_compat.h:178-305]()

## Practical Application

The C++/Python bridge is used throughout Panda3D for critical functionality:

```mermaid
graph TD
    subgraph "Usage Examples"
        LoaderFile["Python Loader File Types"]
        EggNodes["EggNode Serialization"]
        TypeHandlePick["TypeHandle Pickling"]
        DistributedObj["Distributed Objects"]
    end
    
    Bridge["C++/Python Bridge"] --> LoaderFile
    Bridge --> EggNodes
    Bridge --> TypeHandlePick
    Bridge --> DistributedObj
    
    LoaderFile --> PyPlugin["Python Plugin System"]
    EggNodes --> Pickle["Python Pickle Support"]
    TypeHandlePick --> Pickle
    DistributedObj --> DCClass["Distributed Class System"]
```

Examples of bridge usage include:
- The PythonLoaderFileType for loading models through Python plugins
- EggNode pickling support for Python serialization
- TypeHandle pickling for serializing type information
- DCClass for distributed networking objects

Sources:
- [panda/src/pgraph/pythonLoaderFileType.cxx:284-354]()
- [panda/src/egg/eggNode_ext.cxx:22-55]()
- [dtool/src/dtoolbase/typeHandle_ext.cxx:23-109]()
- [direct/src/dcparser/dcClass_ext.cxx:29-653]()

## Conclusion

The C++/Python Bridge is a sophisticated system that forms the foundation of Panda3D's Python integration. It handles the complex task of bridging two fundamentally different languages, enabling seamless interaction while maintaining type safety, memory integrity, and performance.

Understanding the bridge's architecture is valuable for:
- Developing C++ extensions for Python in Panda3D
- Tracking down memory leaks and reference counting issues
- Debugging type conversion problems
- Creating Python subclasses of C++ classes

---

# Page: VFS and Python Imports

# VFS and Python

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/showbase/VFSImporter.py
- direct/src/stdpy/file.py
- direct/src/stdpy/glob.py
- tests/showbase/test_VFSImporter.py

</details>



This document explains how Panda3D's Virtual File System (VFS) integrates with Python, enabling Python code to transparently interact with the engine's virtual file system. The VFS allows reading files from various sources (including mounted multifiles, zip archives, and remote locations) through a unified interface, while the Python integration makes these capabilities accessible through familiar Python file APIs.

For information on the Virtual File System itself, see the Graphics System documentation. This page focuses specifically on the Python integration with VFS.

## Architecture Overview

Panda3D's VFS Python integration consists of three main components:

1. **Python reimplementations** of standard file-related modules (`direct.stdpy.file` and `direct.stdpy.glob`)
2. **VFSImporter** for importing Python modules directly from the VFS
3. **ExecutionEnvironment** support for environment variable expansion in paths

```mermaid
graph TD
    subgraph "Python Environment"
        PyCode["Python Code"]
        StdLib["Python Standard Library"]
    end
    
    subgraph "Panda3D VFS Integration"
        StdPy["direct.stdpy
        file/glob modules"]
        VFSImporter["VFSImporter"]
    end
    
    subgraph "Panda3D VFS Core"
        VFS["VirtualFileSystem"]
        Filename["Filename Class"]
        ExecEnv["ExecutionEnvironment"]
    end
    
    PyCode --> StdPy
    PyCode -.-> StdLib
    StdPy --> VFS
    VFSImporter --> VFS
    VFS --> Filename
    Filename --> ExecEnv
    
    PyCode -. "import xyz" .-> VFSImporter
    VFSImporter -. "registers on" .-> MetaPath["sys.meta_path"]
```

Sources: [direct/src/stdpy/file.py:1-20](), [direct/src/showbase/VFSImporter.py:1-14](), [dtool/src/dtoolutil/executionEnvironment.cxx:89-101]()

## Python Standard Library Reimplementations

Panda3D provides Python-compatible reimplementations of common file-related modules that internally use the VFS, allowing Python code to seamlessly work with Panda3D's virtual file system.

### direct.stdpy.file

This module reimplements Python's file I/O mechanisms using Panda's VFS, supporting:

- File opening and reading/writing (`open()`)
- Directory listing (`listdir()`)
- Directory walking (`walk()`)
- File/directory existence checking (`exists()`, `isfile()`, `isdir()`)
- File metadata access (`getmtime()`, `getsize()`)

```mermaid
graph TD
    subgraph "Python std API"
        PyOpen["open()"]
        PyListdir["listdir()"]
        PyWalk["walk()"]
        PyExists["exists()"]
        PyExecFile["execfile()"]
    end
    
    subgraph "direct.stdpy.file"
        StdPyOpen["file.open()"]
        StdPyListdir["file.listdir()"]
        StdPyWalk["file.walk()"]
        StdPyExists["file.exists()"]
        StdPyExecFile["file.execfile()"]
        
        StdPyOpen --> StreamIOWrapper["StreamIOWrapper"]
    end
    
    subgraph "Panda3D VFS"
        VFS["VirtualFileSystem"]
        VFile["VirtualFile"]
    end
    
    StdPyOpen --> VFS
    StreamIOWrapper --> VFile
    StdPyListdir --> VFS
    StdPyWalk --> VFS
    StdPyExists --> VFS
    StdPyExecFile --> VFS
    
    VFS --> VFile
```

Sources: [direct/src/stdpy/file.py:21-145](), [direct/src/stdpy/file.py:148-283]()

### direct.stdpy.glob

This module reimplements Python's glob module using Panda's VFS, allowing pattern matching on filenames:

- `glob()`: Returns files matching a pattern
- `iglob()`: Iterator version returning files matching a pattern
- Supporting functions like `has_magic()` and `escape()`

Sources: [direct/src/stdpy/glob.py:1-99]()

## Python Module Importing System (VFSImporter)

The VFSImporter enables importing Python modules and packages directly from Panda3D's virtual file system. This allows Python code to be stored in multifiles or other virtual locations and still be importable through normal Python import statements.

### Import Process

```mermaid
sequenceDiagram
    participant Python as "Python Interpreter"
    participant MetaPath as "sys.meta_path"
    participant VFSImporter
    participant VFSLoader
    participant VFS as "VirtualFileSystem"
    
    Python->>MetaPath: find_module("package.module")
    MetaPath->>VFSImporter: find_module("package.module")
    VFSImporter->>VFS: getFile("package/module.py")
    
    alt Module exists
        VFS-->>VFSImporter: VirtualFile object
        VFSImporter->>VFSLoader: create loader for file
        VFSImporter-->>MetaPath: return loader
        MetaPath-->>Python: return loader
        Python->>VFSLoader: load_module()
        VFSLoader->>VFS: read module code
        VFS-->>VFSLoader: module content
        VFSLoader->>Python: compile and execute module
    else Module doesn't exist
        VFS-->>VFSImporter: None
        VFSImporter-->>MetaPath: None (try next importer)
    end
```

Sources: [direct/src/showbase/VFSImporter.py:41-105](), [direct/src/showbase/VFSImporter.py:108-167]()

### Key Features

1. **Registration** - The VFSImporter is registered on `sys.meta_path`, making it part of Python's import process
2. **File Type Support** - Handles `.py`, `.pyc`, `.pyo`, and C extension modules
3. **Package Support** - Recognizes directories with `__init__.py` as packages
4. **Shared Packages** - Special handling for packages that span multiple directories

```python
# Register VFSImporter to enable importing from VFS
from direct.showbase import VFSImporter
VFSImporter.register()
```

Sources: [direct/src/showbase/VFSImporter.py:476-492]()

### Shared Packages

Shared packages are a special feature that allows packages to span multiple directories across the file system. This is useful for modular code organization where different components can contribute to the same package namespace.

```mermaid
graph TD
    subgraph "Python Import System"
        Import["import direct.showbase.something"]
        MetaPath["sys.meta_path"]
    end
    
    subgraph "VFSImporter System"
        VFSSharedImporter["VFSSharedImporter"]
        VFSSharedLoader["VFSSharedLoader"]
        SharedPackages["sharedPackages dict"]
    end
    
    subgraph "File System Locations"
        Loc1["Location 1: direct/showbase"]
        Loc2["Location 2: direct/showbase"]
        Loc3["Location 3: direct/showbase"]
    end
    
    Import --> MetaPath
    MetaPath --> VFSSharedImporter
    VFSSharedImporter --> SharedPackages
    SharedPackages --> VFSSharedLoader
    VFSSharedLoader --> Loc1
    VFSSharedLoader --> Loc2
    VFSSharedLoader --> Loc3
    
    VFSSharedLoader --> MergedModule["Merged Module
    with combined __path__"]
```

Sources: [direct/src/showbase/VFSImporter.py:328-470](), [direct/src/showbase/VFSImporter.py:29-31]()

## Python File Operation Details

### Opening Files

The `direct.stdpy.file.open()` function mimics Python's built-in `open()`, but uses Panda3D's VFS:

```python
from direct.stdpy.file import open

# Open a file from anywhere in the VFS (including mounted multifiles)
with open('/path/to/file.txt', 'r') as f:
    content = f.read()
```

The implementation handles:

1. Opening files for reading, writing, or appending
2. Text mode with encoding support
3. Binary mode
4. Error handling for missing files
5. Streaming to/from Panda3D's internal stream classes

Sources: [direct/src/stdpy/file.py:21-145]()

### StreamIOWrapper

The `StreamIOWrapper` class bridges between Panda3D's C++ stream objects and Python's file-like objects:

```mermaid
graph TD
    subgraph "Python I/O Classes"
        PyTextIO["io.TextIOWrapper"]
        PyIOBase["io.IOBase"]
    end
    
    subgraph "Panda3D stream bridge"
        StreamIOWrapper --> PyIOBase
        StreamIOWrapper -- "wrapped by" --> PyTextIO
    end
    
    subgraph "Panda3D C++ Streams"
        Istream["Istream (C++)"]
        Ostream["Ostream (C++)"]
        StreamReader["StreamReader (C++)"]
        StreamWriter["StreamWriter (C++)"]
    end
    
    StreamIOWrapper -- "wraps" --> Istream
    StreamIOWrapper -- "wraps" --> Ostream
    StreamIOWrapper -- "uses" --> StreamReader
    StreamIOWrapper -- "uses" --> StreamWriter
```

Sources: [direct/src/stdpy/file.py:148-283]()

### File System Operations

The module provides various file system operations reimplemented to work with the VFS:

- `listdir()`: Lists directory contents
- `walk()`: Traverses directory trees 
- `isfile()`, `isdir()`, `exists()`: Checks file types and existence
- `getmtime()`, `getsize()`: Gets file metadata

Sources: [direct/src/stdpy/file.py:285-363]()

## Environment Variable Integration

The VFS and Python integration works with Panda3D's `ExecutionEnvironment` to expand environment variables in filenames:

```python
# Environment variable expansion in paths
from direct.stdpy.file import open

# If $MODELS_DIR is set to "/path/to/models"
with open("$MODELS_DIR/character.egg", "r") as f:
    # Will open "/path/to/models/character.egg"
    content = f.read()
```

The environment handling includes:

1. Standard environment variables from the OS
2. Special Panda3D environment variables like `MAIN_DIR`
3. Platform-specific environment variables for standard directories

Sources: [dtool/src/dtoolutil/executionEnvironment.cxx:162-209](), [dtool/src/dtoolutil/executionEnvironment.cxx:290-342]()

## Using VFS and Python Together

### Typical Use Cases

1. **Reading configuration files** from mounted multifiles
2. **Loading Python scripts** from multifiles or archives
3. **Accessing game assets** through Python
4. **Managing modular Python packages** using shared packages

### Common Patterns

```python
# Import the VFS Python modules
from direct.stdpy import file
from direct.stdpy import glob
from direct.showbase import VFSImporter

# Register the VFS importer
VFSImporter.register()

# Mount a multifile
vfs = VirtualFileSystem.getGlobalPtr()
vfs.mount("resources.mf", "/resources", VirtualFileSystem.MFReadOnly)

# Now you can access files within the multifile
with file.open("/resources/config.json", "r") as f:
    config_data = f.read()

# List all Python modules in a directory
python_files = glob.glob("/resources/scripts/*.py")

# And you can import Python modules from the multifile
import resources.scripts.game_logic
```

### Shared Package Example

```python
# Add a package to the shared packages list
from direct.showbase import VFSImporter

# Mark 'game' as a shared package
VFSImporter.sharedPackages['game'] = True
VFSImporter.reloadSharedPackages()

# Now Python modules in the 'game' package can be found
# across multiple directories in the VFS
```

Sources: [direct/src/showbase/VFSImporter.py:30-31](), [direct/src/showbase/VFSImporter.py:519-537]()

## Technical Implementation Details

### File Handling in the Filename Class

The `Filename` class bridges between OS-specific and Panda3D internal path formats:

- Converts between OS-specific paths and Panda's internal format
- Manages binary vs text file modes
- Expands environment variables
- Resolves relative paths

Sources: [dtool/src/dtoolutil/filename.cxx:306-323](), [dtool/src/dtoolutil/filename.cxx:339-411]()

### Custom Python File Operations

For platforms or situations where standard Python file operations aren't sufficient, Panda3D provides custom implementations:

- `pandaFileStream` classes for platform-specific file I/O
- Thread-safe file operations using Panda3D's threading model
- Support for Panda3D's binary/text file modes

Sources: [dtool/src/dtoolutil/pandaFileStreamBuf.cxx:44-962](), [dtool/src/dtoolutil/pandaFileStream.h:29-120]()

## Conclusion

Panda3D's VFS Python integration provides a seamless way for Python code to interact with the engine's virtual file system. By reimplementing standard Python file operations and providing a custom import mechanism, it allows Python code to:

1. Access files in multifiles, archives, and other VFS-mounted sources
2. Import Python modules from anywhere in the VFS
3. Create modular, distributable code using shared packages

This integration is a key part of Panda3D's design, enabling developers to organize their game assets and code in flexible ways while maintaining standard Python coding patterns.

---

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/actor/Actor.py
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/showbase/test_PythonUtil.py

</details>



The Application Framework in Panda3D provides the foundation for building interactive 3D applications and games. It consists of a set of interconnected systems that handle window management, scene graph creation, input handling, task scheduling, event messaging, resource loading, and more. The framework abstracts many lower-level operations, allowing developers to focus on application-specific logic rather than the intricacies of 3D rendering.

For information about the build system, see [Build System](#2). For information about the graphics system, see [Graphics System](#3).

## Overview of the Application Framework

The core of the Application Framework is the `ShowBase` class, which serves as the main entry point for Panda3D applications. When instantiated, it sets up the necessary infrastructure for running an interactive 3D application, including:

```mermaid
graph TD
    SB["ShowBase"] --> TM["TaskManager"]
    SB --> MSG["Messenger"]
    SB --> LDR["Loader"]
    SB --> SGR["Scene Graph"]
    SB --> WIN["Window Management"]
    SB --> CLK["Clock"]
    SB --> CFG["Configuration"]
    SB --> TRS["Transitions"]
    
    TM --> TSK["Tasks"]
    MSG --> EVT["Event System"]
    LDR --> RES["Resource Loading"]
    SGR --> CAM["Camera System"]
    WIN --> INP["Input Handling"]
    
    INP --> MSG
    
    class SB,TM,MSG,LDR,SGR,WIN,CLK,CFG,TRS,TSK,EVT,RES,CAM,INP nodes
```

The diagram above shows the main components of the Application Framework and their relationships. Each component provides specific functionality that contributes to the overall framework.

Sources: [direct/src/showbase/ShowBase.py:1-33](). [direct/src/showbase/ShowBase.py:165-197]().

## ShowBase Class

`ShowBase` is the core class of the Application Framework, responsible for initializing and managing the major components of a Panda3D application. It creates a window, sets up the scene graph, initializes input handling, and manages the task, event, and resource systems.

A typical Panda3D application begins by creating a `ShowBase` instance:

```python
from direct.showbase.ShowBase import ShowBase

base = ShowBase()
# Add your application logic here
base.run()
```

When initialized, `ShowBase` performs these key functions:

1. Creates a window for rendering (unless configured otherwise)
2. Sets up the 3D and 2D scene graphs
3. Creates and configures the camera
4. Initializes the task manager, messenger, and loader
5. Sets up input devices and event handling
6. Makes global references available through the `builtins` module

The instance of `ShowBase` is normally accessible through the global variable `base`, which is added to the built-in Python namespace. This makes it accessible from anywhere in your application.

Sources: [direct/src/showbase/ShowBase.py:168-197](). [direct/src/showbase/ShowBase.py:524-551]().

### Scene Graph Setup

`ShowBase` initializes several key scene graph nodes:

- `render`: The root of the 3D scene graph
- `render2d`: The root of the 2D scene graph
- `aspect2d`: A 2D scene graph that maintains aspect ratio
- `pixel2d`: A 2D scene graph with pixel coordinates
- `camera`: The NodePath to the camera for manipulating the viewpoint
- `cam`: The actual Camera node

These nodes provide the structure for organizing 3D and 2D content in your application.

Sources: [direct/src/showbase/ShowBase.py:371-376](). [direct/src/showbase/ShowBase.py:525-556]().

## Task System

The Task System is a critical component that allows scheduling functions to be called regularly or after a delay. It's managed by the `TaskManager` class, which is accessible via `base.taskMgr` or the global `taskMgr`.

```mermaid
graph TD
    TM["TaskManager"] --> TC["Task Chains"]
    TM --> TS["Task Scheduling"]
    
    TC --> MC["Main Chain"]
    TC --> CC["Custom Chains"]
    
    TS --> AD["add()"]
    TS --> DML["doMethodLater()"]
    TS --> RM["remove()"]
    
    AD --> TQ["Task Queue"]
    DML --> TQ
    RM --> TQ
    
    TQ --> P1["High Priority Tasks"]
    TQ --> P2["Normal Priority Tasks"]
    TQ --> P3["Low Priority Tasks"]
    
    TQ --> EXE["Task Execution"]
    
    EXE --> ST["Status: task.cont<br/>task.done<br/>task.again"]
    
    class TM,TC,TS,MC,CC,AD,DML,RM,TQ,P1,P2,P3,EXE,ST nodes
```

The task system provides these core functions:

1. **Regular task execution**: Tasks that run every frame
2. **Delayed execution**: Tasks that run after a specified delay
3. **Task prioritization**: Tasks can have priorities that affect execution order
4. **Task chains**: Groups of tasks that can be executed in parallel

Common task operations:

```python
# Add a task to run every frame
taskMgr.add(myFunction, 'taskName')

# Add a task to run after a delay
taskMgr.doMethodLater(2.0, myFunction, 'delayedTask')

# Remove a task
taskMgr.remove('taskName')

# Task function with continuation
def myFunction(task):
    # Do something
    return task.cont  # Continue running next frame
```

Tasks return status codes to indicate whether they should continue running:
- `task.cont`: Continue running the task
- `task.done`: Remove the task
- `task.again`: Restart the task from the beginning

You can also use coroutines as tasks, which provide a more linear programming model:

```python
async def myCoroutineTask():
    # Do initial work
    yield None  # Allow other tasks to run
    # Do more work
    yield task.done
```

Sources: [direct/src/task/Task.py:1-57](). [direct/src/task/Task.py:146-196](). [direct/src/task/Task.py:348-394]().

## Event System

The Event System enables communication between different parts of an application through events. It's implemented by the `Messenger` class, accessible via `base.messenger` or the global `messenger`.

```mermaid
graph TD
    MSG["Messenger"] --> PUB["Publishing<br/>(Sending Events)"]
    MSG --> SUB["Subscribing<br/>(Receiving Events)"]
    
    PUB --> SE["send()"]
    SE --> EVT["Event Queue"]
    
    SUB --> AC["accept()"]
    SUB --> AO["acceptOnce()"]
    SUB --> IG["ignore()"]
    SUB --> IA["ignoreAll()"]
    
    EVT --> DISP["Event Dispatch"]
    DISP --> HND["Event Handlers"]
    
    DO["DirectObject"] --> AC
    DO --> AO
    DO --> IG
    DO --> IA
    
    class MSG,PUB,SUB,SE,EVT,AC,AO,IG,IA,DISP,HND,DO nodes
```

The Event System allows:

1. **Event sending**: Trigger events with optional parameters
2. **Event handling**: Register handlers to respond to events
3. **One-time events**: Register handlers that are called only once
4. **Event parameters**: Pass data with events

Key operations:

```python
# Send an event
messenger.send('eventName')

# Send an event with parameters
messenger.send('eventName', [param1, param2])

# Register an event handler
messenger.accept('eventName', handlerFunction)

# Register a one-time event handler
messenger.acceptOnce('eventName', handlerFunction)

# Remove an event handler
messenger.ignore('eventName')

# Remove all event handlers
messenger.ignoreAll()
```

Most Panda3D classes that need to respond to events inherit from `DirectObject`, which provides convenience methods for event handling:

```python
from direct.showbase.DirectObject import DirectObject

class MyClass(DirectObject):
    def __init__(self):
        self.accept('eventName', self.handleEvent)
    
    def handleEvent(self):
        # Handle the event
        pass
        
    def cleanup(self):
        self.ignoreAll()  # Clean up event handlers
```

Sources: [direct/src/showbase/Messenger.py:1-42](). [direct/src/showbase/DirectObject.py:1-16](). [direct/src/showbase/DirectObject.py:31-52]().

## Resource Loading

The Resource Loading system provides a unified interface for loading various types of assets, such as models, textures, sounds, and fonts. It's implemented by the `Loader` class, accessible via `base.loader` or the global `loader`.

```mermaid
graph TD
    LDR["Loader"] --> MDL["Models"]
    LDR --> TEX["Textures"]
    LDR --> SFX["Sounds"]
    LDR --> FNT["Fonts"]
    LDR --> SHD["Shaders"]
    
    MDL --> SYNC["Synchronous Loading"]
    MDL --> ASYNC["Asynchronous Loading"]
    
    SYNC --> CACHE["Resource Cache"]
    ASYNC --> CACHE
    
    CACHE --> POOL["ModelPool<br/>TexturePool<br/>SoundPool<br/>etc."]
    
    class LDR,MDL,TEX,SFX,FNT,SHD,SYNC,ASYNC,CACHE,POOL nodes
```

The Loader system offers:

1. **Unified loading interface**: Common interface for all resource types
2. **Synchronous and asynchronous loading**: Load resources immediately or in the background
3. **Resource caching**: Avoid loading the same resource multiple times
4. **Error handling**: Options for handling missing or invalid resources

Key operations:

```python
# Load a model
model = loader.loadModel('models/myModel.egg')

# Load a texture
texture = loader.loadTexture('textures/myTexture.png')

# Load a sound
sound = loader.loadSfx('sounds/mySound.wav')

# Load a font
font = loader.loadFont('fonts/myFont.ttf')

# Load a model asynchronously
def modelLoaded(model):
    # Do something with the loaded model
    model.reparentTo(render)

loader.loadModel('models/myModel.egg', callback=modelLoaded)

# Load a model asynchronously with await
async def loadMyModel():
    model = await loader.loadModel('models/myModel.egg')
    return model
```

Sources: [direct/src/showbase/Loader.py:1-37](). [direct/src/showbase/Loader.py:142-335](). [direct/src/showbase/Loader.py:184-335]().

## Transitions

The Transitions system provides visual effects for transitioning between scenes, such as fades, iris effects, and letterbox effects. It's implemented by the `Transitions` class.

```python
# Create a Transitions instance
from direct.showbase.Transitions import Transitions
transitions = Transitions(loader)

# Fade to black
transitions.fadeOut(0.5)  # 0.5 seconds

# Fade from black
transitions.fadeIn(0.5)

# Iris out
transitions.irisOut(0.5)

# Iris in
transitions.irisIn(0.5)
```

Sources: [direct/src/showbase/Transitions.py:1-37](). [direct/src/showbase/Transitions.py:139-204]().

## Job Manager

The Job Manager handles CPU-intensive tasks that are not time-critical. It ensures that these tasks don't interfere with the main rendering loop by running them in a controlled manner with a fixed time slice per frame.

```python
from direct.showbase.Job import Job
from direct.showbase.JobManagerGlobal import jobMgr

class MyJob(Job):
    def __init__(self):
        Job.__init__(self, 'myJob')
    
    def run(self):
        # Perform CPU-intensive work
        for i in range(1000):
            # Do something
            if i % 10 == 0:
                yield None  # Allow other jobs to run
        
        yield Job.Done

# Add the job to the job manager
job = MyJob()
jobMgr.add(job)
```

Sources: [direct/src/showbase/JobManager.py:1-22](). [direct/src/showbase/Job.py:1-13]().

## Built-in Python Integration

The Application Framework integrates deeply with Python, making many of its components available through built-in variables. This makes it easy to access these components from anywhere in your code.

```mermaid
graph TD
    SB["ShowBase instantiation"] --> BU["Python builtins"]
    
    BU --> B["base<br/>(ShowBase instance)"]
    BU --> R["render<br/>(3D scene root)"]
    BU --> R2["render2d<br/>(2D scene root)"]
    BU --> A2["aspect2d<br/>(aspect-corrected 2D)"]
    BU --> C["camera<br/>(main camera)"]
    BU --> TM["taskMgr<br/>(TaskManager)"]
    BU --> M["messenger<br/>(Messenger)"]
    BU --> L["loader<br/>(Loader)"]
    BU --> GC["globalClock<br/>(ClockObject)"]
    
    class SB,BU,B,R,R2,A2,C,TM,M,L,GC nodes
```

When a `ShowBase` instance is created, it adds many of its components to the built-in Python scope, making them accessible from any module without explicit imports:

```python
# These are available in any module after ShowBase is initialized
base.run()  # ShowBase instance
render.ls()  # 3D scene root
taskMgr.add(myTask, 'myTask')  # Task manager
messenger.send('myEvent')  # Messenger
model = loader.loadModel('myModel')  # Loader
```

These built-in variables are actually added to the Python `builtins` module, which is automatically included in every module's global namespace.

Sources: [direct/src/showbase/ShowBase.py:524-551](). [direct/src/showbase/ShowBaseGlobal.py:15-51]().

## Debugging and Memory Management

The Application Framework includes utilities for debugging and memory management, such as garbage collection monitoring and leak detection.

```python
# Create a garbage report
from direct.showbase.GarbageReport import GarbageReport
report = GarbageReport('myReport')

# Check for container leaks
from direct.showbase.ContainerLeakDetector import ContainerLeakDetector
detector = ContainerLeakDetector('myDetector')
```

Sources: [direct/src/showbase/GarbageReport.py:1-43](). [direct/src/showbase/ContainerLeakDetector.py:1-16]().

## Configuration System

The Application Framework integrates with Panda3D's configuration system, which allows you to configure various aspects of the engine through configuration variables. These can be set in Config.prc files or programmatically.

```python
from panda3d.core import ConfigVariableBool, ConfigVariableString

# Check a configuration variable
fullscreen = ConfigVariableBool('fullscreen', False).getValue()

# Set a configuration variable
ConfigVariableString('window-title', 'My Panda3D Application')
```

The configuration system is centralized through the ConfigPageManager and ConfigVariableManager, which are accessible through the global `cpMgr` and `cvMgr` variables.

Sources: [dtool/src/prc/configPageManager.cxx:1-14](). [direct/src/showbase/ShowBaseGlobal.py:42-46]().

## Application Framework Integration

The components of the Application Framework are designed to work together seamlessly. Here's a typical flow in a Panda3D application:

1. **Initialization**: `ShowBase` initializes the framework components
2. **Main Loop**: The task manager runs tasks in a continuous loop
3. **Event Handling**: The messenger dispatches events to registered handlers
4. **Resource Loading**: The loader loads models, textures, and other resources
5. **Rendering**: The scene graph is traversed and rendered each frame

This integration allows developers to focus on application-specific logic rather than the mechanics of 3D rendering and application management.

Sources: [direct/src/showbase/ShowBase.py:625-626]().

---

# Page: ShowBase

# ShowBase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/actor/Actor.py
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/showbase/test_PythonUtil.py

</details>



ShowBase is the primary application framework in Panda3D, responsible for opening a graphical display, setting up input devices, creating and managing the scene graph, and providing the foundation for game development. It serves as the central hub that connects various subsystems of the engine, making them accessible through a unified interface.

For task scheduling and event handling specifics, see [Task and Event System](#5.2). For information about the scene graph structure, see [Scene Graph](#5.3).

## Architecture Overview

ShowBase integrates multiple components into a cohesive application framework:

```mermaid
graph TD
    ShowBase["ShowBase"] --> TaskMgr["TaskManager"]
    ShowBase --> EventMgr["EventManager"]
    ShowBase --> Messenger["Messenger"]
    ShowBase --> GraphicsEngine["GraphicsEngine"]
    ShowBase --> SceneGraph["Scene Graph"]
    ShowBase --> Loader["Loader"]
    ShowBase --> Transitions["Transitions"]
    ShowBase --> AudioManagers["Audio Managers"]
    ShowBase --> InputDevices["Input Devices"]
    
    SceneGraph --> Render["render (3D)"]
    SceneGraph --> Render2d["render2d (2D)"]
    SceneGraph --> Aspect2d["aspect2d"]
    SceneGraph --> Camera["camera"]
    
    InputDevices --> Mouse["MouseWatcher"]
    InputDevices --> Keyboard["ButtonThrowers"]
    InputDevices --> Devices["DeviceManager"]
    
    TaskMgr --> IGLoop["igLoop Task"]
    TaskMgr --> collisionLoop["collisionLoop Task"]
    
    Loader --> ModelLoader["loadModel()"]
    Loader --> TextureLoader["loadTexture()"]
    Loader --> SoundLoader["loadSfx()"]
```

Sources: [direct/src/showbase/ShowBase.py:169-626](), [direct/src/showbase/ShowBase.py:636-966]()

## Initialization Process

When instantiating ShowBase, it performs these key initialization steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant SB as ShowBase
    participant WM as Window Manager
    participant SG as Scene Graph
    participant TM as TaskManager
    
    App->>SB: ShowBase()
    SB->>SB: Initialize variables
    SB->>WM: openDefaultWindow()
    SB->>SG: setupRender()
    SB->>SG: setupRender2d()
    SB->>SG: setupDataGraph()
    SB->>SB: createBaseAudioManagers()
    SB->>SB: setupWindowControls()
    SB->>SB: setupTransitions()
    SB->>TM: finalInit()
    SB->>SB: restart()
```

During initialization, ShowBase:
1. Creates the graphics pipe and window for rendering
2. Sets up the 3D and 2D scene graphs
3. Creates and positions the camera
4. Initializes managers for tasks, events, and resources
5. Sets up input devices and control mechanisms
6. Starts the main application loop (igLoop)

Sources: [direct/src/showbase/ShowBase.py:182-625]()

## Scene Graph Structure

ShowBase creates a hierarchical scene graph structure that separates 3D content from 2D user interface elements:

```mermaid
graph TD
    Root["Root"] --> Render["render (3D scene)"]
    Root --> Render2d["render2d (2D scene)"]
    Root --> Hidden["hidden (storage node)"]
    
    Render2d --> Aspect2d["aspect2d (aspect-corrected)"]
    Render2d --> Pixel2d["pixel2d (pixel coordinates)"]
    
    Render --> Camera["camera (NodePath to Camera)"]
    Camera --> Cam["cam (actual Camera node)"]
    
    Aspect2d --> A2dTop["a2dTop region"]
    Aspect2d --> A2dBottom["a2dBottom region"]
    Aspect2d --> A2dLeft["a2dLeft region"]
    Aspect2d --> A2dRight["a2dRight region"]
```

This structure allows developers to:
- Place 3D models and environments under `render`
- Add UI elements under `aspect2d` (automatically scaled for aspect ratio)
- Use `pixel2d` for pixel-precise UI positioning
- Store unused nodes in `hidden`

Sources: [direct/src/showbase/ShowBase.py:371-375](), [direct/src/showbase/ShowBase.py:525-555]()

## Built-in Variables

ShowBase writes several key objects to the Python builtins namespace, making them globally accessible without imports:

```mermaid
graph LR
    Builtins["Python builtins"] --> Base["base (ShowBase instance)"]
    Builtins --> Render["render (3D root)"]
    Builtins --> Render2d["render2d (2D root)"]
    Builtins --> Aspect2d["aspect2d (aspect-corrected 2D)"]
    Builtins --> Camera["camera (camera control)"]
    Builtins --> Loader["loader (asset loading)"]
    Builtins --> TaskMgr["taskMgr (task scheduling)"]
    Builtins --> Messenger["messenger (event system)"]
    Builtins --> EventMgr["eventMgr (event manager)"]
    Builtins --> GlobalClock["globalClock (time management)"]
    Builtins --> VFS["vfs (virtual file system)"]
```

While convenient for rapid development, the documentation recommends avoiding these global variables in larger projects as they can make code harder to follow.

Sources: [direct/src/showbase/ShowBase.py:522-546](), [direct/src/showbase/ShowBase.py:16-31]()

## Window Management

ShowBase provides methods for creating and managing rendering windows:

- `openWindow()`: Creates a new window with customizable properties
- `openDefaultWindow()`: Creates the default window during initialization
- `closeWindow()`: Closes a specific window
- `makeDefaultPipe()`: Creates the default graphics pipe
- `makeAllPipes()`: Creates all available graphics pipes

Windows receive events through a window event handler, which catches resize, close, minimize, and other window state changes.

Sources: [direct/src/showbase/ShowBase.py:737-914](), [direct/src/showbase/ShowBase.py:586-588]()

## Camera Management

ShowBase sets up a default camera and provides different control modes:

```mermaid
graph TD
    CameraSystem["Camera System"] --> Camera["camera (NodePath)"]
    CameraSystem --> Cam["cam (Camera node)"]
    CameraSystem --> CamNode["camNode (Camera)"]
    CameraSystem --> CamLens["camLens (Lens)"]
    
    CameraControls["Camera Controls"] --> Trackball["trackball (default)"]
    CameraControls --> DriveInterface["drive (first-person)"]
    CameraControls --> MouseInterface["mouseInterface"]
    
    Methods["Methods"] --> UseDrive["useDrive()"]
    Methods --> UseTrackball["useTrackball()"]
    Methods --> DisableMouse["disableMouse()"]
```

The default camera control is the trackball interface, which allows orbiting around a focal point. For a first-person style navigation, applications can call `base.useDrive()` instead.

Sources: [direct/src/showbase/ShowBase.py:435-438](), [direct/src/showbase/ShowBase.py:318-346]()

## Task Management

ShowBase integrates closely with the TaskManager to schedule and execute tasks. The task system is fundamental to the engine's operation:

```mermaid
graph TD
    TaskMgr["TaskManager"] --> AddTask["add(func, name)"]
    TaskMgr --> DoLater["doMethodLater(delay, func, name)"]
    TaskMgr --> Remove["remove(taskName)"]
    TaskMgr --> Step["step()"]
    
    Task["Task"] --> Cont["return task.cont"]
    Task --> Done["return task.done"]
    Task --> Again["return task.again"]
    
    TaskChains["Task Chains"] --> SetupChain["setupTaskChain(name, threads)"]
    TaskChains --> DefaultChain["default chain"]
    TaskChains --> BackgroundChain["background chains"]
```

The main application loop is implemented as a task named "igLoop" that runs every frame, handling rendering and other time-critical operations.

Sources: [direct/src/task/Task.py:147-183](), [direct/src/task/Task.py:347-460]()

## Event System

ShowBase provides an event system through the Messenger object, which implements a publish-subscribe pattern:

```mermaid
graph LR
    EventSystem["Event System"] --> Send["messenger.send(event, [args])"]
    EventSystem --> Accept["accept(event, method, [extraArgs])"]
    EventSystem --> Ignore["ignore(event)"]
    EventSystem --> IgnoreAll["ignoreAll()"]
    
    Inheritance["DirectObject Inheritance"] --> AcceptMethod["self.accept()"]
    Inheritance --> IgnoreMethod["self.ignore()"]
    Inheritance --> IgnoreAllMethod["self.ignoreAll()"]
```

ShowBase itself inherits from DirectObject, allowing it to listen for events directly through `self.accept()`.

Sources: [direct/src/showbase/ShowBase.py:169](), [direct/src/showbase/MessengerGlobal.py]()

## Asset Loading

ShowBase provides a Loader instance for loading various assets:

```mermaid
graph TD
    Loader["loader"] --> LoadModel["loadModel(path)"]
    Loader --> LoadTexture["loadTexture(path)"]
    Loader --> LoadSfx["loadSfx(path)"]
    Loader --> LoadMusic["loadMusic(path)"]
    Loader --> LoadFont["loadFont(path)"]
    Loader --> LoadShader["loadShader(path)"]
    
    LoadModel --> Sync["Synchronous loading"]
    LoadModel --> Async["Asynchronous loading (callback)"]
    
    Async --> AsyncFuture["Returns a future-like object"]
    AsyncFuture --> Await["Can be used with await"]
```

The loading methods support both synchronous and asynchronous operation, allowing applications to load resources in background threads.

Sources: [direct/src/showbase/Loader.py:184-336](), [direct/src/showbase/Loader.py:37-131]()

## Transitions

ShowBase includes a Transitions system for visual effects when changing scenes:

```mermaid
graph TD
    Transitions["transitions"] --> Fade["Fade Effects"]
    Transitions --> Iris["Iris Effects"]
    Transitions --> Letterbox["Letterbox Effects"]
    
    Fade --> FadeIn["fadeIn(time)"]
    Fade --> FadeOut["fadeOut(time)"]
    Fade --> FadeScreen["fadeScreen(alpha)"]
    
    Iris --> IrisIn["irisIn(time)"]
    Iris --> IrisOut["irisOut(time)"]
    
    Letterbox --> LetterboxIn["letterboxIn(time)"]
    Letterbox --> LetterboxOut["letterboxOut(time)"]
```

These transitions provide visually pleasing ways to switch between scenes or to emphasize important UI elements.

Sources: [direct/src/showbase/Transitions.py:17-165](), [direct/src/showbase/Transitions.py:594-605]()

## Audio Management

ShowBase creates audio managers for sound effects and music:

```mermaid
graph TD
    AudioSystem["Audio System"] --> MusicManager["musicManager"]
    AudioSystem --> SfxManager["sfxManagerList"]
    
    MusicManager --> PlayMusic["playMusic(music)"]
    MusicManager --> StopMusic["stopMusic()"]
    
    SfxManager --> PlaySfx["playSfx(sound)"]
    SfxManager --> StopSfx["stopSfx(sound)"]
```

Applications can control audio volume, looping, and other properties through the created AudioManager instances.

Sources: [direct/src/showbase/ShowBase.py:224-246](), [direct/src/showbase/ShowBase.py:567-567]()

## Application Loop

ShowBase manages the main application loop through its `run()` method, which typically doesn't return until the application is closed:

```mermaid
graph TD
    Run["base.run()"] --> Mainloop["mainloop"]
    Mainloop --> TaskManager["TaskManager.step()"]
    TaskManager --> IGLoop["igLoop task"]
    IGLoop --> AdvanceClock["Advance clock"]
    IGLoop --> CollisionTraverse["Collision traversal"]
    IGLoop --> RenderFrame["Render frame"]
    IGLoop --> FlipWindows["Flip windows"]
```

The `igLoop` task is responsible for advancing the clock, performing collision detection if configured, rendering the scene, and flipping the rendered buffers to the screen.

Sources: [direct/src/showbase/ShowBase.py:2456-2514](), [direct/src/showbase/ShowBaseGlobal.py:72-76]()

## Using ShowBase

A typical Panda3D application creates a ShowBase instance (or a subclass) and then starts the main loop:

```python
from direct.showbase.ShowBase import ShowBase

class MyGame(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)
        # Game initialization code goes here
        
        # Load models
        self.model = self.loader.loadModel("models/mymodel")
        self.model.reparentTo(self.render)
        
        # Set up tasks
        self.taskMgr.add(self.update, "update")
        
        # Set up events
        self.accept("escape", self.quit)
        
    def update(self, task):
        # Game logic that runs every frame
        return task.cont

app = MyGame()
app.run()
```

Sources: [direct/src/showbase/ShowBase.py:180-182](), [direct/src/showbase/ShowBaseGlobal.py:72-76]()

## Advanced Features

### Multiple Windows

ShowBase can manage multiple rendering windows, each with its own cameras and display regions:

```python
props = WindowProperties()
props.setSize(800, 600)
props.setTitle("Second Window")
secondWindow = self.openWindow(props=props)
```

Sources: [direct/src/showbase/ShowBase.py:812-914]()

### Custom Task Chains

For advanced threading and task management:

```python
# Create a task chain with 2 threads for background processing
base.taskMgr.setupTaskChain("backgroundChain", numThreads=2)

# Add a task to the custom chain
task = base.taskMgr.add(myFunction)
task.setTaskChain("backgroundChain")
```

Sources: [direct/src/task/Task.py:244-315]()

### Collision Detection

ShowBase integrates with Panda3D's collision system:

```python
# Setup collision traverser
self.cTrav = CollisionTraverser()

# Add collision handlers and objects
# ...

# CollisionTraverser is automatically processed if base.cTrav is set
```

Sources: [direct/src/showbase/ShowBase.py:378-387]()

## Common Pitfalls

1. **Memory leaks from tasks**: Always ensure tasks are properly removed when no longer needed. Use `return task.done` to terminate tasks or `taskMgr.remove()` to cancel them.

2. **Event handler cleanup**: Use `self.ignoreAll()` when cleaning up objects to avoid lingering event handlers.

3. **Direct scene graph manipulation**: Prefer using high-level helper functions rather than directly manipulating scene graph nodes when possible.

4. **Window event handling**: Be careful with window event handling, especially when resizing windows or changing display properties.

Sources: [direct/src/showbase/ShowBase.py:671-735](), [direct/src/task/Task.py:531-549]()

---

# Page: Task and Event System

# Task and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/actor/Actor.py
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/showbase/test_PythonUtil.py

</details>



The Task and Event System forms the backbone of Panda3D's application framework. This system provides mechanisms for running code periodically (tasks) and communicating between different parts of the application (events). It's designed to support interactive applications like games where timing matters and different components need to communicate efficiently.

## Overview

Panda3D's Task and Event System consists of two main subsystems:

1. **Task System**: A scheduling mechanism that manages the execution of functions at regular intervals or after specified delays.
2. **Event System**: A publish-subscribe messaging system that enables decoupled communication between different parts of the application.

These systems work together to support the core functionality of any Panda3D application, managing the game loop, user interaction, animations, physics, and other time-based operations.

```mermaid
graph LR
    subgraph "Task and Event System"
        TaskManager["TaskManager\n(taskMgr)"] --- Messenger["Messenger\n(messenger)"]
    end
    
    subgraph "Application"
        GameObjects["Game Objects"] --> |"add tasks"| TaskManager
        GameObjects --> |"send events"| Messenger
        DirectObject["DirectObject"] --> |"accept events"| Messenger
        DirectObject --> |"add tasks"| TaskManager
    end
    
    ShowBase["ShowBase (base)"] --> TaskManager
    ShowBase --> Messenger
```

Sources:
- direct/src/showbase/ShowBase.py:443-455
- direct/src/task/Task.py:11-13
- direct/src/showbase/Messenger.py:33-37

## Task System

The Task System provides a way to schedule functions to run either every frame or after a specified delay. It's based on Panda3D's C++ AsyncTaskManager, which is wrapped in a Python-friendly interface by the TaskManager class.

### TaskManager

The TaskManager is the central coordinator for all tasks. It maintains lists of active and sleeping tasks, and processes them each frame according to their priorities and sort orders.

```mermaid
classDiagram
    class TaskManager {
        +add(funcOrTask, name, sort, priority, ...) Task
        +doMethodLater(delay, funcOrTask, name, ...) Task
        +remove(task)
        +step()
        +setupTaskChain(chainName, numThreads, ...)
        -mgr: AsyncTaskManager
    }
    
    class Task {
        +done
        +cont
        +again
        +pickup
        +exit
        +setDelay(delay)
        +__await__()
    }
    
    TaskManager --> "0..*" Task: manages
```

Sources:
- direct/src/task/Task.py:146-152
- direct/src/task/Task.py:146-196
- direct/src/task/Task.py:383-460

### Creating Tasks

Tasks can be created in several ways:

1. **Using a function**: A Python function that takes a `task` parameter and returns a status code.
2. **Using a coroutine**: A Python coroutine (using `async def`) that can `yield` or `await` other operations.
3. **Using AsyncTask objects**: Creating instances of AsyncTask subclasses.

```python
# Simple task function example
def myTask(task):
    print("Running task")
    return task.cont

# Task added to run every frame
taskMgr.add(myTask, "myTaskName")

# Task added to run after 2 seconds
taskMgr.doMethodLater(2.0, myTask, "myDelayedTask")
```

### Task Return Values

Task functions return values that control their future:

| Return Value | Meaning |
|--------------|---------|
| `task.cont` | Task should continue running next frame |
| `task.done` | Task is complete and should be removed |
| `task.again` | Task should run again immediately |
| `task.pickup` | Task is paused and will be resumed later |
| `task.exit` | Task is done and all tasks should be removed |

```mermaid
stateDiagram-v2
    [*] --> Added
    Added --> Running
    Running --> Running: return task.cont
    Running --> [*]: return task.done
    Running --> Running: return task.again (run immediately)
    Running --> Paused: return task.pickup
    Paused --> Running
    Running --> [*]: return task.exit (and remove all tasks)
```

Sources:
- direct/src/task/Task.py:97-101
- direct/src/task/Task.py:102-143

### Asynchronous Tasks

Panda3D supports both traditional callback-style tasks and modern asynchronous programming using coroutines:

```python
# Async task example
async def myAsyncTask():
    print("Starting async task")
    # Wait for 2 seconds
    await taskMgr.pauseTasksNamed(2.0)
    print("Resumed after 2 seconds")
    return task.done

taskMgr.add(myAsyncTask())
```

You can also await the completion of other tasks or futures, making complex sequences of operations more readable.

Sources:
- direct/src/task/Task.py:116-143

### Task Chains

TaskManager supports multiple "task chains" that can run in parallel, allowing for concurrent execution of tasks:

```python
# Set up a task chain with 2 threads
taskMgr.setupTaskChain("backgroundChain", numThreads=2)

# Add a task to the background chain
taskMgr.add(heavyTask, "heavyComputation", taskChain="backgroundChain")
```

This is particularly useful for CPU-intensive operations that shouldn't block the main rendering loop.

Sources:
- direct/src/task/Task.py:244-316

## Event System

The Event System provides a way for different parts of the application to communicate without direct dependencies. It follows the publisher-subscriber pattern (also known as observer pattern) where components can send events and other components can register to receive them.

### Messenger

The Messenger is the central event dispatcher. It maintains a registry of objects that are interested in specific events, and dispatches events to the appropriate handlers when they're sent.

```mermaid
classDiagram
    class Messenger {
        +accept(event, object, method, extraArgs, persistent)
        +acceptOnce(event, object, method, extraArgs)
        +ignore(event, object)
        +ignoreAll(object)
        +send(event, sentArgs)
        -__callbacks: dict
        -__objectEvents: dict
    }
    
    class DirectObject {
        +accept(event, method, extraArgs)
        +acceptOnce(event, method, extraArgs)
        +ignore(event)
        +ignoreAll()
    }
    
    DirectObject --> Messenger: uses
```

Sources:
- direct/src/showbase/Messenger.py:34-86
- direct/src/showbase/DirectObject.py:17-51

### Accepting Events

To receive events, objects register event handlers using the `accept` method:

```python
# Direct use of messenger
messenger.accept("eventName", self, self.handleEvent, [extraArg1, extraArg2])

# Using DirectObject convenience methods
class MyObject(DirectObject):
    def __init__(self):
        self.accept("eventName", self.handleEvent, [extraArg1, extraArg2])
    
    def handleEvent(self, extraArg1, extraArg2, *eventArgs):
        print(f"Event received with args: {extraArg1}, {extraArg2}, {eventArgs}")
```

The `acceptOnce` method registers a handler that will be automatically removed after the first invocation.

Sources:
- direct/src/showbase/Messenger.py:141-157
- direct/src/showbase/DirectObject.py:31-36

### Sending Events

Events can be sent by any part of the application:

```python
# Send an event with arguments
messenger.send("eventName", [arg1, arg2])
```

When an event is sent, the Messenger finds all objects that have registered for that event and calls their handlers with the specified arguments.

```mermaid
sequenceDiagram
    participant Sender
    participant Messenger
    participant Handler1
    participant Handler2
    
    Sender->>Messenger: send("event", [arg1, arg2])
    Messenger->>Messenger: Find handlers for "event"
    Messenger->>Handler1: handleEvent(extraArg1, extraArg2, arg1, arg2)
    Messenger->>Handler2: handleEvent(extraArg1, extraArg2, arg1, arg2)
```

Sources:
- direct/src/showbase/Messenger.py:376-446

### Ignoring Events

To stop receiving events, objects can unregister their handlers:

```python
# Stop receiving a specific event
self.ignore("eventName")

# Stop receiving all events
self.ignoreAll()
```

This removes the object's handlers from the Messenger's registry, preventing future invocations.

Sources:
- direct/src/showbase/DirectObject.py:37-42
- direct/src/showbase/Messenger.py:219-287

## Integration with Application Framework

The Task and Event systems are deeply integrated into Panda3D's application framework. The ShowBase class, which serves as the foundation for most Panda3D applications, creates and exposes global instances of TaskManager and Messenger:

```mermaid
graph TD
    ShowBase["ShowBase (base)"] --> TaskManager["TaskManager (taskMgr)"]
    ShowBase --> Messenger["Messenger (messenger)"]
    ShowBase --> EventManager["EventManager (eventMgr)"]
    
    TaskManager --> AsyncTaskManager["AsyncTaskManager (C++)"]
    
    GameObject["Game Objects (DirectObjects)"] --> TaskManager
    GameObject --> Messenger
```

These instances are available globally as `taskMgr` and `messenger`, and also as attributes of the `base` object:

```python
# Global access
taskMgr.add(myTask, "myTask")
messenger.send("myEvent")

# Access through base
base.taskMgr.add(myTask, "myTask")
base.messenger.send("myEvent")
```

Sources:
- direct/src/showbase/ShowBase.py:133-137
- direct/src/showbase/ShowBase.py:446-455
- direct/src/showbase/ShowBase.py:524-537

## Common Usage Patterns

### Game Loop Management

The Task system is commonly used to manage the game loop:

```python
def gameLoop(task):
    # Update game state
    updateWorld()
    # Process player input
    processInput()
    # Check for game conditions
    checkGameConditions()
    # Continue next frame
    return task.cont

taskMgr.add(gameLoop, "gameLoop")
```

### Event-Based Communication

The Event system facilitates communication between different parts of the application:

```python
# Player object sends an event when it jumps
class Player(DirectObject):
    def jump(self):
        # Jump mechanics
        self.velocity.z += jumpForce
        # Notify other systems
        messenger.send("player-jumped")

# Sound system listens for jump events
class SoundSystem(DirectObject):
    def __init__(self):
        self.accept("player-jumped", self.playJumpSound)
    
    def playJumpSound(self):
        jumpSound.play()
```

### Delayed Operations

The Task system is ideal for operations that need to happen after a delay:

```python
def powerupExpired(task):
    player.removePowerup()
    return task.done

def collectPowerup():
    player.addPowerup()
    # Remove powerup after 10 seconds
    taskMgr.doMethodLater(10.0, powerupExpired, "powerupTimer")
```

### Advanced Patterns

For more complex scenarios, you can combine tasks and events:

```python
class LoadingScreen(DirectObject):
    def __init__(self):
        self.accept("loading-complete", self.hideScreen)
        taskMgr.add(self.updateProgress, "updateLoadingProgress")
    
    def updateProgress(self, task):
        if loader.getProgress() >= 1.0:
            messenger.send("loading-complete")
            return task.done
        # Update progress bar
        self.progressBar.setValue(loader.getProgress())
        return task.cont
    
    def hideScreen(self):
        self.fadeOut()
```

This example shows how tasks can monitor progress and trigger events when conditions are met, allowing for clean separation of concerns.

Sources:
- direct/src/task/Task.py:348-382
- direct/src/showbase/Messenger.py:376-445

## Performance Considerations

### Task System

- Tasks are called every frame, so tasks with heavy computation should use `yield` or be moved to a separate task chain.
- Use appropriate sort values to control execution order.
- Consider using the `doMethodLater` method instead of counting frames for delayed operations.

### Event System

- Event handling is synchronous, so handlers should be lightweight to avoid blocking the application.
- Use events for infrequent communication; for continuous updates, consider using direct references.
- Clean up event handlers with `ignore` or `ignoreAll` when objects are destroyed.

## Summary

The Task and Event System forms the foundation of Panda3D's application framework, providing essential mechanisms for time-based operations and inter-component communication. By understanding and effectively using these systems, developers can create well-structured, responsive applications with clean separation of concerns and efficient execution.

---

# Page: Scene Graph and Actors

# Scene Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/actor/Actor.py
- direct/src/directdevices/DirectRadamec.py
- direct/src/directtools/DirectUtil.py
- direct/src/fsm/State.py
- direct/src/gui/DirectGuiBase.py
- direct/src/gui/OnscreenGeom.py
- direct/src/gui/OnscreenImage.py
- direct/src/gui/OnscreenText.py
- direct/src/interval/FunctionInterval.py
- direct/src/showbase/Audio3DManager.py
- direct/src/showbase/BufferViewer.py
- direct/src/showbase/DirectObject.py
- direct/src/showbase/ExceptionVarDump.py
- direct/src/showbase/GarbageReport.py
- direct/src/showbase/Loader.py
- direct/src/showbase/Messenger.py
- direct/src/showbase/OnScreenDebug.py
- direct/src/showbase/ProfileSession.py
- direct/src/showbase/PythonUtil.py
- direct/src/showbase/ShowBase.py
- direct/src/showbase/ShowBaseGlobal.py
- direct/src/showbase/Transitions.py
- direct/src/task/FrameProfiler.py
- direct/src/task/Task.py
- direct/src/task/TaskProfiler.py
- tests/gui/test_DirectButton.py
- tests/gui/test_DirectEntry.py
- tests/showbase/test_PythonUtil.py

</details>



The scene graph is Panda3D's core organizational structure for representing 3D graphics elements. It is a hierarchical tree of nodes that represent the logical and spatial organization of all objects in a 3D scene. This page explains how the scene graph works, how to interact with it, and describes its key components.

For information about the event and task systems that animate and update the scene graph over time, see [Task and Event System](#5.2).

## Scene Graph Fundamentals

At its core, the scene graph is a tree structure where each node can have multiple children but only a single parent. This hierarchical relationship allows for intuitive handling of logical groupings and spatial transformations.

The most important characteristics of Panda3D's scene graph are:

- **Hierarchical Transformations**: Transformations (position, rotation, scale) applied to a parent node affect all its children.
- **Render State Inheritance**: Visual properties like materials or textures can propagate down the tree.
- **Organizational Structure**: Nodes can be used to group related objects together.
- **Viewport Management**: The scene graph helps manage what is visible from different cameras.

```mermaid
graph TD
    subgraph "Scene Graph Structure"
        A["Root Node"] --> B["Group Node 1"]
        A --> C["Group Node 2"]
        B --> D["Geometry Node 1"]
        B --> E["Geometry Node 2"]
        C --> F["Light Node"]
        C --> G["Camera Node"]
    end
```

Sources: [direct/src/showbase/ShowBase.py:371-377](). [direct/src/showbase/ShowBase.py:521-536]().

## Key Components of the Scene Graph

### NodePath

The `NodePath` class is the primary interface for interacting with the scene graph. It provides a powerful API to manipulate nodes, apply transformations, and traverse the scene hierarchy.

NodePath is essentially a "smart pointer" to a node in the scene graph, bundled with utility methods for common operations:

- Setting position, rotation, and scale
- Reparenting nodes to change the hierarchy
- Applying render states and effects
- Finding nodes by name or other criteria

```mermaid
classDiagram
    class NodePath {
        reparentTo(otherNode)
        setPos(x, y, z)
        setHpr(h, p, r)
        setScale(sx, sy, sz)
        setColor(r, g, b, a)
        hide()
        show()
        getChildren()
        find(pattern)
    }
    
    class PandaNode {
        string name
        addChild(childNode)
        removeChild(childNode)
    }
    
    NodePath --> "1" PandaNode : references
```

Sources: [direct/src/actor/Actor.py:145-147](). [direct/src/actor/Actor.py:194-230]().

### Built-in Scene Graph Roots

Panda3D automatically creates several important root nodes when initializing:

1. **render** - The main 3D scene graph root for all 3D objects.
2. **render2d** - The root for 2D elements in normalized coordinates.
3. **aspect2d** - A specialized 2D root that adjusts for the screen's aspect ratio.
4. **pixel2d** - A 2D root where coordinates are in screen pixels.
5. **hidden** - A node that's not part of the active rendering hierarchy, useful for storing objects temporarily.

```mermaid
graph TD
    subgraph "Default Scene Graph Hierarchy"
        root["ShowBase"] --> render["render (3D world)"]
        root --> render2d["render2d (2D plane)"]
        root --> hidden["hidden (non-rendered objects)"]
        render2d --> aspect2d["aspect2d (aspect-corrected 2D)"]
        render2d --> pixel2d["pixel2d (pixel-coordinates 2D)"]
        
        render --> cam["camera"]
        aspect2d --> cam2d["camera2d"]
    end
```

Sources: [direct/src/showbase/ShowBase.py:366-377](). [direct/src/showbase/ShowBase.py:521-556]().

## Node Types

Panda3D's scene graph consists of various specialized node types that serve different purposes:

### PandaNode

The base class for all scene graph nodes. It primarily serves as an organizational element and can hold transformations.

### GeomNode

Holds actual 3D geometry (meshes) for rendering. GeomNodes contain one or more `Geom` objects, which represent collections of primitives like triangles, lines, or points.

### Camera Nodes

Represent viewpoints in the scene. The default `camera` node is automatically created in `ShowBase`.

### Light Nodes

Represent light sources in the scene (ambient, directional, point, and spot lights).

### Special Node Types

- **LODNode**: For managing level-of-detail switching based on distance.
- **SequenceNode**: For simple frame-by-frame animation.
- **CollisionNode**: For physics and collision detection.
- **ModelNode**: Base for model loading.
- **Character Nodes**: For skeleton-based animation systems.

```mermaid
classDiagram
    PandaNode <|-- GeomNode
    PandaNode <|-- Camera
    PandaNode <|-- Light
    PandaNode <|-- LODNode
    PandaNode <|-- SequenceNode
    PandaNode <|-- CollisionNode
    PandaNode <|-- ModelNode
    
    class PandaNode {
        +string name
        +addChild()
        +removeChild()
    }
    
    class GeomNode {
        +addGeom()
    }
    
    class Camera {
        +setLens()
    }
    
    class Light {
        +setColor()
    }
    
    class LODNode {
        +addSwitch()
    }
    
    class SequenceNode {
        +loop()
    }
    
    class CollisionNode {
        +addSolid()
    }
```

Sources: [panda/src/egg2pg/eggLoader.cxx:136-168](). [direct/src/showbase/ShowBase.py:250-260]().

## Working with the Scene Graph

### Creating and Adding Nodes

Nodes are typically created and attached to the scene graph through methods like:

```python
# Create a new empty node
new_node = render.attachNewNode("my_node")

# Load a model and add it to the scene graph
model = loader.loadModel("models/teapot")
model.reparentTo(render)
```

### Modifying Nodes

The NodePath interface provides many methods to modify nodes:

```python
# Transformations
node.setPos(x, y, z)      # Set absolute position
node.setHpr(h, p, r)      # Set heading, pitch, roll (rotation)
node.setScale(sx, sy, sz) # Set scale
node.setMat(matrix)       # Set transformation matrix directly

# Relative transformations
node.setX(5)              # Set just the X coordinate
node.setY(3)              # Set just the Y coordinate
node.setZ(2)              # Set just the Z coordinate

# Incremental transformations
node.posInterval(1.0, (5, 0, 0))  # Animate position over 1 second
```

### Traversing the Graph

The NodePath provides methods to traverse the scene graph:

```python
# Get children
children = node.getChildren()

# Find nodes by name pattern (uses shell-style wildcards)
result = render.find("**/car_*")

# Depth-first traversal
for child in render.findAllMatches("**"):
    print(child.getName())
```

Sources: [direct/src/actor/Actor.py:486-512](). [direct/src/showbase/ShowBase.py:371-377]().

## Scene Graph Rendering Pipeline

When a scene is rendered, the engine traverses the scene graph to collect renderable objects and their states.

```mermaid
flowchart TD
    A["Scene Graph Traversal"] --> B["Collect Visible Nodes"]
    B --> C["Gather Render States"]
    C --> D["Create Render Batches"]
    D --> E["Send to Graphics Pipeline"]
    
    subgraph "Render State Components"
        F["Materials"]
        G["Textures"]
        H["Shaders"]
        I["Lighting"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

The rendering process involves:

1. Traversing the scene graph
2. Determining visible nodes (culling)
3. Collecting render states (materials, textures, etc.)
4. Sorting and batching geometry for efficient rendering
5. Sending batches to the graphics pipeline

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:227-597](). [panda/src/pgraphnodes/shaderGenerator.h:66-231]().

## Render States and Attributes

Render states control how objects appear when rendered. They're attached to nodes in the scene graph and include:

- **Materials**: Surface properties (color, shininess, etc.)
- **Textures**: Image maps applied to surfaces
- **Shading**: How light interacts with surfaces
- **Transparency**: How transparent objects appear
- **Culling**: Which faces are visible
- **Depth Testing**: How depth is handled

```python
# Apply a texture
node.setTexture(my_texture)

# Set a material
node.setMaterial(my_material)

# Set color
node.setColor(1, 0, 0, 1)  # Red

# Set transparency
node.setTransparency(TransparencyAttrib.MAlpha)
```

States propagate down the scene graph unless overridden by a child node.

```mermaid
graph TD
    subgraph "Render State Inheritance"
        A["Parent Node"] -->|"Inherits States"| B["Child Node 1"]
        A -->|"Inherits States"| C["Child Node 2"]
        B -->|"Inherits + Overrides"| D["Grandchild Node"]
        
        classDef stateNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class A,B,C,D stateNode;
    end
```

Sources: [panda/src/pgraphnodes/shaderGenerator.cxx:227-597](). [panda/src/pgraphnodes/shaderGenerator.h:96-168]().

## Common Scene Graph Operations

### Loading and Adding Models

Models are loaded via the Loader and attached to the scene graph:

```python
model = loader.loadModel("path/to/model.egg")
model.reparentTo(render)
```

### Model Manipulation

Once in the scene graph, models can be transformed:

```python
model.setPos(10, 20, 0)      # Position
model.setHpr(90, 0, 0)       # Rotation
model.setScale(2)            # Scale
```

### Creating Complex Hierarchies

You can build complex hierarchies to organize your scene:

```python
# Create a car with parts
car = render.attachNewNode("car")
body = car.attachNewNode("body")
wheel1 = car.attachNewNode("wheel1")
wheel2 = car.attachNewNode("wheel2")

# Now moving the car will move all parts
car.setPos(10, 0, 0)
```

### Scene Graph and Animation

For animated characters, the Actor class manages a specialized part of the scene graph:

```python
actor = Actor("model.egg", {"walk": "walk.egg"})
actor.reparentTo(render)
actor.loop("walk")
```

The Actor internally creates a complex scene graph structure to handle skeletal animation.

Sources: [direct/src/actor/Actor.py:130-168](). [direct/src/showbase/Loader.py:184-336]().

## Optimizations and Advanced Techniques

### Flattening

Flattening combines nodes to reduce traversal overhead:

```python
# Light flattening - combines transforms 
node.flattenLight()

# Medium flattening - also combines attributes when possible
node.flattenMedium()

# Strong flattening - aggressively combines nodes and geometry
node.flattenStrong()
```

### Instancing

For repeating identical objects, instancing is more efficient:

```python
# Create base model
base_model = loader.loadModel("tree.egg")
base_model.reparentTo(hidden)

# Create instances
for x in range(100):
    for y in range(100):
        instance = base_model.instanceTo(render)
        instance.setPos(x*10, y*10, 0)
```

### LOD (Level of Detail)

For performance, use LODNodes to switch between detail levels based on distance:

```python
lod_node = LODNode('my_lod')
lod_np = render.attachNewNode(lod_node)

# Add different detail models at different ranges
high_detail.reparentTo(lod_np)
medium_detail.reparentTo(lod_np)
low_detail.reparentTo(lod_np)

lod_np.node().addSwitch(100, 0)  # Switch from high to medium at 100 units
lod_np.node().addSwitch(200, 0)  # Switch from medium to low at 200 units
```

Sources: [panda/src/egg2pg/eggLoader.cxx:173-220](). [direct/src/actor/Actor.py:2001-2083]().

## Common Pitfalls and Best Practices

### Scene Graph Efficiency

- **Minimize Scene Graph Depth**: Deep hierarchies have traversal overhead
- **Use NodePaths Carefully**: Don't create unnecessary NodePaths
- **Flatten When Possible**: Use flattening to optimize static portions of the scene
- **Group by Material**: Group objects with the same material to reduce state changes

### Memory Management

The scene graph handles memory for nodes, but you should explicitly detach nodes when they're no longer needed:

```python
# Properly remove a node
node.removeNode()

# Temporarily hide a node without detaching it
node.hide()
```

### Coordinate Systems

Panda3D's default coordinate system follows the Z-up, Y-forward, X-right convention, but this can be configured differently.

```mermaid
graph TD
    subgraph "Panda3D Default Coordinate System"
        O((Origin)) --> X["X+"]
        O --> Y["Y+"]
        O --> Z["Z+"]
        
        X -.-> XD["Right"]
        Y -.-> YD["Forward"]
        Z -.-> ZD["Up"]
    end
```

Sources: [direct/src/showbase/ShowBase.py:366-377](). [direct/src/actor/Actor.py:514-542]().

## Integration with Other Systems

### Task System Integration

The scene graph is often updated in task functions:

```python
def update_scene(task):
    # Update scene graph nodes
    node.setH(node.getH() + 1)  # Rotate 1 degree per frame
    return task.cont

taskMgr.add(update_scene, "update-scene")
```

### Physics Integration

Physics systems update the scene graph based on physical simulation:

```python
def physics_update(task):
    # Physics engine calculates new positions
    # Then update scene graph nodes
    node.setPos(physics_position)
    node.setQuat(physics_orientation)
    return task.cont
```

### Collision System

Panda3D's collision system uses the scene graph to organize collision shapes:

```python
# Create collision node
collision_node = CollisionNode("my_collision")
collision_node.addSolid(CollisionSphere(0, 0, 0, 1))
collision_np = node.attachNewNode(collision_node)
```

Sources: [direct/src/task/Task.py:385-447](). [direct/src/showbase/ShowBase.py:382-384]().

## Conclusion

The scene graph is the backbone of Panda3D's rendering system, providing a powerful and flexible way to organize and manipulate 3D content. Understanding how it works is essential for effective use of the engine. By mastering the scene graph API, you can create complex, interactive 3D applications with Panda3D.

Remember these key points:
- The scene graph is a hierarchical tree structure
- NodePath is your main interface to the scene graph
- Transformations and states propagate down the hierarchy
- Proper organization improves both performance and maintainability

---

# Page: Distributed Objects

# Distributed Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/mypy.yml
- BACKERS.md
- README.md
- cmake/macros/CompositeSources.cmake
- direct/src/distributed/CRCache.py
- direct/src/distributed/CRDataCache.py
- direct/src/distributed/CachedDOData.py
- direct/src/distributed/CartesianGridBase.py
- direct/src/distributed/DistributedCartesianGrid.py
- direct/src/distributed/DistributedCartesianGridAI.py
- direct/src/distributed/DistributedNode.py
- direct/src/distributed/DistributedNodeAI.py
- direct/src/distributed/DistributedNodeUD.py
- direct/src/distributed/DistributedObject.py
- direct/src/distributed/DistributedObjectAI.py
- direct/src/distributed/DistributedObjectBase.py
- direct/src/distributed/DistributedObjectOV.py
- direct/src/distributed/DistributedObjectUD.py
- direct/src/distributed/DoCollectionManager.py
- direct/src/distributed/DoInterestManager.py
- direct/src/distributed/TimeManagerAI.py
- direct/src/interval/IntervalGlobal.py
- direct/src/showbase/CMakeLists.txt
- mypy.ini

</details>



The distributed object system provides networked entity replication between clients and servers. Distributed objects exist on both client and server, with automatic synchronization of state through network messages. This system enables multiplayer game worlds where objects like avatars, items, and environment elements are visible to multiple clients simultaneously.

For information about the task system and event messaging that distributed objects use, see [Task and Event System](#5.2). For scene graph hierarchy, see [Scene Graph and Actors](#5.3).

## Purpose and Scope

Distributed objects represent entities that exist in a networked game world. Each object has:
- A unique `doId` (distributed object ID) for network identification
- A `parentId` and `zoneId` defining its location in the world hierarchy
- A `dclass` (distributed class) defining which fields are networked
- Synchronization methods for sending and receiving field updates

The system consists of multiple object variants for different network roles (client, AI server, UD server), an interest management system for controlling visibility, and spatial partitioning through cartesian grids.

## Distributed Object Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        DOBase["DistributedObjectBase<br/>Base interface"]
    end
    
    subgraph "Client Side"
        DO["DistributedObject<br/>Client object"]
        DOOV["DistributedObjectOV<br/>Owner view"]
        DN["DistributedNode<br/>Client + NodePath"]
    end
    
    subgraph "AI Server Side"
        DOAI["DistributedObjectAI<br/>AI server object"]
        DNAI["DistributedNodeAI<br/>AI + NodePath"]
        DCGridAI["DistributedCartesianGridAI<br/>AI spatial grid"]
    end
    
    subgraph "UD Server Side"
        DOUD["DistributedObjectUD<br/>UberDog server object"]
        DNUD["DistributedNodeUD<br/>UD + NodePath"]
    end
    
    DOBase --> DO
    DOBase --> DOOV
    DOBase --> DOAI
    DOBase --> DOUD
    
    DO --> DN
    DOAI --> DNAI
    DOUD --> DNUD
    DNAI --> DCGridAI
    
    DO -."|Client Repository (cr)" .-> CR["ClientRepository"]
    DOAI -."|AI Repository (air)".-> AIR["AIRepository"]
    DOUD -."|AI Repository (air)".-> AIR
```

**Distributed Object Class Hierarchy**

Sources: [direct/src/distributed/DistributedObjectBase.py:5-97](), [direct/src/distributed/DistributedObject.py:30-522](), [direct/src/distributed/DistributedObjectAI.py:10-569](), [direct/src/distributed/DistributedObjectUD.py:10-408](), [direct/src/distributed/DistributedObjectOV.py:19-136]()

### Object Variants

| Class | Purpose | Repository | Scene Graph |
|-------|---------|------------|-------------|
| `DistributedObject` | Client-side replicated object | `cr` (ClientRepository) | No |
| `DistributedObjectAI` | AI server object | `air` (AIRepository) | No |
| `DistributedObjectUD` | UberDog global object | `air` (AIRepository) | No |
| `DistributedObjectOV` | Client owner view | `cr` (ClientRepository) | No |
| `DistributedNode` | Client object with scene graph | `cr` (ClientRepository) | Yes (NodePath) |
| `DistributedNodeAI` | AI object with scene graph | `air` (AIRepository) | Yes (NodePath) |
| `DistributedNodeUD` | UD object with scene graph | `air` (AIRepository) | Yes (NodePath) |

**AI vs UD Objects**: AI objects handle per-zone game logic (NPCs, items in specific locations). UD objects are "UberDog" global objects that exist across all zones (login managers, friends lists).

Sources: [direct/src/distributed/DistributedObject.py:30-37](), [direct/src/distributed/DistributedObjectAI.py:10-17](), [direct/src/distributed/DistributedObjectUD.py:10-17]()

## Object Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ESNew: Object created
    ESNew --> ESGenerating: generate() called
    ESGenerating --> ESGenerated: announceGenerate() called
    ESGenerated --> ESDisabling: disable() called
    ESDisabling --> ESDisabled: Disable complete
    ESDisabled --> ESDeleted: delete() called
    ESDeleted --> [*]
    
    ESGenerated --> ESDisabled: Direct disable
    
    note right of ESNew
        activeState = 1
        Not yet networked
    end note
    
    note right of ESGenerated
        activeState = 6
        Fully operational
    end note
    
    note right of ESDisabled
        activeState = 4
        Cleanup phase
    end note
```

**Object Lifecycle State Machine**

Sources: [direct/src/distributed/DistributedObject.py:10-27](), [direct/src/distributed/DistributedObject.py:301-318]()

### Lifecycle Methods

#### Client Side (DistributedObject)

```
generate() → announceGenerate() → postGenerateMessage() → [active] → disableAndAnnounce() → disable() → delete()
```

**Key methods**:
- `generate()`: Called when object enters client interest, sets `activeState = ESGenerating` [direct/src/distributed/DistributedObject.py:301-311]()
- `announceGenerate()`: Override to perform initialization after required fields received [direct/src/distributed/DistributedObject.py:236-241]()
- `postGenerateMessage()`: Sends `"generate-{doId}"` event, sets `activeState = ESGenerated` [direct/src/distributed/DistributedObject.py:329-332]()
- `disable()`: Called when leaving interest, cleans up state [direct/src/distributed/DistributedObject.py:273-277]()
- `delete()`: Final cleanup, object destroyed [direct/src/distributed/DistributedObject.py:294-299]()

#### Server Side (DistributedObjectAI)

```
generateWithRequired() → generate() → announceGenerate() → [active] → requestDelete() → delete()
```

**Key methods**:
- `generateWithRequired(zoneId, optionalFields)`: AI generates object in zone [direct/src/distributed/DistributedObjectAI.py:363-376]()
- `generate()`: Increments reference count for multiple inheritance [direct/src/distributed/DistributedObjectAI.py:414-420]()
- `requestDelete()`: Request object deletion from repository [direct/src/distributed/DistributedObjectAI.py:459-470]()
- `delete()`: Decrements reference count, cleans up when zero [direct/src/distributed/DistributedObjectAI.py:104-159]()

Sources: [direct/src/distributed/DistributedObject.py:301-342](), [direct/src/distributed/DistributedObjectAI.py:104-159](), [direct/src/distributed/DistributedObjectAI.py:363-420]()

## Parent/Zone Location System

Every distributed object has a location defined by `(parentId, zoneId)`. This creates a hierarchical spatial organization where objects are contained within zones of parent objects.

```mermaid
graph TB
    GameRoot["GameRoot<br/>doId=0<br/>(root parent)"]
    
    Island["Island<br/>doId=100001<br/>parentId=0, zoneId=2"]
    
    Zone1["Zone 4001<br/>(NW quadrant)"]
    Zone2["Zone 4002<br/>(NE quadrant)"]
    Zone3["Zone 4003<br/>(SW quadrant)"]
    
    Avatar1["Avatar<br/>doId=200001<br/>parentId=100001<br/>zoneId=4001"]
    
    NPC1["NPC<br/>doId=300001<br/>parentId=100001<br/>zoneId=4002"]
    
    Item1["Item<br/>doId=400001<br/>parentId=100001<br/>zoneId=4001"]
    
    GameRoot --> Island
    Island --> Zone1
    Island --> Zone2
    Island --> Zone3
    Zone1 --> Avatar1
    Zone1 --> Item1
    Zone2 --> NPC1
    
    style Zone1 fill:#f9f9f9
    style Zone2 fill:#f9f9f9
    style Zone3 fill:#f9f9f9
```

**Parent/Zone Hierarchy Example**

### Location Management

**Setting Location** (Client):
```python
# Client side
obj.b_setLocation(parentId, zoneId)  # Both local and network
obj.d_setLocation(parentId, zoneId)  # Network only (send to server)
obj.setLocation(parentId, zoneId)    # Local only (update cr.doId2do tracking)
```

**Setting Location** (AI):
```python
# AI side
obj.b_setLocation(parentId, zoneId)  # Both local and network
obj.d_setLocation(parentId, zoneId)  # Network (broadcast to clients)
obj.setLocation(parentId, zoneId)    # Local (update air.doId2do tracking)
```

**Location Tracking**: The repository maintains a `_doHierarchy` structure tracking which objects are in which zones [direct/src/distributed/DoCollectionManager.py:22]():

```python
# Get all objects in a zone
objects = repository.getDoList(parentId, zoneId)

# Get location
location = obj.getLocation()  # Returns (parentId, zoneId) or None
```

Sources: [direct/src/distributed/DistributedObject.py:483-502](), [direct/src/distributed/DistributedObjectAI.py:195-221](), [direct/src/distributed/DoCollectionManager.py:308-368]()

### Parent/Child Notification Hooks

When an object changes location, the parent object receives notification:

```python
# Called on parent when child arrives
handleChildArrive(childObj, zoneId)

# Called on parent when child changes zones
handleChildArriveZone(childObj, zoneId)

# Called on parent when child leaves
handleChildLeave(childObj, zoneId)

# Called on parent when child changes to different zone
handleChildLeaveZone(childObj, zoneId)
```

These hooks allow parents to perform scene graph reparenting or other management [direct/src/distributed/DistributedObjectBase.py:43-78]().

Sources: [direct/src/distributed/DistributedObjectBase.py:43-78](), [direct/src/distributed/DoCollectionManager.py:308-360]()

## Interest Management

Clients only receive updates for objects they have "interest" in. Interest is defined by `(parentId, zoneIdList)` - a client sees all objects in the specified zones under a parent.

```mermaid
graph TB
    subgraph "Client Side"
        Client["Client<br/>Avatar doId=200001"]
        Interest1["Interest Handle 1<br/>parentId=100001<br/>zones=[4001,4002]"]
        Interest2["Interest Handle 2<br/>parentId=100002<br/>zones=[5001]"]
    end
    
    subgraph "Server Side - Island 100001"
        Zone4001["Zone 4001<br/>Avatar, Item"]
        Zone4002["Zone 4002<br/>NPC1, NPC2"]
        Zone4003["Zone 4003<br/>Monster"]
    end
    
    subgraph "Server Side - Building 100002"
        Zone5001["Zone 5001<br/>Door, Chest"]
    end
    
    Client --> Interest1
    Client --> Interest2
    
    Interest1 -.-> Zone4001
    Interest1 -.-> Zone4002
    Interest2 -.-> Zone5001
    
    Zone4003 -.x|"Not in interest"| Client
    
    style Zone4001 fill:#e1f5e1
    style Zone4002 fill:#e1f5e1
    style Zone5001 fill:#e1f5e1
    style Zone4003 fill:#f5e1e1
```

**Interest System Overview**

### DoInterestManager

The `DoInterestManager` class manages client interest sets [direct/src/distributed/DoInterestManager.py:86-477]():

**Adding Interest**:
```python
# Add interest in zones under a parent
handle = cr.addInterest(parentId, zoneIdList, description, event=None)
# Returns InterestHandle for later reference
```

**Removing Interest**:
```python
# Remove an interest set
cr.removeInterest(handle, event=None)
```

**Altering Interest**:
```python
# Change zones for existing interest
cr.alterInterest(handle, parentId, newZoneIdList, description, event)
```

**Interest State Machine** [direct/src/distributed/DoInterestManager.py:29-68]():
- `StateActive`: Interest is active, receiving objects
- `StatePendingDel`: Interest removal requested, waiting for confirmation

Sources: [direct/src/distributed/DoInterestManager.py:86-428]()

### Auto Interests

Objects can declare automatic sub-zone interests via the `AutoInterest` DC field. When an object generates, the repository automatically opens interest in its auto-interest zones [direct/src/distributed/DistributedObject.py:105-141]():

```python
# Called by repository on object generation
cr.openAutoInterests(obj)

# Retrieves AutoInterest field from dclass
autoInterests = obj.getAutoInterests()  # Returns list of zone IDs
```

Sources: [direct/src/distributed/DistributedObject.py:105-141](), [direct/src/distributed/DoInterestManager.py:380-397]()

## Distributed Nodes

`DistributedNode` classes combine distributed object functionality with Panda3D's scene graph (`NodePath`). These objects have both network synchronization and 3D position in the scene.

```mermaid
graph TB
    subgraph "Inheritance"
        DistObj["DistributedObject"]
        NodePath["NodePath"]
        DistNode["DistributedNode"]
        
        DistObj --> DistNode
        NodePath --> DistNode
    end
    
    subgraph "Scene Graph Integration"
        Render["render"]
        GridParent["GridParent"]
        DNode["DistributedNode<br/>Avatar"]
        
        Render --> GridParent
        GridParent --> DNode
    end
    
    subgraph "Position Synchronization"
        setPos["setPos(x,y,z)"]
        d_setPos["d_setPos(x,y,z)"]
        b_setPos["b_setPos(x,y,z)"]
        
        b_setPos --> setPos
        b_setPos --> d_setPos
    end
```

**DistributedNode Architecture**

### Position/Rotation Methods

`DistributedNode` provides synchronized position methods [direct/src/distributed/DistributedNode.py:119-172]():

| Method Pattern | Local | Network | Description |
|---------------|-------|---------|-------------|
| `setPos(x,y,z)` | Yes | No | Local scene graph only |
| `d_setPos(x,y,z)` | No | Yes | Send update to network |
| `b_setPos(x,y,z)` | Yes | Yes | Both local and network |

Same pattern exists for: `setX`, `setY`, `setZ`, `setH`, `setP`, `setR`, `setHpr`, `setPosHpr`, `setXY`, `setXYH`, `setXYZH`

### Grid Parenting

When a `DistributedNode` is located under a `DistributedCartesianGrid` parent, it uses a `GridParent` helper to manage scene graph parenting within grid cells [direct/src/distributed/DistributedNode.py:41-60]():

```python
# When setLocation is called
def setLocation(self, parentId, zoneId, teleport=0):
    parentObj = self.cr.doId2do.get(parentId)
    if parentObj and parentObj.isGridParent():
        if not self.gridParent:
            self.gridParent = GridParent.GridParent(self)
        self.gridParent.setGridParent(parentObj, zoneId, teleport)
```

Sources: [direct/src/distributed/DistributedNode.py:8-172](), [direct/src/distributed/DistributedNodeAI.py:6-143]()

## Cartesian Grid System

The `DistributedCartesianGrid` provides spatial partitioning for large game areas. The grid divides 2D space into cells, with each cell corresponding to a zone ID.

```mermaid
graph TB
    subgraph "Grid Structure"
        Grid["DistributedCartesianGrid<br/>doId=100001<br/>startingZone=4000<br/>gridSize=4<br/>cellWidth=100"]
        
        Z4000["Zone 4000<br/>(0,0)"]
        Z4001["Zone 4001<br/>(1,0)"]
        Z4002["Zone 4002<br/>(2,0)"]
        Z4003["Zone 4003<br/>(3,0)"]
        Z4004["Zone 4004<br/>(0,1)"]
        Z4008["Zone 4008<br/>(0,2)"]
        Z4012["Zone 4012<br/>(0,3)"]
        
        Grid --> Z4000
        Grid --> Z4001
        Grid --> Z4002
        Grid --> Z4003
        Grid --> Z4004
        Grid --> Z4008
        Grid --> Z4012
    end
    
    subgraph "Zone Calculation"
        PosInput["Avatar Position<br/>(150, 250)"]
        CalcCol["col = (x + dx) / cellWidth<br/>col = (150 + 200) / 100 = 3"]
        CalcRow["row = (y + dx) / cellWidth<br/>row = (250 + 200) / 100 = 4"]
        CalcZone["zoneId = startingZone + (row * gridSize) + col<br/>zoneId = 4000 + (4 * 4) + 3 = 4019"]
        
        PosInput --> CalcCol
        PosInput --> CalcRow
        CalcCol --> CalcZone
        CalcRow --> CalcZone
    end
```

**Cartesian Grid Zone Layout**

### Grid Configuration

Grids are configured via the `setParentingRules` method [direct/src/distributed/DistributedCartesianGrid.py:61-76]():

```python
# Format: "startingZone:gridSize:viewingRadius"
rule = "4000:10:2"  # Start at zone 4000, 10x10 grid, view radius 2 cells

# Grid parameters
startingZone = 4000      # First zone ID
gridSize = 10            # 10x10 grid = 100 zones (4000-4099)
cellWidth = 100.0        # Each cell is 100 units wide
viewingRadius = 2        # Client sees 2 cells in each direction
```

### Position to Zone Conversion

The `getZoneFromXYZ` method converts 3D position to zone ID [direct/src/distributed/CartesianGridBase.py:21-35]():

```python
def getZoneFromXYZ(self, pos):
    # Offset to make coordinates positive
    dx = self.cellWidth * self.gridSize * 0.5
    x = pos[0] + dx
    y = pos[1] + dx
    
    # Calculate grid cell
    col = x // self.cellWidth
    row = y // self.cellWidth
    
    # Calculate zone ID
    zoneId = int(self.startingZone + ((row * self.gridSize) + col))
    return zoneId
```

### Visibility Processing

The grid automatically manages client interest as avatars move [direct/src/distributed/DistributedCartesianGrid.py:162-236]():

```python
def processVisibility(self, task):
    # Get avatar position relative to grid
    pos = self.visAvatar.getPos(self)
    
    # Calculate current zone
    zoneId = self.getZoneFromXYZ(pos)
    
    # If zone changed
    if zoneId != self.visZone:
        self.visZone = zoneId
        
        # Alter interest to new zone
        self.cr.alterInterest(
            self.gridVisContext, 
            self.getDoId(), 
            self.visZone,
            event=self.uniqueName("visibility"))
```

**Grid Visibility Task**: The `processVisibility` task runs periodically, checking if avatar has moved to a new cell. When it has, interest is altered to the new zone [direct/src/distributed/DistributedCartesianGrid.py:162-236]().

Sources: [direct/src/distributed/DistributedCartesianGrid.py:24-276](), [direct/src/distributed/DistributedCartesianGridAI.py:7-143](), [direct/src/distributed/CartesianGridBase.py:4-126]()

## Object Caching

For performance, distributed objects can be cached when they leave interest rather than fully deleted. This speeds up re-entering the same zones.

```mermaid
graph LR
    subgraph "Object Lifecycle with Caching"
        Generated["Object Generated<br/>activeState=ESGenerated"]
        LeavingInterest["Leaving Interest"]
        CheckCache{"cacheable?"}
        Disable["disable()<br/>ESDisabled"]
        Cache["Add to CRCache<br/>FIFO queue"]
        Delete["delete()<br/>Destroy object"]
        
        Generated --> LeavingInterest
        LeavingInterest --> CheckCache
        CheckCache -->|"Yes"| Disable
        CheckCache -->|"No"| Disable
        Disable --> Cache
        Disable --> Delete
        Cache -->|"Cache full"| Delete
    end
    
    subgraph "Re-entering Interest"
        NeedObject["Need object doId=X"]
        CheckCached{"In cache?"}
        RetrieveCache["Retrieve from cache<br/>Skip generate"]
        GenerateNew["Generate new object"]
        
        NeedObject --> CheckCached
        CheckCached -->|"Yes"| RetrieveCache
        CheckCached -->|"No"| GenerateNew
    end
    
    Cache -.-> CheckCached
```

**Object Caching Flow**

### CRCache Implementation

The `CRCache` class maintains a FIFO cache of disabled objects [direct/src/distributed/CRCache.py:9-141]():

```python
class CRCache:
    def __init__(self, maxCacheItems=10):
        self.maxCacheItems = maxCacheItems
        self.dict = {}   # doId -> DistributedObject
        self.fifo = []   # List of objects in cache order
```

**Caching an object** [direct/src/distributed/CRCache.py:57-91]():
```python
def cache(self, distObj):
    doId = distObj.getDoId()
    
    # Call disable
    distObj.disableAndAnnounce()
    
    # Add to cache
    self.fifo.append(distObj)
    self.dict[doId] = distObj
    
    # Evict oldest if full
    if len(self.fifo) > self.maxCacheItems:
        oldestDistObj = self.fifo.pop(0)
        del self.dict[oldestDistObj.getDoId()]
        oldestDistObj.deleteOrDelay()
```

**Retrieving from cache** [direct/src/distributed/CRCache.py:93-106]():
```python
def retrieve(self, doId):
    if doId in self.dict:
        distObj = self.dict[doId]
        del self.dict[doId]
        self.fifo.remove(distObj)
        return distObj
    return None
```

### Marking Objects Cacheable

Objects opt-in to caching [direct/src/distributed/DistributedObject.py:179-184]():

```python
def __init__(self, cr):
    # Most objects are not cached by default
    self.setCacheable(0)

# To enable caching in a derived class
def __init__(self, cr):
    DistributedObject.__init__(self, cr)
    self.setCacheable(1)  # Enable caching for this object type
```

Sources: [direct/src/distributed/CRCache.py:9-141](), [direct/src/distributed/DistributedObject.py:52-184]()

## Barriers and Synchronization

Barriers coordinate multiple clients reaching the same state before proceeding. The AI waits for multiple avatars to signal readiness before triggering an event.

```mermaid
sequenceDiagram
    participant AI as DistributedObjectAI
    participant Client1 as Client 1
    participant Client2 as Client 2
    participant Barrier as Barrier Object
    
    AI->>Barrier: beginBarrier("minigame-start", [avId1, avId2], timeout=10)
    Barrier->>Barrier: context = 42
    AI->>Client1: setBarrierData([(42, "minigame-start", [avId1, avId2])])
    AI->>Client2: setBarrierData([(42, "minigame-start", [avId1, avId2])])
    
    Note over Client1: Client 1 loads minigame
    Client1->>AI: setBarrierReady(42)
    Barrier->>Barrier: Mark avId1 ready
    
    Note over Client2: Client 2 loads minigame
    Client2->>AI: setBarrierReady(42)
    Barrier->>Barrier: Mark avId2 ready
    
    Barrier->>AI: All ready! Callback([avId1, avId2])
    AI->>AI: Start minigame
```

**Barrier Synchronization Sequence**

### AI Barrier Creation

The AI creates a barrier and waits for clients [direct/src/distributed/DistributedObjectAI.py:484-512]():

```python
def beginBarrier(self, name, avIds, timeout, callback):
    """Wait for multiple avatars to signal ready"""
    context = self.__nextBarrierContext
    self.__nextBarrierContext = (self.__nextBarrierContext + 1) & 0xffff
    
    barrier = Barrier.Barrier(
        name, self.uniqueName(name), avIds, timeout,
        doneFunc=PythonUtil.Functor(
            self.__barrierCallback, context, callback))
    
    self.__barriers[context] = barrier
    
    # Send context to clients
    self.sendUpdate("setBarrierData", [self.getBarrierData()])
    
    return context
```

### Client Barrier Response

Clients receive barrier data and signal when ready [direct/src/distributed/DistributedObject.py:431-450]():

```python
def setBarrierData(self, data):
    """Receive barrier info from AI"""
    for context, name, avIds in data:
        for avId in avIds:
            if self.cr.isLocalId(avId):
                # This barrier includes local avatar
                self.__barrierContext = (context, name)
                return

def doneBarrier(self, name=None):
    """Signal ready to AI"""
    if self.__barrierContext is not None:
        context, aiName = self.__barrierContext
        if name is None or name == aiName:
            self.sendUpdate("setBarrierReady", [context])
            self.__barrierContext = None
```

### AI Barrier Completion

When all avatars signal ready (or timeout occurs), AI receives callback [direct/src/distributed/DistributedObjectAI.py:533-544]():

```python
def setBarrierReady(self, context):
    """Client signals ready"""
    avId = self.air.getAvatarIdFromSender()
    barrier = self.__barriers.get(context)
    if barrier:
        barrier.clear(avId)  # Mark this avatar ready

def __barrierCallback(self, context, callback, avIds):
    """All ready or timeout"""
    barrier = self.__barriers.get(context)
    if barrier:
        barrier.cleanup()
        del self.__barriers[context]
        callback(avIds)  # Trigger completion callback
```

Sources: [direct/src/distributed/DistributedObjectAI.py:484-555](), [direct/src/distributed/DistributedObject.py:431-475]()

## Collection Management

The `DoCollectionManager` maintains repository tables for fast lookup of distributed objects [direct/src/distributed/DoCollectionManager.py:9-477]():

### Core Tables

```python
# Main object storage
self.doId2do = {}              # doId -> DistributedObject
self.doId2ownerView = {}       # doId -> OwnerView objects (if supported)
self._doHierarchy = DoHierarchy.DoHierarchy()  # Parent/zone hierarchy
```

### Key Methods

**Add object to tables** [direct/src/distributed/DoCollectionManager.py:370-396]():
```python
def addDOToTables(self, do, location=None, ownerView=False):
    doId = do.doId
    
    # Add to main table
    self.doId2do[doId] = do
    
    # Store location in hierarchy
    if location and self.isValidLocationTuple(location):
        self.storeObjectLocation(do, location[0], location[1])
```

**Query objects by location** [direct/src/distributed/DoCollectionManager.py:194-213]():
```python
def getDoList(self, parentId, zoneId=None, classType=None):
    """Get all objects in a zone, optionally filtered by type"""
    doIds = self.getDoIdList(parentId, zoneId, classType)
    return [self.doId2do.get(i) for i in doIds]
```

**Find objects** [direct/src/distributed/DoCollectionManager.py:84-100]():
```python
def doFindAllOfType(self, query):
    """Find all objects matching a type string"""
    matches = []
    for value in self.doId2do.values():
        if query in str(value.__class__):
            matches.append(value)
    return matches, len(matches)
```

Sources: [direct/src/distributed/DoCollectionManager.py:9-477]()

## Message Sending and Field Updates

Distributed objects synchronize state by sending field updates over the network.

### Client Sending Updates

```python
# Send field update to server
obj.sendUpdate("setName", ["NewName"])

# Internally calls
dg = self.dclass.clientFormatUpdate("setName", self.doId, ["NewName"])
self.cr.send(dg)
```

### Server Sending Updates

```python
# Broadcast to all clients in zone
obj.sendUpdate("setHealth", [100])

# Send to specific avatar
obj.sendUpdateToAvatarId(avId, "setScore", [500])

# Send to specific channel
obj.sendUpdateToChannel(channelId, "setData", [data])
```

The `dclass` (distributed class definition from .dc files) defines which fields can be sent and how they are serialized [direct/src/distributed/DistributedObjectAI.py:331-361]().

Sources: [direct/src/distributed/DistributedObject.py:355-367](), [direct/src/distributed/DistributedObjectAI.py:331-361]()

## Data Caching Between Instantiations

`CRDataCache` stores arbitrary data for objects between delete/regenerate cycles [direct/src/distributed/CRDataCache.py:7-56]():

```python
# Store data before object deleted
obj.setCachedData("inventory", myInventoryData)

# Later, when object regenerated
if obj.hasCachedData("inventory"):
    myInventoryData = obj.getCachedData("inventory")
```

The cache is limited in size and evicts old data automatically. This is useful for preserving state like:
- UI preferences
- Temporary game state
- Client-side animations or effects

Sources: [direct/src/distributed/CRDataCache.py:7-79](), [direct/src/distributed/DistributedObject.py:150-177](), [direct/src/distributed/CachedDOData.py:1-30]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/ReleaseNotes
- panda/src/doc/eggSyntax.txt
- panda/src/egg/eggMesher.h
- panda/src/egg/eggMesherEdge.h
- panda/src/egg/eggMesherFanMaker.h
- panda/src/egg/eggMesherStrip.h
- panda/src/egg/eggTexture.cxx
- panda/src/egg/eggTexture.h
- panda/src/egg2pg/config_egg2pg.cxx
- panda/src/egg2pg/config_egg2pg.h
- panda/src/egg2pg/eggBinner.h
- panda/src/egg2pg/eggLoader.cxx
- panda/src/egg2pg/eggLoader.h
- panda/src/egg2pg/eggRenderState.h
- panda/src/egg2pg/eggSaver.cxx
- panda/src/egg2pg/eggSaver.h
- panda/src/gobj/config_gobj.cxx
- panda/src/gobj/config_gobj.h
- panda/src/gobj/geom.I
- panda/src/gobj/geom.cxx
- panda/src/gobj/geom.h
- panda/src/gobj/geomPrimitive.I
- panda/src/gobj/geomPrimitive.cxx
- panda/src/gobj/geomPrimitive.h
- panda/src/gobj/geomVertexArrayData.I
- panda/src/gobj/geomVertexArrayData.cxx
- panda/src/gobj/geomVertexArrayData.h
- panda/src/gobj/geomVertexData.I
- panda/src/gobj/geomVertexData.cxx
- panda/src/gobj/geomVertexData.h
- panda/src/gobj/texture.I
- panda/src/gobj/texture.cxx
- panda/src/gobj/texture.h
- panda/src/gobj/textureStage.I
- panda/src/gobj/textureStage.cxx
- panda/src/gobj/textureStage.h
- panda/src/gobj/vertexDataBuffer.I
- panda/src/gobj/vertexDataBuffer.cxx
- panda/src/gobj/vertexDataBuffer.h
- panda/src/grutil/multitexReducer.cxx
- panda/src/pgraphnodes/sceneGraphAnalyzer.I
- panda/src/pgraphnodes/sceneGraphAnalyzer.cxx
- panda/src/pgraphnodes/sceneGraphAnalyzer.h
- panda/src/pgraphnodes/shaderGenerator.cxx
- panda/src/pgraphnodes/shaderGenerator.h

</details>



Panda3D's asset management system provides mechanisms for loading, caching, and manipulating various types of assets, with a primary focus on textures. This page documents the architecture and usage of these systems, especially the TexturePool for efficient texture management.

## Overview of Asset Management in Panda3D

Asset management in Panda3D primarily centers around the loading and management of textures and their resources. The system is designed to efficiently handle texture loading, prevent duplicated resources, manage memory usage between RAM and VRAM, and provide configuration options for texture processing.

```mermaid
graph TD
    subgraph "Asset Management"
        A["TexturePool"] --- B["Texture Loading"]
        A --- C["Texture Caching"]
        A --- D["Memory Management"]
        A --- E["Texture Filters"]
        
        B --- B1["File Loading"]
        B --- B2["Format Conversion"]
        B --- B3["Mipmap Generation"]
        
        C --- C1["RAM Cache"]
        C --- C2["BamCache"]
        
        D --- D1["RAM Images"]
        D --- D2["GPU Resources"]
        
        E --- E1["Pre-load Filters"]
        E --- E2["Post-load Filters"]
    end
```

Sources: [panda/src/gobj/texturePool.h](), [panda/src/gobj/texture.h]()

## Texture Management Architecture

The texture management system revolves around two key classes: the `TexturePool` singleton, which acts as a centralized registry for all loaded textures, and the `Texture` class, which represents individual texture objects.

```mermaid
classDiagram
    class TexturePool {
        -_textures: map
        -_filter_registry: vector
        +get_texture(filename)
        +load_texture(filename)
        +register_filter(filter)
        +garbage_collect()
    }
    
    class Texture {
        -_ram_image: data
        -_fullpath: Filename
        +read(filename)
        +load(PNMImage)
        +compress_ram_image()
        +get_ram_image()
    }
    
    class TexturePoolFilter {
        +pre_load(filename)
        +post_load(texture)
    }
    
    class TextureContext {
        -_texture
        -_gsg
    }
    
    class LoaderOptions {
        +texture_flags
        +auto_texture_scale
    }
    
    TexturePool --> "many" Texture : manages
    TexturePool --> "many" TexturePoolFilter : applies
    Texture --> "many" TextureContext : prepares for
    TexturePool ..> LoaderOptions : uses
```

Sources: [panda/src/gobj/texturePool.cxx](), [panda/src/gobj/texture.cxx](), [panda/src/gobj/texturePoolFilter.h]()

## Loading Textures

Textures are typically loaded through the `TexturePool`, which ensures efficient reuse of already-loaded textures and applies configured processing options.

### Loading Process

1. When a texture is requested via `TexturePool::load_texture()`, the system first checks if the texture is already loaded
2. If not, it applies any registered texture filters (pre-load)
3. Attempts to load from disk cache (BamCache)
4. If not cached, loads the texture from disk
5. Applies any post-load filters
6. Stores the texture in the pool
7. Optionally caches to disk for future use

### Key Loading Methods

| Method | Purpose |
|--------|---------|
| `TexturePool::get_texture()` | Returns a previously loaded texture, or nullptr if not loaded |
| `TexturePool::load_texture()` | Loads a texture from disk if not already loaded |
| `TexturePool::load_3d_texture()` | Loads a 3D texture or texture array |
| `TexturePool::load_cube_map()` | Loads a cube map texture |
| `Texture::read()` | Directly reads a texture from disk |
| `Texture::load()` | Loads a texture from a PNMImage or PfmFile |

Sources: [panda/src/gobj/texturePool.cxx:295-493](), [panda/src/gobj/texture.cxx:548-667]()

## Texture Caching and Memory Management

Panda3D's texture system provides sophisticated memory management, balancing between RAM storage and GPU memory usage.

### Memory Levels

```mermaid
graph TD
    A["Texture"] --- B["Disk"]
    A --- C["RAM Image"]
    A --- D["GPU Memory"]
    
    B --> |"TexturePool::load_texture()"| C
    C --> |"prepare()"| D
    D --> |"extract_texture_data()"| C
    
    subgraph "Memory Management"
        E["keep_ram_image"] --> C
        F["TextureContext"] --> D
    end
```

Sources: [panda/src/gobj/texture.cxx](), [panda/src/glstuff/glTextureContext_src.cxx]()

### Key Configuration Options

The `LoaderOptions` class provides configuration for how textures are loaded:

| Option | Description |
|--------|-------------|
| `TF_preload` | Keep the texture image in RAM after loading |
| `TF_preload_simple` | Generate a simplified version for quick display |
| `TF_generate_mipmaps` | Generate mipmaps for the texture |
| `TF_allow_compression` | Allow compression of the texture |
| `auto_texture_scale` | Control automatic texture rescaling |

Sources: [panda/src/putil/loaderOptions.h:40-51](), [panda/src/gobj/config_gobj.cxx:90-137]()

## Texture Formats and Compression

Panda3D supports various texture formats and compression methods:

### Supported Formats

- Image formats (PNG, JPEG, TGA, etc.) via PNMFileTypeRegistry
- Specialized texture formats:
  - `.txo`: Panda's native texture format
  - `.dds`: DirectDraw Surface format
  - `.ktx`: Khronos Texture format

### Compression Options

Compression is controlled through `Texture::CompressionMode`:

| Mode | Description |
|------|-------------|
| `CM_default` | Use the config setting |
| `CM_off` | No compression |
| `CM_on` | Use whatever compression the driver supports |
| `CM_dxt1` through `CM_dxt5` | Specific DXT compression formats |
| `CM_etc1`, `CM_etc2` | ETC compression formats |

Sources: [panda/src/gobj/texture.h:202-225](), [panda/src/gobj/texture.cxx:936-970]()

## Texture Filtering System

Panda3D provides a texture filtering system that allows customizing the texture loading process through `TexturePoolFilter` plugins:

```mermaid
sequenceDiagram
    participant User
    participant TexturePool
    participant Filter
    participant Texture
    
    User->>TexturePool: load_texture(filename)
    TexturePool->>Filter: pre_load(filename)
    
    alt Filter provides texture
        Filter-->>TexturePool: return texture
    else Filter returns nullptr
        TexturePool->>Texture: load from disk
        Texture-->>TexturePool: return texture
        TexturePool->>Filter: post_load(texture)
        Filter-->>TexturePool: return modified texture
    end
    
    TexturePool-->>User: return texture
```

Filters can be implemented in both C++ and Python, providing great flexibility for customizing texture loading and processing.

Sources: [panda/src/gobj/texturePoolFilter.h](), [panda/src/gobj/texturePool.cxx:73-134](), [panda/src/gobj/pythonTexturePoolFilter.h]()

## Configuration Options

Panda3D's texture system is highly configurable through various configuration variables:

| Config Variable | Purpose |
|-----------------|---------|
| `textures-power-2` | Control automatic scaling to power-of-2 dimensions |
| `textures-square` | Control automatic scaling to square dimensions |
| `max-texture-dimension` | Limit maximum texture size |
| `texture-scale` | Global scale factor for textures |
| `keep-texture-ram` | Control whether textures are kept in RAM after upload |
| `driver-compress-textures` | Use graphics driver for compression |
| `driver-generate-mipmaps` | Use hardware for mipmap generation |
| `async-load-delay` | Control asynchronous loading timing |

Sources: [panda/src/gobj/config_gobj.cxx:80-93](), [panda/src/gobj/config_gobj.h:33-91]()

## Advanced Features

### Asynchronous Texture Loading

Panda3D supports asynchronous texture loading to prevent frame rate hitches:

```cpp
// Request asynchronous loading of a texture
PT(AsyncFuture) future = texture->async_ensure_ram_image();

// Later, check if it's done
if (future->done()) {
    // Texture is ready to use
}
```

Sources: [panda/src/gobj/texture.cxx:1035-1088]()

### Special Texture Generation

Panda3D provides built-in methods to generate special purpose textures:

| Method | Purpose |
|--------|---------|
| `generate_normalization_cube_map()` | Creates a cube map for normal mapping |
| `generate_alpha_scale_map()` | Creates a 1D alpha gradient texture |

Sources: [panda/src/gobj/texture.cxx:425-547]()

## Best Practices

1. **Use TexturePool**: Always load textures through the TexturePool to take advantage of caching and reuse

2. **Configure Properly**: Set appropriate options for mipmaps, compression, and RAM retention based on your needs

3. **Memory Management**: 
   - Use `keep_ram_image(false)` for most textures unless you need to frequently access the image data
   - For very large textures, consider asynchronous loading

4. **Format Selection**:
   - Use compression for most game textures
   - Use uncompressed formats for UI elements where quality is critical
   - Consider using `.txo` format for pre-processed textures

5. **Custom Filtering**: Implement TexturePoolFilters for special processing needs like:
   - Texture atlasing
   - Runtime format conversion
   - Special effects applied to all loaded textures

Sources: [panda/src/gobj/texture.h](), [panda/src/gobj/texturePool.h]()

## Common Pitfalls and Solutions

| Problem | Solution |
|---------|----------|
| High memory usage | Use `texture->clear_ram_image()` after preparation to free RAM |
| Slow texture loading | Use asynchronous loading with `async_ensure_ram_image()` |
| Texture quality issues | Disable compression for critical textures or UI elements |
| Missing mipmaps | Ensure `TF_generate_mipmaps` flag is set in LoaderOptions |
| Duplicate textures | Always load through TexturePool, not directly via Texture::read() |

Sources: [panda/src/gobj/texture.cxx](), [panda/src/gobj/texturePool.cxx]()

## Integration with Other Systems

The asset management system, especially texture management, interfaces with several other Panda3D systems:

1. **Graphics Pipeline**: TextureContext connects textures to graphics hardware
2. **Scene Graph**: NodePath and related classes use textures for rendering
3. **Model Loading**: Model loaders automatically load and associate textures
4. **Virtual File System**: Used for searching and loading texture files

Understanding these connections is important for efficient asset management in complex applications.

Sources: [panda/src/glstuff/glTextureContext_src.h](), [panda/src/gobj/texture.cxx]()

---

# Page: Model Loading and Egg Format

# Model Loading and Saving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/ReleaseNotes
- panda/src/doc/eggSyntax.txt
- panda/src/egg/eggMesher.h
- panda/src/egg/eggMesherEdge.h
- panda/src/egg/eggMesherFanMaker.h
- panda/src/egg/eggMesherStrip.h
- panda/src/egg/eggTexture.cxx
- panda/src/egg/eggTexture.h
- panda/src/egg2pg/config_egg2pg.cxx
- panda/src/egg2pg/config_egg2pg.h
- panda/src/egg2pg/eggBinner.h
- panda/src/egg2pg/eggLoader.cxx
- panda/src/egg2pg/eggLoader.h
- panda/src/egg2pg/eggRenderState.h
- panda/src/egg2pg/eggSaver.cxx
- panda/src/egg2pg/eggSaver.h
- panda/src/gobj/textureStage.I
- panda/src/gobj/textureStage.cxx
- panda/src/gobj/textureStage.h
- panda/src/grutil/multitexReducer.cxx
- panda/src/pgraphnodes/shaderGenerator.cxx
- panda/src/pgraphnodes/shaderGenerator.h

</details>



This page documents Panda3D's systems for loading 3D models into the scene graph and saving them back to disk. Panda3D primarily uses its native Egg format for model interchange, though it supports other formats through converters. For information on texture management specifically, see [Texture Management](#6.2).

## Model Format Support

Panda3D supports several model file formats, with the primary ones being:

1. **Egg (.egg)** - Panda3D's native ASCII format
2. **Binary Egg (.bam)** - Compiled binary version of Egg files
3. **External formats** - Through converters (like FBX, OBJ, etc.)

```mermaid
graph LR
    A["External Model Formats<br/>(.fbx, .obj, .dae, etc.)"] --> |"External Converters"| B["Egg Format<br/>(.egg)"]
    B --> |"EggLoader"| C["Panda3D Scene Graph"]
    C --> |"EggSaver"| B
    B --> |"Compiler"| D["Binary Egg Format<br/>(.bam)"]
    D --> |"BAM Loader"| C
```

Sources: [panda/src/egg2pg/eggLoader.cxx:139-166](), [panda/src/egg2pg/eggSaver.cxx:82-91]()

## The Loading Pipeline

The model loading process in Panda3D involves several components working together to convert file data into scene graph objects:

```mermaid
graph TD
    A["loader.loadModel()"] --> B["EggData"]
    B --> C["EggLoader.build_graph()"]
    
    C --> D["load_textures()"]
    C --> E["separate_switches()"]
    C --> F["make_node() for each EggNode"]
    
    F --> G["make_polyset() for geometry"]
    F --> H["make_node() for groups"]
    F --> I["make_nurbs_curve() for NURBS"]
    
    G --> J["make_vertex_data()"]
    G --> K["make_primitive()"]
    
    D --> L["TexturePool"]
    J --> M["GeomVertexData"]
    K --> N["GeomPrimitive"]
    
    M --> O["GeomNode"]
    N --> O
    O --> P["Final PandaNode in Scene Graph"]
```

Sources: [panda/src/egg2pg/eggLoader.cxx:166-219](), [panda/src/egg2pg/eggLoader.cxx:302-468]()

## Internal Structure of Egg Format

The Egg format represents 3D data hierarchically, with various node types for different components of a model:

```mermaid
graph TD
    A["EggData"] --> B["EggGroupNode"]
    B --> C["EggGroup<br/>(transforms, joints)"]
    B --> D["EggVertexPool<br/>(vertex data)"]
    B --> E["EggBin<br/>(primitive groups)"]
    
    E --> F["EggPrimitive"]
    F --> G["EggPolygon<br/>(triangles, quads)"]
    F --> H["EggPatch<br/>(NURBS patches)"]
    F --> I["EggPoint<br/>(particles)"]
    F --> J["EggLine<br/>(curves)"]
    
    C --> K["EggTable<br/>(animation data)"]
    C --> L["Collision Data"]
    
    B --> M["EggTexture<br/>(texture references)"]
    B --> N["EggMaterial<br/>(material properties)"]
```

Sources: [panda/src/egg2pg/eggLoader.cxx:17-101]()

## Loading Models

### API Overview

Loading models in Panda3D is typically done using the `loader.loadModel()` method, which handles the entire pipeline automatically:

```python
# Basic model loading
model = loader.loadModel("models/mymodel.egg")
model.reparentTo(render)

# Loading with options
model = loader.loadModel("models/mymodel.egg", 
                         loaderOptions=LoaderOptions(loadTextures=True))
```

### The EggLoader Class

The `EggLoader` class is responsible for converting egg data into Panda3D scene graph nodes:

```mermaid
graph TD
    A["EggLoader"] --> B["build_graph()<br/>Main conversion method"]
    A --> C["load_textures()<br/>Loads and sets up textures"]
    A --> D["make_polyset()<br/>Converts primitives to geometry"]
    A --> E["make_node()<br/>Creates PandaNodes from EggNodes"]
    A --> F["make_primitive()<br/>Creates GeomPrimitives"]
    A --> G["make_vertex_data()<br/>Sets up vertex data"]
    A --> H["make_transform()<br/>Converts transforms"]
    A --> I["make_nurbs_curve()<br/>Handles NURBS geometry"]
```

Sources: [panda/src/egg2pg/eggLoader.cxx:166-219](), [panda/src/egg2pg/eggLoader.h:66-274]()

### Configuration Options

Several configuration variables control how models are loaded:

| Option | Description | Default |
|--------|-------------|---------|
| `egg-coordinate-system` | Which coordinate system to use | CS_default |
| `egg-ignore-mipmaps` | Ignore mipmap specifications | False |
| `egg-ignore-filters` | Ignore texture filter specifications | False |
| `egg-flatten` | Flatten model hierarchies after loading | True |
| `egg-flatten-radius` | Minimum cull radius for flattening | 0.0 |
| `egg-unify` | Combine Geoms when possible | True |
| `egg-combine-geoms` | Combine sibling GeomNodes | False |
| `egg-load-old-curves` | Load NURBS curves as NurbsCurve instead of RopeNode | True |
| `egg-suppress-hidden` | Don't create hidden objects at all | False |
| `egg-max-vertices` | Maximum vertices in a GeomVertexData | 65534 |
| `egg-max-indices` | Maximum indices in a GeomPrimitive | 65535 |

Sources: [panda/src/egg2pg/config_egg2pg.cxx:30-57](), [panda/src/egg2pg/config_egg2pg.h:31-57]()

## Texture Handling in Models

When loading models, the texture properties defined in the Egg file are converted to corresponding Panda3D texture attributes.

### Texture Stages and Modes

TextureStages define how multiple textures interact in multitexturing:

```mermaid
graph LR
    A["EggTexture"] --> B["TextureStage"]
    B --> |"Mode"| C["M_modulate<br/>M_decal<br/>M_blend<br/>M_replace<br/>M_add<br/>M_normal<br/>M_height<br/>M_normal_gloss<br/>etc."]
    
    A --> D["Texture Settings"]
    D --> E["wrap_mode<br/>filter_mode<br/>compression<br/>format<br/>etc."]
    
    E --> F["SamplerState"]
    
    A --> G["RenderState"]
    B --> G
    F --> G
```

The different texture modes determine how textures are combined:

| Mode | Description |
|------|-------------|
| `M_modulate` | Multiplies the texture with the underlying color |
| `M_decal` | Overlays the texture on top, respecting alpha |
| `M_blend` | Uses texture to blend between a primary color and underlying color |
| `M_replace` | Completely replaces underlying color with texture |
| `M_add` | Adds the texture color to the underlying color |
| `M_normal` | Treats texture as normal map (shader-based only) |
| `M_height` | Treats texture as height map (shader-based only) |
| `M_normal_gloss` | Combined normal map and gloss map (shader-based only) |

Sources: [panda/src/gobj/textureStage.h:43-68](), [panda/src/egg/eggTexture.cxx:876-918]()

### Converting Egg Texture Properties

The `EggLoader::load_texture()` method converts Egg texture attributes to Panda3D texture attributes:

```mermaid
graph TD
    A["EggLoader.load_texture()"] --> B["Analyze texture format"]
    B --> C["Set wrap modes"]
    C --> D["Set filter modes"]
    D --> E["Set compression mode"]
    E --> F["Create TextureStage"]
    F --> G["Set combiners and modes"]
    G --> H["Return TextureDef"]
```

Sources: [panda/src/egg2pg/eggLoader.cxx:878-1240](), [panda/src/egg/eggTexture.h:172-301]()

## Saving Models

Panda3D provides the `EggSaver` class to convert scene graph nodes back to Egg format.

### EggSaver Process

```mermaid
graph TD
    A["EggSaver"] --> B["add_node()<br/>Entry point"]
    B --> C["convert_node()<br/>Converts nodes recursively"]
    
    C --> D["convert_geom_node()<br/>Converts geometry"]
    C --> E["convert_lod_node()<br/>Converts LOD nodes"]
    C --> F["convert_sequence_node()<br/>Converts sequences"]
    C --> G["convert_switch_node()<br/>Converts switches"]
    C --> H["convert_collision_node()<br/>Converts collision geometry"]
    C --> I["convert_character_node()<br/>Converts character/skeletal models"]
    
    D --> J["convert_primitive()<br/>Converts individual geometry primitives"]
    
    J --> K["EggData object"]
```

Sources: [panda/src/egg2pg/eggSaver.cxx:82-128](), [panda/src/egg2pg/eggSaver.h:53-109]()

### Usage Example

```python
# Create an EggSaver and save a model
from panda3d.egg import EggData, EggSaver

egg_data = EggData()
saver = EggSaver(egg_data)
saver.add_node(model_node)  # Add the model to be saved

# Write the egg file
egg_data.write_egg("output.egg")
```

### Limitations

- Not all Panda3D features can be fully represented in the Egg format
- Complex shader effects may not be preserved
- Animation data has limited compatibility with some external formats
- Custom node types may not be properly preserved

## Model Optimization During Loading

Panda3D can automatically optimize models during the loading process:

| Optimization | Description | Config Variable |
|--------------|-------------|-----------------|
| Flattening | Combines nodes to reduce draw calls | `egg-flatten` |
| Vertex Unification | Combines identical vertices | `egg-unify` |
| Geom Combining | Merges Geoms with the same state | `egg-combine-geoms` |
| Rigid Geometry | Separates static parts from animated parts | `egg-rigid-geometry` |

Sources: [panda/src/egg2pg/config_egg2pg.cxx:44-83]()

## Advanced: MultitexReducer

For platforms with limited multitexturing support, Panda3D provides the `MultitexReducer` class that can bake multiple textures into a single texture:

```mermaid
graph TD
    A["MultitexReducer"] --> B["scan()<br/>Analyzes multitextured models"]
    B --> C["flatten()<br/>Bakes textures together"]
    C --> D["render_part()<br/>Renders each texture to a buffer"]
    D --> E["apply_texture()<br/>Applies combined texture"]
```

Sources: [panda/src/grutil/multitexReducer.cxx:46-58](), [panda/src/grutil/multitexReducer.h:35-44]()

---

# Page: Texture Management

# Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- panda/src/gobj/config_gobj.cxx
- panda/src/gobj/config_gobj.h
- panda/src/gobj/geom.I
- panda/src/gobj/geom.cxx
- panda/src/gobj/geom.h
- panda/src/gobj/geomPrimitive.I
- panda/src/gobj/geomPrimitive.cxx
- panda/src/gobj/geomPrimitive.h
- panda/src/gobj/geomVertexArrayData.I
- panda/src/gobj/geomVertexArrayData.cxx
- panda/src/gobj/geomVertexArrayData.h
- panda/src/gobj/geomVertexData.I
- panda/src/gobj/geomVertexData.cxx
- panda/src/gobj/geomVertexData.h
- panda/src/gobj/texture.I
- panda/src/gobj/texture.cxx
- panda/src/gobj/texture.h
- panda/src/gobj/vertexDataBuffer.I
- panda/src/gobj/vertexDataBuffer.cxx
- panda/src/gobj/vertexDataBuffer.h
- panda/src/pgraphnodes/sceneGraphAnalyzer.I
- panda/src/pgraphnodes/sceneGraphAnalyzer.cxx
- panda/src/pgraphnodes/sceneGraphAnalyzer.h

</details>



This document covers Panda3D's texture management system, which handles loading, caching, and processing of texture images used throughout the rendering pipeline. It explains how textures are represented in memory, how they're loaded from disk, and how they're prepared for rendering on the GPU.

For information about using textures with shaders, see [Shader Generation](#3.5).

## System Overview

The texture management system in Panda3D consists of several key components working together:

```mermaid
graph TD
    A["TexturePool"] -->|"manages"| B["Texture"]
    B -->|"prepared by"| C["TextureContext"]
    A -->|"uses"| D["TexturePoolFilter"]
    B -->|"stores"| E["RAM Image"]
    C -->|"stores"| F["GPU Memory"]
    G["Application"] -->|"requests"| A
    H["BamCache"] ----->|"caches"| B
```

The `TexturePool` serves as the central registry for all textures, preventing duplicate loading of the same texture file. The actual texture data is represented by the `Texture` class, which can store the image data in system RAM and on the GPU (through `TextureContext`).

Sources: [panda/src/gobj/texturePool.h:37-240](), [panda/src/gobj/texture.h:73-109]()

## Texture Class

The `Texture` class is the core representation of a texture in Panda3D. It manages the texture's properties and image data.

```mermaid
classDiagram
    class Texture {
        +string name
        +TextureType texture_type
        +Format format
        +ComponentType component_type
        +int x_size, y_size, z_size
        +load(filename)
        +read(stream)
        +set_ram_image(data)
        +get_ram_image()
        +prepare(GSG)
    }
    
    class TextureType {
        TT_1d_texture
        TT_2d_texture
        TT_3d_texture
        TT_2d_texture_array
        TT_cube_map
        TT_buffer_texture
    }
    
    class Format {
        F_rgba
        F_rgb
        F_alpha
        F_depth_component
        F_depth_stencil
        etc...
    }
    
    Texture --> TextureType
    Texture --> Format
```

The `Texture` class supports multiple texture types (1D, 2D, 3D, cube maps), formats (RGB, RGBA, depth), and component types (byte, float, half-float).

Sources: [panda/src/gobj/texture.h:73-243](), [panda/src/gobj/texture.I:25-44]()

### Setting Up Textures

To create a texture, you first need to set up its dimensions and format using one of these methods:

```
setup_texture(texture_type, x_size, y_size, z_size, component_type, format)
setup_1d_texture(x_size, component_type, format)
setup_2d_texture(x_size, y_size, component_type, format)
setup_3d_texture(x_size, y_size, z_size, component_type, format)
setup_cube_map(size, component_type, format)
```

Each method configures the texture for a specific use case.

Sources: [panda/src/gobj/texture.I:51-216]()

### Loading Texture Data

After setting up a texture, you can load its data from various sources:

- Images files: `read()` or `load()`
- PNM/PFM image objects: `load(pnmimage)` or `load(pfm)`
- Raw memory: `set_ram_image()`
- TXO files (Panda's texture format): `read_txo()`
- DDS or KTX files: `read_dds()` or `read_ktx()`

Sources: [panda/src/gobj/texture.cxx:552-970]()

## TexturePool

The `TexturePool` is a singleton that manages all textures in the engine. It provides several key functions:

```mermaid
graph TD
    A["TexturePool::load_texture(filename)"] -->|"lookup"| B{"In Cache?"}
    B -->|"Yes"| C["Return Cached Texture"]
    B -->|"No"| D["Apply Pre-load Filters"]
    D -->|"Check BamCache"| E{"In BamCache?"}
    E -->|"Yes"| F["Load from Cache"]
    E -->|"No"| G["Load from Disk"]
    G --> H["Apply Post-load Filters"]
    H --> I["Add to Cache"]
    F --> I
    I --> J["Return New Texture"]
```

Key methods include:

- `load_texture(filename)`: Loads and caches a texture from disk
- `get_texture(filename)`: Returns a previously loaded texture
- `has_texture(filename)`: Checks if a texture is already loaded
- `add_texture(texture)`: Adds a texture to the pool manually
- `release_texture(texture)`: Removes a texture from the pool
- `garbage_collect()`: Releases textures not used outside the pool

Sources: [panda/src/gobj/texturePool.cxx:39-493](), [panda/src/gobj/texturePool.I:19-143]()

### Texture Loading Options

When loading textures, you can specify various options through the `LoaderOptions` class:

| Option | Description |
|--------|-------------|
| `TF_preload` | Keep the texture in RAM after loading |
| `TF_preload_simple` | Generate a simplified RAM image |
| `TF_generate_mipmaps` | Automatically generate mipmaps |
| `TF_allow_compression` | Allow compression of the texture |
| `TF_force_srgb` | Force sRGB format for the texture |
| `TF_no_filters` | Bypass texture pool filters |

Source: [panda/src/putil/loaderOptions.h:40-51]()

### Texture Pool Filters

The TexturePool can use filters to transform textures during loading:

```mermaid
graph TD
    A["TexturePoolFilter"] -->|"hook"| B["pre_load()"]
    A -->|"hook"| C["post_load()"]
    B -->|"called before"| D["Texture Loading"]
    C -->|"called after"| D
    E["PythonTexturePoolFilter"] -->|"extends"| A
```

Filters can be used to:
- Pre-process textures before loading
- Substitute alternative textures
- Post-process textures after loading
- Implement texture atlasing or other optimizations

Sources: [panda/src/gobj/texturePoolFilter.h:24-84](), [panda/src/gobj/texturePool.cxx:75-134]()

## Memory Management

Texture data can exist in multiple places:

1. **System RAM**: The texture's RAM image
2. **GPU Memory**: Managed through TextureContext
3. **Disk Cache**: Through BamCache

### RAM Image Management

The RAM image is controlled by several settings:

- `keep_ram_image`: Whether to keep the RAM copy after uploading to GPU
- `ram_image_compression`: Compression format of the RAM image
- `has_ram_image()`: Checks if the RAM image is present
- `clear_ram_image()`: Releases the RAM image

By default, RAM images are discarded after uploading to the GPU to save memory, but this can be changed:

```python
# Keep RAM image for this specific texture
texture.set_keep_ram_image(True)

# Or globally for all textures
load_prc_file_data("", "keep-texture-ram true")
```

Sources: [panda/src/gobj/texture.h:439-476](), [panda/src/gobj/config_gobj.cxx:113-120]()

### GPU Memory Management

Textures are prepared for the GPU through `TextureContext`:

```mermaid
graph TD
    A["Texture"] -->|"prepare()"| B["PreparedGraphicsObjects"]
    B -->|"prepares"| C["TextureContext"]
    C -->|"holds"| D["GPU Resources"]
    D -->|"OpenGL"| E["Texture IDs"]
    D -->|"DirectX"| F["Texture Resources"]
    G["GSG"] -->|"uses"| C
```

The `TextureContext` manages:
- GPU texture objects (IDs in OpenGL, resources in DirectX)
- Texture uploads to the GPU
- Memory barriers for modern graphics APIs
- PBO (Pixel Buffer Object) management for asynchronous transfers

Sources: [panda/src/glstuff/glTextureContext_src.h:25-128](), [panda/src/glstuff/glTextureContext_src.cxx:20-300]()

### Asynchronous Operations

Panda3D supports asynchronous texture operations:

```mermaid
sequenceDiagram
    participant App as Application
    participant Tex as Texture
    participant Task as AsyncTask
    
    App->>Tex: async_ensure_ram_image()
    Tex->>Task: Create load task
    Task-->>App: Return AsyncFuture
    App->>App: Continue execution
    Note over Task: Background thread
    Task->>Tex: Load image data
    Task->>App: Mark future complete
```

Use `async_ensure_ram_image()` to load texture data in background threads without blocking the main application.

Sources: [panda/src/gobj/texture.cxx:1034-1087](), [panda/src/gobj/config_gobj.cxx:368-383]()

## Texture Formats and Types

Panda3D supports a wide range of texture formats and types:

### Texture Types

| Type | Description |
|------|-------------|
| `TT_1d_texture` | One-dimensional texture |
| `TT_2d_texture` | Standard two-dimensional texture |
| `TT_3d_texture` | Three-dimensional volume texture |
| `TT_2d_texture_array` | Array of 2D textures |
| `TT_cube_map` | Cube map for environment mapping |
| `TT_buffer_texture` | Buffer texture for GPU data storage |

### Component Types

| Component Type | Description |
|----------------|-------------|
| `T_unsigned_byte` | Standard 8-bit per channel |
| `T_unsigned_short` | 16-bit per channel |
| `T_float` | 32-bit floating point |
| `T_half_float` | 16-bit floating point |
| `T_int` | 32-bit signed integer |

### Texture Formats

| Format | Description |
|--------|-------------|
| `F_rgb`, `F_rgba` | Standard color formats |
| `F_alpha`, `F_red`, `F_green`, `F_blue` | Single-channel formats |
| `F_luminance`, `F_luminance_alpha` | Grayscale formats |
| `F_depth_component` | Depth buffer format |
| `F_srgb`, `F_srgb_alpha` | sRGB color space formats |
| `F_r16`, `F_rg16`, `F_rgb16` | 16-bit per component formats |

Sources: [panda/src/gobj/texture.h:77-175]()

## Texture Operations

### Compression

Panda3D supports various compression methods for textures:

```mermaid
graph TD
    A["CompressionMode"] -->|"options"| B["CM_default"]
    A -->|"options"| C["CM_off"]
    A -->|"options"| D["CM_on"]
    A -->|"specific formats"| E["CM_dxt1"]
    A -->|"specific formats"| F["CM_dxt5"]
    A -->|"specific formats"| G["CM_etc1/2"]
    A -->|"specific formats"| H["CM_pvr1"]
```

Compression can be controlled in several ways:
- The global setting `compressed-textures`
- Per-texture using `set_compression()`
- The `TF_allow_compression` flag when loading
- The `driver_compress_textures` option (hardware vs. software)

Sources: [panda/src/gobj/texture.h:202-225](), [panda/src/gobj/config_gobj.cxx:122-133]()

### Mipmapping

Mipmaps are smaller versions of a texture used for performance and quality at distance. They can be:

1. **Loaded from disk**: Using `read_mipmaps=True`
2. **Generated in software**: Using `generate_ram_mipmap_images()`
3. **Generated in hardware**: Using `driver_generate_mipmaps`

Methods for working with mipmaps:
- `get_num_ram_mipmap_images()`: Returns the number of available mipmap levels
- `has_ram_mipmap_image(n)`: Checks if a specific mipmap level exists
- `get_ram_mipmap_image(n)`: Retrieves a specific mipmap level
- `generate_ram_mipmap_images()`: Creates all mipmap levels in RAM

Sources: [panda/src/gobj/texture.h:485-507](), [panda/src/gobj/config_gobj.cxx:135-139]()

## Configuration Options

Texture behavior can be controlled through configuration variables:

| Config Variable | Description |
|-----------------|-------------|
| `texture-scale` | Global scale factor for textures (e.g., 0.5 for half size) |
| `max-texture-dimension` | Maximum allowed texture dimensions |
| `keep-texture-ram` | Whether to keep RAM copies of textures |
| `driver-compress-textures` | Use driver or software compression |
| `driver-generate-mipmaps` | Use hardware for mipmap generation |
| `textures-power-2` | Force textures to power-of-2 dimensions (down/up/none) |
| `texture-quality-level` | Global quality setting (fastest/normal/best) |

Sources: [panda/src/gobj/config_gobj.cxx:80-139](), [panda/src/gobj/config_gobj.h:33-98]()

## Common Usage Patterns

### Basic Texture Loading

The most common way to load a texture is through the TexturePool:

```python
texture = loader.loadTexture("texture.png")  # This uses TexturePool internally
```

Or directly:

```python
from panda3d.core import TexturePool
texture = TexturePool.load_texture("texture.png")
```

### Creating Textures Procedurally

```python
from panda3d.core import Texture
texture = Texture("procedural")
texture.setup_2d_texture(256, 256, Texture.T_unsigned_byte, Texture.F_rgba)
ram_image = texture.modify_ram_image()
# Fill ram_image with texture data...
```

### Implementing a TexturePoolFilter

To process textures during loading, you can implement a TexturePoolFilter:

```python
class MyFilter:
    def pre_load(self, filename, alpha_filename, *args):
        # Return a texture or None
        return None
        
    def post_load(self, texture):
        # Process the texture after loading
        return texture

from panda3d.core import TexturePool
TexturePool.register_filter(MyFilter())
```

## Summary

Panda3D's texture management system provides a comprehensive set of tools for handling textures throughout the rendering pipeline. Key features include:

1. **Centralized caching** through TexturePool
2. **Flexible loading** from various file formats
3. **Memory management** for both system and GPU memory
4. **Format conversion** and **compression**
5. **Asynchronous operations** for background loading
6. **Extensibility** through TexturePoolFilters

Understanding these components allows developers to efficiently manage texture resources and optimize memory usage in their applications.

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/dist/FreezeTool.py
- direct/src/dist/_android.py
- direct/src/dist/commands.py
- direct/src/dist/installers.py
- direct/src/dist/pefile.py
- direct/src/dist/pfreeze.py
- dtool/src/dtoolutil/load_dso.cxx
- dtool/src/dtoolutil/load_dso.h
- makepanda/installer.nsi
- makepanda/installpanda.py
- makepanda/makepackage.py
- makepanda/makepanda.py
- makepanda/makepandacore.py
- makepanda/makewheel.py
- makepanda/pstats.desktop
- panda/src/android/PandaActivity.java
- panda/src/android/PythonActivity.java
- panda/src/android/android_native_app_glue.c
- panda/src/android/android_native_app_glue.h
- panda/src/android/config_android.cxx
- panda/src/android/config_android.h
- panda/src/android/jni_PandaActivity.cxx
- panda/src/android/p3android_composite1.cxx
- panda/src/express/zipArchive.cxx
- panda/src/express/zipArchive.h
- pandatool/src/deploy-stub/NativeInvocationHandler.java
- pandatool/src/deploy-stub/android_main.cxx
- pandatool/src/deploy-stub/android_support.cxx
- pandatool/src/deploy-stub/deploy-stub.c
- samples/asteroids/requirements.txt
- samples/asteroids/setup.py
- tests/build_samples.py
- tests/express/cert.pem
- tests/express/private.pem
- tests/express/test_zip.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py

</details>



This document explains how to package and distribute Panda3D applications to end-users across different platforms. It covers the tools and processes for converting your Python application into standalone executables or installable packages for Windows, macOS, Linux, and Android platforms.

For information about the build system used to build Panda3D itself, see [Build System](#2).

## Overview of the Deployment System

Panda3D's deployment system allows developers to package their applications for distribution to end-users. The system handles the complexities of:

1. **Freezing** - Converting Python modules into standalone executables
2. **Asset Management** - Packaging game assets along with code
3. **Platform-specific Packaging** - Creating platform-appropriate distributions
4. **Virtual File System Integration** - Allowing access to packaged assets

```mermaid
flowchart TD
    A["Setup.py Configuration"] --> B["build_apps Command"]
    B --> C["Freezing Python Code"]
    B --> D["Asset Collection"]
    B --> E["Dependency Resolution"]
    
    C --> F["Platform-specific Packaging"]
    D --> F
    E --> F
    
    F --> G1["Windows EXE/Installer"]
    F --> G2["macOS App Bundle"]
    F --> G3["Linux Package"]
    F --> G4["Android APK/AAB"]
    
    subgraph "Key Components"
        H1["FreezeTool"] --- C
        H2["deploy-stub"] --- C
        H3["VFSImporter"] --- D
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style F stroke-width:2px
```

Sources:
- [direct/src/dist/commands.py:284-636]()
- [direct/src/dist/FreezeTool.py:1-50]()

## Core Concepts

### The Freezing Process

"Freezing" is the process of converting Python modules into a form that can be packaged into a standalone executable. This process:

1. Analyzes module dependencies to determine what to include
2. Compiles Python modules to bytecode
3. Bundles the bytecode in a format that can be loaded at runtime
4. Generates a stub executable that acts as the entry point

```mermaid
flowchart TD
    A["Python Application"] --> B["Module Finder"]
    B --> C["Module Dependencies"]
    C --> D["FreezeTool"]
    
    D --> E["Generated Code"]
    D --> F["Frozen Modules"]
    
    E --> G["Compilation"]
    F --> G
    
    G --> H["Standalone Executable"]
    
    I["deploy-stub.c"] --> H
    
    subgraph "Additional Resources"
        J["Asset Files"]
        K["Python Runtime"]
        L["Panda3D Libraries"]
    end
    
    J --> H
    K --> H
    L --> H
```

Sources:
- [direct/src/dist/FreezeTool.py:754-815]()
- [pandatool/src/deploy-stub/deploy-stub.c:380-552]()

### Virtual File System and Module Importing

The deployed applications use Panda3D's virtual file system (VFS) to access files, which provides a unified interface across platforms and allows accessing files embedded in the application package.

```mermaid
flowchart TD
    A["Python Import System"] --> B["VFSImporter"]
    B --> C["Virtual File System"]
    
    C --> D["Regular Files"]
    C --> E["Embedded Files"]
    C --> F["Multifiles"]
    
    G["Application"] --> A
    
    H["Game Assets"] --> C
    I["Configuration Files"] --> C
    J["Python Modules"] --> C
    
    subgraph "Runtime Components"
        K["FileLoader"]
        L["StreamReader/Writer"]
        M["Path Resolution"]
    end
    
    C --> K
    K --> L
    C --> M
```

Sources:
- [direct/src/showbase/VFSImporter.py:1-30]()
- [direct/src/stdpy/file.py:1-25]()

## Setting Up Deployment

### Basic Setup with setup.py

To deploy a Panda3D application, you need to create a `setup.py` file that configures the deployment options:

```python
from setuptools import setup

setup(
    name="myapp",
    options = {
        'build_apps': {
            'include_patterns': [
                '**/*.png',
                '**/*.jpg',
                '**/*.egg',
            ],
            'gui_apps': {
                'myapp': 'main.py',
            },
            'plugins': [
                'pandagl',
                'p3openal_audio',
            ],
            'platforms': [
                'manylinux2014_x86_64',
                'macosx_10_9_x86_64',
                'win_amd64'
            ]
        }
    }
)
```

This basic configuration specifies:
- The application name and entry point
- Asset files to include
- Required Panda3D plugins
- Target platforms

Sources:
- [samples/asteroids/setup.py:1-23]()
- [direct/src/dist/commands.py:284-508]()

### Building and Distributing

To build your application and create distributable packages:

1. **Build the application**:
   ```
   python setup.py build_apps
   ```

2. **Create distributable packages**:
   ```
   python setup.py bdist_apps
   ```

These commands process your application according to the configuration in `setup.py`.

Sources:
- [direct/src/dist/commands.py:565-637]()
- [tests/build_samples.py:1-33]()

## Deployment Architecture

The deployment system consists of several key components that work together:

```mermaid
graph TD
    subgraph "Build and Packaging System"
        A["commands.py"] -->|extends| B["setuptools"]
        A -->|calls| C["FreezeTool"]
        A -->|uses| D["installers.py"]
        D -->|creates platform packages| D1["Windows NSIS"]
        D -->|creates platform packages| D2["macOS DMG"]
        D -->|creates platform packages| D3["Linux Tarball"]
        D -->|creates platform packages| D4["Android AAB"]
    end
    
    subgraph "Runtime Components"
        E["deploy-stub"] -->|loads| F["Frozen Modules"]
        E -->|initializes| G["Python Interpreter"]
        G -->|imports from| H["VFSImporter"]
        H -->|reads| I["Virtual File System"]
    end
    
    C -->|generates| F
    C -->|configures| E
    
    subgraph "Support Libraries"
        J["pefile.py"] -->|manipulates| K["Windows PE Files"]
        L["icon.py"] -->|creates| M["Application Icons"]
    end
    
    D -->|uses| J
    D -->|uses| L
```

Sources:
- [direct/src/dist/commands.py]()
- [direct/src/dist/FreezeTool.py]()
- [pandatool/src/deploy-stub/deploy-stub.c]()
- [direct/src/showbase/VFSImporter.py]()

## Configuration Options

The `build_apps` command offers many configuration options to customize your deployment:

| Option | Description |
|--------|-------------|
| `gui_apps` | Dictionary mapping app names to their main Python files for GUI applications |
| `console_apps` | Dictionary mapping app names to their main Python files for console applications |
| `include_patterns` | List of glob patterns for files to include in the distribution |
| `exclude_patterns` | List of glob patterns for files to exclude from the distribution |
| `include_modules` | Dictionary mapping app names to lists of Python modules to include |
| `exclude_modules` | Dictionary mapping app names to lists of Python modules to exclude |
| `platforms` | List of platforms to build for (e.g., 'manylinux2014_x86_64', 'win_amd64') |
| `plugins` | List of Panda3D plugins to include (e.g., 'pandagl', 'p3openal_audio') |
| `requirements_path` | Path to requirements.txt for dependencies |
| `use_optimized_wheels` | Whether to use optimized wheels for better performance |
| `log_filename` | Path to log file for the application |
| `icons` | Dictionary mapping app names to icon file paths |

Sources:
- [direct/src/dist/commands.py:284-354]()
- [direct/src/dist/commands.py:390-566]()

## Platform-Specific Features

### Windows Deployment

Windows deployment creates standalone `.exe` files and optionally NSIS installers. Special features include:

- PE file manipulation for icons and resources
- Support for GPU preferences (NVIDIA/AMD)
- DLL management

Sources:
- [direct/src/dist/commands.py:718-737]()
- [direct/src/dist/installers.py:79-199]()
- [direct/src/dist/pefile.py:1-35]()

### macOS Deployment

macOS deployment creates `.app` bundles with the proper structure:

- Generates Info.plist automatically
- Organizes files into Contents/MacOS, Contents/Resources, and Contents/Frameworks
- Creates application icons as .icns files

Sources:
- [direct/src/dist/commands.py:739-791]()
- [direct/src/dist/icon.py:146-272]()

### Linux Deployment

Linux deployment creates standalone executables or distributable archives:

- Supports various archive formats (tar.gz, tar.bz2, etc.)
- Preserves executable permissions

Sources:
- [direct/src/dist/installers.py:14-77]()

### Android Deployment

Android deployment creates APK or AAB files:

- Handles Android manifest generation
- Supports multiple ABIs (arm64-v8a, armeabi-v7a, etc.)
- Configures application properties

Sources:
- [direct/src/dist/commands.py:583-628]()
- [direct/src/dist/commands.py:793-890]()
- [direct/src/dist/_android.py:216-285]()

## Asset Management

Assets are a crucial part of any application. Panda3D's deployment system provides several ways to include and access assets:

### Including Assets

Assets are included using the `include_patterns` option, which accepts glob patterns:

```python
'include_patterns': [
    '**/*.png',
    '**/*.jpg',
    '**/*.egg',
    'models/**',
    'audio/**',
]
```

This tells the build system which files to include in the package.

Sources:
- [direct/src/dist/commands.py:308-310]()
- [samples/asteroids/setup.py:7-11]()

### Accessing Assets at Runtime

In a deployed application, assets are accessed through Panda3D's virtual file system:

```python
from direct.stdpy import file
from panda3d.core import Filename, VirtualFileSystem

# Load a texture
texture = loader.loadTexture("textures/mytexture.png")

# Open a config file
with file.open("config/settings.txt") as f:
    settings = f.read()
```

The virtual file system makes it transparent whether files are on disk or embedded in the application.

Sources:
- [direct/src/stdpy/file.py:21-100]()
- [direct/src/showbase/VFSImporter.py:42-105]()

## Advanced Topics

### Custom Module Freezing

You can customize how modules are frozen by using the include_modules and exclude_modules options:

```python
'include_modules': {
    'myapp': ['numpy', 'scipy.special'],
},
'exclude_modules': {
    'myapp': ['tkinter', 'unittest'],
}
```

This is useful for controlling exactly which Python modules are included in your application.

Sources:
- [direct/src/dist/FreezeTool.py:74-105]()
- [direct/src/dist/commands.py:437-446]()

### Dependency Management

The build system resolves dependencies from a requirements.txt file:

```python
'requirements_path': 'requirements.txt',
'use_optimized_wheels': True,
'optimized_wheel_index': 'https://archive.panda3d.org/simple/opt'
```

These options control how dependencies are resolved and which versions are used.

Sources:
- [direct/src/dist/commands.py:636-709]()
- [samples/asteroids/requirements.txt:1-2]()

### Customizing the Deploy Stub

The deploy-stub is the C program that loads the frozen modules and starts the Python interpreter. It can be customized by setting environment variables:

- `PYTHONINSPECT`: Enter interactive mode after running the main script (in debug builds)
- `PYTHONUNBUFFERED`: Run with unbuffered I/O

Sources:
- [pandatool/src/deploy-stub/deploy-stub.c:380-430]()

## Conclusion

Panda3D's deployment system provides a comprehensive solution for packaging and distributing applications across platforms. By using the `build_apps` and `bdist_apps` commands, developers can create standalone applications that include all necessary code, assets, and dependencies.

For more detailed information on specific aspects of deployment, see:
- [FreezeTool and Application Deployment](#7.1)
- [Packaging System](#7.2)
- [Cross-platform Deployment](#7.3)

---

# Page: Application Freezing

# FreezeTool and Application Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/dist/FreezeTool.py
- direct/src/dist/_android.py
- direct/src/dist/commands.py
- direct/src/dist/installers.py
- direct/src/dist/pefile.py
- direct/src/dist/pfreeze.py
- dtool/src/dtoolutil/load_dso.cxx
- dtool/src/dtoolutil/load_dso.h
- panda/src/android/PandaActivity.java
- panda/src/android/PythonActivity.java
- panda/src/android/android_native_app_glue.c
- panda/src/android/android_native_app_glue.h
- panda/src/android/config_android.cxx
- panda/src/android/config_android.h
- panda/src/android/jni_PandaActivity.cxx
- panda/src/android/p3android_composite1.cxx
- panda/src/express/zipArchive.cxx
- panda/src/express/zipArchive.h
- pandatool/src/deploy-stub/NativeInvocationHandler.java
- pandatool/src/deploy-stub/android_main.cxx
- pandatool/src/deploy-stub/android_support.cxx
- tests/express/cert.pem
- tests/express/private.pem
- tests/express/test_zip.py

</details>



FreezeTool is Panda3D's system for creating standalone executables from Python code, enabling the distribution of Panda3D applications without requiring end-users to install Python or Panda3D separately. This document covers the tools and processes used to freeze Python code and deploy applications across multiple platforms.

For information about asset management, see [Asset Management](#6).

## Table of Contents

## Overview of Freezing and Deployment

FreezeTool converts Python programs into standalone executables or libraries by packaging Python code, modules, and resources together. The deployment system then builds installable packages for distribution to end-users.

```mermaid
graph TB
    classDef default stroke-width:1px

    A["Python Application"] --> B["FreezeTool"]
    B --> C["Frozen Executable/DLL"]
    B --> D["Multifile"]
    
    E["Application Resources"] --> F["build_apps Command"]
    C --> F
    F --> G["Platform Packages"]
    
    G --> H["Windows EXE/Installer"]
    G --> I["macOS App Bundle"]
    G --> J["Linux Packages"]
    G --> K["Android AAB"]
```

Sources: direct/src/dist/FreezeTool.py:1-19, direct/src/dist/commands.py:1-5

## FreezeTool Core Components

The FreezeTool system consists of several key components that work together to create deployable applications:

```mermaid
graph TD
    classDef default stroke-width:1px

    A["Freezer"] --> B["PandaModuleFinder"]
    A --> C["ModuleDef"]
    A --> D["CompilationEnvironment"]
    
    B --> E["Module Analysis"]
    C --> F["Module Configuration"]
    D --> G["Platform-specific Compilation"]
    
    A --> H["generateCode()"]
    A --> I["writeMultifile()"]
    
    H --> J["Standalone Executable"]
    I --> K["Multifile Package"]
    
    L["deploy-stub"] --> J
```

Sources: direct/src/dist/FreezeTool.py:168-830, pandatool/src/deploy-stub/deploy-stub.c:1-40

### Freezer Class

The `Freezer` class is the main interface for freezing Python applications. It handles:

1. Module discovery and analysis
2. Dependency resolution
3. Code generation
4. Compilation into executables or shared libraries

The Freezer can create several types of outputs:
- Standalone executables (.exe on Windows)
- Shared libraries (.dll, .so)
- Multifiles (.mf) - Panda3D's archive format

Sources: direct/src/dist/FreezeTool.py:754-830

### ModuleDef

The `ModuleDef` class represents a Python module that will be included in the frozen application. Each module can be:

- Explicitly included or excluded
- Configured to allow or forbid its children (imported modules)
- Given custom source code

```python
# Example properties of ModuleDef
moduleName    # The Python module name
filename      # File it was loaded from
implicit      # True if found via modulefinder
exclude       # True if it should be excluded
forbid        # True if it should never be allowed
allowChildren # True if excluding still allows children
```

Sources: direct/src/dist/FreezeTool.py:755-818

### deploy-stub

The `deploy-stub` is a C program that serves as the entry point for frozen applications. It:

1. Locates and loads the frozen Python modules
2. Sets up the Python environment
3. Initializes any required systems
4. Runs the main module

For GUI applications on Windows, a variant called `deploy-stubw` is used which doesn't create a console window.

Sources: pandatool/src/deploy-stub/deploy-stub.c:1-767

## Deployment with build_apps

The `build_apps` command extends setuptools to provide a comprehensive way to build and package Panda3D applications. It builds upon FreezeTool to create deployable packages.

```mermaid
flowchart TD
    classDef default stroke-width:1px

    A["setup.py bdist_apps"] --> B["build_apps Command"]
    B --> C["Download Dependencies"]
    C --> D["Freeze Python Code"]
    D --> E["Build Binaries"]
    E --> F["Package Assets"]
    F --> G["Create Platform Packages"]
    
    G --> H["Windows (.exe + installer)"]
    G --> I["macOS (.app)"]
    G --> J["Linux (tarball)"]
    G --> K["Android (.aab)"]
    
    L["FreezeTool"] --> D
    M["Icon Management"] --> F
    N["Installer Generation"] --> G
```

Sources: direct/src/dist/commands.py:284-635, samples/asteroids/setup.py:1-23

### Setup Configuration

To use the deployment system, you configure a standard Python `setup.py` file with Panda3D-specific options:

```python
from setuptools import setup

setup(
    name="my_game",
    options = {
        'build_apps': {
            # Files to include with the application
            'include_patterns': [
                '**/*.png',
                '**/*.jpg',
                '**/*.egg',
            ],
            # GUI applications to build
            'gui_apps': {
                'my_game': 'main.py',  # Entry point script
            },
            # Console applications to build
            'console_apps': {
                'my_game_console': 'console_main.py',
            },
            # Logging configuration
            'log_filename': '$USER_APPDATA/MyGame/output.log',
            # Required Panda3D plugins
            'plugins': [
                'pandagl',
                'p3openal_audio',
            ],
        }
    }
)
```

Sources: samples/asteroids/setup.py:1-23, direct/src/dist/commands.py:284-353

### Configuration Options

The `build_apps` command provides many configuration options:

| Option | Description |
|--------|-------------|
| `gui_apps` | Dictionary mapping app names to their main Python scripts |
| `console_apps` | Dictionary mapping console app names to their main Python scripts |
| `include_patterns` | Patterns of files to include in the built application |
| `exclude_patterns` | Patterns of files to exclude from the built application |
| `include_modules` | Python modules to explicitly include |
| `exclude_modules` | Python modules to explicitly exclude |
| `plugins` | Panda3D plugins to include (e.g., `pandagl`, `p3openal_audio`) |
| `platforms` | Platforms to build for (e.g., `win_amd64`, `macosx_10_9_x86_64`) |
| `icons` | Dictionary mapping app names to their icon files |
| `log_filename` | Path for application log files |
| `log_append` | Whether to append to existing log files |
| `requirements_path` | Path to a requirements.txt file for pip |

Sources: direct/src/dist/commands.py:294-520

## Platform-Specific Deployment

### Windows Deployment

For Windows, FreezeTool:

1. Creates an executable with the deploy-stub
2. Embeds frozen Python modules
3. Embeds icons and version information
4. Optionally creates an NSIS installer

```python
# Example Windows-specific options
'build_apps': {
    'icons': {
        'my_game': ['icon.ico'],  # Windows icon
    },
    # Tell the GPU driver to use the discrete GPU if available
    'prefer_discrete_gpu': True,
}
```

Sources: direct/src/dist/commands.py:718-737, direct/src/dist/installers.py:78-198

### macOS App Bundles

For macOS, the system:

1. Creates a .app bundle structure
2. Places the executable in the MacOS directory
3. Creates an Info.plist file
4. Converts icons to .icns format
5. Organizes frameworks and resources

```python
# macOS-specific options
'build_apps': {
    'icons': {
        'my_game': ['icon.png'],  # Will be converted to .icns
    },
    'macos_main_app': 'my_game',  # Main app when building multiple apps
}
```

Sources: direct/src/dist/commands.py:739-791, direct/src/dist/icon.py:222-271

### Android Deployment

For Android, the build system:

1. Generates an AndroidManifest.xml
2. Builds for multiple ABIs (arm64-v8a, armeabi-v7a, etc.)
3. Creates an Android App Bundle (.aab) format
4. Handles resource packaging and signing

```python
# Android-specific options
'build_apps': {
    'application_id': 'com.example.mygame',  # Android package name
    'android_abis': ['arm64-v8a', 'armeabi-v7a'],
    'android_app_category': 'game',
    'android_version_code': 1,
}
```

Sources: direct/src/dist/commands.py:793-890, direct/src/dist/installers.py:201-315

## Advanced Features

### Icon Management

The `Icon` class provides cross-platform icon management:

1. Loads icon images at various resolutions
2. Generates missing sizes from existing ones
3. Creates platform-specific icon formats (.ico, .icns)

```python
# Example usage
'build_apps': {
    'icons': {
        'my_game': ['icon_16.png', 'icon_32.png', 'icon_64.png', 'icon_128.png'],
        # For apps with multiple executables
        'my_game_editor': ['editor_icon.png'],
    },
}
```

Sources: direct/src/dist/icon.py:6-303, direct/src/dist/commands.py:555-565

### Model Conversion

The build system can automatically convert model files to Panda3D's optimized BAM format during the build process:

```python
# Configure model conversion
'build_apps': {
    'bam_model_extensions': ['.egg', '.gltf', '.glb'],
    'bam_embed_textures': False,  # Whether to embed textures in BAM
}
```

Sources: direct/src/dist/commands.py:70-112

### Hidden Imports

Some Python modules import other modules dynamically, which might not be detected by the module finder. FreezeTool provides a solution:

```python
# Default hidden imports for certain modules
defaultHiddenImports = {
    'pytest': pytest_imports(),
    'pkg_resources': ['pkg_resources.*.*'],
    'xml.etree.cElementTree': ['xml.etree.ElementTree'],
    'matplotlib.font_manager': ['encodings.mac_roman'],
    'matplotlib.backends._backend_tk': ['tkinter'],
    'panda3d.core': ['enum'],
    # Many more predefined mappings
}
```

You can also define custom hidden imports in your setup.py:

```python
'build_apps': {
    'hidden_imports': {
        'my_plugin_system': ['my_plugin_system.plugins.*'],
    },
}
```

Sources: direct/src/dist/FreezeTool.py:75-127

## Command-Line Interface

The `pfreeze.py` script provides a command-line interface to FreezeTool:

```
pfreeze.py [opts] [startfile]

Options:
  -o output      Specifies the output file (executable, .mf, .dll, etc.)
  -x module,...  Modules to exclude
  -i module,...  Modules to include
  -p module,...  Modules that manipulate __path__
  -P path        Additional directory for Python modules
  -s             Adds standard modules for Python embedding
  -l             Links extension modules
  -k             Keeps temporary files
```

Sources: direct/src/dist/pfreeze.py:1-162

## Practical Example

Here's a typical workflow for deploying a Panda3D application:

1. Create a setup.py file:

```python
from setuptools import setup

setup(
    name="my_game",
    version="1.0",
    options={
        'build_apps': {
            'include_patterns': [
                'assets/**/*.png',
                'assets/**/*.jpg',
                'assets/**/*.egg',
                'assets/**/*.mp3',
                'config/**/*.prc',
            ],
            'gui_apps': {
                'my_game': 'main.py',
            },
            'plugins': [
                'pandagl',
                'p3openal_audio',
            ],
            'platforms': [
                'win_amd64',
                'macosx_10_9_x86_64',
                'manylinux2014_x86_64',
            ],
            'icons': {
                'my_game': ['icon.png'],
            },
            'log_filename': '$USER_APPDATA/MyGame/output.log',
        }
    }
)
```

2. Install the required dependencies:
```
pip install -r requirements.txt
```

3. Run the build command:
```
python setup.py build_apps
```

4. Create distributables:
```
python setup.py bdist_apps
```

Sources: samples/asteroids/setup.py:1-23, tests/build_samples.py:1-33

## Conclusion

Panda3D's FreezeTool and application deployment system provides a comprehensive solution for creating standalone applications. It handles the complexities of Python module dependencies, resource management, and platform-specific packaging, allowing developers to focus on creating their applications rather than deployment details.

The system is highly configurable and supports various platforms, making it possible to distribute Panda3D applications to a wide audience without requiring end-users to install Python or Panda3D separately.

---

# Page: Cross-platform Deployment

# Cross-platform Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/dist/FreezeTool.py
- direct/src/dist/_android.py
- direct/src/dist/commands.py
- direct/src/dist/installers.py
- direct/src/dist/pefile.py
- direct/src/dist/pfreeze.py
- dtool/src/dtoolutil/load_dso.cxx
- dtool/src/dtoolutil/load_dso.h
- panda/src/android/PandaActivity.java
- panda/src/android/PythonActivity.java
- panda/src/android/android_native_app_glue.c
- panda/src/android/android_native_app_glue.h
- panda/src/android/config_android.cxx
- panda/src/android/config_android.h
- panda/src/android/jni_PandaActivity.cxx
- panda/src/android/p3android_composite1.cxx
- panda/src/express/zipArchive.cxx
- panda/src/express/zipArchive.h
- pandatool/src/deploy-stub/NativeInvocationHandler.java
- pandatool/src/deploy-stub/android_main.cxx
- pandatool/src/deploy-stub/android_support.cxx
- tests/express/cert.pem
- tests/express/private.pem
- tests/express/test_zip.py

</details>



## Purpose and Scope

This document describes platform-specific deployment mechanisms in Panda3D's build system, including how frozen applications are packaged and executed on different operating systems. It covers the deploy-stub runtime loader, platform-specific resource embedding (Windows PE resources, macOS app bundles, Android APK/AAB), and cross-platform library loading.

For information about the freezing process itself, see [Application Freezing](#7.1). For information about creating distribution packages (wheels, installers), see [Packaging and Distribution](#7.3).

## Platform-Specific Build Targets

The `build_apps` command supports multiple platform targets, each with specific deployment requirements:

| Platform | Target String | Output Format | Primary Executable |
|----------|---------------|---------------|-------------------|
| Windows (64-bit) | `win_amd64` | `.exe` with embedded resources | PE executable |
| Windows (32-bit) | `win32` | `.exe` with embedded resources | PE executable |
| macOS (Intel) | `macosx_10_9_x86_64` | `.app` bundle | Mach-O executable |
| macOS (ARM) | `macosx_11_0_arm64` | `.app` bundle | Mach-O executable |
| Linux | `manylinux2014_x86_64` | ELF executable | ELF executable |
| Android | `android` | `.aab` or `.apk` | Native shared library |

**Sources:** [direct/src/dist/commands.py:316-320]()

## Deploy Stub Architecture

The deploy stub is a minimal C/C++ runtime that initializes Python, loads frozen modules, and executes the main application. Different platforms use different stub implementations.

### Blob Storage Structure

Frozen Python modules and configuration data are stored in a binary "blob" structure appended to or embedded within the executable:

```mermaid
graph TB
    subgraph "Blob Structure"
        BlobInfo["blobinfo Structure<br/>Offset, Size, Version, Flags"]
        Pointers["Pointer Array<br/>MAX_NUM_POINTERS (24)"]
        ModuleTable["Frozen Module Table<br/>_PyImport_FrozenModules"]
        PRCData["PRC Configuration Data<br/>Embedded .prc files"]
        Reserved["Reserved Space<br/>Future expansion"]
    end
    
    BlobInfo --> Pointers
    Pointers --> ModuleTable
    Pointers --> PRCData
    
    subgraph "Pointer Indices"
        P0["[0]: Module Table Pointer"]
        P1["[1]: PRC Data Pointer"]
        P2["[2-23]: Reserved/Custom"]
    end
    
    P0 -.-> ModuleTable
    P1 -.-> PRCData
```

The `blobinfo` structure is defined at compile-time with placeholder values, then patched during the build process:

**Sources:** [pandatool/src/deploy-stub/android_main.cxx:30-57]()

### Blob Loading Process

```mermaid
graph LR
    Start["Application Start"] --> LoadBlob["Map Blob to Memory<br/>mmap() / LoadLibrary()"]
    LoadBlob --> AlignCheck["Check Alignment<br/>sizeof(void*) boundary"]
    AlignCheck --> |"Misaligned"| CopyBlob["Copy to Aligned Memory"]
    AlignCheck --> |"Aligned"| OffsetPointers
    CopyBlob --> OffsetPointers["Offset Pointer Array<br/>blob_base + pointer[i]"]
    OffsetPointers --> SetModules["Set PyImport_FrozenModules"]
    SetModules --> LoadPRC["Load PRC Configuration"]
    LoadPRC --> InitPython["Initialize Python"]
    InitPython --> ImportMain["Import __main__"]
```

**Sources:** [pandatool/src/deploy-stub/android_main.cxx:196-286]()

## Windows Deployment

### PE Resource Manipulation

Windows executables use the PE (Portable Executable) format, which supports embedded resources. The `pefile` module provides tools to modify PE resources after compilation.

#### PE File Structure

```mermaid
graph TB
    subgraph "PE File Structure"
        DOSHeader["MS-DOS Header<br/>e_magic: 'MZ'"]
        DOSStub["MS-DOS Stub Program"]
        PESignature["PE Signature<br/>'PE\\0\\0'"]
        COFFHeader["COFF File Header<br/>Machine, Sections, etc."]
        OptHeader["Optional Header<br/>Entry point, image base"]
        DataDirs["Data Directories<br/>Import, Export, Resource"]
        Sections["Section Table<br/>.text, .data, .rsrc"]
    end
    
    subgraph "Resource Directory"
        ResRoot["Resource Root Directory"]
        ResType["Type Directory<br/>ICON, VERSION, etc."]
        ResName["Name Directory"]
        ResLang["Language Directory"]
        ResData["Resource Data"]
    end
    
    DOSHeader --> DOSStub
    DOSStub --> PESignature
    PESignature --> COFFHeader
    COFFHeader --> OptHeader
    OptHeader --> DataDirs
    DataDirs --> Sections
    Sections --> ResRoot
    ResRoot --> ResType
    ResType --> ResName
    ResName --> ResLang
    ResLang --> ResData
```

**Sources:** [direct/src/dist/pefile.py:49-74]()

#### Icon Injection

The `update_pe_resources` method adds icon resources to Windows executables:

```mermaid
graph LR
    IconPaths["Icon Image Files<br/>.png, .ico"] --> IconObj["Icon Object<br/>generateMissingImages()"]
    IconObj --> PEFile["PEFile Instance<br/>open(runtime, 'r+')"]
    PEFile --> AddIcon["add_icon(icon)<br/>Create ICON resources"]
    AddIcon --> AddResSection["add_resource_section()<br/>Write .rsrc section"]
    AddResSection --> WriteChanges["write_changes()<br/>Flush to disk"]
```

The process involves:
1. Creating an `Icon` object from source images
2. Generating missing icon sizes (16x16, 32x32, 48x48, 256x256)
3. Converting images to Windows DIB format
4. Creating ICON and ICON_GROUP resources
5. Writing or updating the `.rsrc` section

**Sources:** [direct/src/dist/commands.py:745-764](), [direct/src/dist/pefile.py:396-470]()

#### GPU Preference Exports

For laptops with both integrated and discrete GPUs, the `prefer_discrete_gpu` option adds special exports to the PE file:

```c
// Export symbols that tell GPU drivers to prefer discrete GPU
__declspec(dllexport) DWORD NvOptimusEnablement = 0x00000001;
__declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1;
```

This is implemented by renaming placeholder exports in the deploy stub:

**Sources:** [direct/src/dist/commands.py:759-762](), [direct/src/dist/pefile.py:334-361]()

## macOS Deployment

### App Bundle Structure

macOS applications are packaged as `.app` bundles, which are directory structures that appear as single files in Finder:

```
MyApp.app/
├── Contents/
│   ├── Info.plist           # Application metadata
│   ├── MacOS/               # Executable binaries
│   │   ├── MyApp            # Main executable
│   │   └── other_console_apps
│   ├── Frameworks/          # Shared libraries (.dylib)
│   │   ├── libpanda.dylib
│   │   └── Python.framework (if bundled)
│   └── Resources/           # Data files, assets
│       ├── iconfile.icns    # Application icon
│       ├── models/
│       └── textures/
```

**Sources:** [direct/src/dist/commands.py:766-819]()

### Bundle Creation Process

```mermaid
graph TB
    BuildDir["build_dir/<br/>All built files"] --> CreateDirs["Create .app Structure<br/>MacOS/, Frameworks/, Resources/"]
    CreateDirs --> SortFiles["Sort Files by Type"]
    
    SortFiles --> GUI["GUI/Console Apps"] --> MacOSDir["MacOS/"]
    SortFiles --> Binaries["Mach-O Binaries<br/>(check magic bytes)"] --> FrameworksDir["Frameworks/"]
    SortFiles --> Others["Other Files"] --> ResourcesDir["Resources/"]
    
    MacOSDir --> GenPlist["Generate Info.plist"]
    FrameworksDir --> GenPlist
    ResourcesDir --> GenPlist
    
    GenPlist --> ConvertIcon["Convert Icon to .icns<br/>IconGroupResource.makeICNS()"]
    ConvertIcon --> WriteBundle["Write Complete .app"]
```

**Sources:** [direct/src/dist/commands.py:766-819]()

### Info.plist Generation

The `Info.plist` file contains application metadata:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" ...>
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>MyApp</string>
    <key>CFBundleDisplayName</key>
    <string>MyApp</string>
    <key>CFBundleExecutable</key>
    <string>MyApp</string>
    <key>CFBundleIconFile</key>
    <string>iconfile</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
```

**Sources:** [direct/src/dist/commands.py:797-818]()

### Mach-O Binary Detection

Files are sorted by checking for Mach-O magic bytes:

```python
macosx_binary_magics = (
    b'\xFE\xED\xFA\xCE',  # 32-bit big-endian
    b'\xCE\xFA\xED\xFE',  # 32-bit little-endian
    b'\xFE\xED\xFA\xCF',  # 64-bit big-endian
    b'\xCF\xFA\xED\xFE',  # 64-bit little-endian
    b'\xCA\xFE\xBA\xBE',  # Universal binary big-endian
    b'\xBE\xBA\xFE\xCA',  # Universal binary little-endian
    b'\xCA\xFE\xBA\xBF',  # 64-bit universal big-endian
    b'\xBF\xBA\xFE\xCA',  # 64-bit universal little-endian
)
```

**Sources:** [direct/src/dist/commands.py:119-123]()

## Android Deployment

Android deployment is the most complex platform, supporting both legacy APK format and modern AAB (Android App Bundle) format.

### Architecture Overview

```mermaid
graph TB
    subgraph "Android Package Contents"
        Manifest["AndroidManifest.xml<br/>Activity declarations, permissions"]
        NativeLibs["lib/<abi>/*.so<br/>Native libraries per ABI"]
        Assets["assets/<br/>Game data, models, textures"]
        Resources["res/<br/>Android resources (icons)"]
        DEX["classes.dex<br/>Java bytecode (if needed)"]
        RawRes["res/raw/*.so<br/>Blob storage"]
    end
    
    subgraph "Multi-ABI Support"
        ARM64["lib/arm64-v8a/<br/>64-bit ARM"]
        ARM32["lib/armeabi-v7a/<br/>32-bit ARM"]
        X86_64["lib/x86_64/<br/>64-bit Intel"]
        X86["lib/x86/<br/>32-bit Intel"]
    end
    
    NativeLibs --> ARM64
    NativeLibs --> ARM32
    NativeLibs --> X86_64
    NativeLibs --> X86
```

**Sources:** [direct/src/dist/commands.py:590-634]()

### Blob Storage on Android

Unlike other platforms, Android stores the frozen module blob in a raw resource file rather than appending it to the native library:

```mermaid
graph LR
    FrozenModules["Frozen Modules<br/>Python bytecode"] --> Blob["Build Blob<br/>Module table + PRC data"]
    Blob --> RawResource["res/raw/appname.so<br/>Android raw resource"]
    
    RawResource --> Activity["PandaActivity<br/>mapBlobFromResource()"]
    Activity --> AssetFD["AssetFileDescriptor<br/>Get resource offset"]
    AssetFD --> MMAP["mmap()<br/>Map to memory"]
    MMAP --> DeployStub["android_main()<br/>Process blob"]
```

This approach allows the blob to be memory-mapped directly from the APK/AAB without extraction.

**Sources:** [panda/src/android/PandaActivity.java:96-120](), [pandatool/src/deploy-stub/android_main.cxx:196-205]()

### Native Library Loading

The deploy stub is compiled as a native shared library (`.so`) that is loaded by the Android runtime:

```mermaid
graph TB
    ActivityStart["Activity onCreate()"] --> LoadPanda["System.loadLibrary('panda')<br/>Initialize Panda3D"]
    LoadPanda --> LoadAndroid["System.loadLibrary('p3android')<br/>JNI bridge"]
    LoadAndroid --> LoadMain["System.loadLibrary('main')<br/>Application code"]
    LoadMain --> CreateApp["android_native_app_glue<br/>Create android_app"]
    CreateApp --> SpawnThread["Spawn Application Thread"]
    SpawnThread --> AndroidMain["android_main()<br/>Entry point"]
    AndroidMain --> LoadBlob["Map Blob from Resource"]
    LoadBlob --> InitPython["Initialize Python"]
    InitPython --> ImportMain["Import __main__"]
```

**Sources:** [panda/src/android/PandaActivity.java:197-203](), [pandatool/src/deploy-stub/android_main.cxx:101-205]()

### AndroidManifest.xml Generation

The build system generates an `AndroidManifest.xml` file describing the application:

```xml
<manifest package="com.example.myapp" ...>
    <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="35"/>
    <uses-feature android:glEsVersion="0x00020000"/>
    <application android:label="My App" android:icon="@mipmap/ic_launcher">
        <activity android:name="org.panda3d.android.PythonActivity"
                  android:theme="@android:style/Theme.NoTitleBar.Fullscreen"
                  android:configChanges="orientation|screenSize|...">
            <meta-data android:name="android.app.lib_name" android:value="main"/>
            <meta-data android:name="org.panda3d.android.BLOB_RESOURCE"
                       android:resource="@raw/main"/>
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
```

**Sources:** [direct/src/dist/commands.py:820-920]()

### Protobuf-Based Manifest (AAB)

For Android App Bundle (.aab) format, the manifest is converted to protobuf format using the `_android.py` module:

```mermaid
graph LR
    XMLManifest["XML Manifest<br/>AndroidManifest.xml"] --> Parser["ET.XMLParser<br/>Parse XML tree"]
    Parser --> AndroidManifest["AndroidManifest Class<br/>Convert to protobuf"]
    AndroidManifest --> XmlNode["XmlNode Protobuf<br/>Compiled structure"]
    
    subgraph "Attribute Compilation"
        StrAttr["String Attributes"] --> StrResource["str_resource(id)"]
        IntAttr["Integer Attributes"] --> IntResource["int_resource(id)"]
        BoolAttr["Boolean Attributes"] --> BoolResource["bool_resource(id)"]
        RefAttr["Reference Attributes"] --> RefResource["ref_resource(id)"]
    end
    
    XmlNode --> StrResource
    XmlNode --> IntResource
    XmlNode --> BoolResource
    XmlNode --> RefResource
```

The `ANDROID_ATTRIBUTES` dictionary maps XML attribute names to resource IDs and compilation functions:

**Sources:** [direct/src/dist/_android.py:164-216]()

### AAB Creation Process

The Android App Bundle format uses ZIP archives with specific structure and alignment:

```mermaid
graph TB
    BuildDir["build/android/<br/>Manifest, libs, assets"] --> ParseManifest["Parse AndroidManifest.xml<br/>Convert to protobuf"]
    ParseManifest --> CreateZip["Create ZipArchive<br/>bundle.aab"]
    
    CreateZip --> AddConfig["Add BundleConfig.pb<br/>Compression settings"]
    CreateZip --> AddManifest["Add base/manifest/<br/>AndroidManifest.xml (protobuf)"]
    CreateZip --> AddResources["Add base/resources.pb<br/>Resource table"]
    CreateZip --> AddNative["Add base/native.pb<br/>Native library targeting"]
    CreateZip --> AddDEX["Add base/dex/classes.dex"]
    
    AddDEX --> AddLibs["Add base/lib/<abi>/*.so<br/>With page alignment"]
    AddLibs --> |"extractNativeLibs=true"| CompressLibs["Compress (level 9)"]
    AddLibs --> |"extractNativeLibs=false"| AlignLibs["Align to 16 KiB pages"]
    
    CompressLibs --> AddAssets
    AlignLibs --> AddAssets["Add base/assets/*<br/>Game data"]
    AddAssets --> SignJAR["Sign with JAR signature<br/>MANIFEST.MF, CERT.RSA"]
    SignJAR --> WriteAAB["Write complete .aab"]
```

**Sources:** [direct/src/dist/installers.py:201-344]()

#### Library Alignment

Android requires native libraries to be aligned for efficient memory mapping:

| Condition | Alignment | Reason |
|-----------|-----------|--------|
| `extractNativeLibs=true` | 4 bytes | Compressed, extracted at install |
| `extractNativeLibs=false`, 32-bit ABI | 4 KiB | Page size for 32-bit ARM/x86 |
| `extractNativeLibs=false`, 64-bit ABI | 16 KiB | Page size for 64-bit ARM/x86 |

**Sources:** [direct/src/dist/installers.py:234-312]()

### JAR Signature for AAB

AAB files use JAR-style signatures (MANIFEST.MF, .SF, .RSA) instead of APK v2 signatures:

```mermaid
graph TB
    Subfiles["All Subfiles in AAB"] --> HashFiles["SHA-256 Hash Each File"]
    HashFiles --> Manifest["Create MANIFEST.MF<br/>Name: file<br/>SHA-256-Digest: ..."]
    
    Manifest --> HashManifest["SHA-256 Hash MANIFEST.MF"]
    HashManifest --> SigFile["Create CERT.SF<br/>Signature-Version: 1.0<br/>Digest-Manifest: ..."]
    
    SigFile --> PKCS7Sign["Sign .SF with Private Key<br/>PKCS7_sign()"]
    PKCS7Sign --> DER["Convert to DER Format<br/>i2d_PKCS7()"]
    DER --> AddSig["Add META-INF/CERT.RSA"]
```

**Sources:** [panda/src/express/zipArchive.cxx:461-662](), [direct/src/dist/installers.py:327-342]()

## Cross-Platform Library Loading

The `load_dso` function provides a unified interface for loading shared libraries across platforms:

```mermaid
graph TB
    LoadDSO["load_dso(path, filename)"] --> ResolvePath["resolve_dso()<br/>Find library in path"]
    ResolvePath --> |"Windows"| LoadLibraryEx["LoadLibraryExW()<br/>LOAD_WITH_ALTERED_SEARCH_PATH"]
    ResolvePath --> |"POSIX"| DLOpen["dlopen()<br/>RTLD_NOW | RTLD_GLOBAL"]
    ResolvePath --> |"Android"| AndroidLoad["Try load without<br/>existence check"]
    
    LoadLibraryEx --> Handle["Return HMODULE"]
    DLOpen --> Handle["Return void*"]
    AndroidLoad --> Handle
    
    Handle --> GetSymbol["get_dso_symbol(handle, name)"]
    GetSymbol --> |"Windows"| GetProcAddress["GetProcAddress()"]
    GetSymbol --> |"POSIX"| DLSym["dlsym()"]
```

### Platform-Specific Considerations

#### Android Library Loading

On Android, libraries may be stored compressed in the APK and extracted at runtime, so existence checks are bypassed:

**Sources:** [dtool/src/dtoolutil/load_dso.cxx:124-140]()

#### Windows Symbol Names

Windows adds a leading underscore to exported symbol names in some cases:

**Sources:** [dtool/src/dtoolutil/load_dso.cxx:107-110]()

#### macOS Framework Search

For Python frameworks on macOS, the framework directory is added to the search path:

**Sources:** [direct/src/dist/FreezeTool.py:291-295]()

### Library Search Path Resolution

```mermaid
graph LR
    SearchPath["DSearchPath"] --> CheckLocal{"filename.is_local()?"}
    CheckLocal --> |"Yes"| CheckAuto{"path == '<auto>'?"}
    CheckLocal --> |"No"| AbsPath["Use absolute path"]
    
    CheckAuto --> |"Yes"| DToolDir["ExecutionEnvironment::<br/>get_dtool_name().get_dirname()"]
    CheckAuto --> |"No"| FindFile["path.find_file(filename)"]
    
    DToolDir --> Android{"Platform == Android?"}
    Android --> |"Yes"| ReturnFilename["Return filename as-is"]
    Android --> |"No"| FindInDTool["Search in dtool directory"]
```

The special `<auto>` path searches in the directory containing `libp3dtool.dll` or the executable.

**Sources:** [dtool/src/dtoolutil/load_dso.cxx:19-37]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- makepanda/installer.nsi
- makepanda/installpanda.py
- makepanda/makepackage.py
- makepanda/makepanda.py
- makepanda/makepandacore.py
- makepanda/makewheel.py
- makepanda/pstats.desktop
- pandatool/src/deploy-stub/deploy-stub.c
- samples/asteroids/requirements.txt
- samples/asteroids/setup.py
- tests/build_samples.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py

</details>



This document describes the packaging and distribution systems for Panda3D. It covers the creation of Python wheels for PyPI distribution, platform-specific installers (NSIS, DEB, RPM, DMG/PKG), and Unix installation procedures. For application freezing and standalone executables, see [Application Freezing](#7.1). For platform-specific deployment details and the deploy-stub runtime, see [Cross-platform Deployment](#7.2).

## Distribution Formats

Panda3D supports multiple distribution formats to accommodate different deployment scenarios and user preferences.

### Distribution Format Matrix

| Format | Platform | Build Tool | Use Case |
|--------|----------|------------|----------|
| Python Wheel (.whl) | Cross-platform | `makewheel.py` | PyPI distribution, pip installation |
| NSIS Installer (.exe) | Windows | `installer.nsi` | End-user installation with GUI |
| Debian Package (.deb) | Debian/Ubuntu | `makepackage.py` | System-level installation via apt |
| RPM Package (.rpm) | RedHat/Fedora | `makepackage.py` | System-level installation via yum/dnf |
| DMG/PKG Installer | macOS | `makepackage.py` | macOS application bundle installation |
| Direct Installation | Unix | `installpanda.py` | Development installation |

**Sources:** [makepanda/makepanda.py:54-56](), [makepanda/makewheel.py:1-4](), [makepanda/makepackage.py:1-11]()

## Distribution Pipeline

```mermaid
graph TB
    subgraph "Build Phase"
        makepanda["makepanda.py<br/>--installer --wheel"]
        built["built/<br/>Compiled binaries<br/>Libraries<br/>Python modules"]
    end
    
    subgraph "Packaging Phase"
        makewheel["makewheel.py"]
        makepackage["makepackage.py"]
        installpanda["installpanda.py"]
    end
    
    subgraph "Distribution Artifacts"
        wheel["*.whl<br/>Python wheel<br/>Platform-specific"]
        nsis["*.exe<br/>NSIS installer<br/>Windows only"]
        deb["*.deb<br/>Debian package"]
        rpm["*.rpm<br/>RPM package"]
        dmg["*.dmg<br/>macOS disk image"]
        unix_install["System installation<br/>/usr/lib/panda3d"]
    end
    
    subgraph "Distribution Channels"
        pypi["PyPI<br/>pip install panda3d"]
        downloads["Direct download<br/>panda3d.org"]
        repos["System repos<br/>apt/yum/brew"]
    end
    
    makepanda --> built
    built --> makewheel
    built --> makepackage
    built --> installpanda
    
    makewheel --> wheel
    makepackage --> nsis
    makepackage --> deb
    makepackage --> rpm
    makepackage --> dmg
    installpanda --> unix_install
    
    wheel --> pypi
    nsis --> downloads
    deb --> repos
    rpm --> repos
    dmg --> downloads
```

**Sources:** [makepanda/makepanda.py:169-170](), [makepanda/makepanda.py:216-218](), [makepanda/makewheel.py:637-643]()

## Python Wheel Building

The `makewheel.py` script generates platform-specific Python wheels that can be uploaded to PyPI or installed via pip.

### Wheel Creation Process

```mermaid
graph LR
    subgraph "Input"
        built_dir["built/<br/>compiled output"]
        metadata["setup.cfg<br/>METADATA dict"]
    end
    
    subgraph "WheelFile Class"
        init["__init__()<br/>Create .whl zip"]
        write_file["write_file()<br/>Add files with SHA256"]
        scan_deps["scan_dependencies()<br/>Scan binary deps"]
        consider_dep["consider_add_dependency()<br/>Include dependencies"]
        close["close()<br/>Write RECORD"]
    end
    
    subgraph "Wheel Structure"
        panda3d["panda3d/<br/>*.so/*.pyd modules"]
        libs["panda3d/<br/>Shared libraries"]
        tools["panda3d_tools/<br/>Executables + __init__.py"]
        dist_info["panda3d-X.Y.Z.dist-info/<br/>METADATA, WHEEL, RECORD"]
    end
    
    built_dir --> init
    metadata --> init
    init --> write_file
    write_file --> scan_deps
    scan_deps --> consider_dep
    consider_dep --> write_file
    write_file --> panda3d
    write_file --> libs
    write_file --> tools
    write_file --> dist_info
    dist_info --> close
```

**Sources:** [makepanda/makewheel.py:350-375](), [makepanda/makewheel.py:431-591](), [makepanda/makewheel.py:624-634]()

### Platform Tags and ABI

Wheel filenames encode platform compatibility through standardized tags: `{name}-{version}-{python}-{abi}-{platform}.whl`

```mermaid
graph TB
    subgraph "Platform Tag Generation"
        GetTarget["GetTarget()<br/>windows/darwin/linux"]
        GetTargetArch["GetTargetArch()<br/>x64/arm64/etc"]
        get_platform["sysconfig.get_platform()"]
        
        checks["Platform checks:<br/>manylinux1/2010/2014<br/>libc version detection"]
        
        PLATFORM["PLATFORM variable<br/>e.g. manylinux2014-x86_64"]
    end
    
    subgraph "ABI Tag"
        py_version["sys.version_info"]
        abiflags["sys.abiflags"]
        gil_disabled["Py_GIL_DISABLED"]
        
        get_abi_tag["get_abi_tag()<br/>cp38/cp39/cp310/etc"]
    end
    
    subgraph "Example Filename"
        example["panda3d-1.10.14-cp310-cp310-manylinux2014_x86_64.whl"]
    end
    
    GetTarget --> checks
    GetTargetArch --> checks
    get_platform --> checks
    checks --> PLATFORM
    
    py_version --> get_abi_tag
    abiflags --> get_abi_tag
    gil_disabled --> get_abi_tag
    
    PLATFORM --> example
    get_abi_tag --> example
```

**Sources:** [makepanda/makewheel.py:21-30](), [makepanda/makepanda.py:392-493](), [makepanda/makewheel.py:73-74]()

### Dependency Scanning

Binary dependencies are automatically detected and included in the wheel with adjusted RPATHs.

| Platform | Tool | Method | Adjustment |
|----------|------|--------|------------|
| Linux | `patchelf` or ELF parser | Parse `.dynamic` section for `DT_NEEDED` | Set `RPATH` to `$ORIGIN` |
| macOS | `otool -XL` | Parse Mach-O load commands | Change `@loader_path` references |
| Windows | `dumpbin /dependents` | Parse PE import table | Copy DLLs to same directory |

**Key Functions:**

- `scan_dependencies(pathname)` [makepanda/makewheel.py:312-347]() - Entry point for scanning
- `_scan_dependencies_elf(elf)` [makepanda/makewheel.py:260-309]() - Native ELF parser
- `parse_dependencies_unix(data)` [makepanda/makewheel.py:247-257]() - Parse `otool` output
- `parse_dependencies_windows(data)` [makepanda/makewheel.py:214-244]() - Parse `dumpbin` output
- `consider_add_dependency(target_path, dep)` [makepanda/makewheel.py:376-429]() - Add dependency with path adjustment

**Sources:** [makepanda/makewheel.py:312-347](), [makepanda/makewheel.py:260-309](), [makepanda/makewheel.py:431-556]()

### Plugin Libraries and Entry Points

```mermaid
graph TB
    subgraph "Plugin Libraries"
        PLUGIN_LIBS["PLUGIN_LIBS list:<br/>pandagl, pandagles<br/>p3ptloader, p3assimp<br/>p3ffmpeg, p3openal_audio"]
    end
    
    subgraph "Tool Entry Points"
        tools_init["panda3d_tools/__init__.py<br/>_exec_tool() wrapper"]
        binaries["panda3d_tools/<br/>pview, pstats<br/>egg2bam, etc"]
    end
    
    subgraph "Wheel Installation"
        site_packages["site-packages/<br/>panda3d/"]
        console_scripts["Console scripts:<br/>pview -> _exec_tool('pview')"]
    end
    
    PLUGIN_LIBS --> binaries
    binaries --> tools_init
    tools_init --> site_packages
    tools_init --> console_scripts
```

**Implementation Details:**

The `PANDA3D_TOOLS_INIT` template [makepanda/makewheel.py:170-211]() generates a Python wrapper that:
1. Sets up library paths (`PATH`, `LD_LIBRARY_PATH`, `DYLD_LIBRARY_PATH`)
2. Defines `_exec_tool(tool)` to spawn tool executables
3. Dynamically creates console script entry points

**Sources:** [makepanda/makewheel.py:78](), [makepanda/makewheel.py:170-211](), [makepanda/makewheel.py:680-707]()

## Platform-Specific Installers

The `makepackage.py` script generates native installers for each supported platform.

### Windows NSIS Installer

```mermaid
graph TB
    subgraph "NSIS Build Process"
        MakeInstallerNSIS["MakeInstallerNSIS()<br/>version, file, title"]
        nsis_defs["NSIS definitions:<br/>COMPRESSOR, TITLE<br/>INSTALLDIR, BUILT<br/>INCLUDE_PYVER"]
        installer_nsi["installer.nsi<br/>Nullsoft script"]
        makensis["makensis.exe<br/>NSIS compiler"]
    end
    
    subgraph "Installer Sections"
        SecCore["SecCore<br/>Core libraries"]
        SecOpenGL["SecOpenGL<br/>Renderer"]
        SecPython["SecPython<br/>Embedded Python"]
        SecPyBindings["SecPyBindings*<br/>Per-version modules"]
        SecTools["SecTools<br/>Utilities"]
        SecSamples["SecSamples<br/>Example programs"]
    end
    
    subgraph "Registry & Shortcuts"
        registry["HKCU Registry:<br/>PythonPath entries"]
        shortcuts["Start Menu:<br/>Panda3D Manual<br/>Uninstaller"]
    end
    
    MakeInstallerNSIS --> nsis_defs
    nsis_defs --> installer_nsi
    installer_nsi --> makensis
    makensis --> SecCore
    makensis --> SecOpenGL
    makensis --> SecPython
    makensis --> SecPyBindings
    makensis --> SecTools
    makensis --> SecSamples
    
    SecPyBindings --> registry
    SecCore --> shortcuts
```

**NSIS Sections:**

- Component selection using `InstType` [makepanda/installer.nsi:70-72]()
- Dynamic Python version detection [makepanda/installer.nsi:163-187]()
- Registry keys for Python integration [makepanda/installer.nsi:183]()
- Start menu shortcuts [makepanda/installer.nsi:236]()

**Sources:** [makepanda/makepackage.py:131-191](), [makepanda/installer.nsi:1-20](), [makepanda/installer.nsi:193-237]()

### Linux Packages (DEB/RPM)

```mermaid
graph TB
    subgraph "Package Building"
        MakeInstallerLinux["MakeInstallerLinux()<br/>version, debversion, rpmversion"]
        InstallPanda["InstallPanda()<br/>destdir='targetroot'"]
        targetroot["targetroot/<br/>Staged installation"]
    end
    
    subgraph "Debian Package"
        dpkg_check["Check dpkg-architecture<br/>dpkg-deb"]
        control["DEBIAN/control<br/>Dependencies<br/>Descriptions"]
        md5sums["DEBIAN/md5sums<br/>File checksums"]
        symbols["DEBIAN/symbols<br/>Exported symbols"]
        dpkg_deb["dpkg-deb -Zxz -b<br/>Create .deb"]
    end
    
    subgraph "RPM Package"
        rpm_check["Check rpmbuild"]
        spec_file["panda3d.spec<br/>RPM specification"]
        rpmbuild["rpmbuild -bb<br/>Create .rpm"]
    end
    
    subgraph "Dependency Detection"
        dpkg_shlibdeps["dpkg-shlibdeps<br/>Scan binaries"]
        ldd["ldd output<br/>Shared library deps"]
        pkg_depends["Package dependencies:<br/>python3, libGL, etc"]
    end
    
    MakeInstallerLinux --> InstallPanda
    InstallPanda --> targetroot
    
    targetroot --> dpkg_check
    dpkg_check --> control
    targetroot --> md5sums
    targetroot --> symbols
    targetroot --> dpkg_shlibdeps
    dpkg_shlibdeps --> ldd
    ldd --> pkg_depends
    pkg_depends --> control
    control --> dpkg_deb
    
    targetroot --> rpm_check
    rpm_check --> spec_file
    spec_file --> rpmbuild
```

**Debian Package Fields:**

The `INSTALLER_DEB_FILE` template [makepanda/makepackage.py:13-32]() defines:
- `Package`: `panda3dMAJOR` (e.g., `panda3d1.10`)
- `Depends`: Auto-detected via `dpkg-shlibdeps` [makepanda/makepackage.py:338-339]()
- `Recommends`: Tools and Python packages [makepanda/makepackage.py:339]()
- `Provides`: Virtual package `panda3d`

**RPM Spec File:**

The `INSTALLER_SPEC_FILE` template [makepanda/makepackage.py:38-63]() includes:
- `%post` and `%postun` hooks to run `ldconfig` [makepanda/makepackage.py:51-54]()
- `%files` section with all installed paths [makepanda/makepackage.py:55-62]()

**Sources:** [makepanda/makepackage.py:252-424](), [makepanda/makepackage.py:13-63](), [makepanda/makepackage.py:334-343]()

### macOS Installers (DMG/PKG)

```mermaid
graph TB
    subgraph "macOS Build Process"
        MakeInstallerOSX["MakeInstallerOSX()<br/>version, python_versions"]
        dstroot["dstroot/<br/>base/ - core files<br/>tools/ - binaries<br/>pyX.Y/ - per-version"]
    end
    
    subgraph "Package Components"
        base_pkg["base.pkg<br/>Core libraries<br/>Models<br/>Frameworks"]
        tools_pkg["tools.pkg<br/>Command-line tools"]
        python_pkg["pythonX.Y.pkg<br/>Python bindings<br/>Per-version"]
    end
    
    subgraph "DMG Creation"
        productbuild["productbuild<br/>Combine packages"]
        distribution_xml["distribution.xml<br/>Package metadata"]
        hdiutil["hdiutil create<br/>Create DMG"]
        dmg["Panda3D-X.Y.Z.dmg"]
    end
    
    MakeInstallerOSX --> dstroot
    dstroot --> base_pkg
    dstroot --> tools_pkg
    dstroot --> python_pkg
    
    base_pkg --> productbuild
    tools_pkg --> productbuild
    python_pkg --> productbuild
    distribution_xml --> productbuild
    productbuild --> hdiutil
    hdiutil --> dmg
```

**Package Structure:**

Each component package gets its own `Info.plist` [makepanda/makepackage.py:72-89]() with:
- `CFBundleIdentifier`: Unique identifier (e.g., `org.panda3d.panda3d.base`)
- `CFBundleShortVersionString`: Version number
- `IFPkgFlagRelocatable`: `false` (install to fixed location)
- `IFPkgFlagAuthorizationAction`: `RootAuthorization`

**Default Installation Directory:** `/Library/Developer/Panda3D` [makepanda/makepackage.py:430]()

**Sources:** [makepanda/makepackage.py:426-533](), [makepanda/makepackage.py:72-89](), [makepanda/makepackage.py:444-473]()

## Unix Direct Installation

The `installpanda.py` script installs Panda3D directly to the Unix filesystem without creating a package.

### Installation Directory Structure

```mermaid
graph TB
    subgraph "Installation Paths"
        prefix["/usr or /usr/local<br/>--prefix option"]
        
        bin["$prefix/bin/<br/>Executables"]
        lib["$libdir/panda3d/<br/>Shared libraries"]
        include["$prefix/include/panda3d/<br/>C++ headers"]
        share["$prefix/share/panda3d/<br/>Models, textures<br/>pandac/, direct/, Pmw/"]
        etc["$prefix/etc/ or /etc/<br/>Config.prc, Confauto.prc"]
    end
    
    subgraph "Python Integration"
        site_packages["$pythonX.Y/site-packages/<br/>panda3d.pth"]
        platlib["$platlib/panda3d/<br/>*.so modules"]
    end
    
    subgraph "System Integration"
        ld_conf["/etc/ld.so.conf.d/panda3d.conf<br/>Library search path"]
        mime["$prefix/share/mime/<br/>MIME type definitions"]
        desktop["$prefix/share/applications/<br/>Desktop entries"]
    end
    
    prefix --> bin
    prefix --> lib
    prefix --> include
    prefix --> share
    prefix --> etc
    
    prefix --> site_packages
    site_packages --> platlib
    
    lib --> ld_conf
    share --> mime
    share --> desktop
```

**Library Directory Detection:**

The `GetLibDir()` function [makepanda/installpanda.py:141-178]() determines the appropriate library directory:
- Debian/Ubuntu: Uses `dpkg-architecture -qDEB_HOST_MULTIARCH` to get multiarch path (e.g., `lib/x86_64-linux-gnu`)
- RPM-based: Uses `rpm -E '%_lib'` to get `lib` or `lib64`
- Arch Linux: Always `lib` (symlink to `lib64`)

**MIME Type Associations:**

Defined in `MIME_INFO` tuple [makepanda/installpanda.py:18-25]():
- `.egg` → `model/x-egg` (opened by `pview`)
- `.bam` → `model/x-bam` (opened by `pview`)
- `.pstats` → `application/vnd.panda3d.pstats` (opened by `pstats`)

Desktop entry files for GNOME/KDE integration: [makepanda/installpanda.py:243-250]()

**Sources:** [makepanda/installpanda.py:180-273](), [makepanda/installpanda.py:114-178](), [makepanda/installpanda.py:18-31]()

## Build Command Reference

The `makepanda.py` script accepts flags to trigger package creation:

| Option | Effect | Output |
|--------|--------|--------|
| `--wheel` | Build Python wheel | `*.whl` in current directory |
| `--installer` | Build platform installer | `.exe`, `.deb`, `.rpm`, or `.dmg` |
| `--version X.Y.Z` | Set version number | Used in package filenames |
| `--debversion X.Y.Z` | Override Debian version | Used for `.deb` packages |
| `--rpmversion X.Y.Z` | Override RPM version | Used for `.rpm` packages |
| `--rpmrelease N` | Set RPM release number | Default: `1` |
| `--distributor NAME` | Set distributor string | Embedded in packages |

**Example Build Commands:**

```bash
# Build everything including wheel and installer
python makepanda.py --everything --wheel --installer --version 1.10.14

# Build wheel only for manylinux
python makepanda.py --everything --wheel --version 1.10.14

# Build Debian package with custom version
python makepanda.py --everything --installer --debversion 1.10.14-1ubuntu1
```

**Sources:** [makepanda/makepanda.py:134-136](), [makepanda/makepanda.py:168-172](), [makepanda/makepanda.py:230-241]()

## Version and Metadata Management

Version information is read from `setup.cfg` and propagated to all distribution formats.

### Metadata Flow

```mermaid
graph LR
    subgraph "Source of Truth"
        setup_cfg["setup.cfg<br/>[metadata] section"]
    end
    
    subgraph "Parsing"
        GetMetadataValue["GetMetadataValue(key)<br/>Parse setup.cfg"]
    end
    
    subgraph "Distribution Formats"
        VERSION["VERSION variable<br/>X.Y.Z format"]
        WHLVERSION["WHLVERSION<br/>May include dev/alpha"]
        DEBVERSION["DEBVERSION<br/>Debian versioning"]
        RPMVERSION["RPMVERSION<br/>RPM versioning"]
        
        wheel_metadata["METADATA dict<br/>For wheel METADATA file"]
        deb_control["DEB control file<br/>Version field"]
        rpm_spec["RPM spec file<br/>Version tag"]
        nsis_title["NSIS TITLE<br/>Display name"]
    end
    
    setup_cfg --> GetMetadataValue
    GetMetadataValue --> VERSION
    GetMetadataValue --> wheel_metadata
    
    VERSION --> WHLVERSION
    VERSION --> DEBVERSION
    VERSION --> RPMVERSION
    
    WHLVERSION --> wheel_metadata
    DEBVERSION --> deb_control
    RPMVERSION --> rpm_spec
    VERSION --> nsis_title
```

**Metadata Fields:**

The `METADATA` dictionary [makepanda/makewheel.py:120-142]() contains:
- `name`: Package name (`panda3d`)
- `version`: Read from `setup.cfg`
- `summary`: Short description
- `license`: License identifier
- `classifiers`: PyPI classifiers list
- `project_urls`: Links to documentation, repository, etc.

**Version Parsing:**

[makepanda/makepanda.py:369-390]() ensures version format:
1. Reads from `setup.cfg` via `GetMetadataValue('version')`
2. Validates with regex: `r'^\d+\.\d+(\.\d+)+'` (requires at least 3 components)
3. Extracts base version for `VERSION` (e.g., `1.10.14` from `1.10.14.dev1`)
4. Keeps full version for `WHLVERSION` (may include dev/alpha/beta suffixes)

**Sources:** [makepanda/makepanda.py:369-390](), [makepanda/makewheel.py:118-142](), [makepanda/makepandacore.py:2462-2475]()

## Debug Symbol Packaging

Debug symbols (.pdb files on Windows) can be packaged separately to reduce installer size.

### Debug Symbol Archive Creation

```mermaid
graph TB
    subgraph "Symbol Collection"
        pdb_files["*.pdb files in:<br/>bin/, panda3d/<br/>plugins/, python/"]
    end
    
    subgraph "Archive Methods"
        HasSevenZip["HasSevenZip()<br/>Check for 7z tool"]
        
        zip_method["MakeDebugSymbolZipArchive()<br/>Python zipfile module<br/>ZIP_DEFLATED"]
        
        sevenz_method["MakeDebugSymbolSevenZipArchive()<br/>7z command<br/>LZMA2 compression"]
    end
    
    subgraph "Output"
        symbols_zip["*-symbols.zip"]
        symbols_7z["*-symbols.7z"]
    end
    
    pdb_files --> HasSevenZip
    HasSevenZip -->|Available| sevenz_method
    HasSevenZip -->|Not found| zip_method
    
    zip_method --> symbols_zip
    sevenz_method --> symbols_7z
```

**7-Zip Command:**

[makepanda/makepackage.py:238-241]() constructs:
```
7z a -t7z -y [-mx=3] -ir!*.pdb -x!tmp/* output.7z
```

Options:
- `-t7z`: 7-Zip format
- `-y`: Assume yes to all prompts
- `-mx=3`: Fast compression (when `compressor="zlib"`)
- `-ir!*.pdb`: Include all `.pdb` files recursively
- `-x!tmp/*`: Exclude `tmp` directory

**Sources:** [makepanda/makepackage.py:193-249](), [makepanda/makepackage.py:217-242](), [makepanda/makepandacore.py:552-570]()

---

# Page: Configuration and Environment

# Configuration and Environment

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

</details>



This document describes Panda3D's configuration and environment setup mechanisms. It covers the **PRC (Panda Runtime Configuration) system** for runtime configuration, **build-time configuration** through CMake, and key **environment variables** that control Panda3D's behavior. For detailed information about runtime configuration files and variables, see [Runtime Configuration](#8.1). For the Virtual File System that enables loading assets from archives, see [Virtual File System](#8.2).

## Configuration System Architecture

Panda3D employs a multi-layered configuration approach: build-time configuration compiled into the engine, runtime configuration through PRC files, and environment variables that override both.

```mermaid
graph TB
    subgraph "Build Time"
        CMake["CMake Configuration<br/>dtool/Config.cmake"]
        dtool_config["dtool_config.h<br/>Generated header"]
        prc_params["prc_parameters.h<br/>Generated header"]
    end
    
    subgraph "Environment"
        EnvVars["Environment Variables<br/>PANDA_PRC_DIR<br/>PANDA_PRC_PATH<br/>PATH"]
    end
    
    subgraph "Runtime - PRC System"
        ConfigPageManager["ConfigPageManager<br/>Manages config pages"]
        ConfigPage["ConfigPage<br/>*.prc files"]
        ConfigVariableManager["ConfigVariableManager<br/>Variable registry"]
        ConfigVariable["ConfigVariable<br/>ConfigVariableBool<br/>ConfigVariableInt<br/>ConfigVariableString"]
    end
    
    subgraph "Application"
        App["Application Code<br/>ShowBase, etc."]
        ConfigAccess["Config Access:<br/>config.GetBool()<br/>ConfigVariableInt()"]
    end
    
    CMake -->|generates| dtool_config
    CMake -->|generates| prc_params
    dtool_config -->|compiled into| ConfigVariable
    prc_params -->|defines defaults| ConfigPageManager
    
    EnvVars -->|read at startup| ConfigPageManager
    ConfigPageManager -->|loads| ConfigPage
    ConfigPage -->|declares values| ConfigVariableManager
    ConfigVariableManager -->|provides| ConfigVariable
    
    App -->|uses| ConfigAccess
    ConfigAccess -->|queries| ConfigVariable
```

**Sources:** [dtool/Config.cmake:70-214](), [dtool/src/prc/configPageManager.h](), [dtool/src/prc/configVariable.h]()

## PRC Configuration Discovery

The PRC system searches for configuration files at startup using a hierarchical search strategy controlled by environment variables and compiled-in defaults.

```mermaid
graph LR
    subgraph "Search Order"
        Step1["1. Check PANDA_PRC_DIR"]
        Step2["2. Check PANDA_PRC_PATH"]
        Step3["3. Check DEFAULT_PRC_DIR"]
    end
    
    subgraph "File Patterns"
        Pattern1["*.prc"]
        Pattern2["*.prc.pe<br/>encrypted"]
    end
    
    subgraph "Special Paths"
        AutoEtc["&lt;auto&gt;etc<br/>Search upward from<br/>libpandaexpress location"]
    end
    
    Step1 --> Pattern1
    Step2 --> Pattern1
    Step3 --> Pattern1
    Step1 --> Pattern2
    Step2 --> Pattern2
    Step3 --> Pattern2
    
    Step3 --> AutoEtc
    
    Pattern1 --> ConfigPageManager
    Pattern2 --> ConfigPageManager
    AutoEtc --> ConfigPageManager
    
    ConfigPageManager["ConfigPageManager<br/>loads all found files"]
```

**Sources:** [dtool/Config.cmake:70-150](), [dtool/src/prc/configPageManager.cxx]()

### PRC Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PANDA_PRC_DIR` | Single directory to search for PRC files | - |
| `PANDA_PRC_PATH` | Multiple directories separated by `DEFAULT_PATHSEP` | - |
| `PANDA_PRC_XARGS` | Arguments for executable PRC files (if enabled) | - |

The search path separator is platform-dependent:
- **Windows:** `;` (semicolon)
- **Unix/Linux/macOS:** `:` (colon)

**Sources:** [dtool/Config.cmake:106-114](), [dtool/Config.cmake:63-67]()

### Default PRC Search Path

When no environment variables are set, Panda3D searches in `DEFAULT_PRC_DIR`:

```
Unix:    <auto>etc/panda3d
Windows: <auto>etc
```

The `<auto>` prefix triggers an automatic search starting from the directory containing the `libpandaexpress` shared library, looking upward for any directory named `etc` (or `etc/panda3d` on Unix).

**Sources:** [dtool/Config.cmake:87-95]()

## ConfigVariable Classes

The PRC system provides strongly-typed configuration variable classes that applications use to read configuration values.

```mermaid
graph TB
    ConfigVariableBase["ConfigVariableBase<br/>Base class for all config vars"]
    ConfigVariable["ConfigVariable<br/>Generic string variable"]
    
    ConfigVariableBool["ConfigVariableBool<br/>Boolean values"]
    ConfigVariableInt["ConfigVariableInt<br/>Integer values"]
    ConfigVariableInt64["ConfigVariableInt64<br/>64-bit integers"]
    ConfigVariableDouble["ConfigVariableDouble<br/>Floating-point values"]
    ConfigVariableString["ConfigVariableString<br/>String values"]
    ConfigVariableFilename["ConfigVariableFilename<br/>File paths"]
    ConfigVariableEnum["ConfigVariableEnum<br/>Enum values"]
    ConfigVariableList["ConfigVariableList<br/>Multiple values"]
    ConfigVariableSearchPath["ConfigVariableSearchPath<br/>Path lists"]
    
    ConfigVariableBase --> ConfigVariable
    ConfigVariableBase --> ConfigVariableBool
    ConfigVariableBase --> ConfigVariableInt
    ConfigVariableBase --> ConfigVariableInt64
    ConfigVariableBase --> ConfigVariableDouble
    ConfigVariableBase --> ConfigVariableString
    ConfigVariableBase --> ConfigVariableFilename
    ConfigVariableBase --> ConfigVariableEnum
    ConfigVariableBase --> ConfigVariableList
    ConfigVariableBase --> ConfigVariableSearchPath
    
    ConfigVariableCore["ConfigVariableCore<br/>Manages variable state"]
    ConfigVariableManager["ConfigVariableManager<br/>Global registry"]
    
    ConfigVariable -.->|uses| ConfigVariableCore
    ConfigVariableCore -.->|registered in| ConfigVariableManager
```

**Sources:** [dtool/src/prc/configVariableBase.h](), [dtool/src/prc/configVariableBool.h](), [dtool/src/prc/configVariableInt.h](), [dtool/src/prc/configVariableManager.h]()

### Usage Pattern

```cpp
// Declaration (typically in a .h file or at file scope)
static ConfigVariableInt max_texture_dimension
  ("max-texture-dimension", 2048, 
   PRC_DESC("Maximum texture dimension supported"));

// Usage
int max_dim = max_texture_dimension.get_value();
```

**Sources:** [dtool/src/prc/configVariableInt.h]()

## Build-time Configuration

CMake generates configuration headers that define compile-time constants and feature flags based on available dependencies and user options.

### Configuration Flow

```mermaid
graph LR
    subgraph "CMake Input"
        ConfigCmake["dtool/Config.cmake<br/>Configuration options"]
        PackageCmake["dtool/Package.cmake<br/>Third-party discovery"]
        LocalSetup["dtool/LocalSetup.cmake<br/>System detection"]
    end
    
    subgraph "Generated Headers"
        dtool_config["dtool_config.h<br/>HAVE_* defines"]
        prc_params["prc_parameters.h<br/>PRC settings"]
        pandaVersion["pandaVersion.h<br/>Version info"]
    end
    
    subgraph "Configuration Categories"
        Features["Feature Flags<br/>HAVE_PYTHON<br/>HAVE_OPENGL<br/>HAVE_AUDIO"]
        PRC["PRC Settings<br/>DEFAULT_PRC_DIR<br/>PRC_PATTERNS"]
        Debug["Debug Options<br/>DO_PSTATS<br/>DO_MEMORY_USAGE<br/>NOTIFY_DEBUG"]
        Threading["Threading<br/>HAVE_THREADS<br/>SIMPLE_THREADS"]
    end
    
    ConfigCmake --> dtool_config
    ConfigCmake --> prc_params
    PackageCmake --> dtool_config
    LocalSetup --> dtool_config
    
    dtool_config --> Features
    dtool_config --> Debug
    dtool_config --> Threading
    prc_params --> PRC
```

**Sources:** [dtool/Config.cmake:1-686](), [dtool/LocalSetup.cmake:1-237](), [dtool/dtool_config.h.in:1-255]()

### Key Configuration Options

#### Debug and Profiling Options

| CMake Option | Macro | Purpose |
|--------------|-------|---------|
| `DO_MEMORY_USAGE` | `DO_MEMORY_USAGE` | Track memory usage and leaks |
| `DO_COLLISION_RECORDING` | `DO_COLLISION_RECORDING` | Enable collision debugging |
| `DO_PSTATS` | `DO_PSTATS` | Enable PStats profiling |
| `DO_DCAST` | `DO_DCAST` | Safe typecast checking |
| `NOTIFY_DEBUG` | `NOTIFY_DEBUG` | Keep debug/spam messages |

**Sources:** [dtool/Config.cmake:323-356]()

#### Threading Configuration

| CMake Option | Macro | Purpose |
|--------------|-------|---------|
| `HAVE_THREADS` | `HAVE_THREADS` | Enable threading support |
| `SIMPLE_THREADS` | `SIMPLE_THREADS` | Use simulated threads |
| `DEBUG_THREADS` | `DEBUG_THREADS` | Enable thread debugging |
| `DO_PIPELINING` | `DO_PIPELINING` | Enable pipelined rendering |

**Sources:** [dtool/Config.cmake:625-672](), [dtool/dtool_config.h.in:88-139]()

#### Memory Allocation Options

| CMake Option | Purpose |
|--------------|---------|
| `USE_MEMORY_MIMALLOC` | Use mimalloc allocator (recommended on Windows) |
| `USE_MEMORY_DLMALLOC` | Use dlmalloc allocator |
| `USE_MEMORY_PTMALLOC2` | Use ptmalloc2 allocator |
| `USE_DELETED_CHAIN` | Fast re-use of allocated blocks |

**Sources:** [dtool/Config.cmake:361-426]()

## Python Environment Configuration

Panda3D's Python integration requires specific environment setup for module loading and installation paths.

### Python Path Configuration

```mermaid
graph TB
    subgraph "CMake Detection"
        FindPython["find_package(Python)<br/>dtool/Package.cmake"]
        PythonConfig["Python Configuration:<br/>PYTHON_EXECUTABLE<br/>PYTHON_INCLUDE_DIRS<br/>PYTHON_VERSION_STRING"]
    end
    
    subgraph "Installation Paths"
        LibDir["PYTHON_LIB_INSTALL_DIR<br/>Architecture-independent"]
        ArchDir["PYTHON_ARCH_INSTALL_DIR<br/>Architecture-dependent"]
        ExtSuffix["PYTHON_EXTENSION_SUFFIX<br/>.so / .pyd / .dylib"]
    end
    
    subgraph "Platform Detection"
        WheelPlatform["PYTHON_PLATFORM_TAG<br/>manylinux_*<br/>win-amd64<br/>macosx-*"]
    end
    
    FindPython --> PythonConfig
    PythonConfig --> LibDir
    PythonConfig --> ArchDir
    PythonConfig --> ExtSuffix
    PythonConfig --> WheelPlatform
    
    LibDir --> InstallPure["Install pure Python:<br/>direct/"]
    ArchDir --> InstallExt["Install extensions:<br/>panda3d.core"]
```

**Sources:** [dtool/Package.cmake:181-442]()

### Python Module Structure

Python extensions are built with specific naming and placement:

| Module | Type | Location | Suffix |
|--------|------|----------|--------|
| `panda3d.core` | Extension | `PYTHON_ARCH_INSTALL_DIR/panda3d/` | `PYTHON_EXTENSION_SUFFIX` |
| `panda3d.direct` | Extension | `PYTHON_ARCH_INSTALL_DIR/panda3d/` | `PYTHON_EXTENSION_SUFFIX` |
| `direct.*` | Pure Python | `PYTHON_LIB_INSTALL_DIR/direct/` | `.py` |
| `pandac.*` | Pure Python | `PYTHON_LIB_INSTALL_DIR/pandac/` | `.py` (deprecated) |

**Sources:** [dtool/Package.cmake:335-342](), [cmake/macros/Python.cmake:1-238]()

### Windows DLL Path Handling

On Windows, Python extensions need to locate dependent DLLs at runtime:

```python
# Generated in panda3d/__init__.py
def _fixup_dlls():
    # Add DLL directory for Python 3.8+
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(dll_path)
    else:
        # Add to PATH for older Python
        os.environ['PATH'] = dll_path + os.pathsep + os.environ['PATH']
```

**Sources:** [cmake/templates/win32_python/__init__.py:1-24](), [panda/CMakeLists.txt:113-128]()

## Platform-Specific Configuration

### Path Separators

```mermaid
graph LR
    Platform{"Platform"}
    
    Platform -->|Windows| Win["DEFAULT_PATHSEP = ;<br/>Uses semicolon"]
    Platform -->|Unix/Linux/macOS| Unix["DEFAULT_PATHSEP = :<br/>Uses colon"]
    
    Win --> Usage["Path lists:<br/>C:\path1;C:\path2"]
    Unix --> Usage2["Path lists:<br/>/path1:/path2"]
```

**Sources:** [dtool/Config.cmake:63-67]()

### Default PRC Directories

| Platform | Default Path | Meaning |
|----------|-------------|---------|
| Unix | `<auto>etc/panda3d` | Search upward for `etc/panda3d/` |
| Windows | `<auto>etc` | Search upward for `etc/` |

The `<auto>` mechanism locates the directory containing `libpandaexpress` (or `libpandaexpress.dll`) and searches parent directories for the `etc` folder.

**Sources:** [dtool/Config.cmake:82-91]()

## PRC Encryption and Security

The PRC system supports encrypted configuration files and signed PRC files for trusted configuration.

### Encrypted PRC Files

```mermaid
graph LR
    PlainPRC["*.prc<br/>Plain text"]
    EncryptedPRC["*.prc.pe<br/>Encrypted"]
    
    Key["PRC_ENCRYPTION_KEY<br/>Compile-time key"]
    
    PlainPRC --> ConfigPageManager
    EncryptedPRC --> Decrypt["Decrypt with key"]
    Key --> Decrypt
    Decrypt --> ConfigPageManager
    
    ConfigPageManager["ConfigPageManager<br/>Loads configuration"]
```

Configuration options:
- `PRC_ENCRYPTED_PATTERNS` - File patterns for encrypted files (default: `*.prc.pe`)
- `PRC_ENCRYPTION_KEY` - Encryption key compiled into the engine

**Sources:** [dtool/Config.cmake:124-136]()

### Signed PRC Files

Certain configuration variables can be restricted to signed PRC files only:

| Option | Purpose |
|--------|---------|
| `PRC_PUBLIC_KEYS_FILENAME` | Public key file for signature verification |
| `PRC_RESPECT_TRUST_LEVEL` | Enable trust level enforcement (default: ON in Release builds) |
| `PRC_DCONFIG_TRUST_LEVEL` | Trust level for legacy config variables |
| `PRC_INC_TRUST_LEVEL` | Global trust level increment |

**Sources:** [dtool/Config.cmake:161-214]()

## Configuration at Runtime

Applications access configuration through the PRC system's API:

### C++ Access

```cpp
// Using ConfigVariable classes
ConfigVariableBool show_frame_rate("show-frame-rate", false);
if (show_frame_rate) {
    // Display frame rate
}

// Direct lookup
ConfigPageManager *mgr = ConfigPageManager::get_global_ptr();
ConfigPage *page = mgr->make_explicit_page("my-config");
page->read_prc("win-size 1280 720");
```

### Python Access

```python
# Using loadPrcFile
from panda3d.core import loadPrcFile
loadPrcFile("/path/to/config.prc")

# Using loadPrcFileData
from panda3d.core import loadPrcFileData
loadPrcFileData("", "win-size 1280 720")

# Accessing variables
from panda3d.core import ConfigVariableBool
show_fps = ConfigVariableBool("show-frame-rate")
print(show_fps.get_value())
```

**Sources:** [dtool/src/prc/config_prc.h](), [panda/src/putil/load_prc_file.h]()

## Integration with Build System

The configuration system integrates with CMake's package discovery:

```mermaid
graph TB
    subgraph "Package Discovery"
        FindPackage["find_package()<br/>dtool/Package.cmake"]
        ThirdParty["THIRDPARTY_DIRECTORY<br/>Optional override"]
    end
    
    subgraph "Package Configuration"
        PackageOption["package_option()<br/>cmake/macros/PackageConfig.cmake"]
        PKGNS["PKG:: namespace<br/>Imported targets"]
    end
    
    subgraph "Generated Config"
        HAVE["HAVE_* macros<br/>dtool_config.h"]
        PandaPackages["Panda3DPackages.cmake<br/>For downstream projects"]
    end
    
    FindPackage --> PackageOption
    ThirdParty --> FindPackage
    PackageOption --> PKGNS
    PackageOption --> HAVE
    
    PKGNS --> ComponentLibs["Component Libraries<br/>link to PKG::*"]
    HAVE --> ConditionalCode["#ifdef HAVE_OPENGL<br/>Conditional compilation"]
    
    PackageOption --> PandaPackages
```

Each third-party dependency is wrapped in a `PKG::` namespace target that is always defined, even if the package is not found. This allows unconditional linking while enabling/disabling features at compile time.

**Sources:** [dtool/Package.cmake:1-924](), [cmake/macros/PackageConfig.cmake:1-504]()

### Package Option Example

```cmake
package_option(ZLIB
  "Enables support for compression of Panda assets."
  IMPORTED_AS ZLIB::ZLIB)

# Later, always safe to link:
target_link_libraries(p3express PKG::ZLIB)

# Conditional compilation in C++:
#ifdef HAVE_ZLIB
  // Compression code
#endif
```

**Sources:** [dtool/Package.cmake:481-488](), [cmake/macros/PackageConfig.cmake:70-231]()

## Summary

Panda3D's configuration system operates on three levels:

1. **Build-time:** CMake configures features, packages, and generates `dtool_config.h`
2. **Startup:** PRC system loads configuration files from environment-specified paths
3. **Runtime:** Applications query `ConfigVariable` objects for current values

This architecture allows:
- Compile-time feature selection based on available dependencies
- User-controlled runtime configuration through PRC files
- Dynamic configuration changes during execution
- Platform-specific defaults and paths
- Secure configuration through encryption and signing

For specific configuration variables and PRC file format, see [Runtime Configuration](#8.1). For asset loading from archives, see [Virtual File System](#8.2).

**Sources:** [dtool/Config.cmake](), [dtool/src/prc/](), [dtool/Package.cmake](), [cmake/macros/PackageConfig.cmake]()

---

# Page: Runtime Configuration

# Runtime Configuration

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

</details>



Runtime configuration in Panda3D refers to the system that allows you to customize the engine's behavior without recompiling the source code. This is primarily managed through configuration variables that can be set through configuration files, environment variables, or programmatically at runtime.

## Overview of Configuration System

Panda3D's PRC (Panda Runtime Configuration) system loads settings from multiple sources with a well-defined precedence order. The system is accessible from both C++ and Python through strongly-typed configuration variable classes.

**Architecture: PRC Configuration Flow**

```mermaid
flowchart TD
    subgraph Sources["Configuration Sources (Lowest to Highest Priority)"]
        A["*.prc files<br/>(PRC_DIR, PRC_PATH)"]
        B["*.prc.pe files<br/>(encrypted)"]
        C["Environment Variables"]
        D["Command-line load-prc-file"]
        E["Programmatic<br/>ConfigPage::make_page()"]
    end
    
    A --> F["ConfigPageManager"]
    B --> F
    C --> F
    D --> F
    E --> F
    
    F -->|"make_declaration()"| G["ConfigDeclaration"]
    G -->|stored in| H["ConfigPage"]
    H -->|registered in| F
    
    F -->|"make_variable()"| I["ConfigVariableCore"]
    I -->|accessed via| J["ConfigVariable*<br/>(Bool/Int/String/etc)"]
    
    J -->|"get_value()"| K["Application Code"]
    K -->|"set_value()"| J
```

Sources: [dtool/src/prc/configPageManager.h:1-120](), [dtool/src/prc/configPage.h:1-150](), [dtool/src/prc/configDeclaration.h:1-100](), [dtool/src/prc/configVariableCore.h:1-150](), [dtool/Config.cmake:70-214]()

## Configuration Files (.prc)

PRC (Panda Runtime Configuration) files are plain text files containing variable assignments. They are the primary mechanism for configuring Panda3D without recompiling.

### PRC File Format

Each line in a PRC file follows this syntax:
```
variable-name value
# Comments start with hash
```

Example Config.prc:
```
# Window settings
window-title My Panda3D Application
win-size 1920 1080
fullscreen false

# Audio settings
audio-library-name p3openal_audio
audio-volume 0.8

# Model search paths
model-path $MAIN_DIR/models
model-path /usr/share/panda3d/models
```

### Compile-Time PRC Configuration

The PRC system's behavior is configured at compile time via CMake options in [dtool/Config.cmake:70-214]():

| CMake Variable | Default | Description |
|----------------|---------|-------------|
| `DEFAULT_PRC_DIR` | `<auto>etc` (Unix) or `<auto>etc/panda3d` | Default directory for Config.prc if no env vars set |
| `PRC_DIR_ENVVARS` | `PANDA_PRC_DIR` | Space-separated env var names containing a single directory |
| `PRC_PATH_ENVVARS` | `PANDA_PRC_PATH` | Space-separated env var names containing pathsep-separated directories |
| `PRC_PATTERNS` | `*.prc` | Filename patterns for PRC files |
| `PRC_ENCRYPTED_PATTERNS` | `*.prc.pe` | Filename patterns for encrypted PRC files |
| `PRC_ENCRYPTION_KEY` | (empty) | Hard-coded encryption key for encrypted PRC files |
| `PRC_EXECUTABLE_PATTERNS` | (empty) | Patterns for executable config scripts |
| `PRC_EXECUTABLE_ARGS_ENVVAR` | `PANDA_PRC_XARGS` | Env var with args for executable config scripts |
| `PRC_PUBLIC_KEYS_FILENAME` | (empty) | File containing public keys for signed PRC files |
| `PRC_RESPECT_TRUST_LEVEL` | ON (Release), OFF (Debug) | Enable trust level checking for config variables |

These are compiled into [dtool/src/prc/prc_parameters.h]() and cannot be changed at runtime.

**PRC Search Path Resolution**

```mermaid
flowchart TD
    Start["ConfigPageManager::search_prc_path()"] --> CheckEnv["Check PRC_DIR_ENVVARS<br/>(e.g., PANDA_PRC_DIR)"]
    
    CheckEnv -->|Found| DirSearch["Search single directory"]
    CheckEnv -->|Not found| CheckPath["Check PRC_PATH_ENVVARS<br/>(e.g., PANDA_PRC_PATH)"]
    
    CheckPath -->|Found| PathSearch["Search colon/semicolon-<br/>separated paths"]
    CheckPath -->|Not found| DefaultDir["Use DEFAULT_PRC_DIR<br/>(e.g., &lt;auto&gt;etc)"]
    
    DefaultDir --> AutoResolve["Resolve &lt;auto&gt; prefix:<br/>Walk up from libpandaexpress<br/>looking for 'etc' directory"]
    
    DirSearch --> ScanFiles["Scan for PRC_PATTERNS<br/>(*.prc by default)"]
    PathSearch --> ScanFiles
    AutoResolve --> ScanFiles
    
    ScanFiles --> LoadFiles["Load matching files via<br/>ConfigPageManager::read_prc_file()"]
    LoadFiles --> ParseFile["Parse declarations in<br/>ConfigPage::read_prc()"]
```

Sources: [dtool/Config.cmake:70-214](), [dtool/src/prc/configPageManager.h:50-120](), [dtool/src/prc/configPage.h:80-150]()

### PRC File Loading and Precedence

Configuration declarations have a strict precedence order, with later sources overriding earlier ones:

1. **Implicit PRC files** - Automatically discovered via search paths (lowest priority)
2. **Explicit load-prc-file** - Loaded via command-line or code
3. **Environment variables** - Set in the process environment
4. **Programmatic ConfigPage** - Created via `ConfigPage::make_page()`
5. **Direct variable assignment** - `ConfigVariable::set_value()` (highest priority)

Within each category, files loaded later override earlier files. The `ConfigDeclaration::get_page()` and `ConfigDeclaration::get_decl_seq()` methods determine ordering.

Sources: [dtool/src/prc/configPageManager.h:1-120](), [dtool/src/prc/configDeclaration.h:1-100](), [dtool/src/prc/configPage.h:1-150]()

## Configuration Variables

Configuration variables provide strongly-typed access to PRC settings. Each variable type is implemented as a C++ class that wraps a `ConfigVariableCore` object.

### ConfigVariable Class Hierarchy

**ConfigVariable Type System**

```mermaid
classDiagram
    ConfigVariableBase <|-- ConfigVariable
    ConfigVariable <|-- ConfigVariableBool
    ConfigVariable <|-- ConfigVariableInt
    ConfigVariable <|-- ConfigVariableInt64
    ConfigVariable <|-- ConfigVariableDouble
    ConfigVariable <|-- ConfigVariableString
    ConfigVariable <|-- ConfigVariableFilename
    ConfigVariable <|-- ConfigVariableEnum
    ConfigVariable <|-- ConfigVariableList
    ConfigVariable <|-- ConfigVariableSearchPath
    
    ConfigVariableBase --> ConfigVariableCore
    ConfigVariableCore --> ConfigVariableManager
    ConfigVariableCore --> ConfigDeclaration
    
    class ConfigVariableBase {
        +get_name()
        +is_closed()
        +get_trust_level()
        +is_dynamic()
    }
    
    class ConfigVariable {
        +get_value()
        +get_default_value()
        +set_value()
        +clear_local_value()
    }
    
    class ConfigVariableCore {
        +make_declaration()
        +set_default_value()
        +get_declaration()
    }
```

Sources: [dtool/src/prc/configVariableBase.h:1-100](), [dtool/src/prc/configVariable.h:1-80](), [dtool/src/prc/configVariableCore.h:1-150](), [dtool/src/prc/configVariableBool.h:1-80](), [dtool/src/prc/configVariableInt.h:1-80](), [dtool/src/prc/configVariableDouble.h:1-80](), [dtool/src/prc/configVariableString.h:1-80]()

### Configuration Variable Types

| C++ Class | Python Binding | Default Type | Usage Example |
|-----------|----------------|--------------|---------------|
| `ConfigVariableBool` | `ConfigVariableBool` | `bool` | `fullscreen`, `gl-debug` |
| `ConfigVariableInt` | `ConfigVariableInt` | `int` | `win-size`, `audio-cache-limit` |
| `ConfigVariableInt64` | `ConfigVariableInt64` | `int64_t` | Large integer values |
| `ConfigVariableDouble` | `ConfigVariableDouble` | `double` | `audio-volume`, `fov` |
| `ConfigVariableString` | `ConfigVariableString` | `string` | `window-title`, `audio-library-name` |
| `ConfigVariableFilename` | `ConfigVariableFilename` | `Filename` | `model-cache-dir` |
| `ConfigVariableEnum<T>` | N/A | `enum T` | Type-safe enum values (C++ only) |
| `ConfigVariableList` | `ConfigVariableList` | `vector<string>` | `aux-display`, `notify-level` |
| `ConfigVariableSearchPath` | `ConfigVariableSearchPath` | `DSearchPath` | `model-path`, `plugin-path` |

Sources: [dtool/src/prc/configVariableBool.h:1-80](), [dtool/src/prc/configVariableInt.h:1-80](), [dtool/src/prc/configVariableInt64.h:1-80](), [dtool/src/prc/configVariableDouble.h:1-80](), [dtool/src/prc/configVariableString.h:1-80](), [dtool/src/prc/configVariableFilename.h:1-80](), [dtool/src/prc/configVariableEnum.h:1-100](), [dtool/src/prc/configVariableList.h:1-100](), [dtool/src/prc/configVariableSearchPath.h:1-100]()

### Accessing Configuration Variables

**C++ API:**
```cpp
#include "configVariableBool.h"
#include "configVariableString.h"

// Read with default value
bool fullscreen = ConfigVariableBool("fullscreen", false);
std::string title = ConfigVariableString("window-title", "Panda3D");

// Modify value
ConfigVariableString window_title("window-title");
window_title.set_value("My Application");

// Clear local override (revert to PRC value)
window_title.clear_local_value();
```

**Python API:**
```python
from panda3d.core import ConfigVariableBool, ConfigVariableString

# Read with default value
fullscreen = ConfigVariableBool('fullscreen', False).getValue()
title = ConfigVariableString('window-title', 'Panda3D').getValue()

# Modify value
window_title = ConfigVariableString('window-title')
window_title.setValue('My Application')

# Clear local override
window_title.clearLocalValue()
```

**ConfigVariableList for Multi-Value Variables:**
```cpp
#include "configVariableList.h"

ConfigVariableList notify_level("notify-level");
for (size_t i = 0; i < notify_level.get_num_values(); ++i) {
  std::string value = notify_level.get_string_value(i);
  // Process each notify-level declaration
}
```

Sources: [dtool/src/prc/configVariableBool.h:1-80](), [dtool/src/prc/configVariableString.h:1-80](), [dtool/src/prc/configVariableList.h:1-100]()

### Variable Trust Levels and Security

When `PRC_RESPECT_TRUST_LEVEL` is enabled (typically in Release builds), configuration variables can have trust level restrictions. This prevents untrusted PRC files from modifying sensitive settings.

**Trust Level System:**

```mermaid
flowchart LR
    PRC["PRC File"] -->|"signed with<br/>private key"| Sig["Digital Signature"]
    Sig -->|"verified with<br/>PRC_PUBLIC_KEYS_FILENAME"| Level["Trust Level 1+"]
    
    UnsignedPRC["Unsigned PRC"] --> TrustLevel0["Trust Level 0"]
    
    ConfigVar["ConfigVariable"] -->|"has_trust_level()"| RequiredLevel["Required Trust Level"]
    
    Level -->|"Allow if ≥ required"| Set["set_value() succeeds"]
    TrustLevel0 -->|"Block if < required"| Block["set_value() ignored"]
```

A `ConfigVariable` defined in code can specify a minimum trust level. Only declarations from PRC files with sufficient trust can modify it. Use `ConfigVariable::get_trust_level()` to check the current effective trust level.

Sources: [dtool/Config.cmake:168-208](), [dtool/src/prc/configVariableCore.h:1-150](), [dtool/src/prc/configDeclaration.h:1-100]()

## Environment Variables for PRC

Environment variables control PRC file discovery and can also override configuration settings directly.

### PRC Discovery Environment Variables

These environment variables are configured at compile time and control where PRC files are loaded from:

| Environment Variable | Configured By | Purpose |
|----------------------|---------------|---------|
| `PANDA_PRC_DIR` | `PRC_DIR_ENVVARS` | Single directory to search for *.prc files |
| `PANDA_PRC_PATH` | `PRC_PATH_ENVVARS` | Colon/semicolon-separated list of directories |
| `PANDA_PRC_XARGS` | `PRC_EXECUTABLE_ARGS_ENVVAR` | Arguments for executable config scripts |

These variable names can be customized at compile time via [dtool/Config.cmake:106-159]().

### Direct Environment Variable Configuration

You can also set any configuration variable directly via environment:
```bash
# Unix/Linux/macOS
export window_title="My Game"
export fullscreen="1"

# Windows
set window_title=My Game
set fullscreen=1
```

Environment variables are checked by `ConfigPageManager` and converted to declarations. Underscores in environment variable names are converted to hyphens in variable names (e.g., `window_title` → `window-title`).

### ExecutionEnvironment API

The `ExecutionEnvironment` class provides cross-platform access to environment variables with variable expansion support:

**Environment Variable Operations:**

```mermaid
flowchart TD
    App["Application Code"] --> GetEnv["ExecutionEnvironment::<br/>get_environment_variable(name)"]
    App --> SetEnv["ExecutionEnvironment::<br/>set_environment_variable(name, value)"]
    App --> HasEnv["ExecutionEnvironment::<br/>has_environment_variable(name)"]
    App --> Expand["ExecutionEnvironment::<br/>expand_string(str)"]
    
    GetEnv --> OSEnv["Process Environment<br/>(getenv/GetEnvironmentVariable)"]
    SetEnv --> OSEnv
    HasEnv --> OSEnv
    
    Expand -->|"$VAR or ${VAR}"| Recursive["Recursive expansion"]
    Recursive -->|"${VAR:default}"| WithDefault["Default value support"]
    WithDefault --> Result["Expanded string"]
```

**Usage:**
```cpp
#include "executionEnvironment.h"

// Get environment variable
std::string home = ExecutionEnvironment::get_environment_variable("HOME");

// Set environment variable
ExecutionEnvironment::set_environment_variable("MY_VAR", "value");

// Check if variable exists
bool has_var = ExecutionEnvironment::has_environment_variable("MY_VAR");

// Expand string with $VAR or ${VAR} syntax
std::string path = ExecutionEnvironment::expand_string("$HOME/models");
```

Sources: [dtool/src/dtoolutil/executionEnvironment.h:1-150](), [dtool/src/dtoolutil/executionEnvironment.cxx:162-442](), [dtool/Config.cmake:106-159]()

## Loading PRC Files Programmatically

PRC files can be loaded at runtime through the `ConfigPageManager` API.

### ConfigPageManager Operations

**Loading PRC Files:**

```mermaid
flowchart TD
    App["Application"] --> LoadFile["ConfigPageManager::<br/>get_global_ptr()-><br/>load_implicit_pages()"]
    App --> LoadExplicit["load_explicit(filename)"]
    App --> MakePage["ConfigPage::make_page(name)"]
    
    LoadFile --> SearchPath["Search PRC_DIR,<br/>PRC_PATH, DEFAULT_PRC_DIR"]
    SearchPath --> ReadFile["read_prc_file(filename)"]
    
    LoadExplicit --> ReadFile
    
    ReadFile --> Parse["ConfigPage::read_prc(istream)"]
    Parse --> CreateDecls["Create ConfigDeclaration<br/>objects"]
    CreateDecls --> Register["Register in ConfigPageManager"]
    
    MakePage --> EmptyPage["Create empty ConfigPage"]
    EmptyPage --> AddDecls["make_declaration(var, value)"]
    AddDecls --> Register
```

**C++ Example:**
```cpp
#include "configPageManager.h"
#include "configPage.h"
#include "load_prc_file.h"

// Load a specific PRC file
ConfigPage *page = load_prc_file_data("", 
  "window-title Custom Title\n"
  "fullscreen true\n");

// Or load from file
page = load_prc_file(Filename("my_config.prc"));

// Create page programmatically
ConfigPage *my_page = ConfigPage::make_page("MySettings");
my_page->make_declaration("window-title", "My Game");
my_page->make_declaration("fullscreen", "false");

// Reload all implicit pages (re-scan directories)
ConfigPageManager::get_global_ptr()->reload_implicit_pages();
```

**Python Example:**
```python
from panda3d.core import load_prc_file_data, load_prc_file, Filename

# Load from string
page = load_prc_file_data("", """
window-title Custom Title
fullscreen true
""")

# Load from file
page = load_prc_file(Filename("my_config.prc"))
```

Sources: [dtool/src/prc/configPageManager.h:1-120](), [dtool/src/prc/configPage.h:1-150](), [panda/src/putil/load_prc_file.h:1-50]()

## Notify System Configuration

The notify system uses PRC variables to control logging and debug output. These variables follow a special pattern.

### Notify Configuration Pattern

**Notify Level Variables:**

| Variable Pattern | Values | Description |
|------------------|--------|-------------|
| `notify-level` | `spam`, `debug`, `info`, `warning`, `error`, `fatal` | Global default notify level |
| `notify-level-{category}` | (same) | Per-category notify level |
| `notify-timestamp` | `0`/`1` | Include timestamps in output |
| `notify-output` | filename | Redirect notify output to file |

**Common Category Examples:**
- `notify-level-loader` - Model/texture loading messages
- `notify-level-display` - Window and graphics device messages  
- `notify-level-gsg` - GraphicsStateGuardian messages
- `notify-level-shader` - Shader compilation messages
- `notify-level-collide` - Collision detection messages

**C++ API:**
```cpp
#include "notifyCategory.h"

NotifyCategory *loader_cat = loader_cat();
loader_cat->info() << "Loading model: " << filename << std::endl;
loader_cat->warning() << "Texture not found: " << texname << std::endl;
```

The notify system reads these variables through the PRC system, allowing dynamic configuration of logging verbosity without recompilation.

Sources: [dtool/src/prc/notifyCategory.h:1-100](), [dtool/src/prc/notifySeverity.h:1-50](), [dtool/src/prc/pnotify.h:1-100]()

## Common Configuration Examples

Here are some common configuration settings you might use in your PRC files:

### Window and Display

```
window-title My Panda3D Application
win-size 1024 768
fullscreen false
framebuffer-hardware true
sync-video false
```

### Graphics and Rendering

```
basic-shaders-only false
gl-debug false
gl-version 3 2
gl-immutable-texture-storage true
gamma-adjust 1.0
```

### Audio

```
audio-library-name p3openal_audio
audio-volume 1.0
audio-cache-limit 15
```

### Performance

```
model-cache-dir .model-cache
model-cache-textures false
threading-model Cull/Draw
```

### Debugging

```
notify-level-* info
notify-level-collide debug
pstats-tasks true
pstats-gpu-timing true
```

These settings can be placed in your application's Config.prc file or set programmatically at runtime.

## Conclusion

Panda3D's runtime configuration system provides a flexible way to customize the engine's behavior through configuration files, environment variables, and programmatic settings. By understanding how the system works, you can effectively configure your application for different environments and requirements.

The core classes involved in this system are:
- `ConfigPageManager` - Manages configuration pages and loading PRC files
- `ExecutionEnvironment` - Provides access to environment variables and arguments
- `Filename` - Provides access to system directories
- `PandaSystem` - Provides version and capability information

With these tools, you can fully customize your Panda3D application's behavior at runtime.

---

# Page: Virtual File System

# File System Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/showbase/VFSImporter.py
- direct/src/stdpy/file.py
- direct/src/stdpy/glob.py
- tests/showbase/test_VFSImporter.py

</details>



This page documents Panda3D's file system handling mechanisms, including cross-platform filename manipulation, environment variables, file I/O operations, and the Virtual File System (VFS) integration. For information about Panda3D's asset management, see Asset Management [6](#6).

## Overview

Panda3D provides a comprehensive set of tools for handling file system operations across different platforms. The core components include:

1. The `Filename` class for platform-independent path manipulation
2. The `ExecutionEnvironment` class for accessing environment variables and paths
3. The Virtual File System (VFS) for abstracting file access
4. Python integration through `direct.stdpy` modules

These components work together to provide consistent file access regardless of the underlying operating system, and to enable features like mounting archives as virtual directories.

```mermaid
flowchart TB
    subgraph "Core File System Components"
        Filename["Filename Class\nPlatform-independent paths"]
        ExecEnv["ExecutionEnvironment Class\nEnvironment access"]
        VFS["VirtualFileSystem\nFile abstraction layer"]
    end

    subgraph "Python Integration"
        PyFile["direct.stdpy.file\nPython file API"]
        PyGlob["direct.stdpy.glob\nPython glob API"]
        VFSImporter["VFSImporter\nPython module loading"]
    end
    
    subgraph "Stream Implementations"
        PandaFS["PandaFileStream\nThread-aware file streams"]
    end

    Filename -- "provides path utilities to" --> VFS
    ExecEnv -- "resolves environment vars in" --> Filename
    VFS -- "operations abstraced by" --> PyFile
    PyFile -- "uses" --> PandaFS
    VFS -- "directory listing via" --> PyGlob
    VFS -- "module loading via" --> VFSImporter
```

Sources: [dtool/src/dtoolutil/filename.h:1-299](), [dtool/src/dtoolutil/executionEnvironment.h:1-108](), [direct/src/stdpy/file.py:1-363](), [direct/src/stdpy/glob.py:1-99](), [direct/src/showbase/VFSImporter.py:1-538]()

## Filename Class

The `Filename` class is the cornerstone of Panda3D's file system handling, providing platform-independent path manipulation and file operations. It serves as a bridge between Panda3D's internal path format (which uses forward slashes) and the platform-specific conventions.

### Key Capabilities

- Path manipulation (extracting directory, basename, extension)
- Path resolution and standardization
- Cross-platform path conversion
- File existence testing and metadata retrieval
- Stream opening for file I/O
- Support for special patterns like hash sequences

```mermaid
classDiagram
    class Filename {
        -string _filename
        -size_t _dirname_end
        -size_t _basename_start
        -size_t _basename_end
        -size_t _extension_start
        -size_t _hash_start
        -size_t _hash_end
        -int _flags
        +set_fullpath(string)
        +get_fullpath() string
        +set_dirname(string)
        +get_dirname() string
        +set_basename(string)
        +get_basename() string
        +get_extension() string
        +set_extension(string)
        +standardize()
        +make_absolute()
        +is_local() bool
        +exists() bool
        +is_directory() bool
        +open_read(ifstream&) bool
        +open_write(ofstream&) bool
        +from_os_specific(string) Filename
        +to_os_specific() string
    }
```

Sources: [dtool/src/dtoolutil/filename.h:29-44](), [dtool/src/dtoolutil/filename.h:45-290](), [dtool/src/dtoolutil/filename.I:1-629]()

### Path Conversion

The `Filename` class manages the conversion between Panda3D's internal path format and the platform's native format:

```mermaid
flowchart LR
    subgraph "Internal Format (Unix-style)"
        I_Path["/path/to/file.ext"]
    end
    
    subgraph "Windows Format"
        W_Path["C:\\path\\to\\file.ext"]
    end
    
    subgraph "macOS/Unix Format"
        U_Path["/path/to/file.ext"]
    end
    
    I_Path -- "to_os_specific()" --> W_Path
    I_Path -. "to_os_specific()" .-> U_Path
    W_Path -- "from_os_specific()" --> I_Path
    U_Path -. "from_os_specific()" .-> I_Path
```

Sources: [dtool/src/dtoolutil/filename.cxx:339-398](), [dtool/src/dtoolutil/filename.cxx:182-303]()

### Special Directories

The `Filename` class provides access to several special directories that are commonly needed:

| Method | Description | Platform-specific behavior |
|--------|-------------|----------------------------|
| `get_home_directory()` | User's home directory | Windows: My Documents folder<br>macOS: Home directory<br>Unix: $HOME |
| `get_temp_directory()` | System temp directory | Windows: TEMP folder<br>macOS/Unix: /tmp |
| `get_user_appdata_directory()` | User's app data | Windows: %LOCALAPPDATA%<br>macOS: ~/Library/Application Support<br>Unix: $XDG_DATA_HOME or ~/.local/share |
| `get_common_appdata_directory()` | Shared app data | Windows: %COMMONAPPDATA%<br>macOS: /Library/Application Support<br>Unix: /usr/share |

Sources: [dtool/src/dtoolutil/filename.cxx:489-718]()

## ExecutionEnvironment Class

The `ExecutionEnvironment` class provides access to environment variables, command-line arguments, and other information about the runtime environment. It's designed to be accessible at static initialization time, making it useful throughout the engine.

### Key Features

- Access to environment variables (`get_environment_variable()`, `set_environment_variable()`)
- String expansion with environment variable substitution (`expand_string()`)
- Command-line argument access (`get_num_args()`, `get_arg()`)
- Current working directory retrieval (`get_cwd()`)
- Binary name and path information (`get_binary_name()`, `get_dtool_name()`)

```mermaid
classDiagram
    class ExecutionEnvironment {
        -EnvironmentVariables _variables
        -CommandArguments _args
        -string _binary_name
        -string _dtool_name
        +static has_environment_variable(string) bool
        +static get_environment_variable(string) string
        +static set_environment_variable(string, string)
        +static expand_string(string) string
        +static get_num_args() size_t
        +static get_arg(size_t) string
        +static get_binary_name() string
        +static get_cwd() Filename
    }
```

Sources: [dtool/src/dtoolutil/executionEnvironment.h:1-108](), [dtool/src/dtoolutil/executionEnvironment.I:1-111]()

### Environment Variable Access

The `ExecutionEnvironment` provides methods to access both real environment variables and shadowed versions (stored only within Panda3D). It also defines some special variables like `HOME`, `TEMP`, `USER_APPDATA`, `COMMON_APPDATA`, and `MAIN_DIR` that map to the appropriate paths on the current platform.

Example variable expansion:
```
$HOME/projects/panda3d  →  /home/user/projects/panda3d
```

Sources: [dtool/src/dtoolutil/executionEnvironment.cxx:162-208](), [dtool/src/dtoolutil/executionEnvironment.cxx:290-441]()

## Virtual File System

Panda3D includes a Virtual File System (VFS) that provides an abstraction layer over the real file system. This allows for flexible file management, including:

- Mounting archive files (like .zip) as directories
- Redirecting file access to different locations
- Providing a consistent interface across platforms
- Supporting custom file system implementations

The VFS is accessed through the `VirtualFileSystem` singleton, which can be obtained with `VirtualFileSystem::get_global_ptr()`.

```mermaid
flowchart TB
    subgraph "Application"
        App["Application Code"]
    end
    
    subgraph "Python Layer"
        PyFile["direct.stdpy.file"]
    end
    
    subgraph "VFS Layer"
        VFS["VirtualFileSystem"]
        Mount1["Regular File Mount"]
        Mount2["ZIP Archive Mount"]
        Mount3["HTTP Mount"]
    end
    
    subgraph "Physical Layer"
        FS["Local Filesystem"]
        ZIP["ZIP Archives"]
        HTTP["Remote HTTP Server"]
    end
    
    App --> PyFile
    App --> VFS
    PyFile --> VFS
    VFS --> Mount1
    VFS --> Mount2
    VFS --> Mount3
    Mount1 --> FS
    Mount2 --> ZIP
    Mount3 --> HTTP
```

Sources: [direct/src/stdpy/file.py:1-21](), [panda/src/express/zipArchive.h:1-186](), [direct/src/showbase/VFSImporter.py:1-21]()

## Python Integration

Panda3D provides Python modules that reimplement standard Python file operations to work with Panda's VFS. These modules allow Python code to seamlessly interact with Panda3D's file system features.

### direct.stdpy.file

The `direct.stdpy.file` module reimplements Python's file I/O mechanisms using Panda's VFS. It provides functions like:

- `open()`: Opens a file using Panda's VFS
- `listdir()`: Lists contents of a directory
- `walk()`: Walks a directory tree
- `isfile()`, `isdir()`, `exists()`: File testing functions
- `getmtime()`, `getsize()`: File metadata functions

The implementation uses a `StreamIOWrapper` class to bridge between Python's file-like objects and Panda's stream classes.

Sources: [direct/src/stdpy/file.py:1-363]()

### direct.stdpy.glob

The `direct.stdpy.glob` module reimplements Python's glob module using Panda's VFS, providing functions for path pattern matching:

- `glob()`: Returns a list of matching paths
- `iglob()`: Returns an iterator of matching paths
- `has_magic()`: Tests if a pattern contains wildcard characters
- `escape()`: Escapes wildcard characters in a pattern

Sources: [direct/src/stdpy/glob.py:1-99]()

### VFSImporter

The `VFSImporter` module allows Python to import modules directly from Panda's VFS, including from mounted archive files. This enables Python code to be packaged inside archives and loaded at runtime.

Key features:
- Register hooks into Python's import system
- Support for importing from ZIP files mounted in the VFS
- Support for "shared packages" that can span multiple directories

```mermaid
flowchart TD
    subgraph "Python Import System"
        ImportStatement["import statement"]
        SysPath["sys.path"]
        SysMetaPath["sys.meta_path"]
    end
    
    subgraph "VFSImporter Components"
        VFSImporterClass["VFSImporter"]
        VFSLoader["VFSLoader"]
        VFSSharedImporter["VFSSharedImporter"]
    end
    
    subgraph "VFS"
        VFS["VirtualFileSystem"]
        MountPoints["Mount Points"]
    end
    
    ImportStatement --> SysMetaPath
    SysMetaPath --> VFSSharedImporter
    ImportStatement --> SysPath
    SysPath --> VFSImporterClass
    VFSImporterClass --> VFSLoader
    VFSLoader --> VFS
    VFSSharedImporter --> VFSImporterClass
    VFS --> MountPoints
```

Sources: [direct/src/showbase/VFSImporter.py:41-106](), [direct/src/showbase/VFSImporter.py:328-421](), [direct/src/showbase/VFSImporter.py:474-492]()

## Low-Level Stream Implementation

Panda3D provides custom file stream classes (`PandaFileStream`) that are optimized for Panda3D's threading model. These streams ensure that file I/O operations block only the current thread rather than the entire process.

### Stream Class Hierarchy

```mermaid
classDiagram
    class std_istream {
        <<STL>>
    }
    class std_ostream {
        <<STL>>
    }
    class std_iostream {
        <<STL>>
    }
    
    class PandaFileStreamBuf {
        +open(filename, mode)
        +close()
        +is_open() bool
        #seekoff() streampos
        #seekpos() streampos
        #overflow() int
        #sync() int
        #underflow() int
    }
    
    class IFileStream {
        +open(filename, mode)
        +close()
    }
    
    class OFileStream {
        +open(filename, mode)
        +close()
    }
    
    class FileStream {
        +open(filename, mode)
        +close()
    }
    
    std_istream <|-- IFileStream
    std_ostream <|-- OFileStream
    std_iostream <|-- FileStream
    
    IFileStream o-- PandaFileStreamBuf
    OFileStream o-- PandaFileStreamBuf
    FileStream o-- PandaFileStreamBuf
```

Sources: [dtool/src/dtoolutil/pandaFileStream.h:1-123](), [dtool/src/dtoolutil/pandaFileStreamBuf.h:1-107]()

### Newline Handling

The `PandaFileStreamBuf` class handles platform-specific newline conversions when opening files in text mode. It supports several newline modes:

1. `NM_native`: Use the platform's native newline convention
2. `NM_binary`: No newline conversion
3. `NM_msdos`: Use CRLF (`\r\n`)
4. `NM_unix`: Use LF (`\n`)
5. `NM_mac`: Use CR (`\r`)

Sources: [dtool/src/dtoolutil/pandaFileStreamBuf.cxx:522-627]()

## Common Tasks

### Opening and Reading Files

There are several ways to open and read files in Panda3D:

1. Using Filename and C++ streams:

```cpp
Filename filename("path/to/file.txt");
filename.set_text();  // For text files

std::ifstream file;
if (filename.open_read(file)) {
    // Read from file
    file.close();
}
```

2. Using direct.stdpy.file in Python:

```python
import direct.stdpy.file as file

with file.open("path/to/file.txt", "r") as f:
    content = f.read()
```

3. Using VirtualFileSystem directly:

```python
from panda3d.core import VirtualFileSystem

vfs = VirtualFileSystem.get_global_ptr()
vfile = vfs.get_file("path/to/file.txt")
if vfile:
    data = vfile.read_file(False)  # False for text mode
```

Sources: [dtool/src/dtoolutil/filename.h:208-226](), [direct/src/stdpy/file.py:21-145]()

### Working with Paths

The `Filename` class provides extensive functionality for path manipulation:

```python
from panda3d.core import Filename

# Create a filename from components
path = Filename("directory", "file.txt")

# Get components
dirname = path.get_dirname()      # "directory"
basename = path.get_basename()    # "file.txt"
extension = path.get_extension()  # ".txt"

# Convert between platform formats
os_path = path.to_os_specific()  # Platform-specific path
panda_path = Filename.from_os_specific(os_path)

# Test file properties
if path.exists():
    if path.is_directory():
        # It's a directory
    elif path.is_regular_file():
        # It's a file
```

Sources: [dtool/src/dtoolutil/filename.h:131-145](), [dtool/src/dtoolutil/filename.h:188-199]()

### Environment Variables

The `ExecutionEnvironment` class provides access to environment variables:

```python
from panda3d.core import ExecutionEnvironment

# Get an environment variable
home = ExecutionEnvironment.get_environment_variable("HOME")

# Set an environment variable
ExecutionEnvironment.set_environment_variable("MY_VAR", "value")

# Expand a string with variables
path = ExecutionEnvironment.expand_string("$HOME/projects")

# Get current working directory
cwd = ExecutionEnvironment.get_cwd()
```

Sources: [dtool/src/dtoolutil/executionEnvironment.h:41-60]()

### Virtual File System Operations

The VFS can be used to mount archives and work with virtual paths:

```python
from panda3d.core import VirtualFileSystem, Filename

vfs = VirtualFileSystem.get_global_ptr()

# Mount a ZIP archive
vfs.mount(Filename("archive.zip"), Filename("/mounts/archive"), 0)

# List directory contents
for filename in vfs.scan_directory("/mounts/archive"):
    print(filename.get_basename())

# Check if a file exists
if vfs.exists("/mounts/archive/file.txt"):
    # File exists in the archive
```

Sources: [direct/src/stdpy/file.py:285-354]()

## Conclusion

Panda3D's file system handling provides robust cross-platform file operations through several complementary systems. The `Filename` class provides platform-independent path manipulation, while the Virtual File System adds a powerful abstraction layer that supports features like archive mounting. The Python integration ensures that these features are seamlessly available to Python code, and the custom stream implementations optimize file I/O for Panda3D's threading model.

Understanding these systems is essential for effective file management in Panda3D applications, especially when dealing with assets and configuration files that need to work across different platforms.