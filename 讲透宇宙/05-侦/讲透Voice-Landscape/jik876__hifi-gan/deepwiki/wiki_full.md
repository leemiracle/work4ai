# Page: HiFi-GAN Overview

# HiFi-GAN Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [validation_loss.png](validation_loss.png)

</details>



HiFi-GAN is a Generative Adversarial Network (GAN) designed for efficient and high-fidelity speech synthesis, developed to transform mel-spectrograms into audio waveforms. This document provides a comprehensive overview of the HiFi-GAN system, its architecture, key components, and capabilities. For installation instructions, see [Installation and Requirements](#1.1), and for code organization details, see [Project Structure](#1.2).

## Purpose and Capabilities

HiFi-GAN addresses the challenge of generating high-quality speech waveforms with efficient computation. The system achieves:

- High-fidelity audio generation comparable to autoregressive and flow-based models
- Significantly faster synthesis speed (167.9× real-time on V100 GPU for high-fidelity mode)
- Efficient CPU inference (13.4× real-time with the small footprint version)
- Effective modeling of periodic patterns in audio signals
- Generalizability to unseen speakers and different voice characteristics

Sources: [README.md:1-22]()

## System Architecture

The HiFi-GAN system consists of three primary components that work together in a GAN framework:

**Diagram: HiFi-GAN Core Architecture**
```mermaid
flowchart TD
    subgraph "Input"
        mel["Mel-Spectrogram"]
    end
    
    subgraph "Core Components"
        gen["Generator (V1/V2/V3)"]
        mpd["Multi-Period Discriminator (MPD)"]
        msd["Multi-Scale Discriminator (MSD)"]
    end
    
    subgraph "Output"
        wave["Audio Waveform"]
    end
    
    mel --> gen
    gen --> wave
    wave --> mpd
    wave --> msd
    mpd --> loss["Adversarial & Feature Matching Loss"]
    msd --> loss
    loss --> gen
```

Sources: [README.md:9-20]()

### Generator

The generator transforms mel-spectrograms into raw audio waveforms. HiFi-GAN offers three generator variants with different architectures and efficiency trade-offs:

- **V1**: The full model with highest audio quality
- **V2**: Medium-sized model balancing quality and efficiency
- **V3**: Small footprint model optimized for CPU inference

Each generator uses a combination of transposed convolutions for upsampling and multi-receptive field fusion (MRF) to capture patterns at various scales.

### Multi-Period Discriminator (MPD)

The MPD evaluates the realism of generated audio by analyzing various periodic patterns. It consists of multiple sub-discriminators, each operating on audio samples with a specific period, enabling the model to focus on different frequency components of the signal.

### Multi-Scale Discriminator (MSD)

The MSD complements the MPD by analyzing the generated audio at multiple resolutions. It applies average pooling with different factors to downsample the audio, helping the generator focus on improving quality at different time scales.

Sources: [README.md:9-20]()

## Data Flow: Training and Inference

HiFi-GAN has distinct pipelines for training and inference:

**Diagram: HiFi-GAN Training Process**
```mermaid
flowchart LR
    subgraph "Data Preparation"
        audio["Audio Files"] --> wavs["LJSpeech-1.1/wavs"]
        wavs --> dataset["MelDataset"]
        dataset --> loader["DataLoader"]
    end
    
    subgraph "Model Configuration"
        config["config_v1/v2/v3.json"] --> modelParams["Model Parameters"]
    end
    
    subgraph "Training Process"
        loader --> realAudio["Real Audio"]
        loader --> melSpec["Mel-Spectrogram"]
        melSpec --> generator["Generator"]
        generator --> synthAudio["Synthesized Audio"]
        synthAudio --> synthMel["Synthesized Mel"]
        
        realAudio --> mpdReal["MPD (Real)"]
        synthAudio --> mpdFake["MPD (Fake)"]
        realAudio --> msdReal["MSD (Real)"]
        synthAudio --> msdFake["MSD (Fake)"]
        
        mpdReal --> discLoss["Discriminator Loss"]
        mpdFake --> discLoss
        msdReal --> discLoss
        msdFake --> discLoss
        
        mpdFake --> genAdvLoss["Generator Adversarial Loss"]
        msdFake --> genAdvLoss
        synthMel --> melLoss["Mel-Spectrogram Loss"]
        mpdFake --> featLoss["Feature Matching Loss"]
        msdFake --> featLoss
        
        melLoss --> totalGenLoss["Total Generator Loss"]
        genAdvLoss --> totalGenLoss
        featLoss --> totalGenLoss
    end
    
    subgraph "Checkpointing"
        totalGenLoss --> valLoss["Validation Loss"]
        valLoss --> checkpoint["Save to cp_hifigan/"]
    end
```

**Diagram: HiFi-GAN Inference Process**
```mermaid
flowchart LR
    subgraph "Inference from WAV (inference.py)"
        testFiles["test_files/"] --> audioLoad["Load WAV Files"]
        audioLoad --> melExtract["Extract Mel-Spectrogram"]
    end
    
    subgraph "Inference from Mel (inference_e2e.py)"
        testMel["test_mel_files/"] --> melLoad["Load Mel-Spectrogram"]
    end
    
    subgraph "Generation Process"
        melExtract --> generator["Generator"]
        melLoad --> generator
        checkpoint["Pretrained Generator Checkpoint"] --> generator
        generator --> synthAudio["Synthesized Audio"]
        synthAudio --> saveWav["Save to generated_files/"]
    end
```

Sources: [README.md:33-99]()

## Training Process

Training HiFi-GAN involves the following key steps:

1. **Data Preparation**: Audio files from datasets like LJSpeech are loaded and processed into mel-spectrograms
2. **Generator Training**: The generator learns to convert mel-spectrograms to audio that can fool the discriminators
3. **Discriminator Training**: Both MPD and MSD learn to distinguish between real and generated audio
4. **Loss Calculation**: Multiple loss components are combined to guide the training:
   - Mel-spectrogram loss (L1 distance between real and synthesized mel-spectrograms)
   - Adversarial loss (how well the generator fools the discriminators)
   - Feature matching loss (L1 distance between feature maps of real and fake audio in discriminators)

Training can be started with a single command specifying the configuration file:

```
python train.py --config config_v1.json
```

Sources: [README.md:33-42](), [validation_loss.png:1]()

## Inference Methods

HiFi-GAN supports two primary inference modes:

### Direct Audio Processing (inference.py)
Takes audio files as input, converts them to mel-spectrograms internally, then generates new audio. This is useful for audio-to-audio transformation:

```
python inference.py --checkpoint_file [generator checkpoint file path]
```

### End-to-End Inference (inference_e2e.py)
Takes pre-generated mel-spectrograms as input and converts them to audio. This allows integration with text-to-speech systems:

```
python inference_e2e.py --checkpoint_file [generator checkpoint file path]
```

Sources: [README.md:80-99]()

## Configuration System

HiFi-GAN uses JSON configuration files to define model architecture and training parameters:

| Configuration File | Generator Version | Description |
|--------------------|-------------------|-------------|
| config_v1.json | V1 | Full model with highest quality |
| config_v2.json | V2 | Medium model with balanced performance |
| config_v3.json | V3 | Small footprint model for CPU inference |

Key configuration parameters include:
- Resblock architectures and kernel sizes
- Upsampling rates and methods
- Mel-spectrogram parameters (n_fft, hop size)
- Training parameters (batch size, learning rate)

Sources: [README.md:37-39]()

## Pretrained Models

HiFi-GAN provides several pretrained models for different use cases:

| Model Type | Generator | Dataset | Fine-Tuned | Purpose |
|------------|-----------|---------|------------|---------|
| LJ_V1/V2/V3 | V1/V2/V3 | LJSpeech | No | General speech synthesis |
| LJ_FT_T2_V1/V2/V3 | V1/V2/V3 | LJSpeech | Yes (Tacotron2) | End-to-end TTS integration |
| VCTK_V1/V2/V3 | V1/V2/V3 | VCTK | No | Multi-speaker capability |
| UNIVERSAL_V1 | V1 | Universal | No | Base for transfer learning |

Sources: [README.md:44-62]()

## Fine-Tuning Process

HiFi-GAN can be fine-tuned on mel-spectrograms from other systems (like Tacotron2) to optimize compatibility:

1. Generate mel-spectrograms using the target system
2. Place the generated mel-spectrograms in the `ft_dataset` folder
3. Run fine-tuning with the appropriate configuration:
   ```
   python train.py --fine_tuning True --config config_v1.json
   ```

This process allows HiFi-GAN to adapt to the specific characteristics of mel-spectrograms produced by different upstream models.

Sources: [README.md:64-77]()

## Integration with TTS Systems

HiFi-GAN can serve as a vocoder in end-to-end text-to-speech pipelines, working with:
- Tacotron2 (explicitly supported with fine-tuned models)
- Glow-TTS
- Other mel-spectrogram generation models

The integration workflow typically involves:
1. Text-to-mel generation using a TTS model
2. Mel-to-audio conversion using HiFi-GAN inference_e2e.py

Sources: [README.md:90-99]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.py](env.py)

</details>



