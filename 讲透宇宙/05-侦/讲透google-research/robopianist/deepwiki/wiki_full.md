# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [scripts/install_deps.sh](scripts/install_deps.sh)

</details>



This page provides detailed instructions for installing RoboPianist, a benchmarking suite for high-dimensional control that simulates piano playing with anthropomorphic robot hands. For information on how to use RoboPianist after installation, see [Quickstart](#1.2).

## System Requirements

RoboPianist is supported on:

- Operating Systems: Linux and macOS
- Python: Version 3.8 or higher
- Recommended: [Miniconda](https://docs.conda.io/en/latest/miniconda.html) for Python environment management

## Installation Overview

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"From Source (Recommended)"| C["Clone Repository"]
    B -->|"From PyPI"| D["Install Dependencies via Script"]
    
    C --> E["Initialize & Update Submodules"]
    E --> F["Run Dependencies Script"]
    
    F --> G["Create & Activate Conda Environment"]
    D --> G
    
    G -->|"Source Installation"| H["pip install -e .[dev]"]
    G -->|"PyPI Installation"| I["pip install --upgrade robopianist"]
    
    H --> J["Verify Installation"]
    I --> J
    
    J --> K["Optional: Download Additional Soundfonts"]
```

Sources: [README.md:53-98]()

## Installation Methods

RoboPianist can be installed either from source (recommended) or from PyPI.

### Install from Source

1. **Clone the repository**:
   ```bash
   git clone https://github.com/google-research/robopianist.git && cd robopianist
   ```

2. **Initialize and update submodules**:
   ```bash
   git submodule init && git submodule update
   ```

3. **Install dependencies**:
   ```bash
   bash scripts/install_deps.sh
   ```
   
   This script:
   - Installs system packages (fluidsynth, portaudio, ffmpeg)
   - Downloads the default TimGM6mb.sf2 soundfont
   - Sets up the shadow hand model from MuJoCo Menagerie

4. **Create and activate a conda environment**:
   ```bash
   conda create -n pianist python=3.10
   conda activate pianist
   ```

5. **Install RoboPianist in editable mode**:
   ```bash
   pip install -e ".[dev]"
   ```

6. **Verify your installation**:
   ```bash
   make test
   ```
   All tests should pass.

Sources: [README.md:57-81](), [scripts/install_deps.sh:1-89]()

### Install from PyPI

1. **Install dependencies**:
   ```bash
   bash <(curl -s https://raw.githubusercontent.com/google-research/robopianist/main/scripts/install_deps.sh) --no-soundfonts
   ```

2. **Create and activate a conda environment**:
   ```bash
   conda create -n pianist python=3.10
   conda activate pianist
   ```

3. **Install RoboPianist**:
   ```bash
   pip install --upgrade robopianist
   ```

Sources: [README.md:83-98]()

## Component Dependencies

```mermaid
graph TD
    A["RoboPianist"] --> B["MuJoCo Physics Engine"]
    A --> C["FluidSynth"]
    A --> D["Shadow Hand Model"]
    
    C --> E["Soundfonts"]
    E -->|"Default"| F["TimGM6mb.sf2"]
    E -->|"Optional"| G["Additional Soundfonts"]
    
    B --> H["Piano Simulation"]
    D --> I["Hand Simulation"]
    
    subgraph "System Dependencies"
        C
        J["PortAudio"]
        K["FFmpeg"]
    end
    
    subgraph "Project Structure"
        L["robopianist/"]
        L --> M["models/hands/"]
        L --> N["soundfonts/"]
        M --> O["third_party/shadow_hand/"]
    end
```

Sources: [scripts/install_deps.sh:43-89](), [MANIFEST.in:1-7]()

## Optional: Download Additional Soundfonts

The default installation includes a basic soundfont (TimGM6mb.sf2). For better audio quality, you can download additional soundfonts using the RoboPianist CLI:

```bash
robopianist soundfont --download
```

Sources: [README.md:100-108]()

## Installation Script Details

The `install_deps.sh` script performs the following operations:

1. **System package installation** (OS-dependent):
   - On macOS: Uses Homebrew to install portaudio, fluid-synth, and ffmpeg
   - On Linux: Uses apt to install fluidsynth, portaudio19-dev, and ffmpeg

2. **Soundfont installation**:
   - Downloads TimGM6mb.sf2 from SourceForge
   - Places it in the appropriate directory

3. **Shadow hand model setup**:
   - Checks out the correct version of MuJoCo Menagerie
   - Copies the shadow_hand model to the RoboPianist directory

Sources: [scripts/install_deps.sh:21-89]()

## Dependency Structure

| Component | Purpose | Installation Method |
|-----------|---------|---------------------|
| MuJoCo | Physics simulation engine | Installed via pip dependencies |
| FluidSynth | Sound synthesis | System package manager (apt/brew) |
| PortAudio | Audio I/O library | System package manager (apt/brew) |
| FFmpeg | Media processing | System package manager (apt/brew) |
| Soundfonts | Piano sound samples | Downloaded via script or CLI |
| Shadow Hand Model | Hand simulation | Copied from MuJoCo Menagerie |

Sources: [scripts/install_deps.sh:43-89]()

## Common Installation Issues

### FluidSynth Library Not Found

If you encounter `ImportError("Couldn't find the FluidSynth library.")`, ensure that FluidSynth is properly installed on your system and that your Python environment can locate it. See [this StackOverflow answer](https://stackoverflow.com/a/75339618) for details.

### Undefined Symbol Error

If you see `OSError: undefined symbol ffi_type_uint32`, add the following to your `~/.bashrc`:

```bash
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libffi.so.7
```

Sources: [docs/faq.md:11-21]()

## Next Steps

After successfully installing RoboPianist, you can explore the [Quickstart](#1.2) guide to learn how to use the system.

---

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/play_midi_file.py](examples/play_midi_file.py)
- [examples/self_actuated_piano_env.py](examples/self_actuated_piano_env.py)
- [robopianist/__init__.py](robopianist/__init__.py)
- [tutorial.ipynb](tutorial.ipynb)

</details>



This page provides a quick introduction to using RoboPianist, focusing on the simplest use cases to get you started quickly. For detailed installation instructions, see [Installation](#1.1).

## Basic Workflow

The typical workflow for using RoboPianist involves loading a MIDI file, creating a task, setting up an environment, defining a policy, and running a simulation:

```mermaid
flowchart TD
    A["1. Load MIDI file<br>music.load()"] --> B["2. Create Task<br>SelfActuatedPiano or<br>PianoWithShadowHands"]
    B --> C["3. Create Environment<br>composer_utils.Environment"]
    C --> D["4. Add Wrappers<br>(optional)"]
    D --> E["5. Create Policy"]
    E --> F["6. Run Simulation"]
    
    D1["PianoSoundVideoWrapper<br>MidiEvaluationWrapper"] --> D
    
    F1["Interactive<br>viewer.launch()"] --> F
    F2["Headless<br>env.step() loop"] --> F
```

Sources: [tutorial.ipynb:90-100](), [README.md:46-51]()

## Example 1: Self-Actuated Piano

The simplest task is the self-actuated piano, where you directly control the piano keys:

```python
from robopianist.suite.tasks import self_actuated_piano
from robopianist import music
from mujoco_utils import composer_utils
from robopianist.wrappers import PianoSoundVideoWrapper
import numpy as np
import dm_env

# Create a task with a MIDI file
task = self_actuated_piano.SelfActuatedPiano(
    midi=music.load("TwinkleTwinkleRousseau"),
    change_color_on_activation=True,
    trim_silence=True,
    control_timestep=0.01,
)

# Create the environment
env = composer_utils.Environment(
    recompile_physics=False, 
    task=task, 
    strip_singleton_obs_buffer_dim=True
)

# Add video recording (optional)
env = PianoSoundVideoWrapper(
    env,
    record_every=1,
    camera_id="piano/back",
    record_dir=".",
)

# Define an oracle policy
class Oracle:
    def __call__(self, timestep: dm_env.TimeStep) -> np.ndarray:
        action_spec = env.action_spec()
        min_ctrl = action_spec.minimum
        max_ctrl = action_spec.maximum
        
        # Get goal keys from observation
        goal = timestep.observation["goal"][:task.piano.n_keys]
        key_idxs = np.flatnonzero(goal)
        
        # Press the goal keys
        action = min_ctrl.copy()
        action[key_idxs] = max_ctrl[key_idxs]
        
        # Set sustain pedal
        action[-1] = timestep.observation["goal"][-1]
        return action

# Run the simulation
policy = Oracle()
timestep = env.reset()
while not timestep.last():
    action = policy(timestep)
    timestep = env.step(action)
```

Sources: [tutorial.ipynb:147-236](), [examples/self_actuated_piano_env.py:39-106]()

## Example 2: Piano with Shadow Hands

For a more complex task, use the `PianoWithShadowHands` environment, which provides two shadow hands to play the piano:

```python
from robopianist.suite.tasks import piano_with_shadow_hands
from robopianist import music
from mujoco_utils import composer_utils
from robopianist.wrappers import PianoSoundVideoWrapper
from dm_env_wrappers import CanonicalSpecWrapper
import numpy as np
import dm_env

# Create the task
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

# Create the environment
env = composer_utils.Environment(
    task=task, 
    strip_singleton_obs_buffer_dim=True, 
    recompile_physics=False
)

# Add wrappers
env = PianoSoundVideoWrapper(
    env,
    record_every=1,
    camera_id="piano/back",
    record_dir=".",
)
env = CanonicalSpecWrapper(env)

# Use a pretrained policy
class Policy:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._idx = 0
        self._actions = np.load("twinkle_twinkle_actions.npy")

    def __call__(self, timestep: dm_env.TimeStep) -> np.ndarray:
        actions = self._actions[self._idx]
        self._idx += 1
        return actions

# Run the simulation
policy = Policy()
timestep = env.reset()
while not timestep.last():
    action = policy(timestep)
    timestep = env.step(action)
```

Sources: [tutorial.ipynb:266-365]()

## Key Components

The following diagram shows the key components of RoboPianist and their relationships:

```mermaid
classDiagram
    class music {
        +load(name): MidiFile
    }
    
    class MidiFile {
        +stretch(factor): MidiFile
        +transpose(amount): MidiFile
        +trim_silence(): MidiFile
        +play(): None
    }
    
    class SelfActuatedPiano {
        +midi: MidiFile
        +piano: Piano
        +control_timestep: float
    }
    
    class PianoWithShadowHands {
        +midi: MidiFile
        +piano: Piano
        +left_hand: ShadowHand
        +right_hand: ShadowHand
        +control_timestep: float
    }
    
    class Environment {
        +reset(): TimeStep
        +step(action): TimeStep
        +action_spec(): ActionSpec
    }
    
    class PianoSoundVideoWrapper {
        +env: Environment
        +record_every: int
        +camera_id: str
        +latest_filename: str
    }
    
    music --> MidiFile: creates
    SelfActuatedPiano --> MidiFile: uses
    PianoWithShadowHands --> MidiFile: uses
    Environment --> SelfActuatedPiano: contains
    Environment --> PianoWithShadowHands: contains
    PianoSoundVideoWrapper --> Environment: wraps
```

Sources: [robopianist/__init__.py:15-65](), [tutorial.ipynb:90-100]()

## Playing MIDI Files Directly

For the simplest use case, you can just play a MIDI file without any simulation:

```python
from robopianist import music

# Load and play a MIDI file
midi = music.load("TwinkleTwinkleRousseau")
midi.play()

# Or with modifications
midi = music.load("TwinkleTwinkleRousseau")
midi = midi.stretch(1.2)  # Slow down by 20%
midi = midi.transpose(2)  # Shift up by 2 semitones
midi = midi.trim_silence()  # Remove leading/trailing silence
midi.play()
```

You can also use the CLI:

```bash
python examples/play_midi_file.py --file robopianist/music/data/rousseau/nocturne-trimmed.mid --stretch 1.2 --shift 2
```

Sources: [examples/play_midi_file.py:15-38]()

## Interactive Visualization

Instead of running a headless simulation loop, you can use the built-in viewer for interactive visualization:

```python
from robopianist import viewer

# Launch the viewer with the environment and policy
viewer.launch(env, policy=policy)
```

Sources: [examples/self_actuated_piano_env.py:100-101]()

## Environment Configuration and Workflow

This diagram illustrates how the environment is configured and how data flows through the system:

```mermaid
flowchart TD
    A["MIDI File"] --> B["Task"]
    B --> C["Environment"]
    C --> D["Wrapped Environment"]
    D --> E["Simulation Loop"]
    
    F["Policy"] --> E
    
    E --> G["env.reset()"]
    G --> H["policy(timestep)"]
    H --> I["env.step(action)"]
    I --> J["termination?"]
    J -- "No" --> H
    J -- "Yes" --> K["End"]
    
    D --> L["PianoSoundVideoWrapper"]
    L --> M["Video Recording"]
    L --> N["Audio Synthesis"]
    
    M --> O["Video Output"]
    N --> P["Audio Output"]
```

Sources: [tutorial.ipynb:147-236](), [tutorial.ipynb:266-365]()

## Colab Tutorial

For an interactive quickstart experience, use our Colab notebook:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/google-research/robopianist/blob/main/tutorial.ipynb)

The notebook includes:
- Installing RoboPianist
- Setting up a self-actuated piano environment
- Setting up a piano with shadow hands environment
- Running simulations and viewing the results

Sources: [README.md:46-51](), [tutorial.ipynb:1-398]()

## Next Steps

After getting familiar with these examples, explore:

- [Piano Model](#2.1) - Learn how the piano simulation works
- [Shadow Hands](#2.2) - Understand the shadow hand models
- [Task Framework](#2.3) - Create custom piano playing tasks
- [Music Processing](#3) - Handle MIDI files and sound generation
- [Command-Line Interface](#4.1) - Use RoboPianist from the command line

Sources: [README.md:111-116]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/piano_with_shadow_hands_env.py](examples/piano_with_shadow_hands_env.py)
- [robopianist/suite/__init__.py](robopianist/suite/__init__.py)
- [robopianist/viewer/renderer.py](robopianist/viewer/renderer.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the main subsystems that compose the RoboPianist framework. It covers the key architectural elements of the system, explaining how they interact to create a benchmarking suite for high-dimensional dexterous control. For information about specific tasks and how to use them, see [Task Framework](#2.3).

## System Architecture Overview

RoboPianist integrates physics simulation with music processing to create a platform for research in dexterous manipulation. The core architecture consists of several interconnected components working together to simulate a robot playing a piano.

**Core Components Diagram**
```mermaid
graph TD
    A["RoboPianist System"] --> B["Physics Simulation"]
    A --> C["Piano Model"]
    A --> D["Shadow Hands"]
    A --> E["Task Framework"]
    A --> F["Music Processing"]
    
    B --> B1["MuJoCo Engine"]
    B --> B2["Rendering System"]
    
    C --> C1["Key Mechanics"]
    C --> C2["MIDI Interface"]
    C --> C3["Visual Feedback"]
    
    D --> D1["Left Hand Model"]
    D --> D2["Right Hand Model"]
    D --> D3["Control Interface"]
    
    E --> E1["Self-Actuated Piano"]
    E --> E2["Piano With One Shadow Hand"]
    E --> E3["Piano With Shadow Hands"]
    
    F --> F1["MIDI Processing"]
    F --> F2["Note Trajectories"]
    F --> F3["Sound Synthesis"]
```

Sources: [README.md:18-20](), [setup.py:79-82]()

## Physics Simulation

The physics simulation is built on MuJoCo, a physics engine specialized for robotics simulation. It handles the complex contact dynamics between the shadow hands and piano keys, as well as the articulated body dynamics of the hands themselves.

**Key features:**
- Precise modeling of contact dynamics for finger-key interactions
- Efficient articulated body dynamics for the shadow hands
- Realistic constraints and joint limits
- Fast simulation enabling reinforcement learning training

The rendering system provides visualization capabilities through the MuJoCo renderer, supporting both on-screen and off-screen rendering for training and evaluation.

**Physics System Diagram**
```mermaid
classDiagram
    class OffScreenRenderer {
        -surface
        -model
        -mujoco_context
        +render(viewport, scene)
        +pixels
    }
    class SceneCamera {
        -scene: MjvScene
        -model: MjModel
        -data: MjData
        +render(perturbation)
        +move(action, viewport_offset)
    }
    class Viewport {
        -screen_size: MjrRect
        +set_size(width, height)
        +screen_to_viewport(screen_coordinates)
    }
    class Component {
        <<interface>>
        +render(context, viewport)
    }
    
    OffScreenRenderer "1" *-- "*" Component : contains
    OffScreenRenderer --> Viewport : uses
    SceneCamera --> Viewport : uses
```

Sources: [robopianist/viewer/renderer.py:49-116](), [robopianist/viewer/renderer.py:398-626]()

## Component Interaction Flow

The RoboPianist system follows a structured flow where components interact to create the piano playing environment:

**System Flow Diagram**
```mermaid
flowchart LR
    A["MIDI File"] --> B["Music Processing"]
    B --> C["Note Trajectory"]
    C --> D["Task Definition"]
    D --> E["Environment"]
    
    F["Agent"] --> G["Action"]
    G --> H["Shadow Hands"]
    H --> I["Piano Keys"]
    I --> J["MIDI Messages"]
    
    E --> F
    J --> K["Reward Computation"]
    K --> F
```

Sources: [robopianist/suite/__init__.py:50-93](), [examples/piano_with_shadow_hands_env.py:57-77]()

## Code Structure Organization

The RoboPianist codebase is organized into several key modules that implement the core components:

**Code Structure Diagram**
```mermaid
classDiagram
    class suite {
        +load(environment_name, midi_file, seed, stretch, shift)
        +REPERTOIRE_150
        +ETUDE_12
        +DEBUG
    }
    class tasks {
        +self_actuated_piano
        +piano_with_shadow_hands
        +piano_with_one_shadow_hand
    }
    class piano {
        +Piano
        +Key
    }
    class music {
        +MidiFile
        +NoteTrajectory
        +load(path, stretch, shift)
    }
    class shadow_hand {
        +ShadowHand
        +HandSide
    }
    class viewer {
        +launch(env, policy)
        +renderer
    }
    class wrappers {
        +PianoSoundVideoWrapper
        +CanonicalSpecWrapper
    }
    
    suite --> tasks : uses
    tasks --> piano : uses
    tasks --> shadow_hand : uses
    tasks --> music : uses
    viewer --> piano : visualizes
    viewer --> shadow_hand : visualizes
```

Sources: [setup.py:36-48](), [robopianist/suite/__init__.py:15-102]()

## Task Hierarchy

Tasks in RoboPianist follow a hierarchical structure, with specialized tasks inheriting from more general base tasks:

**Task Class Hierarchy**
```mermaid
classDiagram
    class "composer::Task" {
        <<interface>>
        +get_reward()
        +initialize_episode(physics)
        +before_step(physics, action)
        +after_step(physics)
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
    class SelfActuatedPiano {
        -midi: MidiFile
        -n_steps_lookahead: int
        -reward_fn: CompositeReward
    }
    class PianoWithShadowHands {
        -midi: MidiFile
        -trajectory: NoteTrajectory
        -wrong_press_termination: bool
        -n_steps_lookahead: int
    }
    class PianoWithOneShadowHand {
        -midi: MidiFile
        -hand_side: HandSide
    }
    
    "composer::Task" <|-- PianoOnlyTask
    PianoOnlyTask <|-- PianoTask
    PianoOnlyTask <|-- SelfActuatedPiano
    PianoTask <|-- PianoWithShadowHands
    PianoTask <|-- PianoWithOneShadowHand
```

Sources: [examples/piano_with_shadow_hands_env.py:58-77](), [robopianist/suite/__init__.py:87-93]()

## Environment Integration

The RoboPianist environment integrates with the DM Control framework, providing standardized interfaces for reinforcement learning algorithms:

**Environment Interface Diagram**
```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Task
    participant Physics
    participant Reward
    
    Agent->>Environment: reset()
    Environment->>Task: initialize_episode(physics)
    Task->>Physics: reset()
    Physics-->>Task: 
    Task-->>Environment: TimeStep
    Environment-->>Agent: observation
    
    loop until done
        Agent->>Environment: step(action)
        Environment->>Task: before_step(physics, action)
        Task->>Physics: apply_action(action)
        Physics->>Physics: step()
        Environment->>Task: after_step(physics)
        Task->>Reward: calculate()
        Reward-->>Task: reward_value
        Task-->>Environment: TimeStep
        Environment-->>Agent: observation, reward
    end
```

Sources: [examples/piano_with_shadow_hands_env.py:100-142]()

## System Dependencies

RoboPianist is built on several key dependencies that enable its functionality:

| Dependency | Purpose |
|------------|---------|
| MuJoCo | Physics engine for simulation |
| dm_control | Reinforcement learning environment framework |
| pyfluidsynth | Audio synthesis from MIDI |
| note_seq | MIDI file processing |
| pretty_midi | MIDI file manipulation |
| mujoco_utils | Utilities for MuJoCo integration |

Sources: [setup.py:36-48]()

## Configuration Options

The RoboPianist system supports various configuration options to customize the environment:

| Option | Description | Default |
|--------|-------------|---------|
| primitive_fingertip_collisions | Use simplified collision shapes for fingertips | False |
| reduced_action_space | Use reduced dimensionality control | False |
| gravity_compensation | Apply gravity compensation to hands | False |
| n_steps_lookahead | Number of steps to look ahead in the MIDI file | 1 |
| disable_fingering_reward | Turn off fingering-specific rewards | False |
| disable_colorization | Disable key color changes when pressed | False |
| disable_hand_collisions | Disable collision detection between hands | False |

Sources: [examples/piano_with_shadow_hands_env.py:37-49](), [examples/piano_with_shadow_hands_env.py:58-76]()

The Core Components work together to provide a flexible, realistic piano playing simulation environment. For more detailed information on specific components, refer to the specialized pages: [Piano Model](#2.1), [Shadow Hands](#2.2), and [Task Framework](#2.3).

---

# Page: Piano Model

# Piano Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/models/piano/midi_module.py](robopianist/models/piano/midi_module.py)
- [robopianist/models/piano/piano.py](robopianist/models/piano/piano.py)

</details>



The Piano Model is a core component of the RoboPianist system that simulates a full-size standard 88-key digital piano. This document covers the piano's physical simulation model, how it tracks key states, generates MIDI messages, and interfaces with other components of the system. For information about the Shadow Hands that interact with the piano, see [Shadow Hands](#2.2).

## Overview

The piano model consists of two main components:
1. The physical piano model simulated in MuJoCo
2. A MIDI module that converts physical key activations into MIDI messages

```mermaid
graph TD
    subgraph "Piano Entity"
        A["Piano class"]
        B["MidiModule"]
        C["PianoObservables"]
    end
    
    A -->|"contains"| B
    A -->|"provides"| C
    
    D["Physics Simulation"] -->|"updates key states"| A
    A -->|"sends key activations"| B
    B -->|"generates"| E["MIDI Messages"]
    
    C -->|"exposes"| F["joints_pos"]
    C -->|"exposes"| G["activation"]
    C -->|"exposes"| H["state"]
    C -->|"exposes"| I["sustain_state"]
```

Sources: [robopianist/models/piano/piano.py:35-276](), [robopianist/models/piano/midi_module.py:26-136]()

## Piano Physical Model

The `Piano` class ([robopianist/models/piano/piano.py:35-276]()) is implemented as a composer.Entity in the DM Control framework. It builds a MuJoCo model with 88 individual piano keys, each represented as a body with a joint that allows rotation (simulating key presses).

### Key Components

- **Piano Keys**: 88 independent bodies with hinge joints that allow rotation
- **Base Structure**: The foundation that holds all keys
- **Key Sensors**: Monitors key positions to detect activations
- **Actuators** (optional): Can be added for direct control in self-actuated piano tasks
- **Sustain Pedal**: Simulated as a single control input

```mermaid
classDiagram
    class Piano {
        -MjcfRootElement _mjcf_root
        -MidiModule _midi_module
        -bool _change_color_on_activation
        -bool _add_actuators
        -array _state
        -array _activation
        -array _sustain_state
        -array _sustain_activation
        +initialize_episode()
        +after_substep()
        +apply_action()
        +apply_sustain()
    }
    
    class MidiModule {
        -array _prev_activation
        -array _prev_sustain_activation
        -list _midi_messages
        +initialize_episode()
        +after_substep()
        +get_latest_midi_messages()
        +get_all_midi_messages()
    }
    
    class PianoObservables {
        +joints_pos()
        +activation()
        +state()
        +sustain_state()
        +sustain_activation()
    }
    
    Piano *-- MidiModule : contains
    Piano *-- PianoObservables : provides
```

Sources: [robopianist/models/piano/piano.py:35-75](), [robopianist/models/piano/piano.py:144-163]()

### Key Activation Mechanism

The piano uses thresholds to determine when a key is considered "activated":

- **Key Threshold**: Set at 0.5 degrees (0.00872665 radians) of rotation
- **Sustain Threshold**: Set at 0.5 (on a scale of 0 to 1)

When a key's rotation exceeds the threshold, it's considered pressed, and the corresponding MIDI message is generated. The key also changes color (by default) to provide visual feedback.

```mermaid
flowchart TD
    A["Physics Step"] --> B{"Update Key States"}
    B --> C["Clip joint positions to limits"]
    C --> D["Normalize states"]
    D --> E{"Is key pressed?\n(threshold check)"}
    E -->|"Yes"| F["Set activation[key] = True"]
    E -->|"No"| G["Set activation[key] = False"]
    
    H["Piano.after_substep()"] --> B
    F --> I["Update key color"]
    G --> I
    
    J["Send activations to MidiModule"]
    F --> J
    G --> J
    
    J --> K["Generate MIDI messages"]
```

Sources: [robopianist/models/piano/piano.py:154-162](), [robopianist/models/piano/piano.py:178-193]()

### Piano Configuration Options

The Piano model offers several configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Name of the piano (used as prefix in MJCF) | "piano" |
| `add_actuators` | Add actuators for direct control | False |
| `change_color_on_activation` | Change key color when pressed | True |

Sources: [robopianist/models/piano/piano.py:38-54]()

## MIDI Module

The `MidiModule` ([robopianist/models/piano/midi_module.py:26-136]()) is responsible for tracking key state changes and generating appropriate MIDI messages.

### Key Functions:

1. **Track Key States**: Compares current key activations with previous ones to detect changes
2. **Generate MIDI Messages**: Creates NoteOn, NoteOff, SustainOn, and SustainOff messages
3. **Register Callbacks**: Interfaces with audio synthesizers to produce sound

```mermaid
sequenceDiagram
    participant P as "Piano"
    participant M as "MidiModule"
    participant S as "Synthesizer"
    
    P->>M: Initialize episode
    P->>P: Update key state
    P->>M: after_substep(activation, sustain_activation)
    
    M->>M: Compare with previous activations
    
    alt Key newly pressed
        M->>M: Create NoteOn message
        M->>S: Call note_on_callback
    end
    
    alt Key newly released
        M->>M: Create NoteOff message
        M->>S: Call note_off_callback
    end
    
    alt Sustain pedal newly pressed
        M->>M: Create SustainOn message
        M->>S: Call sustain_on_callback
    end
    
    alt Sustain pedal newly released
        M->>M: Create SustainOff message
        M->>S: Call sustain_off_callback
    end
    
    M->>M: Store messages
    M->>M: Update previous activations
```

Sources: [robopianist/models/piano/midi_module.py:47-98]()

### MIDI Message Generation

The module generates the following types of MIDI messages:

1. **NoteOn**: When a key transitions from not-pressed to pressed
2. **NoteOff**: When a key transitions from pressed to not-pressed  
3. **SustainOn**: When the sustain pedal transitions from not-pressed to pressed
4. **SustainOff**: When the sustain pedal transitions from pressed to not-pressed

The messages include timestamps from the physics simulation, allowing for accurate timing during playback.

Sources: [robopianist/models/piano/midi_module.py:64-94]()

### Callback System

The MidiModule provides a callback system to integrate with external synthesizers:

```python
# Callback registration methods
register_synth_note_on_callback(callback) 
register_synth_note_off_callback(callback)
register_synth_sustain_on_callback(callback)
register_synth_sustain_off_callback(callback)
```

Sources: [robopianist/models/piano/midi_module.py:110-136]()

## Piano Observables

The piano model exposes several observables through the `PianoObservables` class ([robopianist/models/piano/piano.py:279-336]()), which provides information about the piano state to agents or other components:

| Observable | Description | Type |
|------------|-------------|------|
| `joints_pos` | Raw joint positions of all piano keys | ndarray (88,) |
| `activation` | Boolean indicating if each key is pressed | ndarray (88,) of float64 |
| `state` | Normalized key positions (0 to 1) | ndarray (88,) |
| `sustain_state` | State of the sustain pedal | ndarray (1,) |
| `sustain_activation` | Boolean indicating if sustain is activated | ndarray (1,) of float64 |

Sources: [robopianist/models/piano/piano.py:279-336]()

## Using the Piano in Tasks

The piano model supports two main interaction modes:

### 1. Self-Actuated Mode

When initialized with `add_actuators=True`, the piano keys can be directly controlled through its actuators. This mode is used in the SelfActuatedPiano task, which serves as a simplified version of the piano playing task.

```python
# Example of controlling a self-actuated piano
piano = Piano(add_actuators=True)
# ...
action = np.zeros(89)  # 88 keys + 1 sustain pedal
action[60] = 1.0  # Press middle C
piano.apply_action(physics, action, random_state)
```

Sources: [robopianist/models/piano/piano.py:208-218]()

### 2. Physics-Driven Mode

When initialized with the default `add_actuators=False`, the piano keys respond to physical interactions (such as the shadow hands pressing the keys). This mode is used in the PianoWithShadowHands and PianoWithOneShadowHand tasks.

Sources: [robopianist/models/piano/piano.py:178-193]()

## Integration with Sound Generation

The piano model generates MIDI messages that can be routed to a synthesizer for sound generation. The system includes a FluidSynth integration that can convert these MIDI messages into audio using soundfonts. For more details on audio synthesis, see the [Soundfonts](#3.2) page.

```mermaid
graph LR
    A["Piano Model"] -->|"key presses"| B["MidiModule"]
    B -->|"MIDI Messages"| C["FluidSynth"]
    C -->|"loads"| D["Soundfont (SF2)"]
    C -->|"produces"| E["Audio Output"]
```

Sources: [robopianist/models/piano/midi_module.py:26-32](), [robopianist/models/piano/midi_module.py:100-106]()

---

# Page: Shadow Hands

# Shadow Hands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/models/arenas/stage.py](robopianist/models/arenas/stage.py)
- [robopianist/models/hands/shadow_hand.py](robopianist/models/hands/shadow_hand.py)
- [robopianist/models/hands/shadow_hand_test.py](robopianist/models/hands/shadow_hand_test.py)
- [robopianist/suite/tasks/base.py](robopianist/suite/tasks/base.py)

</details>



This document describes the Shadow Hand models used in the RoboPianist system for piano playing tasks. The Shadow Hands provide dexterous manipulation capabilities based on the Shadow Hand E3M5 robotic hand. For information about how these hands are used in specific tasks, see [Task Framework](#2.3).

## 1. Overview

The Shadow Hand component in RoboPianist is a simulation of the Shadow Hand E3M5, a sophisticated robotic hand designed for dexterous manipulation. The system includes models for both left and right hands, with configurable degrees of freedom and sensing capabilities to enable realistic piano playing.

```mermaid
graph TD
    A["ShadowHand Class"] --> B["Left Hand Model"]
    A --> C["Right Hand Model"]
    
    B --> D["Forearm Body"]
    C --> E["Forearm Body"]
    
    D --> F["Finger Segments"]
    E --> G["Finger Segments"]
    
    F --> H["Joints & Actuators"]
    G --> I["Joints & Actuators"]
    
    H --> J["Sensors"]
    I --> K["Sensors"]
    
    J --> L["Observables"]
    K --> M["Observables"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [robopianist/models/hands/shadow_hand.py:88-108]()

## 2. Architecture and Components

The Shadow Hand is implemented as a composer entity that can be attached to an arena. Each hand consists of:

- A forearm body serving as the base
- Five fingers (thumb, index, middle, ring, little)
- Joints that allow movement
- Actuators that control the joints
- Various sensors that provide feedback

```mermaid
classDiagram
    class "ShadowHand" {
        -mjcf_model: MjcfRootElement
        -side: HandSide
        -joints: Sequence[MjcfElement]
        -actuators: Sequence[MjcfElement]
        -fingertip_sites: Sequence[MjcfElement]
        -n_forearm_dofs: int
        +action_spec(physics): BoundedArray
        +apply_action(physics, action): None
    }

    class "base.Hand" {
        <<interface>>
        +action_spec(physics): BoundedArray
        +apply_action(physics, action): None
    }

    class "ShadowHandObservables" {
        +joints_pos(): Observable
        +joints_vel(): Observable
        +actuators_force(): Observable
        +actuators_velocity(): Observable
        +actuators_power(): Observable
        +fingertip_positions(): Observable
        +fingertip_force(): Observable
    }

    "base.Hand" <|-- "ShadowHand"
    "ShadowHand" o-- "ShadowHandObservables"
```

Sources: [robopianist/models/hands/shadow_hand.py:88-145](), [robopianist/models/hands/shadow_hand.py:390-434]()

## 3. Configuration Options

The Shadow Hand can be configured with several options when instantiated:

| Option | Description | Default |
|--------|-------------|---------|
| `name` | Name of the hand, used as prefix in MJCF name attributes | `"rh_shadow_hand"` or `"lh_shadow_hand"` |
| `side` | Which side (left or right) to model | `HandSide.RIGHT` |
| `primitive_fingertip_collisions` | Whether to use simplified collision geometry for fingertips | `False` |
| `restrict_wrist_yaw_range` | Whether to restrict wrist yaw joint range | `False` |
| `reduced_action_space` | Whether to use a reduced action space by disabling certain joints | `False` |
| `forearm_dofs` | Which degrees of freedom to add to the forearm | `("forearm_tx", "forearm_ty")` |

Example code for instantiating a Shadow Hand:

```python
hand = shadow_hand.ShadowHand(
    side=HandSide.RIGHT,
    primitive_fingertip_collisions=True,
    reduced_action_space=False,
    forearm_dofs=("forearm_tx", "forearm_ty", "forearm_tz")
)
```

Sources: [robopianist/models/hands/shadow_hand.py:91-127](), [robopianist/models/hands/shadow_hand_test.py:57-62]()

## 4. Degrees of Freedom

The Shadow Hand has multiple degrees of freedom that enable realistic hand movements.

### 4.1 Hand Joints

The hand includes joints for the wrist, thumb, and fingers. When using the full action space, the following joints are available:

- Wrist joints (WRJ1, WRJ2)
- Thumb joints (THJ1-5)
- Finger joints for index, middle, ring, and little fingers

If the reduced action space option is enabled, certain joints (THJ5, THJ1, LFJ5) are disabled to simplify control.

### 4.2 Forearm Degrees of Freedom

The forearm can have additional degrees of freedom defined in `_FOREARM_DOFS`:

| DOF Name | Joint Type | Axis | Stiffness | Joint Range | Description |
|----------|------------|------|-----------|-------------|-------------|
| `forearm_tx` | slide | (-1, 0, 0) | 300 | Dynamic | Horizontal movement along piano |
| `forearm_ty` | slide | (0, 0, 1) | 300 | (0.0, 0.06) | Vertical movement |
| `forearm_tz` | slide | (0, 1, 0) | 1000 | (-0.04, 0.0) | Forward/backward movement |
| `forearm_roll` | hinge | (0, 0, 1) | 300 | (-0.25, 0.25) | Roll rotation |
| `forearm_pitch` | hinge | (1, 0, 0) | 50 | (0, 0.15) | Pitch rotation |
| `forearm_yaw` | hinge | (0, -1, 0) | 300 | (-0.25, 0.25) | Yaw rotation |

Note: The `forearm_tx` range is dynamically set based on the piano's length when the task is initialized.

```mermaid
graph LR
    A["Forearm"] --> B["Horizontal Movement\n(forearm_tx)"]
    A --> C["Vertical Movement\n(forearm_ty)"]
    A --> D["Forward/Backward\n(forearm_tz)"]
    A --> E["Roll\n(forearm_roll)"]
    A --> F["Pitch\n(forearm_pitch)"]
    A --> G["Yaw\n(forearm_yaw)"]
    A --> H["Wrist Joints"] --> I["Fingers"]
```

Sources: [robopianist/models/hands/shadow_hand.py:30-68](), [robopianist/models/hands/shadow_hand.py:73-77]()

## 5. Fingertips and Sensors

Each Shadow Hand includes sensors and sites at the fingertips to enable interaction with the piano keys and gather feedback.

### 5.1 Fingertip Order

The fingertips are consistently ordered as:

1. Thumb (`thdistal`)
2. Index finger (`ffdistal`)
3. Middle finger (`mfdistal`)
4. Ring finger (`rfdistal`)
5. Little finger (`lfdistal`)

### 5.2 Sensor Types

The Shadow Hand includes multiple sensor types:

| Sensor Type | Description | Location |
|-------------|-------------|----------|
| Joint Torque | Measures torque on joints | At each joint |
| Actuator Velocity | Measures actuator velocities | For each actuator |
| Actuator Force | Measures forces applied by actuators | For each actuator |
| Touch | Measures contact forces | At each fingertip |

Sources: [robopianist/models/hands/shadow_hand.py:190-270](), [robopianist/models/hands/shadow_hand_test.py:109-114]()

## 6. Observables

The Shadow Hand provides several observables for monitoring its state and interactions:

```mermaid
flowchart TD
    A["ShadowHandObservables"] --> B["Joint Observables"]
    A --> C["Actuator Observables"]
    A --> D["Position Observables"]
    A --> E["Force Observables"]

    B --> B1["joints_pos"]
    B --> B2["joints_pos_cos_sin"]
    B --> B3["joints_vel"]
    B --> B4["joints_torque"]

    C --> C1["actuators_force"]
    C --> C2["actuators_velocity"]
    C --> C3["actuators_power"]

    D --> D1["position"]
    D --> D2["fingertip_positions"]

    E --> E1["fingertip_force"]
```

These observables provide comprehensive data about the hand's state, including:

- Joint positions (both raw and cos/sin transformed)
- Joint velocities and torques
- Actuator forces, velocities, and power consumption
- Hand position in world coordinates
- Fingertip positions
- Contact forces at fingertips

Sources: [robopianist/models/hands/shadow_hand.py:390-434](), [robopianist/models/hands/shadow_hand_test.py:154-174]()

## 7. Integration with Piano Tasks

The Shadow Hands are integrated into the piano playing tasks by attaching them to the arena and positioning them on either side of the piano.

### 7.1 Hand Positioning

The hands are positioned with these default settings:

| Hand | Position | Quaternion |
|------|----------|------------|
| Left Hand | (0.4, -0.15, 0.13) | (-1, -1, 1, 1) |
| Right Hand | (0.4, 0.15, 0.13) | (-1, -1, 1, 1) |

The forearms can be slightly rotated inward to mimic a more natural human posture.

### 7.2 Task Integration

In the `PianoTask` class, both hands are added to the arena and their joint ranges are adjusted based on the piano's dimensions. This ensures the hands can reach all keys while maintaining realistic constraints.

```mermaid
graph TD
    A["PianoTask"] --> B["Create ShadowHand\ninstances"]
    B --> C["Configure joint ranges\nbased on piano size"]
    C --> D["Attach hands to arena"]
    D --> E["Position hands\non either side of piano"]
    
    F["Environment"] --> G["Agent actions"]
    G --> H["ShadowHand.apply_action()"]
    H --> I["Physics simulation"]
    I --> J["Piano key activation"]
    I --> K["Observable updates"]
    K --> L["Agent observations"]
```

Sources: [robopianist/suite/tasks/base.py:93-145](), [robopianist/suite/tasks/base.py:149-197]()

## 8. Action Space

The action space of the Shadow Hand depends on its configuration:

- **Full Action Space**: Includes all hand actuators plus the configured forearm DOFs
- **Reduced Action Space**: Excludes certain joints (THJ5, THJ1, LFJ5) to simplify control

The `action_spec()` method returns a `BoundedArray` specifying the dimensions and ranges of valid actions. When an action is received, the `apply_action()` method sets the control signals for the actuators.

Sources: [robopianist/models/hands/shadow_hand.py:372-387]()

## 9. Customization

The Shadow Hand can be customized in several ways:

1. **Forearm DOFs**: Adding or removing degrees of freedom from the forearm
2. **Collision Geometry**: Using simplified collision geometry for faster simulation
3. **Joint Constraints**: Restricting joint ranges for more realistic movement
4. **Action Space**: Using a reduced action space for simpler control

These customization options allow researchers to balance simulation fidelity against computational efficiency, depending on their specific research needs.

Sources: [robopianist/models/hands/shadow_hand.py:91-127](), [robopianist/models/hands/shadow_hand_test.py:44-62]()

---

# Page: Task Framework

# Task Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/piano_with_shadow_hands_env.py](examples/piano_with_shadow_hands_env.py)
- [robopianist/suite/__init__.py](robopianist/suite/__init__.py)
- [robopianist/suite/tasks/piano_with_one_shadow_hand.py](robopianist/suite/tasks/piano_with_one_shadow_hand.py)
- [robopianist/suite/tasks/piano_with_shadow_hands.py](robopianist/suite/tasks/piano_with_shadow_hands.py)
- [robopianist/suite/tasks/self_actuated_piano.py](robopianist/suite/tasks/self_actuated_piano.py)
- [robopianist/viewer/views.py](robopianist/viewer/views.py)

</details>



The Task Framework in RoboPianist provides the structure for defining piano-playing tasks with varying levels of complexity. This framework implements the reinforcement learning environment interface while encapsulating the specific mechanics of piano playing with robotic hands. For information about specific reward functions used in these tasks, see [Reward System](#2.4).

## Task Hierarchy

The RoboPianist task framework is built around a hierarchical structure of task classes that progressively add functionality.

```mermaid
classDiagram
    class "composer::Task" {
        <<interface>>
        +get_reward()
        +should_terminate_episode()
        +initialize_episode()
        +before_step()
        +after_step()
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
    
    "composer::Task" <|-- "PianoOnlyTask"
    "PianoOnlyTask" <|-- "PianoTask"
    "PianoOnlyTask" <|-- "SelfActuatedPiano"
    "PianoTask" <|-- "PianoWithShadowHands"
    "PianoTask" <|-- "PianoWithOneShadowHand"
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:49-499](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:41-388](), [robopianist/suite/tasks/self_actuated_piano.py:73-243]()

## Task Components and Interactions

The RoboPianist tasks combine several key components to create a piano-playing environment:

```mermaid
flowchart TD
    subgraph "Task Framework"
        A["Task (Environment)"] --> B["MIDI Processor"]
        A --> C["Physics Simulation"]
        A --> D["Reward System"]
        A --> E["Observation System"]
        
        B --> B1["MidiFile"]
        B --> B2["NoteTrajectory"]
        
        C --> C1["Piano Model"]
        C --> C2["Shadow Hands"]
        
        D --> D1["CompositeReward"]
        D1 --> D2["key_press_reward"]
        D1 --> D3["sustain_reward"]
        D1 --> D4["energy_reward"]
        D1 --> D5["fingering_reward"]
        
        E --> E1["Piano State"]
        E --> E2["Hand State"]
        E --> E3["Goal State"]
        E --> E4["Fingering State"]
        
        B2 --> F["Goal Generation"]
        F --> E3
        F --> D2
    end
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:104-128](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:94-109](), [robopianist/suite/tasks/self_actuated_piano.py:98-113]()

## Common Task Features

All tasks in the RoboPianist framework share several key features:

1. **MIDI File Integration**: Tasks accept a MIDI file that defines the sequence of notes to be played.

2. **Goal State Management**: Tasks maintain a goal state that represents which keys should be pressed at current and future timesteps.

3. **Composite Reward Function**: Tasks use a composite reward function that combines different components.

4. **Environment Lifecycle Management**: Tasks implement the standard environment methods (initialize_episode, before_step, after_step, get_reward, should_terminate_episode).

5. **Observation Generation**: Tasks provide observations of piano state, hand state, and goal state.

| Task Feature | Description |
|--------------|-------------|
| MIDI Processing | Convert MIDI files to note trajectories for piano playing |
| Goal State | Track which keys should be pressed at each timestep |
| Reward Function | Composite reward with multiple components |
| Observation Space | Piano state, hand state, goal state, etc. |
| Action Space | Varies by task (piano actuators or hand joints) |
| Episode Management | Initialize, step, and terminate episodes |

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:143-229](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:133-174](), [robopianist/suite/tasks/self_actuated_piano.py:134-174]()

## Task Lifecycle

The task framework follows a standard reinforcement learning environment lifecycle:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Task
    participant Physics
    
    Agent->>Environment: reset()
    Environment->>Task: initialize_episode()
    Task->>Task: _reset_quantities_at_episode_init()
    Task->>Task: _reset_trajectory()
    Task->>Task: _add_observables()
    Environment->>Agent: TimeStep(observation)
    
    loop Until Episode End
        Agent->>Environment: step(action)
        Environment->>Task: before_step(action)
        Task->>Physics: apply_action()
        Environment->>Physics: step()
        Environment->>Task: after_step()
        Task->>Task: _update_goal_state()
        Task->>Task: _update_fingering_state()
        Environment->>Task: get_reward()
        Task->>Task: _compute_rewards()
        Environment->>Task: should_terminate_episode()
        Environment->>Agent: TimeStep(observation, reward)
    end
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:169-220](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:140-174](), [robopianist/suite/tasks/self_actuated_piano.py:136-174]()

## Task Types

RoboPianist implements three main task types, offering different levels of complexity:

### 1. Self-Actuated Piano

The simplest task where the piano keys are directly actuated without the need for shadow hands. This task serves as a baseline and is useful for testing the reward functions and MIDI processing.

```python
SelfActuatedPiano(
    midi: MidiFile,
    n_steps_lookahead: int = 0,
    trim_silence: bool = False,
    reward_type: RewardType = RewardType.NEGATIVE_L2,
    augmentations: Optional[Sequence[Variation]] = None,
)
```

- **Action Space**: Direct control of all piano keys and sustain pedal
- **Reward Function**: Primarily based on key press accuracy
- **Use Case**: Testing MIDI processing and reward functions

Sources: [robopianist/suite/tasks/self_actuated_piano.py:73-243]()

### 2. Piano with Shadow Hands

The most complex task where two shadow hands (left and right) must play the piano according to the MIDI file. This task involves full dexterous control of both hands.

```python
PianoWithShadowHands(
    midi: MidiFile,
    n_steps_lookahead: int = 1,
    n_seconds_lookahead: Optional[float] = None,
    trim_silence: bool = False,
    wrong_press_termination: bool = False,
    initial_buffer_time: float = 0.0,
    disable_fingering_reward: bool = False,
    disable_forearm_reward: bool = False,
    disable_colorization: bool = False,
    disable_hand_collisions: bool = False,
    augmentations: Optional[Sequence[Variation]] = None,
    energy_penalty_coef: float = 5e-3,
    randomize_hand_positions: bool = False,
)
```

- **Action Space**: Control of all joints in both shadow hands plus sustain pedal
- **Reward Function**: Combination of key press accuracy, fingering, energy efficiency, and sustain pedal
- **Use Case**: Full dexterous control benchmark

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:49-499]()

### 3. Piano with One Shadow Hand

An intermediate task where a single shadow hand (either left or right) must play the piano. This reduces the complexity compared to the full two-hand task.

```python
PianoWithOneShadowHand(
    midi: MidiFile,
    hand_side: HandSide,
    n_steps_lookahead: int = 1,
    n_seconds_lookahead: Optional[float] = None,
    trim_silence: bool = False,
    wrong_press_termination: bool = False,
    initial_buffer_time: float = 0.0,
    disable_fingering_reward: bool = False,
    disable_colorization: bool = False,
    augmentations: Optional[Sequence[Variation]] = None,
)
```

- **Action Space**: Control of all joints in one shadow hand plus sustain pedal
- **Reward Function**: Similar to PianoWithShadowHands but for a single hand
- **Use Case**: Simpler dexterous control task

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:41-388]()

## Observation and Action Spaces

Each task type provides a specific observation and action space:

### Observation Space

```mermaid
flowchart TD
    subgraph "Observation Space"
        A["Task Observations"] --> B["Piano Observations"]
        A --> C["Hand Observations"]
        A --> D["Goal Observations"]
        
        B --> B1["piano.state"]
        B --> B2["piano.sustain_state"]
        
        C --> C1["hand.joints_pos"]
        C --> C2["hand.position"]
        
        D --> D1["goal"]
        D --> D2["fingering"]
        
        D1 --> D1a["Current goal keys"]
        D1 --> D1b["Future goal keys"]
        D1 --> D1c["Sustain pedal goals"]
        
        D2 --> D2a["Finger-to-key mapping"]
    end
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:414-449](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:320-369](), [robopianist/suite/tasks/self_actuated_piano.py:230-243]()

### Action Space

The action space varies by task:

1. **SelfActuatedPiano**: 
   - Direct control of each piano key (0.0 to 1.0)
   - Sustain pedal control (0.0 to 1.0)

2. **PianoWithShadowHands**:
   - Right hand joint positions
   - Left hand joint positions
   - Sustain pedal control (0.0 to 1.0)

3. **PianoWithOneShadowHand**:
   - Single hand joint positions
   - Sustain pedal control (0.0 to 1.0)

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:226-237](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:190-204](), [robopianist/suite/tasks/self_actuated_piano.py:180-189]()

## Goal State Management

A critical aspect of the task framework is how it manages goal states derived from MIDI files:

```mermaid
flowchart LR
    A["MIDI File"] --> B["NoteTrajectory.from_midi()"]
    B --> C["self._notes"]
    B --> D["self._sustains"]
    
    C --> E["_update_goal_state()"]
    D --> E
    
    E --> F["self._goal_state"]
    F --> G["Observable: goal"]
    
    E --> H["n_steps_lookahead"]
    
    I["Task.after_step()"] --> J["self._goal_current = self._goal_state[0]"]
    
    K["Task.get_reward()"] --> L["_compute_key_press_reward()"]
    J --> L
```

The `_update_goal_state()` method, called during observation generation, creates a goal state matrix that includes the current timestep and future timesteps (based on `n_steps_lookahead`). This allows the agent to see upcoming notes.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:371-389](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:277-295](), [robopianist/suite/tasks/self_actuated_piano.py:210-228]()

## Integration with RoboPianist System

The task framework is integrated with the broader RoboPianist system through the `suite.load()` function:

```python
def load(
    environment_name: str,
    midi_file: Optional[Path] = None,
    seed: Optional[int] = None,
    stretch: float = 1.0,
    shift: int = 0,
    recompile_physics: bool = False,
    legacy_step: bool = True,
    task_kwargs: Optional[Mapping[str, Any]] = None,
) -> composer.Environment:
    # Load MIDI file
    # Create task
    # Create environment
    # Return environment
```

This function creates an environment with the appropriate task based on the environment name or MIDI file.

Sources: [robopianist/suite/__init__.py:50-93]()

## Example Usage

Here's how to create a piano playing task with two shadow hands:

```python
# Load a MIDI file
midi = music.load("path/to/midi.mid")

# Create a task
task = PianoWithShadowHands(
    midi=midi,
    n_steps_lookahead=2,
    trim_silence=True,
    wrong_press_termination=False
)

# Create an environment with the task
env = composer_utils.Environment(
    task=task,
    random_state=seed,
    strip_singleton_obs_buffer_dim=True
)

# Use the environment for reinforcement learning
obs = env.reset()
action = agent.act(obs)
timestep = env.step(action)
```

Sources: [examples/piano_with_shadow_hands_env.py:57-93]()

## Conclusion

The RoboPianist Task Framework provides a flexible structure for creating piano-playing tasks of varying complexity. It handles the core functionality of environment lifecycle management, reward computation, and observation generation, while allowing for customization of specific task parameters. The three main task types—SelfActuatedPiano, PianoWithShadowHands, and PianoWithOneShadowHand—offer a progression of complexity for dexterous control research.

For more details on specific components, see:
- [Self-Actuated Piano Task](#2.3.1)
- [Piano with Shadow Hands Task](#2.3.2)
- [Piano with One Shadow Hand Task](#2.3.3)
- [Reward System](#2.4)

---

# Page: Self-Actuated Piano Task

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

# Page: Piano with Shadow Hands Task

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

# Page: Piano with One Shadow Hand Task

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

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/suite/tasks/piano_with_one_shadow_hand.py](robopianist/suite/tasks/piano_with_one_shadow_hand.py)
- [robopianist/suite/tasks/piano_with_shadow_hands.py](robopianist/suite/tasks/piano_with_shadow_hands.py)
- [robopianist/suite/tasks/self_actuated_piano.py](robopianist/suite/tasks/self_actuated_piano.py)
- [robopianist/viewer/views.py](robopianist/viewer/views.py)

</details>



The Reward System in RoboPianist provides the learning signal that guides agents to play piano pieces accurately using shadow hands. This page documents the different reward components, how they are calculated, and how they can be configured across different tasks.

For information about the tasks that use these rewards, see [Task Framework](#2.3).

## Reward System Architecture

RoboPianist uses a composite reward approach that combines multiple reward components into a single scalar value. Each task initializes a `CompositeReward` object and adds various reward functions based on the task requirements.

```mermaid
graph TD
    A["CompositeReward"] --> B["key_press_reward"]
    A --> C["sustain_reward"]
    A --> D["energy_reward"]
    A --> E["fingering_reward (optional)"]
    A --> F["forearm_reward (optional)"]
    A --> G["ot_fingering_reward (fallback)"]
    
    B --> B1["Correct key presses"]
    B --> B2["Avoid incorrect presses"]
    
    C --> C1["Sustain pedal timing"]
    
    D --> D1["Minimize energy use"]
    
    E --> E1["Use correct fingers for keys"]
    
    F --> F1["Avoid hand collision"]
    
    G --> G1["Optimal fingering assignment"]
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:130-145](robopianist/suite/tasks/piano_with_shadow_hands.py:130-145)

