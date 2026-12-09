<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/audiolm-pytorch · page 4 Installation and Usage · fetched 2026-12-09 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and using the AudioLM PyTorch implementation. It covers package installation, component setup, model training, and audio generation. For information about the architecture and underlying theory, see [Architecture](#2).

## Installation

AudioLM PyTorch can be installed directly from PyPI using pip:

```bash
pip install audiolm-pytorch
```

This command installs the package and its dependencies as specified in the setup.py file.

Sources: [setup.py:1-49]()

### Dependencies

The package requires several dependencies that are automatically installed:

| Category | Dependencies |
|----------|-------------|
| Core | PyTorch (>=2.1), Torchaudio, Transformers |
| Acceleration | Accelerate (>=0.24.0) |
| Audio Processing | Encodec, Fairseq |
| Attention Mechanisms | gateloop-transformer, hyper-connections, local-attention |
| Vector Quantization | vector-quantize-pytorch (>=1.19.3) |
| Training & Utilities | wandb, pytorch-warmup, tqdm, scikit-learn, beartype |

Sources: [setup.py:21-40]()

## System Components and Usage Flow

The following diagram illustrates the typical workflow for using AudioLM PyTorch, from installation to audio generation:

```mermaid
flowchart TD
    subgraph "Setup"
        Install["pip install audiolm-pytorch"] --> ComponentSetup["Initialize Components"]
    end
    
    subgraph "Components Setup"
        ComponentSetup --> SetupCodec["Setup Audio Codec\n(SoundStream/EncodecWrapper)"]
        ComponentSetup --> SetupFeatureExtractor["Setup Feature Extractor\n(HubertWithKmeans/FairseqVQWav2Vec)"]
    end
    
    subgraph "Training Pipeline"
        SetupCodec --> TrainCodec["Train SoundStream\n(if using SoundStream)"]
        TrainCodec --> TrainSem["Train SemanticTransformer"]
        SetupFeatureExtractor --> TrainSem
        TrainSem --> TrainCoarse["Train CoarseTransformer"]
        TrainCodec --> TrainCoarse
        TrainCoarse --> TrainFine["Train FineTransformer"]
        TrainCodec --> TrainFine
    end
    
    subgraph "Generation"
        TrainSem --> InitAudioLM["Initialize AudioLM"]
        TrainCoarse --> InitAudioLM
        TrainFine --> InitAudioLM
        SetupFeatureExtractor --> InitAudioLM
        SetupCodec --> InitAudioLM
        InitAudioLM --> GenerateAudio["Generate Audio\n(with or without conditioning)"]
    end
```

Sources: [README.md:45-276]()

## Audio Codecs

AudioLM requires an audio codec to convert between raw audio and discrete tokens. You have two options:

### Using EncodecWrapper (Pre-trained Codec)

The EncodecWrapper provides a quick way to start with a pre-trained 24kHz Encodec model:

```python
from audiolm_pytorch import EncodecWrapper
encodec = EncodecWrapper()
```

Sources: [README.md:56-60]()

### Training a SoundStream Model

For a custom codec more aligned with the original AudioLM paper, you can train your own SoundStream model:

```mermaid
classDiagram
    class SoundStream {
        +codebook_size
        +rq_num_quantizers
        +rq_groups
        +use_lookup_free_quantizer
        +use_finite_scalar_quantizer
        +attn_window_size
        +attn_depth
        +tokenize()
        +decode_from_codebook_indices()
    }
    
    class SoundStreamTrainer {
        +soundstream
        +folder
        +batch_size
        +grad_accum_every
        +data_max_length_seconds
        +num_train_steps
        +train()
        +wandb_tracker()
    }
    
    SoundStreamTrainer --> SoundStream : "trains"
```

SoundStream configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| codebook_size | Size of the codebook | 4096 |
| rq_num_quantizers | Number of quantizers for residual vector quantization | 8 |
| rq_groups | Number of groups for multi-headed RVQ | 2 |
| use_lookup_free_quantizer | Whether to use residual lookup free quantization | True |
| attn_window_size | Local attention receptive field at bottleneck | 128 |
| attn_depth | Number of local attention transformer blocks | 2 |

After training, SoundStream can be loaded and used as a tokenizer for audio:

```python
# Load from a checkpoint
soundstream = SoundStream.init_and_load_from('./path/to/checkpoint.pt')

# Tokenize audio
audio = torch.randn(1, 512 * 320)
codes = soundstream.tokenize(audio)

# Decode tokens back to audio
recon_audio = soundstream.decode_from_codebook_indices(codes)
```

Sources: [README.md:62-132]()

## Feature Extractors

Feature extractors convert raw audio into semantic tokens for the Semantic Transformer. AudioLM PyTorch offers two options:

### HubertWithKmeans

Uses a pre-trained HuBERT model with k-means clustering to extract semantic representations:

```python
wav2vec = HubertWithKmeans(
    checkpoint_path = './hubert/hubert_base_ls960.pt',
    kmeans_path = './hubert/hubert_base_ls960_L9_km500.bin'
)
```

### FairseqVQWav2Vec

An alternative feature extractor built on the VQ-Wav2Vec model.

Sources: [README.md:158-167]()

## Training Hierarchical Transformers

AudioLM uses a hierarchical approach with three transformer models that need to be trained separately:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Audio["Raw Audio"] --> FeatureExtractor["HubertWithKmeans/\nFairseqVQWav2Vec"]
        Audio --> Codec["SoundStream/\nEncodecWrapper"]
        FeatureExtractor --> SemTokens["Semantic Tokens"]
        Codec --> CodecTokens["Audio Codec Tokens"]
    end
    
    subgraph "Hierarchical Generation"
        SemTokens --> SemanticTransformer
        SemanticTransformer --> GenSemTokens["Generated\nSemantic Tokens"]
        GenSemTokens --> CoarseTransformer
        CoarseTransformer --> CoarseTokens["Coarse\nAcoustic Tokens"]
        CoarseTokens --> FineTransformer
        FineTransformer --> FineTokens["Fine\nAcoustic Tokens"]
        FineTokens --> CodecDecoder["Codec Decoder"]
        CodecDecoder --> GeneratedAudio["Generated Audio"]
    end
    
    subgraph "Text Conditioning"
        Text["Text Input"] --> T5Encoder["T5 Text Encoder"]
        T5Encoder --> |"conditions"| SemanticTransformer
        T5Encoder --> |"conditions"| CoarseTransformer
        T5Encoder --> |"conditions"| FineTransformer
    end
    
    CodecTokens --> |"train"| CoarseTransformer
    CodecTokens --> |"train"| FineTransformer
```

Sources: [README.md:156-251]()

### Semantic Transformer

The Semantic Transformer captures high-level content and meaning from audio.

```python
semantic_transformer = SemanticTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    dim = 1024,
    depth = 6,
    flash_attn = True
)

