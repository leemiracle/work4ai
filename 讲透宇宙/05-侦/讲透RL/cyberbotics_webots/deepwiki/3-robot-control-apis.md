<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 3 Robot Control APIs · fetched 2026-11-13 -->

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

