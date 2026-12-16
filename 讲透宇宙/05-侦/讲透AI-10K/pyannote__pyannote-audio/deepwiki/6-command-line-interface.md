<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 6 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page documents the command line interface provided by pyannote.audio for working with pretrained pipelines. The CLI provides commands for downloading, applying, optimizing, benchmarking, and managing pipelines without writing Python code.

For information about programmatic usage of pipelines, see [Pipelines](#4). For training custom models, use the Python API as documented in [Tasks](#6) and [Model-Task Framework](#3.1).

## Overview

The pyannote.audio CLI is invoked using Python's module execution:

```bash
python -m pyannote.audio [COMMAND] [OPTIONS]
```

All commands are implemented in [src/pyannote/audio/__main__.py:1-879]() using the `typer` library for command-line argument parsing.

## Available Commands

pyannote.audio provides five main command-line utilities:

```mermaid
graph TD
    CLI["python -m pyannote.audio"] --> Optimize["optimize"]
    CLI --> Download["download"]
    CLI --> Apply["apply"]
    CLI --> Benchmark["benchmark"]
    CLI --> Strip["strip"]
    
    Optimize --> O1["Optimize pipeline hyperparameters"]
    Download --> D1["Download pretrained pipeline from HF Hub"]
    Apply --> A1["Apply pipeline to audio files"]
    Benchmark --> B1["Evaluate pipeline on dataset"]
    Strip --> S1["Strip model checkpoint to minimal size"]
```

- **optimize**: Optimize pipeline hyperparameters on a development set
- **download**: Download pretrained pipeline and models from Hugging Face Hub for offline use
- **apply**: Apply a pretrained pipeline to audio file(s)
- **benchmark**: Benchmark a pretrained pipeline on a dataset protocol
- **strip**: Strip a model checkpoint to keep only inference-related components

Sources: [src/pyannote/audio/__main__.py:111-879]()

## optimize Command

The `optimize` command finds optimal hyperparameter values for a pipeline on a given dataset protocol.

### Purpose

Pipeline optimization uses the `pyannote.pipeline.Optimizer` to search for hyperparameter values that minimize (or maximize) a given metric on a development set. The command saves results to a `.journal` file and outputs the best configuration to a YAML file.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | Path | Yes | - | Path to pipeline YAML configuration file |
| `protocol` | str | Yes | - | Protocol name (e.g., `AMI.SpeakerDiarization.MixHeadset`) |
| `--subset` | Subset | No | `development` | Subset to optimize on (`train`, `development`, or `test`) |
| `--device` | Device | No | `auto` | Device to use (`cpu`, `cuda`, `mps`, or `auto`) |
| `--registry` | Path | No | - | Path to database registry YAML file |
| `--max-iterations` | int | No | - | Maximum optimization iterations (defaults to indefinite) |
| `--num-speakers` | NumSpeakers | No | `auto` | Use `oracle` to pass ground truth speaker count to pipeline |
| `--metric` | Metric | No | `DiarizationErrorRate` | Metric to optimize (`DiarizationErrorRate` or `JaccardErrorRate`) |

### Optimization Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI["optimize command"]
    participant Pipeline["Pipeline.from_pretrained"]
    participant Protocol["pyannote.database"]
    participant Optimizer["pyannote.pipeline.Optimizer"]
    participant Journal[".journal file"]
    participant Output[".yaml file"]
    
    User->>CLI: "python -m pyannote.audio optimize"
    CLI->>Pipeline: "Load pipeline from config.yaml"
    CLI->>Protocol: "Load protocol files"
    CLI->>Optimizer: "Create Optimizer instance"
    
    loop For max_iterations
        Optimizer->>Pipeline: "Apply with trial parameters"
        Pipeline-->>Optimizer: "Predictions"
        Optimizer->>Optimizer: "Compute metric"
        Optimizer->>Journal: "Save trial result"
        
        alt New best parameters found
            CLI->>Output: "Save config with best params"
        end
    end
    
    CLI->>User: "Optimization complete"
```

### Examples

Optimize a speaker diarization pipeline on the development set:
```bash
python -m pyannote.audio optimize \
    /path/to/config.yaml \
    AMI.SpeakerDiarization.MixHeadset \
    --registry /path/to/database.yml \
    --max-iterations 100
```

Optimize with oracle number of speakers:
```bash
python -m pyannote.audio optimize \
    /path/to/config.yaml \
    VoxConverse.SpeakerDiarization.VoxConverse \
    --num-speakers oracle \
    --device cuda
```

### Output Files

The command generates several files:

- `config.journal`: Database storing all optimization trials
- `config.{protocol}.{subset}.yaml`: Best parameters found (updated during optimization)
- `config.{protocol}.{subset}.OracleNumSpeakers.yaml`: Best parameters when using oracle speaker count

Sources: [src/pyannote/audio/__main__.py:114-278](), [CHANGELOG.md:116]()

## download Command

The `download` command downloads a pretrained pipeline from Hugging Face Hub and caches it locally for offline use.

### Purpose

This command pre-downloads all models and configuration files needed by a pipeline, storing them in the Hugging Face Hub cache directory. This enables fully offline usage of pipelines afterward.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier (e.g., `pyannote/speaker-diarization-community-1`) |
| `token` | str | Yes | - | Hugging Face access token for downloading |
| `--cache` | Path | No | - | Custom cache directory path (defaults to HF Hub cache) |

### Examples

Download the community speaker diarization pipeline:
```bash
python -m pyannote.audio download \
    pyannote/speaker-diarization-community-1 \
    hf_your_token_here
```

Download to a custom cache directory:
```bash
python -m pyannote.audio download \
    pyannote/speaker-diarization-community-1 \
    hf_your_token_here \
    --cache /path/to/custom/cache
```

### Offline Usage

After downloading, the pipeline can be loaded without internet connection:

```python
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")
```

See [Hugging Face Hub Integration](#8.2) for more details on offline usage patterns.

Sources: [src/pyannote/audio/__main__.py:280-317](), [CHANGELOG.md:59-81]()

## apply Command

The `apply` command runs a pretrained pipeline on audio file(s) and saves the results.

### Purpose

This command applies a pipeline to one or more audio files and saves results in RTTM format. For pipelines that support it (like speaker diarization), additional JSON output with extended information is also saved.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier or path to local config |
| `audio` | Path | Yes | - | Path to audio file or directory containing audio files |
| `--into` | Path | No | - | Output file or directory path |
| `--device` | Device | No | `auto` | Device to use (`cpu`, `cuda`, `mps`, or `auto`) |
| `--cache` | Path | No | - | Custom cache directory for HF Hub downloads |

### Behavior with Files vs Directories

The command adapts based on whether `audio` is a file or directory:

| Audio Input | Into Output | Behavior |
|-------------|-------------|----------|
| File | Not specified | Outputs RTTM to stdout |
| File | File | Saves RTTM to specified file, JSON to `.json` file |
| Directory | Directory | Processes all files in directory, saves RTTM files in output directory |
| Directory | Not specified or file | Error: INTO must be a directory when AUDIO is a directory |

### Examples

Apply to a single file and print to stdout:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio.wav
```

Apply to a single file and save output:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio.wav \
    --into /path/to/output.rttm \
    --device cuda
```

Process a directory of audio files:
```bash
python -m pyannote.audio apply \
    pyannote/speaker-diarization-community-1 \
    /path/to/audio/directory/ \
    --into /path/to/output/directory/
```

### Output Format

The command generates:
- **RTTM file**: Speaker diarization results in Rich Transcription Time Marked format
- **JSON file** (when applicable): Extended output including exclusive diarization, embeddings, etc.

Sources: [src/pyannote/audio/__main__.py:319-410](), [CHANGELOG.md:10]()

## benchmark Command

The `benchmark` command evaluates a pretrained pipeline on a complete dataset protocol and computes metrics.

### Purpose

This command runs a pipeline on all files in a protocol subset, saves predictions to RTTM format, and computes evaluation metrics including Diarization Error Rate (DER) and speaker count accuracy.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `pipeline` | str | Yes | - | Pipeline identifier or path |
| `protocol` | str | Yes | - | Protocol name to benchmark on |
| `into` | Path | Yes | - | Output directory for results |
| `--subset` | Subset | No | `test` | Subset to benchmark (`train`, `development`, or `test`) |
| `--device` | Device | No | `auto` | Device to use |
| `--registry` | Path | No | - | Path to database registry file |
| `--num-speakers` | NumSpeakers | No | `auto` | Use `oracle` for ground truth speaker count |
| `--cache` | Path | No | - | Custom HF Hub cache directory |
| `--optimize` | bool | No | `False` | Also optimize `min_duration_off` post-processing |
| `--progress` | bool | No | `False` | Show progress bar |
| `--per-file` | bool | No | `False` | Save one RTTM/JSON file per audio file |

### Benchmark Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI["benchmark command"]
    participant Pipeline["Pipeline.from_pretrained"]
    participant Protocol["pyannote.database"]
    participant Metric["DiarizationErrorRate"]
    participant Files["Output files"]
    
    User->>CLI: "python -m pyannote.audio benchmark"
    CLI->>Pipeline: "Load pipeline"
    CLI->>Protocol: "Load protocol files"
    CLI->>Metric: "Initialize DER metric"
    
    loop For each file
        CLI->>Pipeline: "Apply pipeline"
        Pipeline-->>CLI: "Prediction"
        CLI->>Files: "Write to RTTM"
        CLI->>Metric: "Update metric"
    end
    
    CLI->>Files: "Save metric report (CSV, TXT)"
    CLI->>Files: "Save speaker count matrix"
    CLI->>Files: "Save processing time stats"
    
    alt optimize flag set
        CLI->>CLI: "Run MinDurationOffOptimizer"
        CLI->>Files: "Save optimized results"
    end
    
    CLI->>User: "Benchmark complete"
```

### Output Files

The benchmark command generates multiple output files in the `INTO` directory:

| File Pattern | Description |
|--------------|-------------|
| `{protocol}.{subset}.rttm` | Predictions in RTTM format (all files concatenated) |
| `{protocol}.{subset}.json` | Serialized predictions with extended information |
| `{protocol}.{subset}.csv` | Detailed metric report in CSV format |
| `{protocol}.{subset}.txt` | Human-readable metric summary |
| `{protocol}.{subset}.SpeakerCount.csv` | Speaker count confusion matrix |
| `{protocol}.{subset}.yml` | Processing speed statistics |
| `{protocol}.{subset}.{device}.yml` | Device-specific speed statistics |
| `{protocol}.{subset}.OptimizedMinDurationOff.*` | Results after optimizing post-processing (if `--optimize` used) |

When `--per-file` is used, RTTM and JSON files are saved individually in subdirectories.

### Examples

Basic benchmark on test set:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    VoxConverse.SpeakerDiarization.VoxConverse \
    /path/to/results/ \
    --device cuda \
    --progress
```

Benchmark with oracle speaker count and optimization:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    AMI.SpeakerDiarization.MixHeadset \
    /path/to/results/ \
    --num-speakers oracle \
    --optimize \
    --registry /path/to/database.yml
```

Save per-file outputs:
```bash
python -m pyannote.audio benchmark \
    pyannote/speaker-diarization-community-1 \
    DIHARD.SpeakerDiarization.Full \
    /path/to/results/ \
    --per-file
```

### MinDurationOff Optimization

When `--optimize` is enabled, the command runs an additional optimization step to find the best `min_duration_off` parameter value. This parameter controls how short within-speaker gaps should be filled to reduce false missed detection.

The optimization uses `scipy.optimize.minimize_scalar` to find the collar value that minimizes the DER. Results are saved with the `.OptimizedMinDurationOff` suffix.

Sources: [src/pyannote/audio/__main__.py:412-823](), [src/pyannote/audio/__main__.py:412-493]()

## strip Command

The `strip` command reduces a model checkpoint to minimal size by removing training-specific components.

### Purpose

Model checkpoints saved during training contain many components needed only for resuming training (optimizer state, learning rate schedules, etc.). The `strip` command removes these, keeping only what's needed for inference, significantly reducing file size.

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `checkpoint` | Path | Yes | - | Path to pyannote.audio model checkpoint |
| `into` | Path | Yes | - | Path where stripped checkpoint will be saved |

### Kept Components

The strip command preserves only these checkpoint keys:

- `pytorch-lightning_version`: PyTorch Lightning version info
- `hparams_name`: Hyperparameter name
- `hyper_parameters`: Model hyperparameters
- `state_dict`: Actual model weights
- `pyannote.audio`: pyannote.audio-specific metadata (dependencies, architecture, specifications)

### Examples

Strip a model checkpoint:
```bash
python -m pyannote.audio strip \
    /path/to/epoch=100-step=50000.ckpt \
    /path/to/stripped_model.ckpt
```

### Validation

After stripping, the command automatically verifies that the stripped checkpoint can be loaded with `Model.from_pretrained()`. If loading fails, the command exits with an error.

Sources: [src/pyannote/audio/__main__.py:825-876](), [CHANGELOG.md:117]()

## Integration with External Systems

The pyannote.audio CLI integrates with several external systems:

```mermaid
graph TD
    CLI["pyannote-audio CLI"] --> HF["Hugging Face Hub"]
    CLI --> DB["pyannote.database"]
    CLI --> PL["PyTorch Lightning"]
    
    HF --> HF1["Model Storage/Retrieval"]
    DB --> DB1["Dataset Access"]
    DB --> DB2["Protocol Management"]
    PL --> PL1["Training Loop"]
    PL --> PL2["Checkpointing"]
    PL --> PL3["Logging"]
```

- **Hugging Face Hub**: For storing and retrieving pre-trained models
- **pyannote.database**: For standardized access to audio datasets and protocols
- **PyTorch Lightning**: For managing the training process and related utilities

Sources: [pyannote/audio/cli/train.py:27-41](), [pyannote/audio/cli/evaluate.py:26-34]()

## Gradual Unfreezing for Fine-tuning

The CLI includes support for gradually unfreezing layers during fine-tuning, though this feature is currently commented out in the code. When enabled, this allows for a more controlled fine-tuning process where task-specific layers are trained first, followed by progressively unfreezing more layers of the model.

Sources: [pyannote/audio/cli/train.py:109-114](), [pyannote/audio/core/callback.py:31-113]()

## Practical Tips

- Use `trainer=fast_dev_run` for quick debugging of your training pipeline
- Checkpoint files are saved automatically during training with naming based on epoch and validation metric
- When fine-tuning, the initial model is validated before training to establish a baseline
- For hyperparameter optimization, the best validation score is returned, which can be used with Hydra sweepers
- Model checkpoints are saved in the current directory by default

---

