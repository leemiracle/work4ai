<!-- source: DeepWiki mcp.deepwiki.com · repo yl4579/StyleTTS2 · page 2 Installation and Setup · fetched 2026-12-09 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and setting up StyleTTS 2, a text-to-speech synthesis system capable of human-level speech generation. It covers environment preparation, dependency installation, data setup, and pre-trained model configuration. For information about how to use the system once installed, see [Inference](#5), and for training your own models, see [Training Pipeline](#4).

## System Requirements

StyleTTS 2 has the following minimum requirements:

- Python >= 3.7
- CUDA-compatible GPU for training (CPU-only for inference is possible but slow)
- Git for cloning the repository
- Disk space: at least 10GB for code, pre-trained models, and a basic dataset

For optimal training performance, the following is recommended:

- Modern NVIDIA GPU (A100, V100, or 30-series with at least 16GB VRAM)
- At least 16GB system RAM
- SSD storage for datasets

Sources: [README.md:22-23]()

## Basic Installation

Follow these steps to set up StyleTTS 2:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Install Additional Tools"]
    C --> D["Download Pre-trained Models"]
    D --> E["Set Up Datasets"]
```
*Diagram: StyleTTS 2 Installation Process*

### 1. Clone the Repository

```bash
git clone https://github.com/yl4579/StyleTTS2.git
cd StyleTTS2
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

On Windows systems, you'll need to add:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -U
```

### 3. Install Additional Tools (for Demo)

For running the demo, install phonemizer and espeak:

```bash
pip install phonemizer
sudo apt-get install espeak-ng  # Linux
```

On Windows, you'll need to install espeak-ng separately and ensure it's in your PATH.

Sources: [README.md:24-41](), [requirements.txt:1-17]()

## Pre-trained Components

StyleTTS 2 relies on several pre-trained components that should be automatically available after cloning the repository:

```mermaid
flowchart TD
    subgraph "Pre-trained Components"
        ASR["Text Aligner (ASR)
        Utils/ASR/"]
        JDC["Pitch Extractor (JDC)
        Utils/JDC/"]
        PLBERT["PL-BERT
        Utils/PLBERT/"]
    end
    
    subgraph "Main StyleTTS2 System"
        TextProcessor["Text Processor"] --> TextEncoder["Text Encoder"]
        PitchExtractor["Pitch Extractor"] --> F0Predictor["F0 Predictor"]
        BERTProcessor["BERT Processor"] --> StyleDiffusion["Style Diffusion"]
    end
    
    ASR --> TextProcessor
    JDC --> PitchExtractor
    PLBERT --> BERTProcessor
```
*Diagram: Pre-trained Components and Their Integration*

These components include:

1. **Text Aligner (ASR)**: Pre-trained on English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus, located in `Utils/ASR/`.
   
2. **Pitch Extractor (JDC)**: Pre-trained on English (LibriTTS) corpus but works for other languages as well, located in `Utils/JDC/`.
   
3. **PL-BERT**: Pre-trained language model for English, located in `Utils/PLBERT/`. For other languages, you may need alternative models.

Sources: [README.md:66-70]()

## Dataset Setup

StyleTTS 2 can be trained on various datasets. The most commonly used are:

### LJSpeech Dataset (Single-Speaker)

1. Download [LJSpeech dataset](https://keithito.com/LJ-Speech-Dataset/)
2. Extract to the `data` folder
3. Upsample audio to 24 kHz (the pre-trained text aligner and pitch extractor expect 24 kHz audio)

### LibriTTS Dataset (Multi-Speaker)

1. Download the LibriTTS dataset
2. Combine `train-clean-360` with `train-clean-100` and rename the folder to `train-clean-460`
3. Ensure audio is at 24 kHz sampling rate

### Data Format Requirements

For both training and inference, data lists should follow this format:
```
filename.wav|transcription|speaker
```

For example:
```
LJ001-0001.wav|Printing, in the only sense with which we are at present concerned, differs from most if not from all the arts and crafts represented in the Exhibition|ljspeech
```

Sources: [README.md:42-43](), [README.md:56]()

## Pre-trained Models

StyleTTS 2 provides pre-trained models that can be used directly for inference:

```mermaid
flowchart LR
    subgraph "Pre-trained Models"
        LJSpeech["LJSpeech Model
        (Single-Speaker)"]
        LibriTTS["LibriTTS Model
        (Multi-Speaker)"]
    end
    
    subgraph "Use Cases"
        SingleSpeaker["Single Speaker
        Synthesis"]
        MultiSpeaker["Multi-Speaker
        Synthesis"]
        Finetuning["Finetuning for
        New Speakers"]
    end
    
    LJSpeech --> SingleSpeaker
    LibriTTS --> MultiSpeaker
    LibriTTS --> Finetuning
```
*Diagram: Pre-trained Models and Their Applications*

### LJSpeech Model

- Download from [Hugging Face](https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main)
- Single female speaker, 24 kHz audio
- Place the model files in the repository root directory

### LibriTTS Model

- Download from [Hugging Face](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main)
- Multi-speaker model, 24 kHz audio
- For inference, also download [reference_audio.zip](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/resolve/main/reference_audio.zip) and extract to the `demo` folder

Sources: [README.md:96-104]()

## Configuration Setup

StyleTTS 2 uses YAML configuration files to define training and inference parameters:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        MainConfig["config.yml
        (Main Configuration)"]
        FinetuneConfig["config_ft.yml
        (Finetuning Configuration)"]
    end
    
    subgraph "Training Scripts"
        TrainFirst["train_first.py
        (First Stage)"]
        TrainSecond["train_second.py
        (Second Stage)"]
        TrainFinetune["train_finetune.py
        (Finetuning)"]
    end
    
    MainConfig --> TrainFirst
    MainConfig --> TrainSecond
    FinetuneConfig --> TrainFinetune
```
*Diagram: Configuration Files and Their Relationships to Training Scripts*

### Important Configuration Parameters

| Parameter | Description | Default | Note |
|-----------|-------------|---------|------|
| `OOD_data` | Path to out-of-distribution texts for SLM adversarial training | - | Format: `text\|anything` |
| `min_length` | Minimum length of OOD texts | - | For ensuring minimum synthesized speech length |
| `max_len` | Maximum audio length for training (in frames) | - | Reduce if encountering memory issues |
| `multispeaker` | Whether to train a multi-speaker model | `false` | Affects denoiser architecture |
| `batch_percentage` | Controls batch size during SLM adversarial training | - | Lower this if facing OOM issues |
| `joint_epoch` | When to start SLM adversarial training | - | Set higher than `epochs` to skip SLM training |
| `log_dir` | Directory to save checkpoints and logs | - | - |

Sources: [README.md:58-64](), [README.md:93-94]()

## Troubleshooting Common Issues

### Installation Issues

- **Issue**: GPU-related errors
  **Solution**: Ensure CUDA is properly installed and compatible with your PyTorch version

- **Issue**: Missing espeak-ng on Windows
  **Solution**: Download separately and add to PATH, or use Linux in WSL

### Non-English Language Support

- **Issue**: Using non-English languages
  **Solution**: Consider using the [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) that supports 14 languages, or train your own PL-BERT model

- **Issue**: Language not supported by built-in phonemizer
  **Solution**: Train your own text aligner as mentioned in [yl4579/AuxiliaryASR](https://github.com/yl4579/AuxiliaryASR)

Sources: [README.md:72-75]()

## Next Steps

After completing the installation and setup, you can:

1. Explore the [Inference notebooks](#5) to generate speech with pre-trained models
2. Start [Training](#4) your own StyleTTS 2 models
3. Try [Fine-tuning](#4.3) existing models for new speakers

Sources: [README.md:96-104]()

---

