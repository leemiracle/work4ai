<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 8 Advanced Examples · fetched 2026-11-19 -->

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run/scripts/IDGNN/run_idgnn_edge.sh](run/scripts/IDGNN/run_idgnn_edge.sh)
- [run/scripts/design/run_design_round1.sh](run/scripts/design/run_design_round1.sh)

</details>



This document provides an overview of advanced experiment examples included in GraphGym. These examples demonstrate how to use GraphGym for specific research tasks and architecture exploration. The page covers ready-to-run experiment scripts for Identity-aware Graph Neural Networks (IDGNN), GNN architecture design exploration, and Open Graph Benchmark (OGB) datasets.

For basic usage of GraphGym, please refer to [Basic Usage](#1.2). For information about extending GraphGym with custom components, see [Extension and Customization](#7).

## General Workflow for Advanced Experiments

Advanced experiments in GraphGym follow a consistent workflow that leverages the platform's modular design:

```mermaid
flowchart TD
    subgraph "Experiment Setup"
        config_yaml["Configuration YAML\n(configs/DIR/CONFIG.yaml)"]
        grid_txt["Grid Search Parameters\n(grids/DIR/GRID.txt)"]
        sample_alias["Sample Alias File\n(sample/ALIAS.txt)"]
        
        config_yaml --> configs_gen["configs_gen.py"]
        grid_txt --> configs_gen
        sample_alias -- "Optional for design experiments" --> configs_gen
        
        configs_gen --> generated_configs["Generated Configs\n(configs/CONFIG_grid_GRID/)"]
    end
    
    subgraph "Experiment Execution"
        generated_configs --> parallel["parallel.sh"]
        parallel --> main_py["main.py/main_pyg.py"]
        main_py --> results["Experiment Results\n(results/CONFIG_grid_GRID/)"]
    end
    
    subgraph "Analysis"
        results --> agg_batch["agg_batch.py"]
        agg_batch --> aggregated["Aggregated Results\n(results/CONFIG_grid_GRID/agg)"]
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:12-26](), [run/scripts/design/run_design_round1.sh:14-30]()

## IDGNN Experiments

IDGNN (Identity-aware Graph Neural Networks) experiments demonstrate how to use GraphGym to implement and evaluate identity-aware GNNs, which can distinguish vertices with identical structural roles.

### IDGNN Edge Prediction Experiments

The IDGNN edge prediction experiments evaluate the performance of identity-aware GNNs on link prediction tasks:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        config["configs/IDGNN/edge.yaml"]
        grid["grids/IDGNN/link.txt"]
    end
    
    subgraph "Execution Workflow"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        configs_gen --> generated_configs["configs/edge_grid_link/"]
        generated_configs --> parallel["parallel.sh"]
        parallel --> results["results/edge_grid_link/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/edge_grid_link/agg/"]
    end
```

To run IDGNN edge prediction experiments:

1. Navigate to the GraphGym root directory
2. Execute the script: `bash run/scripts/IDGNN/run_idgnn_edge.sh`
3. The script will:
   - Generate configurations using `configs/IDGNN/edge.yaml` and `grids/IDGNN/link.txt`
   - Run experiments in parallel (3 repeats)
   - Aggregate results in `results/edge_grid_link/agg/`

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:3-27]()

### IDGNN Path Prediction Experiments

IDGNN path prediction experiments are particularly focused on the enzymes dataset:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        config["configs/IDGNN/edge.yaml"]
        grid["grids/IDGNN/path.txt"]
    end
    
    subgraph "Execution Workflow"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        configs_gen --> generated_configs["configs/edge_grid_path/"]
        generated_configs --> parallel["parallel.sh"]
        parallel --> results["results/edge_grid_path/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/edge_grid_path/agg/"]
    end
```

The path prediction experiments use the same base configuration file but a different grid file. The script for these experiments is included in the same shell script as the edge prediction experiments and runs after them.

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:31-54]()

## Design Experiments

Design experiments systematically explore the design space of Graph Neural Networks to identify optimal architectures for different tasks.

### Design Space Exploration

GraphGym provides a framework for sampling and evaluating various GNN architectures:

```mermaid
flowchart TD
    subgraph "Design Configuration"
        config["configs/design/design_v1.yaml"]
        grid["grids/design/round1.txt"]
        sample_alias["sample/dimensions.txt"]
    end
    
    subgraph "Sampling Process"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        sample_alias --> configs_gen
        configs_gen -- "Sample 96 configurations" --> sampled_configs["configs/design_v1_grid_round1/"]
    end
    
    subgraph "Execution & Analysis"
        sampled_configs --> parallel["parallel.sh"]
        parallel --> results["results/design_v1_grid_round1/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/design_v1_grid_round1/agg/"]
    end
