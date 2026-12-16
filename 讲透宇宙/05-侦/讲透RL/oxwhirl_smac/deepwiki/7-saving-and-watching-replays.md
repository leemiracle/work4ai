<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 7 Saving and Watching Replays · fetched 2026-11-13 -->

# Saving and Watching Replays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



This page explains how to save and watch replays of SMAC episodes. Replays allow you to review agent behaviors, analyze strategies, and visually assess performance. For information about rendering the environment during training, see [Rendering](#3.4).

## Overview of SMAC Replay System

SMAC leverages StarCraft II's built-in replay functionality to record and save gameplay episodes. The replay system captures all unit actions and game states, allowing comprehensive post-analysis of agent behaviors and battle outcomes.

```mermaid
flowchart TD
    subgraph "SMAC Replay System"
        env["StarCraft2Env"]
        sc2proc["SC2Process"]
        controller["SC2 Controller"]
        replay_func["save_replay() method"]
        replay_file["SC2Replay file"]
        
        env --> controller
        controller --> sc2proc
        env --> replay_func
        replay_func --> controller
        controller --> replay_file
    end
    
    subgraph "Playback Options"
        sc2client["StarCraft II Client"]
        pysc2play["pysc2.bin.play"]
        
        replay_file --> sc2client
        replay_file --> pysc2play
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

## Saving Replays

There are two primary ways to save replays in SMAC:

### 1. Direct API Call

The simplest approach is to call the `save_replay()` method of the `StarCraft2Env` class directly:

```python
env = StarCraft2Env(map_name="8m", replay_dir="my_replays", replay_prefix="example_")
# Run your episode(s)
env.save_replay()
```

This will save a replay file containing all episodes since the StarCraft II client was launched.

Key parameters when initializing the environment:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replay_dir` | Directory to save replay files | `""` (StarCraft II's Replays directory) |
| `replay_prefix` | Prefix for replay filenames | `""` (Uses map name) |

The `save_replay()` method calls the internal StarCraft II API to save the replay and logs the path where the replay was saved.

```mermaid
sequenceDiagram
    participant Agent
    participant StarCraft2Env
    participant SC2Controller
    participant FileSystem
    
    Agent->>StarCraft2Env: Initialize(replay_dir, replay_prefix)
    Agent->>StarCraft2Env: reset()
    loop Episode
        Agent->>StarCraft2Env: step(actions)
    end
    Agent->>StarCraft2Env: save_replay()
    StarCraft2Env->>SC2Controller: save_replay()
    SC2Controller->>StarCraft2Env: replay_data
    StarCraft2Env->>FileSystem: Write replay to file
    StarCraft2Env->>Agent: Log "Replay saved at: [path]"
```

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

### 2. Using PyMARL

If you're using the PyMARL framework, you can save replays by following these steps:

1. **Save model checkpoints** during training by setting:
   ```
   save_model = True
   save_model_interval = [frequency]
   ```

2. **Load trained models** and generate replays:
   ```
   save_replay = True
   checkpoint_path = [path_to_checkpoint]
   ```

When `save_replay=True`, PyMARL will automatically save replay files for `test_nepisode` episodes when in test mode.

Sources: [README.md:96-103]()

## Watching Replays

Once you've saved a replay file, there are multiple ways to watch it:

### 1. Using StarCraft II Client

The most straightforward method is to open the replay directly in the StarCraft II client:

- **On Windows/MacOS**: Simply double-click the `.SC2Replay` file
- **On Linux**: Use Wine to run the StarCraft II client and open the replay

### 2. Using PySC2

PySC2 provides a command-line tool for watching replays:

```bash
python -m pysc2.bin.play --norender --replay <path-to-replay>
```

This works for any replay as long as the map can be found by the game.

Sources: [README.md:107-119]()

## Technical Implementation

The `save_replay()` method in `StarCraft2Env` is implemented as follows:

```mermaid
classDiagram
    class StarCraft2Env {
        -_run_config
        -_controller
        -replay_dir
        -replay_prefix
        -map_name
        +save_replay()
    }
    
    class RunConfig {
        +save_replay(replay_data, replay_dir, prefix)
    }
    
    class Controller {
        +save_replay()
    }
    
    StarCraft2Env --> RunConfig: uses
    StarCraft2Env --> Controller: calls
    Controller --> RunConfig: provides replay data
```

The implementation works by:

1. Getting the replay data from the SC2 controller
2. Using the run_config to save the replay with the appropriate prefix and in the specified directory
3. Logging a message with the path where the replay was saved

The replay file includes all actions and states since the StarCraft II client was launched, which might include multiple episodes.

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

## Best Practices and Tips

- **Linux Users**: Use Wine to run the StarCraft II client for watching replays
- **Naming Convention**: Use meaningful prefixes for replay files to organize them by scenario, algorithm, or performance
- **Disk Space**: Be mindful that replay files can become large, especially for longer episodes
- **Replay Analysis**: Use replays to:
  - Debug agent behavior
  - Visualize learned policies
  - Compare performance across different algorithms
  - Demonstrate results
- **Save Representative Replays**: Consider saving replays at different stages of training to visualize learning progress

## Common Issues

- **Missing Maps**: Ensure that the map used in the replay is available in your StarCraft II installation
- **Version Compatibility**: StarCraft II replays are typically only compatible with the same version of the game they were recorded with
- **Failed Replay Saving**: Ensure you have proper write permissions to the replay directory

## Platform-Specific Notes

### Linux

On Linux, saving replays works the same as other platforms, but watching them requires Wine:

1. Install Wine
2. Run the StarCraft II client through Wine
3. Open the replay file

### MacOS/Windows

Replays can be directly opened by double-clicking the `.SC2Replay` file, which will launch the StarCraft II client and load the replay.

Sources: [README.md:105-106]()

---

