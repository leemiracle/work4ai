<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 1 Overview · fetched 2026-11-12 -->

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

