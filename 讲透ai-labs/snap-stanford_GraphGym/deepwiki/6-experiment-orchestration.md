<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 6 Experiment Orchestration · fetched 2026-11-19 -->

# Experiment Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run/parallel.sh](run/parallel.sh)
- [run/run_batch.sh](run/run_batch.sh)
- [run/run_batch_pyg.sh](run/run_batch_pyg.sh)

</details>



## Purpose and Scope

This document explains GraphGym's experiment orchestration system, which enables users to efficiently run, manage, and analyze batches of Graph Neural Network (GNN) experiments. The focus is on the tooling and workflows that facilitate systematic exploration of the GNN design space through controlled experimentation. For information about the configuration system itself, see [Configuration System](#2), and for details on training and evaluation processes, see [Training and Evaluation](#5).

## Overview

GraphGym's experiment orchestration is designed to support large-scale experimentation, allowing researchers to:

1. Generate multiple experiment configurations using grid search
2. Execute experiments in parallel with managed concurrency
3. Automatically aggregate and analyze results

```mermaid
flowchart TD
    subgraph "Configuration Generation"
        config["Base Config (.yaml)"] --> cfg_gen["configs_gen.py"]
        grid["Grid File (.txt)"] --> cfg_gen
        budget["Budget Config (.yaml)"] -.-> cfg_gen
        cfg_gen --> exp_configs["Generated Configs"]
    end
    
    subgraph "Parallel Execution"
        exp_configs --> parallel["parallel.sh"]
        parallel --> exp1["Experiment 1"]
        parallel --> exp2["Experiment 2"]
        parallel --> expN["Experiment N..."]
    end
    
    subgraph "Result Collection"
        exp1 --> res1["Results 1"]
        exp2 --> res2["Results 2"]
        expN --> resN["Results N..."]
    end
    
    subgraph "Result Aggregation"
        res1 --> agg["agg_batch.py"]
        res2 --> agg
        resN --> agg
        agg --> agg_results["Aggregated Results"]
    end
```

Sources: [README.md:15-20]()

## Configuration Generation

The first step in orchestrating experiments is generating configuration files for each experiment variant using GraphGym's configuration system.

### Base Configuration and Grid Files

The configuration generation process combines:

- **Base Configuration File**: A YAML file defining the default parameters (e.g., `configs/example.yaml`)
- **Grid File**: A text file specifying parameter variations (e.g., `grids/example.txt`)
- **Budget Configuration File** (Optional): Controls computational budget by auto-adjusting hidden dimensions

```mermaid
flowchart LR
    subgraph "Input Files"
        base["Base Config\n(example.yaml)"] --> gen["configs_gen.py"]
        grid["Grid File\n(example.txt)"] --> gen
        budget["Budget Config\n(Optional)"] -.-> gen
    end
    
    subgraph "Generated Configs"
        gen --> cfg1["Config 1\ndataset: Cora\nmodel: GCN"]
        gen --> cfg2["Config 2\ndataset: Cora\nmodel: GAT"]
        gen --> cfg3["Config 3\ndataset: PubMed\nmodel: GCN"]
        gen --> cfg4["Config 4\ndataset: PubMed\nmodel: GAT"]
        gen --> cfgN["..."]
    end
```

### Configuration Generation Command

To generate experiment configurations:

```bash
python configs_gen.py --config configs/example.yaml \
  --config_budget configs/example.yaml \
  --grid grids/example.txt \
  --out_dir configs
```

This will produce multiple configuration files in the output directory (e.g., `configs/example_grid_example/`), one for each combination of parameters specified in the grid file.

Sources: [run/run_batch.sh:8-14](), [README.md:229-249]()

## Parallel Execution

Once the configuration files are generated, GraphGym can execute the experiments in parallel with controlled concurrency.

### Parallel Execution System

The `parallel.sh` script implements a job queue system that:

1. Takes a directory of configuration files as input
2. Launches experiments up to a maximum concurrent job limit
3. Automatically starts new jobs as running jobs complete
4. Handles clean termination when interrupted (via SIGINT)

```mermaid
flowchart TB
    parallel["parallel.sh"] --> loop["For each config file"]
    
    loop --> check["Check if MAX_JOBS\nreached"]
    check -->|"Yes"| wait["Wait for a job\nto complete"]
    check -->|"No"| launch["Launch job"]
    
    wait --> launch
    launch --> job["python main.py\n--cfg CONFIG\n--repeat REPEAT\n--mark_done"]
    
    job --> results["Experiment Results"]
```

