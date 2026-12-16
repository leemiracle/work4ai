<!-- source: DeepWiki mcp.deepwiki.com · repo GokulNC/Setting-Up-CARLA-Reinforcement-Learning · page 5 Configuration and Utilities · fetched 2026-12-07 -->

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_config.py](Environment/carla_config.py)
- [Environment/utils.py](Environment/utils.py)

</details>



This document covers the configuration system and utility functions that provide foundational support for the CARLA Reinforcement Learning environment. The configuration system defines rendering parameters, semantic segmentation classes, and color mappings used throughout the environment. The utility library provides essential functions for image processing, data conversion, process management, and statistical operations.

For information about how these components integrate with the core environment wrapper, see [Core Environment System](#3). For details about CARLA server integration that uses these utilities, see [CARLA Integration](#6).

## Configuration System Overview

The configuration system is centralized in `carla_config.py`, which defines static parameters used by the environment wrapper and rendering system. These configurations control visual output dimensions, semantic segmentation mappings, and display parameters.

```mermaid
graph TB
    subgraph "Configuration Constants"
        RESOLUTION["Resolution Settings<br/>server_height: 360<br/>server_width: 360<br/>render_height: 360<br/>render_width: 360"]
        SCALE["Scale Factor<br/>scale_factor: 0.375"]
        CLASSES["Segmentation Classes<br/>no_of_classes: 13<br/>class_grouping"]
        COLORS["Color Mappings<br/>colors_segment[13]"]
    end
    
    subgraph "Environment Components"
        ENV["CarlaEnvironmentWrapper"]
        RENDERER["Renderer"]
        SENSORS["Camera Sensors"]
    end
    
    subgraph "Utility Functions"
        SEG_UTILS["convert_segmented_to_rgb()"]
        DEPTH_UTILS["depthmap_to_rgb()"]
        IMAGE_UTILS["Image Processing"]
    end
    
    RESOLUTION --> ENV
    RESOLUTION --> RENDERER
    SCALE --> SENSORS
    CLASSES --> SEG_UTILS
    COLORS --> SEG_UTILS
    
    SEG_UTILS --> RENDERER
    DEPTH_UTILS --> RENDERER
    IMAGE_UTILS --> ENV
    
    ENV --> SENSORS
    SENSORS --> RENDERER
```

**Configuration Structure and Usage**

| Configuration Category | Parameters | Purpose |
|------------------------|------------|---------|
| **Rendering Dimensions** | `server_height`, `server_width`, `render_height`, `render_width` | Define camera sensor output and display dimensions |
| **Scaling** | `scale_factor: 0.375` | Controls depth map normalization and sensor scaling |
| **Semantic Classes** | `no_of_classes: 13`, `class_grouping` | Maps CARLA semantic segmentation classes to channels |
| **Color Mapping** | `colors_segment[13]` | RGB color values for each segmentation class visualization |

Sources: [Environment/carla_config.py:1-50]()

## Utility Function Categories

The utility library in `utils.py` provides comprehensive support functions organized into several functional categories. These utilities handle everything from image processing to process management and statistical analysis.

```mermaid
graph LR
    subgraph "Image Processing Utilities"
        SAVE_IMG["save_image()"]
        SEG_TO_RGB["convert_segmented_to_rgb()"]
        DEPTH_PROCESSING["depthmap_to_rgb()<br/>depthmap_to_grey()"]
        COALESCE["coalesce_depth_and_segmentation()"]
        PNG_SAVE["save_depthmap_as_16bit_png()"]
    end
    
    subgraph "Data Conversion Utilities"
        ENUM_CLASS["Enum Class<br/>RunPhase"]
        DICT_CLASS["DictToClass<br/>ClassToDict"]
        PARSE_UTILS["parse_bool()<br/>parse_int()"]
        CONVERT_ASCII["convert_to_ascii()"]
    end
    
    subgraph "Process Management"
        PORT_MGR["get_open_port()"]
        PROCESS_CHECK["is_process_alive()"]
        CMD_RUN["cmd_line_run()<br/>threaded_cmd_line_run()"]
        GPU_CONTROL["set_gpu()<br/>set_cpu()"]
    end
    
    subgraph "Statistical Analysis"
        SIGNAL["Signal Class"]
        RUNNING_STAT["RunningStat Class"]
        OBSERVATION_STACK["stack_observation()"]
        AXIS_SWITCH["switch_axes_order()"]
    end
    
    subgraph "File System Operations"
        JSON_OPS["read_json()<br/>write_json()"]
        PATH_OPS["break_file_path()<br/>create_dir()"]
        VALIDATION["path_is_valid_dir()"]
    end
```

Sources: [Environment/utils.py:1-520]()

## Image Processing Pipeline

The image processing utilities handle the conversion and visualization of CARLA sensor data, particularly for depth maps and semantic segmentation images.

**Segmentation Processing Flow**

```mermaid
flowchart TD
    RAW_SEG["Raw Segmentation Image<br/>Class IDs per pixel"]
    COLOR_MAP["colors_segment Array<br/>RGB values for 13 classes"]
    CLASS_GROUP["class_grouping Configuration<br/>Channel combinations"]
    
    CONVERT_FUNC["convert_segmented_to_rgb()"]
    COALESCE_FUNC["coalesce_depth_and_segmentation()"]
    
    RGB_OUTPUT["RGB Visualization<br/>Colored segmentation"]
    CHANNEL_OUTPUT["Multi-channel Output<br/>Depth per class"]
    
    RAW_SEG --> CONVERT_FUNC
    COLOR_MAP --> CONVERT_FUNC
    CONVERT_FUNC --> RGB_OUTPUT
    
    RAW_SEG --> COALESCE_FUNC
    CLASS_GROUP --> COALESCE_FUNC
    DEPTH_MAP["Depth Map"] --> COALESCE_FUNC
    COALESCE_FUNC --> CHANNEL_OUTPUT
```

**Depth Map Processing**

The depth processing utilities convert raw CARLA depth data into various visualization formats:

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `depthmap_to_rgb()` | Raw depth array | RGB color-coded image | Visual depth representation (blue=near, red=far) |
| `depthmap_to_grey()` | Raw depth array | Grayscale image | Grayscale depth visualization |
| `save_depthmap_as_16bit_png()` | Raw depth array | 16-bit PNG file | KITTI-format ground truth export |

Sources: [Environment/utils.py:85-208]()

## Process Management System

The utility library includes robust process management functions that support CARLA server lifecycle management and distributed training scenarios.

```mermaid
graph TB
    subgraph "Process Control"
        GET_PORT["get_open_port()<br/>Socket-based port allocation"]
        PROCESS_CHECK["is_process_alive(pid)<br/>OS-level process validation"]
        KILLED_LIST["killed_processes[]<br/>Global termination list"]
    end
    
    subgraph "Command Execution"
        CMD_RUN["cmd_line_run()<br/>Synchronous execution"]
        THREADED_CMD["threaded_cmd_line_run()<br/>Asynchronous execution"]
        TIMEOUT_MGR["timeout Context Manager<br/>Signal-based timeout"]
    end
    
    subgraph "GPU Management"
        SET_GPU["set_gpu(gpu_id)<br/>CUDA_VISIBLE_DEVICES"]
        SET_CPU["set_cpu()<br/>CPU-only mode"]
    end
    
    GET_PORT --> CMD_RUN
    CMD_RUN --> THREADED_CMD
    PROCESS_CHECK --> KILLED_LIST
    KILLED_LIST --> THREADED_CMD
    
    SET_GPU --> CMD_RUN
    SET_CPU --> CMD_RUN
    TIMEOUT_MGR --> CMD_RUN
```

**Port Management**

The `get_open_port()` function provides dynamic port allocation for CARLA server instances in distributed training:

- Creates temporary socket binding to find available ports
- Ensures no port conflicts between multiple CARLA instances
- Returns integer port number for server process spawning

**Process Lifecycle Control**

The process management utilities handle CARLA server processes:
- `is_process_alive(pid)` validates server process status using OS signals
- `threaded_cmd_line_run()` enables non-blocking server startup
- Global `killed_processes` list coordinates clean termination

Sources: [Environment/utils.py:210-318](), [Environment/utils.py:427-451]()

## Statistical Analysis Components

The utility library provides statistical analysis classes for monitoring training performance and managing observation data.

```mermaid
graph LR
    subgraph "Signal Class"
        SIGNAL_ADD["add_sample(sample)<br/>Accumulate values"]
        SIGNAL_STATS["get_mean(), get_max()<br/>get_min(), get_stdev()"]
        SIGNAL_RESET["reset()<br/>Clear accumulator"]
    end
    
    subgraph "RunningStat Class"
        RUNNING_PUSH["push(sample)<br/>Online statistics"]
        RUNNING_PROPS["mean, var, std<br/>Properties"]
        RUNNING_SHAPE["shape<br/>Multi-dimensional support"]
    end
    
    subgraph "Observation Processing"
        STACK_OBS["stack_observation()<br/>Frame stacking"]
        SWITCH_AXES["switch_axes_order()<br/>Channel format conversion"]
        LAZY_STACK["LazyStack Class<br/>Memory-efficient stacking"]
    end
    
    SIGNAL_ADD --> SIGNAL_STATS
    SIGNAL_STATS --> SIGNAL_RESET
    
    RUNNING_PUSH --> RUNNING_PROPS
    RUNNING_PROPS --> RUNNING_SHAPE
    
    STACK_OBS --> SWITCH_AXES
    SWITCH_AXES --> LAZY_STACK
```

**Signal Class Usage**

The `Signal` class accumulates scalar or array values for statistical analysis:
- Maintains running list of samples for episode metrics
- Provides statistical summaries (mean, max, min, standard deviation)
- Supports both scalar values and numpy arrays

**RunningStat Class**

The `RunningStat` class implements Welford's online algorithm for computing running statistics:
- Memory-efficient computation without storing all samples
- Supports multi-dimensional arrays with shape preservation
- Provides real-time mean and variance calculation

Sources: [Environment/utils.py:321-425](), [Environment/utils.py:453-520]()

## Configuration and Utility Integration

The configuration and utility systems work together to support the core environment functionality through well-defined interfaces and shared constants.

```mermaid
graph TB
    subgraph "carla_config.py"
        CONFIG_CONSTANTS["Configuration Constants<br/>Dimensions, Classes, Colors"]
    end
    
    subgraph "utils.py Function Categories"
        IMAGE_FUNCS["Image Processing<br/>convert_segmented_to_rgb<br/>depthmap_to_rgb"]
        PROCESS_FUNCS["Process Management<br/>get_open_port<br/>threaded_cmd_line_run"]
        STAT_FUNCS["Statistics<br/>Signal, RunningStat<br/>stack_observation"]
        DATA_FUNCS["Data Conversion<br/>Enum, DictToClass<br/>switch_axes_order"]
    end
    
    subgraph "Core Environment Usage"
        ENV_WRAPPER["CarlaEnvironmentWrapper<br/>Server management<br/>Observation processing"]
        RENDERER["Renderer<br/>Visual display<br/>Image formatting"]
        HUMAN_PLAY["human_play.py<br/>Manual control<br/>Real-time display"]
    end
    
    CONFIG_CONSTANTS --> IMAGE_FUNCS
    CONFIG_CONSTANTS --> RENDERER
    
    IMAGE_FUNCS --> ENV_WRAPPER
    IMAGE_FUNCS --> RENDERER
    
    PROCESS_FUNCS --> ENV_WRAPPER
    STAT_FUNCS --> ENV_WRAPPER
    DATA_FUNCS --> ENV_WRAPPER
    
    ENV_WRAPPER --> HUMAN_PLAY
    RENDERER --> HUMAN_PLAY
```

**Integration Patterns**

| Component | Uses Configuration | Uses Utilities | Purpose |
|-----------|-------------------|----------------|---------|
| **CarlaEnvironmentWrapper** | Resolution settings, scale factor | Process management, image processing, statistics | Core RL interface |
| **Renderer** | Color mappings, dimensions | Image conversion functions | Visual display system |
| **Camera Sensors** | Class groupings, scale factor | Depth processing, segmentation conversion | Sensor data pipeline |
| **human_play.py** | Display dimensions | Image utilities, observation stacking | Manual control interface |

Sources: [Environment/carla_config.py:1-50](), [Environment/utils.py:1-520]()

---

