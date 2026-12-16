# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing disentanglement_lib and setting up your environment to use the library. For information about using the library after installation, see [Core Concepts](#3) and [Command-Line Interface](#11).

## System Requirements

disentanglement_lib is designed to run on Linux systems with Python 3. While it may work on other platforms, the official support is for Linux environments such as Google Cloud Deep Learning VMs.

```mermaid
flowchart TD
    subgraph "System Requirements"
        OS["Linux OS"]
        PY["Python 3.x"]
        GPU["GPU (Optional)"]
    end
    
    OS --> INSTALL["Installation"]
    PY --> INSTALL
    GPU --> TFGPU["TensorFlow GPU"]
    TFGPU -.-> INSTALL
```

Sources: [README.md:17-18]()

## Installation Process

### Installing from GitHub

You can install disentanglement_lib directly from GitHub using pip:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/disentanglement_lib.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd disentanglement_lib
   ```

3. Install the package using pip:
   - For TensorFlow with GPU support:
     ```bash
     pip install .[tf_gpu]
     ```
   - For TensorFlow without GPU support:
     ```bash
     pip install .[tf]
     ```

```mermaid
flowchart TD
    subgraph "Installation Steps"
        CLONE["git clone repository"]
        CD["cd disentanglement_lib"]
        INSTALL["pip install .[tf_gpu/tf]"]
    end
    
    CLONE --> CD --> INSTALL
    INSTALL --> TEST["dlib_tests"]
```

Sources: [README.md:34-52](), [setup.py:50-70]()

### Dependencies

disentanglement_lib depends on the following packages, which are automatically installed when you install the library:

| Category | Packages |
|----------|----------|
| Core Libraries | future, gin-config, numpy, pandas, scipy, six |
| TensorFlow | tensorflow/tensorflow-gpu (v1.14), tensorflow_hub (≥0.2), tensorflow_probability (v0.7) |
| Data Processing | scikit-learn, imageio, pillow (≥5.0.0) |
| Visualization | matplotlib (≥1.5.2), seaborn |
| Utilities | simplejson |

```mermaid
flowchart TD
    subgraph "Dependencies Structure"
        CORE["Core Dependencies"]
        TF["TensorFlow Ecosystem"]
        VIZ["Visualization Tools"]
        DATA["Data Processing"]
    end
    
    CORE --> disentanglement_lib["disentanglement_lib"]
    TF --> disentanglement_lib
    VIZ --> disentanglement_lib
    DATA --> disentanglement_lib
    
    CORE --> GIN["gin-config"]
    CORE --> NP["numpy/pandas/scipy"]
    
    TF --> TFMain["tensorflow==1.14"]
    TF --> TFGPU["tensorflow-gpu==1.14"]
    TF --> TFHUB["tensorflow_hub>=0.2"]
    TF --> TFP["tensorflow_probability==0.7"]
    
    VIZ --> MPL["matplotlib>=1.5.2"]
    VIZ --> SNB["seaborn"]
    
    DATA --> SKL["scikit-learn"]
    DATA --> IMG["imageio"]
    DATA --> PIL["pillow>=5.0.0"]
```

Sources: [setup.py:50-70]()

### Verifying Installation

After installation, you can verify that everything works by running the test suite:

```bash
dlib_tests
```

This command will run all the tests included in the package to ensure that disentanglement_lib is properly installed and functioning.

Sources: [README.md:47-52]()

## Downloading Datasets

disentanglement_lib requires several datasets for training and evaluation. To download these datasets:

1. Navigate to the directory where you want to store the datasets:
   ```bash
   cd /path/to/data/directory
   ```

2. Download the data using the provided command-line tool:
   ```bash
   dlib_download_data
   ```

This will download all the required datasets (except for Shapes3D, which is not publicly released) to your current working directory.

```mermaid
flowchart TD
    subgraph "Datasets"
        DOWNLOAD["dlib_download_data"]
        DSPRITES["dSprites"]
        COLOR["Color-dSprites"]
        NOISY["Noisy-dSprites"]
        SCREAM["Scream-dSprites"]
        SMALLNORB["SmallNORB"]
        CARS3D["Cars3D"]
        MPI3D["MPI3D Toy"]
    end
    
    DOWNLOAD --> DSPRITES
    DOWNLOAD --> COLOR
    DOWNLOAD --> NOISY
    DOWNLOAD --> SCREAM
    DOWNLOAD --> SMALLNORB
    DOWNLOAD --> CARS3D
    DOWNLOAD --> MPI3D
    
    subgraph "Not Included"
        SHAPES3D["Shapes3D (not public)"]
    end
```

Sources: [README.md:54-68](), [README.md:214-218]()

## Setting Environment Variables

For convenience, it's recommended to set the environment variable `DISENTANGLEMENT_LIB_DATA` to point to your data directory:

1. Add the following line to your `.bashrc` file:
   ```bash
   export DISENTANGLEMENT_LIB_DATA=/path/to/your/data/directory
   ```

2. Reload your `.bashrc` file:
   ```bash
   source ~/.bashrc
   ```

If you don't set this environment variable, disentanglement_lib will look for the data in your current working directory.

```mermaid
flowchart LR
    subgraph "Environment Setup"
        ENV["DISENTANGLEMENT_LIB_DATA"]
        BASHRC[".bashrc file"]
        DATA["Data Directory"]
    end
    
    BASHRC -- "export" --> ENV
    ENV -- "points to" --> DATA
    
    subgraph "Library Components"
        LIB["disentanglement_lib"]
    end
    
    LIB -- "reads from" --> ENV
    ENV -- "fallback" --> CWD["Current Working Directory"]
```

Sources: [README.md:65-68]()

## Command-Line Tools

After installation, disentanglement_lib provides several command-line tools that you can use for various tasks. These tools are automatically added to your PATH during installation:

| Tool | Description |
|------|-------------|
| `dlib_download_data` | Downloads datasets |
| `dlib_tests` | Runs test suite |
| `dlib_train` | Trains disentanglement models |
| `dlib_postprocess` | Post-processes trained models |
| `dlib_evaluate` | Evaluates disentangled representations |
| `dlib_visualize_dataset` | Visualizes datasets |
| `dlib_visualize_model` | Visualizes trained models |
| `dlib_reproduce` | Reproduces experiments from papers |
| `dlib_aggregate_results` | Aggregates experimental results |
| `dlib_udr` | Runs Unsupervised Disentanglement Ranking |
| `dlib_train_semi_supervised` | Trains semi-supervised models |
| `dlib_train_weakly_supervised` | Trains weakly-supervised models |
| `dlib_reproduce_semi_supervised` | Reproduces semi-supervised experiments |
| `dlib_reproduce_weakly_supervised` | Reproduces weakly-supervised experiments |

```mermaid
flowchart LR
    subgraph "Command-Line Tools Architecture"
        SETUP["Installation"]
        SCRIPTS["bin/ directory"]
        PATH["System PATH"]
    end
    
    SETUP -- "installs" --> SCRIPTS
    SCRIPTS -- "added to" --> PATH
    
    subgraph "Available Commands"
        DATA["dlib_download_data"]
        TEST["dlib_tests"]
        TRAIN["dlib_train"]
        POST["dlib_postprocess"]
        EVAL["dlib_evaluate"]
        VIZ["dlib_visualize_*"]
        REP["dlib_reproduce*"]
        AGG["dlib_aggregate_results"]
        UDR["dlib_udr"]
    end
    
    PATH -- "provides access to" --> DATA
    PATH -- "provides access to" --> TEST
    PATH -- "provides access to" --> TRAIN
    PATH -- "provides access to" --> POST
    PATH -- "provides access to" --> EVAL
    PATH -- "provides access to" --> VIZ
    PATH -- "provides access to" --> REP
    PATH -- "provides access to" --> AGG
    PATH -- "provides access to" --> UDR
```

Sources: [setup.py:31-49]()

## Troubleshooting

### TensorFlow Version Compatibility

disentanglement_lib requires TensorFlow 1.14 and is not currently compatible with TensorFlow 2.x. Make sure you're installing the correct version as specified in the requirements.

### GPU Requirements

If you're using the GPU version (`pip install .[tf_gpu]`), ensure that:
- You have a compatible NVIDIA GPU
- You have installed the appropriate NVIDIA drivers
- You have installed CUDA and cuDNN compatible with TensorFlow 1.14

### Data Directory Issues

If the library can't find your datasets, check that:
1. You ran `dlib_download_data` successfully
2. Your `DISENTANGLEMENT_LIB_DATA` environment variable is correctly set
3. The data files exist in the expected directory

If you continue to experience issues with the installation or setup, consider checking the GitHub repository for known issues or creating a new issue.

Sources: [README.md:17-18](), [README.md:65-68](), [setup.py:67-70]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page explains the fundamental concepts of disentanglement and the terminology used throughout the disentanglement_lib library. It aims to provide the theoretical foundation and technical overview necessary to understand how the library implements disentanglement learning. For information about the library's architecture and components, see [Architecture Overview](#4).

## What is Disentanglement?

Disentanglement refers to the process of learning representations where individual latent units are sensitive to changes in single generative factors while being relatively invariant to changes in other factors. In other words, a disentangled representation separates the underlying factors of variation in the data.

**Disentanglement Example**

```mermaid
flowchart LR
    subgraph "Data Space"
        img["Images of objects"]
    end
    
    subgraph "Entangled Representation"
        z1["z1"]
        z2["z2"]
        z3["z3"]
    end
    
    subgraph "Disentangled Representation"
        d1["z1 (shape)"]
        d2["z2 (position)"]
        d3["z3 (color)"]
    end
    
    img --> z1
    img --> z2
    img --> z3
    
    img --> d1
    img --> d2
    img --> d3
    
    style z1 fill:white
    style z2 fill:white
    style z3 fill:white
    style d1 fill:white
    style d2 fill:white
    style d3 fill:white
```

In the entangled representation, each latent variable may encode a mixture of factors (e.g., shape, color, position). In the disentangled representation, each latent variable exclusively represents a single factor of variation.

Sources: [README.md:4-15]()

## Variational Autoencoders (VAEs)

Variational Autoencoders form the backbone of most disentanglement methods in this library. VAEs are generative models that learn to encode data into a latent distribution and then decode samples from this distribution back to the data space.

**VAE Architecture in disentanglement_lib**

```mermaid
flowchart LR
    subgraph "BaseVAE"
        direction TB
        input["Input Data"] --> encoder["Gaussian Encoder"]
        encoder --> z_mean["z_mean"]
        encoder --> z_logvar["z_logvar"]
        z_mean & z_logvar --> sampling["Sampling"]
        sampling --> z["z (Latent Code)"]
        z --> decoder["Decoder"]
        decoder --> output["Reconstructed Data"]
        
        input & output --> recon_loss["Reconstruction Loss"]
        z_mean & z_logvar --> kl_loss["KL Loss"]
        recon_loss & kl_loss --> total_loss["Total Loss"]
    end
    
    style input fill:white
    style encoder fill:white
    style z_mean fill:white
    style z_logvar fill:white
    style sampling fill:white
    style z fill:white
    style decoder fill:white
    style output fill:white
    style recon_loss fill:white
    style kl_loss fill:white
    style total_loss fill:white
```

In the library, the `BaseVAE` class ([disentanglement_lib/methods/unsupervised/vae.py:36-100]()) implements this architecture with:
- An encoder that produces mean and log variance of a Gaussian distribution
- A sampling operation to draw samples from this distribution
- A decoder that reconstructs the input from the latent code
- Loss functions that balance reconstruction quality with desired properties of the latent space

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-100]()

## Disentanglement Models

The library implements several VAE variants that encourage disentanglement through different regularization strategies. All models inherit from the base `BaseVAE` class but modify the regularization term.

**Model Hierarchy**

```mermaid
classDiagram
    BaseVAE <|-- BetaVAE
    BaseVAE <|-- FactorVAE
    BaseVAE <|-- BetaTCVAE
    BaseVAE <|-- DIPVAE
    BaseVAE <|-- AnnealedVAE
    
    class BaseVAE {
        +gaussian_encoder()
        +sample_from_latent_distribution()
        +decode()
        +regularizer()
        +model_fn()
    }
    
    class BetaVAE {
        +beta
        +regularizer()
    }
    
    class FactorVAE {
        +gamma
        +model_fn()
    }
    
    class BetaTCVAE {
        +beta
        +regularizer()
    }
    
    class DIPVAE {
        +lambda_od
        +lambda_d_factor
        +dip_type
        +regularizer()
    }
    
    class AnnealedVAE {
        +gamma
        +c_max
        +iteration_threshold
        +regularizer()
    }
```

### Key Disentanglement Models

1. **Beta-VAE**: Enhances disentanglement by applying a stronger constraint (β > 1) on the KL divergence term.
   ```
   Loss = Reconstruction Loss + β * KL Loss
   ```

2. **Factor-VAE**: Encourages factorial representation by penalizing the total correlation in the latent code using a discriminator.
   ```
   Loss = Reconstruction Loss + KL Loss + γ * TC Loss
   ```

3. **Beta-TC-VAE**: Isolates and penalizes the total correlation term from the KL divergence.
   ```
   Loss = Reconstruction Loss + KL Loss + (β - 1) * TC Loss
   ```

4. **DIP-VAE**: Promotes disentanglement by regularizing the covariance matrix of the encoder outputs.
   ```
   Loss = Reconstruction Loss + KL Loss + Covariance Regularizer
   ```

5. **Annealed-VAE**: Gradually increases the capacity of the bottleneck during training.
   ```
   Loss = Reconstruction Loss + γ * |KL Loss - C|
   ```
   where C is annealed from 0 to a maximum value.

Each model implements a specific approach to encourage disentanglement in the learned representations.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-439]()

## Evaluation Metrics

Evaluating disentanglement requires specialized metrics that assess different qualities of the learned representations. The library implements several metrics:

| Metric | Description | Key Properties Measured |
|--------|-------------|------------------------|
| BetaVAE Score | Measures disentanglement using a linear classifier | Linear separability |
| FactorVAE Score | Similar to BetaVAE score but with a different classifier approach | Axis-alignment |
| Mutual Information Gap (MIG) | Measures the gap in mutual information between the top two latent variables | Informativeness, uniqueness |
| SAP Score | Separated Attribute Predictability | Predictability, separability |
| DCI | Disentanglement, Completeness, and Informativeness | Multiple aspects of representation quality |
| Interventional Robustness Score (IRS) | Measures robustness to interventions on factors | Causal relationship |

These metrics typically require ground truth factors of variation to evaluate how well the learned representation captures these factors.

## Ground Truth Data

Disentanglement research relies heavily on datasets with known factors of variation. These serve as benchmarks for evaluating disentanglement methods.

**Ground Truth Data Structure**

```mermaid
flowchart TD
    subgraph "GroundTruthData Interface"
        direction TB
        factors["Ground Truth Factors"] --> images["Observed Images"]
        dataset["Dataset Implementation"] --> sample_factors["sample_factors()"]
        sample_factors --> sample_observations["sample_observations(factors)"]
        factors_num["num_factors"]
        values_per_factor["factors_num_values"]
        factor_bases["factor_bases"]
    end
    
    subgraph "Implementations"
        dsprites["DSprites"] --> gti["GroundTruthData"]
        colorDS["ColorDSprites"] --> gti
        noisyDS["NoisyDSprites"] --> gti
        screamDS["ScreamDSprites"] --> gti
        shapes3d["Shapes3D"] --> gti
        smallnorb["SmallNORB"] --> gti
        cars3d["Cars3D"] --> gti
        mpi3d["MPI3D"] --> gti
    end
    
    style gti fill:white
    style dsprites fill:white
    style colorDS fill:white
    style noisyDS fill:white
    style screamDS fill:white
    style shapes3d fill:white
    style smallnorb fill:white
    style cars3d fill:white
    style mpi3d fill:white
    style factors fill:white
    style images fill:white
    style dataset fill:white
    style sample_factors fill:white
    style sample_observations fill:white
    style factors_num fill:white
    style values_per_factor fill:white
    style factor_bases fill:white
```

The library provides several datasets with known factors of variation:

1. **dSprites and Variants**: 2D shapes with factors like position, scale, orientation, and shape
   - **Color-dSprites**: Adds color as a factor
   - **Noisy-dSprites**: Adds noise to the observations
   - **Scream-dSprites**: Adds the Scream painting as background

2. **3D Datasets**:
   - **Shapes3D**: 3D shapes with factors like floor/wall/object colors, object shape, scale, and orientation
   - **SmallNORB**: Objects with factors like category, instance, elevation, azimuth, and lighting
   - **Cars3D**: Car renderings with factors like model, elevation, and azimuth
   - **MPI3D**: Real and rendered objects with 7 factors of variation (color, shape, size, camera height, etc.)

These datasets provide a controlled environment to study disentanglement methods, as the ground truth factors are known and can be used to evaluate how well a model separates these factors in its learned representation.

Sources: [README.md:4-15]()

## Training Process

The training process in disentanglement_lib involves several key steps:

**Training Pipeline**

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction LR
        data["Ground Truth Data"] --> model["Model Training"]
        model --> trained["Trained Model"]
        trained --> postproc["Postprocessing (Representation Extraction)"]
        postproc --> repfn["Representation Function"]
        repfn --> eval["Evaluation"]
        eval --> metrics["Disentanglement Metrics"]
    end
    
    style data fill:white
    style model fill:white
    style trained fill:white
    style postproc fill:white
    style repfn fill:white
    style eval fill:white
    style metrics fill:white
```

1. **Model Training**: The model (e.g., BetaVAE, FactorVAE) is trained on a dataset using a specific objective function.

2. **Postprocessing**: After training, a representation function is extracted from the model, usually taking the mean of the encoder output.

3. **Evaluation**: The representation is evaluated using various disentanglement metrics.

The library provides a command-line interface and configuration system to easily run these steps and compare different models and hyperparameters.

Sources: [README.md:20-30]()

## Unsupervised, Semi-Supervised, and Weakly-Supervised Learning

The library supports different learning paradigms for disentanglement:

1. **Unsupervised Learning**: No labels or factor information is used during training. The model must discover the factors of variation solely from observations.

2. **Semi-Supervised Learning**: A small amount of labeled data (with known factors) is used alongside a larger amount of unlabeled data.

3. **Weakly-Supervised Learning**: Some form of weak supervision, such as known transitions along factors or group-level annotations, is used during training.

Each paradigm represents a different trade-off between supervision requirements and disentanglement performance.

Sources: [README.md:286-316]()

## Reproducibility Tools

The library places strong emphasis on reproducibility, providing tools to:

1. **Record Configurations**: All hyperparameters and settings are saved using the Gin configuration system.

2. **Save Models and Results**: Trained models are saved as TFHub modules, and all experimental results are recorded in JSON format.

3. **Reproduce Experiments**: The `dlib_reproduce` command allows exact reproduction of experiments.

4. **Aggregate Results**: The `dlib_aggregate_results` command combines results from multiple experiments for analysis.

These tools ensure that disentanglement research conducted with the library is transparent and reproducible.

Sources: [README.md:70-91]()

---

# Page: Architecture Overview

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

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_download_data](bin/dlib_download_data)
- [disentanglement_lib/data/ground_truth/dsprites.py](disentanglement_lib/data/ground_truth/dsprites.py)
- [disentanglement_lib/data/ground_truth/mpi3d.py](disentanglement_lib/data/ground_truth/mpi3d.py)
- [disentanglement_lib/data/ground_truth/named_data.py](disentanglement_lib/data/ground_truth/named_data.py)

</details>



## Purpose and Scope

This document describes the datasets available in the DisentanglementLib framework and how to use them. The library provides access to several standard datasets with known ground-truth factors of variation, which are essential for research on disentangled representations. These datasets allow for quantitative evaluation of disentanglement methods by comparing learned representations against known factors.

## Dataset Architecture

All datasets in the library implement the `GroundTruthData` interface, which provides a consistent way to sample factors and generate observations.

### Dataset Hierarchy and Interface

```mermaid
graph TD
    gti["GroundTruthData Interface"] --> dsprites["DSprites"]
    gti --> mpi3d["MPI3D"]
    gti --> smallnorb["SmallNORB"]
    gti --> cars3d["Cars3D"]
    gti --> shapes3d["Shapes3D"]
    gti --> dummy["DummyData"]
    
    dsprites --> colords["ColorDSprites"]
    dsprites --> noisyds["NoisyDSprites"]
    dsprites --> screamds["ScreamDSprites"]
    dsprites --> abstractds["AbstractDSprites"]
    
    mpi3d --> mpi3d_toy["MPI3D Toy"]
    mpi3d --> mpi3d_realistic["MPI3D Realistic"]
    mpi3d --> mpi3d_real["MPI3D Real"]
```

Sources: [disentanglement_lib/data/ground_truth/named_data.py:20-65](), [disentanglement_lib/data/ground_truth/dsprites.py:36-268](), [disentanglement_lib/data/ground_truth/mpi3d.py:30-125]()

The `GroundTruthData` interface defines key methods and properties:

| Method/Property | Description |
|----------------|-------------|
| `num_factors` | Number of ground-truth factors |
| `factors_num_values` | Number of possible values for each factor |
| `observation_shape` | Shape of the observation tensors |
| `sample_factors(num, random_state)` | Samples a batch of ground-truth factors |
| `sample_observations_from_factors(factors, random_state)` | Generates observations from sampled factors |

## Available Datasets

### DSprites and Variants

The DSprites dataset was introduced in the "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework" paper and consists of 2D shapes with various properties.

```mermaid
graph LR
    dsprites["DSprites\nClass"] --> shape["shape\n(3 values)"]
    dsprites --> scale["scale\n(6 values)"]
    dsprites --> orientation["orientation\n(40 values)"]
    dsprites --> posX["position_x\n(32 values)"]
    dsprites --> posY["position_y\n(32 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:36-96]()

Ground-truth factors of variation:
- Shape (3 values: square, ellipse, heart)
- Scale (6 values)
- Orientation (40 values)
- Position X (32 values)
- Position Y (32 values)

DSprites has several variants with additional complexities:

#### ColorDSprites

Adds random colors to the sprites while maintaining the same ground-truth factors.

```python
observations = np.repeat(no_color_observations, 3, axis=3)
color = np.repeat(
    np.repeat(
        random_state.uniform(0.5, 1, [observations.shape[0], 1, 1, 3]),
        observations.shape[1],
        axis=1),
    observations.shape[2],
    axis=2)
return observations * color
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:101-131]()

#### NoisyDSprites

Adds random noise to the background while maintaining the same ground-truth factors.

```python
observations = np.repeat(no_color_observations, 3, axis=3)
color = random_state.uniform(0, 1, [observations.shape[0], 64, 64, 3])
return np.minimum(observations + color, 1.)
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:134-158]()

#### ScreamDSprites

Uses a patch from "The Scream" painting as the background and embeds sprites by inverting colors.

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:161-198]()

#### AbstractDSprites

Modified for abstract reasoning tasks with background and object color as additional factors.

```mermaid
graph LR
    abstractds["AbstractDSprites\nClass"] --> bg["background_color\n(5 values)"]
    abstractds --> obj["object_color\n(6 values)"]
    abstractds --> shape["shape\n(3 values)"]
    abstractds --> scale["scale\n(6 values)"]
    abstractds --> posX["position_x\n(32 values)"]
    abstractds --> posY["position_y\n(32 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:220-268]()

### MPI3D Dataset

The MPI3D dataset was introduced as part of the NEURIPS 2019 Disentanglement Competition and consists of 3D objects with various properties.

```mermaid
graph LR
    mpi3d["MPI3D\nClass"] --> objColor["object_color\n(4-6 values)"]
    mpi3d --> objShape["object_shape\n(4-6 values)"]
    mpi3d --> objSize["object_size\n(2 values)"]
    mpi3d --> camHeight["camera_height\n(3 values)"]
    mpi3d --> bgColor["background_color\n(3 values)"]
    mpi3d --> firstDOF["first_DOF\n(40 values)"]
    mpi3d --> secondDOF["second_DOF\n(40 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-125]()

MPI3D has three different variants:
1. **MPI3D Toy**: Simplistic rendered images
2. **MPI3D Realistic**: Realistic rendered images
3. **MPI3D Real**: Real world images

The real dataset has 6 values for object color and shape, while the simulated datasets have 4 values.

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-55]()

### Other Datasets

The library includes several other datasets not detailed in the provided code snippets:

- **SmallNORB**: 3D objects from 5 categories with different lighting and viewpoints
- **Cars3D**: 3D renderings of cars with different elevations and azimuths
- **Shapes3D**: 3D shapes with different floor/wall/object colors, object size, and camera viewpoints
- **DummyData**: A simple dataset for testing purposes

These datasets are accessible through the same interface as DSprites and MPI3D.

Sources: [disentanglement_lib/data/ground_truth/named_data.py:40-65]()

## Working with Datasets

### Downloading Datasets

The library provides a command-line tool called `dlib_download_data` to download the various datasets:

```bash
# Download all datasets
./bin/dlib_download_data

# This will download:
# - small_norb dataset
# - cars dataset
# - dsprites dataset
# - scream image for ScreamDSprites
# - mpi3d_toy dataset
```

Sources: [bin/dlib_download_data:1-76]()

### Dataset Workflow

```mermaid
flowchart TD
    download["Download Dataset\ndlib_download_data"] --> configure["Configure Experiment\ngin configuration"]
    configure --> sample["Sample Factors\ndata.sample_factors()"]
    sample --> generate["Generate Observations\ndata.sample_observations_from_factors()"]
    generate --> train["Train Disentanglement Model"]
    
    subgraph "Factory Function"
        named["get_named_ground_truth_data()"] --> data["GroundTruthData Instance"]
    end
    
    configure --> named
```

Sources: [disentanglement_lib/data/ground_truth/named_data.py:29-65]()

### Using Datasets in Experiments

To use a dataset in an experiment, specify it using the gin configuration system:

```python
dataset.name = "dsprites_full"
```

The available dataset names include:

| Dataset Name | Description |
|-------------|-------------|
| `dsprites_full` | Full DSprites dataset with all factors |
| `dsprites_noshape` | DSprites without the shape factor |
| `color_dsprites` | ColorDSprites variant |
| `noisy_dsprites` | NoisyDSprites variant |
| `scream_dsprites` | ScreamDSprites variant |
| `smallnorb` | SmallNORB dataset |
| `cars3d` | Cars3D dataset |
| `mpi3d_toy` | MPI3D Toy variant |
| `mpi3d_realistic` | MPI3D Realistic variant |
| `mpi3d_real` | MPI3D Real variant |
| `shapes3d` | Shapes3D dataset |
| `dummy_data` | Dummy dataset for testing |

Sources: [disentanglement_lib/data/ground_truth/named_data.py:40-65]()

### Accessing Factors and Observations

After configuring the dataset, you can sample factors and observations using:

```python
from disentanglement_lib.data.ground_truth import named_data

# Get dataset by name
data = named_data.get_named_ground_truth_data("dsprites_full")

# Sample factors
factors = data.sample_factors(num_samples, random_state)

# Generate observations from factors
observations = data.sample_observations_from_factors(factors, random_state)
```

This pattern is consistent across all datasets in the library, making it easy to switch between different datasets in experiments.

---

# Page: DSprites and Variants

# DSprites and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/data/ground_truth/dsprites.py](disentanglement_lib/data/ground_truth/dsprites.py)

</details>



## Purpose

This page documents the DSprites dataset and its variants as implemented in the disentanglement_lib. These datasets serve as benchmark data for training and evaluating disentanglement models, providing controlled environments with known ground-truth factors of variation. The variants extend the base DSprites dataset with different forms of visual complexity while preserving the underlying factor structure.

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:16-17]()

## Overview of DSprites

DSprites (Distributed Patterns of Sprites) is a dataset of 2D shapes procedurally generated from known factors of variation. It was originally introduced in the paper "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework" and has become a standard benchmark in disentanglement research.

The dataset consists of 737,280 (64×64) grayscale images of 2D shapes with precisely known generative factors.

### Factors of Variation in DSprites

The base DSprites dataset has the following ground-truth factors:

| Factor | Values | Description |
|--------|--------|-------------|
| Shape | 3 | Square, ellipse, heart |
| Scale | 6 | 6 different values |
| Orientation | 40 | 40 different angles |
| Position X | 32 | 32 different x-positions |
| Position Y | 32 | 32 different y-positions |

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:36-49]()

## Class Structure of DSprites and Variants

All DSprites dataset implementations in the library inherit from a common base class and implement the `GroundTruthData` interface.

### Class Hierarchy Diagram

```mermaid
classDiagram
    GroundTruthData <|-- DSprites
    DSprites <|-- ColorDSprites
    DSprites <|-- NoisyDSprites
    DSprites <|-- ScreamDSprites
    DSprites <|-- AbstractDSprites
    
    class GroundTruthData {
        +num_factors
        +factors_num_values
        +observation_shape
        +sample_factors()
        +sample_observations_from_factors()
    }
    
    class DSprites {
        +latent_factor_indices
        +data_shape [64, 64, 1]
        +full_factor_sizes [1, 3, 6, 40, 32, 32]
        +num_factors()
        +factors_num_values()
        +sample_factors()
        +sample_observations_from_factors()
    }
    
    class ColorDSprites {
        +data_shape [64, 64, 3]
        +sample_observations_from_factors()
    }
    
    class NoisyDSprites {
        +data_shape [64, 64, 3]
        +sample_observations_from_factors()
    }
    
    class ScreamDSprites {
        +data_shape [64, 64, 3]
        +scream
        +sample_observations_from_factors()
    }
    
    class AbstractDSprites {
        +data_shape [64, 64, 3]
        +num_factors()
        +factors_num_values()
        +sample_factors()
        +sample_observations_from_factors()
    }
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:36-269]()

## Base DSprites Implementation

The `DSprites` class is implemented as follows:

1. It loads the dataset from a NPZ file stored at a location specified by the environment variable `DISENTANGLEMENT_LIB_DATA` or a default path
2. It can be initialized with specific latent factor indices to focus on (by default, all factors are used)
3. It provides methods to:
   - Sample factors of variation (`sample_factors`)
   - Generate observations from factors (`sample_observations_from_factors`)
   - Return information about the dataset structure (`num_factors`, `factors_num_values`, etc.)

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:36-98]()

