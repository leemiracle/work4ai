<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 4 SITL Integration · fetched 2026-12-07 -->

# SITL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/assets/clone_bfs.sh](gym_pybullet_drones/assets/clone_bfs.sh)
- [gym_pybullet_drones/envs/BetaAviary.py](gym_pybullet_drones/envs/BetaAviary.py)

</details>



Software-In-The-Loop (SITL) integration in `gym-pybullet-drones` allows the simulation to interface with real-world flight control firmware. Instead of using the simplified Python-based PID controllers, the physics engine (PyBullet) provides sensor data to the firmware and receives motor commands (RPMs or PWM) in return.

This architecture enables developers to validate flight code, tune parameters, and test mission logic in a high-fidelity virtual environment before deploying to physical hardware.

## Supported Firmware Stacks

The repository supports two primary firmware backends, each catering to different hardware platforms and communication protocols.

### 1. Betaflight SITL
This integration allows the simulation to run the actual C-based Betaflight firmware as an external executable. It is primarily used for high-performance FPV racing drone simulations.

*   **Communication:** Uses UDP sockets to exchange Flight Dynamics Model (FDM) packets [gym_pybullet_drones/envs/BetaAviary.py:105-111]().
*   **Environment:** Implemented in the `BetaAviary` class [gym_pybullet_drones/envs/BetaAviary.py:19-21]().
*   **Setup:** Requires a dedicated script `clone_bfs.sh` to clone, patch, and compile the firmware for SITL use [gym_pybullet_drones/assets/clone_bfs.sh:1-3]().
*   **Control:** Utilizes a specialized `CTBRControl` (Constant Thrust Body Rate) to bridge Python commands to Betaflight RC channels.

For detailed setup and protocol information, see [Betaflight SITL](#4.1).

### 2. Crazyflie Firmware SITL
This integration leverages `pycffirmware`, which provides Python bindings for the official Bitcraze Crazyflie firmware. It is ideal for research involving nano-quadcopters.

*   **Communication:** Direct Python function calls through C-extensions, allowing for tighter integration and cross-platform support.
*   **Environment:** Implemented in the `CFAviary` class.
*   **Firmware Lifecycle:** Simulates the internal Crazyflie state, including sensor fusion and the high-level commander.
*   **Features:** Supports both the standard PID and the Mellinger controller.

For implementation details and API usage, see [Crazyflie Firmware SITL](#4.2).

## System Architecture

The following diagram illustrates how the Python simulation environment bridges the "Natural Language Space" (user commands) to the "Code Entity Space" (firmware and physics).

### SITL Communication Flow

```mermaid
graph TD
    subgraph "Python_Environment_Space"
        A["beta.py / cf.py (Example Scripts)"] -- "Commands" --> B["BetaAviary / CFAviary"]
        B -- "Step Physics" --> C["BaseAviary (PyBullet)"]
    end

    subgraph "Firmware_Space_SITL"
        D["betaflight_SITL.elf (External Process)"]
        E["pycffirmware (Python C-Bindings)"]
    end

    B -- "UDP Sockets (9002, 9003, 9004)" <--> D
    B -- "C-API Calls" <--> E

    C -- "obs (State Vector)" --> B
    D -- "PWM_RAW (9002)" --> B
    E -- "Motor Power" --> B
    B -- "self.beta_action" --> C
```
**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:15-17](), [gym_pybullet_drones/envs/BetaAviary.py:87-95](), [gym_pybullet_drones/envs/BetaAviary.py:118-120](), [gym_pybullet_drones/assets/clone_bfs.sh:53-61]().

## Comparison of SITL Backends

| Feature | Betaflight SITL | Crazyflie SITL |
| :--- | :--- | :--- |
| **Interface** | UDP Sockets (SITL protocol) | Python Bindings (`pycffirmware`) |
| **Operating System** | Linux (requires `gnome-terminal` or ELF support) | Multiplatform |
| **Instance Management** | Multiple processes (via port offsets) [gym_pybullet_drones/envs/BetaAviary.py:110-111]() | Single process (bindings) |
| **Configuration** | `eeprom.bin` [gym_pybullet_drones/assets/clone_bfs.sh:74-76]() | Firmware structures (C-types) |
| **Primary Controller** | `CTBRControl` | High-level Commander / PID |

## Data Flow Mapping

The integration maps simulation state to firmware inputs and firmware outputs to PyBullet forces.

```mermaid
graph LR
    subgraph "PyBullet_State"
        POS["p (Position)"]
        VEL["v (Velocity)"]
        ANG["w_body (Angular Velocity)"]
    end

    subgraph "Firmware_Entities"
        SENS["fdm_packet (struct.pack)"]
        RC["rc_packet (RC Channels)"]
        CTRL["PWM_Output (Motor RPMs)"]
    end

    POS --> SENS
    VEL --> SENS
    ANG --> SENS
    SENS -- "UDP_9003" --> D["Betaflight_SITL"]
    RC -- "UDP_9004" --> D
    D -- "UDP_9002" --> CTRL
    CTRL -- "self.beta_action" --> PHYS["BaseAviary.step()"]
```
**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:125-143](), [gym_pybullet_drones/envs/BetaAviary.py:154-164](), [gym_pybullet_drones/envs/BetaAviary.py:181-190]().

## Getting Started with SITL

To run the SITL examples, specific dependencies must be met:

1.  **Betaflight:** Run `clone_bfs.sh` to generate the `.elf` executables and copy the `eeprom.bin` configuration. This script patches the Betaflight source to remove real-time delays for simulation compatibility [gym_pybullet_drones/assets/clone_bfs.sh:25-35]().
2.  **Crazyflie:** Ensure the `pycffirmware` package is available in your Python environment.

For step-by-step execution instructions, refer to the child pages:
*   [Betaflight SITL](#4.1)
*   [Crazyflie Firmware SITL](#4.2)

**Sources:** [gym_pybullet_drones/envs/BetaAviary.py:87-95](), [gym_pybullet_drones/assets/clone_bfs.sh:1-77]().

---

