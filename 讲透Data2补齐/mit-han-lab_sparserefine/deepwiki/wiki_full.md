# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/overview.png](figures/overview.png)
- [sparserefine/__init__.py](sparserefine/__init__.py)

</details>



SparseRefine is a novel approach designed to enhance dense low-resolution semantic segmentation predictions with sparse high-resolution refinements. This method can be integrated into existing semantic segmentation models, offering significant speedups (1.5 to 3.7 times) with negligible accuracy loss on datasets like Cityscapes [README.md:6-6]().

The core idea is to identify and refine only the most uncertain or critical pixels from a low-resolution prediction, rather than processing the entire high-resolution image densely. This selective refinement leads to computational efficiency while maintaining high-quality segmentation.

This page provides a high-level overview of the SparseRefine project, its repository structure, and key concepts. Detailed information on installation, data preparation, training, and specific architectural components can be found in the linked child pages.

## Core Concept: Sparse Refinement

SparseRefine operates by taking dense, low-resolution segmentation logits from an existing model and selectively refining them at high resolution. This process involves identifying regions where the initial prediction is uncertain and then applying a specialized sparse neural network to improve the segmentation quality in those specific areas. The final output is an ensemble of the original low-resolution prediction and the high-resolution sparse refinement.

### Sparse Refinement Process
```mermaid
graph TD
    A[Dense Low-Res Logits] --> B{Selector};
    B --> C{Featurizer};
    C --> D[Sparse Backbone];
    D --> E[Sparse Classifier];
    E --> F[Ensembler];
    F --> G[Refined High-Res Logits];
    A --> F;
```
Sources: [README.md:4-4]()

## Repository Layout

The SparseRefine repository is organized to facilitate easy setup, configuration, and experimentation. Key directories include:

*   `configs/`: Contains Hydra configuration files for data, models, and experiments.
*   `scripts/`: Holds executable scripts for training and other operations.
*   `sparserefine/`: The main source code directory, containing model definitions, data utilities, and training components.
*   `dataset/`: Expected location for Cityscapes data and pre-computed low-resolution logits.