## DSprites Variants

### Visual Comparison of Variants

```mermaid
graph TD
    subgraph "DSprites Family"
        D["DSprites"] --> |"Add color"| CD["ColorDSprites"]
        D --> |"Add noise"| ND["NoisyDSprites"]
        D --> |"Add background"| SD["ScreamDSprites"]
        D --> |"Modify factors"| AD["AbstractDSprites"]
    end
    
    style D fill:white,stroke:black
    style CD fill:white,stroke:black
    style ND fill:white,stroke:black
    style SD fill:white,stroke:black
    style AD fill:white,stroke:black
```

### ColorDSprites

`ColorDSprites` extends the base DSprites dataset by adding random colors to the sprites:

- Images are RGB (64×64×3) instead of grayscale
- The sprite is colored in a randomly sampled color (uniform distribution from 0.5 to 1.0)
- The ground-truth factors remain the same as in the base dataset

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:101-131]()

### NoisyDSprites

`NoisyDSprites` adds random noise to the background:

- Images are RGB (64×64×3)
- Background pixels are replaced with random noise (uniform distribution from 0 to 1)
- The ground-truth factors remain the same as in the base dataset

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:134-158]()

### ScreamDSprites

`ScreamDSprites` uses a random patch from "The Scream" painting as background:

- Images are RGB (64×64×3)
- A random 64×64 patch is extracted from "The Scream" painting
- The sprite is embedded by inverting the color of the patch at sprite pixels
- The ground-truth factors remain the same as in the base dataset

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:161-198]()

### AbstractDSprites

`AbstractDSprites` is a more complex variant designed for abstract reasoning tasks:

- Images are RGB (64×64×3)
- Rotation is not considered a ground-truth factor
- Adds new factors of variation:
  - Background color (5 different values)
  - Object color (6 different values)
- Retains factors: shape, scale, position x, position y

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:220-268]()

## Data Processing Flow

The following diagram illustrates how observations are generated from factors in the different DSprites variants:

```mermaid
flowchart TD
    SF["sample_factors()"] --> |"factors"| SOF["sample_observations_from_factors()"]
    
    subgraph "Base DSprites"
        SOF --> SOFNC["sample_observations_from_factors_no_color()"]
        SOFNC --> GI["Grayscale Image (64×64×1)"]
    end
    
    subgraph "ColorDSprites"
        SOF_C["sample_observations_from_factors()"] --> SOFNC_C["sample_observations_from_factors_no_color()"]
        SOFNC_C --> RGB_C["Expand to RGB"]
        RGB_C --> Color["Apply Random Color"]
        Color --> CI["Colored Image (64×64×3)"]
    end
    
    subgraph "NoisyDSprites"
        SOF_N["sample_observations_from_factors()"] --> SOFNC_N["sample_observations_from_factors_no_color()"]
        SOFNC_N --> RGB_N["Expand to RGB"]
        RGB_N --> Noise["Add Random Noise"]
        Noise --> NI["Noisy Image (64×64×3)"]
    end
    
    subgraph "ScreamDSprites"
        SOF_S["sample_observations_from_factors()"] --> SOFNC_S["sample_observations_from_factors_no_color()"]
        SOFNC_S --> Mask["Create Sprite Mask"]
        Mask --> Patch["Extract Random Scream Patch"]
        Patch --> Invert["Invert Colors at Mask Pixels"]
        Invert --> SI["Scream Image (64×64×3)"]
    end
    
    subgraph "AbstractDSprites"
        SF_A["sample_factors()"] --> |"Add color factors"| SOF_A["sample_observations_from_factors()"]
        SOF_A --> SOFNC_A["sample_observations_from_factors_no_color()"]
        SOFNC_A --> BG["Apply Background Color"]
        BG --> OC["Apply Object Color"]
        OC --> AI["Abstract Image (64×64×3)"]
    end
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:84-268]()

## Technical Implementation Details

### Data Loading

The base DSprites dataset is loaded from a NPZ file with the following key components:

- `imgs`: The actual image data
- `metadata`: Contains information about latent sizes and values

The path to the data file is determined by the environment variable `DISENTANGLEMENT_LIB_DATA` or defaults to a local path.

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:28-64]()

### State Space Representation

The datasets use the `SplitDiscreteStateSpace` class to represent and sample from the possible factor combinations:

- `factor_sizes`: The number of possible values for each factor
- `factor_bases`: Used to convert between factor combinations and image indices
- `latent_factor_indices`: Which factors to include as ground truth

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:63-69]()

### Sampling Process

The sampling process follows these steps:

1. Sample factors of variation using `sample_factors()`
2. Generate observations from those factors using `sample_observations_from_factors()`
3. In variants, modify the base grayscale observations to add colors, noise, or backgrounds

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:84-268]()

## Usage in Disentanglement Research

DSprites and its variants are primarily used to:

1. Train disentanglement models (like VAEs and their variants)
2. Evaluate how well models disentangle the underlying factors of variation
3. Compare the performance of different disentanglement methods under various conditions
4. Test the robustness of representations to different forms of visual complexity

For information on how to use these datasets in training models, see [Unsupervised Training](#7.1).

For details on how to evaluate disentanglement metrics on these datasets, see [Evaluation](#8).

---

# Page: MPI3D Dataset

# MPI3D Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_download_data](bin/dlib_download_data)
- [disentanglement_lib/data/ground_truth/mpi3d.py](disentanglement_lib/data/ground_truth/mpi3d.py)
- [disentanglement_lib/data/ground_truth/named_data.py](disentanglement_lib/data/ground_truth/named_data.py)

</details>



## Purpose and Scope

This document provides detailed information about the MPI3D dataset as implemented in the disentanglement_lib. The MPI3D dataset is designed for evaluating disentanglement methods using images with known ground truth factors of variation. For information about other datasets available in the library, see [Datasets](#5) and [DSprites and Variants](#5.1).

## Dataset Overview

The MPI3D dataset was introduced as part of the NEURIPS 2019 Disentanglement Competition and is described in the paper "On the Transfer of Inductive Bias from Simulation to the Real World: a New Disentanglement Dataset".

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-55]()

## Dataset Variants

There are three different versions of the MPI3D dataset:

| Variant | Description | Availability |
|---------|-------------|--------------|
| mpi3d_toy | Simplistic rendered images | Publicly available |
| mpi3d_realistic | Realistic rendered images | Limited availability |
| mpi3d_real | Real world images | Limited availability |

According to the code comments, as of the implementation time, only the `mpi3d_toy` variant was publicly available. The library includes support for all three variants once they become available.

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:31-43]()

## Ground Truth Factors

Each MPI3D dataset variant contains images with 7 ground-truth factors of variation:

| Factor Index | Factor Name | Values (Toy & Realistic) | Values (Real) |
|--------------|-------------|--------------------------|---------------|
| 0 | Object color | 4 | 6 |
| 1 | Object shape | 4 | 6 |
| 2 | Object size | 2 | 2 |
| 3 | Camera height | 3 | 3 |
| 4 | Background colors | 3 | 3 |
| 5 | First DOF | 40 | 40 |
| 6 | Second DOF | 40 | 40 |

This results in 115,200 possible combinations for the toy and realistic variants (4×4×2×3×3×40×40) and 518,400 for the real variant (6×6×2×3×3×40×40).

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:46-55](), [disentanglement_lib/data/ground_truth/mpi3d.py:69-93]()

## MPI3D Dataset Structure

### MPI3D Class Hierarchy

The following diagram shows how the MPI3D class fits into the ground truth data hierarchy in the library:

```mermaid
classDiagram
    class "GroundTruthData" {
        +num_factors()
        +factors_num_values()
        +observation_shape()
        +sample_factors(num, random_state)
        +sample_observations_from_factors(factors, random_state)
    }
    class "MPI3D" {
        -images: numpy.ndarray
        -factor_sizes: list
        -latent_factor_indices: list
        -num_total_factors: int
        -state_space: SplitDiscreteStateSpace
        -factor_bases: numpy.ndarray
        +__init__(mode: str)
        +num_factors()
        +factors_num_values()
        +observation_shape()
        +sample_factors(num, random_state)
        +sample_observations_from_factors(factors, random_state)
    }
    "GroundTruthData" <|-- "MPI3D"
```

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-125]()

### Factor Variants and Structure

The following diagram illustrates the structure of the MPI3D dataset and its factors:

```mermaid
graph TD
    subgraph "MPI3D Dataset Variants"
        mpi3d["MPI3D Class"] --> toy["mpi3d_toy"]
        mpi3d --> realistic["mpi3d_realistic"]
        mpi3d --> real["mpi3d_real"]
    end
    
    subgraph "Factors of Variation"
        toy --> factors["7 Ground Truth Factors"]
        realistic --> factors
        real --> factors
        
        factors --> color["0: Object color"]
        factors --> shape["1: Object shape"]
        factors --> size["2: Object size"]
        factors --> camera["3: Camera height"]
        factors --> background["4: Background colors"]
        factors --> dof1["5: First DOF (40 values)"]
        factors --> dof2["6: Second DOF (40 values)"]
        
        color --> colorVals["Toy/Realistic: 4 values\nReal: 6 values"]
        shape --> shapeVals["Toy/Realistic: 4 values\nReal: 6 values"]
        size --> sizeVals["2 values"]
        camera --> cameraVals["3 values"]
        background --> bgVals["3 values"]
    end
```

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:46-55](), [disentanglement_lib/data/ground_truth/mpi3d.py:69-93]()

## Usage in the Library

### Integration with the Framework

The following diagram illustrates how the MPI3D dataset integrates with the disentanglement_lib framework:

```mermaid
graph TD
    subgraph "Dataset Access"
        config["Gin Configuration\ndataset.name = 'mpi3d_toy'"]
        named["get_named_ground_truth_data()"]
        mpi3d["MPI3D(mode='mpi3d_toy')"]
        
        config --> named
        named --> mpi3d
    end
    
    subgraph "Dataset Loading"
        mpi3d --> load["Load dataset from\nDISENTANGLEMENT_LIB_DATA\nenvironment variable path"]
        load --> instance["MPI3D instance"]
    end
    
    subgraph "Core Operations"
        instance --> sample_factors["sample_factors(num, random_state)"]
        instance --> sample_obs["sample_observations_from_factors(factors, random_state)"]
    end
    
    subgraph "Library Integration"
        sample_factors --> train["Training Models"]
        sample_obs --> train
        
        sample_factors --> eval["Evaluation Metrics"]
        sample_obs --> eval
    end
```

Sources: [disentanglement_lib/data/ground_truth/named_data.py:54-57](), [disentanglement_lib/data/ground_truth/mpi3d.py:57-104]()

### Accessing the Dataset

The MPI3D dataset can be accessed by name using the `get_named_ground_truth_data` function:

```python
from disentanglement_lib.data.ground_truth import named_data
import numpy as np

# Get the dataset
dataset = named_data.get_named_ground_truth_data("mpi3d_toy")

# Create a random state for sampling
random_state = np.random.RandomState(0)

# Sample random factors
factors = dataset.sample_factors(10, random_state)

# Sample observations from the factors
observations = dataset.sample_observations_from_factors(factors, random_state)
```

The observations are RGB images with shape `[64, 64, 3]` with pixel values normalized to the range [0, 1].

Sources: [disentanglement_lib/data/ground_truth/named_data.py:54-57](), [disentanglement_lib/data/ground_truth/mpi3d.py:114-125]()

## Downloading the Dataset

The disentanglement_lib provides a command-line tool to download the `mpi3d_toy` dataset:

```bash
dlib_download_data
```

This script will download the dataset to the directory specified by the environment variable `DISENTANGLEMENT_LIB_DATA` or to the current directory if the variable is not set.

The dataset is downloaded from Google Cloud Storage as an .npz file containing the images.

Sources: [bin/dlib_download_data:71-76]()

## Technical Details

### Image Properties

- **Image dimensions**: 64×64 pixels
- **Image format**: RGB (3 channels)
- **Image normalization**: Pixel values are normalized to the range [0, 1]
- **Number of images**: 
  - mpi3d_toy and mpi3d_realistic: 115,200 images
  - mpi3d_real: 518,400 images

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:114-115](), [disentanglement_lib/data/ground_truth/mpi3d.py:125]()

### Implementation Details

The MPI3D class uses a `SplitDiscreteStateSpace` to represent the factor space and sample factors. The implementation includes:

- Loading the dataset from an .npz file
- Tracking the sizes of each factor
- Calculating factor bases for indexing into the image array
- Providing methods to sample factors and corresponding observations

When sampling observations, the implementation:
1. Generates complete factor vectors from the latent factors
2. Computes indices into the image array using the factor bases
3. Returns the corresponding images normalized to [0, 1]

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:100-125]()

## References

For more details about the MPI3D dataset, refer to the paper:
"On the Transfer of Inductive Bias from Simulation to the Real World: a New Disentanglement Dataset" (https://arxiv.org/abs/1906.03292)

The dataset was also used in the NEURIPS 2019 Disentanglement Competition:
http://www.disentanglement-challenge.com

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page describes the different model architectures for learning disentangled representations available in the `disentanglement_lib`. The library implements several state-of-the-art Variational Autoencoder (VAE) based models specifically designed for disentanglement learning. For information about training these models, see [Training](#7), and for evaluating them, see [Evaluation](#8).

## Model Architecture Overview

The models in `disentanglement_lib` share a common architectural foundation based on the Variational Autoencoder (VAE) framework. They differ primarily in their regularization strategies, which encourage different aspects of disentanglement.

```mermaid
flowchart TD
    subgraph "VAE Architecture"
        A["Input Data"] --> B["Encoder"]
        B --> C["Latent Distribution\n(z_mean, z_logvar)"]
        C --> D["Sampling\n(z_sampled)"]
        D --> E["Decoder"]
        E --> F["Reconstruction"]
        
        G["Regularizer"] --> H["Loss Function"]
        I["Reconstruction Error"] --> H
        H --> J["Optimizer"]
        J --> B
        J --> E
    end
    
    subgraph "Model Variants"
        K["BaseVAE"] --> L["BetaVAE"]
        K --> M["FactorVAE"]
        K --> N["BetaTCVAE"]
        K --> O["DIP-VAE"]
        K --> P["AnnealedVAE"]
    end
```

The diagram illustrates the general VAE architecture shared by all models, along with the model variants implemented in the library.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-101]()

## BaseVAE

The foundation of all model implementations is the `BaseVAE` class, which inherits from `GaussianEncoderModel`. This abstract base class implements the core functionality of a basic Gaussian encoder model.

```mermaid
classDiagram
    class BaseVAE {
        +model_fn(features, labels, mode, params)
        +gaussian_encoder(input_tensor, is_training)
        +decode(latent_tensor, observation_shape, is_training)
        +regularizer(kl_loss, z_mean, z_logvar, z_sampled)*
    }
    
    class GaussianEncoderModel {
        +sample_from_latent_distribution(z_mean, z_logvar)
    }
    
    GaussianEncoderModel <|-- BaseVAE
    BaseVAE <|-- BetaVAE
    BaseVAE <|-- FactorVAE
    BaseVAE <|-- BetaTCVAE
    BaseVAE <|-- DIPVAE
    BaseVAE <|-- AnnealedVAE
```

### Key Components

1. **Encoder**: Transforms input data into parameters of a latent distribution (mean and log variance)
2. **Sampling**: Samples from the latent distribution using the reparameterization trick
3. **Decoder**: Reconstructs the input from the sampled latent representation
4. **Loss Function**: Combines reconstruction loss with a regularization term

The `model_fn` method defines the computation graph for training and evaluation, while subclasses implement specific regularization strategies by overriding the `regularizer` method.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-101]()

## Model Variants

The library implements several VAE variants, each with a different approach to encouraging disentanglement.

### BetaVAE

```mermaid
flowchart LR
    subgraph "BetaVAE"
        A["Reconstruction Loss"] --> C["Total Loss"]
        B["KL Divergence × β"] --> C
    end
```

BetaVAE introduces a hyperparameter β that controls the weight of the KL divergence term in the loss function. Higher values of β encourage more disentangled representations at the cost of reconstruction quality.

**Implementation Details:**
- Configurable via `@gin.configurable("vae")`
- Regularizer simply scales the KL divergence by beta: `regularizer = beta * kl_loss`
- Based on the paper "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-156]()

### AnnealedVAE

```mermaid
flowchart LR
    subgraph "AnnealedVAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> C["| KL - C(t) | × γ"]
        C --> D
        E["Training Step (t)"] --> F["Capacity C(t)\n(annealed from 0 to c_max)"]
        F --> C
    end
```

AnnealedVAE gradually increases the capacity of the bottleneck during training, allowing the model to learn more factors of variation as training progresses.

**Implementation Details:**
- Configurable via `@gin.configurable("annealed_vae")`
- Requires `gamma`, `c_max`, and `iteration_threshold` parameters
- Capacity `c` is annealed linearly from 0 to `c_max` over `iteration_threshold` steps
- Regularizer: `gamma * |kl_loss - c|`
- Based on "Understanding disentangling in beta-VAE"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:159-199]()

### FactorVAE

```mermaid
flowchart LR
    subgraph "FactorVAE"
        A["Reconstruction Loss"] --> C["VAE Loss"]
        B["KL Divergence"] --> C
        C --> E["Total Loss"]
        D["TC Loss × γ"] --> E
        
        F["z_sampled"] --> G["Discriminator"]
        H["z_shuffle"] --> G
        G --> I["Discriminator Loss"]
    end
```

FactorVAE explicitly penalizes the total correlation (TC) of the latent variables, encouraging independence between them. It uses a discriminator network to estimate the TC.

**Implementation Details:**
- Configurable via `@gin.configurable("factor_vae")`
- Introduces a discriminator that distinguishes between samples from the aggregate posterior and factorized posterior
- Uses two optimizers: one for the VAE and one for the discriminator
- Based on "Disentangling by Factorizing"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:202-283]()

### DIP-VAE

```mermaid
flowchart LR
    subgraph "DIP-VAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> D
        C["Covariance Regularizer"] --> D
        
        E["z_mean"] --> F["Compute Covariance Matrix"]
        F --> G["Diagonal Penalty × λd"]
        F --> H["Off-Diagonal Penalty × λod"]
        G --> C
        H --> C
    end
```

DIP-VAE (Disentangled Inferred Prior VAE) encourages disentanglement by regularizing the covariance matrix of the encoded representations to be diagonal, promoting independence between latent dimensions.

**Implementation Details:**
- Configurable via `@gin.configurable("dip_vae")`
- Has two variants: DIP-VAE-I and DIP-VAE-II
- DIP-VAE-I regularizes only the mean of the encoder
- DIP-VAE-II regularizes both the mean and variance of the encoder
- Based on "Variational Inference of Disentangled Latent Concepts from Unlabeled Observations"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:286-371]()

### BetaTCVAE

```mermaid
flowchart LR
    subgraph "BetaTCVAE"
        A["Reconstruction Loss"] --> D["Total Loss"]
        B["KL Divergence"] --> D
        C["Total Correlation × (β-1)"] --> D
        
        E["z_sampled"] --> F["Compute Total Correlation"]
        G["z_mean"] --> F
        H["z_logvar"] --> F
        F --> C
    end
```

BetaTCVAE explicitly decomposes the KL divergence term into the total correlation and other terms, then applies a specific weight to the total correlation.

**Implementation Details:**
- Configurable via `@gin.configurable("beta_tc_vae")`
- Estimates total correlation on a minibatch
- Regularizer: `tc + kl_loss` where `tc = (beta - 1) * total_correlation(...)`
- Based on "Isolating Sources of Disentanglement in Variational Autoencoders"

Sources: [disentanglement_lib/methods/unsupervised/vae.py:374-439]()

## Training and Inference Flow

```mermaid
sequenceDiagram
    participant Data as "Dataset"
    participant Encoder as "Encoder"
    participant Latent as "Latent Space"
    participant Decoder as "Decoder"
    participant Loss as "Loss Function"
    participant Optimizer as "Optimizer"
    
    Data->>Encoder: Input batch
    Encoder->>Latent: Encode to z_mean, z_logvar
    Latent->>Latent: Sample z using reparameterization
    Latent->>Decoder: Latent representation z
    Decoder->>Loss: Reconstruction
    Data->>Loss: Original input
    Latent->>Loss: z_mean, z_logvar, z_sampled
    Loss->>Loss: Compute reconstruction loss
    Loss->>Loss: Compute KL divergence
    Loss->>Loss: Apply model-specific regularization
    Loss->>Optimizer: Gradients
    Optimizer->>Encoder: Update weights
    Optimizer->>Decoder: Update weights
```

The diagram shows the typical training flow for models in the library. During inference, only the encoding and decoding steps are performed (without the loss computation and optimization).

Sources: [disentanglement_lib/methods/unsupervised/vae.py:39-81]()

## Helper Functions

The library implements several helper functions that are used by multiple models:

1. `compute_gaussian_kl`: Computes KL divergence between the encoded Gaussian distribution and the standard normal prior
   
2. `shuffle_codes`: Shuffles latent variables across the batch dimension (used in FactorVAE)
   
3. `compute_covariance_z_mean`: Computes the covariance matrix of the encoder mean (used in DIP-VAE)
   
4. `regularize_diag_off_diag_dip`: Penalizes deviations of a covariance matrix from the identity matrix (used in DIP-VAE)
   
5. `total_correlation`: Estimates the total correlation on a batch (used in BetaTCVAE)

Sources: 
- [disentanglement_lib/methods/unsupervised/vae.py:102-115]() (shuffle_codes)
- [disentanglement_lib/methods/unsupervised/vae.py:118-123]() (compute_gaussian_kl)
- [disentanglement_lib/methods/unsupervised/vae.py:286-305]() (compute_covariance_z_mean)
- [disentanglement_lib/methods/unsupervised/vae.py:308-328]() (regularize_diag_off_diag_dip)
- [disentanglement_lib/methods/unsupervised/vae.py:382-417]() (total_correlation)

## Model Configuration

All models in the library are configurable via the Gin configuration system, which allows for easy specification of hyperparameters. Each model class is annotated with `@gin.configurable` and has required hyperparameters that must be specified in the configuration file.

For details on configuring models, see [Configuration](#12).

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-439]()

---

# Page: Unsupervised Models

# Unsupervised Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page documents the unsupervised disentanglement models implemented in `disentanglement_lib`. These models are based on the Variational Autoencoder (VAE) framework and employ different regularization strategies to encourage disentanglement of latent representations without requiring labels or supervision.

For information about semi-supervised and weakly-supervised approaches, see [Semi-Supervised and Weakly-Supervised Models](#6.2).

## Overview of Unsupervised Disentanglement Models

Unsupervised disentanglement models in this library are all variations of the VAE framework. They share a common architecture but differ in their regularization objectives to promote disentanglement.

```mermaid
graph TD
    subgraph "Unsupervised VAE Models Hierarchy"
        BaseVAE["BaseVAE"] --> BetaVAE["BetaVAE"]
        BaseVAE --> AnnealedVAE["AnnealedVAE"]
        BaseVAE --> FactorVAE["FactorVAE"]
        BaseVAE --> DIPVAE["DIPVAE"]
        BaseVAE --> BetaTCVAE["BetaTCVAE"]
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-81](), [disentanglement_lib/methods/unsupervised/vae.py:135-156](), [disentanglement_lib/methods/unsupervised/vae.py:174-199](), [disentanglement_lib/methods/unsupervised/vae.py:202-283](), [disentanglement_lib/methods/unsupervised/vae.py:332-371](), [disentanglement_lib/methods/unsupervised/vae.py:420-439]()

## BaseVAE Architecture

The `BaseVAE` class serves as the abstract base class for all unsupervised VAE models in the library. It extends the `GaussianEncoderModel` class and implements the core VAE functionality.

```mermaid
flowchart TD
    subgraph "BaseVAE Architecture"
        input["Input Data"] --> encoder["Gaussian Encoder"]
        encoder --> zMean["z_mean"]
        encoder --> zLogvar["z_logvar"]
        zMean --> sampling["Sampling"]
        zLogvar --> sampling
        sampling --> zSampled["z_sampled"]
        zSampled --> decoder["Decoder"]
        decoder --> recon["Reconstructions"]
        
        recon --> reconLoss["Reconstruction Loss"]
        zMean --> klLoss["KL Divergence Loss"]
        zLogvar --> klLoss
        
        klLoss --> regularizer["Model-specific Regularizer"]
        zMean --> regularizer
        zLogvar --> regularizer
        zSampled --> regularizer
        
        reconLoss --> totalLoss["Total Loss"]
        regularizer --> totalLoss
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-101]()

The BaseVAE architecture follows these steps:

1. **Encoding**: Input data is processed by a Gaussian encoder to produce mean and log variance parameters (`z_mean`, `z_logvar`) for a multivariate Gaussian distribution
2. **Sampling**: Samples are drawn from this distribution using the reparameterization trick
3. **Decoding**: The sampled latent vector is passed through a decoder to reconstruct the input
4. **Loss Calculation**: 
   - Reconstruction loss measures how well the model reconstructs the input
   - KL divergence loss measures the divergence between the encoder distribution and a standard normal prior
   - Model-specific regularizer is added to promote disentanglement

## Model Variants

Each variant of the BaseVAE implements a different regularization strategy to encourage disentanglement.

### BetaVAE

```mermaid
graph TD
    subgraph "BetaVAE"
        rLoss["Reconstruction Loss"] --> loss["Total Loss"]
        kl["KL Divergence"] --> reg["β × KL Divergence"]
        reg --> loss
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-156]()

The `BetaVAE` model uses a weighted KL divergence term, controlled by hyperparameter β:
- When β > 1: Stronger regularization that encourages disentanglement
- When β = 1: Standard VAE objective
- Implementation from the paper "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework"

### AnnealedVAE

```mermaid
graph TD
    subgraph "AnnealedVAE"
        rLoss["Reconstruction Loss"] --> loss["Total Loss"]
        kl["KL Divergence"] --> acm["γ × |KL - C|"]
        acm --> loss
        cap["Capacity (C)"] --> acm
        step["Training Step"] --> cap
        cMax["c_max"] --> cap
        iThresh["iteration_threshold"] --> cap
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:159-199]()

The `AnnealedVAE` uses capacity annealing to control disentanglement:
- A capacity parameter C increases linearly from 0 to c_max over iteration_threshold steps
- The model is penalized for deviating from this capacity target
- This approach allows for more controlled learning of disentangled factors
- Based on the paper "Understanding disentangling in beta-VAE"

### FactorVAE

```mermaid
flowchart TD
    subgraph "FactorVAE"
        rLoss["Reconstruction Loss"] --> loss["Total Loss"]
        kl["KL Divergence"] --> loss
        
        zSampled["z_sampled"] --> discr["Discriminator"]
        zShuffled["z_shuffled"] --> discr
        
        discr --> tcLoss["TC Loss"]
        tcWeight["γ"] --> regTC["γ × TC Loss"]
        tcLoss --> regTC
        regTC --> loss
        
        subgraph "Discriminator Training"
            direction LR
            realZ["Real z_batch"] --> dLoss["Discriminator Loss"]
            fakeZ["Shuffled z_batch"] --> dLoss
        end
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:202-283]()

The `FactorVAE` model:
- Adds a Total Correlation (TC) penalty to the VAE objective
- Uses an adversarial approach to estimate the TC term
- The discriminator tries to distinguish between samples from the aggregate posterior and factorized versions
- Hyperparameter γ controls the weight of the TC penalty
- Implementation based on "Disentangling by Factorizing"

The TC loss is estimated through an adversarial process:
1. Create a "real" batch of latent codes directly from the encoder
2. Create a "fake" batch by shuffling the values of each dimension across the batch
3. Train a discriminator to distinguish between these batches
4. Use the discriminator's output to estimate TC

### DIPVAE

```mermaid
graph TD
    subgraph "DIPVAE"
        rLoss["Reconstruction Loss"] --> loss["Total Loss"]
        kl["KL Divergence"] --> loss
        
        zMean["z_mean"] --> cov["Covariance Matrix"]
        zLogvar["z_logvar"] --> cov
        
        cov --> dipReg["DIP Regularizer"]
        lambdaOD["lambda_od"] --> dipReg
        lambdaD["lambda_d"] --> dipReg
        
        dipReg --> loss
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:286-371]()

The `DIPVAE` (Disentangled Inferred Prior VAE) model:
- Regularizes the covariance matrix of the encoder's distribution
- Penalizes deviations from a diagonal covariance matrix (identity in the standardized case)
- Two variants:
  - **DIP-VAE-I**: Regularizes only the covariance of the means
  - **DIP-VAE-II**: Regularizes the full covariance including variance terms
- Hyperparameters:
  - `lambda_od`: Weight for off-diagonal elements
  - `lambda_d`: Weight for diagonal elements (computed as lambda_d_factor * lambda_od)
- Based on the paper "Variational Inference of Disentangled Latent Concepts from Unlabeled Observations"

### BetaTCVAE

```mermaid
graph TD
    subgraph "BetaTCVAE"
        rLoss["Reconstruction Loss"] --> loss["Total Loss"]
        kl["KL Divergence"] --> loss
        
        zSampled["z_sampled"] --> tc["Total Correlation"]
        zMean["z_mean"] --> tc
        zLogvar["z_logvar"] --> tc
        
        tc --> tcWeight["(β-1) × TC"]
        tcWeight --> loss
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:374-439]()

The `BetaTCVAE` model:
- Directly penalizes the total correlation term in the ELBO decomposition
- Uses a batch-based approximation of the total correlation
- Hyperparameter β controls the weight of the TC penalty
- When β = 1, equivalent to standard VAE
- Based on the paper "Isolating Sources of Disentanglement in Variational Autoencoders"

The total correlation is estimated by computing:
```
TC = E[ log(q(z)) - log(∏_j q(z_j)) ]
```
Where q(z) is the aggregate posterior and ∏_j q(z_j) is the product of marginals.

## Model Comparison

