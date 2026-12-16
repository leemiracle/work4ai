<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 5 Event System · fetched 2026-11-12 -->

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/types.h
- samples/sample_events.cpp

</details>



The Event System provides notification of significant physics events that occur during simulation, such as collisions beginning or ending, sensor overlaps, joint constraint violations, and body movements. This system allows applications to respond to physics interactions without polling or querying the world state continuously.

For information about configuring which shapes generate events, see the Shape API documentation. For details about the simulation pipeline that generates these events, see [Simulation Pipeline](#2.2).

## Purpose and Scope

The Event System buffers physics events during each simulation step and makes them available for querying after the step completes. Events are generated automatically by the solver and collision detection systems, then aggregated into arrays that can be efficiently retrieved by user code.

**Key Characteristics:**
- Events are buffered during `b2World_Step` execution.
- All event data is transient and only valid until the next world step.
- Events must be processed immediately after stepping.
- Event generation can be controlled per-shape or per-body.

Sources: [include/box2d/types.h:104-180]()

## Event Types

Box2D generates four categories of events, each providing different information about physics interactions. For detailed structural definitions of these events, see [Event Types](#5.1).

### Contact Events
Contact events notify when shapes collide, separate, or experience significant impact forces.
- **Begin Touch**: Shapes start overlapping.
- **End Touch**: Shapes stop overlapping.
- **Hit**: High-velocity collision impact based on `hitEventThreshold` [include/box2d/types.h:125-125]().

### Sensor Events
Sensor events occur when shapes overlap with sensor shapes (shapes marked with `isSensor = true`).
- **Sensor Begin Touch**: Shape enters sensor volume.
- **Sensor End Touch**: Shape exits sensor volume.

### Body Move Events
Body move events report the final transform of every body that was awake during the simulation step. This is useful for synchronizing rendering or game logic with physics transforms.

### Joint Events
Joint events occur when constraint forces or torques exceed configured thresholds (`forceThreshold` and `torqueThreshold`).

Sources: [include/box2d/types.h:104-180]()

## Event Lifecycle

The following diagram illustrates the flow from simulation triggers to application handling.

**Event Pipeline Overview**
```mermaid
graph LR
    subgraph "World Step Execution [b2World_Step]"
        A["Collision Detection"]
        B["Constraint Solver"]
        C["Body Integration"]
        D["Event Buffering"]
    end
    
    subgraph "Event Retrieval API"
        E["b2World_GetContactEvents"]
        F["b2World_GetSensorEvents"]
        G["b2World_GetBodyEvents"]
        H["b2World_GetJointEvents"]
    end
    
    subgraph "Application Logic"
        I["Validate IDs"]
        J["Sync Transforms"]
        K["Game Logic"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    E --> I
    F --> I
    G --> J
    H --> K
```

Events are generated and buffered during various stages of `b2World_Step`. The process is deterministic and thread-safe, with worker threads accumulating events into thread-local buffers that are aggregated at the end of the step.

Sources: [include/box2d/types.h:161-170]()

## Retrieving and Handling Events

Events are retrieved from the world after the simulation step. Because Box2D uses an ID-based system, event structures like `b2ContactBeginTouchEvent` contain `b2ShapeId` handles rather than direct pointers.

### Event Retrieval Functions
- `b2World_GetContactEvents`: Returns `b2ContactEvents` containing begin, end, and hit arrays.
- `b2World_GetSensorEvents`: Returns `b2SensorEvents` for sensor overlaps.
- `b2World_GetBodyEvents`: Returns `b2BodyEvents` for transform synchronization.
- `b2World_GetJointEvents`: Returns `b2JointEvents` for broken or stressed joints.

### Data-to-Code Mapping
The following diagram maps high-level event concepts to the specific C structures and retrieval functions in the API.

**Event System Entity Mapping**
```mermaid
classDiagram
    class b2World {
        +b2World_GetContactEvents()
        +b2World_GetSensorEvents()
        +b2World_GetBodyEvents()
        +b2World_GetJointEvents()
    }
    class b2ContactEvents {
        +b2ContactBeginTouchEvent* beginEvents
        +b2ContactHitEvent* hitEvents
        +b2ContactEndTouchEvent* endEvents
    }
    class b2SensorEvents {
        +b2SensorBeginTouchEvent* beginEvents
        +b2SensorEndTouchEvent* endEvents
    }
    class b2BodyEvents {
        +b2BodyMoveEvent* moveEvents
    }
    class b2JointEvents {
        +b2JointLimitEvent* limitEvents
        +b2JointMotorEvent* motorEvents
        +b2JointBreakEvent* breakEvents
    }
    
    b2World ..> b2ContactEvents : returns
    b2World ..> b2SensorEvents : returns
    b2World ..> b2BodyEvents : returns
    b2World ..> b2JointEvents : returns
    b2ContactEvents *-- b2ContactBeginTouchEvent
    b2ContactEvents *-- b2ContactHitEvent
    b2ContactEvents *-- b2ContactEndTouchEvent
    b2SensorEvents *-- b2SensorBeginTouchEvent
    b2SensorEvents *-- b2SensorEndTouchEvent
    b2BodyEvents *-- b2BodyMoveEvent
    b2JointEvents *-- b2JointLimitEvent
    b2JointEvents *-- b2JointMotorEvent
    b2JointEvents *-- b2JointBreakEvent
```

For detailed implementation patterns, including how to safely validate transient references and use the move event array for transform synchronization, see [Event Handling](#5.2).

Sources: [samples/sample_events.cpp:263-264]()

## Enabling Event Generation

Event generation is controlled at the shape and body level. By default, most events are disabled to save performance.

- **Shape Level**: Set `enableContactEvents`, `enableHitEvents`, or `enableSensorEvents` in `b2ShapeDef`.
- **World Thresholds**: Global settings like `hitEventThreshold` in `b2WorldDef` [include/box2d/types.h:125-125]() control the sensitivity of hit events.
- **Body Level**: `Human_EnableSensorEvents` [samples/sample_events.cpp:194-194]() can be used to enable sensor events for all shapes on a body.

Sources: [include/box2d/types.h:104-180](), [samples/sample_events.cpp:140-143]()

## Performance and Threading

Box2D v3.x uses a multi-threaded event buffering system. During the `b2World_Step`, worker threads record events into internal buffers. These are merged into a single contiguous array for the user.

- **Deterministic**: Events are sorted or aggregated in a way that ensures cross-platform determinism.
- **Minimal Allocation**: Event buffers are reused across steps to minimize heap churn.
- **Parallel Friendly**: Retrieval of events is a simple pointer return, allowing users to process events in parallel in their own task systems.

Sources: [include/box2d/types.h:161-170]()

---

