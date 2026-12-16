# Page: Bullet Physics Overview

# Bullet Physics Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [build3/Android/jni/Android.mk](build3/Android/jni/Android.mk)
- [build3/Android/jni/Application.mk](build3/Android/jni/Application.mk)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/ExtendedTutorials/InclinedPlane.h](examples/ExtendedTutorials/InclinedPlane.h)
- [examples/ExtendedTutorials/MultiPendulum.h](examples/ExtendedTutorials/MultiPendulum.h)
- [examples/ExtendedTutorials/NewtonsCradle.h](examples/ExtendedTutorials/NewtonsCradle.h)
- [examples/ExtendedTutorials/NewtonsRopeCradle.h](examples/ExtendedTutorials/NewtonsRopeCradle.h)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/loadingBench.py](examples/pybullet/examples/loadingBench.py)
- [setup.py](setup.py)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)

</details>



Bullet Physics is a professional open-source physics engine providing 3D collision detection, rigid body dynamics, soft body simulation, and multi-body dynamics for games, visual effects, robotics, and machine learning. This overview introduces the core architecture, repository structure, and the interaction between major components.

## Purpose and Scope

This document provides a high-level explanation of the Bullet Physics library architecture and its primary simulation pipeline. It serves as the entry point for technical users to understand the system's modular design and the relationships between its core libraries.

For implementation details, building instructions, and directory structures, refer to:
- [Getting Started](#1.1) — Installation, build environments (CMake, vcpkg, pip), and precision/threading configuration.
- [Repository Layout and Data Assets](#1.2) — Detailed breakdown of `src/`, `examples/`, `Extras/`, and the model asset library.

## Key Features

- **Robust Collision Detection**: Support for primitive shapes, convex hulls, and concave triangle meshes [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:54-65]().
- **Articulated Dynamics**: Featherstone-based multi-body system for robotics [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:108-109]().
- **Deformable Physics**: Soft body and cloth simulation [src/BulletSoftBody/CMakeLists.txt:1-10]().
- **Flexible API**: Native C++ API and a feature-rich Python interface (`pybullet`) [examples/pybullet/pybullet.c:1-50]().
- **Cross-Platform Support**: Tested on Windows, Linux, macOS, iOS, and Android [README.md:37-40]().

## High-Level Architecture

Bullet is organized into a layered hierarchy where higher-level dynamics libraries build upon foundational mathematical and collision detection modules.

```mermaid
graph TB
    subgraph "Foundation Layer"
        LinearMath["LinearMath<br/>(btVector3, btTransform, btScalar)"]
    end

    subgraph "Collision Layer"
        BulletCollision["BulletCollision<br/>(Broadphase, Narrowphase, GJK/EPA)"]
    end

    subgraph "Dynamics Layer"
        BulletDynamics["BulletDynamics<br/>(btRigidBody, btTypedConstraint)"]
        BulletSoftBody["BulletSoftBody<br/>(Deformables, Cloth)"]
        BulletInverseDynamics["BulletInverseDynamics<br/>(Articulated Body Algorithms)"]
    end

    subgraph "Application Layer"
        PyBullet["pybullet<br/>(Python Bindings)"]
        ExampleBrowser["Example Browser<br/>(OpenGL Visualization)"]
    end

    LinearMath --> BulletCollision
    BulletCollision --> BulletDynamics
    BulletDynamics --> BulletSoftBody
    BulletDynamics --> BulletInverseDynamics
    BulletDynamics & BulletSoftBody --> PyBullet
    BulletDynamics --> ExampleBrowser
```

Sources:
- [src/btLinearMathAll.cpp:1-10](src/btLinearMathAll.cpp)
- [src/btBulletCollisionAll.cpp:1-10](src/btBulletCollisionAll.cpp)
- [src/btBulletDynamicsAll.cpp:1-10](src/btBulletDynamicsAll.cpp)
- [setup.py:112-114](setup.py)

## Core Library Components

### LinearMath
The foundational library providing SIMD-enabled math primitives and memory utilities. It defines `btScalar`, which can be toggled between `float` and `double` precision via the `BT_USE_DOUBLE_PRECISION` macro [src/LinearMath/btScalar.h:35-42](). It also includes the `btSerializer` for binary state persistence [src/LinearMath/btSerializer.h:65-66]().

### BulletCollision
Manages the collision pipeline. It uses `btCollisionObject` to represent entities in a `btCollisionWorld` [src/BulletCollision/CollisionDispatch/btCollisionObject.h:50-51](). It handles broadphase acceleration structures and narrowphase algorithms like GJK [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:21-29]().

### BulletDynamics
Extends collision objects into `btRigidBody` entities that respond to forces and constraints [src/BulletDynamics/Dynamics/btRigidBody.h:59-60](). It utilizes a `btConstraintSolver` (typically `btSequentialImpulseConstraintSolver`) to resolve contacts and joints [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:29-30]().

## Physics Simulation Pipeline

The `btDiscreteDynamicsWorld` coordinates the simulation step, moving from collision detection to constraint resolution and finally integration.

```mermaid
flowchart TD
    subgraph "Simulation Step (stepSimulation)"
        Predict["Predict Unconstrained Motion<br/>(Apply Gravity/Forces)"]
        Broadphase["Broadphase Collision<br/>(Update AABBs, Find Pairs)"]
        Narrowphase["Narrowphase Collision<br/>(Generate Contact Points)"]
        Islands["Island Management<br/>(Group Connected Bodies)"]
        Solve["Constraint Solver<br/>(Sequential Impulse/MLCP)"]
        Integrate["Integrate Transforms<br/>(Update Positions/Velocities)"]
    end

    Predict --> Broadphase
    Broadphase --> Narrowphase
    Narrowphase --> Islands
    Islands --> Solve
    Solve --> Integrate
```

Sources:
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:191-210](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:124-151](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp:100-103](src/BulletDynamics/Dynamics/btRigidBody.cpp)

## Client-Server Architecture

A defining feature of Bullet (specifically via `pybullet`) is its client-server model. This decouples the physics simulation logic from the user interface or scripting language, allowing the engine to run in a separate process or even on a remote machine.

```mermaid
graph LR
    subgraph "Client Space (Python/C++)"
        ClientAPI["b3RobotSimulatorClientAPI"]
        C_API["PhysicsClientC_API"]
    end

    subgraph "Transport Layer"
        Direct["Direct (In-Process)"]
        SharedMem["Shared Memory"]
        Network["UDP/TCP"]
    end

    subgraph "Server Space (C++)"
        CmdProc["PhysicsServerCommandProcessor"]
        DynWorld["btDiscreteDynamicsWorld"]
    end

    ClientAPI --> C_API
    C_API --> Direct & SharedMem & Network
    Direct & SharedMem & Network --> CmdProc
    CmdProc --> DynWorld
```

Sources:
- [examples/SharedMemory/PhysicsClientC_API.cpp:1-50](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:1-50](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [setup.py:127-142](setup.py)

## Licensing and Use Cases

Bullet is released under the **zlib license**, a permissive open-source license that allows for commercial use without requiring the source code of the application to be public [README.md:56-59]().

### Primary Use Cases:
- **Robotics**: Using `btMultiBody` and URDF importers for robot arm and gripper simulation [README.md:13-14]().
- **Machine Learning**: Integration with OpenAI Gym via `pybullet_envs` for reinforcement learning [README.md:18-22]().
- **Games/VR**: Real-time rigid body interaction with support for VR controllers (OpenVR) [CMakeLists.txt:31]().

## Next Steps

To begin working with the library, please see:
- [Getting Started](#1.1) to set up your build environment.
- [Repository Layout and Data Assets](#1.2) to understand where to find example code and 3D models.

Sources:
- [README.md:4-7](README.md)
- [src/LinearMath/btScalar.h:1-13](src/LinearMath/btScalar.h)
- [VERSION:1](VERSION)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/BulletRobotics/CMakeLists.txt](Extras/BulletRobotics/CMakeLists.txt)
- [Extras/BulletRobotics/bullet_robotics.pc.cmake](Extras/BulletRobotics/bullet_robotics.pc.cmake)
- [Extras/BulletRoboticsGUI/CMakeLists.txt](Extras/BulletRoboticsGUI/CMakeLists.txt)
- [Extras/InverseDynamics/btMultiBodyFromURDF.hpp](Extras/InverseDynamics/btMultiBodyFromURDF.hpp)
- [README.md](README.md)
- [VERSION](VERSION)
- [appveyor.yml](appveyor.yml)
- [build3/Android/jni/Android.mk](build3/Android/jni/Android.mk)
- [build3/Android/jni/Application.mk](build3/Android/jni/Application.mk)
- [build_cmake_pybullet_double.sh](build_cmake_pybullet_double.sh)
- [data/pantilt.urdf](data/pantilt.urdf)
- [data/reduced_beam/reduced_beam.urdf](data/reduced_beam/reduced_beam.urdf)
- [examples/BasicDemo/CMakeLists.txt](examples/BasicDemo/CMakeLists.txt)
- [examples/Benchmarks/BenchmarkDemo.cpp](examples/Benchmarks/BenchmarkDemo.cpp)
- [examples/Benchmarks/HaltonData.h](examples/Benchmarks/HaltonData.h)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/Constraints/ConstraintDemo.cpp](examples/Constraints/ConstraintDemo.cpp)
- [examples/Constraints/ConstraintPhysicsSetup.cpp](examples/Constraints/ConstraintPhysicsSetup.cpp)
- [examples/Constraints/ConstraintPhysicsSetup.h](examples/Constraints/ConstraintPhysicsSetup.h)
- [examples/Constraints/Dof6Spring2Setup.cpp](examples/Constraints/Dof6Spring2Setup.cpp)
- [examples/Constraints/Dof6Spring2Setup.h](examples/Constraints/Dof6Spring2Setup.h)
- [examples/ExtendedTutorials/InclinedPlane.h](examples/ExtendedTutorials/InclinedPlane.h)
- [examples/ExtendedTutorials/MultiPendulum.h](examples/ExtendedTutorials/MultiPendulum.h)
- [examples/ExtendedTutorials/NewtonsCradle.h](examples/ExtendedTutorials/NewtonsCradle.h)
- [examples/ExtendedTutorials/NewtonsRopeCradle.h](examples/ExtendedTutorials/NewtonsRopeCradle.h)
- [examples/ForkLift/ForkLiftDemo.cpp](examples/ForkLift/ForkLiftDemo.cpp)
- [examples/HelloWorld/CMakeLists.txt](examples/HelloWorld/CMakeLists.txt)
- [examples/Importers/ImportBsp/ImportBspExample.cpp](examples/Importers/ImportBsp/ImportBspExample.cpp)
- [examples/MultiBody/MultiDofDemo.h](examples/MultiBody/MultiDofDemo.h)
- [examples/MultiBody/TestJointTorqueSetup.h](examples/MultiBody/TestJointTorqueSetup.h)
- [examples/RenderingExamples/CoordinateSystemDemo.cpp](examples/RenderingExamples/CoordinateSystemDemo.cpp)
- [examples/RenderingExamples/RaytracerSetup.cpp](examples/RenderingExamples/RaytracerSetup.cpp)
- [examples/RenderingExamples/RenderInstancingDemo.cpp](examples/RenderingExamples/RenderInstancingDemo.cpp)
- [examples/RobotSimulator/CMakeLists.txt](examples/RobotSimulator/CMakeLists.txt)
- [examples/RobotSimulator/HelloBulletRobotics.cpp](examples/RobotSimulator/HelloBulletRobotics.cpp)
- [examples/SimpleOpenGL3/CMakeLists.txt](examples/SimpleOpenGL3/CMakeLists.txt)
- [examples/SoftDemo/SoftDemo.cpp](examples/SoftDemo/SoftDemo.cpp)
- [examples/Vehicles/Hinge2Vehicle.cpp](examples/Vehicles/Hinge2Vehicle.cpp)
- [examples/VoronoiFracture/VoronoiFractureDemo.cpp](examples/VoronoiFracture/VoronoiFractureDemo.cpp)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/loadingBench.py](examples/pybullet/examples/loadingBench.py)
- [setup.py](setup.py)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [test/BulletDynamics/CMakeLists.txt](test/BulletDynamics/CMakeLists.txt)
- [test/BulletDynamics/pendulum/CMakeLists.txt](test/BulletDynamics/pendulum/CMakeLists.txt)
- [test/BulletDynamics/test_btKinematicCharacterController.cpp](test/BulletDynamics/test_btKinematicCharacterController.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/InverseDynamics/CMakeLists.txt](test/InverseDynamics/CMakeLists.txt)
- [test/InverseDynamics/premake4.lua](test/InverseDynamics/premake4.lua)
- [test/InverseDynamics/test_dynABA_bulletVSrbdl.cpp](test/InverseDynamics/test_dynABA_bulletVSrbdl.cpp)
- [test/InverseDynamics/test_invdyn_bullet.cpp](test/InverseDynamics/test_invdyn_bullet.cpp)
- [test/collision/CMakeLists.txt](test/collision/CMakeLists.txt)
- [test/collision/main.cpp](test/collision/main.cpp)
- [test/gtest-1.7.0/CMakeLists.txt](test/gtest-1.7.0/CMakeLists.txt)

</details>



This page provides comprehensive instructions on how to install and build the Bullet Physics SDK across various platforms and configurations. It covers installation via `pip install pybullet`, building with CMake, using the vcpkg package manager, and building with premake4. Additionally, it details how to configure precision and threading options and guides you through running your first "Hello World" example.

## PyBullet Installation

The easiest way to get started with Bullet Physics, especially for robotics, reinforcement learning, and VR applications, is by using the PyBullet Python bindings.

### Using `pip`

PyBullet can be installed directly using `pip`:
```bash
pip3 install pybullet --upgrade --user
```
This command installs the latest version of PyBullet and its dependencies.

### Running Examples
After installation, you can run various PyBullet examples to verify the installation and explore its capabilities. For instance, to run the AntBulletEnv or HumanoidFlagrunHarderBulletEnv reinforcement learning environments:
```bash
python3 -m pybullet_envs.examples.enjoy_TF_AntBulletEnv_v0_2017may
python3 -m pybullet_envs.examples.enjoy_TF_HumanoidFlagrunHarderBulletEnv_v1_2017jul
```
For deep mimic motion imitation, you can use:
```bash
python3 -m pybullet_envs.deep_mimic.testrl --arg_file run_humanoid3d_backflip_args.txt
```
Sources: [README.md:16-22]()

### PyBullet Build Process
The PyBullet Python module is built from C++ sources. The `setup.py` script orchestrates this process, compiling various Bullet Physics components into a Python extension.

The `setup.py` script uses `distutils.ccompiler.CCompiler.compile` [setup.py:63]() and monkey-patches it to enable parallel compilation using `multiprocessing.pool.ThreadPool` [setup.py:17-63](). This significantly speeds up the build process by utilizing multiple CPU cores [setup.py:31]().

Key compilation flags and definitions are set in `CXX_FLAGS` [setup.py:71-83](), including:
*   `-DGWEN_COMPILE_STATIC`: Compiles the Gwen GUI library statically.
*   `-DBT_USE_DOUBLE_PRECISION`: Enables double-precision floating-point numbers for physics calculations.
*   `-DBT_ENABLE_ENET`, `-DBT_ENABLE_CLSOCKET`: Enables network communication features.
*   `-DB3_DUMP_PYTHON_VERSION`, `-DEGL_ADD_PYTHON_INIT`: Python-specific initialization flags.
*   `-DB3_ENABLE_FILEIO_PLUGIN`, `-DB3_USE_ZIPFILE_FILEIO`: Enables file I/O plugins, including zip file support.
*   `-DBT_THREADSAFE=1`: Enables thread-safe operations.
*   `-DSTATIC_LINK_SPD_PLUGIN`: Statically links the Stable PD plugin.
*   `-DBT_ENABLE_VHACD`: Enables support for VHACD (V-HACD: Hierarchical Approximate Convex Decomposition).

If `numpy` is detected, the `PYBULLET_USE_NUMPY` flag is added, and NumPy include directories are included [setup.py:92-101]().

The `pybullet.c` file [setup.py:103]() serves as the main entry point for the Python bindings, linking to a vast array of Bullet Physics source files from `src/`, `examples/`, and `examples/ThirdPartyLibs/` [setup.py:103-180]().

The resulting shared library (e.g., `pybullet.so` on Linux/macOS, `pybullet.pyd` on Windows) is then placed in the Python `site-packages` directory [examples/pybullet/CMakeLists.txt:97]().

```mermaid
graph TD
    A[User runs `pip install pybullet`] --> B{setup.py}
    B --> C[Monkey-patch `distutils.ccompiler.CCompiler.compile` for parallel build]
    C --> D[Define CXX_FLAGS: -DBT_USE_DOUBLE_PRECISION, -DBT_THREADSAFE=1, etc.]
    D --> E{Detect NumPy}
    E -- Yes --> F[Add -DPYBULLET_USE_NUMPY and NumPy include paths]
    E -- No --> G[Proceed without NumPy]
    F --> H[Compile `examples/pybullet/pybullet.c` and other C++ sources]
    G --> H
    H --> I[Link compiled objects into shared library (e.g., `pybullet.so`)]
    I --> J[Install shared library to Python `site-packages`]
    J --> K[PyBullet ready for import in Python]
```
Sources: [setup.py:1-180](), [examples/pybullet/CMakeLists.txt:10-14](), [examples/pybullet/CMakeLists.txt:97]()

## Building with CMake

Bullet Physics can be built using CMake, which provides a flexible and cross-platform build system.

### Basic CMake Build
To build Bullet Physics using CMake, navigate to the root directory of the Bullet Physics repository and execute the following commands:
```bash
mkdir build_cmake
cd build_cmake
cmake ..
make -j $(nproc) # Or `make` on macOS/Windows
```
This will configure and build the Bullet Physics libraries and examples.

### Configuring Build Options with CMake
CMake allows for various configuration options to customize the build. These options are typically set using `-D` flags during the `cmake` command.

#### Precision
By default, Bullet Physics uses single-precision floating-point numbers. To enable double-precision, which can improve accuracy for certain simulations, use the `USE_DOUBLE_PRECISION` option:
```bash
cmake -DUSE_DOUBLE_PRECISION=ON ..
```
This option defines `BT_USE_DOUBLE_PRECISION` [src/LinearMath/btScalar.h:37]() during compilation, changing the `btScalar` type from `float` to `double`.
Sources: [CMakeLists.txt:27](), [src/LinearMath/btScalar.h:37]()

#### Threading
Bullet Physics supports multithreading for performance improvements. The `BULLET2_MULTITHREADING` option enables mutex locking around certain operations, which is required for multithreaded environments [CMakeLists.txt:35]().

Further options allow specifying the threading backend:
*   `BULLET2_USE_OPEN_MP_MULTITHREADING`: Enables OpenMP for multithreading (requires a compiler with OpenMP support).
*   `BULLET2_USE_TBB_MULTITHREADING`: Enables Intel Threading Building Blocks (TBB) for multithreading (requires TBB library installed).
*   `BULLET2_USE_PPL_MULTITHREADING`: Enables Microsoft Parallel Patterns Library (PPL) for multithreading (MSVC compiler only).
Sources: [CMakeLists.txt:35-42]()

#### PyBullet with CMake
To build PyBullet using CMake, including NumPy support and double precision, you can use a script like `build_cmake_pybullet_double.sh` [build_cmake_pybullet_double.sh:1-27]():
```bash
./build_cmake_pybullet_double.sh
```
This script executes:
```bash
cmake -DBUILD_PYBULLET=ON -DBUILD_PYBULLET_NUMPY=ON -DUSE_DOUBLE_PRECISION=ON -DBT_USE_EGL=ON -DCMAKE_BUILD_TYPE=Release ..
make -j $(command nproc 2>/dev/null || echo 12)
```
This configures CMake to build the PyBullet module (`pybullet.so` or `pybullet.dylib`) and links it against the Bullet Physics libraries. It also creates symbolic links for `pybullet_envs`, `pybullet_data`, and `pybullet_utils` [build_cmake_pybullet_double.sh:24-26]().
Sources: [build_cmake_pybullet_double.sh:1-27]()

### CMake Build Flow
The main `CMakeLists.txt` [CMakeLists.txt:1-171]() file at the root of the repository defines global options and includes subdirectories.
The `examples/pybullet/CMakeLists.txt` [examples/pybullet/CMakeLists.txt:1-99]() specifically handles the PyBullet module. It includes necessary directories [examples/pybullet/CMakeLists.txt:2-9](), defines `STATIC_LINK_SPD_PLUGIN` [examples/pybullet/CMakeLists.txt:16](), and conditionally adds `BT_ENABLE_VHACD` if `ENABLE_VHACD` is ON [examples/pybullet/CMakeLists.txt:18-24]().

The `pybullet` target is defined as a shared library [examples/pybullet/CMakeLists.txt:58]() and linked against various Bullet Physics libraries such as `BulletRoboticsGUI`, `BulletExampleBrowserLib`, `BulletRobotics`, `BulletFileLoader`, `BulletWorldImporter`, `BulletSoftBody`, `BulletDynamics`, `BulletCollision`, `BulletInverseDynamicsUtils`, `BulletInverseDynamics`, `LinearMath`, `OpenGLWindow`, `gwen`, `BussIK`, and `Bullet3Common` [examples/pybullet/CMakeLists.txt:82]().

```mermaid
graph TD
    A[Start CMake Configuration] --> B{Root CMakeLists.txt}
    B --> C[Set Project Name: BULLET_PHYSICS]
    C --> D[Read Bullet Version: VERSION file]
    D --> E[Define Global Options: USE_DOUBLE_PRECISION, BULLET2_MULTITHREADING, etc.]
    E --> F[Process Platform-Specific Flags (e.g., MSVC runtime, SSE/AVX)]
    F --> G[Include Subdirectories: src, examples, Extras]
    G --> H{examples/pybullet/CMakeLists.txt}
    H --> I[Add Include Directories for PyBullet]
    I --> J[Define `pybullet` as SHARED LIBRARY]
    J --> K[Set Target Properties: PREFIX, POSTFIX, VERSION, SUFFIX (.pyd/.so)]
    K --> L[Link PyBullet to Bullet Physics Libraries]
    L --> M[Install PyBullet to Python `site-packages`]
    M --> N[End CMake Configuration]
```
Sources: [CMakeLists.txt:1-171](), [examples/pybullet/CMakeLists.txt:1-99](), [VERSION:1]()

## Building with vcpkg

For Windows users, Bullet Physics can be easily installed and managed using the vcpkg dependency manager.

### Installation Steps
1.  Clone the vcpkg repository:
    ```bash
    git clone https://github.com/Microsoft/vcpkg.git
    ```
2.  Navigate into the vcpkg directory:
    ```bash
    cd vcpkg
    ```
3.  Bootstrap vcpkg:
    ```bash
    ./bootstrap-vcpkg.sh
    ```
4.  Integrate vcpkg with your Visual Studio environment:
    ```bash
    ./vcpkg integrate install
    ```
5.  Install Bullet Physics:
    ```bash
    ./vcpkg install bullet3
    ```
The Bullet port in vcpkg is maintained by Microsoft team members and community contributors.
Sources: [README.md:63-71]()

## Building with premake4

Premake is an alternative build system that can generate project files for various IDEs and build tools (e.g., Visual Studio, Xcode, GNU Make).

### Windows
1.  Run the batch script `build_visual_studio_vr_pybullet_double.bat`. This script is designed to configure a Visual Studio solution with VR and PyBullet support, enabling double precision.
2.  Open the generated solution file: `build3/vs2010/0_Bullet3Solution.sln`.
3.  If prompted, convert the projects to your newer version of Visual Studio.
4.  Ensure Python include/lib directories are correctly configured in the batch file if Python is not installed in the default `C:\` root directory.
Sources: [README.md:75-80]()

### Linux and macOS (GNU Make)
1.  Navigate to the `build3` directory:
    ```bash
    cd build3
    ```
2.  Run the appropriate premake4 executable for your system, specifying `gmake` to generate GNU Makefiles and `--double` for double precision, and `--enable_pybullet` for PyBullet support on macOS:
    *   For Linux 32-bit: `./premake4_linux --double gmake`
    *   For Linux 64-bit: `./premake4_linux64 --double gmake`
    *   For macOS: `./premake4_osx --double --enable_pybullet gmake`
3.  Navigate into the generated `gmake` directory:
    ```bash
    cd gmake
    ```
4.  Build using `make`:
    ```bash
    make
    ```
Note that on Linux, it is generally recommended to use CMake for building PyBullet due to potential issues with mixing shared and static libraries when using premake.
Sources: [README.md:103-118]()

### macOS (Xcode)
1.  Run the Xcode premake script:
    ```bash
    ./premake_osx xcode4
    ```
    Alternatively, you can click on `build3/xcode4.command`.
Sources: [README.md:122-124]()

## Hello World Example (C++)

To demonstrate a basic C++ application using Bullet Physics, we'll look at the `App_HelloBulletRobotics` example. This example is built as part of the CMake process and provides a minimal setup for interacting with the Bullet Robotics library.

### Example Code Overview
The `HelloBulletRobotics.cpp` [examples/RobotSimulator/HelloBulletRobotics.cpp]() file contains the "Hello World" equivalent for Bullet Robotics. It typically involves:
1.  **Including necessary headers**: Such as `b3RobotSimulatorClientAPI.h` for the client API.
2.  **Initializing the physics client**: Connecting to a physics server (e.g., in-process, shared memory, UDP, TCP).
3.  **Loading a robot model**: Often a URDF file.
4.  **Stepping the simulation**: Advancing the physics world.
5.  **Disconnecting**: Cleaning up resources.

### Building and Running the Example
The `App_HelloBulletRobotics` executable is built when you configure and build Bullet Physics using CMake. Its `CMakeLists.txt` [examples/RobotSimulator/CMakeLists.txt:132-153]() defines the executable and links it against the required Bullet libraries.

```cmake
# examples/RobotSimulator/CMakeLists.txt
ADD_EXECUTABLE(App_HelloBulletRobotics  ${App_HelloBulletRobotics_SRCS})
SET_TARGET_PROPERTIES(App_HelloBulletRobotics PROPERTIES VERSION ${BULLET_VERSION})
SET_TARGET_PROPERTIES(App_HelloBulletRobotics PROPERTIES DEBUG_POSTFIX "_d")
TARGET_LINK_LIBRARIES(App_HelloBulletRobotics BulletRobotics BulletFileLoader BulletWorldImporter BulletSoftBody BulletDynamics BulletCollision BulletInverseDynamicsUtils BulletInverseDynamics LinearMath Bullet3Common)
```
Sources: [examples/RobotSimulator/CMakeLists.txt:132-153]()

After a successful CMake build, you can find the executable in your build directory (e.g., `build_cmake/examples/RobotSimulator/App_HelloBulletRobotics`).

To run it:
```bash
./build_cmake/examples/RobotSimulator/App_HelloBulletRobotics
```

This example demonstrates the fundamental steps of setting up a physics simulation with a robot using the Bullet Robotics API.
Sources: [examples/RobotSimulator/HelloBulletRobotics.cpp]()

## Running the Example Browser

The `App_ExampleBrowser` is a graphical application that showcases various Bullet Physics demos. It's a great way to explore different features and functionalities.

### Usage
After building Bullet Physics (e.g., with CMake or premake), the `App_ExampleBrowser` executable will be located in the `bin` folder of your build directory.

You can run it from the command line or by clicking its icon.
```bash
./build_cmake/examples/ExampleBrowser/App_ExampleBrowser
```

The Example Browser supports several command-line arguments to customize its behavior:
*   `--start_demo_name="Demo Name"`: Starts with a specific demo.
*   `--mp4=moviename.mp4`: Records a video of the window (requires `ffmpeg`).
*   `--mouse_move_multiplier=0.400000`: Adjusts mouse movement sensitivity.
*   `--mouse_wheel_multiplier=0.01`: Adjusts mouse wheel sensitivity.
*   `--background_color_red= 0.9`: Sets the red component of the background color (similar options for green and blue).
*   `--fixed_timestep= 0.0`: Uses a real-time delta time (0.0) or a fixed step size (e.g., 0.016666).

Inside the Example Browser, you can use mouse picking to interact with objects. Holding `ALT` or `CONTROL` enables Maya-style camera controls. Press `F1` to take screenshots and `ESCAPE` to exit.
Sources: [README.md:128-143]()

```mermaid
graph TD
    A[Build Bullet Physics] --> B[Locate App_ExampleBrowser executable]
    B --> C[Run executable: `./App_ExampleBrowser`]
    C -- Optional Arguments --> D[Customize behavior: `--start_demo_name`, `--mp4`, `--fixed_timestep`]
    D --> E[Interact with Demos: Mouse picking, ALT/CTRL for camera]
    E --> F[Capture Screenshots: F1]
    F --> G[Exit: ESCAPE]
```
Sources: [README.md:128-143]()

---

# Page: Repository Layout and Data Assets

# Repository Layout and Data Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build3/Android/jni/Android.mk](build3/Android/jni/Android.mk)
- [build3/Android/jni/Application.mk](build3/Android/jni/Application.mk)
- [bullet.pc.cmake](bullet.pc.cmake)
- [data/multibody.bullet](data/multibody.bullet)
- [data/reduced_beam/beam_mesh_origin.vtk](data/reduced_beam/beam_mesh_origin.vtk)
- [data/reduced_torus/K_r_diag_mat.bin](data/reduced_torus/K_r_diag_mat.bin)
- [data/reduced_torus/M_diag_mat.bin](data/reduced_torus/M_diag_mat.bin)
- [data/reduced_torus/M_r_diag_mat.bin](data/reduced_torus/M_r_diag_mat.bin)
- [data/reduced_torus/eigenvalues.bin](data/reduced_torus/eigenvalues.bin)
- [data/reduced_torus/modes.bin](data/reduced_torus/modes.bin)
- [data/reduced_torus/reduced_torus.urdf](data/reduced_torus/reduced_torus.urdf)
- [data/reduced_torus/torus_mesh.vtk](data/reduced_torus/torus_mesh.vtk)
- [data/reduced_torus/torus_mesh_visual.vtk](data/reduced_torus/torus_mesh_visual.vtk)
- [data/reduced_torus/torus_textured.obj](data/reduced_torus/torus_textured.obj)
- [examples/CommonInterfaces/CommonWindowInterface.h](examples/CommonInterfaces/CommonWindowInterface.h)
- [examples/ExtendedTutorials/InclinedPlane.h](examples/ExtendedTutorials/InclinedPlane.h)
- [examples/ExtendedTutorials/MultiPendulum.h](examples/ExtendedTutorials/MultiPendulum.h)
- [examples/ExtendedTutorials/NewtonsCradle.h](examples/ExtendedTutorials/NewtonsCradle.h)
- [examples/ExtendedTutorials/NewtonsRopeCradle.h](examples/ExtendedTutorials/NewtonsRopeCradle.h)
- [examples/OpenGLWindow/CMakeLists.txt](examples/OpenGLWindow/CMakeLists.txt)
- [examples/OpenGLWindow/GLFWOpenGLWindow.cpp](examples/OpenGLWindow/GLFWOpenGLWindow.cpp)
- [examples/OpenGLWindow/GLPrimitiveRenderer.cpp](examples/OpenGLWindow/GLPrimitiveRenderer.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.cpp](examples/OpenGLWindow/MacOpenGLWindow.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.h](examples/OpenGLWindow/MacOpenGLWindow.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.h](examples/OpenGLWindow/MacOpenGLWindowObjC.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.m](examples/OpenGLWindow/MacOpenGLWindowObjC.m)
- [examples/OpenGLWindow/Win32OpenGLWindow.cpp](examples/OpenGLWindow/Win32OpenGLWindow.cpp)
- [examples/OpenGLWindow/Win32OpenGLWindow.h](examples/OpenGLWindow/Win32OpenGLWindow.h)
- [examples/OpenGLWindow/Win32Window.cpp](examples/OpenGLWindow/Win32Window.cpp)
- [examples/OpenGLWindow/fontstash.cpp](examples/OpenGLWindow/fontstash.cpp)
- [examples/OpenGLWindow/opengl_fontstashcallbacks.cpp](examples/OpenGLWindow/opengl_fontstashcallbacks.cpp)
- [examples/OpenGLWindow/premake4.lua](examples/OpenGLWindow/premake4.lua)
- [examples/ThirdPartyLibs/BussIK/CMakeLists.txt](examples/ThirdPartyLibs/BussIK/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/CMakeLists.txt](examples/ThirdPartyLibs/Gwen/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp](examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp)
- [examples/ThirdPartyLibs/Gwen/Macros.h](examples/ThirdPartyLibs/Gwen/Macros.h)
- [examples/ThirdPartyLibs/stb_image/stb_image_write.h](examples/ThirdPartyLibs/stb_image/stb_image_write.h)
- [examples/pybullet/examples/loadingBench.py](examples/pybullet/examples/loadingBench.py)
- [examples/pybullet/examples/reduced_deformable_torus.py](examples/pybullet/examples/reduced_deformable_torus.py)
- [src/Bullet3Common/b3CommandLineArgs.h](src/Bullet3Common/b3CommandLineArgs.h)
- [src/Bullet3Common/b3FileUtils.h](src/Bullet3Common/b3FileUtils.h)
- [src/BulletCollision/CollisionShapes/btMaterial.h](src/BulletCollision/CollisionShapes/btMaterial.h)
- [src/BulletCollision/CollisionShapes/btMultimaterialTriangleMeshShape.cpp](src/BulletCollision/CollisionShapes/btMultimaterialTriangleMeshShape.cpp)
- [src/BulletCollision/CollisionShapes/btMultimaterialTriangleMeshShape.h](src/BulletCollision/CollisionShapes/btMultimaterialTriangleMeshShape.h)
- [src/BulletCollision/CollisionShapes/btTriangleIndexVertexMaterialArray.cpp](src/BulletCollision/CollisionShapes/btTriangleIndexVertexMaterialArray.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleIndexVertexMaterialArray.h](src/BulletCollision/CollisionShapes/btTriangleIndexVertexMaterialArray.h)
- [test/GwenOpenGLTest/premake4.lua](test/GwenOpenGLTest/premake4.lua)

</details>



The Bullet Physics SDK is organized into several distinct top-level directories that separate the core simulation logic, utility libraries, example applications, and data assets. This structure supports a wide range of use cases, from high-performance C++ game development to Python-based robotics and machine learning research.

## Directory Structure Overview

The repository is divided into functional modules that facilitate both building the core libraries and running interactive demonstrations.

| Directory | Description |
| :--- | :--- |
| `src/` | The core C++ source code for the Bullet Physics engine, including `LinearMath`, `BulletCollision`, `BulletDynamics`, and `BulletSoftBody`. |
| `examples/` | Contains the Example Browser, standalone applications, and the `pybullet` Python bindings. |
| `data/` | A centralized library of 3D assets, robot models (URDF/SDF/MJCF), and simulation state files. |
| `Extras/` | Additional utilities and plugins, such as the `BulletFileLoader` and serialization tools. |
| `test/` | Unit tests and regression tests for validating simulation accuracy and performance. |
| `docs/` | Documentation, including the Bullet User Manual and Quickstart guides. |

### Core Source (`src/`)
The `src/` directory is the heart of the SDK. It is structured to allow developers to include only the necessary components. For instance, a project requiring only collision detection can link against `BulletCollision` and `LinearMath` without including the dynamics solvers [bullet.pc.cmake:10-10]().

### Examples and Visualization (`examples/`)
This directory contains the `ExampleBrowser`, which serves as the primary interactive sandbox for testing physics features [README.md:101-101](). It also includes platform-specific windowing code (e.g., `Win32OpenGLWindow`, `MacOpenGLWindow`) to handle OpenGL context creation and input processing across Windows, Linux, and macOS [examples/OpenGLWindow/CMakeLists.txt:11-14]().

**Sources:** [README.md:6-7](), [README.md:100-101](), [examples/OpenGLWindow/CMakeLists.txt:1-17](), [bullet.pc.cmake:10-11]().

---

## The Data Asset Library (`data/`)

The `data/` directory provides a rich set of assets used by the examples and `pybullet`. These assets are essential for robotics simulation and include various model formats.

### Model Formats
Bullet supports several industry-standard and internal formats for representing physical entities:
*   **URDF (Unified Robot Description Format):** XML-based files describing robot kinematics and dynamics (e.g., `plane.urdf`, `cube.urdf`) [examples/pybullet/examples/reduced_deformable_torus.py:14-17]().
*   **SDF (Simulation Description Format) & MJCF (MuJoCo XML):** Used for complex environments and articulated bodies.
*   **OBJ/STL/VTK:** Geometry files for visual and collision shapes [data/reduced_torus/reduced_torus.urdf:12-13]().
*   **.bullet:** Native binary serialization format containing a snapshot of the physics world, including `btMultiBody` and `btRigidBody` data [data/multibody.bullet:1-3]().

### Reduced Deformable Assets
Specialized assets for reduced-order deformable simulation are stored in subdirectories like `data/reduced_torus/`. These include pre-computed modal data:
*   `modes.bin`: Contains the displacement modes for the deformable body.
*   `K_r_diag_mat.bin` & `M_r_diag_mat.bin`: Reduced stiffness and mass matrices.
*   `eigenvalues.bin`: The eigenvalues associated with the simulation modes.

**Sources:** [data/reduced_torus/reduced_torus.urdf:1-15](), [examples/pybullet/examples/reduced_deformable_torus.py:20-20](), [data/multibody.bullet:1-21]().

---

## Implementation: Asset Loading and Windowing

The SDK uses a client-server architecture where assets are often loaded via paths relative to the executable or a registered search path.

### File Utility Flow
The `b3FileUtils` class provides static methods to locate assets by searching through common relative paths (e.g., `../data/`, `../../data/`) [src/Bullet3Common/b3FileUtils.h:31-31]().

### Logic-to-Code Entity Mapping: Asset Loading
This diagram shows how the simulation environment (Natural Language Space) maps to the specific code entities (Code Entity Space) responsible for loading and managing assets.

Title: Asset Loading and Path Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Robot Model (URDF)""]
        B[""Mesh Asset (OBJ/VTK)""]
        C[""Search Path""]
    end

    subgraph "Code Entity Space"
        A --> D[""pybullet.loadURDF()""]
        D --> E[""b3FileUtils::findFile()""]
        B --> F[""GLPrimitiveRenderer::loadBufferData()""]
        C --> G[""pybullet.setAdditionalSearchPath()""]
        E --> H[""fopen()""]
    end
    
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/Bullet3Common/b3FileUtils.h:18-57](), [examples/pybullet/examples/reduced_deformable_torus.py:7-20](), [examples/OpenGLWindow/GLPrimitiveRenderer.cpp:104-118]().

---

## Visualization and Windowing System

The `examples/OpenGLWindow` directory implements the abstraction layer for hardware-accelerated rendering. It handles the lifecycle of a window and its associated OpenGL context.

### Platform-Specific Implementations
Bullet implements different windowing backends to ensure cross-platform compatibility:
*   **Windows:** `Win32OpenGLWindow` uses `wglCreateContext` and `GetDC` to initialize OpenGL [examples/OpenGLWindow/Win32OpenGLWindow.cpp:34-55]().
*   **macOS:** `MacOpenGLWindowObjC` (using Cocoa) manages `NSOpenGLContext` and handles high-DPI "backing" bounds for Retina displays [examples/OpenGLWindow/MacOpenGLWindowObjC.m:102-119](), [examples/OpenGLWindow/MacOpenGLWindowObjC.m:178-183]().
*   **Linux:** Uses `X11OpenGLWindow` (standard X11/GLX).

### Rendering Logic-to-Code Entity Mapping
This diagram maps the visual simulation concepts to the underlying classes and functions that execute the rendering.

Title: Rendering Pipeline and Window Management
```mermaid
graph LR
    subgraph "Visual Concept"
        V1[""Render Loop""]
        V2[""Window Events""]
        V3[""Primitive Drawing""]
    end

    subgraph "Code Entity"
        V1 --> C1[""Win32OpenGLWindow::startRendering()""]
        C1 --> C2[""glClear()""]
        V2 --> C3[""Win32Window::pumpMessage()""]
        C3 --> C4[""WndProc()""]
        V3 --> C5[""GLPrimitiveRenderer::drawRect()""]
        C5 --> C6[""glUseProgram(m_data->m_shaderProg)""]
    end
```
**Sources:** [examples/OpenGLWindow/Win32OpenGLWindow.cpp:97-106](), [examples/OpenGLWindow/Win32Window.cpp:33-54](), [examples/OpenGLWindow/GLPrimitiveRenderer.cpp:210-220](), [examples/OpenGLWindow/Win32Window.cpp:265-291]().

### Command Line Configuration
The `b3CommandLineArgs` utility is used across examples to parse configuration flags such as `--start_demo_name` or `--fixed_timestep` [src/Bullet3Common/b3CommandLineArgs.h:12-22](), [README.md:133-138]().

**Sources:** [src/Bullet3Common/b3CommandLineArgs.h:12-54](), [README.md:132-140]().

---

# Page: Physics System Architecture

# Physics System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h](src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/CollisionShapes/btCompoundShape.cpp](src/BulletCollision/CollisionShapes/btCompoundShape.cpp)
- [src/BulletCollision/CollisionShapes/btCompoundShape.h](src/BulletCollision/CollisionShapes/btCompoundShape.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletDynamics/ConstraintSolver/btConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h](src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btSolverBody.h](src/BulletDynamics/ConstraintSolver/btSolverBody.h)
- [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h](src/BulletDynamics/ConstraintSolver/btSolverConstraint.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)
- [src/LinearMath/btMatrix3x3.h](src/LinearMath/btMatrix3x3.h)
- [src/LinearMath/btQuadWord.h](src/LinearMath/btQuadWord.h)
- [src/LinearMath/btQuaternion.h](src/LinearMath/btQuaternion.h)
- [src/LinearMath/btTransform.h](src/LinearMath/btTransform.h)
- [src/LinearMath/btTransformUtil.h](src/LinearMath/btTransformUtil.h)
- [src/LinearMath/btVector3.h](src/LinearMath/btVector3.h)
- [src/btBulletDynamicsCommon.h](src/btBulletDynamicsCommon.h)

</details>



This page describes the overall architecture of the Bullet Physics engine, explaining how the core systems interact to provide physics simulation capabilities. It covers the fundamental components and processing pipeline for rigid body dynamics.

## Overview

Bullet Physics is designed as a modular system with several key components working together to simulate physics. The engine follows a discrete time-stepping approach where each simulation step is broken down into distinct phases: collision detection, constraint solving, and integration of motion.

```mermaid
graph TD
    subgraph "Physics System Core Architecture"
        direction TB
        
        Math["LinearMath Library\n(btVector3, btMatrix3x3)"] --> Collision
        Collision["BulletCollision\n(btCollisionWorld)"] --> Dynamics
        Dynamics["BulletDynamics\n(btDiscreteDynamicsWorld)"] --> World
        World["Simulation World"] --> Step["stepSimulation()"]
        
        subgraph "Simulation Step (internalSingleStepSimulation)"
            direction TB
            Step --> ApplyForces["applyGravity()"]
            ApplyForces --> PredictMotion["predictUnconstraintMotion()"]
            PredictMotion --> DetectCollisions["performDiscreteCollisionDetection()"]
            DetectCollisions --> SolveConstraints["solveConstraints()"]
            SolveConstraints --> IntegrateTransforms["integrateTransforms()"]
        end
    end
```

Sources:
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:452-497]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:37-39]()
- [src/LinearMath/btVector3.h:80-82]()

## Core Components

The physics system is built around several key components that work together to provide rigid body dynamics simulation:

| Component | Description | Main Class |
|-----------|-------------|------------|
| **Collision Detection** | Identifies colliding objects and generates contact manifolds. | `btCollisionWorld` [src/BulletCollision/CollisionDispatch/btCollisionWorld.h:85-86]() |
| **Rigid Body Dynamics** | Handles physical properties (mass, inertia) and motion. | `btRigidBody` [src/BulletDynamics/Dynamics/btRigidBody.h:59-60]() |
| **Constraint Solver** | Resolves contacts and joints using Sequential Impulse (LCP). | `btSequentialImpulseConstraintSolver` [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:50-51]() |
| **Dynamics World** | Manages the simulation loop, gravity, and island management. | `btDiscreteDynamicsWorld` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:37-38]() |
| **Simulation Island Manager** | Groups connected objects for efficient, potentially parallel solving. | `btSimulationIslandManager` [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h:26-27]() |

## Physics Simulation Pipeline

The physics simulation follows a well-defined pipeline for each time step within `btDiscreteDynamicsWorld::stepSimulation` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:382-450]().

### 1. Collision Detection System
For details, see [Collision Detection Pipeline](#2.1).

Bullet uses a multi-phase collision detection system to efficiently find contacts. `btCollisionWorld` maintains a collection of `btCollisionObject` [src/BulletCollision/CollisionDispatch/btCollisionObject.h:50-51](), each with a `btCollisionShape`.

1.  **Broadphase**: Quickly identifies potentially colliding pairs (e.g., using `btDbvtBroadphase`).
2.  **Narrowphase**: Uses algorithms like GJK/EPA to generate `btPersistentManifold` [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h:43-44]() containing contact points.

### 2. Constraint Solver System
For details, see [Constraint Solver System](#2.2).

The constraint solver resolves contacts and joints. The default implementation is `btSequentialImpulseConstraintSolver`, which implements a Projected Gauss-Seidel method. It iterates over `btSolverConstraint` [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h:32-33]() structures created from manifolds and joints.

```mermaid
graph TB
    subgraph "Constraint Solver Entity Mapping"
        direction TB
        SI["btSequentialImpulseConstraintSolver"] -- "manages" --> Pool["btSolverBody pool"]
        SI -- "solves" --> Rows["btSolverConstraint rows"]
        
        Rows --- Manifold["btPersistentManifold\n(Contact Data)"]
        Rows --- Joint["btTypedConstraint\n(Joint Data)"]
        
        SI -- "uses" --> SIMD["gResolveSingleConstraintRowGeneric_sse2"]
    end
```

Sources:
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:150-160]()
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:56-60]()

### 3. Rigid Body System

The `btRigidBody` class [src/BulletDynamics/Dynamics/btRigidBody.h:59-60]() is the primary entity for dynamic objects. It inherits from `btCollisionObject` and adds dynamics properties:

*   **Mass and Inertia**: Managed via `m_inverseMass` and `m_invInertiaLocal` [src/BulletDynamics/Dynamics/btRigidBody.h:64-69]().
*   **Velocity**: Linear and angular velocities [src/BulletDynamics/Dynamics/btRigidBody.h:62-63]().
*   **MotionState**: `btMotionState` [src/LinearMath/btMotionState.h:23-24]() allows the engine to synchronize world transforms with the host application's rendering or logic nodes.

## Advanced Dynamics Modules

Bullet supports more complex physical simulations beyond simple rigid bodies:

*   **Soft Body Physics**: For details, see [Soft Body Physics](#2.3). Simulates deformable meshes (cloth, rope) using `btSoftBody` and `btSoftRigidDynamicsWorld`.
*   **Reduced Deformable Bodies**: For details, see [Reduced Deformable Bodies](#2.4). High-performance soft body simulation using modal analysis (`btReducedDeformableBody`).
*   **Multi-Body Dynamics**: For details, see [Multi-Body Dynamics](#2.5). Uses Featherstone's algorithm for articulated link structures via `btMultiBody` [src/BulletDynamics/Featherstone/btMultiBody.h:100-110]().

## Simulation Island System

For performance, Bullet groups connected objects into simulation islands using `btSimulationIslandManager` [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:123-130](). This allows:
*   **Parallelism**: Independent islands can be solved on different threads.
*   **Sleeping**: Inactive islands (where all bodies are below the `m_linearSleepingThreshold` [src/BulletDynamics/Dynamics/btRigidBody.h:82]()) are skipped to save CPU cycles.

Sources:
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:273-280]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:709-754]()

## Performance and SIMD

Bullet utilizes SIMD (SSE, NEON) extensively, particularly in the LinearMath library and the constraint solver.
*   **btVector3**: Uses 16-byte alignment to support SIMD vectors [src/LinearMath/btVector3.h:80-82]().
*   **Solver SIMD**: The Sequential Impulse solver provides optimized SSE2 and SSE4 paths for solving constraint rows [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:150-160]().

Sources:
- [src/LinearMath/btVector3.h:97-101]()
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:30-35]()

---

# Page: Collision Detection Pipeline

# Collision Detection Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/Heightfield/HeightfieldExample.cpp](examples/Heightfield/HeightfieldExample.cpp)
- [examples/pybullet/examples/heightfield.py](examples/pybullet/examples/heightfield.py)
- [src/BulletCollision/BroadphaseCollision/btAxisSweep3.cpp](src/BulletCollision/BroadphaseCollision/btAxisSweep3.cpp)
- [src/BulletCollision/BroadphaseCollision/btAxisSweep3.h](src/BulletCollision/BroadphaseCollision/btAxisSweep3.h)
- [src/BulletCollision/BroadphaseCollision/btBroadphaseInterface.h](src/BulletCollision/BroadphaseCollision/btBroadphaseInterface.h)
- [src/BulletCollision/BroadphaseCollision/btBroadphaseProxy.h](src/BulletCollision/BroadphaseCollision/btBroadphaseProxy.h)
- [src/BulletCollision/BroadphaseCollision/btDbvt.cpp](src/BulletCollision/BroadphaseCollision/btDbvt.cpp)
- [src/BulletCollision/BroadphaseCollision/btDbvt.h](src/BulletCollision/BroadphaseCollision/btDbvt.h)
- [src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.cpp](src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.cpp)
- [src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.h](src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.h)
- [src/BulletCollision/BroadphaseCollision/btDispatcher.h](src/BulletCollision/BroadphaseCollision/btDispatcher.h)
- [src/BulletCollision/BroadphaseCollision/btOverlappingPairCache.cpp](src/BulletCollision/BroadphaseCollision/btOverlappingPairCache.cpp)
- [src/BulletCollision/BroadphaseCollision/btOverlappingPairCache.h](src/BulletCollision/BroadphaseCollision/btOverlappingPairCache.h)
- [src/BulletCollision/BroadphaseCollision/btQuantizedBvh.cpp](src/BulletCollision/BroadphaseCollision/btQuantizedBvh.cpp)
- [src/BulletCollision/BroadphaseCollision/btQuantizedBvh.h](src/BulletCollision/BroadphaseCollision/btQuantizedBvh.h)
- [src/BulletCollision/BroadphaseCollision/btSimpleBroadphase.cpp](src/BulletCollision/BroadphaseCollision/btSimpleBroadphase.cpp)
- [src/BulletCollision/BroadphaseCollision/btSimpleBroadphase.h](src/BulletCollision/BroadphaseCollision/btSimpleBroadphase.h)
- [src/BulletCollision/CollisionDispatch/btBox2dBox2dCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btBox2dBox2dCollisionAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btCollisionConfiguration.h](src/BulletCollision/CollisionDispatch/btCollisionConfiguration.h)
- [src/BulletCollision/CollisionDispatch/btCollisionDispatcher.cpp](src/BulletCollision/CollisionDispatch/btCollisionDispatcher.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionDispatcher.h](src/BulletCollision/CollisionDispatch/btCollisionDispatcher.h)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btConvexConcaveCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btConvexConcaveCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btConvexConcaveCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btConvexConcaveCollisionAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btConvexConvexAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btConvexConvexAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btConvexConvexAlgorithm.h](src/BulletCollision/CollisionDispatch/btConvexConvexAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btConvexPlaneCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btConvexPlaneCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btConvexPlaneCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btConvexPlaneCollisionAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btDefaultCollisionConfiguration.cpp](src/BulletCollision/CollisionDispatch/btDefaultCollisionConfiguration.cpp)
- [src/BulletCollision/CollisionDispatch/btDefaultCollisionConfiguration.h](src/BulletCollision/CollisionDispatch/btDefaultCollisionConfiguration.h)
- [src/BulletCollision/CollisionDispatch/btManifoldResult.cpp](src/BulletCollision/CollisionDispatch/btManifoldResult.cpp)
- [src/BulletCollision/CollisionDispatch/btManifoldResult.h](src/BulletCollision/CollisionDispatch/btManifoldResult.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/CollisionShapes/btBox2dShape.cpp](src/BulletCollision/CollisionShapes/btBox2dShape.cpp)
- [src/BulletCollision/CollisionShapes/btBox2dShape.h](src/BulletCollision/CollisionShapes/btBox2dShape.h)
- [src/BulletCollision/CollisionShapes/btBoxShape.cpp](src/BulletCollision/CollisionShapes/btBoxShape.cpp)
- [src/BulletCollision/CollisionShapes/btBoxShape.h](src/BulletCollision/CollisionShapes/btBoxShape.h)
- [src/BulletCollision/CollisionShapes/btBvhTriangleMeshShape.cpp](src/BulletCollision/CollisionShapes/btBvhTriangleMeshShape.cpp)
- [src/BulletCollision/CollisionShapes/btBvhTriangleMeshShape.h](src/BulletCollision/CollisionShapes/btBvhTriangleMeshShape.h)
- [src/BulletCollision/CollisionShapes/btCapsuleShape.cpp](src/BulletCollision/CollisionShapes/btCapsuleShape.cpp)
- [src/BulletCollision/CollisionShapes/btCapsuleShape.h](src/BulletCollision/CollisionShapes/btCapsuleShape.h)
- [src/BulletCollision/CollisionShapes/btCollisionMargin.h](src/BulletCollision/CollisionShapes/btCollisionMargin.h)
- [src/BulletCollision/CollisionShapes/btCollisionShape.cpp](src/BulletCollision/CollisionShapes/btCollisionShape.cpp)
- [src/BulletCollision/CollisionShapes/btCollisionShape.h](src/BulletCollision/CollisionShapes/btCollisionShape.h)
- [src/BulletCollision/CollisionShapes/btConcaveShape.cpp](src/BulletCollision/CollisionShapes/btConcaveShape.cpp)
- [src/BulletCollision/CollisionShapes/btConcaveShape.h](src/BulletCollision/CollisionShapes/btConcaveShape.h)
- [src/BulletCollision/CollisionShapes/btConeShape.cpp](src/BulletCollision/CollisionShapes/btConeShape.cpp)
- [src/BulletCollision/CollisionShapes/btConeShape.h](src/BulletCollision/CollisionShapes/btConeShape.h)
- [src/BulletCollision/CollisionShapes/btConvex2dShape.cpp](src/BulletCollision/CollisionShapes/btConvex2dShape.cpp)
- [src/BulletCollision/CollisionShapes/btConvex2dShape.h](src/BulletCollision/CollisionShapes/btConvex2dShape.h)
- [src/BulletCollision/CollisionShapes/btConvexHullShape.cpp](src/BulletCollision/CollisionShapes/btConvexHullShape.cpp)
- [src/BulletCollision/CollisionShapes/btConvexHullShape.h](src/BulletCollision/CollisionShapes/btConvexHullShape.h)
- [src/BulletCollision/CollisionShapes/btConvexInternalShape.h](src/BulletCollision/CollisionShapes/btConvexInternalShape.h)
- [src/BulletCollision/CollisionShapes/btConvexShape.cpp](src/BulletCollision/CollisionShapes/btConvexShape.cpp)
- [src/BulletCollision/CollisionShapes/btConvexShape.h](src/BulletCollision/CollisionShapes/btConvexShape.h)
- [src/BulletCollision/CollisionShapes/btCylinderShape.cpp](src/BulletCollision/CollisionShapes/btCylinderShape.cpp)
- [src/BulletCollision/CollisionShapes/btCylinderShape.h](src/BulletCollision/CollisionShapes/btCylinderShape.h)
- [src/BulletCollision/CollisionShapes/btEmptyShape.h](src/BulletCollision/CollisionShapes/btEmptyShape.h)
- [src/BulletCollision/CollisionShapes/btHeightfieldTerrainShape.cpp](src/BulletCollision/CollisionShapes/btHeightfieldTerrainShape.cpp)
- [src/BulletCollision/CollisionShapes/btHeightfieldTerrainShape.h](src/BulletCollision/CollisionShapes/btHeightfieldTerrainShape.h)
- [src/BulletCollision/CollisionShapes/btMultiSphereShape.cpp](src/BulletCollision/CollisionShapes/btMultiSphereShape.cpp)
- [src/BulletCollision/CollisionShapes/btMultiSphereShape.h](src/BulletCollision/CollisionShapes/btMultiSphereShape.h)
- [src/BulletCollision/CollisionShapes/btOptimizedBvh.cpp](src/BulletCollision/CollisionShapes/btOptimizedBvh.cpp)
- [src/BulletCollision/CollisionShapes/btOptimizedBvh.h](src/BulletCollision/CollisionShapes/btOptimizedBvh.h)
- [src/BulletCollision/CollisionShapes/btPolyhedralConvexShape.cpp](src/BulletCollision/CollisionShapes/btPolyhedralConvexShape.cpp)
- [src/BulletCollision/CollisionShapes/btPolyhedralConvexShape.h](src/BulletCollision/CollisionShapes/btPolyhedralConvexShape.h)
- [src/BulletCollision/CollisionShapes/btSphereShape.cpp](src/BulletCollision/CollisionShapes/btSphereShape.cpp)
- [src/BulletCollision/CollisionShapes/btSphereShape.h](src/BulletCollision/CollisionShapes/btSphereShape.h)
- [src/BulletCollision/CollisionShapes/btStaticPlaneShape.h](src/BulletCollision/CollisionShapes/btStaticPlaneShape.h)
- [src/BulletCollision/CollisionShapes/btStridingMeshInterface.cpp](src/BulletCollision/CollisionShapes/btStridingMeshInterface.cpp)
- [src/BulletCollision/CollisionShapes/btStridingMeshInterface.h](src/BulletCollision/CollisionShapes/btStridingMeshInterface.h)
- [src/BulletCollision/CollisionShapes/btTetrahedronShape.cpp](src/BulletCollision/CollisionShapes/btTetrahedronShape.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleIndexVertexArray.cpp](src/BulletCollision/CollisionShapes/btTriangleIndexVertexArray.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleIndexVertexArray.h](src/BulletCollision/CollisionShapes/btTriangleIndexVertexArray.h)
- [src/BulletCollision/CollisionShapes/btTriangleMesh.cpp](src/BulletCollision/CollisionShapes/btTriangleMesh.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleMesh.h](src/BulletCollision/CollisionShapes/btTriangleMesh.h)
- [src/BulletCollision/CollisionShapes/btTriangleMeshShape.cpp](src/BulletCollision/CollisionShapes/btTriangleMeshShape.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleMeshShape.h](src/BulletCollision/CollisionShapes/btTriangleMeshShape.h)
- [src/BulletCollision/CollisionShapes/btTriangleShape.h](src/BulletCollision/CollisionShapes/btTriangleShape.h)
- [src/BulletCollision/NarrowPhaseCollision/btContinuousConvexCollision.cpp](src/BulletCollision/NarrowPhaseCollision/btContinuousConvexCollision.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btContinuousConvexCollision.h](src/BulletCollision/NarrowPhaseCollision/btContinuousConvexCollision.h)
- [src/BulletCollision/NarrowPhaseCollision/btConvexCast.h](src/BulletCollision/NarrowPhaseCollision/btConvexCast.h)
- [src/BulletCollision/NarrowPhaseCollision/btConvexPenetrationDepthSolver.h](src/BulletCollision/NarrowPhaseCollision/btConvexPenetrationDepthSolver.h)
- [src/BulletCollision/NarrowPhaseCollision/btGjkConvexCast.cpp](src/BulletCollision/NarrowPhaseCollision/btGjkConvexCast.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btGjkConvexCast.h](src/BulletCollision/NarrowPhaseCollision/btGjkConvexCast.h)
- [src/BulletCollision/NarrowPhaseCollision/btGjkEpa2.cpp](src/BulletCollision/NarrowPhaseCollision/btGjkEpa2.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btGjkEpa2.h](src/BulletCollision/NarrowPhaseCollision/btGjkEpa2.h)
- [src/BulletCollision/NarrowPhaseCollision/btGjkEpaPenetrationDepthSolver.cpp](src/BulletCollision/NarrowPhaseCollision/btGjkEpaPenetrationDepthSolver.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btGjkEpaPenetrationDepthSolver.h](src/BulletCollision/NarrowPhaseCollision/btGjkEpaPenetrationDepthSolver.h)
- [src/BulletCollision/NarrowPhaseCollision/btGjkPairDetector.cpp](src/BulletCollision/NarrowPhaseCollision/btGjkPairDetector.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btGjkPairDetector.h](src/BulletCollision/NarrowPhaseCollision/btGjkPairDetector.h)
- [src/BulletCollision/NarrowPhaseCollision/btManifoldPoint.h](src/BulletCollision/NarrowPhaseCollision/btManifoldPoint.h)
- [src/BulletCollision/NarrowPhaseCollision/btMinkowskiPenetrationDepthSolver.cpp](src/BulletCollision/NarrowPhaseCollision/btMinkowskiPenetrationDepthSolver.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btMinkowskiPenetrationDepthSolver.h](src/BulletCollision/NarrowPhaseCollision/btMinkowskiPenetrationDepthSolver.h)
- [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.cpp](src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h](src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletCollision/NarrowPhaseCollision/btSubSimplexConvexCast.cpp](src/BulletCollision/NarrowPhaseCollision/btSubSimplexConvexCast.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btVoronoiSimplexSolver.cpp](src/BulletCollision/NarrowPhaseCollision/btVoronoiSimplexSolver.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btVoronoiSimplexSolver.h](src/BulletCollision/NarrowPhaseCollision/btVoronoiSimplexSolver.h)
- [src/BulletDynamics/ConstraintSolver/btGearConstraint.cpp](src/BulletDynamics/ConstraintSolver/btGearConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btGearConstraint.h](src/BulletDynamics/ConstraintSolver/btGearConstraint.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/BulletDynamics/Vehicle/btRaycastVehicle.cpp](src/BulletDynamics/Vehicle/btRaycastVehicle.cpp)
- [src/BulletDynamics/Vehicle/btRaycastVehicle.h](src/BulletDynamics/Vehicle/btRaycastVehicle.h)
- [src/BulletDynamics/Vehicle/btWheelInfo.h](src/BulletDynamics/Vehicle/btWheelInfo.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)

</details>



The Collision Detection Pipeline in Bullet Physics is responsible for efficiently identifying and processing collisions between physical objects in the simulation. This page describes the architecture and workflow of this critical subsystem, from initial broad-phase filtering to precise contact point generation.

This document covers the collision detection process only. For information about how collision results are resolved in the physics simulation, see [Constraint Solver System](#2.2).

## Overview

Bullet's collision detection pipeline uses a multi-stage approach to efficiently determine collisions between objects in the simulation:

Title: Collision Detection Data Flow
```mermaid
flowchart TD
    subgraph "Collision Detection Pipeline"
        direction TB
        
        A["btCollisionWorld::updateAabbs"] --> B["Broadphase::calculateOverlappingPairs"]
        B --> C["btCollisionDispatcher::dispatchAllCollisionPairs"]
        C --> D["Narrowphase (GJK/EPA/SAT)"]
        D --> E["btPersistentManifold (Contact Points)"]
        
        style A fill:#f9f9f9,stroke:#333
        style B fill:#f9f9f9,stroke:#333
        style C fill:#f9f9f9,stroke:#333
        style D fill:#f9f9f9,stroke:#333
        style E fill:#f9f9f9,stroke:#333
    end
```

Sources: 
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:220-236]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:453-496]()

The pipeline operates in distinct stages, each filtering and refining the collision data for the next stage:

1.  **AABB Updates**: Object bounding boxes are refreshed based on current positions and rotations.
2.  **Broadphase**: Quickly filters which object pairs might be colliding using coarse spatial methods.
3.  **Dispatcher**: Routes potential collision pairs to appropriate algorithms based on object types.
4.  **Narrowphase**: Performs exact collision detection and generates contact points.
5.  **Contact Manifolds**: Maintains persistent contact information between objects.

## Collision Pipeline Implementation

The collision detection pipeline is primarily coordinated through the `btCollisionWorld` class, which handles the main steps in the detection process.

Title: Collision System Class Relationships
```mermaid
classDiagram
    class btCollisionWorld {
        -m_dispatcher1: btDispatcher*
        -m_broadphasePairCache: btBroadphaseInterface*
        -m_collisionObjects: btAlignedObjectArray~btCollisionObject*~
        +updateAabbs()
        +computeOverlappingPairs()
        +performDiscreteCollisionDetection()
    }
    
    class btDispatcher {
        +dispatchAllCollisionPairs()
        +getNewManifold()
    }
    
    class btBroadphaseInterface {
        +calculateOverlappingPairs()
        +createProxy()
    }
    
    class btCollisionObject {
        -m_collisionShape: btCollisionShape*
        -m_worldTransform: btTransform
        -m_broadphaseHandle: btBroadphaseProxy*
    }
    
    btCollisionWorld --> btDispatcher: m_dispatcher1
    btCollisionWorld --> btBroadphaseInterface: m_broadphasePairCache
    btCollisionWorld o-- btCollisionObject: m_collisionObjects
```

Sources:
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h:84-108]()
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:66-94]()
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h:49-125]()

The main workflow is executed through `performDiscreteCollisionDetection()`, which calls:

1.  `updateAabbs()` [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:220]()
2.  `computeOverlappingPairs()` [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:227]()
3.  `m_dispatcher1->dispatchAllCollisionPairs()` [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:231]()

## AABB Updates

Before detecting collisions, the system must refresh the Axis-Aligned Bounding Boxes (AABBs) for all simulation objects.

Title: AABB Update Logic
```mermaid
flowchart TD
    A["btCollisionWorld::updateAabbs()"] --> B["Iterate m_collisionObjects"]
    B --> C{"Object active or\nm_forceUpdateAllAabbs?"}
    C -->|Yes| D["updateSingleAabb()"]
    C -->|No| B
    D --> E["btCollisionShape::getAabb()"]
    E --> F["Expand by gContactBreakingThreshold"]
    F --> G["btBroadphaseInterface::setAabb()"]
    G --> B
```

Sources:
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:197-212]()
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:153-194]()

The system can selectively update only active objects for better performance. The `m_forceUpdateAllAabbs` flag [src/BulletCollision/CollisionDispatch/btCollisionWorld.h:100]() can be set to `false` as an optimization.

## Broadphase Collision Detection

The broadphase system identifies pairs of objects that might be colliding.

### Available Broadphase Implementations

| Implementation | Description | Best Use Case |
| :--- | :--- | :--- |
| `btDbvtBroadphase` | Dynamic Bounding Volume Tree | General purpose; handles moving and static objects efficiently [src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.cpp:131](). |
| `btAxisSweep3` | Sweep and Prune (16-bit) | Fast; limited world size and object count (≤16K) [src/BulletCollision/BroadphaseCollision/btAxisSweep3.h:30](). |
| `bt32BitAxisSweep3` | Sweep and Prune (32-bit) | Larger worlds/more objects than 16-bit version. |
| `btSimpleBroadphase` | Brute force ($O(N^2)$) | Very small scenes or debugging [src/BulletCollision/BroadphaseCollision/btSimpleBroadphase.cpp:19](). |

### DBVT Broadphase
`btDbvtBroadphase` maintains two `btDbvt` trees: one for dynamic objects and one for static/sleeping objects [src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.h:150]().

Title: DBVT Structure and Collision Process
```mermaid
flowchart LR
    subgraph Trees ["btDbvt Trees"]
        T0["m_sets[0] (Dynamic)"]
        T1["m_sets[1] (Static)"]
    end
    
    T0 --> C1["collideTT (Self-Collision)"]
    T0 --> C2["collideTT (Dynamic vs Static)"]
    T1 -.-> C2
    
    C1 --> PC["m_paircache::addOverlappingPair"]
    C2 --> PC
```

Sources:
- [src/BulletCollision/BroadphaseCollision/btDbvtBroadphase.cpp:416-435]()
- [src/BulletCollision/BroadphaseCollision/btDbvt.h:225-228]()

## Collision Dispatcher and Narrowphase

The `btCollisionDispatcher` selects the appropriate `btCollisionAlgorithm` for each pair.

### Narrowphase Algorithms
Bullet uses specialized algorithms for different shape types:
- **Convex-Convex**: Uses `btGjkPairDetector` [src/BulletCollision/NarrowPhaseCollision/btGjkPairDetector.cpp:40]() and `btGjkEpa2` [src/BulletCollision/NarrowPhaseCollision/btGjkEpa2.cpp:21]().
- **Convex-Concave**: `btConvexConcaveCollisionAlgorithm` handles shapes like `btHeightfieldTerrainShape` or `btBvhTriangleMeshShape` by iterating over overlapping triangles [src/BulletCollision/CollisionDispatch/btConvexConcaveCollisionAlgorithm.cpp:1]().
- **Compound Shapes**: Recursively dispatches child shapes.

Title: Dispatcher and Algorithm Selection
```mermaid
sequenceDiagram
    participant D as btCollisionDispatcher
    participant C as btCollisionConfiguration
    participant A as btCollisionAlgorithm
    
    D->>D: findAlgorithm(obj0, obj1)
    D->>C: getCollisionAlgorithmCreateFunc(type0, type1)
    C-->>D: CreateFunc*
    D->>A: Create Algorithm Instance
    D->>A: processCollision(obj0, obj1)
    A->>A: GJK/EPA/SAT Execution
    A->>D: m_manifoldResult.addContactPoint()
```

Sources:
- [src/BulletCollision/CollisionDispatch/btCollisionDispatcher.cpp:115-150]()
- [src/BulletCollision/CollisionDispatch/btDefaultCollisionConfiguration.cpp:110-200]()

## Simulation Islands

To optimize solving, Bullet groups colliding objects into "Simulation Islands". Objects in different islands do not interact and can be solved in parallel.

- **Island Management**: Handled by `btSimulationIslandManager` [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:18]().
- **Island Merging**: `btCollisionObject::mergesSimulationIslands()` determines if an object joins an island (static/kinematic objects do not merge islands) [src/BulletCollision/CollisionDispatch/btCollisionObject.h:165]().

Title: Island Generation and Solving
```mermaid
flowchart TD
    A["btCollisionDispatcher::dispatchAllCollisionPairs"] --> B["Find Overlapping Pairs"]
    B --> C["btSimulationIslandManager::updateActivationState"]
    C --> D["Union-Find: Merge Islands"]
    D --> E["InplaceSolverIslandCallback::processIsland"]
    E --> F["btConstraintSolver::solveGroup"]
```

Sources:
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:194-250]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:123-177]()

## Contact Point Management

Bullet maintains contact information in `btPersistentManifold` [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h:52](). It typically stores up to 4 contact points per pair to ensure stable stacking [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h:43]().

- **Warm Starting**: Contact points are persisted across frames to allow the solver to "warm start" impulses.
- **Refresh**: `btPersistentManifold::refreshContactPoints` updates existing points based on new transforms and removes those that no longer satisfy the contact distance [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.cpp:100]().

Sources:
- [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h:52-186]()
- [src/BulletCollision/NarrowPhaseCollision/btManifoldPoint.h:1-50]()

---

# Page: Constraint Solver System

# Constraint Solver System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BulletCollision/CollisionDispatch/btInternalEdgeUtility.cpp](src/BulletCollision/CollisionDispatch/btInternalEdgeUtility.cpp)
- [src/BulletCollision/CollisionDispatch/btInternalEdgeUtility.h](src/BulletCollision/CollisionDispatch/btInternalEdgeUtility.h)
- [src/BulletCollision/CollisionShapes/btSdfCollisionShape.cpp](src/BulletCollision/CollisionShapes/btSdfCollisionShape.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleInfoMap.h](src/BulletCollision/CollisionShapes/btTriangleInfoMap.h)
- [src/BulletCollision/Gimpact/btGImpactCollisionAlgorithm.cpp](src/BulletCollision/Gimpact/btGImpactCollisionAlgorithm.cpp)
- [src/BulletDynamics/Character/btCharacterControllerInterface.h](src/BulletDynamics/Character/btCharacterControllerInterface.h)
- [src/BulletDynamics/Character/btKinematicCharacterController.cpp](src/BulletDynamics/Character/btKinematicCharacterController.cpp)
- [src/BulletDynamics/Character/btKinematicCharacterController.h](src/BulletDynamics/Character/btKinematicCharacterController.h)
- [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp](src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp)
- [src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.cpp](src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.h](src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h](src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofConstraint.cpp](src/BulletDynamics/ConstraintSolver/btGeneric6DofConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofConstraint.h](src/BulletDynamics/ConstraintSolver/btGeneric6DofConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofSpring2Constraint.cpp](src/BulletDynamics/ConstraintSolver/btGeneric6DofSpring2Constraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofSpring2Constraint.h](src/BulletDynamics/ConstraintSolver/btGeneric6DofSpring2Constraint.h)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofSpringConstraint.cpp](src/BulletDynamics/ConstraintSolver/btGeneric6DofSpringConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btGeneric6DofSpringConstraint.h](src/BulletDynamics/ConstraintSolver/btGeneric6DofSpringConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btHingeConstraint.cpp](src/BulletDynamics/ConstraintSolver/btHingeConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btHingeConstraint.h](src/BulletDynamics/ConstraintSolver/btHingeConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btPoint2PointConstraint.cpp](src/BulletDynamics/ConstraintSolver/btPoint2PointConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btPoint2PointConstraint.h](src/BulletDynamics/ConstraintSolver/btPoint2PointConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.h)
- [src/BulletDynamics/ConstraintSolver/btSliderConstraint.cpp](src/BulletDynamics/ConstraintSolver/btSliderConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btSliderConstraint.h](src/BulletDynamics/ConstraintSolver/btSliderConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btSolverBody.h](src/BulletDynamics/ConstraintSolver/btSolverBody.h)
- [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h](src/BulletDynamics/ConstraintSolver/btSolverConstraint.h)
- [src/BulletDynamics/ConstraintSolver/btTypedConstraint.cpp](src/BulletDynamics/ConstraintSolver/btTypedConstraint.cpp)
- [src/BulletDynamics/ConstraintSolver/btTypedConstraint.h](src/BulletDynamics/ConstraintSolver/btTypedConstraint.h)
- [src/BulletDynamics/Dynamics/btActionInterface.h](src/BulletDynamics/Dynamics/btActionInterface.h)
- [src/BulletDynamics/MLCPSolvers/btDantzigLCP.cpp](src/BulletDynamics/MLCPSolvers/btDantzigLCP.cpp)
- [src/BulletDynamics/MLCPSolvers/btDantzigLCP.h](src/BulletDynamics/MLCPSolvers/btDantzigLCP.h)
- [src/BulletDynamics/MLCPSolvers/btDantzigSolver.h](src/BulletDynamics/MLCPSolvers/btDantzigSolver.h)
- [src/BulletDynamics/MLCPSolvers/btMLCPSolver.cpp](src/BulletDynamics/MLCPSolvers/btMLCPSolver.cpp)
- [src/BulletDynamics/MLCPSolvers/btMLCPSolver.h](src/BulletDynamics/MLCPSolvers/btMLCPSolver.h)
- [src/BulletDynamics/MLCPSolvers/btMLCPSolverInterface.h](src/BulletDynamics/MLCPSolvers/btMLCPSolverInterface.h)
- [src/BulletDynamics/MLCPSolvers/btPATHSolver.h](src/BulletDynamics/MLCPSolvers/btPATHSolver.h)
- [src/BulletDynamics/MLCPSolvers/btSolveProjectedGaussSeidel.h](src/BulletDynamics/MLCPSolvers/btSolveProjectedGaussSeidel.h)
- [src/LinearMath/TaskScheduler/btTaskScheduler.cpp](src/LinearMath/TaskScheduler/btTaskScheduler.cpp)
- [src/LinearMath/TaskScheduler/btThreadSupportInterface.h](src/LinearMath/TaskScheduler/btThreadSupportInterface.h)
- [src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp](src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp)
- [src/LinearMath/TaskScheduler/btThreadSupportWin32.cpp](src/LinearMath/TaskScheduler/btThreadSupportWin32.cpp)
- [src/LinearMath/btMatrixX.h](src/LinearMath/btMatrixX.h)
- [src/LinearMath/btModifiedGramSchmidt.h](src/LinearMath/btModifiedGramSchmidt.h)
- [src/LinearMath/btReducedVector.cpp](src/LinearMath/btReducedVector.cpp)
- [src/LinearMath/btReducedVector.h](src/LinearMath/btReducedVector.h)

</details>



The Constraint Solver System is a core component of the Bullet Physics Engine responsible for resolving physical constraints between objects in the simulation. This system handles contact constraints (preventing objects from penetrating each other), joint constraints (connecting bodies with hinges, sliders, etc.), and other physical limitations to produce physically plausible motion.

## Overview

The Constraint Solver operates by applying impulses to rigid bodies to satisfy constraints. It primarily uses a **Sequential Impulse** technique (a form of Projected Gauss-Seidel) to iteratively solve constraint equations. This approach is numerically stable and allows for various optimizations like SIMD acceleration and multithreading.

Key responsibilities include:
- Resolving contact points to prevent penetration.
- Enforcing joint constraints (Hinge, Slider, 6DOF, etc.).
- Applying friction forces (lateral, rolling, and torsional).
- Splitting impulses to handle deep penetrations without adding kinetic energy.

Sources:
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:45-50]()
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:49-53]()

## Architecture and Data Flow

The system transforms high-level collision and joint data into a flat, cache-friendly representation optimized for iterative solving.

### Core Entities Mapping

```mermaid
graph TD
    subgraph "High-Level Objects"
        btRigidBody["btRigidBody"]
        btPersistentManifold["btPersistentManifold"]
        btTypedConstraint["btTypedConstraint"]
    end

    subgraph "Solver Internal Space"
        btSolverBody["btSolverBody"]
        btSolverConstraint["btSolverConstraint"]
        btSequentialImpulseConstraintSolver["btSequentialImpulseConstraintSolver"]
    end

    btRigidBody -- "convertBodies()" --> btSolverBody
    btPersistentManifold -- "convertContacts()" --> btSolverConstraint
    btTypedConstraint -- "convertJoints()" --> btSolverConstraint
    
    btSequentialImpulseConstraintSolver -- "manages" --> btSolverBody
    btSequentialImpulseConstraintSolver -- "solves" --> btSolverConstraint
```
Sources:
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:56-61]()
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:1152-1155]()
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:1316-1320]()

### Key Classes

| Class | Role |
| :--- | :--- |
| `btSequentialImpulseConstraintSolver` | The primary implementation of the iterative LCP solver [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:51](). |
| `btSolverBody` | A SIMD-aligned structure containing a body's delta velocities and inverse inertia, decoupled from `btRigidBody` for cache efficiency [src/BulletDynamics/ConstraintSolver/btSolverBody.h:23](). |
| `btSolverConstraint` | Represents a single row of a Jacobian matrix (1D constraint). Includes data for normal, angular components, and applied impulses [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h:27](). |
| `btContactSolverInfo` | Configuration structure for global solver parameters like iterations, ERP, CFM, and friction [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:75](). |

## Joint Types and Constraints

Bullet supports a variety of joint types, all inheriting from `btTypedConstraint`. During the solver setup, these are broken down into one or more `btSolverConstraint` rows.

### Common Joint Implementations

1.  **btHingeConstraint**: Restricts rotation to a single axis. It uses 3 orthogonal linear constraints and 2 angular constraints [src/BulletDynamics/ConstraintSolver/btHingeConstraint.h:53-54]().
2.  **btSliderConstraint**: Allows translation along one axis and rotation around it. It manages limits and motors for both linear and angular DOFs [src/BulletDynamics/ConstraintSolver/btSliderConstraint.cpp:109-125]().
3.  **btGeneric6DofConstraint**: A versatile joint where each of the 6 degrees of freedom (3 translation, 3 rotation) can be locked, limited, or free [src/BulletDynamics/ConstraintSolver/btGeneric6DofConstraint.h:258]().
4.  **btConeTwistConstraint**: Useful for ragdoll joints (shoulders/hips). It handles swing limits within a cone and a twist limit around the axis [src/BulletDynamics/ConstraintSolver/btConeTwistConstraint.h:19-30]().

### Constraint Logic (The Inner Loop)

The solver iterates through constraint rows and applies the following scalar logic (or SIMD equivalent):

```mermaid
flowchart TD
    A["Calculate Relative Velocity (Dot Product)"] --> B["Compute deltaImpulse using RHS and CFM"]
    B --> C["Add to m_appliedImpulse"]
    C --> D{"Clamp to Limits?"}
    D -- "Yes" --> E["Clamp impulse between lowerLimit and upperLimit"]
    E --> F["Apply Impulse to Body A & B Velocities"]
    D -- "No" --> F
```
Sources:
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:47-77]()
[src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:150-160]()

## Advanced Solver Features

### MLCP Solvers
While Sequential Impulse (PGS) is the default, Bullet provides interfaces for more accurate **Mixed Linear Complementarity Problem (MLCP)** solvers. These are useful when high precision is required for small, stiff mechanisms.
- **btMLCPSolver**: Acts as a wrapper for various MLCP backends [src/BulletDynamics/MLCPSolvers/btMLCPSolver.h:26]().
- **Backends**: Includes `btDantzigSolver` [src/BulletDynamics/MLCPSolvers/btDantzigSolver.h:24](), `btSolveProjectedGaussSeidel` [src/BulletDynamics/MLCPSolvers/btSolveProjectedGaussSeidel.h:24](), and `btPATHSolver` [src/BulletDynamics/MLCPSolvers/btPATHSolver.h:22]().

### Multithreading and Batching
To utilize multiple CPU cores, Bullet uses `btSequentialImpulseConstraintSolverMt`.
- **Constraint Batching**: Constraints are grouped into batches that do not share bodies, allowing them to be solved in parallel without race conditions [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp:10-25]().
- **Task Scheduling**: Uses `btITaskScheduler` to distribute island or batch solving across threads [src/LinearMath/TaskScheduler/btTaskScheduler.cpp:24]().

### Split Impulse (Anti-Jitter)
To resolve penetrations without introducing fake "pop" velocities, the solver can use **Split Impulses**. This stores penetration recovery in a separate `m_pushVelocity` field in `btSolverBody` which is only applied to positions, not added to the actual momentum [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:121-124]().

## Solver Configuration (btContactSolverInfo)

Key parameters that influence simulation stability:

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `m_numIterations` | Number of solver passes per step. Higher is more stable but slower. | 10 [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:85]() |
| `m_erp` | Error Reduction Parameter. Fraction of position error resolved per step. | 0.2 [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:86]() |
| `m_globalCfm` | Constraint Force Mixing. Adds "softness" to constraints. | 0.0 [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:91]() |
| `m_splitImpulse` | Enables the split impulse penetration recovery. | true [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:95]() |
| `m_solverMode` | Bitmask for features like `SOLVER_USE_WARMSTARTING` or `SOLVER_SIMD`. | [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:102]() |

Sources:
[src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:21-35]()
[src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:75-113]()

---

# Page: Soft Body Physics

# Soft Body Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [data/TwoJointRobot_w_fixedJoints.urdf](data/TwoJointRobot_w_fixedJoints.urdf)
- [data/TwoJointRobot_wo_fixedJoints.urdf](data/TwoJointRobot_wo_fixedJoints.urdf)
- [data/cloth.obj](data/cloth.obj)
- [data/cloth_z_up.obj](data/cloth_z_up.obj)
- [data/torus_deform.urdf](data/torus_deform.urdf)
- [examples/DeformableDemo/ClothFriction.cpp](examples/DeformableDemo/ClothFriction.cpp)
- [examples/DeformableDemo/DeformableClothAnchor.cpp](examples/DeformableDemo/DeformableClothAnchor.cpp)
- [examples/DeformableDemo/DeformableContact.cpp](examples/DeformableDemo/DeformableContact.cpp)
- [examples/DeformableDemo/DeformableMultibody.cpp](examples/DeformableDemo/DeformableMultibody.cpp)
- [examples/DeformableDemo/DeformableRigid.cpp](examples/DeformableDemo/DeformableRigid.cpp)
- [examples/DeformableDemo/DeformableSelfCollision.cpp](examples/DeformableDemo/DeformableSelfCollision.cpp)
- [examples/DeformableDemo/GraspDeformable.cpp](examples/DeformableDemo/GraspDeformable.cpp)
- [examples/DeformableDemo/LoadDeformed.cpp](examples/DeformableDemo/LoadDeformed.cpp)
- [examples/DeformableDemo/LoadDeformed.h](examples/DeformableDemo/LoadDeformed.h)
- [examples/DeformableDemo/MultibodyClothAnchor.cpp](examples/DeformableDemo/MultibodyClothAnchor.cpp)
- [examples/DeformableDemo/Pinch.cpp](examples/DeformableDemo/Pinch.cpp)
- [examples/DeformableDemo/PinchFriction.cpp](examples/DeformableDemo/PinchFriction.cpp)
- [examples/DeformableDemo/VolumetricDeformable.cpp](examples/DeformableDemo/VolumetricDeformable.cpp)
- [examples/pybullet/examples/biped2d_pybullet.py](examples/pybullet/examples/biped2d_pybullet.py)
- [examples/pybullet/examples/deformable_anchor.py](examples/pybullet/examples/deformable_anchor.py)
- [examples/pybullet/examples/deformable_ball.py](examples/pybullet/examples/deformable_ball.py)
- [examples/pybullet/examples/deformable_torus.py](examples/pybullet/examples/deformable_torus.py)
- [examples/pybullet/examples/inverse_dynamics.py](examples/pybullet/examples/inverse_dynamics.py)
- [examples/pybullet/examples/inverse_kinematics_husky_kuka.py](examples/pybullet/examples/inverse_kinematics_husky_kuka.py)
- [examples/pybullet/examples/load_soft_body.py](examples/pybullet/examples/load_soft_body.py)
- [examples/pybullet/gym/pybullet_data/quadruped/vision60.urdf](examples/pybullet/gym/pybullet_data/quadruped/vision60.urdf)
- [examples/pybullet/gym/pybullet_data/random_urdfs.zip](examples/pybullet/gym/pybullet_data/random_urdfs.zip)
- [src/BulletCollision/Gimpact/btBoxCollision.h](src/BulletCollision/Gimpact/btBoxCollision.h)
- [src/BulletCollision/Gimpact/btGImpactBvhStructs.h](src/BulletCollision/Gimpact/btGImpactBvhStructs.h)
- [src/BulletCollision/Gimpact/gim_box_set.h](src/BulletCollision/Gimpact/gim_box_set.h)
- [src/BulletCollision/Gimpact/gim_pair.h](src/BulletCollision/Gimpact/gim_pair.h)
- [src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h](src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h)
- [src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h](src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h)
- [src/BulletSoftBody/btCGProjection.h](src/BulletSoftBody/btCGProjection.h)
- [src/BulletSoftBody/btConjugateGradient.h](src/BulletSoftBody/btConjugateGradient.h)
- [src/BulletSoftBody/btConjugateResidual.h](src/BulletSoftBody/btConjugateResidual.h)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp](src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.h](src/BulletSoftBody/btDeformableBackwardEulerObjective.h)
- [src/BulletSoftBody/btDeformableBodySolver.cpp](src/BulletSoftBody/btDeformableBodySolver.cpp)
- [src/BulletSoftBody/btDeformableBodySolver.h](src/BulletSoftBody/btDeformableBodySolver.h)
- [src/BulletSoftBody/btDeformableContactConstraint.cpp](src/BulletSoftBody/btDeformableContactConstraint.cpp)
- [src/BulletSoftBody/btDeformableContactConstraint.h](src/BulletSoftBody/btDeformableContactConstraint.h)
- [src/BulletSoftBody/btDeformableContactProjection.cpp](src/BulletSoftBody/btDeformableContactProjection.cpp)
- [src/BulletSoftBody/btDeformableContactProjection.h](src/BulletSoftBody/btDeformableContactProjection.h)
- [src/BulletSoftBody/btDeformableGravityForce.h](src/BulletSoftBody/btDeformableGravityForce.h)
- [src/BulletSoftBody/btDeformableLagrangianForce.h](src/BulletSoftBody/btDeformableLagrangianForce.h)
- [src/BulletSoftBody/btDeformableMassSpringForce.h](src/BulletSoftBody/btDeformableMassSpringForce.h)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h)
- [src/BulletSoftBody/btDeformableNeoHookeanForce.h](src/BulletSoftBody/btDeformableNeoHookeanForce.h)
- [src/BulletSoftBody/btPreconditioner.h](src/BulletSoftBody/btPreconditioner.h)
- [src/BulletSoftBody/btSoftBody.cpp](src/BulletSoftBody/btSoftBody.cpp)
- [src/BulletSoftBody/btSoftBody.h](src/BulletSoftBody/btSoftBody.h)
- [src/BulletSoftBody/btSoftBodyConcaveCollisionAlgorithm.cpp](src/BulletSoftBody/btSoftBodyConcaveCollisionAlgorithm.cpp)
- [src/BulletSoftBody/btSoftBodyConcaveCollisionAlgorithm.h](src/BulletSoftBody/btSoftBodyConcaveCollisionAlgorithm.h)
- [src/BulletSoftBody/btSoftBodyHelpers.cpp](src/BulletSoftBody/btSoftBodyHelpers.cpp)
- [src/BulletSoftBody/btSoftBodyHelpers.h](src/BulletSoftBody/btSoftBodyHelpers.h)
- [src/BulletSoftBody/btSoftBodyInternals.h](src/BulletSoftBody/btSoftBodyInternals.h)
- [src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.cpp](src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.cpp)
- [src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.h](src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.h)
- [src/BulletSoftBody/btSoftRigidCollisionAlgorithm.cpp](src/BulletSoftBody/btSoftRigidCollisionAlgorithm.cpp)
- [src/BulletSoftBody/btSoftRigidCollisionAlgorithm.h](src/BulletSoftBody/btSoftRigidCollisionAlgorithm.h)
- [src/BulletSoftBody/btSoftRigidDynamicsWorld.cpp](src/BulletSoftBody/btSoftRigidDynamicsWorld.cpp)
- [src/BulletSoftBody/btSoftRigidDynamicsWorld.h](src/BulletSoftBody/btSoftRigidDynamicsWorld.h)
- [src/BulletSoftBody/btSoftSoftCollisionAlgorithm.cpp](src/BulletSoftBody/btSoftSoftCollisionAlgorithm.cpp)
- [src/BulletSoftBody/btSoftSoftCollisionAlgorithm.h](src/BulletSoftBody/btSoftSoftCollisionAlgorithm.h)
- [src/btBulletCollisionAll.cpp](src/btBulletCollisionAll.cpp)
- [src/btLinearMathAll.cpp](src/btLinearMathAll.cpp)

</details>



This page describes the soft body physics system in Bullet Physics, which enables simulation of deformable objects such as cloth, ropes, and volumetric soft bodies. For information about reduced deformable bodies, which provide more efficient simulation, see [Reduced Deformable Bodies](#2.4).

## Introduction

Bullet's soft body system provides a framework for simulating objects that can deform, stretch, and bend in response to forces and collisions. The system supports a variety of features including volumetric soft bodies, cloth simulation, two-way interaction with rigid and multibodies, and advanced material models.

The implementation is based on a mesh representation consisting of nodes connected by links, organized into faces for surface representation and tetrahedral elements for volumetric bodies. [src/BulletSoftBody/btSoftBody.h:72-74]().

Sources: [src/BulletSoftBody/btSoftBody.h:72-74](), [src/BulletSoftBody/btSoftBody.cpp:129-166]()

## Architecture Overview

```mermaid
classDiagram
    class btCollisionObject {
        +getWorldTransform()
        +getCollisionShape()
    }
    
    class btSoftBody {
        +m_nodes: tNodeArray
        +m_links: tLinkArray
        +m_faces: tFaceArray
        +m_tetras: tTetraArray
        +m_anchors: tAnchorArray
        +m_cfg: Config
        +m_worldInfo: btSoftBodyWorldInfo
        +appendNode()
        +appendLink()
        +appendFace()
        +appendAnchor()
        +updateBounds()
    }
    
    class btSoftBodyWorldInfo {
        +air_density: btScalar
        +water_density: btScalar
        +m_gravity: btVector3
        +m_broadphase: btBroadphaseInterface*
        +m_dispatcher: btDispatcher*
    }
    
    class btSoftBodySolver {
        +solveConstraints(btScalar solverdt)
    }
    
    class btDeformableBodySolver {
        +m_objective: btDeformableBackwardEulerObjective*
        +solveDeformableConstraints(btScalar solverdt)
        +applyTransforms(btScalar timeStep)
    }
    
    btCollisionObject <|-- btSoftBody
    btSoftBodySolver <|-- btDeformableBodySolver
    btSoftBody --> btSoftBodyWorldInfo
    btSoftBody --> btSoftBodySolver
```

The soft body system is built around the following key components:

- **btSoftBody**: The main class representing a deformable object, derived from `btCollisionObject` [src/BulletSoftBody/btSoftBody.h:74]().
- **btSoftBodyWorldInfo**: Contains global simulation parameters and references to collision detection structures [src/BulletSoftBody/btSoftBody.h:47]().
- **btSoftBodySolver**: Abstract interface for solving soft body dynamics [src/BulletSoftBody/btSoftBody.h:80]().
- **btDeformableBodySolver**: Advanced solver with support for implicit integration (Backward Euler) and complex material models [src/BulletSoftBody/btDeformableBodySolver.h:30]().

Sources: [src/BulletSoftBody/btSoftBody.h:47-81](), [src/BulletSoftBody/btDeformableBodySolver.h:30-55]()

## Soft Body Structure

A soft body in Bullet is composed of several fundamental elements:

### Nodes, Links, Faces, and Tetras

```mermaid
graph TD
    SoftBody["btSoftBody"]
    
    SoftBody -->|"m_nodes"| Nodes["Node structure"]
    SoftBody -->|"m_links"| Links["Link structure"]
    SoftBody -->|"m_faces"| Faces["Face structure"]
    SoftBody -->|"m_tetras"| Tetras["Tetra structure"]
    
    Nodes -->|"position"| x["m_x: btVector3"]
    Nodes -->|"velocity"| v["m_v: btVector3"]
    Nodes -->|"inv mass"| im["m_im: btScalar"]
    
    Links -->|"nodes"| LNodes["Node* m_n[2]"]
    Links -->|"rest length"| rl["m_rl: btScalar"]
    
    Faces -->|"nodes"| FNodes["Node* m_n[3]"]
    Faces -->|"normal"| fn["m_normal: btVector3"]
    
    Tetras -->|"nodes"| TNodes["Node* m_n[4]"]
    Tetras -->|"volume"| rv["m_rv: btScalar"]
```

- **Nodes**: Point masses with position, velocity, and mass properties. `m_im` is the inverse mass [src/BulletSoftBody/btSoftBody.h:262-286]().
- **Links**: Connections between two nodes with a rest length `m_rl` [src/BulletSoftBody/btSoftBody.h:288-299]().
- **Faces**: Triangular surfaces used for surface-based collisions and aerodynamics [src/BulletSoftBody/btSoftBody.h:301-314]().
- **Tetras**: Tetrahedral elements used for volumetric FEM-like simulation [src/BulletSoftBody/btSoftBody.h:316-330]().

Sources: [src/BulletSoftBody/btSoftBody.h:262-330](), [src/BulletSoftBody/btSoftBody.cpp:143-158]()

### Configuration

The `btSoftBody::Config` structure contains parameters for solver iterations and physical constants:

| Parameter | Description |
|-----------|-------------|
| `kVCF` | Velocities correction factor [src/BulletSoftBody/btSoftBody.cpp:174]() |
| `kDP` | Damping coefficient [src/BulletSoftBody/btSoftBody.cpp:177]() |
| `kDF` | Dynamic friction coefficient [src/BulletSoftBody/btSoftBody.cpp:180]() |
| `viterations` | Velocities solver iterations [src/BulletSoftBody/btSoftBody.cpp:194]() |
| `piterations` | Positions solver iterations [src/BulletSoftBody/btSoftBody.cpp:195]() |
| `aeromodel` | Aerodynamic model (e.g., V_Point, F_OneSided) [src/BulletSoftBody/btSoftBody.h:87]() |

Sources: [src/BulletSoftBody/btSoftBody.h:710-743](), [src/BulletSoftBody/btSoftBody.cpp:172-200]()

## Deformable Body Solver

The `btDeformableBodySolver` implements a Lagrangian deformable simulation using a Backward Euler implicit scheme. This is particularly useful for stable simulation of stiff materials.

### Algorithm Overview
The solver operates by minimizing an objective function defined in `btDeformableBackwardEulerObjective`. The process includes:
1. **Predict Unconstrained Motion**: Explicit integration of gravity and elastic forces to get a temporary velocity $v_{n+1}^*$ [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:88]().
2. **Collision Detection**: Discrete collision detection between rigid/multibodies and soft bodies [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:91]().
3. **Solve Constraints**: Conjugate Gradient (CG) or Conjugate Residual (CR) solver is used to solve the momentum equation $M(v_{n+1} - v_{n+1}^*) = f_{damping} \cdot dt$ [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:26-29]().
4. **Integration**: Final update of positions $x_{n+1} = x_n + dt \cdot v_{n+1}$ [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:30]().

```mermaid
graph TB
    Solver["btDeformableBodySolver"]
    Objective["btDeformableBackwardEulerObjective"]
    CG["btConjugateGradient"]
    Forces["btDeformableLagrangianForce"]
    
    Solver -->|"owns"| Objective
    Solver -->|"uses"| CG
    Objective -->|"calculates"| Forces
    
    subgraph "Force Types"
        F1["btDeformableMassSpringForce"]
        F2["btDeformableNeoHookeanForce"]
        F3["btDeformableGravityForce"]
    end
    
    Forces --> F1
    Forces --> F2
    Forces --> F3
```

Sources: [src/BulletSoftBody/btDeformableBodySolver.cpp:22-58](), [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:16-34](), [src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp:20-32]()

## Contact Projection

Bullet uses a projection-based approach to handle contacts in the implicit solver. The `btDeformableContactProjection` class manages constraints that are projected during the CG iterations to ensure non-penetration.

- **Node-Rigid Contact**: Constraints between a soft body node and a rigid body [src/BulletSoftBody/btDeformableContactProjection.cpp:125]().
- **Face-Rigid Contact**: Constraints between a soft body face and a rigid body [src/BulletSoftBody/btDeformableContactProjection.cpp:138]().
- **Deformable-Deformable Contact**: Vertex-Face or Face-Face contacts between soft bodies [src/BulletSoftBody/btDeformableContactProjection.cpp:50]().

The solver applies impulses via `btDeformableNodeRigidContactConstraint::solveConstraint` which modifies the velocities of both the soft body node and the rigid/multibody link [src/BulletSoftBody/btDeformableContactConstraint.cpp:80-119]().

Sources: [src/BulletSoftBody/btDeformableContactProjection.cpp:20-58](), [src/BulletSoftBody/btDeformableContactConstraint.cpp:80-121]()

## Dynamics World Integration

The `btDeformableMultiBodyDynamicsWorld` coordinates the simulation between rigid bodies, multibodies (Featherstone), and soft bodies.

```mermaid
sequenceDiagram
    participant World as btDeformableMultiBodyDynamicsWorld
    participant DSolver as btDeformableBodySolver
    participant CSolver as btDeformableMultiBodyConstraintSolver
    
    World->>DSolver: predictUnconstraintMotion(dt)
    World->>World: performDiscreteCollisionDetection()
    World->>CSolver: solveConstraints(dt)
    CSolver->>DSolver: solveContactConstraints()
    DSolver->>DSolver: solveDeformableConstraints()
    World->>World: integrateTransforms(dt)
```

### Key Functions
- `internalSingleStepSimulation`: Main entry point for a single physics step [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:75]().
- `solveConstraints`: Orchestrates the iterative solving of rigid/rigid and rigid/deformable contacts [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:98]().
- `solveDeformableGroupIterations`: Overrides the standard constraint iterations to pair deformable bodies with solver bodies [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:21]().

Sources: [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:75-116](), [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:21-71]()

## Debugging and Helpers

The `btSoftBodyHelpers` class provides utilities for creating common shapes (ropes, patches, ellipsoids) and for visualization.

- **Drawing**: `btSoftBodyHelpers::Draw` handles rendering nodes, links, and faces for the debug drawer [src/BulletSoftBody/btSoftBodyHelpers.cpp:172]().
- **BVH Visualization**: `drawTree` visualizes the `btDbvt` (Dynamic Bounding Volume Tree) used for soft body broadphase [src/BulletSoftBody/btSoftBodyHelpers.cpp:68]().

Sources: [src/BulletSoftBody/btSoftBodyHelpers.cpp:68-91](), [src/BulletSoftBody/btSoftBodyHelpers.cpp:172-226]()

---

# Page: Reduced Deformable Bodies

# Reduced Deformable Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/reduced_beam/beam_mesh_origin.vtk](data/reduced_beam/beam_mesh_origin.vtk)
- [data/reduced_torus/K_r_diag_mat.bin](data/reduced_torus/K_r_diag_mat.bin)
- [data/reduced_torus/M_diag_mat.bin](data/reduced_torus/M_diag_mat.bin)
- [data/reduced_torus/M_r_diag_mat.bin](data/reduced_torus/M_r_diag_mat.bin)
- [data/reduced_torus/eigenvalues.bin](data/reduced_torus/eigenvalues.bin)
- [data/reduced_torus/modes.bin](data/reduced_torus/modes.bin)
- [data/reduced_torus/reduced_torus.urdf](data/reduced_torus/reduced_torus.urdf)
- [data/reduced_torus/torus_mesh.vtk](data/reduced_torus/torus_mesh.vtk)
- [data/reduced_torus/torus_mesh_visual.vtk](data/reduced_torus/torus_mesh_visual.vtk)
- [data/reduced_torus/torus_textured.obj](data/reduced_torus/torus_textured.obj)
- [examples/DeformableDemo/LoadDeformed.cpp](examples/DeformableDemo/LoadDeformed.cpp)
- [examples/DeformableDemo/LoadDeformed.h](examples/DeformableDemo/LoadDeformed.h)
- [examples/ReducedDeformableDemo/ConservationTest.cpp](examples/ReducedDeformableDemo/ConservationTest.cpp)
- [examples/ReducedDeformableDemo/FreeFall.cpp](examples/ReducedDeformableDemo/FreeFall.cpp)
- [examples/ReducedDeformableDemo/FrictionSlope.cpp](examples/ReducedDeformableDemo/FrictionSlope.cpp)
- [examples/ReducedDeformableDemo/ModeVisualizer.cpp](examples/ReducedDeformableDemo/ModeVisualizer.cpp)
- [examples/ReducedDeformableDemo/ReducedCollide.cpp](examples/ReducedDeformableDemo/ReducedCollide.cpp)
- [examples/ReducedDeformableDemo/ReducedGrasp.cpp](examples/ReducedDeformableDemo/ReducedGrasp.cpp)
- [examples/ReducedDeformableDemo/ReducedMotorGrasp.cpp](examples/ReducedDeformableDemo/ReducedMotorGrasp.cpp)
- [examples/ReducedDeformableDemo/Springboard.cpp](examples/ReducedDeformableDemo/Springboard.cpp)
- [examples/pybullet/examples/biped2d_pybullet.py](examples/pybullet/examples/biped2d_pybullet.py)
- [examples/pybullet/examples/reduced_deformable_torus.py](examples/pybullet/examples/reduced_deformable_torus.py)
- [src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h](src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h)
- [src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h](src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h)
- [src/BulletSoftBody/btCGProjection.h](src/BulletSoftBody/btCGProjection.h)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp](src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.h](src/BulletSoftBody/btDeformableBackwardEulerObjective.h)
- [src/BulletSoftBody/btDeformableBodySolver.cpp](src/BulletSoftBody/btDeformableBodySolver.cpp)
- [src/BulletSoftBody/btDeformableBodySolver.h](src/BulletSoftBody/btDeformableBodySolver.h)
- [src/BulletSoftBody/btDeformableContactConstraint.cpp](src/BulletSoftBody/btDeformableContactConstraint.cpp)
- [src/BulletSoftBody/btDeformableContactConstraint.h](src/BulletSoftBody/btDeformableContactConstraint.h)
- [src/BulletSoftBody/btDeformableContactProjection.cpp](src/BulletSoftBody/btDeformableContactProjection.cpp)
- [src/BulletSoftBody/btDeformableContactProjection.h](src/BulletSoftBody/btDeformableContactProjection.h)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h)
- [src/BulletSoftBody/btSoftBody.cpp](src/BulletSoftBody/btSoftBody.cpp)
- [src/BulletSoftBody/btSoftBody.h](src/BulletSoftBody/btSoftBody.h)
- [src/BulletSoftBody/btSoftBodyHelpers.cpp](src/BulletSoftBody/btSoftBodyHelpers.cpp)
- [src/BulletSoftBody/btSoftBodyHelpers.h](src/BulletSoftBody/btSoftBodyHelpers.h)
- [src/BulletSoftBody/btSoftBodyInternals.h](src/BulletSoftBody/btSoftBodyInternals.h)

</details>



## Purpose and Scope

This document explains the Reduced Deformable Bodies system in Bullet Physics—a specialized implementation for efficient simulation of deformable objects using model reduction techniques. This approach drastically reduces computational cost by projecting high-dimensional mesh dynamics onto a low-dimensional subspace defined by pre-computed eigenmodes.

For information about standard soft body physics without model reduction, see [Soft Body Physics](#2.3). For general rigid body physics with constraints, see [Constraint Solver System](#2.2).

## Overview

Reduced Deformable Bodies represent an advanced approach to simulating deformable objects by utilizing mathematical model reduction. Instead of tracking the full state of each node in a soft body (which can be thousands of degrees of freedom), the system uses modal analysis to express deformations using a much smaller set of basis vectors (modes).

```mermaid
flowchart TB
    subgraph "Deformable Body Approaches"
        direction LR
        FullSim["Full Simulation<br/>(All DOFs)"] --> |"Many DOFs<br/>(Expensive)"| Physics
        ReducedSim["Reduced Simulation<br/>(Few Modes)"] --> |"Few DOFs<br/>(Efficient)"| Physics
        
        Physics["Deformable<br/>Physics Simulation"]
    end
    
    subgraph "Reduced Deformable Physics Pipeline"
        direction TB
        Preprocessing["Preprocessing<br/>Modal Analysis"]
        Modes["Reduced Modal Space<br/>(~20-40 modes)"]
        Simulation["Runtime Simulation<br/>with Few DOFs"]
        Rendering["Full-Space Visualization<br/>via Modal Mapping"]
        
        Preprocessing --> Modes
        Modes --> Simulation
        Simulation --> Rendering
    end
```

Sources: [examples/ReducedDeformableDemo/FreeFall.cpp:35-95](), [examples/ReducedDeformableDemo/ModeVisualizer.cpp:30-40]().

## Modal Reduction Technique

Modal reduction is based on the principle that most deformable body dynamics can be approximated using a small set of characteristic deformation patterns (modes). This approach reduces a high-dimensional problem to a much lower-dimensional one.

```mermaid
flowchart LR
    subgraph "Full Space (Thousands of DOFs)"
        direction TB
        FullNodes["All Nodes<br/>x₁, x₂, ..., xₙ"]
    end
    
    subgraph "Modal Space (Few DOFs)"
        direction TB
        Modes["Modal Coordinates<br/>q₁, q₂, ..., qₘ<br/>(m << n)"]
    end
    
    subgraph "Mode Shapes"
        direction TB
        Mode1["Mode 1<br/>Low Frequency"]
        Mode2["Mode 2"]
        ModeN["Mode N<br/>High Frequency"]
    end
    
    FullNodes <-->|"Modal Mapping<br/>(x = Φq)"| Modes
    Modes --> |"Visualize"| Mode1 & Mode2 & ModeN
```

Sources: [examples/ReducedDeformableDemo/ModeVisualizer.cpp:39-98](), [examples/ReducedDeformableDemo/FreeFall.cpp:87-113]().

### Key Advantages

1. **Performance**: Solving for ~20-40 modes instead of thousands of nodes [examples/ReducedDeformableDemo/FreeFall.cpp:35]().
2. **Stability**: Higher-frequency modes that cause instability are eliminated.
3. **Controllability**: Easier to control and manipulate physics behavior.
4. **Memory Efficiency**: Requires less memory to represent complex deformations.

Sources: [examples/ReducedDeformableDemo/FreeFall.cpp:35](), [examples/ReducedDeformableDemo/ReducedCollide.cpp:35](), [examples/ReducedDeformableDemo/ReducedGrasp.cpp:34](), [examples/ReducedDeformableDemo/ReducedMotorGrasp.cpp:43]().

## Core Components

### Class Architecture

The system extends the existing soft body framework, introducing specialized solvers that handle the reduced state.

```mermaid
classDiagram
    class btReducedDeformableBody {
        -m_modes
        -m_reducedDofs
        -m_reducedVelocity
        -m_eigenvalues
        -m_stiffnessMatrix
        +transformTo()
        +mapToFullPosition()
        +setStiffnessScale()
        +setDamping()
    }
    
    class btReducedDeformableBodySolver {
        +solveContactConstraints()
        +isReducedSolver()
    }
    
    class btDeformableMultiBodyConstraintSolver {
        +solveDeformableGroupIterations()
        +solveDeformableBodyGroup()
    }
    
    class btReducedDeformableBodyHelpers {
        +createReducedDeformableObject()
        +generateBoundaryFaces()
    }
    
    btSoftBody <|-- btReducedDeformableBody
    btDeformableBodySolver <|-- btReducedDeformableBodySolver
    btMultiBodyConstraintSolver <|-- btDeformableMultiBodyConstraintSolver
    btReducedDeformableBodyHelpers --> btReducedDeformableBody : creates
    btReducedDeformableBodySolver --> btReducedDeformableBody : solves
    btDeformableMultiBodyConstraintSolver --> btReducedDeformableBodySolver : uses
```

Sources: [examples/ReducedDeformableDemo/FreeFall.cpp:17-20](), [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:15-18](), [src/BulletSoftBody/btSoftBody.cpp:236]().

### Key Classes

1. **btReducedDeformableBody**: Extends `btSoftBody` with modal reduction capabilities. It maintains the reduced degrees of freedom and manages the mapping between modal and full space [src/BulletSoftBody/btSoftBody.cpp:236]().
2. **btReducedDeformableBodySolver**: Specialized solver for reduced deformable bodies that efficiently handles the reduced DOF system. It implements `isReducedSolver()` which returns true to bypass standard soft body write-back logic [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:94-97]().
3. **btDeformableMultiBodyConstraintSolver**: Handles interaction between reduced deformable bodies and rigid/multi bodies. It overrides `solveDeformableGroupIterations` to coordinate velocity updates between solver bodies and actual rigid bodies [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:21-71]().
4. **btReducedDeformableBodyHelpers**: Utility class for loading assets. It typically expects files like `modes.bin` and `K_r_diag_mat.bin` [data/reduced_torus/modes.bin]().

## Using Reduced Deformable Bodies

### Creation Process

To create a reduced deformable body, the system requires pre-computed modal data (eigenmodes, eigenvalues) often stored in binary format.

```cpp
btReducedDeformableBody* rsb = btReducedDeformableBodyHelpers::createReducedDeformableObject(
    getDeformableDynamicsWorld()->getWorldInfo(),
    file_path,           // Path to binary files (modes.bin, etc.)
    vtk_file,            // Tetrahedral mesh file
    num_modes,           // Number of modes (e.g., 40)
    false                // Volume preservation flag
);
```

Sources: [examples/ReducedDeformableDemo/FreeFall.cpp:89-96](), [examples/ReducedDeformableDemo/ReducedCollide.cpp:207-214]().

### Configuration

The physical behavior is tuned via stiffness and damping parameters that operate on the reduced modes.

| Property | Purpose | Implementation Reference |
|----------|---------|-------------------------|
| Stiffness Scale | Scales the modal stiffness matrix | `rsb->setStiffnessScale(25)` [examples/ReducedDeformableDemo/FreeFall.cpp:110]() |
| Damping | Rayleigh damping (alpha, beta) | `rsb->setDamping(0.0, 0.0001)` [examples/ReducedDeformableDemo/FreeFall.cpp:111]() |
| Collision Flags | Defines collision algorithms | `fCollision::SDF_RD` [src/BulletSoftBody/btSoftBody.h:167]() |
| Mass | Total mass distributed over modes | `rsb->setTotalMass(10)` [examples/ReducedDeformableDemo/FreeFall.cpp:102]() |

### World Integration

The `btDeformableMultiBodyDynamicsWorld` coordinates the simulation. It manages a `btDeformableBodySolver` which can be specialized as a `btReducedDeformableBodySolver`.

```cpp
// Setup world with specialized solver
btDeformableMultiBodyDynamicsWorld* world = new btDeformableMultiBodyDynamicsWorld(
    dispatcher, pairCache, constraintSolver, collisionConfiguration, deformableBodySolver
);
```

Sources: [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp:42-68](), [examples/ReducedDeformableDemo/FreeFall.cpp:171-222]().

## Collision Handling

Reduced deformable bodies utilize the signed distance field (SDF) and GJK-based collision pipeline.

```mermaid
flowchart TB
    subgraph "Collision Detection Pipeline"
        direction TB
        Broadphase["Broadphase<br/>btDbvtBroadphase"] --> |"Potential collision pairs"| Dispatch["Dispatch<br/>btCollisionDispatcher"]
        Dispatch --> |"Object types"| DeformableCollision["Deformable Collision<br/>Detection"]
        DeformableCollision --> |"Contact points"| Solver["Reduced Deformable<br/>Contact Solver"]
        Solver --> |"Impulses"| Integration["Position/Velocity<br/>Integration"]
    end
```

### Common Collision Flags
- `SDF_RD`: Rigid vs. Deformable collision [src/BulletSoftBody/btSoftBody.h:167]().
- `SDF_RDN`: SDF based Rigid vs. Deformable node [src/BulletSoftBody/btSoftBody.h:177]().

Sources: [src/BulletSoftBody/btSoftBody.h:163-182](), [examples/ReducedDeformableDemo/FreeFall.cpp:117-118]().

## Solver Integration

The `btDeformableMultiBodyConstraintSolver` coordinates between the rigid body solver and the deformable solver. In the reduced case, the solver directly modifies solver bodies to maintain efficiency.

```cpp
// In btDeformableMultiBodyConstraintSolver::solveDeformableGroupIterations
m_leastSquaresResidual = solveSingleIteration(...);
solverBodyWriteBack(infoGlobal); // solver body -> rigid body
btScalar deformableResidual = m_deformableSolver->solveContactConstraints(...);
writeToSolverBody(bodies, numBodies, infoGlobal); // rigid body -> solver body
```

Sources: [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp:36-43]().

### Data Formats
The system relies on pre-computed data found in the `data/` directory:
- `modes.bin`: The basis vectors (eigenmodes) [data/reduced_torus/modes.bin]().
- `K_r_diag_mat.bin`: Reduced stiffness matrix diagonal [data/reduced_torus/K_r_diag_mat.bin]().
- `M_r_diag_mat.bin`: Reduced mass matrix diagonal [data/reduced_torus/M_r_diag_mat.bin]().

## Example Applications

- **FreeFall**: Basic test of reduced deformable bodies colliding with rigid objects [examples/ReducedDeformableDemo/FreeFall.cpp:29]().
- **ModeVisualizer**: Visualizes individual deformation modes of a reduced model [examples/ReducedDeformableDemo/ModeVisualizer.cpp:1]().
- **ReducedCollide**: Tests contact between multiple reduced bodies and rigid bodies.
- **ReducedGrasp**: Demonstrates grasping a reduced deformable object using a robotic gripper.

Sources: [examples/ReducedDeformableDemo/FreeFall.cpp](), [examples/ReducedDeformableDemo/ModeVisualizer.cpp](), [examples/ReducedDeformableDemo/ReducedCollide.cpp]().

---

# Page: Multi-Body Dynamics

# Multi-Body Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/CMakeLists.txt](Extras/CMakeLists.txt)
- [Extras/InverseDynamics/IDRandomUtil.cpp](Extras/InverseDynamics/IDRandomUtil.cpp)
- [examples/Constraints/TestHingeTorque.cpp](examples/Constraints/TestHingeTorque.cpp)
- [examples/ExampleBrowser/CollisionShape2TriangleMesh.cpp](examples/ExampleBrowser/CollisionShape2TriangleMesh.cpp)
- [examples/Importers/ImportSDFDemo/ImportSDFSetup.cpp](examples/Importers/ImportSDFDemo/ImportSDFSetup.cpp)
- [examples/InverseDynamics/InverseDynamicsExample.cpp](examples/InverseDynamics/InverseDynamicsExample.cpp)
- [examples/MultiBody/InvertedPendulumPDControl.cpp](examples/MultiBody/InvertedPendulumPDControl.cpp)
- [examples/MultiBody/KinematicMultiBodyExample.cpp](examples/MultiBody/KinematicMultiBodyExample.cpp)
- [examples/MultiBody/KinematicMultiBodyExample.h](examples/MultiBody/KinematicMultiBodyExample.h)
- [examples/MultiBody/MultiBodyConstraintFeedback.cpp](examples/MultiBody/MultiBodyConstraintFeedback.cpp)
- [examples/MultiBody/MultiBodyConstraintFeedback.h](examples/MultiBody/MultiBodyConstraintFeedback.h)
- [examples/MultiBody/MultiDofDemo.cpp](examples/MultiBody/MultiDofDemo.cpp)
- [examples/MultiBody/TestJointTorqueSetup.cpp](examples/MultiBody/TestJointTorqueSetup.cpp)
- [examples/RollingFrictionDemo/RollingFrictionDemo.cpp](examples/RollingFrictionDemo/RollingFrictionDemo.cpp)
- [examples/pybullet/examples/kuka_with_cube_playback.py](examples/pybullet/examples/kuka_with_cube_playback.py)
- [examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf](examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf)
- [src/Bullet3Collision/NarrowPhaseCollision/b3RigidBodyCL.h](src/Bullet3Collision/NarrowPhaseCollision/b3RigidBodyCL.h)
- [src/Bullet3Collision/NarrowPhaseCollision/shared/b3RigidBodyData.h](src/Bullet3Collision/NarrowPhaseCollision/shared/b3RigidBodyData.h)
- [src/Bullet3Common/b3AlignedAllocator.cpp](src/Bullet3Common/b3AlignedAllocator.cpp)
- [src/Bullet3Common/b3Matrix3x3.h](src/Bullet3Common/b3Matrix3x3.h)
- [src/Bullet3Common/b3QuadWord.h](src/Bullet3Common/b3QuadWord.h)
- [src/Bullet3Common/b3Quaternion.h](src/Bullet3Common/b3Quaternion.h)
- [src/Bullet3Common/b3Transform.h](src/Bullet3Common/b3Transform.h)
- [src/Bullet3Common/b3TransformUtil.h](src/Bullet3Common/b3TransformUtil.h)
- [src/Bullet3Common/b3Vector3.h](src/Bullet3Common/b3Vector3.h)
- [src/Bullet3Common/shared/b3Mat3x3.h](src/Bullet3Common/shared/b3Mat3x3.h)
- [src/Bullet3Dynamics/shared/b3ContactConstraint4.h](src/Bullet3Dynamics/shared/b3ContactConstraint4.h)
- [src/Bullet3Dynamics/shared/b3ConvertConstraint4.h](src/Bullet3Dynamics/shared/b3ConvertConstraint4.h)
- [src/Bullet3Geometry/b3ConvexHullComputer.cpp](src/Bullet3Geometry/b3ConvexHullComputer.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuConstraint4.h](src/Bullet3OpenCL/RigidBody/b3GpuConstraint4.h)
- [src/BulletCollision/CMakeLists.txt](src/BulletCollision/CMakeLists.txt)
- [src/BulletCollision/CollisionDispatch/SphereTriangleDetector.cpp](src/BulletCollision/CollisionDispatch/SphereTriangleDetector.cpp)
- [src/BulletCollision/CollisionDispatch/btSphereTriangleCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btSphereTriangleCollisionAlgorithm.cpp)
- [src/BulletDynamics/CMakeLists.txt](src/BulletDynamics/CMakeLists.txt)
- [src/BulletDynamics/Featherstone/btMultiBody.cpp](src/BulletDynamics/Featherstone/btMultiBody.cpp)
- [src/BulletDynamics/Featherstone/btMultiBody.h](src/BulletDynamics/Featherstone/btMultiBody.h)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraint.cpp](src/BulletDynamics/Featherstone/btMultiBodyConstraint.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraint.h](src/BulletDynamics/Featherstone/btMultiBodyConstraint.h)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp](src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.h](src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.h)
- [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp](src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h](src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h)
- [src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h](src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h)
- [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.cpp](src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.h](src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.h)
- [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.cpp](src/BulletDynamics/Featherstone/btMultiBodyJointMotor.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.h](src/BulletDynamics/Featherstone/btMultiBodyJointMotor.h)
- [src/BulletDynamics/Featherstone/btMultiBodyLink.h](src/BulletDynamics/Featherstone/btMultiBodyLink.h)
- [src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h](src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h)
- [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.cpp](src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.h](src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.h)
- [src/BulletInverseDynamics/IDConfig.hpp](src/BulletInverseDynamics/IDConfig.hpp)
- [src/BulletInverseDynamics/IDConfigBuiltin.hpp](src/BulletInverseDynamics/IDConfigBuiltin.hpp)
- [src/BulletInverseDynamics/IDConfigEigen.hpp](src/BulletInverseDynamics/IDConfigEigen.hpp)
- [src/BulletInverseDynamics/IDErrorMessages.hpp](src/BulletInverseDynamics/IDErrorMessages.hpp)
- [src/BulletInverseDynamics/IDMath.cpp](src/BulletInverseDynamics/IDMath.cpp)
- [src/BulletInverseDynamics/IDMath.hpp](src/BulletInverseDynamics/IDMath.hpp)
- [src/BulletInverseDynamics/MultiBodyTree.cpp](src/BulletInverseDynamics/MultiBodyTree.cpp)
- [src/BulletInverseDynamics/MultiBodyTree.hpp](src/BulletInverseDynamics/MultiBodyTree.hpp)
- [src/BulletInverseDynamics/details/IDLinearMathInterface.hpp](src/BulletInverseDynamics/details/IDLinearMathInterface.hpp)
- [src/BulletInverseDynamics/details/IDMatVec.hpp](src/BulletInverseDynamics/details/IDMatVec.hpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeImpl.cpp](src/BulletInverseDynamics/details/MultiBodyTreeImpl.cpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeImpl.hpp](src/BulletInverseDynamics/details/MultiBodyTreeImpl.hpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeInitCache.cpp](src/BulletInverseDynamics/details/MultiBodyTreeInitCache.cpp)
- [src/BulletSoftBody/CMakeLists.txt](src/BulletSoftBody/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/LinearMath/CMakeLists.txt](src/LinearMath/CMakeLists.txt)
- [src/LinearMath/btImplicitQRSVD.h](src/LinearMath/btImplicitQRSVD.h)
- [src/btBulletDynamicsAll.cpp](src/btBulletDynamicsAll.cpp)
- [test/InverseDynamics/test_invdyn_kinematics.cpp](test/InverseDynamics/test_invdyn_kinematics.cpp)

</details>



This document details the Multi-Body Dynamics system in Bullet Physics, which implements the Featherstone algorithm for efficient simulation of articulated rigid bodies such as robots, characters, vehicles, and other jointed mechanisms. Unlike the standard rigid body approach that requires individual constraints between separate bodies, this specialized system provides a more computationally efficient method for handling complex articulated structures.

For information about regular rigid body dynamics and constraints, see [Physics System Architecture](#2).

## Core Architecture

The multi-body dynamics system is built around several key classes that work together to represent and simulate articulated bodies:

```mermaid
classDiagram
    class btMultiBody {
        "m_links: btAlignedObjectArray~btMultibodyLink~"
        "m_basePos: btVector3"
        "m_baseQuat: btQuaternion"
        "setupRevolute()"
        "setupPrismatic()"
        "setupSpherical()"
        "setupPlanar()"
        "setupFixed()"
        "computeAccelerationsArticulatedBodyAlgorithmMultiDof()"
    }
    
    class btMultibodyLink {
        "m_mass: btScalar"
        "m_inertiaLocal: btVector3"
        "m_parent: int"
        "m_jointType: eFeatherstoneJointType"
        "m_dofCount: int"
        "m_posVarCount: int"
        "updateCacheMultiDof()"
    }
    
    class btMultiBodyConstraint {
        "m_bodyA: btMultiBody*"
        "m_bodyB: btMultiBody*"
        "m_linkA: int"
        "m_linkB: int"
        "createConstraintRows()"
        "finalizeMultiDof()"
    }
    
    class btMultiBodyConstraintSolver {
        "m_multiBodyNonContactConstraints: btMultiBodyConstraintArray"
        "m_multiBodyNormalContactConstraints: btMultiBodyConstraintArray"
        "solveGroup()"
        "resolveSingleConstraintRowGeneric()"
    }
    
    class btMultiBodyDynamicsWorld {
        "m_multiBodies: btAlignedObjectArray~btMultiBody*~"
        "m_multiBodyConstraints: btAlignedObjectArray~btMultiBodyConstraint*~"
        "addMultiBody()"
        "addMultiBodyConstraint()"
        "solveConstraints()"
    }
    
    class btMultiBodyLinkCollider {
        "m_multiBody: btMultiBody*"
        "m_link: int"
    }
    
    btMultiBody "1" *-- "many" btMultibodyLink : "contains"
    btMultiBodyDynamicsWorld "1" o-- "many" btMultiBody : "maintains"
    btMultiBodyDynamicsWorld "1" o-- "many" btMultiBodyConstraint : "maintains"
    btMultiBodyDynamicsWorld --> btMultiBodyConstraintSolver : "uses"
    btMultiBodyConstraint --> btMultiBody : "refers to"
    btMultiBodyLinkCollider --> btMultiBody : "refers to"
    btMultibodyLink --> btMultiBodyLinkCollider : "has"
```

Sources: [src/BulletDynamics/Featherstone/btMultiBody.h:50-213](), [src/BulletDynamics/Featherstone/btMultiBodyLink.h:47-176](), [src/BulletDynamics/Featherstone/btMultiBodyConstraint.h:56-213](), [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.h:28-99](), [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h:31-125]()

### Key Components

1. **btMultiBody**: The main class representing an articulated body with multiple connected links. It stores the body's state and implements Featherstone's algorithm for dynamics calculation [src/BulletDynamics/Featherstone/btMultiBody.cpp:93-148]().
2. **btMultibodyLink**: Represents a single link within the multi-body. Contains information about mass, inertia, parent-child relationships, and joint parameters [src/BulletDynamics/Featherstone/btMultiBodyLink.h:47-153]().
3. **btMultiBodyConstraint**: Base class for constraints that can be applied to multi-bodies, such as joint motors, limits, and point-to-point constraints [src/BulletDynamics/Featherstone/btMultiBodyConstraint.cpp:5-18]().
4. **btMultiBodyConstraintSolver**: Specialized solver that handles constraints involving multi-bodies by extending the Sequential Impulse logic [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp:28-30]().
5. **btMultiBodyDynamicsWorld**: Extended physics world that supports both regular rigid bodies and multi-bodies, managing their simulation islands and integration [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:26-41]().
6. **btMultiBodyLinkCollider**: Specialized collision object that connects a link in a multi-body to the collision detection system [src/BulletDynamics/Featherstone/btMultiBodyLink.h:132-132]().

## Multi-Body Structure and Joint Types

A multi-body in Bullet is a hierarchical structure consisting of a base and links connected by joints. The structure forms a tree (not a general graph), with each link having one parent but potentially many children.

```mermaid
graph TD
    Base["Base\n(can be fixed or movable)"]
    L1["Link 1\nRevolute Joint"]
    L2["Link 2\nPrismatic Joint"]
    L3["Link 3\nSpherical Joint"]
    L4["Link 4\nPlanar Joint"]
    L5["Link 5\nFixed Joint"]
    
    Base --> L1
    Base --> L2
    L1 --> L3
    L1 --> L4
    L2 --> L5
```

Sources: [src/BulletDynamics/Featherstone/btMultiBody.cpp:154-345]()

### Joint Types

The system supports five types of joints between links:

| Joint Type | Degrees of Freedom | Description | Setup Method |
|------------|-------------------|-------------|--------------|
| Revolute   | 1                 | Rotation around a single axis | `setupRevolute()` |
| Prismatic  | 1                 | Translation along a single axis | `setupPrismatic()` |
| Spherical  | 3                 | Rotation in all three dimensions (ball joint) | `setupSpherical()` |
| Planar     | 3                 | Translation in a plane plus rotation around normal | `setupPlanar()` |
| Fixed      | 0                 | No relative motion between links | `setupFixed()` |

Each joint type is represented in the `btMultibodyLink::eFeatherstoneJointType` enumeration [src/BulletDynamics/Featherstone/btMultiBodyLink.h:70-78]() and has different parameters and behavior [src/BulletDynamics/Featherstone/btMultiBody.cpp:154-345]().

## The Featherstone Algorithm Implementation

The core of the Multi-Body Dynamics system is the implementation of Featherstone's Articulated Body Algorithm (ABA), which calculates the forward dynamics of articulated bodies in O(n) time.

```mermaid
graph TD
    Init["Initialize Variables\n(scratch spaces, spatial vectors)"]
    Upward1["First Upward Pass\n(base to leaves)\nCompute velocities and Coriolis forces"]
    Downward["Downward Pass\n(leaves to base)\nCompute articulated body inertias"]
    Upward2["Second Upward Pass\n(base to leaves)\nCompute accelerations"]
    Apply["Apply velocities and accelerations"]
    
    Init --> Upward1
    Upward1 --> Downward
    Downward --> Upward2
    Upward2 --> Apply
```

Sources: [src/BulletDynamics/Featherstone/btMultiBody.cpp:728-1110]()

The algorithm computes accelerations based on applied forces and joint states. It is implemented across multiple internal passes within `btMultiBody`:

1. **First Upward Pass**: Computes velocities and Coriolis forces propagating from the base through each link.
2. **Downward Pass**: Computes articulated body inertias and bias forces [src/BulletDynamics/Featherstone/btMultiBody.cpp:971-1088]().
3. **Second Upward Pass**: Computes the final link accelerations [src/BulletDynamics/Featherstone/btMultiBody.cpp:1112-1188]().

## Multi-Body Constraints

The system includes several specialized constraints for multi-bodies:

```mermaid
classDiagram
    class btMultiBodyConstraint {
        "m_bodyA: btMultiBody*"
        "m_bodyB: btMultiBody*"
        "m_linkA: int"
        "m_linkB: int"
        "createConstraintRows()"
        "finalizeMultiDof()"
    }
    
    class btMultiBodyPoint2Point {
        "m_pivotInA: btVector3"
        "m_pivotInB: btVector3"
    }
    
    class btMultiBodyJointMotor {
        "m_desiredVelocity: btScalar"
        "m_kd, m_kp: btScalar"
    }
    
    class btMultiBodyJointLimitConstraint {
        "m_lowerBound: btScalar"
        "m_upperBound: btScalar"
    }
    
    btMultiBodyConstraint <|-- btMultiBodyPoint2Point
    btMultiBodyConstraint <|-- btMultiBodyJointMotor
    btMultiBodyConstraint <|-- btMultiBodyJointLimitConstraint
```

Sources: [src/BulletDynamics/Featherstone/btMultiBodyConstraint.h:56-213](), [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.h:25-62](), [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.h:24-75](), [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.h:22-61]()

### Key Constraint Types

1. **Point-to-Point (btMultiBodyPoint2Point)**: Connects a point on one body to a point on another body [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.cpp:29-47]().
2. **Joint Motor (btMultiBodyJointMotor)**: Applies forces/torques to drive a joint to a desired velocity or position [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.cpp:23-35]().
3. **Joint Limit (btMultiBodyJointLimitConstraint)**: Constrains a joint's range of motion [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.cpp:23-30]().

### Constraint Solving Process

The constraint solving process for multi-bodies is handled by `btMultiBodyConstraintSolver::solveSingleIteration` [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp:28-30](). It processes:
- **Non-contact constraints**: Joint motors, limits, and P2P [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp:39-53]().
- **Normal contact constraints**: Collision response [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp:57-75]().
- **Friction constraints**: Including torsional and spinning friction [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp:78-152]().

## Simulation Cycle

The simulation cycle for multi-body dynamics is managed by the `btMultiBodyDynamicsWorld`:

```mermaid
graph TD
    A["Apply External Forces\nApply gravity\nUser forces/torques"] --> B
    B["Forward Kinematics\nUpdate world transforms"] --> C
    C["Solve Constraints\nProcess non-contact constraints\nProcess contact constraints"] --> D
    D["Process Delta Velocities\nApply calculated velocity changes"] --> E
    E["Integration\nUpdate positions and velocities"] --> A
```

Sources: [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:223-353]()

The world manages simulation islands by merging islands linked by multi-body constraints and colliders [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:86-119](). It also handles the prediction of unconstrained motion and the integration of transforms for all multi-bodies [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:36-41]().

## Performance Considerations

The multi-body dynamics system offers significant performance advantages for articulated structures:

1. **O(n) Complexity**: The Featherstone algorithm has linear complexity with respect to the number of links [src/BulletDynamics/Featherstone/btMultiBody.cpp:728-1110]().
2. **Stability**: Articulated bodies are inherently more stable than rigid bodies connected by constraints because the joint relationships are solved analytically rather than iteratively.
3. **Island Management**: `btMultiBodyDynamicsWorld` ensures that entire multi-body hierarchies are treated as single units for activation and deactivation purposes [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:125-174]().

Sources: [src/BulletDynamics/Featherstone/btMultiBody.cpp:728-1110](), [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp:125-174]()

---

# Page: Client-Server Architecture

# Client-Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/findOpenGLGlewGlut.lua](build3/findOpenGLGlewGlut.lua)
- [build3/premake4.lua](build3/premake4.lua)
- [examples/ExampleBrowser/CMakeLists.txt](examples/ExampleBrowser/CMakeLists.txt)
- [examples/ExampleBrowser/ExampleEntries.cpp](examples/ExampleBrowser/ExampleEntries.cpp)
- [examples/ExampleBrowser/premake4.lua](examples/ExampleBrowser/premake4.lua)
- [examples/SharedMemory/CMakeLists.txt](examples/SharedMemory/CMakeLists.txt)
- [examples/SharedMemory/PhysicsClient.h](examples/SharedMemory/PhysicsClient.h)
- [examples/SharedMemory/PhysicsClientC_API.cpp](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsClientC_API.h](examples/SharedMemory/PhysicsClientC_API.h)
- [examples/SharedMemory/PhysicsClientExample.cpp](examples/SharedMemory/PhysicsClientExample.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp](examples/SharedMemory/PhysicsClientSharedMemory.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.h](examples/SharedMemory/PhysicsClientSharedMemory.h)
- [examples/SharedMemory/PhysicsDirect.cpp](examples/SharedMemory/PhysicsDirect.cpp)
- [examples/SharedMemory/PhysicsDirect.h](examples/SharedMemory/PhysicsDirect.h)
- [examples/SharedMemory/PhysicsLoopBack.cpp](examples/SharedMemory/PhysicsLoopBack.cpp)
- [examples/SharedMemory/PhysicsLoopBack.h](examples/SharedMemory/PhysicsLoopBack.h)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.h](examples/SharedMemory/PhysicsServerCommandProcessor.h)
- [examples/SharedMemory/PhysicsServerExample.cpp](examples/SharedMemory/PhysicsServerExample.cpp)
- [examples/SharedMemory/SharedMemoryCommands.h](examples/SharedMemory/SharedMemoryCommands.h)
- [examples/SharedMemory/SharedMemoryPublic.h](examples/SharedMemory/SharedMemoryPublic.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h](examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp)
- [examples/SharedMemory/premake4.lua](examples/SharedMemory/premake4.lua)
- [examples/SharedMemory/tcp/premake4.lua](examples/SharedMemory/tcp/premake4.lua)
- [examples/SharedMemory/udp/premake4.lua](examples/SharedMemory/udp/premake4.lua)
- [examples/pybullet/examples/video_sync_mp4.py](examples/pybullet/examples/video_sync_mp4.py)
- [examples/pybullet/premake4.lua](examples/pybullet/premake4.lua)
- [examples/pybullet/pybullet.c](examples/pybullet/pybullet.c)
- [test/SharedMemory/CMakeLists.txt](test/SharedMemory/CMakeLists.txt)
- [test/SharedMemory/premake4.lua](test/SharedMemory/premake4.lua)
- [test/SharedMemory/test.c](test/SharedMemory/test.c)

</details>



## Purpose and Scope

This document provides a technical overview of the Bullet Physics client-server architecture. This design enables flexible physics simulation by decoupling the core engine from application code, allowing interaction across different processes, languages (C++ and Python), and network boundaries.

For detailed implementation of the server-side command processing, see [Physics Server](#3.1). For information on the Python interface, see [Python Bindings (pybullet)](#3.2).

## Overview

Separating the physics simulation (Server) from the application logic (Client) provides modularity and allows for diverse deployment scenarios, such as remote high-performance computing for physics or local real-time robotics control.

### System Architecture

The following diagram illustrates how the client APIs interact with the server through various transport layers.

```mermaid
graph TD
    subgraph "Client Layer"
        "pybullet.c"["pybullet.c"]
        "PhysicsClientC_API.cpp"["PhysicsClientC_API.cpp"]
    end

    subgraph "Transport Layer"
        "PhysicsDirect.cpp"["PhysicsDirect.cpp"]
        "PhysicsClientSharedMemory.cpp"["PhysicsClientSharedMemory.cpp"]
        "PhysicsClientUDP_C_API"["PhysicsClientUDP_C_API"]
        "PhysicsClientTCP_C_API"["PhysicsClientTCP_C_API"]
    end

    subgraph "Server Layer"
        "PhysicsServerCommandProcessor"["PhysicsServerCommandProcessor"]
        "b3PluginManager"["b3PluginManager"]
        "btMultiBodyDynamicsWorld"["btMultiBodyDynamicsWorld"]
    end

    "pybullet.c" -->|calls| "PhysicsClientC_API.cpp"
    "PhysicsClientC_API.cpp" -->|selects| "Transport Layer"
    
    "PhysicsDirect.cpp" -->|direct call| "PhysicsServerCommandProcessor"
    "PhysicsClientSharedMemory.cpp" -->|IPC| "PhysicsServerCommandProcessor"
    "PhysicsClientUDP_C_API" -->|Network| "PhysicsServerCommandProcessor"
    
    "PhysicsServerCommandProcessor" -->|manages| "btMultiBodyDynamicsWorld"
    "PhysicsServerCommandProcessor" -->|loads| "b3PluginManager"
```

Sources:
- [examples/pybullet/pybullet.c:3-28]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:1-12]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:129-130]()
- [examples/SharedMemory/b3PluginManager.h:1-10]()

## Connection Methods

Bullet supports several connection protocols, defined by the `EnumSharedMemoryClientCommand` and handled via specialized client implementations.

### Transport Mechanisms

| Method | Implementation Class | Description |
| :--- | :--- | :--- |
| **Direct** | `PhysicsDirect` | Runs server and client in the same process. No serialization overhead. [examples/SharedMemory/PhysicsDirect.cpp:110-118]() |
| **Shared Memory** | `PhysicsClientSharedMemory` | High-speed IPC using a memory buffer. Default key is `12347`. [examples/SharedMemory/PhysicsClientSharedMemory.cpp:235-246]() |
| **UDP/TCP** | `PhysicsClientUDP`/`TCP` | Network-based communication for remote simulation. [examples/SharedMemory/PhysicsClientC_API.h:30-36]() |
| **In-Process** | `SharedMemoryInProcessPhysicsC_API` | Similar to Direct, but mimics the shared memory protocol. [examples/pybullet/pybullet.c:5]() |

### Connection Logic in Code

The association between connection types and code entities is managed primarily in the C API layer:

```mermaid
graph LR
    subgraph "C API Entry Points"
        "b3ConnectPhysicsDirect"["b3ConnectPhysicsDirect()"]
        "b3ConnectSharedMemory"["b3ConnectSharedMemory()"]
        "b3ConnectPhysicsTCP"["b3ConnectPhysicsTCP()"]
    end

    subgraph "Internal Handlers"
        "PhysicsDirect"["PhysicsDirect Class"]
        "PhysicsClientSharedMemory"["PhysicsClientSharedMemory Class"]
        "SharedMemoryBlock"["SharedMemoryBlock Structure"]
    end

    "b3ConnectPhysicsDirect" --> "PhysicsDirect"
    "b3ConnectSharedMemory" --> "PhysicsClientSharedMemory"
    "PhysicsClientSharedMemory" --> "SharedMemoryBlock"
```

Sources:
- [examples/SharedMemory/PhysicsClientC_API.h:25-29]()
- [examples/SharedMemory/PhysicsDirect.cpp:1-10]()
- [examples/SharedMemory/SharedMemoryBlock.h:1-20]()

## Command-Buffer Protocol

Communication relies on a command-response loop. The client submits a `SharedMemoryCommand` and receives a `SharedMemoryStatus`.

### Protocol Flow

1.  **Initialize Command**: The client calls an init function (e.g., `b3LoadUrdfCommandInit`) which populates a `SharedMemoryCommand` structure. [examples/SharedMemory/PhysicsClientC_API.cpp:219-232]()
2.  **Submit Command**: The client sends the command via `b3SubmitClientCommandAndWaitStatus`. [examples/SharedMemory/PhysicsClientC_API.h:50]()
3.  **Server Processing**: `PhysicsServerCommandProcessor` parses the `m_type` and executes logic. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp]()
4.  **Status Return**: The server populates a `SharedMemoryStatus` indicating success or failure (e.g., `CMD_URDF_LOADING_COMPLETED`). [examples/SharedMemory/SharedMemoryPublic.h:137]()

### Core Command Types

| Enum Value | Purpose |
| :--- | :--- |
| `CMD_LOAD_URDF` | Imports a robot from URDF. [examples/SharedMemory/SharedMemoryPublic.h:47]() |
| `CMD_STEP_FORWARD_SIMULATION` | Advances the physics world. [examples/SharedMemory/SharedMemoryPublic.h:64]() |
| `CMD_REQUEST_ACTUAL_STATE` | Queries joint positions/velocities. [examples/SharedMemory/SharedMemoryPublic.h:60]() |
| `CMD_CALCULATE_INVERSE_KINEMATICS` | Solves IK for a given target. [examples/SharedMemory/SharedMemoryPublic.h:72]() |

Sources:
- [examples/SharedMemory/SharedMemoryPublic.h:43-125]()
- [examples/SharedMemory/SharedMemoryCommands.h:1-100]()

## Plugin System

The server can be extended via plugins managed by `b3PluginManager`. This allows for custom collision filters, specialized controllers, or alternative renderers without recompiling the main engine.

*   **Plugin Manager**: Dispatches commands to loaded dynamic libraries. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:61]()
*   **Static Plugins**: Often included for performance, such as `tinyRendererPlugin` or `pdControlPlugin`. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:88-94]()

For details on how the server processes these, see [Physics Server](#3.1).

## Python Integration (pybullet)

The `pybullet` module is a thin wrapper around the `PhysicsClientC_API`. It translates Python calls into the C command structures.

```python
import pybullet as p
# This call eventually triggers b3ConnectPhysicsDirect or b3ConnectSharedMemory
p.connect(p.GUI) 
# This call populates CMD_LOAD_URDF
p.loadURDF("r2d2.urdf") 
```

For a deep dive into the binding layer, see [Python Bindings (pybullet)](#3.2).

Sources:
- [examples/pybullet/pybullet.c:72-94]()
- [examples/SharedMemory/PhysicsClientC_API.h:13-15]()

## Threading and Synchronization

The architecture supports multi-threaded environments through critical sections and thread support interfaces.

*   **Critical Sections**: `b3CriticalSection` is used to protect shared memory access during command submission. [examples/SharedMemory/PhysicsServerExample.cpp:206-209]()
*   **Thread Support**: The server can utilize `btThreadSupportInterface` for parallel task execution. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:64]()

Sources:
- [examples/SharedMemory/PhysicsServerExample.cpp:146-167]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:146-192]()

---

# Page: Physics Server

# Physics Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/hinge.urdf](data/hinge.urdf)
- [examples/CommonInterfaces/CommonFileIOInterface.h](examples/CommonInterfaces/CommonFileIOInterface.h)
- [examples/ExampleBrowser/InProcessExampleBrowser.cpp](examples/ExampleBrowser/InProcessExampleBrowser.cpp)
- [examples/ExampleBrowser/InProcessExampleBrowser.h](examples/ExampleBrowser/InProcessExampleBrowser.h)
- [examples/SharedMemory/GraphicsServerExample.cpp](examples/SharedMemory/GraphicsServerExample.cpp)
- [examples/SharedMemory/GraphicsSharedMemoryCommands.h](examples/SharedMemory/GraphicsSharedMemoryCommands.h)
- [examples/SharedMemory/GraphicsSharedMemoryPublic.h](examples/SharedMemory/GraphicsSharedMemoryPublic.h)
- [examples/SharedMemory/PhysicsClient.cpp](examples/SharedMemory/PhysicsClient.cpp)
- [examples/SharedMemory/PhysicsClient.h](examples/SharedMemory/PhysicsClient.h)
- [examples/SharedMemory/PhysicsClientC_API.cpp](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsClientC_API.h](examples/SharedMemory/PhysicsClientC_API.h)
- [examples/SharedMemory/PhysicsClientExample.cpp](examples/SharedMemory/PhysicsClientExample.cpp)
- [examples/SharedMemory/PhysicsClientGRPC.cpp](examples/SharedMemory/PhysicsClientGRPC.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp](examples/SharedMemory/PhysicsClientSharedMemory.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.h](examples/SharedMemory/PhysicsClientSharedMemory.h)
- [examples/SharedMemory/PhysicsClientSharedMemory2.h](examples/SharedMemory/PhysicsClientSharedMemory2.h)
- [examples/SharedMemory/PhysicsClientTCP.cpp](examples/SharedMemory/PhysicsClientTCP.cpp)
- [examples/SharedMemory/PhysicsClientTCP.h](examples/SharedMemory/PhysicsClientTCP.h)
- [examples/SharedMemory/PhysicsClientTCP_C_API.cpp](examples/SharedMemory/PhysicsClientTCP_C_API.cpp)
- [examples/SharedMemory/PhysicsClientTCP_C_API.h](examples/SharedMemory/PhysicsClientTCP_C_API.h)
- [examples/SharedMemory/PhysicsClientUDP.cpp](examples/SharedMemory/PhysicsClientUDP.cpp)
- [examples/SharedMemory/PhysicsClientUDP.h](examples/SharedMemory/PhysicsClientUDP.h)
- [examples/SharedMemory/PhysicsClientUDP_C_API.cpp](examples/SharedMemory/PhysicsClientUDP_C_API.cpp)
- [examples/SharedMemory/PhysicsClientUDP_C_API.h](examples/SharedMemory/PhysicsClientUDP_C_API.h)
- [examples/SharedMemory/PhysicsCommandProcessorInterface.h](examples/SharedMemory/PhysicsCommandProcessorInterface.h)
- [examples/SharedMemory/PhysicsDirect.cpp](examples/SharedMemory/PhysicsDirect.cpp)
- [examples/SharedMemory/PhysicsDirect.h](examples/SharedMemory/PhysicsDirect.h)
- [examples/SharedMemory/PhysicsDirectC_API.cpp](examples/SharedMemory/PhysicsDirectC_API.cpp)
- [examples/SharedMemory/PhysicsDirectC_API.h](examples/SharedMemory/PhysicsDirectC_API.h)
- [examples/SharedMemory/PhysicsLoopBack.cpp](examples/SharedMemory/PhysicsLoopBack.cpp)
- [examples/SharedMemory/PhysicsLoopBack.h](examples/SharedMemory/PhysicsLoopBack.h)
- [examples/SharedMemory/PhysicsServer.cpp](examples/SharedMemory/PhysicsServer.cpp)
- [examples/SharedMemory/PhysicsServer.h](examples/SharedMemory/PhysicsServer.h)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.h](examples/SharedMemory/PhysicsServerCommandProcessor.h)
- [examples/SharedMemory/PhysicsServerExample.cpp](examples/SharedMemory/PhysicsServerExample.cpp)
- [examples/SharedMemory/PhysicsServerExample.h](examples/SharedMemory/PhysicsServerExample.h)
- [examples/SharedMemory/PhysicsServerSharedMemory.cpp](examples/SharedMemory/PhysicsServerSharedMemory.cpp)
- [examples/SharedMemory/PhysicsServerSharedMemory.h](examples/SharedMemory/PhysicsServerSharedMemory.h)
- [examples/SharedMemory/RemoteGUIHelper.cpp](examples/SharedMemory/RemoteGUIHelper.cpp)
- [examples/SharedMemory/RemoteGUIHelper.h](examples/SharedMemory/RemoteGUIHelper.h)
- [examples/SharedMemory/RemoteGUIHelperTCP.cpp](examples/SharedMemory/RemoteGUIHelperTCP.cpp)
- [examples/SharedMemory/RemoteGUIHelperTCP.h](examples/SharedMemory/RemoteGUIHelperTCP.h)
- [examples/SharedMemory/RobotControlExample.cpp](examples/SharedMemory/RobotControlExample.cpp)
- [examples/SharedMemory/RobotControlExample.h](examples/SharedMemory/RobotControlExample.h)
- [examples/SharedMemory/SharedMemoryCommandProcessor.h](examples/SharedMemory/SharedMemoryCommandProcessor.h)
- [examples/SharedMemory/SharedMemoryCommands.h](examples/SharedMemory/SharedMemoryCommands.h)
- [examples/SharedMemory/SharedMemoryInProcessPhysicsC_API.cpp](examples/SharedMemory/SharedMemoryInProcessPhysicsC_API.cpp)
- [examples/SharedMemory/SharedMemoryInProcessPhysicsC_API.h](examples/SharedMemory/SharedMemoryInProcessPhysicsC_API.h)
- [examples/SharedMemory/SharedMemoryInterface.h](examples/SharedMemory/SharedMemoryInterface.h)
- [examples/SharedMemory/SharedMemoryPublic.h](examples/SharedMemory/SharedMemoryPublic.h)
- [examples/SharedMemory/b3PluginManager.cpp](examples/SharedMemory/b3PluginManager.cpp)
- [examples/SharedMemory/b3PluginManager.h](examples/SharedMemory/b3PluginManager.h)
- [examples/SharedMemory/grpc/ConvertGRPCBullet.cpp](examples/SharedMemory/grpc/ConvertGRPCBullet.cpp)
- [examples/SharedMemory/grpc/main.cpp](examples/SharedMemory/grpc/main.cpp)
- [examples/SharedMemory/grpc/premake4.lua](examples/SharedMemory/grpc/premake4.lua)
- [examples/SharedMemory/grpc/proto/pybullet.proto](examples/SharedMemory/grpc/proto/pybullet.proto)
- [examples/SharedMemory/grpc/pybullet_client.py](examples/SharedMemory/grpc/pybullet_client.py)
- [examples/SharedMemory/main.cpp](examples/SharedMemory/main.cpp)
- [examples/SharedMemory/physx/PhysXC_API.cpp](examples/SharedMemory/physx/PhysXC_API.cpp)
- [examples/SharedMemory/physx/PhysXC_API.h](examples/SharedMemory/physx/PhysXC_API.h)
- [examples/SharedMemory/physx/PhysXServerCommandProcessor.cpp](examples/SharedMemory/physx/PhysXServerCommandProcessor.cpp)
- [examples/SharedMemory/physx/PhysXServerCommandProcessor.h](examples/SharedMemory/physx/PhysXServerCommandProcessor.h)
- [examples/SharedMemory/physx/PhysXUserData.h](examples/SharedMemory/physx/PhysXUserData.h)
- [examples/SharedMemory/physx/URDF2PhysX.cpp](examples/SharedMemory/physx/URDF2PhysX.cpp)
- [examples/SharedMemory/physx/URDF2PhysX.h](examples/SharedMemory/physx/URDF2PhysX.h)
- [examples/SharedMemory/plugins/b3PluginAPI.h](examples/SharedMemory/plugins/b3PluginAPI.h)
- [examples/SharedMemory/plugins/b3PluginContext.h](examples/SharedMemory/plugins/b3PluginContext.h)
- [examples/SharedMemory/plugins/fileIOPlugin/fileIOPlugin.cpp](examples/SharedMemory/plugins/fileIOPlugin/fileIOPlugin.cpp)
- [examples/SharedMemory/plugins/fileIOPlugin/zipFileIO.h](examples/SharedMemory/plugins/fileIOPlugin/zipFileIO.h)
- [examples/SharedMemory/plugins/testPlugin/testplugin.cpp](examples/SharedMemory/plugins/testPlugin/testplugin.cpp)
- [examples/SharedMemory/plugins/testPlugin/testplugin.h](examples/SharedMemory/plugins/testPlugin/testplugin.h)
- [examples/SharedMemory/tcp/main.cpp](examples/SharedMemory/tcp/main.cpp)
- [examples/SharedMemory/udp/main.cpp](examples/SharedMemory/udp/main.cpp)
- [examples/ThirdPartyLibs/clsocket/CMakeLists.txt](examples/ThirdPartyLibs/clsocket/CMakeLists.txt)
- [examples/ThirdPartyLibs/clsocket/premake4.lua](examples/ThirdPartyLibs/clsocket/premake4.lua)
- [examples/ThirdPartyLibs/clsocket/src/Host.h](examples/ThirdPartyLibs/clsocket/src/Host.h)
- [examples/ThirdPartyLibs/clsocket/src/SimpleSocket.h](examples/ThirdPartyLibs/clsocket/src/SimpleSocket.h)
- [examples/ThirdPartyLibs/minizip/ioapi.c](examples/ThirdPartyLibs/minizip/ioapi.c)
- [examples/ThirdPartyLibs/minizip/ioapi.h](examples/ThirdPartyLibs/minizip/ioapi.h)
- [examples/ThirdPartyLibs/minizip/unzip.c](examples/ThirdPartyLibs/minizip/unzip.c)
- [examples/ThirdPartyLibs/minizip/unzip.h](examples/ThirdPartyLibs/minizip/unzip.h)
- [examples/Utils/b3BulletDefaultFileIO.h](examples/Utils/b3BulletDefaultFileIO.h)
- [examples/pybullet/examples/fileIOPlugin.py](examples/pybullet/examples/fileIOPlugin.py)
- [examples/pybullet/examples/graphicsClient.py](examples/pybullet/examples/graphicsClient.py)
- [examples/pybullet/examples/graphicsServer.py](examples/pybullet/examples/graphicsServer.py)
- [examples/pybullet/examples/otherPhysicsEngine.py](examples/pybullet/examples/otherPhysicsEngine.py)
- [examples/pybullet/gym/pybullet_utils/graphicsClient.py](examples/pybullet/gym/pybullet_utils/graphicsClient.py)
- [examples/pybullet/gym/pybullet_utils/transformations.py](examples/pybullet/gym/pybullet_utils/transformations.py)
- [examples/pybullet/pybullet.c](examples/pybullet/pybullet.c)
- [test/clsocket/EchoServer.cpp](test/clsocket/EchoServer.cpp)
- [test/clsocket/QueryDayTime.cpp](test/clsocket/QueryDayTime.cpp)
- [test/clsocket/premake4.lua](test/clsocket/premake4.lua)
- [test/enet/chat/client/main.cpp](test/enet/chat/client/main.cpp)
- [test/enet/chat/server/main.cpp](test/enet/chat/server/main.cpp)
- [test/enet/nat_punchthrough/client/main.cpp](test/enet/nat_punchthrough/client/main.cpp)
- [test/enet/nat_punchthrough/server/main.cpp](test/enet/nat_punchthrough/server/main.cpp)

</details>



The Physics Server is the core component of Bullet Physics' client-server architecture that processes physics commands, manages the simulation state, and returns results to clients. It provides a unified interface for applications to interact with the physics engine regardless of whether they're using C++, Python, or other languages through different communication channels.

For information about the client-side implementation, see [Python Bindings (pybullet)](#3.2).

## Architecture Overview

The Physics Server follows a command-based architecture that processes client commands, executes physics operations, and returns statuses back to clients. It supports multiple communication methods while maintaining a consistent command processing interface.

```mermaid
classDiagram
    class CommandProcessorInterface {
        +bool processCommand(SharedMemoryCommand& cmd, SharedMemoryStatus& status)
        +bool connect()
        +void disconnect()
        +bool isConnected()
        +void renderScene(int renderFlags)
        +void physicsDebugDraw(int debugDrawFlags)
    }
    
    class PhysicsServerCommandProcessor {
        -btMultiBodyDynamicsWorld* m_dynamicsWorld
        -btSoftRigidDynamicsWorld* m_softWorld
        -btDeformableMultiBodyDynamicsWorld* m_deformableWorld
        -PhysicsServerCommandProcessorInternalData* m_data
        -b3PluginManager m_pluginManager
        +bool processCommand(SharedMemoryCommand& cmd, SharedMemoryStatus& status)
        +bool loadUrdf(const char* urdfPath, ...)
        +void stepSimulation(double timeStep)
        +void resetSimulation()
    }
    
    class PhysicsServerSharedMemory {
        -PhysicsServerInternalData* m_data
        -SharedMemoryInterface* m_sharedMemory
        -SharedMemoryBlock* m_testBlocks[MAX_SHARED_MEMORY_BLOCKS]
        +bool connectSharedMemory(GUIHelperInterface* guiHelper)
        +void disconnectSharedMemory(bool deInitialize)
        +void processClientCommands()
    }

    CommandProcessorInterface <|-- PhysicsServerCommandProcessor
    PhysicsServerSharedMemory --> CommandProcessorInterface : uses
```

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.h:18-130](), [examples/SharedMemory/PhysicsServerSharedMemory.h:12-40](), [examples/SharedMemory/PhysicsCommandProcessorInterface.h:10-40]()

## Command Processing System

The core of the Physics Server is its command processing system, which receives commands from clients, processes them, and returns status information.

### Command Processing Pipeline

```mermaid
flowchart LR
    subgraph "Client"
        ClientCommand["SharedMemoryCommand"]
    end
    
    subgraph "Communication Layer"
        SM["Shared Memory"]
        Direct["Direct API"]
        Network["TCP/UDP/gRPC"]
    end
    
    subgraph "PhysicsServerSharedMemory"
        ReceiveCommand["Receive Command"]
        Dispatch["Dispatch to Processor"]
        SendStatus["Send Status"]
    end
    
    subgraph "PhysicsServerCommandProcessor"
        ProcessCommand["processCommand()"]
        
        subgraph "Command Handlers"
            LoadURDF["processLoadURDFCommand()"]
            LoadSDF["processLoadSDFCommand()"]
            Step["processForwardDynamicsCommand()"]
            GetStatus["processRequestActualStateCommand()"]
            ContactPoints["processRequestContactpointInformationCommand()"]
            Other["Other command handlers..."]
        end
        
        subgraph "Physics Engine"
            World["btMultiBodyDynamicsWorld"]
            Bodies["btMultiBody, btRigidBody"]
            Constraints["btTypedConstraint"]
        end
    end
    
    ClientCommand --> SM & Direct & Network
    SM & Direct & Network --> ReceiveCommand
    ReceiveCommand --> Dispatch
    Dispatch --> ProcessCommand
    ProcessCommand --> LoadURDF & LoadSDF & Step & GetStatus & ContactPoints & Other
    LoadURDF & LoadSDF & Step & GetStatus & ContactPoints & Other --> World
    World --> Bodies
    World --> Constraints
    LoadURDF & LoadSDF & Step & GetStatus & ContactPoints & Other --> SendStatus
```

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:525-1500](), [examples/SharedMemory/PhysicsServerSharedMemory.cpp:150-300]()

### Command Execution Flow

1. Client creates a `SharedMemoryCommand` with a specific command type (e.g., `CMD_LOAD_URDF`) [examples/SharedMemory/SharedMemoryPublic.h:47]().
2. Command is transmitted to the server via shared memory, direct API, or network.
3. `PhysicsServerSharedMemory` receives the command and passes it to `PhysicsServerCommandProcessor`.
4. `PhysicsServerCommandProcessor::processCommand()` identifies the command type and calls the appropriate handler [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:525-1500]().
5. Command handler executes the request, manipulating the physics world as needed.
6. Command handler creates a status response (e.g., `CMD_URDF_LOADING_COMPLETED`) [examples/SharedMemory/SharedMemoryPublic.h:137]().
7. Status is returned to the client.

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:525-1500](), [examples/SharedMemory/SharedMemoryCommands.h:1200-1300]()

## Command Types

The Physics Server supports a rich set of commands defined in the `EnumSharedMemoryClientCommand` enumeration [examples/SharedMemory/SharedMemoryPublic.h:43-125]():

| Command Category | Examples | Description |
|------------------|----------|-------------|
| Model Loading | `CMD_LOAD_URDF`, `CMD_LOAD_SDF`, `CMD_LOAD_MJCF` | Loading robot and environment models |
| Simulation Control | `CMD_STEP_FORWARD_SIMULATION`, `CMD_RESET_SIMULATION` | Controlling the physics simulation |
| State Management | `CMD_INIT_POSE`, `CMD_SEND_PHYSICS_SIMULATION_PARAMETERS` | Setting object poses and physics parameters |
| Querying State | `CMD_REQUEST_ACTUAL_STATE`, `CMD_REQUEST_COLLISION_INFO` | Retrieving physics state information |
| Interaction | `CMD_APPLY_EXTERNAL_FORCE`, `CMD_USER_CONSTRAINT` | Applying forces and creating constraints |
| Rendering | `CMD_REQUEST_CAMERA_IMAGE_DATA`, `CMD_REQUEST_DEBUG_LINES` | Retrieving rendering information |
| Advanced Features | `CMD_CALCULATE_INVERSE_DYNAMICS`, `CMD_CALCULATE_INVERSE_KINEMATICS` | Specialized physics calculations |

Sources: [examples/SharedMemory/SharedMemoryPublic.h:43-125](), [examples/SharedMemory/SharedMemoryCommands.h:1-500]()

## Internal Data Structures

The Physics Server maintains various internal data structures to track the simulation state within `PhysicsServerCommandProcessorInternalData`:

```mermaid
classDiagram
    class InternalBodyData {
        +btMultiBody* m_multiBody
        +btRigidBody* m_rigidBody
        +btSoftBody* m_softBody
        +string m_bodyName
        +btTransform m_rootLocalInertialFrame
        +btAlignedObjectArray~btTransform~ m_linkLocalInertialFrames
    }
    
    class InternalCollisionShapeData {
        +btCollisionShape* m_collisionShape
        +int m_used
    }
    
    class InternalVisualShapeData {
        +int m_tinyRendererVisualShapeIndex
        +int m_OpenGLGraphicsIndex
    }
    
    class InteralUserConstraintData {
        +btTypedConstraint* m_rbConstraint
        +btMultiBodyConstraint* m_mbConstraint
        +b3UserConstraint m_userConstraintData
    }
    
    PhysicsServerCommandProcessorInternalData --> InternalBodyData : m_bodyData
    PhysicsServerCommandProcessorInternalData --> InternalCollisionShapeData : m_collisionShapes
    PhysicsServerCommandProcessorInternalData --> InternalVisualShapeData : m_visualShapes
    PhysicsServerCommandProcessorInternalData --> InteralUserConstraintData : m_userConstraints
```

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:279-450]()

## Communication Methods

The Physics Server supports multiple communication methods to interact with clients:

### Shared Memory

The default communication method uses shared memory for efficient inter-process communication. The `PhysicsServerSharedMemory` class manages shared memory blocks using `SharedMemoryInterface` [examples/SharedMemory/PhysicsServerSharedMemory.cpp:50-100]().

### Direct API

For applications using the server within the same process, the Direct API (e.g., `PhysicsDirect`) allows function calls without inter-process overhead [examples/SharedMemory/PhysicsDirect.cpp:110-140]().

### Network Protocols

For distributed applications, the system supports several backends:
- **UDP/TCP**: Handled via `PhysicsClientUDP` and `PhysicsClientTCP` [examples/SharedMemory/PhysicsClientUDP.cpp](), [examples/SharedMemory/PhysicsClientTCP.cpp]().
- **gRPC**: Supported through the `grpcPlugin` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:71]().

Sources: [examples/SharedMemory/PhysicsClientC_API.h:25-37](), [examples/pybullet/pybullet.c:3-28]()

## Plugin System

The Physics Server includes a plugin manager (`b3PluginManager`) that allows extending its functionality at runtime [examples/SharedMemory/b3PluginManager.cpp:10-50]():

```mermaid
flowchart TB
    subgraph "PhysicsServerCommandProcessor"
        CommandProcessor["processCommand()"]
        CustomCommand["processCustomCommand()"]
    end
    
    subgraph "b3PluginManager"
        LoadPlugin["loadPlugin()"]
        ExecuteCommand["executePluginCommand()"]
    end
    
    subgraph "Plugins"
        TinyRenderer["tinyRendererPlugin"]
        CollisionFilter["collisionFilterPlugin"]
        PDControl["pdControlPlugin"]
        EGL["eglRendererPlugin"]
        FileIO["fileIOPlugin"]
    end

    CommandProcessor --> CustomCommand
    CustomCommand --> LoadPlugin
    CustomCommand --> ExecuteCommand
    LoadPlugin --> TinyRenderer & CollisionFilter & PDControl & EGL & FileIO
```

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:61](), [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:37](), [examples/SharedMemory/b3PluginManager.h:10-30]()

## Alternative Backends

While Bullet is the primary engine, the server architecture allows for alternative physics backends:
- **PhysX**: Implemented in `PhysXServerCommandProcessor` [examples/SharedMemory/physx/PhysXServerCommandProcessor.cpp]().
- **MuJoCo/DART**: Experimental support in the C API layer [examples/pybullet/pybullet.c:12-21]().

Sources: [examples/pybullet/pybullet.c:11-21](), [examples/SharedMemory/physx/PhysXServerCommandProcessor.cpp]()

## Performance Considerations

The Physics Server is designed for high-performance simulation:
1. **Shared Memory**: Minimizes overhead for local clients [examples/SharedMemory/SharedMemoryPublic.h:4]().
2. **Multi-threading**: Uses `b3ThreadPool` and `btThreadSupportInterface` for parallel tasks [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:146-192]().
3. **Simulation Islands**: Managed within the `btMultiBodyDynamicsWorld` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:129]().

Sources: [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:146-192](), [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:129]()

---

# Page: Python Bindings (pybullet)

# Python Bindings (pybullet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/findOpenGLGlewGlut.lua](build3/findOpenGLGlewGlut.lua)
- [build3/premake4.lua](build3/premake4.lua)
- [data/example_log_vr.bin](data/example_log_vr.bin)
- [data/reduced_cube/deform_cube.urdf](data/reduced_cube/deform_cube.urdf)
- [data/reduced_cube/reduced_cube.urdf](data/reduced_cube/reduced_cube.urdf)
- [docs/pybullet_quickstartguide.pdf](docs/pybullet_quickstartguide.pdf)
- [examples/ExampleBrowser/CMakeLists.txt](examples/ExampleBrowser/CMakeLists.txt)
- [examples/ExampleBrowser/ExampleEntries.cpp](examples/ExampleBrowser/ExampleEntries.cpp)
- [examples/ExampleBrowser/premake4.lua](examples/ExampleBrowser/premake4.lua)
- [examples/RobotSimulator/MinitaurSetup.cpp](examples/RobotSimulator/MinitaurSetup.cpp)
- [examples/RobotSimulator/MinitaurSetup.h](examples/RobotSimulator/MinitaurSetup.h)
- [examples/RobotSimulator/RobotSimulatorMain.cpp](examples/RobotSimulator/RobotSimulatorMain.cpp)
- [examples/RobotSimulator/b3RobotSimulatorClientAPI.cpp](examples/RobotSimulator/b3RobotSimulatorClientAPI.cpp)
- [examples/RobotSimulator/b3RobotSimulatorClientAPI.h](examples/RobotSimulator/b3RobotSimulatorClientAPI.h)
- [examples/RobotSimulator/premake4.lua](examples/RobotSimulator/premake4.lua)
- [examples/SharedMemory/CMakeLists.txt](examples/SharedMemory/CMakeLists.txt)
- [examples/SharedMemory/PhysicsClient.h](examples/SharedMemory/PhysicsClient.h)
- [examples/SharedMemory/PhysicsClientC_API.cpp](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsClientC_API.h](examples/SharedMemory/PhysicsClientC_API.h)
- [examples/SharedMemory/PhysicsClientExample.cpp](examples/SharedMemory/PhysicsClientExample.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp](examples/SharedMemory/PhysicsClientSharedMemory.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.h](examples/SharedMemory/PhysicsClientSharedMemory.h)
- [examples/SharedMemory/PhysicsDirect.cpp](examples/SharedMemory/PhysicsDirect.cpp)
- [examples/SharedMemory/PhysicsDirect.h](examples/SharedMemory/PhysicsDirect.h)
- [examples/SharedMemory/PhysicsLoopBack.cpp](examples/SharedMemory/PhysicsLoopBack.cpp)
- [examples/SharedMemory/PhysicsLoopBack.h](examples/SharedMemory/PhysicsLoopBack.h)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.h](examples/SharedMemory/PhysicsServerCommandProcessor.h)
- [examples/SharedMemory/PhysicsServerExample.cpp](examples/SharedMemory/PhysicsServerExample.cpp)
- [examples/SharedMemory/SharedMemoryCommands.h](examples/SharedMemory/SharedMemoryCommands.h)
- [examples/SharedMemory/SharedMemoryPublic.h](examples/SharedMemory/SharedMemoryPublic.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h](examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp)
- [examples/SharedMemory/premake4.lua](examples/SharedMemory/premake4.lua)
- [examples/SharedMemory/tcp/premake4.lua](examples/SharedMemory/tcp/premake4.lua)
- [examples/SharedMemory/udp/premake4.lua](examples/SharedMemory/udp/premake4.lua)
- [examples/Utils/RobotLoggingUtil.cpp](examples/Utils/RobotLoggingUtil.cpp)
- [examples/Utils/RobotLoggingUtil.h](examples/Utils/RobotLoggingUtil.h)
- [examples/pybullet/examples/dumpLog.py](examples/pybullet/examples/dumpLog.py)
- [examples/pybullet/examples/dumpVrLog.py](examples/pybullet/examples/dumpVrLog.py)
- [examples/pybullet/examples/manyspheres.py](examples/pybullet/examples/manyspheres.py)
- [examples/pybullet/examples/mimicJointConstraint.py](examples/pybullet/examples/mimicJointConstraint.py)
- [examples/pybullet/examples/profileTiming.py](examples/pybullet/examples/profileTiming.py)
- [examples/pybullet/examples/quadruped.py](examples/pybullet/examples/quadruped.py)
- [examples/pybullet/examples/reduced_deformable_cube.py](examples/pybullet/examples/reduced_deformable_cube.py)
- [examples/pybullet/examples/video_sync_mp4.py](examples/pybullet/examples/video_sync_mp4.py)
- [examples/pybullet/examples/vr_kuka_control.py](examples/pybullet/examples/vr_kuka_control.py)
- [examples/pybullet/examples/vr_kuka_setup.py](examples/pybullet/examples/vr_kuka_setup.py)
- [examples/pybullet/gym/pybullet_robots/__init__.py](examples/pybullet/gym/pybullet_robots/__init__.py)
- [examples/pybullet/gym/pybullet_robots/panda/__init__.py](examples/pybullet/gym/pybullet_robots/panda/__init__.py)
- [examples/pybullet/gym/pybullet_robots/panda/batchsim3.py](examples/pybullet/gym/pybullet_robots/panda/batchsim3.py)
- [examples/pybullet/gym/pybullet_robots/panda/batchsim3_grasp.py](examples/pybullet/gym/pybullet_robots/panda/batchsim3_grasp.py)
- [examples/pybullet/gym/pybullet_robots/panda/loadpanda.py](examples/pybullet/gym/pybullet_robots/panda/loadpanda.py)
- [examples/pybullet/gym/pybullet_robots/panda/loadpanda_grasp.py](examples/pybullet/gym/pybullet_robots/panda/loadpanda_grasp.py)
- [examples/pybullet/gym/pybullet_robots/panda/panda_sim.py](examples/pybullet/gym/pybullet_robots/panda/panda_sim.py)
- [examples/pybullet/gym/pybullet_robots/panda/panda_sim_grasp.py](examples/pybullet/gym/pybullet_robots/panda/panda_sim_grasp.py)
- [examples/pybullet/gym/pybullet_robots/xarm/loadxarm_sim.py](examples/pybullet/gym/pybullet_robots/xarm/loadxarm_sim.py)
- [examples/pybullet/premake4.lua](examples/pybullet/premake4.lua)
- [examples/pybullet/pybullet.c](examples/pybullet/pybullet.c)
- [test/SharedMemory/CMakeLists.txt](test/SharedMemory/CMakeLists.txt)
- [test/SharedMemory/premake4.lua](test/SharedMemory/premake4.lua)
- [test/SharedMemory/test.c](test/SharedMemory/test.c)

</details>



pybullet is the Python binding interface for the Bullet Physics Engine. It provides Python programmers with access to the simulation capabilities of Bullet, allowing them to create and interact with physics simulations, robots, and virtual environments through a simple, user-friendly Python API. Unlike other parts of the Bullet system, pybullet is designed to be used from the Python programming language rather than C++.

## Overview and Architecture

pybullet uses a client-server architecture to connect Python code to the Bullet Physics Engine. This architecture allows for flexible deployment options, including running simulations in the same process as Python or connecting to remote simulation servers.

The system consists of three main components:
1. **Python Module**: A Python extension module (pybullet) that provides the public API
2. **C API Layer**: A C interface that connects Python function calls to the Bullet engine
3. **Physics Server**: The backend that performs the actual physics simulation

```mermaid
flowchart TB
    subgraph "Python Process"
        PyApp["Python Application"]
        PyBullet["pybullet Module"]
    end
    
    subgraph "Communication Methods"
        Direct["Direct Connection"]
        SharedMem["Shared Memory"]
        UDP["UDP Connection"]
        TCP["TCP Connection"]
        GRPC["gRPC Connection"]
    end
    
    subgraph "Physics Server (C++)"
        PhysicsEngine["Bullet Physics Engine"]
        CommandProcessor["PhysicsServerCommandProcessor"]
    end
    
    PyApp -->|"import pybullet"| PyBullet
    PyBullet -->|"connect()"| Communication Methods
    Direct & SharedMem & UDP & TCP & GRPC -->|"Commands"| CommandProcessor
    CommandProcessor -->|"Executes"| PhysicsEngine
```

Sources:
- [examples/pybullet/pybullet.c:437-646]()
- [examples/SharedMemory/PhysicsClientC_API.h:25-40]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.h:18-32]()

## Connection Methods

pybullet offers multiple connection options to adapt to different use cases:

| Connection Method | Constant | Description | Use Cases |
|-------------------|----------|-------------|-----------|
| Direct | `pybullet.DIRECT` | In-process physics simulation | Default mode, fast simulation without UI |
| GUI | `pybullet.GUI` | In-process physics with OpenGL GUI | Interactive debugging, visualization |
| Shared Memory | `pybullet.SHARED_MEMORY` | Inter-process communication (local machine) | Connect to separate physics server |
| UDP | `pybullet.UDP` | Network-based connection | Remote simulation, distributed setup |
| TCP | `pybullet.TCP` | Network-based connection | Remote simulation, more reliable than UDP |
| gRPC | `pybullet.GRPC` | Network-based connection | Remote simulation with modern protocol |

```mermaid
graph LR
    subgraph "Python Client"
        pybullet["pybullet Module"]
    end
    
    subgraph "Connection Types"
        direction TB
        DIRECT["DIRECT (in-process)"]
        GUI["GUI (in-process with visualization)"]
        SHARED_MEMORY["SHARED_MEMORY (inter-process)"]
        NETWORK["Network (UDP/TCP/GRPC)"]
    end
    
    subgraph "Physics Server"
        PhysicsServer["PhysicsServerCommandProcessor"]
    end
    
    pybullet -->|"connect()"| Connection Types
    DIRECT --> PhysicsServer
    GUI --> PhysicsServer
    SHARED_MEMORY --> PhysicsServer
    NETWORK --> PhysicsServer
```

Sources:
- [examples/pybullet/pybullet.c:511-638]()
- [examples/SharedMemory/PhysicsClientC_API.h:25-40]()

## Implementation Architecture

The pybullet module is implemented as a C extension that interfaces between Python and the Bullet physics engine. Here's how it's structured:

```mermaid
graph TB
    subgraph "Python Interface"
        PyMod["pybullet Python Module"]
    end
    
    subgraph "C/C++ Binding Layer"
        PyC["pybullet.c<br/>(Python C API)"]
        CAPI["PhysicsClientC_API<br/>(C Interface)"]
        b3RobotSimAPI["b3RobotSimulatorClientAPI<br/>(C++ Wrapper)"]
    end
    
    subgraph "Client Implementations"
        DirectClient["PhysicsDirect<br/>(Direct Connection)"]
        SharedMemClient["PhysicsClientSharedMemory<br/>(Shared Memory)"]
        NetworkClient["Network Clients<br/>(UDP/TCP/GRPC)"]
    end
    
    subgraph "Physics Server"
        Processor["PhysicsServerCommandProcessor"]
        PhysicsEngine["Bullet Physics Engine"]
    end
    
    PyMod -->|"Python function calls"| PyC
    PyC -->|"C function calls"| CAPI
    CAPI --> b3RobotSimAPI
    b3RobotSimAPI --> DirectClient & SharedMemClient & NetworkClient
    DirectClient -->|"Direct function calls"| Processor
    SharedMemClient -->|"Shared memory commands"| Processor
    NetworkClient -->|"Network commands"| Processor
    Processor -->|"Executes physics"| PhysicsEngine
```

The `pybullet.c` file acts as the main Python C extension, handling the conversion of Python arguments to C types and calling the underlying C API functions [examples/pybullet/pybullet.c:96-342](). The `PhysicsClientC_API` provides a pure C interface to interact with the physics server [examples/SharedMemory/PhysicsClientC_API.h:43-58](). This C API is then wrapped by `b3RobotSimulatorClientAPI` in C++ for a more object-oriented approach [examples/RobotSimulator/b3RobotSimulatorClientAPI.h](). These client implementations (`PhysicsDirect`, `PhysicsClientSharedMemory`, etc.) then communicate with the `PhysicsServerCommandProcessor` which runs the Bullet Physics Engine [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:1-10]().

Sources:
- [examples/pybullet/pybullet.c:1-80]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:1-40]()
- [examples/SharedMemory/PhysicsDirect.h:1-20]()
- [examples/SharedMemory/PhysicsClientSharedMemory.h:1-30]()
- [examples/RobotSimulator/b3RobotSimulatorClientAPI.h]()

## Command Structure

pybullet uses a command-based architecture for communication between the Python client and the physics server. Commands are sent from the client to the server, and the server responds with status information.

```mermaid
sequenceDiagram
    participant PyApp as Python Application
    participant pybullet as pybullet Module
    participant PhysicsClient as PhysicsClient
    participant PhysicsServer as Physics Server
    
    PyApp->>pybullet: Function call (e.g. loadURDF())
    pybullet->>PhysicsClient: Create command
    PhysicsClient->>PhysicsServer: Submit command
    PhysicsServer->>PhysicsServer: Process command
    PhysicsServer->>PhysicsClient: Return status
    PhysicsClient->>pybullet: Parse status
    pybullet->>PyApp: Return result
```

The `SharedMemoryCommand` structure [examples/SharedMemory/SharedMemoryCommands.h:37-107]() defines the various commands that can be sent, such as `CMD_LOAD_URDF`, `CMD_STEP_FORWARD_SIMULATION`, etc. [examples/SharedMemory/SharedMemoryPublic.h:43-125](). The server responds with a `SharedMemoryStatus` structure, indicating success or failure and providing any requested data [examples/SharedMemory/SharedMemoryPublic.h:127-254]().

Sources:
- [examples/SharedMemory/SharedMemoryCommands.h:1-50]()
- [examples/SharedMemory/SharedMemoryPublic.h:43-125]()
- [examples/SharedMemory/SharedMemoryPublic.h:127-254]()

## Core API Structure

The pybullet API provides Python wrappers around key functionality in the Bullet Physics Engine:

```mermaid
graph TD
    subgraph "Connection Management"
        connect["connect()"]
        disconnect["disconnectPhysics()"]
        isConnected["isConnected()"]
    end
    
    subgraph "Physics Objects"
        loadURDF["loadURDF()"]
        loadSDF["loadSDF()"]
        loadMJCF["loadMJCF()"]
        removeBody["removeBody()"]
    end
    
    subgraph "Simulation Control"
        stepSimulation["stepSimulation()"]
        resetSimulation["resetSimulation()"]
        setGravity["setGravity()"]
        setTimeStep["setTimeStep()"]
    end
    
    subgraph "Object Control"
        getBasePositionAndOrientation["getBasePositionAndOrientation()"]
        resetBasePositionAndOrientation["resetBasePositionAndOrientation()"]
        getJointState["getJointState()"]
        setJointMotorControl2["setJointMotorControl2()"]
    end
    
    subgraph "Querying"
        getNumJoints["getNumJoints()"]
        getLinkState["getLinkState()"]
        getContactPoints["getContactPoints()"]
        rayTest["rayTest()"]
    end
    
    subgraph "Visualization"
        getCameraImage["getCameraImage()"]
        addUserDebugLine["addUserDebugLine()"]
addUserDebugText["addUserDebugText()"]
        configureDebugVisualizer["configureDebugVisualizer()"]
    end
```

Sources:
- [examples/pybullet/pybullet.c:345-400]()
- [examples/pybullet/pybullet.c:437-650]()
- [examples/pybullet/pybullet.c:718-748]()
- [examples/SharedMemory/PhysicsClientC_API.h:84-140]()

## Building and Packaging

The pybullet module is built and packaged as a Python extension module using setuptools. The setup process compiles the C/C++ code and generates a binary module that can be imported in Python.

```mermaid
graph LR
    subgraph "Build Process"
        setup["setup.py"]
        cFiles["C/C++ Source Files"]
        compile["Compilation"]
        extension["pybullet Python Extension"]
    end
    
    subgraph "Python Package"
        package["pybullet Package"]
        module["pybullet Module"]
        data["Example Data"]
    end
    
    setup -->|"Defines sources"| cFiles
    cFiles -->|"Compiles"| compile
    compile -->|"Creates"| extension
    extension -->|"Included in"| module
    module -->|"Part of"| package
    data -->|"Included in"| package
```

Sources:
- [setup.py:89-505]()
- [setup.py:506-524]()
- [examples/pybullet/CMakeLists.txt:58-65]()

## Command Flow

When a user calls a pybullet function, the command flows through several layers to reach the physics engine:

```mermaid
flowchart TB
    subgraph "Python Layer"
        PyCall["Python Function Call<br/>pybullet.loadURDF()"]
    end
    
    subgraph "C API Layer"
        CFunc["C Function<br/>b3LoadUrdfCommandInit()"]
        CmdStruct["SharedMemoryCommand Structure"]
    end
    
    subgraph "Client Layer"
        PhysicsClient["PhysicsClient::submitClientCommand()"]
    end
    
    subgraph "Server Layer"
        ServerProcessor["PhysicsServerCommandProcessor::processCommand()"]
        CommandHandler["Command Handler<br/>(e.g. processLoadURDFCommand)"]
    end
    
    subgraph "Physics Engine"
        BulletEngine["Bullet Physics Engine"]
    end
    
    PyCall -->|"Calls through Python C API"| CFunc
    CFunc -->|"Populates"| CmdStruct
    CmdStruct -->|"Passed to"| PhysicsClient
    PhysicsClient -->|"Submits to"| ServerProcessor
    ServerProcessor -->|"Dispatches to"| CommandHandler
    CommandHandler -->|"Executes in"| BulletEngine
```

Sources:
- [examples/pybullet/pybullet.c:482-507]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:482-507]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.h:28-35]()

## Examples of Common Operations

### Initialization and Cleanup

```python
import pybullet as p
import pybullet_data

# Connect to physics server
physicsClient = p.connect(p.GUI)  # or p.DIRECT for non-graphical version

# Add search path for example models
p.setAdditionalSearchPath(pybullet_data.getDataPath())

# Simulation setup
p.setGravity(0, 0, -9.81)

# Run simulation...

# Disconnect when done
p.disconnect()
```

### Loading Objects and Controlling Robots

```python
import pybullet as p

# Load a plane
planeId = p.loadURDF("plane.urdf")

# Load a robot
robotId = p.loadURDF("robot.urdf", [0, 0, 0], useFixedBase=True)

# Get joint information
numJoints = p.getNumJoints(robotId)

# Control a joint
p.setJointMotorControl2(
    bodyUniqueId=robotId,
    jointIndex=1,
    controlMode=p.POSITION_CONTROL,
    targetPosition=1.5
)

# Step the simulation
p.stepSimulation()
```

## Internal Data Flow

The internal data flow in pybullet shows how Python data is converted to C types and passed to the physics engine:

```mermaid
graph TB
    subgraph "Python Objects"
        PyArgs["Python Arguments"]
        PyTuple["PyTuple/PyList"]
    end
    
    subgraph "Conversion Layer"
        ParseArgs["PyArg_ParseTupleAndKeywords()"]
        ConvertType["Type Conversion Functions"]
    end
    
    subgraph "C Data Structures"
        CmdStruct["SharedMemoryCommand"]
        StatusStruct["SharedMemoryStatus"]
    end
    
    subgraph "Communication"
        Submit["b3SubmitClientCommandAndWaitStatus()"]
    end
    
    subgraph "Result Processing"
        ParseStatus["Parse Status"]
        BuildPyResult["Build Python Result"]
    end
    
    PyArgs -->|"Parse"| ParseArgs
    ParseArgs -->|"Extract values"| PyTuple
    PyTuple -->|"Convert to C types"| ConvertType
    ConvertType -->|"Fill command"| CmdStruct
    CmdStruct -->|"Submit"| Submit
    Submit -->|"Get response"| StatusStruct
    StatusStruct -->|"Extract data"| ParseStatus
    ParseStatus -->|"Convert to Python"| BuildPyResult
    BuildPyResult -->|"Return to Python"| PyArgs
```

Sources:
- [examples/pybullet/pybullet.c:96-156]()
- [examples/pybullet/pybullet.c:254-342]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:49-60]()

## Available Connection Methods Details

pybullet offers various connection methods to adapt to different use cases:

1.  **Direct Connection (`DIRECT`)**
    *   In-process physics simulation.
    *   Fastest performance with minimal overhead.
    *   No visualization.
    *   Implemented by `PhysicsDirect` [examples/SharedMemory/PhysicsDirect.cpp:111-118]() and `PhysicsDirectC_API` [examples/SharedMemory/PhysicsDirectC_API.cpp]().

2.  **GUI Connection (`GUI`)**
    *   In-process physics with OpenGL visualization.
    *   Interactive debugging and demonstration.
    *   Useful for development and testing.
    *   Uses the same underlying `PhysicsDirect` connection but with a GUI helper [examples/SharedMemory/PhysicsDirect.cpp:206-213]().

3.  **Shared Memory (`SHARED_MEMORY`)**
    *   Inter-process communication on the same machine.
    *   Connect to an existing physics server process (e.g., `PhysicsServerExample` [examples/SharedMemory/PhysicsServerExample.cpp:5-8]()).
    *   Useful for separating simulation from client code.
    *   Implemented by `PhysicsClientSharedMemory` [examples/SharedMemory/PhysicsClientSharedMemory.cpp:235-246]() and `PhysicsClientSharedMemory_C_API` [examples/SharedMemory/PhysicsClientSharedMemory_C_API.cpp]().

4.  **Network Connections (`UDP`, `TCP`, `GRPC`)**
    *   Connect to remote physics servers.
    *   Useful for distributed systems and remote computation.
    *   Different protocols offer varying performance/reliability tradeoffs.
    *   `UDP` is enabled by `BT_ENABLE_ENET` [examples/pybullet/pybullet.c:6-8]() and uses `PhysicsClientUDP_C_API` [examples/SharedMemory/PhysicsClientUDP_C_API.h]().
    *   `TCP` is enabled by `BT_ENABLE_CLSOCKET` [examples/pybullet/pybullet.c:26-28]() and uses `PhysicsClientTCP_C_API` [examples/SharedMemory/PhysicsClientTCP_C_API.h]().
    *   `gRPC` is enabled by `BT_ENABLE_GRPC` [examples/pybullet/pybullet.c:23-25]() and uses `PhysicsClientGRPC_C_API` [examples/SharedMemory/PhysicsClientGRPC_C_API.h]().

Sources:
- [examples/pybullet/pybullet.c:575-638]()
- [examples/SharedMemory/PhysicsClientC_API.h:25-36]()
- [examples/SharedMemory/PhysicsDirect.cpp:111-118]()
- [examples/SharedMemory/PhysicsDirect.cpp:206-213]()
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp:235-246]()
- [examples/pybullet/pybullet.c:6-8]()
- [examples/pybullet/pybullet.c:23-25]()
- [examples/pybullet/pybullet.c:26-28]()

## User Data Management

pybullet provides functionality to store and retrieve custom user data associated with physics objects:

```mermaid
graph TB
    subgraph "User Data API"
        addUserData["addUserData()"]
        getUserData["getUserData()"]
        removeUserData["removeUserData()"]
        getUserDataId["getUserDataId()"]
    end
    
    subgraph "Internal Storage"
        UserDataMap["SharedMemoryUserData Map<br/>(m_userDataMap)"]
        HandleLookup["SharedMemoryUserDataHashKey Map<br/>(m_userDataHandleLookup)"]
    end
    
    subgraph "Physics Objects"
        Body["Body"]
        Link["Link"]
        Visual["Visual Shape"]
    end
    
    addUserData -->|"Store data"| UserDataMap
    addUserData -->|"Create mapping"| HandleLookup
    getUserData -->|"Lookup by ID"| UserDataMap
    getUserDataId -->|"Find ID by parameters"| HandleLookup
    removeUserData -->|"Remove entry"| UserDataMap
    removeUserData -->|"Remove mapping"| HandleLookup
    
    Body -->|"Associated with"| UserDataMap
    Link -->|"Associated with"| UserDataMap
    Visual -->|"Associated with"| UserDataMap
```

The `addUserData` command [examples/SharedMemory/PhysicsClientC_API.h:136-137]() allows associating arbitrary data with a body, link, or visual shape. This data is stored in `m_userDataMap` and `m_userDataHandleLookup` within the client's internal data structures [examples/SharedMemory/PhysicsClientSharedMemory.cpp:70-71](), [examples/SharedMemory/PhysicsDirect.cpp:80-81]().

Sources:
- [examples/pybullet/pybullet.c:906-982]()
- [examples/SharedMemory/SharedMemoryUserData.h:1-40]()
- [examples/SharedMemory/PhysicsClientC_API.h:136-137]()
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp:70-71]()
- [examples/SharedMemory/PhysicsDirect.cpp:80-81]()

## Module Build Details

The pybullet module is built by compiling a large number of C/C++ source files and linking them into a Python extension module:

```mermaid
graph TB
    subgraph "Build System"
        setup["setup.py"]
        CMake["CMakeLists.txt"]
        Premake["premake4.lua"]
    end
    
    subgraph "Source Files"
        PybulletSource["pybullet.c"]
        ClientAPI["PhysicsClientC_API.cpp"]
        CoreBullet["Bullet Physics Engine Sources"]
        Utils["Utility Libraries"]
        Plugins["Plugins (e.g., pdControlPlugin, tinyRendererPlugin)"]
    end
    
    subgraph "Build Tools"
        Compiler["C/C++ Compiler"]
        Linker["Linker"]
    end
    
    subgraph "Output"
        PythonModule["pybullet.pyd/.so"]
        Package["pybullet Package"]
    end
    
    setup -->|"Configure build"| CMake
    CMake -->|"Define targets"| Compiler
    Premake -->|"Alternative build system"| Compiler
    
    PybulletSource --> Compiler
    ClientAPI --> Compiler
    CoreBullet --> Compiler
    Utils --> Compiler
    Plugins --> Compiler
    
    Compiler -->|"Object files"| Linker
    Linker -->|"Create module"| PythonModule
    PythonModule -->|"Include in"| Package
```

The `setup.py` script orchestrates the build process for the Python package. It uses `CMakeLists.txt` [examples/pybullet/CMakeLists.txt]() or `premake4.lua` [examples/pybullet/premake4.lua]() to define the compilation of various C++ sources, including `pybullet.c` [examples/pybullet/pybullet.c](), `PhysicsClientC_API.cpp` [examples/SharedMemory/PhysicsClientC_API.cpp](), and various plugins like `pdControlPlugin.cpp` [examples/SharedMemory/plugins/pdControlPlugin/pdControlPlugin.cpp]() and `tinyRendererPlugin.cpp` [examples/SharedMemory/plugins/tinyRendererPlugin/tinyRendererPlugin.cpp]().

Sources:
- [setup.py:103-382]()
- [setup.py:477-524]()
- [examples/pybullet/CMakeLists.txt:1-64]()
- [examples/pybullet/premake4.lua]()
- [examples/SharedMemory/plugins/pdControlPlugin/pdControlPlugin.cpp]()
- [examples/SharedMemory/plugins/tinyRendererPlugin/tinyRendererPlugin.cpp]()

## Version and Configuration Information

The pybullet module provides functions to query version and configuration information:

-   **btGetVersion()**: Returns the Bullet version number.
-   **btIsDoublePrecision()**: Indicates if Bullet was built with double precision.

```python
import pybullet as p

# Connect to physics server
p.connect(p.DIRECT)

# Get Bullet version
version = p.getAPIVersion()
print(f"Bullet version: {version}")

# Check if using double precision
isDouble = p.isNumpyEnabled() # This function actually checks for numpy support, not double precision directly.
print(f"Using double precision: {isDouble}")
```

Note: The `isNumpyEnabled()` function in pybullet actually checks for NumPy support, not double precision directly. The precision is typically configured at compile time (e.g., using `BT_USE_DOUBLE_PRECISION` macro in `btScalar.h` [src/LinearMath/btScalar.h:30-42]()).

Sources:
- [src/LinearMath/btScalar.h:30-42]()
- [setup.py:73-74]()
- [VERSION:1-2]()

## Summary

pybullet provides a rich Python interface to the Bullet Physics Engine, enabling Python developers to create and interact with physics simulations. The system is built on a client-server architecture that supports various connection methods and offers a comprehensive API for physics simulation, robot control, and visualization.

The implementation bridges Python and C/C++ through a well-defined interface that handles data conversion, command processing, and status reporting. This design allows for flexible deployment scenarios while providing high-performance physics simulation accessible through a simple, user-friendly Python API.

---

# Page: Model Import System

# Model Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/obj2sdf/obj2sdf.cpp](Extras/obj2sdf/obj2sdf.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h)
- [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp](examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h)
- [examples/Importers/ImportObjDemo/ImportObjExample.cpp](examples/Importers/ImportObjDemo/ImportObjExample.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp](examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.h](examples/Importers/ImportObjDemo/LoadMeshFromObj.h)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp](examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h](examples/Importers/ImportURDFDemo/BulletUrdfImporter.h)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp](examples/Importers/ImportURDFDemo/URDF2Bullet.cpp)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.h](examples/Importers/ImportURDFDemo/URDF2Bullet.h)
- [examples/Importers/ImportURDFDemo/URDFImporterInterface.h](examples/Importers/ImportURDFDemo/URDFImporterInterface.h)
- [examples/Importers/ImportURDFDemo/URDFJointTypes.h](examples/Importers/ImportURDFDemo/URDFJointTypes.h)
- [examples/Importers/ImportURDFDemo/UrdfParser.cpp](examples/Importers/ImportURDFDemo/UrdfParser.cpp)
- [examples/Importers/ImportURDFDemo/UrdfParser.h](examples/Importers/ImportURDFDemo/UrdfParser.h)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h)
- [examples/Tutorial/Tutorial.cpp](examples/Tutorial/Tutorial.cpp)

</details>



## Purpose and Overview

The Model Import System is responsible for loading and converting physical models from various robotics file formats into the Bullet Physics Engine. This system serves as the critical bridge between standardized model descriptions and Bullet's simulation capabilities, specifically targeting `btMultiBody` and `btRigidBody` representations.

The import system supports the following model formats:
- **URDF** (Universal Robot Description Format)
- **SDF** (Simulation Description Format) 
- **MJCF** (MuJoCo XML Format)
- **Asset Formats**: OBJ, STL, and Collada for visual and collision geometries.

For detailed technical pipelines, see:
- [URDF, SDF, and MJCF Importers](#4.1) for XML parsing and physics conversion.
- [Mesh and Asset Loading](#4.2) for geometry processing and convex decomposition.

## Architecture Overview

The Model Import System follows a layered architecture that separates XML parsing, internal model representation, and physics object creation via the `MultiBodyCreationInterface`.

### Model Import Pipeline
The following diagram illustrates the flow from a raw file to a simulation-ready object in the `btDynamicsWorld`.

```mermaid
flowchart TD
    ModelFile["Model File<br/>(URDF/SDF/MJCF)"] --> ImporterInterface["URDFImporterInterface"]
    ImporterInterface --> |implements| Importers
    
    subgraph Importers["Importers"]
        URDF["BulletURDFImporter"] --> Parser
        MJCF["BulletMJCFImporter"] --> Parser
    end
    
    subgraph Parser["Parser"]
        UrdfParser["UrdfParser"] --> |creates| ModelStructure["UrdfModel/UrdfLink/UrdfJoint"]
    end
    
    ModelStructure --> Converter["URDF2Bullet.cpp"]
    
    Converter --> |calls| CreationInterface["MultiBodyCreationInterface"]
    CreationInterface --> |implements| Creator["MyMultiBodyCreator"]
    
    Creator --> PhysicsObjects
    
    subgraph PhysicsObjects["Bullet Physics Objects"]
        RigidBody["btRigidBody"]
        MultiBody["btMultiBody"]
        CollisionShapes["btCollisionShape"]
        Constraints["btTypedConstraint"]
    end
    
    PhysicsObjects --> World["btDynamicsWorld"]
```
Sources: [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h:17-19](), [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h:23-25](), [examples/Importers/ImportURDFDemo/URDF2Bullet.h:36-44](), [examples/Importers/ImportURDFDemo/UrdfParser.h:281-338]()

## Core Importer Components

### URDFImporterInterface
The `URDFImporterInterface` defines the common API for all robot model importers. It abstracts the underlying format, providing unified access to hierarchy, inertial properties, and joint limits.

| Method | Description |
| :--- | :--- |
| `loadURDF` | Parses URDF XML files [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:15-15](). |
| `getMassAndInertia` | Retrieves link mass properties [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:48-48](). |
| `getJointInfo` | Extracts kinematics and limits [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:57-57](). |
| `convertLinkCollisionShapes` | Generates Bullet collision shapes [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:85-85](). |

Sources: [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:10-108]()

### BulletURDFImporter & BulletMJCFImporter
These classes implement the interface for their respective formats. 
- `BulletURDFImporter` utilizes `UrdfParser` to handle both URDF and SDF files [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:135-231]().
- `BulletMJCFImporter` manages MuJoCo-specific features like asset directories and default class properties [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:178-221]().

Sources: [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h:17-97](), [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h:23-91]()

## Model Representation and Conversion

### Internal Data Structures
The `UrdfParser` populates an `UrdfModel` structure. This structure is a "Code Entity Space" representation of the XML, allowing Bullet to process the model without re-parsing the file.

```mermaid
classDiagram
    class UrdfModel {
        +string m_name
        +btHashMap m_links
        +btHashMap m_joints
        +UrdfDeformable m_deformable
    }
    class UrdfLink {
        +UrdfInertia m_inertia
        +btArray m_visualArray
        +btArray m_collisionArray
    }
    class UrdfJoint {
        +UrdfJointTypes m_type
        +btTransform m_parentLinkToJointTransform
        +double m_lowerLimit
        +double m_upperLimit
    }
    UrdfModel *-- UrdfLink
    UrdfModel *-- UrdfJoint
    UrdfLink *-- UrdfVisual
    UrdfLink *-- UrdfCollision
```
Sources: [examples/Importers/ImportURDFDemo/UrdfParser.h:147-203](), [examples/Importers/ImportURDFDemo/UrdfParser.h:281-301]()

### The URDF2Bullet Converter
The conversion logic in `URDF2Bullet.cpp` bridges the gap between the `UrdfModel` and the physics engine. It iterates through the link tree [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:202-230]() and invokes the `MultiBodyCreationInterface` to instantiate objects.

Key flags (`ConvertURDFFlags`) control the conversion:
- `CUF_USE_URDF_INERTIA`: Use file-provided inertia instead of calculating from shape [examples/Importers/ImportURDFDemo/URDFJointTypes.h:85-85]().
- `CUF_USE_MJCF`: Specific handling for MuJoCo models [examples/Importers/ImportURDFDemo/URDFJointTypes.h:86-86]().
- `CUF_MERGE_FIXED_LINKS`: Simplifies the multi-body by merging links connected by fixed joints [examples/Importers/ImportURDFDemo/URDFJointTypes.h:103-103]().

## Mesh and Asset Loading
Collision and visual geometries are often defined in external files (OBJ, STL, DAE). The `b3ImportMeshUtility` serves as the primary entry point for loading these assets.

- **OBJ Loading**: Uses `tiny_obj_loader` to parse Wavefront files [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:67-75]().
- **Collision Shapes**: The system can generate `btConvexHullShape` for convex meshes or `btBvhTriangleMeshShape` for static/concave environments [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:700-750]().
- **Convex Decomposition**: For complex concave dynamic objects, Bullet integrates **VHACD** to decompose meshes into sets of convex hulls.

For details, see [Mesh and Asset Loading](#4.2).

Sources: [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:49-197](), [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp:34-300]()

## Usage in Example Browser
The `ImportURDFSetup` and `ImportMJCFSetup` classes demonstrate how to use these importers in a standalone application.

```cpp
// Snippet from ImportMJCFSetup.cpp
BulletMJCFImporter importer(m_guiHelper, 0, &fileIO, flags);
if (importer.loadMJCF(m_fileName, &logger)) {
    MyMultiBodyCreator creation(m_guiHelper);
    ConvertURDF2Bullet(importer, creation, rootTrans, m_dynamicsWorld, true, importer.getPathPrefix(), CUF_USE_MJCF);
}
```
Sources: [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp:204-230]()

---

# Page: URDF, SDF, and MJCF Importers

# URDF, SDF, and MJCF Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h)
- [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp](examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp](examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h](examples/Importers/ImportURDFDemo/BulletUrdfImporter.h)
- [examples/Importers/ImportURDFDemo/ImportURDFSetup.cpp](examples/Importers/ImportURDFDemo/ImportURDFSetup.cpp)
- [examples/Importers/ImportURDFDemo/MultiBodyCreationInterface.h](examples/Importers/ImportURDFDemo/MultiBodyCreationInterface.h)
- [examples/Importers/ImportURDFDemo/MyMultiBodyCreator.cpp](examples/Importers/ImportURDFDemo/MyMultiBodyCreator.cpp)
- [examples/Importers/ImportURDFDemo/MyMultiBodyCreator.h](examples/Importers/ImportURDFDemo/MyMultiBodyCreator.h)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp](examples/Importers/ImportURDFDemo/URDF2Bullet.cpp)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.h](examples/Importers/ImportURDFDemo/URDF2Bullet.h)
- [examples/Importers/ImportURDFDemo/URDFImporterInterface.h](examples/Importers/ImportURDFDemo/URDFImporterInterface.h)
- [examples/Importers/ImportURDFDemo/URDFJointTypes.h](examples/Importers/ImportURDFDemo/URDFJointTypes.h)
- [examples/Importers/ImportURDFDemo/UrdfParser.cpp](examples/Importers/ImportURDFDemo/UrdfParser.cpp)
- [examples/Importers/ImportURDFDemo/UrdfParser.h](examples/Importers/ImportURDFDemo/UrdfParser.h)
- [examples/pybullet/examples/snake.py](examples/pybullet/examples/snake.py)
- [examples/pybullet/gym/pybullet_utils/__init__.py](examples/pybullet/gym/pybullet_utils/__init__.py)
- [examples/pybullet/gym/pybullet_utils/examples/combineUrdf.py](examples/pybullet/gym/pybullet_utils/examples/combineUrdf.py)
- [examples/pybullet/gym/pybullet_utils/examples/combined.py](examples/pybullet/gym/pybullet_utils/examples/combined.py)
- [examples/pybullet/gym/pybullet_utils/examples/mjcf2urdf.py](examples/pybullet/gym/pybullet_utils/examples/mjcf2urdf.py)
- [examples/pybullet/gym/pybullet_utils/urdfEditor.py](examples/pybullet/gym/pybullet_utils/urdfEditor.py)

</details>



The Model Import System in Bullet Physics provides a robust pipeline for converting XML-based robot and scene descriptions into functional physics objects, primarily `btMultiBody` or `btRigidBody` structures. This system supports the Unified Robot Description Format (**URDF**), Simulation Description Format (**SDF**), and MuJoCo Control Format (**MJCF**).

### Overview of the Import Pipeline

The pipeline follows a distinct three-stage process:
1.  **Parsing**: XML content is processed into intermediate C++ data structures (`UrdfModel`, `UrdfLink`, `UrdfJoint`).
2.  **Resource Management**: Meshes, textures, and materials are resolved and loaded into memory.
3.  **Conversion**: The intermediate model is traversed to instantiate Bullet-specific entities (links, joints, and colliders) using a creation interface.

#### Data Flow Diagram: XML to Physics World

This diagram illustrates the flow from a raw URDF/SDF file to a `btMultiBodyDynamicsWorld`.

Title: URDF Import Data Flow
```mermaid
graph TD
    subgraph "Parsing Stage"
        A[".urdf / .sdf File"] --> B["UrdfParser::loadUrdf"]
        B --> C["UrdfModel (Intermediate)"]
    end

    subgraph "Resource Stage"
        C --> D["BulletURDFImporter::convertLinkVisualShapes"]
        C --> E["BulletURDFImporter::convertLinkCollisionShapes"]
        D --> F["Visual Assets (GLInstance)"]
        E --> G["btCollisionShape"]
    end

    subgraph "Construction Stage"
        C --> H["ConvertURDF2Bullet"]
        H --> I["MyMultiBodyCreator"]
        I --> J["btMultiBody / btRigidBody"]
        J --> K["btMultiBodyDynamicsWorld"]
    end
```
Sources: [examples/Importers/ImportURDFDemo/UrdfParser.cpp:196-228](), [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:135-231](), [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:202-210](), [examples/Importers/ImportURDFDemo/ImportURDFSetup.cpp:175-199]()

---

### UrdfParser and Intermediate Structures

The `UrdfParser` class is responsible for the initial XML processing using `tinyxml2` [examples/Importers/ImportURDFDemo/UrdfParser.cpp:2-7](). It populates an `UrdfModel` structure which acts as a format-agnostic representation of the articulated system.

*   **`UrdfModel`**: Contains hashmaps of links, joints, and materials [examples/Importers/ImportURDFDemo/UrdfParser.h:281-295]().
*   **`UrdfLink`**: Represents a rigid body segment, containing arrays of `UrdfVisual` and `UrdfCollision` shapes [examples/Importers/ImportURDFDemo/UrdfParser.h:147-174]().
*   **`UrdfJoint`**: Defines the kinematic relationship between a parent and child link, including limits and dynamics (damping/friction) [examples/Importers/ImportURDFDemo/UrdfParser.h:175-203]().

The parser supports non-standard URDF extensions such as **Deformable Bodies** (`UrdfDeformable`) and **Reduced Deformable Bodies** (`UrdfReducedDeformable`) for soft-body simulation [examples/Importers/ImportURDFDemo/UrdfParser.h:227-280]().

Sources: [examples/Importers/ImportURDFDemo/UrdfParser.h:147-300](), [examples/Importers/ImportURDFDemo/UrdfParser.cpp:103-234]()

---

### BulletURDFImporter: Resource Management

The `BulletURDFImporter` implements the `URDFImporterInterface`. It manages the lifecycle of collision shapes and visual assets during the import process.

*   **Collision Shape Creation**: `convertLinkCollisionShapes` iterates through a link's collision elements and generates `btCollisionShape` instances (Box, Sphere, Capsule, Cylinder, or Mesh) [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:72-85]().
*   **Mesh Loading**: It utilizes `b3ImportMeshUtility` to load external files like `.obj`, `.stl`, and `.dae` [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:19-34]().
*   **Path Management**: It maintains a `m_pathPrefix` to resolve relative paths for textures and meshes [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:54-72]().

#### Code Entity Mapping: Importer Interface

Title: Importer Interface and Implementation
```mermaid
classDiagram
    class URDFImporterInterface {
        <<interface>>
        +loadURDF(fileName)
        +getMassAndInertia(linkIndex)
        +getJointInfo(linkIndex)
        +convertLinkCollisionShapes(linkIndex)
    }
    class BulletURDFImporter {
        -BulletURDFInternalData* m_data
        +loadURDF(fileName)
        +convertURDFToCollisionShape()
    }
    class UrdfParser {
        +loadUrdf(xmlString)
        +getModel() UrdfModel
    }
    URDFImporterInterface <|-- BulletURDFImporter
    BulletURDFImporter *-- UrdfParser
```
Sources: [examples/Importers/ImportURDFDemo/URDFImporterInterface.h:10-108](), [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h:17-97](), [examples/Importers/ImportURDFDemo/UrdfParser.h:325-360]()

---

### URDF2Bullet and MultiBody Conversion

The `ConvertURDF2Bullet` function is the core logic that translates the kinematic tree into a Bullet physics object [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:202-210]().

1.  **Cache Initialization**: `InitURDF2BulletCache` computes the number of joints and determines parent-child indices [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:133-169]().
2.  **Recursive Traversal**: The algorithm starts at the root link and recursively processes children.
3.  **Featherstone Initialization**: If `createMultiBody` is true, it initializes a `btMultiBody` using the mass and inertia data provided by the importer [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:51-100]().
4.  **Joint Mapping**: `UrdfJointTypes` are mapped to `btMultiBody` joint types (e.g., `URDFRevoluteJoint` to `eRevolute`) [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:235-240]().

#### MyMultiBodyCreator Interface
The `MyMultiBodyCreator` (implementing `MultiBodyCreationInterface`) abstracts the actual instantiation of Bullet objects. This allows the importer to create either `btMultiBody` (articulated) or a collection of `btRigidBody` connected by `btGeneric6DofSpring2Constraint` [examples/Importers/ImportURDFDemo/MyMultiBodyCreator.cpp:14-30]().

Sources: [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp:102-169](), [examples/Importers/ImportURDFDemo/MyMultiBodyCreator.cpp:21-60](), [examples/Importers/ImportURDFDemo/URDFJointTypes.h:7-17]()

---

### BulletMJCFImporter

The `BulletMJCFImporter` handles the MuJoCo MJCF format. While it shares some logic with the URDF pipeline, MJCF files can contain multiple models and complex default settings [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:178-202]().

*   **Compiler Settings**: Processes `<compiler>` tags for coordinate units (degree vs radian) and directory prefixes [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:190-195]().
*   **Asset Management**: Loads meshes and textures defined in the `<asset>` section [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:145-148]().
*   **Equality Constraints**: MJCF-specific constraints (like weld or connect) are processed to add additional Bullet constraints to the dynamics world.

Sources: [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp:178-221]()

---

### ConvertURDFFlags

The import behavior can be customized using `ConvertURDFFlags`. These flags are passed to the importer and the `ConvertURDF2Bullet` function [examples/Importers/ImportURDFDemo/URDFJointTypes.h:81-109]().

| Flag | Description |
| :--- | :--- |
| `CUF_USE_URDF_INERTIA` | Use inertia values from XML instead of calculating from collision shape. |
| `CUF_USE_SELF_COLLISION` | Enable collision detection between links of the same multibody. |
| `CUF_MAINTAIN_LINK_ORDER` | Keep the link indices exactly as they appear in the file. |
| `CUF_MERGE_FIXED_LINKS` | Optimize the model by merging links connected by fixed joints. |
| `CUF_USE_MJCF` | Specifically triggers MJCF parsing logic. |
| `CUF_PARSE_SENSORS` | Extract sensor definitions (IMU, Force-Torque) from the file. |

Sources: [examples/Importers/ImportURDFDemo/URDFJointTypes.h:81-109](), [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp:196-228]()

---

# Page: Mesh and Asset Loading

# Mesh and Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/ConvexDecomposition/ConvexBuilder.cpp](Extras/ConvexDecomposition/ConvexBuilder.cpp)
- [Extras/ConvexDecomposition/ConvexBuilder.h](Extras/ConvexDecomposition/ConvexBuilder.h)
- [Extras/ConvexDecomposition/ConvexDecomposition.cpp](Extras/ConvexDecomposition/ConvexDecomposition.cpp)
- [Extras/ConvexDecomposition/ConvexDecomposition.h](Extras/ConvexDecomposition/ConvexDecomposition.h)
- [Extras/ConvexDecomposition/cd_hull.cpp](Extras/ConvexDecomposition/cd_hull.cpp)
- [Extras/ConvexDecomposition/cd_vector.h](Extras/ConvexDecomposition/cd_vector.h)
- [Extras/ConvexDecomposition/cd_wavefront.cpp](Extras/ConvexDecomposition/cd_wavefront.cpp)
- [Extras/ConvexDecomposition/cd_wavefront.h](Extras/ConvexDecomposition/cd_wavefront.h)
- [Extras/ConvexDecomposition/concavity.cpp](Extras/ConvexDecomposition/concavity.cpp)
- [Extras/ConvexDecomposition/concavity.h](Extras/ConvexDecomposition/concavity.h)
- [Extras/ConvexDecomposition/float_math.cpp](Extras/ConvexDecomposition/float_math.cpp)
- [Extras/ConvexDecomposition/splitplane.cpp](Extras/ConvexDecomposition/splitplane.cpp)
- [Extras/ConvexDecomposition/vlookup.cpp](Extras/ConvexDecomposition/vlookup.cpp)
- [Extras/HACD/hacdCircularList.h](Extras/HACD/hacdCircularList.h)
- [Extras/HACD/hacdCircularList.inl](Extras/HACD/hacdCircularList.inl)
- [Extras/HACD/hacdGraph.cpp](Extras/HACD/hacdGraph.cpp)
- [Extras/HACD/hacdGraph.h](Extras/HACD/hacdGraph.h)
- [Extras/HACD/hacdHACD.cpp](Extras/HACD/hacdHACD.cpp)
- [Extras/HACD/hacdHACD.h](Extras/HACD/hacdHACD.h)
- [Extras/HACD/hacdICHull.cpp](Extras/HACD/hacdICHull.cpp)
- [Extras/HACD/hacdICHull.h](Extras/HACD/hacdICHull.h)
- [Extras/HACD/hacdManifoldMesh.cpp](Extras/HACD/hacdManifoldMesh.cpp)
- [Extras/HACD/hacdManifoldMesh.h](Extras/HACD/hacdManifoldMesh.h)
- [Extras/HACD/hacdVector.h](Extras/HACD/hacdVector.h)
- [Extras/HACD/hacdVector.inl](Extras/HACD/hacdVector.inl)
- [Extras/Serialize/BulletXmlWorldImporter/btBulletXmlWorldImporter.cpp](Extras/Serialize/BulletXmlWorldImporter/btBulletXmlWorldImporter.cpp)
- [Extras/Serialize/BulletXmlWorldImporter/btBulletXmlWorldImporter.h](Extras/Serialize/BulletXmlWorldImporter/btBulletXmlWorldImporter.h)
- [Extras/obj2sdf/obj2sdf.cpp](Extras/obj2sdf/obj2sdf.cpp)
- [data/multibody.bullet](data/multibody.bullet)
- [examples/CommonInterfaces/CommonWindowInterface.h](examples/CommonInterfaces/CommonWindowInterface.h)
- [examples/Importers/ImportColladaDemo/LoadMeshFromCollada.cpp](examples/Importers/ImportColladaDemo/LoadMeshFromCollada.cpp)
- [examples/Importers/ImportColladaDemo/LoadMeshFromCollada.h](examples/Importers/ImportColladaDemo/LoadMeshFromCollada.h)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp)
- [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h](examples/Importers/ImportMeshUtility/b3ImportMeshUtility.h)
- [examples/Importers/ImportObjDemo/ImportObjExample.cpp](examples/Importers/ImportObjDemo/ImportObjExample.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp](examples/Importers/ImportObjDemo/LoadMeshFromObj.cpp)
- [examples/Importers/ImportObjDemo/LoadMeshFromObj.h](examples/Importers/ImportObjDemo/LoadMeshFromObj.h)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp)
- [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h](examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.h)
- [examples/Importers/ImportSTLDemo/LoadMeshFromSTL.h](examples/Importers/ImportSTLDemo/LoadMeshFromSTL.h)
- [examples/Importers/ImportURDFDemo/UrdfFindMeshFile.h](examples/Importers/ImportURDFDemo/UrdfFindMeshFile.h)
- [examples/OpenGLWindow/CMakeLists.txt](examples/OpenGLWindow/CMakeLists.txt)
- [examples/OpenGLWindow/GLFWOpenGLWindow.cpp](examples/OpenGLWindow/GLFWOpenGLWindow.cpp)
- [examples/OpenGLWindow/GLPrimitiveRenderer.cpp](examples/OpenGLWindow/GLPrimitiveRenderer.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.cpp](examples/OpenGLWindow/MacOpenGLWindow.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.h](examples/OpenGLWindow/MacOpenGLWindow.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.h](examples/OpenGLWindow/MacOpenGLWindowObjC.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.m](examples/OpenGLWindow/MacOpenGLWindowObjC.m)
- [examples/OpenGLWindow/Win32OpenGLWindow.cpp](examples/OpenGLWindow/Win32OpenGLWindow.cpp)
- [examples/OpenGLWindow/Win32OpenGLWindow.h](examples/OpenGLWindow/Win32OpenGLWindow.h)
- [examples/OpenGLWindow/Win32Window.cpp](examples/OpenGLWindow/Win32Window.cpp)
- [examples/OpenGLWindow/fontstash.cpp](examples/OpenGLWindow/fontstash.cpp)
- [examples/OpenGLWindow/opengl_fontstashcallbacks.cpp](examples/OpenGLWindow/opengl_fontstashcallbacks.cpp)
- [examples/OpenGLWindow/premake4.lua](examples/OpenGLWindow/premake4.lua)
- [examples/ThirdPartyLibs/BussIK/CMakeLists.txt](examples/ThirdPartyLibs/BussIK/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/CMakeLists.txt](examples/ThirdPartyLibs/Gwen/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp](examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp)
- [examples/ThirdPartyLibs/Gwen/Macros.h](examples/ThirdPartyLibs/Gwen/Macros.h)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp)
- [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h](examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.h)
- [examples/ThirdPartyLibs/stb_image/stb_image_write.h](examples/ThirdPartyLibs/stb_image/stb_image_write.h)
- [examples/Tutorial/Tutorial.cpp](examples/Tutorial/Tutorial.cpp)
- [examples/pybullet/gym/pybullet_envs/bullet/__init__.py](examples/pybullet/gym/pybullet_envs/bullet/__init__.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging.proto](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging.proto)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging_pb2.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging_pb2.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/timestamp.proto](examples/pybullet/gym/pybullet_envs/minitaur/envs/timestamp.proto)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/timestamp_pb2.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/timestamp_pb2.py)
- [src/Bullet3Common/b3CommandLineArgs.h](src/Bullet3Common/b3CommandLineArgs.h)
- [src/Bullet3Common/b3FileUtils.h](src/Bullet3Common/b3FileUtils.h)
- [test/GwenOpenGLTest/premake4.lua](test/GwenOpenGLTest/premake4.lua)

</details>



Bullet Physics provides a comprehensive suite of utilities for importing 3D mesh assets and converting them into both visual representations and collision shapes. The system supports common formats including Wavefront OBJ, STL, and Collada (DAE).

## Mesh Loading Pipeline

The loading process typically involves reading raw file data into intermediate structures (like `GLInstanceGraphicsShape`) which are then used to create physics shapes or graphics instances.

### Wavefront OBJ Loading
Bullet utilizes a modified version of `tiny_obj_loader` to parse OBJ files. The primary entry point for high-level mesh loading is `b3ImportMeshUtility`.

*   **tiny_obj_loader**: Handles the low-level parsing of vertices, normals, and texture coordinates from OBJ files [examples/ThirdPartyLibs/Wavefront/tiny_obj_loader.cpp:34-210]().
*   **b3ImportMeshUtility**: A utility class that coordinates loading the OBJ and its associated textures using `stb_image` [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:49-189]().
*   **Wavefront2GLInstanceGraphicsShape**: Converts the parsed `tinyobj` attributes into `GLInstanceGraphicsShape`, which is the standard format for the Bullet example browser's renderer [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp:12-198]().

### STL and Collada Support
*   **STL Loading**: The `LoadMeshFromSTL` function reads binary STL files, performs sanity checks on the triangle count, and generates a `GLInstanceGraphicsShape` [examples/Importers/ImportSTLDemo/LoadMeshFromSTL.h:17-105]().
*   **Collada Loading**: `LoadMeshFromCollada` uses `tinyxml2` to parse the XML structure of DAE files, extracting `library_geometries` and converting them to visual shapes [examples/Importers/ImportColladaDemo/LoadMeshFromCollada.cpp:143-200]().

### Data Flow: Asset to Graphics Shape
The following diagram illustrates how raw mesh files are transformed into internal graphics entities.

**Mesh Data Transformation Flow**
```mermaid
graph TD
    subgraph "File Space"
        OBJ[".obj File"]
        STL[".stl File"]
        DAE[".dae File"]
    end

    subgraph "Parsing Logic"
        TINY["tiny_obj_loader"]
        STL_L["LoadMeshFromSTL"]
        COLLADA["LoadMeshFromCollada"]
    end

    subgraph "Internal Representation"
        GIGS["GLInstanceGraphicsShape"]
        IV["GLInstanceVertex Array"]
        IA["Index Array"]
    end

    OBJ --> TINY
    TINY -->|"btgCreateGraphicsShapeFromWavefrontObj"| GIGS
    STL --> STL_L
    STL_L --> GIGS
    DAE --> COLLADA
    COLLADA --> GIGS
    
    GIGS --> IV
    GIGS --> IA
```
Sources: [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:49-197](), [examples/Importers/ImportSTLDemo/LoadMeshFromSTL.h:17-105](), [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp:12-198]()

## Convex Decomposition (VHACD and HACD)

For collision detection, complex concave meshes often need to be decomposed into a collection of convex hulls. Bullet includes several libraries for this:

1.  **VHACD (Volumetric Hierarchical Approximate Convex Decomposition)**: The preferred method for generating high-quality convex hulls for complex geometry.
2.  **HACD**: A legacy implementation of Hierarchical Approximate Convex Decomposition [Extras/HACD/hacdHACD.cpp:1-50]().
3.  **ConvexBuilder**: A utility class used to manage the decomposition process and simplify meshes into hulls [Extras/ConvexDecomposition/ConvexBuilder.h:1-30]().

## Asset Management and Texture Caching

Bullet implements a caching mechanism to prevent redundant loading of textures and mesh data, particularly useful when loading many identical robot parts (e.g., in URDF files).

*   **CachedTextureManager**: Manages a global hash map `gCachedTextureResults` that stores pixel data, width, and height indexed by the texture's file path [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:29-47]().
*   **b3ResourcePath**: Used to resolve relative asset paths into absolute system paths across different platforms [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:60-64]().

**Entity Mapping: Asset Utilities**
```mermaid
graph LR
    subgraph "Asset Management Entities"
        BIMU["b3ImportMeshUtility"]
        CTM["CachedTextureManager"]
        CTR["CachedTextureResult"]
        FIO["CommonFileIOInterface"]
    end

    BIMU -->|"uses"| CTM
    CTM -->|"manages"| CTR
    BIMU -->|"abstracts IO"| FIO
    
    subgraph "Code Implementation"
        BIMU_C["b3ImportMeshUtility.cpp"]
        CTR_S["struct CachedTextureResult"]
        FIO_I["CommonFileIOInterface.h"]
    end

    BIMU --- BIMU_C
    CTR --- CTR_S
    FIO --- FIO_I
```
Sources: [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:14-47](), [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:49-58]()

## Asset Library (`data/`)

The repository includes a `data/` directory containing various assets used for testing and examples.
*   **Meshes**: Numerous `.obj` and `.stl` files for robots (Kuka, Minitaur, R2D2) and environments.
*   **Serialized Worlds**: Binary `.bullet` files containing pre-saved physics states [data/multibody.bullet:1-15]().
*   **Conversion Tools**: Tools like `obj2sdf` can split multi-part OBJ files into separate meshes and generate an SDF file for easy loading into `pybullet` [Extras/obj2sdf/obj2sdf.cpp:1-5]() [Extras/obj2sdf/obj2sdf.cpp:98-109]().

## Implementation Details

### Texture Loading
Texture loading is integrated into the mesh import utility. It attempts to find textures by searching multiple path prefixes (e.g., `./data/`, `../data/`) relative to the mesh file [examples/Importers/ImportMeshUtility/b3ImportMeshUtility.cpp:101-110]().

### Vertex and Index Management
The `GLInstanceGraphicsShape` structure acts as the bridge between importers and the renderer:
| Member | Type | Description |
| :--- | :--- | :--- |
| `m_vertices` | `b3AlignedObjectArray<GLInstanceVertex>*` | Interleaved vertex data (pos, normal, uv) |
| `m_indices` | `b3AlignedObjectArray<int>*` | Triangle indices |
| `m_scaling` | `float[4]` | Local scaling applied to the mesh |

Sources: [examples/Importers/ImportSTLDemo/LoadMeshFromSTL.h:52-64](), [examples/Importers/ImportObjDemo/Wavefront2GLInstanceGraphicsShape.cpp:191-198]()

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/floor.mtl](data/floor.mtl)
- [data/floor.obj](data/floor.obj)
- [data/floor_diffuse.jpg](data/floor_diffuse.jpg)
- [data/floor_diffuse.tga](data/floor_diffuse.tga)
- [data/floor_nm_tangent.tga](data/floor_nm_tangent.tga)
- [examples/CommonInterfaces/CommonGUIHelperInterface.h](examples/CommonInterfaces/CommonGUIHelperInterface.h)
- [examples/CommonInterfaces/CommonGraphicsAppInterface.h](examples/CommonInterfaces/CommonGraphicsAppInterface.h)
- [examples/CommonInterfaces/CommonRenderInterface.h](examples/CommonInterfaces/CommonRenderInterface.h)
- [examples/CommonInterfaces/CommonRigidBodyBase.h](examples/CommonInterfaces/CommonRigidBodyBase.h)
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp](examples/ExampleBrowser/OpenGLExampleBrowser.cpp)
- [examples/ExampleBrowser/OpenGLGuiHelper.cpp](examples/ExampleBrowser/OpenGLGuiHelper.cpp)
- [examples/ExampleBrowser/OpenGLGuiHelper.h](examples/ExampleBrowser/OpenGLGuiHelper.h)
- [examples/OpenGLWindow/EGLOpenGLWindow.cpp](examples/OpenGLWindow/EGLOpenGLWindow.cpp)
- [examples/OpenGLWindow/EGLOpenGLWindow.h](examples/OpenGLWindow/EGLOpenGLWindow.h)
- [examples/OpenGLWindow/GLInstancingRenderer.cpp](examples/OpenGLWindow/GLInstancingRenderer.cpp)
- [examples/OpenGLWindow/GLInstancingRenderer.h](examples/OpenGLWindow/GLInstancingRenderer.h)
- [examples/OpenGLWindow/OpenGL2Include.h](examples/OpenGLWindow/OpenGL2Include.h)
- [examples/OpenGLWindow/OpenGLInclude.h](examples/OpenGLWindow/OpenGLInclude.h)
- [examples/OpenGLWindow/SimpleOpenGL2App.cpp](examples/OpenGLWindow/SimpleOpenGL2App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL2App.h](examples/OpenGLWindow/SimpleOpenGL2App.h)
- [examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp](examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp)
- [examples/OpenGLWindow/SimpleOpenGL2Renderer.h](examples/OpenGLWindow/SimpleOpenGL2Renderer.h)
- [examples/OpenGLWindow/SimpleOpenGL3App.cpp](examples/OpenGLWindow/SimpleOpenGL3App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL3App.h](examples/OpenGLWindow/SimpleOpenGL3App.h)
- [examples/OpenGLWindow/X11OpenGLWindow.cpp](examples/OpenGLWindow/X11OpenGLWindow.cpp)
- [examples/OpenGLWindow/X11OpenGLWindow.h](examples/OpenGLWindow/X11OpenGLWindow.h)
- [examples/RenderingExamples/TinyRendererSetup.cpp](examples/RenderingExamples/TinyRendererSetup.cpp)
- [examples/SharedMemory/PosixSharedMemory.cpp](examples/SharedMemory/PosixSharedMemory.cpp)
- [examples/SharedMemory/PosixSharedMemory.h](examples/SharedMemory/PosixSharedMemory.h)
- [examples/SimpleOpenGL3/main.cpp](examples/SimpleOpenGL3/main.cpp)
- [examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp](examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp)
- [examples/TinyRenderer/LICENSE.txt](examples/TinyRenderer/LICENSE.txt)
- [examples/TinyRenderer/TinyRenderer.cpp](examples/TinyRenderer/TinyRenderer.cpp)
- [examples/TinyRenderer/TinyRenderer.h](examples/TinyRenderer/TinyRenderer.h)
- [examples/TinyRenderer/geometry.cpp](examples/TinyRenderer/geometry.cpp)
- [examples/TinyRenderer/geometry.h](examples/TinyRenderer/geometry.h)
- [examples/TinyRenderer/main.cpp](examples/TinyRenderer/main.cpp)
- [examples/TinyRenderer/model.cpp](examples/TinyRenderer/model.cpp)
- [examples/TinyRenderer/model.h](examples/TinyRenderer/model.h)
- [examples/TinyRenderer/our_gl.cpp](examples/TinyRenderer/our_gl.cpp)
- [examples/TinyRenderer/our_gl.h](examples/TinyRenderer/our_gl.h)
- [examples/TinyRenderer/tgaimage.cpp](examples/TinyRenderer/tgaimage.cpp)
- [examples/TinyRenderer/tgaimage.h](examples/TinyRenderer/tgaimage.h)
- [test/GwenOpenGLTest/OpenGLSample.cpp](test/GwenOpenGLTest/OpenGLSample.cpp)

</details>



The Visualization System in Bullet Physics provides the infrastructure to render physics simulations visually. It supports both hardware-accelerated rendering via OpenGL and software-based rendering for environments without GPU access. This system allows users to visualize physics behaviors, debug simulations, and create interactive demos or applications.

For information about specific implementations like OpenGL rendering or TinyRenderer, see [OpenGL Rendering](#5.1) and [TinyRenderer](#5.2).

## Architecture Overview

The visualization system follows a modular design with clear separation between interfaces and implementations. This enables switching between different rendering backends while maintaining the same application code.

```mermaid
graph TB
    subgraph "Applications"
        ExampleBrowser["OpenGLExampleBrowser"]
        PyBulletApp["Python (pybullet)"]
    end
    
    subgraph "Rendering Interfaces"
        CommonGUI["GUIHelperInterface"]
        RenderInterface["CommonRenderInterface"]
    end
    
    subgraph "Renderers"
        OpenGL3["GLInstancingRenderer"]
        OpenGL2["SimpleOpenGL2Renderer"]
        TinyRenderer["TinyRenderer"]
    end
    
    ExampleBrowser -->|"uses"| CommonGUI
    PyBulletApp -->|"uses"| CommonGUI
    
    CommonGUI -->|"implemented by"| OpenGLGuiHelper["OpenGLGuiHelper"]
    OpenGLGuiHelper -->|"uses"| RenderInterface
    
    RenderInterface -->|"implemented by"| OpenGL3
    RenderInterface -->|"implemented by"| OpenGL2
    RenderInterface -->|"implemented by"| TinyRenderer
```

Sources:
- [examples/CommonInterfaces/CommonRenderInterface.h:1-150]()
- [examples/CommonInterfaces/CommonGUIHelperInterface.h:23-130]()
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:72-106]()

## Core Interfaces

The visualization system is built around foundational interfaces that abstract the rendering backend from the physics simulation.

### CommonRenderInterface
`CommonRenderInterface` defines the core rendering capabilities required to visualize physics objects. It is an abstract interface that hardware and software renderers must implement.

Key methods include:
- `registerShape`: Creates a shape from vertices and indices [examples/CommonInterfaces/CommonRenderInterface.h:42-42]().
- `registerGraphicsInstance`: Places an instance of a shape in the scene [examples/CommonInterfaces/CommonRenderInterface.h:45-45]().
- `renderScene`: Triggers the actual draw calls [examples/CommonInterfaces/CommonRenderInterface.h:60-60]().

### GUIHelperInterface
`GUIHelperInterface` provides a higher-level abstraction, connecting physics objects with their visual representations. It handles the mapping between `btRigidBody` and graphics instances.

```mermaid
classDiagram
    class GUIHelperInterface {
        <<interface>>
        +createRigidBodyGraphicsObject(body, color)
        +syncPhysicsToGraphics(rbWorld)
        +registerTexture(texels, width, height)
        +getRenderInterface() CommonRenderInterface*
    }

    class OpenGLGuiHelper {
        -m_data: OpenGLGuiHelperInternalData*
        +createRigidBodyGraphicsObject()
        +syncPhysicsToGraphics()
    }

    GUIHelperInterface <|.. OpenGLGuiHelper
```

Sources:
- [examples/CommonInterfaces/CommonGUIHelperInterface.h:23-130]()
- [examples/ExampleBrowser/OpenGLGuiHelper.h:10-111]()

## Renderer Implementations

Bullet provides several backends to cater to different hardware constraints.

### GLInstancingRenderer
The primary OpenGL 3+ renderer. It uses hardware instancing to efficiently draw thousands of similar objects (e.g., debris or particles) [examples/OpenGLWindow/GLInstancingRenderer.cpp:88-93](). It supports advanced features like shadow maps [examples/OpenGLWindow/GLInstancingRenderer.cpp:18-18]() and segmentation masks for machine learning [examples/OpenGLWindow/GLInstancingRenderer.cpp:97-98]().

### TinyRenderer
A software-based rasterizer that requires no GPU or windowing system. It implements a full pipeline including vertex shaders and fragment shaders in C++ [examples/TinyRenderer/TinyRenderer.cpp:73-193](). This is the default backend for pybullet's `getCameraImage` when no GUI is connected.

### SimpleOpenGL2Renderer
A legacy backend for older hardware or systems with limited OpenGL support [examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp:1-50]().

Sources:
- [examples/OpenGLWindow/GLInstancingRenderer.cpp:1-100]()
- [examples/TinyRenderer/TinyRenderer.cpp:1-193]()

## Window Systems

The visualization system abstracts platform-specific windowing (X11, Win32, Cocoa) through the `CommonWindowInterface`. This allows the same `OpenGLExampleBrowser` to run across Linux, Windows, and macOS.

| Backend | Implementation File | Platform |
| :--- | :--- | :--- |
| **X11** | [examples/OpenGLWindow/X11OpenGLWindow.cpp]() | Linux |
| **Win32** | [examples/OpenGLWindow/Win32OpenGLWindow.cpp]() | Windows |
| **Mac** | [examples/OpenGLWindow/MacOpenGLWindow.h]() | macOS |
| **EGL** | [examples/OpenGLWindow/EGLOpenGLWindow.cpp]() | Headless Linux (NVIDIA/Mesa) |

Sources:
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:9-22]()
- [examples/OpenGLWindow/X11OpenGLWindow.cpp:159-217]()

## Rendering Process

The synchronization between the physics world and the visualization happens in a loop managed by the application (e.g., `OpenGLExampleBrowser`).

```mermaid
sequenceDiagram
    participant Sim as btDiscreteDynamicsWorld
    participant Helper as OpenGLGuiHelper
    participant GL as GLInstancingRenderer

    Note over Sim, GL: Initialization
    Helper->>GL: registerShape(vertices, indices)
    Helper->>GL: registerGraphicsInstance(shapeId)

    loop Frame Loop
        Sim->>Sim: stepSimulation()
        Helper->>Sim: syncPhysicsToGraphics()
        loop For each btCollisionObject
            Helper->>GL: writeSingleInstanceTransformToCPU()
        end
        GL->>GL: writeTransforms() [Upload to GPU]
        GL->>GL: renderScene()
    end
```

Sources:
- [examples/ExampleBrowser/OpenGLGuiHelper.cpp:453-524]() (syncPhysicsToGraphics implementation)
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:1159-1355]() (main update loop)

## Debug Visualization

For developers, the `btIDebugDraw` interface allows drawing wireframes, contact points, and AABBs directly from the physics world [examples/ExampleBrowser/OpenGLGuiHelper.cpp:32-43](). The `MyDebugDrawer` class implements this by batching lines and sending them to the `CommonRenderInterface` [examples/ExampleBrowser/OpenGLGuiHelper.cpp:110-128]().

Sources:
- [examples/ExampleBrowser/OpenGLGuiHelper.cpp:32-129]()
- [examples/CommonInterfaces/CommonGUIHelperInterface.h:39-39]()

## Child Pages
- [OpenGL Rendering](#5.1) — Hardware-accelerated rendering and GLSL shaders.
- [TinyRenderer](#5.2) — Software-based rasterization pipeline.
- [Example Browser](#5.3) — The interactive demo framework and GUI.

---

# Page: OpenGL Rendering

# OpenGL Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/stringify.sh](build3/stringify.sh)
- [build3/stringifyShaders.bat](build3/stringifyShaders.bat)
- [data/cube.mtl](data/cube.mtl)
- [data/cube.obj](data/cube.obj)
- [data/multibody.bullet](data/multibody.bullet)
- [data/sphere_small.urdf](data/sphere_small.urdf)
- [data/sphere_transparent.urdf](data/sphere_transparent.urdf)
- [data/teddy_large.urdf](data/teddy_large.urdf)
- [data/teddy_vhacd.urdf](data/teddy_vhacd.urdf)
- [examples/CommonInterfaces/CommonCameraInterface.h](examples/CommonInterfaces/CommonCameraInterface.h)
- [examples/CommonInterfaces/CommonGUIHelperInterface.h](examples/CommonInterfaces/CommonGUIHelperInterface.h)
- [examples/CommonInterfaces/CommonGraphicsAppInterface.h](examples/CommonInterfaces/CommonGraphicsAppInterface.h)
- [examples/CommonInterfaces/CommonRenderInterface.h](examples/CommonInterfaces/CommonRenderInterface.h)
- [examples/CommonInterfaces/CommonRigidBodyBase.h](examples/CommonInterfaces/CommonRigidBodyBase.h)
- [examples/CommonInterfaces/CommonWindowInterface.h](examples/CommonInterfaces/CommonWindowInterface.h)
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp](examples/ExampleBrowser/OpenGLExampleBrowser.cpp)
- [examples/ExampleBrowser/OpenGLGuiHelper.cpp](examples/ExampleBrowser/OpenGLGuiHelper.cpp)
- [examples/ExampleBrowser/OpenGLGuiHelper.h](examples/ExampleBrowser/OpenGLGuiHelper.h)
- [examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h](examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h)
- [examples/OpenGLWindow/CMakeLists.txt](examples/OpenGLWindow/CMakeLists.txt)
- [examples/OpenGLWindow/EGLOpenGLWindow.cpp](examples/OpenGLWindow/EGLOpenGLWindow.cpp)
- [examples/OpenGLWindow/EGLOpenGLWindow.h](examples/OpenGLWindow/EGLOpenGLWindow.h)
- [examples/OpenGLWindow/GLFWOpenGLWindow.cpp](examples/OpenGLWindow/GLFWOpenGLWindow.cpp)
- [examples/OpenGLWindow/GLInstancingRenderer.cpp](examples/OpenGLWindow/GLInstancingRenderer.cpp)
- [examples/OpenGLWindow/GLInstancingRenderer.h](examples/OpenGLWindow/GLInstancingRenderer.h)
- [examples/OpenGLWindow/GLPrimitiveRenderer.cpp](examples/OpenGLWindow/GLPrimitiveRenderer.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.cpp](examples/OpenGLWindow/MacOpenGLWindow.cpp)
- [examples/OpenGLWindow/MacOpenGLWindow.h](examples/OpenGLWindow/MacOpenGLWindow.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.h](examples/OpenGLWindow/MacOpenGLWindowObjC.h)
- [examples/OpenGLWindow/MacOpenGLWindowObjC.m](examples/OpenGLWindow/MacOpenGLWindowObjC.m)
- [examples/OpenGLWindow/OpenGL2Include.h](examples/OpenGLWindow/OpenGL2Include.h)
- [examples/OpenGLWindow/OpenGLInclude.h](examples/OpenGLWindow/OpenGLInclude.h)
- [examples/OpenGLWindow/Shaders/projectiveTextureInstancingPS.glsl](examples/OpenGLWindow/Shaders/projectiveTextureInstancingPS.glsl)
- [examples/OpenGLWindow/Shaders/projectiveTextureInstancingPS.h](examples/OpenGLWindow/Shaders/projectiveTextureInstancingPS.h)
- [examples/OpenGLWindow/Shaders/projectiveTextureInstancingVS.glsl](examples/OpenGLWindow/Shaders/projectiveTextureInstancingVS.glsl)
- [examples/OpenGLWindow/Shaders/projectiveTextureInstancingVS.h](examples/OpenGLWindow/Shaders/projectiveTextureInstancingVS.h)
- [examples/OpenGLWindow/Shaders/useShadowMapInstancingPS.glsl](examples/OpenGLWindow/Shaders/useShadowMapInstancingPS.glsl)
- [examples/OpenGLWindow/Shaders/useShadowMapInstancingPS.h](examples/OpenGLWindow/Shaders/useShadowMapInstancingPS.h)
- [examples/OpenGLWindow/Shaders/useShadowMapInstancingVS.glsl](examples/OpenGLWindow/Shaders/useShadowMapInstancingVS.glsl)
- [examples/OpenGLWindow/Shaders/useShadowMapInstancingVS.h](examples/OpenGLWindow/Shaders/useShadowMapInstancingVS.h)
- [examples/OpenGLWindow/SimpleCamera.cpp](examples/OpenGLWindow/SimpleCamera.cpp)
- [examples/OpenGLWindow/SimpleCamera.h](examples/OpenGLWindow/SimpleCamera.h)
- [examples/OpenGLWindow/SimpleOpenGL2App.cpp](examples/OpenGLWindow/SimpleOpenGL2App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL2App.h](examples/OpenGLWindow/SimpleOpenGL2App.h)
- [examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp](examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp)
- [examples/OpenGLWindow/SimpleOpenGL2Renderer.h](examples/OpenGLWindow/SimpleOpenGL2Renderer.h)
- [examples/OpenGLWindow/SimpleOpenGL3App.cpp](examples/OpenGLWindow/SimpleOpenGL3App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL3App.h](examples/OpenGLWindow/SimpleOpenGL3App.h)
- [examples/OpenGLWindow/Win32OpenGLWindow.cpp](examples/OpenGLWindow/Win32OpenGLWindow.cpp)
- [examples/OpenGLWindow/Win32OpenGLWindow.h](examples/OpenGLWindow/Win32OpenGLWindow.h)
- [examples/OpenGLWindow/Win32Window.cpp](examples/OpenGLWindow/Win32Window.cpp)
- [examples/OpenGLWindow/X11OpenGLWindow.cpp](examples/OpenGLWindow/X11OpenGLWindow.cpp)
- [examples/OpenGLWindow/X11OpenGLWindow.h](examples/OpenGLWindow/X11OpenGLWindow.h)
- [examples/OpenGLWindow/fontstash.cpp](examples/OpenGLWindow/fontstash.cpp)
- [examples/OpenGLWindow/opengl_fontstashcallbacks.cpp](examples/OpenGLWindow/opengl_fontstashcallbacks.cpp)
- [examples/OpenGLWindow/premake4.lua](examples/OpenGLWindow/premake4.lua)
- [examples/SharedMemory/PosixSharedMemory.cpp](examples/SharedMemory/PosixSharedMemory.cpp)
- [examples/SharedMemory/PosixSharedMemory.h](examples/SharedMemory/PosixSharedMemory.h)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererPlugin.cpp](examples/SharedMemory/plugins/eglPlugin/eglRendererPlugin.cpp)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererPlugin.h](examples/SharedMemory/plugins/eglPlugin/eglRendererPlugin.h)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp](examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.h](examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.h)
- [examples/SharedMemory/plugins/eglPlugin/premake4.lua](examples/SharedMemory/plugins/eglPlugin/premake4.lua)
- [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp](examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp)
- [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.h](examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.h)
- [examples/SimpleOpenGL3/main.cpp](examples/SimpleOpenGL3/main.cpp)
- [examples/ThirdPartyLibs/BussIK/CMakeLists.txt](examples/ThirdPartyLibs/BussIK/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/CMakeLists.txt](examples/ThirdPartyLibs/Gwen/CMakeLists.txt)
- [examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp](examples/ThirdPartyLibs/Gwen/Controls/CrossSplitter.cpp)
- [examples/ThirdPartyLibs/Gwen/Gwen.h](examples/ThirdPartyLibs/Gwen/Gwen.h)
- [examples/ThirdPartyLibs/Gwen/Macros.h](examples/ThirdPartyLibs/Gwen/Macros.h)
- [examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp](examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp)
- [examples/ThirdPartyLibs/stb_image/stb_image_write.h](examples/ThirdPartyLibs/stb_image/stb_image_write.h)
- [examples/pybullet/examples/eglRenderTest.py](examples/pybullet/examples/eglRenderTest.py)
- [examples/pybullet/examples/jointFrictionDamping.py](examples/pybullet/examples/jointFrictionDamping.py)
- [examples/pybullet/examples/projective_texture.py](examples/pybullet/examples/projective_texture.py)
- [examples/pybullet/examples/testrender.py](examples/pybullet/examples/testrender.py)
- [examples/pybullet/examples/testrender_egl.py](examples/pybullet/examples/testrender_egl.py)
- [examples/pybullet/examples/testrender_np.py](examples/pybullet/examples/testrender_np.py)
- [examples/pybullet/examples/transparent.py](examples/pybullet/examples/transparent.py)
- [src/Bullet3Common/b3CommandLineArgs.h](src/Bullet3Common/b3CommandLineArgs.h)
- [src/Bullet3Common/b3FileUtils.h](src/Bullet3Common/b3FileUtils.h)
- [test/GwenOpenGLTest/OpenGLSample.cpp](test/GwenOpenGLTest/OpenGLSample.cpp)
- [test/GwenOpenGLTest/premake4.lua](test/GwenOpenGLTest/premake4.lua)

</details>



This page provides an overview of the OpenGL-based rendering system in the Bullet Physics Engine. It explains how Bullet visualizes physics objects, the rendering architecture, and the various hardware-accelerated rendering options available. For software-based rendering without GPU access, see [TinyRenderer](5.2).

## 1. Overview

The Bullet Physics Engine includes a comprehensive OpenGL rendering system designed for high-performance visualization. The primary component is the `GLInstancingRenderer`, which utilizes OpenGL 3.3+ features to minimize draw calls by batching identical geometries.

Key capabilities include:
- **Hardware-accelerated instancing**: Efficiently rendering thousands of objects with unique transforms and colors [examples/OpenGLWindow/GLInstancingRenderer.cpp:88-93]().
- **Multi-backend windowing**: Support for Win32, X11, Cocoa (macOS), and GLFW [examples/OpenGLWindow/SimpleOpenGL3App.cpp:11-26]().
- **Headless rendering**: Integration with EGL for GPU-accelerated rendering without an X11/Win32 display server [examples/OpenGLWindow/EGLOpenGLWindow.cpp:15-30]().
- **Advanced Visuals**: Support for shadow mapping, segmentation masks, and projective textures [examples/OpenGLWindow/GLInstancingRenderer.cpp:90-98]().

Sources: [examples/OpenGLWindow/GLInstancingRenderer.h:23-43](), [examples/CommonInterfaces/CommonRenderInterface.h:45-111]().

## 2. Rendering Architecture

The rendering system is abstracted through several interfaces to decouple physics logic from specific graphics APIs.

```mermaid
graph TB
    subgraph "Abstraction Layer"
        CommonRenderInterface["CommonRenderInterface<br/>(examples/CommonInterfaces/CommonRenderInterface.h)"]
        GUIHelperInterface["GUIHelperInterface<br/>(examples/CommonInterfaces/CommonGUIHelperInterface.h)"]
    end
    
    subgraph "Implementations"
        GLInstancing["GLInstancingRenderer<br/>(examples/OpenGLWindow/GLInstancingRenderer.cpp)"]
        SimpleOpenGL2["SimpleOpenGL2Renderer<br/>(examples/OpenGLWindow/SimpleOpenGL2Renderer.cpp)"]
    end
    
    subgraph "Bridges"
        OpenGLGuiHelper["OpenGLGuiHelper<br/>(examples/ExampleBrowser/OpenGLGuiHelper.cpp)"]
    end
    
    subgraph "Platform Backends"
        X11["X11OpenGLWindow"]
        Win32["Win32OpenGLWindow"]
        Mac["MacOpenGLWindow"]
        EGL["EGLOpenGLWindow"]
        GLFW["GLFWOpenGLWindow"]
    end
    
    GUIHelperInterface -->|"implemented by"| OpenGLGuiHelper
    OpenGLGuiHelper -->|"calls"| CommonRenderInterface
    CommonRenderInterface -->|"implemented by"| GLInstancing
    CommonRenderInterface -->|"implemented by"| SimpleOpenGL2
    
    GLInstancing -->|"uses"| X11
    GLInstancing -->|"uses"| Win32
    GLInstancing -->|"uses"| Mac
    GLInstancing -->|"uses"| EGL
    GLInstancing -->|"uses"| GLFW
```

### Key Components
- **CommonRenderInterface**: The base class for all renderers, providing methods like `registerGraphicsInstance` and `renderScene` [examples/CommonInterfaces/CommonRenderInterface.h:45-111]().
- **OpenGLGuiHelper**: The primary bridge between `btDiscreteDynamicsWorld` and the renderer. It handles the conversion of `btCollisionShape` into vertex/index buffers [examples/ExampleBrowser/OpenGLGuiHelper.h:10-111]().
- **GLInstancingRenderer**: Manages GPU buffers (VBOs/VAOs) and executes instanced draw calls using `glDrawElementsInstanced` [examples/OpenGLWindow/GLInstancingRenderer.cpp:62-68]().

Sources: [examples/CommonInterfaces/CommonGUIHelperInterface.h:23-130](), [examples/ExampleBrowser/OpenGLGuiHelper.cpp:232-245](), [examples/OpenGLWindow/GLInstancingRenderer.cpp:147-179]().

## 3. Shape Registration and Caching

To optimize performance, `OpenGLGuiHelper` caches collision shapes to avoid redundant mesh generation.

```mermaid
flowchart LR
    subgraph "Physics to Graphics Flow"
        A["btCollisionObject"] --> B["OpenGLGuiHelper::createCollisionObjectGraphicsObject"]
        B --> C{"Shape in Cache?"}
        C -- "No" --> D["CollisionShape2TriangleMesh"]
        D --> E["Renderer::registerShape"]
        E --> F["Update Cache (m_hashShapes)"]
        C -- "Yes" --> G["Get ShapeIndex"]
        F --> H["Renderer::registerGraphicsInstance"]
        G --> H
    end
```

The system uses a `MyHashShape` structure to identify unique shapes based on type and dimensions (e.g., sphere radius, box half-extents) [examples/ExampleBrowser/OpenGLGuiHelper.cpp:141-197](). When a new shape is encountered, it is converted to a triangle mesh via `CollisionShape2TriangleMesh` and uploaded to the GPU as a base shape [examples/ExampleBrowser/OpenGLGuiHelper.cpp:8]().

Sources: [examples/ExampleBrowser/OpenGLGuiHelper.cpp:199-209](), [examples/ExampleBrowser/OpenGLGuiHelper.cpp:262-303]().

## 4. GLSL Shader System

The `GLInstancingRenderer` manages several GLSL shader programs to support different visual effects. Shaders are often embedded as header files (stringified) for easy deployment [examples/OpenGLWindow/GLInstancingRenderer.cpp:86-104]().

| Shader Program | Purpose | File References |
| :--- | :--- | :--- |
| **Instancing** | Standard shaded rendering of objects. | `instancingVS.h`, `instancingPS.h` |
| **Shadow Map** | Two-pass rendering for depth and shadow application. | `createShadowMapInstancingVS.h`, `useShadowMapInstancingPS.h` |
| **Segmentation** | Renders unique object IDs into the color buffer. | `segmentationMaskInstancingVS.h`, `segmentationMaskInstancingPS.h` |
| **Projective** | Projects a texture onto the scene (e.g., camera projection). | `projectiveTextureInstancingVS.h`, `projectiveTextureInstancingPS.h` |
| **Lines/Points** | Visualizing debug wires and contact points. | `linesVS.h`, `pointsPS.h` |

Sources: [examples/OpenGLWindow/GLInstancingRenderer.cpp:86-104](), [examples/OpenGLWindow/GLInstancingRenderer.cpp:292-320]().

## 5. Rendering Modes and Data Flow

The `renderScene` call triggers different internal passes based on flags like `useShadowMap` [examples/OpenGLWindow/GLInstancingRenderer.cpp:18]().

1. **Shadow Pass**: If enabled, the scene is rendered from the light's perspective into a `GLRenderToTexture` depth buffer [examples/OpenGLWindow/GLInstancingRenderer.cpp:238-240]().
2. **Main Pass**: The scene is rendered from the camera's perspective. Object transforms are uploaded in a single batch via `writeTransforms()` [examples/OpenGLWindow/GLInstancingRenderer.cpp:714-847]().
3. **Segmentation Mask**: When requested (e.g., via PyBullet `getCameraImage`), the renderer uses the `segmentationMaskInstancingShader` to output integer IDs [examples/OpenGLWindow/GLInstancingRenderer.cpp:97-98]().

Sources: [examples/OpenGLWindow/GLInstancingRenderer.cpp:379-407](), [examples/ExampleBrowser/OpenGLGuiHelper.cpp:59-64]().

## 6. Platform Windowing and Headless Support

Bullet supports various backends to create the OpenGL context:

- **Desktop (Win32/X11/macOS)**: Uses native windowing APIs to create a visible window and GL context [examples/OpenGLWindow/X11OpenGLWindow.cpp:4-14](), [examples/OpenGLWindow/Win32OpenGLWindow.cpp:19]().
- **Headless (EGL)**: Uses the `EGLOpenGLWindow` to initialize a context on the GPU without requiring an X11 server. This is critical for cloud-based ML training [examples/OpenGLWindow/EGLOpenGLWindow.cpp:15-30]().
- **EGL Plugin**: The `eglRendererVisualShapeConverter` allows PyBullet to switch to EGL rendering at runtime [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp:44-54]().

Sources: [examples/OpenGLWindow/SimpleOpenGL3App.cpp:11-26](), [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp:218-226]().

## 7. Debug Visualization

The `MyDebugDrawer` class implements `btIDebugDraw` to render physics-specific metadata directly through the OpenGL renderer [examples/ExampleBrowser/OpenGLGuiHelper.cpp:31-43]().

- **Line Batching**: Lines are collected into a buffer and flushed in batches of `BT_LINE_BATCH_SIZE` to improve performance [examples/ExampleBrowser/OpenGLGuiHelper.cpp:15-129]().
- **Flags**: Controlled via `gDebugDrawFlags`, allowing toggling of AABBs, constraints, contact points, and wireframes [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:198-232]().

Sources: [examples/ExampleBrowser/OpenGLGuiHelper.cpp:64-83](), [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:177-250]().

---

# Page: TinyRenderer

# TinyRenderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/floor.mtl](data/floor.mtl)
- [data/floor.obj](data/floor.obj)
- [data/floor_diffuse.jpg](data/floor_diffuse.jpg)
- [data/floor_diffuse.tga](data/floor_diffuse.tga)
- [data/floor_nm_tangent.tga](data/floor_nm_tangent.tga)
- [examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h](examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h)
- [examples/RenderingExamples/TinyRendererSetup.cpp](examples/RenderingExamples/TinyRendererSetup.cpp)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp](examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.cpp)
- [examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.h](examples/SharedMemory/plugins/eglPlugin/eglRendererVisualShapeConverter.h)
- [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp](examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp)
- [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.h](examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.h)
- [examples/TinyRenderer/LICENSE.txt](examples/TinyRenderer/LICENSE.txt)
- [examples/TinyRenderer/TinyRenderer.cpp](examples/TinyRenderer/TinyRenderer.cpp)
- [examples/TinyRenderer/TinyRenderer.h](examples/TinyRenderer/TinyRenderer.h)
- [examples/TinyRenderer/geometry.cpp](examples/TinyRenderer/geometry.cpp)
- [examples/TinyRenderer/geometry.h](examples/TinyRenderer/geometry.h)
- [examples/TinyRenderer/main.cpp](examples/TinyRenderer/main.cpp)
- [examples/TinyRenderer/model.cpp](examples/TinyRenderer/model.cpp)
- [examples/TinyRenderer/model.h](examples/TinyRenderer/model.h)
- [examples/TinyRenderer/our_gl.cpp](examples/TinyRenderer/our_gl.cpp)
- [examples/TinyRenderer/our_gl.h](examples/TinyRenderer/our_gl.h)
- [examples/TinyRenderer/tgaimage.cpp](examples/TinyRenderer/tgaimage.cpp)
- [examples/TinyRenderer/tgaimage.h](examples/TinyRenderer/tgaimage.h)
- [examples/pybullet/examples/jointFrictionDamping.py](examples/pybullet/examples/jointFrictionDamping.py)
- [examples/pybullet/examples/testrender.py](examples/pybullet/examples/testrender.py)
- [examples/pybullet/examples/testrender_np.py](examples/pybullet/examples/testrender_np.py)

</details>



## Purpose and Scope

TinyRenderer is a software-based rendering system within the Bullet Physics engine that provides the capability to render 3D physics simulations without requiring GPU hardware acceleration. This makes it particularly valuable for environments where OpenGL or other hardware-accelerated rendering is unavailable, such as headless servers, CI/CD pipelines, or platforms with limited graphics capabilities.

TinyRenderer implements a complete software rasterization pipeline, including model loading, vertex and fragment shaders (implemented in C++), shadow mapping, and segmentation mask generation.

## Architecture Overview

TinyRenderer implements a complete software rendering pipeline, from model loading to pixel rendering. It serves as an alternative to the hardware-accelerated renderers in Bullet's visualization system and is frequently used via the `tinyRendererPlugin` in `pybullet`.

```mermaid
flowchart TB
    subgraph "Bullet Visualization System"
        CommonGUI["CommonGUIHelperInterface"]
        RenderInterface["UrdfRenderingInterface"]
        
        subgraph "Hardware Renderers"
            OpenGL3["OpenGL3 Renderer<br/>(GLInstancingRenderer)"]
            EGL["EGL Renderer<br/>(eglRendererPlugin)"]
        end
        
        subgraph "Software Renderer"
            TinyRender["TinyRenderer<br/>(tinyRendererPlugin)"]
        end
        
        CommonGUI --> RenderInterface
        RenderInterface -.-> OpenGL3
        RenderInterface -.-> EGL
        RenderInterface -.-> TinyRender
    end
    
    subgraph "Applications"
        PyBullet["pybullet.getCameraImage()"]
        ExampleBrowser["TinyRendererSetup"]
        CustomApps["examples/TinyRenderer/main.cpp"]
    end
    
    PyBullet --> TinyRender
    ExampleBrowser --> TinyRender
    CustomApps --> TinyRender
```

Sources: [examples/TinyRenderer/TinyRenderer.h:59-64](), [examples/RenderingExamples/TinyRendererSetup.cpp:85-188](), [examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h:14-113]()

## Core Components

TinyRenderer is organized around several key classes that handle different aspects of the rendering process. It utilizes a custom geometry library for matrix and vector operations.

### TinyRenderer and Data Structures

| Class | Description |
| :--- | :--- |
| `TinyRenderer` | The main engine class providing static methods `renderObject` and `renderObjectDepth`. [examples/TinyRenderer/TinyRenderer.h:59-64]() |
| `TinyRenderObjectData` | Container for an object's visual state, including its `Model`, transformation matrices, and pointers to output buffers (RGB, Depth, Shadow, Segmentation). [examples/TinyRenderer/TinyRenderer.h:13-57]() |
| `IShader` | Interface for software shaders. Defines `vertex()` and `fragment()` functions. [examples/TinyRenderer/our_gl.h:12-19]() |
| `Model` | Handles loading of Wavefront .OBJ files and associated TGA textures. [examples/TinyRenderer/model.h:10-76]() |
| `TGAImage` | A simple image class for handling pixel data and outputting TGA files. [examples/TinyRenderer/tgaimage.h:19-64]() |

### Shader System

TinyRenderer uses a programmable shader interface (`IShader`) implemented in C++.

*   **`Shader`**: The standard shader used for scene rendering. It calculates lighting using ambient, diffuse, and specular coefficients. It also performs shadow mapping by sampling a `m_shadowBuffer`. [examples/TinyRenderer/TinyRenderer.cpp:73-193]()
*   **`DepthShader`**: A simplified shader used for the first pass of shadow mapping. It only outputs depth information to the shadow buffer. [examples/TinyRenderer/TinyRenderer.cpp:22-71]()

```mermaid
classDiagram
    class IShader {
        <<interface>>
        +vertex(int iface, int nthvert) Vec4f
        +fragment(Vec3f bar, TGAColor& color) bool
    }
    class Shader {
        +m_model: Model*
        +m_shadowBuffer: b3AlignedObjectArray~float~*
        +vertex() Vec4f
        +fragment() bool
    }
    class DepthShader {
        +m_model: Model*
        +vertex() Vec4f
        +fragment() bool
    }
    IShader <|-- Shader
    IShader <|-- DepthShader
    TinyRenderer ..> IShader : executes
```

Sources: [examples/TinyRenderer/TinyRenderer.cpp:22-193](), [examples/TinyRenderer/our_gl.h:12-19]()

## Rendering Pipeline

The rasterization pipeline is implemented in `our_gl.cpp`. It mimics the standard graphics pipeline:

1.  **Vertex Transformation**: The `vertex()` shader transforms local coordinates to clip space using `m_projectionMatrix * m_viewMatrix * m_modelMatrix`. [examples/TinyRenderer/TinyRenderer.cpp:132-149]()
2.  **Clipping**: Triangles are clipped against the near plane. [examples/TinyRenderer/TinyRenderer.cpp:482-522]()
3.  **Rasterization**: The `triangle()` function iterates through the bounding box of the triangle in screen space. [examples/TinyRenderer/our_gl.cpp:168-220]()
4.  **Barycentric Interpolation**: For each pixel, `barycentric()` coordinates are calculated to interpolate vertex attributes (UVs, Normals). [examples/TinyRenderer/our_gl.cpp:64-83]()
5.  **Depth Testing**: Fragments are discarded if they fail the Z-buffer test. [examples/TinyRenderer/our_gl.cpp:198-201]()
6.  **Fragment Shading**: The `fragment()` shader calculates final pixel color and handles shadow buffer lookups. [examples/TinyRenderer/TinyRenderer.cpp:151-192]()

Sources: [examples/TinyRenderer/our_gl.cpp:11-220](), [examples/TinyRenderer/TinyRenderer.cpp:524-656]()

## Integration with pybullet

In `pybullet`, TinyRenderer is integrated via the `TinyRendererVisualShapeConverter`. This class implements the `UrdfRenderingInterface`, allowing the physics server to synchronize visual shapes with the software renderer.

When a user calls `pybullet.getCameraImage(..., renderer=pybullet.ER_TINY_RENDERER)`, the following flow occurs:

1.  The `TinyRendererVisualShapeConverter` maintains a map of `TinyRendererObjectArray` for all visual bodies. [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp:62-64]()
2.  `syncTransform()` updates the `m_worldTransform` for each body based on physics simulation results. [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp:896-913]()
3.  `render()` executes the two-pass pipeline (Depth pass for shadows, then Color pass). [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp:915-1014]()
4.  `copyCameraImageData()` copies the final `TGAImage` buffer and depth buffer into the return arrays for Python. [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp:1034-1090]()

```mermaid
sequenceDiagram
    participant PB as pybullet (Python)
    participant Plugin as TinyRendererVisualShapeConverter
    participant TR as TinyRenderer (C++)
    
    PB->>Plugin: getCameraImage()
    Plugin->>TR: renderObjectDepth() (Pass 1: Shadows)
    TR-->>Plugin: update m_shadowBuffer
    Plugin->>TR: renderObject() (Pass 2: Color)
    TR-->>Plugin: update m_rgbColorBuffer
    Plugin->>PB: Return pixels (RGBA, Depth, Segmentation)
```

Sources: [examples/SharedMemory/plugins/tinyRendererPlugin/TinyRendererVisualShapeConverter.cpp:915-1090](), [examples/Importers/ImportURDFDemo/UrdfRenderingInterface.h:14-113]()

## Advanced Features

### Shadow Mapping
TinyRenderer supports dynamic shadows. The `Shader` class performs a shadow test by transforming the fragment position into light-space and comparing its depth against the `m_shadowBuffer`. A "magic coefficient" (0.05) is used to avoid z-fighting.
[examples/TinyRenderer/TinyRenderer.cpp:161-165]()

### Segmentation Masks
When rendering, TinyRenderer can write the `objectUniqueId` and `linkIndex` into a `segmentationMaskBuffer`. This allows users to identify exactly which object/link produced a specific pixel in the output image.
[examples/TinyRenderer/our_gl.cpp:153-156](), [examples/TinyRenderer/TinyRenderer.h:40-42]()

### Model Loading and Textures
The `Model` class supports Wavefront .OBJ files. It automatically looks for textures with specific suffixes:
*   `_diffuse.tga`: Diffuse color map.
*   `_nm_tangent.tga`: Normal map (tangent space).
*   `_spec.tga`: Specular map.

Sources: [examples/TinyRenderer/model.cpp:58-60](), [examples/TinyRenderer/model.cpp:149-159]()

## Usage Example (C++)

A standalone usage of TinyRenderer without the Bullet physics world is demonstrated in `examples/TinyRenderer/main.cpp`.

```cpp
// Initialize buffers
TGAImage rgbColorBuffer(640, 480, TGAImage::RGB);
b3AlignedObjectArray<float> depthBuffer;
depthBuffer.resize(640 * 480);

// Setup data container
TinyRenderObjectData renderData(rgbColorBuffer, depthBuffer);
b3BulletDefaultFileIO fileIO;
renderData.loadModel("floor.obj", &fileIO);

// Set matrices
renderData.m_viewMatrix = TinyRender::lookat(eye, center, up);
renderData.m_projectionMatrix = TinyRender::projection(-1.f/(eye-center).norm());

// Execute render
TinyRenderer::renderObject(renderData);
```

Sources: [examples/TinyRenderer/main.cpp:82-186]()

---

# Page: Example Browser

# Example Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/findOpenGLGlewGlut.lua](build3/findOpenGLGlewGlut.lua)
- [build3/premake4.lua](build3/premake4.lua)
- [data/jenga/jenga.mtl](data/jenga/jenga.mtl)
- [data/jenga/jenga.obj](data/jenga/jenga.obj)
- [data/jenga/jenga.png](data/jenga/jenga.png)
- [data/jenga/jenga.urdf](data/jenga/jenga.urdf)
- [data/l_finger_collision.stl](data/l_finger_collision.stl)
- [data/pr2_gripper.urdf](data/pr2_gripper.urdf)
- [data/slope.bullet](data/slope.bullet)
- [examples/BasicDemo/BasicExample.cpp](examples/BasicDemo/BasicExample.cpp)
- [examples/BasicDemo/main.cpp](examples/BasicDemo/main.cpp)
- [examples/BasicDemo/premake4.lua](examples/BasicDemo/premake4.lua)
- [examples/CommonInterfaces/CommonExampleInterface.h](examples/CommonInterfaces/CommonExampleInterface.h)
- [examples/CommonInterfaces/CommonGraphicsAppInterface.h](examples/CommonInterfaces/CommonGraphicsAppInterface.h)
- [examples/CommonInterfaces/CommonParameterInterface.h](examples/CommonInterfaces/CommonParameterInterface.h)
- [examples/CommonInterfaces/CommonRigidBodyBase.h](examples/CommonInterfaces/CommonRigidBodyBase.h)
- [examples/ExampleBrowser/CMakeLists.txt](examples/ExampleBrowser/CMakeLists.txt)
- [examples/ExampleBrowser/ExampleEntries.cpp](examples/ExampleBrowser/ExampleEntries.cpp)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h)
- [examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp](examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp)
- [examples/ExampleBrowser/GwenGUISupport/gwenInternalData.h](examples/ExampleBrowser/GwenGUISupport/gwenInternalData.h)
- [examples/ExampleBrowser/GwenGUISupport/gwenUserInterface.cpp](examples/ExampleBrowser/GwenGUISupport/gwenUserInterface.cpp)
- [examples/ExampleBrowser/GwenGUISupport/gwenUserInterface.h](examples/ExampleBrowser/GwenGUISupport/gwenUserInterface.h)
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp](examples/ExampleBrowser/OpenGLExampleBrowser.cpp)
- [examples/ExampleBrowser/OpenGLExampleBrowser.h](examples/ExampleBrowser/OpenGLExampleBrowser.h)
- [examples/ExampleBrowser/main.cpp](examples/ExampleBrowser/main.cpp)
- [examples/ExampleBrowser/premake4.lua](examples/ExampleBrowser/premake4.lua)
- [examples/ExtendedTutorials/RigidBodyFromObj.cpp](examples/ExtendedTutorials/RigidBodyFromObj.cpp)
- [examples/ExtendedTutorials/premake4.lua](examples/ExtendedTutorials/premake4.lua)
- [examples/Importers/ImportURDFDemo/urdfStringSplit.cpp](examples/Importers/ImportURDFDemo/urdfStringSplit.cpp)
- [examples/Importers/ImportURDFDemo/urdfStringSplit.h](examples/Importers/ImportURDFDemo/urdfStringSplit.h)
- [examples/InverseDynamics/premake4.lua](examples/InverseDynamics/premake4.lua)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp](examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp)
- [examples/OpenGLWindow/EGLOpenGLWindow.cpp](examples/OpenGLWindow/EGLOpenGLWindow.cpp)
- [examples/OpenGLWindow/EGLOpenGLWindow.h](examples/OpenGLWindow/EGLOpenGLWindow.h)
- [examples/OpenGLWindow/OpenGL2Include.h](examples/OpenGLWindow/OpenGL2Include.h)
- [examples/OpenGLWindow/OpenGLInclude.h](examples/OpenGLWindow/OpenGLInclude.h)
- [examples/OpenGLWindow/SimpleOpenGL2App.cpp](examples/OpenGLWindow/SimpleOpenGL2App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL2App.h](examples/OpenGLWindow/SimpleOpenGL2App.h)
- [examples/OpenGLWindow/SimpleOpenGL3App.cpp](examples/OpenGLWindow/SimpleOpenGL3App.cpp)
- [examples/OpenGLWindow/SimpleOpenGL3App.h](examples/OpenGLWindow/SimpleOpenGL3App.h)
- [examples/OpenGLWindow/X11OpenGLWindow.cpp](examples/OpenGLWindow/X11OpenGLWindow.cpp)
- [examples/OpenGLWindow/X11OpenGLWindow.h](examples/OpenGLWindow/X11OpenGLWindow.h)
- [examples/SharedMemory/CMakeLists.txt](examples/SharedMemory/CMakeLists.txt)
- [examples/SharedMemory/PosixSharedMemory.cpp](examples/SharedMemory/PosixSharedMemory.cpp)
- [examples/SharedMemory/PosixSharedMemory.h](examples/SharedMemory/PosixSharedMemory.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h](examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp)
- [examples/SharedMemory/premake4.lua](examples/SharedMemory/premake4.lua)
- [examples/SharedMemory/tcp/premake4.lua](examples/SharedMemory/tcp/premake4.lua)
- [examples/SharedMemory/udp/premake4.lua](examples/SharedMemory/udp/premake4.lua)
- [examples/SimpleOpenGL3/main.cpp](examples/SimpleOpenGL3/main.cpp)
- [examples/StandaloneMain/hellovr_opengl_main.cpp](examples/StandaloneMain/hellovr_opengl_main.cpp)
- [examples/StandaloneMain/main_console_single_example.cpp](examples/StandaloneMain/main_console_single_example.cpp)
- [examples/StandaloneMain/main_opengl_single_example.cpp](examples/StandaloneMain/main_opengl_single_example.cpp)
- [examples/StandaloneMain/main_sw_tinyrenderer_single_example.cpp](examples/StandaloneMain/main_sw_tinyrenderer_single_example.cpp)
- [examples/StandaloneMain/main_tinyrenderer_single_example.cpp](examples/StandaloneMain/main_tinyrenderer_single_example.cpp)
- [examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp](examples/ThirdPartyLibs/Gwen/Renderers/OpenGL_DebugFont.cpp)
- [examples/TinyAudio/RtAudio.cpp](examples/TinyAudio/RtAudio.cpp)
- [examples/TinyAudio/RtAudio.h](examples/TinyAudio/RtAudio.h)
- [examples/TinyAudio/TinyAudioExample.h](examples/TinyAudio/TinyAudioExample.h)
- [examples/pybullet/examples/video_sync_mp4.py](examples/pybullet/examples/video_sync_mp4.py)
- [examples/pybullet/premake4.lua](examples/pybullet/premake4.lua)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h)
- [src/LinearMath/btConvexHullComputer.cpp](src/LinearMath/btConvexHullComputer.cpp)
- [src/LinearMath/btConvexHullComputer.h](src/LinearMath/btConvexHullComputer.h)
- [src/LinearMath/btQuickprof.cpp](src/LinearMath/btQuickprof.cpp)
- [src/LinearMath/btQuickprof.h](src/LinearMath/btQuickprof.h)
- [src/LinearMath/btThreads.cpp](src/LinearMath/btThreads.cpp)
- [src/LinearMath/btThreads.h](src/LinearMath/btThreads.h)
- [test/GwenOpenGLTest/OpenGLSample.cpp](test/GwenOpenGLTest/OpenGLSample.cpp)
- [test/SharedMemory/CMakeLists.txt](test/SharedMemory/CMakeLists.txt)
- [test/SharedMemory/premake4.lua](test/SharedMemory/premake4.lua)
- [test/SharedMemory/test.c](test/SharedMemory/test.c)

</details>



The Example Browser is a comprehensive framework within Bullet Physics that provides an interactive way to explore and test various physics simulations through a visual interface. It serves as both a demonstration platform for Bullet's capabilities and a learning resource for developers looking to understand how to implement specific physics features.

This document explains the architecture and components of the Example Browser, how examples are registered and selected, and how to extend or customize it.

## Purpose and Overview

The Example Browser provides a unified interface to browse and run a large collection of physics demos, visually inspect simulation behavior, and test parameters. It supports multiple rendering backends (OpenGL3, OpenGL2), different window systems (X11, EGL, Win32, macOS), and various visualization options.

```mermaid
graph TB
    subgraph "Example Browser System"
        Browser["OpenGLExampleBrowser"]
        ExampleRegistry["ExampleEntries<br/>(Example catalog)"]
        GUI["GwenUserInterface<br/>(User interface)"]
        RenderSystem["CommonRenderInterface<br/>(OpenGL2/3)"]
        InputSystem["Input System<br/>(Mouse/Keyboard)"]
        
        subgraph "Example Interface"
            ExampleInterface["CommonExampleInterface"]
            PhysicsExample["Active Physics Example"]
        end
    end
    
    Browser -->|"manages"| ExampleRegistry
    Browser -->|"uses"| GUI
    Browser -->|"uses"| RenderSystem
    Browser -->|"handles"| InputSystem
    
    ExampleRegistry -->|"creates"| PhysicsExample
    PhysicsExample -->|"implements"| ExampleInterface
    
    InputSystem -->|"forwards to"| PhysicsExample
    PhysicsExample -->|"renders via"| RenderSystem
    GUI -->|"selects"| ExampleRegistry
```

Sources:
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:72-94]()
- [examples/ExampleBrowser/ExampleEntries.cpp:117-134]()

## Architecture

The Example Browser follows a modular architecture where different components handle specific aspects of the application. The main entry point is `OpenGLExampleBrowser`, which coordinates the lifecycle of the active demo.

### Key Classes and Interfaces

| Class/Interface | Role |
| :--- | :--- |
| `OpenGLExampleBrowser` | Main application class managing window, rendering, and input. |
| `ExampleEntries` | Registry of all available examples, organized into categories. |
| `CommonExampleInterface` | Lifecycle interface (`initPhysics`, `exitPhysics`, `stepSimulation`) for all demos. |
| `CommonRigidBodyBase` | Base class for standard rigid body demos, simplifying setup. |
| `GwenUserInterface` | Integration layer for the GWEN GUI library. |
| `GwenParameterInterface` | Manages sliders and buttons for real-time parameter tuning. |
| `OpenGLGuiHelper` | Bridges physics objects to the visual representation. |

```mermaid
classDiagram
    class OpenGLExampleBrowser {
        -OpenGLExampleBrowserInternalData* m_data
        +init(argc, argv)
        +registerFileImporter()
        +update()
        +runMainLoop()
    }
    
    class ExampleEntries {
        -ExampleEntriesInternalData* m_data
        +initExampleEntries()
        +getNumRegisteredExamples()
        +getExampleCreateFunc()
    }
    
    class CommonExampleInterface {
        <<interface>>
        +initPhysics()
        +exitPhysics()
        +stepSimulation()
        +renderScene()
        +keyboardCallback()
    }
    
    class OpenGLGuiHelper {
        +createRigidBodyGraphicsObject()
        +copyCamera()
        +autogenerateGraphicsObjects()
    }
    
    OpenGLExampleBrowser --> ExampleEntries : uses
    OpenGLExampleBrowser --> CommonExampleInterface : manages lifecycle
    CommonExampleInterface ..> OpenGLGuiHelper : uses for rendering
```

Sources:
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:72-94]()
- [examples/ExampleBrowser/OpenGLExampleBrowser.h:1-20]()
- [examples/ExampleBrowser/OpenGLGuiHelper.h:1-20]()
- [examples/CommonInterfaces/CommonExampleInterface.h:1-50]()

## Example Registration

Examples are registered using the `ExampleEntry` structure in `ExampleEntries.cpp`. This file acts as a central catalog for the entire repository's demos.

### Example Entry Structure
Each example is registered with a hierarchy level (0 for categories, 1 for demos), a name, a description, and a factory function pointer (`CreateFunc`).

```cpp
struct ExampleEntry
{
    int m_menuLevel;
    const char* m_name;
    const char* m_description;
    CommonExampleInterface::CreateFunc* m_createFunc;
    int m_option;
};
```

Examples are categorized into sections such as:
- **API**: Basic Example, Rolling Friction, Constraints.
- **Importers**: URDF, SDF, MJCF, Collada, STL.
- **MultiBody**: Featherstone articulated bodies.
- **SoftBody/Deformable**: Cloth, volumetric soft bodies.
- **Robotics**: Inverse Kinematics, Grasping.

Sources:
- [examples/ExampleBrowser/ExampleEntries.cpp:117-134]()
- [examples/ExampleBrowser/ExampleEntries.cpp:136-250]()

## GUI and Parameter Management

The Example Browser uses the **GWEN** (Generic Windowing Environment) library for its interface. 

### Gwen Integration
The `GwenUserInterface` class handles the rendering of menus and windows using the `OpenGL_DebugFont` renderer. It includes:
- **Example Selection**: A tree-view or combo box to switch between demos.
- **Profiling Window**: `MyProfileWindow` displays hierarchical timing data from `btQuickprof`.
- **Parameter Interface**: `GwenParameterInterface` allows demos to expose variables to the GUI.

### GwenParameterInterface
Demos can register sliders or buttons to control physics parameters in real-time. This is often used to adjust gravity, joint targets, or solver iterations without recompiling.

Sources:
- [examples/ExampleBrowser/GwenGUISupport/gwenUserInterface.cpp:1-50]()
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp:1-100]()
- [examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp:1-50]()
- [src/LinearMath/btQuickprof.cpp:85-132]()

## Rendering and Lifecycle

The browser manages the lifecycle of a `CommonExampleInterface` instance. When a user selects a new demo, the current one is deleted via `deleteDemo()`, and the new one is initialized.

### Lifecycle Flow
1. **Selection**: User selects an entry; `MyComboBoxCallback` triggers the change.
2. **Cleanup**: `deleteDemo()` calls `exitPhysics()` and removes all graphics instances from `s_instancingRenderer`.
3. **Initialization**: The `m_createFunc` is called to instantiate the demo, followed by `initPhysics()`.
4. **Main Loop**: `runMainLoop()` calls `stepSimulation()` and `renderScene()` every frame.

```mermaid
sequenceDiagram
    participant B as OpenGLExampleBrowser
    participant E as CommonExampleInterface
    participant G as OpenGLGuiHelper
    participant R as GLInstancingRenderer

    B->>E: createFunc()
    B->>E: initPhysics()
    E->>G: autogenerateGraphicsObjects()
    G->>R: registerGraphicsInstance()
    
    loop Frame
        B->>E: stepSimulation(dt)
        B->>E: renderScene()
        E->>R: renderScene()
        B->>B: drawGUI()
    end
    
    B->>E: exitPhysics()
    B->>R: removeAllInstances()
```

Sources:
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:157-170]()
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:457-503]()
- [examples/ExampleBrowser/OpenGLGuiHelper.cpp:1-100]()

## Input and Controls

The browser provides standard keyboard shortcuts that apply across all examples unless overridden.

| Key | Code Entity / Flag | Effect |
| :--- | :--- | :--- |
| `w` | `btIDebugDraw::DBG_DrawWireframe` | Toggles wireframe rendering. |
| `a` | `btIDebugDraw::DBG_DrawAabb` | Shows Axis Aligned Bounding Boxes. |
| `c` | `btIDebugDraw::DBG_DrawContactPoints` | Visualizes contact manifolds. |
| `i` | `pauseSimulation` | Pauses/Resumes the physics clock. |
| `p` | `b3ChromeUtilsStartTimings()` | Starts Chrome Trace profiling. |
| `g` | `renderGui` | Toggles the visibility of the GWEN interface. |

Sources:
- [examples/ExampleBrowser/OpenGLExampleBrowser.cpp:177-306]()
- [src/LinearMath/btIDebugDraw.h:1-50]()

## Build Configuration

The Example Browser is built as a library (`BulletExampleBrowserLib`) and an executable (`App_ExampleBrowser`). It links against core Bullet libraries and third-party dependencies like GWEN and GLAD.

- **CMake**: `examples/ExampleBrowser/CMakeLists.txt` handles the discovery of OpenGL, X11, or Cocoa libraries.
- **Premake**: `build3/premake4.lua` defines options like `--noopengl3` or `--enable_egl` for headless environments.

Sources:
- [examples/ExampleBrowser/CMakeLists.txt:29-78]()
- [build3/premake4.lua:98-114]()
- [examples/ExampleBrowser/premake4.lua:1-40]()

---

# Page: Building and Deployment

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

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/BulletRobotics/CMakeLists.txt](Extras/BulletRobotics/CMakeLists.txt)
- [Extras/BulletRobotics/bullet_robotics.pc.cmake](Extras/BulletRobotics/bullet_robotics.pc.cmake)
- [Extras/BulletRoboticsGUI/CMakeLists.txt](Extras/BulletRoboticsGUI/CMakeLists.txt)
- [Extras/CMakeLists.txt](Extras/CMakeLists.txt)
- [Extras/ConvexDecomposition/CMakeLists.txt](Extras/ConvexDecomposition/CMakeLists.txt)
- [Extras/GIMPACTUtils/CMakeLists.txt](Extras/GIMPACTUtils/CMakeLists.txt)
- [Extras/HACD/CMakeLists.txt](Extras/HACD/CMakeLists.txt)
- [Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h](Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h)
- [Extras/InverseDynamics/CMakeLists.txt](Extras/InverseDynamics/CMakeLists.txt)
- [Extras/InverseDynamics/btMultiBodyFromURDF.hpp](Extras/InverseDynamics/btMultiBodyFromURDF.hpp)
- [Extras/Serialize/BulletFileLoader/CMakeLists.txt](Extras/Serialize/BulletFileLoader/CMakeLists.txt)
- [Extras/Serialize/BulletWorldImporter/CMakeLists.txt](Extras/Serialize/BulletWorldImporter/CMakeLists.txt)
- [Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt](Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt)
- [VERSION](VERSION)
- [appveyor.yml](appveyor.yml)
- [data/pantilt.urdf](data/pantilt.urdf)
- [examples/BasicDemo/CMakeLists.txt](examples/BasicDemo/CMakeLists.txt)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/Constraints/TestHingeTorque.cpp](examples/Constraints/TestHingeTorque.cpp)
- [examples/HelloWorld/CMakeLists.txt](examples/HelloWorld/CMakeLists.txt)
- [examples/MultiBody/KinematicMultiBodyExample.cpp](examples/MultiBody/KinematicMultiBodyExample.cpp)
- [examples/MultiBody/KinematicMultiBodyExample.h](examples/MultiBody/KinematicMultiBodyExample.h)
- [examples/MultiBody/MultiDofDemo.cpp](examples/MultiBody/MultiDofDemo.cpp)
- [examples/MultiBody/TestJointTorqueSetup.cpp](examples/MultiBody/TestJointTorqueSetup.cpp)
- [examples/RobotSimulator/CMakeLists.txt](examples/RobotSimulator/CMakeLists.txt)
- [examples/SimpleOpenGL3/CMakeLists.txt](examples/SimpleOpenGL3/CMakeLists.txt)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf](examples/pybullet/gym/pybullet_data/spherical_joint_limit.urdf)
- [setup.py](setup.py)
- [src/Bullet3Collision/CMakeLists.txt](src/Bullet3Collision/CMakeLists.txt)
- [src/Bullet3Common/b3Logging.cpp](src/Bullet3Common/b3Logging.cpp)
- [src/Bullet3Dynamics/CMakeLists.txt](src/Bullet3Dynamics/CMakeLists.txt)
- [src/Bullet3Geometry/CMakeLists.txt](src/Bullet3Geometry/CMakeLists.txt)
- [src/Bullet3OpenCL/CMakeLists.txt](src/Bullet3OpenCL/CMakeLists.txt)
- [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp](src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp)
- [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.h](src/Bullet3OpenCL/Initialize/b3OpenCLUtils.h)
- [src/Bullet3Serialize/Bullet2FileLoader/CMakeLists.txt](src/Bullet3Serialize/Bullet2FileLoader/CMakeLists.txt)
- [src/BulletCollision/CMakeLists.txt](src/BulletCollision/CMakeLists.txt)
- [src/BulletDynamics/CMakeLists.txt](src/BulletDynamics/CMakeLists.txt)
- [src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h](src/BulletDynamics/Featherstone/btMultiBodyJointFeedback.h)
- [src/BulletInverseDynamics/CMakeLists.txt](src/BulletInverseDynamics/CMakeLists.txt)
- [src/BulletSoftBody/CMakeLists.txt](src/BulletSoftBody/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/LinearMath/CMakeLists.txt](src/LinearMath/CMakeLists.txt)
- [src/LinearMath/btImplicitQRSVD.h](src/LinearMath/btImplicitQRSVD.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/btBulletDynamicsAll.cpp](src/btBulletDynamicsAll.cpp)
- [test/BulletDynamics/CMakeLists.txt](test/BulletDynamics/CMakeLists.txt)
- [test/BulletDynamics/pendulum/CMakeLists.txt](test/BulletDynamics/pendulum/CMakeLists.txt)
- [test/BulletDynamics/test_btKinematicCharacterController.cpp](test/BulletDynamics/test_btKinematicCharacterController.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/InverseDynamics/CMakeLists.txt](test/InverseDynamics/CMakeLists.txt)
- [test/InverseDynamics/premake4.lua](test/InverseDynamics/premake4.lua)
- [test/InverseDynamics/test_dynABA_bulletVSrbdl.cpp](test/InverseDynamics/test_dynABA_bulletVSrbdl.cpp)
- [test/InverseDynamics/test_invdyn_bullet.cpp](test/InverseDynamics/test_invdyn_bullet.cpp)
- [test/OpenCL/RadixSortBenchmark/main.cpp](test/OpenCL/RadixSortBenchmark/main.cpp)
- [test/collision/CMakeLists.txt](test/collision/CMakeLists.txt)
- [test/collision/main.cpp](test/collision/main.cpp)
- [test/gtest-1.7.0/CMakeLists.txt](test/gtest-1.7.0/CMakeLists.txt)

</details>



This document details how the Bullet Physics Engine is built using the CMake build system. It covers the organization of root and per-module CMakeLists.txt files, key configuration options such as precision and threading, integration of extras, CI configuration, and the alternate Premake4 build system.

## Overview and Purpose

The CMake build system orchestrates the compilation and linking of Bullet Physics components into usable libraries and executables across diverse platforms. It offers configurable options to enable or disable features such as double precision, multi-threading, and OpenCL support. It also manages dependencies between major modules like LinearMath, BulletCollision, BulletDynamics, and BulletSoftBody, plus extra components and examples.

This system enables users and developers to build Bullet tailored to their needs, from minimal core libraries to full-featured applications with demos and Python bindings.

---

## Build System Organization

Bullet's CMake build system is hierarchically structured, driven by a root-level `CMakeLists.txt`, which includes or invokes sub-CMakeLists files within key subdirectories such as `src/` and `examples/`.

### Root-Level CMakeLists.txt

- Located at `CMakeLists.txt` in the root directory.
- Defines project-wide options and policies.
- Configures common flags, platform-specific settings, and global build options.
- Invokes subdirectories for source, examples, tests, and extras.
- Declares build options like `USE_DOUBLE_PRECISION`, threading modes, and VHACD integration.
- Sets default build types (Release by default).
- Manages MSVC-specific linker and compiler options like incremental linking and runtime library usage.

### Subdirectory CMakeLists.txt

- `src/LinearMath/CMakeLists.txt`, `src/BulletCollision/CMakeLists.txt`, `src/BulletDynamics/CMakeLists.txt`, and `src/BulletSoftBody/CMakeLists.txt` define core libraries.
- Each defines source files (`.cpp`), headers, and builds a static or shared library.
- Dependencies between modules are explicitly defined.
- Extras like Robotics, ExampleBrowser, SharedMemory, and PyBullet have their own CMakeLists in respective directories.
- Examples and tests are also modularized into their own build scripts.

### Example of Directory Inclusion Flow

```mermaid
graph TD
  root["Root CMakeLists.txt"] --> src["src/CMakeLists.txt"]
  root --> examples["examples/CMakeLists.txt"]
  root --> test["test/CMakeLists.txt"]

  src --> LinearMath["src/LinearMath/CMakeLists.txt"]
  src --> Collision["src/BulletCollision/CMakeLists.txt"]
  src --> Dynamics["src/BulletDynamics/CMakeLists.txt"]
  src --> SoftBody["src/BulletSoftBody/CMakeLists.txt"]

  examples --> ExampleBrowser["examples/ExampleBrowser/CMakeLists.txt"]
  examples --> SharedMemory["examples/SharedMemory/CMakeLists.txt"]
  examples --> PyBullet["examples/pybullet/CMakeLists.txt"]
```

Sources: [CMakeLists.txt:1-59](), [src/CMakeLists.txt:1-20](), [src/LinearMath/CMakeLists.txt](), [src/BulletCollision/CMakeLists.txt](), [src/BulletDynamics/CMakeLists.txt](), [src/BulletSoftBody/CMakeLists.txt](), [examples/ExampleBrowser/CMakeLists.txt](), [examples/SharedMemory/CMakeLists.txt](), [examples/pybullet/CMakeLists.txt]()

---

## Key Root-Level Build Options

The root `CMakeLists.txt` sets and documents various options controlling how Bullet builds:

| Option                                 | Description                                                                 | Default    |
|--------------------------------------|-----------------------------------------------------------------------------|------------|
| `USE_DOUBLE_PRECISION`                | Compile all math code in double precision (`btScalar` as `double`)         | OFF        |
| `BUILD_SHARED_LIBS`                   | Build libraries as shared instead of static                                | OFF        |
| `USE_SOFT_BODY_MULTI_BODY_DYNAMICS_WORLD` | Enables multi-body dynamics support in the soft body module               | ON         |
| `ENABLE_VHACD`                       | Enable VHACD plugin for convex decomposition used in Robotics demos        | ON         |
| `BULLET2_MULTITHREADING`              | Enables legacy Bullet2 multithreading with mutex locking                   | OFF        |
| `BULLET2_USE_OPEN_MP_MULTITHREADING` | Enables OpenMP multithreading support (requires compiler OpenMP support)   | OFF        |
| `BULLET2_USE_TBB_MULTITHREADING`     | Enables Intel TBB multithreading (requires TBB library)                    | OFF        |
| `USE_OPENVR`                         | Enables OpenVR virtual reality support                                    | OFF        |
| `USE_MSVC_INCREMENTAL_LINKING`       | Enable MSVC incremental linking                                           | OFF        |
| `USE_MSVC_RUNTIME_LIBRARY_DLL`       | Use dynamic MSVC runtime libraries (`/MD` or `/MDd`)                      | OFF (varies)|
| `CLAMP_VELOCITIES`                   | Clamp maximum rigid body velocities (to prevent numerical errors)         | 0          |

These options can be set via CMake command line, e.g.:

```bash
cmake -DUSE_DOUBLE_PRECISION=ON -DBUILD_SHARED_LIBS=ON ..
```

The CMake system uses platform checks and policy settings to properly configure compiler and linker flags for Windows, Linux, macOS, and others.

Sources: [CMakeLists.txt:26-45](), [CMakeLists.txt:61-178]()

---

## Core Modules Build Configuration

Bullet organizes its major C++ libraries with dedicated CMakeLists.txt files located in `src/`. Each module typically:

- Specifies source files and header files.
- Establishes any module-specific compilation flags.
- Declares dependencies on other modules.
- Defines library targets with version and soname properties.
- Optionally exports install rules for headers and target binaries.
- Handles platform-specific conditions.

### LinearMath

The foundational math library implementing vectors, matrices, aligned allocators, threading interfaces, serialization, and task scheduling.

- Defined in `src/LinearMath/CMakeLists.txt`.
- Builds `LinearMath` library from ~20 source files covering core math utilities.
- No external dependencies outside standard includes.
- Install rules exported for headers and binaries.

```cmake
ADD_LIBRARY(LinearMath ${LinearMath_SRCS} ${LinearMath_HDRS})
SET_TARGET_PROPERTIES(LinearMath PROPERTIES VERSION ${BULLET_VERSION})
SET_TARGET_PROPERTIES(LinearMath PROPERTIES SOVERSION ${BULLET_VERSION})
```

Sources: [src/LinearMath/CMakeLists.txt:6-59]()

### BulletCollision

Handles collision detection, broadphase, narrowphase, and collision shape types.

- Located in `src/BulletCollision/CMakeLists.txt`.
- Sources split among broadphase, collision dispatch, collision shapes, GImpact, and narrow phase code.
- Depends on `LinearMath`.
- Supports both static and shared linking.
- Installs headers and libraries.

```cmake
ADD_LIBRARY(BulletCollision ${BulletCollision_SRCS} ${BulletCollision_HDRS})
SET_TARGET_PROPERTIES(BulletCollision PROPERTIES VERSION ${BULLET_VERSION})
SET_TARGET_PROPERTIES(BulletCollision PROPERTIES SOVERSION ${BULLET_VERSION})
IF (BUILD_SHARED_LIBS)
  TARGET_LINK_LIBRARIES(BulletCollision LinearMath)
ENDIF (BUILD_SHARED_LIBS)
```

Sources: [src/BulletCollision/CMakeLists.txt:3-100,256-294]()

### BulletDynamics

Implements dynamics simulation including constraint solvers, multi-body systems, and vehicles.

- Found in `src/BulletDynamics/CMakeLists.txt`.
- Source files cover constraint solvers, dynamics world, character controllers, and Featherstone multi-body dynamics.
- Depends on `BulletCollision` and `LinearMath`.
- Supports multi-threading options, e.g., thread-parallel solvers.
- Configures and exports headers and libraries.

```cmake
ADD_LIBRARY(BulletDynamics ${BulletDynamics_SRCS} ${BulletDynamics_HDRS})
SET_TARGET_PROPERTIES(BulletDynamics PROPERTIES VERSION ${BULLET_VERSION})
SET_TARGET_PROPERTIES(BulletDynamics PROPERTIES SOVERSION ${BULLET_VERSION})
IF (BUILD_SHARED_LIBS)
  TARGET_LINK_LIBRARIES(BulletDynamics BulletCollision LinearMath)
ENDIF (BUILD_SHARED_LIBS)
```

Sources: [src/BulletDynamics/CMakeLists.txt:5-49,143-179]()

### BulletSoftBody

Soft body simulation, including deformable models and reduced deformable bodies.

- Configuration in `src/BulletSoftBody/CMakeLists.txt`.
- Sources include soft body core simulation, collision, and solver classes.
- Depends on `BulletDynamics`.
- Proper versioning and install targets are set.

```cmake
ADD_LIBRARY(BulletSoftBody ${BulletSoftBody_SRCS} ${BulletSoftBody_HDRS})
SET_TARGET_PROPERTIES(BulletSoftBody PROPERTIES VERSION ${BULLET_VERSION})
SET_TARGET_PROPERTIES(BulletSoftBody PROPERTIES SOVERSION ${BULLET_VERSION})
IF (BUILD_SHARED_LIBS)
  TARGET_LINK_LIBRARIES(BulletSoftBody BulletDynamics)
ENDIF (BUILD_SHARED_LIBS)
```

Sources: [src/BulletSoftBody/CMakeLists.txt:9-33,80-107]()

---

## Extras and Application Targets

Extras and examples are handled by their own CMake scripts, enabling building additional demos, utilities, and bindings.

- Extras such as BulletRobotics are built from the `Extras/BulletRobotics/CMakeLists.txt`.
- Applications like the Example Browser, Physics Server, and RobotSimulator are defined in their respective `examples/` subdirectory CMakeLists.
- The Python binding `pybullet` is built as a shared library in `examples/pybullet/CMakeLists.txt` with options for VHACD and networking support.
- Plugin components like StablePD and tinyRendererPlugin are integrated into the build through extras.

Example: PyBullet binding build snippet:

```cmake
ADD_LIBRARY(pybullet SHARED pybullet.c)
SET_TARGET_PROPERTIES(pybullet PROPERTIES PREFIX "" POSTFIX "")
SET_TARGET_PROPERTIES(pybullet PROPERTIES VERSION ${BULLET_VERSION} SOVERSION ${BULLET_VERSION} DEBUG_POSTFIX "_d")
TARGET_LINK_LIBRARIES(pybullet BulletRobotics BulletExampleBrowserLib BulletRobotics BulletFileLoader BulletWorldImporter BulletSoftBody BulletDynamics BulletCollision BulletInverseDynamicsUtils BulletInverseDynamics LinearMath OpenGLWindow gwen Bullet3Common)
```

Sources: [Extras/BulletRobotics/CMakeLists.txt](), [examples/pybullet/CMakeLists.txt]()

---

## Platform Specific and Compiler Options

The build system adapts to platform nuances and compiler features:

- Windows-specific flags control MSVC incremental linking, runtime library linkage, SSE and AVX usage, and debug options.
- On Linux and macOS, shared libraries and threading libraries are configured properly (e.g., pthread).
- OpenGL linking varies by platform; e.g., linking Cocoa framework on macOS.
- The root `CMakeLists.txt` configures these settings depending on platform detection.

Sources: [CMakeLists.txt:39-160](), [examples/ExampleBrowser/CMakeLists.txt:10-30](), [examples/SharedMemory/CMakeLists.txt:123-140]()

---

## AppVeyor Continuous Integration Configuration

The project uses an AppVeyor YAML file (`appveyor.yml`) to provide continuous integration testing under Windows, integrating with the build system. Though not detailed here, it relies on calling CMake with appropriate options to validate builds and run tests.

---

## Premake4 Alternative Build System

Besides CMake, Bullet also supports a Premake4 build approach located in `build3/premake4.lua`. This script provides an alternate cross-platform build configuration mechanism popular before CMake's widespread use.

Premake4 defines projects, configurations, platforms, and build flags in Lua, generating IDE project files and Makefiles.

Although the official recommended build system is CMake, Premake4 remains supported for legacy and specific use cases.

---

## Data Flow: Build Process Overview

The build starts at the root `CMakeLists.txt`, where user options are parsed and platform/compiler logic selects flags. Then:

- Core libraries (LinearMath → BulletCollision → BulletDynamics → BulletSoftBody) are built in order.
- Extras and examples are included optionally and linked against core libraries.
- Platform-specific compiler/linker flags and definitions propagate to module builds.
- Targets are compiled using defined sources and linked into static/shared libraries.
- Optional install targets copy headers and binaries to specified system or staging locations.

```mermaid
flowchart TD
  rootBuild["Root CMakeLists.txt"]
  linearMathBuild["LinearMath (libLinearMath)"]
  bulletCollisionBuild["BulletCollision (libBulletCollision)"]
  bulletDynamicsBuild["BulletDynamics (libBulletDynamics)"]
  bulletSoftBodyBuild["BulletSoftBody (libBulletSoftBody)"]
  extrasBuild["Extras (BulletRobotics, etc.)"]
  examplesBuild["Examples (ExampleBrowser, PyBullet, etc.)"]
  platformFlags["Platform & Compiler Flags"]
  
  rootBuild --> platformFlags
  platformFlags --> linearMathBuild
  linearMathBuild --> bulletCollisionBuild
  bulletCollisionBuild --> bulletDynamicsBuild
  bulletDynamicsBuild --> bulletSoftBodyBuild
  bulletSoftBodyBuild --> extrasBuild
  extrasBuild --> examplesBuild
```

Sources: [CMakeLists.txt](), [src/LinearMath/CMakeLists.txt](), [src/BulletCollision/CMakeLists.txt](), [src/BulletDynamics/CMakeLists.txt](), [src/BulletSoftBody/CMakeLists.txt](), [Extras/BulletRobotics/CMakeLists.txt](), [examples/ExampleBrowser/CMakeLists.txt]()

---

## Mapping System Names to Code Entities

This diagram shows how the major Bullet system components map to their CMake library targets and key source files:

```mermaid
graph TD
  subgraph CoreModules
    LM[LinearMath]
    BC[BulletCollision]
    BD[BulletDynamics]
    BS[BulletSoftBody]
  end
  
  LM -. provides -> BC
  BC -. provides -> BD
  BD -. provides -> BS
  
  LM --> LM_SRCS["btAlignedAllocator.cpp, btVector3.cpp, btSerializer.cpp, etc."]
  BC --> BC_SRCS["btCollisionWorld.cpp, btDbvt.cpp, btCollisionDispatcher.cpp, btBoxShape.cpp, etc."]
  BD --> BD_SRCS["btRigidBody.cpp, btSequentialImpulseConstraintSolver.cpp, btMultiBody.cpp, btDiscreteDynamicsWorld.cpp, etc."]
  BS --> BS_SRCS["btSoftBody.cpp, btSoftRigidDynamicsWorld.cpp, btDeformableBodySolver.cpp, etc."]
```

Sources: [src/LinearMath/CMakeLists.txt](), [src/BulletCollision/CMakeLists.txt](), [src/BulletDynamics/CMakeLists.txt](), [src/BulletSoftBody/CMakeLists.txt]()

---

## Summary

- The Bullet Physics Engine uses a modular, hierarchical CMake build system.
- Root `CMakeLists.txt` governs project options like precision, threading, shared libs, and platform-specific flags.
- Each core module (LinearMath, BulletCollision, BulletDynamics, BulletSoftBody) has its own CMakeLists with listed sources and dependencies.
- Extras and example applications are optional modules specified with their own CMake build files.
- The build system is configured for multi-platform support including Windows, Linux, and macOS.
- Python bindings and demos are integrated into the build system.
- An alternate Premake4 build script is maintained but CMake is the recommended system.

---

# References

- Root CMakeLists.txt: [CMakeLists.txt:1-178]()
- LinearMath module: [src/LinearMath/CMakeLists.txt:1-59]()
- BulletCollision module: [src/BulletCollision/CMakeLists.txt:1-100,256-294]()
- BulletDynamics module: [src/BulletDynamics/CMakeLists.txt:1-49,143-179]()
- BulletSoftBody module: [src/BulletSoftBody/CMakeLists.txt:1-33,80-107]()
- Extras build: [Extras/BulletRobotics/CMakeLists.txt]()
- Examples (pybullet): [examples/pybullet/CMakeLists.txt]()
- Examples (ExampleBrowser): [examples/ExampleBrowser/CMakeLists.txt]()
- Platform-specific flags and options: [CMakeLists.txt:39-160]()

---

# Page: Python Package Building

# Python Package Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [build_cmake_pybullet_double.sh](build_cmake_pybullet_double.sh)
- [data/TwoJointRobot_w_fixedJoints.urdf](data/TwoJointRobot_w_fixedJoints.urdf)
- [data/TwoJointRobot_wo_fixedJoints.urdf](data/TwoJointRobot_wo_fixedJoints.urdf)
- [data/cloth.obj](data/cloth.obj)
- [data/cloth_z_up.obj](data/cloth_z_up.obj)
- [data/reduced_beam/reduced_beam.urdf](data/reduced_beam/reduced_beam.urdf)
- [data/torus_deform.urdf](data/torus_deform.urdf)
- [examples/Benchmarks/BenchmarkDemo.cpp](examples/Benchmarks/BenchmarkDemo.cpp)
- [examples/Benchmarks/HaltonData.h](examples/Benchmarks/HaltonData.h)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/Constraints/ConstraintDemo.cpp](examples/Constraints/ConstraintDemo.cpp)
- [examples/Constraints/ConstraintPhysicsSetup.cpp](examples/Constraints/ConstraintPhysicsSetup.cpp)
- [examples/Constraints/ConstraintPhysicsSetup.h](examples/Constraints/ConstraintPhysicsSetup.h)
- [examples/Constraints/Dof6Spring2Setup.cpp](examples/Constraints/Dof6Spring2Setup.cpp)
- [examples/Constraints/Dof6Spring2Setup.h](examples/Constraints/Dof6Spring2Setup.h)
- [examples/ForkLift/ForkLiftDemo.cpp](examples/ForkLift/ForkLiftDemo.cpp)
- [examples/Importers/ImportBsp/ImportBspExample.cpp](examples/Importers/ImportBsp/ImportBspExample.cpp)
- [examples/MultiBody/MultiDofDemo.h](examples/MultiBody/MultiDofDemo.h)
- [examples/MultiBody/TestJointTorqueSetup.h](examples/MultiBody/TestJointTorqueSetup.h)
- [examples/RenderingExamples/CoordinateSystemDemo.cpp](examples/RenderingExamples/CoordinateSystemDemo.cpp)
- [examples/RenderingExamples/RaytracerSetup.cpp](examples/RenderingExamples/RaytracerSetup.cpp)
- [examples/RenderingExamples/RenderInstancingDemo.cpp](examples/RenderingExamples/RenderInstancingDemo.cpp)
- [examples/RobotSimulator/HelloBulletRobotics.cpp](examples/RobotSimulator/HelloBulletRobotics.cpp)
- [examples/SoftDemo/SoftDemo.cpp](examples/SoftDemo/SoftDemo.cpp)
- [examples/Vehicles/Hinge2Vehicle.cpp](examples/Vehicles/Hinge2Vehicle.cpp)
- [examples/VoronoiFracture/VoronoiFractureDemo.cpp](examples/VoronoiFracture/VoronoiFractureDemo.cpp)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/deformable_anchor.py](examples/pybullet/examples/deformable_anchor.py)
- [examples/pybullet/examples/deformable_ball.py](examples/pybullet/examples/deformable_ball.py)
- [examples/pybullet/examples/deformable_torus.py](examples/pybullet/examples/deformable_torus.py)
- [examples/pybullet/examples/inverse_dynamics.py](examples/pybullet/examples/inverse_dynamics.py)
- [examples/pybullet/examples/inverse_kinematics_husky_kuka.py](examples/pybullet/examples/inverse_kinematics_husky_kuka.py)
- [examples/pybullet/examples/load_soft_body.py](examples/pybullet/examples/load_soft_body.py)
- [examples/pybullet/gym/pybullet_data/quadruped/vision60.urdf](examples/pybullet/gym/pybullet_data/quadruped/vision60.urdf)
- [examples/pybullet/gym/pybullet_data/random_urdfs.zip](examples/pybullet/gym/pybullet_data/random_urdfs.zip)
- [setup.py](setup.py)
- [src/BulletCollision/Gimpact/btBoxCollision.h](src/BulletCollision/Gimpact/btBoxCollision.h)
- [src/BulletCollision/Gimpact/btGImpactBvhStructs.h](src/BulletCollision/Gimpact/btGImpactBvhStructs.h)
- [src/BulletCollision/Gimpact/gim_box_set.h](src/BulletCollision/Gimpact/gim_box_set.h)
- [src/BulletCollision/Gimpact/gim_pair.h](src/BulletCollision/Gimpact/gim_pair.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/btBulletCollisionAll.cpp](src/btBulletCollisionAll.cpp)
- [src/btLinearMathAll.cpp](src/btLinearMathAll.cpp)

</details>



This document describes the process of building and deploying the Python package (pybullet) for the Bullet Physics library. The pybullet package provides Python bindings to the Bullet Physics engine, allowing developers to use the physics simulation capabilities in Python applications, particularly for robotics and reinforcement learning.

For information about using the Python API itself, see [Python Bindings (pybullet)](#3.2).

## Overview

The Bullet Physics library provides Python bindings through a package called `pybullet`. This package can be built from source or installed via pip. The build process compiles the C/C++ codebase into a Python extension module that can be imported in Python scripts.

```mermaid
flowchart TD
    subgraph "Python Package Building Process"
        direction LR
        
        A["setup.py"] -->|"Defines Package"| B["Python Extension Configuration"]
        B --> C["Source File Compilation"]
        C --> D["Platform-specific Adjustments"]
        D --> E["Python Package Generation"]
        
        B -.->|"Optional"| F["NumPy Support"]
        B -.->|"Optional"| G["EGL Renderer"]
        B -.->|"Optional"| H["Network Support"]
    end
```

Sources: [setup.py:1-538]()

## Build Configuration

The pybullet package can be built using two different systems:

1. **Python setuptools** (via setup.py) - Used for direct pip installation and PyPI releases
2. **CMake** - Used when building Bullet from source with Python support enabled

### Setup.py Configuration

The `setup.py` file is the main entry point for building the Python package. It defines:

- Package metadata (version, description, author)
- Source files to compile
- Compiler flags and options
- Platform-specific configurations
- Extension modules (pybullet and optional eglRenderer)

```mermaid
classDiagram
    class "Setup.py" {
        +package metadata
        +compiler flags
        +source files
        +platform detection
        +build pybullet extension()
        +build eglRenderer extension()
    }
    
    class "pybullet Extension" {
        +sources
        +libraries
        +include_dirs
        +compile_args
    }
    
    class "eglRenderer Extension" {
        +sources
        +libraries
        +include_dirs
        +compile_args
    }
    
    "Setup.py" --> "pybullet Extension" : creates
    "Setup.py" --> "eglRenderer Extension" : conditionally creates
```

Sources: [setup.py:71-507]()

### Core Configuration Options

The pybullet build process uses several compiler flags to enable or disable different features:

| Flag | Purpose | Default |
|------|---------|---------|
| `BT_USE_DOUBLE_PRECISION` | Use double instead of float precision | Off |
| `BT_ENABLE_ENET` | Enable UDP networking support | On |
| `BT_ENABLE_CLSOCKET` | Enable TCP networking support | On |
| `PYBULLET_USE_NUMPY` | Enable NumPy support for faster array operations | Off |
| `BT_USE_EGL` | Enable EGL rendering (Linux only) | Platform-dependent |
| `BT_THREADSAFE` | Enable thread safety in Bullet | On |
| `BT_ENABLE_VHACD` | Enable V-HACD (Volumetric Hierarchical Approximate Convex Decomposition) | On |

Sources: [setup.py:71-83](), [CMakeLists.txt:26-400]()

### Platform-Specific Considerations

The build process includes platform-specific adjustments for Windows, Linux, and macOS:

#### Windows

```python
# Windows-specific settings
libraries = ['Ws2_32', 'Winmm', 'User32', 'Opengl32', 'kernel32', 'glu32', 'Gdi32', 'Comdlg32']
CXX_FLAGS += '-DWIN32 '
# Python extension gets .pyd extension
SET_TARGET_PROPERTIES(pybullet PROPERTIES SUFFIX ".pyd")
```

Sources: [setup.py:423-431](), [examples/pybullet/CMakeLists.txt:73-74]()

#### Linux

```python
# Linux-specific settings
libraries = ['dl', 'pthread']
CXX_FLAGS += '-D_LINUX '
CXX_FLAGS += '-DGLEW_STATIC '
# EGL support is enabled by default on Linux
EGL_CXX_FLAGS += '-DBT_USE_EGL '
```

Sources: [setup.py:394-417](), [CMakeLists.txt:396-401]()

#### macOS

```python
# macOS-specific settings
os.environ['LDFLAGS'] = '-framework Cocoa -mmacosx-version-min=10.7 -stdlib=libc++ -framework OpenGL'
CXX_FLAGS += '-DB3_NO_PYTHON_FRAMEWORK '
# Python extension gets .so extension
SET_TARGET_PROPERTIES(pybullet PROPERTIES SUFFIX ".so")
```

Sources: [setup.py:432-442](), [examples/pybullet/CMakeLists.txt:76-78]()

## Source Organization

The pybullet extension includes source files from many different parts of the Bullet Physics codebase:

```mermaid
graph TD
    subgraph "pybullet Extension Sources"
        direction TB
        
        Main["examples/pybullet/pybullet.c"]
        
        subgraph "Core Physics"
            LinearMath["src/btLinearMathAll.cpp"]
            BulletCollision["src/btBulletCollisionAll.cpp"]
            BulletDynamics["src/btBulletDynamicsAll.cpp"]
            SoftBody["src/BulletSoftBody/*.cpp"]
        end
        
        subgraph "Client-Server Architecture"
            PhysicsClient["examples/SharedMemory/PhysicsClient*.cpp"]
            PhysicsServer["examples/SharedMemory/PhysicsServer*.cpp"]
            CommandProcessor["examples/SharedMemory/PhysicsServerCommandProcessor.cpp"]
        end
        
        subgraph "Rendering"
            TinyRenderer["examples/TinyRenderer/*.cpp"]
            OpenGLWindow["examples/OpenGLWindow/*.cpp"]
        end
        
        subgraph "Importers"
            URDF["examples/Importers/ImportURDFDemo/*.cpp"]
            MJCF["examples/Importers/ImportMJCFDemo/*.cpp"]
            OBJ["examples/Importers/ImportObjDemo/*.cpp"]
        end
        
        subgraph "Utilities and Plugins"
            Utils["examples/Utils/*.cpp"]
            Plugins["examples/SharedMemory/plugins/*/*.cpp"]
        end
        
        Main --> PhysicsClient
        PhysicsClient --> LinearMath
        PhysicsClient --> BulletCollision
        PhysicsClient --> BulletDynamics
        PhysicsClient --> SoftBody
        PhysicsClient --> PhysicsServer
        PhysicsServer --> CommandProcessor
        CommandProcessor --> Plugins
        Plugins --> TinyRenderer
        Plugins --> Importers
        Main --> Utils
        Utils --> Importers
        Importers -.-> URDF
        Importers -.-> MJCF
        Importers -.-> OBJ
    end
```

Sources: [setup.py:103-346]()

## Optional Extensions

### NumPy Support

NumPy integration is an optional feature that accelerates array operations, particularly for camera image data.

```python
# NumPy support detection and configuration
try:
  import numpy
  NP_DIRS = [numpy.get_include()]
except:
  print("numpy is disabled. getCameraImage maybe slower.")
else:
  print("numpy is enabled.")
  CXX_FLAGS += '-DPYBULLET_USE_NUMPY '
  include_dirs += NP_DIRS
```

Sources: [setup.py:91-101](), [CMakeLists.txt:359-374]()

### EGL Renderer

An optional EGL renderer extension can be built for headless rendering on Linux systems. The `BT_USE_EGL` macro is defined to enable this feature.

```python
# EGL renderer extension (conditionally built)
if 'BT_USE_EGL' in EGL_CXX_FLAGS:
  eglRender = Extension(
      "eglRenderer",
      sources=egl_renderer_sources,
      libraries=libraries,
      extra_compile_args=(CXX_FLAGS + EGL_CXX_FLAGS).split(),
      include_dirs=include_dirs + [
          "src", "examples", "examples/ThirdPartyLibs", "examples/ThirdPartyLibs/glad",
          "examples/ThirdPartyLibs/enet/include", "examples/ThirdPartyLibs/clsocket/src"
      ])
  extensions.append(eglRender)
```

Sources: [setup.py:349-504](), [CMakeLists.txt:396-401]()

## Build Process with CMake

When building Bullet from source, you can enable Python bindings using CMake. The `examples/pybullet/CMakeLists.txt` file defines the build rules for the `pybullet` shared library.

```bash
# Building with CMake
cmake -DBUILD_PYBULLET=ON ..
make
```

The CMake system provides several options for configuring the Python build:

| CMake Option | Purpose | Default |
|--------------|---------|---------|
| `BUILD_PYBULLET` | Build the Python bindings | OFF |
| `PYTHON_VERSION_PYBULLET` | Specify Python version to use | "" (auto-detect) |
| `EXACT_PYTHON_VERSION` | Require exact Python version | OFF |
| `BUILD_PYBULLET_NUMPY` | Enable NumPy support | OFF |
| `BUILD_PYBULLET_ENET` | Enable UDP networking | ON |
| `BUILD_PYBULLET_CLSOCKET` | Enable TCP networking | ON |
| `BUILD_PYBULLET_MAC_USE_PYTHON_FRAMEWORK` | Use Python framework on Mac | Platform-dependent |

The `build_cmake_pybullet_double.sh` script demonstrates how to build pybullet with double precision, NumPy, and EGL enabled:
`cmake -DBUILD_PYBULLET=ON -DBUILD_PYBULLET_NUMPY=ON -DUSE_DOUBLE_PRECISION=ON -DBT_USE_EGL=ON -DCMAKE_BUILD_TYPE=Release ..` [build_cmake_pybullet_double.sh:8]()

Sources: [CMakeLists.txt:335-394](), [examples/pybullet/CMakeLists.txt:1-98](), [build_cmake_pybullet_double.sh:8]()

## Package Installation and Distribution

The final Python package consists of:

1.  **pybullet extension module** - Compiled C/C++ code (.pyd on Windows, .so on Unix)
2.  **Optional eglRenderer extension** - For headless rendering (.so)
3.  **pybullet_data** - Resource files (meshes, textures, URDF models)

The `MANIFEST.in` file specifies additional files to include in the source distribution, such as header files, example assets, and third-party library sources. This ensures that all necessary components are available when building from a source distribution.
[MANIFEST.in:1-17]()

```mermaid
graph TD
    subgraph "pybullet Package Structure"
        direction TB
        
        PythonPackage["pybullet package"]
        
        ExtensionModule["pybullet extension module"]
        EGLRenderer["eglRenderer extension (optional)"]
        DataFiles["pybullet_data directory"]
        
        PythonPackage --> ExtensionModule
        PythonPackage --> EGLRenderer
        PythonPackage --> DataFiles
        
        subgraph "pybullet_data contents"
            Models["Robot models (.urdf, .sdf)"]
            Textures["Textures (.png, .jpg)"]
            Meshes["Meshes (.obj, .stl)"]
            Scenes["Scene descriptions"]
        end
        
        DataFiles --> Models
        DataFiles --> Textures  
        DataFiles --> Meshes
        DataFiles --> Scenes
    end
```

Sources: [setup.py:458-475](), [setup.py:506-537](), [MANIFEST.in:1-17]()

### Building Process Summary

```mermaid
flowchart TB
    subgraph "Python Package Building Process"
        direction TB
        
        Config["Configure Build Options"] --> Compile["Compile C/C++ Sources"]
        Compile --> CreateExt["Create Python Extensions"]
        CreateExt --> Pack["Package with setuptools"]
        Pack --> Install["Install in site-packages"]
        
        ConfigOptions["Build Options:
        - Double Precision
        - NumPy Support
        - EGL Rendering
        - Network Support"] --> Config
        
        PlatformAdj["Platform Adjustments:
        - Windows (.pyd)
        - Linux (.so)
        - macOS (.so)"] --> Compile
    end
```

Sources: [setup.py:476-537](), [examples/pybullet/CMakeLists.txt:57-98]()

## Version and Binary Compatibility

The version of the Bullet physics engine is tracked in the `VERSION` file [VERSION:1-2](), which is used for both the C++ library and the Python package. The current version can be queried at runtime through the `btGetVersion()` function [src/LinearMath/btScalar.h:30-33]():

```python
# In Python
import pybullet as p
version = p.getAPIVersion()
```

Sources: [VERSION:1-2](), [src/LinearMath/btScalar.h:27-43](), [setup.py:508-509]()

It's important to note that binary compatibility is maintained within minor version updates, but major version updates may break compatibility. The package ensures this through appropriate version numbering and compiler flags.

The package also includes version-specific serialization data structures to ensure compatibility when loading and saving physics states. These structures are defined in the serializer header and are selected based on platform specifics (32/64-bit, float/double precision). For example, `btBulletSerializedArrays` [src/LinearMath/btSerializer.h:133-152]() contains arrays for different data types (`DoubleData`, `FloatData`) to handle precision variations.

Sources: [src/LinearMath/btSerializer.h:387-445](), [src/LinearMath/btSerializer.h:133-152]()

## Conclusion

The Python package building system for Bullet Physics creates a bridge between the C++ physics engine and Python applications. This enables developers to use Bullet Physics in scientific computing, robotics, and reinforcement learning applications from Python, with optional accelerations from NumPy and rendering capabilities.

The system is flexible enough to accommodate different platforms, build configurations, and optional features while maintaining binary compatibility across versions.

---

# Page: Advanced Examples and Applications

# Advanced Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DynamicControlDemo/MotorDemo.cpp](examples/DynamicControlDemo/MotorDemo.cpp)
- [examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp)
- [examples/Evolution/NN3DWalkers.h](examples/Evolution/NN3DWalkers.h)
- [examples/Evolution/NN3DWalkersTimeWarpBase.h](examples/Evolution/NN3DWalkersTimeWarpBase.h)
- [examples/ExampleBrowser/GL_ShapeDrawer.cpp](examples/ExampleBrowser/GL_ShapeDrawer.cpp)
- [examples/ExampleBrowser/GL_ShapeDrawer.h](examples/ExampleBrowser/GL_ShapeDrawer.h)
- [examples/ExtendedTutorials/InclinedPlane.cpp](examples/ExtendedTutorials/InclinedPlane.cpp)
- [examples/ExtendedTutorials/MultiPendulum.cpp](examples/ExtendedTutorials/MultiPendulum.cpp)
- [examples/ExtendedTutorials/NewtonsCradle.cpp](examples/ExtendedTutorials/NewtonsCradle.cpp)
- [examples/ExtendedTutorials/NewtonsRopeCradle.cpp](examples/ExtendedTutorials/NewtonsRopeCradle.cpp)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.h](examples/MultiThreadedDemo/CommonRigidBodyMTBase.h)
- [examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)
- [examples/ThirdPartyLibs/Gwen/BaseRender.cpp](examples/ThirdPartyLibs/Gwen/BaseRender.cpp)
- [examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp](examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp)
- [examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)
- [examples/Utils/b3Clock.h](examples/Utils/b3Clock.h)
- [examples/Utils/b3ReferenceFrameHelper.hpp](examples/Utils/b3ReferenceFrameHelper.hpp)
- [examples/pybullet/examples/createMultiBodyBatch.py](examples/pybullet/examples/createMultiBodyBatch.py)
- [examples/pybullet/examples/humanoidMotionCapture.py](examples/pybullet/examples/humanoidMotionCapture.py)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index)
- [examples/pybullet/gym/pybullet_data/plane100.urdf](examples/pybullet/gym/pybullet_data/plane100.urdf)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py](examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py](examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)
- [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py)
- [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py](examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py](examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py)
- [examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py)
- [examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py)
- [examples/pybullet/gym/pybullet_envs/robot_pendula.py](examples/pybullet/gym/pybullet_envs/robot_pendula.py)
- [examples/pybullet/gym/pybullet_envs/scene_abstract.py](examples/pybullet/gym/pybullet_envs/scene_abstract.py)
- [examples/pybullet/gym/pybullet_envs/scene_stadium.py](examples/pybullet/gym/pybullet_envs/scene_stadium.py)

</details>



This page provides a high-level overview of advanced examples and specialized applications built using the Bullet Physics library. These examples showcase Bullet's capabilities beyond core physics simulation, focusing on robotics learning environments, deep motion imitation, evolutionary robotics, and GPU-accelerated physics. Each subsection highlights major features and relates them to key components of Bullet, pointing to detailed child pages for further exploration.

---

## Overview

Bullet Physics supports a collection of advanced example applications that leverage various aspects of the engine for research and development purposes. These include:

- Robotics and reinforcement learning environments using OpenAI Gym integration
- DeepMimic motion capture imitation and learning frameworks
- Evolutionary robotics with neural network controlled walkers
- Experimental OpenCL GPU accelerated collision and dynamics pipelines

These examples combine physics, control, machine learning, and parallel computing to demonstrate sophisticated simulation scenarios facilitated by Bullet's modular architecture.

```mermaid
graph TB
    subgraph "Bullet Core Libraries"
        BulletDynamics["BulletDynamics"]
        BulletCollision["BulletCollision"]
        LinearMath["LinearMath"]
    end

    subgraph "Advanced Applications"
        GymEnvs["Gym Environments & RL"]
        DeepMimic["DeepMimic Motion Imitation"]
        EvoRobotics["Evolutionary Robotics (NN3DWalkers)"]
        OpenCLGPU["OpenCL GPU Acceleration"]
    end

    BulletDynamics & BulletCollision & LinearMath --> GymEnvs
    BulletDynamics & BulletCollision & LinearMath --> DeepMimic
    BulletDynamics & BulletCollision & LinearMath --> EvoRobotics
    BulletDynamics & BulletCollision & LinearMath --> OpenCLGPU
```

Sources: [examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp), [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py), [examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)

---

## 7.1 Evolutionary Robotics Example

The **Evolutionary Robotics Example** is implemented in the `NN3DWalkers` demo, which simulates a population of 3D legged robots controlled by evolutionary neural networks. This example demonstrates how machine learning via evolutionary algorithms can be integrated with physics-based simulation to evolve robust locomotion behaviors.

- **Core Simulation:** The walker physical structure consists of a root body and six legs, each with two segments connected by hinge joints. The walkers are simulated in a standard Bullet dynamics world.
- **Neural Controller:** Each walker is controlled by a very simple neural network defined as a matrix of sensory-motor weights connecting touch sensor inputs on body parts to motor output commands for joints. The motor activation applies torque based on weighted sensor signals passed through a tanh-based activation function.
- **Evolutionary Algorithm:** The system uses an evolutionary cycle of evaluation (measuring distance traveled), selection (reaping worst performers), crossover (breeding new walkers from elites), and mutation (introducing random variations). This loop repeats over generations to improve walking performance.
- **Time Warp Integration:** The example leverages a time-warp base class to efficiently update and evaluate many walkers simultaneously, integrated with multithreading support and a timing utility (`b3Clock`) for precise control.

For complete architectural and implementation details, see the child page [Evolutionary Robotics Example](#7.1).

```mermaid
graph TB
    NN3DWalkersExample["NN3DWalkersExample"]
    NNWalker["NNWalker (Robot Body & Joints)"]
    NeuralNetwork["Sensory-Motor Neural Network"]
    EvolutionaryLoop["Evolutionary Cycle"]
    b3Clock["b3Clock Timing Utility"]
    TimeWarpBase["NN3DWalkersTimeWarpBase"]
    
    NN3DWalkersExample --> NNWalker
    NN3DWalkersExample --> TimeWarpBase
    NN3DWalkersExample --> EvolutionaryLoop
    NN3DWalkersExample --> b3Clock
    NNWalker --> NeuralNetwork
    EvolutionaryLoop --> NNWalker
```

Sources: [examples/Evolution/NN3DWalkers.cpp:104-185](examples/Evolution/NN3DWalkers.cpp), [examples/Evolution/NN3DWalkers.cpp:189-536](examples/Evolution/NN3DWalkers.cpp), [examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)

---

## 7.2 Gym Environments and Reinforcement Learning

The codebase includes a comprehensive set of OpenAI Gym-compatible physics environments implemented in Python under `pybullet_envs`. These environments enable reinforcement learning (RL) research directly on physics simulations powered by Bullet.

- **Environment Bases:** Core environment classes (`MJCFBaseBulletEnv`, `WalkerBaseBulletEnv`) set up Bullet simulation contexts initializing robot models, the ground plane, and physics parameters.
- **Robot Models:** Various robot locomotors and manipulators with URDF or MJCF formats are wrapped as gym-compatible agents, including Ant, Humanoid, HalfCheetah, Minitaur quadrupeds, and Kuka robotic arms.
- **Locomotion Tasks:** The environments simulate complex locomotion and manipulation tasks with physics dynamics, collision, and sensor feedback, designed for training RL algorithms.
- **DeepMimic Integration:** Specialized environments for DeepMimic-style motion imitation are also included, supporting motion capture based character control.
- **Training Scripts:** Implementations of PPO and integration with external stable-baselines libraries provide training utilities for RL agents on Bullet simulations.

For detailed coverage of environment architecture, robot base classes, locomotion tasks, and training workflows, see the child page [Gym Environments and Reinforcement Learning](#7.2).

```mermaid
graph TB
    MJCFBaseEnv["MJCFBaseBulletEnv (env_bases.py)"]
    WalkerBaseEnv["WalkerBaseBulletEnv (gym_locomotion_envs.py)"]
    RobotBases["Robot Base Classes (robot_bases.py)"]
    Locomotors["Robot Locomotion Classes (robot_locomotors.py)"]
    DeepMimicEnv["DeepMimic Environments (deep_mimic)"]
    PPOTraining["PPO & Stable Baselines Scripts"]
    
    MJCFBaseEnv --> WalkerBaseEnv
    WalkerBaseEnv --> Locomotors
    Locomotors --> RobotBases
    WalkerBaseEnv --> DeepMimicEnv
    DeepMimicEnv --> PPOTraining
```

Sources: [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py), [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py), [examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py), [examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)

---

## 7.3 Robotics Learning and Inverse Kinematics

Bullet also provides advanced robotics learning examples illustrating inverse kinematics (IK) and grasping capabilities:

- **Robotic Grasping Tasks:** Example simulations such as GripperGrasp, KukaGrasp, and R2D2Grasp demonstrate control of robotic hands and manipulators for object grasping and manipulation.
- **IK Utilities:** The `IKTrajectoryHelper` facilitates building IK trajectories, while the `BussIK` solver implements Jacobian-based inverse kinematics methods for articulated robots.
- **Inverse Dynamics:** The `btMultiBodyTree` module provides an inverse dynamics solution using the Recursive Newton-Euler Algorithm (RNEA), enabling dynamic control and motion planning of multibody robots.

These robotics learning components offer physics-aware IK and dynamic control support for developing robotics algorithms integrated tightly with Bullet's physics simulation.

For full technical details on the robotics learning examples, IK solvers, and inverse dynamics modules, see the child page [Robotics Learning and Inverse Kinematics](#7.3).

```mermaid
graph TB
    RoboticExamples["GripperGrasp / KukaGrasp / R2D2Grasp Examples"]
    IKTrajectoryHelper["IKTrajectoryHelper Utility"]
    BussIKSolver["BussIK Jacobian IK Solver"]
    InverseDynamicsModule["btMultiBodyTree & RNEA Inverse Dynamics"]
    
    RoboticExamples --> IKTrajectoryHelper
    IKTrajectoryHelper --> BussIKSolver
    BussIKSolver --> InverseDynamicsModule
```

---

## 7.4 OpenCL GPU Acceleration

Bullet contains an experimental OpenCL backend designed to accelerate collision detection and rigid body dynamics using GPU compute:

- **GPU Physics Pipeline:** The `b3GpuRigidBodyPipeline` manages broadphase and narrowphase contact detection on the GPU.
- **Broadphase Acceleration:** Implements GPU-accelerated Sweep and Prune (SAP), parallel linear Bounding Volume Hierarchies (BVH), and spatial grid broadphase algorithms.
- **Narrowphase Contacts:** Uses a GPU implementation of the Separating Axis Theorem (SAT) solver for convex hull contact generation.
- **GPU Constraint Solvers:** Includes Projected Gauss-Seidel (PGS) and Jacobi iterative solvers executing in parallel on the GPU.
- **Dynamic Loader:** Uses the `clew` library for runtime OpenCL runtime and kernel loading.

This pipeline aims to leverage GPU parallelism for improved performance in collision and dynamics simulation, experimental and subject to ongoing development.

For an in-depth description and code pointers, see the child page [OpenCL GPU Acceleration](#7.4).

```mermaid
graph TB
    b3GpuRigidBodyPipeline["b3GpuRigidBodyPipeline"]
    GPUBroadphase["GPU Broadphase (SAP, pBVH, Grid)"]
    GPUNarrowphase["GPU Narrowphase (SAT Contacts)"]
    GPUSolvers["GPU Solvers (PGS, Jacobi)"]
    ClewLoader["clew Dynamic Loader"]
    
    b3GpuRigidBodyPipeline --> GPUBroadphase
    b3GpuRigidBodyPipeline --> GPUNarrowphase
    b3GpuRigidBodyPipeline --> GPUSolvers
    b3GpuRigidBodyPipeline --> ClewLoader
```

---

## Summary and Links to Child Pages

The advanced examples and applications provided by Bullet Physics illustrate powerful integrations of the physics engine with robotics, machine learning, and GPU acceleration technologies. Each area combines Bullet's core simulation features with domain-specific algorithms and utilities.

| Sub-Topic                                | Description                                                                                                        | Link         |
|-----------------------------------------|--------------------------------------------------------------------------------------------------------------------|--------------|
| Evolutionary Robotics Example            | Simulation of neural network controlled walkers using an evolutionary genetic algorithm and multithreading.       | [Evolutionary Robotics Example](#7.1)  |
| Gym Environments and Reinforcement Learning | OpenAI Gym wrappers for Bullet with rich robot locomotion and manipulation environments, including DeepMimic.      | [Gym Environments and Reinforcement Learning](#7.2)  |
| Robotics Learning and Inverse Kinematics | Robotic grasping examples combined with Jacobian-based IK solvers and inverse dynamics computations.                | [Robotics Learning and Inverse Kinematics](#7.3)  |
| OpenCL GPU Acceleration                   | Experimental GPU-accelerated collision and dynamics pipeline using OpenCL for computation efficiency.               | [OpenCL GPU Acceleration](#7.4)  |

These child pages offer detailed explanations, code walkthroughs, and usage guidelines for each advanced application area.

---

# Child Pages Reference

### 7.1 Evolutionary Robotics Example
Covers the `NN3DWalkers` example demonstrating evolutionary neural network robots, neural control of 3D walkers, and the multithreaded time warp simulation base.

### 7.2 Gym Environments and Reinforcement Learning
Describes the pybullet_envs OpenAI Gym integration, robot base classes, locomotion environments like Ant and Humanoid, DeepMimic motion imitation, and RL training scripts using PPO and stable-baselines.

### 7.3 Robotics Learning and Inverse Kinematics
Explains robotics grasping examples with grippers and Kuka robots, Jacobian-based inverse kinematics (`BussIK`), trajectory building helpers (`IKTrajectoryHelper`), and the inverse dynamics module (`btMultiBodyTree` with RNEA).

### 7.4 OpenCL GPU Acceleration
Details the experimental GPU physics pipeline enabling broadphase and narrowphase collision detection and solver stages on OpenCL-capable GPUs, including associated pipeline components.

---

Sources:  
[examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp)  
[examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py)  
[examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py)  
[examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py)  
[examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py)  
[examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py)  
[examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)  
[examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)  
[examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)

---

# Page: Evolutionary Robotics Example

# Evolutionary Robotics Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CommonInterfaces/CommonParameterInterface.h](examples/CommonInterfaces/CommonParameterInterface.h)
- [examples/DynamicControlDemo/MotorDemo.cpp](examples/DynamicControlDemo/MotorDemo.cpp)
- [examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp)
- [examples/Evolution/NN3DWalkers.h](examples/Evolution/NN3DWalkers.h)
- [examples/Evolution/NN3DWalkersTimeWarpBase.h](examples/Evolution/NN3DWalkersTimeWarpBase.h)
- [examples/ExampleBrowser/GL_ShapeDrawer.cpp](examples/ExampleBrowser/GL_ShapeDrawer.cpp)
- [examples/ExampleBrowser/GL_ShapeDrawer.h](examples/ExampleBrowser/GL_ShapeDrawer.h)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h)
- [examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp](examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp)
- [examples/ExtendedTutorials/InclinedPlane.cpp](examples/ExtendedTutorials/InclinedPlane.cpp)
- [examples/ExtendedTutorials/MultiPendulum.cpp](examples/ExtendedTutorials/MultiPendulum.cpp)
- [examples/ExtendedTutorials/NewtonsCradle.cpp](examples/ExtendedTutorials/NewtonsCradle.cpp)
- [examples/ExtendedTutorials/NewtonsRopeCradle.cpp](examples/ExtendedTutorials/NewtonsRopeCradle.cpp)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp](examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.h](examples/MultiThreadedDemo/CommonRigidBodyMTBase.h)
- [examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)
- [examples/ThirdPartyLibs/Gwen/BaseRender.cpp](examples/ThirdPartyLibs/Gwen/BaseRender.cpp)
- [examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp](examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp)
- [examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)
- [examples/Utils/b3Clock.h](examples/Utils/b3Clock.h)
- [examples/Utils/b3ReferenceFrameHelper.hpp](examples/Utils/b3ReferenceFrameHelper.hpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h)
- [src/LinearMath/btConvexHullComputer.cpp](src/LinearMath/btConvexHullComputer.cpp)
- [src/LinearMath/btConvexHullComputer.h](src/LinearMath/btConvexHullComputer.h)
- [src/LinearMath/btQuickprof.cpp](src/LinearMath/btQuickprof.cpp)
- [src/LinearMath/btQuickprof.h](src/LinearMath/btQuickprof.h)
- [src/LinearMath/btThreads.cpp](src/LinearMath/btThreads.cpp)
- [src/LinearMath/btThreads.h](src/LinearMath/btThreads.h)

</details>



This page covers the **Evolutionary Neural Network Walker (NN3DWalkers)** example, illustrating how to simulate and evolve walking behaviors for hexapod robots within Bullet Physics. The example integrates neural networks controlling joint motors, evolutionary algorithms evolving control parameters, and physics simulation running in a time-warped, multi-threaded environment. Additionally, it explains the use of the b3Clock utility for accurate timing.

---

## Purpose and Scope

The example demonstrates how evolutionary algorithms can optimize neural network controllers for walking robots in a physics simulation. It uses a population of hexapod walkers, each controlled by a direct sensory-motor neural network, evaluated in parallel, and evolved to improve their locomotion over generations.

This document details:

- Physics and neural network setup for the hexapod walkers
- The time warp simulation base for accelerated physics stepping
- Multi-threaded simulation infrastructure from the common base class
- The b3Clock utility for timing measurements
- Data flow and key functions driving the evolutionary process

---

## System Overview

The system evolves a population of six-legged robots in simulated physics. Each walker has:

- A physical hexapod body (13 rigid parts, 12 joints)
- Binary touch sensors on body parts for sensory input
- Neural network weights linking sensors to joint motors controlling gait

The walking ability of each robot is evaluated by simulating forward steps and measuring distance traveled. An evolutionary algorithm periodically selects, mutates, crosses over, and generates new walkers to form successive generations.

Simulations run at configurable accelerated speeds (time warp), with many walkers evaluated in parallel threads for efficiency.

```mermaid
flowchart TD
    subgraph "Evolutionary Loop"
        InitPop["Initialize Population<br/>(random weights)"] --> Evaluate["Evaluate Walkers<br/>(Physics Sim + Neural Control)"]
        Evaluate --> Rate["Rate Walkers<br/>(Distance Fitness)"]
        Rate --> Reap["Reap Worst Performers"]
        Reap --> Sow["Sow Next Generation"]
        Sow --> Evaluate
    end

    subgraph "Physics Simulation"
        Bullet["Bullet Physics Engine"] --> Collision["Collision Detection"]
        Bullet --> TouchSensor["Touch Sensors"]
        Bullet --> JointControl["Joint Motor Control"]
    end

    Evaluate --- Bullet
    JointControl -.-> Evaluate
```

Sources: [examples/Evolution/NN3DWalkers.cpp:104-185](), [examples/Evolution/NN3DWalkers.cpp:1045-1110]()

---

## Core Classes and Architecture

The example is structured primarily around:

### 1. `NN3DWalkersTimeWarpBase`

- Provides the base simulation framework supporting time warping (accelerated physics stepping)
- Manages timing, stepping logic, and solver setup
- Implements basic parameter interface for GUI controls

### 2. `NN3DWalkersExample` (inherits `NN3DWalkersTimeWarpBase`)

- Main class managing the population and evolutionary process
- Holds walkers, runs update cycles, manages reaping and sowing of populations
- Responsible for evaluation scheduling and fitness rating

### 3. `NNWalker`

- Represents one hexapod robot instance
- Manages physics bodies, joints, and sensors for the walker
- Stores neural network sensory-motor weights
- Updates joint motors based on sensor inputs during evaluation

```mermaid
classDiagram
    class NN3DWalkersTimeWarpBase {
        +calculatePerformedSpeedup()
        +setupBasicParamInterface()
        -btScalar m_Time
    }
    
    class NN3DWalkersExample {
        -btAlignedObjectArray~NNWalker*~ m_walkersInPopulation
        -TimeSeriesCanvas* m_timeSeriesCanvas
        -int m_evaluationsQty
        -btScalar m_motorStrength
        +initPhysics()
        +update(btScalar timeSinceLastTick)
        +updateEvaluations(btScalar timeSinceLastTick)
        +rateEvaluations()
        +reap()
        +sow()
        +crossover(NNWalker*, NNWalker*, NNWalker*)
        +mutate(NNWalker*, btScalar)
    }
    
    class NNWalker {
        -btRigidBody* m_bodies[BODYPART_COUNT]
        -btCollisionShape* m_shapes[BODYPART_COUNT]
        -btTypedConstraint* m_joints[JOINT_COUNT]
        -bool m_touchSensors[BODYPART_COUNT]
        -btScalar m_sensoryMotorWeights[BODYPART_COUNT*JOINT_COUNT]
        -bool m_inEvaluation
        -btScalar m_evaluationTime
        -btVector3 m_startPosition
        +randomizeSensoryMotorWeights()
        +setTouchSensor(void*)
        +clearTouchSensors()
        +getDistanceFitness() const
        +addToWorld()
        +removeFromWorld()
    }
    
    NN3DWalkersTimeWarpBase <|-- NN3DWalkersExample
    NN3DWalkersExample *-- NNWalker : manages
```

Sources: [examples/Evolution/NN3DWalkers.cpp:104-185](), [examples/Evolution/NN3DWalkers.cpp:189-536](), [examples/Evolution/NN3DWalkersTimeWarpBase.h:16-580]()

---

## Walker Physics Model

Each `NNWalker` is a hexapod robot consisting of:

- **Body parts:**
  - 1 root central body (capsule shape)
  - 6 legs, each with:
    - A thigh (capsule)
    - A shin/foreleg (capsule)

- **Joints:**
  - 6 hip joints connect root body to thighs
  - 6 knee joints connect thighs to shins
  - All joints are hinge constraints with angle limits and motors

- **Touch Sensors:**
  - Each body part can register collisions
  - Sensors provide binary input to the neural network for motor control

This results in:

| Parameter          | Value               |
|--------------------|---------------------|
| Number of Legs     | 6                   |
| Body Parts Count   | 13 (1 + 2×6)        |
| Joint Count       | 12 (BodyParts - 1)  |

```mermaid
graph TD
    RootBody["Root Body (Capsule)"] --- HipJoint1["Hip Joint 1"]
    RootBody --- HipJoint2["Hip Joint 2"]
    RootBody --- HipJoint3["Hip Joint 3"]
    RootBody --- HipJoint4["Hip Joint 4"]
    RootBody --- HipJoint5["Hip Joint 5"]
    RootBody --- HipJoint6["Hip Joint 6"]
    
    HipJoint1 --- Thigh1["Thigh 1 (Capsule)"]
    Thigh1 --- KneeJoint1["Knee Joint 1"]
    KneeJoint1 --- Shin1["Shin 1 (Capsule)"]
    
    HipJoint2 --- Thigh2["Thigh 2 (Capsule)"]
    Thigh2 --- KneeJoint2["Knee Joint 2"]
    KneeJoint2 --- Shin2["Shin 2 (Capsule)"]
    
    HipJoint3 --- Thigh3["Thigh 3 (Capsule)"]
    Thigh3 --- KneeJoint3["Knee Joint 3"]
    KneeJoint3 --- Shin3["Shin 3 (Capsule)"]
    
    HipJoint4 --- Thigh4["Thigh 4 (Capsule)"]
    Thigh4 --- KneeJoint4["Knee Joint 4"]
    KneeJoint4 --- Shin4["Shin 4 (Capsule)"]
    
    HipJoint5 --- Thigh5["Thigh 5 (Capsule)"]
    Thigh5 --- KneeJoint5["Knee Joint 5"]
    KneeJoint5 --- Shin5["Shin 5 (Capsule)"]
    
    HipJoint6 --- Thigh6["Thigh 6 (Capsule)"]
    Thigh6 --- KneeJoint6["Knee Joint 6"]
    KneeJoint6 --- Shin6["Shin 6 (Capsule)"]
```

Sources: [examples/Evolution/NN3DWalkers.cpp:40-46](), [examples/Evolution/NN3DWalkers.cpp:234-356]()

---

## Neural Network Controller Architecture

The walker uses a simple **fully connected feed-forward sensory-motor neural network**:

- **Inputs:** Touch sensors from each body part (binary: collision detected or not), total of `BODYPART_COUNT` sensors.
- **Outputs:** Target motor angles for each joint, total of `JOINT_COUNT` outputs.
- **Weights:** The network weights are stored as a flat array with length `BODYPART_COUNT * JOINT_COUNT` (indexed as `[sensor][motor]`).
- **Activation:** Each motor output is computed as a weighted sum of sensory inputs followed by hyperbolic tangent activation (`tanh`).
- **Motor Control:** The activated output maps to target angles within joint limits and drives the hinge motor.

```mermaid
graph LR
    subgraph "Neural Input"
        TS0["Touch Sensor 0"]
        TS1["Touch Sensor 1"]
        TS2["Touch Sensor 2"]
        TS...["..."]
        TS12["Touch Sensor 12"]
    end
    subgraph "Neural Network Weights"
        W["Weight matrix<br/>(m_sensoryMotorWeights)"]
    end
    subgraph "Neural Output"
        Output0["Motor Target 0"]
        Output1["Motor Target 1"]
        Output...["..."]
        Output11["Motor Target 11"]
    end

    TS0 --> W
    TS1 --> W
    TS2 --> W
    TS12 --> W

    W --> Output0
    W --> Output1
    W --> Output11
```

**Pseudocode for motor target update:**

```cpp
for (int motor = 0; motor < JOINT_COUNT; motor++) {
    btScalar activation = 0;
    for (int sensor = 0; sensor < BODYPART_COUNT; sensor++) {
        activation += m_sensoryMotorWeights[sensor + motor * BODYPART_COUNT] * m_touchSensors[sensor];
    }
    // Normalize activation with tanh to [-1,1]
    activation = btTanH(activation);
    // Map activation to joint limit range [lower, upper]
    btScalar targetAngle = joint->getLowerLimit() + (activation + 1.0) * 0.5 * (joint->getUpperLimit() - joint->getLowerLimit());
    
    // Set motor target in physics engine
    joint->setMotorTarget(targetAngle, motorStrength);
}
```

Sources: [examples/Evolution/NN3DWalkers.cpp:198-199](), [examples/Evolution/NN3DWalkers.cpp:995-1043]()

---

## Evolutionary Algorithm Detail

Evolution improves walker performance via generations, by evolving neural network weights.

### Evolution Workflow:

1. **Initialization:** Generate `NUM_WALKERS` walkers with randomized sensory-motor weights.
2. **Evaluation:** Simulate each walker for `EVALUATION_TIME` seconds; measure distance fitness.
3. **Rating:** Compute fitness scores ranking walkers.
4. **Reaping:** Remove the worst `REAP_QTY * NUM_WALKERS` walkers.
5. **Sowing:** Generate new walkers for the next generation:
   - **Elitism:** Pass best `SOW_ELITE_QTY` fraction unchanged.
   - **Crossover:** Create `SOW_CROSSOVER_QTY` fraction by combining two elite parents’ weights.
   - **Mutation:** Create `SOW_MUTATION_QTY` fraction by mutating elite walkers with some mutation rate.
   - **Random Generation:** Remaining fraction randomly initialized.

```mermaid
flowchart TD
    Init["Initialize Population (random weights)"] --> Eval["Evaluate Population (simulation)"]
    Eval --> Rate["Rate Fitness (distance)"]
    Rate --> Sort["Sort Walkers by Fitness"]
    Sort --> Reap["Reap Low Performers"]
    Reap --> Sow["Sow New Generation"]
    
    subgraph ReproductionMethods
        Elite["Elite: Keep best"]
        Crossover["Crossover parents"]
        Mutation["Mutation of elites"]
        Random["Random new"]
    end

    Sow --> Elite
    Sow --> Crossover
    Sow --> Mutation
    Sow --> Random

    Elite --> Eval
    Crossover --> Eval
    Mutation --> Eval
    Random --> Eval
```

### Parameters controlling evolution:

| Parameter             | Explanation                               | Default      |
|-----------------------|-------------------------------------------|--------------|
| `NUM_WALKERS`         | Total population size                      | 50           |
| `EVALUATION_TIME`     | Duration to evaluate each walker (seconds)| 10           |
| `REAP_QTY`            | Fraction to discard each generation        | 0.3 (30%)    |
| `SOW_ELITE_QTY`       | Fraction to keep unchanged (elitism)       | 0.2 (20%)    |
| `SOW_CROSSOVER_QTY`   | Fraction created by crossover               | 0.2 (20%)    |
| `SOW_MUTATION_QTY`    | Fraction generated by mutation              | 0.5 (50%)    |
| `MUTATION_RATE`       | Probability of mutation per weight          | 0.5          |

Sources: [examples/Evolution/NN3DWalkers.cpp:65-90](), [examples/Evolution/NN3DWalkers.cpp:832-949]()

### Crossover Function (weight mix):

```cpp
void crossover(NNWalker* mother, NNWalker* father, NNWalker* offspring) {
    for (int i = 0; i < BODYPART_COUNT * JOINT_COUNT; i++) {
        if (rand() / RAND_MAX >= 0.5f) {
            offspring->getSensoryMotorWeights()[i] = mother->getSensoryMotorWeights()[i];
        } else {
            offspring->getSensoryMotorWeights()[i] = father->getSensoryMotorWeights()[i];
        }
    }
}
```

### Mutation Function (random perturbation):

```cpp
void mutate(NNWalker* mutant, btScalar mutationRate) {
    for (int i = 0; i < BODYPART_COUNT * JOINT_COUNT; i++) {
        if (rand() / RAND_MAX >= mutationRate) {
            mutant->getSensoryMotorWeights()[i] = (rand() / RAND_MAX) * 2.0f - 1.0f;
        }
    }
}
```

---

## Simulation and Evaluation Cycle

### Parallel Evaluations

Many walkers are evaluated **in parallel** using a parameter `gParallelEvaluations` (default: 10), allowing multiple walkers to be simulated simultaneously. This achieves computational efficiency on multicore systems.

### Evaluation Steps

- Place `gParallelEvaluations` walkers in the world, spaced apart
- Run physics simulation for each for `EVALUATION_TIME` seconds
- Periodically update neural net and joint motors for each walker
- Record distance traveled (fitness)
- Proceed to next batch until all `NUM_WALKERS` have been evaluated
- Apply evolutionary operators to produce next generation

```mermaid
sequenceDiagram
    participant Sim as Physics Simulator
    participant Walkers as NNWalkers
    participant Controller as Neural Network Controller
    participant EA as Evolutionary Algorithm

    loop Simulation Step
        Sim->>Walkers: Step World
        Walkers->>Controller: Update Sensors and Motors
        Controller->>Walkers: Set Desired Motor Angles
        Walkers->>Sim: Apply Joint Motors
    end

    EA->>Walkers: Schedule Evaluations in Batches
    Walkers->>EA: Report Fitness Scores
    EA->>EA: Rate, Reap, Sow New Generation
```

Sources: [examples/Evolution/NN3DWalkers.cpp:1045-1085](), [examples/Evolution/NN3DWalkers.cpp:47]()

---

## Time Warp Base

The example inherits from `NN3DWalkersTimeWarpBase`, a specialized demo base implementing **time warping**:

- Allows running the physics simulation at speeds much faster than real-time for accelerated evolution
- Provides simulation speed controls and multiple stepping modes
- Synchronizes internal timing and steps with configured time multiplier

**Simulation speed presets:**

| Speed Name        | Multiplier  |
|-------------------|--------------|
| PAUSE             | 0            |
| QUARTER_SPEED     | 0.25         |
| HALF_SPEED        | 0.5          |
| NORMAL_SPEED      | 1            |
| DOUBLE_SPEED      | 2            |
| QUADRUPLE_SPEED   | 4            |
| DECUPLE_SPEED     | 10           |
| CENTUPLE_SPEED    | 100          |
| QUINCENTUPLE_SPEED| 500          |
| MILLITUPLE_SPEED  | 1000         |

This enables running hundreds or thousands of simulated seconds per real second.

Sources: [examples/Evolution/NN3DWalkersTimeWarpBase.h:39-56](), [examples/Evolution/NN3DWalkers.cpp:966-972]()

---

## Multi-threaded Demo Infrastructure

The example uses the multithreaded demo base, from which it inherits features:

- Custom parallel task scheduler (via `btITaskScheduler`) for multithreading
- Thread-safe dynamics world (`btDiscreteDynamicsWorldMt`)
- Parallel collision dispatch and constraint solving
- Thread-indexed profiling and synchronization utilities

This infrastructure enables simultaneous physics stepping of multiple walkers, which is essential for population-based evolutionary evaluation.

![MultiThreadedDemo class hierarchy overview](mermaid)
```mermaid
classDiagram
    class CommonRigidBodyMTBase {
        +initPhysics()
        +stepSimulation(float deltaTime)
        +resetCamera()
    }

    class NN3DWalkersTimeWarpBase {
        +calculatePerformedSpeedup()
        +setupBasicParamInterface()
    }

    class NN3DWalkersExample {
        +initPhysics()
        +update(btScalar)
    }

    CommonRigidBodyMTBase <|-- NN3DWalkersTimeWarpBase
    NN3DWalkersTimeWarpBase <|-- NN3DWalkersExample
```
Sources: [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp:1-180](), [examples/Evolution/NN3DWalkers.cpp:104-185](), [examples/Evolution/NN3DWalkersTimeWarpBase.h:16-580]()

---

## b3Clock Utility

`b3Clock` is a high-resolution portable timer utility used for profiling and time measurements inside the example (and more broadly in Bullet examples).

Features:

- Cross-platform support for Windows, Linux, OSX, PlayStation Cell, etc.
- Returns time in milliseconds, microseconds, nanoseconds, and seconds
- Uses platform native high-resolution timers (`QueryPerformanceCounter` on Windows, `gettimeofday` on POSIX, `mach_absolute_time` on OSX)
- Supports clock resets for zeroing reference time

Basic Usage:

```cpp
b3Clock clock;
clock.reset();
unsigned long elapsedMs = clock.getTimeMilliseconds();
// Use elapsedMs for timing update steps or evaluating performance
```

Sources: [examples/Utils/b3Clock.cpp:1-216]()

---

## Summary of Data Flow and Key Functions

```mermaid
flowchart LR
    InitPop["NN3DWalkersExample::initPhysics()"] --> CreateWalkers["spawnWalker() x NUM_WALKERS"]
    CreateWalkers --> SimSetup["Initialize Physics World"]
    SimSetup --> StartEval["scheduleEvaluations()"]

    StartEval -->|Per time step| UpdateSim["update()"]
    UpdateSim --> UpdateEvals["updateEvaluations()"]

    UpdateEvals -->|Run neural net & motors| NNControl["NNWalker (neural network)"]
    NNControl -->|Set joint motor target| PhysicsSim["Bullet Physics Simulation"]

    PhysicsSim -->|Detect ground contact| TouchSensors["updateTouchSensors()"]
    TouchSensors --> NNControl

    UpdateEvals -->|After EVALUATION_TIME| Rate["rateEvaluations()"]
    Rate -->|Sort walkers by fitness| Reap["reap()"]
    Reap --> Sow["sow()"]
    Sow --> Crossover["crossover()"]
    Sow --> Mutate["mutate()"]

    Sow --> StartEval
```

Key Function Summaries:

| Function                      | Role                                                             | Location & Lines           |
|-------------------------------|-----------------------------------------------------------------|---------------------------|
| `NN3DWalkersExample::initPhysics`    | Initializes world, creates walkers                              | examples/Evolution/NN3DWalkers.cpp:137-165 |
| `NN3DWalkersExample::spawnWalker`    | Creates bodies and joints for one walker                        | examples/Evolution/NN3DWalkers.cpp:140-203 |
| `NN3DWalkersExample::update`          | Step demo every frame                                           | examples/Evolution/NN3DWalkers.cpp:1050-1085 |
| `NN3DWalkersExample::updateEvaluations` | Updates neural control and physics for active walkers          | examples/Evolution/NN3DWalkers.cpp:1057-1082 |
| `NNWalker::randomizeSensoryMotorWeights` | Randomize all neural weights                                   | examples/Evolution/NN3DWalkers.cpp:222-232 |
| `NN3DWalkersExample::reap`             | Removes worst walkers by fitness                               | examples/Evolution/NN3DWalkers.cpp:909-934  |
| `NN3DWalkersExample::sow`              | Creates new walkers by elitism, crossover, mutation           | examples/Evolution/NN3DWalkers.cpp:935-959  |
| `NN3DWalkersExample::crossover`        | Cross parents weights to produce a child                       | examples/Evolution/NN3DWalkers.cpp:964-972  |
| `NN3DWalkersExample::mutate`           | Applies mutation to weights with given rate                   | examples/Evolution/NN3DWalkers.cpp:973-982  |

Sources: [examples/Evolution/NN3DWalkers.cpp:104-185](), [examples/Evolution/NN3DWalkers.cpp:900-982]()

---

## Visualization and Monitoring

The example provides visualization features to help observe evolutionary progress:

- **3D Rendering**: Walkers and environment rendered with debugging overlays
- **Touch Sensor Feedback**: Sensor states visualized by colors or indicators (via debug draw)
- **Distance Markings**: Ground plane concentric circles visualizing traveled distance
- **Time Series Canvas**: Graphing walker fitness over time

Partial code illustrating distance markings drawing:

```cpp
void NN3DWalkersExample::drawMarkings() {
    // Draw walker performance texts
    for (int i=0; i<NUM_WALKERS; i++) {
        if (m_walkersInPopulation[i]->isInEvaluation()) {
            btVector3 pos = m_walkersInPopulation[i]->getPosition();
            char buf[20];
            sprintf(buf, "%.2f m", btSqrt(m_walkersInPopulation[i]->getDistanceFitness()));
            m_guiHelper->drawText3D(buf, pos.x(), pos.y()+1, pos.z(), 1);
        }
    }
    // Draw concentric walking distance circles on ground
    for (int i=2; i<50; i+=2) {
        m_dynamicsWorld->getDebugDrawer()->drawArc(btVector3(0,0,0), btVector3(0,1,0),
            btVector3(1,0,0), btScalar(i), btScalar(i), 0, SIMD_2_PI, btVector3(10*i,0,0), false);
    }
}
```

Sources: [examples/Evolution/NN3DWalkers.cpp:1085-1110]()

---

## Configuration and Parameters

The neural network walker demo exposes adjustable parameters through the GUI:

| Parameter                | Description                          | Default Value   |
|--------------------------|------------------------------------|-----------------|
| Motor update frequency   | Controls how often motors update   | 3 Hz            |
| Motor force              | Joint motor strength                | 0.05            |
| Root body radius         | Radius of central capsule           | 0.25            |
| Root body height         | Height of central capsule           | 0.1             |
| Leg radius               | Radius for thigh capsules           | 0.1             |
| Leg length               | Length of thigh capsules            | 0.45            |
| Foreleg radius           | Radius of shin capsules             | 0.08            |
| Foreleg length           | Length of shin capsules             | 0.75            |
| Parallel evaluations     | Number walkers evaluated at once   | 10              |

These parameters impact both simulation fidelity and optimization dynamics.

Sources: [examples/Evolution/NN3DWalkers.cpp:615-693]()

---

## Summary

The Evolutionary Robotics Example in Bullet Physics is a technical demonstration of combining:

- **Physics simulation** of articulated multi-body walker robots
- **Neural network control** mapping body touch sensors to joint motor signals
- **Evolutionary algorithms** evolving weights to optimize locomotion
- **Multi-threading** for parallel evaluation of populations
- **Time-warping** for accelerated physics simulation
- **Profiling and timing** utilities to manage simulation timing

It provides a modular, extensible foundation for experimental robotic learning and control research inside a fully featured physics engine.

---

# Appendix: References to Key Files

| File                                   | Role                                               |
|---------------------------------------|---------------------------------------------------|
| `examples/Evolution/NN3DWalkers.cpp`  | Main example simulation, walker and evolution code|
| `examples/Evolution/NN3DWalkersTimeWarpBase.h` | Time warp simulation base class                  |
| `examples/Utils/b3Clock.cpp`           | High-resolution timer utility                      |
| `examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp` | Multi-threaded demo infrastructure base         |

---

# Glossary of Important Code Entities

```mermaid
graph LR
  NN3DWalkersExample["Class NN3DWalkersExample"]
  NNWalker["Class NNWalker"]
  NN3DWalkersTimeWarpBase["Class NN3DWalkersTimeWarpBase"]
  TimeSeriesCanvas["Class TimeSeriesCanvas"]
  b3Clock["Class b3Clock"]
  BulletWorld["Bullet Physics World"]

  NN3DWalkersExample --> NNWalker : manages
  NN3DWalkersExample --> TimeSeriesCanvas : visualization
  NN3DWalkersExample --> NN3DWalkersTimeWarpBase : inherits
  NN3DWalkersExample --> BulletWorld : runs simulation in

  NNWalker --> BulletWorld : physics bodies + joints
  NNWalker --> "m_sensoryMotorWeights" : neural network weights
  NNWalker --> b3Clock : timing (during evaluation)

  b3Clock -.-> "Timer utility"

  subgraph Evolutionary Algorithm
    NN3DWalkersExample --> reap
    NN3DWalkersExample --> sow
    NN3DWalkersExample --> crossover
    NN3DWalkersExample --> mutate
  end
```

---

This completes the technical documentation for the Evolutionary Robotics Example (NN3DWalkers).

# References

- examples/Evolution/NN3DWalkers.cpp:1-1110
- examples/Evolution/NN3DWalkersTimeWarpBase.h:1-580
- examples/Utils/b3Clock.cpp:1-216
- examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp:1-180
- src/LinearMath/btQuickprof.cpp:1-300 (for timing concept reference)

Sources:  
[examples/Evolution/NN3DWalkers.cpp:1-1110](),  
[examples/Evolution/NN3DWalkersTimeWarpBase.h:1-580](),  
[examples/Utils/b3Clock.cpp:1-216](),  
[examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp:1-180]()

---

# Page: Gym Environments and Reinforcement Learning

# Gym Environments and Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/mjcf/humanoid_fixed.xml](data/mjcf/humanoid_fixed.xml)
- [data/stadium.sdf](data/stadium.sdf)
- [examples/CommonInterfaces/CommonCallbacks.h](examples/CommonInterfaces/CommonCallbacks.h)
- [examples/pybullet/examples/createMultiBodyBatch.py](examples/pybullet/examples/createMultiBodyBatch.py)
- [examples/pybullet/examples/humanoidMotionCapture.py](examples/pybullet/examples/humanoidMotionCapture.py)
- [examples/pybullet/examples/humanoid_knee_position_control.py](examples/pybullet/examples/humanoid_knee_position_control.py)
- [examples/pybullet/gym/pybullet_data/cube_no_rotation.urdf](examples/pybullet/gym/pybullet_data/cube_no_rotation.urdf)
- [examples/pybullet/gym/pybullet_data/data/motions/laikago_walk.txt](examples/pybullet/gym/pybullet_data/data/motions/laikago_walk.txt)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index)
- [examples/pybullet/gym/pybullet_data/humanoid/humanoid.urdf](examples/pybullet/gym/pybullet_data/humanoid/humanoid.urdf)
- [examples/pybullet/gym/pybullet_data/plane.urdf](examples/pybullet/gym/pybullet_data/plane.urdf)
- [examples/pybullet/gym/pybullet_data/plane100.urdf](examples/pybullet/gym/pybullet_data/plane100.urdf)
- [examples/pybullet/gym/pybullet_data/plane_transparent.mtl](examples/pybullet/gym/pybullet_data/plane_transparent.mtl)
- [examples/pybullet/gym/pybullet_data/plane_transparent.obj](examples/pybullet/gym/pybullet_data/plane_transparent.obj)
- [examples/pybullet/gym/pybullet_data/plane_transparent.urdf](examples/pybullet/gym/pybullet_data/plane_transparent.urdf)
- [examples/pybullet/gym/pybullet_envs/__init__.py](examples/pybullet/gym/pybullet_envs/__init__.py)
- [examples/pybullet/gym/pybullet_envs/agents/__init__.py](examples/pybullet/gym/pybullet_envs/agents/__init__.py)
- [examples/pybullet/gym/pybullet_envs/agents/configs.py](examples/pybullet/gym/pybullet_envs/agents/configs.py)
- [examples/pybullet/gym/pybullet_envs/agents/ppo/__init__.py](examples/pybullet/gym/pybullet_envs/agents/ppo/__init__.py)
- [examples/pybullet/gym/pybullet_envs/agents/tools/__init__.py](examples/pybullet/gym/pybullet_envs/agents/tools/__init__.py)
- [examples/pybullet/gym/pybullet_envs/agents/tools/attr_dict.py](examples/pybullet/gym/pybullet_envs/agents/tools/attr_dict.py)
- [examples/pybullet/gym/pybullet_envs/agents/train_ppo.py](examples/pybullet/gym/pybullet_envs/agents/train_ppo.py)
- [examples/pybullet/gym/pybullet_envs/agents/visualize_ppo.py](examples/pybullet/gym/pybullet_envs/agents/visualize_ppo.py)
- [examples/pybullet/gym/pybullet_envs/baselines/enjoy_kuka_diverse_object_grasping.py](examples/pybullet/gym/pybullet_envs/baselines/enjoy_kuka_diverse_object_grasping.py)
- [examples/pybullet/gym/pybullet_envs/bullet/cartpole_bullet.py](examples/pybullet/gym/pybullet_envs/bullet/cartpole_bullet.py)
- [examples/pybullet/gym/pybullet_envs/bullet/env_randomizer_base.py](examples/pybullet/gym/pybullet_envs/bullet/env_randomizer_base.py)
- [examples/pybullet/gym/pybullet_envs/bullet/kuka.py](examples/pybullet/gym/pybullet_envs/bullet/kuka.py)
- [examples/pybullet/gym/pybullet_envs/bullet/kukaCamGymEnv.py](examples/pybullet/gym/pybullet_envs/bullet/kukaCamGymEnv.py)
- [examples/pybullet/gym/pybullet_envs/bullet/kukaGymEnv.py](examples/pybullet/gym/pybullet_envs/bullet/kukaGymEnv.py)
- [examples/pybullet/gym/pybullet_envs/bullet/kuka_diverse_object_gym_env.py](examples/pybullet/gym/pybullet_envs/bullet/kuka_diverse_object_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/bullet/minitaur_duck_gym_env.py](examples/pybullet/gym/pybullet_envs/bullet/minitaur_duck_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/bullet/minitaur_env_randomizer.py](examples/pybullet/gym/pybullet_envs/bullet/minitaur_env_randomizer.py)
- [examples/pybullet/gym/pybullet_envs/bullet/minitaur_gym_env.py](examples/pybullet/gym/pybullet_envs/bullet/minitaur_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/bullet/racecar.py](examples/pybullet/gym/pybullet_envs/bullet/racecar.py)
- [examples/pybullet/gym/pybullet_envs/bullet/racecarGymEnv.py](examples/pybullet/gym/pybullet_envs/bullet/racecarGymEnv.py)
- [examples/pybullet/gym/pybullet_envs/bullet/racecarZEDGymEnv.py](examples/pybullet/gym/pybullet_envs/bullet/racecarZEDGymEnv.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py](examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/__init__.py](examples/pybullet/gym/pybullet_envs/deep_mimic/__init__.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_pose_interpolator.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_pose_interpolator.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/motion_capture_data.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/motion_capture_data.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/quadrupedPoseInterpolator.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/quadrupedPoseInterpolator.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/quadruped_stable_pd.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/quadruped_stable_pd.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/testLaikago.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/testLaikago.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/__init__.py](examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/__init__.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/deep_mimic_env.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/deepmimic_test.py](examples/pybullet/gym/pybullet_envs/deep_mimic/gym_env/deepmimic_test.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py](examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)
- [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py)
- [examples/pybullet/gym/pybullet_envs/examples/__init__.py](examples/pybullet/gym/pybullet_envs/examples/__init__.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_AntBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_AntBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HalfCheetahBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HalfCheetahBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HopperBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HopperBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HumanoidBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HumanoidBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HumanoidFlagrunHarderBulletEnv_v1_2017jul.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_HumanoidFlagrunHarderBulletEnv_v1_2017jul.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedDoublePendulumBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedDoublePendulumBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedPendulumBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedPendulumBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedPendulumSwingupBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_InvertedPendulumSwingupBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_Walker2DBulletEnv_v0_2017may.py](examples/pybullet/gym/pybullet_envs/examples/enjoy_TF_Walker2DBulletEnv_v0_2017may.py)
- [examples/pybullet/gym/pybullet_envs/examples/kukaGymEnvTest.py](examples/pybullet/gym/pybullet_envs/examples/kukaGymEnvTest.py)
- [examples/pybullet/gym/pybullet_envs/examples/kukaGymEnvTest2.py](examples/pybullet/gym/pybullet_envs/examples/kukaGymEnvTest2.py)
- [examples/pybullet/gym/pybullet_envs/examples/minitaur_gym_env_example.py](examples/pybullet/gym/pybullet_envs/examples/minitaur_gym_env_example.py)
- [examples/pybullet/gym/pybullet_envs/examples/racecarGymEnvTest.py](examples/pybullet/gym/pybullet_envs/examples/racecarGymEnvTest.py)
- [examples/pybullet/gym/pybullet_envs/examples/racecarZEDGymEnvTest.py](examples/pybullet/gym/pybullet_envs/examples/racecarZEDGymEnvTest.py)
- [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py](examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py](examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/__init__.py](examples/pybullet/gym/pybullet_envs/minitaur/__init__.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/__init__.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/__init__.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/env_randomizers/minitaur_alternating_legs_env_randomizer.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/env_randomizers/minitaur_alternating_legs_env_randomizer.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_alternating_legs_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_alternating_legs_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_alternating_legs_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_alternating_legs_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_ball_gym_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_ball_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_ball_gym_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_ball_gym_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_extended_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_extended_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_four_leg_stand_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_four_leg_stand_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_four_leg_stand_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_four_leg_stand_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_gym_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_gym_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_gym_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_logging.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_proto_dump_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_proto_dump_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_raibert_controller.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_raibert_controller.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_raibert_controller_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_raibert_controller_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_randomize_terrain_gym_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_randomize_terrain_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_reactive_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_reactive_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_reactive_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_reactive_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_stand_gym_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_stand_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_stand_gym_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_stand_gym_env_example.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_trotting_env.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_trotting_env.py)
- [examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_trotting_env_example.py](examples/pybullet/gym/pybullet_envs/minitaur/envs/minitaur_trotting_env_example.py)
- [examples/pybullet/gym/pybullet_envs/prediction/__init__.py](examples/pybullet/gym/pybullet_envs/prediction/__init__.py)
- [examples/pybullet/gym/pybullet_envs/prediction/boxstack_pybullet_sim.py](examples/pybullet/gym/pybullet_envs/prediction/boxstack_pybullet_sim.py)
- [examples/pybullet/gym/pybullet_envs/prediction/pybullet_sim_gym_env.py](examples/pybullet/gym/pybullet_envs/prediction/pybullet_sim_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/prediction/test_pybullet_sim_gym_env.py](examples/pybullet/gym/pybullet_envs/prediction/test_pybullet_sim_gym_env.py)
- [examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py)
- [examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py)
- [examples/pybullet/gym/pybullet_envs/robot_pendula.py](examples/pybullet/gym/pybullet_envs/robot_pendula.py)
- [examples/pybullet/gym/pybullet_envs/scene_abstract.py](examples/pybullet/gym/pybullet_envs/scene_abstract.py)
- [examples/pybullet/gym/pybullet_envs/scene_stadium.py](examples/pybullet/gym/pybullet_envs/scene_stadium.py)
- [examples/pybullet/gym/pybullet_envs/stable_baselines/__init__.py](examples/pybullet/gym/pybullet_envs/stable_baselines/__init__.py)
- [examples/pybullet/gym/pybullet_envs/stable_baselines/enjoy.py](examples/pybullet/gym/pybullet_envs/stable_baselines/enjoy.py)
- [examples/pybullet/gym/pybullet_envs/stable_baselines/train.py](examples/pybullet/gym/pybullet_envs/stable_baselines/train.py)
- [examples/pybullet/gym/pybullet_utils/pd_controller_stable.py](examples/pybullet/gym/pybullet_utils/pd_controller_stable.py)
- [examples/pybullet/tensorflow/humanoid_running.py](examples/pybullet/tensorflow/humanoid_running.py)
- [examples/pybullet/tensorflow/humanoid_running_vr_follow.py](examples/pybullet/tensorflow/humanoid_running_vr_follow.py)

</details>



The `pybullet_envs` package provides a suite of OpenAI Gym-compatible environments for reinforcement learning (RL) using the Bullet Physics engine. These environments cover a wide range of tasks including locomotion, manipulation, and motion imitation. By leveraging the `pybullet` Python bindings, these environments offer high-performance simulation with support for hardware-accelerated OpenGL rendering or headless EGL rendering for cluster training.

### Core Architecture and Base Classes

The integration is built upon a hierarchy of base classes that abstract the interaction between the OpenAI Gym API, the Bullet physics client, and the robot models.

#### Environment Bases
The primary environment base is `MJCFBaseBulletEnv`, which handles the lifecycle of a simulation episode, including client connection, scene creation, and rendering [examples/pybullet/gym/pybullet_envs/env_bases.py:16-40]().

*   **Connection Management**: The `reset()` method initializes a `bullet_client.BulletClient`. It supports both `GUI` mode for visualization and `DIRECT` mode for fast training [examples/pybullet/gym/pybullet_envs/env_bases.py:51-75]().
*   **Headless Rendering**: If the `PYBULLET_EGL` environment variable is set, the environment attempts to load the `eglRendererPlugin` for hardware-accelerated rendering without an X-server [examples/pybullet/gym/pybullet_envs/env_bases.py:61-72]().
*   **Camera Control**: A `Camera` utility class manages the debug visualizer's perspective, allowing the camera to follow the robot during an episode [examples/pybullet/gym/pybullet_envs/env_bases.py:161-175]().

#### Robot Bases
Robots are defined separately from the environments to allow reuse across different tasks.
*   **`XmlBasedRobot`**: The root class for agents defined via XML (URDF or MJCF). it manages the mapping of joint indices to internal `BodyPart` and `Joint` objects [examples/pybullet/gym/pybullet_envs/robot_bases.py:11-33]().
*   **`MJCFBasedRobot`**: Specialization for MuJoCo MJCF files. It uses `loadMJCF` to import models and supports self-collision flags [examples/pybullet/gym/pybullet_envs/robot_bases.py:112-141]().
*   **`URDFBasedRobot`**: Specialization for URDF files, commonly used for industrial and custom robots like the Minitaur [examples/pybullet/gym/pybullet_envs/robot_bases.py:153-187]().

#### Data Flow and Interaction
The following diagram illustrates the relationship between the Gym API calls and the underlying PyBullet entities.

**Gym to PyBullet Entity Mapping**
```mermaid
graph TD
    subgraph "Gym Space"
        A["gym.Env.step(action)"]
        B["gym.Env.reset()"]
    end

    subgraph "Bullet Environment Space"
        C["WalkerBaseBulletEnv"]
        D["MJCFBaseBulletEnv"]
    end

    subgraph "Robot & Physics Space"
        E["robot_locomotors.WalkerBase"]
        F["pybullet_utils.bullet_client"]
        G["robot_bases.Joint"]
    end

    A --> C
    C -->|apply_action| E
    E -->|set_motor_torque| G
    B --> D
    D -->|resetSimulation| F
    F -->|loadMJCF/loadURDF| E
```
Sources: [examples/pybullet/gym/pybullet_envs/env_bases.py:51-89](), [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py:64-126](), [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:30-33]()

---

### Locomotion Environments

Locomotion tasks are implemented in `gym_locomotion_envs.py` and use models defined in `robot_locomotors.py`. These environments are designed to be drop-in replacements for MuJoCo-based Gym environments like Ant, Humanoid, and HalfCheetah.

| Environment | Robot Class | Action Dim | Obs Dim | Reward Criteria |
| :--- | :--- | :--- | :--- | :--- |
| `AntBulletEnv-v0` | `Ant` | 8 | 28 | Progress, electricity cost, alive bonus [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:141-150]() |
| `HumanoidBulletEnv-v0` | `Humanoid` | 17 | 44 | Complex multi-joint coordination [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:151-161]() |
| `HalfCheetahBulletEnv-v0`| `HalfCheetah`| 6 | 26 | Forward velocity, avoids knee-ground contact [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:119-130]() |
| `HopperBulletEnv-v0` | `Hopper` | 3 | 15 | Single-legged hopping stability [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:94-102]() |

#### Implementation Details
*   **State Calculation**: The state typically includes joint positions (scaled), joint velocities, the robot's height relative to its start, and orientation (roll, pitch, and yaw relative to target) [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:35-76]().
*   **Reward Function**: Rewards are a summation of progress towards a target, an "alive bonus", and penalties for electricity consumption (torque squared) and joint limit violations [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py:97-124]().

Sources: [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py:135-212](), [examples/pybullet/gym/pybullet_envs/robot_locomotors.py:9-181]()

---

### Minitaur and Robotics Environments

#### Minitaur Quadruped
The `MinitaurBulletEnv` simulates a high-fidelity quadruped robot. Unlike the simpler locomotion robots, Minitaur utilizes an accurate DC motor model and supports various control modes including PD control and torque control [examples/pybullet/gym/pybullet_envs/bullet/minitaur_gym_env.py:36-71]().
*   **Substepping**: Minitaur environments often use `NUM_SUBSTEPS = 5` to maintain stability for the high-frequency motor controllers [examples/pybullet/gym/pybullet_envs/bullet/minitaur_gym_env.py:24-28]().
*   **Randomization**: It supports environment randomization (mass, friction, motor strength) via `MinitaurEnvRandomizer` to improve policy robustness [examples/pybullet/gym/pybullet_envs/bullet/minitaur_gym_env.py:105-107]().

#### Kuka Grasping
The `KukaDiverseObjectEnv` is used for robotic manipulation research. It involves a Kuka IIWA arm tasking with grasping various objects from a tray [examples/pybullet/gym/pybullet_envs/__init__.py:136-140]().
*   **Camera Integration**: `KukaCamGymEnv` provides RGB-D images as observations, facilitating vision-based RL [examples/pybullet/gym/pybullet_envs/bullet/kukaCamGymEnv.py]().

---

### DeepMimic Motion Imitation

The `pybullet_envs.deep_mimic` module implements motion imitation where a humanoid learns to mimic motion capture (mocap) data.

#### System Components
1.  **`HumanoidStablePD`**: A humanoid model that uses "Stable PD Control" to track target poses. This is more stable than standard PD control for high-dimensional articulated bodies [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py:21-87]().
2.  **`MotionCaptureData`**: Loads and interpolates motion data from files (e.g., `humanoid3d_backflip.txt`) [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py:59-66]().
3.  **Initialization Strategy**: Supports Random State Initialization (RSI), where the agent starts at a random point in the mocap clip to facilitate learning [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py:15-20]().

**DeepMimic Data Flow**
```mermaid
graph LR
    subgraph "Data Source"
        MOCAP["MotionCaptureData (.txt)"]
    end
    
    subgraph "Environment"
        ENV["PyBulletDeepMimicEnv"]
        SPD["HumanoidStablePD"]
    end
    
    subgraph "Control"
        PD["pd_controller_stable"]
        PPO["PPOAgent"]
    end

    MOCAP -->|Load| ENV
    PPO -->|Action| ENV
    ENV -->|Target Pose| SPD
    SPD -->|Compute Forces| PD
    PD -->|applyExternalForce/Torque| SPD
```
Sources: [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py:21-71](), [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py:87-138](), [examples/pybullet/gym/pybullet_envs/deep_mimic/learning/ppo_agent.py]()

---

### Training and Stable Baselines Integration

The repository includes scripts to train agents using popular RL libraries like `stable-baselines3`.

*   **Training**: `stable_baselines/train.py` provides a template for training SAC or TD3 agents on locomotion tasks [examples/pybullet/gym/pybullet_envs/stable_baselines/train.py]().
*   **Evaluation**: `enjoy.py` allows loading a trained model and visualizing the resulting gait in the PyBullet GUI [examples/pybullet/gym/pybullet_envs/stable_baselines/enjoy.py:18-48]().
*   **DeepMimic Training**: Specialized PPO implementation for motion imitation is found in `deep_mimic/learning/ppo_agent.py` and can be tested using `testrl.py` [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py:9-15]().

Sources: [examples/pybullet/gym/pybullet_envs/stable_baselines/enjoy.py:77-107](), [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py:64-92]()

---

# Page: Robotics Learning and Inverse Kinematics

# Robotics Learning and Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/InverseDynamics/IDRandomUtil.cpp](Extras/InverseDynamics/IDRandomUtil.cpp)
- [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp)
- [examples/ExampleBrowser/CollisionShape2TriangleMesh.cpp](examples/ExampleBrowser/CollisionShape2TriangleMesh.cpp)
- [examples/Importers/ImportSDFDemo/ImportSDFSetup.cpp](examples/Importers/ImportSDFDemo/ImportSDFSetup.cpp)
- [examples/InverseDynamics/InverseDynamicsExample.cpp](examples/InverseDynamics/InverseDynamicsExample.cpp)
- [examples/InverseKinematics/InverseKinematicsExample.cpp](examples/InverseKinematics/InverseKinematicsExample.cpp)
- [examples/MultiBody/InvertedPendulumPDControl.cpp](examples/MultiBody/InvertedPendulumPDControl.cpp)
- [examples/MultiBody/MultiBodyConstraintFeedback.cpp](examples/MultiBody/MultiBodyConstraintFeedback.cpp)
- [examples/MultiBody/MultiBodyConstraintFeedback.h](examples/MultiBody/MultiBodyConstraintFeedback.h)
- [examples/RoboticsLearning/GripperGraspExample.cpp](examples/RoboticsLearning/GripperGraspExample.cpp)
- [examples/RoboticsLearning/GripperGraspExample.h](examples/RoboticsLearning/GripperGraspExample.h)
- [examples/RoboticsLearning/KukaGraspExample.cpp](examples/RoboticsLearning/KukaGraspExample.cpp)
- [examples/RoboticsLearning/R2D2GraspExample.cpp](examples/RoboticsLearning/R2D2GraspExample.cpp)
- [examples/RoboticsLearning/R2D2GraspExample.h](examples/RoboticsLearning/R2D2GraspExample.h)
- [examples/RollingFrictionDemo/RollingFrictionDemo.cpp](examples/RollingFrictionDemo/RollingFrictionDemo.cpp)
- [examples/SharedMemory/IKTrajectoryHelper.cpp](examples/SharedMemory/IKTrajectoryHelper.cpp)
- [examples/SharedMemory/IKTrajectoryHelper.h](examples/SharedMemory/IKTrajectoryHelper.h)
- [examples/ThirdPartyLibs/BussIK/Jacobian.cpp](examples/ThirdPartyLibs/BussIK/Jacobian.cpp)
- [examples/ThirdPartyLibs/BussIK/Jacobian.h](examples/ThirdPartyLibs/BussIK/Jacobian.h)
- [examples/ThirdPartyLibs/BussIK/MatrixRmn.cpp](examples/ThirdPartyLibs/BussIK/MatrixRmn.cpp)
- [examples/ThirdPartyLibs/BussIK/MatrixRmn.h](examples/ThirdPartyLibs/BussIK/MatrixRmn.h)
- [examples/ThirdPartyLibs/BussIK/VectorRn.h](examples/ThirdPartyLibs/BussIK/VectorRn.h)
- [examples/pybullet/examples/kuka_with_cube_playback.py](examples/pybullet/examples/kuka_with_cube_playback.py)
- [examples/pybullet/examples/saveRestoreState.py](examples/pybullet/examples/saveRestoreState.py)
- [src/Bullet3Collision/NarrowPhaseCollision/b3RigidBodyCL.h](src/Bullet3Collision/NarrowPhaseCollision/b3RigidBodyCL.h)
- [src/Bullet3Collision/NarrowPhaseCollision/shared/b3RigidBodyData.h](src/Bullet3Collision/NarrowPhaseCollision/shared/b3RigidBodyData.h)
- [src/Bullet3Common/b3AlignedAllocator.cpp](src/Bullet3Common/b3AlignedAllocator.cpp)
- [src/Bullet3Common/b3Matrix3x3.h](src/Bullet3Common/b3Matrix3x3.h)
- [src/Bullet3Common/b3QuadWord.h](src/Bullet3Common/b3QuadWord.h)
- [src/Bullet3Common/b3Quaternion.h](src/Bullet3Common/b3Quaternion.h)
- [src/Bullet3Common/b3Transform.h](src/Bullet3Common/b3Transform.h)
- [src/Bullet3Common/b3TransformUtil.h](src/Bullet3Common/b3TransformUtil.h)
- [src/Bullet3Common/b3Vector3.h](src/Bullet3Common/b3Vector3.h)
- [src/Bullet3Common/shared/b3Mat3x3.h](src/Bullet3Common/shared/b3Mat3x3.h)
- [src/Bullet3Dynamics/shared/b3ContactConstraint4.h](src/Bullet3Dynamics/shared/b3ContactConstraint4.h)
- [src/Bullet3Dynamics/shared/b3ConvertConstraint4.h](src/Bullet3Dynamics/shared/b3ConvertConstraint4.h)
- [src/Bullet3Geometry/b3ConvexHullComputer.cpp](src/Bullet3Geometry/b3ConvexHullComputer.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuConstraint4.h](src/Bullet3OpenCL/RigidBody/b3GpuConstraint4.h)
- [src/BulletCollision/CollisionDispatch/SphereTriangleDetector.cpp](src/BulletCollision/CollisionDispatch/SphereTriangleDetector.cpp)
- [src/BulletCollision/CollisionDispatch/btSphereTriangleCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btSphereTriangleCollisionAlgorithm.cpp)
- [src/BulletInverseDynamics/IDConfig.hpp](src/BulletInverseDynamics/IDConfig.hpp)
- [src/BulletInverseDynamics/IDConfigBuiltin.hpp](src/BulletInverseDynamics/IDConfigBuiltin.hpp)
- [src/BulletInverseDynamics/IDConfigEigen.hpp](src/BulletInverseDynamics/IDConfigEigen.hpp)
- [src/BulletInverseDynamics/IDErrorMessages.hpp](src/BulletInverseDynamics/IDErrorMessages.hpp)
- [src/BulletInverseDynamics/IDMath.cpp](src/BulletInverseDynamics/IDMath.cpp)
- [src/BulletInverseDynamics/IDMath.hpp](src/BulletInverseDynamics/IDMath.hpp)
- [src/BulletInverseDynamics/MultiBodyTree.cpp](src/BulletInverseDynamics/MultiBodyTree.cpp)
- [src/BulletInverseDynamics/MultiBodyTree.hpp](src/BulletInverseDynamics/MultiBodyTree.hpp)
- [src/BulletInverseDynamics/details/IDLinearMathInterface.hpp](src/BulletInverseDynamics/details/IDLinearMathInterface.hpp)
- [src/BulletInverseDynamics/details/IDMatVec.hpp](src/BulletInverseDynamics/details/IDMatVec.hpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeImpl.cpp](src/BulletInverseDynamics/details/MultiBodyTreeImpl.cpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeImpl.hpp](src/BulletInverseDynamics/details/MultiBodyTreeImpl.hpp)
- [src/BulletInverseDynamics/details/MultiBodyTreeInitCache.cpp](src/BulletInverseDynamics/details/MultiBodyTreeInitCache.cpp)
- [test/InverseDynamics/test_invdyn_kinematics.cpp](test/InverseDynamics/test_invdyn_kinematics.cpp)

</details>



This page details the robotics learning examples provided in Bullet Physics, focusing on grasping scenarios, and explains the underlying inverse kinematics (IK) and inverse dynamics (ID) modules. It covers the `IKTrajectoryHelper` which utilizes the BussIK library for Jacobian-based IK, and the `InverseDynamics` module, including the `btMultiBodyTree` and the Recursive Newton-Euler Algorithm (RNEA).

## Robotics Learning Examples

Bullet Physics includes several examples demonstrating robotics learning concepts, particularly focusing on grasping. These examples showcase how to load robot models, control their joints, and interact with objects in the simulated environment.

### Gripper Grasp Example

The `GripperGraspExample` demonstrates basic gripper control for grasping objects. It loads a small cube and a gripper model (e.g., `wsg50_with_r2d2_gripper.sdf` or `wsg50_one_motor_gripper_new.sdf`). The example allows adjusting vertical and closing velocities of the gripper through GUI sliders.

The gripper's joints are controlled using velocity motors. For instance, in the `eGRIPPER_GRASP` option, three finger joints are controlled with specific target velocities and maximum torque values [examples/RoboticsLearning/GripperGraspExample.cpp:123-133]().

The `eTWO_POINT_GRASP` option loads two separate gripper parts (`cube_gripper_left.urdf`, `cube_gripper_right.urdf`) and controls their closing velocities independently to grasp a cube [examples/RoboticsLearning/GripperGraspExample.cpp:153-175]().

The `eONE_MOTOR_GRASP` option uses a single-motor gripper model (`wsg50_one_motor_gripper_new.sdf`) to grasp a pan [examples/RoboticsLearning/GripperGraspExample.cpp:208-210]().

#### Gripper Grasp Example Flow

```mermaid
graph TD
    A[GripperGraspExample::initPhysics] --> B{Load Gripper Model};
    B -- eGRIPPER_GRASP --> C[Load wsg50_with_r2d2_gripper.sdf];
    C --> D[Get Joint Info];
    D --> E[Set Joint Motor Control (Velocity Mode)];
    B -- eTWO_POINT_GRASP --> F[Load cube_gripper_left.urdf];
    F --> G[Load cube_gripper_right.urdf];
    G --> H[Set Joint Motor Control for each gripper part];
    B -- eONE_MOTOR_GRASP --> I[Load wsg50_one_motor_gripper_new.sdf];
    I --> J[Set Joint Motor Control (Velocity Mode)];
    K[Load cube_small.urdf or pan_tefal.urdf] --> B;
    L[Load plane.urdf] --> M[Set Gravity];
    M --> N[Set Simulation SubSteps];
```
Sources:
- [examples/RoboticsLearning/GripperGraspExample.cpp:22-23]
- [examples/RoboticsLearning/GripperGraspExample.cpp:42-50]
- [examples/RoboticsLearning/GripperGraspExample.cpp:59-68]
- [examples/RoboticsLearning/GripperGraspExample.cpp:71-76]
- [examples/RoboticsLearning/GripperGraspExample.cpp:78-85]
- [examples/RoboticsLearning/GripperGraspExample.cpp:87-92]
- [examples/RoboticsLearning/GripperGraspExample.cpp:94-134]
- [examples/RoboticsLearning/GripperGraspExample.cpp:137-143]
- [examples/RoboticsLearning/GripperGraspExample.cpp:145-150]
- [examples/RoboticsLearning/GripperGraspExample.cpp:152-163]
- [examples/RoboticsLearning/GripperGraspExample.cpp:165-176]
- [examples/RoboticsLearning/GripperGraspExample.cpp:178-183]
- [examples/RoboticsLearning/GripperGraspExample.cpp:185-188]
- [examples/RoboticsLearning/GripperGraspExample.cpp:189-193]
- [examples/RoboticsLearning/GripperGraspExample.cpp:195-200]
- [examples/RoboticsLearning/GripperGraspExample.cpp:201-206]
- [examples/RoboticsLearning/GripperGraspExample.cpp:208-210]
- [examples/RoboticsLearning/GripperGraspExample.cpp:212-233]
- [examples/RoboticsLearning/GripperGraspExample.cpp:236-242]

### Kuka Grasp Example

The `KukaGraspExample` demonstrates inverse kinematics (IK) for a Kuka IIWA robot arm to track a moving target. It uses the `IKTrajectoryHelper` to compute joint angles that move the end-effector towards a target position and orientation.

The example initializes a Kuka IIWA robot arm (`kuka_iiwa/model.urdf`) and a visual sphere representing the target [examples/RoboticsLearning/KukaGraspExample.cpp:63-68](). In each simulation step, the target's position is updated sinusoidally [examples/RoboticsLearning/KukaGraspExample.cpp:124-127](). The current joint states and end-effector link state are retrieved [examples/RoboticsLearning/KukaGraspExample.cpp:134-152](). These are then used as input to the `b3RobotSimulatorClientAPI::calculateInverseKinematics` function, which internally uses the `IKTrajectoryHelper` [examples/RoboticsLearning/KukaGraspExample.cpp:163-201](). The calculated joint positions are then applied to the robot using `setJointMotorControl` [examples/RoboticsLearning/KukaGraspExample.cpp:219-225]().

#### Kuka Grasp Example Flow

```mermaid
graph TD
    A[KukaGraspExample::initPhysics] --> B[Load kuka_iiwa/model.urdf];
    B --> C[Register Target Sphere Graphics];
    D[KukaGraspExample::stepSimulation] --> E[Update Target Position/Orientation];
    E --> F[Get Current Joint States];
    F --> G[Get End-Effector Link State];
    G --> H[Prepare b3RobotSimulatorInverseKinematicArgs];
    H --> I[Call b3RobotSimulatorClientAPI::calculateInverseKinematics];
    I --> J[Apply Calculated Joint Positions to Robot];
```
Sources:
- [examples/RoboticsLearning/KukaGraspExample.cpp:19-35]
- [examples/RoboticsLearning/KukaGraspExample.cpp:43-53]
- [examples/RoboticsLearning/KukaGraspExample.cpp:60-68]
- [examples/RoboticsLearning/KukaGraspExample.cpp:83-106]
- [examples/RoboticsLearning/KukaGraspExample.cpp:118-122]
- [examples/RoboticsLearning/KukaGraspExample.cpp:124-127]
- [examples/RoboticsLearning/KukaGraspExample.cpp:128-144]
- [examples/RoboticsLearning/KukaGraspExample.cpp:148-152]
- [examples/RoboticsLearning/KukaGraspExample.cpp:163-201]
- [examples/RoboticsLearning/KukaGraspExample.cpp:219-225]

### R2D2 Grasp Example

The `R2D2GraspExample` showcases different robotic learning scenarios, including a basic R2D2 robot with wheel control, compliant contact, and rolling friction.

- **Robotic Learn Grasp (`eROBOTIC_LEARN_GRASP`)**: Loads an R2D2 robot (`r2d2.urdf`) and a kiva shelf (`kiva_shelf/model.sdf`). It sets up velocity control for the R2D2's wheels [examples/RoboticsLearning/R2D2GraspExample.cpp:78-86]().
- **Robotic Learn Compliant Contact (`eROBOTIC_LEARN_COMPLIANT_CONTACT`)**: Loads a soft cube (`cube_soft.urdf`) and a frictionless cube (`cube_no_friction.urdf`) to demonstrate compliant contact behavior [examples/RoboticsLearning/R2D2GraspExample.cpp:102-113]().
- **Robotic Learn Rolling Friction (`eROBOTIC_LEARN_ROLLING_FRICTION`)**: Loads two spheres, one with rolling friction (`sphere2_rolling_friction.urdf`) and one without (`sphere2.urdf`), to illustrate the effect of rolling friction [examples/RoboticsLearning/R2D2GraspExample.cpp:128-139]().

Sources:
- [examples/RoboticsLearning/R2D2GraspExample.cpp:18-32]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:39-41]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:50-58]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:60-61]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:63-87]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:89-91]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:93-95]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:97-98]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:100-101]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:102-107]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:109-113]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:115-119]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:121-122]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:124-125]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:126-133]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:135-139]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:141-147]
- [examples/RoboticsLearning/R2D2GraspExample.cpp:149-150]

## Inverse Kinematics (IK)

Inverse Kinematics is the process of determining the joint parameters (angles or positions) of a robot arm required to achieve a desired position and orientation for its end-effector.

### IKTrajectoryHelper

The `IKTrajectoryHelper` class [examples/SharedMemory/IKTrajectoryHelper.h]() is a wrapper around the BussIK library, providing an interface to compute inverse kinematics for multi-body systems. It translates Bullet's multi-body representation and target end-effector poses into the format required by BussIK and then applies the calculated joint changes back to the robot.

The core functionality is in `IKTrajectoryHelper::computeIK` [examples/SharedMemory/IKTrajectoryHelper.cpp:40-187]() and `IKTrajectoryHelper::computeIK2` [examples/SharedMemory/IKTrajectoryHelper.cpp:190-240](). These functions take the target end-effector position and orientation, current joint states, and Jacobian information to calculate the new joint positions.

#### BussIK Library

The `IKTrajectoryHelper` uses the BussIK library, which implements various Jacobian-based inverse kinematics solvers. Key components of BussIK include:

-   **`Node`**: Represents a link or joint in the kinematic chain [examples/ThirdPartyLibs/BussIK/Node.h]().
-   **`Tree`**: Represents the kinematic structure of the robot, composed of `Node` objects [examples/ThirdPartyLibs/BussIK/Tree.h]().
-   **`Jacobian`**: The central class for IK calculations. It computes the Jacobian matrix, which relates joint velocities to end-effector velocities. It then uses this matrix to calculate the change in joint angles (`dTheta`) needed to move the end-effector towards the target [examples/ThirdPartyLibs/BussIK/Jacobian.h]().

The `Jacobian` class supports several IK methods [examples/ThirdPartyLibs/BussIK/Jacobian.h:47-54]():
-   `IK2_JACOB_TRANS`: Jacobian Transpose method.
-   `IK2_DLS`, `IK2_VEL_DLS`, `IK2_VEL_DLS_WITH_ORIENTATION`: Damped Least Squares (DLS) method. This method adds a damping factor to avoid singularities and produce smoother movements [examples/ThirdPartyLibs/BussIK/Jacobian.cpp:145-147]().
-   `IK2_VEL_DLS_WITH_NULLSPACE`, `IK2_VEL_DLS_WITH_ORIENTATION_NULLSPACE`: DLS with null-space projection, allowing secondary objectives (e.g., joint limits, obstacle avoidance) to be pursued without affecting the primary end-effector task.
-   `IK2_DLS_SVD`: DLS using Singular Value Decomposition (SVD).
-   `IK2_PURE_PSEUDO`: Pure Pseudoinverse method.
-   `IK2_SDLS`, `IK2_VEL_SDLS`, `IK2_VEL_SDLS_WITH_ORIENTATION`: Selectively Damped Least Squares (SDLS) method.

The `computeIK` function in `IKTrajectoryHelper` constructs the `Jacobian` object, sets the target end-effector position and orientation, and then calls the appropriate `CalcDeltaThetas` method based on the chosen `ikMethod` [examples/SharedMemory/IKTrajectoryHelper.cpp:136-163](). Finally, it updates the `q_new` array with the calculated joint positions [examples/SharedMemory/IKTrajectoryHelper.cpp:178-185]().

#### IK Trajectory Helper Data Flow

```mermaid
graph TD
    A[End-Effector Target Position/Orientation] --> B{IKTrajectoryHelper::computeIK};
    C[Current Joint Positions (q_current)] --> B;
    D[End-Effector World Position/Orientation] --> B;
    E[Linear Jacobian] --> B;
    F[Angular Jacobian] --> B;

    B --> G[BussIK::Jacobian Constructor];
    G --> H[Set JendActive/JtargetActive];
    H --> I[Compute Jacobian Matrix (Jend/Jtarget)];
    I --> J[Calculate DeltaS (Error Vector)];
    J --> K{Choose IK Method};

    K -- IK2_JACOB_TRANS --> L[CalcDeltaThetasTranspose];
    K -- IK2_DLS* --> M[CalcDeltaThetasDLS2];
    K -- IK2_VEL_DLS_WITH_NULLSPACE --> N[CalcDeltaThetasDLSwithNullspace];
    K -- IK2_DLS_SVD --> O[CalcDeltaThetasDLSwithSVD];
    K -- IK2_PURE_PSEUDO --> P[CalcDeltaThetasPseudoinverse];
    K -- IK2_SDLS* --> Q[CalcDeltaThetasSDLS];

    L,M,N,O,P,Q --> R[dTheta (Change in Joint Angles)];
    R --> S[q_new (New Joint Positions)];
```
Sources:
- [examples/SharedMemory/IKTrajectoryHelper.cpp:40-187]
- [examples/SharedMemory/IKTrajectoryHelper.cpp:190-240]
- [examples/ThirdPartyLibs/BussIK/Jacobian.h:47-54]
- [examples/ThirdPartyLibs/BussIK/Jacobian.cpp:145-147]
- [examples/SharedMemory/IKTrajectoryHelper.cpp:136-163]
- [examples/SharedMemory/IKTrajectoryHelper.cpp:178-185]

## Inverse Dynamics

Inverse Dynamics is the process of calculating the joint torques required to achieve a desired motion (positions, velocities, and accelerations) for a robot arm.

### InverseDynamics Module

The `InverseDynamics` module in Bullet Physics provides functionality to compute inverse dynamics for `btMultiBody` systems. It is designed to work with the Featherstone-based multi-body dynamics system.

#### `btMultiBodyTree`

The `btMultiBodyTree` class [src/BulletInverseDynamics/MultiBodyTree.hpp]() is a representation of a multi-body system specifically designed for inverse dynamics calculations. It is constructed from a `btMultiBody` object using the `btMultiBodyTreeCreator` [Extras/InverseDynamics/btMultiBodyTreeCreator.hpp](). This conversion process extracts the kinematic and dynamic properties of the multi-body, such as joint types, masses, inertias, and parent-child relationships, into a format optimized for the inverse dynamics algorithms.

#### Recursive Newton-Euler Algorithm (RNEA)

The `InverseDynamics` module primarily uses the Recursive Newton-Euler Algorithm (RNEA) to compute the required joint torques. RNEA is an efficient algorithm for inverse dynamics that works by propagating forces and torques from the base to the end-effector (forward pass) and then from the end-effector back to the base (backward pass).

The `InverseDynamicsExample` [examples/InverseDynamics/InverseDynamicsExample.cpp]() demonstrates the use of the `InverseDynamics` module. It loads a robot (e.g., Kuka IIWA from URDF or a programmatic inverted pendulum) and then constructs a `btMultiBodyTree` from it [examples/InverseDynamics/InverseDynamicsExample.cpp:206-207]().

In the `stepSimulation` function, the example calculates desired joint positions, velocities, and accelerations. It then uses the `btMultiBodyTree::calculateInverseDynamics` method to compute the required joint forces/torques (`tau`) [examples/InverseDynamics/InverseDynamicsExample.cpp:270-271](). These calculated torques can then be applied to the `btMultiBody` joints to achieve the desired motion. The example also includes a PD controller that can be used with or without the inverse dynamics model [examples/InverseDynamics/InverseDynamicsExample.cpp:273-284]().

#### Inverse Dynamics Data Flow

```mermaid
graph TD
    A[btMultiBody (from URDF/programmatic)] --> B[btMultiBodyTreeCreator::createFromBtMultiBody];
    B --> C[btMultiBodyTree];

    D[Desired Joint Positions (q_des)] --> E[Calculate Desired Joint Velocities (qd_des)];
    E --> F[Calculate Desired Joint Accelerations (qdd_des)];
    F --> G[btMultiBodyTree::calculateInverseDynamics];
    G --> H[Joint Forces/Torques (tau)];

    I[Current Joint Positions (q)] --> J[PD Controller (Optional)];
    J --> K[PD Torques];

    H,K --> L[Apply Torques to btMultiBody Joints];
```
Sources:
- [src/BulletInverseDynamics/MultiBodyTree.hpp]()
- [Extras/InverseDynamics/btMultiBodyTreeCreator.hpp]()
- [examples/InverseDynamics/InverseDynamicsExample.cpp:72-77]
- [examples/InverseDynamics/InverseDynamicsExample.cpp:206-207]
- [examples/InverseDynamics/InverseDynamicsExample.cpp:270-271]
- [examples/InverseDynamics/InverseDynamicsExample.cpp:273-284]

---

# Page: OpenCL GPU Acceleration

# OpenCL GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/stringify.bat](build3/stringify.bat)
- [examples/SharedMemory/Win32SharedMemory.cpp](examples/SharedMemory/Win32SharedMemory.cpp)
- [src/Bullet3Collision/CMakeLists.txt](src/Bullet3Collision/CMakeLists.txt)
- [src/Bullet3Collision/NarrowPhaseCollision/shared/b3FindConcaveSatAxis.h](src/Bullet3Collision/NarrowPhaseCollision/shared/b3FindConcaveSatAxis.h)
- [src/Bullet3Collision/NarrowPhaseCollision/shared/b3MprPenetration.h](src/Bullet3Collision/NarrowPhaseCollision/shared/b3MprPenetration.h)
- [src/Bullet3Common/b3AlignedObjectArray.h](src/Bullet3Common/b3AlignedObjectArray.h)
- [src/Bullet3Common/b3Logging.cpp](src/Bullet3Common/b3Logging.cpp)
- [src/Bullet3Dynamics/CMakeLists.txt](src/Bullet3Dynamics/CMakeLists.txt)
- [src/Bullet3Geometry/CMakeLists.txt](src/Bullet3Geometry/CMakeLists.txt)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuBroadphaseInterface.h](src/Bullet3OpenCL/BroadphaseCollision/b3GpuBroadphaseInterface.h)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuGridBroadphase.cpp](src/Bullet3OpenCL/BroadphaseCollision/b3GpuGridBroadphase.cpp)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuGridBroadphase.h](src/Bullet3OpenCL/BroadphaseCollision/b3GpuGridBroadphase.h)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp](src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.h](src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.h)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvhBroadphase.cpp](src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvhBroadphase.cpp)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvhBroadphase.h](src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvhBroadphase.h)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp](src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp)
- [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.h](src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.h)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/gridBroadphase.cl](src/Bullet3OpenCL/BroadphaseCollision/kernels/gridBroadphase.cl)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/gridBroadphaseKernels.h](src/Bullet3OpenCL/BroadphaseCollision/kernels/gridBroadphaseKernels.h)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvh.cl](src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvh.cl)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvhKernels.h](src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvhKernels.h)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/sap.cl](src/Bullet3OpenCL/BroadphaseCollision/kernels/sap.cl)
- [src/Bullet3OpenCL/BroadphaseCollision/kernels/sapKernels.h](src/Bullet3OpenCL/BroadphaseCollision/kernels/sapKernels.h)
- [src/Bullet3OpenCL/CMakeLists.txt](src/Bullet3OpenCL/CMakeLists.txt)
- [src/Bullet3OpenCL/Initialize/b3OpenCLInclude.h](src/Bullet3OpenCL/Initialize/b3OpenCLInclude.h)
- [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp](src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp)
- [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.h](src/Bullet3OpenCL/Initialize/b3OpenCLUtils.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp](src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp)
- [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.h](src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/bvhTraversal.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/bvhTraversal.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/mpr.cl](src/Bullet3OpenCL/NarrowphaseCollision/kernels/mpr.cl)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/mprKernels.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/mprKernels.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/primitiveContacts.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/primitiveContacts.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/sat.cl](src/Bullet3OpenCL/NarrowphaseCollision/kernels/sat.cl)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.cl](src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.cl)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satConcave.cl](src/Bullet3OpenCL/NarrowphaseCollision/kernels/satConcave.cl)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satConcaveKernels.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/satConcaveKernels.h)
- [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satKernels.h](src/Bullet3OpenCL/NarrowphaseCollision/kernels/satKernels.h)
- [src/Bullet3OpenCL/ParallelPrimitives/b3OpenCLArray.h](src/Bullet3OpenCL/ParallelPrimitives/b3OpenCLArray.h)
- [src/Bullet3OpenCL/Raycast/b3GpuRaycast.cpp](src/Bullet3OpenCL/Raycast/b3GpuRaycast.cpp)
- [src/Bullet3OpenCL/Raycast/b3GpuRaycast.h](src/Bullet3OpenCL/Raycast/b3GpuRaycast.h)
- [src/Bullet3OpenCL/Raycast/kernels/rayCastKernels.cl](src/Bullet3OpenCL/Raycast/kernels/rayCastKernels.cl)
- [src/Bullet3OpenCL/Raycast/kernels/rayCastKernels.h](src/Bullet3OpenCL/Raycast/kernels/rayCastKernels.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuGenericConstraint.h](src/Bullet3OpenCL/RigidBody/b3GpuGenericConstraint.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuJacobiContactSolver.cpp](src/Bullet3OpenCL/RigidBody/b3GpuJacobiContactSolver.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuJacobiContactSolver.h](src/Bullet3OpenCL/RigidBody/b3GpuJacobiContactSolver.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuNarrowPhase.cpp](src/Bullet3OpenCL/RigidBody/b3GpuNarrowPhase.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuNarrowPhase.h](src/Bullet3OpenCL/RigidBody/b3GpuNarrowPhase.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuPgsConstraintSolver.cpp](src/Bullet3OpenCL/RigidBody/b3GpuPgsConstraintSolver.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuPgsConstraintSolver.h](src/Bullet3OpenCL/RigidBody/b3GpuPgsConstraintSolver.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuPgsContactSolver.cpp](src/Bullet3OpenCL/RigidBody/b3GpuPgsContactSolver.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuPgsContactSolver.h](src/Bullet3OpenCL/RigidBody/b3GpuPgsContactSolver.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp](src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp)
- [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.h](src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipelineInternalData.h](src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipelineInternalData.h)
- [src/Bullet3OpenCL/RigidBody/b3GpuSolverBody.h](src/Bullet3OpenCL/RigidBody/b3GpuSolverBody.h)
- [src/Bullet3OpenCL/RigidBody/b3Solver.cpp](src/Bullet3OpenCL/RigidBody/b3Solver.cpp)
- [src/Bullet3OpenCL/RigidBody/b3Solver.h](src/Bullet3OpenCL/RigidBody/b3Solver.h)
- [src/Bullet3OpenCL/RigidBody/kernels/batchingKernels.cl](src/Bullet3OpenCL/RigidBody/kernels/batchingKernels.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/batchingKernels.h](src/Bullet3OpenCL/RigidBody/kernels/batchingKernels.h)
- [src/Bullet3OpenCL/RigidBody/kernels/batchingKernelsNew.cl](src/Bullet3OpenCL/RigidBody/kernels/batchingKernelsNew.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/batchingKernelsNew.h](src/Bullet3OpenCL/RigidBody/kernels/batchingKernelsNew.h)
- [src/Bullet3OpenCL/RigidBody/kernels/integrateKernel.h](src/Bullet3OpenCL/RigidBody/kernels/integrateKernel.h)
- [src/Bullet3OpenCL/RigidBody/kernels/jointSolver.cl](src/Bullet3OpenCL/RigidBody/kernels/jointSolver.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/jointSolver.h](src/Bullet3OpenCL/RigidBody/kernels/jointSolver.h)
- [src/Bullet3OpenCL/RigidBody/kernels/solveContact.cl](src/Bullet3OpenCL/RigidBody/kernels/solveContact.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/solveContact.h](src/Bullet3OpenCL/RigidBody/kernels/solveContact.h)
- [src/Bullet3OpenCL/RigidBody/kernels/solveFriction.cl](src/Bullet3OpenCL/RigidBody/kernels/solveFriction.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/solveFriction.h](src/Bullet3OpenCL/RigidBody/kernels/solveFriction.h)
- [src/Bullet3OpenCL/RigidBody/kernels/solverSetup.h](src/Bullet3OpenCL/RigidBody/kernels/solverSetup.h)
- [src/Bullet3OpenCL/RigidBody/kernels/solverSetup2.cl](src/Bullet3OpenCL/RigidBody/kernels/solverSetup2.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/solverSetup2.h](src/Bullet3OpenCL/RigidBody/kernels/solverSetup2.h)
- [src/Bullet3OpenCL/RigidBody/kernels/solverUtils.cl](src/Bullet3OpenCL/RigidBody/kernels/solverUtils.cl)
- [src/Bullet3OpenCL/RigidBody/kernels/solverUtils.h](src/Bullet3OpenCL/RigidBody/kernels/solverUtils.h)
- [src/Bullet3OpenCL/RigidBody/kernels/updateAabbsKernel.h](src/Bullet3OpenCL/RigidBody/kernels/updateAabbsKernel.h)
- [src/Bullet3OpenCL/premake4.lua](src/Bullet3OpenCL/premake4.lua)
- [src/Bullet3Serialize/Bullet2FileLoader/CMakeLists.txt](src/Bullet3Serialize/Bullet2FileLoader/CMakeLists.txt)
- [src/LinearMath/btAlignedObjectArray.h](src/LinearMath/btAlignedObjectArray.h)
- [src/clew/clew.c](src/clew/clew.c)
- [src/clew/clew.h](src/clew/clew.h)
- [test/OpenCL/BasicInitialize/main.cpp](test/OpenCL/BasicInitialize/main.cpp)
- [test/OpenCL/BasicInitialize/premake4.lua](test/OpenCL/BasicInitialize/premake4.lua)
- [test/OpenCL/ParallelPrimitives/premake4.lua](test/OpenCL/ParallelPrimitives/premake4.lua)
- [test/OpenCL/RadixSortBenchmark/main.cpp](test/OpenCL/RadixSortBenchmark/main.cpp)
- [test/OpenCL/RadixSortBenchmark/premake4.lua](test/OpenCL/RadixSortBenchmark/premake4.lua)
- [test/clew/premake4.lua](test/clew/premake4.lua)

</details>



The OpenCL GPU acceleration in Bullet 3 is an experimental pipeline designed to offload the entire rigid body simulation—including broadphase, narrowphase, and constraint solving—to the GPU. This minimizes CPU-GPU data transfer by keeping simulation data in GPU memory across frames.

## Pipeline Architecture

The primary entry point for the GPU-accelerated simulation is the `b3GpuRigidBodyPipeline` class [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:65-114](). It manages the high-level execution flow, coordinating between collision detection and dynamics.

### Simulation Flow
1.  **Integrate Transforms**: Updates body positions and orientations based on velocities [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:525-546]().
2.  **Update AABBs**: Recomputes world-space axis-aligned bounding boxes for the broadphase [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:548-570]().
3.  **Broadphase**: Identifies potentially overlapping pairs of objects.
4.  **Narrowphase**: Performs exact collision detection and generates contact manifolds.
5.  **Solver**: Resolves constraints (contacts and joints) to compute new velocities.

### Pipeline Data Flow
The following diagram illustrates the relationship between the C++ management classes and their corresponding OpenCL kernel implementations.

**GPU Pipeline Class Associations**
```mermaid
graph TD
    subgraph "Host (C++) Space"
        Pipeline["b3GpuRigidBodyPipeline"]
        Broadphase["b3GpuBroadphaseInterface"]
        Narrowphase["b3GpuNarrowPhase"]
        Solver["b3GpuPgsContactSolver"]
    end

    subgraph "GPU (OpenCL) Kernel Space"
        K_Integrate["integrateTransformsKernel"]
        K_AABB["initializeGpuAabbsFull"]
        K_SAP["computePairsKernelLocalSharedMemory"]
        K_SAT["findSeparatingAxisKernel"]
        K_Solve["BatchSolveKernelContact"]
    end

    Pipeline --> K_Integrate
    Pipeline --> K_AABB
    Broadphase --> K_SAP
    Narrowphase --> K_SAT
    Solver --> K_Solve
    
    Pipeline -.-> Broadphase
    Pipeline -.-> Narrowphase
    Pipeline -.-> Solver
```
Sources: [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:65-114](), [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp:131-142](), [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp:162-164](), [src/Bullet3OpenCL/RigidBody/b3Solver.cpp:130-131]()

---

## GPU Broadphase

Bullet 3 provides several GPU-accelerated broadphase implementations to generate `b3BroadphasePair` lists.

### Sweep and Prune (SAP)
Implemented in `b3GpuSapBroadphase`, this uses a parallelized version of the 3D Sweep and Prune algorithm [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp:58-90](). It supports several kernel types, including:
*   `B3_GPU_SAP_KERNEL_LOCAL_SHARED_MEMORY`: Uses GPU local memory to optimize axis overlap tests [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp:131-135]().
*   `B3_GPU_SAP_KERNEL_BRUTE_FORCE_GPU`: A simple parallel O(N²) implementation for comparison [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp:115-119]().

### Parallel Linear BVH (PLBVH)
The `b3GpuParallelLinearBvh` class implements a Bounding Volume Hierarchy that is reconstructed every frame [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp:108-110]().
1.  **Morton Encoding**: Assigns Z-curve codes to AABB centers [src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvh.cl:116-152]().
2.  **Radix Sort**: Sorts objects by Morton code to ensure spatial locality [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp:143-145]().
3.  **Tree Construction**: Builds a binary radix tree in parallel [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp:122-123]().

Sources: [src/Bullet3OpenCL/BroadphaseCollision/b3GpuSapBroadphase.cpp:108-142](), [src/Bullet3OpenCL/BroadphaseCollision/b3GpuParallelLinearBvh.cpp:19-84](), [src/Bullet3OpenCL/BroadphaseCollision/kernels/parallelLinearBvh.cl:43-77]()

---

## GPU Narrowphase

The narrowphase system, primarily managed by `GpuSatCollision`, focuses on Convex Hull vs. Convex Hull collisions using the Separating Axis Theorem (SAT).

### SAT Implementation
The SAT implementation identifies the axis of minimum penetration [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp:162-170]().
*   **Vertex-Face Tests**: Checks normals of faces on body A against body B and vice versa.
*   **Edge-Edge Tests**: Checks cross products of edges from both bodies.
*   **Clipping**: Once a separating axis is found, the system clips the "incident" face against the "reference" face to generate a contact manifold [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.h:216-219]().

### MPR (Minkowski Portal Refinement)
For edge-edge cases or when enabled via `useMprGpu`, the pipeline can use the MPR algorithm for penetration depth and contact point calculation [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp:138-154]().

Sources: [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp:16-28](), [src/Bullet3OpenCL/NarrowphaseCollision/b3ConvexHullContact.cpp:162-171](), [src/Bullet3OpenCL/NarrowphaseCollision/kernels/satClipHullContacts.h:84-106]()

---

## GPU Solvers

Bullet 3 implements parallel constraint solvers to handle the high volume of contacts generated on the GPU.

### PGS and Jacobi Solvers
*   **b3GpuPgsContactSolver**: A Projected Gauss-Seidel solver that uses "batching" to solve independent constraints in parallel [src/Bullet3OpenCL/RigidBody/b3Solver.cpp:151-153]().
*   **b3GpuJacobiContactSolver**: A Jacobi-style solver which is inherently more parallel but typically requires more iterations for convergence [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:82]().

### Batching System
To avoid race conditions where multiple threads update the same body velocity, constraints are grouped into "batches" where no two constraints in a batch share a body [src/Bullet3OpenCL/RigidBody/b3Solver.cpp:151-161]().

**Solver Logic and Kernels**
```mermaid
graph LR
    subgraph "Solver Stages"
        Setup["SetSortDataKernel"]
        Batch["CreateBatches"]
        Contact["BatchSolveKernelContact"]
        Friction["BatchSolveKernelFriction"]
    end

    subgraph "Data Entities"
        Pairs["b3BroadphasePair"]
        Contacts["b3Contact4"]
        SortData["b3SortData"]
    end

    Pairs --> Setup
    Setup --> SortData
    SortData --> Batch
    Batch --> Contact
    Contact --> Friction
    Friction --> Contacts
```
Sources: [src/Bullet3OpenCL/RigidBody/b3Solver.cpp:127-143](), [src/Bullet3OpenCL/RigidBody/b3Solver.cpp:151-161]()

---

## Infrastructure and Clew

### Clew Dynamic Loader
To prevent hard dependencies on OpenCL runtimes at compile time, Bullet uses **clew** (OpenCL Extension Wrangler) [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp:93-127](). Clew dynamically loads `OpenCL.dll` (Windows), `OpenCL.framework` (macOS), or `libOpenCL.so` (Linux) at runtime.

### Utility Classes
*   **b3OpenCLUtils**: Provides helper functions for compiling kernels from strings and managing OpenCL contexts/devices [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp:189-209]().
*   **b3OpenCLArray**: A template class that mirrors `btAlignedObjectArray` but resides in GPU memory, handling synchronization and data transfer [src/Bullet3OpenCL/ParallelPrimitives/b3OpenCLArray.h]().
*   **b3LauncherCL**: A wrapper for setting OpenCL kernel arguments and dispatching workgroups [src/Bullet3OpenCL/ParallelPrimitives/b3LauncherCL.h]().

Sources: [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp:93-127](), [src/Bullet3OpenCL/Initialize/b3OpenCLUtils.cpp:159-187](), [src/Bullet3OpenCL/RigidBody/b3GpuRigidBodyPipeline.cpp:77-80]()

---

# Page: Serialization and File I/O

# Serialization and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/ConvexDecomposition/CMakeLists.txt](Extras/ConvexDecomposition/CMakeLists.txt)
- [Extras/GIMPACTUtils/CMakeLists.txt](Extras/GIMPACTUtils/CMakeLists.txt)
- [Extras/HACD/CMakeLists.txt](Extras/HACD/CMakeLists.txt)
- [Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h](Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h)
- [Extras/InverseDynamics/CMakeLists.txt](Extras/InverseDynamics/CMakeLists.txt)
- [Extras/Serialize/BlenderSerialize/bBlenderFile.cpp](Extras/Serialize/BlenderSerialize/bBlenderFile.cpp)
- [Extras/Serialize/BulletFileLoader/CMakeLists.txt](Extras/Serialize/BulletFileLoader/CMakeLists.txt)
- [Extras/Serialize/BulletFileLoader/autogenerated/bullet.h](Extras/Serialize/BulletFileLoader/autogenerated/bullet.h)
- [Extras/Serialize/BulletFileLoader/bChunk.cpp](Extras/Serialize/BulletFileLoader/bChunk.cpp)
- [Extras/Serialize/BulletFileLoader/bChunk.h](Extras/Serialize/BulletFileLoader/bChunk.h)
- [Extras/Serialize/BulletFileLoader/bDNA.cpp](Extras/Serialize/BulletFileLoader/bDNA.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.cpp](Extras/Serialize/BulletFileLoader/bFile.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.h](Extras/Serialize/BulletFileLoader/bFile.h)
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp](Extras/Serialize/BulletFileLoader/btBulletFile.cpp)
- [Extras/Serialize/BulletFileLoader/btBulletFile.h](Extras/Serialize/BulletFileLoader/btBulletFile.h)
- [Extras/Serialize/BulletWorldImporter/CMakeLists.txt](Extras/Serialize/BulletWorldImporter/CMakeLists.txt)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h)
- [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.h](Extras/Serialize/BulletWorldImporter/btWorldImporter.h)
- [Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt](Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt)
- [Extras/Serialize/makesdna/makesdna.cpp](Extras/Serialize/makesdna/makesdna.cpp)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/saveRestoreState.py](examples/pybullet/examples/saveRestoreState.py)
- [setup.py](setup.py)
- [src/BulletInverseDynamics/CMakeLists.txt](src/BulletInverseDynamics/CMakeLists.txt)
- [src/BulletSoftBody/btSoftBodyData.h](src/BulletSoftBody/btSoftBodyData.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.cpp](src/LinearMath/btSerializer.cpp)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)

</details>



This page provides a high-level overview of Bullet Physics' serialization and file I/O capabilities. It covers the `.bullet` binary file format, the underlying DNA-based system for data structure definition, and various importers for loading physics worlds. It also touches upon the save/restore state mechanism available in pybullet for simulation checkpointing.

For detailed information on each topic, please refer to the linked child pages.

## Bullet Binary File Format and DNA System

Bullet Physics utilizes a custom binary file format, typically with a `.bullet` extension, for efficient storage and loading of physics worlds. A key aspect of this format is its "DNA" (Data-block New Allocation) system, which enables forward and backward compatibility across different Bullet versions and architectures (e.g., 32-bit vs. 64-bit, float vs. double precision, different endianness).

The DNA system essentially stores the data layout (structure definitions) within the `.bullet` file itself. This allows the Bullet File Loader to interpret the serialized data correctly, even if the memory layout of structures has changed in newer Bullet versions or differs due to platform specifics.

The core components involved in serialization are:
- `btSerializer`: An abstract base class defining the interface for serialization [src/LinearMath/btSerializer.h:65-99]().
- `btDefaultSerializer`: The concrete implementation of `btSerializer` used for writing `.bullet` files [src/LinearMath/btSerializer.h:154-182](). It manages memory chunks (`btChunk`) and maps old pointers to new ones during serialization.
- `btChunk`: Represents a block of serialized data within the `.bullet` file, containing metadata like chunk code, length, original pointer, and DNA type index [src/LinearMath/btSerializer.h:47-55]().
- `sBulletDNAstr` and `sBulletDNAstr64`: Global character arrays containing the DNA strings (structure definitions) for 32-bit and 64-bit architectures, respectively [src/LinearMath/btSerializer.cpp:1-124131](). These are generated by the `makesdna` tool.

For details on the `.bullet` file structure, the DNA system, and the `makesdna` tool, see [Bullet File Format and DNA System](#8.1).

Sources:
- [src/LinearMath/btSerializer.h:47-55]()
- [src/LinearMath/btSerializer.h:65-99]()
- [src/LinearMath/btSerializer.h:154-182]()
- [src/LinearMath/btSerializer.cpp:1-124131]()

## World Importers and State Persistence

Bullet Physics provides several mechanisms for loading physics worlds and managing simulation states.

### Bullet World Importers

The primary way to load `.bullet` files back into a Bullet dynamics world is through the `btBulletWorldImporter` and `btMultiBodyWorldImporter` classes.
- `btBulletWorldImporter`: This class is responsible for reading the `.bullet` file, parsing its DNA, and reconstructing the collision shapes, rigid bodies, constraints, and other components into a `btDynamicsWorld` [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:29-30](). It handles the conversion of serialized data (which might be from a different Bullet version or architecture) into the current runtime data structures.
- `btMultiBodyWorldImporter`: An extension of `btBulletWorldImporter` specifically designed to import worlds containing `btMultiBody` objects.

The `bParse::btBulletFile` class [Extras/Serialize/BulletFileLoader/btBulletFile.h]() is a low-level component used by the importers to read and interpret the raw binary data from the `.bullet` file, including the DNA information.

### XML World Importer

In addition to the binary `.bullet` format, Bullet Physics also supports an XML-based world importer. This provides a human-readable alternative for defining and loading physics scenes, although it might be less efficient for large, complex worlds compared to the binary format.

### pybullet Save/Restore State

For Python users, `pybullet` offers a convenient API for saving and restoring the entire state of a simulation. This is particularly useful for:
- Checkpointing simulations to resume later.
- Exploring different scenarios from a common starting point.
- Debugging and reproducing issues.

The `saveState()` and `restoreState()` functions in `pybullet` capture and apply the complete simulation state, including positions, velocities, and other properties of all physics objects.

For detailed usage of `btBulletWorldImporter`, `btMultiBodyWorldImporter`, the XML importer, and the `pybullet` save/restore state API, see [World Importers and State Persistence](#8.2).

Sources:
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:29-30]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.h]()
- [examples/pybullet/examples/saveRestoreState.py]()

### Serialization and Deserialization Process

The following diagram illustrates the high-level flow of serialization and deserialization in Bullet Physics:

```mermaid
graph TD
    A[Physics World Objects] -->|`btDefaultSerializer::serialize`| B(btChunk Data Blocks)
    B -->|`btDefaultSerializer::writeDNA`| C(DNA1 Chunk)
    C --> D{`.bullet` File}
    B --> D
    D -->|`bParse::btBulletFile::parse`| E(Parsed btChunk Data)
    E --> F(File DNA)
    F --> G{`btBulletWorldImporter::convertAllObjects`}
    E --> G
    G --> H[Reconstructed Physics World Objects]

    subgraph Serialization
        A
        B
        C
        D
    end

    subgraph Deserialization
        D
        E
        F
        G
        H
    end
```
**Diagram 1: High-Level Serialization and Deserialization Flow**

Sources:
- [src/LinearMath/btSerializer.h]()
- [src/LinearMath/btbtSerializer.cpp]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp]()

### Key Classes and Their Relationships

The following diagram shows the relationships between the main classes involved in Bullet's serialization and file I/O.

```mermaid
classDiagram
    direction LR

    class btSerializer {
        <<interface>>
        +getBufferPointer()
        +getCurrentBufferSize()
        +allocate(size_t, int)
        +finalizeChunk(btChunk*, const char*, int, void*)
        +findPointer(void*)
        +getUniquePointer(void*)
        +startSerialization()
        +finishSerialization()
        +findNameForPointer(const void*)
        +registerNameForPointer(const void*, const char*)
        +serializeName(const char*)
        +getSerializationFlags()
        +setSerializationFlags(int)
        +getNumChunks()
        +getChunk(int)
    }

    class btDefaultSerializer {
        +btDefaultSerializer()
        +~btDefaultSerializer()
        -mTypes
        -mStructs
        -mTlens
        -mStructReverse
        -mTypeLookup
        -m_chunkP
        -m_nameMap
        -m_uniquePointers
        -m_uniqueIdGenerator
        -m_totalSize
        -m_buffer
        -m_ownsBuffer
        -m_currentSize
        -m_dna
        -m_dnaLength
        -m_serializationFlags
        -m_chunkPtrs
        -findPointer(void*)
        -writeDNA()
        -getReverseType(const char*)
        -initDNA(const char*, int)
    }

    class btChunk {
        +m_chunkCode: int
        +m_length: int
        +m_oldPtr: void*
        +m_dna_nr: int
        +m_number: int
    }

    class bParse::btBulletFile {
        +btBulletFile(const char*)
        +btBulletFile(char*, int)
        +~btBulletFile()
        +parse(int verboseMode)
        +getFlags()
        +getFileDNA()
        +preSwap()
        +writeFile(const char*)
        -mOwnsBuffer
        -mFileBuffer
        -mFileLen
        -mVersion
        -mDataStart
        -mFileDNA: bDNA*
        -mMemoryDNA: bDNA*
        -mFlags
        -m_headerString
        -m_DnaCopy
        -m_dataBlocks
        -m_chunkPtrPtrMap
        -mLibPointers
        -m_chunks
        -m_contactManifolds
        -m_multiBodies
        -m_multiBodyLinkColliders
        -m_softBodies
        -m_rigidBodies
        -m_dynamicsWorldInfo
        -m_constraints
        -m_bvhs
        -m_triangleInfoMaps
        -m_collisionObjects
        -m_collisionShapes
        -parseHeader()
        -ok()
        -setFileDNA(int, char*, int)
        -parseInternal(int, char*, int)
        -parseData()
        -addDataBlock(char*)
        -writeDNA(FILE*)
    }

    class bParse::bDNA {
        +init(char*, int, bool)
        +dumpTypeDefinitions()
        +getNumNames()
        +getName(int)
    }

    class btWorldImporter {
        +btWorldImporter(btDynamicsWorld*)
        +~btWorldImporter()
        +loadFile(const char*)
        +loadFileFromMemory(char*, int)
        +loadFileFromMemory(bParse::btBulletFile*)
        +convertAllObjects(bParse::btBulletFile*)
        +setDynamicsWorldInfo(const btVector3&, const btContactSolverInfo&)
        +createOptimizedBvh()
        +convertCollisionShape(btCollisionShapeData*)
        +duplicateName(const char*)
        -m_dynamicsWorld
        -m_verboseMode
        -m_shapeMap
        -m_bodyMap
        -m_bvhMap
        -m_objectNameMap
        -m_nameShapeMap
    }

    class btBulletWorldImporter {
        +btBulletWorldImporter(btDynamicsWorld*)
        +~btBulletWorldImporter()
        +loadFile(const char*, const char*)
        +loadFileFromMemory(char*, int)
        +loadFileFromMemory(bParse::btBulletFile*)
        +convertAllObjects(bParse::btBulletFile*)
    }

    class btMultiBodyWorldImporter {
        +btMultiBodyWorldImporter(btMultiBodyDynamicsWorld*)
        +~btMultiBodyWorldImporter()
        +convertAllObjects(bParse::btBulletFile*)
    }

    btSerializer <|-- btDefaultSerializer
    btDefaultSerializer ..> btChunk
    btDefaultSerializer ..> bParse::bDNA
    bParse::btBulletFile ..> bParse::bDNA
    bParse::btBulletFile ..> btChunk
    btWorldImporter <|-- btBulletWorldImporter
    btBulletWorldImporter ..> bParse::btBulletFile
    btWorldImporter <|-- btMultiBodyWorldImporter
    btMultiBodyWorldImporter ..> bParse::btBulletFile
```
**Diagram 2: Serialization and Deserialization Class Diagram**

Sources:
- [src/LinearMath/btSerializer.h]()
- [src/LinearMath/btSerializer.cpp]()
- [Extras/Serialize/BulletFileLoader/bFile.h]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp]()
- [Extras/Serialize/BulletFileLoader/bDNA.h]()
- [Extras/Serialize/BulletFileLoader/bDNA.cpp]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.h]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp]()
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.h]()
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp]()
- [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.h]()
- [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp]()

---

# Page: Bullet File Format and DNA System

# Bullet File Format and DNA System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/Serialize/BlenderSerialize/bBlenderFile.cpp](Extras/Serialize/BlenderSerialize/bBlenderFile.cpp)
- [Extras/Serialize/BulletFileLoader/autogenerated/bullet.h](Extras/Serialize/BulletFileLoader/autogenerated/bullet.h)
- [Extras/Serialize/BulletFileLoader/bChunk.cpp](Extras/Serialize/BulletFileLoader/bChunk.cpp)
- [Extras/Serialize/BulletFileLoader/bChunk.h](Extras/Serialize/BulletFileLoader/bChunk.h)
- [Extras/Serialize/BulletFileLoader/bDNA.cpp](Extras/Serialize/BulletFileLoader/bDNA.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.cpp](Extras/Serialize/BulletFileLoader/bFile.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.h](Extras/Serialize/BulletFileLoader/bFile.h)
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp](Extras/Serialize/BulletFileLoader/btBulletFile.cpp)
- [Extras/Serialize/BulletFileLoader/btBulletFile.h](Extras/Serialize/BulletFileLoader/btBulletFile.h)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.h](Extras/Serialize/BulletWorldImporter/btWorldImporter.h)
- [Extras/Serialize/makesdna/makesdna.cpp](Extras/Serialize/makesdna/makesdna.cpp)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [setup.py](setup.py)
- [src/BulletSoftBody/btSoftBodyData.h](src/BulletSoftBody/btSoftBodyData.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.cpp](src/LinearMath/btSerializer.cpp)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)

</details>



The Bullet Physics Library uses a custom binary file format, `.bullet`, for serializing and deserializing physics worlds. This format is designed for efficiency and, crucially, for forward and backward compatibility through its "DNA" system. This page details the structure of the `.bullet` file, the DNA system that enables compatibility, the core serialization classes, the layout of data chunks, and the `makesdna` tool used to generate the DNA strings.

## Purpose and Scope

The `.bullet` file format allows for saving and loading the state of a Bullet physics simulation, including rigid bodies, collision shapes, constraints, and soft bodies. The primary challenge in binary serialization is maintaining compatibility across different versions of the library, different platforms (e.g., 32-bit vs. 64-bit, different endianness), and even different precision settings (float vs. double). Bullet addresses this through its "DNA" system, which is essentially a self-describing data format embedded within the `.bullet` file. This system allows the library to understand and adapt to the structure of data written by older or different versions of Bullet.

## The `.bullet` File Format

A `.bullet` file is a binary stream composed of a header followed by a series of data "chunks". The header contains metadata about the file, such as the Bullet version, endianness, and pointer size. The data chunks store the serialized Bullet objects and a crucial "DNA1" chunk that describes the data structures used in the file.

### File Header

The file header is 12 bytes long [src/LinearMath/btSerializer.h:101-101] and contains information about the file's characteristics:
- **Magic Number**: "BULLET " [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:46-46]
- **Precision**: 'd' for double precision, 'f' for float precision [Extras/Serialize/BulletFileLoader/bFile.cpp:140-143]
- **Pointer Size**: '-' for 64-bit pointers, '+' for 32-bit pointers [Extras/Serialize/BulletFileLoader/bFile.cpp:156-164]
- **Endianness**: 'V' for little-endian, 'v' for big-endian [Extras/Serialize/BulletFileLoader/bFile.cpp:166-172]
- **Version**: A 3-digit integer representing the Bullet version (e.g., "276" for Bullet 2.76, "327" for Bullet 3.27) [Extras/Serialize/BulletFileLoader/bFile.cpp:145-146]. The current version is defined in `VERSION` [VERSION:1-1] and `BT_BULLET_VERSION` [src/LinearMath/btScalar.h:28-28].

The `bFile::parseHeader()` function [Extras/Serialize/BulletFileLoader/bFile.cpp:124-175]() is responsible for reading and interpreting this header information.

### Data Chunks (`btChunk`)

The main content of a `.bullet` file consists of a sequence of `btChunk` structures [src/LinearMath/btSerializer.h:47-55](). Each `btChunk` describes a block of serialized data:
- `m_chunkCode`: An integer identifier for the type of data stored in the chunk (e.g., `BT_RIGIDBODY_CODE`, `BT_SHAPE_CODE`, `BT_DNA_CODE`) [src/LinearMath/btSerializer.h:108-124]().
- `m_length`: The size of the data block in bytes.
- `m_oldPtr`: The original memory address of the object when it was serialized. This is used for pointer remapping during deserialization.
- `m_dna_nr`: An index into the DNA structure definitions, indicating the type of the serialized object.
- `m_number`: The number of elements in the data block (e.g., for arrays).

The `bParse::btBulletFile` class [Extras/Serialize/BulletFileLoader/btBulletFile.h]() is responsible for parsing these chunks. The `btBulletFile::parseData()` method [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:104-247]() iterates through the file buffer, identifies chunks, and extracts their metadata.

#### Chunk Layout
The layout of a chunk in the file is handled by `bChunkInd` [Extras/Serialize/BulletFileLoader/bChunk.h:30-36]() and `ChunkUtils::getNextBlock` [Extras/Serialize/BulletFileLoader/bChunk.cpp:10-30](). The `bChunkInd` structure mirrors `btChunk` but is used internally by the `bParse` library.

## The DNA System

The DNA system is the cornerstone of Bullet's serialization compatibility. It allows Bullet to read `.bullet` files created with different versions or configurations by providing a self-contained description of the data structures within the file.

### How it Works

1.  **Serialization**: When a Bullet world is serialized, the `btDefaultSerializer` [src/LinearMath/btSerializer.h:154-182]() generates a "DNA1" chunk. This chunk contains a complete description of all the C++ data structures (structs and classes) that were serialized, including their member names, types, and offsets. This description is essentially a string representation of the C++ type definitions.
2.  **Deserialization**: When a `.bullet` file is loaded, the `btBulletFile` [Extras/Serialize/BulletFileLoader/btBulletFile.h]() first reads the "DNA1" chunk. It then compares this embedded DNA (the "file DNA") with the DNA of the currently running Bullet library (the "memory DNA").
3.  **Remapping**: If there are differences (e.g., a struct member was added, removed, or its type changed), the `bDNA` class [Extras/Serialize/BulletFileLoader/bDNA.h]() uses this information to remap the data from the file's structure to the current library's structure. This involves adjusting offsets, converting types (e.g., float to double), and handling missing or new members.

This dynamic remapping ensures that even if the internal C++ structures evolve, older `.bullet` files can still be loaded, and newer files can potentially be loaded by older versions (though with potential data loss for new features).

### `bDNA` Class

The `bDNA` class [Extras/Serialize/BulletFileLoader/bDNA.h]() is central to the DNA system. It stores and manages the type definitions.
-   `init(char* dnaBuffer, int dnalen, bool swap)` [Extras/Serialize/BulletFileLoader/bDNA.cpp:100-100](): Initializes the DNA from a buffer, handling endianness swapping if necessary.
-   It maintains lists of type names, struct names, and their corresponding lengths and member definitions.
-   `get
Struct` [Extras/Serialize/BulletFileLoader/bDNA.cpp:200-200](): Retrieves the definition of a struct by its name.
-   `get
Type` [Extras/Serialize/BulletFileLoader/bDNA.cpp:205-205](): Retrieves the definition of a type by its name.

### DNA Strings (`sBulletDNAstr`, `sBulletDNAstr64`)

The DNA strings are hardcoded into the Bullet library. There are two main strings:
-   `sBulletDNAstr`: For 32-bit systems [src/LinearMath/btSerializer.cpp:1-1]().
-   `sBulletDNAstr64`: For 64-bit systems [src/LinearMath/btSerializer.h:29-30]().

These strings are byte arrays that represent the serialized structure definitions of all relevant Bullet classes and structs. They are generated by the `makesdna` tool.

## Serialization Classes

### `btSerializer`

The `btSerializer` is an abstract base class [src/LinearMath/btSerializer.h:65-98]() that defines the interface for serializing Bullet objects. Key methods include:
-   `allocate(size_t size, int numElements)`: Allocates a chunk of memory for serialization.
-   `finalizeChunk(btChunk* chunk, const char* structType, int chunkCode, void* oldPtr)`: Finalizes a chunk after data has been written.
-   `findPointer(void* oldPtr)`: Used during serialization to map old pointers to new serialized addresses.
-   `startSerialization()` and `finishSerialization()`: Manage the serialization process.
-   `writeDNA()`: Writes the DNA chunk to the buffer.

### `btDefaultSerializer`

`btDefaultSerializer` [src/LinearMath/btSerializer.h:154-182]() is the concrete implementation of `btSerializer`. It manages the internal buffer where serialized data is stored and handles the mapping of pointers and names.
-   It uses `btAlignedObjectArray` and `btHashMap` for efficient storage and lookup of types, structs, and pointers.
-   `initDNA(const char* bdnaOrg, int dnalen)` [src/LinearMath/btSerializer.h:209-221](): Initializes the serializer's internal memory DNA from the provided DNA string.
-   `writeDNA()` [src/LinearMath/btSerializer.h:193-197](): Serializes the DNA information into a `BT_DNA_CODE` chunk.

## Deserialization Classes

### `btBulletFile`

The `bParse::btBulletFile` class [Extras/Serialize/BulletFileLoader/btBulletFile.h]() is responsible for loading and parsing `.bullet` files.
-   It reads the file header and determines the file's characteristics (endianness, pointer size, precision).
-   It parses the data chunks, including the crucial "DNA1" chunk.
-   It uses the `bDNA` class to interpret the file's data structures.
-   `parseData()` [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:104-247]() iterates through the chunks, reads the raw data, and stores it in internal lists (e.g., `m_rigidBodies`, `m_collisionShapes`).

### `btBulletWorldImporter`

The `btBulletWorldImporter` class [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h]() is responsible for converting the raw data parsed by `btBulletFile` into live Bullet physics objects.
-   `loadFile(const char* fileName, const char* preSwapFilenameOut)` [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:38-55]() and `loadFileFromMemory(bParse::btBulletFile* bulletFile2)` [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:68-84]() are the entry points for loading a `.bullet` file.
-   `convertAllObjects(bParse::btBulletFile* bulletFile2)` [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:86-290]() iterates through the serialized data (collision shapes, rigid bodies, constraints, etc.) and reconstructs the corresponding Bullet objects.
-   It uses internal maps (`m_shapeMap`, `m_bodyMap`) to keep track of created objects and their original pointers, allowing for correct reconstruction of relationships between objects.

## `makesdna` Tool

The `makesdna` tool [Extras/Serialize/makesdna/makesdna.cpp]() is a utility program that generates the `sBulletDNAstr` and `sBulletDNAstr64` arrays. It does this by parsing the Bullet C++ header files and extracting the definitions of structs and classes.

### Generation Process

1.  **Parsing Headers**: `makesdna` reads Bullet's header files (e.g., `btCollisionShape.h`, `btRigidBody.h`, `btSoftBody.h`).
2.  **Extracting Structure Information**: For each relevant struct or class, it extracts:
    -   Its name.
    -   The names and types of its member variables.
    -   The size and alignment of each member.
3.  **Generating DNA String**: It then formats this information into a compact, self-describing string (the DNA string). This string includes:
    -   A list of all type names (e.g., "int", "float", "btVector3").
    -   A list of all struct names.
    -   For each struct, a list of its member types and names.
4.  **Output**: The tool outputs this DNA string as a C++ byte array, which is then compiled into `src/LinearMath/btSerializer.cpp` as `sBulletDNAstr` and `sBulletDNAstr64`.

This automated process ensures that the embedded DNA accurately reflects the current state of the Bullet data structures, facilitating robust serialization.

## Data Flow Diagram

```mermaid
graph TD
    subgraph Serialization
        A[Bullet Physics World] --> B(btDefaultSerializer::startSerialization)
        B --> C{Serialize Objects}
        C --> D[btChunk (Data Blocks)]
        C --> E[btDefaultSerializer::writeDNA]
        E --> F[btChunk (DNA1 Block)]
        D & F --> G[Binary .bullet File]
    end

    subgraph Deserialization
        H[Binary .bullet File] --> I(bParse::btBulletFile::parseHeader)
        I --> J(bParse::btBulletFile::parseData)
        J --> K{Read Chunks}
        K --> L[btChunk (DNA1 Block)]
        K --> M[btChunk (Data Blocks)]
        L --> N(bDNA::init - File DNA)
        O[Current Bullet Library] --> P(bDNA::init - Memory DNA)
        N & P --> Q{Compare DNA & Remap}
        M & Q --> R(btBulletWorldImporter::convertAllObjects)
        R --> S[Reconstructed Bullet Physics World]
    end

    subgraph DNA Generation
        T[Bullet C++ Header Files] --> U(makesdna Tool)
        U --> V[sBulletDNAstr / sBulletDNAstr64 (C++ Byte Arrays)]
        V --> W[src/LinearMath/btSerializer.cpp]
        W --> O
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
    style T fill:#f9f,stroke:#333,stroke-width:2px
    style W fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 1: Bullet File Format and DNA System Data Flow**

Sources:
- [src/LinearMath/btSerializer.h:47-55]()
- [src/LinearMath/btSerializer.h:101-101]()
- [src/LinearMath/btSerializer.h:108-124]()
- [src/LinearMath/btSerializer.h:154-182]()
- [src/LinearMath/btSerializer.h:193-197]()
- [src/LinearMath/btSerializer.h:209-221]()
- [src/LinearMath/btSerializer.cpp:1-1]()
- [src/LinearMath/btSerializer.h:29-30]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp:124-175]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp:140-143]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp:145-146]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp:156-164]()
- [Extras/Serialize/BulletFileLoader/bFile.cpp:166-172]()
- [Extras/Serialize/BulletFileLoader/bChunk.h:30-36]()
- [Extras/Serialize/BulletFileLoader/bChunk.cpp:10-30]()
- [Extras/Serialize/BulletFileLoader/bDNA.h]()
- [Extras/Serialize/BulletFileLoader/bDNA.cpp:100-100]()
- [Extras/Serialize/BulletFileLoader/bDNA.cpp:200-200]()
- [Extras/Serialize/BulletFileLoader/bDNA.cpp:205-205]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.h]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:46-46]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:104-247]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:38-55]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:68-84]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:86-290]()
- [Extras/Serialize/makesdna/makesdna.cpp]()
- [VERSION:1-1]()
- [src/LinearMath/btScalar.h:28-28]()

## Key Classes and Their Relationships

```mermaid
classDiagram
    direction LR

    class btSerializer {
        <<interface>>
        +allocate(size_t, int) btChunk*
        +finalizeChunk(btChunk*, const char*, int, void*)
        +findPointer(void*) void*
        +getUniquePointer(void*) void*
        +startSerialization()
        +finishSerialization()
        +writeDNA()
        +getBufferPointer() const unsigned char*
        +getCurrentBufferSize() const int
        +findNameForPointer(const void*) const char*
        +registerNameForPointer(const void*, const char*)
        +serializeName(const char*)
        +getSerializationFlags() const int
        +setSerializationFlags(int)
        +getNumChunks() const int
        +getChunk(int) const btChunk*
    }

    class btDefaultSerializer {
        -mTypes: btAlignedObjectArray<char*>
        -mStructs: btAlignedObjectArray<short*>
        -mTlens: btAlignedObjectArray<short>
        -mTypeLookup: btHashMap<btHashString, int>
        -m_chunkP: btHashMap<btHashPtr, void*>
        -m_nameMap: btHashMap<btHashPtr, const char*>
        -m_uniquePointers: btHashMap<btHashPtr, btPointerUid>
        -m_totalSize: int
        -m_buffer: unsigned char*
        -m_dna: void*
        -m_dnaLength: int
        -m_serializationFlags: int
        -m_chunkPtrs: btAlignedObjectArray<btChunk*>
        +btDefaultSerializer()
        +~btDefaultSerializer()
        +allocate(size_t, int) btChunk*
        +finalizeChunk(btChunk*, const char*, int, void*)
        +findPointer(void*) void*
        +getUniquePointer(void*) void*
        +startSerialization()
        +finishSerialization()
        +writeDNA()
        +getBufferPointer() const unsigned char*
        +getCurrentBufferSize() const int
        +findNameForPointer(const void*) const char*
        +registerNameForPointer(const void*, const char*)
        +serializeName(const char*)
        +getSerializationFlags() const int
        +setSerializationFlags(int)
        +getNumChunks() const int
        +getChunk(int) const btChunk*
        -initDNA(const char*, int)
        -getReverseType(const char*) const int
    }

    class bFile {
        -mOwnsBuffer: bool
        -mFileBuffer: char*
        -mFileLen: int
        -mVersion: int
        -mDataStart: int
        -mFileDNA: bDNA*
        -mMemoryDNA: bDNA*
        -mFlags: int
        -m_headerString: char[7]
        +bFile(const char*, const char[7])
        +bFile(char*, int, const char[7])
        +~bFile()
        +parseHeader()
        +ok() bool
        +setFileDNA(int, char*, int)
        +parseInternal(int, char*, int)
        +getFlags() int
    }

    class btBulletFile {
        -m_DnaCopy: char*
        -m_dataBlocks: btAlignedObjectArray<char*>
        -m_chunkPtrPtrMap: btHashMap<btHashPtr, bChunkInd>
        -mLibPointers: btHashMap<btHashPtr, bStructHandle*>
        -m_chunks: btAlignedObjectArray<bChunkInd>
        -m_contactManifolds: btAlignedObjectArray<bStructHandle*>
        -m_multiBodies: btAlignedObjectArray<bStructHandle*>
        -m_multiBodyLinkColliders: btAlignedObjectArray<bStructHandle*>
        -m_softBodies: btAlignedObjectArray<bStructHandle*>
        -m_rigidBodies: btAlignedObjectArray<bStructHandle*>
        -m_dynamicsWorldInfo: btAlignedObjectArray<bStructHandle*>
        -m_constraints: btAlignedObjectArray<bStructHandle*>
        -m_bvhs: btAlignedObjectArray<bStructHandle*>
        -m_triangleInfoMaps: btAlignedObjectArray<bStructHandle*>
        -m_collisionObjects: btAlignedObjectArray<bStructHandle*>
        -m_collisionShapes: btAlignedObjectArray<bStructHandle*>
        +btBulletFile()
        +btBulletFile(const char*)
        +btBulletFile(char*, int)
        +~btBulletFile()
        +parseData()
        +addDataBlock(char*)
        +writeFile(const char*)
        +preSwap()
        +getFileDNA() bDNA*
    }

    class bDNA {
        -mTypes: btAlignedObjectArray<char*>
        -mStructs: btAlignedObjectArray<short*>
        -mTlens: btAlignedObjectArray<short>
        -mTypeLookup: btHashMap<btHashString, int>
        -mStructReverse: btHashMap<btHashInt, int>
        -mNames: btAlignedObjectArray<char*>
        -mLengths: btAlignedObjectArray<int>
        -m_endianSwap: bool
        +bDNA()
        +~bDNA()
        +init(char*, int, bool)
        +getStruct(int) const char*
        +getType(int) const char*
        +getLength(int) const int
        +getNumTypes() const int
        +getNumStructs() const int
        +getNumNames() const int
        +getName(int) const char*
        +getStructType(int) const int
        +getStructLength(int) const int
        +getStructNumElem(int) const int
        +getStructName(int) const char*
        +getStructName(const char*) const int
        +getArraySize(const char*) const int
        +dumpTypeDefinitions()
    }

    class btBulletWorldImporter {
        -m_dynamicsWorld: btDynamicsWorld*
        -m_verboseMode: int
        -m_shapeMap: btHashMap<btHashPtr, btCollisionShape*>
        -m_bodyMap: btHashMap<btHashPtr, btRigidBody*>
        -m_bvhMap: btHashMap<btHashPtr, btOptimizedBvh*>
        -m_objectNameMap: btHashMap<btHashPtr, char*>
        -m_nameShapeMap: btHashMap<btHashString, btCollisionShape*>
        -m_nameBodyMap: btHashMap<btHashString, btRigidBody*>
        -m_nameConstraintMap: btHashMap<btHashString, btTypedConstraint*>
        -m_allocatedCollisionShapes: btAlignedObjectArray<btCollisionShape*>
        -m_allocatedRigidBodies: btAlignedObjectArray<btRigidBody*>
        -m_allocatedConstraints: btAlignedObjectArray<btTypedConstraint*>
        -m_allocatedBvhs: btAlignedObjectArray<btOptimizedBvh*>
        -m_allocatedNames: btAlignedObjectArray<char*>
        +btBulletWorldImporter(btDynamicsWorld*)
        +~btBulletWorldImporter()
        +loadFile(const char*, const char*) bool
        +loadFileFromMemory(char*, int) bool
        +loadFileFromMemory(bParse::btBulletFile*) bool
        +convertAllObjects(bParse::btBulletFile*) bool
        +createCollisionShape(const btCollisionShapeData*) btCollisionShape*
        +createRigidBody(bool, btRigidBodyConstructionInfo&) btRigidBody*
        +createOptimizedBvh() btOptimizedBvh*
        +createBvhTriangleMeshShape(btStridingMeshInterface*, btOptimizedBvh*) btBvhTriangleMeshShape*
        +createConvexHullShape(btStridingMeshInterface*) btConvexHullShape*
        +createCompoundShape() btCompoundShape*
        +createGImpactMeshShape(btStridingMeshInterface*) btGImpactMeshShape*
        +createSoftBody() btSoftBody*
        +createMultiBody() btMultiBody*
        +createMultiBodyLinkCollider() btMultiBodyLinkCollider*
        +createTypedConstraint(btTypedConstraint::ConstraintTypes, btRigidBody&, btRigidBody&, btTypedConstraintData&) btTypedConstraint*
        +setDynamicsWorldInfo(const btVector3&, const btContactSolverInfo&)
        +duplicateName(const char*) char*
        +getCollisionShapeByName(const char*) btCollisionShape*
        +getRigidBodyByName(const char*) btRigidBody*
        +getConstraintByName(const char*) btTypedConstraint*
    }

    class btChunk {
        +m_chunkCode: int
        +m_length: int
        +m_oldPtr: void*
        +m_dna_nr: int
        +m_number: int
    }

    class bChunkInd {
        +code: int
        +len: int
        +oldPtr: void*
        +dna_nr: int
        +nr: int
    }

    class makesdna {
        +main(int, char**) int
    }

    btSerializer <|-- btDefaultSerializer
    bFile <|-- btBulletFile
    btBulletFile ..> bDNA : uses
    btBulletWorldImporter ..> btBulletFile : loads from
    btBulletWorldImporter ..> btChunk : processes
    btBulletWorldImporter ..> bDNA : uses
    btDefaultSerializer ..> btChunk : creates
    btDefaultSerializer ..> bDNA : uses
    btChunk <.. bChunkInd : similar structure
    makesdna ..> bDNA : generates data for

```
**Diagram 2: Core Classes and Relationships**

Sources:
- [src/LinearMath/btSerializer.h:65-98]()
- [src/LinearMath/btSerializer.h:154-182]()
- [src/LinearMath/btSerializer.h:47-55]()
- [Extras/Serialize/BulletFileLoader/bFile.h]()
- [Extras/Serialize/BulletFileLoader/btBulletFile.h]()
- [Extras/Serialize/BulletFileLoader/bDNA.h]()
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h]()
- [Extras/Serialize/BulletFileLoader/bChunk.h:30-36]()
- [Extras/Serialize/makesdna/makesdna.cpp]()

---

# Page: World Importers and State Persistence

# World Importers and State Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extras/ConvexDecomposition/CMakeLists.txt](Extras/ConvexDecomposition/CMakeLists.txt)
- [Extras/GIMPACTUtils/CMakeLists.txt](Extras/GIMPACTUtils/CMakeLists.txt)
- [Extras/HACD/CMakeLists.txt](Extras/HACD/CMakeLists.txt)
- [Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h](Extras/InverseDynamics/BulletInverseDynamicsUtilsCommon.h)
- [Extras/InverseDynamics/CMakeLists.txt](Extras/InverseDynamics/CMakeLists.txt)
- [Extras/Serialize/BlenderSerialize/bBlenderFile.cpp](Extras/Serialize/BlenderSerialize/bBlenderFile.cpp)
- [Extras/Serialize/BulletFileLoader/CMakeLists.txt](Extras/Serialize/BulletFileLoader/CMakeLists.txt)
- [Extras/Serialize/BulletFileLoader/autogenerated/bullet.h](Extras/Serialize/BulletFileLoader/autogenerated/bullet.h)
- [Extras/Serialize/BulletFileLoader/bChunk.cpp](Extras/Serialize/BulletFileLoader/bChunk.cpp)
- [Extras/Serialize/BulletFileLoader/bChunk.h](Extras/Serialize/BulletFileLoader/bChunk.h)
- [Extras/Serialize/BulletFileLoader/bDNA.cpp](Extras/Serialize/BulletFileLoader/bDNA.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.cpp](Extras/Serialize/BulletFileLoader/bFile.cpp)
- [Extras/Serialize/BulletFileLoader/bFile.h](Extras/Serialize/BulletFileLoader/bFile.h)
- [Extras/Serialize/BulletFileLoader/btBulletFile.cpp](Extras/Serialize/BulletFileLoader/btBulletFile.cpp)
- [Extras/Serialize/BulletFileLoader/btBulletFile.h](Extras/Serialize/BulletFileLoader/btBulletFile.h)
- [Extras/Serialize/BulletWorldImporter/CMakeLists.txt](Extras/Serialize/BulletWorldImporter/CMakeLists.txt)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h](Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h)
- [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp](Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp)
- [Extras/Serialize/BulletWorldImporter/btWorldImporter.h](Extras/Serialize/BulletWorldImporter/btWorldImporter.h)
- [Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt](Extras/Serialize/BulletXmlWorldImporter/CMakeLists.txt)
- [Extras/Serialize/makesdna/makesdna.cpp](Extras/Serialize/makesdna/makesdna.cpp)
- [examples/pybullet/examples/saveRestoreState.py](examples/pybullet/examples/saveRestoreState.py)
- [src/BulletInverseDynamics/CMakeLists.txt](src/BulletInverseDynamics/CMakeLists.txt)
- [src/BulletSoftBody/btSoftBodyData.h](src/BulletSoftBody/btSoftBodyData.h)
- [src/LinearMath/btSerializer.cpp](src/LinearMath/btSerializer.cpp)

</details>



The Bullet Physics library provides a robust system for serializing and deserializing the simulation state. This system is built upon a binary DNA-based format that ensures cross-platform compatibility and forward/backward versioning. This page details the mechanisms for loading `.bullet` files using world importers and managing simulation snapshots via the pybullet state persistence API.

## World Importers

World importers are high-level utilities designed to reconstruct a `btDynamicsWorld` from serialized data. The core logic is split between a base class that manages Bullet object creation and specific implementations for different file formats or specialized world types.

### btWorldImporter

The `btWorldImporter` serves as the base class for all world import operations. It maintains internal maps and arrays to track allocated resources (shapes, bodies, constraints) to ensure proper memory management and object re-use during the import process [Extras/Serialize/BulletWorldImporter/btWorldImporter.h:32-33]().

Key responsibilities include:
*   **Resource Management**: Tracking `m_allocatedRigidBodies`, `m_allocatedCollisionShapes`, and `m_allocatedConstraints` for cleanup [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp:33-80]().
*   **Shape Conversion**: Providing a switch-based dispatcher `convertCollisionShape` that translates `btCollisionShapeData` structures into live `btCollisionShape` objects [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp:142-237]().
*   **Mesh Handling**: Reconstructing `btStridingMeshInterface` and `btTriangleIndexVertexArray` from serialized mesh data [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp:70-109]().

### btBulletWorldImporter

The `btBulletWorldImporter` is the primary implementation for loading native `.bullet` binary files. It utilizes `bParse::btBulletFile` to navigate the chunk-based DNA format [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:38-40]().

**Data Flow for Loading:**
1.  **File Parsing**: The importer loads the file into memory and uses `btBulletFile::parse()` to identify data chunks (RigidBodies, Shapes, Constraints) [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:69-74]().
2.  **BVH Reconstruction**: Optimized Bvhs for static meshes are deserialized first to support spatial queries [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:93-108]().
3.  **Shape Mapping**: Collision shapes are converted and stored in `m_shapeMap` to ensure that multiple bodies sharing the same shape reference a single instance [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:110-118]().
4.  **Dynamics Info**: Global world settings, such as gravity and solver parameters (e.g., `m_tau`, `m_erp`), are applied to the destination world [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:128-165]().

### btMultiBodyWorldImporter

For articulated systems using Featherstone's algorithm, `btMultiBodyWorldImporter` extends the standard importer to handle `btMultiBody` structures and their associated `btMultiBodyLinkCollider` objects [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp:17-22]().

It performs a "sync" operation to ensure that the internal state of multibodies (joint positions, velocities, and link transforms) matches the serialized state exactly [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp:107-172]().

**Import Logic Overview**
Title: Bullet World Import Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant BWI as btBulletWorldImporter
    participant BF as bParse::btBulletFile
    participant DW as btDynamicsWorld

    App->>BWI: loadFile("scene.bullet")
    BWI->>BF: new btBulletFile(fileName)
    BWI->>BF: parse(verboseMode)
    BF-->>BWI: Data Chunks (Shapes, Bodies, Constraints)
    
    loop For each Shape Chunk
        BWI->>BWI: convertCollisionShape()
    end

    loop For each RigidBody Chunk
        BWI->>DW: addRigidBody()
    end

    BWI->>DW: setGravity()
    BWI-->>App: Success/Failure
```
Sources: [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:38-84](), [Extras/Serialize/BulletWorldImporter/btWorldImporter.cpp:142-158]().

## State Persistence and Checkpointing

Bullet supports full simulation checkpointing, allowing users to save the entire state of the world and restore it later. This is critical for Reinforcement Learning (RL) and "What-If" analysis.

### pybullet saveState/restoreState

In the `pybullet` API, state persistence is handled via high-level commands that wrap the underlying serialization system.

| Function | Description | Entity Involved |
| :--- | :--- | :--- |
| `p.saveState()` | Captures the current simulation state in memory. | Returns a `stateId`. |
| `p.saveBullet(file)` | Serializes the current world to a `.bullet` file on disk. | `btDefaultSerializer` |
| `p.restoreState(stateId/fileName)` | Restores the world to a previously saved state. | `btBulletWorldImporter` |
| `p.removeState(stateId)` | Frees the memory associated with an in-memory snapshot. | `m_stateMap` |

The restoration process is designed to be deterministic. When `restoreState` is called, it synchronizes positions, orientations, linear/angular velocities, and even contact manifold information to ensure the simulation continues seamlessly [examples/pybullet/examples/saveRestoreState.py:86-108]().

### Contact Manifold Synchronization

A key challenge in state persistence is restoring the "warm-start" data in the constraint solver. The `btMultiBodyWorldImporter` includes a template function `syncContactManifolds` which:
1.  Forces an AABB update and broadphase pair computation [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp:54-55]().
2.  Iterates through existing manifolds in the dispatcher.
3.  Matches them against serialized manifold data using unique IDs (`m_uniqueId`) [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp:79-88]().
4.  Calls `existingManifold->deSerialize()` to restore contact points and impulses [Extras/Serialize/BulletWorldImporter/btMultiBodyWorldImporter.cpp:91]().

**System Architecture: Persistence Layer**
Title: Persistence Layer Entities
```mermaid
graph TD
    subgraph "Serialization Logic"
        A["btSerializer"] --> B["btDefaultSerializer"]
        B --> C[".bullet File"]
    end

    subgraph "Import Logic"
        D["bParse::bFile"] --> E["bParse::btBulletFile"]
        E --> F["btBulletWorldImporter"]
        F --> G["btMultiBodyWorldImporter"]
    end

    subgraph "Live World"
        H["btDynamicsWorld"]
        I["btMultiBodyDynamicsWorld"]
    end

    C -- "Loaded by" --> E
    F -- "Populates" --> H
    G -- "Populates" --> I
    H -- "Saved by" --> B
```
Sources: [src/LinearMath/btSerializer.cpp:1-10](), [Extras/Serialize/BulletFileLoader/btBulletFile.h:28-29](), [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.h:32-33]().

## Binary DNA System

The `.bullet` format is not a simple memory dump; it uses a **DNA (Structure Definition)** system. This allows Bullet to load files even if the data structures in the code have changed since the file was saved.

*   **makesdna**: A tool that scans Bullet header files and generates a `sBulletDNAstr` [Extras/Serialize/makesdna/makesdna.cpp:37-45](). This string contains the names, types, and offsets of all serializable classes.
*   **btSerializer**: The `btDefaultSerializer` uses this DNA to write "Chunks" of data. Each chunk includes a code (e.g., `BT_RIGIDBODY_CODE`), its length, and the original memory pointer [src/LinearMath/btSerializer.cpp:20-40]().
*   **bDNA**: When loading, the `bDNA` class compares the DNA stored in the file with the DNA of the current library. It identifies if structures are equal (`FDF_STRUCT_EQU`) or require pointer/offset fixups (`FDF_STRUCT_NEQU`) [Extras/Serialize/BulletFileLoader/bDNA.cpp:171-205]().

Sources: [Extras/Serialize/BulletFileLoader/bFile.cpp:124-175](), [Extras/Serialize/BulletFileLoader/btBulletFile.cpp:137-213](), [Extras/Serialize/BulletWorldImporter/btBulletWorldImporter.cpp:86-126](), [examples/pybullet/examples/saveRestoreState.py:63-136]().

---

# Page: LinearMath Utilities

# LinearMath Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [setup.py](setup.py)
- [src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h](src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h)
- [src/BulletCollision/CollisionShapes/btCompoundShape.cpp](src/BulletCollision/CollisionShapes/btCompoundShape.cpp)
- [src/BulletCollision/CollisionShapes/btCompoundShape.h](src/BulletCollision/CollisionShapes/btCompoundShape.h)
- [src/LinearMath/btAlignedAllocator.cpp](src/LinearMath/btAlignedAllocator.cpp)
- [src/LinearMath/btAlignedAllocator.h](src/LinearMath/btAlignedAllocator.h)
- [src/LinearMath/btMatrix3x3.h](src/LinearMath/btMatrix3x3.h)
- [src/LinearMath/btQuadWord.h](src/LinearMath/btQuadWord.h)
- [src/LinearMath/btQuaternion.h](src/LinearMath/btQuaternion.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/LinearMath/btTransform.h](src/LinearMath/btTransform.h)
- [src/LinearMath/btTransformUtil.h](src/LinearMath/btTransformUtil.h)
- [src/LinearMath/btVector3.h](src/LinearMath/btVector3.h)
- [src/btBulletDynamicsCommon.h](src/btBulletDynamicsCommon.h)

</details>



The `LinearMath` library serves as the foundational mathematical and utility layer for the entire Bullet Physics SDK. It provides SIMD-optimized data structures for linear algebra, custom memory allocators for alignment-sensitive hardware, and cross-platform profiling tools. Because it is used by `BulletCollision`, `BulletDynamics`, and `BulletSoftBody`, it is designed to be lightweight and have minimal external dependencies.

### Core Math Types and SIMD

At the heart of `LinearMath` are the geometric primitives used to represent 3D state. These types are designed to leverage SIMD intrinsics (SSE, NEON) to accelerate vector and matrix operations.

*   **`btScalar`**: A global type definition that can be toggled between `float` and `double` precision via the `USE_DOUBLE_PRECISION` CMake option [CMakeLists.txt:26-26]().
*   **`btVector3`**: A 3-component vector, though it is often padded to 4 components (`btScalar m_floats[4]`) to ensure 16-byte alignment for SIMD registers [src/LinearMath/btVector3.h:87-113]().
*   **`btMatrix3x3`**: Primarily used for rotations and inertia tensors, stored as an array of three `btVector3` rows [src/LinearMath/btMatrix3x3.h:52-52]().
*   **`btQuaternion`**: Inherits from `btQuadWord` to provide 4-element rotation representations [src/LinearMath/btQuaternion.h:49-50]().
*   **`btTransform`**: Combines a `btMatrix3x3` basis and a `btVector3` origin to represent a full rigid body pose.

For details on geometric types and SIMD implementation, see **[Math Primitives](#9.1)**.

### Utility and Infrastructure

`LinearMath` also contains the infrastructure required for the engine to run efficiently on diverse hardware.

*   **Memory Management**: The `btAlignedAllocator` ensures that data structures are allocated on boundaries required by SIMD instructions (e.g., 16 or 64 bytes) [src/LinearMath/btScalar.h:78-80]().
*   **Containers**: Optimized versions of standard containers, such as `btAlignedObjectArray` and `btHashMap`, are provided to maintain memory alignment and performance [src/LinearMath/btSerializer.h:20-20]().
*   **Profiling and Threading**: Includes `btQuickprof` for real-time hierarchical profiling and `btThreads` for managing task-based multithreading.

For details on memory alignment and performance utilities, see **[Memory Management and Profiling](#9.2)**.

### System Mapping: Data Structures

The following diagram maps the high-level mathematical concepts to their specific implementations within the `LinearMath` directory.

**LinearMath Entity Mapping**
```mermaid
graph TD
    subgraph "LinearMath Core"
        SC["btScalar (Precision Toggle)"]
        AL["btAlignedAllocator"]
        QW["btQuadWord (Base Type)"]
    end

    subgraph "Geometric Entities"
        V3["btVector3"]
        MTX["btMatrix3x3"]
        QT["btQuaternion"]
        TR["btTransform"]
    end

    subgraph "Hardware Acceleration"
        SSE["BT_USE_SSE"]
        NEON["BT_USE_NEON"]
    end

    SC --> V3
    QW --> V3
    QW --> QT
    V3 --> MTX
    MTX --> TR
    V3 --> TR
    
    SSE -.-> V3
    NEON -.-> V3
    AL -.-> V3
```
**Sources:** [src/LinearMath/btScalar.h:112-123](), [src/LinearMath/btVector3.h:76-82](), [src/LinearMath/btQuadWord.h:25-34](), [src/LinearMath/btMatrix3x3.h:48-53]()

### Serialization and DNA

`LinearMath` provides the core logic for Bullet's binary serialization system. This system uses a "DNA" approach (inspired by Blender) to maintain forward and backward compatibility by embedding structure definitions within the `.bullet` file.

*   **`btSerializer`**: Abstract interface for writing data chunks [src/LinearMath/btSerializer.h:65-66]().
*   **`btDefaultSerializer`**: Implementation that manages the buffer and the `sBulletDNAstr` which defines the structure offsets for different architectures (32-bit vs 64-bit) [src/LinearMath/btSerializer.h:156-157](), [src/LinearMath/btSerializer.h:27-30]().

**Serialization Workflow**
```mermaid
sequenceDiagram
    participant App as Application
    participant Ser as btDefaultSerializer
    participant DNA as sBulletDNAstr
    participant File as .bullet File

    App->>Ser: startSerialization()
    Ser->>DNA: Load structure definitions
    App->>Ser: allocate(size, numElements)
    Ser-->>App: btChunk*
    App->>Ser: finalizeChunk(chunk, structType, ...)
    Ser->>File: Write Header + Chunks
    Ser->>File: writeDNA()
    App->>Ser: finishSerialization()
```
**Sources:** [src/LinearMath/btSerializer.h:47-55](), [src/LinearMath/btSerializer.h:156-197]()

---

### Child Pages
*   **[Math Primitives](#9.1)** — Document the core math types: `btVector3`, `btMatrix3x3`, `btQuaternion`, `btTransform`, `btScalar`, and SIMD intrinsics.
*   **[Memory Management and Profiling](#9.2)** — Explain `btAlignedAllocator`, `btQuickprof`, and multithreading support via `btThreads`.

**Sources:** [setup.py:112-112](), [CMakeLists.txt:26-42](), [src/LinearMath/btScalar.h:35-42](), [src/LinearMath/btSerializer.h:154-156]()

---

# Page: Math Primitives

# Math Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Extras/Serialize/CMakeLists.txt](Extras/Serialize/CMakeLists.txt)
- [Extras/Serialize/HeaderGenerator/CMakeLists.txt](Extras/Serialize/HeaderGenerator/CMakeLists.txt)
- [VERSION](VERSION)
- [data/wood.jpg](data/wood.jpg)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/SharedMemory/Win32SharedMemory.cpp](examples/SharedMemory/Win32SharedMemory.cpp)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [setup.py](setup.py)
- [src/Bullet3Common/b3AlignedObjectArray.h](src/Bullet3Common/b3AlignedObjectArray.h)
- [src/Bullet3Common/b3Vector3.cpp](src/Bullet3Common/b3Vector3.cpp)
- [src/Bullet3OpenCL/Initialize/b3OpenCLInclude.h](src/Bullet3OpenCL/Initialize/b3OpenCLInclude.h)
- [src/Bullet3OpenCL/ParallelPrimitives/b3OpenCLArray.h](src/Bullet3OpenCL/ParallelPrimitives/b3OpenCLArray.h)
- [src/Bullet3OpenCL/premake4.lua](src/Bullet3OpenCL/premake4.lua)
- [src/BulletCollision/CollisionDispatch/SphereTriangleDetector.h](src/BulletCollision/CollisionDispatch/SphereTriangleDetector.h)
- [src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h](src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h)
- [src/BulletCollision/CollisionShapes/btCompoundShape.cpp](src/BulletCollision/CollisionShapes/btCompoundShape.cpp)
- [src/BulletCollision/CollisionShapes/btCompoundShape.h](src/BulletCollision/CollisionShapes/btCompoundShape.h)
- [src/BulletCollision/CollisionShapes/btScaledBvhTriangleMeshShape.cpp](src/BulletCollision/CollisionShapes/btScaledBvhTriangleMeshShape.cpp)
- [src/BulletCollision/CollisionShapes/btScaledBvhTriangleMeshShape.h](src/BulletCollision/CollisionShapes/btScaledBvhTriangleMeshShape.h)
- [src/BulletCollision/CollisionShapes/btShapeHull.cpp](src/BulletCollision/CollisionShapes/btShapeHull.cpp)
- [src/BulletCollision/CollisionShapes/btShapeHull.h](src/BulletCollision/CollisionShapes/btShapeHull.h)
- [src/BulletCollision/CollisionShapes/btTriangleBuffer.cpp](src/BulletCollision/CollisionShapes/btTriangleBuffer.cpp)
- [src/BulletCollision/CollisionShapes/btTriangleBuffer.h](src/BulletCollision/CollisionShapes/btTriangleBuffer.h)
- [src/LinearMath/btAlignedObjectArray.h](src/LinearMath/btAlignedObjectArray.h)
- [src/LinearMath/btConvexHull.cpp](src/LinearMath/btConvexHull.cpp)
- [src/LinearMath/btConvexHull.h](src/LinearMath/btConvexHull.h)
- [src/LinearMath/btHashMap.h](src/LinearMath/btHashMap.h)
- [src/LinearMath/btIDebugDraw.h](src/LinearMath/btIDebugDraw.h)
- [src/LinearMath/btMatrix3x3.h](src/LinearMath/btMatrix3x3.h)
- [src/LinearMath/btPolarDecomposition.cpp](src/LinearMath/btPolarDecomposition.cpp)
- [src/LinearMath/btPolarDecomposition.h](src/LinearMath/btPolarDecomposition.h)
- [src/LinearMath/btQuadWord.h](src/LinearMath/btQuadWord.h)
- [src/LinearMath/btQuaternion.h](src/LinearMath/btQuaternion.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)
- [src/LinearMath/btTransform.h](src/LinearMath/btTransform.h)
- [src/LinearMath/btTransformUtil.h](src/LinearMath/btTransformUtil.h)
- [src/LinearMath/btVector3.cpp](src/LinearMath/btVector3.cpp)
- [src/LinearMath/btVector3.h](src/LinearMath/btVector3.h)
- [src/btBulletDynamicsCommon.h](src/btBulletDynamicsCommon.h)
- [src/clew/clew.c](src/clew/clew.c)
- [src/clew/clew.h](src/clew/clew.h)
- [test/OpenCL/BasicInitialize/main.cpp](test/OpenCL/BasicInitialize/main.cpp)
- [test/OpenCL/BasicInitialize/premake4.lua](test/OpenCL/BasicInitialize/premake4.lua)
- [test/OpenCL/ParallelPrimitives/premake4.lua](test/OpenCL/ParallelPrimitives/premake4.lua)
- [test/OpenCL/RadixSortBenchmark/premake4.lua](test/OpenCL/RadixSortBenchmark/premake4.lua)
- [test/TestBullet3OpenCL/main.cpp](test/TestBullet3OpenCL/main.cpp)
- [test/clew/premake4.lua](test/clew/premake4.lua)

</details>



The LinearMath library provides the foundational mathematical types and utilities used throughout the Bullet Physics SDK. These primitives are designed for high-performance physics calculations, utilizing SIMD optimizations where available and providing a flexible precision system.

## Floating Point Precision (btScalar)

`btScalar` is the base floating-point type used across the entire library. It allows the SDK to be compiled in either single or double precision without changing the source code of physics algorithms.

*   **Toggle Mechanism**: Controlled via the `USE_DOUBLE_PRECISION` option in CMake [CMakeLists.txt:26-26]() or the `BT_USE_DOUBLE_PRECISION` macro in `setup.py` [setup.py:73-73]().
*   **Implementation**: Defined in `btScalar.h`, it defaults to `float` but becomes `double` if `BT_USE_DOUBLE_PRECISION` is defined [src/LinearMath/btScalar.h:351-360]().
*   **Alignment**: The library uses `ATTRIBUTE_ALIGNED16` and similar macros to ensure data structures are aligned for SIMD operations [src/LinearMath/btScalar.h:78-80]().

Sources: [src/LinearMath/btScalar.h:15-360](), [CMakeLists.txt:26-26](), [setup.py:73-73]()

## Core Math Types

Bullet's math types are optimized for 3D spatial transformations. Most core types are 16-byte aligned to support SIMD loading/storing.

### btVector3
Represents 3D points and vectors. Despite the name, it internally holds 4 scalars to maintain 16-byte alignment [src/LinearMath/btVector3.h:76-82]().
*   **Data Layout**: Uses a union of an array `m_floats[4]` and SIMD types like `__m128` (SSE) or `float32x4_t` (NEON) [src/LinearMath/btVector3.h:97-101]().
*   **Key Operations**: Supports standard vector algebra (addition, dot product, cross product) with SIMD intrinsics [src/LinearMath/btVector3.h:159-205]().

### btMatrix3x3
A 3x3 rotation matrix, stored as an array of three `btVector3` rows [src/LinearMath/btMatrix3x3.h:52-52]().
*   **Usage**: Primarily for representing the orientation of rigid bodies [src/LinearMath/btMatrix3x3.h:46-47]().
*   **Integration**: Can be constructed from or converted to `btQuaternion` [src/LinearMath/btMatrix3x3.h:61-61]().

### btQuaternion
Represents rotations using quaternions to avoid gimbal lock. It inherits from `btQuadWord` [src/LinearMath/btQuaternion.h:49-50]().
*   **Features**: Supports spherical linear interpolation (slerp) and Euler angle conversions [src/LinearMath/btQuaternion.h:97-104]().

### btTransform
Combines a `btMatrix3x3` (rotation/basis) and a `btVector3` (origin/translation) to represent a complete rigid body transform [src/LinearMath/btTransform.h:21-30]().

### Entity Relationship Diagram
The following diagram shows how these primitives relate to one another in the codebase.

Title: Math Primitive Relationships
```mermaid
graph TD
    subgraph "LinearMath Entities"
        btScalar["btScalar (float/double)"]
        btVector3["btVector3 (m_floats[4])"]
        btQuadWord["btQuadWord"]
        btQuaternion["btQuaternion"]
        btMatrix3x3["btMatrix3x3 (m_el[3])"]
        btTransform["btTransform"]
    end

    btVector3 -- "uses" --> btScalar
    btQuadWord -- "uses" --> btScalar
    btQuaternion -- "inherits" --> btQuadWord
    btMatrix3x3 -- "contains" --> btVector3
    btTransform -- "contains" --> btMatrix3x3
    btTransform -- "contains" --> btVector3
```
Sources: [src/LinearMath/btVector3.h:76-113](), [src/LinearMath/btMatrix3x3.h:48-53](), [src/LinearMath/btQuaternion.h:48-50](), [src/LinearMath/btTransform.h:21-30]()

## SIMD Intrinsics

Bullet provides abstraction layers for SIMD to ensure performance across different hardware architectures.

| Platform | Instruction Set | Implementation Detail |
| :--- | :--- | :--- |
| Windows/Linux/Mac (x86) | SSE/SSE2/SSE4 | Uses `emmintrin.h` and `_mm_` prefixed intrinsics [src/LinearMath/btScalar.h:137-138](). |
| Mobile/ARM | NEON | Uses `arm_neon.h` and `v` prefixed intrinsics [src/LinearMath/btScalar.h:234-235](). |
| PowerPC/Cell | VMX/Altivec | Uses `vec_float4` types [src/LinearMath/btVector3.h:90-93](). |

SIMD is toggled via macros such as `BT_USE_SSE` or `BT_USE_NEON` in `btScalar.h` [src/LinearMath/btScalar.h:121-123]().

Sources: [src/LinearMath/btScalar.h:71-250](), [src/LinearMath/btVector3.h:31-74]()

## Data Structures

### btAlignedObjectArray
A template class similar to `std::vector` but optimized for physics.
*   **Alignment**: Uses `btAlignedAllocator` to ensure elements are 16-byte aligned, which is mandatory for SIMD-enabled types like `btVector3` [src/LinearMath/btAlignedObjectArray.h:47-47]().
*   **Memory Management**: Supports placement new to handle objects with non-trivial constructors [src/LinearMath/btAlignedObjectArray.h:28-28]().

### btHashMap
A high-performance hash map implementation used for internal caching and object lookups.
*   **Usage in Serialization**: Heavily used in `btDefaultSerializer` to map pointers to unique IDs during world export [src/LinearMath/btSerializer.h:162-170]().

### btConvexHull
A utility class used to compute the convex hull of a point cloud.
*   **Implementation**: Found in `btConvexHull.cpp`, it is used to generate simplified collision shapes for complex meshes [src/LinearMath/btConvexHull.h:32-45]().

### Data Flow: Math Primitives to Collision
Title: Math Data Flow in Collision Detection
```mermaid
graph LR
    subgraph "Math Space"
        V3["btVector3"]
        TR["btTransform"]
    end

    subgraph "Collision Space"
        CS["btCollisionShape"]
        CO["btCollisionObject"]
        CW["btCollisionObjectWrapper"]
    end

    V3 -- "local AABB" --> CS
    TR -- "world transform" --> CO
    CO -- "getTransform()" --> CW
    CW -- "ProcessChildShape" --> btCompoundCollisionAlgorithm
```
Sources: [src/BulletCollision/CollisionShapes/btCompoundShape.cpp:161-181](), [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp:110-147]()

## Serialization Support

The math primitives are integrated into Bullet's binary serialization system. Each type has a corresponding "Data" structure (e.g., `btVector3FloatData` or `btVector3DoubleData`) used for disk I/O to ensure cross-platform compatibility [src/LinearMath/btVector3.h:23-29]().

*   **btSerializer**: Interface for writing these structures to a buffer [src/LinearMath/btSerializer.h:65-99]().
*   **DNA System**: Uses a string-based structure definition to handle differences between 32-bit and 64-bit systems [src/LinearMath/btSerializer.h:27-30]().

Sources: [src/LinearMath/btSerializer.h:15-152](), [src/LinearMath/btVector3.h:23-29]()

---

# Page: Memory Management and Profiling

# Memory Management and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CommonInterfaces/CommonParameterInterface.h](examples/CommonInterfaces/CommonParameterInterface.h)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.cpp)
- [examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h](examples/ExampleBrowser/GwenGUISupport/GwenParameterInterface.h)
- [examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp](examples/ExampleBrowser/GwenGUISupport/GwenProfileWindow.cpp)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp](examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp)
- [examples/MultiThreading/MultiThreadingExample.cpp](examples/MultiThreading/MultiThreadingExample.cpp)
- [examples/MultiThreading/MultiThreadingExample.h](examples/MultiThreading/MultiThreadingExample.h)
- [examples/MultiThreading/b3PosixThreadSupport.cpp](examples/MultiThreading/b3PosixThreadSupport.cpp)
- [examples/MultiThreading/b3PosixThreadSupport.h](examples/MultiThreading/b3PosixThreadSupport.h)
- [examples/MultiThreading/b3ThreadSupportInterface.cpp](examples/MultiThreading/b3ThreadSupportInterface.cpp)
- [examples/MultiThreading/b3ThreadSupportInterface.h](examples/MultiThreading/b3ThreadSupportInterface.h)
- [examples/MultiThreading/b3Win32ThreadSupport.cpp](examples/MultiThreading/b3Win32ThreadSupport.cpp)
- [examples/MultiThreading/b3Win32ThreadSupport.h](examples/MultiThreading/b3Win32ThreadSupport.h)
- [examples/MultiThreading/main.cpp](examples/MultiThreading/main.cpp)
- [examples/MultiThreading/premake4.lua](examples/MultiThreading/premake4.lua)
- [src/BulletCollision/CollisionShapes/btSdfCollisionShape.cpp](src/BulletCollision/CollisionShapes/btSdfCollisionShape.cpp)
- [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp](src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolverMt.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.h)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp)
- [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h](src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.h)
- [src/LinearMath/TaskScheduler/btTaskScheduler.cpp](src/LinearMath/TaskScheduler/btTaskScheduler.cpp)
- [src/LinearMath/TaskScheduler/btThreadSupportInterface.h](src/LinearMath/TaskScheduler/btThreadSupportInterface.h)
- [src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp](src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp)
- [src/LinearMath/TaskScheduler/btThreadSupportWin32.cpp](src/LinearMath/TaskScheduler/btThreadSupportWin32.cpp)
- [src/LinearMath/btAlignedAllocator.cpp](src/LinearMath/btAlignedAllocator.cpp)
- [src/LinearMath/btAlignedAllocator.h](src/LinearMath/btAlignedAllocator.h)
- [src/LinearMath/btConvexHullComputer.cpp](src/LinearMath/btConvexHullComputer.cpp)
- [src/LinearMath/btConvexHullComputer.h](src/LinearMath/btConvexHullComputer.h)
- [src/LinearMath/btModifiedGramSchmidt.h](src/LinearMath/btModifiedGramSchmidt.h)
- [src/LinearMath/btQuickprof.cpp](src/LinearMath/btQuickprof.cpp)
- [src/LinearMath/btQuickprof.h](src/LinearMath/btQuickprof.h)
- [src/LinearMath/btReducedVector.cpp](src/LinearMath/btReducedVector.cpp)
- [src/LinearMath/btReducedVector.h](src/LinearMath/btReducedVector.h)
- [src/LinearMath/btThreads.cpp](src/LinearMath/btThreads.cpp)
- [src/LinearMath/btThreads.h](src/LinearMath/btThreads.h)

</details>



This section covers the low-level infrastructure in Bullet Physics for memory alignment, performance monitoring, and the multithreading framework used to accelerate dynamics simulations.

## Aligned Memory Allocation

Bullet Physics requires memory alignment for SIMD (Single Instruction, Multiple Data) operations, particularly for classes like `btVector3` and `btTransform` which may use SSE or NEON instructions.

### btAlignedAllocator
The `btAlignedAllocator` provides a portable way to allocate memory aligned to specific boundaries (typically 16 or 64 bytes). It allows developers to override the default allocation logic with custom memory managers.

*   **Customization**: Users can redirect all Bullet allocations by calling `btAlignedAllocSetCustom` or `btAlignedAllocSetCustomAligned` [src/LinearMath/btAlignedAllocator.cpp:99-109]().
*   **Internal Logic**: If no specialized OS allocator (like `_aligned_malloc` on Windows) is available, it allocates extra space to store a pointer to the "real" start of the memory block immediately before the aligned address [src/LinearMath/btAlignedAllocator.cpp:65-82]().
*   **Debugging**: When `BT_DEBUG_MEMORY_ALLOCATIONS` is defined, the allocator tracks the number of active allocations, total bytes, and can dump memory leaks [src/LinearMath/btAlignedAllocator.cpp:118-132]().

### Aligned Data Entities

| Class/Macro | Description |
| :--- | :--- |
| `BT_DECLARE_ALIGNED_ALLOCATOR` | A macro that overrides `operator new` and `delete` to use `btAlignedAlloc` [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp:149](). |
| `btAlignedObjectArray` | A specialized array container that ensures all elements are stored in aligned memory [examples/MultiThreadedDemo/CommonRigidBodyMTBase.cpp:26](). |

**Sources:** [src/LinearMath/btAlignedAllocator.cpp:1-268](), [src/LinearMath/btAlignedAllocator.h:1-100]()

---

## Hierarchical Profiling (btQuickprof)

Bullet includes a real-time hierarchical profiler designed for game loops. It measures time spent in different code blocks and organizes them into a tree structure.

### Key Classes
*   **`btClock`**: A high-resolution portable timer. It uses `QueryPerformanceCounter` on Windows [src/LinearMath/btQuickprof.cpp:138-147](), `mach_absolute_time` on macOS/iOS [src/LinearMath/btQuickprof.cpp:230-245](), and `gettimeofday` or `clock_gettime` on Linux [src/LinearMath/btQuickprof.cpp:249-258]().
*   **`CProfileNode`**: Represents a node in the profile tree, storing total calls and total time for a specific named region [src/LinearMath/btQuickprof.h:83-117]().
*   **`CProfileSample`**: A RAII-based class that calls `CProfileManager::Start_Profile` on construction and `Stop_Profile` on destruction. It is typically invoked via the `BT_PROFILE(name)` macro [src/LinearMath/btQuickprof.h:190-198]().
*   **`CProfileManager`**: The static global manager that maintains the current profile state and frame counters [src/LinearMath/btQuickprof.h:154-184]().

### Profile Data Flow
```mermaid
graph TD
    subgraph "Scope Execution"
        A["BT_PROFILE('Step')"] --> B["CProfileSample Constructor"]
        B --> C["CProfileManager::Start_Profile"]
        C --> D["Find/Create CProfileNode"]
        D --> E["Record StartTime"]
    end
    subgraph "Scope Exit"
        E --> F["CProfileSample Destructor"]
        F --> G["CProfileManager::Stop_Profile"]
        G --> H["Calculate Delta Time"]
        H --> I["Update Node TotalTime & TotalCalls"]
    end
```
**Sources:** [src/LinearMath/btQuickprof.h:1-200](), [src/LinearMath/btQuickprof.cpp:1-300]()

---

## Multithreading and Task Scheduling

Bullet 3 provides a flexible multithreading abstraction layer to support various backends like OpenMP, Intel TBB, and PPL.

### Task Scheduler Abstraction
The `btITaskScheduler` interface defines how work is distributed across threads.

*   **`parallelFor`**: Dispatches a range of iterations across worker threads [src/LinearMath/btThreads.h:133]().
*   **`parallelSum`**: Performs a parallel reduction to produce a scalar sum [src/LinearMath/btThreads.h:134]().
*   **Backends**: Bullet supports multiple implementations including `btGetOpenMPTaskScheduler`, `btGetTBBTaskScheduler`, and `btGetPPLTaskScheduler` [src/LinearMath/btThreads.h:160-167]().

### Threading Primitives
*   **`btSpinMutex`**: A lightweight atomic-based spinlock. It avoids putting threads to sleep, which is more efficient for short tasks within a task scheduler [src/LinearMath/btThreads.cpp:45-52]().
*   **`btThreadSupportPosix` / `btThreadSupportWin32`**: Low-level wrappers for managing OS-specific thread lifecycles and semaphores [src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp:61-110]().

### Threading System Architecture
```mermaid
classDiagram
    class btITaskScheduler {
        <<interface>>
        +parallelFor(begin, end, grainSize, body)
        +parallelSum(begin, end, grainSize, body)
        +setNumThreads(n)
    }
    class btIParallelForBody {
        <<interface>>
        +forLoop(iBegin, iEnd)
    }
    class btDiscreteDynamicsWorldMt {
        +solveConstraints()
        +predictUnconstrainedMotion()
    }
    class btSimulationIslandManagerMt {
        +buildAndProcessIslands()
    }
    
    btDiscreteDynamicsWorldMt --> btITaskScheduler : uses
    btDiscreteDynamicsWorldMt --> btSimulationIslandManagerMt : owns
    btSimulationIslandManagerMt ..> btIParallelForBody : implements tasks as
```
**Sources:** [src/LinearMath/btThreads.h:15-178](), [src/LinearMath/btThreads.cpp:45-242](), [src/LinearMath/TaskScheduler/btThreadSupportPosix.cpp:1-226]()

---

## Multithreaded Dynamics World

The `btDiscreteDynamicsWorldMt` and associated "Mt" classes implement the actual parallelization of the physics pipeline.

### Parallel Pipeline Stages
1.  **Predictive Motion**: `UpdaterUnconstrainedMotion` integrates velocities and applies damping in parallel using `btParallelFor` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp:192-214]().
2.  **Island Generation**: `btSimulationIslandManagerMt` groups collision objects into independent "islands" that can be solved simultaneously [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp:187-191]().
3.  **Constraint Solving**:
    *   **Island-Level**: Different islands are processed by different threads via `btConstraintSolverPoolMt` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp:53-70]().
    *   **Intra-Island**: Large islands can be further parallelized using `btSequentialImpulseConstraintSolverMt`, which batches constraints to avoid race conditions on shared bodies [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp:46-99]().

### btSimulationIslandManagerMt
This class handles the distribution of islands. It maintains a pool of `Island` structures and uses a "batching" strategy to combine small islands into larger tasks to reduce scheduling overhead [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp:193-216]().

### Constraint Batching
To solve constraints in parallel within a single island, Bullet uses `btBatchedConstraints`. This system "colors" constraints so that no two constraints being solved in the same batch share a common dynamic body [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp:46-81]().

**Sources:** [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorldMt.cpp:1-215](), [src/BulletDynamics/Dynamics/btSimulationIslandManagerMt.cpp:29-226](), [src/BulletDynamics/ConstraintSolver/btBatchedConstraints.cpp:1-200]()

---

# Page: Glossary

# 10. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/DeformableDemo/LoadDeformed.cpp](examples/DeformableDemo/LoadDeformed.cpp)
- [examples/DeformableDemo/LoadDeformed.h](examples/DeformableDemo/LoadDeformed.h)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp)
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h](examples/Importers/ImportMJCFDemo/BulletMJCFImporter.h)
- [examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp](examples/Importers/ImportMJCFDemo/ImportMJCFSetup.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp](examples/Importers/ImportURDFDemo/BulletUrdfImporter.cpp)
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h](examples/Importers/ImportURDFDemo/BulletUrdfImporter.h)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.cpp](examples/Importers/ImportURDFDemo/URDF2Bullet.cpp)
- [examples/Importers/ImportURDFDemo/URDF2Bullet.h](examples/Importers/ImportURDFDemo/URDF2Bullet.h)
- [examples/Importers/ImportURDFDemo/URDFImporterInterface.h](examples/Importers/ImportURDFDemo/URDFImporterInterface.h)
- [examples/Importers/ImportURDFDemo/URDFJointTypes.h](examples/Importers/ImportURDFDemo/URDFJointTypes.h)
- [examples/Importers/ImportURDFDemo/UrdfParser.cpp](examples/Importers/ImportURDFDemo/UrdfParser.cpp)
- [examples/Importers/ImportURDFDemo/UrdfParser.h](examples/Importers/ImportURDFDemo/UrdfParser.h)
- [examples/SharedMemory/PhysicsClient.h](examples/SharedMemory/PhysicsClient.h)
- [examples/SharedMemory/PhysicsClientC_API.cpp](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsClientC_API.h](examples/SharedMemory/PhysicsClientC_API.h)
- [examples/SharedMemory/PhysicsClientExample.cpp](examples/SharedMemory/PhysicsClientExample.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp](examples/SharedMemory/PhysicsClientSharedMemory.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.h](examples/SharedMemory/PhysicsClientSharedMemory.h)
- [examples/SharedMemory/PhysicsDirect.cpp](examples/SharedMemory/PhysicsDirect.cpp)
- [examples/SharedMemory/PhysicsDirect.h](examples/SharedMemory/PhysicsDirect.h)
- [examples/SharedMemory/PhysicsLoopBack.cpp](examples/SharedMemory/PhysicsLoopBack.cpp)
- [examples/SharedMemory/PhysicsLoopBack.h](examples/SharedMemory/PhysicsLoopBack.h)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.h](examples/SharedMemory/PhysicsServerCommandProcessor.h)
- [examples/SharedMemory/PhysicsServerExample.cpp](examples/SharedMemory/PhysicsServerExample.cpp)
- [examples/SharedMemory/SharedMemoryCommands.h](examples/SharedMemory/SharedMemoryCommands.h)
- [examples/SharedMemory/SharedMemoryPublic.h](examples/SharedMemory/SharedMemoryPublic.h)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/biped2d_pybullet.py](examples/pybullet/examples/biped2d_pybullet.py)
- [examples/pybullet/pybullet.c](examples/pybullet/pybullet.c)
- [setup.py](setup.py)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletDynamics/ConstraintSolver/btConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h](src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btSolverBody.h](src/BulletDynamics/ConstraintSolver/btSolverBody.h)
- [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h](src/BulletDynamics/ConstraintSolver/btSolverConstraint.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/BulletDynamics/Featherstone/btMultiBody.cpp](src/BulletDynamics/Featherstone/btMultiBody.cpp)
- [src/BulletDynamics/Featherstone/btMultiBody.h](src/BulletDynamics/Featherstone/btMultiBody.h)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraint.cpp](src/BulletDynamics/Featherstone/btMultiBodyConstraint.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraint.h](src/BulletDynamics/Featherstone/btMultiBodyConstraint.h)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp](src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.h](src/BulletDynamics/Featherstone/btMultiBodyConstraintSolver.h)
- [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp](src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h](src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h)
- [src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h](src/BulletDynamics/Featherstone/btMultiBodyInplaceSolverIslandCallback.h)
- [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.cpp](src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.h](src/BulletDynamics/Featherstone/btMultiBodyJointLimitConstraint.h)
- [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.cpp](src/BulletDynamics/Featherstone/btMultiBodyJointMotor.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyJointMotor.h](src/BulletDynamics/Featherstone/btMultiBodyJointMotor.h)
- [src/BulletDynamics/Featherstone/btMultiBodyLink.h](src/BulletDynamics/Featherstone/btMultiBodyLink.h)
- [src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h](src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h)
- [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.cpp](src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.cpp)
- [src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.h](src/BulletDynamics/Featherstone/btMultiBodyPoint2Point.h)
- [src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h](src/BulletSoftBody/DeformableBodyInplaceSolverIslandCallback.h)
- [src/BulletSoftBody/btCGProjection.h](src/BulletSoftBody/btCGProjection.h)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp](src/BulletSoftBody/btDeformableBackwardEulerObjective.cpp)
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.h](src/BulletSoftBody/btDeformableBackwardEulerObjective.h)
- [src/BulletSoftBody/btDeformableBodySolver.cpp](src/BulletSoftBody/btDeformableBodySolver.cpp)
- [src/BulletSoftBody/btDeformableBodySolver.h](src/BulletSoftBody/btDeformableBodySolver.h)
- [src/BulletSoftBody/btDeformableContactConstraint.cpp](src/BulletSoftBody/btDeformableContactConstraint.cpp)
- [src/BulletSoftBody/btDeformableContactConstraint.h](src/BulletSoftBody/btDeformableContactConstraint.h)
- [src/BulletSoftBody/btDeformableContactProjection.cpp](src/BulletSoftBody/btDeformableContactProjection.cpp)
- [src/BulletSoftBody/btDeformableContactProjection.h](src/BulletSoftBody/btDeformableContactProjection.h)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h](src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.cpp)
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h](src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h)
- [src/BulletSoftBody/btSoftBody.cpp](src/BulletSoftBody/btSoftBody.cpp)
- [src/BulletSoftBody/btSoftBody.h](src/BulletSoftBody/btSoftBody.h)
- [src/BulletSoftBody/btSoftBodyHelpers.cpp](src/BulletSoftBody/btSoftBodyHelpers.cpp)
- [src/BulletSoftBody/btSoftBodyHelpers.h](src/BulletSoftBody/btSoftBodyHelpers.h)
- [src/BulletSoftBody/btSoftBodyInternals.h](src/BulletSoftBody/btSoftBodyInternals.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)

</details>


This page provides definitions for key terms, jargon, abbreviations, and domain concepts used within the Bullet Physics codebase. It aims to clarify concepts that an onboarding engineer would encounter, offering technical details, implementation insights, and pointers to relevant code.

## btScalar
`btScalar` is a fundamental data type in Bullet Physics that represents a floating-point number. It can be configured to be either a `float` (single-precision) or a `double` (double-precision) at compile time. This flexibility allows users to choose between performance (float) and accuracy (double) based on their application's requirements. The choice is typically made via a CMake option `USE_DOUBLE_PRECISION` [CMakeLists.txt:73]().

**Implementation Details:**
The `btScalar` type is defined in `LinearMath/btScalar.h`.
- If `BT_USE_DOUBLE_PRECISION` is defined, `btScalar` is a `double`.
- Otherwise, `btScalar` is a `float`.

The `btIsDoublePrecision()` function [src/LinearMath/btScalar.h:35-41]() can be used at runtime to check the precision setting.

**Code Pointers:**
- Definition of `btScalar`: [src/LinearMath/btScalar.h:18-41]()
- CMake option `USE_DOUBLE_PRECISION`: [CMakeLists.txt:73]()

Sources:
- [src/LinearMath/btScalar.h:18-41]()
- [CMakeLists.txt:73]()

## Shared Memory Command (CMD)
A "Shared Memory Command" (CMD) is a message structure used in the client-server architecture of Bullet Physics, particularly for `pybullet`. These commands are sent from a client (e.g., a Python script using `pybullet`) to a physics server to request actions or information. Each command has a specific type (`EnumSharedMemoryClientCommand`) and carries arguments relevant to that action.

**Data Flow:**
1.  **Client initiates command:** A client-side function (e.g., `b3LoadSdfCommandInit` [examples/SharedMemory/PhysicsClientC_API.cpp:12-22]()) creates a `b3SharedMemoryCommandHandle`, which points to a `SharedMemoryCommand` structure.
2.  **Command population:** The client populates the `SharedMemoryCommand` with the command type and specific arguments (e.g., `m_sdfFileName` for `CMD_LOAD_SDF` [examples/SharedMemory/PhysicsClientC_API.cpp:27-37]()).
3.  **Command submission:** The client submits the command to the server using `b3SubmitClientCommandAndWaitStatus` [examples/SharedMemory/PhysicsClientC_API.h:49-50]() or `b3SubmitClientCommand` [examples/SharedMemory/PhysicsClientC_API.h:54-55]().
4.  **Server processing:** The `PhysicsServerCommandProcessor` [examples/SharedMemory/PhysicsServerCommandProcessor.h]() on the server side receives and processes these commands.

**Key Structures:**
-   `EnumSharedMemoryClientCommand`: Defines all possible command types [examples/SharedMemory/SharedMemoryPublic.h:43-124]().
-   `SharedMemoryCommand`: The actual data structure holding the command type and its arguments [examples/SharedMemory/SharedMemoryCommands.h]().
-   `b3SharedMemoryCommandHandle`: An opaque handle to a `SharedMemoryCommand` [examples/SharedMemory/PhysicsClientC_API.h:14-15]().

**Example Command Types:**
-   `CMD_LOAD_SDF`: Load an SDF file [examples/SharedMemory/SharedMemoryPublic.h:46]().
-   `CMD_LOAD_URDF`: Load a URDF file [examples/SharedMemory/SharedMemoryPublic.h:47]().
-   `CMD_STEP_FORWARD_SIMULATION`: Advance the simulation by one step [examples/SharedMemory/SharedMemoryPublic.h:64]().
-   `CMD_REQUEST_ACTUAL_STATE`: Request the current state of bodies [examples/SharedMemory/SharedMemoryPublic.h:60]().

**Diagram: Shared Memory Command Flow**
```mermaid
graph TD
    A[Client Application (e.g., Python)] --> B{b3LoadSdfCommandInit()};
    B --> C[Populate SharedMemoryCommand];
    C --> D{b3SubmitClientCommandAndWaitStatus()};
    D --> E[Shared Memory Interface];
    E --> F[Physics Server];
    F --> G[PhysicsServerCommandProcessor];
    G --> H[Execute Command (e.g., load SDF)];
    H --> I[Generate SharedMemoryStatus];
    I --> E;
    E --> D;
    D --> J[Client receives Status];
```
Sources:
- [examples/SharedMemory/PhysicsClientC_API.cpp:12-22]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:27-37]()
- [examples/SharedMemory/PhysicsClientC_API.h:14-15]()
- [examples/SharedMemory/PhysicsClientC_API.h:49-50]()
- [examples/SharedMemory/PhysicsClientC_API.h:54-55]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.h]()
- [examples/SharedMemory/SharedMemoryCommands.h]()
- [examples/SharedMemory/SharedMemoryPublic.h:43-124]()
- [examples/SharedMemory/SharedMemoryPublic.h:46]()
- [examples/SharedMemory/SharedMemoryPublic.h:47]()
- [examples/SharedMemory/SharedMemoryPublic.h:60]()
- [examples/SharedMemory/SharedMemoryPublic.h:64]()

## Shared Memory Status (CMD_STATUS)
A "Shared Memory Status" (CMD_STATUS) is a response structure sent from the physics server back to the client after processing a `SharedMemoryCommand`. It indicates the outcome of the command, whether it was successful, failed, or is still pending, and can contain result data.

**Data Flow:**
1.  **Server completes command:** After the `PhysicsServerCommandProcessor` [examples/SharedMemory/PhysicsServerCommandProcessor.h]() executes a client command, it generates a `SharedMemoryStatus` structure.
2.  **Status population:** The server populates the `SharedMemoryStatus` with a status type (`EnumSharedMemoryServerStatus`) and any relevant result data (e.g., `m_stateId` for `CMD_SAVE_STATE_COMPLETED` [examples/SharedMemory/PhysicsClientC_API.cpp:187-189]()).
3.  **Status return:** The status is made available to the client, typically through the shared memory interface.
4.  **Client retrieves status:** The client uses `b3ProcessServerStatus` [examples/SharedMemory/PhysicsClientC_API.h:58-59]() or receives it directly from `b3SubmitClientCommandAndWaitStatus` [examples/SharedMemory/PhysicsClientC_API.h:49-50]() to check the outcome.

**Key Structures:**
-   `EnumSharedMemoryServerStatus`: Defines all possible status types [examples/SharedMemory/SharedMemoryPublic.h:127-260]().
-   `SharedMemoryStatus`: The actual data structure holding the status type and its results.
-   `b3SharedMemoryStatusHandle`: An opaque handle to a `SharedMemoryStatus` [examples/SharedMemory/PhysicsClientC_API.h:15-16]().

**Example Status Types:**
-   `CMD_CLIENT_COMMAND_COMPLETED`: Generic success status [examples/SharedMemory/SharedMemoryPublic.h:131]().
-   `CMD_SDF_LOADING_COMPLETED`: SDF file loaded successfully [examples/SharedMemory/SharedMemoryPublic.h:134]().
-   `CMD_SDF_LOADING_FAILED`: SDF file loading failed [examples/SharedMemory/SharedMemoryPublic.h:135]().
-   `CMD_SAVE_STATE_COMPLETED`: Simulation state saved successfully [examples/SharedMemory/SharedMemoryPublic.h:186]().

**Diagram: Shared Memory Status Flow**
```mermaid
graph TD
    A[Physics Server] --> B[Execute Client Command];
    B --> C{Generate SharedMemoryStatus};
    C --> D[Populate Status (Type, Data)];
    D --> E[Shared Memory Interface];
    E --> F{Client Application (e.g., Python)};
    F --> G[b3ProcessServerStatus() or return from b3SubmitClientCommandAndWaitStatus()];
    G --> H[Interpret Status];
```
Sources:
- [examples/SharedMemory/PhysicsClientC_API.cpp:187-189]()
- [examples/SharedMemory/PhysicsClientC_API.h:15-16]()
- [examples/SharedMemory/PhysicsClientC_API.h:49-50]()
- [examples/SharedMemory/PhysicsClientC_API.h:58-59]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.h]()
- [examples/SharedMemory/SharedMemoryPublic.h:127-260]()
- [examples/SharedMemory/SharedMemoryPublic.h:131]()
- [examples/SharedMemory/SharedMemoryPublic.h:134]()
- [examples/SharedMemory/SharedMemoryPublic.h:135]()
- [examples/SharedMemory/SharedMemoryPublic.h:186]()

## btSoftBody
The `btSoftBody` class [src/BulletSoftBody/btSoftBody.h:74]() represents a deformable object in the Bullet Physics engine, capable of simulating cloth, ropes, and other flexible materials. Unlike rigid bodies, soft bodies can change shape and volume under external forces and collisions.

**Key Characteristics:**
-   **Nodes, Links, Faces, Tetras:** A `btSoftBody` is composed of a mesh-like structure.
    -   `Node`: Represents a vertex in the soft body mesh [src/BulletSoftBody/btSoftBody.h:250](). Each node has position, velocity, and inverse mass.
    -   `Link`: Connects two nodes, simulating a spring or elastic connection [src/BulletSoftBody/btSoftBody.h:251]().
    -   `Face`: A triangular surface element, used for collision detection and rendering [src/BulletSoftBody/btSoftBody.h:252]().
    -   `Tetra`: A tetrahedral volume element, used for volumetric soft bodies [src/BulletSoftBody/btSoftBody.h:253]().
-   **Material Properties:** Each soft body can have various material properties defined by `btSoftBody::Material` [src/BulletSoftBody/btSoftBody.h:249](), such as linear stiffness (`m_kLST`), angular stiffness (`m_kAST`), and volume stiffness (`m_kVST`).
-   **Configuration (`m_cfg`):** The `btSoftBody::Config` structure [src/BulletSoftBody/btSoftBody.h:260]() holds various simulation parameters, including:
    -   `kVCF`: Velocity correction factor.
    -   `kDG`: Damping coefficient.
    -   `piterations`: Number of position iterations for the solver.
    -   `collisions`: Flags for collision detection types (e.g., `SDF_RS` for rigid vs. soft, `VF_SS` for vertex-face soft vs. soft) [src/BulletSoftBody/btSoftBody.h:159-182]().
-   **Collision Detection:** Soft bodies interact with rigid bodies and other soft bodies. Collision detection can be based on SDF (Signed Distance Field) or cluster-based methods [src/BulletSoftBody/btSoftBody.h:159-182]().
-   **Solvers:** `btSoftBody` uses specialized solvers for position and velocity updates. The `m_softBodySolver` member [src/BulletSoftBody/btSoftBody.h:80]() points to the solver instance.
-   **World Info (`btSoftBodyWorldInfo`):** Contains global simulation parameters relevant to soft bodies, such as gravity, air density, and pointers to the broadphase and dispatcher [src/BulletSoftBody/btSoftBody.h:47-70]().

**Initialization:**
A `btSoftBody` can be constructed with an array of initial node positions and masses [src/BulletSoftBody/btSoftBody.cpp:130-158](). It automatically creates a `btSoftBodyCollisionShape` [src/BulletSoftBody/btSoftBody.cpp:217]() for collision detection.

**Reduced Deformable Bodies:**
The `m_reducedModel` flag [src/BulletSoftBody/btSoftBody.cpp:235]() indicates if the soft body is using a reduced deformable body model, which can improve performance for certain types of soft bodies. This is handled by `btReducedDeformableBody` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:124]() and `btReducedDeformableBodySolver` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:126]().

**Diagram: btSoftBody Structure**
```mermaid
classDiagram
    class btSoftBody {
        +btSoftBodyWorldInfo* m_worldInfo
        +btSoftBodySolver* m_softBodySolver
        +Config m_cfg
        +Pose m_pose
        +tNodeArray m_nodes
        +tLinkArray m_links
        +tFaceArray m_faces
        +tTetraArray m_tetras
        +bool m_reducedModel
        +initDefaults()
        +updateBounds()
        +setCollisionQuadrature(int)
    }

    class btSoftBodyWorldInfo {
        +btScalar air_density
        +btVector3 m_gravity
        +btBroadphaseInterface* m_broadphase
        +btDispatcher* m_dispatcher
    }

    class btSoftBodySolver {
        <<interface>>
    }

    class btSoftBodyCollisionShape {
        -btSoftBody* m_softBody
    }

    class btSoftBody::Node {
        +btVector3 m_x
        +btVector3 m_q
        +btScalar m_im
        +Material* m_material
    }

    class btSoftBody::Material {
        +btScalar m_kLST
        +btScalar m_kAST
        +btScalar m_kVST
        +fMaterial:: _ m_flags
    }

    btSoftBody "1" -- "1" btSoftBodyWorldInfo : has
    btSoftBody "1" -- "1" btSoftBodySolver : uses
    btSoftBody "1" -- "1" btSoftBodyCollisionShape : owns
    btSoftBody "1" -- "*" btSoftBody::Node : contains
    btSoftBody "1" -- "*" btSoftBody::Material : contains
```
Sources:
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:124]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:126]()
- [src/BulletSoftBody/btSoftBody.cpp:130-158]()
- [src/BulletSoftBody/btSoftBody.cpp:217]()
- [src/BulletSoftBody/btSoftBody.cpp:235]()
- [src/BulletSoftBody/btSoftBody.h:159-182]()
- [src/BulletSoftBody/btSoftBody.h:249]()
- [src/BulletSoftBody/btSoftBody.h:250]()
- [src/BulletSoftBody/btSoftBody.h:251]()
- [src/BulletSoftBody/btSoftBody.h:252]()
- [src/BulletSoftBody/btSoftBody.h:253]()
- [src/BulletSoftBody/btSoftBody.h:260]()
- [src/BulletSoftBody/btSoftBody.h:47-70]()
- [src/BulletSoftBody/btSoftBody.h:74]()
- [src/BulletSoftBody/btSoftBody.h:80]()

## btRigidBody
The `btRigidBody` class [src/BulletDynamics/Dynamics/btRigidBody.h]() represents a rigid, non-deformable object in the Bullet Physics engine. These bodies maintain their shape and size but can move and rotate under the influence of forces, torques, and collisions.

**Key Characteristics:**
-   **Motion State:** A `btMotionState` [src/BulletDynamics/Dynamics/btRigidBody.h:100]() can be associated with a rigid body to synchronize its world transform with a graphics object. This allows for efficient rendering updates without directly manipulating the rigid body's transform.
-   **Collision Shape:** Each `btRigidBody` is associated with a `btCollisionShape` [src/BulletCollision/CollisionDispatch/btCollisionObject.h:100](), which defines its geometric form for collision detection. Examples include `btBoxShape`, `btSphereShape`, `btConvexHullShape`, etc.
-   **Mass and Inertia:** Rigid bodies have a mass and an inertia tensor, which determine their response to forces and torques. A mass of 0 indicates a static (immovable) object.
-   **Dynamics Properties:** Includes linear and angular damping, friction (lateral, spinning, rolling), and restitution (bounciness). These are often configured via `btRigidBody::setDamping` [src/BulletDynamics/Dynamics/btRigidBody.cpp:100-103]() and similar methods.
-   **Activation State:** Rigid bodies can be "active" (simulated) or "sleeping" (temporarily inactive to save computation). The `btRigidBody::setActivationState` [src/BulletDynamics/Dynamics/btRigidBody.cpp:105-108]() method controls this.
-   **World Transform:** The position and orientation of the rigid body in world space, represented by a `btTransform` [src/LinearMath/btTransform.h]().
-   **Collision Flags:** Inherited from `btCollisionObject`, these flags control various collision behaviors, such as whether the object is a static, kinematic, or dynamic body.

**Integration into the World:**
`btRigidBody` instances are added to a `btDiscreteDynamicsWorld` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h]() for simulation. The dynamics world manages the broadphase, narrowphase, and constraint solving for all rigid bodies.

**Diagram: btRigidBody Components**
```mermaid
classDiagram
    class btRigidBody {
        +btMotionState* m_motionState
        +btCollisionShape* m_collisionShape
        +btScalar m_mass
        +btVector3 m_invInertiaTensorWorld
        +btTransform m_worldTransform
        +btVector3 m_linearVelocity
        +btVector3 m_angularVelocity
        +setDamping(btScalar, btScalar)
        +setActivationState(int)
    }

    class btCollisionObject {
        +btCollisionShape* m_collisionShape
        +btTransform m_worldTransform
        +int m_collisionFlags
    }

    class btMotionState {
        <<interface>>
        +getWorldTransform(btTransform&)
        +setWorldTransform(const btTransform&)
    }

    class btCollisionShape {
        <<interface>>
    }

    btRigidBody --|> btCollisionObject : inherits
    btRigidBody "1" -- "0..1" btMotionState : uses
    btCollisionObject "1" -- "1" btCollisionShape : has
```
Sources:
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h:100]()
- [src/BulletDynamics/Dynamics/btRigidBody.cpp:100-103]()
- [src/BulletDynamics/Dynamics/btRigidBody.cpp:105-108]()
- [src/BulletDynamics/Dynamics/btRigidBody.h]()
- [src/BulletDynamics/Dynamics/btRigidBody.h:100]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h]()
- [src/LinearMath/btTransform.h]()

## btMultiBody
The `btMultiBody` class [src/BulletDynamics/Featherstone/btMultiBody.h]() represents an articulated rigid body system, often used for simulating robots or other mechanisms with interconnected links and joints. It implements the Featherstone algorithm (specifically, the Articulated Body Algorithm - ABA) for efficient forward and inverse dynamics calculations.

**Key Characteristics:**
-   **Base and Links:** A `btMultiBody` consists of a base (root) and a hierarchy of `btMultiBodyLink` objects [src/BulletDynamics/Featherstone/btMultiBody.h:100](). Each link represents a rigid segment of the articulated body.
-   **Joints:** Links are connected by joints, which define the degrees of freedom (DoF) between them. Bullet supports various joint types (e.g., revolute, prismatic, fixed).
-   **Colliders:** Each link can have an associated `btMultiBodyLinkCollider` [src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h](), which is a `btCollisionObject` used for collision detection.
-   **Dynamics World:** `btMultiBody` instances are simulated within a `btMultiBodyDynamicsWorld` [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h](), which handles the Featherstone algorithm, constraint solving, and integration.
-   **Inverse Dynamics/Kinematics:** The `btMultiBodyTree` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:9]() and `InverseDynamics` module provide functionality for inverse dynamics (calculating joint torques for desired accelerations) and inverse kinematics (calculating joint positions for desired end-effector poses).
-   **MLCP Solvers:** `btMultiBody` systems often use MLCP (Mixed Linear Complementarity Problem) solvers like `btDantzigSolver` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:13]() or `btSolveProjectedGaussSeidel` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:14]() for resolving contacts and constraints.

**Creation and Configuration:**
Multi-bodies are typically created by importing model formats like URDF or MJCF. The `BulletURDFImporter` [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h]() and `BulletMJCFImporter` [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp]() convert these descriptions into `btMultiBody` structures.

**Diagram: btMultiBody Structure**
```mermaid
classDiagram
    class btMultiBody {
        +int m_numLinks
        +btMultiBodyLink* m_links
        +btMultiBodyLinkCollider* m_baseCollider
        +btMultiBodyLinkCollider** m_linkColliders
        +btMultiBodyDynamicsWorld* m_world
        +calculateTransforms()
        +forwardDynamics()
        +inverseDynamics()
    }

    class btMultiBodyLink {
        +int m_parent
        +btVector3 m_dofCount
        +btMultiBodyJointType m_jointType
        +btMultiBodyLinkCollider* m_collider
    }

    class btMultiBodyLinkCollider {
        +btMultiBody* m_multiBody
        +int m_link
    }

    class btMultiBodyDynamicsWorld {
        +btAlignedObjectArray<btMultiBody*> m_multiBodies
        +btMultiBodyConstraintSolver* m_solver
    }

    btMultiBody "1" -- "1" btMultiBodyLinkCollider : has base collider
    btMultiBody "1" -- "*" btMultiBodyLink : contains
    btMultiBodyLink "1" -- "1" btMultiBodyLinkCollider : has link collider
    btMultiBodyDynamicsWorld "1" -- "*" btMultiBody : manages
```
Sources:
- [examples/Importers/ImportMJCFDemo/BulletMJCFImporter.cpp]()
- [examples/Importers/ImportURDFDemo/BulletUrdfImporter.h]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:13]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:14]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:9]()
- [src/BulletDynamics/Featherstone/btMultiBody.h]()
- [src/BulletDynamics/Featherstone/btMultiBody.h:100]()
- [src/BulletDynamics/Featherstone/btMultiBodyDynamicsWorld.h]()
- [src/BulletDynamics/Featherstone/btMultiBodyLinkCollider.h]()

## btDiscreteDynamicsWorld
The `btDiscreteDynamicsWorld` class [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h]() is the primary class for simulating rigid body dynamics in Bullet Physics. It manages all the rigid bodies, collision objects, and constraints in the simulation, and orchestrates the steps of the physics simulation loop.

**Key Components and Workflow:**
1.  **Broadphase:** Uses a `btBroadphaseInterface` (e.g., `btDbvtBroadphase` or `btAxisSweep3`) to quickly identify potential collision pairs between objects.
2.  **Narrowphase:** Uses a `btCollisionDispatcher` to generate detailed contact points (manifolds) for the potential collision pairs identified by the broadphase. This involves algorithms like GJK and EPA.
3.  **Constraint Solver:** Employs a `btConstraintSolver` (typically `btSequentialImpulseConstraintSolver` [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h]()) to resolve contacts and joint constraints, preventing interpenetration and enforcing joint limits.
4.  **Integration:** Updates the positions and velocities of rigid bodies based on applied forces, torques, and solver results.
5.  **Collision Objects:** Manages `btCollisionObject` instances, including `btRigidBody` objects.
6.  **Multithreading:** Can be configured to use multithreading for parts of the simulation, such as collision detection or constraint solving, through `btDiscreteDynamicsWorldMt` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:100]() and `btThreadSupportInterface` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:151]().

**Simulation Loop:**
The core of the simulation is the `stepSimulation` method [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:100-103](), which performs the following steps:
1.  `internalPreTickCallback`: User-defined callback before each tick.
2.  `predictUnconstraintMotion`: Predicts motion without considering collisions or constraints.
3.  `performDiscreteCollisionDetection`: Detects collisions and generates contact points.
4.  `solveConstraints`: Resolves contacts and constraints using the solver.
5.  `integrateTransforms`: Updates final positions and orientations.
6.  `internalTickCallback`: User-defined callback after each tick.

**Diagram: btDiscreteDynamicsWorld Workflow**
```mermaid
graph TD
    A[btDiscreteDynamicsWorld::stepSimulation()] --> B{internalPreTickCallback};
    B --> C{predictUnconstraintMotion};
    C --> D{performDiscreteCollisionDetection};
    D --> E[btBroadphaseInterface];
    D --> F[btCollisionDispatcher];
    F --> G[btPersistentManifold (Contact Points)];
    G --> H{solveConstraints};
    H --> I[btConstraintSolver (e.g., btSequentialImpulseConstraintSolver)];
    I --> J{integrateTransforms};
    J --> K{internalTickCallback};
```
Sources:
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:151]()
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:100-103]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:100]()

## btSoftMultiBodyDynamicsWorld
The `btSoftMultiBodyDynamicsWorld` class [src/BulletSoftBody/btSoftMultiBodyDynamicsWorld.h]() extends the capabilities of `btMultiBodyDynamicsWorld` by integrating soft body simulation. This allows for interactions between rigid bodies, articulated multi-bodies, and deformable soft bodies within a single simulation environment.

**Key Features:**
-   **Combines Dynamics:** It manages `btRigidBody`, `btMultiBody`, and `btSoftBody` objects.
-   **Soft Body Solver:** It utilizes a `btSoftBodySolver` [src/BulletSoftBody/btSoftBodySolvers.h]() to handle the specific physics of soft bodies, such as deformation, internal forces, and soft-soft collisions.
-   **Collision Configuration:** Uses a `btSoftBodyRigidBodyCollisionConfiguration` [src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.h]() to define how different types of objects (rigid, soft, multi-body) interact during collision detection.
-   **Deformable Bodies:** This world can also support `btDeformableBodySolver` [src/BulletSoftBody/btDeformableBodySolver.h]() and `btDeformableMultiBodyDynamicsWorld` [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h]() for more advanced deformable body simulations, including reduced deformable bodies.

**Workflow:**
The `stepSimulation` method in `btSoftMultiBodyDynamicsWorld` orchestrates the simulation steps, ensuring that rigid bodies, multi-bodies, and soft bodies are all updated correctly and interact with each other. This typically involves:
1.  Updating rigid bodies and multi-bodies.
2.  Updating soft bodies, including their internal dynamics and interactions with other objects.
3.  Resolving all contacts and constraints.

**Diagram: btSoftMultiBodyDynamicsWorld Components**
```mermaid
classDiagram
    class btSoftMultiBodyDynamicsWorld {
        +btSoftBodySolver* m_softBodySolver
        +btAlignedObjectArray<btSoftBody*> m_softBodies
        +stepSimulation(btScalar, int, btScalar)
    }

    class btMultiBodyDynamicsWorld {
        +btAlignedObjectArray<btMultiBody*> m_multiBodies
        +btConstraintSolver* m_solver
    }

    class btDiscreteDynamicsWorld {
        +btAlignedObjectArray<btRigidBody*> m_rigidBodies
        +btCollisionDispatcher* m_dispatcher
    }

    class btSoftBodySolver {
        <<interface>>
    }

    class btSoftBody {
        // ... (details from btSoftBody entry)
    }

    class btMultiBody {
        // ... (details from btMultiBody entry)
    }

    class btRigidBody {
        // ... (details from btRigidBody entry)
    }

    btSoftMultiBodyDynamicsWorld --|> btMultiBodyDynamicsWorld : inherits
    btMultiBodyDynamicsWorld --|> btDiscreteDynamicsWorld : inherits
    btSoftMultiBodyDynamicsWorld "1" -- "1" btSoftBodySolver : uses
    btSoftMultiBodyDynamicsWorld "1" -- "*" btSoftBody : manages
    btMultiBodyDynamicsWorld "1" -- "*" btMultiBody : manages
    btDiscreteDynamicsWorld "1" -- "*" btRigidBody : manages
```
Sources:
- [src/BulletSoftBody/btDeformableBodySolver.h]()
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h]()
- [src/BulletSoftBody/btSoftBodyRigidBodyCollisionConfiguration.h]()
- [src/BulletSoftBody/btSoftBodySolvers.h]()
- [src/BulletSoftBody/btSoftMultiBodyDynamicsWorld.h]()

## btDeformableMultiBodyDynamicsWorld
The `btDeformableMultiBodyDynamicsWorld` class [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h]() is an advanced extension of `btSoftMultiBodyDynamicsWorld` specifically designed to handle deformable bodies with more sophisticated physics, often involving finite element methods (FEM) or reduced-order models.

**Key Features:**
-   **Deformable Body Solver:** It uses a `btDeformableBodySolver` [src/BulletSoftBody/btDeformableBodySolver.h]() (e.g., `btDeformableBackwardEulerObjective` [src/BulletSoftBody/btDeformableBackwardEulerObjective.h]()) to manage the complex dynamics of deformable objects. This solver typically handles implicit integration schemes for stability.
-   **Deformable Constraints:** It incorporates a `btDeformableMultiBodyConstraintSolver` [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h]() to resolve contacts and constraints involving deformable bodies, which can be more complex than rigid body constraints.
-   **Contact Projection:** The `btDeformableContactProjection` [src/BulletSoftBody/btDeformableContactProjection.cpp]() component is crucial for handling contacts between deformable bodies and other objects, ensuring realistic interaction and preventing interpenetration.
-   **Reduced Deformable Bodies:** This world is particularly suited for simulating `btReducedDeformableBody` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:124]() instances, which use pre-computed modes to efficiently simulate complex deformations.

**Workflow:**
The simulation steps in `btDeformableMultiBodyDynamicsWorld` are similar to `btSoftMultiBodyDynamicsWorld` but include additional phases for deformable body specific calculations:
1.  **Pre-computation:** For reduced deformable bodies, this might involve loading pre-computed modes.
2.  **Deformable Body Step:** The `btDeformableBodySolver` performs its integration and force calculations.
3.  **Contact Handling:** `btDeformableContactProjection` handles contacts, potentially involving iterative projection methods.
4.  **Constraint Solving:** The `btDeformableMultiBodyConstraintSolver` resolves all constraints.

**Diagram: btDeformableMultiBodyDynamicsWorld Components**
```mermaid
classDiagram
    class btDeformableMultiBodyDynamicsWorld {
        +btDeformableBodySolver* m_deformableBodySolver
        +btDeformableMultiBodyConstraintSolver* m_deformableConstraintSolver
        +stepSimulation(btScalar, int, btScalar)
    }

    class btSoftMultiBodyDynamicsWorld {
        // ... (inherits from this)
    }

    class btDeformableBodySolver {
        <<interface>>
        +btDeformableBackwardEulerObjective* m_objective
        +btDeformableContactProjection* m_contactProjection
    }

    class btDeformableMultiBodyConstraintSolver {
        // ...
    }

    class btDeformableBackwardEulerObjective {
        // ... (handles implicit integration)
    }

    class btDeformableContactProjection {
        // ... (handles deformable contacts)
    }

    btDeformableMultiBodyDynamicsWorld --|> btSoftMultiBodyDynamicsWorld : inherits
    btDeformableMultiBodyDynamicsWorld "1" -- "1" btDeformableBodySolver : uses
    btDeformableMultiBodyDynamicsWorld "1" -- "1" btDeformableMultiBodyConstraintSolver : uses
    btDeformableBodySolver "1" -- "1" btDeformableBackwardEulerObjective : uses
    btDeformableBodySolver "1" -- "1" btDeformableContactProjection : uses
```
Sources:
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:124]()
- [src/BulletSoftBody/btDeformableBackwardEulerObjective.h]()
- [src/BulletSoftBody/btDeformableContactConstraint.cpp]()
- [src/BulletSoftBody/btDeformableContactProjection.cpp]()
- [src/BulletSoftBody/btDeformableBodySolver.h]()
- [src/BulletSoftBody/btDeformableMultiBodyConstraintSolver.h]()
- [src/BulletSoftBody/btDeformableMultiBodyDynamicsWorld.h]()

## PhysicsClientC_API
The `PhysicsClientC_API` [examples/SharedMemory/PhysicsClientC_API.h]() is a C-style API that provides a low-level interface for clients to interact with the Bullet Physics server. It defines functions for connecting to the server, sending commands, and receiving status updates, forming the backbone of the client-server communication, especially for `pybullet`.

**Key Functions:**
-   `b3DisconnectSharedMemory`: Disconnects the client from the server [examples/SharedMemory/PhysicsClientC_API.h:44]().
-   `b3CanSubmitCommand`: Checks if a command can be submitted to the server [examples/SharedMemory/PhysicsClientC_API.h:47]().
-   `b3SubmitClientCommandAndWaitStatus`: Submits a command and waits for the server's response [examples/SharedMemory/PhysicsClientC_API.h:49-50](). This is the most common way to send commands.
-   `b3SubmitClientCommand`: Submits a command asynchronously [examples/SharedMemory/PhysicsClientC_API.h:54-55]().
-   `b3ProcessServerStatus`: Retrieves the status of a previously submitted command [examples/SharedMemory/PhysicsClientC_API.h:58-59]().
-   `b3GetStatusType`: Returns the type of the server status [examples/SharedMemory/PhysicsClientC_API.h:61]().
-   `b3LoadSdfCommandInit`, `b3LoadUrdfCommandInit`, `b3LoadBulletCommandInit`, etc.: Functions to initialize specific command structures for loading various file formats or performing actions [examples/SharedMemory/PhysicsClientC_API.cpp:12-22]().

**Usage in pybullet:**
The `pybullet` Python module [examples/pybullet/pybullet.c]() heavily relies on this C API to communicate with the physics server. Python functions in `pybullet` typically wrap these C API calls to provide a more user-friendly interface.

**Diagram: PhysicsClientC_API Interaction**
```mermaid
graph TD
    A[Python pybullet module] --> B{PhysicsClientC_API};
    B --> C[b3ConnectSharedMemory()];
    C --> D[b3LoadUrdfCommandInit()];
    D --> E[b3SubmitClientCommandAndWaitStatus()];
    E --> F[b3ProcessServerStatus()];
    F --> G[b3GetStatusType()];
    G --> H[b3DisconnectSharedMemory()];
    H --> B;
```
Sources:
- [examples/pybullet/pybullet.c]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:12-22]()
- [examples/SharedMemory/PhysicsClientC_API.h]()
- [examples/SharedMemory/PhysicsClientC_API.h:44]()
- [examples/SharedMemory/PhysicsClientC_API.h:47]()
- [examples/SharedMemory/PhysicsClientC_API.h:49-50]()
- [examples/SharedMemory/PhysicsClientC_API.h:54-55]()
- [examples/SharedMemory/PhysicsClientC_API.h:58-59]()
- [examples/SharedMemory/PhysicsClientC_API.h:61]()

## PhysicsServerCommandProcessor
The `PhysicsServerCommandProcessor` class [examples/SharedMemory/PhysicsServerCommandProcessor.h]() is the central component on the physics server side responsible for receiving, interpreting, and executing commands sent by clients via shared memory. It acts as the main dispatcher for all client requests.

**Core Functionality:**
-   **Command Reception:** It continuously monitors the shared memory for incoming `SharedMemoryCommand` structures from connected clients.
-   **Command Parsing:** It reads the `m_type` field of the `SharedMemoryCommand` [examples/SharedMemory/SharedMemoryCommands.h:43]() to determine the requested action.
-   **Command Execution:** Based on the command type, it calls the appropriate internal Bullet Physics functions or helper classes to perform the requested operation. This can involve:
    -   Loading models (URDF, SDF, MJCF) using `BulletUrdfImporter` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:4](), `BulletMJCFImporter` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:49]().
    -   Manipulating physics objects (e.g., `btRigidBody`, `btMultiBody`, `btSoftBody`).
    -   Stepping the simulation (`btDiscreteDynamicsWorld::stepSimulation`).
    -   Handling user debug drawing.
    -   Processing camera image requests.
    -   Managing plugins via `b3PluginManager` [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:61]().
-   **Status Generation:** After executing a command, it generates a `SharedMemoryStatus` [examples/SharedMemory/SharedMemoryPublic.h:127]() to inform the client about the outcome (success, failure, or result data).
-   **World Management:** It holds and manages the `btMultiBodyDynamicsWorld` (or `btSoftMultiBodyDynamicsWorld`/`btDeformableMultiBodyDynamicsWorld`) instance where the simulation takes place.

**Diagram: PhysicsServerCommandProcessor Role**
```mermaid
graph TD
    A[Client (e.g., pybullet)] --> B[Shared Memory Command];
    B --> C{PhysicsServerCommandProcessor};
    C --> D{Parse Command Type};
    D -- CMD_LOAD_URDF --> E[BulletUrdfImporter];
    D -- CMD_STEP_SIMULATION --> F[btMultiBodyDynamicsWorld::stepSimulation()];
    D -- CMD_REQUEST_CAMERA_IMAGE --> G[OpenGLGuiHelper/TinyRenderer];
    C --> H[Generate Shared Memory Status];
    H --> I[Shared Memory Status];
    I --> A;
```
Sources:
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:4]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:49]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:61]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.h]()
- [examples/SharedMemory/SharedMemoryCommands.h:43]()
- [examples/SharedMemory/SharedMemoryPublic.h:127]()

## pybullet
`pybullet` is the Python module that provides a comprehensive set of Python bindings for the Bullet Physics library. It enables Python developers to interact with the Bullet Physics engine, simulate rigid bodies, soft bodies, articulated robots, and render visualizations.

**Key Aspects:**
-   **Client-Server Architecture:** `pybullet` operates as a client to a Bullet Physics server. This server can run in the same process (direct mode), a separate process (shared memory mode), or even remotely (UDP/TCP/gRPC).
-   **C API Wrapper:** The Python module is built on top of the `PhysicsClientC_API` [examples/SharedMemory/PhysicsClientC_API.h](), which is a C interface for communicating with the physics server. The `pybullet.c` file [examples/pybullet/pybullet.c]() contains the core Python binding logic.
-   **Command-Based Interaction:** All interactions with the physics engine are done by sending commands (e.g., `CMD_LOAD_URDF`, `CMD_STEP_FORWARD_SIMULATION`) to the server and receiving status updates.
-   **Features:** `pybullet` exposes most of Bullet's capabilities, including:
    -   Loading various model formats (URDF, SDF, MJCF, OBJ).
    -   Controlling robot joints (position, velocity, torque control).
    -   Applying forces and torques.
    -   Querying object states (positions, velocities, joint states).
    -   Raycasting and collision queries.
    -   Rendering camera images (RGB, depth, segmentation masks).
    -   Logging and state saving/restoring.
-   **Numpy Integration:** `pybullet` can optionally integrate with NumPy for efficient handling of numerical data, especially for large arrays of positions, velocities, or images [setup.py:91-98]().

**Building pybullet:**
The `setup.py` script [setup.py]() is used to build the `pybullet` extension module. It compiles various C++ source files from the Bullet library and links them into the Python extension. It also includes options for parallel compilation [setup.py:12-59]() and configuring features like double precision or EGL rendering.

**Diagram: pybullet Architecture**
```mermaid
graph TD
    A[Python Script] --> B{pybullet Module};
    B --> C[C API Wrapper (pybullet.c)];
    C --> D[PhysicsClientC_API];
    D -- Shared Memory / Network --> E[Bullet Physics Server];
    E --> F[PhysicsServerCommandProcessor];
    F --> G[Bullet Physics Engine (btMultiBodyDynamicsWorld, etc.)];
    G --> H[Visualization (OpenGL/TinyRenderer)];
```
Sources:
- [examples/pybullet/pybullet.c]()
- [examples/SharedMemory/PhysicsClientC_API.h]()
- [setup.py]()
- [setup.py:12-59]()
- [setup.py:91-98]()