## Reward Calculation Process

During each environment step, the reward is calculated by summing the individual reward components:

```mermaid
sequenceDiagram
    participant Agent
    participant Task
    participant CompositeReward
    
    Agent->>Task: Apply action
    Task->>Task: Update environment state
    Task->>CompositeReward: get_reward(physics)
    CompositeReward->>CompositeReward: Compute key_press_reward
    CompositeReward->>CompositeReward: Compute sustain_reward
    CompositeReward->>CompositeReward: Compute energy_reward
    CompositeReward->>CompositeReward: Compute fingering_reward (if enabled)
    CompositeReward->>CompositeReward: Compute forearm_reward (if enabled)
    CompositeReward->>CompositeReward: Sum all rewards
    CompositeReward->>Task: Return total reward
    Task->>Agent: Return observation and reward
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:206-207](robopianist/suite/tasks/piano_with_shadow_hands.py:206-207)

## Reward Components

### Key Press Reward

The key press reward encourages the agent to press the correct keys at the right time and avoid pressing incorrect keys. It comprises two parts:

1. **Correct Key Press Reward (0.5)**: Rewards pressing keys that should be active according to the MIDI file.
2. **Incorrect Key Press Penalty (0.5)**: Penalizes pressing keys that should not be active.

```python
def _compute_key_press_reward(self, physics: mjcf.Physics) -> float:
    # Find keys that should be pressed
    on = np.flatnonzero(self._goal_current[:-1])
    rew = 0.0
    
    # Reward for pressing the correct keys
    if on.size > 0:
        actual = np.array(self.piano.state / self.piano._qpos_range[:, 1])
        rews = tolerance(
            self._goal_current[:-1][on] - actual[on],
            bounds=(0, _KEY_CLOSE_ENOUGH_TO_PRESSED),
            margin=(_KEY_CLOSE_ENOUGH_TO_PRESSED * 10),
            sigmoid="gaussian",
        )
        rew += 0.5 * rews.mean()
        
    # Penalty for pressing incorrect keys
    off = np.flatnonzero(1 - self._goal_current[:-1])
    rew += 0.5 * (1 - float(self.piano.activation[off].any()))
    return rew
