<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 5 Data Collection and Storage · fetched 2026-11-13 -->

# Data Collection and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [episode_storage.py](episode_storage.py)

</details>



## Purpose and Overview

This document describes how TidyBot2 collects, stores, and manages demonstration data for imitation learning. The data collection system is responsible for recording human-guided demonstrations through the phone teleoperation interface, organizing them into episodes, and preparing them for subsequent training of policies. For information about the conversion of collected data to robomimic's HDF5 format, see [Data Conversion](#5.1).

The data collection system is a critical component in the imitation learning pipeline, serving as the bridge between human demonstrations and policy training.

```mermaid
flowchart LR
    subgraph "Human Teleoperation"
        PhoneTeleop["Phone Teleoperation"]
        GamepadTeleop["Gamepad Teleop"]
    end
    
    subgraph "Data Collection System" 
        EpisodeWriter["EpisodeWriter"]
        DiskStorage["Episode Directory"]
    end
    
    subgraph "Data Utilization"
        EpisodeReader["EpisodeReader"]
        Replay["Episode Replay"]
        Conversion["Data Conversion"]
        Training["Policy Training"]
    end
    
    PhoneTeleop --> |"observations, actions"| EpisodeWriter
    GamepadTeleop --> |"observations, actions"| EpisodeWriter
    EpisodeWriter --> |"flush_async()"| DiskStorage
    DiskStorage --> EpisodeReader
    EpisodeReader --> Replay
    EpisodeReader --> Conversion
    Conversion --> Training
```

Sources: [episode_storage.py](), [README.md:150-170]()

## Episode Collection

During teleoperation sessions, the system collects sequential data points that include:

1. **Timestamps**: When each observation and action occurred
2. **Observations**: Robot state and sensor data (proprioception, images)
3. **Actions**: Commands sent to the robot (base movement, arm position, gripper state)

The `EpisodeWriter` class is responsible for collecting this data during operation and then storing it to disk in a structured format when an episode is completed.

### Data Collection Process

```mermaid
sequenceDiagram
    participant Teleop as "Teleop Interface"
    participant Writer as "EpisodeWriter"
    participant Thread as "Flush Thread"
    participant Disk as "Disk Storage"
    
    Note over Teleop,Writer: During episode
    loop For each step in episode
        Teleop->>Writer: step(observation, action)
        Writer->>Writer: Store in memory
    end
    
    Note over Teleop,Disk: Episode completion
    Teleop->>Writer: flush_async()
    Writer->>Thread: Create background thread
    Thread->>Thread: Extract image data
    Thread->>Disk: Write MP4 videos
    Thread->>Disk: Write data.pkl
    Teleop->>Writer: wait_for_flush()
    Writer->>Thread: Join thread
```

Sources: [episode_storage.py:33-94]()

## Episode Storage Structure

Each episode is stored in a timestamped directory containing:

1. **data.pkl**: A pickle file containing three main components:
   - `timestamps`: List of timestamped data points
   - `observations`: List of non-image observation dictionaries
   - `actions`: List of action dictionaries

2. **Image MP4 files**: One video file per camera (e.g., base_image.mp4, wrist_image.mp4)

This structure provides an efficient way to store high-volume image data separately from the lower-volume proprioceptive data.

```mermaid
graph TD
    subgraph "Episode Directory (YYYYMMDDTHHMMSSffffff)"
        DataPkl["data.pkl<br>(timestamps, observations, actions)"]
        BaseVideo["base_image.mp4"]
        WristVideo["wrist_image.mp4"]
    end
    
    subgraph "Data Structure"
        Observations["Observations Dictionary<br>- base_pose: np.array(3)<br>- arm_pos: np.array(3)<br>- arm_quat: np.array(4)<br>- gripper_pos: np.array(1)<br>- base_image: None (in MP4)<br>- wrist_image: None (in MP4)"]
        
        Actions["Actions Dictionary<br>- base_pose: np.array(3)<br>- arm_pos: np.array(3)<br>- arm_quat: np.array(4)<br>- gripper_pos: np.array(1)"]
    end
    
    DataPkl --> Observations
    DataPkl --> Actions
    BaseVideo --> |"Referenced by"| Observations
    WristVideo --> |"Referenced by"| Observations
```

Sources: [episode_storage.py:64-82]()

### Implementation Details

The episode storage system implements several performance optimizations:

1. **Asynchronous Disk Writing**: Data is written to disk in a background thread to avoid blocking the main control loop:

```python
def flush_async(self):
    print('Saving successful episode to disk...')
    # Note: Disk writes may cause latency spikes in low-level controllers
    self.flush_thread = threading.Thread(target=self._flush, daemon=True)
    self.flush_thread.start()
```

2. **Video Compression**: Images are stored as MP4 video files rather than individual files:

```python
def write_frames_to_mp4(frames, mp4_path):
    height, width, _ = frames[0].shape
    fourcc = cv.VideoWriter_fourcc(*'avc1')
    out = cv.VideoWriter(str(mp4_path), fourcc, POLICY_CONTROL_FREQ, (width, height))
    for frame in frames:
        bgr_frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
        out.write(bgr_frame)
    out.release()
```

