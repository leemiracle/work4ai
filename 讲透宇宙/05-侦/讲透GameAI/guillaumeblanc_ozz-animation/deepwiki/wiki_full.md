# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/linux.yml
- .github/workflows/macos.yml
- .github/workflows/wasm.yml
- .github/workflows/windows.yml
- CHANGES.md
- CMakeLists.txt
- README.md
- build-utils/cmake/compiler_settings.cmake
- build-utils/em-build.sh
- src/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/tools/CMakeLists.txt

</details>



Ozz-animation is an open-source C++ skeletal animation library designed for real-time applications such as games and interactive simulations. The library focuses on performance and memory efficiency through a data-oriented design, while remaining platform-agnostic and renderer-independent.

This overview introduces the ozz-animation library's purpose, architecture, and key components. For information about building and integrating the library, see [Getting Started](#1.1). For details about the animation pipeline, see [Animation Pipeline](#2).

## Core Features

- **Runtime Animation System** - Efficient playback, sampling, and blending of skeletal animations
- **Inverse Kinematics** - Two-bone, aim, and other IK solvers for procedural animation
- **SIMD-optimized Math** - Optimized vector, matrix, and quaternion operations
- **Animation Pipeline** - Tools to convert and optimize animations from industry-standard formats
- **Platform Independence** - Cross-platform support with no external dependencies for runtime components

Sources: [README.md:1-15](), [CHANGES.md:1-40]()

## Library Architecture

```mermaid
graph TD
    subgraph "Core Runtime"
        A["Animation Runtime"] --> M["Math Library"]
        A --> U["Utilities"]
        IK["Inverse Kinematics"] --> A
        IK --> M
    end
    
    subgraph "Animation Pipeline"
        T["Pipeline Tools"] --> A
        T --> FBXI["FBX Import"]
        T --> GLTFI["glTF Import"]
        T --> O["Optimization"]
        T --> ME["Motion Extraction"]
    end
    
    subgraph "Sample Framework"
        S["Sample Applications"] --> A
        S --> IK
        S --> R["OpenGL Renderer"]
        S --> G["ImGui Interface"]
    end
```

The ozz-animation library is organized into three main functional areas: core runtime components, animation pipeline tools, and sample applications. The runtime components form the heart of the library, while the pipeline tools convert and optimize animation data for runtime use.

Sources: [CMakeLists.txt:1-20](), [src/animation/offline/fbx/CMakeLists.txt:1-15]()

## Version and Status

Current version: **0.16.0**

Ozz-animation is actively maintained and tested on multiple platforms, including:
- Windows (Visual Studio 2015-2022)
- Linux (GCC/Clang)
- macOS (including Apple Silicon)
- WebAssembly

The build system is based on CMake with continuous integration through GitHub Actions.

Sources: [CMakeLists.txt:10-13](), [.github/workflows/linux.yml:1-30](), [.github/workflows/windows.yml:1-20](), [.github/workflows/macos.yml:1-20](), [.github/workflows/wasm.yml:1-20]()

## Animation Pipeline

```mermaid
flowchart LR
    subgraph "Source Formats"
        FBX["FBX Files"]
        GLTF["glTF Files"]
        Collada["Collada Files"]
        Other["Other Formats"]
    end
    
    subgraph "Conversion Tools"
        fbx2ozz["fbx2ozz Tool"]
        Config["JSON Configuration"]
    end
    
    subgraph "Optimization"
        AB["Animation Builder"]
        AO["Animation Optimizer"]
        AdB["Additive Animation Builder"]
        ME["Motion Extraction"]
    end
    
    subgraph "Runtime Formats"
        Skeleton["ozz::animation::Skeleton"]
        Animation["ozz::animation::Animation"]
        Tracks["ozz::animation::Track"]
        Motion["Motion Tracks"]
    end
    
    FBX --> fbx2ozz
    GLTF --> fbx2ozz
    Collada --> fbx2ozz
    Other --> fbx2ozz
    
    Config --> fbx2ozz
    
    fbx2ozz --> AB
    fbx2ozz --> AO
    fbx2ozz --> AdB
    fbx2ozz --> ME
    
    AB --> Skeleton
    AB --> Animation
    AO --> Animation
    AdB --> Animation
    ME --> Motion
    ME --> Animation
```

The animation pipeline converts external animation formats (FBX, glTF, Collada) into optimized runtime structures. The main entry point is the `fbx2ozz` tool, which can process a variety of input formats guided by a JSON configuration file. This pipeline produces:

- **Skeletons** - Joint hierarchies with rest poses
- **Animations** - Optimized keyframe animations for skeletons
- **Tracks** - Custom animation data like float values or triggers
- **Motion Tracks** - Extracted root motion for character movement

Sources: [src/animation/offline/fbx/CMakeLists.txt:25-50](), [CHANGES.md:5-20]()

## Runtime Animation System

The runtime animation system is the core of ozz-animation, providing efficient playback and manipulation of skeletal animations. The system uses a job-based architecture where each operation is encapsulated in a "job" object that can be executed independently, facilitating multithreaded implementations.

```mermaid
classDiagram
    class Skeleton {
        +int num_joints()
        +span~const int16_t~ joint_parents()
        +span~const Transform~ joint_rest_poses()
        +span~const char*~ joint_names()
    }
    
    class Animation {
        +float duration()
        +int num_tracks()
        +span~const float~ timepoints()
    }
    
    class SamplingJob {
        +Animation* animation
        +float ratio
        +Context* context
        +span~SoaTransform~ output
        +bool Run()
    }
    
    class BlendingJob {
        +span~const Layer~ layers
        +span~SoaTransform~ output
        +bool Run()
    }
    
    class LocalToModelJob {
        +Skeleton* skeleton
        +span~const SoaTransform~ input
        +span~Float4x4~ output
        +bool Run()
    }
    
    class IKJob {
        <<interface>>
        +bool Validate()
        +bool Run()
    }
    
    Animation -- SamplingJob
    SamplingJob -- BlendingJob
    Skeleton -- LocalToModelJob
    SamplingJob -- LocalToModelJob
    LocalToModelJob -- IKJob
```

Key components of the runtime system include:

- **Skeleton** - Defines the joint hierarchy and rest pose
- **Animation** - Contains compressed keyframe data for skeletal animation
- **SamplingJob** - Samples animation data at a specific time
- **BlendingJob** - Blends multiple animations together
- **LocalToModelJob** - Converts local-space transforms to model-space
- **IK Jobs** - Apply inverse kinematics procedurally

Sources: [CHANGES.md:30-40](), [CHANGES.md:145-170]()

## SIMD Math Library

The math library provides the foundation for efficient animation calculations, leveraging SIMD (Single Instruction, Multiple Data) instructions where available:

```mermaid
graph TD
    subgraph "Math Types"
        SF["SimdFloat4"]
        SI["SimdInt4"]
        F4x4["Float4x4"]
        SQ["SimdQuaternion"]
        ST["SoaTransform"]
    end
    
    subgraph "Operations"
        VA["Vector Arithmetic"]
        QO["Quaternion Operations"]
        MI["Matrix Interpolation"]
        TO["Transform Operations"]
    end
    
    subgraph "Implementations"
        SSE["SSE Implementation"]
        AVX["AVX Implementation"]
        FMA["FMA Implementation"]
        REF["Reference Implementation"]
    end
    
    SF --> VA
    SF --> QO
    SI --> VA
    F4x4 --> MI
    SQ --> QO
    ST --> TO
    
    VA --> SSE
    QO --> SSE
    MI --> SSE
    TO --> SSE
    
    VA --> AVX
    QO --> AVX
    MI --> AVX
    TO --> AVX
    
    VA --> FMA
    QO --> FMA
    MI --> FMA
    TO --> FMA
    
    VA --> REF
    QO --> REF
    MI --> REF
    TO --> REF
```

The math library provides:

- SIMD-optimized vector, matrix, and quaternion operations
- Structure of Arrays (SoA) data layout for SIMD efficiency
- Automatic selection of the best SIMD implementation (SSE, AVX, FMA)
- Reference implementation fallback for platforms without SIMD support

Sources: [CHANGES.md:153-158](), [build-utils/cmake/compiler_settings.cmake:40-43]()

## Tools and Utilities

Ozz-animation provides several command-line tools for converting and optimizing animations:

- **fbx2ozz** - Converts FBX, glTF, Collada, and other formats to ozz runtime formats
- **test2ozz** - Testing utility for the conversion process

These tools accept JSON configuration files that control import parameters, optimization settings, and output options.

Example configuration:
```json
{
  "skeleton": {
    "filename": "output_skeleton.ozz",
    "import": {
      "enable": true
    }
  },
  "animations": [
    {
      "filename": "output_animation.ozz",
      "optimize": true,
      "optimization_settings": {
        "tolerance": 0.001,
        "distance": 0.1
      }
    }
  ]
}
```

Sources: [src/animation/offline/fbx/CMakeLists.txt:25-54](), [test/animation/offline/tools/CMakeLists.txt:18-26]()

## Sample Framework

The sample framework provides examples of how to use the library's features in real applications:

```mermaid
graph TD
    subgraph "Sample Framework"
        Base["Application Base Class"]
        Renderer["OpenGL Renderer"]
        GUI["ImGui Interface"]
        PC["Playback Controller"]
    end
    
    subgraph "Animation Samples"
        Playback["Animation Playback"]
        Blending["Animation Blending"]
        AddBlend["Additive Blending"]
        IK["Inverse Kinematics"]
        MotionBlend["Motion Blending"]
        FootIK["Foot IK"]
        Optimize["Animation Optimization"]
    end
    
    Base --> Renderer
    Base --> GUI
    Base --> PC
    
    Playback --> Base
    Blending --> Base
    AddBlend --> Base
    IK --> Base
    MotionBlend --> Base
    FootIK --> Base
    Optimize --> Base
```

The sample framework includes:

- **Playback** - Basic animation loading and playback
- **Blending** - Multiple animation blending techniques
- **Inverse Kinematics** - Two-bone IK, look-at IK, and foot IK examples
- **Motion Extraction** - Root motion extraction and application
- **Optimization** - Animation data optimization techniques

Each sample demonstrates specific features of the library in a practical context.

Sources: [CHANGES.md:18-22](), [CHANGES.md:74-77](), [CHANGES.md:160-163]()

## Build Options

The library can be configured with various build options:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_SHARED_LIBS` | Build as shared libraries | OFF |
| `ozz_build_tools` | Build conversion tools | ON |
| `ozz_build_fbx` | Build FBX pipeline (requires FBX SDK) | ON |
| `ozz_build_gltf` | Build glTF importer | ON |
| `ozz_build_data` | Build data on code change | OFF |
| `ozz_build_samples` | Build sample applications | ON |
| `ozz_build_tests` | Build unit tests | ON |
| `ozz_build_simd_ref` | Force SIMD math reference implementation | OFF |
| `ozz_build_msvc_rt_dll` | Use MSVC DLL runtime (Windows) | OFF |

These options can be configured through CMake when building the library.

Sources: [CMakeLists.txt:16-26](), [build-utils/cmake/compiler_settings.cmake:40-45]()

## License and Contribution

Ozz-animation is distributed under the MIT License, making it suitable for both commercial and non-commercial projects. Contributions are welcome through GitHub in the form of bug reports, feature requests, and pull requests.

Sources: [README.md:44-47](), [README.md:37-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/linux.yml
- .github/workflows/macos.yml
- .github/workflows/wasm.yml
- .github/workflows/windows.yml
- README.md
- build-utils/cmake/modules/FindFbx.cmake
- build-utils/em-build.sh
- extern/glfw/CMakeLists.txt
- extern/glfw/lib/cocoa/cocoa_window.m

</details>



This guide provides step-by-step instructions for building and integrating the ozz-animation library into your project. It covers the prerequisites, build process for different platforms, library integration methods, and points you to further resources to start using the library effectively.

For an overview of the library's architecture and capabilities, see [Overview](#1).

## Prerequisites

Before building ozz-animation, you'll need the following tools and dependencies:

- **C++ Compiler**: ozz-animation requires a C++17 compatible compiler
- **CMake**: Version 3.8 or higher for build configuration
- **Git**: For cloning the repository

### Optional Dependencies

- **FBX SDK**: Required for the fbx2ozz converter to import FBX animations (recommended)
- **glTF libraries**: Required for glTF support (included automatically)
- **OpenGL**: Required for running samples (not needed for the runtime library)

Sources: [README.md:23-25]()

## Build Process Overview

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Configure["Configure with CMake"]
    Configure --> Options["Select Build Options"]
    Options --> Build["Build Library"]
    Build --> Sample["Build Samples (Optional)"]
    Build --> Test["Run Tests (Optional)"]
    Build --> Install["Install Library"]
    
    subgraph "Build Options"
        BuildType["CMAKE_BUILD_TYPE: 
        Debug/Release"]
        SharedLib["BUILD_SHARED_LIBS: 
        ON/OFF"]
        SIMD["ozz_build_simd_ref: 
        ON/OFF"]
        Samples["ozz_build_samples: 
        ON/OFF"]
        FBX["ozz_build_fbx: 
        ON/OFF"]
        GLTF["ozz_build_gltf: 
        ON/OFF"]
        Tests["ozz_build_tests: 
        ON/OFF"]
    end
```

Sources: [.github/workflows/linux.yml:8-13](), [.github/workflows/windows.yml:8-12](), [.github/workflows/macos.yml:8-11]()

## Cloning the Repository

```bash
git clone https://github.com/guillaumeblanc/ozz-animation.git
cd ozz-animation
```

## Building on Windows

1. Install the required tools:
   - Visual Studio 2019 or newer
   - CMake 3.8+
   - Optional: FBX SDK 2020.3.4 or compatible

2. Configure and build:

```bash
mkdir build
cd build
cmake -A x64 ..
cmake --build . --config Release
```

For debug builds, use `--config Debug`.

Sources: [.github/workflows/windows.yml:35-43]()

## Building on Linux

1. Install the required tools and dependencies:

```bash
sudo apt-get update
sudo apt-get install cmake build-essential libgl1-mesa-dev libglu1-mesa-dev
```

2. Configure and build:

```bash
mkdir build
cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
cmake --build .
```

Sources: [.github/workflows/linux.yml:53-55](), [.github/workflows/linux.yml:83-91]()

## Building on macOS

1. Install the required tools:
   - Xcode Command Line Tools
   - CMake (via Homebrew or direct download)

2. Configure and build:

```bash
mkdir build
cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
cmake --build .
```

Sources: [.github/workflows/macos.yml:26-34]()

## Building for WebAssembly

ozz-animation supports WebAssembly compilation via Emscripten:

1. Clone the Emscripten SDK in the extern directory:

```bash
mkdir -p extern
git clone https://github.com/emscripten-core/emsdk.git extern/emsdk
```

2. Use the provided script to build:

```bash
./build-utils/em-build.sh Release
```

This will automatically install and activate the latest Emscripten SDK, configure the project, and build it.

Sources: [build-utils/em-build.sh:1-22](), [.github/workflows/wasm.yml:11-19]()

## CMake Options

The following CMake options control how ozz-animation is built:

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Build type: Debug or Release | Not set |
| `BUILD_SHARED_LIBS` | Build as shared libraries rather than static | OFF |
| `ozz_build_simd_ref` | Use reference implementation for SIMD code | OFF |
| `ozz_build_samples` | Build sample applications | ON |
| `ozz_build_tests` | Build unit tests | ON |
| `ozz_build_fbx` | Build with FBX SDK support | ON if SDK found |
| `ozz_build_gltf` | Build with glTF support | ON |
| `ozz_build_data` | Build with sample data | ON |

Sources: [.github/workflows/linux.yml:83-83]()

## Installing the FBX SDK (Optional)

The FBX SDK is required for importing FBX animations. The library will automatically detect it if installed in the standard location.

### Windows
1. Download the FBX SDK 2020.3.4 or compatible from the Autodesk website
2. Run the installer and follow the default installation

### Linux
```bash
# Download and install FBX SDK
wget --user-agent='Mozilla/5.0' 'https://damassets.autodesk.net/content/dam/autodesk/www/adn/fbx/2020-3-4/fbx202034_fbxsdk_linux.tar.gz'
tar -xf fbx202034_fbxsdk_linux.tar.gz
sudo ./fbx202034_fbxsdk_linux /usr/local
```

### macOS
```bash
# Download and install FBX SDK
wget --user-agent='Mozilla/5.0' 'https://damassets.autodesk.net/content/dam/autodesk/www/adn/fbx/2020-3-4/fbx202034_fbxsdk_clang_mac.pkg.tgz'
tar -xf fbx202034_fbxsdk_clang_mac.pkg.tgz
sudo installer -pkg fbx202034_fbxsdk_clang_macos.pkg -target /
```

Sources: [.github/workflows/linux.yml:67-77](), [.github/workflows/macos.yml:16-24](), [.github/workflows/windows.yml:26-33](), [build-utils/cmake/modules/FindFbx.cmake:1-10]()

## Integration with Your Project

There are multiple ways to integrate ozz-animation into your project:

```mermaid
flowchart LR
    subgraph "Integration Options"
        CMake["CMake Integration"]
        Manual["Manual Integration"]
    end
    
    subgraph "CMake Integration"
        External["External Project"]
        Subdirectory["Add Subdirectory"]
        Package["Find Package"]
    end
    
    subgraph "Manual Integration"
        Static["Link Static Libraries"]
        Shared["Use Shared Libraries"]
    end
    
    CMake --> External
    CMake --> Subdirectory
    CMake --> Package
    Manual --> Static
    Manual --> Shared
```

Sources: [build-utils/cmake/modules/FindFbx.cmake:147-164]()

### CMake Integration (Recommended)

#### Method 1: As a Subdirectory

Add ozz-animation as a subdirectory in your CMake project:

```cmake
add_subdirectory(path/to/ozz-animation)
target_link_libraries(your_target ozz_animation)
```

#### Method 2: Using FetchContent

```cmake
include(FetchContent)
FetchContent_Declare(
    ozz
    GIT_REPOSITORY https://github.com/guillaumeblanc/ozz-animation.git
    GIT_TAG master  # or a specific tag/commit
)
FetchContent_MakeAvailable(ozz)

target_link_libraries(your_target ozz_animation)
```

#### Method 3: Install and Find Package

First, install the library:

```bash
cd build
cmake --install . --prefix=/path/to/installation
```

Then in your CMake project:

```cmake
find_package(ozz REQUIRED)
target_link_libraries(your_target ozz::animation)
```

### Manual Integration

If you're not using CMake, you can manually integrate the library:

1. Build the library as shown in the previous sections
2. Copy the headers from `include/` to your project
3. Link against the built libraries (static or shared)

## Library Components and Basic Usage

ozz-animation consists of several core components:

```mermaid
flowchart TD
    subgraph "Runtime Components"
        direction LR
        Animation["ozz::animation::Animation"]
        Skeleton["ozz::animation::Skeleton"]
        SamplingJob["ozz::animation::SamplingJob"]
        BlendingJob["ozz::animation::BlendingJob"]
        LocalToModelJob["ozz::animation::LocalToModelJob"]
    end
    
    subgraph "Pipeline Tools"
        Converter["fbx2ozz Tool"]
        Optimizer["Animation Optimizer"]
    end
    
    ModelFile["3D Model (.fbx, .gltf, etc.)"] --> Converter
    Converter --> |"Creates"| Animation
    Converter --> |"Creates"| Skeleton
    Animation --> SamplingJob
    Skeleton --> SamplingJob
    SamplingJob --> |"Local Transforms"| BlendingJob
    BlendingJob --> |"Blended Transforms"| LocalToModelJob
    LocalToModelJob --> |"Matrix Palette"| Renderer["Your Renderer"]
```

Sources: [README.md:9-11]()

### Basic Workflow

1. Convert animations from DCC tools to ozz format using fbx2ozz
2. Load the skeleton and animation at runtime
3. Sample the animation at the desired time
4. Convert the sampled local transforms to model-space matrices
5. Use the matrices for rendering

For more detailed information on using the runtime animation system, see [Runtime Animation System](#3).

## Running the Samples

ozz-animation comes with sample applications that demonstrate various features. After building:

```bash
# On Windows
.\build\bin\Release\sample_playback.exe

# On Linux/macOS
./build/bin/sample_playback
```

The samples provide practical examples of how to use the library and can serve as a reference for your implementation.

Sources: [README.md:15-18]()

## Next Steps

Now that you have built and integrated ozz-animation, you can:

1. Explore the [Animation Pipeline](#2) to learn how to convert your animations
2. Dive into the [Runtime Animation System](#3) for more details on animation playback
3. Check out the [Inverse Kinematics](#4) system for procedural animation
4. Learn about the [Math Library](#5) that powers the animation system

## Troubleshooting

### Common Build Issues

- **FBX SDK not found**: Ensure it's installed in the standard location or set the `FBX_DIR` environment variable
- **Compiler errors**: Make sure you're using a C++17 compatible compiler
- **Missing OpenGL**: Install OpenGL development packages for building samples

Sources: [build-utils/cmake/modules/FindFbx.cmake:332-334]()

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES.md
- CMakeLists.txt
- build-utils/cmake/compiler_settings.cmake
- src/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/tools/CMakeLists.txt

</details>



This page provides a comprehensive overview of the ozz-animation library's version history, highlighting key features, breaking changes, and improvements across different releases. Understanding the library's evolution helps developers track API changes that might affect their implementations and discover new features introduced in each version.

For information about getting started with the library, see [Getting Started](#1.1). For an overview of the library's architecture, see [Overview](#1).

## Version Timeline

```mermaid
gantt
    title Ozz-Animation Version Timeline
    dateFormat  YYYY-MM
    axisFormat %Y
    section Versions
    0.1.0 (Initial Release)       :milestone, m1, 2013-01, 0d
    0.2.0 - 0.5.0                 :2013-01, 2014-01
    0.6.0 (Breaking)              :milestone, m2, 2014-01, 0d
    0.7.0 - 0.9.0                 :2014-01, 2016-01
    0.10.0 (Breaking)             :milestone, m3, 2016-01, 0d
    0.11.0 (Breaking)             :milestone, m4, 2016-06, 0d
    0.12.0 - 0.14.3               :2016-06, 2021-01
    0.15.0 (Breaking)             :milestone, m5, 2021-01, 0d
    0.16.0 (Breaking, Current)    :milestone, m6, 2023-01, 0d
```

Sources: [CHANGES.md:1-425](), [CMakeLists.txt:9-13]()

## Major Breaking Changes

The following versions introduced breaking changes that require attention when upgrading:

```mermaid
graph TD
    subgraph "Breaking Changes by Version"
        v0.6.0["0.6.0"]
        v0.10.0["0.10.0"]
        v0.11.0["0.11.0"]
        v0.15.0["0.15.0"]
        v0.16.0["0.16.0"]
    end

    v0.6.0 --> |"Animation keyframe compression<br/>Changed serialization format"| Runtime
    v0.10.0 --> |"Animation sampling changed from time to ratio<br/>New serialization mechanism"| API
    v0.11.0 --> |"Skeleton joints changed from breadth-first to depth-first"| Data
    v0.15.0 --> |"Restructured compressed keyframes<br/>Requires rebuilding animations"| Data
    v0.16.0 --> |"*2ozz json configuration changes<br/>tracks is now an object not an array"| Tools

    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class v0.16.0 current;
```

Sources: [CHANGES.md:1-13](), [CHANGES.md:23-33](), [CHANGES.md:72-85](), [CHANGES.md:142-154](), [CHANGES.md:314-319]()

## Version 0.16.0 (Current)

The current stable release introduces significant improvements to motion handling and configuration format changes.

### Major Features

- **Root Motion Extraction**: Added `ozz::animation::offline::MotionExtraction` utility for extracting root motion from animations. This allows character movement (position and rotation) to be separated into dedicated tracks.
- **Motion Blending**: Implemented `ozz::animation::MotionBlendingJob` for blending root motion from multiple animations.
- **Improved Track Compaction**: Enhanced compression for identity and constant tracks.

### Breaking Changes

- **Configuration Format**: The `*2ozz` json configuration structure was changed. The `animations.tracks` is no longer an array but an object. See [src/animation/offline/tools/reference.json]() for the updated format.

### New Samples

- **Motion Extraction Sample**: Demonstrates root motion extraction parameters.
- **Motion Playback Sample**: Shows motion accumulation during animation playback.
- **Motion Blending Sample**: Demonstrates blending root motion from multiple animations.

Sources: [CHANGES.md:1-22](), [src/animation/offline/fbx/CMakeLists.txt:50-53]()

## Version 0.15.0

This version focused on animation data structure optimizations and performance improvements.

### Major Features

- **Fixed Additive Animation Blending**: Corrected quaternion multiplication order in additive animation builder and blending job. Note that this requires rebuilding animations.
- **Compressed Keyframe Restructuring**: Removed per-keyframe track index, replaced with an offset to the previous keyframe. This allows faster sequential backward reading.
- **Indexed Keyframe Times**: Reduced keyframe size by 17-25% by indexing timepoints. This reduces redundancy as timepoints are now shared across translations, rotations, and scales.
- **Iframe Support**: Added keyframe snapshots (iframes) for fast seeking into animations, based on precomputed sampling cache states.
- **Group Varint Encoding**: Implemented a compression utility used for iframe data.

### Breaking Changes

- **Animation Format**: Major changes to the animation data structure require rebuilding all runtime animations.

Sources: [CHANGES.md:23-40]()

## Version 0.14.x

This series of releases provided platform support improvements and various bugfixes.

### Version 0.14.3

- Added Visual Studio 2022 support for FBX SDK.

### Version 0.14.2

- Improved security by replacing `sprintf` with `snprintf`.
- Fixed compiler compatibility with GCC 11.

### Version 0.14.1

- Enhanced sample framework for use outside of the sample directory.
- Fixed various compiler warnings.

### Version 0.14.0

- Added support for shared libraries (DLLs) on Windows, Linux, and macOS.
- Improved skeleton joint naming in sample_fbx2mesh.
- Fixed glTF importer root joint detection.
- Renamed `SamplingCache` to `SamplingJob::Context`.
- Renamed skeleton bind pose to rest pose to avoid confusion with skinning bind pose.

Sources: [CHANGES.md:41-91]()

## Version 0.13.0

This version expanded file format support with glTF import capabilities.

### Major Features

- **glTF Import**: Added `gltf2ozz` command-line tool for importing animations and skeletons from glTF files.
- **Filename Sanitization**: Added automatic fixing of animation names when used as output filenames.
- **C++11 By Default**: Enabled C++11 features for all targets.
- **New Skinning Sample**: Added a sample to explain skinning matrices setup.

Sources: [CHANGES.md:92-106]()

## Version 0.12.x

These releases provided animation optimization improvements and bug fixes.

### Version 0.12.1

- Fixed memory overwrite when reallocating a smaller buffer using ozz default memory allocator.

### Version 0.12.0

- **Simplified AnimationOptimizer**: Reduced settings to a single tolerance and distance parameter.
- **Joint Optimization Overrides**: Added the ability to override optimization settings for specific joints.
- **Improved Optimization Algorithm**: Switched to Ramer–Douglas–Peucker decimation algorithm for better precision.
- **Smart Pointer**: Implemented `ScopedPtr` smart pointer for automatic memory management.

Sources: [CHANGES.md:107-139]()

## Version 0.11.0

This version added inverse kinematics capabilities and SIMD optimization.

### Major Features

- **Inverse Kinematics**: Added two-bone and aim inverse kinematic solvers for procedural animation.
- **Partial Hierarchy Updates**: Enhanced `LocalToModelJob` to support updating only part of a joint hierarchy.
- **SIMD Quaternions**: Implemented SIMD quaternions for more efficient math operations.
- **AVX and FMA Optimizations**: Added support for Advanced Vector Extensions and Fused Multiply-Add instructions.

### Breaking Changes

- **Joint Ordering**: Changed `Skeleton` joints from breadth-first to depth-first order, breaking compatibility with previous animation and skeleton archives.

Sources: [CHANGES.md:142-175]()

## Version 0.10.0

This version introduced user-channel tracks for custom animation data.

### Major Features

- **User Channels**: Added tracks of float, float2, float3, float4, and quaternion types for storing custom animation data.
- **Track Sampling**: New `TrackSamplingJob` to query track values for any time t.
- **Track Triggering**: Added `TrackTriggeringJob` to find rising and falling edges during a time period.
- **FBX Track Import**: Enhanced fbx2ozz to import tracks from FBX node properties.

### Breaking Changes

- **Animation Sampling**: Changed from absolute time to ratio (in [0,1] range), affecting `SamplingJob::time`.

Sources: [CHANGES.md:177-199]()

## Version 0.9.x

These releases focused on build improvements and modularization.

### Version 0.9.1

- Enhanced support for integrating with other projects via CMake.
- Added Travis-CI and AppVeyor continuous integration.
- Added MSVC runtime library selection options.

### Version 0.9.0

- **Removed DAE Tools**: Deprecated dae2* tools, with Collada support continuing through FBX SDK.
- **Animation Names**: Added name field to Animation data structure.
- **Memory Optimization**: Improved animation and skeleton allocation by merging buffers.
- **Animation Import**: Added wildcard support for importing multiple animations at once.

Sources: [CHANGES.md:200-237]()

## Version 0.8.0

This version added additive animation blending and improved compression.

### Major Features

- **Additive Blending**: Added support in `BlendingJob` for working with delta animations.
- **Delta Animation Builder**: New `AdditiveAnimationBuilder` utility to create animations suitable for additive blending.
- **Quaternion Compression**: Improved compression scheme by quantizing the 3 smallest components, reducing size by 50%.
- **Half-Float Compression**: Compressed translation and scale components to half-float, reducing size by 40%.

Sources: [CHANGES.md:237-257]()

## Version 0.7.x

These releases added skinning capabilities and expanded file format support.

### Version 0.7.3

- Changed license to the MIT License.

### Version 0.7.2

- Improved rotation accuracy during animation sampling and blending.
- Added support for more file formats in FBX tools: Autodesk AutoCAD DXF, Collada DAE, 3D Studio 3DS, and Alias OBJ.
- Used bind-pose transformation for non-animated joints.

### Version 0.7.1

- Updated to FBX SDK 2015.1 with Visual Studio 2013 support.

### Version 0.7.0

- **Skinning Support**: Added matrix palette skinning transformation in the new ozz_geometry library.
- Reorganized serialization headers for better usability.

Sources: [CHANGES.md:258-306]()

## Version 0.6.0

This version focused on animation compression.

### Major Features

- **Animation Compression**: Reduced memory footprint of keyframes by 40-50%.
- **Quaternion Compression**: Implemented a 12-byte encoding for quaternions (reduced from 24 bytes).
- **Half-Float Support**: Added conversion functions for float-to-half and half-to-float.

### Breaking Changes

- Changed `runtime::Animation` serialization format, requiring all animations to be rebuilt.

Sources: [CHANGES.md:307-320]()

## Version 0.5.0

This version improved serialization and added raw data export.

### Major Features

- **Raw Data Export**: Added export options for raw skeleton/animation formats.
- **Enhanced Serialization**: Added support for RawAnimation and RawSkeleton serialization.
- **Standard Integer Types**: Replaced ozz-specific integer types with standard ones from `<stdint.h>`.

Sources: [CHANGES.md:321-341]()

## Version 0.4.0

This version introduced the FBX import pipeline.

### Major Features

- **FBX Import**: Added fbx2skel and fbx2anim command-line tools.
- **Conversion Library**: Created ozz_animation_fbx for FBX import and conversion.
- **Tools Library**: Added ozz_animation_offline_tools to share common functionality.

Sources: [CHANGES.md:342-353]()

## Version 0.3.x

These releases expanded animation capabilities and platform support.

### Version 0.3.1

- Added keyboard camera controls to samples.
- Added Mac OSX support for the full pipeline.

### Version 0.3.0

- **Partial Animation Blending**: Added per-joint-weight coefficients for detailed blending control.
- **Range Structure**: Introduced `ozz::Range` for handling sequences of objects.
- **Multithreading**: Added sample demonstrating workload distribution using OpenMP.
- **Object Attachment**: Added sample showing how to attach objects to animated skeleton joints.

Sources: [CHANGES.md:354-387]()

## Version 0.2.0

This version introduced animation blending.

### Major Features

- **Animation Blending**: Added support for combining multiple animations.
- **Joint Limits**: Set maximum skeleton joints to 1023 to improve packing and allow stack allocations.
- **SIMD Enhancements**: Added signed/unsigned bit shift functions to the SIMD library.

Sources: [CHANGES.md:388-407]()

## Version 0.1.0 (Initial Release)

The initial public release established the core functionality of the library.

### Major Features

- **Animation Runtime**: Support for sampling animations at runtime.
- **Animation Building**: Conversion from raw/offline formats to runtime-ready data.
- **Collada Import**: Full pipeline for importing from Collada files.
- **Keyframe Optimization**: Tools for optimizing animation keyframes.
- **SIMD Math**: Scalar and vector math with SSE implementation.
- **Sample Applications**: Playback, millipede, and optimization demonstrations.

Sources: [CHANGES.md:407-429]()

## Feature Evolution Timeline

```mermaid
graph TB
    subgraph "Core Animation"
        Runtime["Animation Runtime<br/>(0.1.0)"]
        Blending["Animation Blending<br/>(0.2.0)"]
        PartialBlend["Partial Blending<br/>(0.3.0)"]
        Additive["Additive Blending<br/>(0.8.0)"]
        UserChannel["User Channels<br/>(0.10.0)"]
        IK["Inverse Kinematics<br/>(0.11.0)"]
        RootMotion["Root Motion<br/>(0.16.0)"]
    end
    
    subgraph "Import Pipeline"
        Collada["Collada Import<br/>(0.1.0)"]
        FBX["FBX Import<br/>(0.4.0)"]
        GLTF["glTF Import<br/>(0.13.0)"]
    end
    
    subgraph "Optimization"
        KeyOpt["Keyframe Optimizer<br/>(0.1.0)"]
        Compression["Animation Compression<br/>(0.6.0)"]
        RDP["Improved Decimation<br/>(0.12.0)"]
        IFrame["IFrame Support<br/>(0.15.0)"]
    end
    
    Runtime --> Blending
    Blending --> PartialBlend
    PartialBlend --> Additive
    Runtime --> UserChannel
    Runtime --> IK
    Runtime --> RootMotion
    
    Collada --> FBX
    FBX --> GLTF
    
    KeyOpt --> Compression
    Compression --> RDP
    RDP --> IFrame
```

Sources: [CHANGES.md:1-429]()

## Build Support Evolution

The following table shows how platform and compiler support has evolved:

| Version | New Platform/Compiler Support |
|---------|-------------------------------|
| 0.1.0   | Initial CMake build pipeline  |
| 0.3.1   | Mac OSX support               |
| 0.5.0   | Emscripten/WebGL support      |
| 0.8.0   | C++11 build option            |
| 0.9.1   | Travis CI, AppVeyor           |
| 0.11.0  | AVX, FMA optimizations        |
| 0.14.0  | Shared libraries (DLL)        |
| 0.14.3  | VS2022 compiler support       |
| 0.15.0  | WebAssembly CI                |

Sources: [CHANGES.md:61-70](), [CHANGES.md:356-362](), [CHANGES.md:88-91](), [CHANGES.md:249-252](), [CHANGES.md:205-209](), [CHANGES.md:156-159](), [CHANGES.md:37-39](), [CHANGES.md:44-45]()

## Tool Evolution

```mermaid
flowchart LR
    subgraph "Initial Tools (0.1.0)"
        dae2skel["dae2skel"]
        dae2anim["dae2anim"]
    end
    
    subgraph "FBX Tools (0.4.0)"
        fbx2skel["fbx2skel"]
        fbx2anim["fbx2anim"]
    end
    
    subgraph "Unified Tools (0.10.0)"
        fbx2ozz["fbx2ozz"]
    end
    
    subgraph "GLTF Tools (0.13.0)"
        gltf2ozz["gltf2ozz"]
    end
    
    dae2skel --> |"Deprecated (0.9.0)"| fbx2skel
    dae2anim --> |"Deprecated (0.9.0)"| fbx2anim
    
    fbx2skel --> |"Merged (0.10.0)"| fbx2ozz
    fbx2anim --> |"Merged (0.10.0)"| fbx2ozz
    
    fbx2ozz --> |"Inspired (0.13.0)"| gltf2ozz
```

Sources: [CHANGES.md:179-187](), [CHANGES.md:214-215](), [CHANGES.md:342-353](), [CHANGES.md:96-98]()

---

# Page: Animation Pipeline

# Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES.md
- CMakeLists.txt
- build-utils/cmake/compiler_settings.cmake
- include/ozz/animation/offline/motion_extractor.h
- src/animation/offline/fbx/CMakeLists.txt
- src/animation/offline/motion_extractor.cc
- src/animation/offline/tools/import2ozz_anim.cc
- src/animation/offline/tools/import2ozz_config.cc
- src/animation/offline/tools/import2ozz_track.cc
- src/animation/offline/tools/reference.json
- test/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/motion_extractor_tests.cc
- test/animation/offline/tools/CMakeLists.txt

</details>



The Animation Pipeline in ozz-animation is responsible for converting animation data from various source file formats into optimized runtime formats that the ozz library can efficiently use at runtime. This page explains the process of transforming external animation formats (such as FBX, glTF, and Collada) into ozz's runtime formats, including the optimization stages and motion extraction capabilities.

For information about actually playing animations at runtime, see [Runtime Animation System](#3).

## Overview

The animation pipeline serves as a bridge between content creation tools and the runtime animation system. It performs several key steps:

1. **Import** animation data from external formats
2. **Convert** to ozz's internal representation
3. **Optimize** animations to reduce memory footprint and improve performance
4. **Extract motion** for root motion-based animations
5. **Build** optimized runtime animation formats
6. **Serialize** to binary files for efficient loading

```mermaid
flowchart TD
    subgraph "External Animation Formats"
        FBX["FBX Files"]
        GLTF["glTF Files"]
        Collada["Collada Files"]
    end
    
    subgraph "Conversion Tools"
        fbx2ozz["fbx2ozz"]
        Config["JSON Configuration"]
    end
    
    subgraph "Raw Data"
        RawSkeleton["RawSkeleton"]
        RawAnimation["RawAnimation"]
        RawTracks["RawTracks"]
    end
    
    subgraph "Optimization"
        AnimOptimizer["AnimationOptimizer"]
        TrackOptimizer["TrackOptimizer"]
        MotionExtractor["MotionExtractor"]
    end
    
    subgraph "Runtime Data"
        Skeleton["Skeleton"]
        Animation["Animation"]
        Tracks["Tracks"]
    end
    
    FBX --> fbx2ozz
    GLTF --> fbx2ozz
    Collada --> fbx2ozz
    Config --> fbx2ozz
    
    fbx2ozz --> RawSkeleton
    fbx2ozz --> RawAnimation
    fbx2ozz --> RawTracks
    
    RawSkeleton --> Skeleton
    RawAnimation --> AnimOptimizer
    RawTracks --> TrackOptimizer
    RawAnimation --> MotionExtractor
    
    AnimOptimizer --> Animation
    TrackOptimizer --> Tracks
    MotionExtractor --> Tracks
    MotionExtractor --> RawAnimation
```

Sources:
- [CHANGES.md:5-15]()
- [src/animation/offline/fbx/CMakeLists.txt:25-36]()
- [src/animation/offline/tools/import2ozz_anim.cc]()
- [src/animation/offline/tools/import2ozz_track.cc]()

## Conversion Tools

The primary tools for converting animations from external formats to ozz runtime formats are the command-line utilities in the ozz toolchain:

- **fbx2ozz**: Converts from FBX, glTF, Collada, and other formats supported by the FBX SDK
- **gltf2ozz**: Specialized converter for glTF files

These tools share the same JSON-based configuration format, which specifies conversion parameters for skeletons, animations, and tracks.

### Configuration Format

The conversion process is controlled by a JSON configuration file that defines how skeletons, animations, and tracks should be imported, processed, and exported.

Key configuration options include:

- **Skeleton**: Import settings and output filename
- **Animations**: List of animations to import with settings for each:
  - Optimization parameters
  - Additive animation options
  - Sampling rate
  - Motion extraction settings
- **Tracks**: Additional animation data tracks

Example configuration snippet:

```json
{
  "skeleton": {
    "filename": "character_skeleton.ozz",
    "import": { "enable": true }
  },
  "animations": [
    {
      "clip": "walk",
      "filename": "walk.ozz",
      "optimize": true,
      "tracks": {
        "motion": {
          "enable": true,
          "filename": "walk_motion.ozz"
        }
      }
    }
  ]
}
```

For a complete reference of all configuration options, see [src/animation/offline/tools/reference.json]().

Sources:
- [CHANGES.md:13-14]()
- [src/animation/offline/tools/reference.json]()
- [src/animation/offline/tools/import2ozz_config.cc]()

## Raw and Runtime Formats

The animation pipeline works with two main types of data structures:

1. **Raw formats** - Intermediate representation with easy-to-edit data structures
2. **Runtime formats** - Optimized for runtime performance and memory usage

```mermaid
classDiagram
    class RawSkeleton {
        +vector<Joint> roots
        +bool Validate()
    }
    
    class RawAnimation {
        +string name
        +float duration
        +vector<JointTrack> tracks
        +bool Validate()
    }
    
    class RawTrack {
        +string name
        +vector<Keyframe> keyframes
        +bool Validate()
    }
    
    class Skeleton {
        +int num_joints()
        +vector<SoaTransform> joint_rest_poses()
        +vector<int16_t> joint_parents()
        +vector<const char*> joint_names()
    }
    
    class Animation {
        +float duration()
        +int num_tracks()
        +vector<float> timepoints()
        +KeyframesCtrl translations_ctrl()
        +KeyframesCtrl rotations_ctrl()
        +KeyframesCtrl scales_ctrl()
    }
    
    class Track {
        +int size()
        +float duration()
        +vector<Float> keyframes
    }
    
    RawSkeleton --> Skeleton : SkeletonBuilder
    RawAnimation --> Animation : AnimationBuilder
    RawTrack --> Track : TrackBuilder
```

Sources:
- [src/animation/offline/tools/import2ozz_anim.cc:90-136]()
- [src/animation/offline/tools/import2ozz_anim.cc:262-304]()
- [src/animation/offline/tools/import2ozz_track.cc:108-146]()

## Import Process

The animation import process converts from external animation formats to ozz's internal data structures. This is handled primarily by the conversion tools through these steps:

1. **Load source file** - Read FBX, glTF, Collada, or other supported format
2. **Extract skeleton** - Build joint hierarchy and rest pose transforms
3. **Extract animations** - Convert animation clips with time, position, rotation, and scale keys
4. **Process properties** - Extract additional animation properties as tracks
5. **Build runtime formats** - Convert raw formats to runtime formats
6. **Serialize** - Write binary files for efficient loading

```mermaid
flowchart TD
    SourceFile["Source File\n(FBX, glTF, Collada)"] --> LoadFile["1. Load File"]
    LoadFile --> ExtractSkel["2. Extract Skeleton"]
    LoadFile --> ExtractAnim["3. Extract Animations"]
    LoadFile --> ExtractProps["4. Extract Properties"]
    
    ExtractSkel --> |RawSkeleton| BuildSkel["5a. Build Runtime Skeleton"]
    ExtractAnim --> |RawAnimation| ProcessAnim["5b. Process Animation"]
    ExtractProps --> |RawTracks| ProcessTracks["5c. Process Tracks"]
    
    ProcessAnim --> ExtractMotion["Optional:\nExtract Motion"]
    ProcessAnim --> Optimize["Optional:\nOptimize Animation"]
    ProcessAnim --> BuildAnim["Build Runtime Animation"]
    
    ProcessTracks --> OptTracks["Optional:\nOptimize Tracks"]
    ProcessTracks --> BuildTracks["Build Runtime Tracks"]
    
    BuildSkel --> SerializeSkel["6a. Serialize Skeleton"]
    BuildAnim --> SerializeAnim["6b. Serialize Animation"]
    BuildTracks --> SerializeTracks["6c. Serialize Tracks"]
    ExtractMotion --> SerializeMotion["6d. Serialize Motion Tracks"]
```

Sources:
- [src/animation/offline/tools/import2ozz_anim.cc:312-438]()
- [src/animation/offline/fbx/CMakeLists.txt:25-36]()
- [test/animation/offline/tools/CMakeLists.txt:24-26]()

## Animation Optimization

Animation optimization reduces memory footprint and improves runtime performance by removing redundant or low-impact keyframes. Ozz uses a Ramer–Douglas–Peucker algorithm for keyframe reduction.

The optimization process works by:

1. Computing the error introduced by removing a keyframe
2. Removing keyframes that introduce errors below a specified tolerance
3. Preserving the first and last keyframes to maintain animation boundaries

The optimizer can be configured with:

- **Tolerance**: Maximum error allowed by optimization on a joint hierarchy
- **Distance**: Distance from joint at which error is measured (allows for adjusting impact on skinning)
- **Per-joint settings**: Override global optimization settings for specific joints

```mermaid
flowchart LR
    subgraph "Original Animation"
        OriginalKeys["Many Keyframes"]
    end
    
    subgraph "Optimization Process"
        Tolerance["Tolerance Setting"]
        Distance["Distance Setting"]
        Algorithm["Ramer–Douglas–Peucker\nDecimation Algorithm"]
    end
    
    subgraph "Optimized Animation"
        OptimizedKeys["Fewer Keyframes"]
    end
    
    OriginalKeys --> Algorithm
    Tolerance --> Algorithm
    Distance --> Algorithm
    Algorithm --> OptimizedKeys
    
    subgraph "Per-Joint Configuration"
        JointOverrides["Joint-Specific\nSettings"]
    end
    
    JointOverrides --> Algorithm
```

Sources:
- [CHANGES.md:126-132]()
- [src/animation/offline/tools/import2ozz_anim.cc:58-87]()
- [src/animation/offline/tools/import2ozz_anim.cc:168-225]()
- [src/animation/offline/tools/import2ozz_config.cc:247-279]()

## Motion Extraction

Motion extraction is a feature added in version 0.16.0 that allows for extracting root motion from animations. Root motion defines how a character moves (translates and rotates) during an animation.

The process works by:

1. Extracting motion (position and rotation) from a root joint
2. Removing (baking) that motion from the original animation
3. Creating separate tracks for the extracted motion

At runtime, the application can apply the extracted motion to the character's transform while playing the baked animation, effectively reconstructing the original animation.

```mermaid
flowchart TD
    subgraph "Input Animation"
        InputAnim["Animation with\nRoot Motion"]
    end
    
    subgraph "Motion Extraction"
        MotionExtract["MotionExtractor"]
        
        subgraph "Settings"
            PositionSettings["Position Settings\n- Components (X,Y,Z)\n- Reference\n- Bake\n- Loop"]
            RotationSettings["Rotation Settings\n- Components (X,Y,Z)\n- Reference\n- Bake\n- Loop"]
        end
    end
    
    subgraph "Output"
        MotionTracks["Motion Tracks\n- Position Track\n- Rotation Track"]
        BakedAnim["Animation without\nRoot Motion"]
    end
    
    InputAnim --> MotionExtract
    PositionSettings --> MotionExtract
    RotationSettings --> MotionExtract
    MotionExtract --> MotionTracks
    MotionExtract --> BakedAnim
```

Key options for motion extraction include:

- **Components**: Which position/rotation components to extract (e.g., XZ for position, Y for rotation)
- **Reference**: Coordinate system for measuring motion (absolute, skeleton rest pose, or animation's first frame)
- **Bake**: Whether to remove extracted motion from the source animation
- **Loop**: Adjust extracted motion to make it loopable

Sources:
- [CHANGES.md:6-13]()
- [include/ozz/animation/offline/motion_extractor.h:43-93]()
- [src/animation/offline/motion_extractor.cc:82-251]()
- [src/animation/offline/tools/import2ozz_track.cc:359-468]()

## Animation Building

After processing the raw animation data, the pipeline builds optimized runtime formats suitable for efficient playback. This process includes:

1. **Compressing** animation data to reduce memory footprint
2. **Generating iframes** (keyframe snapshots) for fast seeking
3. **Optimizing** for runtime sampling performance

Compression techniques include:
- Quaternion compression (3 of 4 components are quantized)
- Translation and scale components compressed to half float

```mermaid
flowchart TD
    subgraph "Raw Animation"
        RawAnim["RawAnimation"]
    end
    
    subgraph "Animation Builder"
        Builder["AnimationBuilder"]
        IFrameGen["IFrame Generation"]
        Compression["Data Compression"]
    end
    
    subgraph "Runtime Animation"
        RuntimeAnim["Animation"]
        subgraph "Compressed Data"
            CompressedKeys["Compressed Keyframes"]
            IFrames["IFrames for Fast Seeking"]
            IndexedTime["Indexed Timepoints"]
        end
    end
    
    RawAnim --> Builder
    Builder --> IFrameGen
    Builder --> Compression
    IFrameGen --> IFrames
    Compression --> CompressedKeys
    Builder --> IndexedTime
    
    CompressedKeys --> RuntimeAnim
    IFrames --> RuntimeAnim
    IndexedTime --> RuntimeAnim
```

Sources:
- [CHANGES.md:28-36]()
- [CHANGES.md:312-316]()
- [src/animation/offline/tools/import2ozz_anim.cc:262-272]()

## Command-Line Usage

The animation pipeline is typically accessed through the command-line tools. The most common is `fbx2ozz`, which has the following basic usage:

```
fbx2ozz --file=input.fbx --config=config.json
```

Additional options include:

- `--config`: JSON configuration string
- `--config_file`: Path to JSON configuration file
- `--config_dump_reference`: Dumps reference configuration to a file
- `--endian`: Output endianness (little/big/native)
- `--log_level`: Verbosity level for logging

Sources:
- [test/animation/offline/tools/CMakeLists.txt:32-49]()
- [test/animation/offline/fbx/CMakeLists.txt:11-13]()
- [src/animation/offline/tools/import2ozz_config.cc:48-54]()

## Common Workflow

The typical workflow for preparing animations for use in the ozz runtime:

1. **Prepare source files** in DCC tools (Maya, Blender, etc.)
2. **Create configuration** JSON file with import settings
3. **Run conversion tool** (e.g., `fbx2ozz`) to process animations
4. **Load generated files** at runtime using the ozz animation runtime API

Example conversion:

```
fbx2ozz --file=character.fbx --config_file=config.json
```

This produces:
- `character_skeleton.ozz`: Runtime skeleton
- `walk.ozz`, `run.ozz`, etc.: Runtime animations
- `walk_motion_track.ozz`, etc.: Motion tracks if enabled

Sources:
- [src/animation/offline/fbx/CMakeLists.txt:39-78]()
- [test/animation/offline/fbx/CMakeLists.txt:57-65]()

## Conclusion

The animation pipeline is a crucial part of the ozz-animation library, providing the tools and processes needed to convert animations from content creation formats to optimized runtime formats. By leveraging features like animation optimization and motion extraction, developers can achieve high-performance animation playback while maintaining artistic fidelity.

For information on how to use the processed animations at runtime, see [Runtime Animation System](#3).

Sources:
- [CHANGES.md:5-15]()

---

# Page: fbx2ozz Toolchain

# fbx2ozz Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES.md
- CMakeLists.txt
- build-utils/cmake/compiler_settings.cmake
- include/ozz/animation/offline/motion_extractor.h
- src/animation/offline/fbx/CMakeLists.txt
- src/animation/offline/motion_extractor.cc
- src/animation/offline/tools/import2ozz_anim.cc
- src/animation/offline/tools/import2ozz_config.cc
- src/animation/offline/tools/import2ozz_track.cc
- src/animation/offline/tools/reference.json
- test/animation/offline/fbx/CMakeLists.txt
- test/animation/offline/motion_extractor_tests.cc
- test/animation/offline/tools/CMakeLists.txt

</details>



The fbx2ozz toolchain is a command-line utility that converts animation data from external formats (FBX, Collada DAE, OBJ, DXF, and more) into ozz-animation's runtime formats. It serves as the entry point for the animation pipeline, transforming source animation data into optimized formats suitable for use with the ozz-animation runtime library. For details on animation optimization, see [Animation Optimization](#2.2), and for information about motion extraction, see [Motion Extraction](#2.3).

## Overview

The fbx2ozz toolchain bridges the gap between content creation tools and the ozz-animation runtime by:

1. Importing skeletons and animations from common 3D file formats
2. Processing the imported data (optimization, additive animation creation, etc.)
3. Exporting the processed data to ozz binary formats
4. Extracting additional data like property tracks and root motion

```mermaid
flowchart LR
    subgraph "External Formats"
        FBX[".fbx Files"]
        DAE[".dae Files"]
        OBJ[".obj Files"]
        DXF[".dxf Files"]
        GLTF[".gltf Files"]
    end
    
    subgraph "fbx2ozz Toolchain"
        config["JSON Configuration"]
        fbx2ozz["fbx2ozz Tool"]
        
        subgraph "Processors"
            skelImport["Skeleton Import"]
            animImport["Animation Import"]
            trackImport["Track Import"]
            motionExtract["Motion Extraction"]
        end
    end
    
    subgraph "Runtime Assets"
        skeleton["Skeleton (.ozz)"]
        animation["Animation (.ozz)"]
        propTracks["Property Tracks (.ozz)"]
        motionTracks["Motion Tracks (.ozz)"]
    end
    
    FBX --> fbx2ozz
    DAE --> fbx2ozz
    OBJ --> fbx2ozz
    DXF --> fbx2ozz
    GLTF --> fbx2ozz
    
    config --> fbx2ozz
    
    fbx2ozz --> skelImport
    fbx2ozz --> animImport
    fbx2ozz --> trackImport
    fbx2ozz --> motionExtract
    
    skelImport --> skeleton
    animImport --> animation
    trackImport --> propTracks
    motionExtract --> motionTracks
    motionExtract --> animation
```

Sources: [src/animation/offline/fbx/CMakeLists.txt](), [CHANGES.md:7-21]()

## Command Line Usage

The fbx2ozz tool can be invoked from the command line with the following syntax:

```
fbx2ozz --file=<input_file_path> --config=<json_config> [options]
```

or

```
fbx2ozz --file=<input_file_path> --config_file=<json_config_path> [options]
```

### Common Options

| Option | Description |
|--------|-------------|
| `--file` | Path to the input file (FBX, DAE, etc.) |
| `--config` | JSON configuration string |
| `--config_file` | Path to a JSON configuration file |
| `--config_dump_reference` | Dumps reference config to specified file |
| `--endian` | Output endianness: "little", "big", or "native" (default) |
| `--log_level` | Sets logging verbosity: "standard", "verbose", etc. |
| `--version` | Displays version information |

Sources: [test/animation/offline/tools/CMakeLists.txt:32-99](), [build-utils/cmake/compiler_settings.cmake]()

## Configuration File Format

The fbx2ozz tool is driven by a JSON configuration file that defines which elements to import and how to process them. The configuration file has a hierarchical structure that mirrors the animation pipeline:

```mermaid
classDiagram
    class RootConfig {
        skeleton
        animations[]
    }
    
    class SkeletonConfig {
        filename
        import
    }
    
    class AnimationConfig {
        clip
        filename
        raw
        additive
        additive_reference
        sampling_rate
        iframe_interval
        optimize
        optimization_settings
        tracks
    }
    
    class TracksConfig {
        properties[]
        motion
    }
    
    class PropertyTrackConfig {
        filename
        joint_name
        property_name
        type
        raw
        optimize
        optimization_tolerance
    }
    
    class MotionConfig {
        enable
        filename
        joint_name
        position
        rotation
    }
    
    class MotionComponentConfig {
        components
        reference
        bake
        loop
        raw
        optimize
        optimization_tolerance
    }
    
    RootConfig --> SkeletonConfig
    RootConfig --> AnimationConfig
    AnimationConfig --> TracksConfig
    TracksConfig --> PropertyTrackConfig
    TracksConfig --> MotionConfig
    MotionConfig --> MotionComponentConfig : position
    MotionConfig --> MotionComponentConfig : rotation
```

Sources: [src/animation/offline/tools/reference.json](), [src/animation/offline/tools/import2ozz_config.cc]()

### Configuration Example

Here is a simplified configuration example:

```json
{
  "skeleton": {
    "filename": "character_skeleton.ozz",
    "import": {
      "enable": true
    }
  },
  "animations": [
    {
      "clip": "Walk",
      "filename": "character_walk.ozz",
      "optimize": true,
      "tracks": {
        "motion": {
          "enable": true,
          "filename": "character_walk_motion.ozz",
          "position": {
            "components": "xz"
          },
          "rotation": {
            "components": "y"
          }
        }
      }
    }
  ]
}
```

Sources: [src/animation/offline/tools/reference.json]()

## Processing Pipeline

The fbx2ozz tool implements a multi-stage processing pipeline:

```mermaid
flowchart TD
    input["Input File"]
    config["Configuration"]
    
    subgraph "Import Stage"
        importSkel["Import Skeleton"]
        importAnim["Import Animation"]
    end
    
    subgraph "Processing Stage"
        optimize["Optimize Animation"]
        additive["Make Additive"]
        iframe["Generate iFrames"]
    end
    
    subgraph "Track Processing"
        extractProps["Extract Properties"]
        extractMotion["Extract Root Motion"]
    end
    
    subgraph "Output Stage"
        outputSkel["Output Skeleton"]
        outputAnim["Output Animation"]
        outputTracks["Output Tracks"]
    end
    
    input --> importSkel
    input --> importAnim
    config --> importSkel
    config --> importAnim
    
    importSkel --> outputSkel
    importAnim --> optimize
    optimize --> additive
    additive --> iframe
    iframe --> outputAnim
    
    importAnim --> extractProps
    importAnim --> extractMotion
    extractProps --> outputTracks
    extractMotion --> outputTracks
    extractMotion --> outputAnim
    
    outputSkel --> skel[".ozz Skeleton"]
    outputAnim --> anim[".ozz Animation"]
    outputTracks --> tracks[".ozz Tracks"]
```

Sources: [src/animation/offline/tools/import2ozz_anim.cc](), [src/animation/offline/tools/import2ozz_track.cc]()

### Skeleton Import

The skeleton import process extracts the joint hierarchy from the input file and converts it to an ozz skeleton format:

1. Parse the input file to extract joint data
2. Build the skeleton hierarchy
3. Assign proper joint relationships (parent-child)
4. Export to binary ozz format

### Animation Import

Animation import converts animation clips from the input file to ozz animation format:

1. Extract animation data for a specified clip
2. Sample animation at specified rate
3. Generate animation data for all skeleton joints
4. Process through optimization (if enabled)
5. Export to binary ozz format

### Track Import

Tracks are used for animating properties other than joint transformations:

1. Identify node properties to extract (from configuration)
2. Extract property animation data as tracks
3. Optimize tracks (if enabled)
4. Export to binary ozz format

Sources: [src/animation/offline/tools/import2ozz_track.cc:225-334]()

### Root Motion Extraction

Root motion extraction is a special process that:

1. Extracts movement of a specified joint (typically the root)
2. Creates separate tracks for position and rotation components
3. Optionally bakes (removes) the extracted motion from the animation
4. Enables proper character movement in games

```mermaid
flowchart TB
    subgraph "Input"
        inAnim["Animation with\nRoot Motion"]
    end
    
    subgraph "Motion Extraction"
        extract["Extract Motion"]
        position["Process Position\nComponents (xz)"]
        rotation["Process Rotation\nComponents (y)"]
        bake["Bake Out Motion\nfrom Animation"]
    end
    
    subgraph "Output"
        outAnim["Animation without\nRoot Motion"]
        posTrack["Position Track"]
        rotTrack["Rotation Track"]
    end
    
    inAnim --> extract
    extract --> position
    extract --> rotation
    extract --> bake
    
    position --> posTrack
    rotation --> rotTrack
    bake --> outAnim
```

Sources: [include/ozz/animation/offline/motion_extractor.h](), [src/animation/offline/motion_extractor.cc]()

## Optimization Features

The fbx2ozz toolchain includes several optimization techniques:

### Animation Optimization

Animation optimization reduces the number of keyframes while maintaining visual quality:

- Removes redundant keyframes that can be interpolated
- Uses tolerance settings to control optimization aggressiveness
- Supports per-joint optimization settings
- Provides distance parameter to consider effect on skinning

### Track Optimization

Similar to animation optimization but for property tracks:

- Reduces track keyframes based on tolerance
- Preserves first and last keyframes for proper boundary conditions

### iFrame Generation

Animation iframes are keyframe snapshots that allow fast seeking:

- Generated at specified intervals for efficient sampling
- Improves runtime performance for long animations
- Compresses sampling cache states

Sources: [src/animation/offline/tools/import2ozz_anim.cc:168-225](), [CHANGES.md:32-36]()

## Animation Processing Options

### Additive Animation Creation

Additive animations store the delta transformation from a reference pose:

```mermaid
flowchart LR
    base["Base Animation"]
    subtract["Subtract Reference"]
    additive["Additive Animation"]
    
    reference["Reference Pose\n(First Frame or Skeleton)"]
    
    base --> subtract
    reference --> subtract
    subtract --> additive
```

- Useful for layering animations (e.g., upper body actions over locomotion)
- Can use skeleton rest pose or animation first frame as reference
- Processed before optimization to ensure proper hierarchy information

Sources: [src/animation/offline/tools/import2ozz_anim.cc:232-260](), [CHANGES.md:240-246]()

### Root Motion Extraction

Root motion extraction separates character movement from animation:

- Extracts position, rotation, or both
- Supports component selection (e.g., only xz for position, only y for rotation)
- Can make extracted motion loopable for cyclic animations
- Bakes extracted motion out of the original animation

Sources: [include/ozz/animation/offline/motion_extractor.h:44-92](), [src/animation/offline/motion_extractor.cc]()

## Example Workflows

### Basic Skeleton and Animation Import

```json
{
  "skeleton": {
    "filename": "character.ozz",
    "import": { "enable": true }
  },
  "animations": [
    {
      "clip": "Idle",
      "filename": "character_idle.ozz"
    },
    {
      "clip": "Walk",
      "filename": "character_walk.ozz"
    }
  ]
}
```

### Optimized Animation with Root Motion

```json
{
  "skeleton": {
    "filename": "character.ozz",
    "import": { "enable": false }
  },
  "animations": [
    {
      "clip": "Run",
      "filename": "character_run_no_motion.ozz",
      "optimize": true,
      "optimization_settings": {
        "tolerance": 0.001,
        "distance": 0.1
      },
      "tracks": {
        "motion": {
          "enable": true,
          "filename": "character_run_motion.ozz",
          "position": {
            "components": "xz",
            "bake": true
          },
          "rotation": {
            "components": "y",
            "bake": true
          }
        }
      }
    }
  ]
}
```

Sources: [src/animation/offline/fbx/CMakeLists.txt:40-63]()

## Common Use Cases

### Character Animation Pipeline

1. Export character from DCC tool (Maya, Blender, etc.) to FBX
2. Import skeleton with fbx2ozz
3. Import animations with fbx2ozz
4. Extract root motion for locomotion animations
5. Create additive animations for upper body actions
6. Use optimized assets in game or application

### Track-based Properties

1. Animate custom properties in DCC tool
2. Extract properties as tracks with fbx2ozz
3. Use tracks to drive parameters in runtime application

Sources: [CHANGES.md:181-187]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Skeleton import fails | Check joint types in configuration |
| Animation import skips animations | Verify clip names match what's in the file |
| Optimization too aggressive | Adjust tolerance and distance parameters |
| Missing joint properties | Check property names and types |
| Root motion not as expected | Adjust component settings and joint index |

### File Naming with Wildcards

The `filename` field in configuration supports wildcards:

- Use `*` to insert the clip name: `"filename": "character_*.ozz"`
- For tracks: `"filename": "*_track.ozz"` (will be replaced with track name)
- Track names format: `joint_name-property_name`

Sources: [CHANGES.md:97-98](), [src/animation/offline/tools/import2ozz_track.cc:162-165]()

## Integration with Building Systems

The fbx2ozz tool can be integrated into build systems using CMake:

```mermaid
flowchart TD
    fbxFiles["Source FBX Files"]
    config["JSON Configuration"]
    fbx2ozz["fbx2ozz Tool"]
    outputs["Output .ozz Files"]
    buildProcess["Build Process"]
    
    fbxFiles --> buildProcess
    config --> buildProcess
    buildProcess --> fbx2ozz
    fbx2ozz --> outputs
    outputs --> application["Runtime Application"]
```

The CMake integration helps automate the conversion process as part of the build pipeline, ensuring that animation assets are always up-to-date.

Sources: [src/animation/offline/fbx/CMakeLists.txt:80-147]()

## Format Support

The fbx2ozz tool supports multiple input file formats through the FBX SDK:

| Format | Extension | Notes |
|--------|-----------|-------|
| Autodesk FBX | .fbx | Primary format |
| Collada | .dae | Full support |
| 3D Studio | .3ds | Support via FBX SDK |
| Alias OBJ | .obj | Support via FBX SDK |
| AutoCAD DXF | .dxf | Support via FBX SDK |
| glTF | .gltf | Support via separate option |

Sources: [CHANGES.md:272-276]()

## Technical Implementation

The fbx2ozz tool is implemented as a command-line executable that uses several key components:

```mermaid
classDiagram
    class OzzImporter {
        +Import(clip_name, skeleton, sampling_rate, animation)
        +Import(clip_name, joint_name, property_name, type, track)
        +GetAnimationNames()
        +GetNodeProperties()
        +BuildFilename(pattern, name)
    }
    
    class MotionExtractor {
        +Settings position_settings
        +Settings rotation_settings
        +int root_joint
        +operator()(input, skeleton, motion_position, motion_rotation, output)
    }
    
    class AnimationOptimizer {
        +Setting setting
        +JointsSetting joints_setting_override
        +operator()(animation, skeleton, output)
    }
    
    class AdditiveAnimationBuilder {
        +operator()(animation, output)
        +operator()(animation, reference_pose, output)
    }
    
    class TrackOptimizer {
        +float tolerance
        +operator()(track, output)
    }
    
    OzzImporter --> AnimationOptimizer : uses
    OzzImporter --> MotionExtractor : uses
    OzzImporter --> AdditiveAnimationBuilder : uses
    OzzImporter --> TrackOptimizer : uses
```

The code structure shows a modular design with specialized components for each type of processing task, allowing the tool to be extended and maintained more easily.

Sources: [src/animation/offline/tools/import2ozz_anim.cc](), [src/animation/offline/tools/import2ozz_track.cc]()

## Summary

The fbx2ozz toolchain is a versatile and powerful tool for preparing animation data for use with the ozz-animation runtime library. By supporting multiple file formats, providing extensive configuration options, and implementing various optimization and processing techniques, it enables efficient workflows for animation development and deployment.

---

# Page: Animation Optimization

# Animation Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/offline/fbx/fbx.h
- include/ozz/base/encode/group_varint.h
- include/ozz/options/options.h
- src/animation/offline/animation_builder.cc
- src/animation/offline/animation_optimizer.cc
- src/animation/offline/decimate.h
- src/animation/offline/track_builder.cc
- src/animation/offline/track_optimizer.cc
- src/animation/runtime/track_sampling_job.cc
- src/base/CMakeLists.txt
- src/base/encode/group_varint.cc
- src/options/CMakeLists.txt
- test/animation/offline/animation_builder_tests.cc
- test/animation/offline/skeleton_builder_tests.cc
- test/animation/offline/track_optimizer_tests.cc
- test/animation/runtime/track_sampling_job_tests.cc
- test/base/encode/CMakeLists.txt
- test/base/encode/group_varint_tests.cc

</details>



Animation optimization is a crucial part of the ozz-animation pipeline that reduces animation data size while preserving visual quality. This system focuses on removing redundant keyframes from animations and tracks, making animations more memory-efficient and faster to process at runtime.

For details about runtime animation sampling, see [Runtime Animation System](#3) and [Sampling and Playback](#3.2). For motion extraction, see [Motion Extraction](#2.3).

## Overview

The ozz-animation library provides two main optimization components:

1. `AnimationOptimizer` - For entire animations with multiple joints
2. `TrackOptimizer` - For individual property tracks (float, Float2, Float3, Float4, quaternion)

Both use the same underlying algorithm to eliminate redundant keyframes, but `AnimationOptimizer` also accounts for skeletal hierarchy to preserve visual quality where it matters most.

```mermaid
flowchart TD
    subgraph "Input Data"
        rawAnim["RawAnimation"]
        skeleton["Skeleton"]
        rawTrack["RawTrack"]
    end

    subgraph "Optimization Process"
        animOpt["AnimationOptimizer"]
        trackOpt["TrackOptimizer"]
        decimate["Decimate Algorithm"]
        
        animOpt -->|uses| decimate
        trackOpt -->|uses| decimate
    end

    subgraph "Output Data"
        optAnim["Optimized RawAnimation"]
        optTrack["Optimized RawTrack"]
    end

    rawAnim --> animOpt
    skeleton --> animOpt
    rawTrack --> trackOpt
    
    animOpt --> optAnim
    trackOpt --> optTrack
```

Sources: [src/animation/offline/animation_optimizer.cc:250-309](), [src/animation/offline/track_optimizer.cc:107-127]()

## Optimization Algorithm

The library uses the Ramer-Douglas-Peucker algorithm (also known as the split-and-merge algorithm) for keyframe reduction. This algorithm works as follows:

1. Start with just the first and last keyframes
2. Find the keyframe with the maximum deviation from the linear interpolation
3. If the deviation exceeds a tolerance threshold, keep this keyframe and recursively process the two resulting segments
4. Continue until no keyframes exceed the tolerance threshold

```mermaid
flowchart TD
    Start([Start]) --> Init["Include first and last keyframe"]
    Init --> FindMaxDev["Find keyframe with max deviation\nfrom current line segment"]
    FindMaxDev --> CheckTol{Deviation > Tolerance?}
    CheckTol -- Yes --> AddKeyframe["Include this keyframe"]
    AddKeyframe --> Recurse["Recurse on both segments"]
    Recurse --> FindMaxDev
    CheckTol -- No --> End([End])
```

Sources: [src/animation/offline/decimate.h:44-120]()

## Animation Optimizer

The `AnimationOptimizer` class reduces keyframes while considering the skeletal hierarchy to preserve animation quality where it matters most.

### Key Features

- Takes into account joint hierarchy and influence
- Applies different optimization strategies for translations, rotations, and scales
- Preserves animation quality for important joints (e.g., those with many descendants)
- Configurable tolerance for controlling optimization aggressiveness

### Configuration

```cpp
struct AnimationOptimizer {
  // Default settings for any joint
  struct Setting {
    float tolerance;  // Max error tolerance for optimization
    float distance;   // Distance metric for optimization
  };
  
  Setting setting;  // Global setting for all joints
  
  // Optional per-joint override settings
  typedef std::map<int, Setting> JointsSetting;
  JointsSetting joints_setting_override;
};
```

### Hierarchical Optimization

The optimizer analyzes the entire skeletal hierarchy to determine each joint's importance:

1. **Scale Propagation**: Computes the accumulated scale effect of each joint on its descendants
2. **Length Calculation**: Determines the maximum hierarchical length of each joint's subtree
3. **Tolerance Inheritance**: Propagates tolerance settings down the hierarchy

```mermaid
flowchart TD
    subgraph "Hierarchy Analysis"
        direction LR
        start([Start]) --> forward["Forward Pass (Root to Leaf)\nCalculate Scale Propagation"]
        forward --> backward["Backward Pass (Leaf to Root)\nCalculate Length and Tolerance"]
        backward --> end([End])
    end
    
    subgraph "Per-Component Optimization"
        TransDecimate["Optimize Translations\nUsing PositionAdapter"]
        RotDecimate["Optimize Rotations\nUsing RotationAdapter"]
        ScaleDecimate["Optimize Scales\nUsing ScaleAdapter"]
    end
    
    end([End]) --> TransDecimate
    end --> RotDecimate
    end --> ScaleDecimate
```

Sources: [src/animation/offline/animation_optimizer.cc:50-162]()

### Component-Specific Adaptation

The optimizer uses different adapters for each transform component:

| Component | Adapter | Optimization Approach |
|-----------|---------|------------------------|
| Translation | `PositionAdapter` | Considers parent scale (parent scale affects child position) |
| Rotation | `RotationAdapter` | Considers joint length (rotations of longer chains have more impact) |
| Scale | `ScaleAdapter` | Considers joint length (scaling longer chains has more impact) |

Sources: [src/animation/offline/animation_optimizer.cc:164-247]()

### Usage Example

```cpp
// Create an optimizer
ozz::animation::offline::AnimationOptimizer optimizer;

// Set global tolerance
optimizer.setting.tolerance = 0.001f;

// Override settings for a specific joint (joint index 3)
optimizer.joints_setting_override[3].tolerance = 0.0005f;  // More strict

// Optimize the animation
ozz::animation::offline::RawAnimation optimized_animation;
optimizer(input_animation, skeleton, &optimized_animation);
```

## Track Optimizer

The `TrackOptimizer` class is simpler than the `AnimationOptimizer` as it doesn't need to consider skeletal hierarchies. It reduces keyframes in individual property tracks.

### Supported Track Types

- `FloatTrack` - Single float value
- `Float2Track` - 2D vector
- `Float3Track` - 3D vector
- `Float4Track` - 4D vector
- `QuaternionTrack` - Rotation quaternion

### Special Handling for Quaternions

Quaternion tracks receive special treatment during optimization:

1. The tolerance value is converted to a different scale for quaternions
2. The optimizer uses the chord length (related to the angle between quaternions) rather than Euclidean distance

```cpp
bool TrackOptimizer::operator()(const RawQuaternionTrack& _input,
                              RawQuaternionTrack* _output) const {
  // Convert tolerance to chord length (1 - cos(angle/2))
  return Optimize(1.f - std::cos(.5f * tolerance), _input, _output);
}
```

Sources: [src/animation/offline/track_optimizer.cc:123-126]()

### Usage Example

```cpp
// Create a track optimizer
ozz::animation::offline::TrackOptimizer optimizer;

// Set tolerance - higher values = more aggressive optimization
optimizer.tolerance = 0.01f;

// Optimize a float track
ozz::animation::offline::RawFloatTrack optimized_track;
optimizer(input_track, &optimized_track);
```

## Animation Building and Further Optimization

Beyond the direct optimization provided by `AnimationOptimizer` and `TrackOptimizer`, the `AnimationBuilder` performs additional optimizations when converting to runtime formats:

### Runtime Optimizations

1. **Quantization**: Values are quantized to reduce memory usage
   - Translations and scales are converted to half-precision (16-bit floats)
   - Rotations are compressed using a specialized quaternion format
   
2. **Sorting**: Keyframes are sorted to improve cache coherency during runtime sampling

3. **IFrame Generation**: Snapshots are created at regular intervals to speed up seeking

```mermaid
flowchart TD
    subgraph "AnimationBuilder"
        direction TB
        BuilderInput["RawAnimation Input"] --> BuilderFilter["Filter and Sort Keyframes"]
        BuilderFilter --> BuildIFrames["Build IFrame Cache"]
        BuildIFrames --> Compression["Compression\n- Quantize Translations/Scales\n- Compress Quaternions"]
        Compression --> Runtime["Runtime Animation Format"]
    end
```

Sources: [src/animation/offline/animation_builder.cc:432-574]()

## Memory Compression

Animations are heavily compressed when converted to runtime format:

| Data Type | Compression Method |
|-----------|-------------------|
| Translations | Half-precision float (16-bit) |
| Rotations | 3 smallest components quantized to 16-bit integers |
| Scales | Half-precision float (16-bit) |
| Indices | Variable-length encoding |

The compression of quaternions is particularly sophisticated:

1. The largest component is determined
2. Only the 3 smallest components are stored (the largest can be derived)
3. Each component is quantized to a 16-bit integer
4. Components are remapped to maximize precision

Sources: [src/animation/offline/animation_builder.cc:241-281]()

## Practical Considerations

When optimizing animations, consider these guidelines:

1. **Tolerance Settings**:
   - Lower tolerance preserves more detail but results in larger animations
   - Higher tolerance produces smaller animations but may introduce visual artifacts
   - Start with default values and adjust based on visual results

2. **Joint Importance**:
   - Consider overriding settings for important joints (e.g., facial bones in character animations)
   - Root joints and joints with many children often need higher precision

3. **Step Functions**:
   - Step keyframes (instantaneous transitions) are never optimized
   - This preserves intentional discontinuities in animations

4. **Testing**:
   - Always visually verify optimized animations
   - Compare file sizes before and after optimization

Sources: [src/animation/offline/animation_optimizer.cc:252-309](), [src/animation/offline/track_optimizer.cc:45-76]()

---

# Page: Motion Extraction

# Motion Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/offline/motion_extractor.h
- src/animation/offline/motion_extractor.cc
- src/animation/offline/tools/import2ozz_anim.cc
- src/animation/offline/tools/import2ozz_config.cc
- src/animation/offline/tools/import2ozz_track.cc
- src/animation/offline/tools/reference.json
- test/animation/offline/motion_extractor_tests.cc

</details>



## Purpose and Overview

Motion extraction is a pipeline tool in ozz-animation that extracts root motion from animation data. Root motion defines how a character moves through world space during an animation. The extractor separates this global movement (position and rotation) from the animation into dedicated tracks, and can optionally remove (bake) that motion from the original animation.

This separation allows applications to:
- Control character positioning through gameplay mechanics while preserving animation fidelity
- Generate navigation paths from animations
- Create motion tracks that can be blended separately from animation poses

For information about using extracted motion at runtime, see [Motion Playback](#3.5).

Sources: [include/ozz/animation/offline/motion_extractor.h:43-52]()

## Motion Extraction Workflow

```mermaid
flowchart TB
    subgraph "Input"
        RawAnimation["Raw Animation"]
        Skeleton["Skeleton"]
    end
    
    subgraph "Processing"
        MotionExtractor["MotionExtractor"]
        ConfigSettings["Extraction Settings"]
    end
    
    subgraph "Output"
        PositionTrack["Position Track"]
        RotationTrack["Rotation Track"]
        BakedAnimation["Baked Animation"]
    end
    
    RawAnimation --> MotionExtractor
    Skeleton --> MotionExtractor
    ConfigSettings --> MotionExtractor
    MotionExtractor --> PositionTrack
    MotionExtractor --> RotationTrack
    MotionExtractor --> BakedAnimation
```

Sources: [include/ozz/animation/offline/motion_extractor.h:43-60](), [src/animation/offline/motion_extractor.cc:82-251]()

## Core Concepts

### Root Motion

Root motion refers to the movement of a character's root joint (typically at the base of the skeleton hierarchy) during an animation. This motion has two components:

1. **Position**: The translation of the root in 3D space
2. **Rotation**: The orientation changes of the root

When extracted, these components are stored in separate tracks (`RawFloat3Track` for position, `RawQuaternionTrack` for rotation) that can be used at runtime to position a character in the game world.

### Reference Frames

Motion extraction can be performed relative to different reference frames:

```mermaid
flowchart LR
    subgraph "Reference Frames"
        Absolute["Absolute (Identity)"]
        Skeleton["Skeleton Rest Pose"]
        Animation["Animation First Frame"]
    end
    
    subgraph "Component Selection"
        Position["Position Components (XYZ)"]
        Rotation["Rotation Components (Yaw/Pitch/Roll)"]
    end
    
    Absolute --> Motion["Motion Extraction"]
    Skeleton --> Motion
    Animation --> Motion
    Position --> Motion
    Rotation --> Motion
    
    Motion --> Tracks["Motion Tracks"]
```

Sources: [include/ozz/animation/offline/motion_extractor.h:66-70](), [src/animation/offline/motion_extractor.cc:44-79]()

## MotionExtractor Class

The `MotionExtractor` class is the core component responsible for extracting motion data.

### Key Properties

```mermaid
classDiagram
    class MotionExtractor {
        +int root_joint
        +Settings position_settings
        +Settings rotation_settings
        +bool operator()(RawAnimation, Skeleton, RawFloat3Track*, RawQuaternionTrack*, RawAnimation*)
    }
    
    class Settings {
        +bool x, y, z
        +Reference reference
        +bool bake
        +bool loop
    }
    
    class Reference {
        <<enumeration>>
        kAbsolute
        kSkeleton
        kAnimation
    }
    
    MotionExtractor --> Settings : position_settings
    MotionExtractor --> Settings : rotation_settings
    Settings --> Reference : reference
```

Sources: [include/ozz/animation/offline/motion_extractor.h:54-93]()

### Settings Configuration

The `MotionExtractor` supports fine-grained control over extraction through two `Settings` objects:

1. **position_settings**: Controls position extraction
2. **rotation_settings**: Controls rotation extraction

Each settings object configures:

| Setting | Description |
|---------|------------|
| `x`, `y`, `z` | Boolean flags that control which components are extracted |
| `reference` | The reference frame used for extraction (Absolute, Skeleton, or Animation) |
| `bake` | If true, extracted motion is removed from the output animation |
| `loop` | If true, distributes begin-end difference to make the animation loopable |

The default configuration extracts:
- Position on X and Z axes (horizontal plane) relative to skeleton rest pose
- Rotation around Y axis (yaw) relative to skeleton rest pose
- Both are baked out of the output animation

Sources: [include/ozz/animation/offline/motion_extractor.h:72-92](), [src/animation/offline/motion_extractor.cc:139-160]()

## Extraction Process

The extraction process involves several key steps:

1. **Setup and validation**: Verify input data validity
2. **Compute reference poses**: Based on selected reference frames
3. **Extract motion components**: Copy and mask selected components
4. **Apply baking**: Remove extracted motion from output animation
5. **Apply looping adjustment**: If enabled, distribute differences for looping

```mermaid
flowchart TD
    Start["Start Extraction"] --> Validate["Validate Inputs"]
    Validate --> BuildRef["Build Reference Transform"]
    BuildRef --> Extract["Extract Components"]
    Extract --> Bake{"Apply Baking?"}
    Bake -->|Yes| BakeAnim["Bake Motion Out of Animation"]
    Bake -->|No| Loop{"Apply Looping?"}
    BakeAnim --> Loop
    Loop -->|Yes| LoopifyTracks["Distribute Begin-End Differences"]
    Loop -->|No| Validate2["Validate Output"]
    LoopifyTracks --> Validate2
    Validate2 --> End["Return Tracks and Animation"]
```

Sources: [src/animation/offline/motion_extractor.cc:82-251]()

### Component Selection

The extractor allows for selective component extraction:

- **Position**: Any combination of X, Y, and Z axes
- **Rotation**: Treated as Yaw (Y), Pitch (X), and Roll (Z) Euler components

This flexibility enables common scenarios like:
- Extracting only horizontal movement (X and Z position components)
- Extracting only turning movement (Y/Yaw rotation component)

Sources: [src/animation/offline/motion_extractor.cc:139-160]()

## Integration with Animation Pipeline

### Configuration in fbx2ozz

The motion extraction process is integrated into the fbx2ozz toolchain and can be configured through JSON configuration files:

```json
"motion": {
  "enable": true,
  "filename": "*_motion_track.ozz",
  "joint_name": "",
  "position": {
    "components": "xz",
    "reference": "skeleton",
    "bake": true,
    "loop": false,
    "raw": false,
    "optimize": true,
    "optimization_tolerance": 0.001
  },
  "rotation": {
    "components": "y",
    "reference": "skeleton",
    "bake": true,
    "loop": false,
    "raw": false,
    "optimize": true,
    "optimization_tolerance": 0.001
  }
}
```

Sources: [src/animation/offline/tools/reference.json:66-94](), [src/animation/offline/tools/import2ozz_config.cc:354-376]()

### Motion Processing Steps

When processing animations through the toolchain, motion extraction happens after the base animation is imported but before it's exported:

```mermaid
flowchart LR
    Import["Animation Import"] --> Animation["Raw Animation"]
    Animation --> Extract["Motion Extraction"]
    Extract --> Baked["Baked Animation"]
    Extract --> MotionPosition["Position Track"]
    Extract --> MotionRotation["Rotation Track"]
    MotionPosition --> Optimize1["Track Optimization"]
    MotionRotation --> Optimize2["Track Optimization"]
    Baked --> Export1["Export Animation"]
    Optimize1 --> Export2["Export Position Track"]
    Optimize2 --> Export3["Export Rotation Track"]
```

Sources: [src/animation/offline/tools/import2ozz_anim.cc:365-421](), [src/animation/offline/tools/import2ozz_track.cc:360-467]()

## Usage Best Practices

### When to Extract Motion

Root motion extraction is most useful for:

1. **Character-driven animations** where the character needs to move through the world
2. **Animations with complex movement patterns** that would be difficult to recreate programmatically
3. **Locomotion cycles** that need to be adapted to gameplay requirements

### Component Selection Guidelines

- For standard character movement:
  - Extract X and Z position (horizontal plane)
  - Extract Y rotation (turning/yaw)
- For special animations with vertical movement:
  - Consider adding Y position extraction
- For unique effects or flying characters:
  - May need all position and rotation components

### Reference Frame Selection

- **Skeleton Rest Pose**: Most common, provides consistency across animations
- **Animation First Frame**: Useful for animations that should start from a specific pose
- **Absolute**: Used when motion should be measured in world coordinates

Sources: [include/ozz/animation/offline/motion_extractor.h:66-70](), [src/animation/offline/tools/import2ozz_config.cc:317-353]()

## Implementation Details

### Motion Extraction Algorithm

The key parts of the extraction algorithm include:

1. **Reference frame calculation**: Computes the initial reference transform
   ```cpp
   auto ref = BuildReference(position_settings.reference, rotation_settings.reference,
                     GetJointLocalRestPose(_skeleton, root_joint), input_track);
   ```

2. **Position extraction**: Extracts and masks position components
   ```cpp
   const math::Float3 position_mask{1.f * position_settings.x,
                                  1.f * position_settings.y,
                                  1.f * position_settings.z};
   ```

3. **Rotation extraction**: Extracts and masks rotation components
   ```cpp
   const math::Float3 rotation_mask{1.f * rotation_settings.y,   // Yaw
                                  1.f * rotation_settings.x,   // Pitch
                                  1.f * rotation_settings.z};  // Roll
   ```

4. **Baking**: Removes extracted motion from animation
   ```cpp
   // For positions:
   joint_p = joint_p - motion_p;
   
   // For rotations:
   joint_q = Conjugate(motion_q) * joint_q;
   ```

5. **Translation adjustment**: Adjusts translations to account for rotation changes
   ```cpp
   joint_p = TransformVector(Conjugate(motion_q), joint_p);
   ```

Sources: [src/animation/offline/motion_extractor.cc:126-241]()

## Summary

Motion extraction is a powerful tool that bridges animation and gameplay by separating an animation's global movement from its local articulation. By extracting root motion into separate tracks, developers gain precise control over character positioning while preserving the nuanced movement created by animators.

When combined with the runtime motion playback systems ([Motion Playback](#3.5)), this creates a flexible system for handling character movement in games and interactive applications.

---

# Page: Runtime Animation System

# Runtime Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/animation.h
- include/ozz/animation/runtime/sampling_job.h
- include/ozz/animation/runtime/skeleton.h
- include/ozz/base/span.h
- samples/additive/sample_additive.cc
- samples/attach/sample_attach.cc
- samples/baked/sample_baked.cc
- samples/blend/sample_blend.cc
- samples/millipede/sample_millipede.cc
- samples/multithread/sample_multithread.cc
- samples/optimize/sample_optimize.cc
- samples/partial_blend/sample_partial_blend.cc
- samples/playback/sample_playback.cc
- samples/user_channel/sample_user_channel.cc
- src/animation/runtime/animation.cc
- src/animation/runtime/sampling_job.cc
- src/animation/runtime/skeleton.cc
- test/base/span_tests.cc

</details>



The Runtime Animation System in ozz-animation provides a set of components for efficiently playing, sampling, and blending skeletal animations at runtime. This system focuses on performance and flexibility while maintaining a simple API. For animation data importing and processing, see [Animation Pipeline](#2).

## Core Components and Architecture

The Runtime Animation System is built around several key components that work together to sample and play back character animations.

```mermaid
classDiagram
    class Animation {
        +float duration()
        +int num_tracks()
        +span<const float> timepoints()
        +KeyframesCtrl translations_ctrl()
        +KeyframesCtrl rotations_ctrl()
        +KeyframesCtrl scales_ctrl()
    }
    
    class Skeleton {
        +int num_joints()
        +span<const Transform> joint_rest_poses()
        +span<const int16_t> joint_parents()
        +span<const char*> joint_names()
    }
    
    class SamplingJob {
        +float ratio
        +Animation* animation
        +Context* context
        +span<SoaTransform> output
        +bool Run()
    }
    
    class LocalToModelJob {
        +Skeleton* skeleton
        +span<const SoaTransform> input
        +span<Float4x4> output
        +bool Run()
    }
    
    class BlendingJob {
        +span<const Layer> layers
        +span<SoaTransform> output
        +bool Run()
    }
    
    Animation --o SamplingJob : "Provides animation data"
    Skeleton --o SamplingJob : "Uses joint information"
    Skeleton --o LocalToModelJob : "Provides hierarchy"
    SamplingJob --> LocalToModelJob : "Provides local transforms"
    SamplingJob --> BlendingJob : "Can feed multiple animations"
```

Sources:
- [include/ozz/animation/runtime/animation.h:54-215]()
- [include/ozz/animation/runtime/skeleton.h:61-144]()
- [include/ozz/animation/runtime/sampling_job.h:56-186]()
- [src/animation/runtime/sampling_job.cc:59-603]()

### Animation

The `Animation` class stores animation data in an optimized, runtime-friendly format. Animations are generally created by the Animation Builder (from the Animation Pipeline) and loaded at runtime.

Key features:
- Stores keyframes for translation, rotation, and scale tracks
- Uses compression to reduce memory footprint
- Optimized for efficient sampling at runtime
- Contains a sequence of time points and corresponding transformation values

```mermaid
graph TD
    A["Animation"] --> B["duration + num_tracks"]
    A --> C["timepoints[]"]
    A --> D["translations"]
    A --> E["rotations"]
    A --> F["scales"]
    
    D --> D1["KeyframesCtrl\n(metadata)"]
    D --> D2["float3 values[]"]
    
    E --> E1["KeyframesCtrl\n(metadata)"]
    E --> E2["quaternion values[]"]
    
    F --> F1["KeyframesCtrl\n(metadata)"]
    F --> F2["float3 values[]"]
```

Sources:
- [include/ozz/animation/runtime/animation.h:54-215]()
- [src/animation/runtime/animation.cc:47-345]()

### Skeleton

The `Skeleton` class represents the joint hierarchy and rest pose of a character. It is designed for efficient traversal and transformation.

Key features:
- Stores joint hierarchy as parent indices
- Contains joint rest poses in SoA (Structure of Arrays) format
- Provides joint names
- Optimized for use with SIMD operations

```mermaid
graph TD
    A["Skeleton"] --> B["joint_rest_poses[]"]
    A --> C["joint_parents[]"]
    A --> D["joint_names[]"]
    
    B --> B1["SoaTransform\n(SIMD optimized)"]
    C --> C1["Parent index\nper joint"]
    D --> D1["C-string name\nper joint"]
```

Sources:
- [include/ozz/animation/runtime/skeleton.h:61-144]()
- [src/animation/runtime/skeleton.cc:42-164]()

## Animation Sampling System

The animation sampling system is responsible for evaluating animations at specific points in time and generating the corresponding skeletal poses.

```mermaid
flowchart LR
    A["Animation"] --> B["SamplingJob"]
    C["SamplingJob::Context"] --> B
    B --> D["LocalToModelJob"]
    E["Skeleton"] --> D
    B -- "Local Space\nTransforms" --> F["BlendingJob"]
    F -- "Blended Local\nTransforms" --> D
    D -- "Model Space\nMatrices" --> G["Rendering"]
```

Sources:
- [src/animation/runtime/sampling_job.cc:59-603]()
- [samples/playback/sample_playback.cc:54-156]()
- [samples/blend/sample_blend.cc:54-321]()

### SamplingJob

The `SamplingJob` class is responsible for sampling an animation at a specific time ratio (between 0 and 1). It produces local space transforms for each joint.

Key features:
- Takes an animation and a time ratio as input
- Outputs local space transforms in SoA format
- Uses a context for caching and optimization
- Handles interpolation between keyframes

```mermaid
sequenceDiagram
    participant App as Application
    participant SJ as SamplingJob
    participant Anim as Animation
    participant Ctx as Context
    
    App->>SJ: Set animation
    App->>SJ: Set time ratio
    App->>SJ: Set context
    App->>SJ: Run()
    SJ->>Ctx: Step(animation, ratio)
    SJ->>Anim: Get keyframe data
    SJ->>Ctx: Update cache
    SJ->>SJ: Decompress keyframes
    SJ->>SJ: Interpolate transforms
    SJ-->>App: Return local transforms
```

Sources:
- [include/ozz/animation/runtime/sampling_job.h:56-186]()
- [src/animation/runtime/sampling_job.cc:59-603]()
- [samples/playback/sample_playback.cc:54-156]()

### SamplingJob Context

The `SamplingJob::Context` class is a critical optimization component that caches intermediate sampling data between frames, allowing for significant performance improvements during animation playback.

Key features:
- Caches decompressed keyframes between updates
- Tracks which frames need to be updated
- Optimizes forward playback using frame coherency
- Helps avoid redundant decompression and interpolation

```mermaid
graph TD
    A["SamplingJob::Context"] --> B["Cached Animation State"]
    A --> C["Decompressed Keyframes"]
    A --> D["Outdated Flags"]
    
    B --> B1["Current Animation"]
    B --> B2["Current Time Ratio"]
    
    C --> C1["Translations Cache"]
    C --> C2["Rotations Cache"]
    C --> C3["Scales Cache"]
    
    D --> D1["Flags for SoA entries\nthat need updating"]
```

Sources:
- [include/ozz/animation/runtime/sampling_job.h:101-185]()
- [src/animation/runtime/sampling_job.cc:518-602]()

## Animation Blending

The animation blending system allows for combining multiple animations with various weights and techniques.

```mermaid
flowchart TD
    subgraph "Animation Blending System"
        A1["Animation 1"] --> |"SamplingJob"| B1["Local Transforms 1"]
        A2["Animation 2"] --> |"SamplingJob"| B2["Local Transforms 2"]
        A3["Animation 3"] --> |"SamplingJob"| B3["Local Transforms 3"]
        
        B1 --> |"Layer 1\nWeight: w1"| C["BlendingJob"]
        B2 --> |"Layer 2\nWeight: w2"| C
        B3 --> |"Layer 3\nWeight: w3"| C
        
        C --> D["Blended Local Transforms"]
        
        E["Rest Pose"] --> C
    end
    
    D --> F["LocalToModelJob"]
    F --> G["Model Matrices"]
```

Sources:
- [samples/blend/sample_blend.cc:64-321]()
- [samples/additive/sample_additive.cc:67-341]()
- [samples/partial_blend/sample_partial_blend.cc:64-390]()

### Basic Blending

The `BlendingJob` class provides the ability to blend multiple animations together using weighted averaging.

Key features:
- Supports multiple animation layers
- Each layer has a weight controlling its contribution
- Provides threshold parameter for optimization
- Blending occurs in local space before model space conversion

Example usage pattern:
```
1. Sample multiple animations using SamplingJob
2. Set up BlendingJob with layers and weights
3. Run BlendingJob to produce blended local transforms
4. Convert to model space using LocalToModelJob
```

Sources:
- [samples/blend/sample_blend.cc:64-321]()

### Partial Blending

Partial blending allows different animations to affect different parts of the skeleton.

Key features:
- Uses per-joint weights to control blending
- Allows creating masks for specific body parts
- Enables animations to be localized to specific areas
- Commonly used for upper/lower body separation

```mermaid
graph TD
    A["Character"] --> B["Upper Body"]
    A --> C["Lower Body"]
    
    D["Upper Body Animation"] --> |"Joint Weights = 1.0"| B
    D --> |"Joint Weights = 0.0"| C
    
    E["Lower Body Animation"] --> |"Joint Weights = 0.0"| B
    E --> |"Joint Weights = 1.0"| C
    
    B --> F["Final Pose"]
    C --> F
```

Sources:
- [samples/partial_blend/sample_partial_blend.cc:64-390]()

### Additive Blending

Additive blending uses one animation as a base and adds other animations on top of it.

Key features:
- Base animation provides the foundation
- Additive animations contribute relative changes
- Useful for layering effects like limb movements or facial expressions
- Can be combined with partial blending

```mermaid
graph LR
    A["Base Animation"] --> |"Base Layer"| D["BlendingJob"]
    B["Additive Animation 1"] --> |"Additive Layer 1"| D
    C["Additive Animation 2"] --> |"Additive Layer 2"| D
    E["Rest Pose"] --> D
    D --> F["Blended Result"]
```

Sources:
- [samples/additive/sample_additive.cc:67-341]()

## Animation Events and User Channels

In addition to skeletal animation, the Runtime Animation System supports animation events and user-defined tracks for custom data.

```mermaid
flowchart LR
    A["Animation"] --> B["SamplingJob"]
    C["Track"] --> D["TrackSamplingJob"]
    C --> E["TrackTriggeringJob"]
    
    D --> F["Sample value at time"]
    E --> G["Detect value changes"]
    
    G --> H["Event Callbacks"]
```

Key features:
- `Track` class for storing arbitrary animation data
- `TrackSamplingJob` for sampling track values at specific times
- `TrackTriggeringJob` for detecting value changes (events)
- Useful for character effects, sounds, or gameplay events

Sources:
- [samples/user_channel/sample_user_channel.cc:67-371]()

## Performance Optimization

The Runtime Animation System is designed for high performance with several optimization strategies.

### SIMD Optimization

The system uses Structure of Arrays (SoA) format extensively to enable efficient SIMD operations.

Key features:
- `SoaTransform` stores transformations in SIMD-friendly format
- Optimized math operations for quaternions, vectors, and matrices
- Efficient interpolation of multiple joints in parallel

```mermaid
graph TD
    A["AoS (Array of Structures)"] --> B["tx1, ty1, tz1, tx2, ty2, tz2, ..."]
    C["SoA (Structure of Arrays)"] --> D["tx1, tx2, tx3, tx4\nty1, ty2, ty3, ty4\ntz1, tz2, tz3, tz4"]
    
    B --> E["Scalar Processing"]
    D --> F["SIMD Processing"]
```

Sources:
- [src/animation/runtime/sampling_job.cc:59-603]()

### Multithreading

The library supports parallel processing of animations for large numbers of characters.

Key approaches:
- Task-based parallelism for processing multiple characters
- Independent SamplingJobs can run in parallel
- Configurable grain size for balancing task overhead and parallelism

Sources:
- [samples/multithread/sample_multithread.cc:87-370]()

### Memory Optimization

Several techniques are used to minimize memory usage:

- Keyframe compression
- Sparse keyframe storage
- Animation optimization to remove redundant keyframes
- Shared buffers for temporary data

Sources:
- [samples/optimize/sample_optimize.cc:61-552]()
- [src/animation/runtime/animation.cc:47-345]()

## Example Usage

A typical animation system flow involves these steps:

1. Load skeleton and animation data
2. Create SamplingJob with appropriate context
3. Sample animation at the desired time
4. Convert local transforms to model space
5. Use the resulting matrices for rendering

```mermaid
sequenceDiagram
    participant App as Application
    participant SJ as SamplingJob
    participant LTM as LocalToModelJob
    participant Render as Renderer
    
    App->>App: Update animation time
    App->>SJ: Set animation and time ratio
    App->>SJ: Run()
    SJ-->>App: Return local transforms
    App->>LTM: Set skeleton and local transforms
    App->>LTM: Run()
    LTM-->>App: Return model matrices
    App->>Render: Draw character with matrices
```

Sources:
- [samples/playback/sample_playback.cc:54-156]()
- [samples/baked/sample_baked.cc:53-178]()

## Integration and Extension

The Runtime Animation System is designed to be integrated with other systems and extended for specific use cases:

- **Root Motion**: Extract root motion for character movement
- **IK (Inverse Kinematics)**: Modify animation output with IK constraints
- **Attachment**: Attach objects to animated joints
- **Custom Tracks**: Add game-specific data to animations

Sources:
- [samples/user_channel/sample_user_channel.cc:67-371]()
- [samples/attach/sample_attach.cc:54-207]()

## Performance Considerations

When using the Runtime Animation System, consider these performance guidelines:

1. **Reuse Contexts**: Create and reuse SamplingJob contexts rather than creating new ones
2. **Optimize Blending**: Use threshold parameters to skip unnecessary blending
3. **Balance Detail**: Use simplified skeletons for distant characters
4. **Carefully Size Caches**: Set appropriate sizes for all contexts
5. **Batch Processing**: Process similar operations together

Sources:
- [src/animation/runtime/sampling_job.cc:59-603]()
- [samples/multithread/sample_multithread.cc:87-370]()
- [samples/optimize/sample_optimize.cc:61-552]()

---

# Page: Skeletons and Animations

# Skeletons and Animations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/animation.h
- include/ozz/animation/runtime/sampling_job.h
- include/ozz/animation/runtime/skeleton.h
- include/ozz/base/span.h
- samples/CMakeLists.txt
- samples/framework/utils.cc
- samples/framework/utils.h
- samples/motion_blend/CMakeLists.txt
- samples/motion_extraction/sample_motion_extraction.cc
- samples/motion_playback/README.md
- samples/motion_playback/sample_motion_playback.cc
- src/animation/runtime/animation.cc
- src/animation/runtime/sampling_job.cc
- src/animation/runtime/skeleton.cc
- test/base/span_tests.cc

</details>



This page documents the core data structures that represent skeletons and animations in the ozz-animation library. These structures form the foundation of the runtime animation system. For information about how to sample and play back animations, see [Sampling and Playback](#3.2). For information about blending multiple animations, see [Animation Blending](#3.3).

## Skeleton Structure

The `Skeleton` class is a runtime data structure that provides const-only access to joint hierarchy, joint names, and rest poses. Skeletons are typically created by the `SkeletonBuilder` in the offline pipeline and loaded at runtime.

```mermaid
classDiagram
    class Skeleton {
        -void* allocation_
        -span<math::SoaTransform> joint_rest_poses_
        -span<int16_t> joint_parents_
        -span<char*> joint_names_
        +int num_joints() const
        +int num_soa_joints() const
        +span<const math::SoaTransform> joint_rest_poses() const
        +span<const int16_t> joint_parents() const
        +span<const char* const> joint_names() const
    }
    
    note for Skeleton "Maximum 1024 joints\nRest poses stored in SoA format\nJoint hierarchy in depth-first order"
```

Sources: [include/ozz/animation/runtime/skeleton.h:61-144]()

### Key Components

1. **Joint Rest Poses:** Stores the default pose of each joint in local space (relative to its parent). These are stored in SoA (Structure of Arrays) format for SIMD optimization.

2. **Joint Hierarchy:** Stored as an array of parent joint indices in depth-first order. The parent of the root joint is indicated by a special constant `kNoParent` (-1).

3. **Joint Names:** String identifiers for each joint, useful for debugging and for finding specific joints.

### Memory Layout

The `Skeleton` class uses a single memory allocation for all its data to minimize memory fragmentation and improve cache coherency:

```mermaid
graph TD
    subgraph "Skeleton Memory Layout"
        SA["Single Allocation Block"]
        SA --> |"Serves larger alignment first"| RestPoses["joint_rest_poses_\n(SoA Transforms)"]
        SA --> Names["joint_names_\n(Pointer Array)"]
        SA --> Parents["joint_parents_\n(Int16 Array)"]
        SA --> NamesData["Actual Joint Name Strings"]
    end
```

Sources: [src/animation/runtime/skeleton.cc:55-98]()

### Constants and Limitations

- **Maximum Joints:** Limited to 1024 joints to control the number of bits required for joint indices.
- **SoA Format:** Data is structured in groups of 4 (SoA) for SIMD optimization.

## Animation Structure

The `Animation` class represents a runtime skeletal animation clip, storing the keyframes for all joints in an optimized format.

```mermaid
classDiagram
    class Animation {
        -float duration_
        -int num_tracks_
        -void* allocation_
        -char* name_
        -span<float> timepoints_
        -KeyframesCtrl translations_ctrl_
        -KeyframesCtrl rotations_ctrl_
        -KeyframesCtrl scales_ctrl_
        -span<internal::Float3Key> translations_values_
        -span<internal::QuaternionKey> rotations_values_
        -span<internal::Float3Key> scales_values_
        +float duration() const
        +int num_tracks() const
        +int num_soa_tracks() const
        +const char* name() const
        +span<const float> timepoints() const
        +KeyframesCtrlConst translations_ctrl() const
        +KeyframesCtrlConst rotations_ctrl() const
        +KeyframesCtrlConst scales_ctrl() const
    }
    
    class KeyframesCtrl {
        +span<byte> ratios
        +span<uint16_t> previouses
        +span<byte> iframe_entries
        +span<uint32_t> iframe_desc
        +float iframe_interval
    }
    
    Animation --> KeyframesCtrl
```

Sources: [include/ozz/animation/runtime/animation.h:64-215]()

### Key Components

1. **Duration:** The length of the animation in seconds.

2. **Tracks:** Each track corresponds to a joint in the skeleton. The number of tracks should match the number of joints in the target skeleton.

3. **Timepoints:** Array of float time values that keyframes reference.

4. **Keyframes:** For each transformation type (translation, rotation, scale), the Animation stores:
   - Controller data for efficient lookup (`KeyframesCtrl`)
   - Actual keyframe values (compressed formats)

5. **Optimization Features:**
   - Keyframes are sorted by time, then by track for cache coherency
   - Keyframes store offsets to previous keyframes of the same track
   - Support for iframe caching to optimize playback

### Memory Layout

Similar to the Skeleton, the Animation uses a single memory allocation to improve performance:

```mermaid
graph TD
    subgraph "Animation Memory Layout"
        AA["Single Allocation Block"]
        AA --> |"Float (32-bit)"| AT["timepoints_"]
        AA --> |"uint32_t"| IDesc["iframe_desc arrays"]
        AA --> |"uint16_t"| Prev["previouses arrays"]
        AA --> |"Float3Key/QuaternionKey"| Values["keyframe values"]
        AA --> |"byte"| Ratios["ratio indices"]
        AA --> |"byte"| IFrames["iframe_entries"]
        AA --> |"char"| Name["animation name"]
    end
```

Sources: [src/animation/runtime/animation.cc:67-154]()

## Animation Sampling

To apply an animation to a skeleton, the animation must be sampled at a specific time ratio. This is done using the `SamplingJob` class.

```mermaid
graph LR
    A["Animation"] --> |"input"| SJ["SamplingJob"]
    C["Context"] --> |"cache"| SJ
    S["Time Ratio (0-1)"] --> |"input"| SJ
    SJ --> |"output"| LP["Local-Space Poses\n(SoaTransform array)"]
```

Sources: [include/ozz/animation/runtime/sampling_job.h:56-91]()

### The Sampling Process

1. **Time Ratio Calculation:** Convert from playback time to a ratio in [0,1]
2. **Cache Update:** Update keyframe cache based on current time
3. **Key Decompression:** Decompress keyframes needed for interpolation
4. **Interpolation:** Calculate final pose by interpolating between keyframes
5. **Output:** Store the result in an array of `SoaTransform` structures

```mermaid
sequenceDiagram
    participant SJ as SamplingJob
    participant C as Context
    participant A as Animation
    participant Out as Output Transforms
    
    SJ->>C: Step(animation, ratio)
    SJ->>A: Get timepoints
    SJ->>C: Update translation cache
    SJ->>A: Get translation values
    SJ->>C: Decompress translation keys
    SJ->>C: Update rotation cache
    SJ->>A: Get rotation values
    SJ->>C: Decompress rotation keys
    SJ->>C: Update scale cache
    SJ->>A: Get scale values
    SJ->>C: Decompress scale keys
    SJ->>Out: Interpolate and write final transforms
```

Sources: [src/animation/runtime/sampling_job.cc:456-516]()

### Sampling Context

The `SamplingJob::Context` is crucial for performance optimization. It stores:

1. **Decompressed Keyframes:** Caches decompressed animation data
2. **Keyframe Indices:** Tracks which keyframes are valid for the current time
3. **Cache Status:** Marks which data needs updating when the time changes

By reusing this context between frames, the system avoids redundant decompression and computation. This is especially efficient when playing an animation forward, as most of the data can be reused from frame to frame.

Sources: [src/animation/runtime/sampling_job.cc:517-603]()

## Relationship Between Skeletons and Animations

A key constraint in the ozz-animation system is that an animation must match the skeleton it targets:

```mermaid
graph TD
    S["Skeleton"] --> |"num_joints()"| Count["Joint Count"]
    A["Animation"] --> |"num_tracks()"| TrackCount["Track Count"]
    Count --> |"must equal"| TrackCount
    
    S --> |"joint_parents()"| Hierarchy["Joint Hierarchy"]
    A --> |"tracks ordering"| AnimOrder["Joint Animation Order"]
    Hierarchy --> |"must match"| AnimOrder
```

The number of tracks in an animation must equal the number of joints in the skeleton, and the tracks must be organized in the same order as the skeleton's joints (typically depth-first order).

Sources: [samples/motion_playback/sample_motion_playback.cc:165-168]()

## Usage Example

Here's a simplified example of how these components work together in practice:

1. Load the skeleton and animation
2. Create a sampling context sized for the skeleton
3. Set up a sampling job to generate local poses
4. Convert local poses to model-space matrices
5. Use the resulting matrices for rendering or other purposes

This pattern is demonstrated in many of the samples, such as the motion playback sample:

Sources: [samples/motion_playback/sample_motion_playback.cc:97-114]()

## Memory Considerations

Both Skeleton and Animation structures are designed for runtime efficiency:

- Single memory allocation pattern minimizes fragmentation
- SoA (Structure of Arrays) layout optimizes for SIMD operations
- Compressed keyframe formats reduce memory usage
- Caching mechanisms improve CPU performance during playback

For very large skeletons or complex animations, be mindful of the memory requirements. The library enforces a maximum of 1024 joints per skeleton to keep memory usage predictable.

Sources: [include/ozz/animation/runtime/skeleton.h:65-76]()

---

# Page: Sampling and Playback

# Sampling and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/animation.h
- include/ozz/animation/runtime/sampling_job.h
- include/ozz/animation/runtime/skeleton.h
- include/ozz/base/span.h
- samples/additive/sample_additive.cc
- samples/attach/sample_attach.cc
- samples/baked/sample_baked.cc
- samples/blend/sample_blend.cc
- samples/millipede/sample_millipede.cc
- samples/multithread/sample_multithread.cc
- samples/optimize/sample_optimize.cc
- samples/partial_blend/sample_partial_blend.cc
- samples/playback/sample_playback.cc
- samples/user_channel/sample_user_channel.cc
- src/animation/runtime/animation.cc
- src/animation/runtime/sampling_job.cc
- src/animation/runtime/skeleton.cc
- test/base/span_tests.cc

</details>



This page documents the animation sampling and playback system in ozz-animation, which is responsible for extracting poses from animation data at specific points in time. The sampling system efficiently reads compressed keyframe data and interpolates between animation keys to generate smooth motion. For information about animation blending and combining multiple animations, see [Animation Blending](#3.3).

## Core Components

The animation sampling system consists of the following key components:

```mermaid
graph TD
    A["Animation"] --> |"provides keyframe data to"| S["SamplingJob"]
    S["SamplingJob"] --> |"populates"| O["Output Transforms"]
    C["SamplingJob::Context"] --> |"optimizes"| S
    S --> |"uses"| I["Interpolation Functions"]
    A --> |"contains"| K["Keyframes"]
    K --> |"stored as"| T["Translations"]
    K --> |"stored as"| R["Rotations"]
    K --> |"stored as"| SC["Scales"]
```

Sources:
- [include/ozz/animation/runtime/sampling_job.h]()
- [src/animation/runtime/sampling_job.cc]()
- [include/ozz/animation/runtime/animation.h]()

### Animation Data Structure

The `Animation` class stores animation keyframes which are organized in a compact way to optimize memory usage and access patterns:

```mermaid
classDiagram
    class Animation {
        +float duration()
        +int num_tracks()
        +span<const float> timepoints()
        +KeyframesCtrlConst translations_ctrl()
        +KeyframesCtrlConst rotations_ctrl()
        +KeyframesCtrlConst scales_ctrl()
        +span<const internal::Float3Key> translations_values()
        +span<const internal::QuaternionKey> rotations_values()
        +span<const internal::Float3Key> scales_values()
    }
    
    class KeyframesCtrl {
        +span<byte> ratios
        +span<uint16_t> previouses
        +span<byte> iframe_entries
        +span<uint32_t> iframe_desc
        +float iframe_interval
    }
    
    Animation *-- KeyframesCtrl
```

Sources:
- [include/ozz/animation/runtime/animation.h:64-215]()
- [src/animation/runtime/animation.cc:27-345]()

### SamplingJob

The `SamplingJob` is the core component that samples an animation at a specific time ratio and produces joint transforms:

```mermaid
classDiagram
    class SamplingJob {
        +float ratio
        +const Animation* animation
        +Context* context
        +span<ozz::math::SoaTransform> output
        +bool Validate()
        +bool Run()
    }
    
    class Context {
        -Animation* animation_
        -float ratio_
        -int max_soa_tracks_
        -void* allocation_
        -Cache translations_cache_
        -Cache rotations_cache_
        -Cache scales_cache_
        -span<internal::InterpSoaFloat3> translations_
        -span<internal::InterpSoaQuaternion> rotations_
        -span<internal::InterpSoaFloat3> scales_
        +void Resize(int _max_tracks)
        +void Invalidate()
        +int max_tracks()
    }
    
    SamplingJob *-- Context
```

Sources:
- [include/ozz/animation/runtime/sampling_job.h:56-185]()
- [src/animation/runtime/sampling_job.cc:45-603]()

## Animation Sampling Process

The sampling process involves several steps, from accessing animation data to interpolating between keyframes.

```mermaid
flowchart TD
    A["Set sampling parameters:
    - animation
    - time ratio
    - context
    - output buffer"] --> B["SamplingJob.Validate()"]
    B --> C["SamplingJob.Run()"]
    C --> D["Step Context"]
    D --> E["Update Cache"]
    E --> F["Decompress Keyframes"]
    F --> G["Interpolate Values"]
    G --> H["Output SoA Transforms"]
    
    subgraph "UpdateCache Process"
        E1["Find relevant keyframes"] --> E2["Update cache entries"]
        E2 --> E3["Mark outdated entries"]
    end
    
    subgraph "Decompress Process"
        F1["Process outdated entries"] --> F2["Decompress keyframe data"]
        F2 --> F3["Convert to SoA format"]
    end
    
    subgraph "Interpolation Process"
        G1["Calculate ratios"] --> G2["Lerp translations"]
        G2 --> G3["NLerp rotations"]
        G3 --> G4["Lerp scales"]
    end
```

Sources:
- [src/animation/runtime/sampling_job.cc:77-515]()
- [samples/playback/sample_playback.cc:54-85]()

### Time Ratio Calculation

Animations use a normalized time ratio (0.0 to 1.0) rather than absolute time. This allows for uniform handling of animations with different durations:

| Parameter | Description |
|-----------|-------------|
| `ratio` | Time ratio in range [0,1] where 0 is the start and 1 is the end of animation |
| `duration` | Total duration of the animation in seconds |
| `time` | Current time in seconds within the animation |

Time ratio is calculated as: `ratio = time / duration`

Sources:
- [include/ozz/animation/runtime/sampling_job.h:68-73]()
- [samples/playback/sample_playback.cc:56-57]()

### Keyframe Sampling and Caching

The sampling job uses a sophisticated caching mechanism to improve performance:

```mermaid
graph TD
    A["Animation Data"] --> B["Cached Keys"]
    B --> |"Is ratio changed?"| C{"Cache Valid?"}
    C -->|"Yes"| D["Use Cached Values"]
    C -->|"No"| E["Update Cache"]
    E --> F["Find Keyframe Range"]
    F --> G["Mark Outdated Entries"]
    G --> H["Decompress Outdated Entries"]
    H --> I["Store in SoA Format"]
```

Sources:
- [src/animation/runtime/sampling_job.cc:187-223]()
- [src/animation/runtime/sampling_job.cc:276-321]()

The cache is organized as a collection of keyframe indices, outdated flags, and decompressed values:

```mermaid
classDiagram
    class SamplingJob.Context.Cache {
        +span<uint32_t> entries
        +span<byte> outdated
        +uint32_t next
    }
    
    class InterpSoaFloat3 {
        +SimdFloat4 ratio[2]
        +SoaFloat3 value[2]
    }
    
    class InterpSoaQuaternion {
        +SimdFloat4 ratio[2]
        +SoaQuaternion value[2]
    }
    
    SamplingJob.Context *-- SamplingJob.Context.Cache
    SamplingJob.Context *-- InterpSoaFloat3
    SamplingJob.Context *-- InterpSoaQuaternion
```

Sources:
- [src/animation/runtime/sampling_job.cc:48-57]()
- [include/ozz/animation/runtime/sampling_job.h:140-150]()

### Interpolation Between Keyframes

Once the appropriate keyframes are determined, the sampling job interpolates between them:

```mermaid
graph LR
    A["Find Bounding Keyframes"] --> B["Calculate Interpolation Ratio"]
    B --> C["Interpolate Translations (Lerp)"]
    B --> D["Interpolate Rotations (NLerp)"]
    B --> E["Interpolate Scales (Lerp)"]
    C --> F["Combined SoA Transform"]
    D --> F
    E --> F
```

Sources:
- [src/animation/runtime/sampling_job.cc:427-453]()

## Practical Animation Playback

Implementing animation playback typically involves these steps:

1. Initialize the animation system
2. Create a sampling context sized to match the skeleton
3. Update animation time
4. Sample the animation
5. Convert from local to model space
6. Render or use the resulting pose

Here's a typical animation playback workflow:

```mermaid
sequenceDiagram
    participant App as Application
    participant Controller as PlaybackController
    participant SJ as SamplingJob
    participant LTM as LocalToModelJob
    participant Renderer as Renderer

    App->>Controller: Update(animation, dt)
    Controller-->>App: time_ratio()
    
    App->>SJ: Set animation
    App->>SJ: Set context
    App->>SJ: Set ratio
    App->>SJ: Set output buffer
    App->>SJ: Run()
    SJ-->>App: Local space transforms
    
    App->>LTM: Set skeleton
    App->>LTM: Set input (local transforms)
    App->>LTM: Set output buffer
    App->>LTM: Run()
    LTM-->>App: Model space matrices
    
    App->>Renderer: Draw pose using model matrices
```

Sources:
- [samples/playback/sample_playback.cc:54-85]()
- [samples/attach/sample_attach.cc:57-79]()
- [samples/baked/sample_baked.cc:56-78]()

### Creating a SamplingJob

To create a sampling job, you need to:

1. Set the animation to sample
2. Provide a context sized appropriately for the animation
3. Set the time ratio (0-1)
4. Provide an output buffer for the transforms

```
ozz::animation::SamplingJob sampling_job;
sampling_job.animation = &animation;
sampling_job.context = &context;
sampling_job.ratio = controller.time_ratio();
sampling_job.output = make_span(locals);
if (!sampling_job.Run()) {
    // Handle error
}
```

Sources:
- [samples/playback/sample_playback.cc:59-67]()
- [samples/attach/sample_attach.cc:61-69]()

### Context Management

The `SamplingJob::Context` is used to cache data between frames for optimal performance:

```
// Create a context sized for the animation
context.Resize(animation.num_tracks());

// Context is automatically invalidated when:
// - Animation pointer changes
// - Time ratio moves backward or jumps significantly

// Manually invalidate when needed
context.Invalidate();
```

Sources:
- [include/ozz/animation/runtime/sampling_job.h:124-134]()
- [src/animation/runtime/sampling_job.cc:518-603]()

### Optimizations

The sampling system includes several important optimizations:

1. **Keyframe Caching**: Caches decompressed keyframes to avoid redundant work
2. **Incremental Sampling**: Only updates what has changed since the last sample
3. **SoA (Structure of Arrays) Format**: Optimizes SIMD operations
4. **Compressed Keyframes**: Uses bit-level compression for animation data
5. **Frame Coherence**: Exploits the fact that consecutive frames sample similar areas of the animation

Sources:
- [src/animation/runtime/sampling_job.cc:187-274]()
- [src/animation/runtime/sampling_job.cc:550-581]()

## Using Sampling in Multithreaded Environments

The sampling system can be used in multithreaded applications to process multiple characters in parallel:

```mermaid
graph TD
    MT["Main Thread"] --> |"Distributes work"| T1["Thread 1"]
    MT --> |"Distributes work"| T2["Thread 2"]
    MT --> |"Distributes work"| T3["Thread 3"]
    
    subgraph "Thread 1"
        T1S["SamplingJob"]
        T1L["LocalToModelJob"]
    end
    
    subgraph "Thread 2"
        T2S["SamplingJob"]
        T2L["LocalToModelJob"]
    end
    
    subgraph "Thread 3"
        T3S["SamplingJob"]
        T3L["LocalToModelJob"]
    end
    
    T1 --> MT2["Main Thread"]
    T2 --> MT2
    T3 --> MT2
    MT2 --> |"Renders all characters"| R["Renderer"]
```

Each animation character needs:
- Its own set of buffers (local transforms, model matrices)
- Its own sampling context
- Thread-safe access to shared animation data (which is read-only during sampling)

Sources:
- [samples/multithread/sample_multithread.cc:104-129]()
- [samples/multithread/sample_multithread.cc:192-204]()

## Example: Basic Animation Playback

Here's a complete example of typical animation playback:

1. Load the skeleton and animation
2. Allocate buffers and create a context
3. Update the animation time
4. Sample the animation and convert to model space
5. Render the result

The key components in this process are:
- `Animation` - Stores animation data
- `Skeleton` - Defines the skeletal hierarchy
- `SamplingJob` - Samples the animation at a specific time
- `LocalToModelJob` - Converts from local joint space to model space
- `PlaybackController` - Helper to manage animation time

Sources:
- [samples/playback/sample_playback.cc:52-150]()
- [samples/baked/sample_baked.cc:53-172]()

## Performance Considerations

For optimal animation sampling performance:

1. **Reuse Contexts**: Create sampling contexts once and reuse them
2. **Size Appropriately**: Size contexts to match the actual number of joints
3. **Forward Sampling**: Sampling forward in time is more efficient than jumping or sampling backward
4. **Buffer Management**: Pre-allocate buffers to avoid runtime allocations
5. **SoA Alignment**: Ensure buffers are properly aligned for SIMD operations

Sources:
- [src/animation/runtime/sampling_job.cc:200-223]()
- [src/animation/runtime/sampling_job.cc:518-581]()

By efficiently managing these components, the ozz-animation system provides a high-performance solution for skeletal animation sampling and playback.

---

# Page: Animation Blending

# Animation Blending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/motion_blending_job.h
- samples/additive/sample_additive.cc
- samples/attach/sample_attach.cc
- samples/baked/sample_baked.cc
- samples/blend/sample_blend.cc
- samples/framework/motion_utils.cc
- samples/framework/motion_utils.h
- samples/millipede/sample_millipede.cc
- samples/motion_blend/README.md
- samples/motion_blend/sample_motion_blend.cc
- samples/multithread/sample_multithread.cc
- samples/optimize/sample_optimize.cc
- samples/partial_blend/sample_partial_blend.cc
- samples/playback/sample_playback.cc
- samples/user_channel/sample_user_channel.cc
- src/animation/runtime/motion_blending_job.cc
- test/animation/runtime/motion_blending_job_tests.cc

</details>



## Purpose and Scope

This page documents the animation blending system in ozz-animation which allows multiple animations to be combined into a single output pose. Animation blending is essential for creating smooth transitions between animations, combining partial animations affecting different parts of a character, or layering additional movements on top of a base animation.

For information about sampling individual animations, see [Sampling and Playback](#3.2).
For information about applying root motion to character movement, see [Motion Playback](#3.5).

## Animation Blending Concepts

Animation blending in ozz-animation works by combining multiple sampled animations based on weight values. Each animation acts as a "layer" in the blending process, and the final pose is computed by interpolating between these layers according to their respective weights.

```mermaid
flowchart LR
    subgraph "Animation Sampling"
        A1["Animation 1"] --> |"SamplingJob"| L1["Local Transforms 1"]
        A2["Animation 2"] --> |"SamplingJob"| L2["Local Transforms 2"]
        A3["Animation 3"] --> |"SamplingJob"| L3["Local Transforms 3"]
    end
    
    subgraph "Blending"
        L1 --> |"weight 1"| B["BlendingJob"]
        L2 --> |"weight 2"| B
        L3 --> |"weight 3"| B
        R["Skeleton Rest Pose"] --> B
        B --> BL["Blended Local Transforms"]
    end
    
    subgraph "Convert to Model Space"
        BL --> LTM["LocalToModelJob"]
        S["Skeleton"] --> LTM
        LTM --> M["Model Space Matrices"]
    end
    
    M --> Render["Rendering"]
```

Sources: [samples/blend/sample_blend.cc:66-134](), [samples/blend/sample_blend.cc:285-306]()

## Types of Animation Blending

Ozz-animation supports several blending techniques to meet different animation requirements:

### Regular Blending

Regular blending performs linear interpolation between animations based on their weights. This is commonly used for animation transitions.

```mermaid
classDiagram
    class BlendingJob {
        +span<Layer> layers
        +float threshold
        +span<const SoaTransform> rest_pose
        +span<SoaTransform> output
        +bool Run()
    }
    
    class Layer {
        +span<const SoaTransform> transform
        +float weight
        +span<const SimdFloat4> joint_weights
    }
    
    BlendingJob *-- Layer : contains
```

Sources: [samples/blend/sample_blend.cc:98-120]()

### Additive Blending

Additive blending applies additional animations on top of a base animation. This is useful for adding secondary movements like facial expressions or hand gestures without affecting the primary animation.

```mermaid
flowchart TD
    B["Base Animation"] --> |"weight"| BL["BlendingJob"]
    A1["Additive Animation 1"] --> |"weight"| BL
    A2["Additive Animation 2"] --> |"weight"| BL
    R["Rest Pose"] --> BL
    BL --> O["Output Pose"]
```

Sources: [samples/additive/sample_additive.cc:92-118]()

### Partial Blending

Partial blending uses per-joint weights to control which parts of the skeleton are affected by each animation. This allows different animations to drive different parts of the character.

```mermaid
flowchart TD
    subgraph "Lower Body Animation"
        LA["Animation"] --> |"SamplingJob"| LL["Local Transforms"]
        LW["Joint Weights"] --> BJ
    end
    
    subgraph "Upper Body Animation"
        UA["Animation"] --> |"SamplingJob"| UL["Local Transforms"]
        UW["Joint Weights"] --> BJ
    end
    
    LL --> |"Layer Weight"| BJ["BlendingJob"]
    UL --> |"Layer Weight"| BJ
    BJ --> O["Blended Output"]
```

Sources: [samples/partial_blend/sample_partial_blend.cc:89-114](), [samples/partial_blend/sample_partial_blend.cc:207-231]()

### Motion Blending

Motion blending extends animation blending to include root motion, which allows for character movement in world space.

```mermaid
flowchart TD
    subgraph "Animation Blending"
        A1["Animation 1"] --> |"Sample"| L1["Local Transforms 1"]
        A2["Animation 2"] --> |"Sample"| L2["Local Transforms 2"]
        L1 --> |"weight"| B["BlendingJob"]
        L2 --> |"weight"| B
        B --> BL["Blended Locals"]
    end
    
    subgraph "Motion Blending"
        M1["Motion Track 1"] --> |"Sample"| D1["Motion Delta 1"]
        M2["Motion Track 2"] --> |"Sample"| D2["Motion Delta 2"]
        D1 --> |"weight"| MB["MotionBlendingJob"]
        D2 --> |"weight"| MB
        MB --> BD["Blended Delta"]
        BD --> MA["Motion Accumulator"]
    end
    
    BL --> LTM["LocalToModelJob"]
    MA --> T["Character Transform"]
    LTM --> MS["Model Space Matrices"]
    T --> Render["Rendering"]
    MS --> Render
```

Sources: [samples/motion_blend/sample_motion_blend.cc:132-158](), [samples/motion_blend/README.md:25-33]()

## Blending Job API

The core of the animation blending system is the `BlendingJob` class, which handles the actual interpolation between animation samples.

### BlendingJob Structure

```mermaid
classDiagram
    class BlendingJob {
        +span<Layer> layers
        +span<Layer> additive_layers
        +float threshold
        +span<const SoaTransform> rest_pose
        +span<SoaTransform> output
        +bool Validate()
        +bool Run()
    }
    
    class Layer {
        +span<const SoaTransform> transform
        +float weight
        +span<const SimdFloat4> joint_weights
    }
    
    BlendingJob *-- Layer : contains
```

Sources: [samples/blend/sample_blend.cc:103-115](), [samples/additive/sample_additive.cc:92-114]()

Key components:
- **layers**: Regular animation layers to be blended
- **additive_layers**: Animations to be added on top of regular layers
- **threshold**: Minimum weight sum required for blending; if below, rest pose is used
- **rest_pose**: Default pose used when there are no animations or their weights sum is below threshold
- **output**: Buffer that will receive the blended pose

### Setting Up Blending Layers

To set up a blending job, you need to:

1. Sample each animation to get local space transforms
2. Create layer structures with the transforms and appropriate weights
3. Configure the blending job parameters
4. Run the job to get the blended result

```mermaid
flowchart TD
    subgraph "Per Animation"
        A["Animation"] --> |"Update time"| T["Time Ratio"]
        T --> SJ["SamplingJob"]
        SJ --> L["Local Transforms"]
    end
    
    subgraph "Blending Setup"
        L --> LA["Layer"]
        W["Weight"] --> LA
        LA --> BJ["BlendingJob"]
        RP["Rest Pose"] --> BJ
        BJ --> BO["Blended Output"]
    end
    
    BO --> LTM["LocalToModelJob"]
    LTM --> M["Model Matrices"]
```

Sources: [samples/blend/sample_blend.cc:73-120]()

## Weight Management

Weight management is crucial for effective animation blending. Ozz provides flexibility in how weights are calculated and normalized.

### Weight Normalization

Blending weights do not need to sum to 1.0 as the BlendingJob automatically normalizes them. This allows for more intuitive weight setting without manual normalization.

### Threshold Control

The `threshold` parameter controls the minimum weight sum required for valid blending. If the sum of weights is below this threshold, the rest pose is used instead.

```mermaid
flowchart LR
    W["Layer Weights"] --> |"Sum"| S["Weight Sum"]
    S --> C{"Sum >= Threshold?"}
    C --> |"Yes"| B["Blend Animations"]
    C --> |"No"| R["Use Rest Pose"]
    B --> O["Output Pose"]
    R --> O
```

Sources: [samples/blend/sample_blend.cc:112-113](), [samples/blend/sample_blend.cc:228-238]()

### Automatic Weight Calculation

In practical scenarios, it's common to automatically calculate weights based on higher-level parameters. The blending samples demonstrate this by:

1. Using a single "blend ratio" to control multiple animation weights
2. Computing weights for smooth transitions or multi-way blending
3. Synchronizing playback speeds based on weights to maintain natural motion

```mermaid
flowchart TD
    BR["Blend Ratio 0-1"] --> |"Calculate"| W["Animation Weights"]
    BR --> |"Synchronize"| PS["Playback Speeds"]
    W --> BJ["BlendingJob"]
    PS --> |"Update"| AT["Animation Times"]
    AT --> SJ["SamplingJob"]
    SJ --> L["Local Transforms"]
    L --> BJ
```

Sources: [samples/blend/sample_blend.cc:139-170](), [samples/motion_blend/sample_motion_blend.cc:215-244]()

## Per-Joint Blending

Ozz supports per-joint blending control through joint weights, allowing for partial animation blending (e.g., blending upper body animations independently from lower body ones).

```mermaid
flowchart TD
    subgraph "Lower Body Animation"
        LA["Animation"] --> LL["Lower Locals"]
    end
    
    subgraph "Upper Body Animation"
        UA["Animation"] --> UL["Upper Locals"]
    end
    
    subgraph "Joint Weights Setup"
        J["Joints"] --> JT{"Joint Type"}
        JT --> |"Upper Body"| UW["Upper=1, Lower=0"]
        JT --> |"Lower Body"| LW["Upper=0, Lower=1"]
    end
    
    LL --> |"Layer+Joint Weights"| BJ["BlendingJob"]
    UL --> |"Layer+Joint Weights"| BJ
    LW --> BJ
    UW --> BJ
    BJ --> O["Blended Output"]
```

Sources: [samples/partial_blend/sample_partial_blend.cc:89-114](), [samples/partial_blend/sample_partial_blend.cc:193-231]()

### Creating Per-Joint Weights

Per-joint weights are stored as SIMD values in SoA (Structure of Arrays) format. The library provides utilities to:

1. Initialize joint weights to default values
2. Set weights for specific joints or joint hierarchies
3. Iterate through the skeleton structure to set weight values

The `IterateJointsDF` utility function is commonly used to traverse the joint hierarchy in depth-first order when setting up joint weights.

Sources: [samples/partial_blend/sample_partial_blend.cc:193-231]()

## Root Motion Blending

When characters need to move through the world while blending animations, root motion must be blended consistently with the animations themselves.

### MotionBlendingJob

```mermaid
classDiagram
    class MotionBlendingJob {
        +span<Layer> layers
        +Transform* output
        +bool Validate()
        +bool Run()
    }
    
    class Layer {
        +const Transform* delta
        +float weight
    }
    
    MotionBlendingJob *-- Layer : contains
```

Sources: [include/ozz/animation/runtime/motion_blending_job.h:43-77](), [src/animation/runtime/motion_blending_job.cc:32-96]()

### Motion Sampling and Accumulation

```mermaid
flowchart TD
    subgraph "Per Animation"
        A["Animation"] --> |"SamplingJob"| L["Local Transforms"]
        MT["Motion Track"] --> |"Sampling"| MD["Motion Delta"]
        MD --> |"Update"| MA["Motion Accumulator"]
    end
    
    subgraph "Blending"
        L --> |"weight"| BJ["BlendingJob"]
        BJ --> BO["Blended Locals"]
        
        MD --> |"weight"| MBJ["MotionBlendingJob"]
        MBJ --> BMD["Blended Motion Delta"]
        BMD --> |"Update"| CMA["Character Accumulator"]
    end
    
    BO --> LTM["LocalToModelJob"]
    CMA --> CT["Character Transform"]
    LTM --> MM["Model Matrices"]
    CT --> Rendering["Rendering"]
    MM --> Rendering
```

Sources: [samples/motion_blend/sample_motion_blend.cc:132-158](), [samples/framework/motion_utils.cc:106-136]()

## Example: Simple Blend Between Three Animations

The following example demonstrates blending between three animations based on a single blend ratio parameter:

```mermaid
flowchart TD
    subgraph "Setup Animations"
        A1["Animation 1"] --> S1["Sampler 1"]
        A2["Animation 2"] --> S2["Sampler 2"]
        A3["Animation 3"] --> S3["Sampler 3"]
    end
    
    BR["Blend Ratio (0-1)"] --> WC["Weight Calculation"]
    WC --> W1["Weight 1"]
    WC --> W2["Weight 2"]
    WC --> W3["Weight 3"]
    
    S1 --> |"Sample"| L1["Locals 1"]
    S2 --> |"Sample"| L2["Locals 2"]
    S3 --> |"Sample"| L3["Locals 3"]
    
    L1 --> |"Weight 1"| BJ["BlendingJob"]
    L2 --> |"Weight 2"| BJ
    L3 --> |"Weight 3"| BJ
    
    BJ --> BL["Blended Locals"]
    BL --> LTM["LocalToModelJob"]
    LTM --> MM["Model Matrices"]
    MM --> Render["Rendering"]
```

Sources: [samples/blend/sample_blend.cc:66-136](), [samples/blend/sample_blend.cc:139-170]()

## Performance Considerations

Animation blending is optimized for SIMD operations through the use of SoA (Structure of Arrays) data layout. This allows for efficient parallel processing of joint transformations.

Key performance strategies:
1. Pre-allocate all buffers for transforms to avoid runtime allocations
2. Use an appropriate number of blending layers - more layers mean more computation
3. Consider using a multithreaded approach for complex blending scenarios with many characters

Sources: [samples/multithread/sample_multithread.cc:102-129]()

## Common Use Cases

| Blending Type | When to Use | Example |
|---------------|-------------|---------|
| Regular Blending | Transitioning between animations | Walk to run transition |
| Additive Blending | Adding minor motion on top of a base animation | Hand waving while walking |
| Partial Blending | Different animations for different body parts | Aiming upper body while walking |
| Motion Blending | Character movement with animation blending | Smooth speed transitions with correct foot placement |

Sources: [samples/blend/sample_blend.cc:72-136](), [samples/additive/sample_additive.cc:69-132](), [samples/partial_blend/sample_partial_blend.cc:66-128](), [samples/motion_blend/sample_motion_blend.cc:85-202]()

---

# Page: User Tracks and Events

# User Tracks and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/additive/sample_additive.cc
- samples/attach/sample_attach.cc
- samples/baked/sample_baked.cc
- samples/blend/sample_blend.cc
- samples/millipede/sample_millipede.cc
- samples/multithread/sample_multithread.cc
- samples/optimize/sample_optimize.cc
- samples/partial_blend/sample_partial_blend.cc
- samples/playback/sample_playback.cc
- samples/user_channel/sample_user_channel.cc

</details>



## Purpose and Overview

User tracks and events in ozz-animation provide a mechanism to store and access custom animation data that's time-synchronized with skeletal animations. Unlike joint animations that control character poses, tracks can store arbitrary data such as float values that can trigger events or control parameters at specific points in time.

This system allows you to:
- Trigger events at specific animation frames (e.g., footstep sounds)
- Control the attachment/detachment of objects to animated characters
- Toggle animation-driven effects or parameters
- Implement custom logic that needs to be synchronized with animation playback

For information about general animation sampling and playback, see [Sampling and Playback](#3.2). For information about root motion, which uses a similar mechanism, see [Motion Playback](#3.5).

## Track Types and Structure

ozz-animation provides support for different types of tracks. The most commonly used is `FloatTrack`, which stores floating point values across an animation timeline.

```mermaid
classDiagram
    class FloatTrack {
        +float duration()
        +span<const float> values()
        +span<const float> times()
        +void Allocate(uint16_t_num_keys)
        +uint16_t num_keys()
    }
    
    class TrackSamplingJob {
        +float ratio
        +FloatTrack* track
        +float* result
        +bool Run()
    }
    
    class TrackTriggeringJob {
        +float from
        +float to
        +float threshold
        +FloatTrack* track
        +Iterator* iterator
        +Iterator end()
        +bool Run()
    }
    
    class Edge {
        +float ratio
        +bool rising
    }
    
    TrackSamplingJob --> FloatTrack : samples
    TrackTriggeringJob --> FloatTrack : detects_edges
    TrackTriggeringJob --> Edge : produces
```

Sources: [samples/user_channel/sample_user_channel.cc:35-38]()

### Key Characteristics

Tracks in ozz-animation have some important characteristics:

- **Unit length duration**: Tracks have a normalized unit length duration. They're sampled using a ratio rather than time, which is computed based on the animation they're synchronized with.
- **Key-frame based**: Like animations, tracks store key-framed data (time/value pairs).
- **Runtime-optimized**: Tracks are built for efficient runtime access through the job system.

## Accessing Track Data

There are two primary methods to access track data: sampling and triggering.

### Sampling Method

The sampling method retrieves the value of a track at a specific point in time (expressed as a ratio of the total animation duration). This is straightforward and appropriate when you only need the current value.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Job as "TrackSamplingJob"
    participant Track as "FloatTrack"
    
    App->>Job: Set ratio (current time)
    App->>Job: Set track pointer
    App->>Job: Set result pointer
    App->>Job: Call Run()
    Job->>Track: Access track data
    Job->>Job: Interpolate value at ratio
    Job->>App: Write to result
    App->>App: Use sampled value
```

Example:

```cpp
ozz::animation::FloatTrackSamplingJob job;
job.ratio = controller_.time_ratio();
job.track = &track_;
float attached;
job.result = &attached;
if (!job.Run()) {
  return false;
}

// Use the sampled value
bool previously_attached = attached_;
attached_ = attached != 0.f;
```

Sources: [samples/user_channel/sample_user_channel.cc:115-129]()

### Triggering Method

The triggering method detects "edges" (transitions across a threshold) that occur between two time points. This is useful for event-based systems where you need to know exactly when a value changed, not just its current state.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Job as "TrackTriggeringJob"
    participant Track as "FloatTrack"
    participant Iterator as "Edge Iterator"
    
    App->>Job: Set from/to time range
    App->>Job: Set track pointer
    App->>Job: Set threshold
    App->>Job: Set iterator
    App->>Job: Call Run()
    Job->>Track: Analyze track data
    Job->>Iterator: Setup edges
    App->>App: Iterator loop starts
    loop For each edge
        App->>Iterator: Get next edge
        Iterator->>App: Return edge info (ratio, rising)
        App->>App: Process edge event
    end
```

Example:

```cpp
ozz::animation::TrackTriggeringJob job;
job.from = controller_.previous_time_ratio();
job.to = controller_.time_ratio();
job.track = &track_;
job.threshold = 0.f;  // Considered attached when value > 0
ozz::animation::TrackTriggeringJob::Iterator iterator;
job.iterator = &iterator;
if (!job.Run()) {
  return false;
}

// Process all edges
for (const ozz::animation::TrackTriggeringJob::Iterator end = job.end();
     iterator != end; ++iterator) {
  const ozz::animation::TrackTriggeringJob::Edge& edge = *iterator;
  
  // Handle edge events (rising or falling)
  attached_ = edge.rising;
  
  // Optionally resample animation at exact edge time
  Update_Joints(edge.ratio);
  
  if (edge.rising) {
    // Rising edge - attach the object
    // ...
  } else {
    // Falling edge - detach the object
    // ...
  }
}
```

Sources: [samples/user_channel/sample_user_channel.cc:144-198]()

## Use Case: Object Attachment

A common use case for tracks is to control the attachment and detachment of objects to animated characters. The sample demonstrates attaching a box to a character's hand based on a float track.

```mermaid
flowchart TD
    subgraph "Animation System"
        A["Animation"] --> |"controls"| B["Character Pose"]
        C["Float Track"] --> |"controls"| D["Attachment State"]
    end
    
    subgraph "Update Loop"
        E["Sample Animation"] --> F["Sample Track"] 
        F --> G{"Track Value > 0?"}
        G -->|"Yes"| H["Attach Object"]
        G -->|"No"| I["Keep Object Detached"]
        H --> J["Transform Object With Joint"]
        I --> K["Keep Object Independent"]
    end
```

Sources: [samples/user_channel/sample_user_channel.cc:67-137](), [samples/user_channel/sample_user_channel.cc:229-246]()

### Sampling vs. Triggering

There's an important distinction between the sampling and triggering methods:

| Sampling Method | Triggering Method |
|-----------------|-------------------|
| Gets current value only | Detects all transitions between previous and current time |
| Simpler to implement | More complex but more powerful |
| May miss events between frames | Never misses events regardless of frame rate |
| Good for continuous control | Best for discrete events |
| Less computational overhead | More computational work |

The triggering method is particularly powerful because:

1. It handles any number of transitions between frames
2. It provides the exact time ratio for each transition
3. It distinguishes between rising edges (0→1) and falling edges (1→0)
4. It works correctly even with non-linear time changes (e.g., jumping to a different point in animation)

Sources: [samples/user_channel/sample_user_channel.cc:86-204]()

## Integration with Animation System

User tracks are integrated with the ozz-animation system but operate independently from skeletal animations. Tracks and animations can be loaded separately but are usually synchronized during playback.

```mermaid
graph TD
    subgraph "Runtime Components"
        A["Animation"]
        B["Skeleton"]
        C["Track"]
        
        D["SamplingJob"] --> A
        D --> E["Locals"]
        F["LocalToModelJob"] --> B
        F --> E
        F --> G["Models"]
        
        H["TrackSamplingJob"] --> C
        H --> I["Track Value"]
        
        J["TrackTriggeringJob"] --> C
        J --> K["Edge Events"]
    end
    
    subgraph "Application Logic"
        L["Update"] --> D
        L --> F
        L --> H
        L --> J
        
        M["Apply Track Effects"] --> I
        M --> K
        M --> G
    end
```

Sources: [samples/user_channel/sample_user_channel.cc:81-204]()

## Loading and Creating Tracks

Tracks are typically loaded from files created during the animation authoring process:

```cpp
if (!ozz::sample::LoadTrack(OPTIONS_track, &track_)) {
  return false;
}
```

Sources: [samples/user_channel/sample_user_channel.cc:277-280]()

Tracks are loaded from archives similar to animations and skeletons. The `sample::LoadTrack` helper function handles loading from ozz archive files.

## Best Practices

When working with User Tracks and Events, consider these best practices:

1. **Choose the right access method**:
   - Use sampling for continuous control where missing events is acceptable
   - Use triggering for discrete events that must never be missed

2. **Track time management**:
   - Always use the same time base for animation and tracks
   - For triggering jobs, use the exact previous time ratio to avoid missing events
   ```cpp
   job.from = controller_.previous_time_ratio();  // Use stored previous time
   job.to = controller_.time_ratio();
   ```

3. **Event handling**:
   - For precise actions, resample animation at the exact event time ratio
   ```cpp
   // Knowing exact edge ratio, joint position can be re-sampled
   if (!Update_Joints(edge.ratio)) {
     return false;
   }
   ```

4. **Optimization**:
   - Track sampling is lightweight, but triggering jobs do more work
   - Process edge events efficiently, especially in performance-critical code

Sources: [samples/user_channel/sample_user_channel.cc:144-203](), [samples/user_channel/sample_user_channel.cc:283-317]()

## Example Application Flow

Below is the typical flow for using tracks in an application:

1. Initialize the system:
   - Load the skeleton, animation, and track
   - Set up necessary runtime buffers
   - Define how track values will be interpreted

2. In the update loop:
   - Update animation time
   - Access track data using sampling or triggering method
   - Apply track-driven effects
   - Update the animation and character

3. Respond to track events:
   - For sampling: Check if the current value crosses a threshold
   - For triggering: Process all edge events between previous and current time

Sources: [samples/user_channel/sample_user_channel.cc:67-137](), [samples/user_channel/sample_user_channel.cc:248-317]()

## Conclusion

User tracks and events provide a flexible mechanism for synchronizing custom data and events with animations in ozz-animation. Whether you need to trigger discrete events or continuously control parameters, the track system offers efficient methods to access time-based data.

The choice between sampling and triggering methods depends on your specific requirements. Sampling is simpler but may miss events, while triggering provides complete event detection at the cost of slightly higher complexity.

---

# Page: Motion Playback

# Motion Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/motion_blending_job.h
- samples/CMakeLists.txt
- samples/framework/motion_utils.cc
- samples/framework/motion_utils.h
- samples/framework/utils.cc
- samples/framework/utils.h
- samples/motion_blend/CMakeLists.txt
- samples/motion_blend/README.md
- samples/motion_blend/sample_motion_blend.cc
- samples/motion_extraction/sample_motion_extraction.cc
- samples/motion_playback/README.md
- samples/motion_playback/sample_motion_playback.cc
- src/animation/runtime/motion_blending_job.cc
- test/animation/runtime/motion_blending_job_tests.cc

</details>



## Purpose and Scope

This document describes the root motion playback system in ozz-animation. Root motion refers to the movement (translation and rotation) of a character's root node extracted from animation data and applied to the character's position in the world. This system enables characters to traverse the environment with movements that precisely match their animations.

For information about extracting root motion from animations, see [Motion Extraction](#2.3). This page focuses on the runtime playback and application of that extracted motion data.

## Core Concepts

```mermaid
flowchart TD
    subgraph "Motion Playback Workflow"
        A["Animation Playback"] --> B["Motion Track Sampling"]
        B --> C["Motion Accumulation"]
        C --> D["Character Transform Update"]
        D --> E["Next Frame"]
        E --> A
    end
```

Sources: [samples/motion_playback/sample_motion_playback.cc:62-116](), [samples/framework/motion_utils.h:42-119]()

The motion playback system operates on the principle of **delta accumulation**. Each frame, it:

1. Samples the current position and rotation from motion tracks
2. Computes the delta (change) between previous and current frame
3. Accumulates these deltas into the character's transform
4. Handles special cases like animation loops and path deformation

This approach ensures continuous motion as animations loop or blend together.

### Key Components

```mermaid
classDiagram
    class MotionTrack {
        +Float3Track position
        +QuaternionTrack rotation
    }
    
    class MotionDeltaAccumulator {
        +Transform current
        +Transform delta
        +Quaternion rotation_accum
        +Update(Transform delta)
        +Update(Transform delta, Quaternion rotation)
        +Teleport(Transform origin)
    }
    
    class MotionAccumulator {
        +Transform last
        +Update(Transform new)
        +Update(Transform new, Quaternion rotation)
        +ResetOrigin(Transform origin)
        +Teleport(Transform origin)
    }
    
    class MotionSampler {
        +Update(MotionTrack motion, float ratio, int loops)
        +Update(MotionTrack motion, float ratio, int loops, Quaternion rotation)
    }
    
    class MotionBlendingJob {
        +Layer[] layers
        +Transform* output
        +bool Run()
    }
    
    class Layer {
        +float weight
        +Transform* delta
    }
    
    MotionDeltaAccumulator <|-- MotionAccumulator
    MotionAccumulator <|-- MotionSampler
    MotionBlendingJob *-- Layer
```

Sources: [samples/framework/motion_utils.h:42-119](), [include/ozz/animation/runtime/motion_blending_job.h:47-77]()

## Motion Data Structure

Motion data is represented by the `MotionTrack` structure, which contains two animation tracks:

1. **Position Track** (`Float3Track`): Controls the character's translational movement
2. **Rotation Track** (`QuaternionTrack`): Controls the character's rotational movement

```mermaid
graph LR
    A["MotionTrack"] --> B["Float3Track (position)"]
    A --> C["QuaternionTrack (rotation)"]
    B --> D["KeyframeSamplingJob"]
    C --> E["KeyframeSamplingJob"]
    D --> F["Transform.translation"]
    E --> F["Transform.rotation"]
```

Sources: [samples/framework/motion_utils.h:42-46](), [samples/framework/motion_utils.cc:80-104]()

Motion tracks are typically created by extracting motion data from animations during the content pipeline process, then loaded at runtime.

## Motion Accumulation System

The core of the motion playback system is the accumulation of motion deltas over time. This is handled by a series of utility classes:

### MotionDeltaAccumulator

The base accumulator that tracks the character's transform and applies motion deltas:

```cpp
// Updates with a motion delta
void MotionDeltaAccumulator::Update(const Transform& _delta);

// Updates with a motion delta and applies a rotation to deform the path
void MotionDeltaAccumulator::Update(const Transform& _delta, 
                                   const Quaternion& _rotation);

// Teleports the character to a new position
void MotionDeltaAccumulator::Teleport(const Transform& _origin);
```

Sources: [samples/framework/motion_utils.h:56-79](), [samples/framework/motion_utils.cc:106-136]()

### MotionAccumulator

Extends `MotionDeltaAccumulator` to automatically compute deltas from consecutive transforms:

```cpp
// Computes delta (new - last) and updates current transform
void MotionAccumulator::Update(const Transform& _new);

// Resets the origin for future delta calculations
void MotionAccumulator::ResetOrigin(const Transform& _origin);
```

Sources: [samples/framework/motion_utils.h:84-106](), [samples/framework/motion_utils.cc:138-166]()

### MotionSampler

Extends `MotionAccumulator` with the ability to sample motion tracks and handle animation loops:

```cpp
// Updates the accumulator with a new motion sample
bool MotionSampler::Update(const MotionTrack& _motion, float _ratio, int _loops);

// Same as above but with path rotation
bool MotionSampler::Update(const MotionTrack& _motion, float _ratio, int _loops,
                          const Quaternion& _delta_rotation);
```

Sources: [samples/framework/motion_utils.h:108-119](), [samples/framework/motion_utils.cc:168-224]()

## Animation Loop Handling

One of the challenges in motion playback is correctly handling animation loops. When an animation loops, the motion accumulator needs to:

1. Sample the motion at the loop point (end of animation)
2. Apply that motion to the current transform
3. Reset the origin to the beginning of the animation
4. Continue sampling from the new starting point

```mermaid
sequenceDiagram
    participant A as Animation Controller
    participant S as MotionSampler
    participant M as MotionTrack
    
    A->>S: Update(motion, ratio, loops)
    alt loops > 0
        S->>M: Sample at end (ratio=1.0)
        M-->>S: Transform at end
        S->>S: Update accumulator
        S->>M: Sample at beginning (ratio=0.0)
        M-->>S: Transform at beginning
        S->>S: ResetOrigin
        S->>M: Sample at current ratio
        M-->>S: Transform at ratio
        S->>S: Update accumulator
    else no loop
        S->>M: Sample at current ratio
        M-->>S: Transform at ratio
        S->>S: Update accumulator
    end
```

Sources: [samples/framework/motion_utils.cc:168-224]()

## Path Deformation

The system allows for path deformation by applying a rotation to the motion delta. This is useful for steering a character while an animation plays:

```mermaid
graph TD
    A["Current Transform"] --> B["Sample Motion"]
    B --> C["Compute Delta"]
    C --> D["Apply Rotation to Delta"]
    D --> E["Accumulate Rotated Delta"]
    E --> F["New Character Transform"]
```

Sources: [samples/motion_playback/sample_motion_playback.cc:70-72](), [samples/framework/motion_utils.cc:110-117]()

For example, applying a yaw rotation allows a character to turn while maintaining the same walking animation:

```cpp
// Compute rotation to apply for this frame
const float angle = angular_velocity_ * _dt;
ozz::math::Quaternion rotation = ozz::math::Quaternion::FromEuler({angle, 0, 0});

// Update motion accumulator with this rotation
motion_sampler_.Update(motion_track_, controller_.time_ratio(), loops, rotation);
```

Sources: [samples/motion_playback/sample_motion_playback.cc:70-76]()

## Motion Blending

For transitions or combined animations, the system provides motion blending capabilities through the `MotionBlendingJob`:

```mermaid
flowchart TD
    subgraph "Animation Blending"
        A1["Animation 1"] --> B1["Sample Animation"]
        A2["Animation 2"] --> B2["Sample Animation"]
        B1 --> C["BlendingJob"]
        B2 --> C
        C --> D["Blended Pose"]
    end
    
    subgraph "Motion Blending"
        M1["Motion 1"] --> S1["Sample Motion"]
        M2["Motion 2"] --> S2["Sample Motion"]
        S1 --> MS1["Motion Sampler 1"]
        S2 --> MS2["Motion Sampler 2"]
        MS1 --> MB["MotionBlendingJob"]
        MS2 --> MB
        MB --> MD["Blended Motion"]
        MD --> AC["Character Accumulator"]
        AC --> CT["Character Transform"]
    end
```

Sources: [samples/motion_blend/sample_motion_blend.cc:133-158](), [src/animation/runtime/motion_blending_job.cc:48-94]()

The `MotionBlendingJob` takes motion deltas from multiple sources and blends them according to weights:

1. It accumulates weighted translations and rotations
2. Properly handles normalization of direction vectors and quaternions
3. Outputs a blended transform that can be applied to the character

```cpp
// Example of setting up a motion blending job
ozz::animation::MotionBlendingJob::Layer layers[kNumLayers];
for (size_t i = 0; i < kNumLayers; ++i) {
    layers[i].delta = &sampler.motion_sampler.delta;
    layers[i].weight = sampler.weight;
}

ozz::math::Transform delta;
ozz::animation::MotionBlendingJob motion_blend_job;
motion_blend_job.layers = layers;
motion_blend_job.output = &delta;

// Execute blending job
motion_blend_job.Run();
```

Sources: [samples/motion_blend/sample_motion_blend.cc:135-151](), [include/ozz/animation/runtime/motion_blending_job.h:47-77]()

## Integration with Animation System

Motion playback typically works alongside animation sampling as follows:

```mermaid
sequenceDiagram
    participant C as Controller
    participant A as Animation
    participant M as MotionTrack
    participant S as MotionSampler
    participant T as Character Transform
    
    C->>A: Sample at time_ratio
    A-->>C: Local joint transforms
    C->>M: Sample at time_ratio
    M-->>C: Motion transform (position/rotation)
    C->>S: Update(motion, time_ratio, loops)
    S->>S: Compute and accumulate motion
    S-->>C: Current transform
    C->>T: Apply transform
```

Sources: [samples/motion_playback/sample_motion_playback.cc:62-116]()

A typical implementation sequence:

1. Update animation controller to get the current time ratio and number of loops
2. Sample the animation to get local joint transforms
3. Sample motion tracks and update the motion accumulator
4. Get the character transform from the motion accumulator
5. Convert local joint transforms to model space using the character transform
6. Render the character at the accumulated position/rotation

## Usage Examples

### Basic Motion Playback

```cpp
// Update animation controller
int loops = controller_.Update(animation_, dt);

// Update motion sampler with current time ratio and any loops
motion_sampler_.Update(motion_track_, controller_.time_ratio(), loops);

// Get character transform from motion sampler
transform_ = ozz::math::Float4x4::FromAffine(
    motion_sampler_.current.translation,
    motion_sampler_.current.rotation,
    motion_sampler_.current.scale);
```

Sources: [samples/motion_playback/sample_motion_playback.cc:64-85]()

### Path Deformation

```cpp
// Calculate rotation based on angular velocity
const float angle = angular_velocity_ * dt;
ozz::math::Quaternion rotation = ozz::math::Quaternion::FromEuler({angle, 0, 0});

// Apply rotation during motion update
motion_sampler_.Update(motion_track_, controller_.time_ratio(), loops, rotation);
```

Sources: [samples/motion_playback/sample_motion_playback.cc:70-76]()

### Teleportation

```cpp
// Reset character position
motion_sampler_.Teleport(ozz::math::Transform::identity());
```

Sources: [samples/motion_playback/sample_motion_playback.cc:209-210]()

## Performance Considerations

For optimal performance when using the motion playback system:

1. **Sample motion tracks only when needed**: Skip sampling for animations with zero weight
2. **Precompute motion tracks offline**: Use the motion extraction tools to prepare data
3. **Apply motion at the right time**: Only apply motion after animation blending is complete
4. **Handle loops efficiently**: The `MotionSampler` class automatically handles loops

Sources: [samples/motion_blend/sample_motion_blend.cc:98-107](), [samples/framework/motion_utils.cc:176-204]()

## Practical Use Cases

1. **Character locomotion**: Apply walking/running motions to move characters
2. **Camera following**: Make cameras follow animation-driven paths
3. **Procedural motion**: Blend multiple motions to create dynamic movement
4. **Navigation**: Guide characters through environments with path deformation

Sources: [samples/motion_playback/sample_motion_playback.cc](), [samples/motion_blend/sample_motion_blend.cc]()

---

# Page: Inverse Kinematics

# Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/gtest/fused-src/gtest/gtest.h
- include/ozz/animation/runtime/ik_aim_job.h
- include/ozz/animation/runtime/ik_two_bone_job.h
- samples/foot_ik/sample_foot_ik.cc
- samples/framework/application.cc
- samples/framework/application.h
- samples/look_at/sample_look_at.cc
- samples/two_bone_ik/sample_two_bone_ik.cc
- src/animation/runtime/ik_aim_job.cc
- src/animation/runtime/ik_two_bone_job.cc
- test/animation/runtime/ik_aim_job_tests.cc
- test/animation/runtime/ik_two_bone_job_tests.cc

</details>



## Overview

The Inverse Kinematics (IK) system in ozz-animation provides a set of tools for procedurally controlling character joint orientations to achieve specific positioning goals. Unlike forward kinematics where joint rotations determine end effector positions, inverse kinematics computes joint rotations needed to place an end effector at a desired position or orientation.

Ozz-animation provides two specialized IK solvers:

1. **Two-Bone IK** - For solving positioning problems for joint chains with three joints (two bones), such as arms and legs
2. **Aim IK** - For orienting a joint to aim at a specific target, useful for look-at behaviors and aiming

These IK systems are implemented as jobs that integrate seamlessly with ozz-animation's job system, allowing for efficient and thread-safe operation.

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:42-123](), [include/ozz/animation/runtime/ik_aim_job.h:27-111]()

## IK System Architecture

The IK system follows the job-based architecture pattern used throughout ozz-animation. Each IK solution is implemented as a self-contained job with clear inputs and outputs, operating on the skeleton's joint transforms.

```mermaid
classDiagram
    class IKJob {
        <<interface>>
        +bool Validate()
        +bool Run()
    }
    
    class IKTwoBoneJob {
        +SimdFloat4 target
        +SimdFloat4 mid_axis
        +SimdFloat4 pole_vector
        +float twist_angle
        +float soften
        +float weight
        +Float4x4* start_joint
        +Float4x4* mid_joint
        +Float4x4* end_joint
        +SimdQuaternion* start_joint_correction
        +SimdQuaternion* mid_joint_correction
        +bool* reached
        +bool Run()
    }
    
    class IKAimJob {
        +SimdFloat4 target
        +SimdFloat4 forward
        +SimdFloat4 offset
        +SimdFloat4 up
        +SimdFloat4 pole_vector
        +float twist_angle
        +float weight
        +Float4x4* joint
        +SimdQuaternion* joint_correction
        +bool* reached
        +bool Run()
    }
    
    IKJob <|-- IKTwoBoneJob
    IKJob <|-- IKAimJob
```

Diagram: IK System Class Structure

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:42-123](), [include/ozz/animation/runtime/ik_aim_job.h:53-108]()

The IK jobs follow a common workflow:

1. Set up the job with input parameters including target positions and joint matrices
2. Run the job to compute quaternion corrections
3. Apply these corrections to the local transforms of the affected joints
4. Update model-space matrices to reflect the changes

```mermaid
flowchart TD
    A["Set up IK job parameters"] --> B["Run IK job"]
    B --> C["Apply quaternion corrections\nto local transforms"]
    C --> D["Update model-space matrices\nwith LocalToModelJob"]
    D --> E["Continue with animation pipeline\n(rendering, physics, etc.)"]
```

Diagram: IK Job Workflow

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:52-114](), [samples/look_at/sample_look_at.cc:112-194]()

## Two-Bone IK System

The Two-Bone IK system solves the positioning problem for a chain of three joints connected by two bones. It's particularly useful for limbs such as arms (shoulder-elbow-wrist) and legs (hip-knee-ankle).

### Key Features

- Positions an end effector at a target position in 3D space
- Controls chain orientation using a pole vector
- Supports twist angle for rotation around the target vector
- Provides softening to prevent sudden snapping
- Allows weighted blending with the original pose
- Reports reachability of the target

```mermaid
flowchart LR
    subgraph "Two-Bone IK Chain"
        StartJoint["Start Joint\n(e.g., shoulder, hip)"]
        MidJoint["Mid Joint\n(e.g., elbow, knee)"]
        EndJoint["End Joint\n(e.g., wrist, ankle)"]
        
        StartJoint --- Bone1 --- MidJoint
        MidJoint --- Bone2 --- EndJoint
    end
    
    Target["Target Position"]
    PoleVector["Pole Vector\n(controls chain orientation)"]
    
    Target -.-> EndJoint
    PoleVector -.-> MidJoint
```

Diagram: Two-Bone IK Chain Structure

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:42-123](), [src/animation/runtime/ik_two_bone_job.cc:43-389]()

### Usage Example

The following steps demonstrate how to set up and apply a Two-Bone IK job:

1. **Set up the IK job with appropriate inputs:**

```cpp
ozz::animation::IKTwoBoneJob ik_job;
ik_job.target = target_position;           // Target position in model space
ik_job.pole_vector = pole_vector;          // Direction for orienting the chain
ik_job.mid_axis = mid_axis;                // Rotation axis of the middle joint
ik_job.weight = weight;                    // Blending weight
ik_job.soften = soften_ratio;              // Softening to prevent snapping
ik_job.twist_angle = twist_angle;          // Rotation around target vector

// Provide joint matrices
ik_job.start_joint = &start_joint_matrix;
ik_job.mid_joint = &mid_joint_matrix;
ik_job.end_joint = &end_joint_matrix;

// Output quaternion corrections
ozz::math::SimdQuaternion start_correction;
ik_job.start_joint_correction = &start_correction;
ozz::math::SimdQuaternion mid_correction;
ik_job.mid_joint_correction = &mid_correction;

// Optional reachability output
bool reached;
ik_job.reached = &reached;
```

2. **Run the IK job:**

```cpp
if (!ik_job.Run()) {
  // Handle error
  return false;
}
```

3. **Apply the resulting quaternion corrections to local transforms:**

```cpp
// Apply IK quaternions to their respective local-space transforms
ozz::sample::MultiplySoATransformQuaternion(start_joint, start_correction, locals);
ozz::sample::MultiplySoATransformQuaternion(mid_joint, mid_correction, locals);
```

4. **Update model-space matrices:**

```cpp
// Updates model-space matrices now IK has been applied to local transforms
ozz::animation::LocalToModelJob ltm_job;
ltm_job.skeleton = &skeleton;
ltm_job.input = make_span(locals);
ltm_job.output = make_span(models);
ltm_job.from = start_joint;  // Start from the modified joint
ltm_job.to = ozz::animation::Skeleton::kMaxJoints;

if (!ltm_job.Run()) {
  return false;
}
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:52-114](), [samples/foot_ik/sample_foot_ik.cc:346-381]()

### Key Parameters

| Parameter | Description | Typical Use |
|-----------|-------------|-------------|
| `target` | Target position for the end joint | Where you want the end effector (e.g., hand, foot) to reach |
| `mid_axis` | Rotation axis of the middle joint | Defines the bending direction of the joint (e.g., knee, elbow) |
| `pole_vector` | Direction for orienting the chain | Controls which way the elbow/knee points |
| `twist_angle` | Rotation around target vector | Useful for twisting limbs while maintaining target position |
| `soften` | Controls softening of solution | Prevents snapping when target is at maximum reach |
| `weight` | Blending weight for IK solution | Controls how much IK affects the final pose |

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:66-100]()

## Aim IK System

The Aim IK system solves the orientation problem for a single joint, making it aim at a target position. It's particularly useful for head and torso rotations (look-at behavior), weapon aiming, and similar directional control scenarios.

### Key Features

- Orients a joint to aim at a target position
- Controls rotation around the aim axis using a pole vector
- Supports offset to aim from a position offset from joint center
- Provides twist angle for additional rotation control
- Allows weighted blending with the original pose
- Reports reachability of the target

```mermaid
flowchart LR
    subgraph "Aim IK Setup"
        Joint["Joint\n(e.g., head, spine)"]
        ForwardVector["Forward Vector"]
        UpVector["Up Vector"]
        
        Joint --- ForwardVector
        Joint --- UpVector
    end
    
    Target["Target Position"]
    PoleVector["Pole Vector\n(controls up direction)"]
    
    ForwardVector -.-> Target
    PoleVector -.-> UpVector
```

Diagram: Aim IK Structure

Sources: [include/ozz/animation/runtime/ik_aim_job.h:53-108](), [src/animation/runtime/ik_aim_job.cc:86-209]()

### Usage Example

The following steps demonstrate how to set up and apply an Aim IK job:

1. **Set up the IK job with appropriate inputs:**

```cpp
ozz::animation::IKAimJob ik_job;
ik_job.target = target_position;           // Target position in model space
ik_job.forward = forward_vector;           // Local-space forward vector to aim at target
ik_job.up = up_vector;                     // Local-space up vector for orientation
ik_job.pole_vector = pole_vector;          // Model-space up direction
ik_job.offset = offset;                    // Optional offset from joint position
ik_job.twist_angle = twist_angle;          // Rotation around aim axis
ik_job.weight = weight;                    // Blending weight

// Provide joint matrix
ik_job.joint = &joint_matrix;

// Output quaternion correction
ozz::math::SimdQuaternion correction;
ik_job.joint_correction = &correction;

// Optional reachability output
bool reached;
ik_job.reached = &reached;
```

2. **Run the IK job:**

```cpp
if (!ik_job.Run()) {
  // Handle error
  return false;
}
```

3. **Apply the resulting quaternion correction to local transform:**

```cpp
// Apply IK quaternion to the joint's local-space transform
ozz::sample::MultiplySoATransformQuaternion(joint_index, correction, locals);
```

4. **Update model-space matrices:**

```cpp
// Update model-space matrices now IK has been applied
ozz::animation::LocalToModelJob ltm_job;
ltm_job.skeleton = &skeleton;
ltm_job.input = make_span(locals);
ltm_job.output = make_span(models);
ltm_job.from = joint_index;  // Start from the modified joint
ltm_job.to = ozz::animation::Skeleton::kMaxJoints;

if (!ltm_job.Run()) {
  return false;
}
```

Sources: [samples/look_at/sample_look_at.cc:112-194]()

### Key Parameters

| Parameter | Description | Typical Use |
|-----------|-------------|-------------|
| `target` | Target position to aim at | Point to look at or aim toward |
| `forward` | Local-space forward vector | Direction joint considers "forward" |
| `up` | Local-space up vector | Direction joint considers "up" |
| `pole_vector` | Model-space up reference | Controls orientation around aim axis |
| `offset` | Offset from joint origin | For aiming from a position offset from joint center (like eyes) |
| `twist_angle` | Rotation around aim axis | Additional rotation control |
| `weight` | Blending weight for IK solution | Controls how much IK affects the final pose |

Sources: [include/ozz/animation/runtime/ik_aim_job.h:64-93]()

## Common IK Scenarios

### Foot IK for Character Grounding

One of the most common IK applications is foot placement on uneven terrain. The foot IK sample demonstrates a complete implementation that:

1. Performs raycasts from character's ankles to find ground intersections
2. Computes ankle target positions that properly align feet to the ground
3. Applies two-bone IK to leg joints
4. Uses aim IK to orient the foot correctly
5. Adjusts character height to ensure proper grounding

```mermaid
flowchart TD
    A["Update base animation"] --> B["Find character height on terrain"]
    B --> C["Raycast from ankles to find ground points"]
    C --> D["Compute ankle targets with proper orientation"]
    D --> E["Calculate pelvis offset to ground character"]
    E --> F["Apply Two-Bone IK to legs"]
    F --> G["Apply Aim IK to ankles for proper foot orientation"]
```

Diagram: Foot IK Process Flow

Sources: [samples/foot_ik/sample_foot_ik.cc:101-342]()

### Look-At Behavior

Look-at behavior is implemented using Aim IK. The look-at sample demonstrates how to create a more natural looking behavior by:

1. Applying aim IK to multiple joints in a chain (head, neck, spine)
2. Using different weights for each joint to create a natural distribution of rotation
3. Iteratively applying aim IK from the end joint (head) toward the root

```mermaid
flowchart LR
    subgraph "Look-At Joint Chain"
        Head["Head Joint"]
        Neck["Neck Joint"]
        Spine["Spine Joint"]
        
        Spine --- Neck
        Neck --- Head
    end
    
    Target["Target Position"]
    
    Target -.->|"Primary aim target"| Head
    Target -.->|"Secondary aim target\n(less weight)"| Neck
    Target -.->|"Tertiary aim target\n(minimal weight)"| Spine
```

Diagram: Multi-Joint Look-At Structure

Sources: [samples/look_at/sample_look_at.cc:76-194]()

### Chain IK and Joint Limits

For more complex IK scenarios involving multiple joints and joint limits, you can combine the basic Two-Bone and Aim IK systems:

1. Break down complex chains into smaller segments
2. Apply Two-Bone IK to segments that need precise positioning
3. Use Aim IK for orientation control
4. Implement custom joint limit constraints after applying IK corrections

## Best Practices

### Performance Considerations

1. **Optimize IK Hierarchy**: Apply IK only to joints that need it
2. **Limit Update Frequency**: Consider updating IK at a lower frequency for distant or less important characters
3. **Use Appropriate Chain Length**: For look-at behavior, use shorter chains for better performance
4. **Batch IK Jobs**: Process multiple IK jobs in parallel for better CPU utilization

### IK Setup Tips

1. **Proper Joint Orientation**: Ensure that joint forward and up vectors are correctly defined
2. **Weight Tuning**: Use appropriate weights to blend between animation and IK
3. **Softening for Realism**: Use the soften parameter to prevent unnatural snapping
4. **Pole Vector Placement**: Choose pole vectors that produce natural poses

### Common Pitfalls

1. **Incorrect Joint Order**: Ensure joints are in the correct hierarchical order
2. **Unreachable Targets**: Handle cases where IK targets are unreachable
3. **Matrix Update Omission**: Always update model matrices after applying IK corrections
4. **Inconsistent Spaces**: Be careful about working in the correct coordinate spaces (local vs. model)

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:77-99](), [samples/foot_ik/sample_foot_ik.cc:315-330](), [samples/look_at/sample_look_at.cc:139-183]()

## Integration with Animation System

Inverse kinematics in ozz-animation is designed to work alongside the animation sampling system. A typical workflow combines both systems:

```mermaid
flowchart TD
    A["Sample Animation\n(SamplingJob)"] --> B["Apply IK Corrections\n(IKTwoBoneJob, IKAimJob)"]
    B --> C["Update Model Matrices\n(LocalToModelJob)"]
    C --> D["Apply to Rendering or Physics"]
```

Diagram: IK Integration with Animation Pipeline

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:116-143](), [samples/foot_ik/sample_foot_ik.cc:102-137](), [samples/look_at/sample_look_at.cc:79-193]()

For additional details on specific aspects of the IK system, see the following wiki pages:
- [Two-Bone IK](#4.1) - Detailed documentation of the two-bone IK system
- [Aim IK](#4.2) - Detailed documentation of the aim IK system
- [Foot IK](#4.3) - Implementing foot placement IK for character grounding

---

# Page: Two-Bone IK

# Two-Bone IK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/gtest/fused-src/gtest/gtest.h
- include/ozz/animation/runtime/ik_aim_job.h
- include/ozz/animation/runtime/ik_two_bone_job.h
- samples/foot_ik/sample_foot_ik.cc
- samples/framework/application.cc
- samples/framework/application.h
- samples/look_at/sample_look_at.cc
- samples/two_bone_ik/sample_two_bone_ik.cc
- src/animation/runtime/ik_aim_job.cc
- src/animation/runtime/ik_two_bone_job.cc
- test/animation/runtime/ik_aim_job_tests.cc
- test/animation/runtime/ik_two_bone_job_tests.cc

</details>



The Two-Bone IK system in the ozz-animation library provides an efficient solution for inverse kinematics on a three-joint chain (two bones). It computes the rotational transformations needed for the first two joints of a chain so that the end joint reaches a specified target position. This system is ideal for limb control such as arms and legs, where precise positioning of end effectors is required. For information about target direction-based IK, see [Aim IK](#4.2).

## Overview

Two-Bone IK solves the common problem of making a character's limb reach for a target. It works with a three-joint setup (typically representing shoulder/hip, elbow/knee, and wrist/ankle) and computes the rotations needed to place the end joint at a desired target position.

```mermaid
graph LR
    Start["Start Joint (Hip/Shoulder)"]
    Mid["Middle Joint (Knee/Elbow)"]
    End["End Joint (Ankle/Wrist)"]
    Target["Target Position"]
    PoleVector["Pole Vector"]
    
    Start --> Mid
    Mid --> End
    End -.reaches for.-> Target
    PoleVector -.controls.-> Mid
    
    class Target,PoleVector secondary
```

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:43-54](), [samples/two_bone_ik/sample_two_bone_ik.cc:52-114]()

## IKTwoBoneJob Structure

The `IKTwoBoneJob` class is the core component of the Two-Bone IK system. It encapsulates all the parameters needed to compute the IK solution and stores the resulting rotational corrections.

```mermaid
classDiagram
    class IKTwoBoneJob {
        +SimdFloat4 target
        +SimdFloat4 mid_axis
        +SimdFloat4 pole_vector
        +float twist_angle
        +float soften
        +float weight
        +Float4x4* start_joint
        +Float4x4* mid_joint
        +Float4x4* end_joint
        +SimdQuaternion* start_joint_correction
        +SimdQuaternion* mid_joint_correction
        +bool* reached
        +bool Validate()
        +bool Run()
    }
```

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:54-122]()

### Input Parameters

- **target**: Target position in model-space that the end joint should reach
- **mid_axis**: Normalized rotation axis of the middle joint in local-space
- **pole_vector**: Direction vector controlling middle joint orientation
- **twist_angle**: Angle to rotate the IK chain around the start-to-target vector
- **soften**: Ratio controlling how much the chain can fall behind the target position
- **weight**: Blend factor between no IK (0) and full IK (1)
- **start_joint**, **mid_joint**, **end_joint**: Pointers to model-space matrices of the joints

### Output Parameters

- **start_joint_correction**, **mid_joint_correction**: Quaternions representing rotational corrections
- **reached**: Boolean indicating if the target position was reached

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:67-121]()

## How Two-Bone IK Works

The Two-Bone IK implementation in ozz-animation uses analytic methods to solve for joint rotations, with several phases of computation.

```mermaid
flowchart TD
    A["Setup & Validation"] --> B["Target Softening"]
    B --> C["Compute Middle Joint Angle"]
    C --> D["Compute Start Joint Rotation"]
    D --> E["Apply Weight Blending"]
    E --> F["Output Quaternions"]
    
    subgraph "Target Softening Process"
    B1["Check if target is beyond reach"] --> B2["Apply softening if needed"]
    B2 --> B3["Compute softened target position"]
    end
    
    subgraph "Middle Joint Computation"
    C1["Apply law of cosines"] --> C2["Compute angle difference"]
    C2 --> C3["Create rotation quaternion"]
    end

    B --> B1
    C --> C1
```

Sources: [src/animation/runtime/ik_two_bone_job.cc:113-389]()

### Softening Mechanism

The softening feature prevents the IK chain from snapping when the target is at or beyond the maximum reach. Instead of abruptly stopping at the maximum extension, the joints create a more natural pose that gradually approaches the target.

```mermaid
graph LR
    subgraph "Without Softening"
        A1[Joint Chain] --- B1[Maximum Extension]
        B1 -.- C1[Target Beyond Reach]
        style B1 fill:white,stroke:black
        style C1 fill:white,stroke:black
    end
    
    subgraph "With Softening"
        A2[Joint Chain] --- B2[Softened Position]
        B2 -.- C2[Target Beyond Reach]
        style B2 fill:white,stroke:black
        style C2 fill:white,stroke:black
    end
```

Sources: [src/animation/runtime/ik_two_bone_job.cc:113-177]()

## Usage Pattern

The typical usage pattern for the Two-Bone IK system involves these steps:

1. **Setup the IK job** with joint matrices, target position, and configuration parameters
2. **Run the job** to compute joint corrections
3. **Apply the corrections** to the local-space transforms
4. **Update model-space matrices** to reflect the IK solution

Here's a sequence diagram showing the process:

```mermaid
sequenceDiagram
    participant App as Application
    participant IK as IKTwoBoneJob
    participant Skeleton as Skeleton System
    
    App->>IK: Set target, pole vector, joint matrices
    App->>IK: Configure soften, weight, twist_angle
    App->>IK: Run()
    IK-->>App: Return joint corrections
    App->>Skeleton: Apply corrections to local transforms
    App->>Skeleton: Update model-space matrices
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:52-114]()

## Key Parameters

### Pole Vector

The pole vector controls the direction that the middle joint (like an elbow or knee) points toward. This is essential for maintaining natural-looking poses and preventing unwanted rotations.

```mermaid
graph TD
    Start["Hip/Shoulder"] --> Mid["Knee/Elbow"]
    Mid --> End["Ankle/Wrist"]
    End -.-> Target["Target"]
    
    PoleV["Pole Vector"] -.-> Mid
    
    class Target,PoleV secondary
```

In a typical leg setup, the pole vector would point forward to keep the knee pointing forward.

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:68](), [samples/foot_ik/sample_foot_ik.cc:353-366]()

### Soften Parameter

The `soften` parameter (range 0-1) controls how rigidly the limb tries to reach the target. A value of 1 makes the IK system try to reach the exact target position, while lower values allow for a more relaxed posture when targets are distant.

```mermaid
graph LR
    subgraph "Soften = 1.0 (Full Extend)"
        Hard["Fully Extended"] -.- Target1["Target"]
    end
    
    subgraph "Soften = 0.5 (Partial Extend)"
        Soft["Partially Extended"] -.- Target2["Target"]
    end
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:73](), [src/animation/runtime/ik_two_bone_job.cc:113-177]()

### Weight Parameter

The `weight` parameter (range 0-1) blends between no IK correction (0) and full IK correction (1). This enables smooth transitions between different animation states.

```mermaid
graph LR
    subgraph "Weight Blending"
        Original["Original Pose"] --- Blend["Blended Pose"] --- IK["Full IK Pose"]
        
        Weight0["Weight = 0"] -.-> Original
        Weight05["Weight = 0.5"] -.-> Blend
        Weight1["Weight = 1.0"] -.-> IK
    end
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:73](), [src/animation/runtime/ik_two_bone_job.cc:299-331]()

### Twist Angle

The `twist_angle` parameter allows rotation of the limb around the axis formed by the line from the start joint to the target. This provides additional control over the limb's orientation while maintaining the target position.

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:75](), [src/animation/runtime/ik_two_bone_job.cc:286-296]()

## Code Example

Here's a basic example of using the Two-Bone IK system:

```cpp
// Setup IK job
ozz::animation::IKTwoBoneJob ik_job;
ik_job.target = target_position;
ik_job.pole_vector = pole_vector;
ik_job.mid_axis = ozz::math::simd_float4::z_axis();  
ik_job.weight = 1.0f;
ik_job.soften = 0.97f;
ik_job.twist_angle = 0.f;

// Set joint matrices
ik_job.start_joint = &hip_matrix;
ik_job.mid_joint = &knee_matrix;
ik_job.end_joint = &ankle_matrix;

// Allocate space for resulting corrections
ozz::math::SimdQuaternion hip_correction, knee_correction;
ik_job.start_joint_correction = &hip_correction;
ik_job.mid_joint_correction = &knee_correction;
bool reached;
ik_job.reached = &reached;

// Run the IK job
if (ik_job.Run()) {
    // Apply corrections to local transforms
    ApplyCorrection(hip_joint_index, hip_correction);
    ApplyCorrection(knee_joint_index, knee_correction);
    
    // Update model-space matrices
    UpdateSkeletonMatrices();
}
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:65-91](), [samples/foot_ik/sample_foot_ik.cc:356-382]()

## Practical Applications

### Leg IK for Floor Contact

Two-Bone IK is commonly used for foot placement to ensure characters' feet properly contact the ground. The foot IK sample demonstrates this by:

1. Raycasting from each ankle position to find the floor
2. Computing target ankle positions based on the floor height
3. Applying Two-Bone IK to position the legs

```mermaid
graph TD
    subgraph "Foot IK Process"
        A["Raycast to find floor"] --> B["Compute target ankle position"]
        B --> C["Apply Two-Bone IK to leg"]
        C --> D["Update skeleton matrices"]
    end
```

Sources: [samples/foot_ik/sample_foot_ik.cc:112-146](), [samples/foot_ik/sample_foot_ik.cc:345-384]()

### Arm Control for Object Interaction

Two-Bone IK can be used to make a character's arm reach for objects:

```mermaid
graph LR
    subgraph "Arm IK for Object Interaction"
        Shoulder --> Elbow
        Elbow --> Hand
        Hand -.reaches for.-> Object["Object/Target"]
        Up["Up Vector (Pole)"] -.controls.-> Elbow
    end
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:40-100]()

## Integration with Animation System

The Two-Bone IK system integrates with the broader ozz-animation framework:

1. **With Animation Sampling**: Apply IK after sampling animations to override or adjust poses
2. **With Skeleton System**: Works with the hierarchy and joint structure
3. **With Blending**: Can be combined with animation blending via the weight parameter

```mermaid
flowchart TB
    A["Sample Animation"] --> B["Apply IK Corrections"]
    B --> C["Convert to Model Space"]
    C --> D["Render Character"]
    
    E["Skeleton Data"] --> A
    E --> B
    E --> C
```

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:116-145](), [samples/foot_ik/sample_foot_ik.cc:97-146]()

## Performance Considerations

The Two-Bone IK implementation is optimized for performance:

1. **SIMD Math**: Uses SIMD operations for fast math computations
2. **Analytic Solution**: Computes the exact solution without iterations
3. **Minimal Memory**: Small memory footprint with clear input/output separation

Sources: [src/animation/runtime/ik_two_bone_job.cc:28-388]()

## Comparison with Aim IK

Two-Bone IK and Aim IK serve different purposes in the animation system:

| Feature | Two-Bone IK | Aim IK |
|---------|-------------|--------|
| Purpose | Make end effector reach a position | Make joint aim toward a target |
| Joints affected | Two joints (three-point chain) | Single joint |
| Primary use case | Limb positioning (arms, legs) | Looking, aiming, pointing |
| Implementation | Analytic solution | Direction-based solution |

Sources: [include/ozz/animation/runtime/ik_two_bone_job.h:43-54](), [include/ozz/animation/runtime/ik_aim_job.h:43-55]()

## Summary

The Two-Bone IK system provides a robust solution for controlling character limbs in a natural way. With features like soften parameters, weight blending, and pole vector control, it offers both realism and flexibility for a wide range of animation scenarios. Its integration with the broader ozz-animation system makes it a powerful tool for creating dynamic and responsive character movement.

---

# Page: Aim IK

# Aim IK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/gtest/fused-src/gtest/gtest.h
- include/ozz/animation/runtime/ik_aim_job.h
- include/ozz/animation/runtime/ik_two_bone_job.h
- src/animation/runtime/ik_aim_job.cc
- src/animation/runtime/ik_two_bone_job.cc
- test/animation/runtime/ik_aim_job_tests.cc
- test/animation/runtime/ik_two_bone_job_tests.cc

</details>



## Purpose and Scope

The Aim IK system provides functionality for orienting a joint to aim at a specific target position. Unlike [Two-Bone IK](#4.1), which manipulates a chain of joints to reach an end effector position, Aim IK focuses on directional alignment of a single joint. This is particularly useful for implementing features such as character head tracking, weapon aiming, camera control, or any scenario where a joint needs to face a specific direction.

The system computes a rotation correction that, when applied to a joint's orientation, will align a specified forward vector with the direction to the target. It also supports maintaining the proper "up" direction using pole vectors, similar to other IK systems in ozz-animation.

Sources: [include/ozz/animation/runtime/ik_aim_job.h:43-53]()

## Core Concepts

The Aim IK system works by calculating a quaternion rotation that orients a joint to face a target. The core concepts include:

1. **Target**: The position in model-space that the joint should aim toward
2. **Forward Vector**: The local-space direction vector of the joint that should point at the target (usually along the character's "look" direction)
3. **Up Vector**: The local-space vector that defines the "up" direction of the joint
4. **Pole Vector**: A model-space vector that helps determine the orientation of the joint around the aim direction
5. **Twist Angle**: Allows additional rotation around the aim axis
6. **Offset**: A position offset from the joint in local-space, that will aim at the target instead of the joint itself

### Key Differences from Two-Bone IK

| Feature | Aim IK | Two-Bone IK |
|---------|--------|-------------|
| Purpose | Orients a single joint to look at a target | Positions an end effector by adjusting a chain of joints |
| Joints affected | Single joint | Usually three joints (start, middle, end) |
| Main use cases | Look-at, aiming, camera control | Limb posing, reaching, foot placement |
| Key inputs | Target position, forward vector, up vector | Target position, pole vector, joint chain |

Sources: [include/ozz/animation/runtime/ik_aim_job.h:65-107](), [src/animation/runtime/ik_aim_job.cc:35-41]()

## Architecture

### Aim IK System Overview

```mermaid
flowchart TD
    subgraph "IKAimJob"
        direction TB
        InputData["Input Data"]
        Calculations["Correction Calculation"]
        Output["Joint Correction Quaternion"]
    end

    subgraph "Inputs"
        direction TB
        Target["target: SimdFloat4"]
        Forward["forward: SimdFloat4"]
        Up["up: SimdFloat4"]
        Pole["pole_vector: SimdFloat4"]
        Offset["offset: SimdFloat4"]
        TwistAngle["twist_angle: float"]
        Weight["weight: float"]
        Joint["joint: Float4x4*"]
    end

    subgraph "Output"
        JointCorrection["joint_correction: SimdQuaternion*"]
        Reached["reached: bool*"]
    end

    Inputs --> InputData
    InputData --> Calculations
    Calculations --> Output
    Output --> JointCorrection
    Output --> Reached
```

The Aim IK system follows a job-based design pattern consistent with other systems in ozz-animation. The `IKAimJob` structure holds all necessary input data, performs the calculations when its `Run()` method is called, and populates the output data.

Sources: [include/ozz/animation/runtime/ik_aim_job.h:53-108]()

### Aim IK Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Job as "IKAimJob"
    participant Math as "Math Library"
    
    App->>Job: Set target position
    App->>Job: Set forward direction
    App->>Job: Set pole vector
    App->>Job: Set joint matrix
    App->>Job: Set output quaternion pointer
    App->>Job: Run()
    Job->>Job: Validate()
    Job->>Math: Invert joint matrix
    Job->>Math: Transform target to joint space
    Job->>Math: ComputeOffsettedForward()
    Job->>Math: Calculate correction quaternion
    Job->>Math: Apply twist angle (if specified)
    Job->>Math: Weight correction (if weight < 1)
    Job->>App: Return joint correction quaternion
```

This diagram illustrates the flow of execution when using the Aim IK system, from setting up the job to receiving the final correction quaternion.

Sources: [src/animation/runtime/ik_aim_job.cc:86-209]()

## Implementation Details

### IKAimJob Structure

The `IKAimJob` structure is the main interface for the Aim IK system. It contains all input parameters needed to compute the correction quaternion:

```
struct IKAimJob {
  // Input parameters
  SimdFloat4 target;                   // Target position in model-space
  SimdFloat4 forward;                  // Joint forward direction in local-space
  SimdFloat4 offset;                   // Offset from joint in local-space
  SimdFloat4 up;                       // Joint up direction in local-space
  SimdFloat4 pole_vector;              // Pole vector in model-space
  float twist_angle;                   // Rotation around aim axis
  float weight;                        // Blending weight [0,1]
  const Float4x4* joint;               // Joint matrix in model-space
  
  // Output parameters
  SimdQuaternion* joint_correction;    // Output correction quaternion
  bool* reached;                       // Optional flag to indicate if target was reached
  
  // Methods
  bool Validate() const;               // Validates parameters
  bool Run() const;                    // Runs the job
};
```

Sources: [include/ozz/animation/runtime/ik_aim_job.h:53-108]()

### Key Algorithms

The core algorithm for Aim IK involves these main steps:

1. **Validation**: Ensure all required parameters are valid
2. **Coordinate Transformation**: Convert target to joint's local space
3. **Offset Handling**: If an offset is specified, compute an adjusted forward vector
4. **Quaternion Calculation**: Compute the quaternion that rotates the forward vector to the target
5. **Pole Vector Alignment**: Calculate rotation to align the up vector with the pole vector
6. **Twist Application**: Apply any additional twist rotation around the aim axis
7. **Weight Application**: Apply the IK weight, which blends between no correction and full correction

#### Offset Forward Calculation

The offset feature enables the aim point to be offset from the joint position. This is particularly useful for things like eye tracking, where the pivot isn't at the exact center of the eye, or for weapon aiming where the aim point might be the end of a barrel rather than the joint controlling the weapon.

Sources: [src/animation/runtime/ik_aim_job.cc:56-83]()

#### Plane Rotation

One of the more complex aspects is aligning the joint's up direction with the pole vector. This is done by:

1. Computing the "reference plane" defined by the pole vector and target direction
2. Computing the current plane defined by the joint's up direction and target direction
3. Finding the rotation that aligns these two planes

Sources: [src/animation/runtime/ik_aim_job.cc:135-175]()

## Usage Guide

### Basic Usage

To use Aim IK in your animation system:

1. Create an `IKAimJob` instance
2. Set the target position and input parameters
3. Provide the joint matrix and output quaternion storage
4. Run the job
5. Apply the resulting quaternion to your joint

Here's a conceptual example of how to use the Aim IK system:

```
// Set up the job
ozz::animation::IKAimJob job;
job.target = target_position;                  // Where to aim
job.forward = ozz::math::simd_float4::x_axis(); // Local forward direction
job.up = ozz::math::simd_float4::y_axis();      // Local up direction
job.pole_vector = world_up_direction;           // World up direction
job.joint = &joint_matrix;                      // Joint to rotate
job.joint_correction = &correction_quaternion;  // Output quaternion

// Run the job
if (job.Run()) {
    // Apply correction to your joint
    joint_rotation = correction_quaternion * joint_rotation;
}
```

### Common Parameters

| Parameter | Description | Default Value | Example Use Case |
|-----------|-------------|---------------|-----------------|
| `target` | Position to aim at | `simd_float4::zero()` | Character looking at an object |
| `forward` | Joint's forward axis | `simd_float4::x_axis()` | Define which direction is "forward" for the joint |
| `up` | Joint's up axis | `simd_float4::y_axis()` | Define which direction is "up" for the joint |
| `pole_vector` | Direction for orientation | `simd_float4::y_axis()` | Keep a character's head properly oriented while looking around |
| `twist_angle` | Rotation around aim axis | `0.0f` | Rolling head while looking at target |
| `weight` | Blending weight | `1.0f` | Partial application of aiming |
| `offset` | Offset from joint | `simd_float4::zero()` | Eye tracking with pivot at back of eye |

Sources: [include/ozz/animation/runtime/ik_aim_job.h:65-107](), [test/animation/runtime/ik_aim_job_tests.cc:35-607]()

## Edge Cases and Limitations

### Handling Special Cases

1. **Target too close to joint**: When the target position is very close or identical to the joint position, there's no clear direction to aim. The implementation handles this by returning an identity quaternion.

2. **Target aligned with pole vector**: When the target direction and pole vector are aligned or nearly aligned, the rotation plane becomes undefined. The implementation gracefully handles this case.

3. **Unreachable targets with offset**: If using an offset position and the target cannot be reached from that offset, the system sets the `reached` flag to false and provides the best possible orientation.

Sources: [src/animation/runtime/ik_aim_job.cc:108-122](), [test/animation/runtime/ik_aim_job_tests.cc:527-541]()

### Integration with Animation System

The Aim IK system is designed to integrate with the broader ozz-animation framework:

```mermaid
flowchart LR
    subgraph "Animation Pipeline"
        SamplingJob["SamplingJob"]
        BlendingJob["BlendingJob"]
        LocalToModelJob["LocalToModelJob"]
    end
    
    subgraph "IK Systems"
        IKAimJob["IKAimJob"]
        IKTwoBoneJob["IKTwoBoneJob"]
    end
    
    subgraph "Output"
        ModelSpaceMatrices["Model-Space Matrices"]
        FinalPose["Final Character Pose"]
    end
    
    SamplingJob --> BlendingJob
    BlendingJob --> LocalToModelJob
    LocalToModelJob --> ModelSpaceMatrices
    ModelSpaceMatrices --> IKAimJob
    ModelSpaceMatrices --> IKTwoBoneJob
    IKAimJob --> FinalPose
    IKTwoBoneJob --> FinalPose
```

This diagram shows how Aim IK fits within the overall animation pipeline, typically applied after the base animation has been sampled and converted to model space.

Sources: [test/animation/runtime/ik_aim_job_tests.cc:35-68]()

## Performance Considerations

The Aim IK system is designed to be efficient and suitable for real-time applications:

1. It uses SIMD (Single Instruction, Multiple Data) operations for performance
2. It minimizes memory allocations by operating directly on the provided data
3. The job-based design allows for potential parallelization
4. The implementation avoids expensive operations like matrix inversions when possible

For optimal performance:

- Reuse `IKAimJob` instances across frames to avoid allocation overhead
- Consider using the `weight` parameter to blend IK effects gradually
- Be mindful that complex pole vector configurations may require more computation

Sources: [src/animation/runtime/ik_aim_job.cc:86-209]()

---

# Page: Foot IK

# Foot IK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/foot_ik/sample_foot_ik.cc
- samples/framework/application.cc
- samples/framework/application.h
- samples/look_at/sample_look_at.cc
- samples/two_bone_ik/sample_two_bone_ik.cc

</details>



Foot IK (Inverse Kinematics) is a specialized animation technique that ensures character feet properly align with uneven terrain or surfaces. This system allows characters to maintain realistic foot placement while walking on slopes, stairs, or irregular ground without foot sliding or floating artifacts.

For information about other IK systems in ozz-animation, see [Two-Bone IK](#4.1) for general limb IK and [Aim IK](#4.2) for orientation-based IK.

## Overview

The Foot IK system in ozz-animation combines raycast-based ground detection with specialized IK solvers to achieve realistic foot placement. The system works by:

1. Detecting ground contact points beneath each foot
2. Calculating appropriate target positions for ankles based on floor orientation
3. Adjusting the pelvis height to ensure foot contact
4. Applying Two-Bone IK to position legs accurately
5. Applying Aim IK to orient feet flush with the ground surface

The implementation follows a multi-stage pipeline that integrates seamlessly with the animation sampling workflow.

```mermaid
flowchart TD
    subgraph "Foot IK Process"
        A["Base Animation Update"] --> B["Character Height Adjustment"]
        B --> C["Leg Raycasting"]
        C --> D["Ankle Target Calculation"]
        D --> E["Pelvis Offset Adjustment"]
        E --> F["Apply Leg IK"]
        F --> G["Apply Ankle IK"]
    end
```

Sources: [samples/foot_ik/sample_foot_ik.cc:102-136]()

## Implementation

The Foot IK system operates through a sequence of specialized processing steps that transform a regular animation into one that adapts to uneven surfaces.

### Core Components

The system works with both legs of a character, using a `LegSetup` structure to track the relevant joints for each leg:

```mermaid
classDiagram
    class LegSetup {
        +int hip
        +int knee
        +int ankle
    }
    
    class LegRayInfo {
        +Float3 start
        +Float3 dir
        +bool hit
        +Float3 hit_point
        +Float3 hit_normal
    }
    
    class FootIKSampleApplication {
        -LegSetup legs_setup_[2]
        -LegRayInfo rays_info_[2]
        -Float3 ankles_initial_ws_[2]
        -Float3 ankles_target_ws_[2]
        -Float3 pelvis_offset_
        +Update()
    }
    
    FootIKSampleApplication *-- LegSetup
    FootIKSampleApplication *-- LegRayInfo
```

Sources: [samples/foot_ik/sample_foot_ik.cc:78-92](), [samples/foot_ik/sample_foot_ik.cc:737-744]()

### Animation Pipeline Integration

The Foot IK system integrates with the regular animation pipeline and operates on top of the already sampled animation poses:

```mermaid
sequenceDiagram
    participant Animation as "Animation System"
    participant FootIK as "Foot IK System"
    participant Skeleton as "Character Skeleton"
    participant Renderer as "Rendering System"
    
    Animation->>Skeleton: Sample Base Animation
    Note over Animation,Skeleton: Local transforms are sampled from animation
    
    Animation->>Skeleton: Convert to Model Space
    Note over Animation,Skeleton: Local transforms are converted to model-space matrices
    
    FootIK->>Skeleton: Raycast Down From Ankles
    Note over FootIK,Skeleton: Find floor intersection points
    
    FootIK->>FootIK: Calculate Ankle Targets
    Note over FootIK: Compute ankle positions based on floor orientation
    
    FootIK->>Skeleton: Apply Pelvis Offset
    Note over FootIK,Skeleton: Offset character to ensure foot contact
    
    FootIK->>Skeleton: Apply Two-Bone IK to Legs
    Note over FootIK,Skeleton: Position legs to reach target positions
    
    FootIK->>Skeleton: Apply Aim IK to Ankles
    Note over FootIK,Skeleton: Orient ankles to align with floor
    
    Skeleton->>Renderer: Render Character
```

Sources: [samples/foot_ik/sample_foot_ik.cc:102-136](), [samples/foot_ik/sample_foot_ik.cc:157-178](), [samples/foot_ik/sample_foot_ik.cc:290-342]()

## Key Processing Steps

### 1. Base Animation Update

The system begins with updating the regular animation, which serves as the foundation for the IK adjustments:

```cpp
// Samples optimized animation at current time
ozz::animation::SamplingJob sampling_job;
sampling_job.animation = &animation_;
sampling_job.context = &context_;
sampling_job.ratio = controller_.time_ratio();
sampling_job.output = make_span(locals_);

// Converts from local space to model space matrices
ozz::animation::LocalToModelJob ltm_job;
ltm_job.skeleton = &skeleton_;
ltm_job.input = make_span(locals_);
ltm_job.output = make_span(models_);
```

Sources: [samples/foot_ik/sample_foot_ik.cc:157-178]()

### 2. Character Height Adjustment

The character's overall height is adjusted by raycasting from above the character position:

```mermaid
flowchart TD
    A["Start Position + Height Offset"] -->|"Raycast Down"| B["Floor Intersection"]
    B --> C["Set Root Translation"]
```

Sources: [samples/foot_ik/sample_foot_ik.cc:142-155]()

### 3. Leg Raycasting

For each leg, a ray is cast from the ankle position downward to find the intersection point with the floor:

```mermaid
flowchart LR
    subgraph "For Each Leg"
        A["Get Ankle World Position"] -->|"Add Height Offset"| B["Ray Start Position"]
        B -->|"Raycast Down"| C["Floor Intersection"]
        C --> D["Store Hit Point and Normal"]
    end
```

Sources: [samples/foot_ik/sample_foot_ik.cc:182-205]()

### 4. Ankle Target Calculation

This is one of the most critical steps, where the system calculates the target position for the ankle based on the floor steepness. The calculation uses geometric principles to ensure the foot rests properly on angled surfaces:

```mermaid
graph TD
    subgraph "Ankle Target Calculation"
        A["Ray Start (A)"] -->|"Project onto Floor Normal"| B["Compute AB Length"]
        A -->|"Find Point B"| C["B = A - normal * ABl"]
        C -->|"Compute Vector IB"| D["IB = B - Hit Point (I)"]
        D -->|"Compute IB Length"| E["IBl = Length(IB)"]
        E -->|"Use Thales Theorem"| F["IH Length = IBl * foot_height / ABl"]
        F -->|"Find Point H"| G["H = I + IH"]
        G -->|"Compute Target"| H["Target = H + normal * foot_height"]
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:1px
    style B fill:#f9f,stroke:#333,stroke-width:1px
    style C fill:#f9f,stroke:#333,stroke-width:1px
    style D fill:#f9f,stroke:#333,stroke-width:1px
    style E fill:#f9f,stroke:#333,stroke-width:1px
    style F fill:#f9f,stroke:#333,stroke-width:1px
    style G fill:#f9f,stroke:#333,stroke-width:1px
    style H fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [samples/foot_ik/sample_foot_ik.cc:206-255]()

### 5. Pelvis Offset Adjustment

The system computes an appropriate offset for the pelvis to ensure the lowest foot reaches its target position:

```mermaid
flowchart LR
    A["Find Ankle-to-Target Displacements"] --> B["Find Maximum Displacement in Down Direction"]
    B --> C["Set Pelvis Offset to Maximum Displacement"]
```

Sources: [samples/foot_ik/sample_foot_ik.cc:256-286]()

### 6. Foot IK Application

The final step applies both Two-Bone IK for the legs and Aim IK for the ankles:

```mermaid
flowchart TD
    subgraph "For Each Leg"
        A["Start"] --> B["Apply Two-Bone IK"]
        B --> C["Update Model-Space Transforms"]
        C --> D["Apply Aim IK to Ankle"]
        D --> E["Update Model-Space Transforms"]
    end
```

Sources: [samples/foot_ik/sample_foot_ik.cc:290-342](), [samples/foot_ik/sample_foot_ik.cc:347-383](), [samples/foot_ik/sample_foot_ik.cc:391-425]()

## Two-Bone IK Integration

The Two-Bone IK system is used to position the leg joints (hip, knee, ankle) so that the ankle reaches its target position:

```mermaid
graph TD
    subgraph "Two-Bone IK Application"
        A["Convert Target to Model Space"] --> B["Setup IK Job"]
        B --> C["Run IK Job"]
        C --> D["Apply Corrections to Local Transforms"]
    end
```

The Two-Bone IK job configuration for legs:

```cpp
ozz::animation::IKTwoBoneJob ik_job;
ik_job.target = target_ms;                // Target in model space
ik_job.pole_vector = pole_vector_ms;      // Knee direction
ik_job.mid_axis = kKneeAxis;              // Knee rotation axis
ik_job.weight = weight_;                  // IK weight
ik_job.soften = soften_;                  // Soften parameter
ik_job.start_joint = &models_[_leg.hip];  // Hip joint
ik_job.mid_joint = &models_[_leg.knee];   // Knee joint
ik_job.end_joint = &models_[_leg.ankle];  // Ankle joint
```

Sources: [samples/foot_ik/sample_foot_ik.cc:347-383](), [samples/two_bone_ik/sample_two_bone_ik.cc:52-114]()

## Aim IK Integration

The Aim IK system is used to orient the ankle so it aligns with the floor normal:

```mermaid
graph TD
    subgraph "Aim IK Application"
        A["Convert Target to Model Space"] --> B["Setup IK Job"]
        B --> C["Run IK Job"]
        C --> D["Apply Correction to Local Transform"]
    end
```

The Aim IK job configuration for ankles:

```cpp
ozz::animation::IKAimJob ik_job;
ik_job.forward = kAnkleForward;        // Default ankle forward direction
ik_job.up = kAnkleUp;                  // Default ankle up direction
ik_job.target = target_ms;             // Target in model space (floor normal)
ik_job.pole_vector = pole_vector;      // Maintain foot direction
ik_job.joint = &models_[_leg.ankle];   // Ankle joint
ik_job.weight = weight_;               // IK weight
```

Sources: [samples/foot_ik/sample_foot_ik.cc:391-425](), [samples/look_at/sample_look_at.cc:112-184]()

## Configuration Parameters

The Foot IK system provides several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `foot_height` | Height of the foot from the ground | 0.12 |
| `weight` | Overall weight of the IK effect | 1.0 |
| `soften` | Softening factor for Two-Bone IK | 1.0 |
| `auto_character_height` | Automatically adjust character height based on floor | true |
| `pelvis_correction` | Apply pelvis offset to ensure foot contact | true |
| `two_bone_ik` | Enable Two-Bone IK for legs | true |
| `aim_ik` | Enable Aim IK for ankles | true |

Sources: [samples/foot_ik/sample_foot_ik.cc:754-762]()

## Example Usage

A typical usage pattern would involve:

1. Setting up the skeleton with properly identified leg joints
2. Sampling the base animation
3. Performing height detection and leg raycasting
4. Calculating ankle targets and pelvis adjustment
5. Applying the IK solvers
6. Rendering the resulting pose

This can be observed in the sample application's `OnUpdate` method which orchestrates the complete Foot IK process.

Sources: [samples/foot_ik/sample_foot_ik.cc:102-136]()

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/gtest/fused-src/gtest/gtest.h
- include/ozz/animation/runtime/ik_aim_job.h
- include/ozz/animation/runtime/ik_two_bone_job.h
- include/ozz/base/maths/internal/simd_math_config.h
- include/ozz/base/maths/internal/simd_math_ref-inl.h
- include/ozz/base/maths/internal/simd_math_sse-inl.h
- include/ozz/base/maths/simd_math.h
- include/ozz/base/maths/soa_float4x4.h
- src/animation/runtime/ik_aim_job.cc
- src/animation/runtime/ik_two_bone_job.cc
- src/base/maths/simd_math.cc
- test/animation/runtime/ik_aim_job_tests.cc
- test/animation/runtime/ik_two_bone_job_tests.cc
- test/base/maths/simd_float4x4_tests.cc
- test/base/maths/simd_float_math_tests.cc
- test/base/maths/simd_int_math_tests.cc

</details>



The Math Library is the mathematical foundation of the ozz-animation library, providing optimized vector and matrix operations for animation, inverse kinematics, and other core functionality. It focuses on performance through SIMD (Single Instruction, Multiple Data) instruction usage, while maintaining a clean, consistent, and cross-platform API.

For information about Inverse Kinematics specifically, see [Inverse Kinematics](#4). For animation-related math, see [Runtime Animation System](#3).

## Architecture

The Math Library is designed as a SIMD-optimized foundation with several key characteristics:

- **Platform abstraction**: Automatically detects and utilizes the best available SIMD instruction set
- **Consistent API**: Provides the same interface regardless of implementation details
- **Performance focus**: Offers both precise and estimated versions of computationally expensive operations
- **Flexible implementations**: Includes SSE/AVX optimized paths and reference implementations

```mermaid
graph TD
    subgraph "Math Library Structure"
        SimdMath["SIMD Math Interface"]
        
        subgraph "Data Types"
            SimdFloat4["SimdFloat4"]
            SimdInt4["SimdInt4"]
            Float4x4["Float4x4"]
            SoaTypes["SoA Types"]
        end
        
        subgraph "Implementation Detection"
            ConfigModule["SIMD Configuration Detection"]
            SSEImpl["SSE Implementation"]
            AVXImpl["AVX Implementation"]
            FMAImpl["FMA Implementation"]
            RefImpl["Reference Implementation"]
        end
        
        subgraph "Function Categories"
            Vector["Vector Operations"]
            Matrix["Matrix Operations"]
            Quaternion["Quaternion Operations"]
            Interpolation["Interpolation"]
            Transform["Transform Operations"]
        end
        
        ConfigModule --> SSEImpl
        ConfigModule --> AVXImpl
        ConfigModule --> FMAImpl
        ConfigModule --> RefImpl
        
        SSEImpl --> SimdMath
        AVXImpl --> SimdMath
        FMAImpl --> SimdMath
        RefImpl --> SimdMath
        
        SimdMath --> SimdFloat4
        SimdMath --> SimdInt4
        SimdFloat4 --> Float4x4
        SimdFloat4 --> SoaTypes
        
        SimdFloat4 --> Vector
        SimdFloat4 --> Matrix
        SimdFloat4 --> Quaternion
        SimdFloat4 --> Interpolation
        SimdFloat4 --> Transform
    end
```

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:31-138]()
- [src/base/maths/simd_math.cc:33-62]()
- [include/ozz/base/maths/simd_math.h:28-1077]()

## SIMD Data Types

### Core Types

The Math Library provides two primary SIMD data types:

- **SimdFloat4**: A vector of four floating-point values optimized for SIMD operations
- **SimdInt4**: A vector of four integer values optimized for SIMD operations

These types are implemented differently depending on the available hardware instructions:

```mermaid
graph LR
    subgraph "SIMD Type Implementation"
        CoreTypes["Core SIMD Types"]
        
        subgraph "SimdFloat4 Implementations"
            SSE["SSE: __m128"]
            REF["Reference: struct{float x,y,z,w}"]
        end
        
        subgraph "SimdInt4 Implementations"
            SSEInt["SSE: __m128i"]
            REFInt["Reference: struct{int x,y,z,w}"]
        end
        
        CoreTypes --> SSE
        CoreTypes --> REF
        CoreTypes --> SSEInt
        CoreTypes --> REFInt
    end
```

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:94-138]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:40-55]()

### Usage Example

```cpp
// Create SIMD vectors
SimdFloat4 v1 = simd_float4::Load(1.0f, 2.0f, 3.0f, 4.0f);
SimdFloat4 v2 = simd_float4::Load(5.0f, 6.0f, 7.0f, 8.0f);

// Perform operations
SimdFloat4 sum = v1 + v2;  // Vector addition
SimdFloat4 dot = Dot4(v1, v2);  // Dot product
```

Sources:
- [test/base/maths/simd_float_math_tests.cc:53-60]()
- [test/base/maths/simd_float_math_tests.cc:310-363]()

## SIMD Operations

The library provides a rich set of operations on SIMD vectors:

### Loading and Storing

Methods to create and access SIMD vectors:

| Function | Description |
|----------|-------------|
| `Load(x,y,z,w)` | Creates a SimdFloat4 with specified components |
| `Load1(x)` | Creates a SimdFloat4 with x replicated to all components |
| `LoadX(x)` | Creates a SimdFloat4 with x in the first component, zeros elsewhere |
| `LoadPtr(ptr)` | Loads 4 floats from an aligned memory address |
| `LoadPtrU(ptr)` | Loads 4 floats from an unaligned memory address |
| `GetX(v)`, `GetY(v)`, etc. | Extracts a specific component |
| `StorePtr(v, ptr)` | Stores 4 floats to an aligned memory address |
| `StorePtrU(v, ptr)` | Stores 4 floats to an unaligned memory address |

Sources:
- [include/ozz/base/maths/simd_math.h:66-225]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:133-182]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:156-218]()

### Arithmetic Operations

Basic mathematical operations on SIMD vectors:

| Function | Description |
|----------|-------------|
| `v1 + v2`, `v1 - v2`, etc. | Component-wise arithmetic |
| `Dot2(v1, v2)`, `Dot3(v1, v2)`, `Dot4(v1, v2)` | Dot products using 2, 3 or 4 components |
| `Cross3(v1, v2)` | Cross product using first 3 components |
| `Length2(v)`, `Length3(v)`, `Length4(v)` | Vector length using 2, 3 or 4 components |
| `Normalize2(v)`, `Normalize3(v)`, `Normalize4(v)` | Normalizes vector using 2, 3 or 4 components |
| `NormalizeEst2(v)`, `NormalizeEst3(v)`, `NormalizeEst4(v)` | Fast but less precise normalization |

Sources:
- [include/ozz/base/maths/simd_math.h:274-479]()
- [test/base/maths/simd_float_math_tests.cc:309-410]()
- [test/base/maths/simd_float_math_tests.cc:431-514]()

### Comparison Operations

Functions for comparing SIMD vectors:

| Function | Description |
|----------|-------------|
| `CmpEq(v1, v2)` | Component-wise equality comparison |
| `CmpNe(v1, v2)` | Component-wise inequality comparison |
| `CmpLt(v1, v2)` | Component-wise less-than comparison |
| `CmpLe(v1, v2)` | Component-wise less-than-or-equal comparison |
| `CmpGt(v1, v2)` | Component-wise greater-than comparison |
| `CmpGe(v1, v2)` | Component-wise greater-than-or-equal comparison |
| `Min(v1, v2)` | Component-wise minimum |
| `Max(v1, v2)` | Component-wise maximum |

Sources:
- [include/ozz/base/maths/simd_math.h:410-424]()
- [test/base/maths/simd_float_math_tests.cc:513-558]()

### Special Math Functions

Advanced mathematical operations:

| Function | Description |
|----------|-------------|
| `Cos(v)`, `Sin(v)`, `Tan(v)` | Trigonometric functions |
| `ACos(v)`, `ASin(v)`, `ATan(v)` | Inverse trigonometric functions |
| `Lerp(v1, v2, alpha)` | Linear interpolation |
| `RcpEst(v)` | Fast reciprocal estimation (1/x) |
| `RcpEstNR(v)` | More accurate reciprocal with Newton-Raphson refinement |
| `RSqrtEst(v)` | Fast reciprocal square root estimation (1/√x) |
| `RSqrtEstNR(v)` | More accurate reciprocal square root with refinement |

Sources:
- [include/ozz/base/maths/simd_math.h:362-402]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:885-920]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:884-936]()

## Matrices and Transformations

The Math Library provides 4x4 matrices and transformation operations built on top of the SIMD foundation:

```mermaid
graph TD
    subgraph "Math Transformation Structure"
        SimdFloat4["SimdFloat4"]
        Float4x4["Float4x4 (4x4 Matrix)"]
        SoaFloat4x4["SoaFloat4x4 (Structure of Arrays 4x4 Matrix)"]
        
        subgraph "Transformation Operations"
            Transform["Transform Functions"]
            TranslationOp["Translation"]
            RotationOp["Rotation"]
            ScalingOp["Scaling"]
            InversionOp["Matrix Inversion"]
            MultiplicationOp["Matrix Multiplication"]
        end
        
        SimdFloat4 --> Float4x4
        Float4x4 --> Transform
        SimdFloat4 --> SoaFloat4x4
        
        Transform --> TranslationOp
        Transform --> RotationOp
        Transform --> ScalingOp
        Transform --> InversionOp
        Transform --> MultiplicationOp
    end
```

### Matrix Operations

Key matrix operations include:

| Function | Description |
|----------|-------------|
| `Float4x4::identity()` | Creates an identity matrix |
| `Float4x4::Translation(v)` | Creates a translation matrix |
| `Float4x4::Scaling(v)` | Creates a scaling matrix |
| `Float4x4::FromQuaternion(q)` | Creates a rotation matrix from quaternion |
| `Float4x4::FromEuler(v)` | Creates a rotation matrix from Euler angles |
| `TransformPoint(m, p)` | Transforms a point by matrix m |
| `TransformVector(m, v)` | Transforms a vector by matrix m (no translation) |
| `Invert(m)` | Computes the inverse of matrix m |

Sources:
- [test/base/maths/simd_float4x4_tests.cc:38-85]()
- [include/ozz/base/maths/soa_float4x4.h:51-199]()

### Structure of Arrays (SoA)

The library also provides SoA (Structure of Arrays) variants of mathematical types for SIMD-friendly data processing:

- **SoaFloat4**: Stores four SimdFloat4 vectors in a SoA layout
- **SoaQuaternion**: Quaternion in SoA layout
- **SoaFloat4x4**: 4x4 matrix in SoA layout

These are particularly useful for processing multiple transformations at once, which is common in animation systems.

Sources:
- [include/ozz/base/maths/soa_float4x4.h:40-199]()

## Inverse Kinematics Integration

The Math Library forms the foundation for the Inverse Kinematics (IK) system, providing the mathematical operations needed for joint manipulation:

```mermaid
graph TD
    subgraph "Math Library Support for IK"
        MathLib["Math Library"]
        
        subgraph "Math Components"
            SimdType["SIMD Types"]
            VectorOps["Vector Operations"]
            MatrixOps["Matrix Operations"]
            QuaternionOps["Quaternion Operations"]
        end
        
        subgraph "IK Jobs"
            IKBase["IK Jobs"]
            TwoBoneIK["IKTwoBoneJob"]
            AimIK["IKAimJob"]
        end
        
        MathLib --> SimdType
        MathLib --> VectorOps
        MathLib --> MatrixOps
        MathLib --> QuaternionOps
        
        SimdType --> IKBase
        VectorOps --> IKBase
        MatrixOps --> IKBase
        QuaternionOps --> IKBase
        
        IKBase --> TwoBoneIK
        IKBase --> AimIK
    end
```

For example, the IKAimJob uses vector and quaternion operations to compute rotations that aim a joint at a target:

```cpp
// IKAimJob uses math library for joint orientation
SimdFloat4 joint_to_target_js = TransformPoint(inv_joint, target);
SimdQuaternion joint_to_target_rot_js = SimdQuaternion::FromVectors(forward, joint_to_target_js);
```

Sources:
- [include/ozz/animation/runtime/ik_aim_job.h:42-108]()
- [src/animation/runtime/ik_aim_job.cc:100-154]()
- [include/ozz/animation/runtime/ik_two_bone_job.h:43-122]()

## Implementation Details

### SIMD Detection and Fallbacks

The library automatically detects the available SIMD instruction sets:

```cpp
// Detection of supported SIMD instructions
#if defined(__AVX2__) || defined(OZZ_SIMD_AVX2)
#include <immintrin.h>
#define OZZ_SIMD_AVX2
#define OZZ_SIMD_AVX  // avx is available if avx2 is.
#endif

#if defined(__FMA__) || defined(OZZ_SIMD_FMA)
#include <immintrin.h>
#define OZZ_SIMD_FMA
#endif

// Fallback to reference implementation
#if !defined(OZZ_SIMD_SSEx) && !defined(OZZ_SIMD_ARM_NEON)
#define OZZ_SIMD_REF
#endif
```

This allows the library to use the most efficient implementation available on the target platform, falling back to the reference implementation when no SIMD instructions are available.

Sources:
- [include/ozz/base/maths/internal/simd_math_config.h:34-96]()
- [src/base/maths/simd_math.cc:34-62]()

### Optimizations

Many functions have both precise and estimated versions:

| Precise Function | Estimated Version | Purpose |
|------------------|-------------------|---------|
| `Normalize3(v)` | `NormalizeEst3(v)` | Faster but less precise normalization |
| `Rcp(v)` | `RcpEst(v)` | Fast reciprocal (1/x) approximation |
| `RSqrt(v)` | `RSqrtEst(v)` | Fast reciprocal square root approximation |

The estimated versions use approximation techniques like Newton-Raphson iteration to trade a small amount of precision for significant performance gains.

Sources:
- [include/ozz/base/maths/simd_math.h:367-402]()
- [include/ozz/base/maths/internal/simd_math_sse-inl.h:523-557]()
- [include/ozz/base/maths/internal/simd_math_ref-inl.h:57-99]()

## Conclusion

The Math Library is a core component of the ozz-animation system, providing the mathematical foundation for animation, inverse kinematics, and other operations. Its SIMD optimization allows for efficient processing of multiple data elements in parallel, which is crucial for performance in animation applications.

While the library is tailored for animation purposes, its design principles and optimization techniques are broadly applicable to any application requiring high-performance vector and matrix operations.

---

# Page: SIMD Math

# SIMD Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/base/maths/internal/simd_math_config.h
- include/ozz/base/maths/internal/simd_math_ref-inl.h
- include/ozz/base/maths/internal/simd_math_sse-inl.h
- include/ozz/base/maths/simd_math.h
- include/ozz/base/maths/soa_float4x4.h
- src/base/maths/simd_math.cc
- test/base/maths/simd_float4x4_tests.cc
- test/base/maths/simd_float_math_tests.cc
- test/base/maths/simd_int_math_tests.cc

</details>



The SIMD Math library forms the mathematical foundation of the ozz-animation system. It provides highly optimized vector, matrix, and quaternion operations using SIMD (Single Instruction, Multiple Data) instructions available on modern CPUs. This page documents the SIMD math implementation, its core data types, and key operations.

For information about working with transforms and matrices specifically, see [Transforms and Matrices](#5.2).

## Overview

The SIMD Math library provides a set of low-level mathematical operations optimized using SIMD instruction sets. It serves as the computational foundation for all animation-related calculations in ozz-animation, including skeleton transformations, animation blending, and inverse kinematics.

```mermaid
graph TD
    subgraph "SIMD Math Library"
        SimdMath["SIMD Math Implementation"]
        DataTypes["Core Data Types"]
        Operations["Math Operations"]
        
        SimdMath --> DataTypes
        SimdMath --> Operations
    end
    
    subgraph "Implementation"
        SSE["SSE Implementation"]
        AVX["AVX Implementation"]
        FMA["FMA Implementation"]
        Reference["Reference Implementation"]
        
        SimdMath -.-> SSE
        SimdMath -.-> AVX
        SimdMath -.-> FMA
        SimdMath -.-> Reference
    end
    
    subgraph "Animation Systems"
        Runtime["Animation Runtime"]
        IK["Inverse Kinematics"]
        
        DataTypes --> Runtime
        DataTypes --> IK
        Operations --> Runtime
        Operations --> IK
    end
```

Sources: [include/ozz/base/maths/simd_math.h:31-42](), [src/base/maths/simd_math.cc:30-62]()

## SIMD Implementation

The library supports multiple SIMD instruction sets to ensure optimal performance across different hardware:

| Instruction Set | Description |
|---------------|-------------|
| SSE2 | Basic SIMD instruction set available on most x86/x64 processors |
| SSE3, SSSE3, SSE4.1, SSE4.2 | Extensions with additional instructions |
| AVX, AVX2 | Advanced Vector Extensions with wider registers (256-bit) |
| FMA | Fused Multiply-Add for improved floating-point precision and performance |
| Reference | Fallback scalar implementation when SIMD is not available |

The implementation is selected at compile time based on the target architecture, ensuring the best performance for the specific hardware. You can query the active implementation at runtime using:

```cpp
const char* implementation_name = ozz::math::SimdImplementationName();
```

Sources: [src/base/maths/simd_math.cc:33-61](), [include/ozz/base/maths/internal/simd_math_config.h:30-166]()

## Core Data Types

### SimdFloat4 and SimdInt4

The foundation of the SIMD math library consists of two primary data types:

```mermaid
classDiagram
    class SimdFloat4 {
        +float x
        +float y
        +float z
        +float w
    }
    
    class SimdInt4 {
        +int32_t x
        +int32_t y
        +int32_t z
        +int32_t w
    }
    
    class Float4x4 {
        +SimdFloat4 cols[4]
    }
    
    class SoaFloat4 {
        +SimdFloat4 x
        +SimdFloat4 y
        +SimdFloat4 z
        +SimdFloat4 w
    }
    
    SimdFloat4 --> Float4x4
    SimdFloat4 --> SoaFloat4
```

- **SimdFloat4**: A vector of four 32-bit floating-point values
- **SimdInt4**: A vector of four 32-bit integer values

These data types are implemented differently based on the SIMD instruction set:
- For SSE/AVX implementations, they map to the native `__m128`/`__m128i` types
- For the reference implementation, they are implemented as C++ structures

Both types require 16-byte alignment for optimal performance.

Sources: [include/ozz/base/maths/internal/simd_math_config.h:99-158](), [test/base/maths/simd_float_math_tests.cc:40-47](), [test/base/maths/simd_int_math_tests.cc:39-44]()

## Loading and Storing Data

The library provides several functions for loading and storing data to and from SIMD vectors:

### Loading Functions

```cpp
// Load four separate values into a SimdFloat4
SimdFloat4 vec = ozz::math::simd_float4::Load(1.0f, 2.0f, 3.0f, 4.0f);

// Load a single value into all components
SimdFloat4 all_ones = ozz::math::simd_float4::Load1(1.0f);

// Load just the x component
SimdFloat4 x_only = ozz::math::simd_float4::LoadX(5.0f);

// Load from a properly aligned array
SimdFloat4 from_array = ozz::math::simd_float4::LoadPtr(aligned_array);

// Load from an unaligned array
SimdFloat4 from_unaligned = ozz::math::simd_float4::LoadPtrU(unaligned_array);

// Load directly from ozz vector types
SimdFloat4 from_float3 = ozz::math::simd_float4::Load(my_float3);
```

### Storing Functions

```cpp
// Store all components to an aligned array
ozz::math::StorePtr(my_vector, aligned_array);

// Store all components to an unaligned array
ozz::math::StorePtrU(my_vector, unaligned_array);

// Store just the X component
ozz::math::Store1Ptr(my_vector, aligned_array);

// Store 2 or 3 components
ozz::math::Store2Ptr(my_vector, aligned_array);
ozz::math::Store3Ptr(my_vector, aligned_array);
```

Sources: [include/ozz/base/maths/simd_math.h:66-225](), [include/ozz/base/maths/internal/simd_math_sse-inl.h:192-230](), [test/base/maths/simd_float_math_tests.cc:52-247]()

## Vector Operations

The library provides a comprehensive set of vector operations:

### Arithmetic Operations

```cpp
SimdFloat4 a = ozz::math::simd_float4::Load(1.0f, 2.0f, 3.0f, 4.0f);
SimdFloat4 b = ozz::math::simd_float4::Load(5.0f, 6.0f, 7.0f, 8.0f);

// Basic arithmetic
SimdFloat4 sum = a + b;           // Addition
SimdFloat4 diff = a - b;          // Subtraction
SimdFloat4 product = a * b;       // Component-wise multiplication
SimdFloat4 quotient = a / b;      // Component-wise division

// Fused operations
SimdFloat4 mad = ozz::math::MAdd(a, b, c);    // a * b + c
SimdFloat4 msub = ozz::math::MSub(a, b, c);   // a * b - c
SimdFloat4 nmadd = ozz::math::NMAdd(a, b, c); // c - a * b
SimdFloat4 nmsub = ozz::math::NMSub(a, b, c); // -(a * b + c)
```

### Geometric Operations

```cpp
// Dot products
SimdFloat4 dot2 = ozz::math::Dot2(a, b);  // 2D dot product (xy components)
SimdFloat4 dot3 = ozz::math::Dot3(a, b);  // 3D dot product (xyz components)
SimdFloat4 dot4 = ozz::math::Dot4(a, b);  // 4D dot product (xyzw components)

// Cross product (3D vectors)
SimdFloat4 cross = ozz::math::Cross3(a, b);

// Length calculations
SimdFloat4 len2 = ozz::math::Length2(a);      // Length of 2D vector
SimdFloat4 len3 = ozz::math::Length3(a);      // Length of 3D vector
SimdFloat4 len4 = ozz::math::Length4(a);      // Length of 4D vector
SimdFloat4 len2sq = ozz::math::Length2Sqr(a); // Squared length of 2D vector

// Normalization
SimdFloat4 norm3 = ozz::math::Normalize3(a);            // Precise normalization
SimdFloat4 norm_est3 = ozz::math::NormalizeEst3(a);     // Fast approximation
SimdFloat4 norm_safe3 = ozz::math::NormalizeSafe3(a, b); // With safety check
```

### Component Access and Manipulation

```cpp
// Access individual components
float x = ozz::math::GetX(vector);
float y = ozz::math::GetY(vector);
float z = ozz::math::GetZ(vector);
float w = ozz::math::GetW(vector);

// Set individual components
SimdFloat4 new_vec = ozz::math::SetX(vector, new_x_vector);
SimdFloat4 new_vec = ozz::math::SetY(vector, new_y_vector);

// Splat a component to all positions
SimdFloat4 all_x = ozz::math::SplatX(vector);
SimdFloat4 all_y = ozz::math::SplatY(vector);

// Swizzle components
SimdFloat4 zyxw = ozz::math::Swizzle<2, 1, 0, 3>(vector);
```

Sources: [include/ozz/base/maths/simd_math.h:274-521](), [include/ozz/base/maths/internal/simd_math_sse-inl.h:425-805](), [test/base/maths/simd_float_math_tests.cc:309-513]()

## Comparative and Logical Operations

The library provides various comparison and logical operations:

```cpp
// Comparison operations (return SimdInt4)
SimdInt4 equal = ozz::math::CmpEq(a, b);      // Component-wise equality
SimdInt4 not_equal = ozz::math::CmpNe(a, b);  // Component-wise inequality
SimdInt4 less = ozz::math::CmpLt(a, b);       // Component-wise less than
SimdInt4 less_eq = ozz::math::CmpLe(a, b);    // Component-wise less or equal
SimdInt4 greater = ozz::math::CmpGt(a, b);    // Component-wise greater than
SimdInt4 greater_eq = ozz::math::CmpGe(a, b); // Component-wise greater or equal

// Minimum/maximum
SimdFloat4 min = ozz::math::Min(a, b);        // Component-wise minimum
SimdFloat4 max = ozz::math::Max(a, b);        // Component-wise maximum
SimdFloat4 min0 = ozz::math::Min0(a);         // Component-wise minimum with 0
SimdFloat4 max0 = ozz::math::Max0(a);         // Component-wise maximum with 0
SimdFloat4 clamped = ozz::math::Clamp(a, min, max); // Clamp between min and max

// Bitwise operations
SimdFloat4 bit_and = ozz::math::And(a, b);
SimdFloat4 bit_or = ozz::math::Or(a, b);
SimdFloat4 bit_xor = ozz::math::Xor(a, b);

// Selection based on mask
SimdFloat4 selected = ozz::math::Select(mask, if_true, if_false);
```

Sources: [include/ozz/base/maths/simd_math.h:820-882](), [include/ozz/base/maths/internal/simd_math_sse-inl.h:832-882](), [test/base/maths/simd_float_math_tests.cc:513-585]()

## Matrix and Quaternion Operations

The library provides support for 4x4 matrices and quaternions, with operations including:

```cpp
// Matrix operations
Float4x4 transposed = ozz::math::Transpose(matrix);
Float4x4 inverted = ozz::math::Invert(matrix);
SimdFloat4 transformed = matrix * vector;  // Transform vector by matrix
SimdFloat4 point = ozz::math::TransformPoint(matrix, point);
SimdFloat4 vector = ozz::math::TransformVector(matrix, vector);

// Matrix construction
Float4x4 translation = Float4x4::Translation(vector);
Float4x4 scaling = Float4x4::Scaling(vector);
Float4x4 from_quat = Float4x4::FromQuaternion(quaternion);
Float4x4 from_euler = Float4x4::FromEuler(euler_angles);
Float4x4 from_axis_angle = Float4x4::FromAxisAngle(axis, angle);

// Matrix tests
bool is_normalized = ozz::math::IsNormalized(matrix);
bool is_orthogonal = ozz::math::IsOrthogonal(matrix);
```

For more detailed information about matrix and quaternion operations, refer to [Transforms and Matrices](#5.2).

Sources: [test/base/maths/simd_float4x4_tests.cc:38-367]()

## Implementation Details and Optimizations

### SIMD Math Implementation Selection

The library selects the appropriate SIMD implementation based on compile-time flags:

```mermaid
graph TD
    Start["Detect SIMD Support"]
    AVX2["AVX2 Implementation"]
    AVX["AVX Implementation"]
    SSE42["SSE4.2 Implementation"]
    SSE41["SSE4.1 Implementation"]
    SSSE3["SSSE3 Implementation"]
    SSE3["SSE3 Implementation"]
    SSE2["SSE2 Implementation"]
    Reference["Reference (Scalar) Implementation"]
    
    Start --> CheckAVX2{"AVX2 Available?"}
    CheckAVX2 -->|Yes| AVX2
    CheckAVX2 -->|No| CheckAVX
    
    CheckAVX{"AVX Available?"}
    CheckAVX -->|Yes| AVX
    CheckAVX -->|No| CheckSSE42
    
    CheckSSE42{"SSE4.2 Available?"}
    CheckSSE42 -->|Yes| SSE42
    CheckSSE42 -->|No| CheckSSE41
    
    CheckSSE41{"SSE4.1 Available?"}
    CheckSSE41 -->|Yes| SSE41
    CheckSSE41 -->|No| CheckSSSE3
    
    CheckSSSE3{"SSSE3 Available?"}
    CheckSSSE3 -->|Yes| SSSE3
    CheckSSSE3 -->|No| CheckSSE3
    
    CheckSSE3{"SSE3 Available?"}
    CheckSSE3 -->|Yes| SSE3
    CheckSSE3 -->|No| CheckSSE2
    
    CheckSSE2{"SSE2 Available?"}
    CheckSSE2 -->|Yes| SSE2
    CheckSSE2 -->|No| Reference
```

The implementation is selected by checking for the availability of various instruction sets in descending order of performance and features. This selection process is done at compile time through preprocessor directives.

Sources: [include/ozz/base/maths/internal/simd_math_config.h:35-95](), [src/base/maths/simd_math.cc:34-60]()

### Performance Optimizations

Several key optimizations are employed:

1. **Function Inlining**: Most operations are inlined using the `OZZ_INLINE` macro to eliminate function call overhead

2. **Fused Operations**: Operations like Multiply-Add are combined using specialized instructions (like FMA) when available

3. **Approximation Functions**: Fast approximation versions of computationally expensive functions:
   - `RcpEst` (reciprocal estimate)
   - `RSqrtEst` (reciprocal square root estimate)
   - `NormalizeEst` (faster normalization)

4. **Memory Alignment**: Functions enforce proper alignment requirements to avoid performance penalties:
   - Aligned functions (`LoadPtr`, `StorePtr`) require 16-byte alignment
   - Unaligned functions (`LoadPtrU`, `StorePtrU`) work with 4-byte alignment but may be slower

5. **Specialized Implementations**: Operation implementations are optimized for specific instruction sets:
   ```cpp
   // SSE4.1+ specific optimization
   #ifdef OZZ_SIMD_SSE4_1
   #define OZZ_SSE_SELECT_F(_b, _true, _false) \
     _mm_blendv_ps(_false, _true, _mm_castsi128_ps(_b))
   #else  // Fall back for older instruction sets
   #define OZZ_SSE_SELECT_F(_b, _true, _false)          \
     _mm_or_ps(_mm_and_ps(_true, _mm_castsi128_ps(_b)), \
              _mm_andnot_ps(_mm_castsi128_ps(_b), _false))
   #endif
   ```

Sources: [include/ozz/base/maths/internal/simd_math_sse-inl.h:84-132](), [include/ozz/base/maths/internal/simd_math_sse-inl.h:521-557]()

## Best Practices

When working with the SIMD Math library, follow these best practices:

1. **Memory Alignment**:
   - Ensure data is properly aligned (16-byte boundary for optimal performance)
   - Use aligned allocation functions for arrays of SIMD vectors
   - Use the appropriate loading and storing functions based on your data's alignment

2. **Batch Processing**:
   - Process data in batches of 4 when possible to fully utilize SIMD parallelism
   - Consider SOA (Structure of Arrays) layout for better SIMD utilization

3. **Avoid Scalar Operations**:
   - Minimize conversions between SIMD and scalar values
   - Use SIMD operations for entire calculations when possible

4. **Use Appropriate Approximations**:
   - For non-critical calculations, use faster approximation functions
   - For critical calculations, use the more precise versions

5. **Validation**:
   - Use `IsNormalized` to verify vector normalization
   - Use assertions to catch potential issues early

Sources: [test/base/maths/simd_float_math_tests.cc:76-111](), [test/base/maths/simd_float_math_tests.cc:150-246]()

## Integration with Animation System

The SIMD Math library serves as the foundation for the entire animation system. It's used in:

1. **Animation Runtime**: For blending and sampling animations
2. **Inverse Kinematics**: For solving IK constraints
3. **Skeleton Transformations**: For converting between local and model space
4. **Motion Extraction**: For extracting and applying root motion

For specific usage in these systems, refer to their respective documentation pages.

Sources: [include/ozz/base/maths/simd_math.h:28-36]()

---

# Page: Transforms and Matrices

# Transforms and Matrices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/animation.h
- include/ozz/animation/runtime/sampling_job.h
- include/ozz/animation/runtime/skeleton.h
- include/ozz/base/maths/internal/simd_math_config.h
- include/ozz/base/maths/internal/simd_math_ref-inl.h
- include/ozz/base/maths/internal/simd_math_sse-inl.h
- include/ozz/base/maths/simd_math.h
- include/ozz/base/maths/soa_float4x4.h
- include/ozz/base/span.h
- src/animation/runtime/animation.cc
- src/animation/runtime/sampling_job.cc
- src/animation/runtime/skeleton.cc
- src/base/maths/simd_math.cc
- test/base/maths/simd_float4x4_tests.cc
- test/base/maths/simd_float_math_tests.cc
- test/base/maths/simd_int_math_tests.cc
- test/base/span_tests.cc

</details>



The ozz-animation library uses a robust mathematical foundation of transforms and matrices to represent positions, orientations, and scales of skeletal joints in 3D space. This page explains the transform and matrix types provided, their SIMD-optimized implementations, and how these components are used in the animation pipeline. For SIMD math concepts, see [SIMD Math](#5.1).

## Transform and Matrix Types

The library provides several key types for representing transforms and matrices with both Array of Structures (AoS) and Structure of Arrays (SoA) memory layouts.

```mermaid
classDiagram
    class SimdFloat4 {
        SIMD 4D float vector
    }
    class SimdInt4 {
        SIMD 4D integer vector
    }
    class Float4x4 {
        SimdFloat4 cols[4]
    }
    class Transform {
        Float3 translation
        Quaternion rotation
        Float3 scale
    }
    class SoaFloat4x4 {
        SoaFloat4 cols[4]
    }
    class SoaTransform {
        SoaFloat3 translation
        SoaQuaternion rotation
        SoaFloat3 scale
    }
    
    SimdFloat4 --> Float4x4
    Float4x4 --> Transform
    Float4x4 --> SoaFloat4x4
    Transform --> SoaTransform
```

### Transform Structures

A transform encapsulates:
- Translation (position in 3D space)
- Rotation (orientation using quaternions)
- Scale (along each axis)

The `Transform` structure combines these components for a single transform, while `SoaTransform` stores transforms for 4 joints in parallel using SoA layout for SIMD optimization.

Sources: [include/ozz/base/maths/transform.h](), [include/ozz/base/maths/soa_transform.h]()

### Matrix Types

The library offers:
- `Float4x4`: A standard 4x4 column-major matrix
- `SoaFloat4x4`: Structure of Arrays variant for SIMD processing

These matrix types support common operations like multiplication, inversion, and transforming points/vectors.

```mermaid
graph TD
    subgraph "Matrix Memory Layout"
        AoS["Float4x4 (AoS Layout)"]
        AoS ---> AosCols["col0 | col1 | col2 | col3"]
        AosCols ---> AosElems["[x0,y0,z0,w0] | [x1,y1,z1,w1] | [x2,y2,z2,w2] | [x3,y3,z3,w3]"]
        
        SoA["SoaFloat4x4 (SoA Layout)"]
        SoA ---> SoaCols["col0 | col1 | col2 | col3"]
        SoaCols ---> SoaElems["[x0,x1,x2,x3] | [y0,y1,y2,y3] | [z0,z1,z2,z3] | [w0,w1,w2,w3]"]
    end
```

Sources: [include/ozz/base/maths/simd_math.h](), [include/ozz/base/maths/soa_float4x4.h]()

## SIMD Optimization

The transform and matrix types are designed to take advantage of SIMD instructions for parallelizing mathematical operations.

### Platform-Specific Implementations

The library automatically selects the appropriate SIMD implementation:

```mermaid
flowchart TD
    subgraph "SIMD Implementation Selection"
        Check["Platform detection"]
        Check -->|AVX2 + FMA available| AVX2FMA["AVX2 + FMA implementation"]
        Check -->|AVX2 available| AVX2["AVX2 implementation"]
        Check -->|AVX available| AVX["AVX implementation"]
        Check -->|SSE4.2 available| SSE42["SSE4.2 implementation"]
        Check -->|SSE4.1 available| SSE41["SSE4.1 implementation"] 
        Check -->|SSE3 available| SSE3["SSE3 implementation"]
        Check -->|SSE2 available| SSE2["SSE2 implementation"]
        Check -->|No SIMD support| REF["Reference scalar implementation"]
    end
```

The SIMD config header defines appropriate types based on platform support:

```c++
// SimdFloat4/SimdInt4 defined based on available SIMD support
#if defined(OZZ_SIMD_SSEx)
namespace ozz {
namespace math {
    typedef __m128 SimdFloat4;   // SSE float vector
    typedef __m128i SimdInt4;    // SSE integer vector
}
}
#else  // No builtin SIMD available
// Fallback to reference implementation
#define OZZ_SIMD_REF
namespace ozz {
namespace math {
    typedef SimdFloat4Def SimdFloat4;
    typedef SimdInt4Def SimdInt4;
}
}
#endif
```

Sources: [include/ozz/base/maths/internal/simd_math_config.h](), [src/base/maths/simd_math.cc]()

## Matrix Operations

The library provides optimized implementations of common matrix operations.

### Core Operations

- **Matrix multiplication**: `Float4x4 result = matrix1 * matrix2;`
- **Matrix inversion**: `Float4x4 inverse = Invert(matrix);`
- **Point transformation**: `SimdFloat4 transformed = TransformPoint(matrix, point);`
- **Vector transformation**: `SimdFloat4 transformed = TransformVector(matrix, vector);`

### Matrix Construction

Matrices can be constructed in various ways:

- **Identity matrix**: `Float4x4::identity()`
- **From quaternion**: `Float4x4 rot_matrix = Float4x4::FromQuaternion(quaternion);`
- **From affine transform**: `Float4x4 matrix = Float4x4::FromAffine(translation, rotation, scale);`

Sources: [include/ozz/base/maths/simd_math.h:1015-1112](), [test/base/maths/simd_float4x4_tests.cc:38-98]()

## Transform Operations

Transforms combine translation, rotation, and scale operations into a single entity that can be efficiently manipulated.

### Key Transform Operations

- **Transform composition**: Combining two transforms
- **Transform interpolation**: Linear interpolation between transforms
- **Transform inversion**: Computing the inverse of a transform

```mermaid
graph TD
    subgraph "Transform Operations"
        T1["Transform 1"]
        T2["Transform 2"]
        Lerp["Lerp(Transform1, Transform2, ratio)"]
        Combine["Combine(Transform1, Transform2)"]
        Inverse["Inverse(Transform)"]
        
        T1 --> Lerp
        T2 --> Lerp
        Lerp --> Result1["Interpolated Transform"]
        
        T1 --> Combine
        T2 --> Combine
        Combine --> Result2["Combined Transform"]
        
        T1 --> Inverse
        Inverse --> Result3["Inverse Transform"]
    end
```

Sources: [include/ozz/base/maths/simd_math.h:805-835]()

## SoA (Structure of Arrays) Format

The library makes extensive use of SoA (Structure of Arrays) format to optimize SIMD operations. This allows processing 4 transforms or matrices simultaneously.

### Benefits of SoA Format

- **SIMD Efficiency**: Each SIMD register operates on 4 values from different objects
- **Cache Efficiency**: Improved locality for operations on same components across multiple transforms
- **Vectorization**: Operations are automatically vectorized for 4 joints at once

```mermaid
graph TD
    subgraph "AoS vs SoA Comparison"
        AOS["AoS - Array of Structures"]
        SOA["SoA - Structure of Arrays"]
        
        AOS --- AOS1["Transform1 {tx, ty, tz, rx, ry, rz, rw, sx, sy, sz}"]
        AOS --- AOS2["Transform2 {tx, ty, tz, rx, ry, rz, rw, sx, sy, sz}"]
        AOS --- AOS3["Transform3 {tx, ty, tz, rx, ry, rz, rw, sx, sy, sz}"]
        AOS --- AOS4["Transform4 {tx, ty, tz, rx, ry, rz, rw, sx, sy, sz}"]
        
        SOA --- SOA1["translation {tx1,tx2,tx3,tx4, ty1,ty2,ty3,ty4, tz1,tz2,tz3,tz4}"]
        SOA --- SOA2["rotation {rx1,rx2,rx3,rx4, ry1,ry2,ry3,ry4, rz1,rz2,rz3,rz4, rw1,rw2,rw3,rw4}"]
        SOA --- SOA3["scale {sx1,sx2,sx3,sx4, sy1,sy2,sy3,sy4, sz1,sz2,sz3,sz4}"]
    end
```

Sources: [include/ozz/base/maths/soa_transform.h](), [include/ozz/base/maths/soa_float4x4.h]()

## Matrix and Transform Conversion

The library provides functions to convert between different representations.

### Common Conversions

- **Transform to matrix**: Converting a transform to a matrix representation
- **Matrix to transform**: Extracting translation, rotation, and scale from a matrix
- **SoA to AoS conversion**: Converting between SoA and AoS formats

```mermaid
flowchart LR
    subgraph "Transform/Matrix Conversions"
        T["Transform"]
        M["Float4x4"]
        SoaT["SoaTransform"]
        SoaM["SoaFloat4x4"]
        
        T <-->|"ToMatrix/FromMatrix"| M
        SoaT <-->|"ToMatrix/FromMatrix"| SoaM
        T <-->|"TransposePack/TransposeUnpack"| SoaT
        M <-->|"TransposePack/TransposeUnpack"| SoaM
    end
```

Sources: [include/ozz/base/maths/soa_transform.h:50-118]()

## Usage in Animation System

Transforms and matrices form the foundation of the animation system in ozz-animation.

### Animation Sampling Pipeline

```mermaid
flowchart LR
    subgraph "Animation Sampling Pipeline"
        Animation["Animation Data"]
        SamplingJob["SamplingJob"]
        LocalPose["Local Joint Poses\n(SoaTransform)"]
        LocalToModelJob["LocalToModelJob"]
        ModelPose["Model-Space Matrices\n(Float4x4)"]
        
        Animation -->|"ratio, context"| SamplingJob
        SamplingJob -->|"output"| LocalPose
        LocalPose -->|"input"| LocalToModelJob
        LocalToModelJob -->|"output"| ModelPose
    end
```

1. **Animation Sampling**: `SamplingJob` samples animation data at a specific time ratio
2. **Local Transforms**: Results are stored as `SoaTransform` objects representing local joint poses
3. **Local-to-Model**: `LocalToModelJob` converts local transforms to model-space matrices
4. **Rendering**: Model-space matrices are used for vertex transformation in rendering

Sources: [include/ozz/animation/runtime/sampling_job.h:47-91](), [src/animation/runtime/sampling_job.cc:431-453]()

### Efficient Memory Management

The library uses custom memory management for transforms:

```mermaid
flowchart TD
    subgraph "Transform Memory Management"
        Span["ozz::span (view of transform data)"]
        Alloc["Allocation strategies"]
        TransformData["Transform/Matrix data"]
        Cache["Sampling cache"]
        
        Alloc -->|"allocates"| TransformData
        TransformData -->|"viewed by"| Span
        TransformData -->|"cached by"| Cache
        Span -->|"used by"| Jobs["Animation Jobs"]
    end
```

The library uses the `span` template extensively to provide views over transform and matrix data without copying.

Sources: [include/ozz/base/span.h:36-148](), [src/animation/runtime/sampling_job.cc:546-584]()

## Performance Considerations

### Optimizing Transform Operations

- **SIMD Utilization**: Use SoA formats (SoaTransform, SoaFloat4x4) when processing multiple transforms
- **Memory Alignment**: Ensure proper alignment for SIMD operations (16-byte boundary)
- **Batch Processing**: Process transforms in batches of 4 to maximize SIMD efficiency
- **Minimize Conversions**: Avoid frequent conversions between AoS and SoA formats

### CPU Feature Detection

The library automatically detects available SIMD features at compile time and selects the most optimized implementation:

```c++
// Auto-detection of SIMD instruction sets
#if defined(__AVX2__) || defined(OZZ_SIMD_AVX2)
#include <immintrin.h>
#define OZZ_SIMD_AVX2
#define OZZ_SIMD_AVX  // avx is available if avx2 is.
#endif

// ...more feature detection logic...
```

Sources: [include/ozz/base/maths/internal/simd_math_config.h:35-87](), [src/base/maths/simd_math.cc:34-61]()

## Best Practices

1. **Use SoA Format for Multiple Objects**: When processing multiple transforms, use SoA variants for better SIMD utilization
2. **Reuse Sampling Context**: Sampling contexts store intermediate values and precomputed data to accelerate animation sampling
3. **Prefer Local Operations**: Perform operations in local space when possible, to avoid matrix inversion costs
4. **Maintain Proper Normalization**: Keep quaternions normalized to avoid drift in rotations
5. **Batch Transform Operations**: Combine multiple transform operations when possible to minimize overhead

Sources: [src/animation/runtime/sampling_job.cc:425-516]()

---

# Page: Sample Framework

# Sample Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/CMakeLists.txt
- samples/framework/imgui.h
- samples/framework/internal/imgui_impl.cc
- samples/framework/internal/imgui_impl.h
- samples/framework/internal/immediate.h
- samples/framework/internal/renderer_impl.cc
- samples/framework/internal/renderer_impl.h
- samples/framework/internal/shader.cc
- samples/framework/internal/shader.h
- samples/framework/renderer.h
- samples/framework/utils.cc
- samples/framework/utils.h
- samples/motion_blend/CMakeLists.txt
- samples/motion_extraction/sample_motion_extraction.cc
- samples/motion_playback/README.md
- samples/motion_playback/sample_motion_playback.cc

</details>



The Sample Framework is a collection of components that provide a unified infrastructure for building, visualizing, and interacting with example applications that demonstrate ozz-animation library features. It abstracts away the boilerplate code required for window management, rendering, user interface, and animation playback, allowing sample applications to focus on demonstrating specific animation techniques and features.

This page provides an overview of the Sample Framework architecture and its core components. For information about specific animation techniques shown in the samples, refer to the respective sections in the [Animation Pipeline](#2) and [Runtime Animation System](#3) pages.

## Architecture Overview

The Sample Framework consists of several interconnected components that work together to provide a complete application framework for animation demonstrations.

```mermaid
graph TD
    subgraph "Sample Framework Components"
        Application["Application Base Class"]
        Renderer["Renderer"]
        ImGuiSystem["Immediate Mode GUI"]
        Utils["Utilities"]
        
        subgraph "Rendering"
            OpenGLRenderer["OpenGL Renderer"]
            Shaders["Shader System"]
            Immediate["Immediate Mode Drawing"]
        end
        
        subgraph "Animation Utilities"
            PlaybackCtrl["Playback Controller"]
            MotionSampler["Motion Sampler"]
            ResourceLoaders["Resource Loaders"]
        end
    end
    
    Application --> Renderer
    Application --> ImGuiSystem
    Application --> Utils
    
    Renderer --> OpenGLRenderer
    OpenGLRenderer --> Shaders
    OpenGLRenderer --> Immediate
    
    Utils --> PlaybackCtrl
    Utils --> MotionSampler
    Utils --> ResourceLoaders
    
    SampleApps["Sample Applications"] --> Application
    
    CoreLib["ozz-animation Core Library"] -.-> SampleApps
    CoreLib -.-> PlaybackCtrl
    CoreLib -.-> MotionSampler
```

Sources: [samples/framework/internal/renderer_impl.h:27-370](), [samples/CMakeLists.txt:1-25](), [samples/framework/utils.h:27-195]()

## Application Base Class

At the heart of the Sample Framework is the `Application` base class, which provides the foundation for all sample applications. It handles the application lifecycle, input processing, and interaction with the rendering and GUI systems.

Sample applications derive from this base class and implement specific animation demonstrations by overriding virtual methods:

```mermaid
classDiagram
    class Application {
        <<abstract>>
        +Run(argc, argv, version, title) int
        #OnInitialize() bool
        #OnDestroy() bool
        #OnUpdate(dt, elapsed_time) bool
        #OnDisplay(renderer) bool
        #OnGui(imgui) bool
        #GetSceneBounds(bound) void
    }
    
    class SampleApplication {
        -skeleton_
        -animation_
        -locals_[]
        -models_[]
        -context_
        -controller_
        +OnInitialize() bool
        +OnUpdate(dt, elapsed_time) bool
        +OnDisplay(renderer) bool
        +OnGui(imgui) bool
    }
    
    Application <|-- SampleApplication
```

The key lifecycle methods that sample applications implement are:

| Method | Purpose |
|--------|---------|
| `OnInitialize()` | Load resources, setup animation data structures |
| `OnUpdate(dt, elapsed_time)` | Update animation state, control playback |
| `OnDisplay(renderer)` | Render the scene, character, and debug visuals |
| `OnGui(imgui)` | Handle user interface interactions |
| `GetSceneBounds(bound)` | Calculate scene boundaries for camera setup |

Sources: [samples/motion_playback/sample_motion_playback.cc:59-307](), [samples/motion_extraction/sample_motion_extraction.cc:64-402]()

## Renderer System

The `Renderer` system provides an abstraction layer over OpenGL rendering capabilities. It enables sample applications to visualize skeletons, animations, and various debugging information without having to deal with low-level graphics programming.

```mermaid
classDiagram
    class Renderer {
        <<interface>>
        +Initialize() bool
        +DrawAxes(transform) bool
        +DrawGrid(cell_count, cell_size) bool
        +DrawSkeleton(skeleton, transform, draw_joints) bool
        +DrawPosture(skeleton, matrices, transform, draw_joints) bool
        +DrawPoints(positions, sizes, colors, transform, screen_space) bool
        +DrawBoxIm(box, transform, color) bool
        +DrawSphereIm(radius, transform, color) bool
        +DrawMesh(mesh, transform, options) bool
        +DrawLines(vertices, color, transform) bool
    }
    
    class RendererImpl {
        -camera_
        -models_[2]
        -dynamic_array_bo_
        -dynamic_index_bo_
        -immediate_
        -ambient_shader
        -points_shader
        +RendererImpl(camera)
        +Initialize() bool
        +immediate_renderer() GlImmediateRenderer*
    }
    
    class Model {
        -vbo
        -mode
        -count
        -shader
    }
    
    Renderer <|.. RendererImpl
    RendererImpl o-- Model
```

The `Renderer` provides drawing functions for various primitive types that are useful for visualizing animation data:

| Function | Purpose |
|----------|---------|
| `DrawSkeleton` | Render skeleton in its rest pose |
| `DrawPosture` | Render skeleton with a specific animation pose |
| `DrawPoints` | Visualize points in 3D space |
| `DrawLines` | Draw lines for trajectories or vectors |
| `DrawMesh` | Render character meshes |
| `DrawBoxIm` | Visualize bounding boxes |

Sources: [samples/framework/renderer.h:27-214](), [samples/framework/internal/renderer_impl.h:27-370](), [samples/framework/internal/renderer_impl.cc:27-1025]()

## Immediate Mode GUI

The Sample Framework includes an immediate mode GUI system that allows sample applications to create interactive controls. This enables users to adjust animation parameters, toggle features, and control playback in real-time.

```mermaid
classDiagram
    class ImGui {
        <<interface>>
        +DoButton(label, enabled, state) bool
        +DoSlider(label, min, max, value, pow, enabled) bool
        +DoSlider2D(label, min, max, value, enabled) bool
        +DoCheckBox(label, state, enabled) bool
        +DoRadioButton(ref, label, value, enabled) bool
        +DoLabel(label, justification, single_line) void
        +DoGraph(label, min, max, mean, value_cursor, value_begin, value_end) void
    }
    
    class ImGuiImpl {
        -hot_item_
        -active_item_
        -containers_[]
        -inputs_
        -renderer_
        +BeginFrame(inputs, rect, renderer) void
        +EndFrame() void
        +FillRect(rect, radius, color) void
        +StrokeRect(rect, radius, color) void
        +Print(text, rect, layout, color) float
    }
    
    class Form {
        +Form(imgui, title, rect, open, constrain)
        +~Form()
    }
    
    class OpenClose {
        +OpenClose(imgui, title, open)
        +~OpenClose()
    }
    
    ImGui <|.. ImGuiImpl
    ImGui -- Form
    ImGui -- OpenClose
```

The GUI system provides various widget types for interactive controls:

| Widget | Purpose |
|--------|---------|
| Button | Trigger actions or toggle states |
| Slider | Adjust numeric values (float/int) |
| CheckBox | Toggle boolean settings |
| RadioButton | Select from multiple options |
| Label | Display text information |
| Graph | Visualize time-varying data |

Sources: [samples/framework/imgui.h:27-195](), [samples/framework/internal/imgui_impl.h:27-236](), [samples/framework/internal/imgui_impl.cc:27-236]()

## Utility Components

The Sample Framework includes several utility components that simplify common tasks in animation sample applications.

### PlaybackController

The `PlaybackController` manages animation playback time, speed, and looping behavior:

```mermaid
classDiagram
    class PlaybackController {
        -time_ratio_
        -previous_time_ratio_
        -playback_speed_
        -play_
        -loop_
        +set_time_ratio(time) int
        +time_ratio() float
        +previous_time_ratio() float
        +set_playback_speed(speed) void
        +playback_speed() float
        +set_loop(loop) void
        +loop() bool
        +playing() bool
        +Update(animation, dt) int
        +Reset() void
        +OnGui(animation, imgui, enabled, allow_set_time) bool
    }
```

The controller provides:
- Playback control (play/pause)
- Time tracking and manipulation
- Speed adjustment
- Looping behavior
- GUI controls for adjusting playback settings

Sources: [samples/framework/utils.h:69-132](), [samples/framework/utils.cc:54-140]()

### Resource Loading Utilities

The Sample Framework provides utility functions for loading animation resources:

| Function | Purpose |
|----------|---------|
| `LoadSkeleton` | Load skeleton data from ozz archive |
| `LoadAnimation` | Load animation data from ozz archive |
| `LoadRawAnimation` | Load raw animation data for processing |
| `LoadTrack` | Load animation tracks of various types |
| `LoadMesh` | Load character mesh data |

Sources: [samples/framework/utils.h:165-211](), [samples/framework/utils.cc:287-457]()

### Motion Utilities

The framework includes utilities for handling motion extraction and accumulation:

```mermaid
classDiagram
    class MotionTrack {
        +Float3Track position
        +QuaternionTrack rotation
    }
    
    class MotionSampler {
        +Transform previous
        +Transform current
        +Update(track, ratio, loops, delta_rotation) bool
        +Teleport(transform) void
    }
```

These utilities allow samples to demonstrate root motion techniques: extracting translation and rotation from animations and applying them to character movement.

Sources: [samples/motion_playback/sample_motion_playback.cc:67-109](), [samples/motion_extraction/sample_motion_extraction.cc:74-109]()

## Sample Application Workflow

A typical sample application workflow follows these steps:

1. **Initialization** - Load resources, setup animation data structures
   ```
   OnInitialize() {
     LoadSkeleton(skeleton_file, &skeleton_);
     LoadAnimation(animation_file, &animation_);
     
     // Allocate runtime buffers
     locals_.resize(skeleton_.num_soa_joints());
     models_.resize(skeleton_.num_joints());
     
     // Setup animation context
     context_.Resize(skeleton_.num_joints());
   }
   ```

2. **Update** - Sample animation, update transforms
   ```
   OnUpdate(float dt) {
     // Update animation time
     controller_.Update(animation_, dt);
     
     // Sample animation at current time
     SamplingJob sampling_job;
     sampling_job.animation = &animation_;
     sampling_job.context = &context_;
     sampling_job.ratio = controller_.time_ratio();
     sampling_job.output = make_span(locals_);
     sampling_job.Run();
     
     // Convert to model space
     LocalToModelJob ltm_job;
     ltm_job.skeleton = &skeleton_;
     ltm_job.input = make_span(locals_);
     ltm_job.output = make_span(models_);
     ltm_job.Run();
   }
   ```

3. **Display** - Render the animated character and debug visuals
   ```
   OnDisplay(Renderer* renderer) {
     // Draw the character
     renderer->DrawPosture(skeleton_, make_span(models_), transform_);
     
     // Draw debug information
     renderer->DrawAxes(transform_);
     renderer->DrawGrid(10, 1.0f);
   }
   ```

4. **GUI** - Provide interactive controls
   ```
   OnGui(ImGui* imgui) {
     ImGui::OpenClose oc(imgui, "Animation control", &open);
     if (open) {
       controller_.OnGui(animation_, imgui);
       imgui->DoCheckBox("Show skeleton", &show_skeleton_);
     }
   }
   ```

Sources: [samples/motion_playback/sample_motion_playback.cc:154-239](), [samples/motion_extraction/sample_motion_extraction.cc:226-346]()

## Build and Integration

Sample applications are typically built using CMake. The framework provides a common structure that makes it easy to create new samples.

The Sample Framework provides an isolated environment for each sample, with dedicated resource files and independent execution context. This allows samples to showcase specific animation techniques without interference from other components.

```mermaid
flowchart TD
    CMake["CMake Build System"]
    ozz["ozz-animation Core Library"]
    framework["Sample Framework Library"]
    samples["Sample Applications"]
    
    CMake --> ozz
    CMake --> framework
    CMake --> samples
    
    ozz --> framework
    framework --> samples
    
    subgraph "Sample Directory Structure"
        sample_dir["sample_name/"]
        sample_code["sample_name.cc"]
        sample_readme["README.md"]
        sample_media["media/"]
        sample_media_files["skeleton.ozz, animation.ozz, etc."]
    end
    
    samples --> sample_dir
    sample_dir --> sample_code
    sample_dir --> sample_readme
    sample_dir --> sample_media
    sample_media --> sample_media_files
```

Sources: [samples/CMakeLists.txt:1-25](), [samples/motion_blend/CMakeLists.txt:1-75]()

## Summary

The Sample Framework provides a comprehensive infrastructure for building animation demonstrations. By abstracting common tasks like rendering, user interface, and animation playback, it allows sample applications to focus on showcasing specific animation techniques.

Sample applications follow a consistent pattern of initialization, update, display, and user interaction, making them easy to understand and extend. The framework's modular design enables the creation of diverse examples that cover the full range of ozz-animation library features.

---

# Page: Renderer

# Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/framework/imgui.h
- samples/framework/internal/imgui_impl.cc
- samples/framework/internal/imgui_impl.h
- samples/framework/internal/immediate.h
- samples/framework/internal/renderer_impl.cc
- samples/framework/internal/renderer_impl.h
- samples/framework/internal/shader.cc
- samples/framework/internal/shader.h
- samples/framework/renderer.h

</details>



The ozz-animation library provides an OpenGL-based rendering system as part of its sample framework. This renderer is used to visualize animation data, skeletons, meshes, and other visual elements in the sample applications. The renderer is not part of the core animation runtime but serves as a visualization tool for demonstrating animation features.

This page describes the OpenGL renderer implementation used in the samples, including its architecture, rendering capabilities, shader system, and integration with OpenGL. For information about the sample applications themselves, see [Sample Applications](#6.2).

## Architecture

The renderer is built around a simple interface-implementation pattern, with `Renderer` defining the abstract interface and `RendererImpl` providing the OpenGL-based implementation.

```mermaid
classDiagram
    Renderer <|-- RendererImpl
    RendererImpl *-- GlImmediateRenderer
    RendererImpl *-- Shader
    RendererImpl *-- Camera
    Shader <|-- AmbientShader
    Shader <|-- PointsShader
    Shader <|-- BoneShader
    Shader <|-- JointShader
    Shader <|-- ImmediatePCShader
    Shader <|-- ImmediatePTCShader
    
    class Renderer {
        <<interface>>
        +bool Initialize()
        +bool DrawAxes(Float4x4)
        +bool DrawGrid(int, float)
        +bool DrawSkeleton(Skeleton, Float4x4, bool)
        +bool DrawPosture(Skeleton, span~Float4x4~, Float4x4, bool)
        +bool DrawPoints(span~float~, span~float~, span~Color~, Float4x4, bool)
        +bool DrawMesh(Mesh, Float4x4, Options)
        +bool DrawSkinnedMesh(Mesh, span~Float4x4~, Float4x4, Options)
    }
    
    class RendererImpl {
        -Camera* camera_
        -Model models_[2]
        -GLuint vertex_array_o_
        -GLuint dynamic_array_bo_
        -GLuint dynamic_index_bo_
        -GLuint checkered_texture_
        -ScratchBuffer scratch_buffer_
        +bool Initialize()
        +GlImmediateRenderer* immediate_renderer()
    }
    
    class Shader {
        -GLuint program_
        -GLuint vertex_
        -GLuint fragment_
        -vector~GLint~ uniforms_
        -vector~GLint~ attribs_
        +bool BuildFromSource(int, const char**, int, const char**)
        +bool BindUniform(const char*)
        +void Unbind()
    }
    
    class GlImmediateRenderer {
        -GLuint vbo_
        -vector~char~ buffer_
        -size_t size_
        +bool Initialize()
        +void Begin()
        +void End()
        +void PushVertex()
    }
```

Sources: [samples/framework/renderer.h:28-214](), [samples/framework/internal/renderer_impl.h:28-370](), [samples/framework/internal/shader.h:28-274](), [samples/framework/internal/immediate.h:28-174]()

## Rendering Pipeline

The rendering workflow follows a consistent pattern across different drawing functions:

```mermaid
flowchart TD
    App["Sample Application"] --> RendererMethod["Renderer::Draw* Method"]
    RendererMethod --> Implementation["RendererImpl Method"]
    Implementation --> ShaderSetup["Setup and Bind Shader"]
    Implementation --> VertexPrep["Prepare Vertex Data"]
    ShaderSetup --> ConfigUniform["Configure Uniforms"]
    ShaderSetup --> ConfigAttrib["Configure Attributes"]
    VertexPrep --> FillBuffer["Fill Vertex Buffer"]
    ConfigUniform --> DrawCall["OpenGL Draw Call"]
    ConfigAttrib --> DrawCall
    FillBuffer --> DrawCall
    DrawCall --> Unbind["Unbind Shader"]
```

Sources: [samples/framework/internal/renderer_impl.cc:153-902]()

## Rendering Capabilities

The renderer provides a rich set of methods for visualizing different types of elements. Here's how the renderer methods map to their visual output:

```mermaid
flowchart LR
    subgraph "Renderer Methods"
        direction TB
        DrawAxes["DrawAxes()"]
        DrawGrid["DrawGrid()"]
        DrawSkeleton["DrawSkeleton()"]
        DrawPosture["DrawPosture()"]
        DrawPoints["DrawPoints()"]
        DrawBox["DrawBox*()"]
        DrawSphere["DrawSphere*()"]
        DrawLines["DrawLines*()"]
        DrawMesh["DrawMesh()"]
        DrawSkinnedMesh["DrawSkinnedMesh()"]
    end
    
    subgraph "Visual Elements"
        direction TB
        Axes["Coordinate System Axes"]
        Grid["Reference Grid"]
        RestSkeleton["Skeleton in Rest Pose"]
        AnimatedSkeleton["Animated Skeleton"]
        Points["Point Primitives"]
        Boxes["Box Primitives"]
        Spheres["Sphere Primitives"]
        Lines["Line Primitives"]
        StaticMeshes["Static Meshes"]
        AnimatedMeshes["Skinned Meshes"]
    end
    
    DrawAxes --> Axes
    DrawGrid --> Grid
    DrawSkeleton --> RestSkeleton
    DrawPosture --> AnimatedSkeleton
    DrawPoints --> Points
    DrawBox --> Boxes
    DrawSphere --> Spheres
    DrawLines --> Lines
    DrawMesh --> StaticMeshes
    DrawSkinnedMesh --> AnimatedMeshes
```

Sources: [samples/framework/renderer.h:64-210](), [samples/framework/internal/renderer_impl.cc:152-1026]()

Let's examine some of the key rendering methods:

### DrawAxes

Renders coordinate system axes: X in red, Y in green, and Z in blue. The axes are rendered at the specified transformation.

```cpp
bool DrawAxes(const ozz::math::Float4x4& _transform);
```

Source: [samples/framework/internal/renderer_impl.cc:153-191]()

### DrawGrid

Renders a square grid with a specified number of cells and cell size. The grid provides a visual reference plane for the 3D scene.

```cpp
bool DrawGrid(int _cell_count, float _cell_size);
```

Source: [samples/framework/internal/renderer_impl.cc:193-255]()

### DrawSkeleton and DrawPosture

These methods visualize a skeleton's structure. `DrawSkeleton` shows the skeleton in its rest pose, while `DrawPosture` allows rendering the skeleton with an array of joint matrices representing an animated pose.

```cpp
bool DrawSkeleton(const animation::Skeleton& _skeleton,
                  const ozz::math::Float4x4& _transform,
                  bool _draw_joints = true);

bool DrawPosture(const animation::Skeleton& _skeleton,
                 ozz::span<const ozz::math::Float4x4> _matrices,
                 const ozz::math::Float4x4& _transform,
                 bool _draw_joints = true);
```

Sources: 
- DrawSkeleton: [samples/framework/internal/renderer_impl.cc:257-282]()
- DrawPosture: [samples/framework/internal/renderer_impl.cc:601-627]()

The posture rendering is implemented using two specialized models for bones and joints, initialized in `InitPostureRendering()` method:

```cpp
bool InitPostureRendering() {
    // Prepares bone mesh
    // ...
    
    // Prepares joint mesh
    // ...
}
```

Source: [samples/framework/internal/renderer_impl.cc:284-386]()

## Shader System

The renderer uses a flexible shader system built around the `Shader` base class, which provides common functionality for loading, compiling, and binding shaders. 

```mermaid
classDiagram
    Shader <|-- SkeletonShader
    Shader <|-- AmbientShader
    Shader <|-- PointsShader
    Shader <|-- ImmediatePCShader
    Shader <|-- ImmediatePTCShader
    SkeletonShader <|-- BoneShader
    SkeletonShader <|-- JointShader
    AmbientShader <|-- AmbientTexturedShader
    AmbientShader <|-- AmbientShaderInstanced
    
    class Shader {
        -GLuint program_
        -vector~GLint~ uniforms_
        -vector~GLint~ attribs_
        +bool BuildFromSource()
        +bool BindUniform()
        +bool FindAttrib()
        +void Unbind()
    }
    
    class SkeletonShader {
        +void Bind()
        +GLint joint_uniform()
        +GLint joint_instanced_attrib()
    }
    
    class AmbientShader {
        +void Bind()
        +static unique_ptr~AmbientShader~ Build()
    }
    
    class PointsShader {
        +GenericAttrib Bind()
        +static unique_ptr~PointsShader~ Build()
    }
```

Sources: [samples/framework/internal/shader.h:42-251](), [samples/framework/internal/shader.cc:42-774]()

The specialized shaders include:

1. **BoneShader**: Used for rendering skeleton bones
2. **JointShader**: Used for rendering skeleton joints
3. **AmbientShader**: For rendering objects with simple ambient lighting
4. **AmbientTexturedShader**: For rendering textured objects
5. **AmbientShaderInstanced**: For instanced rendering of objects
6. **PointsShader**: For rendering point primitives
7. **ImmediatePCShader**, **ImmediatePTCShader**: For immediate mode rendering

Each shader implements a static `Build()` method that creates and compiles the shader program, and a `Bind()` method that sets up the shader for rendering.

## Immediate Mode Rendering

The renderer implements an immediate mode rendering system for quick and easy drawing of simple primitives. This system uses the `GlImmediateRenderer` class along with template wrappers like `GlImmediatePC` (Position + Color) and `GlImmediatePTC` (Position + Texture + Color).

```mermaid
flowchart TD
    App["Sample Application"] --> Create["Create GlImmediate Object"]
    Create --> Begin["GlImmediateRenderer::Begin()"]
    Create --> Push["Push Vertices"]
    Push --> Vertex["GlImmediateRenderer::PushVertex()"]
    Create --> Destroy["Destroy GlImmediate (RAII)"]
    Destroy --> End["GlImmediateRenderer::End()"]
    Begin --> SetupVBO["Set up VBO"]
    Vertex --> AppendBuffer["Append to Buffer"]
    End --> BindShader["Bind Appropriate Shader"]
    End --> DrawVBO["Draw VBO Content"]
    BindShader --> DrawVBO
    AppendBuffer --> DrawVBO
```

Sources: [samples/framework/internal/immediate.h:28-174]()

The immediate mode system is primarily used for rendering simple geometric primitives like axes, grids, wireframe boxes, and debug elements. It provides a convenient interface with RAII (Resource Acquisition Is Initialization) support through the template wrappers.

Example usage from `DrawAxes` method:

```cpp
bool RendererImpl::DrawAxes(const ozz::math::Float4x4& _transform) {
  GlImmediatePC im(immediate_renderer(), GL_LINES, _transform);
  GlImmediatePC::Vertex v = {{0.f, 0.f, 0.f}, {0.f, 0.f, 0.f, 1.f}};

  // X axis (red)
  v.pos[0] = 0.f;
  v.pos[1] = 0.f;
  v.pos[2] = 0.f;
  v.rgba[0] = 1.f;
  v.rgba[1] = 0;
  v.rgba[2] = 0;
  im.PushVertex(v);
  v.pos[0] = 1.f;
  im.PushVertex(v);
  
  // Other axes...
  
  return true;
}
```

Source: [samples/framework/internal/renderer_impl.cc:153-191]()

## OpenGL Integration

The renderer is built on top of OpenGL (with support for various versions and extensions) and includes several mechanisms to handle cross-platform compatibility:

1. **OpenGL Extensions**: The renderer checks for and loads necessary OpenGL extensions at initialization time.
2. **Function Pointers**: For compatibility with different OpenGL implementations, the system uses function pointers for various OpenGL functions.
3. **Fallback Implementations**: For systems without advanced features (like instanced rendering), fallback implementations are provided.

```mermaid
flowchart TD
    Init["RendererImpl::Initialize()"] --> ExtCheck["Check for OpenGL Extensions"]
    ExtCheck --> PostureInit["InitPostureRendering()"]
    ExtCheck --> TextureInit["InitCheckeredTexture()"]
    ExtCheck --> BufferInit["Initialize Vertex Buffers"]
    ExtCheck --> ShaderInit["Initialize Shaders"]
    
    subgraph "OpenGL Capabilities Detection"
        GL_ARB_instanced_arrays["GL_ARB_instanced_arrays_supported"]
        GLSL_Version["GLSL Version"]
    end
    
    GL_ARB_instanced_arrays --> RenderDecision["Select Rendering Path"]
    GLSL_Version --> ShaderCompilation["Shader Compilation"]
    
    RenderDecision --> Instanced["Use Instanced Rendering"]
    RenderDecision --> Fallback["Use Per-Object Rendering"]
```

Sources: [samples/framework/internal/renderer_impl.h:206-226](), [samples/framework/internal/renderer_impl.cc:96-151]()

### OpenGL Helper Macros

The renderer uses helper macros like `GL()` to simplify OpenGL calls and provide error checking in debug builds:

```cpp
#define GL(_f)                                                     \
  do {                                                             \
    gl##_f;                                                        \
    GLenum gl_err = glGetError();                                  \
    if (gl_err != 0) {                                             \
      ozz::log::Err() << "GL error 0x" << std::hex << gl_err       \
                      << " returned from 'gl" << #_f << std::endl; \
    }                                                              \
    assert(gl_err == GL_NO_ERROR);                                 \
  } while (void(0), 0)
```

Source: [samples/framework/internal/renderer_impl.h:70-85]()

## Sample Framework Integration

The renderer is integrated with other parts of the sample framework, including:

1. **Camera**: For providing view and projection matrices
2. **ImGui**: For rendering UI elements
3. **Mesh**: For rendering static and skinned meshes

```mermaid
flowchart TD
    SampleApp["Sample Application"] --> Renderer["Renderer"]
    SampleApp --> Camera["Camera"]
    SampleApp --> ImGui["ImGui"]
    
    Camera --> Renderer
    Renderer --> DrawSkeleton["DrawSkeleton()"]
    Renderer --> DrawMesh["DrawMesh()"]
    Renderer --> DrawSkinnedMesh["DrawSkinnedMesh()"]
    
    ImGui --> ImmediatePC["GlImmediatePC"]
    ImmediatePC --> Renderer
```

Sources: [samples/framework/internal/renderer_impl.cc:70-71](), [samples/framework/internal/imgui_impl.cc:119-195]()

## Conclusion

The renderer component of the ozz-animation sample framework provides a flexible and powerful system for visualizing animation data and related 3D elements. It handles everything from simple primitives like points and lines to complex animated skeletons and skinned meshes. Its architecture is modular and extensible, allowing for different rendering techniques and fallbacks for different hardware capabilities.

The renderer is primarily designed for use in sample applications and is not intended to be a production-quality rendering engine. Its main purpose is to demonstrate the animation features of the ozz-animation library.

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/additive/sample_additive.cc
- samples/attach/sample_attach.cc
- samples/baked/sample_baked.cc
- samples/blend/sample_blend.cc
- samples/foot_ik/sample_foot_ik.cc
- samples/framework/application.cc
- samples/framework/application.h
- samples/look_at/sample_look_at.cc
- samples/millipede/sample_millipede.cc
- samples/multithread/sample_multithread.cc
- samples/optimize/sample_optimize.cc
- samples/partial_blend/sample_partial_blend.cc
- samples/playback/sample_playback.cc
- samples/two_bone_ik/sample_two_bone_ik.cc
- samples/user_channel/sample_user_channel.cc

</details>



This page describes the sample applications included in the ozz-animation library. These applications serve as practical demonstrations of how to use the library's various features in real-world scenarios. Each sample focuses on a specific animation technique or feature, providing a working implementation that developers can learn from.

For information about the underlying renderer used by samples, see [Renderer](#6.1). For details about utility functions used across samples, see [Utility Functions](#6.3).

## Sample Application Framework Overview

All sample applications in ozz-animation derive from the common `Application` base class, which provides a unified framework for window management, rendering, input handling, and GUI interaction. This allows the samples to focus on demonstrating animation techniques rather than boilerplate code.

```mermaid
classDiagram
    class Application {
        +Run(argc, argv, version, title) int
        #OnInitialize() bool
        #OnUpdate(dt, time) bool
        #OnDisplay(renderer) bool
        #OnGui(im_gui) bool
        #GetSceneBounds(bound) void
        -Loop() bool
        -Idle(first_frame) bool
        -Display() bool
        -Gui() bool
    }
    
    class SampleApplication {
        #skeleton_ Skeleton
        #animation_ Animation
        #controller_ PlaybackController
        #context_ SamplingJob::Context
        #locals_ vector~SoaTransform~
        #models_ vector~Float4x4~
        #OnInitialize() bool
        #OnUpdate(dt, time) bool
        #OnDisplay(renderer) bool
        #OnGui(im_gui) bool
        #GetSceneBounds(bound) void
    }
    
    Application <|-- SampleApplication
    SampleApplication <|-- TwoBoneIKSample
    SampleApplication <|-- FootIKSample
    SampleApplication <|-- BlendSample
    SampleApplication <|-- UserChannelSample
    SampleApplication <|-- MultithreadSample
    SampleApplication <|-- OptimizeSample
```

Sources: [samples/framework/application.h:59-246](), [samples/framework/application.cc:92-142]()

## Application Lifecycle

Each sample application follows a standard lifecycle managed by the base Application class:

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as SampleApplication
    participant AppBase as Application
    participant Animation as Animation System
    participant Renderer
    participant ImGui
    
    Main->>App: Run(_argc, _argv, version, title)
    App->>AppBase: Run(_argc, _argv, version, title)
    AppBase->>AppBase: InitializeGLFW
    AppBase->>App: OnInitialize()
    activate App
        App->>Animation: Load skeleton/animation
        App->>App: Allocate runtime buffers
    deactivate App
    
    AppBase->>AppBase: Loop()
    
    loop Until exit or error
        AppBase->>AppBase: OneLoop()
        AppBase->>App: OnUpdate(dt, time)
        activate App
            App->>Animation: Update controller
            App->>Animation: SamplingJob.Run()
            App->>Animation: LocalToModelJob.Run()
        deactivate App
        
        AppBase->>AppBase: Display()
        AppBase->>App: OnDisplay(renderer)
        activate App
            App->>Renderer: DrawPosture(skeleton, models)
        deactivate App
        
        AppBase->>AppBase: Gui()
        AppBase->>App: OnGui(im_gui)
        activate App
            App->>ImGui: Display controls
        deactivate App
    end
    
    AppBase->>App: OnDestroy()
    AppBase->>Main: Return success/failure
```

Sources: [samples/framework/application.cc:122-142](), [samples/framework/application.cc:255-341]()

## Common Sample Application Structure

Although each sample demonstrates different features, they share a common implementation structure:

```mermaid
graph TB
    subgraph "Sample Application Common Structure"
        Init["OnInitialize()"]
        Update["OnUpdate(dt, time)"]
        Display["OnDisplay(renderer)"]
        GUI["OnGui(im_gui)"]
        
        Init -->|1. Load data| Data
        Init -->|2. Create| Runtime
        
        subgraph "Data Resources"
            Data["Load skeleton/animation/mesh"]
        end
        
        subgraph "Runtime Structures"
            Runtime["Allocate runtime buffers"]
            Skeleton["skeleton_: Skeleton"]
            Animation["animation_: Animation"]
            Locals["locals_: vector<SoaTransform>"]
            Models["models_: vector<Float4x4>"]
            Context["context_: SamplingJob::Context"]
            Controller["controller_: PlaybackController"]
        end
        
        Update -->|1. Update time| Controller
        Update -->|2. Sample animation| Sampling
        Update -->|3. Transform to model space| LTM
        Update -->|4. Feature-specific processing| Feature
        
        subgraph "Animation Pipeline"
            Sampling["SamplingJob"]
            LTM["LocalToModelJob"]
            Feature["Feature-specific processing"]
        end
        
        Display -->|"Draw skeleton/mesh"| Rendering
        Display -->|"Draw feature-specific elements"| FeatureViz
        
        subgraph "Visualization"
            Rendering["DrawPosture()"]
            FeatureViz["Feature-specific visualization"]
        end
        
        GUI -->|"Animation playback controls"| PlaybackUI
        GUI -->|"Feature-specific parameters"| FeatureUI
        
        subgraph "User Interface"
            PlaybackUI["Playback controls"]
            FeatureUI["Feature parameters"]
        end
    end
```

Sources: [samples/playback/sample_playback.cc:52-156](), [samples/two_bone_ik/sample_two_bone_ik.cc:50-404](), [samples/foot_ik/sample_foot_ik.cc:99-770]()

## Key Components of Sample Applications

### Initialization (OnInitialize)

The `OnInitialize` method typically performs the following tasks:

1. Load the skeleton: `LoadSkeleton(OPTIONS_skeleton, &skeleton_)`
2. Load animation(s): `LoadAnimation(OPTIONS_animation, &animation_)`
3. Allocate runtime buffers:
   - Local transforms: `locals_.resize(skeleton_.num_soa_joints())`
   - Model matrices: `models_.resize(skeleton_.num_joints())`
4. Create a sampling context: `context_.Resize(num_joints)`
5. Setup sample-specific resources and parameters

Example from the Playback sample:

```
bool OnInitialize() {
    // Reading skeleton.
    if (!ozz::sample::LoadSkeleton(OPTIONS_skeleton, &skeleton_)) {
      return false;
    }

    // Reading animation.
    if (!ozz::sample::LoadAnimation(OPTIONS_animation, &animation_)) {
      return false;
    }

    // Allocates runtime buffers.
    const int num_soa_joints = skeleton_.num_soa_joints();
    locals_.resize(num_soa_joints);
    const int num_joints = skeleton_.num_joints();
    models_.resize(num_joints);

    // Allocates a context that matches animation requirements.
    context_.Resize(num_joints);

    return true;
}
```

Sources: [samples/playback/sample_playback.cc:86-112](), [samples/two_bone_ik/sample_two_bone_ik.cc:200-237](), [samples/foot_ik/sample_foot_ik.cc:521-573]()

### Update Loop (OnUpdate)

The `OnUpdate` method handles animation sampling and processing:

1. Update animation time: `controller_.Update(animation_, _dt)`
2. Sample animation to get local transforms:
   ```
   SamplingJob sampling_job;
   sampling_job.animation = &animation_;
   sampling_job.context = &context_;
   sampling_job.ratio = controller_.time_ratio();
   sampling_job.output = locals_;
   sampling_job.Run();
   ```
3. Convert from local to model space:
   ```
   LocalToModelJob ltm_job;
   ltm_job.skeleton = &skeleton_;
   ltm_job.input = locals_;
   ltm_job.output = models_;
   ltm_job.Run();
   ```
4. Apply sample-specific processing (IK, blending, etc.)

Sources: [samples/playback/sample_playback.cc:54-79](), [samples/two_bone_ik/sample_two_bone_ik.cc:116-148](), [samples/blend/sample_blend.cc:66-135]()

### Display (OnDisplay)

The `OnDisplay` method renders the skeleton and any sample-specific visualizations:

1. Render the skeleton: `_renderer->DrawPosture(skeleton_, models_, transform)`
2. Render sample-specific elements (targets, debug visualization, etc.)

Sources: [samples/playback/sample_playback.cc:81-84](), [samples/two_bone_ik/sample_two_bone_ik.cc:150-198](), [samples/foot_ik/sample_foot_ik.cc:427-519]()

### GUI (OnGui)

The `OnGui` method creates the user interface controls:

1. Animation playback controls: `controller_.OnGui(animation_, _im_gui)`
2. Sample-specific parameters (sliders, checkboxes, etc.)

Sources: [samples/playback/sample_playback.cc:114-124](), [samples/two_bone_ik/sample_two_bone_ik.cc:239-335](), [samples/blend/sample_blend.cc:234-266]()

## Sample Application Categories

The sample applications can be grouped into several categories based on their functionality:

```mermaid
graph TD
    subgraph "Sample Applications"
        BasicPlayback["Basic Animation Playback"]
        Blending["Animation Blending"]
        IK["Inverse Kinematics"]
        Events["Animation Events"]
        Performance["Performance Optimization"]
        Advanced["Advanced Techniques"]
    end
    
    subgraph "Basic Playback"
        Playback["Playback Sample
        - Basic skeleton/animation loading
        - Animation playback controls"]
        Attach["Attach Sample
        - Attaching objects to joints"]
        Baked["Baked Sample 
        - Baked rigid bodies
        - Camera following"]
    end
    
    subgraph "Animation Blending"
        Blend["Blend Sample
        - Blending multiple animations
        - Adjustable weights"]
        Additive["Additive Sample
        - Additive animation blending"]
        PartialBlend["Partial Blend Sample
        - Per-joint weighted blending"]
    end
    
    subgraph "Inverse Kinematics"
        TwoBoneIK["Two Bone IK Sample
        - Two-bone IK chain
        - Target following"]
        FootIK["Foot IK Sample
        - Foot placement on terrain
        - Multiple IK chains"]
        LookAt["Look At Sample
        - Aim constraint
        - Head/spine chain following"]
    end
    
    subgraph "Animation Events"
        UserChannel["User Channel Sample
        - Animation event tracks
        - Event triggering"]
    end
    
    subgraph "Performance Optimization"
        Optimize["Optimize Sample
        - Animation optimization
        - Error visualization"]
        Multithread["Multithread Sample 
        - Parallel animation processing
        - Performance scaling"]
    end
    
    subgraph "Advanced Techniques"
        Millipede["Millipede Sample
        - Procedural animation
        - Runtime skeleton building"]
    end
    
    BasicPlayback --> Playback
    BasicPlayback --> Attach
    BasicPlayback --> Baked
    
    Blending --> Blend
    Blending --> Additive
    Blending --> PartialBlend
    
    IK --> TwoBoneIK
    IK --> FootIK
    IK --> LookAt
    
    Events --> UserChannel
    
    Performance --> Optimize
    Performance --> Multithread
    
    Advanced --> Millipede
```

Sources: [samples/playback/sample_playback.cc:1-157](), [samples/two_bone_ik/sample_two_bone_ik.cc:1-406](), [samples/foot_ik/sample_foot_ik.cc:1-776](), [samples/blend/sample_blend.cc:1-322](), [samples/user_channel/sample_user_channel.cc:1-372](), [samples/multithread/sample_multithread.cc:1-387](), [samples/optimize/sample_optimize.cc:1-153]()

## Playback Controller

Most samples use the `PlaybackController` utility class to manage animation playback:

```mermaid
classDiagram
    class PlaybackController {
        -time_ratio_ float
        -playback_speed_ float
        -play_ bool
        -loop_ bool
        +set_time_ratio(ratio)
        +time_ratio() float
        +set_playback_speed(speed)
        +playback_speed() float
        +Reset()
        +Update(animation, dt)
        +OnGui(animation, im_gui, expanded)
    }
    
    PlaybackController "1" -- "1" SampleApplication : used by
```

The controller manages:
- Playback state (playing/paused)
- Looping behavior
- Playback speed
- Current animation time
- UI controls for animation playback

Sources: [samples/playback/sample_playback.cc:134](), [samples/two_bone_ik/sample_two_bone_ik.cc:116-120](), [samples/blend/sample_blend.cc:244-269]()

## Common Animation Processing Pipeline

Most samples follow a standard animation processing pipeline:

```mermaid
flowchart LR
    subgraph "Animation Pipeline"
        direction LR
        Animation["Animation"] --> |Input| Sampling["SamplingJob"]
        Context["SamplingContext"] --> |Context| Sampling
        Controller["PlaybackController"] --> |time_ratio| Sampling
        Sampling --> |Output| LocalTransforms["Local Transforms"]
        
        LocalTransforms --> |Input| LTM["LocalToModelJob"]
        Skeleton["Skeleton"] --> |Input| LTM
        LTM --> |Output| ModelMatrices["Model Matrices"]
        
        ModelMatrices --> |Input| DrawPosture["DrawPosture()"]
    end
```

The processing may include additional sample-specific steps like:
- Blending multiple animations (`BlendingJob`)
- Applying inverse kinematics (`IKTwoBoneJob`, `IKAimJob`)
- Track sampling (`TrackSamplingJob`)
- Character-specific transformations

Sources: [samples/playback/sample_playback.cc:54-79](), [samples/two_bone_ik/sample_two_bone_ik.cc:116-148](), [samples/foot_ik/sample_foot_ik.cc:102-137]()

## Command-line Options

Sample applications support common command-line options for loading resources:

- `--skeleton`: Path to the skeleton file (ozz archive format)
- `--animation`: Path to the animation file (ozz archive format)
- Additional sample-specific options (e.g., mesh files, track files)

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:45-48](), [samples/foot_ik/sample_foot_ik.cc:50-68](), [samples/user_channel/sample_user_channel.cc:53-65]()

## Sample Entry Points

Each sample has a similar entry point pattern:

```cpp
int main(int _argc, const char** _argv) {
  const char* title = "Ozz-animation sample: Sample Name";
  return SampleApplication().Run(_argc, _argv, "1.0", title);
}
```

This creates an instance of the sample application, sets the window title, and calls the `Run` method from the base `Application` class.

Sources: [samples/playback/sample_playback.cc:152-156](), [samples/two_bone_ik/sample_two_bone_ik.cc:402-405](), [samples/foot_ik/sample_foot_ik.cc:772-775]()

## Common User Interface Elements

Most samples provide UI controls for:

1. **Animation Playback Controls**:
   - Play/pause toggle
   - Loop toggle
   - Playback speed
   - Animation timeline slider

2. **Sample-Specific Parameters**:
   - Weight sliders for blending
   - Target positions for IK
   - Joint selection
   - Visualization options

3. **Performance Monitoring**:
   - FPS counter
   - Update/render time graphs

Sources: [samples/two_bone_ik/sample_two_bone_ik.cc:239-335](), [samples/foot_ik/sample_foot_ik.cc:592-674](), [samples/blend/sample_blend.cc:234-266]()

## Conclusion

The sample applications provide practical examples for using ozz-animation's features. Each sample is self-contained and demonstrates a specific aspect of the library. By examining these samples, developers can learn how to implement various animation techniques using the library in their own applications.

For details on the renderer used by the samples, see [Renderer](#6.1). For information about common utility functions used across samples, see [Utility Functions](#6.3).

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/CMakeLists.txt
- samples/framework/utils.cc
- samples/framework/utils.h
- samples/motion_blend/CMakeLists.txt
- samples/motion_extraction/sample_motion_extraction.cc
- samples/motion_playback/README.md
- samples/motion_playback/sample_motion_playback.cc

</details>



This page documents the common utility functions and classes provided by the ozz-animation library, primarily within the sample framework. These utilities simplify common tasks when working with animations, such as playback control, asset loading, geometry calculations, and performance measurement. These utilities are not part of the core animation runtime, but rather helper functions to streamline working with the library in sample applications.

For information about the math utilities, see [Math Library](#5) and [SIMD Math](#5.1).

## Overview

The utility functions in ozz-animation can be categorized into several groups:

```mermaid
graph TD
    subgraph "Utility Functions"
        PlaybackControl["Playback Control Utilities"]
        AssetLoading["Asset Loading Utilities"]
        Geometry["Geometry Utilities"]
        Transformation["Transformation Utilities"]
        Performance["Performance Utilities"]
        Motion["Motion Utilities"]
    end
    
    PlaybackControl --> |"Manages animation time"| AnimSample[/"Sample Applications"/]
    AssetLoading --> |"Loads assets from files"| AnimSample
    Geometry --> |"Computes spatial information"| AnimSample
    Transformation --> |"Modifies transforms"| AnimSample
    Performance --> |"Measures execution time"| AnimSample
    Motion --> |"Handles root motion"| AnimSample
    
    subgraph "Core Library"
        AnimRuntime["Animation Runtime"]
        IK["Inverse Kinematics"]
    end
    
    AssetLoading --> AnimRuntime
    PlaybackControl --> AnimRuntime
```

Sources: [samples/framework/utils.h:28-245](), [samples/framework/utils.cc:28-593]()

## Playback Control

### PlaybackController

The `PlaybackController` is a utility class that helps manage animation playback time. It handles time progression, playback speed, play/pause state, and loop modes. Time is stored internally as a ratio in the unit interval [0,1], which is compatible with the ozz runtime animation sampling jobs.

```mermaid
classDiagram
    class PlaybackController {
        -float time_ratio_
        -float previous_time_ratio_
        -float playback_speed_
        -bool play_
        -bool loop_
        +PlaybackController()
        +int set_time_ratio(float)
        +float time_ratio()
        +float previous_time_ratio()
        +void set_playback_speed(float)
        +float playback_speed()
        +void set_loop(bool)
        +bool loop()
        +bool playing()
        +int Update(Animation&, float dt)
        +void Reset()
        +bool OnGui(Animation&, ImGui*, bool, bool)
    }
```

Key features:
- Maintains current time as a ratio [0,1]
- Controls playback speed (can be negative for reverse playback)
- Supports looping animations
- Play/pause control
- Includes GUI integration with ImGui

Example usage in the Motion Playback sample:

```cpp
// Updates current animation time
int loops = controller_.Update(animation_, _dt);

// Use time ratio to sample animation
sampling_job.ratio = controller_.time_ratio();
```

Sources: [samples/framework/utils.h:63-132](), [samples/framework/utils.cc:54-140](), [samples/motion_playback/sample_motion_playback.cc:62-66]()

## Asset Loading Utilities

The asset loading utilities provide functions to load various ozz-animation data structures from archive files:

| Function | Description |
|----------|-------------|
| `LoadSkeleton` | Loads a `Skeleton` from an ozz archive file |
| `LoadAnimation` | Loads an `Animation` from an ozz archive file |
| `LoadRawAnimation` | Loads a `RawAnimation` from an ozz archive file |
| `LoadTrack` | Loads various track types (Float, Float2, Float3, Float4, Quaternion) |
| `LoadMesh` | Loads a `Mesh` from an ozz archive file |
| `LoadMeshes` | Loads multiple `Mesh` objects from an ozz archive file |

These functions handle file opening, archive validation, data loading, and error reporting. They use the `ozz::io::IArchive` class for deserialization.

```mermaid
graph TD
    subgraph "Asset Loading Utilities"
        LS["LoadSkeleton()"]
        LA["LoadAnimation()"]
        LRA["LoadRawAnimation()"]
        LT["LoadTrack()"]
        LM["LoadMesh()"]
        LMS["LoadMeshes()"]
    end
    
    File["ozz archive file"] --> IArch["ozz::io::IArchive"]
    IArch --> LS
    IArch --> LA
    IArch --> LRA
    IArch --> LT
    IArch --> LM
    IArch --> LMS
    
    LS --> Skel["ozz::animation::Skeleton"]
    LA --> Anim["ozz::animation::Animation"]
    LRA --> RawAnim["ozz::animation::offline::RawAnimation"]
    LT --> Track["ozz::animation::*Track"]
    LM --> Mesh["ozz::sample::Mesh"]
    LMS --> Meshes["ozz::vector<ozz::sample::Mesh>"]
```

Example usage:

```cpp
// Loading skeleton
ozz::animation::Skeleton skeleton;
if (!ozz::sample::LoadSkeleton("media/skeleton.ozz", &skeleton)) {
    return false;
}

// Loading animation
ozz::animation::Animation animation;
if (!ozz::sample::LoadAnimation("media/animation.ozz", &animation)) {
    return false;
}
```

Each loading function:
1. Opens the specified file
2. Creates an `IArchive` to deserialize the file
3. Validates the file contains the expected data type
4. Loads the data into the provided output parameter
5. Returns true if successful, false otherwise

Sources: [samples/framework/utils.h:165-211](), [samples/framework/utils.cc:287-457](), [samples/motion_playback/sample_motion_playback.cc:154-173]()

## Geometry Utilities

The geometry utilities help with spatial calculations related to skeletons, postures, and meshes.

### Bounding Box Computation

Two key functions for computing bounding boxes:

1. `ComputeSkeletonBounds`: Calculates the bounding box of a skeleton in model space
2. `ComputePostureBounds`: Calculates the bounding box of a set of model-space matrices

```cpp
void ComputeSkeletonBounds(const animation::Skeleton& _skeleton,
                          const ozz::math::Float4x4& _transform,
                          math::Box* _bound);

void ComputePostureBounds(ozz::span<const ozz::math::Float4x4> _models,
                         const ozz::math::Float4x4& _transform,
                         math::Box* _bound);
```

### Ray-Mesh Intersection

Functions for ray-mesh intersection tests:

1. `RayIntersectsMesh`: Tests intersection between a ray and a single mesh
2. `RayIntersectsMeshes`: Tests intersection between a ray and multiple meshes

```cpp
bool RayIntersectsMesh(const math::Float3& _ray_origin,
                      const math::Float3& _ray_direction,
                      const sample::Mesh& _mesh,
                      math::Float3* _intersect,
                      math::Float3* _normal);
```

These functions use the Möller-Trumbore intersection algorithm to determine if and where a ray intersects with mesh triangles.

Sources: [samples/framework/utils.h:134-145](), [samples/framework/utils.h:213-229](), [samples/framework/utils.cc:208-582]()

## Transformation Utilities

### MultiplySoATransformQuaternion

This utility function allows multiplying a single quaternion at a specific index in a SoA (Structure of Arrays) transform range:

```cpp
void MultiplySoATransformQuaternion(
    int _index, 
    const ozz::math::SimdQuaternion& _quat,
    const ozz::span<ozz::math::SoaTransform>& _transforms);
```

This is useful when you need to apply a correction rotation to a specific joint while maintaining the SoA data layout.

### RawSkeletonEditor

The `RawSkeletonEditor` class facilitates editing of skeleton poses in the sample applications:

```mermaid
classDiagram
    class RawSkeletonEditor {
        -vector~bool~ open_close_states
        +bool OnGui(RawSkeleton*, ImGui*)
    }
```

This editor provides an ImGui-based interface for modifying joint transformations (translation, rotation, scale) in a raw skeleton. It maintains open/close states for each joint from one frame to the next.

Sources: [samples/framework/utils.h:147-163](), [samples/framework/utils.cc:142-205](), [samples/framework/utils.cc:269-285]()

## Performance Utilities

### ProfileFctLog

`ProfileFctLog` is a RAII (Resource Acquisition Is Initialization) performance profiler that measures and logs the execution time of code blocks:

```mermaid
classDiagram
    class ProfileFctLog {
        -const char* name_
        -clock::time_point begin_
        +ProfileFctLog(const char*)
        +~ProfileFctLog()
    }
```

Usage example:

```cpp
{
  ProfileFctLog profile{"Skeleton loading time"};
  archive >> *_skeleton;
}
// Outputs: "Skeleton loading time: XXms"
```

When the `ProfileFctLog` object is destroyed at the end of its scope, it calculates the elapsed time and logs it to the console using `ozz::log::Out()`.

Sources: [samples/framework/utils.h:232-242](), [samples/framework/utils.cc:584-590]()

## Motion Utilities

Utilities for handling root motion exist in the `framework/motion_utils.h` file (not shown in the provided code) but are used extensively in the motion-related samples.

### MotionSampler

Based on the motion playback sample, `MotionSampler` appears to be a utility that helps with sampling motion tracks and accumulating position/rotation over time:

```cpp
// Updates motion accumulator
motion_sampler_.Update(motion_track_, controller_.time_ratio(), loops, rotation);

// Gets current transform
const auto& transform = motion_sampler_.current;
```

The motion sampler handles:
- Sampling motion tracks at specific time ratios
- Accumulating motion across animation loops
- Applying external rotations to motion paths
- Teleporting to specific poses

Sources: [samples/motion_playback/sample_motion_playback.cc:70-85](), [samples/motion_playback/sample_motion_playback.cc:209-211]()

### Motion Track Drawing

The samples include a utility for visualizing motion tracks:

```cpp
// Draw motion tracks
success &= ozz::sample::DrawMotion(_renderer, motion_track_, 0.f, at, 1.f, step, transform_);
```

This function renders motion paths, showing the trajectory of the character in the scene.

Sources: [samples/motion_extraction/sample_motion_extraction.cc:152-157](), [samples/motion_playback/sample_motion_playback.cc:140-143]()

## Usage in Sample Applications

The utility functions are extensively used across the sample applications to demonstrate different aspects of the ozz-animation library. Key usage patterns include:

1. **Asset Loading**: Every sample starts by loading skeletons, animations, and other assets using the loading utilities.

2. **Playback Control**: The `PlaybackController` is used to manage animation time, providing play/pause controls, looping, and speed adjustment.

3. **Scene Management**: Geometry utilities help calculate bounding boxes for camera framing and perform ray-casting for interaction.

4. **Motion Handling**: Motion utilities help with root motion extraction, accumulation, and visualization.

5. **Performance Measurement**: The `ProfileFctLog` is used to measure loading times and other performance-critical operations.

```mermaid
graph TD
    subgraph "Sample Application Flow"
        Init["Initialize()"]
        Update["Update()"]
        Display["Display()"]
        GUI["GUI()"]
    end
    
    Init --> |"LoadSkeleton()"| Skeleton
    Init --> |"LoadAnimation()"| Animation
    Init --> |"LoadTrack()"| Tracks
    
    Update --> |"controller_.Update()"| PlaybackCtrl["PlaybackController"]
    PlaybackCtrl --> |"time_ratio()"| Sampling["SamplingJob"]
    
    Update --> |"ComputePostureBounds()"| Bounds["Bounding Box"]
    
    Display --> Renderer["Renderer"]
    Bounds --> Renderer
    
    GUI --> |"controller_.OnGui()"| PlaybackGUI["Playback Controls"]
```

Sources: [samples/motion_playback/sample_motion_playback.cc:1-307](), [samples/motion_extraction/sample_motion_extraction.cc:1-402]()

## Summary

The utility functions provided by the ozz-animation sample framework streamline common tasks when working with the animation system. They handle routine operations like asset loading, playback control, and geometry calculations, allowing sample applications to focus on demonstrating specific animation features.

These utilities showcase best practices for working with the ozz-animation library and can serve as reference implementations when integrating the library into your own applications.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/animation/offline/animation_optimizer.cc
- src/animation/offline/decimate.h
- src/animation/offline/track_builder.cc
- src/animation/offline/track_optimizer.cc
- src/animation/runtime/track_sampling_job.cc
- test/animation/offline/track_optimizer_tests.cc
- test/animation/runtime/track_sampling_job_tests.cc

</details>



The ozz-animation library places a strong emphasis on runtime performance. This page documents the optimization techniques used throughout the library to reduce memory usage and CPU time while maintaining animation quality. For information about using multiple threads to improve performance, see [Multithreaded Animation](#7.1).

## Optimization Principles

Ozz-animation employs several key strategies to optimize animation data:

1. **Keyframe Reduction**: Eliminate redundant keyframes that can be accurately reconstructed through interpolation
2. **Hierarchical Optimization**: Consider skeletal hierarchy when optimizing (parent transformations affect child joints)
3. **Error-Based Decimation**: Use configurable error tolerances to control the quality vs size tradeoff
4. **Value-Type Specific Handling**: Apply optimizations appropriate to the data type (float, quaternion, etc.)

```mermaid
flowchart TD
    subgraph "Animation Pipeline"
        Raw[Raw Animation Data] --> Optimizer[Animation Optimizer]
        Optimizer --> Optimized[Optimized Animation]
        RawTrack[Raw Track Data] --> TrackOpt[Track Optimizer]
        TrackOpt --> OptTrack[Optimized Track]
    end
    
    subgraph "Optimization Parameters"
        Tolerance[Error Tolerance]
        Hierarchy[Joint Hierarchy]
        CustomSettings[Per-Joint Settings]
    end
    
    Tolerance --> Optimizer
    Tolerance --> TrackOpt
    Hierarchy --> Optimizer
    CustomSettings --> Optimizer
```

Sources: [src/animation/offline/animation_optimizer.cc:246-309](), [src/animation/offline/track_optimizer.cc:27-126]()

## Animation Optimizer

The `AnimationOptimizer` class is the primary tool for reducing animation data size while preserving visual quality. It works by analyzing joint motions within their hierarchical context and removing keyframes that can be reconstructed through interpolation within a specified error tolerance.

### How It Works

The optimizer evaluates each joint's animation data in the context of the full skeleton hierarchy:

1. Computes a hierarchical scale factor (accumulated parent scales)
2. Calculates joint length (maximum of child hierarchies)
3. Applies joint-specific tolerance settings if specified
4. Separately optimizes translation, rotation, and scale tracks

```mermaid
classDiagram
    class AnimationOptimizer {
        +Setting setting
        +JointsSetting joints_setting_override
        +bool operator()(const RawAnimation&, const Skeleton&, RawAnimation*)
    }
    
    class Setting {
        +float distance
        +float tolerance
    }
    
    class HierarchyBuilder {
        -specs: vector~Spec~
        -animation: RawAnimation*
        -optimizer: AnimationOptimizer*
        +ComputeScaleForward()
        +ComputeLengthBackward()
    }
    
    class Adapter {
        +bool Decimable()
        +Key Lerp()
        +float Distance()
    }
    
    AnimationOptimizer -- Setting : contains
    AnimationOptimizer --> HierarchyBuilder : uses
    HierarchyBuilder --> Adapter : uses
```

Sources: [src/animation/offline/animation_optimizer.cc:62-247]()

### Hierarchical Impact

A key insight in animation optimization is that transformations higher in the skeleton hierarchy have greater visual impact than those of leaf joints. The `HierarchyBuilder` class computes:

1. The hierarchical scale for each joint (scales accumulate down the hierarchy)
2. The effective length of each joint's subtree (maximum path length to leaves)
3. The minimum tolerance across child joints

This information helps the optimizer make better decisions about which keyframes to retain.

Sources: [src/animation/offline/animation_optimizer.cc:63-162]()

### Optimization Process

For each joint, the optimizer:

1. Applies the appropriate adapter for the transformation type (position, rotation, scale)
2. Decimates keyframes using the Ramer-Douglas-Peucker algorithm
3. Sets the optimized keyframes in the output animation

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Optimizer as AnimationOptimizer
    participant HBuilder as HierarchyBuilder
    participant Decimator as Decimate Algorithm
    
    App->>Optimizer: operator()(input, skeleton, output)
    Optimizer->>HBuilder: Compute hierarchy specs
    HBuilder->>HBuilder: ComputeScaleForward()
    HBuilder->>HBuilder: ComputeLengthBackward()
    HBuilder-->>Optimizer: Return hierarchy specs
    
    loop For each joint
        Optimizer->>Decimator: Decimate translations
        Optimizer->>Decimator: Decimate rotations
        Optimizer->>Decimator: Decimate scales
    end
    
    Optimizer-->>App: Return optimized animation
```

Sources: [src/animation/offline/animation_optimizer.cc:250-309](), [src/animation/offline/decimate.h:44-143]()

## Track Optimization

Similar to animation optimization, track optimization reduces the number of keyframes in user tracks (float, float2, float3, float4, quaternion) while preserving the specified level of accuracy.

### Track Optimizer Implementation

The `TrackOptimizer` uses a unified approach through template specialization to handle different track types:

```mermaid
classDiagram
    class TrackOptimizer {
        +float tolerance
        +bool operator()(const RawFloatTrack&, RawFloatTrack*)
        +bool operator()(const RawFloat2Track&, RawFloat2Track*)
        +bool operator()(const RawFloat3Track&, RawFloat3Track*)
        +bool operator()(const RawFloat4Track&, RawFloat4Track*)
        +bool operator()(const RawQuaternionTrack&, RawQuaternionTrack*)
    }
    
    class Adapter~T~ {
        +bool Decimable(const Keyframe&)
        +Keyframe Lerp(const Keyframe&, const Keyframe&, const Keyframe&)
        +float Distance(const Value&, const Value&)
    }
    
    TrackOptimizer --> Adapter : uses
```

Sources: [src/animation/offline/track_optimizer.cc:28-126]()

### Type-Specific Handling

The track optimizer handles each value type differently, especially quaternions which require special treatment:

- **Float/Vector Values**: Optimize based on direct Euclidean distance
- **Quaternions**: Use angular distance metric and handle quaternion normalization
- **Step Interpolation**: Preserves exact keyframes for step interpolation

The quaternion optimization uses the cosine of half the angle between orientations to determine if keyframes can be removed, which correctly measures rotation distance.

Sources: [src/animation/offline/track_optimizer.cc:107-126](), [test/animation/offline/track_optimizer_tests.cc:421-468]()

## Decimation Algorithm

At the core of both animation and track optimization is the `Decimate` algorithm, which is an adaptation of the Ramer-Douglas-Peucker line simplification algorithm for animation curves.

### Algorithm Overview

```mermaid
flowchart TD
    Start["Start with first and last keyframes"] --> Stack["Push segment (first, last) to stack"]
    Stack --> Loop["While stack not empty"]
    Loop --> Pop["Pop segment (A, B)"]
    Pop --> FindMax["Find keyframe C between A and B\nwith max error from AB line"]
    FindMax --> Check{"Error > Tolerance?"}
    Check -- Yes --> Include["Include keyframe C"]
    Include --> PushNew["Push segments (A,C) and (C,B)"]
    PushNew --> Loop
    Check -- No --> Loop
    Loop -- Done --> Result["Return optimized keyframes"]
```

Sources: [src/animation/offline/decimate.h:44-140]()

### Implementation Details

The decimation algorithm:

1. Starts with only the first and last keyframes
2. Repeatedly finds the keyframe with highest error from current linear segments
3. If error exceeds tolerance, keeps the keyframe and splits the segment
4. Processes segments recursively until all remaining errors are below tolerance
5. Preserves step interpolation keyframes regardless of error

```cpp
template <typename _Track, typename _Adapter>
_Track Decimate(const _Track& _src, const _Adapter& _adapter, float _tolerance)
```

The algorithm uses adapters that provide three key functions:
- `Decimable()` - Determines if a keyframe can be removed (always false for step keys)
- `Lerp()` - Computes interpolated values between keyframes
- `Distance()` - Measures error between actual and interpolated values

Sources: [src/animation/offline/decimate.h:53-140](), [src/animation/offline/track_optimizer.cc:47-76]()

## Runtime Performance Impact

The optimizations directly impact runtime performance in several ways:

### Memory Usage

Optimization significantly reduces memory footprint by eliminating redundant keyframes:

| Optimization Level | Memory Usage | Quality | Recommended For |
|-------------------|--------------|---------|-----------------|
| Low Tolerance     | High         | High    | Hero characters, close-up animations |
| Medium Tolerance  | Medium       | Good    | Standard gameplay characters |
| High Tolerance    | Low          | Reduced | Background characters, distant objects |

### Sampling Performance

Fewer keyframes means faster animation sampling:

1. **Binary search time**: Fewer keyframes means faster searches for the right segment
2. **Cache efficiency**: Smaller animations fit better in CPU cache
3. **Memory bandwidth**: Less data needs to be loaded from main memory

Sources: [src/animation/runtime/track_sampling_job.cc:48-90]()

### Custom Optimization Settings

The `AnimationOptimizer` allows custom tolerance settings per joint, enabling more precise optimization:

```cpp
// Define default tolerance
AnimationOptimizer optimizer;
optimizer.setting.tolerance = 0.01f;

// Override specific joint settings
optimizer.joints_setting_override[shoulder_joint] = {.distance = 0.1f, .tolerance = 0.005f};
```

This allows critical joints (like facial features or hands) to maintain higher accuracy while less important joints (like spine or legs) can be optimized more aggressively.

Sources: [src/animation/offline/animation_optimizer.cc:52-61]()

## Best Practices

For optimal performance, consider these guidelines:

1. **Tolerance Selection**:
   - Use lower tolerance (0.001-0.005) for critical animations
   - Use higher tolerance (0.01-0.05) for background characters
   - Test visual quality with different tolerance values

2. **Hierarchical Optimization**:
   - Specify tighter tolerances for visually important joints
   - Use looser tolerances for joints with less visual impact

3. **Step vs Linear Interpolation**:
   - Use step interpolation when exact values are needed
   - Prefer linear interpolation for smoother, more optimizable animations

4. **Track Type Selection**:
   - Choose appropriate track types (float vs float3) based on needed data
   - Quaternion tracks handle rotation special cases automatically

5. **Pre-Processing**:
   - Apply optimization during asset processing, not at runtime
   - Cache optimized results for reuse

Sources: [test/animation/offline/track_optimizer_tests.cc:148-178](), [test/animation/offline/track_optimizer_tests.cc:180-247]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/ozz/animation/runtime/animation.h
- include/ozz/animation/runtime/sampling_job.h
- include/ozz/animation/runtime/skeleton.h
- include/ozz/base/span.h
- src/animation/offline/animation_optimizer.cc
- src/animation/offline/decimate.h
- src/animation/offline/track_builder.cc
- src/animation/offline/track_optimizer.cc
- src/animation/runtime/animation.cc
- src/animation/runtime/sampling_job.cc
- src/animation/runtime/skeleton.cc
- src/animation/runtime/track_sampling_job.cc
- test/animation/offline/track_optimizer_tests.cc
- test/animation/runtime/track_sampling_job_tests.cc
- test/base/span_tests.cc

</details>



This page documents the memory management strategies employed in the ozz-animation library. Memory management is critical for animation systems as they often need to process large amounts of data efficiently, with a focus on performance, cache coherency, and minimizing fragmentation.

For related topics regarding optimization techniques, see [Performance Optimization](#7) and [Multithreaded Animation](#7.1).

## Memory Management Principles

Ozz-animation uses a carefully designed memory management approach with these key principles:

1. **Single-Block Allocations**: Core data structures use a single memory allocation for all their internal data
2. **Alignment-First Distribution**: Memory is distributed to components based on alignment requirements
3. **SIMD-Friendly Layout**: Data is arranged to maximize SIMD processing efficiency
4. **Span-Based Management**: Non-owning views into memory blocks with `span<T>` template

```mermaid
flowchart TD
    subgraph "Memory Management Pattern"
        Calculate["Calculate Total Size"] --> Allocate["Allocate Single Block"]
        Allocate --> Distribute["Distribute Memory by Alignment"]
        Distribute --> Use["Use Memory"]
        Use --> Deallocate["Deallocate Single Block"]
    end
```

Sources: [src/animation/runtime/animation.cc:67-155](), [src/animation/runtime/skeleton.cc:55-98](), [src/animation/runtime/sampling_job.cc:526-584]()

## Key Memory Structures

### Span Template

The `span<T>` template is fundamental to ozz-animation's memory management. It provides a non-owning view into contiguous memory, allowing memory blocks to be divided and referenced without additional allocations.

```mermaid
classDiagram
    class span~T~ {
        +T* data_
        +size_t size_
        +span()
        +span(T* _begin, T* _end)
        +span(T* _begin, size_t _size)
        +T& operator[](size_t _i)
        +bool empty()
        +T* data()
        +size_t size()
        +size_t size_bytes()
        +T* begin()
        +T* end()
    }
```

Sources: [include/ozz/base/span.h:36-148]()

### Core Data Structures Memory Layout

The major data structures in ozz-animation use a consistent pattern for memory management:

```mermaid
flowchart LR
    subgraph "Single Memory Block"
        direction TB
        A1[High Alignment Data]
        A2[Medium Alignment Data]
        A3[Low Alignment Data]
    end
    
    A1 --> F1["span<T1>"]
    A2 --> F2["span<T2>"]
    A3 --> F3["span<T3>"]
    
    F1 --> Component1[Component 1]
    F2 --> Component2[Component 2]
    F3 --> Component3[Component 3]
```

Sources: [src/animation/runtime/animation.cc:67-155](), [src/animation/runtime/skeleton.cc:55-98]()

## Animation Memory Layout

The `Animation` class manages memory for animation data (keyframes, tracks, etc.) in a single allocation, carefully partitioned by alignment needs:

```mermaid
classDiagram
    class Animation {
        -void* allocation_
        -float duration_
        -int num_tracks_
        -char* name_
        -span<float> timepoints_
        -KeyframesCtrl translations_ctrl_
        -KeyframesCtrl rotations_ctrl_
        -KeyframesCtrl scales_ctrl_
        -span<Float3Key> translations_values_
        -span<QuaternionKey> rotations_values_
        -span<Float3Key> scales_values_
        +Allocate(AllocateParams)
        +Deallocate()
    }
    
    class AllocateParams {
        size_t name_len
        size_t timepoints
        size_t translations
        size_t rotations
        size_t scales
        IFrames translation_iframes
        IFrames rotation_iframes
        IFrames scale_iframes
    }
    
    Animation -- AllocateParams
```

Memory is allocated as a single block and distributed to different components:

```mermaid
flowchart TB
    subgraph "Animation Memory Layout"
        allocation["Single Memory Block"]
        
        subgraph "32-bit Alignment"
            timepoints["timepoints_"]
            iframe_descs["*_ctrl_.iframe_desc"]
        end
        
        subgraph "16-bit Alignment"
            previouses["*_ctrl_.previouses"]
            keyframes["*_values_"]
        end
        
        subgraph "8-bit Alignment"
            ratios["*_ctrl_.ratios"]
            iframe_entries["*_ctrl_.iframe_entries"]
            name["name_"]
        end
    end
    
    allocation --> timepoints
    allocation --> iframe_descs
    allocation --> previouses
    allocation --> keyframes
    allocation --> ratios
    allocation --> iframe_entries
    allocation --> name
```

Sources: [include/ozz/animation/runtime/animation.h:67-188](), [src/animation/runtime/animation.cc:67-155]()

## Skeleton Memory Layout

The `Skeleton` class uses a similar approach for storing joint hierarchy, rest poses, and names:

```mermaid
classDiagram
    class Skeleton {
        -void* allocation_
        -span<SoaTransform> joint_rest_poses_
        -span<int16_t> joint_parents_
        -span<char*> joint_names_
        +char* Allocate(size_t _char_count, size_t _num_joints)
        +void Deallocate()
    }
```

Memory layout:

```mermaid
flowchart TB
    subgraph "Skeleton Memory Layout"
        allocation["Single Memory Block"]
        
        subgraph "SoA Transform Alignment"
            rest_poses["joint_rest_poses_"]
        end
        
        subgraph "Pointer Alignment"
            names_array["joint_names_"]
        end
        
        subgraph "Integer Alignment"
            parents["joint_parents_"]
        end
        
        subgraph "Byte Alignment"
            names_data["Joint Names Data"]
        end
    end
    
    allocation --> rest_poses
    allocation --> names_array
    allocation --> parents
    allocation --> names_data
    
    names_array -.-> names_data
```

Sources: [include/ozz/animation/runtime/skeleton.h:61-144](), [src/animation/runtime/skeleton.cc:55-98]()

## SamplingJob Context Memory

The `SamplingJob::Context` manages memory for intermediate animation sampling data:

```mermaid
classDiagram
    class Context {
        -void* allocation_
        -int max_soa_tracks_
        -const Animation* animation_
        -float ratio_
        -Cache translations_cache_
        -Cache rotations_cache_
        -Cache scales_cache_
        -span<InterpSoaFloat3> translations_
        -span<InterpSoaQuaternion> rotations_
        -span<InterpSoaFloat3> scales_
        +Resize(int _max_tracks)
        +void Deallocate()
    }
```

Memory layout:

```mermaid
flowchart TB
    subgraph "SamplingJob::Context Memory Layout"
        allocation["Single Memory Block"]
        
        subgraph "High Alignment"
            interp_data["Interpolation Data
            (translations_, rotations_, scales_)"]
        end
        
        subgraph "Medium Alignment"
            entries["Cache Entries
            (translations_cache_.entries, etc.)"]
        end
        
        subgraph "Low Alignment"
            outdated["Cache Outdated Flags
            (translations_cache_.outdated, etc.)"]
        end
    end
    
    allocation --> interp_data
    allocation --> entries
    allocation --> outdated
```

Sources: [include/ozz/animation/runtime/sampling_job.h:101-185](), [src/animation/runtime/sampling_job.cc:526-584]()

## Memory Optimization Techniques

### Structure of Arrays (SoA) Layout

Ozz-animation extensively uses SoA data layout for better SIMD processing:

```mermaid
flowchart LR
    subgraph "Array of Structures (AoS)"
        aos1["struct { x, y, z, w }"]
        aos2["struct { x, y, z, w }"]
        aos3["struct { x, y, z, w }"]
        aos4["struct { x, y, z, w }"]
    end
    
    subgraph "Structure of Arrays (SoA)"
        direction TB
        soax["x[0], x[1], x[2], x[3]"]
        soay["y[0], y[1], y[2], y[3]"]
        soaz["z[0], z[1], z[2], z[3]"]
        soaw["w[0], w[1], w[2], w[3]"]
    end
    
    aos1 --> soax
    aos2 --> soax
    aos3 --> soax
    aos4 --> soax
    
    aos1 --> soay
    aos2 --> soay
    aos3 --> soay
    aos4 --> soay
    
    aos1 --> soaz
    aos2 --> soaz
    aos3 --> soaz
    aos4 --> soaz
    
    aos1 --> soaw
    aos2 --> soaw
    aos3 --> soaw
    aos4 --> soaw
```

Sources: [src/animation/runtime/sampling_job.cc:531-534]()

### Cache Coherency Optimization

The memory layout is designed to maximize cache usage:

1. **Contiguous Memory**: Single allocation keeps related data together
2. **Keyframe Organization**: Animation keyframes are sorted by time, then track, for better cache usage during sampling
3. **Memory Access Patterns**: Data layout matches the access patterns during animation processing

Sources: [src/animation/runtime/sampling_job.cc:427-453]()

## Animation Data Optimization

The Animation Optimizer and Track Optimizer components manage memory by reducing keyframes while maintaining animation quality:

```mermaid
flowchart LR
    subgraph "Memory Optimization Process"
        RawAnimation["Raw Animation
        (Many Keyframes)"]
        
        subgraph "Optimizers"
            AnimOptimizer["AnimationOptimizer
            (Error Tolerance)"]
            TrackOptimizer["TrackOptimizer
            (Error Tolerance)"]
        end
        
        OptimizedAnimation["Optimized Animation
        (Fewer Keyframes)"]
    end
    
    RawAnimation --> AnimOptimizer
    RawAnimation --> TrackOptimizer
    AnimOptimizer --> OptimizedAnimation
    TrackOptimizer --> OptimizedAnimation
```

Sources: [src/animation/offline/animation_optimizer.cc:250-309](), [src/animation/offline/track_optimizer.cc:107-126]()

## Best Practices

1. **Resize Contexts Appropriately**: Use `SamplingJob::Context::Resize()` to allocate enough memory for your animations, but no more than needed
   
2. **Use Move Semantics**: All resource-owning classes support move semantics but disable copying to prevent accidental duplication
   
3. **Memory Size Awareness**: Use `Animation::size()` to understand memory usage of your animations
   
4. **Animation Optimization**: Use `AnimationOptimizer` and `TrackOptimizer` to reduce memory footprint while maintaining quality
   
5. **Buffer Management**: Use `span<T>` when passing data to avoid unnecessary allocations and copies

| Class | Memory Management Method | Purpose |
|-------|--------------------------|---------|
| Animation | `Allocate(params)` / `Deallocate()` | Manages keyframes, time points, and animation data |
| Skeleton | `Allocate(char_count, num_joints)` / `Deallocate()` | Manages joint data, hierarchy, and names |
| SamplingJob::Context | `Resize(max_tracks)` / `Deallocate()` | Manages animation sampling working memory |

Sources: [src/animation/runtime/animation.cc:157-169](), [include/ozz/animation/runtime/animation.h:158](), [src/animation/runtime/sampling_job.cc:531-541]()

## Memory Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Resources as Resource Classes
    participant Allocator as default_allocator()
    
    App->>Resources: Create (Constructor)
    Resources->>Resources: Calculate required size
    Resources->>Allocator: Allocate(size, alignment)
    Allocator-->>Resources: memory pointer
    Resources->>Resources: Distribute memory with fill_span
    
    App->>Resources: Use
    
    App->>Resources: Destroy (Destructor)
    Resources->>Allocator: Deallocate(allocation_)
    Allocator-->>Resources: Memory released
```

Sources: [src/animation/runtime/animation.cc:65-66](), [src/animation/runtime/skeleton.cc:53-54](), [src/animation/runtime/sampling_job.cc:524-525]()