```

The constant `_KEY_CLOSE_ENOUGH_TO_PRESSED = 0.05` determines how close a key must be to the fully pressed position to receive the maximum reward.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:279-298](robopianist/suite/tasks/piano_with_shadow_hands.py:279-298)

### Fingering Reward

The fingering reward encourages the agent to use the correct fingers for each key, based on fingering information from the MIDI file. It calculates the distance between each fingertip and its target key:

```python
def _compute_fingering_reward(self, physics: mjcf.Physics) -> float:
    # Calculate distances between fingertips and their target keys
    distances = _distance_finger_to_key(self._rh_keys_current, self.right_hand)
    distances += _distance_finger_to_key(self._lh_keys_current, self.left_hand)
    
    # If no keys to press, return 0
    if not distances:
        return 0.0
    
    # Apply tolerance function to distances
    rews = tolerance(
        np.hstack(distances),
        bounds=(0, _FINGER_CLOSE_ENOUGH_TO_KEY),
        margin=(_FINGER_CLOSE_ENOUGH_TO_KEY * 10),
        sigmoid="gaussian",
    )
    return float(np.mean(rews))
```

The constant `_FINGER_CLOSE_ENOUGH_TO_KEY = 0.01` determines how close a fingertip must be to the key to receive the maximum reward.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:300-331](robopianist/suite/tasks/piano_with_shadow_hands.py:300-331)

### Optimal Transport Fingering Reward

When fingering information is not available in the MIDI file, an alternative fingering reward based on optimal transport is used:

```python
def _compute_ot_fingering_reward(self, physics: mjcf.Physics) -> float:
    # Calculate fingertip positions
    fingertip_pos = [physics.bind(finger).xpos.copy() for finger in self.left_hand.fingertip_sites]
    fingertip_pos += [physics.bind(finger).xpos.copy() for finger in self.right_hand.fingertip_sites]
    
    # Calculate positions of keys to press
    keys_to_press = np.flatnonzero(self._goal_current[:-1])
    if keys_to_press.shape[0] == 0:
        return 1.0  # No keys to press
    
    # Calculate distance matrix between fingers and keys
    dist = np.full((len(fingertip_pos), len(key_pos)), 100.)
    for i, finger in enumerate(fingertip_pos):
        for j, key in enumerate(key_pos):
            dist[i, j] = np.linalg.norm(key - finger)
    
    # Find optimal assignment (Hungarian algorithm)
    row_ind, col_ind = linear_sum_assignment(dist)
    dist = dist[row_ind, col_ind]
    
    # Calculate reward using tolerance function
    rews = tolerance(
        dist,
        bounds=(0, _FINGER_CLOSE_ENOUGH_TO_KEY),
        margin=(_FINGER_CLOSE_ENOUGH_TO_KEY * 10),
        sigmoid="gaussian",
    )
    return float(np.mean(rews))
```

This approach uses the Hungarian algorithm to find the optimal assignment of fingers to keys, minimizing the total distance.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:333-369](robopianist/suite/tasks/piano_with_shadow_hands.py:333-369)

### Energy Reward

The energy reward incentivizes the agent to minimize energy consumption:

```python
def _compute_energy_reward(self, physics: mjcf.Physics) -> float:
    rew = 0.0
    for hand in [self.right_hand, self.left_hand]:
        power = hand.observables.actuators_power(physics).copy()
        rew -= self._energy_penalty_coef * np.sum(power)
    return rew
```

The constant `_ENERGY_PENALTY_COEF = 5e-3` determines the strength of the energy penalty.

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:271-277](robopianist/suite/tasks/piano_with_shadow_hands.py:271-277)

### Sustain Reward

The sustain reward encourages the agent to correctly use the sustain pedal according to the MIDI file:

```python
def _compute_sustain_reward(self, physics: mjcf.Physics) -> float:
    return tolerance(
        self._goal_current[-1] - self.piano.sustain_activation[0],
        bounds=(0, _KEY_CLOSE_ENOUGH_TO_PRESSED),
        margin=(_KEY_CLOSE_ENOUGH_TO_PRESSED * 10),
        sigmoid="gaussian",
    )
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:261-269](robopianist/suite/tasks/piano_with_shadow_hands.py:261-269)

### Forearm Reward

In tasks with two hands, the forearm reward prevents collision between the forearms:

```python
def _compute_forearm_reward(self, physics: mjcf.Physics) -> float:
    if collision_utils.has_collision(
        physics,
        [g.full_identifier for g in self.right_hand.root_body.geom],
        [g.full_identifier for g in self.left_hand.root_body.geom],
    ):
        return 0.0
    return 0.5
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:251-259](robopianist/suite/tasks/piano_with_shadow_hands.py:251-259)

## Tolerance Function

Many reward components use a tolerance function from `dm_control.utils.rewards` to calculate rewards. This function smoothly maps the distance between the current state and the goal state to a reward between 0 and 1:

```python
def tolerance(x, bounds=(0.0, 0.0), margin=0.0, sigmoid='gaussian', value_at_margin=0.1):
  """Returns 1 when x falls within bounds, between 0 and 1 otherwise."""
  # Implementation details omitted
```

The function parameters:
- `bounds`: Defines the range where the reward is 1.0
- `margin`: Controls how quickly the reward decays outside the bounds
- `sigmoid`: The shape of the decay function ('gaussian', 'linear', 'cosine', 'tanh')

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:264-269](robopianist/suite/tasks/piano_with_shadow_hands.py:264-269)

## Task-Specific Reward Configurations

Different tasks in RoboPianist use different combinations of reward components:

```mermaid
graph TD
    A["Task Types"] --> B["PianoWithShadowHands"]
    A --> C["PianoWithOneShadowHand"]
    A --> D["SelfActuatedPiano"]
    
    B --> B1["key_press_reward"]
    B --> B2["sustain_reward"]
    B --> B3["energy_reward"]
    B --> B4["fingering_reward"]
    B --> B5["forearm_reward"]
    
    C --> C1["key_press_reward"]
    C --> C2["sustain_reward"]
    C --> C3["energy_reward"]
    C --> C4["fingering_reward"]
    
    D --> D1["key_press_reward"]
