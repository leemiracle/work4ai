<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · extra page Ray Tracing · fetched 2026-11-17 -->

# Ray Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv-types/src/compile_result.rs](crates/rustc_codegen_spirv-types/src/compile_result.rs)
- [crates/spirv-builder/src/watch.rs](crates/spirv-builder/src/watch.rs)
- [crates/spirv-std/src/arch/barrier.rs](crates/spirv-std/src/arch/barrier.rs)
- [crates/spirv-std/src/arch/derivative.rs](crates/spirv-std/src/arch/derivative.rs)
- [crates/spirv-std/src/memory.rs](crates/spirv-std/src/memory.rs)
- [crates/spirv-std/src/ray_tracing.rs](crates/spirv-std/src/ray_tracing.rs)
- [crates/spirv-std/src/runtime_array.rs](crates/spirv-std/src/runtime_array.rs)
- [tests/ui/arch/control_barrier.rs](tests/ui/arch/control_barrier.rs)
- [tests/ui/arch/memory_barrier.rs](tests/ui/arch/memory_barrier.rs)

</details>



This page documents the ray tracing capabilities provided by the `spirv-std` crate in rust-gpu. It details the types, operations, and usage patterns for implementing GPU-based ray tracing in Rust shaders using the SPIR-V ray tracing extensions.

## Overview

Ray tracing in rust-gpu is implemented through low-level bindings to SPIR-V ray tracing operations, providing a safe Rust interface around the underlying GPU functionality. The implementation supports both ray queries for shader-based ray tracing and ray tracing pipeline features.

```mermaid
flowchart TD
    subgraph "Ray Tracing Components"
        accStruct["AccelerationStructure"]
        rayFlags["RayFlags"]
        rayQuery["RayQuery"]
        intersectionTypes["Intersection Types"]
    end

    subgraph "Operations"
        traceRay["trace_ray()"]
        queryInit["initialize()"]
        queryProc["proceed()"]
        queryInfo["get_intersection_*()"]
    end

    accStruct --> traceRay
    rayFlags --> traceRay
    rayFlags --> queryInit
    rayQuery --> queryInit
    rayQuery --> queryProc
    rayQuery --> queryInfo
    queryInfo --> intersectionTypes
```

Sources: [crates/spirv-std/src/ray_tracing.rs:1-169]()

## Core Types

### Acceleration Structure

An acceleration structure is a special data structure that optimizes ray-scene intersection tests. It is represented by the `AccelerationStructure` type in rust-gpu.

```rust
#[spirv(acceleration_structure)]
#[derive(Copy, Clone)]
#[repr(C)]
pub struct AccelerationStructure {
    _anti_zst_padding: core::mem::MaybeUninit<u32>,
}
```

The `AccelerationStructure` type is an opaque reference to an acceleration structure handle defined in the client API (e.g., Vulkan). It provides methods for conversion from raw handles and for tracing rays.

Key methods:
- `from_u64(id: u64)` - Converts a 64-bit handle to an acceleration structure
- `from_vec(id: impl Vector<u32, 2>)` - Converts a vector of two 32-bit integers to an acceleration structure
- `trace_ray<T>()` - Traces a ray through the acceleration structure

Sources: [crates/spirv-std/src/ray_tracing.rs:10-135]()

### Ray Flags

The `RayFlags` bitflags control the behavior of ray traversal during ray tracing operations:

```rust
bitflags::bitflags! {
    pub struct RayFlags: u32 {
        const NONE = 0;
        const OPAQUE = 1;
        const NO_OPAQUE = 2;
        const TERMINATE_ON_FIRST_HIT = 4;
        const SKIP_CLOSEST_HIT_SHADER = 8;
        const CULL_BACK_FACING_TRIANGLES = 16;
        const CULL_FRONT_FACING_TRIANGLES = 32;
        const CULL_OPAQUE = 64;
        const CULL_NO_OPAQUE = 128;
        const SKIP_TRIANGLES = 256;
        const SKIP_AABBS = 512;
    }
}
```

These flags control various aspects of ray behavior, such as whether to treat geometry as opaque, when to terminate traversal, and which types of geometry to cull.

Sources: [crates/spirv-std/src/ray_tracing.rs:137-168]()

### Ray Query

The `RayQuery` type represents an ongoing ray traversal operation:

```rust
#[spirv(ray_query)]
#[repr(C)]
pub struct RayQuery {
    _anti_zst_padding: core::mem::MaybeUninit<u32>,
}
```

