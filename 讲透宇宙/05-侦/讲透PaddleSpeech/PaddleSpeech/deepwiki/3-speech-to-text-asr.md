<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 3 Speech-to-Text (ASR) · fetched 2026-11-25 -->

# Speech-to-Text (ASR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [examples/aishell/asr0/local/test.sh](examples/aishell/asr0/local/test.sh)
- [examples/aishell/asr1/README.md](examples/aishell/asr1/README.md)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [examples/aishell/asr1/local/test.sh](examples/aishell/asr1/local/test.sh)
- [examples/aishell/asr3/local/test.sh](examples/aishell/asr3/local/test.sh)
- [examples/librispeech/asr0/README.md](examples/librispeech/asr0/README.md)
- [examples/librispeech/asr0/local/test.sh](examples/librispeech/asr0/local/test.sh)
- [examples/librispeech/asr1/README.md](examples/librispeech/asr1/README.md)
- [examples/librispeech/asr1/local/test.sh](examples/librispeech/asr1/local/test.sh)
- [examples/librispeech/asr3/local/test.sh](examples/librispeech/asr3/local/test.sh)
- [examples/librispeech/asr4/local/test.sh](examples/librispeech/asr4/local/test.sh)
- [examples/timit/README.md](examples/timit/README.md)
- [examples/timit/asr1/README.md](examples/timit/asr1/README.md)
- [examples/timit/asr1/run.sh](examples/timit/asr1/run.sh)
- [examples/wenetspeech/README.md](examples/wenetspeech/README.md)
- [examples/wenetspeech/asr0/RESULTS.md](examples/wenetspeech/asr0/RESULTS.md)
- [examples/wenetspeech/asr1/RESULTS.md](examples/wenetspeech/asr1/RESULTS.md)
- [examples/wenetspeech/asr1/local/extract_meta.py](examples/wenetspeech/asr1/local/extract_meta.py)
- [examples/wenetspeech/asr1/local/process_opus.py](examples/wenetspeech/asr1/local/process_opus.py)
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/deepspeech2/model.py](paddlespeech/s2t/exps/deepspeech2/model.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/models/ds2/deepspeech2.py](paddlespeech/s2t/models/ds2/deepspeech2.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)

</details>



## Purpose and Scope

This document provides an overview of PaddleSpeech's Automatic Speech Recognition (ASR) capabilities, including supported model architectures, model selection guidance, and system architecture. ASR converts audio waveforms into text transcriptions.