| Model | Paper | Key Regularization Approach | Hyperparameters |
|-------|-------|----------------------------|-----------------|
| BetaVAE | "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework" | Upweight KL divergence | β |
| AnnealedVAE | "Understanding disentangling in beta-VAE" | Gradually increase capacity constraint | γ, c_max, iteration_threshold |
| FactorVAE | "Disentangling by Factorizing" | Adversarial total correlation penalty | γ |
| DIPVAE | "Variational Inference of Disentangled Latent Concepts from Unlabeled Observations" | Regularize covariance structure | lambda_od, lambda_d_factor |
| BetaTCVAE | "Isolating Sources of Disentanglement in Variational Autoencoders" | Direct total correlation penalty | β |

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-439]()

## Configuration and Usage

All models are Gin-configurable, meaning they can be instantiated and configured using Gin configuration files. The model constructors are registered with Gin using decorators like `@gin.configurable("vae")`.

For example, to configure a BetaVAE with β=4:

```
# Configure the model
vae.BetaVAE.beta = 4

# Use the model
model = @vae()
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135](), [disentanglement_lib/methods/unsupervised/vae.py:174](), [disentanglement_lib/methods/unsupervised/vae.py:202](), [disentanglement_lib/methods/unsupervised/vae.py:332](), [disentanglement_lib/methods/unsupervised/vae.py:420]()

## Related Components

These models use several shared components implemented elsewhere in the library:

```mermaid
graph TD
    subgraph "Supporting Components"
        unsup["Unsupervised VAE Models"]
        arch["Architecture Components"]
        loss["Loss Functions"]
        opt["Optimizers"]
        enc["Gaussian Encoder Model"]
        
        unsup --> arch
        unsup --> loss
        unsup --> opt
        unsup --> enc
        
        arch["architectures.make_gaussian_encoder\narchitectures.make_decoder\narchitectures.make_discriminator"]
        loss["losses.make_reconstruction_loss"]
        opt["optimizers.make_vae_optimizer\noptimizers.make_discriminator_optimizer"]
    end
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:25-28](), [disentanglement_lib/methods/unsupervised/vae.py:93-99](), [disentanglement_lib/methods/unsupervised/vae.py:47](), [disentanglement_lib/methods/unsupervised/vae.py:54](), [disentanglement_lib/methods/unsupervised/vae.py:248-249]()

All models integrate with the TensorFlow Estimator API and can be used with TPUEstimator for training on TPUs.

---

# Page: Semi-Supervised and Weakly-Supervised Models

# Semi-Supervised and Weakly-Supervised Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_reproduce_semi_supervised](bin/dlib_reproduce_semi_supervised)
- [bin/dlib_reproduce_weakly_supervised](bin/dlib_reproduce_weakly_supervised)
- [bin/dlib_train_semi_supervised](bin/dlib_train_semi_supervised)

</details>



## Purpose and Scope

This document describes the semi-supervised and weakly-supervised models for learning disentangled representations in disentanglement_lib. While unsupervised models (covered in [Unsupervised Models](#6.1)) attempt to disentangle factors of variation without any labels, the approaches described here leverage different forms of supervision to improve disentanglement. Semi-supervised models use a small amount of labeled data alongside unsupervised data, while weakly-supervised models use various forms of weak supervision, such as pairs of images with specific known factor changes.

## Overview of Supervision Approaches for Disentanglement

```mermaid
flowchart TD
    subgraph "Supervision Approaches"
        unsup["Unsupervised Disentanglement"]
        semi["Semi-Supervised Disentanglement"]
        weak["Weakly-Supervised Disentanglement"]
    end
    
    subgraph "Required Data"
        unlabeled["Unlabeled Data"]
        labeled["Small Amount of Labeled Data"]
        pairs["Pairs/Sequences with Known Factor Changes"]
    end
    
    unsup --> unlabeled
    semi --> unlabeled
    semi --> labeled
    weak --> pairs
    
    subgraph "Implementation Modules"
        umi["Unsupervised Methods
        disentanglement_lib.methods.unsupervised"]
        smi["Semi-Supervised Methods
        disentanglement_lib.methods.semi_supervised"]
        wmi["Weakly-Supervised Methods
        disentanglement_lib.methods.weak"]
    end
    
    unsup -.-> umi
    semi -.-> smi
    weak -.-> wmi
```

Sources: [bin/dlib_reproduce_semi_supervised](), [bin/dlib_reproduce_weakly_supervised]()

## Semi-Supervised Models

### Architecture and Components

Semi-supervised disentanglement models in disentanglement_lib use a combination of unlabeled data and a small amount of labeled data to learn disentangled representations. The labeled data provides additional constraints that guide the learning process toward discovering the true factors of variation.

```mermaid
flowchart TD
    subgraph "Semi-Supervised Disentanglement"
        train["train_semi_supervised_lib"]
        model["Semi-Supervised VAE Model"]
        unsupervised["Unsupervised Data Stream"]
        supervised["Supervised Data Stream"]
        labeller["Labeller Function"]
        regularizer["Disentanglement Regularizer"]
        
        unsupervised -->|"Unsupervised Loss"| model
        supervised -->|"Supervised Loss"| model
        
        labeller -->|"Creates"| supervised
        model -->|"Training"| train
        regularizer -->|"Applies to"| model
    end
    
    subgraph "Data Configuration"
        ss["supervised_data_seed"]
        nls["num_labelled_samples"]
        tp["train_percentage"]
        lf["labeller_fn"]
    end
    
    ss --> supervised
    nls --> supervised
    tp --> supervised
    lf --> labeller
```

Sources: [bin/dlib_reproduce_semi_supervised:96-122](), [bin/dlib_train_semi_supervised]()

### Key Components

1. **Supervised Data Configuration**:
   - `supervised_data_seed`: Ensures consistent labeled data across different model runs
   - `num_labelled_samples`: Controls the amount of labeled data
   - `train_percentage`: Ratio of labeled data used for training vs. validation
   - `labeller_fn`: Function that generates labels for supervised data

2. **Labeller Function**:
   The labeller function is a critical component that defines what type of supervision is provided. It takes ground truth data and extracts labels for specific factors of variation.

### Usage via Command Line

To train a semi-supervised model, use the `dlib_train_semi_supervised` command-line tool:

```
dlib_train_semi_supervised \
  --model_dir=/path/to/output \
  --gin_config=/path/to/config.gin \
  --gin_bindings="model.supervised_data_seed=0" \
  --gin_bindings="model.num_labelled_samples=100" \
  --gin_bindings="model.train_percentage=0.8" \
  --gin_bindings="labeller.labeller_fn=@labeller_fn"
```

For end-to-end training and evaluation, use `dlib_reproduce_semi_supervised`:

```
dlib_reproduce_semi_supervised \
  --output_directory=/path/to/output \
  --gin_model_config_dir=/path/to/model/configs \
  --gin_model_config_name=model_config.gin \
  --gin_postprocess_config_glob=/path/to/postprocess/configs/* \
  --gin_evaluation_config_glob=/path/to/evaluation/configs/* \
  --pipeline_seed=0 \
  --supervised_seed=0 \
  --num_labelled_samples=100 \
  --train_percentage=0.8 \
  --labeller_fn=@labeller_fn
```

Sources: [bin/dlib_train_semi_supervised](), [bin/dlib_reproduce_semi_supervised:80-95]()

## Weakly-Supervised Models

### Architecture and Components

Weakly-supervised models use alternative forms of supervision that don't require explicit labels for all factors. Instead, they might use information about pairs or sequences of observations where only specific factors have changed.

```mermaid
flowchart TD
    subgraph "Weakly-Supervised Disentanglement"
        train["train_weak_lib"]
        model["Weakly-Supervised Model"]
        pairs["Pairs/Sequences with Known Changes"]
        weak_sup["Weak Supervision Signal"]
        
        pairs -->|"Provides"| weak_sup
        weak_sup -->|"Guides"| model
        model -->|"Training"| train
    end
    
    subgraph "Command Line Interface"
        rscript["dlib_reproduce_weakly_supervised"]
        tscript["dlib_train_weakly_supervised"]
        
        rscript -.->|"Calls"| train
        tscript -.->|"Calls"| train
    end
```

Sources: [bin/dlib_reproduce_weakly_supervised:94-107]()

### Key Components

1. **Weak Supervision Signals**:
   Instead of direct factor labels, weakly-supervised models often use signals such as:
   - Pairs of images where a specific factor has changed
   - Relative attribute comparisons
   - Grouped observations that share certain factors

2. **Model Implementation**:
   The implementation is handled by the `train_weak_lib` module, which uses configuration files to specify the type of weak supervision and model architecture.

### Usage via Command Line

To train and evaluate a weakly-supervised model, use the `dlib_reproduce_weakly_supervised` tool:

```
dlib_reproduce_weakly_supervised \
  --output_directory=/path/to/output \
  --gin_model_config_dir=/path/to/model/configs \
  --gin_model_config_name=weak_model_config.gin \
  --gin_postprocess_config_glob=/path/to/postprocess/configs/* \
  --gin_evaluation_config_glob=/path/to/evaluation/configs/* \
  --pipeline_seed=0
```

Sources: [bin/dlib_reproduce_weakly_supervised:78-154]()

## Evaluation and Integration

Both semi-supervised and weakly-supervised models integrate with the disentanglement_lib evaluation pipeline, allowing for standardized assessment and comparison with unsupervised methods.

```mermaid
flowchart TD
    subgraph "Model Training"
        semi["train_semi_supervised_lib"]
        weak["train_weak_lib"]
    end
    
    subgraph "Evaluation Pipeline"
        post["postprocess.postprocess_with_gin"]
        vis["visualize_model.visualize"]
        eval["evaluate.evaluate_with_gin"]
        validate["validate.validate_with_gin"]
    end
    
    model["Trained Model"] --> vis
    model --> post
    
    semi --> model
    weak --> model
    
    post -->|"Extracts Representations"| rep["Postprocessed Representations"]
    rep --> eval
    rep --> validate
    
    eval -->|"Produces"| metrics["Evaluation Metrics"]
    validate -->|"Produces"| val_metrics["Validation Metrics"]
    
    metrics --> results["Results JSON"]
    val_metrics --> results
```

Sources: [bin/dlib_reproduce_semi_supervised:152-226](), [bin/dlib_reproduce_weakly_supervised:112-150]()

### Evaluation Process

1. **Visualization**: The trained model's reconstructions, samples, and latent traversals are visualized.
2. **Representation Extraction**: Different representations are extracted from the model and saved to disk.
3. **Metric Computation**: Various disentanglement metrics are computed on the extracted representations.
4. **Validation**: For semi-supervised models, validation metrics are computed using the held-out labeled data.
5. **Results Aggregation**: All evaluation results are aggregated into a single JSON file.

## Comparison Table: Unsupervised vs. Semi-Supervised vs. Weakly-Supervised

| Aspect | Unsupervised | Semi-Supervised | Weakly-Supervised |
|--------|--------------|-----------------|-------------------|
| **Supervision** | None | Small amount of labeled data | Pairs/sequences with known factor changes |
| **Training Module** | `disentanglement_lib.methods.unsupervised` | `disentanglement_lib.methods.semi_supervised` | `disentanglement_lib.methods.weak` |
| **CLI Tool** | `dlib_train` | `dlib_train_semi_supervised` | Uses `dlib_reproduce_weakly_supervised` |
| **Key Hyperparameters** | Model-specific regularization | Number of labeled samples, supervised seed | Weak supervision type |
| **Labeled Data Requirements** | None | Explicit labels for some samples | Partial information about factor changes |

## Summary

Semi-supervised and weakly-supervised models provide alternative approaches to learning disentangled representations by incorporating different forms of supervision. Semi-supervised models use a small amount of labeled data to guide the learning process, while weakly-supervised models use alternative forms of supervision like pairs of observations where specific factors have changed. Both approaches integrate with the disentanglement_lib evaluation pipeline, enabling standardized assessment and comparison with unsupervised methods.

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_reproduce](bin/dlib_reproduce)
- [bin/dlib_reproduce_jmlr](bin/dlib_reproduce_jmlr)

</details>



## Purpose and Scope

This document explains how to train disentanglement models using the disentanglement_lib framework. Training is the first step in the workflow, followed by postprocessing, evaluation, and visualization. This page covers the training process, model architecture, configuration options, and command-line tools for training.

For information about the specific models available, see [Models](#6). For details on evaluation after training, see [Evaluation](#8).

## Training Workflow

The training process in disentanglement_lib follows a configurable workflow that leverages Gin for hyperparameter configuration and TensorFlow for model implementation.

### Training Workflow in disentanglement_lib

```mermaid
flowchart TD
    subgraph TrainingWorkflow["Training Workflow"]
        config["Configuration (Gin)"]
        data["GroundTruthData"]
        model["BaseVAE Model"]
        train["train.py::train_with_gin()"]
        
        config --> train
        data --> train
        model --> train
        train --> trainedModel["Trained Model (TFHub)"]
    end
    
    subgraph CodeEntities["Code Entities"]
        configFiles["disentanglement_lib/config/*.gin"]
        dataClass["disentanglement_lib/data/ground_truth/named_data.py"]
        modelClass["disentanglement_lib/methods/unsupervised/vae.py"]
        trainFunc["disentanglement_lib/methods/unsupervised/train.py"]
    end
    
    config -.-> configFiles
    data -.-> dataClass
    model -.-> modelClass
    train -.-> trainFunc
```

Sources: [README.md:20-26]()

The workflow consists of four key steps:
1. Configure model and training parameters using Gin
2. Create a model instance (e.g., BetaVAE, FactorVAE)
3. Train the model on a ground truth dataset
4. Save the trained model as a TFHub module

## Training Process

The training process is implemented in the `train.py` file in the `disentanglement_lib.methods.unsupervised` module. The central function is `train_with_gin()`, which takes a Gin configuration file and bindings, creates a model, and trains it.

### Training Process Implementation

```mermaid
flowchart TD
    subgraph TrainingProcess["disentanglement_lib.methods.unsupervised.train"]
        trainWithGin["train_with_gin()"]
        train["train()"]
        createModel["create_model()"]
        createTrainingHook["create_training_hook()"]
        runTraining["run_training()"]
        
        trainWithGin --> train
        train --> createModel
        train --> createTrainingHook
        train --> runTraining
    end
    
    subgraph ModelSystem["disentanglement_lib.methods.unsupervised.vae"]
        baseVAE["BaseVAE"]
        betaVAE["BetaVAE"]
        factorVAE["FactorVAE"]
        betaTCVAE["BetaTCVAE"]
        dipVAE["DIP-VAE"]
        
        baseVAE --> betaVAE
        baseVAE --> factorVAE
        baseVAE --> betaTCVAE
        baseVAE --> dipVAE
    end
    
    createModel --> ModelSystem
    runTraining --> modelDir["model_dir (TFHub module)"]
```

Sources: [bin/dlib_reproduce:89-100]()

The key steps in the training process are:
1. Set up the model using the specified Gin configuration
2. Create the model instance based on the model class (e.g., BetaVAE)
3. Create a training hook for monitoring the training process
4. Run the training loop with the specified optimizer
5. Save the trained model to disk

## Model Architecture

The models in disentanglement_lib are based on variational autoencoders (VAEs) with different regularization strategies to promote disentanglement.

### Model Architecture Detail

```mermaid
graph TD
    subgraph ModelArchitecture["disentanglement_lib.methods.unsupervised.vae.BaseVAE"]
        init["__init__()"]
        build["build()"]
        compute["compute_loss()"]
        sample["sample()"]
        reconstruct["reconstruct()"]
        
        init --> encoder["encoder (gaussian_encoder_fn)"]
        init --> decoder["decoder (decoder_fn)"]
        compute --> reconLoss["reconstruction_loss"]
        compute --> regLoss["regularizer_loss"]
    end
    
    subgraph SpecificModels["Specific Model Implementations"]
        beta["BetaVAE::compute_loss()"]
        factor["FactorVAE::compute_loss()"]
        btc["BetaTCVAE::compute_loss()"]
        dip["DIP-VAE::compute_loss()"]
    end
    
    compute --> SpecificModels
```

Sources: [README.md:165-173]()

All models inherit from the `BaseVAE` class, which provides common functionality for encoding and decoding. The specific models differ in how they regularize the latent space:

| Model | Regularization Strategy |
|-------|-------------------------|
| BetaVAE | Uses a fixed weight (beta) on the KL divergence term |
| FactorVAE | Adds a total correlation penalty using a discriminator |
| BetaTCVAE | Decomposes the ELBO to target the total correlation term |
| DIP-VAE I/II | Matches the covariance of the aggregated posterior to the prior |

Each model implements its own `compute_loss()` method that defines how the reconstruction loss and regularization loss are combined.

## Configuration with Gin

disentanglement_lib uses Gin for configuration, allowing for easy modification of hyperparameters without changing the code. Below is an example Gin configuration for training a BetaVAE:

```
# Model
model.model_fn = @beta_vae
beta_vae.beta = 4.0

# Encoder and decoder
encoder.num_latent = 10
decoder.num_channels = 3

# Training
train.batch_size = 64
train.optimizer = @adam
adam.learning_rate = 0.0001
```

Sources: [README.md:92-107]()

## Command-line Tools

disentanglement_lib provides several command-line tools for training models:

### Training Command-line Interface

```mermaid
flowchart TD
    subgraph CLI["Command-Line Interface"]
        dlibTrain["bin/dlib_train"]
        dlibReproduce["bin/dlib_reproduce"]
        dlibWeakly["bin/dlib_train_weakly_supervised"]
        dlibSemi["bin/dlib_train_semi_supervised"]
    end
    
    subgraph Pipeline["Training Pipeline"]
        ginConfig["gin config"]
        modelDir["model_dir"]
        bindings["gin bindings"]
        
        ginConfig --> train["disentanglement_lib.methods.unsupervised.train.train_with_gin()"]
        bindings --> train
        train --> modelDir
    end
    
    dlibTrain --> Pipeline
    dlibReproduce --> reproduce["disentanglement_lib.config.reproduce.train_with_gin()"]
    dlibWeakly --> weakly["disentanglement_lib.methods.weak.train_weakly_supervised()"]
    dlibSemi --> semi["disentanglement_lib.methods.semi.train_semi_supervised()"]
    
    reproduce --> modelDir
    weakly --> modelDir
    semi --> modelDir
```

Sources: [bin/dlib_train](), [bin/dlib_reproduce](), [README.md:284-316]()

The primary command-line tools for training are:

- `dlib_train`: Trains a model with a specified Gin config
  ```
  dlib_train --gin_config=examples/model.gin --model_dir=<model_output_directory>
  ```

- `dlib_reproduce`: Reproduces a model from a study, with optional model index
  ```
  dlib_reproduce --model_num=<model_index> --output_directory=<output>
  ```

- `dlib_train_weakly_supervised`: Trains a weakly-supervised model
- `dlib_train_semi_supervised`: Trains a semi-supervised model

## Training Paradigms

disentanglement_lib supports three training paradigms:

### Unsupervised Training

The primary focus of the library is unsupervised disentanglement, where models are trained without any label information. This includes models like BetaVAE, FactorVAE, BetaTCVAE, and DIP-VAE.

To train an unsupervised model, use either `dlib_train` with a custom configuration or `dlib_reproduce` to reproduce a model from the original study:

```
dlib_reproduce --model_num=<model_index> --output_directory=<output>
```

### Semi-Supervised Training

This paradigm, described in the paper "Disentangling Factors of Variation Using Few Labels", uses a small amount of labeled data to guide the disentanglement process.

To train a semi-supervised model, use:

```
dlib_reproduce_semi_supervised --output_directory=<output> \
   --gin_model_config_dir=<dir> \
   --gin_model_config_name=<name> \
   --num_labelled_samples=<num>
```

### Weakly-Supervised Training

This paradigm, described in the paper "Weakly-Supervised Disentanglement Without Compromises", uses weak supervision signals such as pairs of images with some shared factors.

To train a weakly-supervised model, use:

```
dlib_reproduce_weakly_supervised --output_directory=<output> \
   --gin_model_config_dir=<dir> \
   --gin_model_config_name=<name>
```

Sources: [README.md:284-316]()

Each paradigm has its own training script and configuration options, allowing researchers to explore different approaches to learning disentangled representations.

---

# Page: Unsupervised Training

# Unsupervised Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [disentanglement_lib/methods/unsupervised/vae.py](disentanglement_lib/methods/unsupervised/vae.py)

</details>



This page documents the unsupervised training process in disentanglement_lib, focusing on how to train disentanglement models without using any labeled data. For information about training with partial supervision, see [Semi-Supervised Training](#7.2) or [Weakly-Supervised Training](#7.3).

## Overview of Unsupervised Training

Unsupervised training in disentanglement_lib focuses on learning disentangled representations from unlabeled data using variants of the Variational Autoencoder (VAE) architecture. These approaches rely on different regularization techniques to encourage the model to discover and separate the underlying factors of variation.

```mermaid
flowchart TD
    subgraph Training["Unsupervised Training Process"]
        data["Ground Truth Data"]
        data --> dataLoader["Data Loading"]
        dataLoader --> model["Unsupervised VAE Model"]
        model --> loss["Loss Computation"]
        loss --> optimizer["Optimization"]
        optimizer --> train["Train Step"]
        train --> checkpoint["Model Checkpointing"]
        checkpoint --> tfhub["TFHub Module"]
    end
    
    subgraph Models["Available Models"]
        baseVAE["BaseVAE"] --> betaVAE["BetaVAE"]
        baseVAE --> factorVAE["FactorVAE"]
        baseVAE --> betaTCVAE["BetaTCVAE"]
        baseVAE --> dipVAE["DIP-VAE"]
        baseVAE --> annealedVAE["AnnealedVAE"]
    end
    
    subgraph CLI["Command-Line Interface"]
        dlib_train["dlib_train"]
        gin["Gin Configuration"]
        gin --> dlib_train
        dlib_train --> model
    end
    
    subgraph Results["Training Results"]
        tfhub --> postproc["Postprocessing Step"]
        postproc --> eval["Evaluation Step"]
    end
```

Sources: [README.md:21-27](), [disentanglement_lib/methods/unsupervised/vae.py:16-20]()

## Training Workflow

The unsupervised training workflow consists of the following steps:

1. **Data Loading**: Loading ground truth data like dSprites, Color/Noisy/Scream-dSprites, SmallNORB, Cars3D, or Shapes3D.
2. **Model Instantiation**: Creating an instance of one of the unsupervised VAE models.
3. **Training**: Training the model using the specified optimizer and loss function.
4. **Checkpointing**: Saving model checkpoints during training.
5. **TFHub Module Export**: Exporting the trained model as a TFHub module for later use.

To train a model using the command-line interface:

```
dlib_train --gin_config=examples/model.gin --model_dir=<model_output_directory>
```

Or to reproduce a specific configuration from the original study:

```
dlib_reproduce --model_num=<model_number>
```

Sources: [README.md:98-101](), [README.md:70-80]()

## Model Architecture

All unsupervised models in disentanglement_lib are based on the `BaseVAE` class, which implements a standard Variational Autoencoder with a Gaussian encoder.

```mermaid
classDiagram
    class GaussianEncoderModel {
        +sample_from_latent_distribution()
        +reconstruct()
    }
    
    class BaseVAE {
        +model_fn()
        +gaussian_encoder()
        +decode()
        +regularizer()
    }
    
    class BetaVAE {
        -beta
        +regularizer()
    }
    
    class FactorVAE {
        -gamma
        +model_fn()
    }
    
    class BetaTCVAE {
        -beta
        +regularizer()
    }
    
    class DIPVAE {
        -lambda_od
        -lambda_d_factor
        -dip_type
        +regularizer()
    }
    
    class AnnealedVAE {
        -gamma
        -c_max
        -iteration_threshold
        +regularizer()
    }
    
    GaussianEncoderModel <|-- BaseVAE
    BaseVAE <|-- BetaVAE
    BaseVAE <|-- FactorVAE
    BaseVAE <|-- BetaTCVAE
    BaseVAE <|-- DIPVAE
    BaseVAE <|-- AnnealedVAE
```

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-99]()

### BaseVAE

The `BaseVAE` class implements a basic Gaussian encoder model with the following components:

- **Gaussian Encoder**: Encodes the input data into a probabilistic representation (mean and log variance).
- **Decoder**: Reconstructs the input data from the latent representation.
- **Regularizer**: An abstract method implemented by subclasses to enforce different disentanglement objectives.

The model_fn method creates a TPUEstimator-compatible model function that defines the forward pass, loss computation, and optimization process.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:36-99]()

## Unsupervised VAE Models

### BetaVAE

BetaVAE implements the approach described in "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework". It modifies the standard VAE objective by applying a stronger weight (β) to the KL divergence term.

```
Loss = Reconstruction_Loss + β * KL_Loss
```

The hyperparameter β > 1 constrains the capacity of the latent representation, forcing the model to learn a more efficient encoding.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:135-156]()

### FactorVAE

FactorVAE builds on BetaVAE by adding a total correlation penalty that encourages statistical independence between the dimensions of the latent representation. It achieves this through an adversarial approach:

1. A discriminator network tries to distinguish between samples from the aggregated posterior and samples where the latent dimensions have been independently shuffled.
2. The main network is trained both to reconstruct the inputs and to fool the discriminator.

```
Loss = Reconstruction_Loss + KL_Loss + γ * TC_Loss
```

Where TC_Loss is the total correlation loss estimated using the discriminator.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:202-283]()

### BetaTCVAE

BetaTCVAE directly penalizes the total correlation (TC) term in the KL divergence, which measures the dependence between the latent variables. This approach decomposes the KL divergence into three terms and applies a specific weight to the TC term.

```
Loss = Reconstruction_Loss + KL_Loss + (β-1) * TC
```

By isolating and weighting the TC term, BetaTCVAE provides more direct control over the independence of the learned factors.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:420-439]()

### DIP-VAE

DIP-VAE (Disentangled Inferred Prior VAE) encourages disentanglement by matching the moments of the aggregated posterior to a factorized prior. It penalizes the deviation of the covariance matrix of the encoder outputs from the identity matrix.

```
Loss = Reconstruction_Loss + KL_Loss + Covariance_Regularizer
```

The covariance regularizer applies different weights to diagonal and off-diagonal elements of the covariance matrix, penalizing correlations between different latent dimensions.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:331-371]()

### AnnealedVAE

AnnealedVAE gradually increases the capacity of the latent bottleneck during training. This encourages the model to first capture the most important factors of variation and then progressively incorporate more nuanced factors.

```
Loss = Reconstruction_Loss + γ * |KL_Loss - C|
```

Where C is the capacity that increases linearly from 0 to a maximum value over a specified number of iterations.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:174-199](), [disentanglement_lib/methods/unsupervised/vae.py:159-171]()

## Training Configuration

Training is configured using the Gin configuration framework, which allows for flexible specification of hyperparameters and model settings without changing the code.

### Example Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| vae.beta | Weight of KL term in BetaVAE | 4.0 |
| factor_vae.gamma | Weight of TC term in FactorVAE | 10.0 |
| beta_tc_vae.beta | Weight of TC term in BetaTCVAE | 6.0 |
| dip_vae.lambda_od | Weight for off-diagonal terms in DIP-VAE | 2.0 |
| dip_vae.lambda_d_factor | Factor for diagonal terms in DIP-VAE | 1.0 |
| annealed_vae.gamma | Weight of capacity term in AnnealedVAE | 1.0 |
| annealed_vae.c_max | Maximum capacity in AnnealedVAE | 25.0 |
| annealed_vae.iteration_threshold | Iterations to reach max capacity | 100000 |

Sources: [disentanglement_lib/methods/unsupervised/vae.py:139-152](), [disentanglement_lib/methods/unsupervised/vae.py:206-214](), [disentanglement_lib/methods/unsupervised/vae.py:424-435](), [disentanglement_lib/methods/unsupervised/vae.py:335-354](), [disentanglement_lib/methods/unsupervised/vae.py:178-194]()

## Training Process Details

```mermaid
flowchart TD
    subgraph TrainingLoop["Training Loop"]
        features["Input Features"]
        features --> encoder["Gaussian Encoder"]
        encoder --> zMean["z_mean"]
        encoder --> zLogvar["z_logvar"]
        zMean --> sampling["Sampling"]
        zLogvar --> sampling
        sampling --> zSampled["z_sampled"]
        zSampled --> decoder["Decoder"]
        decoder --> reconstructions["Reconstructions"]
        
        features --> recLoss["Reconstruction Loss"]
        reconstructions --> recLoss
        
        zMean --> klLoss["KL Loss"]
        zLogvar --> klLoss
        
        recLoss --> totalLoss["Total Loss"]
        klLoss --> regularizer["Model-specific Regularizer"]
        regularizer --> totalLoss
        
        totalLoss --> optimizer["Optimizer"]
        optimizer --> update["Update Model Parameters"]
    end
```

The unsupervised training process follows these steps:

1. **Forward Pass**:
   - The input data is passed through the Gaussian encoder to obtain the mean and log variance of the latent representation.
   - Latent variables are sampled from the resulting distribution.
   - The decoder reconstructs the input from the sampled latent variables.

2. **Loss Computation**:
   - Reconstruction loss measures how well the model reconstructs the input.
   - KL loss promotes similarity between the latent distribution and a standard normal prior.
   - Model-specific regularizers enforce different disentanglement objectives.

3. **Optimization**:
   - The optimizer updates the model parameters to minimize the total loss.
   - For FactorVAE, separate optimization steps are performed for the main model and the discriminator.

Sources: [disentanglement_lib/methods/unsupervised/vae.py:39-81](), [disentanglement_lib/methods/unsupervised/vae.py:217-274]()

## Training Results and Outputs

Upon completion of training, the following outputs are generated:

1. **TensorFlow Checkpoints**: Saved in the `tf_checkpoint` subdirectory of the output folder.
2. **TFHub Module**: The trained model saved as a reusable module in the `tfhub` subdirectory.
3. **Configuration Records**: The operative Gin configuration saved in both Gin and JSON formats.
4. **Training Metrics**: Logged metrics such as reconstruction loss, KL divergence, and total loss.

These outputs can be used for subsequent steps in the disentanglement pipeline, such as postprocessing and evaluation.

Sources: [README.md:138-147]()

## Practical Tips