Ray queries provide a way to perform ray tracing operations in any shader stage, not just dedicated ray tracing shaders. The type is created using the `ray_query!` macro:

```rust
ray_query!(let query);  // Immutable ray query
ray_query!(let mut query);  // Mutable ray query
```

Sources: [crates/spirv-std/src/ray_tracing.rs:196-228]()

### Intersection Types

There are two types of intersections in ray queries:

1. `CandidateIntersection` - Represents the current intersection candidate being considered:
   - `Triangle` - A potential intersection with a triangle
   - `AABB` - A potential intersection with an axis-aligned bounding box

2. `CommittedIntersection` - Represents an intersection that has been committed:
   - `None` - No intersection is committed
   - `Triangle` - An intersection with a triangle has been committed
   - `Generated` - A user-generated intersection has been committed

Sources: [crates/spirv-std/src/ray_tracing.rs:170-193]()

## Ray Tracing Workflow

```mermaid
sequenceDiagram
    participant Shader as "Shader Code"
    participant RayQuery as "RayQuery"
    participant AccelStruct as "AccelerationStructure"
    participant Memory as "GPU Memory"
    
    Note over Shader: Create ray query
    Shader->>RayQuery: ray_query!(let mut query)
    
    Note over Shader: Initialize ray
    Shader->>RayQuery: initialize(accel_struct, ...)
    RayQuery->>AccelStruct: Access acceleration structure
    AccelStruct->>Memory: Prepare traversal data
    
    loop Ray traversal
        Shader->>RayQuery: proceed()
        RayQuery->>AccelStruct: Trace next intersection
        AccelStruct-->>RayQuery: Return intersection status
        RayQuery-->>Shader: Return traversal status
        
        alt Candidate found
            Shader->>RayQuery: get_candidate_intersection_*()
            RayQuery-->>Shader: Return intersection data
            
            alt Accept intersection
                Shader->>RayQuery: confirm_intersection()
            else Reject intersection
                Note over Shader: Continue traversal
            end
        else Traversal complete
            Shader->>RayQuery: get_committed_intersection_*()
            RayQuery-->>Shader: Return final intersection data
            Note over Shader: Process hit or miss
        end
    end
```

Sources: [crates/spirv-std/src/ray_tracing.rs:229-892]()

## Ray Tracing Operations

### Tracing Rays

The `trace_ray` method of `AccelerationStructure` launches a ray traversal:

```rust
unsafe fn trace_ray<T>(
    &self,
    ray_flags: RayFlags,
    cull_mask: i32,
    sbt_offset: i32,
    sbt_stride: i32,
    miss_index: i32,
    ray_origin: impl Vector<f32, 3>,
    ray_tmin: f32,
    ray_direction: impl Vector<f32, 3>,
    ray_tmax: f32,
    payload: &mut T,
)
```

This operation is used in ray generation, closest hit, and miss shaders to trace a ray and potentially invoke other shaders in the ray tracing pipeline.

Sources: [crates/spirv-std/src/ray_tracing.rs:62-134]()

### Ray Query Operations

Ray queries follow a specific workflow:

1. **Initialization**: Set up the ray query parameters
   ```rust
   unsafe fn initialize(
       &mut self,
       acceleration_structure: &AccelerationStructure,
       ray_flags: RayFlags,
       cull_mask: u32,
       ray_origin: impl Vector<f32, 3>,
       ray_tmin: f32,
       ray_direction: impl Vector<f32, 3>,
       ray_tmax: f32,
   )
   ```

2. **Traversal**: Process intersections until complete
   ```rust
   unsafe fn proceed(&self) -> bool
   ```

3. **Candidate Processing**: Examine and potentially confirm intersections
   ```rust
   unsafe fn get_candidate_intersection_type(&self) -> CandidateIntersection
   unsafe fn confirm_intersection(&self)
   ```

4. **Result Retrieval**: Get information about committed intersections
   ```rust
   unsafe fn get_committed_intersection_type(&self) -> CommittedIntersection
   unsafe fn get_committed_intersection_t(&self) -> f32
   ```

Sources: [crates/spirv-std/src/ray_tracing.rs:230-928]()

## Integration with `spirv-std`

Ray tracing functionality is integrated with other components of the `spirv-std` library:

