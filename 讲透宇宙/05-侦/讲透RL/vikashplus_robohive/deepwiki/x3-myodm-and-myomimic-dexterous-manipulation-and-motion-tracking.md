<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · extra page MyoDM and MyoMimic: Dexterous Manipulation and Motion Tracking · fetched 2026-11-13 -->

# MyoDM and MyoMimic: Dexterous Manipulation and Motion Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myobase/baoding_v1.py](robohive/envs/myo/myobase/baoding_v1.py)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myodm/__init__.py](robohive/envs/myo/myodm/__init__.py)
- [robohive/envs/myo/myodm/myodm_v0.py](robohive/envs/myo/myodm/myodm_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/envs/myo/myomimic/myomimic_v0.py](robohive/envs/myo/myomimic/myomimic_v0.py)
- [robohive/envs/tcdm/__init__.py](robohive/envs/tcdm/__init__.py)
- [robohive/envs/tcdm/track.py](robohive/envs/tcdm/track.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/logger/reference_motion.py](robohive/logger/reference_motion.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)

</details>



This section covers the **MyoDM** (MyoDex Manipulation) and **MyoMimic** suites, which focus on tracking complex object trajectories and imitating human motion capture data using musculoskeletal models. These environments leverage the `ReferenceMotion` system to guide agents through high-dimensional tasks.

### 1. MyoDM: Dexterous Manipulation Suite

The MyoDM suite, based on the **MyoDex** project, enables the `MyoHand` to perform intricate manipulations with a wide variety of objects (e.g., airplanes, alarm clocks, scissors) by tracking reference trajectories [robohive/envs/myo/myodm/__init__.py:19-81]().

#### TrackEnv Implementation
The core class for these tasks is `TrackEnv`, which inherits from `BaseV0` [robohive/envs/myo/myodm/myodm_v0.py:21](). It implements a dynamic XML processing pipeline that replaces a placeholder `OBJECT_NAME` in the MJCF model with the specific object for the task at runtime [robohive/envs/myo/myodm/myodm_v0.py:45-60]().

**Key Components:**
*   **Reference Tracking**: Uses `ReferenceMotion` to load `.npz` trajectory files containing time, robot joint positions, and object poses [robohive/envs/myo/myodm/myodm_v0.py:96]().
*   **Reward Structure**: Combines `pose` tracking, `object` tracking, and a `bonus` for successful manipulation [robohive/envs/myo/myodm/myodm_v0.py:32-37]().
*   **Terminations**: Can terminate based on object failure (`obj_fail_thresh`) or pose deviation (`qpos_fail_thresh`) [robohive/envs/myo/myodm/myodm_v0.py:117-124]().

#### Data Flow: Reference to Simulation
The following diagram illustrates how reference data from `.npz` files is injected into the `TrackEnv` lifecycle.

**MyoDM Reference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'MyoHandAirplaneFly-v0'"]
        TrajFile["'MyoHand_airplane_fly1.npz'"]
    end

    subgraph "Code Entity Space"
        TS["task_spec (namedtuple)"]
        RM["ReferenceMotion class"]
        TE["TrackEnv._setup()"]
        SIM["SimScene (MuJoCo)"]
    end

    Task --> TS
    TrajFile --> RM
    TS --> TE
    RM --> TE
    TE -- "set_init_qpos" --> SIM
    TE -- "get_reference(time)" --> RM
    RM -- "ReferenceStruct" --> TE
```
Sources: [robohive/envs/myo/myodm/__init__.py:10-15](), [robohive/envs/myo/myodm/myodm_v0.py:85-100](), [robohive/logger/reference_motion.py:32-48]()

---

### 2. MyoMimic: Motion Capture Imitation

The MyoMimic suite focuses on musculoskeletal imitation of human movements, specifically for the lower limbs (`MyoLegs`). It utilizes Inverse Kinematics (IK) processed trajectories from the `myomotion` dataset [robohive/envs/myo/myomimic/__init__.py:10-12]().

#### Implementation Details
*   **Environment Class**: Also uses a `TrackEnv` variant specifically tuned for robot state imitation [robohive/envs/myo/myomimic/myomimic_v0.py:21]().
*   **Observations**: Primarily focuses on `robot_err`, which is the difference between current joint positions and the reference motion [robohive/envs/myo/myomimic/myomimic_v0.py:117]().
*   **Tasks**: Includes dynamic actions such as `jumpIK`, `runIK`, `walkIK`, and `squatIK` across multiple subjects [robohive/envs/myo/myomimic/__init__.py:24-36]().

**MyoMimic System Architecture**
```mermaid
graph LR
    subgraph "Reference Motion System"
        REF_DATA["Subj04run_63IK.npz"]
        REF_CLASS["ReferenceMotion"]
    end

    subgraph "MyoMimic Env"
        MIMIC_ENV["TrackEnv (myomimic_v0.py)"]
        GET_OBS["get_obs_dict()"]
        PLAYBACK["playback()"]
    end

    REF_DATA --> REF_CLASS
    REF_CLASS --> MIMIC_ENV
    MIMIC_ENV --> GET_OBS
    GET_OBS -- "curr_ref.robot" --> MIMIC_ENV
    PLAYBACK -- "qpos_from_robot_object" --> MIMIC_ENV
```
Sources: [robohive/envs/myo/myomimic/myomimic_v0.py:108-122](), [robohive/envs/myo/myomimic/myomimic_v0.py:148-155](), [robohive/envs/myo/myomimic/__init__.py:27]()

---

### 3. TCDM: Trajectory-based Dexterous Manipulation

The TCDM suite (from "Learning Dexterous Manipulation from Exemplar Object Trajectories") provides a similar tracking interface for the **Adroit** hand [robohive/envs/tcdm/track.py:20-26]().

*   **Logic**: It shares the same `TrackEnv` logic as MyoDM but is applied to the Adroit platform [robohive/envs/tcdm/track.py:20]().
*   **Object Handling**: Dynamically modifies `Adroit_object.xml` to swap objects like `banana`, `binoculars`, or `cup` [robohive/envs/tcdm/__init__.py:78-84]().
*   **Horizon**: Standardized at 75 steps for most tracking tasks [robohive/envs/tcdm/__init__.py:76]().

---

### 4. Reference Motion Utilities

The tracking suites rely on a centralized utility for managing temporal data.

| Feature | Description | File Reference |
| :--- | :--- | :--- |
| **ReferenceStruct** | Namedtuple containing `time`, `robot`, `robot_vel`, `object`, and initial states. | [robohive/logger/reference_motion.py:13-20]() |
| **ReferenceType** | Enum defining `FIXED`, `RANDOM`, or `TRACK` behaviors. | [robohive/logger/reference_motion.py:24-29]() |
| **examine_reference** | CLI tool to visualize trajectories embedded in an environment. | [robohive/logger/examine_reference.py:17-43]() |
| **Playback** | Method to step through a trajectory without a policy for verification. | [robohive/envs/myo/myomimic/myomimic_v0.py:148-155]() |

#### Reference Motion Resolution Logic
The `ReferenceMotion` class handles the interpolation and timing of the trajectories:
1.  **Load**: Parses `.npz` or `.pkl` files into a dictionary [robohive/logger/reference_motion.py:109-144]().
2.  **Find Timeslot**: Identifies the index in the trajectory matching the current simulation time [robohive/logger/reference_motion.py:147-162]().
3.  **Extrapolation**: If `motion_extrapolation` is True, it holds the last frame when the motion ends [robohive/logger/reference_motion.py:34]().

Sources: [robohive/logger/reference_motion.py:1-162](), [robohive/logger/examine_reference.py:1-48]()

---

