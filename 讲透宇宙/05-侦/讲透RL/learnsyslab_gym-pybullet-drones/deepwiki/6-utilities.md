<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 6 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/utils/Logger.py](gym_pybullet_drones/utils/Logger.py)
- [gym_pybullet_drones/utils/__init__.py](gym_pybullet_drones/utils/__init__.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



The `utils/` package provides the essential infrastructure for configuration, data logging, and simulation synchronization across the `gym-pybullet-drones` ecosystem. It serves as the connective tissue between the physics environments, control systems, and external reinforcement learning wrappers.

## [Enumerations and Configuration Constants](#6.1)

The codebase relies on centralized enumerations defined in `gym_pybullet_drones/utils/enums.py` to ensure consistency across the simulation. These enums define the physical properties of the drones, the complexity of the physics engine, and the structure of observations and actions.

*   **DroneModel**: Defines supported hardware profiles, including the Bitcraze Crazyflie 2.x (in both `CF2X` and `CF2P` configurations) and a larger `RACE` drone [gym_pybullet_drones/utils/enums.py:3-8]().
*   **Physics**: Selects the simulation fidelity, ranging from standard PyBullet updates (`PYB`) to complex models including ground effect (`PYB_GND`), drag (`PYB_DRAG`), and downwash (`PYB_DW`) [gym_pybullet_drones/utils/enums.py:13-21]().
*   **ActionType**: Determines how control inputs are interpreted, such as raw motor speeds (`RPM`), `PID` setpoints, or high-level `VEL` (velocity) commands [gym_pybullet_drones/utils/enums.py:35-41]().
*   **ObservationType**: Specifies the data returned by the environment, such as kinematic states (`KIN`) or vision-based inputs (`RGB`, `DEP`) [gym_pybullet_drones/utils/enums.py:45-50]().

For a full reference of all available constants, see [Enumerations and Configuration Constants](#6.1).

**System Mapping: Enums to Configuration**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Drone Hardware Type"]
        B["Physics Fidelity"]
        C["Control Interface"]
    end

    subgraph "Code Entity Space (enums.py)"
        A --> D["DroneModel (CF2X, CF2P, RACE)"]
        B --> E["Physics (PYB, DYN, PYB_DW, etc.)"]
        C --> F["ActionType (RPM, PID, VEL, etc.)"]
    end
    
    D --- G["gym_pybullet_drones/utils/enums.py:3-8"]
    E --- H["gym_pybullet_drones/utils/enums.py:13-21"]
    F --- I["gym_pybullet_drones/utils/enums.py:35-41"]
```
Sources: [gym_pybullet_drones/utils/enums.py:1-50]()

## [Logger: Data Recording and Visualization](#6.2)

The `Logger` class is the primary tool for telemetry and performance analysis [gym_pybullet_drones/utils/Logger.py:9-15](). It is designed for high-performance data ingestion during simulation runs, using preallocated NumPy buffers to avoid memory allocation overhead during the simulation loop [gym_pybullet_drones/utils/Logger.py:47-51]().

*   **Data Collection**: The `log()` method ingests a 20-element state vector and maps it to a 16-variable internal state representation including position, orientation, velocities, and motor RPMs [gym_pybullet_drones/utils/Logger.py:83-119]().
*   **Exporting**: Data can be saved in compressed NumPy formats (`.npz`) via `save()` [gym_pybullet_drones/utils/Logger.py:123-127]() or exported to standard `.csv` for post-processing.
*   **Visualization**: A built-in `plot()` function generates a 10x2 subplot grid, providing immediate visual feedback on the drone's trajectory, attitude, and motor outputs.

For implementation details and data mapping schemas, see [Logger: Data Recording and Visualization](#6.2).

**Data Flow: Simulation to Visualization**
```mermaid
graph LR
    subgraph "Simulation Loop"
        ENV["BaseAviary"] -- "State Vector (20,)" --> LOG["Logger.log()"]
    end

    subgraph "Logger Storage"
        LOG -- "NumPy Buffer" --> MEM["self.states (16, N)"]
    end

    subgraph "Output Formats"
        MEM --> CSV["save_as_csv()"]
        MEM --> NPZ["Logger.save()"]
        MEM --> PLT["Logger.plot()"]
    end
```
Sources: [gym_pybullet_drones/utils/Logger.py:1-127]()

## [Utility Functions](#6.3)

The `utils.py` module contains helper functions that assist with simulation management and user input handling.

*   **Real-time Synchronization**: The `sync()` function calculates the necessary delay to keep the simulation running at wall-clock speed. It includes optimizations for high-frequency loops to ensure smooth visualization and SITL (Software-In-The-Loop) performance.
*   **CLI Parsing**: The `str2bool()` function provides a robust way to handle boolean flags in command-line arguments, supporting common strings like "yes", "true", "t", "y", and "1".

For function signatures and usage examples, see [Utility Functions](#6.3).

**System Logic: Wall-Clock Synchronization**
```mermaid
graph TD
    START["Start of Step i"] --> PROC["Process Simulation & Control"]
    PROC --> TIME["Check Elapsed Time"]
    TIME --> SYNC["sync(i, start_time, timestep)"]
    SYNC --> CALC{"Is Elapsed < (i * timestep)?"}
    CALC -- "Yes" --> SLEEP["Sleep for Difference"]
    CALC -- "No" --> NEXT["Continue to Step i+1"]
    SLEEP --> NEXT
```
Sources: [gym_pybullet_drones/utils/Logger.py:1-127](), [gym_pybullet_drones/utils/enums.py:1-50]()

---

