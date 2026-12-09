<!-- source: DeepWiki mcp.deepwiki.com · repo jishengpeng/WavTokenizer · page 3 Usage Guide · fetched 2026-12-09 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive instructions for using WavTokenizer, an efficient acoustic discrete codec tokenizer designed for audio language modeling. It covers installation, inference with pre-trained models, and how to train your own models. For an overview of the system architecture, see [System Architecture](#2).

## Table of Contents
- [Installation](#installation)
- [Using Pre-trained Models for Inference](#using-pre-trained-models-for-inference)
- [Training New Models](#training-new-models)
- [Available Model Variants](#available-model-variants)

## Installation

Setting up WavTokenizer requires Python 3.9 and several dependencies. Follow these steps to get started:

1. Create a new Conda environment:
   ```bash
   conda create -n wavtokenizer python=3.9
   conda activate wavtokenizer
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

The requirements include PyTorch 2.0.0, torchaudio 2.0.1, and several other libraries for audio processing and machine learning.

Sources: [README.md:38-46](), [requirements.txt:1-18]()

## Using Pre-trained Models for Inference

WavTokenizer supports three main inference workflows: audio reconstruction, discrete code generation, and code-to-audio reconstruction.

### Workflow Diagram

```mermaid
flowchart LR
    Audio["Raw Audio\n(.wav file)"] --> |"convert_audio()"| ProcessedAudio["Processed Audio\n(24kHz, mono)"]
    ProcessedAudio --> |"wavtokenizer.encode_infer()"| Node["Features & Discrete Codes"]
    Node --> |"wavtokenizer.decode()"| ReconstructedAudio["Reconstructed Audio"]
    Node --> DiscreteCodes["Discrete Codes\n(for LLMs)"]
    DiscreteCodes --> |"wavtokenizer.codes_to_features()"| Features["Feature Representations"]
    Features --> |"wavtokenizer.decode()"| ReconstructedAudio2["Reconstructed Audio\nfrom Codes"]
```

Sources: [README.md:48-112]()

### Model Loading

First, initialize the WavTokenizer model from a config file and checkpoint:

```python
from decoder.pretrained import WavTokenizer
import torch

# Choose device (CPU or GPU)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Load model from checkpoint
config_path = "./configs/your_config.yaml"
model_path = "./your_model.ckpt"
wavtokenizer = WavTokenizer.from_pretrained0802(config_path, model_path)
wavtokenizer = wavtokenizer.to(device)
```

### Workflow 1: Audio Reconstruction

To encode audio and then decode it back:

```python
from encoder.utils import convert_audio
import torchaudio

# Load and process audio
wav, sr = torchaudio.load("your_audio.wav")
wav = convert_audio(wav, sr, 24000, 1)  # Convert to 24kHz mono
bandwidth_id = torch.tensor([0])
wav = wav.to(device)

# Encode and decode
features, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)

# Save reconstructed audio
torchaudio.save("reconstructed_audio.wav", audio_out, sample_rate=24000, 
                encoding='PCM_S', bits_per_sample=16)
```

### Workflow 2: Generating Discrete Codes

To extract just the discrete codes from audio (e.g., for use with language models):

```python
from encoder.utils import convert_audio
import torchaudio

# Load and process audio
wav, sr = torchaudio.load("your_audio.wav")
wav = convert_audio(wav, sr, 24000, 1)
bandwidth_id = torch.tensor([0])
wav = wav.to(device)

# Extract discrete codes
_, discrete_code = wavtokenizer.encode_infer(wav, bandwidth_id=bandwidth_id)
print(discrete_code)  # These tokens can be used for language modeling
```

### Workflow 3: Audio Reconstruction from Codes

To reconstruct audio directly from discrete codes:

```python
# Assuming you have audio_tokens from a language model or stored from previous extraction
# audio_tokens should have shape [n_q, 1, t] or [n_q, t] where:
# - n_q: number of quantizers
# - t: sequence length

# Convert codes to features
features = wavtokenizer.codes_to_features(audio_tokens)
bandwidth_id = torch.tensor([0])

# Decode features to audio
audio_out = wavtokenizer.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:48-112]()

## Training New Models

Training your own WavTokenizer model involves three main steps: preparing the dataset, configuring the training parameters, and running the training process.

### Training Workflow

```mermaid
flowchart TD
    A["Audio Dataset"] --> B["Data Preparation\n(demo.txt format)"]
    B --> C["Configuration\n(YAML file)"]
    C --> D["Training Script\n(train.py)"]
    D --> E["Trained Model"]
    
    subgraph "Configuration Parameters"
        F["batch_size"]
        G["filelist_path"]
        H["save_dir"]
        I["device"]
    end
    
    C --- F & G & H & I
```

Sources: [README.md:127-147]()

### Step 1: Prepare Training Dataset

Prepare your audio dataset in a format similar to the demo file:

```
# Format your data list in a text file like ./data/demo.txt
# Each line typically contains a path to an audio file and possibly metadata
```

### Step 2: Configure Training Parameters

Create or modify a YAML configuration file (e.g., `./configs/your_config.yaml`) with the following parameters:

```yaml
# Essential parameters to set in your config file
data:
  batch_size: 16  # Adjust based on your GPU memory
  filelist_path: "./data/your_dataset.txt"  # Path to your prepared dataset file

trainer:
  save_dir: "./checkpoints"  # Directory to save model checkpoints
  device: "cuda:0"  # GPU device to use
```

Other parameters in the configuration file control model architecture, learning rates, loss functions, etc.

### Step 3: Start Training

Run the training script with your configuration:

```bash
cd ./WavTokenizer
python train.py fit --config ./configs/your_config.yaml
```

The training uses PyTorch Lightning, which provides features like automatic checkpointing, logging, and distributed training. For more detailed customization of the training pipeline, refer to the [PyTorch Lightning documentation](https://lightning.ai/docs/pytorch/stable/).

Sources: [README.md:127-147]()

## Available Model Variants

WavTokenizer offers several pre-trained models with different capabilities and token rates. The model naming convention follows: `WavTokenizer-{size}-{frame_length}-{sample_rate}-{codebook_size}`.

### Model Comparison

| Model | HuggingFace Link | Token Rate | Domain | Training Data |
|-------|-----------------|------------|--------|--------------|
| WavTokenizer-small-600-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_600_24k_4096.ckpt) | 40 tokens/s | Speech | LibriTTS |
| WavTokenizer-small-320-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer/blob/main/WavTokenizer_small_320_24k_4096.ckpt) | 75 tokens/s | Speech | LibriTTS |
| WavTokenizer-medium-320-24k-4096 | [🤗 Link](https://huggingface.co/collections/novateur/wavtokenizer-medium-large-66de94b6fd7d68a2933e4fc0) | 75 tokens/s | Speech, Audio, Music | 10,000 hours |
| WavTokenizer-large-600-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer-large-unify-40token) | 40 tokens/s | Speech, Audio, Music | 80,000 hours |
| WavTokenizer-large-320-24k-4096 | [🤗 Link](https://huggingface.co/novateur/WavTokenizer-large-speech-75token) | 75 tokens/s | Speech, Audio, Music | 80,000 hours |

### Model Selection Guide

```mermaid
flowchart TD
    Start["Choose a Model"] --> Q1{"What's your priority?"}
    Q1 -->|"Token Efficiency"| Q2{"40 tokens/s"}
    Q1 -->|"Temporal Resolution"| Q3{"75 tokens/s"}
    
    Q2 --> Q4{"Domain?"}
    Q3 --> Q5{"Domain?"}
    
    Q4 -->|"Speech only"| M1["WavTokenizer-small-600-24k-4096"]
    Q4 -->|"Multi-domain"| M2["WavTokenizer-large-600-24k-4096"]
    
    Q5 -->|"Speech only"| M3["WavTokenizer-small-320-24k-4096"]
    Q5 -->|"Multi-domain (smaller)"| M4["WavTokenizer-medium-320-24k-4096"]
    Q5 -->|"Multi-domain (larger)"| M5["WavTokenizer-large-320-24k-4096"]
```

### Model Selection Considerations:

1. **Token Rate**:
   - 40 tokens/s models (frame length 600) offer more efficient representation
   - 75 tokens/s models (frame length 320) provide higher temporal resolution

2. **Model Size**:
   - Small models work well for speech but have limited cross-domain capabilities
   - Medium models offer a good balance between quality and computational requirements
   - Large models provide the best quality across all domains but require more computational resources

3. **Domain Coverage**:
   - Speech-only models are optimized for human speech
   - Multi-domain models can handle speech, music, and general audio

Sources: [README.md:114-124]()

## Conclusion

This guide covered the basic usage of WavTokenizer, including installation, inference with pre-trained models, and training new models. The system provides a flexible framework for representing audio with discrete tokens at low token rates while maintaining good reconstruction quality.

For more detailed information on the system architecture and technical implementation, refer to [System Architecture](#2) and [Technical Details](#4).

---

