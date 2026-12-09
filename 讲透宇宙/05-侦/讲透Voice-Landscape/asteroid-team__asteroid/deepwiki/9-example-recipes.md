<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 9 Example Recipes · fetched 2026-12-09 -->

# Example Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/fuss/baseline/run.sh](egs/fuss/baseline/run.sh)
- [egs/sms_wsj/CaCGMM/local/prepare_data.sh](egs/sms_wsj/CaCGMM/local/prepare_data.sh)
- [egs/sms_wsj/CaCGMM/run.sh](egs/sms_wsj/CaCGMM/run.sh)
- [egs/wham/ConvTasNet/run.sh](egs/wham/ConvTasNet/run.sh)
- [egs/wham/DPRNN/run.sh](egs/wham/DPRNN/run.sh)
- [egs/wham/DynamicMixing/run.sh](egs/wham/DynamicMixing/run.sh)
- [egs/wham/TwoStep/run.sh](egs/wham/TwoStep/run.sh)
- [egs/whamr/TasNet/run.sh](egs/whamr/TasNet/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json](egs/wsj0-mix-var/Multi-Decoder-DPRNN/.vscode/settings.json)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md](egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/eval.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt](egs/wsj0-mix-var/Multi-Decoder-DPRNN/requirements.txt)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh](egs/wsj0-mix-var/Multi-Decoder-DPRNN/run.sh)
- [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py](egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py)
- [egs/wsj0-mix/DeepClustering/run.sh](egs/wsj0-mix/DeepClustering/run.sh)

</details>



This document provides an overview of the example recipes in Asteroid, explaining their purpose, structure, and how to use them. These recipes are self-contained implementations that reproduce results from key papers in audio source separation.

## Purpose of Asteroid Recipes

Asteroid recipes serve several important functions:

1. **Reproducibility**: They enable direct replication of published methods and results
2. **Educational**: They demonstrate how to use Asteroid's components effectively
3. **Benchmarking**: They provide standard implementations for fair comparisons
4. **Starting Points**: They can be adapted for new research projects

The recipes are organized in the `egs/` directory (short for "examples") and are grouped by dataset, with subdirectories for different model architectures implemented on that dataset.

## Recipe Structure and Workflow

### Recipe Directory Organization

```mermaid
graph TD
    A["egs/ (Example Recipes)"] --> B1["wham/"]
    A --> B2["whamr/"]
    A --> B3["wsj0-mix/"]
    A --> B4["wsj0-mix-var/"]
    A --> B5["librimix/"]
    A --> B6["Other Datasets"]
    
    B1 --> C1["ConvTasNet/"]
    B1 --> C2["DPRNN/"]
    B1 --> C3["TwoStep/"]
    
    B3 --> D1["DeepClustering/"]
    
    B4 --> E1["Multi-Decoder-DPRNN/"]
    
    C1 --> F1["run.sh"]
    C1 --> F2["train.py"]
    C1 --> F3["eval.py"]
    C1 --> F4["local/"]
    
    F4 --> G1["preprocess_wham.py"]
    F4 --> G2["Other utilities"]
```

Sources: [README.md:104-118]()

### Standard Recipe Components

Each recipe follows a common pattern:

1. **`run.sh`**: The main shell script that orchestrates the entire workflow
2. **`train.py`**: Python script for model training
3. **`eval.py`**: Python script for model evaluation
4. **`local/`**: Directory containing dataset-specific utilities
5. **Configuration files**: Parameters for the model and training process

### Recipe Workflow

