<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 1 Webots Overview · fetched 2026-11-13 -->

# Webots Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/discord/development-2019.md](docs/discord/development-2019.md)
- [docs/discord/development-2020.md](docs/discord/development-2020.md)
- [docs/discord/development-2021.md](docs/discord/development-2021.md)
- [docs/discord/development-2022.md](docs/discord/development-2022.md)
- [docs/discord/development.md](docs/discord/development.md)
- [docs/discord/documentation.md](docs/discord/documentation.md)
- [docs/discord/menu.md](docs/discord/menu.md)
- [docs/discord/news.md](docs/discord/news.md)
- [docs/discord/technical-questions-2019.md](docs/discord/technical-questions-2019.md)
- [docs/discord/technical-questions-2020.md](docs/discord/technical-questions-2020.md)
- [docs/discord/technical-questions-2021.md](docs/discord/technical-questions-2021.md)
- [docs/discord/technical-questions-2022.md](docs/discord/technical-questions-2022.md)
- [docs/discord/technical-questions.md](docs/discord/technical-questions.md)
- [docs/reference/changelog-r2021.md](docs/reference/changelog-r2021.md)
- [include/controller/c/webots/robot.h](include/controller/c/webots/robot.h)
- [include/controller/cpp/webots/Robot.hpp](include/controller/cpp/webots/Robot.hpp)
- [resources/projects/libraries/qt_utils/graph2d/Line2D.hpp](resources/projects/libraries/qt_utils/graph2d/Line2D.hpp)
- [resources/projects/libraries/qt_utils/graph2d/Point2D.hpp](resources/projects/libraries/qt_utils/graph2d/Point2D.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp](resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/Pose.hpp](resources/projects/libraries/qt_utils/motion_editor/Pose.hpp)
- [resources/projects/plugins/robot_windows/generic/Makefile](resources/projects/plugins/robot_windows/generic/Makefile)
- [src/controller/cpp/Robot.cpp](src/controller/cpp/Robot.cpp)
- [src/controller/java/controller.i](src/controller/java/controller.i)
- [src/webots/app/WbContactPointsRepresentation.cpp](src/webots/app/WbContactPointsRepresentation.cpp)
- [src/webots/launcher/webots-linux.sh](src/webots/launcher/webots-linux.sh)

</details>



Webots is an open-source robot simulator that provides a complete development environment for modeling, programming, and simulating robots. It offers a physics-based simulation engine using the Open Dynamics Engine (ODE), a scene graph system based on the VRML/X3D standards, and multi-language controller APIs (C, C++, Python, Java, MATLAB) for robot programming. The simulator is implemented primarily in C++ and runs on Linux, Windows, and macOS.

## Core Architecture

Webots consists of several interconnected subsystems. The architecture can be understood through its major components and their interactions.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "User Layer"
        GUI["WbMainWindow<br/>WbView3D"]
        CLI["webots-linux.sh"]
        WebClient["WWI JavaScript Client"]
    end
    
    subgraph "Controller APIs"
        C_API["C API<br/>robot.h, supervisor.h"]
        CPP_API["C++ API<br/>Robot, Supervisor classes"]
        Python_API["Python API"]
        Java_API["Java API (SWIG)"]
        MATLAB_API["MATLAB API"]
    end
    
    subgraph "Core Engine"
        SceneGraph["Scene Graph<br/>WbNode, WbField, WbSolid"]
        Physics["Physics<br/>ODE dBodyID, dGeomID"]
        Rendering["Rendering<br/>WREN (WrTransform)"]
        SimState["WbSimulationState"]
    end
    
    subgraph "Remote Access"
        StreamServer["WbMultimediaStreamingServer"]
        AnimRecorder["WbAnimationRecorder"]
    end
    
    GUI --> SceneGraph
    CLI --> GUI
    WebClient --> StreamServer
    
    C_API --> SceneGraph
    CPP_API --> C_API
    Python_API --> C_API
    Java_API --> C_API
    MATLAB_API --> C_API
    
    SceneGraph --> Physics
    SceneGraph --> Rendering
    SimState --> SceneGraph
    
    StreamServer --> Rendering
    AnimRecorder --> SceneGraph
