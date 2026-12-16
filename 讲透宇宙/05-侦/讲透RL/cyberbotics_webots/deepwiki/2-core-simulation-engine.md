<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 2 Core Simulation Engine · fetched 2026-11-13 -->

# Core Simulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md](docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md)
- [docs/guide/controller-plugin.md](docs/guide/controller-plugin.md)
- [docs/guide/images/fast-button.png](docs/guide/images/fast-button.png)
- [docs/guide/the-user-interface.md](docs/guide/the-user-interface.md)
- [docs/reference/camera.md](docs/reference/camera.md)
- [docs/reference/changelog-r2020.md](docs/reference/changelog-r2020.md)
- [docs/reference/display.md](docs/reference/display.md)
- [docs/reference/images/recognition_segmentation_image.png](docs/reference/images/recognition_segmentation_image.png)
- [docs/reference/lidar.md](docs/reference/lidar.md)
- [docs/reference/rangefinder.md](docs/reference/rangefinder.md)
- [docs/reference/recognition.md](docs/reference/recognition.md)
- [docs/reference/robot.md](docs/reference/robot.md)
- [resources/icons/dark/fast_button.png](resources/icons/dark/fast_button.png)
- [resources/icons/light/fast_button.png](resources/icons/light/fast_button.png)
- [resources/wren/shaders/encode_depth.frag](resources/wren/shaders/encode_depth.frag)
- [resources/wren/shaders/encode_depth.vert](resources/wren/shaders/encode_depth.vert)
- [src/webots/app/WbSelection.cpp](src/webots/app/WbSelection.cpp)
- [src/webots/gui/WbRenderingDeviceWindowFactory.cpp](src/webots/gui/WbRenderingDeviceWindowFactory.cpp)
- [src/webots/nodes/WbBaseNode.cpp](src/webots/nodes/WbBaseNode.cpp)
- [src/webots/nodes/WbBaseNode.hpp](src/webots/nodes/WbBaseNode.hpp)
- [src/webots/nodes/WbFluid.hpp](src/webots/nodes/WbFluid.hpp)
- [src/webots/nodes/WbJoint.cpp](src/webots/nodes/WbJoint.cpp)
- [src/webots/nodes/WbMatter.hpp](src/webots/nodes/WbMatter.hpp)
- [src/webots/nodes/WbRobot.cpp](src/webots/nodes/WbRobot.cpp)
- [src/webots/nodes/WbRobot.hpp](src/webots/nodes/WbRobot.hpp)
- [src/webots/nodes/WbSolid.cpp](src/webots/nodes/WbSolid.cpp)
- [src/webots/nodes/WbSolid.hpp](src/webots/nodes/WbSolid.hpp)
- [src/webots/nodes/utils/WbNodeOperations.cpp](src/webots/nodes/utils/WbNodeOperations.cpp)
- [src/webots/nodes/utils/WbNodeOperations.hpp](src/webots/nodes/utils/WbNodeOperations.hpp)
- [src/webots/nodes/utils/WbNodeUtilities.cpp](src/webots/nodes/utils/WbNodeUtilities.cpp)
- [src/webots/nodes/utils/WbNodeUtilities.hpp](src/webots/nodes/utils/WbNodeUtilities.hpp)
- [src/webots/nodes/utils/WbTemplateManager.cpp](src/webots/nodes/utils/WbTemplateManager.cpp)
- [src/webots/nodes/utils/WbTemplateManager.hpp](src/webots/nodes/utils/WbTemplateManager.hpp)
- [src/webots/scene_tree/WbAddNodeDialog.cpp](src/webots/scene_tree/WbAddNodeDialog.cpp)
- [src/webots/scene_tree/WbAddNodeDialog.hpp](src/webots/scene_tree/WbAddNodeDialog.hpp)
- [src/webots/scene_tree/WbInsertExternProtoDialog.cpp](src/webots/scene_tree/WbInsertExternProtoDialog.cpp)
- [src/webots/scene_tree/WbSceneTree.cpp](src/webots/scene_tree/WbSceneTree.cpp)
- [src/webots/vrml/WbField.cpp](src/webots/vrml/WbField.cpp)
- [src/webots/vrml/WbField.hpp](src/webots/vrml/WbField.hpp)
- [src/webots/vrml/WbMFString.cpp](src/webots/vrml/WbMFString.cpp)
- [src/webots/vrml/WbMFString.hpp](src/webots/vrml/WbMFString.hpp)
- [src/webots/vrml/WbNode.cpp](src/webots/vrml/WbNode.cpp)
- [src/webots/vrml/WbNode.hpp](src/webots/vrml/WbNode.hpp)
- [src/webots/vrml/WbProtoManager.cpp](src/webots/vrml/WbProtoManager.cpp)
- [src/webots/vrml/WbProtoManager.hpp](src/webots/vrml/WbProtoManager.hpp)
- [src/webots/vrml/WbProtoTreeItem.cpp](src/webots/vrml/WbProtoTreeItem.cpp)
- [src/webots/vrml/WbProtoTreeItem.hpp](src/webots/vrml/WbProtoTreeItem.hpp)
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



