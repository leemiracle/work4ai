<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 6 External Integration · fetched 2026-11-13 -->

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ros/gibson-ros/CMakeLists.txt](examples/ros/gibson-ros/CMakeLists.txt)
- [examples/ros/gibson-ros/README.md](examples/ros/gibson-ros/README.md)
- [examples/ros/gibson-ros/misc/node_topo.jpg](examples/ros/gibson-ros/misc/node_topo.jpg)
- [examples/ros/gibson-ros/misc/slam.png](examples/ros/gibson-ros/misc/slam.png)
- [examples/ros/gibson-ros/package.xml](examples/ros/gibson-ros/package.xml)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.py](examples/ros/gibson-ros/play_turtlebot_nonviz.py)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.yaml](examples/ros/gibson-ros/play_turtlebot_nonviz.yaml)
- [examples/ros/gibson-ros/simulation_clock.py](examples/ros/gibson-ros/simulation_clock.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.py](examples/ros/gibson-ros/turtlebot_nonviz.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.yaml](examples/ros/gibson-ros/turtlebot_nonviz.yaml)

</details>



This document covers GibsonEnv's capabilities for integrating with external systems and deploying trained agents to real-world environments. The primary focus is on ROS (Robot Operating System) integration, which enables seamless transfer of simulation-trained policies to physical robots. For detailed ROS implementation specifics, see [ROS Integration](#6.1). For user interface and visualization systems, see [User Interface and Visualization](#6.2).

## Overview

GibsonEnv provides external integration capabilities that enable trained agents to transition from simulation to real-world deployment. The system supports multiple integration pathways:

| Integration Type | Primary Use Case | Key Components |
|------------------|------------------|----------------|
| ROS Integration | Real robot deployment | `gibson-ros` package, topic compatibility |
| Web Interface | Remote monitoring | UI system, visualization |
| Navigation Stack | Autonomous navigation | `turtlebot_navigation` compatibility |

## ROS Integration Architecture

The `gibson-ros` package provides a complete ROS integration layer that maintains topic compatibility with standard ROS navigation stacks. The integration follows the same node topology as `turtlebot_navigation`, enabling minimal code changes when deploying to real robots.

### ROS Node Topology

```mermaid
graph TD
    subgraph "Gibson Simulation"
        A["turtlebot_rgbd.py"]
        B["simulation_clock.py"]
    end
    
    subgraph "ROS Topics"
        C["/gibson_ros/sim_clock"]
        D["/gibson_ros/camera/rgb/image"]
        E["/gibson_ros/camera/depth/depth"]
        F["/gibson_ros/camera/depth/camera_info"]
        G["/odom"]
        H["/mobile_base/commands/velocity"]
    end
    
    subgraph "Navigation Stack"
        I["move_base"]
        J["gmapping"]
        K["hector_mapping"]
    end
    
    B -->|"publishes"| C
    A -->|"publishes"| D
    A -->|"publishes"| E
    A -->|"publishes"| F
    A -->|"publishes"| G
    A -->|"subscribes"| H
    A -->|"subscribes"| C
    
    I -->|"publishes"| H
    J -->|"subscribes"| D
    J -->|"subscribes"| E
    K -->|"subscribes"| D
    K -->|"subscribes"| E
```

Sources: [examples/ros/gibson-ros/README.md:77-110](), [examples/ros/gibson-ros/simulation_clock.py:1-18]()

### Communication Protocol

The ROS integration implements a synchronized communication protocol where simulation stepping is controlled by external clock signals:

```mermaid
sequenceDiagram
    participant SC as "simulation_clock.py"
    participant TR as "turtlebot_rgbd.py" 
    participant ENV as "TurtlebotNavigateEnv"
    participant NAV as "Navigation Stack"
    
    SC->>TR: /gibson_ros/sim_clock
    TR->>ENV: env.step(action)
    ENV->>TR: observations, reward, done, info
    TR->>NAV: sensor_msgs/Image (RGB)
    TR->>NAV: sensor_msgs/Image (depth)
    TR->>NAV: nav_msgs/Odometry
    NAV->>TR: geometry_msgs/Twist
    TR->>ENV: velocity commands
```