Sources: [run/parallel.sh:1-21]()

### Parallel Execution Command

To execute experiments in parallel:

```bash
bash parallel.sh configs/example_grid_example 3 8
```

This runs all configurations in the specified directory, repeating each experiment 3 times with different random seeds, and running up to 8 jobs concurrently.

### Ensuring Experiment Completion

GraphGym typically runs the parallel execution multiple times to ensure all experiments complete successfully:

```bash
bash parallel.sh configs/example_grid_example 3 8
# Rerun to catch any missed experiments
bash parallel.sh configs/example_grid_example 3 8
# Rerun again for good measure
bash parallel.sh configs/example_grid_example 3 8
```

Each run only executes experiments that haven't been marked as done, so subsequent runs catch any experiments that failed or were interrupted.

Sources: [run/run_batch.sh:16-21](), [README.md:256-262]()

## Result Management

After experiments complete, GraphGym provides tools for aggregating and analyzing the results.

### Result Directory Structure

Results are organized hierarchically:

```
results/example_grid_example/
├── config1/
│   ├── 1/                  # First random seed
│   ├── 2/                  # Second random seed
│   ├── 3/                  # Third random seed
│   └── agg/                # Aggregated across seeds
├── config2/
│   └── ...
└── agg/                    # Aggregated across configs
    ├── val.csv             # Validation results at final epoch
    ├── val_best.csv        # Best validation results
    ├── test.csv            # Test results at final epoch
    └── test_best.csv       # Test results at best validation epoch
```

### Result Aggregation Command

To aggregate results across all experiments:

```bash
python agg_batch.py --dir results/example_grid_example
```

This generates aggregate statistics in the `results/example_grid_example/agg/` directory, including CSV files with performance metrics for all model configurations.

```mermaid
flowchart TD
    subgraph "Individual Experiment Results"
        config1["Config 1 Results"]
        config2["Config 2 Results"]
        configN["Config N Results..."]
    end
    
    config1 --> agg_batch["agg_batch.py"]
    config2 --> agg_batch
    configN --> agg_batch
    
    agg_batch --> agg_dir["Aggregated Results Directory"]
    
    subgraph "Aggregated Result Files"
        agg_dir --> val["val.csv"]
        agg_dir --> val_best["val_best.csv"]
        agg_dir --> test["test.csv"]
        agg_dir --> test_best["test_best.csv"]
    end
```

Sources: [run/run_batch.sh:23-24](), [README.md:265-276]()

## Complete Batch Experiment Workflow

The complete workflow for running batch experiments is encapsulated in the `run_batch.sh` script. This shell script coordinates all the steps described above:

1. Generate configurations using `configs_gen.py`
2. Run the experiments in parallel using `parallel.sh`, with multiple passes to ensure completion
3. Aggregate results using `agg_batch.py`

```bash
# Example batch script
CONFIG=example
GRID=example
REPEAT=3
MAX_JOBS=8

# Generate configs
python configs_gen.py --config configs/${CONFIG}.yaml \
  --config_budget configs/${CONFIG}.yaml \
  --grid grids/${GRID}.txt \
  --out_dir configs

# Run experiments
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS

# Aggregate results
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

Sources: [run/run_batch.sh:1-25]()

## Alternative Backends

GraphGym supports both DeepSNAP (default) and PyTorch Geometric (PyG) backends. For PyG, the workflow is similar but uses `run_batch_pyg.sh` instead, which invokes `main_pyg.py` rather than `main.py`.

```bash
# PyG backend execution
bash run_batch_pyg.sh
```

This allows users to leverage the same experimental framework with different GNN implementations.

Sources: [run/run_batch_pyg.sh:1-25](), [README.md:177-188]()

## Result Analysis

After aggregating results, researchers can use GraphGym's analysis tools to visualize and interpret experiment outcomes. The package includes a Jupyter notebook (`analysis/example.ipynb`) that automatically generates visualizations comparing different model configurations.

This analysis capability is particularly useful for understanding which GNN design choices are most effective for specific tasks, as demonstrated in GraphGym's example use cases such as the "Design Space for Graph Neural Networks" paper.

Sources: [README.md:280-288]()

## Conclusion

GraphGym's experiment orchestration system provides a robust framework for conducting systematic explorations of the GNN design space. By automating configuration generation, parallel execution, and result aggregation, it enables researchers to efficiently run large-scale experiments and identify optimal GNN designs for their specific applications.

---

