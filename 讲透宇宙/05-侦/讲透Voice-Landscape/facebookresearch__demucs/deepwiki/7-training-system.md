<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 7 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/grids/repro.py](demucs/grids/repro.py)
- [demucs/train.py](demucs/train.py)
- [docs/training.md](docs/training.md)

</details>



This document outlines the training system used in Demucs for training music source separation models. It covers dataset preparation, model architecture selection, configuration management, training workflow, and model evaluation and export. For information about using pre-trained models for audio separation, see [Command-Line Interface](#3) and [Python API](#4).

## System Architecture

The training system in Demucs is built around several key components that work together to facilitate the training of source separation models.

```mermaid
graph TD
    User([User]) --> DoraRun["dora run command"]
    DoraRun --> TrainPy["train.py main()"]
    
    TrainPy --> GetSolver["get_solver()"]
    GetSolver --> DataPipeline["Dataset Preparation"]
    GetSolver --> ModelSetup["Model Setup"]
    GetSolver --> OptimSetup["Optimizer Setup"]
    GetSolver --> SolverInit["Solver Initialization"]
    
    DataPipeline --> GetDatasets["get_datasets()"]
    GetDatasets --> DataLoaders["Train/Valid Loaders"]
    
    ModelSetup --> GetModel["get_model()"]
    GetModel --> ModelArch["Model Architecture"]
    
    OptimSetup --> GetOptimizer["get_optimizer()"]
    GetOptimizer --> Optimizer["Optimizer Configuration"]
    
    SolverInit --> Solver["Solver class"]
    Solver --> TrainMethod["solver.train()"]
    
    TrainMethod --> Training["Training Loop"]
    Training --> Evaluation["Evaluation"]
    Evaluation --> Checkpoints["Checkpointing"]
    
    Checkpoints --> ExportTool["tools.export"]
    ExportTool --> ReleasedModel["Released Model"]
```

The main components are:
- **Dataset Preparation**: Handles loading and preprocessing audio datasets
- **Model Setup**: Initializes model architecture based on configuration
- **Optimizer Setup**: Configures the optimization algorithm
- **Training Loop**: Executes training iterations, loss calculation, and backpropagation
- **Evaluation**: Assesses model performance during and after training
- **Export**: Prepares trained models for use in separation

Sources: [demucs/train.py:1-251]()

## Dataset Preparation

The training system supports multiple dataset formats and sources:

```mermaid
flowchart TD
    A["get_datasets()"] --> B{"Use MusDB?"}
    B -->|"Yes"| C["get_musdb_wav_datasets()"]
    B -->|"No"| D["Empty Sets"]
    
    A --> E{"Use WAV?"}
    E -->|"Yes"| F["get_wav_datasets()"]
    
    A --> G{"Use WAV2?"}
    G -->|"Yes"| H["get_wav_datasets(wav2)"]
    
    C --> I["train_set, valid_set"]
    D --> I
    F --> J["extra_train_set, extra_valid_set"]
    H --> K["extra_train_set2, extra_valid_set2"]
    
    J --> L["ConcatDataset"]
    K --> L
    I --> L
    
    L --> M["Augmentation"]
    M --> N["RepitchedWrapper"]
    
    N --> O["DataLoader"]
    O --> P["Distributed DataLoader"]
```

### Supported Datasets

| Dataset Type | Description | Configuration |
|--------------|-------------|---------------|
| **MusDB HQ** | Standard benchmark dataset for music source separation | Path set in `conf/config.yaml` under `dset.musdb` |
| **Custom WAV datasets** | User-provided WAV files organized by source | Path set in `conf/config.yaml` under `dset.wav` |
| **Automix dataset** | Generated dataset aligning BPM, first beat, and pitches | Created using `tools/automix.py` |

The dataset loading is managed by the `get_datasets()` function [demucs/train.py:109-148](), which loads both training and validation sets. It can combine multiple datasets with configurable weighting:

```python
# From demucs/train.py
def get_datasets(args):
    if args.dset.use_musdb:
        train_set, valid_set = get_musdb_wav_datasets(args.dset)
    else:
        train_set, valid_set = [], []
    if args.dset.wav:
        extra_train_set, extra_valid_set = get_wav_datasets(args.dset)
        train_set = ConcatDataset([train_set, extra_train_set])
        valid_set = ConcatDataset([valid_set, extra_valid_set])
    # ... additional dataset handling
```

Dataset metadata is cached to speed up loading. If a dataset changes, the cache can be cleared by deleting the `metadata` folder.

Sources: [demucs/train.py:109-148](), [docs/training.md:8-43]()

## Model Architecture Selection

The training system supports several model architectures:

```mermaid
graph TD
    subgraph "Model Selection"
        GetModel["get_model()"] --> ModelCheck{"Which model?"}
        ModelCheck -->|"model=demucs"| Demucs["Demucs Class"]
        ModelCheck -->|"model=hdemucs"| HDemucs["HDemucs Class"]
        ModelCheck -->|"model=htdemucs"| HTDemucs["HTDemucs Class"]
        ModelCheck -->|"model=torch_hdemucs"| TorchHDemucs["TorchHDemucsWrapper"]
    end
    
    subgraph "Model Parameters"
        Params["Common Parameters:
        - sources
        - audio_channels
        - samplerate
        - segment"]
    end
    
    Params --> Demucs
    Params --> HDemucs
    Params --> HTDemucs
    Params --> TorchHDemucs
    
    Demucs --> ModelInstance["Model Instance"]
    HDemucs --> ModelInstance
    HTDemucs --> ModelInstance
    TorchHDemucs --> ModelInstance
```

### Available Architectures

| Architecture | Description | Class |
|--------------|-------------|-------|
| **demucs** | Original time-domain model | `Demucs` |
| **hdemucs** | Hybrid Demucs (v3) with time and frequency domain processing | `HDemucs` |
| **htdemucs** | Hybrid Transformer Demucs (v4) with cross-domain transformer | `HTDemucs` |
| **torch_hdemucs** | TorchAudio implementation of HDemucs | `TorchHDemucsWrapper` |

Model selection and initialization is handled by the `get_model()` function [demucs/train.py:57-72]():

```python
def get_model(args):
    extra = {
        'sources': list(args.dset.sources),
        'audio_channels': args.dset.channels,
        'samplerate': args.dset.samplerate,
        'segment': args.model_segment or 4 * args.dset.segment,
    }
    klass = {
        'demucs': Demucs,
        'hdemucs': HDemucs,
        'htdemucs': HTDemucs,
        'torch_hdemucs': TorchHDemucsWrapper,
    }[args.model]
    kw = OmegaConf.to_container(getattr(args, args.model), resolve=True)
    model = klass(**extra, **kw)
    return model
```

Sources: [demucs/train.py:57-72](), [docs/training.md:92-103]()

## Training Configuration and Experimentation

The training system uses Hydra for configuration management and Dora for experiment tracking.

```mermaid
flowchart TD
    A["Hydra Config"] --> B["conf/config.yaml"]
    B --> C["Base Configuration"]
    
    B --> D["Model Configs"]
    D --> D1["demucs: {...}"]
    D --> D2["hdemucs: {...}"]
    D --> D3["htdemucs: {...}"]
    
    B --> E["Dataset Configs"]
    E --> E1["dset: {...}"]
    
    B --> F["Optimizer Configs"]
    F --> F1["optim: {...}"]
    
    G["Command-line Overrides"] --> H["Final Config"]
    C --> H
    D --> H
    E --> H
    F --> H
    
    H --> I["Dora Experiment"]
    I --> J["Unique Signature"]
    J --> K["Experiment Folder"]
    K --> L["Checkpoints"]
    K --> M["Logs"]
    
    N["dora run Command"] --> G
    O["dora grid Command"] --> P["Grid Search"]
    P --> N
```

### Configuration System

The configuration system uses a hierarchical structure:

| Configuration Type | Description | Location |
|-------------------|-------------|----------|
| **Base Configuration** | Core settings and defaults | `conf/config.yaml` |
| **Model-specific** | Parameters for each model architecture | Model-specific sections in `conf/config.yaml` |
| **Dataset Configuration** | Dataset paths and parameters | `conf/dset/*.yaml` |
| **Variant Configuration** | Predefined parameter combinations | `conf/variant/*.yaml` |

### Dora Experiment Management

The training system uses [Dora](https://github.com/facebookresearch/dora) for experiment management, providing:

1. **Unique Experiment Signatures**: Each hyperparameter combination gets a unique hash (e.g., `9357e12e`)
2. **Automatic Checkpointing**: Experiments can be stopped and resumed seamlessly
3. **Experiment Tracking**: Logs and metrics stored in experiment-specific folders
4. **Grid Search**: Easy exploration of multiple hyperparameter combinations

Key Dora commands:

```bash
# Get information about an experiment
dora info -f 81de367c

# Run an experiment with the same hyperparameters as a previous one
dora run -d -f 81de367c

# Run an experiment with modified hyperparameters
dora run -d -f 81de367c hdemucs.channels=32
```

Sources: [docs/training.md:45-81](), [docs/training.md:84-91](), [demucs/train.py:207-243]()

## Training Loop and Optimizer

The training loop is implemented in the `Solver` class and handles all aspects of model training.

```mermaid
graph TD
    subgraph "Optimizer Setup"
        A["get_optimizer()"] --> B["Create Parameter Groups"]
        B --> C{"Optimizer Type"}
        C -->|"optim=adam"| D["torch.optim.Adam"]
        C -->|"optim=adamw"| E["torch.optim.AdamW"]
        D --> F["Configured Optimizer"]
        E --> F
    end
    
    subgraph "Training Loop"
        G["solver.train()"] --> H["For each epoch"]
        H --> I["For each batch"]
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Optimizer Step"]
        M --> N["Update EMA"]
        N --> O{"Checkpoint?"}
        O -->|"Yes"| P["Save Checkpoint"]
        O -->|"No"| I
        P --> Q{"Evaluate?"}
        Q -->|"Yes"| R["Evaluate Model"]
        Q -->|"No"| H
        R --> H
    end
```

### Optimizer Configuration

The optimizer is configured by the `get_optimizer()` function [demucs/train.py:75-106]():

```python
def get_optimizer(model, args):
    seen_params = set()
    other_params = []
    groups = []
    for n, module in model.named_modules():
        if hasattr(module, "make_optim_group"):
            group = module.make_optim_group()
            params = set(group["params"])
            assert params.isdisjoint(seen_params)
            seen_params |= set(params)
            groups.append(group)
    # ... parameter grouping logic
    if args.optim.optim == "adam":
        return torch.optim.Adam(
            parameters,
            lr=args.optim.lr,
            betas=(args.optim.momentum, args.optim.beta2),
            weight_decay=args.optim.weight_decay,
        )
    elif args.optim.optim == "adamw":
        return torch.optim.AdamW(
            parameters,
            lr=args.optim.lr,
            betas=(args.optim.momentum, args.optim.beta2),
            weight_decay=args.optim.weight_decay,
        )
```

This function creates parameter groups for different model components and initializes either the Adam or AdamW optimizer based on configuration.

### Data Augmentation

The training system supports data augmentation, particularly repitching for vocals through the `RepitchedWrapper` class:

```python
# Applying repitching augmentation
if args.augment.repitch.proba:
    vocals = []
    if 'vocals' in args.dset.sources:
        vocals.append(args.dset.sources.index('vocals'))
    else:
        logger.warning('No vocal source found')
    if args.augment.repitch.proba:
        train_set = RepitchedWrapper(train_set, vocals=vocals, **args.augment.repitch)
```

This augmentation helps the model generalize better to vocals with varying pitches.

Sources: [demucs/train.py:75-106](), [demucs/train.py:180-188]()

## Model Evaluation and Export

The training system includes tools for evaluating models and exporting them for use in separation.

```mermaid
flowchart TD
    A["Trained Model"] --> B["Evaluation"]
    B --> C["SDR Metrics"]
    
    A --> D["Model Export"]
    D --> E["tools/export.py"]
    E --> F["Exported Model in release_models/"]
    
    F --> G["Single Model Use"]
    F --> H["Bag of Models"]
    
    H --> I["Custom YAML Configuration"]
    I --> J["Weighted Combination"]
    
    G --> K["Use with demucs command"]
    J --> K
```

### Evaluation Metrics

Models are evaluated using:

| Metric | Description | Frequency |
|--------|-------------|-----------|
| **MDX SDR** | Signal-to-Distortion Ratio definition from the MDX competition | Every 20 epochs |
| **Old-style SDR** | Original SDR definition | End of training |

### Model Export

Trained models can be exported using the `tools/export.py` script:

```bash
python -m tools.export 9357e12e [OTHER SIGS ...]
```

The exported models are stored in `release_models/` and can be used with the `demucs` separation command:

```bash
demucs --repo ./release_models -n 9357e12e my_track.mp3
```

### Bag of Models

Multiple models can be combined into a "bag of models" for better performance by creating a YAML configuration file:

```yaml
# Example bag configuration
models:
  - 0d19c1c6  # First model signature
  - 7ecf8ec1  # Second model signature
  - c511e2ab  # Third model signature
weights:
  - [1, 1, 1, 1]  # Weights for first model (drums, bass, other, vocals)
  - [0, 1, 0, 0]  # Second model only for bass
  - [0, 0, 1, 1]  # Third model for other and vocals
```

Sources: [docs/training.md:130-158](), [docs/training.md:159-175]()

## Fine-tuning and Advanced Usage

The training system supports fine-tuning pre-trained models and other advanced workflows.

```mermaid
flowchart TD
    A["Base Model"] --> B["Fine-tuning"]
    B --> C["dora run command with continue_from"]
    
    D["Grid Search"] --> E["dora grid FILE"]
    E --> F["Multiple Experiments"]
    
    G["Model Combination"] --> H["Bag of Models"]
    H --> I["Equal Weights"]
    H --> J["Custom Weights per Source"]
```

### Fine-tuning

Models can be fine-tuned from a previous checkpoint:

```bash
dora run -d -f 81de367c continue_from=81de367c dset=auto_mus variant=finetune
```

This command:
1. Uses hyperparameters from experiment `81de367c`
2. Loads weights from the same experiment
3. Uses the automix dataset
4. Applies fine-tuning configuration variant

### Grid Search

The training system supports grid search through grid definition files in `demucs/grids/`:

```python
# Example from demucs/grids/repro.py
@MyExplorer
def explorer(launcher):
    launcher.bind_({'ema.epoch': [0.9, 0.95]})
    launcher.bind_({'ema.batch': [0.9995, 0.9999]})
    launcher.bind_({'epochs': 600})
    
    base = {'model': 'demucs', 'demucs.dconv_mode': 0, 'demucs.gelu': False,
            'demucs.lstm_layers': 2}
    newt = {'model': 'demucs', 'demucs.normalize': True}
    hdem = {'model': 'hdemucs'}
    
    with launcher.job_array():
        for model in [base, newt, hdem]:
            sub = launcher.bind(model)
            sub(svd)
            sub(svd, seed=43)
```

Run a grid search with:
```bash
dora grid gridname
```

Sources: [docs/training.md:117-128](), [demucs/grids/repro.py:1-51]()

## Complete Training Workflow

A typical workflow for training and using a Demucs model:

```mermaid
flowchart TD
    A["1. Setup Environment"] --> B["2. Prepare Dataset"]
    B --> C["3. Configure Training"]
    C --> D["4. Run Training"]
    D --> E["5. Evaluate Model"]
    E --> F["6. Export Model"]
    F --> G["7. Use for Separation"]
```

### Step-by-Step Process

1. **Setup Environment**
   - Install dependencies with Anaconda or pip
   - `conda env create -f environment-cuda.yml` or `pip install -r requirements.txt`

2. **Prepare Dataset**
   - Set up MusDB HQ dataset
   - Update paths in `conf/config.yaml`
   - For fine-tuning, create automix dataset: `python -m tools.automix`

3. **Configure Training**
   - Choose model architecture and hyperparameters
   - Create variant configuration if needed

4. **Run Training**
   - Use Dora: `dora run -d model=hdemucs hdemucs.channels=48 epochs=500`
   - Training progress is logged automatically

5. **Evaluate Model**
   - `python -m tools.test_pretrained --repo ./release_models -n SIGNATURE`

6. **Export Model**
   - `python -m tools.export SIGNATURE`

7. **Use for Separation**
   - `demucs --repo ./release_models -n SIGNATURE my_track.mp3`

Sources: [docs/training.md:3-6](), [docs/training.md:130-158]()

## Conclusion

The Demucs Training System provides a comprehensive framework for training music source separation models with different architectures, datasets, and training configurations. The integration with Dora and Hydra enables efficient experiment management and reproducibility, making it straightforward to train and evaluate models for different separation tasks.

For information about using pre-trained models for audio separation, see the [Command-Line Interface](#3) and [Python API](#4) documentation.

Sources: [demucs/train.py:1-251](), [docs/training.md:1-291]()

---

