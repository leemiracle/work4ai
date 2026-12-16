<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 7 Advanced Examples and Applications · fetched 2026-11-13 -->

# Advanced Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DynamicControlDemo/MotorDemo.cpp](examples/DynamicControlDemo/MotorDemo.cpp)
- [examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp)
- [examples/Evolution/NN3DWalkers.h](examples/Evolution/NN3DWalkers.h)
- [examples/Evolution/NN3DWalkersTimeWarpBase.h](examples/Evolution/NN3DWalkersTimeWarpBase.h)
- [examples/ExampleBrowser/GL_ShapeDrawer.cpp](examples/ExampleBrowser/GL_ShapeDrawer.cpp)
- [examples/ExampleBrowser/GL_ShapeDrawer.h](examples/ExampleBrowser/GL_ShapeDrawer.h)
- [examples/ExtendedTutorials/InclinedPlane.cpp](examples/ExtendedTutorials/InclinedPlane.cpp)
- [examples/ExtendedTutorials/MultiPendulum.cpp](examples/ExtendedTutorials/MultiPendulum.cpp)
- [examples/ExtendedTutorials/NewtonsCradle.cpp](examples/ExtendedTutorials/NewtonsCradle.cpp)
- [examples/ExtendedTutorials/NewtonsRopeCradle.cpp](examples/ExtendedTutorials/NewtonsRopeCradle.cpp)
- [examples/MultiThreadedDemo/CommonRigidBodyMTBase.h](examples/MultiThreadedDemo/CommonRigidBodyMTBase.h)
- [examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)
- [examples/ThirdPartyLibs/Gwen/BaseRender.cpp](examples/ThirdPartyLibs/Gwen/BaseRender.cpp)
- [examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp](examples/ThirdPartyLibs/Gwen/Controls/Slider.cpp)
- [examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)
- [examples/Utils/b3Clock.h](examples/Utils/b3Clock.h)
- [examples/Utils/b3ReferenceFrameHelper.hpp](examples/Utils/b3ReferenceFrameHelper.hpp)
- [examples/pybullet/examples/createMultiBodyBatch.py](examples/pybullet/examples/createMultiBodyBatch.py)
- [examples/pybullet/examples/humanoidMotionCapture.py](examples/pybullet/examples/humanoidMotionCapture.py)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_backflip.ckpt.index)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.data-00000-of-00001)
- [examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index](examples/pybullet/gym/pybullet_data/data/policies/humanoid3d/humanoid3d_walk.ckpt.index)
- [examples/pybullet/gym/pybullet_data/plane100.urdf](examples/pybullet/gym/pybullet_data/plane100.urdf)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py](examples/pybullet/gym/pybullet_envs/deep_mimic/DeepMimic_Optimizer.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/humanoid_stable_pd.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/testHumanoid.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py](examples/pybullet/gym/pybullet_envs/deep_mimic/mpi_run.py)
- [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)
- [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py)
- [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py](examples/pybullet/gym/pybullet_envs/gym_manipulator_envs.py)
- [examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py](examples/pybullet/gym/pybullet_envs/gym_pendulum_envs.py)
- [examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py)
- [examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py)
- [examples/pybullet/gym/pybullet_envs/robot_pendula.py](examples/pybullet/gym/pybullet_envs/robot_pendula.py)
- [examples/pybullet/gym/pybullet_envs/scene_abstract.py](examples/pybullet/gym/pybullet_envs/scene_abstract.py)
- [examples/pybullet/gym/pybullet_envs/scene_stadium.py](examples/pybullet/gym/pybullet_envs/scene_stadium.py)

</details>



This page provides a high-level overview of advanced examples and specialized applications built using the Bullet Physics library. These examples showcase Bullet's capabilities beyond core physics simulation, focusing on robotics learning environments, deep motion imitation, evolutionary robotics, and GPU-accelerated physics. Each subsection highlights major features and relates them to key components of Bullet, pointing to detailed child pages for further exploration.

---

## Overview

Bullet Physics supports a collection of advanced example applications that leverage various aspects of the engine for research and development purposes. These include:

