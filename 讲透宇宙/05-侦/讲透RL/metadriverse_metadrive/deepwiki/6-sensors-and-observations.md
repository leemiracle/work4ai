<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 6 Sensors and Observations · fetched 2026-11-13 -->

# Sensors and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



MetaDrive provides a comprehensive perception system supporting multiple sensor types and observation formats. Sensors capture raw data from the simulation (images, depth, point clouds), while observation classes process and structure this data for agent consumption. The system supports both CPU and GPU-accelerated rendering pipelines for efficient training.

This page covers the camera system architecture, specific camera types, image observation classes, CUDA rendering, and top-down rendering. For state-based observations (LiDAR, vehicle state), see the observation documentation. For rendering configuration, see page 11.

## Observation System

The observation system builds on top of sensors to create structured observations for agents:

```mermaid
graph TD
    classDef highlightClass fill:#f5f5f5,stroke:#333,stroke-width:1px

    BaseObservation["BaseObservation"] --> StateObservation["StateObservation\n(Vehicle state info)"]
    BaseObservation --> ImageObservation["ImageObservation\n(Camera images)"]
    BaseObservation --> TopDownObservation["TopDownObservation\n(Bird's-eye view)"]
    
    StateObservation --> LidarStateObservation["LidarStateObservation\n(LiDAR + State)"]
    ImageObservation --> ImageStateObservation["ImageStateObservation\n(Images + State)"]
    
    Sensors["Sensors"] -.->|"perceive()"| BaseObservation
    BaseObservation -.->|"observe()"| Agent["Agent"]
    
    class BaseObservation highlightClass
```

Sources: [metadrive/obs/image_obs.py](). [documentation/source/obs.ipynb]().

### State Observation

`StateObservation` provides low-level information about the vehicle state and surroundings:

1. **Ego State**: Vehicle information like velocity, steering, and heading
2. **Navigation**: Guidance information like checkpoints and path
3. **Surrounding**: Information about nearby objects

The state vector is normalized to [0,1] range for consistency.

Sources: [documentation/source/obs.ipynb]().

### Image Observation

`ImageObservation` captures visual information from cameras:

```python
class ImageObservation(BaseObservation):
    """
    Use only image info as input
    """
    STACK_SIZE = 3  # use continuous 3 image as the input
```

Key features:
- Supports image stacking (multiple sequential frames)
- Optionally normalizes pixel values to [0,1]
- Supports CUDA acceleration

Sources: [metadrive/obs/image_obs.py:48-109]().

### Combined Observations

`ImageStateObservation` combines camera images with state information:

```python
class ImageStateObservation(BaseObservation):
    """
    Use ego state info, navigation info and front cam image/top down image as input
    The shape needs special handling
    """
    IMAGE = "image"
    STATE = "state"
```

This provides a rich observation that includes both visual and state data, allowing for more complex decision-making.

Sources: [metadrive/obs/image_obs.py:17-46]().

## Data Flow

The data flow from environment to agent follows a clear path:

```mermaid
sequenceDiagram
    participant Environment
    participant Sensor
    participant Observation
    participant Agent

    Environment->>Sensor: Update world state
    Sensor->>Sensor: perceive()
    Sensor->>Observation: provide sensor data
    Observation->>Observation: observe()
    Observation->>Agent: structured observation
    Agent->>Environment: action
```

1. The environment updates the world state
2. Sensors capture information via `perceive()`
3. Observations process sensor data via `observe()`
4. Agents receive structured observations for decision-making

Sources: [metadrive/component/sensors/base_camera.py](). [metadrive/obs/image_obs.py]().

## Sensor Configuration

Sensors can be configured through the environment configuration:

```python
env_config = {
    "image_observation": True,  # Enable image rendering
    "sensors": {
        "rgb_camera": (RGBCamera, 84, 84),  # (sensor_class, width, height)
        "lidar": (PointCloudLiDAR, 240, 50)  # (sensor_class, num_rays, max_distance)
    },
    "vehicle_config": {
        "image_source": "rgb_camera"  # Use this sensor for observations
    }
}
```

The `sensors` dictionary maps sensor names to their configuration, allowing for flexible sensor setups.

Sources: [documentation/source/sensors.ipynb]().

## Using Sensors and Observations

### Creating a Sensor

To create a new sensor, you need to:

1. Define a sensor class that inherits from `BaseSensor`
2. Implement the `perceive()` method
3. Register the sensor in the environment configuration

Example:

```python
from metadrive.component.sensors.base_sensor import BaseSensor

class MySensor(BaseSensor):
    def __init__(self, engine, param1, param2):
        super().__init__()
        self.engine = engine
        self.param1 = param1
        self.param2 = param2
        
    def perceive(self, *args, **kwargs):
        # Capture and return information
        return data
```

Then, register the sensor in the environment configuration:

```python
env_config = {
    "sensors": {
        "my_sensor": (MySensor, param1_value, param2_value)
    }
}
```

### Implementing a Custom Observation

To create a custom observation:

1. Inherit from `BaseObservation`
2. Define the observation space
3. Implement the `observe()` method

Example:

```python
from metadrive.obs.observation_base import BaseObservation
import gymnasium as gym
import numpy as np

class MyObservation(BaseObservation):
    @property
    def observation_space(self):
        return gym.spaces.Box(
            low=0, high=1, shape=(10,), dtype=np.float32
        )
        
    def observe(self, vehicle):
        # Access sensors and process data
        sensor_data = self.engine.get_sensor("my_sensor").perceive()
        # Process data
        return processed_data
```

## Technical Details

### CUDA Support

MetaDrive provides CUDA acceleration for image sensors through direct GPU memory access:

```python
# CUDA support in BaseCamera
if self.enable_cuda:
    assert _cuda_enable, "Can not enable cuda rendering pipeline"
    # Setup CUDA rendering
    self.cuda_texture = Texture()
    self.buffer.addRenderTexture(self.cuda_texture, GraphicsOutput.RTMBindOrCopy)
```

This enables efficient image transfer between the renderer and deep learning frameworks like PyTorch.

Sources: [metadrive/component/sensors/base_camera.py:89-97]().

### Performance Considerations

When using sensors, especially camera-based ones, consider these performance factors:

1. **Resolution**: Higher resolutions require more memory and processing time
2. **Sensor Count**: Each active sensor adds rendering overhead
3. **CUDA Acceleration**: Enable for better performance with deep learning frameworks
4. **Stacked Frames**: Increasing `stack_size` increases memory usage

The configuration should balance the information needs of your agent with performance requirements.

## Summary

MetaDrive's sensor and observation system provides a flexible framework for capturing and processing environmental information. From basic state vectors to rich visual data, the system supports a wide range of sensing modalities and observation types. The modular design allows for easy extension with custom sensors and observations, enabling diverse research applications.

---

