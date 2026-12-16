<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/deploy_real/cpp_g1/CMakeLists.txt](deploy/deploy_real/cpp_g1/CMakeLists.txt)
- [deploy/deploy_real/cpp_g1/Controller.cpp](deploy/deploy_real/cpp_g1/Controller.cpp)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This glossary defines technical terms, domain-specific jargon, and abbreviations used throughout the `unitree_rl_gym` codebase. It serves as a reference for onboarding engineers to understand the mapping between reinforcement learning (RL) concepts and their specific implementations in the system.

## Core Simulation & Training Terms

### Task
In this repository, a **Task** refers to a specific robot environment configuration (e.g., `go2`, `g1`, `h1`). Each task is registered within the `TaskRegistry` class, which manages the instantiation of the environment and its corresponding training algorithm [legged_gym/utils/task_registry.py:15-24]().

### Decimation
Decimation refers to the ratio between the simulation frequency and the policy control frequency. If the simulation `dt` is 0.0025s and `decimation` is 4, the policy will provide new actions every 0.01s (100Hz), while the simulator steps at 400Hz [legged_gym/envs/g1/g1_config.py:57-69]().

### Privileged Observations
Observations available only during training in simulation, typically containing ground-truth data that a real robot cannot sense directly (e.g., contact forces, friction coefficients). These are used by the Critic network in Asymmetric Actor-Critic setups [legged_gym/envs/h1_2/h1_2_config.py:39]().

### Domain Randomization
The process of varying physical parameters (friction, mass, motor strength) during training to improve the policy's robustness for Sim2Real transfer [legged_gym/envs/base/legged_robot.py:109-111](). Parameters like `friction_range` and `added_mass_range` are defined in the robot's configuration class [legged_gym/envs/g1/g1_config.py:28-35]().

---

## Code Entity Mapping

The following diagram bridges the gap between high-level RL concepts and the specific Python classes and methods that implement them.

**RL Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Loop"]
        B["Robot Physical Properties"]
        C["Neural Network Policy"]
        D["Training Logic"]
    end

    subgraph "Code Entity Space"
        A --> E["LeggedRobot.step()"]
        B --> F["LeggedRobotCfg.asset"]
        C --> G["ActorCriticRecurrent"]
        D --> H["OnPolicyRunner.learn()"]
    end

    E -- "located in" --> I["legged_gym/envs/base/legged_robot.py"]
    F -- "located in" --> J["legged_gym/envs/base/legged_robot_config.py"]
    G -- "located in" --> K["rsl_rl/modules/actor_critic_recurrent.py"]
    H -- "located in" --> L["rsl_rl/runners/on_policy_runner.py"]
```
Sources: [legged_gym/envs/base/legged_robot.py:49-80](), [legged_gym/utils/task_registry.py:118-126](), [legged_gym/envs/h1_2/h1_2_config.py:127-130]()

---

## Deployment & Hardware Terms

### Sim2Sim
The process of taking a policy trained in **Isaac Gym** (PhysX-based) and running it in **MuJoCo** to verify performance across different physics engines before hardware deployment [README.md:34]().

### Sim2Real
The final stage of the workflow where the trained policy is deployed to physical Unitree hardware. This requires the `unitree_sdk2` for DDS communication with the robot [README.md:35](), [deploy/deploy_real/cpp_g1/CMakeLists.txt:19]().

### LowCmd / LowState
Terms derived from the Unitree SDK. 
- **LowCmd**: Commands sent to the motor controllers (position, velocity, Kp, Kd, torque) [deploy/deploy_real/cpp_g1/Controller.cpp:63-70]().
- **LowState**: Feedback from the robot, including IMU data and motor states (q, dq, tau_est) [deploy/deploy_real/cpp_g1/Controller.cpp:140-162]().

### JIT (Just-In-Time) Export
The process of converting a PyTorch model into a serialized TorchScript format (`.pt`). This allows the policy to be loaded and executed in C++ environments without a full Python dependency [legged_gym/scripts/play.py:37-40](), [deploy/deploy_real/cpp_g1/Controller.cpp:34]().

---

## System Architecture Flow

The following diagram illustrates the data flow from simulation training to hardware deployment.

**Data Flow: From Training to Deployment**
```mermaid
sequenceDiagram
    participant T as train.py
    participant R as TaskRegistry
    participant P as play.py
    participant C as C++ Controller
    participant H as Robot Hardware

    T->>R: make_env(task_name)
    R-->>T: LeggedRobot Instance
    T->>T: ppo_runner.learn()
    T->>T: Save model.pt
    P->>P: export_policy_as_jit()
    P-->>C: policy.pt (TorchScript)
    C->>C: torch::jit::load()
    loop 50Hz - 200Hz
        H->>C: rt/lowstate (DDS)
        C->>C: obs.data() -> Forward Pass
        C->>H: rt/lowcmd (DDS)
    end
```
Sources: [legged_gym/scripts/train.py:11-14](), [legged_gym/scripts/play.py:37-40](), [deploy/deploy_real/cpp_g1/Controller.cpp:7-8](), [deploy/deploy_real/cpp_g1/Controller.cpp:34-42](), [deploy/deploy_real/cpp_g1/Controller.cpp:171-198]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DOF** | Degrees of Freedom; the joints of the robot. | [legged_gym/envs/base/legged_robot.py:72]() |
| **URDF** | Unified Robot Description Format; defines the robot's kinematics and dynamics. | [legged_gym/envs/h1_2/h1_2_config.py:81]() |
| **Actor-Critic** | The RL architecture where the 'Actor' predicts actions and the 'Critic' estimates value. | [legged_gym/envs/h1_2/h1_2_config.py:127]() |
| **PPO** | Proximal Policy Optimization; the default RL algorithm used for training. | [legged_gym/scripts/train.py:13]() |
| **Headless** | Running simulation without a GUI for increased training speed. | [legged_gym/scripts/train.py:49]() |
| **Action Scale** | Multiplier applied to the neural network output to map it to joint angles. | [legged_gym/envs/g1/g1_config.py:55]() |
| **Kp / Kd** | Proportional and Derivative gains for the PD motor controller. | [deploy/deploy_real/cpp_g1/Controller.cpp:15-20]() |

Sources: [README.md:49](), [legged_gym/envs/g1/g1_config.py:55](), [legged_gym/envs/h1_2/h1_2_config.py:81](), [deploy/deploy_real/cpp_g1/Controller.cpp:15-20]()