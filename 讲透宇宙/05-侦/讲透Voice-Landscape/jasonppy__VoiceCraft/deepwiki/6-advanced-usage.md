<!-- source: DeepWiki mcp.deepwiki.com · repo jasonppy/VoiceCraft · page 6 Advanced Usage · fetched 2026-12-09 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [data/phonemize_encodec_encode_hf.py](data/phonemize_encodec_encode_hf.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)
- [z_scripts/e830M.sh](z_scripts/e830M.sh)

</details>



This page covers advanced topics for power users and developers who want to extend VoiceCraft's capabilities, fine-tune models for specific use cases, or troubleshoot complex issues. For basic usage information, refer to the [Getting Started](#2) section, and for standard workflows, see [Working with VoiceCraft](#5).

## Training and Fine-tuning

VoiceCraft allows training new models or fine-tuning existing ones for improved performance in specific domains or languages.

### Training Pipeline Overview

The training process involves several components that work together to train the neural codec language model.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        RawAudio["Raw Audio"]
        Transcripts["Text Transcripts"]
        AudioTokenizer["Encodec Audio Tokenizer"]
        TextTokenizer["Phoneme Tokenizer"]
    end

    subgraph "Training Loop"
        Trainer["Trainer Class"]
        Model["VoiceCraft Model"]
        Optimizer["ScaledAdam/AdamW Optimizer"]
        LRScheduler["Learning Rate Scheduler"]
    end

    subgraph "Evaluation and Checkpointing"
        Metrics["Loss & Accuracy Metrics"]
        Validation["Validation Set Evaluation"]
        Checkpoint["Model Checkpointing"]
    end

    RawAudio --> AudioTokenizer
    Transcripts --> TextTokenizer
    AudioTokenizer --> |"Audio Tokens"| Trainer
    TextTokenizer --> |"Phoneme Tokens"| Trainer
    
    Trainer --> Model
    Model --> Optimizer
    Optimizer --> LRScheduler
    LRScheduler --> Trainer
    
    Trainer --> Metrics
    Metrics --> Validation
    Validation --> Checkpoint
    Checkpoint --> |"Save Best Model"| Trainer
```

Sources: [models/voicecraft.py:90-573](), [steps/trainer.py:21-468]()

### Data Preparation

Before training, you need to prepare your data by generating audio tokens and phoneme representations:

1. **Audio Tokenization**: Convert audio files into discrete tokens using EnCodec
2. **Text Phonemization**: Convert text transcripts into phoneme sequences

The script `data/phonemize_encodec_encode_hf.py` handles this process:

```mermaid
flowchart LR
    subgraph "Audio Processing"
        Audio["Audio Files"] --> EnCodec["EnCodec Model"]
        EnCodec --> AudioTokens["Discrete Audio Tokens"]
    end

    subgraph "Text Processing"
        Text["Text Transcripts"] --> Phonemizer["Text Tokenizer"]
        Phonemizer --> Phonemes["Phoneme Sequences"]
    end

    AudioTokens --> |".txt files"| CodeDir["encodec_16khz_4codebooks/"]
    Phonemes --> |".txt files"| PhnDir["phonemes/"]
    
    CodeDir --> TrainData["Prepared Training Data"]
    PhnDir --> TrainData
```

Sources: [data/phonemize_encodec_encode_hf.py:1-207]()

To prepare your own dataset, run:

```bash
python data/phonemize_encodec_encode_hf.py \
    --dataset_size xl \
    --download_to /path/to/dataset \
    --save_dir /path/to/save \
    --encodec_model_path /path/to/encodec/checkpoint.th \
    --n_workers 4
