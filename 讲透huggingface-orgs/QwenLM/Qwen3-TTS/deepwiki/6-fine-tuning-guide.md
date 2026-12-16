<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 6 Fine-tuning Guide · fetched 2026-11-18 -->

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/README.md](finetuning/README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)

</details>



This document provides an overview of the fine-tuning system for Qwen3-TTS Base models. Fine-tuning enables you to create custom speaker voices from your own audio data, transforming a Base model checkpoint into a CustomVoice model with a dedicated speaker ID.

**Scope:** This guide covers single-speaker fine-tuning for `Qwen3-TTS-12Hz-1.7B-Base` and `Qwen3-TTS-12Hz-0.6B-Base` models only [finetuning/README.md:1-10](). Multi-speaker fine-tuning is not currently supported.

**Related pages:**
- For detailed data preparation steps, see [Data Preparation](#6.1)
- For training process details, see [Training Process](#6.2)
- For using fine-tuned models, see [Using Fine-tuned Models](#6.3)

## Overview

Fine-tuning a Base model involves training the model on speaker-specific audio data to create a new speaker identity that can be reliably invoked via a speaker ID. The process consists of four stages: preparing training data in JSONL format, extracting audio codes using the tokenizer, training the model with speaker embedding extraction, and loading the resulting CustomVoice checkpoint.

### Fine-tuning Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Data"
        RawJSON["train_raw.jsonl<br/>{audio, text, ref_audio}"]
    end
    
    subgraph "Stage 1: Data Preparation"
        PrepScript["prepare_data.py"]
        Tokenizer["Qwen3TTSTokenizer.encode()"]
        PrepJSON["train_with_codes.jsonl<br/>{audio, text, ref_audio, audio_codes}"]
    end
    
    subgraph "Stage 2: Training"
        SFTScript["sft_12hz.py"]
        BaseModel["Qwen3-TTS-12Hz-Base<br/>Pre-trained Checkpoint"]
        TTSDataset["TTSDataset<br/>Batch Loading"]
        TrainLoop["Training Loop<br/>speaker_encoder()<br/>talker.forward()<br/>code_predictor.forward_sub_talker()"]
        Checkpoint["checkpoint-epoch-N"]
    end
    
    subgraph "Stage 3: Model Conversion"
        ConfigUpdate["Update config.json<br/>tts_model_type: 'custom_voice'<br/>spk_id: {speaker_name: 3000}"]
        WeightUpdate["Update model.safetensors<br/>codec_embedding[3000] = speaker_emb"]
        CustomModel["CustomVoice Checkpoint"]
    end
    
    subgraph "Stage 4: Inference"
        LoadModel["Qwen3TTSModel.from_pretrained()"]
        Generate["generate_custom_voice()<br/>speaker='speaker_name'"]
        Output["Audio Output"]
    end
    
    RawJSON --> PrepScript
    PrepScript --> Tokenizer
    Tokenizer --> PrepJSON
    
    PrepJSON --> SFTScript
    BaseModel --> SFTScript
    SFTScript --> TTSDataset
    TTSDataset --> TrainLoop
    TrainLoop --> Checkpoint
    
    Checkpoint --> ConfigUpdate
    Checkpoint --> WeightUpdate
    ConfigUpdate --> CustomModel
    WeightUpdate --> CustomModel
    
    CustomModel --> LoadModel
    LoadModel --> Generate
    Generate --> Output
```

**Sources:** [finetuning/README.md:1-121](), [finetuning/prepare_data.py:1-72](), [finetuning/sft_12hz.py:1-162]()

The fine-tuning system modifies only the talker model weights while freezing the speaker encoder [finetuning/sft_12hz.py:82-113](). The trained speaker embedding is embedded directly into the `codec_embedding` layer at index 3000, eliminating the need for runtime speaker encoding during inference [finetuning/sft_12hz.py:155-156]().

## System Requirements

The fine-tuning system requires:

| Component | Requirement |
|-----------|-------------|
| **Python Package** | `qwen-tts` installed via pip [finetuning/README.md:3]() |
| **GPU Memory** | Sufficient for model size (1.7B or 0.6B) + batch processing |
| **PyTorch** | Compatible version with `torch.bfloat16` support [finetuning/sft_12hz.py:50]() |
| **Dependencies** | `accelerate`, `transformers`, `safetensors`, `flash-attn` [finetuning/sft_12hz.py:22-28]() |

**Sources:** [finetuning/README.md:1-10](), [finetuning/sft_12hz.py:22-28]()

## Fine-tuning Workflow

The complete workflow consists of four sequential stages, each handled by specific scripts and components:

### Workflow Components and Scripts

```mermaid
graph LR
    subgraph "prepare_data.py"
        PD_ArgParser["argparse.ArgumentParser<br/>device, tokenizer_model_path<br/>input_jsonl, output_jsonl"]
        PD_Tokenizer["Qwen3TTSTokenizer.from_pretrained()"]
        PD_Encode["tokenizer_12hz.encode()<br/>batch_audios"]
        PD_Output["Write output_jsonl<br/>with audio_codes"]
    end
    
    subgraph "sft_12hz.py"
        SFT_ArgParser["argparse.ArgumentParser<br/>init_model_path, output_model_path<br/>train_jsonl, batch_size<br/>lr, num_epochs, speaker_name"]
        SFT_Model["Qwen3TTSModel.from_pretrained()"]
        SFT_Dataset["TTSDataset<br/>collate_fn"]
        SFT_Train["Training Loop<br/>model.speaker_encoder()<br/>model.talker()<br/>model.talker.forward_sub_talker_finetune()"]
        SFT_Save["Save Checkpoint<br/>config.json update<br/>model.safetensors"]
    end
    
    subgraph "Inference"
        INF_Load["Qwen3TTSModel.from_pretrained()<br/>checkpoint-epoch-N"]
        INF_Gen["generate_custom_voice()<br/>speaker=speaker_name"]
    end
    
    PD_ArgParser --> PD_Tokenizer
    PD_Tokenizer --> PD_Encode
    PD_Encode --> PD_Output
    
    PD_Output --> SFT_ArgParser
    SFT_ArgParser --> SFT_Model
    SFT_Model --> SFT_Dataset
    SFT_Dataset --> SFT_Train
    SFT_Train --> SFT_Save
    
    SFT_Save --> INF_Load
    INF_Load --> INF_Gen
```

**Sources:** [finetuning/prepare_data.py:24-72](), [finetuning/sft_12hz.py:31-162]()

### Stage 1: Input Data Format

Training data must be provided as a JSONL file where each line contains a JSON object with three required fields [finetuning/README.md:12-20]():

| Field | Type | Description |
|-------|------|-------------|
| `audio` | string | Path to target training audio file (WAV format) |
| `text` | string | Transcript corresponding to the audio |
| `ref_audio` | string | Path to reference speaker audio (WAV format) |

**Important:** Using the same `ref_audio` file for all samples is strongly recommended for speaker consistency [finetuning/README.md:26-28](). For details, see [Data Preparation](#6.1).

**Sources:** [finetuning/README.md:12-29]()

### Stage 2: Audio Code Extraction

The `prepare_data.py` script uses `Qwen3TTSTokenizer` to encode audio files and extract discrete audio codes [finetuning/prepare_data.py:32-54](). This preprocessing step is essential because the training loop requires pre-computed audio codes rather than raw audio. For details, see [Data Preparation](#6.1).

**Key operations in prepare_data.py:**
- [prepare_data.py:32-35](): Load `Qwen3TTSTokenizer.from_pretrained()`.
- [prepare_data.py:43-54](): Batch audio files for efficient encoding (batch size 32).
- [prepare_data.py:49](): Call `tokenizer_12hz.encode(batch_audios)` to extract audio codes.

**Sources:** [finetuning/README.md:31-41](), [finetuning/prepare_data.py:1-72]()

### Stage 3: Training Execution

The `sft_12hz.py` script orchestrates the fine-tuning process using the Hugging Face `accelerate` library [finetuning/sft_12hz.py:44](). For details, see [Training Process](#6.2).

**Training parameters [finetuning/sft_12hz.py:34-42]():**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `init_model_path` | Qwen/Qwen3-TTS-12Hz-1.7B-Base | Pre-trained Base model path |
| `output_model_path` | output | Directory for checkpoint storage |
| `train_jsonl` | (required) | Path to prepared JSONL with audio_codes |
| `batch_size` | 2 | Training batch size per device |
| `lr` | 2e-5 | Learning rate for AdamW optimizer |
| `num_epochs` | 3 | Number of training epochs |
| `speaker_name` | speaker_test | Name for the custom speaker ID |

**Sources:** [finetuning/README.md:44-63](), [finetuning/sft_12hz.py:34-42]()

### Stage 4: Using Fine-tuned Models

After training, checkpoints are saved as `checkpoint-epoch-N` directories [finetuning/README.md:59-63](). Each checkpoint is a complete CustomVoice model that can be loaded directly with `Qwen3TTSModel.from_pretrained()`. For details, see [Using Fine-tuned Models](#6.3).

**Sources:** [finetuning/README.md:66-86]()

## Training Architecture Details

### Forward Pass and Loss Computation

The training loop in [sft_12hz.py:70-113]() performs several key operations per batch, including speaker embedding extraction via `model.speaker_encoder()` [finetuning/sft_12hz.py:82](), injection of the embedding into the talker's input [finetuning/sft_12hz.py:91](), and computation of a combined loss using `forward_sub_talker_finetune` [finetuning/sft_12hz.py:111-113]().

**Sources:** [finetuning/sft_12hz.py:70-122]()

### Checkpoint Structure Transformation

After each epoch, `sft_12hz.py` saves a checkpoint converted from Base format to CustomVoice format by updating the `config.json` [finetuning/sft_12hz.py:130-145]() and modifying the `model.safetensors` to include the trained speaker embedding at index 3000 [finetuning/sft_12hz.py:155-158]().

**Sources:** [finetuning/sft_12hz.py:126-158]()

## One-Click Shell Script

A complete example script for automated fine-tuning is provided in [finetuning/README.md:90-121](). This script automates the entire workflow from raw data to trained checkpoint.

**Sources:** [finetuning/README.md:88-121]()

---