```

The table below summarizes the reward components used by each task:

| Task | Key Press | Sustain | Energy | Fingering | Forearm | OT Fingering |
|------|:---------:|:-------:|:------:|:---------:|:-------:|:------------:|
| PianoWithShadowHands | ✓ | ✓ | ✓ | ✓* | ✓* | ✓** |
| PianoWithOneShadowHand | ✓ | ✓ | ✓ | ✓* | - | - |
| SelfActuatedPiano | ✓ | - | - | - | - | - |

\* If not disabled via configuration  
\** Used as fallback when fingering information is not available

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:130-145](robopianist/suite/tasks/piano_with_shadow_hands.py:130-145), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:112-119](robopianist/suite/tasks/piano_with_one_shadow_hand.py:112-119), [robopianist/suite/tasks/self_actuated_piano.py:106-108](robopianist/suite/tasks/self_actuated_piano.py:106-108)

## Configuring Rewards

Tasks can be configured to enable or disable specific reward components through constructor parameters:

```python
def __init__(
    self,
    midi: midi_file.MidiFile,
    # ... other parameters ...
    disable_fingering_reward: bool = False,
    disable_forearm_reward: bool = False,
    energy_penalty_coef: float = _ENERGY_PENALTY_COEF,
    # ... other parameters ...
):
```

Key configuration options:
- `disable_fingering_reward`: If `True`, disables the fingering reward
- `disable_forearm_reward`: If `True`, disables the forearm reward
- `energy_penalty_coef`: Coefficient for the energy penalty (default: 5e-3)

Sources: [robopianist/suite/tasks/piano_with_shadow_hands.py:58-63](robopianist/suite/tasks/piano_with_shadow_hands.py:58-63)

## Alternative Reward Types in SelfActuatedPiano

The `SelfActuatedPiano` task offers two different reward types for key pressing:

1. **NEGATIVE_L2** (default): Negative L2 distance between predictions and targets
   ```python
   def negative_l2_distance(predictions: np.ndarray, targets: np.ndarray) -> float:
       return -np.sqrt(np.sum((predictions - targets) ** 2))
   ```

2. **NEGATIVE_XENT**: Negative binary cross-entropy between predictions and targets
   ```python
   def negative_binary_cross_entropy(predictions: np.ndarray, targets: np.ndarray) -> float:
       log_p = np.log(predictions + _EPS)
       log_1_minus_p = np.log(1 - predictions + _EPS)
       return np.sum(targets * log_p + (1 - targets) * log_1_minus_p)
   ```

Sources: [robopianist/suite/tasks/self_actuated_piano.py:38-69](robopianist/suite/tasks/self_actuated_piano.py:38-69)

## Implementation Details

The reward system is implemented across several key files:

1. **PianoWithShadowHands**: Contains rewards for the two-handed piano task
   - [robopianist/suite/tasks/piano_with_shadow_hands.py](robopianist/suite/tasks/piano_with_shadow_hands.py)

2. **PianoWithOneShadowHand**: Contains rewards for the single-handed piano task
   - [robopianist/suite/tasks/piano_with_one_shadow_hand.py](robopianist/suite/tasks/piano_with_one_shadow_hand.py)

3. **SelfActuatedPiano**: Contains rewards for the self-actuated piano task
   - [robopianist/suite/tasks/self_actuated_piano.py](robopianist/suite/tasks/self_actuated_piano.py)

The reward values are integrated into the task environment through the `get_reward` method, which calls `self._reward_fn.compute(physics)` to calculate the total reward for each step.

---

# Page: Music Processing

# Music Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/music/data/README.md](robopianist/music/data/README.md)
- [robopianist/music/midi_file.py](robopianist/music/midi_file.py)

</details>



This page provides an overview of the music processing subsystem in RoboPianist. We'll cover how musical data is represented, processed, and utilized throughout the system. The music processing subsystem is a core component that bridges musical data (MIDI files) with the simulation environment, enabling robotic hands to play piano pieces.

For information about the piano simulation model, see [Piano Model](#2.1). For details on task definitions that use musical data, see [Task Framework](#2.3).

## Overview

The music processing subsystem is responsible for:

1. Loading and parsing MIDI files
2. Converting MIDI data into usable formats for the simulation
3. Supporting musical manipulations (transposition, tempo changes)
4. Sound synthesis for playback and feedback

```mermaid
flowchart TB
    subgraph "Music Processing Subsystem"
        A["MidiFile"] --> B["NoteTrajectory"]
        A -->|"synthesize()"| C["FluidSynth"]
        C --> D["Audio Output"]
        
        E["MIDI Sources"] --> A
        E --> E1["PIG Dataset"]
        E --> E2["Rousseau MIDIs"]
        
        B --> F["Task System"]
        F --> F1["SelfActuatedPiano"]
        F --> F2["PianoWithShadowHands"]
    end
```

**Music Processing Subsystem Overview**

Sources: [robopianist/music/midi_file.py:167-284](), [robopianist/music/midi_file.py:286-387]()

## MIDI Representation

At the core of the music processing subsystem is the `MidiFile` class, which provides an abstraction for working with MIDI files.

### MidiFile Class

The `MidiFile` class encapsulates a NoteSequence (from the `note_seq` library) and provides methods for loading, saving, and manipulating MIDI data.

```mermaid
classDiagram
    class MidiFile {
        +seq: NoteSequence
        +from_file(filename): MidiFile
        +save(filename): None
        +stretch(factor): MidiFile
        +transpose(amount): MidiFile
        +trim_silence(): MidiFile
        +synthesize(): np.ndarray
        +play(): None
        +has_fingering(): bool
        +duration: float
        +n_notes: int
        +title: str
        +artist: str
    }
```

**MidiFile Class Structure**

Key features of the `MidiFile` class include:

- **Loading and saving**: Load MIDI files (`.mid` or `.proto`) from disk and save them back
- **Musical manipulations**:
  - `stretch`: Adjust the tempo by a factor (>1 makes it slower, <1 makes it faster)
  - `transpose`: Shift all notes up or down by a specified number of semitones
  - `trim_silence`: Remove silence from the beginning and end of the MIDI file
- **Audio synthesis**: Convert MIDI data to audio using FluidSynth
- **Metadata access**: Get duration, note count, title, and artist information

Sources: [robopianist/music/midi_file.py:167-284]()

### PianoNote Class

The `PianoNote` class represents a single piano note with all its relevant attributes.

```mermaid
classDiagram
    class PianoNote {
        +number: int
        +velocity: int
        +key: int
        +name: str
        +fingering: int
        +create(number, velocity, fingering): PianoNote
    }
```

**PianoNote Class Structure**

Attributes of a `PianoNote`:
- `number`: MIDI pitch number (21-108 for piano)
- `velocity`: Note velocity (0-127, representing how hard the key was struck)
- `key`: Piano key number (0-87, mapping to the keys on a standard piano)
- `name`: Note name in scientific pitch notation (e.g., "C4")
- `fingering`: Finger to use for this note (-1 if not specified)

Sources: [robopianist/music/midi_file.py:120-163]()

### Note Name and Number Conversion

The system provides utility functions for converting between different note representations:

1. **MIDI number ↔ Note name** (e.g., 60 ↔ "C4")
2. **Key number ↔ MIDI number** (e.g., 0 ↔ 21, which is A0 on a piano)
3. **Key number ↔ Note name** (e.g., 0 ↔ "A0")

These conversion functions allow different parts of the system to work with the most convenient representation for their needs.

```mermaid
flowchart LR
    subgraph "Note Representation Conversions"
        A["MIDI Number"] <-->|"midi_number_to_note_name()\nnote_name_to_midi_number()"| B["Note Name"]
        A <-->|"midi_number_to_key_number()\nkey_number_to_midi_number()"| C["Key Number"]
        B <-->|"note_name_to_key_number()\nkey_number_to_note_name()"| C
    end
```

**Note Representation Conversion Functions**

Sources: [robopianist/music/midi_file.py:39-117]()

## Note Trajectories

While the `MidiFile` class represents the static musical score, the `NoteTrajectory` class translates it into a time series format that can be directly used by the simulation environment.

### NoteTrajectory Class

The `NoteTrajectory` class discretizes a MIDI file into a sequence of timesteps, each containing the active notes and the sustain pedal state at that moment.

```mermaid
classDiagram
    class NoteTrajectory {
        +dt: float
        +notes: List[List[PianoNote]]
        +sustains: List[int]
        +from_midi(midi, dt): NoteTrajectory
        +seq_to_trajectory(seq, dt): Tuple
        +trim_silence(): NoteTrajectory
        +add_initial_buffer_time(time): NoteTrajectory
        +to_piano_roll(): np.ndarray
    }
    NoteTrajectory --> PianoNote: contains
```

**NoteTrajectory Class Structure**

Key attributes and methods:
- `dt`: Time step interval in seconds
- `notes`: List of lists of `PianoNote` objects, where the outer list is indexed by time step
- `sustains`: List indicating whether the sustain pedal is active at each time step
- `from_midi`: Static method to create a trajectory from a `MidiFile`
- `to_piano_roll`: Converts the trajectory to a 2D piano roll representation

The `NoteTrajectory` is particularly important for the robotic tasks as it provides a clear sequence of notes to be played at specific time steps, which directly informs the desired state for the robotic hands.

Sources: [robopianist/music/midi_file.py:286-414]()

## Music Data Flow

The following diagram illustrates how musical data flows through the RoboPianist system:

```mermaid
flowchart TB
    subgraph "Data Sources"
        A1["Rousseau MIDIs"]
        A2["PIG Dataset"]
    end
    
    subgraph "Music Processing"
        B["MidiFile"] --> C["Manipulation"]
        C --> C1["stretch()"]
        C --> C2["transpose()"]
        C --> C3["trim_silence()"]
        
        B --> D["NoteTrajectory"]
        B --> E["Audio Synthesis"]
    end
    
    subgraph "Task System"
        F["Task Classes"]
        F1["SelfActuatedPiano"]
        F2["PianoWithShadowHands"]
        F3["PianoWithOneShadowHand"]
        D --> F
    end
    
    A1 --> B
    A2 --> B
    E -->|"FluidSynth"| G["Audio Output"]
    F1 --> H["Simulation"]
    F2 --> H
    F3 --> H
```

**Music Data Flow in RoboPianist**

1. **Data Sources**:
   - The system includes built-in MIDI files from Rousseau performances
   - The Piano Fingering (PIG) dataset can be preprocessed for use with the system

2. **Processing Pipeline**:
   - MIDI files are loaded into the `MidiFile` class
   - They can be manipulated (stretched, transposed, trimmed)
   - Converted to `NoteTrajectory` for use in tasks
   - Synthesized to audio for playback

3. **Integration with Tasks**:
   - Note trajectories inform the desired state for various piano tasks
   - They provide the sequence of keys to be pressed and when

Sources: [robopianist/music/midi_file.py](), [robopianist/music/data/README.md]()

## MIDI Data Sources

RoboPianist uses MIDI data from two main sources:

### Built-in Rousseau MIDIs

The system includes two MIDI files containing short snippets from Rousseau performances. These MIDIs are used for debugging and demonstration purposes.

### PIG Dataset

The Piano Fingering (PIG) dataset contains MIDI files with detailed fingering information, which is valuable for training agents with proper finger technique. The dataset needs to be:

1. Downloaded from the official website
2. Preprocessed using the `robopianist preprocess` command
3. The processed files are stored as `.proto` files in the `pig_single_finger` directory

```mermaid
flowchart TB
    A["Raw PIG Dataset"] -->|"Download"| B["Original MIDI Files"]
    B -->|"robopianist preprocess"| C["Processed .proto Files"]
    C --> D["MidiFile.from_file()"]
    D --> E["Use in RoboPianist Tasks"]
```

**PIG Dataset Processing Pipeline**

Sources: [robopianist/music/data/README.md]()

## Integration with Sound Generation

The `MidiFile` class integrates with FluidSynth for audio synthesis using soundfonts:

```mermaid
flowchart LR
    A["MidiFile"] -->|"synthesize()"| B["midi_synth.fluidsynth()"]
    B --> C["waveform"]
    A -->|"play()"| D["audio.play_sound()"]
    B --> D
    E["SF2_PATH"] --> B
```

**Sound Synthesis Flow**

The system uses:
- FluidSynth for converting MIDI to audio
- Configurable soundfonts (specified by the `SF2_PATH` variable)
- A simple audio playback system for immediate feedback

For more details on soundfonts and audio generation, see [Soundfonts](#3.2).

Sources: [robopianist/music/midi_file.py:239-250]()

## Usage in Task Definitions

The music processing components, particularly `MidiFile` and `NoteTrajectory`, are central to the task definitions in RoboPianist:

1. **SelfActuatedPiano**: Uses a `MidiFile` to determine which keys should be actuated at each step
2. **PianoWithShadowHands**: Converts a `MidiFile` to a `NoteTrajectory` to define target notes for the shadow hands
3. **PianoWithOneShadowHand**: Uses similar logic but for a single hand

For more details on how these music processing components integrate with tasks, see [Task Framework](#2.3).

Sources: [robopianist/music/midi_file.py:167-284](), [robopianist/music/midi_file.py:286-414]()

## Conclusion

The music processing subsystem serves as the bridge between musical data and the simulation environment in RoboPianist. It provides classes and utilities for loading, manipulating, and representing MIDI data in formats that can be directly used by the piano tasks. The system's modular design allows for flexibility in how musical data is processed and utilized throughout the simulation.

For more detailed information on specific aspects of music processing, see:
- [MIDI Files and Note Trajectories](#3.1)
- [Soundfonts](#3.2)
- [PIG Dataset](#3.3)

---

# Page: MIDI Files and Note Trajectories

# MIDI Files and Note Trajectories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/midi_data_to_file.py](examples/midi_data_to_file.py)
- [robopianist/music/midi_file.py](robopianist/music/midi_file.py)
- [robopianist/music/midi_file_test.py](robopianist/music/midi_file_test.py)

</details>



This document explains how the RoboPianist system processes musical data, specifically focusing on MIDI files and their conversion to time-series note trajectories for use in piano playing tasks. This module serves as the foundation for all music-related operations in the system, converting symbolic music representations into a format suitable for robotic piano playing.

## Overview

The RoboPianist system uses MIDI (Musical Instrument Digital Interface) files as its primary music data format. These files are processed and converted into discrete time-series representations called Note Trajectories, which are then used by the various piano playing tasks to determine which keys should be pressed at each time step.

```mermaid
flowchart TD
    A["MIDI File (.mid/.proto)"] --> B["MidiFile Class"]
    B --> |"manipulation"| C["stretch()"]
    B --> |"manipulation"| D["transpose()"]
    B --> |"manipulation"| E["trim_silence()"]
    B --> |"playback"| F["synthesize()"]
    B --> |"playback"| G["play()"]
    B --> |"conversion"| H["NoteTrajectory.from_midi()"]
    H --> I["NoteTrajectory"]
    I --> J["notes[timestep][note_idx]"]
    I --> K["sustains[timestep]"]
    I --> L["Piano Task Parameters"]
```

Sources: [robopianist/music/midi_file.py:167-284](), [robopianist/music/midi_file.py:286-414]()

## MIDI File Representation

The `MidiFile` class provides an abstraction for working with MIDI files in the RoboPianist system. It wraps the `NoteSequence` from the `note_seq` library, offering a more convenient interface for manipulation and playback.

### Key Components of the MidiFile Class

```mermaid
classDiagram
    class MidiFile {
        +seq: NoteSequence
        +from_file(filename): MidiFile
        +save(filename): None
        +stretch(factor): MidiFile
        +transpose(amount): MidiFile
        +trim_silence(): MidiFile
        +synthesize(): np.ndarray
        +play(): None
        +has_fingering(): bool
        +duration: float
        +n_notes: int
        +title: str
        +artist: str
    }
```

Sources: [robopianist/music/midi_file.py:167-284]()

### Loading and Saving MIDI Files

The `MidiFile` class provides static methods for loading MIDI files from disk and instance methods for saving them:

```python
# Load a MIDI file
midi = MidiFile.from_file("path/to/file.mid")  # or .proto

# Save a MIDI file
midi.save("path/to/output.mid")  # or .proto
```

Sources: [robopianist/music/midi_file.py:174-200](), [examples/midi_data_to_file.py:15-35]()

### MIDI File Manipulation

The `MidiFile` class provides several methods for manipulating MIDI data:

| Method | Description | Parameters |
|--------|-------------|------------|
| `stretch` | Change the tempo of the MIDI file | `factor`: Values > 1 slow down, values < 1 speed up |
| `transpose` | Change the pitch of all notes | `amount`: Number of semitones (positive = up, negative = down) |
| `trim_silence` | Remove leading and trailing silence | None |

Sources: [robopianist/music/midi_file.py:204-237]()

### MIDI Playback

The `MidiFile` class provides methods for audio synthesis and playback:

```python
# Synthesize the MIDI file to a waveform
waveform = midi.synthesize(sampling_rate=44100)

# Play the MIDI file through the system's audio output
midi.play(sampling_rate=44100)
```

Sources: [robopianist/music/midi_file.py:239-250]()

## Piano Notes

The `PianoNote` class represents a single piano note with various properties, serving as the basic building block for note trajectories.

```mermaid
classDiagram
    class PianoNote {
        +number: int
        +velocity: int
        +key: int
        +name: str
        +fingering: int
        +create(number, velocity, fingering): PianoNote
    }
```

Sources: [robopianist/music/midi_file.py:120-163]()

### Note Properties

Each `PianoNote` instance contains the following properties:

| Property | Description | Range |
|----------|-------------|-------|
| `number` | MIDI pitch number | 21-108 for piano (A0-C8) |
| `velocity` | Note velocity (how hard the key was struck) | 0-127 |
| `key` | Piano key number | 0-87 |
| `name` | Note name in scientific pitch notation | e.g., "C4" |
| `fingering` | Optional finger assignment | -1 (none), 0-4 (right hand), 5-9 (left hand) |

Sources: [robopianist/music/midi_file.py:120-139]()

### Note Conversions

The system provides utility functions for converting between different note representations:

```mermaid
flowchart LR
    A["Note Name (e.g., 'C4')"] <-->|"note_name_to_midi_number()"| B["MIDI Number (e.g., 60)"]
    B <-->|"midi_number_to_key_number()"| C["Key Number (e.g., 39)"]
    A <-->|"note_name_to_key_number()"| C
```

Sources: [robopianist/music/midi_file.py:39-118]()

## Note Trajectories

A `NoteTrajectory` is a time-discretized representation of a MIDI file, designed specifically for use in robotic piano playing tasks. It breaks down continuous MIDI events into discrete time steps, making it easier to determine the target notes at each step of the simulation.

```mermaid
classDiagram
    class NoteTrajectory {
        +dt: float
        +notes: List[List[PianoNote]]
        +sustains: List[int]
        +from_midi(midi, dt): NoteTrajectory
        +seq_to_trajectory(seq, dt): Tuple[List[List[PianoNote]], List[int]]
        +trim_silence(): NoteTrajectory
        +add_initial_buffer_time(initial_buffer_time): NoteTrajectory
        +to_piano_roll(): np.ndarray
    }
```

Sources: [robopianist/music/midi_file.py:286-414]()

### Structure of a Note Trajectory

A note trajectory consists of:

1. `dt`: The time step size in seconds
2. `notes`: A list where each element is a list of `PianoNote` objects active at that time step
3. `sustains`: A list indicating whether the sustain pedal is active (1) or inactive (0) at each time step

```mermaid
flowchart TD
    A["NoteTrajectory"] --> B["dt = 0.01 seconds"]
    A --> C["notes (List[List[PianoNote]])"]
    A --> D["sustains (List[int])"]
    
    C --> C1["timestep 0: []"]
    C --> C2["timestep 1: [PianoNote(C4, vel=80)]"]
    C --> C3["timestep 2: [PianoNote(C4, vel=80), PianoNote(E4, vel=60)]"]
    C --> C4["..."]
    
    D --> D1["timestep 0: 0"]
    D --> D2["timestep 1: 0"]
    D --> D3["timestep 2: 1"]
    D --> D4["..."]
```

Sources: [robopianist/music/midi_file.py:286-308]()

### Creating a Note Trajectory

Note trajectories are typically created from MIDI files using the `from_midi` method:

```python
# Load a MIDI file
midi = MidiFile.from_file("path/to/file.mid")