```

### Training Configuration

VoiceCraft training is highly configurable with numerous parameters that control model architecture, optimization, and training dynamics. The following table lists key parameters:

| Parameter Category | Key Parameters | Description |
|--------------------|----------------|-------------|
| **Model Architecture** | `d_model`, `nhead`, `num_decoder_layers` | Controls model size and complexity |
| **Tokenization** | `n_codebooks`, `audio_vocab_size`, `text_vocab_size` | Configuration for audio and text tokens |
| **Optimization** | `optimizer_name`, `lr`, `warmup_fraction` | Training optimization settings |
| **Training Process** | `gradient_accumulation_steps`, `val_every_n_steps` | Batch size and evaluation frequency |
| **Masking Strategy** | `mask_len_min`, `mask_len_max`, `mask_sample_dist` | Controls the masked span prediction task |

An example training script for an 830M parameter model is shown below:

```bash
torchrun --nproc_per_node=4 \
../main.py \
--d_model 2048 \
--nhead 16 \
--num_decoder_layers 16 \
--lr 0.05 \
--optimizer_name "ScaledAdam" \
--n_codebooks 4 \
--dataset gigaspeech \
--max_num_tokens 100000 \
--gradient_accumulation_steps 26 \
...
```

Sources: [z_scripts/e830M.sh:1-71]()

### Distributed Training

VoiceCraft uses PyTorch's Distributed Data Parallel (DDP) for multi-GPU training. The `Trainer` class handles:

1. Distributing model across GPUs
2. Gradient synchronization
3. Mixed precision training with automatic mixed precision (AMP)
4. Dynamic batch sizing based on sequence lengths
5. Checkpointing and evaluation

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        Init["Initialize Process Group"]
        DataParallel["DistributedDataParallel Model"]
        DynamicBatch["Dynamic Batch Sampler"]
        GradientAccum["Gradient Accumulation"]
        AMP["Automatic Mixed Precision"]
    end

    subgraph "Per-Iteration Process"
        Forward["Forward Pass"]
        Loss["Loss Calculation"]
        Backward["Backward Pass"]
        Optimize["Optimizer Step"]
        LRUpdate["LR Scheduler Update"]
    end

    Init --> DataParallel
    DataParallel --> DynamicBatch
    DynamicBatch --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> |"After accumulation steps"| Optimize
    Optimize --> LRUpdate
    GradientAccum --> Backward
    AMP --> Forward
```

Sources: [steps/trainer.py:55-196]()

## Performance Optimization

### Inference Parameters Tuning

VoiceCraft's generation quality and speed can be optimized through several parameters in the `inference` method.

```mermaid
flowchart LR
    subgraph "Generation Parameters"
        TopK["top_k: Integer \n Controls diversity"]
        TopP["top_p: Float \n Nucleus sampling"]
        Temp["temperature: Float \n Output randomness"]
        StopRep["stop_repetition: Integer \n Prevents loops"]
        KVCache["kvcache: Integer \n Enables caching"]
    end

    subgraph "Inference Process"
        Sampling["Sampling Logic"]
        Generation["Token Generation"]
        DecodingLoop["Autoregressive Decoding"]
    end

    TopK --> Sampling
    TopP --> Sampling
    Temp --> Sampling
    Sampling --> Generation
    StopRep --> DecodingLoop
    KVCache --> DecodingLoop
    Generation --> DecodingLoop
```

Sources: [models/voicecraft.py:561-800]()

Key inference parameters include:

| Parameter | Description | Optimization Notes |
|-----------|-------------|-------------------|
| `top_k` | The number of highest probability tokens to keep | Higher values (10-50) increase diversity |
| `top_p` | Nucleus sampling threshold | Lower values (0.8-0.95) increase coherence |
| `temperature` | Controls randomness in sampling | Lower values (0.6-0.9) for deterministic output |
| `stop_repetition` | Prevents repetitive patterns | Set to 3-5 to avoid loops |
| `kvcache` | Enables key-value caching | Set to 1 for faster sequential generation |

Example usage:

```python
audio_output = model.inference(
    x=text_tokens,
    x_lens=text_tokens_length,
    y=prompt_tokens,
    mask_interval=mask_intervals,
    top_k=40,
    top_p=0.9,
    temperature=0.8,
    stop_repetition=4,
    kvcache=1
)
```

### Memory Optimization Techniques

For handling longer inputs or generating extended outputs, several memory optimization techniques can be employed:

1. **Key-Value Caching**: Reuse computed attention keys and values for previously generated tokens
2. **Chunking**: Process long sequences in chunks for TTS or editing
3. **Gradient Checkpointing**: Use during training to trade compute for memory
4. **Mixed Precision**: Use FP16 for faster computation with lower memory usage

