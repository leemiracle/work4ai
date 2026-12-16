<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · extra page MyoChallenge Environments · fetched 2026-11-13 -->

# MyoChallenge Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/arm/myoarm_relocate.xml](robohive/envs/myo/assets/arm/myoarm_relocate.xml)
- [robohive/envs/myo/assets/leg/myolegs_chasetag.xml](robohive/envs/myo/assets/leg/myolegs_chasetag.xml)
- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myochallenge/__init__.py](robohive/envs/myo/myochallenge/__init__.py)
- [robohive/envs/myo/myochallenge/baoding_v1.py](robohive/envs/myo/myochallenge/baoding_v1.py)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myochallenge/relocate_v0.py](robohive/envs/myo/myochallenge/relocate_v0.py)
- [robohive/envs/myo/myochallenge/reorient_v0.py](robohive/envs/myo/myochallenge/reorient_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)

</details>



The MyoChallenge environments are a specialized collection of musculoskeletal tasks designed for the NeurIPS MyoChallenge competition series (2022-2023). These environments extend the `BaseV0` musculoskeletal layer to focus on complex dexterous manipulation and agile locomotion under physiological constraints.

## 2023 Challenge: Manipulation and Locomotion

The 2023 suite introduced a multi-phase challenge structure focusing on object relocation with an arm/hand system and a competitive "Chase Tag" task for the musculoskeletal legs.

### RelocateEnvV0 (Manipulation)
The `RelocateEnvV0` task requires a musculoskeletal arm to pick up an object and move it to a target location with a specific orientation.

*   **Implementation**: Inherits from `BaseV0` [robohive/envs/myo/myochallenge/relocate_v0.py:13-13]().
*   **Key Sites**: Uses `S_grasp` (palm), `object_o` (object center), and `target_o` (goal location) for distance calculations [robohive/envs/myo/myochallenge/relocate_v0.py:43-48]().
*   **Randomization**: Supports extensive domain randomization of object mass, friction, and geometry [robohive/envs/myo/myochallenge/relocate_v0.py:149-160]().
*   **Reward Structure**: A weighted sum of `pos_dist` and `rot_dist` [robohive/envs/myo/myochallenge/relocate_v0.py:16-19](). It includes a `solved` key triggered when both position and rotation errors fall below thresholds (`pos_th`, `rot_th`) [robohive/envs/myo/myochallenge/relocate_v0.py:105-105]().

### ChaseTagEnvV0 (Locomotion)
The `ChaseTagEnvV0` is a high-level environment where a musculoskeletal agent interacts with a `ChallengeOpponent` in a shared arena.

*   **Task Modes**: Supports `CHASE` (agent pursues opponent) and `EVADE` (agent flees from opponent) [robohive/envs/myo/myochallenge/chasetag_v0.py:29-32]().
*   **Terrain Generation**: Utilizes MuJoCo `hfield` [robohive/envs/myo/assets/leg/myolegs_chasetag.xml:17-17]() to generate `FLAT`, `HILLY`, or `ROUGH` terrains [robohive/envs/myo/myochallenge/chasetag_v0.py:19-23]().
*   **Data Flow**: The environment manages the physics for the musculoskeletal agent while manually updating the `mocap` position of the opponent based on its AI mode [robohive/envs/myo/myochallenge/chasetag_v0.py:88-108]().

**Sources**: [robohive/envs/myo/myochallenge/relocate_v0.py:1-113](), [robohive/envs/myo/myochallenge/chasetag_v0.py:1-180](), [robohive/envs/myo/myochallenge/__init__.py:7-127]().

---

## Opponent AI and Terrain Systems

The Locomotion track features a dynamic opponent and procedurally generated heightfields.

### ChallengeOpponent Behavior
The `ChallengeOpponent` class implements several behavior modes to provide a curriculum for the agent.

| Mode | Behavior Description | Code Reference |
| :--- | :--- | :--- |
| `static_stationary` | Opponent remains at a fixed coordinate (0, -5, 0). | [robohive/envs/myo/myochallenge/chasetag_v0.py:169-171]() |
| `stationary` | Opponent stays at its spawn location with zero velocity. | [robohive/envs/myo/myochallenge/chasetag_v0.py:134-135]() |
| `random` | Opponent moves using a `pink.ColoredNoiseProcess`. | [robohive/envs/myo/myochallenge/chasetag_v0.py:137-138]() |
| `chase_player` | Opponent calculates a vector toward the agent's pelvis and moves to intercept. | [robohive/envs/myo/myochallenge/chasetag_v0.py:140-141]() |

