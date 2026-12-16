<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 3 Core Concepts · fetched 2026-11-24 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/rlds_types.py](rlds/rlds_types.py)
- [rlds/transformations/dataset_truncate.py](rlds/transformations/dataset_truncate.py)

</details>



This page explains the fundamental data structures and concepts in RLDS. It covers the hierarchical Episode-Step structure, the semantics of core fields, and the alignment conventions used throughout the library.

For detailed documentation of all fields and their types, see [Data Structures](#3.1). For information about metadata standards, see [Metadata Standards](#3.2). For practical usage of these concepts, see [Quick Start Tutorial](#2.2).

## Hierarchical Dataset Structure

RLDS datasets are structured as a two-level hierarchy: a dataset of **Episodes**, where each episode contains a nested dataset of **Steps**. This structure reflects the episodic nature of reinforcement learning, where an agent interacts with an environment in discrete episodes, and each episode consists of a sequence of timesteps.

```mermaid
graph TD
    Dataset["tf.data.Dataset<br/>of Episodes"]
    Episode1["Episode 1<br/>(Dictionary)"]
    Episode2["Episode 2<br/>(Dictionary)"]
    Episode3["Episode 3<br/>(Dictionary)"]
    
    Steps1["STEPS: tf.data.Dataset"]
    Meta1["Metadata Fields<br/>episode_id, agent_id, etc."]
    
    Step1["Step 1<br/>(Dictionary)"]
    Step2["Step 2<br/>(Dictionary)"]
    Step3["Step 3<br/>(Dictionary)"]
    
    StepFields["is_first, is_last<br/>observation, action<br/>reward, discount<br/>is_terminal"]
    
    Dataset --> Episode1
    Dataset --> Episode2
    Dataset --> Episode3
    
    Episode1 --> Steps1
    Episode1 --> Meta1
    
    Steps1 --> Step1
    Steps1 --> Step2
    Steps1 --> Step3
    
    Step2 --> StepFields
```

**Sources:** [README.md:59-116](), [rlds/rlds_types.py:34-44]()

## Episode Structure

An Episode is represented as a Python dictionary with two categories of content:

1. **Required field:** `STEPS` - A `tf.data.Dataset` containing the sequence of steps
2. **Metadata fields:** User-defined fields providing context about the episode

```mermaid
graph LR
    Episode["Episode Dictionary"]
    StepsField["'steps' key<br/>(STEPS constant)"]
    StepsDataset["tf.data.Dataset<br/>of Step dictionaries"]
    MetadataFields["Optional metadata<br/>episode_id<br/>agent_id<br/>environment_config<br/>experiment_id<br/>invalid"]
    
    Episode --> StepsField
    Episode --> MetadataFields
    StepsField --> StepsDataset
```

The `build_episode()` function creates episodes by combining a steps dataset with metadata:

```python
# From rlds_types.py
def build_episode(
    steps: Union[List[Any], tf.data.Dataset],
    metadata: Dict[str, Any]) -> Episode
```

**Sources:** [README.md:64-89](), [rlds/rlds_types.py:118-138]()

## Step Structure

A Step is a dictionary representing a single timestep in an episode. It contains information about the observation, action taken, and resulting reward at that timestep.

### Mandatory Fields

Every step **must** contain these two boolean fields:

| Field | Constant | Description |
|-------|----------|-------------|
| `is_first` | `IS_FIRST` | True if this is the first step of an episode (initial state) |
| `is_last` | `IS_LAST` | True if this is the last step of an episode |

### Optional Fields

Steps typically contain these fields, though they are not strictly required:

| Field | Constant | Description |
|-------|----------|-------------|
| `observation` | `OBSERVATION` | Current state/observation |
| `action` | `ACTION` | Action taken in this state |
| `reward` | `REWARD` | Reward received after applying the action |
| `discount` | `DISCOUNT` | Discount factor (gamma) |
| `is_terminal` | `IS_TERMINAL` | True if observation is a terminal state |

**Sources:** [README.md:90-116](), [rlds/rlds_types.py:21-31]()

## Field Semantics and Episode Termination

Understanding the semantics of `is_first`, `is_last`, and `is_terminal` is critical for correctly processing RLDS datasets.

```mermaid
graph TD
    subgraph "Normal Episode (Terminal)"
        T1["Step 1<br/>is_first=True<br/>is_last=False<br/>is_terminal=False"]
        T2["Step 2<br/>is_first=False<br/>is_last=False<br/>is_terminal=False"]
        T3["Step 3 (Terminal)<br/>is_first=False<br/>is_last=True<br/>is_terminal=True"]
        
        T1 -->|"action, reward valid"| T2
        T2 -->|"action, reward valid"| T3
        T3 -.->|"action, reward INVALID"| T3_Note["Final observation only<br/>No meaningful action/reward"]
    end
    
    subgraph "Truncated Episode"
        Tr1["Step 1<br/>is_first=True<br/>is_last=False<br/>is_terminal=False"]
        Tr2["Step 2<br/>is_first=False<br/>is_last=False<br/>is_terminal=False"]
        Tr3["Step 3 (Truncated)<br/>is_first=False<br/>is_last=True<br/>is_terminal=False"]
        
        Tr1 -->|"action, reward valid"| Tr2
        Tr2 -->|"action, reward valid"| Tr3
        Tr3 -.->|"action, reward may be invalid"| Tr3_Note["Episode cut off<br/>Not a natural ending"]
    end
```

### Terminal Episodes

When `is_terminal=True`, the step contains a **final state** where:
- The observation represents the terminal state (may be meaningless depending on environment)
- `action`, `reward`, and `discount` are **invalid** and should be ignored
- This is the natural ending of the episode

### Truncated Episodes

When `is_last=True` but `is_terminal=False`, the episode was **truncated**:
- The episode was cut off before reaching a natural terminal state
- Depending on the environment, `action`, `reward`, and `discount` may or may not be valid
- Common causes: time limits, preemption, or episode length constraints

**Sources:** [README.md:94-116](), [rlds/rlds_types.py:52-115]()

## Data Alignment Convention

RLDS uses a specific alignment convention that differs from the `dm_env` convention used during data generation. Understanding this is crucial for correctly interpreting the data.

```mermaid
graph LR
    subgraph "dm_env Convention (Generation Time)"
        direction LR
        DM0["(o_0, _, _, _, m_0)"]
        DM1["(o_1, a_0, r_0, d_0, m_1)"]
        DM2["(o_2, a_1, r_1, d_1, m_2)"]
        
        DM0 --> DM1 --> DM2
    end
    
    subgraph "RLDS Convention (Storage/Loading)"
        direction LR
        RL0["(o_0, a_0, r_0, d_0, m_0)"]
        RL1["(o_1, a_1, r_1, d_1, m_1)"]
        RL2["(o_2, a_2, r_2, d_2, m_2)"]
        
        RL0 --> RL1 --> RL2
    end
    
    Transform["Alignment<br/>Transformation"]
    DM0 -.->|"shifts"| Transform
    Transform -.-> RL0
```

In the **dm_env convention**:
- Step `i` contains observation `o_i` paired with the **previous** action `a_{i-1}` and reward `r_{i-1}`
- The first step has no meaningful action/reward (represented as `_`)

In the **RLDS convention**:
- Step `i` contains observation `o_i` paired with the **current** action `a_i` and reward `r_i`
- Action `a_i` is the action taken in state `o_i`, and `r_i` is the resulting reward

This transformation happens automatically when using EnvLogger with the TFDS backend. For manual conversions, the `shift_keys()` function in the transformations module can be used.

**Sources:** [README.md:147-165]()

## Type System

RLDS defines core types in the `rlds_types` module to provide type hints and improve code clarity:

```mermaid
graph TD
    TypeDefs["Type Definitions<br/>rlds_types.py"]
    
    Episode["Episode<br/>Dict[str, Any]"]
    Step["Step<br/>Dict[str, Any]"]
    BatchedStep["BatchedStep<br/>= Step"]
    BatchedEpisode["BatchedEpisode<br/>= Episode"]
    
    FunctionTypes["Function Types"]
    StepFilterFn["StepFilterFn<br/>Callable[[Step], bool]"]
    EpisodeFilterFn["EpisodeFilterFn<br/>Callable[[Episode], bool]"]
    StepsToStepsFn["StepsToStepsFn<br/>Callable[[Dataset], Dataset]"]
    StepMapFn["StepMapFn<br/>Callable[[Step], Step]"]
    
    Constants["Field Name Constants"]
    StepConstants["OBSERVATION<br/>ACTION<br/>REWARD<br/>IS_TERMINAL<br/>IS_FIRST<br/>IS_LAST<br/>DISCOUNT"]
    EpisodeConstants["STEPS"]
    
    TypeDefs --> Episode
    TypeDefs --> Step
    TypeDefs --> BatchedStep
    TypeDefs --> BatchedEpisode
    TypeDefs --> FunctionTypes
    TypeDefs --> Constants
    
    FunctionTypes --> StepFilterFn
    FunctionTypes --> EpisodeFilterFn
    FunctionTypes --> StepsToStepsFn
    FunctionTypes --> StepMapFn
    
    Constants --> StepConstants
    Constants --> EpisodeConstants
```

### Core Types

- **`Episode`**: Type alias for `Dict[str, Any]`, representing an episode dictionary
- **`Step`**: Type alias for `Dict[str, Any]`, representing a step dictionary
- **`BatchedStep`**: Same as `Step`, used when steps are batched
- **`BatchedEpisode`**: Same as `Episode`, used when episodes are batched

### Function Types

These types describe common function signatures used in transformations:

- **`StepFilterFn`**: Takes a step, returns boolean (for filtering)
- **`EpisodeFilterFn`**: Takes an episode, returns boolean (for filtering)
- **`StepsToStepsFn`**: Transforms a steps dataset to another steps dataset
- **`StepMapFn`**: Maps one step to another step

### Constants

String constants are defined to avoid typos and improve IDE support:

```python
# Step field constants
OBSERVATION = 'observation'
ACTION = 'action'
REWARD = 'reward'
IS_TERMINAL = 'is_terminal'
IS_FIRST = 'is_first'
IS_LAST = 'is_last'
DISCOUNT = 'discount'

# Episode field constants
STEPS = 'steps'
```

**Sources:** [rlds/rlds_types.py:17-50]()

## Builder Functions

RLDS provides builder functions to construct well-formed episodes and steps:

### build_step()

Creates a step dictionary with proper structure and validation:

```python
def build_step(
    observation: Optional[Any],
    action: Optional[Any],
    reward: Optional[Any],
    discount: Optional[Any],
    is_terminal: Optional[Union[List[bool], bool]],
    is_first: Union[List[bool], bool],
    is_last: Union[List[bool], bool],
    metadata: Optional[Dict[str, Any]] = None) -> Step
```

This function:
- Ensures `is_first` and `is_last` are always present
- Includes only non-None fields
- Validates that metadata doesn't conflict with core step fields
- Accepts list types to support batched data

### build_episode()

Creates an episode dictionary with steps and metadata:

```python
def build_episode(
    steps: Union[List[Any], tf.data.Dataset],
    metadata: Dict[str, Any]) -> Episode
```

This function:
- Combines a steps dataset with metadata
- Validates that metadata doesn't use the reserved `STEPS` key
- Returns a properly structured episode dictionary

**Sources:** [rlds/rlds_types.py:52-138]()

## Validation Functions

RLDS provides validation to ensure datasets conform to the expected structure:

```mermaid
graph TD
    ValidateDataset["is_valid_rlds_dataset()<br/>validates episodes dataset"]
    ValidateSteps["_is_valid_steps_dataset()<br/>validates steps dataset"]
    
    CheckEpisode["Checks episode has<br/>STEPS field"]
    CheckFields["Checks steps have<br/>all CORE_STEP_FIELDS"]
    
    CoreFields["CORE_STEP_FIELDS:<br/>OBSERVATION<br/>ACTION<br/>REWARD<br/>IS_TERMINAL<br/>IS_FIRST<br/>IS_LAST<br/>DISCOUNT"]
    
    ValidateDataset --> CheckEpisode
    CheckEpisode --> ValidateSteps
    ValidateSteps --> CheckFields
    CheckFields --> CoreFields
```

- **`is_valid_rlds_dataset(dataset)`**: Validates that a dataset is a proper RLDS episodes dataset by checking:
  - Each episode has a `STEPS` field
  - The steps dataset is valid (has all core fields)

- **`_is_valid_steps_dataset(dataset)`**: Validates a steps dataset by checking:
  - Each step contains all fields in `CORE_STEP_FIELDS`

Note: These validators check for the **presence** of all core fields, not whether they are semantically required. In practice, some fields like `observation` or `action` may be None in certain steps (e.g., terminal steps).

**Sources:** [rlds/rlds_types.py:30-168]()

## Summary

The RLDS core concepts can be summarized as:

1. **Hierarchical Structure**: Episodes contain Steps, both represented as dictionaries
2. **Mandatory Step Fields**: `is_first` and `is_last` identify step positions in episodes
3. **Field Semantics**: `is_terminal` distinguishes terminal states from truncated episodes
4. **Alignment Convention**: RLDS aligns action/reward with the observation they came from, differing from dm_env
5. **Type System**: Type aliases and constants provide clear interfaces and IDE support
6. **Builder Functions**: `build_step()` and `build_episode()` ensure proper structure
7. **Validation**: Helper functions verify dataset conformance to RLDS standards

These concepts form the foundation for all RLDS operations, from dataset creation through transformation and consumption.

**Sources:** [README.md:57-176](), [rlds/rlds_types.py:1-168]()

---