- **Hyperparameter Selection**: Different models and hyperparameters lead to different disentanglement properties. Consider using the provided sweep configurations to explore various settings.
- **Resource Requirements**: Training these models can be computationally intensive. Consider using TPU support for faster training.
- **Evaluation**: Use the provided disentanglement metrics (see [Evaluation](#8)) to assess the quality of the learned representations.
- **Visualization**: Inspect the learned representations visually using the `dlib_visualize_model` tool to ensure meaningful disentanglement.

Sources: [README.md:70-91](), [README.md:136-137]()

---

# Page: Semi-Supervised Training

# Semi-Supervised Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_reproduce_semi_supervised](bin/dlib_reproduce_semi_supervised)
- [bin/dlib_train_semi_supervised](bin/dlib_train_semi_supervised)

</details>



## Purpose and Scope

This document describes the semi-supervised training approach in DisentanglementLib. Semi-supervised training leverages a small amount of labeled data alongside unlabeled data to improve disentanglement in representation learning. This approach bridges the gap between unsupervised methods (see [Unsupervised Training](#7.1)) and fully supervised approaches.

## Overview of Semi-Supervised Training

Semi-supervised learning in the context of disentanglement uses labeled examples to guide the learning process toward representations where specific latent dimensions correspond to known factors of variation. This approach can significantly improve disentanglement quality with relatively few labeled examples.

```mermaid
flowchart TD
    subgraph "Semi-Supervised Training Framework"
        unsupData["Unsupervised Data\n(Large Amount)"]
        supData["Supervised Data\n(Small Amount)"]
        model["Semi-Supervised Model"]
        loss["Combined Loss Function"]
        rep["Disentangled Representation"]
        
        unsupData --> model
        supData --> model
        model --> loss
        loss --> model
        model --> rep
    end
    
    subgraph "Configuration Parameters"
        seed["supervised_data_seed"]
        samples["num_labelled_samples"]
        percentage["train_percentage"]
        labeller["labeller_fn"]
    end
    
    Configuration --> model
    Configuration --> supData
```

Sources: [bin/dlib_train_semi_supervised:17-24](), [bin/dlib_reproduce_semi_supervised:17-32]()

## Implementation Architecture

The semi-supervised training implementation in DisentanglementLib is centered around the `train_semi_supervised_lib` module. This module provides functions to train models with both labeled and unlabeled data.

```mermaid
classDiagram
    class train_semi_supervised_lib {
        +train_with_gin(output_directory, overwrite, gin_configs, gin_bindings)
    }
    
    class dlib_train_semi_supervised {
        +main()
    }
    
    class dlib_reproduce_semi_supervised {
        +main()
    }
    
    dlib_train_semi_supervised --> train_semi_supervised_lib: uses
    dlib_reproduce_semi_supervised --> train_semi_supervised_lib: uses
```

Sources: [bin/dlib_train_semi_supervised:24](), [bin/dlib_reproduce_semi_supervised:28]()

## Key Parameters

Semi-supervised training requires several specific parameters that control how labeled data is used:

| Parameter | Description |
|-----------|-------------|
| `supervised_data_seed` | Random seed for generating/selecting the supervised data |
| `num_labelled_samples` | Number of labeled samples to use in training |
| `train_percentage` | Percentage of data to use for training (vs. validation) |
| `labeller_fn` | Function that specifies how labels are generated |

These parameters can be set via Gin bindings when using the command-line tools.

Sources: [bin/dlib_reproduce_semi_supervised:103-111]()

## Command-Line Tools

DisentanglementLib provides two primary command-line tools for semi-supervised training:

### dlib_train_semi_supervised

A simple tool focused solely on training a semi-supervised model. It takes configuration parameters through Gin and produces a trained model.

```mermaid
flowchart LR
    config["Gin Configuration"] --> train["dlib_train_semi_supervised"]
    train --> model["Trained Model"]
```

Sources: [bin/dlib_train_semi_supervised:1-57]()

### dlib_reproduce_semi_supervised

A comprehensive pipeline tool that handles the complete workflow from training through evaluation:

```mermaid
flowchart TD
    config["Gin Configuration"] --> reproduce["dlib_reproduce_semi_supervised"]
    
    subgraph "Pipeline Stages"
        train["Train Model"] --> vis["Visualize Model"]
        vis --> post["Postprocess Representations"]
        post --> validate["Validate"]
        post --> evaluate["Evaluate"]
        evaluate --> aggregate["Aggregate Results"]
    end
    
    reproduce --> Pipeline
```

Sources: [bin/dlib_reproduce_semi_supervised:1-229]()

## Workflow

The semi-supervised training workflow involves several steps, which are automated by the `dlib_reproduce_semi_supervised` tool:

1. **Training**: Train a model using both unsupervised and supervised data
2. **Visualization**: Generate visualizations of the model outputs
3. **Representation Extraction**: Extract different representations of the data
4. **Validation**: Apply validation metrics using the supervised data
5. **Evaluation**: Compute evaluation metrics on the extracted representations
6. **Result Aggregation**: Combine all results into a single JSON file

```mermaid
flowchart TB
    subgraph "Semi-Supervised Training Workflow"
        direction TB
        
        subgraph "Data Preparation"
            unsupData["Unsupervised Data"]
            supData["Supervised Data\n(Selected via labeller_fn)"]
        end
        
        subgraph "Model Training"
            input["Input Images"]
            encoder["Encoder"]
            latent["Latent Representation"]
            decoder["Decoder"]
            recon["Reconstructed Images"]
            supLoss["Supervised Loss Component"]
            unsupLoss["Unsupervised Loss Component"]
            totalLoss["Total Loss"]
            
            input --> encoder
            encoder --> latent
            latent --> decoder
            decoder --> recon
            recon --> unsupLoss
            input --> unsupLoss
            latent --> supLoss
            supData --> supLoss
            supLoss --> totalLoss
            unsupLoss --> totalLoss
        end
        
        subgraph "Evaluation & Visualization"
            extract["Extract Representations"]
            metrics["Compute Metrics"]
            validate["Validation Metrics"]
            vizModel["Visualize Model"]
        end
        
        Data --> Model
        Model --> Evaluation
    end
```

Sources: [bin/dlib_reproduce_semi_supervised:93-123](), [bin/dlib_reproduce_semi_supervised:152-225]()

## Random Seed Management

The semi-supervised training pipeline carefully manages random seeds to ensure reproducibility while maintaining proper randomization across different steps:

1. A pipeline-level random seed (`pipeline_seed`) seeds a random number generator
2. This generator produces seeds for model training, unsupervised data, etc.
3. The supervised data has a fixed seed (`supervised_seed`) to ensure consistent supervision across models

This approach ensures that different models can be fairly compared using the same supervised data, while still incorporating randomness in other aspects of training.

Sources: [bin/dlib_reproduce_semi_supervised:80-89](), [bin/dlib_reproduce_semi_supervised:103-111]()

## Configuration with Gin

Semi-supervised training leverages Gin for configuration management. Key configuration options include:

1. **Model configuration**: Architecture, hyperparameters, etc.
2. **Supervision parameters**: Number of labeled samples, labeler function, etc.
3. **Postprocessing configuration**: How representations are extracted
4. **Evaluation configuration**: Which metrics to compute

When using `dlib_reproduce_semi_supervised`, separate Gin configuration files can be specified for each stage of the pipeline.

Sources: [bin/dlib_train_semi_supervised:36-40](), [bin/dlib_reproduce_semi_supervised:46-60]()

## Integration with Evaluation

The semi-supervised approach includes two types of evaluation:

1. **Validation**: Uses the same supervised data seed to ensure fair comparison across models. This is particularly important for metrics that require some labeled data.

2. **Testing**: Uses standard unsupervised metrics with different random seeds to assess general disentanglement quality.

Results from both types of evaluation are aggregated into a single JSON file for easy comparison.

Sources: [bin/dlib_reproduce_semi_supervised:169-197](), [bin/dlib_reproduce_semi_supervised:201-225]()

## Practical Usage

To train a semi-supervised model:

1. Use `dlib_train_semi_supervised` with appropriate Gin configuration
2. Specify the number of labeled samples and labeler function
3. Set the supervised data seed for reproducibility
4. Alternatively, use `dlib_reproduce_semi_supervised` for an end-to-end pipeline

Example command:

```bash
dlib_train_semi_supervised \
  --model_dir=/path/to/output \
  --gin_file_name=semi_supervised_vae.gin \
  --gin_bindings="model.num_labelled_samples=100" \
  --gin_bindings="model.supervised_data_seed=42" \
  --gin_bindings="labeller.labeller_fn=@labeller.make_labeller"
```

Sources: [bin/dlib_train_semi_supervised:45-57](), [bin/dlib_reproduce_semi_supervised:103-111]()

---

# Page: Weakly-Supervised Training

# Weakly-Supervised Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_reproduce_weakly_supervised](bin/dlib_reproduce_weakly_supervised)

</details>



## Purpose and Scope

This document describes the weakly-supervised training functionality in the disentanglement_lib framework. Weakly-supervised training represents an intermediate approach between unsupervised learning ([Unsupervised Training](#7.1)) and semi-supervised learning ([Semi-Supervised Training](#7.2)), where the model is provided with limited, indirect, or imprecise forms of supervision during training.

## Overview of Weakly-Supervised Learning

Weakly-supervised disentanglement leverages partial or indirect supervision signals to guide the learning of disentangled representations. Unlike fully supervised approaches that require comprehensive labeling of factors of variation, weakly-supervised methods can work with limited supervision such as:

- Paired observations where only some factors change
- Group-level annotations rather than instance-level labels
- Partial labels for only some of the factors
- Binary similarity/dissimilarity constraints between examples

```mermaid
flowchart TD
    subgraph "Supervision Spectrum"
        U["Unsupervised Learning
        (No labels required)"] --> W["Weakly-Supervised Learning
        (Limited/indirect supervision)"] --> S["Semi-Supervised Learning
        (Some labeled examples)"] --> F["Fully Supervised Learning
        (Complete labeling)"]
    end
    
    style U fill:white,stroke:black
    style W fill:white,stroke:black
    style S fill:white,stroke:black
    style F fill:white,stroke:black
```

Sources: [bin/dlib_reproduce_weakly_supervised:17-19]()

## Weakly-Supervised Training Pipeline

The library implements a complete pipeline for training, evaluating, and visualizing weakly-supervised disentanglement models:

```mermaid
flowchart TD
    subgraph "Weakly-Supervised Pipeline"
        direction TB
        conf["Configuration
        (Gin configs & bindings)"] --> |"Configure"| train["Model Training
        train_weak_lib.train_with_gin()"]
        
        train --> viz["Visualization
        visualize_model.visualize()"]
        
        train --> extract["Representation Extraction
        postprocess.postprocess_with_gin()"]
        
        extract --> evaluate["Evaluation
        evaluate.evaluate_with_gin()"]
        
        viz --> results["Results & Analysis"]
        evaluate --> results
    end
    
    style conf fill:white,stroke:black
    style train fill:white,stroke:black
    style viz fill:white,stroke:black
    style extract fill:white,stroke:black
    style evaluate fill:white,stroke:black
    style results fill:white,stroke:black
```

Sources: [bin/dlib_reproduce_weakly_supervised:94-150]()

## Key Components

### Command-Line Interface

The primary entry point for weakly-supervised training is the `dlib_reproduce_weakly_supervised` command-line tool, which orchestrates the complete weakly-supervised training and evaluation pipeline.

### Supervision Parameters

The weakly-supervised training approach accepts several key parameters to control the supervision process:

| Parameter | Description |
|-----------|-------------|
| `supervised_seed` | Random seed for generating supervised data, ensuring reproducibility |
| `num_labelled_samples` | Number of samples with weak supervision |
| `train_percentage` | Percentage of data to use for training (vs. validation/testing) |
| `labeller_fn` | Function that generates weak supervision signals |

Sources: [bin/dlib_reproduce_weakly_supervised:68-75]()

### Random Seed Management

The weakly-supervised pipeline implements careful management of random seeds to ensure reproducibility while maintaining appropriate randomization across different components:

```mermaid
flowchart TD
    subgraph "Random Seed Architecture"
        direction TB
        master["pipeline_seed
        (Master random seed)"] --> |"Derives"| model["Model Training Seed"]
        master --> |"Derives"| post["Postprocessing Seed"] 
        master --> |"Derives"| eval["Evaluation Seed"]
        
        fixed["supervised_seed
        (Fixed supervision seed)"] --> |"Controls"| sup["Supervised Data Generation"]
    end
    
    style master fill:white,stroke:black
    style model fill:white,stroke:black
    style post fill:white,stroke:black
    style eval fill:white,stroke:black
    style fixed fill:white,stroke:black
    style sup fill:white,stroke:black
```

The pipeline uses a primary random seed (`pipeline_seed`) to derive separate seeds for model training, postprocessing, and evaluation. A separate fixed seed (`supervised_seed`) is used for generating the supervision signals, ensuring consistent supervised data across different model configurations.

Sources: [bin/dlib_reproduce_weakly_supervised:78-87]()

## Implementation Details

### Training Process

The weakly-supervised training process is implemented in `train_weak_lib.train_with_gin()`, which takes model configuration files and bindings to control training parameters.

The key aspects of the training implementation include:
- Loading and preprocessing the dataset
- Generating weak supervision signals using the specified `labeller_fn`
- Building and training the model with appropriate loss functions
- Saving the trained model and its configurations

Sources: [bin/dlib_reproduce_weakly_supervised:94-107]()

### Model Visualization

After training, the pipeline automatically generates visualizations of the model's reconstructions, samples, and latent space traversals using the `visualize_model.visualize()` function.

Sources: [bin/dlib_reproduce_weakly_supervised:112-114]()

### Representation Extraction

The pipeline extracts representations from the trained model using different postprocessing configurations, specified by Gin config files matched by the `gin_postprocess_config_glob` pattern:

```mermaid
flowchart LR
    subgraph "Representation Extraction"
        model["Trained Model"] --> |"Extract features"| rep1["Representation 1"]
        model --> |"Extract features"| rep2["Representation 2"]
        model --> |"Extract features"| repN["Representation N"]
        
        config["Postprocessing Configs
        (*.gin files)"] --> |"Configure"| extract["postprocess.postprocess_with_gin()"]
        
        extract --> rep1
        extract --> rep2
        extract --> repN
    end
    
    style model fill:white,stroke:black
    style rep1 fill:white,stroke:black
    style rep2 fill:white,stroke:black
    style repN fill:white,stroke:black
    style config fill:white,stroke:black
    style extract fill:white,stroke:black
```

Sources: [bin/dlib_reproduce_weakly_supervised:116-127]()

### Evaluation

The extracted representations are evaluated using various disentanglement metrics, which are specified through Gin config files matched by the `gin_evaluation_config_glob` pattern.

Sources: [bin/dlib_reproduce_weakly_supervised:129-150]()

## Usage Guide

### Command-Line Arguments

The `dlib_reproduce_weakly_supervised` tool accepts the following command-line arguments:

| Argument | Description |
|----------|-------------|
| `--output_directory` | Directory to store all outputs (model, visualizations, metrics, etc.) |
| `--model_dir` | (Optional) Directory with a pre-trained model (skips training if provided) |
| `--gin_bindings` | Additional Gin parameter bindings (can specify multiple) |
| `--gin_model_config_dir` | Directory containing model configuration files |
| `--gin_model_config_name` | Filename of the model configuration |
| `--gin_postprocess_config_glob` | Glob pattern for postprocessing configuration files |
| `--gin_evaluation_config_glob` | Glob pattern for evaluation configuration files |
| `--gin_validation_config_glob` | Glob pattern for validation configuration files |
| `--pipeline_seed` | Random seed for the overall pipeline |
| `--eval_seed` | Random seed for evaluation |
| `--overwrite` | Whether to overwrite existing output files |
| `--supervised_seed` | Random seed for generating supervised data |
| `--num_labelled_samples` | Number of samples with weak supervision |
| `--train_percentage` | Percentage of data to use for training |
| `--labeller_fn` | Function for generating weak supervision signals |

Sources: [bin/dlib_reproduce_weakly_supervised:35-75]()

### Example Usage

```bash
dlib_reproduce_weakly_supervised \
  --output_directory=/path/to/output \
  --gin_model_config_dir=/path/to/configs \
  --gin_model_config_name=weak_vae.gin \
  --gin_postprocess_config_glob=/path/to/postprocess/*.gin \
  --gin_evaluation_config_glob=/path/to/metrics/*.gin \
  --pipeline_seed=0 \
  --supervised_seed=0 \
  --num_labelled_samples=1000 \
  --train_percentage=0.8 \
  --labeller_fn=group_labeller
```

## Integration with Other Components

The weakly-supervised training module integrates with other components of the disentanglement_lib framework:

```mermaid
flowchart TD
    subgraph "System Integration"
        direction TB
        weak["methods.weak
        (Weakly-Supervised Module)"] --> eval["evaluation
        (Evaluation Metrics)"]
        
        weak --> viz["visualize
        (Visualization Tools)"]
        
        weak --> post["postprocessing
        (Representation Extraction)"]
        
        data["datasets
        (Ground Truth Data)"] --> weak
        
        config["configuration
        (Gin Config System)"] --> |"Configures"| weak
    end
    
    style weak fill:white,stroke:black
    style eval fill:white,stroke:black
    style viz fill:white,stroke:black
    style post fill:white,stroke:black
    style data fill:white,stroke:black
    style config fill:white,stroke:black
```

Sources: [bin/dlib_reproduce_weakly_supervised:27-32]()

## Key Differences from Other Training Approaches

| Feature | Unsupervised | Weakly-Supervised | Semi-Supervised |
|---------|--------------|-------------------|-----------------|
| Supervision | No labels required | Indirect/limited supervision | Direct labels for subset of data |
| Typical Signals | None | Pairwise constraints, group-level annotations | Explicit factor labels |
| Implementation | `methods.unsupervised` | `methods.weak` | `methods.semi` |
| Example Use Case | Discovering factors from raw data | Learning with limited annotations | Leveraging small labeled datasets |

Sources: [bin/dlib_reproduce_weakly_supervised:17-18]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_evaluate](bin/dlib_evaluate)
- [disentanglement_lib/evaluation/evaluate.py](disentanglement_lib/evaluation/evaluate.py)
- [disentanglement_lib/visualize/visualize_irs.py](disentanglement_lib/visualize/visualize_irs.py)

</details>



This page documents the evaluation system in `disentanglement_lib`, which provides standardized protocols and metrics for assessing the quality of learned disentangled representations. The evaluation system enables researchers to quantitatively compare different disentanglement methods using a consistent set of metrics.

For information about training models to be evaluated, see [Training](#7). For visualization of evaluation results, see [Visualization](#9).

## Overview of the Evaluation System

The evaluation system in `disentanglement_lib` is designed to:

1. Load a trained representation model
2. Apply various disentanglement metrics to measure its quality
3. Save evaluation results for comparison and analysis

The system supports multiple evaluation metrics that assess different aspects of disentanglement, including:

- Factor VAE score
- Disentanglement, Completeness, and Informativeness (DCI)
- Mutual Information Gap (MIG)
- Separated Attribute Predictability (SAP) score
- Interventional Robustness Score (IRS)
- And several others

```mermaid
flowchart TD
    subgraph "Evaluation System"
        eval["evaluate.py"]
        
        subgraph "Metrics"
            factorVAE["factor_vae.py"]
            dci["dci.py"]
            mig["mig.py"]
            sap["sap_score.py"]
            irs["irs.py"]
            betaVAE["beta_vae.py"]
            downstream["downstream_task.py"]
            unsupervised["unsupervised_metrics.py"]
        end
        
        eval -->|"uses"| Metrics
    end
    
    model["Trained Model (TFHub Module)"] -->|"input"| eval
    dataset["Ground Truth Data"] -->|"input"| eval
    eval -->|"output"| results["Evaluation Results"]
```

Sources: [disentanglement_lib/evaluation/evaluate.py:16-162]()

## Evaluation Process

The evaluation process begins with a trained model that has been saved as a TFHub module. The system loads this model, extracts the representation function, and applies various metrics to assess the quality of the disentangled representation.

```mermaid
sequenceDiagram
    participant CLI as "Command-Line Interface"
    participant Eval as "evaluate.py"
    participant Model as "TFHub Module"
    participant Dataset as "Ground Truth Data"
    participant Metrics as "Evaluation Metrics"
    participant Results as "Results Directory"
    
    CLI->>Eval: Call with model_dir, output_dir
    Eval->>Eval: Parse gin configuration
    Eval->>Dataset: Load ground truth data
    Eval->>Model: Load representation function
    Eval->>Metrics: Call evaluation_fn with dataset and representation
    Metrics->>Eval: Return metrics results
    Eval->>Results: Save results to output directory
    Eval-->>CLI: Return
```

Sources: [disentanglement_lib/evaluation/evaluate.py:76-151](), [bin/dlib_evaluate:17-63]()

### Core Evaluation Function

The core evaluation function loads a representation from a TFHub module and computes metrics using a specified evaluation function:

```python
@gin.configurable(
    "evaluation", blacklist=["model_dir", "output_dir", "overwrite"])
def evaluate(model_dir,
             output_dir,
             overwrite=False,
             evaluation_fn=gin.REQUIRED,
             random_seed=gin.REQUIRED,
             name=""):
```

The function requires:
- `model_dir`: Directory containing the trained model
- `output_dir`: Directory to save evaluation results
- `evaluation_fn`: Function that computes metrics (specified via gin config)
- `random_seed`: Seed for reproducibility

Sources: [disentanglement_lib/evaluation/evaluate.py:75-151]()

## Evaluation Metrics

`disentanglement_lib` provides a comprehensive set of evaluation metrics for assessing different aspects of disentangled representations:

| Metric | Description | File |
|--------|-------------|------|
| Factor VAE Score | Measures disentanglement based on a classifier trained to identify the fixed factor | `factor_vae.py` |
| DCI | Evaluates Disentanglement, Completeness, and Informativeness | `dci.py` |
| MIG | Mutual Information Gap, measures information content | `mig.py` |
| SAP Score | Separated Attribute Predictability, measures predictability of factors | `sap_score.py` |
| IRS | Interventional Robustness Score, measures causal effects | `irs.py` |
| Beta VAE | Based on the Beta-VAE framework | `beta_vae.py` |
| Downstream Task | Evaluates usefulness for downstream tasks | `downstream_task.py` |
| Unsupervised Metrics | Metrics that don't require ground truth data | `unsupervised_metrics.py` |

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        Supervised --> factorVAE["Factor VAE Score"]
        Supervised --> dci["DCI"]
        Supervised --> mig["MIG"]
        Supervised --> sap["SAP Score"]
        Supervised --> irs["IRS"]
        Supervised --> betaVAE["Beta VAE Score"]
        
        Downstream --> dt["Downstream Task"]
        Downstream --> rdt["Reduced Downstream Task"]
        Downstream --> sdt["Strong Downstream Task"]
        
        Unsupervised --> um["Unsupervised Metrics"]
    end
    
    RepFunction["Representation Function"] -->|"input to"| Supervised
    RepFunction -->|"input to"| Downstream
    RepFunction -->|"input to"| Unsupervised
    
    GT["Ground Truth Data"] -->|"input to"| Supervised
    GT -->|"input to"| Downstream
```

Sources: [disentanglement_lib/evaluation/evaluate.py:27-38]()

## Command-Line Interface

The `dlib_evaluate` tool provides a command-line interface for evaluating trained models:

```
dlib_evaluate --input_dir=PATH_TO_MODEL --output_dir=PATH_TO_SAVE_RESULTS \
    --gin_config=PATH_TO_GIN_CONFIG [--gin_bindings=...]
```

The tool supports two modes of operation:

1. **Single Evaluation**: Applies a single metric using specified gin config and bindings
2. **Multiple Evaluations**: Uses the `--gin_evaluation_config_glob` flag to apply multiple metrics defined in separate gin config files

Sources: [bin/dlib_evaluate:17-63]()

## Using the Evaluation System

### Basic Usage

To evaluate a model with a specific metric:

1. Prepare a gin configuration file that specifies the evaluation metric to use
2. Run the evaluation command:

```bash
dlib_evaluate --input_dir=/path/to/model --output_dir=/path/to/results \
    --gin_config=evaluation_config.gin
```

### Multiple Metrics

To evaluate a model with multiple metrics:

1. Create separate gin config files for each metric
2. Run the evaluation command with the glob pattern:

```bash
dlib_evaluate --input_dir=/path/to/model --output_dir=/path/to/results \
    --gin_evaluation_config_glob="configs/metrics/*.gin"
```

This will create subdirectories for each metric in the output directory.

Sources: [bin/dlib_evaluate:42-59]()

## Metric Visualization

Some metrics, such as the Interventional Robustness Score (IRS), provide visualization tools to help interpret the results. For example, the IRS visualization shows the interventional effects between latent variables and ground truth factors.

```mermaid
graph TD
    subgraph "IRS Visualization"
        visIRS["visualize_irs.py"]
        visIRS -->|"generates"| intervEffect["Interventional Effect Matrix"]
        visIRS -->|"calculates"| scoreMatrix["Disentanglement Score Matrix"]
    end
    
    genFactors["Ground Truth Factors"] -->|"input"| visIRS
    latents["Latent Representations"] -->|"input"| visIRS
    visIRS -->|"outputs"| plots["Visualization Plots"]
```

The visualization helps researchers understand how changes in ground truth factors affect the latent representation, which is a key aspect of disentanglement.

Sources: [disentanglement_lib/visualize/visualize_irs.py:16-147]()

## Implementation Details

### Representation Function

The evaluation system extracts the representation function from the trained model using TensorFlow Hub:

```python
with hub.eval_function_for_module(module_path) as f:
    def _representation_function(x):
        """Computes representation vector for input images."""
        output = f(dict(images=x), signature="representation", as_dict=True)
        return np.array(output["default"])
```

This function is then passed to the evaluation metrics to compute the disentanglement scores.

Sources: [disentanglement_lib/evaluation/evaluate.py:120-125]()

### Results Management

The evaluation results are saved to the output directory, along with the elapsed time:

```python
results_dict["elapsed_time"] = time.time() - experiment_timer
results.update_result_directory(results_dir, "evaluation", results_dict,
                              original_results_dir)
```

This enables consistent tracking and comparison of results across different models and metrics.

Sources: [disentanglement_lib/evaluation/evaluate.py:146-151]()

## Integration with Other Components

The evaluation system integrates with other components of the `disentanglement_lib`:

```mermaid
flowchart TD
    subgraph "DisentanglementLib"
        Training -->|"produces"| Model
        Model -->|"input to"| Evaluation
        Evaluation -->|"produces"| Results
        Results -->|"input to"| Visualization
        Results -->|"input to"| Analysis
    end
    
    subgraph "Evaluation System Components"
        eval["evaluate.py"]
        metrics["Metrics Modules"]
        cli["dlib_evaluate"]
        
        cli -->|"calls"| eval
        eval -->|"uses"| metrics
    end
```

The evaluation system is designed to work with models trained using the library's training infrastructure and produces results that can be visualized and analyzed using other components.

Sources: [disentanglement_lib/evaluation/evaluate.py:16-162](), [bin/dlib_evaluate:17-63]()

---

# Page: Factor VAE Score

# Factor VAE Score

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/metrics/factor_vae.py](disentanglement_lib/evaluation/metrics/factor_vae.py)
- [disentanglement_lib/evaluation/metrics/utils.py](disentanglement_lib/evaluation/metrics/utils.py)

</details>



The Factor VAE Score is a quantitative metric for evaluating the quality of disentanglement in learned representations. It measures how well a representation model has separated the underlying factors of variation in the data. This page covers the implementation, algorithm, and usage of the Factor VAE Score metric as implemented in the DisentanglementLib.

For information about other disentanglement metrics, see [DCI Metric](#8.2), [MIG Metric](#8.3), [SAP Score](#8.4), and [IRS Metric](#8.5).

## Overview

The Factor VAE Score was introduced in the paper "Disentangling by Factorising" and is designed to quantify how well each dimension of a learned representation captures a single factor of variation in the ground truth data. The intuition behind this metric is that a perfectly disentangled representation should have each dimension varying with exactly one ground truth factor while being invariant to changes in other factors.

The metric implements a simple classifier-based approach to measure disentanglement by testing if each representation dimension responds primarily to changes in a single ground truth factor.

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:16-19]()

## Algorithm

The Factor VAE Score is computed through the following process:

1. Compute global variances for each dimension of the representation to standardize the evaluation
2. Prune dimensions that have collapsed to the prior distribution (inactive dimensions)
3. Generate a training set by:
   - Randomly selecting a ground truth factor to keep fixed
   - Sampling batches of observations where that factor is fixed
   - Computing representations for these observations
   - Finding which representation dimension has the smallest variance (indicating sensitivity to the fixed factor)
4. Train a simple classifier that predicts which ground truth factor was fixed based on which representation dimension has minimum variance
5. Evaluate the classifier on a separate test set

The final score is the classification accuracy, which measures how well the representation dimensions correspond to individual factors of variation.

### Factor VAE Score Algorithm Diagram

```mermaid
flowchart TD
    A["compute_factor_vae()"] --> B["1. Compute Global Variances"]
    B --> C["2. Prune Inactive Dimensions"]
    C --> D["3. Generate Training Batches"]
    D --> E["4. Train Simple Classifier"]
    E --> F["5. Evaluate Classifier"]
    F --> G["Return Scores Dictionary"]
    
    B -- "Uses" --> B1["_compute_variances()"]
    C -- "Uses" --> C1["_prune_dims()"]
    D -- "Uses" --> D1["_generate_training_batch()"]
    D1 -- "Uses" --> D2["_generate_training_sample()"]
    B1 -- "Uses" --> U["utils.obtain_representation()"]
```

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:34-100]()

## Implementation Details

The Factor VAE Score is implemented in the `compute_factor_vae` function which takes the following parameters:

- `ground_truth_data`: Source of ground truth data with known factors
- `representation_function`: Function that maps observations to representations
- `random_state`: Random state for reproducibility
- `batch_size`: Number of points used for each training sample
- `num_train`: Number of points for training the classifier
- `num_eval`: Number of points for evaluating the classifier
- `num_variance_estimate`: Number of points to estimate global variances

The implementation follows these key steps:

### Process of Computing Factor VAE Score

```mermaid
sequenceDiagram
    participant GTDATA as "GroundTruthData"
    participant COMPUTE as "compute_factor_vae()"
    participant REPFUNC as "Representation Function"
    participant VARIANCE as "_compute_variances()"
    participant PRUNE as "_prune_dims()"
    participant TRAINER as "_generate_training_batch()"
    participant SAMPLE as "_generate_training_sample()"
    
    COMPUTE->>VARIANCE: Compute global variances
    VARIANCE->>GTDATA: Sample observations
    GTDATA-->>VARIANCE: Return observations
    VARIANCE->>REPFUNC: Get representations
    REPFUNC-->>VARIANCE: Return representations
    VARIANCE-->>COMPUTE: Return variances
    
    COMPUTE->>PRUNE: Prune inactive dimensions
    PRUNE-->>COMPUTE: Return active dimensions
    
    COMPUTE->>TRAINER: Generate training batch
    TRAINER->>SAMPLE: Generate samples
    SAMPLE->>GTDATA: Sample factors
    GTDATA-->>SAMPLE: Return factors with one fixed
    SAMPLE->>GTDATA: Get observations from factors
    GTDATA-->>SAMPLE: Return observations
    SAMPLE->>REPFUNC: Compute representations
    REPFUNC-->>SAMPLE: Return representations
    SAMPLE->>SAMPLE: Find dimension with minimum variance
    SAMPLE-->>TRAINER: Return (factor_index, argmin)
    TRAINER-->>COMPUTE: Return votes matrix
    
    COMPUTE->>COMPUTE: Train classifier (argmax of votes)
    COMPUTE->>TRAINER: Generate evaluation batch
    TRAINER-->>COMPUTE: Return evaluation votes
    COMPUTE->>COMPUTE: Compute accuracies
```

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:34-100](), [disentanglement_lib/evaluation/metrics/factor_vae.py:137-200]()

### Key Helper Functions

1. `_compute_variances`: Calculates the variance for each dimension of the representation across a batch of observations.
   - Used to standardize the variance comparisons

2. `_prune_dims`: Identifies and removes inactive dimensions (those that have collapsed to the prior).
   - Inactive dimensions are those with variance below a threshold

3. `_generate_training_sample`: Creates a single training sample by:
   - Selecting a random factor to keep fixed
   - Generating observations with that factor fixed
   - Computing which representation dimension has minimum variance

4. `_generate_training_batch`: Generates multiple training samples to build a votes matrix that shows which representation dimensions respond to which factors.

5. `utils.obtain_representation`: Efficiently computes representations for a batch of observations.

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:110-134](), [disentanglement_lib/evaluation/metrics/factor_vae.py:103-107](), [disentanglement_lib/evaluation/metrics/utils.py:88-112]()

## Configuration

The Factor VAE Score is configurable via Gin, allowing customization of various parameters:

```
factor_vae_score.batch_size = 64
factor_vae_score.num_train = 10000
factor_vae_score.num_eval = 5000
factor_vae_score.num_variance_estimate = 10000
prune_dims.threshold = 0.1
```

These configurations control:
- The batch size for sampling
- Number of training and evaluation points
- Number of points used for variance estimation
- Threshold for pruning inactive dimensions

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:30-33](), [disentanglement_lib/evaluation/metrics/factor_vae.py:103-104]()

## Outputs and Interpretation

The `compute_factor_vae` function returns a dictionary with the following metrics:

| Metric | Description |
|--------|-------------|
| `train_accuracy` | Accuracy of the classifier on the training set |
| `eval_accuracy` | Accuracy of the classifier on the evaluation set |
| `num_active_dims` | Number of active dimensions in the representation |

The `eval_accuracy` is the primary Factor VAE Score. A higher score indicates better disentanglement, with a theoretical maximum of 1.0 (perfect disentanglement). In practice, scores above 0.7 typically indicate good disentanglement.

If all dimensions are inactive (`num_active_dims = 0`), the function returns zero for both accuracies, indicating a failed representation.

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:68-72](), [disentanglement_lib/evaluation/metrics/factor_vae.py:97-99]()

## Relationship to Other Metrics

The Factor VAE Score is one of several metrics implemented in DisentanglementLib to evaluate learned representations. Unlike metrics such as the [MIG Metric](#8.3) which uses mutual information, or the [DCI Metric](#8.2) which considers both disentanglement and completeness, the Factor VAE Score focuses specifically on measuring whether individual dimensions in the representation correspond to individual factors of variation.

This metric is conceptually simpler than some alternatives but has been shown to be effective in practice for evaluating disentanglement models.

Sources: [disentanglement_lib/evaluation/metrics/factor_vae.py:16-19]()

---

# Page: DCI Metric

# DCI Metric

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/metrics/dci.py](disentanglement_lib/evaluation/metrics/dci.py)

</details>



## Purpose and Overview

The DCI (Disentanglement, Completeness, and Informativeness) metric is a framework for quantitatively evaluating disentangled representations. It measures three key aspects of a learned representation:

1. **Disentanglement**: The extent to which each latent dimension captures at most one generative factor
2. **Completeness**: The extent to which each generative factor is captured by at most one latent dimension
3. **Informativeness**: The accuracy with which the latent representations can predict the generative factors

This metric is implemented in disentanglement_lib based on the paper "A Framework for the Quantitative Evaluation of Disentangled Representations" ([OpenReview link](https://openreview.net/forum?id=By-7dz-AZ)).

For other evaluation metrics in disentanglement_lib, see [Factor VAE Score](#8.1), [MIG Metric](#8.3), [SAP Score](#8.4), and [IRS Metric](#8.5).

Sources: [disentanglement_lib/evaluation/metrics/dci.py:16-20]()

## DCI in the Evaluation Framework

```mermaid
flowchart TD
    subgraph "Evaluation System"
        eval["compute_dci()"]
        imp["compute_importance_gbt()"]
        dis["disentanglement()"]
        com["completeness()"]
        inf["informativeness"]
        
        eval --> imp
        imp --> dis
        imp --> com
        imp --> inf
    end
    
    subgraph "Inputs"
        gtd["ground_truth_data"]
        rf["representation_function"]
        rs["random_state"]
        cfg["Configuration Parameters"]
    end
    
    subgraph "Outputs"
        scores["DCI Scores Dictionary"]
        scores1["disentanglement"]
        scores2["completeness"]
        scores3["informativeness_train"]
        scores4["informativeness_test"]
        
        scores --> scores1
        scores --> scores2
        scores --> scores3
        scores --> scores4
    end
    
    Inputs --> eval
    eval --> scores
```

Sources: [disentanglement_lib/evaluation/metrics/dci.py:33-71]()

## Implementation Details

The DCI metric operates by training gradient boosted trees to predict each ground truth factor from the learned representation. The importance of each latent dimension for predicting each factor is used to compute the disentanglement and completeness scores.

### Core Functions

The implementation provides two main entry points:

1. `compute_dci`: Used for evaluating a model with newly sampled data
2. `compute_dci_on_fixed_data`: Used for evaluating different models on the same set of observations

Both functions ultimately use `_compute_dci` to calculate the scores from the importance matrix.

Sources: [disentanglement_lib/evaluation/metrics/dci.py:33-117]()

### Importance Matrix Calculation

```mermaid
flowchart TD
    subgraph "Importance Matrix Calculation"
        direction LR
        Z["Latent Representations\n(mus_train)"]
        Y["Ground Truth Factors\n(ys_train)"]
        gbt["GradientBoostingClassifier\nfor each factor"]
        imp["Importance Matrix\n[num_codes, num_factors]"]
        
        Z --> gbt
        Y --> gbt
        gbt --> imp
    end
    
    subgraph "Predicted Values"
        trainPred["Predictions on Training Data"]
        testPred["Predictions on Test Data"]
        
        gbt --> trainPred
        gbt --> testPred
    end
    
    subgraph "Informativeness"
        trainAcc["Training Accuracy"]
        testAcc["Test Accuracy"]
        
        trainPred --> trainAcc
        testPred --> testAcc
    end
```

The importance matrix is central to the DCI metric. Each entry (i, j) represents the importance of latent dimension i for predicting ground truth factor j. The matrix is computed using the feature importances from gradient boosted tree classifiers.

Sources: [disentanglement_lib/evaluation/metrics/dci.py:120-134]()

### DCI Components Calculation

```mermaid
flowchart LR
    subgraph "Importance Matrix" 
        imp["Importance Matrix\n[num_codes, num_factors]"]
    end
    
    subgraph "Disentanglement"
        disCode["disentanglement_per_code()"]
        codeImp["code_importance"]
        dis["disentanglement()"]
        
        imp --> disCode
        imp --> codeImp
        disCode --> dis
        codeImp --> dis
    end
    
    subgraph "Completeness"
        comFactor["completeness_per_factor()"]
        factorImp["factor_importance"]
        com["completeness()"]
        
        imp --> comFactor
        imp --> factorImp
        comFactor --> com
        factorImp --> com
    end
    
    subgraph "Output Scores"
        scores["DCI Scores"]
        
        dis --> scores
        com --> scores
    end
```

Sources: [disentanglement_lib/evaluation/metrics/dci.py:137-167]()

## Mathematical Formulation

### Disentanglement

Disentanglement measures how well each latent code captures at most one factor. It's calculated as:

1. For each code c, compute its disentanglement:
   - `disentanglement(c) = 1 - entropy(importance_matrix[c, :])` 
   - Lower entropy means the code focuses on fewer factors

2. Weight by the overall importance of each code:
   - `code_importance = sum(importance_matrix, axis=1) / sum(importance_matrix)`

3. Final score:
   - `disentanglement = sum(disentanglement_per_code * code_importance)`

Sources: [disentanglement_lib/evaluation/metrics/dci.py:137-151]()

### Completeness

Completeness measures how well each factor is captured by at most one latent code. It's calculated as:

1. For each factor f, compute its completeness:
   - `completeness(f) = 1 - entropy(importance_matrix[:, f])`
   - Lower entropy means the factor is captured by fewer codes

2. Weight by the overall importance of each factor:
   - `factor_importance = sum(importance_matrix, axis=0) / sum(importance_matrix)`

3. Final score:
   - `completeness = sum(completeness_per_factor * factor_importance)`

Sources: [disentanglement_lib/evaluation/metrics/dci.py:154-167]()

### Informativeness

Informativeness measures how well the representation predicts the factors. It's calculated as the mean accuracy of predicting the factors using the representation:

- `informativeness_train`: Mean accuracy on training data
- `informativeness_test`: Mean accuracy on test data

Sources: [disentanglement_lib/evaluation/metrics/dci.py:81-84]()

## Usage in disentanglement_lib

### Configuration Parameters

The DCI metric is configurable using Gin. Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| num_train | Number of points used for training | Required |
| num_test | Number of points used for testing | Required |
| batch_size | Batch size for sampling | 16 |
| train_percentage | Percentage of observations used for training (for fixed data) | Required |

Sources: [disentanglement_lib/evaluation/metrics/dci.py:38-42](), [disentanglement_lib/evaluation/metrics/dci.py:91-92]()

### Example Usage

The DCI metric is typically used through the evaluation framework of disentanglement_lib. The metric can be configured and called as follows:

```python
# Configure the DCI metric
gin.bind_parameter('dci.num_train', 10000)
gin.bind_parameter('dci.num_test', 5000)

# Evaluate a model
results = compute_dci(ground_truth_data, representation_function, random_state)
```

The resulting dictionary contains:
- `disentanglement`: Overall disentanglement score
- `completeness`: Overall completeness score
- `informativeness_train`: Training accuracy
- `informativeness_test`: Test accuracy

Sources: [disentanglement_lib/evaluation/metrics/dci.py:33-71]()

## Interpretation of Results

- **Disentanglement**: Higher values (closer to 1) indicate that each latent dimension captures at most one generative factor.
- **Completeness**: Higher values (closer to 1) indicate that each generative factor is captured by at most one latent dimension.
- **Informativeness**: Higher values indicate better predictive accuracy of the factors from the representation.

A good disentangled representation should have high scores in all three metrics, indicating that the representation has cleanly separated the generative factors in a way that preserves information about them.

Sources: [disentanglement_lib/evaluation/metrics/dci.py:74-85]()

---

# Page: MIG Metric

# MIG Metric

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/metrics/mig.py](disentanglement_lib/evaluation/metrics/mig.py)

</details>



This document explains the Mutual Information Gap (MIG) metric, a key evaluation method for measuring disentanglement in learned representations. MIG quantifies how uniquely each ground truth factor is captured by individual latent dimensions. For information about other disentanglement metrics, see [Evaluation](#8) and specifically [DCI Metric](#8.2) or [SAP Score](#8.4).

## What is the Mutual Information Gap?

The Mutual Information Gap (MIG) metric was introduced in the paper "Isolating Sources of Disentanglement in Variational Autoencoders." It measures how well each ground truth factor is captured by a single dimension of the learned representation, while not being captured by other dimensions.

A high MIG score indicates that each ground truth factor (like position, scale, rotation) is primarily encoded in a single dimension of the latent representation, suggesting good disentanglement.

Sources: [disentanglement_lib/evaluation/metrics/mig.py:16-20]()

## How MIG Works

MIG quantifies disentanglement by:

1. Computing the mutual information between each latent dimension and each ground truth factor
2. For each factor, finding the gap between the highest and second-highest mutual information
3. Normalizing by the entropy of each factor
4. Averaging across all factors

This approach rewards representations where each factor is captured by exactly one latent dimension.

```mermaid
flowchart TD
    subgraph "MIG Computation Flow"
        A["Generate samples from\nground truth data"] --> B["Encode samples using\nrepresentation function"]
        B --> C["Discretize continuous\nrepresentations"]
        C --> D["Compute mutual information\nbetween each latent and factor"]
        D --> E["Sort MI values per factor"]
        E --> F["Compute gap between top\ntwo MI values"]
        F --> G["Normalize by factor entropy"]
        G --> H["Average across factors"]
    end
```

Sources: [disentanglement_lib/evaluation/metrics/mig.py:36-72]()

## Implementation Details

### Core Components

The MIG implementation consists of two main functions:

1. `compute_mig`: The main entry point for computing MIG on randomly sampled data
2. `compute_mig_on_fixed_data`: An alternative function for computing MIG on a fixed dataset

Both functions rely on a core implementation in `_compute_mig` that performs the actual calculation.

```mermaid
flowchart LR
    subgraph "MIG Implementation Structure"
        A["compute_mig()"] --> C["_compute_mig()"]
        B["compute_mig_on_fixed_data()"] --> C
        C --> D["discrete_mutual_info()"]
        C --> E["discrete_entropy()"]
        D --> F["MIG Score"]
        E --> F
    end
```

Sources: [disentanglement_lib/evaluation/metrics/mig.py:31-97]()

### Computation Process

The algorithm for computing MIG involves these key steps:

1. **Sample generation**: Generate paired samples of representations and ground truth factors
2. **Discretization**: Continuous representations are discretized to enable mutual information calculation
3. **Mutual information calculation**: Compute discrete mutual information between each latent dimension and factor
4. **Gap computation**: For each factor, find the difference between the highest and second-highest mutual information
5. **Normalization**: Divide by the entropy of each factor to normalize the scale
6. **Averaging**: Take the mean across all factors to get the final score

Sources: [disentanglement_lib/evaluation/metrics/mig.py:60-72]()

## Mathematical Definition

The Mutual Information Gap for a representation with latent dimensions $z$ and ground truth factors $v$ is defined as:

| Component | Formula/Description |
|-----------|---------------------|
| Discrete Mutual Information | MI(z_j, v_k) for each latent dimension j and factor k |
| MIG for factor k | [MI(z_{j(k)}, v_k) - MI(z_{j'(k)}, v_k)] / H(v_k) |
| Final MIG score | Average MIG across all factors |

Where:
- z_{j(k)} is the latent dimension with highest MI with factor k
- z_{j'(k)} is the latent dimension with second-highest MI with factor k
- H(v_k) is the entropy of factor k

Sources: [disentanglement_lib/evaluation/metrics/mig.py:60-72]()

## Usage in the Library

The MIG metric is implemented as a Gin-configurable function that can be used in evaluation pipelines.

### Main Function Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| ground_truth_data | GroundTruthData object to sample from | Required |
| representation_function | Function that maps observations to representations | Required |
| random_state | Numpy random state for reproducibility | Required |
| artifact_dir | Directory for saving artifacts (not used) | Optional |
| num_train | Number of samples for computing the metric | Required (Gin) |
| batch_size | Batch size for representation computation | 16 |

Sources: [disentanglement_lib/evaluation/metrics/mig.py:31-57]()

### Using MIG in Evaluation

MIG is typically used as part of the standard evaluation suite in disentanglement_lib. It can be configured through Gin configurations:

```
# Example Gin configuration
mig.num_train = 10000
```

You can also compute MIG on a fixed dataset using `compute_mig_on_fixed_data`, which is useful for consistent evaluation across models.

Sources: [disentanglement_lib/evaluation/metrics/mig.py:75-97]()

## MIG in the Evaluation Pipeline

MIG is one of several metrics used in the library's evaluation system:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics System"
        eval["evaluate.py"] --> metrics["Metrics"]
        metrics --> factorVAE["Factor VAE Score"]
        metrics --> dci["DCI Metric"]
        metrics --> mig["MIG Metric"]
        metrics --> sap["SAP Score"]
        metrics --> irs["IRS Metric"]
        
        subgraph "MIG Components"
            mig --> disc["Discretization"]
            mig --> mi["Mutual Information"]
            mig --> gap["MI Gap Calculation"]
            mig --> norm["Entropy Normalization"]
        end
    end
    
    data["Ground Truth Data"] --> eval
    rep["Representation Function"] --> eval
    eval --> results["Evaluation Results"]
```

Sources: [disentanglement_lib/evaluation/metrics/mig.py:31-57]()

## Interpretation of Results

The MIG score ranges from 0 to 1:

| Score Range | Interpretation |
|-------------|----------------|
| Close to 0 | Poor disentanglement - factors are encoded across multiple dimensions |
| Close to 1 | Good disentanglement - each factor is encoded in a single dimension |

A higher MIG score indicates that the representation has successfully isolated each generative factor into a distinct latent dimension, which is a key goal of disentanglement learning.

Sources: [disentanglement_lib/evaluation/metrics/mig.py:16-20](), [disentanglement_lib/evaluation/metrics/mig.py:60-72]()

## Limitations and Considerations

- MIG requires access to ground truth factors, making it supervised in nature
- The discretization process may introduce some approximation errors
- MIG does not consider the interpretability of the latent dimensions
- Like other disentanglement metrics, MIG doesn't account for the usefulness of the representation for downstream tasks

Sources: [disentanglement_lib/evaluation/metrics/mig.py:37-50]()

---

# Page: SAP Score

# SAP Score

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/metrics/sap_score.py](disentanglement_lib/evaluation/metrics/sap_score.py)

</details>



## Purpose and Scope

This document details the Separated Attribute Predictability (SAP) score, a metric implemented in the disentanglement_lib for evaluating the quality of disentangled representations. The SAP score quantifies how well individual latent dimensions predict specific factors of variation in the data.

For information about other disentanglement metrics, see:
- [Factor VAE Score](#8.1)
- [DCI Metric](#8.2)
- [MIG Metric](#8.3)
- [IRS Metric](#8.5)

## Theoretical Background

The SAP score is based on the paper "Variational Inference of Disentangled Latent Concepts from Unlabeled Observations" and specifically follows the methodology described in Section 3 of that work. 

The metric captures the degree to which a single latent dimension is predictive of a single ground truth factor, while being unpredictive of other factors. A higher SAP score indicates better disentanglement, where individual latent dimensions capture separate factors of variation.

```mermaid
graph TD
    subgraph "SAP Score Conceptual Framework"
        A["Latent Representations"] -->|"Measure predictive power"| B["Score Matrix"]
        C["Ground Truth Factors"] -->|"Compare against"| B
        B -->|"Calculate difference between top scores"| D["Final SAP Score"]
    end
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:16-20]()

## Computation Process

The SAP score computation is implemented in the `compute_sap` function, which follows these key steps:

```mermaid
flowchart TD
    subgraph "SAP Score Computation Pipeline"
        A["Sample observations <br> and ground truth factors"] --> B["Generate latent codes <br> using representation function"]
        B --> C["Split into training <br> and test sets"]
        C --> D["Compute score matrix"]
        D --> E["Calculate average difference <br> between top two scores <br> for each factor"]
        E --> F["Return SAP score"]
    end
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:44-69](), [disentanglement_lib/evaluation/metrics/sap_score.py:72-83]()

### Score Matrix Computation

The central component in SAP score calculation is the score matrix, which measures how well each latent dimension predicts each ground truth factor. The approach differs based on whether factors are continuous or discrete:

```mermaid
flowchart TD
    subgraph "Score Matrix Computation"
        A["For each latent dimension i <br> and factor j"] --> B{"Is factor continuous?"}
        
        B -->|"Yes"| C["Compute normalized squared <br> covariance between <br> latent i and factor j"]
        B -->|"No"| D["Train linear SVM <br> to predict factor j <br> from latent i"]
        
        D --> E["Measure prediction <br> accuracy on test set"]
        C --> F["Score Matrix[i,j]"]
        E --> F
    end
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:123-150]()

For continuous factors, the score is the normalized squared covariance:

```
score = cov(μᵢ, yⱼ)² / (var(μᵢ) * var(yⱼ))
```

For discrete factors, the score is the classification accuracy of a linear SVM trained to predict the factor from the latent dimension.

### Final Score Calculation

The final SAP score is the mean difference between the top two scores for each factor:

```mermaid
flowchart LR
    subgraph "Final SAP Score Calculation"
        A["Score Matrix <br> [num_latents × num_factors]"] --> B["Sort matrix values <br> by column"]
        B --> C["Calculate differences between <br> highest and second-highest <br> score for each factor"]
        C --> D["Average these differences <br> to get final SAP score"]
    end
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:153-155]()

## Implementation Details

The SAP score implementation consists of several key functions:

| Function | Description |
|----------|-------------|
| `compute_sap` | Main function that computes the SAP score by generating samples, calculating representations, and computing the score matrix |
| `_compute_sap` | Helper function that computes the score using both training and testing data |
| `compute_sap_on_fixed_data` | Variation that computes SAP score on a fixed dataset |
| `compute_score_matrix` | Computes the score matrix measuring predictive relationships between latents and factors |
| `compute_avg_diff_top_two` | Calculates the average difference between the top two scores per factor |

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:36-155]()

## Integration with Evaluation System

The SAP score is one of several metrics implemented in the disentanglement_lib evaluation system. It integrates with the overall evaluation workflow as follows:

```mermaid
flowchart TD
    subgraph "Evaluation System Integration"
        A["Ground Truth Data"] --> B["Representation Function"]
        B --> C["Evaluation Metrics"]
        
        subgraph "Metrics"
            C --> D1["Factor VAE Score"]
            C --> D2["DCI"]
            C --> D3["MIG"]
            C --> D4["SAP Score"]
            C --> D5["IRS"]
        end
        
        D4 --> E["Evaluation Results"]
    end
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:36-83]()

## Usage

To use the SAP score in evaluations, you need to provide:

1. A ground truth data source that provides labeled samples
2. A representation function that maps observations to latent representations
3. Configuration parameters:
   - `num_train`: Number of samples for training
   - `num_test`: Number of samples for testing
   - `batch_size`: Batch size for processing
   - `continuous_factors`: Boolean flag indicating whether factors are continuous

The SAP score is configured using Gin, which allows for flexible parameterization:

```python
# Example Gin configuration for SAP score
sap_score.num_train = 10000
sap_score.num_test = 5000
sap_score.batch_size = 16
sap_score.continuous_factors = True
```

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:32-69]()

## Interpretation

The SAP score ranges from 0 to 1, where:
- A score close to 0 indicates poor disentanglement
- A higher score indicates better disentanglement

Specifically, the SAP score measures how uniquely each ground truth factor is captured by a single latent dimension. A high score means that for each factor, there is one latent dimension that is significantly more predictive than any other dimension, suggesting good disentanglement.

Sources: [disentanglement_lib/evaluation/metrics/sap_score.py:153-155]()

---

# Page: IRS Metric

# IRS Metric

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/config/sample/irs/irs.gin](disentanglement_lib/config/sample/irs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin)
- [disentanglement_lib/evaluation/metrics/irs.py](disentanglement_lib/evaluation/metrics/irs.py)
- [disentanglement_lib/evaluation/metrics/irs_test.py](disentanglement_lib/evaluation/metrics/irs_test.py)
- [disentanglement_lib/evaluation/metrics/reduced_downstream_task.py](disentanglement_lib/evaluation/metrics/reduced_downstream_task.py)

</details>



## Purpose and Scope

This document explains the Interventional Robustness Score (IRS) metric implemented in disentanglement_lib. The IRS metric evaluates how well a learned representation disentangles the underlying factors of variation in data by measuring how robust latent dimensions are to interventions on generative factors. For information about other disentanglement metrics, see [DCI Metric](#8.2), [MIG Metric](#8.3), and [SAP Score](#8.4).

Sources: [disentanglement_lib/evaluation/metrics/irs.py:16-19]()

## Theoretical Foundation

The IRS metric, based on the paper "Challenging Common Assumptions in the Unsupervised Learning of Disentangled Representations" (https://arxiv.org/abs/1811.00007), quantifies how well each dimension in a learned representation captures a single generative factor while being invariant to changes in other factors.

### Core Concept

In an ideally disentangled representation, each latent dimension should:
1. Capture variation in at most one generative factor
2. Be invariant to changes in all other generative factors

IRS measures this by analyzing how latent variables change when interventions are performed on individual generative factors.

Sources: [disentanglement_lib/evaluation/metrics/irs.py:16-19]()

## Implementation Architecture

The IRS implementation consists of several key components that work together to compute the disentanglement score:

```mermaid
flowchart TD
    subgraph "IRS Computation Flow"
        A["compute_irs function"] --> B["generate_batch_factor_code"]
        B --> C["make_discretizer"]
        C --> D["_drop_constant_dims"]
        D --> E["scalable_disentanglement_score"]
        E --> F["Return IRS metrics"]
    end

    subgraph "Key Components"
        G["Ground Truth Data"] --> A
        H["Representation Function"] --> A
        I["Random State"] --> A
        J["Configuration Parameters"] --> A
    end
```

Sources: [disentanglement_lib/evaluation/metrics/irs.py:30-76]()

## Algorithm Details

### Computing IRS

The `compute_irs` function is the main entry point for calculating the IRS metric:

```mermaid
flowchart TD
    A["Input:\n- ground_truth_data\n- representation_function\n- random_state\n- config parameters"] --> B["Generate training set\n(factor codes)"]
    B --> C["Discretize factor values"]
    C --> D["Drop constant dimensions"]
    
    D --> E{"Any active\ndimensions?"}
    E -->|"Yes"| F["Compute\nscalable_disentanglement_score"]
    E -->|"No"| G["Set IRS score to 0.0"]
    
    F --> H["Return score dictionary"]
    G --> H
```

The algorithm:

1. Generates training data by sampling from the ground truth data and computing representations
2. Discretizes the factor values (generative factors)
3. Removes dimensions with zero variance (constant dimensions)
4. If active dimensions exist, computes the IRS score using `scalable_disentanglement_score`
5. Returns a dictionary with the IRS score and the number of active dimensions

Sources: [disentanglement_lib/evaluation/metrics/irs.py:34-76]()

### Scalable Disentanglement Score

The core algorithm for computing the IRS score:

```mermaid
flowchart TD
    A["Input:\n- gen_factors\n- latents\n- diff_quantile"] --> B["Compute maximum deviations\nfor normalization"]
    
    B --> C["For each generative factor"]
    C --> D["Get unique factor values"]
    D --> E["For each unique factor value"]
    
    E --> F["Compute mean latent\nrepresentation E[Z|g_i]"]
    F --> G["Compute deviations from mean"]
    G --> H["Take quantile of deviations"]
    
    H --> I["Normalize deviations"]
    I --> J["Compute IRS matrix (1 - normalized_deviations)"]
    J --> K["Find disentanglement scores\nand parent factors"]
    
    K --> L["Return score dictionary"]
```

For each latent dimension and generative factor, the algorithm calculates how much the latent values vary when conditioned on a fixed value of the generative factor. These variations are then normalized and converted to disentanglement scores.

Sources: [disentanglement_lib/evaluation/metrics/irs.py:90-144]()

## Key Parameters

The following parameters affect the computation of the IRS metric:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `diff_quantile` | Quantile of differences to select (between 0 and 1) | 0.99 |
| `num_train` | Number of data points used for training | Configurable via Gin |
| `batch_size` | Batch size for sampling | Configurable via Gin |
| `discretizer.num_bins` | Number of bins for discretizing factors | Configurable (20 in sample config) |

The `diff_quantile` parameter controls robustness to outliers. Setting it to 1.0 uses the maximum deviations as in the original paper, while lower values (e.g., 0.99) make the metric more robust to outliers.

Sources: [disentanglement_lib/evaluation/metrics/irs.py:30-76](), [disentanglement_lib/config/sample/irs/irs.gin:19-22]()

## Output and Interpretation

The IRS metric returns a dictionary with the following key information:

| Key | Description |
|-----|-------------|
| `IRS` | The overall IRS score (between 0 and 1) |
| `num_active_dims` | Number of active (non-constant) dimensions in the representation |

Additionally, the `scalable_disentanglement_score` function returns:

| Key | Description |
|-----|-------------|
| `disentanglement_scores` | IRS score for each latent dimension |
| `avg_score` | Average disentanglement score across dimensions (weighted by max deviations) |
| `parents` | For each latent dimension, the index of its most associated generative factor |
| `IRS_matrix` | Full matrix of IRS scores between each latent dimension and generative factor |
| `max_deviations` | Maximum deviation for each latent dimension |

### Interpreting Scores

- **High IRS score (close to 1.0)**: Indicates a well-disentangled representation where each latent dimension captures at most one generative factor
- **Low IRS score (close to 0.0)**: Indicates poor disentanglement, where latent dimensions either capture multiple factors or are highly sensitive to changes in various factors
- **Number of active dimensions**: Can indicate whether the representation is using all available dimensions or if some have collapsed (constant)

Sources: [disentanglement_lib/evaluation/metrics/irs.py:138-144](), [disentanglement_lib/evaluation/metrics/irs.py:73-76]()

## Configuration and Usage

To use the IRS metric in an evaluation, you need to configure it using Gin. Here's an example configuration:

```
evaluation.evaluation_fn = @irs
dataset.name = "auto"  # Use appropriate dataset
evaluation.random_seed = 0
irs.num_train = 10000
irs.batch_size = 16
discretizer.num_bins = 20
discretizer.discretizer_fn = @histogram_discretizer
```

This configuration specifies:
- Use the IRS metric for evaluation
- Use automatic dataset selection
- Set a random seed for reproducibility
- Use 10,000 training examples
- Use a batch size of 16
- Discretize the factors into 20 bins using histogram discretization

Sources: [disentanglement_lib/config/sample/irs/irs.gin:16-22]()

## Integration with Evaluation Framework

The IRS metric integrates with the broader evaluation framework of disentanglement_lib:

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        A["Evaluation CLI\n(dlib_evaluate)"] --> B["evaluation.evaluation_fn"]
        B -->|"@irs"| C["compute_irs"]
    end
    
    subgraph "Inputs"
        D["Ground Truth Data"] --> C
        E["Learned Representation"] --> C
    end
    
    subgraph "Outputs"
        C --> F["IRS Score"]
        C --> G["Number of Active Dimensions"]
        C --> H["Optional: Full IRS Matrix"]
    end
```

The metric can be used through the command-line interface or programmatically as part of an evaluation pipeline.

Sources: [disentanglement_lib/config/sample/irs/irs.gin:16](), [disentanglement_lib/evaluation/metrics/irs.py:34-76]()

## Test Cases

The library includes test cases for the IRS metric that verify:

1. **Perfect disentanglement**: Using identity representation with identity observations should yield a high IRS score (0.9-1.0)
2. **No disentanglement**: Using a constant representation should yield a very low IRS score (0.0-0.1)
3. **Handling constant dimensions**: The `_drop_constant_dims` function correctly removes dimensions with zero variance

These tests provide examples of expected behavior for different representations.

Sources: [disentanglement_lib/evaluation/metrics/irs_test.py:35-63]()

## Related Work

The IRS metric complements other disentanglement metrics in the library:

- **DCI** ([DCI Metric](#8.2)): Evaluates Disentanglement, Completeness, and Informativeness
- **MIG** ([MIG Metric](#8.3)): Measures information-theoretic disentanglement using mutual information
- **SAP** ([SAP Score](#8.4)): Evaluates disentanglement based on separated attribute predictability

Each metric captures different aspects of disentanglement. The IRS metric specifically focuses on interventional robustness, which aligns with the causal view of disentanglement.

Sources: [disentanglement_lib/evaluation/metrics/irs.py:16-19]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/visualize/visualize_model.py](disentanglement_lib/visualize/visualize_model.py)

</details>



## Purpose and Scope

This document covers the visualization capabilities within DisentanglementLib, which are designed to help researchers interpret and understand learned disentangled representations. The visualization module provides tools to examine model outputs, latent space structures, and causal relationships between latent variables and ground truth factors.

For information about evaluating disentangled representations using metrics, see [Evaluation](#8).

## Visualization System Overview

The visualization system in DisentanglementLib offers several types of visualizations that help examine different aspects of trained models. The system takes a trained model and generates a comprehensive set of visualizations that are saved to a specified output directory.

```mermaid
flowchart TD
    subgraph "Visualization System"
        direction LR
        visualize_fn["visualize()"]
        model_viz["Model Visualization"]
        irs_viz["IRS Visualization"]

        visualize_fn --> reconstructions["Reconstructions"]
        visualize_fn --> samples["Random Samples"]
        visualize_fn --> traversals["Latent Traversals"]
        visualize_fn --> animations["Animated Traversals"]
        visualize_fn --> interv_effects["Interventional Effects"]
        
        interv_effects --> irs_viz
        reconstructions --> model_viz
        samples --> model_viz
        traversals --> model_viz
        animations --> model_viz
    end

    trained_model["Trained Model\n(TFHub Module)"]
    dataset["Ground Truth Dataset"]
    output_files["Visualization Files\n(Images & GIFs)"]

    trained_model --> visualize_fn
    dataset --> visualize_fn
    visualize_fn --> output_files
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-208]()

## Core Functions and Usage

The central function of the visualization system is `visualize()`, which takes a trained model and generates a set of visualizations. This function is typically called via the command-line tool `dlib_visualize_model`.

```mermaid
classDiagram
    class "visualize()" {
        +model_dir: path to trained model
        +output_dir: path to save visualizations
        +overwrite: bool to overwrite existing output
        +num_animations: number of animations to create
        +num_frames: frames per animation
        +fps: animation frame rate
        +num_points_irs: points for IRS visualization
    }

    class "latent_traversal_1d_multi_dim()" {
        +generator_fn: function to generate images
        +latent_vector: base latent vector
        +dimensions: dimensions to modify
        +values: values to use for modifications
        +transpose: whether to transpose grid
    }

    "visualize()" --> "latent_traversal_1d_multi_dim()"
    "visualize()" --> "vis_all_interventional_effects()"
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-208](), [disentanglement_lib/visualize/visualize_model.py:211-286]()

## Types of Visualizations

DisentanglementLib provides several types of visualizations to help understand different aspects of disentangled representations.

### Reconstructions

Reconstructions show how well the model can represent the original data by displaying pairs of original and reconstructed images side by side.

The visualization module generates a grid of these paired images, which helps assess the quality of the representation and the model's ability to capture important features.

Sources: [disentanglement_lib/visualize/visualize_model.py:87-99]()

### Random Samples

Random samples demonstrate the generative capabilities of the model by sampling random points from the latent space and decoding them into observable data.

The module generates these samples by drawing random codes from a standard normal distribution and passing them through the decoder network.

Sources: [disentanglement_lib/visualize/visualize_model.py:102-116]()

### Latent Traversals

Latent traversals are one of the most important visualizations for understanding disentanglement. They show how varying one dimension of the latent representation affects the generated outputs while keeping all other dimensions fixed.

```mermaid
flowchart TD
    subgraph "Latent Traversal Generation"
        latent_vec["Base Latent Vector"]
        dimensions["Dimensions to Traverse"]
        values["Traversal Values"]
        
        latent_vec --> traverse["Traverse Each Dimension"]
        dimensions --> traverse
        values --> traverse
        
        traverse --> decoder["Apply Decoder"]
        decoder --> grid["Generate Image Grid"]
    end
    
    subgraph "Output Structure"
        direction LR
        dim1["Dimension 1"]
        dim2["Dimension 2"]
        dim3["..."]
        dim4["Dimension N"]
        
        val1["Value 1"] --> dim1 & dim2 & dim3 & dim4
        val2["Value 2"] --> dim1 & dim2 & dim3 & dim4
        val3["..."] --> dim1 & dim2 & dim3 & dim4
        val4["Value M"] --> dim1 & dim2 & dim3 & dim4
    end
```

For each latent dimension, the visualization system creates a grid showing how changing that dimension affects the generated image.

Sources: [disentanglement_lib/visualize/visualize_model.py:127-132](), [disentanglement_lib/visualize/visualize_model.py:211-286]()

### Animated Latent Traversals

Animated traversals provide a dynamic view of the latent space by creating GIFs that show continuous changes along each latent dimension. The system creates several types of animations:

1. **Standard Gaussian Cycle**: Cycles through quantiles of a standard normal distribution
2. **Fitted Gaussian Cycle**: Cycles through quantiles of a Gaussian fitted to the encoded data
3. **Fixed Interval Cycle**: Cycles through a fixed interval ([-2, 2])
4. **Confidence Interval Cycle**: Cycles through ±2 standard deviations of a fitted Gaussian
5. **Min-Max Interval Cycle**: Cycles through the minimum and maximum values of encoded data

Each animation type offers a different perspective on the latent space structure.

Sources: [disentanglement_lib/visualize/visualize_model.py:134-197]()

### Interventional Effects Visualization

The Interventional Robustness Score (IRS) visualization shows the causal relationships between ground truth factors and learned latent variables. This helps determine whether the model has truly disentangled the underlying generative factors.

The visualization displays how changes in each ground truth factor affect each latent dimension, creating a matrix of causal effects that can be interpreted to understand the model's disentanglement properties.

For more details on IRS visualization, see [IRS Visualization](#9.2).

Sources: [disentanglement_lib/visualize/visualize_model.py:199-205]()

## Integration with Other Components

The visualization system integrates with several other components of DisentanglementLib:

```mermaid
flowchart TD
    subgraph "Visualization System Integration"
        direction LR
        viz["visualize_model.py"]
        viz_util["visualize_util.py"]
        viz_irs["visualize_irs.py"]
        
        viz --> viz_util
        viz --> viz_irs
    end
    
    subgraph "DisentanglementLib Components"
        data["Ground Truth Data\n(named_data.py)"]
        results["Results Utilities\n(results.py)"]
        models["Trained Models\n(TFHub)"]
        gin["Gin Configuration"]
    end
    
    data --> viz
    results --> viz
    models --> viz
    gin --> viz
```

The visualization system:
- Uses ground truth data to generate images and compute interventional effects
- Loads trained models from TensorFlow Hub
- Reads configuration information from Gin config files
- Saves results using the results utility functions

Sources: [disentanglement_lib/visualize/visualize_model.py:22-32]()

## Practical Usage

To use the visualization system, you typically:

1. Train a model using `dlib_train`
2. Run `dlib_visualize_model` with the model directory as input
3. Examine the generated visualizations in the output directory

The output directory structure is organized as follows:

| Directory | Contents |
|-----------|----------|
| `reconstructions/` | Paired original and reconstructed images |
| `sampled/` | Randomly sampled images from the latent space |
| `traversals/` | Static latent traversals for each dimension |
| `animated_traversals/` | GIF animations of latent traversals |
| `interventional_effects/` | IRS visualizations showing causal effects |

This organization makes it easy to navigate and interpret the different aspects of the model's learned representations.

Sources: [disentanglement_lib/visualize/visualize_model.py:57-61](), [disentanglement_lib/visualize/visualize_model.py:95-205]()

## Configuration and Customization

The visualization system automatically detects the appropriate activation function (sigmoid or tanh) from the model's Gin configuration. This ensures that the visualizations correctly represent the model's output distribution.

You can customize the visualization process by adjusting parameters such as:
- Number of animations to create
- Number of frames per animation
- Frame rate (fps) for animations
- Number of points used for IRS visualization

These parameters can be specified when calling the `visualize()` function or through command-line arguments to `dlib_visualize_model`.

Sources: [disentanglement_lib/visualize/visualize_model.py:72-80](), [disentanglement_lib/visualize/visualize_model.py:35-51]()

---

# Page: Model Visualization

# Model Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/visualize/visualize_model.py](disentanglement_lib/visualize/visualize_model.py)

</details>



## Purpose and Scope

This page documents the model visualization capabilities in DisentanglementLib, which allow researchers to inspect, analyze, and understand trained disentanglement models visually. The visualization tools facilitate the exploration of learned representations through reconstructions, traversals of the latent space, and other visual diagnostics. For information about dataset visualization, see [Dataset Visualization](#9.2), and for information about IRS visualization specifically, see [IRS Visualization](#9.2).

## Overview of Model Visualization

Model visualization in DisentanglementLib provides several techniques to visually inspect and understand the learned representations of trained models. These visualizations help researchers interpret what their models have learned and how the latent space encodes meaningful factors of variation.

```mermaid
flowchart TD
    subgraph "Visualization Process"
        M["Trained Model in TFHub Format"] --> V["visualize()"]
        D["Dataset"] --> V
        V --> R["Reconstructions"]
        V --> S["Random Samples"]
        V --> T["Latent Traversals"]
        V --> A["Animated Traversals"]
        V --> I["Interventional Effects"]
    end
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-207]()

## Core Visualization Function

The main entry point for model visualization is the `visualize()` function, which creates various visualizations for a trained model. The function takes a model directory containing a trained model, an output directory for the visualizations, and several parameters to customize the visualizations.

```python
visualize(model_dir,            # Path to directory with trained model
          output_dir,           # Path to output directory
          overwrite=False,      # Whether to overwrite existing output
          num_animations=5,     # Number of animations to create
          num_frames=20,        # Number of frames per animation
          fps=10,               # Frame rate for animations
          num_points_irs=10000) # Number of points for IRS plots
```

Sources: [disentanglement_lib/visualize/visualize_model.py:35-51]()

## Types of Visualizations

DisentanglementLib provides several types of visualizations to help understand different aspects of trained models:

```mermaid
graph TD
    subgraph "Model Visualization Types"
        root["visualize_model.py"] --> rec["Reconstructions\n(compare input vs output)"]
        root --> sam["Random Samples\n(from latent space)"]
        root --> lt["Static Latent Traversals\n(latent_traversal_1d_multi_dim)"]
        root --> at["Animated Traversals"]
        root --> ie["Interventional Effects\n(with vis_all_interventional_effects)"]
        
        at --> std["Standard Gaussian Traversals"]
        at --> fit["Fitted Gaussian Traversals"]
        at --> fix["Fixed Interval Traversals"]
        at --> conf["Confidence Interval Traversals"]
        at --> mm["Min-Max Interval Traversals"]
    end
```

Sources: [disentanglement_lib/visualize/visualize_model.py:87-205]()

### Reconstructions

Reconstructions show how well the model can recreate the original input images. The visualization pairs original images with their reconstructions to allow visual comparison of model fidelity.

| Step | Description |
|------|-------------|
| 1 | Sample observations from the dataset |
| 2 | Obtain reconstructions using the model's "reconstructions" signature |
| 3 | Apply appropriate activation function (sigmoid or tanh) |
| 4 | Concatenate original and reconstructed images side-by-side |
| 5 | Save as a grid image |

Sources: [disentanglement_lib/visualize/visualize_model.py:87-99]()

### Random Samples

Random samples visualize what the model can generate from randomly sampled points in the latent space. This shows the generative capabilities of the model.

| Step | Description |
|------|-------------|
| 1 | Generate random latent vectors from a standard normal distribution |
| 2 | Decode these vectors using the model's "decoder" signature |
| 3 | Apply the appropriate activation function |
| 4 | Save as a grid image |

Sources: [disentanglement_lib/visualize/visualize_model.py:102-116]()

### Static Latent Traversals

Static latent traversals show how changing individual dimensions of the latent space affects the generated output. For each latent dimension, a grid of images is created by varying that dimension while keeping others fixed.

| Step | Description |
|------|-------------|
| 1 | Encode sample observations to obtain latent vectors |
| 2 | For each latent dimension, create traversals using `latent_traversal_1d_multi_dim` |
| 3 | Apply activation function and save as grid images |

The `latent_traversal_1d_multi_dim` function is a core component that creates a grid where each row represents a different value for a specific latent dimension, allowing visual inspection of what each dimension controls.

Sources: [disentanglement_lib/visualize/visualize_model.py:119-132](), [disentanglement_lib/visualize/visualize_model.py:211-286]()

### Animated Traversals

Animated traversals create GIF animations showing how smoothly traversing through latent dimensions affects the generated images. The library provides multiple strategies for latent space traversal:

| Traversal Type | Description |
|----------------|-------------|
| Standard Gaussian | Cycles through quantiles of a standard normal distribution |
| Fitted Gaussian | Cycles through quantiles of a Gaussian fitted to the model's latent distribution |
| Fixed Interval | Cycles linearly through the interval [-2, 2] |
| Confidence Interval | Cycles linearly through ±2 standard deviations of a fitted Gaussian |
| Min-Max Interval | Cycles linearly through the min and max observed values in the latent space |

For each type, animations are created for multiple base latent vectors and each latent dimension.

Sources: [disentanglement_lib/visualize/visualize_model.py:134-197]()

### Interventional Effects

Interventional effects visualizations help understand the relationship between ground truth factors and learned latent variables. These visualizations complement the Interventional Robustness Score (IRS) metric by showing which latent variables capture which ground truth factors.

| Step | Description |
|------|-------------|
| 1 | Sample factors from the dataset |
| 2 | Generate observations from these factors |
| 3 | Encode observations to obtain latent representations |
| 4 | Visualize interventional effects using `vis_all_interventional_effects` |

Sources: [disentanglement_lib/visualize/visualize_model.py:200-205]()

## Technical Implementation Details

### Activation Function Detection

The visualization module automatically detects the appropriate activation function from the model's configuration:

```python
# Automatically infer the activation function from gin config.
activation_str = gin_dict["reconstruction_loss.activation"]
if activation_str == "'logits'":
  activation = sigmoid
elif activation_str == "'tanh'":
  activation = tanh
else:
  raise ValueError("Activation function could not be infered from gin config.")
```

Sources: [disentanglement_lib/visualize/visualize_model.py:72-80]()

### TensorFlow Hub Integration

The module loads and uses the trained model through TensorFlow Hub, allowing for a standardized interface to different model architectures:

```python
module_path = os.path.join(model_dir, "tfhub")
with hub.eval_function_for_module(module_path) as f:
    # Use the model for various visualizations
    # ...
```

Sources: [disentanglement_lib/visualize/visualize_model.py:84-86]()

## Usage Example

The model visualization tools are typically used through the command-line interface `dlib_visualize_model`, which wraps the `visualize()` function. Here's a typical workflow:

1. Train a model using `dlib_train`
2. Run model visualization using `dlib_visualize_model`
3. Examine the visualizations in the output directory

The visualizations are organized in subdirectories based on their type:
- `reconstructions/` - Contains reconstruction comparison images
- `sampled/` - Contains random sample images
- `traversals/` - Contains static latent traversal images
- `animated_traversals/` - Contains animated traversal GIFs
- `interventional_effects/` - Contains IRS visualization plots

Sources: [disentanglement_lib/visualize/visualize_model.py:42-205]()

## Customizing Visualizations

Several parameters of the `visualize()` function allow for customizing the visualizations:

| Parameter | Description |
|-----------|-------------|
| `num_animations` | Number of different base latent vectors to use for animations |
| `num_frames` | Number of frames in each animation |
| `fps` | Frame rate for animations |
| `num_points_irs` | Number of data points to use for IRS visualizations |

For more advanced customization, modifications to the visualization code may be required.

Sources: [disentanglement_lib/visualize/visualize_model.py:35-51]()

## Relationship to Other Components

The model visualization module integrates with other parts of DisentanglementLib:

```mermaid
graph TD
    subgraph "DisentanglementLib"
        V["visualize_model.py"] -->|"uses"| D["named_data.py\n(Dataset Access)"]
        V -->|"uses"| R["results.py\n(Config Loading)"]
        V -->|"uses"| VU["visualize_util.py\n(Visualization Utils)"]
        V -->|"uses"| VI["visualize_irs.py\n(IRS Visualization)"]
        
        T["dlib_train"] -->|"produces"| M["Trained Model"]
        M -->|"input to"| V
        V -->|"produces"| O["Visualization Outputs"]
    end
```

Sources: [disentanglement_lib/visualize/visualize_model.py:22-32]()

---

# Page: IRS Visualization

# IRS Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/evaluate.py](disentanglement_lib/evaluation/evaluate.py)
- [disentanglement_lib/evaluation/metrics/irs.py](disentanglement_lib/evaluation/metrics/irs.py)
- [disentanglement_lib/evaluation/metrics/irs_test.py](disentanglement_lib/evaluation/metrics/irs_test.py)
- [disentanglement_lib/evaluation/metrics/reduced_downstream_task.py](disentanglement_lib/evaluation/metrics/reduced_downstream_task.py)
- [disentanglement_lib/visualize/visualize_irs.py](disentanglement_lib/visualize/visualize_irs.py)

</details>



## Purpose and Scope

The IRS Visualization system provides tools to visualize the Interventional Robustness Score (IRS), a metric for evaluating disentanglement quality in learned representations. This visualization helps researchers understand how well their models separate different factors of variation in the data. For information about the IRS metric itself, see [IRS Metric](#8.5).

The system generates comprehensive visualizations of interventional effects between generative factors and latent dimensions, allowing for intuitive interpretation of disentanglement performance.

Sources: [disentanglement_lib/visualize/visualize_irs.py:16-19]()

## Overview of IRS Visualization

The IRS Visualization system transforms complex numerical evaluation data into interpretable visualizations by plotting how interventions on generative factors affect latent representations.

### Visualization Process Flow

```mermaid
flowchart TD
    subgraph input["Input Data"]
        genFactors["Generated Factors\n(ground truth)"]
        latents["Latent Representations\n(model output)"]
    end
    
    subgraph processing["Processing"]
        IRS["scalable_disentanglement_score()"]
        effects["Compute Interventional Effects"]
        parents["Identify Parent Factors"]
    end
    
    subgraph output["Visualization"]
        matrix["Interventional Effect Matrix"]
        effectPlots["Individual Effect Plots"]
    end
    
    genFactors --> IRS
    latents --> IRS
    IRS --> effects
    IRS --> parents
    effects --> matrix
    parents --> matrix
    matrix --> effectPlots
```

Sources: [disentanglement_lib/visualize/visualize_irs.py:30-62](), [disentanglement_lib/evaluation/metrics/irs.py:90-144]()

## Core Components

The IRS visualization system consists of two main components:

1. **Interventional Effects Matrix Visualization**: Generates a comprehensive grid of plots showing relationships between latent dimensions and generative factors
2. **Individual Interventional Effect Visualization**: Creates detailed plots of specific latent-factor relationships

### Component Relationships

```mermaid
classDiagram
    class vis_all_interventional_effects {
        +Generate matrix visualization
        +Compute IRS scores
        +Save visualization to output_dir
    }
    
    class _visualize_interventional_effect {
        +Plot single cell interventional effect
        +Visualize conditional expectations
        +Show relationship between factors
    }
    
    class scalable_disentanglement_score {
        +Compute IRS scores
        +Identify parent factors
        +Generate IRS matrix
    }
    
    vis_all_interventional_effects --> scalable_disentanglement_score: Uses
    vis_all_interventional_effects --> _visualize_interventional_effect: Calls for each cell
    scalable_disentanglement_score --> "IRS_matrix": Returns
```

Sources: [disentanglement_lib/visualize/visualize_irs.py:30-62](), [disentanglement_lib/visualize/visualize_irs.py:65-146](), [disentanglement_lib/evaluation/metrics/irs.py:90-144]()

## Matrix Visualization

The main visualization output is a matrix of plots where:
- Each row represents a latent dimension
- Each column represents a generative factor
- Each cell visualizes the relationship between that latent-factor pair

This matrix helps identify which latent dimensions are most responsive to which generative factors, providing an intuitive view of disentanglement quality.

### Matrix Structure

| | Factor 1 | Factor 2 | ... | Factor n |
|-|----------|----------|-----|----------|
| **Latent 1** | Plot of E[z₁\|g₁] | Plot of E[z₁\|g₂] | ... | Plot of E[z₁\|gₙ] |
| **Latent 2** | Plot of E[z₂\|g₁] | Plot of E[z₂\|g₂] | ... | Plot of E[z₂\|gₙ] |
| ... | ... | ... | ... | ... |
| **Latent m** | Plot of E[zₘ\|g₁] | Plot of E[zₘ\|g₂] | ... | Plot of E[zₘ\|gₙ] |

Special highlighting is applied to parent-child relationships (where a latent is primarily controlled by a specific factor).

Sources: [disentanglement_lib/visualize/visualize_irs.py:30-62]()

## Implementation Details

### Main Visualization Function

The entry point for IRS visualization is the `vis_all_interventional_effects` function, which:

1. Computes IRS scores using `scalable_disentanglement_score`
2. Creates a figure with subplots for each latent-factor pair
3. Populates each subplot using `_visualize_interventional_effect`
4. Titles each subplot with parent information and IRS score
5. Saves the completed visualization to the specified output directory

```python
# Example function signature:
def vis_all_interventional_effects(gen_factors, latents, output_dir):
    """Compute Matrix of all interventional effects."""
    # Implementation details...
```

Sources: [disentanglement_lib/visualize/visualize_irs.py:30-62]()

### Individual Cell Visualization

Each cell in the matrix is visualized using `_visualize_interventional_effect`, which:

1. Takes generative factors, latent representations, and indices of interest
2. Plots how the latent dimension responds to interventions on the generative factor
3. Different lines represent different values of the conditioning factor
4. Provides special handling for the case where a latent dimension's "parent" factor is visualized

Sources: [disentanglement_lib/visualize/visualize_irs.py:65-146]()

## Visualization Types

The system produces two main types of visualization plots:

### 1. Parent Factor Plots

When visualizing a latent dimension against its parent factor (the factor that most strongly controls it):
- Shows mean, median, and standard deviation of the latent value
- No conditioning on other factors is applied
- Displays the IRS score for that latent dimension

### 2. Cross-Factor Plots

When visualizing a latent dimension against a non-parent factor:
- Shows multiple lines representing different values of the parent factor
- Each line shows how the latent dimension responds to changes in the non-parent factor when holding the parent factor constant
- Helps identify if there are unwanted interactions between factors

Sources: [disentanglement_lib/visualize/visualize_irs.py:46-55]()

## Example Output Interpretation

The generated visualization matrix can be interpreted as follows:

- **Strong disentanglement**: When a latent dimension responds primarily to one generative factor (its parent), with flat lines in other factor plots
- **Entanglement**: When a latent dimension responds to multiple generative factors, shown by non-flat lines in multiple factor plots
- **Uninformative latent**: When a latent dimension doesn't respond strongly to any factor, shown by flat lines in all plots

The title of each parent-factor plot includes the IRS score, which ranges from 0 (poor disentanglement) to 1 (perfect disentanglement).

Sources: [disentanglement_lib/visualize/visualize_irs.py:44-55](), [disentanglement_lib/evaluation/metrics/irs.py:130-142]()

## Integration with Evaluation Pipeline

The IRS visualization system is typically used as part of the broader evaluation process:

1. A model is trained and its representation function is extracted
2. The IRS metric is computed using the representation function
3. The IRS visualization is generated from the same data

This integrated approach allows researchers to compare quantitative metrics with visual representations for a more complete understanding of model performance.

Sources: [disentanglement_lib/evaluation/evaluate.py:127-144]()

## Technical Implementation

### IRS Score Calculation

The IRS score calculation is performed by `scalable_disentanglement_score` which:

1. Computes the maximum deviations of each latent dimension
2. Calculates cumulative deviations for each factor-latent pair
3. Normalizes the deviations
4. Computes the IRS matrix as 1 - normalized deviations
5. Determines the parent factor for each latent dimension
6. Calculates the average IRS score across latent dimensions

Sources: [disentanglement_lib/evaluation/metrics/irs.py:90-144]()

### Data Format Requirements

The visualization function expects:
- `gen_factors`: A numpy array of shape (num_samples, num_generative_factors)
- `latents`: A numpy array of shape (num_samples, num_latent_dimensions)
- `output_dir`: A directory path where the visualization will be saved

Proper shape and content of these inputs is critical for correct visualization.

Sources: [disentanglement_lib/visualize/visualize_irs.py:30-31]()

## Usage Example

To use the IRS visualization system:

1. Prepare your generative factors and latent representations as numpy arrays
2. Create an output directory
3. Call the visualization function

```python
from disentanglement_lib.visualize.visualize_irs import vis_all_interventional_effects

# gen_factors shape: (num_samples, num_factors)
# latents shape: (num_samples, num_latent_dims)
vis_all_interventional_effects(gen_factors, latents, output_dir)
```

The visualization will be saved as "interventional_effect.png" in the specified output directory.

Sources: [disentanglement_lib/visualize/visualize_irs.py:60-62]()

## Related Systems

The IRS visualization system works in conjunction with:

1. The IRS metric computation system for quantitative evaluation
2. The broader evaluation pipeline that processes model outputs
3. Other visualization tools for different aspects of disentanglement

For details on these related systems, see:
- [IRS Metric](#8.5)
- [Evaluation](#8)
- [Model Visualization](#9.1)

Sources: [disentanglement_lib/evaluation/metrics/irs.py:33-76](), [disentanglement_lib/evaluation/evaluate.py:16-44]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_udr](bin/dlib_udr)
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py](disentanglement_lib/evaluation/abstract_reasoning/reason.py)

</details>



This document covers advanced research topics and techniques in the disentanglement_lib framework. These topics extend beyond the basic training and evaluation of disentanglement models, focusing on more sophisticated approaches for model selection and downstream applications of disentangled representations.

For basic model training, see [Training](#7). For standard evaluation metrics, see [Evaluation](#8).

## Unsupervised Disentanglement Ranking (UDR)

Unsupervised Disentanglement Ranking (UDR) is a technique for selecting disentangled models without requiring access to ground truth factors. This is crucial for real-world applications where ground truth factors are unavailable.

### UDR Concept and Workflow

UDR addresses one of the key challenges in disentanglement research: how to select models when ground truth factors are unknown. It allows researchers to rank models based on their disentanglement properties using only the learned representations.

```mermaid
flowchart TD
    subgraph "UDR Evaluation Process"
        A["Input Models"] --> B["UDR Evaluation"]
        B --> C["Model Ranking"]
        
        subgraph "Internal Evaluation"
            D["Extract Representations"] --> E["Apply UDR Metrics"]
            E --> F["Aggregate Scores"]
        end
        
        B --> D
        F --> C
    end
    
    G["Model Directories"] --> A
    C --> H["Best Model Selection"]
```

### Using UDR in disentanglement_lib

The library provides a command-line tool `dlib_udr` for running UDR evaluations. This tool applies specified evaluation metrics to a list of models and outputs their rankings.

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--model_dirs` | List of model directories to evaluate |
| `--output_dir` | Directory to save evaluation results |
| `--gin_evaluation_config_glob` | Path pattern to evaluation metric configurations |
| `--gin_config` | Path to specific configuration files |
| `--gin_bindings` | Configuration parameters as string bindings |

#### Example Usage

```bash
dlib_udr \
  --model_dirs=/path/to/model1,/path/to/model2,/path/to/model3 \
  --output_dir=/path/to/udr_results \
  --gin_evaluation_config_glob=/path/to/metrics/*.gin
```

#### Implementation Details

The UDR tool processes each model directory and applies evaluation metrics defined in the provided configuration files. It creates a separate output directory for each metric, containing the evaluation results and rankings.

Sources: [bin/dlib_udr:1-59]()

## Abstract Reasoning Evaluation

This evaluation examines how useful disentangled representations are for abstract visual reasoning tasks. It implements the methodology from the paper "Are Disentangled Representations Helpful for Abstract Visual Reasoning?" by van Steenkiste et al.

### Abstract Reasoning Protocol

The abstract reasoning evaluation protocol trains and evaluates models on abstract reasoning tasks using disentangled representations. It assesses whether models with better disentanglement properties perform better on these reasoning tasks.

```mermaid
flowchart TD
    subgraph "Abstract Reasoning Evaluation"
        A["Representation\n(TFHub Model)"] --> B["Reasoning Model"]
        C["PGM Dataset"] --> D["Training Loop"]
        
        B --> D
        D --> E["Validation"]
        D --> F["Test"]
        
        E --> G["Best Model Selection"]
        F --> H["Final Evaluation"]
    end
    
    I["Input Directory\n(Representation)"] --> A
    H --> J["Results Dictionary"]
```

### Implementation Architecture

The abstract reasoning evaluation consists of several key components:

1. **PGM Dataset**: Procedurally Generated Matrices for abstract reasoning tasks
2. **Reasoning Model**: A model that uses disentangled representations to solve reasoning tasks
3. **Training Protocol**: Iterative training and evaluation process
4. **Model Selection**: Selection of the best model based on validation performance

```mermaid
flowchart LR
    subgraph "Abstract Reasoning System"
        A["reason.py"] --> B["models.py"]
        A --> C["pgm_data.py"]
        
        B --> D["HubEmbedding"]
        B --> E["ReasoningModel"]
        
        C --> F["PGMDataset"]
    end
    
    G["Input Representation"] --> D
    F --> H["Training/Evaluation Data"]
    H --> E
    E --> I["Reasoning Results"]
```

### Configuration and Usage

The abstract reasoning evaluation is configured using Gin, with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | Model architecture to use for reasoning |
| `num_iterations` | Number of training iterations |
| `training_steps_per_iteration` | Training steps per iteration |
| `eval_steps_per_iteration` | Evaluation steps per iteration |
| `batch_size` | Batch size for training and evaluation |
| `random_seed` | Random seed for reproducibility |

The function `reason_with_gin` is the main entry point for this evaluation, taking an input directory containing representations, output directory for results, and optional configuration parameters.

Sources: [disentanglement_lib/evaluation/abstract_reasoning/reason.py:1-201]()

## Integration with disentanglement_lib

These advanced topics integrate with the rest of the library in the following manner:

```mermaid
flowchart TD
    subgraph "disentanglement_lib Workflow"
        A["Training"] --> B["Representation"]
        B --> C["Basic Evaluation"]
        B --> D["Advanced Evaluation"]
        
        D --> E["UDR Evaluation"]
        D --> F["Abstract Reasoning"]
        
        C --> G["Metrics Results"]
        E --> H["Model Ranking"]
        F --> I["Reasoning Performance"]
    end
    
    J["Trained Models"] --> B
    K["Gin Configuration"] --> A
    K --> C
    K --> D
```

### Key Relationships

1. **UDR and Basic Evaluation**: While basic evaluation requires ground truth factors, UDR works without them, providing a complementary approach to model selection.

2. **Abstract Reasoning and Downstream Tasks**: Abstract reasoning evaluation represents one type of downstream task that assesses the practical utility of disentangled representations.

3. **Configuration System**: Both advanced topics leverage the Gin configuration system, allowing flexible experimentation with different settings.

4. **Results Management**: Results from both UDR and abstract reasoning evaluations are stored in a structured format alongside other evaluation results, facilitating comprehensive analysis.

Sources: [bin/dlib_udr:1-59](), [disentanglement_lib/evaluation/abstract_reasoning/reason.py:1-201]()

## Practical Considerations

When working with these advanced topics, consider the following:

1. **Computational Resources**: Both UDR and abstract reasoning evaluations can be computationally intensive, especially when evaluating multiple models.

2. **Model Selection**: Use UDR when ground truth factors are unavailable, and standard evaluation metrics when they are.

3. **Research Context**: Abstract reasoning evaluation is particularly useful when investigating the utility of disentanglement for downstream tasks.

4. **Configuration**: Carefully tune the parameters for each evaluation to ensure reliable results. The default configurations provide a good starting point.

Sources: [bin/dlib_udr:1-59](), [disentanglement_lib/evaluation/abstract_reasoning/reason.py:1-201]()

---

# Page: Unsupervised Disentanglement Ranking (UDR)

# Unsupervised Disentanglement Ranking (UDR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_udr](bin/dlib_udr)
- [disentanglement_lib/evaluation/udr/evaluate.py](disentanglement_lib/evaluation/udr/evaluate.py)
- [disentanglement_lib/evaluation/udr/metrics/udr.py](disentanglement_lib/evaluation/udr/metrics/udr.py)

</details>



## Purpose and Scope

This document explains the Unsupervised Disentanglement Ranking (UDR) system in `disentanglement_lib`. UDR provides an unsupervised approach to evaluate and rank models based on their ability to learn disentangled representations without requiring ground truth labels. This addresses a key challenge in disentanglement research: how to select good models without access to labeled data during training or evaluation.

For information about supervised evaluation metrics like Factor VAE score, DCI, and MIG, see [Evaluation](#8).

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:16-21]()

## Overview of UDR

UDR is based on the key insight that independently trained models should discover similar disentangled factors if they truly capture the underlying generative factors. It evaluates disentanglement by comparing representations across different models, rather than relying on ground truth labels.

### How UDR Works

UDR measures the correlation between latent representations from different models. If multiple models consistently learn similar disentangled representations, this suggests that the representations have captured the true underlying factors.

### UDR Workflow

![UDR Workflow Diagram]
```mermaid
flowchart TD
    subgraph input["Inputs"]
        observations["dataset.sample_observations()"]
        models["Multiple Trained Models"]
    end

    subgraph representation["Representation Generation"]
        rep_functions["representation_functions"]
        rep_dataset["_generate_representation_dataset()"]
    end

    subgraph correlation["Correlation Computation"]
        corr_matrix["Correlation Matrix Computation"]
        lasso["lasso_correlation_matrix()"]
        spearman["spearman_correlation_conv()"]
    end

    subgraph scoring["Disentanglement Scoring"]
        rel_strength["relative_strength_disentanglement()"]
        model_ranking["Median Aggregation"]
    end
    
    observations --> rep_functions
    models --> rep_functions
    rep_functions --> rep_dataset
    
    rep_dataset --> corr_matrix
    corr_matrix --> lasso
    corr_matrix --> spearman
    
    lasso --> rel_strength
    spearman --> rel_strength
    
    rel_strength --> model_ranking
    
    model_ranking --> final_scores["Final UDR Scores"]
```

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:160-258](), [disentanglement_lib/evaluation/udr/evaluate.py:42-105]()

## UDR System Components

UDR consists of several interrelated components that work together to evaluate disentanglement:

![UDR System Components]
```mermaid
graph TD
    subgraph "Command-Line Interface"
        dlib_udr["bin/dlib_udr"]
    end
    
    subgraph "UDR Core"
        evaluate["evaluation.udr.evaluate"]
        udr_metrics["evaluation.udr.metrics.udr"]
    end
    
    subgraph "Data Processing"
        ground_truth["named_data.get_named_ground_truth_data()"]
        representation["_generate_representation_dataset()"]
    end
    
    subgraph "Correlation Methods"
        lasso["lasso_correlation_matrix()"]
        spearman["spearman_correlation_conv()"]
    end
    
    subgraph "Disentanglement Metrics"
        rel_strength["relative_strength_disentanglement()"]
    end
    
    dlib_udr --> evaluate
    evaluate --> udr_metrics
    evaluate --> ground_truth
    
    udr_metrics --> representation
    representation --> udr_metrics.compute_udr_sklearn
    
    udr_metrics.compute_udr_sklearn --> lasso
    udr_metrics.compute_udr_sklearn --> spearman
    
    lasso --> rel_strength
    spearman --> rel_strength
    
    rel_strength --> results["Disentanglement Scores"]
```

Sources: [bin/dlib_udr:17-59](), [disentanglement_lib/evaluation/udr/evaluate.py:16-105](), [disentanglement_lib/evaluation/udr/metrics/udr.py:160-258]()

## Technical Implementation

### Representation Generation

The first step in UDR is to generate representations from multiple models for the same set of observations.

```mermaid
flowchart TD
    ground_truth["ground_truth_data"]
    rep_functions["representation_functions"]
    
    ground_truth --> sample["sample_observations()"]
    sample --> observations["Observations"]
    observations --> rep_functions
    rep_functions --> encoder["gaussian_encoder"]
    encoder --> mean["encoding.mean"]
    encoder --> logvar["encoding.logvar"]
    mean --> KL["compute_gaussian_kl()"]
    logvar --> KL
    
    mean --> representations["Representations"]
    KL --> kl_divergence["KL Divergence per Latent"]
```

The system samples observations from the ground truth data and passes them through each model's encoder to obtain the mean of the latent representation and the KL divergence. The KL divergence is used to filter out uninformative latent dimensions.

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:95-158](), [disentanglement_lib/evaluation/udr/evaluate.py:72-94]()

### Correlation Matrix Computation

UDR computes correlations between representations from different models. Two methods are supported:

1. **Lasso Regression**: Uses sparse regression to identify correlations between latent dimensions
2. **Spearman Correlation**: Uses Spearman's rank correlation coefficient

```mermaid
graph LR
    rep1["Model A Representation"]
    rep2["Model B Representation"]
    
    subgraph "Correlation Methods"
        lasso["lasso_correlation_matrix()"]
        spearman["spearman_correlation_conv()"]
    end
    
    rep1 --> lasso
    rep2 --> lasso
    rep1 --> spearman
    rep2 --> spearman
    
    lasso --> corr_matrix["Correlation Matrix"]
    spearman --> corr_matrix
    
    corr_matrix --> filter["Filter by KL Divergence"]
    filter --> final_matrix["Final Correlation Matrix"]
```

The correlation matrix captures how latent dimensions from one model relate to those from another model. Each entry (i,j) in the matrix represents the correlation between dimension i from the first model and dimension j from the second model.

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:36-92]()

### Disentanglement Scoring

The relative strength disentanglement score measures how well-separated the correlations are in the correlation matrix. A high score indicates that each latent dimension in one model correlates strongly with a single dimension in the other model, suggesting good disentanglement.

```python
def relative_strength_disentanglement(corr_matrix):
  """Computes disentanglement using relative strength score."""
  score_x = np.nanmean(
      np.nan_to_num(
          np.power(np.ndarray.max(corr_matrix, axis=0), 2) /
          np.sum(corr_matrix, axis=0), 0))
  score_y = np.nanmean(
      np.nan_to_num(
          np.power(np.ndarray.max(corr_matrix, axis=1), 2) /
          np.sum(corr_matrix, axis=1), 0))
  return (score_x + score_y) / 2
```

This function calculates how much each latent dimension primarily correlates with a single dimension in the other model, as opposed to spreading correlation across multiple dimensions.

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:36-46]()

### Overall UDR Computation

The main function `compute_udr_sklearn()` coordinates the entire process:

1. Generate representation datasets for each model
2. Normalize the representations
3. Filter out dimensions with low KL divergence (uninformative dimensions)
4. Compute pairwise correlation matrices between all models
5. Compute disentanglement scores for each pair
6. Aggregate scores by taking the median of pairwise scores for each model

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:161-258]()

## Using UDR

### Command-Line Interface

UDR can be run from the command line using the `dlib_udr` tool:

```bash
dlib_udr --model_dirs=model1_dir,model2_dir,... --output_dir=output_dir [--gin_config=config_file] [--gin_bindings=parameter_bindings]
```

The tool supports evaluation using multiple different metrics through a glob pattern:

```bash
dlib_udr --model_dirs=model1_dir,model2_dir,... --output_dir=output_dir --gin_evaluation_config_glob="path/to/evaluation/configs/*.gin"
```

Sources: [bin/dlib_udr:17-59]()

### Configuration Parameters

UDR can be configured using Gin, with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| batch_size | Number of datapoints computed in a single batch | - |
| num_data_points | Total number of datapoints for computing correlations | - |
| correlation_matrix | Type of correlation matrix ("lasso" or "spearman") | "lasso" |
| filter_low_kl | Whether to filter out dimensions with low KL divergence | True |
| kl_filter_threshold | Threshold for filtering dimensions by KL divergence | 0.01 |
| include_raw_correlations | Whether to include raw correlation matrices in results | True |

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:161-192]()

### Output Format

UDR produces a results dictionary with the following keys:

| Key | Description |
|-----|-------------|
| raw_correlations | (Optional) Raw correlation matrices for all model pairs |
| pairwise_disentanglement_scores | Disentanglement scores for all model pairs |
| model_scores | Final UDR scores for each model |

The results are saved to the specified output directory in a structured format compatible with other components of the disentanglement_lib.

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:193-258](), [disentanglement_lib/evaluation/udr/evaluate.py:101-105]()

## UDR-A2A Extension

UDR-A2A (Anchor-to-Answer) is an extension that's mentioned in the codebase comments. This variation of UDR is also specified in the paper "Unsupervised Model Selection for Variational Disentangled Representation Learning". While not fully detailed in the provided code snippets, UDR-A2A uses the same underlying correlation-based approach but may have specific enhancements for improved model selection.

Sources: [disentanglement_lib/evaluation/udr/metrics/udr.py:16-21]()

## Integration with Other Library Components

UDR fits into the broader evaluation framework of disentanglement_lib:

```mermaid
graph TD
    subgraph "Evaluation Methods"
        supervised["Supervised Metrics"]
        unsupervised["Unsupervised Metrics"]
    end
    
    supervised --> factorVAE["Factor VAE Score"]
    supervised --> DCI["DCI Metric"]  
    supervised --> MIG["MIG Metric"]
    supervised --> SAP["SAP Score"]
    supervised --> IRS["IRS Metric"]
    
    unsupervised --> UDR["Unsupervised Disentanglement Ranking"]
    
    subgraph "UDR Implementation"
        compute_udr["compute_udr_sklearn()"]
        correlation["Correlation Methods"]
        scoring["Scoring Functions"]
    end
    
    UDR --> compute_udr
    compute_udr --> correlation
    correlation --> scoring
    
    scoring --> results["Evaluation Results"]
    factorVAE --> results
    DCI --> results
    MIG --> results
    SAP --> results
    IRS --> results
```

UDR provides an unsupervised alternative to the supervised evaluation metrics in the library, allowing for model evaluation and selection without ground truth labels.

Sources: [disentanglement_lib/evaluation/udr/evaluate.py:16-21](), [disentanglement_lib/evaluation/udr/metrics/udr.py:16-21]()

---

# Page: Abstract Reasoning

# Abstract Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disentanglement_lib/evaluation/abstract_reasoning/models.py](disentanglement_lib/evaluation/abstract_reasoning/models.py)
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py](disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py)
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py](disentanglement_lib/evaluation/abstract_reasoning/reason.py)
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py](disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py)
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers_test.py](disentanglement_lib/evaluation/abstract_reasoning/relational_layers_test.py)

</details>



This document describes the Abstract Reasoning system within the disentanglement_lib framework. This system implements an evaluation methodology to assess whether disentangled representations are helpful for abstract visual reasoning tasks, as explored in the research paper "Are Disentangled Representations Helpful for Abstract Visual Reasoning?" (NeurIPS, 2019).

## Purpose and Scope

The Abstract Reasoning module provides tools to evaluate disentangled representations on abstract reasoning tasks similar to Raven's Progressive Matrices. It allows researchers to:

1. Generate Procedurally Generated Matrices (PGM) datasets for testing abstract reasoning
2. Evaluate pre-trained disentangled representations on abstract reasoning tasks 
3. Compare performance against various baselines

For information about other evaluation metrics in disentanglement_lib, see the [Evaluation](#8) page.

## System Overview

The Abstract Reasoning system consists of four main components:

```mermaid
flowchart TD
    A["AbstractReasoning"] --> B["PGM Dataset Generation"]
    A --> C["Two-Stage Model"]
    A --> D["Relational Layers"]
    A --> E["Training & Evaluation"]
    
    B --> B1["PGMDataset"]
    B --> B2["PGMInstance"]
    
    C --> C1["Embedding Stage"]
    C --> C2["Reasoning Stage"]
    
    C1 --> C1a["BaselineCNNEmbedder"]
    C1 --> C1b["HubEmbedding"]
    
    C2 --> C2a["OptimizedWildRelNet"]
    
    D --> D1["RelationalLayer"]
    D --> D2["PairwiseEdgeEmbeddings"]
    D --> D3["AddPositionalEncoding"] 
    D --> D4["StackAnswers"]
    
    E --> E1["reason()"]
```

Sources: 
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py:16-23]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:16-45]()
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:16-19]()
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:16-26]()

