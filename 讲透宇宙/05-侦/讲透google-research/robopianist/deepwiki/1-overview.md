<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [robopianist/__init__.py](robopianist/__init__.py)
- [tutorial.ipynb](tutorial.ipynb)

</details>



RoboPianist is a benchmarking suite for high-dimensional control, specifically designed to test precision, coordination, and planning in a system with frequent making-and-breaking of contacts. It challenges agents to master piano playing through bi-manual dexterity, using simulated anthropomorphic robot hands to play a virtual piano according to MIDI files.

For detailed installation instructions, see [Installation](#1.1). For a quick guide to get started, see [Quickstart](#1.2).

## System Architecture

RoboPianist integrates physics simulation with music processing to create a comprehensive benchmarking environment.

System Architecture Diagram:
```mermaid
graph TD
    A["RoboPianist System"] --> B["Physics Simulation"]
    A --> C["Music Processing"]
    A --> D["Task Framework"]
    A --> E["CLI Tools"]
    
    B --> B1["MuJoCo Physics Engine"]
    B --> B2["Rendering System"]
    
    C --> C1["MIDI Files"]
    C --> C2["FluidSynth Sound Generation"]
    C --> C3["Piano Model"]
    
    D --> D1["SelfActuatedPiano"]
    D --> D2["PianoWithShadowHands"]
    D --> D3["PianoWithOneShadowHand"]
    
    E --> E1["soundfont Command"]
    E --> E2["preprocess Command"]
    E --> E3["player Command"]
```

The physics simulation uses MuJoCo to model the piano and shadow hands, including realistic contact dynamics essential for piano playing. The music processing component handles MIDI files and synthesizes sound using FluidSynth with configurable soundfonts. The task framework defines challenges with varying complexity, from direct key actuation to dexterous hand control. The CLI provides utilities for managing soundfonts, preprocessing datasets, and playing MIDI files.

Sources: [README.md:18-20](), [robopianist/__init__.py:27-59]()

## Task Framework

RoboPianist is organized around a task-based architecture with a clear hierarchy of challenges.

Task Framework Diagram:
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
    class "PianoTask" {
        +piano: Piano
        +left_hand: ShadowHand
        +right_hand: ShadowHand
    }
    class "SelfActuatedPiano" {
        -midi: MidiFile
        -n_steps_lookahead: int
        -reward_fn: CompositeReward
    }
    class "PianoWithShadowHands" {
        -midi: MidiFile
        -trajectory: NoteTrajectory
        -wrong_press_termination: bool
        -n_steps_lookahead: int
    }
    class "PianoWithOneShadowHand" {
        -midi: MidiFile
        -hand_side: HandSide
    }
    class "ShadowHand" {
        -mjcf_model: MjcfRootElement
        -side: HandSide
        -primitive_fingertip_collisions: bool
        -reduced_action_space: bool
        +action_spec(): BoundedArray
        +apply_action(action): None
    }
    class "Environment" {
        +reset(): TimeStep
        +step(action): TimeStep
        +observation_spec()
        +action_spec()
    }

    "composer::Task" <|-- "PianoOnlyTask"
    "PianoOnlyTask" <|-- "PianoTask"
    "PianoTask" <|-- "PianoWithShadowHands"
    "PianoTask" <|-- "PianoWithOneShadowHand"
    "PianoOnlyTask" <|-- "SelfActuatedPiano"
    "PianoWithShadowHands" *-- "ShadowHand" : uses
    "PianoWithOneShadowHand" *-- "ShadowHand" : uses
```

All tasks implement the `composer::Task` interface, which defines the basic structure including the `get_reward()` method. `PianoOnlyTask` is the base class for all piano tasks, managing a piano in an arena. `PianoTask` adds shadow hands to the setup. Specialized tasks like `SelfActuatedPiano`, `PianoWithShadowHands`, and `PianoWithOneShadowHand` define specific configurations and reward structures. The `Environment` class wraps a task and provides methods for interacting with it, following the standard reinforcement learning interface.

Sources: [tutorial.ipynb:147-153](), [tutorial.ipynb:266-280]()

## Music Processing Pipeline

RoboPianist processes music through a structured pipeline from MIDI files to piano playing and audio output.

Music Processing Pipeline Diagram:
```mermaid
flowchart LR
    A["MIDI File"] --> B["music.load()"]
    B --> C["MidiFile Object"]
    C --> D["Manipulation Methods"]
    D --> D1["stretch()"]
    D --> D2["transpose()"]
    D --> D3["trim_silence()"]
    
    C --> E["NoteTrajectory.from_midi()"]
    E --> F["NoteTrajectory Object"]
    F --> G["notes: List[List[PianoNote]]"]
    F --> H["sustains: List[bool]"]
    
    C --> I["synthesize()"]
    I --> J["FluidSynth"]
    J --> K["SF2_PATH"]
    J --> L["Audio Output"]
    
    M["PIG Dataset"] --> N["CLI Preprocessing"]
    N --> O["pig_single_finger"]
    O --> P["music.PIG_MIDIS"]
    P --> B
```

The music processing pipeline works as follows:
1. MIDI files are loaded using `music.load()`
2. The resulting `MidiFile` object can be manipulated through methods like `stretch()`, `transpose()`, and `trim_silence()`
3. For task execution, the MIDI file is converted to a `NoteTrajectory` using `NoteTrajectory.from_midi()`
4. For audio output, the MIDI file is synthesized using FluidSynth and a soundfont file

The default soundfont path is defined in [robopianist/__init__.py:27-34](), and can be configured through a `.robopianistrc` file in the user's home directory.

Sources: [tutorial.ipynb:148](), [tutorial.ipynb:267](), [robopianist/__init__.py:27-59]()

## Control System

The control system in RoboPianist orchestrates the interaction between agents and the environment.

Control System Diagram:
```mermaid
graph TD
    A["Agent"] --> B["Action"]
    B --> C{"Action Processing"}
    C --> D["Right Hand Actuators"]
    C --> E["Left Hand Actuators"]
    C --> F["Sustain Pedal"]
    
    D --> G["ShadowHand.apply_action"]
    E --> G
    F --> H["Piano.apply_sustain"]
    
    G --> I["MuJoCo Physics"]
    H --> I
    
    I --> J["Physics.step"]
    J --> K["Environment.after_step"]
    K --> L["Update Goal State"]
    K --> M["Update Fingering State"]
    
    L --> N["CompositeReward"]
    M --> N
    N --> O["key_press_reward"]
    N --> P["sustain_reward"]
    N --> Q["energy_reward"]
    N --> R["fingering_reward"]
    
    I --> S["Hand Observables"]
    I --> T["Piano Observables"]
    S --> U["Agent Observation"]
    T --> U
    L --> U
    M --> U
```

The control flow works as follows:
1. The agent generates an action based on the current observation
2. The action is processed and applied to the shadow hands and piano
3. The physics engine simulates the results
4. The environment updates the goal state and fingering state based on the current MIDI position
5. Rewards are computed using a composite reward function
6. Observations are generated and returned to the agent

Sources: [tutorial.ipynb:205-219](), [tutorial.ipynb:232-236](), [tutorial.ipynb:346-348](), [tutorial.ipynb:359-364]()

## Task Examples

RoboPianist provides different task configurations to suit various research needs. Here are two principal examples:

### Self-Actuated Piano Task

The simplest task where the piano keys are directly actuated by the agent:

```python
task = self_actuated_piano.SelfActuatedPiano(
    midi=music.load("TwinkleTwinkleRousseau"),
    change_color_on_activation=True,
    trim_silence=True,
    control_timestep=0.01,
)

env = composer_utils.Environment(
    recompile_physics=False, task=task, strip_singleton_obs_buffer_dim=True
)
```

In this task, actions directly correspond to key presses, with each action dimension controlling a single key or the sustain pedal.

Sources: [tutorial.ipynb:147-156]()

### Piano with Shadow Hands Task

The full challenge with two shadow hands controlling the piano:

```python
task = piano_with_shadow_hands.PianoWithShadowHands(
    change_color_on_activation=True,
    midi=music.load("TwinkleTwinkleRousseau"),
    trim_silence=True,
    control_timestep=0.05,
    gravity_compensation=True,
    primitive_fingertip_collisions=False,
    reduced_action_space=False,
    n_steps_lookahead=10,
)

env = composer_utils.Environment(
    task=task, strip_singleton_obs_buffer_dim=True, recompile_physics=False
)
```

This task has a high-dimensional action space (controlling all the joints in two shadow hands) and requires complex coordination to play the piano correctly.

Sources: [tutorial.ipynb:266-284]()

## Environment Interaction

Interacting with RoboPianist environments follows the standard reinforcement learning loop:

```python
# Create policy (can be any function that maps observations to actions)
policy = SomePolicy()

# Reset environment to get initial observation
timestep = env.reset()

# Run environment loop
while not timestep.last():
    action = policy(timestep)
    timestep = env.step(action)
```

For the self-actuated piano task, a simple oracle policy that directly maps the goal state to actions can be implemented as:

```python
class Oracle:
    def __call__(self, timestep):
        # Determine which keys should be pressed based on goal
        goal = timestep.observation["goal"][: task.piano.n_keys]
        key_idxs = np.flatnonzero(goal)
        
        # Set actions for those keys to maximum value
        action = action_spec.minimum.copy()
        action[key_idxs] = action_spec.maximum[key_idxs]
        
        # Set sustain pedal action
        action[-1] = timestep.observation["goal"][-1]
        return action
```

Sources: [tutorial.ipynb:205-219](), [tutorial.ipynb:232-236]()

## Summary

RoboPianist is a comprehensive benchmarking suite that combines physics simulation with music processing to create challenging piano-playing tasks for reinforcement learning research. It provides:

1. A realistic piano model with physical keys that produce MIDI messages when pressed
2. Accurate shadow hand models with configurable properties
3. A flexible task framework with varying levels of complexity
4. Integrated sound synthesis for auditory feedback
5. Customizable reward functions based on key presses, fingering, and energy usage
6. CLI tools for managing soundfonts, preprocessing datasets, and playing MIDI files

The system is designed to be a challenging benchmark for research in high-dimensional control, dexterous manipulation, and coordination.

Sources: [README.md:18-20](), [CITATION.cff:26-27]()

---