# Create a note trajectory with a time step of 0.01 seconds
trajectory = NoteTrajectory.from_midi(midi, dt=0.01)
```

The conversion process involves:

1. Converting the MIDI sequence to a piano roll representation
2. Identifying active notes at each time step
3. Tracking the sustain pedal state

Sources: [robopianist/music/midi_file.py:309-362]()

### Managing Consecutive Note Presses

The system correctly handles repeated notes in MIDI files. When the same note is pressed consecutively (released and then pressed again), the note trajectory will show:

1. The first press of the note
2. An empty timestep to indicate the release
3. The second press of the note

This ensures that the robot will fully release and press the key again, rather than trying to sustain the note, which is critical for accurate performance.

Sources: [robopianist/music/midi_file_test.py:176-196]()

### Sustain Pedal Handling

The note trajectory also tracks the state of the sustain pedal through the `sustains` list:

- When a control change message for the sustain pedal (CC #64) is encountered, the state is updated
- Values of 1 indicate the pedal is pressed, 0 indicates it is released

Applications can use this information to control a simulated sustain pedal in tasks.

Sources: [robopianist/music/midi_file_test.py:197-211]()

## Integration with Piano Tasks

Note trajectories are a core component of the RoboPianist task framework. They are used to:

1. Define target notes for the robot to play at each time step
2. Determine when the sustain pedal should be activated
3. Provide fingering information when available (from annotated MIDI files)

```mermaid
flowchart LR
    A["MIDI File"] --> B["MidiFile"]
    B --> C["NoteTrajectory"]
    C --> D["PianoWithShadowHands Task"]
    C --> E["PianoWithOneShadowHand Task"]
    C --> F["SelfActuatedPiano Task"]
    
    D --> G["Rewards Calculation"]
    E --> G
    F --> G
    
    G --> H["key_press_reward"]
    G --> I["sustain_reward"]
    G --> J["fingering_reward"]
```

Sources: [robopianist/music/midi_file.py:286-414]()

## Summary

The MIDI Files and Note Trajectories module provides:

1. A robust interface for loading, manipulating, and saving MIDI files
2. Utilities for converting between note representations (names, MIDI numbers, key numbers)
3. A time-discretized representation of musical data suitable for robotic piano playing
4. Support for sustain pedal and fingering information

This system serves as the foundation for the musical understanding capabilities of the RoboPianist project, bridging the gap between symbolic music representation and physical piano playing.

---

# Page: Soundfonts

# Soundfonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/faq.md](docs/faq.md)
- [docs/soundfonts.md](docs/soundfonts.md)
- [scripts/get_soundfonts.sh](scripts/get_soundfonts.sh)

</details>



This page documents the soundfont system in RoboPianist, which is essential for audio generation. Soundfonts provide the sampled piano sounds used when simulating piano playing. For information about how MIDI files are processed before reaching the soundfont system, see [MIDI Files and Note Trajectories](#3.1).

## What are Soundfonts?

Soundfonts (`.sf2` files) are sample-based instrument libraries that contain audio recordings of musical instruments mapped to MIDI note numbers and velocity values. In RoboPianist, soundfonts provide the piano sounds that are triggered when keys are pressed in the simulation, enabling realistic audio output.

## Soundfont Architecture in RoboPianist

Soundfonts are integrated into the music processing pipeline through FluidSynth, a software synthesizer that converts MIDI events into audio.

```mermaid
graph LR
    A["MIDI File"] --> B["music.load()"]
    B --> C["MidiFile Object"]
    C --> D["MidiFile.synthesize()"]
    D --> E["FluidSynth"]
    E --> F["SF2_PATH Soundfont"]
    F --> G["Audio Output"]
    
    H["Piano Key Press in Simulation"] --> I["MIDI Event"]
    I --> E
```

Sources: System Diagrams (Music Processing Pipeline)

The system uses the `SF2_PATH` variable defined in `robopianist/__init__.py` to locate the soundfont file for FluidSynth. This path is referenced whenever audio needs to be generated from MIDI events.

## Included Soundfonts

RoboPianist includes two soundfonts with different characteristics:

| Soundfont | Size | Creator | License | Description |
|-----------|------|---------|---------|-------------|
| `TimGM6mb.sf2` | 6 MB | Tim Brechbill | GNU GPL | Lightweight general MIDI soundfont, originally from Musescore 1.0 |
| `SalamanderGrandPiano.sf2` | 1.27 GB | Alexander Holm | Public Domain | High-quality, detailed piano soundfont with realistic timbre |

Sources: `docs/soundfonts.md`

The Salamander Grand Piano soundfont is recommended for the most realistic piano sound, while TimGM6mb provides a smaller alternative for environments with limited storage.

## Soundfont Management

### Installation Process

During RoboPianist installation, soundfonts are automatically downloaded and installed by the `get_soundfonts.sh` script:

```mermaid
graph TD
    A["scripts/get_soundfonts.sh"] --> B["Download SalamanderGrandPiano"]
    B --> C["Install to third_party/soundfonts/"]
    C --> D["Copy to robopianist/soundfonts/"]
```

Sources: `scripts/get_soundfonts.sh`

The script performs these specific actions:
1. Downloads the Salamander Grand Piano soundfont from freepats.zenvoid.org
2. Extracts the soundfont archive
3. Installs the soundfont to `third_party/soundfonts/`
4. Copies it to `robopianist/soundfonts/` for use by the system

### Command-Line Interface

RoboPianist provides a CLI tool for soundfont management:

```
robopianist soundfont [COMMAND]
```

This utility allows listing available soundfonts, downloading additional soundfonts, and configuring the active soundfont.

Sources: System Diagrams (Development and Deployment Infrastructure)

## Using Custom Soundfonts

You can use your own soundfont with RoboPianist by following these steps:

1. Ensure your soundfont is in `.sf2` format (other formats are not supported)
2. Update the `SF2_PATH` in `robopianist/__init__.py` to point to your soundfont's location:

```python
# Example modification in robopianist/__init__.py
SF2_PATH = "/path/to/your/custom_piano.sf2"
```

Sources: `docs/faq.md`

## Complete Soundfont Integration Flow

The following diagram illustrates the complete flow of MIDI processing and sound generation in RoboPianist:

```mermaid
graph TD
    A["MIDI File"] --> B["music.load()"]
    B --> C["MidiFile Object"]
    
    C --> D1["Manipulation (Optional)"]
    D1 --> D2["stretch()"]
    D1 --> D3["transpose()"]
    D1 --> D4["trim_silence()"]
    
    C --> E["synthesize()"]
    E --> F["FluidSynth"]
    F --> G["SF2_PATH"]
    G --> H["Audio Output"]
    
    I["Piano Simulation"] --> J["Key Press Events"]
    J --> K["MIDI Events"]
    K --> F
```

Sources: System Diagrams (Music Processing Pipeline)

When a key is pressed in the piano simulation, it generates a MIDI event. This event is processed by FluidSynth, which uses the configured soundfont to produce the corresponding piano sound. The same pathway is used when playing back MIDI files through the `synthesize()` method.

## Troubleshooting

Common issues related to soundfonts:

- **FluidSynth Import Error**: If you encounter `ImportError("Couldn't find the FluidSynth library.")`, ensure FluidSynth is properly installed on your system. See the [FAQ](#6) for solutions.
- **Missing Soundfont**: Verify that the soundfont file exists at the location specified by `SF2_PATH`.
- **Audio Quality Issues**: If piano sounds lack realism, try switching to the higher-quality SalamanderGrandPiano soundfont.
- **Symbol Errors**: For errors like `OSError: undefined symbol ffi_type_uint32`, see the workaround in the [FAQ](#6).

Sources: `docs/faq.md`

## Additional Resources

For additional soundfonts or more information:

- [Musescore Soundfonts](https://musescore.org/en/handbook/3/soundfonts-and-sfz-files)
- [Soundfonts4u](https://sites.google.com/site/soundfonts4u/)
- [FreePats](https://freepats.zenvoid.org/) - Source of the SalamanderGrandPiano soundfont

Sources: `docs/soundfonts.md`

---

# Page: PIG Dataset

# PIG Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset.md](docs/dataset.md)
- [robopianist/music/data/README.md](robopianist/music/data/README.md)

</details>



The Piano Fingering (PIG) Dataset is a collection of piano music pieces with annotated fingering information used in RoboPianist for training and evaluating robotic piano playing. This page explains how to obtain, preprocess, and use the PIG dataset within the RoboPianist framework. For information about general MIDI processing and note trajectories, see [MIDI Files and Note Trajectories](#3.1).

## Dataset Overview

The PIG Dataset contains piano performances with detailed fingering annotations that specify which fingers should be used to press which keys during piano performances. This information is crucial for developing agents that can play the piano with human-like fingering techniques. The dataset includes multiple piano pieces with standardized fingering annotations, providing a ground truth for optimal finger placements.

Sources:
- [docs/dataset.md]()
- [robopianist/music/data/README.md]()

## Obtaining the Dataset

Due to licensing restrictions, the PIG dataset is not distributed with RoboPianist. You must download it separately:

1. Visit the [PIG website](https://beam.kisarazu.ac.jp/~saito/research/PianoFingeringDataset/)
2. Register for an account at the [registration page](https://beam.kisarazu.ac.jp/~saito/research/PianoFingeringDataset/register.php)
3. Download the dataset file `PianoFingeringDataset_v1.2.zip`
4. Extract the folder `PianoFingeringDataset_v1.2` from the zip file

Sources:
- [docs/dataset.md:3-5]()

## Preprocessing for RoboPianist

After downloading the dataset, you need to preprocess it for use with RoboPianist:

1. Open a terminal
2. Run the preprocessing command:
   ```bash
   robopianist preprocess --dataset-dir /PATH/TO/PianoFingeringDataset_v1.2
   ```
3. This will create a directory called `pig_single_finger` in `robopianist/music/data`

Sources:
- [docs/dataset.md:7-13]()
- [robopianist/music/data/README.md:7-9]()

## Validating the Installation

To verify that the dataset was successfully preprocessed:

```bash
robopianist --check-pig-exists
```

If successful, it will print `PIG dataset is ready to use!`

Sources:
- [docs/dataset.md:15-21]()

## Integration with RoboPianist

Once preprocessed, the PIG dataset is integrated into the RoboPianist music processing pipeline. The preprocessed MIDI files (saved as `.proto` files) are accessed through the `music.PIG_MIDIS` module and can be used in various tasks:

- The files contain both musical notes and fingering annotations
- These annotations guide the shadow hands to use the correct fingers for pressing keys
- The dataset enables the creation of piano-playing tasks with proper fingering techniques

The fingering information is particularly important for the `PianoWithShadowHands` and `PianoWithOneShadowHand` tasks, where realistic finger positioning is critical for successful piano playing.

Sources:
- System Architecture Diagram 3 (Music Processing Pipeline)

## Diagrams

### PIG Dataset Processing Workflow

```mermaid
flowchart TD
    DownloadDataset["Download PianoFingeringDataset_v1.2.zip"] --> ExtractZip["Extract PianoFingeringDataset_v1.2 folder"]
    ExtractZip --> Preprocess["robopianist preprocess --dataset-dir PATH"]
    Preprocess --> DataDir["Creates robopianist/music/data/pig_single_finger"]
    DataDir --> Validate["robopianist --check-pig-exists"]
    Validate --> Available["music.PIG_MIDIS becomes available"]
```

Sources:
- [docs/dataset.md:7-21]()
- [robopianist/music/data/README.md:7-9]()

### PIG Dataset Integration with RoboPianist

```mermaid
flowchart LR
    PIGDataset["PIG Dataset"] --> Preprocess["robopianist preprocess"]
    Preprocess --> DataDir["pig_single_finger directory"]
    DataDir --> PIGMIDIS["music.PIG_MIDIS"]
    PIGMIDIS --> Load["music.load() function"]
    Load --> MidiFile["MidiFile objects"]
    MidiFile --> NoteTrajectory["NoteTrajectory.from_midi()"]
    MidiFile --> Synthesize["synthesize() for audio"]
    NoteTrajectory --> PianoTask["PianoTask classes"]
    PianoTask --> SelfActuatedPiano["SelfActuatedPiano"]
    PianoTask --> ShadowHands["PianoWithShadowHands"]
    PianoTask --> OneHand["PianoWithOneShadowHand"]
```

This diagram shows how the PIG dataset integrates with the RoboPianist music processing pipeline, from preprocessing to being used in various piano-playing tasks.

Sources:
- System Architecture Diagram 3 (Music Processing Pipeline)
- System Architecture Diagram 2 (Task and Environment Structure)

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [examples/play_midi_file.py](examples/play_midi_file.py)
- [robopianist/cli.py](robopianist/cli.py)

</details>



This page documents the supporting tools and utilities in the RoboPianist ecosystem that enable users to interact with the system, process data, and extend functionality. For information about core simulation components like the Piano Model and Shadow Hands, see [Core Components](#2), and for details on music processing and representation, see [Music Processing](#3).

## Command-Line Interface

RoboPianist provides a command-line interface (CLI) for common operations like playing MIDI files, preprocessing datasets, and managing soundfonts. The CLI is implemented in the `robopianist` package and can be accessed through the `robopianist` command.

### CLI Structure

```mermaid
flowchart TD
    A["robopianist CLI\n(cli.py:main)"] --> B["player"]
    A --> C["preprocess"]
    A --> D["soundfont"]
    A --> E["Utility Options"]
    
    B --> B1["--midi-file: MIDI path"]
    B --> B2["--stretch: Speed factor"]
    B --> B3["--shift: Semitone shift"]
    
    C --> C1["--dataset-dir: PIG dataset location"]
    C --> C2["--save-dir: Output directory"]
    
    D --> D1["--list: List soundfonts"]
    D --> D2["--change-default: Set default soundfont"]
    D --> D3["--download: Download new soundfonts"]
    
    E --> E1["--version: Print version"]
    E --> E2["--check-pig-exists: Verify PIG dataset"]
```

Sources: [robopianist/cli.py:47-132]()

### Player Command

The `player` command allows users to play MIDI files using FluidSynth for audio synthesis.

```bash
robopianist player --midi-file path/to/midi.mid --stretch 1.5 --shift 2
```

This command loads the specified MIDI file, stretches it by a factor of 1.5 (making it 1.5x faster), shifts it up by 2 semitones, and plays it through the default soundfont.

Sources: [robopianist/cli.py:120-121](), [examples/play_midi_file.py:15-38]()

### Preprocess Command

The `preprocess` command processes the PIG (Piano Fingering) dataset for use with RoboPianist. It converts the dataset's fingering files into protocol buffer format.

```bash
robopianist preprocess --dataset-dir path/to/pig --save-dir path/to/output
```

The preprocessing workflow:

```mermaid
flowchart TD
    A["_preprocess_pig()"] --> B["Read fingering files\nfrom PIG dataset"]
    B --> C["Parse note information\n(Line class)"]
    C --> D["Convert to NoteSequence\nprotobuf format"]
    D --> E["Save as .proto files\nto specified directory"]
    
    B --> F["Filter for first fingering\nversion of each piece"]
    C --> G["Extract onset/offset times,\npitch, velocity, finger"]
    D --> H["Add metadata\n(title, total time)"]
    E --> I["Final filename format:\n{piece}-{number}.proto"]
```

Sources: [robopianist/cli.py:231-289]()

### Soundfont Management

The `soundfont` command provides utilities for managing soundfonts used for MIDI synthesis.

```mermaid
flowchart TD
    A["Soundfont\nManagement"] --> B["--list\n_list_soundfonts()"]
    A --> C["--change-default\n_change_default_soundfont()"]
    A --> D["--download\n_download_soundfont()"]
    
    B --> B1["Scan _SOUNDFONT_DIR\nfor .sf2 files"]
    B --> B2["Display with current\ndefault marked"]
    
    C --> C1["List available soundfonts"]
    C --> C2["Get user selection"]
    C --> C3["_set_default_soundfont()"]
    C3 --> C4["Update .robopianistrc file\nin user's home directory"]
    
    D --> D1["Display available\nsoundfonts to download"]
    D --> D2["_download_file() from URL"]
    D --> D3["Extract and install to\n_SOUNDFONT_DIR"]
```

The CLI provides three operations for soundfont management:

1. **List Soundfonts**: Shows all available soundfonts in the system
   ```bash
   robopianist soundfont --list
   ```

2. **Change Default Soundfont**: Interactively allows changing the default soundfont
   ```bash
   robopianist soundfont --change-default
   ```

3. **Download Soundfonts**: Downloads additional soundfonts from their sources
   ```bash
   robopianist soundfont --download
   ```

Available soundfonts include:
- `TimGM6mb`: A general MIDI soundfont
- `SalamanderGrandPiano`: A high-quality piano soundfont

Sources: [robopianist/cli.py:135-356]()

## Tools Integration

The tools in RoboPianist integrate with the core components of the system to provide a complete workflow for interacting with the piano simulation and music processing.

```mermaid
flowchart TD
    A["CLI Tools"] --> B["Player Command"]
    A --> C["Preprocess Command"]
    A --> D["Soundfont Management"]
    
    B --> E["music.load()"]
    E --> F["MidiFile object"]
    F --> G["FluidSynth"]
    G --> H["Audio Output"]
    
    C --> I["PIG Dataset Processing"]
    I --> J["Protocol Buffers"]
    J --> K["MidiFile objects"]
    K --> L["RoboPianist Tasks"]
    
    D --> M["SF2_PATH"]
    M --> G
    
    L --> N["Piano Model"]
    L --> O["Shadow Hands"]
    
    F --> P["NoteTrajectory"]
    P --> L
```

The CLI tools form a bridge between the raw music data (MIDI files and the PIG dataset) and the simulation components (Piano Model and Shadow Hands). The player command allows direct playback of MIDI files, while the preprocess command converts the PIG dataset into a format that can be used by the piano tasks. The soundfont management ensures that the appropriate soundfonts are available for MIDI synthesis.

Sources: [robopianist/cli.py:15-44](), [examples/play_midi_file.py:15-38]()

## Visualization Tools

RoboPianist includes visualization components for rendering the simulation and visualizing various aspects of the system. The visualization system is built on top of MuJoCo's rendering capabilities and provides different camera views and rendering modes.

The visualization system allows users to:
- View the piano and shadow hands from different angles
- Track key presses and fingering in real-time
- Visualize reward components during training

## Environment Wrappers

Environment wrappers provide additional functionality to the core RoboPianist environments while maintaining the same interface. These wrappers follow a standard pattern where each wrapper takes an environment as input and returns a modified environment with additional features.

Common wrappers include:
- **Pixel Observation Wrappers**: Render the environment as images for vision-based agents
- **Video Recording Wrappers**: Save videos of the environment during execution
- **Logging Wrappers**: Capture additional metrics during environment execution

For more details on how these wrappers integrate with the task framework, see [Task Framework](#2.3).

## Utility Functions Table

| Utility | Description | Location |
|---------|-------------|----------|
| `music.load()` | Loads a MIDI file and returns a `MidiFile` object | `robopianist/music` |
| `MidiFile.play()` | Plays a MIDI file using FluidSynth | `robopianist/music/midi_file.py` |
| `_preprocess_pig()` | Processes the PIG dataset into protocol buffer format | `robopianist/cli.py` |
| `_list_soundfonts()` | Lists available soundfonts | `robopianist/cli.py` |
| `_set_default_soundfont()` | Changes the default soundfont | `robopianist/cli.py` |
| `_download_soundfont()` | Downloads additional soundfonts | `robopianist/cli.py` |

These utilities provide the foundation for interacting with the RoboPianist system, processing music data, and configuring the audio synthesis capabilities.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [robopianist/cli.py](robopianist/cli.py)

</details>



The RoboPianist Command-Line Interface (CLI) provides utilities for playing MIDI files, preprocessing datasets, and managing soundfonts. This document covers the structure and usage of the CLI tools included with RoboPianist.

## Overview

The RoboPianist CLI encompasses several commands for various operations related to the piano simulation and music processing pipeline. These tools help users play MIDI files, preprocess datasets for use with RoboPianist, and manage soundfonts for audio synthesis.

```mermaid
flowchart TD
    A["robopianist CLI"] --> B["--version"]
    A --> C["--check-pig-exists"]
    A --> D["player command"]
    A --> E["preprocess command"]
    A --> F["soundfont command"]
    
    D --> D1["--midi-file"]
    D --> D2["--stretch"]
    D --> D3["--shift"]
    
    E --> E1["--dataset-dir"]
    E --> E2["--save-dir"]
    
    F --> F1["--list"]
    F --> F2["--change-default"]
    F --> F3["--download"]
