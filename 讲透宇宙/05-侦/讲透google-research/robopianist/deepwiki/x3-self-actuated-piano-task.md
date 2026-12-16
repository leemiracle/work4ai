<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · extra page Self-Actuated Piano Task · fetched 2026-11-24 -->

# Self-Actuated Piano Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/self_actuated_piano_env.py](examples/self_actuated_piano_env.py)
- [robopianist/suite/tasks/self_actuated_piano.py](robopianist/suite/tasks/self_actuated_piano.py)

</details>



The Self-Actuated Piano Task is the most basic task in the RoboPianist benchmarking suite. Unlike more complex tasks that involve shadow hands (see [Piano with Shadow Hands Task](#2.3.2)), this task directly actuates piano keys to play a given MIDI file. This provides a simplified environment for testing algorithms or serving as a baseline before moving to the more complex dexterous manipulation tasks.

## Overview

The Self-Actuated Piano Task is implemented as a `SelfActuatedPiano` class that inherits from `PianoOnlyTask`. It creates an environment where an agent directly controls the piano keys and sustain pedal to recreate a target musical piece defined by a MIDI file.

```mermaid
classDiagram
    class "composer::Task" {
        <<interface>>
        +get_reward()
    }
    class "PianoOnlyTask" {
        -arena: Arena
        -piano: Piano
        +get_reward()
    }
    class "SelfActuatedPiano" {
        -midi: MidiFile
        -n_steps_lookahead: int
        -reward_fn: CompositeReward
        -initial_midi: MidiFile
        -notes: List[List[PianoNote]]
        -sustains: List[bool]
        -t_idx: int
        -goal_state: ndarray
        +get_reward()
        +action_spec()
        +before_step()
        +after_step()
    }
    
    "composer::Task" <|-- "PianoOnlyTask"
    "PianoOnlyTask" <|-- "SelfActuatedPiano"
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:73-74](), [robopianist/suite/tasks/self_actuated_piano.py:98-99]()

## Task Components

### Core Components

```mermaid
flowchart TB
    M["MidiFile"] --> |"provides note sequence"| S["SelfActuatedPiano"]
    S --> |"contains"| P["Piano Model"]
    S --> |"uses"| R["CompositeReward"]
    R --> |"computes"| KPR["key_press_reward"]
    S --> |"produces"| O["Observables"]
    O --> |"includes"| O1["piano.activation"]
    O --> |"includes"| O2["piano.sustain_activation"]
    O --> |"includes"| O3["goal state"]
    S --> |"takes"| A["Actions"]
    A --> |"controls"| K["Piano Keys"]
    A --> |"controls"| SP["Sustain Pedal"]
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:73-115](), [robopianist/suite/tasks/self_actuated_piano.py:230-243]()

The Self-Actuated Piano Task consists of several key components:

1. **MIDI Processing**: The task takes a MIDI file as input and converts it to a sequence of notes and sustain pedal states.
2. **Piano Model**: An actuated piano model where keys can be directly controlled via actions.
3. **Reward System**: A reward function that evaluates how well the agent is reproducing the target piece.
4. **Observation System**: Provides observations of the current piano state and future target notes.

### Action and Observation Space

```mermaid
flowchart LR
    subgraph "Action Space"
        K["Piano Keys\n(one value per key)"]
        S["Sustain Pedal\n(single value)"]
    end
    
    subgraph "Observation Space"
        PA["Piano Activation\n(current key states)"]
        SA["Sustain Activation\n(current pedal state)"]
        GS["Goal State\n(current + future targets)"]
    end
    
    subgraph "Environment"
        PC["Piano Controller"]
    end
    
    K --> PC
    S --> PC
    PC --> PA
    PC --> SA
    GS --> Agent
    PA --> Agent
    SA --> Agent
    Agent --> K
    Agent --> S
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:180-189](), [robopianist/suite/tasks/self_actuated_piano.py:230-243]()

- **Action Space**: The action space consists of continuous values for each piano key and the sustain pedal. For keys, values typically range from minimum to maximum activation levels. For the sustain pedal, values range from 0.0 (released) to 1.0 (pressed).

- **Observation Space**: The observation space includes:
  - Current activation state of all piano keys
  - Current state of the sustain pedal
  - Goal state for the current timestep and `n_steps_lookahead` future timesteps

## Implementation Details

### Task Initialization

The `SelfActuatedPiano` task is initialized with several parameters:

- `midi`: The MIDI file to be played
- `n_steps_lookahead`: Number of future timesteps to include in the goal state observation
- `trim_silence`: Whether to remove leading silence from the MIDI file
- `reward_type`: The reward function to use (NEGATIVE_XENT or NEGATIVE_L2)
- `augmentations`: Optional variations to apply to the MIDI file at episode initialization

```python
self_actuated_piano = SelfActuatedPiano(
    midi=music.load("TwinkleTwinkleRousseau"),
    n_steps_lookahead=0,
    trim_silence=True,
    reward_type=RewardType.NEGATIVE_L2,
)
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:76-96](), [examples/self_actuated_piano_env.py:38-44]()

### Episode Lifecycle

