<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 9 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Link.hh](include/gz/sim/Link.hh)
- [include/gz/sim/Model.hh](include/gz/sim/Model.hh)
- [include/gz/sim/Util.hh](include/gz/sim/Util.hh)
- [include/gz/sim/components/Collision.hh](include/gz/sim/components/Collision.hh)
- [include/gz/sim/components/Gravity.hh](include/gz/sim/components/Gravity.hh)
- [include/gz/sim/components/Static.hh](include/gz/sim/components/Static.hh)
- [python/src/gz/sim/Link.cc](python/src/gz/sim/Link.cc)
- [python/test/link_TEST.py](python/test/link_TEST.py)
- [src/Link.cc](src/Link.cc)
- [src/Link_TEST.cc](src/Link_TEST.cc)
- [src/Model.cc](src/Model.cc)
- [src/Model_TEST.cc](src/Model_TEST.cc)
- [src/SystemLoader.cc](src/SystemLoader.cc)
- [src/SystemLoader_TEST.cc](src/SystemLoader_TEST.cc)
- [src/Util.cc](src/Util.cc)
- [src/Util_TEST.cc](src/Util_TEST.cc)
- [test/integration/legacy_default_plugins.cc](test/integration/legacy_default_plugins.cc)
- [test/integration/link.cc](test/integration/link.cc)

</details>



Data Management in `gz-sim` encompasses the utilities and APIs used to manipulate simulation entities, convert between different data formats (SDF, Messages, Math), and generate world descriptions. This layer abstracts the raw `EntityComponentManager` (ECM) into high-level, human-readable interfaces.

## 9.1 Type Conversions

The conversion system provides template specializations of `gz::sim::convert` to translate data between three primary domains: **SDF** (specification), **Messages** (transport), and **Math** (computation).

| Domain | Library/Namespace | Role |
| :--- | :--- | :--- |
| **SDF** | `sdf::*` | Persistent world and model descriptions. |
| **Messages** | `gz::msgs::*` | Data serialization for transport and GUI updates. |
| **Math** | `gz::math::*` | Geometric and algebraic calculations. |

Key specializations include geometry types (Box, Cylinder, Mesh), materials (colors, PBR workflows), lights, and time representations (`std::chrono` to `gz::msgs::Time`).

For details, see [Type Conversions](#9.1).

## 9.2 Utility Functions

The `gz::sim::Util` namespace provides a collection of free functions that simplify common ECM operations. These functions handle the traversal of the entity tree and component lookups.

### Key Logic: Scoped Names and World Poses
The utility layer bridges the gap between raw entity IDs and the hierarchical structure of a simulation world.

Title: Utility Mapping from Strings to Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        SN["'model_A::link_B'"]
        WP["'Global Position'"]
        TV["'Entity Type String'"]
    end

    subgraph "Code Entity Space (gz::sim::Util)"
        ESN["entitiesFromScopedName()"]
        WPF["worldPose()"]
        STV["entityTypeStrView()"]
        NPN["normalizePluginName()"]
    end

    SN --> ESN
    WP --> WPF
    TV --> STV
    ESN -->|"Traverses components::ParentEntity"| ECM["EntityComponentManager"]
    WPF -->|"Multiplies components::Pose"| ECM
    STV -->|"Checks type-defining components"| ECM
    NPN -->|"Maps ignition::gazebo to gz::sim"| STV
```
Sources: [src/Util.cc:71-97](), [src/Util.cc:139-185](), [src/Util.cc:207-221](), [include/gz/sim/Util.hh:52-142]()

*   **`worldPose`**: Recursively calculates an entity's pose by multiplying its local `components::Pose` with all `components::ParentEntity` poses until the world root is reached [src/Util.cc:71-97]().
*   **`scopedName`**: Constructs a string like `world/default/model/robot/link/base` by climbing the parent tree and appending type prefixes [src/Util.cc:139-185]().
*   **`entityTypeId`**: Identifies if an entity is a Model, Link, Sensor, etc., by checking for the presence of specific type-defining components like `components::Model` or `components::Link` [src/Util.cc:258-305]().
*   **`normalizePluginName`**: A migration utility that replaces deprecated `ignition::gazebo` namespaces with `gz::sim` [src/Util.cc:207-221]().

For details, see [Utility Functions](#9.2).

## 9.3 Link API

The `gz::sim::Link` class is a "facade" or "wrapper" around an `Entity`. It provides a clean, object-oriented API for interacting with links without manually querying the ECM for components.

### Facade Pattern Example
Instead of manually fetching a `components::Name`, a developer uses the wrapper:
```cpp
// Direct ECM usage
auto name = ecm.Component<components::Name>(entity)->Data();

// Link API usage
Link link(entity);
auto name = link.Name(ecm);
```
Sources: [include/gz/sim/Link.hh:48-66](), [src/Link.cc:84-88]()

Title: Link API Facade Structure
```mermaid
classDiagram
    class Entity {
        uint64_t id
    }
    class Link {
        +Entity() Entity
        +Name(ECM) string
        +WorldPose(ECM) Pose3d
        +SetLinearVelocity(ECM, Vector3d)
        +Valid(ECM) bool
    }
    class Model {
        +Name(ECM) string
        +LinkByName(ECM, string) Entity
    }
    Link --> Entity : wraps
    Link ..> Model : ParentModel()
    Link ..> ECM : queries
```
Sources: [include/gz/sim/Link.hh:67-115](), [src/Link.cc:59-81]()

Similar facade classes exist for `Model`, `Joint`, `World`, `Actor`, `Light`, and `Sensor` [include/gz/sim/Model.hh:60-122](). These classes are also bound to Python via `pybind11`, allowing identical logic in C++ and Python scripts [python/src/gz/sim/Link.cc:32-155]().

For details, see [Link API](#9.3).

## 9.4 SDF World Generation

SDF World Generation handles the serialization of the current simulation state back into an SDF file or string. This is primarily used by the GUI for "Save World As" functionality.

### World Generation Flow
The `SdfGenerator` utility gathers components from the ECM and updates an underlying `sdf::Element` tree.

Title: SDF Serialization Sequence
```mermaid
sequenceDiagram
    participant G as GuiFileHandler
    participant S as SdfGenerator
    participant E as EntityComponentManager
    participant T as Transport Service

    G->>T: Request /world/<W>/generate_world_sdf
    T->>S: generateWorld(ecm)
    S->>E: Query all Entities/Components
    E-->>S: Return Pose, Name, Geometry, etc.
    S->>S: updateWorldElement()
    S-->>G: Return SDF String
    G->>G: Save to Disk
```
Sources: [src/Model.cc:124-131](), [src/Link.cc:213-218]()

*   **`generateWorld`**: The entry point for creating a complete world description from the ECM state.
*   **Include Expansion**: The generator can optionally expand `<include>` tags into full model descriptions using `IncludeUriMap`.
*   **Command Serialization**: The system also handles commands like `SetWorldPoseCmd` and `SetStatic` which are reflected in the generated SDF [src/Model.cc:184-219]().

For details, see [SDF World Generation](#9.4).

---

