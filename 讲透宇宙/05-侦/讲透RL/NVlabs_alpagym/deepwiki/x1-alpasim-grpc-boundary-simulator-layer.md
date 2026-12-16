<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page AlpaSim gRPC Boundary (Simulator Layer) · fetched 2026-12-07 -->

# AlpaSim gRPC Boundary (Simulator Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/endpoint_registry.py](packages/host/src/alpagym_host/endpoint_registry.py)

</details>



The AlpaSim gRPC Boundary is the interface between the AlpaGym runtime and the AlpaSim simulator. It implements the ego-vehicle control logic via a gRPC server, manages the bidirectional flow of simulation ticks and policy trajectories, and handles the lifecycle of simulation sessions.

## Overview

In AlpaGym, the simulator (AlpaSim) acts as a gRPC client that calls into the AlpaGym runtime, which acts as the gRPC server ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:22-24]()). This inversion allows AlpaSim to drive the clock, requesting a trajectory for the ego vehicle at every simulation tick.

### System Entity Map

The following diagram maps high-level system concepts to their specific implementation entities in the codebase.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation Session"]
        B["Ego Vehicle Control"]
        C["Tick Synchronization"]
        D["Data Transformation"]
    end

    subgraph "Code Entity Space"
        A --> E["SessionRecord"]
        A --> F["EgodriverService.start_session"]
        B --> G["EgodriverService.drive"]
        C --> H["TickBuffer"]
        D --> I["proto_conversion.py"]
    end

    E["SessionRecord (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43)"]
    F["start_session (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:101)"]
    G["drive (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:116)"]
    H["TickBuffer (packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:72)"]
    I["proto_conversion.py (packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1)"]
```
**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:22-116](), [packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1-10]()

---

## EgodriverService & Session Lifecycle

The `EgodriverService` class implements the `EgoDriverServicer` gRPC interface. It manages multiple concurrent simulation sessions, each identified by a unique `session_id`.

### Session Management
1.  **start_session**: Initializes a `SessionRecord` and a `TickBuffer` for a new simulation run. It captures the initial scene configuration and ego vehicle state ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:101-114]()).
2.  **drive**: The primary per-tick callback. AlpaSim sends a `TickRequest` containing current observations (camera, ego state, route). The server pushes these into the `TickBuffer` and waits for the policy to produce a `Trajectory` ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:116-136]()).
3.  **close_session**: Finalizes the session, marking the `TickBuffer` as closed and allowing the `StreamingRolloutWorker` to collect the final results ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:138-146]()).

### SessionRecord
The `SessionRecord` class stores the state of an active episode, including the initial `start_session_request` and the `TickBuffer` used for synchronization ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43-50]()).

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:43-146]()

---

## Tick Synchronization: TickBuffer

The `TickBuffer` is a synchronization primitive that facilitates the handoff between the gRPC server thread (receiving AlpaSim ticks) and the rollout worker thread (running the policy).

**Diagram: Tick Flow and Synchronization**
```mermaid
sequenceDiagram
    participant AS as AlpaSim (gRPC Client)
    participant ES as EgodriverService (gRPC Server)
    participant TB as TickBuffer
    participant RW as StreamingRolloutWorker

    AS->>ES: drive(TickRequest)
    ES->>TB: push_tick(observation)
    TB-->>RW: get_next_tick() [blocks]
    RW->>RW: Policy Inference
    RW->>TB: set_trajectory(trajectory)
    TB-->>ES: [unblocks]
    ES->>AS: TickResponse(trajectory)
```

### Key Functions
*   `push_tick(observation)`: Called by the gRPC thread to provide new data from the simulator ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:84-88]()).
*   `get_next_tick()`: Called by the policy loop to wait for the next available observation ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:90-93]()).
*   `set_trajectory(trajectory)`: Called by the policy loop to send the calculated trajectory back to the waiting gRPC thread ([packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:95-99]()).

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/egodriver_server.py:72-99]()

---

## Data Transformation: proto_conversion.py

AlpaSim communicates using Protobuf messages. `proto_conversion.py` provides utility functions to convert these Protobuf messages into native Python/NumPy types used by AlpaGym policies and vice versa.

| Function | Direction | Description |
| :--- | :--- | :--- |
| `to_numpy_image` | Proto → NumPy | Converts Protobuf byte streams into NumPy arrays for camera observations. |
| `to_ego_state` | Proto → Internal | Parses vehicle dynamics (velocity, acceleration, orientation). |
| `from_trajectory` | Internal → Proto | Converts policy-generated waypoints into the `Trajectory` Protobuf message. |

**Sources:** [packages/runtime/src/alpagym_runtime/alpasim/proto_conversion.py:1-50]()

---

## Connection Lifecycle & Topology Handoff

The connection between AlpaGym and AlpaSim is managed via the `FileTopologyRegistry`. This system ensures that rollout workers can discover and connect to the correct AlpaSim instances, especially in distributed Slurm environments.

### FileTopologyRegistry Handoff
1.  **Host Launch**: The host control plane starts AlpaSim instances and publishes their gRPC endpoints to a shared directory using `publish_alpasim_runtime` ([packages/host/src/alpagym_host/endpoint_registry.py:62-67]()).
2.  **Runtime Discovery**: When a runtime worker starts, it calls `list_alpasim_runtimes` to see available simulators ([packages/host/src/alpagym_host/endpoint_registry.py:133-147]()).
3.  **Assignment**: The worker calls `acquire_alpasim_runtime(driver_id)`, which uses a file lock (`alpasim_assignments.lock`) to assign the driver to the least-used AlpaSim runtime ([packages/host/src/alpagym_host/endpoint_registry.py:149-156]()).
4.  **Driver Publication**: Once the `EgodriverService` starts on the runtime, it publishes its own endpoint via `publish_driver` so AlpaSim knows where to send tick requests ([packages/host/src/alpagym_host/endpoint_registry.py:69-74]()).

**Sources:** [packages/host/src/alpagym_host/endpoint_registry.py:50-156](), [README.md:95-114]()

---

