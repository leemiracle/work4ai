<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · extra page Piano with One Shadow Hand Task · fetched 2026-11-24 -->

# Piano with One Shadow Hand Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/suite/tasks/piano_with_one_shadow_hand.py](robopianist/suite/tasks/piano_with_one_shadow_hand.py)
- [robopianist/viewer/views.py](robopianist/viewer/views.py)

</details>



This document describes the Piano with One Shadow Hand Task, an intermediate-level task in the RoboPianist benchmarking suite. In this task, a single robotic shadow hand (either left or right) plays a piano according to a MIDI file. This task serves as a middle ground between the simpler Self-Actuated Piano Task (see [2.3.1](#2.3.1)) and the more complex Piano with Shadow Hands Task (see [2.3.2](#2.3.2)).

## Task Hierarchy and Position

The Piano with One Shadow Hand Task is implemented by the `PianoWithOneShadowHand` class, which inherits from the base `PianoTask` class.

```mermaid
classDiagram
    class composer_Task {
        <<interface>>
        +get_reward()
    }
    class PianoOnlyTask {
        -arena: Arena
        -piano: Piano
        +get_reward()
    }
    class PianoTask {
        +piano: Piano
        +left_hand: ShadowHand
        +right_hand: ShadowHand
    }
    class PianoWithOneShadowHand {
        -midi: MidiFile
        -hand_side: HandSide
        -n_steps_lookahead: int
        -wrong_press_termination: bool
        -initial_buffer_time: float
        -disable_fingering_reward: bool
        -disable_colorization: bool
        +initialize_episode()
        +after_step()
        +get_reward()
        +should_terminate_episode()
    }
    class SelfActuatedPiano {
        -midi: MidiFile
    }
    class PianoWithShadowHands {
        -midi: MidiFile
        -trajectory: NoteTrajectory
    }
    
    composer_Task <|-- PianoOnlyTask
    PianoOnlyTask <|-- PianoTask
    PianoTask <|-- PianoWithOneShadowHand
    PianoTask <|-- PianoWithShadowHands
    PianoOnlyTask <|-- SelfActuatedPiano
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:41-102]()

## Class Implementation

The `PianoWithOneShadowHand` class is defined in `piano_with_one_shadow_hand.py` and implements a task where a single shadow hand plays a piano according to a MIDI file.

```mermaid
graph TD
    A["PianoWithOneShadowHand Class"] --> B["Constructor __init__"]
    B --> C["Initialize Base Task"]
    B --> D["Process MIDI File"]
    B --> E["Configure Hand"]
    
    E --> F["If hand_side == LEFT:<br>Use left_hand, detach right_hand"]
    E --> G["If hand_side == RIGHT:<br>Use right_hand, detach left_hand"]
    
    B --> H["Set Up Rewards"]
    B --> I["Add Observables"]
    
    A --> J["Composer Methods"]
    J --> K["initialize_episode()"]
    J --> L["after_step()"]
    J --> M["get_reward()"]
    J --> N["should_terminate_episode()"]
    
    A --> O["Action/Observation Methods"]
    O --> P["action_spec()"]
    O --> Q["before_step()"]
    
    A --> R["Reward Components"]
    R --> S["_compute_key_press_reward()"]
    R --> T["_compute_sustain_reward()"]
    R --> U["_compute_energy_reward()"]
    R --> V["_compute_fingering_reward()"]
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:41-175]()

## Configuration Options

The `PianoWithOneShadowHand` constructor takes several parameters to configure the task:

| Parameter | Type | Description |
|-----------|------|-------------|
| `midi` | `MidiFile` | MIDI file containing the piece to play |
| `hand_side` | `HandSide` | Which hand to use (LEFT or RIGHT) |
| `n_steps_lookahead` | `int` | Number of timesteps to look ahead for goal state |
| `n_seconds_lookahead` | `float` | Number of seconds to look ahead (overrides n_steps_lookahead) |
| `trim_silence` | `bool` | Whether to trim silence from beginning of MIDI |
| `wrong_press_termination` | `bool` | Terminate if wrong keys are pressed |
| `initial_buffer_time` | `float` | Silence duration added at beginning |
| `disable_fingering_reward` | `bool` | Whether to disable fingering reward |
| `disable_colorization` | `bool` | Whether to disable colorization of keys/fingers |
| `augmentations` | `Sequence[Variation]` | MIDI augmentations to apply each episode |

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:42-79]()

