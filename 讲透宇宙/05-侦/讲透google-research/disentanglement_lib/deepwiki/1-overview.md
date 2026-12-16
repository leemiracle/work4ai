<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the disentanglement_lib repository, a comprehensive framework for research on learning disentangled representations. It covers the library's purpose, key features, architecture, and basic usage information.

## Purpose

disentanglement_lib is an open-source library designed for research on learning disentangled representations. Created by Olivier Bachem and Francesco Locatello at Google Brain Zurich, it provides standardized implementations of various models, metrics, and datasets for disentanglement research. The library enables reproducible experiments and fair comparisons between different approaches.

The library was originally developed for the large-scale empirical study "Challenging Common Assumptions in the Unsupervised Learning of Disentangled Representations" which received the Best Paper Award at ICML 2019.

For details about installation, see [Installation and Setup](#2).

Sources: [README.md:1-18]()

## Key Features

disentanglement_lib supports a variety of components:

| Category | Supported Options |
|----------|-------------------|
| **Models** | BetaVAE, FactorVAE, BetaTCVAE, DIP-VAE |
| **Metrics** | BetaVAE score, FactorVAE score, Mutual Information Gap (MIG), SAP score, DCI, MCE, IRS, UDR |
| **Datasets** | dSprites, Color/Noisy/Scream-dSprites, SmallNORB, Cars3D, Shapes3D, MPI3D |

The library also includes 10,800 pretrained disentanglement models to facilitate further research and benchmarking.

Sources: [README.md:4-10]()

## Library Architecture

The disentanglement_lib framework consists of several interconnected components organized in a modular structure:

### Library Components and Code Structure

```mermaid
graph TD
    A["disentanglement_lib"] --> B["Data\n(data/)"]
    A --> C["Methods\n(methods/)"]
    A --> D["Evaluation\n(evaluation/)"]
    A --> E["Visualization\n(visualize/)"]
    A --> F["Postprocessing\n(postprocess/)"]
    A --> G["Configuration\n(config/)"]
    
    B --> B1["GroundTruthData\n(ground_truth/named_data.py)"]
    B1 --> B1a["DSpritesData"]
    B1 --> B1b["MPI3D"]
    B1 --> B1c["Other Datasets"]
    
    C --> C1["unsupervised/train.py"]
    C --> C2["semi_supervised/train.py"]
    C --> C3["weakly_supervised/train.py"]
    C1 --> C1a["unsupervised/vae.py"]
    C1a --> C1a1["BetaVAE"]
    C1a --> C1a2["FactorVAE"]
    C1a --> C1a3["BetaTCVAE"]
    C1a --> C1a4["DIPVAE"]
    
    D --> D1["evaluate.py"]
    D1 --> D1a["metrics/factor_vae.py"]
    D1 --> D1b["metrics/dci.py"]
    D1 --> D1c["metrics/mig.py"]
    D1 --> D1d["metrics/sap_score.py"]
    D1 --> D1e["metrics/irs.py"]
    
    F --> F1["postprocess.py"]
    F1 --> F2["methods.py"]
    
    E --> E1["visualize_model.py"]
    E --> E2["visualize_dataset.py"]
```

Sources: [README.md:166-205]()

## Workflow and Processing Pipeline

The library operates through a sequential workflow:

```mermaid
flowchart TD
    subgraph CLI["Command-Line Tools (bin/)"]
        download["dlib_download_data"]
        train["dlib_train"]
        postproc["dlib_postprocess"]
        evaluate["dlib_evaluate"]
        visualize["dlib_visualize_model"]
        reproduce["dlib_reproduce"]
        aggregate["dlib_aggregate_results"]
        tests["dlib_tests"]
    end
    
    subgraph Workflow["Processing Pipeline"]
        dataLoad["GroundTruthData\nground_truth/named_data.py"]
        modelTrain["GaussianEncoderModel\nmethods/unsupervised/vae.py"]
        representation["RepresentationExtractor\npostprocess/methods.py"]
        metricEval["compute_metrics\nevaluation/evaluate.py"]
        
        dataLoad --> modelTrain
        modelTrain --> representation
        representation --> metricEval
    end
    
    subgraph Results["Results Management"]
        checkpoint["Tensorflow Checkpoint\ntf_checkpoint/"]
        tfhub["TFHub Module\ntfhub/"]
        jsonResults["JSON Results\nresults/json/"]
        aggregated["Aggregated Results\nresults/aggregate/"]
    end
    
    download --> dataLoad
    train --> modelTrain
    modelTrain --> checkpoint
    modelTrain --> tfhub
    postproc --> representation
    evaluate --> metricEval
    metricEval --> jsonResults
    aggregate --> aggregated
    
    reproduce -.-> train
    reproduce -.-> postproc
    reproduce -.-> evaluate
    reproduce -.-> visualize
```

This workflow consists of four main steps:

1. **Model Training**: Trains a TensorFlow model and saves it as a TFHub module
2. **Postprocessing**: Extracts representations from the trained model
3. **Evaluation**: Computes disentanglement metrics on the extracted representations
4. **Visualization**: Creates visualizations of the trained model and its outputs

All configuration details and experimental results are saved and propagated along these steps.

Sources: [README.md:20-29](), [README.md:138-147]()

## Data Flow During Model Training and Evaluation

The following diagram illustrates the data flow during model training and evaluation:

```mermaid
flowchart LR
    subgraph data["Data Processing"]
        gtData["GroundTruthData"]
        dataset["tf.data.Dataset"]
        features["Features"]
        
        gtData --> dataset
        dataset --> features
    end
    
    subgraph training["Model Training"]
        encoder["GaussianEncoder"]
        decoder["Decoder"]
        regularizer["Regularizer"]
        loss["Loss Function"]
        optimizer["Optimizer"]
        
        features --> encoder
        encoder --> latent["Latent Variables"]
        latent --> decoder
        decoder --> recon["Reconstructions"]
        latent --> regularizer
        recon --> loss
        features --> loss
        regularizer --> loss
        loss --> optimizer
    end
    
    subgraph representation["Representation Extraction"]
        repFunc["Representation Function"]
        latent --> repFunc
    end
    
    subgraph evaluation["Evaluation"]
        metrics["Metrics Computation"]
        repFunc --> metrics
        gtData --> metrics
        metrics --> scores["Disentanglement Scores"]
    end
    
    training --> checkpoint["TF Checkpoint"]
    checkpoint --> representation
    representation --> tfhub["TFHub Module"]
    tfhub --> evaluation
```

Sources: [README.md:166-181]()

## Command-Line Tools

disentanglement_lib provides several command-line tools to streamline research:

| Command-line Tool | Purpose |
|-------------------|---------|
| `dlib_download_data` | Downloads datasets required for training models |
| `dlib_train` | Trains a model with specified configuration |
| `dlib_postprocess` | Extracts representations from a trained model |
| `dlib_evaluate` | Evaluates a representation using disentanglement metrics |
| `dlib_visualize_model` | Creates visualizations of a trained model |
| `dlib_visualize_dataset` | Creates visualizations of datasets |
| `dlib_reproduce` | Reproduces a full experiment (training, postprocessing, evaluation) |
| `dlib_aggregate_results` | Aggregates results from multiple experiments |
| `dlib_tests` | Runs the test suite to verify installation |
| `dlib_udr` | Computes UDR scores for model selection |
| `dlib_reason` | Trains and evaluates abstract reasoning models |

Sources: [README.md:32-52](), [README.md:92-107](), [README.md:266-283](), [README.md:228-243]()

## Basic Usage

### Installation

To install disentanglement_lib:

1. Clone the repository: `git clone https://github.com/google-research/disentanglement_lib.git`
2. Navigate to the repository: `cd disentanglement_lib`
3. Install the package: `pip install .[tf_gpu]` (or `pip install .[tf]` for TensorFlow without GPU support)
4. Verify installation: `dlib_tests`

Sources: [README.md:36-52]()

### Downloading Datasets

To download the required datasets:

1. Navigate to your preferred data directory
2. Run: `dlib_download_data`
3. Set the environment variable: `export DISENTANGLEMENT_LIB_DATA=<path to the data directory>`

Sources: [README.md:54-68]()

### Running an Experiment

To train and evaluate a model:

1. Create or modify a configuration file (see examples in the repo)
2. Train the model: `dlib_train --gin_config=<config_file> --model_dir=<output_dir>`
3. Postprocess the model: `dlib_postprocess --gin_config=<config_file> --model_dir=<model_dir> --output_dir=<output_dir>`
4. Evaluate the representation: `dlib_evaluate --gin_config=<config_file> --model_dir=<postprocess_dir> --output_dir=<output_dir>`
5. Visualize the model: `dlib_visualize_model --gin_config=<config_file> --model_dir=<model_dir> --output_dir=<output_dir>`

Alternatively, use `dlib_reproduce` to run all steps at once with a predefined configuration.

Sources: [README.md:70-107]()

## Results Management

All experimental results are systematically stored throughout the pipeline:

- **Model checkpoints**: Stored in `tf_checkpoint/` directory
- **TFHub modules**: Trained models and representations saved in `tfhub/` directory
- **JSON results**: Configuration settings and results stored in `results/json/`
- **Aggregated results**: Combined results from all steps in `results/aggregate/`

These results can be aggregated across multiple experiments using `dlib_aggregate_results` and analyzed with standard data analysis tools like Pandas.

Sources: [README.md:138-163]()

For specific functionality like Unsupervised Disentanglement Ranking (UDR), abstract reasoning, fairness experiments, and semi/weakly-supervised learning, see the [Advanced Topics](#10) section.

---