```

**CLI Command Structure Diagram**

Sources: [robopianist/cli.py:47-133]()

## Installation and Access

The CLI is installed automatically with RoboPianist. Once installed, you can access the CLI using the `robopianist` command in your terminal.

## Global Options

The CLI provides these global options:

| Option | Description |
|--------|-------------|
| `--version` | Display the current version of RoboPianist |
| `--check-pig-exists` | Verify that the PIG dataset was properly downloaded and processed |

Sources: [robopianist/cli.py:50-60]()

## Player Command

The player command allows users to play MIDI files using the RoboPianist audio synthesis system.

### Usage

```
robopianist player --midi-file PATH [--stretch FACTOR] [--shift SEMITONES]
```

### Parameters

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `--midi-file` | Yes | N/A | Path to the MIDI file to play |
| `--stretch` | No | 1.0 | Factor to stretch the MIDI file (e.g., 2.0 = twice as slow) |
| `--shift` | No | 0 | Number of semitones to shift the MIDI file |

### Examples

To play a MIDI file:
```bash
robopianist player --midi-file path/to/song.mid
```

To play a MIDI file at half speed:
```bash
robopianist player --midi-file path/to/song.mid --stretch 2.0
```

To play a MIDI file transposed up by 2 semitones:
```bash
robopianist player --midi-file path/to/song.mid --shift 2
```

Sources: [robopianist/cli.py:64-77](), [robopianist/cli.py:120-121]()

## Preprocess Command

The preprocess command converts the Piano Fingering (PIG) dataset into a format usable by RoboPianist. This process extracts fingering information and converts it to protobuf files.

```mermaid
flowchart TD
    A["robopianist preprocess"] --> B["Read fingering.txt files"]
    B --> C["Parse note information"]
    C --> D["Convert to NoteSequence"]
    D --> E["Save as .proto files"]
    
    F["PIG dataset directory"] --> |"--dataset-dir"| A
    A --> |"--save-dir"| G["Output directory"]
    
    C --> C1["Extract time info"]
    C --> C2["Extract pitch info"]
    C --> C3["Extract finger info"]
    
    style A fill:none
    style F fill:none
    style G fill:none
```

**Preprocess Workflow Diagram**

### Usage

```
robopianist preprocess --dataset-dir PATH [--save-dir PATH]
```

### Parameters

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `--dataset-dir` | Yes | N/A | Directory containing the PIG dataset |
| `--save-dir` | No | `robopianist/music/data/pig_single_finger` | Where to save processed protobuf files |

### Preprocessing Details

The preprocessor:
1. Reads through fingering files from the PIG dataset
2. Extracts note timing, pitch, and fingering information
3. Converts this information to `NoteSequence` protobuf messages
4. Saves the result as protobuf files (.proto) in the target directory

Sources: [robopianist/cli.py:79-90](), [robopianist/cli.py:124](), [robopianist/cli.py:198-289]()

## Soundfont Command

The soundfont command provides tools for managing soundfonts used by RoboPianist for audio synthesis. RoboPianist uses FluidSynth with SF2 soundfonts to generate audio.

```mermaid
flowchart TD
    A["robopianist soundfont"] --> B["--list"]
    A --> C["--change-default"]
    A --> D["--download"]
    
    B --> B1["Display available soundfonts"]
    
    C --> C1["List available soundfonts"]
    C1 --> C2["User selects soundfont"]
    C2 --> C3["Update .robopianistrc file"]
    
    D --> D1["List downloadable soundfonts"]
    D1 --> D2["User selects soundfont"]
    D2 --> D3["Download from URL"]
    D3 --> D4["Extract files if needed"]
    D4 --> D5["Move to soundfonts directory"]
    
    E["~/.robopianistrc"] <--> C3
    F["robopianist/soundfonts/*.sf2"] <--> B1
    F <-- "Add new soundfont" --> D5
    
    style A fill:none
    style E fill:none
    style F fill:none
```

**Soundfont Management Diagram**

### Usage

```
robopianist soundfont --list
robopianist soundfont --change-default
robopianist soundfont --download
```

### Soundfont Operations

#### Listing Soundfonts

```
robopianist soundfont --list
```

This command displays all available soundfonts in the RoboPianist soundfonts directory, marking the current default.

#### Changing Default Soundfont

```
robopianist soundfont --change-default
```

This interactive command:
1. Lists all available soundfonts
2. Prompts you to select one by number
3. Updates the `.robopianistrc` file in your home directory to set the default

#### Downloading Additional Soundfonts

```
robopianist soundfont --download
```

This interactive command:
1. Lists soundfonts available for download
2. Prompts you to select one by number
3. Downloads and extracts the soundfont
4. Installs it to the RoboPianist soundfonts directory

### Available Soundfonts

RoboPianist provides access to the following soundfonts:

| Soundfont | Description |
|-----------|-------------|
| TimGM6mb | A general MIDI soundfont (smaller size) |
| SalamanderGrandPiano | A high-quality piano soundfont |

Sources: [robopianist/cli.py:92-107](), [robopianist/cli.py:126-132](), [robopianist/cli.py:135-357]()

## Implementation Details

The CLI is implemented in the `robopianist/cli.py` file using Python's `argparse` library. It contains the main entry point function `main()` and several helper functions for specific operations.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "robopianist CLI"
    participant MusicModule as "robopianist.music"
    participant FluidSynth as "FluidSynth"
    participant FileSystem as "File System"
    
    User->>CLI: "invokes command"
    CLI->>CLI: "parse arguments"
    
    alt player command
        CLI->>MusicModule: "music.load(midi_file, stretch, shift)"
        MusicModule->>FluidSynth: "synthesize audio"
        FluidSynth->>User: "audio output"
    else preprocess command
        CLI->>FileSystem: "read PIG dataset files"
        CLI->>CLI: "convert to NoteSequence"
        CLI->>FileSystem: "save .proto files"
    else soundfont command
        alt --list
            CLI->>FileSystem: "read soundfont directory"
            CLI->>User: "display soundfonts"
        else --change-default
            CLI->>FileSystem: "read soundfont directory"
            CLI->>User: "display options"
            User->>CLI: "select soundfont"
            CLI->>FileSystem: "update .robopianistrc"
        else --download
            CLI->>User: "display download options"
            User->>CLI: "select soundfont"
            CLI->>FileSystem: "download and install"
        end
    end
```

**CLI Execution Flow Diagram**

### Configuration Management

RoboPianist stores user configuration in the `.robopianistrc` file in the user's home directory. This file contains settings like the default soundfont path.

Sources: [robopianist/cli.py:145-171]()

## Related Resources