```

This diagram shows the layered architecture where the scene graph (`WbNode` hierarchy) is central, with physics and rendering as parallel subsystems. Controller APIs in multiple languages provide access to the simulation, all building on the C API foundation defined in [include/controller/c/webots/robot.h]().

Sources:
- docs/reference/changelog-r2021.md
- src/webots/launcher/webots-linux.sh
- include/controller/c/webots/robot.h
- include/controller/cpp/webots/Robot.hpp

## Core Simulation Engine

The simulation engine consists of the scene graph system, physics integration, and the controller API layer.

### Scene Graph System

The scene graph is built on a node hierarchy based on VRML97/X3D standards. Every element in a Webots world is represented as a node in this tree structure.

**Node Hierarchy**

```mermaid
graph TD
    WbNode["WbNode<br/>Base class, DEF/USE, fields"]
    WbBaseNode["WbBaseNode<br/>Webots extensions"]
    WbGroup["WbGroup<br/>Container for children"]
    WbPose["WbPose<br/>translation, rotation"]
    WbMatter["WbMatter<br/>named entities"]
    WbSolid["WbSolid<br/>physics, boundingObject"]
    WbRobot["WbRobot<br/>controller, devices"]
    WbJoint["WbJoint<br/>HingeJoint, SliderJoint"]
    
    WbNode -.inherits.-> WbBaseNode
    WbBaseNode -.inherits.-> WbGroup
    WbBaseNode -.inherits.-> WbPose
    WbPose -.inherits.-> WbMatter
    WbMatter -.inherits.-> WbSolid
    WbSolid -.inherits.-> WbRobot
    WbBaseNode -.inherits.-> WbJoint
    
    WbNode --> WbField["WbField<br/>node properties"]
    WbField --> WbValue["WbValue<br/>SFBool, SFInt, SFFloat<br/>SFVec3f, SFNode, MF*"]