```mermaid
graph TD
    subgraph "spirv-std Components"
        rayTracing["ray_tracing"]
        vector["vector"]
        memory["memory"]
        arch["arch"]
    end
    
    subgraph "Ray Tracing Types"
        accStruct["AccelerationStructure"]
        rayQuery["RayQuery"]
        rayFlags["RayFlags"]
    end
    
    subgraph "Vector Types"
        vec2["Vector<f32, 2>"]
        vec3["Vector<f32, 3>"]
    end
    
    rayTracing --> accStruct
    rayTracing --> rayQuery
    rayTracing --> rayFlags
    
    vector --> vec2
    vector --> vec3
    
    accStruct --> vec2
    rayQuery --> vec3
    rayQuery --> vec2
    
    arch --> memory
```

Sources: [crates/spirv-std/src/ray_tracing.rs:6-8](), [crates/spirv-std/src/memory.rs:1-100]()

## Usage Example

Below is a conceptual example of using ray tracing in a shader:

```rust
#[spirv(ray_generation)]
pub fn main() {
    // Create acceleration structure from handle
    let accel_struct = unsafe { AccelerationStructure::from_u64(handle) };
    
    // Set up ray parameters
    let ray_flags = RayFlags::TERMINATE_ON_FIRST_HIT;
    let ray_origin = vec3(0.0, 0.0, 0.0);
    let ray_direction = vec3(0.0, 0.0, 1.0);
    
    // Option 1: Using trace_ray
    let mut payload = HitPayload { hit: false, distance: 0.0 };
    unsafe {
        accel_struct.trace_ray(
            ray_flags, 0xFF, 0, 0, 0,
            ray_origin, 0.001, ray_direction, 100.0,
            &mut payload
        );
    }
    
    // Option 2: Using ray query
    ray_query!(let mut query);
    unsafe {
        query.initialize(
            &accel_struct, ray_flags, 0xFF,
            ray_origin, 0.001, ray_direction, 100.0
        );
        
        while query.proceed() {
            if query.get_candidate_intersection_type() == CandidateIntersection::Triangle {
                query.confirm_intersection();
            }
        }
        
        if query.get_committed_intersection_type() != CommittedIntersection::None {
            // Process hit
            let t = query.get_committed_intersection_t();
        }
    }
}
```

## Performance Considerations

Ray tracing operations can be expensive, and several optimizations are available:

| Optimization | Description | Usage |
|--------------|-------------|-------|
| Early Termination | Stop traversal as soon as a hit is found | Use `RayFlags::TERMINATE_ON_FIRST_HIT` |
| Culling | Skip certain types of geometry | Use appropriate culling flags |
| Skip Shaders | Avoid invoking certain shaders | Use `RayFlags::SKIP_CLOSEST_HIT_SHADER` |
| Acceleration Structure Quality | Trade build time vs. traversal performance | Configure when building the acceleration structure |

Sources: [crates/spirv-std/src/ray_tracing.rs:137-167]()

## Implementation Details

The ray tracing functionality in rust-gpu is implemented using inline SPIR-V assembly through the `asm!` macro, which directly emits SPIR-V instructions for ray tracing operations. This approach provides direct access to the hardware ray tracing capabilities exposed through SPIR-V.

For example, the `trace_ray` method is implemented as:

```rust
asm! {
    "%acceleration_structure = OpLoad _ {acceleration_structure}",
    "%ray_origin = OpLoad _ {ray_origin}",
    "%ray_direction = OpLoad _ {ray_direction}",
    "OpTraceRayKHR \
    %acceleration_structure \
    {ray_flags} \
    {cull_mask} \
    {sbt_offset} \
    {sbt_stride} \
    {miss_index} \
    %ray_origin \
    {ray_tmin} \
    %ray_direction \
    {ray_tmax} \
    {payload}",
    // Various arguments
}
```

Similarly, ray query operations are implemented using the appropriate SPIR-V instructions such as `OpRayQueryInitializeKHR`, `OpRayQueryProceedKHR`, and various query instructions.

Sources: [crates/spirv-std/src/ray_tracing.rs:106-133](), [crates/spirv-std/src/ray_tracing.rs:258-279]()

## Limitations

1. Ray tracing operations are unsafe by default, requiring the `unsafe` keyword when used.
2. The GPU must support the appropriate ray tracing extensions.
3. Ray tracing in compute shaders may require additional synchronization using memory barriers (see [Memory Operations](3.3.1)).

Sources: [crates/spirv-std/src/ray_tracing.rs:24-26](), [crates/spirv-std/src/arch/barrier.rs:1-194]()

---