- For more information on music processing, see [MIDI Files and Note Trajectories](#3.1)
- For details on soundfont integration with the system, see [Soundfonts](#3.2)
- For information about the PIG dataset, see [PIG Dataset](#3.3)

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/suite/tasks/piano_with_one_shadow_hand.py](robopianist/suite/tasks/piano_with_one_shadow_hand.py)
- [robopianist/viewer/renderer.py](robopianist/viewer/renderer.py)
- [robopianist/viewer/views.py](robopianist/viewer/views.py)
- [setup.py](setup.py)

</details>



This page explains the visualization components in the RoboPianist system, including renderers, cameras, viewports, and various views that enhance the simulation display. These components provide visual feedback about the piano, shadow hands, and task state. For information about environment wrappers that capture video recordings or pixel observations, see [Environment Wrappers](#4.3).

## Visualization Architecture

RoboPianist's visualization system is built on top of MuJoCo's rendering capabilities. It follows a component-based architecture where renderers manage the core rendering pipeline, while additional components can be added to enhance the visualization.

```mermaid
flowchart TD
    subgraph "Rendering Pipeline"
        A["BaseRenderer"] --> B["Renderer Implementation"]
        B --> C["Render Scene"]
        C --> D["Render Components"]
        D --> E["Return Pixels"]
    end

    subgraph "Components"
        F["Component Interface"] --> G["MujocoDepthBuffer"]
        F --> H["ViewportLayout"]
        F --> I["Custom Components"]
    end

    subgraph "Views"
        J["BaseViewportView"] --> K["ColumnTextView"]
        J --> L["MujocoFigureView"]
    end

    subgraph "Camera & Viewport"
        M["SceneCamera"] --> N["Viewport"]
        M --> O["RenderSettings"]
    end

    B --> M
    H --> J
```

Sources: [robopianist/viewer/renderer.py:48-76](), [robopianist/viewer/renderer.py:78-93]()

## Renderers

The core of the visualization system is the renderer, which is responsible for rendering the scene and any additional components. RoboPianist provides several renderer implementations:

- `BaseRenderer`: Abstract base class for all renderers
- `NullRenderer`: A stub renderer used when no other renderer is available
- `OffScreenRenderer`: Renders to an off-screen surface, useful for headless environments

The `OffScreenRenderer` is the primary renderer used for off-screen rendering. It takes a MuJoCo model and a rendering surface as input, and produces pixel arrays as output.

```mermaid
classDiagram
    class BaseRenderer {
        +components: QuietSet
        +screen_capture_components: QuietSet
        +_render_components(context, viewport)
    }
    
    class Component {
        <<interface>>
        +render(context, viewport)
    }
    
    class NullRenderer {
        +pixels: np.ndarray
        +release()
    }
    
    class OffScreenRenderer {
        -_surface
        -_model
        -_mujoco_context
        +render(viewport, scene)
        +release()
        +pixels: np.ndarray
    }
    
    BaseRenderer <|-- OffScreenRenderer
    Component <-- BaseRenderer: renders
```

Sources: [robopianist/viewer/renderer.py:48-192]()

## Camera and Viewport

The camera and viewport control what part of the scene is visible and how it's viewed:

- `Viewport`: Represents a rectangular rendering area and handles coordinate transformations
- `SceneCamera`: Controls the camera position, orientation, and viewing mode
- `RenderSettings`: Contains render flags and visualization options

The `SceneCamera` supports three modes:
1. **Free Look Mode**: Camera can move freely with 6 degrees of freedom
2. **Tracking Mode**: Camera follows a specific body in the scene
3. **Fixed Mode**: Camera is fixed at a predefined position

```mermaid
classDiagram
    class Viewport {
        -_screen_size: MjrRect
        +set_size(width, height)
        +screen_to_viewport(screen_coordinates)
        +screen_to_inverse_viewport(screen_coordinates)
        +aspect_ratio
        +mujoco_rect
        +dimensions
        +width
        +height
    }
    
    class SceneCamera {
        -_scene: MjvScene
        -_camera: MjvCamera
        +set_freelook_mode()
        +set_tracking_mode(body_id)
        +set_fixed_mode(fixed_camera_id)
        +look_at(position, distance)
        +move(action, viewport_offset)
        +render(perturbation)
        +zoom_to_scene()
    }
    
    class RenderSettings {
        -_visualization_options: MjvOption
        -_render_flags
        +visualization_flags
        +geom_groups
        +site_groups
        +apply_settings(scene)
    }
    
    SceneCamera --> Viewport: uses
    SceneCamera --> RenderSettings: applies
```

Sources: [robopianist/viewer/renderer.py:302-396](), [robopianist/viewer/renderer.py:398-627](), [robopianist/viewer/renderer.py:629-702]()

## Views and Components

RoboPianist extends the basic rendering with various views and components that add information to the visualization:

- `ViewportLayout`: Manages multiple views in the viewport
- `ColumnTextView`: Displays text in two columns
- `MujocoFigureView`: Displays time series data as graphs
- `MujocoDepthBuffer`: Visualizes the depth buffer

These components use a model-view pattern, where data models provide the data and views handle the rendering.

```mermaid
classDiagram
    class BaseViewportView {
        <<interface>>
        +render(context, viewport, location)
    }
    
    class PanelLocation {
        <<enum>>
        TOP_LEFT
        TOP_RIGHT
        BOTTOM_LEFT
        BOTTOM_RIGHT
    }
    
    class ViewportLayout {
        -_views: dictionary
        +add(view, location)
        +remove(view)
        +clear()
        +render(context, viewport)
    }
    
    class ColumnTextView {
        -_model: ColumnTextModel
        +render(context, viewport, location)
    }
    
    class ColumnTextModel {
        <<interface>>
        +get_columns()
    }
    
    class MujocoFigureView {
        -_model: MujocoFigureModel
        +render(context, viewport, location)
    }
    
    class MujocoFigureModel {
        <<interface>>
        +configure_figure()
        +get_time_series()
        +get_figure()
    }
    
    class TimeSeries {
        +data: deque
        +linename: list
        +add(value)
        +add_dict(data)
        +asarray()
    }
    
    BaseViewportView <|-- ColumnTextView
    BaseViewportView <|-- MujocoFigureView
    ColumnTextView --> ColumnTextModel: uses
    MujocoFigureView --> MujocoFigureModel: uses
    MujocoFigureModel --> TimeSeries: uses
    ViewportLayout --> BaseViewportView: contains
    BaseViewportView --> PanelLocation: uses
```

Sources: [robopianist/viewer/views.py:30-100](), [robopianist/viewer/views.py:139-223](), [robopianist/viewer/views.py:226-337]()

## Task-Specific Visualization

The piano playing tasks include specific visualization enhancements to provide feedback:

### Fingertip and Key Colorization

The `PianoWithOneShadowHand` and `PianoWithShadowHands` tasks include visualization features that color-code the fingertips and piano keys to provide visual feedback about which fingers should press which keys:

- Fingertip colorization: Each fingertip is assigned a specific color
- Key colorization: Piano keys are colored to match the fingertip color of the finger that should press them

This creates an intuitive visual connection between fingers and their target keys.

| Method | Purpose |
|--------|---------|
| `_colorize_fingertips()` | Colors the fingertips of the shadow hand |
| `_colorize_keys(physics)` | Colors the piano keys based on fingertip colors |
| `_disable_colorization` | Parameter to toggle colorization on/off |

```mermaid
sequenceDiagram
    participant T as "PianoTask"
    participant H as "ShadowHand"
    participant P as "Piano"
    
    Note over T: initialize_episode()
    
    alt colorization enabled
        T->>H: _colorize_fingertips()
        Note over H: Set fingertip colors
    end
    
    Note over T: after_step()
    
    alt colorization enabled
        T->>T: _update_fingering_state()
        T->>P: _colorize_keys(physics)
        Note over P: Set key colors based on fingertip colors
    end
```

Sources: [robopianist/suite/tasks/piano_with_one_shadow_hand.py:104-105](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:153-155](), [robopianist/suite/tasks/piano_with_one_shadow_hand.py:371-388]()

## Programmatic Access to Visualization

The RoboPianist visualization system is primarily designed as an internal component, but it can be accessed programmatically in a few ways:

1. **Renderer Access**: The renderer can be accessed through environment wrappers
2. **Camera Control**: The camera can be controlled to change the view of the scene
3. **Custom Components**: Custom visualization components can be created by extending the `Component` or `BaseViewportView` classes

The visualization system is designed to be modular and extensible, allowing for customization to meet specific visualization needs.

| Component | Primary Usage |
|-----------|--------------|
| Renderer | Render the scene and components to pixels |
| Camera | Control the view perspective |
| Viewport | Define the rendering area |
| Views | Display information in the viewport |
| Components | Add custom rendering functionality |

Sources: [robopianist/viewer/renderer.py](), [robopianist/viewer/views.py]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/__init__.py](robopianist/__init__.py)
- [robopianist/suite/tasks/piano_with_shadow_hands_test.py](robopianist/suite/tasks/piano_with_shadow_hands_test.py)
- [robopianist/wrappers/__init__.py](robopianist/wrappers/__init__.py)
- [robopianist/wrappers/pixels.py](robopianist/wrappers/pixels.py)
- [tutorial.ipynb](tutorial.ipynb)

</details>



Environment wrappers in RoboPianist extend the functionality of base environments by adding features like pixel observations, video recording, and evaluation metrics. They follow the `dm_env.Environment` interface, allowing them to be composed in different configurations to create customized environments.

## Wrapper Architecture

Environment wrappers in RoboPianist follow a composition pattern, where wrappers encapsulate a base environment and delegate method calls to it while adding their own functionality.

### Environment Wrapper Hierarchy

```mermaid
classDiagram
    class dm_env_Environment["dm_env.Environment"] {
        <<interface>>
        +reset(): TimeStep
        +step(action): TimeStep
        +observation_spec()
        +action_spec()
    }
    class EnvironmentWrapper["EnvironmentWrapper"] {
        -_environment: Environment
        +reset(): TimeStep
        +step(action): TimeStep
    }
    class PixelWrapper["PixelWrapper"] {
        -_render_kwargs: Dict
        -_observation_key: str
        -_observation_spec: OrderedDict
        +reset(): TimeStep
        +step(action): TimeStep
        -_add_pixel_observation(): TimeStep
    }
    class PianoSoundVideoWrapper["PianoSoundVideoWrapper"] {
        +reset(): TimeStep
        +step(action): TimeStep
    }
    class MidiEvaluationWrapper["MidiEvaluationWrapper"] {
        +reset(): TimeStep
        +step(action): TimeStep
    }
    
    dm_env_Environment <|-- EnvironmentWrapper
    EnvironmentWrapper <|-- PixelWrapper
    EnvironmentWrapper <|-- PianoSoundVideoWrapper
    EnvironmentWrapper <|-- MidiEvaluationWrapper
```

Sources: [robopianist/wrappers/__init__.py:15-17](), [robopianist/wrappers/pixels.py:27-28]()

### Wrapper Composition in RoboPianist

```mermaid
graph TD
    A["composer_utils.Environment"] --> B["PianoSoundVideoWrapper"]
    B --> C["CanonicalSpecWrapper"]
```

Sources: [tutorial.ipynb:286-293]()

## Available Wrappers

RoboPianist provides several environment wrappers that extend the base functionality in different ways:

### PixelWrapper

The `PixelWrapper` adds pixel observations to the environment's observation spec, making visual data available to agents or for visualization purposes.

```python
PixelWrapper(
    environment: dm_env.Environment,
    render_kwargs: Optional[Dict[str, Any]] = None,
    observation_key: str = "pixels"
)
```

**Parameters:**
- `environment`: The environment to wrap
- `render_kwargs`: Dictionary of keyword arguments for the render function
- `observation_key`: The key under which the pixel observations will be added

The wrapper adds a new observation entry with the key specified by `observation_key`. The value is a numpy array containing the pixel data rendered from the physics engine using MuJoCo's rendering capabilities.

#### Observation Flow in PixelWrapper

```mermaid
flowchart TD
    A["PixelWrapper.reset()"] --> B["Environment.reset()"]
    B --> C["TimeStep"]
    C --> D["_add_pixel_observation()"]
    D --> E["physics.render()"]
    E --> F["pixels"]
    F --> G["OrderedDict()"]
    G --> H["TimeStep with pixels"]
    
    I["PixelWrapper.step()"] --> J["Environment.step()"]
    J --> K["TimeStep"]
    K --> D
```

Sources: [robopianist/wrappers/pixels.py:27-68]()

### PianoSoundVideoWrapper

The `PianoSoundVideoWrapper` adds functionality for recording video and synthesizing sound from the piano environment. It records videos of the environment simulation and generates corresponding piano sounds.

```python
PianoSoundVideoWrapper(
    environment: dm_env.Environment,
    record_every: int = 1,
    camera_id: str = "piano/back",
    record_dir: str = "."
)
```

**Parameters:**
- `environment`: The environment to wrap
- `record_every`: How often to record a video (1 = every episode)
- `camera_id`: The camera ID to use for rendering
- `record_dir`: Directory to save the recordings

After running an episode, the latest recorded video can be accessed via the `latest_filename` property.

Sources: [tutorial.ipynb:152-163](), [tutorial.ipynb:286-293]()

### MidiEvaluationWrapper

The `MidiEvaluationWrapper` adds evaluation metrics related to MIDI performance. It computes metrics to assess how well an agent performs on piano-playing tasks.

Sources: [robopianist/wrappers/__init__.py:15]()

## Usage Examples

### Using PianoSoundVideoWrapper

Here's an example of using the `PianoSoundVideoWrapper` with a `SelfActuatedPiano` task:

```python
from robopianist.suite.tasks import self_actuated_piano
from robopianist.wrappers import PianoSoundVideoWrapper
from mujoco_utils import composer_utils
from robopianist import music

task = self_actuated_piano.SelfActuatedPiano(
    midi=music.load("TwinkleTwinkleRousseau"),
    change_color_on_activation=True,
    trim_silence=True,
    control_timestep=0.01,
)

env = composer_utils.Environment(
    recompile_physics=False, task=task, strip_singleton_obs_buffer_dim=True
)

env = PianoSoundVideoWrapper(
    env,
    record_every=1,
    camera_id="piano/back",
    record_dir=".",
)
```

Sources: [tutorial.ipynb:147-163]()

### Using PixelWrapper

Example of adding pixel observations to an environment:

```python
from robopianist.wrappers import PixelWrapper

env = PixelWrapper(
    env,
    render_kwargs={"height": 480, "width": 640},
    observation_key="pixels",
)
```

Sources: [robopianist/wrappers/pixels.py:27-68]()

### Combining Wrappers

Wrappers can be stacked to combine their functionality, as shown in this example with a `PianoWithShadowHands` task:

```python
from robopianist.suite.tasks import piano_with_shadow_hands
from robopianist.wrappers import PianoSoundVideoWrapper
from dm_env_wrappers import CanonicalSpecWrapper
from mujoco_utils import composer_utils
from robopianist import music

task = piano_with_shadow_hands.PianoWithShadowHands(
    change_color_on_activation=True,
    midi=music.load("TwinkleTwinkleRousseau"),
    trim_silence=True,
    control_timestep=0.05,
)

env = composer_utils.Environment(
    task=task, strip_singleton_obs_buffer_dim=True, recompile_physics=False
)

env = PianoSoundVideoWrapper(
    env,
    record_every=1,
    camera_id="piano/back",
    record_dir=".",
)

env = CanonicalSpecWrapper(env)
```

Sources: [tutorial.ipynb:266-293]()

## Implementation Details

The `PixelWrapper` implementation follows these key steps:

1. Upon initialization, it caches the original observation spec
2. It adds a new entry to the observation spec for pixel data
3. During `reset()` and `step()`, it calls the wrapped environment methods
4. It then adds pixel observations to the returned `TimeStep` using `_add_pixel_observation()`
5. The `_add_pixel_observation()` method renders the current state using the physics engine

Sources: [robopianist/wrappers/pixels.py:30-68]()

## Creating Custom Wrappers

To create a custom wrapper, inherit from `dm_env_wrappers.EnvironmentWrapper` and override the necessary methods:

```python
from dm_env_wrappers import EnvironmentWrapper
import dm_env
import numpy as np

class CustomWrapper(EnvironmentWrapper):
    def __init__(self, environment: dm_env.Environment, ...):
        super().__init__(environment)
        # Initialize wrapper-specific attributes

    def reset(self) -> dm_env.TimeStep:
        timestep = self._environment.reset()
        # Process timestep
        return timestep

    def step(self, action: np.ndarray) -> dm_env.TimeStep:
        timestep = self._environment.step(action)
        # Process timestep
        return timestep
        
    def observation_spec(self):
        # Modify the observation spec if needed
        return self._environment.observation_spec()
        
    def action_spec(self):
        # Modify the action spec if needed
        return self._environment.action_spec()
```

## Reference

The following wrappers are available in the RoboPianist system:

| Wrapper | Description | Module |
|---------|-------------|--------|
| `PixelWrapper` | Adds pixel observations to the environment | robopianist.wrappers.pixels |
| `PianoSoundVideoWrapper` | Records video and synthesizes sound | robopianist.wrappers.sound |
| `MidiEvaluationWrapper` | Adds evaluation metrics for MIDI performance | robopianist.wrappers.evaluation |
| `CanonicalSpecWrapper` | Standardizes the observation and action specs | dm_env_wrappers |

Sources: [robopianist/wrappers/__init__.py:15-22](), [tutorial.ipynb:286-293]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [scripts/install_deps.sh](scripts/install_deps.sh)

</details>



## Purpose and Scope

This guide provides information for developers who want to contribute to the RoboPianist project. It covers setting up your development environment, testing procedures, continuous integration workflows, and code style guidelines. For information about using RoboPianist as an end user, see [Overview](#1) and [Installation](#1.1).

## Development Environment Setup

RoboPianist development requires setting up a proper environment that includes all dependencies needed for both running the system and contributing to it.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Install System Dependencies"]
    C --> D["Create Python Environment"]
    D --> E["Install RoboPianist in Development Mode"]
    E --> F["Verify Installation"]
    F --> G["Begin Development"]
    
    C --> C1["FluidSynth"]
    C --> C2["PortAudio"]
    C --> C3["FFmpeg"]
    
    E --> E1["Development Dependencies"]
    E1 --> E11["Testing Tools"]
    E1 --> E12["Linting Tools"]
    E1 --> E13["Documentation Tools"]
```

### 1. Clone the Repository

```bash
git clone https://github.com/google-research/robopianist.git
cd robopianist
```

### 2. Initialize Submodules

RoboPianist uses Git submodules for the MuJoCo Menagerie, which contains the Shadow Hand models:

```bash
git submodule init && git submodule update
```

### 3. Install System Dependencies

The `install_deps.sh` script installs system-level dependencies required by RoboPianist:

```bash
bash scripts/install_deps.sh
```

This script:
- Installs FluidSynth and PortAudio for audio synthesis
- Installs FFmpeg for video recording
- Downloads default soundfonts
- Sets up the Shadow Hand model from MuJoCo Menagerie

You can customize the installation with these flags:
- `--no-soundfonts`: Skip downloading soundfonts
- `--no-menagerie`: Skip copying Shadow Hand models

### 4. Create a Python Environment

Using Conda is recommended:

```bash
conda create -n pianist python=3.10
conda activate pianist
```

### 5. Install in Development Mode

To install RoboPianist with development dependencies:

```bash
pip install -e ".[dev]"
```

The `[dev]` extra installs additional packages needed for development, such as testing and linting tools.

### 6. Verify Installation

Run the test suite to verify your installation:

```bash
make test
```

Sources: [README.md:64-81](), [scripts/install_deps.sh:1-89]()

## Project Structure

RoboPianist follows a modular architecture to separate concerns clearly. Understanding this structure is essential for effective development.

```mermaid
flowchart TD
    A["robopianist/"] --> B["models/"]
    A --> C["music/"]
    A --> D["tasks/"]
    A --> E["wrappers/"]
    A --> F["cli/"]
    A --> G["utils/"]
    
    B --> B1["hands/"]
    B --> B2["piano/"]
    
    B1 --> B11["third_party/shadow_hand/"]
    
    C --> C1["midi/"]
    C --> C2["soundfonts/"]
    C --> C3["data/"]
    
    D --> D1["piano_with_shadow_hands.py"]
    D --> D2["piano_with_one_shadow_hand.py"]
    D --> D3["self_actuated_piano.py"]
    
    F --> F1["player.py"]
    F --> F2["preprocess.py"]
    F --> F3["soundfont.py"]
```

Key directories and their purposes:
- `models/`: Contains the physical models for hands and piano
- `music/`: MIDI file processing and sound synthesis
- `tasks/`: Task definitions that combine models with reward functions
- `wrappers/`: Environment wrappers for additional functionality
- `cli/`: Command-line interface tools
- `utils/`: Shared utilities

Sources: [MANIFEST.in:1-7](), [README.md:16-36]()

## Testing

RoboPianist uses a comprehensive testing approach to ensure code quality and functionality.

### Running Tests

The project uses `pytest` for testing. To run the test suite:

```bash
# Run all tests
make test

# Run specific tests
pytest path/to/test_file.py
```

### Writing Tests

When adding new features, also add corresponding tests. Tests should be placed in a parallel directory structure with a `test_` prefix:

```
robopianist/
  models/
    test_models/
      test_piano.py
  tasks/
    test_tasks/
      test_piano_with_shadow_hands.py
```

Test files should follow these naming conventions:
- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`

### Test Coverage

Aim for high test coverage, especially for core components like the piano model, shadow hands, and task implementations.

## Continuous Integration

RoboPianist uses GitHub Actions for continuous integration to ensure code quality and compatibility.

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["GitHub Actions"]
    
    B --> C["CI Workflow"]
    B --> D["Docs Workflow"]
    
    C --> C1["Code Checkout"]
    C1 --> C2["Install Dependencies"]
    C2 --> C3["Run Tests"]
    C3 --> C4["Lint Code"]
    
    D --> D1["Code Checkout"]
    D1 --> D2["Install Dependencies"]
    D2 --> D3["Build Documentation"]
    D3 --> D4["Deploy to GitHub Pages"]
    
    C4 -- "Success" --> E["CI Badge Green"]
    C4 -- "Failure" --> F["CI Badge Red"]
    
    D4 -- "Success" --> G["Docs Badge Green"]
    D4 -- "Failure" --> H["Docs Badge Red"]
```

### CI Workflow

The CI workflow (`.github/workflows/ci.yml`) runs on all pull requests and pushes to the main branch. It:
1. Checks out the code
2. Sets up Python
3. Installs dependencies
4. Runs tests with pytest
5. Checks code style with linters

### Documentation Workflow

The documentation workflow (`.github/workflows/docs.yml`) builds and deploys the documentation to GitHub Pages.

### Badges

The repository displays badges showing the status of these workflows:
- [![build][tests-badge]][tests]: Status of the CI workflow
- [![docs][docs-badge]][docs]: Status of the documentation workflow

Sources: [README.md:3-11]()

## Code Style and Configuration

RoboPianist follows Google's Python style guide with some project-specific adaptations.

### Code Formatting

The project uses the following tools for code formatting and linting:
- `black`: For automatic code formatting
- `isort`: For import sorting
- `flake8`: For linting
- `mypy`: For static type checking

### Pre-commit Hooks

It's recommended to set up pre-commit hooks to automatically check code style before committing:

```bash
pip install pre-commit
pre-commit install
```

### Type Annotations

RoboPianist uses type annotations throughout the codebase. New code should include proper type annotations to improve code readability and catch type errors early.

The `py.typed` marker file (included in MANIFEST.in) indicates that the project supports type checking.

### Contributing Code

When contributing code:
1. Create a feature branch from the main branch
2. Make your changes following the code style guidelines
3. Ensure all tests pass locally
4. Submit a pull request
5. Address any CI failures or reviewer comments

## Package Distribution

RoboPianist is distributed on PyPI. Understanding the packaging process is helpful for contributors.

```mermaid
flowchart TD
    A["Development Files"] --> B["setup.py"]
    A --> C["MANIFEST.in"]
    A --> D["README.md"]
    A --> E["LICENSE"]
    
    B --> F["Package Configuration"]
    C --> G["Additional Files to Include"]
    D --> H["Package Description"]
    E --> I["License Information"]
    
    F & G & H & I --> J["Build Package"]
    J --> K["PyPI Distribution"]
    
    L["User"] --> M["pip install robopianist"]
    M --> K
```

### Package Contents

The `MANIFEST.in` file specifies additional files to include in the package distribution:
- Shadow Hand models
- Soundfonts
- MIDI data
- Type checking marker

### Building and Publishing

Building and publishing the package is handled by the maintainers. The package version is managed in the package metadata.

Sources: [MANIFEST.in:1-7]()

## Asset Management

RoboPianist relies on several external assets that need special handling during development.

### Soundfonts

Soundfonts are used for audio synthesis. The basic installation includes the TimGM6mb.sf2 soundfont, but additional soundfonts can be installed:

```bash
robopianist soundfont --download
```

Additional soundfont management commands are available through the CLI.

### Shadow Hand Models

The Shadow Hand models are sourced from the MuJoCo Menagerie. The installation script automatically checks out the correct commit and copies the necessary files.

Sources: [scripts/install_deps.sh:60-89]()

## Working with MIDI Data

For development involving MIDI processing, understanding the dataset preprocessing is important.

### PIG Dataset

The PIG dataset needs special preprocessing for use with RoboPianist. See the CLI documentation for preprocessing commands:

```bash
robopianist preprocess --help
```

Sources: [README.md:110-112]()

## Troubleshooting Development Issues

Common issues that may arise during development:

1. **Missing Dependencies**: Ensure all system dependencies are installed using the install_deps.sh script
2. **Soundfont Issues**: Check soundfont installation with `robopianist soundfont --list`
3. **Submodule Problems**: Ensure submodules are correctly initialized
4. **Installation Verification**: Run `make test` to verify installation

For more specific troubleshooting, refer to the [FAQ](#6) page.

Sources: [README.md:122-124]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robopianist/models/__init__.py](robopianist/models/__init__.py)
- [robopianist/music/midi_file_test.py](robopianist/music/midi_file_test.py)
- [robopianist/music/music_test.py](robopianist/music/music_test.py)
- [robopianist/suite/suite_test.py](robopianist/suite/suite_test.py)
- [robopianist/suite/tasks/piano_with_shadow_hands_test.py](robopianist/suite/tasks/piano_with_shadow_hands_test.py)
- [robopianist/wrappers/__init__.py](robopianist/wrappers/__init__.py)
- [robopianist/wrappers/pixels.py](robopianist/wrappers/pixels.py)

</details>



This page documents the testing framework used in the RoboPianist project, explaining how tests are organized, written, and executed. The testing system ensures the reliability and correctness of various components, from MIDI processing to task environments and wrappers.

## Test Framework Overview

RoboPianist uses the Google Abseil testing framework (`absltest`) for implementing its test suite. This framework provides a structured approach to writing and executing tests, with support for parameterized testing and custom assertions.

```mermaid
flowchart TD
    A["Testing Framework"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Test Utilities"]

    B --> B1["music_test.py"]
    B --> B2["midi_file_test.py"] 
    B --> B3["piano_with_shadow_hands_test.py"]
    
    C --> C1["suite_test.py"]
    
    D --> D1["Custom Assertions"]
    D --> D2["Test Helpers"]
    
    D1 --> D11["assertProtoEquals"]
    
    D2 --> D21["_get_test_midi()"]
    D2 --> D22["_get_env()"]
```

Sources: [robopianist/music/midi_file_test.py:15-26](), [robopianist/music/music_test.py:15-26](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:15-72]()

## Test Structure

Tests in RoboPianist follow a consistent structure, with test files named `*_test.py` located alongside the module they test. Each test file typically contains one or more test classes that inherit from `absltest.TestCase` or `parameterized.TestCase` for parameterized tests.

```mermaid
classDiagram
    class absltest.TestCase {
        +setUp()
        +tearDown()
        +assertIn()
        +assertEqual()
        +assertTrue()
        +assertRaises()
    }
    
    class parameterized.TestCase {
        +@parameterized.parameters()
    }
    
    class MidiFileTest {
        +assertProtoEquals()
        +test_temporal_stretch()
        +test_temporal_stretch_raises_value_error()
        +test_transpose()
    }
    
    class PianoWithShadowHandsTest {
        +test_observables()
        +test_action_spec()
        +test_termination_and_discount()
        +test_goal_observable_lookahead()
    }
    
    absltest.TestCase <|-- MidiFileTest
    parameterized.TestCase <|-- PianoWithShadowHandsTest
```

Sources: [robopianist/music/midi_file_test.py:24-46](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:74-94]()

## Test Types

### Unit Tests

Unit tests verify the functionality of individual components in isolation. In RoboPianist, unit tests cover classes like `MidiFile`, `PianoNote`, and various utility functions.

Example unit tests include:
- Testing MIDI file manipulation operations (stretch, transpose, trim silence)
- Validating note conversion functions
- Verifying the behavior of individual task components

### Integration Tests

Integration tests verify that multiple components work together correctly. The main integration tests in RoboPianist are in `suite_test.py`, which tests that all registered tasks can be loaded and run correctly.

### Test Utilities

The codebase includes several test utilities to facilitate testing:

1. **Custom assertions** - For example, `assertProtoEquals` for comparing Protocol Buffers
2. **Helper functions** - Functions like `_get_test_midi()` and `_get_env()` that create test fixtures

| Test Utility | Purpose | Location |
|--------------|---------|----------|
| `assertProtoEquals` | Compare Protocol Buffer objects | [midi_file_test.py:25-27]() |
| `_get_test_midi` | Create a test MIDI sequence | [midi_file_test.py:109-133](), [piano_with_shadow_hands_test.py:30-52]() |
| `_get_env` | Create a test environment | [piano_with_shadow_hands_test.py:55-71]() |
| `_validate_observation` | Validate observation against spec | [suite_test.py:30-33]() |

Sources: [robopianist/music/midi_file_test.py:25-27](), [robopianist/music/midi_file_test.py:109-133](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:30-71](), [robopianist/suite/suite_test.py:30-33]()

## Parameterized Testing

RoboPianist makes extensive use of parameterized testing to test the same code with different inputs. This approach reduces code duplication and ensures thorough testing of various scenarios.

```mermaid
flowchart TD
    A["@parameterized.parameters(...)"] --> B["test_temporal_stretch"]
    A --> C["Input 1: 0.5"]
    A --> D["Input 2: 1.0"]
    A --> E["Input 3: 2.0"]
    
    B --> F["Run Test for Input 1"]
    B --> G["Run Test for Input 2"]
    B --> H["Run Test for Input 3"]
```

Examples of parameterized tests:
- Testing MIDI stretch with different stretch factors: [midi_file_test.py:29-34]()
- Testing task observables with different configuration options: [piano_with_shadow_hands_test.py:75-89]()
- Testing all registered tasks in the suite: [suite_test.py:35-57]()

Sources: [robopianist/music/midi_file_test.py:29-34](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:75-89](), [robopianist/suite/suite_test.py:35-57]()

## Testing Components

### MIDI File Tests

The MIDI file tests verify the functionality of the `MidiFile` class, including:
- Temporal stretching of MIDI files
- Transposition of notes
- Trimming silence
- Note trajectory generation

Example from [midi_file_test.py:29-34]():
```python
@parameterized.parameters(0.5, 1.0, 2.0)
def test_temporal_stretch(self, stretch_factor: float) -> None:
    midi = music.load("CMajorScaleTwoHands")
    stretched_midi = midi.stretch(stretch_factor)
    self.assertEqual(stretched_midi.n_notes, midi.n_notes)
    self.assertEqual(stretched_midi.duration, midi.duration * stretch_factor)
```

Sources: [robopianist/music/midi_file_test.py:29-46](), [robopianist/music/midi_file_test.py:175-212]()

### PianoWithShadowHands Tests

These tests verify the functionality of the `PianoWithShadowHands` task, including:
- Observable generation and structure
- Action specification and handling
- Episode termination and discounting
- Goal and fingering observables
- Reward computation

Example from [piano_with_shadow_hands_test.py:138-150]():
```python
@parameterized.parameters(itertools.product([0.01, 0.05, 0.1], [0, 0.01, 0.1, 1]))
def test_n_seconds_lookahead(
    self, control_timestep: float, n_seconds_lookahead: float
) -> None:
    env = _get_env(
        control_timestep=control_timestep, n_seconds_lookahead=n_seconds_lookahead
    )

    actual_n_steps_lookahead = env.task._n_steps_lookahead
    expected_n_steps_lookahead = int(
        np.ceil(n_seconds_lookahead / control_timestep)
    )
    self.assertEqual(actual_n_steps_lookahead, expected_n_steps_lookahead)
```

Sources: [robopianist/suite/tasks/piano_with_shadow_hands_test.py:74-152](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:153-226]()

### Suite Tests

The suite tests verify that all registered tasks in the RoboPianist suite can be loaded and run correctly. These tests:
- Load each task environment
- Validate the observation and action specs
- Run the environment for multiple episodes
- Verify that observations match their specs

Example from [suite_test.py:35-57]():
```python
@parameterized.parameters(*suite.DEBUG)
def test_task_runs(self, environment_name: str) -> None:
    """Tests task loading and observation spec validity."""
    env = suite.load(environment_name, seed=_SEED)
    random_state = np.random.RandomState(_SEED)

    observation_spec = env.observation_spec()
    action_spec = env.action_spec()
    self.assertTrue(np.all(np.isfinite(action_spec.minimum)))
    self.assertTrue(np.all(np.isfinite(action_spec.maximum)))

    for _ in range(_NUM_EPISODES):
        timestep = env.reset()
        for _ in range(_NUM_STEPS_PER_EPISODE):
            self._validate_observation(timestep.observation, observation_spec)
            if timestep.first():
                self.assertIsNone(timestep.reward)
                self.assertIsNone(timestep.discount)
            action = random_state.uniform(
                action_spec.minimum, action_spec.maximum, size=action_spec.shape
            ).astype(action_spec.dtype)
            timestep = env.step(action)
```

Sources: [robopianist/suite/suite_test.py:27-57]()

## Running Tests

Tests in RoboPianist can be run using the standard Abseil test runner. To run a specific test file:

```
python -m robopianist.music.midi_file_test
```

To run all tests:

```
python -m unittest discover
```

## Test Skip Conditions

Some tests in RoboPianist are designed to be skipped under certain conditions, such as when required data is not available. This is done using the `absltest.skipIf` decorator.

Example from [music_test.py:25-26]():
```python
@absltest.skipIf(not _PIG_DIR.exists(), "PIG dataset not found.")
class ConstantsTest(parameterized.TestCase):
```

Sources: [robopianist/music/music_test.py:25-40](), [robopianist/music/music_test.py:41-63]()

## Wrapper Testing

The environment wrappers, such as `PixelWrapper`, are tested to ensure they correctly augment the environment's observation space and properly render pixel observations.

```mermaid
flowchart TD
    A["Environment"] --> B["PixelWrapper"]
    B --> C["Wrapped Environment"]
    
    C --> D["observation_spec()"]
    D --> E["Original Observation Spec + Pixels Spec"]
    
    C --> F["reset()"]
    F --> G["Original TimeStep + Pixel Observation"]
    
    C --> H["step(action)"]
    H --> I["Original TimeStep + Pixel Observation"]
```

Sources: [robopianist/wrappers/pixels.py:16-68]()

## Best Practices

Based on the test files examined, here are some best practices for writing tests in RoboPianist:

1. **Use parameterized tests** for testing the same functionality with different inputs
2. **Create helper functions** for generating test fixtures
3. **Test edge cases and error conditions**, not just the happy path
4. **Include skip conditions** for tests that depend on external data
5. **Verify component interactions** with integration tests
6. **Test observable shapes and content** in environment tests
7. **Test action handling** to ensure actions flow through the system correctly
8. **Test reward computation and termination conditions** for reinforcement learning tasks

Sources: [robopianist/music/midi_file_test.py:15-216](), [robopianist/suite/tasks/piano_with_shadow_hands_test.py:15-277](), [robopianist/suite/suite_test.py:15-61]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document describes the Continuous Integration (CI) system used in the RoboPianist project. It covers the automated testing and documentation deployment workflows that ensure code quality and maintain up-to-date documentation. For information about writing tests for the system, see [Testing](#5.1), and for information about code style guidelines, see [Code Style and Configuration](#5.3).

## CI Workflow Overview

RoboPianist uses GitHub Actions for continuous integration, which automatically runs tests whenever code changes are pushed to the repository or pull requests are created.

## CI Workflow Architecture

### Build Workflow Diagram

```mermaid
flowchart TD
    A["git push / pull request"] --> B{"paths-ignore filter"}
    B -- "Excluded files\n(tutorial.ipynb, docs/**, README.md)" --> C["Skip CI"]
    B -- "Code files" --> D["run-robopianist-tests job"]
    D --> E["actions/checkout@v3"]
    E --> F["git submodule init/update"]
    F --> G["scripts/install_deps.sh"]
    G --> H["pip install --upgrade pip wheel"]
    H --> I["pip install -e .[test]"]
    I --> J["make test"]
    J --> K{"Tests pass?"}
    K -- "Yes" --> L["Build Success"]
    K -- "No" --> M["Build Failure"]
```

Sources: [.github/workflows/ci.yml:1-39]()

The CI workflow is defined in the `.github/workflows/ci.yml` file and consists of the following key components:

1. **Trigger Conditions**: The workflow runs on push and pull request events, but ignores changes to:
   - `tutorial.ipynb`
   - Documentation files (`docs/**`)
   - README files (`**/README.md`)

2. **Environment**: The tests run on Ubuntu Linux with Python 3.11.

3. **Workflow Steps**:
   - Checkout repository code
   - Initialize and update Git submodules
   - Install system dependencies using `scripts/install_deps.sh`
   - Set up Python environment
   - Install the package in development mode with test dependencies
   - Run tests using the `make test` command

Sources: [.github/workflows/ci.yml:3-14](), [.github/workflows/ci.yml:16-38]()

## Documentation Workflow

In addition to testing, RoboPianist automatically builds and deploys documentation to GitHub Pages whenever changes are pushed to the main branch.

### Documentation Workflow Diagram

```mermaid
flowchart TD
    A["git push to main branch"] --> B["deploy job"]
    B --> C["actions/checkout@v3"]
    C --> D["actions/setup-python@v4"]
    D --> E["actions/cache@v2"]
    E --> F["pip install mkdocs-material"]
    F --> G["mkdocs gh-deploy --force"]
    G --> H["Updated GitHub Pages site"]
```

Sources: [.github/workflows/docs.yml:1-24]()

The documentation workflow is defined in `.github/workflows/docs.yml` and includes:

1. **Trigger Condition**: The workflow runs only on pushes to the main branch.

2. **Permissions**: The workflow has write permissions to repository contents.

3. **Workflow Steps**:
   - Checkout repository code
   - Set up Python 3.x
   - Configure cache for improved performance
   - Install MkDocs Material theme
   - Build and deploy documentation to GitHub Pages

Sources: [.github/workflows/docs.yml:3-24]()

## MkDocs Configuration

The project uses MkDocs with the Material theme for documentation generation. The configuration is minimal:

```yaml
site_name: RoboPianist
theme:
  name: material
```

Sources: [mkdocs.yml:1-4]()

## Integration with Development Process

The CI system is an integral part of the development workflow for RoboPianist, ensuring code quality and documentation accuracy.

### Development Workflow Integration Diagram

```mermaid
flowchart TD
    A["Local Development"] --> B["Code Changes"]
    B --> C["Local Testing"]
    C --> D["git push"]
    
    subgraph "GitHub Actions"
        E["CI Workflow\n(.github/workflows/ci.yml)"] --> F["Automated Tests"]
        G["Pull Request"] --> E
        D --> E
        D -- "to main branch" --> H["Documentation Workflow\n(.github/workflows/docs.yml)"]
        H --> I["Deploy Documentation"]
    end
    
    F --> J{"Tests Pass?"}
    J -- "No" --> K["Fix Issues"]
    K --> C
    J -- "Yes" --> L["Review & Merge"]
    L --> M["Merge to main"]
    M --> H
```

Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/docs.yml:1-24]()

The integration workflow functions as follows:

1. Developers make changes locally and test them.
2. When pushing changes, the CI workflow automatically runs tests.
3. Test failures must be fixed before changes can be merged.
4. Once changes are merged to the main branch, the documentation workflow automatically updates the documentation site.

This automated process ensures:

- All code changes are tested before being merged
- Documentation remains up-to-date with the latest code
- Developers receive immediate feedback on their changes

## Test Configuration

The CI workflow runs tests using the command `make test`, which presumably executes the test suite defined in the project's Makefile. The tests are run with all the package's test dependencies installed via `pip install -e ".[test]"`.

Sources: [.github/workflows/ci.yml:36-38]()

## Conclusion

The Continuous Integration system in RoboPianist provides automated testing and documentation deployment, ensuring code quality and up-to-date documentation. By running tests automatically on code changes and deploying documentation when changes are merged, the system helps maintain a high-quality codebase and keeps documentation in sync with the latest features and changes.

---

# Page: Code Style and Configuration

# Code Style and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the code style guidelines and configuration tools used in the RoboPianist project. It covers code formatting, linting, static type checking, and testing configuration. 

For information about testing frameworks and writing tests, see [Testing](#5.1).
For information about CI/CD pipelines, see [Continuous Integration](#5.2).

## Code Style Guidelines

The RoboPianist project follows these code style conventions:

1. **PEP 8 Compliance**: The project adheres to Python's PEP 8 guidelines with some exceptions (like line length limits)
2. **Consistent Formatting**: All code is automatically formatted using Black
3. **Type Annotations**: The codebase uses type hints, verified by MyPy
4. **Import Organization**: Imports are organized using isort rules (via Ruff)

## Development Tools

### Code Formatting with Black

Black is an opinionated code formatter that enforces a consistent style. In RoboPianist, Black is configured to target Python 3.10:

```
[tool.black]
target-version = ["py310"]
```

Sources: [pyproject.toml:1-2]()

### Static Type Checking with MyPy

MyPy catches type-related bugs during development. Configuration:

```
[tool.mypy]
ignore_missing_imports = true
exclude = ["third_party", "dist", "build"]
```

This ignores missing imports and excludes certain directories from type checking.

Sources: [pyproject.toml:4-6]()

### Linting with Ruff

Ruff checks for code style issues and potential errors:

```
[tool.ruff]
extend-exclude = ["third_party", "dist", "build"]
select = ["E", "F", "I", "W"]
ignore = ["E501"]
```

This configuration:
- Excludes specific directories from linting
- Selects rule sets:
  - "E": pycodestyle errors
  - "F": pyflakes errors
  - "I": isort formatting
  - "W": pycodestyle warnings
- Ignores line length limits (E501)

Sources: [pyproject.toml:11-14]()

### Testing Configuration with Pytest

Pytest configuration excludes certain directories from test discovery:

```
[tool.pytest.ini_options]
norecursedirs = ["third_party", "dist", "build"]
```

Sources: [pyproject.toml:8-9]()

## Git Configuration

The `.gitignore` file specifies files to exclude from version control:

| Pattern | Description |
|---------|-------------|
| `__pycache__/` | Python bytecode cache |
| `third_party/` | Third-party dependencies |
| `soundfonts/` | Soundfont files |
| `*.egg-info/`, `.eggs/` | Python package metadata |
| `build/`, `dist/` | Build artifacts |
| `pig_single_finger/` | Dataset files |

Sources: [.gitignore:1-8]()

## Development Workflow

### Code Style Enforcement Flow

The diagram below illustrates how code flows through various style enforcement tools:

```mermaid
flowchart TD
    A["Python Code File"] --> B["Black Formatter"]
    B --> C["Formatted Code"]
    C --> D["Ruff Linter"]
    D --> E["Linting Errors/Warnings"]
    C --> F["MyPy Type Checker"]
    F --> G["Type Errors/Warnings"]
```

Sources: [pyproject.toml]()

### Recommended Development Process

```mermaid
flowchart TD
    A["Developer Code Changes"] --> B["Code Formatting (Black)"]
    B --> C["Linting (Ruff)"]
    C --> D["Type Checking (MyPy)"]
    D --> E["Testing (Pytest)"]
    E --> F["Commit to Git"]
    F --> G["CI/CD Pipeline"]
    G --> H["Merge to Main Branch"]
```

The recommended development workflow:

1. Format code: `black .`
2. Run linter: `ruff check .`
3. Run type checking: `mypy .`
4. Run tests: `pytest`

These steps ensure code adheres to project standards before being committed.

Sources: [pyproject.toml]()

## Tool Configuration Structure

The diagram below shows the configuration files and their settings:

```mermaid
flowchart TD
    A["pyproject.toml"] --> B["Black"]
    A --> C["MyPy"]
    A --> D["Ruff"]
    A --> E["Pytest"]
    
    B --> B1["target-version: py310"]
    
    C --> C1["ignore_missing_imports: true"]
    C --> C2["exclude: third_party, dist, build"]
    
    D --> D1["select: E, F, I, W"]
    D --> D2["ignore: E501"]
    D --> D3["extend-exclude: third_party, dist, build"]
    
    E --> E1["norecursedirs: third_party, dist, build"]
    
    F[".gitignore"] --> G["Ignored Patterns"]
    G --> G1["__pycache__/"]
    G --> G2["third_party/"]
    G --> G3["soundfonts/"]
    G --> G4["*.egg-info/, .eggs/"]
    G --> G5["build/, dist/"]
    G --> G6["pig_single_finger/"]
```

The primary configuration file for development tools is `pyproject.toml`, which has become the standard configuration file for Python projects. This file contains settings for Black, MyPy, Pytest, and Ruff.

Sources: [pyproject.toml](), [.gitignore]()

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/faq.md](docs/faq.md)

</details>



This page addresses frequently asked questions and common issues encountered when using RoboPianist. It covers installation problems, configuration options, and troubleshooting tips. For general information about the project, see [Overview](#1).

## Installation and Setup

### I get an `ImportError("Couldn't find the FluidSynth library.")`

This error occurs when the Python bindings cannot locate the FluidSynth library on your system.

**Solution**: Install the FluidSynth library for your operating system:

- **Ubuntu/Debian**: `sudo apt-get install fluidsynth libfluidsynth-dev`
- **macOS**: `brew install fluid-synth`
- **Windows**: Download and install from [FluidSynth's website](http://www.fluidsynth.org/)

For Python-specific configuration, see [this StackOverflow answer](https://stackoverflow.com/a/75339618).

Sources: [docs/faq.md:11-13]()

### OSError: undefined symbol ffi_type_uint32

This error typically occurs due to library conflicts with libffi.

**Solution**: Add the following to your `~/.bashrc` or `~/.zshrc`:

```bash
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libffi.so.7
```

After adding this line, restart your terminal or run `source ~/.bashrc`.

Sources: [docs/faq.md:15-21]()

### How do I verify my installation is working correctly?

You can run a simple test by using the MIDI player utility:

```bash
python -m robopianist.cli.player --midi_file path/to/your/midi_file.mid
```

If you hear audio and see the visualization, your installation is working properly.

## Audio and Soundfonts

### Can I use my own custom soundfont?

Yes, you can use a custom soundfont by updating the `SF2_PATH` in the configuration:

1. Place your `.sf2` soundfont file in a location accessible to the application
2. Update `SF2_PATH` in `robopianist/__init__.py` to point to your soundfont

Note that only `.sf2` format soundfonts are currently supported.

Sources: [docs/faq.md:7-9]()

### How do I adjust the audio volume?

The audio volume can be adjusted through the FluidSynth settings. You can modify the gain parameter in your code:

```python
from robopianist.music import synthesize

# Adjust gain (default is 0.8)
synthesize.FLUIDSYNTH_GAIN = 1.2  # Increase volume
```

### Why is there no sound when I run the simulation?

No sound issues could be caused by:

1. Missing or incorrectly installed FluidSynth
2. Invalid soundfont path
3. Audio device configuration problems

Check that FluidSynth is properly installed and that the soundfont path (`SF2_PATH`) is correct. You can also try using headphones or different audio outputs.

## Tasks and Environment

### What's the difference between the different piano tasks?

```mermaid
graph TD
    A["PianoOnlyTask (Base Class)"] --> B["SelfActuatedPiano"]
    A --> C["PianoTask"]
    C --> D["PianoWithOneShadowHand"]
    C --> E["PianoWithShadowHands"]
    
    B["SelfActuatedPiano
    (Keys move automatically)"]
    D["PianoWithOneShadowHand
    (Single hand control)"]
    E["PianoWithShadowHands
    (Two hand control)"]
```

- **SelfActuatedPiano**: Keys move automatically according to the MIDI file. Useful for testing and visualization.
- **PianoWithOneShadowHand**: A single robotic hand (left or right) plays the piano. Simpler than the two-hand version but still challenging.
- **PianoWithShadowHands**: Two robotic hands play the piano. The most complex and realistic scenario.

### How do I select which pieces of music to play?

You can select music from the built-in datasets or provide your own MIDI files:

```python
from robopianist.music import load
from robopianist.tasks import piano_with_shadow_hands

# Using a built-in MIDI
midi = load("rousseau_bach_prelude")

# Or load your own MIDI file
# midi = load("/path/to/your/midi_file.mid")

# Create a task with this MIDI
task = piano_with_shadow_hands.PianoWithShadowHands(midi=midi)
```

### Can I adjust the difficulty of the tasks?

Yes, you can adjust difficulty through several parameters:

1. **MIDI selection**: Choose simpler or more complex pieces
2. **Tempo adjustment**: Slow down complex pieces using the `stretch` method
3. **Task configuration**: Modify reward weights, observation spaces, and termination conditions

Example for slowing down a piece:

```python
midi = load("rousseau_chopin_ballade")
slower_midi = midi.stretch(factor=1.5)  # 50% slower
```

## MIDI and Music Processing

### How do I use my own MIDI files?

You can load custom MIDI files using the `load` function:

```python
from robopianist.music import load

# Load a custom MIDI file
midi = load("/path/to/your/midi_file.mid")

# Use it in a task
from robopianist.tasks import piano_with_shadow_hands
task = piano_with_shadow_hands.PianoWithShadowHands(midi=midi)
```

### How can I preprocess MIDI files for better performance?

You can preprocess MIDI files in several ways:

```python
from robopianist.music import load

midi = load("your_midi_file")

# Adjust speed
slower_midi = midi.stretch(factor=1.5)  # 50% slower

# Transpose to a different key
transposed_midi = midi.transpose(amount=2)  # Up 2 semitones

# Remove silence at the beginning and end
trimmed_midi = midi.trim_silence()
```

### What MIDI datasets are included with RoboPianist?

RoboPianist includes:

1. **Rousseau performances**: High-quality piano performances
2. **PIG dataset**: Piano performances with fingering annotations
3. **Debug MIDIs**: Simple examples for testing

```mermaid
graph TD
    A["MIDI Sources in RoboPianist"] --> B["Rousseau MIDIs
    (music.DEBUG_MIDIS)"]
    A --> C["PIG Dataset
    (music.PIG_MIDIS)"]
    A --> D["Custom MIDIs
    (User Provided)"]
    
    C --> E["PIG Dataset Preprocessing
    (CLI tools)"]
    E --> F["pig_single_finger"]
    
    B --> G["music.load()"]
    F --> G
    D --> G
    
    G --> H["MidiFile Object
    (Can be manipulated)"]
    H --> I["Used by Piano Tasks"]
```

## Shadow Hands and Control

### Can I modify the shadow hand model?

Yes, you can modify several aspects of the shadow hand models:

```python
from robopianist.models.hands import ShadowHand
from robopianist.models.hands.hand import HandSide

# Create a custom shadow hand
hand = ShadowHand(
    side=HandSide.RIGHT,  # RIGHT or LEFT
    primitive_fingertip_collisions=True,  # Simplified collision geometry
    reduced_action_space=True  # Fewer degrees of freedom
)
```

### Why are the shadow hands not reaching the keys properly?

Poor key reaching could be due to:

1. **Action scaling**: Make sure your actions are properly scaled to the hand's range
2. **Initial position**: Check if the hand's initial position is appropriate
3. **Reward function**: Ensure your reward function encourages proper key pressing

You can visualize the expected hand positions using the fingering trajectory:

```python
from robopianist.music import NoteTrajectory
trajectory = NoteTrajectory.from_midi(midi)
# Then inspect trajectory.notes and trajectory.fingerings
```

## Advanced Usage

### How do I record videos of the piano playing?

You can record videos using the DMC video wrapper:

```python
from robopianist.wrappers import DMCVideoRecorder

# Create your environment first
# env = ...

# Wrap it with the video recorder
video_env = DMCVideoRecorder(
    env,
    save_dir="/path/to/save/videos",
    filename_prefix="piano_performance",
    record_every=1
)
```

### Can I use RoboPianist with reinforcement learning frameworks?

Yes, RoboPianist environments follow the standard DM Control interface and can be used with frameworks like:

- JAX + Flax
- PyTorch
- TensorFlow

Each environment provides standardized `action_spec()` and `observation_spec()` methods that define the interface for RL algorithms.

### How do I access pixel observations for vision-based agents?

Use the pixel observations wrapper:

```python
from robopianist.wrappers import PixelObservationWrapper

# Create your environment first
# env = ...

# Wrap it with the pixel observation wrapper
pixel_env = PixelObservationWrapper(
    env,
    pixels_only=False,  # Set to True to discard non-pixel observations
    render_kwargs={
        "width": 640,
        "height": 480,
        "camera_id": 0
    }
)
```

## Troubleshooting

```mermaid
flowchart TD
    A["Error or Issue"] --> B{"Installation Error?"}
    B -- Yes --> C{"FluidSynth Error?"}
    B -- No --> D{"Runtime Error?"}
    
    C -- Yes --> E["Install FluidSynth:
    apt-get/brew install fluidsynth"]
    C -- No --> F{"ffi_type_uint32 Error?"}
    
    F -- Yes --> G["Add LD_PRELOAD to .bashrc"]
    F -- No --> H["Check Dependencies"]
    
    D -- Yes --> I{"No Sound?"}
    D -- No --> J{"Performance Issue?"}
    
    I -- Yes --> K["Check Soundfont Path
    and Audio Device"]
    I -- No --> L{"Shadow Hand Issues?"}
    
    L -- Yes --> M["Check Action Scaling
    and Initial Position"]
    L -- No --> N["Check MIDI File"]
    
    J -- Yes --> O["Try Stretching MIDI
    or Simplifying Task"]
    J -- No --> P["Check Documentation
    for Specific Issue"]
```

### Common errors and their solutions

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| `ImportError: Couldn't find the FluidSynth library` | FluidSynth not installed | Install FluidSynth for your OS |
| `OSError: undefined symbol ffi_type_uint32` | Library conflict with libffi | Add LD_PRELOAD to your .bashrc |
| No sound output | Incorrect soundfont path or audio device | Check `SF2_PATH` and audio output device |
| Shadow hands not pressing keys correctly | Action scaling or initial position issues | Verify action ranges and hand positioning |
| `KeyError` when loading MIDI | MIDI file not found in built-in datasets | Use full path for custom MIDIs |
| Poor simulation performance | Resource limitations | Try reducing rendering quality or using headless mode |

### How do I report bugs or request features?

If you encounter bugs or want to request features:

1. Check the existing [GitHub issues](https://github.com/google-research/robopianist/issues)
2. Create a new issue with a detailed description
3. For bug reports, include:
   - Your operating system and Python version
   - Steps to reproduce the issue
   - Any error messages (full traceback)

For contributing code, see the [Development Guide](#5).