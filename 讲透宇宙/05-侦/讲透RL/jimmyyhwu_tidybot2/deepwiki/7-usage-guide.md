<!-- source: DeepWiki mcp.deepwiki.com · repo jimmyyhwu/tidybot2 · page 7 Usage Guide · fetched 2026-11-13 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides practical instructions for using the TidyBot2 system, focusing on day-to-day operations rather than hardware setup or internal architecture details. For system architecture information, refer to [System Architecture](#2), and for hardware component details, refer to [Hardware Components](#3).

## System Setup Overview

Before using TidyBot2, ensure you have the proper environment configured according to the requirements. TidyBot2 operates in two modes:

1. **Simulation Mode**: Allows development and testing without physical hardware
2. **Real Robot Mode**: Controls the physical TidyBot2 hardware

### System Architecture Diagrams

**Simulation Environment Setup**

```mermaid
graph LR
    subgraph "Simulation Environment"
        DevMachine["Development Machine<br>(All processes run here)"]
    end
    Router["Wireless Router"]
    Phone["Mobile Phone<br>(Teleoperation Interface)"]
    GPULaptop["GPU Laptop<br>(Policy Inference)"]
    
    Phone --> Router
    GPULaptop --> Router
    Router --> DevMachine
```

**Real Robot Environment Setup**

```mermaid
graph LR
    subgraph "Real Robot Environment"
        MiniPC["Mini PC<br>(Real-time Controllers)"]
        BaseHW["Base Hardware<br>(Motors, encoders)"]
        ArmHW["Arm Hardware<br>(Kinova Gen3)"] 
        Cameras["Cameras<br>(Base & Wrist)"]
    end
    Router["Wireless Router"]
    Phone["Mobile Phone<br>(Teleoperation Interface)"]
    GPULaptop["GPU Laptop<br>(Policy Inference)"]
    DevMachine["Development Machine<br>(Monitoring & Development)"]
    
    Phone --> Router
    GPULaptop --> Router
    DevMachine --> Router
    Router --> MiniPC
    MiniPC --> BaseHW
    MiniPC --> ArmHW
    MiniPC --> Cameras
```

Sources: [README.md:39-48](), [README.md:60-71]()

## Working with the Simulation Environment

The simulation environment allows you to experiment with TidyBot2 without physical hardware. It provides the same interfaces as the real robot, making it ideal for development and testing.

### Starting the Simulation

The simulation uses MuJoCo to simulate the robot and environment. Here's how to run the simulation:

```python
from mujoco_env import MujocoEnv

# Initialize the simulation environment
env = MujocoEnv(show_images=True)  # Set show_images=True to view camera feeds
env.reset()

# Run simulation
try:
    # Your control code here
    pass
finally:
    env.close()  # Always close the environment properly
```

### Basic Control Example

```python
import time
import numpy as np
from constants import POLICY_CONTROL_PERIOD
from mujoco_env import MujocoEnv

env = MujocoEnv(show_images=True)
env.reset()
try:
    for _ in range(100):
        # Example action
        action = {
            'base_pose': 0.1 * np.random.rand(3) - 0.05,        # [x, y, θ]
            'arm_pos': 0.1 * np.random.rand(3) + np.array([0.55, 0.0, 0.4]),  # [x, y, z]
            'arm_quat': np.random.rand(4),                      # [x, y, z, w]
            'gripper_pos': np.random.rand(1),                   # [0-1]
        }
        env.step(action)
        obs = env.get_obs()
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    env.close()
```

Sources: [README.md:302-324]()

## Phone Teleoperation

The phone teleoperation interface is a critical component for controlling the robot and collecting demonstration data. It provides an intuitive way to control both the mobile base and robotic arm.

### Teleoperation Architecture

```mermaid
flowchart TD
    subgraph "Phone Teleoperation System"
        PhoneWebApp["Phone Web App<br>(Browser Interface)"]
        TeleopPolicy["TeleopPolicy Class<br>(policies.py)"]
        WebServer["Web Server<br>(Flask)"]
    end
    
    subgraph "Robot Control"
        EnvInterface["Environment Interface<br>(RealEnv/MujocoEnv)"]
        BaseManager["Base RPC Manager"]
        ArmManager["Arm RPC Manager"]
    end
    
    subgraph "Data Storage"
        EpisodeWriter["Episode Writer<br>(Data Recording)"]
    end
    
    PhoneWebApp -- "WebSocket<br>Pose Data" --> WebServer
    WebServer -- "Pose Commands" --> TeleopPolicy
    TeleopPolicy -- "Actions" --> EnvInterface
    
    EnvInterface -- "Base Commands" --> BaseManager
    EnvInterface -- "Arm Commands" --> ArmManager
    
    TeleopPolicy -- "Store Data" --> EpisodeWriter
    EnvInterface -- "Observations" --> TeleopPolicy
```

### Running Teleoperation

To use phone teleoperation:

1. Start the teleoperation server:
   ```bash
   # For simulation
   python teleop.py --sim
   
   # For real robot
   python teleop.py
   ```

2. Access the teleoperation interface:
   - Connect your phone to the same network as the development machine/robot
   - Navigate to `http://<server-ip>:5000` in your phone's browser
   - Use the interface controls to move the robot

3. Controlling the robot:
   - Base control: tap and drag in the base view
   - Arm control: tap and drag in the arm view
   - Gripper control: use the gripper slider

Sources: [README.md:378-402]()

## Data Collection and Management

TidyBot2 uses imitation learning, which requires collecting demonstration data. This section explains how to collect, manage, and validate demonstration data.

### Data Collection Workflow

```mermaid
flowchart LR
    subgraph "Data Collection"
        Teleop["Teleop Interface"]
        Record["Episode Recording<br>(teleop.py)"]
    end
    
    subgraph "Data Validation"
        Replay["Episode Replay<br>(replay_episodes.py)"]
        EpisodeReader["Episode Reader"]
    end
    
    subgraph "Data Processing"
        Convert["Conversion Script<br>(convert_to_robomimic_hdf5.py)"]
        HDF5["HDF5 Dataset"]
    end
    
    Teleop --> Record
    Record -- "Stores to --output-dir" --> EpisodeDir["Episode Directory<br>(data/demos by default)"]
    EpisodeDir --> Replay
    EpisodeDir --> EpisodeReader
    EpisodeReader --> Convert
    Convert --> HDF5
```

### Recording Demonstrations

To collect demonstration data, use the `--record` flag when running teleoperation:

```bash
# Record demonstrations in simulation
python teleop.py --sim --record

# Record demonstrations on real robot
python teleop.py --record
```

By default, episodes are stored in the `data/demos` directory. You can specify a different output directory with `--output-dir`.

### Replaying and Validating Demonstrations

To replay and validate collected demonstrations:

```bash
# Replay episodes in simulation
python replay_episodes.py --sim --input-dir data/demos

# Show images during replay
python replay_episodes.py --sim --input-dir data/demos --show-images

# Execute proprioception observations as actions
python replay_episodes.py --sim --input-dir data/demos --execute-obs
```

For the sample data:

```bash
python replay_episodes.py --sim --input-dir data/sim-v1
```

### Converting Data for Policy Training

Before training a policy, convert the demonstration data to the robomimic HDF5 format:

```bash
python convert_to_robomimic_hdf5.py --input-dir data/demos --output-path data/demos.hdf5
```

Sources: [README.md:161-202]()

## Policy Training

TidyBot2 uses the diffusion_policy framework for training imitation learning policies. This section explains how to prepare data and train a policy.

### Policy Training Workflow

```mermaid
flowchart TB
    subgraph "Data Preparation"
        HDF5["Dataset in HDF5 Format<br>(data/demos.hdf5)"]
    end
    
    subgraph "Training Configuration"
        TrainConfig["Training Config<br>(train_diffusion_unet_real_hybrid_workspace)"]
        TaskConfig["Task Config<br>(task/square_image_abs.yaml)"]
    end
    
    subgraph "Training Process"
        Train["Training Script<br>(train.py in diffusion_policy)"]
        Checkpoints["Model Checkpoints"]
    end
    
    HDF5 --> Train
    TrainConfig --> Train
    TaskConfig --> Train
    Train --> Checkpoints
```

### Training Steps

1. Ensure the HDF5 dataset is in the correct location in the diffusion_policy repo:
   ```bash
   # Copy the HDF5 file to the diffusion_policy data directory
   cp data/demos.hdf5 ~/diffusion_policy/data/
   ```

2. Patch the diffusion_policy codebase:
   ```bash
   # Apply the patch from tidybot2
   cd ~/diffusion_policy
   git checkout 548a52b  # Last tested commit
   git apply ~/tidybot2/diffusion-policy.patch
   ```

3. Configure the task:
   - Edit the task configuration file `~/diffusion_policy/diffusion_policy/config/task/square_image_abs.yaml`
   - Change the `name` field to your task name (e.g., `sim-v1`)

4. Start the training process:
   ```bash
   cd ~/diffusion_policy
   python train.py --config-name=train_diffusion_unet_real_hybrid_workspace
   ```

Training progress will be logged, and checkpoints will be saved to the output directory.

Sources: [README.md:203-257]()

## Policy Inference and Deployment

Once a policy is trained, it can be deployed for controlling the robot. TidyBot2 uses a client-server architecture for policy inference.

### Policy Inference Architecture

```mermaid
flowchart LR
    subgraph "GPU Laptop"
        DiffusionModel["Diffusion Policy Model"]
        PolicyWrapper["PolicyWrapper Class<br>(policy_server.py)"]
        ZMQServer["ZMQ Server<br>(policy_server.py)"]
    end
    
    subgraph "Client Machine"
        ZMQClient["ZMQ Client"]
        RemotePolicy["RemotePolicy Class<br>(policies.py)"]
        EnvInterface["Environment Interface<br>(RealEnv/MujocoEnv)"]
    end
    
    DiffusionModel --> PolicyWrapper
    PolicyWrapper --> ZMQServer
    ZMQServer <--> ZMQClient
    ZMQClient --> RemotePolicy
    RemotePolicy --> EnvInterface
    EnvInterface -- "Observations" --> RemotePolicy
    RemotePolicy -- "Observations" --> ZMQClient
    ZMQClient -- "Observations" --> ZMQServer
    ZMQServer -- "Observations" --> PolicyWrapper
    PolicyWrapper -- "Observations" --> DiffusionModel
```

### Starting the Policy Server

On the GPU laptop:

```bash
cd ~/diffusion_policy
python policy_server.py --ckpt-path data/outputs/[timestamp]_train_diffusion_unet_hybrid_[task]/checkpoints/[checkpoint-file].ckpt
```

For the sample checkpoint:

```bash
python policy_server.py --ckpt-path data/outputs/2024.10.08/23.42.04_train_diffusion_unet_hybrid_sim-v1/checkpoints/epoch=0500-train_loss=0.001.ckpt
```

### Creating an SSH Tunnel for ZMQ

From your client machine, create an SSH tunnel to the GPU laptop:

```bash
ssh -L 5555:localhost:5555 <gpu-laptop-hostname>
```

### Running Policy Rollouts

In simulation:

```bash
# Running policy inference in simulation
python policy_rollout.py --sim

# Continue running for a specified number of episodes
python policy_rollout.py --sim --num-episodes 10
```

On the real robot:

```bash
# Running policy inference on the real robot
python policy_rollout.py

# Continue running for a specified number of episodes
python policy_rollout.py --num-episodes 10
```

Sources: [README.md:258-293](), [README.md:474-557]()

## Advanced Usage

### Base Controller

The base controller can be used directly for low-level control of the mobile base. There are two interfaces available:

1. RPC Server (recommended for most users)
2. Direct Vehicle class usage (for advanced users)

#### Using the Base RPC Server

```python
import time
import numpy as np
from base_server import BaseManager
from constants import BASE_RPC_HOST, BASE_RPC_PORT, RPC_AUTHKEY
from constants import POLICY_CONTROL_PERIOD

manager = BaseManager(address=(BASE_RPC_HOST, BASE_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
base = manager.Base()
try:
    base.reset()
    # Example: Rotate in place
    for i in range(75):
        base.execute_action({'base_pose': np.array([0.0, 0.0, min(1.0, i / 50) * 3.14])})
        print(base.get_state())
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    base.close()
```

#### Low-Level Velocity Control

```python
import time
import numpy as np
from base_controller import Vehicle
from constants import POLICY_CONTROL_PERIOD

vehicle = Vehicle(max_vel=(0.25, 0.25, 0.79))
vehicle.start_control()
try:
    # Example: Rotate in place
    for _ in range(50):
        vehicle.set_target_velocity(np.array([0.0, 0.0, 0.39]))
        print(f'Vehicle - x: {vehicle.x} dx: {vehicle.dx}')
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    vehicle.stop_control()
```

Sources: [README.md:582-631]()

### Arm Controller

Similar to the base controller, the arm has both an RPC interface and a low-level interface.

#### Using the Arm RPC Server

```python
import time
import numpy as np
from arm_server import ArmManager
from constants import ARM_RPC_HOST, ARM_RPC_PORT, RPC_AUTHKEY
from constants import POLICY_CONTROL_PERIOD

manager = ArmManager(address=(ARM_RPC_HOST, ARM_RPC_PORT), authkey=RPC_AUTHKEY)
manager.connect()
arm = manager.Arm()
try:
    arm.reset()
    # Example: Move to a position
    for i in range(50):
        arm.execute_action({
            'arm_pos': np.array([0.135, 0.002, 0.211]),
            'arm_quat': np.array([0.706, 0.707, 0.029, 0.029]),
            'gripper_pos': np.zeros(1),
        })
        print(arm.get_state())
        time.sleep(POLICY_CONTROL_PERIOD)
finally:
    arm.close()
```

#### Using Gravity Compensation

```python
import time
from kinova import TorqueControlledArm, grav_comp_control_callback

arm = TorqueControlledArm()
try:
    arm.init_cyclic(grav_comp_control_callback)
    while arm.cyclic_running:
        time.sleep(0.01)
except KeyboardInterrupt:
    arm.stop_cyclic()
    arm.disconnect()
```

Sources: [README.md:742-780]()

## Troubleshooting

### Common Issues and Solutions

#### Policy Server Connection Issues

If you're having trouble connecting to the policy server:

1. Ensure the server is running on the GPU laptop
2. Verify the SSH tunnel is correctly set up
3. Check firewall settings on both machines
4. Try restarting the policy server and recreating the SSH tunnel

#### Camera Connection Issues

If cameras aren't working properly:

1. For the Logitech camera, check the USB connection and ensure the serial number in `BASE_CAMERA_SERIAL` matches your camera
2. For the Kinova camera, ensure you have OpenCV with GStreamer support
3. Try running the camera test scripts from the README

#### Latency Issues on Real Robot

If the real robot exhibits jerky movements or loud buzzing noises:

1. Ensure real-time controllers are running with appropriate process priority
2. Avoid running computationally intensive processes on the mini PC
3. Keep real-time processes lean and avoid importing heavy libraries

Sources: [README.md:72-87]()

---

