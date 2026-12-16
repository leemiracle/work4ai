<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 11 Command-Line Interface · fetched 2026-11-24 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document covers the command-line tools provided by `disentanglement_lib`. These tools enable researchers to perform various tasks like downloading datasets, training models, evaluating representations, visualizing results, and reproducing experiments without writing custom code. For information about configuration using Gin, see [Configuration](#12).

## Overview

The `disentanglement_lib` provides a comprehensive set of command-line tools that implement the different steps of the disentanglement research workflow. All tools are prefixed with `dlib_` and are automatically installed when you install the library.

### Workflow Diagram

```mermaid
flowchart TD
    subgraph "Data Preparation"
        download["dlib_download_data"]
        visualize_dataset["dlib_visualize_dataset"]
    end

    subgraph "Model Training"
        train["dlib_train"]
        train_semi["dlib_train_semi_supervised"]
        train_weakly["dlib_train_weakly_supervised"]
    end

    subgraph "Representation Processing"
        postprocess["dlib_postprocess"]
    end

    subgraph "Evaluation"
        evaluate["dlib_evaluate"]
        udr["dlib_udr"]
        reason["dlib_reason"]
    end

    subgraph "Result Analysis"
        visualize_model["dlib_visualize_model"]
        aggregate["dlib_aggregate_results"]
    end

    subgraph "Research Reproduction"
        reproduce["dlib_reproduce"]
        reproduce_jmlr["dlib_reproduce_jmlr"]
        reproduce_semi["dlib_reproduce_semi_supervised"]
        reproduce_weakly["dlib_reproduce_weakly_supervised"]
    end

    subgraph "Utilities"
        tests["dlib_tests"]
    end

    download --> visualize_dataset
    download --> train
    download --> train_semi
    download --> train_weakly
    
    train --> postprocess
    train_semi --> postprocess
    train_weakly --> postprocess
    
    postprocess --> evaluate
    postprocess --> visualize_model
    postprocess --> udr
    postprocess --> reason
    
    evaluate --> aggregate
    udr --> aggregate
    reason --> aggregate
    
    reproduce -.-> train
    reproduce -.-> postprocess
    reproduce -.-> evaluate
    reproduce -.-> visualize_model
    
    reproduce_jmlr -.-> reproduce
    reproduce_semi -.-> train_semi
    reproduce_weakly -.-> train_weakly
```

Sources: [setup.py:32-49](). [README.md:58-112]().

## Tool Installation

All command-line tools are automatically installed when you install the library using pip:

```
pip install .[tf_gpu]  # For TensorFlow with GPU support
pip install .[tf]      # For TensorFlow without GPU support
```

You can verify the installation by running:

```
dlib_tests
```

Sources: [setup.py:32-49](). [README.md:43-52]().

## Data Tools

### dlib_download_data

Downloads the datasets required for training and evaluating disentanglement models.

**Usage:**
```
dlib_download_data
```

This command downloads all required data files (except for Shapes3D, which is not publicly released) to the current working directory. It's recommended to set the environment variable `DISENTANGLEMENT_LIB_DATA` to point to this directory.

### dlib_visualize_dataset

Generates visualizations for the downloaded datasets.

**Usage:**
```
dlib_visualize_dataset
```

This tool helps you understand the structure and content of the datasets by creating visualizations.

Sources: [README.md:54-68](). [README.md:136-137]().

## Training Tools

### dlib_train

Trains a disentanglement model using the unsupervised approach.

**Usage:**
```
dlib_train --gin_config=<path_to_gin_config> --model_dir=<output_directory>
```

**Arguments:**
- `--gin_config`: Path to the gin configuration file
- `--model_dir`: Directory where model checkpoints and results will be saved

### dlib_train_semi_supervised

Trains a semi-supervised disentanglement model.

**Usage:**
```
dlib_train_semi_supervised --gin_config=<path_to_gin_config> --model_dir=<output_directory> --num_labelled_samples=<num> --train_percentage=0.9 --labeller_fn="@perfect_labeller"
```

### dlib_train_weakly_supervised

Trains a weakly-supervised disentanglement model.

**Usage:**
```
dlib_train_weakly_supervised --gin_config=<path_to_gin_config> --model_dir=<output_directory>
```

Sources: [README.md:92-101](). [README.md:298-316](). [setup.py:32-49]().

## Model Architecture and CLI Relationship

```mermaid
graph TD
    subgraph "Command-Line Interface"
        train["dlib_train"]
        train_semi["dlib_train_semi_supervised"]
        train_weakly["dlib_train_weakly_supervised"]
    end

    subgraph "Model Architecture"
        BaseVAE["BaseVAE"]
        BaseVAE --> BetaVAE["BetaVAE"]
        BaseVAE --> FactorVAE["FactorVAE"]
        BaseVAE --> BetaTCVAE["BetaTCVAE"]
        BaseVAE --> DIPVAE["DIP-VAE"]
        BaseVAE --> AnnealedVAE["AnnealedVAE"]
    end

    train --> BaseVAE
    train_semi --> BaseVAE
    train_weakly --> BaseVAE

    subgraph "Configuration"
        gin["Gin Config Files"]
    end

    gin --> train
    gin --> train_semi
    gin --> train_weakly
```

Sources: [README.md:7-8](). [README.md:92-107]().

## Evaluation and Analysis Tools

### dlib_postprocess

Extracts a representation from a trained model and saves it as a TFHub module.

**Usage:**
```
dlib_postprocess --gin_config=<path_to_gin_config> --model_dir=<model_directory> --output_dir=<output_directory>
```

**Arguments:**
- `--gin_config`: Path to the gin configuration file
- `--model_dir`: Directory containing the trained model
- `--output_dir`: Directory where the representation function will be saved

### dlib_evaluate

Evaluates a representation function using disentanglement metrics.

**Usage:**
```
dlib_evaluate --gin_config=<path_to_gin_config> --model_dir=<representation_directory> --output_dir=<output_directory>
```

**Arguments:**
- `--gin_config`: Path to the gin configuration file
- `--model_dir`: Directory containing the representation function
- `--output_dir`: Directory where evaluation results will be saved

### dlib_udr

Computes Unsupervised Disentanglement Ranking (UDR) scores for trained models.

**Usage:**
```
dlib_udr --model_dirs=<model_directory1>,<model_directory2>,... --output_directory=<output_directory>
```

**Arguments:**
- `--model_dirs`: Comma-separated list of model directories
- `--output_directory`: Directory where UDR scores will be saved

### dlib_visualize_model

Visualizes a trained model and its representations.

**Usage:**
```
dlib_visualize_model --gin_config=<path_to_gin_config> --model_dir=<model_directory> --output_dir=<output_directory>
```

**Arguments:**
- `--gin_config`: Path to the gin configuration file
- `--model_dir`: Directory containing the trained model
- `--output_dir`: Directory where visualizations will be saved

### dlib_reason

Evaluates abstract reasoning capabilities of a representation.

**Usage:**
```
dlib_reason --gin_config=<path_to_gin_config> --input_dir=<representation_directory> --output_dir=<output_directory>
```

**Arguments:**
- `--gin_config`: Path to the gin configuration file
- `--input_dir`: Directory containing the representation function
- `--output_dir`: Directory where reasoning results will be saved

### dlib_aggregate_results

Aggregates results from multiple experiments.

**Usage:**
```
dlib_aggregate_results --output_path=<output_file.json> --result_file_pattern=<glob_pattern>
```

**Arguments:**
- `--output_path`: Path where the aggregated results will be saved
- `--result_file_pattern`: Glob pattern that matches result files to aggregate

Sources: [README.md:102-107](). [README.md:148-163](). [README.md:241-243](). [README.md:272-283](). [setup.py:32-49]().

## Evaluation Metrics and CLI Relationship

```mermaid
graph TD
    subgraph "Command-Line Interface"
        evaluate["dlib_evaluate"]
        udr["dlib_udr"]
        reason["dlib_reason"]
    end

    subgraph "Evaluation Metrics"
        Metrics["Disentanglement Metrics"]
        Metrics --> FactorVAE["Factor VAE Score"]
        Metrics --> DCI["DCI"]
        Metrics --> MIG["MIG"]
        Metrics --> SAP["SAP Score"]
        Metrics --> IRS["IRS"]
        Metrics --> BetaVAE["Beta VAE Score"]
        Metrics --> UDR["UDR Score"]
    end

    evaluate --> Metrics
    udr --> UDR
    reason --> Downstream["Abstract Reasoning Tasks"]

    subgraph "Results"
        json["JSON Results"]
        visualizations["Visualizations"]
    end

    Metrics --> json
    Metrics --> visualizations
```

Sources: [README.md:8-9](). [README.md:102-107](). [README.md:273-283]().

## Research and Reproduction Tools

### dlib_reproduce

Reproduces a complete experiment by running training, postprocessing, and evaluation.

**Usage:**
```
dlib_reproduce --model_num=<model_number>
dlib_reproduce --model_dir=<model_directory> --output_directory=<output_directory>
```

**Arguments:**
- `--model_num`: ID of the model to reproduce (0-12599)
- `--model_dir`: Directory containing an already trained model (alternative to --model_num)
- `--output_directory`: Directory where results will be saved
- `--only_print`: Optional flag to only print the configuration without running

### dlib_reproduce_jmlr

Reproduces experiments from the JMLR paper.

**Usage:**
```
dlib_reproduce_jmlr --model_num=<model_number>
```

### dlib_reproduce_semi_supervised

Reproduces semi-supervised disentanglement experiments.

**Usage:**
```
dlib_reproduce_semi_supervised --output_directory=<output> --gin_model_config_dir=<dir> --gin_model_config_name=<name> --gin_postprocess_config_glob=<postprocess_configs> --gin_evaluation_config_glob=<eval_configs> --gin_validation_config_glob=<val_configs> --pipeline_seed=<seed> --eval_seed=<seed> --supervised_seed=<seed> --num_labelled_samples=<num> --train_percentage=0.9 --labeller_fn="@perfect_labeller"
```

### dlib_reproduce_weakly_supervised

Reproduces weakly-supervised disentanglement experiments.

**Usage:**
```
dlib_reproduce_weakly_supervised --output_directory=<output> --gin_model_config_dir=<dir> --gin_model_config_name=<name> --gin_postprocess_config_glob=<postprocess_configs> --gin_evaluation_config_glob=<eval_configs> --pipeline_seed=<seed>
```

Sources: [README.md:70-90](). [README.md:286-296](). [README.md:298-316](). [setup.py:32-49]().

## Utility Tools

### dlib_tests

Runs the test suite to verify that the library is working correctly.

**Usage:**
```
dlib_tests
```

Sources: [README.md:47-52]().

## Result Storage Structure

The CLI tools store results in a consistent directory structure:

```mermaid
graph TD
    output["Output Directory"] --> results["results/"]
    output --> tfhub["tfhub/"]
    output --> tf_checkpoint["tf_checkpoint/"]
    output --> visualizations["visualizations/"]
    
    results --> gin["gin/"]
    results --> json["json/"]
    results --> aggregate["aggregate/"]
    
    gin --> "*.gin"["Gin Configs"]
    json --> "*.json"["JSON Configs & Results"]
    aggregate --> "evaluation.json"["Aggregated Results"]
    
    tfhub --> "saved_model.pb"["TFHub Module"]
    tf_checkpoint --> "model.ckpt"["TensorFlow Checkpoint"]
    visualizations --> "*.gif"["GIF Visualizations"]
    visualizations --> "*.png"["PNG Visualizations"]
```

Sources: [README.md:138-147]().

## Table of CLI Tools and Their Purpose

| Tool | Purpose | Main Arguments |
|------|---------|----------------|
| dlib_download_data | Downloads datasets | None |
| dlib_visualize_dataset | Visualizes datasets | None |
| dlib_train | Trains unsupervised model | --gin_config, --model_dir |
| dlib_train_semi_supervised | Trains semi-supervised model | --gin_config, --model_dir, --num_labelled_samples |
| dlib_train_weakly_supervised | Trains weakly-supervised model | --gin_config, --model_dir |
| dlib_postprocess | Extracts representations | --gin_config, --model_dir, --output_dir |
| dlib_evaluate | Evaluates representations | --gin_config, --model_dir, --output_dir |
| dlib_visualize_model | Visualizes trained model | --gin_config, --model_dir, --output_dir |
| dlib_udr | Computes UDR scores | --model_dirs, --output_directory |
| dlib_reason | Evaluates abstract reasoning | --gin_config, --input_dir, --output_dir |
| dlib_aggregate_results | Aggregates experiment results | --output_path, --result_file_pattern |
| dlib_reproduce | Reproduces full experiment | --model_num or --model_dir, --output_directory |
| dlib_reproduce_jmlr | Reproduces JMLR experiments | --model_num |
| dlib_reproduce_semi_supervised | Reproduces semi-supervised experiments | Multiple (see above) |
| dlib_reproduce_weakly_supervised | Reproduces weakly-supervised experiments | Multiple (see above) |
| dlib_tests | Runs test suite | None |

Sources: [setup.py:32-49](). [README.md:70-163]().

## Example Workflow

A typical workflow for disentanglement research using the CLI tools:

1. Download datasets:
   ```
   dlib_download_data
   ```

2. Visualize datasets:
   ```
   dlib_visualize_dataset
   ```

3. Train a model:
   ```
   dlib_train --gin_config=examples/model.gin --model_dir=models/beta_vae
   ```

4. Extract representations:
   ```
   dlib_postprocess --gin_config=examples/postprocess.gin --model_dir=models/beta_vae --output_dir=representations/beta_vae
   ```

5. Evaluate representations:
   ```
   dlib_evaluate --gin_config=examples/evaluate.gin --model_dir=representations/beta_vae --output_dir=evaluations/beta_vae
   ```

6. Visualize model:
   ```
   dlib_visualize_model --gin_config=examples/visualize.gin --model_dir=models/beta_vae --output_dir=visualizations/beta_vae
   ```

7. Aggregate results:
   ```
   dlib_aggregate_results --output_path=results.json --result_file_pattern="evaluations/*/results/aggregate/evaluation.json"
   ```

Alternatively, you can use `dlib_reproduce` to run the entire pipeline at once:
```
dlib_reproduce --model_num=42
```

Sources: [README.md:92-107]().

---

