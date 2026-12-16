<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 4 Training Pipeline · fetched 2026-11-25 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TRAINING.md](TRAINING.md)
- [notebooks/piper_multilingual_training_notebook.ipynb](notebooks/piper_multilingual_training_notebook.ipynb)
- [src/python/.dockerignore](src/python/.dockerignore)
- [src/python/Dockerfile](src/python/Dockerfile)
- [src/python/requirements.txt](src/python/requirements.txt)
- [src/python/run-docker](src/python/run-docker)
- [src/python_run/requirements.txt](src/python_run/requirements.txt)

</details>



The Piper training pipeline is a comprehensive system for training new text-to-speech voice models based on the VITS architecture. This document provides an overview of the end-to-end process, from data preparation to model export and benchmarking.

For information about using pre-trained models for speech synthesis, see [Core TTS Engine](#2).

## Pipeline Overview

The Piper training pipeline consists of four main stages:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawAudio["Raw Audio Files"] --> AudioNorm["Audio Normalization"]
        TextCorpus["Text Corpus"] --> Phonemize["Phonemization"]
        AudioNorm --> Dataset["Dataset Creation"]
        Phonemize --> Dataset
    end

    subgraph "Model Training"
        Dataset --> TrainModel["Train VITS Model"]
        TrainModel --> ModelCheckpoint["Model Checkpoint (.ckpt)"]
    end

    subgraph "Model Export"
        ModelCheckpoint --> ExportONNX["Export to ONNX"]
        ExportONNX --> ONNXModel["ONNX Model (.onnx)"]
        ExportONNX --> ConfigJSON["Config (.onnx.json)"]
    end

    subgraph "Benchmarking"
        ONNXModel --> Benchmark["Performance Benchmarking"]
        ConfigJSON --> Benchmark
        Benchmark --> Release["Model Release"]
    end
```

Sources: [TRAINING.md:9-13](), [src/python/piper_train/preprocess.py:1-10]()

## Data Preparation

The first stage involves processing raw audio files and text transcripts into a format suitable for the VITS training loop. This is primarily handled by the `piper_train.preprocess` module.

```mermaid
flowchart TD
    subgraph "Input Dataset Formats"
        LJ["LJSpeech (id|text)"]
        Mycroft["Mycroft (id|speaker|text)"]
    end
    
    subgraph "preprocess.py"
        Audio["WAV Files"] --> Norm["Audio Normalization (.pt)"]
        Text["Transcripts"] --> Phonemes["Phonemization"]
        Phonemes --> IDs["Phoneme IDs"]
        Norm --> JSONL["dataset.jsonl"]
        IDs --> JSONL
    end
    
    LJ --> Audio
    LJ --> Text
    Mycroft --> Audio
    Mycroft --> Text
```

Sources: [TRAINING.md:49-97](), [src/python/piper_train/preprocess.py:34-106]()

The preparation process includes:
*   **Audio Normalization**: Converting raw WAVs into normalized tensors (`.pt` files).
*   **Phonemization**: Converting text to phonemes using `espeak-ng` or a custom alphabet.
*   **Mapping**: Creating `phoneme_id_map` and `speaker_id_map` in a generated `config.json`.

For details, see [Data Preparation](#4.1).

## Model Training

Piper uses the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) architecture. Training is managed via PyTorch Lightning.

```mermaid
flowchart TD
    subgraph "piper_train.vits"
        Config["config.py (Hyperparams)"]
        Models["models.py (VitsModel)"]
    end

    subgraph "Training Loop"
        JSONL["dataset.jsonl"] --> Loader["DataLoader"]
        Loader --> VitsModel["PyTorch Lightning Module"]
        VitsModel --> Checkpoint["Checkpoint (.ckpt)"]
    end
```

Sources: [TRAINING.md:146-181](), [src/python/piper_train/vits/config.py:30-45]()

Key training features:
*   **Quality Presets**: Supports `low` (16kHz), `medium` (22.05kHz), and `high` (22.05kHz, larger model) presets.
*   **Fine-tuning**: Highly recommended to fine-tune from existing checkpoints rather than training from scratch.
*   **Multi-speaker**: Support for datasets with multiple speaker IDs.

For details, see [Training Models](#4.2).

## Model Export

Once a model is trained, the PyTorch Lightning checkpoint (`.ckpt`) must be converted to an ONNX model for high-performance inference.

```mermaid
flowchart LR
    CKPT[".ckpt Checkpoint"] --> Export["export_onnx.py"]
    Export --> ONNX[".onnx Model"]
    Export --> JSON[".onnx.json Config"]
```

Sources: [TRAINING.md:184-192](), [src/python/piper_train/export_onnx.py:16-104]()

The export process:
1.  Loads the model state from the checkpoint.
2.  Removes weight normalization for faster inference.
3.  Exports the graph with dynamic axes for variable-length text and audio.
4.  Generates the metadata JSON required by the Piper C++ engine.

For details, see [Exporting Models](#4.3).

## Model Benchmarking

Benchmarking evaluates the efficiency of the exported model across different backends (PyTorch, ONNX Runtime, TorchScript).

*   **RTF (Real Time Factor)**: Measures synthesis speed relative to audio duration.
*   **Memory Usage**: Tracks RAM/VRAM consumption during inference.
*   **Backends**: Compares performance across CPU and GPU execution providers.

For details, see [Model Benchmarking](#4.4).

## Environment Setup

Training requires specific dependencies, including `espeak-ng` for phonemization and a compiled `monotonic_align` extension for the VITS alignment algorithm.

```bash
# Example setup for training environment
pip3 install -r src/python/requirements.txt
bash build_monotonic_align.sh
sudo apt-get install espeak-ng
```

Sources: [TRAINING.md:27-46](), [src/python/requirements.txt:1-7]()

For high-performance training, an NVIDIA GPU with the PyTorch container is recommended.

Sources: [src/python/Dockerfile:1-7](), [src/python/run-docker:1-15]()

---