## Hand Selection and Configuration

A key feature of this task is that it uses only one shadow hand (either left or right), which is determined by the `hand_side` parameter:

```mermaid
flowchart TD
    A["Constructor receives hand_side parameter"] -->|"hand_side == HandSide.LEFT"| B["Set self._hand = self._left_hand<br>Detach right hand"]
    A -->|"hand_side == HandSide.RIGHT"| C["Set self._hand = self._right_hand<br>Detach left hand"]
    
    B --> D["Configure visualizations<br>if not disabled"]
    C --> D
    
    D --> E["Reset trajectory and add observables"]
```

The code responsible for selecting the hand:

```python
self._hand_side = hand_side
if self._hand_side == HandSide.LEFT:
    self._hand = self._left_hand
    self._right_hand.detach()
else:
    self._hand = self._right_hand
    self._left_hand.detach()
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:96-102]()

## MIDI Processing and Goal State

The task uses a MIDI file to define the goal state - which keys should be pressed at each timestep:

```mermaid
flowchart TD
    A["MIDI File"] --> B["NoteTrajectory.from_midi()"]
    B --> C["_notes: List of notes for each timestep"]
    B --> D["_sustains: Sustain pedal state for each timestep"]
    
    C --> E["_update_goal_state()"]
    D --> E
    
    E --> F["_goal_state: Array of shape<br>(n_steps_lookahead+1, n_keys+1)"]
    
    G["after_step() updates<br>_goal_current from _goal_state"] --> H["Reward computation uses<br>_goal_current"]
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:132-146](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:276-296]()

## Action Space

The action space combines the hand actuator controls with a single value for the sustain pedal:

```mermaid
flowchart TD
    A["action_spec()"] --> B["hand_spec = self._hand.action_spec()"]
    A --> C["sustain_spec = BoundedArray<br>shape=(1,), min=0.0, max=1.0"]
    B --> D["merge_specs([hand_spec, sustain_spec])"]
    C --> D
    
    E["before_step(action)"] --> F["Extract sustain = action[-1]"]
    E --> G["Extract hand_action = action[:-1]"]
    F --> H["piano.apply_sustain(sustain)"]
    G --> I["hand.apply_action(hand_action)"]
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:190-205]()

## Observables

The task provides several observables for the agent:

| Observable | Description | Enabled |
|------------|-------------|---------|
| `hand.joints_pos` | Hand joint positions | Yes |
| `hand.position` | Hand position | Yes |
| `piano.state` | Piano key positions | Yes |
| `piano.sustain_state` | Sustain pedal state | Yes |
| `goal` | Goal state (current and future) | Yes |
| `fingering` | Fingering state | If not disabled |
| `steps_left` | Normalized steps left in episode | No (disabled) |

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:320-369]()

## Reward System

The task uses a composite reward system with several components:

```mermaid
flowchart TD
    A["get_reward()"] --> B["_reward_fn.compute()"]
    
    B --> C["CompositeReward with components:"]
    
    C --> D["key_press_reward"]
    C --> E["sustain_reward"]
    C --> F["energy_reward"]
    C --> G["fingering_reward (optional)"]
    
    D --> D1["Reward for pressing correct keys<br>Penalty for pressing wrong keys"]
    E --> E1["Reward for using sustain pedal correctly"]
    F --> F1["Penalty for excessive energy use"]
    G --> G1["Reward for using correct fingers"]
```

The key press reward function is particularly important:

```python
def _compute_key_press_reward(self, physics) -> float:
    # Find keys that should be pressed
    on = np.flatnonzero(self._goal_current[:-1])
    rew = 0.0
    # Reward for pressing the right keys
    if on.size > 0:
        actual = np.array(self.piano.state / self.piano._qpos_range[:, 1])
        rews = tolerance(
            self._goal_current[:-1][on] - actual[on],
            bounds=(0, _KEY_CLOSE_ENOUGH_TO_PRESSED),
            margin=(_KEY_CLOSE_ENOUGH_TO_PRESSED * 10),
            sigmoid="gaussian",
        )
        rew += 0.5 * rews.mean()
    # Penalty for pressing wrong keys
    off = np.flatnonzero(1 - self._goal_current[:-1])
    rew += 0.5 * (1 - float(self.piano.activation[off].any()))
    return rew
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:112-118](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:211-242]()