```mermaid
flowchart TD
    A["Input Data Sources"] --> B["Stage 0: Data Preparation\nConvert to WAV format"]
    B --> C["Stage 1: Dataset Creation\nGenerate mixtures"]
    C --> D["Stage 2: Metadata Generation\nCreate JSON files"]
    D --> E["Stage 3: Model Training\ntrain.py"]
    E --> F["Stage 4: Model Evaluation\neval.py"]
    
    E --> G["Model Checkpoints"]
    G --> F
    G --> H["Model Publishing"]
    H --> I["Zenodo/HuggingFace Hub"]
    
    J["Configuration Parameters\n- task (sep_clean, sep_noisy)\n- sample_rate\n- batch_size\n- lr\n- model-specific params"] --> E
    
    K["run.sh Script"] --> |"Orchestrates"| B
    K --> |"Orchestrates"| C
    K --> |"Orchestrates"| D
    K --> |"Orchestrates"| E
    K --> |"Orchestrates"| F
    
    L["Command Line Options\n./run.sh --stage 3 --tag exp1"] --> K
```

Sources: [egs/wham/ConvTasNet/run.sh:64-128](), [egs/wham/DPRNN/run.sh:66-133]()

The `run.sh` script typically divides the workflow into stages:

- **Stage 0**: Convert data sources (e.g., sphere files) to WAV format
- **Stage 1**: Generate dataset mixtures (e.g., WHAM, WSJ0-mix)
- **Stage 2**: Create JSON metadata files with paths and durations
- **Stage 3**: Train the model
- **Stage 4**: Evaluate the model on test data

This staged approach allows users to start from any stage once previous stages have been completed.

## Recipe Configuration Parameters

Recipes are designed to be highly configurable through command-line arguments. Here are the main categories of parameters:

### Data Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `task` | Separation task | `sep_clean`, `sep_noisy`, `enh_single` |
| `sample_rate` | Audio sampling rate | `8000`, `16000` |
| `mode` | Data mode | `min`, `max` |

### Training Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `batch_size` | Training batch size | `8` |
| `num_workers` | DataLoader workers | `8` |
| `optimizer` | Optimization algorithm | `adam` |
| `lr` | Learning rate | `0.001` |
| `epochs` | Number of training epochs | `200` |
| `weight_decay` | L2 regularization strength | `0.00001` |

### Model-Specific Parameters

These vary by model architecture:

- **ConvTasNet**: `n_blocks`, `n_repeats`, `mask_nonlinear`
- **DPRNN**: `kernel_size`, `stride`, `chunk_size`, `hop_size`
- **TasNet**: `kernel_size`, `stride`, `n_layers`, `n_units`

Sources: [egs/wham/ConvTasNet/run.sh:26-50](), [egs/wham/DPRNN/run.sh:26-53](), [egs/whamr/TasNet/run.sh:26-52]()

## Running a Recipe

To use a recipe, follow these steps:

1. **Navigate to the recipe directory**:
   ```bash
   cd egs/{dataset}/{model}/
   ```

2. **Customize parameters** (optional):
   ```bash
   ./run.sh --stage 3 --tag my_experiment --lr 0.0005 --batch_size 16
   ```

3. **Run the recipe**:
   ```bash
   ./run.sh
   ```

Parameters can be customized via command-line arguments, which override the defaults defined in the script.

## Available Recipes

Asteroid includes recipes for various datasets and model architectures:

### WHAM Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wham/ConvTasNet]() | ConvTasNet | Clean/noisy source separation with time-domain convolutional network |
| [egs/wham/DPRNN]() | DPRNN | Clean/noisy source separation with dual-path recurrent network |
| [egs/wham/TwoStep]() | Two-Step | Separate optimization of filterbank and separator |
| [egs/wham/DynamicMixing]() | DPRNN | On-the-fly data augmentation with dynamic mixing |

### WHAMR Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/whamr/TasNet]() | TasNet | Reverberant source separation |

### WSJ0-mix Dataset Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wsj0-mix/DeepClustering]() | Deep Clustering | Embedding-based separation |

### Advanced Recipes

| Recipe | Model | Purpose |
|--------|-------|---------|
| [egs/wsj0-mix-var/Multi-Decoder-DPRNN]() | Multi-Decoder DPRNN | Variable number of speakers |
| [egs/fuss/baseline]() | Baseline models | FUSS dataset separation |
| [egs/sms_wsj/CaCGMM]() | Complex Angular Central Gaussian | Model-based spatial separation |

