<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 5 Example Scripts · fetched 2026-12-07 -->

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/examples/beta.py](gym_pybullet_drones/examples/beta.py)
- [gym_pybullet_drones/examples/downwash.py](gym_pybullet_drones/examples/downwash.py)
- [gym_pybullet_drones/examples/learn.py](gym_pybullet_drones/examples/learn.py)
- [gym_pybullet_drones/examples/mrac.py](gym_pybullet_drones/examples/mrac.py)
- [gym_pybullet_drones/examples/pid.py](gym_pybullet_drones/examples/pid.py)
- [gym_pybullet_drones/examples/pid_velocity.py](gym_pybullet_drones/examples/pid_velocity.py)

</details>



The `gym-pybullet-drones` repository includes a variety of example scripts in the `examples/` directory designed to demonstrate the library's capabilities across classical control, reinforcement learning (RL), and Software-In-The-Loop (SITL) simulation. These scripts serve as the primary entry points for users to understand how to interface with the `Aviary` environments and the `BaseControl` implementations.

### System Overview: Example to Environment Mapping

The following diagram illustrates how the example scripts bridge user-level commands to the core simulation and control entities.

**Example Script Architecture**
```mermaid
graph TD
    subgraph "User_Space"
        PID["pid.py / pid_velocity.py"]
        LRN["learn.py"]
        SITL["beta.py"]
        MRAC_EX["mrac.py"]
    end

    subgraph "Control_Space"
        DSLPID["DSLPIDControl"]
        SB3["stable_baselines3.PPO"]
        CTBR["CTBRControl"]
        MRAC_CTRL["MRACControl"]
    end

    subgraph "Simulation_Space_(envs/)"
        CTRLA["CtrlAviary"]
        RLA["HoverAviary / MultiHoverAviary"]
        SITLA["BetaAviary"]
        VELA["VelocityAviary"]
    end

    PID --> DSLPID
    PID --> VELA
    DSLPID --> CTRLA
    LRN --> SB3
    SB3 --> RLA
    SITL --> CTBR
    CTBR --> SITLA
    MRAC_EX --> MRAC_CTRL
    MRAC_CTRL --> CTRLA
```
Sources: [gym_pybullet_drones/examples/pid.py:30-31](), [gym_pybullet_drones/examples/learn.py:26-33](), [gym_pybullet_drones/examples/beta.py:37-39](), [gym_pybullet_drones/examples/mrac.py:9-10]()

---

### Classical Control Examples
These scripts demonstrate the use of deterministic controllers to follow predefined trajectories or velocity setpoints. They are ideal for validating physics parameters and understanding the multi-drone synchronization logic.

*   **`pid.py`**: Demonstrates multi-drone circular trajectory tracking using position and velocity references via `DSLPIDControl` [gym_pybullet_drones/examples/pid.py:1-15]().
*   **`pid_velocity.py`**: Focuses on drone stabilization based on a desired velocity vector reference using the `VelocityAviary` environment [gym_pybullet_drones/examples/pid_velocity.py:1-15]().
*   **`downwash.py`**: A specialized script demonstrating the aerodynamic downwash effect between two drones using the `Physics.PYB_DW` model [gym_pybullet_drones/examples/downwash.py:1-13]().
*   **`mrac.py`**: Demonstrates the use of a Model Reference Adaptive Controller (`MRACControl`) for stabilizing a drone at a target position [gym_pybullet_drones/examples/mrac.py:10-76]().

For detailed implementation details, trajectory setup, and waypoint management, see **[Classical Control Examples](#5.1)**.

---

### Reinforcement Learning Examples
These examples utilize the `gymnasium` interface and `stable-baselines3` to train and evaluate neural network policies. They highlight the transition from high-level `ActionType` (like `ONE_D_RPM`) to low-level motor commands.

*   **`learn.py`**: The training script. It supports single-agent tasks (`HoverAviary`) and multi-agent tasks (`MultiHoverAviary`) using PPO [gym_pybullet_drones/examples/learn.py:3-17](). It manages training via `EvalCallback` and saves models as `.zip` files [gym_pybullet_drones/examples/learn.py:85-98]().
*   **`play.py`**: A utility to load a trained model and visualize the agent's performance in the GUI.

For details on observation spaces, reward thresholds, and model saving/loading, see **[Reinforcement Learning Examples](#5.2)**.

---

### Debug and Utility Scripts
Beyond flight control, the repository provides tools for manual inspection and post-processing of simulation data.

*   **`debug.py`**: Used for manual inspection of the simulation environment, often including static obstacles like `box.urdf` to test collision and sensor behavior.
*   **`ffmpeg_png2mp4.sh`**: A shell script helper to compile PNG frames recorded during a simulation run into a high-quality MP4 video.

For more information on debugging tools and recording utilities, see **[Debug and Utility Scripts](#5.3)**.

---

### SITL Integration Examples
The library supports Software-In-The-Loop (SITL) to run actual flight firmware against the PyBullet physics engine.

*   **`beta.py`**: Connects the simulation to the **Betaflight** SITL backend. It uses `BetaAviary` to communicate with external Betaflight executables and `CTBRControl` for trajectory tracking [gym_pybullet_drones/examples/beta.py:1-27]().

For setup instructions and firmware-specific configuration, see the dedicated **SITL Integration** section.

---

### Common CLI Arguments
Most example scripts share a common set of command-line arguments to modify simulation behavior without editing the code:

| Argument | Description | Default (Typical) |
| :--- | :--- | :--- |
| `--drone` | Selects the model (e.g., `cf2x`, `cf2p`, `racer`) | `cf2x` [gym_pybullet_drones/examples/pid.py:35]() |
| `--num_drones` | Number of drones to spawn | `3` [gym_pybullet_drones/examples/pid.py:36]() |
| `--physics` | Physics implementation (`pyb`, `dyn`, `pyb_dw`, etc.) | `pyb` [gym_pybullet_drones/examples/pid.py:37]() |
| `--gui` | Whether to launch the PyBullet GUI | `True` [gym_pybullet_drones/examples/pid.py:38]() |
| `--record_video`| Save simulation frames to `results/` | `False` [gym_pybullet_drones/examples/pid.py:39]() |
| `--plot` | Generate a state plot using `Logger` at the end | `True` [gym_pybullet_drones/examples/pid.py:40]() |

**CLI to Code Flow**
```mermaid
graph LR
    subgraph "CLI_Entry"
        ARG["argparse.ArgumentParser"]
    end

    subgraph "Initialization"
        ENUM["gym_pybullet_drones.utils.enums"]
        ENV["Aviary_Subclass"]
        CTRL["BaseControl_Subclass"]
    end

    ARG -- "--physics" --> ENUM
    ARG -- "--drone" --> ENV
    ENUM --> ENV
    ENV --> CTRL
```
Sources: [gym_pybullet_drones/examples/pid.py:168-185](), [gym_pybullet_drones/examples/beta.py:168-182](), [gym_pybullet_drones/examples/pid_velocity.py:157-170]()

---

