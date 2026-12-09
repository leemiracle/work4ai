# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the model-soups repository, which implements the research paper "Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time." The repository demonstrates techniques for combining multiple fine-tuned models by averaging their weights to achieve better performance than individual models without increasing inference costs.

This overview covers the core concepts, system architecture, and main workflow. For detailed implementation of specific components, see [Core Pipeline](#2), [Model Combination Techniques](#3), [Dataset Management](#4), and [Utility Functions](#5).

## What are Model Soups?

Model soups refer to the technique of averaging the weights of multiple fine-tuned models trained on the same task but with different hyperparameters or random seeds. This simple approach can improve accuracy and robustness compared to selecting the single best model, while maintaining the same inference cost as an individual model.

The repository implements and compares several model combination strategies:

| Strategy | Description | Key Benefit |
|----------|-------------|-------------|
| **Uniform Soup** | Equal-weight averaging of all models | Simple baseline approach |
| **Greedy Soup** | Performance-driven model selection | Better accuracy through selective inclusion |
| **Learned by Layer** | Optimized alpha/beta weight combinations | Advanced parameter-specific combination |
| **WiSE-FT** | Zero-shot and fine-tuned model interpolation | Balances robustness and accuracy |

## System Architecture

The following diagram shows the core system components and their relationships, using actual code entities from the repository:

```mermaid
graph TB
    subgraph "Main Pipeline - main.py"
        main_py["main.py"]
        download_models["--download-models"]
        eval_individual["--eval-individual-models"] 
        uniform_soup["--uniform-soup"]
        greedy_soup["--greedy-soup"]
        plot_flag["--plot"]
    end
    
    subgraph "Model Management"
        model_location["--model-location"]
        github_models["72 pre-trained models from GitHub"]
        model_files["*.pt model files"]
    end
    
    subgraph "Dataset Infrastructure" 
        data_location["--data-location"]
        datasets_md["datasets.md"]
        dataset_classes["Dataset classes in src/"]
        imagenet_variants["ImageNet/ImageNetV2/ImageNetR/etc"]
        objectnet["ObjectNet"]
    end
    
    subgraph "Evaluation System"
        utils_py["utils.py"]
        ModelWrapper["ModelWrapper class"]
        test_model_on_dataset["test_model_on_dataset()"]
        individual_results["individual_model_results.jsonl"]
        uniform_results["uniform_soup_results.jsonl"]
        greedy_results["greedy_soup_results.jsonl"]
    end
    
    subgraph "Alternative Approaches"
        learned_bylayer["learned_bylayer.py"]
        wise_ft_example["wise-ft-example.py"]
        zeroshot_py["zeroshot.py"]
        finetune_py["finetune.py"]
    end
    
    subgraph "Output"
        figure_png["figure.png"]
        result_files["*.jsonl result files"]
    end
    
    main_py --> download_models
    main_py --> eval_individual
    main_py --> uniform_soup
    main_py --> greedy_soup
    main_py --> plot_flag
    
    download_models --> model_location
    model_location --> github_models
    github_models --> model_files
    
    eval_individual --> data_location
    data_location --> datasets_md
    datasets_md --> dataset_classes
    dataset_classes --> imagenet_variants
    dataset_classes --> objectnet
    
    eval_individual --> utils_py
    utils_py --> ModelWrapper
    ModelWrapper --> test_model_on_dataset
    test_model_on_dataset --> individual_results
    
    uniform_soup --> uniform_results
    greedy_soup --> greedy_results
    
    plot_flag --> figure_png
    individual_results --> figure_png
    uniform_results --> figure_png
    greedy_results --> figure_png
```

Sources: [README.md:1-124](), [main.py](), [utils.py](), [datasets.md]()

## Core Pipeline Workflow

The main execution flow follows a five-step process orchestrated through `main.py`:

```mermaid
flowchart TD
    start["Start: python main.py"]
    
    subgraph "Step 1: Model Acquisition"
        download["download_models()"]
        github_dl["Download 72 models from GitHub"]
        store_models["Store to --model-location"]
    end
    
    subgraph "Step 2: Individual Evaluation"
        eval_indiv["eval_individual_models()"]
        load_datasets["Load datasets from --data-location"]
        test_each["test_model_on_dataset() for each model"]
        save_individual["Save individual_model_results.jsonl"]
    end
    
    subgraph "Step 3: Uniform Soup Creation"
        uniform["uniform_soup()"]
        avg_weights["Average all model weights equally"]
        test_uniform["Evaluate uniform soup"]
        save_uniform["Save uniform_soup_results.jsonl"]
    end
    
    subgraph "Step 4: Greedy Soup Creation"
        greedy["greedy_soup()"]
        select_models["Greedily select models based on validation performance"]
        avg_selected["Average selected model weights"]
        test_greedy["Evaluate greedy soup"]
        save_greedy["Save greedy_soup_results.jsonl"]
    end
    
    subgraph "Step 5: Visualization"
        plot["plot()"]
        load_results["Load all *.jsonl files"]
        generate_plot["Generate comparison plot"]
        save_figure["Save figure.png"]
    end
    
    start --> download
    download --> github_dl
    github_dl --> store_models
    store_models --> eval_indiv
    
    eval_indiv --> load_datasets
    load_datasets --> test_each
    test_each --> save_individual
    save_individual --> uniform
    
    uniform --> avg_weights
    avg_weights --> test_uniform
    test_uniform --> save_uniform
    save_uniform --> greedy
    
    greedy --> select_models
    select_models --> avg_selected
    avg_selected --> test_greedy
    test_greedy --> save_greedy
    save_greedy --> plot
    
    plot --> load_results
    load_results --> generate_plot
    generate_plot --> save_figure
```

Sources: [README.md:13-76](), [main.py]()

## Key Components

The repository is organized into several key functional areas:

### Core Execution Engine
- **`main.py`**: Primary orchestrator with command-line interface for the complete pipeline
- **`utils.py`**: Core utilities including `ModelWrapper` class and `test_model_on_dataset()` function
- **Result files**: `individual_model_results.jsonl`, `uniform_soup_results.jsonl`, `greedy_soup_results.jsonl`

### Model Combination Techniques
- **Uniform/Greedy Soups**: Implemented in `main.py` with different averaging strategies
- **Learned by Layer**: Advanced optimization in `learned_bylayer.py` 
- **WiSE-FT**: Weight-space ensembling in `wise-ft-example.py`

### Dataset Infrastructure
- **Dataset acquisition**: Manual instructions in `datasets.md`
- **Dataset classes**: Multiple ImageNet variants and ObjectNet implementations
- **Template system**: Text templates for CLIP model prompts

### Minimal Examples
- **`zeroshot.py`**: Zero-shot classification demonstration
- **`finetune.py`**: Basic fine-tuning example

## Repository Structure

The codebase follows a research-oriented structure optimized for reproducibility:

```mermaid
graph LR
    subgraph "Entry Points"
        main["main.py - Main pipeline"]
        examples["zeroshot.py, finetune.py - Examples"]
        alternatives["learned_bylayer.py, wise-ft-example.py - Alternative methods"]
    end
    
    subgraph "Core Infrastructure"
        utils["utils.py - ModelWrapper, evaluation"]
        src_dir["src/ - Dataset classes"] 
        templates["templates/ - CLIP prompts"]
    end
    
    subgraph "Configuration"
        environment["environment.yml - Dependencies"]
        datasets_doc["datasets.md - Data setup"]
        hyperparams["hyperparameters/ - Model configs"]
    end
    
    subgraph "Results"
        jsonl_files["*.jsonl - Evaluation results"]
        figure["figure.png - Visualization"]
        precomputed["Pre-computed results included"]
    end
    
    main --> utils
    main --> src_dir
    examples --> utils
    alternatives --> utils
    alternatives --> src_dir
    
    utils --> templates
    environment --> main
    datasets_doc --> src_dir
    hyperparams --> main
    
    main --> jsonl_files
    main --> figure
```

Sources: [README.md:1-124](), repository structure

## Getting Started

The repository provides multiple entry points depending on your needs:

1. **Quick visualization**: Run `python main.py --plot` to generate the paper's main figure using pre-computed results
2. **Full reproduction**: Follow the five-step pipeline described in [Core Pipeline](#2)
3. **Minimal examples**: Start with `python zeroshot.py` or `python finetune.py` for basic CLIP usage
4. **Alternative techniques**: Explore `python wise-ft-example.py --download-models` for WiSE-FT

For complete setup instructions, see [Environment Setup](#7.1) and [Dataset Acquisition](#4.1).

Sources: [README.md:13-82]()

---

# Page: Core Pipeline

# Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document covers the main execution pipeline orchestrated through `main.py`, which provides a unified command-line interface for the complete model soups workflow. The pipeline consists of five sequential steps: model downloading, individual model evaluation, uniform soup creation, greedy soup creation, and results visualization. For detailed information about model combination techniques, see [Model Combination Techniques](#3). For dataset management specifics, see [Dataset Management](#4).

## Command-Line Interface

The core pipeline is controlled through `main.py` with a comprehensive argument parser that supports both individual step execution and complete workflow runs.

### Primary Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--data-location` | string | `~/data` | Root directory for datasets |
| `--model-location` | string | `~/ssd/checkpoints/soups` | Directory for model storage |
| `--batch-size` | integer | 256 | Batch size for evaluation |
| `--workers` | integer | 8 | Number of data loading workers |

### Pipeline Control Flags

| Flag | Purpose | Output File |
|------|---------|-------------|
| `--download-models` | Download 72 pre-trained models | Model files in `--model-location` |
| `--eval-individual-models` | Evaluate each model individually | `individual_model_results.jsonl` |
| `--uniform-soup` | Create uniform average soup | `uniform_soup_results.jsonl` |
| `--greedy-soup` | Create performance-driven soup | `greedy_soup_results.jsonl` |
| `--plot` | Generate visualization | `figure.png` |

Sources: [main.py:17-56]()

## Pipeline Workflow

The core pipeline follows a strict sequential workflow where each step depends on previous steps' outputs or pre-computed results.

```mermaid
flowchart TD
    Start["main.py execution"]
    ParseArgs["parse_arguments()"]
    
    Step1["--download-models"]
    DownloadLoop["Download loop: i=0 to NUM_MODELS-1"]
    WgetDownload["wget.download() from GitHub releases"]
    
    Step2["--eval-individual-models"]
    LoadClip["clip.load('ViT-B/32')"]
    EvalLoop["Evaluation loop: j=0 to NUM_MODELS-1"]
    LoadState["torch.load(model_path)"]
    GetModel["get_model_from_sd()"]
    TestDatasets["Test on 7 datasets"]
    WriteIndiv["Write to individual_model_results.jsonl"]
    
    Step3["--uniform-soup"]
    UniformLoop["Model averaging loop"]
    CreateSoup["Weighted average: v * (1./NUM_MODELS)"]
    TestUniform["Test uniform soup on datasets"]
    WriteUniform["Write to uniform_soup_results.jsonl"]
    
    Step4["--greedy-soup"]
    ReadResults["pd.read_json(individual_model_results.jsonl)"]
    SortModels["Sort by ImageNet2p validation accuracy"]
    GreedyLoop["Greedy selection loop"]
    TestPotential["Test potential soup on ImageNet2p"]
    AddIfBetter["Add model if accuracy improves"]
    TestGreedy["Test final greedy soup"]
    WriteGreedy["Write to greedy_soup_results.jsonl"]
    
    Step5["--plot"]
    ReadAllResults["Read all three .jsonl files"]
    CalcOOD["Calculate OOD metric: avg of 5 datasets"]
    CreatePlot["plt.scatter() with different markers"]
    SaveFig["plt.savefig('figure.png')"]
    
    Start --> ParseArgs
    ParseArgs --> Step1
    Step1 --> DownloadLoop
    DownloadLoop --> WgetDownload
    
    ParseArgs --> Step2
    Step2 --> LoadClip
    LoadClip --> EvalLoop
    EvalLoop --> LoadState
    LoadState --> GetModel
    GetModel --> TestDatasets
    TestDatasets --> WriteIndiv
    
    ParseArgs --> Step3
    Step3 --> UniformLoop
    UniformLoop --> CreateSoup
    CreateSoup --> TestUniform
    TestUniform --> WriteUniform
    
    ParseArgs --> Step4
    Step4 --> ReadResults
    ReadResults --> SortModels
    SortModels --> GreedyLoop
    GreedyLoop --> TestPotential
    TestPotential --> AddIfBetter
    AddIfBetter --> TestGreedy
    TestGreedy --> WriteGreedy
    
    ParseArgs --> Step5
    Step5 --> ReadAllResults
    ReadAllResults --> CalcOOD
    CalcOOD --> CreatePlot
    CreatePlot --> SaveFig
```

Sources: [main.py:60-262](), [README.md:13-76]()

## Pipeline Constants and Configuration

The pipeline operates with several key constants defined at the module level:

```python
NUM_MODELS = 72
INDIVIDUAL_MODEL_RESULTS_FILE = 'individual_model_results.jsonl'
UNIFORM_SOUP_RESULTS_FILE = 'uniform_soup_results.jsonl'
GREEDY_SOUP_RESULTS_FILE = 'greedy_soup_results.jsonl'
```

The system uses ViT-B/32 as the base CLIP model architecture and evaluates across seven datasets: `ImageNet2p`, `ImageNet`, `ImageNetV2`, `ImageNetSketch`, `ImageNetR`, `ObjectNet`, and `ImageNetA`.

Sources: [main.py:62-65](), [main.py:82](), [main.py:96]()

## Execution Modes

### Complete Pipeline Execution
```bash
python main.py --download-models --eval-individual-models --uniform-soup --greedy-soup --plot --data-location ~/data --model-location ~/models
```

### Selective Step Execution
Each step can be executed independently, allowing for flexible workflow management:
- Steps can be skipped if pre-computed results exist
- File regeneration occurs when steps are re-run
- Dependencies are enforced (e.g., model evaluation requires downloaded models)

### Result File Management
The pipeline implements automatic file cleanup and regeneration:

```mermaid
graph LR
    CheckExists["os.path.exists(results_file)"]
    RemoveFile["os.remove(results_file)"]
    ExecuteStep["Execute pipeline step"]
    WriteResults["Write new results"]
    
    CheckExists -->|"File exists"| RemoveFile
    CheckExists -->|"File missing"| ExecuteStep
    RemoveFile --> ExecuteStep
    ExecuteStep --> WriteResults
```

This pattern ensures clean results when re-running pipeline steps while preserving the ability to skip steps entirely by using pre-computed results.

Sources: [main.py:85-86](), [main.py:110-111](), [main.py:143-144](), [README.md:17-22]()

## Data Flow Between Pipeline Steps

The pipeline creates a directed flow of data through JSON Lines files and model checkpoint files:

```mermaid
flowchart LR
    subgraph Input["Input Sources"]
        GithubModels["GitHub Releases<br/>model_0.pt to model_71.pt"]
        Datasets["Dataset Files<br/>--data-location"]
    end
    
    subgraph Processing["Processing Steps"]
        Download["Model Download<br/>main.py:68-76"]
        IndivEval["Individual Evaluation<br/>main.py:84-106"] 
        UniformSoup["Uniform Soup<br/>main.py:109-138"]
        GreedySoup["Greedy Soup<br/>main.py:142-198"]
        Plotting["Result Plotting<br/>main.py:201-262"]
    end
    
    subgraph Output["Output Artifacts"]
        ModelFiles["model_0.pt to model_71.pt<br/>in --model-location"]
        IndivResults["individual_model_results.jsonl<br/>72 model evaluations"]
        UniformResults["uniform_soup_results.jsonl<br/>1 soup evaluation"]
        GreedyResults["greedy_soup_results.jsonl<br/>1 soup evaluation"]
        FigurePng["figure.png<br/>Performance visualization"]
    end
    
    GithubModels --> Download
    Download --> ModelFiles
    
    ModelFiles --> IndivEval
    Datasets --> IndivEval
    IndivEval --> IndivResults
    
    ModelFiles --> UniformSoup
    Datasets --> UniformSoup
    UniformSoup --> UniformResults
    
    ModelFiles --> GreedySoup
    Datasets --> GreedySoup
    IndivResults --> GreedySoup
    GreedySoup --> GreedyResults
    
    IndivResults --> Plotting
    UniformResults --> Plotting
    GreedyResults --> Plotting
    Plotting --> FigurePng
```

Sources: [main.py:78](), [main.py:96-102](), [main.py:128-134](), [main.py:148](), [main.py:202-213]()

## Error Handling and Validation

The pipeline includes basic validation mechanisms:

- **Model file existence**: `assert os.path.exists(model_path)` before loading [main.py:88](), [main.py:118]()
- **Directory creation**: Automatic creation of model storage directory if missing [main.py:69-70]()
- **Sequential dependencies**: Proper ordering ensures required files exist before dependent steps

The pipeline assumes successful completion of previous steps and relies on the pre-computed results files for optional execution paths, making it robust for incremental experimentation.

Sources: [main.py:88](), [main.py:118](), [main.py:69-70]()

---

# Page: Model Download and Management

# Model Download and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hparam_info.json](hparam_info.json)
- [main.py](main.py)

</details>



This document covers the automated download, storage, and organization of the 72 pre-trained CLIP models used in the model soups experiments. It explains how models are retrieved from GitHub releases, stored locally, and accessed by evaluation and soup creation processes.

For information about evaluating individual models after download, see [Individual Model Evaluation](#2.2). For details about hyperparameter configurations associated with each model, see [Hyperparameter Configuration](#7.2).

## Purpose and Scope

The model download and management system handles the acquisition and organization of 72 fine-tuned CLIP ViT-B/32 models that serve as ingredients for creating model soups. This includes downloading models from remote storage, organizing them in local directories, and providing standardized access patterns for downstream evaluation and combination processes.

## Download Process

### Command-Line Interface

The model download process is triggered using the `--download-models` flag in the main pipeline:

```bash
python main.py --download-models --model-location ~/ssd/checkpoints/soups
```

The download process is controlled by the `args.download_models` boolean flag and uses the `args.model_location` parameter to specify the target directory.

**Download Flow Diagram**

```mermaid
flowchart TD
    CLI["--download-models flag"] --> CheckDir["Check model_location directory"]
    CheckDir --> CreateDir["Create directory if not exists"]
    CreateDir --> DownloadLoop["Download loop: i = 0 to 71"]
    
    DownloadLoop --> URL["Construct URL:<br/>github.com/.../model_{i}.pt"]
    URL --> Wget["wget.download()"]
    Wget --> SaveFile["Save to model_location/model_{i}.pt"]
    SaveFile --> NextModel["i++"]
    NextModel --> DownloadLoop
    
    NextModel --> Complete["72 models downloaded"]
```

Sources: [main.py:68-76]()

### Download Implementation

The download process iterates through model indices 0 to 71, constructing URLs for each model and using the `wget` library to retrieve files:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `NUM_MODELS` | Set to 72 | Total number of models to download |
| URL pattern | `https://github.com/mlfoundations/model-soups/releases/download/v0.0.2/model_{i}.pt` | GitHub releases endpoint |
| Download method | `wget.download()` | HTTP file retrieval |
| Progress tracking | `print(f'Downloading model {i} of {NUM_MODELS - 1}')` | User feedback |

Sources: [main.py:62-76]()

## Model Storage and Organization

### Directory Structure

Models are stored in a flat directory structure with standardized naming:

```mermaid
graph LR
    ModelLocation["model_location/<br/>(default: ~/ssd/checkpoints/soups)"] --> Model0["model_0.pt<br/>(LP initialization)"]
    ModelLocation --> Model1["model_1.pt<br/>(hyperparameters variant 1)"]
    ModelLocation --> ModelDots["..."]
    ModelLocation --> Model71["model_71.pt<br/>(hyperparameters variant 71)"]
```

### File Access Patterns

The system constructs model paths using a standardized pattern for consistent access across different pipeline stages:

```python
model_paths = [os.path.join(args.model_location, f'model_{i}.pt') for i in range(NUM_MODELS)]
```

This creates a list of 72 file paths that can be indexed directly by model number.

Sources: [main.py:78]()

## Model Types and Hyperparameter Mapping

### Model Classification

The 72 models fall into two categories:

| Model Index | Type | Description |
|-------------|------|-------------|
| 0 | LP initialization | Linear probe baseline model |
| 1-71 | Fine-tuned variants | Models with different hyperparameter configurations |

### Hyperparameter Integration

Each model (except model_0) has associated hyperparameter metadata stored in `hparam_info.json`:

```mermaid
graph TD
    ModelFiles["Model Files<br/>(model_0.pt ... model_71.pt)"] --> LoadModel["torch.load(model_path)"]
    HparamInfo["hparam_info.json"] --> ModelConfig["Model hyperparameter configs"]
    
    ModelConfig --> Aug["aug: Data augmentation strategy"]
    ModelConfig --> WD["wd: Weight decay value"]
    ModelConfig --> LR["lr: Learning rate"]
    ModelConfig --> Mix["mix: Mixup probability"]
    ModelConfig --> Smooth["smoothing: Label smoothing"]
    ModelConfig --> Epochs["epochs: Training duration"]
    
    LoadModel --> StateDict["Model state dictionary"]
    StateDict --> GetModel["get_model_from_sd()"]
    GetModel --> CLIPModel["CLIP ViT-B/32 model instance"]
```

Sources: [main.py:89-90](), [hparam_info.json:1]()

## Integration with Pipeline Components

### Model Loading

Models are loaded using PyTorch's standard serialization format and integrated with CLIP's model architecture:

```python
state_dict = torch.load(model_path, map_location=torch.device('cpu'))
model = get_model_from_sd(state_dict, base_model)
```

The `get_model_from_sd()` utility function handles the integration between saved state dictionaries and CLIP model instances.

### Pipeline Integration Points

```mermaid
flowchart LR
    subgraph "Model Management"
        Download["Model Download<br/>--download-models"]
        Storage["Local Storage<br/>model_location/*.pt"]
        Paths["model_paths list<br/>72 file paths"]
    end
    
    subgraph "Pipeline Consumers"
        IndivEval["Individual Evaluation<br/>--eval-individual-models"]
        UniformSoup["Uniform Soup<br/>--uniform-soup"]
        GreedySoup["Greedy Soup<br/>--greedy-soup"]
    end
    
    Download --> Storage
    Storage --> Paths
    Paths --> IndivEval
    Paths --> UniformSoup
    Paths --> GreedySoup
```

### Usage Patterns

Different pipeline stages access models through consistent patterns:

| Pipeline Stage | Access Pattern | Purpose |
|---------------|----------------|---------|
| Individual evaluation | Sequential iteration through `model_paths` | Evaluate each model separately |
| Uniform soup | Sequential loading for averaging | Combine all models with equal weights |
| Greedy soup | Selective loading based on validation performance | Combine subset of best-performing models |

Sources: [main.py:87-106](), [main.py:114-124](), [main.py:157-167]()

## Configuration and Defaults

### Default Locations

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `--model-location` | `~/ssd/checkpoints/soups` | Local storage directory |
| Model count | 72 | Fixed number of available models |
| Release version | `v0.0.2` | GitHub release tag |

### Customization Options

The model location can be customized via command-line arguments:

```bash
python main.py --download-models --model-location /custom/path/to/models
```

This flexibility allows users to store models in different locations based on available storage or organizational preferences.

Sources: [main.py:26-29](), [main.py:62]()

---

# Page: Individual Model Evaluation

# Individual Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This document covers the individual model evaluation phase of the model soups pipeline, where each of the 72 pre-trained models is systematically evaluated across 7 different datasets to establish baseline performance metrics. This evaluation produces the `individual_model_results.jsonl` file that serves as input for subsequent model combination techniques.

For information about downloading and organizing the models before evaluation, see [Model Download and Management](#2.1). For details on how these results are used in visualization and analysis, see [Results and Visualization](#2.3).

## Evaluation Process Overview

The individual model evaluation is triggered by the `--eval-individual-models` command-line flag and follows a systematic process of loading each model, wrapping it with the appropriate classification head, and evaluating it across all target datasets.

**Individual Model Evaluation Flow**

```mermaid
flowchart TD
    CLI["--eval-individual-models flag"]
    LoadBase["Load CLIP ViT-B/32 base model"]
    CheckFile["Check if individual_model_results.jsonl exists"]
    RemoveFile["Remove existing results file"]
    ModelLoop["For each model_i.pt (i=0 to 71)"]
    LoadState["Load state_dict from model_i.pt"]
    WrapModel["get_model_from_sd(state_dict, base_model)"]
    InitResults["results = {'model_name': 'model_i'}"]
    DatasetLoop["For each dataset class"]
    CreateDataset["dataset = dataset_cls(preprocess, data_location, batch_size, workers)"]
    TestModel["accuracy = test_model_on_dataset(model, dataset)"]
    StoreResult["results[dataset_cls.__name__] = accuracy"]
    WriteResults["Append JSON line to individual_model_results.jsonl"]
    
    CLI --> LoadBase
    LoadBase --> CheckFile
    CheckFile --> RemoveFile
    RemoveFile --> ModelLoop
    ModelLoop --> LoadState
    LoadState --> WrapModel
    WrapModel --> InitResults
    InitResults --> DatasetLoop
    DatasetLoop --> CreateDataset
    CreateDataset --> TestModel
    TestModel --> StoreResult
    StoreResult --> DatasetLoop
    StoreResult --> WriteResults
    WriteResults --> ModelLoop
```

Sources: [main.py:80-107]()

## Model Loading and Initialization

Before individual evaluation begins, the system loads the base CLIP model and establishes the preprocessing pipeline that will be shared across all evaluations.

**Base Model Setup**

```mermaid
graph LR
    CLIPLoad["clip.load('ViT-B/32', 'cpu', jit=False)"]
    BaseModel["base_model"]
    Preprocess["preprocess function"]
    
    CLIPLoad --> BaseModel
    CLIPLoad --> Preprocess
    
    BaseModel --> ModelWrapper["ModelWrapper instance"]
    Preprocess --> DatasetInit["Dataset initialization"]
```

The `base_model` and `preprocess` objects are created once and reused for all 72 model evaluations to ensure consistency. Each individual model's `state_dict` is loaded and passed to `get_model_from_sd()` which creates a `ModelWrapper` instance configured for the specific model's parameters.

Sources: [main.py:82](), [utils.py:32-41]()

## Dataset Evaluation Loop

Each model is evaluated on exactly 7 datasets in a fixed order, with each evaluation producing an accuracy score that gets stored in the results dictionary.

**Dataset Evaluation Sequence**

| Dataset Class | Purpose | Special Handling |
|---------------|---------|------------------|
| `ImageNet2p` | Validation set (held-out 2% of ImageNet train) | Uses `train_loader` instead of `test_loader` |
| `ImageNet` | Primary test set | Standard evaluation |
| `ImageNetV2` | Distribution shift robustness | Standard evaluation |
| `ImageNetSketch` | Sketch domain robustness | Standard evaluation |
| `ImageNetR` | Rendition robustness | Standard evaluation |
| `ObjectNet` | Real-world object robustness | Custom accuracy function |
| `ImageNetA` | Adversarial robustness | Standard evaluation |

**Evaluation Loop Structure**

```mermaid
flowchart TD
    ModelJ["Model j loaded and wrapped"]
    InitDict["results = {'model_name': f'model_{j}'}"]
    DS1["ImageNet2p evaluation"]
    DS2["ImageNet evaluation"] 
    DS3["ImageNetV2 evaluation"]
    DS4["ImageNetSketch evaluation"]
    DS5["ImageNetR evaluation"]
    DS6["ObjectNet evaluation"]
    DS7["ImageNetA evaluation"]
    WriteJSON["Write results to JSONL file"]
    
    ModelJ --> InitDict
    InitDict --> DS1
    DS1 --> DS2
    DS2 --> DS3
    DS3 --> DS4
    DS4 --> DS5
    DS5 --> DS6
    DS6 --> DS7
    DS7 --> WriteJSON
```

Sources: [main.py:96-103]()

## Core Evaluation Function

The `test_model_on_dataset` function handles the actual evaluation logic, including special cases for different dataset types and custom accuracy calculations.

**Evaluation Process Details**

```mermaid
graph TD
    TestFunc["test_model_on_dataset(model, dataset)"]
    SetEval["model.eval()"]
    CheckDataset{"dataset type == 'ImageNet2p'?"}
    UseTrainLoader["loader = dataset.train_loader"]
    UseTestLoader["loader = dataset.test_loader"]
    BatchLoop["For each batch in loader"]
    MoveToGPU["inputs, labels = batch['images'].cuda(), batch['labels'].cuda()"]
    Forward["logits = model(inputs)"]
    ProjectLogits{"dataset.project_logits exists?"}
    ApplyProjection["logits = dataset.project_logits(logits, device)"]
    ProjectLabels{"dataset.project_labels exists?"}
    ApplyLabelProjection["y = dataset.project_labels(y, device)"]
    CustomAccuracy{"dataset.accuracy exists?"}
    UseCustomAcc["acc1, num_total = dataset.accuracy(logits, y, image_paths, None)"]
    UseStandardAcc["correct += pred.eq(y.view_as(pred)).sum().item()"]
    ReturnAccuracy["return correct / n"]
    
    TestFunc --> SetEval
    SetEval --> CheckDataset
    CheckDataset -->|Yes| UseTrainLoader
    CheckDataset -->|No| UseTestLoader
    UseTrainLoader --> BatchLoop
    UseTestLoader --> BatchLoop
    BatchLoop --> MoveToGPU
    MoveToGPU --> Forward
    Forward --> ProjectLogits
    ProjectLogits -->|Yes| ApplyProjection
    ProjectLogits -->|No| ProjectLabels
    ApplyProjection --> ProjectLabels
    ProjectLabels -->|Yes| ApplyLabelProjection
    ProjectLabels -->|No| CustomAccuracy
    ApplyLabelProjection --> CustomAccuracy
    CustomAccuracy -->|Yes| UseCustomAcc
    CustomAccuracy -->|No| UseStandardAcc
    UseCustomAcc --> ReturnAccuracy
    UseStandardAcc --> ReturnAccuracy
```

Sources: [utils.py:54-107]()

## Special Dataset Handling

### ImageNet2p Validation Set

The `ImageNet2p` dataset requires special handling as it represents a held-out validation set created from 2% of the ImageNet training data (approximately 26,000 images). This dataset uses the `train_loader` instead of the `test_loader` and includes an assertion to verify consistency across different machines.

```python
if type(dataset).__name__ == 'ImageNet2p':
    loader = dataset.train_loader
    # assert to make sure the imagenet held-out minival logic is consistent across machines.
    assert dataset.train_dataset.__getitem__(dataset.sampler.indices[1000])['image_paths'].endswith('n01675722_4108.JPEG')
```

Sources: [utils.py:62-66]()

### Custom Accuracy Functions

Some datasets implement custom accuracy calculation methods. The evaluation function checks for the existence of a `dataset.accuracy` method and uses it instead of standard top-1 accuracy calculation when available.

Sources: [utils.py:89-95]()

## Results Output Format

Each model's evaluation results are stored as a JSON line in the `individual_model_results.jsonl` file. The format includes the model identifier and accuracy scores for each dataset:

```json
{
  "model_name": "model_0",
  "ImageNet2p": 0.7234,
  "ImageNet": 0.6891,
  "ImageNetV2": 0.6012,
  "ImageNetSketch": 0.4567,
  "ImageNetR": 0.5234,
  "ObjectNet": 0.3456,
  "ImageNetA": 0.2345
}
```

The file is created by removing any existing version at the start of evaluation and appending results for each model sequentially.

Sources: [main.py:85-86](), [main.py:105-106]()

## Performance and Hardware Considerations

### GPU Utilization

The evaluation process automatically utilizes all available GPUs through `torch.nn.DataParallel` when creating the model wrapper. The system moves data to CUDA devices and processes batches in parallel across available hardware.

Sources: [utils.py:39-41](), [utils.py:70]()

### Memory Management

Models are loaded individually from disk for each evaluation to avoid memory overload. The `state_dict` is loaded with `map_location=torch.device('cpu')` initially, then moved to GPU after wrapping.

Sources: [main.py:89]()

### Progress Monitoring

The evaluation provides progress feedback every 20 batches, showing completion percentage, current accuracy, and timing information for data loading and batch processing.

Sources: [utils.py:99-104]()

---

# Page: Results and Visualization

# Results and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure.png](figure.png)
- [greedy_soup_results.jsonl](greedy_soup_results.jsonl)
- [individual_model_results.jsonl](individual_model_results.jsonl)
- [main.py](main.py)

</details>



This document covers the results generation and visualization system in the model-soups pipeline. This system processes evaluation metrics from individual models and model soups to generate structured result files and create comparative visualizations. For information about the evaluation process itself, see [Individual Model Evaluation](#2.2). For details on the different soup creation methods, see [Model Combination Techniques](#3).

## Results File Generation

The system generates three primary result files in JSONL (JSON Lines) format, each containing evaluation metrics across multiple datasets:

| File | Purpose | Generated By |
|------|---------|--------------|
| `individual_model_results.jsonl` | Results from 72 individual fine-tuned models | `--eval-individual-models` flag |
| `uniform_soup_results.jsonl` | Results from uniform weight averaging | `--uniform-soup` flag |
| `greedy_soup_results.jsonl` | Results from greedy model selection | `--greedy-soup` flag |

### Result File Structure

Each JSONL file contains entries with the following schema:

```json
{
  "model_name": "model_0", 
  "ImageNet2p": 0.7808,
  "ImageNet": 0.75574,
  "ImageNetV2": 0.6409,
  "ImageNetSketch": 0.4053,
  "ImageNetR": 0.6224,
  "ObjectNet": 0.4232,
  "ImageNetA": 0.2657
}
```

The datasets include both in-distribution (`ImageNet`) and out-of-distribution robustness evaluations (`ImageNetV2`, `ImageNetSketch`, `ImageNetR`, `ObjectNet`, `ImageNetA`). The `ImageNet2p` dataset serves as the held-out validation set for greedy soup construction.

**Results File Generation Flow**

```mermaid
flowchart LR
    subgraph "Model Evaluation"
        IndivEval["Individual Model\nEvaluation"]
        UniformEval["Uniform Soup\nEvaluation"]  
        GreedyEval["Greedy Soup\nEvaluation"]
    end
    
    subgraph "Result Files"
        IndivResults["individual_model_results.jsonl"]
        UniformResults["uniform_soup_results.jsonl"]
        GreedyResults["greedy_soup_results.jsonl"]
    end
    
    IndivEval --> IndivResults
    UniformEval --> UniformResults
    GreedyEval --> GreedyResults
```

Sources: [main.py:63-65](), [main.py:105-106](), [main.py:137-138](), [main.py:197-198]()

## Visualization Pipeline

The plotting functionality (`--plot` flag) processes the result files to create comparative visualizations showing the performance trade-offs between different approaches.

### OOD Metric Computation

The system computes an aggregate out-of-distribution (OOD) robustness metric by averaging accuracy across five robustness datasets:

```python
OOD = 1/5 * (ImageNetV2 + ImageNetR + ImageNetSketch + ObjectNet + ImageNetA)
```

This computation occurs for each result file to enable direct comparison of robustness performance.

**Data Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Input Files"
        IndivFile["individual_model_results.jsonl"]
        UniformFile["uniform_soup_results.jsonl"]
        GreedyFile["greedy_soup_results.jsonl"]
    end
    
    subgraph "Processing"
        LoadData["pd.read_json(lines=True)"]
        ComputeOOD["Compute OOD Average\n1/5 * (V2 + R + Sketch + ObjectNet + A)"]
    end
    
    subgraph "Visualization"
        CreateFig["plt.figure()"]
        ScatterPlot["ax.scatter()"]
        SaveFig["plt.savefig('figure.png')"]
    end
    
    IndivFile --> LoadData
    UniformFile --> LoadData
    GreedyFile --> LoadData
    LoadData --> ComputeOOD
    ComputeOOD --> CreateFig
    CreateFig --> ScatterPlot
    ScatterPlot --> SaveFig
```

Sources: [main.py:202-213](), [main.py:215-262]()

### Scatter Plot Visualization

The visualization creates a scatter plot with `ImageNet` accuracy on the x-axis and average OOD accuracy on the y-axis. Different model types are distinguished by markers and colors:

| Model Type | Marker | Label | Code Reference |
|------------|---------|-------|----------------|
| Greedy Soup | `*` (star) | "Greedy Soup" | [main.py:218-226]() |
| Uniform Soup | `o` (circle) | "Uniform Soup" | [main.py:228-236]() |
| Initialization (LP) | `h` (hexagon) | "Initialization (LP)" | [main.py:238-246]() |
| Individual Models | `d` (diamond) | "Various hyperparameters" | [main.py:248-256]() |

The plot configuration includes:
- Grid lines for readability
- Axis labels with font size 16
- Legend with font size 13
- Figure size of 8x6 inches
- Output saved as `figure.png` with tight bounding box

**Visualization Components**

```mermaid
graph TB
    subgraph "matplotlib_figure"
        Fig["plt.figure(figsize=(8,6))"]
        Ax["fig.subplots()"]
        
        subgraph "Plot Elements"
            GreedyScatter["Greedy Soup Scatter\nmarker='*', s=400"]
            UniformScatter["Uniform Soup Scatter\nmarker='o', s=200"]
            InitScatter["Initialization Scatter\nmarker='h', s=150"]
            IndivScatter["Individual Models Scatter\nmarker='d', s=130"]
        end
        
        subgraph "Formatting"
            YLabel["'Avg. accuracy on 5 distribution shifts'"]
            XLabel["'ImageNet Accuracy (top-1%)'"]
            Grid["ax.grid()"]
            Legend["ax.legend(fontsize=13)"]
        end
        
        Output["figure.png"]
    end
    
    Fig --> Ax
    Ax --> GreedyScatter
    Ax --> UniformScatter  
    Ax --> InitScatter
    Ax --> IndivScatter
    Ax --> YLabel
    Ax --> XLabel
    Ax --> Grid
    Ax --> Legend
    Legend --> Output
```

Sources: [main.py:215-262]()

## Output Artifacts

The results and visualization system produces the following key outputs:

### Structured Result Files
- **individual_model_results.jsonl**: Contains 72 entries (one per fine-tuned model) with evaluation metrics across 7 datasets
- **uniform_soup_results.jsonl**: Single entry with uniform soup performance metrics
- **greedy_soup_results.jsonl**: Single entry with greedy soup performance metrics

### Visualization Output  
- **figure.png**: Scatter plot visualization comparing all approaches on ImageNet vs. OOD performance trade-off

The result files enable downstream analysis and comparison, while the visualization provides an immediate visual summary of the key research findings regarding the effectiveness of model soups compared to individual models.

**Complete Results Flow**

```mermaid
flowchart LR
    subgraph "Evaluation Pipeline"
        Models["72 Fine-tuned Models"]
        UniformSoup["Uniform Soup"]
        GreedySoup["Greedy Soup"]
    end
    
    subgraph "Dataset Evaluation"  
        IN2p["ImageNet2p (validation)"]
        IN["ImageNet"]
        INV2["ImageNetV2"]
        INS["ImageNetSketch"]
        INR["ImageNetR"]
        ON["ObjectNet"]
        INA["ImageNetA"]
    end
    
    subgraph "Results Generation"
        JSONL1["individual_model_results.jsonl"]
        JSONL2["uniform_soup_results.jsonl"] 
        JSONL3["greedy_soup_results.jsonl"]
    end
    
    subgraph "Visualization"
        Plot["Plotting Pipeline"]
        PNG["figure.png"]
    end
    
    Models --> IN2p
    Models --> IN
    Models --> INV2
    Models --> INS
    Models --> INR
    Models --> ON
    Models --> INA
    
    UniformSoup --> IN2p
    UniformSoup --> IN
    UniformSoup --> INV2
    UniformSoup --> INS
    UniformSoup --> INR
    UniformSoup --> ON
    UniformSoup --> INA
    
    GreedySoup --> IN2p
    GreedySoup --> IN
    GreedySoup --> INV2
    GreedySoup --> INS
    GreedySoup --> INR
    GreedySoup --> ON
    GreedySoup --> INA
    
    Models --> JSONL1
    UniformSoup --> JSONL2
    GreedySoup --> JSONL3
    
    JSONL1 --> Plot
    JSONL2 --> Plot
    JSONL3 --> Plot
    Plot --> PNG
```

Sources: [main.py:63-65](), [main.py:200-262](), [individual_model_results.jsonl:1-73](), [greedy_soup_results.jsonl:1-2]()

---

# Page: Model Combination Techniques

# Model Combination Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/imagenet.py](datasets/imagenet.py)
- [learned_bylayer.py](learned_bylayer.py)
- [main.py](main.py)

</details>



This document covers the different approaches implemented in the model-soups repository for combining multiple fine-tuned models into unified "soup" models. The techniques range from simple parameter averaging to learned optimization of combination weights.

For information about the main execution pipeline that orchestrates these techniques, see [Core Pipeline](#2). For details about individual model evaluation that feeds into these combination methods, see [Individual Model Evaluation](#2.2).

## Overview of Model Combination Approaches

The repository implements four distinct model combination strategies, each with different computational requirements and performance characteristics:

```mermaid
graph TB
    subgraph "Input Models"
        BaseModel["base_model (ViT-B/32)"]
        Models["72 Fine-tuned Models<br/>model_0.pt ... model_71.pt"]
    end
    
    subgraph "Combination Techniques"
        UniformSoup["Uniform Soup<br/>Equal weight averaging"]
        GreedySoup["Greedy Soup<br/>Validation-driven selection"]
        LearnedByLayer["Learned By Layer<br/>AlphaWrapper optimization"]
        WiseFT["WiSE-FT<br/>Zero-shot interpolation"]
    end
    
    subgraph "Evaluation Framework"
        TestFunction["test_model_on_dataset()"]
        ModelCombination["get_model_from_sd()"]
    end
    
    subgraph "Output Results"
        UniformResults["uniform_soup_results.jsonl"]
        GreedyResults["greedy_soup_results.jsonl"]
        LearnedModel["Optimized Combined Model"]
    end
    
    BaseModel --> UniformSoup
    BaseModel --> GreedySoup
    BaseModel --> LearnedByLayer
    BaseModel --> WiseFT
    
    Models --> UniformSoup
    Models --> GreedySoup
    Models --> LearnedByLayer
    Models --> WiseFT
    
    UniformSoup --> ModelCombination
    GreedySoup --> ModelCombination
    LearnedByLayer --> ModelCombination
    
    ModelCombination --> TestFunction
    TestFunction --> UniformResults
    TestFunction --> GreedyResults
    TestFunction --> LearnedModel
```

**Sources:** [main.py:108-199](), [learned_bylayer.py:90-111]()

## Technical Implementation Comparison

The four techniques differ significantly in their computational requirements, memory usage, and optimization strategy:

| Technique | Memory Requirements | Computational Cost | Optimization Strategy | Primary Implementation |
|-----------|-------------------|-------------------|---------------------|----------------------|
| Uniform Soup | Low (sequential loading) | O(n) model loads | None (equal weights) | `main.py:113-124` |
| Greedy Soup | Low (sequential loading) | O(n²) evaluations | Greedy validation-based | `main.py:162-185` |
| Learned By Layer | High (490GB+ RAM) | O(epochs × batches) | End-to-end gradient descent | `AlphaWrapper` class |
| WiSE-FT | Low | O(1) interpolation | Fixed interpolation coefficient | External implementation |

**Sources:** [main.py:113-185](), [learned_bylayer.py:6-7](), [learned_bylayer.py:90-111]()

## Parameter Combination Strategies

Each technique employs a different mathematical approach to combine model parameters:

```mermaid
graph LR
    subgraph "Uniform Soup Strategy"
        U1["θ_uniform = (1/N) × Σθ_i"]
        U2["Equal weights: w_i = 1/N"]
    end
    
    subgraph "Greedy Soup Strategy"  
        G1["Start: θ_greedy = θ_best"]
        G2["Test: θ_temp = (k×θ_greedy + θ_new)/(k+1)"]
        G3["Accept if: val_acc(θ_temp) > val_acc(θ_greedy)"]
    end
    
    subgraph "Learned By Layer Strategy"
        L1["θ_learned = Σα_ij × θ_ij"]
        L2["α_ij = softmax(α_raw_ij)"]
        L3["Optimize: α_raw, β via gradient descent"]
    end
    
    subgraph "WiSE-FT Strategy"
        W1["θ_wise = λ×θ_zeroshot + (1-λ)×θ_finetuned"]
        W2["Fixed interpolation coefficient λ"]
    end
```

**Sources:** [main.py:121-123](), [main.py:169-173](), [learned_bylayer.py:104-110]()

## Implementation Architecture

The model combination system follows a consistent architecture pattern across all techniques:

```mermaid
graph TB
    subgraph "State Dict Management"
        LoadSD["torch.load(model_path)"]
        CombineSD["Parameter combination logic"]
        CreateModel["get_model_from_sd(combined_sd, base_model)"]
    end
    
    subgraph "Evaluation Pipeline"
        ModelWrapper["ModelWrapper(model, feature_dim, num_classes)"]
        DatasetLoop["for dataset_cls in datasets"]
        TestModel["test_model_on_dataset(model, dataset)"]
    end
    
    subgraph "Results Storage"
        ResultsDict["results = {'model_name': name, 'dataset': accuracy}"]
        WriteJSONL["json.dumps(results) to *.jsonl"]
    end
    
    LoadSD --> CombineSD
    CombineSD --> CreateModel
    CreateModel --> ModelWrapper
    ModelWrapper --> DatasetLoop
    DatasetLoop --> TestModel
    TestModel --> ResultsDict
    ResultsDict --> WriteJSONL
```

**Sources:** [main.py:89-106](), [main.py:125-138](), [utils.py]()

## Advanced Combination: AlphaWrapper Implementation

The learned by layer approach uses a sophisticated `AlphaWrapper` class that enables end-to-end optimization of combination weights:

```mermaid
graph TB
    subgraph "AlphaWrapper Architecture"
        ParamsList["paramslist: List[Tuple[Tensor]]<br/>All model parameters"]
        AlphaRaw["alpha_raw: Parameter<br/>Learnable combination weights"]
        Beta["beta: Parameter<br/>Output scaling factor"]
        Model["model: Base model instance"]
        Names["names: Parameter name mapping"]
    end
    
    subgraph "Forward Pass Process"
        Softmax["alpha = softmax(alpha_raw, dim=1)"]
        WeightedSum["params = Σ(p_i × alpha_i)"]
        LoadWeights["load_weights(model, names, params)"]
        Forward["output = beta × model(input)"]
    end
    
    subgraph "Training Loop"
        Optimizer["AdamW(lr=0.05, weight_decay=0)"]
        Loss["CrossEntropyLoss"]
        BackProp["loss.backward()"]
        Update["optimizer.step()"]
    end
    
    ParamsList --> WeightedSum
    AlphaRaw --> Softmax
    Softmax --> WeightedSum
    WeightedSum --> LoadWeights
    LoadWeights --> Forward
    Beta --> Forward
    
    Forward --> Loss
    Loss --> BackProp
    BackProp --> Update
    Update --> AlphaRaw
    Update --> Beta
```

**Sources:** [learned_bylayer.py:90-111](), [learned_bylayer.py:181-218]()

## Performance and Resource Considerations

Each combination technique has distinct characteristics that affect practical deployment:

### Memory Requirements
- **Uniform/Greedy Soups**: Sequential loading requires only single model memory footprint
- **Learned By Layer**: Simultaneous loading of all 72 models requires ~490GB RAM
- **Model Storage**: Each model checkpoint is loaded via `torch.load(model_path)`

### Computational Complexity
- **Uniform Soup**: O(n) - single pass through all models
- **Greedy Soup**: O(n²) - validation evaluation for each potential addition
- **Learned By Layer**: O(epochs × batches) - full training loop with gradient computation

### Evaluation Framework
All techniques use the same evaluation infrastructure:
- **Dataset Coverage**: 7 datasets via `[ImageNet2p, ImageNet, ImageNetV2, ImageNetSketch, ImageNetR, ObjectNet, ImageNetA]`
- **Accuracy Computation**: Standardized through `test_model_on_dataset()`
- **Results Format**: Consistent JSONL output with `{'model_name': str, 'dataset': float}` structure

**Sources:** [main.py:96-103](), [main.py:162-177](), [learned_bylayer.py:142-218]()

---

# Page: Uniform and Greedy Soups

# Uniform and Greedy Soups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document covers the two primary model combination techniques implemented in the model-soups repository: uniform soup (simple equal-weight averaging) and greedy soup (performance-driven selection). These approaches represent different strategies for combining multiple fine-tuned models into a single "soup" that outperforms individual models.

For information about the advanced learned parameter combination approach, see [Learned by Layer Combination](#3.2). For the overall model combination framework, see [Model Combination Techniques](#3).

## Overview

The uniform and greedy soup approaches both combine the 72 pre-trained models by averaging their parameters, but differ in their selection and weighting strategies:

- **Uniform Soup**: Averages all 72 models with equal weights (1/72 each)
- **Greedy Soup**: Selectively adds models based on validation performance improvement

Both techniques are implemented as separate execution paths in the main pipeline and can be run independently via command-line flags.

```mermaid
graph TB
    subgraph "Input Models"
        Models["72 Pre-trained Models<br/>model_0.pt ... model_71.pt"]
    end
    
    subgraph "Uniform Soup Pipeline"
        UniformFlag["--uniform-soup"]
        UniformLoad["Sequential Model Loading"]
        UniformAvg["Equal Weight Averaging<br/>weight = 1/NUM_MODELS"]
        UniformEval["Evaluation on All Datasets"]
        UniformResults["uniform_soup_results.jsonl"]
    end
    
    subgraph "Greedy Soup Pipeline"
        GreedyFlag["--greedy-soup"]
        SortModels["Sort by ImageNet2p Accuracy"]
        GreedySelection["Iterative Model Addition<br/>Based on Validation Performance"]
        GreedyEval["Evaluation on All Datasets"]
        GreedyResults["greedy_soup_results.jsonl"]
    end
    
    Models --> UniformFlag
    Models --> GreedyFlag
    
    UniformFlag --> UniformLoad
    UniformLoad --> UniformAvg
    UniformAvg --> UniformEval
    UniformEval --> UniformResults
    
    GreedyFlag --> SortModels
    SortModels --> GreedySelection
    GreedySelection --> GreedyEval
    GreedyEval --> GreedyResults
```

**Sources:** [main.py:108-198](), [README.md:49-61]()

## Uniform Soup Implementation

The uniform soup creates a simple average of all 72 models with equal weighting. This approach is straightforward and serves as a baseline for more sophisticated combination methods.

### Algorithm

The uniform soup algorithm processes models sequentially to manage memory usage:

1. Initialize empty soup parameters
2. For each model i from 0 to 71:
   - Load model state_dict
   - Add weighted parameters: `soup[k] += model[k] * (1/NUM_MODELS)`
3. Create final model from averaged parameters
4. Evaluate on all datasets

```mermaid
flowchart TD
    Start["Start Uniform Soup"]
    CheckFile["Check/Remove uniform_soup_results.jsonl"]
    InitSoup["Initialize uniform_soup = {}"]
    LoadModel["Load model_j.pt"]
    FirstModel{"j == 0?"}
    InitWeights["uniform_soup[k] = v * (1/NUM_MODELS)"]
    AddWeights["uniform_soup[k] += v * (1/NUM_MODELS)"]
    NextModel{"More models?"}
    CreateModel["get_model_from_sd(uniform_soup, base_model)"]
    EvalDatasets["Evaluate on All Datasets"]
    SaveResults["Save to uniform_soup_results.jsonl"]
    End["End"]
    
    Start --> CheckFile
    CheckFile --> InitSoup
    InitSoup --> LoadModel
    LoadModel --> FirstModel
    FirstModel -->|Yes| InitWeights
    FirstModel -->|No| AddWeights
    InitWeights --> NextModel
    AddWeights --> NextModel
    NextModel -->|Yes| LoadModel
    NextModel -->|No| CreateModel
    CreateModel --> EvalDatasets
    EvalDatasets --> SaveResults
    SaveResults --> End
```

**Sources:** [main.py:108-139]()

### Technical Implementation

The uniform soup implementation uses sequential processing to avoid memory overload:

| Component | Implementation | Location |
|-----------|----------------|----------|
| Weight Calculation | `v * (1./NUM_MODELS)` | [main.py:121,123]() |
| Parameter Accumulation | Dictionary comprehension with running sum | [main.py:121-123]() |
| Model Creation | `get_model_from_sd(uniform_soup, base_model)` | [main.py:125]() |
| Evaluation Loop | Same as individual model evaluation | [main.py:128-135]() |

**Sources:** [main.py:113-139]()

## Greedy Soup Implementation

The greedy soup uses a performance-driven approach to selectively combine models. It starts with the best individual model and iteratively adds models only if they improve validation performance.

### Algorithm

The greedy selection process follows these steps:

1. **Ranking**: Sort all 72 models by decreasing accuracy on ImageNet2p (validation set)
2. **Initialization**: Start soup with the best performing model
3. **Iterative Selection**: For each remaining model:
   - Create potential soup by adding the new model with appropriate weighting
   - Test potential soup on validation set
   - If validation accuracy improves, accept the new model into the soup
4. **Final Evaluation**: Evaluate the final greedy soup on all test datasets

```mermaid
graph TD
    Start["Start Greedy Soup"]
    LoadResults["Load individual_model_results.jsonl"]
    SortModels["Sort Models by ImageNet2p Accuracy<br/>(Descending)"]
    InitSoup["Initialize Soup with Best Model<br/>greedy_soup_ingredients = [sorted_models[0]]"]
    SetBestAcc["best_val_acc_so_far = best_model_acc"]
    IterStart["For i = 1 to NUM_MODELS-1"]
    LoadNewModel["Load new_ingredient_params"]
    CalcWeights["Calculate Weighted Average<br/>existing: num_ingredients/(num_ingredients+1)<br/>new: 1/(num_ingredients+1)"]
    TestPotential["Test Potential Soup on ImageNet2p"]
    CheckImprovement{"Val Accuracy > best_val_acc_so_far?"}
    AddToSoup["Add Model to Soup<br/>Update greedy_soup_params"]
    UpdateBest["Update best_val_acc_so_far"]
    NextModel["Next Model"]
    MoreModels{"More Models?"}
    FinalEval["Evaluate Final Soup on All Datasets"]
    SaveResults["Save to greedy_soup_results.jsonl"]
    End["End"]
    
    Start --> LoadResults
    LoadResults --> SortModels
    SortModels --> InitSoup
    InitSoup --> SetBestAcc
    SetBestAcc --> IterStart
    IterStart --> LoadNewModel
    LoadNewModel --> CalcWeights
    CalcWeights --> TestPotential
    TestPotential --> CheckImprovement
    CheckImprovement -->|Yes| AddToSoup
    CheckImprovement -->|No| NextModel
    AddToSoup --> UpdateBest
    UpdateBest --> NextModel
    NextModel --> MoreModels
    MoreModels -->|Yes| LoadNewModel
    MoreModels -->|No| FinalEval
    FinalEval --> SaveResults
    SaveResults --> End
```

**Sources:** [main.py:141-198]()

### Model Selection Logic

The greedy soup uses a sophisticated weighting scheme for combining models:

- **Existing soup weight**: `num_ingredients / (num_ingredients + 1)`
- **New model weight**: `1 / (num_ingredients + 1)`

This ensures that as more models are added, each individual model's contribution is appropriately scaled while maintaining the soup's accumulated knowledge.

```python
potential_greedy_soup_params = {
    k : greedy_soup_params[k].clone() * (num_ingredients / (num_ingredients + 1.)) + 
        new_ingredient_params[k].clone() * (1. / (num_ingredients + 1))
    for k in new_ingredient_params
}
```

**Sources:** [main.py:169-173]()

## Key Differences and Trade-offs

| Aspect | Uniform Soup | Greedy Soup |
|--------|-------------|-------------|
| **Selection Strategy** | Uses all 72 models | Selective based on validation performance |
| **Weighting** | Equal weights (1/72) | Dynamic weights based on order of addition |
| **Computational Cost** | Lower (no validation testing) | Higher (requires validation testing per candidate) |
| **Dependencies** | None | Requires `individual_model_results.jsonl` |
| **Determinism** | Fully deterministic | Deterministic given same model ordering |
| **Memory Usage** | Sequential processing | Sequential processing |

### Validation Set Usage

The greedy soup relies on `ImageNet2p` as the held-out validation set for model selection decisions. This dataset represents 2% of ImageNet training data (approximately 26,000 images) and serves as the criterion for determining whether to include a model in the soup.

**Sources:** [main.py:146-161](), [main.py:93-95]()

## Command Line Interface

Both soup types are controlled via command-line flags in the main pipeline:

```bash
# Generate uniform soup
python main.py --uniform-soup --data-location <path> --model-location <path>

# Generate greedy soup  
python main.py --greedy-soup --data-location <path> --model-location <path>

# Generate both soups
python main.py --uniform-soup --greedy-soup --data-location <path> --model-location <path>
```

Both commands will delete and regenerate their respective results files (`uniform_soup_results.jsonl` and `greedy_soup_results.jsonl`) when executed.

**Sources:** [main.py:38-42](), [README.md:49-61]()

---

# Page: Learned by Layer Combination

# Learned by Layer Combination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/imagenet.py](datasets/imagenet.py)
- [learned_bylayer.py](learned_bylayer.py)

</details>



This document covers the learned parameter combination approach for creating model soups, implemented in the `learned_bylayer.py` script. This method optimizes weighted combinations of multiple models through end-to-end training, learning both per-layer mixing weights (alpha) and a global scaling factor (beta).

**Note**: This is an alternative approach described in Appendix I of the model soups paper. The authors recommend using the greedy soup method from the main pipeline (see [Uniform and Greedy Soups](#3.1)) due to computational constraints and limited testing of this approach.

For the primary model combination techniques, see [Uniform and Greedy Soups](#3.1). For the WiSE-FT interpolation approach, see [WiSE-FT Implementation](#3.3).

## Overview

The learned by layer combination method treats model combination as an optimization problem, learning optimal weights for combining the parameters of 72 pre-trained models. Unlike uniform averaging or greedy selection, this approach uses gradient-based optimization to find the best combination weights for each layer of the network.

**Key Characteristics:**
- **Method**: End-to-end optimization of combination weights
- **Parameters**: Alpha weights (per-layer, per-model) + Beta scaling factor  
- **Training**: 5 epochs with AdamW optimizer on ImageNet2p subset
- **Memory Requirements**: 490GB RAM, 40GB GPU memory
- **Performance**: Achieves 81.38% accuracy with lr=0.05, epochs=5

Sources: [learned_bylayer.py:1-11]()

## Architecture Components

### Functional Model Conversion

The system converts PyTorch models into functional form to enable parameter manipulation and combination:

```mermaid
graph TB
    subgraph "Functional Model Conversion"
        OrigModel["Original Model<br/>torch.nn.Module"]
        MakeFunctional["make_functional()<br/>Extract parameters"]
        ModelParams["Model Parameters<br/>Tuple of tensors"]
        ParamNames["Parameter Names<br/>List of strings"]
        FuncModel["Functional Model<br/>Parameters removed"]
    end
    
    subgraph "Parameter Manipulation"
        DelAttr["del_attr()<br/>Remove parameters"]
        SetAttr["set_attr()<br/>Restore parameters"]
        LoadWeights["load_weights()<br/>Load new parameters"]
    end
    
    OrigModel --> MakeFunctional
    MakeFunctional --> ModelParams
    MakeFunctional --> ParamNames
    MakeFunctional --> FuncModel
    
    DelAttr --> MakeFunctional
    SetAttr --> LoadWeights
    LoadWeights --> FuncModel
```

Sources: [learned_bylayer.py:64-88]()

### AlphaWrapper Architecture

The `AlphaWrapper` class encapsulates the learned combination logic:

```mermaid
graph TB
    subgraph "AlphaWrapper Components"
        AlphaRaw["alpha_raw<br/>torch.nn.Parameter<br/>Raw logits for softmax"]
        Beta["beta<br/>torch.nn.Parameter<br/>Global scaling factor"]
        ParamsList["paramslist<br/>List[Tuple[Tensor]]<br/>72 model parameters"]
        Model["model<br/>Functional model"]
        Names["names<br/>Parameter names"]
    end
    
    subgraph "Forward Pass Flow"
        Input["Input Batch"]
        Softmax["Softmax Normalization<br/>alpha = softmax(alpha_raw)"]
        WeightedSum["Weighted Parameter Sum<br/>Σ(alpha[i,j] * params[i,j])"]
        LoadParams["Load Combined Parameters<br/>load_weights(model, names, params)"]
        ModelForward["Model Forward Pass"]
        ScaleOutput["Scale Output<br/>beta * output"]
        Output["Final Output"]
    end
    
    Input --> Softmax
    AlphaRaw --> Softmax
    Softmax --> WeightedSum
    ParamsList --> WeightedSum
    WeightedSum --> LoadParams
    LoadParams --> ModelForward
    Model --> ModelForward
    Names --> LoadParams
    ModelForward --> ScaleOutput
    Beta --> ScaleOutput
    ScaleOutput --> Output
```

Sources: [learned_bylayer.py:90-111]()

## Training Process

### Optimization Setup

The learned combination uses the following training configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | 0.05 | AdamW optimizer learning rate |
| Epochs | 5 | Number of training epochs |
| Weight Decay | 0.0 | No weight decay applied |
| Batch Size | 256 | Training batch size |
| Dataset | ImageNet2pShuffled | 2% subset of ImageNet for training |

Sources: [learned_bylayer.py:181-185]()

### Training Flow

```mermaid
flowchart TD
    subgraph "Model Loading Phase"
        LoadModels["Load 72 Model Checkpoints<br/>torch.load(model_paths)"]
        ExtractParams["Extract Parameters<br/>paramslist creation"]
        CreateWrapper["Create AlphaWrapper<br/>Initialize alpha_raw, beta"]
    end
    
    subgraph "Training Loop"
        TrainBatch["Training Batch<br/>ImageNet2pShuffled"]
        ForwardPass["AlphaWrapper.forward()<br/>Combine parameters & forward"]
        ComputeLoss["CrossEntropyLoss<br/>loss = criterion(output, labels)"]
        Backward["loss.backward()<br/>Compute gradients"]
        OptimStep["optimizer.step()<br/>Update alpha_raw, beta"]
    end
    
    subgraph "Evaluation Phase"
        TestLoader["ImageNet Test Loader"]
        EvalForward["get_imagenet_acc()<br/>Evaluation forward pass"]
        ComputeAcc["Compute Top-1 Accuracy"]
    end
    
    LoadModels --> ExtractParams
    ExtractParams --> CreateWrapper
    CreateWrapper --> TrainBatch
    
    TrainBatch --> ForwardPass
    ForwardPass --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimStep
    OptimStep --> TrainBatch
    
    OptimStep --> TestLoader
    TestLoader --> EvalForward
    EvalForward --> ComputeAcc
```

Sources: [learned_bylayer.py:187-218]()

## Mathematical Formulation

The learned combination computes the final model parameters as:

```
Combined Parameters = Σ(i=1 to 72) Σ(j=1 to num_layers) alpha[j,i] * params[i,j]
Final Output = beta * model(combined_parameters, input)
```

Where:
- `alpha[j,i]` = softmax-normalized weight for model `i` at layer `j`
- `beta` = global scaling parameter
- `params[i,j]` = parameters of model `i` at layer `j`

The softmax normalization ensures that weights sum to 1 across models for each layer:
```
alpha[j,i] = softmax(alpha_raw[j,i]) = exp(alpha_raw[j,i]) / Σ(k) exp(alpha_raw[j,k])
```

Sources: [learned_bylayer.py:96-110]()

## Memory and Computational Requirements

### Resource Constraints

The learned by layer approach has significant computational requirements:

| Resource | Requirement | Reason |
|----------|-------------|---------|
| System RAM | 490GB | Store parameters for all 72 models simultaneously |
| GPU Memory | 40GB | Forward/backward passes with combined parameters |
| Training Time | ~5 epochs | End-to-end optimization of alpha/beta parameters |
| Models in Memory | 72 | All model parameters loaded concurrently |

### Memory Management

```mermaid
graph LR
    subgraph "Memory Layout"
        ModelParams["72 Model Parameters<br/>Each ~50-200MB"]
        AlphaParams["Alpha Parameters<br/>num_layers × 72 weights"]
        BetaParam["Beta Parameter<br/>Single scalar"]
        TempParams["Temporary Combined Parameters<br/>During forward pass"]
    end
    
    subgraph "GPU Memory"
        CombinedModel["Combined Model Parameters<br/>Loaded during forward"]
        Gradients["Gradients<br/>For alpha_raw and beta"]
        Activations["Forward Pass Activations<br/>Batch processing"]
    end
    
    ModelParams -.-> TempParams
    TempParams --> CombinedModel
    AlphaParams --> Gradients
    BetaParam --> Gradients
```

**Memory Optimization Notes:**
- Parameters stored on CPU, moved to GPU during forward pass [learned_bylayer.py:107]()
- `torch.cuda.empty_cache()` called after parameter loading [learned_bylayer.py:174]()
- Functional model approach reduces memory overhead compared to keeping 72 full models

Sources: [learned_bylayer.py:6-7](), [learned_bylayer.py:173-175]()

## Implementation Details

### Functional Programming Utilities

The system includes utilities to convert standard PyTorch modules to functional form:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `del_attr()` | Remove nested attributes | Recursive attribute deletion [learned_bylayer.py:65-69]() |
| `set_attr()` | Set nested attributes | Recursive attribute setting [learned_bylayer.py:70-74]() |
| `make_functional()` | Extract parameters | Remove all parameters, return names/values [learned_bylayer.py:76-83]() |
| `load_weights()` | Restore parameters | Load parameter values back into model [learned_bylayer.py:85-87]() |

### Dataset Configuration

The training uses specialized ImageNet variants:

```mermaid
graph TB
    subgraph "Dataset Setup"
        TrainData["ImageNet2pShuffled<br/>2% subset with shuffle"]
        TestData["ImageNet<br/>Full validation set"]
        BaseModel["CLIP ViT-B/32<br/>Base architecture"]
        Preprocess["CLIP Preprocessing<br/>Image transforms"]
    end
    
    subgraph "Data Loading"
        TrainLoader["Training DataLoader<br/>batch_size=256, workers=8"]
        TestLoader["Test DataLoader<br/>batch_size=256, workers=8"]
    end
    
    TrainData --> TrainLoader
    TestData --> TestLoader
    BaseModel --> Preprocess
    Preprocess --> TrainData
    Preprocess --> TestData
```

Sources: [learned_bylayer.py:161-162]()

## Performance Characteristics

### Reported Results

With the default configuration (lr=0.05, epochs=5), the learned by layer approach achieves:
- **Top-1 Accuracy**: 81.38% on ImageNet validation set
- **Expected Performance**: Authors expect this method to outperform greedy soup
- **Training Time**: Approximately 5 epochs on ImageNet2p subset

### Stability Concerns

The authors note several limitations:
- **Optimization Noise**: Results stability under optimization noise is unknown
- **Limited Testing**: Much less tested compared to the main greedy soup approach  
- **Computational Cost**: Significantly more expensive than uniform/greedy methods
- **Memory Requirements**: Requires high-memory compute nodes

Sources: [learned_bylayer.py:4-6](), [learned_bylayer.py:10]()

## Integration with Model Soups Pipeline

The learned by layer approach operates independently from the main pipeline but shares common infrastructure:

| Shared Component | Usage | Location |
|------------------|-------|----------|
| `ModelWrapper` | Model standardization | [utils.py]() |
| `maybe_dictionarize_batch` | Batch processing | [utils.py]() |
| Dataset classes | ImageNet variants | [datasets/imagenet.py]() |
| Model downloading | 72 pre-trained models | Same as main pipeline |

The approach can be viewed as an advanced alternative to the simpler uniform and greedy soup methods, trading computational efficiency for potentially better performance through learned optimization.

Sources: [learned_bylayer.py:33](), [learned_bylayer.py:147-156]()

---

# Page: WiSE-FT Implementation

# WiSE-FT Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wise-ft-example.py](wise-ft-example.py)

</details>



## Purpose and Scope

This document covers the WiSE-FT (Weight-space Ensembling of Fine-tuned models) implementation in the model-soups repository. WiSE-FT is a technique that interpolates between zero-shot and fine-tuned model weights to combine the benefits of both approaches: the in-distribution performance of fine-tuned models and the out-of-distribution robustness of zero-shot models.

The implementation provides a standalone example demonstrating the core WiSE-FT algorithm using CLIP ViT-L/14 models. For other model combination techniques like uniform and greedy soups, see [Uniform and Greedy Soups](#3.1). For the learned parameter combination approach, see [Learned by Layer Combination](#3.2).

## WiSE-FT Algorithm Overview

WiSE-FT performs linear interpolation between the parameters of a zero-shot model and a fine-tuned model using a coefficient α (alpha). The interpolated model combines the complementary strengths of both models:

- **Zero-shot models**: Better generalization and out-of-distribution robustness
- **Fine-tuned models**: Superior in-distribution performance on specific datasets

```mermaid
graph TB
    subgraph "WiSE-FT Weight Interpolation Process"
        ZeroShotModel["zero_shot_sd<br/>Zero-shot CLIP ViT-L/14<br/>Parameters"]
        FineTunedModel["ft_sd<br/>Fine-tuned CLIP ViT-L/14<br/>Parameters"]
        Alpha["args.alpha<br/>Interpolation coefficient<br/>(default: 0.75)"]
        
        InterpolationFormula["wise_ft_sd[k] = <br/>zero_shot_sd[k] * (1 - α) + <br/>ft_sd[k] * α"]
        
        WiseFTModel["wise_ft_sd<br/>Interpolated model<br/>parameters"]
        
        ZeroShotModel --> InterpolationFormula
        FineTunedModel --> InterpolationFormula  
        Alpha --> InterpolationFormula
        InterpolationFormula --> WiseFTModel
    end
```

**WiSE-FT Linear Interpolation Algorithm**

Sources: [wise-ft-example.py:69]()

## Model Download and Setup

The WiSE-FT implementation requires two pre-trained models that are downloaded from the GitHub releases:

| Model Type | Filename | Download URL | Purpose |
|------------|----------|--------------|---------|
| Zero-shot | `zero-shot-vit-l14.pt` | `v0.0.3/zero-shot-vit-l14.pt` | Provides OOD robustness baseline |
| Fine-tuned | `checkpoint-4-vit-l14.pt` | `v0.0.3/checkpoint-4-vit-l14.pt` | Provides ID performance baseline |

The download process is controlled by the `--download-models` flag and uses `wget` to fetch models from the repository releases.

```mermaid
graph LR
    subgraph "Model Download Process"
        DownloadFlag["--download-models<br/>Command line flag"]
        WgetZeroShot["wget.download()<br/>zero-shot-vit-l14.pt"]
        WgetFineTuned["wget.download()<br/>checkpoint-4-vit-l14.pt"]
        ModelLocation["args.model_location<br/>~/ssd/checkpoints/soups"]
        
        DownloadFlag --> WgetZeroShot
        DownloadFlag --> WgetFineTuned
        WgetZeroShot --> ModelLocation
        WgetFineTuned --> ModelLocation
    end
    
    subgraph "Model Loading"
        TorchLoadZero["torch.load()<br/>zero_shot_sd"]
        TorchLoadFT["torch.load()<br/>ft_sd"]
        
        ModelLocation --> TorchLoadZero
        ModelLocation --> TorchLoadFT
    end
```

**Model Download and Loading Pipeline**

Sources: [wise-ft-example.py:48-66]()

## Weight Interpolation Implementation

The core WiSE-FT algorithm is implemented as a single dictionary comprehension that performs element-wise linear interpolation between corresponding parameters:

```python
wise_ft_sd = {k : zero_shot_sd[k] * (1 - args.alpha) + ft_sd[k] * args.alpha for k in zero_shot_sd}
```

This creates a new state dictionary where each parameter is a weighted combination of the zero-shot and fine-tuned parameters. The `alpha` coefficient controls the interpolation:

- `alpha = 0.0`: Pure zero-shot model
- `alpha = 1.0`: Pure fine-tuned model  
- `alpha = 0.75` (default): 75% fine-tuned, 25% zero-shot

Sources: [wise-ft-example.py:69]()

## Evaluation Framework

The WiSE-FT example evaluates three models (zero-shot, fine-tuned, and interpolated) on two datasets to demonstrate the performance characteristics:

```mermaid
graph TB
    subgraph "Model Evaluation Loop"
        ModelSDs["[zero_shot_sd, ft_sd, wise_ft_sd]<br/>List of state dictionaries"]
        GetModelFromSD["get_model_from_sd()<br/>Convert SD to model"]
        BaseModel["base_model<br/>CLIP ViT-L/14 architecture"]
        
        DatasetClasses["[ImageNet, ImageNetR]<br/>Dataset classes"]
        DatasetInit["dataset_cls(preprocess, data_location,<br/>batch_size, workers)"]
        TestModelOnDataset["test_model_on_dataset()<br/>Accuracy evaluation"]
        
        ModelSDs --> GetModelFromSD
        BaseModel --> GetModelFromSD
        GetModelFromSD --> TestModelOnDataset
        
        DatasetClasses --> DatasetInit
        DatasetInit --> TestModelOnDataset
    end
```

**Model Evaluation Process**

The evaluation demonstrates WiSE-FT's ability to achieve:
- **Better ID performance** than zero-shot models (ImageNet: 86.0% vs 75.5%)
- **Better OOD robustness** than fine-tuned models (ImageNetR: 87.4% vs 84.3%)

Sources: [wise-ft-example.py:72-80]()

## Expected Performance Results

The WiSE-FT implementation includes expected benchmark results in the code comments:

| Model | ImageNet Accuracy | ImageNetR Accuracy |
|-------|------------------|-------------------|
| Zero-shot | 75.5% | 87.8% |
| Fine-tuned | 85.5% | 84.3% |
| WiSE-FT (α=0.75) | **86.0%** | **87.4%** |

The results show that WiSE-FT achieves:
- **0.5% improvement** over fine-tuned model on in-distribution data (ImageNet)
- **3.1% improvement** over fine-tuned model on out-of-distribution data (ImageNetR)
- Maintains **competitive performance** with zero-shot model on OOD data

Sources: [wise-ft-example.py:81-91]()

## Command Line Interface

The WiSE-FT example provides several configuration options:

| Argument | Default | Purpose |
|----------|---------|---------|
| `--data-location` | `~/data` | Root directory for datasets |
| `--model-location` | `~/ssd/checkpoints/soups` | Model download directory |
| `--download-models` | `False` | Whether to download models |
| `--alpha` | `0.75` | Interpolation coefficient |
| `--batch-size` | `256` | Evaluation batch size |
| `--workers` | `8` | DataLoader worker threads |

The `alpha` parameter is the key hyperparameter that controls the interpolation balance between zero-shot and fine-tuned models.

Sources: [wise-ft-example.py:11-43]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets.md](datasets.md)
- [datasets/__init__.py](datasets/__init__.py)

</details>



This section documents the dataset acquisition, organization, and integration infrastructure used throughout the model soups evaluation pipeline. The dataset management system handles multiple ImageNet variants and robustness evaluation datasets required for comprehensive model evaluation.

For information about the actual evaluation process using these datasets, see [Individual Model Evaluation](#2.2). For details about the specific dataset implementations and class mappings, see [Dataset Classes and Implementations](#4.2).

## Dataset Ecosystem Overview

The dataset management system provides a standardized interface for accessing seven different datasets used in model soups evaluation, spanning in-distribution performance testing and out-of-distribution robustness evaluation.

### Dataset Architecture

```mermaid
graph TB
    subgraph "Data Storage Layer"
        DataLocation["DATA_LOCATION<br/>~/data"]
        ImageNetDir["imagenet/<br/>train/, val/"]
        ImageNetV2Dir["imagenetv2-matched-frequency-format-val/"]
        ImageNetADir["imagenet-a/"]
        ImageNetRDir["imagenet-r/"]
        SketchDir["sketch/"]
        ObjectNetDir["objectnet-1.0/"]
    end
    
    subgraph "Dataset Classes Layer"
        ImageNetClass["ImageNet"]
        ImageNetV2Class["ImageNetV2"]
        ImageNetAClass["ImageNetA<br/>ImageNetAValClasses"]
        ImageNetRClass["ImageNetR<br/>ImageNetRValClasses"]
        SketchClass["ImageNetSketch"]
        ObjectNetClass["ObjectNet<br/>ObjectNetValClasses"]
    end
    
    subgraph "Evaluation Categories"
        InDist["In-Distribution<br/>ImageNet"]
        OODRobust["OOD Robustness<br/>ImageNetV2, ImageNetA,<br/>ImageNetR"]
        Abstract["Abstract Representations<br/>ImageNetSketch"]
        RealWorld["Real-world<br/>ObjectNet"]
    end
    
    DataLocation --> ImageNetDir
    DataLocation --> ImageNetV2Dir
    DataLocation --> ImageNetADir
    DataLocation --> ImageNetRDir
    DataLocation --> SketchDir
    DataLocation --> ObjectNetDir
    
    ImageNetDir --> ImageNetClass
    ImageNetV2Dir --> ImageNetV2Class
    ImageNetADir --> ImageNetAClass
    ImageNetRDir --> ImageNetRClass
    SketchDir --> SketchClass
    ObjectNetDir --> ObjectNetClass
    
    ImageNetClass --> InDist
    ImageNetV2Class --> OODRobust
    ImageNetAClass --> OODRobust
    ImageNetRClass --> OODRobust
    SketchClass --> Abstract
    ObjectNetClass --> RealWorld
```

Sources: [datasets.md:1-69](), [datasets/__init__.py:1-9]()

## Dataset Categories and Evaluation Purpose

The dataset management system organizes datasets into specific evaluation categories, each serving a distinct purpose in assessing model performance and robustness.

| Dataset | Type | Purpose | Classes | Source |
|---------|------|---------|---------|---------|
| ImageNet | In-distribution | Base performance evaluation | 1000 | image-net.org |
| ImageNetV2 | OOD Robustness | Distribution shift testing | 1000 | Matched frequency variant |
| ImageNet-A | OOD Robustness | Adversarial examples | 200 | Natural adversarial examples |
| ImageNet-R | OOD Robustness | Renditions testing | 200 | Artistic renditions |
| ImageNet Sketch | Abstract | Sketch representations | 1000 | Hand-drawn sketches |
| ObjectNet | Real-world | Real-world bias testing | Variable | Unbiased real-world images |

Sources: [datasets.md:10-51]()

## Dataset Classes Implementation Structure

The Python dataset classes provide a unified interface for accessing different evaluation datasets, with specialized handling for class mappings and validation sets.

### Dataset Class Hierarchy

```mermaid
graph TB
    subgraph "datasets/__init__.py"
        InitFile["from .imagenet import *<br/>from .imagenetv2 import ImageNetV2<br/>from .imagenet_a import ImageNetAValClasses, ImageNetA<br/>from .imagenet_r import ImageNetRValClasses, ImageNetR<br/>from .objectnet import ObjectNetValClasses, ObjectNet<br/>from .imagenet_sketch import ImageNetSketch"]
    end
    
    subgraph "Base Implementations"
        ImageNetModule["imagenet.py<br/>Base ImageNet classes"]
        ImageNetV2Module["imagenetv2.py<br/>ImageNetV2 class"]
        ImageNetAModule["imagenet_a.py<br/>ImageNetA, ImageNetAValClasses"]
        ImageNetRModule["imagenet_r.py<br/>ImageNetR, ImageNetRValClasses"]
        ObjectNetModule["objectnet.py<br/>ObjectNet, ObjectNetValClasses"]
        SketchModule["imagenet_sketch.py<br/>ImageNetSketch class"]
    end
    
    subgraph "Class Categories"
        BaseClasses["Base Dataset Classes<br/>Standard PyTorch Dataset interface"]
        ValClasses["Validation Class Mappings<br/>*ValClasses for class subset handling"]
    end
    
    InitFile --> ImageNetModule
    InitFile --> ImageNetV2Module
    InitFile --> ImageNetAModule
    InitFile --> ImageNetRModule
    InitFile --> ObjectNetModule
    InitFile --> SketchModule
    
    ImageNetAModule --> ValClasses
    ImageNetRModule --> ValClasses
    ObjectNetModule --> ValClasses
    
    ImageNetModule --> BaseClasses
    ImageNetV2Module --> BaseClasses
    ImageNetAModule --> BaseClasses
    ImageNetRModule --> BaseClasses
    ObjectNetModule --> BaseClasses
    SketchModule --> BaseClasses
```

Sources: [datasets/__init__.py:1-9]()

## Data Acquisition Workflow

The dataset acquisition process follows a standardized workflow documented in the datasets configuration file, with specific download commands and directory structure requirements.

### Acquisition Process Flow

```mermaid
flowchart TD
    subgraph "Setup Phase"
        ExportData["export DATA_LOCATION=~/data<br/>cd $DATA_LOCATION"]
    end
    
    subgraph "Download Commands"
        WgetA["wget imagenet-a.tar<br/>tar xvf imagenet-a.tar"]
        WgetR["wget imagenet-r.tar<br/>tar xvf imagenet-r.tar"]
        WgetV2["wget imagenetv2-matched-frequency.tar.gz<br/>tar -xvf imagenetv2-matched-frequency.tar.gz"]
        WgetObj["wget objectnet-1.0.zip<br/>unzip objectnet-1.0.zip"]
        ManualSketch["Manual download:<br/>Google Drive or Kaggle"]
        ManualImageNet["Manual download:<br/>image-net.org"]
    end
    
    subgraph "Verification"
        LSCheck["ls command verification:<br/>imagenet/, imagenetv2-matched-frequency-format-val/,<br/>imagenet-r/, imagenet-a/, sketch/, objectnet-1.0/"]
    end
    
    ExportData --> WgetA
    ExportData --> WgetR
    ExportData --> WgetV2
    ExportData --> WgetObj
    ExportData --> ManualSketch
    ExportData --> ManualImageNet
    
    WgetA --> LSCheck
    WgetR --> LSCheck
    WgetV2 --> LSCheck
    WgetObj --> LSCheck
    ManualSketch --> LSCheck
    ManualImageNet --> LSCheck
```

Sources: [datasets.md:3-69]()

## Directory Structure and Organization

The dataset management system expects a specific directory structure under the `DATA_LOCATION` environment variable, with standardized naming conventions for each dataset.

### Expected Directory Layout

```mermaid
graph TB
    subgraph "DATA_LOCATION (~data/)"
        Root["DATA_LOCATION/"]
        
        subgraph "ImageNet Variants"
            ImageNet["imagenet/<br/>├── train/<br/>└── val/"]
            ImageNetV2["imagenetv2-matched-frequency-format-val/"]
            ImageNetA["imagenet-a/"]
            ImageNetR["imagenet-r/"]
            Sketch["sketch/<br/>(imagenet-sketch)"]
        end
        
        subgraph "Other Datasets"
            ObjectNet["objectnet-1.0/<br/>├── images/<br/>├── mappings/<br/>└── metadata/"]
        end
        
        Root --> ImageNet
        Root --> ImageNetV2
        Root --> ImageNetA
        Root --> ImageNetR
        Root --> Sketch
        Root --> ObjectNet
    end
```

The directory structure follows specific naming conventions required by the dataset classes, with `DATA_LOCATION` serving as the root directory for all evaluation datasets.

Sources: [datasets.md:55-68]()

---

# Page: Dataset Acquisition

# Dataset Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets.md](datasets.md)

</details>



## Purpose and Scope

This document provides step-by-step instructions for downloading and setting up all datasets required for model-soups experiments. The dataset acquisition process is essential for reproducing the paper's robustness evaluations across multiple ImageNet variants and out-of-distribution datasets.

For information about the dataset classes that wrap these downloaded datasets, see [Dataset Classes and Implementations](#4.2). For details on specific ImageNet variant implementations, see [ImageNet Variants](#4.3). For ObjectNet-specific integration details, see [ObjectNet Integration](#4.4).

## Required Datasets Overview

The model-soups evaluation framework requires seven datasets that test both in-distribution performance and out-of-distribution robustness:

| Dataset | Type | Purpose | Size |
|---------|------|---------|------|
| ImageNet | In-distribution | Primary evaluation dataset | ~150GB |
| ImageNet-V2 | Near-distribution | Distribution shift evaluation | ~1GB |
| ImageNet-R | Out-of-distribution | Robustness evaluation | ~2GB |
| ImageNet-A | Adversarial | Adversarial robustness | ~500MB |
| ImageNet-Sketch | Abstract | Style transfer robustness | ~1GB |
| ObjectNet | Real-world | Real-world distribution shift | ~50GB |

**Sources:** [datasets.md:10-69]()

## Dataset Acquisition Workflow

```mermaid
flowchart TD
    SetupEnv[Setup_Environment]
    SetLocation["export DATA_LOCATION=~/data"]
    CreateDir["cd $DATA_LOCATION"]
    
    subgraph Downloads["Dataset Downloads"]
        ImageNetA["ImageNet-A<br/>wget + tar"]
        ImageNetR["ImageNet-R<br/>wget + tar"] 
        ImageNetSketch["ImageNet-Sketch<br/>Manual download"]
        ImageNetV2["ImageNet-V2<br/>wget + tar"]
        ObjectNet["ObjectNet<br/>wget + unzip"]
        ImageNet["ImageNet<br/>Manual download"]
    end
    
    subgraph Verification["Verification"]
        CheckLS["ls command"]
        ValidateStructure["Validate directory structure"]
    end
    
    SetupEnv --> SetLocation
    SetLocation --> CreateDir
    CreateDir --> Downloads
    
    Downloads --> CheckLS
    CheckLS --> ValidateStructure
    
    subgraph ExpectedStructure["Expected Directory Structure"]
        ImageNetDir["imagenet/"]
        ImageNetV2Dir["imagenetv2-matched-frequency-format-val/"]
        ImageNetRDir["imagenet-r/"]
        ImageNetADir["imagenet-a/"]
        SketchDir["sketch/"]
        ObjectNetDir["objectnet-1.0/"]
    end
    
    ValidateStructure --> ExpectedStructure
```

**Sources:** [datasets.md:1-69]()

## Environment Setup

Before downloading datasets, set up the data location environment variable:

```bash
export DATA_LOCATION=~/data
cd $DATA_LOCATION
```

The `DATA_LOCATION` variable defines where all datasets will be stored and is referenced throughout the codebase for dataset loading.

**Sources:** [datasets.md:6-8]()

## Individual Dataset Download Instructions

### ImageNet-A (Adversarial Examples)

ImageNet-A contains adversarial examples that are difficult for models to classify correctly.

```bash
wget https://people.eecs.berkeley.edu/~hendrycks/imagenet-a.tar
tar xvf imagenet-a.tar
rm imagenet-a.tar
```

**Sources:** [datasets.md:10-16]()

### ImageNet-R (Robustness Dataset)

ImageNet-R tests model robustness against distribution shifts and style variations.

```bash
wget https://people.eecs.berkeley.edu/~hendrycks/imagenet-r.tar
tar xvf imagenet-r.tar
rm imagenet-r.tar
```

**Sources:** [datasets.md:18-24]()

### ImageNet-Sketch (Abstract Sketches)

ImageNet-Sketch contains sketch-style versions of ImageNet images for style robustness evaluation. This dataset requires manual download:

- **Google Drive:** https://drive.google.com/open?id=1Mj0i5HBthqH1p_yeXzsg22gZduvgoNeA
- **Kaggle:** https://www.kaggle.com/wanghaohan/imagenetsketch

After downloading, extract to a directory named `sketch`.

**Sources:** [datasets.md:26-30]()

### ImageNet-V2 (Distribution Shift)

ImageNet-V2 provides a test set with similar distribution to ImageNet but collected at a different time.

```bash
wget https://s3-us-west-2.amazonaws.com/imagenetv2public/imagenetv2-matched-frequency.tar.gz
tar -xvf imagenetv2-matched-frequency.tar.gz
rm imagenetv2-matched-frequency.tar.gz
```

**Sources:** [datasets.md:32-38]()

### ObjectNet (Real-world Objects)

ObjectNet contains real-world images with different poses, lighting, and backgrounds from ImageNet.

```bash
wget https://objectnet.dev/downloads/objectnet-1.0.zip
unzip objectnet-1.0.zip
rm objectnet-1.0.zip
```

**Sources:** [datasets.md:40-46]()

### ImageNet (Primary Dataset)

ImageNet is the primary evaluation dataset and requires manual download from the official source:

- **Download:** https://www.image-net.org/download.php
- **Formatting:** Use PyTorch formatting script: https://github.com/pytorch/examples/blob/main/imagenet/extract_ILSVRC.sh

The formatted ImageNet dataset should contain `train` and `val` subfolders.

**Sources:** [datasets.md:48-51]()

## Dataset Organization Structure

```mermaid
graph TD
    DataLocation["$DATA_LOCATION<br/>(~/data)"]
    
    subgraph InDistribution["In-Distribution"]
        ImageNetMain["imagenet/<br/>train/, val/"]
    end
    
    subgraph NearDistribution["Near-Distribution"]
        ImageNetV2["imagenetv2-matched-frequency-format-val/<br/>Matched frequency test set"]
    end
    
    subgraph OutOfDistribution["Out-of-Distribution"]
        ImageNetR["imagenet-r/<br/>Robustness variants"]
        ImageNetA["imagenet-a/<br/>Adversarial examples"]
        Sketch["sketch/<br/>Sketch-style images"]
    end
    
    subgraph RealWorld["Real-World"]
        ObjectNet["objectnet-1.0/<br/>Real-world objects"]
    end
    
    DataLocation --> InDistribution
    DataLocation --> NearDistribution  
    DataLocation --> OutOfDistribution
    DataLocation --> RealWorld
```

**Sources:** [datasets.md:62-68]()

## Verification Process

After downloading all datasets, verify the directory structure by running:

```bash
cd $DATA_LOCATION
ls
```

The expected output should include all required directories:

```bash
imagenet                                    # containing train and val subfolders
imagenetv2-matched-frequency-format-val
imagenet-r
imagenet-a
sketch                                      # imagenet-sketch
objectnet-1.0
```

This verification ensures all datasets are properly downloaded and named correctly for the dataset loading classes to find them.

**Sources:** [datasets.md:53-68]()

## Storage Requirements

Plan for approximately **200-250GB** of total storage space for all datasets:

- ImageNet: ~150GB (largest dataset)
- ObjectNet: ~50GB 
- Other variants: ~10GB combined

Ensure sufficient disk space before beginning the download process, as some downloads are quite large and may fail if storage runs out during extraction.

**Sources:** [datasets.md:1-69]()

---

# Page: Dataset Classes and Implementations

# Dataset Classes and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/__init__.py](datasets/__init__.py)
- [datasets/common.py](datasets/common.py)
- [datasets/imagenet.py](datasets/imagenet.py)
- [learned_bylayer.py](learned_bylayer.py)

</details>



This document covers the dataset classes and implementations used throughout the model-soups repository for loading and preprocessing various ImageNet variants and evaluation datasets. These classes provide a standardized interface for accessing different datasets while handling their specific requirements for robustness evaluation.

For information about dataset acquisition and setup, see [Dataset Acquisition](#4.1). For details about specific ImageNet variants used in evaluation, see [ImageNet Variants](#4.3).

## Core Dataset Architecture

The repository implements a hierarchical dataset class structure centered around the base `ImageNet` class, with specialized subclasses handling different dataset variants and sampling strategies.

**Dataset Class Hierarchy**
```mermaid
classDiagram
    class ImageNet {
        +preprocess
        +location
        +batch_size
        +num_workers
        +classnames
        +populate_train()
        +populate_test()
        +get_test_path()
        +get_train_sampler()
        +get_test_sampler()
        +name()
    }
    
    class ImageNetTrain {
        +get_test_dataset()
    }
    
    class ImageNetSubsample {
        +class_sublist_mask
        +get_class_sublist_and_mask()
        +project_logits()
    }
    
    class ImageNetSubsampleValClasses {
        +get_test_sampler()
        +project_labels()
        +project_logits()
    }
    
    class ImageNet98p {
        +get_train_sampler()
    }
    
    class ImageNet2p {
        +get_train_sampler()
    }
    
    class ImageNet2pShuffled {
        +get_train_sampler()
    }
    
    ImageNet <|-- ImageNetTrain
    ImageNet <|-- ImageNetSubsample
    ImageNet <|-- ImageNetSubsampleValClasses
    ImageNet <|-- ImageNet98p
    ImageNet <|-- ImageNet2p
    ImageNet <|-- ImageNet2pShuffled
```

The base `ImageNet` class [datasets/imagenet.py:9-74]() provides the foundational dataset interface with methods for:
- `populate_train()` - Sets up training data loader with appropriate samplers
- `populate_test()` - Creates test data loader for evaluation
- `get_test_path()` - Resolves test dataset directory paths
- `name()` - Returns dataset identifier string

**Sources:** [datasets/imagenet.py:9-177]()

## Dataset Variant Implementations

### ImageNet Base and Training Variants

The `ImageNet` class [datasets/imagenet.py:9-74]() serves as the foundation, implementing standard ImageNet loading with configurable preprocessing, batch sizes, and worker processes. It handles both training and validation splits through separate loader initialization.

The `ImageNetTrain` variant [datasets/imagenet.py:75-78]() extends the base class specifically for training-only scenarios by disabling test dataset population.

### Subset and Sampling Variants

**ImageNet Data Split Classes**
```mermaid
flowchart TD
    FullDataset["ImageNet Full Dataset<br/>~1.3M training images"]
    
    subgraph "Split Creation"
        IdxFile["imagenet_98_idxs.npy<br/>Binary index array"]
        
        ImageNet98p["ImageNet98p<br/>98% split for training"]
        ImageNet2p["ImageNet2p<br/>2% split for validation"]
        ImageNet2pShuffled["ImageNet2pShuffled<br/>2% split shuffled"]
    end
    
    subgraph "Sampling Strategy"
        SubsetSampler_98["SubsetSampler<br/>(1-idxs) indices"]
        SubsetSampler_2["SubsetSampler<br/>idxs indices"]
        SubsetRandomSampler["SubsetRandomSampler<br/>idxs indices shuffled"]
    end
    
    FullDataset --> IdxFile
    IdxFile --> ImageNet98p
    IdxFile --> ImageNet2p
    IdxFile --> ImageNet2pShuffled
    
    ImageNet98p --> SubsetSampler_98
    ImageNet2p --> SubsetSampler_2
    ImageNet2pShuffled --> SubsetRandomSampler
```

The sampling variants use a pre-computed index file `imagenet_98_idxs.npy` to create consistent train/validation splits:

- `ImageNet98p` [datasets/imagenet.py:126-151]() uses 98% of data for training via `SubsetRandomSampler`
- `ImageNet2p` [datasets/imagenet.py:153-163]() uses 2% for validation via `SubsetSampler`  
- `ImageNet2pShuffled` [datasets/imagenet.py:165-177]() uses 2% with shuffling via `SubsetRandomSampler`

### Class Subset Variants

The `ImageNetSubsample` and `ImageNetSubsampleValClasses` classes [datasets/imagenet.py:88-124]() provide functionality for working with dataset subsets by implementing:

- `get_class_sublist_and_mask()` - Abstract method for defining class subsets
- `project_logits()` - Maps model outputs to subset class space
- `project_labels()` - Converts full labels to subset indices

The `project_logits()` utility function [datasets/imagenet.py:80-86]() handles logit projection for both single tensors and lists of tensors.

**Sources:** [datasets/imagenet.py:80-177]()

## Dataset Utility Classes

### Custom Samplers and Data Loaders

The repository implements custom sampling utilities in [datasets/common.py:1-37]():

**Utility Class Architecture**
```mermaid
classDiagram
    class SubsetSampler {
        +indices
        +__iter__()
        +__len__()
    }
    
    class ImageFolderWithPaths {
        +__getitem__()
        -returns dict with images, labels, image_paths
    }
    
    class Sampler {
        <<torchvision>>
    }
    
    class ImageFolder {
        <<torchvision>>
    }
    
    Sampler <|-- SubsetSampler
    ImageFolder <|-- ImageFolderWithPaths
```

The `SubsetSampler` [datasets/common.py:16-24]() provides deterministic sampling from specific indices, while `ImageFolderWithPaths` [datasets/common.py:26-37]() extends torchvision's `ImageFolder` to include file paths in the returned batch dictionary.

**Sources:** [datasets/common.py:1-37]()

## Integration with Evaluation Pipeline

### Dataset Usage in Model Evaluation

The dataset classes integrate with the broader evaluation system through standardized interfaces:

**Dataset Integration Flow**
```mermaid
flowchart LR
    subgraph "Dataset Classes"
        ImageNet_cls["ImageNet"]
        ImageNet2pShuffled_cls["ImageNet2pShuffled"]
        ImageNetV2_cls["ImageNetV2"]
        ObjectNet_cls["ObjectNet"]
    end
    
    subgraph "Evaluation Components"
        ModelWrapper_cls["ModelWrapper"]
        test_model_fn["test_model_on_dataset()"]
        maybe_dict_fn["maybe_dictionarize_batch()"]
    end
    
    subgraph "Pipeline Usage"
        main_py["main.py evaluation"]
        learned_bylayer_py["learned_bylayer.py training"]
    end
    
    ImageNet_cls --> test_model_fn
    ImageNet2pShuffled_cls --> learned_bylayer_py
    ImageNetV2_cls --> main_py
    ObjectNet_cls --> main_py
    
    test_model_fn --> maybe_dict_fn
    ModelWrapper_cls --> test_model_fn
    
    learned_bylayer_py --> ModelWrapper_cls
    main_py --> test_model_fn
```

### Batch Processing Interface

All dataset classes return batches in a standardized dictionary format processed by `maybe_dictionarize_batch()` from utils, containing:
- `'images'` - Preprocessed image tensors
- `'labels'` - Ground truth class indices  
- `'image_paths'` - File paths (when using `ImageFolderWithPaths`)

This consistent interface allows the same evaluation code to work across all dataset variants without modification.

**Sources:** [datasets/__init__.py:1-9](), [learned_bylayer.py:31-33](), [learned_bylayer.py:161-162]()

## Available Dataset Imports

The complete set of available dataset classes is exposed through the package `__init__.py` [datasets/__init__.py:4-9]():

| Dataset Class | Purpose | Key Features |
|---------------|---------|--------------|
| `ImageNet` | Standard ImageNet evaluation | Full dataset, configurable preprocessing |
| `ImageNetV2` | Distribution shift evaluation | Matched test distribution |
| `ImageNetA` / `ImageNetAValClasses` | Adversarial robustness | Natural adversarial examples |
| `ImageNetR` / `ImageNetRValClasses` | Rendition robustness | Artistic renditions and cartoons |
| `ObjectNet` / `ObjectNetValClasses` | Real-world robustness | Novel viewpoints and contexts |
| `ImageNetSketch` | Sketch robustness | Hand-drawn sketches |
| `ImageNet2p` / `ImageNet2pShuffled` | Training data splits | Small validation subsets |
| `ImageNet98p` | Training data splits | Large training subsets |

**Sources:** [datasets/__init__.py:1-9]()

---

# Page: ImageNet Variants

# ImageNet Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/imagenet_a.py](datasets/imagenet_a.py)
- [datasets/imagenet_r.py](datasets/imagenet_r.py)
- [datasets/imagenet_sketch.py](datasets/imagenet_sketch.py)
- [datasets/imagenetv2.py](datasets/imagenetv2.py)

</details>



This page documents the ImageNet dataset variants implemented in the model-soups repository for out-of-distribution robustness evaluation. These variants are used to test how well model soups generalize beyond the standard ImageNet validation set.

For information about the base ImageNet dataset implementation, see [Dataset Classes and Implementations](#4.2). For dataset acquisition instructions, see [Dataset Acquisition](#4.1).

## Overview

The repository implements four ImageNet variants that serve as robustness benchmarks for evaluating model performance on out-of-distribution data:

```mermaid
graph TB
    subgraph "Base Classes"
        ImageNet["ImageNet<br/>Base implementation"]
        ImageNetSubsample["ImageNetSubsample<br/>Class filtering support"]
        ImageNetSubsampleValClasses["ImageNetSubsampleValClasses<br/>Validation class filtering"]
    end
    
    subgraph "ImageNet Variants"
        ImageNetA["ImageNetA<br/>Adversarial examples<br/>200 classes"]
        ImageNetR["ImageNetR<br/>Renditions/artistic<br/>200 classes"]
        ImageNetSketch["ImageNetSketch<br/>Sketch drawings<br/>1000 classes"]
        ImageNetV2["ImageNetV2<br/>New test set<br/>1000 classes"]
    end
    
    subgraph "Validation Variants" 
        ImageNetAVal["ImageNetAValClasses<br/>Validation filtering"]
        ImageNetRVal["ImageNetRValClasses<br/>Validation filtering"]
    end
    
    ImageNet --> ImageNetSubsample
    ImageNet --> ImageNetSubsampleValClasses
    ImageNet --> ImageNetSketch
    ImageNet --> ImageNetV2
    
    ImageNetSubsample --> ImageNetA
    ImageNetSubsample --> ImageNetR
    ImageNetSubsampleValClasses --> ImageNetAVal  
    ImageNetSubsampleValClasses --> ImageNetRVal
    
    ImageNetA -.-> ImageNetAVal
    ImageNetR -.-> ImageNetRVal
```

Sources: [datasets/imagenet_a.py:1-41](), [datasets/imagenet_r.py:1-39](), [datasets/imagenet_sketch.py:1-11](), [datasets/imagenetv2.py:1-21]()

## ImageNet-A (Adversarial)

ImageNet-A contains adversarial examples that are natural images misclassified by ResNet models. The dataset focuses on 200 classes that are particularly challenging for standard ImageNet-trained models.

### Implementation Details

The `ImageNetA` class extends `ImageNetSubsample` and uses a hardcoded list of 200 class indices:

```mermaid
graph LR
    subgraph "ImageNet-A Implementation"
        ClassSublist["CLASS_SUBLIST<br/>200 adversarial classes<br/>Lines 9-26"]
        ClassMask["CLASS_SUBLIST_MASK<br/>Boolean mask for 1000 classes<br/>Line 27"]
        ImageNetAClass["ImageNetA<br/>Main dataset class<br/>Lines 35-40"]
        ValClass["ImageNetAValClasses<br/>Validation variant<br/>Lines 30-32"]
    end
    
    ClassSublist --> ClassMask
    ClassSublist --> ImageNetAClass
    ClassSublist --> ValClass
    
    ImageNetAClass --> GetTestPath["get_test_path()<br/>Returns imagenet-a directory"]
```

The class filtering mechanism works by:
1. Defining `CLASS_SUBLIST` with 200 specific ImageNet class indices [datasets/imagenet_a.py:9-26]()
2. Creating `CLASS_SUBLIST_MASK` as a boolean mask for all 1000 ImageNet classes [datasets/imagenet_a.py:27]()
3. Implementing `get_class_sublist_and_mask()` to return these values [datasets/imagenet_a.py:31-32](), [datasets/imagenet_a.py:36-37]()
4. Overriding `get_test_path()` to point to the `imagenet-a` directory [datasets/imagenet_a.py:39-40]()

Sources: [datasets/imagenet_a.py:9-41]()

## ImageNet-R (Renditions)

ImageNet-R contains artistic renditions of ImageNet classes, including paintings, cartoons, and other non-photographic representations. Like ImageNet-A, it uses 200 classes but with a different subset focused on classes with good artistic representations.

### Implementation Details

The `ImageNetR` class follows the same pattern as ImageNet-A but with a different class subset:

| Component | ImageNet-A | ImageNet-R |
|-----------|------------|------------|
| Class count | 200 | 200 |
| Class selection | Adversarial examples | Artistic renditions |
| Directory name | `imagenet-a` | `imagenet-r` |
| Class list lines | 9-26 | 9-26 |

The key differences are:
- Different `CLASS_SUBLIST` values optimized for artistic content [datasets/imagenet_r.py:9-26]()
- Test path points to `imagenet-r` directory [datasets/imagenet_r.py:38-39]()

Sources: [datasets/imagenet_r.py:9-39]()

## ImageNet Sketch

ImageNet Sketch contains sketch drawings of ImageNet classes, using all 1000 original ImageNet classes rather than a subset.

### Implementation Architecture

```mermaid
graph TB
    subgraph "ImageNet Sketch Structure"
        BaseImageNet["ImageNet<br/>Base class"]
        ImageNetSketchClass["ImageNetSketch<br/>Sketch variant"]
        PopulateTrain["populate_train()<br/>Empty implementation<br/>Line 6-7"]
        GetTestPath["get_test_path()<br/>Returns sketch directory<br/>Line 9-10"]
    end
    
    BaseImageNet --> ImageNetSketchClass
    ImageNetSketchClass --> PopulateTrain
    ImageNetSketchClass --> GetTestPath
```

The implementation is minimal because sketches are only used for testing:
- `populate_train()` is empty since no training data is provided [datasets/imagenet_sketch.py:6-7]()
- `get_test_path()` returns the `sketch` subdirectory [datasets/imagenet_sketch.py:9-10]()

Sources: [datasets/imagenet_sketch.py:1-11]()

## ImageNetV2

ImageNetV2 provides a new test set collected with the same methodology as the original ImageNet validation set, designed to measure progress on ImageNet without overfitting to the specific validation set.

### Custom Dataset Implementation

ImageNetV2 uses the external `imagenetv2_pytorch` library but wraps it with a custom class to provide image paths:

```mermaid
graph TB
    subgraph "ImageNetV2 Architecture"
        ExternalLib["ImageNetV2Dataset<br/>From imagenetv2_pytorch"]
        CustomWrapper["ImageNetV2DatasetWithPaths<br/>Adds image paths<br/>Lines 7-16"]
        ImageNetV2Class["ImageNetV2<br/>Main class<br/>Lines 18-20"]
        GetItemMethod["__getitem__()<br/>Returns dict with paths<br/>Lines 8-16"]
    end
    
    ExternalLib --> CustomWrapper
    CustomWrapper --> ImageNetV2Class
    CustomWrapper --> GetItemMethod
    
    GetItemMethod --> ReturnDict["Returns:<br/>- images<br/>- labels<br/>- image_paths"]
```

The custom `__getitem__` method returns a dictionary with:
- `images`: The transformed image [datasets/imagenetv2.py:11]()
- `labels`: The class label extracted from parent directory name [datasets/imagenetv2.py:9]()  
- `image_paths`: The full file path as string [datasets/imagenetv2.py:15]()

Sources: [datasets/imagenetv2.py:1-21]()

## Class Subsetting Mechanism

For ImageNet-A and ImageNet-R, the class subsetting is handled through a common pattern inherited from `ImageNetSubsample`:

```mermaid
graph LR
    subgraph "Class Filtering Process"
        FullImageNet["Full ImageNet<br/>1000 classes"]
        ClassSublist["CLASS_SUBLIST<br/>200 selected indices"]
        BooleanMask["CLASS_SUBLIST_MASK<br/>1000 boolean values"]
        FilteredDataset["Filtered Dataset<br/>200 classes only"]
    end
    
    FullImageNet --> ClassSublist
    ClassSublist --> BooleanMask
    BooleanMask --> FilteredDataset
    
    ClassSublist -.-> SelectionCriteria["Selection Criteria:<br/>- ImageNet-A: Adversarial<br/>- ImageNet-R: Renditions"]
```

The boolean mask creation follows this pattern:
```python
CLASS_SUBLIST_MASK = [(i in CLASS_SUBLIST) for i in range(1000)]
```

This creates a mask where `True` indicates the class at index `i` should be included in the subset [datasets/imagenet_a.py:27](), [datasets/imagenet_r.py:27]().

Sources: [datasets/imagenet_a.py:27](), [datasets/imagenet_r.py:27]()

---

# Page: ObjectNet Integration

# ObjectNet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/get_objectnet_classnames.py](datasets/get_objectnet_classnames.py)
- [datasets/objectnet.py](datasets/objectnet.py)
- [datasets/objectnet_beta_metadata/folder_to_objectnet_label.json](datasets/objectnet_beta_metadata/folder_to_objectnet_label.json)

</details>



## Purpose and Scope

This document covers the ObjectNet dataset integration within the model-soups repository, specifically how ObjectNet is used for out-of-distribution robustness evaluation. ObjectNet is a real-world object recognition dataset that contains 113 object classes photographed in natural contexts, making it challenging for models trained on standard ImageNet data.

For information about other dataset implementations in the system, see [Dataset Classes and Implementations](#4.2). For ImageNet-specific variants, see [ImageNet Variants](#4.3).

## ObjectNet Dataset Overview

ObjectNet serves as a key evaluation benchmark for testing model robustness beyond standard ImageNet validation. The dataset presents objects in natural, uncontrolled environments with variations in viewpoint, context, and lighting that differ significantly from ImageNet's clean, centered object presentations.

The integration handles two main versions:
- **ObjectNet 1.0**: The standard release with 113 object classes
- **ObjectNet Beta**: An earlier version with different metadata structure

**Key Characteristics:**
- 113 object classes (subset of ImageNet's 1000 classes)
- Real-world context and viewpoint variations
- Requires special preprocessing (border cropping)
- Needs logit projection from 1000-class to 113-class predictions

Sources: [datasets/objectnet.py:1-202]()

## Metadata Management System

ObjectNet integration relies on a complex metadata system that maps between ObjectNet classes, ImageNet classes, and folder structures. This system handles the translation between different class nomenclatures and indices.

### Metadata Structure Diagram

```mermaid
graph TB
    subgraph "ObjectNet Metadata Files"
        FolderMap["folder_to_objectnet_label.json<br/>Maps folder names to ObjectNet labels"]
        ObjectNetMap["objectnet_to_imagenet_1k.json<br/>Maps ObjectNet classes to ImageNet classes"]
        ImageNetMap["imagenet_to_labels.json<br/>Maps ImageNet labels to indices"]
        PyTorchMap["pytorch_to_imagenet_2012_id.json<br/>PyTorch to ImageNet ID mapping"]
    end
    
    subgraph "Processing Functions"
        GetMetadata["get_metadata(is_beta)<br/>Loads and processes metadata"]
        FolderToIds["folder_to_ids<br/>Folder to ImageNet ID mapping"]
        ClassSublist["class_sublist<br/>List of valid ImageNet indices"]
        ClassnameMap["classname_map<br/>Reverse mapping for class names"]
    end
    
    FolderMap --> GetMetadata
    ObjectNetMap --> GetMetadata
    ImageNetMap --> GetMetadata
    PyTorchMap --> GetMetadata
    
    GetMetadata --> FolderToIds
    GetMetadata --> ClassSublist
    GetMetadata --> ClassnameMap
```

### Metadata Processing Logic

The `get_metadata()` function processes these mappings through several steps:

1. **Load folder mappings**: Maps ObjectNet folder names to human-readable labels
2. **Load class mappings**: Maps ObjectNet classes to corresponding ImageNet classes (many-to-many relationship)
3. **Generate index mappings**: Creates numerical indices for efficient lookup
4. **Create class sublists**: Builds lists of valid ImageNet indices that correspond to ObjectNet classes

Sources: [datasets/objectnet.py:16-51](), [datasets/get_objectnet_classnames.py:1-30]()

## Dataset Class Hierarchy

The ObjectNet implementation uses a class hierarchy that extends the base ImageNet dataset class to handle ObjectNet-specific requirements.

### Class Hierarchy Diagram

```mermaid
graph TB
    ImageNet["ImageNet<br/>(Base dataset class)"]
    
    subgraph "ObjectNet Base Classes"
        ObjectNetBase["ObjectNetBase<br/>Core ObjectNet functionality"]
        ObjectNetBetaValClassesBase["ObjectNetBetaValClassesBase<br/>Validation subset handling"]
    end
    
    subgraph "Concrete Implementations"
        ObjectNet["ObjectNet<br/>Standard ObjectNet dataset"]
        ObjectNetBeta["ObjectNetBeta<br/>Beta version dataset"]
        ObjectNetValClasses["ObjectNetValClasses<br/>Validation subset (standard)"]
        ObjectNetBetaValClasses["ObjectNetBetaValClasses<br/>Validation subset (beta)"]
    end
    
    subgraph "Helper Classes"
        ObjectNetDataset["ObjectNetDataset<br/>Custom ImageFolder implementation"]
    end
    
    ImageNet --> ObjectNetBase
    ObjectNetBase --> ObjectNet
    ObjectNetBase --> ObjectNetBeta
    ObjectNetBase --> ObjectNetBetaValClassesBase
    ObjectNetBetaValClassesBase --> ObjectNetValClasses
    ObjectNetBetaValClassesBase --> ObjectNetBetaValClasses
    
    ObjectNetDataset -.-> ObjectNet
    ObjectNetDataset -.-> ObjectNetBeta
```

### Key Class Responsibilities

| Class | Primary Responsibility | Key Methods |
|-------|----------------------|-------------|
| `ObjectNetBase` | Core ObjectNet functionality, metadata handling | `project_logits()`, `scatter_weights()` |
| `ObjectNetDataset` | Custom data loading with label mapping | `__getitem__()` with path-based labeling |
| `ObjectNetBetaValClassesBase` | Validation subset sampling | `get_test_sampler()`, `project_labels()` |

Sources: [datasets/objectnet.py:92-202]()

## Logit Projection and Evaluation

A critical component of ObjectNet integration is the logit projection system that translates predictions from 1000-class ImageNet models to 113-class ObjectNet predictions.

### Logit Projection Flow

```mermaid
flowchart LR
    subgraph "Model Output"
        ImageNetLogits["ImageNet Model<br/>1000-class logits"]
    end
    
    subgraph "Projection Process"
        CheckShape["Check logits shape<br/>Skip if already 113 classes"]
        ProjectLogits["project_logits()<br/>Map to 113 ObjectNet classes"]
        MaxOperation["Max pooling<br/>Take max over mapped classes"]
    end
    
    subgraph "Evaluation"
        ObjectNetLogits["113-class ObjectNet logits"]
        AccuracyCalc["accuracy()<br/>Calculate performance"]
        Results["Final accuracy results"]
    end
    
    ImageNetLogits --> CheckShape
    CheckShape --> ProjectLogits
    ProjectLogits --> MaxOperation
    MaxOperation --> ObjectNetLogits
    ObjectNetLogits --> AccuracyCalc
    AccuracyCalc --> Results
```

The projection mechanism works as follows:

1. **Shape Check**: If logits are already 113-dimensional, return as-is
2. **Mapping**: For each ObjectNet class, find corresponding ImageNet classes using `rev_class_idx_map`
3. **Max Reduction**: Take the maximum logit value across all mapped ImageNet classes
4. **Tensor Conversion**: Convert back to PyTorch tensor format

```python
# Key projection logic from ObjectNetBase.project_logits()
logits_projected = np.zeros((logits.shape[0], 113))
for k, v in self.rev_class_idx_map.items():
    logits_projected[:, k] = np.max(logits[:, v], axis=1).squeeze()
```

Sources: [datasets/objectnet.py:128-138](), [datasets/objectnet.py:151-158]()

## Preprocessing Pipeline

ObjectNet requires special preprocessing that differs from standard ImageNet preprocessing, primarily involving border cropping to remove artificial boundaries.

### Preprocessing Components

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Border Cropping** | Remove 2-pixel border from all sides | `crop()` and `crop_beta()` functions |
| **Transform Composition** | Combine cropping with standard preprocessing | `Compose([crop, self.preprocess])` |
| **Version Handling** | Different cropping methods for standard vs beta | Conditional assignment in `__init__()` |

### Preprocessing Flow Diagram

```mermaid
flowchart TD
    subgraph "Input Processing"
        RawImage["Raw ObjectNet Image<br/>With artificial borders"]
        VersionCheck["Check is_beta()<br/>Determine cropping method"]
    end
    
    subgraph "Cropping Operations"
        StandardCrop["crop()<br/>Manual crop area calculation"]
        BetaCrop["crop_beta()<br/>PIL.ImageOps.crop()"]
    end
    
    subgraph "Standard Preprocessing"
        BasePreprocess["Base ImageNet preprocessing<br/>Resize, normalize, etc."]
        FinalImage["Preprocessed image tensor"]
    end
    
    RawImage --> VersionCheck
    VersionCheck -->|"Standard"| StandardCrop
    VersionCheck -->|"Beta"| BetaCrop
    StandardCrop --> BasePreprocess
    BetaCrop --> BasePreprocess
    BasePreprocess --> FinalImage
```

The cropping implementations handle the removal of artificial borders:

```python
# Standard cropping implementation
def crop(img):
    width, height = img.size
    cropArea = (2, 2, width - 2, height - 2)
    img = img.crop(cropArea)
    return img

# Beta version cropping
def crop_beta(image, border=2):
    return PIL.ImageOps.crop(image, border=border)
```

Sources: [datasets/objectnet.py:54-62](), [datasets/objectnet.py:109-114]()

## Integration Points

ObjectNet integrates with the broader model-soups evaluation system through several key interfaces:

### Evaluation Integration

The ObjectNet classes implement the standard dataset interface expected by the evaluation system:
- `get_test_dataset()`: Returns properly configured dataset for evaluation
- `project_logits()`: Handles model output transformation
- `accuracy()`: Computes ObjectNet-specific accuracy metrics

### Model Compatibility

ObjectNet works with any model that produces ImageNet-compatible outputs through:
- **Logit projection**: Automatic handling of 1000-class to 113-class mapping
- **Weight scattering**: Reverse operation for models that need full ImageNet outputs
- **Device handling**: Proper GPU/CPU tensor management

Sources: [datasets/objectnet.py:122-148]()

---

# Page: Class Names and Templates

# Class Names and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/imagenet_classnames.py](datasets/imagenet_classnames.py)
- [openai_imagenet_template.py](openai_imagenet_template.py)

</details>



This document covers the class name mappings and text prompt templates used throughout the model soups codebase for CLIP-based classification. These components provide standardized vocabularies for different datasets and prompt engineering templates to improve zero-shot classification performance.

For information about dataset loading and evaluation processes, see [Dataset Classes and Implementations](#4.2). For details about zero-shot classification implementation, see [Zero-shot Classification](#6.1).

## Purpose and Scope

The class names and templates system serves two primary functions:

1. **Standardized Vocabularies**: Provides consistent class name mappings across different evaluation datasets including ImageNet variants, ObjectNet, and video datasets
2. **Prompt Engineering**: Supplies text templates that transform class names into diverse natural language prompts for improved CLIP model performance

This system enables consistent evaluation across multiple datasets while leveraging CLIP's natural language understanding capabilities.

## Class Name Mappings

The codebase maintains several distinct class name vocabularies to support different evaluation datasets and robustness testing scenarios.

### ImageNet Class Names

The primary vocabulary consists of OpenAI-style ImageNet class names used for standard evaluation:

```mermaid
graph TD
    subgraph "Class Name Sources"
        OpenAI["openai_classnames<br/>1000 ImageNet classes"]
        Synset["synset_classnames<br/>Detailed synset mappings"]
        GetFunc["get_classnames(source)<br/>Returns openai_classnames"]
    end
    
    subgraph "Dataset Applications"
        ImageNet["ImageNet Evaluation"]
        ImageNet2p["ImageNet2p"]
        ImageNetV2["ImageNetV2"]
        ImageNetR["ImageNetR Robustness"]
        ImageNetA["ImageNetA Adversarial"]
        ImageNetSketch["ImageNetSketch"]
    end
    
    OpenAI --> GetFunc
    GetFunc --> ImageNet
    GetFunc --> ImageNet2p
    GetFunc --> ImageNetV2
    GetFunc --> ImageNetR
    GetFunc --> ImageNetA
    GetFunc --> ImageNetSketch
    
    Synset --> OpenAI
```

The `openai_classnames` list contains 1000 human-readable class names like "tench", "goldfish", "great white shark", providing natural language descriptions rather than technical synset identifiers [datasets/imagenet_classnames.py:1-165]().

### Specialized Dataset Vocabularies

Different evaluation datasets require custom vocabularies tailored to their specific class taxonomies:

| Dataset | Class Count | Purpose | Variable Name |
|---------|-------------|---------|---------------|
| ObjectNet | 113 | Real-world object detection | `objectnet_classnames` |
| YTBB Robust | 24 | Video robustness testing | `ytbb_robust_classnames` |  
| ImageNet Video | 30 | Video classification | `imagenet_vid_robust_classnames` |

Sources: [datasets/imagenet_classnames.py:1170-1315]()

### Class Name Structure

The synset-based class names provide multiple naming variants per class to support flexible matching:

```mermaid
graph LR
    subgraph "Synset Structure Example"
        Class1["['tench', ' Tinca tinca']"]
        Class2["['great white shark', ' white shark', ' man-eater', ...]"]
        Class3["['tiger shark', ' Galeocerdo cuvieri']"]
    end
    
    subgraph "Usage Pattern"
        MultiName["Multiple names per class<br/>Scientific + common names"]
        Flexibility["Flexible matching<br/>Different naming conventions"]
    end
    
    Class1 --> MultiName
    Class2 --> MultiName  
    Class3 --> MultiName
    MultiName --> Flexibility
```

Sources: [datasets/imagenet_classnames.py:167-1168]()

## Text Template System

The text template system transforms class names into diverse natural language prompts to improve CLIP's zero-shot classification performance through prompt engineering.

### Template Structure

The OpenAI ImageNet template consists of 82 lambda functions that generate contextually varied prompts:

```mermaid
graph TD
    subgraph "Template Categories"
        Quality["Photo Quality<br/>'a bad photo of a {c}'<br/>'a good photo of the {c}'"]
        Style["Artistic Style<br/>'a sculpture of a {c}'<br/>'a painting of the {c}'"]
        Context["Context Variation<br/>'the {c} in a video game'<br/>'a photo of my {c}'"]
        Perspective["Visual Perspective<br/>'a close-up photo of a {c}'<br/>'a cropped photo of the {c}'"]
    end
    
    subgraph "Template Function"
        Lambda["lambda c: f'template text {c}'"]
        ClassInput["Class name input"]
        PromptOutput["Natural language prompt"]
    end
    
    Quality --> Lambda
    Style --> Lambda
    Context --> Lambda
    Perspective --> Lambda
    Lambda --> ClassInput
    ClassInput --> PromptOutput
```

Sources: [openai_imagenet_template.py:1-82]()

### Template Examples

The template system generates diverse prompt variations from a single class name:

| Template Type | Example Output (for "dog") |
|---------------|---------------------------|
| Basic | "a photo of a dog" |
| Quality | "a bad photo of a dog" |
| Artistic | "a sculpture of a dog" |
| Context | "a dog in a video game" |
| Perspective | "a close-up photo of the dog" |
| Material | "the plastic dog" |

Sources: [openai_imagenet_template.py:34, 2, 4, 37, 22, 20]()

## Integration with CLIP Models

The class names and templates work together to create text embeddings for CLIP-based classification:

```mermaid
graph TB
    subgraph "Input Processing"
        ClassName["Class Name<br/>'dog'"]
        Templates["82 Template Functions<br/>lambda c: f'a photo of a {c}'"]
    end
    
    subgraph "Prompt Generation"
        PromptGen["Template Application<br/>Generate 82 prompts per class"]
        PromptList["Prompt List<br/>['a photo of a dog', 'a bad photo of a dog', ...]"]
    end
    
    subgraph "CLIP Processing"
        TextEncoder["CLIP Text Encoder"]
        TextEmbeddings["Text Embeddings<br/>82 embeddings per class"]
        Averaging["Average Embeddings<br/>Single class representation"]
    end
    
    subgraph "Classification"
        ImageEmbedding["Image Embedding"]
        Similarity["Cosine Similarity"]
        Prediction["Class Prediction"]
    end
    
    ClassName --> PromptGen
    Templates --> PromptGen
    PromptGen --> PromptList
    PromptList --> TextEncoder
    TextEncoder --> TextEmbeddings
    TextEmbeddings --> Averaging
    Averaging --> Similarity
    ImageEmbedding --> Similarity
    Similarity --> Prediction
```

Sources: [openai_imagenet_template.py:1-82](), [datasets/imagenet_classnames.py:1317-1318]()

## Dataset-Specific Vocabulary Handling

Different evaluation datasets require specialized class name handling to ensure proper evaluation:

### Vocabulary Mapping Strategy

```mermaid
graph TD
    subgraph "Dataset Requirements"
        ImageNetEval["ImageNet Evaluation<br/>1000 classes"]
        ObjectNetEval["ObjectNet Evaluation<br/>113 classes"]
        VideoEval["Video Evaluation<br/>30 classes"]
    end
    
    subgraph "Class Name Sources"
        OpenAINames["openai_classnames"]
        ObjectNetNames["objectnet_classnames"]
        VideoNames["imagenet_vid_robust_classnames"]
    end
    
    subgraph "Template Application"
        SharedTemplates["openai_imagenet_template<br/>Applied to all vocabularies"]
    end
    
    ImageNetEval --> OpenAINames
    ObjectNetEval --> ObjectNetNames
    VideoEval --> VideoNames
    
    OpenAINames --> SharedTemplates
    ObjectNetNames --> SharedTemplates
    VideoNames --> SharedTemplates
```

### Cross-Dataset Consistency

The system maintains evaluation consistency by using the same template generation approach across different vocabularies while adapting the class names to each dataset's specific taxonomy.

Sources: [datasets/imagenet_classnames.py:1203-1315](), [openai_imagenet_template.py:1-82]()

## Function Interface

The primary interface for accessing class names is the `get_classnames` function:

```python
def get_classnames(source):
    return openai_classnames
```

This function currently returns the OpenAI ImageNet class names regardless of the source parameter, providing a consistent interface for class name retrieval throughout the codebase.

Sources: [datasets/imagenet_classnames.py:1317-1318]()

---

# Page: Utility Functions and Infrastructure

# Utility Functions and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the core utility functions and infrastructure components that support the model soups experiments. These utilities provide essential functionality for model wrapping, evaluation, and training across all model combination techniques in the repository.

The utilities documented here are foundational components used by the main pipeline (see [Core Pipeline](#2)), model combination techniques (see [Model Combination Techniques](#3)), and example scripts (see [Examples and Demonstrations](#6)). For specific dataset-related utilities, see [Dataset Classes and Implementations](#4.2).

## Overview

The utility infrastructure is primarily implemented in [utils.py:1-130]() and provides four main categories of functionality:

| Category | Primary Components | Purpose |
|----------|-------------------|---------|
| Model Infrastructure | `ModelWrapper`, `get_model_from_sd` | Standardized model interface and loading |
| Evaluation Framework | `test_model_on_dataset`, `maybe_dictionarize_batch` | Model evaluation across datasets |
| Learning Rate Scheduling | `cosine_lr`, `_warmup_lr`, `assign_learning_rate` | Training optimization support |
| Batch Processing | `maybe_dictionarize_batch` | Standardized data handling |

## Model Wrapper Infrastructure

The `ModelWrapper` class provides a standardized interface for CLIP-based models with custom classification heads, enabling consistent model handling across all experiments.

```mermaid
graph TB
    subgraph "ModelWrapper Architecture"
        BaseModel["base_model<br/>(CLIP encoder)"]
        Wrapper["ModelWrapper<br/>torch.nn.Module"]
        ClassHead["classification_head<br/>torch.nn.Linear"]
        Features["encoded features<br/>(feature_dim)"]
        Logits["classification logits<br/>(num_classes)"]
    end
    
    subgraph "Model Loading Pipeline"
        StateDict["model state_dict<br/>(from checkpoint)"]
        GetModelSD["get_model_from_sd()<br/>factory function"]
        DataParallel["torch.nn.DataParallel<br/>(multi-GPU wrapper)"]
    end
    
    subgraph "Key Features"
        Normalize["L2 normalization<br/>(optional)"]
        TransformerRemoval["transformer removal<br/>(vision-only)"]
        InitWeights["kaiming_uniform_<br/>initialization"]
    end
    
    BaseModel --> Wrapper
    Wrapper --> ClassHead
    BaseModel --> Features
    Features --> Normalize
    Features --> ClassHead
    ClassHead --> Logits
    
    StateDict --> GetModelSD
    GetModelSD --> Wrapper
    Wrapper --> DataParallel
    
    InitWeights --> ClassHead
    TransformerRemoval --> BaseModel
```

### ModelWrapper Implementation Details

The `ModelWrapper` class [utils.py:6-30]() serves as the primary interface between CLIP encoders and classification tasks:

**Constructor Parameters:**
- `model`: Base CLIP model (vision encoder only)
- `feature_dim`: Dimensionality of encoded features
- `num_classes`: Number of classification targets
- `normalize`: Whether to apply L2 normalization to features
- `initial_weights`: Optional pre-initialized classification weights

**Key Design Decisions:**
- **Transformer Removal**: [utils.py:20-21]() removes the language transformer to create a vision-only model
- **Weight Initialization**: Uses Kaiming uniform initialization [utils.py:14]() when no initial weights provided
- **Feature Normalization**: Optional L2 normalization [utils.py:25-26]() for improved training stability

Sources: [utils.py:6-30]()

## Evaluation Framework

The evaluation framework provides standardized model testing across all datasets used in the model soups experiments.

```mermaid
graph LR
    subgraph "Evaluation Pipeline"
        Model["model<br/>(wrapped)"]
        Dataset["dataset<br/>(with test_loader)"]
        TestFunction["test_model_on_dataset()"]
        BatchProcessor["maybe_dictionarize_batch()"]
        AccuracyCalc["accuracy calculation"]
        Results["top1 accuracy<br/>(float)"]
    end
    
    subgraph "Batch Processing"
        RawBatch["raw batch<br/>(tuple or dict)"]
        StandardBatch["standardized batch<br/>{'images', 'labels', 'metadata'}"]
        CUDATransfer["CUDA transfer<br/>inputs.cuda()"]
    end
    
    subgraph "Dataset-Specific Logic"
        ImageNet2p["ImageNet2p<br/>train_loader special case"]
        ProjectLogits["project_logits()<br/>dataset method"]
        ProjectLabels["project_labels()<br/>dataset method"]
        CustomAccuracy["dataset.accuracy()<br/>custom calculation"]
    end
    
    Model --> TestFunction
    Dataset --> TestFunction
    TestFunction --> BatchProcessor
    BatchProcessor --> RawBatch
    RawBatch --> StandardBatch
    StandardBatch --> CUDATransfer
    
    TestFunction --> ImageNet2p
    TestFunction --> ProjectLogits
    TestFunction --> ProjectLabels
    TestFunction --> CustomAccuracy
    TestFunction --> AccuracyCalc
    AccuracyCalc --> Results
```

### Evaluation Process Flow

The `test_model_on_dataset` function [utils.py:54-107]() implements a comprehensive evaluation pipeline:

**Batch Standardization:**
- `maybe_dictionarize_batch` [utils.py:43-51]() converts various batch formats to a standard dictionary structure
- Handles 2-element tuples (images, labels) and 3-element tuples (images, labels, metadata)

**Dataset-Specific Handling:**
- **ImageNet2p Special Case**: [utils.py:62-66]() uses train_loader instead of test_loader for consistency
- **Logit Projection**: [utils.py:78-80]() applies dataset-specific logit transformations via `project_logits`
- **Label Projection**: [utils.py:82-83]() handles label remapping through `project_labels`
- **Custom Accuracy**: [utils.py:89-92]() supports dataset-specific accuracy calculations

**Progress Monitoring:**
- Reports accuracy, data loading time, and batch processing time every 20 batches [utils.py:99-104]()
- Provides real-time feedback during long evaluation runs

Sources: [utils.py:54-107](), [utils.py:43-51]()

## Model Loading and Multi-GPU Support

The `get_model_from_sd` function provides a standardized approach to loading models from checkpoints with automatic multi-GPU support.

**Loading Process:**
1. **Dimension Extraction**: [utils.py:33-34]() extracts feature and class dimensions from state dict
2. **Model Creation**: [utils.py:35]() creates ModelWrapper with extracted dimensions
3. **Float Conversion**: [utils.py:36-37]() ensures all parameters are float32
4. **State Loading**: [utils.py:38]() loads the checkpoint state
5. **GPU Setup**: [utils.py:39-41]() moves to CUDA and wraps with DataParallel

**Multi-GPU Configuration:**
- Automatically detects available CUDA devices [utils.py:40]()
- Wraps model with `torch.nn.DataParallel` for distributed inference [utils.py:41]()

Sources: [utils.py:32-41]()

## Learning Rate Scheduling

The repository implements a cosine learning rate scheduler with linear warmup, supporting the fine-tuning experiments.

```mermaid
graph TB
    subgraph "Learning Rate Schedule Components"
        CosineLR["cosine_lr()<br/>main scheduler factory"]
        WarmupLR["_warmup_lr()<br/>linear warmup"]
        AssignLR["assign_learning_rate()<br/>parameter update"]
        LRFunction["_lr_adjuster()<br/>step function"]
    end
    
    subgraph "Schedule Phases"
        WarmupPhase["Warmup Phase<br/>step < warmup_length"]
        CosinePhase["Cosine Phase<br/>step >= warmup_length"]
        LinearIncrease["Linear increase<br/>0 to base_lr"]
        CosineDecay["Cosine decay<br/>base_lr to 0"]
    end
    
    subgraph "Optimizer Integration"
        Optimizer["optimizer<br/>(torch.optim)"]
        ParamGroups["param_groups<br/>(multiple learning rates)"]
        BaseLRs["base_lrs<br/>(per-group rates)"]
    end
    
    CosineLR --> LRFunction
    LRFunction --> WarmupLR
    LRFunction --> AssignLR
    WarmupLR --> LinearIncrease
    AssignLR --> CosineDecay
    
    LinearIncrease --> WarmupPhase
    CosineDecay --> CosinePhase
    
    Optimizer --> ParamGroups
    BaseLRs --> ParamGroups
    ParamGroups --> AssignLR
```

### Scheduler Implementation

**Cosine Learning Rate with Warmup:**
- `cosine_lr` [utils.py:116-129]() creates a learning rate adjustment function
- Supports multiple parameter groups with different base learning rates [utils.py:118-119]()
- Returns a closure that adjusts learning rates based on training step

**Warmup Phase:**
- `_warmup_lr` [utils.py:113-114]() implements linear warmup from 0 to base learning rate
- Duration controlled by `warmup_length` parameter
- Formula: `base_lr * (step + 1) / warmup_length`

**Cosine Decay Phase:**
- Implements standard cosine annealing: `0.5 * (1 + cos(π * e / es)) * base_lr` [utils.py:127]()
- Where `e = step - warmup_length` and `es = steps - warmup_length`

**Parameter Group Support:**
- `assign_learning_rate` [utils.py:110-111]() updates individual parameter group learning rates
- Enables different learning rates for different model components (e.g., backbone vs. classification head)

Sources: [utils.py:110-129]()

## Integration with Main Pipeline

The utility functions integrate seamlessly with the main model soups pipeline and related components:

**Model Management:**
- `get_model_from_sd` used by main.py for loading downloaded models
- `ModelWrapper` provides consistent interface for all model combination techniques

**Evaluation Integration:**
- `test_model_on_dataset` used for individual model evaluation, soup evaluation, and validation
- Supports all dataset types through flexible batch processing and projection methods

**Training Support:**
- `cosine_lr` scheduler used in fine-tuning examples and learned combination approaches
- Provides stable training dynamics for CLIP model adaptation

Sources: [utils.py:1-130]()

---

# Page: Model Wrapper and Evaluation

# Model Wrapper and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the core infrastructure for model wrapping and evaluation in the model-soups repository. The `ModelWrapper` class provides a standardized interface for CLIP models with classification heads, while `test_model_on_dataset` implements the evaluation pipeline used across all model soup experiments.

For learning rate scheduling utilities, see [Learning Rate Scheduling](#5.2).

## ModelWrapper Architecture

The `ModelWrapper` class serves as the primary interface for all fine-tuned models in the model soups pipeline. It wraps a CLIP visual encoder with a linear classification head, providing a consistent interface for both individual models and model soups.

### Core Components

The `ModelWrapper` class [utils.py:6-30]() combines three key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `model` | CLIP visual encoder | Encodes input images to feature vectors |
| `classification_head` | Linear classifier | Maps features to class logits |
| `normalize` | Feature normalization | L2 normalization of image features |

### Initialization Process

```mermaid
graph TD
    Init["ModelWrapper.__init__()"] --> SetModel["Store base CLIP model"]
    SetModel --> CreateHead["Create Linear(feature_dim, num_classes)"]
    CreateHead --> InitWeights["Initialize weights with Kaiming uniform"]
    InitWeights --> RemoveTransformer["Remove transformer attribute"]
    RemoveTransformer --> Ready["ModelWrapper ready"]
```

**ModelWrapper Initialization Flow**

The initialization process [utils.py:7-22]() performs several key steps:
- Creates a linear classification head with specified dimensions
- Initializes weights using Kaiming uniform initialization if no initial weights provided
- Removes the transformer component from the CLIP model to focus on vision-only tasks
- Sets up optional feature normalization

Sources: [utils.py:6-30]()

### Forward Pass Pipeline

The forward pass [utils.py:23-30]() implements a two-stage process:

```mermaid
graph LR
    Images["Input Images"] --> Encode["model.encode_image()"]
    Encode --> Features["Image Features"]
    Features --> Normalize["L2 Normalization (optional)"]
    Normalize --> Classify["classification_head()"]
    Classify --> Logits["Class Logits"]
    
    Features --> Return["return_features=True"]
    Return --> Both["Return (logits, features)"]
```

**ModelWrapper Forward Pass**

Sources: [utils.py:23-30]()

## Model Loading and Initialization

### State Dict Loading

The `get_model_from_sd` function [utils.py:32-41]() handles model instantiation from saved state dictionaries:

```mermaid
graph TD
    StateDict["State Dictionary"] --> ExtractDims["Extract feature_dim and num_classes"]
    ExtractDims --> CreateWrapper["ModelWrapper(base_model, dims, normalize=True)"]
    CreateWrapper --> ConvertFloat["Convert parameters to float"]
    ConvertFloat --> LoadState["model.load_state_dict()"]
    LoadState --> CUDA["Move to CUDA"]
    CUDA --> DataParallel["torch.nn.DataParallel"]
    DataParallel --> Ready["Ready for evaluation"]
```

**Model Loading Pipeline**

The function automatically:
- Infers dimensions from the classification head weights shape
- Creates a normalized ModelWrapper instance
- Loads the state dictionary and moves to GPU
- Wraps with DataParallel for multi-GPU support

Sources: [utils.py:32-41]()

## Dataset Evaluation Pipeline

### Core Evaluation Function

The `test_model_on_dataset` function [utils.py:54-107]() implements the standardized evaluation protocol used throughout the model soups experiments:

```mermaid
graph TD
    Start["test_model_on_dataset()"] --> SetEval["model.eval()"]
    SetEval --> InitCounters["Initialize counters: correct=0, n=0"]
    InitCounters --> GetLoader["Get appropriate data loader"]
    GetLoader --> LoopBatches["For each batch in loader"]
    
    LoopBatches --> DictBatch["maybe_dictionarize_batch()"]
    DictBatch --> MoveCUDA["Move images, labels to CUDA"]
    MoveCUDA --> Forward["model(inputs)"]
    Forward --> ProjectLogits["dataset.project_logits() if exists"]
    ProjectLogits --> ProjectLabels["dataset.project_labels() if exists"]
    ProjectLabels --> CalcAccuracy["Calculate accuracy"]
    CalcAccuracy --> UpdateCounters["Update correct, n"]
    UpdateCounters --> PrintProgress["Print progress every 20 batches"]
    PrintProgress --> NextBatch["Next batch"]
    NextBatch --> LoopBatches
    
    UpdateCounters --> FinalAccuracy["Return correct/n"]
```

**Dataset Evaluation Flow**

Sources: [utils.py:54-107]()

### Special Dataset Handling

The evaluation function includes specialized logic for different dataset types:

| Dataset Type | Special Handling | Implementation |
|--------------|------------------|----------------|
| `ImageNet2p` | Uses train_loader instead of test_loader | [utils.py:62-66]() |
| Custom accuracy | Uses `dataset.accuracy()` method | [utils.py:89-92]() |
| Logit projection | Applies `dataset.project_logits()` | [utils.py:78-80]() |
| Label projection | Applies `dataset.project_labels()` | [utils.py:82-83]() |

### Batch Processing Utilities

The `maybe_dictionarize_batch` function [utils.py:43-51]() standardizes batch formats across different datasets:

```mermaid
graph TD
    Batch["Input Batch"] --> CheckType{"isinstance(batch, dict)"}
    CheckType -->|Yes| ReturnDict["Return as-is"]
    CheckType -->|No| CheckLen{"len(batch)"}
    CheckLen -->|2| Return2["{'images': batch[0], 'labels': batch[1]}"]
    CheckLen -->|3| Return3["{'images': batch[0], 'labels': batch[1], 'metadata': batch[2]}"]
    CheckLen -->|Other| Error["ValueError"]
```

**Batch Normalization Logic**

This ensures consistent dictionary-based access patterns regardless of the original dataset's batch format.

Sources: [utils.py:43-51]()

## Integration with Model Soups Pipeline

### Usage in Main Pipeline

The ModelWrapper and evaluation utilities integrate with the broader model soups system:

```mermaid
graph LR
    subgraph "Model Loading"
        StateDicts["72 Model State Dicts"] --> LoadModels["get_model_from_sd()"]
        LoadModels --> WrappedModels["ModelWrapper instances"]
    end
    
    subgraph "Evaluation"
        WrappedModels --> TestIndividual["test_model_on_dataset()"]
        TestIndividual --> IndivResults["Individual results"]
        
        SoupModels["Soup Models"] --> TestSoups["test_model_on_dataset()"]
        TestSoups --> SoupResults["Soup results"]
    end
    
    subgraph "Datasets"
        Datasets["7 Evaluation Datasets"] --> TestIndividual
        Datasets --> TestSoups
    end
```

**ModelWrapper Integration in Pipeline**

The same evaluation infrastructure is used for:
- Individual model evaluation (72 fine-tuned models)
- Uniform soup evaluation (averaged weights)  
- Greedy soup evaluation (selected subset)
- Learned combination evaluation (optimized weights)

Sources: [utils.py:32-41](), [utils.py:54-107]()

## Performance Considerations

### Multi-GPU Support
- All models are automatically wrapped with `torch.nn.DataParallel` [utils.py:41]()
- Batch processing leverages all available CUDA devices
- Progress reporting every 20 batches for long evaluations [utils.py:99-104]()

### Memory Management
- Uses `torch.no_grad()` context during evaluation [utils.py:58]()
- Processes data in batches rather than loading entire datasets
- Automatic CUDA memory management through PyTorch

Sources: [utils.py:39-41](), [utils.py:58](), [utils.py:99-104]()

---

# Page: Learning Rate Scheduling

# Learning Rate Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



## Purpose and Scope

This document describes the learning rate scheduling utilities implemented in the model-soups repository. The system provides a cosine learning rate scheduler with linear warmup functionality used during model fine-tuning. This scheduler is primarily utilized in the fine-tuning examples and model training procedures throughout the codebase.

For information about the overall model evaluation and wrapper utilities, see [Model Wrapper and Evaluation](#5.1).

## Learning Rate Schedule Overview

The learning rate scheduling system implements a two-phase approach commonly used in modern deep learning training:

1. **Linear Warmup Phase**: Learning rate increases linearly from 0 to the base learning rate over a specified number of steps
2. **Cosine Annealing Phase**: Learning rate decreases following a cosine curve from the base learning rate to near zero

### Learning Rate Schedule Flow

```mermaid
graph TD
    cosine_lr["cosine_lr()"] --> _lr_adjuster["_lr_adjuster(step)"]
    _lr_adjuster --> warmup_check{"step < warmup_length?"}
    warmup_check -->|Yes| _warmup_lr["_warmup_lr()"]
    warmup_check -->|No| cosine_calc["Cosine Annealing Calculation"]
    _warmup_lr --> assign_learning_rate["assign_learning_rate()"]
    cosine_calc --> assign_learning_rate
    assign_learning_rate --> param_group["optimizer.param_groups[i]"]
```

**Sources**: [utils.py:116-129]()

## Implementation Components

### Core Functions

The learning rate scheduling system consists of three primary functions that work together:

| Function | Purpose | Lines |
|----------|---------|-------|
| `cosine_lr` | Main scheduler factory function | 116-129 |
| `_warmup_lr` | Linear warmup calculation | 113-114 |
| `assign_learning_rate` | Learning rate assignment utility | 110-111 |

### Function Relationships

```mermaid
graph LR
    subgraph "Learning Rate Scheduling System"
        cosine_lr_func[cosine_lr] --> lr_adjuster["_lr_adjuster (closure)"]
        lr_adjuster --> warmup_lr["_warmup_lr"]
        lr_adjuster --> assign_lr["assign_learning_rate"]
        warmup_lr --> assign_lr
    end
    
    subgraph "PyTorch Integration"
        optimizer["torch.optim.Optimizer"] --> param_groups["param_groups"]
        assign_lr --> param_groups
    end
```

**Sources**: [utils.py:110-129]()

## Detailed Function Analysis

### Primary Scheduler Function

The `cosine_lr` function creates and returns a learning rate adjustment function:

```python
def cosine_lr(optimizer, base_lrs, warmup_length, steps):
```

**Parameters**:
- `optimizer`: PyTorch optimizer instance
- `base_lrs`: Base learning rate(s) - can be single value or list per parameter group
- `warmup_length`: Number of warmup steps
- `steps`: Total number of training steps

**Returns**: A closure function `_lr_adjuster(step)` that updates learning rates

**Sources**: [utils.py:116-119]()

### Learning Rate Calculation Logic

The scheduler implements the following mathematical formulation:

#### Warmup Phase (step < warmup_length)
```
lr = base_lr * (step + 1) / warmup_length
```

#### Cosine Annealing Phase (step >= warmup_length)
```
e = step - warmup_length
es = steps - warmup_length
lr = 0.5 * (1 + cos(π * e / es)) * base_lr
```

### Learning Rate Schedule Visualization

```mermaid
graph LR
    subgraph "Learning Rate Over Training Steps"
        A[0] --> B["Warmup Phase<br/>Linear Increase"]
        B --> C["warmup_length"]
        C --> D["Cosine Annealing Phase<br/>Cosine Decrease"]
        D --> E["steps"]
    end
    
    subgraph "Mathematical Functions"
        warmup["_warmup_lr()<br/>Linear: base_lr * (step+1) / warmup_length"]
        cosine["Cosine: 0.5 * (1 + cos(π * e / es)) * base_lr"]
    end
```

**Sources**: [utils.py:113-114](), [utils.py:122-127]()

## Usage Patterns

### Multi-Parameter Group Support

The scheduler supports different learning rates for different parameter groups:

```python
if not isinstance(base_lrs, list):
    base_lrs = [base_lrs for _ in optimizer.param_groups]
assert len(base_lrs) == len(optimizer.param_groups)
```

This allows for different learning rate schedules for different parts of the model (e.g., backbone vs. classification head).

**Sources**: [utils.py:117-119]()

### Parameter Group Assignment

The `assign_learning_rate` utility function provides a clean interface for updating optimizer parameter groups:

```python
def assign_learning_rate(param_group, new_lr):
    param_group["lr"] = new_lr
```

**Sources**: [utils.py:110-111]()

## Integration with Training Pipeline

### Code Entity Mapping

```mermaid
graph TB
    subgraph "utils.py Learning Rate Functions"
        cosine_lr_impl["cosine_lr(optimizer, base_lrs, warmup_length, steps)"]
        warmup_lr_impl["_warmup_lr(base_lr, warmup_length, step)"]
        assign_lr_impl["assign_learning_rate(param_group, new_lr)"]
    end
    
    subgraph "Training Context"
        optimizer_instance["torch.optim.AdamW/SGD"]
        training_loop["Training Loop"]
        step_counter["Step Counter"]
    end
    
    subgraph "Parameter Groups"
        backbone_params["Backbone Parameters"]
        head_params["Classification Head Parameters"]
    end
    
    cosine_lr_impl --> optimizer_instance
    training_loop --> step_counter
    step_counter --> cosine_lr_impl
    
    assign_lr_impl --> backbone_params
    assign_lr_impl --> head_params
    
    warmup_lr_impl --> assign_lr_impl
    cosine_lr_impl --> warmup_lr_impl
    cosine_lr_impl --> assign_lr_impl
```

**Sources**: [utils.py:110-129]()

## Mathematical Properties

### Warmup Benefits
- Prevents early training instability with large learning rates
- Allows gradual increase to optimal learning rate
- Particularly important for large batch training

### Cosine Annealing Benefits
- Smooth learning rate decay
- Better convergence properties compared to step decay
- Maintains exploration capability throughout training

The cosine annealing formula ensures the learning rate smoothly decreases from the base learning rate to approximately zero over the remaining training steps, following the shape of a cosine curve.

**Sources**: [utils.py:113-114](), [utils.py:122-127]()

---

# Page: Examples and Demonstrations

# Examples and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)
- [wise-ft-example.py](wise-ft-example.py)
- [zeroshot.py](zeroshot.py)

</details>



This document covers the standalone example scripts that demonstrate key techniques used in the model soups research. These scripts provide focused, minimal implementations of zero-shot classification, fine-tuning, and WiSE-FT (Weight-space Ensembling of Fine-tuned models) techniques.

For the main experimental pipeline that combines 72 models into soups, see [Core Pipeline](#2). For advanced model combination techniques, see [Model Combination Techniques](#3).

## Overview

The repository includes three primary demonstration scripts that illustrate different aspects of the model soups methodology:

| Script | Purpose | Key Technique |
|--------|---------|---------------|
| `zeroshot.py` | Zero-shot image classification | CLIP text-image alignment |
| `finetune.py` | Model fine-tuning on ImageNet | Supervised learning with pre-trained features |
| `wise-ft-example.py` | Weight interpolation demonstration | Linear interpolation between model parameters |

These examples serve as educational tools and starting points for researchers wanting to understand or extend the core techniques.

```mermaid
graph TB
    subgraph "Example Scripts Architecture"
        ZeroShot["zeroshot.py<br/>Zero-shot Classification"]
        FineTune["finetune.py<br/>Fine-tuning Pipeline"]
        WiseFT["wise-ft-example.py<br/>WiSE-FT Demonstration"]
    end
    
    subgraph "Shared Infrastructure"
        Utils["utils.py<br/>ModelWrapper, test_model_on_dataset"]
        Datasets["datasets/*<br/>ImageNet, ImageNetR, etc."]
        Templates["openai_imagenet_template.py<br/>Text templates"]
    end
    
    subgraph "External Dependencies"
        CLIP["CLIP<br/>Pre-trained models"]
        PyTorch["PyTorch<br/>Deep learning framework"]
        TIMM["timm<br/>Data augmentation"]
    end
    
    ZeroShot --> Utils
    FineTune --> Utils
    WiseFT --> Utils
    
    ZeroShot --> Datasets
    FineTune --> Datasets
    WiseFT --> Datasets
    
    ZeroShot --> Templates
    FineTune --> Templates
    
    Utils --> CLIP
    Utils --> PyTorch
    FineTune --> TIMM
```

**Sources:** `zeroshot.py`, `finetune.py`, `wise-ft-example.py`, `utils.py`

## Zero-shot Classification Workflow

The `zeroshot.py` script demonstrates how to perform zero-shot image classification using CLIP models without any task-specific training.

### Core Process

The zero-shot classification process involves building a classifier from text descriptions of class names:

```mermaid
flowchart LR
    subgraph "Input Processing"
        ClassNames["dset.classnames<br/>['dog', 'cat', ...]"]
        Templates["openai_imagenet_template<br/>['a photo of a {}', ...]"]
    end
    
    subgraph "Text Encoding"
        TextGen["Text Generation<br/>template(classname)"]
        Tokenize["clip.tokenize<br/>Convert to tokens"]
        TextEncode["model.encode_text<br/>Generate embeddings"]
        Normalize1["L2 Normalization<br/>class_embeddings.norm()"]
    end
    
    subgraph "Classifier Construction"
        Average["Mean Pooling<br/>class_embeddings.mean(dim=0)"]
        Normalize2["Final Normalization<br/>class_embedding.norm()"]
        Stack["torch.stack<br/>zeroshot_weights"]
    end
    
    subgraph "Model Evaluation"
        ModelWrapper["ModelWrapper<br/>initialize with weights"]
        TestDataset["test_model_on_dataset<br/>Evaluate accuracy"]
    end
    
    ClassNames --> TextGen
    Templates --> TextGen
    TextGen --> Tokenize
    Tokenize --> TextEncode
    TextEncode --> Normalize1
    Normalize1 --> Average
    Average --> Normalize2
    Normalize2 --> Stack
    Stack --> ModelWrapper
    ModelWrapper --> TestDataset
```

**Sources:** [zeroshot.py:51-64](), [zeroshot.py:77-93]()

### Key Implementation Details

The `zeroshot_classifier` function builds classification weights by:

1. **Text Template Processing**: For each class name, multiple text templates are applied [zeroshot.py:56]()
2. **Text Encoding**: Templates are tokenized and encoded using CLIP's text encoder [zeroshot.py:57-58]()  
3. **Embedding Normalization**: Text embeddings are L2-normalized for stable comparison [zeroshot.py:59]()
4. **Template Averaging**: Multiple template embeddings per class are averaged [zeroshot.py:60]()
5. **Weight Construction**: Final classifier weights are constructed and scaled [zeroshot.py:63-64]()

The script supports multiple datasets through dynamic import: [zeroshot.py:78]()
```python
dset = getattr(datasets, args.dataset)(preprocess, location=args.data_location, ...)
```

**Sources:** [zeroshot.py:51-64](), [zeroshot.py:67-93]()

## Fine-tuning Implementation

The `finetune.py` script provides a complete pipeline for fine-tuning CLIP models on ImageNet using supervised learning.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Preparation"
        ImageNet98p["ImageNet98p<br/>98% train split"]
        ImageNet["ImageNet<br/>Full test set"]
        Preprocess["preprocess<br/>Image transforms"]
        DataAug["timm transforms<br/>Optional augmentation"]
    end
    
    subgraph "Model Initialization"
        CLIPLoad["clip.load<br/>Base model"]
        ZeroshotClf["zeroshot_classifier<br/>Initial weights"]
        ModelWrap["ModelWrapper<br/>Add classification head"]
        DataParallel["torch.nn.DataParallel<br/>Multi-GPU support"]
    end
    
    subgraph "Training Loop"
        AdamW["torch.optim.AdamW<br/>Optimizer"]
        CosineLR["cosine_lr<br/>Learning rate scheduling"]
        CrossEntropy["torch.nn.CrossEntropyLoss<br/>Loss function"]
        GradClip["torch.nn.utils.clip_grad_norm_<br/>Gradient clipping"]
    end
    
    subgraph "Evaluation and Checkpointing"
        Validation["Validation Loop<br/>test_model_on_dataset"]
        SaveModel["torch.save<br/>model.module.state_dict()"]
    end
    
    ImageNet98p --> ModelWrap
    CLIPLoad --> ZeroshotClf
    ZeroshotClf --> ModelWrap
    ModelWrap --> DataParallel
    DataParallel --> AdamW
    AdamW --> CosineLR
    CosineLR --> CrossEntropy
    CrossEntropy --> GradClip
    GradClip --> Validation
    Validation --> SaveModel
```

**Sources:** [finetune.py:88-122](), [finetune.py:124-181]()

### Training Configuration

The fine-tuning process uses several key components:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Dataset Split** | `ImageNet98p` | 98% train, 2% held-out validation [finetune.py:98]() |
| **Initialization** | `zeroshot_classifier` | Warm-start with zero-shot weights [finetune.py:100]() |
| **Scheduler** | `cosine_lr` with warmup | Learning rate scheduling [finetune.py:116]() |
| **Regularization** | Gradient clipping (1.0) | Training stability [finetune.py:141]() |
| **Checkpointing** | Per-epoch saving | Model persistence [finetune.py:120-122](), [finetune.py:179-181]() |

The training loop implements standard supervised learning with evaluation after each epoch [finetune.py:124-181]().

**Sources:** [finetune.py:79-181]()

## WiSE-FT Demonstration

The `wise-ft-example.py` script demonstrates Weight-space Ensembling of Fine-tuned models, which interpolates between zero-shot and fine-tuned model parameters.

### Parameter Interpolation Process

```mermaid
flowchart LR
    subgraph "Model Download"
        Download1["wget.download<br/>zero-shot-vit-l14.pt"]
        Download2["wget.download<br/>checkpoint-4-vit-l14.pt"]
    end
    
    subgraph "State Dict Loading"
        LoadZero["torch.load<br/>zero_shot_sd"]
        LoadFT["torch.load<br/>ft_sd"]
    end
    
    subgraph "Parameter Interpolation"
        Interpolate["Linear Combination<br/>(1-α)×zero + α×finetune"]
    end
    
    subgraph "Model Evaluation"
        GetModel1["get_model_from_sd<br/>Zero-shot model"]
        GetModel2["get_model_from_sd<br/>Fine-tuned model"]
        GetModel3["get_model_from_sd<br/>WiSE-FT model"]
        
        Eval1["test_model_on_dataset<br/>ImageNet, ImageNetR"]
        Eval2["test_model_on_dataset<br/>ImageNet, ImageNetR"]
        Eval3["test_model_on_dataset<br/>ImageNet, ImageNetR"]
    end
    
    Download1 --> LoadZero
    Download2 --> LoadFT
    LoadZero --> Interpolate
    LoadFT --> Interpolate
    
    LoadZero --> GetModel1
    LoadFT --> GetModel2
    Interpolate --> GetModel3
    
    GetModel1 --> Eval1
    GetModel2 --> Eval2
    GetModel3 --> Eval3
```

**Sources:** [wise-ft-example.py:48-79]()

### Weight Interpolation Formula

The core interpolation is performed using a simple linear combination [wise-ft-example.py:69]():

```python
wise_ft_sd = {k : zero_shot_sd[k] * (1 - args.alpha) + ft_sd[k] * args.alpha for k in zero_shot_sd}
```

Where `alpha` controls the interpolation weight (default 0.75), balancing between:
- **Zero-shot model**: Better out-of-distribution robustness
- **Fine-tuned model**: Better in-distribution performance

### Expected Performance Results

The script includes expected performance benchmarks in comments [wise-ft-example.py:81-91]():

| Model Type | ImageNet Accuracy | ImageNet-R Accuracy |
|------------|-------------------|---------------------|
| Zero-shot ViT-L | 75.5% | 87.8% |
| Fine-tuned ViT-L | 85.5% | 84.3% |
| WiSE-FT (α=0.75) | 86.0% | 87.4% |

The WiSE-FT model achieves the best of both worlds: high in-distribution accuracy while maintaining robustness.

**Sources:** [wise-ft-example.py:45-91]()

## Common Patterns and Utilities

All example scripts share several common patterns and utility functions that facilitate consistent evaluation and model handling.

### Shared Infrastructure Components

```mermaid
graph TB
    subgraph "Argument Parsing"
        DataLoc["--data-location<br/>~/data"]
        ModelLoc["--model-location<br/>~/ssd/checkpoints/soups"]
        BatchSize["--batch-size<br/>256/512"]
        Workers["--workers<br/>4/8"]
    end
    
    subgraph "Model Management"
        CLIPLoad["clip.load<br/>Base model loading"]
        GetModelSD["get_model_from_sd<br/>State dict to model"]
        ModelWrap["ModelWrapper<br/>Standardized interface"]
        TestModel["test_model_on_dataset<br/>Evaluation function"]
    end
    
    subgraph "Template System"
        OpenAITemplate["openai_imagenet_template<br/>Standard templates"]
        CustomTemplate["custom_template<br/>Simple 'a photo of' format"]
    end
    
    DataLoc --> CLIPLoad
    ModelLoc --> GetModelSD
    CLIPLoad --> ModelWrap
    GetModelSD --> ModelWrap
    ModelWrap --> TestModel
    
    OpenAITemplate --> ModelWrap
    CustomTemplate --> ModelWrap
```

**Sources:** [zeroshot.py:12-49](), [finetune.py:17-77](), [wise-ft-example.py:11-43]()

### Standard Evaluation Pattern

All scripts follow a consistent evaluation pattern:

1. **Model Loading**: Load base CLIP model [zeroshot.py:77](), [finetune.py:88](), [wise-ft-example.py:62]()
2. **Dataset Preparation**: Initialize dataset with preprocessing [zeroshot.py:78](), [finetune.py:98-99]()
3. **Model Wrapping**: Use `ModelWrapper` for standardized interface [zeroshot.py:83](), [finetune.py:104]()
4. **GPU Setup**: Enable CUDA and DataParallel support [zeroshot.py:87-89](), [finetune.py:108-110]()
5. **Evaluation**: Use `test_model_on_dataset` for accuracy computation [zeroshot.py:91](), [wise-ft-example.py:78]()

This standardization ensures consistent results across different experimental conditions and makes the examples easy to understand and extend.

**Sources:** [utils.py](), [zeroshot.py:67-93](), [finetune.py:79-181](), [wise-ft-example.py:45-79]()

---

# Page: Zero-shot Classification

# Zero-shot Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zeroshot.py](zeroshot.py)

</details>



This document covers the zero-shot image classification demonstration script, which provides a minimal example of using CLIP models to classify images without any task-specific training. The implementation shows how to build zero-shot classifiers using text templates and evaluate them on standard vision datasets.

For information about fine-tuning CLIP models, see [Fine-tuning Example](#6.2). For the main model evaluation pipeline used in the core experiments, see [Individual Model Evaluation](#2.2).

## Purpose and Scope

The zero-shot classification system demonstrates the baseline CLIP model performance that serves as a comparison point for the model soups experiments. It implements the standard zero-shot CLIP classification approach where class names are embedded using text templates, and images are classified based on cosine similarity with these text embeddings.

**Sources:** [zeroshot.py:1-94]()

## System Architecture

The zero-shot classification system consists of three main components: text embedding generation, image feature extraction, and similarity-based classification.

### Zero-shot Classification Pipeline

```mermaid
flowchart TD
    CliArgs["parse_arguments()"] --> ModelLoad["clip.load()"]
    CliArgs --> DatasetLoad["getattr(datasets, args.dataset)"]
    CliArgs --> TemplateSelect{"Custom Template?"}
    
    TemplateSelect -->|No| OpenAITemplate["openai_imagenet_template"]
    TemplateSelect -->|Yes| CustomTemplate["lambda x: f'a photo of a {x}.'"]
    
    ModelLoad --> ZeroShotClf["zeroshot_classifier()"]
    DatasetLoad --> ZeroShotClf
    OpenAITemplate --> ZeroShotClf
    CustomTemplate --> ZeroShotClf
    
    ZeroShotClf --> ClassEmbeddings["class_embeddings"]
    ClassEmbeddings --> ModelWrapper["ModelWrapper()"]
    ModelWrapper --> DataParallel["torch.nn.DataParallel"]
    DataParallel --> TestModel["test_model_on_dataset()"]
    TestModel --> Accuracy["Final Accuracy"]
```

**Sources:** [zeroshot.py:67-94]()

### Text Embedding Generation Process

```mermaid
flowchart LR
    Classnames["dset.classnames"] --> TemplateLoop["for classname in classnames"]
    Templates["templates"] --> TemplateLoop
    
    TemplateLoop --> TextGeneration["texts = [template(classname) for template in templates]"]
    TextGeneration --> Tokenization["clip.tokenize(texts)"]
    Tokenization --> TextEncoding["model.encode_text(texts)"]
    
    TextEncoding --> Normalization["class_embeddings /= norm()"]
    Normalization --> Averaging["class_embedding = mean(dim=0)"]
    Averaging --> FinalNorm["class_embedding /= norm()"]
    FinalNorm --> WeightStack["torch.stack(zeroshot_weights)"]
```

**Sources:** [zeroshot.py:51-64]()

## Command-Line Interface

The zero-shot classification script accepts multiple configuration parameters through command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--data-location` | `~/data` | Root directory for datasets |
| `--model-location` | `~/ssd/checkpoints/soups` | Model download location |
| `--batch-size` | `512` | Batch size for evaluation |
| `--custom-template` | `False` | Use simple custom template instead of OpenAI templates |
| `--dataset` | `ImageNet` | Dataset to evaluate on |
| `--workers` | `4` | Number of data loading workers |
| `--model` | `ViT-B/32` | CLIP model variant to use |

**Sources:** [zeroshot.py:12-49]()

## Core Implementation Details

### Zero-shot Classifier Construction

The `zeroshot_classifier` function implements the standard CLIP zero-shot approach by generating text embeddings for each class and averaging across multiple text templates:

```mermaid
graph TB
    subgraph "zeroshot_classifier Function"
        ClassLoop["for classname in classnames"] --> TextTemplates["texts = [template(classname) for template in templates]"]
        TextTemplates --> TokenizeText["clip.tokenize(texts)"]
        TokenizeText --> EncodeText["model.encode_text(texts)"]
        EncodeText --> NormalizeEmbeds["class_embeddings /= norm()"]
        NormalizeEmbeds --> AverageEmbeds["class_embedding = mean(dim=0)"]
        AverageEmbeds --> NormalizeAgain["class_embedding /= norm()"]
        NormalizeAgain --> AppendWeights["zeroshot_weights.append()"]
    end
    
    AppendWeights --> StackWeights["torch.stack(zeroshot_weights)"]
    StackWeights --> ScaleWeights["100 * zeroshot_weights.t()"]
```

The function returns classification weights scaled by 100 to match CLIP's logit scaling convention.

**Sources:** [zeroshot.py:51-64]()

### Model Wrapper Integration

The zero-shot weights are integrated with the `ModelWrapper` class to provide a consistent interface for evaluation:

```mermaid
graph LR
    ZeroShotWeights["clf = zeroshot_classifier()"] --> ModelWrapperInit["ModelWrapper(base_model, feature_dim, NUM_CLASSES)"]
    ModelWrapperInit --> InitialWeights["initial_weights=clf"]
    InitialWeights --> FloatConversion["p.data = p.data.float()"]
    FloatConversion --> CudaMove["model.cuda()"]
    CudaMove --> DataParallel["torch.nn.DataParallel(model)"]
```

**Sources:** [zeroshot.py:83-89]()

## Template System

The script supports two template approaches for generating text descriptions:

### OpenAI ImageNet Templates
The default approach uses the comprehensive set of text templates from OpenAI's CLIP paper, imported from `openai_imagenet_template`. These templates provide diverse phrasings for robust text embeddings.

### Custom Template
When `--custom-template` is specified, the system uses a simple template: `"a photo of a {x}."` for straightforward classification.

**Sources:** [zeroshot.py:72-75](), [zeroshot.py:10]()

## Dataset Integration

The zero-shot classifier supports evaluation on multiple datasets through the unified dataset interface:

| Dataset | Purpose |
|---------|---------|
| `ImageNet` | Standard in-distribution evaluation |
| `ImageNetV2` | Robustness testing |
| `ImageNetR` | Rendition robustness |
| `ImageNetA` | Adversarial robustness |
| `ObjectNet` | Real-world object classification |

The dataset selection is validated at runtime, and the appropriate dataset class is loaded dynamically using `getattr(datasets, args.dataset)`.

**Sources:** [zeroshot.py:70](), [zeroshot.py:78](), [zeroshot.py:35-37]()

## Evaluation Process

The evaluation follows the standard pattern used throughout the model-soups codebase:

1. **Model Setup**: Load CLIP model and create preprocessing pipeline
2. **Dataset Loading**: Initialize dataset with preprocessing and batching
3. **Zero-shot Weight Generation**: Build classification weights from text embeddings
4. **Model Wrapping**: Integrate weights with `ModelWrapper` for consistent interface
5. **Multi-GPU Setup**: Enable parallel evaluation across available GPUs
6. **Accuracy Calculation**: Use `test_model_on_dataset` for final evaluation

The final accuracy is reported as a percentage, rounded to two decimal places.

**Sources:** [zeroshot.py:77-93]()

---

# Page: Fine-tuning Example

# Fine-tuning Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)

</details>



This document explains the minimal fine-tuning example implementation in `finetune.py`, which demonstrates how to fine-tune CLIP models on ImageNet using a simple training loop with proper initialization, data augmentation, and evaluation.

For zero-shot classification without fine-tuning, see [Zero-shot Classification](#6.1). For model wrapper utilities used in this example, see [Model Wrapper and Evaluation](#5.1).

## Purpose and Scope

The fine-tuning example serves as a standalone demonstration of:
- Loading and fine-tuning pre-trained CLIP models
- Proper initialization using zero-shot classifier weights
- Training loop implementation with evaluation
- Checkpoint saving and model persistence
- Integration with the dataset infrastructure

This example provides the foundation for understanding how individual models are fine-tuned before being combined into model soups.

## Command Line Interface

The script accepts multiple configuration parameters through command line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--data-location` | `~/data` | Root directory for datasets |
| `--model-location` | `~/ssd/checkpoints/soups` | Directory for saving checkpoints |
| `--batch-size` | `256` | Training batch size |
| `--epochs` | `8` | Number of training epochs |
| `--lr` | `2e-5` | Learning rate |
| `--wd` | `0.1` | Weight decay |
| `--model` | `ViT-B/32` | CLIP model architecture |
| `--warmup-length` | `500` | Learning rate warmup steps |
| `--custom-template` | `False` | Use simple template instead of OpenAI templates |
| `--timm-aug` | `False` | Enable timm data augmentation |

Sources: [finetune.py:17-77]()

## Model Initialization and Setup

```mermaid
flowchart TD
    LoadCLIP[clip.load] --> BaseModel["base_model, preprocess"]
    BaseModel --> ZeroShotClassifier[zeroshot_classifier]
    BaseModel --> ModelWrapperInit[ModelWrapper initialization]
    ZeroShotClassifier --> ClassifierWeights["clf (initial weights)"]
    ClassifierWeights --> ModelWrapperInit
    ModelWrapperInit --> WrappedModel[model with classification head]
    WrappedModel --> DataParallel[torch.nn.DataParallel]
    DataParallel --> FinalModel["Multi-GPU model"]
```

The fine-tuning process begins by loading a pre-trained CLIP model and creating proper initialization weights:

1. **Base Model Loading**: Uses `clip.load()` to load the specified CLIP architecture
2. **Zero-shot Classifier Creation**: Calls `zeroshot_classifier()` to generate initial classifier weights
3. **Model Wrapping**: Uses `ModelWrapper` to add a classification head initialized with zero-shot weights
4. **Multi-GPU Setup**: Applies `torch.nn.DataParallel` for distributed training

Sources: [finetune.py:88-110]()

## Dataset Configuration

```mermaid
flowchart LR
    subgraph "Training Data"
        ImageNet98p["ImageNet98p"]
        TrainPreprocess["train_preprocess"]
        TrainLoader["train_loader"]
    end
    
    subgraph "Test Data"
        ImageNet["ImageNet"]
        TestPreprocess["preprocess"]
        TestLoader["test_loader"]
    end
    
    subgraph "Preprocessing Options"
        TimmAug["transforms_imagenet_train"]
        CLIPPreprocess["CLIP preprocess"]
    end
    
    TimmAug --> TrainPreprocess
    CLIPPreprocess --> TrainPreprocess
    CLIPPreprocess --> TestPreprocess
    
    TrainPreprocess --> ImageNet98p
    TestPreprocess --> ImageNet
    
    ImageNet98p --> TrainLoader
    ImageNet --> TestLoader
```

The example uses a train/test split strategy:
- **Training**: `ImageNet98p` dataset (98% of ImageNet training set)
- **Testing**: Full `ImageNet` validation set
- **Preprocessing**: Optional timm augmentation for training, standard CLIP preprocessing for testing

Sources: [finetune.py:90-99]()

## Training Loop Architecture

```mermaid
flowchart TD
    subgraph "Training Setup"
        Optimizer[torch.optim.AdamW]
        Scheduler[cosine_lr scheduler]
        LossFunction[torch.nn.CrossEntropyLoss]
    end
    
    subgraph "Training Loop"
        EpochStart["For each epoch"]
        BatchLoop["For each batch"]
        Forward["Forward pass"]
        BackwardPass["loss.backward()"]
        GradClip["clip_grad_norm_"]
        OptimizerStep["optimizer.step()"]
        SchedulerStep["scheduler(step)"]
    end
    
    subgraph "Evaluation"
        ModelEval["model.eval()"]
        TestLoop["Test on validation set"]
        AccuracyCalc["Calculate accuracy"]
        SaveCheckpoint["Save checkpoint"]
    end
    
    Optimizer --> BatchLoop
    Scheduler --> SchedulerStep
    LossFunction --> Forward
    
    EpochStart --> BatchLoop
    BatchLoop --> Forward
    Forward --> BackwardPass
    BackwardPass --> GradClip
    GradClip --> OptimizerStep
    OptimizerStep --> SchedulerStep
    SchedulerStep --> BatchLoop
    
    BatchLoop --> ModelEval
    ModelEval --> TestLoop
    TestLoop --> AccuracyCalc
    AccuracyCalc --> SaveCheckpoint
    SaveCheckpoint --> EpochStart
```

The training implementation includes:
- **AdamW Optimizer**: With configurable learning rate and weight decay
- **Cosine Learning Rate Schedule**: With warmup period using `cosine_lr()` function
- **Gradient Clipping**: Limited to norm of 1.0 for training stability
- **Cross-entropy Loss**: Standard classification loss function
- **Checkpoint Saving**: Model state saved after each epoch

Sources: [finetune.py:112-182]()

## Text Template Configuration

The script supports two template options for generating text descriptions:

```mermaid
graph LR
    CustomTemplate["--custom-template"] --> SimpleTemplate["lambda x: f'a photo of a {x}.'"]
    DefaultOption["Default"] --> OpenAITemplate["openai_imagenet_template"]
    
    SimpleTemplate --> ZeroShotInit["Zero-shot classifier initialization"]
    OpenAITemplate --> ZeroShotInit
```

- **Custom Template**: Simple "a photo of a {classname}" format
- **OpenAI Template**: Full set of diverse prompt templates from `openai_imagenet_template`

The template choice affects the zero-shot classifier initialization, which serves as the starting point for fine-tuning.

Sources: [finetune.py:83-86]()

## Evaluation and Checkpointing

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        SetEvalMode["model.eval()"]
        NoGradContext["torch.no_grad()"]
        TestBatches["Iterate test batches"]
        CalculateAccuracy["correct / count"]
        PrintResults["Print validation accuracy"]
    end
    
    subgraph "Checkpoint Management"
        InitialSave["Save epoch 0 checkpoint"]
        EpochSave["Save after each epoch"]
        ModelPath["model_location/name_epoch.pt"]
        StateDict["model.module.state_dict()"]
    end
    
    SetEvalMode --> NoGradContext
    NoGradContext --> TestBatches
    TestBatches --> CalculateAccuracy
    CalculateAccuracy --> PrintResults
    PrintResults --> EpochSave
    
    InitialSave --> ModelPath
    EpochSave --> ModelPath
    StateDict --> ModelPath
```

The evaluation process:
1. **Model Evaluation**: Sets model to eval mode and disables gradients
2. **Accuracy Calculation**: Computes top-1 accuracy on validation set
3. **Progress Tracking**: Uses tqdm for progress visualization
4. **Checkpoint Saving**: Saves model state dictionary after each epoch

Checkpoints are saved with naming pattern `{name}_{epoch}.pt` where epoch 0 represents the initialized model before training.

Sources: [finetune.py:120-182]()

## Integration with Model Soups Pipeline

This fine-tuning example demonstrates the process used to create the 72 individual models that are later combined in the main model soups pipeline. The key integration points are:

- **ModelWrapper Usage**: Same wrapper class used in main pipeline evaluation
- **Checkpoint Format**: Compatible with model loading in `main.py`
- **Dataset Integration**: Uses same dataset classes as the main pipeline
- **Zero-shot Initialization**: Demonstrates the proper initialization technique

The fine-tuned models produced by this script can be directly used as inputs to the uniform and greedy soup creation processes documented in the main pipeline.

Sources: [finetune.py:1-183]()

---

# Page: Environment and Configuration

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.md](environment.md)
- [environment.yml](environment.yml)

</details>



This document covers the environment setup and configuration requirements for reproducing the Model Soups experiments. It includes installation instructions, dependency management, and development environment considerations. For specific hyperparameter configurations used across the 72 models, see [Hyperparameter Configuration](#7.2). For development-specific setup details, see [Development Environment](#7.3).

## Setup Overview

The repository provides two approaches for environment setup: an automated conda environment file approach and a manual step-by-step installation process. Both approaches result in identical Python environments suitable for running all experiments.

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Environment Setup"]
    Choice{"Choose Installation Method"}
    
    subgraph "Automated Setup"
        CondaFile["conda env create -f environment.yml"]
        ActivateAuto["conda activate model_soups"]
        AutoComplete["Automated Setup Complete"]
    end
    
    subgraph "Manual Setup"
        CreateEnv["conda create --name model_soups python=3.6"]
        ActivateManual["conda activate model_soups"]
        InstallPyTorch["conda install pytorch=1.7.1 torchvision cudatoolkit=11.0"]
        InstallCLIP["pip install git+https://github.com/openai/CLIP.git@40f5484..."]
        InstallDeps["pip install ftfy regex tqdm wget requests matplotlib pandas"]
        InstallImageNetV2["pip install git+https://github.com/modestyachts/ImageNetV2_pytorch"]
        ManualComplete["Manual Setup Complete"]
    end
    
    subgraph "Verification"
        TestImports["Test Python Imports"]
        VerifyComplete["Environment Ready"]
    end
    
    Start --> Choice
    Choice -->|"Recommended"| CondaFile
    Choice -->|"Alternative"| CreateEnv
    
    CondaFile --> ActivateAuto
    ActivateAuto --> AutoComplete
    
    CreateEnv --> ActivateManual
    ActivateManual --> InstallPyTorch
    InstallPyTorch --> InstallCLIP
    InstallCLIP --> InstallDeps
    InstallDeps --> InstallImageNetV2
    InstallImageNetV2 --> ManualComplete
    
    AutoComplete --> TestImports
    ManualComplete --> TestImports
    TestImports --> VerifyComplete
```

**Sources:** [environment.md:1-28](), [environment.yml:1-82]()

## Core Dependencies and Versions

The environment is built around specific versions of core packages to ensure reproducibility of the research results.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Framework"
        Python["python=3.6.13"]
        PyTorch["pytorch=1.7.1"]
        TorchVision["torchvision=0.8.2"]
        CUDA["cudatoolkit=11.0.221"]
    end
    
    subgraph "Model and Data Processing"
        CLIP["clip==1.0"]
        ImageNetV2["imagenetv2-pytorch==0.1"]
        PIL["pillow=8.3.1"]
        NumPy["numpy=1.19.2"]
    end
    
    subgraph "Utilities and Visualization"
        Matplotlib["matplotlib==3.3.4"]
        Pandas["pandas==1.1.5"]
        Requests["requests==2.27.1"]
        Wget["wget==3.2"]
        TQDM["tqdm==4.64.0"]
    end
    
    subgraph "Text Processing"
        FTFY["ftfy==6.0.3"]
        Regex["regex==2022.4.24"]
    end
    
    Python --> PyTorch
    PyTorch --> TorchVision
    PyTorch --> CUDA
    CLIP --> PyTorch
    CLIP --> PIL
    ImageNetV2 --> PyTorch
    NumPy --> PyTorch
    
    CLIP --> FTFY
    CLIP --> Regex
    
    Matplotlib --> NumPy
    Pandas --> NumPy
```

**Sources:** [environment.yml:5-82](), [environment.md:13-27]()

### Key Package Versions

| Package | Version | Purpose |
|---------|---------|---------|
| `python` | 3.6.13 | Base interpreter |
| `pytorch` | 1.7.1 | Deep learning framework |
| `torchvision` | 0.8.2 | Computer vision utilities |
| `cudatoolkit` | 11.0.221 | GPU acceleration |
| `clip` | 1.0 | CLIP model implementation |
| `imagenetv2-pytorch` | 0.1 | ImageNetV2 dataset utilities |
| `matplotlib` | 3.3.4 | Plotting and visualization |
| `pandas` | 1.1.5 | Data manipulation |

**Sources:** [environment.yml:44-80]()

## Installation Methods

### Recommended: Conda Environment File

The primary installation method uses the provided `environment.yml` file:

```bash
conda env create -f environment.yml
conda activate model_soups
```

This approach automatically installs all dependencies with pinned versions, ensuring exact reproducibility of the research environment.

**Sources:** [environment.md:3-8]()

### Alternative: Manual Installation

For users who prefer manual control or need to modify the environment, a step-by-step installation process is available:

1. **Create base environment:**
   ```bash
   conda create --name model_soups python=3.6
   conda activate model_soups
   ```

2. **Install PyTorch ecosystem:**
   ```bash
   conda install --yes -c pytorch pytorch=1.7.1 torchvision cudatoolkit=11.0
   ```

3. **Install CLIP with specific commit:**
   ```bash
   pip install git+https://github.com/openai/CLIP.git@40f5484c1c74edd83cb9cf687c6ab92b28d8b656
   ```

4. **Install additional dependencies:**
   ```bash
   pip install ftfy regex tqdm wget requests matplotlib pandas
   pip install git+https://github.com/modestyachts/ImageNetV2_pytorch
   ```

**Sources:** [environment.md:10-28]()

## Development Environment Considerations

The repository supports multiple development environments and tools, as indicated by the `.gitignore` configuration:

### Supported IDEs and Tools

```mermaid
graph LR
    subgraph "Development Tools"
        VSCode[".vscode"]
        PyCharm[".idea"]
        Jupyter[".ipynb_checkpoints"]
        Spyder[".spyderproject/.spyproject"]
    end
    
    subgraph "Python Environment Management"
        VirtualEnv["venv/"]
        Conda["ENV/"]
        Pyenv[".python-version"]
        Pipenv["Pipfile.lock"]
    end
    
    subgraph "Build and Distribution"
        EggInfo["*.egg-info/"]
        Wheels["wheels/"]
        Distribution["dist/"]
        Build["build/"]
    end
    
    subgraph "Testing and Coverage"
        PyTest[".pytest_cache/"]
        Coverage[".coverage"]
        Hypothesis[".hypothesis/"]
    end
```

**Sources:** [.gitignore:77-131]()

### Excluded Files and Directories

The `.gitignore` file indicates support for:
- **IDE configurations:** VS Code (`.vscode`), PyCharm (`.idea`)
- **Environment management:** Virtual environments (`venv/`, `ENV/`), conda environments
- **Testing frameworks:** pytest, coverage, hypothesis
- **Jupyter notebooks:** checkpoint files excluded
- **Python packaging:** build artifacts, egg-info directories excluded

**Sources:** [.gitignore:1-131]()

## Environment Variables and Paths

While not explicitly configured in the environment files, the codebase expects certain environment patterns:

- **Data location:** The system uses a configurable data path (typically `~/data`)
- **Model storage:** Downloaded models are stored in a designated directory
- **Results output:** Experiment results are written to the current working directory

For specific data path configuration, see [Dataset Acquisition](#4.1). For model-specific hyperparameter configurations, see [Hyperparameter Configuration](#7.2).

**Sources:** Based on overall codebase structure and common patterns in [environment.md:1-28]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.md](environment.md)
- [environment.yml](environment.yml)

</details>



This document provides comprehensive instructions for setting up the development and runtime environment required for the model-soups repository. It covers conda environment creation, dependency installation, and verification procedures necessary to run the model soup experiments and evaluation pipelines.

For information about hyperparameter configurations used in the experiments, see [7.2](#7.2). For development environment details including IDE and tooling setup, see [7.3](#7.3).

## Setup Methods Overview

The model-soups repository provides two primary methods for environment setup: an automated approach using the provided `environment.yml` file, and a manual step-by-step installation process. Both methods result in identical runtime environments but differ in convenience and control over the installation process.

### Environment Setup Process Flow

```mermaid
flowchart TD
    Start["Start Environment Setup"]
    CheckConda["Check conda availability"]
    ChooseMethod{"Choose setup method"}
    
    subgraph "Automated Setup"
        AutoYml["conda env create -f environment.yml"]
        AutoActivate["conda activate model_soups"]
        AutoVerify["Verify automated installation"]
    end
    
    subgraph "Manual Setup" 
        ManualCreate["conda create --name model_soups python=3.6"]
        ManualActivate["conda activate model_soups"]
        PyTorchInstall["Install PyTorch 1.7.1 + CUDA 11.0"]
        CLIPInstall["Install CLIP from specific commit"]
        AdditionalDeps["Install additional dependencies"]
        ManualVerify["Verify manual installation"]
    end
    
    Complete["Environment ready for use"]
    
    Start --> CheckConda
    CheckConda --> ChooseMethod
    ChooseMethod -->|"Recommended"| AutoYml
    ChooseMethod -->|"Custom control"| ManualCreate
    
    AutoYml --> AutoActivate
    AutoActivate --> AutoVerify
    AutoVerify --> Complete
    
    ManualCreate --> ManualActivate
    ManualActivate --> PyTorchInstall
    PyTorchInstall --> CLIPInstall
    CLIPInstall --> AdditionalDeps
    AdditionalDeps --> ManualVerify
    ManualVerify --> Complete
```

Sources: [environment.md:1-28](), [environment.yml:1-83]()

## Recommended Setup: Using environment.yml

The fastest and most reliable method uses the pre-configured `environment.yml` file that specifies exact versions for all dependencies.

### Quick Installation Commands

```bash
conda env create -f environment.yml
conda activate model_soups
```

This approach automatically installs all required packages with their exact versions as specified in the environment configuration file.

Sources: [environment.md:3-8]()

### Environment Specification Details

The `environment.yml` file defines a complete runtime environment with the following key specifications:

| Component | Version | Channel/Source |
|-----------|---------|----------------|
| Python | 3.6.13 | defaults |
| PyTorch | 1.7.1 | pytorch |
| torchvision | 0.8.2 | pytorch |  
| CUDA Toolkit | 11.0.221 | pytorch |
| NumPy | 1.19.2 | defaults |
| CLIP | 1.0 | pip (OpenAI) |
| ImageNetV2 | 0.1 | pip (GitHub) |

Sources: [environment.yml:43-44](), [environment.yml:51](), [environment.yml:10](), [environment.yml:35](), [environment.yml:62](), [environment.yml:66]()

## Manual Setup: Step-by-Step Installation

For users requiring more control over the installation process or troubleshooting dependency conflicts, the manual setup approach provides explicit control over each component.

### Core Environment Creation

```bash
conda create --name model_soups python=3.6
conda activate model_soups
```

### PyTorch and CUDA Installation

```bash
conda install --yes -c pytorch pytorch=1.7.1 torchvision cudatoolkit=11.0
```

This installs PyTorch with CUDA 11.0 support, which is essential for GPU acceleration during model evaluation and training operations.

### CLIP Installation

```bash
pip install ftfy regex tqdm
pip install git+https://github.com/openai/CLIP.git@40f5484c1c74edd83cb9cf687c6ab92b28d8b656
```

The CLIP installation uses a specific commit hash (`40f5484c1c74edd83cb9cf687c6ab92b28d8b656`) to ensure reproducibility across different installations and prevent version drift issues.

### Additional Dependencies

```bash
pip install wget
pip install git+https://github.com/modestyachts/ImageNetV2_pytorch
pip install requests
pip install matplotlib
pip install pandas
```

Sources: [environment.md:10-28]()

## Dependency Architecture

The environment setup creates a layered dependency structure optimized for computer vision research and model evaluation workflows.

```mermaid
graph TB
    subgraph "Base Environment"
        Python36["python=3.6.13"]
        Conda["conda environment manager"]
    end
    
    subgraph "Core ML Framework"
        PyTorch["pytorch=1.7.1"]
        TorchVision["torchvision=0.8.2"]
        CUDA["cudatoolkit=11.0.221"]
        NumPy["numpy=1.19.2"]
    end
    
    subgraph "Vision Models"
        CLIP["clip=1.0<br/>@40f5484c1c74edd83cb9cf687c6ab92b28d8b656"]
        CLIPDeps["ftfy, regex, tqdm"]
    end
    
    subgraph "Dataset Support"
        ImageNetV2["imagenetv2-pytorch=0.1"]
        Requests["requests=2.27.1"]
        Wget["wget=3.2"]
    end
    
    subgraph "Analysis Tools"
        Matplotlib["matplotlib=3.3.4"]
        Pandas["pandas=1.1.5"]
    end
    
    subgraph "Development Tools"
        Pylint["pylint=2.9.6"]
        Astroid["astroid=2.6.6"]
    end
    
    Python36 --> PyTorch
    Python36 --> NumPy
    PyTorch --> TorchVision
    PyTorch --> CUDA
    
    NumPy --> CLIP
    CLIPDeps --> CLIP
    
    Python36 --> ImageNetV2
    Python36 --> Requests
    Python36 --> Wget
    
    NumPy --> Matplotlib
    Python36 --> Pandas
    
    Python36 --> Pylint
    Pylint --> Astroid
```

Sources: [environment.yml:43](), [environment.yml:44](), [environment.yml:51](), [environment.yml:10](), [environment.yml:35](), [environment.yml:62](), [environment.yml:66](), [environment.yml:75](), [environment.yml:79](), [environment.yml:69](), [environment.yml:70](), [environment.yml:42](), [environment.yml:6]()

## Environment Validation

After completing either setup method, verify the installation by checking key components:

### Python and Core Packages

```bash
python --version  # Should output: Python 3.6.13
python -c "import torch; print(torch.__version__)"  # Should output: 1.7.1
python -c "import torchvision; print(torchvision.__version__)"  # Should output: 0.8.2+cu110
```

### CLIP Integration

```bash
python -c "import clip; print('CLIP installed successfully')"
```

### CUDA Availability

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'CUDA version: {torch.version.cuda}')"
```

The CUDA version should report `11.0` for compatibility with the pre-trained models and evaluation scripts.

Sources: [environment.yml:44](), [environment.yml:51](), [environment.yml:10](), [environment.yml:62]()

## Integration with Model Soups Pipeline

The configured environment directly supports the core model soups functionality through several key integrations:

```mermaid
graph LR
    subgraph "Environment Components"
        PyTorch["pytorch=1.7.1"]
        CLIP["clip=1.0"]
        ImageNetV2["imagenetv2-pytorch=0.1"]
        Matplotlib["matplotlib=3.3.4"]
    end
    
    subgraph "Model Soups Pipeline"
        MainPy["main.py execution"]
        ModelEval["Individual model evaluation"] 
        SoupCreation["Soup creation algorithms"]
        Visualization["Results plotting"]
    end
    
    subgraph "Supporting Scripts"
        LearnedByLayer["learned_bylayer.py"]
        WiseFTExample["wise-ft-example.py"]
        ZeroShot["zeroshot.py"]
        FineTune["finetune.py"]
    end
    
    PyTorch --> MainPy
    PyTorch --> ModelEval
    PyTorch --> SoupCreation
    
    CLIP --> MainPy
    CLIP --> LearnedByLayer
    CLIP --> WiseFTExample
    CLIP --> ZeroShot
    CLIP --> FineTune
    
    ImageNetV2 --> ModelEval
    Matplotlib --> Visualization
```

Sources: [environment.yml:44](), [environment.yml:62](), [environment.yml:66](), [environment.yml:69]()

## Common Issues and Troubleshooting

### CUDA Compatibility

The environment specifies CUDA 11.0, which requires compatible GPU drivers. If CUDA is unavailable, PyTorch will fall back to CPU execution with significantly reduced performance for model evaluation tasks.

### Python Version Constraints

The environment uses Python 3.6.13, which is required for compatibility with the specific PyTorch and CLIP versions. Newer Python versions may cause import errors or incompatible behavior.

### Memory Requirements

The model evaluation pipeline requires substantial RAM (recommended 16GB+) and GPU memory (8GB+ VRAM) for efficient batch processing of the 72 pre-trained models across multiple datasets.

Sources: [environment.yml:43](), [environment.yml:44](), [environment.yml:10]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hparam_info.json](hparam_info.json)

</details>



This document describes the hyperparameter configurations used for the 72 fine-tuned CLIP models in the model-soups repository. These configurations define the training settings that produced the diverse set of models used in model soup experiments.

For information about the environment setup and dependencies, see [Environment Setup](#7.1). For details about the model download and management process, see [Model Download and Management](#2.1).

## Configuration Overview

The hyperparameter configurations for all 72 models are stored in `hparam_info.json`, which contains the specific training settings used to fine-tune each CLIP model. These configurations vary across multiple dimensions to create a diverse ensemble of models with different training characteristics.

**Hyperparameter Configuration Structure**

```mermaid
graph TB
    hparam_info["hparam_info.json"]
    
    subgraph "Model Types"
        model_0["model_0<br/>LP initialization"]
        models_1_71["models_1-71<br/>Fine-tuned variants"]
    end
    
    subgraph "Hyperparameter Categories"
        aug["aug<br/>Data Augmentation"]
        wd["wd<br/>Weight Decay"]
        lr["lr<br/>Learning Rate"]
        mix["mix<br/>Mixup Probability"]
        smoothing["smoothing<br/>Label Smoothing"]
        epochs["epochs<br/>Training Epochs"]
    end
    
    hparam_info --> model_0
    hparam_info --> models_1_71
    
    models_1_71 --> aug
    models_1_71 --> wd
    models_1_71 --> lr
    models_1_71 --> mix
    models_1_71 --> smoothing
    models_1_71 --> epochs
```

Sources: [hparam_info.json:1-1]()

## Hyperparameter Dimensions

The fine-tuned models (models 1-71) use six key hyperparameter dimensions that control different aspects of the training process:

### Data Augmentation (`aug`)
- **RandAugment variants**: `rand-m{magnitude}-n{num_ops}` format
- **Magnitude range**: 1-20 (e.g., `rand-m12-n1`, `rand-m20-n0`)  
- **Number of operations**: 0-2
- **Null augmentation**: No augmentation applied

### Weight Decay (`wd`)
- **Range**: 8.191743025272303e-05 to 0.5273501016378894
- **Distribution**: Log-uniform distribution across several orders of magnitude
- **Purpose**: Regularization to prevent overfitting

### Learning Rate (`lr`) 
- **Range**: 1.0006113268361033e-06 to 9.994734231913916e-05
- **Distribution**: Log-uniform distribution
- **Scale**: Micro to moderate learning rates for fine-tuning

### Mixup Probability (`mix`)
- **Range**: 0.0 to 0.8687675251406344
- **Purpose**: Data augmentation through linear interpolation of samples
- **Zero values**: Many models use no mixup (mix=0)

### Label Smoothing (`smoothing`)
- **Range**: 0.0 to 0.22517871352925306  
- **Purpose**: Regularization technique for label confidence
- **Zero values**: Many models use no label smoothing

### Training Epochs (`epochs`)
- **Range**: 4 to 16 epochs
- **Distribution**: Relatively short training periods for fine-tuning
- **Most common**: 10-14 epochs

**Hyperparameter Value Ranges**

```mermaid
graph LR
    subgraph "Value Ranges"
        aug_range["aug<br/>rand-m1-n0 to rand-m20-n2<br/>+ null"]
        wd_range["wd<br/>8.19e-05 to 0.527<br/>Log-uniform"]
        lr_range["lr<br/>1.00e-06 to 9.99e-05<br/>Log-uniform"]
        mix_range["mix<br/>0.0 to 0.869<br/>Uniform"]
        smooth_range["smoothing<br/>0.0 to 0.225<br/>Uniform"]
        epoch_range["epochs<br/>4 to 16<br/>Discrete"]
    end
    
    subgraph "Usage in Training"
        fine_tuning["Fine-tuning Process"]
        model_diversity["Model Diversity"]
        soup_performance["Soup Performance"]
    end
    
    aug_range --> fine_tuning
    wd_range --> fine_tuning
    lr_range --> fine_tuning
    mix_range --> fine_tuning
    smooth_range --> fine_tuning
    epoch_range --> fine_tuning
    
    fine_tuning --> model_diversity
    model_diversity --> soup_performance
```

Sources: [hparam_info.json:1-1]()

## Special Model Configurations

### Model 0: Linear Probe Baseline
Model 0 serves as a special baseline with only linear probe (LP) initialization, containing no fine-tuning hyperparameters:

```json
"model_0": {"info": "LP initialization"}
```

This model represents the zero-shot CLIP performance without any fine-tuning, serving as a baseline for comparison with the fine-tuned variants.

### Duplicate Configurations
Some models share identical hyperparameter configurations:
- **Models 4 and 5**: Both use `rand-m7-n1` augmentation with identical `wd`, `lr`, `mix`, `smoothing`, and `epochs` values

This duplication may represent different random seeds or initialization variations with the same hyperparameter settings.

Sources: [hparam_info.json:1-1]()

## Configuration Distribution Analysis

The hyperparameter configurations show strategic diversity across the parameter space:

**Configuration Categories by Frequency**

| Parameter | Null/Zero Values | Non-zero Values | Unique Configurations |
|-----------|------------------|-----------------|----------------------|
| `aug` | 25 models | 46 models | 32 unique patterns |
| `wd` | 0 models | 71 models | 71 unique values |
| `lr` | 0 models | 71 models | 71 unique values |
| `mix` | 35 models | 36 models | 36 unique values |
| `smoothing` | 40 models | 31 models | 31 unique values |
| `epochs` | 0 models | 71 models | 9 unique values (4-16) |

**Hyperparameter Space Coverage**

```mermaid
graph TD
    subgraph "Augmentation Strategies"
        no_aug["No Augmentation<br/>25 models"]
        light_aug["Light Augmentation<br/>rand-m1 to rand-m9"]
        heavy_aug["Heavy Augmentation<br/>rand-m10 to rand-m20"]
    end
    
    subgraph "Regularization Combinations"
        high_reg["High Regularization<br/>High wd + smoothing"]
        med_reg["Medium Regularization<br/>Moderate wd or smoothing"]
        low_reg["Low Regularization<br/>Low wd, no smoothing"]
    end
    
    subgraph "Training Duration"
        short_train["Short Training<br/>4-6 epochs"]
        med_train["Medium Training<br/>7-11 epochs"]
        long_train["Long Training<br/>12-16 epochs"]
    end
    
    subgraph "Model Diversity"
        conservative["Conservative Models<br/>Low lr, no mixup"]
        aggressive["Aggressive Models<br/>High lr, high mixup"]
        balanced["Balanced Models<br/>Mixed settings"]
    end
    
    no_aug --> low_reg
    light_aug --> med_reg
    heavy_aug --> high_reg
    
    short_train --> conservative
    med_train --> balanced
    long_train --> aggressive
```

Sources: [hparam_info.json:1-1]()

## Integration with Model Pipeline

The hyperparameter configurations integrate with the model soups pipeline through several key mechanisms:

**Configuration Usage in Pipeline**

```mermaid
graph TB
    subgraph "Configuration Source"
        hparam_json["hparam_info.json<br/>72 model configs"]
    end
    
    subgraph "Model Management"
        download["Model Download<br/>--download-models"]
        model_files["Individual Model Files<br/>checkpoint_*.pt"]
    end
    
    subgraph "Evaluation Process"
        individual_eval["Individual Evaluation<br/>--eval-individual-models"]
        performance_data["Performance Results<br/>individual_model_results.jsonl"]
    end
    
    subgraph "Soup Creation"
        uniform_soup["Uniform Soup<br/>Equal weighting"]
        greedy_soup["Greedy Soup<br/>Performance-based selection"]
    end
    
    hparam_json --> download
    download --> model_files
    model_files --> individual_eval
    individual_eval --> performance_data
    performance_data --> uniform_soup
    performance_data --> greedy_soup
```

Sources: [hparam_info.json:1-1]()

## Hyperparameter Impact on Model Soups

The diverse hyperparameter configurations serve multiple purposes in the model soups framework:

1. **Model Diversity**: Different training settings produce models with varying inductive biases
2. **Performance Variation**: Models perform differently across datasets due to hyperparameter choices  
3. **Complementary Strengths**: Some models excel on specific datasets or conditions
4. **Soup Robustness**: Averaging diverse models improves robustness compared to individual models

The greedy soup algorithm leverages this diversity by selecting models based on their individual performance contributions, while the uniform soup provides a baseline that treats all non-baseline models equally regardless of their specific hyperparameter configurations.

Sources: [hparam_info.json:1-1]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document outlines the development environment configuration and tooling patterns used in the model-soups repository, as inferred from the project's `.gitignore` file and development practices. It covers the Python development stack, environment management approaches, IDE integration, and quality assurance tooling that developers should expect when working with this codebase.

For information about setting up the conda environment and dependencies, see [Environment Setup](#7.1). For details about runtime hyperparameter configurations, see [Hyperparameter Configuration](#7.2).

## Python Development Stack

The development environment is built around a comprehensive Python ecosystem that supports machine learning research and experimentation.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Python Runtime Environment"
        PyVersion[".python-version"<br/>pyenv version management]
        VirtEnv["Virtual Environments"<br/>venv/, .venv, ENV/]
        PipEnv["Pipenv Support"<br/>Pipfile management"]
    end
    
    subgraph "Development Tools"
        JupyterNB[".ipynb_checkpoints"<br/>Jupyter Notebook development]
        IPython["profile_default/"<br/>IPython configuration"]
        Testing[".pytest_cache/"<br/>pytest testing framework]
        Coverage[".coverage"<br/>Code coverage analysis"]
    end
    
    subgraph "IDE Integration"
        VSCode[".vscode/"<br/>Visual Studio Code settings"]
        IntelliJ[".idea/"<br/>IntelliJ/PyCharm configuration"]
        Spyder[".spyderproject"<br/>Spyder IDE settings"]
        Rope[".ropeproject"<br/>Python refactoring tools"]
    end
    
    subgraph "Distribution and Packaging"
        BuildArtifacts["build/, dist/"<br/>Package build outputs"]
        EggInfo["*.egg-info/"<br/>Package metadata"]
        Wheels["wheels/"<br/>Python wheel packages"]
    end
    
    PyVersion --> VirtEnv
    VirtEnv --> JupyterNB
    VirtEnv --> Testing
    Testing --> Coverage
    
    VSCode --> VirtEnv
    IntelliJ --> VirtEnv
    
    VirtEnv --> BuildArtifacts
    BuildArtifacts --> EggInfo
    BuildArtifacts --> Wheels
```

Sources: [.gitignore:84-131]()

## Environment Management

The repository supports multiple Python environment management approaches, providing flexibility for different development workflows.

### Supported Environment Tools

| Tool | Configuration Files | Purpose |
|------|-------------------|---------|
| `pyenv` | `.python-version` | Python version management |
| `venv` | `venv/`, `.venv` | Standard library virtual environments |
| `pipenv` | `Pipfile`, `Pipfile.lock` | Package and environment management |
| `conda` | Environment files (see [Environment Setup](#7.1)) | Scientific Python distribution |

### Environment Isolation Patterns

```mermaid
graph LR
    subgraph "Environment Types"
        GlobalPython["Global Python"<br/>System installation]
        PyenvManaged[".python-version"<br/>pyenv managed versions]
        VirtualEnvs["Virtual Environments"<br/>venv/, .venv, ENV/"]
        CondaEnvs["Conda Environments"<br/>Scientific packages"]
    end
    
    subgraph "Ignored Artifacts"
        EnvBackups["env.bak/, venv.bak/"<br/>Environment backups]
        EnvFiles[".env"<br/>Environment variables"]
        PipenvCache["__pypackages__/"<br/>PEP 582 packages"]
    end
    
    GlobalPython --> PyenvManaged
    PyenvManaged --> VirtualEnvs
    VirtualEnvs --> CondaEnvs
    
    VirtualEnvs --> EnvBackups
    VirtualEnvs --> EnvFiles
    VirtualEnvs --> PipenvCache
```

Sources: [.gitignore:84-111]()

## Development Tools and Workflow

The development environment supports interactive development, testing, and experimentation workflows typical of machine learning research.

### Interactive Development

The project supports Jupyter notebook development for experimentation and analysis:

- **Jupyter Notebooks**: Checkpoint files are ignored via `.ipynb_checkpoints` pattern
- **IPython Integration**: Custom profiles supported through `profile_default/` and `ipython_config.py`
- **Interactive Analysis**: Supports the iterative development common in ML research

### Testing and Quality Assurance

```mermaid
graph TB
    subgraph "Testing Framework"
        PyTest[".pytest_cache/"<br/>pytest test runner]
        NosetTests["nosetests.xml"<br/>Legacy test support]
        Hypothesis[".hypothesis/"<br/>Property-based testing"]
    end
    
    subgraph "Coverage Analysis"
        CoverageFiles[".coverage, .coverage.*"<br/>Coverage data files]
        CoverageXML["coverage.xml"<br/>XML coverage reports"]
        CoverageHTML["htmlcov/"<br/>HTML coverage reports"]
        CoverageText["*.cover, *.py,cover"<br/>Text coverage files"]
    end
    
    subgraph "Quality Tools"
        MyPy[".mypy_cache/"<br/>Static type checking"]
        Pyre[".pyre/"<br/>Facebook's type checker"]
        ToxNox[".tox/, .nox/"<br/>Testing automation"]
    end
    
    PyTest --> CoverageFiles
    CoverageFiles --> CoverageXML
    CoverageFiles --> CoverageHTML
    CoverageFiles --> CoverageText
    
    PyTest --> MyPy
    PyTest --> Pyre
    ToxNox --> PyTest
```

Sources: [.gitignore:40-52](), [.gitignore:123-129]()

## IDE Integration

The development environment is configured to work with multiple popular Python IDEs and editors.

### Supported IDEs

| IDE | Configuration Directory | Features |
|-----|------------------------|----------|
| Visual Studio Code | `.vscode/` | Python extension, debugging, Jupyter |
| IntelliJ IDEA/PyCharm | `.idea/` | Professional Python development |
| Spyder | `.spyderproject`, `.spyproject` | Scientific Python IDE |

### Code Analysis Tools

The environment supports advanced Python development tools:

- **Rope**: Python refactoring library (`.ropeproject`)
- **MyPy**: Static type checking (`.mypy_cache/`)
- **Pyre**: Facebook's type checker (`.pyre/`)

Sources: [.gitignore:115-131]()

## Package Development and Distribution

The development environment supports full Python package development lifecycle.

### Build and Distribution Artifacts

```mermaid
graph TB
    subgraph "Source Code"
        PythonSource["*.py files"<br/>Source code]
        SetupFiles["setup.py, pyproject.toml"<br/>Package configuration"]
    end
    
    subgraph "Build Process"
        BuildDir["build/"<br/>Build temporary files]
        DistDir["dist/"<br/>Distribution packages"]
        EggInfo["*.egg-info/"<br/>Package metadata"]
    end
    
    subgraph "Distribution Formats"
        Wheels["wheels/"<br/>Wheel packages"]
        Eggs["*.egg"<br/>Legacy egg format"]
        TarBalls["*.tar.gz"<br/>Source distributions"]
    end
    
    subgraph "Installation Artifacts"
        SitePackages["site-packages/"<br/>Installed packages"]
        InstallCfg[".installed.cfg"<br/>Installation configuration"]
        Manifest["MANIFEST"<br/>File manifest"]
    end
    
    PythonSource --> BuildDir
    SetupFiles --> BuildDir
    BuildDir --> DistDir
    BuildDir --> EggInfo
    
    DistDir --> Wheels
    DistDir --> Eggs
    DistDir --> TarBalls
    
    Wheels --> SitePackages
    SitePackages --> InstallCfg
    BuildDir --> Manifest
```

Sources: [.gitignore:9-28]()

## Additional Development Patterns

### Framework Support

While primarily a machine learning repository, the environment supports web framework development patterns:

- **Django**: Configured for `*.log`, `local_settings.py`, `db.sqlite3` exclusions
- **Flask**: Supports `instance/`, `.webassets-cache` patterns
- **Scrapy**: Web scraping framework support (`.scrapy`)

### Documentation and Deployment

The environment supports documentation generation and deployment workflows:

- **Sphinx Documentation**: Build artifacts ignored (`docs/_build/`)
- **MkDocs**: Static site generation (`/site`)
- **PyInstaller**: Executable creation (`*.manifest`, `*.spec`)

Sources: [.gitignore:58-76](), [.gitignore:120-121]()