<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 8 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/graph_viz.py](hyperopt/graph_viz.py)
- [hyperopt/main.py](hyperopt/main.py)

</details>



This document describes the command-line interface (CLI) provided by Hyperopt for running hyperparameter optimization from the terminal. The CLI allows users to execute hyperparameter searches, visualize results, and manage experiments without writing Python code.

For information about the core optimization process, see [Core Optimization Process](#2), and for distributed execution, see [Distributed and Parallel Execution](#4).

## Overview

Hyperopt provides a command-line interface through entry points defined in the `main.py` module. The CLI supports multiple commands, including running searches, generating visualizations, and managing experiment states through serialization.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        CLI["Command Line Interface"]
        CLI --> Search["hyperopt-search"]
        CLI --> Plot["hyperopt-plot-history"]
        CLI --> Dryrun["hyperopt-dryrun"]
    end
    
    subgraph "Command Handlers"
        Search --> MainSearch["main_search()"]
        Plot --> PlotHistory["main_plot_history()"]
        Dryrun --> MainDryrun["main_dryrun()"]
    end
    
    subgraph "Core Components"
        MainSearch --> SerialExp["SerialExperiment"]
        SerialExp --> Bandit["Bandit (Search Space)"]
        SerialExp --> BanditAlgo["BanditAlgorithm (Search Algorithm)"]
    end
    
    subgraph "State Management"
        MainSearch --> LoadExp["Load Experiment"]
        MainSearch --> SaveExp["Save Experiment"]
    end
```

Sources: [hyperopt/main.py:107-135]()

## Command Structure

The Hyperopt CLI follows a command-subcommand structure where the first argument specifies which operation to perform. The main dispatcher function routes the command to the appropriate handler.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry Point"
    participant Dispatcher as "main() Dispatcher"
    participant Handler as "Command Handler"
    participant Core as "Hyperopt Core"
    
    User->>CLI: Invoke with command
    CLI->>Dispatcher: Forward command
    Dispatcher->>Dispatcher: Look up handler function
    Dispatcher->>Handler: Call handler with remaining args
    Handler->>Core: Initialize experiment
    Handler->>Core: Run experiment
    Core-->>Handler: Return results
    Handler-->>User: Save results/display output
```

Sources: [hyperopt/main.py:108-129]()

## Available Commands

### search

The `search` command is the primary CLI interface for running hyperparameter optimization. It requires a bandit (search space) and a bandit algorithm specification.

Example usage:
```
hyperopt-search my_bandit.json my_algorithm.json --steps 200 --save experiment.pkl
```

The command supports the following options:

| Option | Default | Description |
|--------|---------|-------------|
| `--load` | "" | Path to a pickled experiment to resume |
| `--save` | "experiment.pkl" | Path where to save the experiment after completion |
| `--steps` | 100 | Number of trials to run before exiting |
| `--workdir` | "~/.hyperopt.workdir" | Directory for temporary work files |
| `--bandit-argfile` | None | Path to a file with arguments for the bandit constructor |
| `--bandit-algo-argfile` | None | Path to a file with arguments for the algorithm constructor |

Sources: [hyperopt/main.py:29-106]()

### dryrun and plot_history

The CLI also supports `dryrun` and `plot_history` commands, which are referenced in the code but not fully documented in the provided file snippets.

- `dryrun`: Likely checks if an experiment can be run without actually executing trials
- `plot_history`: Visualizes the history of an optimization run

Sources: [hyperopt/main.py:116-117]()

## Command Processing Flow

When a command is executed, Hyperopt processes it through the following steps:

```mermaid
flowchart TD
    A["Parse Command Line Arguments"] --> B{"Command = search?"}
    B -->|Yes| C["Parse Bandit & Algorithm JSON"]
    B -->|No| D{"Command = dryrun/plot_history?"}
    D -->|Yes| E["Handle other commands"]
    D -->|No| F["Error: Unrecognized command"]
    
    C --> G{"Load option specified?"}
    G -->|Yes| H["Load existing experiment"]
    G -->|No| I["Create new experiment"]
    
    H --> J["Run experiment for specified steps"]
    I --> J
    
    J --> K{"Save option specified?"}
    K -->|Yes| L["Save experiment to file"]
    K -->|No| M["Exit without saving"]
    
    E --> N["Execute corresponding handler"]
```

Sources: [hyperopt/main.py:29-106]()

## JSON Specification Format

Hyperopt's CLI requires JSON specifications for the bandit (search space) and algorithm. These specifications are used to instantiate the corresponding Python objects.

For the bandit and algorithm specification, you can either:
1. Provide a JSON string directly that can be resolved to a Python object
2. Provide argument files with more complex configurations

### Argument File Format

The argument files should contain pickled dictionaries with the following structure:

```python
{
    'args': (arg1, arg2, ...),  # Tuple of positional arguments
    'kwargs': {                 # Dictionary of keyword arguments
        'param1': value1,
        'param2': value2,
        ...
    }
}
```

Sources: [hyperopt/main.py:62-79]()

## Visualization through Command Line

Hyperopt provides command-line tools for visualizing hyperparameter relationships using Graphviz's dot language. While not directly exposed as a CLI command in the provided code, the `dot_hyperparameters` function can be used to generate visualization specifications.

```mermaid
graph TD
    subgraph "Visualization Process"
        CLI["CLI Command"] --> ExportDot["Export .dot file"]
        ExportDot --> RunGraphviz["Run graphviz command\n(e.g., dot -Tpng file.dot > file.png)"]
        RunGraphviz --> ViewImage["View generated image"]
    end
    
    subgraph "Visualization Content"
        Space["Hyperparameter Space"] --> Nodes["Nodes"]
        Nodes --> Parameters["Parameters (rectangular)"]
        Nodes --> Conditions["Conditions (elliptical)"]
        Space --> Edges["Edges (dependency relationships)"]
    end
```

Example shell usage after generating a dot file:
```bash
dot -Tpng hyperparams.dot > hyperparams.png
```

Sources: [hyperopt/graph_viz.py:1-77]()

## Example Usage Workflow

A typical workflow for using Hyperopt's CLI might look like:

1. Define your search space and algorithm in JSON format or through argfiles
2. Run an initial search:
   ```bash
   hyperopt-search myspace.json tpe.json --steps 50 --save exp1.pkl
   ```
3. Resume the search with more steps:
   ```bash
   hyperopt-search myspace.json tpe.json --load exp1.pkl --steps 100 --save exp2.pkl
   ```
4. Visualize the results:
   ```bash
   hyperopt-plot-history exp2.pkl
   ```

Sources: [hyperopt/main.py:29-106]()

## Implementation Details

The CLI is implemented through the `main.py` module which provides:

1. `main_search()`: The handler for the search command that:
   - Parses command-line options
   - Loads an existing experiment or creates a new one
   - Runs the experiment for the specified number of steps
   - Optionally saves the experiment state

2. `main()`: The general dispatcher that:
   - Sets up logging
   - Maps command names to handler functions
   - Loads and executes the appropriate handler

3. Script entry point that calls `main()` with the appropriate command

The `SerialExperiment` class is used to manage the execution of trials in a sequential manner.

Sources: [hyperopt/main.py:15-134]()

## Limitations and Best Practices

- The CLI functionality appears less extensively documented than the Python API
- Command-line options are limited compared to the full capabilities of the Python API
- For complex hyperparameter spaces or algorithms, it's recommended to:
  1. Create the configuration in Python
  2. Pickle it to a file
  3. Reference it using the argfile options

For more advanced usage scenarios, consider using the Python API directly as described in [Core Optimization Process](#2).

Sources: [hyperopt/main.py:29-106]()

---

