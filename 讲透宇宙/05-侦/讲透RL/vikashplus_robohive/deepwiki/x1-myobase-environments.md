<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · extra page MyoBase Environments · fetched 2026-11-13 -->

# MyoBase Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/hand/myohand_hold.xml](robohive/envs/myo/assets/hand/myohand_hold.xml)
- [robohive/envs/myo/assets/hand/myohand_keyturn.xml](robohive/envs/myo/assets/hand/myohand_keyturn.xml)
- [robohive/envs/myo/assets/hand/myohand_object.xml](robohive/envs/myo/assets/hand/myohand_object.xml)
- [robohive/envs/myo/assets/hand/myohand_pen.xml](robohive/envs/myo/assets/hand/myohand_pen.xml)
- [robohive/envs/myo/assets/hand/myohand_pose.xml](robohive/envs/myo/assets/hand/myohand_pose.xml)
- [robohive/envs/myo/assets/hand/myohand_tabletop.xml](robohive/envs/myo/assets/hand/myohand_tabletop.xml)
- [robohive/envs/myo/myobase/__init__.py](robohive/envs/myo/myobase/__init__.py)
- [robohive/envs/myo/myobase/key_turn_v0.py](robohive/envs/myo/myobase/key_turn_v0.py)
- [robohive/envs/myo/myobase/obj_hold_v0.py](robohive/envs/myo/myobase/obj_hold_v0.py)
- [robohive/envs/myo/myobase/pen_v0.py](robohive/envs/myo/myobase/pen_v0.py)
- [robohive/envs/myo/myobase/pose_v0.py](robohive/envs/myo/myobase/pose_v0.py)
- [robohive/envs/myo/myobase/reach_v0.py](robohive/envs/myo/myobase/reach_v0.py)
- [robohive/envs/myo/myobase/reorient_sar_v0.py](robohive/envs/myo/myobase/reorient_sar_v0.py)
- [robohive/envs/myo/myobase/walk_v0.py](robohive/envs/myo/myobase/walk_v0.py)

</details>



The **MyoBase** suite is a collection of musculoskeletal environments within RoboHive designed to benchmark motor control in physiologically realistic models. It includes a wide range of tasks from simple joint posing and fingertip reaching to complex dexterous manipulation and bipedal locomotion. A key feature of MyoBase is the automated generation of physiological variants (e.g., muscle fatigue or sarcopenia) for every registered task.

## Environment Registration and Variants

MyoBase uses a specialized registration pattern via the `register_env_with_variants` function. This utility not only registers the base environment but also automatically creates variants representing different physiological conditions by modifying the `muscle_condition` keyword argument.

### Physiological Variant Generation
When an environment is registered (e.g., `myoFingerReachFixed-v0`), the following variants are automatically appended to the registry:
*   **Sarcopenia**: Reductions in muscle force and speed (ID prefix: `myoSarc`).
*   **Fatigue**: Dynamic muscle fatigue models (ID prefix: `myoFati`).
*   **Re-afferentation**: Specific to `myoHand` environments, simulating tendon transfer or neural reorganization (ID prefix: `myoReaf`).

**System Registration Flow**
The following diagram illustrates how a single environment definition in `myobase/__init__.py` expands into multiple Gym-registered entities.

Title: MyoBase Registration and Variant Expansion
```mermaid
graph TD
    subgraph "Registration Logic"
        REWV["register_env_with_variants()"]
        REV["register_env_variant()"]
    end

    subgraph "Code Entities"
        init["robohive/envs/myo/myobase/__init__.py"]
        EV["robohive.envs.env_variants"]
        BaseV0["robohive.envs.myo.base_v0:BaseV0"]
    end

    init -- "calls" --> REWV
    REWV -- "1. Base Env" --> GymReg["gym.register()"]
    REWV -- "2. Sarcopenia" --> REV
    REWV -- "3. Fatigue" --> REV
    REWV -- "4. Reafferentation (Hand only)" --> REV
    
    REV -- "Injects 'muscle_condition'" --> GymReg
    GymReg -- "Instantiates" --> BaseV0
```
Sources: [robohive/envs/myo/myobase/__init__.py:14-45](), [robohive/envs/myo/myobase/__init__.py:52-89]()

---

## Upper-Limb and Manipulation Tasks

The manipulation suite covers a hierarchy of complexity, from single-joint control to multi-finger object manipulation.

### Posing and Reaching
*   **ReachEnvV0**: Targets fingertip reaching to 3D spatial goals. It uses `target_reach_range` to define the goal volume [robohive/envs/myo/myobase/reach_v0.py:14-123]().
*   **PoseEnvV0**: Focuses on joint-space control. It supports both fixed and random target joint configurations defined via `target_jnt_range` [robohive/envs/myo/myobase/pose_v0.py:12-115]().
*   **Elbow Environments**: Specialized `PoseEnvV0` instances using the `myoelbow_1dof6muscles.xml` model, including variants with an exoskeleton (`myoElbowPose1D6MExo`) [robohive/envs/myo/myobase/__init__.py:92-156]().

