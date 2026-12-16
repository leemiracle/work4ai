<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 5 Objects and Physics · fetched 2026-11-13 -->

# Objects and Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/base_class/base_object.py](metadrive/base_class/base_object.py)
- [metadrive/component/traffic_participants/base_traffic_participant.py](metadrive/component/traffic_participants/base_traffic_participant.py)
- [metadrive/component/traffic_participants/cyclist.py](metadrive/component/traffic_participants/cyclist.py)
- [metadrive/component/traffic_participants/pedestrian.py](metadrive/component/traffic_participants/pedestrian.py)
- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/examples/run_scenario_online_env.py](metadrive/examples/run_scenario_online_env.py)
- [metadrive/tests/test_env/test_metadrive_env.py](metadrive/tests/test_env/test_metadrive_env.py)
- [metadrive/tests/test_env/test_scenario_online_env.py](metadrive/tests/test_env/test_scenario_online_env.py)
- [metadrive/tests/test_env/test_waymo_env.py](metadrive/tests/test_env/test_waymo_env.py)
- [metadrive/tests/test_functionality/test_nondeterminism.py](metadrive/tests/test_functionality/test_nondeterminism.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)
- [metadrive/tests/vis_functionality/vis_pedestrian.py](metadrive/tests/vis_functionality/vis_pedestrian.py)

</details>



This document explains the object system in MetaDrive: how physical entities are created, configured, and simulated. It covers the base object architecture, physics integration via Bullet Physics, and specialized object types including vehicles and traffic participants.

