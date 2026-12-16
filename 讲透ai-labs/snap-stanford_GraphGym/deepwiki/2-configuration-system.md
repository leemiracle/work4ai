<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/GraphGym · page 2 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgym/config.py](graphgym/config.py)

</details>



The Configuration System in GraphGym is the central mechanism that controls all aspects of experiments. It provides a standardized way to configure, save, load, and validate settings for Graph Neural Network experiments. This document explains how the configuration system works, its structure, and how to use it effectively.

## Overview

GraphGym's configuration system is built on the YACS (Yet Another Configuration System) library and centers around a global configuration object that holds all experiment parameters. This design enables reproducible experiments where each experiment is fully described by a configuration file.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        yaml["YAML Files (.yaml)"] 
        cmd["Command Line Arguments"]
        defaults["Default Values"]
    end
    
    subgraph "Configuration Processing"
        parser["Configuration Parser"]
        validate["Validation & Post-processing"]
    end
    
    subgraph "Global Config"
        cfg["Global cfg Object"]
    end
    
    subgraph "Experiment Components"
        model["Model Builder"]
        dataset["Data Loader"]
        train["Training Pipeline"]
        optimizer["Optimizer Setup"]
        output["Output Directory"]
    end
    
    yaml --> parser
    cmd --> parser
    defaults --> cfg
    
    parser --> cfg
    cfg --> validate
    validate --> cfg
    
    cfg --> model
    cfg --> dataset
    cfg --> train
    cfg --> optimizer
    cfg --> output
```

Sources: [graphgym/config.py:9-18](), [graphgym/config.py:508-519]()

## Configuration Structure

The configuration is hierarchically organized into sections, each controlling a specific aspect of the experiment. Each section is represented as a CfgNode object with its own set of parameters.

```mermaid
classDiagram
    class CfgNode {
        +merge_from_file()
        +merge_from_list()
        +dump()
    }
    
    class cfg {
        +device: str
        +out_dir: str
        +seed: int
        +print: str
        +custom_metrics: list
    }
    
    class share {
        +dim_in: int
        +dim_out: int
        +num_splits: int
    }
    
    class dataset {
        +name: str
        +format: str
        +task: str
        +dir: str
        +transform: str
    }
    
    class train {
        +batch_size: int
        +eval_period: int
        +mode: str
    }
    
    class model {
        +type: str
        +loss_fun: str
        +graph_pooling: str
    }
    
    class gnn {
        +layers_pre_mp: int
        +layers_mp: int
        +layers_post_mp: int
        +dim_inner: int
        +layer_type: str
    }
    
    class optim {
        +optimizer: str
        +base_lr: float
        +max_epoch: int
    }
    
    CfgNode <|-- cfg
    cfg *-- share
    cfg *-- dataset
    cfg *-- train
    cfg *-- model
    cfg *-- gnn
    cfg *-- optim
```

Sources: [graphgym/config.py:31-461]()

### Key Configuration Sections

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| Basic Options | Core settings | `device`, `out_dir`, `seed`, `print` |
| `cfg.share` | Shared variables | `dim_in`, `dim_out` (set automatically) |
| `cfg.dataset` | Dataset configuration | `name`, `format`, `task`, `dir` |
| `cfg.train` | Training settings | `batch_size`, `eval_period`, `mode` |
| `cfg.val` | Validation settings | `sampler`, `node_per_graph` |
| `cfg.model` | Model settings | `type`, `loss_fun`, `graph_pooling` |
| `cfg.gnn` | GNN architecture | `layers_mp`, `dim_inner`, `layer_type` |
| `cfg.optim` | Optimization settings | `optimizer`, `base_lr`, `max_epoch` |
| `cfg.bn` | Batch normalization | `eps`, `mom` |
| `cfg.mem` | Memory options | `inplace` |

Sources: [graphgym/config.py:31-461]()

## Working with Configurations

### Default Configuration

GraphGym provides default values for all configuration parameters through the `set_cfg` function. These defaults are applied when initializing the global configuration object.

Sources: [graphgym/config.py:18-464](), [graphgym/config.py:606-607]()

### Loading Configuration Files

Configuration files are written in YAML format and loaded using the `load_cfg` function:

```mermaid
flowchart LR
    yaml["YAML File (.yaml)"]
    args["Command Line Arguments"]
    load["load_cfg()"]
    cfg["Global cfg Object"]
    assert["assert_cfg()"]
    
    yaml --> load
    args --> load
    load --> cfg
    cfg --> assert
    assert --> cfg
