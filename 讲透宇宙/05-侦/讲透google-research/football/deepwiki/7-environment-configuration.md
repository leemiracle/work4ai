<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 7 Environment Configuration · fetched 2026-11-24 -->

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [requirements.txt](requirements.txt)
- [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json)

</details>



This page documents the configuration options available for the Google Research Football (GRF) environment. It covers runtime configuration parameters, dependencies, and customization options for tailoring the football simulation to specific research needs. For installation instructions, see [Installation](#2), and for usage examples, see [Usage Examples](#5).

## Overview of Configuration System

The Google Research Football environment uses a layered configuration approach that allows researchers to customize various aspects of the simulation. Configuration happens at both initialization time and during environment usage.

```mermaid
graph TD
    subgraph "Environment Configuration Flow"
        A["Environment Initialization"] --> B["Dependencies Configuration"]
        A --> C["Runtime Configuration"]
        C --> D["Scenario Configuration"]
        C --> E["Observation Type Selection"]
        C --> F["Action Space Configuration"]
        C --> G["Rendering Options"]
        C --> H["Reward Configuration"]
    end
```

Sources: System architecture diagrams

## Dependencies Configuration

The GRF environment relies on several dependencies to function properly. These dependencies are managed through different configuration files based on your installation method.

### Python Dependencies

The following Python packages are required for the environment to function:

| Dependency | Purpose | Version Constraint |
|------------|---------|-------------------|
| pygame | Rendering and input | >=1.9.6 |
| opencv-python | Visual processing | - |
| psutil | Process management | - |
| numpy | Numerical operations | - |
| gym | RL environment interface | <=0.21.0 |
| absl-py | Flags and logging | - |
| wheel | Packaging | - |

Sources: [requirements.txt:1-8]()

### C++ Engine Dependencies

The C++ game engine requires several libraries, which are managed through vcpkg:

```mermaid
graph TD
    subgraph "C++ Engine Dependencies"
        A["gfootball-engine"] --> B["Python (3.6-3.9)"]
        A --> C["Boost Libraries"]
        C --> C1["boost-thread"]
        C --> C2["boost-filesystem"]
        C --> C3["boost-signals2"]
        C --> C4["boost-circular-buffer"]
        C --> C5["boost-interprocess"]
        C --> C6["boost-python"]
        A --> D["SDL2 Libraries"]
        D --> D1["sdl2"]
        D --> D2["sdl2-image"]
        D --> D3["sdl2-ttf"]
        D --> D4["sdl2-gfx"]
        A --> E["OpenGL"]
    end
```

Sources: [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json:1-22]()

## Runtime Environment Configuration

When creating a football environment instance, various parameters can be configured to customize behavior, appearance, and functionality.

### Environment Initialization Parameters

The following parameters can be specified when initializing the environment:

```mermaid
graph TD
    subgraph "Environment Parameters"
        A["football_env.create_environment()"] --> B["env_name"]
        A --> C["stacked"]
        A --> D["representation"]
        A --> E["rewards"]
        A --> F["write_goal_dumps"]
        A --> G["write_full_episode_dumps"]
        A --> H["render"]
        A --> I["write_video"]
        A --> J["dump_frequency"]
        A --> K["logdir"]
        A --> L["extra_players"]
        A --> M["number_of_left_players_agent_controls"]
        A --> N["number_of_right_players_agent_controls"]
        A --> O["other_config_options..."]
    end
```

Sources: System architecture diagrams

### Key Configuration Parameters

#### Scenario Configuration

The `env_name` parameter specifies which scenario to run. Scenarios define the initial state of the game, including player positions, ball location, and game objectives.

Common scenarios include:
- `11_vs_11_stochastic`: Full 11 vs 11 game with stochastic elements
- `11_vs_11_easy_stochastic`: Easier version with more control of the ball
- `5_vs_5`: Smaller game with 5 players per team
- `academy_*`: Various academy scenarios for specific skills training

#### Observation Configuration

The `representation` parameter defines how the game state is presented to the agent:

| Representation | Description | Data Format |
|----------------|-------------|------------|
| `simple115` | Default representation with 115 floats | Vector |
| `pixels` | RGB pixels showing the rendered game | Image array |
| `pixels_gray` | Grayscale pixels | Image array |
| `extracted` | Simplified rendering from top view | 2D array |
| `SMM` | Super Mini Map representation | 2D array |

#### Action Space Configuration

The action space can be configured through the choice of available actions:

| Action Set | Description | Size |
|------------|-------------|------|
| `default` | Basic movement and game actions | 19 actions |
| `full` | Complete set of all possible actions | 21+ actions |

#### Multi-Agent Configuration

Parameters for multi-agent control:
- `number_of_left_players_agent_controls`: How many players on the left team are controlled by agents
- `number_of_right_players_agent_controls`: How many players on the right team are controlled by agents
- `extra_players`: Configuration for additional player controllers

#### Rewards Configuration

The `rewards` parameter determines the reward structure used:

| Reward Type | Description |
|-------------|-------------|
| `scoring` | Reward only for scoring goals |
| `checkpoints` | Rewards for moving the ball towards the goal |
| `custom` | User-defined reward function |

#### Rendering and Data Collection

- `render`: Enable visualization of the environment
- `write_video`: Record videos of episodes
- `write_goal_dumps`: Save game state when goals are scored
- `write_full_episode_dumps`: Save the entire episode state history
- `dump_frequency`: How often to save game state
- `logdir`: Directory for storing logs and dumps

## Examples of Environment Configuration

Here are example configurations for common use cases:

### Basic Single-Agent Training Setup

```python
env = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="simple115",
    rewards="scoring",
    render=False
)
```

### Multi-Agent Environment with Video Recording

```python
env = football_env.create_environment(
    env_name="11_vs_11_stochastic",
    representation="pixels",
    rewards="checkpoints",
    render=True,
    write_video=True,
    logdir="/path/to/logs",
    number_of_left_players_agent_controls=11,
    number_of_right_players_agent_controls=0
)
```

### Customized Environment for Curriculum Learning

```python
env = football_env.create_environment(
    env_name="academy_pass_and_shoot_with_keeper",
    representation="SMM",
    rewards="scoring,checkpoints",
    stacked=True,
    render=True,
    write_full_episode_dumps=True,
    dump_frequency=1000
)
```

## Common Configuration Patterns

Different research tasks typically use different configuration patterns:

```mermaid
graph TD
    subgraph "Configuration Patterns by Research Task"
        A["Single Agent Training"] --> A1["Simple Scenarios"]
        A --> A2["simple115 Representation"]
        A --> A3["Checkpoint Rewards"]
        
        B["Multi-Agent Training"] --> B1["11_vs_11 Scenarios"]
        B --> B2["SMM Representation"]
        B --> B3["Multiple Agent Controls"]
        
        C["Imitation Learning"] --> C1["Full Game Scenarios"]
        C --> C2["Full Episode Dumps"]
        C --> C3["Write Videos"]
        
        D["Visual Learning"] --> D1["Pixel Representation"]
        D --> D2["Stacked Observations"]
        D --> D3["Frame Skipping"]
    end
```

Sources: System architecture diagrams

## Compatibility and Platform-Specific Configurations

The environment supports different Python versions with specific configurations:

| Python Version | Configuration File | Special Considerations |
|----------------|-------------------|------------------------|
| Python 3.6 | [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json]() | Version string: "3.6.4-5" |
| Python 3.7 | [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json]() | Version string: "3.7.3-3" |
| Python 3.8 | [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json]() | Version string: "3.8.3", port-version: 2 |
| Python 3.9 | [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json]() | Version semver: "3.9.7", port-version: 2 |

Sources: [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json:1-22]()

## Packaging and Distribution Configuration

When distributing the environment, the `MANIFEST.in` file controls which files are included in the package:

```
# Core engine files
recursive-include third_party/gfootball_engine *
recursive-exclude third_party/gfootball_engine *.a *.so cmake_install.cmake Makefile

# Build scripts
include gfootball/build_game_engine.*

# Documentation and examples
recursive-include gfootball/colabs *
recursive-include gfootball/doc *
recursive-include gfootball/examples *

# Fonts
recursive-include third_party/fonts *

# Excluded directories (build artifacts)
prune third_party/gfootball_engine/CMakeFiles
prune third_party/gfootball_engine/cmake-build-*
prune third_party/gfootball_engine/build*
```

Sources: [MANIFEST.in:1-18]()

## Best Practices for Environment Configuration

1. **Start Simple**: Begin with simple scenarios and gradually move to more complex ones
2. **Configure Representations Appropriately**: Choose the representation that matches your agent's architecture
3. **Use Rewards Wisely**: Scoring-only rewards are sparse; checkpoint rewards help with learning
4. **Balance Rendering**: Only enable rendering when necessary as it slows down training
5. **Save Episodes**: Use dumps for analyzing agent behavior and debugging
6. **Match Dependencies**: Ensure your Python version matches the appropriate vcpkg manifest