For information about how objects are spawned and managed at runtime, see the Manager System [3.4](#3.4). For rendering and visual aspects, see Sensors and Observations [6](#6). For map-related objects like roads and lanes, see Maps and Terrain [7](#7).

---

## Object System Architecture

MetaDrive's object system bridges Panda3D's scene graph (for rendering) with Bullet Physics (for simulation). Every physical entity in the simulation inherits from `BaseObject`, which provides:

1. **Scene graph integration** via `NodePath` (Panda3D's scene graph node)
2. **Physics simulation** via `BulletBodyNode` (Bullet Physics rigid body)
3. **Lifecycle management** (spawn, attach, detach, destroy)
4. **State management** (position, velocity, heading, etc.)

**Class Hierarchy:**
```
BaseObject (base_class/base_object.py)
├── BaseVehicle (component/vehicle/base_vehicle.py)
│   ├── DefaultVehicle
│   ├── XLVehicle
│   └── ...
├── BaseTrafficParticipant (component/traffic_participants/base_traffic_participant.py)
│   ├── Pedestrian
│   ├── Cyclist
│   └── BoundingBox variants
└── Other objects (traffic lights, barriers, etc.)
```

**Object Lifecycle Diagram:**

```mermaid
graph TB
    subgraph "Creation"
        A["engine.spawn_object()"] --> B["BaseObject.__init__()"]
        B --> C["Create NodePath(name)"]
        B --> D["Initialize PhysicsNodeList"]
    end
    
    subgraph "Physics Setup"
        C --> E["_create_vehicle_chassis()"]
        E --> F["BulletBodyNode/BulletVehicle"]
        F --> G["add_body(physics_body)"]
        G --> H["dynamic_nodes.append()"]
    end
    
    subgraph "World Attachment"
        H --> I["attach_to_world(parent_np, physics_world)"]
        I --> J["origin.reparentTo(parent_np)"]
        I --> K["dynamic_nodes.attach_to_physics_world()"]
        I --> L["static_nodes.attach_to_physics_world()"]
    end
    
    subgraph "Simulation"
        L --> M["Object in scene"]
        M --> N["Physics step"]
        M --> O["Rendering"]
    end
    
    subgraph "Cleanup"
        M --> P["detach_from_world()"]
        P --> Q["destroy()"]
        Q --> R["Clear nodes, release memory"]
    end
```

Sources: [metadrive/base_class/base_object.py:103-257](), [metadrive/engine/base_engine.py:126-164]()

---

## BaseObject: Core Entity Class

`BaseObject` ([metadrive/base_class/base_object.py:103-257]()) is the foundation for all physical entities. It manages the dual representation required for simulation:

### Rendering vs Physics Representation

Every object maintains two parallel representations:

| Aspect | Rendering (Panda3D) | Physics (Bullet) |
|--------|---------------------|------------------|
| **Data Structure** | `NodePath` (scene graph node) | `BulletBodyNode` or `BulletVehicle` |
| **Purpose** | Visual appearance, camera culling | Collision detection, dynamics |
| **Coordinate System** | `self.origin` (NodePath) | `self._body` (BulletBodyNode) |
| **Update Method** | Scene graph traversal | `physics_world.doPhysics()` |

**Key Properties:**

```python
# Rendering
self.origin: NodePath          # Scene graph node for this object
self._node_path_list: List     # All NodePaths created by this object

# Physics
self._body: BulletBodyNode     # Physics body (or None if no physics)
self.dynamic_nodes: PhysicsNodeList  # Nodes in dynamic_world (collide)
self.static_nodes: PhysicsNodeList   # Nodes in static_world (sensors)
```

Sources: [metadrive/base_class/base_object.py:127-160]()

### PhysicsNodeList

`PhysicsNodeList` ([metadrive/base_class/base_object.py:63-101]()) manages the lifecycle of physics nodes:

```mermaid
graph LR
    A["PhysicsNodeList"] --> B["dynamic_nodes"]
    A --> C["static_nodes"]
    
    B --> D["attach_to_physics_world(dynamic_world)"]
    B --> E["detach_from_physics_world(dynamic_world)"]
    
    C --> F["attach_to_physics_world(static_world)"]
    C --> G["detach_from_physics_world(static_world)"]
    
    D --> H["Objects collide with each other"]
    F --> I["Sensors (raycasts, sweeps)"]
```

**Dynamic vs Static Worlds:**
- **Dynamic World**: Objects that collide and interact (vehicles, pedestrians, barriers)
- **Static World**: Sensors and query-only objects (lidars, detectors)

The separation enables efficient collision detection without sensors interfering with vehicle dynamics.

Sources: [metadrive/base_class/base_object.py:63-101](), [metadrive/engine/core/physics_world.py]()

### Object Lifecycle Methods

**Spawning:**
```python
# In BaseEngine
obj = self.spawn_object(
    object_class=BaseVehicle,
    random_seed=123,
    name="agent_0",
    position=[10, 20],
    heading=0.5
)
```

The spawn process:
1. Check `_dying_objects` pool for recycled instance ([metadrive/engine/base_engine.py:138-143]())
2. If none available, create new instance: `obj = object_class(**kwargs)`
3. Register in `_spawned_objects` dict
4. Assign unique color for instance segmentation ([metadrive/engine/base_engine.py:155-162]())
5. Call `obj.attach_to_world(worldNP, physics_world)`

**Attachment:**
```python
def attach_to_world(self, parent_node_path, physics_world):
    self.origin.reparentTo(parent_node_path)  # Scene graph
    self.dynamic_nodes.attach_to_physics_world(physics_world.dynamic_world)
    self.static_nodes.attach_to_physics_world(physics_world.static_world)
```

**Detachment (for recycling):**
```python
def detach_from_world(self, physics_world):
    self.origin.detachNode()  # Remove from scene graph
    self.dynamic_nodes.detach_from_physics_world(physics_world.dynamic_world)
    self.static_nodes.detach_from_physics_world(physics_world.static_world)
    # Object still in memory, can be reused
```

**Destruction (permanent):**
```python
def destroy(self):
    self.detach_from_world(engine.physics_world)
    self.origin.removeNode()
    self.dynamic_nodes.destroy_node_list()
    self.static_nodes.destroy_node_list()
    clear_node_list(self._node_path_list)  # Clean all NodePaths
```

Sources: [metadrive/base_class/base_object.py:218-283](), [metadrive/engine/base_engine.py:126-164]()

### Coordinate Systems and Transformations

MetaDrive uses two coordinate conventions:

**MetaDrive Convention (user-facing):**
- X-axis: forward
- Y-axis: left
- Z-axis: up
- Heading: radians, 0 = +X direction

**Panda3D Convention (internal):**
- X-axis: right
- Y-axis: forward  
- Z-axis: up
- Heading (H): degrees, 0 = +Y direction

**Conversion Functions:**
```python
# Position conversion
panda_vector(metadrive_pos, height)  # [x, y] -> LVector3(y, x, height)
metadrive_vector(panda_pos)          # LVector3(y, x, z) -> [x, y]

# Heading conversion  
panda_heading(metadrive_theta)       # radians -> degrees, with axis swap
# Implemented in: metadrive/utils/coordinates_shift.py
```

**Key Methods:**
```python
# Position
obj.set_position([x, y], height=None)  # MetaDrive coords
obj.position -> np.array([x, y])       # MetaDrive coords

# Heading
obj.set_heading_theta(theta_rad, in_rad=True)  # MetaDrive convention
obj.heading_theta -> float                      # Radians
obj.heading -> np.array([cos(θ), sin(θ)])      # Unit vector

# Velocity
obj.set_velocity(direction, value=None, in_local_frame=False)
obj.velocity -> np.array([vx, vy])    # m/s, MetaDrive coords
obj.speed -> float                     # Scalar speed in m/s
```

Sources: [metadrive/base_class/base_object.py:289-399](), [metadrive/utils/coordinates_shift.py]()

---

## Collision Detection and Physics Properties

### Collision Groups

MetaDrive uses Bullet's collision groups ([metadrive/constants.py:128-243]()) to control which objects can collide:

**Collision Group Enumeration:**

```mermaid
graph TB
    subgraph "CollisionGroup Bitmasks"
        V["Vehicle<br/>BitMask32.bit(1)"]
        T["Terrain<br/>BitMask32.bit(2)"]
        B["BrokenLaneLine<br/>BitMask32.bit(3)"]
        O["TrafficObject<br/>BitMask32.bit(4)"]
        L["LaneSurface<br/>BitMask32.bit(5)"]
        S["Sidewalk<br/>BitMask32.bit(6)"]
        C["ContinuousLaneLine<br/>BitMask32.bit(7)"]
        I["InvisibleWall<br/>BitMask32.bit(8)"]
        D["LidarBroadDetector<br/>BitMask32.bit(9)"]
        P["TrafficParticipants<br/>BitMask32.bit(10)"]
        X["Crosswalk<br/>BitMask32.bit(11)"]
    end
```

**Collision Rules Matrix (selected):**
| Group 1 | Group 2 | Collide? | Purpose |
|---------|---------|----------|---------|
| Vehicle | Vehicle | ✅ Yes | Vehicle-vehicle crashes |
| Vehicle | Terrain | ✅ Yes | Out-of-road detection |
| Vehicle | ContinuousLaneLine | ✅ Yes | Line-crossing detection |
| Vehicle | TrafficParticipants | ✅ Yes | Hit pedestrians/cyclists |
| Terrain | Terrain | ❌ No | Terrain self-collision off |
| LidarBroadDetector | Vehicle | ✅ Yes | Lidar sensing |
| BrokenLaneLine | Vehicle | ✅ Yes | Lane detection (allowed) |

**Setting Collision Masks:**
```python
class BaseVehicle(BaseObject):
    COLLISION_MASK = CollisionGroup.Vehicle  # What group this belongs to
    
    def add_body(self, physics_body):
        super().add_body(physics_body)
        self._body.setIntoCollideMask(self.COLLISION_MASK)
```

The collision rules are configured once during engine initialization:
```python
# In PhysicsWorld.__init__:
CollisionGroup.set_collision_rule(dynamic_world)
```

Sources: [metadrive/constants.py:128-243](), [metadrive/engine/core/physics_world.py]()

### Collision Callbacks

When objects collide, a callback is triggered ([metadrive/engine/core/collision_callback.py]()):

```mermaid
graph LR
    A["Physics Step"] --> B["Collision Detected"]
    B --> C["collision_callback()"]
    C --> D["Get node0, node1"]
    D --> E["Update object state"]
    E --> F["obj.crash_vehicle=True"]
    E --> G["obj.crash_sidewalk=True"]
    E --> H["obj.contact_results.add()"]
```

**Example Collision State Update:**
```python
# In BaseVehicleState (BaseVehicle inherits this)
self.crash_vehicle = False
self.crash_human = False  
self.crash_object = False
self.crash_sidewalk = False
self.crash_building = False
self.on_yellow_continuous_line = False
self.on_white_continuous_line = False
# These are set to True in _state_check() after contactTest()
```

The collision callback populates these flags, which are then used in reward/termination functions.

Sources: [metadrive/component/vehicle/base_vehicle.py:35-62](), [metadrive/engine/core/collision_callback.py]()

### Physics Properties

Objects define their physical characteristics through class attributes:

```python
class BaseVehicle(BaseObject):
    MASS = None  # kg (set by subclass)
    COLLISION_MASK = CollisionGroup.Vehicle
    
class Pedestrian(BaseTrafficParticipant):
    MASS = 70  # kg
    RADIUS = 0.35  # meters
    HEIGHT = 1.75  # meters
```

**Common Physics Operations:**
```python
# Mass and gravity
obj._body.setMass(70.0)
obj._body.setGravity(LVector3(0, 0, -9.81))
obj.disable_gravity()  # Set gravity to (0,0,0)

# Friction
obj._body.set_friction(0.9)  # Tire-road friction
obj._body.set_anisotropic_friction(LVector3(0., 0., 0.))  # Directional

# Damping (resistance)
obj._body.setLinearDamping(0.01)
obj._body.setAngularDamping(0.01)

# Static vs dynamic
obj.set_static(True)  # Make immovable (infinite mass)
```

Sources: [metadrive/base_class/base_object.py:112-114](), [metadrive/component/traffic_participants/base_traffic_participant.py:12-63]()

---

## BaseVehicle: Vehicle Physics

`BaseVehicle` ([metadrive/component/vehicle/base_vehicle.py:64-1012]()) extends `BaseObject` with vehicle-specific physics using Bullet's `BulletVehicle` class, which provides realistic wheeled vehicle dynamics.

### Vehicle Architecture

**Vehicle Components Diagram:**

```mermaid
graph TB
    subgraph "BaseVehicle Structure"
        A["BaseVehicle"]
        A --> B["self.system: BulletVehicle"]
        A --> C["self.chassis: BulletBodyNode"]
        A --> D["self.wheels: List[BulletWheel]"]
        A --> E["self.origin: NodePath"]
        
        B --> F["Physics simulation"]
        C --> G["Chassis collision shape<br/>BulletBoxShape"]
        D --> H["4 wheels (FL, FR, RL, RR)"]
        E --> I["Visual model<br/>(car.gltf)"]
    end
    
    subgraph "Control Inputs"
        J["action=[steering, throttle]"]
        J --> K["set_action()"]
        K --> L["setSteeringValue(steering*max_steering)"]
        K --> M["applyEngineForce(throttle*max_force)"]
    end
    
    subgraph "State Outputs"
        F --> N["velocity"]
        F --> O["position"]
        F --> P["heading"]
        F --> Q["wheel states"]
    end
```

Sources: [metadrive/component/vehicle/base_vehicle.py:115-196]()

### Vehicle Initialization

**Chassis Creation:**
```python
def _create_vehicle_chassis(self):
    # Create rigid body node
    chassis = BaseRigidBodyNode(self.name, MetaDriveType.VEHICLE)
    
    # Add box collision shape
    chassis_shape = BulletBoxShape(
        Vec3(self.WIDTH/2, self.LENGTH/2, self.HEIGHT/2)
    )
    chassis.addShape(chassis_shape, TransformState.makePos(Vec3(0, 0, self.HEIGHT/2)))
    
    # Create BulletVehicle wrapper
    vehicle_chassis = BulletVehicle(physics_world.dynamic_world, chassis)
    vehicle_chassis.setCoordinateSystem(ZUp)  # Z is up
    
    return vehicle_chassis
```

**Wheel Creation:**
```python
def _create_wheel(self):
    wheels = []
    # Front left, front right, rear left, rear right
    positions = [
        Vec3(LATERAL_TIRE_TO_CENTER, FRONT_WHEELBASE, axis_height),
        Vec3(-LATERAL_TIRE_TO_CENTER, FRONT_WHEELBASE, axis_height),
        Vec3(LATERAL_TIRE_TO_CENTER, -REAR_WHEELBASE, axis_height),
        Vec3(-LATERAL_TIRE_TO_CENTER, -REAR_WHEELBASE, axis_height)
    ]
    
    for pos, is_front, is_left in zip(positions, ...):
        wheel = self.system.createWheel()
        wheel.setChassisConnectionPointCs(pos)
        wheel.setFrontWheel(is_front)
        wheel.setWheelRadius(TIRE_RADIUS)
        wheel.setSuspensionStiffness(40)
        wheel.setFrictionSlip(wheel_friction)  # Tire grip
        wheels.append(wheel)
    
    return wheels
```

Sources: [metadrive/component/vehicle/base_vehicle.py:614-723]()

### Action Application

Actions are applied through steering and throttle/brake:

```python
def _set_action(self, action):
    if action is None:
        return
    
    steering = action[0]  # [-1, 1]
    throttle_brake = action[1]  # [-1, 1]
    
    # Apply steering to front wheels
    self.system.setSteeringValue(steering * self.max_steering, 0)  # Front left
    self.system.setSteeringValue(steering * self.max_steering, 1)  # Front right
    
    # Apply throttle/brake
    self._apply_throttle_brake(throttle_brake)
```

**Throttle/Brake Logic:**
```python
def _apply_throttle_brake(self, throttle_brake):
    for wheel_index in range(4):
        if throttle_brake >= 0:  # Forward
            self.system.setBrake(2.0, wheel_index)  # Light brake
            if self.speed_km_h > self.max_speed_km_h:
                self.system.applyEngineForce(0.0, wheel_index)  # Speed limit
            else:
                self.system.applyEngineForce(
                    max_engine_force * throttle_brake, wheel_index
                )
        else:  # Braking (or reverse if enabled)
            if self.enable_reverse:
                self.system.applyEngineForce(max_engine_force * throttle_brake, wheel_index)
            else:
                self.system.setBrake(abs(throttle_brake) * max_brake_force, wheel_index)
```

Sources: [metadrive/component/vehicle/base_vehicle.py:472-521]()

### State Checking

Each step, vehicles check their collision state:

```python
def _state_check(self):
    # Check collisions with physics world
    result_1 = self.engine.physics_world.static_world.contactTest(self.chassis.node())
    result_2 = self.engine.physics_world.dynamic_world.contactTest(self.chassis.node())
    
    for contact in result_1.getContacts() + result_2.getContacts():
        node0 = contact.getNode0()
        node1 = contact.getNode1()
        node = node0 if node1.getName() == MetaDriveType.VEHICLE else node1
        name = node.getName()
        
        # Set state flags based on collision type
        if name == MetaDriveType.LINE_SOLID_SINGLE_WHITE:
            self.on_white_continuous_line = True
        elif name == MetaDriveType.VEHICLE:
            self.crash_vehicle = True
        elif name == MetaDriveType.PEDESTRIAN:
            self.crash_human = True
        # ... etc
```

This state information is used by:
- Reward functions (penalty for crashes)
- Termination functions (episode ends on crash)
- Observation (collision flags in state)

Sources: [metadrive/component/vehicle/base_vehicle.py:751-848]()

### Vehicle Step Pipeline

**Before Step:**
```python
def before_step(self, action):
    self._init_step_info()  # Reset collision flags
    action, step_info = self._preprocess_action(action)  # Clip to [-1, 1]
    
    # Save previous state
    self.last_position = self.position
    self.last_velocity = self.velocity
    self.last_speed = self.speed
    
    # Apply action to physics
    self._set_action(action)
    
    return step_info
```

**After Step:**
```python
def after_step(self):
    # Update navigation
    if self.navigation:
        self.navigation.update_localization(self)
    
    # Check collisions
    self._state_check()
    
    # Update lateral distances
    self.update_dist_to_left_right()
    
    # Calculate energy consumption
    step_energy, episode_energy = self._update_energy_consumption()
    
    # Update overtake statistics
    step_info = self._update_overtake_stat()
    
    return step_info
```

Sources: [metadrive/component/vehicle/base_vehicle.py:210-278]()

---

## Traffic Participants

Traffic participants are non-vehicle entities like pedestrians and cyclists. They use simpler physics models than vehicles.

### Pedestrian

`Pedestrian` ([metadrive/component/traffic_participants/pedestrian.py:16-135]()) represents walking humans:

**Physical Properties:**
```python
class Pedestrian(BaseTrafficParticipant):
    MASS = 70  # kg
    TYPE_NAME = MetaDriveType.PEDESTRIAN
    COLLISION_MASK = CollisionGroup.TrafficParticipants
    RADIUS = 0.35  # meters (cylindrical shape)
    HEIGHT = 1.75  # meters
    SPEED_LIST = [0.4, 1.2]  # m/s (standing, walking)
```

**Collision Shape:**
```python
# Cylinder for pedestrian body
n = BaseRigidBodyNode(self.name, self.TYPE_NAME)
self.add_body(n)
self.body.addShape(BulletCylinderShape(self.RADIUS, self.HEIGHT))
```

**Animation System:**
The pedestrian model includes walk animation that changes based on speed:

```python
def set_velocity(self, direction, value=None, in_local_frame=False):
    # Calculate speed
    speed = norm(direction[0], direction[1]) if value is None else value
    
    # Choose animation speed
    speed_model_index = self.get_speed_model(target_speed=speed)
    if speed_model_index != self.current_speed_model:
        # Swap model with different animation
        self._instance.detachNode()
        self._instance = Pedestrian._MODEL[speed_model_index].instanceTo(self.origin)
        self.current_speed_model = speed_model_index
    
    # Apply velocity
    self._body.setLinearVelocity(LVector3(direction[0], direction[1], 0))
    self.standup()  # Prevent tipping over
```

Sources: [metadrive/component/traffic_participants/pedestrian.py:16-135]()

### Cyclist

`Cyclist` ([metadrive/component/traffic_participants/cyclist.py:11-63]()) represents bicyclists:

**Physical Properties:**
```python
class Cyclist(BaseTrafficParticipant):
    MASS = 80  # kg (person + bike)
    TYPE_NAME = MetaDriveType.CYCLIST
    HEIGHT = 1.75
    DEFAULT_LENGTH = 1.75  # meters
    DEFAULT_WIDTH = 0.4   # meters
```

**Collision Shape:**
```python
# Box shape for cyclist
self.body.addShape(BulletBoxShape((self.WIDTH/2, self.LENGTH/2, self.HEIGHT/2)))
```

**Visual Model:**
```python
if self.render:
    if Cyclist.MODEL is None:
        model = self.loader.loadModel(AssetLoader.file_path("models", "bicycle", "scene.gltf"))
        model.setScale(0.15)
        Cyclist.MODEL = model  # Shared across all cyclists
    Cyclist.MODEL.instanceTo(self.origin)
```

Sources: [metadrive/component/traffic_participants/cyclist.py:11-63]()

### BoundingBox Variants

For scenarios where detailed models are not needed or not available, MetaDrive provides bounding box variants:

**PedestrianBoundingBox:**
```python
class PedestrianBoundingBox(BaseTrafficParticipant):
    def __init__(self, position, heading_theta, width, length, height, ...):
        # Configurable dimensions
        self.body.addShape(BulletBoxShape(LVector3(width/2, length/2, height/2)))
        
        # Simple box model
        model = AssetLoader.loader.loadModel("box.bam")
        model.setScale((width, length, height))
        self._instance = model.instanceTo(self.origin)
```

**CyclistBoundingBox:** Similar structure with cyclist semantics.

These are useful when:
- Loading real-world scenarios where exact shapes are known
- Optimizing performance (boxes are cheaper than detailed models)
- Debugging collision shapes

Sources: [metadrive/component/traffic_participants/pedestrian.py:137-291](), [metadrive/component/traffic_participants/cyclist.py:65-219]()

### Traffic Participant Usage

**Spawning Traffic Participants:**
```python
# In scenario replay or programmatic spawning
pedestrian = engine.spawn_object(
    Pedestrian,
    position=[30, 5],
    heading_theta=0,
    random_seed=42
)

# Set velocity
pedestrian.set_velocity(
    direction=[1, 0],  # East direction
    value=1.2,         # m/s (walking speed)
    in_local_frame=True
)
```

**State Tracking:**
```python
def get_state(self):
    state = super().get_state()
    state.update({
        "length": self.LENGTH,
        "width": self.WIDTH, 
        "height": self.HEIGHT,
        "position": self.position,
        "heading": self.heading_theta,
        "velocity": self.velocity,
        # ... etc
    })
    return state
```

Sources: [metadrive/component/traffic_participants/pedestrian.py:124-134](), [metadrive/tests/vis_functionality/vis_pedestrian.py:60-68]()

---

## Object Memory Management

MetaDrive employs object pooling to reduce memory allocation overhead:

**Object Pooling Diagram:**

```mermaid
graph TB
    subgraph "Active Objects"
        A["_spawned_objects<br/>{id: obj}"]
    end
    
    subgraph "Object Pool"
        B["_dying_objects<br/>{class_name: [obj1, obj2, ...]}"]
    end
    
    subgraph "Spawn Request"
        C["spawn_object(class, **kwargs)"]
    end
    
    C --> D{"Pool has<br/>instance?"}
    D -->|Yes| E["Pop from pool"]
    D -->|No| F["Create new instance"]
    
    E --> G["obj.reset(**kwargs)"]
    F --> G
    
    G --> H["Add to _spawned_objects"]
    H --> I["attach_to_world()"]
    
    subgraph "Clear Request"
        J["clear_objects([ids])"]
    end
    
    J --> K{"force_destroy?"}
    K -->|No| L["detach_from_world()"]
    K -->|Yes| M["obj.destroy()"]
    
    L --> N["Add to pool"]
    L --> O["obj.before_reset()"]
    
    N --> B
```

**Configuration:**
```python
# In environment config
config = {
    "num_buffering_objects": 200,  # Max objects per class in pool
    "force_destroy": False,         # False = use pooling
}
```

**Pooling Logic:**
```python
def spawn_object(self, object_class, force_spawn=False, **kwargs):
    # Try to reuse from pool
    if not force_spawn and object_class.__name__ in self._dying_objects:
        pool = self._dying_objects[object_class.__name__]
        if len(pool) > 0:
            obj = pool.pop()
            obj.reset(**kwargs)  # Reconfigure for new use
            return obj
    
    # Create new if pool empty
    obj = object_class(**kwargs)
    return obj

def clear_objects(self, filter, force_destroy=False):
    for obj in objects_to_clear:
        if force_destroy or self.config["force_destroy"]:
            obj.destroy()  # Permanent destruction
        else:
            obj.detach_from_world()
            if hasattr(obj, "before_reset"):
                obj.before_reset()  # Clean episode-specific data
            
            # Add to pool if space available
            if len(self._dying_objects[obj.class_name]) < self.config["num_buffering_objects"]:
                self._dying_objects[obj.class_name].append(obj)
            else:
                obj.destroy()  # Pool full, destroy
```

This pooling significantly reduces garbage collection overhead in long-running simulations.

Sources: [metadrive/engine/base_engine.py:126-164](), [metadrive/engine/base_engine.py:249-300]()

---

## Semantic Labeling

Every object has a semantic label for segmentation cameras:

```python
class BaseObject:
    SEMANTIC_LABEL = Semantics.UNLABELED.label
    
    def __init__(self, ...):
        self.origin.setTag(CameraTagStateKey.Semantic, self.SEMANTIC_LABEL)

# Subclasses override
class BaseVehicle(BaseObject):
    SEMANTIC_LABEL = Semantics.CAR.label

class Pedestrian(BaseTrafficParticipant):
    SEMANTIC_LABEL = Semantics.PEDESTRIAN.label
```

**Semantic Categories ([metadrive/constants.py:374-401]()):**
| Label | Color (RGB) | MetaDriveType |
|-------|-------------|---------------|
| CAR | (0, 0, 142) | VEHICLE |
| PEDESTRIAN | (220, 20, 60) | PEDESTRIAN |
| BIKE | (119, 11, 32) | CYCLIST |
| ROAD | (128, 64, 128) | LANE_SURFACE_* |
| TERRAIN | (152, 251, 152) | GROUND |
| LANE_LINE | (255, 255, 255) | LINE_* |
| CROSSWALK | (55, 176, 189) | CROSSWALK |

These labels are used by `SemanticCamera` (see [6.2](#6.2)) to generate segmentation masks.

Sources: [metadrive/constants.py:374-401](), [metadrive/base_class/base_object.py:114](), [metadrive/base_class/base_object.py:134]()

---