The Core Simulation Engine is the foundation of Webots, providing the essential building blocks that enable the simulation of robotic systems. It encompasses the physical representation of objects, physics simulation, rendering capabilities, and interfaces for controlling robots.

This page focuses on the internal architecture and components of the simulation engine. For information about robot controllers, see [Robot Control APIs](#3), and for information about the graphical interface, see [Graphical User Interface](#4).

## Overall Architecture

The Webots Core Simulation Engine integrates multiple subsystems to simulate robotic environments. The engine's architecture centers around a scene graph of nodes, with physics and rendering engines operating on those nodes.

**Core Simulation Engine Architecture**

```mermaid
graph TB
    subgraph "Scene Graph Core"
        WbNode["WbNode<br/>Base node class<br/>DEF/USE, fields, hierarchy"]
        WbBaseNode["WbBaseNode<br/>Adds finalization,<br/>ODE & WREN hooks"]
        WbSolid["WbSolid<br/>Physics-enabled nodes<br/>dBodyID, collision"]
        WbRobot["WbRobot<br/>Controller interface<br/>devices, communication"]
    end
    
    subgraph "Physics Subsystem"
        ODE["ODE Physics Engine<br/>dWorldID, dSpaceID"]
        WbPhysics["WbPhysics<br/>Mass, damping"]
        Collision["WbOdeContact<br/>Contact handling"]
    end
    
    subgraph "Rendering Subsystem"
        WREN["WREN Engine<br/>wr_scene, wr_transform"]
        WbWrenContext["WbWrenRenderingContext<br/>Scene management"]
        Materials["WbPbrAppearance<br/>Material properties"]
    end
    
    subgraph "Controller Interface"
        ControllerAPI["libController<br/>wb_robot_*, wb_motor_*"]
        WbDataStream["WbDataStream<br/>IPC messages"]
        Devices["WbDevice hierarchy<br/>WbMotor, WbCamera, etc."]
    end
    
    WbNode --> WbBaseNode
    WbBaseNode --> WbSolid
    WbSolid --> WbRobot
    
    WbSolid --> ODE
    WbSolid --> WbPhysics
    ODE --> Collision
    
    WbBaseNode --> WREN
    WbBaseNode --> WbWrenContext
    WbWrenContext --> Materials
    
    WbRobot --> Devices
    WbRobot --> WbDataStream
    Devices --> ControllerAPI
```

Sources:
- [src/webots/vrml/WbNode.cpp:136-162]()
- [src/webots/nodes/WbBaseNode.cpp:32-51]()
- [src/webots/nodes/WbSolid.cpp:86-165]()
- [src/webots/nodes/WbRobot.cpp:96-159]()

## Scene Representation: The VRML Node System

At the core of Webots' scene representation is a hierarchical node system based on VRML (Virtual Reality Modeling Language). This system provides a structured way to define and manage all entities in the simulation.

### Node Hierarchy

The simulation engine uses a class hierarchy rooted at `WbNode`. Each level adds capabilities:

**Node Class Hierarchy**

```mermaid
flowchart TD
    WbNode["WbNode<br/>mUniqueId, mDefName<br/>mFields, mParameters"]
    WbBaseNode["WbBaseNode<br/>mPreFinalizeCalled<br/>mWrenNode, createWrenObjects()"]
    WbMatter["WbMatter<br/>mName, mModel<br/>isProtoInstance()"]
    WbSolid["WbSolid<br/>mBody (dBodyID)<br/>mOdeMass, mJoint"]
    WbRobot["WbRobot<br/>mDevices, mControllerStarted<br/>mBatterySensor"]
    
    WbNode --> WbBaseNode
    WbBaseNode --> WbMatter
    WbMatter --> WbSolid
    WbSolid --> WbRobot
    
    WbNode --> WbField["WbField<br/>mValue, mAlias"]
    WbField --> SFNode["WbSFNode<br/>Single node field"]
    WbField --> MFNode["WbMFNode<br/>Multiple node field"]
    
    WbNode --> ProtoSystem["PROTO System"]
    ProtoSystem --> WbProtoModel["WbProtoModel<br/>mName, mUrl"]
    ProtoSystem --> WbProtoManager["WbProtoManager<br/>readModel(), findModel()"]
```

**Key Node Classes:**

| Class | Core Members | Key Responsibilities |
|-------|--------------|---------------------|
| `WbNode` | `mUniqueId`, `mFields`, `mDefNode` | Node identity, field storage, DEF/USE mechanism |
| `WbBaseNode` | `mPreFinalizeCalled`, `mWrenNode` | Lifecycle management, rendering hooks |
| `WbMatter` | `mName`, `mModel` | Named entities, PROTO instances |
| `WbSolid` | `mBody` (ODE `dBodyID`), `mOdeMass` | Physics body, mass properties, collision |
| `WbRobot` | `mDevices`, `mControllerStarted` | Device management, controller communication |

Sources:
- [src/webots/vrml/WbNode.hpp:57-98]()
- [src/webots/nodes/WbBaseNode.hpp:1-73]()
- [src/webots/nodes/WbSolid.hpp:1-120]()
- [src/webots/nodes/WbRobot.hpp:44-68]()

### Field System

Each `WbNode` stores properties in `WbField` objects. Fields are strongly typed and can hold single values (SF prefix) or multiple values (MF prefix).

**Field Type Hierarchy:**

| Field Type | Class | Purpose |
|------------|-------|---------|
| Single Value | `WbSFNode`, `WbSFDouble`, `WbSFVector3`, `WbSFRotation` | Store one value |
| Multiple Value | `WbMFNode`, `WbMFDouble`, `WbMFVector3`, `WbMFColor` | Store arrays |

Fields support:
- **Default values**: Defined in `WbFieldModel`
- **Aliases**: PROTO parameter mapping via `IS` keyword
- **Value propagation**: `valueChanged()` signal triggers updates
- **DEF/USE synchronization**: Changes in DEF nodes propagate to USE nodes

The field system is central to PROTO parameter handling and scene tree editing.

Sources:
- [src/webots/vrml/WbField.cpp:15-39]()
- [src/webots/vrml/WbNode.cpp:486-556]()

### PROTO System

The PROTO system enables parametric node templates. `WbProtoManager` coordinates PROTO loading and instantiation.

**PROTO Management Flow:**

```mermaid
flowchart LR
    ProtoFile[".proto file"] --> Tokenizer["WbTokenizer<br/>tokenizeFile()"]
    Tokenizer --> Reader["WbProtoManager<br/>readModel()"]
    Reader --> Model["WbProtoModel<br/>mParameters, mUrl"]
    Model --> Instance["WbNode::createProtoInstance()"]
    Instance --> NodeTree["Node hierarchy<br/>with parameters"]
    
    NodeTree --> Regenerate["Template regeneration<br/>WbTemplateManager"]
    Regenerate -.->|"on parameter change"| Instance
```

Key classes:
- `WbProtoManager`: Discovers and loads PROTO definitions from project/world/system paths
- `WbProtoModel`: Stores PROTO structure (parameters, base node, field mappings)
- `WbTemplateManager`: Handles PROTO regeneration when parameters change

Sources:
- [src/webots/vrml/WbProtoManager.cpp:42-73]()
- [src/webots/vrml/WbProtoManager.hpp:1-29]()
- [src/webots/nodes/utils/WbTemplateManager.cpp:45-50]()

## Physics Simulation

Webots integrates ODE (Open Dynamics Engine) for rigid body dynamics. Each `WbSolid` maintains an ODE `dBodyID` and associated geometries.

### ODE Integration Architecture

**Physics System Components:**

```mermaid
flowchart TB
    subgraph "ODE Core"
        dWorldID["dWorldID<br/>Global physics world"]
        dSpaceID["dSpaceID<br/>Collision space"]
        dBodyID["dBodyID<br/>Rigid body"]
        dGeomID["dGeomID<br/>Collision geometry"]
        dJointID["dJointID<br/>Constraints"]
    end
    
    subgraph "Webots Wrappers"
        WbSolid["WbSolid<br/>mBody: dBodyID<br/>mOdeMass: dMass*"]
        WbPhysics["WbPhysics<br/>mMass, mDensity<br/>mCenterOfMass"]
        WbJoint["WbJoint<br/>mJoint: dJointID<br/>mPosition, mOdePositionOffset"]
        WbOdeGeomData["WbOdeGeomData<br/>Collision properties<br/>stored in dGeom user data"]
        WbOdeContact["WbOdeContact<br/>Contact point handling<br/>dContact, surface params"]
    end
    
    WbSolid --> dBodyID
    WbSolid --> dGeomID
    WbSolid --> WbPhysics
    WbJoint --> dJointID
    WbJoint --> WbSolid
    dGeomID --> WbOdeGeomData
    dSpaceID --> dGeomID
    dWorldID --> dBodyID
    dWorldID --> dJointID
```

### Physics Lifecycle

The physics simulation follows these steps each frame:

| Phase | Function | Actions |
|-------|----------|---------|
| **Pre-step** | `WbSolid::prePhysicsStep()` | Apply motor forces, update kinematic objects |
| **ODE step** | `dWorldStep()` | Compute dynamics, detect collisions |
| **Post-step** | `WbSolid::postPhysicsStep()` | Read positions/velocities, update transformations |

### Key Physics Classes

**WbSolid Physics Members:**

```cpp
dBodyID mBody;              // ODE rigid body
dMass *mOdeMass;            // Mass distribution
dJointID mJoint;            // Fixed joint to parent (if kinematic)
WbVector3 mCenterOfMass;    // Center of mass in local coords
```

**WbJoint Types:**

- `WbHingeJoint`: Single-axis rotation (`dHingeJoint`)
- `WbHinge2Joint`: Two-axis rotation (`dHinge2Joint`)
- `WbBallJoint`: Three-axis rotation (`dBallJoint`)
- `WbSliderJoint`: Linear translation (`dSliderJoint`)

Each joint type wraps an ODE joint constraint and provides:
- Position/velocity limits via `WbJointParameters`
- Motor control via `WbMotor` (force, velocity, position targets)
- Sensor feedback via `WbPositionSensor`, `WbBrake`

Sources:
- [src/webots/nodes/WbSolid.cpp:86-165]()
- [src/webots/nodes/WbJoint.cpp:34-60]()
- [src/webots/nodes/WbSolid.cpp:680-710]()

## Controller API

Controllers run as separate processes and communicate with Webots via inter-process communication (IPC). The `WbRobot` class orchestrates this communication.

### Controller Communication Protocol

**Message Flow:**

```mermaid
sequenceDiagram
    participant Ctrl as "Controller Process<br/>(C/Python/Java)"
    participant LibCtrl as "libController<br/>wb_robot_*"
    participant Socket as "TCP/Named Pipe<br/>IPC channel"
    participant WbRobot as "WbRobot<br/>handleMessage()"
    participant WbDevice as "WbDevice<br/>(Motor, Sensor)"
    
    Ctrl->>LibCtrl: wb_robot_init()
    LibCtrl->>Socket: Connect to Webots
    Socket->>WbRobot: Initialize handshake
    WbRobot->>LibCtrl: Send device list + tags
    
    loop Control Loop
        Ctrl->>LibCtrl: wb_robot_step(32)
        LibCtrl->>Socket: C_ROBOT_STEP (duration=32)
        Socket->>WbRobot: Process step request
        
        Note over WbRobot,WbDevice: Physics step + sensor updates
        
        Ctrl->>LibCtrl: wb_motor_set_position(motor, 1.5)
        LibCtrl->>Socket: C_MOTOR_SET_POSITION (tag, value)
        Socket->>WbRobot: Route to device
        WbRobot->>WbDevice: motor->setTargetPosition(1.5)
        
        WbDevice->>WbRobot: Return updated sensor values
        WbRobot->>Socket: Package sensor data
        Socket->>LibCtrl: Sensor response
        LibCtrl->>Ctrl: wb_robot_step() returns
        
        Ctrl->>LibCtrl: wb_distance_sensor_get_value(ds)
        LibCtrl-->>Ctrl: Return cached value
    end
    
    Ctrl->>LibCtrl: wb_robot_cleanup()
    LibCtrl->>Socket: Disconnect
```

### WbRobot Device Management

**Device Lifecycle in WbRobot:**

| Method | Purpose |
|--------|---------|
| `addDevices(WbNode*)` | Recursively discovers devices in robot hierarchy |
| `assignDeviceTags(bool)` | Assigns unique integer tags to devices |
| `findDevice(WbDeviceTag)` | Looks up device by tag for message routing |
| `writeDeviceConfigure()` | Sends device configuration to controller |

Each device has a unique tag (integer ID) used in protocol messages. Controller API functions use these tags to identify devices.

**Key Message Types:**

| Message | Constant | Direction | Purpose |
|---------|----------|-----------|---------|
| Step | `C_ROBOT_STEP` | Ctrl → Webots | Advance simulation |
| Configure | `C_CONFIGURE` | Webots → Ctrl | Send device info |
| Motor command | `C_MOTOR_SET_*` | Ctrl → Webots | Actuate motor |
| Sensor request | `C_*_ENABLE` | Ctrl → Webots | Enable sensor updates |
| Sensor data | (varies) | Webots → Ctrl | Return sensor values |

Sources:
- [src/webots/nodes/WbRobot.cpp:638-648]()
- [src/webots/nodes/WbRobot.cpp:759-766]()
- [docs/reference/robot.md:126-256]()

## Rendering System

Webots uses WREN (Webots Rendering Engine) for OpenGL-based rendering. Each `WbBaseNode` creates WREN objects in `createWrenObjects()`.

### WREN Architecture

**Rendering Object Hierarchy:**

```mermaid
flowchart TB
    subgraph "WREN C API"
        WrScene["wr_scene<br/>Root scene graph"]
        WrTransform["wr_transform<br/>Position/rotation<br/>parent-child hierarchy"]
        WrRenderable["wr_renderable<br/>Drawable object<br/>mesh + material"]
        WrStaticMesh["wr_static_mesh<br/>Vertex/index buffers"]
        WrMaterial["wr_material<br/>Shaders, textures<br/>PBR properties"]
        WrTexture["wr_texture<br/>Image data"]
    end
    
    subgraph "Webots Integration"
        WbWrenContext["WbWrenRenderingContext<br/>Singleton manages wr_scene"]
        WbBaseNode["WbBaseNode<br/>mWrenNode: WrTransform*<br/>createWrenObjects()"]
        WbGeometry["WbGeometry<br/>creates wr_static_mesh"]
        WbPbrAppearance["WbPbrAppearance<br/>creates wr_material<br/>PBR shader configuration"]
        WbImageTexture["WbImageTexture<br/>creates wr_texture<br/>loads image files"]
    end
    
    WbWrenContext --> WrScene
    WbBaseNode --> WrTransform
    WbGeometry --> WrStaticMesh
    WbGeometry --> WrRenderable
    WbPbrAppearance --> WrMaterial
    WbImageTexture --> WrTexture
    WrRenderable --> WrStaticMesh
    WrRenderable --> WrMaterial
    WrMaterial --> WrTexture
    WrTransform --> WrRenderable
```

### Rendering Lifecycle

Each `WbBaseNode` follows this rendering lifecycle:

| Method | Called When | Actions |
|--------|-------------|---------|
| `createWrenObjects()` | Node finalized | Creates `WrTransform`, adds to parent's WREN node |
| `updateTransform()` | Position/rotation changes | Updates `WrTransform` matrix |
| `updateAppearance()` | Material changes | Updates `WrMaterial` properties |
| Destructor | Node deleted | Calls `wr_node_delete()` on WREN objects |

### Key Rendering Classes

**WbWrenRenderingContext (Singleton):**
- Manages global `wr_scene` instance
- Provides viewport/camera control
- Handles optional rendering modes (contact points, bounding objects, etc.)

**WbPbrAppearance:**
- Implements Physically Based Rendering materials
- Fields: `baseColor`, `roughness`, `metalness`, `emissiveColor`
- Creates WREN material with PBR shader

**WbCamera:**
- Renders to offscreen texture
- Provides `wb_camera_get_image()` API
- Supports depth buffer access for range sensors
- Handles recognition system (object segmentation)

Sources:
- [src/webots/nodes/WbBaseNode.cpp:74-86]()
- [src/webots/wren/WbWrenRenderingContext.hpp:1-50]()
- [docs/reference/camera.md:1-44]()

## Simulation Loop and Integration

The simulation engine advances in discrete time steps (`WorldInfo.basicTimeStep`). Each step integrates physics, sensors, rendering, and controller communication.

### Main Simulation Step

**Simulation Step Flow:**

```mermaid
flowchart TD
    StepStart["WbSimulationState::step()"] --> PrePhysics["Call prePhysicsStep() on all nodes"]
    
    PrePhysics --> SolidPrePhysics["WbSolid::prePhysicsStep()<br/>- Apply motor forces<br/>- Update kinematic positions"]
    SolidPrePhysics --> RobotPrePhysics["WbRobot::prePhysicsStep()<br/>- Process controller commands<br/>- Set motor targets"]
    
    RobotPrePhysics --> OdeStep["dWorldStep(basicTimeStep)<br/>ODE computes dynamics"]
    
    OdeStep --> PostPhysics["Call postPhysicsStep() on all nodes"]
    PostPhysics --> SolidPostPhysics["WbSolid::postPhysicsStep()<br/>- Read ODE body state<br/>- Update WbPose transform"]
    SolidPostPhysics --> RobotPostPhysics["WbRobot::postPhysicsStep()<br/>- Update sensors<br/>- Send data to controller"]
    
    RobotPostPhysics --> UpdateWren["Update WREN scene<br/>updateTransform() on modified nodes"]
    UpdateWren --> RenderFrame["Render frame if needed"]
    RenderFrame --> StepEnd["Step complete"]
```

### Node Lifecycle

Nodes follow a strict initialization sequence:

| Phase | Method | Purpose |
|-------|--------|---------|
| **1. Construction** | Constructor | Create object, call `init()` |
| **2. Field reading** | `readFields()` | Parse VRML/PROTO fields from tokenizer |
| **3. Pre-finalize** | `preFinalize()` | Setup child nodes, create ODE/WREN objects |
| **4. Post-finalize** | `postFinalize()` | Connect signals, finalize configuration |
| **5. Creation complete** | `setCreationCompleted()` | Enable updates, node is fully initialized |

**Node Insertion via WbNodeOperations:**

```mermaid
flowchart LR
    Request["User adds node<br/>(GUI or Supervisor API)"] --> ValidateField["WbNodeUtilities::<br/>isAllowedToInsert()"]
    ValidateField --> CreateNode["WbNode::createProtoInstance()<br/>or construct base node"]
    CreateNode --> InitNode["WbNodeOperations::<br/>initNewNode()"]
    InitNode --> InsertField["Insert into parent field<br/>WbMFNode::insertItem()"]
    InsertField --> Finalize["baseNode->finalize()"]
    Finalize --> UpdateDict["WbDictionary::<br/>update() for DEF/USE"]
    UpdateDict --> SignalAdd["emit nodeAdded(node)"]
```

Sources:
- [src/webots/nodes/WbSolid.cpp:680-710]()
- [src/webots/nodes/WbRobot.cpp:680-710]()
- [src/webots/nodes/utils/WbNodeOperations.cpp:217-278]()
- [src/webots/nodes/WbBaseNode.cpp:79-86]()

## Scene Editing and Runtime Modification

The simulation engine supports runtime scene modification through `WbNodeOperations` and the Scene Tree GUI.

### Node Operations

**WbNodeOperations (Singleton):**

Key operations managed:

| Method | Purpose | Triggers |
|--------|---------|----------|
| `importNode()` | Insert node from string/file | GUI "Add Node" or `wb_supervisor_field_import_*` |
| `deleteNode()` | Remove node from scene | GUI delete or `wb_supervisor_node_remove()` |
| `updateDictionary()` | Rebuild DEF/USE map | After node insertion/deletion |
| `resolveSolidNameClashIfNeeded()` | Ensure unique `WbSolid` names | After insertion |

**Template Regeneration:**

PROTO instances regenerate when template-triggering parameters change:

```mermaid
flowchart TD
    ParamChange["Parameter field changed"] --> CheckTemplate["Is field a template regenerator?<br/>WbNodeUtilities::isTemplateRegeneratorField()"]
    CheckTemplate -->|Yes| FindProto["Find containing PROTO<br/>WbVrmlNodeUtilities::findUpperTemplate()"]
    FindProto --> Regenerate["WbTemplateManager::<br/>regenerateTemplate()"]
    Regenerate --> SaveState["Save field values"]
    SaveState --> Destroy["Delete old node tree"]
    Destroy --> Recreate["Re-instantiate PROTO<br/>with new parameter"]
    Recreate --> RestoreState["Restore non-template fields"]
    RestoreState --> UpdateGUI["Update Scene Tree GUI"]
```

### DEF/USE Synchronization

The DEF/USE mechanism allows node reuse:

- **DEF node**: Original definition (`mDefName` set)
- **USE node**: Reference to DEF (`mUseName` set, `mDefNode` points to original)

When a DEF node's field changes:
1. `WbNode::notifyFieldChanged()` detects change
2. Finds all USE nodes via `mUseNodes` list
3. Calls `copyValueFrom()` on corresponding USE node field
4. Updates both DEF and USE in scene

Sources:
- [src/webots/nodes/utils/WbNodeOperations.cpp:99-215]()
- [src/webots/vrml/WbNode.cpp:684-738]()
- [src/webots/nodes/utils/WbTemplateManager.cpp:45-150]()

## Conclusion

The Core Simulation Engine provides the foundation for Webots' robotics simulation capabilities. By integrating scene representation, physics simulation, controller interfaces, and rendering, it enables realistic and flexible robot simulations.

The modular architecture allows for extensibility at various levels, from creating custom robot models with the PROTO system to implementing specialized controllers and visualization tools.

Understanding the Core Simulation Engine is essential for advanced usage of Webots, particularly when developing custom robots, controllers, and simulation environments.

---

