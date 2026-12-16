<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 4 Architecture Overview · fetched 2026-11-24 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_tests](bin/dlib_tests)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the architecture of `disentanglement_lib`, a library for research on learning disentangled representations. It covers the main components, their interactions, and the overall workflow of the library. For information on specific implementations of models, see [Models](#6), for datasets see [Datasets](#5), and for evaluation metrics see [Evaluation](#8).

## High-Level Architecture

The `disentanglement_lib` architecture consists of several modular components that work together in a pipeline. The library is designed to support the entire experimental workflow for disentanglement research, from dataset handling to model training, evaluation, and visualization.

**High-Level Architecture Overview**

```mermaid
flowchart TD
    subgraph "DisentanglementLib"
        data["Data Module"]
        methods["Methods Module"]
        postproc["Postprocessing Module"]
        eval["Evaluation Module"]
        vis["Visualization Module"]
        utils["Utilities Module"]
        config["Configuration (Gin)"]
        
        data --> methods
        methods --> postproc
        postproc --> eval
        methods --> vis
        postproc --> vis
        eval --> vis
        config --> data
        config --> methods
        config --> postproc
        config --> eval
    end
```

Sources: [README.md:20-28]()

## Core Components

### Data Module

The data module provides interfaces to various ground truth datasets used for disentanglement research. The central class is `GroundTruthData`, which is an abstract class implemented by all datasets.

**Data Module Architecture**

```mermaid
classDiagram
    class "GroundTruthData" {
        +sample_factors(num_samples)
        +sample_observations_from_factors(factors)
        +sample(num_samples)
        +factor_names
        +observation_shape
        +num_factors
    }
    
    "GroundTruthData" <|-- "DSprites"
    "GroundTruthData" <|-- "ColorDSprites"
    "GroundTruthData" <|-- "NoisyDSprites"
    "GroundTruthData" <|-- "ScreamDSprites"
    "GroundTruthData" <|-- "SmallNORB"
    "GroundTruthData" <|-- "Cars3D"
    "GroundTruthData" <|-- "Shapes3D"
    "GroundTruthData" <|-- "MPI3D"
```

Sources: [README.md:198-200]()

### Methods Module

The methods module contains implementations of various disentanglement models. The core of this module is the `GaussianEncoderModel` class in the VAE implementation, which all model variants inherit from.

**Methods Module Architecture**

```mermaid
classDiagram
    class "GaussianEncoderModel" {
        +__init__(latent_dim, encoder_fn, decoder_fn, ...)
        +encode(input_tensor, is_training=False)
        +decode(latent_tensor, observation_shape, is_training=False)
        +reconstructions(data, is_training=False)
        +gaussian_encoder(data, is_training=False)
    }
    
    "GaussianEncoderModel" <|-- "BetaVAE"
    "GaussianEncoderModel" <|-- "FactorVAE"
    "GaussianEncoderModel" <|-- "BetaTCVAE"
    "GaussianEncoderModel" <|-- "DIPVAE"
    "GaussianEncoderModel" <|-- "AnnealedVAE"
    
    class "Architectures" {
        +encoder_architectures
        +decoder_architectures
    }
    
    class "Optimizers" {
        +vae_optimizer
        +discriminator_optimizer
    }
    
    "GaussianEncoderModel" --> "Architectures"
    "GaussianEncoderModel" --> "Optimizers"
```

Sources: [README.md:169-176](), [bin/dlib_tests:22-24]()

### Postprocessing Module

The postprocessing module extracts representations from trained models and saves them as TFHub modules.

**Postprocessing Module Flow**

```mermaid
flowchart LR
    model["Trained Model"] --> postprocess["postprocess.py"]
    postprocess --> methods["methods.py"]
    methods --> |"Mean of encoder"|mean["Mean Representation"]
    methods --> |"Sample from encoder"|sample["Sampled Representation"]
    mean --> tfhub["TFHub Module"]
    sample --> tfhub
```

Sources: [README.md:180-181](), [bin/dlib_tests:27]()

### Evaluation Module

The evaluation module computes various disentanglement metrics on the extracted representations. Each metric has its implementation in the `metrics` subdirectory.

**Evaluation Module Architecture**

```mermaid
flowchart TD
    representation["Representation Function"] --> evaluate["evaluate.py"]
    data["Ground Truth Data"] --> evaluate
    
    evaluate --> metrics["Metrics"]
    
    metrics --> betavae["beta_vae.py"]
    metrics --> factorvae["factor_vae.py"]
    metrics --> dci["dci.py"]
    metrics --> mig["mig.py"]
    metrics --> sap["sap_score.py"]
    metrics --> irs["irs.py"]
    metrics --> unsupervised["unsupervised_metrics.py"]
    metrics --> downstream["strong_downstream_task.py"]
    
    subgraph "Special Evaluations"
        udr["UDR"]
        abstr["Abstract Reasoning"]
        fairness["Fairness"]
    end
    
    evaluate --> "Special Evaluations"
```

Sources: [README.md:184-188](), [bin/dlib_tests:31-42]()

### Visualization Module

The visualization module provides tools to visualize datasets, trained models, and evaluation results.

**Visualization Module Components**

```mermaid
flowchart TD
    subgraph "Visualization"
        dataset["visualize_dataset.py"]
        model["visualize_model.py"]
        irs["irs_visualization.py"]
        dendrogram["dendrogram.py"]
        scores["visualize_scores.py"]
    end
    
    dataset --> |"Visualizes dataset samples"|images1["Dataset Images"]
    model --> |"Visualizes reconstructions & traversals"|images2["Model Visualizations"]
    model --> |"Creates animated GIFs"|gif["Animated GIFs"]
    irs --> |"Visualizes IRS metric"|irsVis["IRS Visualizations"]
    dendrogram --> |"Creates hierarchical clustering"|dendrogramVis["Dendrogram Visualizations"]
    scores --> |"Visualizes metric scores"|scoreVis["Score Visualizations"]
```

Sources: [README.md:203-205](), [bin/dlib_tests:43-54]()

## Workflow Pipeline

The typical workflow in `disentanglement_lib` involves several sequential steps, each corresponding to a command-line tool.

**Workflow Pipeline**

```mermaid
flowchart LR
    download["dlib_download_data"] --> dataViz["dlib_visualize_dataset"]
    
    subgraph "Training"
        train["dlib_train"]
        semiTrain["dlib_train_semi_supervised"]
        weakTrain["dlib_train_weakly_supervised"]
    end
    
    dataViz --> "Training"
    
    "Training" --> postproc["dlib_postprocess"]
    postproc --> evaluate["dlib_evaluate"]
    evaluate --> modelViz["dlib_visualize_model"]
    
    subgraph "Research Tools"
        reproduce["dlib_reproduce"]
        udr["dlib_udr"]
        aggregate["dlib_aggregate_results"]
        reason["dlib_reason"]
    end
    
    "Research Tools" -.-> "Training"
    "Research Tools" -.-> postproc
    "Research Tools" -.-> evaluate
```

Sources: [README.md:20-28](), [README.md:54-106]()

## Configuration System

The library uses Gin for configuration management, allowing users to define model hyperparameters, dataset choices, and evaluation settings without changing code.

**Configuration Hierarchy**

```mermaid
flowchart TD
    subgraph "Gin Configuration"
        config["Gin Config Files"]
        bindings["Command-line Bindings"]
    end
    
    config --> |"Configure"|data["Dataset Parameters"]
    config --> |"Configure"|model["Model Architecture"]
    config --> |"Configure"|train["Training Parameters"]
    config --> |"Configure"|postproc["Postprocessing Parameters"]
    config --> |"Configure"|eval["Evaluation Parameters"]
    
    bindings --> |"Override"|config
```

Sources: [README.md:92-107]()

## Results Storage and Management

The library provides a structured way to store and manage experimental results.

**Results Structure**

| Directory | Purpose |
| --- | --- |
| `results/gin/` | Operative Gin configuration for each step |
| `results/json/` | Configuration and results in JSON format |
| `results/aggregate/` | Aggregated JSON files with configs and results from all steps |
| `tf_checkpoint/` | TensorFlow checkpoints (training step only) |
| `tfhub/` | TFHub modules (model and representation functions) |
| `visualization/` | Generated visualizations |

Sources: [README.md:138-146]()

## Command-Line Interface

The library provides several command-line tools to interact with its components:

**Core Tools**
- `dlib_download_data`: Downloads datasets
- `dlib_train`: Trains a model
- `dlib_postprocess`: Postprocesses a trained model
- `dlib_evaluate`: Evaluates a representation
- `dlib_visualize_dataset`: Visualizes a dataset
- `dlib_visualize_model`: Visualizes a model

**Research Tools**
- `dlib_reproduce`: Reproduces an experiment from the original paper
- `dlib_aggregate_results`: Aggregates results from multiple experiments
- `dlib_udr`: Computes Unsupervised Disentanglement Ranking
- `dlib_reason`: Evaluates abstract reasoning capabilities
- `dlib_train_semi_supervised`: Trains a semi-supervised model
- `dlib_train_weakly_supervised`: Trains a weakly-supervised model

Sources: [README.md:54-106](), [README.md:230-242](), [README.md:286-316]()

## Code Organization

The repository is organized into modules that correspond to the different components of the library:

```mermaid
flowchart TD
    root["disentanglement_lib/"] --> bin["bin/"]
    root --> lib["disentanglement_lib/"]
    
    lib --> data["data/"]
    lib --> methods["methods/"]
    lib --> postproc["postprocessing/"]
    lib --> eval["evaluation/"]
    lib --> vis["visualize/"]
    lib --> utils["utils/"]
    lib --> config["config/"]
    
    methods --> shared["shared/"]
    methods --> unsup["unsupervised/"]
    methods --> semisup["semi_supervised/"]
    methods --> weak["weak/"]
    
    eval --> metrics["metrics/"]
    eval --> udr["udr/"]
    eval --> abstract["abstract_reasoning/"]
    
    data --> gt["ground_truth/"]
```

Sources: [README.md:164-205](), [bin/dlib_tests:21-54]()

## Component Interactions

To illustrate how components interact during a typical workflow, here's a detailed diagram focusing on data flow:

**Component Interactions**

```mermaid
sequenceDiagram
    participant User
    participant Config as Gin Config
    participant Data as GroundTruthData
    participant Model as GaussianEncoderModel
    participant Post as Postprocessing
    participant Eval as Evaluation
    participant Vis as Visualization
    
    User->>Config: Define parameters
    User->>Data: Download and load data
    Config->>Data: Configure dataset
    Data->>Vis: Visualize dataset
    
    User->>Model: Train model
    Config->>Model: Configure architecture & hyperparameters
    Data->>Model: Provide training data
    Model->>Model: Train using optimizer
    
    User->>Post: Extract representation
    Config->>Post: Configure representation method
    Model->>Post: Provide trained model
    Post->>Post: Extract mean/sampled representation
    
    User->>Eval: Evaluate representation
    Config->>Eval: Configure metrics
    Data->>Eval: Provide ground truth data
    Post->>Eval: Provide representation function
    Eval->>Eval: Compute metrics
    
    User->>Vis: Visualize results
    Model->>Vis: Provide model for visualization
    Post->>Vis: Provide representation for visualization
    Eval->>Vis: Provide metrics for visualization
```

Sources: [README.md:20-28](), [README.md:138-146]()

## Integration with TensorFlow and TFHub

The library uses TensorFlow for model implementation and TFHub for saving and loading models and representations:

**TensorFlow Integration**

```mermaid
flowchart LR
    subgraph "TensorFlow"
        tf["TensorFlow Core"]
        tfhub["TensorFlow Hub"]
    end
    
    modeltrain["Model Training"] --> tf
    tf --> modelcheckpoint["Checkpoint"]
    modelcheckpoint --> tfhub
    
    tfhub --> repfunc["Representation Function"]
    repfunc --> eval["Evaluation"]
    
    tfhub --> vis["Visualization"]
```

Sources: [README.md:17-18](), [README.md:23-24]()

---