- Robotics and reinforcement learning environments using OpenAI Gym integration
- DeepMimic motion capture imitation and learning frameworks
- Evolutionary robotics with neural network controlled walkers
- Experimental OpenCL GPU accelerated collision and dynamics pipelines

These examples combine physics, control, machine learning, and parallel computing to demonstrate sophisticated simulation scenarios facilitated by Bullet's modular architecture.

```mermaid
graph TB
    subgraph "Bullet Core Libraries"
        BulletDynamics["BulletDynamics"]
        BulletCollision["BulletCollision"]
        LinearMath["LinearMath"]
    end

    subgraph "Advanced Applications"
        GymEnvs["Gym Environments & RL"]
        DeepMimic["DeepMimic Motion Imitation"]
        EvoRobotics["Evolutionary Robotics (NN3DWalkers)"]
        OpenCLGPU["OpenCL GPU Acceleration"]
    end

    BulletDynamics & BulletCollision & LinearMath --> GymEnvs
    BulletDynamics & BulletCollision & LinearMath --> DeepMimic
    BulletDynamics & BulletCollision & LinearMath --> EvoRobotics
    BulletDynamics & BulletCollision & LinearMath --> OpenCLGPU
```

Sources: [examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp), [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py), [examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)

---

## 7.1 Evolutionary Robotics Example

The **Evolutionary Robotics Example** is implemented in the `NN3DWalkers` demo, which simulates a population of 3D legged robots controlled by evolutionary neural networks. This example demonstrates how machine learning via evolutionary algorithms can be integrated with physics-based simulation to evolve robust locomotion behaviors.

- **Core Simulation:** The walker physical structure consists of a root body and six legs, each with two segments connected by hinge joints. The walkers are simulated in a standard Bullet dynamics world.
- **Neural Controller:** Each walker is controlled by a very simple neural network defined as a matrix of sensory-motor weights connecting touch sensor inputs on body parts to motor output commands for joints. The motor activation applies torque based on weighted sensor signals passed through a tanh-based activation function.
- **Evolutionary Algorithm:** The system uses an evolutionary cycle of evaluation (measuring distance traveled), selection (reaping worst performers), crossover (breeding new walkers from elites), and mutation (introducing random variations). This loop repeats over generations to improve walking performance.
- **Time Warp Integration:** The example leverages a time-warp base class to efficiently update and evaluate many walkers simultaneously, integrated with multithreading support and a timing utility (`b3Clock`) for precise control.

