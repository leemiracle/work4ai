<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 6 Building and Deployment · fetched 2026-11-13 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/CMakeLists.txt](Extras/CMakeLists.txt)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/Constraints/TestHingeTorque.cpp](examples/Constraints/TestHingeTorque.cpp)
- [examples/MultiBody/KinematicMultiBodyExample.cpp](examples/MultiBody/KinematicMultiBodyExample.cpp)
- [examples/MultiBody/KinematicMultiBodyExample.h](examples/MultiBody/KinematicMultiBodyExample.h)
- [examples/MultiBody/MultiDofDemo.cpp](examples/MultiBody/MultiDofDemo.cpp)
- [examples/MultiBody/TestJointTorqueSetup.cpp](examples/MultiBody/TestJointTorqueSetup.cpp)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf](examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf)
- [setup.py](setup.py)
- [src/BulletCollision/CMakeLists.txt](src/BulletCollision/CMakeLists.txt)
- [src/BulletDynamics/CMakeLists.txt](src/BulletDynamics/CMakeLists.txt)
- [src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h](src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h)
- [src/BulletSoftBody/CMakeLists.txt](src/BulletSoftBody/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/LinearMath/CMakeLists.txt](src/LinearMath/CMakeLists.txt)
- [src/LinearMath/btImplicitQRSVD.h](src/LinearMath/btImplicitQRSVD.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/btBulletDynamicsAll.cpp](src/btBulletDynamicsAll.cpp)

</details>



This document provides comprehensive information about building the Bullet Physics library from source and deploying it in various environments. It covers the CMake build system, the Premake build system, and Python package building (pybullet).

## Build Systems Overview

Bullet Physics supports multiple build systems to accommodate different development environments and platforms.

```mermaid
flowchart TD
    subgraph "Build Systems"
        CMake["CMake"]
        Premake["Premake4"]
        SetupPy["setup.py<br/>(Python package)"]
    end

    subgraph "Core Libraries"
        LinearMath["LinearMath"]
        BulletCollision["BulletCollision"]
        BulletDynamics["BulletDynamics"]
        BulletSoftBody["BulletSoftBody"]
        Bullet3Common["Bullet3Common"]
    end

    subgraph "Examples & Tools"
        ExampleBrowser["Example Browser"]
        SharedMemory["Shared Memory"]
        RobotSimulator["Robot Simulator"]
    end

    subgraph "Python Interface"
        PyBullet["pybullet"]
        EGLRenderer["eglRenderer"]
    end

    CMake -->|"Generates Build Files"| CoreLibs["Core Libraries"]
    CMake -->|"Builds"| Examples["Examples & Tools"]
    CMake -->|"Can Build"| Python["Python Interface"]
    
    Premake -->|"Generates Project Files"| CoreLibs
    Premake -->|"Builds"| Examples
    
    SetupPy -->|"Builds Python Extensions"| Python
    
    CoreLibs --> LinearMath & BulletCollision & BulletDynamics & BulletSoftBody & Bullet3Common
    Examples --> ExampleBrowser & SharedMemory & RobotSimulator
    Python --> PyBullet & EGLRenderer
```

Sources: [CMakeLists.txt:1-513](), [build3/premake4.lua:1-713](), [setup.py:1-538]()

## Prerequisites

Before building Bullet Physics, ensure you have the following prerequisites installed:

| Platform | Required Tools | Optional Dependencies |
|----------|----------------|----------------------|
| All Platforms | CMake 2.4.3 or higher | Python (for pybullet) |
| Windows | Visual Studio or MinGW | DirectX SDK |
| Linux | GCC/Clang, X11 development files | OpenGL, EGL for headless rendering |
| macOS | Xcode with command line tools | |

Sources: [CMakeLists.txt:1-20](), [build3/premake4.lua:1-30]()

## CMake Build System