## Procedurally Generated Matrices (PGM)

The system uses Procedurally Generated Matrices, which are abstract reasoning problems similar to Raven's Progressive Matrices. Each PGM consists of a matrix of images with a missing piece, and multiple answer choices.

### PGM Dataset Generation

```mermaid
flowchart TD
    A["get_pgm_dataset()"] --> B["PGMDataset"]
    B --> C["sample()"]
    C --> D["PGMInstance"]
    D --> E["training_sample()"]
    
    subgraph "PGM Problem Structure"
        F["Context\n(Matrix with missing piece)"] 
        G["Answer Options"]
        H["Correct Position"]
    end
    
    D --> F
    D --> G
    D --> H
    
    subgraph "Options"
        I["Sampling Strategy"]
        I --> I1["easy: random solutions"]
        I --> I2["hard: modified correct solutions"]
        
        J["Relations"]
        J --> J1["1 relation per row"]
        J --> J2["2 relations per row"]
        J --> J3["3 relations per row"]
        J --> J4["mixed relations"]
    end
```

The PGM dataset is generated by:

1. Starting with a ground truth dataset (e.g., DSprites)
2. Quantizing its factors to a manageable size
3. Generating matrices with specific relations between elements
4. Creating correct and incorrect answer options

The system supports two sampling strategies:
- **Easy**: Incorrect answers are random solutions that don't satisfy the constraints
- **Hard**: Incorrect answers are specific modifications of the correct solution, making the task more difficult

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:38-87]()
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:90-166]()
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:184-303]()