## Optional Fingering Reward

If fingering information is available and not disabled, the task will reward the agent for using the correct fingers for each key:

```mermaid
flowchart TD
    A["_update_fingering_state()"] --> B["Extract fingering from notes"]
    B --> C["Filter by hand side"]
    C --> D["Set _fingering_state array"]
    
    E["_compute_fingering_reward()"] --> F["Calculate distances from<br>fingertips to target keys"]
    F --> G["Apply tolerance function to distances"]
    G --> H["Return mean reward across all fingers"]
```

The fingering reward uses a distance calculation between fingertips and their target keys:

```python
def _distance_finger_to_key(hand_keys, hand):
    distances = []
    for key, mjcf_fingering in hand_keys:
        fingertip_site = hand.fingertip_sites[mjcf_fingering]
        fingertip_pos = physics.bind(fingertip_site).xpos.copy()
        key_geom = self.piano.keys[key].geom[0]
        key_geom_pos = physics.bind(key_geom).xpos.copy()
        # Adjust position to target the top of the key
        key_geom_pos[-1] += 0.5 * physics.bind(key_geom).size[2]
        key_geom_pos[0] += 0.35 * physics.bind(key_geom).size[0]
        diff = key_geom_pos - fingertip_pos
        distances.append(float(np.linalg.norm(diff)))
    return distances
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:244-275](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:297-319]()

## Episode Progression and Termination

The episode progresses through the MIDI file timestep by timestep:

```mermaid
sequenceDiagram
    participant Agent
    participant Task as "PianoWithOneShadowHand"
    participant Physics
    
    Agent->>Task: initialize_episode()
    Task->>Task: Reset internal state
    Agent->>Task: action = agent.policy(obs)
    Agent->>Task: before_step(action)
    Task->>Physics: Apply hand action and sustain
    Agent->>Physics: Step simulation
    Agent->>Task: after_step()
    Task->>Task: Increment t_idx
    Task->>Task: Update goal state
    Agent->>Task: reward = get_reward()
    Agent->>Task: should_terminate = should_terminate_episode()
    
    alt should_terminate
        Agent->>Task: initialize_episode()
    else not should_terminate
        Agent->>Task: action = agent.policy(obs)
    end
```

The episode can terminate in two ways:
1. Normal termination: When all timesteps of the MIDI file have been processed
2. Failure termination: If `wrong_press_termination` is True and the wrong keys are pressed

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:138-173]()

## Visualization Features

If visualization is enabled (`disable_colorization=False` and `disable_fingering_reward=False`), the task colorizes the fingertips and corresponding keys to provide visual feedback:

```mermaid
flowchart TD
    A["_colorize_fingertips()"] --> B["Set colors for each fingertip"]
    
    C["_colorize_keys()"] --> D["For each key assigned to a finger"]
    D --> E["Set key color to match fingertip color"]
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:371-388](), [robopianist/viewer/views.py:1-337]()

## Using the Task in an Environment

The Piano with One Shadow Hand Task is intended to be used with the Composer environment framework:

```python
from dm_control import composer
from robopianist.music import midi_file
from robopianist.models.hands import HandSide
from robopianist.suite.tasks.piano_with_one_shadow_hand import PianoWithOneShadowHand

# Load a MIDI file
midi = midi_file.load('path/to/midi.mid')

# Create the task with the right hand
task = PianoWithOneShadowHand(
    midi=midi,
    hand_side=HandSide.RIGHT,
    n_steps_lookahead=5,
    wrong_press_termination=False
)

# Create an environment with the task
env = composer.Environment(task)

# Use the environment for reinforcement learning
timestep = env.reset()
while not timestep.last():
    action = agent.policy(timestep.observation)
    timestep = env.step(action)
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:41-388]()

## Practical Considerations

When using this task for reinforcement learning:

1. The task's difficulty can be adjusted by choosing different MIDI files with varying complexity
2. The `n_steps_lookahead` parameter affects how far ahead the agent can "see" the notes to be played
3. Adding `initial_buffer_time` can give the agent time to position its hand before the first notes
4. Setting `wrong_press_termination=True` creates a stricter learning environment
5. The fingering reward can be disabled if precise finger control is not needed

Using a single hand instead of two simplifies the control problem while still providing a meaningful challenge for learning algorithms focused on dexterous manipulation.

---

