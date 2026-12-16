<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robopianist · page 2 Core Components · fetched 2026-11-24 -->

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

