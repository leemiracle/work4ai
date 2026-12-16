<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 7 Performance Optimization · fetched 2026-11-12 -->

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

