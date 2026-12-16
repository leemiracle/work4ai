<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · extra page Piano with Shadow Hands Task · fetched 2026-11-24 -->

# Piano with Shadow Hands Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/suite/tasks/piano_with_shadow_hands.py](robopianist/suite/tasks/piano_with_shadow_hands.py)
- [robopianist/suite/tasks/piano_with_shadow_hands_test.py](robopianist/suite/tasks/piano_with_shadow_hands_test.py)
- [robopianist/wrappers/__init__.py](robopianist/wrappers/__init__.py)
- [robopianist/wrappers/pixels.py](robopianist/wrappers/pixels.py)

</details>



## Purpose and Scope

This document details the `PianoWithShadowHands` task, the most complex task in the RoboPianist suite. It simulates two dexterous Shadow Hands playing a piano according to a specified MIDI file. This task serves as a benchmarking challenge for high-dimensional control algorithms focused on dexterous manipulation.

For simpler variants, see [Self-Actuated Piano Task](#2.3.1) and [Piano with One Shadow Hand Task](#2.3.3).

## Task Overview

The `PianoWithShadowHands` task requires two simulated Shadow Hands to press piano keys in the correct sequence, with the correct timing, and potentially using the correct fingering according to a provided MIDI file. This represents a complete piano-playing task with 47 degrees of freedom (23 per hand plus 1 for the sustain pedal).

```mermaid
graph TD
    A["PianoWithShadowHands Task"] --> B["MIDI File Processing"]
    A --> C["Shadow Hand Control"]
    A --> D["Piano Interaction"]
    A --> E["Reward System"]
    
    B --> B1["Note Sequences"]
    B --> B2["Fingering Information"]
    B --> B3["Timing Information"]
    
    C --> C1["Right Hand Actuation"]
    C --> C2["Left Hand Actuation"]
    C --> C3["Hand Collision Handling"]
    C --> C4["Initial Position"]
    
    D --> D1["Key Presses"]
    D --> D2["Sustain Pedal"]
    D --> D3["Key Colorization"]
    
    E --> E1["Key Press Reward"]
    E --> E2["Fingering Reward"]
    E --> E3["Sustain Reward"]
    E --> E4["Energy Reward"]
    E --> E5["Forearm Reward"]
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:49-129]()

## Architecture and Integration

The `PianoWithShadowHands` class inherits from `PianoTask`, which provides the basic piano and hand setup. The task integrates with the MuJoCo physics engine and uses composer observation and reward systems.

```mermaid
classDiagram
    class PianoTask {
        +piano: Piano
        +left_hand: ShadowHand
        +right_hand: ShadowHand
    }
    class PianoWithShadowHands {
        -midi: MidiFile
        -n_steps_lookahead: int
        -notes: List[List[PianoNote]]
        -sustains: List[bool]
        -reward_fn: CompositeReward
        +initialize_episode()
        +before_step()
        +after_step()
        +get_reward()
        +should_terminate_episode()
    }
    class CompositeReward {
        +key_press_reward()
        +sustain_reward()
        +energy_reward()
        +fingering_reward()
        +forearm_reward()
    }
    class MidiFile {
        +has_fingering()
        +trim_silence()
    }
    
    PianoTask <|-- PianoWithShadowHands
    PianoWithShadowHands *-- CompositeReward
    PianoWithShadowHands *-- MidiFile
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:49-65](), [robopianist/suite/tasks/piano_with_shadow_hands.py:130-145]()

## Initialization and Configuration

The task provides extensive configuration options that control task difficulty, reward structure, and visual aspects.

| Parameter | Type | Description |
|-----------|------|-------------|
| `midi` | `MidiFile` | The MIDI file defining the notes to be played |
| `n_steps_lookahead` | `int` | Number of timesteps to look ahead for goal states |
| `n_seconds_lookahead` | `float` | Alternative time-based lookahead specification |
| `trim_silence` | `bool` | Whether to remove initial silence from the MIDI |
| `wrong_press_termination` | `bool` | Terminate if wrong keys are pressed |
| `initial_buffer_time` | `float` | Silent time added at the beginning |
| `disable_fingering_reward` | `bool` | Whether to disable the fingering reward |
| `disable_forearm_reward` | `bool` | Whether to disable the forearm collision reward |
| `disable_colorization` | `bool` | Whether to disable visual cues |
| `disable_hand_collisions` | `bool` | Whether to disable collisions between hands |
| `augmentations` | `Sequence[Variation]` | MIDI augmentation options |
| `energy_penalty_coef` | `float` | Coefficient for energy consumption penalty |
| `randomize_hand_positions` | `bool` | Whether to randomize initial hand positions |

The constructor initializes the task and sets up the necessary components:

```python
# Example initialization
task = PianoWithShadowHands(
    midi=midi_file.MidiFile(...),
    n_steps_lookahead=5,
    wrong_press_termination=True,
)
env = composer.Environment(task)
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:50-98]()

## Observation Space

The task provides a rich observation space to the agent:

1. **Hand States**: Joint positions for both hands
   - `rh_shadow_hand/joints_pos`
   - `lh_shadow_hand/joints_pos`

2. **Piano States**: Current state of the piano keys and sustain pedal
   - `piano/state`: Position of each key (normalized)
   - `piano/sustain_state`: Position of the sustain pedal

3. **Goal Information**: What keys should be pressed now and in the future
   - `goal`: Flattened array of target key presses for current and future timesteps

4. **Fingering Information** (if enabled): Which fingers should be used
   - `fingering`: Flattened array indicating which finger should press which key

The observation space can be extended with pixel observations using the `PixelWrapper`.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:414-449](), [robopianist/wrappers/pixels.py:27-68]()

## Action Space

The action space consists of three components:

1. **Right Hand Actions**: Control signals for the right hand's actuators
2. **Left Hand Actions**: Control signals for the left hand's actuators
3. **Sustain Pedal Action**: Single value controlling the sustain pedal (0.0-1.0)

Actions are processed in the `before_step` method:

```mermaid
flowchart LR
    A["Agent Action"] --> B["Split Action"]
    B --> C["Right Hand Action"]
    B --> D["Left Hand Action"]
    B --> E["Sustain Pedal Action"]
    
    C --> F["right_hand.apply_action()"]
    D --> G["left_hand.apply_action()"]
    E --> H["piano.apply_sustain()"]
    
    F --> I["MuJoCo Physics"]
    G --> I
    H --> I
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:176-186](), [robopianist/suite/tasks/piano_with_shadow_hands.py:226-237]()

## Reward System

The task uses a composite reward function combining multiple components:

1. **Key Press Reward**: Reward for pressing the correct keys at the right time
   - Rewards proper key presses and penalizes incorrect ones

2. **Sustain Reward**: Reward for correctly using the sustain pedal
   - Uses tolerance function to allow for small deviations

3. **Energy Reward**: Negative reward proportional to actuator power
   - Encourages energy-efficient movements

4. **Fingering Reward** (if enabled): Reward for using the correct fingers
   - Uses either predefined fingering information or optimal transport matching

5. **Forearm Reward** (if enabled): Reward for avoiding forearm collisions
   - Checks for collisions between the forearms of both hands

```mermaid
flowchart TD
    A["CompositeReward"] --> B["key_press_reward"]
    A --> C["sustain_reward"]
    A --> D["energy_reward"]
    A --> E["fingering_reward"]
    A --> F["forearm_reward"]
    
    B --> B1["Check correct keys pressed"]
    B --> B2["Check wrong keys not pressed"]
    
    C --> C1["Check sustain pedal position"]
    
    D --> D1["Calculate actuator power"]
    D --> D2["Apply energy penalty coefficient"]
    
    E --> E1{Has fingering info?}
    E1 -- "Yes" --> E2["Use MIDI fingering info"]
    E1 -- "No" --> E3["Use optimal transport matching"]
    
    F --> F1["Check forearm collisions"]
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:130-145](), [robopianist/suite/tasks/piano_with_shadow_hands.py:251-369]()

## Episode Management

The task manages the episode lifecycle:

1. **Initialization**: Sets up the hands, piano, and MIDI trajectory
   - Can apply MIDI augmentations at episode start
   - May randomize initial hand positions

2. **Step Processing**:
   - `before_step`: Applies actions to hands and sustain pedal
   - `after_step`: Updates internal state, checks for termination conditions
   - `get_reward`: Computes the composite reward

3. **Termination Conditions**:
   - End of the MIDI file
   - Wrong keys pressed (if `wrong_press_termination` is enabled)

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:169-220]()

## Visual Feedback

The task provides visual feedback to aid debugging and visualization:

1. **Fingertip Colorization**: Each fingertip is assigned a unique color
2. **Key Colorization**: Keys are colorized to match the finger that should press them
3. **Pixel Observations**: Can be added with the `PixelWrapper`

This visual feedback can be disabled using the `disable_colorization` parameter.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:451-475](), [robopianist/wrappers/pixels.py:27-68]()

## Usage and Extensions

The task can be used directly or extended with various wrappers:

```python
# Basic usage
from robopianist.music import midi_file
from robopianist.suite.tasks import piano_with_shadow_hands
from dm_control import composer

# Load a MIDI file
midi = midi_file.MidiFile(...)

# Create the task
task = piano_with_shadow_hands.PianoWithShadowHands(
    midi=midi,
    n_steps_lookahead=5,
    wrong_press_termination=True,
)

# Create an environment
env = composer.Environment(task)

# Add pixel observations
from robopianist.wrappers import PixelWrapper
env = PixelWrapper(env, render_kwargs={'height': 480, 'width': 640})

# Use the environment
timestep = env.reset()
while not timestep.last():
    action = policy(timestep.observation)  # Your policy here
    timestep = env.step(action)
```

Sources: [robopianist/wrappers/__init__.py:15-23](), [robopianist/wrappers/pixels.py:27-68]()

## Related Components

- [Shadow Hands](#2.2): Details on the shadow hand models
- [Piano Model](#2.1): Information about the piano simulation
- [Reward System](#2.4): In-depth explanation of reward functions
- [MIDI Files and Note Trajectories](#3.1): How musical data is processed

---