```mermaid
flowchart TB
    Init["initialize_episode()"] --> |"reset task state"| Reset["reset quantities\nreset trajectory"]
    Reset --> BeforeStep["before_step()"]
    BeforeStep --> |"apply action to piano"| Physics["MuJoCo Physics Step"]
    Physics --> AfterStep["after_step()"]
    AfterStep --> |"increment time index\nupdate goal state"| Reward["get_reward()"]
    Reward --> |"compute reward"| Term{"should_terminate_episode()"}
    Term --> |"yes"| End["End Episode"]
    Term --> |"no"| BeforeStep
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:136-174]()

The task follows the standard dm_control composer lifecycle:

1. `initialize_episode`: Resets the task state and potentially applies MIDI augmentations
2. `before_step`: Applies the agent's action to the piano
3. MuJoCo physics simulation step
4. `after_step`: Updates the task state (time index and goal state)
5. `get_reward`: Computes the reward based on how well the action matched the goal
6. `should_terminate_episode`: Checks if the episode should end (when the MIDI file is complete)

### Reward Computation

The task offers two reward functions:

1. `negative_binary_cross_entropy`: Computes the negative binary cross-entropy between the actual piano key activations and the target activations.
2. `negative_l2_distance`: Computes the negative L2 distance between the actual piano key activations and the target activations.

Both reward functions aim to minimize the difference between the agent's actions and the target notes, with higher values indicating better performance.

Sources: [robopianist/suite/tasks/self_actuated_piano.py:38-70](), [robopianist/suite/tasks/self_actuated_piano.py:203-208]()

### Goal State Management

The task maintains a goal state that represents the target notes for the current timestep and optional future timesteps. This goal state is updated after each step and provided as an observation to the agent.

```mermaid
flowchart LR
    MIDI["MIDI File"] --> |"convert"| NT["NoteTrajectory"]
    NT --> |"extract"| NL["Notes List"]
    NT --> |"extract"| SL["Sustains List"]
    NL --> |"index by time"| GS["Goal State"]
    SL --> |"index by time"| GS
    GS --> |"observe"| Agent["Agent"]
    Agent --> |"generate"| Action["Action"]
    Action --> |"compare with"| GS
    GS --> |"compute"| Reward["Reward"]
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:127-132](), [robopianist/suite/tasks/self_actuated_piano.py:210-229]()

The goal state construction works as follows:

1. The MIDI file is converted to a `NoteTrajectory` containing a sequence of notes and sustain states
2. At each timestep, the task extracts the target notes for the current timestep and `n_steps_lookahead` future timesteps
3. This goal state is provided as an observation to the agent
4. The reward is computed by comparing the agent's action with the current timestep's goal state

## Usage Example

Here's how to create and use a Self-Actuated Piano environment:

```python
# Create a task
task = self_actuated_piano.SelfActuatedPiano(
    midi=music.load("TwinkleTwinkleRousseau", stretch=1.0, shift=0),
    change_color_on_activation=True,
    trim_silence=True,
    control_timestep=0.01,
)

# Create an environment
env = composer_utils.Environment(
    recompile_physics=False, task=task, strip_singleton_obs_buffer_dim=True
)

# Add evaluation wrapper
env = MidiEvaluationWrapper(env)

# Reset and get first observation
timestep = env.reset()

# Oracle policy that perfectly plays the piano
class Oracle:
    def __call__(self, timestep):
        goal = timestep.observation["goal"][:task.piano.n_keys]
        key_idxs = np.flatnonzero(goal)
        action = action_spec.minimum.copy()
        action[key_idxs] = action_spec.maximum[key_idxs]
        action[-1] = timestep.observation["goal"][-1]  # Sustain pedal
        return action

policy = Oracle()

# Run the environment
while not timestep.last():
    action = policy(timestep)
    timestep = env.step(action)
```

Sources: [examples/self_actuated_piano_env.py:38-106]()

## Integration with RoboPianist

The Self-Actuated Piano Task serves as the simplest task in the RoboPianist benchmark suite. It provides a baseline for comparison with more complex tasks that involve dexterous manipulation with shadow hands.

```mermaid
flowchart TB
    subgraph "Task Hierarchy"
        CT["composer::Task"] --> POT["PianoOnlyTask"]
        POT --> SAP["SelfActuatedPiano"]
        POT --> PT["PianoTask"]
        PT --> PWSH["PianoWithShadowHands"]
        PT --> PWOSH["PianoWithOneShadowHand"]
    end
    
    subgraph "Increasing Complexity"
        direction LR
        SAP2["SelfActuatedPiano\n(Direct key actuation)"] --> PWOSH2["PianoWithOneShadowHand\n(Single hand control)"] --> PWSH2["PianoWithShadowHands\n(Bimanual control)"]
    end
```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:73-74]()

Key properties that differentiate the Self-Actuated Piano Task:

1. **Direct actuation**: Piano keys are directly controlled, without the need to control robotic hands
2. **Lower dimensionality**: The action space only includes the piano keys and sustain pedal, making it much smaller than tasks with shadow hands
3. **Baseline performance**: It represents the theoretical best performance achievable, since there are no physical constraints on pressing keys simultaneously

## Benefits and Use Cases

The Self-Actuated Piano Task is particularly useful for:

1. **Debugging**: Test reward functions and observation spaces before moving to more complex tasks
2. **Baseline Comparison**: Establish a performance ceiling for more complex tasks
3. **Initial Prototyping**: Develop and test learning algorithms on a simpler version of the task
4. **Educational Purpose**: Understand the basic structure of RoboPianist tasks before diving into more complex ones

Sources: [examples/self_actuated_piano_env.py:15-17](), [robopianist/suite/tasks/self_actuated_piano.py:15-16]()

---

