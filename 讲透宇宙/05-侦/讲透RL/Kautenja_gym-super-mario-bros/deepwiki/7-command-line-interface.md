<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 7 Command Line Interface · fetched 2026-12-07 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__main__.py](__main__.py)
- [gym_super_mario_bros/_app/__init__.py](gym_super_mario_bros/_app/__init__.py)
- [gym_super_mario_bros/_app/cli.py](gym_super_mario_bros/_app/cli.py)

</details>



This document provides a comprehensive overview of the command-line interface (CLI) tools available in the gym-super-mario-bros package. The CLI allows users to interact with the Super Mario Bros environments directly from the terminal, without writing Python code. It provides options for both human play and random agent testing.

For information about the environments themselves, see [Core Environment Architecture](#3), and for details about available action spaces, see [Action Spaces](#4).

## CLI Architecture

The command-line interface is structured to allow easy access to the gym environments, with support for different modes of interaction and configuration options.

```mermaid
flowchart TB
    subgraph "CLI Entry Point"
        A["__main__.py"]
    end
    
    subgraph "Command Processing"
        B["gym_super_mario_bros._app.cli.main()"]
        C["_get_args()"]
        D["gym.make()"]
        E["JoypadSpace"]
    end
    
    subgraph "Execution Modes"
        F["play_human()"]
        G["play_random()"]
    end
    
    subgraph "Action Spaces"
        H["RIGHT_ONLY"]
        I["SIMPLE_MOVEMENT"]
        J["COMPLEX_MOVEMENT"]
    end
    
    A -->|"calls"| B
    B -->|"parses args with"| C
    B -->|"creates environment"| D
    B -->|"wraps if needed"| E
    
    E -->|"uses"| H
    E -->|"uses"| I
    E -->|"uses"| J
    
    B -->|"mode=human"| F
    B -->|"mode=random"| G
```

Sources: [__main__.py:1-6](), [gym_super_mario_bros/_app/cli.py:53-73]()

## Command Line Options

The CLI provides several command line arguments to customize the environment and interaction mode:

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--env` | `-e` | `SuperMarioBros-v0` | The name of the environment to play |
| `--mode` | `-m` | `human` | Execution mode (`human` or `random`) |
| `--actionspace` | `-a` | `nes` | Action space wrapper (`nes`, `right`, `simple`, `complex`) |
| `--steps` | `-s` | `500` | Number of random steps to take (for random mode) |
| `--stages` | `-S` | None | Random stages to sample from (for RandomStages environments) |

Sources: [gym_super_mario_bros/_app/cli.py:19-50]()

## Action Space Options

The CLI allows wrapping the environment with different action spaces to modify the available actions:

```mermaid
flowchart LR
    A["CLI Input"] -->|"--actionspace nes"| B["Native NES Controls\n(All 256 Button Combinations)"]
    A -->|"--actionspace right"| C["RIGHT_ONLY\n(Only Right Movement)"]
    A -->|"--actionspace simple"| D["SIMPLE_MOVEMENT\n(Basic Movement)"]
    A -->|"--actionspace complex"| E["COMPLEX_MOVEMENT\n(Advanced Movement)"]
    
    subgraph "JoypadSpace Wrapper"
        B
        C
        D
        E
    end
```

Action spaces are defined in the `_ACTION_SPACES` dictionary and are mapped as follows:
- `right`: Uses the `RIGHT_ONLY` action space
- `simple`: Uses the `SIMPLE_MOVEMENT` action space
- `complex`: Uses the `COMPLEX_MOVEMENT` action space

Sources: [gym_super_mario_bros/_app/cli.py:12-16](), [gym_super_mario_bros/_app/cli.py:63-68]()

## Execution Flow

The main function processes the command line arguments and sets up the environment accordingly:

```mermaid
sequenceDiagram
    participant User as "User/Terminal"
    participant Main as "__main__.py"
    participant CLI as "cli.main()"
    participant ArgParser as "_get_args()"
    participant Gym as "gym.make()"
    participant Wrapper as "JoypadSpace"
    participant Play as "play_human/play_random"
    
    User->>Main: Run command
    Main->>CLI: Call main()
    CLI->>ArgParser: Get command line arguments
    ArgParser-->>CLI: Return parsed arguments
    CLI->>CLI: Validate arguments
    
    alt Invalid arguments
        CLI->>User: Display error and exit
    else Valid arguments
        CLI->>Gym: Create environment
        Gym-->>CLI: Return environment
        
        alt actionspace != 'nes'
            CLI->>Wrapper: Wrap environment with action space
            Wrapper-->>CLI: Return wrapped environment
        end
        
        alt mode == 'human'
            CLI->>Play: Call play_human(env)
        else mode == 'random'
            CLI->>Play: Call play_random(env, steps)
        end
        
        Play->>User: Display game and handle input/output
    end
```

Sources: [gym_super_mario_bros/_app/cli.py:53-73]()

## Usage Examples

### Playing as a Human

To play Super Mario Bros with human controls using the default environment:

```
python -m gym_super_mario_bros
```

To play with a simplified action space:

```
python -m gym_super_mario_bros --actionspace simple
```

To play a specific environment:

```
python -m gym_super_mario_bros --env SuperMarioBros-2-1-v0
```

### Running with Random Actions

To watch the environment with random actions:

```
python -m gym_super_mario_bros --mode random
```

To run 1000 random steps instead of the default 500:

```
python -m gym_super_mario_bros --mode random --steps 1000
```

### Random Stages Environment

To play with a random stages environment:

```
python -m gym_super_mario_bros --env SuperMarioBrosRandomStages-v0
```

To specify which stages to randomly sample from:

```
python -m gym_super_mario_bros --env SuperMarioBrosRandomStages-v0 --stages 1-1 2-1 3-1
```

Sources: [gym_super_mario_bros/_app/cli.py:53-73]()

## CLI Integration with Package Components

The CLI integrates with various components of the gym-super-mario-bros package:

```mermaid
flowchart TD
    subgraph "CLI System"
        A["Command Line Interface"]
        B["ArgumentParser"]
        C["Environment Creation"]
        D["Action Space Wrapping"]
        E["Play Modes"]
    end
    
    subgraph "Environment System"
        F["SuperMarioBrosEnv"]
        G["SuperMarioBrosRandomStagesEnv"]
        H["NES-Py Emulator"]
    end
    
    subgraph "Action Spaces"
        I["RIGHT_ONLY"]
        J["SIMPLE_MOVEMENT"]
        K["COMPLEX_MOVEMENT"]
    end
    
    subgraph "Player Interface"
        L["play_human()"]
        M["play_random()"]
    end
    
    A -->|"processes args with"| B
    A -->|"initializes"| C
    A -->|"configures"| D
    A -->|"selects"| E
    
    C -->|"creates"| F
    C -->|"creates"| G
    
    F -->|"uses"| H
    G -->|"uses"| F
    
    D -->|"applies"| I
    D -->|"applies"| J
    D -->|"applies"| K
    
    E -->|"human mode"| L
    E -->|"random mode"| M
    
    L -->|"interacts with"| F
    L -->|"interacts with"| G
    M -->|"interacts with"| F
    M -->|"interacts with"| G
```

Sources: [gym_super_mario_bros/_app/cli.py:1-77]()

## Key CLI Implementation Details

The CLI implementation is contained primarily in the `gym_super_mario_bros/_app/cli.py` file, which defines the argument parser and main execution function. The CLI is accessible when the package is run as a module via `python -m gym_super_mario_bros`.

The main entry point is defined in `__main__.py`, which simply imports and calls the `main()` function from the CLI module.

Important implementation details:
- The CLI validates that the `--stages` argument is only provided for RandomStages environments
- When an action space wrapper is specified, the environment is wrapped with `JoypadSpace` using the appropriate action set
- The CLI leverages the `play_human` and `play_random` functions from the nes-py package to handle the actual gameplay

Sources: [__main__.py:1-6](), [gym_super_mario_bros/_app/cli.py:53-73]()

## Troubleshooting

Common issues when using the CLI:

1. **Invalid Environment Name**: If the specified environment doesn't exist, an error will be raised. Check the available environments in [Environment IDs](#5.1).

2. **Stages Argument with Non-Random Environment**: If you provide the `--stages` argument with a non-RandomStages environment, the CLI will display an error and exit.

3. **Missing ROM Files**: If the required ROM files are not found, an error will be raised. See [ROM Management](#6) for details on managing ROM files.

Sources: [gym_super_mario_bros/_app/cli.py:57-59]()

---