trainer = SemanticTransformerTrainer(
    transformer = semantic_transformer,
    wav2vec = wav2vec,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_semantic_tokens`: Should match the codebook size of the feature extractor
- `dim`: Embedding dimension (default: 1024)
- `depth`: Number of transformer layers (default: 6)
- `flash_attn`: Whether to use flash attention for faster computation (default: True)

Sources: [README.md:156-186]()

### Coarse Transformer

The Coarse Transformer models the overall acoustic structure based on the semantic tokens:

```python
coarse_transformer = CoarseTransformer(
    num_semantic_tokens = wav2vec.codebook_size,
    codebook_size = 1024,
    num_coarse_quantizers = 3,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = CoarseTransformerTrainer(
    transformer = coarse_transformer,
    codec = soundstream,
    wav2vec = wav2vec,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_semantic_tokens`: Should match the codebook size of the feature extractor
- `codebook_size`: Size of the codec's codebook
- `num_coarse_quantizers`: Number of coarse quantizers in the codec
- `dim`: Embedding dimension (default: 512)
- `depth`: Number of transformer layers (default: 6)

Sources: [README.md:190-222]()

### Fine Transformer

The Fine Transformer adds acoustic details and fidelity to the coarse structure:

```python
fine_transformer = FineTransformer(
    num_coarse_quantizers = 3,
    num_fine_quantizers = 5,
    codebook_size = 1024,
    dim = 512,
    depth = 6,
    flash_attn = True
)

trainer = FineTransformerTrainer(
    transformer = fine_transformer,
    codec = soundstream,
    folder = '/path/to/audio/files',
    batch_size = 1,
    data_max_length = 320 * 32,
    num_train_steps = 1_000_000
)

trainer.train()
```

Key parameters:
- `num_coarse_quantizers`: Number of coarse quantizers in the codec
- `num_fine_quantizers`: Number of fine quantizers in the codec
- `codebook_size`: Size of the codec's codebook
- `dim`: Embedding dimension (default: 512)
- `depth`: Number of transformer layers (default: 6)

Sources: [README.md:226-251]()

## Audio Generation

After training all components, you can use the AudioLM class to generate audio:

```python
from audiolm_pytorch import AudioLM

audiolm = AudioLM(
    wav2vec = wav2vec,
    codec = soundstream,
    semantic_transformer = semantic_transformer,
    coarse_transformer = coarse_transformer,
    fine_transformer = fine_transformer
)
```

### Generation Modes

AudioLM supports three modes of generation:

1. **Unconditional Generation**:
   ```python
   generated_wav = audiolm(batch_size = 1)
   ```

2. **Generation with Priming**:
   ```python
   generated_wav_with_prime = audiolm(prime_wave = torch.randn(1, 320 * 8))
   ```

3. **Text-Conditioned Generation**:
   ```python
   generated_wav_with_text = audiolm(text = ['chirping of birds and the distant echos of bells'])
   ```

Sources: [README.md:254-276]()

## Text-Conditioned Audio Synthesis

To enable text conditioning, configure the transformers with the appropriate parameters:

```python
semantic_transformer = SemanticTransformer(
    num_semantic_tokens = 500,
    dim = 1024,
    depth = 6,
    has_condition = True,               # Enable text conditioning
    cond_as_self_attn_prefix = True     # Use prefix to self-attention
)
```

You'll need to provide a dataset that includes both audio and corresponding text descriptions. The framework will automatically detect and route the text into the transformer.

Sources: [README.md:282-341]()

## Multi-GPU Training

All trainer classes use Hugging Face's Accelerator, supporting multi-GPU training with minimal code changes:

```bash
# Configure accelerate (run once)
accelerate config

# Launch training
accelerate launch train.py
```

The configuration process will guide you through setting up distributed training parameters. After configuration, you can launch your training script with the `accelerate launch` command.

Sources: [README.md:345-358]()

## Weights & Biases Integration

To track your training progress with Weights & Biases:

1. Set `use_wandb_tracking = True` in the trainer constructor
2. Wrap the `train()` call with the `wandb_tracker` context manager:

```python
trainer = SoundStreamTrainer(
    soundstream,
    ...,
    use_wandb_tracking = True
)

# Wrap .train() with contextmanager
with trainer.wandb_tracker(project = 'soundstream', run = 'baseline'):
    trainer.train()
```

Sources: [README.md:134-148]()

For detailed instructions on training specific models, see [Training Models](#4.1). For more information on generating audio with trained models, see [Generating Audio](#4.2).

---

