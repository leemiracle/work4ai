<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumeblanc/ozz-animation · page 4 Inverse Kinematics · fetched 2026-11-12 -->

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