```

The `WbNode` class provides the basic node structure with fields, DEF/USE mechanism, and hierarchy management. `WbSolid` adds physics properties including mass, inertia, and collision geometry (`boundingObject`). `WbRobot` extends this with controller execution and device management.

**PROTO System**

PROTO nodes provide a mechanism for creating reusable, parameterized components. The system is managed by:
- `WbProtoManager`: Maintains registry of available PROTOs from World/Project/Webots directories
- `WbProtoModel`: Template definition with interface declaration
- `WbTemplateManager`: Handles dynamic regeneration when parameters change

Sources:
- docs/reference/changelog-r2021.md (lines describing node system changes)
- docs/discord/technical-questions-2020.md
- src/controller/cpp/Robot.cpp

### Physics Engine Integration

Webots uses the Open Dynamics Engine (ODE) for physics simulation. Each `WbSolid` node with a `physics` field creates corresponding ODE bodies (`dBodyID`) and geometries (`dGeomID`) for collision detection and dynamics calculation.

**Physics Pipeline**

The physics system operates in several stages during each simulation step:
1. **Pre-physics**: Controllers execute and set motor commands
2. **ODE simulation**: Collision detection, constraint solving, integration (handled by `dWorldStep`)
3. **Post-physics**: Update Webots node positions/orientations from ODE bodies
4. **Sensor updates**: Calculate sensor values based on new world state

Contact points between objects are tracked and accessible via the Supervisor API through `wb_supervisor_node_get_contact_points()`. The contact point data includes position, force, and the geomID of the colliding objects.

**Physics Configuration**

Key physics parameters in `WorldInfo`:
- `basicTimeStep`: Simulation timestep in milliseconds
- `FPS`: Target frames per second for rendering
- `optimalThreadCount`: Number of threads for ODE calculations
- `CFM/ERP`: Constraint force mixing and error reduction parameters

Sources:
- docs/reference/changelog-r2021.md (lines 38-41, 156)
- src/webots/app/WbContactPointsRepresentation.cpp
- docs/discord/technical-questions-2020.md

### Controller API

Controllers are external processes that communicate with Webots through a client-server architecture. The controller API is available in multiple languages, all built on the C API foundation.

**Controller Execution Pipeline**

```mermaid
sequenceDiagram
    participant Launcher as "webots-linux.sh"
    participant Core as "webots-bin<br/>WbSimulationState"
    participant Scene as "WbNode/WbSolid"
    participant Controller as "Controller Process"
    participant C_API as "libController.so<br/>robot.c"
    participant Physics as "ODE dWorldStep"
    participant Sensors as "WbCamera, WbLidar"
    
    Launcher->>Core: Start Webots
    Core->>Scene: Load world (.wbt)
    Scene->>Scene: WbNode::finalize()
    Core->>Controller: Fork controller process
    
    Controller->>C_API: wb_robot_init()
    C_API->>Core: Connect via IPC
    C_API-->>Controller: Return 0 on success
    
    loop Simulation Step
        Controller->>C_API: wb_robot_step(duration)
        C_API->>Core: Step request
        Core->>Physics: dWorldStep(timestep)
        Physics->>Scene: Update WbSolid positions
        Core->>Sensors: Update sensor values
        Sensors->>Sensors: Render camera/lidar
        Core->>C_API: Step complete
        C_API-->>Controller: Return 0
        
        Controller->>C_API: wb_camera_get_image(cam)
        C_API-->>Controller: BGRA buffer pointer
        
        Controller->>C_API: wb_motor_set_velocity(motor, v)
        C_API->>Core: Queue command
    end
    
    Controller->>C_API: wb_robot_cleanup()
