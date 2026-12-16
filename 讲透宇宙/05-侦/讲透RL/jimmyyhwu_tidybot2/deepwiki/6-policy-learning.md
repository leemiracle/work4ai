<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 6 Policy Learning · fetched 2026-11-13 -->

# Policy Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the policy learning pipeline in TidyBot2, from data collection to deployment. The policy learning system enables the robot to learn from human demonstrations and execute tasks autonomously. This page covers the end-to-end workflow for training and deploying policies in the TidyBot2 system. For specific details on data collection and storage, see [Data Collection and Storage](#5), and for details on deploying trained policies, see [Policy Inference and Deployment](#6.2).

## Policy Learning Architecture

The TidyBot2 system uses imitation learning where the robot learns from human demonstrations. The policy learning pipeline consists of several interconnected components working together across multiple machines.

### Policy Learning Pipeline

```mermaid
flowchart LR
    subgraph "Data Collection"
        PhoneTeleop["Phone Teleoperation"]
        Recording["Episode Recording"]
    end
    
    subgraph "Data Processing"
        EpisodeReader["Episode Reader"]
        Conversion["convert_to_robomimic_hdf5.py"]
        HDF5["HDF5 Dataset"]
    end
    
    subgraph "Policy Training"
        DiffusionPolicy["Diffusion Policy Training"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        PolicyServer["Policy Server"]
        RemotePolicy["Remote Policy Client"]
        RobotControl["Robot Control"]
    end
    
    PhoneTeleop --> Recording
    Recording --> EpisodeReader
    EpisodeReader --> Conversion
    Conversion --> HDF5
    HDF5 --> DiffusionPolicy
    DiffusionPolicy --> ModelCheckpoint
    ModelCheckpoint --> PolicyServer
    PolicyServer <--> RemotePolicy
    RemotePolicy --> RobotControl
```

Sources: [README.md:138-144]()

### System Distribution

The policy learning components are distributed across different machines in the TidyBot2 setup:

```mermaid
flowchart TD
    subgraph "Development Environment"
        DevMachine["Development Machine<br>Simulation/Development"]
        GPULaptop["GPU Laptop<br>Policy Training & Inference"]
        Phone["Mobile Phone<br>Teleoperation Interface"]
    end
    
    subgraph "Robot System"
        MiniPC["Mini PC<br>Real-time Control"]
        Hardware["Robot Hardware<br>(Base, Arm, Cameras)"]
    end
    
    Router["Wireless Router"]
    
    DevMachine <--> Router
    GPULaptop <--> Router
    Phone <--> Router
    MiniPC <--> Router
    
    MiniPC --> Hardware
    
    Phone -- "Teleoperation Commands" --> MiniPC
    GPULaptop -- "Policy Actions" --> MiniPC
    MiniPC -- "Observations" --> GPULaptop
```

Sources: [README.md:38-48](), [README.md:59-71]()

## Data Collection and Processing

### Data Collection through Teleoperation

The first step in the policy learning pipeline is collecting demonstrations through teleoperation. The TidyBot2 system uses a custom phone teleoperation interface that allows an operator to control the robot while recording observations and actions.

Key features of the data collection process:
- The phone interface enables intuitive control of the mobile base and arm
- Each demonstration is recorded as an episode
- Episodes contain synchronized observations (camera images, robot state) and actions

Sources: [README.md:142-150]()

### Data Processing and Conversion

After data collection, episodes need to be converted to a format compatible with the training framework. TidyBot2 uses the `convert_to_robomimic_hdf5.py` script to transform raw episode data into the HDF5 format used by the robomimic framework.

```mermaid
flowchart LR
    subgraph "Episode Data"
        direction TB
        Images["Camera Images"]
        BasePose["Base Pose"]
        ArmPos["Arm Position"]
        ArmQuat["Arm Orientation"]
        GripperPos["Gripper Position"]
    end
    
    subgraph "Conversion Process"
        EpisodeReader["EpisodeReader"]
        Converter["convert_to_robomimic_hdf5.py"]
    end
    
    HDF5["robomimic HDF5 Dataset"]
    
    Images --> EpisodeReader
    BasePose --> EpisodeReader
    ArmPos --> EpisodeReader
    ArmQuat --> EpisodeReader
    GripperPos --> EpisodeReader
    
    EpisodeReader --> Converter
    Converter --> HDF5
```

Sources: [README.md:155-170]()

Converting data requires running the conversion script and specifying input and output locations:

