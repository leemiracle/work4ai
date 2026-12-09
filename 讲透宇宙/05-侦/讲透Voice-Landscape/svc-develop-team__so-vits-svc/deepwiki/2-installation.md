<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 2 Installation · fetched 2026-12-09 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [requirements.txt](requirements.txt)
- [requirements_onnx_encoder.txt](requirements_onnx_encoder.txt)
- [requirements_win.txt](requirements_win.txt)
- [resample.py](resample.py)
- [train_index.py](train_index.py)

</details>



This guide provides step-by-step instructions for setting up the so-vits-svc environment. So-vits-svc is a singing voice conversion system that requires specific dependencies and pre-trained models to function properly. For information about how to prepare your dataset after installation, see [Data Preparation](#3).

## Environment Requirements

so-vits-svc has been tested and confirmed to work stably with Python 3.8.9. The system requires a CUDA-compatible GPU for training, although inference can be run on CPU with significant performance penalties.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 8 GB | 16+ GB |
| GPU | 4 GB VRAM | 8+ GB VRAM |
| Storage | 10 GB | 50+ GB |

Sources: [README.md:75-78]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Installation Process"
        Setup["Set up Python Environment"] --> Deps["Install Dependencies"]
        Deps --> Models["Download Pre-trained Models"]
        Models --> Verify["Verify Installation"]
    end
```

## Setting Up the Python Environment

1. **Install Python 3.8.9**
   
   Download and install Python 3.8.9 from the [official Python website](https://www.python.org/downloads/release/python-389/) or use a Python version manager.

2. **Create a Virtual Environment (Recommended)**

   ```bash
   python -m venv svc-env
   ```

3. **Activate the Virtual Environment**

   - Windows:
     ```bash
     svc-env\Scripts\activate
     ```
   - Linux/macOS:
     ```bash
     source svc-env/bin/activate
     ```

## Installing Dependencies

The project has different requirements files for different platforms:

### Standard Installation (Linux/macOS)

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-31]()

### Windows-specific Installation

```bash
pip install -r requirements_win.txt
```

Sources: [requirements_win.txt:1-34]()

### ONNX Encoder Installation (Optional)

If you plan to use ONNX encoders:

```bash
pip install -r requirements_onnx_encoder.txt
```

Sources: [requirements_onnx_encoder.txt:1-29]()

## Directory Structure

After installation, create the following directory structure for the project:

```mermaid
flowchart TD
    Root["Project Root"] --> Configs["configs/"]
    Root --> Pretrain["pretrain/"]
    Root --> Dataset["dataset_raw/"]
    Root --> Logs["logs/44k/"]
    Root --> Raw["raw/"]
    
    Pretrain --> SpeechEnc["Speech Encoders"]
    Pretrain --> NSF["nsf_hifigan/"]
    Pretrain --> F0Pred["F0 Predictors"]
    
    Logs --> G["G_0.pth (Optional)"]
    Logs --> D["D_0.pth (Optional)"]
    Logs --> Diff["diffusion/model_0.pt (Optional)"]
```

Sources: [README.md:82-155]()

## Downloading Pre-trained Models

The system requires several pre-trained models. Download and place them in the appropriate directories as described below.

### Required: Speech Encoder

You must choose one of the following speech encoders:

#### 1. ContentVec (Recommended)

Download one of these models:
- [checkpoint_best_legacy_500.pt](https://ibm.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr) (Original)
- [hubert_base.pt](https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/hubert_base.pt) (Smaller alternative, rename to checkpoint_best_legacy_500.pt)

Place in: `pretrain/` directory

#### 2. HubertSoft

- [hubert-soft-0d54a1f4.pt](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt)

Place in: `pretrain/` directory

#### 3. Whisper-PPG

- [medium.pt](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) for `whisper-ppg`
- [large-v2.pt](https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt) for `whisper-ppg-large`

Place in: `pretrain/` directory

#### 4. CNHubert Large

- [chinese-hubert-large-fairseq-ckpt.pt](https://huggingface.co/TencentGameMate/chinese-hubert-large/resolve/main/chinese-hubert-large-fairseq-ckpt.pt)

Place in: `pretrain/` directory

#### 5. DPHubert

- [DPHuBERT-sp0.75.pth](https://huggingface.co/pyf98/DPHuBERT/resolve/main/DPHuBERT-sp0.75.pth)

Place in: `pretrain/` directory

#### 6. WavLM

- [WavLM-Base+.pt](https://valle.blob.core.windows.net/share/wavlm/WavLM-Base+.pt?sv=2020-08-04&st=2023-03-01T07%3A51%3A05Z&se=2033-03-02T07%3A51%3A00Z&sr=c&sp=rl&sig=QJXmSJG9DbMKf48UDIU1MfzIro8HQOf3sqlNXiflY1I%3D)

Place in: `pretrain/` directory

#### 7. OnnxHubert/ContentVec

- Download models from [MoeSS-SUBModel](https://huggingface.co/NaruseMioShirakana/MoeSS-SUBModel/tree/main)

Place in: `pretrain/` directory

Sources: [README.md:82-142]()

### Optional (Strongly Recommended): Base Models

- Pre-trained model files: `G_0.pth` `D_0.pth`
  - Place them in the `logs/44k` directory

- Diffusion model pre-training file: `model_0.pt`
  - Place it in the `logs/44k/diffusion` directory

Sources: [README.md:144-155]()

### Optional: Additional Components

#### NSF-HIFIGAN (Required for enhancer or shallow diffusion)

- [nsf_hifigan_20221211.zip](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip)
  - Unzip and place the four files under the `pretrain/nsf_hifigan` directory

#### RMVPE (F0 Predictor)

- [rmvpe.zip](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip)
  - Extract and rename `model.pt` to `rmvpe.pt`
  - Place in the `pretrain/` directory

#### FCPE (F0 Predictor)

- [fcpe.pt](https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/fcpe.pt)
  - Place in the `pretrain/` directory

Sources: [README.md:159-194]()

## Complete Installation Command Reference

Here's a summary of all the necessary commands to set up the environment:

```bash
# Create and activate virtual environment
python -m venv svc-env
source svc-env/bin/activate  # Linux/macOS
# OR
svc-env\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt  # Linux/macOS
# OR
pip install -r requirements_win.txt  # Windows

# Create necessary directories
mkdir -p pretrain/nsf_hifigan logs/44k/diffusion dataset_raw raw configs

# Download ContentVec model (example)
wget -P pretrain/ https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/hubert_base.pt -O pretrain/checkpoint_best_legacy_500.pt

# Download NSF-HIFIGAN (optional)
wget -P pretrain/ https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip
unzip -od pretrain/nsf_hifigan pretrain/nsf_hifigan_20221211.zip
```

## Google Colab Setup

so-vits-svc provides a Google Colab notebook for easy setup in a cloud environment:

1. Open the [so-vits-svc Colab notebook](https://colab.research.google.com/github/svc-develop-team/so-vits-svc/blob/4.1-Stable/sovits4_for_colab.ipynb)
2. Follow the instructions in the notebook to set up the environment
3. The notebook will guide you through downloading pre-trained models and configuring the system

Sources: [README.md:8-8]()

## Verifying Installation

After completing the installation, verify it by running:

```bash
python resample.py --help
```

You should see the help message for the resample.py script, which is one of the preprocessing tools.

Sources: [resample.py:89-98]()

## Common Installation Issues

### CUDA Compatibility

If you encounter CUDA errors, ensure your PyTorch installation matches your CUDA version:

```bash
# For CUDA 11.7
pip install torch==1.13.1+cu117 torchaudio==0.13.1 --extra-index-url https://download.pytorch.org/whl/cu117

# For CUDA 11.8
pip install torch==1.13.1+cu118 torchaudio==0.13.1 --extra-index-url https://download.pytorch.org/whl/cu118
```

### Import Errors

If you encounter import errors for specific modules, install them individually:

```bash
pip install module_name
```

### Permission Issues

When downloading pre-trained models, you might encounter permission issues. Run your terminal or command prompt with administrator privileges or use the `--user` flag with pip.

```bash
pip install --user -r requirements.txt
```

## Library Dependencies Explained

The following diagram illustrates the key dependencies and their roles in the so-vits-svc system:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        PyTorch["PyTorch/Torchaudio"] --> |"Neural network framework"| NeuralModels["SVC Models"]
        FFmpeg["ffmpeg-python"] --> |"Audio processing"| AudioProcessing["Audio Processing"]
        Fairseq["fairseq==0.12.2"] --> |"Contains HuBERT/ContentVec"| SpeechEncoders["Speech Encoders"]
        Librosa["librosa==0.9.1"] --> |"Audio feature extraction"| FeatureExtraction["Feature Extraction"]
        
        PyWorld["pyworld"] --> |"F0 extraction"| F0Extraction["F0 Extraction"]
        TorchCrepe["torchcrepe"] --> |"F0 extraction"| F0Extraction
        PraatParselmouth["praat-parselmouth"] --> |"F0 extraction"| F0Extraction
        
        Onnx["onnx/onnxruntime"] --> |"Model export/inference"| ModelExport["Model Export"]
        
        EdgeTTS["edge_tts"] --> |"Text-to-Speech for WebUI"| WebInterface["Web Interface"]
        Gradio["gradio>=3.7.0"] --> |"Web UI framework"| WebInterface
    end
```

Sources: [requirements.txt:1-31](), [requirements_win.txt:1-34]()

## Software Component Architecture

```mermaid
flowchart LR
    subgraph "Installation Components"
        PyEnv["Python Environment"] --> Dependencies["Python Dependencies"]
        Dependencies --> PretrainedModels["Pre-trained Models"]
        
        PretrainedModels --> SpeechEncoder["Speech Encoder
        (ContentVec/HubertSoft/etc.)"]
        
        PretrainedModels --> |"Optional"| F0Predictor["F0 Predictor
        (RMVPE/FCPE/etc.)"]
        
        PretrainedModels --> |"Optional"| Vocoder["Vocoder
        (NSF-HIFIGAN)"]
        
        PretrainedModels --> |"Optional"| BaseModels["Base Models
        (G_0.pth/D_0.pth)"]
        
        PretrainedModels --> |"Optional"| DiffusionModel["Diffusion Model
        (model_0.pt)"]
    end
```

Sources: [README.md:82-194]()

## Next Steps

After completing the installation, you're ready to proceed with:

1. [Data Preparation](#3) - Preparing your audio dataset for training
2. [Training](#4) - Training your custom voice conversion model
3. [Inference](#5) - Converting voices using your trained model

---