```

The design experiments use a sampling mechanism to select a manageable subset of configurations from the full design space. This is controlled by:
- The sample alias file (`sample/dimensions.txt`) which defines the dimensions of the design space
- The sample number parameter (96) which determines how many configurations to sample

To run design experiments:

1. Navigate to the GraphGym root directory
2. Execute: `bash run/scripts/design/run_design_round1.sh`
3. The script will:
   - Sample 96 configurations from the design space
   - Run experiments in parallel (3 repeats)
   - Aggregate results in `results/design_v1_grid_round1/agg/`

Sources: [run/scripts/design/run_design_round1.sh:1-30]()

## Design Experiment Components

```mermaid
graph TD
    subgraph "Design Experiment Structure"
        config["configs/design/design_v1.yaml"]
        grid["grids/design/round1.txt"]
        
        subgraph "Design Dimensions"
            sample_file["sample/dimensions.txt"]
            dimensions[["Design Dimensions:\n- GNN Layer Types\n- Layer Connectivity\n- Message Passing Steps\n- Hidden Dimensions\n- Batch Normalization\n- Dropout Rate\n- Task Type"]]
            
            sample_file --- dimensions
        end
        
        config --> experiment["Design Space Exploration"]
        grid --> experiment
        dimensions --> experiment
        
        experiment --> results["Aggregated Results\n(Accuracy per Design Choice)"]
    end
```

Sources: [run/scripts/design/run_design_round1.sh:8-19]()

## OGB Experiments

Open Graph Benchmark (OGB) experiments demonstrate how to use GraphGym with standardized graph benchmark datasets. While we don't have specific file examples in the provided information, GraphGym supports OGB datasets through its data pipeline.

### Running OGB Experiments

To run experiments on OGB datasets:

1. Ensure OGB is installed: `pip install ogb`
2. Create a configuration file that specifies an OGB dataset
3. Use the standard GraphGym workflow to generate configurations and run experiments
4. Results can be compared against published leaderboard results on the OGB website

The OGB datasets are particularly useful for benchmarking GNN architectures and comparing against state-of-the-art methods. They include node classification, link prediction, and graph classification tasks.

## Experiment Configuration Table

The following table summarizes the key configuration parameters for the advanced examples:

| Experiment Type | Config File | Grid File | Repeats | Special Parameters |
|-----------------|-------------|-----------|---------|-------------------|
| IDGNN Edge      | configs/IDGNN/edge.yaml | grids/IDGNN/link.txt | 3 | - |
| IDGNN Path      | configs/IDGNN/edge.yaml | grids/IDGNN/path.txt | 3 | - |
| Design Round1   | configs/design/design_v1.yaml | grids/design/round1.txt | 3 | sample_alias=dimensions.txt, sample_num=96 |

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:5-9](), [run/scripts/IDGNN/run_idgnn_edge.sh:33-37](), [run/scripts/design/run_design_round1.sh:5-11]()

## Complete Experiment Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as Shell Script
    participant ConfigGen as configs_gen.py
    participant Parallel as parallel.sh
    participant Main as main.py
    participant Agg as agg_batch.py
    
    User->>Script: Execute experiment script
    Note over Script: run/scripts/IDGNN/run_idgnn_edge.sh or<br>run/scripts/design/run_design_round1.sh
    
    Script->>ConfigGen: Generate configurations
    Note over ConfigGen: Combines base config with grid search<br>and optional sampling
    
    ConfigGen-->>Script: Created configuration files
    
    Script->>Parallel: Run experiments in parallel
    
    loop For each configuration
        Parallel->>Main: Execute GraphGym main script
        Main-->>Parallel: Experiment completed
    end
    
    Script->>Parallel: Rerun failed experiments (2x)
    
    Script->>Agg: Aggregate results
    Agg-->>Script: Created aggregate statistics
    
    Script-->>User: Experiment completed
```

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:13-26](), [run/scripts/design/run_design_round1.sh:15-30]()

---