```
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

This converts all episodes in the input directory into a single HDF5 file ready for policy training.

Sources: [README.md:206-210]()

## Policy Training

TidyBot2 utilizes the Diffusion Policy framework for training policies from demonstrations. This section describes how to set up and run policy training using the converted data.

### Diffusion Policy Training Setup

The training process happens on a separate GPU laptop running the `diffusion_policy` codebase. To prepare for training:

1. The converted HDF5 dataset must be moved to the `data` directory in the diffusion_policy repository
2. A patch file (`diffusion-policy.patch`) must be applied to make the diffusion_policy codebase compatible with TidyBot2
3. The task configuration must be updated to specify the dataset name

Sources: [README.md:217-232]()

### Training Configuration

TidyBot2 uses the `train_diffusion_unet_real_hybrid_workspace` configuration for policy training. This configures a diffusion model with a UNet architecture for learning from demonstration data.

Key training parameters:
- Model: Diffusion UNet
- Input: Camera images and proprioception
- Output: Action predictions (base pose, arm position, arm orientation, gripper)
- Training steps: Typically 500 epochs

Sources: [README.md:254-256]()

### Model Checkpoints

During training, the diffusion policy framework saves model checkpoints at regular intervals. These checkpoints contain the trained policy weights and can be used for policy inference. The checkpoints are stored in the following structure:

```
data/outputs/<date>/<time>_train_diffusion_unet_hybrid_<task>/checkpoints/epoch=XXXX-train_loss=X.XXX.ckpt
```

Sources: [README.md:271-272]()

## Policy Inference and Deployment

### Policy Server Architecture

For inference, TidyBot2 uses a client-server architecture where a policy server runs on the GPU laptop and clients connect to it remotely. This allows the compute-intensive policy inference to run on capable hardware while sending actions to the robot.

```mermaid
flowchart TD
    subgraph "GPU Laptop"
        PolicyServer["policy_server.py"]
        DiffusionModel["Diffusion Policy Model"]
        PolicyWrapper["PolicyWrapper<br>(Latency Hiding)"]
    end
    
    subgraph "Robot Control Machine"
        RemotePolicy["RemotePolicy Class"]
        RobotEnv["Robot Environment"]
        Observations["Observations<br>(Images & State)"]
        Actions["Actions<br>(Base, Arm, Gripper)"]
    end
    
    ZMQ["ZMQ Communication"]
    
    DiffusionModel --> PolicyWrapper
    PolicyWrapper --> PolicyServer
    PolicyServer <--> ZMQ
    ZMQ <--> RemotePolicy
    RobotEnv --> Observations
    Observations --> RemotePolicy
    RemotePolicy --> Actions
    Actions --> RobotEnv
```

Sources: [README.md:468-514]()

### Latency Hiding Mechanism

A key feature of the policy inference system is the latency hiding mechanism implemented in the `PolicyWrapper` class. This component:

1. Initiates the next inference step 200ms in advance
2. Ensures new actions are ready immediately after current ones are executed
3. Hides the policy inference latency (approximately 115ms on an RTX 4080 Laptop GPU)
4. Results in smoother action execution

Sources: [README.md:469-497]()

### Remote Policy Client

The `RemotePolicy` class connects to the policy server and handles communication between the client and server. It sends observations to the server, receives action predictions, and delivers them to the robot controllers.

Communication workflow:
1. Client establishes ZMQ connection to policy server
2. Client sends observation data to server
3. Server runs policy inference and returns action predictions
4. Client applies actions to robot through RPC servers

Sources: [README.md:521-557]()

## Integration with Robot Control

### Policy Actions to Robot Control

After the policy generates actions, these need to be executed on the physical robot. The actions are passed to the RPC servers (`BaseServer` and `ArmServer`), which control the robot hardware.

```mermaid
flowchart TD
    subgraph "Policy Layer"
        RemotePolicy["RemotePolicy"]
    end
    
    subgraph "RPC Layer"
        BaseManager["BaseManager (RPC)"]
        ArmManager["ArmManager (RPC)"]
    end
    
    subgraph "Controller Layer"
        BaseController["Vehicle Controller"]
        ArmController["Joint Compliant Controller"]
    end
    
    subgraph "Hardware Layer"
        Motors["TalonFX Motors"]
        KinovaArm["Kinova Arm API"]
    end
    
    RemotePolicy --> BaseManager
    RemotePolicy --> ArmManager
    
    BaseManager --> BaseController
    ArmController -->|"Position, Orientation"| KinovaArm
    ArmManager --> ArmController
    BaseController -->|"Position, Velocity"| Motors
```

Sources: [README.md:548-557]()

### Policy Control Loop

The policy control operates at a fixed frequency (10Hz by default), allowing for stable execution. Each control cycle involves:

1. Getting observations from the environment
2. Sending observations to the policy
3. Receiving action predictions
4. Executing actions on the robot
5. Waiting for the next control period

The observation-action loop continues until the task is complete or terminated.

Sources: [README.md:537-557]()

## Summary

The policy learning pipeline in TidyBot2 provides a complete framework for training and deploying robotic policies using imitation learning. By collecting demonstrations through intuitive teleoperation, converting data to a standard format, training with diffusion policies, and deploying through a client-server architecture, TidyBot2 enables robots to learn and execute a variety of tasks.

The modular design allows for independent development of each component, making the system flexible and extensible for different research applications.

Sources: [README.md:138-290]()

---

