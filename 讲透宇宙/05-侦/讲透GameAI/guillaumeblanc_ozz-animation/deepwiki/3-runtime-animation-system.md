<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 3 Runtime Animation System · fetched 2026-11-12 -->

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