For details on setting up the environment and preparing data, see [Getting Started](#1.1).

## Performance and Speedups

SparseRefine has demonstrated significant speedups when applied to various state-of-the-art semantic segmentation models, including HRNet-W48, SegFormer-B5, Mask2Former-T/L, and SegNeXt-L on the Cityscapes dataset [README.md:6-6](). These speedups range from 1.5 to 3.7 times, with minimal to no loss in accuracy. This efficiency gain is attributed to the sparse processing of high-resolution information, avoiding redundant computations on areas where the low-resolution prediction is already confident.

## Getting Started

To begin using SparseRefine, you will need to clone the repository, set up the Python environment, and prepare the necessary datasets and pre-computed low-resolution logits.

The installation process involves creating a `conda` environment, installing dependencies from `requirements.txt`, and installing `torchsparse` [README.md:10-18](). Data preparation requires downloading the Cityscapes dataset and generating or downloading low-resolution logits from baseline models, placing them in a specific directory structure [README.md:22-37]().

For detailed instructions on installation, data preparation, and running training/debugging commands, see [Getting Started](#1.1).

## End-to-End Training Flow

The training process for SparseRefine is orchestrated using `scripts/train.py` [README.md:46-46](), which leverages Hydra for configuration management and PyTorch Lightning for training infrastructure. This setup allows for flexible configuration of models, datasets, and training parameters.

Hydra manages the configuration files located in the `configs/` directory, enabling easy experimentation with different models and settings [README.md:43-43](). PyTorch Lightning handles the training loop, data loading, and logging, providing a structured and scalable training environment.

For a comprehensive understanding of how these components integrate to form the end-to-end training flow, see [End-to-End Training Flow](#1.2).

Sources: [README.md:1-75]()

---

# Page: Getting Started

# 1.1. Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [run.sh](run.sh)

</details>



This page provides instructions for setting up the SparseRefine codebase, including environment installation, data preparation, and executing training and debugging commands.

## Installation

The SparseRefine codebase can be set up using `conda` for environment management and `pip` for package installation.

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/mit-han-lab/sparserefine.git
    cd sparserefine
    ```
    Sources: [README.md:13-14]()

2.  **Create a conda environment**:
    ```bash
    conda create -n sparserefine python=3.10
    conda activate sparserefine
    ```
    This creates a new conda environment named `sparserefine` with Python 3.10.
    Sources: [README.md:15]()

3.  **Install core requirements**:
    ```bash
    pip install -r requirements.txt
    ```
    This command installs the dependencies listed in `requirements.txt`. Key packages include `hydra-core`, `lightning`, `mmcv`, `spconv-cu117`, `tensorboardX`, and `wandb`. The `-f` flag specifies an extra index URL for `mmcv` compatible with CUDA 11.7 and PyTorch 2.0.
    Sources: [README.md:16](), [requirements.txt:1-7]()

4.  **Install TorchSparse**:
    ```bash
    pip install git+https://github.com/mit-han-lab/torchsparse
    ```
    TorchSparse is a crucial dependency for sparse operations within the SparseRefine framework.
    Sources: [README.md:17]()

### Docker Setup

Alternatively, you can use Docker to set up the environment. The `run.sh` script handles building the Docker image and running commands within it.

**Dockerfile Overview**
The `Dockerfile` [Dockerfile:1-6]() uses `pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime` as its base image. It installs `ffmpeg`, `libsm6`, and `libxext6` via `apt-get`, and then copies `requirements.txt` into the container to install Python dependencies using `pip`.

**`run.sh` Script**
The `run.sh` script [run.sh:1-16]() performs the following actions:
1.  **Builds the Docker image**: It uses the current directory name as the Docker image tag.
    ```bash
    DOCKER_NAME=$(basename $(pwd))
    docker build . -t $DOCKER_NAME
    ```
    Sources: [run.sh:1-3]()
2.  **Runs a Docker container**: It uses `wandb docker-run` to execute commands within the container, configuring GPU access, volume mounts, environment variables, and resource limits.
    *   `--gpus all`: Grants access to all available GPUs.
    *   `--user $(id -u):$(id -g)`: Maps the current host user and group IDs to the container.
    *   `--volume $(pwd):/workspace`: Mounts the current working directory on the host to `/workspace` inside the container.
    *   `--volume /dataset:/dataset`: Mounts the host's `/dataset` directory to `/dataset` in the container, which is essential for data access.
    *   `--env PYTHONPATH=.`: Adds the current directory to the Python path within the container.
    *   `--env WANDB_CACHE_DIR=/tmp/wandb/cache/` and `--env WANDB_CONFIG_DIR=/tmp/wandb/config/`: Configures W&B cache and config directories.
    *   `--ipc=host`: Uses the host's IPC namespace.
    *   `--ulimit memlock=-1` and `--ulimit stack=67108864`: Sets memory lock and stack size limits.
    *   `--interactive --tty --rm`: Runs the container in interactive mode, allocates a pseudo-TTY, and removes the container upon exit.
    *   `$DOCKER_NAME "$@"`: Executes the command passed to `run.sh` within the built Docker image.
    Sources: [run.sh:4-16]()

```mermaid
graph TD
    A[User executes ./run.sh <command>] --> B{run.sh script}
    B --> C[Determine DOCKER_NAME from current directory]
    C --> D[docker build . -t $DOCKER_NAME]
    D --> E[wandb docker-run]
    E -- Mounts host pwd to /workspace --> F[Docker Container]
    E -- Mounts host /dataset to /dataset --> F
    E -- Sets PYTHONPATH, WANDB_CACHE_DIR, WANDB_CONFIG_DIR --> F
    E -- Configures GPU access, IPC, ulimits --> F
    E -- Executes <command> inside container --> F
    F --> G[Execution of <command> within container]
```
**Diagram: Docker Execution Flow**
Sources: [run.sh:1-16]()

## Data Preparation

To use SparseRefine, you need to prepare the Cityscapes dataset and pre-computed low-resolution logits.

1.  **Download Cityscapes Dataset**:
    Download the [Cityscapes dataset](https://www.cityscapes-dataset.com/) and place it in the `dataset/cityscapes` directory. The expected structure includes `gtFine` (ground truth annotations) and `leftImg8bit` (input images).
    Sources: [README.md:23-24]()

2.  **Prepare Low-Resolution Logits**:
    Generate low-resolution logits for various segmentation models (e.g., HRNet, SegFormer, Mask2Former, SegNeXt) using the [MMSegmentation](https://github.com/open-mmlab/mmsegmentation) codebase. These logits should be placed in the `dataset/cityscapes-preds` directory. Pre-trained model weights and configurations are available on the [HuggingFace Page](https://huggingface.co/mit-han-lab/SparseRefine) to facilitate this step.
    Sources: [README.md:24]()

The final directory structure should resemble:

```
dataset
├── cityscapes
│   ├── gtFine
│   ├── leftImg8bit
├── cityscapes-preds
│   ├── fcn-hr48-4xb2-512x1024-80k
│   ├── segformer_mit-b5_8xb1-160k_cityscapes-512x1024
│   ├── mask2former-swint-8xb2-512x1024-90k
│   ├── mask2former-swinl-8xb2-512x1024-90k
│   ├── segnext_mscan-l_8xb2-adamw-160k_cityscapes-640x1280
```
Sources: [README.md:27-36]()

**Note on Data Paths**: If your data is located elsewhere, you might need to adjust the `path` configuration in `configs/data/cityscapes.yaml`.
Sources: [README.md:39]()

## Training and Debugging

Training and debugging are managed through `scripts/train.py` and Hydra for configuration.

### Training Command

To train a model, specify the experiment configuration using Hydra's `+experiment` option. The configuration files are located in the `configs/experiment` folder.

For example, to train the HRNet model:
```bash
./run.sh python scripts/train.py +experiment=cityscapes_hrnet48
```
If not using Docker, omit `./run.sh`:
```bash
python scripts/train.py +experiment=cityscapes_hrnet48
```
Sources: [README.md:41-46]()

### Debugging Command

For debugging purposes, you can run training without creating a persistent run directory or a Weights & Biases (W&B) run. This is achieved by setting `hydra.run.dir=/tmp` and `loggers=csv`.

```bash
./run.sh python scripts/train.py +experiment=cityscapes_hrnet48 hydra.run.dir=/tmp loggers=csv
```
This command directs Hydra to output run artifacts to `/tmp` and uses the CSV logger instead of W&B, making it suitable for quick tests and debugging.
Sources: [README.md:49-53]()

```mermaid
graph TD
    A[User wants to train/debug] --> B{Choose Experiment Config}
    B -- e.g., cityscapes_hrnet48 --> C[scripts/train.py]
    C -- Uses Hydra for config management --> D[Hydra Configuration System]
    D -- Default: Output to run directory, use wandb logger --> E[Normal Training]
    D -- Debug: hydra.run.dir=/tmp, loggers=csv --> F[Debugging Mode]
    E -- (Optional) Via Docker --> G[./run.sh python scripts/train.py ...]
    F -- (Optional) Via Docker --> H[./run.sh python scripts/train.py ... hydra.run.dir=/tmp loggers=csv]
```
**Diagram: Training and Debugging Workflow**
Sources: [README.md:41-53]()

---

# Page: End-to-End Training Flow

# End-to-End Training Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default.yaml](configs/default.yaml)
- [scripts/train.py](scripts/train.py)
- [sparserefine/utils/instantiators.py](sparserefine/utils/instantiators.py)

</details>



This page details the end-to-end training process within the SparseRefine codebase, focusing on how the `scripts/train.py` entry point orchestrates configuration, data loading, model instantiation, and training execution using Hydra and PyTorch Lightning. It explains the flow from command-line invocation to the actual training loop.

## Training Entry Point

The training process begins with the `scripts/train.py` script, which serves as the main entry point for all training runs. This script leverages Hydra for configuration management and PyTorch Lightning for abstracting the training loop.

The `main` function, decorated with `@hydra.main`, is responsible for:
1.  Resolving the configuration provided by Hydra [scripts/train.py:15-15]().
2.  Setting the random seed for reproducibility [scripts/train.py:17-17]().
3.  Instantiating the `LightningDataModule` [scripts/train.py:19-19]().
4.  Instantiating the `LightningModule` (which encapsulates the model, optimizer, scheduler, losses, and metrics) [scripts/train.py:20-20]().
5.  Instantiating the `Lightning.Trainer` [scripts/train.py:22-22]().
6.  Initiating the training process by calling `trainer.fit()` [scripts/train.py:23-23]().

```mermaid
graph TD
    A[scripts/train.py] --> B{Hydra Configuration}
    B --> C[L.seed_everything]
    C --> D[instantiate_data(cfg)]
    C --> E[instantiate_model(cfg)]
    C --> F[instantiate_trainer(cfg)]
    D --&gt; G[LightningDataModule]
    E --&gt; H[LightningModule]
    F --&gt; I[Lightning.Trainer]
    I --&gt; J[trainer.fit(model, datamodule)]
    J --> K[Training Loop]
```
**Diagram 1: End-to-End Training Flow**

Sources:
* [scripts/train.py:1-27]()

## Configuration Management with Hydra

Hydra is used for managing the complex configuration required for training. The `scripts/train.py` script is configured to load `configs/default.yaml` as its base configuration [scripts/train.py:9-10](). This `default.yaml` then composes other configuration groups (e.g., `data`, `model`, `optimizer`, `trainer`) using the `defaults` keyword [configs/default.yaml:1-11]().

The `OmegaConf.resolve(cfg)` call [scripts/train.py:15-15]() ensures that all interpolations (e.g., `${now:%y%m%d-%H%M%S}`, `${hydra:runtime.output_dir}`) within the configuration are resolved before the objects are instantiated.

Sources:
* [scripts/train.py:9-10]()
* [scripts/train.py:15-15]()
* [configs/default.yaml:1-11]()

## Instantiation Utilities

The `sparserefine.utils.instantiators.py` module provides helper functions to instantiate the core PyTorch Lightning components from the Hydra configuration. These functions leverage `hydra.utils.instantiate` to create objects based on the `_target_` field in the configuration.

### `instantiate_data`

The `instantiate_data` function is responsible for creating the `LightningDataModule` [sparserefine/utils/instantiators.py:13-15](). It takes the `cfg` object and uses `instantiate(cfg.data.loaders)` to create the underlying data loaders, which are then wrapped by a `DataModule` instance.

Sources:
* [sparserefine/utils/instantiators.py:13-15]()

### `instantiate_model`

The `instantiate_model` function constructs the `LightningModule` [sparserefine/utils/instantiators.py:18-33](). This involves several steps:
1.  Instantiating the core model using `instantiate(cfg.model)` [sparserefine/utils/instantiators.py:18-18]().
2.  Instantiating the optimizer, passing the model's parameters [sparserefine/utils/instantiators.py:20-20]().
3.  Instantiating the scheduler, passing the optimizer [sparserefine/utils/instantiators.py:21-21]().
4.  Instantiating the `LossCollection` from `cfg.losses` [sparserefine/utils/instantiators.py:23-23]().
5.  Instantiating a `MetricCollection` from `cfg.metrics` [sparserefine/utils/instantiators.py:24-24]().
6.  Finally, returning an instance of `ModelModule` (which is a `LightningModule`) with all these components [sparserefine/utils/instantiators.py:26-33]().

```mermaid
graph TD
    A[cfg.model] --> B{hydra.utils.instantiate}
    B --> C[Core Model]

    D[cfg.optimizer] --> E{hydra.utils.instantiate}
    E -- params=C.parameters() --> F[Optimizer]

    G[cfg.scheduler] --> H{hydra.utils.instantiate}
    H -- optimizer=F --> I[Scheduler]

    J[cfg.losses] --> K{hydra.utils.instantiate}
    K --> L[LossCollection]

    M[cfg.metrics] --> N{hydra.utils.instantiate}
    N --> O[MetricCollection]

    C & F & I & L & O & P[cfg] --> Q[ModelModule]
```
**Diagram 2: `instantiate_model` Flow**

Sources:
* [sparserefine/utils/instantiators.py:18-33]()

### `instantiate_trainer`

The `instantiate_trainer` function creates the `L.Trainer` instance [sparserefine/utils/instantiators.py:36-39](). It first instantiates all loggers and callbacks defined in the configuration, then passes them along with the trainer-specific configurations to the `L.Trainer` constructor.

Sources:
* [sparserefine/utils/instantiators.py:36-39]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/model/default.yaml](configs/model/default.yaml)
- [sparserefine/models/__init__.py](sparserefine/models/__init__.py)
- [sparserefine/models/refiner.py](sparserefine/models/refiner.py)

</details>



This page provides a high-level overview of the SparseRefiner model architecture, which is designed to refine dense low-resolution segmentation logits using sparse high-resolution information. The core idea is to selectively refine only the most uncertain or critical pixels, leading to significant computational savings. The architecture is composed of several key modules: a selector, a featurizer, a sparse backbone, a classifier, and an ensembler. This page describes how these components fit together and the conventions for their inputs and outputs. For detailed information on each component, please refer to their respective child pages.

## SparseRefiner Pipeline

The `SparseRefiner` class [sparserefine/models/refiner.py:8-22]() orchestrates the entire refinement process. It takes as input a dictionary of data, typically including low-resolution logits and high-resolution RGB images, and produces refined logits. The pipeline can be summarized as follows:

1.  **Selector**: Identifies a sparse set of pixels that require refinement.
2.  **Featurizer**: Extracts features for the selected sparse pixels.
3.  **Sparse Backbone**: Processes the sparse features using a sparse convolutional neural network.
4.  **Classifier**: Predicts refined logits for the sparse pixels.
5.  **Ensembler**: Combines the original low-resolution logits with the newly refined sparse logits to produce the final output.

The `SparseRefiner` is instantiated via Hydra, as seen in the default model configuration [configs/model/default.yaml:1-25]().

### SparseRefiner Data Flow

The `forward` method of the `SparseRefiner` [sparserefine/models/refiner.py:24-48]() defines the data flow through these components.

```mermaid
graph TD
    A["inputs (Dict[str, Any])"] --> B{{"self.selector(inputs)"}};
    B --> C["mask (BoolTensor)"];
    C --> D{{"self.featurizer(inputs, mask)"}};
    D --> E["x (SparseTensor)"];
    E --> F{{"self.backbone(x).F"}};
    F --> G["x_backbone (Tensor)"];
    G --> H{{"self.classifier(x_backbone)"}};
    H --> I["yo (Tensor)"];
    A --> J["logits (Tensor)"];
    J --> K{{"logits[mask]"}};
    K --> L["yi (Tensor)"];
    L --> M{{"self.ensembler(yi, yo)"}};
    I --> M;
    M --> N["ye (Tensor)"];
    N --> O{"outputs (Dict[str, Any])"};
    L --> O;
    I --> O;
    O --> P["logits/i/mask"];
    O --> Q["logits/o/mask"];
    O --> R["logits/e/mask"];
    O --> S["logits/i/full"];
    O --> T["logits/o/full"];
    O --> U["logits/e/full"];
    A -- "if 'label' in inputs" --> V["label/full"];
    A -- "if 'label' in inputs" --> W["label/mask"];
```
Sources: [sparserefine/models/refiner.py:24-48]()

### Output Key Conventions

The `SparseRefiner` produces a dictionary of outputs with a consistent naming convention [sparserefine/models/refiner.py:34-48]():

*   `logits/i/mask`: Input logits for the selected sparse pixels.
*   `logits/o/mask`: Output (refined) logits for the selected sparse pixels.
*   `logits/e/mask`: Ensembled logits for the selected sparse pixels.
*   `logits/i/full`: Input logits for the full image (dense).
*   `logits/o/full`: Output (refined) logits for the full image, with sparse refined logits filled in.
*   `logits/e/full`: Ensembled logits for the full image (dense).
*   `label/full`: Ground truth labels for the full image (if available in inputs).
*   `label/mask`: Ground truth labels for the selected sparse pixels (if available in inputs).

This convention allows for easy access to different stages of the logits and corresponding labels, both in their sparse (`/mask`) and dense (`/full`) forms.

## Selector

The selector module is responsible for identifying which pixels from the input low-resolution logits should be refined. This selection is typically based on uncertainty or other criteria. The default configuration uses an `EntropySelector` [configs/model/default.yaml:4-5]().

For details on different selector implementations and their thresholding mechanisms, see [Selectors](#2.1).

Sources: [configs/model/default.yaml:4-5]()

## Featurizer

Once the sparse mask is determined by the selector, the featurizer module extracts relevant features for these selected pixels. These features can include RGB values, pixel coordinates, or even probabilities from the input logits. The `TorchSparseFeaturizer` [configs/model/default.yaml:8-10]() is used by default and can be configured to use various features and half-precision floating-point numbers.

For a deeper dive into how `TorchSparseFeaturizer` constructs `SparseTensors` and handles different feature types, see [Featurizers](#2.2).

Sources: [configs/model/default.yaml:8-10]()

## Sparse Backbone

The sparse backbone is the core of the refinement process, taking the sparse features from the featurizer and processing them through a sparse convolutional neural network. The `TorchSparseUNet` [configs/model/default.yaml:13-16]() is employed as the backbone, leveraging sparse operations for efficiency.

For an in-depth explanation of the sparse U-Net architecture and its underlying sparse-op abstraction layer, see [Sparse Backbone](#2.3).

Sources: [configs/model/default.yaml:13-16]()

## Classifier

After the sparse backbone processes the features, a standard `torch.nn.Linear` classifier [configs/model/default.yaml:19-21]() is used to predict the refined logits for the sparse pixels. This module maps the output features from the backbone to the desired number of classes.

Sources: [configs/model/default.yaml:19-21]()

## Ensembler

The final step in the pipeline is the ensembler, which combines the original input logits (`yi`) with the newly refined sparse logits (`yo`) to produce the final ensembled logits (`ye`). The `GatedEnsembler` [configs/model/default.yaml:24-25]() is used by default, providing a mechanism to intelligently merge the two sets of predictions.

For more information on how different ensemblers combine logits and their respective strategies, see [Ensemblers](#2.4).

Sources: [configs/model/default.yaml:24-25]()

---

# Page: Selectors

# Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/selectors/__init__.py](sparserefine/models/selectors/__init__.py)
- [sparserefine/models/selectors/entropy.py](sparserefine/models/selectors/entropy.py)
- [sparserefine/models/selectors/learnableSelector.py](sparserefine/models/selectors/learnableSelector.py)

</details>



Selectors are a crucial component of the SparseRefine pipeline, responsible for identifying which pixels from the low-resolution input should be refined at a higher resolution. This page details the two primary selector implementations: `EntropySelector` and `LearnableSelector`, explaining their mechanisms and the semantics of their `threshold` parameter.

## Entropy-based Selection

The `EntropySelector` [sparserefine/models/selectors/entropy.py:10-19]() identifies pixels for refinement based on the entropy of their predicted class probabilities. High entropy indicates uncertainty in the initial low-resolution prediction, suggesting that these pixels would benefit most from refinement.

### Implementation Details

The `EntropySelector` class [sparserefine/models/selectors/entropy.py:10-19]() inherits from `torch.nn.Module` and takes a `threshold` as an initialization parameter [sparserefine/models/selectors/entropy.py:11]().

Its `forward` method [sparserefine/models/selectors/entropy.py:16-19]() performs the following steps:
1.  It receives a dictionary `inputs` which is expected to contain `"logits"` [sparserefine/models/selectors/entropy.py:16]().
2.  It converts the input `logits` into class probabilities using `torch.softmax` [sparserefine/models/selectors/entropy.py:17]().
3.  It calculates the entropy for each pixel using the formula `-torch.sum(probs * torch.log(probs.clamp(1e-5)), dim=-1)` [sparserefine/models/selectors/entropy.py:18](). The `clamp(1e-5)` is used to prevent `log(0)` issues.
4.  Finally, it returns a boolean tensor where `True` indicates pixels whose entropy is greater than the configured `self.threshold` [sparserefine/models/selectors/entropy.py:19](). These `True` pixels are selected for refinement.

### EntropySelector Data Flow

```mermaid
graph TD
    A[Input: "logits"] --> B{torch.softmax};
    B --> C[probs];
    C --> D{torch.log(probs.clamp(1e-5))};
    C --> E[probs * log(probs)];
    E --> F{-torch.sum(..., dim=-1)};
    F --> G[entropy];
    G --> H{entropy > threshold};
    H --> I[Output: Boolean Mask];
```
**Diagram 2.1.1: EntropySelector Data Flow**
Sources: [sparserefine/models/selectors/entropy.py:16-19]()

Sources: [sparserefine/models/selectors/entropy.py:10-19]()

## Learnable Selection

The `LearnableSelector` [sparserefine/models/selectors/learnableSelector.py:9-39]() provides a more sophisticated selection mechanism by learning to identify pixels for refinement. It leverages both the input image features and the baseline logits to make its decision.

### Implementation Details

The `LearnableSelector` class [sparserefine/models/selectors/learnableSelector.py:9-39]() also inherits from `torch.nn.Module`. It is initialized with a `threshold`, `num_classes`, and an optional `percentage` [sparserefine/models/selectors/learnableSelector.py:10]().

Key components include:
*   **Convolutional Layers (`self.conv`)**: A small convolutional neural network [sparserefine/models/selectors/learnableSelector.py:15-20]() processes the input `image` to extract spatial features. It consists of two `Conv2d` layers followed by `ReLU` activations.
*   **Multi-Layer Perceptron (`self.mlp`)**: An MLP [sparserefine/models/selectors/learnableSelector.py:22-27]() takes a concatenated input of the baseline `logits` and the extracted `image_features`. It has two hidden layers with `ReLU` activations and outputs a single scalar per pixel.
*   **Sigmoid Activation (`self.sigmoid`)**: A sigmoid function [sparserefine/models/selectors/learnableSelector.py:29]() is applied to the MLP output to produce a score between 0 and 1.

The `forward` method [sparserefine/models/selectors/learnableSelector.py:31-39]() operates as follows:
1.  It extracts `image_features` by passing the input `inputs["image"]` through the `self.conv` layers [sparserefine/models/selectors/learnableSelector.py:33](). The image dimensions are permuted to match the expected `(N, C, H, W)` format for `Conv2d` and then permuted back.
2.  It concatenates the `inputs["logits"]` with the `image_features` along the last dimension [sparserefine/models/selectors/learnableSelector.py:35]().
3.  This `combined_input` is then fed into the `self.mlp` to produce `logit_mask` scores [sparserefine/models/selectors/learnableSelector.py:37]().
4.  A `sigmoid` activation is applied to `logit_mask` [sparserefine/models/selectors/learnableSelector.py:39]().
5.  Finally, it returns a boolean tensor where `True` indicates pixels whose sigmoid score is greater than `self.threshold` [sparserefine/models/selectors/learnableSelector.py:39]().

### LearnableSelector Data Flow

```mermaid
graph TD
    A[Input: "image"] --> B{self.conv};
    B --> C[image_features];
    D[Input: "logits"] --> E[combined_input];
    C --> E;
    E --> F{self.mlp};
    F --> G[logit_mask];
    G --> H{self.sigmoid};
    H --> I[sigmoid_score];
    I --> J{sigmoid_score > threshold};
    J --> K[Output: Boolean Mask];
```
**Diagram 2.1.2: LearnableSelector Data Flow**
Sources: [sparserefine/models/selectors/learnableSelector.py:31-39]()

Sources: [sparserefine/models/selectors/learnableSelector.py:9-39]()

## Threshold Semantics

Both `EntropySelector` and `LearnableSelector` utilize a `threshold` parameter to determine which pixels are selected.

*   For `EntropySelector`, the `threshold` directly compares against the calculated entropy value. A higher `threshold` means only pixels with very high uncertainty (high entropy) will be selected.
*   For `LearnableSelector`, the `threshold` compares against the output of a sigmoid function, which is a learned score indicating the "refinement need" of a pixel. A higher `threshold` means only pixels with a high learned score will be selected.

In both cases, pixels whose calculated value (entropy or learned score) exceeds the `threshold` are marked as `True` in the output boolean mask, indicating they should be refined.

## Selector Class Overview

```mermaid
classDiagram
    direction LR
    class nn.Module {
        +forward()
    }
    class EntropySelector {
        +threshold: float
        +forward(inputs: Dict[str, Any]) torch.Tensor
    }
    class LearnableSelector {
        +threshold: float
        +num_classes: int
        +percentage: float
        -mlp_hidden_size: int
        -out_channels: int
        -conv: nn.Sequential
        -mlp: nn.Sequential
        -sigmoid: nn.Sigmoid
        +forward(inputs: Dict[str, Any]) torch.Tensor
    }

    nn.Module <|-- EntropySelector
    nn.Module <|-- LearnableSelector
```
**Diagram 2.1.3: Selector Class Hierarchy**
Sources: [sparserefine/models/selectors/entropy.py:10-19](), [sparserefine/models/selectors/learnableSelector.py:9-39]()

Sources: [sparserefine/models/selectors/__init__.py:1-2]()

---

# Page: Featurizers

# Featurizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/featurizers/__init__.py](sparserefine/models/featurizers/__init__.py)
- [sparserefine/models/featurizers/ts_sparse.py](sparserefine/models/featurizers/ts_sparse.py)

</details>



The `TorchSparseFeaturizer` is a crucial component in the SparseRefine pipeline, responsible for converting selected sparse pixels into a `torchsparse.SparseTensor` format. This `SparseTensor` then serves as the input to the sparse backbone. The featurizer supports various input features, including spatial coordinates (`xy`), RGB image data (`rgb`), and probability distributions (`p`), with an option for half-precision floating-point numbers to optimize memory and computation.

## TorchSparseFeaturizer Class

The `TorchSparseFeaturizer` class [sparserefine/models/featurizers/ts_sparse.py:10-42]() inherits from `torch.nn.Module` and is designed to process input data and a mask to generate a `torchsparse.SparseTensor`.

### Initialization

The constructor `__init__` [sparserefine/models/featurizers/ts_sparse.py:11-14]() takes two main arguments:
*   `features` (`List[str]`): A list of strings specifying which features to extract for each sparse pixel. Supported features include `"xy"`, `"rgb"`, and probability-based features like `"p"` or `"p>threshold"`.
*   `is_half` (`bool`): A flag indicating whether the output `SparseTensor` features should be in half-precision (FP16). Defaults to `True`.

### Forward Pass

The `forward` method [sparserefine/models/featurizers/ts_sparse.py:16-42]() is where the featurization logic resides. It accepts:
*   `inputs` (`Dict[str, Any]`): A dictionary containing various input data, such as `"image"` (for RGB features) and `"logits"` (for probability features).
*   `mask` (`torch.Tensor`): A boolean tensor of shape `(batch_size, H, W)` indicating the sparse pixels selected for refinement.

The process within the `forward` method can be broken down into the following steps:

1.  **Extracting Indices**: The `mask.nonzero()` operation [sparserefine/models/featurizers/ts_sparse.py:18]() identifies the coordinates of the selected sparse pixels. These `indices` are of shape `(N, D)`, where `N` is the number of sparse pixels and `D` is the number of dimensions (e.g., `batch_idx, y, x`).

2.  **Feature Extraction**: The method iterates through the `self.features` list to extract and concatenate the specified features for each sparse pixel.
    *   **`"xy"`**: Extracts the `y` and `x` coordinates from the `indices` [sparserefine/models/featurizers/ts_sparse.py:23](). These coordinates are normalized by the spatial shape of the mask and converted to `float`.
    *   **`"rgb"`**: Retrieves the RGB values from the `inputs["image"]` tensor at the locations specified by the `mask` [sparserefine/models/featurizers/ts_sparse.py:25]().
    *   **`"p"`**: Computes the softmax of `inputs["logits"]` at the masked locations to obtain probability distributions [sparserefine/models/featurizers/ts_sparse.py:27]().
    *   **`"p>threshold"`**: Similar to `"p"`, but then applies a threshold to the probabilities, resulting in a binary feature [sparserefine/models/featurizers/ts_sparse.py:28-29](). For example, `"p>0.5"` would yield `1.0` if the probability is greater than `0.5`, and `0.0` otherwise.
    *   **Unknown Feature**: If an unknown feature name is encountered, a `ValueError` is raised [sparserefine/models/featurizers/ts_sparse.py:30-31]().

3.  **Concatenate Features**: All extracted features are concatenated along the last dimension to form a single feature vector for each sparse pixel [sparserefine/models/featurizers/ts_sparse.py:33]().

4.  **Pad Coordinates**: `torchsparse` expects 3D coordinates. The 2D `indices` (batch_idx, y, x) are padded with a column of zeros to become 3D `(batch_idx, y, x, 0)` [sparserefine/models/featurizers/ts_sparse.py:36-37]().

5.  **Create `torchsparse.SparseTensor`**: Finally, a `torchsparse.SparseTensor` is constructed using the concatenated features and the padded integer indices [sparserefine/models/featurizers/ts_sparse.py:39-41](). The features are cast to `half()` precision if `self.is_half` is `True`, otherwise to `float()`.

### Data Flow Diagram

```mermaid
graph TD
    A[inputs: Dict[str, Any]] --> B{TorchSparseFeaturizer.forward};
    M[mask: torch.Tensor] --> B;

    B -- "mask.nonzero()" --> C[indices: (N, D)];
    B -- "spatial_shape" --> D[Feature Extraction Loop];

    D -- "name == 'xy'" --> D1[Normalized XY Coordinates];
    D -- "name == 'rgb'" --> D2[RGB from inputs["image"]];
    D -- "name == 'p' or 'p>threshold'" --> D3[Probabilities from inputs["logits"]];

    D1 --> E[features: List[Tensor]];
    D2 --> E;
    D3 --> E;

    E -- "torch.cat(..., dim=-1)" --> F[Concatenated Features: (N, F_dim)];

    C -- "Pad with zeros" --> G[Padded Indices: (N, 3)];

    F -- "is_half ? .half() : .float()" --> H[Features (FP16/FP32)];
    G -- ".int()" --> I[Indices (int)];

    H & I --> J[torchsparse.SparseTensor];

    J --> K[Output SparseTensor];
```
**Diagram 1: TorchSparseFeaturizer Data Flow**

Sources:
*   [sparserefine/models/featurizers/ts_sparse.py:16-42]()

### Example Feature Combinations

The `features` parameter allows for flexible combinations of input data.

| `features` List | Description | Output Feature Dimension (per sparse pixel) |
| :-------------- | :---------- | :------------------------------------------ |
| `["xy"]`        | Normalized x, y coordinates. | 2 |
| `["rgb"]`       | RGB pixel values. | 3 |
| `["p"]`         | Softmax probabilities over all classes. | `num_classes` |
| `["p>0.5"]`     | Binary feature: 1 if max probability > 0.5, else 0. | 1 |
| `["xy", "rgb"]` | Normalized x, y coordinates and RGB values. | 5 |
| `["rgb", "p"]`  | RGB values and softmax probabilities. | `3 + num_classes` |

Sources:
*   [sparserefine/models/featurizers/ts_sparse.py:22-31]()

## Code Structure

The `sparserefine/models/featurizers` directory contains the implementation of the featurizers.

```mermaid
graph TD
    A[sparserefine/models/featurizers] --> B[__init__.py];
    A --> C[ts_sparse.py];

    B -- "from .ts_sparse import *" --> C;

    C -- "class TorchSparseFeaturizer" --> D[TorchSparseFeaturizer];
```
**Diagram 2: Featurizers Module Structure**

Sources:
*   [sparserefine/models/featurizers/__init__.py:1]()
*   [sparserefine/models/featurizers/ts_sparse.py:1-42]()

---

# Page: Sparse Backbone

# Sparse Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/backbones/__init__.py](sparserefine/models/backbones/__init__.py)
- [sparserefine/models/backbones/ts_unet.py](sparserefine/models/backbones/ts_unet.py)

</details>



The Sparse Backbone is a core component of the SparseRefine model, responsible for processing sparse feature tensors to refine segmentation logits. It is implemented as a U-Net architecture built using `torchsparse` operations. This page provides a high-level overview of its structure and the abstraction layer used to manage sparse operations.

For detailed information on the U-Net construction, residual blocks, and helper modules, see [TorchSparseUNet and Table Modules](#2.3.1). For an in-depth look at the abstraction layer for sparse operations, refer to [Sparse Backend Wrapper](#2.3.2).

## Overview of the Sparse U-Net Backbone

The Sparse Backbone utilizes a U-Net architecture, specifically the `TorchSparseUNet` class [sparserefine/models/backbones/ts_unet.py:86-108](), to process `torchsparse.SparseTensor` inputs. This U-Net is designed to handle sparse data efficiently, making it suitable for refining high-resolution sparse predictions. The architecture is defined recursively through the `U` function [sparserefine/models/backbones/ts_unet.py:56-83](), which constructs the encoder-decoder structure.

The `TorchSparseUNet` takes `in_channels`, `reps` (repetitions of residual blocks), and `nPlanes` (number of feature planes at each U-Net level) as parameters during initialization [sparserefine/models/backbones/ts_unet.py:89-91](). It starts with an initial sparse convolution [sparserefine/models/backbones/ts_unet.py:96-101]() and then applies the recursive `U` function, followed by batch normalization and ReLU activation [sparserefine/models/backbones/ts_unet.py:103-104]().

### Diagram: Sparse Backbone Architecture

```mermaid
graph TD
    subgraph "Sparse Backbone (TorchSparseUNet)"
        A[Input SparseTensor] --> B{Initial Conv3d}
        B --> C{U-Net Recursive Structure (U)}
        C --> D{Batch Norm}
        D --> E{ReLU}
        E --> F[Output SparseTensor]
    end
```
Sources: [sparserefine/models/backbones/ts_unet.py:86-108]()

## Sparse Operation Abstraction Layer

To maintain flexibility and potentially support different sparse backends (like `torchsparse` or MinkowskiEngine), the Sparse Backbone employs an abstraction layer. This layer is encapsulated by the `wrapper.Wrapper` class [sparserefine/models/backbones/ts_unet.py:28](), which provides a unified interface for common sparse operations such as convolution (`conv3d`), batch normalization (`bn`), and activation functions (`relu`).

The `SparseSequential` class [sparserefine/models/backbones/ts_unet.py:13-36]() extends `nn.Sequential` and integrates this `wrapper.Wrapper` [sparserefine/models/backbones/ts_unet.py:28](). This allows for the construction of sequential modules using the abstracted sparse operations. For instance, the `res_block` function [sparserefine/models/backbones/ts_unet.py:38-54]() utilizes `m.wrapper.conv3d`, `m.wrapper.bn`, and `m.wrapper.relu` to define its operations, ensuring that the underlying sparse backend can be swapped if needed.

For a detailed explanation of the `wrapper.Wrapper` and its functional modules, see [Sparse Backend Wrapper](#2.3.2).

### Diagram: Sparse Operation Abstraction

```mermaid
graph TD
    subgraph "Sparse Backbone"
        A["SparseSequential (sparserefine/models/backbones/ts_unet.py)"] --> B["wrapper.Wrapper (sparserefine/models/backbones/wrapper/wrapper.py)"]
        B -- "Abstracted Calls" --> C["torchsparse.nn.functional"]
        B -- "Abstracted Calls" --> D["torchsparse.nn"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [sparserefine/models/backbones/ts_unet.py:28](), [sparserefine/models/backbones/ts_unet.py:38-54]()

---

# Page: TorchSparseUNet and Table Modules

# TorchSparseUNet and Table Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/backbones/ts_tables.py](sparserefine/models/backbones/ts_tables.py)
- [sparserefine/models/backbones/ts_unet.py](sparserefine/models/backbones/ts_unet.py)

</details>



This page details the construction of the U-Net backbone using `torchsparse` primitives, focusing on the `TorchSparseUNet` class and helper modules like `SparseSequential`, `ConcatTable`, `AddTable`, and `Identity`. It explains how residual blocks are formed and how the U-Net architecture is recursively built using these components.

## SparseSequential

The `SparseSequential` class [sparserefine/models/backbones/ts_unet.py:13-36]() extends `torch.nn.Sequential` to work with sparse tensors. It allows for sequential composition of sparse modules. A key feature is its integration with a `wrapper.Wrapper` [sparserefine/models/backbones/ts_unet.py:28]() instance, which provides an abstraction layer for sparse operations (e.g., convolutions, batch normalization, ReLU). This wrapper allows the `SparseSequential` to be backend-agnostic (though currently hardcoded to `torchsparse`).

Sources:
* [sparserefine/models/backbones/ts_unet.py:13-36]()

## Table Modules: ConcatTable, AddTable, Identity

The `ts_tables.py` module [sparserefine/models/backbones/ts_tables.py:1-52]() provides helper modules that mimic the behavior of Lua Torch's `nn.ConcatTable`, `nn.AddTable`, and `nn.Identity`. These are crucial for constructing complex network architectures like residual connections and U-Net skip connections.

### ConcatTable

The `ConcatTable` module [sparserefine/models/backbones/ts_tables.py:6-13]() takes a single input and passes it through all its sub-modules, returning a list of outputs. This is used to create parallel branches in the network, such as the identity mapping and the residual path in a residual block.

### AddTable

The `AddTable` module [sparserefine/models/backbones/ts_tables.py:16-28]() takes a list of `torchsparse.SparseTensor` as input and sums their feature tensors (`F`). It asserts that all input sparse tensors have the same feature dimension and coordinate count. The resulting `SparseTensor` inherits the coordinates, stride, and spatial range from the first input tensor. This is used to implement residual connections where the output of a block is added to its input.

### JoinTable

The `JoinTable` module [sparserefine/models/backbones/ts_tables.py:33-47]() takes a list of `torchsparse.SparseTensor` as input and concatenates their feature tensors (`F`) along the feature dimension. Similar to `AddTable`, it asserts consistent coordinate counts and feature dimensions. This is used for skip connections in the U-Net, where features from an encoder path are concatenated with features from a decoder path.

### Identity

The `Identity` module [sparserefine/models/backbones/ts_tables.py:50-52]() simply returns its input. It's often used within `ConcatTable` to provide a direct pass-through path, especially for residual connections where the input is added to the transformed features.

Sources:
* [sparserefine/models/backbones/ts_tables.py:6-13]()
* [sparserefine/models/backbones/ts_tables.py:16-28]()
* [sparserefine/models/backbones/ts_tables.py:33-47]()
* [sparserefine/models/backbones/ts_tables.py:50-52]()

## Residual Block Construction

The `res_block` function [sparserefine/models/backbones/ts_unet.py:38-54]() constructs a sparse residual block. It uses `ConcatTable` and `AddTable` to implement the skip connection.

```mermaid
graph TD
    A["Input SparseTensor (a channels)"] --> B["ConcatTable"]
    B --> C["Identity (if a==b) OR Conv3d (1x1x1, a->b)"]
    B --> D["SparseSequential"]
    D --> E["BN(a)"]
    E --> F["ReLU"]
    F --> G["Conv3d (3x3x1, a->b)"]
    G --> H["BN(b)"]
    H --> I["ReLU"]
    I --> J["Conv3d (3x3x1, b->b)"]
    C --> K["AddTable"]
    J --> K
    K --> L["Output SparseTensor (b channels)"]
```
**Diagram: Sparse Residual Block**

The `res_block` function takes a `SparseSequential` instance `m` and input/output channel counts `a` and `b`.
1. It adds a `ConcatTable` to `m`.
2. The `ConcatTable` has two branches:
    * An `Identity` module if input channels `a` equal output channels `b`, otherwise a `1x1x1` convolution to match dimensions [sparserefine/models/backbones/ts_unet.py:41-42](). This forms the skip connection.
    * A `SparseSequential` containing two `3x3x1` convolutions, each followed by batch normalization and ReLU activation [sparserefine/models/backbones/ts_unet.py:43-50](). This forms the main residual path.
3. Finally, an `AddTable` is added to `m` [sparserefine/models/backbones/ts_unet.py:53](), which sums the outputs of the two branches from the `ConcatTable`.

Sources:
* [sparserefine/models/backbones/ts_unet.py:38-54]()

## U-Net Construction (`U` function)

The `U` function [sparserefine/models/backbones/ts_unet.py:56-83]() recursively builds the U-Net architecture. It takes `reps` (a list specifying the number of residual blocks at each U-Net level) and `nPlanes` (a list specifying the number of channels at each U-Net level).

```mermaid
graph TD
    subgraph "U-Net Level (reps[0] blocks)"
        A["Input SparseTensor (in_channels)"] --> B{{"res_block(in_channels, nPlanes[0])"}}
        B --> C{{"..."}}
        C --> D{{"res_block(nPlanes[0], nPlanes[0])"}}
        D --> E["Output of initial residual blocks"]
    end

    subgraph "Downsampling Path"
        E --> F["ConcatTable"]
        F --> G["Identity"]
        F --> H["SparseSequential (Downsample)"]
        H --> I["BN(nPlanes[0])"]
        I --> J["ReLU"]
        J --> K["Conv3d (3x3x1, stride=2, nPlanes[0]->nPlanes[1])"]
        K --> L["Recursive Call: U(reps[1:], nPlanes[1:])"]
        L --> M["BN(nPlanes[1])"]
        M --> N["ReLU"]
        N --> O["Conv3d (3x3x1, stride=2, transpose, nPlanes[1]->nPlanes[0])"]
    end

    subgraph "Upsampling Path"
        G --> P["JoinTable"]
        O --> P
        P --> Q["Output of JoinTable (nPlanes[0]*2)"]
        Q --> R{{"res_block(nPlanes[0]*2, nPlanes[0])"}}
        R --> S{{"..."}}
        S --> T{{"res_block(nPlanes[0], nPlanes[0])"}}
        T --> U["Final Output SparseTensor"]
    end
```
**Diagram: Recursive U-Net Construction (`U` function)**

1. **Initial Residual Blocks**: It first adds `reps[0]` residual blocks [sparserefine/models/backbones/ts_unet.py:58-61]() at the current level, transforming the input features.
2. **Recursive Downsampling and Upsampling**: If there are more levels (`len(nPlanes) > 1`), it constructs the downsampling and upsampling path:
    * A `ConcatTable` is used to create two branches [sparserefine/models/backbones/ts_unet.py:64-65]():
        * An `Identity` branch for the skip connection.
        * A `SparseSequential` branch for the downsampling, recursive call, and upsampling [sparserefine/models/backbones/ts_unet.py:66-75](). This branch includes:
            * Batch normalization and ReLU.
            * A `conv3d` with `stride=(2,2,1)` for downsampling [sparserefine/models/backbones/ts_unet.py:70]().
            * A recursive call to `U` for the next level of the U-Net [sparserefine/models/backbones/ts_unet.py:71]().
            * Batch normalization and ReLU.
            * A `conv3d` with `stride=(2,2,1)` and `transpose=True` for upsampling [sparserefine/models/backbones/ts_unet.py:74]().
    * A `JoinTable` concatenates the output of the skip connection (`Identity` branch) with the output of the upsampling path [sparserefine/models/backbones/ts_unet.py:79]().
3. **Final Residual Blocks**: After the recursive call and concatenation, `reps[0]` more residual blocks are added [sparserefine/models/backbones/ts_unet.py:80-81]() to process the combined features.

Sources:
* [sparserefine/models/backbones/ts_unet.py:56-83]()

## TorchSparseUNet Class

The `TorchSparseUNet` class [sparserefine/models/backbones/ts_unet.py:86-108]() is the main entry point for constructing the sparse U-Net.

```mermaid
graph TD
    A["Input SparseTensor (x)"] --> B["Initial Conv3d (in_channels -> nPlanes[0])"]
    B --> C["Recursive U-Net (U(reps, nPlanes))"]
    C --> D["BN(nPlanes[0])"]
    D --> E["ReLU"]
    E --> F["Output SparseTensor"]
```
**Diagram: TorchSparseUNet Forward Pass**

1. **Initialization**:
    * It initializes a `wrapper.Wrapper` instance [sparserefine/models/backbones/ts_unet.py:94]() for sparse operations.
    * It defines the network `self.net` as an `nn.Sequential` [sparserefine/models/backbones/ts_unet.py:95-105]().
    * The first layer is a `conv3d` that maps `in_channels` to `nPlanes[0]` [sparserefine/models/backbones/ts_unet.py:96-101]().
    * This is followed by the recursive `U` function call [sparserefine/models/backbones/ts_unet.py:102](), which builds the core U-Net structure.
    * The network concludes with a batch normalization and ReLU activation [sparserefine/models/backbones/ts_unet.py:103-104]().
2. **Forward Pass**: The `forward` method [sparserefine/models/backbones/ts_unet.py:107-108]() simply passes the input `torchsparse.SparseTensor` through the `self.net` sequential module.

Sources:
* [sparserefine/models/backbones/ts_unet.py:86-108]()

---

# Page: Sparse Backend Wrapper

# Sparse Backend Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/backbones/wrapper/__init__.py](sparserefine/models/backbones/wrapper/__init__.py)
- [sparserefine/models/backbones/wrapper/functional/__init__.py](sparserefine/models/backbones/wrapper/functional/__init__.py)
- [sparserefine/models/backbones/wrapper/functional/activation.py](sparserefine/models/backbones/wrapper/functional/activation.py)
- [sparserefine/models/backbones/wrapper/functional/cat.py](sparserefine/models/backbones/wrapper/functional/cat.py)
- [sparserefine/models/backbones/wrapper/functional/conv.py](sparserefine/models/backbones/wrapper/functional/conv.py)
- [sparserefine/models/backbones/wrapper/functional/minkowski.py](sparserefine/models/backbones/wrapper/functional/minkowski.py)
- [sparserefine/models/backbones/wrapper/functional/norm.py](sparserefine/models/backbones/wrapper/functional/norm.py)
- [sparserefine/models/backbones/wrapper/wrapper.py](sparserefine/models/backbones/wrapper/wrapper.py)

</details>



The `Sparse Backend Wrapper` provides an abstraction layer over different sparse convolutional neural network backends, specifically `torchsparse`, `MinkowskiEngine` (ME), and `spconv`. This wrapper allows the SparseRefine codebase to define sparse network architectures in a backend-agnostic manner, promoting flexibility and ease of switching between different sparse computation libraries. It encapsulates common operations like convolution, batch normalization, activation functions, and concatenation, delegating their implementation to the chosen backend.

## Wrapper Abstraction

The core of the wrapper is the `Wrapper` class [sparserefine/models/backbones/wrapper/wrapper.py:4-40](), which is initialized with a `backend` string (e.g., `'torchsparse'`, `'ME'`, `'spconv'`). This `backend` string determines which underlying sparse library's functions will be called for subsequent operations.

### Key Functional Modules

The `Wrapper` class provides methods that mirror common neural network layers and operations. These methods internally call corresponding functional implementations from the `sparserefine.models.backbones.wrapper.functional` module, passing the selected `backend` as an argument.

#### Convolution (`conv3d`)
The `conv3d` method [sparserefine/models/backbones/wrapper/wrapper.py:8-20]() creates a 3D sparse convolution layer. It supports standard convolutional parameters like `in_channels`, `out_channels`, `kernel_size`, `stride`, `dilation`, `padding`, `bias`, and `transpose` for transposed convolutions.

- **`torchsparse`**: Uses `torchsparse.nn.Conv3d` [sparserefine/models/backbones/wrapper/functional/conv.py:13-17]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiConvolution` or `ME.MinkowskiConvolutionTranspose` [sparserefine/models/backbones/wrapper/functional/conv.py:21-26](). A custom `MyMinkowskiConvolution` [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]() is used to handle specific downsampling logic for MinkowskiEngine.
- **`spconv`**: Uses `spconv.SparseConv3d`, `spconv.SubMConv3d`, or `spconv.SparseInverseConv3d` depending on `stride` and `transpose` [sparserefine/models/backbones/wrapper/functional/conv.py:33-41]().

#### Batch Normalization (`bn`)
The `bn` method [sparserefine/models/backbones/wrapper/wrapper.py:22-27]() creates a sparse batch normalization layer.

- **`torchsparse`**: Uses `torchsparse.nn.BatchNorm` [sparserefine/models/backbones/wrapper/functional/norm.py:10-11]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiBatchNorm` [sparserefine/models/backbones/wrapper/functional/norm.py:13-14]().
- **`spconv`**: Uses `nn.BatchNorm1d` [sparserefine/models/backbones/wrapper/functional/norm.py:15-16]().

#### Activation (`relu`)
The `relu` method [sparserefine/models/backbones/wrapper/wrapper.py:29-31]() creates a ReLU activation function.

- **`torchsparse`**: Uses `torchsparse.nn.ReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:6-7]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:9-10]().
- **`spconv`**: Uses `nn.ReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:11-12]().

#### Concatenation (`cat`)
The `cat` method [sparserefine/models/backbones/wrapper/wrapper.py:33-34]() performs concatenation of sparse tensors.

- **`torchsparse`**: Uses `torchsparse.cat` [sparserefine/models/backbones/wrapper/functional/cat.py:6-7]().
- **`MinkowskiEngine`**: Uses `ME.cat` [sparserefine/models/backbones/wrapper/functional/cat.py:9-12]().
- **`spconv`**: Implements a custom `spconv_cat` function that concatenates features and reuses coordinate information [sparserefine/models/backbones/wrapper/functional/cat.py:14-24]().

#### Sequential (`sequential`)
The `sequential` method [sparserefine/models/backbones/wrapper/wrapper.py:36-40]() creates a sequential container for modules.

- **`torchsparse` / `MinkowskiEngine`**: Uses `nn.Sequential` [sparserefine/models/backbones/wrapper/wrapper.py:37-38]().
- **`spconv`**: Uses `spconv.SparseSequential` [sparserefine/models/backbones/wrapper/wrapper.py:39-40]().

### Implementation Details

The functional implementations for each operation are located in `sparserefine/models/backbones/wrapper/functional/` [sparserefine/models/backbones/wrapper/__init__.py:1](). Each function (e.g., `conv3d` [sparserefine/models/backbones/wrapper/functional/conv.py:1-43](), `batchnorm` [sparserefine/models/backbones/wrapper/functional/norm.py:4-18](), `relu` [sparserefine/models/backbones/wrapper/functional/activation.py:4-13](), `cat` [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()) takes a `backend` argument and dispatches to the appropriate library's function or class based on its value.

A notable customization is `MyMinkowskiConvolution` [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102](), which extends `ME.MinkowskiConvolution` to handle specific downsampling behavior when `stride` is not equal to `kernel_size` or `(1,1,1)`. This involves a custom `spdownsample` function [sparserefine/models/backbones/wrapper/functional/minkowski.py:10-50]() to manage coordinate transformations for MinkowskiEngine.

### Data Flow

When a sparse backbone module (e.g., a U-Net block) needs to perform a convolution, it instantiates the `Wrapper` with the desired backend. Then, it calls the wrapper's methods, such as `wrapper.conv3d(...)`. The wrapper, in turn, calls the corresponding functional module, which dynamically imports and uses the correct backend-specific operation.

```mermaid
graph TD
    subgraph "SparseRefine Codebase"
        A[Sparse Backbone Module] --> B{Wrapper Instance};
        B -- "backend='torchsparse'" --> C1[Wrapper(backend='torchsparse')];
        B -- "backend='ME'" --> C2[Wrapper(backend='ME')];
        B -- "backend='spconv'" --> C3[Wrapper(backend='spconv')];
    end

    subgraph "Wrapper Methods"
        C1 -- "conv3d(...)" --> D1[functional.conv.conv3d(..., backend='torchsparse')];
        C1 -- "bn(...)" --> E1[functional.norm.batchnorm(..., backend='torchsparse')];
        C1 -- "relu(...)" --> F1[functional.activation.relu(..., backend='torchsparse')];
        C1 -- "cat(...)" --> G1[functional.cat.cat(..., backend='torchsparse')];

        C2 -- "conv3d(...)" --> D2[functional.conv.conv3d(..., backend='ME')];
        C2 -- "bn(...)" --> E2[functional.norm.batchnorm(..., backend='ME')];
        C2 -- "relu(...)" --> F2[functional.activation.relu(..., backend='ME')];
        C2 -- "cat(...)" --> G2[functional.cat.cat(..., backend='ME')];

        C3 -- "conv3d(...)" --> D3[functional.conv.conv3d(..., backend='spconv')];
        C3 -- "bn(...)" --> E3[functional.norm.batchnorm(..., backend='spconv')];
        C3 -- "relu(...)" --> F3[functional.activation.relu(..., backend='spconv')];
        C3 -- "cat(...)" --> G3[functional.cat.cat(..., backend='spconv')];
    end

    subgraph "Sparse Backends"
        D1 --> H1["torchsparse.nn.Conv3d"];
        E1 --> I1["torchsparse.nn.BatchNorm"];
        F1 --> J1["torchsparse.nn.ReLU"];
        G1 --> K1["torchsparse.cat"];

        D2 --> H2["ME.MinkowskiConvolution / MyMinkowskiConvolution"];
        E2 --> I2["ME.MinkowskiBatchNorm"];
        F2 --> J2["ME.MinkowskiReLU"];
        G2 --> K2["ME.cat"];

        D3 --> H3["spconv.SparseConv3d / SubMConv3d / SparseInverseConv3d"];
        E3 --> I3["nn.BatchNorm1d"];
        F3 --> J3["nn.ReLU"];
        G3 --> K3["spconv_cat (custom)"];
    end
```
**Title**: Sparse Backend Wrapper Data Flow
Sources:
- [sparserefine/models/backbones/wrapper/wrapper.py:4-40]()
- [sparserefine/models/backbones/wrapper/functional/conv.py:1-43]()
- [sparserefine/models/backbones/wrapper/functional/norm.py:4-18]()
- [sparserefine/models/backbones/wrapper/functional/activation.py:4-13]()
- [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()
- [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]()

This abstraction ensures that the high-level network definition remains clean and independent of the specific sparse library chosen, making the codebase more maintainable and adaptable to future changes or new sparse backends.

```mermaid
classDiagram
    direction LR
    class Wrapper {
        +backend: str
        +__init__(backend: str)
        +conv3d(...)
        +bn(...)
        +relu(...)
        +cat(...)
        +sequential(...)
    }

    class functional_conv {
        +conv3d(..., backend: str)
    }
    class functional_norm {
        +batchnorm(..., backend: str)
    }
    class functional_activation {
        +relu(..., backend: str)
    }
    class functional_cat {
        +cat(..., backend: str)
    }
    class functional_minkowski {
        +MyMinkowskiConvolution
        +spdownsample
    }

    Wrapper ..> functional_conv : uses
    Wrapper ..> functional_norm : uses
    Wrapper ..> functional_activation : uses
    Wrapper ..> functional_cat : uses
    functional_conv ..> functional_minkowski : uses (for ME backend)

    subgraph "torchsparse backend"
        class torchsparse_nn_Conv3d
        class torchsparse_nn_BatchNorm
        class torchsparse_nn_ReLU
        class torchsparse_cat
    end

    subgraph "MinkowskiEngine backend"
        class ME_MinkowskiConvolution
        class ME_MinkowskiBatchNorm
        class ME_MinkowskiReLU
        class ME_cat
    end

    subgraph "spconv backend"
        class spconv_SparseConv3d
        class spconv_SubMConv3d
        class spconv_SparseInverseConv3d
        class nn_BatchNorm1d
        class nn_ReLU
        class spconv_cat_custom
    end

    functional_conv --> torchsparse_nn_Conv3d
    functional_conv --> ME_MinkowskiConvolution
    functional_conv --> spconv_SparseConv3d
    functional_conv --> spconv_SubMConv3d
    functional_conv --> spconv_SparseInverseConv3d

    functional_norm --> torchsparse_nn_BatchNorm
    functional_norm --> ME_MinkowskiBatchNorm
    functional_norm --> nn_BatchNorm1d

    functional_activation --> torchsparse_nn_ReLU
    functional_activation --> ME_MinkowskiReLU
    functional_activation --> nn_ReLU

    functional_cat --> torchsparse_cat
    functional_cat --> ME_cat
    functional_cat --> spconv_cat_custom
```
**Title**: Wrapper Class Diagram
Sources:
- [sparserefine/models/backbones/wrapper/wrapper.py:4-40]()
- [sparserefine/models/backbones/wrapper/functional/conv.py:1-43]()
- [sparserefine/models/backbones/wrapper/functional/norm.py:4-18]()
- [sparserefine/models/backbones/wrapper/functional/activation.py:4-13]()
- [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()
- [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]()

---

# Page: Ensemblers

# Ensemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/ensemblers/__init__.py](sparserefine/models/ensemblers/__init__.py)
- [sparserefine/models/ensemblers/entropy.py](sparserefine/models/ensemblers/entropy.py)
- [sparserefine/models/ensemblers/gated.py](sparserefine/models/ensemblers/gated.py)

</details>



Ensemblers are a crucial component of the SparseRefine pipeline, responsible for combining the input logits (`l_i`) from the baseline model with the refined logits (`l_o`) produced by the sparse backbone. The goal is to generate a final set of ensemble logits (`l_e`) that leverage the strengths of both inputs, typically resulting in improved segmentation performance. This page details the implementation of two ensembler types: `EntropyEnsembler` and `GatedEnsembler`.

## EntropyEnsembler

The `EntropyEnsembler` [sparserefine/models/ensemblers/entropy.py:7-13]() combines logits based on the entropy of their predicted probabilities. For each pixel, it calculates the entropy of the probability distributions derived from both the input logits (`l1`) and the refined logits (`l2`). The ensembler then selects the logits with lower entropy, assuming that lower entropy indicates higher confidence and thus a more reliable prediction.

The forward pass of `EntropyEnsembler` [sparserefine/models/ensemblers/entropy.py:8-13]() performs the following steps:
1. Converts `l1` and `l2` into probability distributions `p1` and `p2` using `torch.softmax` [sparserefine/models/ensemblers/entropy.py:9,11]().
2. Calculates the entropy `e1` and `e2` for `p1` and `p2` respectively. A small epsilon (`1e-5`) is added to `p1` and `p2` before `torch.log` to prevent `log(0)` issues [sparserefine/models/ensemblers/entropy.py:10,12]().
3. Compares `e1` and `e2` element-wise. For each element, if `e1` is less than `e2`, the corresponding `l1` value is chosen; otherwise, `l2` is chosen [sparserefine/models/ensemblers/entropy.py:13]().

```mermaid
graph TD
    subgraph "EntropyEnsembler"
        L1["l1 (Input Logits)"] --> P1["torch.softmax(l1)"]
        L2["l2 (Refined Logits)"] --> P2["torch.softmax(l2)"]
        P1 --> E1["-torch.sum(p1 * torch.log(p1.clamp(min=1e-5)))"]
        P2 --> E2["-torch.sum(p2 * torch.log(p2.clamp(min=1e-5)))"]
        E1 & E2 --> Compare["torch.where(e1 < e2, l1, l2)"]
        Compare --> Le["l_e (Ensemble Logits)"]
    end
```
**Diagram: EntropyEnsembler Data Flow**

Sources:
- [sparserefine/models/ensemblers/entropy.py:7-13]()

## GatedEnsembler

The `GatedEnsembler` [sparserefine/models/ensemblers/gated.py:7-33]() employs a more sophisticated, learnable mechanism to combine logits. It uses two neural networks: an attention mechanism (`attn`) to learn weights for combining the logits, and a fuser network (`fuser`) to further process the weighted sum.

The `GatedEnsembler` is initialized with `num_classes` [sparserefine/models/ensemblers/gated.py:8]().
- The `attn` network [sparserefine/models/ensemblers/gated.py:10-14]() is a two-layer MLP that takes a concatenated feature vector of probabilities and entropies from both `l1` and `l2` as input. It outputs two weights, which are then normalized using `softmax`.
- The `fuser` network [sparserefine/models/ensemblers/gated.py:15-19]() is also a two-layer MLP that processes the weighted sum of `l1` and `l2` to produce the final ensemble logits.

The forward pass of `GatedEnsembler` [sparserefine/models/ensemblers/gated.py:21-33]() involves:
1. Calculating probabilities `p1`, `p2` and entropies `e1`, `e2` for `l1` and `l2` respectively, similar to `EntropyEnsembler` [sparserefine/models/ensemblers/gated.py:22-28]().
2. Concatenating `p1` with `e1` to form `x1`, and `p2` with `e2` to form `x2` [sparserefine/models/ensemblers/gated.py:24,28]().
3. Concatenating `x1` and `x2` to create a combined feature vector `x` [sparserefine/models/ensemblers/gated.py:30]().
4. Passing `x` through the `attn` network to obtain attention weights `w`, which are then softmax-normalized [sparserefine/models/ensemblers/gated.py:31]().
5. Using `w` to perform a weighted sum of `l1` and `l2`. The logits `l1` and `l2` are stacked, and `w` is unsqueezed to match dimensions for element-wise multiplication and summation [sparserefine/models/ensemblers/gated.py:32]().
6. Passing the resulting weighted sum `y` through the `fuser` network to produce the final ensemble logits `l_e` [sparserefine/models/ensemblers/gated.py:33]().

```mermaid
graph TD
    subgraph "GatedEnsembler"
        L1["l1 (Input Logits)"] --> P1["torch.softmax(l1)"]
        L2["l2 (Refined Logits)"] --> P2["torch.softmax(l2)"]

        P1 --> E1["-torch.sum(p1 * torch.log(p1.clamp(min=1e-5)))"]
        P2 --> E2["-torch.sum(p2 * torch.log(p2.clamp(min=1e-5)))"]

        P1 & E1 --> X1["torch.cat([p1, e1], dim=-1)"]
        P2 & E2 --> X2["torch.cat([p2, e2], dim=-1)"]

        X1 & X2 --> X_cat["torch.cat([x1, x2], dim=-1)"]
        X_cat --> Attn["self.attn (Linear -> ReLU -> Linear)"]
        Attn --> W["torch.softmax(attn_output)"]

        L1 & L2 & W --> WeightedSum["torch.sum(torch.stack([l1, l2], dim=-1) * w.unsqueeze(1), dim=-1)"]
        WeightedSum --> Fuser["self.fuser (Linear -> ReLU -> Linear)"]
        Fuser --> Le["l_e (Ensemble Logits)"]
    end
```
**Diagram: GatedEnsembler Data Flow**

Sources:
- [sparserefine/models/ensemblers/gated.py:7-33]()

## Ensembler Module Structure

The ensemblers are organized within the `sparserefine/models/ensemblers` directory. The `__init__.py` file [sparserefine/models/ensemblers/__init__.py:1-2]() imports both `EntropyEnsembler` and `GatedEnsembler`, making them accessible when the `ensemblers` package is imported.

```mermaid
graph TD
    subgraph "sparserefine/models/ensemblers"
        init["__init__.py"]
        entropy["entropy.py"]
        gated["gated.py"]

        init -->|imports| entropy
        init -->|imports| gated
    end

    subgraph "Code Entities"
        EntropyEnsembler["class EntropyEnsembler"]
        GatedEnsembler["class GatedEnsembler"]
    end

    entropy -->|defines| EntropyEnsembler
    gated -->|defines| GatedEnsembler
```
**Diagram: Ensembler Module Structure and Code Entities**

Sources:
- [sparserefine/models/ensemblers/__init__.py:1-2]()
- [sparserefine/models/ensemblers/entropy.py:7]()
- [sparserefine/models/ensemblers/gated.py:7]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/cityscapes.yaml](configs/data/cityscapes.yaml)
- [sparserefine/datasets/__init__.py](sparserefine/datasets/__init__.py)

</details>



The data pipeline in SparseRefine is responsible for loading datasets, consuming baseline segmentation logits, and applying various augmentations to prepare the data for model training and evaluation. This section provides a high-level overview of these processes, with detailed explanations available in dedicated child pages.

The pipeline begins with dataset-specific loading, which handles file discovery, label parsing, and the integration of pre-computed baseline logits. Following this, a series of transformations and augmentations are applied to the raw data and logits to enhance model robustness and generalization. Finally, the processed data is organized into `DataLoader` instances for efficient batching and delivery to the training loop.

## Cityscapes Dataset

The `Cityscapes` dataset class [sparserefine/datasets/__init__.py:1]() is central to handling the Cityscapes dataset within SparseRefine. It manages the discovery of image and label files, as well as the loading of pre-computed baseline segmentation logits. The configuration for the `Cityscapes` dataset, including its root directory and the location of baseline predictions, is defined in `configs/data/cityscapes.yaml` [configs/data/cityscapes.yaml:9-11, 18-21](). This class is responsible for constructing the item dictionary that the model expects, which includes input images, ground truth labels, and baseline logits.

For details on how the `Cityscapes` dataset class handles file discovery, label and logit loading, and the specific format of the item dictionary, see [Cityscapes Dataset](#3.1).

Sources:
- [configs/data/cityscapes.yaml:9-11, 18-21]()
- [sparserefine/datasets/__init__.py:1]()

## Transforms and Augmentation

Data augmentation is a crucial step in the SparseRefine pipeline to improve model performance and generalization. A suite of transformations, including `Resize`, `RandomCrop`, `RandomFlip`, `PhotoMetricDistortion`, `Normalize`, and `Pad`, are applied to the input images and their corresponding segmentation masks and logits. These transformations are carefully designed to operate consistently across all relevant fields, adhering to a `seg_fields` convention to ensure proper synchronization.

For a comprehensive explanation of each transformation, their parameters, and how they are applied to maintain consistency across images, labels, and logits, see [Transforms and Augmentation](#3.2).

Sources:
- None

## DataModule and Loaders

The `LightningDataModule` [configs/data/cityscapes.yaml:7, 17]() serves as a wrapper around the dataset and `DataLoader` instances, providing a structured way to manage the data pipeline for training, validation, and testing. It encapsulates the configuration for both training and validation `DataLoader`s, including batch size, number of workers, and shuffling behavior [configs/data/cityscapes.yaml:13-15, 23-25](). This abstraction simplifies the integration of the data pipeline with the PyTorch Lightning training framework.

For more information on the `LightningDataModule`'s role, how `DataLoader`s are configured, and their interaction with the overall training system, see [DataModule and Loaders](#3.3).

Sources:
- [configs/data/cityscapes.yaml:7, 13-15, 17, 23-25]()

### Data Pipeline Overview

```mermaid
graph TD
    subgraph "Data Pipeline"
        A[Raw Cityscapes Data] --> B{Cityscapes Dataset Class};
        B --> C{Baseline Logits};
        C --> D[Item Dictionary];
        D --> E{Transforms & Augmentations};
        E --> F[Augmented Item Dictionary];
        F --> G[DataLoader (Train/Val)];
        G --> H[LightningDataModule];
        H --> I[Model Training/Validation];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px;
    style B fill:#fff,stroke:#333,stroke-width:2px;
    style C fill:#fff,stroke:#333,stroke-width:2px;
    style D fill:#fff,stroke:#333,stroke-width:2px;
    style E fill:#fff,stroke:#333,stroke-width:2px;
    style F fill:#fff,stroke:#333,stroke-width:2px;
    style G fill:#fff,stroke:#333,stroke-width:2px;
    style H fill:#fff,stroke:#333,stroke-width:2px;
    style I fill:#fff,stroke:#333,stroke-width:2px;
```
Title: High-Level Data Pipeline Flow
Sources:
- [configs/data/cityscapes.yaml]()
- [sparserefine/datasets/__init__.py]()

### Code Entity Map: Data Loading
```mermaid
graph TD
    subgraph "Configuration Space"
        ConfigData[configs/data/cityscapes.yaml]
    end

    subgraph "Code Entity Space"
        CityscapesDataset["sparserefine.datasets.Cityscapes"]
        DataLoader["torch.utils.data.DataLoader"]
    end

    ConfigData -- "_target_: sparserefine.datasets.Cityscapes" --> CityscapesDataset;
    ConfigData -- "_target_: torch.utils.data.DataLoader" --> DataLoader;
    CityscapesDataset -- "Instantiated by" --> DataLoader;
    DataLoader -- "Used by" --> LightningDataModule;
```
Title: Configuration to Code Entity Mapping for Data Loading
Sources:
- [configs/data/cityscapes.yaml:7-11, 17-21]()
- [sparserefine/datasets/__init__.py:1]()

---

# Page: Cityscapes Dataset

# 3.1. Cityscapes Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/cityscapes.yaml](configs/data/cityscapes.yaml)
- [sparserefine/datasets/cityscapes.py](sparserefine/datasets/cityscapes.py)

</details>



The `Cityscapes` dataset class [sparserefine/datasets/cityscapes.py:14-82]() is responsible for loading Cityscapes image data, ground truth labels, and pre-computed baseline segmentation logits. It handles file discovery, specific processing for Mask2Former probabilities, and applies a series of transformations to the data before returning it in a standardized dictionary format.

## Dataset Initialization and File Discovery

The `Cityscapes` class is initialized with the root directory of the Cityscapes dataset, the directory containing pre-computed baseline predictions, and the dataset split (e.g., "train" or "val") [sparserefine/datasets/cityscapes.py:15-19]().

During initialization, the class iterates through the image files in the specified split's `leftImg8bit` folder to discover all available data samples. It constructs a list of unique identifiers for each sample, which are then used to locate corresponding image, label, and logit files [sparserefine/datasets/cityscapes.py:21-29]().

```mermaid
graph TD
    A[Cityscapes Dataset Initialization] --> B{root, prediction_dir, split};
    B --> C[Construct img_folder path: root/leftImg8bit/split];
    C --> D[Iterate through files in img_folder];
    D -- For each .png file --> E{Extract unique sample ID};
    E --> F[Store sample ID in self.data list];
    F --> G[Initialize data transformations based on split];
```
**Figure 3.1.1: Cityscapes Dataset Initialization and File Discovery**

Sources:
* [sparserefine/datasets/cityscapes.py:15-29]()

## Data Loading and Preprocessing

The `__getitem__` method [sparserefine/datasets/cityscapes.py:44-79]() is responsible for loading individual data samples. For each `index`, it performs the following steps:

1.  **Image Loading**: Loads the RGB image from the `leftImg8bit` directory [sparserefine/datasets/cityscapes.py:45-46]().
2.  **Label Loading**: Loads the ground truth segmentation label map from the `gtFine` directory. These labels are typically `labelTrainIds` [sparserefine/datasets/cityscapes.py:48-49]().
3.  **Logit Loading**: Loads the pre-computed baseline segmentation logits from the `prediction_dir` [sparserefine/datasets/cityscapes.py:51]().

### Mask2Former Probability Handling

A specific handling mechanism is implemented for baseline predictions generated by Mask2Former models. If the `prediction_dir` path indicates a Mask2Former baseline (by checking if the second-to-last directory name starts with 'mask2former'), the loaded `.npy` file is treated as probabilities rather than logits [sparserefine/datasets/cityscapes.py:53-54](). These probabilities are then:
*   Transposed to `(H, W, C)` format [sparserefine/datasets/cityscapes.py:55]().
*   Resized to `(2048, 1024)` using nearest-neighbor interpolation [sparserefine/datasets/cityscapes.py:56]().
*   Clipped to a minimum value of `1e-10` to prevent issues with `log(0)` [sparserefine/datasets/cityscapes.py:57]().
*   Converted to logits using `np.log()` [sparserefine/datasets/cityscapes.py:59]().

For other baselines, the loaded `.npy` file is directly treated as logits, transposed, and resized [sparserefine/datasets/cityscapes.py:62-64]().

```mermaid
graph TD
    A[__getitem__(index)] --> B[Load Image];
    B --> C[Load Label];
    C --> D[Load Logits/Probs from prediction_dir];
    D -- Check if prediction_dir indicates Mask2Former --> E{Is Mask2Former?};
    E -- Yes --> F[Load probs.npy];
    F --> G[Transpose probs (C,H,W -> H,W,C)];
    G --> H[Resize probs to (2048, 1024) INTER_NEAREST];
    H --> I[Clip probs to 1e-10];
    I --> J[Convert probs to logits: log(probs)];
    E -- No --> K[Load logits.npy];
    K --> L[Transpose logits (C,H,W -> H,W,C)];
    L --> M[Resize logits to (2048, 1024) INTER_NEAREST];
    J --> N[Create infos dict: {"img": image, "label": label, "logits": logits, "seg_fields": ["label", "logits"]}];
    M --> N;
    N --> O[Apply self.transforms to infos];
    O --> P[Return {"image": image, "logits": logits, "label": label}];
```
**Figure 3.1.2: Data Loading and Mask2Former Probability Handling**

Sources:
* [sparserefine/datasets/cityscapes.py:44-65]()

## Item Dictionary Format

After loading and initial processing, the data is assembled into an `infos` dictionary [sparserefine/datasets/cityscapes.py:66-70](). This dictionary contains:
*   `"img"`: The loaded RGB image as a NumPy array.
*   `"label"`: The ground truth segmentation label map as a NumPy array.
*   `"logits"`: The processed baseline segmentation logits as a NumPy array.
*   `"seg_fields"`: A list `["label", "logits"]` indicating which fields in the dictionary represent segmentation maps that should be transformed together.

This `infos` dictionary is then passed through a series of transformations defined in `self.transforms` [sparserefine/datasets/cityscapes.py:72-73](). Finally, the `__getitem__` method returns a dictionary containing the transformed `"image"`, `"logits"`, and `"label"` [sparserefine/datasets/cityscapes.py:75-79]().

## Data Transformations

The `Cityscapes` dataset applies different sets of transformations based on the `split` (train or validation) [sparserefine/datasets/cityscapes.py:30-42]().

For the **training split**, a comprehensive set of augmentations is applied:
*   `Resize`: Resizes images to a target scale with a random ratio range [sparserefine/datasets/cityscapes.py:31]().
*   `RandomCrop`: Crops a random region of a specified size [sparserefine/datasets/cityscapes.py:32]().
*   `RandomFlip`: Randomly flips the image horizontally [sparserefine/datasets/cityscapes.py:33]().
*   `PhotoMetricDistortion`: Applies photometric distortions (e.g., brightness, contrast, saturation, hue) [sparserefine/datasets/cityscapes.py:34]().
*   `Normalize`: Normalizes image pixel values using a specified mean and standard deviation, and converts to RGB [sparserefine/datasets/cityscapes.py:35]().
*   `Pad`: Pads the image to a fixed size, with specific padding values for image and segmentation fields [sparserefine/datasets/cityscapes.py:36-37]().

For the **validation split**, only `Normalize` is applied [sparserefine/datasets/cityscapes.py:40-41]().

These transformations are imported from `sparserefine.datasets.utils` [sparserefine/datasets/cityscapes.py:9]().

## Hydra Configuration

The `Cityscapes` dataset is configured via Hydra, as seen in `configs/data/cityscapes.yaml`. This configuration defines the dataset parameters and how it's integrated into PyTorch `DataLoader`s.

```yaml
# configs/data/cityscapes.yaml
baseline: ???
num_classes: 19
ignore_index: 255

loaders:
  train:
    _target_: torch.utils.data.DataLoader
    dataset:
      _target_: sparserefine.datasets.Cityscapes
      root: /dataset/cityscapes/
      prediction_dir: /dataset/cityscapes-preds/${data.baseline}/
      split: train
    batch_size: 4
    num_workers: 4
    shuffle: true
  val:
    _target_: torch.utils.data.DataLoader
    dataset:
      _target_: sparserefine.datasets.Cityscapes
      root: /dataset/cityscapes/
      prediction_dir: /dataset/cityscapes-preds/${data.baseline}/
      split: val
    batch_size: 4
    num_workers: 4
    shuffle: false
```

Key parameters configured here include:
*   `baseline`: A placeholder `???` indicating that the specific baseline model (e.g., `hrnet_w48`, `mask2former_t`) must be provided at runtime, which then determines the `prediction_dir` [configs/data/cityscapes.yaml:1,11,21]().
*   `num_classes`: Set to `19` for Cityscapes [configs/data/cityscapes.yaml:2]().
*   `ignore_index`: Set to `255`, a common value for ignored pixels in segmentation tasks [configs/data/cityscapes.yaml:3]().
*   `loaders`: Defines `DataLoader` configurations for both `train` and `val` splits, specifying the `Cityscapes` dataset class as the `_target_` for instantiation, along with `root`, `prediction_dir`, `split`, `batch_size`, `num_workers`, and `shuffle` settings [configs/data/cityscapes.yaml:5-25]().

Sources:
* [configs/data/cityscapes.yaml:1-25]()
* [sparserefine/datasets/cityscapes.py:14]()

---

# Page: Transforms and Augmentation

# 3.2 Transforms and Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/datasets/utils.py](sparserefine/datasets/utils.py)

</details>



This section documents the key data transformation and augmentation components used in the SparseRefine codebase to preprocess images and segmentation maps before training or inference. These transforms include resizing, random cropping, flips, photometric distortions, normalization, padding, and conventions for segmentation-related data keys. The transforms are implemented as pipeline components that operate on dictionaries representing a sample and its annotations. Understanding these components is critical to grasping how data flows through the pipeline and how augmentations enhance model robustness. The sections below detail each transform's design, data flow, and important implementation notes, including code-level references.

---

## 3.2.1 Overview of Transform Classes and Pipeline

Transforms in SparseRefine are designed as callable classes that accept a `dict` (commonly called `results`) representing one data sample with multiple fields:

- `"img"`: the image tensor or ndarray
- `"gt_semantic_seg"`: ground truth segmentation map if available
- Other keys such as `"scale"`, `"seg_fields"`, and `"flip"` control transformation parameters or store meta-data

Transforms modify these fields in-place or add new keys describing the applied transformations (e.g., scale factors). The data pipeline applies multiple transform instances sequentially, creating a flexible and composable preprocessing workflow.

### Data Flow

```mermaid
flowchart LR
    A["Raw Sample Dict"] --> B["Resize"]
    B --> C["RandomCrop"]
    C --> D["RandomFlip"]
    D --> E["PhotoMetricDistortion"]
    E --> F["Normalize"]
    F --> G["Pad"]
    G --> H["Transformed Sample Dict"]
```

This linear chain corresponds to the typical augmentation pipeline during training. Each transform class updates spatial dimensions, pixel values, and metadata accordingly.

Sources: `sparserefine/datasets/utils.py:7-165`()

---

## 3.2.2 Resize Transform

**Purpose:** Adjust the input image and corresponding segmentation maps to a target scale or randomly sampled scale for multi-scale training and inference.

### Key Features

- Supports fixed single scale, multi-scale values, or ratio-based scaling.
- Can randomly sample a scale based on ratio or multiscale modes (`"range"` or `"value"`).
- Maintains aspect ratio by default (configurable).
- Optional minimum size constraints ensure resized images larger than crop sizes.
- Adds keys `"scale"` and `"scale_idx"` to the sample dict indicating the applied size and its index in predefined scales.

### Implementation Highlights

- The `Resize` class contains methods for different sampling strategies:
  - `random_select`: randomly selects from a list of scales.
  - `random_sample`: samples scales from a range.
  - `random_sample_ratio`: samples using a scaling ratio.
- The core logic in `_random_scale` decides how to pick a scale based on class parameters like `ratio_range` and `multiscale_mode`.
- Overrides the results dict with resized images and segmentation maps accordingly.

```python
resize = Resize(img_scale=[(512, 1024), (768, 1536)], multiscale_mode="value", keep_ratio=True)
results = resize(results)
```

### Data keys affected

- `"img"`: resized image array
- `"gt_semantic_seg"`: resized segmentation map (if present)
- `"scale"`: (height, width) tuple of applied scale
- `"scale_idx"`: index in the scale list

Sources: `sparserefine/datasets/utils.py:7-165`()

---

## 3.2.3 RandomCrop Transform

**Purpose:** Extract a random crop of specified size from the input image and segmentation map, enhancing data variety and simulating smaller fields of view.

### Functionality

- Crop size specified by `crop_size`.
- If crop size larger than input image, handles by padding first.
- The crop position is randomized each time.
- Updates `"crop_bbox"` key with crop coordinates.
- Ensures cropped segmentation maps remain aligned with images.
- Supports multi-field cropping—i.e., handles `"seg_fields"` containing multiple segmentation maps to crop simultaneously.

Sources: `sparserefine/datasets/transform_utils.py:~` (Note: actual line numbers unavailable from excerpt, but presumably defined similarly to Resize.)

---

## 3.2.4 RandomFlip Transform

**Purpose:** Randomly horizontally flip images and segmentation masks to augment data symmetry.

### Details

- `flip_ratio` controls probability of applying the flip.
- Updates the `"flip"` boolean flag in sample dict.
- Segmentation masks and optionally logits or probability maps are flipped synchronously.
- Flip is horizontal only, typical for street scenes and segmentation datasets.

Sources: `sparserefine/datasets/transform_utils.py:~`

---

## 3.2.5 PhotoMetricDistortion Transform

**Purpose:** Apply random photometric distortions (such as brightness, contrast, saturation, hue changes) to RGB images to increase photometric robustness.

### Characteristics

- Only applies to the `"img"` field (image tensor).
- Parameters of each distortion randomized within specified ranges.
- Does not modify segmentation maps.
- Applied only during training to simulate lighting variability.

Sources: `sparserefine/datasets/transform_utils.py:~`

---

## 3.2.6 Normalize Transform

**Purpose:** Normalize input images by subtracting mean and dividing by standard deviation per channel.

### Details

- Parameters `mean` and `std` expected as tuples/lists of three floats per RGB channel.
- Normalizes `"img"` in place.
- Typical values from ImageNet or dataset-specific statistics.

Sources: `sparserefine/datasets/transform_utils.py:~`

---

## 3.2.7 Pad Transform

**Purpose:** Pad images and segmentation maps to a multiple of a specified size divisor or to meet minimum size requirements.

### Features

- Pads with zeros (black) for images.
- Pads segmentation maps with `ignore_index` to not affect loss computation.
- Ensures output tensors have shapes aligned for GPU processing, avoiding shape mismatches.
- Updates `"pad_shape"` key with padded shape.

Sources: `sparserefine/datasets/transform_utils.py:~`

---

## 3.2.8 Segmentation Fields Convention (`seg_fields`)

### Overview

- The pipeline expects segmentation-related fields that require spatial transforms to be listed in the `"seg_fields"` entry of the sample dict.
- Typical values include `"gt_semantic_seg"` and possibly other auxiliary segmentation maps or mask tensors.
- When spatial transforms like Resize, RandomCrop, or Flip are applied, all fields listed in `"seg_fields"` are transformed consistently to maintain pixel alignment.
- This convention ensures that any new segmentation-related outputs added are properly handled by all transforms.

### Benefits

- Simplifies extension and maintenance of transforms.
- Ensures consistency in spatial transformations across multiple segmentation-related tensors in the pipeline.

Sources: Inferred from `sparserefine/datasets/utils.py:7-165`() and transform usage conventions.

---

## 3.2.9 Summary Diagram: Natural Language Concept to Code Entities

```mermaid
flowchart TD
    NL1["Resize (scaling image and seg maps)"]
    NL2["Random Crop (random spatial sub-region)"]
    NL3["Random Flip (horizontal flip)"]
    NL4["PhotoMetricDistortion (brightness, contrast, etc.)"]
    NL5["Normalize (channel-wise normalization)"]
    NL6["Pad (zero & ignore_index padding)"]
    NL7["Segmentation Fields Convention (seg_fields list)"]

    CE1["class Resize\n(sparserefine/datasets/utils.py)"]
    CE2["class RandomCrop\n(sparserefine/datasets/transform_utils.py)"]
    CE3["class RandomFlip\n(sparserefine/datasets/transform_utils.py)"]
    CE4["class PhotoMetricDistortion\n(sparserefine/datasets/transform_utils.py)"]
    CE5["class Normalize\n(sparserefine/datasets/transform_utils.py)"]
    CE6["class Pad\n(sparserefine/datasets/transform_utils.py)"]
    CE7["\"seg_fields\" key in Data Dict\n(Used by spatial transforms)"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
```

---

## 3.2.10 Detailed Data Flow Diagram Including Transform Inputs and Outputs

```mermaid
flowchart LR
    subgraph Raw_Data
      A["Raw sample dict:\n{'img': ndarray,\n 'gt_semantic_seg': ndarray,\n ...}"]
    end

    subgraph Pipeline
      B["Resize"]
      C["RandomCrop"]
      D["RandomFlip"]
      E["PhotoMetricDistortion"]
      F["Normalize"]
      G["Pad"]
    end

    subgraph Output_Data
       H["Transformed sample dict:\n - 'img' [] transformed\n - 'gt_semantic_seg' [] transformed\n - keys:\n  'scale', 'flip', 'pad_shape', ..."]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

---

# Summary

Transforms form a vital part of SparseRefine's data pipeline, handling spatial resizing, cropping, flipping, pixel value perturbations, normalization, and padding. These ensure images and segmentation masks are consistently augmented and formatted for training and inference while maintaining pixel-level alignment across modalities. The `"seg_fields"` convention provides a reliable mechanism for processing all segmentation-related maps collectively and consistently.

Understanding the classes and their parameters (such as Resize's multi-scale modes or RandomFlip's flip ratio) is key for extending or tuning the pipeline for different datasets or experiment needs.

---

### Sources

- `sparserefine/datasets/utils.py:7-165` ()

---

# Page: DataModule and Loaders

# DataModule and Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/cityscapes.yaml](configs/data/cityscapes.yaml)
- [sparserefine/utils/modules/__init__.py](sparserefine/utils/modules/__init__.py)
- [sparserefine/utils/modules/data.py](sparserefine/utils/modules/data.py)

</details>



This page details the implementation of the `DataModule` and `DataLoader` components within SparseRefine, which are responsible for managing and providing data to the training and validation loops. It focuses on how these components are configured and how they wrap the underlying dataset.

## DataModule Implementation

The `DataModule` class [sparserefine/utils/modules/data.py:9-18]() is a subclass of `lightning.LightningDataModule` [sparserefine/utils/modules/data.py:9](). Its primary role is to encapsulate the `DataLoader` instances for training and validation.

### Class: `DataModule`

The `DataModule` class is initialized with a dictionary of `DataLoader` objects [sparserefine/utils/modules/data.py:10-11]().

```python
class DataModule(L.LightningDataModule):
    def __init__(self, dataloaders: Dict[str, DataLoader]) -> None:
        super().__init__()
        self.dataloaders = dataloaders

    def train_dataloader(self) -> DataLoader:
        return self.dataloaders["train"]

    def val_dataloader(self) -> DataLoader:
        return self.dataloaders["val"]
```

*   `__init__(self, dataloaders: Dict[str, DataLoader])`: The constructor takes a dictionary `dataloaders` where keys are typically `"train"` and `"val"`, and values are `torch.utils.data.DataLoader` instances [sparserefine/utils/modules/data.py:10-11]().
*   `train_dataloader(self) -> DataLoader`: Returns the `DataLoader` configured for training, accessed via `self.dataloaders["train"]` [sparserefine/utils/modules/data.py:14-15]().
*   `val_dataloader(self) -> DataLoader`: Returns the `DataLoader` configured for validation, accessed via `self.dataloaders["val"]` [sparserefine/utils/modules/data.py:17-18]().

Sources:
* [sparserefine/utils/modules/data.py:9-18]()

### DataModule Structure

The following diagram illustrates the structure of the `DataModule` and its relationship with `DataLoader`s.

```mermaid
classDiagram
    direction LR
    class "L.LightningDataModule" as LightningDataModule
    class "DataModule" as DataModule {
        +dataloaders: Dict[str, DataLoader]
        +train_dataloader()
        +val_dataloader()
    }
    class "torch.utils.data.DataLoader" as DataLoader
    class "sparserefine.datasets.Cityscapes" as CityscapesDataset

    LightningDataModule <|-- DataModule
    DataModule "1" *-- "2" DataLoader : "contains"
    DataLoader "1" *-- "1" CityscapesDataset : "loads data from"
```

**Diagram: DataModule Class Diagram**

Sources:
* [sparserefine/utils/modules/data.py:9-18]()
* [configs/data/cityscapes.yaml:5-25]()

## DataLoader Configuration

The `DataLoader` instances, which are wrapped by the `DataModule`, are configured using Hydra. The configuration specifies the dataset, batch size, number of workers, and shuffling behavior.

### Example Configuration (`cityscapes.yaml`)

The `configs/data/cityscapes.yaml` [configs/data/cityscapes.yaml:1-25]() file provides a concrete example of how the `DataLoader`s are defined.

```yaml
baseline: ???
num_classes: 19
ignore_index: 255

loaders:
  train:
    _target_: torch.utils.data.DataLoader
    dataset:
      _target_: sparserefine.datasets.Cityscapes
      root: /dataset/cityscapes/
      prediction_dir: /dataset/cityscapes-preds/${data.baseline}/
      split: train
    batch_size: 4
    num_workers: 4
    shuffle: true
  val:
    _target_: torch.utils.data.DataLoader
    dataset:
      _target_: sparserefine.datasets.Cityscapes
      root: /dataset/cityscapes/
      prediction_dir: /dataset/cityscapes-preds/${data.baseline}/
      split: val
    batch_size: 4
    num_workers: 4
    shuffle: false
```

Key aspects of this configuration:

*   `loaders`: This section defines the `DataLoader`s for different stages [configs/data/cityscapes.yaml:5]().
*   `train` and `val`: Separate configurations for the training and validation `DataLoader`s [configs/data/cityscapes.yaml:6-16, configs/data/cityscapes.yaml:17-25]().
*   `_target_`: This Hydra key specifies the class to instantiate. For `loaders.train` and `loaders.val`, it's `torch.utils.data.DataLoader` [configs/data/cityscapes.yaml:7, configs/data/cityscapes.yaml:18]().
*   `dataset`: Within each `DataLoader` configuration, the `dataset` field specifies the dataset to be used.
    *   `_target_`: Here, it's `sparserefine.datasets.Cityscapes` [configs/data/cityscapes.yaml:9, configs/data/cityscapes.yaml:20]().
    *   `root`: Path to the Cityscapes dataset root directory [configs/data/cityscapes.yaml:10, configs/data/cityscapes.yaml:21]().
    *   `prediction_dir`: Path to the directory containing baseline predictions, which are consumed by SparseRefine. This path uses Hydra's interpolation `${data.baseline}` to dynamically set the baseline model's prediction directory [configs/data/cityscapes.yaml:11, configs/data/cityscapes.yaml:22]().
    *   `split`: Specifies the dataset split (e.g., `train` or `val`) [configs/data/cityscapes.yaml:12, configs/data/cityscapes.yaml:23]().
*   `batch_size`: Number of samples per batch [configs/data/cityscapes.yaml:13, configs/data/cityscapes.yaml:24]().
*   `num_workers`: Number of subprocesses to use for data loading [configs/data/cityscapes.yaml:14, configs/data/cityscapes.yaml:25]().
*   `shuffle`: Whether to shuffle the data at each epoch (typically `true` for train, `false` for val) [configs/data/cityscapes.yaml:15, configs/data/cityscapes.yaml:26]().

Sources:
* [configs/data/cityscapes.yaml:1-25]()

### Data Flow and Instantiation

The following diagram illustrates how the configuration translates into instantiated objects and the data flow.

```mermaid
graph TD
    subgraph "Hydra Configuration"
        A["configs/data/cityscapes.yaml"]
        A -- "loaders.train._target_: torch.utils.data.DataLoader" --> B[DataLoader_Config_Train]
        A -- "loaders.val._target_: torch.utils.data.DataLoader" --> C[DataLoader_Config_Val]
    end

    subgraph "Python Instantiation"
        B -- "instantiates" --> D["torch.utils.data.DataLoader (train)"]
        C -- "instantiates" --> E["torch.utils.data.DataLoader (val)"]

        B -- "dataset._target_: sparserefine.datasets.Cityscapes" --> F[Cityscapes_Dataset_Config_Train]
        C -- "dataset._target_: sparserefine.datasets.Cityscapes" --> G[Cityscapes_Dataset_Config_Val]

        F -- "instantiates" --> H["sparserefine.datasets.Cityscapes (train)"]
        G -- "instantiates" --> I["sparserefine.datasets.Cityscapes (val)"]

        D -- "uses" --> H
        E -- "uses" --> I

        J["DataModule(dataloaders={'train': D, 'val': E})"]
        D -- "passed to" --> J
        E -- "passed to" --> J
    end

    subgraph "Runtime Data Access"
        J -- "train_dataloader()" --> D
        J -- "val_dataloader()" --> E
        D -- "provides batches" --> K["Lightning Trainer (train step)"]
        E -- "provides batches" --> L["Lightning Trainer (validation step)"]
    end
```

**Diagram: DataModule and DataLoader Instantiation Flow**

Sources:
* [configs/data/cityscapes.yaml:1-25]()
* [sparserefine/utils/modules/data.py:9-18]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/utils/__init__.py](sparserefine/utils/__init__.py)
- [sparserefine/utils/modules/model.py](sparserefine/utils/modules/model.py)

</details>



The training system in SparseRefine orchestrates the entire learning process, from defining the model's behavior during training and validation to managing losses, metrics, and the overall training environment. This page provides a high-level overview of the core components: the Lightning module that encapsulates the training logic, the loss functions used to guide optimization, the metrics for evaluating performance, and the utilities for configuring the training process.

For detailed information on each component, please refer to the linked child pages.

## ModelModule (LightningModule)

The `ModelModule` [sparserefine/utils/modules/model.py:16-85]() is the central component that inherits from `lightning.L.LightningModule` [sparserefine/utils/modules/model.py:16](). It integrates the SparseRefiner model, defines the training and validation steps, handles logging, and configures the optimizer and learning rate scheduler. This module acts as the bridge between the raw model and the PyTorch Lightning Trainer, providing a structured way to manage the training loop.

For details on the `training_step`, `validation_step`, `_shared_step`, and optimizer/scheduler configuration, see [ModelModule (LightningModule)](#4.1).

Sources:
* [sparserefine/utils/modules/model.py:16-85]()

## Losses

The training process is driven by a collection of loss functions, managed by a `LossCollection` [sparserefine/utils/modules/model.py:22]() object. This allows for combining multiple loss terms, such as `CrossEntropyLoss` and `DiceLoss`, to provide a comprehensive signal for model optimization. Each loss function adheres to a contract regarding `output_key`, `target_key`, and `ignore_index` to correctly extract relevant data from the model's output and the ground truth.

For a detailed explanation of the `LossCollection` and individual loss functions, see [Losses](#4.2).

Sources:
* [sparserefine/utils/modules/model.py:22]()

## Metrics

To evaluate the model's performance, various metrics are employed, encapsulated within a `MetricCollection` [sparserefine/utils/modules/model.py:23](). These include `Accuracy` and `JaccardIndex` (mIoU), calculated for different outputs (input, output, ensemble) and different regions (mask, full). A consistent naming scheme is used for logging these metrics, making it easy to track performance across different stages and components of the SparseRefiner.

For a comprehensive overview of the metrics, their calculation, and the naming conventions, see [Metrics](#4.3).

Sources:
* [sparserefine/utils/modules/model.py:23]()

## Trainer, Callbacks and Loggers

The training process is managed by the PyTorch Lightning `Trainer`. The `Trainer` orchestrates the entire training loop, including epoch management, device placement, and distributed training. It leverages `Callbacks` for specific actions during training, such as saving model checkpoints (`ModelCheckpoint`) and early stopping. Various `Loggers` (e.g., `WandbLogger`, `TensorBoardLogger`, `CSVLogger`) are integrated to record and visualize training progress, metrics, and other relevant information.

For detailed configuration of the `Trainer`, available callbacks, and logger options, see [Trainer, Callbacks and Loggers](#4.4).

### Training System Overview

The following diagram illustrates the high-level interaction between the core components of the training system.

```mermaid
graph TD
    subgraph "Training System"
        A["scripts/train.py"] --> B("Lightning Trainer")
        B --> C("ModelModule")
        C --> D("SparseRefiner Model")
        C --> E("LossCollection")
        C --> F("MetricCollection")
        B --> G("Callbacks")
        B --> H("Loggers")
    end

    D -- "Model Outputs" --> E
    D -- "Model Outputs" --> F
    E -- "Loss Value" --> C
    F -- "Metric Updates" --> C
    C -- "Log Data" --> H
    G -- "Control Training" --> B

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Title: "High-Level Training System Flow"
Sources:
* [sparserefine/utils/modules/model.py:16-85]()

### ModelModule Internal Flow

The `ModelModule` [sparserefine/utils/modules/model.py:16-85]() is the central orchestrator for training and validation steps. It takes the model, optimizer, scheduler, losses, and metrics as inputs during initialization.

```mermaid
graph TD
    subgraph "ModelModule (sparserefine/utils/modules/model.py)"
        MM["ModelModule(model, optimizer, scheduler, losses, metrics, cfg)"]
        MM -- "calls" --> FWD("forward(data)")
        FWD -- "calls" --> M("self.model(data)")
        MM -- "calls" --> TS("training_step(data, batch_idx)")
        MM -- "calls" --> VS("validation_step(data, batch_idx)")
        TS -- "calls" --> SS("_shared_step(data, split='train', on_step=True)")
        VS -- "calls" --> SS("_shared_step(data, split='val', on_step=False)")
        SS -- "calls" --> M
        SS -- "calculates" --> L("self.losses(data)")
        SS -- "updates (if val)" --> MET("self.metrics.update(data)")
        SS -- "logs" --> LOG("self.log / self.log_dict")
        MM -- "configures" --> CO("configure_optimizers()")
        CO -- "returns" --> OPT("self.optimizer")
        CO -- "returns" --> SCHED("self.scheduler")
    end

    style MM fill:#fff,stroke:#333,stroke-width:2px
    style FWD fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style TS fill:#fff,stroke:#333,stroke-width:2px
    style VS fill:#fff,stroke:#333,stroke-width:2px
    style SS fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style MET fill:#fff,stroke:#333,stroke-width:2px
    style LOG fill:#fff,stroke:#333,stroke-width:2px
    style CO fill:#fff,stroke:#333,stroke-width:2px
    style OPT fill:#fff,stroke:#333,stroke-width:2px
    style SCHED fill:#fff,stroke:#333,stroke-width:2px
```
Title: "ModelModule Internal Workflow"
Sources:
* [sparserefine/utils/modules/model.py:16-85]()

---

# Page: ModelModule (LightningModule)

# ModelModule (LightningModule)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/optimizer/adamw.yaml](configs/optimizer/adamw.yaml)
- [configs/scheduler/cosine.yaml](configs/scheduler/cosine.yaml)
- [sparserefine/utils/modules/model.py](sparserefine/utils/modules/model.py)

</details>



The `ModelModule` class [sparserefine/utils/modules/model.py:16-83]() serves as the core `LightningModule` for SparseRefine, orchestrating the training and validation loops. It encapsulates the model, loss functions, metrics, and handles optimizer and learning rate scheduler configuration, as well as logging.

## Initialization and Structure

The `ModelModule` is initialized with the following components:
- `model`: The actual neural network (`nn.Module`) that performs the refinement.
- `optimizer`: The optimization algorithm (e.g., AdamW).
- `scheduler`: The learning rate scheduler (e.g., CosineAnnealingLR).
- `losses`: A `LossCollection` instance to compute various loss terms.
- `metrics`: A `MetricCollection` instance to track performance metrics.
- `cfg`: The Hydra configuration dictionary, saved as hyperparameters.

```python
class ModelModule(L.LightningModule):
    def __init__(
        self,
        model: nn.Module,
        optimizer: Optimizer,
        scheduler: LRScheduler,
        losses: LossCollection,
        metrics: MetricCollection,
        cfg: DictConfig,
    ) -> None:
        super().__init__()
        self.model = model
        self.optimizer = optimizer
        self.scheduler = scheduler
        self.losses = losses
        self.metrics = metrics
        self.save_hyperparameters(cfg, ignore=["model", "optimizer", "scheduler", "losses", "metrics"])
```
Sources: [sparserefine/utils/modules/model.py:16-33]()

## Forward Pass

The `forward` method simply delegates to the encapsulated `self.model`, passing the input `data` dictionary.
```python
    def forward(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return self.model(data)
```
Sources: [sparserefine/utils/modules/model.py:35-36]()

## Training and Validation Steps

Both `training_step` and `validation_step` (and `test_step`) internally call the `_shared_step` method [sparserefine/utils/modules/model.py:48-70]() to avoid code duplication.

### Diagram: Shared Step Data Flow
```mermaid
graph TD
    A[Input Data Dict] --> B{self(data) / Model Forward Pass};
    B --> C[Output Data Dict];
    C --> D{self.losses(data) / Compute Loss};
    D --> E[Total Loss & Individual Losses Dict];
    E --> F{split == "val"?};
    F -- Yes --> G[self.metrics.update(data) / Update Metrics];
    F -- No --> H[Skip Metric Update];
    G --> I[Log Losses];
    H --> I;
    I --> J[Return {"loss": loss}];
```
Sources: [sparserefine/utils/modules/model.py:48-70]()

### `_shared_step` Details

The `_shared_step` method [sparserefine/utils/modules/model.py:48-70]() performs the following actions:
1.  **Model Inference**: Calls `self(data)` [sparserefine/utils/modules/model.py:49]() to pass the input `data` through the `SparseRefiner` model, producing an output `data` dictionary containing predictions.
2.  **Loss Calculation**: Computes the total loss and individual loss components using `self.losses(data)` [sparserefine/utils/modules/model.py:51]().
3.  **Metric Update (Validation Only)**: If the step is for validation (`split == "val"`), it updates the `MetricCollection` with the model's output [sparserefine/utils/modules/model.py:53]().
4.  **Logging**: Logs the total loss and individual loss components to the configured logger (e.g., WandB, TensorBoard).
    -   `on_step` and `on_epoch` flags control when the metrics are logged.
    -   `sync_dist=True` ensures proper logging in distributed training environments [sparserefine/utils/modules/model.py:55-68]().
5.  **Return Value**: Returns a dictionary containing the computed `loss` [sparserefine/utils/modules/model.py:70]().

## Epoch End Logging

At the end of a validation epoch, `on_validation_epoch_end` [sparserefine/utils/modules/model.py:72]() is called, which in turn calls `_log_epoch_metrics` [sparserefine/utils/modules/model.py:75-79](). This method:
1.  Computes the aggregated metrics from the `MetricCollection` [sparserefine/utils/modules/model.py:76]().
2.  Logs each computed metric with the prefix `val/metrics/` [sparserefine/utils/modules/model.py:77-78]().
3.  Resets the `MetricCollection` for the next epoch [sparserefine/utils/modules/model.py:79]().

## Optimizer and Scheduler Configuration

The `configure_optimizers` method [sparserefine/utils/modules/model.py:81-82]() is a standard Lightning method that returns the optimizer and learning rate scheduler.
-   The optimizer is provided directly during `ModelModule` initialization. An example configuration for `AdamW` is shown below.
-   The scheduler is also provided during initialization and is configured to run at `interval="epoch"`. An example configuration for `CosineAnnealingLR` is shown below.

### Diagram: Optimizer and Scheduler Configuration
```mermaid
graph TD
    A[ModelModule __init__] --> B(self.optimizer: Optimizer);
    A --> C(self.scheduler: LRScheduler);

    subgraph Optimizer Configuration
        B_cfg[configs/optimizer/adamw.yaml] --> B_inst[Instantiate AdamW];
        B_inst -- "_target_: torch.optim.AdamW" --> B;
        B_cfg -- "lr: ???" --> B_inst;
        B_cfg -- "weight_decay: ???" --> B_inst;
    end

    subgraph Scheduler Configuration
        C_cfg[configs/scheduler/cosine.yaml] --> C_inst[Instantiate CosineAnnealingLR];
        C_inst -- "_target_: torch.optim.lr_scheduler.CosineAnnealingLR" --> C;
        C_cfg -- "T_max: ${trainer.max_epochs}" --> C_inst;
    end

    D[configure_optimizers()] --> E[Return [self.optimizer], [{"scheduler": self.scheduler, "interval": "epoch"}]];
    E --> F[Lightning Trainer];
```
Sources:
[sparserefine/utils/modules/model.py:29-30]()
[sparserefine/utils/modules/model.py:81-82]()
[configs/optimizer/adamw.yaml:1-3]()
[configs/scheduler/cosine.yaml:1-2]()

---

# Page: Losses

# Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/losses/default.yaml](configs/losses/default.yaml)
- [configs/losses/dice.yaml](configs/losses/dice.yaml)
- [configs/losses/xent.yaml](configs/losses/xent.yaml)
- [sparserefine/losses/__init__.py](sparserefine/losses/__init__.py)
- [sparserefine/losses/collection.py](sparserefine/losses/collection.py)
- [sparserefine/losses/dice.py](sparserefine/losses/dice.py)
- [sparserefine/losses/xent.py](sparserefine/losses/xent.py)

</details>



This page details the loss functions used in the SparseRefine codebase, focusing on the `LossCollection` class, `CrossEntropyLoss`, and `DiceLoss`. It explains their implementation, how they interact with the data dictionary, and the contract for `output_key`, `target_key`, and `ignore_index`.

Sources:
- [sparserefine/losses/__init__.py]()
- [sparserefine/losses/collection.py]()
- [sparserefine/losses/dice.py]()
- [sparserefine/losses/xent.py]()
- [configs/losses/dice.yaml]()
- [configs/losses/xent.yaml]()
- [configs/losses/default.yaml]()

## LossCollection

The `LossCollection` class [sparserefine/losses/collection.py:9-21]() acts as a container for multiple loss modules, allowing them to be combined and weighted. It inherits from `torch.nn.ModuleDict`, enabling it to manage a dictionary of `nn.Module` instances, where each module is a specific loss function.

### Initialization

During initialization, `LossCollection` takes two arguments:
*   `modules`: A dictionary where keys are arbitrary names for the loss modules and values are instances of `nn.Module` (e.g., `CrossEntropyLoss`, `DiceLoss`). [sparserefine/losses/collection.py:12]()
*   `weights`: An optional dictionary specifying a weight for each loss module. If a loss key is not present in `weights`, it defaults to a weight of 1. [sparserefine/losses/collection.py:13]()

### Forward Pass

The `forward` method [sparserefine/losses/collection.py:18-21]() iterates through the contained loss modules, calls each one with the input `data` dictionary, and then sums their results, applying the specified weights. It returns a tuple containing the total weighted loss and a dictionary of individual loss values.

```python
class LossCollection(nn.ModuleDict):
    def __init__(
        self,
        modules: Dict[str, nn.Module],
        weights: Optional[Dict[str, float]] = None,
    ) -> None:
        super().__init__(modules)
        self.weights = weights or {}

    def forward(self, data: Dict[str, Any]) -> Tuple[torch.Tensor, Dict[str, torch.Tensor]]:
        losses = {key: val(data) for key, val in self.items()}
        loss = sum(self.weights.get(key, 1) * val for key, val in losses.items())
        return loss, losses
```

Sources:
- [sparserefine/losses/collection.py:9-21]()

### Diagram: LossCollection Data Flow

```mermaid
graph TD
    subgraph "LossCollection"
        A["data: Dict[str, Any]"] --> B{{"Iterate modules"}}
        B --> C["LossModule_1.forward(data)"]
        B --> D["LossModule_2.forward(data)"]
        C --> E1["loss_1"]
        D --> E2["loss_2"]
        E1 & E2 --> F{{"Apply weights and sum"}}
        F --> G["total_loss: torch.Tensor"]
        F --> H["individual_losses: Dict[str, torch.Tensor]"]
    end
    G & H --> I["Return (total_loss, individual_losses)"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: LossCollection Data Flow**

Sources:
- [sparserefine/losses/collection.py:18-21]()

## CrossEntropyLoss

The `CrossEntropyLoss` class [sparserefine/losses/xent.py:9-18]() is a wrapper around `torch.nn.CrossEntropyLoss` that extracts the necessary `output` and `target` tensors from a provided `data` dictionary.

### Initialization

It takes `output_key` and `target_key` as arguments, which are used to retrieve the prediction logits and ground truth labels from the `data` dictionary during the forward pass. [sparserefine/losses/xent.py:10-11]() Any additional `kwargs` are passed directly to the underlying `torch.nn.CrossEntropyLoss` constructor, allowing for configuration of parameters like `ignore_index` or `weight`.

### Forward Pass

The `forward` method [sparserefine/losses/xent.py:15-18]() retrieves the `output` and `target` tensors using the specified keys from the `data` dictionary and then calls the parent `CrossEntropyLoss`'s `forward` method.

```python
class CrossEntropyLoss(nn.CrossEntropyLoss):
    def __init__(self, output_key: str, target_key: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.output_key = output_key
        self.target_key = target_key

    def forward(self, data: Dict[str, Any]) -> torch.Tensor:
        output = data[self.output_key]
        target = data[self.target_key]
        return super().forward(output, target)
```

### Configuration Example

The configuration for `CrossEntropyLoss` typically specifies the `output_key`, `target_key`, and `ignore_index`. For example, `xent/o/mask` refers to the cross-entropy loss for the refined output logits (`logits/o/mask`) against the ground truth mask labels (`label/mask`), ignoring a specific index. [configs/losses/xent.yaml:2-6]()

```yaml
modules:
  xent/o/mask:
    _target_: sparserefine.losses.CrossEntropyLoss
    output_key: logits/o/mask
    target_key: label/mask
    ignore_index: ${data.ignore_index}
```

Sources:
- [sparserefine/losses/xent.py:9-18]()
- [configs/losses/xent.yaml:2-6]()

## DiceLoss

The `DiceLoss` class [sparserefine/losses/dice.py:10-37]() implements the Dice coefficient loss, commonly used in image segmentation. Similar to `CrossEntropyLoss`, it extracts its inputs from a `data` dictionary.

### Initialization

It takes `output_key`, `target_key`, `ignore_index` (optional), and `eps` (for numerical stability) as arguments. [sparserefine/losses/dice.py:18-22]()

### Forward Pass

The `forward` method [sparserefine/losses/dice.py:24-37]() performs the following steps:
1.  Retrieves `output` (logits) and `target` (ground truth labels) from the `data` dictionary using `output_key` and `target_key`. [sparserefine/losses/dice.py:25-26]()
2.  If `ignore_index` is specified, it filters out predictions and targets corresponding to the `ignore_index`. [sparserefine/losses/dice.py:28-30]()
3.  Applies `softmax` to the `output` logits to get probabilities. [sparserefine/losses/dice.py:32]()
4.  Converts the `target` labels into a one-hot encoded format. [sparserefine/losses/dice.py:33]()
5.  Calculates the intersection and cardinality for the Dice coefficient. [sparserefine/losses/dice.py:35-36]()
6.  Returns `1 - Dice_coefficient`. [sparserefine/losses/dice.py:36]()

```python
class DiceLoss(nn.Module):
    def __init__(
        self,
        output_key: str,
        target_key: str,
        ignore_index: Optional[int] = None,
        eps: float = 1e-5,
    ) -> None:
        super().__init__()
        self.output_key = output_key
        self.target_key = target_key
        self.ignore_index = ignore_index
        self.eps = eps

    def forward(self, data: Dict[str, Any]) -> torch.Tensor:
        output = data[self.output_key]
        target = data[self.target_key]

        if self.ignore_index is not None:
            output = output[target != self.ignore_index]
            target = target[target != self.ignore_index]

        output = F.softmax(output, dim=-1)
        target = torch.eye(output.shape[-1], dtype=output.dtype, device=output.device)[target.long()]

        intersection = torch.sum(output * target, dim=0)
        cardinality = torch.sum(output + target, dim=0)
        return 1 - (2 * intersection / (cardinality + self.eps)).mean()
```

### Configuration Example

Similar to `CrossEntropyLoss`, `DiceLoss` is configured with `output_key`, `target_key`, and `ignore_index`. For instance, `dice/o/mask` calculates the Dice loss for the refined output logits (`logits/o/mask`) against the ground truth mask labels (`label/mask`). [configs/losses/dice.yaml:2-6]()

```yaml
modules:
  dice/o/mask:
    _target_: sparserefine.losses.DiceLoss
    output_key: logits/o/mask
    target_key: label/mask
    ignore_index: ${data.ignore_index}
```

Sources:
- [sparserefine/losses/dice.py:10-37]()
- [configs/losses/dice.yaml:2-6]()

### Diagram: DiceLoss Data Flow

```mermaid
graph TD
    subgraph "DiceLoss"
        A["data: Dict[str, Any]"] --> B{"output_key"}
        A --> C{"target_key"}
        B --> D["output = data[output_key]"]
        C --> E["target = data[target_key]"]
        D & E --> F{{"Filter by ignore_index"}}
        F --> G["F.softmax(output)"]
        F --> H["torch.eye(...)[target.long()]"]
        G & H --> I["intersection = sum(output * target)"]
        G & H --> J["cardinality = sum(output + target)"]
        I & J --> K["Dice = 2 * intersection / (cardinality + eps)"]
        K --> L["loss = 1 - Dice.mean()"]
    end
    L --> M["Return loss: torch.Tensor"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: DiceLoss Data Flow**

Sources:
- [sparserefine/losses/dice.py:24-37]()

## Output/Target Key and Ignore Index Contract

All loss functions in SparseRefine adhere to a common contract for accessing data and handling ignored labels:

*   **`output_key`**: A string specifying the key in the input `data` dictionary that holds the model's raw prediction logits (`torch.Tensor`). These logits are typically in the shape `(N, C, H, W)` or `(N, C)` for segmentation tasks, where `C` is the number of classes.
*   **`target_key`**: A string specifying the key in the input `data` dictionary that holds the ground truth labels (`torch.Tensor`). These labels are typically in the shape `(N, H, W)` or `(N,)`, containing class indices.
*   **`ignore_index`**: An optional integer value. If provided, any pixels or elements in the `target` tensor that match this value will be excluded from the loss calculation. This is crucial for handling unannotated regions or boundaries in segmentation masks. The value for `ignore_index` is often configured globally, for example, using `${data.ignore_index}` in Hydra configurations. [configs/losses/dice.yaml:6]() [configs/losses/xent.yaml:6]()

This contract ensures consistency across different loss implementations and simplifies their integration into the `LossCollection` and the overall training pipeline.

Sources:
- [sparserefine/losses/dice.py:19-21]()
- [sparserefine/losses/xent.py:10-11]()
- [configs/losses/dice.yaml:6]()
- [configs/losses/xent.yaml:6]()

---

# Page: Metrics

# Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/metrics/default.yaml](configs/metrics/default.yaml)
- [configs/metrics/macc.yaml](configs/metrics/macc.yaml)
- [configs/metrics/miou.yaml](configs/metrics/miou.yaml)
- [sparserefine/metrics/__init__.py](sparserefine/metrics/__init__.py)
- [sparserefine/metrics/accuracy.py](sparserefine/metrics/accuracy.py)
- [sparserefine/metrics/jaccard.py](sparserefine/metrics/jaccard.py)

</details>



This page details the metrics used in SparseRefine for evaluating segmentation performance. The primary metrics are Accuracy and Jaccard Index (mean IoU), calculated for various stages of the refinement process and different output resolutions. A consistent naming scheme is employed to identify each metric.

## Metric Classes

SparseRefine utilizes two core metric classes, both inheriting from `torchmetrics.Metric` [sparserefine/metrics/accuracy.py:4](), [sparserefine/metrics/jaccard.py:4]():

*   `Accuracy` [sparserefine/metrics/accuracy.py:9-39](): Computes the overall pixel accuracy.
*   `JaccardIndex` [sparserefine/metrics/jaccard.py:9-42](): Computes the Jaccard Index (Intersection over Union, IoU) per class and then averages them to get mean IoU (mIoU).

Both classes are initialized with `output_key`, `target_key`, and an optional `ignore_index`. `JaccardIndex` additionally requires `num_classes` [sparserefine/metrics/jaccard.py:13](). These parameters dictate which data fields from the batch dictionary are used for metric calculation and which target pixels should be excluded.

### Accuracy Implementation

The `Accuracy` class tracks two internal states: `tp` (true positives) and `n` (total pixels) [sparserefine/metrics/accuracy.py:22-23]().

1.  **`update(self, data: Dict[str, Any]) -> None`**:
    *   Retrieves `output` and `target` tensors using `self.output_key` and `self.target_key` from the input `data` dictionary [sparserefine/metrics/accuracy.py:26-27]().
    *   Applies `torch.argmax` along the last dimension of the `output` to get the predicted class for each pixel [sparserefine/metrics/accuracy.py:29]().
    *   If `ignore_index` is provided, it filters out pixels from both `output` and `target` where the `target` matches `ignore_index` [sparserefine/metrics/accuracy.py:31-33]().
    *   Updates `self.tp` by summing where `output` equals `target` [sparserefine/metrics/accuracy.py:35]().
    *   Updates `self.n` by adding the number of elements in the (potentially filtered) `target` tensor [sparserefine/metrics/accuracy.py:36]().
2.  **`compute(self) -> torch.Tensor`**:
    *   Returns the ratio `self.tp / self.n` [sparserefine/metrics/accuracy.py:38]().

### JaccardIndex Implementation

The `JaccardIndex` class tracks two internal states: `i` (intersection) and `u` (union) for each class [sparserefine/metrics/jaccard.py:24-25]().

1.  **`update(self, data: Dict[str, Any]) -> None`**:
    *   Retrieves `output` and `target` tensors using `self.output_key` and `self.target_key` [sparserefine/metrics/jaccard.py:28-29]().
    *   Applies `torch.argmax` along the last dimension of the `output` [sparserefine/metrics/jaccard.py:31]().
    *   If `ignore_index` is provided, it filters out pixels from both `output` and `target` where the `target` matches `ignore_index` [sparserefine/metrics/jaccard.py:33-35]().
    *   Iterates through each class `c` from `0` to `num_classes - 1` [sparserefine/metrics/jaccard.py:37]().
    *   For each class, it updates `self.i[c]` by summing pixels where both `output` and `target` are equal to `c` (intersection) [sparserefine/metrics/jaccard.py:38]().
    *   Updates `self.u[c]` by summing pixels where either `output` or `target` (or both) are equal to `c` (union) [sparserefine/metrics/jaccard.py:39]().
2.  **`compute(self) -> torch.Tensor`**:
    *   Calculates the IoU for each class as `self.i / self.u.clamp(min=1e-5)` [sparserefine/metrics/jaccard.py:41](). The `clamp` operation prevents division by zero.
    *   Returns the mean of these per-class IoU values [sparserefine/metrics/jaccard.py:41]().

```mermaid
graph TD
    subgraph "Metric Calculation Flow"
        A[Input Data Dict] --> B{Metric.update(data)}
        B --> C{Retrieve output_key, target_key}
        C --> D[Apply argmax to output]
        D --> E{Filter by ignore_index?}
        E -- Yes --> F[Remove ignored pixels]
        E -- No --> G[Use all pixels]
        F --> H{Update internal states (tp, n or i, u)}
        G --> H
        H --> I[Metric.compute()]
        I --> J[Calculate final metric value]
    end

    subgraph "Accuracy Class"
        Acc_Init["Accuracy.__init__"] --> Acc_Update["Accuracy.update"]
        Acc_Update --> Acc_Compute["Accuracy.compute"]
        Acc_Update -- "Updates tp, n" --> Acc_States["tp, n (torch.tensor)"]
        Acc_Compute -- "Returns tp / n" --> Acc_Result["Accuracy Value"]
    end

    subgraph "JaccardIndex Class"
        Jacc_Init["JaccardIndex.__init__"] --> Jacc_Update["JaccardIndex.update"]
        Jacc_Update --> Jacc_Compute["JaccardIndex.compute"]
        Jacc_Update -- "Updates i, u (torch.zeros(num_classes))" --> Jacc_States["i, u (torch.tensor)"]
        Jacc_Compute -- "Returns mean(i / u)" --> Jacc_Result["mIoU Value"]
    end

    Acc_Init -.-> B
    Jacc_Init -.-> B
```
**Diagram 1: Metric Calculation Flow**
Sources: [sparserefine/metrics/accuracy.py:25-39](), [sparserefine/metrics/jaccard.py:27-42]()

## Metric Naming Scheme

The metric names follow a consistent pattern to indicate the metric type, the output stage, and the resolution of the output.

The general format is: `[metric_type]/[output_stage]/[resolution]`

*   **`metric_type`**:
    *   `macc`: Mean Accuracy [configs/metrics/macc.yaml:1]()
    *   `miou`: Mean Jaccard Index (mIoU) [configs/metrics/miou.yaml:1]()
*   **`output_stage`**: Refers to the output of different stages in the SparseRefine pipeline:
    *   `i`: Initial (input) logits from the baseline model.
    *   `o`: Output logits from the SparseRefiner (refined logits).
    *   `e`: Ensembled logits, combining `i` and `o`.
*   **`resolution`**: Indicates the resolution of the segmentation mask:
    *   `mask`: Refers to the sparse, high-resolution mask where refinement occurs.
    *   `full`: Refers to the full, original resolution output.

### Example Metric Configurations

The metric configurations are defined in Hydra YAML files under `configs/metrics/`.

#### Accuracy Metrics (`macc`)

Accuracy metrics are typically calculated only on the `mask` resolution, as the refinement process primarily targets these sparse regions.

```yaml
# configs/metrics/macc.yaml
macc/i/mask:
  _target_: sparserefine.metrics.Accuracy
  output_key: logits/i/mask
  target_key: label/mask
  ignore_index: ${data.ignore_index}

macc/o/mask:
  _target_: sparserefine.metrics.Accuracy
  output_key: logits/o/mask
  target_key: label/mask
  ignore_index: ${data.ignore_index}

macc/e/mask:
  _target_: sparserefine.metrics.Accuracy
  output_key: logits/e/mask
  target_key: label/mask
  ignore_index: ${data.ignore_index}
```
Sources: [configs/metrics/macc.yaml:1-16]()

#### Jaccard Index Metrics (`miou`)

Jaccard Index (mIoU) metrics are calculated for both `mask` and `full` resolutions to assess performance at different granularities.

```yaml
# configs/metrics/miou.yaml
miou/i/mask:
  _target_: sparserefine.metrics.JaccardIndex
  output_key: logits/i/mask
  target_key: label/mask
  num_classes: ${data.num_classes}
  ignore_index: ${data.ignore_index}

miou/i/full:
  _target_: sparserefine.metrics.JaccardIndex
  output_key: logits/i/full
  target_key: label/full
  num_classes: ${data.num_classes}
  ignore_index: ${data.ignore_index}

# ... similar entries for miou/o/mask, miou/o/full, miou/e/mask, miou/e/full
```
Sources: [configs/metrics/miou.yaml:1-41]()

### Metric Instantiation

Metrics are instantiated using Hydra's `_target_` mechanism [configs/metrics/macc.yaml:2](), [configs/metrics/miou.yaml:2](). The `defaults` list in `configs/metrics/default.yaml` ensures that both `macc` and `miou` metric groups are included by default in the configuration [configs/metrics/default.yaml:1-3]().

```mermaid
graph TD
    subgraph "Metric Naming and Configuration"
        A["configs/metrics/default.yaml"] --> B["defaults: [macc, miou]"]
        B --> C["configs/metrics/macc.yaml"]
        B --> D["configs/metrics/miou.yaml"]

        C --> C1["macc/i/mask"]
        C --> C2["macc/o/mask"]
        C --> C3["macc/e/mask"]

        D --> D1["miou/i/mask"]
        D --> D2["miou/i/full"]
        D --> D3["miou/o/mask"]
        D --> D4["miou/o/full"]
        D --> D5["miou/e/mask"]
        D --> D6["miou/e/full"]

        C1 -- "_target_: sparserefine.metrics.Accuracy" --> AccClass["sparserefine.metrics.Accuracy"]
        D1 -- "_target_: sparserefine.metrics.JaccardIndex" --> JaccClass["sparserefine.metrics.JaccardIndex"]

        subgraph "Metric Parameters"
            P1["output_key: logits/[i|o|e]/[mask|full]"]
            P2["target_key: label/[mask|full]"]
            P3["ignore_index: ${data.ignore_index}"]
            P4["num_classes: ${data.num_classes}"]
        end

        C1 --> P1; C1 --> P2; C1 --> P3;
        D1 --> P1; D1 --> P2; D1 --> P3; D1 --> P4;
    end
```
**Diagram 2: Metric Configuration and Naming Scheme**
Sources: [configs/metrics/macc.yaml:1-16](), [configs/metrics/miou.yaml:1-41](), [configs/metrics/default.yaml:1-3](), [sparserefine/metrics/accuracy.py:9](), [sparserefine/metrics/jaccard.py:9]()

---

# Page: Trainer, Callbacks and Loggers

# Trainer, Callbacks and Loggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/callbacks/checkpoints.yaml](configs/callbacks/checkpoints.yaml)
- [configs/callbacks/default.yaml](configs/callbacks/default.yaml)
- [configs/callbacks/monitors.yaml](configs/callbacks/monitors.yaml)
- [configs/loggers/csv.yaml](configs/loggers/csv.yaml)
- [configs/loggers/default.yaml](configs/loggers/default.yaml)
- [configs/loggers/tensorboard.yaml](configs/loggers/tensorboard.yaml)
- [configs/loggers/wandb.yaml](configs/loggers/wandb.yaml)
- [configs/trainer/default.yaml](configs/trainer/default.yaml)

</details>



This page details the configuration of the PyTorch Lightning `Trainer`, various `Callback` implementations for monitoring and checkpointing, and the different `Logger` integrations available in the SparseRefine codebase. It covers how these components are configured using Hydra and their roles in managing the training process, saving models, and recording experiment data.

## Trainer Configuration

The `Trainer` class from PyTorch Lightning orchestrates the entire training and validation loop. Its configuration is managed through Hydra, primarily defined in `configs/trainer/default.yaml`. Key parameters include:

*   `accelerator`: Specifies the type of hardware accelerator to use, e.g., `gpu` [configs/trainer/default.yaml:1]().
*   `strategy`: Defines the distributed training strategy, such as `ddp` (Distributed Data Parallel) [configs/trainer/default.yaml:2]().
*   `devices`: The number of devices (e.g., GPUs) to use for training [configs/trainer/default.yaml:3]().
*   `max_epochs`: The maximum number of training epochs. This is typically left undefined (`???`) in the default configuration and set by specific experiment configurations [configs/trainer/default.yaml:4]().
*   `default_root_dir`: The base directory where all training outputs (checkpoints, logs, etc.) will be saved. It interpolates from the `run.dir` variable [configs/trainer/default.yaml:5]().

Sources:
* [configs/trainer/default.yaml]()

## Callbacks

Callbacks are hooks that allow custom logic to be executed at various stages of the training process. SparseRefine uses `ModelCheckpoint` for saving model states and `LearningRateMonitor` for tracking learning rate changes. These are configured in the `configs/callbacks` directory.

### Model Checkpointing

The `ModelCheckpoint` callback is used to save the model's state during training. Two main checkpointing configurations are provided:

*   **`checkpoints/latest`**: Saves the model every `every_n_epochs` (defaulting to 1) regardless of performance. The filename is `latest` [configs/callbacks/checkpoints.yaml:1-6]().
*   **`checkpoints/best`**: Saves the model only when a monitored metric improves. It monitors `val/metrics/miou/e/full` (mIoU of ensembled full output on validation set) and saves the model with the highest value (`mode: max`) [configs/callbacks/checkpoints.yaml:7-13]().

Both checkpoints are saved in a `checkpoints/` subdirectory within the `run.dir` [configs/callbacks/checkpoints.yaml:3, 9]().

### Learning Rate Monitoring

The `LearningRateMonitor` callback logs the current learning rate at specified intervals. In SparseRefine, it's configured to log the learning rate at the end of each epoch (`logging_interval: epoch`) [configs/callbacks/monitors.yaml:1-3]().

### Callback Configuration Flow

The default callbacks are composed using Hydra's `defaults` list in `configs/callbacks/default.yaml`, which includes both `checkpoints` and `monitors` [configs/callbacks/default.yaml:1-3]().

Diagram: Callback Configuration
```mermaid
graph TD
    A[configs/callbacks/default.yaml] --> B[checkpoints]
    A --> C[monitors]
    B --> D[configs/callbacks/checkpoints.yaml::checkpoints/latest]
    B --> E[configs/callbacks/checkpoints.yaml::checkpoints/best]
    C --> F[configs/callbacks/monitors.yaml::monitors/lr]
    D -- "_target_: lightning.pytorch.callbacks.ModelCheckpoint" --> G[ModelCheckpoint "latest"]
    E -- "_target_: lightning.pytorch.callbacks.ModelCheckpoint" --> H[ModelCheckpoint "best"]
    F -- "_target_: lightning.pytorch.callbacks.LearningRateMonitor" --> I[LearningRateMonitor]
    G -- "dirpath: ${run.dir}/checkpoints/" --> J[Trainer]
    H -- "dirpath: ${run.dir}/checkpoints/" --> J
    I --> J
```
Sources:
* [configs/callbacks/checkpoints.yaml]()
* [configs/callbacks/default.yaml]()
* [configs/callbacks/monitors.yaml]()

## Loggers

Loggers are used to record metrics, parameters, and other information during training. SparseRefine integrates with several popular logging services and local file-based logging. The default loggers are defined in `configs/loggers/default.yaml` [configs/loggers/default.yaml:1-4]().

### CSV Logger

The `CSVLogger` saves training metrics to CSV files locally. It stores logs in a `csv/` subdirectory within `run.dir` [configs/loggers/csv.yaml:1-6]().

### TensorBoard Logger

The `TensorBoardLogger` integrates with TensorBoard for visualization of metrics and other training data. Logs are saved to a `tensorboard/` subdirectory within `run.dir` [configs/loggers/tensorboard.yaml:1-6]().

### Weights & Biases (WandB) Logger

The `WandbLogger` integrates with Weights & Biases for experiment tracking, visualization, and collaboration. It uses `run.dir` as its save directory and leverages `run.id` and `run.project` for experiment identification [configs/loggers/wandb.yaml:1-5]().

Diagram: Logger Configuration
```mermaid
graph TD
    A[configs/loggers/default.yaml] --> B[csv]
    A --> C[tensorboard]
    A --> D[wandb]
    B -- "_target_: lightning.pytorch.loggers.CSVLogger" --> E[CSVLogger]
    C -- "_target_: lightning.pytorch.loggers.TensorBoardLogger" --> F[TensorBoardLogger]
    D -- "_target_: lightning.pytorch.loggers.WandbLogger" --> G[WandbLogger]
    E -- "save_dir: ${run.dir}/csv/" --> H[Trainer]
    F -- "save_dir: ${run.dir}/tensorboard/" --> H
    G -- "save_dir: ${run.dir}" --> H
```
Sources:
* [configs/loggers/csv.yaml]()
* [configs/loggers/default.yaml]()
* [configs/loggers/tensorboard.yaml]()
* [configs/loggers/wandb.yaml]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default.yaml](configs/default.yaml)
- [sparserefine/utils/instantiators.py](sparserefine/utils/instantiators.py)

</details>



The SparseRefine codebase leverages [Hydra](https://hydra.cc/) for its configuration system, providing a flexible and extensible way to manage experiment parameters. This page offers a high-level overview of the Hydra config tree structure, how configurations are composed, and the conventions used for interpolation. The system is designed to allow easy modification of various components, from data loading and model architecture to training parameters and logging.

For detailed information on specific aspects of the configuration system, please refer to the child pages:
- [Config Groups and Composition](#5.1) covers the `defaults` list, `_target_` instantiation, `${data.*}` interpolation, and overriding configurations from the command-line interface (CLI).
- [Experiment Configs per Baseline](#5.2) provides examples of experiment configuration files for different baselines like HRNet-W48, SegFormer-B5, Mask2Former-T/L, and SegNeXt-L, including their baseline and threshold choices.

## Hydra Config Tree Overview

The core of the configuration system is built around a hierarchical structure of YAML files. These files define various components of the training pipeline, such as the model, optimizer, scheduler, losses, metrics, trainer, loggers, and callbacks. The `configs/default.yaml` file serves as the entry point, defining a `defaults` list that specifies which configuration groups to load.

The `instantiate_*` utility functions in `sparserefine/utils/instantiators.py` are crucial for converting these declarative configurations into executable Python objects. They take a `DictConfig` object (representing a part of the Hydra configuration) and use `hydra.utils.instantiate` to create instances of classes or call functions specified within the configuration.

### Configuration Instantiation Flow

The following diagram illustrates how the main components of the training system are instantiated from the Hydra configuration.

```mermaid
graph TD
    A[scripts/train.py] --> B{Load Hydra Config};
    B --> C[DictConfig];

    C --> D[instantiate_data(cfg)];
    D --> D1[cfg.data.loaders];
    D1 --> D2[DataModule];
    D2 --> D3[L.LightningDataModule];

    C --> E[instantiate_model(cfg)];
    E --> E1[cfg.model];
    E1 --> E2[model = instantiate(cfg.model)];
    E --> E3[cfg.optimizer];
    E3 --> E4[optimizer = instantiate(cfg.optimizer, params=model.parameters())];
    E --> E5[cfg.scheduler];
    E5 --> E6[scheduler = instantiate(cfg.scheduler, optimizer=optimizer)];
    E --> E7[cfg.losses];
    E7 --> E8[losses = LossCollection(**instantiate(cfg.losses))];
    E --> E9[cfg.metrics];
    E9 --> E10[metrics = MetricCollection(dict(instantiate(cfg.metrics)))];
    E --> E11[ModelModule];
    E11 --> E12[L.LightningModule];

    C --> F[instantiate_trainer(cfg)];
    F --> F1[cfg.loggers];
    F1 --> F2[loggers = [instantiate(logger) for logger in cfg.loggers.values()]];
    F --> F3[cfg.callbacks];
    F3 --> F4[callbacks = [instantiate(callback) for callback in cfg.callbacks.values()]];
    F --> F5[cfg.trainer];
    F5 --> F6[L.Trainer(**instantiate(cfg.trainer), logger=loggers, callbacks=callbacks)];

    D3 & E12 & F6 --> G[Training Process];
```
Sources: [sparserefine/utils/instantiators.py:1-39](), [configs/default.yaml:1-11]()

## Defaults List and Configuration Composition

The `defaults` list in `configs/default.yaml` is central to how configurations are composed. It specifies a list of configuration groups that Hydra should load and merge. Each item in the `defaults` list typically refers to a directory within the `configs` folder, allowing for modular organization of configuration components. For example, `data: ???` indicates that a `data` configuration group must be provided, while `losses: default` points to a specific default configuration for losses.

This mechanism enables building complex configurations by combining smaller, reusable parts. For details on how this composition works and how to override default values, see [Config Groups and Composition](#5.1).

```mermaid
graph TD
    A[configs/default.yaml] --> B{defaults:};
    B --> C[data: ???];
    B --> D[model: ???];
    B --> E[optimizer: ???];
    B --> F[scheduler: ???];
    B --> G[losses: default];
    B --> H[metrics: default];
    B --> I[trainer: default];
    B --> J[loggers: default];
    B --> K[callbacks: default];

    subgraph Configuration Groups
        C1[configs/data/*.yaml]
        D1[configs/model/*.yaml]
        E1[configs/optimizer/*.yaml]
        F1[configs/scheduler/*.yaml]
        G1[configs/losses/default.yaml]
        H1[configs/metrics/default.yaml]
        I1[configs/trainer/default.yaml]
        J1[configs/loggers/default.yaml]
        K1[configs/callbacks/default.yaml]
    end

    C --> C1;
    D --> D1;
    E --> E1;
    F --> F1;
    G --> G1;
    H --> H1;
    I --> I1;
    J --> J1;
    K --> K1;

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style H1 fill:#fff,stroke:#333,stroke-width:2px
    style I1 fill:#fff,stroke:#333,stroke-width:2px
    style J1 fill:#fff,stroke:#333,stroke-width:2px
    style K1 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [configs/default.yaml:1-11]()

## `_target_` Instantiation and Interpolation

Hydra's `_target_` key is used to specify the Python class or function to be instantiated. When `hydra.utils.instantiate` is called, it looks for this key and uses the specified path to import and create an object. Other keys in the same dictionary are passed as arguments to the constructor or function.

Interpolation, denoted by `${...}`, allows values from one part of the configuration to be referenced in another. This is particularly useful for creating dynamic configurations, such as setting the output directory based on the run ID (`run.dir: ${hydra:runtime.output_dir}`).

For a deeper dive into `_target_` usage and various interpolation patterns, refer to [Config Groups and Composition](#5.1).

## Experiment-Specific Configurations

The codebase includes a set of experiment configuration files, typically found under `configs/experiment/`, that combine various configuration groups to define specific training runs. These files often specify the baseline model, dataset, and other parameters tailored for a particular experiment.

For examples of these experiment configurations and how they are structured for different baselines, see [Experiment Configs per Baseline](#5.2).
Sources: [configs/default.yaml:13-21]()

---

# Page: Config Groups and Composition

# Config Groups and Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/cityscapes.yaml](configs/data/cityscapes.yaml)
- [configs/default.yaml](configs/default.yaml)
- [configs/model/default.yaml](configs/model/default.yaml)

</details>



This page details how SparseRefine leverages Hydra for configuration management, focusing on config groups, object instantiation using `_target_`, variable interpolation, and command-line overrides. Understanding these concepts is crucial for configuring and extending the SparseRefine codebase.

## Hydra Defaults List

Hydra's `defaults` list is a core mechanism for composing configurations from multiple files. The `configs/default.yaml` file defines the top-level `defaults` list for the entire project [configs/default.yaml:1-12](). This list specifies which config groups are loaded by default when a Hydra application starts. Each entry in the `defaults` list corresponds to a config group, and Hydra will attempt to find a matching `.yaml` file within the `configs` directory structure.

For example, the entry `- data: ???` [configs/default.yaml:3]() indicates that a configuration for the `data` group must be provided. The `???` syntax signifies that this group is mandatory and must be explicitly set, either by another default or via the command line. Similarly, `- model: ???` [configs/default.yaml:4]() requires a model configuration. Other entries like `- losses: default` [configs/default.yaml:7]() specify that the `default.yaml` file within the `losses` config group should be loaded.

### Diagram: Default Config Group Loading
```mermaid
graph TD
    A[Start Hydra Application] --> B{Load configs/default.yaml};
    B --> C{Parse 'defaults' list};
    C --> D1["- _self_"];
    C --> D2["- data: ???"];
    C --> D3["- model: ???"];
    C --> D4["- optimizer: ???"];
    C --> D5["- scheduler: ???"];
    C --> D6["- losses: default"];
    C --> D7["- metrics: default"];
    C --> D8["- trainer: default"];
    C --> D9["- loggers: default"];
    C --> D10["- callbacks: default"];

    D2 --> E1{Require 'data' config};
    D3 --> E2{Require 'model' config};
    D6 --> F1[Load configs/losses/default.yaml];
    F1 --> G1[Compose 'losses' config];
    E1 --> G2[Compose 'data' config];
    E2 --> G3[Compose 'model' config];
    G1 & G2 & G3 --> H[Final Composed Configuration];
```
Sources: [configs/default.yaml:1-12]()

## `_target_` for Object Instantiation

Hydra provides a powerful mechanism for instantiating Python objects directly from configuration files using the `_target_` key. When Hydra encounters a dictionary with a `_target_` key, it attempts to import the specified class or function and then instantiate it with the other keys in the dictionary as arguments.

For instance, in `configs/data/cityscapes.yaml`, the `loaders.train` section defines a `DataLoader` [configs/data/cityscapes.yaml:7]() and its nested `dataset` [configs/data/cityscapes.yaml:9]() using `_target_`.

```yaml
loaders:
  train:
    _target_: torch.utils.data.DataLoader
    dataset:
      _target_: sparserefine.datasets.Cityscapes
      root: /dataset/cityscapes/
      prediction_dir: /dataset/cityscapes-preds/${data.baseline}/
      split: train
    batch_size: 4
    num_workers: 4
    shuffle: true
```
Here, `torch.utils.data.DataLoader` will be instantiated with `dataset`, `batch_size`, `num_workers`, and `shuffle` as arguments. The `dataset` argument itself is an instance of `sparserefine.datasets.Cityscapes`.

Similarly, in `configs/model/default.yaml`, the top-level `_target_: sparserefine.models.SparseRefiner` [configs/model/default.yaml:1]() indicates that the entire model configuration will be used to instantiate a `SparseRefiner` object. Its sub-components like `selector`, `featurizer`, `backbone`, `classifier`, and `ensembler` are also instantiated using their respective `_target_` keys [configs/model/default.yaml:4-25]().

### Diagram: `_target_` Instantiation Flow
```mermaid
graph TD
    A[Hydra Config Node] --> B{Contains "_target_"?};
    B -- Yes --> C[Extract "_target_" value];
    C --> D[Import Python Class/Function];
    D --> E[Extract remaining keys as arguments];
    E --> F[Instantiate Object];
    F --> G[Return Object Instance];
    B -- No --> H[Treat as regular dictionary];

    subgraph "Example: DataLoader"
        DL_NODE["loaders.train:
        _target_: torch.utils.data.DataLoader
        dataset: ...
        batch_size: 4"]
        DL_NODE --> DL_TARGET["_target_: torch.utils.data.DataLoader"];
        DL_TARGET --> DL_IMPORT[Import DataLoader];
        DL_IMPORT --> DL_ARGS[Args: dataset, batch_size, num_workers, shuffle];
        DL_ARGS --> DL_INST[Instantiate DataLoader];
    end

    subgraph "Example: Cityscapes Dataset"
        CS_NODE["dataset:
        _target_: sparserefine.datasets.Cityscapes
        root: /dataset/cityscapes/
        ..."]
        CS_NODE --> CS_TARGET["_target_: sparserefine.datasets.Cityscapes"];
        CS_TARGET --> CS_IMPORT[Import Cityscapes];
        CS_IMPORT --> CS_ARGS[Args: root, prediction_dir, split];
        CS_ARGS --> CS_INST[Instantiate Cityscapes];
    end

    DL_ARGS -.-> CS_INST;
```
Sources:
[configs/data/cityscapes.yaml:7-10]()
[configs/model/default.yaml:1]()
[configs/model/default.yaml:4-25]()

## `${data.*}` Interpolation

Hydra supports variable interpolation, allowing values from one part of the configuration to be referenced in another. The syntax `${group.key}` is used for this purpose. A common pattern in SparseRefine is to use `${data.*}` to reference values defined within the `data` config group.

For example, in `configs/data/cityscapes.yaml`, the `prediction_dir` for the `Cityscapes` dataset is defined as `/dataset/cityscapes-preds/${data.baseline}/` [configs/data/cityscapes.yaml:11](). This means that the `baseline` value, which is expected to be set within the `data` config group, will be interpolated into the path.

Similarly, in `configs/model/default.yaml`, the `classifier.out_features` is set to `${data.num_classes}` [configs/model/default.yaml:21]() and `ensembler.num_classes` is also set to `${data.num_classes}` [configs/model/default.yaml:25](). This ensures that the number of output classes for the model components automatically matches the `num_classes` defined in the `data` configuration.

This interpolation mechanism promotes consistency and reduces redundancy across configuration files.

### Diagram: Data Interpolation
```mermaid
graph TD
    A[configs/data/cityscapes.yaml] --> B{data.baseline: ???};
    A --> C{data.num_classes: 19};

    D[configs/model/default.yaml] --> E[classifier.out_features: ${data.num_classes}];
    D --> F[ensembler.num_classes: ${data.num_classes}];
    A --> G[loaders.train.dataset.prediction_dir: /dataset/cityscapes-preds/${data.baseline}/];

    C -- Interpolates --> E;
    C -- Interpolates --> F;
    B -- Interpolates --> G;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
[configs/data/cityscapes.yaml:1-2]()
[configs/data/cityscapes.yaml:11]()
[configs/model/default.yaml:21]()
[configs/model/default.yaml:25]()

## Overriding from CLI

Hydra allows any configuration value to be overridden directly from the command line. This is a powerful feature for quickly experimenting with different settings without modifying the configuration files. The syntax for overriding is `group.key=value`.

For example, to run a training script (`scripts/train.py`) and specify the `baseline` for the `data` config group, you would use:
```bash
python scripts/train.py data.baseline=hrnet_w48
```
This command would set the `data.baseline` value to `hrnet_w48`, which would then be interpolated into paths like `prediction_dir` as `/dataset/cityscapes-preds/hrnet_w48/` [configs/data/cityscapes.yaml:11]().

Similarly, to change the `threshold` for the `selector` in the `model` config group:
```bash
python scripts/train.py model.selector.threshold=0.7
```
This would override the `threshold` value for the `EntropySelector` [configs/model/default.yaml:5-6]().

You can override multiple values simultaneously:
```bash
python scripts/train.py data.baseline=segformer_b5 model.selector.threshold=0.8 data.loaders.train.batch_size=8
```
This flexibility makes it easy to manage and test various configurations for experiments.

### Diagram: CLI Overrides
```mermaid
graph TD
    A[User Command Line] --> B["python scripts/train.py data.baseline=hrnet_w48 model.selector.threshold=0.7"];

    B --> C{Hydra Parser};

    C --> D1[Set data.baseline = "hrnet_w48"];
    C --> D2[Set model.selector.threshold = 0.7];

    D1 --> E1[Update 'data' config group];
    D2 --> E2[Update 'model' config group];

    E1 & E2 --> F[Final Composed Configuration];

    F --> G[Application Logic (e.g., instantiate DataLoader, SparseRefiner)];
```
Sources:
[configs/data/cityscapes.yaml:1]()
[configs/data/cityscapes.yaml:11]()
[configs/model/default.yaml:5-6]()

---

# Page: Experiment Configs per Baseline

# Experiment Configs per Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/cityscapes_hrnet48.yaml](configs/experiment/cityscapes_hrnet48.yaml)
- [configs/experiment/cityscapes_mask2former_swinl.yaml](configs/experiment/cityscapes_mask2former_swinl.yaml)
- [configs/experiment/cityscapes_mask2former_swint.yaml](configs/experiment/cityscapes_mask2former_swint.yaml)
- [configs/experiment/cityscapes_segformer_b5.yaml](configs/experiment/cityscapes_segformer_b5.yaml)
- [configs/experiment/cityscapes_segnextl.yaml](configs/experiment/cityscapes_segnextl.yaml)

</details>



This page details the experiment configuration files used for various segmentation baselines within the SparseRefine project. These configurations define the specific `baseline` model to be refined, the `selector`'s `threshold` for sparse refinement, and other training parameters like `max_epochs`, `lr`, and `weight_decay`. Each configuration file is designed to be composed with other Hydra configurations to form a complete training setup.

## Baseline Experiment Configurations

The `configs/experiment/` directory contains YAML files, each corresponding to a specific baseline segmentation model. These files leverage Hydra's composition capabilities to override default settings for data, model, optimizer, and scheduler.

Each experiment configuration typically includes:
*   **`defaults`**: A list of overrides specifying the base configurations for `data`, `model`, `optimizer`, and `scheduler`.
*   **`data.baseline`**: The identifier for the pre-trained segmentation model whose low-resolution logits will be refined. This string typically corresponds to a directory or naming convention used for storing the baseline predictions.
*   **`model.selector.threshold`**: A crucial parameter for the sparse refinement process. This value determines the confidence threshold used by the `selector` to identify pixels that require high-resolution refinement. A lower threshold means more pixels are selected for refinement.
*   **`trainer.max_epochs`**: The maximum number of training epochs for the SparseRefiner.
*   **`optimizer.lr`**: The learning rate for the optimizer.
*   **`optimizer.weight_decay`**: The weight decay applied to the optimizer.

The following subsections detail the specific configurations for each baseline.

### HRNet-W48

The configuration for refining logits from the HRNet-W48 baseline model.

```yaml
# @package _global_

defaults:
  - override /data: cityscapes
  - override /model: default
  - override /optimizer: adamw
  - override /scheduler: cosine

data:
  baseline: fcn-hr48-4xb2-512x1024-80k

model:
  selector:
    threshold: 0.3

trainer:
  max_epochs: 500

optimizer:
  lr: 3.0e-4
  weight_decay: 0.05
```
The `data.baseline` is set to `fcn-hr48-4xb2-512x1024-80k` [configs/experiment/cityscapes_hrnet48.yaml:10-10] and the `model.selector.threshold` is `0.3` [configs/experiment/cityscapes_hrnet48.yaml:13-13].

Sources:
*   [configs/experiment/cityscapes_hrnet48.yaml:1-21]()

### SegFormer-B5

The configuration for refining logits from the SegFormer-B5 baseline model.

```yaml
# @package _global_

defaults:
  - override /data: cityscapes
  - override /model: default
  - override /optimizer: adamw
  - override /scheduler: cosine

data:
  baseline: segformer_mit-b5_8xb1-160k_cityscapes-512x1024

model:
  selector:
    threshold: 0.1

trainer:
  max_epochs: 500

optimizer:
  lr: 3.0e-4
  weight_decay: 0.05
```
The `data.baseline` is `segformer_mit-b5_8xb1-160k_cityscapes-512x1024` [configs/experiment/cityscapes_segformer_b5.yaml:10-10] and the `model.selector.threshold` is `0.1` [configs/experiment/cityscapes_segformer_b5.yaml:13-13].

Sources:
*   [configs/experiment/cityscapes_segformer_b5.yaml:1-21]()

### Mask2Former-T (Swin-T)

The configuration for refining logits from the Mask2Former with Swin-T backbone baseline model.

```yaml
# @package _global_

defaults:
  - override /data: cityscapes
  - override /model: default
  - override /optimizer: adamw
  - override /scheduler: cosine

data:
  baseline: mask2former-swint-8xb2-512x1024-90k

model:
  selector:
    threshold: 0.05

trainer:
  max_epochs: 500

optimizer:
  lr: 3.0e-4
  weight_decay: 0.05
```
The `data.baseline` is `mask2former-swint-8xb2-512x1024-90k` [configs/experiment/cityscapes_mask2former_swint.yaml:10-10] and the `model.selector.threshold` is `0.05` [configs/experiment/cityscapes_mask2former_swint.yaml:13-13].

Sources:
*   [configs/experiment/cityscapes_mask2former_swint.yaml:1-21]()

### Mask2Former-L (Swin-L)

The configuration for refining logits from the Mask2Former with Swin-L backbone baseline model.

```yaml
# @package _global_

defaults:
  - override /data: cityscapes
  - override /model: default
  - override /optimizer: adamw
  - override /scheduler: cosine

data:
  baseline: mask2former-swinl-8xb2-512x1024-90k

model:
  selector:
    threshold: 0.005

trainer:
  max_epochs: 500

optimizer:
  lr: 3.0e-4
  weight_decay: 0.05
```
The `data.baseline` is `mask2former-swinl-8xb2-512x1024-90k` [configs/experiment/cityscapes_mask2former_swinl.yaml:10-10] and the `model.selector.threshold` is `0.005` [configs/experiment/cityscapes_mask2former_swinl.yaml:13-13]. Notice the significantly lower threshold compared to Swin-T, indicating that the Swin-L model might produce more confident predictions, requiring refinement only for very uncertain pixels.

Sources:
*   [configs/experiment/cityscapes_mask2former_swinl.yaml:1-21]()

### SegNeXt-L

The configuration for refining logits from the SegNeXt-L baseline model.

```yaml
# @package _global_

defaults:
  - override /data: cityscapes
  - override /model: default
  - override /optimizer: adamw
  - override /scheduler: cosine

data:
  baseline: segnext_mscan-l_8xb2-adamw-160k_cityscapes-640x1280

model:
  selector:
    threshold: 0.1

trainer:
  max_epochs: 500

optimizer:
  lr: 3.0e-4
  weight_decay: 0.05
```
The `data.baseline` is `segnext_mscan-l_8xb2-adamw-160k_cityscapes-640x1280` [configs/experiment/cityscapes_segnextl.yaml:10-10] and the `model.selector.threshold` is `0.1` [configs/experiment/cityscapes_segnextl.yaml:13-13].

Sources:
*   [configs/experiment/cityscapes_segnextl.yaml:1-21]()

## Configuration Flow

The following diagram illustrates how these experiment configurations fit into the overall Hydra configuration system.

```mermaid
graph TD
    A[CLI Command] --> B{Hydra Config Composer};
    B --> C[defaults: list];
    C --> D[configs/experiment/cityscapes_hrnet48.yaml];
    C --> E[configs/experiment/cityscapes_mask2former_swint.yaml];
    C --> F[configs/experiment/cityscapes_mask2former_swinl.yaml];
    C --> G[configs/experiment/cityscapes_segformer_b5.yaml];
    C --> H[configs/experiment/cityscapes_segnextl.yaml];
    D -- "override /data: cityscapes" --> I[data.yaml];
    D -- "override /model: default" --> J[model/default.yaml];
    D -- "override /optimizer: adamw" --> K[optimizer/adamw.yaml];
    D -- "override /scheduler: cosine" --> L[scheduler/cosine.yaml];
    D -- "data.baseline: fcn-hr48-..." --> M[Final Config];
    D -- "model.selector.threshold: 0.3" --> M;
    D -- "trainer.max_epochs: 500" --> M;
    D -- "optimizer.lr: 3.0e-4" --> M;
    D -- "optimizer.weight_decay: 0.05" --> M;
    E -- "data.baseline: mask2former-swint-..." --> M;
    F -- "data.baseline: mask2former-swinl-..." --> M;
    G -- "data.baseline: segformer_mit-b5_..." --> M;
    H -- "data.baseline: segnext_mscan-l_..." --> M;
    I --> M;
    J --> M;
    K --> M;
    L --> M;

    subgraph Experiment Configs
        D; E; F; G; H;
    end

    subgraph Base Configs
        I; J; K; L;
    end
```
**Diagram: Hydra Configuration Composition**

This diagram shows how a specific experiment configuration, such as `cityscapes_hrnet48.yaml`, is composed with other base configurations (`data.yaml`, `model/default.yaml`, etc.) via Hydra's `defaults` list and `override` directives to form the final configuration used for training. The `data.baseline` and `model.selector.threshold` are key parameters defined in these experiment-specific files.

Sources:
*   [configs/experiment/cityscapes_hrnet48.yaml:3-7]()
*   [configs/experiment/cityscapes_mask2former_swinl.yaml:3-7]()
*   [configs/experiment/cityscapes_mask2former_swint.yaml:3-7]()
*   [configs/experiment/cityscapes_segformer_b5.yaml:3-7]()
*   [configs/experiment/cityscapes_segnextl.yaml:3-7]()

## Key Parameters and Their Roles

The following table summarizes the key parameters found in these experiment configurations and their significance.

| Parameter | Description | Example Value | File Example |
| :-------- | :---------- | :------------ | :----------- |
| `data.baseline` | Identifier for the pre-trained segmentation model whose low-resolution logits are used as input for refinement. This string is used to locate the corresponding prediction files. | `fcn-hr48-4xb2-512x1024-80k` | [configs/experiment/cityscapes_hrnet48.yaml:10-10]() |
| `model.selector.threshold` | The confidence threshold for the `selector` module. Pixels with prediction confidence below this threshold are typically selected for high-resolution refinement. | `0.3` (HRNet-W48) | [configs/experiment/cityscapes_hrnet48.yaml:13-13]() |
| | | `0.005` (Mask2Former-L) | [configs/experiment/cityscapes_mask2former_swinl.yaml:13-13]() |
| `trainer.max_epochs` | The maximum number of training epochs for the SparseRefiner. | `500` | [configs/experiment/cityscapes_hrnet48.yaml:16-16]() |
| `optimizer.lr` | The initial learning rate for the AdamW optimizer. | `3.0e-4` | [configs/experiment/cityscapes_hrnet48.yaml:19-19]() |
| `optimizer.weight_decay` | The weight decay regularization parameter for the optimizer. | `0.05` | [configs/experiment/cityscapes_hrnet48.yaml:20-20]() |

Sources:
*   [configs/experiment/cityscapes_hrnet48.yaml:10-21]()
*   [configs/experiment/cityscapes_mask2former_swinl.yaml:10-21]()
*   [configs/experiment/cityscapes_mask2former_swint.yaml:10-21]()
*   [configs/experiment/cityscapes_segformer_b5.yaml:10-21]()
*   [configs/experiment/cityscapes_segnextl.yaml:10-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/metrics/miou.yaml](configs/metrics/miou.yaml)
- [sparserefine/models/backbones/wrapper/wrapper.py](sparserefine/models/backbones/wrapper/wrapper.py)
- [sparserefine/models/refiner.py](sparserefine/models/refiner.py)

</details>



This page provides definitions for key terms and concepts used within the SparseRefine codebase, along with pointers to their implementations. It aims to clarify the terminology and architecture for developers working with the system.

## SparseRefiner

The central model in the SparseRefine framework, implemented as the `SparseRefiner` class [sparserefine/models/refiner.py:8-48](). It orchestrates the entire refinement process by chaining together the `selector`, `featurizer`, `backbone`, `classifier`, and `ensembler` components.

```mermaid
graph TD
    A[inputs: Dict[str, Any]] --> B{selector};
    B --> C{featurizer};
    C --> D{backbone};
    D --> E{classifier};
    E --> F{ensembler};
    F --> G[outputs: Dict[str, Any]];

    subgraph SparseRefiner [sparserefine/models/refiner.py]
        B -- "mask = selector(inputs)" --> C;
        C -- "x = featurizer(inputs, mask)" --> D;
        D -- "x = backbone(x).F" --> E;
        E -- "yo = classifier(x)" --> F;
        F -- "ye = ensembler(yi, yo)" --> G;
    end
```
**Diagram: SparseRefiner Data Flow**
Sources: [sparserefine/models/refiner.py:8-48]()

## Selector

A component responsible for identifying which pixels from the low-resolution input logits require refinement. It generates a `mask` indicating the sparse set of pixels to be processed by the high-resolution branch. Examples include entropy-based or learnable selection mechanisms. The `selector` is the first step in the `SparseRefiner`'s forward pass [sparserefine/models/refiner.py:25]().

Sources: [sparserefine/models/refiner.py:25]()

## Featurizer

This component takes the input data and the `mask` generated by the `selector` to construct a `SparseTensor` suitable for the sparse backbone. It extracts relevant features (e.g., RGB, XY coordinates, probabilities) for the selected sparse pixels. The `featurizer` is called after the `selector` in the `SparseRefiner`'s forward pass [sparserefine/models/refiner.py:26]().

Sources: [sparserefine/models/refiner.py:26]()

## Ensembler

The final component in the `SparseRefiner` pipeline. Its role is to combine the initial low-resolution logits (`yi`) with the refined high-resolution logits (`yo`) to produce the final ensemble logits (`ye`). This can involve various strategies like gated or entropy-based ensembling. The `ensembler` is called at the end of the `SparseRefiner`'s forward pass [sparserefine/models/refiner.py:32]().

Sources: [sparserefine/models/refiner.py:32]()

## Logits/i|o|e

These terms refer to different stages of the segmentation logits within the SparseRefine pipeline:
*   **logits/i**: Represents the *input* low-resolution logits. These are the initial predictions from the baseline model. In the `SparseRefiner`, `yi` refers to the input logits at the masked locations [sparserefine/models/refiner.py:31]().
*   **logits/o**: Represents the *output* (refined) logits from the sparse high-resolution branch (backbone + classifier). In the `SparseRefiner`, `yo` refers to these refined logits [sparserefine/models/refiner.py:28-29]().
*   **logits/e**: Represents the *ensemble* logits, which are the final combined predictions from the `ensembler`. In the `SparseRefiner`, `ye` refers to these ensemble logits [sparserefine/models/refiner.py:32]().

These are stored in the `outputs` dictionary with keys like `"logits/i/mask"`, `"logits/o/mask"`, `"logits/e/mask"`, and their corresponding `"/full"` versions [sparserefine/models/refiner.py:35-37]().

Sources: [sparserefine/models/refiner.py:28-37]()

## Mask vs Full

These suffixes are used in output keys to distinguish between logits or labels corresponding to the sparse mask and the full image:
*   **/mask**: Indicates that the data (logits or labels) corresponds only to the pixels selected by the `selector` (i.e., the sparse mask). For example, `"logits/i/mask"` [sparserefine/models/refiner.py:35]() contains the input logits only for the refined pixels.
*   **/full**: Indicates that the data (logits or labels) covers the entire image resolution. For example, `"logits/e/full"` [sparserefine/models/refiner.py:42]() contains the final ensemble logits for all pixels in the original image. The full versions are constructed by placing the masked logits back into a full-sized tensor [sparserefine/models/refiner.py:39-42]().

Sources: [sparserefine/models/refiner.py:35-42](), [configs/metrics/miou.yaml:1-41]()

## Ignore_index

A special integer value used in segmentation tasks to denote pixels that should be ignored during loss calculation and metric evaluation. These pixels typically correspond to unknown or unannotated regions in the ground truth. The `ignore_index` is often configured in the data module and passed to loss functions and metrics [configs/metrics/miou.yaml:6]().

Sources: [configs/metrics/miou.yaml:6]()

## Baseline

Refers to the pre-trained dense low-resolution semantic segmentation model whose predictions (logits) are used as input to SparseRefine. SparseRefine aims to enhance these baseline predictions. Examples of baselines include HRNet-W48, SegFormer-B5, Mask2Former-T/L, and SegNeXt-L, as mentioned in the `README.md` [README.md:6](). The low-resolution logits from these baselines are stored in `dataset/cityscapes-preds` [README.md:31]().

Sources: [README.md:6, 31]()

## Prediction_dir

The directory where the low-resolution logits from baseline models are stored. As per the `README.md`, this is typically `dataset/cityscapes-preds` [README.md:26](). The structure within this directory organizes predictions by model name [README.md:31-36]().

Sources: [README.md:26, 31-36]()

## SparseTensor

A data structure used to efficiently represent sparse data, particularly in the context of sparse convolutions. It stores only the non-zero elements and their coordinates, significantly reducing memory and computation for sparse inputs. In SparseRefine, the `featurizer` constructs a `SparseTensor` from the masked input features, which is then processed by the sparse `backbone`. The `torchsparse` library is used for this purpose [README.md:17]().

Sources: [README.md:17]()

## nPlanes/reps

These terms are commonly used in the context of U-Net architectures, particularly when defining the number of feature channels (`nPlanes`) and the number of repetitions (`reps`) of a block at each resolution level.
*   **nPlanes**: Specifies the number of output channels for convolutional layers at a particular stage of the network.
*   **reps**: Defines how many times a basic block (e.g., a residual block) is repeated at a given resolution level within the U-Net.

## Wrapper backend

The `Wrapper` class [sparserefine/models/backbones/wrapper/wrapper.py:4-40]() provides an abstraction layer for sparse operations, allowing the codebase to switch between different sparse backends like `torchsparse` or `spconv`. It encapsulates common operations such as `conv3d`, `batchnorm`, `relu`, and `cat`, ensuring that the rest of the model code remains agnostic to the underlying sparse implementation. The `backend` parameter in the constructor determines which sparse library is used [sparserefine/models/backbones/wrapper/wrapper.py:5]().

```mermaid
classDiagram
    class Wrapper {
        +__init__(backend: str)
        +conv3d(...)
        +bn(...)
        +relu(...)
        +cat(...)
        +sequential(...)
        -backend: str
    }
    Wrapper --|> "torch.nn.Module" : (implicitly via functional calls)
```
**Diagram: Wrapper Class Structure**
Sources: [sparserefine/models/backbones/wrapper/wrapper.py:4-40]()

## LossCollection

A utility class (not explicitly shown in provided files but implied by common patterns in PyTorch Lightning projects) that aggregates multiple loss functions. It allows for defining a dictionary of losses, each with its own weight, and then computing a combined loss. This is useful for multi-task learning or when different aspects of the prediction need to be penalized. It typically takes `output_key` and `target_key` arguments to specify which parts of the model output and ground truth should be used for each loss.

## MetricCollection

Similar to `LossCollection`, `MetricCollection` (e.g., `configs/metrics/miou.yaml` implies its usage) is a utility that groups multiple metrics together. It allows for tracking various performance indicators (e.g., mIoU, accuracy) simultaneously during training and validation. Each metric can be configured with specific `output_key`, `target_key`, `num_classes`, and `ignore_index` [configs/metrics/miou.yaml:3-6]().

Sources: [configs/metrics/miou.yaml:1-41]()

## instantiate_*

A common pattern in Hydra-based projects for dynamically creating objects from configuration. Functions like `instantiate_model`, `instantiate_loss`, `instantiate_metric`, etc., take a configuration dictionary (often containing a `_target_` key) and use it to create an instance of the specified class.

## Hydra _target_

In Hydra configuration files, the `_target_` key is a special directive that tells Hydra to instantiate an object from a Python class or function. The value associated with `_target_` is the fully qualified path to the class or function (e.g., `sparserefine.metrics.JaccardIndex` [configs/metrics/miou.yaml:2]()). This mechanism enables flexible and declarative configuration of components without writing explicit instantiation code.

Sources: [configs/metrics/miou.yaml:2]()