Sources: [episode_storage.py:13-21](), [episode_storage.py:84-93]()

## Episode Reading and Validation

The `EpisodeReader` class is used to load stored episodes from disk, reconstruct the full observation and action sequences, and provide them for replay or conversion.

```mermaid
classDiagram
    class EpisodeWriter {
        +__init__(output_dir)
        +step(obs, action)
        +__len__()
        -_flush()
        +flush_async()
        +wait_for_flush()
        -timestamps
        -observations
        -actions
        -episode_dir
        -flush_thread
    }
    
    class EpisodeReader {
        +__init__(episode_dir)
        +__len__()
        -timestamps
        -observations
        -actions
        -episode_dir
    }
    
    class Helper_Functions {
        +write_frames_to_mp4(frames, mp4_path)
        +read_frames_from_mp4(mp4_path)
    }
    
    EpisodeWriter ..> Helper_Functions : uses
    EpisodeReader ..> Helper_Functions : uses
```

Sources: [episode_storage.py:13-32](), [episode_storage.py:95-122]()

### Reading Process

When an episode is read from disk, the `EpisodeReader` reconstructs the full observation sequences by:

1. Loading the basic data (timestamps, non-image observations, actions) from data.pkl
2. Loading video frames from the MP4 files
3. Reintegrating the frames back into the observation dictionaries

```python
# Restore image observations from MP4 videos
frames_dict = {}
for step_idx, obs in enumerate(self.observations):
    for k, v in obs.items():
        if v is None:  # Images are stored as MP4 videos
            # Load images from MP4 file
            if k not in frames_dict:
                mp4_path = episode_dir / f'{k}.mp4'
                frames_dict[k] = read_frames_from_mp4(mp4_path)

            # Restore image for current step
            obs[k] = frames_dict[k][step_idx]  # np.uint8
```

Sources: [episode_storage.py:108-120]()

## Validating Episodes with Replay

To ensure collected data is valid, TidyBot2 provides functionality to replay episodes for visual inspection. This helps verify that the recorded data is complete and accurately represents the intended task demonstration.

The replay functionality supports several modes:

1. **Basic replay**: Shows the robot's movement during the episode
2. **Image visualization**: Adds display of the camera images
3. **Observation execution**: Uses the recorded proprioception data as actions

```mermaid
flowchart TB
    subgraph "Replay System"
        ReplayScript["replay_episodes.py"]
        EpisodeReader["EpisodeReader"]
        Environment["Environment (Sim/Real)"]
    end
    
    ReplayScript --> |"Loads episodes from"| EpisodeDir["Episode Directory"]
    EpisodeDir --> EpisodeReader
    EpisodeReader --> |"Observations, Actions"| ReplayScript
    ReplayScript --> |"Executes actions"| Environment
    Environment --> |"New observations"| ReplayScript
```

Sources: [README.md:171-201]()

### Replay Commands

To replay episodes, the system provides command-line tools with various options:

```
python replay_episodes.py --sim --input-dir data/sim-v1
python replay_episodes.py --sim --input-dir data/sim-v1 --show-images
python replay_episodes.py --sim --input-dir data/sim-v1 --execute-obs
```

The replay system is versatile, allowing simulation data to be replayed on the real robot and vice versa, facilitating development and debugging.

Sources: [README.md:172-201]()

## Data Collection in the Learning Pipeline

The data collection and storage system is a crucial part of the broader imitation learning pipeline. It fits within the workflow as shown below:

```mermaid
flowchart LR
    subgraph "Data Collection"
        PhoneTeleop["Phone Teleoperation"]
        EpisodeWriter["EpisodeWriter"]
        EpisodeStorage["Episode Storage"]
    end
    
    subgraph "Data Processing"
        EpisodeReader["EpisodeReader"]
        Converter["convert_to_robomimic_hdf5.py"]
        HDF5["HDF5 Dataset"]
    end
    
    subgraph "Policy Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["Policy Server"]
        PolicyClient["Policy Client"]
        RobotControl["Robot Control"]
    end
    
    PhoneTeleop --> |"observations,<br>actions"| EpisodeWriter
    EpisodeWriter --> |"flush_async()"| EpisodeStorage
    EpisodeStorage --> EpisodeReader
    EpisodeReader --> Converter
    Converter --> HDF5
    HDF5 --> DiffusionPolicy
    DiffusionPolicy --> ModelCheckpoint
    ModelCheckpoint --> PolicyServer
    PolicyServer <--> PolicyClient
    PolicyClient --> RobotControl
```

Sources: [README.md:140-287]()

## Summary

The data collection and storage system in TidyBot2 provides:

1. **Efficient data capture** during teleoperation through the `EpisodeWriter` class
2. **Structured storage** of episode data with separate handling for high-volume image data
3. **Easy validation** through episode replay functionality
4. **Integration with the learning pipeline** through the `EpisodeReader` class and conversion tools

This system enables the collection of high-quality demonstration data, which is essential for training effective imitation learning policies for the TidyBot2 robot.

Sources: [episode_storage.py](), [README.md:140-201]()

---