This document provides comprehensive instructions for setting up the HiFi-GAN system, including all dependencies, installation steps, and system requirements. It covers the initial setup process needed before training models or running inference. For information about training models, see [Training Process](#4), and for inference procedures, see [Inference](#5).

## System Requirements

HiFi-GAN can run on both CPU and GPU systems, though GPU is strongly recommended for training.

### Hardware Requirements

```mermaid
graph TD
    subgraph "Hardware Requirements"
        cpu["CPU"]
        gpu["GPU (recommended)"]
        ram["RAM"]
        storage["Storage"]
    end
    
    cpu --> cpuReq["Modern multi-core processor"]
    gpu --> gpuReq["NVIDIA GPU with CUDA support\n(V100/RTX 2080 Ti or better recommended)"]
    ram --> ramReq["16GB+ RAM\n(32GB+ recommended for training)"]
    storage --> storageReq["At least 50GB for code,\ndatasets, and checkpoints"]
```

Sources: [README.md:25-30]()

### Software Requirements

```mermaid
graph TD
    subgraph "Software Dependencies"
        python["Python >= 3.6"]
        cuda["CUDA Toolkit\n(for GPU training)"]
        os["Operating System"]
    end
    
    python --> pyPackages["Python Packages"]
    pyPackages --> torch["PyTorch"]
    pyPackages --> numpy["NumPy"]
    pyPackages --> scipy["SciPy"]
    pyPackages --> librosa["Librosa"]
    pyPackages --> others["Other dependencies\n(specified in requirements.txt)"]
    
    os --> osTypes["Linux (recommended)\nWindows/macOS (supported)"]
    cuda --> cudaVer["Compatible with\ninstalled PyTorch"]
```

Sources: [README.md:25-30]()

## Installation Process

### Step 1: Python Environment Setup

First, ensure you have Python 3.6 or newer installed on your system. It's recommended to use a virtual environment:

```bash
# Create a virtual environment
python -m venv hifigan-env

# Activate the environment
# On Linux/macOS:
source hifigan-env/bin/activate
# On Windows:
# hifigan-env\Scripts\activate
```

### Step 2: Clone the Repository

```bash
git clone https://github.com/jik876/hifi-gan.git
cd hifi-gan
```

### Step 3: Install Dependencies

All required Python packages are listed in the requirements.txt file. Install them using pip:

```bash
pip install -r requirements.txt
```

The key dependencies include PyTorch, NumPy, SciPy, Librosa, and others necessary for audio processing and neural network training.

Sources: [README.md:25-28]()

## Dataset Preparation

HiFi-GAN is primarily trained on the LJ Speech dataset, but it can also be trained on other datasets like VCTK. Below are the steps to prepare the LJ Speech dataset:

### LJ Speech Dataset

```mermaid
flowchart LR
    subgraph "Dataset Preparation Process"
        download["Download LJSpeech Dataset"]
        extract["Extract Archive"]
        organize["Organize Files"]
        validate["Validate Structure"]
    end
    
    download --> extract
    extract --> organize
    organize --> validate
    
    validate --> structure["Correct Directory Structure:\nLJSpeech-1.1/wavs/*.wav"]
```

1. Download the [LJ Speech dataset](https://keithito.com/LJ-Speech-Dataset/).
2. Extract the downloaded archive.
3. Make sure all WAV files are located in the `LJSpeech-1.1/wavs` directory.

```
LJSpeech-1.1/
└── wavs/
    ├── LJ001-0001.wav
    ├── LJ001-0002.wav
    └── ...
```

Sources: [README.md:29-30]()

### Other Datasets

For other datasets (like VCTK), ensure all audio files are:
- In WAV format
- Properly organized in a directory structure
- Sampled at a compatible rate (typically 22.05 kHz)

## Configuration Setup

HiFi-GAN provides three pre-configured model architectures (V1, V2, and V3), each with its own configuration file.

```mermaid
graph TD
    subgraph "Configuration Files"
        config["Configuration JSON Files"]
    end
    
    config --> v1["config_v1.json\n(Highest quality, largest model)"]
    config --> v2["config_v2.json\n(Medium quality and size)"]
    config --> v3["config_v3.json\n(Smallest model, fastest inference)"]
    
    v1 --> params1["Model Parameters\nAudio Processing Settings\nTraining Settings"]
    v2 --> params2["Model Parameters\nAudio Processing Settings\nTraining Settings"]
    v3 --> params3["Model Parameters\nAudio Processing Settings\nTraining Settings"]
```

Each configuration file contains:
- Model architecture parameters
- Audio processing settings
- Training configurations

When running training or inference, you'll specify which configuration to use, for example:

```bash
python train.py --config config_v1.json
```

Sources: [README.md:33-39](), [env.py:11-15]()

## Directory Structure

After installation, your HiFi-GAN directory should look like this:

```
hifi-gan/
├── config_v1.json
├── config_v2.json
├── config_v3.json
├── env.py
├── inference.py
├── inference_e2e.py
├── LJSpeech-1.1/
│   └── wavs/
│       └── *.wav
├── models.py
├── meldataset.py
├── README.md
├── requirements.txt
├── train.py
└── utils.py
```

Additional directories created during training and inference:
- `cp_hifigan/`: Stores checkpoints and configuration copies
- `test_files/`: For storing WAV files for inference
- `generated_files/`: Stores output from inference
- `test_mel_files/`: For storing mel-spectrograms for end-to-end inference
- `generated_files_from_mel/`: Stores output from end-to-end inference

Sources: [README.md:33-39](), [README.md:80-99]()

## Verification of Installation

To verify that HiFi-GAN is correctly installed and configured, you can run the following checks:

### 1. Environment Check

Verify that all dependencies are correctly installed:

```bash
pip list | grep -E "torch|numpy|librosa|scipy"
```

### 2. Quick Test Using Pretrained Models

The fastest way to verify your installation is to run inference using a pretrained model:

1. Download a pretrained model from the [provided link](https://drive.google.com/drive/folders/1-eEYTB5Av9jNql0WGBlRoi-WH2J7bp5Y?usp=sharing).
2. Create a `test_files` directory and place a WAV file inside.
3. Run inference:
   ```bash
   python inference.py --checkpoint_file [path_to_downloaded_checkpoint]
   ```
4. Check the `generated_files` directory for the output WAV file.

If the inference process completes without errors and produces a WAV file, your installation is successful.

Sources: [README.md:44-61](), [README.md:80-87]()

## Troubleshooting Common Issues

### CUDA Issues
If you encounter CUDA-related errors, verify that:
- Your PyTorch installation matches your CUDA version
- The GPU is properly detected by running `torch.cuda.is_available()`

### Dataset Issues
If you have problems with the dataset:
- Ensure audio files are in WAV format
- Check that paths in configuration files match your actual directory structure

### Memory Issues
If you run into out-of-memory errors:
- Reduce batch size in the configuration file
- Try using a smaller model (V2 or V3 instead of V1)
- If training, consider using a machine with more GPU memory

---

With this installation guide completed, you can proceed to [Training Process](#4) to learn how to train HiFi-GAN models or [Inference](#5) to generate audio using pretrained models.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)
- [inference_e2e.py](inference_e2e.py)
- [meldataset.py](meldataset.py)
- [train.py](train.py)

</details>



This document provides a detailed explanation of the HiFi-GAN codebase organization, including the purpose of each file, how the components interact, and the overall file structure. For information about the model architecture itself, see [Model Architecture](#2).

## Core Files Overview

The HiFi-GAN codebase is organized into a set of Python modules with clearly defined responsibilities:

```mermaid
graph TD
    subgraph "Core Files"
        models["models.py - Neural network architectures"]
        meldataset["meldataset.py - Audio data handling"]
        train["train.py - Training pipeline"]
        inference_wav["inference.py - WAV-to-WAV inference"]
        inference_mel["inference_e2e.py - Mel-to-WAV inference"]
        utils["utils.py - Utility functions"]
        env["env.py - Environment setup"]
    end
    
    subgraph "Configuration"
        config_v1["config_v1.json - V1 model config"]
        config_v2["config_v2.json - V2 model config"]
        config_v3["config_v3.json - V3 model config"]
    end
    
    train --> models
    train --> meldataset
    train --> utils
    train --> env
    
    inference_wav --> models
    inference_wav --> meldataset
    inference_mel --> models
    
    config_v1 --> train
    config_v2 --> train
    config_v3 --> train
```

Sources: [README.md](), [train.py](), [inference.py](), [inference_e2e.py]()

## Detailed File Descriptions

### Model Definition Files

| File | Purpose |
|------|---------|
| `models.py` | Contains the Generator, MultiPeriodDiscriminator, and MultiScaleDiscriminator implementations, plus loss functions |
| `env.py` | Contains environment utilities including the AttrDict class for handling configuration parameters |
| `utils.py` | Provides utilities for plotting spectrograms, checkpoint handling, and other helper functions |

### Data Processing Files

| File | Purpose |
|------|---------|
| `meldataset.py` | Implements audio loading, preprocessing, and conversion to mel-spectrograms. Contains the MelDataset class for data handling during training |

### Training and Inference Files

| File | Purpose |
|------|---------|
| `train.py` | Main training script that orchestrates the adversarial training process |
| `inference.py` | Script for generating audio from WAV files using a trained model |
| `inference_e2e.py` | Script for generating audio directly from mel-spectrograms |

### Configuration Files

| File | Purpose |
|------|---------|
| `config_v1.json` | Configuration for V1 generator (largest, highest quality model) |
| `config_v2.json` | Configuration for V2 generator (medium-sized model) |
| `config_v3.json` | Configuration for V3 generator (smallest, fastest model) |

Sources: [README.md:35-37]()

## Code Entity Relationships

The following diagram illustrates how key classes and functions in the codebase interact during the training process:

```mermaid
flowchart LR
    subgraph "meldataset.py"
        MelDataset["MelDataset class"]
        load_wav["load_wav()"]
        mel_spec["mel_spectrogram()"]
    end
    
    subgraph "models.py"
        Generator["Generator class"]
        MPD["MultiPeriodDiscriminator class"]
        MSD["MultiScaleDiscriminator class"]
        g_loss["generator_loss()"]
        d_loss["discriminator_loss()"]
        f_loss["feature_loss()"]
    end
    
    subgraph "train.py"
        train_func["train() function"]
        data_loader["DataLoader setup"]
        optim_setup["Optimizer setup"]
        train_loop["Training loop"]
    end
    
    subgraph "utils.py"
        save_ckpt["save_checkpoint()"]
        load_ckpt["load_checkpoint()"]
        plot_spec["plot_spectrogram()"]
    end
    
    MelDataset --> |"used by"| data_loader
    load_wav --> |"called by"| MelDataset
    mel_spec --> |"called by"| MelDataset
    mel_spec --> |"called in"| train_loop
    
    Generator --> |"initialized in"| train_func
    MPD --> |"initialized in"| train_func
    MSD --> |"initialized in"| train_func
    
    g_loss --> |"used in"| train_loop
    d_loss --> |"used in"| train_loop
    f_loss --> |"used in"| train_loop
    
    save_ckpt --> |"called by"| train_loop
    load_ckpt --> |"called by"| train_func
    plot_spec --> |"used for"| train_loop
```

Sources: [train.py:24-226](), [meldataset.py:86-168](), [models.py]()

## Data Flow Diagrams

### Training Pipeline

The training process in HiFi-GAN involves multiple components working together:

```mermaid
flowchart TD
    subgraph "Data Processing"
        wav["WAV Files"]
        mel["Mel-Spectrograms"]
        dataset["MelDataset class"]
        data_loader["DataLoader"]
        
        wav --> |"load_wav()"| dataset
        dataset --> |"mel_spectrogram()"| mel
        dataset --> data_loader
    end
    
    subgraph "Model Training"
        generator["Generator"]
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
        
        fake_audio["Generated Audio"]
        real_audio["Ground Truth Audio"]
        
        gen_opt["Generator Optimizer"]
        disc_opt["Discriminator Optimizer"]
        
        mel_loss["Mel-Spectrogram Loss"]
        feat_loss["Feature Matching Loss"]
        adv_loss["Adversarial Loss"]
    end
    
    data_loader --> |"mel-specs"| generator
    data_loader --> |"audio"| real_audio
    
    generator --> fake_audio
    
    fake_audio --> |"input"| mpd
    real_audio --> |"input"| mpd
    fake_audio --> |"input"| msd
    real_audio --> |"input"| msd
    
    mpd --> |"discriminator_loss()"| disc_opt
    msd --> |"discriminator_loss()"| disc_opt
    
    fake_audio --> |"mel_spectrogram()"| mel_loss
    mpd --> |"feature_loss()"| feat_loss
    msd --> |"feature_loss()"| feat_loss
    mpd --> |"generator_loss()"| adv_loss
    msd --> |"generator_loss()"| adv_loss
    
    mel_loss --> gen_opt
    feat_loss --> gen_opt
    adv_loss --> gen_opt
    
    gen_opt --> generator
    disc_opt --> mpd
    disc_opt --> msd
```

Sources: [train.py:113-156](), [meldataset.py:49-71]()

### Inference Pipeline

The inference process has two pathways depending on the input type:

```mermaid
flowchart LR
    subgraph "Inference from WAV (inference.py)"
        wav_files["WAV Files"]
        load_audio["load_wav()"]
        extract_mel["get_mel()"]
    end
    
    subgraph "Inference from Mel (inference_e2e.py)"
        mel_files["Mel-Spectrogram Files (.npy)"]
    end
    
    subgraph "Common Generation Path"
        generator["Generator"]
        checkpoint["Checkpoint File"]
        config["Configuration File"]
        output["Generated Audio"]
    end
    
    wav_files --> load_audio
    load_audio --> extract_mel
    extract_mel --> generator
    mel_files --> generator
    
    checkpoint --> |"load_state_dict()"| generator
    config --> generator
    generator --> output
```

Sources: [inference.py:37-62](), [inference_e2e.py:34-57]()

## Directory Structure Usage

The codebase expects certain directories to be created and used during training and inference:

| Directory | Purpose |
|-----------|---------|
| `cp_hifigan/` | Default location for saved checkpoints and configuration copies |
| `test_files/` | Directory where WAV files for inference should be placed |
| `generated_files/` | Output directory for WAV-to-WAV inference results |
| `test_mel_files/` | Directory where mel-spectrogram files for inference should be placed |
| `generated_files_from_mel/` | Output directory for mel-to-WAV inference results |
| `ft_dataset/` | Directory for mel-spectrograms used during fine-tuning |

Sources: [README.md:38-39](), [README.md:81-87](), [README.md:91-99](), [README.md:64-77]()

## Configuration System

HiFi-GAN uses JSON configuration files to define model and training parameters. Three configuration variants are provided:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        config_v1["config_v1.json"]
        config_v2["config_v2.json"]
        config_v3["config_v3.json"]
    end
    
    subgraph "Training Parameters"
        batch_size["batch_size"]
        learning_rate["learning_rate"]
        adam_b1["adam_b1"]
        adam_b2["adam_b2"]
        lr_decay["lr_decay"]
        seed["seed"]
    end
    
    subgraph "Audio Parameters"
        sampling_rate["sampling_rate"]
        n_fft["n_fft"]
        num_mels["num_mels"]
        hop_size["hop_size"]
        win_size["win_size"]
        fmin["fmin"]
        fmax["fmax"]
    end
    
    subgraph "Model Architecture"
        upsample_rates["upsample_rates"]
        upsample_kernel_sizes["upsample_kernel_sizes"]
        resblock["resblock"]
        resblock_kernel_sizes["resblock_kernel_sizes"]
        resblock_dilation_sizes["resblock_dilation_sizes"]
    end
    
    config_v1 --> Training_Parameters
    config_v1 --> Audio_Parameters
    config_v1 --> Model_Architecture
    
    config_v2 --> Training_Parameters
    config_v2 --> Audio_Parameters
    config_v2 --> Model_Architecture
    
    config_v3 --> Training_Parameters
    config_v3 --> Audio_Parameters
    config_v3 --> Model_Architecture
```

Sources: [train.py:248-253](), [README.md:35-37]()

The configuration file is loaded at the start of both training and inference processes and controls all aspects of model behavior. Configuration parameters are accessed throughout the codebase using the `AttrDict` class from `env.py`.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the HiFi-GAN architecture, explaining its core components and their interactions. HiFi-GAN is a Generative Adversarial Network designed for high-fidelity speech synthesis, capable of efficiently generating raw waveforms from mel-spectrograms. For detailed information about specific components, see [Generator Models](#2.1) and [Discriminator Models](#2.2). For information about the training process and loss functions, see [Loss Functions](#2.3) and [Training Process](#4).

## High-Level Architecture

HiFi-GAN follows a generative adversarial network (GAN) architecture with specialized components for audio generation. The system consists of three main components:

1. **Generator** - Transforms mel-spectrograms into raw audio waveforms
2. **Multi-Period Discriminator (MPD)** - Evaluates audio quality by analyzing different periodic patterns
3. **Multi-Scale Discriminator (MSD)** - Evaluates audio quality at multiple scales

The system operates in an adversarial manner, with the generator attempting to create audio indistinguishable from real audio, while the discriminators try to differentiate between real and generated audio.

```mermaid
flowchart TD
    subgraph "HiFi-GAN Architecture"
        mel["Mel-Spectrogram"] --> generator["Generator (V1/V2/V3)"]
        generator --> audio["Generated Audio"]
        
        audio --> mpd["Multi-Period Discriminator"]
        real["Real Audio"] --> mpd
        
        audio --> msd["Multi-Scale Discriminator"]
        real --> msd
        
        mpd --> loss["Loss Functions"]
        msd --> loss
        loss --> generator
    end
```

Sources: [README.md:9-20](), [train.py:32-35]()

## Generator Architecture

The generator is the core component responsible for transforming mel-spectrograms into audio waveforms. HiFi-GAN offers three generator variants (V1, V2, V3) with different architectures and efficiency/quality trade-offs.

Each generator follows a similar pattern:
1. Initial convolutional layer to process the mel-spectrogram input
2. Multiple upsampling layers to increase temporal resolution
3. Multiple residual blocks (MRF - Multi-Receptive Field Fusion) to capture various receptive field sizes
4. Final convolutional layer to produce the waveform

### Generator Variants and Configurations

HiFi-GAN offers three generator configurations with different parameter counts and computational requirements:

```mermaid
flowchart LR
    subgraph "Generator Variants"
        v1["Generator V1
        (Highest Quality)"]
        v2["Generator V2
        (Medium)"]
        v3["Generator V3
        (Lightweight)"]
    end
    
    config["Configuration Files
    (config_v1.json, config_v2.json, config_v3.json)"] --> v1
    config --> v2
    config --> v3
```

Sources: [README.md:37-38](), [train.py:32]()

### Generator Data Flow

```mermaid
flowchart LR
    subgraph "Generator Architecture"
        input["Mel-Spectrogram
        Input"] --> conv1["Initial Conv"]
        conv1 --> up["Upsampling Layers"]
        up --> mrf["Multi-Receptive Field
        Fusion Modules"]
        mrf --> out["Output Conv"]
        out --> wave["Audio Waveform"]
    end
```

Sources: [train.py:122-124]()

## Discriminator Architectures

HiFi-GAN employs two complementary discriminator architectures to provide comprehensive feedback to the generator.

### Multi-Period Discriminator (MPD)

The Multi-Period Discriminator analyzes audio using multiple periods to capture different periodic patterns present in speech signals. This design is motivated by the fact that speech audio consists of sinusoidal signals with various periods.

```mermaid
flowchart TD
    subgraph "Multi-Period Discriminator (MPD)"
        audio["Audio Input"] --> p1["Period 
        Subgroup 1"]
        audio --> p2["Period 
        Subgroup 2"]
        audio --> p3["Period 
        Subgroup 3"]
        audio --> p4["Period 
        Subgroup N"]
        
        p1 --> d1["Discriminator 1"]
        p2 --> d2["Discriminator 2"]
        p3 --> d3["Discriminator 3"]
        p4 --> d4["Discriminator N"]
        
        d1 --> out["Outputs &
        Feature Maps"]
        d2 --> out
        d3 --> out
        d4 --> out
    end
```

Sources: [train.py:129-130](), [README.md:14-15]()

### Multi-Scale Discriminator (MSD)

The Multi-Scale Discriminator evaluates audio at different resolutions by operating on different downsampled versions of the input. This allows it to capture both fine-grained and coarse structures in the audio.

```mermaid
flowchart TD
    subgraph "Multi-Scale Discriminator (MSD)"
        audio["Audio Input"] --> s1["Original Scale"]
        audio --> s2["Downsampled x2"]
        audio --> s3["Downsampled x4"]
        
        s1 --> d1["Discriminator 1"]
        s2 --> d2["Discriminator 2"]
        s3 --> d3["Discriminator 3"]
        
        d1 --> out["Outputs &
        Feature Maps"]
        d2 --> out
        d3 --> out
    end
```

Sources: [train.py:133-134]()

## Training Data Flow

The following diagram illustrates how data flows through the system during training:

```mermaid
flowchart LR
    subgraph "Training Data Flow"
        mel["Mel-Spectrogram"] --> gen["Generator"]
        gen --> y_g_hat["Generated Audio"]
        y_g_hat --> y_g_hat_mel["Generated Mel-Spectrogram"]
        
        y_g_hat --> mpd["Multi-Period Discriminator"]
        real["Real Audio"] --> mpd
        
        y_g_hat --> msd["Multi-Scale Discriminator"]
        real --> msd
        
        y_g_hat_mel --> mel_loss["Mel-Spectrogram Loss"]
        real_mel["Real Mel-Spectrogram"] --> mel_loss
        
        mpd --> disc_loss_f["MPD Loss"]
        msd --> disc_loss_s["MSD Loss"]
        
        mpd --> fm_loss_f["MPD Feature Matching Loss"]
        msd --> fm_loss_s["MSD Feature Matching Loss"]
        
        mel_loss --> gen_loss["Generator Loss"]
        fm_loss_f --> gen_loss
        fm_loss_s --> gen_loss
        disc_loss_f --> gen_loss
        disc_loss_s --> gen_loss
    end
```

Sources: [train.py:114-156]()

## Code to Architecture Mapping

The following diagram maps the key architectural components to their corresponding code entities:

```mermaid
classDiagram
    class Generator {
        +forward(x)
    }
    
    class MultiPeriodDiscriminator {
        +forward(y, y_hat)
    }
    
    class MultiScaleDiscriminator {
        +forward(y, y_hat)
    }
    
    class TrainingPipeline {
        +MelDataset
        +feature_loss()
        +generator_loss()
        +discriminator_loss()
    }
    
    Generator --> TrainingPipeline : used in
    MultiPeriodDiscriminator --> TrainingPipeline : used in
    MultiScaleDiscriminator --> TrainingPipeline : used in
```

Sources: [train.py:32-35](), [train.py:17-18]()

## Configuration System

HiFi-GAN provides three configuration files (`config_v1.json`, `config_v2.json`, and `config_v3.json`) that define the architecture and training parameters for each model variant. These configuration files contain settings for:

- Upsampling rates and kernel sizes
- Residual block configurations
- Mel-spectrogram parameters (FFT size, number of mel bands, etc.)
- Training parameters (batch size, learning rate, etc.)

The configuration is loaded and used to instantiate the appropriate generator model during training.

```mermaid
flowchart LR
    subgraph "Configuration System"
        config_json["config_v1/v2/v3.json"] --> parser["JSON Parser"]
        parser --> config["Configuration Object"]
        config --> generator["Generator Instantiation"]
    end
```

Sources: [train.py:248-252](), [README.md:35-38]()

## Interaction Between Components During Training

The following table summarizes the key interactions between components during training:

| Step | Process | Code Reference |
|------|---------|----------------|
| 1 | Load mel-spectrogram input | [train.py:116-120]() |
| 2 | Generate audio waveform with Generator | [train.py:122]() |
| 3 | Convert generated audio to mel-spectrogram | [train.py:123-124]() |
| 4 | Process with Multi-Period Discriminator | [train.py:129-130]() |
| 5 | Process with Multi-Scale Discriminator | [train.py:133-134]() |
| 6 | Calculate discriminator losses | [train.py:136-139]() |
| 7 | Calculate mel-spectrogram loss | [train.py:145]() |
| 8 | Calculate feature matching losses | [train.py:149-150]() |
| 9 | Calculate generator adversarial losses | [train.py:151-152]() |
| 10 | Update Generator | [train.py:153-156]() |

Sources: [train.py:114-156]()

## Model Instantiation

During initialization, the Generator and Discriminator models are created and optionally loaded from checkpoints:

```mermaid
flowchart TD
    subgraph "Model Instantiation"
        config["Configuration Loading"] --> gen_init["Generator Initialization"]
        config --> mpd_init["MPD Initialization"]
        config --> msd_init["MSD Initialization"]
        
        checkpoint["Checkpoint Loading (Optional)"] --> gen_load["Load Generator Weights"]
        checkpoint --> mpd_load["Load MPD Weights"]
        checkpoint --> msd_load["Load MSD Weights"]
        
        gen_init --> train["Training Loop"]
        mpd_init --> train
        msd_init --> train
        gen_load --> train
        mpd_load --> train
        msd_load --> train
    end
```

Sources: [train.py:32-56]()

This architecture ensures efficient training and high-quality audio synthesis across various use cases, from high-fidelity studio applications to lightweight on-device implementations.

---

# Page: Generator Models

# Generator Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config_v1.json](config_v1.json)
- [config_v2.json](config_v2.json)
- [config_v3.json](config_v3.json)

</details>



## Purpose and Scope

This document details the different generator architectures (V1, V2, V3) in HiFi-GAN and their implementations. It covers the structure, components, and configurations of each generator model responsible for transforming mel-spectrograms into high-fidelity audio waveforms. For information about the discriminator models that work alongside these generators, see [Discriminator Models](#2.2).

## Overview of HiFi-GAN Generators

HiFi-GAN provides three generator model variants (V1, V2, V3) that offer different trade-offs between audio quality, inference speed, and model size. All generators share a common architectural approach but differ in key parameters that affect their capacity and efficiency.

```mermaid
flowchart TD
    subgraph "Generator Architecture"
        input["Input: Mel-Spectrogram"] --> conv["Initial Conv (1x1)"]
        conv --> upsampling["Upsampling Blocks"]
        upsampling --> resblocks["ResBlock Stacks"]
        resblocks --> output["Output: Audio Waveform"]
    end
```

Sources: config_v1.json, config_v2.json, config_v3.json

## Core Components of Generator Models

### Upsampling Blocks

All generator versions use transposed convolution layers for upsampling the input mel-spectrogram to the audio sample rate. The upsampling is performed in multiple stages with different rates and kernel sizes.

| Generator | Upsampling Rates | Kernel Sizes | Initial Channels |
|-----------|-----------------|---------------|------------------|
| V1        | [8,8,2,2]       | [16,16,4,4]   | 512              |
| V2        | [8,8,2,2]       | [16,16,4,4]   | 128              |
| V3        | [8,8,4]         | [16,16,8]     | 256              |

Sources: config_v1.json, config_v2.json, config_v3.json

### Residual Blocks (ResBlocks)

HiFi-GAN uses two types of residual blocks designated as "1" and "2". These blocks contain dilated convolutions that expand the receptive field, allowing the model to capture both short and long-range dependencies in the audio signal.

```mermaid
flowchart TD
    subgraph "ResBlock Type 1"
        input1["Input"] --> split1["Split"]
        split1 --> path1_1["Conv Path 1"]
        split1 --> path1_2["Conv Path 2"]
        split1 --> path1_3["Conv Path 3"]
        path1_1 & path1_2 & path1_3 --> concat1["Concatenate"]
        concat1 --> output1["Output"]
    end

    subgraph "ResBlock Type 2"
        input2["Input"] --> split2["Split"]
        split2 --> path2_1["Conv Path 1 (Dilation=1,2)"]
        split2 --> path2_2["Conv Path 2 (Dilation=2,6)"]
        split2 --> path2_3["Conv Path 3 (Dilation=3,12)"]
        path2_1 & path2_2 & path2_3 --> concat2["Concatenate"]
        concat2 --> output2["Output"]
    end
```

Sources: config_v1.json, config_v2.json, config_v3.json

## Generator Versions

### V1 Generator

The V1 generator is the largest model with the highest capacity, designed for maximum audio quality.

**Key characteristics:**
- ResBlock Type: 1
- Initial Channels: 512
- Upsampling: 4 layers with rates [8,8,2,2]
- Kernel Sizes: 3, 7, 11
- Dilation Patterns: [1,3,5] for each kernel size

```mermaid
flowchart TD
    mel["Mel-Spectrogram (80×T)"] --> conv["Conv1D (1×1)"]
    conv --> up1["Upsample 1 (×8)"]
    up1 --> up2["Upsample 2 (×8)"]
    up2 --> up3["Upsample 3 (×2)"]
    up3 --> up4["Upsample 4 (×2)"]
    up4 --> resblocks["ResBlock Stack (K=3,7,11)"]
    resblocks --> out["Output Conv"]
    out --> audio["Audio Waveform"]

    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    class mel,audio process;
```

Sources: config_v1.json

### V2 Generator

The V2 generator offers a balanced approach with reduced model size while maintaining good audio quality.

**Key characteristics:**
- ResBlock Type: 1
- Initial Channels: 128 (4× smaller than V1)
- Upsampling: 4 layers with rates [8,8,2,2]
- Kernel Sizes: 3, 7, 11
- Dilation Patterns: [1,3,5] for each kernel size

```mermaid
flowchart TD
    mel["Mel-Spectrogram (80×T)"] --> conv["Conv1D (1×1)"]
    conv --> up1["Upsample 1 (×8)"]
    up1 --> up2["Upsample 2 (×8)"]
    up2 --> up3["Upsample 3 (×2)"]
    up3 --> up4["Upsample 4 (×2)"]
    up4 --> resblocks["ResBlock Stack (K=3,7,11)"]
    resblocks --> out["Output Conv"]
    out --> audio["Audio Waveform"]

    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    class mel,audio process;
```

Sources: config_v2.json

### V3 Generator

The V3 generator is optimized for efficiency, using a different ResBlock type and fewer upsampling layers.

**Key characteristics:**
- ResBlock Type: 2
- Initial Channels: 256
- Upsampling: 3 layers with rates [8,8,4]
- Kernel Sizes: 3, 5, 7 (smaller than V1/V2)
- Dilation Patterns: [[1,2], [2,6], [3,12]] (different pattern from V1/V2)

```mermaid
flowchart TD
    mel["Mel-Spectrogram (80×T)"] --> conv["Conv1D (1×1)"]
    conv --> up1["Upsample 1 (×8)"]
    up1 --> up2["Upsample 2 (×8)"]
    up2 --> up3["Upsample 3 (×4)"]
    up3 --> resblocks["ResBlock Stack (K=3,5,7)"]
    resblocks --> out["Output Conv"]
    out --> audio["Audio Waveform"]

    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    class mel,audio process;
```

Sources: config_v3.json

## Generator Configuration Parameters

The generator models are configured through JSON files that specify hyperparameters and architectural choices. The key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| resblock | Type of residual block (1 or 2) |
| upsample_rates | List of upsampling rates for each layer |
| upsample_kernel_sizes | Kernel sizes for each upsampling layer |
| upsample_initial_channel | Number of channels after initial convolution |
| resblock_kernel_sizes | Kernel sizes for each residual block |
| resblock_dilation_sizes | Dilation rates for convolutions in each residual block |

Sources: config_v1.json, config_v2.json, config_v3.json

## Model Size and Performance Comparison

The three generator variants offer different trade-offs between model size, inference speed, and audio quality:

| Generator | Model Size | Inference Speed | Audio Quality | Suitable Use Cases |
|-----------|------------|----------------|---------------|-------------------|
| V1 | Largest | Slowest | Highest | High-quality audio synthesis where computational resources are not limited |
| V2 | Smallest | Fastest | Good | Applications requiring fast synthesis with limited computational resources |
| V3 | Medium | Medium | Very Good | Balanced option for most applications |

According to the README, a small footprint version (V2/V3) can generate samples 13.4 times faster than real-time on CPU while maintaining comparable quality to autoregressive models.

Sources: README.md

## Detailed Architecture Diagram

The following diagram shows the detailed architecture of a HiFi-GAN generator, including the data flow and component relationships:

```mermaid
flowchart TB
    subgraph "Generator Architecture"
        input["Input: Mel-Spectrogram (80×T)"] --> init["Initial Conv1D (1×1)"]
        
        subgraph "Upsampling Section"
            init --> up["Multiple Transposed Conv Layers"]
        end
        
        subgraph "ResBlock Stack"
            up --> res["Multiple Parallel ResBlocks"]
            
            subgraph "ResBlock 1 (k=3)"
                res --> r1_1["Dilated Conv (d=1)"]
                res --> r1_3["Dilated Conv (d=3)"]
                res --> r1_5["Dilated Conv (d=5)"]
                r1_1 & r1_3 & r1_5 --> r1_out["Concat + LeakyReLU"]
            end
            
            subgraph "ResBlock 2 (k=7)"
                r1_out --> r2_1["Dilated Conv (d=1)"]
                r1_out --> r2_3["Dilated Conv (d=3)"]
                r1_out --> r2_5["Dilated Conv (d=5)"]
                r2_1 & r2_3 & r2_5 --> r2_out["Concat + LeakyReLU"]
            end
            
            subgraph "ResBlock 3 (k=11)"
                r2_out --> r3_1["Dilated Conv (d=1)"]
                r2_out --> r3_3["Dilated Conv (d=3)"]
                r2_out --> r3_5["Dilated Conv (d=5)"]
                r3_1 & r3_3 & r3_5 --> r3_out["Concat + LeakyReLU"]
            end
        end
        
        r3_out --> output_conv["Output Conv1D (1×1)"]
        output_conv --> tanh["Tanh Activation"]
        tanh --> output["Output: Audio Waveform"]
    end
```

Sources: config_v1.json, config_v2.json, config_v3.json

## Training Process Overview

Generators are trained using a combination of adversarial, feature matching, and mel-spectrogram reconstruction losses. The training command is as follows:

```
python train.py --config config_v1.json
```

To train V2 or V3 Generator, replace `config_v1.json` with `config_v2.json` or `config_v3.json`.

Sources: README.md

## Pre-trained Models

HiFi-GAN provides pre-trained generator models for each version (V1, V2, V3), trained on different datasets:

1. LJSpeech dataset models (LJ_V1, LJ_V2, LJ_V3)
2. Fine-tuned models with Tacotron2 (LJ_FT_T2_V1, LJ_FT_T2_V2, LJ_FT_T2_V3)
3. VCTK dataset models (VCTK_V1, VCTK_V2, VCTK_V3)
4. Universal model (UNIVERSAL_V1)

Sources: README.md

## Conclusion

The HiFi-GAN generator models offer flexible options for high-fidelity speech synthesis with various trade-offs between quality and efficiency. The V1 model provides the highest quality, while V2 and V3 are optimized for faster inference and smaller model size. The modular architecture based on upsampling layers and residual blocks with dilated convolutions enables effective learning of both fine-grained and long-range dependencies in audio signals.

---

# Page: Discriminator Models

# Discriminator Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

This document details the discriminator models used in the HiFi-GAN system - the Multi-Period Discriminator (MPD) and Multi-Scale Discriminator (MSD). It covers their architectures and roles in training the generator to produce high-fidelity audio from mel-spectrograms. For information about the generator architectures, see [Generator Models](#2.1) and for loss function implementation details, see [Loss Functions](#2.3).

## Overview

In the GAN architecture of HiFi-GAN, discriminators evaluate the quality of synthesized audio by distinguishing between real and generated audio samples. HiFi-GAN employs two complementary discriminator architectures designed to capture different aspects of audio quality:

1. **Multi-Period Discriminator (MPD)** - Analyzes the audio using multiple periodic patterns
2. **Multi-Scale Discriminator (MSD)** - Evaluates the audio at different resolution scales

These discriminators work in tandem to provide comprehensive feedback to the generator, covering both time-domain (MPD) and frequency-domain (MSD) characteristics of the generated audio.

Sources: [train.py:33-34]()

## Multi-Period Discriminator (MPD)

The Multi-Period Discriminator is designed to analyze periodic patterns in audio signals. Since speech contains various periodic structures at different time scales, the MPD helps ensure that the generator correctly reproduces these patterns.

### Architecture

```mermaid
flowchart TD
    subgraph "Multi-Period Discriminator"
        audio["Input Audio Waveform"]
        audio --> p2["Period-2 Sub-discriminator"]
        audio --> p3["Period-3 Sub-discriminator"]
        audio --> p5["Period-5 Sub-discriminator"]
        audio --> p7["Period-7 Sub-discriminator"]
        audio --> p11["Period-11 Sub-discriminator"]
        
        p2 --> f2["Feature Maps"]
        p3 --> f3["Feature Maps"]
        p5 --> f5["Feature Maps"]
        p7 --> f7["Feature Maps"]
        p11 --> f11["Feature Maps"]
        
        f2 --> out2["Discrimination Result"]
        f3 --> out3["Discrimination Result"]
        f5 --> out5["Discrimination Result"]
        f7 --> out7["Discrimination Result"]
        f11 --> out11["Discrimination Result"]
    end
```

The MPD consists of multiple sub-discriminators, each operating on a different period of the waveform. The period-based approach works as follows:

1. Each sub-discriminator reshapes the 1D audio waveform into a 2D pattern based on its specific period
2. The 2D representation is processed through a series of 2D convolutional layers
3. Each sub-discriminator outputs both a discrimination result and intermediate feature maps
4. The discrimination results are used for adversarial loss, while the feature maps are used for feature matching loss

This multi-period approach allows the discriminator to capture both fine-grained and coarse structures in the audio, focusing on periodic patterns that are common in speech signals.

Sources: [train.py:129-130]()

## Multi-Scale Discriminator (MSD)

The Multi-Scale Discriminator evaluates audio signals at different resolution scales, allowing it to focus on both global and local patterns in the audio.

### Architecture

```mermaid
flowchart TD
    subgraph "Multi-Scale Discriminator"
        audio["Input Audio Waveform"]
        audio --> scale1["Original Scale"]
        audio --> ds1["Downsample x2"]
        ds1 --> scale2["Scale 2"]
        audio --> ds2["Downsample x4"]
        ds2 --> scale3["Scale 3"]
        
        scale1 --> conv1["Convolutional Layers"]
        scale2 --> conv2["Convolutional Layers"]
        scale3 --> conv3["Convolutional Layers"]
        
        conv1 --> f1["Feature Maps"]
        conv2 --> f2["Feature Maps"]
        conv3 --> f3["Feature Maps"]
        
        f1 --> out1["Discrimination Result"]
        f2 --> out2["Discrimination Result"]
        f3 --> out3["Discrimination Result"]
    end
```

The MSD architecture:

1. Takes the raw audio waveform as input
2. Creates three different versions of the input at different scales:
   - Original scale (for capturing fine details)
   - Downsampled by factor of 2 (for medium-scale patterns)
   - Downsampled by factor of 4 (for large-scale patterns)
3. Each scale version is processed by a sub-discriminator with identical architecture
4. Each sub-discriminator outputs a discrimination result and feature maps
5. These outputs are used for adversarial and feature matching losses

This multi-scale approach ensures the generator produces audio that sounds natural at all levels of detail.

Sources: [train.py:133-134]()

## Combined Discriminator Workflow

The following diagram illustrates how both discriminator models work together in the HiFi-GAN training process:

```mermaid
flowchart LR
    mel["Mel-Spectrogram"] --> gen["Generator"]
    gen --> synth["Synthesized Audio"]
    
    subgraph "Discriminator Processing"
        real["Real Audio"]
        
        synth --> mpd["MultiPeriodDiscriminator"]
        real --> mpd
        
        synth --> msd["MultiScaleDiscriminator"]
        real --> msd
        
        mpd --> d_mpd["MPD Real/Fake Outputs"]
        mpd --> f_mpd["MPD Feature Maps"]
        
        msd --> d_msd["MSD Real/Fake Outputs"]
        msd --> f_msd["MSD Feature Maps"]
    end
    
    subgraph "Loss Calculation"
        d_mpd --> disc_loss_f["Discriminator Loss MPD"]
        d_msd --> disc_loss_s["Discriminator Loss MSD"]
        
        disc_loss_f --> total_disc["Total Discriminator Loss"]
        disc_loss_s --> total_disc
        
        f_mpd --> feat_loss_f["Feature Matching Loss MPD"]
        f_msd --> feat_loss_s["Feature Matching Loss MSD"]
        
        d_mpd --> gen_loss_f["Generator Adversarial Loss MPD"]
        d_msd --> gen_loss_s["Generator Adversarial Loss MSD"]
        
        gen_loss_f --> gen_adv["Total Generator Adversarial Loss"]
        gen_loss_s --> gen_adv
        
        feat_loss_f --> fm_loss["Total Feature Matching Loss"]
        feat_loss_s --> fm_loss
    end
    
    gen_adv --> total_gen["Total Generator Loss"]
    fm_loss --> total_gen
    mel_loss["Mel-Spectrogram Loss"] --> total_gen
```

Sources: [train.py:126-154]()

## Training Integration

During the training process, both discriminator models are initialized and then used to evaluate the quality of the generator's output. The relevant code sections from the training loop illustrate this integration:

1. **Discriminator Update**:
   ```python
   # MPD
   y_df_hat_r, y_df_hat_g, _, _ = mpd(y, y_g_hat.detach())
   loss_disc_f, losses_disc_f_r, losses_disc_f_g = discriminator_loss(y_df_hat_r, y_df_hat_g)

   # MSD
   y_ds_hat_r, y_ds_hat_g, _, _ = msd(y, y_g_hat.detach())
   loss_disc_s, losses_disc_s_r, losses_disc_s_g = discriminator_loss(y_ds_hat_r, y_ds_hat_g)

   loss_disc_all = loss_disc_s + loss_disc_f
   ```

2. **Generator Update (using discriminator feedback)**:
   ```python
   y_df_hat_r, y_df_hat_g, fmap_f_r, fmap_f_g = mpd(y, y_g_hat)
   y_ds_hat_r, y_ds_hat_g, fmap_s_r, fmap_s_g = msd(y, y_g_hat)
   loss_fm_f = feature_loss(fmap_f_r, fmap_f_g)
   loss_fm_s = feature_loss(fmap_s_r, fmap_s_g)
   loss_gen_f, losses_gen_f = generator_loss(y_df_hat_g)
   loss_gen_s, losses_gen_s = generator_loss(y_ds_hat_g)
   ```

Sources: [train.py:126-153]()

## Implementation Notes

The discriminator initialization in the training process occurs with:

```python
mpd = MultiPeriodDiscriminator().to(device)
msd = MultiScaleDiscriminator().to(device)
```

Key points about the discriminator implementations:

1. Both discriminators return four values when called:
   - Predictions on real audio
   - Predictions on generated audio
   - Feature maps from real audio
   - Feature maps from generated audio

2. The outputs from both discriminators contribute to:
   - Discriminator loss (to improve discrimination ability)
   - Generator adversarial loss (to improve generator quality)
   - Feature matching loss (to help generator match real audio characteristics)

3. During distributed training, the discriminators can be wrapped with DistributedDataParallel for multi-GPU processing:
   ```python
   mpd = DistributedDataParallel(mpd, device_ids=[rank]).to(device)
   msd = DistributedDataParallel(msd, device_ids=[rank]).to(device)
   ```

Sources: [train.py:33-34](), [train.py:59-61](), [train.py:147-153]()

## Checkpoint Management

Both discriminator models are saved during checkpointing to allow training to resume from the same state:

```python
checkpoint_path = "{}/do_{:08d}".format(a.checkpoint_path, steps)
save_checkpoint(checkpoint_path, 
                {'mpd': (mpd.module if h.num_gpus > 1
                                     else mpd).state_dict(),
                 'msd': (msd.module if h.num_gpus > 1
                                     else msd).state_dict(),
                 'optim_g': optim_g.state_dict(), 
                 'optim_d': optim_d.state_dict(), 
                 'steps': steps,
                 'epoch': epoch})
```

The checkpoint includes the state dictionaries of both MPD and MSD, along with optimizer states and training progress information.

Sources: [train.py:173-179]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [validation_loss.png](validation_loss.png)

</details>



This document details the loss functions used in HiFi-GAN, explaining their purpose, implementation, and how they interact during training. These loss functions collectively enable the generator to produce high-fidelity audio that is perceptually similar to real speech samples. For information about the generator and discriminator model architectures that these loss functions evaluate, see [Generator Models](#2.1) and [Discriminator Models](#2.2).

## Loss Functions Overview

HiFi-GAN employs multiple loss functions to train its generator and discriminator networks in an adversarial setting. The loss functions serve three main purposes:

1. **Spectral Reconstruction**: Ensuring the generated audio's spectral characteristics match the target
2. **Adversarial Training**: Enabling the generator to produce audio that fools the discriminators
3. **Feature Matching**: Aligning the perceptual features of generated audio with real audio

```mermaid
flowchart TD
    subgraph "Loss Components"
        direction TB
        mel["Mel-Spectrogram Loss"]
        fm["Feature Matching Loss"]
        adv["Adversarial Loss"]
    end

    subgraph "Combined Losses"
        direction TB
        gLoss["Generator Loss"]
        dLoss["Discriminator Loss"]
    end

    subgraph "Network Components"
        direction TB
        generator["Generator"]
        mpd["Multi-Period Discriminator"]
        msd["Multi-Scale Discriminator"]
    end

    mel --> gLoss
    fm --> gLoss
    adv --> gLoss
    adv --> dLoss
    
    gLoss --> generator
    dLoss --> mpd
    dLoss --> msd
```

Sources: [train.py:136-154]()

## Discriminator Loss Functions

The discriminator loss trains both the Multi-Period Discriminator (MPD) and Multi-Scale Discriminator (MSD) to differentiate between real and generated audio samples.

### Adversarial Loss for Discriminators

The discriminator loss follows a standard GAN objective, where discriminators aim to assign high scores to real audio and low scores to generated audio:

```mermaid
flowchart LR
    subgraph "Inputs"
        real["Real Audio (y)"]
        synth["Generated Audio (y_g_hat)"]
    end

    subgraph "Discriminators"
        mpd["Multi-Period Discriminator"]
        msd["Multi-Scale Discriminator"]
    end

    subgraph "MPD Outputs"
        mpd_real["y_df_hat_r: Scores for Real Audio"]
        mpd_gen["y_df_hat_g: Scores for Generated Audio"]
    end

    subgraph "MSD Outputs"
        msd_real["y_ds_hat_r: Scores for Real Audio"]
        msd_gen["y_ds_hat_g: Scores for Generated Audio"]
    end

    subgraph "Loss Calculation"
        disc_f["loss_disc_f = discriminator_loss(y_df_hat_r, y_df_hat_g)"]
        disc_s["loss_disc_s = discriminator_loss(y_ds_hat_r, y_ds_hat_g)"]
        disc_all["loss_disc_all = loss_disc_s + loss_disc_f"]
    end

    real --> mpd
    synth --> mpd
    real --> msd
    synth --> msd

    mpd --> mpd_real
    mpd --> mpd_gen
    msd --> msd_real
    msd --> msd_gen

    mpd_real --> disc_f
    mpd_gen --> disc_f
    msd_real --> disc_s
    msd_gen --> disc_s

    disc_f --> disc_all
    disc_s --> disc_all
```

The discriminator loss is calculated for both MPD and MSD, and then combined into a total discriminator loss which is used to update the discriminator weights.

Sources: [train.py:126-139]()

## Generator Loss Functions

The generator is trained using a combination of three different loss components:

### 1. Mel-Spectrogram Loss

The mel-spectrogram loss is an L1 (mean absolute error) loss between the mel-spectrograms of the real audio and the generated audio. This ensures spectral fidelity in the frequency domain:

```
loss_mel = F.l1_loss(y_mel, y_g_hat_mel) * 45
```

The factor of 45 increases the weight of this loss component, emphasizing the importance of spectral reconstruction.

### 2. Feature Matching Loss

The feature matching loss computes the L1 distance between the feature maps extracted by the discriminators when processing real and generated audio. This encourages the generator to produce audio with similar perceptual features to real audio:

```
loss_fm_f = feature_loss(fmap_f_r, fmap_f_g)  # Feature matching loss for MPD
loss_fm_s = feature_loss(fmap_s_r, fmap_s_g)  # Feature matching loss for MSD
```

### 3. Adversarial Loss for Generator

The adversarial loss encourages the generator to produce audio that the discriminators classify as real:

```
loss_gen_f, losses_gen_f = generator_loss(y_df_hat_g)  # Adversarial loss from MPD
loss_gen_s, losses_gen_s = generator_loss(y_ds_hat_g)  # Adversarial loss from MSD
```

### Combined Generator Loss

The total generator loss is the sum of all individual loss components:

```
loss_gen_all = loss_gen_s + loss_gen_f + loss_fm_s + loss_fm_f + loss_mel
```

Sources: [train.py:141-156]()

## Loss Function Implementation Details

HiFi-GAN implements several specialized loss functions for the adversarial training process.

```mermaid
classDiagram
    class discriminator_loss {
        +calculate(disc_real_outputs, disc_generated_outputs)
        -compute_real_loss(disc_real_outputs)
        -compute_generated_loss(disc_generated_outputs)
    }
    
    class generator_loss {
        +calculate(disc_outputs)
        -compute_loss(disc_outputs)
    }
    
    class feature_loss {
        +calculate(feat_map_real, feat_map_generated)
        -compute_L1_distances(feat_map_real, feat_map_generated)
    }
    
    class L1_mel_loss {
        +calculate(real_mel, generated_mel)
        -compute_L1_distance(real_mel, generated_mel)
        -apply_weight_factor(loss)
    }
    
    L1_mel_loss --> "Used by" Generator
    feature_loss --> "Used by" Generator
    generator_loss --> "Used by" Generator
    discriminator_loss --> "Used by" Discriminator
```

Sources: [train.py:17-18](), [train.py:145-153]()

## Loss Functions in Training Pipeline

The following diagram illustrates how loss functions are integrated into the training pipeline:

```mermaid
sequenceDiagram
    participant M as Mel-Spectrogram
    participant G as Generator
    participant A as Audio Output
    participant D as Discriminators
    participant DL as Discriminator Loss
    participant GL as Generator Loss
    
    M->>G: Input mel-spectrogram (x)
    G->>A: Generate audio (y_g_hat)
    A->>D: Generated audio
    Note over D: Discriminate real vs. generated
    
    D->>DL: Discriminator outputs
    DL->>D: Update discriminator weights
    
    A->>GL: Generated audio
    D->>GL: Discriminator features & outputs
    GL->>G: Update generator weights
    
    Note over GL: Mel-Spectrogram Loss (L1)
    Note over GL: Feature Matching Loss
    Note over GL: Adversarial Loss
```

The training process alternates between updating the discriminators and the generator:

1. The discriminators are updated first, using the discriminator loss to maximize their ability to distinguish between real and generated audio.
2. The generator is then updated using the combined generator loss to improve the quality of the generated audio.

Sources: [train.py:113-222]()

## Loss Values and Monitoring

During training, the loss values are monitored and logged to help evaluate the model's progress:

| Loss Component | Typical Range | Monitoring Frequency |
|----------------|--------------|---------------------|
| Generator Total Loss | Varies | Every `stdout_interval` steps |
| Mel-Spectrogram Error | Decreases over time | Every `stdout_interval` steps |
| Validation Mel-Spec Error | Decreases over time | Every `validation_interval` steps |

The training script also logs these values to TensorBoard, allowing for visualization of the training progress over time.

Sources: [train.py:159-217](), [validation_loss.png:1-84]()

## Loss Weight Balancing

Balancing the different loss components is crucial for successful training. In HiFi-GAN:

1. The mel-spectrogram loss is weighted by a factor of 45
2. Other loss components (feature matching and adversarial losses) are combined without additional weighting
3. The discriminator and generator losses are optimized separately

This balance ensures that the model focuses sufficiently on spectral reconstruction while also learning to generate realistic waveforms based on adversarial feedback.

Sources: [train.py:145](), [train.py:153-154]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [meldataset.py](meldataset.py)

</details>



This page details how HiFi-GAN handles audio data throughout its pipeline, from loading and preprocessing raw audio files to generating the mel-spectrograms used for training and inference. It covers the key data transformation steps, caching mechanisms, and dataset management strategies that enable efficient model training.

For information about how these processed data are used in the model architecture, see [Model Architecture](#2). For specific details about mel-spectrogram generation algorithms, see [Mel Spectrogram Generation](#3.1).

## Audio Data Flow

The following diagram illustrates the overall data processing flow in HiFi-GAN:

```mermaid
flowchart TD
    A["Raw Audio Files (.wav)"] --> B["load_wav()"]
    B --> C["Audio Normalization"]
    C --> D["Mel-Spectrogram Generation"]
    
    subgraph "Training Path"
        D --> E["MelDataset"]
        E --> F["Audio Segmentation"]
        F --> G["Data Batching"]
        G --> H["Training Loop"]
    end
    
    subgraph "Inference Path"
        D --> I["Full Audio Processing"]
        I --> J["Generator Input"]
        
        K["Pre-generated Mel-Spectrograms"] --> J
        J --> L["Audio Synthesis"]
    end
```

Sources: [meldataset.py:14-16](), [meldataset.py:49-72](), [meldataset.py:86-168]()

## Audio Loading and Normalization

The first step in the data processing pipeline is loading and normalizing the audio files:

```mermaid
flowchart LR
    A["Audio File (.wav)"] --> B["load_wav()"]
    B --> |"data, sampling_rate"| C["Normalization"]
    C --> |"audio / MAX_WAV_VALUE"| D["Base Normalization"]
    D --> |"Optional"| E["Additional Normalization"]
    E --> |"normalize(audio) * 0.95"| F["Normalized Audio"]
    D --> |"Fine-tuning mode"| F
```

Sources: [meldataset.py:14-16](), [meldataset.py:114-121]()

Audio loading and normalization involves:

1. Reading the WAV file using SciPy's `read` function, which returns the data and sampling rate
2. Dividing by `MAX_WAV_VALUE` (32768.0) to normalize to [-1, 1] range
3. During regular training (not fine-tuning), applying additional normalization with a 0.95 scaling factor
4. Converting to a PyTorch tensor for subsequent processing
5. Verifying the sampling rate matches the expected value (typically 22050 Hz)

## Mel-Spectrogram Generation

Mel-spectrograms provide a frequency representation of audio that approximates human auditory perception. The conversion process involves:

```mermaid
flowchart TD
    A["Normalized Audio"] --> B["Pad Audio Signal"]
    B --> C["Apply Hann Window"]
    C --> D["Short-Time Fourier Transform (STFT)"]
    D --> E["Calculate Magnitude Spectrum"]
    E --> F["Apply Mel Filterbank"]
    F --> G["Dynamic Range Compression"]
    G --> H["Normalized Mel-Spectrogram"]
```

Sources: [meldataset.py:49-72]()

The key parameters controlling mel-spectrogram generation are:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| n_fft | FFT size | 1024 |
| num_mels | Number of mel bands | 80 |
| sampling_rate | Audio sampling rate | 22050 Hz |
| hop_size | Hop length between frames | 256 |
| win_size | Window size for STFT | 1024 |
| fmin | Minimum frequency | 0 Hz |
| fmax | Maximum frequency | 8000 Hz |

The dynamic range compression applies a logarithmic scaling to the mel-spectrogram magnitudes, which helps emphasize quieter parts of the audio signal:

```python
def dynamic_range_compression(x, C=1, clip_val=1e-5):
    return np.log(np.clip(x, a_min=clip_val, a_max=None) * C)
```

Sources: [meldataset.py:19-21]()

## Dataset Management

The `MelDataset` class is responsible for loading, processing, and delivering audio samples during training:

```mermaid
classDiagram
    class "MelDataset" {
        +audio_files: list
        +segment_size: int
        +sampling_rate: int
        +n_fft: int
        +num_mels: int
        +hop_size: int
        +win_size: int
        +fmin/fmax: float
        +cached_wav: array
        +n_cache_reuse: int
        +fine_tuning: bool
        +__getitem__(index)
        +__len__()
    }
```

Sources: [meldataset.py:86-168]()

The `MelDataset` integrates several key functionalities:

1. **Audio file management**: Maintains a list of audio files and can optionally shuffle them
2. **Audio caching**: Implements a caching mechanism to reduce disk I/O by reusing loaded audio files
3. **Segmentation**: Handles fixed-size segmentation of audio for consistent batch dimensions
4. **Mel-spectrogram generation**: Creates mel-spectrograms either on-the-fly or loads pre-computed ones
5. **Fine-tuning support**: Special mode for working with pre-generated mel-spectrograms

## Audio Segmentation Strategy

For training, HiFi-GAN segments audio files to create fixed-size inputs, which is crucial for efficient batching:

```mermaid
flowchart TD
    A["Audio File"] --> B{"Is audio length >= segment_size?"}
    B -->|"Yes"| C["Select Random Segment"]
    B -->|"No"| D["Pad to segment_size"]
    C --> E["Fixed-size Audio Segment"]
    D --> E
    E --> F["Generate Mel-Spectrogram"]
```

Sources: [meldataset.py:131-138](), [meldataset.py:153-159]()

The segmentation process works differently depending on audio length:
- For long audio files: A random segment of length `segment_size` is extracted
- For short audio files: The audio is padded with zeros to reach `segment_size`

During fine-tuning, segmentation is applied to both pre-computed mel-spectrograms and corresponding audio to maintain alignment.

## Caching Mechanism

To improve efficiency, HiFi-GAN implements a smart caching strategy:

```mermaid
flowchart TD
    A["Request Sample Index"] --> B{"_cache_ref_count == 0?"}
    B -->|"Yes"| C["Load Audio File"]
    B -->|"No"| D["Use cached_wav"]
    C --> E["Store in cached_wav"]
    E --> F["Reset _cache_ref_count"]
    D --> G["Decrement _cache_ref_count"]
    F --> H["Process Audio"]
    G --> H
    H --> I["Return Sample"]
```

Sources: [meldataset.py:111-125]()

This caching mechanism:
1. Keeps the most recently loaded audio file in memory
2. Tracks usage through a reference counter (`_cache_ref_count`)
3. Reloads only when the counter reaches zero
4. Can be configured via the `n_cache_reuse` parameter to control how many times a file is reused

## Fine-Tuning Mode

HiFi-GAN provides a special data processing mode for fine-tuning with pre-generated mel-spectrograms:

```mermaid
flowchart LR
    A["Audio Files (.wav)"] --> C["MelDataset"]
    B["Pre-computed Mel-Spectrograms (.npy)"] --> C
    C --> D["Training Loop"]
```

Sources: [meldataset.py:142-159]()

In fine-tuning mode:
1. Mel-spectrograms are loaded from `.npy` files instead of being generated on-the-fly
2. Audio files are still loaded for computing the mel-loss during training
3. Segmentation is applied to both mel-spectrograms and audio to maintain alignment
4. This mode is particularly useful for adapting HiFi-GAN to work with different text-to-speech frontends like Tacotron2

## Data Flow in Training and Inference

During training, each data sample consists of four elements:

1. **Mel-spectrogram**: Input to the generator
2. **Audio**: Target for the generator to synthesize
3. **Filename**: For tracking and debugging
4. **Mel-loss**: Used for calculating the mel-spectrogram loss during training

For inference, there are two distinct paths:

1. **Inference from audio**: Audio files are loaded, converted to mel-spectrograms, and then fed to the generator
2. **End-to-end inference**: Pre-generated mel-spectrograms are directly loaded and fed to the generator

Sources: [meldataset.py:161-165](), [README.md:80-99]()

---

# Page: Mel Spectrogram Generation

# Mel Spectrogram Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meldataset.py](meldataset.py)

</details>



## Introduction

This page documents the mel spectrogram generation process in HiFi-GAN, a critical preprocessing step that converts raw audio waveforms into mel-frequency spectrograms used as input for the Generator model. Mel spectrograms are time-frequency representations of audio that approximate human auditory perception by using the mel scale, which emphasizes lower frequencies similar to human hearing.

For information about how these mel spectrograms are organized and batched for training, see [Dataset Handling](#3.2).

Sources: [meldataset.py:49-72]()

## Technical Overview

The mel spectrogram generation process involves transforming raw audio waveforms through several computational stages to produce a representation suitable for the neural vocoder.

```mermaid
flowchart LR
    subgraph "Mel Spectrogram Generation Pipeline"
        A["Raw Audio Waveform"] --> B["Padding"]
        B --> C["Short-Time Fourier Transform (STFT)"]
        C --> D["Magnitude Calculation"]
        D --> E["Mel Filter Bank Application"]
        E --> F["Dynamic Range Compression"]
        F --> G["Mel Spectrogram"]
    end
```

Sources: [meldataset.py:49-72]()

## Implementation Details

The HiFi-GAN repository implements mel spectrogram generation in the `mel_spectrogram()` function in `meldataset.py`. This function handles the complete transformation pipeline from raw audio to normalized mel spectrograms.

### Key Components

#### 1. Mel Basis and Window Caching

For efficiency, the implementation caches the mel filter bank and Hann window to avoid redundant computation:

```mermaid
flowchart TD
    subgraph "Caching Mechanism"
        check["Check if mel basis exists for\ncurrent fmax and device"]
        create["Create new mel basis using\nlibrosa_mel_fn"]
        store["Store in mel_basis dictionary\nindexed by fmax and device"]
        window["Create and cache Hann window\nfor current device"]
        
        check -->|No| create --> store
        check -->|Yes| reuse["Reuse existing mel basis"]
        create --> window
    end
```

Sources: [meldataset.py:55-59]()

#### 2. Audio Preprocessing and STFT

The function preprocesses the audio and computes the Short-Time Fourier Transform:

1. Input validation to ensure audio values are within range [-1, 1]
2. Reflection padding of the audio signal
3. STFT computation using PyTorch's `torch.stft` with the cached Hann window

Sources: [meldataset.py:60-65]()

#### 3. Spectrogram Processing

After the STFT, the implementation:

1. Computes the magnitude of the complex STFT output
2. Applies the mel filter bank to convert to mel scale
3. Applies spectral normalization (logarithmic compression)

Sources: [meldataset.py:67-70]()

## Parameter Configuration

The mel spectrogram generation is controlled by several parameters that affect the resolution and characteristics of the resulting representation:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `n_fft` | FFT size (number of frequency bins) | 1024 |
| `num_mels` | Number of mel bands | 80 |
| `sampling_rate` | Audio sampling rate in Hz | 22050 |
| `hop_size` | Step size between frames (in samples) | 256 |
| `win_size` | Window size for STFT | 1024 |
| `fmin` | Minimum frequency for mel bands | 0 |
| `fmax` | Maximum frequency for mel bands | 8000 |
| `center` | Whether to center each STFT window | False |

Sources: [meldataset.py:49](), [meldataset.py:87-103]()

## Dynamic Range Compression

The implementation applies logarithmic compression to the mel spectrogram magnitudes, which is important for model training as it reduces the dynamic range of the input:

```mermaid
flowchart LR
    subgraph "Dynamic Range Compression"
        A["Mel Magnitudes"] --> B["Clamp values (min=1e-5)"]
        B --> C["Multiply by constant C"]
        C --> D["Apply natural logarithm"]
        D --> E["Compressed Mel Spectrogram"]
    end
```

Sources: [meldataset.py:19-20](), [meldataset.py:27-28](), [meldataset.py:35-37]()

## Usage in HiFi-GAN

### Training Mode

During normal training, mel spectrograms are generated on-the-fly from audio segments:

1. Audio is loaded, normalized, and segmented
2. The `mel_spectrogram()` function is called to convert the audio segment to a mel spectrogram
3. A separate mel spectrogram is also generated for loss calculation, which may use a different `fmax` value (`fmax_loss`)

```mermaid
flowchart TD
    subgraph "Mel Spectrogram in Training"
        load["Load and normalize audio"] --> segment["Segment audio to fixed length"]
        segment --> mels["Generate mel spectrogram\nfor model input"]
        segment --> loss["Generate mel spectrogram\nfor loss calculation\n(may use different fmax)"]
        mels --> train["Feed to Generator"]
        loss --> compare["Compare with\nGenerator output"]
    end
```

Sources: [meldataset.py:111-165]()

### Fine-tuning Mode

HiFi-GAN supports fine-tuning using pre-computed mel spectrograms:

1. Instead of generating mel spectrograms on-the-fly, they are loaded from disk
2. A mel spectrogram for loss calculation is still generated from the corresponding audio

This approach allows for consistent input representations when fine-tuning on outputs from other systems, such as text-to-speech models.

Sources: [meldataset.py:142-145]()

## Integration with HiFi-GAN Architecture

The generated mel spectrograms serve as input to the Generator model, which transforms them into raw audio waveforms:

```mermaid
flowchart LR
    subgraph "Data Flow"
        audio["Raw Audio"] --> mel_fn["mel_spectrogram()"]
        mel_fn --> mel["Mel Spectrogram"]
        mel --> gen["Generator Model"]
        gen --> synth["Synthesized Audio"]
        
        subgraph "Training Loop"
            synth --> disc["Discriminators"]
            disc --> loss["Loss Functions"]
            loss --> update["Update Generator"]
        end
    end
```

Sources: [meldataset.py:139-141](), [meldataset.py:161-163]()

## Technical Implementation Functions

The mel spectrogram generation relies on several utility functions:

1. `dynamic_range_compression()` and `dynamic_range_compression_torch()`: Apply logarithmic compression to reduce dynamic range
2. `spectral_normalize_torch()`: Wrapper for dynamic range compression
3. `load_wav()`: Load audio files and their sampling rates
4. Global dictionaries `mel_basis` and `hann_window`: Cache computed values for efficiency

These functions work together to ensure efficient and consistent mel spectrogram generation throughout the training and inference pipelines.

Sources: [meldataset.py:14-47]()

---

# Page: Dataset Handling

# Dataset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LJSpeech-1.1/training.txt](LJSpeech-1.1/training.txt)
- [LJSpeech-1.1/validation.txt](LJSpeech-1.1/validation.txt)
- [meldataset.py](meldataset.py)

</details>



## Purpose and Scope

This document describes the dataset handling system in HiFi-GAN, focusing on how audio data is loaded, processed, and prepared for both training and inference. It covers the `MelDataset` class, audio loading mechanisms, caching strategies, and mel spectrogram generation processes. For information about mel spectrogram generation specifics, see [Mel Spectrogram Generation](#3.1).

Sources: [meldataset.py:1-169]()

## Dataset Organization

HiFi-GAN uses text files to define training and validation datasets. Each entry in these files points to an audio file that will be processed into mel spectrograms for model training.

### Dataset File Structure

The system expects two main text files for dataset organization:
- A training file list (specified by `input_training_file` parameter)
- A validation file list (specified by `input_validation_file` parameter)

These files use a pipe-separated format:

```
LJ001-0001|Text content of the utterance|Text content of the utterance
```

Where the first segment is the audio file identifier (without the .wav extension).

The `get_dataset_filelist` function processes these files and generates full paths to the audio files:

```python
def get_dataset_filelist(a):
    with open(a.input_training_file, 'r', encoding='utf-8') as fi:
        training_files = [os.path.join(a.input_wavs_dir, x.split('|')[0] + '.wav')
                          for x in fi.read().split('\n') if len(x) > 0]

    with open(a.input_validation_file, 'r', encoding='utf-8') as fi:
        validation_files = [os.path.join(a.input_wavs_dir, x.split('|')[0] + '.wav')
                            for x in fi.read().split('\n') if len(x) > 0]
    return training_files, validation_files
```

Sources: [meldataset.py:75-83]()

## Dataset Processing Flow

### Dataset Processing Pipeline

```mermaid
flowchart LR
    subgraph "Files"
        textFiles["Dataset Text Files"] --> fileParser["get_dataset_filelist()"]
        fileParser --> wavPaths["WAV File Paths"]
    end
    
    subgraph "Audio Processing"
        wavPaths --> loadWav["load_wav()"]
        loadWav --> audioData["Raw Audio Data"]
        audioData --> normalize["Normalization"]
        normalize --> segment["Segmentation"]
    end
    
    subgraph "Mel Generation"
        segment --> melSpec["mel_spectrogram()"]
        melSpec --> dynComp["Dynamic Range Compression"]
        dynComp --> finalMel["Processed Mel Spectrogram"]
    end
    
    subgraph "Dataset Management"
        wavPaths --> melDataset["MelDataset"]
        audioData --> cache["Audio Cache"]
        cache --> melDataset
        finalMel --> melDataset
        melDataset --> dataloader["PyTorch DataLoader"]
        dataloader --> trainingLoop["Training Loop"]
    end
```

Sources: [meldataset.py:14-73](), [meldataset.py:86-168]()

## MelDataset Class

The core component of dataset handling is the `MelDataset` class, which extends PyTorch's `Dataset` class to provide customized functionality for audio processing and mel spectrogram generation.

### MelDataset Structure and Components

```mermaid
classDiagram
    class MelDataset {
        +audio_files: list
        +segment_size: int
        +sampling_rate: int
        +split: bool
        +n_fft: int
        +num_mels: int
        +hop_size: int
        +win_size: int
        +fmin: float
        +fmax: float
        +fmax_loss: float
        +cached_wav: array
        +n_cache_reuse: int
        +_cache_ref_count: int
        +device: torch.device
        +fine_tuning: bool
        +base_mels_path: string
        +__getitem__(index): tuple
        +__len__(): int
    }
```

Sources: [meldataset.py:86-110]()

### Initialization

The `MelDataset` class is initialized with various parameters that control how audio data is processed:

```python
def __init__(self, training_files, segment_size, n_fft, num_mels,
             hop_size, win_size, sampling_rate, fmin, fmax, split=True, shuffle=True, 
             n_cache_reuse=1, device=None, fmax_loss=None, fine_tuning=False, 
             base_mels_path=None):
```

Key parameters include:
- `training_files`: List of audio file paths
- `segment_size`: Size of audio segments for processing
- `n_fft`, `num_mels`, `hop_size`, `win_size`: Parameters for spectral processing
- `sampling_rate`: Expected audio sample rate
- `fmin`, `fmax`: Frequency range for mel filterbank
- `n_cache_reuse`: Number of times to reuse cached audio for optimization
- `fine_tuning`: Whether the dataset is being used for fine-tuning
- `base_mels_path`: Path to pre-computed mel spectrograms for fine-tuning

Sources: [meldataset.py:86-109]()

## Audio Loading and Processing

### Audio Loading

The system loads audio data using the `load_wav` function, which utilizes `scipy.io.wavfile.read` to load WAV files:

```python
def load_wav(full_path):
    sampling_rate, data = read(full_path)
    return data, sampling_rate
```

After loading, the audio data is processed as follows:
1. Normalized by dividing by `MAX_WAV_VALUE` (32768.0)
2. Further normalized to a range of approximately -0.95 to 0.95 (except in fine-tuning mode)
3. Converted to a PyTorch tensor
4. Segmented into fixed-size chunks if required

Sources: [meldataset.py:14-16](), [meldataset.py:111-138]()

### Audio Caching Mechanism

HiFi-GAN implements an efficient caching mechanism to improve training performance. The `MelDataset` class maintains:
- A `cached_wav` property to store the last loaded audio data
- A `_cache_ref_count` counter to track how many times the cached data can be reused
- A `n_cache_reuse` parameter to control cache usage policy

This approach reduces disk I/O operations during training by reusing previously loaded audio data for multiple iterations.

```mermaid
flowchart TD
    start["__getitem__(index)"] --> checkCache{"_cache_ref_count == 0?"}
    checkCache -->|"Yes"| loadAudio["Load audio file"]
    loadAudio --> normalize["Normalize audio"]
    normalize --> storeCache["Store in cached_wav"]
    storeCache --> resetCount["Reset _cache_ref_count"]
    checkCache -->|"No"| useCache["Use cached_wav"]
    useCache --> decrementCount["Decrement _cache_ref_count"]
    resetCount --> process["Process audio data"]
    decrementCount --> process
    process --> returnData["Return mel, audio, etc."]
```

Sources: [meldataset.py:111-125]()

## Audio Segmentation and Processing

### Segmentation Logic

For training efficiency, HiFi-GAN segments audio data into fixed-size chunks. The segmentation logic differs based on whether the dataset is in fine-tuning mode:

**Standard Mode**:
- If audio length is sufficient, randomly select a segment of size `segment_size`
- If audio is too short, pad it with zeros to reach `segment_size`

**Fine-tuning Mode**:
- Calculate the number of frames needed based on hop size
- Select a random segment from pre-computed mel spectrograms
- Extract the corresponding audio segment

Sources: [meldataset.py:130-159]()

### Mel Spectrogram Generation

For each audio segment, a mel spectrogram is generated using the `mel_spectrogram` function. This involves:
1. Padding the audio data
2. Performing Short-Time Fourier Transform (STFT)
3. Converting to mel scale using a mel filterbank
4. Applying dynamic range compression

For fine-tuning, pre-computed mel spectrograms are loaded from disk instead.

A separate mel spectrogram is also computed with potentially different parameters for use in the loss function.

Sources: [meldataset.py:139-165](), [meldataset.py:49-72]()

## MelDataset Integration with Training

The `MelDataset` class integrates with PyTorch's data loading infrastructure through the implementation of two required methods:

### __getitem__

This method is called by PyTorch's `DataLoader` to retrieve an item at a specific index. For HiFi-GAN, it returns a tuple containing:
- The mel spectrogram (input to the generator)
- The corresponding audio segment (used for ground truth)
- The filename (for reference)
- A mel spectrogram for loss calculation (which may use different parameters)

Sources: [meldataset.py:111-165]()

### __len__

Returns the number of samples in the dataset (the length of the `audio_files` list).

```python
def __len__(self):
    return len(self.audio_files)
```

Sources: [meldataset.py:167-168]()

## Data Processing Parameters

Key parameters affecting dataset processing include:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `n_fft` | FFT size | 1024 |
| `num_mels` | Number of mel bands | 80 |
| `sampling_rate` | Audio sampling rate | 22050 Hz |
| `hop_size` | Hop length for STFT | 256 |
| `win_size` | Window size for STFT | 1024 |
| `fmin` | Minimum frequency for mel filterbank | 0 |
| `fmax` | Maximum frequency for mel filterbank | 8000 |
| `segment_size` | Audio segment size in samples | 8192 |

Sources: [meldataset.py:49-72](), [meldataset.py:86-109]()

## Dynamic Range Compression

HiFi-GAN applies dynamic range compression to mel spectrograms to enhance training stability and perceptual quality. This is implemented through logarithmic compression:

```python
def dynamic_range_compression(x, C=1, clip_val=1e-5):
    return np.log(np.clip(x, a_min=clip_val, a_max=None) * C)

def dynamic_range_compression_torch(x, C=1, clip_val=1e-5):
    return torch.log(torch.clamp(x, min=clip_val) * C)
```

The system also provides corresponding decompression functions for inference:

```python
def dynamic_range_decompression(x, C=1):
    return np.exp(x) / C

def dynamic_range_decompression_torch(x, C=1):
    return torch.exp(x) / C
```

Sources: [meldataset.py:19-32]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page documents the training process for HiFi-GAN, a generative adversarial network designed for high-fidelity speech synthesis. The training procedure implements the adversarial learning approach that enables the generator to produce realistic audio waveforms from mel-spectrograms. For information about data preparation, see [Data Processing](#3), and for inference, see [Inference](#5).

## Overview

The HiFi-GAN training process follows a standard GAN training pattern with specialized components for audio generation. The system alternates between training the discriminators to distinguish real from generated audio and training the generator to produce audio that can fool the discriminators while maintaining fidelity to the input mel-spectrogram.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        config["Configuration Loading"]
        setup["Model & Optimizer Setup"]
        data["Dataset Preparation"]
        train["Training Loop"]
        valid["Validation"]
        checkpoint["Checkpointing"]
    end
    
    config --> setup
    setup --> data
    data --> train
    train --> valid
    valid --> train
    valid --> checkpoint
    checkpoint --> train
```

Sources: [train.py:228-267]()

## Training Components

The HiFi-GAN training process involves three main model components and several specialized loss functions:

```mermaid
flowchart TD
    subgraph "Model Components"
        g["Generator"] 
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
    end
    
    subgraph "Loss Functions"
        adv["Adversarial Loss"]
        mel["Mel-Spectrogram Loss"]
        feat["Feature Matching Loss"]
    end
    
    mel_input["Mel-Spectrogram"] --> g
    g --> audio["Generated Audio"]
    audio --> mpd
    audio --> msd
    real["Real Audio"] --> mpd
    real --> msd
    
    mpd --> adv
    msd --> adv
    audio --> mel_calc["Mel Calculation"]
    mel_calc --> mel
    
    mpd --> feat
    msd --> feat
    
    adv --> total["Total Loss"]
    mel --> total
    feat --> total
    
    total --> g
```

Sources: [train.py:32-35](), [train.py:142-156]()

## Configuration and Setup

Before training begins, HiFi-GAN loads configuration parameters from JSON files, sets up models, optimizers, and data loaders.

### Configuration Files

HiFi-GAN supports three different generator architectures (V1, V2, V3) with corresponding configuration files:

| Config File | Generator Type | Description |
|-------------|---------------|-------------|
| config_v1.json | V1 | Full model with highest quality |
| config_v2.json | V2 | Medium size model |
| config_v3.json | V3 | Lightweight model |

Sources: [README.md:35-37]()

### Model Initialization

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Train as "train()"
    participant Generator as "Generator(h)"
    participant MPD as "MultiPeriodDiscriminator()"
    participant MSD as "MultiScaleDiscriminator()"
    
    Main->>Main: "Parse arguments"
    Main->>Main: "Load JSON config"
    Main->>Train: "Call train() function"
    Train->>Generator: "Initialize generator"
    Train->>MPD: "Initialize MPD"
    Train->>MSD: "Initialize MSD"
    Train->>Train: "Setup optimizers"
    Train->>Train: "Load checkpoints (if exists)"
    Train->>Train: "Prepare datasets"
    Train->>Train: "Enter training loop"
```

Sources: [train.py:32-35](), [train.py:227-267]()

The training initialization code:
1. Parses command-line arguments and loads the configuration file
2. Initializes the Generator, MultiPeriodDiscriminator, and MultiScaleDiscriminator
3. Sets up AdamW optimizers for both generator and discriminators
4. Loads checkpoints if continuing from previous training
5. Sets up learning rate schedulers
6. Prepares training and validation datasets

Sources: [train.py:24-101]()

## Training Loop

The main training loop alternates between updating the discriminators and the generator to maintain balance in the adversarial training process.

```mermaid
flowchart TD
    subgraph "Main Training Loop"
        direction LR
        epoch["For each epoch"]
        batch["For each batch"]
        discrim["Update Discriminators"]
        gen["Update Generator"]
        log["Log & Checkpoint"]
        validate["Validate (periodic)"]
    end
    
    epoch --> batch
    batch --> discrim
    discrim --> gen
    gen --> log
    log --> validate
    validate --> batch
```

Sources: [train.py:105-224]()

### Discriminator Training Step

The discriminator training step:
1. Generates audio from input mel-spectrograms using the current generator
2. Computes discriminator outputs for both real and generated audio
3. Calculates discriminator losses
4. Updates discriminator weights

```mermaid
flowchart LR
    x["Input Mel"] --> g["Generator (detached)"]
    g --> y_g_hat["Generated Audio"]
    y["Real Audio"] --> mpd["MPD"]
    y_g_hat --> mpd
    y --> msd["MSD"]
    y_g_hat --> msd
    mpd --> disc_f["Discriminator F Loss"]
    msd --> disc_s["Discriminator S Loss"]
    disc_f --> disc_all["Total Disc Loss"]
    disc_s --> disc_all
    disc_all --> backward["backward()"]
    backward --> optim["optim_d.step()"]
```

Sources: [train.py:116-139]()

### Generator Training Step

The generator training step:
1. Generates audio from input mel-spectrograms
2. Computes mel-spectrogram from generated audio
3. Calculates mel-spectrogram loss against ground truth
4. Computes discriminator outputs and feature maps for both real and generated audio
5. Calculates feature matching and adversarial losses
6. Updates generator weights

```mermaid
flowchart LR
    x["Input Mel"] --> g["Generator"]
    g --> y_g_hat["Generated Audio"]
    y_g_hat --> y_g_hat_mel["Generated Mel"]
    y_mel["Ground Truth Mel"] --> mel_loss["Mel L1 Loss"]
    y_g_hat_mel --> mel_loss
    
    y["Real Audio"] --> mpd["MPD"]
    y_g_hat --> mpd
    y --> msd["MSD"]
    y_g_hat --> msd
    
    mpd --> fm_f["Feature Matching Loss F"]
    msd --> fm_s["Feature Matching Loss S"]
    mpd --> gen_f["Generator Adversarial Loss F"]
    msd --> gen_s["Generator Adversarial Loss S"]
    
    mel_loss --> gen_all["Total Generator Loss"]
    fm_f --> gen_all
    fm_s --> gen_all
    gen_f --> gen_all
    gen_s --> gen_all
    
    gen_all --> backward["backward()"]
    backward --> optim["optim_g.step()"]
```

Sources: [train.py:142-156]()

## Monitoring and Evaluation

HiFi-GAN incorporates several mechanisms for monitoring training progress and evaluating model quality:

### Tensorboard Logging

The training code logs the following metrics to Tensorboard:
- Generator total loss
- Mel-spectrogram error
- Audio samples (ground truth and generated)
- Spectrograms (input and generated)

Sources: [train.py:182-185](), [train.py:203-211]()

### Validation

At regular intervals, the model performs validation on a separate validation dataset:
1. Temporarily switches the generator to evaluation mode
2. Computes mel-spectrogram error on validation samples
3. Logs validation metrics to Tensorboard
4. Returns the generator to training mode

```mermaid
flowchart TD
    subgraph "Validation Process"
        eval["Set generator.eval()"]
        loop["For each validation batch"]
        infer["Generate audio"]
        mel["Compute mel-spectrogram"]
        error["Calculate L1 loss"]
        log["Log to Tensorboard"]
        train["Set generator.train()"]
    end
    
    eval --> loop
    loop --> infer
    infer --> mel
    mel --> error
    error --> log
    log --> train
```

Sources: [train.py:186-216]()

### Checkpointing

The system saves checkpoints at regular intervals to allow for training continuation and model deployment:
- Generator-only checkpoints (for inference)
- Full checkpoints with discriminators and optimizer states (for training continuation)

Sources: [train.py:168-179]()

## Distributed Training

HiFi-GAN supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel:

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        args["Parse arguments"]
        config["Load config"]
        check["Check GPU count"]
        spawn["mp.spawn() if multiple GPUs"]
        init["Initialize process group"]
        device["Set device for rank"]
        wrap["Wrap models with DistributedDataParallel"]
        sampler["Create DistributedSampler"]
        train["Begin training"]
    end
    
    args --> config
    config --> check
    check --> spawn
    spawn --> init
    init --> device
    device --> wrap
    wrap --> sampler
    sampler --> train
```

Sources: [train.py:25-27](), [train.py:58-61](), [train.py:81-87](), [train.py:264-267]()

Key considerations for distributed training:
1. Batch size is divided by the number of GPUs
2. Each process works on a different subset of the data using DistributedSampler
3. Only the rank 0 process performs validation and saves checkpoints

Sources: [train.py:257-266]()

## Fine-tuning Support

HiFi-GAN provides support for fine-tuning pre-trained models on new datasets, particularly for adapting to mel-spectrograms from other systems like Tacotron2:

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        tacotron["Tacotron2 or other TTS system"]
        mel["Generated mel-spectrograms"]
        dataset["ft_dataset directory"]
        train["train.py with --fine_tuning True"]
        load["Load pre-trained checkpoint"]
        finetune["Fine-tune model"]
        save["Save adapted model"]
    end
    
    tacotron --> mel
    mel --> dataset
    dataset --> train
    train --> load
    load --> finetune
    finetune --> save
```

Sources: [README.md:64-77](), [train.py:244]()

## Command-Line Interface

The training process is controlled through command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| --group_name | Optional group name for experiments | None |
| --input_wavs_dir | Directory containing WAV files | LJSpeech-1.1/wavs |
| --input_mels_dir | Directory for mel-spectrograms (for fine-tuning) | ft_dataset |
| --input_training_file | Training file list | LJSpeech-1.1/training.txt |
| --input_validation_file | Validation file list | LJSpeech-1.1/validation.txt |
| --checkpoint_path | Directory for checkpoint saving | cp_hifigan |
| --config | Configuration file path | (Required) |
| --training_epochs | Number of training epochs | 3100 |
| --stdout_interval | Interval for console logging | 5 batches |
| --checkpoint_interval | Interval for saving checkpoints | 5000 steps |
| --summary_interval | Interval for Tensorboard logging | 100 steps |
| --validation_interval | Interval for validation | 1000 steps |
| --fine_tuning | Enable fine-tuning mode | False |

Sources: [train.py:230-246]()

## Running the Training

To start training HiFi-GAN, use the following command:

```
python train.py --config config_v1.json
```

For fine-tuning on a pre-existing mel-spectrogram dataset:

```
python train.py --fine_tuning True --config config_v1.json
```

Sources: [README.md:34-36](), [README.md:74-76]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config_v1.json](config_v1.json)
- [config_v2.json](config_v2.json)
- [config_v3.json](config_v3.json)

</details>



This page documents the configuration parameters used for training HiFi-GAN models. The configuration files control model architecture, training parameters, audio processing settings, and distributed training options. HiFi-GAN provides three different model versions (V1, V2, V3) with their respective configuration files. For information about implementing the training loop itself, see [Training Loop Implementation](#4.2).

## Configuration File Overview

HiFi-GAN uses JSON configuration files to define all aspects of model training. Three predefined configurations are provided for different model variants:

- `config_v1.json`: Configuration for V1 generator (highest quality, largest model)
- `config_v2.json`: Configuration for V2 generator (medium quality, smaller model)
- `config_v3.json`: Configuration for V3 generator (smallest model with different architecture)

These configuration files are passed to the training script using the `--config` parameter:

```bash
python train.py --config config_v1.json
```

```mermaid
flowchart TD
    subgraph "Configuration Files"
        config_v1["config_v1.json"]
        config_v2["config_v2.json"]
        config_v3["config_v3.json"]
    end

    subgraph "Generator Models"
        gen_v1["Generator V1\n(Largest, highest quality)"]
        gen_v2["Generator V2\n(Medium size)"]
        gen_v3["Generator V3\n(Smallest, different architecture)"]
    end

    train["train.py"]

    config_v1 --> train
    config_v2 --> train
    config_v3 --> train

    train --> gen_v1
    train --> gen_v2
    train --> gen_v3
```

Sources: [README.md:33-39](), [config_v1.json](), [config_v2.json](), [config_v3.json]()

## Configuration Parameters

The configuration parameters can be categorized into four main groups:

1. Model Architecture Parameters
2. Training Parameters
3. Audio Processing Parameters
4. Distributed Training Parameters

### Model Architecture Parameters

These parameters define the structure of the generator model:

| Parameter | Description | V1 Value | V2 Value | V3 Value |
|-----------|-------------|----------|----------|----------|
| `resblock` | Type of residual block | "1" | "1" | "2" |
| `upsample_rates` | Upsampling rates for each layer | [8,8,2,2] | [8,8,2,2] | [8,8,4] |
| `upsample_kernel_sizes` | Kernel sizes for upsampling | [16,16,4,4] | [16,16,4,4] | [16,16,8] |
| `upsample_initial_channel` | Initial number of channels | 512 | 128 | 256 |
| `resblock_kernel_sizes` | Kernel sizes for residual blocks | [3,7,11] | [3,7,11] | [3,5,7] |
| `resblock_dilation_sizes` | Dilation rates for residual blocks | [[1,3,5], [1,3,5], [1,3,5]] | [[1,3,5], [1,3,5], [1,3,5]] | [[1,2], [2,6], [3,12]] |

```mermaid
graph TD
    subgraph "Generator Architecture Configuration"
        input["Input Mel-Spectrogram"]
        initial["Initial Convolution\n(channels: upsample_initial_channel)"]
        
        subgraph "Upsampling Layers"
            up1["Upsample Layer 1\n(rate: upsample_rates[0], kernel: upsample_kernel_sizes[0])"]
            up2["Upsample Layer 2\n(rate: upsample_rates[1], kernel: upsample_kernel_sizes[1])"]
            up3["Upsample Layer 3\n(rate: upsample_rates[2], kernel: upsample_kernel_sizes[2])"]
            upN["Upsample Layer N\n(if present)"]
        end
        
        subgraph "Multi-Receptive Field Fusion (MRF)"
            res1["ResBlock 1\n(kernel: resblock_kernel_sizes[0], dilations: resblock_dilation_sizes[0])"]
            res2["ResBlock 2\n(kernel: resblock_kernel_sizes[1], dilations: resblock_dilation_sizes[1])"]
            res3["ResBlock 3\n(kernel: resblock_kernel_sizes[2], dilations: resblock_dilation_sizes[2])"]
        end
        
        output["Output Waveform"]
        
        input --> initial
        initial --> up1
        up1 --> up2
        up2 --> up3
        up3 --> upN
        upN --> res1
        upN --> res2
        upN --> res3
        res1 --> output
        res2 --> output
        res3 --> output
    end
```

Sources: [config_v1.json:2-15](), [config_v2.json:2-15](), [config_v3.json:2-15]()

### Training Parameters

These parameters control the training process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_gpus` | Number of GPUs to use | 0 |
| `batch_size` | Training batch size | 16 |
| `learning_rate` | Initial learning rate | 0.0002 |
| `adam_b1` | Adam optimizer β₁ | 0.8 |
| `adam_b2` | Adam optimizer β₂ | 0.99 |
| `lr_decay` | Learning rate decay factor | 0.999 |
| `seed` | Random seed for reproducibility | 1234 |
| `num_workers` | Number of worker threads for data loading | 4 |

```mermaid
flowchart LR
    subgraph "Training Setup"
        direction LR
        config["Configuration File"]
        opt["Optimizer\n(Adam: β₁=adam_b1, β₂=adam_b2)"]
        lr["Learning Rate\n(Initial: learning_rate\nDecay: lr_decay)"]
        worker["DataLoader\n(Workers: num_workers)"]
        batch["Batch Processing\n(Size: batch_size)"]
    end

    config --> opt
    config --> lr
    config --> worker
    config --> batch
```

Sources: [config_v1.json:3-9](), [config_v1.json:30-30]()

### Audio Processing Parameters

These parameters define how audio is processed for training:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `segment_size` | Size of audio segments | 8192 |
| `num_mels` | Number of mel spectrogram bins | 80 |
| `num_freq` | Number of frequency bins | 1025 |
| `n_fft` | FFT size | 1024 |
| `hop_size` | Hop size for STFT | 256 |
| `win_size` | Window size for STFT | 1024 |
| `sampling_rate` | Audio sampling rate | 22050 |
| `fmin` | Minimum frequency | 0 |
| `fmax` | Maximum frequency | 8000 |
| `fmax_for_loss` | Maximum frequency for loss calculation | null |

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        audio["Raw Audio"]
        stft["STFT\n(n_fft, hop_size, win_size)"]
        mel["Mel Spectrogram\n(num_mels, fmin, fmax)"]
        segment["Segmentation\n(segment_size)"]
    end
    
    audio --> stft
    stft --> mel
    mel --> segment
```

Sources: [config_v1.json:17-28]()

### Distributed Training Parameters

These parameters configure distributed training across multiple GPUs:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dist_config.dist_backend` | Distribution backend | "nccl" |
| `dist_config.dist_url` | URL for distributed training | "tcp://localhost:54321" |
| `dist_config.world_size` | World size for distributed training | 1 |

Sources: [config_v1.json:32-36]()

## Version Differences

HiFi-GAN offers three model versions with different trade-offs between quality, inference speed, and model size.

### Key Architectural Differences

```mermaid
graph LR
    subgraph "V1 (Highest Quality)"
        v1_init["Initial Channels: 512"]
        v1_res["ResBlock Type: 1"]
        v1_up["Upsampling: [8,8,2,2]"]
    end
    
    subgraph "V2 (Medium Size)"
        v2_init["Initial Channels: 128"]
        v2_res["ResBlock Type: 1"]
        v2_up["Upsampling: [8,8,2,2]"]
    end
    
    subgraph "V3 (Smallest)"
        v3_init["Initial Channels: 256"]
        v3_res["ResBlock Type: 2"]
        v3_up["Upsampling: [8,8,4]"]
    end
```

The main differences between versions are:

1. **V1 vs V2**:
   - V1 has 4x more initial channels (512 vs 128), resulting in a larger model with higher quality
   - Both use identical architecture otherwise (same ResBlock type and upsampling structure)

2. **V3 vs V1/V2**:
   - V3 uses ResBlock type 2 (different internal architecture)
   - V3 has a different upsampling structure with three layers instead of four
   - V3 uses different kernel sizes and dilation patterns
   - V3's initial channel count (256) is between V1 and V2

Sources: [config_v1.json](), [config_v2.json](), [config_v3.json]()

## Selecting a Configuration

When deciding which configuration to use:

- **V1 (config_v1.json)**: Choose for highest audio quality, largest model size
- **V2 (config_v2.json)**: Choose for good quality with smaller model size (4x smaller than V1)
- **V3 (config_v3.json)**: Choose for fastest inference, smallest model size, different architecture

The README mentions that a small footprint version can generate samples 13.4 times faster than real-time on CPU, which corresponds to the V3 configuration.

Sources: [README.md:17-20]()

## Custom Configuration

To create a custom configuration, you can modify any of the provided configuration files. The most common parameters to tune include:

- `batch_size`: Adjust based on available GPU memory
- `learning_rate` and `lr_decay`: Tune for training stability
- `upsample_initial_channel`: Controls model size (larger values = higher quality but larger model)
- `resblock_kernel_sizes` and `resblock_dilation_sizes`: Affect receptive field size and audio quality

Save your custom configuration as a new JSON file and pass it to the training script using the `--config` parameter.

Sources: [README.md:33-39]()

---

# Page: Training Loop Implementation

# Training Loop Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This document explains the implementation of the training loop in HiFi-GAN, detailing how the generator and discriminator models are trained through forward/backward passes, loss calculations, and optimizations. For information about the training configuration options, see [Configuration Options](#4.1).

## Overview

The HiFi-GAN training loop follows the typical GAN training pattern, alternating between training the discriminators to distinguish between real and generated audio and teaching the generator to produce audio that can fool the discriminators. The process is implemented in the `train` function in `train.py`.

```mermaid
flowchart LR
    subgraph "Training Loop Overview"
        A["Initialize Models"] --> B["Load Checkpoint (if available)"]
        B --> C["Setup Optimizers & Schedulers"]
        C --> D["Create DataLoaders"]
        D --> E["Begin Training Loop"]
        E --> F["Train Discriminators"]
        F --> G["Train Generator"]
        G --> H["Log, Checkpoint, Validate"]
        H --> |"Next Batch"| F
        H --> |"End of Epoch"| I["Update Learning Rate"]
        I --> |"Next Epoch"| E
    end
```

Sources: [train.py:24-225]()

## Training Setup and Initialization

Before the training loop begins, the necessary components are initialized:

1. **Model Initialization**: The Generator, Multi-Period Discriminator (MPD), and Multi-Scale Discriminator (MSD) are created and moved to the appropriate device.
2. **Checkpoint Management**: Check if checkpoints exist to resume training from a previous state.
3. **Optimizer Setup**: Configure AdamW optimizers separately for the generator and discriminators.
4. **Learning Rate Schedulers**: Initialize exponential decay schedulers to gradually reduce learning rates.
5. **Dataset Preparation**: Create MelDataset instances and configure DataLoaders.

```mermaid
flowchart TD
    subgraph "Training Initialization"
        init["Initialize Training"] --> cuda["Set CUDA Device"]
        cuda --> models["Create Models:<br>- Generator<br>- MPD<br>- MSD"]
        models --> check["Check for Checkpoints"]
        
        check --> |"Found"| load["Load State Dict:<br>- Models<br>- Optimizers<br>- Training Step<br>- Epoch"]
        check --> |"Not Found"| fresh["Start Fresh Training"]
        
        load --> ddp["Setup Distributed Training (if needed)"]
        fresh --> ddp
        
        ddp --> opt["Create Optimizers:<br>- generator: AdamW<br>- discriminators: AdamW"]
        opt --> sched["Initialize LR Schedulers:<br>- ExponentialLR"]
        sched --> data["Create DataLoaders:<br>- Training<br>- Validation"]
    end
```

Sources: [train.py:24-101]()

## Training Loop Execution

The training process consists of two nested loops: an outer loop iterating over epochs and an inner loop processing batches. For each batch, the following steps are executed:

1. **Data Preparation**: Load and process the input data (mel-spectrograms and audio)
2. **Discriminator Update**: Train MPD and MSD to distinguish real from generated audio
3. **Generator Update**: Train the generator to produce realistic audio
4. **Monitoring**: Log metrics, save checkpoints, and perform validation

### Data Flow in Training Loop

```mermaid
flowchart TD
    subgraph "Training Loop Data Flow"
        batch["Get Batch Data:<br>- x: Mel-Spectrogram Input<br>- y: Audio Ground Truth<br>- y_mel: Mel Ground Truth"] --> gen_fwd["Generator Forward Pass:<br>y_g_hat = generator(x)"]
        gen_fwd --> mel["Convert Generated Audio to Mel:<br>y_g_hat_mel"]
        
        mel --> disc_train["Discriminator Training"]
        disc_train --> gen_train["Generator Training"]
        gen_train --> log["Logging & Validation<br>(at specified intervals)"]
        log --> next["Next Batch/Epoch"]
    end
```

Sources: [train.py:105-224]()

## Discriminator Training

The discriminator training step involves:

1. **Zero Gradients**: Clear previous gradients
2. **Forward Pass**: Generate audio from input mel-spectrograms
3. **Discriminator Evaluation**: 
   - MPD processes both real and generated audio
   - MSD processes both real and generated audio
4. **Loss Calculation**: Compute discriminator losses
5. **Update Parameters**: Backpropagate and update discriminator weights

```mermaid
flowchart TD
    subgraph "Discriminator Training"
        d_zero["Discriminator Optimizer:<br>optim_d.zero_grad()"] --> gen_audio["Generated Audio:<br>y_g_hat = generator(x)<br>(Detached from Generator)"]
        
        gen_audio --> mpd_fwd["MPD Forward:<br>y_df_hat_r, y_df_hat_g, _, _ = mpd(y, y_g_hat.detach())"]
        gen_audio --> msd_fwd["MSD Forward:<br>y_ds_hat_r, y_ds_hat_g, _, _ = msd(y, y_g_hat.detach())"]
        
        mpd_fwd --> mpd_loss["MPD Loss:<br>loss_disc_f = discriminator_loss(...)"]
        msd_fwd --> msd_loss["MSD Loss:<br>loss_disc_s = discriminator_loss(...)"]
        
        mpd_loss --> total_loss["Total Discriminator Loss:<br>loss_disc_all = loss_disc_s + loss_disc_f"]
        msd_loss --> total_loss
        
        total_loss --> backward["Backward Pass:<br>loss_disc_all.backward()"]
        backward --> step["Update Discriminators:<br>optim_d.step()"]
    end
```

Sources: [train.py:126-139]()

## Generator Training

The generator training step involves:

1. **Zero Gradients**: Clear previous gradients
2. **Mel-Spectrogram Loss**: Calculate L1 loss between real and generated mel-spectrograms
3. **Feature Matching**: Compare intermediate features from discriminators
4. **Adversarial Loss**: Compute generator adversarial loss
5. **Update Parameters**: Backpropagate and update generator weights

```mermaid
flowchart TD
    subgraph "Generator Training"
        g_zero["Generator Optimizer:<br>optim_g.zero_grad()"] --> mel_loss["Mel-Spectrogram Loss:<br>loss_mel = F.l1_loss(y_mel, y_g_hat_mel) * 45"]
        
        mel_loss --> disc_fwd["Discriminator Forward Passes:<br>- MPD: y_df_hat_r, y_df_hat_g, fmap_f_r, fmap_f_g<br>- MSD: y_ds_hat_r, y_ds_hat_g, fmap_s_r, fmap_s_g"]
        
        disc_fwd --> feat_loss["Feature Matching Loss:<br>- loss_fm_f = feature_loss(fmap_f_r, fmap_f_g)<br>- loss_fm_s = feature_loss(fmap_s_r, fmap_s_g)"]
        disc_fwd --> adv_loss["Adversarial Loss:<br>- loss_gen_f = generator_loss(y_df_hat_g)<br>- loss_gen_s = generator_loss(y_ds_hat_g)"]
        
        feat_loss --> total_loss["Total Generator Loss:<br>loss_gen_all = loss_gen_s + loss_gen_f + loss_fm_s + loss_fm_f + loss_mel"]
        adv_loss --> total_loss
        mel_loss --> total_loss
        
        total_loss --> backward["Backward Pass:<br>loss_gen_all.backward()"]
        backward --> step["Update Generator:<br>optim_g.step()"]
    end
```

Sources: [train.py:141-156]()

## Logging and Checkpointing

The training process includes comprehensive monitoring and evaluation:

1. **Console Logging**: Print loss metrics at specified intervals
2. **Model Checkpoints**: Save model weights at regular intervals
3. **TensorBoard Integration**: Record metrics, audio samples, and spectrograms
4. **Validation**: Evaluate model on validation data

This is only executed on rank 0 (main process) when using distributed training.

```mermaid
flowchart TD
    subgraph "Monitoring and Evaluation"
        check["Check Intervals<br>(if rank == 0)"] --> |"stdout_interval"| log_stdout["Console Logging:<br>- Generator Loss<br>- Mel-Spec Error<br>- Speed"]
        
        check --> |"checkpoint_interval"| save["Save Checkpoints:<br>- Generator Model<br>- Discriminator Models<br>- Optimizer States<br>- Training Progress"]
        
        check --> |"summary_interval"| tb["TensorBoard Logging:<br>- Loss Values<br>- Mel Spectrogram Error"]
        
        check --> |"validation_interval"| val["Validation:<br>1. Set Generator to eval mode<br>2. Compute validation error<br>3. Log audio & spectrograms<br>4. Set Generator back to train mode"]
    end
```

Sources: [train.py:158-216]()

## Learning Rate Scheduling

At the end of each epoch, learning rates for both generator and discriminator optimizers are adjusted:

```
scheduler_g.step()
scheduler_d.step()
```

The learning rate follows an exponential decay pattern defined by the `lr_decay` parameter in the configuration.

Sources: [train.py:220-224]()

## Distributed Training Integration

HiFi-GAN supports distributed training across multiple GPUs. The training loop handles:

1. **Process Group Initialization**: Setup distributed training environment
2. **Model Wrapping**: Wrap models with DistributedDataParallel
3. **Distributed Sampling**: Use DistributedSampler for data loading
4. **Synchronization**: Coordinate training across GPUs

For more information on distributed training, see [Distributed Training](#4.4).

Sources: [train.py:25-27](), [train.py:58-61]()

## Loss Function Integration

The training loop incorporates multiple loss functions:

| Loss Type | Description | Applied To |
|-----------|-------------|------------|
| Discriminator Loss | Binary cross-entropy loss for real/fake classification | MPD and MSD |
| Generator Adversarial Loss | Binary cross-entropy loss for fooling discriminators | Generator |
| Feature Matching Loss | L1 loss between discriminator intermediate features | Generator |
| Mel-Spectrogram Loss | L1 loss between real and generated mel-spectrograms | Generator |

For detailed information about these loss functions, see [Loss Functions](#2.3).

Sources: [train.py:130-136](), [train.py:145-153]()

## Execution Control Flow

```mermaid
flowchart TB
    subgraph "Training Control Flow"
        main["main()"] --> train["train(rank, args, hparams)"]
        train --> epoch_loop["for epoch in range(...)"]
        epoch_loop --> batch_loop["for batch in train_loader"]
        
        batch_loop --> d_train["Train Discriminators:<br>1. Forward Pass<br>2. Calculate Loss<br>3. Backward & Optimize"]
        d_train --> g_train["Train Generator:<br>1. Forward Pass<br>2. Calculate Loss<br>3. Backward & Optimize"]
        
        g_train --> logging["Logging & Checkpointing<br>(at specified intervals)"]
        logging --> validation["Validation<br>(at specified intervals)"]
        
        validation --> |"Next Batch"| batch_loop
        batch_loop --> |"End of Epoch"| lr_schedule["Update Learning Rates:<br>scheduler_g.step()<br>scheduler_d.step()"]
        lr_schedule --> |"Next Epoch"| epoch_loop
    end
```

Sources: [train.py:24-225](), [train.py:227-271]()

## Integration with Configuration System

The training loop relies on a configuration system that defines hyperparameters and model architecture:

1. **Command-line Arguments**: Define training behavior, file paths, and checkpointing frequency
2. **JSON Configuration**: Specify model architecture and hyperparameters

The `AttrDict` class provides attribute-style access to configuration parameters throughout the training process.

Sources: [train.py:230-253]()

---

# Page: Monitoring and Evaluation

# Monitoring and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [validation_loss.png](validation_loss.png)

</details>



This document describes the mechanisms used to monitor training progress and evaluate model performance in the HiFi-GAN system. It covers the logging systems, metrics tracked, validation procedures, and visualization tools implemented in the codebase. For details about the training loop implementation itself, see [Training Loop Implementation](#4.2).

## Overview

HiFi-GAN incorporates a comprehensive monitoring and evaluation system that tracks various metrics during training to ensure model convergence and quality. The system employs both terminal logging and TensorBoard integration for real-time visualization, along with periodic model validation and checkpointing.

```mermaid
flowchart TD
    subgraph "Training Loop"
        train["Training Batch Processing"]
        loss["Loss Calculation"]
        optim["Optimization Step"]
    end

    subgraph "Monitoring Systems"
        stdout["Terminal Output<br>(stdout_interval)"]
        tb["TensorBoard Logging<br>(summary_interval)"]
        val["Validation Process<br>(validation_interval)"]
        cp["Model Checkpointing<br>(checkpoint_interval)"]
    end

    subgraph "Metrics Tracked"
        genLoss["Generator Losses"]
        discLoss["Discriminator Losses"]
        melErr["Mel-Spectrogram Error"]
        valErr["Validation Error"]
        audio["Audio Samples"]
        specs["Spectrograms"]
    end

    train --> loss
    loss --> optim
    optim --> train

    loss --> genLoss
    loss --> discLoss
    loss --> melErr

    genLoss --> stdout
    discLoss --> stdout
    melErr --> stdout
    
    genLoss --> tb
    melErr --> tb
    
    val --> valErr
    valErr --> tb
    val --> audio
    audio --> tb
    val --> specs
    specs --> tb
    
    train --> cp
```

Sources: [train.py:158-216]()

## Metrics and Loss Functions

HiFi-GAN monitors multiple metrics during training to assess both the generator and discriminator performance:

| Metric Type | Description | Implementation |
|-------------|-------------|----------------|
| Generator Loss | Total combined loss for generator training | `loss_gen_all = loss_gen_s + loss_gen_f + loss_fm_s + loss_fm_f + loss_mel` |
| Mel-Spectrogram Error | L1 distance between real and generated mel-spectrograms | `F.l1_loss(y_mel, y_g_hat_mel)` |
| Feature Matching Loss | L1 distance between discriminator features for real and generated audio | `feature_loss(fmap_f_r, fmap_f_g)`, `feature_loss(fmap_s_r, fmap_s_g)` |
| Adversarial Loss | Loss based on discriminator predictions | `generator_loss(y_df_hat_g)`, `generator_loss(y_ds_hat_g)` |
| Discriminator Loss | Loss for multi-period and multi-scale discriminators | `discriminator_loss(y_df_hat_r, y_df_hat_g)`, `discriminator_loss(y_ds_hat_r, y_ds_hat_g)` |
| Validation Error | Average mel-spectrogram error on validation set | Calculated across validation batches |

Sources: [train.py:130-153](), [train.py:187-214]()

## Terminal Logging

The system logs training progress to the terminal at regular intervals, providing immediate feedback to the user:

```mermaid
sequenceDiagram
    participant TrainingLoop
    participant StdoutLog as "Terminal Output"
    
    Note over TrainingLoop: Process batch
    TrainingLoop->>TrainingLoop: Calculate losses
    
    alt steps % stdout_interval == 0
        TrainingLoop->>TrainingLoop: Calculate mel_error
        TrainingLoop->>StdoutLog: "Steps: {steps}, Gen Loss Total: {loss_gen_all}, Mel-Spec. Error: {mel_error}, s/b: {time}"
    end
    
    Note over TrainingLoop: Continue training
```

Sources: [train.py:158-165]()

## TensorBoard Integration

HiFi-GAN uses TensorBoard for visualizing training and validation metrics, as well as generated audio samples and spectrograms:

```mermaid
flowchart LR
    subgraph "TensorBoard Logger (SummaryWriter)"
        scalar["Scalar Metrics"]
        audio["Audio Samples"]
        figures["Spectrogram Figures"]
    end
    
    subgraph "Training Metrics"
        genLossTotal["gen_loss_total"]
        melSpecError["mel_spec_error"]
    end
    
    subgraph "Validation Outputs"
        valErr["validation/mel_spec_error"]
        gtAudio["gt/y_{j}"]
        gtSpec["gt/y_spec_{j}"]
        genAudio["generated/y_hat_{j}"]
        genSpec["generated/y_hat_spec_{j}"]
    end
    
    genLossTotal --> scalar
    melSpecError --> scalar
    valErr --> scalar
    
    gtAudio --> audio
    genAudio --> audio
    
    gtSpec --> figures
    genSpec --> figures
```

Sources: [train.py:100](), [train.py:182-214]()

## Validation Process

Periodically during training, the model is evaluated on a validation dataset to assess generalization performance:

```mermaid
flowchart TD
    subgraph "Validation Procedure"
        setEval["Set generator to eval mode"]
        emptyCache["Empty CUDA cache"]
        initErr["Initialize val_err_tot = 0"]
        
        loopStart["For each validation batch"]
        genOutput["Generate audio from mel input"]
        calcMel["Calculate generated mel-spectrogram"]
        calcErr["Calculate L1 loss between mels"]
        accumErr["Accumulate error: val_err_tot += error"]
        
        vizCheck{"j <= 4 (Visualization samples)"}
        logAudio["Log audio to TensorBoard"]
        logSpec["Log spectrogram to TensorBoard"]
        
        avgErr["Calculate average error: val_err = val_err_tot / (j+1)"]
        logVal["Log validation error to TensorBoard"]
        
        setTrain["Set generator back to train mode"]
    end
    
    setEval --> emptyCache
    emptyCache --> initErr
    initErr --> loopStart
    
    loopStart --> genOutput
    genOutput --> calcMel
    calcMel --> calcErr
    calcErr --> accumErr
    
    accumErr --> vizCheck
    
    vizCheck -->|Yes| logAudio
    logAudio --> logSpec
    logSpec --> loopStart
    
    vizCheck -->|No| loopStart
    
    loopStart -->|End of Loop| avgErr
    avgErr --> logVal
    logVal --> setTrain
```

Sources: [train.py:187-216]()

## Checkpointing System

HiFi-GAN implements a robust checkpointing system that periodically saves model states and allows training resumption:

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        direction LR
        scanCP["scan_checkpoint()"]
        saveCP["save_checkpoint()"]
        loadCP["load_checkpoint()"]
    end
    
    subgraph "Checkpoint Types"
        genCP["Generator Checkpoint (g_*)"]
        discCP["Discriminator Checkpoint (do_*)"]
    end
    
    subgraph "Saved State"
        genState["generator state_dict"]
        mpdState["mpd state_dict"]
        msdState["msd state_dict"]
        optimGState["optim_g state_dict"]
        optimDState["optim_d state_dict"]
        stepsState["steps"]
        epochState["epoch"]
    end
    
    scanCP --> genCP
    scanCP --> discCP
    
    genCP --> loadCP
    discCP --> loadCP
    
    loadCP --> genState
    loadCP --> mpdState
    loadCP --> msdState
    loadCP --> optimGState
    loadCP --> optimDState
    loadCP --> stepsState
    loadCP --> epochState
    
    genState --> saveCP
    mpdState --> saveCP
    msdState --> saveCP
    optimGState --> saveCP
    optimDState --> saveCP
    stepsState --> saveCP
    epochState --> saveCP
```

Sources: [train.py:41-56](), [train.py:168-179]()

## Monitoring Configuration

HiFi-GAN provides several command-line arguments to configure the monitoring and evaluation behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--stdout_interval` | 5 | Number of steps between console logging |
| `--checkpoint_interval` | 5000 | Number of steps between model checkpoints |
| `--summary_interval` | 100 | Number of steps between TensorBoard summary updates |
| `--validation_interval` | 1000 | Number of steps between validation runs |
| `--checkpoint_path` | 'cp_hifigan' | Directory to store checkpoints and logs |

Sources: [train.py:240-243]()

## Visualization Examples

The system generates various visualizations to help monitor training progress:

1. **Validation Loss Plot**: A graph of validation mel-spectrogram error over training steps, saved as `validation_loss.png` in the checkpoint directory.

2. **Mel-Spectrograms**: Both ground truth and generated mel-spectrograms are visualized in TensorBoard to enable qualitative assessment of model performance.

3. **Audio Waveforms**: Ground truth and generated audio samples are saved to TensorBoard, allowing direct listening comparison.

```mermaid
flowchart TD
    subgraph "Model Artifacts"
        checkpoints["Model Checkpoints<br>(Every checkpoint_interval steps)"]
        tensorboard["TensorBoard Logs<br>(checkpoint_path/logs)"]
        validationPlot["validation_loss.png"]
    end
    
    subgraph "TensorBoard Content"
        scalarMetrics["Scalar Metrics<br>- Generator Loss<br>- Mel-Spec Error<br>- Validation Error"]
        audioSamples["Audio Samples<br>- Ground Truth<br>- Generated"]
        spectrograms["Spectrograms<br>- Input Mel-Specs<br>- Generated Mel-Specs"]
    end
    
    tensorboard --> scalarMetrics
    tensorboard --> audioSamples
    tensorboard --> spectrograms
```

Sources: [train.py:200-211](), [validation_loss.png]()

## Integration with Training Loop

The monitoring and evaluation system is tightly integrated with the training loop, with specific trigger points for different monitoring actions:

```mermaid
sequenceDiagram
    participant TL as "Training Loop"
    participant G as "Generator"
    participant D as "Discriminators"
    participant TB as "TensorBoard"
    participant CP as "Checkpointer"
    participant Val as "Validation"
    
    loop For each epoch
        loop For each batch
            TL->>G: Forward pass
            TL->>D: Evaluate real and generated audio
            TL->>TL: Calculate losses
            TL->>G: Update generator
            TL->>D: Update discriminators
            
            alt steps % stdout_interval == 0
                TL->>TL: Log progress to console
            end
            
            alt steps % checkpoint_interval == 0
                TL->>CP: Save model checkpoints
            end
            
            alt steps % summary_interval == 0
                TL->>TB: Log metrics to TensorBoard
            end
            
            alt steps % validation_interval == 0
                TL->>G: Set to eval mode
                TL->>Val: Run validation
                Val->>TB: Log validation metrics
                Val->>TB: Log audio samples
                Val->>TB: Log spectrograms
                TL->>G: Set to train mode
            end
            
            TL->>TL: Increment steps
        end
        TL->>TL: Update learning rate schedulers
        TL->>TL: Log epoch time
    end
```

Sources: [train.py:105-224]()

## Best Practices for Monitoring

When training or fine-tuning HiFi-GAN models, consider the following monitoring guidelines:

1. **Check terminal output** regularly to ensure loss values are decreasing and not diverging.

2. **Use TensorBoard** (`tensorboard --logdir=path/to/checkpoint/logs`) to visualize training and validation metrics.

3. **Listen to audio samples** in TensorBoard to qualitatively assess model performance.

4. **Monitor mel-spectrogram error** on both training and validation sets to detect overfitting.

5. **Save checkpoints frequently** early in training, then reduce frequency as training stabilizes.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_v1.json](config_v1.json)
- [config_v2.json](config_v2.json)
- [config_v3.json](config_v3.json)
- [train.py](train.py)

</details>



## Purpose and Scope

This document explains how the HiFi-GAN system implements distributed training across multiple GPUs. It covers the configuration parameters, initialization process, data distribution mechanism, and execution workflow that enable efficient parallel training. The content focuses on the technical implementation details and usage patterns for scaling HiFi-GAN training to utilize multiple GPUs effectively.

For information about the general training process and implementation, see [Training Process](#4) and [Training Loop Implementation](#4.2).

## Overview of Distributed Training Architecture

HiFi-GAN implements distributed training using PyTorch's distributed computing capabilities, enabling efficient scaling across multiple GPUs. The system uses a single-node, multi-GPU approach with process-based parallelism, where each GPU is managed by a separate process.

### Distributed Training Workflow

```mermaid
flowchart TD
    subgraph "Main Process"
        A["main()"]
        B["Detect GPUs"]
        C["Configure Distribution"]
        D["Spawn Processes"]
    end
    
    subgraph "Process 0 (Rank 0)"
        E0["train(0, args, hparams)"]
        F0["Initialize Process Group"]
        G0["Set Device (CUDA:0)"]
        H0["Create Models"]
        I0["Wrap Models with DDP"]
        J0["Training Loop"]
        K0["Validation & Logging"]
        L0["Save Checkpoints"]
    end
    
    subgraph "Process 1 (Rank 1)"
        E1["train(1, args, hparams)"]
        F1["Initialize Process Group"]
        G1["Set Device (CUDA:1)"]
        H1["Create Models"]
        I1["Wrap Models with DDP"]
        J1["Training Loop"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E0
    D --> E1
    E0 --> F0
    F0 --> G0
    G0 --> H0
    H0 --> I0
    I0 --> J0
    J0 --> K0
    J0 --> L0
    E1 --> F1
    F1 --> G1
    G1 --> H1
    H1 --> I1
    I1 --> J1
```

Sources: [train.py:24-224](), [train.py:255-267]()

## Configuration and Prerequisites

### Hardware Requirements

- Multiple CUDA-compatible GPUs on a single machine
- Sufficient GPU memory to hold model parameters and batches
- High-speed inter-GPU communication (NVLink preferred for optimal performance)

### Configuration Parameters

The distributed training configuration is specified in the config files and automatically detected during execution:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `num_gpus` | Number of GPUs to use (auto-detected if set to 0) | Config files |
| `dist_backend` | Distribution backend ("nccl" recommended for GPUs) | dist_config in config files |
| `dist_url` | URL for process group initialization | dist_config in config files |
| `world_size` | Number of nodes (set to 1 for single-node) | dist_config in config files |
| `batch_size` | Global batch size (divided by number of GPUs) | Config files |

Example configuration from config files:

```json
"num_gpus": 0,  // Set to 0 for auto-detection
"batch_size": 16,  // Global batch size
"dist_config": {
    "dist_backend": "nccl",
    "dist_url": "tcp://localhost:54321",
    "world_size": 1
}
```

Sources: [config_v1.json:3-36](), [config_v2.json:3-36](), [config_v3.json:3-36]()

## Implementation Architecture

### Process Initialization and GPU Detection

```mermaid
flowchart TD
    A["main()"] --> B["Parse Arguments"]
    B --> C["Load Configuration"]
    C --> D["Set Manual Seed"]
    D --> E["Check CUDA Availability"]
    E --> F["Detect GPUs (torch.cuda.device_count())"]
    F --> G{"Multiple GPUs?"}
    G -->|"Yes (num_gpus > 1)"| H["Adjust Batch Size per GPU"]
    H --> I["Spawn Multiple Processes (mp.spawn)"]
    G -->|"No (num_gpus <= 1)"| J["Single Process (train(0, args, hparams))"]
```

Sources: [train.py:227-267]()

### Data and Model Distribution

The system distributes data and models across GPUs using PyTorch's distributed training primitives:

1. **Process Group Initialization**: Each process initializes as part of a distributed process group
2. **Data Distribution**: `DistributedSampler` splits the dataset across processes
3. **Model Replication**: Each process has its own copy of models wrapped with `DistributedDataParallel`
4. **Gradient Synchronization**: Automatic gradient synchronization during backpropagation

```mermaid
flowchart LR
    subgraph "Data Distribution"
        A["MelDataset"] --> B["DistributedSampler"]
        B --> C["DataLoader"]
    end
    
    subgraph "Model Distribution"
        D["Create Models"]
        E["Move to Device (CUDA:rank)"]
        F["Wrap with DistributedDataParallel"]
    end
    
    subgraph "Training Coordination"
        G["Forward Pass"]
        H["Backward Pass"]
        I["Gradient Synchronization"]
        J["Optimizer Step"]
    end
    
    C --> G
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [train.py:24-62](), [train.py:75-87]()

## Usage Guide

### Enabling Distributed Training

To enable distributed training, set the appropriate configuration parameters:

1. Set `num_gpus` to the desired number of GPUs, or to `0` for auto-detection
2. Configure `dist_config` parameters in the config file
3. Ensure `batch_size` is set to accommodate distribution (it will be divided by the number of GPUs)

Example command to start training with all available GPUs:

```
python train.py --config config_v1.json --checkpoint_path ./checkpoints
```

The system will automatically:
- Detect available GPUs if `num_gpus` is 0
- Divide the batch size by the number of GPUs
- Spawn separate processes for each GPU
- Initialize the distributed process group
- Coordinate training across all GPUs

Sources: [train.py:255-267]()

### Checkpoint Management

When training with multiple GPUs, checkpoint saving is handled differently:

1. Only the rank 0 process saves checkpoints
2. Model state dictionaries are accessed through `.module` attribute when wrapped with `DistributedDataParallel`
3. Checkpoints can be loaded for continued training on any number of GPUs

Relevant code:

```python
# Saving checkpoints (only rank 0)
if rank == 0 and steps % a.checkpoint_interval == 0 and steps != 0:
    checkpoint_path = "{}/g_{:08d}".format(a.checkpoint_path, steps)
    save_checkpoint(checkpoint_path,
                    {'generator': (generator.module if h.num_gpus > 1 else generator).state_dict()})
    # ...
```

Sources: [train.py:167-179]()

## Performance Considerations

### Scaling Efficiency

1. **Batch Size Scaling**: Batch size is automatically divided by the number of GPUs, maintaining consistent memory usage per GPU while increasing effective throughput
2. **Data Loading**: Set appropriate `num_workers` in the configuration to ensure efficient data loading
3. **Communication Overhead**: The NCCL backend minimizes inter-GPU communication overhead but requires high-speed connections between GPUs

### Memory Optimization

1. Each GPU loads a subset of the full batch
2. Model parameters are replicated across GPUs
3. Gradients are synchronized automatically
4. Validation is performed only on rank 0 to save memory on other GPUs

Sources: [train.py:255-261](), [train.py:186-216]()

## Troubleshooting Common Issues

### NCCL Errors

If you encounter NCCL errors, check:
- GPU connectivity (for NVLink/PCIe)
- CUDA and driver compatibility
- Network configuration for proper inter-GPU communication

### Memory Issues

If you encounter out-of-memory errors:
- Reduce batch size further in the configuration
- Consider using a smaller model version (V2 or V3)
- Check for memory leaks during long training runs

### Sampling Synchronization

If you see issues with different processes having different data:
- Ensure the same random seed is used across processes
- Verify that `train_sampler.set_epoch(epoch)` is called at each epoch

Sources: [train.py:110-111]()

## Distributed Training Example Implementation

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Rank0 as "Process Rank 0"
    participant Rank1 as "Process Rank 1"
    participant Data as "Dataset"
    
    Main->>Main: Check GPU count
    Main->>Main: Adjust batch size
    Main->>Rank0: Spawn process with rank=0
    Main->>Rank1: Spawn process with rank=1
    
    Rank0->>Rank0: Initialize process group
    Rank1->>Rank1: Initialize process group
    
    Rank0->>Rank0: Set device to CUDA:0
    Rank1->>Rank1: Set device to CUDA:1
    
    Rank0->>Rank0: Create Generator, MPD, MSD
    Rank1->>Rank1: Create Generator, MPD, MSD
    
    Rank0->>Rank0: Load checkpoints (if any)
    Rank1->>Rank1: Load checkpoints (if any)
    
    Rank0->>Rank0: Wrap models with DDP
    Rank1->>Rank1: Wrap models with DDP
    
    Rank0->>Data: Create DistributedSampler
    Rank1->>Data: Create DistributedSampler
    
    loop For each epoch
        Rank0->>Data: Set sampler epoch
        Rank1->>Data: Set sampler epoch
        
        loop For each batch
            Rank0->>Data: Get batch subset 1
            Rank1->>Data: Get batch subset 2
            
            Rank0->>Rank0: Forward pass
            Rank1->>Rank1: Forward pass
            
            Rank0->>Rank0: Calculate loss
            Rank1->>Rank1: Calculate loss
            
            Rank0->>Rank0: Backward pass (auto-sync gradients)
            Rank1->>Rank1: Backward pass (auto-sync gradients)
            
            Rank0->>Rank0: Optimizer step
            Rank1->>Rank1: Optimizer step
        end
        
        Rank0->>Rank0: Validation (rank 0 only)
        Rank0->>Rank0: Save checkpoints (rank 0 only)
    end
```

Sources: [train.py:24-224](), [train.py:255-267]()

## Memory and Compute Utilization

Distributed training in HiFi-GAN efficiently utilizes available GPU resources by:

1. **Memory Allocation**: Each GPU holds a complete copy of the model but processes only a subset of the batch
2. **Compute Scaling**: Processing in parallel allows near-linear scaling with additional GPUs
3. **Gradient Synchronization**: Automatic synchronization through the DDP wrapper ensures model consistency
4. **I/O Optimization**: Dataset loading and pre-processing are distributed across workers to minimize bottlenecks

For extremely large training jobs, consider:
- Using multiple nodes (requires modifying the distribution configuration)
- Implementing gradient accumulation for even larger effective batch sizes
- Using mixed-precision training to reduce memory requirements

Sources: [train.py:24-62](), [train.py:255-261]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)
- [inference_e2e.py](inference_e2e.py)

</details>



This page provides a comprehensive overview of the inference process in HiFi-GAN, which allows you to generate high-fidelity audio waveforms from trained models. Inference is the production usage of HiFi-GAN after a model has been trained. For information on the training process, see [Training Process](#4).

## Overview

HiFi-GAN provides two distinct inference pipelines:

1. **Inference from WAV files** - Converts audio from one domain to another by extracting mel-spectrograms from input WAVs and generating new audio
2. **End-to-end inference from mel-spectrograms** - Directly converts pre-computed mel-spectrograms to audio waveforms

Both pipelines utilize the same Generator architecture but differ in their input processing. The HiFi-GAN inference process is designed for efficiency, capable of generating audio significantly faster than real-time, even on CPU for smaller models.

Sources: [README.md:80-99](), [inference.py](), [inference_e2e.py]()

## Inference Pipeline

```mermaid
flowchart TD
    subgraph "Inference Modes"
        direction LR
        
        subgraph "WAV-to-WAV Pipeline"
            input_wav["Input WAVs"]
            extract["Extract Mel-Spectrogram"]
            input_wav --> extract
        end
        
        subgraph "Mel-to-WAV Pipeline"
            input_mel["Input Mel-Spectrograms"]
        end
        
        extract --> generator
        input_mel --> generator
    end
    
    subgraph "Generator Processing"
        generator["Generator Model"]
        checkpoint["Checkpoint File"]
        config["Configuration File"]
        
        checkpoint --> generator
        config --> generator
    end
    
    generator --> audio["Generated Audio"]
    audio --> save["Save WAV Files"]
```

Sources: [inference.py:37-62](), [inference_e2e.py:34-57]()

## Common Components

Both inference modes share several key components:

### Generator Model

The core of the inference pipeline is the Generator model that converts mel-spectrograms to raw audio waveforms. The model is loaded from a checkpoint file that contains the trained weights.

```mermaid
flowchart LR
    subgraph "Generator Loading Process"
        checkpoint["Checkpoint File"] --> load["load_checkpoint()"]
        load --> generator["Generator Model"]
        config["config.json"] --> loadConfig["Load Configuration"]
        loadConfig --> generator
        generator --> removeNorm["Remove Weight Norm"]
    end
```

Sources: [inference.py:38-41,48](), [inference_e2e.py:35-38,45]()

### Configuration

The configuration file (`config.json`) is automatically loaded from the same directory as the checkpoint file and contains all the parameters needed for the generator, including:

- Audio processing parameters (sampling rate, FFT size, etc.)
- Model architecture specifications
- Other hyperparameters

Sources: [inference.py:74-80](), [inference_e2e.py:69-75]()

### Device Selection

Both scripts automatically select the appropriate device (CPU or GPU) based on availability:

```python
if torch.cuda.is_available():
    torch.cuda.manual_seed(h.seed)
    device = torch.device('cuda')
else:
    device = torch.device('cpu')
```

Sources: [inference.py:83-88](), [inference_e2e.py:78-83]()

## Inference from WAV Files

This mode processes audio files by first extracting mel-spectrograms from the input WAV files, then generating new audio using the trained generator.

### Process Flow

1. Load input WAV files from the specified directory
2. Normalize the audio (divide by `MAX_WAV_VALUE`)
3. Convert to mel-spectrogram using the parameters from the config file
4. Pass the mel-spectrogram through the generator
5. Convert the generated audio to the appropriate format and save as WAV

```mermaid
flowchart TD
    subgraph "Inference from WAV Files"
        load["Load WAV"] --> normalize["Normalize Audio"]
        normalize --> mel["Convert to Mel-Spectrogram"]
        mel --> generator["Generator"]
        generator --> postprocess["Scale and Convert to int16"]
        postprocess --> save["Save Generated WAV"]
    end
```

Sources: [inference.py:50-62]()

### Usage

To use inference from WAV files, place your input WAV files in the `test_files` directory (or a custom directory specified with `--input_wavs_dir`) and run:

```
python inference.py --checkpoint_file [path_to_checkpoint]
```

Sources: [README.md:80-87](), [inference.py:65-94]()

## End-to-End Inference from Mel-Spectrograms

This mode directly takes pre-computed mel-spectrograms (typically generated by text-to-speech systems like Tacotron2 or Glow-TTS) and converts them to audio waveforms.

### Process Flow

1. Load input mel-spectrograms from numpy (.npy) files
2. Pass the mel-spectrograms through the generator
3. Convert the generated audio to the appropriate format and save as WAV

```mermaid
flowchart TD
    subgraph "End-to-End Inference"
        loadMel["Load Mel-Spectrogram (.npy)"] --> generator["Generator"]
        generator --> postprocess["Scale and Convert to int16"]
        postprocess --> save["Save Generated WAV"]
    end
```

Sources: [inference_e2e.py:47-57]()

### Usage

To use end-to-end inference, place your pre-computed mel-spectrogram files (in numpy format) in the `test_mel_files` directory (or a custom directory specified with `--input_mels_dir`) and run:

```
python inference_e2e.py --checkpoint_file [path_to_checkpoint]
```

Sources: [README.md:90-99](), [inference_e2e.py:60-89]()

## Integration with Text-to-Speech Systems

HiFi-GAN can serve as a vocoder in a complete text-to-speech pipeline, replacing traditional vocoders with a higher-quality and faster alternative. The typical workflow:

1. Generate mel-spectrograms from text using a front-end model like Tacotron2 or Glow-TTS
2. Save the mel-spectrograms as numpy (.npy) files
3. Use HiFi-GAN's end-to-end inference to convert these mel-spectrograms to audio

```mermaid
flowchart LR
    subgraph "Text-to-Speech Pipeline"
        text["Text Input"] --> tts["TTS Front-end (e.g., Tacotron2)"]
        tts --> mel["Mel-Spectrogram"]
        mel --> hifigan["HiFi-GAN Generator"]
        hifigan --> audio["High-Fidelity Audio"]
    end
```

Sources: [README.md:90-99]()

## Performance Considerations

HiFi-GAN is designed for efficient inference:

- **Speed**: The V1 model can generate 22.05 kHz audio 167.9x faster than real-time on a V100 GPU
- **Quality-Efficiency Tradeoff**: Different model versions (V1, V2, V3) offer different balances of quality and efficiency
- **CPU Inference**: The smaller footprint version (V3) can generate audio 13.4x faster than real-time even on CPU

For optimal performance:
- Use GPU acceleration when available
- Choose the appropriate model version based on your quality and speed requirements
- Process batches of files rather than individual files when possible

Sources: [README.md:10-20]()

## Available Pre-trained Models

HiFi-GAN provides several pre-trained models optimized for different use cases:

| Model Name | Generator Version | Dataset | Fine-Tuned |
|------------|-------------------|---------|------------|
| LJ_V1      | V1                | LJSpeech | No |
| LJ_V2      | V2                | LJSpeech | No |
| LJ_V3      | V3                | LJSpeech | No |
| LJ_FT_T2_V1 | V1               | LJSpeech | Yes (Tacotron2) |
| LJ_FT_T2_V2 | V2               | LJSpeech | Yes (Tacotron2) |
| LJ_FT_T2_V3 | V3               | LJSpeech | Yes (Tacotron2) |
| VCTK_V1    | V1                | VCTK    | No |
| VCTK_V2    | V2                | VCTK    | No |
| VCTK_V3    | V3                | VCTK    | No |
| UNIVERSAL_V1 | V1              | Universal | No |

The fine-tuned models are specifically optimized for use with mel-spectrograms generated by Tacotron2 and are recommended for end-to-end inference with that system.

Sources: [README.md:44-61]()

For more detailed information on inference from specific file types, see [Inference from Audio Files](#5.1) and [End-to-End Inference](#5.2).

---

# Page: Inference from Audio Files

# Inference from Audio Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document explains how to use HiFi-GAN to transform existing audio files into new, high-fidelity audio outputs using a trained generator model. The process involves converting input WAV files into mel-spectrograms and then synthesizing new audio from these representations. For information about inference directly from mel-spectrograms (bypassing the initial WAV conversion step), see [End-to-End Inference](#5.2).

## Inference Workflow

The inference process for audio files in HiFi-GAN follows a straightforward pipeline from input WAV files to generated audio output.

### Inference Pipeline Diagram

```mermaid
flowchart LR
    subgraph "Input"
        wav["Input WAV Files"] --> load["load_wav()"]
    end
    
    subgraph "Processing"
        load --> norm["Normalize\n(/ MAX_WAV_VALUE)"]
        norm --> mel["get_mel()\nMel-Spectrogram Extraction"]
        cp["Checkpoint File"] --> loadcp["load_checkpoint()"]
        config["config.json"] --> loadconf["Load Configuration"]
        loadcp --> gen["Generator Model"]
        loadconf --> gen
        mel --> gen
    end
    
    subgraph "Output"
        gen --> synth["Synthesized Audio"]
        synth --> denorm["Denormalize\n(* MAX_WAV_VALUE)"]
        denorm --> saveWav["Save as WAV"]
    end
```

Sources: [inference.py:37-62](), [README.md:80-87]()

## Key Components

### Generator Model

The core component is the pre-trained Generator model that transforms mel-spectrograms into audio waveforms. The model is loaded from a checkpoint file that contains the trained weights.

### Component Relationship Diagram

```mermaid
flowchart TD
    subgraph "Inference System"
        inference["inference() function"]
        checkpoint["Checkpoint File"] --> generator["Generator Model"]
        config["config.json"] --> h["Configuration (h)"]
        h --> generator
        h --> mel["Mel-Spectrogram Generation"]
        wav["Input WAV"] --> mel
        mel --> generator
        generator --> audio["Generated Audio"]
    end
```

Sources: [inference.py:17-22](), [inference.py:37-42]()

## Usage Guide

### Command-Line Arguments

To perform inference from audio files, use the `inference.py` script with the following arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--input_wavs_dir` | 'test_files' | Directory containing input WAV files |
| `--output_dir` | 'generated_files' | Directory where generated files will be saved |
| `--checkpoint_file` | (Required) | Path to the generator checkpoint file |

Sources: [inference.py:68-72](), [README.md:82-85]()

### Step-by-Step Process

1. Place WAV files in the `test_files` directory (or a custom directory specified with `--input_wavs_dir`)
2. Run the inference script with a path to the generator checkpoint
3. Generated WAV files will be saved in the `generated_files` directory (or a custom directory specified with `--output_dir`)

### Example Command

```
python inference.py --checkpoint_file cp_hifigan/g_00100000
```

Sources: [README.md:80-87]()

## Implementation Details

### Initialization

The inference process begins by loading the configuration from the same directory as the checkpoint file. This ensures that the model is configured with the same parameters used during training.

```mermaid
flowchart TD
    start["main()"] --> parse["Parse Arguments"]
    parse --> loadConfig["Load Configuration\nfrom config.json"]
    loadConfig --> setupDevice["Set Up Device\n(CPU or CUDA)"]
    setupDevice --> runInference["Run inference()"]
```

Sources: [inference.py:65-90]()

### Audio Processing Flow

The detailed flow of audio processing within the inference function includes:

1. **Model Initialization**: Load the Generator model and its weights
2. **File Processing**: For each WAV file in the input directory:
   - Load and normalize the audio file
   - Convert to mel-spectrogram
   - Process through the generator
   - Denormalize and save the output

```mermaid
flowchart TD
    subgraph "inference() Function"
        setup["Initialize Generator"]
        loadCP["Load Checkpoint State"]
        setup --> loadCP
        loadCP --> rmNorm["Remove Weight Norm"]
        rmNorm --> process["Process Files"]
        
        subgraph "For Each WAV File"
            load["load_wav()"] --> norm["Normalize\n/MAX_WAV_VALUE"]
            norm --> mel["Convert to Mel\nget_mel()"]
            mel --> generate["Generate Audio\ny_g_hat = generator(x)"]
            generate --> denorm["Denormalize\n*MAX_WAV_VALUE"]
            denorm --> save["Save as WAV"]
        end
        
        process --> forEachFile["For Each WAV File"]
    end
```

Sources: [inference.py:37-62]()

### Key Functions

#### `load_checkpoint()`

Loads the generator weights from a checkpoint file. This function handles both CPU and CUDA device mappings.

Sources: [inference.py:17-22]()

#### `get_mel()`

Converts the audio waveform to a mel-spectrogram using parameters from the configuration.

Sources: [inference.py:25-26]()

#### `inference()`

The main function that orchestrates the entire inference process, from loading the model to generating and saving audio files.

Sources: [inference.py:37-62]()

## Relationship with Other Modules

### Dependency Diagram

```mermaid
flowchart LR
    subgraph "External Dependencies"
        torch["torch"]
        scipy["scipy.io.wavfile"]
        os["os"]
        glob["glob"]
    end
    
    subgraph "Internal Modules"
        env["env.AttrDict"]
        meldataset["meldataset\n- mel_spectrogram\n- MAX_WAV_VALUE\n- load_wav"]
        models["models.Generator"]
    end
    
    inference["inference.py"] --> torch
    inference --> scipy
    inference --> os
    inference --> glob
    inference --> env
    inference --> meldataset
    inference --> models
```

Sources: [inference.py:1-11]()

## Conclusion

The inference from audio files module provides a straightforward way to transform existing audio using a trained HiFi-GAN model. By converting input WAV files to mel-spectrograms and then regenerating audio, it allows for high-fidelity audio transformation while maintaining the content and style of the original files.

---

# Page: End-to-End Inference

# End-to-End Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference_e2e.py](inference_e2e.py)

</details>



## Purpose and Scope

This document details the end-to-end inference process in HiFi-GAN, which converts mel spectrograms directly into high-fidelity audio waveforms. Unlike inference from audio files ([Inference from Audio Files](#5.1)), which processes existing WAV files, end-to-end inference works with pre-generated mel spectrograms produced by text-to-speech front-ends like Tacotron2 or Glow-TTS, making it suitable for complete TTS pipelines. For integration with specific TTS systems, see [Integration with TTS Systems](#5.3).

The end-to-end inference workflow is implemented in the `inference_e2e.py` script, providing a streamlined path from mel-spectrograms to final audio output.

Sources: [README.md:90-99](), [inference_e2e.py]()

## End-to-End Inference Workflow

The end-to-end inference process consists of several key steps from loading mel spectrograms to generating final audio output:

```mermaid
flowchart LR
    subgraph "Input Processing"
        melFiles["Mel Spectrogram\nFiles (.npy)"] --> loadMel["Load Mel\nSpectrogram"]
        loadMel --> tensorConv["Convert to\nTorch Tensor"]
    end
    
    subgraph "Model Inference"
        cp["Checkpoint\nFile"] --> loadModel["Load Generator\nModel"]
        configJson["config.json"] --> loadModel
        tensorConv --> generator["Generator\nInference"]
        loadModel --> generator
    end
    
    subgraph "Audio Output"
        generator --> audioProc["Scale to\nMAX_WAV_VALUE"]
        audioProc --> int16Conv["Convert to\nint16"]
        int16Conv --> saveWav["Save as\nWAV file"]
    end
    
    classDef process fill:#fff,stroke:#000;
    class melFiles,loadMel,tensorConv,cp,loadModel,configJson,generator,audioProc,int16Conv,saveWav process;
```

Sources: [inference_e2e.py:34-57]()

## Implementation Details

The end-to-end inference implementation in `inference_e2e.py` follows a straightforward pipeline, centered around the `inference()` function:

```mermaid
classDiagram
    class main {
        parse_arguments()
        load_config()
        set_device()
        call_inference()
    }
    
    class inference {
        initialize_generator()
        load_checkpoint()
        process_mel_files()
        generate_audio()
        save_wav_files()
    }
    
    class Generator {
        forward()
        remove_weight_norm()
    }
    
    class load_checkpoint {
        load_state_dict()
    }
    
    main --> inference : calls
    inference --> Generator : uses
    inference --> load_checkpoint : calls
```

Sources: [inference_e2e.py:34-57](), [inference_e2e.py:60-85](), [inference_e2e.py:18-23]()

### Key Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Generator** | The neural network model that transforms mel spectrograms to audio waveforms | Loaded from checkpoint file |
| **Mel Spectrogram Processing** | Loads `.npy` files containing mel spectrograms and converts them to PyTorch tensors | `np.load()` and `torch.FloatTensor()` |
| **Audio Post-Processing** | Scales generated audio to the appropriate range and converts to integer format | Multiplies by `MAX_WAV_VALUE` and converts to `int16` |
| **Configuration** | Model parameters loaded from the `config.json` file in the checkpoint directory | Uses `AttrDict` for parameter access |

Sources: [inference_e2e.py:34-57](), [inference_e2e.py:69-75]()

## Generator Model Configuration

The generator model is configured based on parameters defined in the `config.json` file that accompanies the checkpoint. The configuration is loaded into an `AttrDict` named `h` to make all parameters accessible as attributes.

```mermaid
flowchart TD
    subgraph "Checkpoint Loading"
        cp["checkpoint_file\n(Command line arg)"] --> findConfig["Locate config.json\nin same directory"]
        findConfig --> loadConfig["Load configuration\nparameters"]
        loadConfig --> attrDict["Create AttrDict (h)\nwith parameters"]
    end
    
    subgraph "Generator Initialization"
        attrDict --> genInit["Initialize Generator\nwith parameters"]
        cp --> loadState["Load state dict\nfrom checkpoint"]
        loadState --> genWeights["Apply weights\nto Generator"]
    end
    
    subgraph "Inference Preparation"
        genWeights --> evalMode["Set Generator\nto eval mode"]
        evalMode --> removeNorm["Remove weight\nnormalization"]
    end
    
    classDef process fill:#fff,stroke:#000;
    class cp,findConfig,loadConfig,attrDict,genInit,loadState,genWeights,evalMode,removeNorm process;
```

Sources: [inference_e2e.py:34-45](), [inference_e2e.py:69-75]()

## Usage Guide

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--input_mels_dir` | Directory containing input mel spectrogram files (`.npy` format) | `test_mel_files` |
| `--output_dir` | Directory where generated WAV files will be saved | `generated_files_from_mel` |
| `--checkpoint_file` | Path to the generator checkpoint file (required) | None |

Sources: [inference_e2e.py:63-66]()

### Input and Output Format

- **Input**: Mel spectrogram files in NumPy format (`.npy`) residing in the specified input directory
- **Output**: WAV audio files with naming convention `[original_filename]_generated_e2e.wav` saved in the output directory

The output audio is scaled using `MAX_WAV_VALUE` from the `meldataset` module and converted to 16-bit integer format before saving.

Sources: [inference_e2e.py:47-56]()

## Step-by-Step Process

1. **Setup Environment**:
   - Create a directory for mel spectrograms (default: `test_mel_files`)
   - Place mel spectrogram files (`.npy` format) in this directory
   - Ensure you have a trained HiFi-GAN checkpoint file

2. **Run Inference**:
   ```
   python inference_e2e.py --checkpoint_file path/to/checkpoint_file
   ```

3. **Retrieve Generated Audio**:
   - Generated audio files will be saved in the output directory (default: `generated_files_from_mel`)
   - Files are named with the original filename plus a `_generated_e2e` suffix

Sources: [README.md:90-99](), [inference_e2e.py:60-85]()

## Performance Considerations

The end-to-end inference process is highly efficient:

- The generator is set to evaluation mode with `generator.eval()`
- Weight normalization is removed with `generator.remove_weight_norm()` for faster inference
- Inference runs with PyTorch's `torch.no_grad()` context to disable gradient computation
- The process leverages GPU acceleration when available, falling back to CPU if necessary

Sources: [inference_e2e.py:44-46](), [inference_e2e.py:77-83]()

## Integration Context

End-to-end inference serves as the final stage in a text-to-speech pipeline:

```mermaid
flowchart LR
    subgraph "Text-to-Mel Pipeline"
        text["Text Input"] --> tts["Text-to-Mel Model\n(Tacotron2, Glow-TTS, etc.)"]
        tts --> melSpec["Mel Spectrograms\n(.npy files)"]
    end
    
    subgraph "HiFi-GAN Vocoder"
        melSpec --> inferenceE2E["inference_e2e.py"]
        inferenceE2E --> generator["HiFi-GAN\nGenerator"]
        generator --> audio["High-Fidelity\nAudio Output"]
    end
    
    classDef external fill:#fff,stroke:#000,stroke-dasharray: 5 5;
    classDef internal fill:#fff,stroke:#000;
    class text,tts,melSpec external;
    class inferenceE2E,generator,audio internal;
```

Sources: [README.md:90-94](), [inference_e2e.py]()

## Error Handling

The implementation includes basic error handling:

- Verifies that the checkpoint file exists before attempting to load it
- Creates the output directory if it doesn't already exist using `os.makedirs(a.output_dir, exist_ok=True)`
- Displays progress during inference by printing the path of each generated file

Sources: [inference_e2e.py:19](), [inference_e2e.py:42](), [inference_e2e.py:57]()

---

# Page: Integration with TTS Systems

# Integration with TTS Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference_e2e.py](inference_e2e.py)

</details>



## Purpose and Scope

This document explains how to integrate HiFi-GAN as a vocoder within Text-to-Speech (TTS) systems. It covers the end-to-end inference process, fine-tuning procedures, and typical integration patterns with TTS frontends like Tacotron2 and Glow-TTS. For information about standalone inference from audio files, see [Inference from Audio Files](#5.1).

## TTS Pipeline Overview

In a complete TTS system, HiFi-GAN serves as the vocoder component, converting intermediate mel-spectrogram representations into high-fidelity audio waveforms. The pipeline typically consists of two major components: a TTS frontend that converts text to mel-spectrograms, and HiFi-GAN as the backend vocoder.

TTS Pipeline with HiFi-GAN

```mermaid
graph LR
    text["Text Input"] --> tts["TTS Frontend Model"]
    tts --> mel["Mel-Spectrogram (.npy)"]
    mel --> hifigan["HiFi-GAN Generator"]
    hifigan --> audio["Audio Waveform (.wav)"]
```

Sources: [README.md:90-99]()

## Compatible TTS Systems

HiFi-GAN can be integrated with various TTS frontend models. The repository explicitly mentions and provides pre-trained models for the following systems:

| TTS System | Compatible HiFi-GAN Models | Dataset |
|------------|----------------------------|---------|
| Tacotron2  | LJ_FT_T2_V1, LJ_FT_T2_V2, LJ_FT_T2_V3 | LJSpeech |
| Glow-TTS   | Compatible (fine-tuning recommended) | - |

Sources: [README.md:44-56]()

## End-to-End Inference Process

The integration between a TTS frontend and HiFi-GAN is facilitated by the `inference_e2e.py` script, which handles the conversion of mel-spectrograms to audio waveforms.

Code Flow in inference_e2e.py

```mermaid
graph TD
    subgraph "inference_e2e.py Implementation"
        start["main() Function"] --> init["Initialize Environment"]
        init --> load_cp["load_checkpoint() Function"]
        load_cp --> gen["Generator Model Initialization"]
        gen --> infer["inference() Function"]
        infer --> list_files["List Mel Files (os.listdir)"]
        list_files --> loop["For Each Mel File"]
        loop --> load_mel["Load Mel (np.load)"]
        load_mel --> to_tensor["Convert to Tensor (torch.FloatTensor)"]
        to_tensor --> generate["Generate Audio (generator(x))"]
        generate --> scale["Scale Audio (MAX_WAV_VALUE)"]
        scale --> convert["Convert to int16"]
        convert --> save["Save WAV (write function)"]
    end
```

Sources: [inference_e2e.py:34-57](), [inference_e2e.py:60-85]()

### Usage Instructions

To use HiFi-GAN for end-to-end TTS:

1. Generate mel-spectrograms using your TTS frontend (Tacotron2, Glow-TTS, etc.)
2. Save these mel-spectrograms as `.npy` files in a directory (default: `test_mel_files`)
3. Run the inference script:
   ```
   python inference_e2e.py --checkpoint_file [path to HiFi-GAN checkpoint]
   ```
4. Generated audio files will be saved in the output directory (default: `generated_files_from_mel`)

Sources: [README.md:90-99](), [inference_e2e.py:63-67]()

## Fine-tuning for TTS Integration

For optimal audio quality, it's recommended to fine-tune HiFi-GAN specifically for the mel-spectrograms produced by your TTS frontend. This allows the vocoder to adapt to the specific characteristics of the mel-spectrograms generated by that system.

Fine-tuning Workflow

```mermaid
graph TD
    subgraph "Fine-tuning Process"
        tts["TTS Frontend with Teacher-Forcing"] --> mel["Mel-Spectrograms (.npy)"]
        mel --> ft_dataset["ft_dataset/ Directory"]
        ft_dataset --> train["train.py with --fine_tuning Flag"]
        train --> fine_tuned["Fine-tuned HiFi-GAN Model"]
    end
    
    subgraph "Inference with Fine-tuned Model"
        text["Text Input"] --> tts_infer["TTS Frontend"]
        tts_infer --> new_mel["Mel-Spectrogram"]
        new_mel --> inference["inference_e2e.py"]
        fine_tuned --> inference
        inference --> audio["High-quality Audio"]
    end
```

Sources: [README.md:64-77]()

### Fine-tuning Steps

1. Generate mel-spectrograms using your TTS model with teacher-forcing
2. Ensure filenames match their corresponding audio files (e.g., `LJ001-0001.wav` → `LJ001-0001.npy`)
3. Create a `ft_dataset` directory and place the mel-spectrograms there
4. Run the fine-tuning command:
   ```
   python train.py --fine_tuning True --config config_v1.json
   ```

Sources: [README.md:64-77]()

## Tacotron2 Integration Example

HiFi-GAN provides pre-trained models specifically fine-tuned for Tacotron2 integration, making this a well-supported integration path.

Tacotron2 + HiFi-GAN Integration

```mermaid
graph LR
    subgraph "Tacotron2 Component"
        text["Text Input"] --> embeddings["Character Embeddings"]
        embeddings --> encoder["Tacotron2 Encoder"]
        encoder --> attention["Attention Mechanism"]
        attention --> decoder["Tacotron2 Decoder"]
        decoder --> post["Post-processing Network"]
        post --> mel["Mel-Spectrogram"]
    end
    
    subgraph "HiFi-GAN Component"
        mel --> load["Load Mel (.npy)"]
        load --> generator["Generator.forward()"]
        generator --> post_proc["Post-processing (MAX_WAV_VALUE)"]
        post_proc --> audio["Audio Waveform"]
    end
```

Sources: [README.md:44-56](), [README.md:90-99](), [inference_e2e.py:34-57]()

### Integration Steps:

1. Set up and train Tacotron2 or use a pre-trained model
2. Generate mel-spectrograms from text using Tacotron2
3. Use one of the Tacotron2-specific fine-tuned HiFi-GAN models:
   - LJ_FT_T2_V1 (highest quality)
   - LJ_FT_T2_V2 (balance of quality and speed)
   - LJ_FT_T2_V3 (fastest inference)
4. Run inference using `inference_e2e.py` to generate the final audio

Sources: [README.md:44-56]()

## Performance Considerations

When integrating HiFi-GAN with TTS systems, consider these performance characteristics:

| Model Version | Inference Speed | Quality | Resource Requirements |
|---------------|----------------|---------|----------------------|
| V1 (Standard) | 167.9× real-time (V100 GPU) | Highest | Higher GPU memory |
| V2 (Intermediate) | Between V1 and V3 | High | Moderate |
| V3 (Small footprint) | 13.4× real-time (CPU) | Good | Low (runs on CPU) |

Sources: [README.md:9-20]()

## Technical Implementation Details

The integration between TTS frontends and HiFi-GAN happens through the mel-spectrogram format. The key technical components involved are:

Generator Model Architecture

```mermaid
graph TD
    subgraph "Generator (models.py)"
        input["Input: Mel-Spectrogram"] --> initial["initial: nn.Conv1d"]
        initial --> ups["ups: nn.ConvTranspose1d Layers"]
        ups --> res["resblocks: ResBlock Modules"]
        res --> output["output: nn.Conv1d + tanh"]
        output --> waveform["Output: Audio Waveform"]
    end
```

Sources: [inference_e2e.py:34-39]()

### Key Code Elements:

1. The `Generator` class from `models.py` is the core component that transforms mel-spectrograms to audio
2. The inference process loads the generator model using `load_checkpoint()` function
3. Mel-spectrograms are loaded with `np.load()`, converted to tensors, and passed through the generator
4. Generated audio is scaled by `MAX_WAV_VALUE` and converted to 16-bit integers before saving

Sources: [inference_e2e.py:18-23](), [inference_e2e.py:47-56]()

## Troubleshooting Integration Issues

When integrating HiFi-GAN with TTS systems, these issues may arise:

1. **Mel-spectrogram Format Mismatch**: Ensure your TTS frontend generates mel-spectrograms compatible with HiFi-GAN's expected format:
   - Check the number of mel bands matches the configuration
   - Verify FFT size and hop length settings
   - Ensure consistent scaling between training and inference

2. **Audio Quality Issues**:
   - Use a model specifically fine-tuned for your TTS frontend
   - Try different model versions (V1, V2, V3)
   - Verify mel-spectrogram quality from your TTS frontend

3. **Performance Issues**:
   - For faster inference, consider using V2 or V3 models
   - The code automatically uses CUDA if available [inference_e2e.py:76-83]()
   - For deployment scenarios, the V3 model can run efficiently on CPU

Sources: [inference_e2e.py:76-83]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the pre-trained HiFi-GAN models available in the repository, their characteristics, and how to use them. For detailed information about fine-tuning these models, see [Fine-tuning Guide](#6.2). For understanding the underlying model architectures, see [Generator Models](#2.1).

## Available Pre-trained Models

HiFi-GAN provides several pre-trained generator models trained on different datasets and with different architectures. These models are ready for immediate use in speech synthesis tasks.

The pre-trained models can be downloaded from the official repository and are organized as follows:

| Model Name | Generator Version | Training Dataset | Fine-Tuned |
|------------|------------------|-----------------|------------|
| LJ_V1      | V1               | LJSpeech        | No         |
| LJ_V2      | V2               | LJSpeech        | No         |
| LJ_V3      | V3               | LJSpeech        | No         |
| LJ_FT_T2_V1| V1               | LJSpeech        | Yes (Tacotron2) |
| LJ_FT_T2_V2| V2               | LJSpeech        | Yes (Tacotron2) |
| LJ_FT_T2_V3| V3               | LJSpeech        | Yes (Tacotron2) |
| VCTK_V1    | V1               | VCTK            | No         |
| VCTK_V2    | V2               | VCTK            | No         |
| VCTK_V3    | V3               | VCTK            | No         |
| UNIVERSAL_V1| V1              | Universal       | No         |

Sources: [README.md:44-61]()

### Pre-trained Model Hierarchy

```mermaid
graph TD
    subgraph "Generator Architectures"
        V1["V1 Generator"]
        V2["V2 Generator"]
        V3["V3 Generator"]
    end
    
    subgraph "Training Datasets"
        LJ["LJSpeech Dataset"]
        VCTK["VCTK Dataset"]
        UNIV["Universal Dataset"]
    end
    
    subgraph "Pre-trained Models"
        LJ_V1["LJ_V1"]
        LJ_V2["LJ_V2"]
        LJ_V3["LJ_V3"]
        
        LJ_FT_T2_V1["LJ_FT_T2_V1"]
        LJ_FT_T2_V2["LJ_FT_T2_V2"]
        LJ_FT_T2_V3["LJ_FT_T2_V3"]
        
        VCTK_V1["VCTK_V1"]
        VCTK_V2["VCTK_V2"]
        VCTK_V3["VCTK_V3"]
        
        UNIVERSAL_V1["UNIVERSAL_V1"]
    end
    
    V1 --> LJ_V1
    V1 --> LJ_FT_T2_V1
    V1 --> VCTK_V1
    V1 --> UNIVERSAL_V1
    
    V2 --> LJ_V2
    V2 --> LJ_FT_T2_V2
    V2 --> VCTK_V2
    
    V3 --> LJ_V3
    V3 --> LJ_FT_T2_V3
    V3 --> VCTK_V3
    
    LJ --> LJ_V1
    LJ --> LJ_V2
    LJ --> LJ_V3
    LJ --> LJ_FT_T2_V1
    LJ --> LJ_FT_T2_V2
    LJ --> LJ_FT_T2_V3
    
    VCTK --> VCTK_V1
    VCTK --> VCTK_V2
    VCTK --> VCTK_V3
    
    UNIV --> UNIVERSAL_V1
    
    subgraph "Fine-tuning"
        T2["Tacotron2"]
    end
    
    T2 --> LJ_FT_T2_V1
    T2 --> LJ_FT_T2_V2
    T2 --> LJ_FT_T2_V3
```

Sources: [README.md:44-61]()

## Model Characteristics

### Generator Versions Comparison

The HiFi-GAN repository provides three generator architectures (V1, V2, and V3) with different size and performance characteristics:

1. **V1 Generator**: The largest model with the highest quality output. Offers the best audio fidelity but requires the most computational resources.

2. **V2 Generator**: A medium-sized model that provides a good balance between quality and computational efficiency.

3. **V3 Generator**: The smallest model optimized for efficiency. While it offers slightly lower audio quality than the larger versions, it's significantly faster and can run even on CPU with reasonable performance.

### Dataset-specific Models

Models are trained on different datasets to cater to various use cases:

1. **LJSpeech Models**: Optimized for single female speaker voice synthesis. Ideal for audiobook-like applications with a consistent voice.

2. **VCTK Models**: Trained on multi-speaker data, these models can handle a wider range of voice characteristics and are useful when generating speech for multiple speakers.

3. **Universal Model**: Designed as a general-purpose model that can serve as a foundation for transfer learning to new domains and speakers.

### Fine-tuned Models

Some models (LJ_FT_T2_V1, LJ_FT_T2_V2, LJ_FT_T2_V3) are fine-tuned with mel-spectrograms generated from Tacotron2. These models are specifically optimized for end-to-end speech synthesis when using Tacotron2 as the text-to-mel-spectrogram front-end.

## Model Selection Workflow

```mermaid
flowchart TD
    start["Start Model Selection"]
    
    cpu_or_gpu{"CPU or GPU \nAvailable?"}
    start --> cpu_or_gpu
    
    cpu_or_gpu -->|"GPU \n(High Resources)"| quality_priority{"Quality \nPriority?"}
    cpu_or_gpu -->|"CPU \n(Limited Resources)"| v3["Choose V3 Model"]
    
    quality_priority -->|"Highest Quality"| v1["Choose V1 Model"]
    quality_priority -->|"Balanced"| v2["Choose V2 Model"]
    
    v1 --> multi_speaker{"Multiple \nSpeakers?"}
    v2 --> multi_speaker
    v3 --> multi_speaker
    
    multi_speaker -->|"Single Speaker"| lj["LJSpeech Models"]
    multi_speaker -->|"Multiple Speakers"| vctk["VCTK Models"]
    
    lj --> tts{"Using with \nTacotron2?"}
    vctk --> use_case
    
    tts -->|"Yes"| ft["Fine-tuned Models \n(LJ_FT_T2_*)"]
    tts -->|"No"| use_case
    
    use_case{"Use Case?"}
    
    use_case -->|"Direct Use"| ready["Ready for Inference"]
    use_case -->|"Transfer Learning"| universal["Consider UNIVERSAL_V1"]
    
    universal --> ready
    ft --> ready
```

Sources: [README.md:44-62]()

## Downloading and Using Pre-trained Models

### Downloading the Models

The pre-trained models can be downloaded from the Google Drive link provided in the repository README:
```
https://drive.google.com/drive/folders/1-eEYTB5Av9jNql0WGBlRoi-WH2J7bp5Y?usp=sharing
```

Sources: [README.md:46]()

### Inference Process with Pre-trained Models

HiFi-GAN supports two main inference workflows using pre-trained models:

1. **Inference from WAV files**: Converts existing audio files to mel-spectrograms and then back to audio using the generator.
2. **End-to-end inference**: Generates audio directly from mel-spectrograms produced by text-to-speech models like Tacotron2 or Glow-TTS.

```mermaid
flowchart LR
    subgraph "Inference from WAV"
        wav["Audio WAV Files"] --> infer_wav["inference.py"]
        ckpt1["Pre-trained Model \nCheckpoint"] --> infer_wav
        infer_wav --> gen_wav["Generated Audio"]
    end
    
    subgraph "End-to-End Inference"
        mel["Mel-Spectrogram \nFiles"] --> infer_e2e["inference_e2e.py"]
        ckpt2["Pre-trained Model \nCheckpoint"] --> infer_e2e
        infer_e2e --> gen_e2e["Generated Audio"]
    end
    
    subgraph "Code Implementation Details"
        infer_wav -.-> inference["inference.py \nProcess Flow"]
        infer_e2e -.-> inference_e2e["inference_e2e.py \nProcess Flow"]
        
        inference -->|"1. Load Model"| load_model["Load Generator \nModel State"]
        inference -->|"2. Process WAV"| gen_mel["Generate Mel-Spectrogram"]
        inference -->|"3. Generate Audio"| infer["Run Generator \nInference"]
        
        inference_e2e -->|"1. Load Model"| load_model
        inference_e2e -->|"2. Load Mel"| load_mel["Load Mel-Spectrogram"]
        inference_e2e -->|"3. Generate Audio"| infer
    end
```

Sources: [README.md:80-99]()

### Example Commands

#### Inference from WAV files:
1. Create a directory named `test_files` and place your WAV files there
2. Run the following command:
   ```
   python inference.py --checkpoint_file [path_to_model_checkpoint]
   ```
3. Generated files will be saved in the `generated_files` directory

Sources: [README.md:80-87]()

#### End-to-end inference from mel-spectrograms:
1. Create a directory named `test_mel_files` and place your mel-spectrogram files there
2. Run the following command:
   ```
   python inference_e2e.py --checkpoint_file [path_to_model_checkpoint] 
   ```
3. Generated files will be saved in the `generated_files_from_mel` directory

Sources: [README.md:90-99]()

## Transfer Learning with Universal Model

The repository provides a Universal V1 model that includes discriminator weights specifically designed for transfer learning to other datasets. This model serves as an excellent starting point for adapting HiFi-GAN to new domains or speakers.

To use the Universal model for transfer learning:

1. Download the UNIVERSAL_V1 model checkpoint
2. Follow the fine-tuning process described in the [Fine-tuning Guide](#6.2)
3. Use your target dataset for the fine-tuning process

When fine-tuning from the Universal model, you typically need less training data and fewer iterations to achieve good quality results compared to training from scratch.

Sources: [README.md:61-62](), [README.md:64-77]()

## Performance Considerations

When selecting a pre-trained model, consider these performance characteristics:

- **V1 models**: Highest quality but most resource-intensive (~167.9x faster than real-time on V100 GPU)
- **V2 models**: Balanced quality and performance
- **V3 models**: Optimized for efficiency (~13.4x faster than real-time on CPU)

The fine-tuned models (LJ_FT_T2_*) provide optimized performance when used with Tacotron2-generated mel-spectrograms, resulting in better audio quality for end-to-end speech synthesis.

Sources: [README.md:16-20]()

---

# Page: Model Comparison

# Model Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config_v1.json](config_v1.json)
- [config_v2.json](config_v2.json)
- [config_v3.json](config_v3.json)

</details>



This page provides a technical comparison of the different HiFi-GAN model versions (V1, V2, and V3), including their architectural configurations, resource requirements, and performance characteristics. For detailed information about the general model architecture, see [Model Architecture](#2). For instructions on training these models, see [Training Process](#4).

## Model Versions Overview

HiFi-GAN offers three different model configurations (V1, V2, and V3), each implementing the same core concept but with different architectural parameters that affect model size, inference speed, and audio quality.

```mermaid
flowchart LR
    subgraph "HiFi-GAN Models"
        V1["V1: Largest model
            Highest quality
            512 initial channels"]
        V2["V2: Smallest model
            Reduced quality
            128 initial channels"]
        V3["V3: Medium size
            Different ResBlock type
            256 initial channels"]
    end
    
    V1 --- V2 --- V3
```

Sources: [README.md:44-59](), [config_v1.json](), [config_v2.json](), [config_v3.json]()

## Configuration Comparison

The three model versions differ primarily in their configuration parameters as defined in their respective JSON configuration files.

| Parameter | V1 | V2 | V3 |
|-----------|----|----|----| 
| ResBlock Type | 1 | 1 | 2 |
| Upsample Rates | [8,8,2,2] | [8,8,2,2] | [8,8,4] |
| Upsample Kernel Sizes | [16,16,4,4] | [16,16,4,4] | [16,16,8] |
| Upsample Initial Channel | 512 | 128 | 256 |
| ResBlock Kernel Sizes | [3,7,11] | [3,7,11] | [3,5,7] |
| ResBlock Dilation Sizes | [[1,3,5], [1,3,5], [1,3,5]] | [[1,3,5], [1,3,5], [1,3,5]] | [[1,2], [2,6], [3,12]] |

The key differences include:

1. **V1 vs V2**: Both use the same ResBlock type and upsampling architecture, but V2 has significantly fewer initial channels (128 vs 512), resulting in a much smaller model.

2. **V3 vs V1/V2**: V3 uses a different ResBlock type (type 2), has a different upsampling structure with only 3 layers instead of 4, and uses different kernel sizes and dilation patterns in its ResBlocks.

Sources: [config_v1.json:1-37](), [config_v2.json:1-37](), [config_v3.json:1-37]()

## Architectural Differences

```mermaid
flowchart TD
    subgraph "Generator Architecture Comparison"
        subgraph "V1 Generator"
            v1_in["Mel-Spectrogram Input"] --> v1_conv["Initial Conv"]
            v1_conv --> v1_up["Upsample Layers [8,8,2,2]"]
            v1_up --> v1_res["ResBlock Stack (Type 1)
                              Initial Channels: 512
                              Kernels: [3,7,11]
                              Dilations: [[1,3,5], [1,3,5], [1,3,5]]"]
            v1_res --> v1_out["Audio Output"]
        end
        
        subgraph "V2 Generator"
            v2_in["Mel-Spectrogram Input"] --> v2_conv["Initial Conv"]
            v2_conv --> v2_up["Upsample Layers [8,8,2,2]"]
            v2_up --> v2_res["ResBlock Stack (Type 1)
                              Initial Channels: 128
                              Kernels: [3,7,11]
                              Dilations: [[1,3,5], [1,3,5], [1,3,5]]"]
            v2_res --> v2_out["Audio Output"]
        end
        
        subgraph "V3 Generator"
            v3_in["Mel-Spectrogram Input"] --> v3_conv["Initial Conv"]
            v3_conv --> v3_up["Upsample Layers [8,8,4]"]
            v3_up --> v3_res["ResBlock Stack (Type 2)
                              Initial Channels: 256
                              Kernels: [3,5,7]
                              Dilations: [[1,2], [2,6], [3,12]]"]
            v3_res --> v3_out["Audio Output"]
        end
    end
```

Sources: [config_v1.json:11-15](), [config_v2.json:11-15](), [config_v3.json:11-15]()

## Performance Characteristics

According to the project documentation, HiFi-GAN achieves different performance levels depending on the model version:

1. **High-fidelity synthesis speed**: The paper reports that HiFi-GAN can generate 22.05 kHz audio 167.9 times faster than real-time on a single V100 GPU.

2. **Small footprint version**: A smaller version (likely V3 or V2) can generate samples 13.4 times faster than real-time on CPU with comparable quality to autoregressive models.

```mermaid
graph LR
    subgraph "Inference Performance Comparison"
        V1["V1: Largest model
            Highest audio quality
            High GPU requirements"]
        
        V2["V2: Smallest model
            Reduced parameter count
            Faster inference"]
        
        V3["V3: Small footprint
            CPU-friendly design
            13.4x realtime on CPU"]
    end
    
    V1 -->|"Trade quality for speed"| V2 -->|"Trade architecture for CPU performance"| V3
```

Sources: [README.md:10-20]()

## Available Pre-trained Models

HiFi-GAN provides pre-trained models for all three versions with different characteristics and training datasets:

| Model | Generator Version | Dataset | Fine-Tuned |
|-------|-------------------|---------|------------|
| LJ_V1 | V1 | LJSpeech | No |
| LJ_V2 | V2 | LJSpeech | No |
| LJ_V3 | V3 | LJSpeech | No |
| LJ_FT_T2_V1 | V1 | LJSpeech | Yes (Tacotron2) |
| LJ_FT_T2_V2 | V2 | LJSpeech | Yes (Tacotron2) |
| LJ_FT_T2_V3 | V3 | LJSpeech | Yes (Tacotron2) |
| VCTK_V1 | V1 | VCTK | No |
| VCTK_V2 | V2 | VCTK | No |
| VCTK_V3 | V3 | VCTK | No |
| UNIVERSAL_V1 | V1 | Universal | No |

The UNIVERSAL_V1 model includes discriminator weights and is designed as a base for transfer learning to other datasets.

Sources: [README.md:44-62]()

## Usage Considerations

When selecting a HiFi-GAN model version, consider these technical factors:

1. **Computational Resources**:
   - V1: Requires more GPU memory and computational power
   - V2: Requires significantly less GPU memory (approximately 1/4 of V1)
   - V3: Optimized for CPU inference with different ResBlock architecture

2. **Integration with Text-to-Speech Systems**:
   - For integration with Tacotron2 or other TTS systems, the fine-tuned models (LJ_FT_T2_*) are specifically optimized

3. **Transfer Learning**:
   - For adapting to new datasets, the UNIVERSAL_V1 model provides a starting point with discriminator weights

```mermaid
flowchart TB
    start["Choose HiFi-GAN Model"] --> q1{"CPU or GPU?"}
    q1 -->|"CPU"| cpu["V3 Model
                       (CPU Optimized)"]
    q1 -->|"GPU"| q2{"Memory Constraints?"}
    q2 -->|"Low Memory"| v2["V2 Model
                            (128 initial channels)"]
    q2 -->|"High Memory"| v1["V1 Model
                             (512 initial channels)"]
    v1 --> q3{"TTS Integration?"}
    v2 --> q3
    cpu --> q3
    q3 -->|"Yes"| ft["Use Fine-Tuned Models
                      (LJ_FT_T2_*)"]
    q3 -->|"No"| base["Use Base Models
                       (LJ_*, VCTK_*)"]
    q3 -->|"Custom Dataset"| uni["Start from UNIVERSAL_V1"]
```

Sources: [README.md:44-62](), [README.md:64-77]()

## Training Configuration Differences

All three model versions use the same training hyperparameters despite their architectural differences:

| Parameter | All Versions |
|-----------|-------------|
| Batch Size | 16 |
| Learning Rate | 0.0002 |
| Adam β1 | 0.8 |
| Adam β2 | 0.99 |
| LR Decay | 0.999 |
| Segment Size | 8192 |
| Audio Sampling Rate | 22050 Hz |
| Mel Spectrogram Bins | 80 |

To train a specific version, you select the corresponding configuration file:

```
python train.py --config config_v1.json  # For V1
python train.py --config config_v2.json  # For V2
python train.py --config config_v3.json  # For V3
```

Sources: [config_v1.json:3-9](), [config_v2.json:3-9](), [config_v3.json:3-9](), [README.md:34-36]()

## Validation Performance

The README includes a validation loss graph for the V1 model during training, suggesting that the model converges effectively:

![validation loss](./validation_loss.png)

For fine-tuning any of these models on your own datasets, see [Fine-tuning Guide](#6.2).

Sources: [README.md:41-42](), [README.md:64-77]()

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

This guide provides detailed instructions for fine-tuning pre-trained HiFi-GAN models on new datasets. Fine-tuning allows you to adapt an existing HiFi-GAN vocoder to work optimally with different datasets or with outputs from specific text-to-speech (TTS) front-end models like Tacotron2. 

The document covers the entire fine-tuning workflow including data preparation, configuration, training, and best practices. For general training from scratch, see [Training Process](#4).

## Fine-tuning Overview

Fine-tuning in HiFi-GAN involves training a pre-trained model on a new dataset of mel-spectrograms, typically generated from a TTS system. This process helps the vocoder better adapt to the specific characteristics of the target TTS system's output.

```mermaid
flowchart LR
    subgraph "Preparation Stage"
        tts["TTS Model\n(e.g. Tacotron2)"] --> |"Generate mels\nw/ teacher forcing"| mels["Mel-Spectrograms\n(.npy files)"]
        audio["Audio Files\n(.wav)"] --- tts
        mels --> |"Place in ft_dataset/"| dataset["Fine-tuning Dataset"]
    end
    
    subgraph "Fine-tuning Stage"
        cp["Pre-trained\nCheckpoint"] --> |"Load weights"| model["HiFi-GAN Model"]
        dataset --> model
        model --> |"Fine-tune"| finetuned["Fine-tuned Model"]
    end
    
    subgraph "Integration Stage"
        tts_inf["TTS Inference"] --> mel_inf["Generated Mel"]
        mel_inf --> finetuned
        finetuned --> |"Generate audio"| output["High-quality\nAudio Output"]
    end
```

Sources: [README.md:64-77](), [train.py:239-244]()

## Prerequisites

Before starting the fine-tuning process, ensure you have:

1. A pre-trained HiFi-GAN model checkpoint
2. Python 3.6+ and PyTorch installed
3. The target TTS system (e.g., Tacotron2) to generate mel-spectrograms
4. Audio dataset for fine-tuning

You can download pre-trained models provided by the authors:

| Model Name | Generator Version | Dataset | Already Fine-Tuned? |
|------------|-------------------|---------|---------------------|
| LJ_V1      | V1                | LJSpeech| No                  |
| LJ_V2      | V2                | LJSpeech| No                  |
| LJ_V3      | V3                | LJSpeech| No                  |
| LJ_FT_T2_V1| V1                | LJSpeech| Yes (Tacotron2)     |
| UNIVERSAL_V1| V1               | Universal| No                 |

Sources: [README.md:44-62]()

## Data Preparation

The first step in fine-tuning is preparing your dataset of mel-spectrograms.

### 1. Generating Mel-Spectrograms

Generate mel-spectrograms using your TTS front-end (like Tacotron2) with teacher-forcing. The teacher-forcing approach ensures the mel-spectrograms match the ground truth audio as closely as possible.

```mermaid
flowchart LR
    subgraph "Mel-Spectrogram Generation"
        audio["Audio File\nLJ001-0001.wav"] --> tts["TTS Model\nw/ Teacher Forcing"]
        text["Text Transcript"] --> tts
        tts --> mel["Mel-Spectrogram\nLJ001-0001.npy"]
    end
```

### 2. File Naming Convention

Each generated mel-spectrogram file must have the same base name as its corresponding audio file, but with a `.npy` extension.

Examples:
- Audio file: `LJ001-0001.wav`
- Mel-spectrogram file: `LJ001-0001.npy`

### 3. Creating the Fine-tuning Dataset Directory

Create a directory named `ft_dataset` (default) and place all your generated mel-spectrogram files in it:

```
project_root/
├── ft_dataset/
│   ├── LJ001-0001.npy
│   ├── LJ001-0002.npy
│   └── ...
```

Sources: [README.md:65-71](), [train.py:234]()

## Starting the Fine-tuning Process

### Loading Pre-trained Weights

When fine-tuning is enabled, the training process automatically scans the checkpoint directory for existing generator and discriminator weights, loads them, and continues training from there.

```mermaid
flowchart TD
    subgraph "Checkpoint Loading Process"
        start["Start Fine-tuning"] --> scan["Scan Checkpoint Directory"]
        scan --> |"Find checkpoints"| load["Load Weights\n- Generator\n- Discriminators\n- Optimizers"]
        load --> initialize["Initialize Model\nwith Pre-trained Weights"]
        initialize --> train["Begin Training Loop"]
    end
```

Sources: [train.py:41-56]()

### Running the Fine-tuning Command

To start fine-tuning, run:

```
python train.py --fine_tuning True --config config_v1.json --checkpoint_path path_to_checkpoints
```

Key command-line parameters:
- `--fine_tuning`: Set to `True` to enable fine-tuning mode
- `--config`: Specifies which configuration file to use (v1, v2, or v3)
- `--checkpoint_path`: Directory containing model checkpoints
- `--input_mels_dir`: Directory containing mel-spectrograms (default: `ft_dataset`)

Sources: [README.md:73-77](), [train.py:232-245]()

## Configuration Options for Fine-tuning

The fine-tuning process uses the same configuration files as regular training. You can choose between different generator architectures (V1, V2, or V3) by selecting the appropriate configuration file.

Important configuration parameters for fine-tuning:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `batch_size` | Number of samples per batch | 16 (may need adjustment for your GPU) |
| `learning_rate` | Learning rate for the optimizer | 0.0002 (consider lowering for fine-tuning) |
| `adam_b1`, `adam_b2` | Beta parameters for Adam optimizer | 0.8, 0.99 |
| `lr_decay` | Learning rate decay factor | 0.999 |
| `segment_size` | Audio segment length for training | 8192 |
| `num_workers` | Number of data loading workers | 4 |

During fine-tuning, you may want to:
1. Use a lower learning rate than for training from scratch
2. Reduce the number of training epochs
3. Adjust the validation interval to monitor progress more frequently

Sources: [train.py:63-72](), [train.py:246-253]()

## Model Architecture During Fine-tuning

During fine-tuning, the complete HiFi-GAN architecture is loaded and trained:

```mermaid
flowchart TD
    subgraph "HiFi-GAN Architecture"
        mel["Input Mel-Spectrogram"] --> generator["Generator\n(V1, V2, or V3)"]
        generator --> audio["Generated Audio"]
        
        subgraph "Discriminators"
            audio --> mpd["MultiPeriodDiscriminator"]
            audio --> msd["MultiScaleDiscriminator"]
        end
        
        mpd --> loss["Total Loss"]
        msd --> loss
        audio --> mel_spec["Mel-Spectrogram\nTransformation"]
        mel_spec --> mel_loss["Mel-Spectrogram Loss"]
        mel_loss --> loss
        loss --> generator
    end
```

The entire model is fine-tuned using multiple loss components:
1. Mel-spectrogram L1 loss
2. Adversarial losses from both discriminators
3. Feature matching losses

Sources: [train.py:32-35](), [train.py:142-154]()

## Monitoring Fine-tuning Progress

The fine-tuning process provides several ways to monitor progress:

1. **Console output**: Shows generator loss, mel-spectrogram error, and training speed at regular intervals
2. **TensorBoard logs**: Visualize training and validation losses, as well as audio samples
3. **Checkpoints**: Saved at regular intervals (default: every 5000 steps)

Key metrics to monitor:
- Mel-spectrogram error (should decrease)
- Generator and discriminator losses
- Audio quality of generated samples

The system automatically saves checkpoints during fine-tuning, which can be found in the checkpoint directory.

Sources: [train.py:159-216](), [train.py:241-243]()

## Using a Fine-tuned Model for Inference

After fine-tuning, you can use the model for inference by:

1. For mel-spectrograms from your TTS system:
   ```
   python inference_e2e.py --checkpoint_file path_to_finetuned_checkpoint
   ```

2. For direct audio-to-audio conversion:
   ```
   python inference.py --checkpoint_file path_to_finetuned_checkpoint
   ```

The fine-tuned model will typically work best with mel-spectrograms generated by the same TTS system it was fine-tuned on.

```mermaid
flowchart LR
    subgraph "End-to-End TTS with Fine-tuned HiFi-GAN"
        text["Input Text"] --> tts["TTS Front-end\n(e.g. Tacotron2)"]
        tts --> mel["Mel-Spectrogram"]
        mel --> hifigan["Fine-tuned HiFi-GAN"]
        hifigan --> audio["High-quality Audio"]
    end
```

Sources: [README.md:80-99]()

## Best Practices for Fine-tuning

1. **Dataset preparation**:
   - Ensure mel-spectrograms are generated with teacher-forcing
   - Match audio and mel-spectrogram file names exactly
   - Use a representative subset of your target domain

2. **Training parameters**:
   - Start with a lower learning rate (0.0001 or lower)
   - Monitor validation loss closely to prevent overfitting
   - Use early stopping if validation loss plateaus

3. **Model selection**:
   - For higher quality: Use V1 generator (more parameters)
   - For faster inference: Use V2 or V3 generators
   - For general purpose: Consider starting with the UNIVERSAL_V1 model

4. **Evaluation**:
   - Regularly listen to generated samples
   - Compare against the original pre-trained model
   - Test with challenging examples from your domain

Sources: [README.md:44-62](), [train.py:241-243]()

## Troubleshooting

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| High validation loss | Learning rate too high | Reduce learning rate |
| Model not improving | Incompatible mel-spectrogram format | Ensure mel parameters match config file |
| Out of memory errors | Batch size too large | Reduce batch size |
| Artifacts in generated audio | Insufficient fine-tuning | Train for more epochs or adjust discriminator weights |
| Poor quality on new speakers | Dataset not diverse enough | Include more speakers in fine-tuning dataset |

## Conclusion

Fine-tuning a HiFi-GAN vocoder allows you to optimize its performance for specific datasets or TTS front-ends. By following this guide, you can prepare your data correctly, configure the fine-tuning process, and monitor training to achieve optimal results.

For integrating your fine-tuned model with text-to-speech systems, see [Integration with TTS Systems](#5.3).

Sources: [README.md:64-77](), [train.py:224-267]()

---

# Page: Contributing to HiFi-GAN

# Contributing to HiFi-GAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides guidelines for contributing to the HiFi-GAN project, a GAN-based model for efficient and high-fidelity speech synthesis. It covers development environment setup, code structure, contribution workflow, and coding standards. For an overview of the full system, see [HiFi-GAN Overview](#1).

## Development Environment Setup

Before you can contribute to HiFi-GAN, you need to set up your development environment:

1. **Prerequisites**:
   - Python 3.6 or higher
   - CUDA-capable GPU (for training)
   - Git

2. **Clone the Repository**:
   ```
   git clone https://github.com/jik876/hifi-gan.git
   cd hifi-gan
   ```

3. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   ```

4. **Prepare Datasets**:
   - For training and testing, download the LJ Speech dataset
   - Extract and move all WAV files to `LJSpeech-1.1/wavs`

Sources: [README.md:25-30]()

## Code Structure

### HiFi-GAN Component Diagram

```mermaid
graph TD
    subgraph "ModelComponents"
        gen["Generator"]
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
    end
    
    subgraph "DataProcessing"
        mel["MelDataset"]
        spec["mel_spectrogram"]
    end
    
    subgraph "Execution"
        train["train.py"]
        infwav["inference.py"]
        infmel["inference_e2e.py"]
    end
    
    subgraph "Configuration"
        config["config_v*.json"]
    end
    
    config --> gen
    config --> mpd
    config --> msd
    config --> train
    
    mel --> train
    spec --> mel
    
    gen --> train
    mpd --> train
    msd --> train
    
    gen --> infwav
    gen --> infmel
```

Sources: [models.py](), [meldataset.py](), [train.py](), [inference.py](), [inference_e2e.py]()

### Key Files and Their Purposes

| File | Purpose |
|------|---------|
| `models.py` | Defines Generator (V1, V2, V3) and Discriminator architectures |
| `meldataset.py` | Handles loading and preprocessing of audio data |
| `train.py` | Implements the training loop, loss calculation, and optimization |
| `inference.py` | Converts WAV files to new WAV outputs using a trained model |
| `inference_e2e.py` | Generates WAV files from mel-spectrograms |
| `utils.py` | Contains utility functions for audio processing |
| `config_v*.json` | Configuration files for different model versions |

For more detailed information about the project structure, see [Project Structure](#1.2).

## Code Components in Detail

### Generator-Discriminator Relationship

```mermaid
graph TD
    subgraph "CodeEntities"
        genv1["Generator_v1"]
        genv2["Generator_v2"]
        genv3["Generator_v3"]
        resblock["ResBlock"]
        mpd["MultiPeriodDiscriminator"]
        msd["MultiScaleDiscriminator"]
        pdiscr["PeriodDiscriminator"]
        sdisc["ScaleDiscriminator"]
        featmatch["feature_matching_loss"]
        adversarial["generator_adv_loss"]
    end
    
    resblock --> genv1
    resblock --> genv2
    resblock --> genv3
    
    pdiscr --> mpd
    sdisc --> msd
    
    genv1 --- mpd
    genv1 --- msd
    genv2 --- mpd
    genv2 --- msd
    genv3 --- mpd
    genv3 --- msd
    
    mpd --> featmatch
    msd --> featmatch
    mpd --> adversarial
    msd --> adversarial
```

Sources: [models.py](), [train.py]()

## Contribution Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    subgraph "Setup"
        fork["Fork Repository"]
        clone["Clone Locally"]
    end
    
    subgraph "Development"
        update["Update Local Main"]
        branch["Create Feature Branch"]
        code["Implement Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
    end
    
    subgraph "Submission"
        push["Push to Fork"]
        pr["Create Pull Request"]
        review["Address Review Feedback"]
        merge["Merge to Main"]
    end
    
    fork --> clone
    clone --> update
    update --> branch
    branch --> code
    code --> test
    test --> |"Pass"| commit
    test --> |"Fail"| code
    commit --> push
    push --> pr
    pr --> review
    review --> |"Changes Needed"| code
    review --> |"Approved"| merge
```

Sources: [README.md]()

### Steps to Contribute

1. **Fork the Repository**:
   - Click the "Fork" button on the HiFi-GAN GitHub repository

2. **Clone Your Fork**:
   ```
   git clone https://github.com/YOUR-USERNAME/hifi-gan.git
   cd hifi-gan
   ```

3. **Keep Your Fork Updated**:
   ```
   git remote add upstream https://github.com/jik876/hifi-gan.git
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

4. **Create a Feature Branch**:
   ```
   git checkout -b feature-name
   ```

5. **Make Your Changes**:
   - Implement your feature or fix
   - Follow the coding guidelines
   - Add or update tests as needed

6. **Test Your Changes**:
   - Run existing training/inference scripts to ensure functionality
   - Test your new functionality

7. **Commit Your Changes**:
   ```
   git add .
   git commit -m "Description of changes"
   ```

8. **Push to Your Fork**:
   ```
   git push origin feature-name
   ```

9. **Create a Pull Request**:
   - Go to the original HiFi-GAN repository
   - Click "New Pull Request"
   - Select "compare across forks"
   - Select your fork and branch

10. **Address Review Feedback**:
    - Make any requested changes
    - Push additional commits to the same branch

## Coding Guidelines

When contributing to HiFi-GAN, please follow these guidelines to maintain code quality and consistency:

### Code Style
- Follow PEP 8 conventions for Python code
- Use meaningful variable and function names
- Keep functions focused and not too long
- Use comments to explain complex logic

### Documentation
- Add docstrings to all functions and classes
- Include parameter descriptions and return value explanations
- Comment complex algorithms or implementations
- Update the README.md if your changes affect usage instructions

### Testing
- Test your changes with different model versions (V1, V2, V3)
- For model changes, test both training and inference
- For dataset changes, test with different audio formats/sampling rates

### Commit Messages
- Use clear, concise commit messages
- Start with a short summary line (50 chars or less)
- Reference issue numbers if applicable (e.g., "Fixes #123")

### Pull Requests
- Keep changes focused on a single concern
- Provide a clear description of the changes and their purpose
- Link to any related issues

## Areas for Contribution

There are several areas where contributions to HiFi-GAN are welcome:

### Model Improvements
- Enhancing generator or discriminator architectures
- Optimizing performance or reducing computational requirements
- Adding support for new audio formats or sampling rates

### Training Enhancements
- Improving training stability
- Reducing training time
- Adding support for new datasets

### Inference Optimization
- Accelerating inference speed
- Reducing memory usage
- Adding quantization support

### Documentation
- Improving code documentation
- Enhancing the README and wiki
- Adding tutorials or examples

### Testing
- Adding more comprehensive tests
- Implementing benchmarks
- Creating test datasets

## License Information

HiFi-GAN is released under the MIT License. By contributing to the project, you agree to license your contributions under the same license.

Key points of the MIT License:
- You can freely use, modify, distribute, and sell the code
- You must include the original copyright notice and license text
- The software is provided "as is" without warranty

Sources: [LICENSE:1-21]()

## Getting Help

If you need help with your contribution, you can:
- Review the existing codebase for examples
- Check the [Model Architecture](#2) documentation
- Review the training process in [Training Process](#4)
- For inference-related contributions, see [Inference](#5)

Remember that HiFi-GAN is designed to efficiently generate high-fidelity speech while maintaining fast sampling speed, so contributions that maintain or improve these qualities are particularly welcome.

Sources: [README.md:9-20]()