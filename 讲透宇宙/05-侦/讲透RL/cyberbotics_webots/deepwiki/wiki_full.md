# Page: Webots Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/.gitignore](bin/.gitignore)
- [dependencies/.clang-format-6](dependencies/.clang-format-6)
- [dependencies/.clang-format-9](dependencies/.clang-format-9)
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



This page provides detailed instructions for installing Webots on different operating systems and configuring it for first use. Webots is a cross-platform robotics simulation software that runs on Windows, Linux, and macOS. This guide covers both installation from pre-built packages and building from source.

## Overview of Installation Process

Webots can be installed using pre-built packages or by building from source. The installation process varies slightly depending on your operating system.

```mermaid
flowchart TD
    A["Choose Installation Method"] --> B["Pre-built Package"]
    A --> C["Build from Source"]
    
    B --> D["Windows (.exe)"]
    B --> E["macOS (.dmg)"]
    B --> F["Linux (.deb, .snap, .tar.bz2)"]
    
    C --> G["Clone Repository"]
    G --> H["Install Dependencies"]
    H --> I["Build Webots"]
    I --> J["Set Environment Variables"]
    
    D --> K["Run Windows Installer"]
    E --> L["Mount & Copy Application"]
    F --> M["Use Package Manager or Extract"]
    
    K --> N["Webots Ready"]
    L --> N
    M --> N
    J --> N
```

Sources: [.github/workflows/test_suite_linux.yml](), [.github/workflows/test_suite_mac.yml](), [.github/workflows/test_suite_windows.yml]()

## System Requirements

Before installing Webots, ensure your system meets the following requirements:

| Platform | Minimum Requirements | Recommended Requirements |
|----------|----------------------|--------------------------|
| Windows  | Windows 10 64-bit    | Windows 10/11 64-bit, 8GB RAM, OpenGL-compatible GPU |
| Linux    | Ubuntu 22.04 LTS     | Ubuntu 22.04/24.04, 8GB RAM, OpenGL-compatible GPU |
| macOS    | macOS 12 (Monterey)  | macOS 12 or later, 8GB RAM, Metal-compatible GPU |

Sources: [docs/reference/changelog-r2019.md:177-180](), [.github/workflows/test_suite_linux.yml:25-26](), [.github/workflows/test_suite_mac.yml:36-37](), [src/webots/Makefile:90]()

## Installing from Pre-built Packages

### Windows Installation

1. Download the Windows installer (.exe) from the Webots GitHub releases page.
2. Run the installer and follow the on-screen instructions.
3. The installer will set up the necessary environment variables.
4. Start Webots from the desktop shortcut or Start menu.

The Windows installation uses a launcher that sets up the environment before starting the main Webots executable:

```mermaid
flowchart TD
    A["webots.exe/webotsw.exe"] --> B["Set PATH environment"]
    B --> C["Add MSYS64 paths to PATH"]
    C --> D["Set QT_ENABLE_HIGHDPI_SCALING=1"]
    D --> E["Start webots-bin.exe"]
```

Sources: [src/webots/launcher/launcher.c:54-134](), [.github/workflows/test_suite_windows.yml:129-152]()

### macOS Installation

1. Download the macOS disk image (.dmg) from the Webots GitHub releases page.
2. Mount the disk image by double-clicking on it.
3. Drag the Webots application to the Applications folder.
4. Start Webots from the Applications folder or Launchpad.

For Apple Silicon Macs (M1/M2), Webots includes a universal binary that supports both Intel and ARM architectures.

Sources: [.github/workflows/test_suite_mac.yml:82-84](), [src/webots/Makefile:632-639]()

### Linux Installation

Webots provides multiple installation methods for Linux:

#### Debian/Ubuntu Package (.deb)

1. Download the .deb package from the Webots GitHub releases page.
2. Install the package using:
   ```
   sudo dpkg -i webots_*.deb
   sudo apt-get install -f  # Install dependencies if needed
   ```
3. Start Webots from the application menu or by typing `webots` in a terminal.

#### Snap Package

1. Install Webots from the Snap Store:
   ```
   sudo snap install webots
   ```
2. Start Webots from the application menu or by typing `webots` in a terminal.

#### Tarball (.tar.bz2)

1. Download the tarball (.tar.bz2) from the Webots GitHub releases page.
2. Extract it to a location of your choice:
   ```
   tar -xjf webots-*.tar.bz2
   ```
3. Set the necessary environment variables:
   ```
   export WEBOTS_HOME=/path/to/extracted/webots
   export PATH=$PATH:$WEBOTS_HOME
   ```
4. Start Webots by running `$WEBOTS_HOME/webots`.

Sources: [scripts/packaging/linux_distro.py:134-242](), [.github/workflows/test_suite_linux.yml:106-107](), [scripts/install/linux_runtime_dependencies.sh]()

## Installing Dependencies

Each platform requires specific dependencies for running Webots:

### Windows Dependencies

The Windows version of Webots includes MSYS64 with all required dependencies:

- MinGW-w64 with GCC
- Qt 6.5.3+
- OpenAL
- ODE physics engine
- Various libraries (zlib, libpng, libjpeg, etc.)

Sources: [scripts/install/msys64_installer.sh:10-38](), [dependencies/Makefile.windows]()

### Linux Dependencies

For Ubuntu 22.04/24.04, install the required runtime dependencies:

```bash
sudo apt update
sudo apt install g++ make libavcodec-extra libglu1-mesa libegl1 \
  libxkbcommon-x11-dev libxcb-keysyms1 libxcb-image0 libxcb-icccm4 \
  libxcb-randr0 libxcb-render-util0 libxcb-xinerama0 libxcomposite-dev \
  libxtst6 libnss3 libxcb-cursor0 ffmpeg
```

For development/compilation, additional dependencies are needed:

```bash
sudo apt install git cmake swig libglu1-mesa-dev libglib2.0-dev \
  libfreeimage3 libfreetype6-dev libxml2-dev libboost-dev \
  libssh-gcrypt-dev libzip-dev libreadline-dev python3 python3-pip \
  libopenal-dev
```

Sources: [scripts/install/linux_runtime_dependencies.sh](), [scripts/install/linux_compilation_dependencies.sh]()

### macOS Dependencies

Webots for macOS includes all required dependencies in the .dmg file. The application uses frameworks for:

- Qt 6.5.3+
- OpenAL
- Freetype
- OIS
- Assimp

Sources: [dependencies/Makefile.mac:9-14](), [.github/workflows/test_suite_mac.yml:41-48]()

## Building from Source

### Prerequisites

Before building Webots from source, you need to install the necessary development tools and dependencies for your platform.

#### Windows

1. Install MSYS2 from https://www.msys2.org/
2. Open an MSYS2 terminal and run:
   ```bash
   cd /path/to/webots
   ./scripts/install/msys64_installer.sh --all
   ```

Sources: [.github/workflows/test_suite_windows.yml:37-40](), [scripts/install/msys64_installer.sh]()

#### Linux

Install the required compilation dependencies:

```bash
sudo ./scripts/install/linux_compilation_dependencies.sh
sudo ./scripts/install/linux_optional_compilation_dependencies.sh
```

Sources: [.github/workflows/test_suite_linux.yml:33-36](), [scripts/install/linux_compilation_dependencies.sh](), [scripts/install/linux_optional_compilation_dependencies.sh]()

#### macOS

Install the required tools:

```bash
brew install swig
```

Sources: [.github/workflows/test_suite_mac.yml:43-44]()

### Building Webots

#### Clone the repository

```bash
git clone https://github.com/cyberbotics/webots.git
cd webots
git submodule update --init
```

#### Building on Windows

In an MSYS2 terminal:

```bash
export WEBOTS_HOME=$(pwd)
make
```

Sources: [.github/workflows/test_suite_windows.yml:72-81]()

#### Building on Linux

```bash
export WEBOTS_HOME=$(pwd)
make
```

Sources: [.github/workflows/test_suite_linux.yml:68-69]()

#### Building on macOS

```bash
export WEBOTS_HOME=$(pwd)
export JAVA_HOME="$(/usr/libexec/java_home -v 16)"
make
```

Sources: [.github/workflows/test_suite_mac.yml:51-52]()

### Build Options

Webots offers several build options:

- `make release`: Build a release version (optimized)
- `make debug`: Build a debug version (with debugging symbols)
- `make profile`: Build a version for profiling
- `make clean`: Clean the build directory

Sources: [src/webots/Makefile:616-621]()

## Environment Setup

### Environment Variables

Several environment variables affect the behavior of Webots:

| Variable | Description |
|----------|-------------|
| `WEBOTS_HOME` | Path to the Webots installation directory |
| `WEBOTS_DISABLE_SAVE_SCREEN_PERSPECTIVE_ON_CLOSE` | If set, prevents saving screen perspective when closing |
| `WEBOTS_ALLOW_MODIFY_INSTALLATION` | If set, allows modifying files in the Webots installation directory |
| `PATH` | Should include `$WEBOTS_HOME/bin` for command-line access |

Sources: [scripts/install/bash_profile.mac:14-15](), [scripts/install/bashrc.linux:11-13](), [scripts/install/bash_profile.windows:17-18]()

### Recommended Bash Profile Settings

#### Linux

Add to your `~/.bashrc`:

```bash
export WEBOTS_HOME=/path/to/webots
export PATH=$PATH:$WEBOTS_HOME
export WEBOTS_DISABLE_SAVE_SCREEN_PERSPECTIVE_ON_CLOSE=1
```

Sources: [scripts/install/bashrc.linux]()

#### macOS

Add to your `~/.bash_profile`:

```bash
export WEBOTS_HOME=/path/to/webots
export PATH=$PATH:$WEBOTS_HOME
export WEBOTS_DISABLE_SAVE_SCREEN_PERSPECTIVE_ON_CLOSE=1
```

Sources: [scripts/install/bash_profile.mac]()

#### Windows

The Windows installer sets the environment variables automatically.

Sources: [src/webots/launcher/launcher.c:90-98](), [scripts/install/bash_profile.windows]()

## Directory Structure

After installation, Webots has the following directory structure:

```mermaid
graph TD
    WH["WEBOTS_HOME"] --> BIN["bin/"]
    WH --> INC["include/"]
    WH --> LIB["lib/"]
    WH --> PROJ["projects/"]
    WH --> RES["resources/"]
    
    BIN --> WBIN["webots - main executable"]
    BIN --> WBINB["webots-bin - binary executable"]
    BIN --> QT["qt/ - Qt tools"]
    
    INC --> CTRL["controller/ - API headers"]
    INC --> QTI["qt/ - Qt includes"]
    
    LIB --> WLIB["webots/ - Libraries"]
    WLIB --> QTL["qt/ - Qt libraries"]
    
    PROJ --> DEMOS["demos/ - Demo worlds"]
    PROJ --> ROBOTS["robots/ - Robot models"]
    
    RES --> IMGR["images/ - Images"]
    RES --> TRANS["translations/ - Translations"]
```

Sources: [src/webots/Makefile:17-86]()

## Verifying Installation

After installing Webots, you can verify that it's working correctly:

1. Start Webots from the application launcher or command line.
2. The main window should appear with a welcome message.
3. Open a sample world from the "File > Open Sample World" menu to test the simulation capabilities.

If Webots fails to start or displays errors, check the troubleshooting section below.

## Troubleshooting

### Common Issues

#### Missing Libraries on Linux

If Webots fails to start with library errors, install the missing dependencies:

```bash
sudo ./scripts/install/linux_runtime_dependencies.sh
```

Sources: [scripts/install/linux_runtime_dependencies.sh]()

#### Graphics Issues

If you experience rendering problems:

1. Update your graphics drivers
2. On Linux, you can force software rendering with:
   ```bash
   export LIBGL_ALWAYS_SOFTWARE=true
   ```

Sources: [.github/workflows/test_suite_linux.yml:38-39]()

#### Permission Issues on macOS

If macOS prevents Webots from running due to security settings:

1. Right-click on the Webots application and select "Open"
2. Click "Open" in the security dialog

#### Windows Path Issues

If Webots can't find its dependencies on Windows, check that the launcher is working correctly by running `webots_debug.bat`.

Sources: [src/webots/launcher/webots_debug.bat]()

## Platform-Specific Notes

### Windows

- Webots on Windows uses a launcher (`webots.exe`/`webotsw.exe`) that sets up the environment before starting the main binary (`webots-bin.exe`).
- Libraries are loaded from the MSYS64 environment included with Webots.

Sources: [src/webots/launcher/launcher.c]()

### Linux

- Different Linux distributions may require slightly different dependencies.
- Ubuntu 22.04 and 24.04 are officially supported and tested.

Sources: [scripts/install/linux_runtime_dependencies.sh:20-25]()

### macOS

- Webots for macOS is a universal binary supporting both Intel (x86_64) and Apple Silicon (arm64) architectures.
- For development, Xcode command-line tools are required.

Sources: [src/webots/Makefile:632-639]()

## Upgrading Webots

To upgrade to a newer version of Webots:

1. Download the new version from the Webots GitHub releases page.
2. Install it using the same method as your original installation.
3. For pre-built packages, the installer will update your existing installation.
4. If you built from source, pull the latest changes and rebuild.

## Conclusion

You should now have Webots installed and configured on your system. For information about using Webots, refer to the Webots Overview in section [1](#1).

---

# Page: Core Simulation Engine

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

# Page: Scene Graph and Node System

# Scene Graph and Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes the scene graph and node system in Webots, which forms the core data structure for representing all objects in a simulation world. The scene graph is a hierarchical tree of `WbNode` objects, where each node can contain fields that reference other nodes. This page covers:

- The `WbNode` class hierarchy and inheritance structure
- Node lifecycle (creation, initialization, finalization, deletion)
- The field system for storing node properties
- DEF/USE mechanism for node references and reuse
- Node operations for scene manipulation

For information about PROTO nodes and template instantiation, see [PROTO System and Extensibility](#2.2). For physics integration with nodes, see [Physics Simulation](#2.3).

---

## Node Class Hierarchy

The node system is built on a multi-level inheritance hierarchy where `WbNode` provides VRML compatibility and `WbBaseNode` adds Webots-specific functionality.

### Core Node Classes

```mermaid
graph TB
    QObject["QObject<br/>(Qt base)"]
    WbNode["WbNode<br/>VRML node base<br/>Fields, DEF/USE, PROTO"]
    WbBaseNode["WbBaseNode<br/>Webots extensions<br/>ODE, WREN, lifecycle"]
    WbGroup["WbGroup<br/>Container node<br/>children field"]
    WbPose["WbPose<br/>Spatial transform<br/>translation, rotation"]
    WbMatter["WbMatter<br/>Named entities<br/>name, model"]
    WbSolid["WbSolid<br/>Physical objects<br/>physics, bounding"]
    WbRobot["WbRobot<br/>Robot controllers<br/>devices, supervisor"]
    
    QObject --> WbNode
    WbNode --> WbBaseNode
    WbBaseNode --> WbGroup
    WbBaseNode --> WbPose
    WbPose --> WbMatter
    WbMatter --> WbSolid
    WbSolid --> WbRobot
```

**Sources:** [src/webots/vrml/WbNode.hpp:15-411](), [src/webots/nodes/WbBaseNode.hpp:15-134](), [src/webots/nodes/WbSolid.hpp:15-337](), [src/webots/nodes/WbRobot.hpp:15-232]()

### Node Type Identification

Each concrete node class has a unique type identifier used for runtime type checking and message routing.

| Node Class | Type Constant | Value Range |
|------------|---------------|-------------|
| Robot | `WB_NODE_ROBOT` | Defined in controller API |
| Solid | `WB_NODE_SOLID` | Defined in controller API |
| Joint | Various joint types | Motor, sensor integration |
| Group | `WB_NODE_GROUP` | Container behavior |

**Sources:** [src/webots/nodes/WbRobot.hpp:55](), [src/webots/nodes/WbSolid.hpp:56]()

---

## Node Creation and Storage

### Node Registry

All instantiated nodes (except those in PROTO definitions) are registered in a global list `gNodes` indexed by unique ID.

```mermaid
graph LR
    gNodes["static QList&lt;WbNode*&gt; gNodes<br/>Global node registry"]
    WbNode1["WbNode<br/>mUniqueId=1"]
    WbNode2["WbNode<br/>mUniqueId=2"]
    WbNode3["WbNode<br/>mUniqueId=3"]
    
    gNodes -->|"[0] = NULL"| Reserved["Reserved for root"]
    gNodes -->|"[1]"| WbNode1
    gNodes -->|"[2]"| WbNode2
    gNodes -->|"[3]"| WbNode3
    
    WbNode1 -.->|"findNode(1)"| gNodes
```

**Key Implementation Details:**

- **Unique ID Assignment:** Nodes created in world files receive `mUniqueId` during construction [src/webots/vrml/WbNode.cpp:136-143]()
- **PROTO Definition Nodes:** Nodes in PROTO definitions have `mUniqueId = -1` and are not registered [src/webots/vrml/WbNode.cpp:142-143]()
- **Shallow Nodes:** Special nodes for CadShape materials have `mUniqueId = -2` [src/webots/vrml/WbNode.cpp:171]()
- **ID Slot Reuse:** When nodes are deleted, their IDs can be reused via `setUniqueId()` [src/webots/vrml/WbNode.cpp:111-128]()

**Sources:** [src/webots/vrml/WbNode.cpp:72-134](), [src/webots/vrml/WbNode.hpp:80-83]()

### Node Instantiation Modes

The static flag `gInstantiateMode` controls whether nodes are registered in `gNodes`.

```cpp
// Reading world file: nodes get unique IDs
WbNode::setInstantiateMode(true);

// Reading PROTO definition: nodes don't get IDs
WbNode::setInstantiateMode(false);
```

**Sources:** [src/webots/vrml/WbNode.cpp:89-95](), [src/webots/vrml/WbProtoManager.cpp:87-94]()

---

## Node Lifecycle

Nodes progress through a well-defined lifecycle from creation to destruction.

### Lifecycle State Diagram

```mermaid
stateDiagram-v2
    [*] --> Constructed: new WbNode()
    Constructed --> PreFinalized: preFinalize()
    PreFinalized --> OdeCreated: createOdeObjects()
    OdeCreated --> WrenCreated: createWrenObjects()
    WrenCreated --> PostFinalized: postFinalize()
    PostFinalized --> Active: normal operation
    Active --> BeingDeleted: delete node
    BeingDeleted --> [*]
    
    note right of Constructed
        mUniqueId assigned
        Fields created
        Parent set
    end note
    
    note right of PreFinalized
        mPreFinalizeCalled = true
        Child nodes prepared
        Connections established
    end note
    
    note right of PostFinalized
        mPostFinalizeCalled = true
        Scene tree integration
        Signal connections
    end note
```

**Sources:** [src/webots/nodes/WbBaseNode.cpp:79-124](), [src/webots/nodes/WbSolid.cpp:276-341]()

### Constructor and Initialization

Nodes are constructed with either default values or values read from a tokenizer.

**Constructor Signature:**
```cpp
WbNode(const QString &modelName, const QString &worldPath, 
       WbTokenizer *tokenizer = NULL)
```

**Initialization Sequence:**
1. `init()` sets up internal state [src/webots/vrml/WbNode.cpp:136-162]()
2. `mUniqueId` is assigned based on `gInstantiateMode` [src/webots/vrml/WbNode.cpp:138-143]()
3. Global parent is set from `gParent` [src/webots/vrml/WbNode.cpp:148]()
4. Fields are created from `WbNodeModel` [src/webots/vrml/WbNode.cpp:178-180]()
5. Field values are read if tokenizer provided [src/webots/vrml/WbNode.cpp:182-183]()

**Sources:** [src/webots/vrml/WbNode.cpp:174-189]()

### Finalization Process

The finalization process integrates nodes into the simulation.

**PreFinalize (`preFinalize()`):**
- Called recursively on child nodes first [src/webots/nodes/WbSolid.cpp:276-298]()
- Validates field values [src/webots/vrml/WbNode.cpp:776-849]()
- Prepares ODE mass structures [src/webots/nodes/WbSolid.cpp:304-309]()
- Restores hidden kinematic parameters from saved state [src/webots/nodes/WbSolid.cpp:316-335]()

**CreateOdeObjects:**
- Creates physics bodies and geometries [src/webots/nodes/WbBaseNode.cpp:100-104]()
- Only called if node has physics [src/webots/nodes/WbBaseNode.cpp:100]()

**CreateWrenObjects:**
- Creates rendering transforms and meshes [src/webots/nodes/WbBaseNode.cpp:106-108]()
- Sets up visual representation [src/webots/nodes/WbBaseNode.cpp:152-160]()

**PostFinalize (`postFinalize()`):**
- Completes initialization [src/webots/nodes/WbBaseNode.cpp:126-129]()
- Connects Qt signals [src/webots/nodes/WbSolid.cpp:468-480]()
- Updates mass properties [src/webots/nodes/WbSolid.cpp:482-485]()

**Sources:** [src/webots/nodes/WbBaseNode.cpp:79-124](), [src/webots/nodes/WbSolid.cpp:276-501]()

---

## Field System

Fields store node properties as typed values. The field system supports both single-value (SF) and multi-value (MF) fields.

### Field Architecture

```mermaid
graph TB
    WbField["WbField<br/>Field container<br/>name, model, value"]
    WbFieldModel["WbFieldModel<br/>Field metadata<br/>type, default, restrictions"]
    WbValue["WbValue<br/>Abstract value base"]
    
    WbSingleValue["WbSingleValue<br/>Single value base"]
    WbMultipleValue["WbMultipleValue<br/>Multiple value base"]
    
    SFTypes["SF Types:<br/>WbSFBool, WbSFInt<br/>WbSFDouble, WbSFString<br/>WbSFVector3, WbSFNode<br/>WbSFRotation, WbSFColor"]
    
    MFTypes["MF Types:<br/>WbMFBool, WbMFInt<br/>WbMFDouble, WbMFString<br/>WbMFVector3, WbMFNode<br/>WbMFRotation, WbMFColor"]
    
    WbField --> WbFieldModel
    WbField --> WbValue
    WbValue --> WbSingleValue
    WbValue --> WbMultipleValue
    WbSingleValue --> SFTypes
    WbMultipleValue --> MFTypes
```

**Sources:** [src/webots/vrml/WbField.hpp:15-176](), [src/webots/vrml/WbNode.cpp:20-46]()

### Field Creation and Access

**Field Lookup by Name:**
```cpp
WbField *findField(const QString &fieldName, bool internal = false) const;
```

**Typed Value Accessors:**
```cpp
WbSFString *findSFString(const QString &fieldName) const;
WbSFNode *findSFNode(const QString &fieldName) const;
WbMFNode *findMFNode(const QString &fieldName) const;
// ... other types
```

**Common Access Pattern:**
```cpp
// In WbSolid::init()
mBoundingObject = findSFNode("boundingObject");
mPhysics = findSFNode("physics");
mContactMaterial = findSFString("contactMaterial");
```

**Sources:** [src/webots/vrml/WbNode.cpp:486-628](), [src/webots/nodes/WbSolid.cpp:146-156]()

### Field Value Propagation

Field changes trigger signals that propagate through the scene graph.

```mermaid
sequenceDiagram
    participant User
    participant WbField
    participant WbValue
    participant WbNode
    participant UseNode
    
    User->>WbValue: setValue(newValue)
    WbValue->>WbField: emit changed()
    WbField->>WbNode: notifyFieldChanged()
    
    alt Node is DEF node
        WbNode->>WbNode: findSubFieldIndex(field)
        loop For each USE node
            WbNode->>UseNode: findSubField(index)
            WbNode->>UseNode: copyValueFrom(field)
            UseNode->>UseNode: emit fieldChanged()
        end
    end
    
    WbNode->>WbNode: emit fieldChanged(field)
```

**Sources:** [src/webots/vrml/WbNode.cpp:685-738](), [src/webots/vrml/WbField.cpp:52-55]()

---

## DEF/USE Mechanism

The DEF/USE mechanism allows nodes to be defined once and referenced multiple times, sharing the same underlying data.

### DEF/USE Architecture

```mermaid
graph TB
    DefNode["DEF MY_BOX Box<br/>mDefName='MY_BOX'<br/>mDefNode=NULL<br/>Owns field data"]
    
    UseNode1["USE MY_BOX<br/>mUseName='MY_BOX'<br/>mDefNode→DefNode<br/>References fields"]
    
    UseNode2["USE MY_BOX<br/>mUseName='MY_BOX'<br/>mDefNode→DefNode<br/>References fields"]
    
    DefNode -->|"mUseNodes[0]"| UseNode1
    DefNode -->|"mUseNodes[1]"| UseNode2
    
    UseNode1 -.->|"subscribes to"| DefNode
    UseNode2 -.->|"subscribes to"| DefNode
    
    FieldChange["Field value change"] --> DefNode
    DefNode -->|"propagate to"| UseNode1
    DefNode -->|"propagate to"| UseNode2
```

**Sources:** [src/webots/vrml/WbNode.hpp:142-154](), [src/webots/vrml/WbNode.cpp:630-672]()

### DEF Node Creation

**Setting a DEF Name:**
```cpp
void setDefName(const QString &defName, bool recurse = true);
```

When `recurse = true`, the DEF name is propagated to corresponding nodes in USE node hierarchies [src/webots/vrml/WbNode.cpp:308-341]().

**Sources:** [src/webots/vrml/WbNode.cpp:308-341]()

### USE Node Creation

**Creating a USE Node:**
```cpp
void makeUseNode(WbNode *defNode, bool reading = false);
```

**Effects:**
1. Clear any existing DEF name [src/webots/vrml/WbNode.cpp:633]()
2. Set `mUseName` from DEF node [src/webots/vrml/WbNode.cpp:634]()
3. Unsubscribe from previous DEF node if any [src/webots/vrml/WbNode.cpp:639-642]()
4. Subscribe to new DEF node [src/webots/vrml/WbNode.cpp:644-652]()

**Sources:** [src/webots/vrml/WbNode.cpp:630-653]()

### Field Change Propagation to USE Nodes

When a field in a DEF node changes, the change must propagate to all USE nodes.

**Propagation Algorithm:**
1. Find index of changed field in DEF node hierarchy [src/webots/vrml/WbNode.cpp:706]()
2. For each USE node, find corresponding field by index [src/webots/vrml/WbNode.cpp:711]()
3. Copy value from DEF field to USE field [src/webots/vrml/WbNode.cpp:718]()
4. If no template regeneration needed, call `defHasChanged()` [src/webots/vrml/WbNode.cpp:720]()

**Sources:** [src/webots/vrml/WbNode.cpp:685-738]()

---

## Node Hierarchy and Parent-Child Relationships

Nodes are organized in a tree structure where parent-child relationships are maintained through fields.

### Parent-Child Tracking

**Parent Node Reference:**
Every node maintains a pointer to its parent: `WbNode *mParentNode` [src/webots/vrml/WbNode.hpp:361]()

**Global Parent During Construction:**
The static variable `gParent` tracks the parent for the next node to be constructed [src/webots/vrml/WbNode.cpp:73]():

```cpp
static void setGlobalParentNode(WbNode *parent);
static WbNode *globalParentNode();
```

**Usage Pattern:**
```cpp
WbNode::setGlobalParentNode(this);  // Set this as parent
// Child nodes created here will have this as parent
readFields(tokenizer, worldPath);   // Creates child nodes
WbNode::setGlobalParentNode(parentNode());  // Restore previous parent
```

**Sources:** [src/webots/vrml/WbNode.cpp:97-103](), [src/webots/vrml/WbNode.cpp:862-895]()

### Finding Child Nodes

**Direct Subnodes:**
```cpp
QList<WbNode *> subNodes(bool recurse, bool searchInFields = true, 
                         bool searchInParameters = false) const;
```

**Parameters:**
- `recurse`: If true, recursively finds all descendant nodes
- `searchInFields`: Search in regular fields
- `searchInParameters`: Search in PROTO parameters

**Implementation:** Iterates through all fields of type `WbSFNode` or `WbMFNode` [src/webots/vrml/WbNode.cpp:1259-1288]()

**Sources:** [src/webots/vrml/WbNode.cpp:1259-1310]()

### Parent Field Lookup

**Finding the Field Containing This Node:**
```cpp
WbField *parentField(bool internal = false) const;
WbField *parentFieldAndIndex(int &index, bool internal = false) const;
```

**Algorithm:**
1. Get parent node
2. Iterate through parent's fields
3. Check `WbSFNode` fields for direct match
4. Check `WbMFNode` fields for node index
5. Return field and index if found

**Sources:** [src/webots/vrml/WbNode.cpp:526-548]()

---

## Node Operations

The `WbNodeOperations` class manages all node insertion, deletion, and modification operations.

### Node Operations Architecture

```mermaid
graph TB
    WbNodeOperations["WbNodeOperations<br/>Singleton manager<br/>Node lifecycle coordination"]
    
    ImportNode["importNode()<br/>Parse and insert nodes"]
    DeleteNode["deleteNode()<br/>Remove nodes from tree"]
    UpdateDict["updateDictionary()<br/>Sync DEF/USE references"]
    
    WbTokenizer["WbTokenizer<br/>Parse node strings"]
    WbNodeReader["WbNodeReader<br/>Create node instances"]
    WbTemplateManager["WbTemplateManager<br/>Handle PROTO regeneration"]
    WbDictionary["WbDictionary<br/>Track DEF nodes"]
    
    WbNodeOperations --> ImportNode
    WbNodeOperations --> DeleteNode
    WbNodeOperations --> UpdateDict
    
    ImportNode --> WbTokenizer
    ImportNode --> WbNodeReader
    ImportNode --> WbTemplateManager
    
    UpdateDict --> WbDictionary
    DeleteNode --> WbDictionary
```

**Sources:** [src/webots/nodes/utils/WbNodeOperations.hpp:15-82](), [src/webots/nodes/utils/WbNodeOperations.cpp:15-417]()

### Importing Nodes

**Import from String:**
```cpp
OperationResult importNode(WbNode *parentNode, WbField *field, 
                           int itemIndex, ImportType origin, 
                           const QString &nodeString, 
                           bool avoidIntersections = false);
```

**Return Values:**
- `FAILURE`: Import failed (parsing error, validation failed)
- `SUCCESS`: Node successfully added
- `REGENERATION_REQUIRED`: PROTO template was regenerated

**Import Process:**
1. Tokenize node string [src/webots/nodes/utils/WbNodeOperations.cpp:124-132]()
2. Parse syntax [src/webots/nodes/utils/WbNodeOperations.cpp:141-157]()
3. Check PROTO dependencies available [src/webots/nodes/utils/WbNodeOperations.cpp:143-151]()
4. Read nodes from tokenizer [src/webots/nodes/utils/WbNodeOperations.cpp:164-171]()
5. Validate insertion allowed [src/webots/nodes/utils/WbNodeOperations.cpp:185-187]()
6. Initialize new node [src/webots/nodes/utils/WbNodeOperations.cpp:189]()
7. Emit `nodeAdded` signal [src/webots/nodes/utils/WbNodeOperations.cpp:196]()

**Sources:** [src/webots/nodes/utils/WbNodeOperations.cpp:99-215]()

### Initializing New Nodes

**Node Initialization:**
```cpp
OperationResult initNewNode(WbNode *newNode, WbNode *parentNode, 
                            WbField *field, int newNodeIndex, 
                            bool subscribe, bool finalize);
```

**Steps:**
1. Validate insertion [src/webots/nodes/utils/WbNodeOperations.cpp:220-223]()
2. Set parent node [src/webots/nodes/utils/WbNodeOperations.cpp:227]()
3. Insert into parent field (SFNode or MFNode) [src/webots/nodes/utils/WbNodeOperations.cpp:232-252]()
4. Check if template regeneration needed [src/webots/nodes/utils/WbNodeOperations.cpp:235-248]()
5. Finalize node if requested [src/webots/nodes/utils/WbNodeOperations.cpp:266-268]()
6. Resolve Solid name clashes [src/webots/nodes/utils/WbNodeOperations.cpp:271]()
7. Subscribe to template manager [src/webots/nodes/utils/WbNodeOperations.cpp:273-274]()
8. Update DEF/USE dictionary [src/webots/nodes/utils/WbNodeOperations.cpp:276]()

**Sources:** [src/webots/nodes/utils/WbNodeOperations.cpp:217-279]()

### Deleting Nodes

**Node Deletion:**
```cpp
bool deleteNode(WbNode *node, bool fromSupervisor);
```

**Deletion Process:**
1. Wake physics simulation if deleting Solid [src/webots/nodes/utils/WbNodeOperations.cpp:311-312]()
2. Notify observers via `nodeDeleted` signal [src/webots/nodes/utils/WbNodeOperations.cpp:320]()
3. Remove from parent field (SFNode sets NULL, MFNode removes item) [src/webots/nodes/utils/WbNodeOperations.cpp:322-328]()
4. Update dictionary if DEF descendants exist [src/webots/nodes/utils/WbNodeOperations.cpp:331-332]()
5. Purge unused EXTERNPROTO declarations [src/webots/nodes/utils/WbNodeOperations.cpp:336]()

**Sources:** [src/webots/nodes/utils/WbNodeOperations.cpp:305-339]()

### Dictionary Updates

The dictionary tracks all DEF nodes in the scene for USE node resolution.

**Update Trigger Points:**
- After node insertion [src/webots/nodes/utils/WbNodeOperations.cpp:276]()
- After node deletion [src/webots/nodes/utils/WbNodeOperations.cpp:331-332]()
- On DEF name change [src/webots/nodes/utils/WbNodeOperations.cpp:358]()

**Update Process:**
```cpp
bool updateDictionary(bool load, WbBaseNode *protoRoot);
```

**Effects:**
1. Set dictionary update flag [src/webots/nodes/utils/WbNodeOperations.cpp:347]()
2. Call `WbDictionary::update()` to rebuild DEF-USE links [src/webots/nodes/utils/WbNodeOperations.cpp:349]()
3. Update PROTO private DEFs if applicable [src/webots/nodes/utils/WbNodeOperations.cpp:350-351]()
4. Clear update flag [src/webots/nodes/utils/WbNodeOperations.cpp:352]()

**Sources:** [src/webots/nodes/utils/WbNodeOperations.cpp:345-355]()

---

## Scene Tree Management

The scene tree provides a GUI representation of the node hierarchy.

### Scene Tree Components

```mermaid
graph TB
    WbSceneTree["WbSceneTree<br/>Main scene tree widget"]
    WbSceneTreeModel["WbSceneTreeModel<br/>Qt model for tree data"]
    WbTreeView["WbTreeView<br/>Visual tree display"]
    WbTreeItem["WbTreeItem<br/>Represents node/field"]
    WbFieldEditor["WbFieldEditor<br/>Edit field values"]
    
    WbSceneTree --> WbSceneTreeModel
    WbSceneTree --> WbTreeView
    WbSceneTree --> WbFieldEditor
    
    WbSceneTreeModel --> WbTreeItem
    WbTreeView --> WbSceneTreeModel
    
    WbNode["WbNode<br/>Scene graph node"]
    WbField["WbField<br/>Node field"]
    
    WbTreeItem -.->|"represents"| WbNode
    WbTreeItem -.->|"represents"| WbField
```

**Sources:** [src/webots/scene_tree/WbSceneTree.cpp:15-1055]()

### Node Selection

**Selection Flow:**
```mermaid
sequenceDiagram
    participant User
    participant WbTreeView
    participant WbSceneTree
    participant WbSelection
    participant WbView3D
    
    User->>WbTreeView: Click node
    WbTreeView->>WbSceneTree: selectionHasChanged()
    WbSceneTree->>WbSceneTree: updateSelection()
    WbSceneTree->>WbSelection: selectNodeFromSceneTree(node)
    WbSelection->>WbSelection: emit selectionChangedFromSceneTree()
    WbSelection->>WbView3D: Update visual selection
```

**Sources:** [src/webots/scene_tree/WbSceneTree.cpp:231-232](), [src/webots/app/WbSelection.cpp:42-67]()

### Node Validation

Nodes are validated to ensure only allowed children are present in fields.

**Validation Entry Point:**
```cpp
void validate(const WbNode *upperNode = NULL, 
             const WbField *upperField = NULL, 
             bool isInBoundingObject = false) const;
```

**Validation Logic:**
1. Skip if USE node (DEF node handles it) [src/webots/vrml/WbNode.cpp:777-778]()
2. Iterate through all fields [src/webots/vrml/WbNode.cpp:780-783]()
3. For each node in field, check if valid child [src/webots/vrml/WbNode.cpp:791-792]()
4. Remove invalid nodes with warning [src/webots/vrml/WbNode.cpp:800-813]()
5. Recursively validate children [src/webots/vrml/WbNode.cpp:815]()

**Sources:** [src/webots/vrml/WbNode.cpp:776-849]()

---

## PROTO Parameter Nodes

PROTO instances can contain parameter nodes that are shared between the PROTO definition and instance.

### Parameter Node Architecture

```mermaid
graph TB
    ProtoInstance["PROTO Instance<br/>In scene tree<br/>mParameters list"]
    
    ProtoDefinition["PROTO Definition<br/>Template nodes<br/>Not in gNodes"]
    
    ParameterNode["Parameter Node<br/>In PROTO definition<br/>mIsProtoParameterNode=true"]
    
    InstanceNode1["Instance Node 1<br/>In scene tree<br/>mProtoParameterNode→ParameterNode"]
    
    InstanceNode2["Instance Node 2<br/>In scene tree<br/>mProtoParameterNode→ParameterNode"]
    
    ProtoInstance -.->|"instantiated from"| ProtoDefinition
    ProtoDefinition --> ParameterNode
    
    ParameterNode -->|"mProtoParameterNodeInstances[0]"| InstanceNode1
    ParameterNode -->|"mProtoParameterNodeInstances[1]"| InstanceNode2
    
    InstanceNode1 -.->|"references"| ParameterNode
    InstanceNode2 -.->|"references"| ParameterNode
```

**Sources:** [src/webots/vrml/WbNode.hpp:183-196](), [src/webots/vrml/WbNode.cpp:273-279]()

### Parameter Node Detection

**Checking if Node is Parameter Node:**
```cpp
bool isProtoParameterNode() const;
```

**Implementation:** Searches up parent chain to find if node is direct child of PROTO parameters [src/webots/vrml/WbNode.cpp:1535-1545]()

**Parameter Node Instances:**
The list `mProtoParameterNodeInstances` tracks all instances that reference this parameter node [src/webots/vrml/WbNode.hpp:187]()

**Sources:** [src/webots/vrml/WbNode.cpp:1535-1583]()

### Field Redirection

When a PROTO parameter field is aliased, the instance field redirects to the parameter field.

**Redirection Setup:**
```cpp
void redirectInternalFields(WbField *param = NULL, bool finalize = false);
```

**Process:**
1. Find parameter fields with aliases [src/webots/vrml/WbNode.cpp:1723-1726]()
2. Locate internal field with matching alias [src/webots/vrml/WbNode.cpp:1728-1730]()
3. Connect internal field to parameter [src/webots/vrml/WbNode.cpp:1732-1735]()
4. Copy parameter value to internal field [src/webots/vrml/WbNode.cpp:1737]()

**Sources:** [src/webots/vrml/WbNode.cpp:1706-1752]()

---

## Node Cloning and Copying

Nodes can be cloned for copy/paste operations or DEF node duplication.

### Clone Operations

**Clone Methods:**
```cpp
WbNode *cloneAndReferenceProtoInstance();  // Clone + track PROTO instance
WbNode *cloneDefNode();                     // Clone without field redirection
```

**Copy Constructor:**
The copy constructor creates a deep copy of all fields [src/webots/vrml/WbNode.cpp:191-249]():

1. Copy model reference [src/webots/vrml/WbNode.cpp:192]()
2. Copy DEF/USE names [src/webots/vrml/WbNode.cpp:193-195]()
3. Handle USE ancestor flag [src/webots/vrml/WbNode.cpp:209-210]()
4. Clone all fields [src/webots/vrml/WbNode.cpp:213-217]()
5. Clone PROTO parameters if applicable [src/webots/vrml/WbNode.cpp:220-246]()

**Sources:** [src/webots/vrml/WbNode.cpp:191-249](), [src/webots/vrml/WbNode.hpp:66-71]()

### Unique ID Restoration

When cloning for undo/redo, unique IDs can be restored:

```cpp
static bool setRestoreUniqueIdOnClone(bool enable);
```

**Usage Pattern:**
```cpp
bool previousValue = WbNode::setRestoreUniqueIdOnClone(true);
WbNode *clone = original->clone();  // Gets same uniqueId
WbNode::setRestoreUniqueIdOnClone(previousValue);
```

**Sources:** [src/webots/vrml/WbNode.cpp:105-109](), [src/webots/vrml/WbNode.cpp:197-198]()

---

## Node Writing and Serialization

Nodes are written to world files in VRML format.

### Write Mechanism

**Main Write Function:**
```cpp
virtual void write(WbWriter &writer) const;
```

**Write Process:**
1. Write DEF/USE name if present [src/webots/vrml/WbNode.cpp:982]()
2. Return early if USE node [src/webots/vrml/WbNode.cpp:984-985]()
3. Write opening brace [src/webots/vrml/WbNode.cpp:987]()
4. Write parameters (for PROTO) or fields [src/webots/vrml/WbNode.cpp:991-996]()
5. Write closing brace [src/webots/vrml/WbNode.cpp:998-1000]()

**Sources:** [src/webots/vrml/WbNode.cpp:933-1001]()

### DEF Node Tracking in Export

When exporting a subtree, DEF nodes must be tracked to handle external USE references.

**Enable Tracking:**
```cpp
static void enableDefNodeTrackInWrite(bool substituteInStream);
```

**Mechanism:**
- `gInternalDefNamesInWrite`: Tracks DEF names written [src/webots/vrml/WbNode.cpp:74]()
- `gExternalUseNodesInWrite`: Tracks USE nodes referencing external DEFs [src/webots/vrml/WbNode.cpp:75]()

**Usage:** When a USE node references a DEF node outside the export scope, the DEF node is either written inline or tracked for later processing [src/webots/vrml/WbNode.cpp:966-979]()

**Sources:** [src/webots/vrml/WbNode.cpp:898-914](), [src/webots/vrml/WbNode.cpp:966-980]()

---

# Page: PROTO System and Extensibility

# PROTO System and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes the PROTO (PROtotype) system in Webots, which provides a mechanism for creating reusable, parameterizable node definitions that extend the base node types. PROTOs enable users to define custom objects with configurable properties without modifying the core Webots codebase.

For information about the base node system and scene graph structure, see [Scene Graph and Node System](#2.1). For details on field types and values, see that section as well.

---

## PROTO System Architecture

The PROTO system consists of three primary subsystems: **PROTO model management** for loading and caching definitions, **PROTO instantiation** for creating node instances, and **template regeneration** for dynamically updating instances when parameters change.

### Core Components Overview

```mermaid
graph TB
    subgraph "PROTO Management Layer"
        ProtoManager["WbProtoManager<br/>Singleton"]
        ProtoModel["WbProtoModel<br/>Definition"]
        ExternProto["WbExternProto<br/>Declaration"]
    end
    
    subgraph "Node Instance Layer"
        Node["WbNode<br/>Base class"]
        BaseNode["WbBaseNode<br/>Finalization"]
        ProtoInstance["PROTO Instance Node"]
    end
    
    subgraph "Template System"
        TemplateManager["WbTemplateManager<br/>Regeneration"]
        ProtoInfo["WbNodeProtoInfo<br/>Parameter metadata"]
    end
    
    subgraph "Field System"
        Field["WbField<br/>Field wrapper"]
        Parameter["Parameter Field<br/>IS aliasing"]
        Value["WbValue<br/>Field values"]
    end
    
    ProtoManager --> ProtoModel
    ProtoManager --> ExternProto
    ProtoModel --> ProtoInstance
    Node --> ProtoInstance
    ProtoInstance --> Parameter
    Parameter --> Field
    Field --> Value
    TemplateManager --> ProtoInstance
    ProtoInfo --> Parameter
    BaseNode --> Node
```

**Diagram: PROTO System Core Architecture**

Sources: [src/webots/vrml/WbProtoManager.hpp:16-120](), [src/webots/vrml/WbNode.hpp:15-410](), [src/webots/nodes/utils/WbTemplateManager.hpp:16-97]()

---

## PROTO Discovery and Loading

### Discovery Hierarchy

Webots searches for PROTO files in a hierarchical order, allowing project-specific overrides of system PROTOs:

| Priority | Category | Location | Purpose |
|----------|----------|----------|---------|
| 1 | World | Current world file directory | World-specific PROTOs |
| 2 | Project | `<project>/protos/` | Project-specific PROTOs |
| 3 | Extra Projects | Extra project paths | Shared project PROTOs |
| 4 | Webots | `WEBOTS_HOME/projects/*/protos/` | System PROTOs |

### PROTO Model Loading Process

```mermaid
sequenceDiagram
    participant User as "User/Parser"
    participant PM as "WbProtoManager"
    participant Token as "WbTokenizer"
    participant Parser as "WbParser"
    participant Model as "WbProtoModel"
    
    User->>PM: findModel(modelName, worldPath)
    PM->>PM: Check mModels cache
    alt Model in cache
        PM-->>User: Return cached WbProtoModel*
    else Not in cache
        PM->>PM: findExternProtoDeclaration()
        PM->>PM: resolveUrl(declaration, parentPath)
        PM->>Token: tokenize(protoFilePath)
        Token-->>PM: Tokens ready
        PM->>Parser: parseProtoInterface()
        Parser-->>PM: Interface parsed
        PM->>Model: new WbProtoModel(tokenizer, url)
        Model->>Model: Parse parameters
        Model->>Model: Parse base type hierarchy
        Model->>Model: Parse PROTO body
        Model-->>PM: WbProtoModel created
        PM->>PM: mModels.append(model)
        PM-->>User: Return WbProtoModel*
    end
```

**Diagram: PROTO Model Loading Sequence**

Sources: [src/webots/vrml/WbProtoManager.cpp:98-146](), [src/webots/vrml/WbProtoManager.cpp:388-467]()

### WbProtoManager Key Methods

The `WbProtoManager` singleton manages PROTO model lifecycle:

- **`findModel(modelName, worldPath, parentFilePath, baseTypeList)`** - Locates and loads PROTO model [src/webots/vrml/WbProtoManager.cpp:98-146]()
- **`readModel(url, worldPath, prefix, baseTypeList)`** - Parses PROTO file into `WbProtoModel` [src/webots/vrml/WbProtoManager.cpp:70-96]()
- **`declareExternProto(name, url, isImportable)`** - Registers EXTERNPROTO declaration [src/webots/vrml/WbProtoManager.cpp:468-507]()
- **`protoUrl(modelName, worldPath)`** - Resolves PROTO URL from name [src/webots/vrml/WbProtoManager.cpp:388-467]()

Sources: [src/webots/vrml/WbProtoManager.cpp:42-96](), [src/webots/vrml/WbProtoManager.hpp:73-142]()

---

## PROTO Definition Structure

### PROTO File Format

A PROTO file defines a reusable node template with parameters:

```
PROTO NodeName [
  field SFFloat parameter1 1.0
  field MFNode children []
]
{
  Solid {
    translation IS parameter1 0 0
    children IS children
  }
}
```

### Parameter System

Parameters are defined in the PROTO interface and can be referenced in the body using the `IS` keyword.

```mermaid
graph TB
    subgraph "PROTO Definition"
        Interface["PROTO Interface<br/>Parameter declarations"]
        Body["PROTO Body<br/>Node hierarchy"]
    end
    
    subgraph "Parameter Resolution"
        ParamField["Parameter Field<br/>User-specified value"]
        InternalField["Internal Field<br/>Actual node field"]
        Alias["IS Alias<br/>Field connection"]
    end
    
    Interface --> ParamField
    Body --> InternalField
    Alias -.->|"redirects"| ParamField
    Alias -.->|"references"| InternalField
```

**Diagram: Parameter Aliasing System**

### Field Aliasing with IS Keyword

When a field uses `IS parameterName`, the field becomes an alias that redirects to the PROTO parameter:

**Implementation Details:**

- **`WbField::setAlias(alias)`** - Marks field as parameter alias [src/webots/vrml/WbField.cpp:123-135]()
- **`WbNode::redirectInternalFields(param)`** - Connects parameter to internal fields [src/webots/vrml/WbNode.cpp:1470-1551]()
- **`WbNode::copyAliasValue(field, alias)`** - Copies parameter value during parsing [src/webots/vrml/WbNode.cpp:1447-1468]()

Sources: [src/webots/vrml/WbNode.cpp:861-896](), [src/webots/vrml/WbField.cpp:110-135]()

---

## PROTO Instantiation

### Instance Creation Process

```mermaid
sequenceDiagram
    participant NodeFactory as "WbNodeFactory"
    participant Node as "WbNode"
    participant PM as "WbProtoManager"
    participant Model as "WbProtoModel"
    participant Instance as "PROTO Instance"
    
    NodeFactory->>Node: createProtoInstance(proto, tokenizer)
    Node->>PM: findModel(modelName)
    PM-->>Node: WbProtoModel*
    Node->>Model: instantiate(parameters)
    
    Note over Model: Clone parameter fields
    Model->>Instance: new WbNode(baseType)
    Instance->>Instance: Set mProto = model
    Instance->>Instance: Create mParameters list
    
    loop For each parameter
        Instance->>Instance: Create parameter field
        Instance->>Instance: Set parameter value
    end
    
    Instance->>Instance: redirectInternalFields()
    Note over Instance: Connect parameters to body fields
    
    Instance-->>Node: PROTO instance node
    Node->>Instance: finalize()
```

**Diagram: PROTO Instance Creation Sequence**

Sources: [src/webots/vrml/WbNode.cpp:1202-1308](), [src/webots/vrml/WbNode.cpp:1310-1391]()

### Instance Data Structure

Each PROTO instance contains:

| Member | Type | Purpose |
|--------|------|---------|
| `mProto` | `WbProtoModel*` | Reference to PROTO definition |
| `mParameters` | `QList<WbField*>` | User-visible parameter fields |
| `mFields` | `QList<WbField*>` | Internal node fields |
| `mProtoParents` | `QList<WbNodeProtoInfo*>` | Nested PROTO metadata |
| `mProtoInstanceTemplateContent` | `QByteArray` | Template body for regeneration |

Sources: [src/webots/vrml/WbNode.hpp:169-382]()

### Parameter Field vs Internal Field

```mermaid
graph LR
    subgraph "User Interaction"
        UserCode["User Code/GUI"]
    end
    
    subgraph "PROTO Instance"
        ParamList["mParameters<br/>QList&lt;WbField*&gt;"]
        FieldList["mFields<br/>QList&lt;WbField*&gt;"]
    end
    
    subgraph "Field Redirection"
        ParamField["Parameter Field<br/>name: 'radius'<br/>visible: true"]
        InternalField["Internal Field<br/>name: 'radius'<br/>visible: false<br/>parameter: ParamField"]
    end
    
    subgraph "Actual Node"
        NodeValue["Geometry Node<br/>radius field value"]
    end
    
    UserCode -->|"Modifies"| ParamField
    ParamList --> ParamField
    ParamField -->|"mInternalFields"| InternalField
    FieldList --> InternalField
    InternalField -->|"Affects"| NodeValue
```

**Diagram: Parameter Field Redirection Architecture**

Sources: [src/webots/vrml/WbNode.cpp:213-246](), [src/webots/vrml/WbField.hpp:45-121]()

---

## Template Regeneration System

PROTO instances can be dynamically regenerated when parameters marked as template regenerators change.

### Regeneration Trigger Mechanism

```mermaid
graph TB
    ParameterChange["Parameter Field Changed"]
    
    ParameterChange --> CheckTemplateRegen{"Is field<br/>template regenerator?"}
    CheckTemplateRegen -->|No| NormalUpdate["Standard field update"]
    CheckTemplateRegen -->|Yes| FindUpperTemplate["Find upper template node"]
    
    FindUpperTemplate --> MarkRegeneration["Mark node for regeneration<br/>setRegenerationRequired(true)"]
    MarkRegeneration --> CheckBlocked{"WbTemplateManager<br/>blocked?"}
    
    CheckBlocked -->|Yes| QueueRegeneration["Queue for later"]
    CheckBlocked -->|No| EmitSignal["Emit regenerateNodeRequest"]
    
    EmitSignal --> TemplateManager["WbTemplateManager::regenerateNode"]
    TemplateManager --> SaveState["Save current state"]
    TemplateManager --> DeleteOld["Delete old instance subtree"]
    TemplateManager --> CreateNew["Re-instantiate PROTO"]
    CreateNew --> RestoreState["Restore parameter values"]
    RestoreState --> Finalize["Finalize new instance"]
    
    QueueRegeneration --> UnblockCheck["Wait for unblock"]
    UnblockCheck --> TemplateManager
```

**Diagram: Template Regeneration Flow**

Sources: [src/webots/nodes/utils/WbTemplateManager.cpp:114-232](), [src/webots/nodes/utils/WbTemplateManager.cpp:234-399]()

### WbTemplateManager Key Methods

- **`subscribe(node, subscribedDescendant)`** - Register node for regeneration tracking [src/webots/nodes/utils/WbTemplateManager.cpp:99-113]()
- **`regenerateNode(node, nested)`** - Perform full node regeneration [src/webots/nodes/utils/WbTemplateManager.cpp:234-399]()
- **`blockRegeneration(block)`** - Defer regeneration during bulk operations [src/webots/nodes/utils/WbTemplateManager.cpp:71-91]()
- **`isRegenerating()`** - Check if regeneration in progress [src/webots/nodes/utils/WbTemplateManager.hpp:42]()

Sources: [src/webots/nodes/utils/WbTemplateManager.cpp:45-399]()

### Template Regenerator Fields

Fields marked as template regenerators trigger PROTO re-instantiation:

**Automatic Template Regenerators:**
- MFNode fields (e.g., `children`, `device`)
- Fields with IS aliases to parent PROTO parameters

**Field Model Attributes:**
```cpp
// WbFieldModel stores template regenerator flag
bool isTemplateRegenerator() const { return mTemplateRegenerator; }
```

Sources: [src/webots/vrml/WbField.cpp:43-73](), [src/webots/nodes/utils/WbNodeUtilities.cpp:1-71]()

---

## EXTERNPROTO Declaration System

### Declaration Types

```mermaid
graph TB
    subgraph "EXTERNPROTO Types"
        Standard["Standard EXTERNPROTO<br/>World file declarations"]
        Importable["IMPORTABLE EXTERNPROTO<br/>Supervisor API accessible"]
    end
    
    subgraph "Declaration Storage"
        ExternProtoList["mExternProto<br/>QList&lt;WbExternProto*&gt;"]
        Clipboard["mExternProtoClipboardBuffer<br/>Copy/paste support"]
    end
    
    subgraph "Usage Context"
        WorldFile["World File Parsing"]
        SupervisorAPI["Supervisor API<br/>wb_supervisor_field_import_*"]
        CopyPaste["Scene Tree Copy/Paste"]
    end
    
    Standard --> ExternProtoList
    Importable --> ExternProtoList
    
    ExternProtoList --> WorldFile
    ExternProtoList --> SupervisorAPI
    ExternProtoList --> CopyPaste
    
    Clipboard --> CopyPaste
```

**Diagram: EXTERNPROTO Declaration Management**

### EXTERNPROTO Declaration Format

**In World File:**
```
EXTERNPROTO "https://raw.githubusercontent.com/.../Robot.proto"
IMPORTABLE EXTERNPROTO "file:protos/CustomRobot.proto"
```

**WbExternProto Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `mName` | `QString` | PROTO model name |
| `mUrl` | `QString` | Absolute or relative URL |
| `mImportable` | `bool` | Accessible via Supervisor API |

Sources: [src/webots/vrml/WbProtoManager.hpp:36-53](), [src/webots/vrml/WbProtoManager.cpp:468-507]()

### IMPORTABLE PROTO System

IMPORTABLE PROTOs can be instantiated via the Supervisor API without being present in the world file:

**Declaration Management:**
- **`declareExternProto(name, url, isImportable)`** - Add declaration [src/webots/vrml/WbProtoManager.cpp:468-507]()
- **`isImportableExternProtoDeclared(name)`** - Check if importable [src/webots/vrml/WbProtoManager.cpp:509-517]()
- **`externProtoUrl(node, isImportable)`** - Generate declaration string [src/webots/vrml/WbProtoManager.cpp:750-784]()

**Supervisor Integration:**
```cpp
// In supervisor controller
wb_supervisor_field_import_mf_node_from_string(field, -1, "MyRobot { }");
// Requires: IMPORTABLE EXTERNPROTO "MyRobot.proto" declared
```

Sources: [src/webots/nodes/utils/WbNodeOperations.cpp:139-151](), [src/webots/vrml/WbProtoManager.cpp:468-517]()

---

## Parameter Node System

Parameter nodes are nodes defined in a PROTO parameter field that can be referenced by multiple PROTO instances.

### Parameter Node Architecture

```mermaid
graph TB
    subgraph "PROTO Parameter Definition"
        ParamDecl["field SFNode device Robot { }"]
    end
    
    subgraph "Parameter Node"
        ParamNode["Parameter Node Instance<br/>mProtoParameterNode != NULL"]
        ParamFlag["mIsProtoParameterNode = true"]
    end
    
    subgraph "PROTO Instances"
        Instance1["PROTO Instance 1"]
        Instance2["PROTO Instance 2"]
        Instance3["PROTO Instance 3"]
    end
    
    subgraph "Instance Nodes"
        InstNode1["Instance Node 1<br/>mProtoParameterNode -> ParamNode"]
        InstNode2["Instance Node 2<br/>mProtoParameterNode -> ParamNode"]
        InstNode3["Instance Node 3<br/>mProtoParameterNode -> ParamNode"]
    end
    
    ParamDecl --> ParamNode
    ParamNode --> ParamFlag
    
    Instance1 --> InstNode1
    Instance2 --> InstNode2
    Instance3 --> InstNode3
    
    InstNode1 -.->|"References"| ParamNode
    InstNode2 -.->|"References"| ParamNode
    InstNode3 -.->|"References"| ParamNode
    
    ParamNode -->|"Tracks via<br/>mProtoParameterNodeInstances"| InstNode1
    ParamNode -->|"Tracks via<br/>mProtoParameterNodeInstances"| InstNode2
    ParamNode -->|"Tracks via<br/>mProtoParameterNodeInstances"| InstNode3
```

**Diagram: Parameter Node Instance Relationships**

### Parameter Node Mechanics

**Key Node Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `mProtoParameterNode` | `WbNode*` | Points to parameter node if this is instance |
| `mProtoParameterNodeInstances` | `QList<WbNode*>` | List of instance nodes referencing this parameter node |
| `mIsRedirectedToParameterNode` | `bool` | True if fields redirect to parameter |

**Parameter Node Detection:**
```cpp
bool WbNode::isProtoParameterNode() const {
  if (!mIsProtoParameterNode) return false;
  return mIsProtoParameterNode[level()];
}
```

Sources: [src/webots/vrml/WbNode.cpp:1393-1416](), [src/webots/vrml/WbNode.hpp:184-202]()

---

## Nested PROTO Support

PROTOs can be nested within other PROTOs, creating hierarchical template structures.

### Nested PROTO Hierarchy

```mermaid
graph TB
    subgraph "Outer PROTO: Vehicle"
        VehicleParam["field MFNode wheels []"]
        VehicleBody["Solid { children IS wheels }"]
    end
    
    subgraph "Inner PROTO: Wheel"
        WheelParam["field SFFloat radius 0.5"]
        WheelBody["Cylinder { radius IS radius }"]
    end
    
    subgraph "Instance: MyVehicle"
        VehicleInst["Vehicle { wheels [ Wheel { radius 1.0 } ] }"]
    end
    
    VehicleInst --> VehicleParam
    VehicleParam --> WheelBody
    WheelParam --> WheelBody
    
    subgraph "Node Metadata"
        ProtoParents["mProtoParents<br/>QList&lt;WbNodeProtoInfo*&gt;"]
        NestedFlag["mIsNestedProtoNode = true"]
    end
    
    WheelBody --> ProtoParents
    WheelBody --> NestedFlag
```

**Diagram: Nested PROTO Structure**

### Nested PROTO Parameter Propagation

When parameters change in nested PROTOs, regeneration can cascade:

**Regeneration Chain:**
1. Inner PROTO parameter changes
2. `WbTemplateManager` regenerates inner PROTO
3. If parent field is template regenerator, mark parent for regeneration
4. Parent PROTO regenerates, re-instantiating inner PROTO
5. Process repeats for each nesting level

**Implementation:**
- **`updateNestedProtoFlag(hasProtoAncestor)`** - Mark node as nested [src/webots/vrml/WbNode.cpp:1552-1572]()
- **`WbNodeProtoInfo`** - Stores parameter metadata for nested tracking [src/webots/vrml/WbNode.cpp:204-229]()

Sources: [src/webots/vrml/WbNode.cpp:1552-1572](), [src/webots/nodes/utils/WbTemplateManager.cpp:234-399]()

---

## PROTO Node Operations

### Adding PROTO Nodes to Scene

```mermaid
sequenceDiagram
    participant User as "User/SceneTree"
    participant Dialog as "WbAddNodeDialog"
    participant NodeOps as "WbNodeOperations"
    participant PM as "WbProtoManager"
    participant Node as "WbNode"
    
    User->>Dialog: Open add node dialog
    Dialog->>PM: retrieveLocalProtoDependencies()
    PM->>PM: Scan PROTO directories
    PM-->>Dialog: PROTOs available
    Dialog->>Dialog: buildTree() - Display PROTOs
    
    User->>Dialog: Select PROTO and click Add
    Dialog->>NodeOps: importNode(parentNode, field, index, nodeString)
    
    NodeOps->>NodeOps: Parse node string
    NodeOps->>PM: Check EXTERNPROTO declarations
    
    alt PROTO needs declaration
        NodeOps->>PM: declareExternProto(name, url)
    end
    
    NodeOps->>Node: createProtoInstance(proto, tokenizer)
    Node->>Node: instantiate with parameters
    Node-->>NodeOps: PROTO instance
    
    NodeOps->>NodeOps: initNewNode(instance, parent, field)
    NodeOps->>NodeOps: Insert into parent field
    NodeOps->>Node: finalize()
    
    NodeOps-->>User: Node added successfully
```

**Diagram: PROTO Node Insertion Process**

Sources: [src/webots/nodes/utils/WbNodeOperations.cpp:99-215](), [src/webots/scene_tree/WbAddNodeDialog.cpp:60-180]()

### PROTO to Base Node Conversion

Users can convert PROTO instances to their base node equivalents, "flattening" the hierarchy:

**Conversion Process:**
1. Export PROTO instance to string representation
2. Parse exported string as base node type
3. Replace PROTO instance with base node in scene
4. Update DEF/USE dictionary

**Implementation:**
- **`WbSceneTree::convertToBaseNode()`** - GUI entry point [src/webots/scene_tree/WbSceneTree.cpp:130-132]()
- **`WbNode::write()`** with export writer - Generate base representation [src/webots/vrml/WbNode.cpp:933-1001]()

Sources: [src/webots/scene_tree/WbSceneTree.cpp:1-72](), [src/webots/vrml/WbNode.cpp:898-1001]()

---

## PROTO Validation and Error Handling

### Node Type Validation

When inserting PROTO nodes, the system validates compatibility with the target field:

```mermaid
graph TB
    InsertRequest["Insert PROTO Request"]
    
    InsertRequest --> CheckField{"Target field accepts<br/>PROTO base type?"}
    CheckField -->|Yes| CheckContext{"Valid in context?<br/>e.g., Robot ancestor"}
    CheckField -->|No| RejectType["Reject: Type mismatch"]
    
    CheckContext -->|Yes| CheckSlot{"Is Slot field?"}
    CheckContext -->|No| RejectContext["Reject: Missing ancestor"]
    
    CheckSlot -->|Yes| ValidateSlotType{"Slot types match?"}
    CheckSlot -->|No| ValidateBoundingObject{"Bounding object rules?"}
    
    ValidateSlotType -->|Yes| AllowInsert["Allow insertion"]
    ValidateSlotType -->|No| RejectSlot["Reject: Slot type mismatch"]
    
    ValidateBoundingObject -->|Valid| AllowInsert
    ValidateBoundingObject -->|Invalid| RejectBounding["Reject: Invalid in bounding"]
```

**Diagram: PROTO Node Validation Flow**

**Validation Functions:**
- **`WbNodeUtilities::isAllowedToInsert()`** - Main validation [src/webots/nodes/utils/WbNodeUtilities.cpp:127-430]()
- **`WbNodeFactory::validateExistingChildNode()`** - Post-insertion validation [src/webots/vrml/WbNode.cpp:776-849]()
- **`WbNode::validate()`** - Recursive descendant validation [src/webots/vrml/WbNode.cpp:776-849]()

Sources: [src/webots/nodes/utils/WbNodeUtilities.cpp:127-430](), [src/webots/vrml/WbNode.cpp:776-849]()

---

## PROTO Asset Management

### Asset URL Resolution

PROTO files can reference external assets (textures, meshes) using relative or absolute URLs:

**URL Resolution Priority:**
1. Relative to PROTO file location
2. Relative to world file location
3. Webots system paths

**Implementation:**
- **`WbUrl::resolveUrl(url)`** - Main resolution function [src/webots/vrml/WbNode.cpp:1006-1037]()
- **`WbUrl::combinePaths(url, parentPath)`** - Path combination [src/webots/vrml/WbProtoManager.cpp:136]()

### Texture File Tracking

```mermaid
graph TB
    ProtoInstance["PROTO Instance"]
    
    ProtoInstance --> ListTextures["listTextureFiles()"]
    ListTextures --> CheckImageTexture{"Node is<br/>ImageTexture?"}
    
    CheckImageTexture -->|Yes| CheckURL["Check 'url' MFString field"]
    CheckImageTexture -->|No| RecurseChildren["Recurse into child nodes"]
    
    CheckURL --> ProtoCheck{"Asset in PROTO<br/>directory?"}
    ProtoCheck -->|Yes| SkipAsset["Skip - PROTO internal asset"]
    ProtoCheck -->|No| WorldCheck{"Asset in world<br/>directory?"}
    
    WorldCheck -->|Yes| AddToList["Add to texture list"]
    WorldCheck -->|No| SkipAsset
    
    RecurseChildren --> ListTextures
```

**Diagram: PROTO Texture File Discovery**

Sources: [src/webots/vrml/WbNode.cpp:1006-1037]()

---

## PROTO Manager Initialization

### System Startup

During Webots startup, the PROTO manager initializes its catalog:

**Initialization Steps:**
1. Load Webots system PROTO map from XML
2. Scan local directories for PROTO files
3. Build hierarchical PROTO tree structure
4. Generate PROTO info cache

**Key Methods:**
- **`loadWebotsProtoMap()`** - Load system PROTO catalog [src/webots/vrml/WbProtoManager.cpp:49-60]()
- **`retrieveLocalProtoDependencies()`** - Scan and parse local PROTOs [src/webots/scene_tree/WbAddNodeDialog.cpp:178-179]()
- **`generateProtoInfos(category, path)`** - Build PROTO metadata [src/webots/vrml/WbProtoManager.cpp:786-1044]()

Sources: [src/webots/vrml/WbProtoManager.cpp:42-60](), [src/webots/vrml/WbProtoManager.cpp:786-1044]()

---

## Advanced PROTO Features

### PROTO Info Metadata System

The system maintains cached metadata about available PROTOs:

**WbProtoInfo Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `mUrl` | `QString` | PROTO file location |
| `mBaseType` | `QString` | Base node type |
| `mLicense` | `QString` | License identifier |
| `mLicenseUrl` | `QString` | License document URL |
| `mDocumentationUrl` | `QString` | Documentation link |
| `mDescription` | `QString` | Human-readable description |
| `mSlotType` | `QString` | Slot type if applicable |
| `mTags` | `QStringList` | Search/filter tags |
| `mParameters` | `QStringList` | Parameter names |
| `mNeedsRobotAncestor` | `bool` | Requires Robot parent |

Sources: [src/webots/vrml/WbProtoManager.hpp:55-97]()

### PROTO Tree Item System

PROTOs are organized in a hierarchical tree for UI display:

```mermaid
graph TB
    Root["WbProtoTreeItem<br/>Root"]
    
    Root --> Category1["Category: Robots"]
    Root --> Category2["Category: Objects"]
    Root --> Category3["Category: Geometries"]
    
    Category1 --> Robot1["TwoWheeler.proto"]
    Category1 --> Robot2["Nao.proto"]
    
    Category2 --> Object1["Table.proto"]
    Category2 --> Object2["Chair.proto"]
    
    Category3 --> Geom1["Box.proto"]
    Category3 --> Geom2["Cylinder.proto"]
    
    Robot1 --> ProtoInfo1["WbProtoInfo<br/>metadata"]
    Object1 --> ProtoInfo2["WbProtoInfo<br/>metadata"]
```

**Diagram: PROTO Tree Organization**

**Tree Building:**
- **`WbProtoTreeItem`** - Tree node representation [src/webots/vrml/WbProtoTreeItem.cpp:1-250]()
- **`buildTree()`** - Construct tree from PROTO infos [src/webots/scene_tree/WbAddNodeDialog.cpp:436-644]()

Sources: [src/webots/vrml/WbProtoTreeItem.cpp:1-250](), [src/webots/scene_tree/WbAddNodeDialog.cpp:436-644]()

---

## PROTO System Performance Considerations

### Model Caching

PROTO models are cached in `WbProtoManager::mModels` to avoid redundant parsing:

**Cache Strategy:**
- Models loaded once and reused for all instances
- Reference counting via `WbProtoModel::ref()` and `unref()`
- Models deleted when last instance is destroyed

### Regeneration Optimization

Template regeneration can be expensive. The system optimizes by:

1. **Regeneration Blocking** - Defer during bulk operations [src/webots/nodes/utils/WbTemplateManager.cpp:71-91]()
2. **Lazy Regeneration** - Mark nodes but regenerate later [src/webots/nodes/utils/WbTemplateManager.cpp:71-91]()
3. **Selective Updates** - Only regenerate affected subtrees

Sources: [src/webots/nodes/utils/WbTemplateManager.cpp:71-91](), [src/webots/vrml/WbProtoManager.cpp:63-68]()

---

## PROTO Clipboard and Copy/Paste

### EXTERNPROTO Clipboard Buffer

When copying PROTO nodes, their EXTERNPROTO declarations are saved:

```mermaid
graph LR
    subgraph "Copy Operation"
        SelectNode["Select PROTO Node"]
        CopyAction["Copy Action"]
    end
    
    subgraph "Clipboard System"
        ClipBuffer["mExternProtoClipboardBuffer"]
        NodeClip["WbClipboard<br/>Node data"]
    end
    
    subgraph "Paste Operation"
        PasteAction["Paste Action"]
        RestoreDecl["Restore EXTERNPROTO declarations"]
        InsertNode["Insert PROTO instance"]
    end
    
    SelectNode --> CopyAction
    CopyAction --> ClipBuffer
    CopyAction --> NodeClip
    
    PasteAction --> ClipBuffer
    ClipBuffer --> RestoreDecl
    NodeClip --> InsertNode
    RestoreDecl --> InsertNode
```

**Diagram: PROTO Copy/Paste Flow**

**Implementation:**
- **`saveToExternProtoClipboardBuffer()`** - Store declarations [src/webots/scene_tree/WbSceneTree.cpp:326-329]()
- **`externProtoClipboardBuffer()`** - Retrieve declarations [src/webots/scene_tree/WbSceneTree.cpp:345-347]()

Sources: [src/webots/scene_tree/WbSceneTree.cpp:301-354](), [src/webots/vrml/WbProtoManager.hpp:164-169]()

---

## Summary

The PROTO system provides a powerful extensibility mechanism through:

- **Reusable Definitions** - Template-based node creation
- **Parameterization** - Configurable properties via field aliasing
- **Dynamic Regeneration** - Real-time template updates
- **Hierarchical Organization** - Nested PROTO support
- **Supervisor Integration** - Programmatic PROTO instantiation
- **Asset Management** - Automatic resource resolution
- **Type Safety** - Validation and error checking

Key integration points with other systems:
- **Scene Graph** ([#2.1](#2.1)) - PROTO instances are nodes in the scene tree
- **Supervisor API** ([#3.2](#3.2)) - Dynamic PROTO node creation
- **File System** - PROTO discovery and loading from project directories

Sources: [src/webots/vrml/WbProtoManager.cpp:1-1500](), [src/webots/vrml/WbNode.cpp:1-2500](), [src/webots/nodes/utils/WbTemplateManager.cpp:1-450]()

---

# Page: Physics Simulation

# Physics Simulation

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

</details>



## Purpose and Scope

This document describes the physics simulation system in Webots, including the integration with the Open Dynamics Engine (ODE), rigid body dynamics, collision detection, contact handling, and joint mechanics. For information about the scene graph structure that contains physics objects, see [Scene Graph and Node System](#2.1). For information about robot control and sensors, see [Robot Control APIs](#3).

## Architecture Overview

Webots uses the Open Dynamics Engine (ODE) as its physics backend, wrapping ODE functionality within the `WbSolid` class hierarchy and managing physics computation through a structured stepping mechanism integrated with the scene graph.

```mermaid
graph TB
    subgraph "Scene Graph Layer"
        WbNode["WbNode<br/>Base scene node"]
        WbBaseNode["WbBaseNode<br/>Finalization & WREN/ODE setup"]
        WbMatter["WbMatter<br/>Named entities"]
        WbSolid["WbSolid<br/>Physical objects<br/>dBodyID, dGeomID"]
        WbRobot["WbRobot<br/>Robot controllers"]
    end
    
    subgraph "Physics Configuration"
        WbPhysics["WbPhysics Node<br/>mass, density, centerOfMass<br/>inertiaMatrix, damping"]
        WbDamping["WbDamping Node<br/>linear, angular"]
        WbJointParameters["WbJointParameters<br/>springConstant<br/>dampingConstant"]
    end
    
    subgraph "ODE Physics Engine"
        dWorld["dWorldID<br/>Global physics world"]
        dSpace["dSpaceID<br/>Collision space"]
        dBody["dBodyID<br/>Rigid body dynamics"]
        dGeom["dGeomID<br/>Collision geometry"]
        dJoint["dJointID<br/>Constraints"]
        dMass["dMass<br/>Mass properties"]
    end
    
    subgraph "Collision Detection"
        BoundingObject["boundingObject field<br/>WbGeometry nodes"]
        ContactProperties["contactMaterial<br/>ContactProperties node"]
        WbOdeContact["WbOdeContact<br/>Contact handling"]
    end
    
    WbNode --> WbBaseNode
    WbBaseNode --> WbMatter
    WbMatter --> WbSolid
    WbSolid --> WbRobot
    
    WbSolid --> WbPhysics
    WbPhysics --> WbDamping
    
    WbSolid --> dBody
    WbSolid --> dGeom
    WbSolid --> dMass
    WbSolid --> BoundingObject
    
    dBody --> dWorld
    dGeom --> dSpace
    dJoint --> dWorld
    
    BoundingObject --> dGeom
    ContactProperties --> WbOdeContact
    WbOdeContact --> dJoint
    
    WbJointParameters --> dJoint
```

**Sources:** [src/webots/nodes/WbSolid.hpp](), [src/webots/nodes/WbSolid.cpp:1-300](), [src/webots/nodes/WbRobot.hpp](), [docs/discord/documentation.md:169-233]()

## WbSolid: The Core Physics Object

The `WbSolid` class is the fundamental physics-enabled node in Webots. Every physical object in the simulation is represented by a `WbSolid` or its subclasses (`WbRobot`, etc.). Each `WbSolid` maintains references to ODE objects and manages the synchronization between Webots scene graph and ODE physics state.

### Key Physics Fields

| Field | Type | Purpose |
|-------|------|---------|
| `physics` | SFNode (WbPhysics) | Enables physics and defines mass properties |
| `boundingObject` | SFNode (WbGeometry) | Collision geometry |
| `contactMaterial` | SFString | Material name for contact properties |
| `immersionProperties` | MFNode | Fluid dynamics properties |
| `linearVelocity` | SFVector3 | Hidden field for initial velocity |
| `angularVelocity` | SFVector3 | Hidden field for initial angular velocity |

**Sources:** [src/webots/nodes/WbSolid.cpp:145-163]()

### Mass and Inertia Computation

```mermaid
graph LR
    subgraph "Mass Calculation Pipeline"
        WbPhysics["WbPhysics node<br/>mass field<br/>density field<br/>centerOfMass field<br/>inertiaMatrix field"]
        
        BoundingGeometry["Bounding Object<br/>WbBox, WbSphere<br/>WbCylinder, WbCapsule"]
        
        ComputeVolume["computeVolume()<br/>Calculate from geometry"]
        
        ComputeMass["Mass Calculation:<br/>mass = density × volume<br/>or use explicit mass"]
        
        ComputeInertia["Inertia Calculation:<br/>Use inertiaMatrix if specified<br/>or compute from geometry"]
        
        dMassStruct["dMass structure<br/>ODE mass object"]
        
        dBodySetMass["dBodySetMass()<br/>Apply to ODE body"]
    end
    
    WbPhysics --> ComputeMass
    BoundingGeometry --> ComputeVolume
    ComputeVolume --> ComputeMass
    WbPhysics --> ComputeInertia
    ComputeMass --> dMassStruct
    ComputeInertia --> dMassStruct
    dMassStruct --> dBodySetMass
```

The mass properties are computed in `WbSolid::updateOdeMass()`. If the `physics` node's `mass` field is -1 (default), mass is computed from density and volume. The inertia matrix can be explicitly specified or computed from the bounding object geometry.

**Sources:** [src/webots/nodes/WbSolid.cpp:1800-1900]()

## Physics Stepping Mechanism

Physics simulation in Webots proceeds through a carefully orchestrated stepping mechanism that integrates with the scene graph update cycle.

```mermaid
sequenceDiagram
    participant SM as WbSimulationState
    participant World as WbWorld
    participant Solid as WbSolid
    participant Robot as WbRobot
    participant ODE as ODE Engine
    participant Contacts as WbOdeContact
    
    Note over SM,ODE: Physics Step Begin (basicTimeStep ms)
    
    SM->>World: step()
    World->>Robot: prePhysicsStep(ms)
    Robot->>Solid: prePhysicsStep(ms)
    
    Note over Solid: Apply motor forces<br/>Update kinematic objects<br/>Apply propeller thrust
    
    Solid->>ODE: dBodyAddForce()<br/>dBodyAddTorque()
    
    World->>ODE: dWorldQuickStep(timeStep)
    
    Note over ODE: Collision detection<br/>Contact joint creation<br/>Constraint solving<br/>Integration
    
    ODE->>Contacts: webots_physics_collide()
    Contacts->>ODE: dJointAttach(contactJoint)
    
    ODE-->>World: Physics step complete
    
    World->>Solid: postPhysicsStep()
    Solid->>Robot: postPhysicsStep()
    
    Note over Solid: Read back ODE state:<br/>position, orientation<br/>linear & angular velocity
    
    Robot->>Robot: Update sensors<br/>Process battery consumption<br/>Reset physics if needed
```

**Sources:** [src/webots/nodes/WbSolid.cpp:680-710](), [src/webots/nodes/WbRobot.cpp:680-710]()

### prePhysicsStep

Called before ODE stepping, `WbSolid::prePhysicsStep()` applies forces and torques to the ODE body:

- Motor forces and torques from joints
- Kinematic differential wheels motion
- Propeller thrust forces
- User-applied forces (via Supervisor API)

For kinematic solids (physics enabled but `mass` = 0), positions are updated directly without ODE integration.

**Sources:** [src/webots/nodes/WbSolid.cpp:680-684]()

### postPhysicsStep

After ODE stepping, `WbSolid::postPhysicsStep()` synchronizes the Webots scene with ODE state:

- Reads position and orientation from `dBodyGetPosition()` and `dBodyGetRotation()`
- Reads velocities from `dBodyGetLinearVel()` and `dBodyGetAngularVel()`
- Updates WREN transform for rendering
- Handles sleeping state detection
- Manages battery consumption for robots
- Triggers immersion calculations if in fluid

**Sources:** [src/webots/nodes/WbSolid.cpp:686-710](), [src/webots/nodes/WbRobot.cpp:686-710]()

## Collision Detection and Contact Handling

Webots uses ODE's collision detection system with custom contact handling through the `WbOdeContact` class.

### Bounding Objects

The `boundingObject` field of a `WbSolid` defines its collision geometry. Supported geometries include:

- `Box`, `Sphere`, `Cylinder`, `Capsule`, `Cone`
- `Plane` (for infinite surfaces)
- `IndexedFaceSet` (triangle meshes)
- `ElevationGrid` (heightmaps)
- `Group` nodes containing multiple geometries (compound collision)

Each bounding object is converted to a corresponding ODE `dGeomID` in `WbSolid::createOdeGeom()`.

**Sources:** [src/webots/nodes/WbSolid.cpp:1200-1400]()

### Contact Point Generation

```mermaid
graph TB
    subgraph "Collision Detection Phase"
        dSpaceCollide["dSpaceCollide2()<br/>Broad phase collision"]
        NearCallback["staticCollideCallback()<br/>Near callback function"]
        dCollide["dCollide()<br/>Generate contact points"]
    end
    
    subgraph "Contact Processing"
        WbOdeContact["WbOdeContact::handleCollision()<br/>Process each contact"]
        
        CheckMaterial["Look up ContactProperties<br/>based on contactMaterial"]
        
        SetParameters["Set contact parameters:<br/>mu (friction)<br/>bounce<br/>bounceVelocity<br/>softCFM, softERP"]
        
        CreateJoint["dJointCreateContact()<br/>Create contact joint"]
        AttachJoint["dJointAttach()<br/>Attach to bodies"]
    end
    
    dSpaceCollide --> NearCallback
    NearCallback --> dCollide
    dCollide --> WbOdeContact
    WbOdeContact --> CheckMaterial
    CheckMaterial --> SetParameters
    SetParameters --> CreateJoint
    CreateJoint --> AttachJoint
```

The contact handling pipeline:

1. **Broad Phase**: `dSpaceCollide2()` identifies potentially colliding geometry pairs
2. **Narrow Phase**: `dCollide()` generates detailed contact points with positions, normals, and penetration depths
3. **Contact Processing**: `WbOdeContact::handleCollision()` configures contact joint parameters based on material properties
4. **Constraint Creation**: ODE contact joints are created and attached to the colliding bodies

**Sources:** [src/webots/ode/WbOdeContact.cpp](), [src/webots/nodes/WbSolid.cpp:2000-2100]()

### Contact Properties

The `ContactProperties` node defines material interaction parameters:

| Property | Default | Purpose |
|----------|---------|---------|
| `mu` | `FLT_MAX` | Coulomb friction coefficient |
| `bounce` | 0.5 | Coefficient of restitution (0=inelastic, 1=elastic) |
| `bounceVelocity` | 0.01 m/s | Minimum velocity for bounce |
| `softCFM` | 0.001 | Constraint Force Mixing (contact softness) |
| `softERP` | 0.2 | Error Reduction Parameter (contact stiffness) |
| `coulombFriction` | MFVec2f | Anisotropic friction coefficients |

Materials are matched using the `contactMaterial` string field in `WbSolid` nodes.

**Sources:** [docs/discord/documentation.md:207-255]()

## ODE Body and Geometry Management

### Body Creation

When a `WbSolid` has a `physics` node, an ODE body is created:

```cpp
// Simplified from WbSolid::createOdeObjects()
mBody = dBodyCreate(dWorld);
dBodySetData(mBody, this);  // Store WbSolid pointer
updateOdeMass();  // Compute and set mass
dBodySetPosition(mBody, x, y, z);
dBodySetRotation(mBody, R);  // 3x3 rotation matrix
```

The body is added to the global `dWorldID` managed by `WbOdeContext`.

**Sources:** [src/webots/nodes/WbSolid.cpp:1100-1200]()

### Geometry Creation

Collision geometries are created from the `boundingObject` field:

```cpp
// Example: Box bounding object
dGeomID geom = dCreateBox(dSpace, sizeX, sizeY, sizeZ);
dGeomSetBody(geom, mBody);  // Attach to body
dGeomSetData(geom, odeGeomData);  // Store metadata
```

Geometries are added to collision spaces (`dSpaceID`) organized hierarchically for efficient collision detection.

**Sources:** [src/webots/nodes/WbSolid.cpp:1400-1600]()

### Solid Merging

For complex assemblies (e.g., a robot with many parts), Webots can merge multiple `WbSolid` nodes into a single ODE body via `WbSolidMerger`. This improves performance and stability by reducing the number of joints and contacts.

Merging occurs when:
- A parent `WbSolid` has a child `WbSolid` connected via a joint with locked position
- The merged solid has its ODE body destroyed and its mass/geometry transferred to the parent

**Sources:** [src/webots/nodes/WbSolid.cpp:2500-2700]()

## Joints and Mechanical Constraints

Webots supports various joint types that map to ODE constraint joints.

### Joint Types and ODE Mapping

| Webots Joint | ODE Joint | Degrees of Freedom |
|--------------|-----------|-------------------|
| `HingeJoint` | `dHingeJoint` | 1 (rotation around axis) |
| `Hinge2Joint` | `dHinge2Joint` | 2 (two perpendicular rotation axes) |
| `SliderJoint` | `dSliderJoint` | 1 (translation along axis) |
| `BallJoint` | `dBallJoint` | 3 (rotation in all directions) |
| `Track` | Multiple `dHingeJoint` | Chain of hinge joints |

**Sources:** [src/webots/nodes/WbJoint.cpp:1-100](), [docs/discord/documentation.md:139-160]()

### Joint Parameters

The `JointParameters` node configures joint behavior:

```mermaid
graph LR
    subgraph "JointParameters Configuration"
        Position["position field<br/>Current joint position"]
        Axis["axis field<br/>Joint axis direction"]
        Anchor["anchor field<br/>Joint attachment point"]
        Spring["springConstant<br/>dampingConstant"]
        Stops["minStop, maxStop<br/>Position limits"]
    end
    
    subgraph "ODE Joint Configuration"
        dParamLoStop["dParamLoStop<br/>Lower limit"]
        dParamHiStop["dParamHiStop<br/>Upper limit"]
        dParamFMax["dParamFMax<br/>Maximum motor force"]
        dParamVel["dParamVel<br/>Target velocity"]
    end
    
    Position --> dParamVel
    Stops --> dParamLoStop
    Stops --> dParamHiStop
    Spring --> dParamFMax
```

Springs and dampers are implemented using ODE's joint motors with feedback:

```cpp
// Spring-damper implementation (simplified)
double force = -springConstant * (position - restPosition) 
               - dampingConstant * velocity;
dJointAddHingeTorque(joint, force);
```

**Sources:** [src/webots/nodes/WbJoint.cpp:140-250](), [docs/discord/documentation.md:139-160]()

### Motors

`WbMotor` devices control joints by setting ODE motor parameters:

- **Position Control**: Sets target position, motor moves joint to reach it
- **Velocity Control**: Sets constant angular/linear velocity
- **Torque/Force Control**: Applies direct force to joint

Motor control is applied in `WbMotor::prePhysicsStep()` by calling ODE functions like `dJointSetHingeParam()` with parameters like `dParamVel` and `dParamFMax`.

**Sources:** [src/webots/nodes/WbMotor.cpp]()

## Kinematic vs Dynamic Modes

### Dynamic Mode

When `WbPhysics.mass` > 0, the solid is fully dynamic:
- ODE integrates forces to compute accelerations
- Position and velocity are determined by physics
- Contacts generate reaction forces
- Affected by gravity

### Kinematic Mode

When `WbPhysics` is present but `mass` = 0 (or `density` = 0):
- The solid is "kinematic" - moves based on prescribed motion, not forces
- Position is set directly, not through force integration
- Still participates in collision detection
- Can push dynamic objects but is not pushed back
- Useful for animated objects, conveyor belts, etc.

The flag `mIsKinematic` tracks this state in `WbSolid`.

**Sources:** [src/webots/nodes/WbSolid.cpp:100-110](), [src/webots/nodes/WbSolid.cpp:680-710]()

### No Physics

When `physics` field is NULL:
- The solid is purely geometric
- No collision detection
- No forces applied
- Rendered but not simulated
- Useful for decorative objects

**Sources:** [src/webots/nodes/WbSolid.cpp:300-400]()

## Advanced Physics Features

### Damping

The `WbDamping` node specifies linear and angular damping:

```cpp
// Applied in WbSolid::addOdeDamping()
dBodySetLinearDamping(body, linear);
dBodySetAngularDamping(body, angular);
```

Damping reduces velocities over time, simulating air resistance and internal friction.

**Sources:** [src/webots/nodes/WbSolid.cpp:1700-1750]()

### Fluid Dynamics and Immersion

`WbImmersionProperties` enables basic fluid simulation:

- Buoyancy forces based on immersed volume
- Drag forces proportional to velocity
- Viscous damping in fluid
- Multiple fluids supported via `WbFluid` nodes

Immersion is computed by intersecting the bounding object with fluid volumes. Forces are applied in `WbSolid::addOdeFluidForces()`.

**Sources:** [src/webots/nodes/WbSolid.cpp:140-141]()

### Contact Point Retrieval

The Supervisor API allows reading contact points for physics debugging:

```cpp
// Via Supervisor API
int n = wb_supervisor_node_get_number_of_contact_points(nodeRef);
WbContactPoint point = wb_supervisor_node_get_contact_point(nodeRef, index);
// Returns: point_x, point_y, point_z, force_x, force_y, force_z
```

This is useful for force sensors, contact detection, and validation.

**Sources:** [docs/discord/technical-questions-2020.md:96-110]()

### Center of Mass and Inertia Visualization

Webots can display:
- Local center of mass (orange sphere)
- Global center of mass (red sphere, for compound structures)
- Support polygon (for balance analysis)

These are rendered through WREN but computed from ODE mass properties.

**Sources:** [src/webots/nodes/WbSolid.cpp:120-145]()

## Physics Configuration Summary

### Minimal Physics Setup

To enable physics for a solid:

1. Add a `Physics` node to the `physics` field
2. Set `mass` (explicit) or `density` (computed from volume)
3. Add a `boundingObject` for collision detection
4. Optionally set `centerOfMass` and `inertiaMatrix`

### Example: Simple Dynamic Sphere

```
Solid {
  translation 0 1 0
  children [
    Shape {
      geometry Sphere { radius 0.1 }
    }
  ]
  boundingObject Sphere { radius 0.1 }
  physics Physics {
    density 1000  # kg/m³
  }
}
```

ODE will compute mass from density × volume and simulate the sphere falling under gravity.

**Sources:** [docs/discord/documentation.md:159-178]()

### Performance Considerations

- **Use compound geometries sparingly**: Each `dGeomID` adds collision detection cost
- **Merge solids when possible**: Reduces joint and contact counts
- **Adjust ODE parameters**: `CFM` and `ERP` in `WorldInfo` affect stability vs. accuracy
- **Disable physics for static decorations**: Set `physics NULL` for non-interactive objects
- **Use appropriate time step**: `basicTimeStep` should match controller needs; smaller = more accurate but slower

**Sources:** [src/webots/nodes/WbSolid.cpp:2500-2700]()

## Key Classes Reference

| Class | Location | Role |
|-------|----------|------|
| `WbSolid` | [src/webots/nodes/WbSolid.hpp]() | Core physics-enabled node, manages ODE body and geometry |
| `WbPhysics` | [src/webots/nodes/WbPhysics.cpp]() | Physics properties node (mass, inertia, damping) |
| `WbOdeContext` | [src/webots/ode/WbOdeContext.cpp]() | Global ODE world and space management |
| `WbOdeContact` | [src/webots/ode/WbOdeContact.cpp]() | Contact handling and material properties |
| `WbSolidMerger` | [src/webots/nodes/WbSolidMerger.cpp]() | Merges multiple solids into single ODE body |
| `WbJoint` | [src/webots/nodes/WbJoint.cpp]() | Base class for articulated joints |
| `WbMotor` | [src/webots/nodes/WbMotor.cpp]() | Motor device for joint actuation |
| `WbDamping` | [src/webots/nodes/WbDamping.cpp]() | Damping parameters node |

**Sources:** [src/webots/nodes/WbSolid.hpp](), [src/webots/nodes/WbSolid.cpp:1-300]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md](docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md)
- [docs/guide/controller-plugin.md](docs/guide/controller-plugin.md)
- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/fast-button.png](docs/guide/images/fast-button.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [docs/guide/the-user-interface.md](docs/guide/the-user-interface.md)
- [docs/reference/camera.md](docs/reference/camera.md)
- [docs/reference/changelog-r2020.md](docs/reference/changelog-r2020.md)
- [docs/reference/display.md](docs/reference/display.md)
- [docs/reference/images/recognition_segmentation_image.png](docs/reference/images/recognition_segmentation_image.png)
- [docs/reference/lidar.md](docs/reference/lidar.md)
- [docs/reference/rangefinder.md](docs/reference/rangefinder.md)
- [docs/reference/recognition.md](docs/reference/recognition.md)
- [docs/reference/robot.md](docs/reference/robot.md)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/dark/fast_button.png](resources/icons/dark/fast_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/icons/light/fast_button.png](resources/icons/light/fast_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [resources/wren/shaders/encode_depth.frag](resources/wren/shaders/encode_depth.frag)
- [resources/wren/shaders/encode_depth.vert](resources/wren/shaders/encode_depth.vert)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



## Purpose and Scope

This document describes the rendering pipeline in Webots, which is responsible for generating the 3D visualization shown in the main window and producing sensor data for cameras, lidars, and range finders. The rendering pipeline uses the WREN (Webots Rendering ENgine) library, a wrapper around OpenGL, to perform hardware-accelerated 3D graphics rendering.

For information about the scene graph structure that defines what is rendered, see [Scene Graph and Node System](#2.1). For details about physics simulation, see [Physics Simulation](#2.3). For user interface elements that control rendering, see [3D View and Interaction](#4.3).

---

## Architecture Overview

The rendering pipeline consists of several layers, from high-level view management to low-level OpenGL operations:

```mermaid
graph TB
    subgraph "View Layer"
        WbView3D["WbView3D<br/>Main 3D window"]
        WbSimulationView["WbSimulationView<br/>Contains 3D view + scene tree"]
    end
    
    subgraph "Rendering Context"
        WbWrenRenderingContext["WbWrenRenderingContext<br/>OpenGL/WREN context manager"]
        WbWrenOpenGlContext["WbWrenOpenGlContext<br/>OpenGL context wrapper"]
    end
    
    subgraph "WREN Engine"
        WrViewport["wr_viewport<br/>Viewport management"]
        WrCamera["wr_camera<br/>Camera and projection"]
        WrScene["wr_scene<br/>Scene graph rendering"]
        WrTransform["wr_transform<br/>Transform hierarchy"]
    end
    
    subgraph "Sensor Rendering"
        WbCamera["WbCamera<br/>Camera device"]
        WbLidar["WbLidar<br/>Lidar device"]
        WbRangeFinder["WbRangeFinder<br/>Range finder device"]
        DepthShader["encode_depth.frag<br/>Depth encoding shader"]
    end
    
    subgraph "Scene Data"
        WbBaseNode["WbBaseNode<br/>Node with WREN representation"]
        WbSolid["WbSolid<br/>Physical object with rendering"]
    end
    
    WbSimulationView --> WbView3D
    WbView3D --> WbWrenRenderingContext
    WbWrenRenderingContext --> WbWrenOpenGlContext
    WbWrenRenderingContext --> WrViewport
    WbWrenRenderingContext --> WrCamera
    WrViewport --> WrScene
    WrScene --> WrTransform
    
    WbCamera --> WbWrenRenderingContext
    WbLidar --> WbWrenRenderingContext
    WbRangeFinder --> WbWrenRenderingContext
    WbCamera --> DepthShader
    WbLidar --> DepthShader
    WbRangeFinder --> DepthShader
    
    WbBaseNode --> WrTransform
    WbSolid --> WbBaseNode
```

**Sources:** [src/webots/gui/WbView3D.cpp:95-230](), [src/webots/gui/WbView3D.hpp:53-54](), [src/webots/gui/WbSimulationView.cpp:60-156]()

---

## Main Rendering Loop

Rendering is triggered at two different rates depending on the simulation state:

```mermaid
sequenceDiagram
    participant Sim as WbSimulationState
    participant View as WbView3D
    participant Context as WbWrenRenderingContext
    participant WREN as WREN Engine
    participant Sensors as Sensor Devices
    
    Note over Sim: Physics step completes
    Sim->>View: controllerReadRequestsCompleted signal
    View->>View: refresh()
    
    alt Simulation Paused
        View->>View: renderLater() - schedule refresh
    else Video Recording Active
        View->>View: Check refresh time vs video framerate
        opt Time for new frame
            View->>View: renderNow()
        end
    else Normal Running
        View->>View: Check FPS limit from WorldInfo
        opt Enough time elapsed
            View->>View: renderNow()
        end
    end
    
    View->>Context: Prepare rendering context
    Context->>WREN: Update scene transforms
    Context->>WREN: Update lighting
    
    View->>WREN: Render main viewport
    WREN-->>View: Frame rendered
    
    View->>Sensors: Trigger sensor rendering
    Sensors->>WREN: Render sensor-specific views
    WREN-->>Sensors: Depth/color buffers
    
    Note over View: Display frame and overlays
```

**Sources:** [src/webots/gui/WbView3D.cpp:325-353](), [src/webots/gui/WbSimulationView.cpp:137-141]()

### Frame Rate Control

The rendering framerate is controlled by `WorldInfo.fps` field, which defaults to 60 FPS. The actual rendering rate calculation:

| Simulation State | Rendering Behavior |
|------------------|-------------------|
| **Paused** | `renderLater()` schedules next frame on demand |
| **Video Recording** | Renders at video framerate using `WbVideoRecorder::displayRefresh()` |
| **Normal Running** | Limits to `1000.0 / worldInfo->fps()` milliseconds per frame |

The `mLastRefreshTimer` tracks elapsed time since the last render to enforce the FPS limit.

**Sources:** [src/webots/gui/WbView3D.cpp:325-353](), [src/webots/gui/WbView3D.cpp:128-129]()

---

## WREN Rendering Engine

WREN (Webots Rendering ENgine) is Webots' custom OpenGL wrapper that abstracts low-level graphics operations. The `WbWrenRenderingContext` singleton manages the WREN state:

```mermaid
graph TB
    subgraph "WbWrenRenderingContext Responsibilities"
        Init["initialize()<br/>Setup OpenGL context"]
        Viewport["Viewport management<br/>Screen dimensions"]
        Camera["Camera configuration<br/>Projection, FOV"]
        Scene["Scene graph<br/>wr_scene"]
        Lighting["Lighting setup<br/>Directional/point lights"]
        Shadows["Shadow rendering"]
        PostProcess["Post-processing<br/>Bloom, GTAO, HDR"]
        Overlays["Texture overlays<br/>Camera/Display/RangeFinder"]
    end
    
    Init --> Viewport
    Init --> Camera
    Init --> Scene
    Init --> Lighting
    Lighting --> Shadows
    Scene --> PostProcess
    PostProcess --> Overlays
```

Key initialization sequence:

1. **OpenGL Context Creation**: `WbWrenOpenGlContext::makeWrenCurrent()` activates the OpenGL context
2. **WREN Initialization**: `wr_gl_state_init()` sets up WREN's internal state
3. **Viewport Setup**: `wr_viewport_set_size()` configures rendering dimensions
4. **Camera Setup**: `wr_camera` configured with projection mode and field of view
5. **Scene Graph**: `wr_scene` created to hold renderable objects

**Sources:** [src/webots/gui/WbView3D.cpp:132-134](), [src/webots/gui/WbGuiApplication.cpp:435-437]()

---

## Rendering Modes and Projections

### Polygon Rendering Modes

Webots supports two rendering modes controlled through `WbView3D::setRenderingMode()`:

| Mode | WREN Constant | Description | Shortcut |
|------|--------------|-------------|----------|
| **Plain** | `WR_VIEWPORT_POLYGON_MODE_FILL` | Standard solid polygon rendering | F11 |
| **Wireframe** | `WR_VIEWPORT_POLYGON_MODE_LINE` | Renders only polygon edges | F12 |

**Sources:** [src/webots/gui/WbView3D.cpp:514-540](), [src/webots/user_commands/WbActionManager.cpp:225-251]()

### Camera Projection Modes

The 3D view supports two projection types:

| Projection | WREN Constant | Description | Shortcut |
|-----------|--------------|-------------|----------|
| **Perspective** | `WR_CAMERA_PROJECTION_MODE_PERSPECTIVE` | Standard perspective projection with vanishing points | F9 |
| **Orthographic** | `WR_CAMERA_PROJECTION_MODE_ORTHOGRAPHIC` | Parallel projection without perspective distortion | F10 |

The orthographic view height is stored in the perspective file and can be adjusted with mouse wheel scrolling.

**Sources:** [src/webots/gui/WbView3D.cpp:232-238](), [src/webots/gui/WbView3D.cpp:506-512]()

---

## Sensor Rendering

Cameras, Lidars, and RangeFinders use the rendering pipeline to generate sensor data:

```mermaid
graph TB
    subgraph "Sensor Types"
        Camera["Camera Device<br/>RGB + Recognition + Segmentation"]
        Lidar["Lidar Device<br/>Depth scan + Point cloud"]
        RangeFinder["RangeFinder Device<br/>Depth image"]
    end
    
    subgraph "Rendering Process"
        SetupCamera["Setup sensor camera<br/>Position, FOV, resolution"]
        RenderScene["Render scene from sensor POV"]
        CaptureBuffer["Capture OpenGL buffers<br/>Color, depth, stencil"]
        EncodeDepth["Apply depth encoding shader<br/>encode_depth.frag"]
        ProcessData["Process sensor-specific data<br/>Point cloud, recognition, etc."]
    end
    
    subgraph "Special Projections"
        Spherical["Spherical Camera<br/>Fisheye effect"]
        Cylindrical["Cylindrical Camera<br/>Equirectangular projection"]
        MultiCamera["Multi-camera rendering<br/>Up to 6 subcameras for 360°"]
    end
    
    Camera --> SetupCamera
    Lidar --> SetupCamera
    RangeFinder --> SetupCamera
    
    SetupCamera --> RenderScene
    RenderScene --> CaptureBuffer
    CaptureBuffer --> EncodeDepth
    EncodeDepth --> ProcessData
    
    Camera --> Spherical
    Camera --> Cylindrical
    Spherical --> MultiCamera
    Cylindrical --> MultiCamera
```

**Sources:** [docs/reference/camera.md:129-158](), [docs/reference/lidar.md:28-46](), [docs/reference/rangefinder.md:29-39]()

### Camera Rendering Features

Cameras support advanced rendering features configured through their fields:

| Feature | Field | Description |
|---------|-------|-------------|
| **Anti-aliasing** | `antiAliasing` | Smooths jagged edges in rendered images |
| **Motion Blur** | `motionBlur` | Blends current frame with previous frames based on pixel response time |
| **Bloom** | `bloomThreshold` | Overexposes bright pixels to simulate camera overexposure |
| **Ambient Occlusion** | `ambientOcclusionRadius` | Adds shadows in crevices and corners (GTAO) |
| **Exposure** | `exposure` | Photometric exposure in J/m² |
| **Noise** | `noise` | Gaussian noise on RGB channels |
| **Noise Mask** | `noiseMaskUrl` | Custom noise texture for realistic grain |

**Sources:** [docs/reference/camera.md:72-111]()

### Depth Encoding Shader

The `encode_depth.frag` shader converts the OpenGL z-buffer (logarithmic, non-linear) into linear depth values:

```
Input: gl_FragCoord.z (non-linear depth from OpenGL)
Process: 
  1. Reconstruct linear depth from perspective projection
  2. Apply near/far plane mapping
  3. Clamp to [minRange, maxRange]
Output: Linear depth in meters
```

This shader is used by:
- **RangeFinder**: Full depth image
- **Lidar**: Depth values for laser scan lines
- **Camera Recognition**: Depth testing for occlusion

**Sources:** [resources/wren/shaders/encode_depth.frag:1-8](), [docs/reference/rangefinder.md:29-39]()

### Spherical and Cylindrical Projections

For wide field-of-view sensors (>180°), Webots uses a multi-camera approach:

1. **Determine Required Cameras**: Based on `fieldOfView`, render up to 6 cameras (cube faces)
2. **Render Each Camera**: Standard planar projection for each face
3. **Reproject**: Apply spherical/cylindrical transformation to combine results
4. **Output**: Single image with desired projection

The frustums of active cameras are shown as magenta squares when `View > Optional Rendering > Show Camera Frustums` is enabled.

**Sources:** [docs/reference/camera.md:171-197]()

---

## Optional Renderings

Optional renderings are debug visualizations that overlay geometric information on the 3D view:

```mermaid
graph LR
    subgraph "Global Optional Renderings"
        CoordinateSystem["Coordinate System<br/>Ctrl+F1"]
        BoundingObjects["Bounding Objects<br/>Ctrl+F2"]
        ContactPoints["Contact Points<br/>Physics contacts"]
        ConnectorAxes["Connector Axes"]
        JointAxes["Joint Axes"]
    end
    
    subgraph "Sensor Optional Renderings"
        CameraFrustums["Camera Frustums<br/>Magenta pyramids"]
        LidarRays["Lidar Ray Paths<br/>Laser scan lines"]
        LidarPointCloud["Lidar Point Cloud<br/>3D points"]
        RangeFinderFrustums["RangeFinder Frustums"]
        DistanceSensorRays["DistanceSensor Rays"]
        RadarFrustums["Radar Frustums"]
    end
    
    subgraph "Per-Object Renderings"
        CenterOfMass["Center of Mass<br/>Global COM"]
        CenterOfBuoyancy["Center of Buoyancy"]
        SupportPolygon["Support Polygon<br/>Stability visualization"]
    end
    
    subgraph "Advanced Debug"
        Normals["Show Normals<br/>Surface normal vectors"]
        BoundingSphere["Bounding Sphere<br/>Debug only"]
        PhysicsClusters["Physics Clusters<br/>Debug only"]
        Skeleton["Skin Skeleton<br/>Bone hierarchy"]
    end
```

Optional renderings are enabled/disabled through:
- **Menu**: `View > Optional Rendering > [Feature Name]`
- **Actions**: Managed by `WbActionManager` with keyboard shortcuts
- **Persistence**: Saved in `.wbproj` perspective file

**Sources:** [src/webots/gui/WbView3D.cpp:166-189](), [src/webots/user_commands/WbActionManager.cpp:254-347]()

---

## Rendering State Management

The rendering state is managed across multiple components:

```mermaid
graph TB
    subgraph "State Sources"
        WbSimulationState["WbSimulationState<br/>Rendering enabled/disabled"]
        WbPerspective["WbPerspective<br/>Saved UI state per world"]
        WbPreferences["WbPreferences<br/>Global rendering settings"]
        WbActionManager["WbActionManager<br/>Action states"]
    end
    
    subgraph "State Consumers"
        WbView3D_State["WbView3D<br/>Applies rendering state"]
        WbWrenRenderingContext_State["WbWrenRenderingContext<br/>Configures WREN"]
        Sensors_State["Sensor Devices<br/>Render or skip"]
    end
    
    WbSimulationState -->|rendering flag| WbView3D_State
    WbPerspective -->|projection/rendering mode| WbView3D_State
    WbPreferences -->|shadows/antialiasing/GTAO| WbWrenRenderingContext_State
    WbActionManager -->|optional renderings| WbView3D_State
    
    WbView3D_State --> WbWrenRenderingContext_State
    WbView3D_State --> Sensors_State
```

### Rendering On/Off

Rendering can be disabled globally with `Ctrl+4` or via `--no-rendering` command line flag. When disabled:

1. **Main View**: Shows black overlay with "Rendering disabled" message
2. **Sensors**: Skip rendering, return no data
3. **Physics**: Continues running normally
4. **Performance**: Significantly faster for headless simulations

**Sources:** [src/webots/gui/WbView3D.cpp:326-330](), [src/webots/gui/WbSimulationView.cpp:129-131]()

### Perspective Persistence

Rendering state is saved per-world in `.wbproj` files:

```
projectionMode: PERSPECTIVE
renderingMode: PLAIN
globalOptionalRendering: "CoordinateSystem" "BoundingObject"
centerOfMass: "robot1_solid" "robot2_solid"
orthographicViewHeight: 15.5
```

**Sources:** [src/webots/app/WbPerspective.cpp:48-183]()

---

## Performance Considerations

### Frame Rate Limiting

The `WorldInfo.fps` field (default 60) limits rendering rate to avoid wasting GPU cycles:

```c++
const double maxFrameDuration = 1000.0 / mWorld->worldInfo()->fps();  // ms
if (lastRefreshDelta > maxFrameDuration)
  renderNow();
```

**Sources:** [src/webots/gui/WbView3D.cpp:347-350]()

### Expensive Features

Rendering features ordered by performance cost:

1. **Virtual Reality Headset**: Renders scene twice (once per eye) at high resolution
2. **Motion Blur**: Blends multiple frames, requires keeping frame history
3. **Spherical/Cylindrical Cameras**: Renders up to 6 cameras per sensor
4. **Lidar Point Cloud**: CPU-intensive point cloud generation
5. **Shadows**: Requires additional shadow map rendering passes
6. **Ambient Occlusion (GTAO)**: Screen-space effect with geometric searches
7. **Optional Renderings**: Each enabled option adds geometry to render

**Sources:** [docs/reference/camera.md:89-94](), [docs/reference/camera.md:171-181](), [docs/reference/lidar.md:44-46]()

### Optimization Strategies

To improve rendering performance:

| Strategy | Implementation | Impact |
|----------|----------------|--------|
| **Disable Rendering** | Set `rendering` to FALSE or use `Ctrl+4` | Fastest, no visual feedback |
| **Lower FPS Limit** | Reduce `WorldInfo.fps` | Proportional speedup |
| **Disable Shadows** | `Preferences > OpenGL > Disable shadows` | Moderate speedup |
| **Reduce Texture Quality** | `Preferences > OpenGL > Texture Quality` | Saves GPU memory |
| **Minimize Optional Renderings** | Disable unused debug visualizations | Minor speedup |
| **Use Planar Projections** | Avoid spherical/cylindrical cameras | Significant for wide-FOV sensors |

**Sources:** [src/webots/gui/WbGuiApplication.cpp:264-271]()

---

## Full Screen and Video Recording

### Full Screen Mode

Full screen mode (`Ctrl+Shift+F`) hides all UI elements except the 3D view:

1. **Hide Components**: Menu bar, status bar, toolbars, docks
2. **Show 3D View**: Maximized to entire window
3. **Lock Option**: Video recording locks full screen mode until recording stops
4. **Exit**: Press `ESC` to exit (or stop video recording)

**Sources:** [src/webots/gui/WbMainWindow.cpp:243-367]()

### Video Recording

Video recording uses the rendering pipeline to capture frames:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as WbMainWindow
    participant View as WbView3D
    participant Recorder as WbVideoRecorder
    participant File as Video File
    
    User->>MainWindow: Click "Make Movie"
    MainWindow->>User: Show dialog (resolution, quality, acceleration)
    User->>MainWindow: Start recording
    
    opt Full screen requested
        MainWindow->>MainWindow: setFullScreen(true, isRecording=true)
        Note over MainWindow: Lock full screen mode
    end
    
    MainWindow->>Recorder: Start recording
    Recorder->>Recorder: Open video encoder (FFmpeg)
    
    loop Each simulation step
        View->>View: refresh() triggered by physics
        View->>View: renderNow()
        View->>Recorder: Capture frame
        Recorder->>File: Encode and write frame
    end
    
    User->>MainWindow: Stop recording
    MainWindow->>Recorder: Stop recording
    Recorder->>File: Finalize video file
    Recorder->>MainWindow: Video complete
    MainWindow->>User: Open video in browser/player
    
    opt Full screen was locked
        MainWindow->>MainWindow: exitFullScreen()
    end
```

**Sources:** [src/webots/gui/WbSimulationView.cpp:143-150](), [src/webots/gui/WbMainWindow.cpp:232-234](), [docs/guide/the-user-interface.md:78-90]()

---

## Integration with Scene Graph

Each `WbBaseNode` in the scene graph creates corresponding WREN objects:

```mermaid
graph TB
    subgraph "Webots Scene Graph"
        WbWorldInfo["WbWorldInfo<br/>Background, lighting"]
        WbViewpoint["WbViewpoint<br/>Camera position"]
        WbSolid_Node["WbSolid<br/>Physical object"]
        WbShape["WbShape<br/>Visual geometry"]
        WbGeometry["WbGeometry<br/>Mesh data"]
    end
    
    subgraph "WREN Scene Graph"
        WrScene_Graph["wr_scene<br/>Root scene node"]
        WrTransform_Viewpoint["wr_transform<br/>Viewpoint transform"]
        WrCamera_Main["wr_camera<br/>Main camera"]
        WrTransform_Solid["wr_transform<br/>Solid transform"]
        WrRenderable["wr_renderable<br/>Mesh + material"]
        WrMaterial["wr_material<br/>Appearance properties"]
        WrMesh["wr_static_mesh<br/>Vertex/index data"]
    end
    
    WbWorldInfo -->|createWrenObjects| WrScene_Graph
    WbViewpoint -->|createWrenObjects| WrTransform_Viewpoint
    WbViewpoint --> WrCamera_Main
    WbSolid_Node -->|createWrenObjects| WrTransform_Solid
    WbShape -->|createWrenObjects| WrRenderable
    WbShape --> WrMaterial
    WbGeometry -->|createWrenObjects| WrMesh
    
    WrTransform_Viewpoint -.parent.-> WrScene_Graph
    WrCamera_Main -.attached to.-> WrTransform_Viewpoint
    WrTransform_Solid -.parent.-> WrScene_Graph
    WrRenderable -.parent.-> WrTransform_Solid
    WrMaterial -.used by.-> WrRenderable
    WrMesh -.used by.-> WrRenderable
```

When a node is modified (position, appearance, geometry):
1. Node's `updateXXX()` method is called
2. Corresponding WREN objects are updated
3. Next `renderNow()` reflects the changes

**Sources:** [src/webots/gui/WbView3D.cpp:132-134]()

---

# Page: Robot Control APIs

# Robot Control APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md](docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md)
- [docs/guide/controller-plugin.md](docs/guide/controller-plugin.md)
- [docs/guide/images/fast-button.png](docs/guide/images/fast-button.png)
- [docs/guide/the-user-interface.md](docs/guide/the-user-interface.md)
- [docs/reference/camera.md](docs/reference/camera.md)
- [docs/reference/changelog-r2020.md](docs/reference/changelog-r2020.md)
- [docs/reference/changelog-r2021.md](docs/reference/changelog-r2021.md)
- [docs/reference/display.md](docs/reference/display.md)
- [docs/reference/images/recognition_segmentation_image.png](docs/reference/images/recognition_segmentation_image.png)
- [docs/reference/lidar.md](docs/reference/lidar.md)
- [docs/reference/rangefinder.md](docs/reference/rangefinder.md)
- [docs/reference/recognition.md](docs/reference/recognition.md)
- [docs/reference/robot.md](docs/reference/robot.md)
- [include/controller/c/webots/robot.h](include/controller/c/webots/robot.h)
- [include/controller/cpp/webots/Robot.hpp](include/controller/cpp/webots/Robot.hpp)
- [resources/icons/dark/fast_button.png](resources/icons/dark/fast_button.png)
- [resources/icons/light/fast_button.png](resources/icons/light/fast_button.png)
- [resources/projects/libraries/qt_utils/graph2d/Line2D.hpp](resources/projects/libraries/qt_utils/graph2d/Line2D.hpp)
- [resources/projects/libraries/qt_utils/graph2d/Point2D.hpp](resources/projects/libraries/qt_utils/graph2d/Point2D.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp](resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/Pose.hpp](resources/projects/libraries/qt_utils/motion_editor/Pose.hpp)
- [resources/projects/plugins/robot_windows/generic/Makefile](resources/projects/plugins/robot_windows/generic/Makefile)
- [resources/wren/shaders/encode_depth.frag](resources/wren/shaders/encode_depth.frag)
- [resources/wren/shaders/encode_depth.vert](resources/wren/shaders/encode_depth.vert)
- [src/controller/cpp/Robot.cpp](src/controller/cpp/Robot.cpp)
- [src/controller/java/controller.i](src/controller/java/controller.i)
- [src/webots/app/WbContactPointsRepresentation.cpp](src/webots/app/WbContactPointsRepresentation.cpp)
- [src/webots/launcher/webots-linux.sh](src/webots/launcher/webots-linux.sh)
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



## Purpose and Scope

This document provides an overview of the robot controller APIs in Webots, which enable you to program robot behavior in simulation. The controller API allows you to read sensor data, control actuators, and interact with the simulation environment from your robot code.

This page covers the architectural foundations and common patterns across all controller APIs. For detailed information on specific topics, see:
- [Robot and Device APIs](#3.1) - Core functions like `wb_robot_step`, device management, and basic operations
- [Supervisor API](#3.2) - Advanced scene manipulation and simulation control
- [Sensor APIs](#3.3) - Detailed documentation for Camera, Lidar, RangeFinder, and other sensor devices
- [Multi-Language Bindings](#3.4) - Language-specific implementations
- [ROS Integration](#3.5) - ROS and ROS2 integration

## Controller Execution Architecture

Controllers are separate programs that communicate with Webots through the controller library (`libController`). Each robot in the simulation can run its own controller, and controllers execute independently while Webots manages the physics and rendering.

```mermaid
graph TB
    subgraph "Controller Process"
        Controller["Controller Program<br/>(C/C++/Python/Java/MATLAB)"]
        LibController["libController<br/>Controller Library"]
        Controller --> LibController
    end
    
    subgraph "Webots Process"
        WebotsCore["Webots Core<br/>WbSimulationState"]
        SceneGraph["Scene Graph<br/>WbNode, WbSolid"]
        Physics["Physics Engine<br/>ODE"]
        Rendering["Rendering<br/>WREN"]
        
        WebotsCore --> SceneGraph
        WebotsCore --> Physics
        WebotsCore --> Rendering
    end
    
    LibController <-.."IPC (pipe/socket)".-> WebotsCore
    
    Controller -->|"wb_robot_step(duration)"| LibController
    LibController -->|"Actuator commands"| WebotsCore
    WebotsCore -->|"Sensor data"| LibController
    LibController -->|"Return sensor data"| Controller
```

The controller follows a synchronous execution model where `wb_robot_step(duration)` blocks until the simulation advances by the specified duration. During this time:
1. Actuator commands are sent to Webots
2. Webots runs physics simulation steps
3. Sensor values are computed
4. Sensor data is returned to the controller

Sources: [docs/reference/robot.md:213-278](), [src/webots/launcher/webots-linux.sh:1-112]()

## Multi-Language API Architecture

The controller API is implemented as a layered system with C as the foundation. All other language bindings wrap the C API, ensuring consistent behavior across languages.

```mermaid
graph TD
    subgraph "Language Bindings"
        CAPI["C API<br/>robot.h, camera.h, device.h"]
        CPP["C++ API<br/>Robot.hpp, Camera.hpp"]
        Python["Python API<br/>controller module"]
        Java["Java API<br/>com.cyberbotics.webots.controller"]
        MATLAB["MATLAB API<br/>wb_* functions"]
    end
    
    subgraph "Controller Library"
        LibController["libController.so/.dll/.dylib<br/>C implementation"]
    end
    
    subgraph "Binding Mechanisms"
        DirectCPP["Direct C++ wrapper"]
        SWIG["SWIG<br/>controller.i"]
    end
    
    CAPI --> LibController
    CPP --> CAPI
    Python --> SWIG
    Java --> SWIG
    MATLAB --> SWIG
    SWIG --> CAPI
    DirectCPP --> CAPI
    CPP --> DirectCPP
```

### C API Foundation

The C API is defined in header files like `robot.h`, `camera.h`, `lidar.h`, etc. Functions follow the naming convention `wb_<device>_<action>`:

```c
// From robot.h
int wb_robot_step(int duration);
WbDeviceTag wb_robot_get_device(const char *name);

// From camera.h  
void wb_camera_enable(WbDeviceTag tag, int sampling_period);
const unsigned char *wb_camera_get_image(WbDeviceTag tag);
```

Sources: [include/controller/c/webots/robot.h:1-134](), [docs/reference/robot.md:125-278]()

### C++ Wrapper

The C++ API provides object-oriented wrappers around the C functions. Each device type has a corresponding C++ class that inherits from `Device`:

```cpp
class Robot {
    Robot();
    virtual int step(int duration);
    Device *getDevice(const std::string &name);
    Camera *getCamera(const std::string &name);
    // ...
};

class Camera : public Device {
    virtual void enable(int samplingPeriod);
    const unsigned char *getImage() const;
    // ...
};
```

The C++ implementation delegates to the C API internally, maintaining a device registry to ensure the same device object is returned for repeated `getDevice` calls.

Sources: [include/controller/cpp/webots/Robot.hpp:1-149](), [src/controller/cpp/Robot.cpp:1-273]()

### Python, Java, and MATLAB Bindings

Python, Java, and MATLAB bindings are generated using SWIG (Simplified Wrapper and Interface Generator). The SWIG interface file `controller.i` defines how C++ classes are exposed to these languages:

```swig
%module wrapper

%{
#include <webots/Robot.hpp>
#include <webots/Camera.hpp>
// ... other includes
%}

%include <webots/Robot.hpp>
%include <webots/Camera.hpp>
```

Language-specific customizations handle type conversions (e.g., converting C++ image buffers to Python arrays or Java int arrays).

Sources: [src/controller/java/controller.i:1-855]()

## Core API Concepts

### The Control Loop and wb_robot_step

Every controller must implement a control loop that repeatedly calls `wb_robot_step(duration)`. This function synchronizes the controller with the simulation:

```c
#include <webots/robot.h>
#include <webots/distance_sensor.h>

#define TIME_STEP 32

int main() {
    wb_robot_init();
    
    WbDeviceTag sensor = wb_robot_get_device("my_distance_sensor");
    wb_distance_sensor_enable(sensor, TIME_STEP);
    
    while (wb_robot_step(TIME_STEP) != -1) {
        double value = wb_distance_sensor_get_value(sensor);
        // Process sensor data and send actuator commands
    }
    
    wb_robot_cleanup();
    return 0;
}
```

The `duration` parameter specifies virtual simulation time in milliseconds. It must be a multiple of `WorldInfo.basicTimeStep`. When `wb_robot_step` returns -1, the simulation is terminating and the controller should exit.

For advanced use cases, `wb_robot_step_begin` and `wb_robot_step_end` allow parallel execution of controller code while the simulation step runs.

Sources: [docs/reference/robot.md:213-278]()

### Device Management

Devices are accessed through `WbDeviceTag` handles obtained from `wb_robot_get_device`:

```c
WbDeviceTag camera = wb_robot_get_device("front_camera");
WbDeviceTag motor = wb_robot_get_device("wheel_motor");
```

The device name corresponds to the `Device.name` field in the world file. Device tags remain valid throughout the controller's lifetime.

For introspection, you can enumerate all devices:

```c
int n = wb_robot_get_number_of_devices();
for (int i = 0; i < n; i++) {
    WbDeviceTag tag = wb_robot_get_device_by_index(i);
    // Access device
}
```

Sources: [docs/reference/robot.md:286-322](), [include/controller/c/webots/robot.h:97-102]()

### Synchronous vs Asynchronous Controllers

Controllers can operate in two modes controlled by the `Robot.synchronization` field:

- **Synchronous (default)**: Webots waits for the controller to call `wb_robot_step` before advancing the simulation. Ensures deterministic behavior and precise timing.

- **Asynchronous**: Webots continues simulation without waiting for the controller. Used in robot competitions to limit CPU time or for networked simulations with unpredictable delays.

In asynchronous mode, `wb_robot_step` may return a non-zero value indicating timing drift.

Sources: [docs/reference/robot.md:106-124]()

## Device API Patterns

All sensor and actuator devices follow a consistent API pattern with three phases:

### 1. Enable/Disable

Devices must be enabled before use, specifying a sampling period in milliseconds:

```c
void wb_<device>_enable(WbDeviceTag tag, int sampling_period);
void wb_<device>_disable(WbDeviceTag tag);
int wb_<device>_get_sampling_period(WbDeviceTag tag);
```

For example:
- `wb_camera_enable(camera, 64)` - Update camera every 64ms
- `wb_lidar_enable(lidar, 100)` - Update lidar every 100ms
- `wb_distance_sensor_enable(sensor, TIME_STEP)` - Update every control step

Sources: [docs/reference/camera.md:236-325]()

### 2. Set Parameters

Many devices allow runtime configuration through setter functions:

```c
// Camera
void wb_camera_set_fov(WbDeviceTag tag, double fov);
void wb_camera_set_exposure(WbDeviceTag tag, double exposure);

// Lidar
void wb_lidar_set_frequency(WbDeviceTag tag, double frequency);
```

### 3. Read Data

After enabling, sensor data is retrieved through getter functions:

```c
const unsigned char *wb_camera_get_image(WbDeviceTag tag);
const float *wb_lidar_get_range_image(WbDeviceTag tag);
const float *wb_range_finder_get_range_image(WbDeviceTag tag);
```

Data is only valid between `wb_robot_step` calls. If using `wb_robot_step_begin`/`wb_robot_step_end`, copy the data before calling `step_begin`.

Sources: [docs/reference/camera.md:500-595](), [docs/reference/lidar.md:264-421](), [docs/reference/rangefinder.md:178-279]()

## Sensor Device Examples

### Camera Device

The Camera API provides access to RGB images and optional recognition features:

```mermaid
graph LR
    Camera["Camera Device<br/>WbDeviceTag"]
    Enable["wb_camera_enable<br/>(sampling_period)"]
    GetImage["wb_camera_get_image<br/>returns BGRA buffer"]
    GetWidth["wb_camera_get_width"]
    GetHeight["wb_camera_get_height"]
    Recognition["wb_camera_has_recognition<br/>wb_camera_recognition_enable<br/>wb_camera_get_recognition_objects"]
    
    Camera --> Enable
    Camera --> GetImage
    Camera --> GetWidth
    Camera --> GetHeight
    Camera --> Recognition
```

The image buffer is in BGRA format (32 bits per pixel). Helper functions extract color channels:

```c
int red = wb_camera_image_get_red(image, width, x, y);
int green = wb_camera_image_get_green(image, width, x, y);
int blue = wb_camera_image_get_blue(image, width, x, y);
```

Camera overlays display on the 3D window with magenta borders by default.

Sources: [docs/reference/camera.md:1-327]()

### Lidar Device

Lidar devices measure depth in layers (horizontal scan lines):

```mermaid
graph TD
    Lidar["Lidar Device<br/>WbDeviceTag"]
    Enable["wb_lidar_enable<br/>(sampling_period)"]
    RangeMode["Range Image Mode"]
    PointCloudMode["Point Cloud Mode"]
    
    Lidar --> Enable
    Enable --> RangeMode
    Enable --> PointCloudMode
    
    RangeMode --> GetRange["wb_lidar_get_range_image<br/>returns float array"]
    RangeMode --> GetLayer["wb_lidar_get_layer_range_image<br/>(layer)"]
    
    PointCloudMode --> EnablePC["wb_lidar_enable_point_cloud"]
    EnablePC --> GetPC["wb_lidar_get_point_cloud<br/>returns WbLidarPoint array"]
```

Range images return depth values in meters. Values less than `minRange` or greater than `maxRange` return infinity. Point clouds provide 3D coordinates with layer ID and timestamp:

```c
typedef struct {
    float x, y, z;
    int layer_id;
    float time;
} WbLidarPoint;
```

Sources: [docs/reference/lidar.md:1-199]()

### RangeFinder Device

RangeFinder devices are depth cameras that measure distance to each pixel:

```c
void wb_range_finder_enable(WbDeviceTag tag, int sampling_period);
const float *wb_range_finder_get_range_image(WbDeviceTag tag);

int width = wb_range_finder_get_width(tag);
int height = wb_range_finder_get_height(tag);

// Access depth at pixel (x, y)
float depth = range_image[y * width + x];
```

Range finders use depth buffers from OpenGL rendering. Values outside `[minRange, maxRange]` return infinity.

Sources: [docs/reference/rangefinder.md:1-279]()

## Controller Types

### Regular Controllers

Regular controllers can read sensors and control actuators but cannot modify the scene structure. They are specified in the `Robot.controller` field.

### Supervisor Controllers

Supervisor controllers have all regular controller capabilities plus the ability to manipulate the simulation:

- Add/remove/move nodes in the scene graph
- Read/write any field of any node
- Reset physics or the entire simulation
- Control simulation playback
- Import URDF models

Enable supervisor mode by setting `Robot.supervisor` to `TRUE`. See [Supervisor API](#3.2) for details.

Sources: [docs/reference/robot.md:51-52]()

### External Controllers

External controllers run outside the Webots process, useful for connecting to real hardware or debugging. Set `Robot.controller` to `<extern>` to enable external controller mode. The controller connects via environment variables:

```bash
export WEBOTS_CONTROLLER_URL=ipc://...
./my_controller
```

The IPC mechanism uses pipes on Linux/macOS and named pipes on Windows.

Sources: [docs/reference/robot.md:26-33](), [docs/guide/controller-plugin.md:1-119]()

## Display and Visualization

Many sensor devices provide overlay visualization:

| Device | Border Color | Overlay Type |
|--------|--------------|--------------|
| Camera | Magenta | RGB image with optional recognition rectangles |
| Lidar | Cyan | Point cloud or ray visualization |
| RangeFinder | Yellow | Depth image (false color) |
| Display | Cyan | 2D pixel array |

Overlays can be shown/hidden via the Robot menu when the robot is selected. Double-clicking an overlay opens it in an external window.

Recognition-enabled cameras draw rectangles around detected objects and display object information when paused.

Sources: [docs/reference/camera.md:207-233](), [docs/reference/lidar.md:47-68](), [docs/reference/rangefinder.md:84-99](), [docs/reference/display.md:47-64]()

## Recognition System

The Recognition node adds object detection capabilities to Camera devices. Recognized objects must have non-empty `Solid.recognitionColors` fields:

```mermaid
graph LR
    Camera["Camera Device"]
    Recognition["Recognition Node<br/>in Camera.recognition"]
    Solids["Solids with<br/>recognitionColors"]
    
    Camera --> Recognition
    Recognition -->|"Detects"| Solids
    
    RecognitionAPI["wb_camera_has_recognition<br/>wb_camera_recognition_enable<br/>wb_camera_get_recognition_objects"]
    
    Camera --> RecognitionAPI
    
    RecognitionObject["WbCameraRecognitionObject<br/>• id, position, orientation<br/>• size, colors<br/>• position_on_image<br/>• size_on_image"]
    
    RecognitionAPI -->|"Returns"| RecognitionObject
```

Recognition provides:
- Object identification (ID, position, orientation, size)
- 2D position and size in camera image
- Optional segmentation ground truth images

Occlusion checking and maximum range can be configured via `Recognition.occlusion` and `Recognition.maxRange`.

Sources: [docs/reference/recognition.md:1-60](), [docs/reference/camera.md:113-128]()

## Summary

The Webots controller API provides:

1. **Multi-language support**: Write controllers in C, C++, Python, Java, or MATLAB
2. **Consistent device pattern**: Enable, configure, and read data uniformly across all sensors
3. **Synchronous execution**: Precise timing through `wb_robot_step`
4. **Rich sensor suite**: Camera, Lidar, RangeFinder with recognition and depth capabilities
5. **Supervisor capabilities**: Scene manipulation for advanced simulation control
6. **External controller support**: Connect to real hardware or debug remotely

For detailed API documentation, see the subsections: [Robot and Device APIs](#3.1), [Supervisor API](#3.2), [Sensor APIs](#3.3), [Multi-Language Bindings](#3.4), and [ROS Integration](#3.5).

Sources: [docs/reference/robot.md:1-690](), [docs/reference/camera.md:1-950](), [docs/reference/lidar.md:1-850](), [src/controller/java/controller.i:1-855](), [include/controller/c/webots/robot.h:1-134]()

---

# Page: Robot and Device APIs

# Robot API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md](docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md)
- [docs/guide/controller-plugin.md](docs/guide/controller-plugin.md)
- [docs/guide/images/fast-button.png](docs/guide/images/fast-button.png)
- [docs/guide/the-user-interface.md](docs/guide/the-user-interface.md)
- [docs/reference/camera.md](docs/reference/camera.md)
- [docs/reference/changelog-r2020.md](docs/reference/changelog-r2020.md)
- [docs/reference/changelog-r2021.md](docs/reference/changelog-r2021.md)
- [docs/reference/display.md](docs/reference/display.md)
- [docs/reference/images/recognition_segmentation_image.png](docs/reference/images/recognition_segmentation_image.png)
- [docs/reference/lidar.md](docs/reference/lidar.md)
- [docs/reference/rangefinder.md](docs/reference/rangefinder.md)
- [docs/reference/recognition.md](docs/reference/recognition.md)
- [docs/reference/robot.md](docs/reference/robot.md)
- [include/controller/c/webots/robot.h](include/controller/c/webots/robot.h)
- [include/controller/cpp/webots/Robot.hpp](include/controller/cpp/webots/Robot.hpp)
- [resources/icons/dark/fast_button.png](resources/icons/dark/fast_button.png)
- [resources/icons/light/fast_button.png](resources/icons/light/fast_button.png)
- [resources/projects/libraries/qt_utils/graph2d/Line2D.hpp](resources/projects/libraries/qt_utils/graph2d/Line2D.hpp)
- [resources/projects/libraries/qt_utils/graph2d/Point2D.hpp](resources/projects/libraries/qt_utils/graph2d/Point2D.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp](resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/Pose.hpp](resources/projects/libraries/qt_utils/motion_editor/Pose.hpp)
- [resources/projects/plugins/robot_windows/generic/Makefile](resources/projects/plugins/robot_windows/generic/Makefile)
- [resources/wren/shaders/encode_depth.frag](resources/wren/shaders/encode_depth.frag)
- [resources/wren/shaders/encode_depth.vert](resources/wren/shaders/encode_depth.vert)
- [src/controller/cpp/Robot.cpp](src/controller/cpp/Robot.cpp)
- [src/controller/java/controller.i](src/controller/java/controller.i)
- [src/webots/app/WbContactPointsRepresentation.cpp](src/webots/app/WbContactPointsRepresentation.cpp)
- [src/webots/launcher/webots-linux.sh](src/webots/launcher/webots-linux.sh)
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



The Robot API is the foundation for Webots robot controller programming, providing the interface between controller code and the simulated robot. This document covers the core Robot node, its API functions, and how controllers interact with the simulation environment through this API. For information about specific sensor and actuator programming, see [Device API](#3.2) or the documentation for individual device types.

## Robot Node Structure

The Robot node is a fundamental element in Webots that serves as the base for building any robotic entity within the simulation. It derives from the Solid node and represents the root of your robot model in the scene tree.

```mermaid
classDiagram
    Solid <|-- Robot
    Robot *-- Device
    Robot <|-- Supervisor
    Device <|-- Motor
    Device <|-- DistanceSensor
    Device <|-- Camera
    Device <|-- RangeFinder
    Device <|-- Lidar
    Motor <|-- RotationalMotor
    Motor <|-- LinearMotor
    
    class Robot {
        +controller: string
        +controllerArgs: string[]
        +customData: string
        +supervisor: boolean
        +synchronization: boolean
        +battery: float[]
        +selfCollision: boolean
        +window: string
        +remoteControl: string
    }
    
    class Device {
        +name: string
    }
```

### Key Fields

- `controller`: Specifies the controller program that manages the robot's behavior
- `controllerArgs`: Command line arguments passed to the controller program
- `customData`: User-defined data for configuration or state sharing
- `supervisor`: When TRUE, grants special capabilities to monitor and manipulate the simulation
- `synchronization`: Controls whether the simulator waits for the controller
- `battery`: Defines energy level, maximum capacity, and recharge speed
- `selfCollision`: Enables collision detection between parts of the robot
- `window`: Specifies the path to the robot window controller plugin
- `remoteControl`: Defines the path to the remote-control controller plugin

Sources:
- [docs/reference/robot.md:1-105]()
- [docs/guide/tutorial-6-4-wheels-robot.md:30-45]()

## Controller System

Controllers are programs that define a robot's behavior and intelligence. The Robot API serves as the bridge between controller code and the simulated robot in Webots.

```mermaid
sequenceDiagram
    participant Controller as "Robot Controller"
    participant API as "Robot API"
    participant Simulator as "Webots Simulator"
    participant Physics as "Physics Engine"
    
    Controller->>API: wb_robot_init()
    API->>Simulator: Initialize connection
    
    loop Main control loop
        Controller->>API: wb_robot_step(timeStep)
        API->>Simulator: Process time step
        Simulator->>Physics: Update physics
        Physics->>Simulator: Return updated state
        Simulator->>API: Return updated data
        API->>Controller: Return control
        
        Controller->>API: Device commands<br>(e.g., wb_motor_set_position())
        API->>Simulator: Send device commands
        
        Controller->>API: Device queries<br>(e.g., wb_distance_sensor_get_value())
        API->>Simulator: Request device data
        Simulator->>API: Return device data
        API->>Controller: Return device values
    end
    
    Controller->>API: wb_robot_cleanup()
    API->>Simulator: Terminate connection
```

### Controller Programming Model

Robot controllers follow a standard structure with three main phases:

1. **Initialization**: Set up the robot and enable devices
2. **Main Loop**: Process sensor data and control actuators in a continuous cycle
3. **Cleanup**: Release resources when the controller terminates

#### Basic Controller Structure

```
Initialize robot (wb_robot_init)
Get and enable devices (wb_robot_get_device, enable functions)
while simulation is running (wb_robot_step)
    Read sensors
    Process data
    Command actuators
Clean up (wb_robot_cleanup)
```

Sources:
- [docs/reference/robot.md:106-273]()
- [docs/guide/tutorial-4-more-about-controllers.md:36-42]()
- [docs/guide/tutorial-6-4-wheels-robot.md:182-195]()

## Core Functions

The Robot API provides essential functions to interact with the simulation:

### Initialization & Cleanup

- `wb_robot_init()`: Initializes the robot controller library (required in C)
- `wb_robot_cleanup()`: Properly terminates the controller (required in C)

### Simulation Step

- `wb_robot_step(duration)`: Advances the simulation by the specified time step
- `wb_robot_step_begin(duration)` and `wb_robot_step_end()`: Variant allowing parallel computation

### Device Access

- `wb_robot_get_device(name)`: Retrieves a reference to a device by name

These functions are available in various programming languages with appropriate syntax adaptations.

For example, in Python:
```python
from controller import Robot

robot = Robot()  # Initialization happens in constructor
left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")

while robot.step(TIME_STEP) != -1:
    # Control loop code
```

Sources:
- [docs/reference/robot.md:125-274]()
- [docs/guide/tutorial-6-4-wheels-robot.md:182-195]()
- [docs/guide/tutorial-1-your-first-simulation-in-webots.md:285-320]()

## Synchronous vs Asynchronous Controllers

Controllers can operate in two modes:

### Synchronous Mode (Default)

When the `synchronization` field is TRUE, the simulator waits for the controller's `wb_robot_step` call before continuing. This ensures precise timing between controller operations and simulation steps.

### Asynchronous Mode

When the `synchronization` field is FALSE, the simulation runs continuously without waiting for controller steps. This is useful for:
- Robot competitions limiting CPU time
- Networked simulations with unpredictable delays
- Cases where precise timing is less important than simulation speed

```mermaid
flowchart LR
    subgraph "Synchronous Mode"
        S1["Simulation Step"] --> S2["Controller Step"]
        S2 --> S3["Simulation Step"]
        S3 --> S4["Controller Step"]
    end
    
    subgraph "Asynchronous Mode"
        A1["Simulation Step"] --> A2["Simulation Step"]
        A2 --> A3["Simulation Step"]
        A1 -.-> C1["Controller Step"]
        C1 -.-> C2["Controller Step"]
    end
```

Sources:
- [docs/reference/robot.md:106-124]()

## Device Management

The Robot API allows controllers to access and control various devices attached to the robot:

1. **Obtain device references** using `wb_robot_get_device(name)`
2. **Enable devices** with appropriate `enable` functions (with sampling period)
3. **Read sensor values** using device-specific getter functions
4. **Control actuators** using device-specific setter functions

Common device types include:

| Device Type | Purpose | Key Functions |
|-------------|---------|---------------|
| Motor | Actuates joints | wb_motor_set_position, wb_motor_set_velocity |
| DistanceSensor | Measures distances | wb_distance_sensor_get_value |
| Camera | Captures images | wb_camera_get_image |
| RangeFinder | 3D depth sensing | wb_range_finder_get_range_image |
| Lidar | Laser scanning | wb_lidar_get_point_cloud |

### Example: Accessing and Using Motors

```python
# Get motor devices
left_motor = robot.getDevice("left_motor")
right_motor = robot.getDevice("right_motor")

# Set motors for velocity control
left_motor.setPosition(float('inf'))
right_motor.setPosition(float('inf'))

# Set motor velocities
left_motor.setVelocity(2.0)
right_motor.setVelocity(2.0)
```

Sources:
- [docs/guide/tutorial-6-4-wheels-robot.md:182-319]()
- [docs/guide/tutorial-4-more-about-controllers.md:36-42]()
- [docs/reference/motor.md:1-27]()
- [docs/reference/rotationalmotor.md:1-29]()
- [docs/reference/linearmotor.md:1-28]()

## Advanced Features

### Custom Data

The `customData` field can be used to pass configuration parameters to the robot or to communicate between a robot and a supervisor:

- Read with `wb_robot_get_custom_data()`
- Write with `wb_robot_set_custom_data()`

### Battery Simulation

When the battery field is configured, the robot can simulate power consumption:

- The first value represents current energy (Joules)
- The second value is maximum capacity (Joules)
- The third value is recharge speed (Watts)

The controller can check battery level with `wb_robot_get_battery_sampling_period()` and `wb_robot_get_battery_value()`.

Sources:
- [docs/reference/robot.md:45-61]()

## Controller Examples

Here's a complete example of a simple obstacle avoidance robot controller:

```c
#include <webots/robot.h>
#include <webots/distance_sensor.h>
#include <webots/motor.h>

#define TIME_STEP 64

int main() {
  // Initialize Webots
  wb_robot_init();
  
  // Get device handles
  WbDeviceTag left_motor = wb_robot_get_device("left wheel motor");
  WbDeviceTag right_motor = wb_robot_get_device("right wheel motor");
  WbDeviceTag ds_left = wb_robot_get_device("ds_left");
  WbDeviceTag ds_right = wb_robot_get_device("ds_right");
  
  // Enable distance sensors
  wb_distance_sensor_enable(ds_left, TIME_STEP);
  wb_distance_sensor_enable(ds_right, TIME_STEP);
  
  // Set motors for velocity control
  wb_motor_set_position(left_motor, INFINITY);
  wb_motor_set_position(right_motor, INFINITY);
  
  // Main control loop
  while (wb_robot_step(TIME_STEP) != -1) {
    // Read sensor values
    double left_value = wb_distance_sensor_get_value(ds_left);
    double right_value = wb_distance_sensor_get_value(ds_right);
    
    // Determine motor speeds based on sensor readings
    double left_speed = 1.0;
    double right_speed = 1.0;
    
    if (left_value > 500.0)
      right_speed = 0.5 * left_speed;  // Turn right
    
    if (right_value > 500.0)
      left_speed = 0.5 * right_speed;  // Turn left
    
    // Set motor speeds
    wb_motor_set_velocity(left_motor, left_speed);
    wb_motor_set_velocity(right_motor, right_speed);
  }
  
  // Clean up Webots resources
  wb_robot_cleanup();
  return 0;
}
```

Sources:
- [docs/guide/tutorial-4-more-about-controllers.md:275-306]()
- [docs/guide/tutorial-6-4-wheels-robot.md:339-383]()

## Best Practices

1. **Always check return values** from `wb_robot_step()` to detect simulation termination
2. **Follow proper initialization sequence**:
   - Initialize robot
   - Get device references
   - Enable sensors
   - Set up actuators
3. **Use appropriate time steps** that match the `basicTimeStep` of the world
4. **Always clean up** resources properly in C controllers
5. **Separate sensor reading, processing, and actuation** in your control loop

Sources:
- [docs/reference/robot.md:125-277]()
- [docs/guide/tutorial-6-4-wheels-robot.md:182-195]()

---

# Page: Supervisor API

# Supervisor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/supervisor.md](docs/reference/supervisor.md)
- [include/controller/c/webots/supervisor.h](include/controller/c/webots/supervisor.h)
- [include/controller/cpp/webots/Node.hpp](include/controller/cpp/webots/Node.hpp)
- [include/controller/cpp/webots/Supervisor.hpp](include/controller/cpp/webots/Supervisor.hpp)
- [lib/controller/matlab/.gitignore](lib/controller/matlab/.gitignore)
- [src/controller/c/messages.h](src/controller/c/messages.h)
- [src/controller/c/supervisor.c](src/controller/c/supervisor.c)
- [src/controller/cpp/Node.cpp](src/controller/cpp/Node.cpp)
- [src/controller/matlab/mgenerate.py](src/controller/matlab/mgenerate.py)
- [src/webots/core/WbLanguage.cpp](src/webots/core/WbLanguage.cpp)
- [src/webots/nodes/utils/WbSupervisorUtilities.cpp](src/webots/nodes/utils/WbSupervisorUtilities.cpp)
- [src/webots/nodes/utils/WbSupervisorUtilities.hpp](src/webots/nodes/utils/WbSupervisorUtilities.hpp)
- [tests/api/controllers/supervisor_reset_simulation_fields/.gitignore](tests/api/controllers/supervisor_reset_simulation_fields/.gitignore)
- [tests/api/controllers/supervisor_reset_simulation_fields/Makefile](tests/api/controllers/supervisor_reset_simulation_fields/Makefile)
- [tests/api/controllers/supervisor_reset_simulation_fields/supervisor_reset_simulation_fields.c](tests/api/controllers/supervisor_reset_simulation_fields/supervisor_reset_simulation_fields.c)
- [tests/api/worlds/supervisor_reset_simulation_fields.wbt](tests/api/worlds/supervisor_reset_simulation_fields.wbt)
- [tests/sources/test_icons.py](tests/sources/test_icons.py)
- [tests/sources/test_matlab_functions.py](tests/sources/test_matlab_functions.py)
- [tests/sources/test_project_structure.py](tests/sources/test_project_structure.py)

</details>



The Supervisor API provides enhanced capabilities to robot controllers in Webots, allowing them to observe and manipulate the simulation environment beyond the capabilities of standard robot controllers. This API extends the regular [Robot API](3.1) with special functions that can modify the simulation world, monitor object positions, export data, and control the simulation execution.

## Introduction

A Supervisor is a special type of Robot with additional powers to manipulate the simulation environment. Any Robot can be turned into a Supervisor by setting its `supervisor` field to TRUE. The Supervisor API gives controllers access to privileged operations like:

- Accessing and modifying any node in the simulation scene tree
- Tracking positions, orientations, and contact points of objects
- Controlling simulation execution (pause, reset, quit)
- Adding visual elements like labels to the 3D view
- Recording movies and animations
- Importing and exporting nodes

While a Supervisor has extensive access to the simulation environment, it cannot access the internal sensor data or measurements of other robots (such as their camera images or distance sensor readings).

## Architecture Overview

The Supervisor API consists of two main layers: the controller-side library and the simulation-side implementation.

### Component Architecture

```mermaid
graph TB
    subgraph "Controller Process"
        CTRL["Controller Code"]
        CSUP["supervisor.c<br/>WbNodeStruct<br/>WbFieldStruct"]
        CPPSUP["Supervisor.hpp<br/>Node.hpp<br/>Field.hpp"]
    end
    
    subgraph "Webots Process"
        ROBOT["WbRobot"]
        SUPUTIL["WbSupervisorUtilities"]
        NODEOPS["WbNodeOperations"]
        WORLD["WbWorld<br/>Scene Graph"]
        FIELD["WbField"]
        NODE["WbNode<br/>WbBaseNode"]
    end
    
    subgraph "Communication"
        IPC["IPC Messages<br/>C_SUPERVISOR_*"]
    end
    
    CTRL --> CSUP
    CTRL --> CPPSUP
    CSUP --> IPC
    CPPSUP --> CSUP
    
    IPC --> SUPUTIL
    SUPUTIL --> ROBOT
    SUPUTIL --> NODEOPS
    SUPUTIL --> WORLD
    SUPUTIL --> FIELD
    SUPUTIL --> NODE
    
    NODEOPS --> WORLD
```

The controller-side API maintains local caches of node and field information in structures like `WbNodeStruct` and `WbFieldStruct` [src/controller/c/supervisor.c:107-128](). Communication with Webots uses message-based IPC defined in [src/controller/c/messages.h:73-103]().

The simulation-side handler `WbSupervisorUtilities` [src/webots/nodes/utils/WbSupervisorUtilities.hpp:41-48]() processes supervisor requests and interacts with the scene graph through `WbNodeOperations` and direct node/field access.

Sources: [src/webots/nodes/utils/WbSupervisorUtilities.hpp:41-156](). [src/controller/c/supervisor.c:56-142](). [src/controller/c/messages.h:73-128]()

## Node Handling

The Supervisor API provides functions to access and manipulate nodes in the simulation scene. These functions allow you to get references to nodes, retrieve node information, and modify node properties.

### Getting Node References

Node Lookup Implementation Flow:

```mermaid
sequenceDiagram
    participant Ctrl as "Controller<br/>supervisor.c"
    participant Cache as "node_list<br/>(WbNodeStruct)"
    participant IPC as "IPC Messages"
    participant Util as "WbSupervisorUtilities"
    participant Dict as "WbDictionary"
    participant World as "WbWorld"
    
    Ctrl->>Cache: find_node_by_def()
    alt "Node in cache"
        Cache-->>Ctrl: Return WbNodeRef
    else "Not in cache"
        Ctrl->>IPC: C_SUPERVISOR_NODE_GET_FROM_DEF
        IPC->>Util: handleMessage()
        Util->>Dict: getNodeFromDEF()
        Dict->>World: Search scene tree
        World-->>Util: WbNode*
        Util->>IPC: Return node info
        IPC->>Cache: Add to node_list
        Cache-->>Ctrl: Return WbNodeRef
    end
```

The primary functions to obtain node references are:

- `wb_supervisor_node_get_root()`: Returns the root `WbGroup` node containing all top-level scene nodes
- `wb_supervisor_node_get_self()`: Returns the supervisor robot's own `WbRobot` node
- `wb_supervisor_node_get_from_def(def)`: Looks up node by DEF name using `WbDictionary` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:438-459]()
- `wb_supervisor_node_get_from_id(id)`: Finds node by unique ID using `WbNode::findNode()` [src/controller/c/supervisor.c:222-230]()
- `wb_supervisor_node_get_from_device(tag)`: Retrieves node from device tag via `WbRobot::findDevice()` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:831-838]()
- `wb_supervisor_node_get_selected()`: Returns currently selected node from `WbSelection` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:855-863]()

For PROTO-internal nodes:

- `wb_supervisor_node_get_from_proto_def(node, def)`: Searches within PROTO body using `getNodeFromProtoDEF()` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:425-436]()

The controller maintains a linked list of cached `WbNodeStruct` entries [src/controller/c/supervisor.c:129](). DEF name lookups support dot notation for hierarchical searches (e.g., "ROBOT.JOINT.SOLID") [docs/reference/supervisor.md:125-131]().

Sources: [docs/reference/supervisor.md:17-149](). [src/controller/c/supervisor.c:222-251](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:425-472]()

### Node Information

Once you have a node reference, you can retrieve various information about it:

- `wb_supervisor_node_get_type(node)`: Get the node's type (e.g., WB_NODE_ROBOT)
- `wb_supervisor_node_get_type_name(node)`: Get the node's type name as a string
- `wb_supervisor_node_get_def(node)`: Get the node's DEF name
- `wb_supervisor_node_get_id(node)`: Get the node's unique ID
- `wb_supervisor_node_get_parent_node(node)`: Get the node's parent node
- `wb_supervisor_node_is_proto(node)`: Check if the node is a PROTO node

Sources: [docs/reference/supervisor.md:152-264](). [src/controller/c/supervisor.c:166-218]()

### Node Modification

You can also modify nodes in the simulation:

- `wb_supervisor_node_remove(node)`: Remove a node from the simulation
- `wb_supervisor_node_export_string(node)`: Export a node as a string
- `wb_supervisor_field_import_mf_node_from_string(field, position, string)`: Import a node from a string into a MF_NODE field
- `wb_supervisor_field_import_sf_node_from_string(field, string)`: Import a node from a string into a SF_NODE field

Sources: [docs/reference/supervisor.md:554-697](). [src/controller/c/supervisor.c:1112-1146]()

## Field Handling

Fields are the properties of nodes that store their data. The Supervisor API provides functions to access and manipulate these fields.

### Field Types and Storage

Fields in Webots come in two main categories and various types defined in `WbFieldType` enum [include/controller/c/webots/supervisor.h:33-54]():

| Category | Type | Storage | Implementation |
|----------|------|---------|----------------|
| Single Fields (SF) | WB_SF_BOOL | bool | WbSFBool |
| | WB_SF_INT32 | int | WbSFInt |
| | WB_SF_FLOAT | double | WbSFDouble |
| | WB_SF_VEC2F | double[2] | WbSFVector2 |
| | WB_SF_VEC3F | double[3] | WbSFVector3 |
| | WB_SF_ROTATION | double[4] | WbSFRotation |
| | WB_SF_COLOR | double[3] | WbSFColor |
| | WB_SF_STRING | char* | WbSFString |
| | WB_SF_NODE | int (node_uid) | WbSFNode |
| Multiple Fields (MF) | WB_MF_BOOL | bool[] | WbMFBool |
| | WB_MF_INT32 | int[] | WbMFInt |
| | WB_MF_FLOAT | double[] | WbMFDouble |
| | WB_MF_VEC2F | double[][2] | WbMFVector2 |
| | WB_MF_VEC3F | double[][3] | WbMFVector3 |
| | WB_MF_ROTATION | double[][4] | WbMFRotation |
| | WB_MF_COLOR | double[][3] | WbMFColor |
| | WB_MF_STRING | char*[] | WbMFString |
| | WB_MF_NODE | int[] (node_uids) | WbMFNode |

Controller-side field data is stored in `WbFieldStruct` using a `WbFieldData` union [src/controller/c/supervisor.c:45-54](). Simulation-side field classes inherit from `WbValue` with separate SF/MF implementations [src/webots/nodes/utils/WbSupervisorUtilities.cpp:26-35]().

Sources: [include/controller/c/webots/supervisor.h:33-54](). [src/controller/c/supervisor.c:45-73]()

### Getting Field References

Field Lookup Process:

```mermaid
graph TD
    Node["WbNodeRef"] --> GetField["wb_supervisor_node_get_field<br/>(node, 'translation')"]
    GetField --> FindCache["find_field_by_name()"]
    
    FindCache -->|"Found"| Return["Return WbFieldRef"]
    FindCache -->|"Not found"| SendMsg["C_SUPERVISOR_FIELD_GET_FROM_NAME"]
    
    SendMsg --> HandleMsg["WbSupervisorUtilities::handleMessage()"]
    HandleMsg --> GetWbField["node->findField(name)"]
    GetWbField --> CreateStruct["Create WbFieldStruct"]
    CreateStruct --> AddList["Add to field_list"]
    AddList --> Return
    
    Return --> FieldRef["WbFieldRef<br/>(cached)"]
```

To access a field, you first need to get a reference to it:

- `wb_supervisor_node_get_field(node, field_name)`: Searches visible fields using `WbNode::findField()` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:996-1003]()
- `wb_supervisor_node_get_field_by_index(node, index)`: Accesses field by index (0 to `getNumberOfFields()-1`)
- `wb_supervisor_node_get_base_node_field(node, field_name)`: Retrieves internal PROTO fields (read-only) [docs/reference/supervisor.md:807-814]()

Field information functions:

- `wb_supervisor_field_get_name(field)`: Returns field name from `WbFieldStruct::name` [src/controller/c/supervisor.c:56-64]()
- `wb_supervisor_field_get_type(field)`: Returns `WbFieldType` enum value
- `wb_supervisor_field_get_count(field)`: Returns element count for MF fields from `WbFieldStruct::count`
- `wb_supervisor_field_get_actual_field(field)`: For PROTO internal fields, returns the corresponding scene tree field [src/controller/c/supervisor.c:65-68]()

The controller caches field references in a linked list `field_list` [src/controller/c/supervisor.c:92](). Fields are identified by `(node_id, field_id, proto_id, is_proto_internal_field)` tuple [src/controller/c/supervisor.c:209-218]().

Sources: [docs/reference/supervisor.md:707-814](). [src/controller/c/supervisor.c:197-219](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:996-1066]()

### Reading and Writing Field Values

Field Access Mechanism:

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant L as "field_list<br/>(cache)"
    participant I as "IPC"
    participant U as "WbSupervisorUtilities"
    participant F as "WbField"
    participant V as "WbValue<br/>(WbSF*/WbMF*)"
    
    C->>L: wb_supervisor_field_get_sf_vec3f(field)
    
    alt "Value cached"
        L-->>C: Return cached data
    else "Request needed"
        C->>I: C_SUPERVISOR_FIELD_GET_VALUE
        I->>U: handleMessage()
        U->>F: field->value()
        F->>V: WbSFVector3::value()
        V-->>U: WbVector3
        U->>I: Send response
        I->>L: Update cache
        L-->>C: Return value
    end
    
    Note over C,V: Set operations use request queue
    
    C->>I: wb_supervisor_field_set_sf_vec3f()
    I->>I: Queue WbFieldSetRequest
    I->>U: On processImmediateMessages()
    U->>U: WbVector3FieldSetRequest::apply()
    U->>V: setValue(mValue)
```

Read operations: For each field type, getter functions retrieve values from cached `WbFieldData` [src/controller/c/supervisor.c:1014-1109](). If data is stale, the controller sends `C_SUPERVISOR_FIELD_GET_VALUE` and `WbSupervisorUtilities::pushSingleFieldContentToStream()` populates the response [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1318-1430]().

Write operations: Setter functions create type-specific request objects (e.g., `WbVector3FieldSetRequest` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:192-208]()) that are queued and applied via `processImmediateMessages()` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:379-399](). This ensures field changes are batched and applied consistently.

MF field operations include:
- `wb_supervisor_field_insert_mf_*()`: Insert element at index
- `wb_supervisor_field_remove_mf()`: Remove element at index  
- `wb_supervisor_field_import_mf_node_from_string()`: Import PROTO/node string into MF_NODE field

SF_NODE and MF_NODE field operations:
- `wb_supervisor_field_get_sf_node()`: Returns `WbNodeRef` from cached node list
- `wb_supervisor_field_import_sf_node_from_string()`: Parses and imports node from VRML/PROTO string
- `wb_supervisor_field_remove_sf()`: Removes SF_NODE value (sets to NULL)

Sources: [docs/reference/supervisor.md:1187-2043](). [src/controller/c/supervisor.c:1014-1154](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:112-264]()

## Object Tracking

The Supervisor API provides powerful tracking capabilities to monitor the position, orientation, and contact points of objects in the simulation.

### Position and Orientation Tracking

Tracking Implementation Architecture:

```mermaid
graph TB
    subgraph "Controller Side"
        GetPos["wb_supervisor_node_get_position()"]
        GetOri["wb_supervisor_node_get_orientation()"]
        GetPose["wb_supervisor_node_get_pose()"]
        EnableTrack["wb_supervisor_node_enable_pose_tracking()"]
        NodeStruct["WbNodeStruct<br/>position[3]<br/>orientation[9]"]
    end
    
    subgraph "Tracking List"
        PoseList["pose_collection<br/>(WbPoseStruct linked list)"]
        TrackInfo["mTrackedPoses<br/>(QVector<WbTrackedPoseInfo>)"]
    end
    
    subgraph "Simulation Side"
        SupUtil["WbSupervisorUtilities"]
        WbPose["WbPose node"]
        Matrix["WbMatrix4"]
    end
    
    EnableTrack --> TrackInfo
    TrackInfo --> SupUtil
    
    GetPos --> NodeStruct
    GetOri --> NodeStruct
    GetPose --> PoseList
    
    SupUtil --> WbPose
    WbPose --> Matrix
    Matrix --> PoseList
    PoseList --> NodeStruct
```

Position and orientation access:

- `wb_supervisor_node_get_position(node)`: Returns global position vector (3 doubles) from `WbPose::position()` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1432-1438](). Requires node to be a `WbPose` or derived type (WbSolid, WbRobot, etc.) or returns NaN values.

- `wb_supervisor_node_get_orientation(node)`: Returns 3×3 rotation matrix (9 doubles) from `WbPose::rotationMatrix()` representing orientation in global coordinates [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1440-1449](). Each column shows where x/y/z axes point.

- `wb_supervisor_node_get_pose(node, from_node)`: Returns 4×4 transformation matrix (16 doubles) combining rotation and translation. If `from_node` is NULL, returns absolute pose; otherwise returns relative pose [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1451-1526]().

Efficient tracking via streaming:

- `wb_supervisor_node_enable_pose_tracking(node, sampling_period, from_node)`: Adds entry to `mTrackedPoses` vector [src/webots/nodes/utils/WbSupervisorUtilities.cpp:153-154](). Webots automatically streams pose updates at specified period, avoiding request-response overhead.

- `wb_supervisor_node_disable_pose_tracking(node, from_node)`: Removes tracking entry. Both node and from_node must match the enable call [src/webots/nodes/utils/WbSupervisorUtilities.cpp:580-585]().

Controller maintains pose cache in `pose_collection` linked list [src/controller/c/supervisor.c:479](). Tracked poses are automatically updated and avoid blocking calls.

Sources: [docs/reference/supervisor.md:820-970](). [src/controller/c/supervisor.c:479-481](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1432-1526]()

### Contact Point Tracking

Contact Point Data Structure:

```mermaid
graph LR
    subgraph "WbContactPoint struct"
        Point["point[3]<br/>(global coords)"]
        NodeID["node_id<br/>(contacting solid)"]
    end
    
    subgraph "Controller Storage"
        NodeStruct["WbNodeStruct"]
        CPList["contact_points[2]<br/>[0]=without descendants<br/>[1]=with descendants"]
        CPStruct["WbNodeWbContactPointListStruct<br/>points*<br/>n (count)<br/>sampling_period"]
    end
    
    subgraph "Simulation"
        Solid["WbSolid"]
        ODE["dContactGeom<br/>(ODE physics)"]
    end
    
    NodeStruct --> CPList
    CPList --> CPStruct
    CPStruct --> Point
    CPStruct --> NodeID
    
    Solid --> ODE
    ODE --> Point
```

Contact point access:

- `wb_supervisor_node_get_contact_points(node, include_descendants, size)`: Returns array of `WbContactPoint` structures [include/controller/c/webots/contact_point.h:25-28](). Each contains `point[3]` (global position) and `node_id` (ID of contacting solid). Node must be a `WbSolid` with no Solid parent. Deprecated functions `wb_supervisor_node_get_contact_point()` and `wb_supervisor_node_get_number_of_contact_points()` use the same mechanism [src/controller/c/supervisor.c:99-105]().

- `wb_supervisor_node_enable_contact_points_tracking(node, sampling_period, include_descendants)`: Adds to `mTrackedContactPoints` vector [src/webots/nodes/utils/WbSupervisorUtilities.hpp:29](). Webots streams contact data via `C_SUPERVISOR_NODE_GET_CONTACT_POINTS` message at specified rate [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1551-1603]().

- `wb_supervisor_node_disable_contact_points_tracking(node)`: Removes from tracking list [src/webots/nodes/utils/WbSupervisorUtilities.cpp:571-578]().

Contact points are obtained from ODE collision detection (`dContactGeom`) and filtered by solid hierarchy [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1551-1603](). The `include_descendants` flag determines whether contacts from child solids are included.

Controller caches two separate lists per node in `contact_points[0]` (without descendants) and `contact_points[1]` (with descendants) [src/controller/c/supervisor.c:117-118]().

Sources: [docs/reference/supervisor.md:1051-1147](). [src/controller/c/supervisor.c:99-118](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1551-1603]()

### Field Change Tracking

Field tracking allows automatic streaming of field value changes:

- `wb_supervisor_field_enable_sf_tracking(field, sampling_period)`: Enables automatic value updates for single fields. Adds entry to `mTrackedFields` vector [src/webots/nodes/utils/WbSupervisorUtilities.hpp:27](). Webots sends `C_SUPERVISOR_FIELD_GET_VALUE` responses periodically without explicit requests [src/webots/nodes/utils/WbSupervisorUtilities.cpp:1665-1696]().

- `wb_supervisor_field_disable_sf_tracking(field)`: Stops automatic tracking by removing from `mTrackedFields` [src/webots/nodes/utils/WbSupervisorUtilities.cpp:587-594]().

Tracking works for SF fields of all types. MF fields are not directly trackable but the controller receives notifications when MF field counts change via `C_SUPERVISOR_FIELD_COUNT_CHANGED` message [src/webots/nodes/utils/WbSupervisorUtilities.cpp:482-508]().

The tracking system uses `WbTrackedFieldInfo` structures [src/webots/nodes/utils/WbSupervisorUtilities.cpp:70-77]() to store field reference, sampling period, and last update time.

Sources: [docs/reference/supervisor.md:1187-2043](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:70-77]()

## Simulation Control

The Supervisor API provides functions to control the simulation itself.

### Simulation Mode

You can change the simulation mode:

- `wb_supervisor_simulation_get_mode()`: Get the current simulation mode
- `wb_supervisor_simulation_set_mode(mode)`: Set the simulation mode (PAUSE, REAL_TIME, or FAST)

Sources: [docs/reference/supervisor.md:2044-2079](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:525-528]()

### World Management

World and Simulation Control Messages:

```mermaid
flowchart TD
    Ctrl["Controller"] --> Msg["IPC Messages"]
    
    Msg --> Load["C_SUPERVISOR_LOAD_WORLD"]
    Msg --> Save["C_SUPERVISOR_SAVE_WORLD"]
    Msg --> Reload["C_SUPERVISOR_RELOAD_WORLD"]
    Msg --> Reset["C_SUPERVISOR_SIMULATION_RESET"]
    Msg --> ResetPhys["C_SUPERVISOR_SIMULATION_RESET_PHYSICS"]
    Msg --> Quit["C_SUPERVISOR_SIMULATION_QUIT"]
    
    Load --> App["WbApplication::worldLoadRequested()"]
    Save --> App2["WbApplication::saveWorld()"]
    Reload --> App3["WbApplication::worldReload()"]
    Reset --> World["WbWorld::setResetRequested()"]
    ResetPhys --> App4["WbApplication::resetPhysics()"]
    Quit --> App5["WbApplication::simulationQuit()"]
```

World file operations:

- `wb_supervisor_world_load(filename)`: Sends `C_SUPERVISOR_LOAD_WORLD` message to load new world file. Processed in `postPhysicsStep()` to avoid conflicts [src/webots/nodes/utils/WbSupervisorUtilities.cpp:401-405](). Triggers `WbApplication::worldLoadRequested()` signal.

- `wb_supervisor_world_save(filename)`: Sends `C_SUPERVISOR_SAVE_WORLD` with optional filename. Returns success/failure status [src/controller/c/supervisor.c:1379-1403](). Saves current world state including all node modifications.

- `wb_supervisor_world_reload()`: Sends `C_SUPERVISOR_RELOAD_WORLD` to reload current world file, discarding runtime changes [src/webots/nodes/utils/WbSupervisorUtilities.cpp:664-666]().

Simulation state control:

- `wb_supervisor_simulation_reset()`: Sends `C_SUPERVISOR_SIMULATION_RESET` to reset simulation time and physics. Reloads initial world state but preserves controller connections [src/webots/nodes/utils/WbSupervisorUtilities.cpp:607-609](). Note: Field references become invalid after reset and should be re-acquired.

- `wb_supervisor_simulation_reset_physics()`: Sends `C_SUPERVISOR_SIMULATION_RESET_PHYSICS` to reset only physics state (velocities, forces) without reloading world [src/webots/nodes/utils/WbSupervisorUtilities.cpp:667-669]().

- `wb_supervisor_simulation_quit(status)`: Sends `C_SUPERVISOR_SIMULATION_QUIT` with exit status. Closes Webots application [src/webots/nodes/utils/WbSupervisorUtilities.cpp:601-605]().

The controller must handle cleanup during world reload/reset. Cached node and field references are automatically invalidated [docs/reference/supervisor.md:8-11]().

Sources: [docs/reference/supervisor.md:2080-2170](). [src/controller/c/supervisor.c:1354-1403](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:401-405]()

### Physics Control

You can control physics aspects directly:

- `wb_supervisor_node_reset_physics(node)`: Reset the physics of a node
- `wb_supervisor_node_add_force(node, force, relative)`: Add a force to a node
- `wb_supervisor_node_add_torque(node, torque, relative)`: Add a torque to a node
- `wb_supervisor_node_set_joint_position(node, position, index)`: Set a joint position

Sources: [docs/reference/supervisor.md:2400-2543](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:625-665]()

## Visual Elements

The Supervisor API provides functions to add visual elements to the simulation.

### Labels

Overlay Text System:

```mermaid
graph LR
    Ctrl["wb_supervisor_set_label()"] --> Msg["C_SUPERVISOR_SET_LABEL"]
    Msg --> Cache["supervisor_label<br/>(linked list)"]
    Msg --> SupUtil["WbSupervisorUtilities"]
    SupUtil --> LabelOv["WbWrenLabelOverlay<br/>createOrRetrieve()"]
    LabelOv --> Font["FreeType font<br/>(.ttf file)"]
    LabelOv --> Wren["WREN overlay"]
```

Text overlay rendering:

- `wb_supervisor_set_label(id, text, x, y, size, color, transparency, font)`: Creates or updates 2D text overlay [src/controller/c/supervisor.c:34-43](). Parameters:
  - `id`: Label identifier (0-99). Multiple supervisors use `id + robot_id * 100` to avoid conflicts [src/webots/nodes/utils/WbSupervisorUtilities.cpp:705-709]()
  - `x, y`: Normalized screen coordinates (0.0-1.0)
  - `size`: Font size in points
  - `color`: RGB packed as 0xRRGGBB integer
  - `transparency`: Alpha value (0.0=opaque, 1.0=transparent)
  - `font`: Font name from `WEBOTS_HOME/resources/fonts/` or project `fonts/` directory. Defaults to "Arial" if not found [src/webots/nodes/utils/WbSupervisorUtilities.cpp:689-702]()

Implementation uses `WbWrenLabelOverlay` class [src/webots/nodes/utils/WbSupervisorUtilities.cpp:676-738](). Labels are rendered as WREN overlays above the 3D scene. Controller maintains label cache to avoid redundant updates.

Font files must be TrueType (.ttf) format. If specified font is missing, warning is logged and Arial is substituted [src/webots/nodes/utils/WbSupervisorUtilities.cpp:699-701]().

Sources: [docs/reference/supervisor.md:2610-2650](). [src/controller/c/supervisor.c:34-43](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:676-738]()

### Recording

Media Capture Flow:

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant S as "supervisor.c"
    participant M as "IPC Messages"
    participant A as "WbApplication"
    participant R as "WbAnimationRecorder<br/>or Video Encoder"
    
    C->>S: wb_supervisor_movie_start_recording()
    S->>M: C_SUPERVISOR_START_MOVIE
    M->>A: startVideoCapture()
    A->>R: Initialize encoder
    
    loop "Each frame"
        A->>R: Capture frame
    end
    
    C->>S: wb_supervisor_movie_stop_recording()
    S->>M: C_SUPERVISOR_STOP_MOVIE
    M->>A: stopVideoCapture()
    A->>R: Finalize file
    R-->>M: Status update
    M-->>S: Movie status
    S-->>C: wb_supervisor_movie_is_ready()
```

Movie recording:

- `wb_supervisor_movie_start_recording(filename, width, height, codec, quality, acceleration, caption)`: Initiates video capture [src/controller/c/supervisor.c:748-762](). Parameters:
  - `codec`: Video codec (0=MPEG-4, 1=X264, 2=H264, etc.)
  - `quality`: Encoding quality (0-100)
  - `acceleration`: Simulation speedup factor (1=realtime)
  - `caption`: Boolean to include simulation time caption

- `wb_supervisor_movie_stop_recording()`: Finalizes video encoding [src/webots/nodes/utils/WbSupervisorUtilities.cpp:764-766]()

- `wb_supervisor_movie_is_ready()`: Returns true when encoder is idle [src/controller/c/supervisor.c:496-497]()

- `wb_supervisor_movie_failed()`: Returns true if encoding encountered error

Animation recording (HTML5 export):

- `wb_supervisor_animation_start_recording(filename)`: Begins capturing animation data to JSON format compatible with web playback [src/webots/nodes/utils/WbSupervisorUtilities.cpp:767-772](). Uses `WbAnimationRecorder` to serialize scene state.

- `wb_supervisor_animation_stop_recording()`: Completes JSON export [src/webots/nodes/utils/WbSupervisorUtilities.cpp:773-775]()

Image export:

- `wb_supervisor_export_image(filename, quality)`: Saves current 3D view as image file [src/webots/nodes/utils/WbSupervisorUtilities.cpp:741-747](). Supports JPEG (with quality 0-100) and PNG formats based on file extension.

Status tracking uses `mMovieStatus`, `mAnimationStartStatus`, and `mAnimationStopStatus` flags [src/webots/nodes/utils/WbSupervisorUtilities.hpp:118-121]() updated via Qt signals [src/webots/nodes/utils/WbSupervisorUtilities.cpp:269-274]().

Sources: [docs/reference/supervisor.md:2701-2822](). [src/controller/c/supervisor.c:748-775](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:741-775]()

## State Management

The Supervisor API provides functions to save and load the state of nodes:

- `wb_supervisor_node_save_state(node, state_name)`: Save the state of a node
- `wb_supervisor_node_load_state(node, state_name)`: Load a saved state for a node

Sources: [docs/reference/supervisor.md:2544-2609](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:608-622]()

## Example Usage

### Basic Node Access and Manipulation

```c
#include <webots/robot.h>
#include <webots/supervisor.h>

int main(int argc, char **argv) {
  wb_robot_init();
  
  // Get the root node and a specific node by DEF name
  WbNodeRef root = wb_supervisor_node_get_root();
  WbNodeRef box = wb_supervisor_node_get_from_def("BOX");
  
  // Get a field from the node
  WbFieldRef translation_field = wb_supervisor_node_get_field(box, "translation");
  
  // Get the current value
  const double *translation = wb_supervisor_field_get_sf_vec3f(translation_field);
  printf("Box position: %f %f %f\n", translation[0], translation[1], translation[2]);
  
  // Set a new value
  double new_translation[3] = {1.0, 0.5, 2.0};
  wb_supervisor_field_set_sf_vec3f(translation_field, new_translation);
  
  // Main loop
  while (wb_robot_step(TIME_STEP) != -1) {
    // Do something
  }
  
  wb_robot_cleanup();
  return 0;
}
```

### Tracking Object Positions

```c
#include <webots/robot.h>
#include <webots/supervisor.h>

int main(int argc, char **argv) {
  wb_robot_init();
  
  // Get two nodes we want to track
  WbNodeRef robot = wb_supervisor_node_get_from_def("ROBOT");
  WbNodeRef target = wb_supervisor_node_get_from_def("TARGET");
  
  // Enable pose tracking for efficiency
  wb_supervisor_node_enable_pose_tracking(robot, TIME_STEP, NULL);
  
  // Main loop
  while (wb_robot_step(TIME_STEP) != -1) {
    // Get the current position of the robot
    const double *robot_position = wb_supervisor_node_get_position(robot);
    const double *target_position = wb_supervisor_node_get_position(target);
    
    // Calculate distance
    double dx = robot_position[0] - target_position[0];
    double dy = robot_position[1] - target_position[1];
    double dz = robot_position[2] - target_position[2];
    double distance = sqrt(dx*dx + dy*dy + dz*dz);
    
    printf("Distance to target: %f\n", distance);
  }
  
  // Disable tracking before cleanup
  wb_supervisor_node_disable_pose_tracking(robot, NULL);
  
  wb_robot_cleanup();
  return 0;
}
```

## Limitations and Best Practices

### Performance Optimization

1. **Use Tracking Instead of Polling**: Enable tracking for frequently accessed data:
```c
// Inefficient - requests every step
for (int i = 0; i < 1000; i++) {
    wb_robot_step(TIME_STEP);
    const double *pos = wb_supervisor_node_get_position(node);
}

// Efficient - uses streaming
wb_supervisor_node_enable_pose_tracking(node, TIME_STEP, NULL);
for (int i = 0; i < 1000; i++) {
    wb_robot_step(TIME_STEP);
    const double *pos = wb_supervisor_node_get_position(node); // cached
}
wb_supervisor_node_disable_pose_tracking(node, NULL);
```

2. **Batch Field Modifications**: Multiple field sets in same step are queued and applied together [src/webots/nodes/utils/WbSupervisorUtilities.cpp:379-399]().

3. **Limit Tracked Objects**: Each tracked pose/field/contact adds overhead. Disable tracking when no longer needed.

### Reference Invalidation

1. **PROTO Regeneration**: When procedural PROTO nodes regenerate, all node and field references become invalid [docs/reference/supervisor.md:120-121](). Re-acquire references after regeneration:
```c
WbNodeRef node = wb_supervisor_node_get_from_def("PROTO_NODE");
WbFieldRef field = wb_supervisor_node_get_field(node, "parameter");
// ... PROTO regenerates due to parameter change ...
// node and field are now invalid!
node = wb_supervisor_node_get_from_def("PROTO_NODE");  // Re-acquire
field = wb_supervisor_node_get_field(node, "parameter");
```

2. **World Reset/Reload**: All cached references are cleared during `wb_supervisor_simulation_reset()` or world reload [docs/reference/supervisor.md:8-11](). Controller receives notifications via `C_SUPERVISOR_NODE_REGENERATED` message.

### Error Handling

1. **Check NULL Returns**: Node and field lookups return NULL if not found:
```c
WbNodeRef node = wb_supervisor_node_get_from_def("MISSING");
if (node == NULL) {
    fprintf(stderr, "Node not found\n");
    return;
}
```

2. **Validate Node Types**: Position/orientation functions require `WbPose` nodes, otherwise return NaN [docs/reference/supervisor.md:913-914]().

3. **Field Type Mismatches**: Setting wrong field type causes warnings. Check type first:
```c
WbFieldRef field = wb_supervisor_node_get_field(node, "translation");
if (wb_supervisor_field_get_type(field) == WB_SF_VEC3F) {
    double pos[3] = {1.0, 0.0, 0.0};
    wb_supervisor_field_set_sf_vec3f(field, pos);
}
```

### Physics Stability

1. **Avoid Abrupt Changes**: Directly setting velocities or forces can cause instabilities. Use gradual changes or `wb_supervisor_simulation_reset_physics()` to re-stabilize.

2. **Joint Position Setting**: Use `wb_supervisor_node_set_joint_position()` carefully as it directly sets position without physics validation [src/webots/nodes/utils/WbSupervisorUtilities.cpp:628-661]().

### Access Restrictions

1. **Supervisor Cannot Access Other Robot Sensors**: Supervisor can track positions but cannot read camera images or sensor values from other robots [docs/reference/supervisor.md:6]().

2. **PROTO Internal Fields Are Read-Only**: Fields accessed via `wb_supervisor_node_get_base_node_field()` cannot be modified [docs/reference/supervisor.md:814]().

Sources: [docs/reference/supervisor.md:7-11](). [src/webots/nodes/utils/WbSupervisorUtilities.cpp:379-399]()

## Language-Specific APIs

The Supervisor API is available in multiple programming languages through language-specific wrappers around the C API.

### C++ API

C++ implementation wraps C API with object-oriented interface:

```mermaid
classDiagram
    class Robot {
    }
    
    class Supervisor {
        +getRoot() Node*
        +getSelf() Node*
        +getFromDef(name) Node*
        +simulationReset()
        +worldLoad(file)
    }
    
    class Node {
        -WbNodeRef nodeRef
        +getField(name) Field*
        +getPosition() double*
        +remove()
    }
    
    class Field {
        -WbFieldRef fieldRef
        +getSFVec3f() double*
        +setSFVec3f(values)
    }
    
    Robot <|-- Supervisor
    Supervisor --> Node : creates
    Node --> Field : accesses
```

Key C++ classes [include/controller/cpp/webots/Supervisor.hpp:23-28]():
- `Supervisor`: Extends `Robot`, provides supervisor operations
- `Node`: Wraps `WbNodeRef`, provides node operations [include/controller/cpp/webots/Node.hpp:32-190]()
- `Field`: Wraps `WbFieldRef`, provides field operations [include/controller/cpp/webots/Field.hpp]()

C++ implementation uses static maps to cache object wrappers [src/controller/cpp/Node.cpp:25-46](). `Node::findNode()` ensures one C++ object per `WbNodeRef`.

### Python API

Python bindings use SWIG to wrap C API. Controller imports:
```python
from controller import Supervisor

supervisor = Supervisor()
node = supervisor.getFromDef('ROBOT')
field = node.getField('translation')
position = field.getSFVec3f()
```

### Java API

Java bindings also use SWIG. Controller pattern:
```java
import com.cyberbotics.webots.controller.Supervisor;

Supervisor supervisor = new Supervisor();
Node node = supervisor.getFromDef("ROBOT");
Field field = node.getField("translation");
double[] position = field.getSFVec3f();
```

### MATLAB API

MATLAB functions are auto-generated wrappers around C API [src/controller/matlab/mgenerate.py:31-74](). Each C function gets corresponding MATLAB function:

```matlab
node = wb_supervisor_node_get_from_def('ROBOT');
field = wb_supervisor_node_get_field(node, 'translation');
position = wb_supervisor_field_get_sf_vec3f(field);
```

MATLAB bindings call C library via `calllib()` [src/controller/matlab/mgenerate.py:59](). Generated functions are listed in [lib/controller/matlab/.gitignore]().

All language bindings ultimately call the same C implementation, ensuring consistent behavior across languages.

Sources: [include/controller/cpp/webots/Supervisor.hpp:15-90](). [src/controller/cpp/Node.cpp:15-219](). [src/controller/matlab/mgenerate.py:31-340]()

## Conclusion

The Supervisor API provides powerful capabilities for monitoring and manipulating the Webots simulation environment. It allows controllers to access and modify nodes and fields, track objects, control the simulation, and add visual elements. These capabilities make it an essential tool for developing complex robot controllers, testing scenarios, and creating rich simulation experiences.

Sources: [docs/reference/supervisor.md:1-13]()

---

# Page: Sensor APIs

# Sensor APIs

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
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



This page documents the sensor device APIs in Webots, including Camera, Lidar, RangeFinder, and recognition systems. These APIs allow robot controllers to read simulated sensor data from the 3D environment. For basic device operations and robot control flow, see [3.1](#3.1). For supervisor-level scene access, see [3.2](#3.2). For language-specific bindings details, see [3.4](#3.4).

## Overview

Sensor devices in Webots simulate real-world sensors by performing OpenGL rendering operations to capture visual or depth information. All sensor devices follow a common lifecycle pattern and inherit from the base `Device` class.

### Common Sensor Patterns

All sensor devices share the following characteristics:

| Aspect | Description |
|--------|-------------|
| **Base Class** | Derived from `Device` and `Solid` nodes |
| **Lifecycle** | Enable → Sample → Retrieve data → Disable |
| **Rendering** | Use WREN rendering engine with depth encoding shaders |
| **Data Access** | Read-only buffer access via `get_*` functions |
| **Sampling Period** | Expressed in milliseconds, must be ≥ WorldInfo.basicTimeStep |
| **Overlay Display** | Optional on-screen visualization with colored borders |
| **Multi-Language** | C, C++, Python, Java, MATLAB bindings available |

```mermaid
graph TB
    Controller["Robot Controller"]
    
    subgraph "Device Lifecycle"
        Enable["wb_*_enable(tag, period)"]
        Step["wb_robot_step(duration)"]
        GetData["wb_*_get_*(tag)"]
        Disable["wb_*_disable(tag)"]
    end
    
    subgraph "Webots Core"
        DeviceManager["Device Manager"]
        Renderer["WREN Renderer"]
        DepthShader["encode_depth.frag/vert"]
        BufferCopy["GPU → CPU Copy"]
    end
    
    Controller --> Enable
    Enable --> DeviceManager
    Controller --> Step
    Step --> Renderer
    Renderer --> DepthShader
    DepthShader --> BufferCopy
    Controller --> GetData
    GetData --> BufferCopy
    Controller --> Disable
    Disable --> DeviceManager
```

**Title**: Sensor Device Lifecycle and Data Flow

Sources: [docs/reference/camera.md:1-852](), [docs/reference/lidar.md:1-203](), [docs/reference/rangefinder.md:1-176](), [docs/reference/robot.md:213-262]()

## Device Enabling and Sampling

### Enable/Disable Functions

Each sensor must be explicitly enabled before data collection begins:

```c
// C API pattern for all sensors
void wb_camera_enable(WbDeviceTag tag, int sampling_period);
void wb_lidar_enable(WbDeviceTag tag, int sampling_period);
void wb_range_finder_enable(WbDeviceTag tag, int sampling_period);

void wb_camera_disable(WbDeviceTag tag);
int wb_camera_get_sampling_period(WbDeviceTag tag);
```

The `sampling_period` parameter defines the refresh rate in milliseconds. Once enabled, the sensor copies data from GPU to CPU memory at each time step, regardless of whether the controller calls retrieval functions.

**Important**: The first measurement is available only after the first sampling period elapses.

```mermaid
sequenceDiagram
    participant Controller
    participant DeviceManager
    participant Renderer
    participant GPUMemory
    participant CPUBuffer
    
    Controller->>DeviceManager: wb_camera_enable(tag, 32)
    Note over DeviceManager: Register device for updates
    
    Controller->>Controller: wb_robot_step(32)
    Controller->>Renderer: Trigger rendering
    Renderer->>GPUMemory: Render to framebuffer
    Renderer->>CPUMemory: Copy framebuffer data
    Note over CPUBuffer: First data available
    
    Controller->>CPUBuffer: wb_camera_get_image(tag)
    CPUBuffer-->>Controller: Return image buffer
    
    Controller->>Controller: wb_robot_step(32)
    Note over Renderer,CPUBuffer: Update continues each step
    
    Controller->>DeviceManager: wb_camera_disable(tag)
    Note over DeviceManager: Stop updates, save CPU
```

**Title**: Sensor Enabling and Data Update Sequence

Sources: [docs/reference/camera.md:236-324](), [docs/reference/lidar.md:205-294](), [docs/reference/rangefinder.md:102-191]()

## Camera API

The `Camera` node provides RGB image capture with configurable field of view, resolution, and advanced features like recognition, lens effects, and post-processing.

### Camera Node Fields

| Field | Type | Description |
|-------|------|-------------|
| `fieldOfView` | SFFloat | Horizontal FOV in radians [0, π] |
| `width` | SFInt32 | Image width in pixels |
| `height` | SFInt32 | Image height in pixels |
| `projection` | SFString | "planar", "spherical", or "cylindrical" |
| `near` | SFFloat | Near clipping plane distance |
| `exposure` | SFFloat | Photometric exposure (J/m²) |
| `antiAliasing` | SFBool | Enable anti-aliasing |
| `noise` | SFFloat | Gaussian noise level [0, 1] |
| `recognition` | SFNode | Optional Recognition node |
| `lens` | SFNode | Optional Lens distortion |

### Image Retrieval

```c
// Get raw image buffer (BGRA format, 32 bits per pixel)
const unsigned char *wb_camera_get_image(WbDeviceTag tag);

// Extract color channels
unsigned char wb_camera_image_get_red(const unsigned char *image, int width, int x, int y);
unsigned char wb_camera_image_get_green(const unsigned char *image, int width, int x, int y);
unsigned char wb_camera_image_get_blue(const unsigned char *image, int width, int x, int y);
unsigned char wb_camera_image_get_gray(const unsigned char *image, int width, int x, int y);

// Get camera dimensions
int wb_camera_get_width(WbDeviceTag tag);
int wb_camera_get_height(WbDeviceTag tag);
```

**Image Buffer Format**: The buffer returned by `wb_camera_get_image` uses BGRA format (Blue, Green, Red, Alpha) with 32 bits per pixel. Pixels are stored row-by-row from left to right, top to bottom. The buffer size in bytes is: `width × height × 4`.

**Memory Management**: The buffer is managed internally by the camera device and must not be freed by the controller. The buffer contents may change between `wb_robot_step_begin()` and `wb_robot_step_end()` calls.

### Spherical and Cylindrical Projections

Cameras support non-planar projections for fish-eye and panoramic views:

```mermaid
graph LR
    subgraph "Planar Projection"
        P1["Single OpenGL Camera"]
        P2["Standard Perspective"]
    end
    
    subgraph "Spherical/Cylindrical Projection"
        S1["1-6 OpenGL Subcameras"]
        S2["Cube Face Rendering"]
        S3["Projection Algorithm"]
        S4["Final Image"]
    end
    
    P1 --> P2
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    Note1["fieldOfView affects<br/>number of subcameras"]
    Note1 -.-> S1
```

**Title**: Camera Projection Modes

When `projection` is set to "spherical" or "cylindrical", Webots internally uses 1-6 OpenGL cameras oriented toward cube faces, then applies a projection algorithm. This is computationally expensive but enables wide field-of-view simulation.

Sources: [docs/reference/camera.md:1-196](), [docs/reference/camera.md:597-852]()

## Lidar API

The `Lidar` node simulates laser-scanner devices that measure depth information in horizontal layers. Unlike RangeFinder, Lidar can have independent horizontal and vertical field of view.

### Lidar Node Fields

| Field | Type | Description |
|-------|------|-------------|
| `horizontalResolution` | SFInt32 | Number of points per layer |
| `numberOfLayers` | SFInt32 | Number of laser scan layers |
| `fieldOfView` | SFFloat | Horizontal FOV in radians |
| `verticalFieldOfView` | SFFloat | Angular spacing between layers |
| `minRange` | SFFloat | Minimum detection range (meters) |
| `maxRange` | SFFloat | Maximum detection range (meters) |
| `type` | SFString | "fixed" or "rotating" |
| `projection` | SFString | "planar" or "cylindrical" |
| `defaultFrequency` | SFFloat | Rotation frequency (Hz) for rotating type |

### Range Image Mode

```c
// Get full range image (all layers)
const float *wb_lidar_get_range_image(WbDeviceTag tag);

// Get single layer range image
const float *wb_lidar_get_layer_range_image(WbDeviceTag tag, int layer);

// Get dimensions
int wb_lidar_get_horizontal_resolution(WbDeviceTag tag);
int wb_lidar_get_number_of_layers(WbDeviceTag tag);
```

The range image is a 1D array of floats with size `horizontalResolution × numberOfLayers`. Values represent distance in meters. Pixels are ordered left-to-right, top-to-bottom layer.

### Point Cloud Mode

```c
// Enable point cloud computation
void wb_lidar_enable_point_cloud(WbDeviceTag tag);
void wb_lidar_disable_point_cloud(WbDeviceTag tag);
bool wb_lidar_is_point_cloud_enabled(WbDeviceTag tag);

// Get point cloud
const WbLidarPoint *wb_lidar_get_point_cloud(WbDeviceTag tag);
int wb_lidar_get_number_of_points(WbDeviceTag tag);
```

**WbLidarPoint Structure**:

```c
typedef struct {
  float x;        // X coordinate relative to Lidar origin
  float y;        // Y coordinate relative to Lidar origin
  float z;        // Z coordinate relative to Lidar origin
  int layer_id;   // Layer index [0, numberOfLayers-1]
  float time;     // Acquisition timestamp
} WbLidarPoint;
```

The point cloud provides 3D coordinates instead of raw depth values. This is computationally expensive and can slow simulation speed.

```mermaid
graph TB
    subgraph "Range Image Mode"
        R1["Depth Buffer"]
        R2["Float Array<br/>[horRes × numLayers]"]
        R3["wb_lidar_get_range_image()"]
        R1 --> R2 --> R3
    end
    
    subgraph "Point Cloud Mode"
        P1["Depth Buffer"]
        P2["Projection Calculation"]
        P3["3D Point Array<br/>[x,y,z,layer,time]"]
        P4["wb_lidar_get_point_cloud()"]
        P1 --> P2 --> P3 --> P4
    end
    
    Enable["wb_lidar_enable_point_cloud()"]
    Enable -.-> P2
    
    Note["⚠ Point cloud mode<br/>is computationally<br/>expensive"]
    Note -.-> P2
```

**Title**: Lidar Data Retrieval Modes

### Rotating Lidar

When `type` is "rotating", the node in `rotatingHead` field rotates around the y-axis at `defaultFrequency` Hz. The internal depth camera rotates with it, creating a 360° scan.

Sources: [docs/reference/lidar.md:1-550]()

## RangeFinder API

The `RangeFinder` node simulates depth cameras (like Kinect) that measure distance for every pixel in a 2D image.

### RangeFinder Node Fields

| Field | Type | Description |
|-------|------|-------------|
| `fieldOfView` | SFFloat | Horizontal FOV in radians |
| `width` | SFInt32 | Image width in pixels |
| `height` | SFInt32 | Image height in pixels |
| `projection` | SFString | "planar", "spherical", or "cylindrical" |
| `near` | SFFloat | Near clipping plane |
| `minRange` | SFFloat | Minimum detectable range |
| `maxRange` | SFFloat | Maximum detectable range |
| `resolution` | SFFloat | Depth resolution (-1 = infinite) |
| `noise` | SFFloat | Gaussian noise level |

### Range Data Retrieval

```c
// Get depth image
const float *wb_range_finder_get_range_image(WbDeviceTag tag);

// Extract depth at pixel
float wb_range_finder_image_get_depth(const float *image, int width, int x, int y);

// Get dimensions
int wb_range_finder_get_width(WbDeviceTag tag);
int wb_range_finder_get_height(WbDeviceTag tag);
double wb_range_finder_get_min_range(WbDeviceTag tag);
double wb_range_finder_get_max_range(WbDeviceTag tag);
```

The range image is a 1D array of floats with size `width × height`. Each value represents distance in meters. Values outside `[minRange, maxRange]` are returned as infinity.

**Depth Precision**: The near field determines OpenGL depth buffer precision. Too large values cause underestimated distances. Set near just large enough to exclude the range-finder's own geometry.

Sources: [docs/reference/rangefinder.md:1-590]()

## Recognition System

The `Recognition` node enables camera-based object recognition and segmentation ground truth generation.

### Recognition Node Fields

| Field | Type | Description |
|-------|------|-------------|
| `maxRange` | SFFloat | Maximum recognition distance |
| `maxObjects` | SFInt32 | Max recognized objects (-1 = unlimited) |
| `occlusion` | SFInt32 | Occlusion check level [0, 1, 2] |
| `frameColor` | SFColor | Overlay frame color |
| `frameThickness` | SFInt32 | Overlay frame thickness (pixels) |
| `segmentation` | SFBool | Enable segmentation ground truth |

### Occlusion Levels

| Level | Behavior |
|-------|----------|
| 0 | No occlusion checking (objects seen through obstacles) |
| 1 | Check only object center visibility |
| 2 | Check full object bounds (slower but more accurate) |

### Recognition API

```c
// Enable recognition
void wb_camera_recognition_enable(WbDeviceTag tag, int sampling_period);
void wb_camera_recognition_disable(WbDeviceTag tag);
bool wb_camera_has_recognition(WbDeviceTag tag);

// Get recognized objects
int wb_camera_recognition_get_number_of_objects(WbDeviceTag tag);
const WbCameraRecognitionObject *wb_camera_recognition_get_objects(WbDeviceTag tag);

// Segmentation image
bool wb_camera_recognition_has_segmentation(WbDeviceTag tag);
const unsigned char *wb_camera_recognition_get_segmentation_image(WbDeviceTag tag);
```

**WbCameraRecognitionObject Structure**:

```c
typedef struct {
  int id;                    // Unique object ID
  double position[3];        // Object position (x, y, z)
  double orientation[4];     // Object orientation (axis-angle)
  double size[2];            // Object size on image (pixels)
  int position_on_image[2];  // Position on camera image
  int size_on_image[2];      // Size on camera image
  int number_of_colors;      // Number of recognition colors
  const double *colors;      // Array of RGB colors
  char *model;               // Object model string
} WbCameraRecognitionObject;
```

### Segmentation Ground Truth

When `segmentation` is TRUE, the camera generates a segmentation mask where each pixel is colored according to the first `recognitionColors` entry of the rendered Solid. Background and objects without `recognitionColors` are rendered black (0, 0, 0).

```mermaid
graph TB
    Camera["Camera Device<br/>with Recognition"]
    
    subgraph "Recognition Process"
        Render["WREN Rendering"]
        DetectVisible["Detect Visible Solids"]
        CheckOcclusion["Check Occlusion<br/>(if enabled)"]
        FilterRange["Filter by maxRange"]
        SortSize["Sort by Pixel Size"]
        LimitObjects["Limit to maxObjects"]
        BuildObjects["Build Recognition Objects"]
    end
    
    subgraph "Segmentation Process"
        SegRender["Separate Render Pass"]
        ColorMap["Use recognitionColors[0]"]
        SegImage["Segmentation Image<br/>(RGB ground truth)"]
    end
    
    Camera --> Render
    Render --> DetectVisible
    DetectVisible --> CheckOcclusion
    CheckOcclusion --> FilterRange
    FilterRange --> SortSize
    SortSize --> LimitObjects
    LimitObjects --> BuildObjects
    
    Camera --> SegRender
    SegRender --> ColorMap
    ColorMap --> SegImage
    
    BuildObjects --> Controller["wb_camera_recognition_get_objects()"]
    SegImage --> Controller2["wb_camera_recognition_get_segmentation_image()"]
```

**Title**: Camera Recognition and Segmentation Pipeline

Sources: [docs/reference/recognition.md:1-60](), [docs/reference/camera.md:853-1330]()

## Rendering Pipeline

### Depth Encoding Shaders

Sensor devices that measure depth (Lidar, RangeFinder) use specialized shaders to extract distance information from the OpenGL depth buffer:

**Vertex Shader** (`encode_depth.vert`):
- Transforms vertices to camera space
- Computes `distToCamera = -vCoordTransformed.z` (distance along view direction)

**Fragment Shader** (`encode_depth.frag`):
- Receives `distToCamera` from vertex shader
- Clamps to `[minRange, maxRange]`
- Outputs `FLT_MAX` (infinity) for out-of-range values
- Outputs linearized depth value

```mermaid
graph LR
    subgraph "OpenGL Rendering"
        Scene["3D Scene"]
        VertexShader["encode_depth.vert"]
        Rasterization["Rasterization"]
        FragShader["encode_depth.frag"]
        DepthBuffer["Depth Texture"]
    end
    
    subgraph "Post-Processing"
        ReadBuffer["Read GPU Buffer"]
        Linearize["Apply minRange/maxRange"]
        CPUBuffer["Float Array in CPU"]
    end
    
    Scene --> VertexShader
    VertexShader --> Rasterization
    Rasterization --> FragShader
    FragShader --> DepthBuffer
    DepthBuffer --> ReadBuffer
    ReadBuffer --> Linearize
    Linearize --> CPUBuffer
```

**Title**: Depth Sensor Rendering Pipeline

### Frustum and Clipping

All sensor devices use a view frustum to define the visible volume:

| Plane | Definition |
|-------|------------|
| **Near** | Distance to near clipping plane (parallel to sensor) |
| **Far** | Distance to far clipping plane (0 = infinite) |
| **Left/Right** | Defined by `fieldOfView` and aspect ratio |
| **Top/Bottom** | Derived from FOV and image dimensions |

**Vertical FOV Calculation**:
```
verticalFOV = 2 * atan(tan(fieldOfView * 0.5) * (height / width))
```

The frustum is visualized as magenta lines when "View → Optional Rendering → Show Camera Frustums" is enabled.

Sources: [resources/wren/shaders/encode_depth.frag:1-25](), [resources/wren/shaders/encode_depth.vert:1-26](), [docs/reference/camera.md:144-162]()

## Overlay Display

### Overlay System

Each sensor device can display its output as an overlay on the 3D window:

| Sensor | Border Color | Overlay Name |
|--------|--------------|--------------|
| Camera | Magenta | `Camera Devices` |
| Lidar | Cyan | N/A (point cloud optional rendering) |
| RangeFinder | Yellow | `RangeFinder Devices` |
| Display | Cyan | `Display Devices` |

Overlay features:
- **Drag and drop** to reposition
- **Resize** via bottom-right corner icon
- **Close** via top-right corner button
- **Double-click** to open in external window
- **Pixel inspection** when simulation paused (shows RGB/RGBA values)

For recognized objects in camera overlays, rectangles surround detected objects. Hovering over rectangles shows object details in red text.

```mermaid
graph TB
    Device["Sensor Device"]
    
    subgraph "Overlay Management"
        Buffer["Image/Range Buffer"]
        Overlay["Overlay Widget"]
        Position["Position & Size State"]
    end
    
    subgraph "User Interactions"
        Drag["Drag & Drop"]
        Resize["Resize Handle"]
        Close["Close Button"]
        DoubleClick["Double-Click"]
        ExternalWindow["External Window"]
    end
    
    subgraph "Robot Menu"
        MenuShow["Show/Hide Overlays"]
        SelectDevice["Select Device"]
    end
    
    Device --> Buffer
    Buffer --> Overlay
    Overlay --> Position
    
    Overlay --> Drag
    Overlay --> Resize
    Overlay --> Close
    Overlay --> DoubleClick
    DoubleClick --> ExternalWindow
    
    MenuShow --> SelectDevice
    SelectDevice --> Overlay
```

**Title**: Sensor Overlay Display System

Sources: [docs/reference/camera.md:206-232](), [docs/reference/rangefinder.md:83-99](), [docs/reference/display.md:48-64]()

## Multi-Language Bindings

### Language-Specific APIs

All sensor APIs are available in multiple languages through SWIG bindings and language-specific wrappers:

**C API** (base implementation):
```c
WbDeviceTag camera = wb_robot_get_device("camera");
wb_camera_enable(camera, TIME_STEP);
const unsigned char *image = wb_camera_get_image(camera);
```

**C++ API**:
```cpp
Camera *camera = robot->getCamera("camera");
camera->enable(timeStep);
const unsigned char *image = camera->getImage();
```

**Python API**:
```python
camera = robot.getDevice('camera')
camera.enable(timeStep)
image = camera.getImage()        # Returns bytes
imageArray = camera.getImageArray()  # Returns 3D list
```

**Java API**:
```java
Camera camera = robot.getCamera("camera");
camera.enable(timeStep);
int[] image = camera.getImage();  // Returns int array
```

**MATLAB API**:
```matlab
camera = wb_robot_get_device('camera');
wb_camera_enable(camera, TIME_STEP);
image = wb_camera_get_image(camera);  % Returns 3D array [height][width][RGB]
```

### Language-Specific Data Representations

| Language | Image Format | Special Notes |
|----------|--------------|---------------|
| C/C++ | `unsigned char *` | Raw BGRA buffer, 4 bytes per pixel |
| Python | `bytes` or `list[list[list[int]]]` | Two methods: raw bytes or nested lists |
| Java | `int[]` | 1D array of ARGB integers |
| MATLAB | `double[][][]` | 3D array [height][width][RGB], values 0.0-1.0 |

Sources: [docs/reference/camera.md:133-142](), [docs/reference/camera.md:746-852]()

## Asynchronous Controllers and Data Consistency

### Parallel Step Execution

When using `wb_robot_step_begin()` and `wb_robot_step_end()`, sensor data buffers may change during the step:

```c
// UNSAFE pattern
wb_robot_step_begin(TIME_STEP);
const float *range = wb_lidar_get_range_image(lidar);
// ... computation ...
process_data(range);  // ⚠ range buffer may have changed!
wb_robot_step_end();

// SAFE pattern
const float *range = wb_lidar_get_range_image(lidar);
int size = wb_lidar_get_horizontal_resolution(lidar) * 
           wb_lidar_get_number_of_layers(lidar);
float *range_copy = malloc(size * sizeof(float));
memcpy(range_copy, range, size * sizeof(float));

wb_robot_step_begin(TIME_STEP);
// ... computation ...
process_data(range_copy);
wb_robot_step_end();
free(range_copy);
```

### Affected Functions

The following functions return buffers subject to change between `step_begin` and `step_end`:

- `wb_camera_get_image()`
- `wb_camera_recognition_get_segmentation_image()`
- `wb_lidar_get_range_image()`
- `wb_lidar_get_layer_range_image()`
- `wb_lidar_get_point_cloud()`
- `wb_lidar_get_layer_point_cloud()`
- `wb_range_finder_get_range_image()`

**Solution**: Copy the buffer before calling `wb_robot_step_begin()` and access the copy during the parallel step.

Sources: [docs/reference/robot.md:245-262](), [docs/reference/lidar.md:459-471]()

## Performance Considerations

### Optimization Strategies

1. **Disable Unused Sensors**: Call `wb_*_disable()` when sensors are not needed to save CPU cycles.

2. **Sampling Period**: Use the largest acceptable sampling period. Higher periods reduce rendering frequency:
   ```c
   // Update every 10 steps instead of every step
   wb_camera_enable(camera, TIME_STEP * 10);
   ```

3. **Resolution**: Reduce `width` and `height` fields if high resolution is not required.

4. **Point Cloud Mode**: Disable point cloud mode for Lidar when range image suffices:
   ```c
   wb_lidar_disable_point_cloud(lidar);  // Significant speedup
   ```

5. **Spherical/Cylindrical Cameras**: These use 1-6 subcameras internally. Reduce `fieldOfView` to minimize active subcameras.

6. **Recognition Occlusion**: Set `occlusion` to 0 or 1 instead of 2 for better performance.

7. **Segmentation**: Disable segmentation when ground truth is not needed.

### Performance Impact Table

| Feature | Performance Cost | Alternative |
|---------|------------------|-------------|
| Lidar point cloud | High | Use range image mode |
| Spherical camera | High (1-6x rendering) | Use planar if possible |
| Recognition occlusion=2 | Medium | Use occlusion=1 |
| Segmentation | Medium | Disable if not needed |
| Anti-aliasing | Low-Medium | Disable for faster rendering |
| Motion blur | Medium-High | Disable if not needed |
| High resolution | High | Reduce width/height |

Sources: [docs/reference/lidar.md:44-46](), [docs/reference/camera.md:171-182](), [docs/reference/recognition.md:51]()

## Best Practices

### Initialization Pattern

```c
#include <webots/robot.h>
#include <webots/camera.h>
#include <webots/lidar.h>

#define TIME_STEP 32

int main() {
  wb_robot_init();
  
  // Get device tags
  WbDeviceTag camera = wb_robot_get_device("camera");
  WbDeviceTag lidar = wb_robot_get_device("lidar");
  
  // Enable devices
  wb_camera_enable(camera, TIME_STEP);
  wb_camera_recognition_enable(camera, TIME_STEP);
  wb_lidar_enable(lidar, TIME_STEP);
  
  // Main loop
  while (wb_robot_step(TIME_STEP) != -1) {
    // Read sensor data
    const unsigned char *img = wb_camera_get_image(camera);
    const float *ranges = wb_lidar_get_range_image(lidar);
    
    // Process data
    // ...
  }
  
  wb_robot_cleanup();
  return 0;
}
```

### Error Handling

1. **Check Device Tags**: Verify device exists before enabling:
   ```c
   WbDeviceTag camera = wb_robot_get_device("camera");
   if (!camera) {
     fprintf(stderr, "Camera device not found\n");
     return 1;
   }
   ```

2. **Verify Data Availability**: First measurement arrives after first sampling period:
   ```c
   wb_camera_enable(camera, TIME_STEP);
   wb_robot_step(TIME_STEP);  // Wait for first update
   const unsigned char *img = wb_camera_get_image(camera);
   ```

3. **Check Recognition Support**:
   ```c
   if (wb_camera_has_recognition(camera)) {
     wb_camera_recognition_enable(camera, TIME_STEP);
   }
   ```

### Field of View Calculations

For cameras and range-finders, compute vertical FOV:
```c
double hfov = wb_camera_get_fov(camera);
int width = wb_camera_get_width(camera);
int height = wb_camera_get_height(camera);
double vfov = 2.0 * atan(tan(hfov * 0.5) * (height / (double)width));
```

For lidars, ensure field constraint:
```
numberOfLayers < verticalFieldOfView * horizontalResolution / fieldOfView
```

Sources: [docs/reference/camera.md:285-467](), [docs/reference/robot.md:739-790](), [tests/api/controllers/range_finder_checker/range_finder_checker.c:11-106]()

---

**Document Summary**: This page covered the core sensor APIs in Webots including Camera, Lidar, and RangeFinder devices. Key topics included device lifecycle management, data retrieval patterns, recognition and segmentation capabilities, the rendering pipeline using depth encoding shaders, multi-language bindings, asynchronous controller considerations, and performance optimization strategies.

---

# Page: Multi-Language Bindings

# Multi-Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/changelog-r2021.md](docs/reference/changelog-r2021.md)
- [docs/reference/supervisor.md](docs/reference/supervisor.md)
- [include/controller/c/webots/robot.h](include/controller/c/webots/robot.h)
- [include/controller/c/webots/supervisor.h](include/controller/c/webots/supervisor.h)
- [include/controller/cpp/webots/Node.hpp](include/controller/cpp/webots/Node.hpp)
- [include/controller/cpp/webots/Robot.hpp](include/controller/cpp/webots/Robot.hpp)
- [include/controller/cpp/webots/Supervisor.hpp](include/controller/cpp/webots/Supervisor.hpp)
- [lib/controller/matlab/.gitignore](lib/controller/matlab/.gitignore)
- [resources/projects/libraries/qt_utils/graph2d/Line2D.hpp](resources/projects/libraries/qt_utils/graph2d/Line2D.hpp)
- [resources/projects/libraries/qt_utils/graph2d/Point2D.hpp](resources/projects/libraries/qt_utils/graph2d/Point2D.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp](resources/projects/libraries/qt_utils/motion_editor/MotorTargetState.hpp)
- [resources/projects/libraries/qt_utils/motion_editor/Pose.hpp](resources/projects/libraries/qt_utils/motion_editor/Pose.hpp)
- [resources/projects/plugins/robot_windows/generic/Makefile](resources/projects/plugins/robot_windows/generic/Makefile)
- [src/controller/c/messages.h](src/controller/c/messages.h)
- [src/controller/c/supervisor.c](src/controller/c/supervisor.c)
- [src/controller/cpp/Node.cpp](src/controller/cpp/Node.cpp)
- [src/controller/cpp/Robot.cpp](src/controller/cpp/Robot.cpp)
- [src/controller/java/controller.i](src/controller/java/controller.i)
- [src/controller/matlab/mgenerate.py](src/controller/matlab/mgenerate.py)
- [src/webots/app/WbContactPointsRepresentation.cpp](src/webots/app/WbContactPointsRepresentation.cpp)
- [src/webots/core/WbLanguage.cpp](src/webots/core/WbLanguage.cpp)
- [src/webots/launcher/webots-linux.sh](src/webots/launcher/webots-linux.sh)
- [src/webots/nodes/utils/WbSupervisorUtilities.cpp](src/webots/nodes/utils/WbSupervisorUtilities.cpp)
- [src/webots/nodes/utils/WbSupervisorUtilities.hpp](src/webots/nodes/utils/WbSupervisorUtilities.hpp)
- [tests/api/controllers/supervisor_reset_simulation_fields/.gitignore](tests/api/controllers/supervisor_reset_simulation_fields/.gitignore)
- [tests/api/controllers/supervisor_reset_simulation_fields/Makefile](tests/api/controllers/supervisor_reset_simulation_fields/Makefile)
- [tests/api/controllers/supervisor_reset_simulation_fields/supervisor_reset_simulation_fields.c](tests/api/controllers/supervisor_reset_simulation_fields/supervisor_reset_simulation_fields.c)
- [tests/api/worlds/supervisor_reset_simulation_fields.wbt](tests/api/worlds/supervisor_reset_simulation_fields.wbt)
- [tests/sources/test_icons.py](tests/sources/test_icons.py)
- [tests/sources/test_matlab_functions.py](tests/sources/test_matlab_functions.py)
- [tests/sources/test_project_structure.py](tests/sources/test_project_structure.py)

</details>



## Purpose and Scope

This document describes the multi-language API bindings system in Webots, which provides robot controller programming interfaces for C, C++, Java, Python, and MATLAB. The bindings enable developers to write robot controllers in their preferred language while maintaining a consistent API across all supported languages.

For information about the Robot and Supervisor APIs themselves, see [Robot and Device APIs](#3.1) and [Supervisor API](#3.2). For ROS integration, see [ROS Integration](#3.5).

---

## Architecture Overview

The Webots multi-language bindings follow a layered architecture where the C API serves as the foundation, with higher-level languages building upon it through either direct wrapping (C++) or automated binding generation (Java, Python, MATLAB).

### Binding Architecture Diagram

```mermaid
graph TB
    subgraph "Controller Languages"
        C_User["C Controller<br/>Direct C API usage"]
        CPP_User["C++ Controller<br/>OOP wrapper"]
        Java_User["Java Controller<br/>SWIG-generated"]
        Python_User["Python Controller<br/>SWIG-generated"]
        MATLAB_User["MATLAB Controller<br/>calllib-based"]
    end
    
    subgraph "Language Bindings Layer"
        CPP_API["C++ API<br/>Robot.hpp, Node.hpp<br/>Supervisor.hpp"]
        Java_Binding["Java Bindings<br/>controller.i (SWIG)<br/>JavaController.so"]
        Python_Binding["Python Bindings<br/>SWIG wrapper<br/>_controller.so"]
        MATLAB_Binding["MATLAB Bindings<br/>Generated .m files<br/>calllib calls"]
    end
    
    subgraph "Core C API Layer"
        C_API["C API<br/>robot.h, supervisor.h<br/>device headers"]
        C_Impl["C Implementation<br/>robot.c, supervisor.c<br/>device implementations"]
    end
    
    subgraph "Communication Layer"
        Messages["Message Protocol<br/>messages.h<br/>Binary protocol"]
        IPC["IPC Mechanism<br/>Pipes/Sockets"]
    end
    
    subgraph "Webots Core"
        WB_Core["Webots Simulation<br/>WbRobot, WbSupervisorUtilities<br/>Scene Graph"]
    end
    
    C_User --> C_API
    CPP_User --> CPP_API
    Java_User --> Java_Binding
    Python_User --> Python_Binding
    MATLAB_User --> MATLAB_Binding
    
    CPP_API --> C_API
    Java_Binding --> CPP_API
    Python_Binding --> CPP_API
    MATLAB_Binding --> C_API
    
    C_API --> C_Impl
    C_Impl --> Messages
    Messages --> IPC
    IPC --> WB_Core
```

**Sources:**
- [src/controller/c/supervisor.c:1-700]()
- [src/controller/cpp/Robot.cpp:1-50]()
- [src/controller/java/controller.i:1-100]()
- [src/controller/matlab/mgenerate.py:1-50]()

---

## C API Foundation

The C API provides the foundational layer for all Webots controller functionality. It implements direct communication with the Webots simulation core through a message-based protocol.

### C API Structure

| Component | Header File | Implementation | Purpose |
|-----------|-------------|----------------|---------|
| Robot Core | `robot.h` | `robot.c` | Basic robot control, time step, devices |
| Supervisor | `supervisor.h` | `supervisor.c` | Scene manipulation, node/field access |
| Node Types | `nodes.h` | N/A | Node type enumerations |
| Contact Points | `contact_point.h` | N/A | Contact point structures |
| Types | `types.h` | N/A | Common type definitions |

### C API Communication Flow

```mermaid
sequenceDiagram
    participant Controller as "C Controller<br/>user code"
    participant API as "C API Functions<br/>supervisor.c"
    participant Request as "Request Builder<br/>robot_private.h"
    participant Protocol as "Message Protocol<br/>messages.h"
    participant IPC as "IPC Channel<br/>pipe/socket"
    participant Core as "Webots Core<br/>WbSupervisorUtilities"
    
    Controller->>API: wb_supervisor_node_get_from_def("ROBOT")
    API->>Request: Build request structure
    Request->>Protocol: Encode C_SUPERVISOR_NODE_GET_FROM_DEF
    Protocol->>IPC: Write binary message
    IPC->>Core: Deliver message
    Core->>Core: Process request<br/>handleMessage()
    Core->>IPC: Write response with node_id
    IPC->>Protocol: Read binary response
    Protocol->>API: Decode node reference
    API->>API: Cache WbNodeStruct in node_list
    API-->>Controller: Return WbNodeRef
```

The C API maintains internal caches of nodes and fields to minimize IPC overhead:

- **Node List**: Static linked list `node_list` stores `WbNodeStruct` for accessed nodes [src/controller/c/supervisor.c:129]()
- **Field List**: Static linked list `field_list` stores `WbFieldStruct` for accessed fields [src/controller/c/supervisor.c:92]()
- **Lookup Functions**: `find_node_by_id()`, `find_field_by_name()` provide fast cached access [src/controller/c/supervisor.c:222-241]()

**Sources:**
- [include/controller/c/webots/supervisor.h:1-226]()
- [include/controller/c/webots/robot.h:1-130]()
- [src/controller/c/supervisor.c:1-700]()
- [src/controller/c/messages.h:1-150]()

---

## C++ API Wrapper

The C++ API provides an object-oriented interface that wraps the C API, following modern C++ practices with RAII, exceptions, and STL integration.

### C++ Class Hierarchy

```mermaid
classDiagram
    class Robot {
        +step(int duration) int
        +getDevice(string name) Device*
        +getTime() double
        +getBasicTimeStep() int
        +batterySensorEnable(int period)
        +keyboardEnable(int period)
    }
    
    class Supervisor {
        +getRoot() Node*
        +getSelf() Node*
        +getFromDef(string def) Node*
        +getFromId(int id) Node*
        +simulationQuit(int status)
        +worldLoad(string file)
        +setLabel(int id, string text)
    }
    
    class Node {
        +getId() int
        +getType() Type
        +getDef() string
        +getField(string name) Field*
        +getPosition() double*
        +getOrientation() double*
        +remove()
    }
    
    class Field {
        +getName() string
        +getType() Type
        +getCount() int
        +getSFBool() bool
        +getMFInt32(int index) int
        +setSFFloat(double value)
    }
    
    class Device {
        +getName() string
        +getModel() string
    }
    
    Robot <|-- Supervisor
    Robot o-- Device
    Supervisor o-- Node
    Node o-- Field
```

### C++ to C API Bridging

The C++ wrapper uses the `WB_ALLOW_MIXING_C_AND_CPP_API` macro to directly call C functions while maintaining clean OOP interfaces:

```cpp
// Example from src/controller/cpp/Node.cpp
void Node::remove() {
  wb_supervisor_node_remove(nodeRef);  // Direct C API call
}

int Node::getId() const {
  return wb_supervisor_node_get_id(nodeRef);
}
```

**Key Implementation Patterns:**

1. **Reference Mapping**: Static map maintains C++ object instances for WbNodeRef pointers [src/controller/cpp/Node.cpp:25-38]()
2. **Lazy Initialization**: Objects created on-demand and cached [src/controller/cpp/Robot.cpp:100-150]()
3. **String Conversion**: STL strings convert to C strings at API boundary [src/controller/cpp/Node.cpp:60-80]()
4. **Array Wrapping**: C arrays returned as const pointers with documented sizes [include/controller/cpp/webots/Node.hpp:146-149]()

**Sources:**
- [include/controller/cpp/webots/Robot.hpp:1-130]()
- [include/controller/cpp/webots/Supervisor.hpp:1-65]()
- [include/controller/cpp/webots/Node.hpp:1-194]()
- [src/controller/cpp/Robot.cpp:1-300]()
- [src/controller/cpp/Node.cpp:1-200]()

---

## SWIG-Based Bindings (Java, Python)

Java and Python bindings are generated using SWIG (Simplified Wrapper and Interface Generator), which automatically creates language-specific wrappers around the C++ API.

### SWIG Binding Generation Flow

```mermaid
graph LR
    subgraph "Source Files"
        CPP_Headers["C++ Headers<br/>Robot.hpp<br/>Node.hpp<br/>Field.hpp"]
        SWIG_Interface["SWIG Interface<br/>controller.i"]
    end
    
    subgraph "SWIG Processing"
        SWIG_Tool["SWIG Compiler<br/>swig -java/-python"]
        TypeMaps["TypeMaps<br/>Custom conversions<br/>arrays, strings"]
    end
    
    subgraph "Generated Code"
        Wrapper_CPP["Wrapper C++<br/>controller_wrap.cxx"]
        Lang_Classes["Language Classes<br/>Robot.java/Robot.py<br/>Node.java/Node.py"]
    end
    
    subgraph "Native Library"
        Shared_Lib["Shared Library<br/>JavaController.so<br/>_controller.so"]
    end
    
    CPP_Headers --> SWIG_Tool
    SWIG_Interface --> SWIG_Tool
    TypeMaps --> SWIG_Tool
    SWIG_Tool --> Wrapper_CPP
    SWIG_Tool --> Lang_Classes
    Wrapper_CPP --> Shared_Lib
    Lang_Classes -.calls.-> Shared_Lib
```

### Java-Specific SWIG Configuration

The Java bindings require custom typemaps to handle array conversions and method name adjustments:

**Array Type Mappings** [src/controller/java/controller.i:76-91]():
- Determines output array size based on method name (e.g., `getSFVec2f` → 2 elements)
- Special handling for `getOrientation()` (9 elements), `getPose()` (16 elements)
- Color arrays sized dynamically based on `number_of_colors` field

**Recognition Object Handling** [src/controller/java/controller.i:238-268]():
- Private wrapper method `getRecognitionObjectsPrivate()` 
- Public method `getRecognitionObjects()` returns array: `CameraRecognitionObject[]`
- Index-based access via `getRecognitionObject(int index)`

**Image Data Conversion** [src/controller/java/controller.i:248-260]():
- C++ `unsigned char*` converted to Java `int[]` for BGRA pixels
- Custom accessor methods: `imageGetRed()`, `imageGetGreen()`, `imageGetBlue()`, `imageGetGray()`

### Python Binding Specifics

While the detailed Python SWIG interface isn't shown in the provided files, Python bindings follow similar patterns:
- Method name conversion (snake_case in Python, camelCase in C++)
- NumPy array integration for image/sensor data
- Pythonic property accessors

**Sources:**
- [src/controller/java/controller.i:1-700]()
- [docs/reference/changelog-r2021.md:122-127]()

---

## MATLAB Bindings

MATLAB bindings use a different approach from SWIG, relying on MATLAB's `calllib()` function to directly call C API functions from generated .m wrapper files.

### MATLAB Binding Generation

```mermaid
graph TB
    subgraph "Generation Script"
        Script["mgenerate.py<br/>Python script"]
        FuncList["Function List<br/>Parsed from headers"]
    end
    
    subgraph "Generated .m Files"
        RobotM["wb_robot_*.m<br/>Robot functions"]
        SupervisorM["wb_supervisor_*.m<br/>Supervisor functions"]
        DeviceM["wb_*_*.m<br/>Device functions"]
        ConstM["WB_NODE_*.m<br/>Constants"]
    end
    
    subgraph "MATLAB Runtime"
        Controller["MATLAB Controller<br/>user .m file"]
        Calllib["calllib('libController')<br/>Native library call"]
        LibController["libController<br/>C API shared library"]
    end
    
    Script --> FuncList
    FuncList --> RobotM
    FuncList --> SupervisorM
    FuncList --> DeviceM
    FuncList --> ConstM
    
    Controller --> RobotM
    Controller --> SupervisorM
    RobotM --> Calllib
    SupervisorM --> Calllib
    Calllib --> LibController
```

### Generation Script Architecture

The `mgenerate.py` script [src/controller/matlab/mgenerate.py:31-88]() generates wrapper files with this pattern:

```matlab
function result = wb_accelerometer_enable(tag, sampling_period)
% Usage: wb_accelerometer_enable(tag, sampling_period)
% Matlab API for Webots
% Online documentation is available <a href="...">here</a>

result = calllib('libController', 'wb_accelerometer_enable', tag, sampling_period);
```

**Generator Class Methods** [src/controller/matlab/mgenerate.py:45-78]():
- `gen(type, line, doc_page)`: Generates function wrapper with documentation link
- `gen_const(name, value)`: Generates constant value functions
- `gen_consts_from_list(list)`: Batch generates enumeration constants

**Function Classification:**
- **PROC** (Procedure): No return value, calls C function directly
- **FUNC** (Function): Returns result from C function

**Generated File Tracking** [lib/controller/matlab/.gitignore:1-300]():
- `.gitignore` file lists all generated .m files
- Updated when running with `-update` flag
- Enables clean separation of generated vs. hand-written code

### MATLAB-Specific Considerations

**Array Handling:**
- MATLAB returns arrays natively; no need for `*_get_lookup_table_size()` functions [tests/sources/test_matlab_functions.py:48-49]()
- Multi-dimensional camera images exposed as MATLAB arrays [tests/sources/test_matlab_functions.py:43-44]()

**Special Functions Skipped** [tests/sources/test_matlab_functions.py:49-59]():
- Image pixel accessors (`wb_camera_image_get_*`) - MATLAB array indexing used instead
- String utilities (`wbu_string_*`) - MATLAB string functions used
- Internal functions (`wb_robot_mutex_*`, remote control APIs)

**Sources:**
- [src/controller/matlab/mgenerate.py:1-500]()
- [lib/controller/matlab/.gitignore:1-300]()
- [tests/sources/test_matlab_functions.py:1-99]()

---

## Message Protocol and Communication

All language bindings ultimately communicate with the Webots core through a binary message protocol defined in `messages.h`.

### Message Type Categories

```mermaid
graph TB
    subgraph "Device Messages"
        Configure["C_CONFIGURE<br/>Device initialization"]
        SamplingPeriod["C_SET_SAMPLING_PERIOD<br/>Enable sensors"]
        DeviceData["Device-specific<br/>Motor commands, sensor reads"]
    end
    
    subgraph "Robot Messages"
        RobotQuit["C_ROBOT_QUIT<br/>Controller termination"]
        RobotTime["C_ROBOT_TIME<br/>Simulation time"]
        RobotData["C_ROBOT_DATA<br/>Battery, keyboard, mouse"]
    end
    
    subgraph "Supervisor Messages"
        NodeGet["C_SUPERVISOR_NODE_GET_*<br/>FROM_DEF, FROM_ID"]
        FieldGet["C_SUPERVISOR_FIELD_GET_*<br/>Field queries"]
        FieldSet["C_SUPERVISOR_FIELD_SET_VALUE<br/>Scene modifications"]
        NodeOps["C_SUPERVISOR_NODE_*<br/>REMOVE, EXPORT_STRING"]
    end
    
    subgraph "Simulation Control"
        SimQuit["C_SUPERVISOR_SIMULATION_QUIT<br/>Exit simulation"]
        SimReset["C_SUPERVISOR_SIMULATION_RESET<br/>Reset world"]
        SimMode["C_SUPERVISOR_SIMULATION_CHANGE_MODE<br/>PAUSE/REALTIME/FAST"]
    end
    
    subgraph "World Manipulation"
        WorldLoad["C_SUPERVISOR_LOAD_WORLD<br/>Load world file"]
        MovieStart["C_SUPERVISOR_START_MOVIE<br/>Recording"]
        Label["C_SUPERVISOR_SET_LABEL<br/>Overlay text"]
    end
```

### Message Flow Example: Getting a Node

**Controller to Webots** [src/controller/c/supervisor.c:636-643]():
```c
// Request
C_SUPERVISOR_NODE_GET_FROM_DEF
  - string: def_name
  - int32: proto_id
```

**Webots to Controller** [src/webots/nodes/utils/WbSupervisorUtilities.cpp:596-700]():
```cpp
// Response
- int32: node_unique_id
- int32: node_type
- string: model_name
- string: def_name
- int32: parent_id
- bool: is_proto
```

**Message Encoding Functions** [src/controller/c/supervisor.c:609-650]():
- `request_write_uchar()`: Write message type byte
- `request_write_string()`: Write null-terminated string
- `request_write_int32()`: Write 32-bit integer
- Binary protocol ensures cross-platform compatibility

### Request/Response State Management

The C API maintains request state to correlate responses with requests [src/controller/c/supervisor.c:479-565]():

| State Variable | Purpose | Reset Timing |
|----------------|---------|--------------|
| `node_id` | Requested node by ID | After response received |
| `node_def_name` | Requested node by DEF | After response received |
| `requested_field_name` | Field lookup by name | After response received |
| `field_requests_list_head` | Pending field operations | After `wb_robot_step()` |
| `sent_field_get_request` | Awaiting field value | After response received |

**Sources:**
- [src/controller/c/messages.h:1-250]()
- [src/controller/c/supervisor.c:596-900]()
- [src/webots/nodes/utils/WbSupervisorUtilities.cpp:596-1200]()

---

## API Generation and Maintenance

The multi-language binding system includes automated generation and testing to ensure consistency across languages.

### Generated File Management

```mermaid
graph TB
    subgraph "Source of Truth"
        C_Headers["C API Headers<br/>supervisor.h, robot.h<br/>device headers"]
        CPP_Headers["C++ API Headers<br/>Robot.hpp, Node.hpp"]
    end
    
    subgraph "Generation Tools"
        SWIG["SWIG<br/>Java/Python generation"]
        MGen["mgenerate.py<br/>MATLAB generation"]
    end
    
    subgraph "Version Control"
        GitIgnore["lib/controller/matlab/<br/>.gitignore"]
        TestSuite["tests/sources/<br/>test_matlab_functions.py"]
    end
    
    subgraph "Generated Artifacts"
        JavaClasses["Java classes<br/>Robot.java, Node.java"]
        PythonModules["Python modules<br/>controller.py"]
        MatlabFunctions["MATLAB functions<br/>wb_*.m files"]
    end
    
    C_Headers --> SWIG
    CPP_Headers --> SWIG
    C_Headers --> MGen
    
    SWIG --> JavaClasses
    SWIG --> PythonModules
    MGen --> MatlabFunctions
    MGen --> GitIgnore
    
    TestSuite --> C_Headers
    TestSuite -.validates.-> MatlabFunctions
```

### MATLAB Function Test Suite

The test suite validates MATLAB binding completeness by comparing generated functions against C API headers [tests/sources/test_matlab_functions.py:30-95]():

**Test Process:**
1. Use `grep` to extract all `wb_*` function names from C headers
2. Filter out skipped patterns (internal functions, macros, experimental APIs)
3. Verify corresponding .m file exists for each required function
4. Report any missing MATLAB wrappers

**Skipped Function Patterns** [tests/sources/test_matlab_functions.py:38-67]():
- Header guards (`.*_H`)
- Lookup table size functions (MATLAB has native array sizing)
- Remote control plugin (`wbr_.*`)
- String utilities (`wbu_string_.*`)
- Internal robot functions (`wb_robot_mutex_*`)

### Updating MATLAB Bindings

To regenerate MATLAB bindings after C API changes:

```bash
cd $WEBOTS_HOME/src/controller/matlab
python mgenerate.py -update
```

This updates both the generated .m files and the `.gitignore` list [src/controller/matlab/mgenerate.py:83-88]().

### Cross-Language API Consistency

The binding system ensures API consistency through:

1. **Common Function Signatures**: All languages expose same functionality with adapted naming conventions
2. **Type Mapping**: Consistent conversion of C types to language-native types
3. **Documentation Links**: Generated docs reference same online documentation URLs
4. **Deprecation Tracking**: Deprecated C functions marked in all language bindings

**Changelog Example** [docs/reference/changelog-r2021.md:215]():
```
Deprecated all the device getter methods in Python. 
They are replaced by a new Robot.getDevice method 
which is closer to the C API.
```

**Sources:**
- [tests/sources/test_matlab_functions.py:1-99]()
- [src/controller/matlab/mgenerate.py:1-500]()
- [lib/controller/matlab/.gitignore:1-300]()
- [docs/reference/changelog-r2021.md:79-227]()

---

## Platform-Specific Considerations

### Linux Environment Setup

The launcher script `webots-linux.sh` configures the environment for controller execution [src/webots/launcher/webots-linux.sh:71-76]():

```bash
export LD_LIBRARY_PATH="$webots_home/lib/webots":$LD_LIBRARY_PATH
export QT_QPA_PLATFORM="xcb"
```

This ensures controller processes can find:
- `libController.so` (C API shared library)
- `libJavaController.so` (Java JNI bindings)
- `_controller.so` (Python bindings)

### MATLAB Library Path

MATLAB controllers use `calllib()` which requires the controller library to be in the system library path or explicitly loaded with `loadlibrary()`.

**Sources:**
- [src/webots/launcher/webots-linux.sh:1-112]()

---

# Page: ROS Integration

# ROS Integration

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

</details>



This page describes how to integrate the Robot Operating System (ROS) with Webots. ROS is a widely used middleware framework for robotics that provides libraries and tools for creating complex robot behavior. Webots' ROS integration allows simulated robots to be controlled using ROS, enabling developers to test their ROS-based control systems in a simulated environment before deploying to physical robots.

## Architecture Overview

Webots integrates with ROS through its controller API. The integration allows Webots controllers to function as ROS nodes that can publish sensor data from the simulation and subscribe to actuator commands.

```mermaid
graph TD
    subgraph "Webots Simulation"
        WB["Webots Simulation Core"]
        Robot["Robot Node<br>controller: <extern>"]
        Sensors["Sensor Devices<br>(Camera, Lidar, etc.)"]
        Actuators["Actuator Devices<br>(Motors, LEDs, etc.)"]
    end
    
    subgraph "ROS Ecosystem"
        ROSController["ROS Controller<br>(wb_robot_step)"]
        ROSNodes["Other ROS Nodes<br>(Navigation, Perception, etc.)"]
        ROSTopics["ROS Topics<br>(sensor_msgs, geometry_msgs, etc.)"]
    end
    
    WB --> Robot
    Robot --> Sensors
    Robot --> Actuators
    Sensors --"Sensor Data"--> ROSController
    ROSController --"Motor Commands"--> Actuators
    ROSController <--"Publishing/Subscribing"--> ROSTopics
    ROSNodes <--"Publishing/Subscribing"--> ROSTopics
```

In recent versions of Webots (R2020b and later), the ROS integration uses "extern controllers" rather than embedding the ROS libraries directly. This separation provides better flexibility and maintainability. As of Webots R2022b, these extern controllers can connect remotely over TCP, allowing the ROS system to run on a different machine than Webots.

Sources: [docs/reference/changelog-r2020.md:75-76](), [docs/reference/changelog-r2022.md:15-19]()

## Configuration

### Setting Up ROS with Webots

To use ROS with Webots, you need:

1. A compatible version of ROS installed on your system
2. The Webots-ROS interface package installed in your ROS workspace
3. A properly configured ROS controller for your Webots robot

To configure a robot to use an extern controller (such as a ROS controller):

1. Set the robot's `controller` field to `<extern>` in the scene tree
2. Ensure the robot's `synchronization` field is set to `TRUE` if you want Webots to wait for the controller at each step

**Note:** As of Webots R2020b Revision 1, the built-in `ros` controller has been removed on macOS, and users are recommended to use the custom Python ROS controller instead.

Sources: [docs/reference/robot.md:29-36](), [docs/reference/changelog-r2020.md:26]()

### Robot Configuration for ROS

When setting up a robot for ROS control, these fields in the [Robot](robot.md) node are particularly important:

| Field | Value | Description |
|-------|-------|-------------|
| `controller` | `<extern>` | Enables the robot to be controlled by an external ROS controller |
| `synchronization` | `TRUE` | Makes Webots wait for the ROS controller at each simulation step |
| `controllerArgs` | `["--node-name", "robot_name"]` | Optional arguments passed to the ROS controller |

Sources: [docs/reference/robot.md:33-37](), [docs/reference/robot.md:54-56](), [docs/reference/changelog-r2020.md:222]()

## ROS Integration Approaches

There are multiple approaches to integrating ROS with Webots:

1. **Custom Python ROS Controller**: The recommended approach, especially on macOS
2. **Sample ROS Simulations**: Such as `ros_python` and `universal_robots_ros`, which provide templates for ROS integration
3. **External ROS Controllers**: Controllers that communicate with Webots through the extern controller interface, which can run on the same machine or remotely over TCP

Sources: [docs/reference/changelog-r2020.md:75-76](), [docs/reference/changelog-r2020.md:26]()

## Message Passing in ROS Integration

```mermaid
sequenceDiagram
    participant Webots as "Webots Simulation"
    participant Controller as "ROS Controller"
    participant Topics as "ROS Topics"
    participant Nodes as "External ROS Nodes"
    
    Webots->>Controller: Send sensor data
    Controller->>Topics: Publish to topics<br>(camera/image, etc.)
    Topics->>Nodes: Sensor data received
    Nodes->>Topics: Publish commands
    Topics->>Controller: Subscribe to command topics
    Controller->>Webots: Send actuator commands
```

### ROS Topics

Webots publishes sensor data to standard ROS topics, including:

- `camera/image`: Camera image data
- `camera/recognition_objects`: Object recognition data when using the Recognition node
- Motor force and torque feedback

Controller commands can be sent to the simulated robot through appropriate ROS topics. The ROS controller handles the translation between ROS topics/services and Webots API calls.

Sources: [docs/reference/changelog-r2020.md:24-25](), [docs/reference/changelog-r2020.md:126]()

## Command Line Arguments for ROS Controllers

ROS controllers in Webots can accept command-line arguments to customize their behavior. For example, the ROS controller for Universal Robots UR3e, UR5e, and UR10e accepts a `--node-name` argument for multi-robot simulations.

These arguments can be specified in the robot's `controllerArgs` field in the scene tree.

Sources: [docs/reference/changelog-r2020.md:89](), [docs/reference/robot.md:38-46]()

## Remote Extern Controllers

As of Webots R2022b, extern controllers (including ROS controllers) can connect remotely over TCP. This allows the ROS system to run on a different machine than Webots, which can be useful for distributing computational load or when using ROS on a platform that isn't directly supported by Webots.

You can configure allowed IP addresses for remote controllers in the Webots preferences.

Sources: [docs/reference/changelog-r2022.md:15-19](), [src/webots/gui/WbPreferencesDialog.cpp:125-128]()

## Troubleshooting Common Issues

Some issues to be aware of:

- In versions prior to R2020b, there were issues with identity matrix to quaternion conversion in the ROS API
- Header stamps of topics published by the ROS controller had issues before R2020b
- The `camera/recognition_objects` ROS topic might not be published if there are no subscribers to `camera/image` in older versions

Sources: [docs/reference/changelog-r2020.md:23](), [docs/reference/changelog-r2020.md:24](), [docs/reference/changelog-r2020.md:25]()

## Example ROS Integrations

Webots includes example ROS integrations:

- `ros_python`: A Python-based ROS integration example
- `universal_robots_ros`: ROS integration for Universal Robots UR3e, UR5e, and UR10e

These examples demonstrate how to create ROS controllers for Webots simulations and can serve as starting points for your own ROS-based projects.

Sources: [docs/reference/changelog-r2020.md:75](), [docs/reference/changelog-r2020.md:89]()

## ROS and Python

For Python-based ROS controllers, Webots supports various Python versions. The ROS integration works with Python 3.x, and as of Webots R2022b, Python 3.10 is supported.

Sources: [docs/reference/changelog-r2022.md:30]()

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)

</details>



The Graphical User Interface (GUI) provides the primary means for users to interact with Webots simulations. This document details the architecture of the GUI, its main components, and the mechanisms for user interaction. For information on the web-based interface, see [Web Interface and Streaming](#5).

## Overview

The Webots GUI is built using the Qt framework and is centered around the `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp](). It integrates various components such as the 3D simulation view, scene tree, text editor, and console, providing a comprehensive environment for simulation development and analysis.

The GUI's core responsibilities include:
*   Displaying the 3D simulation environment.
*   Allowing users to manipulate the scene graph.
*   Providing tools for editing world files and robot controllers.
*   Managing simulation state and playback.
*   Handling user input through menus, toolbars, and direct 3D interaction.

## GUI System Architecture

The GUI system is structured around a main window (`WbMainWindow`) that orchestrates various dockable widgets and a central simulation view. User actions are managed centrally, ensuring consistent behavior across different interaction points.

```mermaid
graph TD
    subgraph "WbGuiApplication (Main Entry Point)"
        WbGuiApp[WbGuiApplication<br/>src/webots/gui/WbGuiApplication.cpp]
    end

    subgraph "WbMainWindow (Main Window - Cluster 6)"
        WbMainWin[WbMainWindow<br/>src/webots/gui/WbMainWindow.cpp]
        MenuBar[Menu Bar]
        MainToolbar[Main Toolbar]
        CentralWidget[Central Widget<br/>WbSimulationView]
        TextEditorDock[Text Editor Dock<br/>WbBuildEditor]
        ConsoleDock[Console Dock<br/>WbConsole]
    end

    subgraph "WbSimulationView (Central Simulation View)"
        WbSimView[WbSimulationView<br/>src/webots/gui/WbSimulationView.cpp]
        WbView3D[3D View<br/>WbView3D<br/>src/webots/gui/WbView3D.cpp]
        WbSceneTree[Scene Tree<br/>WbSceneTree<br/>src/webots/scene_tree/WbSceneTree.cpp]
    end

    subgraph "Action Management"
        WbActionMgr[WbActionManager<br/>src/webots/user_commands/WbActionManager.cpp]
        WbContextMenuGen[WbContextMenuGenerator<br/>src/webots/user_commands/WbContextMenuGenerator.cpp]
    end

    subgraph "State & Persistence"
        WbSimState[WbSimulationState<br/>src/webots/core/WbSimulationState.cpp]
        WbPerspective[WbPerspective<br/>src/webots/app/WbPerspective.cpp]
    end

    WbGuiApp --> WbMainWin
    WbMainWin --> MenuBar
    WbMainWin --> MainToolbar
    WbMainWin --> CentralWidget
    WbMainWin --> TextEditorDock
    WbMainWin --> ConsoleDock

    CentralWidget --> WbSimView
    WbSimView --> WbView3D
    WbSimView --> WbSceneTree

    MenuBar --> WbActionMgr
    MainToolbar --> WbActionMgr
    WbView3D --> WbActionMgr
    WbSceneTree --> WbActionMgr
    WbContextMenuGen --> WbActionMgr

    WbSimView --> WbSimState
    WbMainWin --> WbPerspective
    WbSimView --> WbPerspective
    WbSceneTree --> WbPerspective
```
Title: "GUI System Component Diagram"
Sources:
*   [src/webots/gui/WbMainWindow.cpp]()
*   [src/webots/gui/WbSimulationView.cpp]()
*   [src/webots/gui/WbView3D.cpp]()
*   [src/webots/scene_tree/WbSceneTree.cpp]()
*   [src/webots/user_commands/WbActionManager.cpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.cpp]()
*   [src/webots/core/WbSimulationState.cpp]()
*   [src/webots/app/WbPerspective.cpp]()
*   [src/webots/gui/WbGuiApplication.cpp]()

## Main Window and Components

The `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp]() serves as the top-level window for the Webots application. It manages the layout and interaction of various sub-components.

### `WbMainWindow`

The `WbMainWindow` class [src/webots/gui/WbMainWindow.cpp:15-219]() initializes the main application window, including the menu bar, toolbars, and dockable widgets. It connects signals from core application components, such as `WbApplication` and `WbSimulationState`, to update the GUI based on simulation events.

Key functionalities include:
*   **Initialization**: Sets up the main window, status bar, and applies styling [src/webots/gui/WbMainWindow.cpp:125-135]().
*   **Event Handling**: Connects to `WbApplication` signals for world loading, simulation state changes, and log messages [src/webots/gui/WbMainWindow.cpp:140-166]().
*   **Component Creation**: Calls `createMainTools()` [src/webots/gui/WbMainWindow.cpp:168]() and `createMenus()` [src/webots/gui/WbMainWindow.cpp:169]() to populate the window.
*   **Fullscreen Management**: Provides methods to toggle and manage fullscreen mode, including displaying relevant shortcuts [src/webots/gui/WbMainWindow.cpp:239-367]().
*   **Dock Widget Management**: Tracks and manages dockable widgets, allowing for maximization and minimization [src/webots/gui/WbMainWindow.cpp:369-373]().

### `WbSimulationView`

The `WbSimulationView` class [src/webots/gui/WbSimulationView.cpp]() is the central widget of `WbMainWindow`. It integrates the 3D view (`WbView3D`) and the scene tree (`WbSceneTree`) into a single, manageable component.

Key functionalities include:
*   **Layout Management**: Uses a `QSplitter` to arrange the `WbSceneTree` and `WbView3D`, allowing users to resize them dynamically [src/webots/gui/WbSimulationView.cpp:93-101]().
*   **Toolbar Creation**: Creates a dedicated toolbar for simulation controls, viewpoint actions, and rendering options [src/webots/gui/WbSimulationView.cpp:170-278]().
*   **Simulation Control**: Provides actions for pausing, stepping, and running the simulation at different speeds [src/webots/gui/WbSimulationView.cpp:305-309]().
*   **Screenshot and Video Recording**: Manages actions for taking screenshots and recording simulation videos [src/webots/gui/WbSimulationView.cpp:321-327]().
*   **Sound Control**: Includes a slider and actions for controlling simulation sound volume and muting [src/webots/gui/WbSimulationView.cpp:264-276]().

### `WbSceneTree`

The `WbSceneTree` class [src/webots/scene_tree/WbSceneTree.cpp]() displays the hierarchical structure of the simulation world, allowing users to select and manipulate nodes. It is a specialized `QTreeView` that integrates with the `WbFieldEditor` for property editing.

Key functionalities include:
*   **Node Visualization**: Presents the `WbNode` hierarchy in a tree-like structure.
*   **Selection Management**: Handles selection of nodes and emits signals for `WbView3D` to update its display.
*   **Context Menus**: Generates context-sensitive menus for nodes, providing actions like adding, deleting, or editing properties [src/webots/scene_tree/WbTreeView.cpp:123-130]().
*   **Field Editing**: Integrates `WbFieldEditor` to allow direct modification of node properties.

### `WbTextEditor`

The `WbTextEditor` class [src/webots/editor/WbTextEditor.cpp]() provides a multi-tab text editing environment for world files, robot controllers, and other source files. It supports syntax highlighting, code completion, and build actions.

Key functionalities include:
*   **Multi-tab Interface**: Manages multiple `WbTextBuffer` instances, each representing an open file.
*   **Syntax Highlighting**: Uses `WbSyntaxHighlighter` for language-specific syntax highlighting [src/webots/editor/WbTextBuffer.cpp:79]().
*   **Build Actions**: Provides actions for building and cleaning robot controllers [src/webots/editor/WbTextEditor.hpp:142-144]().
*   **File Operations**: Supports standard file operations like new, open, save, and revert [src/webots/editor/WbTextEditor.hpp:136-141]().

### `WbConsole`

The `WbConsole` class provides an output area for simulation messages, controller output, and system logs. It supports filtering and different log levels.

Sources:
*   [src/webots/gui/WbMainWindow.cpp]()
*   [src/webots/gui/WbSimulationView.cpp]()
*   [src/webots/scene_tree/WbSceneTree.cpp]()
*   [src/webots/editor/WbTextEditor.cpp]()
*   [src/webots/editor/WbTextBuffer.cpp]()
*   [src/webots/editor/WbTextBuffer.hpp]()
*   [src/webots/editor/WbTextEditor.hpp]()
*   [src/webots/scene_tree/WbTreeView.cpp]()

## Action Management System

The GUI utilizes a centralized action management system to ensure consistency and enable/disable actions based on the current application state.

### `WbActionManager`

The `WbActionManager` class [src/webots/user_commands/WbActionManager.cpp]() is a singleton that creates and stores all `QAction` objects used throughout the Webots GUI. It provides a unified interface for accessing and managing actions, ensuring that menu items, toolbar buttons, and context menu entries trigger the same underlying logic.

Key functionalities include:
*   **Action Registry**: Populates a hash map with `QAction` objects for various commands (e.g., `OPEN_WORLD`, `PAUSE`, `CUT`) [src/webots/user_commands/WbActionManager.cpp:71-444]().
*   **State Management**: Connects actions to slots that update their enabled/disabled state based on the simulation mode or focused widget [src/webots/user_commands/WbActionManager.cpp:48-49]().
*   **Focus Tracking**: Keeps track of the currently focused widget to enable context-specific actions (e.g., text editing actions when a text editor is focused) [src/webots/user_commands/WbActionManager.hpp:41-42]().

### `WbContextMenuGenerator`

The `WbContextMenuGenerator` namespace [src/webots/user_commands/WbContextMenuGenerator.cpp]() is responsible for dynamically generating context menus based on the selected node in the scene tree or the object clicked in the 3D view. It leverages `WbActionManager` to populate menus with relevant actions.

Key functionalities include:
*   **Context-Sensitive Menus**: Generates menus with actions appropriate for the `WbNode` or `WbField` under the mouse cursor [src/webots/user_commands/WbContextMenuGenerator.cpp:72-144]().
*   **Action Enabling**: Enables or disables specific action categories (e.g., robot actions, PROTO actions) based on the type of selected node [src/webots/user_commands/WbContextMenuGenerator.cpp:34-45]().

Sources:
*   [src/webots/user_commands/WbActionManager.cpp]()
*   [src/webots/user_commands/WbActionManager.hpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.cpp]()
*   [src/webots/user_commands/WbContextMenuGenerator.hpp]()
*   [src/webots/core/WbAction.hpp]()

## 3D View and Interaction

The 3D view (`WbView3D`) is the primary visual component of the GUI, displaying the simulation world and allowing direct manipulation of objects.

### `WbView3D`

The `WbView3D` class [src/webots/gui/WbView3D.cpp]() is a `QOpenGLWidget` that renders the 3D simulation scene using the WREN rendering engine. It handles user input for camera control, object selection, and manipulation.

Key functionalities include:
*   **Rendering**: Manages the WREN rendering context (`WbWrenRenderingContext`) to draw the 3D scene [src/webots/gui/WbView3D.cpp:132-133]().
*   **Camera Control**: Implements various camera behaviors, including viewpoint following (tracking, mounted, pan and tilt) and restoration [src/webots/gui/WbView3D.cpp:147-150]().
*   **Projection Modes**: Supports both perspective and orthographic projection modes [src/webots/gui/WbView3D.cpp:153-156]().
*   **Rendering Modes**: Allows switching between plain and wireframe rendering [src/webots/gui/WbView3D.cpp:157-158]().
*   **Optional Renderings**: Provides options to visualize various debugging aids like coordinate systems, bounding objects, contact points, and sensor frustums [src/webots/gui/WbView3D.cpp:167-189]().
*   **User Interaction**: Processes mouse and keyboard events for object picking, dragging (translation, rotation, scaling), and applying forces/torques [src/webots/gui/WbView3D.cpp:105-113]().
*   **Virtual Reality Headset Support**: Integrates with VR headsets for immersive viewing [src/webots/gui/WbView3D.cpp:191-215]().

### Interaction Flow

User interaction in the 3D view involves a sequence of events that are processed to determine the intended action.

```mermaid
sequenceDiagram
    participant User
    participant WbView3D[WbView3D<br/>src/webots/gui/WbView3D.cpp]
    participant WbPicker[WbWrenPicker]
    participant WbSelection[WbSelection]
    participant WbDragEvent[WbAbstractDragEvent]
    participant WbNodeOps[WbNodeOperations]
    participant WbSimState[WbSimulationState<br/>src/webots/core/WbSimulationState.cpp]

    User->>WbView3D: MousePressEvent(event)
    WbView3D->>WbPicker: pick(event.pos())
    WbPicker-->>WbView3D: pickedObject (WbMatter/WbSolid)
    alt Object picked
        WbView3D->>WbSelection: setSelectedNode(pickedObject)
        WbView3D->>WbView3D: Determine drag type (translate, rotate, scale, force, torque)
        WbView3D->>WbDragEvent: Create appropriate WbDragEvent (e.g., WbDragSolidEvent)
        loop Dragging
            User->>WbView3D: MouseMoveEvent(event)
            WbView3D->>WbDragEvent: update(event)
            WbDragEvent->>WbNodeOps: applyTransform/Force/Torque
            WbNodeOps->>WbSimState: setModified()
            WbSimState->>WbView3D: refresh()
        end
        User->>WbView3D: MouseReleaseEvent(event)
        WbView3D->>WbDragEvent: finalize()
        WbView3D->>WbView3D: cleanupEvents()
    else No object picked
        WbView3D->>WbDragEvent: Create WbDragViewpointEvent
        loop Camera movement
            User->>WbView3D: MouseMoveEvent(event)
            WbView3D->>WbDragEvent: update(event)
            WbDragEvent->>WbView3D: updateViewpoint()
            WbView3D->>WbSimState: refresh()
        end
        User->>WbView3D: MouseReleaseEvent(event)
        WbView3D->>WbView3D: cleanupEvents()
    end
    User->>WbView3D: MouseDoubleClickEvent(event)
    WbView3D->>WbView3D: selectNode(event) / openFieldEditor()
    User->>WbView3D: KeyPressEvent(event)
    WbView3D->>WbActionManager: triggerAction(key_shortcut)
```
Title: "3D View User Interaction Flow"
Sources:
*   [src/webots/gui/WbView3D.cpp:105-113]()
*   [src/webots/gui/WbView3D.hpp:33-41]()
*   [src/webots/core/WbSimulationState.cpp]()

## Robot Windows

Webots provides a mechanism for robots to display custom graphical interfaces, known as "robot windows." These are typically HTML-based and allow for rich, interactive displays specific to a robot's functionality.

Robot windows are managed by the `WbRobotWindow` class, which is instantiated for each robot that defines a `window` field in its PROTO definition. These windows can display sensor data, control actuators, or provide other robot-specific visualizations.

The `WbPerspective` class [src/webots/app/WbPerspective.cpp]() stores the names of nodes that have active robot windows, allowing their state to be persisted across simulation sessions [src/webots/app/WbPerspective.cpp:126-129]().

Sources:
*   [src/webots/app/WbPerspective.cpp]()
*   `WbRobotWindow` (not explicitly listed in provided files, but implied by context)

## State Persistence

The GUI's layout and various settings are persisted using the `WbPerspective` class [src/webots/app/WbPerspective.cpp](). This allows users to save and restore their preferred workspace configuration for each world file.

### `WbPerspective`

The `WbPerspective` class [src/webots/app/WbPerspective.cpp]() manages the saving and loading of GUI-related settings for a specific world file. These settings are stored in a `.wbproj` file alongside the `.wbt` world file.

Key functionalities include:
*   **State Storage**: Stores the main window's dock/toolbar state (`mState`), minimized state (`mMinimizedState`), and the simulation view's splitter state (`mSimulationViewState`, `mSceneTreeState`) [src/webots/app/WbPerspective.hpp:47-65]().
*   **User Interaction Settings**: Persists the enabled/disabled state of various user interaction options (e.g., `DISABLE_SELECTION`, `LOCK_VIEWPOINT`) [src/webots/app/WbPerspective.hpp:104-110]().
*   **Rendering Settings**: Saves the current projection mode (`mProjectionMode`) and rendering mode (`mRenderingMode`) [src/webots/app/WbPerspective.hpp:113-116]().
*   **File Management**: Handles reading from and writing to the `.wbproj` file [src/webots/app/WbPerspective.cpp:228-296]().
*   **Backward Compatibility**: Includes logic to handle older `.wbproj` file formats [src/webots/app/WbPerspective.cpp:53-54]().

Sources:
*   [src/webots/app/WbPerspective.cpp]()
*   [src/webots/app/WbPerspective.hpp]()

---

# Page: Main Window and Components

# Main Window and Scene View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)

</details>



The Main Window and Scene View are the primary user interface components of Webots. This document explains the structure, functionality, and interaction of these components, which serve as the central interface for creating, visualizing, and interacting with robotic simulations.

For details about robot windows (robot-specific UI panels), see [Robot Windows](#4.2).

## Overview of the Main Window

The Webots Main Window is the primary container for all user interface elements in the application. It provides access to the simulation environment, scene tree, file operations, and various tools for interaction with the simulation.

```mermaid
flowchart TD
    subgraph "WbMainWindow"
        MB["MenuBar"]
        TB["ToolBar"]
        SV["SimulationView"]
        TE["TextEditor (Build Editor)"]
        CON["Consoles"]
        STATUS["StatusBar"]
    end

    SV --> V3D["View3D\n(3D Scene Rendering)"]
    SV --> ST["SceneTree\n(Hierarchical Scene View)"]
    
    MB --- MENUS["File, Edit, View,\nSimulation, Build,\nTools, Help"]
```

The Main Window serves as a container for various interface components, with the SimulationView as its central element. The SimulationView combines the 3D visualization (View3D) and the hierarchical scene representation (SceneTree).

Sources: [src/webots/gui/WbMainWindow.cpp:109-175](). [src/webots/gui/WbMainWindow.cpp:375-409]()

## Main Window Components

### Menu Bar

The Main Window features a comprehensive menu system providing access to all Webots functionality:

| Menu | Key Functions |
|------|--------------|
| File | Open/save worlds, control video recording, import/export |
| Edit | Copy/paste, find, undo/redo |
| View | Camera controls, rendering options, optional renderings |
| Simulation | Run, pause, step, speed controls |
| Build | Compile controllers, create JARs, cross-compile |
| Tools | Scene tree, console, preferences |
| Overlays | Toggle camera, range finder, and display overlays |
| Help | Documentation, version information, guided tour |

Each menu is constructed in dedicated methods (e.g., `createFileMenu()`, `createViewMenu()`) and populated with actions managed by the `WbActionManager` singleton.

Sources: [src/webots/gui/WbMainWindow.cpp:411-953](). [src/webots/user_commands/WbActionManager.cpp:66-1104]()

### Toolbars

The Main Window provides toolbars for quick access to common functions:

```mermaid
flowchart LR
    TB["Main Toolbar"]
    TB --- SCT["Show/Hide SceneTree"]
    TB --- ADD["Add New Node"]
    TB --- CAM["Camera Controls"]
    TB --- FILE["File Operations"]
    TB --- SIM["Simulation Controls"]
    TB --- REC["Recording Tools"]
    TB --- SND["Sound Controls"]
```

The toolbar provides quick access to common functions including scene tree visibility, file operations, simulation controls, and media recording tools.

Sources: [src/webots/gui/WbSimulationView.cpp:170-279]()

### Status Bar

The status bar displays informational messages about the current state of the application, warnings, and errors. Messages are displayed with different colors depending on their level (info, warning, error).

Sources: [src/webots/gui/WbMainWindow.cpp:125-128](). [src/webots/gui/WbMainWindow.cpp:151-152]()

## Simulation View

The Simulation View combines the 3D View and Scene Tree in a splittable panel, serving as the main interface for interacting with the simulation world.

```mermaid
flowchart TD
    subgraph "WbSimulationView"
        V3D["View3D\n(3D Scene)"]
        ST["SceneTree\n(Hierarchy View)"]
        TB["SimulationView Toolbar"]
        SPLIT["Splitter"]
    end
    
    TB --> PLAY["Play Controls"]
    TB --> RENDER["Rendering Toggle"]
    TB --> RECORD["Recording Controls"]
    
    SPLIT --- V3D
    SPLIT --- ST
```

The Simulation View uses a QSplitter to allow users to adjust the ratio between the 3D View and Scene Tree. The toolbar provides simulation control, rendering toggles, and recording functions.

Sources: [src/webots/gui/WbSimulationView.cpp:60-176](). [src/webots/gui/WbSimulationView.cpp:377-452]()

## 3D View

The 3D View (implemented by the `WbView3D` class) is responsible for rendering the simulation scene using the WREN rendering engine. It handles user interactions, camera controls, and various rendering modes.

```mermaid
flowchart TD
    V3D["WbView3D"]
    V3D --> WREN["WREN Rendering Engine"]
    V3D --> CAMERA["Camera & Viewport"]
    V3D --> EVENTS["Input Event Handling"]
    V3D --> RENDER["Rendering Options"]
    
    RENDER --> PROJECTION["Projection Modes\n(Perspective/Orthographic)"]
    RENDER --> OPTIONAL["Optional Renderings\n(Bounding Boxes, Axes, etc.)"]
    
    EVENTS --> MOUSE["Mouse Interaction\n(Selection, Movement)"]
    EVENTS --> KB["Keyboard Shortcuts"]
```

The 3D View provides visualization of the robotics simulation, allowing users to navigate and interact with the 3D scene. It supports various rendering options, projection modes, and user interaction techniques.

Sources: [src/webots/gui/WbView3D.cpp:95-228](). [src/webots/gui/WbView3D.cpp:501-629]()

### Camera Controls and Navigation

The 3D View supports different camera control mechanisms:

- **Rotation**: Click and drag with the left mouse button
- **Translation**: Click and drag with the right mouse button (or middle button)
- **Zoom**: Mouse wheel or right-click + left-click drag
- **Follow modes**: Various options to follow objects (tracking, mounted, pan-and-tilt)
- **Predefined views**: Top, bottom, left, right, front, back

The view can be configured with perspective or orthographic projection.

Sources: [src/webots/gui/WbView3D.cpp:356-421](). [src/webots/gui/WbView3D.cpp:232-246]()

### Optional Rendering Features

The 3D View provides numerous optional rendering features that can be toggled:

| Feature | Description |
|---------|-------------|
| Coordinate System | Displays world coordinate axes |
| Bounding Objects | Shows collision geometry |
| Contact Points | Visualizes physics contact points |
| Camera Frustums | Shows camera field of view |
| Range Finder Frustums | Displays range finder sensors' field of view |
| Lidar Rays | Shows lidar sensor rays |
| Distance/Light Sensor Rays | Visualizes sensor rays |
| Center of Mass/Buoyancy | Shows physical properties of selected objects |
| Joint Axes | Displays joint rotation axes |

These features are toggled using the View menu or keyboard shortcuts and help with debugging and visualizing sensor functionality.

Sources: [src/webots/gui/WbView3D.cpp:682-705](). [src/webots/user_commands/WbActionManager.cpp:253-418]()

## Scene Tree

The Scene Tree provides a hierarchical view of all nodes in the simulation world, allowing users to inspect and modify the scene structure and node properties.

```mermaid
flowchart TD
    SC["WbSceneTree"]
    SC --> TV["WbTreeView\n(Hierarchy Display)"]
    SC --> FE["Field Editor\n(Property Editor)"]
    SC --> SFE["Source File Editor"]
    
    TV --> CONT["Context Menu"]
    
    CONT --> ADD["Add Node"]
    CONT --> DEL["Delete Node"]
    CONT --> TRANS["Transform Node"]
    CONT --> EXP["Export"]
    CONT --> HELP["Help"]
```

The Scene Tree allows users to:
- View the hierarchical structure of the simulation world
- Add, delete, and modify nodes
- Edit node properties
- Access node documentation
- Transform nodes from one type to another

Objects selected in the Scene Tree are highlighted in the 3D View, and vice versa, providing synchronized interaction between the two components.

Sources: [src/webots/scene_tree/WbSceneTree.hpp:46-124](). [src/webots/scene_tree/WbTreeView.cpp:53-76]()

## Interaction Between Components

The Main Window, 3D View, and Scene Tree interact closely through a set of signals and slots, creating a cohesive user experience.

```mermaid
sequenceDiagram
    participant MW as WbMainWindow
    participant SV as WbSimulationView
    participant V3D as WbView3D
    participant ST as WbSceneTree
    
    MW->>SV: setWorld(world)
    SV->>V3D: setWorld(world)
    SV->>ST: setWorld(world)
    
    V3D-->>ST: onSelectionChanged(selection)
    ST-->>V3D: selectPose(pose)
    
    MW->>SV: loadWorld(filename)
    SV->>V3D: prepareWorldLoading()
    SV->>ST: prepareWorldLoading()
```

Key interactions include:
1. Selection synchronization between 3D View and Scene Tree
2. World loading/reloading that updates all components
3. UI state persistence through the WbPerspective system
4. Action handling through the WbActionManager

Sources: [src/webots/gui/WbMainWindow.cpp:86-88](). [src/webots/gui/WbView3D.cpp:247-296]()

## Full-screen Mode

The Main Window supports a full-screen mode that hides most UI elements (menu bar, status bar, Scene Tree) to provide maximum space for the 3D View. This is particularly useful for presentations, video recording, or when maximum visualization space is needed.

Full-screen mode can be toggled via the View menu, keyboard shortcut (Ctrl+Shift+F), or programmatically. When recording videos, full-screen mode is often activated automatically.

Sources: [src/webots/gui/WbMainWindow.cpp:243-367](). [src/webots/gui/WbMainWindow.cpp:589-606]()

## State Persistence

The Main Window and Simulation View state is persisted through the WbPerspective system, which saves and restores:

- Window size and position
- Dock widget visibility and sizes
- Splitter positions
- Optional rendering settings
- Camera position and orientation
- Recently opened files

This allows users to maintain their preferred workspace layout between sessions.

Sources: [src/webots/app/WbPerspective.cpp:227-287](). [src/webots/gui/WbMainWindow.cpp:57-58]()

## Context Menus

Both the 3D View and Scene Tree provide context menus for quick access to commonly used operations:

```mermaid
flowchart TD
    CM["Context Menus"]
    CM --> TRCM["Scene Tree Context Menu"]
    CM --> V3DCM["3D View Context Menu"]
    
    TRCM --> NODE["Node Operations\n(Add, Delete, Copy, Paste)"]
    TRCM --> FIELD["Field Operations\n(Edit, Reset)"]
    TRCM --> TRANS["Transform Operations"]
    TRCM --> DOC["Documentation Access"]
    
    V3DCM --> SEL["Selection Operations"]
    V3DCM --> VIEW["View Operations\n(Align, Move to)"]
    V3DCM --> FORCE["Physics Operations\n(Apply Force/Torque)"]
    V3DCM --> ROBOT["Robot Operations\n(Edit Controller, Show Window)"]
```

Context menus are generated by the WbContextMenuGenerator namespace, which customizes the menu based on the selected object and current state.

Sources: [src/webots/user_commands/WbContextMenuGenerator.cpp:72-133](). [src/webots/gui/WbView3D.cpp:1618-1629]()

## Conclusion

The Main Window and Scene View provide the primary interface for interacting with Webots simulations. The Main Window serves as a container for all UI components, while the Simulation View combines the 3D View for visualizing the simulation and the Scene Tree for accessing and modifying the scene hierarchy. These components work together to create a comprehensive environment for designing, testing, and analyzing robotic simulations.

---

# Page: Action Management System

# Action Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)

</details>



## Purpose and Scope

The Action Management System provides a centralized registry and coordination mechanism for all user-triggered actions in Webots. It ensures consistent behavior across menus, toolbars, keyboard shortcuts, and context menus, while managing action state (enabled/disabled) based on application context.

This system handles UI-level action coordination. For information about world modification operations, see the Scene Graph and Node System ([2.1](#2.1)). For simulation control, see Core Simulation Engine ([2](#2)).

---

## Architecture Overview

The Action Management System follows a centralized command pattern where all user actions flow through a single registry. The system bridges user interactions (menus, toolbars, shortcuts) with backend handlers across different subsystems.

```mermaid
graph TB
    subgraph "User Interaction Points"
        MenuBar["Menu Bar<br/>(File, Edit, View, etc.)"]
        Toolbar["Toolbars<br/>(Main, Simulation)"]
        ContextMenu["Context Menus<br/>(Scene Tree, 3D View)"]
        Shortcuts["Keyboard Shortcuts"]
    end
    
    subgraph "Action Management Core"
        ActionManager["WbActionManager<br/>(Singleton)"]
        ActionEnum["WbAction::WbActionKind<br/>(Enum of all actions)"]
        Actions["QAction Objects<br/>(QHash storage)"]
    end
    
    subgraph "Context Menu Generation"
        MenuGen["WbContextMenuGenerator"]
        MenuState["Action State Flags<br/>(enable/disable logic)"]
    end
    
    subgraph "Command Handlers"
        WorldHandler["World Operations<br/>(WbNodeOperations)"]
        TextHandler["Text Editor<br/>(WbTextBuffer)"]
        ViewHandler["3D View<br/>(WbView3D)"]
        ConsoleHandler["Console<br/>(WbConsole)"]
    end
    
    subgraph "State Management"
        FocusObj["Focus Object<br/>(current widget)"]
        SimState["Simulation State<br/>(enabled/paused)"]
    end
    
    MenuBar --> ActionManager
    Toolbar --> ActionManager
    ContextMenu --> MenuGen
    Shortcuts --> ActionManager
    
    MenuGen --> ActionManager
    MenuGen --> MenuState
    
    ActionManager --> ActionEnum
    ActionManager --> Actions
    ActionManager --> FocusObj
    
    ActionManager -->|signals| WorldHandler
    ActionManager -->|signals| TextHandler
    ActionManager -->|signals| ViewHandler
    ActionManager -->|signals| ConsoleHandler
    
    SimState --> ActionManager
    
    style ActionManager fill:#ff6b6b
    style MenuGen fill:#4ecdc4
    style Actions fill:#ffe66d
```

**Sources:** [src/webots/user_commands/WbActionManager.cpp:1-77](), [src/webots/user_commands/WbActionManager.hpp:1-79](), [src/webots/gui/WbMainWindow.cpp:167-178]()

---

## Core Components

### WbActionManager

`WbActionManager` is a singleton class that creates, stores, and coordinates all user actions in Webots.

**Key Responsibilities:**
- **Action Registry**: Maintains a `QHash<WbActionKind, QAction*>` mapping enum values to Qt action objects
- **Action Population**: Creates all actions with icons, shortcuts, and tooltips during initialization
- **State Management**: Enables/disables actions based on application state
- **Signal Routing**: Emits category-specific signals for command handling
- **Focus Tracking**: Maintains current focus object for context-sensitive actions

```mermaid
graph LR
    subgraph "WbActionManager Singleton"
        Instance["instance()<br/>static WbActionManager*"]
        ActionStore["mActions<br/>QHash&lt;WbActionKind, QAction*&gt;"]
        FocusObj["mFocusObject<br/>QObject*"]
        
        PopulateActions["populateActions()"]
        ConnectActions["connectActions()"]
        GetAction["action(WbActionKind)<br/>returns QAction*"]
        SetEnabled["setEnabled(kind, bool)"]
        EnableTextEdit["enableTextEditActions(bool)"]
        
        UpdateSignal["updateEnabled()<br/>slot"]
        DispatchSignal["dispatchUserCommand()<br/>slot"]
    end
    
    subgraph "Emitted Signals"
        WorldEdit["userWorldEditCommandReceived(WbActionKind)"]
        TextEdit["userTextEditCommandReceived(WbActionKind)"]
        ConsoleEdit["userConsoleEditCommandReceived(WbActionKind)"]
        DocEdit["userDocumentationEditCommandReceived(WbActionKind)"]
        TransformReq["transformRequested(QString)"]
    end
    
    Instance --> ActionStore
    Instance --> FocusObj
    PopulateActions --> ActionStore
    GetAction --> ActionStore
    
    DispatchSignal --> WorldEdit
    DispatchSignal --> TextEdit
    DispatchSignal --> ConsoleEdit
    DispatchSignal --> DocEdit
    DispatchSignal --> TransformReq
    
    style Instance fill:#ff6b6b
    style ActionStore fill:#ffe66d
```

**Sources:** [src/webots/user_commands/WbActionManager.cpp:33-52](), [src/webots/user_commands/WbActionManager.hpp:29-76]()

### Action Enumeration

The `WbAction::WbActionKind` enum defines all available actions, organized into logical categories:

| Category | Example Actions | Count |
|----------|----------------|-------|
| **World/Simulation** | `OPEN_WORLD`, `SAVE_WORLD`, `RELOAD_WORLD`, `RESET_SIMULATION` | ~15 |
| **Simulation Control** | `PAUSE`, `STEP`, `REAL_TIME`, `FAST`, `RENDERING` | ~6 |
| **Optional Rendering** | `COORDINATE_SYSTEM`, `BOUNDING_OBJECT`, `CONTACT_POINTS` | ~20 |
| **Projection/Rendering** | `PERSPECTIVE_PROJECTION`, `ORTHOGRAPHIC_PROJECTION`, `PLAIN_RENDERING` | ~8 |
| **User Interaction Locks** | `LOCK_VIEWPOINT`, `DISABLE_SELECTION`, `DISABLE_OBJECT_MOVE` | ~6 |
| **Text Editing** | `CUT`, `COPY`, `PASTE`, `UNDO`, `REDO`, `FIND`, `REPLACE` | ~13 |
| **Viewpoint** | `FOLLOW_NONE`, `FOLLOW_TRACKING`, `RESTORE_VIEWPOINT` | ~13 |
| **Node Operations** | `ADD_NEW`, `DEL`, `RESET_VALUE`, `EDIT_FIELD` | ~4 |
| **PROTO Operations** | `EDIT_PROTO_SOURCE`, `CONVERT_TO_BASE_NODES` | ~5 |
| **Console** | `CLEAR_CONSOLE`, `NEW_CONSOLE` | ~2 |
| **Total** | | ~150 |

**Sources:** [src/webots/core/WbAction.hpp:24-150]()

### Context Menu Generation

`WbContextMenuGenerator` creates dynamic context menus based on selection state and available actions.

```mermaid
graph TB
    subgraph "Context Menu Generation Flow"
        TriggerPoint["Context Menu Requested<br/>(right-click)"]
        
        EnableFlags["Enable/Disable Flags"]
        NodeActions["gAreNodeActionsEnabled"]
        RobotActions["gAreRobotActionsEnabled"]
        ProtoActions["gAreProtoActionsEnabled"]
        ExternActions["gAreExternProtoActionsEnabled"]
        
        Generate["generateContextMenu()<br/>(position, selectedNode, parent)"]
        
        BasicActions["Add Basic Actions<br/>(Cut, Copy, Paste, Delete)"]
        ViewActions["Add View Actions<br/>(Move/Align Viewpoint)"]
        
        ConditionalRobot["if gAreRobotActionsEnabled<br/>Add Robot Actions"]
        ConditionalNode["if gAreNodeActionsEnabled<br/>Add Node Actions"]
        ConditionalProto["if gAreProtoActionsEnabled<br/>Add PROTO Actions"]
        
        GetActions["Get Actions from<br/>WbActionManager::instance()"]
        
        DisplayMenu["Display QMenu<br/>at cursor position"]
    end
    
    TriggerPoint --> EnableFlags
    EnableFlags --> NodeActions
    EnableFlags --> RobotActions
    EnableFlags --> ProtoActions
    EnableFlags --> ExternActions
    
    TriggerPoint --> Generate
    Generate --> BasicActions
    BasicActions --> ViewActions
    ViewActions --> ConditionalRobot
    ConditionalRobot --> ConditionalNode
    ConditionalNode --> ConditionalProto
    ConditionalProto --> GetActions
    GetActions --> DisplayMenu
    
    style Generate fill:#4ecdc4
    style GetActions fill:#ffe66d
```

**Sources:** [src/webots/user_commands/WbContextMenuGenerator.cpp:72-149](), [src/webots/user_commands/WbContextMenuGenerator.hpp:28-35]()

---

## Action Lifecycle

### Initialization

Actions are created during `WbActionManager` construction:

1. **Population**: `populateActions()` creates all `QAction` objects with properties
2. **Connection**: `connectActions()` links action signals to handler slots
3. **Storage**: Actions stored in `mActions` hash by enum key

```mermaid
sequenceDiagram
    participant App as Application Startup
    participant AM as WbActionManager
    participant QA as QAction Objects
    participant Handlers as Signal Handlers
    
    App->>AM: instance() (first call)
    AM->>AM: constructor()
    AM->>AM: populateActions()
    loop For each WbActionKind
        AM->>QA: new QAction(text, icon, shortcut)
        QA-->>AM: return action
        AM->>AM: mActions[kind] = action
    end
    
    AM->>AM: connectActions()
    loop For each action
        AM->>QA: connect(triggered, slot)
        QA->>Handlers: signal connection established
    end
    
    AM-->>App: WbActionManager ready
```

**Sources:** [src/webots/user_commands/WbActionManager.cpp:46-52](), [src/webots/user_commands/WbActionManager.cpp:66-1014]()

### Runtime State Management

Actions are dynamically enabled/disabled based on application state:

**State Change Triggers:**
- **Selection changes**: Enable/disable node-specific actions
- **Simulation mode**: Disable world editing during simulation
- **Focus changes**: Enable text editing actions only when text editor focused
- **World state**: Disable actions when no world loaded

```mermaid
graph TB
    subgraph "State Change Sources"
        Selection["WbSelection::instance()<br/>selectedNode changed"]
        SimState["WbSimulationState::instance()<br/>mode changed"]
        Focus["Widget Focus Events<br/>(focusInEvent)"]
        WorldLoad["World Load/Unload"]
    end
    
    subgraph "WbActionManager Response"
        UpdateSlot["updateEnabled() slot"]
        ResetState["resetApplicationActionsState()"]
        EnableText["enableTextEditActions()"]
        SetEnabled["setEnabled(kind, bool)"]
    end
    
    subgraph "Action State Updates"
        EnableAction["action->setEnabled(true)"]
        DisableAction["action->setEnabled(false)"]
        UpdateUI["UI reflects new state<br/>(grayed out menus/buttons)"]
    end
    
    Selection --> UpdateSlot
    SimState --> UpdateSlot
    Focus --> EnableText
    WorldLoad --> ResetState
    
    UpdateSlot --> SetEnabled
    ResetState --> SetEnabled
    EnableText --> SetEnabled
    
    SetEnabled --> EnableAction
    SetEnabled --> DisableAction
    EnableAction --> UpdateUI
    DisableAction --> UpdateUI
    
    style UpdateSlot fill:#4ecdc4
    style SetEnabled fill:#ffe66d
```

**Sources:** [src/webots/user_commands/WbActionManager.cpp:1016-1112](), [src/webots/gui/WbView3D.cpp:248-297]()

---

## Integration with GUI Components

### Menu Bar Integration

The main window creates menus using actions from `WbActionManager`:

**Example: Creating File Menu**
```
File Menu
├── Open World (OPEN_WORLD action)
├── Save World (SAVE_WORLD action)
├── Reload World (RELOAD_WORLD action)
├── Reset Simulation (RESET_SIMULATION action)
└── Take Screenshot (TAKE_SCREENSHOT action)
```

**Sources:** [src/webots/gui/WbMainWindow.cpp:411-524]()

### Toolbar Integration

Toolbars add action widgets directly:

```mermaid
graph LR
    subgraph "WbSimulationView Toolbar"
        ToolBar["QToolBar"]
        
        OpenBtn["Open Button<br/>OPEN_WORLD"]
        SaveBtn["Save Button<br/>SAVE_WORLD"]
        ReloadBtn["Reload Button<br/>RELOAD_WORLD"]
        ResetBtn["Reset Button<br/>RESET_SIMULATION"]
        
        PauseBtn["Pause Button<br/>PAUSE"]
        StepBtn["Step Button<br/>STEP"]
        RealTimeBtn["Real-time Button<br/>REAL_TIME"]
        FastBtn["Fast Button<br/>FAST"]
        
        RenderBtn["Rendering Button<br/>RENDERING"]
        ScreenBtn["Screenshot Button<br/>TAKE_SCREENSHOT"]
    end
    
    subgraph "WbActionManager"
        ActionMgr["instance()->action(kind)"]
    end
    
    ActionMgr -->|returns QAction*| OpenBtn
    ActionMgr -->|returns QAction*| SaveBtn
    ActionMgr -->|returns QAction*| ReloadBtn
    ActionMgr -->|returns QAction*| ResetBtn
    ActionMgr -->|returns QAction*| PauseBtn
    ActionMgr -->|returns QAction*| StepBtn
    ActionMgr -->|returns QAction*| RealTimeBtn
    ActionMgr -->|returns QAction*| FastBtn
    ActionMgr -->|returns QAction*| RenderBtn
    ActionMgr -->|returns QAction*| ScreenBtn
    
    ToolBar --> OpenBtn
    ToolBar --> SaveBtn
    ToolBar --> ReloadBtn
    ToolBar --> ResetBtn
    ToolBar --> PauseBtn
    ToolBar --> StepBtn
    ToolBar --> RealTimeBtn
    ToolBar --> FastBtn
    ToolBar --> RenderBtn
    ToolBar --> ScreenBtn
```

**Sources:** [src/webots/gui/WbSimulationView.cpp:169-278]()

### Scene Tree Integration

The scene tree handles commands via signal connections:

```mermaid
sequenceDiagram
    participant User as User Action
    participant AM as WbActionManager
    participant ST as WbSceneTree
    participant NO as WbNodeOperations
    
    User->>AM: Trigger CUT action
    AM->>AM: dispatchUserCommand()
    AM->>AM: Check mFocusObject
    alt Focus is WbTreeView
        AM->>ST: emit userWorldEditCommandReceived(CUT)
        ST->>ST: handleUserCommand(CUT)
        ST->>NO: cutNode()
        NO->>NO: Execute cut operation
    else Focus is WbTextBuffer
        AM->>ST: emit userTextEditCommandReceived(CUT)
        Note over ST: Route to text editor
    end
```

**Sources:** [src/webots/scene_tree/WbSceneTree.cpp:1-100](), [src/webots/user_commands/WbActionManager.cpp:1114-1177]()

### 3D View Integration

`WbView3D` connects actions in its constructor:

**Rendering Actions:**
- `ORTHOGRAPHIC_PROJECTION` / `PERSPECTIVE_PROJECTION` → projection mode
- `PLAIN_RENDERING` / `WIREFRAME_RENDERING` → polygon mode
- `COORDINATE_SYSTEM`, `BOUNDING_OBJECT`, etc. → optional rendering flags

**Viewpoint Actions:**
- `FOLLOW_NONE`, `FOLLOW_TRACKING`, etc. → camera follow modes
- `RESTORE_VIEWPOINT` → reset camera position

**Sources:** [src/webots/gui/WbView3D.cpp:135-230]()

---

## Focus Management System

The focus management system determines which widget handles keyboard shortcuts and commands.

### Focus Object Tracking

```mermaid
graph TB
    subgraph "Widget Focus Events"
        TreeFocus["WbTreeView::focusInEvent()"]
        TextFocus["WbTextBuffer::focusInEvent()"]
        ViewFocus["WbView3D::focusInEvent()"]
        ConsoleFocus["WbConsole::focusInEvent()"]
    end
    
    subgraph "WbActionManager State"
        FocusObj["mFocusObject<br/>QObject* (current)"]
        SetFocus["setFocusObject(widget)"]
        GetFocus["focusObject()"]
    end
    
    subgraph "Action Routing"
        CheckFocus["dispatchUserCommand()<br/>checks mFocusObject"]
        RouteWorld["emit userWorldEditCommandReceived"]
        RouteText["emit userTextEditCommandReceived"]
        RouteConsole["emit userConsoleEditCommandReceived"]
    end
    
    TreeFocus -->|calls| SetFocus
    TextFocus -->|calls| SetFocus
    ViewFocus -->|calls| SetFocus
    ConsoleFocus -->|calls| SetFocus
    
    SetFocus --> FocusObj
    CheckFocus --> GetFocus
    GetFocus --> FocusObj
    
    CheckFocus -->|if WbTreeView| RouteWorld
    CheckFocus -->|if WbTextBuffer| RouteText
    CheckFocus -->|if WbConsole| RouteConsole
    
    style FocusObj fill:#ff6b6b
    style CheckFocus fill:#4ecdc4
```

**Focus-Dependent Action Behavior:**

| Focus Widget | CUT/COPY/PASTE Behavior | DELETE Behavior | UNDO/REDO Behavior |
|--------------|------------------------|-----------------|-------------------|
| `WbTreeView` | Node operations | Delete selected node | World operation history |
| `WbTextBuffer` | Text clipboard | Delete selected text | Text editing history |
| `WbConsole` | Console text | N/A | Console history |
| `WbView3D` | Disabled | Delete selected object | World operation history |

**Sources:** [src/webots/user_commands/WbActionManager.cpp:1114-1177](), [src/webots/gui/WbView3D.cpp:312-321](), [src/webots/editor/WbTextBuffer.cpp:77-250]()

---

## Signal Routing Architecture

The Action Manager uses Qt signals to route commands to appropriate handlers, maintaining loose coupling between UI and business logic.

```mermaid
graph TB
    subgraph "WbActionManager Signals"
        WorldSig["userWorldEditCommandReceived<br/>(WbActionKind)"]
        TextSig["userTextEditCommandReceived<br/>(WbActionKind)"]
        ConsoleSig["userConsoleEditCommandReceived<br/>(WbActionKind)"]
        DocSig["userDocumentationEditCommandReceived<br/>(WbActionKind)"]
        TransformSig["transformRequested<br/>(QString modelName)"]
    end
    
    subgraph "Scene Tree Handlers"
        STHandler["WbSceneTree::handleUserCommand()"]
        STDel["del()"]
        STCut["cut()"]
        STCopy["copy()"]
        STPaste["paste()"]
        STTransform["transform()"]
    end
    
    subgraph "Text Editor Handlers"
        TEHandler["WbTextBuffer handles directly<br/>(through QAction::triggered)"]
        TECut["cut()"]
        TECopy["copy()"]
        TEPaste["paste()"]
        TEUndo["undo()"]
        TERedo["redo()"]
    end
    
    subgraph "Console Handlers"
        ConsoleHandler["WbConsole handles directly"]
        ConsoleClear["clear()"]
        ConsoleCopy["copy()"]
    end
    
    WorldSig --> STHandler
    STHandler -->|DEL| STDel
    STHandler -->|CUT| STCut
    STHandler -->|COPY| STCopy
    STHandler -->|PASTE| STPaste
    
    TransformSig --> STTransform
    
    TextSig --> TEHandler
    TEHandler --> TECut
    TEHandler --> TECopy
    TEHandler --> TEPaste
    TEHandler --> TEUndo
    TEHandler --> TERedo
    
    ConsoleSig --> ConsoleHandler
    ConsoleHandler --> ConsoleClear
    ConsoleHandler --> ConsoleCopy
    
    style WorldSig fill:#ff6b6b
    style TextSig fill:#4ecdc4
    style ConsoleSig fill:#ffe66d
```

**Signal Connection Examples:**

**Scene Tree Connection:**
```
WbActionManager::userWorldEditCommandReceived(WbActionKind)
    → WbSceneTree::handleUserCommand(WbActionKind)
```

**Transform Connection:**
```
WbActionManager::transformRequested(QString)
    → WbSceneTree::transform(QString)
```

**Sources:** [src/webots/user_commands/WbActionManager.hpp:49-54](), [src/webots/scene_tree/WbSceneTree.cpp:82-90]()

---

## Action State Helpers

### Silent Enable/Disable

`setActionEnabledSilently()` updates action state without triggering signals:

**Usage Pattern:**
- Toggle actions (checkable) need state updates during perspective loading
- Prevents recursive signal loops
- Used extensively in perspective restoration

**Sources:** [src/webots/user_commands/WbActionManager.cpp:1179-1186]()

### Platform-Specific Key Mapping

`mapControlKey()` returns platform-appropriate modifier key name:

| Platform | Return Value |
|----------|-------------|
| macOS | "⌘" (Command) |
| Linux/Windows | "Ctrl" |

Used in status tips and tooltips to show correct keyboard shortcuts.

**Sources:** [src/webots/user_commands/WbActionManager.cpp:58-64]()

---

## Rendering Button Management

The rendering button has special handling due to simulation state interaction:

```mermaid
graph TB
    subgraph "Rendering Button State Logic"
        RenderAction["RENDERING Action"]
        
        SimState["WbSimulationState<br/>isRendering()"]
        
        CheckState["WbActionManager::updateRenderingButton()"]
        
        EnableIcon["Set 'Rendering' icon"]
        DisableIcon["Set 'No Rendering' icon"]
        
        EnableText["setText('Disable Rendering')"]
        DisableText["setText('Enable Rendering')"]
        
        SetChecked["setChecked(isRendering)"]
    end
    
    SimState -->|isRendering=true| CheckState
    SimState -->|isRendering=false| CheckState
    
    CheckState -->|if rendering ON| EnableIcon
    CheckState -->|if rendering ON| DisableText
    CheckState -->|if rendering OFF| DisableIcon
    CheckState -->|if rendering OFF| EnableText
    
    CheckState --> SetChecked
    
    EnableIcon --> RenderAction
    DisableIcon --> RenderAction
    EnableText --> RenderAction
    DisableText --> RenderAction
    SetChecked --> RenderAction
```

**Sources:** [src/webots/user_commands/WbActionManager.cpp:1188-1199]()

---

## Perspective Persistence

The Action Management System integrates with `WbPerspective` to save/restore user interaction preferences:

**Saved Settings:**
- `LOCK_VIEWPOINT` state
- `DISABLE_SELECTION` state
- `DISABLE_3D_VIEW_CONTEXT_MENU` state
- `DISABLE_OBJECT_MOVE` state
- `DISABLE_FORCE_AND_TORQUE` state
- `DISABLE_RENDERING` state

These settings are stored in `.wbproj` files and restored when loading worlds.

**Sources:** [src/webots/app/WbPerspective.cpp:91-110](), [src/webots/app/WbPerspective.cpp:250-258]()

---

## Key Implementation Details

### Action Categories in Code

The action population logic groups actions by category during creation:

1. **World/Simulation Actions** ([line 66-203]())
2. **Optional Rendering Actions** ([line 254-418]())
3. **Projection/Rendering Mode Actions** ([line 205-252]())
4. **Application Actions** (Cut/Copy/Paste/Undo/Redo) ([line 420-511]())
5. **Text Editor Actions** ([line 513-664]())
6. **Viewpoint Actions** ([line 666-770]())
7. **Robot Actions** ([line 772-794]())
8. **Node/Field Actions** ([line 796-841]())
9. **PROTO Actions** ([line 843-892]())

**Sources:** [src/webots/user_commands/WbActionManager.cpp:66-1014]()

### Context Menu Dynamic Generation

Context menus are built dynamically based on:

1. **Global Flags**: Enable/disable entire action categories
2. **Selection Type**: Different actions for robots vs. regular nodes
3. **Node Properties**: PROTO vs. base nodes, USE nodes, etc.
4. **Simulation State**: Some actions disabled during simulation

**Sources:** [src/webots/user_commands/WbContextMenuGenerator.cpp:72-149]()

### Multi-Widget Coordination

The same action can appear in multiple UI locations simultaneously:

```
Example: UNDO action
├── Edit Menu → "Undo"
├── Toolbar → Undo button
├── Context Menu → "Undo"
├── Keyboard Shortcut → Ctrl+Z
└── All stay synchronized through single QAction object
```

This single-source-of-truth pattern ensures consistent state across all UI elements.

**Sources:** [src/webots/gui/WbMainWindow.cpp:526-549](), [src/webots/gui/WbSimulationView.cpp:281-331]()

---

# Page: 3D View and Interaction

# 3D View and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md](docs/automobile/cpp-java-and-python-wrappers-of-the-automobile-libraries.md)
- [docs/guide/controller-plugin.md](docs/guide/controller-plugin.md)
- [docs/guide/images/context_menu.png](docs/guide/images/context_menu.png)
- [docs/guide/images/fast-button.png](docs/guide/images/fast-button.png)
- [docs/guide/images/scene_tree.png](docs/guide/images/scene_tree.png)
- [docs/guide/the-user-interface.md](docs/guide/the-user-interface.md)
- [docs/reference/camera.md](docs/reference/camera.md)
- [docs/reference/changelog-r2020.md](docs/reference/changelog-r2020.md)
- [docs/reference/display.md](docs/reference/display.md)
- [docs/reference/images/recognition_segmentation_image.png](docs/reference/images/recognition_segmentation_image.png)
- [docs/reference/lidar.md](docs/reference/lidar.md)
- [docs/reference/rangefinder.md](docs/reference/rangefinder.md)
- [docs/reference/recognition.md](docs/reference/recognition.md)
- [docs/reference/robot.md](docs/reference/robot.md)
- [resources/icons/dark/edit_field_button.png](resources/icons/dark/edit_field_button.png)
- [resources/icons/dark/fast_button.png](resources/icons/dark/fast_button.png)
- [resources/icons/light/edit_field_button.png](resources/icons/light/edit_field_button.png)
- [resources/icons/light/fast_button.png](resources/icons/light/fast_button.png)
- [resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp](resources/projects/libraries/qt_utils/motion_editor/ListWidget.cpp)
- [resources/wren/shaders/encode_depth.frag](resources/wren/shaders/encode_depth.frag)
- [resources/wren/shaders/encode_depth.vert](resources/wren/shaders/encode_depth.vert)
- [src/webots/app/WbPerspective.cpp](src/webots/app/WbPerspective.cpp)
- [src/webots/app/WbPerspective.hpp](src/webots/app/WbPerspective.hpp)
- [src/webots/core/WbAction.hpp](src/webots/core/WbAction.hpp)
- [src/webots/core/WbSimulationState.cpp](src/webots/core/WbSimulationState.cpp)
- [src/webots/core/WbSimulationState.hpp](src/webots/core/WbSimulationState.hpp)
- [src/webots/editor/WbTextBuffer.cpp](src/webots/editor/WbTextBuffer.cpp)
- [src/webots/editor/WbTextBuffer.hpp](src/webots/editor/WbTextBuffer.hpp)
- [src/webots/editor/WbTextEditor.cpp](src/webots/editor/WbTextEditor.cpp)
- [src/webots/editor/WbTextEditor.hpp](src/webots/editor/WbTextEditor.hpp)
- [src/webots/gui/WbGuiApplication.cpp](src/webots/gui/WbGuiApplication.cpp)
- [src/webots/gui/WbGuiApplication.hpp](src/webots/gui/WbGuiApplication.hpp)
- [src/webots/gui/WbMainWindow.cpp](src/webots/gui/WbMainWindow.cpp)
- [src/webots/gui/WbSimulationView.cpp](src/webots/gui/WbSimulationView.cpp)
- [src/webots/gui/WbSimulationView.hpp](src/webots/gui/WbSimulationView.hpp)
- [src/webots/gui/WbView3D.cpp](src/webots/gui/WbView3D.cpp)
- [src/webots/gui/WbView3D.hpp](src/webots/gui/WbView3D.hpp)
- [src/webots/scene_tree/WbSceneTree.hpp](src/webots/scene_tree/WbSceneTree.hpp)
- [src/webots/scene_tree/WbTreeView.cpp](src/webots/scene_tree/WbTreeView.cpp)
- [src/webots/scene_tree/WbTreeView.hpp](src/webots/scene_tree/WbTreeView.hpp)
- [src/webots/user_commands/WbActionManager.cpp](src/webots/user_commands/WbActionManager.cpp)
- [src/webots/user_commands/WbActionManager.hpp](src/webots/user_commands/WbActionManager.hpp)
- [src/webots/user_commands/WbContextMenuGenerator.cpp](src/webots/user_commands/WbContextMenuGenerator.cpp)
- [src/webots/user_commands/WbContextMenuGenerator.hpp](src/webots/user_commands/WbContextMenuGenerator.hpp)
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



## Purpose and Scope

This document describes the 3D View component of Webots and how users interact with the simulation scene. The 3D View is the primary visualization window where the simulated world is rendered and where users can manipulate objects, control the camera viewpoint, and visualize optional debug information. For information about the Scene Tree (hierarchical world representation), see [4.1](#4.1). For Robot Windows, see [4.4](#4.4).

**Sources:** [src/webots/gui/WbView3D.cpp:1-231](), [docs/guide/the-user-interface.md:1-10]()

---

## System Architecture

The 3D View system is built around the `WbView3D` class, which inherits from `WbWrenWindow` and manages OpenGL rendering through the WREN rendering engine. It handles all user interactions with the 3D scene and coordinates with the simulation core to display the world state.

```mermaid
graph TB
    subgraph "GUI Layer"
        WbSimulationView["WbSimulationView<br/>Container widget"]
        WbView3D["WbView3D<br/>3D rendering window"]
    end
    
    subgraph "Interaction System"
        MouseEvents["Mouse Event Handlers<br/>mousePressEvent()<br/>mouseMoveEvent()<br/>mouseReleaseEvent()"]
        KeyEvents["Keyboard Event Handlers<br/>keyPressEvent()<br/>keyReleaseEvent()"]
        WbWrenPicker["WbWrenPicker<br/>Object picking"]
        ContextMenu["WbContextMenuGenerator<br/>Right-click menu"]
    end
    
    subgraph "Drag Events"
        WbDragTranslate["WbDragTranslateAlongAxisEvent<br/>Translation manipulation"]
        WbDragRotate["WbDragRotateAroundAxisEvent<br/>Rotation manipulation"]
        WbDragScale["WbDragScaleEvent<br/>Resize manipulation"]
        WbDragForce["WbDragForceEvent<br/>Apply physics forces"]
        WbDragTorque["WbDragTorqueEvent<br/>Apply physics torques"]
        WbDragKinematics["WbDragKinematicsEvent<br/>Move solids kinematically"]
    end
    
    subgraph "Rendering System"
        WbWrenRenderingContext["WbWrenRenderingContext<br/>WREN engine wrapper"]
        WbViewpoint["WbViewpoint<br/>Camera control"]
        OptionalRendering["Optional Renderings<br/>Coordinate systems<br/>Bounding objects<br/>Contact points"]
        WbTranslateRotateManipulator["WbTranslateRotateManipulator<br/>Visual handles"]
    end
    
    WbSimulationView --> WbView3D
    WbView3D --> MouseEvents
    WbView3D --> KeyEvents
    WbView3D --> WbWrenRenderingContext
    
    MouseEvents --> WbWrenPicker
    MouseEvents --> ContextMenu
    MouseEvents --> WbDragTranslate
    MouseEvents --> WbDragRotate
    MouseEvents --> WbDragScale
    MouseEvents --> WbDragForce
    MouseEvents --> WbDragTorque
    MouseEvents --> WbDragKinematics
    
    WbView3D --> WbViewpoint
    WbView3D --> OptionalRendering
    WbView3D --> WbTranslateRotateManipulator
    
    WbWrenRenderingContext --> OptionalRendering
```

**Sources:** [src/webots/gui/WbView3D.hpp:15-170](), [src/webots/gui/WbView3D.cpp:95-230](), [src/webots/gui/WbSimulationView.cpp:60-156]()

---

## Core Components

### WbView3D Class

`WbView3D` is the central class managing the 3D visualization window. It inherits from `WbWrenWindow` and handles:

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| **Rendering** | Main OpenGL rendering loop | `renderNow()`, `refresh()`, `initialize()` |
| **User Input** | Mouse and keyboard event processing | `mousePressEvent()`, `keyPressEvent()` |
| **Object Picking** | Ray-casting to select objects | `mPicker->pick()` |
| **Drag Operations** | Various manipulation modes | Multiple `WbDrag*Event` instances |
| **Optional Renderings** | Debug visualizations | `setShowCoordinateSystem()`, `setShowContactPoints()` |
| **Camera Control** | Viewpoint manipulation | `setProjectionMode()`, `followNone()` |

**Sources:** [src/webots/gui/WbView3D.hpp:53-170](), [src/webots/gui/WbView3D.cpp:95-130]()

### WREN Rendering Context

The `WbWrenRenderingContext` wraps the WREN rendering engine (Webots' custom OpenGL abstraction):

```mermaid
graph LR
    WbView3D["WbView3D"] --> WbWrenRenderingContext["WbWrenRenderingContext"]
    WbWrenRenderingContext --> WrViewport["WrViewport<br/>OpenGL viewport"]
    WbWrenRenderingContext --> WrCamera["WrCamera<br/>Projection settings"]
    WbWrenRenderingContext --> WrScene["WrScene<br/>Scene graph root"]
    WbWrenRenderingContext --> RenderingModes["Rendering Modes<br/>RM_PLAIN<br/>RM_WIREFRAME"]
```

**Sources:** [src/webots/gui/WbView3D.cpp:132-134](), [src/webots/gui/WbView3D.hpp:63]()

---

## Mouse and Keyboard Interaction

### Mouse Event Processing

The 3D View handles mouse events through a state machine that tracks mouse button states and performs different actions based on context:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Picking: Mouse Press
    Picking --> ContextMenu: Right Click
    Picking --> DragStart: Left/Middle Press
    DragStart --> Dragging: Mouse Move
    Dragging --> Dragging: Mouse Move
    Dragging --> Idle: Mouse Release
    ContextMenu --> Idle: Menu Closed
    Idle --> ViewpointRotation: Alt+Left Drag
    ViewpointRotation --> Idle: Release
```

Key mouse event handlers:

- **`mousePressEvent()`** [src/webots/gui/WbView3D.cpp:1564-1666](): Initiates picking, starts drag operations, or shows context menu
- **`mouseMoveEvent()`** [src/webots/gui/WbView3D.cpp:1668-1794](): Updates drag state or viewpoint manipulation
- **`mouseReleaseEvent()`** [src/webots/gui/WbView3D.cpp:1796-1935](): Finalizes drag operations and object selection

**Sources:** [src/webots/gui/WbView3D.cpp:1564-1935]()

### Object Picking

The `WbWrenPicker` class performs ray-casting to determine which object the user clicked:

```mermaid
sequenceDiagram
    participant User
    participant WbView3D
    participant WbWrenPicker
    participant WbMatter
    participant WbSelection
    
    User->>WbView3D: Click on 3D scene
    WbView3D->>WbWrenPicker: pick(x, y, forSelection)
    WbWrenPicker->>WbWrenPicker: Ray-cast through scene
    WbWrenPicker-->>WbView3D: WbMatter* (or NULL)
    WbView3D->>WbSelection: selectNode(matter)
    WbSelection-->>WbView3D: Selection updated
    WbView3D->>WbView3D: Update UI state
```

The picker supports two modes:
- **Selection mode**: Returns the WbMatter node at the click position
- **Controller picker mode**: For internal controller use

**Sources:** [src/webots/gui/WbView3D.cpp:2162-2169](), [src/webots/gui/WbView3D.cpp:1878-1928]()

### Keyboard Shortcuts

Keyboard events are processed in `keyPressEvent()` and `keyReleaseEvent()`. Key modifier states (Shift, Ctrl, Alt) affect drag behavior:

| Key/Modifier | Function | Implementation |
|--------------|----------|----------------|
| **Alt** | Viewpoint manipulation mode | [src/webots/gui/WbView3D.cpp:2081-2103]() |
| **Shift** | Constrain drag to single axis | [src/webots/gui/WbView3D.cpp:2081-2103]() |
| **Ctrl** | Alternative manipulation mode | [src/webots/gui/WbView3D.cpp:2081-2103]() |
| **ESC** | Exit fullscreen mode | [src/webots/gui/WbMainWindow.cpp:329-340]() |
| **Del** | Delete selected node | Connected to `WbAction::DEL` |

**Sources:** [src/webots/gui/WbView3D.cpp:2005-2103](), [src/webots/gui/WbView3D.cpp:2105-2152]()

---

## Object Manipulation System

### Drag Event Classes

Webots provides multiple drag event types for different manipulation modes. Each drag event class inherits from `WbAbstractDragEvent` and implements specific manipulation logic:

| Drag Event Class | Purpose | Activation Method |
|------------------|---------|-------------------|
| **WbDragTranslateAlongAxisEvent** | Move object along single axis | Left-click arrow handle |
| **WbDragRotateAroundAxisEvent** | Rotate around single axis | Left-click rotation arc |
| **WbDragRotateAroundWorldVerticalAxisEvent** | Rotate around world Y axis | Shift + drag |
| **WbDragScaleEvent** | Resize object dimensions | Click resize handle |
| **WbDragForceEvent** | Apply physics force | Alt + Shift + drag |
| **WbDragTorqueEvent** | Apply physics torque | Alt + Shift + Ctrl + drag |
| **WbDragKinematicsEvent** | Move solid kinematically | Alt + drag |
| **WbDragViewpointEvent** | Manipulate camera | Alt + drag (no selection) |
| **WbDragOverlayEvent** | Move overlay displays | Drag overlay icon |

**Sources:** [src/webots/gui/WbView3D.hpp:34-42](), [src/webots/gui/WbView3D.cpp:1564-1666]()

### Translation and Rotation Handles

When an object is selected, `WbTranslateRotateManipulator` displays visual handles for manipulation:

```mermaid
graph TB
    subgraph "Visual Handles"
        TranslateHandles["Translation Arrows<br/>X: Red arrow<br/>Y: Green arrow<br/>Z: Blue arrow"]
        RotateHandles["Rotation Arcs<br/>Around X, Y, Z axes"]
        ResizeHandles["Resize Handles<br/>For geometry nodes"]
    end
    
    subgraph "User Interaction"
        MouseHover["Mouse Hover"] --> HighlightHandle["Highlight Handle"]
        MouseClick["Mouse Click"] --> StartDrag["Start Drag Event"]
        MouseDrag["Mouse Drag"] --> UpdateTransform["Update Transform"]
        MouseRelease["Mouse Release"] --> ApplyChange["Apply to Scene Graph"]
    end
    
    WbTranslateRotateManipulator["WbTranslateRotateManipulator"] --> TranslateHandles
    WbTranslateRotateManipulator --> RotateHandles
    
    TranslateHandles --> MouseHover
    RotateHandles --> MouseHover
    ResizeHandles --> MouseHover
```

The manipulator handle size is updated based on camera distance to maintain consistent screen-space size:

**Sources:** [src/webots/gui/WbView3D.cpp:262](), [src/webots/gui/WbTranslateRotateManipulator.cpp]() (referenced)

### Drag Event Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant WbView3D
    participant DragEvent["WbDrag*Event"]
    participant WbNode["WbNode<br/>(Scene Graph)"]
    participant Undo["WbUndoStack"]
    
    User->>WbView3D: Mouse Press on Handle
    WbView3D->>DragEvent: Create drag event instance
    WbView3D->>DragEvent: start(event)
    
    loop While Dragging
        User->>WbView3D: Mouse Move
        WbView3D->>DragEvent: apply(event)
        DragEvent->>WbNode: updateTransform()
        WbNode-->>WbView3D: Node updated
        WbView3D->>WbView3D: renderLater()
    end
    
    User->>WbView3D: Mouse Release
    WbView3D->>DragEvent: stop()
    DragEvent->>Undo: addCommand()
    WbView3D->>DragEvent: Delete instance
```

**Sources:** [src/webots/gui/WbView3D.cpp:1668-1794](), [src/webots/gui/WbView3D.cpp:1796-1935]()

---

## Rendering Modes and Projections

### Projection Modes

The 3D View supports two camera projection modes:

```mermaid
graph LR
    ProjectionControl["Projection Mode Control"] --> Perspective["Perspective Projection<br/>WR_CAMERA_PROJECTION_MODE_PERSPECTIVE<br/>Realistic depth perception"]
    ProjectionControl --> Orthographic["Orthographic Projection<br/>WR_CAMERA_PROJECTION_MODE_ORTHOGRAPHIC<br/>Parallel lines remain parallel"]
    
    Perspective --> UserAction1["F9 key or<br/>View > Perspective Projection"]
    Orthographic --> UserAction2["F10 key or<br/>View > Orthographic Projection"]
```

The projection mode is set through `setProjectionMode()`:

- **Perspective**: Default mode with realistic depth [src/webots/gui/WbView3D.cpp:232-234]()
- **Orthographic**: Engineering view with no perspective distortion [src/webots/gui/WbView3D.cpp:236-238]()

**Sources:** [src/webots/gui/WbView3D.cpp:232-238](), [src/webots/gui/WbView3D.cpp:507-512](), [src/webots/gui/WbView3D.cpp:514-540]()

### Rendering Modes

Two rendering modes control polygon visualization:

| Mode | WR Constant | Description | Shortcut |
|------|-------------|-------------|----------|
| **Plain** | `WR_VIEWPORT_POLYGON_MODE_FILL` | Solid shaded polygons | F11 |
| **Wireframe** | `WR_VIEWPORT_POLYGON_MODE_LINE` | Edge-only rendering | F12 |

The mode is managed by `setRenderingMode()` which updates both the WREN viewport and the perspective state:

**Sources:** [src/webots/gui/WbView3D.cpp:240-246](), [src/webots/gui/WbView3D.cpp:501-540]()

---

## Optional Rendering Features

### Global Optional Renderings

The 3D View supports numerous optional visualization overlays controlled through the View menu or keyboard shortcuts:

```mermaid
graph TB
    OptionalRenderings["Optional Renderings"] --> GlobalRenderings["Global Renderings"]
    OptionalRenderings --> SelectionRenderings["Selection-Dependent Renderings"]
    
    GlobalRenderings --> CoordSystem["Coordinate System<br/>Ctrl+F1<br/>setShowCoordinateSystem()"]
    GlobalRenderings --> BoundingObjects["Bounding Objects<br/>Ctrl+F2<br/>setShowBoundingObjects()"]
    GlobalRenderings --> ContactPoints["Contact Points<br/>Ctrl+F3<br/>setShowContactPoints()"]
    GlobalRenderings --> ConnectorAxes["Connector Axes<br/>setShowConnectorAxes()"]
    GlobalRenderings --> JointAxes["Joint Axes<br/>setShowJointAxes()"]
    GlobalRenderings --> Frustums["Camera/Lidar Frustums<br/>setShowCameraFrustums()"]
    GlobalRenderings --> SensorRays["Distance Sensor Rays<br/>setShowDistanceSensorRays()"]
    GlobalRenderings --> LightPositions["Light Positions<br/>setShowLightsPositions()"]
    GlobalRenderings --> Normals["Surface Normals<br/>setShowNormals()"]
    
    SelectionRenderings --> CenterOfMass["Center of Mass<br/>showCenterOfMass()"]
    SelectionRenderings --> CenterOfBuoyancy["Center of Buoyancy<br/>showCenterOfBuoyancy()"]
    SelectionRenderings --> SupportPolygon["Support Polygon<br/>showSupportPolygon()"]
```

Each optional rendering is toggled through action connections established in the constructor:

**Sources:** [src/webots/gui/WbView3D.cpp:167-189](), [docs/reference/changelog-r2020.md:83]()

### Contact Points Representation

Contact points between objects are visualized through `WbContactPointsRepresentation`:

```mermaid
graph LR
    PhysicsStep["Physics Step"] --> ContactDetection["ODE Contact Detection"]
    ContactDetection --> WbContactPointsRepresentation["WbContactPointsRepresentation"]
    WbContactPointsRepresentation --> RenderPoints["Render Contact Points<br/>Yellow spheres"]
    WbContactPointsRepresentation --> RenderNormals["Render Contact Normals<br/>Magenta lines"]
    WbContactPointsRepresentation --> RenderForces["Render Contact Forces<br/>Cyan lines"]
```

**Sources:** [src/webots/gui/WbView3D.hpp:139](), [src/webots/gui/WbView3D.cpp:170]()

### Selection-Dependent Renderings

Some renderings are only available when a `WbSolid` is selected:

- **Center of Mass**: Displays the global center of mass as a purple cross [src/webots/gui/WbView3D.cpp:448-456]()
- **Center of Buoyancy**: Shows the buoyancy center for immersed solids [src/webots/gui/WbView3D.cpp:467-475]()
- **Support Polygon**: Visualizes the support polygon for dynamic solids [src/webots/gui/WbView3D.cpp:437-445]()

These are managed through the `WbSolid` class and enabled/disabled when selection changes:

**Sources:** [src/webots/gui/WbView3D.cpp:248-297](), [src/webots/gui/WbView3D.cpp:437-493]()

---

## Viewpoint Control and Following

### Follow Object Modes

The camera can follow selected solids in multiple modes:

| Follow Mode | Description | Activation | Implementation |
|-------------|-------------|------------|----------------|
| **FOLLOW_NONE** | Static viewpoint | View > Follow Object > None | [src/webots/gui/WbView3D.cpp:356-365]() |
| **FOLLOW_TRACKING** | Camera points at object | View > Follow Object > Tracking | [src/webots/gui/WbView3D.cpp:367-379]() |
| **FOLLOW_MOUNTED** | Camera fixed to object frame | View > Follow Object > Mounted | [src/webots/gui/WbView3D.cpp:381-393]() |
| **FOLLOW_PAN_AND_TILT** | Camera pans/tilts to track | View > Follow Object > Pan and Tilt | [src/webots/gui/WbView3D.cpp:395-407]() |

```mermaid
stateDiagram-v2
    [*] --> FOLLOW_NONE
    FOLLOW_NONE --> FOLLOW_TRACKING: Select Tracking Mode
    FOLLOW_NONE --> FOLLOW_MOUNTED: Select Mounted Mode
    FOLLOW_NONE --> FOLLOW_PAN_AND_TILT: Select Pan/Tilt Mode
    
    FOLLOW_TRACKING --> FOLLOW_NONE: Disable Following
    FOLLOW_MOUNTED --> FOLLOW_NONE: Disable Following
    FOLLOW_PAN_AND_TILT --> FOLLOW_NONE: Disable Following
    
    FOLLOW_TRACKING --> FOLLOW_MOUNTED: Change Mode
    FOLLOW_MOUNTED --> FOLLOW_PAN_AND_TILT: Change Mode
    FOLLOW_PAN_AND_TILT --> FOLLOW_TRACKING: Change Mode
```

**Sources:** [src/webots/gui/WbView3D.cpp:356-434](), [docs/guide/the-user-interface.md:112-113]()

### Viewpoint Manipulation

Direct viewpoint manipulation is performed through `WbDragViewpointEvent` when Alt key is pressed without object selection:

- **Alt + Left Drag**: Rotate viewpoint
- **Alt + Right Drag**: Translate viewpoint
- **Mouse Wheel**: Zoom in/out

**Sources:** [src/webots/gui/WbView3D.cpp:1668-1794](), [docs/guide/the-user-interface.md:155-159]()

---

## Context Menu System

### Menu Generation

The context menu is generated dynamically by `WbContextMenuGenerator` based on the selected node type and simulation state:

```mermaid
graph TB
    RightClick["Right Click on Node"] --> WbView3D["WbView3D"]
    WbView3D --> ContextSignal["emit contextMenuRequested()"]
    ContextSignal --> WbSimulationView["WbSimulationView"]
    WbSimulationView --> WbContextMenuGenerator["WbContextMenuGenerator"]
    
    WbContextMenuGenerator --> CheckNodeType["Check Node Type"]
    CheckNodeType --> AddCommonActions["Add Common Actions<br/>Cut, Copy, Delete"]
    CheckNodeType --> AddTransformActions["Add Transform Actions<br/>Move to, Reset"]
    CheckNodeType --> AddNodeSpecific["Add Node-Specific Actions"]
    
    AddNodeSpecific --> RobotActions["Robot: Edit Controller,<br/>Show Window"]
    AddNodeSpecific --> ViewpointActions["Viewpoint: Follow modes"]
    AddNodeSpecific --> GeometryActions["Geometry: Resize handles"]
    
    WbContextMenuGenerator --> ShowMenu["Display QMenu"]
```

**Sources:** [src/webots/gui/WbView3D.cpp:78](), [src/webots/user_commands/WbContextMenuGenerator.cpp:1-28](), [src/webots/gui/WbSimulationView.cpp:78]()

---

## User Interaction Restrictions

### Disabling Interactions

Webots allows disabling specific user interactions through the View > Scene Interactions menu. These restrictions are stored in `mDisabledUserInteractionsMap`:

| Action | Effect When Disabled |
|--------|---------------------|
| `LOCK_VIEWPOINT` | Prevents camera movement |
| `DISABLE_SELECTION` | Prevents object selection |
| `DISABLE_3D_VIEW_CONTEXT_MENU` | Hides context menu |
| `DISABLE_OBJECT_MOVE` | Prevents drag manipulation |
| `DISABLE_FORCE_AND_TORQUE` | Prevents physics forces |

The method `setUserInteractionDisabled()` updates these settings:

**Sources:** [src/webots/gui/WbView3D.cpp:159-165](), [src/webots/gui/WbView3D.hpp:133](), [docs/reference/changelog-r2020.md:83]()

---

## Advanced Features

### Virtual Reality Headset Support

On Windows, the 3D View supports SteamVR-compatible VR headsets:

```mermaid
graph TB
    VRSupport["VR Headset Support<br/>Windows only"] --> EnableVR["setVirtualRealityHeadset()"]
    EnableVR --> TrackPosition["Position Tracking<br/>setVirtualRealityHeadsetPositionTracking()"]
    EnableVR --> TrackOrientation["Orientation Tracking<br/>setVirtualRealityHeadsetOrientationTracking()"]
    EnableVR --> EyeSelection["Eye View Selection<br/>Left/Right/None"]
    EnableVR --> AntiAliasing["Anti-Aliasing<br/>setVirtualRealityHeadsetAntiAliasing()"]
    
    EnableVR --> HideOverlays["Hide Camera/Display Overlays"]
    EnableVR --> ShowVROverlay["Show VR Status Overlay"]
```

**Sources:** [src/webots/gui/WbView3D.cpp:192-215](), [src/webots/gui/WbView3D.cpp:542-568]()

### Fullscreen Overlays

The 3D View can display fullscreen overlays for various purposes:

- **Disabled Rendering Overlay**: Black screen when rendering is disabled [src/webots/gui/WbView3D.hpp:135]()
- **Loading World Overlay**: Progress indicator during world loading [src/webots/gui/WbView3D.hpp:136]()
- **VR Headset Overlay**: VR connection status [src/webots/gui/WbView3D.hpp:137]()

**Sources:** [src/webots/gui/WbView3D.hpp:135-137](), [src/webots/gui/WbView3D.cpp:1267-1279]()

### Remote Control Support

The 3D View supports remote mouse events for web-based control:

```mermaid
sequenceDiagram
    participant WebClient
    participant StreamingServer
    participant WbView3D
    participant Scene
    
    WebClient->>StreamingServer: Mouse click coordinates
    StreamingServer->>WbView3D: remoteMouseEvent(event)
    WbView3D->>WbView3D: Set mIsRemoteMouseEvent flag
    WbView3D->>WbView3D: mousePressEvent(event)
    WbView3D->>Scene: Update selection/state
    WbView3D-->>StreamingServer: WbMatter* (selected node)
    StreamingServer-->>WebClient: Update UI
```

**Sources:** [src/webots/gui/WbView3D.hpp:68-69](), [src/webots/gui/WbView3D.cpp:1564-1666]()

---

## State Persistence

### Perspective System

View settings are persisted per-world in `.wbproj` perspective files through `WbPerspective`:

| Setting | Persistence Method |
|---------|-------------------|
| Projection mode | `setProjectionMode(mode, updatePerspective=true)` |
| Rendering mode | `setRenderingMode(mode, updatePerspective=true)` |
| Optional renderings | Stored in `mEnabledOptionalRenderingList` |
| Disabled interactions | Stored in `mDisabledUserInteractionsMap` |
| Orthographic view height | `setOrthographicViewHeight()` |

**Sources:** [src/webots/gui/WbView3D.cpp:514-540](), [src/webots/app/WbPerspective.cpp:84-183]()

---

# Page: Robot Windows

# Robot Windows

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
- [src/webots/wren/WbWrenPostProcessingEffects.cpp](src/webots/wren/WbWrenPostProcessingEffects.cpp)
- [tests/api/controllers/range_finder_checker/range_finder_checker.c](tests/api/controllers/range_finder_checker/range_finder_checker.c)
- [tests/api/worlds/range_finder.wbt](tests/api/worlds/range_finder.wbt)

</details>



Robot Windows in Webots provide a customizable user interface for robots in simulation. They allow developers to create specialized graphical interfaces that display robot-specific data, controls, and visualizations during simulation. This page covers how Robot Windows work, their architecture, and how to create and use them in your projects.

For information about the main Webots GUI itself, see [Graphical User Interface](#4) and [Main Window and Scene View](#4.1).

## 1. Overview and Types of Robot Windows

Robot Windows can be implemented in two ways:

1. **HTML-based Robot Windows**: Built using web technologies (HTML, JavaScript, CSS) and displayed in an external web browser
2. **Native/Default Robot Windows**: Built-in windows that offer basic functionality for common robot devices

The window type to use is specified in the robot's `window` field in the world file, which points to either an HTML file for custom windows or a built-in window name like `generic`.

```mermaid
flowchart TD
    subgraph "Robot Window Types"
        HTML["HTML-based<br>Robot Windows"]
        Default["Native/Default<br>Robot Windows"]
    end
    
    HTML -->|"Implemented as"| WebTech["Web Technologies<br>(HTML, JS, CSS)"]
    HTML -->|"Displayed in"| Browser["External Web Browser"]
    
    Default -->|"Implemented as"| Native["Native Windows<br>(Built-in)"]
    Default -->|"Displayed in"| Webots["Webots GUI"]
    
    WebTech -->|"Communicate via"| WebSocket["WebSocket Protocol"]
    Native -->|"Communicate via"| IPC["Internal Communication"]
```

Sources:
- [src/webots/gui/WbRobotWindow.cpp:28-48]()
- [resources/web/wwi/RobotWindow.js:1-68]()
- [projects/humans/c3d/protos/C3dViewer.proto:1-49]()

## 2. Robot Window Architecture

Robot Windows use a client-server architecture for communication between the robot controller and the window interface:

```mermaid
sequenceDiagram
    participant Controller as "Robot Controller"
    participant Webots as "Webots Core"
    participant Server as "TCP/WebSocket Server"
    participant Browser as "Web Browser"
    
    Controller->>Webots: wb_robot_wwi_send(message)
    Webots->>Server: Forward message
    Server->>Browser: WebSocket message
    Browser->>Browser: Process & display data
    
    Browser->>Server: Send command via WebSocket
    Server->>Webots: Forward command
    Webots->>Controller: wb_robot_wwi_receive()
    Controller->>Controller: Process command
```

The communication system utilizes:
- A TCP server in Webots that handles WebSocket connections
- JavaScript API in the browser for sending/receiving messages
- WWI (Web Window Interface) functions in the controller for communication

Sources:
- [src/webots/gui/WbTcpServer.cpp:15-134]()
- [resources/web/wwi/RobotWindow.js:3-37]()
- [src/controller/c/robot.c:118-125]()
- [src/controller/c/robot.c:291-297]()

## 3. Setting Up an HTML Robot Window

To create a custom HTML Robot Window:

1. Create a directory structure:
```
project_name/
├── controllers/
│   └── robot_controller/
│       └── robot_controller.[c|cpp|py|...]
└── plugins/
    └── robot_windows/
        └── window_name/
            ├── window_name.html
            ├── window_name.js
            └── window_name.css
```

2. Specify the window in your robot node:
```
Robot {
  ...
  controller "robot_controller"
  window "window_name"
}
```

3. Create the HTML, JavaScript, and CSS files for your window interface.

4. Import and use the RobotWindow.js API to communicate with the controller.

Sources:
- [projects/humans/c3d/protos/C3dViewer.proto:18-47]()
- [projects/humans/c3d/worlds/c3d_viewer.wbt:13-14]()
- [projects/humans/c3d/plugins/robot_windows/c3d_viewer_window/c3d_viewer_window.html:1-113]()

## 4. Controller API for Robot Windows

The robot controller communicates with the Robot Window using the Web Window Interface (WWI) API:

| Function | Description |
|----------|-------------|
| `wb_robot_wwi_send(const char *message)` | Sends a message to the robot window |
| `const char *wb_robot_wwi_receive(void)` | Receives a message from the robot window |
| `void wb_robot_wwi_send_text(const char *text)` | Sends a text message to the robot window |

Example controller code:
```c
// Send data to the robot window
wb_robot_wwi_send("data:1.0,2.0,3.0");

// Receive messages from the robot window
const char *message;
while ((message = wb_robot_wwi_receive()) != NULL) {
  // Process message
  printf("Received: %s\n", message);
}
```

The messages can be plain text or structured (often JSON) and it's up to both sides to agree on the format.

Sources:
- [src/controller/c/robot.c:291-297]()
- [src/controller/c/robot.c:517-525]()
- [projects/humans/c3d/controllers/c3d_viewer/c3d_viewer.py:119-122]()

## 5. JavaScript API for Robot Windows

The JavaScript side uses the `RobotWindow` class to communicate with the robot controller:

```mermaid
classDiagram
    class RobotWindow {
        +name: String
        +socket: WebSocket
        +pendingMsgs: Array
        +constructor()
        +send(message): void
        +receive(message, robot): void
        +setTitle(title): void
        +connect(): void
        -onSocketOpen(event): void
        -onSocketMessage(event): void
        -onSocketClose(event): void
    }
```

Example JavaScript code:
```javascript
// Initialize the robot window
window.onload = function() {
  window.robotWindow = new RobotWindow();
  window.robotWindow.receive = function(message, robot) {
    if (message.startsWith("data:")) {
      // Process data message
      const data = message.substring(5).split(",");
      // Update UI with data
    }
  };
};

// Send a command to the robot controller
function sendCommand(command) {
  window.robotWindow.send("command:" + command);
}
```

The RobotWindow.js API handles the WebSocket connection, reconnection, and message parsing.

Sources:
- [resources/web/wwi/RobotWindow.js:3-68]()
- [projects/humans/c3d/plugins/robot_windows/c3d_viewer_window/c3d_viewer_window.js:89-227]()

## 6. Generic Robot Window

Webots includes a built-in "generic" robot window that automatically displays information from robot devices without requiring custom code:

```mermaid
graph TD
    subgraph "Generic Robot Window"
        Configure["Configure Window<br>on Initialization"]
        Devices["Device Detection<br>& Display"]
        Update["Update Device<br>Displays"]
        Control["Device<br>Control UI"]
    end
    
    Configure --> Devices
    Devices --> Update
    Devices --> Control
    
    subgraph "Supported Device Types"
        Sensors["Sensors<br>(Distance, Camera, etc.)"]
        Motors["Motors<br>(Rotational, Linear)"]
        Other["Other Devices<br>(GPS, IMU, etc.)"]
    end
    
    Devices --- Sensors
    Devices --- Motors
    Devices --- Other
```

The generic window:
- Automatically detects devices in the robot
- Creates appropriate visualizations for each device type
- Provides device-specific controls
- Updates in real-time during simulation

To use it, simply set the robot's window field to "generic":
```
Robot {
  ...
  controller "my_controller"
  window "generic"
}
```

Sources:
- [resources/projects/plugins/robot_windows/generic/generic.js:1-101]()
- [resources/projects/plugins/robot_windows/generic/generic.html:1-34]()
- [resources/projects/plugins/robot_windows/generic/device_widget.js:20-24]()

## 7. Example: C3D Viewer Robot Window

The C3D Viewer is an example of a comprehensive custom robot window that visualizes motion capture data:

```mermaid
graph TD
    subgraph "C3D Viewer Window Components"
        Interface["User Interface<br>(HTML/CSS)"]
        Logic["Window Logic<br>(JavaScript)"]
        Visualization["Data Visualization<br>(Plots & 3D Markers)"]
        Communication["Robot Communication"]
    end
    
    subgraph "Controller Components"
        Parser["C3D File Parser"]
        Markers["3D Marker Management"]
        WorldUpdate["World Visualization<br>Update"]
        WindowComm["Window Communication"]
    end
    
    Interface --- Logic
    Logic --- Visualization
    Logic --- Communication
    Communication <--> WindowComm
    WindowComm --- Parser
    Parser --- Markers
    Markers --- WorldUpdate
```

Key features:
- Loads and displays C3D motion capture files
- Visualizes 3D markers in the simulation
- Plots data in various formats (time plots, XY plots, etc.)
- Allows manipulation of visualization parameters
- Provides real-time feedback during simulation

Sources:
- [projects/humans/c3d/plugins/robot_windows/c3d_viewer_window/c3d_viewer_window.html:1-113]()
- [projects/humans/c3d/plugins/robot_windows/c3d_viewer_window/c3d_viewer_window.js:1-329]()
- [projects/humans/c3d/controllers/c3d_viewer/c3d_viewer.py:15-396]()

## 8. Robot Window Configuration

Several configuration options are available for robot windows:

| Option | Description |
|--------|-------------|
| `window` field | Specifies the robot window to use |
| `wwi_refresh_rate` | Controls how frequently the window is updated |
| Browser selection | Can be configured in Webots preferences |
| Position and size | Can be controlled by the window itself |

In HTML robot windows, you can customize:
- The appearance and layout using CSS
- Interactive elements with JavaScript
- Data visualization with libraries like Chart.js
- Custom behavior through event handlers

Sources:
- [projects/humans/c3d/protos/C3dViewer.proto:18]()
- [src/webots/gui/WbRobotWindow.cpp:43-48]()

## 9. Implementation Details

Behind the scenes, robot windows work through:

1. **TCP Server**: Webots runs a TCP server that accepts WebSocket connections
2. **Message Buffering**: Messages are buffered and delivered when connections are established
3. **Socket Management**: Connections are tracked and managed by Webots
4. **Platform Integration**: Browser launching is handled in a platform-specific way

The message flow involves:
1. Controller writes messages to a buffer
2. Messages are sent to the TCP server
3. Messages are forwarded to connected WebSocket clients
4. JavaScript processes the messages and updates the UI
5. User interactions generate messages sent back through WebSockets
6. Controller reads the messages and reacts accordingly

Sources:
- [src/webots/gui/WbTcpServer.cpp:48-125]()
- [src/controller/c/scheduler.c:146-157]()
- [src/controller/c/robot.c:291-297]()

## 10. Best Practices

When creating robot windows:

1. **Separation of concerns**:
   - Keep UI, logic, and communication separate
   - Use clear message formats between controller and window

2. **Performance**:
   - Minimize data transfer - send only what's needed
   - Use efficient rendering techniques for visualizations
   - Consider throttling high-frequency updates

3. **User Experience**:
   - Provide clear feedback when actions are taken
   - Include error handling for robustness
   - Design for different screen sizes when possible

4. **Testing**:
   - Test with different browsers if using HTML windows
   - Verify behavior with different controller languages
   - Check performance with large amounts of data

Sources:
- [projects/humans/c3d/plugins/robot_windows/c3d_viewer_window/c3d_viewer_window.js:89-227]()
- [resources/projects/plugins/robot_windows/generic/window_manager.js:44-70]()

## 11. Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Window doesn't open | Check the `window` field in your robot node and verify the file paths |
| No communication | Ensure the WebSocket server is running and accessible |
| Slow performance | Reduce data transfer rate or optimize visualizations |
| Browser compatibility | Test with different browsers and use standard web technologies |
| Message format errors | Ensure consistent message formats between controller and window |

When debugging:
- Check the Webots console for error messages
- Use browser developer tools to debug JavaScript issues
- Add logging in both controller and window code
- Verify network connections if using remote controllers

Sources:
- [src/webots/gui/WbRobotWindow.cpp:118-121]()
- [resources/web/wwi/RobotWindow.js:55-56]()

---

# Page: Web Interface and Streaming

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/web/wwi/.gitignore](resources/web/wwi/.gitignore)
- [resources/web/wwi/webots.js](resources/web/wwi/webots.js)
- [src/webots/core/WbHttpReply.cpp](src/webots/core/WbHttpReply.cpp)
- [src/webots/core/WbHttpReply.hpp](src/webots/core/WbHttpReply.hpp)
- [src/webots/engine/WbAnimationRecorder.cpp](src/webots/engine/WbAnimationRecorder.cpp)
- [src/webots/engine/WbAnimationRecorder.hpp](src/webots/engine/WbAnimationRecorder.hpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.cpp](src/webots/gui/WbMultimediaStreamingLimiter.cpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.hpp](src/webots/gui/WbMultimediaStreamingLimiter.hpp)
- [src/webots/gui/WbMultimediaStreamingServer.cpp](src/webots/gui/WbMultimediaStreamingServer.cpp)
- [src/webots/gui/WbMultimediaStreamingServer.hpp](src/webots/gui/WbMultimediaStreamingServer.hpp)

</details>



The Web Interface system in Webots provides capabilities for accessing and interacting with Webots simulations through a web browser. This enables remote simulation access without installing the desktop application, allows sharing simulations with others, and facilitates the creation of custom web-based user interfaces for robots.

For information about the desktop application interface, see [Graphical User Interface](#4), and for details about robot-specific windows, see [Robot Windows](#4.2).

## Architecture Overview

The Web Interface is structured as a client-server system with components running in the user's browser and on the server-side where Webots instances are executed.

### Web Interface Architecture

```mermaid
graph TD
    subgraph "ClientSide"
        WebView["webots.View"] --> W3dScene["W3dScene"]
        WebView --> ServerJS["Server.js"]
        WebView --> StreamJS["Stream.js"]
        WebView --> MouseEventsJS["MouseEvents.js"]
        WebView --> AnimationJS["Animation.js"]
        
        W3dScene --> ImageLoaderJS["ImageLoader.js"]
        W3dScene --> MeshLoaderJS["MeshLoader.js"]
        W3dScene --> WbCadShape["WbCadShape.js"]
    end
    
    subgraph "ServerSide"
        SimServer["Simulation Server"]
        SessionServer["Session Server"]
        WebotsInstance["Webots Instance"]
        ProjectFiles["Project Files"]
    end
    
    ServerJS --> SessionServer
    StreamJS --> SimServer
    SimServer --> WebotsInstance
    SessionServer --> ProjectFiles
    WebotsInstance --> ProjectFiles
    
    ImageLoaderJS --> SimServer
    MeshLoaderJS --> SimServer
```

Sources: [resources/web/wwi/webots.js:1-12](), [resources/web/wwi/Server.js:1-5]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant View as "webots.View"
    participant Server as "Server.js"
    participant Session as "Session Server"
    participant Stream as "Stream.js"
    participant Webots as "Webots Instance"
    
    Browser->>View: create View(element)
    Browser->>View: open(url)
    View->>Server: connect()
    Server->>Session: fetch(url)
    Session-->>Server: WebSocket URL
    Server->>Session: socket.open()
    Session-->>Server: "webots:ws://..." message
    Server->>Stream: create Stream(url)
    Stream->>Webots: connect()
    
    loop Simulation Loop
        Webots-->>Stream: Scene updates
        Stream-->>View: Update 3D scene
        Browser->>View: User interaction
        View->>Stream: Send commands
        Stream->>Webots: Execute commands
    end
    
    Browser->>View: close()
    View->>Server: socket.close()
    View->>Stream: close()
```

Sources: [resources/web/wwi/webots.js:130-232](), [resources/web/wwi/Server.js:31-65]()

## Key Components

### webots.View Class

The `webots.View` class serves as the main entry point for creating a 3D view of a Webots simulation on a web page. It handles initialization, WebSocket connections, 3D rendering, and user interactions.

```mermaid
classDiagram
    class WebView {
        -isWebSocketProtocol
        -server
        -w3dDiv
        +constructor(view3D, mobile)
        +setTimeout(timeout)
        +setAnimation(animation, gui, loop, raw)
        +open(url, mode, thumbnail, raw)
        +close()
        -updateWorldList(currentWorld, worlds)
        -setLabel(properties)
        -removeLabels()
        -resetSimulation()
        -quitSimulation()
        -destroyWorld()
    }
    
    class Server {
        -httpServerUrl
        -project
        -onready
        -repository
        -url
        -view
        -worldFile
        +constructor(url, view, onready)
        +connect()
        -onError()
        -onOpen(event)
        -onMessage(event)
    }
    
    class Stream {
        +connect()
        +close()
    }
    
    class W3dScene {
        +init(texturePathPrefix)
        +loadWorldFile(url, callback, progress)
        +loadRawWorldFile(url, callback, progress)
        +resize()
        +destroyWorld()
    }
    
    WebView --> Server : creates
    WebView --> Stream : creates
    WebView --> W3dScene : creates
    WebView --> MouseEvents : uses
```

Sources: [resources/web/wwi/webots.js:38-350]()

The `webots.View` class is instantiated with an HTML element that will contain the 3D view and supports multiple operational modes:

```javascript
// Example: Initialize from a Webots streaming server
const view = new webots.View(document.getElementById('myDiv'));
view.open('ws://localhost:80/simple/worlds/simple.wbt');
// or view.open('ws://localhost:80');
// or view.open('file.w3d');
```

Sources: [resources/web/wwi/webots.js:15-34]()

### Server Communication

The `Server.js` module manages communication with the session server, which handles user sessions and launches Webots instances. The server connection process works as follows:

1. Client connects to the session server URL
2. Session server returns a WebSocket URL
3. Client establishes a WebSocket connection to that URL
4. Messages are exchanged to control the simulation and receive updates

The server supports different URL formats:
- `wss://domain/project/worlds/world.wbt` - Direct connection to a world file
- `https://domain/session?url=github-link-to-world` - GitHub-hosted world files

Sources: [resources/web/wwi/Server.js:6-127]()

### Stream Handling

The Stream component manages real-time data streaming between the Webots instance and the web client. This includes:

- 3D scene geometry and textures
- Simulation state updates
- Sensor data from robots
- Custom messages from robot controllers

Robot controllers can send data to the web interface using the `robot.wwiSendText()` method:

```python
# Example: Sending an image from a robot controller to the web interface
def sendDeviceImage(robot, device):
    # Save device image to a file
    # ...
    # Convert to base64 and send to web interface
    robot.wwiSendText("image[" + deviceName + "]:data:image/jpeg;base64," + fileString64)
```

Sources: [projects/samples/robotbenchmark/visual_tracking/controllers/visual_tracking/visual_tracking.py:34-49]()

## Initialization and Connection Process

When a user accesses a Webots simulation through the web interface, the following sequence occurs:

1. The `webots.View` object is created with a target HTML element
2. The `open()` method is called with a URL to a simulation
3. If the URL uses a WebSocket protocol (`ws://` or `wss://`):
   - A connection to the session server is established
   - The session server starts a Webots instance
   - A WebSocket connection is created for streaming data
4. If the URL points to a `.w3d` file:
   - The file is loaded directly into the browser
   - No server connection is required
5. The 3D scene is initialized and rendered
6. User interaction becomes available

The connection process handles different URL formats and authentication methods:

```javascript
open(url, mode, thumbnail, raw) {
  this.url = url;
  // Default to w3d mode if not specified
  if (typeof mode === 'undefined')
    mode = 'w3d';
  this.mode = mode;
  // ...
  this.#isWebSocketProtocol = this.url.startsWith('ws://') || this.url.startsWith('wss://') || this.url.endsWith('.wbt');
  // ...
  if (this.#isWebSocketProtocol) {
    if (this.url.endsWith('.wbt')) {
      this.#server = new Server(this.url, this, finalizeWorld);
      this.#server.connect();
    } else {
      // ...streaming setup...
    }
  } else {
    // Load a .w3d file
    // ...
  }
}
```

Sources: [resources/web/wwi/webots.js:130-232]()

## User Interaction

The Web Interface provides several mechanisms for user interaction:

### Mouse and Touch Controls

The `MouseEvents.js` module handles user input for camera control and object selection:

- Pan, rotate, and zoom the camera view
- Select objects in the scene
- Interact with custom UI elements

### Labels and Annotations

The interface supports adding text labels and visual indicators to the 3D view:

```javascript
// Setting a text label in the 3D view
setLabel(properties) {
  let labelElement = document.getElementById('label' + properties.id);
  if (labelElement == null) {
    labelElement = document.createElement('div');
    labelElement.id = 'label' + properties.id;
    labelElement.className = 'webots-label';
    this.#w3dDiv.appendChild(labelElement);
  }
  // Set font, color, size and position
  // ...
  labelElement.innerHTML = properties.text;
}
```

Sources: [resources/web/wwi/webots.js:269-300]()

### Animation System

The Web Interface includes an animation system for playback of pre-recorded simulation sequences:

```javascript
// Loading and playing an animation
setAnimation(animation, gui, loop, raw) {
  if (typeof gui === 'undefined')
    gui = 'play';
  if (typeof loop === 'undefined')
    loop = true;
  // Load animation data
  // ...
  this.animation = new Animation(jsonPromise, this.w3dScene, this, gui, loop);
}
```

Sources: [resources/web/wwi/webots.js:110-127]()

## Server-Side Components

### Session Server

The Session Server manages user sessions and launches Webots instances. It handles:

- Authentication and authorization
- Project file management
- Webots instance lifecycle
- Connection routing

### Simulation Server

The Simulation Server runs Webots instances and streams data to clients. Key capabilities include:

- Running multiple Webots instances simultaneously
- Streaming 3D scene data
- Processing client commands
- Managing simulation state

### Project File Management

Server-side scripts manage project files and user data:

- `download-project.php`: Creates ZIP archives of project files for download
- `upload-file.php`: Handles file uploads from the web editor

These scripts enforce user authentication and quota limits:

```php
// Check user quota before saving files
$size += folder_size("user/$id/projects");
$size /= 1024 * 1024; // expressed in MB
$size = round($size, 1);
$quota = 10; // expressed in MB
if ($size > $quota)
  die("Error: Disk quota exceeded:<br>$size MB > $quota MB.<br><br>File $filename was not saved on server.");
```

Sources: [resources/web/templates/upload-file.php:47-52]()

## Integration with Web Applications

The Web Interface can be embedded in custom web applications using the provided JavaScript API:

```html
<!DOCTYPE html>
<html>
<head>
  <title>Webots Simulation</title>
  <script src="https://cyberbotics.com/wwi/R2023a/webots.min.js"></script>
</head>
<body>
  <div id="webots-view" style="width: 800px; height: 600px;"></div>
  <script>
    window.onload = function() {
      const view = new webots.View(document.getElementById('webots-view'));
      view.open('https://webots.cloud/run?url=https://github.com/cyberbotics/webots/blob/master/projects/samples/devices/worlds/camera.wbt');
      
      view.onready = function() {
        // Simulation is ready, setup UI or additional functionality
        console.log('Simulation loaded and ready');
      };
      
      view.onclose = function() {
        // Simulation has been closed
        console.log('Simulation closed');
      };
    };
  </script>
</body>
</html>
```

## Common Use Cases

### Remote Simulation Access

The Web Interface allows running Webots simulations remotely without installing the desktop application, useful for:

- Educational platforms and MOOCs
- Robotics competitions and benchmarks
- Demonstrations and presentations
- Cross-platform compatibility

### Robot Benchmarking

The Web Interface is particularly useful for standardized robot benchmarking:

- Consistent simulation environment
- Accessible from any device with a browser
- Real-time visualization of robot performance
- Automated scoring and comparison

### Cloud-Based Simulation

Webots can be deployed in cloud environments and accessed through the Web Interface:

- Scalable simulation infrastructure
- On-demand resource allocation
- Centralized model and world management
- Collaborative development

## Conclusion

The Webots Web Interface provides a powerful system for accessing, controlling, and visualizing Webots simulations through a web browser. It extends the capabilities of Webots beyond the desktop application and enables new use cases like remote simulation, cloud-based robotics, and web-integrated robot interfaces.

For more detailed information about specific components, see [Web Viewer](#5.1) and [Simulation Server](#5.2).

---

# Page: Web Client (WWI)

# Web Client (WWI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/web/wwi/.gitignore](resources/web/wwi/.gitignore)
- [resources/web/wwi/webots.js](resources/web/wwi/webots.js)

</details>



The Webots Web Interface (WWI) is a JavaScript client library that enables embedding Webots 3D simulations in web pages. It provides the `webots.View` API for displaying interactive simulations, supporting both live streaming from Webots servers and offline playback of pre-recorded animations.

The WWI client can operate in three modes:
- **WebSocket mode**: Live connection to a Webots streaming server
- **W3D mode**: Loading pre-exported world files (.w3d format)
- **MJPEG mode**: Video-only streaming for low-bandwidth scenarios

For information about the server-side streaming infrastructure, see [Streaming Servers](#5.2). For animation recording and export, see [Animation Recording](#5.3).

## 1. Overview

The WWI JavaScript library, located in [resources/web/wwi/](), provides client-side components for rendering and interacting with Webots simulations in web browsers. The core API consists of:

| Component | Purpose | File |
|-----------|---------|------|
| `webots.View` | Main API class for embedding simulations | webots.js |
| `W3dScene` | 3D scene rendering and management | W3dScene.js |
| `Animation` | Animation playback control | Animation.js |
| `MouseEvents` | User interaction handling | MouseEvents.js |
| `Stream` | WebSocket communication | Stream.js |
| `Server` | Session server management | Server.js |
| `MultimediaClient` | MJPEG streaming client | MultimediaClient.js |

The library does not require the full Webots desktop application on the client side, making it suitable for embedding simulations in web applications, documentation, and educational content.

Sources: [resources/web/wwi/webots.js:1-13](), [resources/web/wwi/webots.js:15-34]()

## 2. Architecture and Component Structure

**WWI Client Component Dependencies**

```mermaid
graph TB
    webots.View["webots.View<br/>(webots.js:38)"]
    W3dScene["W3dScene<br/>3D rendering"]
    Animation["Animation<br/>playback control"]
    MouseEvents["MouseEvents<br/>user interaction"]
    Stream["Stream<br/>WebSocket client"]
    Server["Server<br/>session manager"]
    MultimediaClient["MultimediaClient<br/>MJPEG stream"]
    
    subgraph "Resource Loaders"
        ImageLoader["ImageLoader"]
        MeshLoader["MeshLoader"]
        WbCadShape["WbCadShape"]
    end
    
    subgraph "UI Components"
        Progress["Progress<br/>loading indicator"]
        Selector["Selector<br/>object selection"]
    end
    
    webots.View --> W3dScene
    webots.View --> Animation
    webots.View --> MouseEvents
    webots.View --> Stream
    webots.View --> Server
    webots.View --> MultimediaClient
    webots.View --> Progress
    
    W3dScene --> ImageLoader
    W3dScene --> MeshLoader
    W3dScene --> WbCadShape
    
    MouseEvents --> Selector
    MouseEvents --> W3dScene
    
    Animation --> W3dScene
```

The `webots.View` class [resources/web/wwi/webots.js:38-350]() serves as the main entry point and orchestrates all other components based on the connection mode. For WebSocket connections, either `Stream` (direct world streaming) or `Server` (session-based) is used. For offline viewing, `Animation` handles playback of pre-recorded JSON data.

Sources: [resources/web/wwi/webots.js:1-13](), [resources/web/wwi/webots.js:38-99]()

## 3. webots.View API

The `webots.View` class [resources/web/wwi/webots.js:38-350]() is the main API for embedding Webots simulations in web pages.

**webots.View Class Structure**

```mermaid
classDiagram
    class webots.View {
        +HTMLElement view3D
        +W3dScene w3dScene
        +MouseEvents mouseEvents
        +Animation animation
        +MultimediaClient multimediaClient
        +Stream stream
        +Number timeout
        +Boolean broadcast
        +Array robots
        +String mode
        +String url
        
        +open(url, mode, thumbnail, raw)
        +close()
        +setTimeout(timeout)
        +setAnimation(animation, gui, loop, raw)
        +setLabel(properties)
        +removeLabels()
        +resetSimulation()
        +quitSimulation()
        +destroyWorld()
        +updateWorldList(currentWorld, worlds)
        
        +onready()
        +onclose()
        +onerror(text)
        +onstdout(text)
        +onstderr(text)
        +onquit()
        +onresize()
    }
```

### 3.1 Constructor

```javascript
const view = new webots.View(view3D, mobile);
```

Parameters:
- `view3D`: HTMLElement - DOM element to host the 3D view
- `mobile`: Boolean (optional) - Force mobile device mode

The constructor initializes event handlers and detects the device type [resources/web/wwi/webots.js:42-99]().

### 3.2 Core Methods

| Method | Description | Line Reference |
|--------|-------------|----------------|
| `open(url, mode, thumbnail, raw)` | Opens a simulation connection or file | [resources/web/wwi/webots.js:130-232]() |
| `close()` | Closes all connections and cleans up resources | [resources/web/wwi/webots.js:234-243]() |
| `setTimeout(timeout)` | Sets connection timeout in seconds | [resources/web/wwi/webots.js:101-108]() |
| `setAnimation(animation, gui, loop, raw)` | Loads animation data for playback | [resources/web/wwi/webots.js:110-128]() |
| `setLabel(properties)` | Displays text labels over the 3D view | [resources/web/wwi/webots.js:269-300]() |
| `destroyWorld()` | Destroys the current world and resets state | [resources/web/wwi/webots.js:329-339]() |

### 3.3 Event Handlers

Event handlers can be overridden to customize behavior:

```javascript
view.onready = () => {
    // Initialization complete
};

view.onclose = () => {
    // Connection closed
};

view.onerror = (text) => {
    // Error occurred
};
```

Default handlers log to console [resources/web/wwi/webots.js:44-59]().

Sources: [resources/web/wwi/webots.js:38-350]()

## 4. Connection Modes

The `open()` method supports three distinct connection modes determined by the URL format and optional `mode` parameter.

**Connection Mode Selection Flow**

```mermaid
graph TB
    open["view.open(url, mode)"]
    checkMode{"mode parameter"}
    checkProtocol{"URL protocol"}
    
    mjpegMode["mode === 'mjpeg'"]
    wsProtocol["url.startsWith('ws://')<br/>|| url.startsWith('wss://')<br/>|| url.endsWith('.wbt')"]
    fileProtocol["other URL"]
    
    MultimediaClient["MultimediaClient<br/>MJPEG streaming<br/>(webots.js:196-198)"]
    
    checkWS{"URL format"}
    ServerSession["Server<br/>Session-based<br/>url.endsWith('.wbt')<br/>(webots.js:143-147)"]
    StreamDirect["Stream<br/>Direct streaming<br/>(webots.js:148-156)"]
    
    W3dScene["W3dScene<br/>loadWorldFile()<br/>or loadRawWorldFile()<br/>(webots.js:157-162)"]
    
    open --> checkMode
    checkMode -->|"mode set"| mjpegMode
    checkMode -->|"mode unset or 'w3d'"| checkProtocol
    
    mjpegMode --> MultimediaClient
    
    checkProtocol --> wsProtocol
    checkProtocol --> fileProtocol
    
    wsProtocol --> checkWS
    checkWS -->|".wbt URL"| ServerSession
    checkWS -->|"WebSocket URL"| StreamDirect
    
    fileProtocol --> W3dScene
```

### 4.1 WebSocket Streaming Mode

Two WebSocket connection types are supported:

**Session-based Connection** (Server.js):
- URL pattern: `wss://localhost:1999/simple/worlds/simple.wbt`
- URL pattern: `https://webots.cloud/session?url=...`
- Creates a session server that manages Webots instance lifecycle
- Implementation: [resources/web/wwi/webots.js:143-147]()

**Direct Streaming** (Stream.js):
- URL pattern: `ws://cyberbotics1.epfl.ch:80`
- Connects to an already-running streaming server
- Sets `ImageLoader.stream = true`, `MeshLoader.stream = true`
- Implementation: [resources/web/wwi/webots.js:148-156]()

### 4.2 W3D File Mode

Loads pre-exported world files in W3D format (JSON-based scene description):
- Local files: `file.w3d`
- Remote URLs: `https://example.com/simulation.w3d`
- Raw data: Pass JSON object with `raw=true` parameter

The W3dScene component handles file loading and scene construction [resources/web/wwi/webots.js:157-162](). This mode enables offline viewing without a Webots server.

### 4.3 MJPEG Mode

Video-only streaming for minimal bandwidth:
```javascript
view.open('ws://server:port', 'mjpeg');
```

Uses `MultimediaClient` [resources/web/wwi/webots.js:196-198]() for compressed MJPEG video streams. No 3D scene or interaction, only video playback.

Sources: [resources/web/wwi/webots.js:130-232](), [resources/web/wwi/webots.js:190]()

## 5. Initialization Sequence

**View Initialization Flow**

```mermaid
sequenceDiagram
    participant HTML as "HTML Page"
    participant View as "webots.View<br/>(webots.js:42)"
    participant W3dScene as "W3dScene<br/>(webots.js:208)"
    participant MouseEvents as "MouseEvents<br/>(webots.js:228)"
    participant Connection as "Server/Stream"
    participant Progress as "Progress<br/>(webots.js:137)"
    
    HTML->>View: new webots.View(element)
    View->>View: Initialize event handlers<br/>(webots.js:44-76)
    View->>View: Detect mobile device<br/>(webots.js:81-84)
    
    HTML->>View: view.open(url, mode)
    View->>Progress: new Progress()<br/>Show "Initializing..."
    
    alt WebSocket Protocol
        View->>W3dScene: new W3dScene(div)
        W3dScene->>W3dScene: init(texturePathPrefix)
        View->>MouseEvents: new MouseEvents()
        View->>Connection: Connect
        Connection->>View: World data received
        View->>W3dScene: Build scene from data
    else W3D File
        View->>W3dScene: new W3dScene(div)
        W3dScene->>W3dScene: loadWorldFile(url)
        W3dScene->>Progress: Update progress
        W3dScene->>View: finalizeWorld()
    else MJPEG Mode
        View->>View: new MultimediaClient()
    end
    
    View->>View: finalizeWorld()
    View->>HTML: onready() callback
    View->>View: onresize()
```

### 5.1 Basic Usage Examples

**WebSocket Streaming:**
```javascript
const view = new webots.View(document.getElementById('myDiv'));
view.open('ws://localhost:80/simple/worlds/simple.wbt');
view.onready = () => {
    console.log('Simulation ready');
};
```

**Offline W3D File:**
```javascript
const view = new webots.View(document.getElementById('myDiv'));
view.open('simulation.w3d');
view.onready = () => {
    console.log('W3D scene loaded');
};
```

**Animation Playback:**
```javascript
const view = new webots.View(document.getElementById('myDiv'));
view.open('scene.w3d');
view.setAnimation('recording.json', 'play', true);
view.onready = () => {
    // Animation controls available
};
```

Sources: [resources/web/wwi/webots.js:15-34](), [resources/web/wwi/webots.js:135-232]()

## 6. Animation Playback

The `Animation` component [resources/web/wwi/Animation.js]() enables playback of pre-recorded simulation data exported by `WbAnimationRecorder` (see [Animation Recording](#5.3)).

### 6.1 Loading Animations

```javascript
// Load animation from URL
view.setAnimation('recording.json', 'play', true);

// Load animation from raw JSON data
view.setAnimation(jsonData, 'play', true, true);
```

Parameters:
- `animation`: URL string or JSON object
- `gui`: GUI mode - `'play'`, `'pause'`, or custom
- `loop`: Boolean - whether to loop playback
- `raw`: Boolean - whether data is raw JSON object

Implementation: [resources/web/wwi/webots.js:110-128]()

### 6.2 Animation Data Format

Animations are JSON files containing:
- World structure (nodes, fields)
- Frame-by-frame state updates
- Timing information

The `Animation` class parses this data and applies updates to `W3dScene` during playback. This allows offline simulation viewing without a running Webots instance.

### 6.3 GUI Controls

When `gui='play'` is specified, the Animation component provides playback controls for:
- Play/pause
- Step forward/backward
- Speed adjustment
- Timeline scrubbing

Sources: [resources/web/wwi/webots.js:110-128](), [resources/web/wwi/webots.js:127]()

## 7. User Interaction

### 7.1 Mouse Events

The `MouseEvents` component handles user interactions with the 3D view:
- Camera navigation (pan, rotate, zoom)
- Object selection via picking
- Drag operations

Initialization: [resources/web/wwi/webots.js:226-229]()

The component integrates with `Selector` for highlighting selected objects [resources/web/wwi/webots.js:334-337]().

### 7.2 Labels and Overlays

HTML labels can be positioned over the 3D view using normalized coordinates:

```javascript
view.setLabel({
    id: "label1",
    text: "Robot Position",
    font: "fonts/Arial.ttf",
    color: "255,0,0,1",  // RGBA
    size: 0.05,           // Normalized size
    x: 0.5,               // Normalized X (0-1)
    y: 0.1                // Normalized Y (0-1)
});
```

Labels automatically resize on window resize [resources/web/wwi/webots.js:60-74](). Special character `█` can be used for colored boxes [resources/web/wwi/webots.js:294-297]().

Implementation: [resources/web/wwi/webots.js:269-300]()

Sources: [resources/web/wwi/webots.js:226-229](), [resources/web/wwi/webots.js:269-308](), [resources/web/wwi/webots.js:334-338]()

## 8. Runtime Communication

**WebSocket Streaming Communication Flow**

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant webots.View as "webots.View"
    participant Server_or_Stream as "Server or Stream"
    participant StreamingServer as "WbMultimediaStreamingServer<br/>or WbX3dStreamingServer"
    participant Webots as "Webots Core"
    
    Browser->>webots.View: view.open(url)
    webots.View->>webots.View: Check URL format<br/>(webots.js:190)
    
    alt Session Server (.wbt URL)
        webots.View->>Server_or_Stream: new Server(url)
        Server_or_Stream->>StreamingServer: HTTP session request
        StreamingServer->>Webots: Launch world
        Webots-->>StreamingServer: World initialized
        StreamingServer-->>Server_or_Stream: WebSocket endpoint
    else Direct Streaming
        webots.View->>Server_or_Stream: new Stream(url)
        Server_or_Stream->>StreamingServer: WebSocket connect
        StreamingServer-->>Server_or_Stream: Initial scene data (X3D)
    end
    
    Server_or_Stream->>webots.View: Scene data
    webots.View->>webots.View: finalizeWorld()<br/>(webots.js:165)
    webots.View->>Browser: onready()
    
    loop Simulation Steps
        Webots->>StreamingServer: State updates
        StreamingServer->>Server_or_Stream: JSON messages
        Server_or_Stream->>webots.View: Update scene
        webots.View->>Browser: Render frame
        
        Browser->>webots.View: User input
        webots.View->>Server_or_Stream: Command
        Server_or_Stream->>StreamingServer: Forward command
        StreamingServer->>Webots: Apply command
    end
    
    Browser->>webots.View: view.close()
    webots.View->>Server_or_Stream: Disconnect
    Server_or_Stream->>StreamingServer: Close connection
```

Sources: [resources/web/wwi/webots.js:130-232](), [resources/web/wwi/webots.js:234-243]()

## 9. World Management

### 9.1 World Selection

When connected to a streaming server, the client can receive a list of available worlds:

```javascript
view.updateWorldList(currentWorld, worlds);
```

This updates the UI to display available worlds for the user to switch between. The method is called by the server communication layer when world list data is received [resources/web/wwi/webots.js:247-267]().

The `broadcast` property can be set to prevent world selection UI in multi-user scenarios [resources/web/wwi/webots.js:248-251]().

### 9.2 Simulation Control

Methods for managing simulation state:

| Method | Description | Line Reference |
|--------|-------------|----------------|
| `resetSimulation()` | Resets progress bar, removes labels, clears clock | [resources/web/wwi/webots.js:310-315]() |
| `quitSimulation()` | Closes connections and displays goodbye message | [resources/web/wwi/webots.js:317-327]() |
| `destroyWorld()` | Destroys world, resets picker, clears robots array | [resources/web/wwi/webots.js:329-339]() |
| `removeLabels()` | Removes all HTML label overlays | [resources/web/wwi/webots.js:302-308]() |

The `quitSimulation()` method respects the `broadcast` flag to prevent disconnection in multi-user environments [resources/web/wwi/webots.js:318-319]().

Sources: [resources/web/wwi/webots.js:247-267](), [resources/web/wwi/webots.js:310-339]()

## 9. Compatibility Notes

The Web Viewer has specific behavior for different device types:

- Automatically detects mobile devices for touch-based interaction
- Special handling for iOS devices for fullscreen capabilities
- Responsive design to adapt to different screen sizes

Sources: [resources/web/wwi/webots.js:77-93]()

## 10. Performance Considerations

The Web Viewer is designed to run in a web browser, which can have performance limitations compared to the desktop application:

- Rendering performance depends on the client's hardware capabilities
- Network bandwidth affects streaming quality and responsiveness
- Complex simulations may require server-side rendering with MJPEG streaming for better performance on low-end devices

Sources: [resources/web/wwi/webots.js:196-208]()

---

# Page: Streaming Servers

# Simulation Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webots/core/WbHttpReply.cpp](src/webots/core/WbHttpReply.cpp)
- [src/webots/core/WbHttpReply.hpp](src/webots/core/WbHttpReply.hpp)
- [src/webots/engine/WbAnimationRecorder.cpp](src/webots/engine/WbAnimationRecorder.cpp)
- [src/webots/engine/WbAnimationRecorder.hpp](src/webots/engine/WbAnimationRecorder.hpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.cpp](src/webots/gui/WbMultimediaStreamingLimiter.cpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.hpp](src/webots/gui/WbMultimediaStreamingLimiter.hpp)
- [src/webots/gui/WbMultimediaStreamingServer.cpp](src/webots/gui/WbMultimediaStreamingServer.cpp)
- [src/webots/gui/WbMultimediaStreamingServer.hpp](src/webots/gui/WbMultimediaStreamingServer.hpp)

</details>



The Simulation Server is a core component of the Webots web interface that enables remote simulation capabilities. It acts as the bridge between web clients and Webots simulation instances, allowing users to run and interact with robotic simulations through a web browser without requiring local installation. For information about the client-side web viewer component, see [Web Viewer](#5.1).

## System Architecture

The Simulation Server operates as part of a client-server architecture that enables remote simulation through web browsers.

```mermaid
graph TD
    subgraph "Client Side"
        WebViewer["Web Viewer"]
        ServerJS["Server.js Class"]
        StreamJS["Stream.js Class"]
        ImageLoader["ImageLoader Class"]
        MeshLoader["MeshLoader Class"]
    end
    
    subgraph "Server Side"
        SimServer["Simulation Server"]
        SessionServer["Session Server"]
        WebotsInstance["Webots Instance"]
        ProjectFiles["Project Files"]
        DownloadProject["download-project.php"]
        UploadFile["upload-file.php"]
    end
    
    WebViewer -->|"creates"| ServerJS
    ServerJS -->|"creates"| StreamJS
    ServerJS -->|"uses"| ImageLoader
    ServerJS -->|"uses"| MeshLoader
    
    ServerJS <-->|"connect(), onMessage()"| SessionServer
    SessionServer -->|"provides WebSocket URL"| ServerJS
    ServerJS <-->|"WebSocket"| SimServer
    SimServer <-->|"downloads projects"| DownloadProject
    SimServer <-->|"uploads files"| UploadFile
    SimServer -->|"launches"| WebotsInstance
    SessionServer -->|"manages"| ProjectFiles
    WebotsInstance -->|"loads"| ProjectFiles
    
    StreamJS <-->|"WebSocket"| WebotsInstance
```

Sources: [resources/web/wwi/Server.js:1-14](), [resources/web/wwi/Server.js:32-65]()

## Connection and Communication Flow

The Simulation Server manages the complete lifecycle of a simulation session, from initial connection to termination.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant ServerJS as "Server.js"
    participant SessionSrv as "Session Server"
    participant SimSrv as "Simulation Server"
    participant Webots as "Webots Instance"
    
    Client->>ServerJS: "new Server(url, view, onready)"
    Client->>ServerJS: "connect()"
    Note over ServerJS: "this.#view.progress.setProgressBar()"
    ServerJS->>SessionSrv: "fetch(self.#url)"
    SessionSrv-->>ServerJS: "WebSocket URL"
    ServerJS->>SimSrv: "socket = new WebSocket(data + '/client')"
    Note over ServerJS: "socket.onopen = onOpen"
    ServerJS->>SimSrv: "{\"start\":{\"url\":\"repository\"}}"
    Note over SimSrv: "Processes start request"
    SimSrv->>Webots: "Launches Webots instance"
    SimSrv-->>ServerJS: "webots:ws://..." or "webots:wss://..."
    Note over ServerJS: "this.#view.stream = new Stream(url, this.#view, this.#onready)"
    ServerJS->>Webots: "Stream connection established"
    
    loop "Simulation Running"
        SimSrv-->>ServerJS: "loading: progress updates"
        SimSrv-->>ServerJS: "." (heartbeat every 5 seconds)
        Client->>ServerJS: "User input"
        ServerJS->>Webots: "Control commands"
        Webots-->>ServerJS: "Simulation data"
    end
    
    SimSrv-->>ServerJS: "shutdownTimeout: value"
    Note over ServerJS: "setTimeout() for warning"
    SimSrv->>Webots: "Terminates instance"
    ServerJS->>Client: "socket.onclose event"
    Note over ServerJS: "clearTimeout(self.timeout)"
```

Sources: [resources/web/wwi/Server.js:32-65](), [resources/web/wwi/Server.js:72-79](), [resources/web/wwi/Server.js:81-126]()

## Server.js Client-Side Component

The `Server` class in `Server.js` is the primary client-side component for communicating with the Simulation Server.

### Class Structure and Properties

```mermaid
classDiagram
    class Server {
        -httpServerUrl
        -project
        -onready
        -repository
        -url
        -view
        -worldFile
        -socket
        -timeout
        +constructor(url, view, onready)
        +connect()
        -onError()
        -onOpen(event)
        -onMessage(event)
    }
```

Sources: [resources/web/wwi/Server.js:6-31]()

### Message Protocol

The Simulation Server uses a text-based message protocol over WebSockets. The following table describes the key message types:

| Message Prefix | Description | Handling Function |
|----------------|-------------|-------------------|
| `webots:ws://` or `webots:wss://` | WebSocket URL for simulation stream | `onMessage()` creates Stream instance |
| `controller:` or `reset controller:` | Controller-related messages | Internal handling |
| `queue:` | Server saturation status with queue position | Logged to console |
| `.` | Heartbeat (sent every 5 seconds) | No action required |
| `error:` | Error messages from server | Displayed in alert |
| `loading:` | Progress updates during simulation loading | Updates progress bar |
| `ide:` | Indicates IDE availability | Sets `view.ide` flag |
| `shutdownTimeout:` | Warning about upcoming session termination | Sets timeout for alert |

Sources: [resources/web/wwi/Server.js:81-126]()

## Server-Side Components

### Session Server

The Session Server manages user sessions and provides access to simulation resources. When a client connects:

1. The client sends a request to the session URL
2. The session server allocates resources and prepares a simulation instance
3. It returns a WebSocket URL that connects to the simulation server
4. It handles authentication and project access control

### Project File Handling

The Simulation Server includes mechanisms for transferring project files between servers and clients:

#### Project Download

The `download-project.php` script facilitates the transfer of project files from the Session Server to the Simulation Server:

```php
# Create and return a ZIP Archive containing the requested project.
$zip = new DirZipArchive();
$zip_name = tempnam(sys_get_temp_dir(), 'project').'.zip';
$zip->open($zip_name, ZipArchive::CREATE);
$zip->addDir($dir, '');
$zip->close();
header('Content-Type: application/zip');
header('Content-disposition: attachment; filename='.$project.'.zip');
header('Content-Length: '.filesize($zip_name));
readfile($zip_name);
unlink($zip_name)
```

Sources: [resources/web/templates/download-project.php:66-76]()

#### File Upload

The `upload-file.php` script allows users to save modified controller files from the web interface:

```php
# Store the modified file in the user project directory.
$path = "user/$id/projects/$dirname";
if (!file_exists($path))
  mkdir($path, 0777, true);
$size += folder_size("user/$id/projects");
$size /= 1024 * 1024; // expressed in MB
$size = round($size, 1);
$quota = 10; // expressed in MB
if ($size > $quota)
  die("Error: Disk quota exceeded:<br>$size MB > $quota MB.<br><br>File $filename was not saved on server.");
$filename = $path.'/'.$filename;
$fp = fopen($filename, 'w');
fwrite($fp, $content);
fclose($fp);
```

Sources: [resources/web/templates/upload-file.php:44-57]()

## Controller Integration with Web Interface

Robot controllers can communicate with the web interface through the WWI (Webots Web Interface) API.

### Device Image Transfer

The following example shows how robot controllers can send device images to the web interface:

```python
def sendDeviceImage(robot, device):
    """Send the rendering device image to the robot window."""
    if device.getNodeType() == Node.DISPLAY:
        deviceName = 'display'
        fileName = deviceName + '.jpg'
        device.imageSave(None, deviceImagePath + '/' + fileName)
    elif device.getNodeType() == Node.CAMERA:
        deviceName = 'camera'
        fileName = deviceName + '.jpg'
        device.saveImage(deviceImagePath + '/' + fileName, 80)
    else:
        return
    with open(deviceImagePath + '/' + fileName, 'rb') as f:
        fileString = f.read()
        fileString64 = base64.b64encode(fileString).decode()
        robot.wwiSendText("image[" + deviceName + "]:data:image/jpeg;base64," + fileString64)
```

This function captures images from either a camera or display device, encodes them as base64, and sends them to the robot window in the web interface.

Sources: [projects/samples/robotbenchmark/visual_tracking/controllers/visual_tracking/visual_tracking.py:34-49]()

## Session Lifecycle

The complete lifecycle of a simulation session is managed by the Simulation Server:

```mermaid
stateDiagram-v2
    [*] --> "Session Requested"
    "Session Requested" --> "WebSocket Connecting": "fetch(url) response"
    "WebSocket Connecting" --> "Simulation Starting": "socket.onopen"
    "Simulation Starting" --> "Simulation Running": "webots:ws:// message"
    "Simulation Running" --> "Simulation Running": "Regular messages (.)"
    "Simulation Running" --> "Warning Phase": "shutdownTimeout: message"
    "Warning Phase" --> "Session Closed": "Timeout/User disconnect"
    "Session Closed" --> [*]: "socket.onclose"
    
    "Simulation Running" --> "Error Handling": "error: message"
    "Error Handling" --> "Session Closed"
```

Sources: [resources/web/wwi/Server.js:32-70](), [resources/web/wwi/Server.js:81-126]()

## Connection URL Formats

The Simulation Server supports different URL formats for connecting to simulations:

| URL Format | Description | Example |
|------------|-------------|---------|
| `ws(s)://domain:port/project/worlds/world.wbt` | Direct WebSocket URL | `ws://example.com:80/simple/worlds/simple.wbt` |
| `http(s)://domain/session?url=github-repository` | Session with GitHub repository | `https://webots.cloud/session?url=https://github.com/cyberbotics/webots/blob/master/projects/languages/python/worlds/example.wbt` |

The Server class parses these URLs to extract relevant information:

```javascript
// url has one of the following form:
// "ws(s)://cyberbotics1.epfl.ch:80/simple/worlds/simple.wbt", or
// "http://cyberbotics1.epfl.ch/session?url=https://github.com/cyberbotics/webots/blob/master/projects/languages/python/worlds/example.wbt"
// "https://webots.cloud/ajax/server/session.php?url=https://github.com/cyberbotics/webots/blob/master/projects/languages/python/worlds/example.wbt"
const n = this.#url.indexOf('?url=https://github.com/', 8);
// 8 is for skipping the "http(s)://domain" part of the URL which smallest form is 8 characters long: "https://a"
if (n === -1) {
  const m = url.lastIndexOf('/');
  this.#project = url.substring(this.#url.indexOf('/', 6) + 1, m - 7); // e.g., "simple"
  this.#worldFile = url.substring(m + 1); // e.g., "simple.wbt"
} else
  this.#repository = this.#url.substring(n + 5);
```

Sources: [resources/web/wwi/Server.js:18-29]()

## Conclusion

The Simulation Server is a critical component of the Webots web platform that enables remote simulation capabilities. It provides the infrastructure for launching, managing, and communicating with Webots instances through web interfaces. The server handles session management, file transfers, and real-time communication between clients and simulations, making it possible to run complex robotic simulations in a web browser without local installation of Webots.

---

# Page: Animation Recording

# Animation Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webots/core/WbHttpReply.cpp](src/webots/core/WbHttpReply.cpp)
- [src/webots/core/WbHttpReply.hpp](src/webots/core/WbHttpReply.hpp)
- [src/webots/engine/WbAnimationRecorder.cpp](src/webots/engine/WbAnimationRecorder.cpp)
- [src/webots/engine/WbAnimationRecorder.hpp](src/webots/engine/WbAnimationRecorder.hpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.cpp](src/webots/gui/WbMultimediaStreamingLimiter.cpp)
- [src/webots/gui/WbMultimediaStreamingLimiter.hpp](src/webots/gui/WbMultimediaStreamingLimiter.hpp)
- [src/webots/gui/WbMultimediaStreamingServer.cpp](src/webots/gui/WbMultimediaStreamingServer.cpp)
- [src/webots/gui/WbMultimediaStreamingServer.hpp](src/webots/gui/WbMultimediaStreamingServer.hpp)

</details>



## Purpose and Scope

The Animation Recording system captures simulation state changes over time and exports them as HTML5-compatible animations. This enables playback of recorded simulations in web browsers without requiring a live Webots instance. The system tracks modifications to scene graph nodes and outputs JSON-formatted animation data alongside a standalone HTML viewer.

For information about real-time web streaming of live simulations, see [Streaming Servers](#5.2). For the web client that plays back recorded animations, see [Web Client (WWI)](#5.1).

**Sources:** [src/webots/engine/WbAnimationRecorder.hpp:1-129](), [src/webots/engine/WbAnimationRecorder.cpp:1-527]()

---

## System Architecture

The animation recording system consists of two primary classes that work together to capture and export simulation state:

**Architecture Diagram: Animation Recording Components**

```mermaid
graph TB
    subgraph "Core Recording System"
        Recorder["WbAnimationRecorder<br/>(Singleton)<br/>src/webots/engine/"]
        Command["WbAnimationCommand<br/>(Per-node tracker)<br/>src/webots/engine/"]
    end
    
    subgraph "Scene Graph Integration"
        Node["WbNode<br/>Scene objects"]
        Field["WbField<br/>Node properties"]
        SupervisorUtils["WbSupervisorUtilities<br/>Label tracking"]
    end
    
    subgraph "Output Generation"
        JSONFile["Animation JSON<br/>.json format"]
        HTMLFile["Viewer HTML<br/>.html file"]
    end
    
    subgraph "Streaming Integration"
        StreamServer["WbMultimediaStreamingServer<br/>Live update provider"]
    end
    
    subgraph "Simulation Control"
        SimState["WbSimulationState<br/>Time & physics steps"]
        World["WbWorld<br/>Scene export"]
    end
    
    Recorder -->|"Creates for each trackable node"| Command
    Command -->|"Monitors"| Field
    Command -->|"Attached to"| Node
    Recorder -->|"Tracks labels from"| SupervisorUtils
    
    Recorder -->|"Writes updates to"| JSONFile
    Recorder -->|"Exports scene to"| HTMLFile
    World -->|"exportAsHtml()"| HTMLFile
    
    Recorder -->|"Responds to"| SimState
    SimState -->|"physicsStepEnded signal"| Recorder
    
    StreamServer -->|"initFromStreamingServer()"| Recorder
    StreamServer -->|"computeUpdateData()"| Recorder
    Recorder -->|"Returns JSON update"| StreamServer
```

**Sources:** [src/webots/engine/WbAnimationRecorder.hpp:67-129](), [src/webots/engine/WbAnimationRecorder.cpp:36-105](), [src/webots/gui/WbMultimediaStreamingServer.cpp:214-234]()

---

## Core Components

### WbAnimationRecorder

The `WbAnimationRecorder` singleton manages the entire recording lifecycle and output generation. It operates in two modes:

| Mode | Initialization | Purpose | Output |
|------|---------------|---------|--------|
| **Direct Recording** | `start(fileName)` | User-initiated recording from GUI or API | Standalone HTML5 animation file |
| **Streaming Mode** | `initFromStreamingServer()` | Provides live update data to web clients | JSON update strings on demand |

**Key Methods:**

| Method | Purpose | File Reference |
|--------|---------|---------------|
| `instance()` | Singleton accessor | [WbAnimationRecorder.cpp:183-189]() |
| `start(fileName)` | Begin recording to HTML5 file | [WbAnimationRecorder.cpp:420-439]() |
| `stop()` | End recording and finalize output | [WbAnimationRecorder.cpp:411-418]() |
| `startRecording(targetFile)` | Internal recording initialization | [WbAnimationRecorder.cpp:394-409]() |
| `stopRecording()` | Write final animation data and header | [WbAnimationRecorder.cpp:441-526]() |
| `populateCommands()` | Create `WbAnimationCommand` for all trackable nodes | [WbAnimationRecorder.cpp:243-280]() |
| `update()` | Capture frame data during physics steps | [WbAnimationRecorder.cpp:317-334]() |
| `computeUpdateData(force)` | Generate JSON update for current frame | [WbAnimationRecorder.cpp:336-392]() |

**Sources:** [src/webots/engine/WbAnimationRecorder.hpp:67-129](), [src/webots/engine/WbAnimationRecorder.cpp:181-527]()

### WbAnimationCommand

Each `WbAnimationCommand` instance monitors a specific `WbNode` and its relevant fields for changes. The system creates one command object per trackable node in the scene.

**Field Tracking:**

```mermaid
graph LR
    Command["WbAnimationCommand"]
    Node["WbNode instance"]
    Field1["WbField: translation"]
    Field2["WbField: rotation"]
    Field3["WbField: other fields"]
    
    Command -->|"mNode pointer"| Node
    Command -->|"mFields[name]"| Field1
    Command -->|"mFields[name]"| Field2
    Command -->|"mFields[name]"| Field3
    
    Field1 -->|"valueChanged signal"| Command
    Field2 -->|"valueChangedByOde signal"| Command
    Field3 -->|"valueChangedByWebots signal"| Command
    
    Command -->|"Emits: changed()"| Recorder["WbAnimationRecorder"]
```

**Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `n` | `const WbNode*` | Node to monitor |
| `fields` | `QStringList` | Field names to track |
| `saveInitialValue` | `bool` | Whether to capture initial state |

**Change Detection:**

The command connects to three field signals to detect any value modifications:
- `valueChanged` - User/API modifications
- `valueChangedByOde` - Physics engine updates
- `valueChangedByWebots` - Internal Webots changes

**Sources:** [src/webots/engine/WbAnimationRecorder.hpp:31-65](), [src/webots/engine/WbAnimationRecorder.cpp:36-105]()

---

## Recording Workflow

### Direct Recording Mode

**Sequence Diagram: HTML5 Animation Export**

```mermaid
sequenceDiagram
    participant User
    participant Recorder as WbAnimationRecorder
    participant World as WbWorld
    participant SimState as WbSimulationState
    participant Commands as WbAnimationCommand[]
    participant File as QFile
    
    User->>Recorder: start(fileName)
    Recorder->>World: exportAsHtml(fileName, true)
    World-->>Recorder: HTML template created
    Recorder->>Recorder: startRecording(jsonFileName)
    Recorder->>Recorder: populateCommands()
    Recorder->>Commands: Create WbAnimationCommand for each node
    Commands-->>Recorder: Commands connected to field signals
    Recorder->>SimState: Connect physicsStepEnded signal
    Recorder->>File: Open animation.json for writing
    
    loop Every Physics Step
        SimState->>Recorder: physicsStepEnded()
        Recorder->>Recorder: update()
        Recorder->>Recorder: Check if frame interval elapsed
        Recorder->>Commands: Query changed fields
        Commands-->>Recorder: Field values
        Recorder->>Recorder: computeUpdateData()
        Recorder->>File: Write JSON frame data
    end
    
    User->>Recorder: stop()
    Recorder->>Recorder: stopRecording()
    Recorder->>File: Read all frame data
    Recorder->>Recorder: Generate header with basicTimeStep
    Recorder->>Recorder: Generate initial state from mCommands
    Recorder->>File: Write complete JSON structure
    Recorder->>File: Close file
    Recorder-->>User: Animation exported to .html
```

**Frame Rate Control:**

The recorder respects the world's configured FPS setting to determine frame intervals:

```
frameInterval = 1000.0 / worldInfo->fps()
```

Frames are captured only when `currentTime - mLastUpdateTime >= frameInterval`, preventing excessive data generation.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:317-334](), [src/webots/engine/WbAnimationRecorder.cpp:420-439](), [src/webots/engine/WbAnimationRecorder.cpp:441-526]()

### Streaming Server Mode

In streaming mode, the recorder provides on-demand update data without writing to files:

**Streaming Integration Workflow**

```mermaid
graph TB
    StreamServer["WbMultimediaStreamingServer"]
    Recorder["WbAnimationRecorder"]
    Client["WebSocket Client"]
    
    StreamServer -->|"1. initFromStreamingServer()"| Recorder
    Recorder -->|"2. populateCommands()"| Recorder
    Recorder -->|"3. initalizedFromStreamingServer signal"| StreamServer
    
    Client -->|"4. Request update"| StreamServer
    StreamServer -->|"5. computeUpdateData()"| Recorder
    Recorder -->|"6. Return JSON string"| StreamServer
    StreamServer -->|"7. Send via WebSocket"| Client
    
    StreamServer -->|"8. cleanupFromStreamingServer()"| Recorder
    Recorder -->|"9. cleanCommands()"| Recorder
```

The streaming server calls `computeUpdateData()` to retrieve the current frame's changes as a JSON string, which is transmitted to connected web clients without file I/O.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:214-234](), [src/webots/engine/WbAnimationRecorder.hpp:75-77](), [src/webots/gui/WbMultimediaStreamingServer.cpp:214-226]()

---

## Animation Data Format

### JSON Structure

The exported animation file uses a structured JSON format with an initial state and frame-based updates:

**Complete Animation Structure**

```json
{
  "basicTimeStep": 32.0,
  "labelsIds": "id1;id2;id3",
  "frames": [
    {
      "time": 0,
      "updates": [
        {"id": 123, "translation": "0.0 0.0 0.0", "rotation": "0.0 1.0 0.0 0.0"}
      ]
    },
    {
      "time": 0.032,
      "updates": [
        {"id": 123, "translation": "0.1 0.0 0.0"}
      ],
      "labels": [
        {"id": "label1", "font": "Arial", ...}
      ]
    }
  ]
}
```

**Header Fields:**

| Field | Type | Purpose | Source |
|-------|------|---------|--------|
| `basicTimeStep` | number | Time step for animation playback | [WbAnimationRecorder.cpp:464]() |
| `labelsIds` | string | Semicolon-separated supervisor label IDs | [WbAnimationRecorder.cpp:473-482]() |
| `frames` | array | Sequence of timestamped updates | [WbAnimationRecorder.cpp:486]() |

**Frame Structure:**

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `time` | number | Yes | Simulation time in seconds |
| `updates` | array | Yes | Node field changes at this timestamp |
| `labels` | array | No | Supervisor label modifications |

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:441-526](), [src/webots/engine/WbAnimationRecorder.cpp:336-392]()

### Field Value Sanitization

The `WbAnimationCommand::sanitizeField()` method formats field values for JSON export with special handling for specific field types:

**Field Sanitization Table**

| Field Name | Field Type | Format | Precision | Example Output |
|------------|-----------|--------|-----------|----------------|
| `translation` | `WbSFVector3` | `"x y z"` | 0.0001 (4 decimals) | `"0.1234 0.0 0.5678"` |
| `rotation` | `WbSFRotation` | `"x y z angle"` | 0.0001 (4 decimals) | `"0.0 1.0 0.0 1.5708"` |
| `name`, `fogType` | `WbSFString` | Raw string | N/A | `"MyRobot"` |
| `coordIndex`, `normalIndex`, `texCoordIndex` | `WbMFInt` | Array `[i1,i2,...]` | Integer | `[0,1,2,-1]` |
| `url` | `WbMFString` | Array `["url1","url2"]` | N/A | `["texture.png"]` |
| Other fields | Generic | Quoted string | FLOAT_MAX | `"0.5"` |

**Delta Encoding Optimization:**

To reduce file size, translation and rotation values are rounded to 0.001 precision for comparison. Updates are only recorded when the rounded value differs from the previous frame:

```cpp
// Example from WbAnimationCommand::sanitizeField
const WbVector3 translationRounded = 
  WbVector3(ROUND(sfVector3->x(), 0.001), 
            ROUND(sfVector3->y(), 0.001), 
            ROUND(sfVector3->z(), 0.001));
if (translationRounded != mLastTranslation) {
  mLastTranslation = translationRounded;
  mChangedFromStart = true;
  // Export with 0.0001 precision
}
```

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:119-179](), [src/webots/engine/WbAnimationRecorder.cpp:33-34]()

---

## Node and Field Selection

### Trackable Nodes

The recorder automatically identifies nodes with fields that should be synchronized with web animations by calling `node->fieldsToSynchronizeWithW3d()` on each node in the scene tree.

**Node Population Logic:**

```mermaid
graph TB
    Start["populateCommands()"]
    GetNodes["Get all nodes: WbWorld::root()->subNodes(true)"]
    CheckUse{"Is USE node?"}
    GetFields["fields = node->fieldsToSynchronizeWithW3d()"]
    CheckEmpty{"fields.size() > 0?"}
    CreateCommand["Create WbAnimationCommand(node, fields)"]
    AddToList["Add to mCommands list"]
    ConnectSignals["Connect field value signals"]
    
    Start --> GetNodes
    GetNodes --> CheckUse
    CheckUse -->|"Yes"| Skip["Skip (DEF/USE handled in webots.min.js)"]
    CheckUse -->|"No"| GetFields
    GetFields --> CheckEmpty
    CheckEmpty -->|"Yes"| CreateCommand
    CheckEmpty -->|"No"| Skip
    CreateCommand --> AddToList
    AddToList --> ConnectSignals
    ConnectSignals --> CheckUse
```

**USE Node Handling:**

USE nodes (instances that reference a DEF node) are explicitly skipped during command population because the DEF/USE mechanism is handled by the web client (`webots.min.js`). Only DEF nodes and non-DEF/USE nodes are tracked.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:243-280](), [src/webots/engine/WbAnimationRecorder.cpp:248-254]()

### Supervisor Label Tracking

The recorder also monitors supervisor labels, which are dynamic text overlays created by supervisor controllers:

**Label Integration:**

```mermaid
graph LR
    Robots["WbWorld::robots()"]
    Robot["WbRobot (supervisor mode)"]
    SupervisorUtils["WbSupervisorUtilities"]
    Recorder["WbAnimationRecorder"]
    
    Robots -->|"For each robot"| Robot
    Robot -->|"robot->supervisor()"| SupervisorUtils
    SupervisorUtils -->|"labelsState()"| Recorder
    SupervisorUtils -->|"labelChanged signal"| Recorder
    Recorder -->|"addChangedLabelToList()"| ChangedLabels["mChangedLabels list"]
```

Labels are included in frame updates under the `"labels"` field when they change.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:263-272](), [src/webots/engine/WbAnimationRecorder.cpp:372-384]()

---

## Output File Generation

### Export Process

When `stopRecording()` is called, the recorder performs a multi-stage file assembly:

**File Assembly Stages:**

| Stage | Action | File Reference |
|-------|--------|---------------|
| 1. Read Updates | Load all frame data written during recording | [WbAnimationRecorder.cpp:455-457]() |
| 2. Calculate Header | Compute `basicTimeStep` from world settings | [WbAnimationRecorder.cpp:463-465]() |
| 3. Extract Labels | Collect unique label IDs from all frames | [WbAnimationRecorder.cpp:473-484]() |
| 4. Generate Initial State | Create frame 0 with initial values of changed nodes | [WbAnimationRecorder.cpp:488-499]() |
| 5. Write Complete JSON | Combine header + initial state + updates | [WbAnimationRecorder.cpp:460-507]() |

**Initial State Optimization:**

Only nodes that actually changed during the recording (`command->isChangedFromStart()`) have their initial state included in frame 0. This prevents bloating the file with static nodes.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:441-526]()

### HTML Template Export

Before starting JSON recording, the system exports an HTML template file using `WbWorld::exportAsHtml()`:

```cpp
// From WbAnimationRecorder::start()
const bool success = world->exportAsHtml(fileName, true);
if (!success)
  throw tr("HTML5 export failed");

startRecording(mAnimationFilename);
```

This creates a standalone HTML viewer that:
- Loads the `webots.min.js` library
- Embeds the 3D scene structure
- References the animation JSON file for playback

The animation JSON filename is automatically derived by replacing `.html` extension with `.json`.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:420-439](), [src/webots/engine/WbAnimationRecorder.cpp:424-432]()

---

## Implementation Details

### Memory Management

**Command Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Created: populateCommands()
    Created --> Connected: Connect field signals
    Connected --> Monitoring: Simulation running
    Monitoring --> Monitoring: Field changes trigger updateValue()
    Monitoring --> Disconnected: Node deleted or cleanCommands()
    Disconnected --> Deleted: delete command
    Deleted --> [*]
    
    note right of Monitoring
        Signals:
        - valueChanged
        - valueChangedByOde
        - valueChangedByWebots
    end note
    
    note right of Disconnected
        Handles:
        - WbNode::destroyed
        - Manual cleanup
    end note
```

**Node Deletion Handling:**

The recorder connects to each node's `destroyed` signal to remove associated commands when nodes are deleted from the scene:

```cpp
// From populateCommands()
connect(command->node(), &WbNode::destroyed, this, 
        &WbAnimationRecorder::updateCommandsAfterNodeDeletion);

// Cleanup removes command from lists and deletes it
void WbAnimationRecorder::updateCommandsAfterNodeDeletion(QObject *node) {
  // Remove from mCommands and mChangedCommands
  // Disconnect signals
  // Delete command
}
```

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:275-280](), [src/webots/engine/WbAnimationRecorder.cpp:303-315]()

### Error Handling

The recording system uses Qt's exception mechanism to propagate errors:

**Exception Scenarios:**

| Condition | Exception Message | Thrown From |
|-----------|-------------------|-------------|
| File cannot be opened | `"Cannot open HTML5 animation file '%1'"` | `startRecording()` |
| HTML export fails | `"HTML5 export failed"` | `start()` |
| Recorder already active | `"HTML5 animation recorder is enabled."` | `initFromStreamingServer()` |
| Streaming already initialized | `"Streaming server already initialized."` | `initFromStreamingServer()` |
| No animation content | Info log, not exception | `stopRecording()` |

All exceptions are caught at the public API level (`start()`, `stop()`) and converted to warning logs with user-friendly messages.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:394-409](), [src/webots/engine/WbAnimationRecorder.cpp:420-439](), [src/webots/engine/WbAnimationRecorder.cpp:411-418](), [src/webots/engine/WbAnimationRecorder.cpp:214-226]()

### Precision and Rounding

The system uses different precision levels for storage versus comparison:

**Precision Strategy:**

```mermaid
graph LR
    FieldValue["Field Value<br/>(double precision)"]
    
    ComparisonRound["Round to 0.001<br/>(3 decimals)"]
    StorageRound["Round to 0.0001<br/>(4 decimals)"]
    
    Compare["Compare with mLastTranslation"]
    Changed{"Changed?"}
    Export["Export to JSON"]
    
    FieldValue --> ComparisonRound
    ComparisonRound --> Compare
    Compare --> Changed
    Changed -->|"Yes"| StorageRound
    StorageRound --> Export
    Changed -->|"No"| Skip["Skip (no output)"]
```

**Rationale:**

- **Comparison precision (0.001):** Prevents micro-changes from physics engine floating-point variations from generating excessive updates
- **Storage precision (0.0001):** Provides sufficient accuracy for visual playback while keeping JSON compact

**Macro Definition:**

```cpp
#define ROUND(x, precision) (roundf((x) / precision) * precision)
```

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:33-34](), [src/webots/engine/WbAnimationRecorder.cpp:58-75](), [src/webots/engine/WbAnimationRecorder.cpp:126-150]()

---

## Integration Points

### Scene Graph Connection

The animation recorder integrates deeply with Webots' scene graph system:

**Key Integration Points:**

| Component | Integration Method | Purpose |
|-----------|-------------------|---------|
| `WbNode` | `fieldsToSynchronizeWithW3d()` | Identifies trackable fields per node type |
| `WbField` | Signal connections (valueChanged, etc.) | Detects field modifications |
| `WbWorld` | `exportAsHtml()` | Generates HTML template |
| `WbSimulationState` | `physicsStepEnded` signal | Triggers frame capture |
| `WbSupervisorUtilities` | `labelChanged` signal | Tracks supervisor labels |

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:243-280](), [src/webots/engine/WbAnimationRecorder.cpp:402-409]()

### Multimedia Streaming Server Integration

The `WbMultimediaStreamingServer` uses the animation recorder to provide real-time update data:

**Server Method Calls:**

```cpp
// Initialize recorder for streaming
void WbMultimediaStreamingServer::sendWorldToClient(QWebSocket *client) {
  WbAnimationRecorder::instance()->initFromStreamingServer();
  // ... send initial world data ...
}

// Get current frame update
QString updateData = WbAnimationRecorder::instance()->computeUpdateData();
client->sendTextMessage(updateData);

// Cleanup on disconnect
WbAnimationRecorder::instance()->cleanupFromStreamingServer();
```

The recorder maintains state between `initFromStreamingServer()` and `cleanupFromStreamingServer()` calls, allowing multiple update requests.

**Sources:** [src/webots/engine/WbAnimationRecorder.cpp:214-234](), [src/webots/engine/WbAnimationRecorder.hpp:75-77]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/.gitignore](bin/.gitignore)
- [dependencies/.clang-format-6](dependencies/.clang-format-6)
- [dependencies/.clang-format-9](dependencies/.clang-format-9)
- [projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py](projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py)
- [scripts/converter/convert_forest_flu.py](scripts/converter/convert_forest_flu.py)
- [scripts/converter/convert_nue_to_enu_rub_to_flu.py](scripts/converter/convert_nue_to_enu_rub_to_flu.py)
- [tests/sources/test_clang_format.py](tests/sources/test_clang_format.py)
- [tests/sources/test_cppcheck.py](tests/sources/test_cppcheck.py)
- [tests/sources/test_header_version.py](tests/sources/test_header_version.py)
- [tests/sources/test_license.py](tests/sources/test_license.py)
- [tests/sources/test_pep8.py](tests/sources/test_pep8.py)
- [tests/sources/test_textures.py](tests/sources/test_textures.py)

</details>



## Purpose and Scope

This document describes the development infrastructure supporting the Webots codebase, including code quality assurance tools, automated testing systems, and developer utilities. The infrastructure ensures code consistency, correctness, and maintainability across the project's multi-language codebase (C, C++, Python, Java, MATLAB).

For information about:
- CI/CD pipelines and continuous integration workflows: see [CI/CD Pipeline](#6.2)
- Test suite architecture and test execution: see [Testing Framework](#6.3)
- Build configuration and package generation: see [Build System](#6.4)

---

## Infrastructure Overview

The development infrastructure consists of three primary layers:

```mermaid
graph TB
    subgraph "Code Quality Layer"
        ClangFormat["clang-format<br/>C/C++ Style Enforcement"]
        Cppcheck["cppcheck<br/>Static Analysis"]
        LicenseCheck["License Checker<br/>Apache 2.0 Headers"]
        PEP8["Python Style<br/>pycodestyle + pyflakes"]
        TextureVal["Texture Validator<br/>Image Properties"]
        HeaderCheck["Header Version<br/>VRML Version Checking"]
    end
    
    subgraph "Automation Layer"
        GHA["GitHub Actions<br/>Multi-platform CI"]
        AppVeyor["AppVeyor<br/>Windows CI"]
        TestRunner["Test Runner<br/>Automated Execution"]
    end
    
    subgraph "Developer Tools"
        Converters["Conversion Scripts<br/>Coordinate Systems"]
        BuildScripts["Build Scripts<br/>Cross-platform Compilation"]
        Utilities["Developer Utilities<br/>Code Maintenance"]
    end
    
    ClangFormat --> TestRunner
    Cppcheck --> TestRunner
    LicenseCheck --> TestRunner
    PEP8 --> TestRunner
    TextureVal --> TestRunner
    HeaderCheck --> TestRunner
    
    TestRunner --> GHA
    TestRunner --> AppVeyor
    
    GHA --> Utilities
    AppVeyor --> Utilities
    Converters --> Utilities
    BuildScripts --> Utilities
```

**Sources:** [tests/sources/test_cppcheck.py:1-208](), [tests/sources/test_clang_format.py:1-166](), [tests/sources/test_license.py:1-199](), [tests/sources/test_pep8.py:1-190](), [tests/sources/test_textures.py:1-161](), [tests/sources/test_header_version.py:1-98]()

---

## Code Quality Assurance Tools

### Overview

Code quality is enforced through automated validation tools integrated into the test suite. Each tool validates specific aspects of code correctness, style, and licensing compliance.

```mermaid
graph LR
    Sources["Source Files<br/>C/C++/Python/Java"]
    
    subgraph "Validation Pipeline"
        Style["Style Validation<br/>clang-format<br/>pycodestyle"]
        Static["Static Analysis<br/>cppcheck<br/>pyflakes"]
        License["License Check<br/>Apache 2.0"]
        Resources["Resource Validation<br/>Textures<br/>Headers"]
    end
    
    Report["Test Report<br/>Pass/Fail + Details"]
    
    Sources --> Style
    Sources --> Static
    Sources --> License
    Sources --> Resources
    
    Style --> Report
    Static --> Report
    License --> Report
    Resources --> Report
```

**Sources:** [tests/sources/test_cppcheck.py:25-67](), [tests/sources/test_clang_format.py:28-51](), [tests/sources/test_license.py:85-163]()

---

### clang-format: C/C++ Code Style Enforcement

The `test_clang_format.py` module enforces consistent code formatting for C, C++, and shader files using LLVM's ClangFormat tool.

**Test Class:** `TestClangFormat`

**Key Methods:**
- `test_clang_format_is_correctly_installed()` - Verifies ClangFormat installation and configuration file presence
- `test_sources_are_clang_format_compliant()` - Validates all source files against style rules

**Configuration Files:**
- `dependencies/.clang-format-9` - ClangFormat 9 configuration
- `dependencies/.clang-format-6` - ClangFormat 6 configuration (legacy)

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `ColumnLimit` | 128 | Maximum line length |
| `IndentWidth` | 2 | Indentation size |
| `PointerAlignment` | Right | Pointer/reference alignment (`int *ptr`) |
| `NamespaceIndentation` | All | Indent all namespace content |
| `AllowShortFunctionsOnASingleLine` | InlineOnly | Only inline functions on single line |
| `BreakBeforeBraces` | Attach | Opening brace on same line |

**Validated Directories:**
```python
directories = [
    'include/controller',
    'projects',
    'resources/projects',
    'resources/wren/shaders',
    'tests',
    'include/wren',
    'src/controller/c',
    'src/controller/cpp',
    'src/controller/launcher',
    'src/license/sign',
    'src/webots',
    'src/wren'
]
```

**Skipped Directories:**
```python
skippedPaths = [
    'projects/robots/gctronic/e-puck/transfer',
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba',
    'projects/robots/robotis/darwin-op/libraries',
    'src/webots/external'
]
```

**Validation Process:**

```mermaid
sequenceDiagram
    participant Test as "test_clang_format.py"
    participant ClangFmt as "clang-format"
    participant File as "Source File"
    
    Test->>Test: "Walk directory tree"
    Test->>Test: "Filter by extension<br/>[c, h, cpp, hpp, vert, frag]"
    Test->>Test: "Skip excluded paths"
    
    loop "For each source file"
        Test->>ClangFmt: "_runClangFormat(file)"
        ClangFmt-->>Test: "Formatted output"
        Test->>File: "Read original content"
        File-->>Test: "Original content"
        Test->>Test: "Generate diff"
        alt "Diff exists"
            Test->>Test: "FAIL: Report diff"
        else "No diff"
            Test->>Test: "PASS"
        end
    end
```

**Sources:** [tests/sources/test_clang_format.py:28-166](), [dependencies/.clang-format-9:1-89](), [dependencies/.clang-format-6:1-88]()

---

### cppcheck: Static Analysis

The `test_cppcheck.py` module performs comprehensive static analysis on C and C++ code using Cppcheck.

**Test Class:** `TestCppCheck`

**Key Methods:**
- `setUp()` - Configures platform-specific defines and version information
- `test_cppcheck_is_correctly_installed()` - Verifies Cppcheck installation
- `run_cppcheck()` - Executes Cppcheck and validates output
- `add_source_files()` - Builds list of files to check
- `test_sources_with_cppcheck()` - Validates core Webots sources
- `test_projects_with_cppcheck()` - Validates project sources

**Platform Configuration:**

```python
if (sys.platform.startswith('linux')):
    self.platformOptions = ' -D__linux__'
elif (sys.platform.startswith('win32')):
    self.platformOptions = ' -D_WIN32'
else:
    self.platformOptions = ' -D__APPLE__'
```

**Core Sources Analysis:**

| Source Directory | Purpose |
|-----------------|---------|
| `src/webots` | Main application code |
| `src/wren` | WREN rendering engine |
| `src/controller/c` | C controller API |
| `src/controller/cpp` | C++ controller API |
| `src/controller/launcher` | Controller launcher |
| `resources/projects` | Built-in project resources |

**Cppcheck Command Structure:**

```bash
cppcheck 
  --platform=native 
  --enable=warning,style,performance,portability 
  --inconclusive 
  -q 
  --library=qt 
  -j [CPU_COUNT]
  --inline-suppr 
  --suppress=invalidPointerCast 
  --suppress=useStlAlgorithm 
  --suppress=uninitMemberVar
  --suppress=noCopyConstructor 
  --suppress=noOperatorEq 
  --check-level=exhaustive  # CI only
  --output-file="cppcheck_report.txt"
  -I[INCLUDE_DIRS]
  [SOURCE_FILES]
```

**Suppressed Warnings:**

| Suppression ID | Reason |
|---------------|--------|
| `invalidPointerCast` | Intentional low-level casts in ODE integration |
| `useStlAlgorithm` | Code clarity preference over STL algorithms |
| `uninitMemberVar` | False positives in Qt initialization |
| `noCopyConstructor` | Not required for all classes |
| `noOperatorEq` | Not required for all classes |
| `strdupCalled` | POSIX function usage is intentional |
| `unknownMacro` | Qt and custom macros |
| `duplInheritedMember` | Intentional overriding |
| `constParameterCallback` | Callback signatures dictated by APIs |

**Modified Files Optimization:**

When `tests/sources/modified_files.txt` exists, only modified files are checked, significantly reducing CI execution time:

```python
modified_files = os.path.join(self.WEBOTS_HOME, 'tests', 'sources', 'modified_files.txt')
if os.path.isfile(modified_files):
    with open(modified_files, 'r') as file:
        for line in file:
            line = line.strip()
            extension = os.path.splitext(line)[1][1:].lower()
            if extension not in self.extensions:
                continue
            # Process only modified files
```

**Sources:** [tests/sources/test_cppcheck.py:25-208]()

---

### License Checker: Apache 2.0 Compliance

The `test_license.py` module ensures all source files contain the correct Apache 2.0 license header with the current year.

**Test Class:** `TestLicense`

**License Templates:**

The checker validates three license header formats:

**C/C++ Block Comment Format:**
```c
/*
 * Copyright 1996-20XX Cyberbotics Ltd.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     https://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
```

**C++ Line Comment Format:**
```cpp
// Copyright 1996-20XX Cyberbotics Ltd.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     https://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.
```

**Python/Makefile Hash Comment Format:**
```python
# Copyright 1996-20XX Cyberbotics Ltd.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
```

**Year Calculation:**

The year is automatically calculated from the version string:

```python
with open(os.path.join(WEBOTS_HOME, 'resources', 'version.txt'), 'r') as file:
    version = file.readlines()[0].strip()

year = int(version[1:5])
if version[-1] == 'a':  # Alpha version
    year -= 1
```

**File Extension Mapping:**

| Extension | License Format |
|-----------|---------------|
| `.c`, `.h` | C block comment |
| `.cpp`, `.hpp`, `.java` | C++ line comment |
| `.py`, `Makefile` | Python hash comment |

**Python Shebang Handling:**

The checker handles optional Python shebangs:

```python
PYTHON_OPTIONAL_HEADERS = [
    '#!/usr/bin/env python2',
    '#!/usr/bin/env python3',
    '#!/usr/bin/env python',
]

# Shebang is stripped before license validation
for pythonHeader in PYTHON_OPTIONAL_HEADERS:
    if content.startswith(pythonHeader + '\n'):
        content = content[len(pythonHeader):].lstrip('\n')
```

**Excluded Files:**

| File | Reason |
|------|--------|
| `src/controller/c/sha1.c` | Third-party implementation |
| `src/controller/c/sha1.h` | Third-party implementation |
| `projects/robots/robotis/darwin-op/plugins/remote_controls/robotis-op2_tcpip/stb_image.h` | Third-party library |
| `projects/robots/gctronic/e-puck/controllers/e-puck2_server/play_melody.*` | Third-party code |
| `scripts/packaging/iscc_formatter.c` | Tool-specific file |

**Sources:** [tests/sources/test_license.py:1-199]()

---

### Python Style Checker: PEP8 Compliance

The `test_pep8.py` module validates Python code against PEP8 style guidelines and performs static analysis using `pycodestyle` and `pyflakes`.

**Test Class:** `TestCodeFormat`

**Validation Tools:**

| Tool | Purpose | Error Codes |
|------|---------|-------------|
| `pycodestyle` | Style checking | `W*` (warnings), `E*` (errors) |
| `pyflakes` | Static analysis | `F*` (flakes) |

**Configuration:**

```python
checker = pycodestyle.StyleGuide(
    quiet=True,
    paths=self.files,
    reporter=CustomReport,
)
checker.options.max_line_length = 128
```

**Custom Reporter:**

The `CustomReport` class extends `pycodestyle.StandardReport` to collect and format errors:

```python
class CustomReport(pycodestyle.StandardReport):
    results = []
    
    def get_file_results(self):
        if self._deferred_print:
            self._deferred_print.sort()
            for line_number, offset, code, text, _ in self._deferred_print:
                self.results.append({
                    'path': self.filename,
                    'row': self.line_offset + line_number,
                    'col': offset + 1,
                    'code': code,
                    'text': text,
                })
        return self.file_errors
```

**Flakes Reporter:**

The `FlakesReporter` class handles syntax errors and flake warnings:

```python
class FlakesReporter(Reporter):
    def __init__(self):
        self.error = ''
    
    def syntaxError(self, filename, msg, lineno, offset, text):
        line = text.splitlines()[-1]
        if offset is not None:
            offset = offset - (len(text) - len(line))
        self.error += '%s:%d: %s\n' % (filename, lineno, msg)
        self.error += line + '\n'
        if offset is not None:
            self.error += ' ' * (offset + 1) + '^\n'
    
    def flake(self, message):
        self.error += str(message) + '\n'
```

**Python Version Handling:**

```python
if sys.version_info[0] < 3:
    with open(filePath) as file:
        if file.readline().startswith('#!/usr/bin/env python3'):
            continue  # Skip Python 3 files when running Python 2
```

**Excluded Directories:**

```python
skippedDirectories = [
    '.git',
    'dependencies',
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba',
    'projects/robots/robotis/darwin-op/libraries/python'
]
```

**Sources:** [tests/sources/test_pep8.py:1-190]()

---

### Texture Validator

The `test_textures.py` module validates texture image files for correct dimensions, profiles, and uniqueness.

**Test Class:** `TestTextures`

**Validation Rules:**

```mermaid
graph TD
    Texture["Texture Image<br/>.png or .jpg"]
    
    DimCheck["Dimension Check<br/>Power of 2"]
    ProfileCheck["ICC Profile Check<br/>No profile allowed"]
    UniqueCheck["Uniqueness Check<br/>No duplicates"]
    
    Pass["✓ Valid Texture"]
    Fail["✗ Validation Error"]
    
    Texture --> DimCheck
    Texture --> ProfileCheck
    Texture --> UniqueCheck
    
    DimCheck -->|"Width & Height<br/>are powers of 2"| Pass
    DimCheck -->|"Not power of 2"| Fail
    
    ProfileCheck -->|"No ICC profile"| Pass
    ProfileCheck -->|"Has ICC profile"| Fail
    
    UniqueCheck -->|"Unique content"| Pass
    UniqueCheck -->|"Duplicate found"| Fail
```

**Test Methods:**

1. **`test_textures_dimensions_are_power_of_two()`**

Validates that texture dimensions are powers of two for GPU compatibility:

```python
def is_perfect_power_of_two(a):
    assert isinstance(a, int)
    while a % 2 == 0:
        a = a / 2
    if a == 1:
        return True
    return False

for texture in self.textures:
    im = Image.open(texture)
    self.assertTrue(
        is_perfect_power_of_two(im.size[0]) and is_perfect_power_of_two(im.size[1]),
        msg='texture "%s": dimension is not a power of two: (%d, %d)' % 
            (texture, im.size[0], im.size[1])
    )
```

2. **`test_textures_profile()`**

Ensures textures do not contain ICC color profiles to reduce file size:

```python
for texture in self.textures:
    im = Image.open(texture)
    self.assertTrue(
        im.info.get("icc_profile") is None,
        msg='texture "%s" contains an ICC profile' % (texture)
    )
```

3. **`test_textures_uniqueness()`**

Prevents duplicate textures to minimize repository size:

```python
for texture in self.textures:
    for comparedTexture in toCompare:
        self.assertTrue(
            # filecmp is fast but gives false positive, check hash too
            (filecmp.cmp(texture, comparedTexture) and 
             cmpHash(texture, comparedTexture)) is False,
            msg='texture "%s" and "%s" are equal' % 
                (texture, comparedTexture)
        )
```

**Hash Comparison Function:**

```python
def cmpHash(file1, file2):
    """Compare the hash of two files."""
    hash1 = hashlib.md5()
    with open(file1, 'rb') as f:
        hash1.update(f.read())
        hash1 = hash1.hexdigest()
    hash2 = hashlib.md5()
    with open(file2, 'rb') as f:
        hash2.update(f.read())
        hash2 = hash2.hexdigest()
    return hash1 == hash2
```

**Allowed Duplicate Textures:**

```python
duplicatedTextures = [
    'mybot.png',
    'soccer_quarter.jpg',
    'pingpong_logo.jpg',
    'conveyor_belt.png',
    'line.png',
    'floor.png',
    'small_residential_tower_balcony_base_color.jpg',
    # ... specific building textures
]
```

**Excluded Paths:**

```python
duplicatedTexturePaths = [
    'projects/samples/robotbenchmark',  # Don't modify robotbenchmark
    'projects/objects/buildings/protos/textures/colored_textures'
]
```

**Texture Collection:**

Textures are collected from specific directories, excluding non-texture images:

```python
for directory in ['projects', 'resources']:
    for rootPath, dirNames, fileNames in os.walk(os.path.join(WEBOTS_HOME, directory)):
        for fileName in fnmatch.filter(fileNames, '*.png'):
            image = os.path.join(rootPath, fileName)
            if not ('controllers' in image or 'docs' in image or 
                    'icons' in image or 'libraries' in image or 
                    'plugins' in image):
                self.textures.append(image)
```

**Sources:** [tests/sources/test_textures.py:1-161]()

---

### Header Version Checker

The `test_header_version.py` module validates that PROTO files, world files, and project files contain the correct version header matching the current Webots release.

**Test Class:** `TestHeaderVersion`

**Validated File Types:**

| File Type | Extension | Expected Header Format |
|-----------|-----------|------------------------|
| PROTO files | `.proto` | `#VRML_SIM [VERSION] utf8` |
| World files | `.wbt` | `#VRML_SIM [VERSION] utf8` |
| Project files | `.wbproj` | `Webots Project File version [VERSION]` |

**Version Extraction:**

```python
with open(os.path.join(WEBOTS_HOME, 'resources', 'version.txt')) as file:
    content = file.read()
    self.version = content.splitlines()[0].strip().split()[0]
```

**Git Integration:**

For `.wbproj` files, the checker only validates files tracked by Git:

```python
for fileName in fnmatch.filter(fileNames, '*.wbproj'):
    projFile = os.path.join(rootPath, fileName)
    # Only check files that aren't ignored by git
    if subprocess.run(['git', 'check-ignore', '-q', projFile]).returncode != 0:
        self.files.append((projFile, 'Webots Project File version %s' % self.version))
```

**Ignored Files:**

```python
IGNORED_PROTOS = [
    'projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba/aseba/clients/studio/plugins/ThymioVPL/UsageProfile.proto',
    'projects/samples/tutorials/protos/FourWheelsRobot.proto',
    'tests/protos/protos/Bc21bCameraProto.proto',
    'resources/templates/protos/template.proto'
]

IGNORED_WORLDS = [
    'tests/protos/worlds/backward_compability_enu_flu.wbt',
    'tests/cache/worlds/backwards_compatibility.wbt'
]
```

**Validation Process:**

```python
def test_header_version(self):
    for currentFile in self.files:
        fileToTest = currentFile[0]
        with open(fileToTest) as file:
            content = file.read()
            if content == '':
                continue
            line = content.splitlines()[0].strip()
            self.assertTrue(
                line.startswith(currentFile[1]),
                msg='Wrong header in file: "%s"' % fileToTest
            )
```

**Sources:** [tests/sources/test_header_version.py:1-98]()

---

## Developer Utilities

### Coordinate System Conversion Scripts

Webots provides conversion scripts for migrating content between different coordinate system conventions.

#### NUE/RUB to ENU/FLU Converter

The `convert_nue_to_enu_rub_to_flu.py` script converts world files from NUE (North-Up-East) to ENU (East-North-Up) coordinate system and PROTO files from RUB (x-Right, y-Up, z-Back) to FLU (x-Forward, y-Left, z-Up).

**Purpose:** Ensures compatibility between R2021a and R2022b releases.

**Conversion Operations:**

| Field Type | Original (RUB/NUE) | Converted (FLU/ENU) |
|------------|-------------------|---------------------|
| `translation` | `[Vx, Vy, Vz]` | `[-Vz, -Vx, Vy]` |
| `rotation` | `[Rx, Ry, Rz, Ra]` | `[-Rz, -Rx, Ry, Ra]` |
| `position` (Viewpoint) | `[Px, Py, Pz]` | `[-Pz, -Px, Py]` |
| `size` | `[Vx, Vy, Vz]` | `[Vz, Vx, Vy]` |
| `corners` | `[Vx, Vy]` | `[Vy, Vx]` |
| `startingAngle` | `Angle` | `Angle - π*sign(Angle)` |

**Object Rotation Lists:**

Objects requiring specific rotations on z-axis:

```python
objects_pi = [
    'StraightRoadSegment', 'WoodenChair', 'Fork', 'Door', 
    'Television', 'CardboardBox', 'Cabinet', 'BusStop', 
    'AdvertisingBoard', 'Bench', 'TrashBin', ...
]

objects_pi_2 = [
    'Floor', 'Bed', 'PedestrianCrossing', 'RectangleArena', 
    'PlatformCart', 'Crossroad', 'Auditorium', ...
]

objects_minus_pi_2 = [
    'Forest', 'HighwayPole', 'Knife', 'Fridge', 'Oven', 
    'Armchair', 'FastFoodRestaurant', 'Sofa', ...
]
```

**Rotation Conversion:**

```python
def convert_orientation(rotation_angle_axis, ROTATION):
    ROTATION_MATRIX = transforms3d.euler.euler2mat(
        ROTATION[0], ROTATION[1], ROTATION[2], 'rxyz'
    )
    
    rotation_angle_axis = [float(value) for value in rotation_angle_axis]
    orientation = transforms3d.axangles.axangle2mat(
        rotation_angle_axis[:3], rotation_angle_axis[3]
    )
    
    new_rotation = ROTATION_MATRIX @ orientation
    new_rotation_axis, new_rotation_angle = transforms3d.axangles.mat2axangle(
        new_rotation
    )
    vector = new_rotation_axis.tolist()
    vector.append(new_rotation_angle)
    return vector
```

**Mesh Geometry Conversion:**

```python
def convert_mesh(geometry_points, ROTATION):
    ROTATION_MATRIX = transforms3d.euler.euler2mat(
        ROTATION[0], ROTATION[1], ROTATION[2], 'rxyz'
    )
    
    for i in range(0, len(geometry_points), 3):
        translation = geometry_points[i:i + 3]
        translation = [float(value) for value in translation]
        new_point = (ROTATION_MATRIX @ np.array(translation)).flatten()
        new_point_cleaned = clean_vector(new_point, decimals=6, round_option=True)
        geometry_points[i:i + 3] = new_point_cleaned
    return geometry_points
```

**Vector Cleaning:**

```python
def clean_vector(vector, decimals=4, zero_one_decimals=None, round_option=False):
    if zero_one_decimals is None:
        zero_one_decimals = int(0.7 * decimals)
    
    for id, value in enumerate(vector):
        if abs(value) < 1 / (10**zero_one_decimals):
            vector[id] = 0
        elif abs(value - 1) < 1 / (10**zero_one_decimals):
            vector[id] = 1
        elif abs(value + 1) < 1 / (10**zero_one_decimals):
            vector[id] = -1
        elif round_option:
            vector[id] = round(vector[id], decimals)
        
        if id == 3 and vector[id] == 0:
            vector = None  # Remove rotation with angle 0
    
    return vector
```

**Manual Conversion Requirements:**

The script provides warnings for fields requiring manual conversion:

- **JointParameters without axis:** Must add default axis values
  - `SliderJoint`: `axis 1 0 0`
  - `HingeJoint`: `axis 0 -1 0`
- **inertiaMatrix:** Transform from `[I11, I22, I33, I12, I13, I23]` to `[I33, I11, I22, I13, -I23, -I12]`
- **Extrusion:** May require manual crossSection field adjustment
- **Plane:** Requires z-axis rotation of -π/2
- **ElevationGrid:** Requires y-translation and height line inversion

**Usage Modes:**

| Mode | Description |
|------|-------------|
| `all` | Convert and clean files from RUB to FLU |
| `clean` | Delete useless lines (zero rotations, excessive precision) |
| `specific` | Convert only specific fields (customizable) |

**Sources:** [scripts/converter/convert_nue_to_enu_rub_to_flu.py:1-484]()

---

#### Forest FLU Converter

The `convert_forest_flu.py` script converts `.forest` files to FLU coordinate system for compatibility with the R2022a Forest PROTO.

**Conversion:**

```python
def convert_forest(filename):
    for line in fileinput.input(filename, inplace=True):
        vector = [float(x) for x in re.compile('\n|,| ').split(line) if is_number(x)]
        vector = [vector[0], vector[2], vector[1]]  # Swap Y and Z
        
        vector_str = [str(i) for i in vector]
        line = ','.join(vector_str) + '\n'
        print('{}'.format(line), end='')
```

**Usage:**

```bash
# Single file
python convert_forest_flu.py path/to/file.forest

# Directory (set foldername variable)
python convert_forest_flu.py
```

**Sources:** [scripts/converter/convert_forest_flu.py:1-70]()

---

## Integration with CI/CD

The code quality tools are integrated into the CI/CD pipeline through test execution:

```mermaid
graph TB
    PR["Pull Request"] --> ModifiedFiles["Generate modified_files.txt"]
    Schedule["Nightly Schedule"] --> FullScan["Full Source Scan"]
    
    ModifiedFiles --> SourceTests["tests_sources.yml"]
    FullScan --> SourceTests
    
    subgraph "Source Tests Execution"
        SourceTests --> ClangFormat["test_clang_format.py"]
        SourceTests --> Cppcheck["test_cppcheck.py"]
        SourceTests --> License["test_license.py"]
        SourceTests --> PEP8["test_pep8.py"]
        SourceTests --> Textures["test_textures.py"]
        SourceTests --> HeaderVersion["test_header_version.py"]
    end
    
    ClangFormat --> Report["Test Report"]
    Cppcheck --> Report
    License --> Report
    PEP8 --> Report
    Textures --> Report
    HeaderVersion --> Report
    
    Report --> Pass["✓ All Checks Passed"]
    Report --> Fail["✗ Checks Failed<br/>Block Merge"]
```

**Modified Files Optimization:**

When testing pull requests, the system generates `tests/sources/modified_files.txt` containing only changed files, allowing selective validation:

```python
modified_files = os.path.join(self.WEBOTS_HOME, 'tests', 'sources', 'modified_files.txt')
if os.path.isfile(modified_files):
    # Only process modified files
    with open(modified_files, 'r') as file:
        for line in file:
            line = line.strip()
            # Process only relevant files
```

This optimization significantly reduces CI execution time for large pull requests.

**Sources:** [tests/sources/test_cppcheck.py:70-97](), [tests/sources/test_clang_format.py:92-123]()

---

## Quality Metrics Summary

| Tool | Validated Files | Primary Checks | Skipped Patterns |
|------|----------------|----------------|------------------|
| **clang-format** | C/C++/Shaders | Style compliance | External libraries, build dirs |
| **cppcheck** | C/C++ sources | Static analysis warnings | External code, platform-specific |
| **License Checker** | All source files | Apache 2.0 header + year | Third-party code |
| **PEP8** | Python files | Style + static analysis | Python 3 files in Py2, third-party |
| **Texture Validator** | PNG/JPG textures | Dimensions, profiles, uniqueness | Icons, docs, controllers |
| **Header Version** | PROTO/WBT/WBPROJ | Version string match | Template files, test fixtures |

**Sources:** [tests/sources/test_cppcheck.py:99-203](), [tests/sources/test_clang_format.py:52-161](), [tests/sources/test_license.py:164-194](), [tests/sources/test_pep8.py:164-185](), [tests/sources/test_textures.py:103-156](), [tests/sources/test_header_version.py:81-93]()

---

# Page: Code Quality Assurance

# Code Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py](projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py)
- [scripts/converter/convert_forest_flu.py](scripts/converter/convert_forest_flu.py)
- [scripts/converter/convert_nue_to_enu_rub_to_flu.py](scripts/converter/convert_nue_to_enu_rub_to_flu.py)
- [tests/sources/test_clang_format.py](tests/sources/test_clang_format.py)
- [tests/sources/test_cppcheck.py](tests/sources/test_cppcheck.py)
- [tests/sources/test_header_version.py](tests/sources/test_header_version.py)
- [tests/sources/test_license.py](tests/sources/test_license.py)
- [tests/sources/test_pep8.py](tests/sources/test_pep8.py)
- [tests/sources/test_textures.py](tests/sources/test_textures.py)

</details>



## Purpose and Scope

This document describes the automated code quality assurance infrastructure in the Webots codebase. It covers the static analysis tools, code formatters, license validators, and asset validators that ensure consistent code quality across all contributions. For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#6.2). For details on the broader testing framework including API and world tests, see [Testing Framework](#6.3).

## Overview

The Webots project maintains code quality through five primary validation tools that are automatically executed during development and in continuous integration. These tools enforce coding standards, detect potential bugs, validate licensing compliance, and ensure asset integrity across C/C++, Python, Java, and asset files.

**Sources:** [tests/sources/test_cppcheck.py:1-208](), [tests/sources/test_clang_format.py:1-166](), [tests/sources/test_license.py:1-199](), [tests/sources/test_pep8.py:1-190](), [tests/sources/test_textures.py:1-161]()

## Quality Assurance Architecture

```mermaid
graph TB
    subgraph "Source Code Validators"
        Cppcheck["Cppcheck<br/>tests/sources/test_cppcheck.py"]
        ClangFormat["ClangFormat<br/>tests/sources/test_clang_format.py"]
        License["License Checker<br/>tests/sources/test_license.py"]
        PEP8["PEP8/Pyflakes<br/>tests/sources/test_pep8.py"]
    end
    
    subgraph "Asset Validators"
        Textures["Texture Validator<br/>tests/sources/test_textures.py"]
        Headers["Header Version<br/>tests/sources/test_header_version.py"]
    end
    
    subgraph "Source Files"
        CPP["C/C++ Sources<br/>src/webots, src/wren<br/>src/controller"]
        Python["Python Sources<br/>controllers, scripts<br/>tests"]
        ProtoWorld["PROTO/World Files<br/>.proto, .wbt, .wbproj"]
        Images["Texture Files<br/>.png, .jpg"]
    end
    
    Cppcheck --> CPP
    ClangFormat --> CPP
    License --> CPP
    License --> Python
    PEP8 --> Python
    Headers --> ProtoWorld
    Textures --> Images
    
    CPP -.modified_files.txt.-> Cppcheck
    CPP -.modified_files.txt.-> ClangFormat
```

**Sources:** [tests/sources/test_cppcheck.py:25-208](), [tests/sources/test_clang_format.py:28-166](), [tests/sources/test_license.py:85-195](), [tests/sources/test_pep8.py:142-186](), [tests/sources/test_textures.py:69-157](), [tests/sources/test_header_version.py:42-94]()

## Static Analysis with Cppcheck

### Purpose

Cppcheck performs static analysis on C and C++ source code to detect bugs, undefined behavior, dangerous coding constructs, and portability issues without executing the code.

### Implementation

The `TestCppCheck` class in [tests/sources/test_cppcheck.py:25-208]() validates two separate code domains with distinct configurations:

| Test Method | Source Directories | Purpose |
|-------------|-------------------|---------|
| `test_sources_with_cppcheck()` | `src/webots`, `src/wren`, `src/controller` | Core Webots C/C++ code |
| `test_projects_with_cppcheck()` | `projects/*` | Robot controllers and sample code |

**Sources:** [tests/sources/test_cppcheck.py:99-204]()

### Configuration Details

```mermaid
graph LR
    Setup["setUp()"] --> Platform["Detect Platform<br/>__linux__, _WIN32, __APPLE__"]
    Platform --> Version["Read Version<br/>resources/version.txt"]
    Version --> Options["Build Platform Options<br/>-D flags"]
    
    Test["test_sources_with_cppcheck()"] --> ModFiles["Check modified_files.txt"]
    ModFiles --> |exists| Incremental["Add only modified files"]
    ModFiles --> |missing| Full["Add all source directories"]
    Incremental --> Command["Build cppcheck command"]
    Full --> Command
    Command --> Execute["Run cppcheck"]
    Execute --> Report["Check cppcheck_report.txt"]
```

**Sources:** [tests/sources/test_cppcheck.py:28-66](), [tests/sources/test_cppcheck.py:68-98]()

### Command Line Arguments

The cppcheck command is constructed with these key parameters:

- **Platform-specific defines**: `-D__linux__`, `-D_WIN32`, or `-D__APPLE__` set in `setUp()` based on `sys.platform` [tests/sources/test_cppcheck.py:33-42]()
- **Parallel execution**: `-j %s` using `multiprocessing.cpu_count()` [tests/sources/test_cppcheck.py:148]()
- **Check level**: `--check-level=exhaustive` in CI, otherwise suppress `normalCheckLevelMaxBranches` [tests/sources/test_cppcheck.py:152](), [tests/sources/test_cppcheck.py:196]()
- **Suppressed warnings**: `invalidPointerCast`, `useStlAlgorithm`, `uninitMemberVar`, `noCopyConstructor`, `noOperatorEq`, `strdupCalled`, `unknownMacro`, `duplInheritedMember`, `constParameterCallback` [tests/sources/test_cppcheck.py:149-151](), [tests/sources/test_cppcheck.py:193-195]()

**Sources:** [tests/sources/test_cppcheck.py:146-161](), [tests/sources/test_cppcheck.py:191-203]()

### Incremental Analysis

When `tests/sources/modified_files.txt` exists, only modified files matching the extensions `['c', 'h', 'cpp', 'hpp', 'cc', 'hh', 'c++', 'h++']` are analyzed, significantly reducing execution time during development.

**Sources:** [tests/sources/test_cppcheck.py:32](), [tests/sources/test_cppcheck.py:68-97]()

## Code Formatting with ClangFormat

### Purpose

ClangFormat enforces consistent code style across all C/C++ and shader source files. The tool uses the `.clang-format` configuration file in the repository root to define the project's coding style.

### Implementation

The `TestClangFormat` class in [tests/sources/test_clang_format.py:28-166]() validates formatting compliance:

```mermaid
graph TB
    Setup["setUp()"] --> Env["Read CLANG_FORMAT env var<br/>default: 'clang-format'"]
    
    Test["test_sources_are_clang_format_compliant()"] --> BuildList["Build Source File List"]
    BuildList --> ModFiles{"modified_files.txt<br/>exists?"}
    ModFiles --> |yes| FilterMod["Filter modified files<br/>by extension & directory"]
    ModFiles --> |no| WalkDirs["Walk all directories<br/>skip blacklisted paths"]
    
    FilterMod --> Process["Process Each File"]
    WalkDirs --> Process
    
    Process --> Format["Run clang-format -style=file"]
    Format --> Compare["difflib.context_diff<br/>formatted vs original"]
    Compare --> Check{"Differences<br/>found?"}
    Check --> |yes| Fail["Test Failure<br/>with diff output"]
    Check --> |no| Pass["Continue"]
```

**Sources:** [tests/sources/test_clang_format.py:31-161]()

### Validated Files

The formatter checks files in these directories with extensions `['c', 'h', 'cpp', 'hpp', 'cc', 'hh', 'c++', 'h++', 'vert', 'frag']`:

- `include/controller`, `include/wren`
- `src/controller/c`, `src/controller/cpp`, `src/controller/launcher`
- `src/webots`, `src/wren`
- `projects`, `resources/projects`
- `resources/wren/shaders`
- `tests`

**Sources:** [tests/sources/test_clang_format.py:54-67](), [tests/sources/test_clang_format.py:92]()

### Skipped Paths

External dependencies and auto-generated code are excluded:

- `projects/robots/gctronic/e-puck/transfer`
- `projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba`
- `projects/robots/robotis/darwin-op/libraries/*`
- `src/webots/external`
- All `build`, `python`, and `java` directories

**Sources:** [tests/sources/test_clang_format.py:68-88]()

### Execution Flow

For each validated file, the test:
1. Executes `clang-format -style=file` via `subprocess.check_output()` [tests/sources/test_clang_format.py:38]()
2. Performs UTF-8 decoding of formatted output [tests/sources/test_clang_format.py:152]()
3. Compares formatted output with original using `difflib.context_diff()` [tests/sources/test_clang_format.py:152-153]()
4. Fails with diff output if any differences exist [tests/sources/test_clang_format.py:157-160]()

**Sources:** [tests/sources/test_clang_format.py:36-39](), [tests/sources/test_clang_format.py:148-160]()

## License Compliance Validation

### Purpose

The license checker ensures all source files contain the correct Apache 2.0 license header with the appropriate copyright year range.

### License Header Formats

The test validates three header formats based on file type:

| File Type | Comment Style | Template Variable |
|-----------|---------------|-------------------|
| `.c`, `.h` | `/* ... */` block | `APACHE2_LICENSE_C` |
| `.cpp`, `.hpp`, `.java` | `//` line comments | `APACHE2_LICENSE_CPP` |
| `.py`, `Makefile` | `#` line comments | `APACHE2_LICENSE_PYTHON` |

**Sources:** [tests/sources/test_license.py:34-76]()

### Year Calculation

The copyright year is dynamically calculated from `resources/version.txt`:

```python
with open(os.path.join(WEBOTS_HOME, 'resources', 'version.txt'), 'r') as file:
    version = file.readlines()[0].strip()

year = int(version[1:5])
if version[-1] == 'a':
    year -= 1
```

This ensures "Copyright 1996-20XX" is updated to the current development year. For alpha versions (ending in 'a'), the year is decremented by one.

**Sources:** [tests/sources/test_license.py:27-32]()

### Validation Flow

```mermaid
graph TB
    Setup["setUp()"] --> Walk["Walk Source Directories"]
    Walk --> Filter["Filter by Extensions<br/>*.c, *.cpp, *.h, *.hpp, *.py, *.java, Makefile"]
    Filter --> Skip["Skip Blacklisted<br/>Paths & Files"]
    
    Test["test_sources_have_license()"] --> Iterate["For Each Source File"]
    Iterate --> Read["Read File Content"]
    Read --> CheckType{"File Type?"}
    
    CheckType --> |.c/.h| ValidateC["Validate APACHE2_LICENSE_C<br/>at start of file"]
    CheckType --> |.cpp/.hpp/.java| ValidateCPP["Validate APACHE2_LICENSE_CPP<br/>at start of file"]
    CheckType --> |.py/Makefile| StripShebang["Strip Optional Shebang<br/>#!/usr/bin/env python*"]
    
    StripShebang --> ValidatePy["Validate APACHE2_LICENSE_PYTHON<br/>at start of file"]
    
    ValidateC --> Assert["Assert License Present"]
    ValidateCPP --> Assert
    ValidatePy --> Assert
```

**Sources:** [tests/sources/test_license.py:88-195]()

### Skipped Directories and Files

External libraries and third-party code are excluded:

- `src/webots/external`
- `projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba`
- `projects/robots/mobsya/thymio/libraries/dashel*`
- `projects/robots/robotis/darwin-op/libraries/*`
- Individual files like `src/controller/c/sha1.c`, `stb_image.h`

**Sources:** [tests/sources/test_license.py:102-131]()

## Python Style Validation

### Purpose

Python code quality is enforced through two complementary tools:
- **pycodestyle**: Checks PEP8 style compliance (warning and error codes)
- **pyflakes**: Detects logical errors like unused imports, undefined names, and syntax errors

### Implementation

The `TestCodeFormat` class in [tests/sources/test_pep8.py:142-186]() validates all Python files in the repository:

```mermaid
graph TB
    Setup["setUp()"] --> Walk["Walk WEBOTS_HOME"]
    Walk --> Filter["Filter *.py files"]
    Filter --> Skip["Skip Blacklisted<br/>Directories"]
    Skip --> Python2["Skip Python3-only files<br/>in Python 2"]
    
    TestPEP8["test_pep8_conformance()"] --> Pycodestyle["pycodestyle.StyleGuide<br/>CustomReport"]
    Pycodestyle --> MaxLine["max_line_length = 128"]
    MaxLine --> CheckStyle["Check Style Errors"]
    CheckStyle --> AssertStyle["Assert total_errors == 0"]
    
    TestPEP8 --> Pyflakes["Iterate Files"]
    Pyflakes --> CheckFlakes["checkFlakesPath()<br/>FlakesReporter"]
    CheckFlakes --> AssertFlakes["Assert no errors"]
```

**Sources:** [tests/sources/test_pep8.py:145-186]()

### Pycodestyle Configuration

- **Max line length**: 128 characters [tests/sources/test_pep8.py:172]()
- **Report format**: Custom `CustomReport` class aggregates errors with file path, line, column, error code, and message [tests/sources/test_pep8.py:109-140]()

### Pyflakes Error Detection

The `checkFlakes()` function compiles Python source to AST and runs `checker.Checker()`:

1. Compile source to AST with `compile(codeString, filename, "exec", _ast.PyCF_ONLY_AST)` [tests/sources/test_pep8.py:70]()
2. Handle syntax errors and encoding issues [tests/sources/test_pep8.py:71-86]()
3. Run `checker.Checker(tree, filename)` [tests/sources/test_pep8.py:88]()
4. Sort and report messages [tests/sources/test_pep8.py:89-91]()

**Sources:** [tests/sources/test_pep8.py:66-106]()

### FlakesReporter Custom Reporter

The `FlakesReporter` class accumulates error messages:

- `unexpectedError()`: Handles decoding failures
- `syntaxError()`: Formats syntax errors with line and caret position
- `flake()`: Appends warning messages

**Sources:** [tests/sources/test_pep8.py:41-64]()

### Skipped Directories

- `.git`
- `dependencies`
- `projects/robots/mobsya/thymio/controllers/thymio2_aseba/aseba`
- `projects/robots/robotis/darwin-op/libraries/python`

**Sources:** [tests/sources/test_pep8.py:32-38]()

## Asset Validation

### Texture Validation

The `TestTextures` class in [tests/sources/test_textures.py:69-161]() ensures texture assets meet technical requirements:

```mermaid
graph TB
    Setup["setUp()"] --> Find["Find *.png and *.jpg<br/>in projects/ and resources/"]
    Find --> FilterOut["Filter Out Non-Textures<br/>controllers, docs, icons,<br/>libraries, plugins, web"]
    
    TestDims["test_textures_dimensions_are_power_of_two()"] --> CheckDims["For Each Texture"]
    CheckDims --> OpenImg["PIL.Image.open()"]
    OpenImg --> ValidateDims["Assert width & height<br/>are powers of 2"]
    
    TestProfile["test_textures_profile()"] --> CheckProfile["For Each Texture"]
    CheckProfile --> CheckICC["Assert icc_profile == None"]
    
    TestUnique["test_textures_uniqueness()"] --> Compare["Compare All Pairs"]
    Compare --> FastCmp["filecmp.cmp()<br/>fast comparison"]
    FastCmp --> |matches| HashCmp["cmpHash()<br/>MD5 verification"]
    HashCmp --> |equal| FailDup["Fail: Duplicate Texture"]
```

**Sources:** [tests/sources/test_textures.py:72-157]()

#### Dimension Requirements

All textures must have width and height as powers of 2 (e.g., 128, 256, 512, 1024):

```python
def is_perfect_power_of_two(a):
    assert isinstance(a, int)
    while a % 2 == 0:
        a = a / 2
    if a == 1:
        return True
    return False
```

**Sources:** [tests/sources/test_textures.py:103-119]()

#### ICC Profile Prohibition

Textures must not contain embedded ICC color profiles to ensure consistent rendering across platforms. The test checks `im.info.get("icc_profile")` is `None`.

**Sources:** [tests/sources/test_textures.py:121-135]()

#### Uniqueness Validation

The test detects duplicate textures using two-stage comparison:
1. Fast comparison with `filecmp.cmp()` [tests/sources/test_textures.py:154]()
2. Hash verification with `cmpHash()` using MD5 to avoid false positives [tests/sources/test_textures.py:56-66](), [tests/sources/test_textures.py:154]()

Certain textures are explicitly allowed to be duplicated, such as small building textures and empty skybox bottoms, listed in `duplicatedTextures` and `duplicatedTexturePaths`.

**Sources:** [tests/sources/test_textures.py:25-53](), [tests/sources/test_textures.py:137-156]()

### Header Version Validation

The `TestHeaderVersion` class in [tests/sources/test_header_version.py:42-94]() ensures version consistency across PROTO, world, and project files:

| File Type | Expected Header Format | Example |
|-----------|----------------------|---------|
| `.proto` | `#VRML_SIM %s utf8` | `#VRML_SIM R2023b utf8` |
| `.wbt` | `#VRML_SIM %s utf8` | `#VRML_SIM R2023b utf8` |
| `.wbproj` | `Webots Project File version %s` | `Webots Project File version R2023b` |

The version string is extracted from `resources/version.txt` without the revision number.

**Sources:** [tests/sources/test_header_version.py:45-79]()

#### Ignored Files

Certain files are excluded from version checks:
- Tutorial templates: `resources/templates/protos/template.proto`
- Test files: `tests/protos/worlds/backward_compability_enu_flu.wbt`
- Backward compatibility tests: `tests/cache/worlds/backwards_compatibility.wbt`

**Sources:** [tests/sources/test_header_version.py:23-33]()

#### Git-Aware Validation

For `.wbproj` files, only files tracked by git are validated using `subprocess.run(['git', 'check-ignore', '-q', projFile])` to check if the file is ignored.

**Sources:** [tests/sources/test_header_version.py:73-79]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as CI/CD Pipeline
    participant Tests as Quality Tests
    participant Report as Test Reports
    
    Dev->>Git: Commit Changes
    Git->>CI: Trigger Workflow
    CI->>CI: Generate modified_files.txt
    CI->>Tests: Run test_cppcheck.py
    Tests->>Tests: Incremental Analysis<br/>on Modified Files
    Tests->>Report: cppcheck_report.txt
    
    CI->>Tests: Run test_clang_format.py
    Tests->>Tests: Check Formatting<br/>on Modified Files
    Tests->>Report: Diff Output
    
    CI->>Tests: Run test_license.py
    Tests->>Tests: Validate Headers
    Tests->>Report: License Errors
    
    CI->>Tests: Run test_pep8.py
    Tests->>Tests: Style & Flakes Check
    Tests->>Report: PEP8 Errors
    
    CI->>Tests: Run test_textures.py
    Tests->>Tests: Validate Assets
    Tests->>Report: Texture Errors
    
    CI->>Tests: Run test_header_version.py
    Tests->>Tests: Check PROTO/World Headers
    Tests->>Report: Version Errors
    
    Report->>CI: Aggregate Results
    CI->>Dev: Pass/Fail Status
```

**Sources:** [tests/sources/test_cppcheck.py:51-66](), [tests/sources/test_clang_format.py:146-161]()

## Integration with CI/CD

All quality assurance tests are executed as part of the `tests_sources.yml` GitHub Actions workflow. The workflow:

1. Generates `tests/sources/modified_files.txt` containing paths of modified files for incremental analysis
2. Executes each test module using Python's `unittest` framework
3. Fails the build if any test assertions fail
4. Provides detailed error output including file paths, line numbers, and specific violations

For complete CI/CD pipeline details, see [CI/CD Pipeline](#6.2).

**Sources:** [tests/sources/test_cppcheck.py:70-72](), [tests/sources/test_clang_format.py:93-96]()

## Running Tests Locally

All quality tests can be executed locally using Python's unittest framework:

```bash
# Set WEBOTS_HOME environment variable
export WEBOTS_HOME=/path/to/webots

# Run individual test modules
python tests/sources/test_cppcheck.py
python tests/sources/test_clang_format.py
python tests/sources/test_license.py
python tests/sources/test_pep8.py
python tests/sources/test_textures.py
python tests/sources/test_header_version.py

# Run all source tests
python -m unittest discover tests/sources/
```

For incremental testing during development, create `tests/sources/modified_files.txt` with relative paths of changed files to significantly reduce execution time.

**Sources:** [tests/sources/test_cppcheck.py:206-207](), [tests/sources/test_clang_format.py:164-165](), [tests/sources/test_license.py:197-198](), [tests/sources/test_pep8.py:188-189](), [tests/sources/test_textures.py:159-160](), [tests/sources/test_header_version.py:96-97]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_suite_linux.yml](.github/workflows/test_suite_linux.yml)
- [.github/workflows/test_suite_linux_develop.yml](.github/workflows/test_suite_linux_develop.yml)
- [.github/workflows/test_suite_mac.yml](.github/workflows/test_suite_mac.yml)
- [.github/workflows/test_suite_mac_develop.yml](.github/workflows/test_suite_mac_develop.yml)
- [.github/workflows/test_suite_windows.yml](.github/workflows/test_suite_windows.yml)
- [.github/workflows/test_suite_windows_develop.yml](.github/workflows/test_suite_windows_develop.yml)
- [.github/workflows/tests_doc.yml](.github/workflows/tests_doc.yml)
- [.github/workflows/tests_sources.yml](.github/workflows/tests_sources.yml)
- [.github/workflows/tests_sources_with_latest_cppcheck.yml](.github/workflows/tests_sources_with_latest_cppcheck.yml)
- [bin/.gitignore](bin/.gitignore)
- [dependencies/.clang-format-6](dependencies/.clang-format-6)
- [dependencies/.clang-format-9](dependencies/.clang-format-9)
- [src/webots/scene_tree/WbPhysicsViewer.cpp](src/webots/scene_tree/WbPhysicsViewer.cpp)
- [src/webots/scene_tree/WbPhysicsViewer.hpp](src/webots/scene_tree/WbPhysicsViewer.hpp)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) pipeline for Webots, explaining how automated testing, building, and release management are implemented across multiple platforms. For information about the testing framework details, see [Testing Framework](#6.2).

## Overview

Webots maintains a robust CI/CD pipeline using GitHub Actions to ensure code quality, consistent builds, and reliable releases across Linux, macOS, and Windows platforms. The pipeline automatically validates code changes, runs tests, and creates distribution packages.

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push (tags)"]
        Schedule["Daily Schedule"]
    end
    
    subgraph "CI Processes"
        CodeQuality["Code Quality Checks"]
        Build["Build Process"]
        TestSuite["Test Suite"]
        DocTests["Documentation Tests"]
        WorldTests["World Tests"]
    end
    
    subgraph "CD Processes"
        ReleaseBuilds["Platform Packages"]
        PublishRelease["GitHub Release"]
    end
    
    PR --> CodeQuality
    PR --> Build
    PR --> TestSuite
    PR --> DocTests
    PR --> WorldTests
    
    Push --> ReleaseBuilds
    Push --> PublishRelease
    
    Schedule --> CodeQuality
    Schedule --> Build
    Schedule --> TestSuite
    Schedule --> DocTests
    Schedule --> WorldTests
    Schedule --> ReleaseBuilds
    Schedule --> PublishRelease
    
    CodeQuality -.-> Build
    Build --> TestSuite
    Build --> WorldTests
    TestSuite --> ReleaseBuilds
    WorldTests --> ReleaseBuilds
    ReleaseBuilds --> PublishRelease
```

Sources: [.github/workflows/test_suite_linux.yml](), [.github/workflows/test_suite_mac.yml](), [.github/workflows/test_suite_windows.yml](), [.github/workflows/tests_sources.yml](), [.github/workflows/tests_doc.yml]()

## Workflow Organization

The CI/CD pipeline is organized into several GitHub Actions workflows based on platform and testing type:

```mermaid
flowchart LR
    subgraph "Platform Workflows"
        Linux["test_suite_linux.yml"]
        macOS["test_suite_mac.yml"]
        Windows["test_suite_windows.yml"]
    end
    
    subgraph "Additional Workflows"
        Sources["tests_sources.yml"]
        Doc["tests_doc.yml"]
        DevBranch["*_develop.yml"]
    end
    
    subgraph "Trigger Types"
        PR["PR Labels"]
        Scheduled["Daily Schedule"]
        TagPush["Version Tags"]
    end
    
    PR --> Linux & macOS & Windows & Sources & Doc
    Scheduled --> Linux & macOS & Windows & Sources & Doc & DevBranch
    TagPush --> Linux & macOS & Windows
```

Sources: [.github/workflows/test_suite_linux.yml](), [.github/workflows/test_suite_windows.yml](), [.github/workflows/test_suite_mac.yml](), [.github/workflows/test_suite_linux_develop.yml](), [.github/workflows/test_suite_mac_develop.yml](), [.github/workflows/test_suite_windows_develop.yml]()

### Workflow Triggers

The CI/CD workflows are triggered by:

1. **Pull Requests**: When a PR is opened, synchronized, reopened, or labeled/unlabeled
2. **Daily Schedule**: Automatic runs at specific times (usually 22:00-23:00 UTC)
3. **Tag Pushes**: When tags matching `nightly_*` or `R20*` patterns are pushed

Special PR labels determine which tests run:
- `test webots build`: Triggers only a build test
- `test distribution`: Builds distribution packages
- `test suite`: Runs the full test suite
- `test suite mac`: Runs the test suite on macOS
- `test worlds`: Runs world tests
- `test sources`: Runs source code quality tests

Sources: [.github/workflows/test_suite_linux.yml:3-12](), [.github/workflows/test_suite_mac.yml:3-12](), [.github/workflows/test_suite_windows.yml:3-12](), [.github/workflows/tests_sources.yml:3-9]()

## Platform-Specific Workflows

### Linux Workflow Structure

```mermaid
flowchart TD
    subgraph "Linux CI/CD Jobs"
        wbBuild["webots-build"]
        build["build"]
        testSuite["test-suite"]
        testWorlds["test-worlds"]
        deleteArtifacts["delete-artifacts"]
    end
    
    wbBuild --> build
    build --> |"Upload artifacts"| testSuite
    build --> |"Upload artifacts"| testWorlds
    testSuite --> deleteArtifacts
    testWorlds --> deleteArtifacts
    
    subgraph "build Job Steps"
        checkout["Checkout code"]
        installDeps["Install dependencies"]
        setVersion["Set commit SHA in version"]
        createPackage["Create distribution package"]
        publishRelease["Publish GitHub release"]
    end
    
    subgraph "test-suite Job Steps"
        checkoutTest["Checkout code"]
        downloadArtifact["Download artifacts"]
        extractWebots["Extract Webots"]
        runTests["Run test suite"]
    end
    
    build --> checkout
    checkout --> installDeps
    installDeps --> setVersion
    setVersion --> createPackage
    createPackage --> publishRelease
    
    testSuite --> checkoutTest
    checkoutTest --> downloadArtifact
    downloadArtifact --> extractWebots
    extractWebots --> runTests
```

Sources: [.github/workflows/test_suite_linux.yml:20-174]()

### macOS Workflow Structure

The macOS workflow follows a similar structure to Linux but with platform-specific installation steps:

```mermaid
flowchart TD
    subgraph "macOS CI/CD Jobs"
        wbBuild["webots-build"]
        build["build"]
        testSuite["test-suite"]
        deleteArtifacts["delete-artifacts"]
    end
    
    wbBuild --> build
    build --> |"Upload artifacts"| testSuite
    testSuite --> deleteArtifacts
    
    subgraph "macOS-specific Steps"
        installBrew["Install brew dependencies"]
        installQT["Install Qt dependencies"]
        createDMG["Create DMG package"]
        mountDMG["Mount DMG for testing"]
    end
    
    build --> installBrew
    installBrew --> installQT
    installQT --> createDMG
    testSuite --> mountDMG
```

Sources: [.github/workflows/test_suite_mac.yml:17-112]()

### Windows Workflow Structure

The Windows workflow has additional setup for MSYS2 and Visual Studio:

```mermaid
flowchart TD
    subgraph "Windows CI/CD Jobs"
        wbBuild["webots-build"]
        build["build"]
        testSuite["test-suite"]
        deleteArtifacts["delete-artifacts"]
    end
    
    wbBuild --> build
    build --> |"Upload artifacts"| testSuite
    testSuite --> deleteArtifacts
    
    subgraph "Windows-specific Steps"
        setupMSYS["Setup MSYS2"]
        installVS["Install Visual Studio"]
        installJava["Install OpenJDK"]
        createEXE["Create Windows installer"]
    end
    
    build --> setupMSYS
    setupMSYS --> installVS
    installVS --> installJava
    installJava --> createEXE
```

Sources: [.github/workflows/test_suite_windows.yml:20-170]()

## Code Quality Tests

The code quality tests ensure adherence to coding standards, license requirements, and other quality metrics.

```mermaid
flowchart TD
    subgraph "Source Code Tests"
        cppcheck["test_cppcheck.py"]
        clangFormat["test_clang_format.py"]
        license["test_license.py"]
        headerVersion["test_header_version.py"]
        textures["test_textures.py"]
    end
    
    subgraph "Checks"
        style["Code Style"]
        static["Static Analysis"]
        licenseHeader["License Headers"]
        versionHeader["Version Headers"]
        textureProps["Texture Properties"]
    end
    
    clangFormat --> style
    cppcheck --> static
    license --> licenseHeader
    headerVersion --> versionHeader
    textures --> textureProps
```

Sources: [.github/workflows/tests_sources.yml:32-74](), [tests/sources/test_cppcheck.py](), [tests/sources/test_clang_format.py](), [tests/sources/test_license.py](), [tests/sources/test_header_version.py](), [tests/sources/test_textures.py]()

### Cppcheck Analysis

Cppcheck performs static analysis on C/C++ code. The implementation:

1. Verifies Cppcheck installation
2. Defines what directories to check and which to skip
3. Runs Cppcheck with customized parameters
4. Reports any errors found

Sources: [tests/sources/test_cppcheck.py:25-163]()

### Clang Format Verification

Clang Format ensures consistent code style:

1. Uses a standardized `.clang-format` configuration file
2. Applies formatting rules to source files
3. Compares formatted output with original source
4. Fails if any differences are detected

Sources: [tests/sources/test_clang_format.py:27-161](), [dependencies/.clang-format-9]()

### License Header Checking

Ensures all source files have the proper license header with the current year:

1. Scans source files in specified directories
2. Verifies they start with the correct Apache 2.0 license header
3. Adapts to different file types (C/C++/Python)

Sources: [tests/sources/test_license.py:85-194]()

### Version Header Verification

Checks that PROTO, world, and project files have the correct Webots version header:

1. Extracts version from `resources/version.txt`
2. Verifies headers in `.proto`, `.wbt`, and `.wbproj` files
3. Ensures they contain the correct version string

Sources: [tests/sources/test_header_version.py:42-93]()

## Test Suite Execution

The test suite is executed on each platform to validate the core functionality of Webots.

### Test Suite Structure

The test suite is organized by functionality and runs on all supported platforms:

```mermaid
flowchart TD
    TestSuite["test_suite.py"]
    
    subgraph "Test Categories"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        Functional["Functional Tests"]
        Regression["Regression Tests"]
    end
    
    TestSuite --> Unit
    TestSuite --> Integration
    TestSuite --> Functional
    TestSuite --> Regression
    
    subgraph "Platform Execution"
        Linux["Ubuntu 22.04/24.04"]
        macOS["macOS 14"]
        Windows["Windows 2019"]
    end
    
    Unit & Integration & Functional & Regression --> Linux & macOS & Windows
```

Sources: [.github/workflows/test_suite_linux.yml:90-121](), [.github/workflows/test_suite_mac.yml:77-100](), [.github/workflows/test_suite_windows.yml:96-152]()

### World Testing

World tests validate Webots world files:

1. Loads world files to check for warnings or errors
2. Ensures worlds are properly updated
3. Validates the asset cache system

Sources: [.github/workflows/test_suite_linux.yml:128-162]()

## Continuous Deployment

The CD process automatically builds and publishes release packages whenever a tag is pushed or on nightly schedules.

### Build Process

```mermaid
flowchart TD
    subgraph "Package Creation"
        LinuxPkg["Linux Package Creation"]
        macOSPkg["macOS Package Creation"]
        WindowsPkg["Windows Package Creation"]
    end
    
    subgraph "Linux Packages"
        Tarball["Tarball (.tar.bz2)"]
        DEB["Debian Package (.deb)"]
        Snap["Snap Package"]
    end
    
    subgraph "Release Assets"
        GitHubRelease["GitHub Release"]
        Assets["Release Assets"]
    end
    
    LinuxPkg --> Tarball & DEB & Snap
    macOSPkg --> DMG["macOS Disk Image (.dmg)"]
    WindowsPkg --> EXE["Windows Installer (.exe)"]
    
    Tarball & DEB & Snap & DMG & EXE --> Assets
    Assets --> GitHubRelease
```

Sources: [.github/workflows/test_suite_linux.yml:57-69](), [.github/workflows/test_suite_mac.yml:52-61](), [.github/workflows/test_suite_windows.yml:77-89]()

### Release Publishing

The release process automatically:

1. Sets the version information based on the git commit and date
2. Creates platform-specific packages
3. Creates or updates a GitHub release
4. Uploads the built packages as release assets

Sources: [.github/workflows/test_suite_linux.yml:69-70](), [.github/workflows/test_suite_mac.yml:57-61](), [.github/workflows/test_suite_windows.yml:85-89]()

## Platform-Specific Build Dependencies

Each platform requires specific dependencies for building and testing Webots.

### Linux Dependencies

```mermaid
flowchart TD
    LinuxDeps["Linux Dependencies"]
    
    subgraph "Required Packages"
        Compilation["Compilation Dependencies"]
        Runtime["Runtime Dependencies"]
        Testing["Test Dependencies"]
        Optional["Optional Dependencies"]
    end
    
    LinuxDeps --> Compilation & Runtime & Testing & Optional
    
    Compilation --> Runtime
    
    subgraph "Compilation Tools"
        Compilers["gcc, g++, make"]
        Libraries["OpenGL, Qt libraries"]
        Python["Python 3.7-3.10"]
    end
    
    Compilation --> Compilers & Libraries & Python
```

Sources: [scripts/install/linux_compilation_dependencies.sh](), [scripts/install/linux_runtime_dependencies.sh](), [scripts/install/linux_test_dependencies.sh](), [scripts/install/linux_optional_compilation_dependencies.sh]()

### macOS Dependencies

```mermaid
flowchart TD
    MacDeps["macOS Dependencies"]
    
    subgraph "Required Tools"
        Brew["Homebrew packages"]
        Qt["Qt 6.5.3"]
        Python["Python 3.11"]
    end
    
    MacDeps --> Brew & Qt & Python
    
    subgraph "Packaging Tools"
        DMGTools["appdmg"]
        SwigTools["swig"]
    end
    
    Brew --> DMGTools & SwigTools
```

Sources: [.github/workflows/test_suite_mac.yml:39-45](), [scripts/install/qt_mac_installer.sh]()

### Windows Dependencies

```mermaid
flowchart TD
    WinDeps["Windows Dependencies"]
    
    subgraph "Environment"
        MSYS2["MSYS2"]
        MinGW["MinGW-w64"]
        VisualStudio["Visual Studio"]
    end
    
    WinDeps --> MSYS2 & VisualStudio
    MSYS2 --> MinGW
    
    subgraph "Required Packages"
        GCC["GCC Compiler"]
        Qt["Qt 6"]
        Python["Python 3.11"]
        Java["OpenJDK 18"]
    end
    
    MinGW --> GCC & Qt
    WinDeps --> Python & Java
```

Sources: [.github/workflows/test_suite_windows.yml:62-74](), [scripts/install/msys64_installer.sh]()

## Development Branch CI

Separate workflows run on the `develop` branch to continuously test development versions:

```mermaid
flowchart LR
    Schedule["Daily Schedule"]
    
    subgraph "Develop Branch Workflows"
        LinuxDev["test_suite_linux_develop.yml"]
        macOSDev["test_suite_mac_develop.yml"]
        WindowsDev["test_suite_windows_develop.yml"]
    end
    
    Schedule --> LinuxDev & macOSDev & WindowsDev
    
    subgraph "Development Testing"
        BuildDev["Build develop branch"]
        TestDev["Test develop branch"]
        PackageDev["Create develop packages"]
    end
    
    LinuxDev & macOSDev & WindowsDev --> BuildDev --> TestDev --> PackageDev
```

Sources: [.github/workflows/test_suite_linux_develop.yml](), [.github/workflows/test_suite_mac_develop.yml](), [.github/workflows/test_suite_windows_develop.yml]()

## Advanced Source Testing

Special workflows run additional source code quality tests with the latest tools:

```mermaid
flowchart LR
    Schedule["Daily Schedule"]
    
    LatestCppcheck["tests_sources_with_latest_cppcheck.yml"]
    
    Schedule --> LatestCppcheck
    
    subgraph "Latest Tool Testing"
        InstallLatest["Install latest cppcheck"]
        RunAnalysis["Run with latest version"]
        CheckBackcompat["Check for new warnings"]
    end
    
    LatestCppcheck --> InstallLatest --> RunAnalysis --> CheckBackcompat
```

Sources: [.github/workflows/tests_sources_with_latest_cppcheck.yml]()

## Concurrency Management

To prevent resource conflicts, the workflows use GitHub Actions' concurrency features:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This ensures that:
1. Only one instance of a workflow runs for a specific branch/reference
2. Running workflows are canceled when a new commit is pushed to the same branch

Sources: [.github/workflows/test_suite_linux.yml:13-16](), [.github/workflows/test_suite_mac.yml:13-16](), [.github/workflows/test_suite_windows.yml:13-16](), [.github/workflows/tests_sources.yml:15-18]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_suite_linux.yml](.github/workflows/test_suite_linux.yml)
- [.github/workflows/test_suite_linux_develop.yml](.github/workflows/test_suite_linux_develop.yml)
- [.github/workflows/test_suite_mac.yml](.github/workflows/test_suite_mac.yml)
- [.github/workflows/test_suite_mac_develop.yml](.github/workflows/test_suite_mac_develop.yml)
- [.github/workflows/test_suite_windows.yml](.github/workflows/test_suite_windows.yml)
- [.github/workflows/test_suite_windows_develop.yml](.github/workflows/test_suite_windows_develop.yml)
- [.github/workflows/tests_doc.yml](.github/workflows/tests_doc.yml)
- [.github/workflows/tests_sources.yml](.github/workflows/tests_sources.yml)
- [.github/workflows/tests_sources_with_latest_cppcheck.yml](.github/workflows/tests_sources_with_latest_cppcheck.yml)
- [projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py](projects/vehicles/worlds/sumo_interface_example_net/generate_route_file.py)
- [scripts/converter/convert_forest_flu.py](scripts/converter/convert_forest_flu.py)
- [scripts/converter/convert_nue_to_enu_rub_to_flu.py](scripts/converter/convert_nue_to_enu_rub_to_flu.py)
- [src/webots/scene_tree/WbPhysicsViewer.cpp](src/webots/scene_tree/WbPhysicsViewer.cpp)
- [src/webots/scene_tree/WbPhysicsViewer.hpp](src/webots/scene_tree/WbPhysicsViewer.hpp)
- [tests/sources/test_clang_format.py](tests/sources/test_clang_format.py)
- [tests/sources/test_cppcheck.py](tests/sources/test_cppcheck.py)
- [tests/sources/test_header_version.py](tests/sources/test_header_version.py)
- [tests/sources/test_license.py](tests/sources/test_license.py)
- [tests/sources/test_pep8.py](tests/sources/test_pep8.py)
- [tests/sources/test_textures.py](tests/sources/test_textures.py)

</details>



The Webots Testing Framework is a comprehensive system designed to validate and ensure the quality of the Webots robotics simulator. It consists of automated tests covering code quality, API functionality, physics simulation, rendering, and other core aspects of the platform. This document explains how the testing framework is structured, how to use it, and how it operates internally.

## Architecture Overview

The testing framework is built around a central test suite runner that orchestrates different types of tests. It leverages Webots' own simulation capabilities to test itself by running special test worlds and using supervisor controllers to validate expected behaviors.

```mermaid
flowchart TD
    subgraph "Test Execution System"
        TestSuite["Test Suite Runner<br>(test_suite.py)"]
        Command["Command Runner<br>(command.py)"]
        OutputMonitor["Output Monitor<br>(test_suite.py)"]
        TmpCounter["World Counter<br>(world_counter.txt)"]
        IndexManager["Test Index Manager<br>(worlds_index.txt)"]
    end
    
    subgraph "Test Groups"
        ApiTests["API Tests"]
        PhysicsTests["Physics Tests"]
        ParserTests["Parser Tests"]
        ProtosTests["PROTOS Tests"]
        RenderingTests["Rendering Tests"]
        CacheTests["Cache Tests"]
        OtherTests["Other API Tests"]
    end
    
    subgraph "Code Quality Tests"
        ClangFormat["ClangFormat Test<br>(test_clang_format.py)"]
        CppCheck["CppCheck Test<br>(test_cppcheck.py)"]
        License["License Check<br>(test_license.py)"]
        TextureTest["Texture Test<br>(test_textures.py)"]
        HeaderVersion["Header Version Test<br>(test_header_version.py)"]
    end
    
    subgraph "Test World Architecture"
        TestWorld["Test World (.wbt)"]
        TestController["Test Controller"]
        TestSupervisor["TestSuiteSupervisor<br>(test_suite_supervisor.py)"]
        ResultsEmitter["Results Emitter"]
    end
    
    TestSuite --> Command
    TestSuite --> OutputMonitor
    TestSuite --> TmpCounter
    TestSuite --> IndexManager
    
    TestSuite --> ApiTests
    TestSuite --> PhysicsTests
    TestSuite --> ParserTests
    TestSuite --> ProtosTests
    TestSuite --> RenderingTests
    TestSuite --> CacheTests
    TestSuite --> OtherTests
    TestSuite --> CodeQualityTests
    
    ApiTests --> TestWorld
    PhysicsTests --> TestWorld
    ParserTests --> TestWorld
    ProtosTests --> TestWorld
    RenderingTests --> TestWorld
    CacheTests --> TestWorld
    OtherTests --> TestWorld
    
    TestWorld --> TestController
    TestWorld --> TestSupervisor
    TestController --> ResultsEmitter
    ResultsEmitter --> TestSupervisor
    TestSupervisor --> TestSuite
```

Sources: [tests/test_suite.py:37-198](), [tests/command.py:15-209](), [tests/default/controllers/test_suite_supervisor/test_suite_supervisor.py:16-293]()

## Types of Tests

The testing framework includes several types of tests organized in different groups:

| Test Group | Purpose | Location |
|------------|---------|----------|
| API Tests | Validate Controller API functionality | tests/api/ |
| Physics Tests | Verify correct physics simulation | tests/physics/ |
| Parser Tests | Test the parsing of world files | tests/parser/ |
| PROTOS Tests | Test PROTO functionality | tests/protos/ |
| Rendering Tests | Validate rendering features | tests/rendering/ |
| Cache Tests | Test asset caching system | tests/cache/ |
| Other API Tests | Additional API tests | tests/other_api/ |
| Code Quality Tests | Static code analysis | tests/sources/ |

### Code Quality Tests

These tests validate code style, formatting, and other quality aspects:

1. **ClangFormat Test** - Ensures C/C++ code follows the formatting standards
2. **CppCheck Test** - Performs static analysis on C/C++ code to find bugs and issues
3. **License Check** - Verifies all source files have the correct license header
4. **Texture Test** - Validates texture dimensions and properties
5. **Header Version Test** - Ensures headers have correct version information

Sources: [tests/sources/test_clang_format.py:17-165](), [tests/sources/test_cppcheck.py:17-206](), [tests/sources/test_license.py:17-198](), [tests/sources/test_textures.py:17-160](), [tests/sources/test_header_version.py:17-97]()

## Test Suite Execution Flow

The test suite executes tests in a structured sequence, handling each test group separately and ensuring proper setup and teardown.

```mermaid
sequenceDiagram
    participant User
    participant TestSuite as Test Suite (test_suite.py)
    participant Command as Command Runner
    participant Webots as Webots Process
    participant Supervisor as TestSuiteSupervisor
    participant Controller as Test Controller
    participant OutputFile as Output.txt

    User->>TestSuite: Run test suite
    TestSuite->>TestSuite: Parse arguments
    
    opt If not --nomake
        TestSuite->>TestSuite: Build controllers (make release)
    end
    
    TestSuite->>OutputFile: Initialize
    
    loop For each test group
        TestSuite->>TestSuite: Generate test worlds list
        TestSuite->>TestSuite: Prepare worlds.txt
        
        TestSuite->>Command: Start Webots with first world
        Command->>Webots: Launch with batch mode
        
        Webots->>Supervisor: Initialize
        Supervisor->>Supervisor: Read worlds.txt
        
        loop For each test world
            Supervisor->>Controller: Step simulation until test completes
            Controller->>Controller: Run test
            Controller->>Supervisor: Report test result
            
            alt Test Passed
                Supervisor->>OutputFile: Log success
            else Test Failed
                Supervisor->>OutputFile: Log failure
            end
            
            Supervisor->>Supervisor: Increment world counter
            Supervisor->>Webots: Load next world
        end
        
        Webots->>Command: Exit
        Command->>TestSuite: Return result
    end
    
    TestSuite->>OutputFile: Write final results
    TestSuite->>User: Return exit code (failures count)
```

Sources: [tests/test_suite.py:135-193](), [tests/test_suite.py:219-333](), [tests/default/controllers/test_suite_supervisor/test_suite_supervisor.py:130-293]()

## Test World Structure

Each test consists of a world file (.wbt) and one or more controllers that validate specific functionality. The TestSuiteSupervisor monitors the execution and reports results.

```mermaid
graph TD
    subgraph "Test World (.wbt file)"
        WorldInfo["WorldInfo"]
        TestRobot["Test Robot"]
        Supervisor["TestSuiteSupervisor"]
        SceneObjects["Scene Objects<br>(test-specific)"]
        
        TestRobot -->|contains| TestController["Test Controller<br>(C/C++/Python)"]
        TestRobot -->|contains| TestEmitter["TestSuiteEmitter"]
        
        WorldInfo --- TestRobot
        WorldInfo --- Supervisor
        WorldInfo --- SceneObjects
    end
    
    subgraph "Test Controller Logic"
        Initialize["Initialize test"]
        RunSteps["Run simulation steps"]
        Validate["Validate functionality"]
        
        Initialize --> RunSteps
        RunSteps --> Validate
        Validate -->|if pass| SendSuccess["ts_send_success()"]
        Validate -->|if fail| SendFailure["ts_assert_...()"]
    end
    
    subgraph "Supervisor Logic"
        WaitForMessage["Wait for test completion"]
        CheckQueue["Check message queue"]
        ProcessResult["Process result"]
        LoadNextWorld["Load next world"]
        
        WaitForMessage --> CheckQueue
        CheckQueue --> ProcessResult
        ProcessResult --> LoadNextWorld
    end
    
    TestController -.->|uses| Initialize
    TestEmitter -.->|reports to| WaitForMessage
    SendSuccess -.->|via emitter| TestEmitter
    SendFailure -.->|via emitter| TestEmitter
```

Sources: [tests/default/controllers/test_suite_supervisor/test_suite_supervisor.py:130-293](), [tests/api/controllers/supervisor_import_robot_node/supervisor_import_robot_node.c:6-66]()

## Command-Line Interface

The test suite can be launched with various command-line options that control its behavior:

```bash
python test_suite.py [options] [worldfile1 worldfile2 ...]
```

Options include:
- `--nomake`: Skip recompiling the controllers
- `--no-ansi-escape`: Disable ANSI escape sequences in output
- `--group` or `-g`: Specify which group of tests to run (api, physics, protos, etc.)
- `--performance-log` or `-p`: Specify a file to log performance metrics

If specific world files are provided as arguments, only those tests will be run; otherwise, all tests in the selected groups will be executed.

Sources: [tests/test_suite.py:41-56](), [tests/test_suite.py:334-431]()

## Running Webots for Tests

The test suite runs Webots in a special mode optimized for automated testing:

```mermaid
graph LR
    TestSuite["test_suite.py"] -->|launches| Webots["Webots Process"]
    Webots -->|arguments| Arguments["--mode=fast<br>--batch<br>--no-rendering<br>--minimize<br>--stdout<br>--stderr"]
    Webots -->|loads| FirstWorld["First Test World"]
    
    subgraph "Background Webots"
        BgWebots["Background Webots<br>Process (port 1234)"]
    end
    
    TestSuite -->|starts| BgWebots
    BgWebots -->|loads| EmptyWorld["Empty World"]
    
    Webots -->|communication| TCPPort["TCP Port 1235"]
    BgWebots -->|communication| TCPPort1234["TCP Port 1234"]
    
    TestSuite -->|monitors| StdOut["webots_stdout.txt"]
    TestSuite -->|monitors| StdErr["webots_stderr.txt"]
    TestSuite -->|writes| Output["output.txt"]
    TestSuite -->|tracks| WorldCounter["world_counter.txt"]
```

Sources: [tests/test_suite.py:245-262](), [docs/guide/starting-webots.md:27-95]()

## Command Utility

The Command class provides utilities for running and monitoring external processes. It's used by the test suite to execute Webots and capture its output.

```mermaid
classDiagram
    class Command {
        -cmd : list
        -mainProcess : Process
        -mainThread : Thread
        -outputWriterThread : Thread
        -isRunningFlag : bool
        -isTimeout : bool
        -expectedStringFound : bool
        -returncode : int
        -output : string
        +__init__(argList, ansiEscape)
        +resetAttributes()
        +terminate(force)
        +isRunning() bool
        +stopMainProcess()
        +run(timeout, expectedString, silent, forceTermination, shell, redirectionFile)
        +runTest(timeout, silent, forceTermination, shell)
    }
```

The Command class handles:
- Process execution and monitoring
- Output collection
- Timeout management
- Process termination

Sources: [tests/command.py:15-209](), [tests/command_test.py:17-76]()

## Test Supervisor

The TestSuiteSupervisor is a special controller that monitors test execution and manages world loading.

```mermaid
classDiagram
    class TestSuiteSupervisor {
        -indexFilename : string
        -simulationFilename : string
        -outputFilename : string
        -tempWorldCounterFilename : string
        -lastSimulation : bool
        -cwdPrefix : string
        -isParserTest : bool
        +__init__()
        +initParserTest() bool
        +assessParserTest()
        +loadNextWorld()
        +run()
    }
    
    class IndexFileManager {
        -filename : string
        +readIndex() int
        +incrementIndex() int
    }
    
    class SimulationFileManager {
        -filename : string
        +countSimulations() int
        +filenameAtLine(index) string
    }
    
    class OutputFileManager {
        -filename : string
        +write(txt)
    }
    
    class StdFileManager {
        -filename : string
        +reset()
        +isEmpty() bool
        +contains(expectedString) bool
        +dump() string
    }
    
    TestSuiteSupervisor --> IndexFileManager
    TestSuiteSupervisor --> SimulationFileManager
    TestSuiteSupervisor --> OutputFileManager
    TestSuiteSupervisor --> StdFileManager
```

Sources: [tests/default/controllers/test_suite_supervisor/test_suite_supervisor.py:16-293]()

## Creating New Tests

To create a new test for the Webots Testing Framework:

1. **Choose the appropriate test group** (api, physics, protos, etc.)
2. **Create a world file** (.wbt) in the worlds/ directory of that group
3. **Create a controller** that validates the functionality being tested
4. **Use the test assertion utilities** to report test results:
   - `ts_assert_boolean_equal()`
   - `ts_assert_int_equal()`
   - `ts_assert_doubles_in_delta()`
   - `ts_send_success()`

All tests should follow the same pattern:
1. Setup the test environment
2. Perform the actions to test
3. Validate the results
4. Report success or failure

Sources: [tests/api/controllers/supervisor_import_robot_node/supervisor_import_robot_node.c:6-66]()

## Test Results and Reporting

Test results are collected in an output.txt file, which includes:

- Webots version and system information
- Results for each test (OK or FAILURE)
- Error messages for failed tests
- Any system failures detected

The test suite exits with a code equal to the number of failures, allowing easy integration with CI/CD systems.

Sources: [tests/test_suite.py:143-164](), [tests/test_suite.py:416-431]()

## Integration with CI/CD

The testing framework is designed to integrate with continuous integration systems. It provides clear pass/fail results and can be configured to run specific test groups or individual tests.

```mermaid
graph TD
    GitHubActions["GitHub Actions<br>CI Workflow"] -->|runs| TestSuite["Test Suite<br>(test_suite.py)"]
    TestSuite -->|validates| CodeQuality["Code Quality<br>(format, license, etc.)"]
    TestSuite -->|validates| Functionality["Functionality<br>(api, physics, etc.)"]
    
    CodeQuality --> ClangFormat["ClangFormat<br>Code Style"]
    CodeQuality --> CppCheck["CppCheck<br>Static Analysis"]
    CodeQuality --> License["License<br>Headers"]
    
    Functionality --> API["API Tests"]
    Functionality --> Physics["Physics Tests"]
    Functionality --> PROTOS["PROTOS Tests"]
    Functionality --> Cache["Cache Tests"]
    Functionality --> Rendering["Rendering Tests"]
    
    TestSuite -->|generates| Results["Test Results<br>(output.txt)"]
    Results -->|determines| ExitCode["Exit Code<br>(failures count)"]
    ExitCode -->|informs| CIStatus["CI Status<br>(pass/fail)"]
```

Sources: [tests/test_suite.py:416-431]()

## Conclusion

The Webots Testing Framework provides a comprehensive system for validating the functionality and quality of the Webots robotics simulator. By automating tests across different aspects of the system, it helps maintain code quality and ensure that changes don't introduce regressions.

The framework's modular design allows for easy addition of new tests and test groups, while its integration with CI/CD systems enables continuous validation of the codebase.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_suite_linux.yml](.github/workflows/test_suite_linux.yml)
- [.github/workflows/test_suite_linux_develop.yml](.github/workflows/test_suite_linux_develop.yml)
- [.github/workflows/test_suite_mac.yml](.github/workflows/test_suite_mac.yml)
- [.github/workflows/test_suite_mac_develop.yml](.github/workflows/test_suite_mac_develop.yml)
- [.github/workflows/test_suite_windows.yml](.github/workflows/test_suite_windows.yml)
- [.github/workflows/test_suite_windows_develop.yml](.github/workflows/test_suite_windows_develop.yml)
- [.github/workflows/tests_doc.yml](.github/workflows/tests_doc.yml)
- [.github/workflows/tests_sources.yml](.github/workflows/tests_sources.yml)
- [.github/workflows/tests_sources_with_latest_cppcheck.yml](.github/workflows/tests_sources_with_latest_cppcheck.yml)
- [bin/.gitignore](bin/.gitignore)
- [dependencies/.clang-format-6](dependencies/.clang-format-6)
- [dependencies/.clang-format-9](dependencies/.clang-format-9)
- [src/webots/scene_tree/WbPhysicsViewer.cpp](src/webots/scene_tree/WbPhysicsViewer.cpp)
- [src/webots/scene_tree/WbPhysicsViewer.hpp](src/webots/scene_tree/WbPhysicsViewer.hpp)

</details>



The Webots build system manages the compilation, dependencies, and packaging of the robotics simulator across multiple platforms (Linux, macOS, and Windows). It uses GNU Make as the primary build tool with a modular architecture that handles platform-specific requirements. This page documents the structure and operation of the build system for developers who need to build Webots from source or extend its functionality.

For information about testing the build, see [Testing Framework](#6.2). For CI/CD pipeline details, see [CI/CD Pipeline](#6.3).

## Build System Architecture

The Webots build system consists of a main Makefile in the src/webots directory and several platform-specific Makefiles in the dependencies directory. These work together to compile the source code and manage external dependencies.

```mermaid
flowchart TD
    subgraph "Main Makefiles"
        MainMakefile["src/webots/Makefile"]
        OSInclude["resources/Makefile.os.include"]
    end
    
    subgraph "Platform-Specific Dependency Makefiles"
        LinuxMakefile["dependencies/Makefile.linux"]
        MacMakefile["dependencies/Makefile.mac"]
        WindowsMakefile["dependencies/Makefile.windows"]
    end
    
    subgraph "Build Targets"
        Debug["debug"]
        Release["release"]
        Profile["profile"]
    end
    
    MainMakefile -->|"includes"| OSInclude
    OSInclude -->|"detects OS"| LinuxMakefile
    OSInclude -->|"detects OS"| MacMakefile
    OSInclude -->|"detects OS"| WindowsMakefile
    
    MainMakefile -->|"compiles for"| Debug
    MainMakefile -->|"compiles for"| Release
    MainMakefile -->|"compiles for"| Profile
```

**Title: Build System Architecture**

Sources: [src/webots/Makefile:17-176](), [dependencies/Makefile.linux:1-9](), [dependencies/Makefile.mac:1-9](), [dependencies/Makefile.windows:1-22]()

## Core Components

The build system has several key components that work together:

1. **Main Makefile** - Defines compilation rules, module dependencies, and build targets
2. **Platform Detection** - Determines the OS and sets appropriate flags and paths
3. **Dependency Management** - Downloads and installs required external libraries
4. **Module Compilation** - Compiles individual Webots modules with proper dependencies
5. **Packaging** - Creates the final application with correct file structure

```mermaid
flowchart TD
    Init["Initialize Environment"] --> DetectOS["Detect Operating System"]
    DetectOS --> SetPaths["Set Platform-Specific Paths"]
    SetPaths --> DownloadDeps["Download Dependencies"]
    DownloadDeps --> CompileSrc["Compile Source Files"]
    CompileSrc --> LinkBin["Link Binaries"]
    LinkBin --> Package["Package Application"]
    
    subgraph "Platform-Specific Steps"
        MacFat["Build Fat Binary (macOS)"]
        WinLauncher["Create Launcher (Windows)"]
        LinuxRpath["Set rpath (Linux)"]
    end
    
    Package --> MacFat
    Package --> WinLauncher
    Package --> LinuxRpath
```

**Title: Build Process Flow**

Sources: [src/webots/Makefile:615-658](), [dependencies/Makefile.linux:20-25](), [dependencies/Makefile.mac:21-31](), [dependencies/Makefile.windows:20-22]()

## Build Targets

The build system supports three main build targets:

| Target   | Description                                    | Compiler Flags                | Purpose                         |
|----------|------------------------------------------------|-------------------------------|--------------------------------|
| debug    | Debug build with symbols                       | -ggdb                         | Development and debugging       |
| release  | Optimized build                                | -O3 -DNDEBUG                  | Production deployment           |
| profile  | Optimized build with profiling information     | -pg -O3 -DNDEBUG              | Performance analysis            |

To build Webots with one of these targets, run the following command from the root directory:

```
make -C src/webots TARGET
```

Where `TARGET` is one of: debug, release, or profile.

Sources: [src/webots/Makefile:185-205](), [src/webots/Makefile:615-621]()

## Module Dependencies

Webots is organized into several modules with specific dependencies between them. The build system manages these dependencies to ensure correct compilation order and linking. The following diagram shows the main module dependencies:

```mermaid
graph TD
    subgraph "Webots Modules"
        WbMaths["Maths Module"]
        WbCore["Core Module"]
        WbVRML["VRML Module"]
        WbUtil["Utility Module"]
        WbNodes["Nodes Module"]
        WbODE["ODE Integration"]
        WbWREN["WREN Rendering"]
        WbEngine["Engine Module"]
        WbGUI["GUI Module"]
        WbSound["Sound Module"]
    end
    
    WbMaths -->|"used by"| WbCore
    WbMaths -->|"used by"| WbVRML
    WbCore -->|"used by"| WbVRML
    WbCore -->|"used by"| WbUtil
    WbVRML -->|"used by"| WbNodes
    WbVRML -->|"used by"| WbWREN
    WbUtil -->|"used by"| WbNodes
    WbODE -->|"used by"| WbNodes
    WbWREN -->|"used by"| WbNodes
    WbNodes -->|"used by"| WbEngine
    WbNodes -->|"used by"| WbGUI
    WbEngine -->|"used by"| WbGUI
    WbSound -->|"used by"| WbEngine
```

**Title: Webots Module Dependencies**

Sources: [src/webots/Makefile:31-48]()

## Dependency Management

The build system handles external dependencies through platform-specific Makefiles. These Makefiles download, extract, and install the required libraries before compiling Webots.

### Key External Dependencies

| Dependency | Description                                | Linux                | macOS                | Windows              |
|------------|--------------------------------------------|----------------------|----------------------|----------------------|
| Qt         | UI framework                               | Qt 6.5.3             | Qt 6.5.3 frameworks  | Qt 6.5.3 DLLs        |
| ODE        | Open Dynamics Engine (physics)             | libode.so            | libode.dylib         | ode.dll              |
| WREN       | Rendering engine                           | libwren.a            | libwren.a            | wren.a               |
| OpenAL     | Audio library                              | libopenal.so         | OpenAL.framework     | OpenAL32.dll         |
| OIS        | Input system                               | libOIS.so            | libOIS.dylib         | OIS.dll              |
| Assimp     | 3D model importing                         | libassimp.so         | libassimp.dylib      | libassimp.dll        |
| Pico       | Text-to-speech engine                      | libpico.so           | libpico.dylib        | libpico.dll          |

```mermaid
flowchart TD
    subgraph "Dependency Management"
        Check["Check for Dependency"]
        Download["Download Package"]
        Extract["Extract Package"]
        Verify["Verify Checksum"]
        Install["Install to Correct Location"]
    end
    
    Check -->|"not found"| Download
    Download --> Verify
    Verify -->|"checksum valid"| Extract
    Extract --> Install
    Check -->|"already exists"| Install
```

**Title: Dependency Management Flow**

Sources: [dependencies/Makefile.linux:71-107](), [dependencies/Makefile.mac:70-167](), [dependencies/Makefile.windows:70-137]()

## Platform-Specific Build Configuration

### Linux Build

The Linux build process configures paths for system libraries and uses the platform-specific dependency Makefile to fetch and install external dependencies. It compiles Webots with proper runtime path settings (`rpath`) to ensure libraries are found at runtime.

Key Linux-specific features:
- Support for multiple Ubuntu versions (22.04, 24.04)
- Uses system libraries where possible
- Handles Qt modules as separate libraries

Sources: [dependencies/Makefile.linux:1-129](), [src/webots/Makefile:104-131]()

### macOS Build

The macOS build creates a universal binary (fat binary) that supports both Intel (x86_64) and Apple Silicon (arm64) architectures. It follows Apple's framework-based approach for libraries.

Key macOS-specific features:
- Universal binary support (x86_64 and arm64)
- Framework-based library structure
- Code signing for security
- Minimum macOS version compatibility

Sources: [dependencies/Makefile.mac:1-168](), [src/webots/Makefile:67-103](), [src/webots/Makefile:632-935]()

### Windows Build

The Windows build relies on MSYS2 and MinGW64 for compilation and uses a custom launcher to set up the environment before running the Webots executable.

Key Windows-specific features:
- MSYS2/MinGW64 environment
- Custom launcher (webots.exe and webotsw.exe)
- DLL and manifest file management
- Special handling for Windows-specific libraries

```mermaid
flowchart TD
    subgraph "Windows Launcher System"
        Launcher["webots.exe/webotsw.exe"]
        SetupEnv["Set Environment Variables"]
        LaunchBin["Launch webots-bin.exe"]
        WaitForExit["Wait for Completion"]
    end
    
    Launcher --> SetupEnv
    SetupEnv --> LaunchBin
    LaunchBin --> WaitForExit
    WaitForExit -->|"restart code 3030"| LaunchBin
    WaitForExit -->|"other exit code"| Exit["Return Exit Code"]
```

**Title: Windows Launcher Process**

Sources: [src/webots/launcher/launcher.c:16-134](), [dependencies/Makefile.windows:1-138](), [src/webots/Makefile:133-175]()

## Building Webots from Source

To build Webots from source, follow these general steps:

1. Clone the repository:
   ```
   git clone https://github.com/cyberbotics/webots.git
   ```

2. Install prerequisite packages (platform-specific)

3. Set environment variables:
   - `WEBOTS_HOME`: path to the webots repository

4. Build Webots (choose a target):
   ```
   cd webots
   make -C src/webots release
   ```

5. Run the built executable:
   - Linux: `./bin/webots`
   - macOS: `./Contents/MacOS/webots`
   - Windows: `msys64/mingw64/bin/webots.exe`

## Customizing the Build Process

The build system can be customized in several ways:

1. **Environment Variables**:
   - `WEBOTS_HOME`: Root directory of the Webots repository
   - `WEBOTS_DEPENDENCY_PATH`: Path for downloading dependencies
   - `TREAT_WARNINGS_AS_ERRORS`: Set to 1 to treat warnings as errors

2. **Modifying Compiler Flags**:
   The main Makefile defines CFLAGS and CXXFLAGS that can be extended for specific requirements.

3. **Adding New Source Files**:
   To add new source files, add them to the appropriate source list in the main Makefile:
   - Qt-dependent sources: add to `QT_SOURCES` list
   - Regular sources: add to `OTHER_SOURCES` list

Sources: [src/webots/Makefile:189-191](), [src/webots/Makefile:227-595]()

## Related Resources

- [Testing Framework](#6.2) - Information about testing the build
- [CI/CD Pipeline](#6.3) - Details about continuous integration and deployment

---

# Page: Community and Support

# Community and Support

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

</details>



This page provides information about the Webots community resources, support channels, and ways to contribute to the Webots robotics simulator project. It covers how to get help with Webots, participate in the community, report issues, and stay updated on the latest developments.

## Community Resources

Webots has a vibrant community of users, developers, and researchers who actively participate in discussions, provide support, and contribute to the project's development. The following resources are available for community engagement:

```mermaid
flowchart TD
    subgraph "Communication Channels"
        Discord["Discord Server<br>Main community hub"]
        GitHub["GitHub<br>Code repository & issues"]
        Documentation["Online Documentation<br>User guides & reference"]
    end
    
    subgraph "Support Options"
        TechnicalQ["Technical Questions<br>Discord channel"]
        DevDiscussions["Development Discussions<br>Discord channel"]
        Issues["GitHub Issues<br>Bug reports & features"]
        Discussions["GitHub Discussions<br>Ideas & questions"]
    end
    
    subgraph "Contribution Paths"
        PRs["Pull Requests<br>Code contributions"]
        DocContrib["Documentation<br>Improvements"]
        BugReports["Bug Reports<br>Issue reporting"]
        FeatureRequests["Feature Requests<br>Suggestions"]
    end
    
    Discord --> TechnicalQ
    Discord --> DevDiscussions
    GitHub --> Issues
    GitHub --> Discussions
    GitHub --> PRs
    Documentation --> DocContrib
    
    TechnicalQ --> BugReports
    DevDiscussions --> FeatureRequests
    Issues --> BugReports
    Discussions --> FeatureRequests
```

Sources: docs/discord/news.md, docs/discord/documentation.md, docs/discord/technical-questions.md

### Discord Server

The Webots Discord server is the primary hub for community interaction, where you can:
- Ask technical questions and get help from the community and developers
- Discuss development ideas and projects
- Stay updated on the latest news and releases
- Share your work and experiences with Webots

You can join the Webots Discord server at: https://discordapp.com/invite/nTWbN9m

The Discord server has several dedicated channels:

| Channel | Purpose |
|---------|---------|
| `technical-questions` | Get help with specific technical issues related to Webots |
| `development` | Discuss Webots development, features, and improvements |
| `documentation` | Questions and discussions about Webots documentation |
| `news` | Announcements about new releases and features |

Sources: docs/discord/news.md:3-4, docs/discord/documentation.md:3-4, docs/discord/technical-questions.md:3-4

### GitHub

Webots is an open-source project hosted on GitHub, which serves as the primary platform for:
- Source code repository
- Issue tracking and bug reporting
- Feature requests
- Code contributions via pull requests
- Project discussions

The main Webots repository is at: https://github.com/cyberbotics/webots

GitHub Discussions is also available for more general discussions, questions, and ideas:
https://github.com/cyberbotics/webots/discussions

Sources: docs/discord/news.md:538-540

## Getting Help

```mermaid
flowchart TB
    Start["Need Help with Webots?"]
    
    subgraph "Self-Help Options"
        Doc["Check Documentation<br>cyberbotics.com/doc"]
        Samples["Explore Sample Projects<br>in Webots"]
        Search["Search GitHub Discussions<br>for similar issues"]
    end
    
    subgraph "Community Help"
        Discord["Ask on Discord<br>#technical-questions"]
        GHDiscuss["Post on GitHub Discussions<br>for general questions"]
        GHIssue["Create GitHub Issue<br>for confirmed bugs"]
    end
    
    Start --> Doc
    Start --> Samples
    Start --> Search
    
    Doc --> Discord
    Samples --> Discord
    Search --> GHDiscuss
    Search --> GHIssue
    
    Discord --> GHIssue
    GHDiscuss --> GHIssue
```

Sources: docs/discord/technical-questions.md, docs/discord/documentation.md

### Documentation

Comprehensive documentation is available online at: https://cyberbotics.com/doc/

The documentation includes:
- User Guide with tutorials and explanations
- Reference Manual covering all API functions
- Sample projects demonstrating various features
- Examples for specific robots and sensors

For beginners, it's recommended to start with the tutorials: https://cyberbotics.com/doc/guide/tutorials

Sources: docs/discord/documentation.md:425-426

### Technical Questions on Discord

The `#technical-questions` channel on Discord is the fastest way to get help with specific issues. When posting questions:

1. Clearly describe your problem and what you've already tried
2. Include relevant code snippets when applicable
3. Mention your operating system and Webots version
4. Share screenshots or videos if relevant

The channel is actively monitored by Webots developers and community members who can help with your issues.

Sources: docs/discord/technical-questions.md, docs/discord/documentation.md:425-427

### GitHub Issues

For reporting bugs or requesting features, use GitHub Issues:
https://github.com/cyberbotics/webots/issues

When creating an issue:
1. Search existing issues to avoid duplicates
2. Use the appropriate template (bug report or feature request)
3. Provide detailed steps to reproduce bugs
4. For feature requests, explain the use case and benefits

Sources: docs/discord/news.md:539, docs/discord/technical-questions-2020.md

## Contributing to Webots

Webots is an open-source project that welcomes contributions from the community. There are multiple ways to contribute:

```mermaid
flowchart LR
    subgraph "Contribution Types"
        Code["Code Contributions"]
        Docs["Documentation Improvements"]
        Tests["Testing & Bug Reports"]
        Ideas["Ideas & Feature Requests"]
    end
    
    subgraph "Process"
        Fork["1. Fork Repository"]
        Branch["2. Create Branch"]
        Change["3. Make Changes"]
        Test["4. Test Changes"]
        PR["5. Create Pull Request"]
        Review["6. Code Review"]
        Merge["7. Merge"]
    end
    
    Code --> Fork
    Docs --> Fork
    Tests --> Ideas
    Ideas --> GitHub
    
    Fork --> Branch
    Branch --> Change
    Change --> Test
    Test --> PR
    PR --> Review
    Review --> Merge
    
    GitHub["GitHub Discussions<br>or Issues"]
```

Sources: docs/discord/development.md, docs/discord/news.md

### Code Contributions

To contribute code to Webots:

1. Fork the Webots repository on GitHub
2. Set up your development environment following the guidelines in the repository
3. Make your changes in a feature branch
4. Ensure all tests pass
5. Submit a pull request with a clear description of the changes

Webots development follows certain coding standards, which are documented in the repository.

Sources: docs/discord/development-2020.md, docs/discord/development-2021.md

### Documentation Contributions

Documentation improvements are highly valued. You can contribute to the documentation by:

1. Using the "Found an error? Contribute on GitHub!" link at the top of documentation pages
2. Submitting pull requests for documentation changes
3. Suggesting improvements through GitHub Issues

Sources: docs/discord/documentation.md:46-47

### Bug Reports and Feature Requests

Quality bug reports and feature requests help improve Webots. To submit effective reports:

1. For bugs, provide detailed steps to reproduce the issue
2. Include information about your system, Webots version, and specific configuration
3. For feature requests, clearly explain the use case and potential implementation ideas
4. Use the appropriate template on GitHub Issues

Sources: docs/discord/news.md:539, docs/discord/technical-questions-2020.md

## Community Projects and Extensions

The Webots community has developed various extensions and integrations. Some notable examples include:

| Project | Description |
|---------|-------------|
| Webots ROS Integration | Interfaces between Webots and ROS/ROS2 |
| Webots Python API | Enhanced Python bindings for Webots |
| Language Bindings | Community-developed bindings for languages like Haskell |
| URDF Converters | Tools to convert between URDF and Webots formats |

New community contributions are regularly announced in the `#news` channel on Discord.

Sources: docs/discord/news.md:182-189, docs/discord/development-2020.md:182-194

### Education and Research

Webots is widely used in education and research. The community has resources for these purposes:

- RobotBenchmark (https://robotbenchmark.net/) - An online platform for benchmarking robot controllers
- Academic papers and projects using Webots, frequently shared in the news channel
- Tutorials and examples for educational purposes

Sources: docs/discord/news.md:373-380, docs/discord/news.md:73-82

## Staying Updated

```mermaid
flowchart TD
    subgraph "News Sources"
        Discord["Discord #news Channel"]
        GitHub["GitHub Releases Page"]
        Website["Cyberbotics Website"]
        Blog["Webots Blog"]
    end
    
    subgraph "Release Information"
        Major["Major Releases<br>(e.g., R2022a)"]
        Nightly["Nightly Builds"]
        Bugfix["Bugfix Releases<br>(e.g., R2022a-rev1)"]
        Features["Feature Announcements"]
    end
    
    Discord --> Major
    Discord --> Features
    GitHub --> Major
    GitHub --> Nightly
    GitHub --> Bugfix
    Website --> Major
    Blog --> Features
    Blog --> Major
```

Sources: docs/discord/news.md

### Release Announcements

Major Webots releases are announced on multiple channels:
- Discord `#news` channel
- GitHub releases page
- Cyberbotics website and blog

Release notes detail new features, improvements, and bug fixes. For example, the announcement of Webots R2022a highlighted the conversion to FLU/ENU axis systems, new skin node, and user interface improvements.

Sources: docs/discord/news.md:109-121

### Community News

The Discord `#news` channel regularly features:
- New scientific publications using Webots
- Community projects and tutorials
- Competition announcements (like RoboCup)
- Employment opportunities related to Webots
- Upcoming events and webinars

This channel is a great way to stay connected with the broader Webots community and see how the simulator is being used worldwide.

Sources: docs/discord/news.md:6-70, docs/discord/news.md:152-176

## Events and Competitions

Webots is used in various robotics competitions and events, including:

- RoboCup Humanoid League Virtual competitions
- AI World Cup
- RoboCupJunior
- University and educational competitions

These events are announced on the Discord server and provide opportunities to engage with the community and showcase your work with Webots.

Sources: docs/discord/news.md:414-416, docs/discord/news.md:453-457, docs/discord/news.md:569-560

## Support for Commercial Use

While Webots is open-source software, commercial users can still get support through various channels:

- GitHub Discussions for general questions
- Discord channels for technical support
- The community often provides assistance with commercial applications
- Custom development and consulting may be available from Cyberbotics and other community members

Sources: docs/discord/news.md:361-367, docs/discord/technical-questions-2021.md:359-368

---

# Page: Discord Community Archives

# Discord Community Archives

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

</details>



The Discord Community Archives contain historical records of community discussions, technical support, development conversations, and announcements from the Webots Discord server ([https://discordapp.com/invite/nTWbN9m](https://discordapp.com/invite/nTWbN9m)). These archives preserve valuable knowledge including solved technical issues, feature requests, bug reports, development decisions, and community contributions from 2019 onwards.

The archives are organized into separate markdown files by channel and year, providing a searchable historical reference for recurring questions, implementation patterns, and community solutions.

## Archive Structure

The Discord archives are organized into four primary channels, with technical and development channels subdivided by year for easier navigation.

```mermaid
graph TB
    Root["Discord Community Archives<br/>docs/discord/"]
    
    News["news.md<br/>Announcements & Releases"]
    Doc["documentation.md<br/>Feature Questions"]
    
    TechIndex["technical-questions.md<br/>Index File"]
    Tech2019["technical-questions-2019.md"]
    Tech2020["technical-questions-2020.md"]
    Tech2021["technical-questions-2021.md"]
    Tech2022["technical-questions-2022.md"]
    
    DevIndex["development.md<br/>Index File"]
    Dev2019["development-2019.md"]
    Dev2020["development-2020.md"]
    Dev2021["development-2021.md"]
    Dev2022["development-2022.md"]
    
    Menu["menu.md<br/>Navigation Structure"]
    
    Root --> News
    Root --> Doc
    Root --> TechIndex
    Root --> DevIndex
    Root --> Menu
    
    TechIndex --> Tech2019
    TechIndex --> Tech2020
    TechIndex --> Tech2021
    TechIndex --> Tech2022
    
    DevIndex --> Dev2019
    DevIndex --> Dev2020
    DevIndex --> Dev2021
    DevIndex --> Dev2022
```

**Sources:** [docs/discord/menu.md:1-13](), [docs/discord/technical-questions.md:1-9](), [docs/discord/development.md:1-9]()

### Channel Descriptions

| Channel | File(s) | Purpose | Typical Content |
|---------|---------|---------|-----------------|
| **News** | `news.md` | Official announcements, releases, publications, awards, and community highlights | Version releases, paper publications, competition announcements, integration news, community achievements |
| **Documentation** | `documentation.md` | Questions about Webots features, API usage, and tutorial clarifications | API questions, PROTO syntax, node configuration, tutorial corrections, feature availability |
| **Technical Questions** | `technical-questions-YYYY.md` | User questions about implementation, debugging, and problem-solving | Controller errors, physics issues, sensor configuration, model import problems, performance optimization |
| **Development** | `development-YYYY.md` | Development discussions, feature proposals, architecture decisions, and contributor coordination | Feature requests, bug reports, API design, build issues, contribution workflow |

**Sources:** [docs/discord/news.md:1-3](), [docs/discord/documentation.md:1-3](), [docs/discord/technical-questions-2020.md:1-3](), [docs/discord/development-2021.md:1-3]()

## Archive Format and Conventions

Each archive file follows a consistent markdown structure for easy parsing and readability:

### Message Format

Messages are recorded with metadata and content:

```
##### Username [Role] MM/DD/YYYY HH:MM:SS
Message content line 1
Message content line 2

Additional paragraph if present
```

Example from archives:
```
##### Olivier Michel [Cyberbotics] 01/05/2021 09:47:22
Yes, but I believe that such an odometry device doesn't exists in real life...
```

**Sources:** [docs/discord/technical-questions-2021.md:7-9](), [docs/discord/development-2021.md:10-11]()

### Role Annotations

Messages include role tags indicating the poster's relationship to the project:

- `[Cyberbotics]` - Core Webots team members
- `[Moderator]` - Community moderators
- No tag - Community users

```mermaid
graph LR
    User["Community User<br/>No Tag"]
    Mod["Community Moderator<br/>[Moderator]"]
    Core["Cyberbotics Team<br/>[Cyberbotics]"]
    
    User -->|"Questions"| Mod
    User -->|"Questions"| Core
    Mod -->|"Answers & Support"| User
    Core -->|"Official Responses"| User
    Core -->|"Development Decisions"| Mod
```

**Sources:** [docs/discord/technical-questions-2020.md:43-50](), [docs/discord/development-2021.md:44-47]()

### Multimedia References

Attachments are preserved as Discord CDN links:

- Images: `![filename.png](https://cdn.discordapp.com/attachments/...)`
- Files: `> **Attachment**: [filename.ext](https://cdn.discordapp.com/...)`
- Videos: `> **Attachment**: [video.mp4](https://cdn.discordapp.com/...)`

Figures are wrapped in special markers for documentation rendering:
```
%figure
![image.png](https://cdn.discordapp.com/...)
%end
```

**Sources:** [docs/discord/news.md:11-13](), [docs/discord/technical-questions-2021.md:41-43]()

## Content Organization by Channel

### News Channel Structure

The news channel contains chronologically ordered announcements spanning from 2020 to 2022, with major categories:

```mermaid
graph TD
    News["news.md"]
    
    Y2022["## 2022"]
    Y2021["## 2021"]
    Y2020["## 2020"]
    
    Releases["Release Announcements<br/>R2022a, R2021b, etc."]
    Papers["Academic Publications<br/>PhD theses, journal papers"]
    Awards["Awards & Recognition<br/>ROS Awards, Stars milestones"]
    Integrations["Platform Integrations<br/>ROS2, Docker, Vulcanexus"]
    Community["Community Contributions<br/>Tutorials, competitions, tools"]
    Jobs["Job Postings<br/>Webots-related positions"]
    
    News --> Y2022
    News --> Y2021
    News --> Y2020
    
    Y2022 --> Releases
    Y2022 --> Papers
    Y2022 --> Awards
    Y2021 --> Integrations
    Y2021 --> Community
    Y2021 --> Jobs
```

**Sources:** [docs/discord/news.md:5-653]()

### Technical Questions Channel Content

Technical questions span multiple years with common recurring topics:

| Topic Category | Frequency | Example Issues | Typical Solutions |
|----------------|-----------|----------------|-------------------|
| Controller Programming | Very High | API function errors, language bindings, sensor access | Code examples, API documentation links, controller templates |
| Physics Configuration | High | Collision issues, joint instability, unexpected behavior | ContactProperties settings, basicTimeStep adjustments, boundingObject simplification |
| Model Import | Medium | VRML/URDF conversion, mesh problems, material issues | urdf2webots tool, mesh simplification, texture coordinate fixes |
| ROS Integration | Medium | Topic mapping, tf frames, node launching | Launch file examples, webots_ros2 package configuration |
| Performance | Low | Simulation slowdown, memory issues, rendering problems | Thread count optimization, GPU driver updates, scene simplification |

**Sources:** [docs/discord/technical-questions-2020.md:1-2569](), [docs/discord/technical-questions-2021.md:1-1693]()

### Development Channel Topics

The development channel documents feature discussions, bug reports, and contributor coordination:

```mermaid
graph TB
    DevDiscussions["Development Discussions"]
    
    Features["Feature Requests"]
    Bugs["Bug Reports & Fixes"]
    API["API Design Decisions"]
    Build["Build System Issues"]
    Contrib["Contribution Workflow"]
    
    FeatureEx["Examples:<br/>- Odometry device proposal<br/>- VR headset support<br/>- Inverse kinematics integration"]
    BugEx["Examples:<br/>- Lidar visualization blinking<br/>- MATLAB controller crashes<br/>- OpenVR include paths"]
    APIEx["Examples:<br/>- Supervisor field access<br/>- Robot window HTML API<br/>- URDF export behavior"]
    BuildEx["Examples:<br/>- Windows compilation errors<br/>- Dependency downloads<br/>- Environment variables"]
    ContribEx["Examples:<br/>- Pull request reviews<br/>- Documentation updates<br/>- Language bindings"]
    
    DevDiscussions --> Features
    DevDiscussions --> Bugs
    DevDiscussions --> API
    DevDiscussions --> Build
    DevDiscussions --> Contrib
    
    Features --> FeatureEx
    Bugs --> BugEx
    API --> APIEx
    Build --> BuildEx
    Contrib --> ContribEx
```

**Sources:** [docs/discord/development-2021.md:7-57](), [docs/discord/development-2020.md:73-312](), [docs/discord/development-2019.md:141-312]()

## Common Interaction Patterns

The archives reveal several recurring interaction patterns that demonstrate community problem-solving workflows:

### Pattern 1: Technical Support Thread

```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Moderator"
    participant C as "Cyberbotics Team"
    
    U->>M: "Error: Cannot initialize device..."
    M->>U: "Check device name in robot window"
    U->>M: "Still failing, attached world file"
    M->>C: "Appears to be PROTO issue"
    C->>U: "Bug confirmed, fix in PR #XXXX"
    C->>U: "Available in nightly build"
    U->>C: "Confirmed fixed, thank you"
```

**Example:** MultiSense21 range finder name issue (2022):
- User reports: Cannot retrieve device "Multisense21 meta range finder" [docs/discord/technical-questions-2022.md:8-38]()
- Team confirms: Missing name field in PROTO, bug identified [docs/discord/technical-questions-2022.md:40-41]()
- Resolution: Fixed in nightly build with correct device name [docs/discord/technical-questions-2022.md:122-124]()

**Sources:** [docs/discord/technical-questions-2022.md:7-124]()

### Pattern 2: Physics Configuration Support

Common physics issues follow this diagnostic pattern:

```mermaid
graph TD
    Issue["Physics Instability Reported"]
    
    Check1{"Complex bounding<br/>objects?"}
    Check2{"Appropriate<br/>timestep?"}
    Check3{"Realistic<br/>parameters?"}
    Check4{"Correct contact<br/>properties?"}
    
    Sol1["Use primitive shapes<br/>for boundingObject"]
    Sol2["Lower basicTimeStep<br/>to 8-16ms"]
    Sol3["Adjust mass/density<br/>and motor torque"]
    Sol4["Set contactProperties<br/>softCFM, friction"]
    
    Issue --> Check1
    Check1 -->|Yes| Sol1
    Check1 -->|No| Check2
    Check2 -->|No| Sol2
    Check2 -->|Yes| Check3
    Check3 -->|No| Sol3
    Check3 -->|Yes| Check4
    Check4 -->|No| Sol4
```

**Example:** Robot falling through floor or exploding (frequent topic):
- Symptom: Physics instability, objects bouncing, robot breaking apart
- Common causes: Complex mesh boundingObjects, high torque values, missing contactProperties
- Solutions: Simplify to Box/Cylinder shapes, realistic torque/mass, proper friction settings

**Sources:** [docs/discord/technical-questions-2022.md:47-120](), [docs/discord/technical-questions-2020.md:517-521]()

### Pattern 3: Build System Troubleshooting

Development channel shows compiler and dependency resolution patterns:

```mermaid
graph LR
    BuildError["Compilation Error"]
    
    MissingHeader["Missing Header File"]
    LinkError["Linker Error"]
    DepIssue["Dependency Problem"]
    
    CheckDeps["Check dependencies/<br/>folder contents"]
    CheckIncludes["Verify include paths<br/>in Makefile"]
    RunCleanse["make cleanse<br/>to reset"]
    ManualFix["Update Makefile<br/>include paths"]
    
    BuildError --> MissingHeader
    BuildError --> LinkError
    BuildError --> DepIssue
    
    MissingHeader --> CheckDeps
    CheckDeps --> CheckIncludes
    CheckIncludes --> ManualFix
    
    LinkError --> CheckDeps
    DepIssue --> RunCleanse
```

**Example:** OpenVR compilation failure on Windows (2019):
- Error: `fatal error: openvr.h: No such file or directory` [docs/discord/development-2019.md:141-151]()
- Diagnosis: Header exists in dependencies but incorrect include path [docs/discord/development-2019.md:168-289]()
- Fix: Change `OPEN_VR_INCLUDE` path in `src/webots/Makefile` [docs/discord/development-2019.md:282-289]()

**Sources:** [docs/discord/development-2019.md:141-312]()

## Searching and Navigating the Archives

### File Organization Map

```mermaid
graph TB
    MenuFile["menu.md<br/>Navigation Root"]
    
    TechMain["technical-questions.md<br/>Index with links to years"]
    DevMain["development.md<br/>Index with links to years"]
    
    YearFiles["Year-specific files<br/>*-2019.md through *-2022.md"]
    
    SearchStrategy["Search Strategy:<br/>1. Identify topic area<br/>2. Choose channel<br/>3. Search within year files<br/>4. Look for moderator responses"]
    
    MenuFile --> TechMain
    MenuFile --> DevMain
    MenuFile --> YearFiles
    
    YearFiles --> SearchStrategy
```

### Search Recommendations by Topic

| If looking for... | Start with... | Key search terms |
|-------------------|---------------|------------------|
| API function usage | `technical-questions-*.md` | Function name, device type, "how to" |
| Bug reports/fixes | `development-*.md` | Error message, node name, "bug", "fix" |
| Release information | `news.md` | Version number (R2022a, etc.), "release", "announced" |
| Feature availability | `documentation.md` | Feature name, node type, "possible", "support" |
| Installation issues | `technical-questions-*.md` + `development-*.md` | OS name, "install", "compile", error code |
| ROS integration | `technical-questions-*.md` + `news.md` | "ROS", "ros2", "webots_ros2", topic names |

**Sources:** [docs/discord/menu.md:1-13]()

## Historical Context and Milestones

The archives document key moments in Webots development and community growth:

### Major Releases Announced

- **R2020a** (December 2019): Extern robot controller support added [docs/discord/documentation.md:338-342]()
- **R2021a** (December 2020): Camera segmentation, improved ROS2 integration [docs/discord/news.md:531-536]()
- **R2021b** (July 2021): New web rendering engine, improved ML support [docs/discord/news.md:299-311]()
- **R2022a** (December 2021): FLU/ENU coordinate system conversion, skin node [docs/discord/news.md:109-121]()

### Community Milestones

- **2000 GitHub stars** (August 2022) [docs/discord/news.md:7-13]()
- **100 contributors** (April 2022) [docs/discord/news.md:50]()
- **ROS Awards 2022 Best Software** [docs/discord/news.md:25]()
- **Default simulator in Vulcanexus ROS 2** [docs/discord/news.md:19]()

### Integration Achievements

- **ROS 2 Technical Steering Committee** member elected (October 2021) [docs/discord/news.md:175]()
- **Docker containers** released (September 2020) [docs/discord/news.md:643-651]()
- **Rust API bindings** community contribution (September 2021) [docs/discord/news.md:244-254]()
- **Haskell bindings** (HsWebots) community contribution (February 2020) [docs/discord/development-2020.md:182-228]()

**Sources:** [docs/discord/news.md:5-653]()

## Archive Maintenance

The Discord archives are maintained as static markdown files representing historical snapshots. The archive format preserves:

1. **Message metadata**: Username, role tag, timestamp
2. **Thread context**: Sequential message ordering within topics
3. **Multimedia references**: Links to Discord CDN for images and attachments
4. **User interactions**: Questions, answers, follow-ups, and resolutions

Archives are not automatically updated; they represent communication up to a specific cutoff date. For current discussions and real-time support, users should join the active Discord server at [https://discordapp.com/invite/nTWbN9m](https://discordapp.com/invite/nTWbN9m).

**Sources:** [docs/discord/news.md:1-3](), [docs/discord/technical-questions.md:1-9]()