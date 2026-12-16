<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · extra page Observation and Action Transform Wrappers · fetched 2026-11-13 -->

# Observation and Action Transform Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/agent_indicator.py](pettingzoo/utils/wrappers/agent_indicator.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/color_reduction.py](pettingzoo/utils/wrappers/color_reduction.py)
- [pettingzoo/utils/wrappers/dtype.py](pettingzoo/utils/wrappers/dtype.py)
- [pettingzoo/utils/wrappers/max_observation.py](pettingzoo/utils/wrappers/max_observation.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [pettingzoo/utils/wrappers/rescale_observation.py](pettingzoo/utils/wrappers/rescale_observation.py)
- [pettingzoo/utils/wrappers/reshape.py](pettingzoo/utils/wrappers/reshape.py)
- [pettingzoo/utils/wrappers/scale_action.py](pettingzoo/utils/wrappers/scale_action.py)
- [pettingzoo/utils/wrappers/sticky_action.py](pettingzoo/utils/wrappers/sticky_action.py)
- [test/agent_indicator_test.py](test/agent_indicator_test.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/color_reduction_test.py](test/color_reduction_test.py)
- [test/dtype_test.py](test/dtype_test.py)
- [test/max_observation_test.py](test/max_observation_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)
- [test/pad_observations_test.py](test/pad_observations_test.py)
- [test/rescale_observation_test.py](test/rescale_observation_test.py)
- [test/reshape_test.py](test/reshape_test.py)
- [test/scale_action_test.py](test/scale_action_test.py)
- [test/sticky_action_test.py](test/sticky_action_test.py)

</details>



## Purpose and Scope

This section details the observation, action, and reward transform wrappers provided in `pettingzoo.utils.wrappers` [pettingzoo/utils/wrappers/__init__.py:1-91](). These utility wrappers adapt multi-agent environment spaces and states to match the uniform requirements of standard reinforcement learning algorithms (often ported from SuperSuit). Wrappers are implemented for both the AEC (Agent Environment Cycle) API and the Parallel API, featuring corresponding parallel class variants [docs/api/wrappers/pz_wrappers.md:102-109]().

---

## Observation Transformation Wrappers

Observation wrappers modify agent observations and observation spaces prior to exposing them to user policies. Both AEC and Parallel variants exist for each transformation type [pettingzoo/utils/wrappers/__init__.py:1-52]().

### 1. Padding Observations (`PadObservationsV1` & `PadObservationsParallelV1`)
Pads individual agent observation spaces up to a shared common space based on `possible_agents` [pettingzoo/utils/wrappers/pad_observations.py:85-165](). 
* **Box Spaces:** Computes the maximum shape dimensions across all agent observation spaces and pads arrays with zeros at the end of every axis [pettingzoo/utils/wrappers/pad_observations.py:58-71, 85-92](). Requires identical dtypes and dimensionalities [pettingzoo/utils/wrappers/pad_observations.py:31-40]().
* **Discrete Spaces:** Computes a encompassing `Discrete` range (`min` to `max`), passing observations through unchanged [pettingzoo/utils/wrappers/pad_observations.py:52-56, 88-91]().

### 2. Dtype Conversion (`DtypeObservationV1` & `DtypeObservationParallelV1`)
Casts observations and observation spaces to a target `numpy` data type (e.g., `np.float32`) [test/dtype_test.py:155-175](). Validates bounds and safely converts arrays during `observe()`, `reset()`, and `step()` [test/dtype_test.py:178-211]().

### 3. Reshaping (`ReshapeObservationV1` & `ReshapeObservationParallelV1`)
Reshapes observation arrays and their underlying `Box` spaces to a specified target shape [test/reshape_test.py:170-184](). Preserves per-element bounds by reshaping `low` and `high` arrays directly rather than flattening them [test/reshape_test.py:190-195]().

### 4. Rescaling (`RescaleObservationV1` & `RescaleObservationParallelV1`)
Linearly rescales float `Box` observations from their native `[low, high]` range into a target range (default `[0.0, 1.0]`) [pettingzoo/utils/wrappers/rescale_observation.py:75-152](). Computes arithmetic in `float64` to prevent overflow and clips outputs to guarantee adherence to the rescaled space [pettingzoo/utils/wrappers/rescale_observation.py:44-73]().

### 5. Color Reduction (`ColorReductionObservationV1` & `ColorReductionObservationParallelV1`)
Reduces 3D RGB image observation spaces `(H, W, 3)` down to 2D channels `(H, W)` [pettingzoo/utils/wrappers/color_reduction.py:46-104]().
* **Modes:** Supports `"full"` (grayscale luminance conversion using weights `[0.299, 0.587, 0.114]` cast to `uint8`), `"R"`, `"G"`, and `"B"` (extracting specific channels while preserving input dtype) [pettingzoo/utils/wrappers/color_reduction.py:13-27, 46-52]().

### 6. Maximum Observation (`MaxObservationV1` & `MaxObservationParallelV1`)
Maintains a rolling buffer or stack of recent observations (e.g., frame-stacking via elementwise maximum over consecutive frames) to capture temporal dynamics in environments like Atari [pettingzoo/utils/wrappers/__init__.py:19-22]().

### 7. NaN Zeros (`NanZerosV1` & `NanZerosParallelV1`)
Replaces any `NaN` values present in observation arrays with zeros, ensuring numerical stability for downstream policy gradient algorithms [pettingzoo/utils/wrappers/__init__.py:25-25]().

### 8. Agent Indicators (`AgentIndicatorV1` & `AgentIndicatorParallelV1`)
Appends a one-hot vector or scalar agent identifier directly to agent observation spaces, allowing policies to distinguish between symmetric agents in cooperative/competitive settings [test/agent_indicator_test.py:51-92]().

```mermaid
graph TD
    A[NaturalLanguageObservationSpace] -->|WrappedBy| B[ColorReductionObservationV1]
    B -->|OutputsGrayscale| C[PadObservationsV1]
    C -->|SharedPaddedSpace| D[RescaleObservationV1]
    D -->|NormalizedFloatBox| E[CodeEntitySpace:Box(0.0,1.0)]

    subgraph "Observation Transforms"
    B
    C
    D
    end
```
*Sources: [pettingzoo/utils/wrappers/pad_observations.py:1-130](), [pettingzoo/utils/wrappers/color_reduction.py:46-90](), [pettingzoo/utils/wrappers/rescale_observation.py:75-133]()*

---

## Action Transformation Wrappers

Action wrappers modify the actions passed from agents into the environment, or alter action space definitions.

### 1. Action Space Padding (`PadActionSpaceV1` & `PadActionSpaceParallelV1`)
Pads discrete or continuous action spaces across heterogeneous agents so that all agents share identical action space dimensions and bounds [pettingzoo/utils/wrappers/__init__.py:27-30]().

### 2. Action Scaling (`ScaleActionV1` & `ScaleActionParallelV1`)
Scales continuous action spaces by a multiplicative factor [test/scale_action_test.py:128-144](). When agents submit actions, the wrapper divides incoming actions by the scaling factor before forwarding them to the inner environment [test/scale_action_test.py:188-196]().

### 3. Sticky Actions (`StickyActionV1` & `StickyActionParallelV1`)
Introduces stochastic environment dynamics by repeating an agent's previous action with a given probability (sticky action parameter) instead of executing the newly provided action [pettingzoo/utils/wrappers/__init__.py:49-52]().

```mermaid
graph TD
    A[PolicyActionDict] -->|PassedTo| B[ScaleActionParallelV1]
    B -->|RescaledAction| C[StickyActionParallelV1]
    C -->|StochasticRepeat| D[CodeEntityEnv:ParallelEnv.step]

    subgraph "Action Transforms"
    B
    C
    end
```
*Sources: [pettingzoo/utils/wrappers/__init__.py:45-52](), [test/scale_action_test.py:128-206]()*

---

## Reward Transformation Wrappers

### Clip Reward (`ClipRewardV1` & `ClipRewardParallelV1`)
clips agent reward values elementwise within a specified lower and upper bound (e.g., `[-1.0, 1.0]`) to stabilize value function training in deep reinforcement learning architectures [pettingzoo/utils/wrappers/__init__.py:10-10]().

---

## Wrapper Test Suites

PettingZoo includes comprehensive test modules verifying wrapper correctness against dummy AEC and Parallel environments:
* **Dtype Tests (`test/dtype_test.py`)**: Asserts space casting, observation array dtypes, and reset/step behavior [test/dtype_test.py:153-211]().
* **Rescale Tests (`test/rescale_observation_test.py`)**: Validates boundary scaling, floating-point precision handling (`float32` vs `float64`), and midpoint correctness [test/rescale_observation_test.py:145-208]().
* **Reshape Tests (`test/reshape_test.py`)**: Confirms shape modifications and ensures per-element `Box` bounds are correctly reshaped without collapse [test/reshape_test.py:170-195]().
* **Color Reduction Tests (`test/color_reduction_test.py`)**: Verifies luminance calculation formulas and single-channel extraction (`"R"`, `"G"`, `"B"`) [test/color_reduction_test.py:144-198]().
* **Padding Tests (`test/pad_observations_test.py`)**: Checks uniform shared space generation and zero-padding placement along the tail of array axes [test/pad_observations_test.py:133-204]().
* **Scale Action Tests (`test/scale_action_test.py`)**: Validates action boundary transformations and division logic during environment stepping [test/scale_action_test.py:128-196]().
* **Agent Indicator Tests (`test/agent_indicator_test.py`)**: Asserts correct concatenation of indicator vectors and type-only mode constraints [test/agent_indicator_test.py:51-128]().

*Sources: [test/dtype_test.py:1-213](), [test/rescale_observation_test.py:1-211](), [test/reshape_test.py:1-214](), [test/color_reduction_test.py:1-198](), [test/pad_observations_test.py:1-206](), [test/scale_action_test.py:1-206](), [test/agent_indicator_test.py:1-143]()*

---