### Terrain Implementation
Terrains are managed via `hills_range`, `rough_range`, and `relief_range` parameters in the environment registration [robohive/envs/myo/myochallenge/__init__.py:96-98](). The `myo_relief.npy` file provides a pre-computed heightmap for complex navigation [robohive/envs/myo/assets/myo_relief.npy:1-3]().

**Locomotion System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent (Musculoskeletal)"]
        B["Opponent AI"]
        C["Terrain Surface"]
    end

    subgraph "Code Entity Space"
        A -->|"Inherits"| D["ChaseTagEnvV0"]
        D -->|"Uses"| E["ChallengeOpponent"]
        D -->|"Loads"| F["myolegs_chasetag.xml"]
        E -->|"Samples"| G["pink.ColoredNoiseProcess"]
        F -->|"Defines"| H["hfield: terrain"]
        H -->|"Loads Data"| I["myo_relief.npy"]
    end
```
**Sources**: [robohive/envs/myo/myochallenge/chasetag_v0.py:34-180](), [robohive/envs/myo/assets/leg/myolegs_chasetag.xml:17-23](), [robohive/envs/myo/myochallenge/__init__.py:64-127]().

---

## 2022 Challenge: Dexterous Manipulation

The 2022 suite focused on the `MyoHand` model, emphasizing fine motor control and object orientation.

### BaodingV1
A task requiring the hand to rotate two Baoding balls in the palm without dropping them.
*   **Task Choices**: `HOLD`, `BAODING_CW` (Clockwise), and `BAODING_CCW` (Counter-Clockwise) [robohive/envs/myo/myochallenge/baoding_v1.py:14-20]().
*   **Trajectory**: The environment generates a circular `goal_trajectory` for the balls to follow [robohive/envs/myo/myochallenge/baoding_v1.py:79-79]().
*   **Observation**: Includes positions and translational velocities for both balls (`object1_pos`, `object2_pos`, `object1_velp`, `object2_velp`) [robohive/envs/myo/myochallenge/baoding_v1.py:24-30]().

### DieReorientV0
A task focusing on reorienting a die to a target pose.
*   **Implementation**: `ReorientEnvV0` [robohive/envs/myo/myochallenge/reorient_v0.py:13-13]().
*   **Goal Logic**: Uses `goal_pos` and `goal_rot` to set target sites in MuJoCo [robohive/envs/myo/myochallenge/reorient_v0.py:33-34]().
*   **Success Metric**: Requires `pos_dist < pos_th` and `rot_dist < rot_th` [robohive/envs/myo/myochallenge/reorient_v0.py:114-114]().

**Manipulation Data Flow**
```mermaid
graph LR
    subgraph "Logic"
        R["ReorientEnvV0"]
        B["BaodingEnvV1"]
    end

    subgraph "MuJoCo Data (sim.data)"
        Q["qpos[:-6] (Hand Joints)"]
        OBJ["site_xpos (Object)"]
        TARG["site_xpos (Target)"]
    end

    R -->|"get_obs_dict"| Q
    R -->|"get_obs_dict"| OBJ
    B -->|"step"| TARG
    TARG -->|"update"| B
```
**Sources**: [robohive/envs/myo/myochallenge/baoding_v1.py:1-152](), [robohive/envs/myo/myochallenge/reorient_v0.py:1-121](), [robohive/envs/myo/myochallenge/__init__.py:130-170]().

---

## Environment Registration and Variants

Environments are registered with specific difficulty phases (P1, P2) and evaluation configurations.

| Env ID | Entry Point | Key Characteristics |
| :--- | :--- | :--- |
| `myoChallengeRelocateP1-v0` | `relocate_v0:RelocateEnvV0` | Fixed object size/mass, limited target range. |
| `myoChallengeRelocateP2-v0` | `relocate_v0:RelocateEnvV0` | Randomized object mass (50-200g), friction, and geometry. |
| `myoChallengeChaseTagP2-v0` | `chasetag_v0:ChaseTagEnvV0` | Random terrain, randomized opponent policies (static, stationary, random). |
| `myoChallengeChaseTagP2eval-v0` | `chasetag_v0:ChaseTagEnvV0` | Evaluation variant with `repeller_opponent` and higher velocity ranges. |

**Sources**: [robohive/envs/myo/myochallenge/__init__.py:7-170](), [robohive/tests/test_myo.py:19-21]().

---

