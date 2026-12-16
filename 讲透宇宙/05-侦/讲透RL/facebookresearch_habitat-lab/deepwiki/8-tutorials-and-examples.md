<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 8 Tutorials and Examples · fetched 2026-11-13 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/display_utils.py](examples/display_utils.py)
- [examples/franka_example.py](examples/franka_example.py)
- [examples/tutorials/nb_python/Habitat2_Quickstart.py](examples/tutorials/nb_python/Habitat2_Quickstart.py)
- [examples/tutorials/nb_python/Habitat_Lab.py](examples/tutorials/nb_python/Habitat_Lab.py)
- [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py](examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py)
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py](examples/tutorials/nb_python/habitat2_gym_tutorial.py)
- [examples/tutorials/notebooks/Habitat2_Quickstart.ipynb](examples/tutorials/notebooks/Habitat2_Quickstart.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab.ipynb](examples/tutorials/notebooks/Habitat_Lab.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb](examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb)
- [examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb](examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb)
- [test/test_examples.py](test/test_examples.py)

</details>



This page provides a comprehensive guide to getting started with the Habitat-Lab framework through tutorials and examples. It outlines the available learning resources and demonstrates how to run simulations, set up custom environments, use the Gym API, and create new tasks. For more advanced topics like training and evaluation, see [Human-in-the-Loop (HITL) System](#6).

## Overview of Available Tutorials

Habitat-Lab offers several tutorials to help users get started with the framework. These tutorials are available in both Python script (.py) and Jupyter notebook (.ipynb) formats, allowing you to work with the format that best suits your needs.

```mermaid
flowchart LR
    subgraph "Tutorial Formats"
        PY["Python Scripts (.py)"]
        NB["Jupyter Notebooks (.ipynb)"]
    end

    subgraph "Tutorial Types"
        QUICK["Quickstart\nBasic environment setup"]
        GYM["Gym API\nStandard RL interface"]
        VIS["Visualization\nTopdown maps"]
        CUSTOM["Custom Tasks\nDefining new environments"]
    end

    subgraph "Learning Path"
        BEGINNER["🔰 Beginner\nInitial setup"]
        INTER["🔄 Intermediate\nUsing existing tasks"]
        ADV["⚙️ Advanced\nCreating custom tasks"]
    end

    PY --- NB
    QUICK --> GYM
    GYM --> VIS
    VIS --> CUSTOM
    
    QUICK -.-> BEGINNER
    GYM -.-> BEGINNER
    VIS -.-> INTER
    CUSTOM -.-> ADV
```

Sources:
- [examples/tutorials/nb_python/Habitat2_Quickstart.py:33-37]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:33-36]()
- [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py:32-36]()

## Getting Started

