<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 4 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



This page documents the robot-specific environment implementations in the `legged_gym/envs/` directory. Each environment combines a robot platform (GO2, TRON1, G1) with an RL method variant, registered in the task registry for instantiation during training or inference.

**Organization:**
- Base class `LeggedRobot` ([legged_gym/envs/base/legged_robot.py:16]()) provides core RL loop functionality
- Robot-specific environments in `legged_gym/envs/<robot>/` subdirectories override observation dimensions, reward functions, and reset logic
- Intermediate classes (`LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ`) add method-specific buffers and training hooks
- Configuration classes follow `<Robot>Cfg` / `<Robot>CfgPPO` naming convention
- Task registry maps string identifiers (e.g., `"go2_wtw"`) to (EnvClass, Cfg, CfgPPO) tuples

**Key sections on this page:**
- Environment class hierarchy and inheritance relationships
- Task registry entries and their mappings
- Summary tables of all registered environments by robot platform
- Configuration structure overview

For implementation details, see child pages: [Base Environment](#4.1), [Go2 Environments](#4.2), [TRON1 Environments](#4.3), [G1 Humanoid](#4.4).

---

## Environment Class Hierarchy

All environments inherit from `LeggedRobot` ([legged_gym/envs/base/legged_robot.py:16]()), which provides:
- `step()` method orchestrating action execution and observation computation
- `reset_idx()` for per-environment resets with curriculum updates
- `compute_reward()` aggregating weighted reward components
- `compute_observations()` constructing observation tensors with noise injection
- `check_termination()` evaluating fail conditions and timeouts

Intermediate classes extend `LeggedRobot` to add method-specific functionality:
- **LeggedRobotTS**: Adds `obs_history`, `critic_obs_buf` for teacher-student training
- **LeggedRobotEE**: Adds `estimator_obs_history`, `estimator_labels_buf` for concurrent estimator training
- **LeggedRobotWaQ**: Adds `next_state_buf`, `explicit_labels_buf` for DreamWaQ terrain imagination
- **LeggedRobotNav**: Adds depth camera integration via `self.depth_buffer`

**Class Inheritance Structure**

```mermaid
graph TD
    BaseTask["BaseTask"]
    LeggedRobot["LeggedRobot<br/>legged_gym/envs/base/legged_robot.py"]
    
    BaseTask --> LeggedRobot

    LeggedRobot --> GO2["GO2<br/>go2/go2.py<br/>12 DOF quadruped"]
    LeggedRobot --> GO2WTW["GO2WTW<br/>go2/go2_wtw/go2_wtw.py<br/>+ periodic gait rewards"]
    LeggedRobot --> Go2TS["Go2TS<br/>go2/go2_ts/go2_ts.py<br/>+ teacher-student buffers"]
    LeggedRobot --> Go2EE["Go2EE<br/>go2/go2_ee/go2_ee.py<br/>+ estimator network"]
    LeggedRobot --> Go2CTS["Go2CTS<br/>go2/go2_cts/go2_cts.py<br/>+ concurrent T-S roles"]
    LeggedRobot --> Go2Dreamwaq["Go2Dreamwaq<br/>go2/go2_dreamwaq/go2_dreamwaq.py<br/>+ VAE imagination"]
    LeggedRobot --> Go2CaT["Go2CaT<br/>go2/go2_cat/go2_cat.py<br/>+ constraint manager"]
    
    LeggedRobot --> GO2Nav["GO2Nav<br/>go2/go2_nav/go2_nav.py<br/>+ depth buffer"]
    GO2Nav --> Go2TSDepth["Go2TSDepth<br/>go2/go2_ts_depth/go2_ts_depth.py"]
    
    LeggedRobot --> G1Robot["G1Robot<br/>g1/g1.py<br/>humanoid variants"]
    
    LeggedRobot --> TRON1PF["TRON1PF<br/>tron1_pf/tron1_pf.py<br/>6 DOF biped"]
    TRON1PF --> TRON1PF_EE["TRON1PF_EE<br/>tron1_pf/tron1_pf_ee/tron1_pf_ee.py"]
    
    LeggedRobot --> TRON1SF["TRON1SF<br/>tron1_sf/tron1_sf.py<br/>8 DOF biped"]
    
    LeggedRobot --> BipedalWalker["BipedalWalker<br/>bipedal_walker/bipedal_walker.py"]
```

Sources: [legged_gym/envs/base/legged_robot.py:16-625](), [legged_gym/envs/__init__.py:1-97]()

---

## Task Registry Entries

The task registry ([legged_gym/utils/task_registry.py]()) maps string task names to (EnvClass, EnvCfg, PPOCfg) tuples. Registration occurs in [legged_gym/envs/__init__.py:83-96]() via:

```python
task_registry.register(name, EnvClass, EnvCfg(), EnvCfgPPO())
```

**Registration Pattern**

Each registration call associates:
1. **Task name** (string): CLI argument for train/play scripts (e.g., `--task go2_ee`)
2. **Environment class**: Python class inheriting from `LeggedRobot`
3. **Environment config**: Instance of `<Robot>Cfg` with physics/reward parameters
4. **PPO config**: Instance of `<Robot>CfgPPO` with hyperparameters and runner settings

**Active Registrations**

```mermaid
graph TB
    subgraph Registry["task_registry.task_classes"]
        g1_name["g1"]
        go2_name["go2"]
        go2_wtw_name["go2_wtw"]
        go2_ts_name["go2_ts"]
        go2_ee_name["go2_ee"]
        go2_cts_name["go2_cts"]
        go2_dreamwaq_name["go2_dreamwaq"]
        go2_cat_name["go2_cat"]
        tron1_pf_name["tron1_pf"]
        tron1_pf_ee_name["tron1_pf_ee"]
        tron1_sf_name["tron1_sf"]
    end

    g1_name --> g1_tuple["(G1Robot,<br/>G1RoughCfg,<br/>G1RoughCfgPPO)"]
    go2_name --> go2_tuple["(GO2,<br/>GO2Cfg,<br/>GO2CfgPPO)"]
    go2_wtw_name --> go2_wtw_tuple["(GO2WTW,<br/>GO2WTWCfg,<br/>GO2WTWCfgPPO)"]
    go2_ts_name --> go2_ts_tuple["(Go2TS,<br/>Go2TSCfg,<br/>Go2TSCfgPPO)"]
    go2_ee_name --> go2_ee_tuple["(Go2EE,<br/>Go2EECfg,<br/>Go2EECfgPPO)"]
    go2_cts_name --> go2_cts_tuple["(Go2CTS,<br/>Go2CTSCfg,<br/>Go2CTSCfgPPO)"]
    go2_dreamwaq_name --> go2_dreamwaq_tuple["(Go2Dreamwaq,<br/>Go2DreamwaqCfg,<br/>Go2DreamwaqCfgPPO)"]
    go2_cat_name --> go2_cat_tuple["(Go2CaT,<br/>Go2CaTCfg,<br/>Go2CaTCfgPPO)"]
    tron1_pf_name --> tron1_pf_tuple["(TRON1PF,<br/>TRON1PFCfg,<br/>TRON1PFCfgPPO)"]
    tron1_pf_ee_name --> tron1_pf_ee_tuple["(TRON1PF_EE,<br/>TRON1PF_EECfg,<br/>TRON1PF_EECfgPPO)"]
    tron1_sf_name --> tron1_sf_tuple["(TRON1SF,<br/>TRON1SFCfg,<br/>TRON1SFCfgPPO)"]
```

**Commented-Out Registrations** (in codebase but not active):
- `go2_nav`: GO2Nav environment with depth camera base class
- `go2_ts_depth`: Go2TSDepth extending GO2Nav with teacher-student
- `go2_sysid`: System identification variant
- `bipedal_walker`: Custom 10-DOF biped

Sources: [legged_gym/envs/__init__.py:83-96](), [legged_gym/utils/task_registry.py]()

---

## Environment Summary Table

| Task Name | Environment Class | DOF | Obs Dim | Privileged Obs Dim | Action Dim | RL Method | Platform |
|---|---|---|---|---|---|---|---|
| `g1` | `G1Robot` | 12/29 | varies | varies | 12/29 | Base PPO | Unitree G1 |
| `go2` | `GO2` | 12 | 45 | None | 12 | Base PPO | Unitree Go2 |
| `go2_wtw` | `GO2WTW` | 12 | 61 | 94 | 12 | Periodic Gait | Unitree Go2 |
| `go2_ts` | `Go2TS` | 12 | 45 × 20 | 94 | 12 | Teacher-Student | Unitree Go2 |
| `go2_ee` | `Go2EE` | 12 | 45 × 20 | 67 | 12 | Explicit Estimator | Unitree Go2 |
| `go2_cts` | `Go2CTS` | 12 | varies | varies | 12 | Concurrent T-S | Unitree Go2 |
| `go2_dreamwaq` | `Go2Dreamwaq` | 12 | varies | varies | 12 | DreamWaQ | Unitree Go2 |
| `go2_cat` | `Go2CaT` | 12 | 45 | None | 12 | Constraints-as-Terminations | Unitree Go2 |
| `tron1_pf` | `TRON1PF` | 6 | 27 | None | 6 | Base PPO | TRON1 |
| `tron1_pf_ee` | `TRON1PF_EE` | 6 | 27 × 5 | 17 | 6 | Explicit Estimator | TRON1 |
| `tron1_sf` | `TRON1SF` | 8 | 33 | None | 8 | Base PPO | TRON1 |

**Notes:**
- **Obs Dim**: Observation vector size. `× N` denotes frame stacking (history length N).
- **Privileged Obs Dim**: Critic observation size for asymmetric training. `None` = symmetric actor-critic.
- **DOF**: Degrees of freedom (actuated joints).
- **Action Dim**: Size of action vector (typically equals DOF).

**Inactive registrations** (defined but commented out):
- `go2_nav`, `go2_ts_depth`: Depth camera navigation variants
- `go2_sysid`: System identification method
- `bipedal_walker`: Custom 10-DOF biped

Sources: [legged_gym/envs/__init__.py:83-96](), [README.md:22-34]()

---

## Go2 Quadruped Environments

The Unitree Go2 is a 12-DOF quadruped robot with 8 environment variants, each implementing a distinct RL training methodology. All variants share:
- Same URDF asset: `resources/robots/go2/urdf/go2.urdf`
- 12 actuated joints: `[FL/FR/RL/RR]_hip_joint`, `[FL/FR/RL/RR]_thigh_joint`, `[FL/FR/RL/RR]_calf_joint`
- 4 feet bodies for contact detection: `[FL/FR/RL/RR]_foot`
- Common control parameters: 50 Hz policy frequency (dt=0.02s), action scale 0.25

**Registered GO2 Tasks**

| Task Name | Class | Key Features | Paper Reference |
|---|---|---|---|
| `go2` | `GO2` | Vanilla PPO, 45-dim observations, velocity tracking | — |
| `go2_wtw` | `GO2WTW` | Periodic gait rewards, 4 gait types (trot/pronk/pace/bound), behavior parameter curriculum, 61-dim obs with clock inputs | [Walk These Ways](https://arxiv.org/abs/2011.01387) |
| `go2_ts` | `Go2TS` | Teacher-student, 20-frame history stacking (45×20=900 dim), 94-dim privileged critic obs | [Rapid Locomotion via RL](https://agility.csail.mit.edu/) |
| `go2_ee` | `Go2EE` | Explicit estimator network, 20-frame history, 24-dim estimator labels (lin_vel, contacts, feet positions) | [Concurrent Training](https://arxiv.org/abs/2202.05481) |
| `go2_cts` | `Go2CTS` | Concurrent teacher-student roles in same simulation, progressive curriculum | [CTS](https://clearlab-sustech.github.io/concurrentTS/) |
| `go2_dreamwaq` | `Go2Dreamwaq` | VAE terrain imagination, implicit terrain representation, next-state prediction buffers | [DreamWaQ](https://arxiv.org/abs/2301.10602) |
| `go2_cat` | `Go2CaT` | Constraint classification (soft/hard/style), ConstraintManager with Polyak-averaged running maxima, termination probabilities | [CaT](https://constraints-as-terminations.github.io/) |

**Inactive tasks** (commented out):
- `go2_nav`: Base class for depth camera integration, extends `LeggedRobotNav`
- `go2_ts_depth`: Combines teacher-student with depth observations
- `go2_sysid`: System identification for learning robot dynamics

For implementation details of each variant, see [Go2 Environments](#4.2).

Sources: [legged_gym/envs/__init__.py:37-92](), [README.md:22-34]()

---

## TRON1 Biped Environments

TRON1 is a bipedal robot with two hardware configurations differing in foot design and joint count. Both variants use alternating gait patterns with sit-pose initialization and periodic gait rewards.

**Hardware Variants**

| Configuration | DOF | Joints | Foot Type | Contact Bodies |
|---|---|---|---|---|
| **Point Foot (PF)** | 6 | `[L/R]_hip_roll`, `[L/R]_hip_pitch`, `[L/R]_knee` | Point contact | `[L/R]_foot` |
| **Sole Foot (SF)** | 8 | PF joints + `[L/R]_ankle_pitch` | Flat sole | `[L/R]_foot` |

**Registered TRON1 Tasks**

| Task Name | Class | Obs Dim | Init Strategy | RL Method | Real Robot Demo |
|---|---|---|---|---|---|
| `tron1_pf` | `TRON1PF` | 27 | Sit pose (70% prob) | Base PPO | — |
| `tron1_pf_ee` | `TRON1PF_EE` | 27 × 5 | Sit pose (70% prob) | Explicit Estimator | [Video](https://www.bilibili.com/video/BV1MdePzcEvk/) |
| `tron1_sf` | `TRON1SF` | 33 | Sit pose (70% prob) | Base PPO | — |

**Key Features:**
- **Sit pose initialization**: 70% of episodes start from a sitting configuration to encourage robust stand-up transitions
- **Periodic gait rewards**: Phase-based reward modulation for alternating left/right foot contact patterns
- **5-10 frame history stacking**: TRON1PF uses 5 frames, TRON1SF uses 10 frames for temporal context
- **Asymmetric observation in EE variant**: TRON1PF_EE maintains 17-dim privileged observations and 24-dim estimator labels

For detailed configuration parameters and reward structures, see [TRON1 Environments](#4.3).

Sources: [legged_gym/envs/__init__.py:64-75](), [README.md:44-45]()

---

## G1 Humanoid Environment

The Unitree G1 humanoid has two DOF configurations (12-DOF lower body, 29-DOF full body) with rough terrain locomotion capabilities.

| Task Name | Class | DOF Options | Key Features |
|---|---|---|---|
| `g1` | `G1Robot` | 12 or 29 | Multiple motor specifications (100, 120, 150W), DeepMimic integration, rough terrain curriculum |

**Motor Variants:**
- **g1_100w**: 12-DOF lower body, 100W motors
- **g1_120w**: 12-DOF lower body, 120W motors  
- **g1_150w**: 29-DOF full body, 150W motors with arm control

**DeepMimic Integration:** G1 supports motion imitation tasks using reference trajectories. The environment tracks key body points for mimicking human motion data.

For detailed configuration, see [G1 Humanoid](#4.4).

Sources: [legged_gym/envs/__init__.py:74-76](), [README.md:46]()

---

## Inactive Environment Definitions

The following environments are implemented in the codebase but have their registrations commented out:

| Class | File Path | Description |
|---|---|---|
| `BipedalWalker` | `bipedal_walker/bipedal_walker.py` | 10-DOF custom biped with specialized termination logic |
| `GO2Nav` | `go2/go2_nav/go2_nav.py` | Base class adding depth camera buffer management to GO2 |
| `Go2TSDepth` | `go2/go2_ts_depth/go2_ts_depth.py` | Teacher-student with depth camera observations |
| `Go2SysId` | `go2/go2_sysid/` | System identification for learning robot dynamics parameters |

These can be activated by uncommenting their registration calls in [legged_gym/envs/__init__.py:89-96]().

Sources: [legged_gym/envs/__init__.py:89-96]()

---

## Configuration Pattern

Every environment follows the same two-class configuration pattern, inherited from `LeggedRobotCfg` and `LeggedRobotCfgPPO`:

- **`<Robot>Cfg`** — extends `LeggedRobotCfg`: sets physics parameters, reward scales, observation dimensions, terrain type, domain randomization ranges, and asset paths.
- **`<Robot>CfgPPO`** — extends `LeggedRobotCfgPPO`: sets `runner_class_name`, `policy_class_name`, `algorithm_class_name`, and hyperparameters used by the training runner.

The base config classes are defined in [legged_gym/envs/base/legged_robot_config.py:3-322]().

For a full reference of all configuration fields, see [Configuration Reference](#7).

Sources: [legged_gym/envs/base/legged_robot_config.py:1-322](), [legged_gym/envs/__init__.py:83-96]()

---