### Dexterous Manipulation
These environments utilize the `MyoHand` model and involve interaction with objects.

| Environment Class | Task Description | Key Observation Keys |
|:---|:---|:---|
| `PenTwirlFixedEnvV0` | Reorienting a pen to a target orientation. | `obj_pos`, `obj_rot`, `obj_des_rot` |
| `KeyTurnEnvV0` | Inserting and rotating a key in a lock. | `key_qpos`, `IFtip_approach`, `THtip_approach` |
| `ObjHoldFixedEnvV0` | Picking up and maintaining a stable hold on an object. | `obj_pos`, `obj_err` |
| `ProprioceptiveEnvV0` | Generalization of dexterity via Synergistic Action Representation (SAR). | `mlen`, `mvel`, `mforce`, `obj_err_rot` |

**Data Flow: Pen Reorientation**
Title: Pen Reorientation Observation and Reward Pipeline
```mermaid
graph LR
    subgraph "Simulation State"
        Sim["MuJoCo Sim"]
        Obj["Object Body"]
        Tar["Target Site"]
    end

    subgraph "PenTwirlFixedEnvV0"
        GetObs["get_obs_dict()"]
        GetRwd["get_reward_dict()"]
    end

    Obj -- "xpos" --> GetObs
    Tar -- "xpos" --> GetObs
    GetObs -- "obj_err_pos" --> GetRwd
    GetObs -- "obj_err_rot" --> GetRwd
    GetRwd -- "rot_align" --> Dense["dense_reward"]
    GetRwd -- "pos_align" --> Dense
```
Sources: [robohive/envs/myo/myobase/pen_v0.py:14-122](), [robohive/envs/myo/myobase/key_turn_v0.py:13-111](), [robohive/envs/myo/myobase/obj_hold_v0.py:13-100](), [robohive/envs/myo/myobase/reorient_sar_v0.py:14-122]()

---

## Locomotion Tasks

Locomotion environments focus on bipedal gait using the MyoLegs model.

### WalkEnvV0
The base walking environment targets forward velocity while maintaining balance.
*   **Observations**: Includes `com_vel` (Center of Mass velocity), `torso_angle`, `feet_heights`, and physiological signals like `muscle_force` [robohive/envs/myo/myobase/walk_v0.py:148-160]().
*   **Rewards**: A multi-component reward function balancing `vel_reward`, `cyclic_hip` (to encourage gait symmetry), and `ref_rot` [robohive/envs/myo/myobase/walk_v0.py:162-168]().

### Terrain and Specialized Locomotion
*   **TerrainEnvV0**: Extends walking to uneven surfaces (HeightFields).
*   **ReachEnvV0 (Locomotion)**: A variation where the leg must reach a specific spatial target with the foot, often used for studying foot placement [robohive/envs/myo/myobase/walk_v0.py:13-108]().

---

## Implementation Details

### Base Class Inheritance
All MyoBase environments inherit from `robohive.envs.myo.base_v0.BaseV0`. This base class handles the musculoskeletal simulation specifics, including muscle actuator dynamics and the injection of physiological conditions [robohive/envs/myo/myobase/walk_v0.py:9-13]().

### Asset Management
Models are loaded from the `simhive/myo_sim/` directory. For example:
*   **Finger**: `myofinger_v0.xml` [robohive/envs/myo/myobase/__init__.py:76-85]().
*   **Hand**: `myohand_assets.xml` and `myohand_body.xml` [robohive/envs/myo/assets/hand/myohand_tabletop.xml:20-48]().
*   **Scene**: Shared components like tables or terrain are included via MuJoCo's `<include>` tag [robohive/envs/myo/assets/hand/myohand_pen.xml:10-11]().

### Reward Structure
Rewards in MyoBase typically follow a weighted sum of dense components, while also providing a `sparse` and `solved` key for evaluation. Common components include:
*   **Alignment**: `pose_dist` or `reach_dist`.
*   **Regularization**: `act_reg` (penalizing high muscle activation) [robohive/envs/myo/myobase/pose_v0.py:103-113]().
*   **Bonus**: Threshold-based rewards for achieving the goal [robohive/envs/myo/myobase/reach_v0.py:97-105]().

Sources: [robohive/envs/myo/myobase/walk_v0.py:1-170](), [robohive/envs/myo/myobase/pose_v0.py:12-161](), [robohive/envs/myo/myobase/reach_v0.py:14-123](), [robohive/envs/myo/assets/hand/myohand_tabletop.xml:1-63]()

---

