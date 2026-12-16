<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · page 4 Data Collection · fetched 2026-11-13 -->

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/source/lfd/RofuncRL/AMP.md](doc/source/lfd/RofuncRL/AMP.md)
- [doc/source/lfd/RofuncRL/ASE.md](doc/source/lfd/RofuncRL/ASE.md)
- [doc/source/lfd/RofuncRL/PPO.md](doc/source/lfd/RofuncRL/PPO.md)
- [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py)
- [examples/learning_rl/README.rst](examples/learning_rl/README.rst)
- [rofunc/config/learning/model_zoo.json](rofunc/config/learning/model_zoo.json)
- [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml](rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml)
- [rofunc/devices/optitrack/process.py](rofunc/devices/optitrack/process.py)
- [rofunc/devices/optitrack/visualize.py](rofunc/devices/optitrack/visualize.py)
- [scripts/utils/gif_cropping.sh](scripts/utils/gif_cropping.sh)
- [scripts/utils/gif_watermark.sh](scripts/utils/gif_watermark.sh)
- [scripts/utils/mp4_to_gif.sh](scripts/utils/mp4_to_gif.sh)
- [scripts/utils/zed_record.sh](scripts/utils/zed_record.sh)
- [scripts/utils/zed_setup.sh](scripts/utils/zed_setup.sh)

</details>