The CMake build system is the primary method for building Bullet Physics. For details, see [CMake Build System](#6.1).

### Basic CMake Build Process

```mermaid
flowchart LR
    subgraph "CMake Build Process"
        ConfigStep["Configure<br/>cmake .."]
        GenStep["Generate<br/>Build Files"]
        BuildStep["Build<br/>cmake --build ."]
        InstallStep["Install<br/>cmake --install ."]
    end

    ConfigStep --> GenStep --> BuildStep --> InstallStep
    
    subgraph "Configuration Options"
        Precision["USE_DOUBLE_PRECISION"]
        SharedLibs["BUILD_SHARED_LIBS"]
        BuildBullet3["BUILD_BULLET3"]
        BuildPython["BUILD_PYBULLET"]
        BuildDemos["BUILD_BULLET2_DEMOS"]
        BuildExtras["BUILD_EXTRAS"]
        BuildTests["BUILD_UNIT_TESTS"]
    end
    
    ConfigStep -.->|"Sets Options"| Configuration
    
    subgraph "Build Artifacts"
        Libraries["Static/Shared Libraries"]
        Examples["Example Applications"]
        Tests["Unit Tests"]
        PythonModule["pybullet Module"]
    end
    
    BuildStep -.->|"Produces"| Libraries & Examples & Tests & PythonModule
```

Sources: [CMakeLists.txt:18-107](), [CMakeLists.txt:325-442]()

### Common CMake Build Options

Bullet Physics has numerous configuration options that can be enabled or disabled during the CMake configuration step:

| Option | Default | Description |
|--------|---------|-------------|
| `USE_DOUBLE_PRECISION` | OFF | Use double precision instead of single precision |
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static libraries |
| `BUILD_BULLET3` | ON | Build Bullet 3 libraries |
| `BUILD_BULLET2_DEMOS` | ON | Build Bullet 2 demos |
| `BUILD_PYBULLET` | OFF | Build Python bindings |
| `BUILD_EXTRAS` | ON | Build extra utilities |
| `BUILD_UNIT_TESTS` | ON | Build unit tests |
| `BUILD_OPENGL3_DEMOS` | ON | Build OpenGL3 demos |
| `USE_MSVC_RUNTIME_LIBRARY_DLL` | OFF | Use MSVC runtime library DLL |
| `USE_GRAPHICAL_BENCHMARK` | ON | Use graphical benchmark |
| `BULLET2_MULTITHREADING` | OFF | Enable multithreading support |

Sources: [CMakeLists.txt:26-95](), [CMakeLists.txt:129-229]()

### Building with CMake on Different Platforms

#### Linux/macOS

```bash
mkdir build
cd build
cmake ..
make -j$(nproc)
```

#### Windows (Visual Studio)

```bash
mkdir build
cd build
cmake -G "Visual Studio 16 2019" -A x64 ..
cmake --build . --config Release
```

#### Building Python Bindings with CMake

```bash
mkdir build
cd build
cmake -DBUILD_PYBULLET=ON -DPYTHON_VERSION_PYBULLET=3.x ..
make -j$(nproc)
```

Sources: [CMakeLists.txt:332-394]()

## Premake Build System

Bullet also supports the Premake build system, which is particularly useful for generating IDE project files.

### Using Premake

```mermaid
flowchart TD
    subgraph "Premake Build Process"
        direction LR
        PremakeScript["build3/premake4.lua"]
        PremakeCommand["premake4 command<br/>(vs2010, xcode4, gmake)"]
        ProjectFiles["Project Files<br/>(VS Solution, Xcode Project, Makefile)"]
        BuildTools["IDE or Build Tool<br/>(Visual Studio, Xcode, make)"]
        CompiledLibs["Compiled Libraries and<br/>Applications"]
    end
    
    PremakeScript --> PremakeCommand
    PremakeCommand --> ProjectFiles
    ProjectFiles --> BuildTools
    BuildTools --> CompiledLibs
    
    subgraph "Build Targets"
        BulletLibs["Bullet Libraries"]
        Examples["Examples"]
        Extras["Extras"]
        UnitTests["Unit Tests"]
    end
    
    CompiledLibs -.-> BulletLibs & Examples & Extras & UnitTests
```

Sources: [build3/premake4.lua:1-130](), [build3/premake4.lua:389-582]()

### Premake Commands

Generate project files for different platforms:

| Platform | Command | Output |
|----------|---------|--------|
| Windows | `premake4 vs2010` | Visual Studio 2010 solution files |
| macOS | `premake4 xcode4` | Xcode project files |
| Linux | `premake4 gmake` | GNU makefiles |
| iOS | `premake4 --ios xcode4` | iOS Xcode project files |

Sources: [build3/premake4.lua:9-55](), [build3/premake4.lua:443-474]()

### Common Premake Options

| Option | Description |
|--------|-------------|
| `--targetdir` | Set output directory for binaries |
| `--ios` | Enable iOS target (requires Xcode4) |
| `--enable_openvr` | Enable OpenVR support |
| `--enable_pybullet` | Enable Python bindings |
| `--noopengl3` | Disable OpenGL3 code |
| `--double` | Use double precision |
| `--no-demos` | Don't build demos |
| `--no-extras` | Don't build extras |
| `--no-bullet3` | Don't build bullet3 libs |

Sources: [build3/premake4.lua:29-384]()

## Python Package Building (pybullet)

Bullet Physics provides Python bindings through the pybullet package, which can be built and installed using Python's setuptools. For details, see [Python Package Building](#6.2).

### Building pybullet with setup.py

The `setup.py` script handles the compilation and packaging of the `pybullet` extension module. It includes a monkey-patch for `distutils.ccompiler.CCompiler.compile` to enable parallel compilation, leveraging multiple CPU cores for faster builds [setup.py:16-63]().

The build process defines several C++ preprocessor macros to configure features like double precision (`-DBT_USE_DOUBLE_PRECISION`), EGL renderer support (`-DEGL_ADD_PYTHON_INIT`), and threading (`-DBT_THREADSAFE=1`) [setup.py:72-80](). It also conditionally includes NumPy headers if available, enabling faster `getCameraImage` operations [setup.py:91-101]().

The `pybullet` extension is built from a comprehensive list of C++ source files, including core Bullet libraries (`src/btLinearMathAll.cpp`, `src/btBulletCollisionAll.cpp`, `src/btBulletDynamicsAll.cpp`), TinyRenderer components, SharedMemory client/server code, and various plugins [setup.py:112-190]().

```mermaid
flowchart TD
    subgraph "pybullet Build Process"
        PySetup["setup.py"]
        ParallelCompile["parallelCCompile<br/>(monkey-patch)"]
        BuildExt["Build Extension Module"]
        CompileStep["Compile C/C++ Files"]
        LinkStep["Link Libraries"]
        PackageStep["Package Files"]
        InstallStep["Install Package"]
    end
    
    PySetup --> ParallelCompile
    ParallelCompile --> BuildExt --> CompileStep --> LinkStep --> PackageStep --> InstallStep
    
    subgraph "Source Files"
        CoreSrc["Core Bullet Files<br/>src/btLinearMathAll.cpp<br/>src/btBulletCollisionAll.cpp<br/>src/btBulletDynamicsAll.cpp"]
        PyBindingSrc["Python Binding Files<br/>examples/pybullet/pybullet.c"]
        RendererSrc["Renderer Files<br/>examples/TinyRenderer/*.cpp"]
        SharedMemSrc["Shared Memory Files<br/>examples/SharedMemory/*.cpp"]
        PluginSrc["Plugin Files<br/>examples/SharedMemory/plugins/*Plugin.cpp"]
        ThirdPartySrc["Third Party Libs<br/>tinyxml2, minizip, zlib, stb_image"]
    end
    
    CompileStep -.->|"Compiles"| CoreSrc & PyBindingSrc & RendererSrc & SharedMemSrc & PluginSrc & ThirdPartySrc
    
    subgraph "Build Artifacts"
        PyBulletModule["pybullet.pyd/so"]
        EGLModule["eglRenderer.pyd/so"]
    end
    
    LinkStep -.->|"Produces"| PyBulletModule & EGLModule
```

Sources: [setup.py:1-126](), [setup.py:127-384](), [setup.py:385-538]()

### Installing pybullet

Building and installing the Python package:

```bash
# Install from PyPI
pip install pybullet

# Or build and install from source
python setup.py build
python setup.py install
```

### Python Package Features

The pybullet Python package provides:

1. Main module `pybullet`: Provides access to Bullet Physics simulation
2. Optional `eglRenderer` module: Headless rendering using EGL
3. Built-in examples and data in `pybullet_data`
4. Various connection methods:
   - Direct connection (in-process)
   - Shared memory
   - UDP/TCP network connections

Sources: [setup.py:479-522](), [setup.py:65-126]()

## Component Dependencies

Bullet libraries have dependencies on each other that affect the build and deployment process.

```mermaid
graph TD
    subgraph "Library Dependencies"
        LinearMath["LinearMath<br/>(Base library)"]
        Bullet3Common["Bullet3Common"]
        BulletCollision["BulletCollision"]
        BulletDynamics["BulletDynamics"]
        BulletSoftBody["BulletSoftBody"]
        BulletInverseDynamics["BulletInverseDynamics"]
    end
    
    BulletCollision -->|"depends on"| LinearMath
    Bullet3Common -->|"depends on"| LinearMath
    BulletDynamics -->|"depends on"| BulletCollision
    BulletSoftBody -->|"depends on"| BulletDynamics
    BulletInverseDynamics -->|"depends on"| LinearMath
    
    subgraph "Python Binding Dependencies"
        PyBullet["pybullet module"]
        EGLRenderer["eglRenderer module"]
    end
    
    PyBullet -->|"depends on"| LinearMath & Bullet3Common & BulletCollision & BulletDynamics & BulletSoftBody & BulletInverseDynamics
    EGLRenderer -->|"depends on"| LinearMath & Bullet3Common & BulletCollision
    
    subgraph "Applications"
        ExampleBrowser["Example Browser"]
        PhysicsServer["Physics Server"]
    end
    
    ExampleBrowser -->|"depends on"| LinearMath & Bullet3Common & BulletCollision & BulletDynamics & BulletSoftBody
    PhysicsServer -->|"depends on"| LinearMath & Bullet3Common & BulletCollision & BulletDynamics
```

Sources: [CMakeLists.txt:493-512](), [examples/ExampleBrowser/CMakeLists.txt:92-107](), [examples/pybullet/CMakeLists.txt:79-88]()

## Deployment and Integration

### CMake Integration

Bullet provides CMake configuration files for easy integration into other CMake projects:

```cmake
find_package(Bullet REQUIRED)
include_directories(${BULLET_INCLUDE_DIRS})
target_link_libraries(your_target ${BULLET_LIBRARIES})
```

Sources: [CMakeLists.txt:492-512]()

### Linking with Bullet Libraries

The main libraries that you'll need to link with are:

| Library | Purpose |
|---------|---------|
| LinearMath | Math utilities, vectors, matrices |
| Bullet3Common | Common utilities for Bullet 3 |
| BulletCollision | Collision detection |
| BulletDynamics | Rigid body dynamics |
| BulletSoftBody | Soft body physics |
| BulletInverseDynamics | Inverse dynamics computation |

Sources: [CMakeLists.txt:494-500]()

### Platform-Specific Deployment Notes

#### Windows

- Static linking to MSVC runtime is the default setting for better distribution
- When distributing DLLs, make sure they are in the same directory as the executable or in the system path
- Bullet version is included in library names in debug mode

#### Linux

- The libraries are installed to `/usr/local/lib` or a custom prefix by default
- Make sure to update ldconfig if needed
- A pkg-config file is provided for easier integration

#### macOS

- Framework builds are supported for cleaner macOS integration
- The Cocoa framework is required for windowed applications

Sources: [CMakeLists.txt:44-66](), [CMakeLists.txt:97-120](), [CMakeLists.txt:319-327](), [CMakeLists.txt:460-482]()

## Troubleshooting Common Build Issues

| Issue | Solution |
|-------|----------|
| "Cannot find LinearMath" | Make sure you're building all required components; check that BUILD_BULLET3 is enabled |
| "Python.h not found" | Set the correct Python include directory with -DPYTHON_INCLUDE_DIR |
| OpenGL/GLUT errors | Install the appropriate development packages or disable OpenGL demos with -DBUILD_OPENGL3_DEMOS=OFF |
| Linking errors in Visual Studio | Check that runtime library settings match (Debug/Release, /MT or /MD) |
| EGL-related errors | Install EGL development files or disable with -DBUILD_EGL=OFF |

Sources: [CMakeLists.txt:312-327](), [setup.py:91-101](), [build3/findOpenGLGlewGlut.lua:1-25]()

## Building for Specific Platforms

### Building for Windows

```bash
# Using CMake with Visual Studio
mkdir build
cd build
cmake -G "Visual Studio 16 2019" -A x64 ..
cmake --build . --config Release

# Using Premake
cd build3
premake4 vs2010
# Then open the solution in Visual Studio
```

### Building for Linux

```bash
# Using CMake
mkdir build
cd build
cmake ..
make -j$(nproc)

# Using Premake
cd build3
premake4 gmake
cd gmake
make -j$(nproc)
```

### Building for macOS

```bash
# Using CMake
mkdir build
cd build
cmake ..
make -j$(sysctl -n hw.physicalcpu)

# Using Premake
cd build3
premake4 xcode4
# Then open the project in Xcode
```

### Building for iOS

```bash
# Using Premake
cd build3
premake4 --ios xcode4
# Then open and build the project in Xcode
```

Sources: [build3/premake4.lua:443-474](), [CMakeLists.txt:44-66]()

## Double Precision vs. Single Precision

Bullet Physics can be built with either single or double precision floating-point numbers. This choice affects performance and numerical accuracy.

| Precision | CMake Option | Premake Option | Define | Recommended Use |
|-----------|--------------|----------------|--------|----------------|
| Single (default) | -DUSE_DOUBLE_PRECISION=OFF | (default) | | Games, real-time simulations |
| Double | -DUSE_DOUBLE_PRECISION=ON | --double | BT_USE_DOUBLE_PRECISION | Scientific simulations, robotics |

The precision is determined at compile time and affects the definition of `btScalar` type, which is used throughout the codebase [src/LinearMath/btScalar.h:35-42]().

Sources: [CMakeLists.txt:26-40](), [src/LinearMath/btScalar.h:35-42](), [build3/premake4.lua:367-371]()

## Conclusion

Bullet Physics provides flexible build and deployment options through multiple build systems. Whether you're using CMake, Premake, or Python's setup tools, you can customize the build process to fit your specific needs and target platforms. The modular architecture of Bullet allows you to select only the components you need, reducing dependencies and build times for specialized applications.

---