```

The launcher script ([src/webots/launcher/webots-linux.sh]()) sets up environment variables (`LD_LIBRARY_PATH`, `WEBOTS_HOME`) before starting `webots-bin`. Controllers call `wb_robot_init()` to establish IPC connection, then repeatedly call `wb_robot_step(timestep)` to advance simulation. Device functions like `wb_motor_set_position()` queue commands, while sensor functions like `wb_camera_get_image()` return data from the last completed step.

**Language Bindings**

All language APIs wrap the C API:
- **C**: Direct API defined in [include/controller/c/webots/robot.h]()
- **C++**: Object-oriented wrapper in [include/controller/cpp/webots/Robot.hpp]() implemented in [src/controller/cpp/Robot.cpp]()
- **Python**: SWIG-generated bindings
- **Java**: SWIG-generated bindings in [src/controller/java/controller.i]()
- **MATLAB**: Generated bindings with launcher script

Sources:
- src/webots/launcher/webots-linux.sh
- include/controller/c/webots/robot.h
- include/controller/cpp/webots/Robot.hpp
- src/controller/cpp/Robot.cpp
- src/controller/java/controller.i
- docs/reference/changelog-r2021.md (lines describing controller APIs)

## Desktop Application

The Webots GUI is built with Qt and provides an integrated development environment for robot simulation.

**Main Window Architecture**

The `WbMainWindow` class manages the application window with several key components:
- **WbView3D**: 3D viewport using WREN rendering engine (`WbWrenRenderingContext`)
- **WbSceneTree**: Hierarchical view of scene graph with inline field editing
- **WbTextEditor**: Multi-tab code editor with syntax highlighting
- **WbConsole**: Output log with filtering capabilities
- **WbRobotWindow**: Custom HTML/JS interfaces for robot-specific controls

**Action Management**

The `WbActionManager` provides centralized command dispatch, ensuring consistent behavior across:
- Menu bar actions (File, Edit, View, Simulation, etc.)
- Toolbar buttons
- Context menus in scene tree and 3D view
- Keyboard shortcuts

**Simulation Control**

`WbSimulationState` manages simulation modes:
- `PAUSE`: Simulation stopped, editing allowed
- `STEP`: Single-step execution
- `REALTIME`: Run at real-time speed (1:1 ratio)
- `FAST`: Run as fast as possible

**Optional Renderings**

The 3D view can display additional visualizations controlled via `WbWrenRenderingContext`:
- `VF_DISTANCE_SENSOR_RAYS`: Show distance sensor ray paths
- `VF_CAMERA_FRUSTUM`: Show camera field of view
- `VF_LIDAR_POINT_CLOUD`: Display lidar point clouds
- `VF_LIDAR_RAYS_PATHS`: Show lidar ray trajectories  
- `VF_CONTACT_POINTS`: Visualize physics contact points (see [src/webots/app/WbContactPointsRepresentation.cpp]())
- `VF_BOUNDING_OBJECT`: Display collision geometries

Sources:
- docs/reference/changelog-r2021.md (lines describing GUI features)
- src/webots/app/WbContactPointsRepresentation.cpp
- docs/discord/documentation.md

## Device API

Devices are components added to robots that provide sensing or actuation capabilities. All devices inherit from the `WbDevice` base class and follow a common API pattern.

**Device Hierarchy**

Devices are categorized into sensors and actuators:

**Sensors**:
- **Camera** (`WbCamera`): RGB images with optional recognition. API: `wb_camera_enable()`, `wb_camera_get_image()` returns BGRA byte array. Recognition via `wb_camera_recognition_enable()` and `wb_camera_recognition_get_objects()` (see changelog-r2021.md:174)
- **Lidar** (`WbLidar`): Laser range scanning. API: `wb_lidar_enable()`, `wb_lidar_get_range_image()`, `wb_lidar_get_point_cloud()` for 3D points (changelog-r2021.md:179)
- **RangeFinder**: Depth camera providing distance per pixel
- **DistanceSensor**: Infrared/sonar/generic distance measurement
- **GPS**: Position in world coordinates via `wb_gps_get_values()`
- **InertialUnit**: Orientation as roll-pitch-yaw or quaternion (changelog-r2021.md:176)
- **Accelerometer**, **Gyro**, **Compass**: Motion and orientation sensors
- **TouchSensor**: Collision/pressure detection
- **PositionSensor**: Joint angle/position feedback

**Actuators**:
- **Motor**: Joint actuation via `wb_motor_set_position()`, `wb_motor_set_velocity()`, `wb_motor_set_torque()`. Supports position, velocity, and force/torque control modes
- **LED**: Simple on/off indicator via `wb_led_set()`
- **Display**: 2D drawing surface with API for primitives (`wb_display_draw_line()`, `wb_display_draw_text()`, etc.)
- **Pen**: Writes on paintable surfaces in simulation
- **Emitter/Receiver**: Wireless communication between robots
- **Speaker**: Audio playback

**Common Device Pattern**

```c
// 1. Get device handle
WbDeviceTag camera = wb_robot_get_device("camera");

// 2. Enable device with sampling period (milliseconds)
wb_camera_enable(camera, 64);  // Update every 64ms

// 3. Main loop - step simulation
while (wb_robot_step(64) != -1) {
  // 4. Read sensor data (data from previous step)
  const unsigned char *image = wb_camera_get_image(camera);
  
  // Process data...
}
```

Sources:
- include/controller/c/webots/robot.h (device API declarations)
- docs/reference/changelog-r2021.md (lines 12-13, 22-44, 173-179)
- docs/discord/technical-questions-2020.md

## Supervisor API

The Supervisor API extends the robot controller capabilities with meta-level simulation control. A controller becomes a supervisor by setting `supervisor TRUE` in the Robot node.

**Key Supervisor Functions**

Node access and manipulation:
```c
WbNodeRef wb_supervisor_node_get_from_def(const char *def);
WbNodeRef wb_supervisor_node_get_root();
double *wb_supervisor_node_get_position(WbNodeRef node);
void wb_supervisor_field_set_sf_vec3f(WbFieldRef field, const double *values);
```

Scene manipulation (changelog-r2021.md:25-27):
```c
// Import/remove nodes dynamically
void wb_supervisor_field_import_mf_node_from_string(WbFieldRef field, int position, const char *node_string);
void wb_supervisor_field_remove_mf(WbFieldRef field, int index);

