<!-- source: DeepWiki mcp.deepwiki.com · repo rosewang2008/gym-cooking · page 4 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/environments.md](docs/environments.md)

</details>



This guide provides comprehensive instructions for using the Gym-Cooking environment to run experiments, configure different agent models, and visualize results. For information about environment design and customization, see [Design and Customization](#3), and for details about specific environments and recipes, see [Environments and Recipes](#4.1).

## Basic Command Structure

The Gym-Cooking environment is controlled through command-line arguments to the main script. All commands should be run from the `gym_cooking/` directory where the `main.py` file is located.

The basic structure for running an experiment is:

```
python main.py --num-agents <number> --level <level_name> --model1 <model_name> --model2 <model_name> ...
```

Where:
- `--num-agents`: Specifies the number of agents (1-4)
- `--level`: Specifies the environment layout and recipe (e.g., `open-divider_salad`)
- `--model1`, `--model2`, etc.: Specify the agent models for each agent

Sources: [README.md:63-82]()

## Agent Models

The environment supports multiple agent models with different coordination strategies:

| Model Flag | Full Name | Description |
|------------|-----------|-------------|
| `bd` | Bayesian Delegation | Agents that infer others' intentions through inverse planning |
| `up` | Uniform Priors | Similar to BD but assumes uniform priors over all possible tasks |
| `dc` | Divide & Conquer | Agents divide tasks by proximity without dynamic reassignment |
| `fb` | Fixed Beliefs | Agents with fixed assumptions about others' responsibilities |
| `greedy` | Greedy | Agents that select tasks purely based on proximity |

### Agent Models Diagram

```mermaid
graph TD
    subgraph "Agent Models"
        BD["bd - Bayesian Delegation"]
        UP["up - Uniform Priors"]
        DC["dc - Divide & Conquer"]
        FB["fb - Fixed Beliefs"]
        GR["greedy - Greedy Agent"]
    end
    
    BD --> TOM["Theory of Mind"]
    BD --> IP["Inverse Planning"]
    UP --> UP_PLAN["Uniform Task Distribution"]
    DC --> DC_PLAN["Static Task Assignment"]
    FB --> FB_PLAN["Pre-assigned Responsibilities"]
    GR --> GR_PLAN["Proximity-based Selection"]
    
    subgraph "Task Execution"
        PLAN["Recipe Planning"]
        NAV["Navigation Planning"]
    end
    
    BD --> PLAN
    UP --> PLAN
    DC --> PLAN
    FB --> PLAN
    GR --> PLAN
    
    PLAN --> NAV
```

Sources: [README.md:71-76]()

## Running Experiments

### Single Experiment

To run a single experiment with specific agents and environment:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd
```

This example runs two Bayesian Delegation agents in the partial-divider environment with the salad recipe.

### Ad-hoc Collaboration

You can mix different agent models in the same environment:

```
python main.py --num-agents 3 --level full-divider_tl --model1 up --model2 dc --model3 bd
```

This runs three different agent types (Uniform Priors, Divide & Conquer, and Bayesian Delegation) in the full-divider environment with the tomato-lettuce recipe.

### Experiment Workflow

```mermaid
flowchart TD
    START["Start Experiment"] --> CMD["Command Line\nmain.py with arguments"]
    CMD --> ARGS["Parse Arguments\n--num-agents\n--level\n--model*"]
    ARGS --> ENV["Initialize Environment\nOvercookedEnvironment"]
    ENV --> AGENTS["Create Agent Models\nBased on model flags"]
    AGENTS --> WORLD["Initialize World\nFrom level file"]
    WORLD --> RECIPES["Load Recipes\nFrom level specification"]
    RECIPES --> LOOP["Main Loop\nEnvironment.step()"]
    LOOP --> ACTIONS["Agent Actions"]
    ACTIONS --> UPDATE["Update Environment"]
    UPDATE --> CHECK{"Recipe\nCompleted?"}
    CHECK -->|"No"| LOOP
    CHECK -->|"Yes"| END["End Experiment"]
    
    subgraph "Optional Features"
        RECORD["--record\nSave observations as images"]
        PLAY["--play\nManual control mode"]
    end
    
    CMD --> RECORD
    CMD --> PLAY
```

Sources: [README.md:63-84]()

## Manual Control

For manually controlling agents and exploring the environment, use the `--play` flag:

```
python main.py --num-agents 2 --level open-divider_salad --play
```

In manual mode:
- Control only one agent at a time using arrow keys
- Toggle between agents by pressing `1`, `2`, `3`, or `4` keys (up to the number of agents specified)
- Press Enter to save a screenshot to `misc/game/screenshots`

Sources: [README.md:91-97]()

## Additional Options

### Recording Observations

To save image observations at each timestep, add the `--record` flag:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd --record
```

Images will be saved in the `misc/game/record` directory.

### Environment Observations

While the environment uses object-oriented representations internally, image observations are also available in the `info` dictionary returned by the `step` function:

```python
# Example of accessing image observations
obs, reward, done, info = env.step(action)
image_observation = info['image_obs']
```

Sources: [README.md:86-90](), [README.md:84]()

## Available Environments and Recipes

The `--level` argument combines both environment layout and recipe. The format is `[layout]_[recipe]`.

### Layouts

| Layout | Description |
|--------|-------------|
| `open-divider` | Single 7x7 room with no divider |
| `partial-divider` | 7x7 room with partial divider allowing movement |
| `full-divider` | 7x7 room with full divider restricting movement |

### Recipes

| Recipe | Description |
|--------|-------------|
| `tomato` | Simple tomato recipe |
| `tl` | Tomato-lettuce recipe |
| `salad` | Full salad recipe (most complex) |

### Environment-Recipe Mapping

```mermaid
graph LR
    subgraph "Environments"
        OPEN["open-divider"]
        PARTIAL["partial-divider"]
        FULL["full-divider"]
    end
    
    subgraph "Recipes"
        TOMATO["tomato"]
        TL["tl (tomato-lettuce)"]
        SALAD["salad"]
    end
    
    OPEN --- TOMATO
    OPEN --- TL
    OPEN --- SALAD
    
    PARTIAL --- TOMATO
    PARTIAL --- TL
    PARTIAL --- SALAD
    
    FULL --- TOMATO
    FULL --- TL
    FULL --- SALAD
```

Sources: [docs/environments.md:8-55]()

## Reproducing Paper Results

To reproduce the results from the "Too many cooks" paper:

1. Use the provided script for running experiments on multiple seeds:
```
cd gym_cooking
./run_experiments.sh
```

2. For running experiments with 3 agents, modify `run_experiments.sh` with `num_agents=3`.

3. To generate the graphs from the paper results:
```
cd gym_cooking/misc/metrics
python make_graphs.py --legend --time-step
python make_graphs.py --legend --completion
```

Sources: [README.md:100-122]()

## Command-Line Interface to Code Mapping

```mermaid
flowchart TD
    CMD["Command Line Arguments\nmain.py"] --> PARSER["ArgumentParser"]
    PARSER --> NUM_AGENTS["--num-agents"]
    PARSER --> LEVEL["--level"]
    PARSER --> MODELS["--model1, --model2..."]
    PARSER --> PLAY["--play"]
    PARSER --> RECORD["--record"]
    
    NUM_AGENTS --> ENV["OvercookedEnvironment"]
    LEVEL --> LEVEL_LOADER["Level Loader\nloads level layouts and recipes"]
    MODELS --> AGENT_FACTORY["Agent Factory\ncreates appropriate agent models"]
    
    LEVEL_LOADER --> ENV
    AGENT_FACTORY --> ENV
    
    PLAY --> MANUAL["Manual Control Mode"]
    RECORD --> RECORDER["Observation Recorder"]
    
    MANUAL --> ENV
    RECORDER --> ENV
    
    ENV --> GAME["Game/GameImage\nvisualization"]
    ENV --> STEP["env.step()\nmain interaction method"]
```

Sources: [README.md:63-97]()

## Usage Examples

Here are some common usage examples:

### Self-Play with Bayesian Delegation

```
python main.py --num-agents 2 --level open-divider_salad --model1 bd --model2 bd
```

### Mixed Agents on Tomato-Lettuce Recipe

```
python main.py --num-agents 3 --level partial-divider_tl --model1 bd --model2 dc --model3 fb
```

### Manual Exploration

```
python main.py --num-agents 2 --level full-divider_tomato --play
```

### Recording an Experiment

```
python main.py --num-agents 2 --level open-divider_tl --model1 bd --model2 bd --record
```

Sources: [README.md:77-84]()

---