```

Sources: [graphgym/config.py:508-519]()

#### Example YAML Configuration

YAML configuration files specify the parameters for an experiment. Parameters not specified in the YAML file use their default values from `set_cfg()`.

Sources: [graphgym/config.py:17-24](), [README.md:148-149]()

### Saving Configurations

Configurations are automatically saved to the output directory using `dump_cfg`. This ensures reproducibility by storing the exact configuration used for an experiment.

Sources: [graphgym/config.py:493-506]()

### Configuration Validation

The `assert_cfg` function performs validation and post-processing on configurations, ensuring they are consistent and appropriate for the specified task. For example:

- For classification tasks, it ensures the appropriate loss function is used
- For regression tasks, it sets the correct loss function
- For graph-level tasks, it sets `transductive` to False

Sources: [graphgym/config.py:467-491]()

## Directory Structure for Experiments

The configuration system manages output directories for experiments based on the configuration name and random seed:

```mermaid
flowchart TD
    subgraph "Output Directory Structure"
        out_dir["out_dir (Base Directory)"]
        config_dir["config_name (Experiment Directory)"]
        seed_dirs["seed_1, seed_2, ... (Run Directories)"]
        agg["agg (Aggregated Results)"]
        
        out_dir --> config_dir
        config_dir --> seed_dirs
        config_dir --> agg
        
        seed_dirs --> train["train (Training Results)"]
        seed_dirs --> val["val (Validation Results)"]
        seed_dirs --> test["test (Test Results)"]
        
        agg --> agg_train["train (Aggregated Training)"]
        agg --> agg_val["val (Aggregated Validation)"]
        agg --> agg_test["test (Aggregated Test)"]
    end
```

Sources: [graphgym/config.py:542-575](), [README.md:218-225]()

## Batch Experiment Configuration

GraphGym supports running batches of experiments with grid searches over configuration parameters:

```mermaid
flowchart TD
    subgraph "Batch Experiment Configuration"
        base_config["Base Config (.yaml)"]
        grid_file["Grid Search File (.txt)"]
        config_gen["configs_gen.py"]
        
        base_config --> config_gen
        grid_file --> config_gen
        
        config_gen --> generated["Generated Config Files"]
        generated --> parallel["parallel.sh (Executor)"]
        
        parallel --> exp1["Experiment 1"]
        parallel --> exp2["Experiment 2"]
        parallel --> expN["Experiment N"]
    end
```

Sources: [README.md:155-162](), [README.md:242-262]()

## Configuration Extensions

The configuration system is extensible, allowing custom modules to register their own configuration parameters:

```mermaid
flowchart LR
    subgraph "Configuration Registration"
        contrib["graphgym/contrib/config/"]
        register["register.config_dict"]
        cfg["Global cfg Object"]
        
        contrib -- "register_config()" --> register
        register -- "Apply registered configs" --> cfg
    end
```

Sources: [graphgym/config.py:462-464](), [graphgym/config.py:609-614](), [README.md:312-314]()

## Configuration Decorator

GraphGym provides a handy `from_config` decorator that automatically injects configuration values into function arguments:

```mermaid
flowchart LR
    subgraph "from_config Decorator"
        func["Function or Class"]
        decorator["@from_config"]
        cfg["Configuration"]
        params["Function Parameters"]
        
        decorator --> func
        cfg --> params
        params --> func
    end
```

Sources: [graphgym/config.py:578-602]()

## Conclusion

The Configuration System is at the heart of GraphGym, enabling reproducible research by fully specifying experiments through configuration files. This system makes it easy to:

1. Create standardized experiments with clear parameter definitions
2. Run large-scale grid searches over the design space of GNNs
3. Ensure experiment reproducibility by saving and loading configurations
4. Extend with custom parameters for new modules

For information about how to use the configuration system to define experiments, see [Basic Usage](#1.2).

---