// Export node as string
const char *wb_supervisor_node_export_string(WbNodeRef node);

// Save/load state for partial world reset
void wb_supervisor_node_save_state(WbNodeRef node, const char *state_name);
void wb_supervisor_node_load_state(WbNodeRef node, const char *state_name);
```

Simulation control:
```c
void wb_supervisor_simulation_reset();  // Reset to initial state
void wb_supervisor_simulation_quit(int status);  // Exit Webots
void wb_supervisor_world_reload();  // Reload world file
```

Contact point tracking (changelog-r2021.md:38):
```c
int wb_supervisor_node_get_number_of_contact_points(WbNodeRef node, bool include_descendants);
WbContactPoint wb_supervisor_node_get_contact_point(WbNodeRef node, int index);
```

Virtual cinematography:
```c
void wb_supervisor_set_label(int id, const char *text, double x, double y, double size, int color);
void wb_supervisor_movie_start_recording(const char *file, int width, int height, int quality, int codec, bool acceleration);
```

Sources:
- docs/reference/changelog-r2021.md (lines 25-27, 38-42, 156-157, 166-172)
- docs/discord/technical-questions-2020.md
- docs/discord/technical-questions-2021.md

## World File Format

Webots worlds are stored as `.wbt` files using VRML97 syntax with Webots-specific extensions. A world file contains the complete scene definition.

**Typical World Structure**

```vrml97
#VRML_SIM R2023b utf8

WorldInfo {
  basicTimeStep 16
  FPS 60
  contactProperties [ ... ]
}

Viewpoint {
  orientation 1 0 0 -1.57
  position 0 5 0
}

Background {
  skyColor [ 0.4 0.7 1 ]
}

DirectionalLight { }

RectangleArena {
  floorSize 5 5
}