This section provides a high-level overview of the quickstart tutorials and basic environment interaction. For detailed instructions and runnable code, refer to the [Getting Started](#8.1) child page.

The quickstart tutorials introduce the basics of setting up and interacting with Habitat environments. They cover environment initialization, running episodes, and visualizing the results.

```mermaid
sequenceDiagram
    participant User
    participant Env as "habitat.Env"
    participant Config as "habitat.get_config()"
    participant Episode as "Environment Episode"
    participant Rendering as "Visualization Tools"
    
    User->>Config: Load configuration file
    Note over Config: "pick.yaml" or custom config
    Config->>Env: Initialize environment
    User->>Env: Reset environment
    Env->>Episode: Initialize new episode
    
    loop Until Episode Over
        User->>Env: Step(action)
        Env->>Episode: Update state
        Env-->>User: Return observations
        User->>Rendering: Visualize state
    end
    
    User->>Rendering: Save video of episode
```

### Basic Environment Setup

To create and interact with a Habitat environment, you need to:

1. Load a configuration file using `habitat.get_config()` [examples/tutorials/nb_python/Habitat_Lab.py:105-114]().
2. Create an environment instance using `habitat.Env()` [examples/tutorials/nb_python/Habitat_Lab.py:120]().
3. Reset the environment to start a new episode using `env.reset()` [examples/tutorials/nb_python/Habitat_Lab.py:124]().
4. Step through the environment using `env.step()` until the episode is over [examples/tutorials/nb_python/Habitat_Lab.py:150-154]().

Here's a simple example of an interaction loop:

```python
# Create and initialize environment
with habitat.Env(config=habitat.get_config("path/to/config.yaml")) as env:
    observations = env.reset()
    
    while not env.episode_over:
        # Take random actions
        observations = env.step(env.action_space.sample())
        info = env.get_metrics()
```

You can visualize the environment state and save videos of episodes using the provided visualization tools, such as `observations_to_image()` and `overlay_frame()` [examples/tutorials/nb_python/Habitat2_Quickstart.py:141-142]():

```python
# Visualize and save video
render_obs = observations_to_image(observations, info)
video_writer.append_data(render_obs)
```

For a complete quickstart guide, see [Getting Started](#8.1).

Sources:
- [examples/tutorials/nb_python/Habitat2_Quickstart.py:132-164]()
- [examples/tutorials/notebooks/Habitat2_Quickstart.ipynb:134-167]()
- [examples/tutorials/nb_python/Habitat_Lab.py:105-156]()

## Using the Gym API

Habitat provides a standard OpenAI Gym interface, allowing you to use Habitat environments with reinforcement learning algorithms designed for the Gym API. For more details, refer to the [Getting Started](#8.1) child page.

```mermaid
flowchart TD
    subgraph "Gym Environment Setup"
        IMPORT["Import Gym and Habitat Gym"]
        MAKE["gym.make('HabitatTaskName-v0')"]
        RESET["env.reset()"]
        STEP["env.step(action)"]
        RENDER["env.render()"]
        CLOSE["env.close()"]
    end
    
    subgraph "Available Environment Types"
        BASIC["Basic Environments\n- HabitatPick-v0\n- HabitatPlace-v0\n- HabitatNavToObj-v0\n..."]
        RENDER_ENV["Render Environments\n- HabitatRenderPick-v0\n- HabitatRenderPlace-v0\n..."]
    end
    
    IMPORT --> MAKE
    MAKE --> RESET
    RESET --> STEP
    STEP -->|Loop until done| STEP
    STEP --> RENDER
    RENDER --> CLOSE
    
    BASIC -.-> MAKE
    RENDER_ENV -.-> MAKE
```

### Creating a Gym Environment

To use Habitat with the Gym API, you only need to import `gym` and `habitat.gym` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:60-63]() and then create the environment using `gym.make()` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:70]():

```python
import gym
import habitat.gym

# Create environment (with rendering capability)
env = gym.make("HabitatRenderPick-v0")

# Standard Gym loop
obs = env.reset()
done = False
while not done:
    action = env.action_space.sample()  # Replace with your agent's policy
    obs, reward, done, info = env.step(action)
    
    # Render if using a render environment
    frame = env.render("rgb_array")
    
env.close()
```

### Available Gym Environments

Habitat provides various pre-registered Gym environments for different tasks. These environments are automatically registered from the RL training configurations located under `habitat-lab/habitat/config/benchmark/rearrange` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:105]().

| Environment Type | Description | Examples |
|-----------------|-------------|----------|
| Basic Skills | Individual manipulation skills | `HabitatPick-v0`, `HabitatPlace-v0`, `HabitatOpenCab-v0` |
| Rendering Skills | Skills with additional rendering | `HabitatRenderPick-v0`, `HabitatRenderPlace-v0` |
| Composite Tasks | Multi-step, complex tasks | `HabitatTidyHouse-v0`, `HabitatSetTable-v0` |

Each environment can be customized using the `override_options` parameter in `gym.make()` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:129-134]():

```python
env = gym.make(
    "HabitatPick-v0",
    override_options=[
        "habitat.task.actions.arm_action.grip_controller=SuctionGraspAction",
    ],
)
```

For a detailed tutorial on the Gym API, see [Getting Started](#8.1).

Sources:
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:72-98]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:100-119]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:121-136]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:60-63]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:70]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:105]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:129-134]()

## Interactive and Rearrangement Examples