For specific topics, see:
- CLI command usage and parameters: [ASR Commands](#2.1)
- Detailed U2 model architecture: [U2 Model Architecture](#3.1)
- Training and evaluation procedures: [ASR Training & Evaluation](#3.2)
- Streaming ASR implementation: [Online Streaming ASR](#3.3)
- Deployment formats and export: [ASR Deployment](#3.4)
- Speech translation (end-to-end): [Speech Translation](#5)
- Self-supervised and Whisper models: [Self-Supervised & Whisper Models](#3.5)

---

## Supported Models

PaddleSpeech ASR supports multiple model architectures optimized for different use cases:

### Production Models

| Model Family | Architecture | Streaming Support | Languages | Key Features |
|--------------|-------------|-------------------|-----------|--------------|
| **Conformer** | Hybrid CTC-Attention | Yes (U2/U2++) | zh, en, zh_en | State-of-the-art accuracy, efficient streaming |
| **Transformer** | Hybrid CTC-Attention | Yes (U2) | zh, en | Baseline architecture |
| **DeepSpeech2** | CTC-based RNN | Online variant | zh, en | Lower latency, simpler architecture |
| **Whisper** | Encoder-Decoder Transformer | No | 99 languages | Multilingual, robust to noise |

### Self-Supervised Models

| Model | Pre-training Method | Use Case |
|-------|-------------------|----------|
| **Wav2vec2** | Contrastive learning | Feature extraction, fine-tuning |
| **HuBERT** | Masked prediction | Feature extraction, fine-tuning |
| **WavLM** | Masked prediction + denoising | Robust feature extraction |

**Sources:** [paddlespeech/s2t/models/u2/u2.py:16-19](), [paddlespeech/s2t/models/ds2/deepspeech2.py:1-30]()

---

## Model Selection Guide

### By Language

```mermaid
graph TB
    Input["Audio Input"]
    LangCheck{"Language?"}
    ZH["Chinese Models"]
    EN["English Models"]
    Mix["Code-Switch Models"]
    
    Input --> LangCheck
    LangCheck -->|"zh"| ZH
    LangCheck -->|"en"| EN
    LangCheck -->|"zh_en"| Mix
    
    ZH --> ZH1["conformer_wenetspeech<br/>conformer_aishell<br/>deepspeech2online_wenetspeech"]
    EN --> EN1["transformer_librispeech<br/>deepspeech2offline_librispeech<br/>whisper"]
    Mix --> Mix1["conformer_talcs<br/>(--codeswitch=True)"]
```

### By Use Case

**High Accuracy (Offline):**
- `conformer_wenetspeech-zh-16k` (CER: 0.047 on test) [examples/wenetspeech/asr1/RESULTS.md:74]()
- `conformer_aishell-zh-16k` (CER: 0.046) [examples/aishell/asr1/RESULTS.md:52]()
- `whisper-large-16k` (multilingual)

**Low Latency (Streaming):**
- `conformer_u2pp_online_wenetspeech-zh-16k` (chunk-based) [examples/wenetspeech/asr1/RESULTS.md:60]()
- `conformer_online_aishell-zh-16k` (chunk-based) [examples/aishell/asr1/RESULTS.md:41]()
- `deepspeech2online_wenetspeech-zh-16k` (frame-by-frame) [paddlespeech/s2t/exps/deepspeech2/model.py:14-16]()

**Resource Constrained:**
- `deepspeech2online_aishell-zh-16k` (smaller model size)
- Static/ONNX exported models for inference optimization

**Sources:** [examples/aishell/asr1/RESULTS.md:36-63](), [examples/wenetspeech/asr1/RESULTS.md:58-75]()

---

## System Architecture

### ASR Pipeline Flow

```mermaid
graph LR
    subgraph "Input Processing"
        Audio["Audio File<br/>(wav, 16kHz)"]
        Validate["Format Validation<br/>test_wav.check()"]
        Resample["Resample if needed"]
    end
    
    subgraph "Feature Extraction"
        Feature["Feature Extraction<br/>Transformation"]
        FBank["FBank/MFCC<br/>paddle.Tensor"]
    end
    
    subgraph "Model Inference"
        Model["ASR Model<br/>(U2Model/DeepSpeech2)"]
        Encoder["Encoder Forward<br/>encoder()"]
        Decoder["Decoder Forward<br/>decoder()"]
    end
    
    subgraph "Decoding"
        DecodeMethod{"Decoding Method"}
        CTCGreedy["ctc_greedy_search()"]
        CTCBeam["ctc_prefix_beam_search()"]
        Attention["attention_rescoring()"]
    end
    
    subgraph "Output"
        Tokens["Token IDs"]
        Text["Text Transcription<br/>TextFeaturizer"]
    end
    
    Audio --> Validate
    Validate --> Feature
    Feature --> FBank
    FBank --> Model
    Model --> Encoder
    Encoder --> Decoder
    Decoder --> DecodeMethod
    DecodeMethod --> CTCGreedy
    DecodeMethod --> CTCBeam
    DecodeMethod --> Attention
    CTCGreedy --> Tokens
    CTCBeam --> Tokens
    Attention --> Tokens
    Tokens --> Text
```

**Sources:** [paddlespeech/s2t/exps/u2/bin/test_wav.py:65-100](), [paddlespeech/s2t/models/u2/u2.py:101-154]()

---

## Core Components

### Model Classes

| Class | Purpose | Line Reference |
|--------|---------|----------------|
| `U2Model` | Unified streaming/non-streaming model | [paddlespeech/s2t/models/u2/u2.py:61-61]() |
| `DeepSpeech2Model` | RNN-based CTC model | [paddlespeech/s2t/models/ds2/deepspeech2.py:29-30]() |
| `TextFeaturizer` | Maps tokens to text and vice versa | [paddlespeech/s2t/frontend/featurizer/text_featurizer.py:28-28]() |
| `Transformation` | Audio feature extraction pipeline | [paddlespeech/audio/transform/transformation.py:23-23]() |

### Model Registry Integration

```mermaid
graph TB
    Executor["ASRExecutor"]
    Registry["CommonTaskResource"]
    Models["pretrained_models dict"]
    Download["Model Download<br/>get_path_from_url()"]
    Load["Load Checkpoint<br/>paddle.load()"]
    
    Executor -->|"task='asr'"| Registry
    Registry --> Models
    Models -->|"model_tag lookup"| Download
    Download --> Load
    Load --> Model["Model Instance<br/>(U2Model, etc.)"]
```

**Sources:** [paddlespeech/server/engine/asr/online/python/asr_engine.py:27-38](), [paddlespeech/s2t/exps/u2/bin/test_wav.py:35-64]()

---

## U2 Model Architecture Overview

The U2 (Unified Streaming and Non-streaming) model is PaddleSpeech's primary ASR architecture, supporting both offline and streaming inference.

### U2Model Class Structure

```mermaid
graph TB
    subgraph "U2Model Components"
        U2["U2Model<br/>(U2BaseModel)"]
        Encoder["encoder<br/>(ConformerEncoder/<br/>TransformerEncoder)"]
        Decoder["decoder<br/>(TransformerDecoder/<br/>BiTransformerDecoder)"]
        CTC["ctc<br/>(CTCDecoderBase)"]
    end
    
    subgraph "Encoder Internals"
        Embed["embed<br/>(Conv2dSubsampling4)"]
        EncLayers["encoders<br/>(ConformerEncoderLayer[])"]
        AfterNorm["after_norm<br/>(LayerNorm)"]
    end
    
    subgraph "Decoder Internals"
        DecEmbed["embed<br/>(Embedding + PositionalEncoding)"]
        DecLayers["decoders<br/>(DecoderLayer[])"]
        DecNorm["after_norm<br/>(LayerNorm)"]
        OutputLayer["output_layer<br/>(Linear)"]
    end
    
    U2 --> Encoder
    U2 --> Decoder
    U2 --> CTC
    
    Encoder --> Embed
    Encoder --> EncLayers
    Encoder --> AfterNorm
    
    Decoder --> DecEmbed
    Decoder --> DecLayers
    Decoder --> DecNorm
    Decoder --> OutputLayer
```

**Key Parameters:**

- `vocab_size`: Output vocabulary size [paddlespeech/s2t/models/u2/u2.py:70-70]()
- `ctc_weight`: Balance between CTC and attention loss (0.0-1.0) [paddlespeech/s2t/models/u2/u2.py:74-74]()
- `reverse_weight`: BiTransformer reverse decoder weight [paddlespeech/s2t/models/u2/u2.py:76-76]()
- `lsm_weight`: Label smoothing weight [paddlespeech/s2t/models/u2/u2.py:77-77]()

**Sources:** [paddlespeech/s2t/models/u2/u2.py:66-100](), [paddlespeech/s2t/modules/encoder.py:60-152](), [paddlespeech/s2t/modules/decoder.py:43-110]()

---

## Decoding Methods

ASR models support multiple decoding strategies with different accuracy/speed tradeoffs:

### Decoding Method Comparison

| Method | Speed | Accuracy | Use Case | Implementation |
|--------|-------|----------|----------|----------------|
| `ctc_greedy_search` | Fastest | Baseline | Real-time, resource-constrained | [paddlespeech/s2t/models/u2/u2.py:347-391]() |
| `ctc_prefix_beam_search` | Fast | Better | Online inference | [paddlespeech/s2t/models/u2/u2.py:480-506]() |
| `attention` | Slow | Good | Offline, encoder-decoder only | [paddlespeech/s2t/models/u2/u2.py:237-345]() |
| `attention_rescoring` | Medium | Best | Production offline | [paddlespeech/s2t/models/u2/u2.py:508-602]() |

### Attention Rescoring Process

```mermaid
graph LR
    Audio["Audio Input"]
    CTCBeam["CTC Prefix<br/>Beam Search<br/>(N-best)"]
    EncoderOut["Encoder Output<br/>(cached)"]
    AttScore["Attention Decoder<br/>Score N-best"]
    Combine["Combined Score<br/>α*CTC + (1-α)*Attention"]
    Best["Best Hypothesis"]
    
    Audio --> CTCBeam
    Audio --> EncoderOut
    CTCBeam --> AttScore
    EncoderOut --> AttScore
    AttScore --> Combine
    CTCBeam --> Combine
    Combine --> Best
```

**Configuration:**
- `beam_size`: Number of hypotheses to keep (default: 10)
- `ctc_weight`: Weight for CTC score in rescoring (default: 0.5)
- `decoding_chunk_size`: Chunk size for streaming (-1=full, >0=fixed chunk)

**Sources:** [paddlespeech/s2t/models/u2/u2.py:508-602](), [paddlespeech/s2t/exps/u2/bin/test_wav.py:83-96]()

---

## Streaming vs Non-Streaming

### Chunk-Based Streaming

The U2 architecture supports streaming inference through chunk-based processing:

```mermaid
graph TB
    subgraph "Streaming Mode"
        Stream["Audio Stream"]
        Chunk1["Chunk 1<br/>(16 frames)"]
        Chunk2["Chunk 2<br/>(16 frames)"]
        
        Cache["Attention Cache<br/>att_cache"]
        CNNCache["CNN Cache<br/>cnn_cache"]
    end
    
    subgraph "Forward Chunk"
        ForwardChunk["encoder.forward()"]
        UpdateCache["Update Caches"]
        PartialResult["Partial Result"]
    end
    
    Stream --> Chunk1
    Chunk1 --> ForwardChunk
    Cache --> ForwardChunk
    CNNCache --> ForwardChunk
    
    ForwardChunk --> UpdateCache
    UpdateCache --> Cache
    UpdateCache --> CNNCache
    ForwardChunk --> PartialResult
```

**Chunk Size Calculation:**

For `decoding_chunk_size=16`:
- Actual latency = `(16 * 4 + 3) * 10ms = 670ms` at 10ms/frame [examples/aishell/asr1/RESULTS.md:12-12]()

**Sources:** [paddlespeech/s2t/modules/encoder.py:197-263](), [paddlespeech/server/engine/asr/online/python/asr_engine.py:132-141]()

---

## Training and Evaluation

### U2Trainer Class

The `U2Trainer` manages the complete training loop:

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `train_batch()` | Single batch forward/backward | [paddlespeech/s2t/exps/u2/model.py:51-122]() |
| `valid()` | Validation loop | [paddlespeech/s2t/exps/u2/model.py:124-163]() |
| `do_train()` | Main training loop | [paddlespeech/s2t/exps/u2/model.py:165-241]() |
| `setup_model()` | Initialize model and optimizer | [paddlespeech/s2t/exps/u2/model.py:261-338]() |

### U2Tester Class

The `U2Tester` extends `U2Trainer` for evaluation:

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `compute_metrics()` | Calculate CER/WER | [paddlespeech/s2t/exps/u2/model.py:359-414]() |
| `test()` | Full test set evaluation | [paddlespeech/s2t/exps/u2/model.py:418-480]() |
| `export()` | Export to static graph | [paddlespeech/s2t/exps/u2/model.py:536-635]() |

**Sources:** [paddlespeech/s2t/exps/u2/model.py:47-338](), [paddlespeech/s2t/exps/u2/model.py:341-635]()

---

## Performance Metrics

### Benchmark Results

**Aishell-1 (Chinese):**

| Model | Params | CER (test) | Decode Method |
|-------|--------|-----------|---------------|
| Conformer Online | 47.06M | 0.0520 | attention_rescoring |
| Conformer Offline | 47.07M | 0.0460 | attention_rescoring |
| Transformer | 31.95M | 0.0523 | attention_rescoring |

**WenetSpeech (Chinese, 10k hours):**

| Model | CER (test_net) | CER (test_meeting) | Decode Method |
|-------|----------------|-------------------|---------------|
| Conformer U2++ Online | 0.047 | 0.059 | attention_rescoring |
| Conformer Online | 0.1102 | 0.1992 | attention |

**Sources:** [examples/aishell/asr1/RESULTS.md:36-63](), [examples/wenetspeech/asr1/RESULTS.md:5-15]()

---

## Usage Examples

### Python API Usage (Offline)

```python
import paddle
from paddlespeech.s2t.models.u2 import U2Model
from paddlespeech.s2t.frontend.featurizer.text_featurizer import TextFeaturizer

# Initialize model
model = U2Model.from_config(config)
model.set_state_dict(paddle.load("model.pdparams"))
model.eval()

# Inference
result = model.decode(
    xs, 
    ilen, 
    text_feature=text_feature,
    decoding_method='attention_rescoring'
)
```

**Sources:** [paddlespeech/s2t/exps/u2/bin/test_wav.py:35-100](), [paddlespeech/s2t/models/u2/u2.py:61-61]()

---