Sources: [README.md:105-120]()

## Recipe Relationship with Core Components

```mermaid
graph TD
    A["Example Recipes\negs/"] --> B["Recipe Components"]
    A --> C["Dataset-specific Implementation"]
    
    B --> B1["run.sh\nWorkflow orchestration"]
    B --> B2["train.py\nTraining code"]
    B --> B3["eval.py\nEvaluation code"]
    
    C --> C1["local/\nDataset utilities"]
    C --> C2["conf.yml\nModel configuration"]
    
    D["Asteroid Core Components"] --> D1["asteroid.models\nModel implementations"]
    D --> D2["asteroid.losses\nLoss functions"]
    D --> D3["asteroid.filterbanks\nTime-frequency transforms"]
    D --> D4["asteroid.masknn\nMask estimation networks"]
    
    B1 --> |"Calls"| B2
    B1 --> |"Calls"| B3
    B2 --> |"Uses"| D
    B3 --> |"Uses"| D
    C1 --> |"Feeds data to"| B2
    C2 --> |"Configures"| B2
```

Sources: [README.md:180-191]()

## Spotlight Recipe: Multi-Decoder DPRNN

The Multi-Decoder DPRNN recipe is a sophisticated example that handles source separation with a variable number of speakers.

### Architecture Overview

```mermaid
graph TD
    A["Audio Mixture\nVariable # Speakers"] --> B["Encoder\n(Time-domain to latent)"]
    B --> C["DPRNN_MultiStage\n(Shared processing)"]
    
    C --> D["Decoder_Select\nEstimates # of speakers"]
    C --> E1["2-Speaker Decoder"]
    C --> E2["3-Speaker Decoder"]
    C --> E3["4-Speaker Decoder"]
    C --> E4["5-Speaker Decoder"]
    
    D --> F["Selection Logic"]
    
    F --> |"Choose"| E1
    F --> |"Choose"| E2
    F --> |"Choose"| E3
    F --> |"Choose"| E4
    
    E1 --> G["Separated Sources\n(Time-domain signals)"]
    E2 --> G
    E3 --> G
    E4 --> G
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/model.py:47-117](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:1-10]()

This model extends the DPRNN architecture with:

1. **Multiple Decoder Heads**: Each decoder specializes in a specific number of speakers (2-5)
2. **Decoder Selection Network**: Estimates the number of speakers in the mixture
3. **Single-Pass Processing**: Processes the audio once, regardless of speaker count

Key features:
- 98.5% accuracy in speaker number classification
- Constant runtime regardless of the number of speakers
- Competitive separation quality compared to specialized models

### Using the Multi-Decoder DPRNN

```python
from model import MultiDecoderDPRNN
model = MultiDecoderDPRNN.from_pretrained("JunzheJosephZhu/MultiDecoderDPRNN")
separated_sources = model.separate(mixture)
```

For command-line separation:

```bash
python separate.py --wav_file path_to_mixture.wav
```

Sources: [egs/wsj0-mix-var/Multi-Decoder-DPRNN/separate.py:1-29](), [egs/wsj0-mix-var/Multi-Decoder-DPRNN/README.md:12-30]()

## Creating Custom Recipes

To create a new recipe:

1. **Copy an existing recipe** as a starting point
2. **Modify the model architecture** in `train.py`
3. **Adjust the hyperparameters** in `run.sh`
4. **Update the data preprocessing** in `local/` if needed

For new datasets, you'll need to implement appropriate preprocessing scripts in the `local/` directory.

## Best Practices for Using Recipes

When working with Asteroid recipes:

1. **Use the stage parameter** to skip completed stages (e.g., `--stage 3` to start from training)
2. **Assign a meaningful tag** to identify your experiments (e.g., `--tag convtasnet_lr0.001`)
3. **Save configuration** for reproducibility
4. **Monitor training** with TensorBoard (enabled by default in recipes)
5. **Compare results** with published baselines

Sources: [README.md:160-175]()

---