Sources: [examples/ros/gibson-ros/simulation_clock.py:5-11](), [examples/ros/gibson-ros/turtlebot_nonviz.py:35-37]()

## Real Robot Deployment Workflow

The deployment process leverages the domain adaptation capabilities of the Goggles system (see [Domain Adaptation (Goggles)](#7.2)) combined with ROS topic compatibility:

### Deployment Components

| Component | Simulation | Real Robot |
|-----------|------------|------------|
| Environment | `TurtlebotNavigateEnv` | Physical Turtlebot |
| Sensor Data | Gibson rendering pipeline | Hardware sensors |
| Motor Control | PyBullet physics | Hardware actuators |
| Navigation | ROS navigation stack | ROS navigation stack |

### Topic Mapping

The `gibson-ros` package publishes and subscribes to standard ROS topics:

**Published Topics:**
- `/gibson_ros/camera/rgb/image` - RGB sensor data (`sensor_msgs/Image`)
- `/gibson_ros/camera/depth/depth` - Depth sensor data (`sensor_msgs/Image`) 
- `/gibson_ros/camera/depth/depth_raw` - Raw depth data (`sensor_msgs/Image`)
- `/gibson_ros/camera/depth/camera_info` - Camera parameters (`sensor_msgs/CameraInfo`)
- `/odom` - Odometry data (`nav_msgs/Odometry`)

**Subscribed Topics:**
- `/mobile_base/commands/velocity` - Velocity commands (`geometry_msgs/Twist`)
- `/gibson_ros/sim_clock` - Simulation synchronization (`std_msgs/Int64`)

Sources: [examples/ros/gibson-ros/README.md:83-110]()

## Environment Configuration

ROS integration requires specific environment configuration through YAML files. The configuration supports both discrete and continuous action spaces:

```mermaid
graph LR
    subgraph "Configuration Files"
        A["turtlebot_nonviz.yaml"]
        B["play_turtlebot_nonviz.yaml"]
    end
    
    subgraph "Environment Parameters"
        C["envname: TurtlebotNavigateEnv"]
        D["is_discrete: true/false"]
        E["output: [nonviz_sensor]"]
        F["mode: gui/headless"]
    end
    
    subgraph "ROS Scripts"
        G["turtlebot_nonviz.py"]
        H["play_turtlebot_nonviz.py"]
    end
    
    A --> C
    A --> D
    B --> E
    A --> F
    C --> G
    D --> G
    E --> H
    F --> H
```

Sources: [examples/ros/gibson-ros/turtlebot_nonviz.yaml:1-31](), [examples/ros/gibson-ros/play_turtlebot_nonviz.yaml:1-31]()

## Installation and Dependencies

The ROS integration requires Python 2.7 compatibility and specific dependency management:

### Package Dependencies

The `gibson-ros` package declares dependencies in `package.xml`:
- `roscpp` - C++ ROS libraries
- `rospy` - Python ROS libraries  
- `std_msgs` - Standard message types
- `turtlebot_navigation` - Navigation stack
- `map_server` - Map serving capabilities

### Environment Setup Requirements

1. ROS Kinetic installation
2. Python 2.7 virtual environment (ROS compatibility requirement)
3. Gibson installed from source
4. Path and PYTHONPATH configuration for conda/anaconda conflicts

Sources: [examples/ros/gibson-ros/package.xml:51-64](), [examples/ros/gibson-ros/README.md:23-43]()

## Supported Navigation Algorithms

The ROS integration supports multiple SLAM and navigation algorithms through launch file configurations:

| Algorithm | Launch Command | Use Case |
|-----------|----------------|----------|
| GMapping | `roslaunch gibson-ros turtlebot_gmapping.launch` | Grid-based SLAM |
| Hector Mapping | `roslaunch gibson-ros turtlebot_hector_mapping.launch` | Scan-matching SLAM |
| Navigation Stack | `roslaunch gibson-ros turtlebot_navigation.launch` | Path planning with pre-built maps |

Sources: [examples/ros/gibson-ros/README.md:63-67]()

---

