<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangXInFD/SpeechTokenizer · page 6 Usage Examples · fetched 2026-12-09 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)
- [samples/example_input.wav](samples/example_input.wav)
- [scripts/train_example.py](scripts/train_example.py)
- [scripts/train_example.sh](scripts/train_example.sh)

</details>



This page provides practical examples of using the SpeechTokenizer system for both inference and training tasks. It demonstrates the key workflows and code patterns needed to work with the SpeechTokenizer model, including audio encoding/decoding and model training procedures.

For detailed API documentation of the core classes, see [SpeechTokenizer API](#7.1) and [Training API](#7.2). For configuration options, see [Configuration](#5).

## Overview

The SpeechTokenizer system supports two primary usage patterns:

1. **Inference**: Loading a pre-trained model and using it to encode audio into discrete tokens and decode tokens back to audio
2. **Training**: Training a new SpeechTokenizer model or continuing training from checkpoints using adversarial training with multiple discriminators

The system provides both programmatic APIs and command-line scripts for these workflows.

Sources: [example.py:1-83](), [scripts/train_example.py:1-26](), [scripts/train_example.sh:1-15]()

## Inference Workflow

The inference process involves loading a pre-trained model, preprocessing audio, encoding to tokens, and optionally decoding back to audio.

```mermaid
graph TB
    subgraph "Model Loading"
        CONFIG["config.json"]
        CHECKPOINT["SpeechTokenizer.pt"]
        LOAD_METHOD["SpeechTokenizer.load_from_checkpoint()"]
    end
    
    subgraph "Audio Processing"
        INPUT_AUDIO["Input Audio File"]
        TORCHAUDIO["torchaudio.load()"]
        RESAMPLE["Resample Transform"]
        MONO["Monophonic Conversion"]
        PREPROCESSED["Preprocessed Waveform"]
    end
    
    subgraph "Token Generation"
        ENCODE_METHOD["model.encode()"]
        RVQ_CODES["RVQ Codes (n_q, B, T)"]
        RVQ_1["RVQ_1: Semantic Tokens"]
        RVQ_SUPP["RVQ_supplement: Timbre Tokens"]
    end
    
    subgraph "Audio Reconstruction"
        DECODE_METHOD["model.decode()"]
        OUTPUT_AUDIO["Reconstructed Audio"]
        SAVE_WAV["write() to .wav file"]
    end
    
    CONFIG --> LOAD_METHOD
    CHECKPOINT --> LOAD_METHOD
    LOAD_METHOD --> MODEL["SpeechTokenizer Model"]
    
    INPUT_AUDIO --> TORCHAUDIO
    TORCHAUDIO --> RESAMPLE
    RESAMPLE --> MONO
    MONO --> PREPROCESSED
    
    MODEL --> ENCODE_METHOD
    PREPROCESSED --> ENCODE_METHOD
    ENCODE_METHOD --> RVQ_CODES
    RVQ_CODES --> RVQ_1
    RVQ_CODES --> RVQ_SUPP
    
    RVQ_1 --> DECODE_METHOD
    RVQ_SUPP --> DECODE_METHOD
    MODEL --> DECODE_METHOD
    DECODE_METHOD --> OUTPUT_AUDIO
    OUTPUT_AUDIO --> SAVE_WAV
```

**Key Inference Components:**
- `SpeechTokenizer.load_from_checkpoint()`: Static method for loading pre-trained models
- `model.encode()`: Converts audio waveform to discrete RVQ codes
- `model.decode()`: Reconstructs audio from RVQ codes
- Semantic tokens (`RVQ_1`): First quantizer layer containing content information
- Timbre tokens (`RVQ_supplement`): Remaining quantizer layers with voice characteristics

Sources: [example.py:44-82]()

## Training Workflow

The training process uses adversarial training with multiple discriminators and various loss functions to train the SpeechTokenizer model.

```mermaid
graph TB
    subgraph "Configuration"
        CONFIG_FILE["spt_base_cfg.json"]
        JSON_LOAD["json.load()"]
        CFG_DICT["Configuration Dictionary"]
    end
    
    subgraph "Model Initialization"
        GENERATOR["SpeechTokenizer(cfg)"]
        MPD["MultiPeriodDiscriminator()"]
        MSD["MultiScaleDiscriminator()"]
        MSTFTD["MultiScaleSTFTDiscriminator(32)"]
        DISC_DICT["discriminators dict"]
    end
    
    subgraph "Training Setup"
        TRAINER["SpeechTokenizerTrainer"]
        TRAIN_METHOD["trainer.train()"]
        CONTINUE_METHOD["trainer.continue_train()"]
    end
    
    subgraph "Execution Environment"
        ACCELERATE["accelerate launch"]
        CUDA_DEVICES["CUDA_VISIBLE_DEVICES"]
        DISTRIBUTED["Multi-GPU Training"]
    end
    
    CONFIG_FILE --> JSON_LOAD
    JSON_LOAD --> CFG_DICT
    
    CFG_DICT --> GENERATOR
    GENERATOR --> TRAINER
    
    MPD --> DISC_DICT
    MSD --> DISC_DICT
    MSTFTD --> DISC_DICT
    DISC_DICT --> TRAINER
    
    CFG_DICT --> TRAINER
    
    TRAINER --> TRAIN_METHOD
    TRAINER --> CONTINUE_METHOD
    
    ACCELERATE --> DISTRIBUTED
    CUDA_DEVICES --> DISTRIBUTED
    DISTRIBUTED --> TRAIN_METHOD
    DISTRIBUTED --> CONTINUE_METHOD
```

**Key Training Components:**
- `SpeechTokenizer`: Generator model initialized from configuration
- `MultiPeriodDiscriminator`: Analyzes temporal patterns at different periods
- `MultiScaleDiscriminator`: Multi-resolution discriminator for different scales
- `MultiScaleSTFTDiscriminator`: Frequency domain discriminator using STFT
- `SpeechTokenizerTrainer`: Orchestrates the adversarial training process

Sources: [scripts/train_example.py:16-26](), [scripts/train_example.sh:13-15]()

## Basic Code Examples

### Inference Example

```python
# Load pre-trained model
model = SpeechTokenizer.load_from_checkpoint(config_path, ckpt_path)
model.eval()

# Process audio
wav, sr = torchaudio.load(speech_file)
wav = resample_and_convert_to_mono(wav, sr, model.sample_rate)

# Encode to tokens
with torch.no_grad():
    codes = model.encode(wav)  # Shape: (n_q, B, T)

# Separate semantic and timbre tokens
RVQ_1 = codes[:1, :, :]  # Semantic tokens
RVQ_supplement = codes[1:, :, :]  # Timbre tokens

# Decode back to audio
wav_out = model.decode(torch.cat([RVQ_1, RVQ_supplement], axis=0))
```

### Training Example

```python
# Load configuration
with open(config_file) as f:
    cfg = json.load(f)

# Initialize models
generator = SpeechTokenizer(cfg)
discriminators = {
    'mpd': MultiPeriodDiscriminator(),
    'msd': MultiScaleDiscriminator(), 
    'mstftd': MultiScaleSTFTDiscriminator(32)
}

# Create trainer
trainer = SpeechTokenizerTrainer(
    generator=generator,
    discriminators=discriminators,
    cfg=cfg
)

# Start training
trainer.train()  # or trainer.continue_train()
```

Sources: [example.py:44-77](), [scripts/train_example.py:13-26]()

## Command Line Usage

### Training with Distributed Setup

The training script supports distributed training using `accelerate`:

```bash
CUDA_VISIBLE_DEVICES=1,2,6,7 accelerate launch scripts/train_example.py \
    --config config/spt_base_cfg.json \
    --continue_train
```

**Key Parameters:**
- `--config`: Path to JSON configuration file
- `--continue_train`: Flag to resume training from checkpoints
- `CUDA_VISIBLE_DEVICES`: Specify GPU devices for training

Sources: [scripts/train_example.sh:13-15](), [scripts/train_example.py:10-12]()

## Detailed Examples

For comprehensive examples with full code implementations:

- **Inference workflows**: See [Inference Example](#6.1) for complete audio processing pipelines
- **Training procedures**: See [Training Example](#6.2) for detailed training setup and execution

These child pages provide step-by-step walkthroughs with complete code examples and explanations of each component in the workflow.

Sources: [example.py:1-83](), [scripts/train_example.py:1-26]()

---

