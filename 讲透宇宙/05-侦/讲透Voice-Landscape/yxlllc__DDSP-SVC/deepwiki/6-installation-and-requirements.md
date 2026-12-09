<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 6 Installation and Requirements · fetched 2026-12-09 -->

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/train/.gitignore](data/train/.gitignore)
- [draw.py](draw.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a step-by-step guide for installing DDSP-SVC and setting up all necessary dependencies. This covers environment setup, required packages, pre-trained models configuration, and directory structure preparation. For information on preprocessing and training, see [Preprocessing](#3.1) and [Training DDSP Models](#3.3).

## System Requirements

Before installing DDSP-SVC, ensure your system meets the following requirements:

| Component | Recommendation |
|-----------|---------------|
| **Operating System** | Windows/Linux (Windows tested more extensively) |
| **Python Version** | 3.8 (recommended) |
| **GPU** | CUDA-compatible NVIDIA GPU (GTX 1660 or better) |
| **RAM** | 16GB+ recommended (especially for large datasets) |
| **Storage** | Depends on dataset size (10GB+ recommended) |

The system can run on CPU-only machines, but a GPU is strongly recommended for both training and real-time inference.

Sources: [README.md:183-186]()

## Installation Process

The installation of DDSP-SVC follows this sequence:

```mermaid
flowchart TD
    A["Install PyTorch"] --> B["Install Dependencies"]
    B --> C["Configure Pre-trained Models"]
    C --> D1["Feature Encoder"]
    C --> D2["Vocoder/Enhancer"]
    C --> D3["Pitch Extractor"]
    D1 --> E["Prepare Directory Structure"]
    D2 --> E
    D3 --> E
    E --> F["Ready for Training/Inference"]
```

Sources: [README.md:175-183]()

### 1. Installing PyTorch

First, install PyTorch from the official website to ensure compatibility with your CUDA version:

1. Visit [https://pytorch.org/](https://pytorch.org/)
2. Select your preferences (CUDA version, OS, etc.)
3. Run the provided installation command

Recommended configurations that have been tested:
- Python 3.8 + torch 1.9.1 + torchaudio 0.6.0
- Python 3.8 + cuda 11.8 + torch 2.0.0 + torchaudio 2.0.1 (faster training)

Sources: [README.md:177-186]()

### 2. Installing Dependencies

After installing PyTorch, install the remaining dependencies:

```bash
pip install -r requirements.txt
```

The requirements include:

```mermaid
graph TD
    A["DDSP-SVC Dependencies"] --> B["Audio Processing"]
    A --> C["ML Frameworks"]
    A --> D["Web/API"]
    A --> E["Visualization"]
    A --> F["Utils"]
    
    B --> B1["librosa"]
    B --> B2["praat-parselmouth"]
    B --> B3["pyworld"]
    B --> B4["resampy"]
    B --> B5["SoundFile"]
    B --> B6["sounddevice"]
    B --> B7["wave"]
    
    C --> C1["torch (pre-installed)"]
    C --> C2["fairseq"]
    C --> C3["transformers"]
    C --> C4["torchcrepe"]
    C --> C5["torchfcpe"]
    C --> C6["local_attention"]
    
    D --> D1["flask"]
    D --> D2["flask_cors"]
    D --> D3["gradio"]
    
    E --> E1["tensorboard"]
    E --> E2["matplotlib"]
    
    F --> F1["numpy"]
    F --> F2["scipy"]
    F --> F3["scikit_learn"]
    F --> F4["tqdm"]
    F --> F5["FreeSimpleGUI"]
    F --> F6["einops"]
    F --> F7["gin/gin_config"]
    F --> F8["PyYAML"]
```

Sources: [requirements.txt:1-27]()

### 3. Configuring Pre-trained Models

DDSP-SVC requires several pre-trained models to function. These must be downloaded and placed in specific locations.

#### Feature Encoder (choose one)

**Option 1: ContentVec (Recommended)**
1. Download from: [https://ibm.ent.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr](https://ibm.ent.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr)
2. Place in `pretrain/contentvec/` folder

**Option 2: HubertSoft**
1. Download from: [https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt)
2. Place in `pretrain/hubert/` folder
3. Update the configuration file to use HubertSoft instead of ContentVec

#### Vocoder/Enhancer

1. Download NSF-HiFiGAN: [https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-44.1k-hop512-128bin-2024.02/nsf_hifigan_44.1k_hop512_128bin_2024.02.zip](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-44.1k-hop512-128bin-2024.02/nsf_hifigan_44.1k_hop512_128bin_2024.02.zip)
2. Unzip and rename the checkpoint file to match the path specified in your configuration file (default: `pretrain/nsf_hifigan/model`)
3. Ensure the `config.json` is in the same directory (e.g., `pretrain/nsf_hifigan/config.json`)

#### Pitch Extractor

1. Download RMVPE: [https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip)
2. Unzip into the `pretrain/` directory

Sources: [README.md:187-208]()

## Directory Structure

DDSP-SVC requires a specific directory structure, especially for training data:

```mermaid
graph TD
    A["Project Root"] --> B["data/"]
    A --> C["pretrain/"]
    A --> D["configs/"]
    A --> E["exp/"]
    
    B --> B1["train/audio/"]
    B --> B2["val/audio/"]
    
    C --> C1["contentvec/"]
    C --> C2["hubert/"]
    C --> C3["nsf_hifigan/"]
    C --> C4["rmvpe/"]
    
    D --> D1["combsub.yaml"]
    D --> D2["sins.yaml"]
    D --> D3["diffusion.yaml"]
    D --> D4["diffusion-new.yaml"]
    D --> D5["diffusion-fast.yaml"]
    D --> D6["reflow.yaml"]
    
    E --> E1["Training Checkpoints"]
    
    B1 --> F1["Single Speaker Setup"]
    B1 --> F2["Multi-Speaker Setup"]
    B2 --> G1["Single Speaker Setup"]
    B2 --> G2["Multi-Speaker Setup"]
    
    F1 --> H1["audio files (.wav)"]
    F2 --> H2["1/audio files"]
    F2 --> H3["2/audio files"]
    F2 --> H4[".../"]
    G1 --> I1["audio files (.wav)"]
    G2 --> I2["1/audio files"]
    G2 --> I3["2/audio files"]
    G2 --> I4[".../"]
```

### Single-Speaker Setup

For single-speaker models (`n_spk = 1` in config), the directory structure is:

```
data/
├── train/
│   └── audio/
│       ├── file1.wav
│       ├── file2.wav
│       └── ...
└── val/
    └── audio/
        ├── file1.wav
        ├── file2.wav
        └── ...
```

### Multi-Speaker Setup

For multi-speaker models (`n_spk > 1` in config), use integer folder names (1, 2, ...) for each speaker:

```
data/
├── train/
│   └── audio/
│       ├── 1/
│       │   ├── file1.wav
│       │   └── ...
│       ├── 2/
│       │   ├── file1.wav
│       │   └── ...
│       └── .../
└── val/
    └── audio/
        ├── 1/
        │   ├── file1.wav
        │   └── ...
        ├── 2/
        │   ├── file1.wav
        │   └── ...
        └── .../
```

Sources: [README.md:209-280](), [data/train/.gitignore:1-3]()

## Validation Data Selection

You can use the provided utility script to help select validation data from your training set:

```bash
python draw.py
```

This script extracts a small subset of your training data to use as validation data. You can adjust parameters like:

- Sample percentage with `-r` (default: 1%)
- Minimum number of extracted files: 2 (hardcoded)
- Maximum number of extracted files: 10 (hardcoded)
- Only files longer than 2 seconds are selected

The script maintains the folder structure when extracting validation data, making it suitable for both single and multi-speaker setups.

Sources: [draw.py:1-143](), [README.md:212-217]()

## Installation Verification

After completing all installation steps, you can verify your installation by:

1. Ensuring all pre-trained models are correctly placed
2. Checking all directories are properly set up
3. Running a small preprocessing task:

```bash
python preprocess.py -c configs/combsub.yaml
```

If this command runs without errors, your installation is likely successful.

Sources: [README.md:221-224]()

## Common Issues and Troubleshooting

### Dependency Conflicts
- Ensure PyTorch is installed before other dependencies
- Very new or very old dependency versions may cause compatibility issues

### Audio File Compatibility
- All audio files should have the same sampling rate as specified in your config file
- Audio duration should be at least 2 seconds

### Pre-trained Model Issues
- Check for download corruption of pre-trained models
- Ensure the model paths in configuration files match your actual directory structure

### Memory Issues
- If loading data causes out-of-memory errors, set `cache_all_data` to `false` in configuration files
- Consider reducing batch size for large datasets

### Preprocessing Speed
- If audio sampling rates don't match the configuration, preprocessing will be slow due to resampling

Sources: [README.md:183-186](), [README.md:237-244]()