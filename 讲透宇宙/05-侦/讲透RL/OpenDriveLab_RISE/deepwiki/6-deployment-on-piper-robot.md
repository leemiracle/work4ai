<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 6 Deployment on Piper Robot · fetched 2026-11-13 -->

# Deployment on Piper Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch](deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch)
- [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py](deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py)
- [deploy/data_collection/collect_data.py](deploy/data_collection/collect_data.py)
- [deploy/data_collection/collect_inference_data.py](deploy/data_collection/collect_inference_data.py)
- [deploy/multi_camera.launch](deploy/multi_camera.launch)
- [deploy/piper_deploy.py](deploy/piper_deploy.py)
- [docs/deploy.md](docs/deploy.md)

</details>



This section provides an overview of deploying trained VLA policies on the Agilex Piper dual-arm robot. The deployment pipeline spans hardware-level ROS communication, real-time inference with temporal action smoothing, and standardized data collection for both teleoperation and autonomous execution.

### System Overview

The deployment architecture connects the physical robot (running ROS Noetic) to the RISE policy server via a high-speed WebSocket interface. The system is designed for low-latency control by decoupling the observation-inference loop from the hardware execution loop.

#### Hardware and Software Bridge
The system utilizes a master-slave configuration for the Piper arms. The `C_PiperRosNode` class in [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py:33-35]() manages the CAN-bus communication via the `piper_sdk` [deploy/Piper_ros_private-ros-noetic/src/piper/scripts/piper_start_ms_node.py:18-19]().

| Component | Entity / Script | Role |
| :--- | :--- | :--- |
| **Robot Node** | `C_PiperRosNode` | Interfaces with CAN ports (e.g., `can_left`, `can_right`) to publish joint states and receive commands [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch:6-18](). |
| **Sensors** | `multi_camera.launch` | Manages three RealSense cameras (High, Right Wrist, Left Wrist) [deploy/multi_camera.launch:2-8](). |
| **Inference Client** | `WebsocketClientPolicy` | Communicates with the remote policy server to receive action chunks [deploy/piper_deploy.py:17-17](). |
| **Buffer** | `StreamActionBuffer` | Handles temporal smoothing of overlapping action chunks [deploy/piper_deploy.py:126-132](). |

#### Deployment Logic Flow
The following diagram illustrates the relationship between the physical ROS entities and the deployment code:

**Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "ROS Space"
        ROS_JS["/puppet/joint_states"]
        ROS_IMG["/camera_f/color/image_raw"]
        ROS_CMD["/control/end_pose_left"]
    end

    subgraph "Deployment Code (piper_deploy.py)"
        RO["RosOperator"]
        IFN["inference_fn_non_blocking_fast"]
        SAB["StreamActionBuffer"]
    end

    RO -- "Subscribes" --> ROS_JS
    RO -- "Subscribes" --> ROS_IMG
    IFN -- "Gets Obs" --> RO
    IFN -- "Pushes Chunks" --> SAB
    SAB -- "Publishes Actions" --> ROS_CMD
    
    style RO fill:none,stroke-dasharray: 5 5
    style SAB fill:none,stroke-dasharray: 5 5
```
Sources: [deploy/piper_deploy.py:46-52](), [deploy/piper_deploy.py:126-132](), [deploy/Piper_ros_private-ros-noetic/src/piper/launch/start_ms_piper.launch:10-13]()

---

### Real-Time Inference Deployment

The core deployment script, `piper_deploy.py`, implements a non-blocking inference loop that ensures the robot remains responsive even when the network-bound policy inference fluctuates in latency.

- **Non-Blocking Loop**: The `inference_fn_non_blocking_fast` function [deploy/piper_deploy.py:46-52]() continuously captures observations, sends them to the server, and integrates received actions into a buffer without blocking the main control thread.
- **Temporal Smoothing**: To prevent jerky movements between action chunks, the `StreamActionBuffer` [deploy/piper_deploy.py:126-132]() implements an `integrate_new_chunk` method [deploy/piper_deploy.py:154-165](). This performs exponential weighting or linear blending between the tail of the current execution sequence and the head of the newly arrived chunk.
- **Latency Compensation**: The system uses a latency trimming parameter (`max_k`) to drop stale frames from the front of new inference results [deploy/piper_deploy.py:168-171]().

For details, see [Real-Time Inference Deployment](#6.1).

---

### Data Collection and HDF5 Recording

RISE supports two primary modes of data collection to facilitate imitation learning and reinforcement learning.

#### Teleoperation Collection
Using `collect_data.py`, operators can record manual demonstrations. The `RosOperator` class [deploy/data_collection/collect_data.py:123-130]() synchronizes joint states from both master and slave arms while capturing multi-view video streams. Data is saved in HDF5 format with synchronized timestamps [deploy/data_collection/collect_data.py:64-68]().

#### Inference-Mode Collection
The `collect_inference_data.py` script allows recording the robot while it is under policy control. It uses the `InferenceDataCollector` class [deploy/data_collection/collect_inference_data.py:43-44]() to manage episode lifecycles.

**Data Collection Architecture**
```mermaid
graph LR
    subgraph "Hardware Interface"
        MS["Master Arm"]
        SL["Slave Arm"]
        CAM["RealSense Cameras"]
    end

    subgraph "Collection Logic (collect_data.py)"
        RO_COL["RosOperator"]
        SD["save_data"]
    end

    subgraph "Storage"
        HDF5["episode_X.hdf5"]
        VID["video/cam_high/"]
    end

    MS -- "JointState" --> RO_COL
    SL -- "JointState" --> RO_COL
    CAM -- "Image" --> RO_COL
    RO_COL -- "timesteps/actions" --> SD
    SD -- "H5PY" --> HDF5
    SD -- "PyAV" --> VID
```
Sources: [deploy/data_collection/collect_data.py:64-86](), [deploy/data_collection/collect_data.py:123-142](), [deploy/data_collection/collect_inference_data.py:43-56]()

- **Success/Failure Labeling**: During inference collection, the script prompts the user to classify the episode as a success or failure [deploy/data_collection/collect_inference_data.py:117-121](), which is critical for downstream RL value model training.
- **Format Conversion**: Collected HDF5 files include `qpos`, `qvel`, and `effort` for 14 degrees of freedom (dual 6-DOF arms + grippers) [deploy/data_collection/collect_data.py:91-93]().

For details, see [Data Collection and HDF5 Recording](#6.2).

---