## Two-Stage Model Architecture

The abstract reasoning module uses a two-stage model architecture:

```mermaid
flowchart TB
    A["Context Panels"] --> B["Embedding Model"]
    C["Answer Panels"] --> B
    B --> D["Context Embeddings"]
    B --> E["Answer Embeddings"]
    D --> F["Reasoning Model"]
    E --> F
    F --> G["Predicted Answer"]
    
    subgraph "EmbeddingModel Options"
        H["values (baseline)"]
        I["onehot (baseline)"]
        J["BaselineCNNEmbedder"]
        K["HubEmbedding (pre-trained)"]
    end
    
    subgraph "ReasoningModel"
        L["OptimizedWildRelNet"]
    end
```

### Embedding Stage

The embedding stage processes raw images into lower-dimensional representations. The system supports several embedding options:

1. **values**: Uses the integer values of ground-truth factors (baseline)
2. **onehot**: Uses one-hot encodings of ground-truth factors (baseline)
3. **BaselineCNNEmbedder**: A CNN trained from scratch
4. **HubEmbedding**: Uses pre-trained representations from TensorFlow Hub, including disentangled representations from earlier stages in the pipeline

### Reasoning Stage

The reasoning stage processes embeddings to find patterns and select the correct answer. The main implementation is **OptimizedWildRelNet**, based on the Wild Relation Networks architecture from Barrett et al. (2018).

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:27-124]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:127-177]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:180-208]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:211-290]()