The Data Collection system in Rofunc provides tools for capturing, processing, and visualizing data from various sensors and devices. This data serves as the foundation for robot learning from demonstration (LfD), reinforcement learning (RL), and other machine learning approaches in the Rofunc framework. For information about how this data is used in learning algorithms, see [Learning Framework](#2).

## Overview

Rofunc supports multiple data collection devices, each with capabilities for recording, exporting, and visualizing data. The system is designed to be modular, allowing users to collect data from different sources based on their specific requirements.

```mermaid
graph TD
    subgraph "Data Collection System"
        direction LR
        
        subgraph "Motion Capture"
            Optitrack["Optitrack"]
            Xsens["Xsens"]
        end
        
        subgraph "Visual"
            ZED["ZED Cameras"]
        end
        
        subgraph "Physiological"
            EMG["EMG Sensors"]
        end
        
        MModal["Multi-Modal Synchronization"]
        
        subgraph "Data Processing"
            Record["Recording"]
            Export["Exporting"]
            Visualize["Visualization"]
            Process["Processing"]
        end
        
        Optitrack --> Record
        Xsens --> Record
        ZED --> Record
        EMG --> Record
        
        Record --> Export
        Export --> Visualize
        Export --> Process
        
        MModal -.-> |"Synchronizes"| Record
    end
```

Sources: [rofunc/devices/optitrack/process.py](), [rofunc/devices/optitrack/visualize.py](), [README.md:105-119]()

## Supported Data Collection Devices

### Optitrack Motion Capture

Optitrack is a motion capture system that tracks the position and orientation of objects in 3D space. Rofunc provides comprehensive tools for working with Optitrack data:

#### Data Structure

Optitrack data in Rofunc is organized around objects tracked in the capture volume. Each object has:

- Position and rotation data
- Associated markers (if applicable)
- Unique identifiers

```mermaid
classDiagram
    class "OptitrackObject" {
        type: string
        pose: dict
        markers: dict
        id: set
    }
    
    class "Pose" {
        Position: {X, Y, Z}
        Rotation: {X, Y, Z, W}
    }
    
    class "Marker" {
        pose: {Position: {X, Y, Z}}
    }
    
    "OptitrackObject" --> "Pose" : has
    "OptitrackObject" --> "Marker" : has many
```

Sources: [rofunc/devices/optitrack/process.py:38-100]()

#### Data Processing

Rofunc provides functions for extracting and processing Optitrack data:

- `get_objects()`: Extracts the structure of objects from CSV files
- `data_clean()`: Processes raw data into usable formats
- `export()`: Exports rigid body motion data in a standard format

The processed data can be used for robot learning, motion analysis, or visualization.

```mermaid
flowchart TD
    A["Raw CSV File"] --> B["get_objects()"]
    B --> C["Dictionary of Objects"]
    A --> D["data_clean()"]
    D --> E["Cleaned Data (Pandas DataFrame or Numpy Array)"]
    A --> F["export()"]
    F --> G["Motion Data Array [frames, bodies, 7]"]
```

Sources: [rofunc/devices/optitrack/process.py:102-243]()

#### Visualization

The `visualize_objects()` function provides 3D visualization of Optitrack data, with options for:

- Displaying object markers
- Saving animations as GIFs
- Different scaling modes
- Customizing the up axis

Sources: [rofunc/devices/optitrack/visualize.py:27-151]()

### Xsens Motion Capture

Xsens is an inertial motion capture system that provides full-body motion data. Rofunc supports:

- Recording data from Xsens MVN system
- Exporting data to standard formats
- Visualizing motion data

Sources: [README.md:107]()

### ZED Cameras

ZED cameras are stereoscopic cameras that provide depth information alongside RGB images. Rofunc includes tools for:

- Setting up ZED SDK
- Recording synchronized RGB and depth data
- Exporting data to standard formats
- Visualizing the captured data

Sources: [scripts/utils/zed_record.sh](), [scripts/utils/zed_setup.sh]()

### EMG Sensors

Electromyography (EMG) sensors measure electrical activity produced by skeletal muscles. Rofunc provides:

- Recording tools for EMG data
- Export functions to convert raw data to usable formats

Sources: [README.md:113-114]()

### Multi-Modal Synchronization

For experiments requiring multiple sensors, Rofunc offers tools to synchronize data from different sources, ensuring temporal alignment for analysis and learning.

Sources: [README.md:115-116]()

## Integration with Learning Pipeline

The data collected through these tools serves as input to the learning components of Rofunc. The diagram below illustrates how data flows from collection to learning and eventually to robot control.

```mermaid
graph LR
    subgraph "Data Collection"
        MoCap["Motion Capture<br>(Optitrack/Xsens)"]
        ZED["ZED Cameras"]
        EMG["EMG Sensors"]
    end
    
    subgraph "Data Processing"
        Clean["Data Cleaning"]
        Format["Formatting"]
        Feature["Feature Extraction"]
    end
    
    subgraph "Learning"
        RofuncRL["Reinforcement Learning<br>(RofuncRL)"]
        RofuncML["Machine Learning<br>(TPGMM, GMR)"]
        RofuncIL["Imitation Learning"]
    end
    
    subgraph "Deployment"
        Planning["Planning"]
        Control["Control"]
        Sim["Simulation"]
        Robot["Real Robot"]
    end
    
    MoCap --> Clean
    ZED --> Clean
    EMG --> Clean
    
    Clean --> Format
    Format --> Feature
    
    Feature --> RofuncRL
    Feature --> RofuncML
    Feature --> RofuncIL
    
    RofuncRL --> Planning
    RofuncML --> Planning
    RofuncIL --> Planning
    
    Planning --> Control
    Control --> Sim
    Control --> Robot
```

Sources: [README.md:31-35](), [README.md:105-119]()

## Example Use Cases

### Robot Grasping with qbSoftHand

Data collected from motion capture systems can be used to train grasping policies for soft robotic hands. The `CURIQbSoftHandSynergyGrasp` task in Rofunc demonstrates this:

```mermaid
flowchart TD
    A["Motion Capture<br>Data Collection"] --> B["Data Processing"]
    B --> C["Training with RofuncRL<br>(PPO Algorithm)"]
    C --> D["Trained Grasping Policy"]
    D --> E["Deployment to<br>CURI Robot with qbSoftHand"]
```

Sources: [examples/learning_rl/IsaacGym_RofuncRL/example_DexterousHands_RofuncRL.py](), [rofunc/config/learning/rl/task/CURIQbSoftHandSynergyGrasp.yaml]()

### Humanoid Motion Learning

Motion capture data can be used with algorithms like AMP (Adversarial Motion Priors) and ASE (Adversarial Skill Embeddings) to teach humanoid robots complex movements:

```mermaid
flowchart LR
    A["Human Motion Capture<br>(Optitrack/Xsens)"] --> B["Motion Processing"]
    B --> C["Learning Algorithms<br>(AMP, ASE)"]
    C --> D["Motion Style<br>and Skills"]
    D --> E["Humanoid Robot<br>Motion Control"]
```

Sources: [doc/source/lfd/RofuncRL/AMP.md](), [doc/source/lfd/RofuncRL/ASE.md]()

## API Reference

### Optitrack Functions

| Function | Description |
|----------|-------------|
| `get_objects(input_path)` | Returns a dictionary of objects from Optitrack data |
| `data_clean(input_path, legacy, objs, no_unlabeled, save)` | Cleans and processes Optitrack data |
| `data_clean_legacy(input_path, demo_csv, out_path)` | Legacy version of data cleaning function |
| `data_clean_batch(input_dir)` | Process multiple Optitrack datasets |
| `export(input_dir)` | Export rigid body motion data |
| `visualize_objects(parent_dir, objs, meta, show_markers, save_gif, scale, up_axis)` | Visualize Optitrack data in 3D |

Sources: [rofunc/devices/optitrack/process.py](), [rofunc/devices/optitrack/visualize.py]()

## Summary

The Data Collection system in Rofunc provides a comprehensive set of tools for capturing, processing, and visualizing data from various sensors and devices. This data forms the foundation for robot learning from demonstration, reinforcement learning, and other machine learning approaches. The modular design allows users to collect data from different sources based on their specific requirements, while integration with the learning pipeline ensures seamless flow from data collection to robot control.

---