Robot {
  translation 0 0.1 0
  children [
    HingeJoint {
      jointParameters HingeJointParameters {
        anchor 0 0.1 0
      }
      device [
        RotationalMotor {
          name "wheel_motor"
        }
      ]
      endPoint Solid {
        physics Physics { }
        boundingObject Cylinder { radius 0.05 height 0.02 }
      }
    }
    Camera {
      translation 0.1 0 0
      children [ Shape { ... } ]
    }
  ]
  controller "my_controller"
  supervisor FALSE
}
```

**Key World Nodes**

- `WorldInfo`: Global parameters including `basicTimeStep`, `FPS`, `CFM`, `ERP`, `contactProperties`
- `Viewpoint`: Initial camera position and orientation
- `Background`: Skybox or HDR environment
- Light nodes: `DirectionalLight`, `PointLight`, `SpotLight`
- Scene objects: PROTO nodes or built-in nodes like `Robot`, `Solid`, `Transform`

**PROTO Files**

PROTO nodes (`.proto` files) define reusable parameterized components. They use template syntax:

```vrml97
PROTO MyRobot [
  field SFVec3f    translation  0 0 0
  field SFRotation rotation     0 0 1 0
  field SFString   controller   "my_controller"
]
{
  Robot {
    translation IS translation
    rotation IS rotation
    controller IS controller
    children [ ... ]
  }
}
```

PROTO files are discovered from three locations (changelog-r2021.md refers to WbProtoManager):
1. `WEBOTS_HOME/projects/*/protos/` - Built-in Webots PROTOs
2. Project directory `protos/` - Project-specific PROTOs  
3. `WEBOTS_HOME/projects/default/protos/` - User PROTOs

Sources:
- docs/reference/changelog-r2021.md (lines discussing PROTO system)
- docs/discord/documentation.md
- docs/discord/technical-questions-2019.md

## ROS Integration

Webots provides official ROS and ROS2 interfaces that bridge simulation with the ROS ecosystem.

**ROS1 Interface**

The `webots_ros` package provides a C++ controller that acts as a ROS node, exposing devices as topics and services. Key features (changelog-r2021.md:72-76):
- Auto-publish mode (`--auto-publish`): Automatically enable all devices and create topics
- `ros_control` integration (`--use-ros-control`): Support for `diff_drive_controller` and `joint_state_controller`
- Robot description (`--robot-description`): Expose URDF via `robot_description` parameter

**ROS2 Interface**

The `webots_ros2` package provides similar functionality for ROS2:
- Interface nodes in Python/C++ that wrap Webots controller API
- Integration with Nav2, MoveIt2, and other ROS2 packages
- URDF export via `wb_robot_get_urdf()`

**URDF Export**

Webots can export robot models to URDF format (changelog-r2021.md:55, 76):
```c
const char *wb_robot_get_urdf(const char *prefix);
```

This generates URDF from the robot's structure, including:
- Links from `Solid` nodes
- Joints from `HingeJoint`, `SliderJoint`, etc.
- Visual and collision geometry from `boundingObject`

The URDF can be used with ROS tools like RViz for visualization or MoveIt for motion planning. Command-line URDF export is also available (changelog-r2021.md:55).

Sources:
- docs/reference/changelog-r2021.md (lines 55, 72-76, 123)
- docs/discord/news.md (lines discussing ROS tutorials)
- docs/discord/development-2021.md (lines discussing ROS2 integration)

## Web Streaming and Animation

Webots supports web-based visualization through two mechanisms: animation export and live streaming.

**Animation Recording**

The `WbAnimationRecorder` captures simulation state and exports HTML5-compatible animations (changelog-r2021.md:31, 67):
- Records scene graph state at each timestep
- Exports to JSON format with embedded X3D scene
- Standalone HTML playback without Webots server
- Controllable via GUI or Supervisor API: `wb_supervisor_movie_start_recording()`

The web viewer uses WREN (Webots Rendering ENgine) compiled to WebAssembly, providing identical rendering to the desktop application (discord/news.md discusses new 3D web interface).

**Live Streaming**

The `WbMultimediaStreamingServer` provides real-time simulation streaming (changelog-r2021.md:31):
- MJPEG video stream over TCP
- X3D scene streaming via `WbX3dStreamingServer`
- WebSocket bidirectional communication for interaction
- Quality adaptation via `WbMultimediaStreamingLimiter`

The JavaScript client provides the `webots.View` API for embedding simulations in web pages. Architecture:
```javascript
// Client-side API
const view = new webots.View(streamingServer);
view.open('ws://localhost:1234');  // Connect to WbMultimediaStreamingServer
view.onready = () => {
  // Scene loaded, can interact
};
```

**Robot Window System**

Custom HTML/JS interfaces can be created for robots via the robot window plugin system. These load in a browser view and communicate with the controller via `robot_window_send()` / `robot_window_receive()` functions.

Sources:
- docs/reference/changelog-r2021.md (lines 31, 57-68)
- docs/discord/news.md (lines discussing web interface and OpenRoberta)
- docs/discord/development-2021.md

## Extensibility

Webots supports several extension mechanisms for custom functionality.

**Physics Plugins**

Physics plugins allow custom collision handling and dynamics modification. The plugin implements callbacks:
```c
void webots_physics_init(dWorldID world, dSpaceID space, dJointGroupID contact_joint_group);
int webots_physics_collide(dGeomID g1, dGeomID g2);
void webots_physics_step();
void webots_physics_step_end();
void webots_physics_cleanup();
```

The `webots_physics_collide()` callback can override default ODE collision behavior, useful for custom friction models or specialized contact dynamics (changelog-r2021.md:84).

**Remote Control Plugins**

Remote control plugins bridge simulation to physical hardware. Two key functions:
```c
bool wbr_start(WbrInterface *ri, const char *args);  // Initialize connection
void wbr_stop();  // Cleanup
```

The plugin receives simulation commands and forwards to real robot hardware, while sending sensor data back to simulation (discord/documentation.md discusses e-puck remote control).

**Robot Window Plugins**

Custom HTML/JS interfaces loaded via `resources/projects/plugins/robot_windows/`. The plugin provides:
- `robot_window_html.html`: Main interface file
- Communication with controller via `robot_window_send()` / `robot_window_receive()`
- JavaScript API access to controller variables

Generic robot window library provided at [resources/projects/plugins/robot_windows/generic/]() with reusable components for common interfaces (changelog-r2021.md:57-65).

Sources:
- docs/reference/changelog-r2021.md (lines 57-66, 84, 217)
- docs/discord/documentation.md (lines discussing remote control)
- resources/projects/plugins/robot_windows/generic/Makefile

## Quality Assurance and Testing

Webots maintains code quality through automated testing and validation tools.

**Code Quality Tools**

Multiple static analysis tools run in CI/CD (see tests/sources/):
- **clang-format**: Code style enforcement, configurations in `.clang-format-9` and `.clang-format-6`
- **cppcheck**: Static analysis for C/C++ code detecting bugs and undefined behavior
- **License checker**: Verifies Apache 2.0 license headers in source files
- **pycodestyle/pyflakes**: Python code style validation
- **Texture validator**: Checks image properties and formats

**Test Categories**

Test suites organized in `tests/` directory:
- **API tests**: Validate controller API functions across languages
- **World tests**: Scene validation and PROTO node correctness
- **Physics tests**: Contact handling, dynamics accuracy
- **Sources tests**: Code quality, formatting, licensing

**CI/CD Pipeline**

GitHub Actions and AppVeyor provide continuous integration (discord/news.md mentions CI improvements):
- Multi-platform builds: Ubuntu 22.04/24.04, macOS 14, Windows 2022
- Nightly builds: Automated releases at 23:00 UTC
- PR testing: Triggered on pull requests with labels `test suite`, `test distribution`
- Package generation: .deb/.tar.bz2 (Linux), .dmg (macOS), .exe (Windows)

**Platform-Specific Considerations**

Linux launcher ([src/webots/launcher/webots-linux.sh]()):
- Sets `LD_LIBRARY_PATH` to `$WEBOTS_HOME/lib/webots`
- Configures Qt platform: `QT_QPA_PLATFORM=xcb`
- High DPI scaling adjustments for window managers
- Optional primusrun for NVIDIA Optimus support

Sources:
- tests/sources/test_cppcheck.py
- tests/sources/test_clang_format.py
- tests/sources/test_license.py
- src/webots/launcher/webots-linux.sh
- docs/discord/news.md (CI/CD discussions)

## Conclusion

Webots is a comprehensive robotics simulation platform providing tools for designing, programming, and testing robots in a realistic virtual environment. Its modular architecture, extensive sensor and actuator library, and support for multiple programming languages make it a versatile tool for robotics development and education.

For more specific information about particular aspects of Webots, refer to the related wiki pages:

- For detailed information about the Core Simulation Engine, see [Core Simulation Engine](#2)
- For information about Robot Control APIs, see [Robot Control APIs](#3)
- For information about the Graphical User Interface, see [Graphical User Interface](#4)
- For information about the Web Interface, see [Web Interface](#5)
- For information about Building and Development, see [Building and Development](#6)

---

