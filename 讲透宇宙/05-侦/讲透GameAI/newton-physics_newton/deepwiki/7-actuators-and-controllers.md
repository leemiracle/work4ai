<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 7 Actuators and Controllers · fetched 2026-11-12 -->

# Actuators and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/+remove-actuator-controller-7c3e9a1f.removed.md
- docs/api/newton_actuators.rst
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/actuator.py
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/actuators.py
- newton/tests/test_actuator_drive_api.py
- newton/tests/test_actuators.py

</details>



The Actuator and Controller subsystems provide a composable, GPU-accelerated framework for computing joint effort from simulation state and control targets [docs/concepts/actuators.rst:6-19](). These systems are designed to be modular, allowing users to chain together delay models, control laws, physical clamping constraints, and higher-level controllers or tendon networks for complex robotics tasks.

Each `Actuator` and controller instance is **vectorized**, meaning a single object can process a batch of Degrees of Freedom (DOF) indices across multiple parallel environments [docs/concepts/actuators.rst:21-23](). This architecture is highly efficient for Reinforcement Learning (RL) workflows and large-scale robotics simulations.

## System Architecture

The actuator pipeline follows a fixed execution order: **Delay → Drive → Clamping → Scatter-Add** [docs/concepts/actuators.rst:30-44](). This pipeline is typically registered during model construction using `ModelBuilder.add_actuator()` [docs/concepts/actuators.rst:85-88]().

### Pipeline Components
*   **Delay**: Optionally delays command inputs (control targets and feedforward terms) by *N* actuator timesteps before they reach the drive, modeling communication or processing latency [docs/concepts/actuators.rst:45-51]().
*   **Drive**: Computes raw actuator effort [N or N·m] from the current simulator state and control targets via concrete control laws like PD, PID, or neural network policies [docs/concepts/actuators.rst:53-57]().
*   **Clamping**: Clamps raw effort based on motor-limit modeling, applying post-drive output limits such as symmetric maximum effort bounds, velocity-dependent saturation, or position-dependent lookup tables [docs/concepts/actuators.rst:59-64]().
*   **Scatter-Add**: The final computed effort is accumulated into the global simulation control arrays [newton/_src/actuators/actuator.py:33-53]().

### Actuator Pipeline and Code Entities
The following diagram maps the logical pipeline to the primary code entities involved in the process.

```mermaid
graph LR
    subgraph "InputSpace"
        State["newton.State"]
        Control["newton.Control"]
    end

    subgraph "ActuatorPipeline"
        D["newton.actuators.Delay"] --> DR["newton.actuators.DriveBase"]
        DR --> CL["newton.actuators.ClampingBase[]"]
    end

    subgraph "EffortAccumulation"
        SA["_scatter_add_kernel"]
    end

    State -- "joint_q, joint_qd" --> DR
    Control -- "target_pos, target_vel" --> D
    CL -- "clamped_f" --> SA
    SA -- "accumulate" --> Control
```
Sources: [docs/concepts/actuators.rst:30-70](), [newton/_src/actuators/actuator.py:33-53]()

## Subsystems Overview

### Actuator Architecture and Drives
The core actuator subsystem centers on the modular `Actuator` class composition, incorporating delay buffers, pluggable drive implementations (such as `DrivePD` and `DrivePID`), and clamping stages (`ClampingMaxEffort`, `ClampingDCMotor`, `ClampingPositionBased`). It handles vectorized batch operations over DOF indices and supports USD actuator parsing [docs/concepts/actuators.rst:134-142](), [newton/_src/actuators/actuator.py:166-183](), [newton/_src/actuators/usd_parser.py:31-53]().

For details, see [Actuator Architecture and Drives](#7.1).

### Neural Network Drives and ONNX Runtime
Newton provides graph-capturable neural network drives (`DriveNeuralMLP`, `DriveNeuralLSTM`, and `DriveNeuralGRU`) for policy inference. Powered by Newton's Warp-backed ONNX runtime, these drives execute pre-trained policies directly on the GPU without dependency on heavy frameworks like PyTorch during simulation loops [newton/_src/actuators/drives/drive_neural_mlp.py:177-199](), [newton/_src/actuators/drives/drive_neural_lstm.py:111-135]().

For details, see [Neural Network Drives and ONNX Runtime](#7.2).

### Joint Impedance Controllers
The `newton.controllers` module offers advanced model-based and model-free joint impedance controllers via the `ControllerBase` interface. These controllers support joint selection, gravity and Coriolis compensation, and full CUDA graph compatibility for high-performance control pipelines.

For details, see [Joint Impedance Controllers](#7.3).

### Operational Space and Differential IK Controllers
This subsystem handles operational-space control and differential inverse kinematics. It covers motion projection techniques, task-space impedance laws, one-sided Jacobi SVD solvers, and the internal mechanics of differential IK controllers.

For details, see [Operational Space and Differential IK Controllers](#7.4).

### Tendons
The tendon subsystem provides builder APIs, rolling routing frames, tendon states, and dedicated simulation kernels. It integrates tightly with MuJoCo and VBD solvers to model cable-driven mechanisms, transmissions, and complex wrapping constraints.

For details, see [Tendons](#7.5).

Sources: [docs/concepts/actuators.rst:6-23](), [newton/_src/actuators/usd_parser.py:31-53]()

## Integration with USD
Actuators and their associated components can be defined directly in USD files using specialized API schemas. The USD parser (`newton/_src/actuators/usd_parser.py`) translates these schemas into concrete runtime objects [newton/_src/actuators/usd_parser.py:21-40]().

*   **Drives**: `NewtonPDControlAPI`, `NewtonPIDControlAPI`, `NewtonNeuralControlAPI` [newton/_src/actuators/usd_parser.py:157-160]()
*   **Clamping**: `NewtonMaxEffortClampingAPI`, `NewtonDCMotorClampingAPI`, `NewtonPositionBasedClampingAPI` [newton/_src/actuators/usd_parser.py:161-164]()
*   **Delay**: `NewtonActuatorDelayAPI` [newton/_src/actuators/usd_parser.py:165-166]()

Sources: [newton/_src/actuators/usd_parser.py:21-40](), [newton/_src/actuators/usd_parser.py:157-166]()

---

