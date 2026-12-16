<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 2 Animation Pipeline · fetched 2026-11-12 -->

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