## Relational Layers

The relational layers are specialized neural network components designed for relational reasoning tasks:

```mermaid
flowchart TD
    A["RelationalLayer"] --> B["PairwiseEdgeEmbeddings"]
    A --> C["edge_layer (MLP)"]
    A --> D["reduce_layer"]
    
    E["AddPositionalEncoding"] --> E1["Adds position info to embedding"]
    
    F["StackAnswers"] --> F1["Concatenates context with each answer"]
    
    G["MultiDimBatchApply"] --> G1["Applies layer to multidimensional batch"]
    
    subgraph "Data Flow in RelationalLayer"
        H["Input\n(batch_size, num_nodes, num_dims)"] --> B
        B --> I["Edge Embeddings\n(batch_size, num_nodes, num_nodes, 2*num_dims)"]
        I --> C
        C --> J["Updated Edge Embeddings\n(batch_size, num_nodes, num_nodes, num_dims)"]
        J --> D
        D --> K["Output\n(batch_size, num_nodes, num_dims)"]
    end
```

The key components are:

- **RelationalLayer**: Composes other layers to implement relational reasoning, based on Wild Relation Networks
- **PairwiseEdgeEmbeddings**: Creates pairwise connections between all nodes
- **AddPositionalEncoding**: Adds position information to embeddings
- **StackAnswers**: Concatenates each answer with the context panels
- **MultiDimBatchApply**: Utility layer to apply other layers to multidimensional data

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:25-60]()
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:63-71]()
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:124-145]()
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:148-164]()
- [disentanglement_lib/evaluation/abstract_reasoning/relational_layers.py:170-192]()

## Training and Evaluation Process

The abstract reasoning system trains and evaluates models using the `reason()` function:

```mermaid
flowchart TD
    A["reason_with_gin()"] --> B["reason()"]
    B --> C["Create Model & Dataset"]
    C --> D["Training Loop"]
    D --> E["Validation"]
    D --> F["Testing"]
    F --> G["Select Best Model"]
    G --> H["Save Results"]
    
    subgraph "Input/Output"
        I["input_dir\n(pre-trained representation)"] --> B
        B --> J["output_dir\n(results & model checkpoints)"]
    end
    
    subgraph "Parameters"
        K["model: TwoStageModel"]
        L["num_iterations"]
        M["training_steps_per_iteration"]
        N["eval_steps_per_iteration"]
        O["random_seed"]
        P["batch_size"]
    end
```

The training and evaluation process:

1. Sets up the dataset and model
2. If a pre-trained representation is provided, configures HubEmbedding to use it
3. Trains the model for the specified number of iterations
4. Evaluates on validation and test sets at each iteration
5. Selects the best model based on validation accuracy
6. Saves results and model checkpoints

The primary metric for evaluation is accuracy - the percentage of correctly solved PGM problems.

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py:39-63]()
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py:65-200]()

## Using the Abstract Reasoning System

The abstract reasoning system can be used in two primary ways:

### 1. Evaluating Pre-trained Representations

To evaluate a pre-trained representation:

1. Train a disentangled representation model
2. Extract the representation model as a TFHub module
3. Use the `reason()` function with the representation's directory as input

This allows you to assess how well disentangled representations perform on abstract reasoning tasks.

### 2. Comparing Different Embedding Approaches

The system also allows comparison between different embedding strategies:

| Embedding Type | Description | Use Case |
|----------------|-------------|----------|
| values | Direct ground truth factors | Baseline (upper bound) |
| onehot | One-hot encoded factors | Baseline (upper bound) |
| BaselineCNNEmbedder | CNN trained from scratch | Learning-based baseline |
| HubEmbedding | Pre-trained model | Evaluating disentangled representations |

## Configuration

The abstract reasoning system is configured using Gin, allowing for flexible experimentation. Key configuration parameters include:

```
# Dataset configuration
pgm.pgm_type = "easy_1"  # Sampling strategy and number of relations

# Model configuration
TwoStageModel.embedding_model_class = @HubEmbedding
TwoStageModel.reasoning_model_class = @OptimizedWildRelNet

# Training configuration
abstract_reasoning.num_iterations = 20
abstract_reasoning.training_steps_per_iteration = 1000
abstract_reasoning.eval_steps_per_iteration = 100
abstract_reasoning.batch_size = 32
```

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py:65-98]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:27-44]()
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:38-87]()

## Example Flow

Below is an example of how the system processes a PGM problem:

```mermaid
sequenceDiagram
    participant D as PGMDataset
    participant I as PGMInstance
    participant M as TwoStageModel
    participant E as Embedding Model
    participant R as Reasoning Model
    
    D->>I: sample()
    I->>I: training_sample()
    I->>M: features, labels
    M->>E: features["context"], features["answers"]
    E->>M: context_embeddings, answer_embeddings
    M->>R: context_embeddings, answer_embeddings
    R->>M: logits
    M->>M: Calculate accuracy
    M->>M: Update model parameters
```

This diagram shows how a PGM problem flows through the system during training, from dataset generation to model updates.

Sources:
- [disentanglement_lib/evaluation/abstract_reasoning/reason.py:158-182]()
- [disentanglement_lib/evaluation/abstract_reasoning/models.py:66-124]()
- [disentanglement_lib/evaluation/abstract_reasoning/pgm_data.py:109-166]()

## Conclusion

The Abstract Reasoning system provides a methodology for evaluating disentangled representations on abstract reasoning tasks. By comparing performance across different embedding strategies, researchers can assess whether disentangled representations facilitate abstract reasoning capabilities, contributing to the broader question of whether disentangled representations are useful for downstream tasks.

---

# Page: Command-Line Interface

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

# Page: Data Tools

# Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_download_data](bin/dlib_download_data)
- [disentanglement_lib/data/ground_truth/mpi3d.py](disentanglement_lib/data/ground_truth/mpi3d.py)
- [disentanglement_lib/data/ground_truth/named_data.py](disentanglement_lib/data/ground_truth/named_data.py)

</details>



## Purpose and Scope

This document covers the data tools provided by the disentanglement_lib for downloading, accessing, and visualizing the datasets used for disentanglement research. These tools facilitate working with various ground truth datasets that are essential for training and evaluating disentanglement models. For information about the actual models used to learn disentangled representations, see [Models](#6).

## Overview of Data Tools

The disentanglement_lib provides a set of command-line tools and programmatic interfaces for handling datasets. These tools can be categorized as follows:

```mermaid
flowchart TD
    A["Data Tools"] --> B["Dataset Download Tools"]
    A --> C["Dataset Access Interfaces"]
    A --> D["Dataset Visualization Tools"]
    
    B --> B1["dlib_download_data"]
    
    C --> C1["GroundTruthData Interface"]
    C1 --> C2["Named Dataset Access"]
    
    D --> D1["dlib_visualize_dataset"]
```

Sources: [README.md:53-68](), [bin/dlib_download_data]()

## Dataset Download Tool

The `dlib_download_data` command-line tool downloads all required datasets to the current working directory. It handles the downloading and extraction of several datasets used in disentanglement research.

### Usage

```
dlib_download_data
```

This command downloads the following datasets:
- SmallNORB
- Cars3D
- DSprites
- The Scream (used for ScreamDSprites)
- MPI3D (toy version)

### Environment Configuration

After downloading the datasets, it's recommended to set the environment variable `DISENTANGLEMENT_LIB_DATA` to point to the download directory:

```bash
export DISENTANGLEMENT_LIB_DATA=<path to the data directory>
```

If this environment variable is not set, the library will look for datasets in the current working directory.

Sources: [README.md:53-68](), [bin/dlib_download_data]()

## Available Datasets

The disentanglement_lib provides access to several ground truth datasets for disentanglement research:

```mermaid
graph TD
    subgraph "Dataset Hierarchy"
        D["GroundTruthData"] --> D1["DSprites Variants"]
        D --> D2["3D Object Datasets"]
        
        D1 --> D1a["DSprites Full"]
        D1 --> D1b["DSprites NoShape"]
        D1 --> D1c["Color DSprites"]
        D1 --> D1d["Noisy DSprites"]
        D1 --> D1e["Scream DSprites"]
        
        D2 --> D2a["SmallNORB"]
        D2 --> D2b["Cars3D"]
        D2 --> D2c["MPI3D"]
        D2 --> D2d["Shapes3D"]
        
        D2c --> D2c1["MPI3D Toy"]
        D2c --> D2c2["MPI3D Realistic"]
        D2c --> D2c3["MPI3D Real"]
    end
```

### Dataset Details

| Dataset | Description | Factors of Variation | Image Size |
|---------|-------------|----------------------|------------|
| DSprites | Binary images of shapes with different properties | Shape, scale, rotation, x-position, y-position | 64×64×1 |
| Color DSprites | Colored version of DSprites | DSprites factors + color | 64×64×3 |
| Noisy DSprites | DSprites with background noise | DSprites factors + background noise | 64×64×3 |
| Scream DSprites | DSprites with The Scream painting as background | DSprites factors + background | 64×64×3 |
| SmallNORB | Grayscale images of toys | Category, instance, elevation, azimuth, lighting | 96×96×1 |
| Cars3D | Renderings of 3D car models | Car model, elevation, azimuth | 64×64×3 |
| MPI3D | Objects photographed on a robotic arm | Object color, shape, size, camera height, background color, first DOF, second DOF | 64×64×3 |
| Shapes3D | Rendered 3D shapes | Floor color, wall color, object color, object size, object type, azimuth | 64×64×3 |

Sources: [disentanglement_lib/data/ground_truth/named_data.py](), [disentanglement_lib/data/ground_truth/mpi3d.py:16-126](), [README.md:8-9]()

## Dataset Access in Code

The datasets in disentanglement_lib follow a consistent interface design pattern, making them easy to access and use programmatically.

```mermaid
classDiagram
    class GroundTruthData {
        +num_factors() 
        +factors_num_values()
        +observation_shape()
        +sample_factors(num, random_state)
        +sample_observations_from_factors(factors, random_state)
    }
    
    GroundTruthData <|-- DSprites
    GroundTruthData <|-- ColorDSprites
    GroundTruthData <|-- NoisyDSprites
    GroundTruthData <|-- ScreamDSprites
    GroundTruthData <|-- SmallNORB
    GroundTruthData <|-- Cars3D
    GroundTruthData <|-- MPI3D
    GroundTruthData <|-- Shapes3D

    class get_named_ground_truth_data {
        +get(name)
    }
    
    get_named_ground_truth_data --> GroundTruthData : returns
```

### Accessing Datasets

To access a dataset in your code, use the `get_named_ground_truth_data` function:

```python
from disentanglement_lib.data.ground_truth import named_data

# Get a specific dataset
dataset = named_data.get_named_ground_truth_data("dsprites_full")

# Sample random factors and corresponding observations
factors = dataset.sample_factors(10, np.random)  # Sample 10 random factor combinations
observations = dataset.sample_observations_from_factors(factors, np.random)
```

### Available Dataset Names

The following dataset names can be used with `get_named_ground_truth_data`:

- `dsprites_full`: Full DSprites dataset with all factors
- `dsprites_noshape`: DSprites without the shape factor
- `color_dsprites`: Colored version of DSprites
- `noisy_dsprites`: DSprites with random noise background
- `scream_dsprites`: DSprites with The Scream painting background
- `smallnorb`: SmallNORB dataset
- `cars3d`: Cars3D dataset
- `mpi3d_toy`: Simplistic rendered MPI3D images
- `mpi3d_realistic`: Realistic rendered MPI3D images
- `mpi3d_real`: Real-world MPI3D images
- `shapes3d`: Shapes3D dataset
- `dummy_data`: Simple dummy data for testing

Sources: [disentanglement_lib/data/ground_truth/named_data.py:16-65](), [disentanglement_lib/data/ground_truth/mpi3d.py:28-125]()

## MPI3D Dataset Details

The MPI3D datasets were introduced as part of the NEURIPS 2019 Disentanglement Competition. There are three variants with increasing realism:

1. **MPI3D Toy** (mpi3d_toy): Simplistic rendered images
2. **MPI3D Realistic** (mpi3d_realistic): Realistic rendered images
3. **MPI3D Real** (mpi3d_real): Real-world images

### Factors of Variation

The MPI3D datasets contain the following factors of variation:

| Factor Index | Description | Values (Toy/Realistic) | Values (Real) |
|--------------|-------------|------------------------|---------------|
| 0 | Object color | 4 | 6 |
| 1 | Object shape | 4 | 6 |
| 2 | Object size | 2 | 2 |
| 3 | Camera height | 3 | 3 |
| 4 | Background colors | 3 | 3 |
| 5 | First DOF | 40 | 40 |
| 6 | Second DOF | 40 | 40 |

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:16-126](), [README.md:208-218]()