This section provides an overview of examples demonstrating interactive play and rearrangement tasks. For detailed usage and code, refer to the [Interactive and Rearrangement Examples](#8.2) child page.

Habitat-Lab includes several examples that showcase interactive control and complex rearrangement tasks. These examples are crucial for understanding how to build agents that can manipulate objects and interact with the environment in a human-like manner.

```mermaid
graph TD
    A[Interactive and Rearrangement Examples] --> B{Core Components}
    B --> C[interactive_play.py]
    B --> D[Rearrange HITL Examples]
    B --> E[Basic Viewer]
    B --> F[Sim Viewer]
    B --> G[Minimal App]

    C --> C1[Direct Agent Control]
    C --> C2[Keyboard/Mouse Input]

    D --> D1[Human-in-the-Loop (HITL) Interaction]
    D --> D2[Collaborative Tasks]

    E --> E1[Simple Scene Visualization]
    F --> F1[Advanced Simulation Debugging]
    G --> G1[Custom Application Development]
```

### `interactive_play.py`

The `interactive_play.py` example [test/test_examples.py:67-70]() demonstrates how to control an agent directly within a Habitat environment using keyboard and mouse inputs. This is useful for debugging agent behaviors, testing environment setups, and understanding the physics interactions. It often includes options to disable inverse kinematics for direct joint control.

### Rearrangement HITL Examples

These examples showcase Human-in-the-Loop (HITL) capabilities for rearrangement tasks. They allow human operators to interact with the simulated environment, guide agents, or perform tasks collaboratively. This is particularly relevant for data collection and training agents with human demonstrations.

### Viewers and Minimal Apps

Habitat provides various viewers and minimal applications:
- **Basic Viewer**: A simple tool for visualizing scenes and agent observations.
- **Sim Viewer**: A more advanced viewer for debugging the simulation state, including object properties and physics.
- **Minimal App**: A template for building custom interactive applications on top of Habitat.

For detailed examples and how to run them, see [Interactive and Rearrangement Examples](#8.2).

Sources:
- [test/test_examples.py:67-70]()

## VR and XR Examples

This section provides an overview of examples demonstrating Virtual Reality (VR) and Extended Reality (XR) capabilities within Habitat. For detailed usage and code, refer to the [VR and XR Examples](#8.3) child page.

Habitat-Lab supports VR and XR interactions, enabling immersive experiences and human-in-the-loop data collection in simulated environments. These examples highlight how to integrate VR hardware and handle XR inputs for tasks like object manipulation.

```mermaid
graph TD
    A[VR and XR Examples] --> B{Core Components}
    B --> C[pick_throw_vr app]
    B --> D[xr_reader experimental app]
    B --> E[XR Input Handling]

    C --> C1[VR-controlled Object Manipulation]
    C --> C2[Pick and Throw Actions]

    D --> D1[Experimental XR Data Reading]
    D --> D2[Device Tracking]

    E --> E1[Controller Input Processing]
    E --> E2[Headset Tracking]
    E --> E3[Custom XR Interactions]
```

### `pick_throw_vr` App

The `pick_throw_vr` application demonstrates fundamental VR interactions within Habitat. It allows users to pick up and throw objects in the simulated environment using VR controllers. This example is crucial for understanding how to implement physics-based object manipulation with VR input.

### `xr_reader` Experimental App

The `xr_reader` is an experimental application designed to read and process data from XR devices. It serves as a foundation for integrating various XR hardware and capturing real-time tracking and input data for research and development.

### XR Input Handling

Habitat provides mechanisms for handling XR inputs, including:
- **Controller Input**: Processing button presses, joystick movements, and trigger pulls from VR controllers.
- **Headset Tracking**: Utilizing head position and orientation data for viewpoint control and immersive navigation.
- **Custom Interactions**: Building bespoke XR interactions tailored to specific task requirements.

For detailed examples and how to set up VR/XR environments, see [VR and XR Examples](#8.3).

## Resources and Help

If you encounter issues or have questions while working with Habitat tutorials and examples, several resources are available to help you:

1. **Documentation**: Comprehensive documentation is available at https://aihabitat.org/docs/habitat-lab/
2. **Tutorials**: Additional tutorials are available at https://aihabitat.org/tutorial/2020/
3. **GitHub Issues**: For bug reports or feature requests, use the GitHub issue templates

When reporting issues, make sure to:
- Specify the Habitat-Lab and Habitat-Sim versions you are using
- Provide steps to reproduce the issue
- Include error messages and stack traces

Sources:
- [.github/ISSUE_TEMPLATE/questions-help-support.md:16-19]()
- [.github/ISSUE_TEMPLATE/bug-report.md:7-41]()

---

