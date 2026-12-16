<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 4 Logging, Data Collection, and Trajectory Tools · fetched 2026-11-13 -->

# Logging, Data Collection, and Trajectory Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/logger/examine_logs.py](robohive/logger/examine_logs.py)
- [robohive/logger/grouped_datasets.py](robohive/logger/grouped_datasets.py)
- [robohive/logger/roboset_logger.py](robohive/logger/roboset_logger.py)
- [robohive/tests/test_examine_env.py](robohive/tests/test_examine_env.py)
- [robohive/tests/test_logger.py](robohive/tests/test_logger.py)
- [robohive/tests/test_robot.py](robohive/tests/test_robot.py)
- [robohive/utils/dict_utils.py](robohive/utils/dict_utils.py)
- [robohive/utils/examine_env.py](robohive/utils/examine_env.py)
- [robohive/utils/paths_utils.py](robohive/utils/paths_utils.py)

</details>



RoboHive provides a comprehensive pipeline for logging environment interactions, managing large-scale datasets, and analyzing trajectory data. The system is built around a flexible "Trace" abstraction that supports both the standard **RoboHive** format and the structured **RoboSet** format for large-scale robotic manipulation datasets.

## Data Pipeline Overview

The logging pipeline bridges the gap between live environment interactions (simulation or hardware) and persistent storage. Data is collected during rollouts, organized into groups (episodes), and serialized into HDF5 or Pickle formats.

### Data Flow Diagram
This diagram illustrates how data moves from the environment through the `Trace` abstraction into various storage and visualization formats.

```mermaid
graph TD
    subgraph "Execution Space"
        ENV["env_base.MujocoEnv"] -- "step()/forward()" --> OBS["ObsVecDict / env_info"]
        POLICY["Policy (e.g., rand_policy)"] -- "get_action()" --> ACT["Actions"]
    end

    subgraph "Logging Space (robohive/logger/)"
        TRACE["Trace Class (grouped_datasets.py)"]
        ROBOSET["RoboSet_Trace (roboset_logger.py)"]
    end

    subgraph "Storage & Analysis"
        H5["HDF5 File (.h5)"]
        PKL["Pickle File (.pickle)"]
        PLOT["paths_utils.plot() (PDF)"]
        VID["Trace.render() (MP4)"]
    end

    OBS --> TRACE
    ACT --> TRACE
    TRACE -- "save()" --> H5
    TRACE -- "save()" --> PKL
    TRACE -- "path2dataset()" --> ROBOSET
    ROBOSET -- "save()" --> H5
    H5 -- "paths_utils.render()" --> VID
    H5 -- "examine_logs.py" --> PLOT
```
**Sources:** [robohive/logger/grouped_datasets.py:45-51](), [robohive/logger/roboset_logger.py:5-13](), [robohive/utils/examine_env.py:92-102]()

---

## Trace Logging System

The core of the logging infrastructure is the `Trace` class defined in `robohive/logger/grouped_datasets.py`. It organizes data into a hierarchical structure of `Groups` (typically representing a single trial or episode) and `Datasets` (representing specific data streams like observations, actions, or rewards).

- **Trace Types**: Supports `TraceType.ROBOHIVE` (standard) and `TraceType.ROBOSET` (structured for specific robot platforms) [robohive/logger/grouped_datasets.py:25-30]().
- **Data Handling**: Provides methods like `append_datum` and `append_datums` to collect step-by-step data [robohive/logger/grouped_datasets.py:80-92]().
- **Serialization**: Handles complex dictionary stacking and flattening before saving to disk to ensure efficient HDF5 storage [robohive/logger/grouped_datasets.py:133-142]().

For a deep dive into the logging architecture and the RoboSet schema, see **[Trace Logging System](#4.1)**.

---

## Rollout Examination and CLI Tools

RoboHive includes powerful Command Line Interfaces (CLI) to interact with logged data and live environments.

| Tool | Primary Script | Key Capabilities |
| :--- | :--- | :--- |
| **Examine Env** | `examine_env.py` | Rollout policies (random/scripted/learned), render offscreen/onscreen, and save traces [robohive/utils/examine_env.py:16-25](). |
| **Examine Logs** | `examine_logs.py` | Playback existing H5 logs, re-render frames, recover actions from observations, or record new kinesthetic demos [robohive/logger/examine_logs.py:1-16](). |
| **Path Utilities** | `paths_utils.py` | Generate 2D PDF plots of observations/actions and render video files from stored H5 datasets [robohive/utils/paths_utils.py:90-101](). |

### CLI to Code Entity Mapping
The following diagram maps CLI command options to the underlying code functions and utility modules.

```mermaid
graph LR
    subgraph "CLI Entry Points"
        EE["examine_env.py"]
        EL["examine_logs.py"]
    end

    subgraph "Utility Functions"
        EPN["env.examine_policy_new()"]
        PNP["paths_utils.plot()"]
        TLOAD["Trace.load()"]
        TREND["Trace.render()"]
    end

    EE -- "--save_paths" --> EPN
    EE -- "--plot_paths" --> PNP
    EL -- "--mode playback" --> TLOAD
    EL -- "--camera_name" --> TREND
    PNP -- "uses" --> PNP_PDF["Matplotlib Agg"]
```
**Sources:** [robohive/utils/examine_env.py:93-102](), [robohive/logger/examine_logs.py:77-78](), [robohive/utils/paths_utils.py:90-105]()

For details on CLI arguments and path plotting logic, see **[Rollout Examination and Path Utilities](#4.2)**.

---

## Reference Motion and Trajectory Management

For tasks involving imitation or tracking, RoboHive provides utilities to manage reference trajectories. This includes the `ReferenceMotion` class, which handles various types of motion (Fixed, Random, or Track) and provides motion extrapolation for temporal alignment [robohive/utils/reference_motion.py].

- **Motion Capture**: Integration with MoCap data (e.g., MyoDM NPZ files) for musculoskeletal tracking tasks.
- **Reference Inspection**: The `examine_reference` CLI allows developers to visualize reference motions independently of a policy.

For details on reference structures and MoCap playback, see **[Reference Motion and Motion Capture](#4.3)**.

---

## Utility Modules

The logging and data pipeline relies on several low-level utilities:
- **`dict_utils.py`**: Functions like `flatten_dict` and `dict_numpify` are used to prepare nested environment dictionaries for serialization [robohive/utils/dict_utils.py:4-53]().
- **`tensor_utils.py`**: Provides operations for stacking and splitting dictionary-based tensors.

**Sources:**
- `robohive/logger/grouped_datasets.py` [1-180]()
- `robohive/logger/examine_logs.py` [1-140]()
- `robohive/utils/examine_env.py` [1-124]()
- `robohive/utils/paths_utils.py` [1-101]()
- `robohive/utils/dict_utils.py` [1-86]()

---