## Dataset Visualization Tool

The disentanglement_lib provides a visualization tool for inspecting the datasets.

### Usage

```
dlib_visualize_dataset
```

This command generates visualizations of the selected dataset, showing examples of the images and how they vary along different factors of variation.

Sources: [README.md:136-136]()

## Summary

The data tools in disentanglement_lib provide a comprehensive framework for downloading, accessing, and visualizing datasets used in disentanglement research. The consistent interface design makes it easy to work with different datasets programmatically, while the command-line tools simplify data management tasks.

To get started:
1. Download the datasets using `dlib_download_data`
2. Set the `DISENTANGLEMENT_LIB_DATA` environment variable (optional)
3. Access datasets in code using `get_named_ground_truth_data`
4. Visualize datasets using `dlib_visualize_dataset`

---

# Page: Training Tools

# Training Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_reproduce_jmlr](bin/dlib_reproduce_jmlr)
- [bin/dlib_train_semi_supervised](bin/dlib_train_semi_supervised)

</details>



This page documents the command-line training tools in DisentanglementLib. These tools enable training disentanglement models with different approaches (unsupervised, semi-supervised, and weakly-supervised) and configuration settings. For information about the models themselves, see [Models](#6), and for information about evaluation after training, see [Evaluation and Analysis Tools](#11.3).

## Training Tools Overview

DisentanglementLib provides several command-line tools for training disentanglement models. Each tool addresses a specific training scenario or approach to learning disentangled representations.

```mermaid
flowchart TD
    subgraph "Training Tools"
        dlibtrain["dlib_train"]
        dlibreproduce["dlib_reproduce"]
        dlibtrainsemi["dlib_train_semi_supervised"]
        dlibreproweak["dlib_reproduce_weakly_supervised"]
    end
    
    subgraph "Approaches"
        unsupervised["Unsupervised Training"]
        semisupervised["Semi-Supervised Training"]
        weaksupervised["Weakly-Supervised Training"]
        reproduction["Experiment Reproduction"]
    end
    
    dlibtrain --> unsupervised
    dlibtrainsemi --> semisupervised
    dlibreproweak --> weaksupervised
    dlibreproduce --> reproduction
    reproduction -.-> unsupervised
    reproduction -.-> semisupervised
    reproduction -.-> weaksupervised
```

Sources: [README.md:98-107](), [README.md:71-81](), [README.md:289-296](), [README.md:304-315]()

## Basic Training Tool (dlib_train)

The `dlib_train` command-line tool is used for training unsupervised disentanglement models. It uses Gin configuration files to specify the model architecture, hyperparameters, and other training settings.

### Usage

```
dlib_train --gin_config=<path_to_gin_config> --model_dir=<output_directory>
```

### Key Parameters

- `--gin_config`: Path to the Gin configuration file that specifies the model and training parameters
- `--model_dir`: Directory where the trained model and results will be saved
- `--overwrite`: (Optional) Whether to overwrite existing output directory

### Output Structure

After training, the following are saved in the specified model directory:

1. TensorFlow checkpoints (`tf_checkpoint` subfolder)
2. Trained model as a TFHub module (`tfhub` subfolder)
3. Configuration settings and experimental results (`results` subfolder)
   - `gin` subfolder: Operative gin config
   - `json` subfolder: Config and results in JSON format
   - `aggregate` subfolder: Aggregated results from all preceding steps

Sources: [README.md:98-107](), [README.md:139-146]()

## Experiment Reproduction Tool (dlib_reproduce)

The `dlib_reproduce` tool offers a streamlined way to reproduce the experiments from the paper "Challenging Common Assumptions in the Unsupervised Learning of Disentangled Representations" or to run a complete training and evaluation pipeline on your own models.

### Usage

For reproducing paper experiments:
```
dlib_reproduce --model_num=<model_id>
```

For training and evaluating your own model:
```
dlib_reproduce --model_dir=<model_output_directory> --output_directory=<output>
```

### Key Parameters

- `--model_num`: ID of which model to train (between 0 and 12,599)
- `--model_dir`: (Alternative to model_num) Directory with a pre-trained model
- `--output_directory`: Directory where all outputs will be saved
- `--only_print`: (Optional) Only print the configuration without training

### Workflow Diagram

```mermaid
flowchart LR
    subgraph "dlib_reproduce Pipeline"
        direction LR
        config["Model Configuration"]
        train["Train Model"]
        visualize["Visualize Model"]
        postprocess["Postprocess Representations"]
        evaluate["Evaluate Metrics"]
        aggregate["Aggregate Results"]
    end
    
    config --> train
    train --> visualize
    train --> postprocess
    postprocess --> evaluate
    evaluate --> aggregate
```

Sources: [README.md:71-81](), [bin/dlib_reproduce_jmlr:17-175]()

## Semi-Supervised Training Tool (dlib_train_semi_supervised)

For scenarios where you have a small number of labeled examples, DisentanglementLib provides a semi-supervised training approach through the `dlib_train_semi_supervised` tool.

### Usage

```
dlib_train_semi_supervised --model_dir=<output_directory> \
  --gin_model_dir=<config_dir> \
  --gin_file_name=<config_filename>
```

### Key Parameters

- `--model_dir`: Directory to save the trained model
- `--gin_model_dir`: Directory containing the Gin configuration files
- `--gin_file_name`: Name of the Gin configuration file
- `--gin_config`: (Alternative) List of paths to the config files
- `--gin_bindings`: Additional Gin parameter bindings
- `--overwrite`: Whether to overwrite output directory

Sources: [bin/dlib_train_semi_supervised:17-57](), [README.md:304-315]()

## Weakly-Supervised Training Tool (dlib_reproduce_weakly_supervised)

For scenarios with weaker forms of supervision, the `dlib_reproduce_weakly_supervised` tool implements the methods from the paper "Weakly-Supervised Disentanglement Without Compromises".

### Usage

```
dlib_reproduce_weakly_supervised --output_directory=<output> \
  --gin_model_config_dir=<dir> \
  --gin_model_config_name=<name> \
  --gin_postprocess_config_glob=<postprocess_configs> \
  --gin_evaluation_config_glob=<eval_configs> \
  --pipeline_seed=<seed>
```

### Key Parameters

- `--output_directory`: Directory for all outputs
- `--gin_model_config_dir`: Directory with model configurations
- `--gin_model_config_name`: Name of the model configuration file
- `--gin_postprocess_config_glob`: Pattern for postprocessing configuration files
- `--gin_evaluation_config_glob`: Pattern for evaluation configuration files
- `--pipeline_seed`: Random seed for the training pipeline

Sources: [README.md:289-296]()

## Training Configuration System

All training tools in DisentanglementLib use the Gin configuration system for specifying models and hyperparameters. This allows for flexible experimentation without code changes.

```mermaid
flowchart TD
    subgraph "Training Configuration System"
        ginConfig["Gin Configuration"]
        configFiles["Configuration Files"]
        bindings["Parameter Bindings"]
        
        ginConfig --> configFiles
        ginConfig --> bindings
    end
    
    subgraph "Example Configuration Types"
        modelConfig["Model Configuration:
        - Architecture
        - Hyperparameters
        - Optimizer settings"]
        
        dataConfig["Data Configuration:
        - Dataset
        - Preprocessing
        - Batch size"]
        
        trainingConfig["Training Configuration:
        - Iterations
        - Random seed
        - Logging frequency"]
    end
    
    configFiles --> modelConfig
    configFiles --> dataConfig
    configFiles --> trainingConfig
    
    subgraph "Training Pipeline"
        trainModule["train.py/train_with_gin()"]
        trainResult["Trained Model & Results"]
    end
    
    modelConfig --> trainModule
    dataConfig --> trainModule
    trainingConfig --> trainModule
    bindings --> trainModule
    trainModule --> trainResult
```

Sources: [README.md:93-107](), [bin/dlib_train_semi_supervised:26-43](), [bin/dlib_reproduce_jmlr:40-65]()

## Training Results and Outputs

All training tools generate consistent output structures to facilitate evaluation and comparison. The typical output structure is shown below:

| Directory | Description |
|-----------|-------------|
| `model/` | Contains the trained model |
| `model/tf_checkpoint/` | TensorFlow checkpoints of the model |
| `model/tfhub/` | Trained model as a TFHub module |
| `model/results/` | Configuration settings and results |
| `model/results/gin/` | Operative gin configuration |
| `model/results/json/` | Configuration and results in JSON format |
| `model/results/aggregate/` | Aggregated results |
| `visualizations/` | Visualizations of the model (if using dlib_reproduce) |
| `postprocessed/` | Extracted representations (if using dlib_reproduce) |
| `metrics/` | Evaluation metrics (if using dlib_reproduce) |

Sources: [README.md:139-146]()

## Training Workflow Example

The following diagram illustrates a typical workflow using the training tools:

```mermaid
flowchart LR
    subgraph "Standard Workflow"
        direction LR
        download["dlib_download_data"]
        config["Prepare Gin Config"]
        train["dlib_train"]
        postproc["dlib_postprocess"]
        eval["dlib_evaluate"]
        vis["dlib_visualize_model"]
    end
    
    subgraph "Alternative Approaches"
        direction LR
        reproduce["dlib_reproduce"]
        semi["dlib_train_semi_supervised"]
        weak["dlib_reproduce_weakly_supervised"]
    end
    
    download --> config
    config --> train
    train --> postproc
    postproc --> eval
    eval --> vis
    
    download -.-> reproduce
    download -.-> semi
    download -.-> weak
    
    reproduce --> postproc
    semi --> postproc
    weak --> postproc
```

Sources: [README.md:20-30]()

## Example Training Commands

### Unsupervised Training

```
# Basic training with custom configuration
dlib_train --gin_config=examples/model.gin --model_dir=output/my_model

# Reproduce a model from the paper
dlib_reproduce --model_num=42 --output_directory=output/reproduced_model
```

### Semi-Supervised Training

```
# Semi-supervised training with few labels
dlib_reproduce_semi_supervised --output_directory=output/semi_supervised \
   --gin_model_config_dir=configs/semi_supervised \
   --gin_model_config_name=semi_vae.gin \
   --gin_postprocess_config_glob="postprocess/*.gin" \
   --gin_evaluation_config_glob="evaluation/*.gin" \
   --gin_validation_config_glob="validation/*.gin" \
   --pipeline_seed=42 \
   --eval_seed=42 \
   --supervised_seed=42 \
   --num_labelled_samples=100 \
   --train_percentage=0.9 \
   --labeller_fn="@perfect_labeller"
```

### Weakly-Supervised Training

```
# Weakly-supervised training
dlib_reproduce_weakly_supervised --output_directory=output/weakly_supervised \
   --gin_model_config_dir=configs/weakly_supervised \
   --gin_model_config_name=weak_vae.gin \
   --gin_postprocess_config_glob="postprocess/*.gin" \
   --gin_evaluation_config_glob="evaluation/*.gin" \
   --pipeline_seed=42
```

Sources: [README.md:98-107](), [README.md:71-81](), [README.md:289-296](), [README.md:304-315]()

---

# Page: Evaluation and Analysis Tools

# Evaluation and Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/dlib_evaluate](bin/dlib_evaluate)
- [bin/dlib_udr](bin/dlib_udr)

</details>



This document covers the evaluation and analysis tools provided by disentanglement_lib for assessing the quality of disentangled representations. These tools enable researchers to quantitatively evaluate models, compare different approaches, and analyze results across experiments. For information about the evaluation metrics themselves, see [Evaluation](#8).

## Overview of Evaluation Process

The evaluation step in disentanglement_lib takes a trained model's representation function (usually obtained after the postprocessing step) and computes various disentanglement metrics to assess how well the model discovers the underlying factors of variation in the data.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Trained Model"] --> B["Postprocessed\nRepresentation Function"]
        B --> C["Evaluation\nMetrics Computation"]
        C --> D["Results\nStorage"]
        D --> E["Results\nAggregation"]
        E --> F["Analysis &\nVisualization"]
    end

    subgraph "Available Metrics"
        M1["Factor VAE Score"]
        M2["DCI"]
        M3["MIG"]
        M4["SAP Score"]
        M5["IRS"]
        M6["Beta VAE"]
        M7["UDR"]
    end

    C -.- M1
    C -.- M2
    C -.- M3
    C -.- M4
    C -.- M5
    C -.- M6
    C -.- M7
```

Sources: [README.md:24-25]()

## Command-Line Tools

disentanglement_lib provides several command-line tools for evaluation and analysis:

### dlib_evaluate

The `dlib_evaluate` tool computes disentanglement metrics for a trained model. It can evaluate a single metric or multiple metrics in one run.

```mermaid
flowchart LR
    subgraph "dlib_evaluate"
        direction TB
        A["Input: Representation\nFunction"] --> B["evaluate.evaluate_with_gin()"]
        B --> C["Output: Metric\nScores"]
        
        D["Configuration"] --> B
        D --> D1["--gin_config"]
        D --> D2["--gin_bindings"]
        D --> D3["--gin_evaluation_config_glob"]
    end
```

Usage:

```bash
# Evaluate a single metric
dlib_evaluate --input_dir=/path/to/representation --output_dir=/path/to/output \
  --gin_config=path/to/metric/config.gin

# Evaluate multiple metrics
dlib_evaluate --input_dir=/path/to/representation --output_dir=/path/to/output \
  --gin_evaluation_config_glob="path/to/metrics/*.gin"
```

Sources: [bin/dlib_evaluate:17-64]()

### dlib_udr

The `dlib_udr` tool implements Unsupervised Disentanglement Ranking (UDR) for model selection without ground-truth labels.

```mermaid
flowchart TD
    subgraph "dlib_udr"
        A["Input: Multiple\nTrained Models"] --> B["UDR Evaluation"]
        B --> C["Ranking of Models\nw/o Ground Truth"]
        
        D["Configuration"] --> B
        D --> D1["--gin_config"]
        D --> D2["--gin_bindings"]
        D --> D3["--gin_evaluation_config_glob"]
    end
```

Usage:

```bash
dlib_udr --model_dirs=model_dir1,model_dir2,model_dir3 \
  --output_dir=/path/to/output
```

Sources: [bin/dlib_udr:17-59](), [README.md:265-282]()

### dlib_aggregate_results

The `dlib_aggregate_results` tool aggregates evaluation results from multiple experiments into a single JSON file for easier analysis.

```mermaid
flowchart LR
    subgraph "dlib_aggregate_results"
        A["Input: Multiple\nEvaluation Results"] --> B["Aggregate\nResults"]
        B --> C["Output: Consolidated\nJSON File"]
        
        D["glob pattern"] --> B
    end
```

Usage:

```bash
dlib_aggregate_results --output_path=results.json \
  --result_file_pattern="*/*/metrics/*/*/results/aggregate/evaluation.json"
```

Sources: [README.md:83-89](), [README.md:149-163]()

## Results Organization and Structure

The evaluation tools generate a structured output directory containing all results in both Gin and JSON formats.

```mermaid
flowchart TD
    subgraph "Evaluation Output Structure"
        A["output_dir/"] --> B["results/"]
        B --> C["gin/"]
        B --> D["json/"]
        B --> E["aggregate/"]
        
        C --> C1["operative_config.gin"]
        D --> D1["evaluation.json"]
        E --> E1["evaluation.json"]
    end
```

The JSON results contain:
- The metric name and its computed value
- Configuration parameters used
- Additional details specific to each metric

Sources: [README.md:138-147]()

## Using the Evaluation Pipeline

### Basic Evaluation Workflow

To evaluate a trained model with multiple metrics:

1. Train a model using `dlib_train`
2. Postprocess the model using `dlib_postprocess`
3. Evaluate the representation with `dlib_evaluate`

Alternatively, you can use the `dlib_reproduce` command to run the entire pipeline:

```bash
dlib_reproduce --model_dir=/path/to/model --output_directory=/path/to/output
```

### Customizing Evaluation

You can customize the evaluation process by:

1. Creating custom Gin configuration files for specific metrics
2. Using `--gin_bindings` to override configuration parameters
3. Implementing new metrics by extending the evaluation framework

Example of a custom evaluation:

```bash
dlib_evaluate --input_dir=/path/to/model --output_dir=/path/to/output \
  --gin_config=metrics/factor_vae.gin \
  --gin_bindings="evaluation.num_train=10000" \
  --gin_bindings="evaluation.num_test=5000"
```

Sources: [README.md:93-107]()

## Analyzing Results

After running evaluations, you can access the aggregated results programmatically:

```python
from disentanglement_lib.utils import aggregate_results
df = aggregate_results.load_aggregated_json_results('results.json')
```

This returns a pandas DataFrame containing all evaluation results, which you can then analyze, plot, or export.

### Advanced Analysis with UDR

UDR provides a method for ranking models without ground-truth labels:

```bash
dlib_udr --model_dirs=model1,model2,model3 --output_directory=udr_results
```

The resulting scores can be found in `udr_results/results/aggregate/evaluation.json` under the `model_scores` attribute.

Sources: [README.md:159-163](), [README.md:273-282]()

## Complete Evaluation System Architecture

The following diagram shows how the evaluation components connect to the broader disentanglement_lib architecture:

```mermaid
flowchart TD
    subgraph "disentanglement_lib Evaluation System"
        direction TB
        
        subgraph "Input"
            A["GroundTruthData"]
            B["RepresentationFunction"]
        end
        
        subgraph "Core System"
            C["evaluation.evaluate()"]
            D["metrics.XXX_metric()"]
            
            subgraph "Metrics Implementation"
                D1["metrics.factor_vae.compute_factor_vae()"]
                D2["metrics.dci.compute_dci()"]
                D3["metrics.mig.compute_mig()"]
                D4["metrics.sap.compute_sap()"]
                D5["metrics.irs.compute_irs()"]
            end
            
            C --> D
            D --> D1
            D --> D2
            D --> D3
            D --> D4
            D --> D5
        end
        
        subgraph "UDR System"
            U1["udr.evaluate.evaluate()"]
            U2["udr.metrics"]
        end
        
        subgraph "Output"
            E["JSON Results"]
            F["Results Aggregation"]
            G["Visualization"]
        end
        
        A --> C
        B --> C
        
        B --> U1
        U1 --> U2
        
        C --> E
        U1 --> E
        E --> F
        F --> G
    end
```

Sources: [README.md:184-187]()

## Example Evaluation Configuration

Here's an example Gin configuration for the Factor VAE metric:

```
# Metric
evaluation.evaluation_fn = @factor_vae
factor_vae.num_variance_estimate = 10000
factor_vae.num_train = 10000
factor_vae.num_test = 5000
factor_vae.batch_size = 64

# Dataset
dataset.name = "dsprites_full"
```

To evaluate multiple models with different metrics, you can create a directory structure with configuration files for each metric, then use the glob pattern to evaluate them all:

```
configs/
  ├── factor_vae.gin
  ├── dci.gin
  ├── mig.gin
  ├── sap.gin
  └── irs.gin
```

```bash
dlib_evaluate --input_dir=model --output_dir=results \
  --gin_evaluation_config_glob="configs/*.gin"
```

Sources: [bin/dlib_evaluate:43-59]()

## Integration with Other Components

The evaluation tools integrate with other components of disentanglement_lib:

| Component | Integration with Evaluation |
|-----------|----------------------------|
| Training | Provides models to evaluate |
| Postprocessing | Creates representation functions needed for evaluation |
| Visualization | Uses evaluation results to create visualizations |
| Results | Stores evaluation results in standardized formats |
| UDR | Uses evaluation to rank models without ground truth |

Sources: [README.md:20-26](), [README.md:164-202]()

## Common Use Cases

1. **Comparing model variants**: Evaluate the same model architecture with different hyperparameters
2. **Benchmarking**: Compare your model against standard baselines
3. **Ablation studies**: Evaluate the impact of removing specific components
4. **Cross-dataset evaluation**: Test how well disentanglement transfers across datasets
5. **UDR model selection**: Select models without using ground-truth factors

Sources: [README.md:109-132]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [disentanglement_lib/config/sample/irs/irs.gin](disentanglement_lib/config/sample/irs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/irs.gin)
- [disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin](disentanglement_lib/config/tests/evaluation/evaluate_test_configs/reduced_downstream_task.gin)
- [disentanglement_lib/config/tests/methods/udr/udr.gin](disentanglement_lib/config/tests/methods/udr/udr.gin)

</details>



The Configuration system in disentanglement_lib provides a flexible framework for managing hyperparameters, component selection, and experimental setups. This page explains how configuration works, how to create and modify configurations, and how they interface with the rest of the library.

## Introduction to Gin Configuration

disentanglement_lib uses [Gin](https://github.com/google/gin-config), a lightweight configuration framework for Python, to manage all configuration settings. Gin provides dependency injection that allows flexible configuration of Python code without modifying the underlying codebase.

Key benefits of the Gin configuration system in disentanglement_lib:

- **Reproducibility**: Configurations capture every experimental detail for perfect replication
- **Modularity**: Components can be swapped by changing configuration settings
- **Extensibility**: New experiments can be defined with minimal code changes
- **Transparency**: All settings are explicitly defined in configuration files

Sources: [README.md:92-94](), [README.md:18]()

## Configuration System Architecture

The diagram below illustrates how the configuration system integrates with the overall architecture of disentanglement_lib:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ginConfig["Gin Configuration Files (.gin)"]
        ginBindings["Command-line Gin Bindings"]
        sweep["Configuration Sweeps"]
    end

    subgraph "Command Line Tools"
        train["dlib_train"]
        evaluate["dlib_evaluate"]
        reproduce["dlib_reproduce"]
        other["Other CLI Tools"]
    end

    subgraph "disentanglement_lib Components"
        models["Models (VAEs)"]
        datasets["Datasets"]
        metrics["Evaluation Metrics"]
        visualizations["Visualizations"]
    end

    ginConfig --> train
    ginConfig --> evaluate
    ginConfig --> reproduce
    ginConfig --> other
    
    ginBindings --> train
    ginBindings --> evaluate
    ginBindings --> reproduce
    
    sweep --> reproduce
    
    train --> models
    train --> datasets
    
    evaluate --> metrics
    evaluate --> datasets
    
    reproduce --> train
    reproduce --> evaluate
```

Sources: [README.md:20-30](), [README.md:92-107]()

## Configuration File Structure

A typical Gin configuration file in disentanglement_lib follows this structure:

```mermaid
graph TD
    A["Gin Configuration File (.gin)"] --> B["Component Selection"]
    A --> C["Hyperparameter Settings"]
    A --> D["Dataset Configuration"]
    A --> E["Random Seeds"]
    
    B --> B1["evaluation.evaluation_fn = @metric_name"]
    C --> C1["metric_name.batch_size = 16"]
    C --> C2["metric_name.num_train = 10000"]
    D --> D1["dataset.name = 'dsprites'"]
    E --> E1["evaluation.random_seed = 0"]
```

The configuration files are organized in the repository by component type and purpose:

- `disentanglement_lib/config/unsupervised_study_v1/`: Main study configs
- `disentanglement_lib/config/sample/`: Example configs
- `disentanglement_lib/config/tests/`: Test configs

Sources: [disentanglement_lib/config/sample/irs/irs.gin:1-23](), [disentanglement_lib/config/tests/methods/udr/udr.gin:1-24]()

## Configuration Example Breakdown

Let's examine a sample configuration file:

```
evaluation.evaluation_fn = @irs
dataset.name="auto"
evaluation.random_seed = 0
irs.num_train=10000
irs.batch_size=16
discretizer.num_bins=20
discretizer.discretizer_fn=@histogram_discretizer
```

This defines:
- The evaluation function to use (`irs`)
- The dataset to use (automatically detected based on context)
- A random seed for reproducibility
- IRS-specific parameters (training samples, batch size)
- Discretizer settings for the IRS metric

Each line follows the pattern `module.parameter = value` or `module.parameter = @reference` where `@reference` points to another configurable object.

Sources: [disentanglement_lib/config/sample/irs/irs.gin:16-22]()

## Using Configurations with Command-Line Tools

The following table shows how configurations are used with disentanglement_lib's command-line tools:

| Command | Description | Configuration Usage |
|---------|-------------|---------------------|
| `dlib_train` | Trains a model | `--gin_config=examples/model.gin --model_dir=<output_dir>` |
| `dlib_evaluate` | Evaluates a model | `--gin_config=metrics.gin --model_dir=<model_dir> --output_dir=<output_dir>` |
| `dlib_reproduce` | Runs full pipeline | `--model_num=<id>` or `--model_dir=<dir> --output_directory=<dir>` |
| `dlib_visualize_model` | Creates visualizations | Uses model's configuration |
| `dlib_postprocess` | Extracts representations | `--gin_config=postprocess.gin --model_dir=<dir> --output_dir=<dir>` |

When using these commands, you can also override specific configuration parameters with the `--gin_param` flag:

```
dlib_train --gin_config=model.gin --model_dir=output --gin_param="model.beta=5.0"
```

Sources: [README.md:97-107]()

## Configuration Flow

The diagram below shows the flow of configuration through the system when running an experiment:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Tool"
    participant Gin as "Gin Framework"
    participant Components as "disentanglement_lib Components"
    participant Storage as "Results Storage"
    
    User->>CLI: Run with --gin_config
    CLI->>Gin: Parse config file
    CLI->>Gin: Apply command-line overrides
    Gin->>Components: Configure components
    Components->>Components: Execute with config
    Components->>Storage: Save results
    Storage->>Storage: Save operative config
    CLI->>User: Return status
```

Note that the operative configuration (the exact configuration used for the experiment) is saved alongside the results for reproducibility.

Sources: [README.md:138-147]()

## Creating Your Own Configurations

To create a new configuration for your experiment:

1. Start with an existing configuration file as a template
2. Modify parameters to suit your experiment
3. Save as a new `.gin` file
4. Use with the appropriate command-line tool

Example workflow for creating a custom model configuration:

```
# Start with a copy of an existing configuration
cp disentanglement_lib/config/sample/model/beta_vae.gin my_model.gin

# Edit the parameters
# Use with dlib_train
dlib_train --gin_config=my_model.gin --model_dir=output
```

Best practices:
- Keep configurations modular and focused
- Document configuration choices with comments
- Test configurations with small datasets first
- Save configurations with meaningful names

Sources: [README.md:92-107](), [README.md:109-111]()

## Configuration Sweeps

disentanglement_lib supports systematic hyperparameter exploration through configuration sweeps. The main paper's experiments were conducted using a large-scale configuration sweep defined in `disentanglement_lib/config/unsupervised_study_v1/sweep.py`.

Each model in the sweep has a unique ID (0 to 12,599) and can be reproduced with:

```
dlib_reproduce --model_num=<id>
```

The sweep system:
1. Generates combinations of hyperparameters
2. Assigns each combination a unique ID
3. Enables reproducible experiments with that ID
4. Facilitates systematic exploration of the parameter space

Sources: [README.md:70-81](), [README.md:189-192]()

## Configuration Propagation and Storage

An important aspect of the configuration system is how it preserves and propagates configuration details:

```mermaid
graph TD
    A["Training Step"] --> B["Results/gin/train.gin"]
    A --> C["Results/json/train.json"]
    A --> D["Results/aggregate/train.json"]
    
    E["Postprocessing Step"] --> F["Results/gin/postprocess.gin"]
    E --> G["Results/json/postprocess.json"]
    E --> H["Results/aggregate/postprocess.json"]
    
    I["Evaluation Step"] --> J["Results/gin/evaluation.gin"]
    I --> K["Results/json/evaluation.json"]
    I --> L["Results/aggregate/evaluation.json"]

    B -.-> F
    C -.-> G
    D -.-> H
    
    F -.-> J
    G -.-> K
    H -.-> L
```

At each stage, the configuration is:
1. Saved in its original gin format
2. Converted to JSON for easier parsing
3. Aggregated with previous steps' configurations
4. Passed on to the next step

This ensures complete reproducibility and traceability of all experiments.

Sources: [README.md:138-147]()

## Conclusion

The Gin-based configuration system is central to disentanglement_lib's design, providing the flexibility and reproducibility needed for disentanglement research. By separating configuration from code, it enables researchers to focus on experimental design without modifying the underlying library.

For more information on specific components that can be configured:
- For model configuration details, see [Models](#6)
- For dataset configuration options, see [Datasets](#5)
- For evaluation metric configuration, see [Evaluation](#8)
- For command-line tool usage, see [Command-Line Interface](#11)

Sources: [README.md:92-94](), [README.md:138-147]()