```mermaid
flowchart TD
    subgraph "Long-Form Generation"
        Split["Split Text Into Chunks"]
        ChunkProcess["Process Each Chunk"]
        Concat["Concatenate Results"]
    end

    subgraph "Memory Optimization"
        KVCache["Key-Value Caching"]
        BatchSize["Reduce Batch Size"]
        SplitAudio["Split Long Audio"]
        MixedPrecision["Use Mixed Precision"]
    end

    Split --> ChunkProcess
    ChunkProcess --> |"Apply KV caching"| KVCache
    ChunkProcess --> Concat
    
    MemIssue["Memory Issues"] --> BatchSize
    MemIssue --> SplitAudio
    MemIssue --> MixedPrecision
```

### Quantization and Export

For deployment in resource-constrained environments, consider:

1. **Int8 Quantization**: Convert model weights to 8-bit integers
2. **ONNX Export**: Convert model to ONNX format for faster inference
3. **TorchScript**: Compile model for optimized execution

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| **Out of Memory** | Too large batch size or sequence length | Reduce `batch_size` or process in chunks |
| | | Reduce `max_len` parameter in encoding |
| **Low Quality Output** | Sub-optimal sampling parameters | Adjust `top_k`, `top_p`, and `temperature` |
| | Poor voice prompt | Use a higher-quality, clearly articulated prompt |
| **Repetitive Output** | Model stuck in a loop | Enable `stop_repetition` |
| | Poor sampling parameters | Increase `temperature` to add randomness |
| **Slow Inference** | KV cache not enabled | Set `kvcache=1` |
| | Too many codebooks being processed | Use a smaller model variant |
| **Silence or Noise** | Alignment issues | Check the alignment of text and audio |
| | Special tokens mishandling | Ensure silence tokens are properly handled |

Sources: [models/voicecraft.py:706-713]()

### Debugging Training Issues

When debugging training issues, check:

1. **Loss Divergence**: If loss becomes NaN, decrease learning rate or apply gradient clipping
2. **Overfitting**: Monitor validation loss vs. training loss
3. **Gradient Explosion**: Check for spikes in gradients using learning rate warmup
4. **Early Stopping**: Use early stopping if validation loss plateaus

```mermaid
flowchart TD
    subgraph "Training Issue Detection"
        NaNLoss["NaN Loss \n models/voicecraft.py"]
        LossDivergence["Loss Divergence \n steps/trainer.py"]
        GradExplosion["Gradient Explosion"]
        Overfitting["Validation Loss Increases"]
    end

    subgraph "Solutions"
        ReduceLR["Reduce Learning Rate"]
        GradClip["Apply Gradient Clipping"]
        EarlyStop["Enable Early Stopping"]
        RegularizeMore["Increase Regularization"]
    end

    NaNLoss --> |"Check for"| LossDivergence
    LossDivergence --> ReduceLR
    GradExplosion --> GradClip
    Overfitting --> EarlyStop
    Overfitting --> RegularizeMore
```

Sources: [steps/trainer.py:181-184]()

### Unexpected Behavior Diagnosis

For unexpected model behavior:

1. **Audio Token Issues**: Check if silence tokens are being properly handled
2. **Alignment Problems**: Verify word alignment quality from Whisper/MFA
3. **Voice Prompt Selection**: Choose clear, well-articulated sections for voice prompts
4. **Masking Strategy**: Adjust masking parameters for different editing tasks

```mermaid
flowchart TD
    subgraph "Inference Debugging"
        Diagnose["Diagnose Issue Type"]
        AudioCheck["Check Audio Tokens"]
        AlignCheck["Verify Alignment"]
        PromptCheck["Evaluate Voice Prompt"]
        MaskCheck["Review Mask Intervals"]
    end

    Diagnose --> AudioCheck
    Diagnose --> AlignCheck
    Diagnose --> PromptCheck
    Diagnose --> MaskCheck
    
    AudioCheck --> |"Verify"| SilenceTokens["Silence Tokens Handling"]
    AlignCheck --> |"Use"| BetterAlignment["Improve WhisperX Alignment"]
    PromptCheck --> |"Select"| ClearPrompts["Clear, Well-articulated Prompts"]
    MaskCheck --> |"Adjust"| MaskParams["Mask Length Parameters"]
```

By understanding and applying these advanced usage techniques, you can maximize VoiceCraft's potential for your specific use cases while avoiding common pitfalls.

---