For complete architectural and implementation details, see the child page [Evolutionary Robotics Example](#7.1).

```mermaid
graph TB
    NN3DWalkersExample["NN3DWalkersExample"]
    NNWalker["NNWalker (Robot Body & Joints)"]
    NeuralNetwork["Sensory-Motor Neural Network"]
    EvolutionaryLoop["Evolutionary Cycle"]
    b3Clock["b3Clock Timing Utility"]
    TimeWarpBase["NN3DWalkersTimeWarpBase"]
    
    NN3DWalkersExample --> NNWalker
    NN3DWalkersExample --> TimeWarpBase
    NN3DWalkersExample --> EvolutionaryLoop
    NN3DWalkersExample --> b3Clock
    NNWalker --> NeuralNetwork
    EvolutionaryLoop --> NNWalker
```

Sources: [examples/Evolution/NN3DWalkers.cpp:104-185](examples/Evolution/NN3DWalkers.cpp), [examples/Evolution/NN3DWalkers.cpp:189-536](examples/Evolution/NN3DWalkers.cpp), [examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)

---

## 7.2 Gym Environments and Reinforcement Learning

The codebase includes a comprehensive set of OpenAI Gym-compatible physics environments implemented in Python under `pybullet_envs`. These environments enable reinforcement learning (RL) research directly on physics simulations powered by Bullet.

- **Environment Bases:** Core environment classes (`MJCFBaseBulletEnv`, `WalkerBaseBulletEnv`) set up Bullet simulation contexts initializing robot models, the ground plane, and physics parameters.
- **Robot Models:** Various robot locomotors and manipulators with URDF or MJCF formats are wrapped as gym-compatible agents, including Ant, Humanoid, HalfCheetah, Minitaur quadrupeds, and Kuka robotic arms.
- **Locomotion Tasks:** The environments simulate complex locomotion and manipulation tasks with physics dynamics, collision, and sensor feedback, designed for training RL algorithms.
- **DeepMimic Integration:** Specialized environments for DeepMimic-style motion imitation are also included, supporting motion capture based character control.
- **Training Scripts:** Implementations of PPO and integration with external stable-baselines libraries provide training utilities for RL agents on Bullet simulations.

For detailed coverage of environment architecture, robot base classes, locomotion tasks, and training workflows, see the child page [Gym Environments and Reinforcement Learning](#7.2).

```mermaid
graph TB
    MJCFBaseEnv["MJCFBaseBulletEnv (env_bases.py)"]
    WalkerBaseEnv["WalkerBaseBulletEnv (gym_locomotion_envs.py)"]
    RobotBases["Robot Base Classes (robot_bases.py)"]
    Locomotors["Robot Locomotion Classes (robot_locomotors.py)"]
    DeepMimicEnv["DeepMimic Environments (deep_mimic)"]
    PPOTraining["PPO & Stable Baselines Scripts"]
    
    MJCFBaseEnv --> WalkerBaseEnv
    WalkerBaseEnv --> Locomotors
    Locomotors --> RobotBases
    WalkerBaseEnv --> DeepMimicEnv
    DeepMimicEnv --> PPOTraining
```

Sources: [examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py), [examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py), [examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py), [examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py), [examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)

---

## 7.3 Robotics Learning and Inverse Kinematics

Bullet also provides advanced robotics learning examples illustrating inverse kinematics (IK) and grasping capabilities:

- **Robotic Grasping Tasks:** Example simulations such as GripperGrasp, KukaGrasp, and R2D2Grasp demonstrate control of robotic hands and manipulators for object grasping and manipulation.
- **IK Utilities:** The `IKTrajectoryHelper` facilitates building IK trajectories, while the `BussIK` solver implements Jacobian-based inverse kinematics methods for articulated robots.
- **Inverse Dynamics:** The `btMultiBodyTree` module provides an inverse dynamics solution using the Recursive Newton-Euler Algorithm (RNEA), enabling dynamic control and motion planning of multibody robots.

These robotics learning components offer physics-aware IK and dynamic control support for developing robotics algorithms integrated tightly with Bullet's physics simulation.

For full technical details on the robotics learning examples, IK solvers, and inverse dynamics modules, see the child page [Robotics Learning and Inverse Kinematics](#7.3).

```mermaid
graph TB
    RoboticExamples["GripperGrasp / KukaGrasp / R2D2Grasp Examples"]
    IKTrajectoryHelper["IKTrajectoryHelper Utility"]
    BussIKSolver["BussIK Jacobian IK Solver"]
    InverseDynamicsModule["btMultiBodyTree & RNEA Inverse Dynamics"]
    
    RoboticExamples --> IKTrajectoryHelper
    IKTrajectoryHelper --> BussIKSolver
    BussIKSolver --> InverseDynamicsModule
```

---

## 7.4 OpenCL GPU Acceleration

Bullet contains an experimental OpenCL backend designed to accelerate collision detection and rigid body dynamics using GPU compute:

- **GPU Physics Pipeline:** The `b3GpuRigidBodyPipeline` manages broadphase and narrowphase contact detection on the GPU.
- **Broadphase Acceleration:** Implements GPU-accelerated Sweep and Prune (SAP), parallel linear Bounding Volume Hierarchies (BVH), and spatial grid broadphase algorithms.
- **Narrowphase Contacts:** Uses a GPU implementation of the Separating Axis Theorem (SAT) solver for convex hull contact generation.
- **GPU Constraint Solvers:** Includes Projected Gauss-Seidel (PGS) and Jacobi iterative solvers executing in parallel on the GPU.
- **Dynamic Loader:** Uses the `clew` library for runtime OpenCL runtime and kernel loading.

This pipeline aims to leverage GPU parallelism for improved performance in collision and dynamics simulation, experimental and subject to ongoing development.

For an in-depth description and code pointers, see the child page [OpenCL GPU Acceleration](#7.4).

```mermaid
graph TB
    b3GpuRigidBodyPipeline["b3GpuRigidBodyPipeline"]
    GPUBroadphase["GPU Broadphase (SAP, pBVH, Grid)"]
    GPUNarrowphase["GPU Narrowphase (SAT Contacts)"]
    GPUSolvers["GPU Solvers (PGS, Jacobi)"]
    ClewLoader["clew Dynamic Loader"]
    
    b3GpuRigidBodyPipeline --> GPUBroadphase
    b3GpuRigidBodyPipeline --> GPUNarrowphase
    b3GpuRigidBodyPipeline --> GPUSolvers
    b3GpuRigidBodyPipeline --> ClewLoader
```

---

## Summary and Links to Child Pages

The advanced examples and applications provided by Bullet Physics illustrate powerful integrations of the physics engine with robotics, machine learning, and GPU acceleration technologies. Each area combines Bullet's core simulation features with domain-specific algorithms and utilities.

| Sub-Topic                                | Description                                                                                                        | Link         |
|-----------------------------------------|--------------------------------------------------------------------------------------------------------------------|--------------|
| Evolutionary Robotics Example            | Simulation of neural network controlled walkers using an evolutionary genetic algorithm and multithreading.       | [Evolutionary Robotics Example](#7.1)  |
| Gym Environments and Reinforcement Learning | OpenAI Gym wrappers for Bullet with rich robot locomotion and manipulation environments, including DeepMimic.      | [Gym Environments and Reinforcement Learning](#7.2)  |
| Robotics Learning and Inverse Kinematics | Robotic grasping examples combined with Jacobian-based IK solvers and inverse dynamics computations.                | [Robotics Learning and Inverse Kinematics](#7.3)  |
| OpenCL GPU Acceleration                   | Experimental GPU-accelerated collision and dynamics pipeline using OpenCL for computation efficiency.               | [OpenCL GPU Acceleration](#7.4)  |

These child pages offer detailed explanations, code walkthroughs, and usage guidelines for each advanced application area.

---

# Child Pages Reference

### 7.1 Evolutionary Robotics Example
Covers the `NN3DWalkers` example demonstrating evolutionary neural network robots, neural control of 3D walkers, and the multithreaded time warp simulation base.

### 7.2 Gym Environments and Reinforcement Learning
Describes the pybullet_envs OpenAI Gym integration, robot base classes, locomotion environments like Ant and Humanoid, DeepMimic motion imitation, and RL training scripts using PPO and stable-baselines.

### 7.3 Robotics Learning and Inverse Kinematics
Explains robotics grasping examples with grippers and Kuka robots, Jacobian-based inverse kinematics (`BussIK`), trajectory building helpers (`IKTrajectoryHelper`), and the inverse dynamics module (`btMultiBodyTree` with RNEA).

### 7.4 OpenCL GPU Acceleration
Details the experimental GPU physics pipeline enabling broadphase and narrowphase collision detection and solver stages on OpenCL-capable GPUs, including associated pipeline components.

---

Sources:  
[examples/Evolution/NN3DWalkers.cpp](examples/Evolution/NN3DWalkers.cpp)  
[examples/pybullet/gym/pybullet_envs/env_bases.py](examples/pybullet/gym/pybullet_envs/env_bases.py)  
[examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py](examples/pybullet/gym/pybullet_envs/gym_locomotion_envs.py)  
[examples/pybullet/gym/pybullet_envs/robot_bases.py](examples/pybullet/gym/pybullet_envs/robot_bases.py)  
[examples/pybullet/gym/pybullet_envs/robot_locomotors.py](examples/pybullet/gym/pybullet_envs/robot_locomotors.py)  
[examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py](examples/pybullet/gym/pybullet_envs/deep_mimic/env/pybullet_deep_mimic_env.py)  
[examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py](examples/pybullet/gym/pybullet_envs/deep_mimic/testrl.py)  
[examples/Utils/b3Clock.cpp](examples/Utils/b3Clock.cpp)  
[examples/MultiThreadedDemo/MultiThreadedDemo.cpp](examples/MultiThreadedDemo/MultiThreadedDemo.cpp)

---

