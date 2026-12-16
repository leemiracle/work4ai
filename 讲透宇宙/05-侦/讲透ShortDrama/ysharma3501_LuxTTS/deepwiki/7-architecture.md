<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 7 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This section provides a technical deep dive into the LuxTTS/ZipVoice system architecture. It explains how the various components interact, the data flows between them, and the design principles that guide the implementation.

**Scope**: This page covers the overall system architecture and component relationships. For specific details on:
- System component interactions and data flow: see [System Architecture](#7.1)
- Model variant comparisons and use cases: see [Model Variants](#7.2)
- External libraries and their roles: see [Dependencies and Technology Stack](#7.3)
- Vocoder implementation details: see [Custom 48kHz Vocoder](#7.4)

**Sources**: README.md, requirements.txt, Diagram 1, Diagram 4

---

## Architectural Overview

LuxTTS implements a **four-layer architecture** that separates concerns between user interfaces, inference orchestration, model implementations, and data processing utilities.

### Layered System Design

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        LuxTTS["zipvoice.luxvoice.LuxTTS"]
        InferZV["zipvoice.bin.infer_zipvoice"]
        InferDialog["zipvoice.bin.infer_zipvoice_dialog"]
        InferONNX["zipvoice.bin.infer_zipvoice_onnx"]
    end
    
    subgraph Layer2["Layer 2: Model Orchestration"]
        ZVDModel["ZipVoiceDistillModel"]
        ZVDialogModel["ZipVoiceDialogModel"]
        TextEncoder["TextEncoder"]
        FMDecoder["FMDecoder"]
    end
    
    subgraph Layer3["Layer 3: Core Components"]
        Tokenizer["EmiliaTokenizer / LibriTTSTokenizer / EspeakTokenizer"]
        FeatureExtractor["VocosFbank"]
        Vocoder["Vocos24kHz / Vocos48kHz"]
        Transcriber["AudioTranscriber"]
    end
    
    subgraph Layer4["Layer 4: Data Pipeline"]
        PrepDataset["zipvoice.bin.prepare_dataset"]
        PrepTokens["zipvoice.bin.prepare_tokens"]
        CompFbank["zipvoice.bin.compute_fbank"]
        Lhotse["lhotse.CutSet / RecordingSet / SupervisionSet"]
    end
    
    LuxTTS --> ZVDModel
    LuxTTS --> Vocoder
    LuxTTS --> Tokenizer
    LuxTTS --> FeatureExtractor
    LuxTTS --> Transcriber
    
    InferZV --> ZVDModel
    InferZV --> Vocoder
    InferZV --> Tokenizer
    
    InferDialog --> ZVDialogModel
    InferDialog --> Vocoder
    
    InferONNX --> TextEncoder
    InferONNX --> FMDecoder
    InferONNX --> Vocoder
    
    ZVDModel --> TextEncoder
    ZVDModel --> FMDecoder
    ZVDialogModel --> TextEncoder
    ZVDialogModel --> FMDecoder
    
    PrepDataset --> Lhotse
    PrepTokens --> Lhotse
    PrepTokens --> Tokenizer
    CompFbank --> Lhotse
    CompFbank --> FeatureExtractor
    
    Lhotse --> Train["zipvoice.bin.train_zipvoice"]
    Train --> ZVDModel
```

**Sources**: README.md:40-44, Diagram 1, Diagram 4

### Design Principles

The system follows these core architectural principles:

| Principle | Implementation | Benefits |
|-----------|---------------|----------|
| **Separation of Concerns** | User interfaces (`LuxTTS`, inference scripts) separate from model code | Enables multiple frontend options without duplicating logic |
| **Lazy Loading** | Lhotse manifests use lazy iteration, models downloaded on-demand from HuggingFace | Reduces memory footprint, supports large datasets |
| **Modular Components** | Tokenizers, feature extractors, vocoders are pluggable | Easy to swap implementations (e.g., 24kHz vs 48kHz vocoder) |
| **Progressive Refinement** | Data pipeline: TSV → Manifests → Tokens → Features → Training | Each stage produces reusable artifacts |
| **Multiple Export Paths** | PyTorch → ONNX → TensorRT | Supports diverse deployment environments |

**Sources**: README.md:108-110, requirements.txt, Diagram 1, Diagram 3

---

## Core Component Architecture

### Inference Stack

The inference system uses a **pipeline architecture** where each component transforms the input incrementally:

```mermaid
graph LR
    subgraph Input["Input Data"]
        PromptAudio["Prompt Audio<br/>(.wav/.mp3)"]
        PromptText["Prompt Text<br/>(str)"]
        TargetText["Target Text<br/>(str)"]
    end
    
    subgraph Processing["Processing Pipeline"]
        Transcribe["AudioTranscriber.transcribe()"]
        TokenizePrompt["EmiliaTokenizer.tokenize()"]
        ExtractFbank["VocosFbank.extract()"]
        TokenizeTarget["EmiliaTokenizer.tokenize()"]
        FlowMatch["ZipVoiceDistillModel.forward()"]
        VocoDecode["Vocos48kHz.decode()"]
    end
    
    subgraph Output["Output Data"]
        Waveform["torch.Tensor<br/>(1, T) @ 48kHz"]
    end
    
    PromptAudio --> Transcribe
    PromptAudio --> ExtractFbank
    PromptText --> TokenizePrompt
    Transcribe --> TokenizePrompt
    
    TokenizePrompt --> EncodeDict["encode_dict<br/>{tokens, features}"]
    ExtractFbank --> EncodeDict
    
    TargetText --> TokenizeTarget
    TokenizeTarget --> FlowMatch
    EncodeDict --> FlowMatch
    
    FlowMatch --> MelSpec["Mel Spectrogram<br/>(B, T, 100)"]
    MelSpec --> VocoDecode
    VocoDecode --> Waveform
```

**Key Classes and Methods**:

- **`LuxTTS.__init__()`** ([zipvoice/luxvoice.py]()): Loads all models and initializes components
- **`LuxTTS.encode_prompt()`** ([zipvoice/luxvoice.py]()): Processes reference audio into `encode_dict`
- **`LuxTTS.generate_speech()`** ([zipvoice/luxvoice.py]()): Synthesizes speech from text and `encode_dict`
- **`ZipVoiceDistillModel.forward()`**: Runs flow matching inference with configurable steps
- **`Vocos.decode()`**: Converts mel spectrogram to waveform

**Sources**: README.md:40-68, Diagram 4

### Model Component Hierarchy

The model architecture separates text encoding from acoustic generation:

```mermaid
graph TB
    subgraph Models["Model Implementations"]
        ZVBase["ZipVoiceBase<br/>(16 steps, guidance=1.0)"]
        ZVDistill["ZipVoiceDistill<br/>(8 steps, guidance=3.0)"]
        ZVDialog["ZipVoiceDialog<br/>(16 steps, mono)"]
        ZVDialogStereo["ZipVoiceDialogStereo<br/>(16 steps, stereo)"]
    end
    
    subgraph Components["Shared Components"]
        TE["TextEncoder<br/>(Transformer)"]
        FM["FMDecoder<br/>(Flow Matching)"]
        DM["DurationModel"]
    end
    
    subgraph Tokenizers["Tokenization"]
        Emilia["EmiliaTokenizer"]
        LibriTTS["LibriTTSTokenizer"]
        Espeak["EspeakTokenizer"]
        Dialog["DialogTokenizer"]
        Simple["SimpleTokenizer"]
    end
    
    ZVBase --> TE
    ZVBase --> FM
    ZVBase --> DM
    
    ZVDistill --> TE
    ZVDistill --> FM
    ZVDistill --> DM
    
    ZVDialog --> TE
    ZVDialog --> FM
    ZVDialog --> DM
    
    ZVDialogStereo --> TE
    ZVDialogStereo --> FM
    ZVDialogStereo --> DM
    
    TE --> Emilia
    TE --> LibriTTS
    TE --> Espeak
    TE --> Dialog
    TE --> Simple
```

**Component Descriptions**:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `TextEncoder` | Converts text tokens to embeddings | Transformer layers, attention heads |
| `FMDecoder` | Flow matching decoder for mel generation | Number of sampling steps, guidance scale |
| `DurationModel` | Predicts phoneme durations | Hidden dimensions, layers |
| Tokenizers | Text to token sequence conversion | Language-specific phoneme sets |

**Sources**: Diagram 5, README.md:108-110

---

## Training Pipeline Architecture

The training system implements a **three-stage preprocessing pipeline** followed by distributed training:

### Data Transformation Flow

```mermaid
graph TB
    subgraph Stage1["Stage 1: Manifest Generation"]
        TSV["TSV Files<br/>(audio_path, text, duration)"]
        PrepDS["prepare_dataset.py"]
        Recording["lhotse.RecordingSet"]
        Supervision["lhotse.SupervisionSet"]
        Cuts1["lhotse.CutSet"]
    end
    
    subgraph Stage2["Stage 2: Tokenization"]
        Cuts1Input["CutSet (from Stage 1)"]
        PrepTok["prepare_tokens.py"]
        TokenizerChoice["Select Tokenizer<br/>(--tokenizer-type)"]
        Cuts2["CutSet + tokens<br/>(custom field)"]
    end
    
    subgraph Stage3["Stage 3: Feature Extraction"]
        Cuts2Input["CutSet (from Stage 2)"]
        CompFbank["compute_fbank.py"]
        VocosFbank["VocosFbank.extract()"]
        Cuts3["CutSet + features<br/>(lhotse features)"]
    end
    
    subgraph Stage4["Stage 4: Training"]
        Cuts3Input["CutSet (from Stage 3)"]
        DataMod["TtsDataModule"]
        Sampler["BucketingSampler"]
        Collate["collate_fn()"]
        TrainLoop["train_zipvoice.py"]
        Loss["Flow Matching Loss"]
        Optimizer["ScaledAdam"]
        Checkpoint["epoch-X.pt"]
    end
    
    TSV --> PrepDS
    PrepDS --> Recording
    PrepDS --> Supervision
    Recording --> Cuts1
    Supervision --> Cuts1
    
    Cuts1 --> Cuts1Input
    Cuts1Input --> PrepTok
    PrepTok --> TokenizerChoice
    TokenizerChoice --> Cuts2
    
    Cuts2 --> Cuts2Input
    Cuts2Input --> CompFbank
    CompFbank --> VocosFbank
    VocosFbank --> Cuts3
    
    Cuts3 --> Cuts3Input
    Cuts3Input --> DataMod
    DataMod --> Sampler
    Sampler --> Collate
    Collate --> TrainLoop
    TrainLoop --> Loss
    Loss --> Optimizer
    Optimizer --> Checkpoint
    Checkpoint -.resume.-> TrainLoop
```

**Key Scripts**:

- **`prepare_dataset.py`**: Converts TSV to Lhotse manifests using `lhotse.RecordingSet.from_recordings()` and `lhotse.SupervisionSet.from_segments()`
- **`prepare_tokens.py`**: Adds tokenization via `EmiliaTokenizer`, `LibriTTSTokenizer`, or `EspeakTokenizer` 
- **`compute_fbank.py`**: Extracts mel features using `VocosFbank` with parallel processing
- **`train_zipvoice.py`**: Main training script with distributed data parallel (DDP) support

**Sources**: Diagram 3, requirements.txt:1-15

### Training Orchestration

```mermaid
graph LR
    subgraph DataLoading["Data Loading"]
        CutSet["lhotse.CutSet"]
        Bucketing["BucketingSampler<br/>(max_duration)"]
        DDP["DistributedSampler"]
        DataLoader["torch.DataLoader"]
    end
    
    subgraph ModelTraining["Model Training"]
        Forward["model.forward()"]
        FlowLoss["flow_matching_loss()"]
        Backward["loss.backward()"]
        ScaledAdam["ScaledAdam.step()"]
    end
    
    subgraph Checkpointing["Checkpointing"]
        SaveCkpt["save_checkpoint()"]
        AvgModel["generate_averaged_model.py"]
    end
    
    subgraph Logging["Logging"]
        TensorBoard["TensorBoard<br/>(loss, WER, grad_norm)"]
    end
    
    CutSet --> Bucketing
    Bucketing --> DDP
    DDP --> DataLoader
    
    DataLoader --> Forward
    Forward --> FlowLoss
    FlowLoss --> Backward
    Backward --> ScaledAdam
    
    ScaledAdam --> SaveCkpt
    SaveCkpt --> AvgModel
    
    Forward --> TensorBoard
    FlowLoss --> TensorBoard
    ScaledAdam --> TensorBoard
```

**Key Features**:

- **Bucketing**: Groups samples by duration to minimize padding (configured via `--max-duration`)
- **DDP**: Distributed training across multiple GPUs using `torch.nn.parallel.DistributedDataParallel`
- **Mixed Precision**: FP16 training with `torch.cuda.amp.autocast()`
- **Checkpoint Averaging**: `generate_averaged_model.py` averages last N checkpoints for stability

**Sources**: Diagram 3, requirements.txt:3-4, requirements.txt:9

---

## Export and Deployment Architecture

The system supports **three deployment paths** with progressively optimized runtimes:

### Model Export Pipeline

```mermaid
graph LR
    subgraph Training["Training Output"]
        PT_Ckpt["PyTorch Checkpoint<br/>epoch-X.pt"]
        Averaged["generate_averaged_model.py<br/>averaged_model.pt"]
    end
    
    subgraph ONNX_Path["ONNX Export Path"]
        ONNXExport["onnx_export.py"]
        TextEncONNX["text_encoder.onnx"]
        FMDecONNX["fm_decoder.onnx"]
        INT8Quant["INT8 Quantization<br/>*_int8.onnx"]
    end
    
    subgraph TRT_Path["TensorRT Path"]
        TRTExport["tensorrt_export.py"]
        TRTEngine[".trt engine<br/>(FP16/INT8)"]
    end
    
    subgraph Inference["Inference Runtimes"]
        PyTorchRT["PyTorch<br/>(GPU: >150x RT)"]
        ONNXRT["ONNX Runtime<br/>(Cross-platform)"]
        TensorRT["TensorRT<br/>(Max GPU perf)"]
    end
    
    PT_Ckpt --> Averaged
    Averaged --> ONNXExport
    Averaged --> TRTExport
    
    ONNXExport --> TextEncONNX
    ONNXExport --> FMDecONNX
    TextEncONNX --> INT8Quant
    FMDecONNX --> INT8Quant
    
    TextEncONNX --> TRTExport
    FMDecONNX --> TRTExport
    TRTExport --> TRTEngine
    
    Averaged --> PyTorchRT
    TextEncONNX --> ONNXRT
    FMDecONNX --> ONNXRT
    INT8Quant --> ONNXRT
    TRTEngine --> TensorRT
```

**Export Scripts**:

- **`generate_averaged_model.py`**: Averages model weights from multiple checkpoints
- **`onnx_export.py`**: Exports to ONNX format, separates text encoder and FM decoder
- **`tensorrt_export.py`**: Converts ONNX to TensorRT engine with FP16 optimization

**Runtime Characteristics**:

| Runtime | Speed | Memory | Portability | Use Case |
|---------|-------|--------|-------------|----------|
| PyTorch | >150x RT (GPU) | 1GB VRAM | CUDA required | Development, LuxTTS API |
| ONNX | Variable | ~500MB | CPU/GPU/Mobile | Cross-platform deployment |
| TensorRT | >200x RT (GPU) | <1GB VRAM | NVIDIA GPU only | Production inference |

**Sources**: README.md:16, README.md:24-25, Diagram 2, requirements.txt:12

---

## System Integration Points

### External Service Dependencies

```mermaid
graph TB
    subgraph HuggingFace["HuggingFace Hub"]
        ModelRepo["YatharthS/LuxTTS<br/>(model weights)"]
        SpaceDemo["YatharthS/LuxTTS<br/>(web demo)"]
    end
    
    subgraph GitHubDeps["GitHub Dependencies"]
        LinaCodec["ysharma3501/LinaCodec<br/>(audio codec)"]
    end
    
    subgraph PyPI["PyPI Packages"]
        PyTorchPkg["torch + torchaudio"]
        LhotsePkg["lhotse"]
        VocosPkg["vocos"]
        LibrosaPkg["librosa"]
        ONNXPkg["onnxruntime"]
    end
    
    subgraph LuxTTSSystem["LuxTTS System"]
        LuxAPI["zipvoice.luxvoice.LuxTTS"]
        InferScripts["Inference Scripts"]
        TrainScript["train_zipvoice.py"]
    end
    
    ModelRepo -.download models.-> LuxAPI
    ModelRepo -.download models.-> InferScripts
    
    SpaceDemo --> LuxAPI
    
    LinaCodec --> LuxAPI
    
    PyTorchPkg --> LuxAPI
    PyTorchPkg --> TrainScript
    LhotsePkg --> TrainScript
    VocosPkg --> LuxAPI
    LibrosaPkg --> LuxAPI
    ONNXPkg --> InferScripts
```

**Key Integration Points**:

- **HuggingFace Hub**: Automatic model download via `huggingface_hub.hf_hub_download()` on first use
- **LinaCodec**: Custom audio codec from GitHub repository, installed via git URL
- **Lhotse**: Speech data management for training pipeline, handles manifests and features
- **Vocos**: Vocoder implementation, extended with custom 48kHz variant
- **Librosa**: Audio loading and preprocessing (causes 10s init delay on first use)

**Sources**: README.md:3-13, README.md:56-57, requirements.txt:1-25

---

## Performance Characteristics

### Throughput Analysis

The system achieves different performance levels based on model variant and hardware:

| Configuration | Hardware | Speed | VRAM | Latency (10s audio) |
|---------------|----------|-------|------|---------------------|
| ZipVoice-Distill | RTX 4090 | >150x RT | <1GB | ~67ms |
| ZipVoice-Distill | CPU (16 cores) | >1x RT | N/A | ~10s |
| ZipVoice-Base | RTX 4090 | ~80x RT | <1GB | ~125ms |
| ONNX INT8 | CPU | ~0.5x RT | N/A | ~20s |
| TensorRT FP16 | RTX 4090 | >200x RT | <1GB | ~50ms |

**Performance Notes**:

- **LuxTTS API** uses ZipVoice-Distill (4 steps) for optimal speed/quality tradeoff
- **First inference** has 10s overhead due to `librosa` initialization
- **Batch processing** achieves near-linear speedup up to batch size 8
- **FP16 inference** can nearly double throughput (not yet implemented in LuxTTS)

**Sources**: README.md:16, README.md:24-25, README.md:112-114

---

This architecture enables LuxTTS to provide high-quality voice cloning at speeds exceeding 150x realtime while maintaining a memory footprint under 1GB VRAM, making it suitable for both research and production deployment.

---

