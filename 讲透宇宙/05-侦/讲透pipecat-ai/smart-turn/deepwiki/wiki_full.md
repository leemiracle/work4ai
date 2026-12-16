# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Smart Turn v3.1 is an open source, community-driven, native audio turn detection model for conversational voice AI systems. Licensed under BSD 2-clause, the model is designed to complement traditional voice activity detection (VAD) by analyzing linguistic and acoustic content during silence periods to determine when a voice agent should respond.

The system is built around a Whisper Tiny backbone with a linear classifier layer (~8M parameters), available in two quantization variants: an 8MB int8 CPU-optimized version and a 32MB fp32 GPU-optimized version. Smart Turn originated as a component of the [Pipecat](https://pipecat.ai) framework but is designed as a standalone, vendor-neutral model that can be integrated into any voice AI stack.

For model architecture details, see [Model Architecture](#2). For training procedures, see [Training Pipeline](#3). For integration implementations, see [Integration Options](#5).

**Sources:** [README.md:1-11](), [README.md:116-117](), [README.md:129-131]()

## Purpose and Capabilities

Smart Turn addresses turn detection in conversational voice AI by analyzing audio content during VAD-detected silence periods. Traditional VAD segments audio into "speech" and "non-speech" but cannot evaluate whether a pause indicates turn completion or a mid-utterance hesitation. Smart Turn operates after VAD detects silence, analyzing the complete audio segment to determine if the speaker has finished their turn.

The model processes 16kHz mono PCM audio (up to 8 seconds) using the Whisper Tiny feature extraction backbone, then applies a linear classifier to predict turn completion. It analyzes prosodic features including tone, pace, and acoustic patterns to make predictions that align with human turn-taking expectations.

**Design Philosophy:** Smart Turn is designed to work in conjunction with VAD, not replace it. VAD performs initial speech/silence segmentation; Smart Turn performs endpoint prediction during silence periods.

**Sources:** [README.md:7-9](), [README.md:103-109](), [README.md:18-19]()

## Key Features and Specifications

Smart Turn v3.1 provides the following technical specifications:

| Feature | CPU Version | GPU Version |
|---------|-------------|-------------|
| **Model File** | `smart-turn-v3.1.onnx` | `smart-turn-v3.1-fp32.onnx` |
| **Size** | 8MB (int8 quantized) | 32MB (fp32 weights) |
| **Parameters** | ~8M parameters | ~8M parameters |
| **Inference Time** | 10-100ms (CPU) | ~65ms (GPU) |
| **Base Architecture** | Whisper Tiny backbone + linear classifier |
| **Audio Input** | 16kHz mono PCM, up to 8 seconds |
| **Language Support** | 23 languages: Arabic, Bengali, Chinese, Danish, Dutch, German, English, Finnish, French, Hindi, Indonesian, Italian, Japanese, Korean, Marathi, Norwegian, Polish, Portuguese, Russian, Spanish, Turkish, Ukrainian, Vietnamese |
| **License** | BSD 2-clause |

**Model Variants:**
- **CPU Version:** Optimized for edge deployment and CPU inference using ONNX Runtime with int8 quantization
- **GPU Version:** Improved accuracy (~1% higher) with fp32 precision, optimized for server deployment

**Sources:** [README.md:15-22](), [README.md:20-22](), [README.md:17-18](), [README.md:80](), [README.md:103-104](), [README.md:129-131]()

## Integration Patterns

Smart Turn supports three primary integration patterns, each optimized for different deployment scenarios:

### Integration Pattern Comparison

```mermaid
graph TB
    subgraph "Local Python Integration"
        InferencePy["inference.py"]
        PredictEndpoint["predict_endpoint()"]
        ModelPy["model.py"]
        ONNXModel["smart-turn-v3.1.onnx"]
    end
    
    subgraph "Pipecat Framework Integration"
        LocalAnalyzer["LocalSmartTurnAnalyzerV3"]
        PipecatVersion["pipecat-ai v0.0.85+"]
    end
    
    subgraph "Fal Cloud Service"
        FalEndpoint["POST /fal-ai/smart-turn"]
        FalInfra["Fal Infrastructure"]
    end
    
    subgraph "Applications"
        CustomApp["Custom Applications"]
        VoiceAgent["Voice Agents"]
        Prototype["Prototypes"]
    end
    
    InferencePy --> PredictEndpoint
    ModelPy --> PredictEndpoint
    ONNXModel --> PredictEndpoint
    PredictEndpoint --> CustomApp
    
    LocalAnalyzer --> PipecatVersion
    LocalAnalyzer --> VoiceAgent
    
    FalEndpoint --> FalInfra
    FalInfra --> Prototype
    FalInfra --> VoiceAgent
```

| Integration | Entry Point | Latency | Use Case |
|-------------|-------------|---------|----------|
| **Local Python** | `predict_endpoint()` in `inference.py` | 10-100ms CPU | Custom applications, maximum control |
| **Pipecat Local** | `LocalSmartTurnAnalyzerV3` class | ~65ms | Voice agents with framework features |
| **Fal Hosted** | `POST https://fal.run/fal-ai/smart-turn` | 65-150ms | Rapid prototyping, no infrastructure |

**Code Entry Points:**
- **`predict_endpoint(audio_segment, use_gpu=False)`** - Main inference function in [inference.py]()
- **`LocalSmartTurnAnalyzerV3`** - Pipecat framework integration (requires pipecat-ai v0.0.85+)
- **`record_and_predict.py`** - Real-time microphone example with Silero VAD integration
- **`predict.py`** - File-based batch processing example

**Sources:** [README.md:70-101](), [README.md:84-86](), [README.md:74]()

## System Architecture Overview

Smart Turn v3.1 architecture separates training infrastructure, model artifacts, and inference systems. The following diagram shows the complete system with actual code entities:

### Architecture Diagram

```mermaid
graph TB
    subgraph "Data Sources"
        HFTrain["pipecat-ai/smart-turn-data-v3.1-train"]
        HFTest["pipecat-ai/smart-turn-data-v3.1-test"]
        RawData["datasets/raw/"]
        ContribData["Community Contributions"]
    end
    
    subgraph "Data Processing"
        RawToHF["raw_to_hf_dataset.py"]
        UploadHub["upload-to-hub.py"]
    end
    
    subgraph "Training Pipeline"
        TrainLocal["train.py"]
        TrainModal["train_modal.py"]
        QATTrainer["QuantizationAwareTrainer"]
        WandB["Weights & Biases"]
    end
    
    subgraph "Model Artifacts"
        PyTorchModel["SmartTurnV3Model<br/>PyTorch checkpoint"]
        ONNXFP32["smart-turn-v3.1-fp32.onnx<br/>32MB"]
        ONNXINT8["smart-turn-v3.1.onnx<br/>8MB"]
        HFModels["huggingface.co/pipecat-ai/smart-turn-v3"]
    end
    
    subgraph "Inference Components"
        ModelPy["model.py<br/>SmartTurnV3Model class"]
        InferencePy["inference.py<br/>predict_endpoint()"]
        RecordPredict["record_and_predict.py"]
        PredictPy["predict.py"]
    end
    
    subgraph "Deployment Options"
        LocalIntegration["Direct Python Import"]
        PipecatLocal["LocalSmartTurnAnalyzerV3"]
        FalAPI["fal.run/fal-ai/smart-turn"]
    end
    
    RawData --> RawToHF
    ContribData --> RawToHF
    RawToHF --> UploadHub
    UploadHub --> HFTrain
    UploadHub --> HFTest
    
    HFTrain --> TrainLocal
    HFTest --> TrainLocal
    TrainLocal --> QATTrainer
    TrainModal --> TrainLocal
    QATTrainer --> PyTorchModel
    QATTrainer --> WandB
    
    PyTorchModel --> ONNXFP32
    PyTorchModel --> ONNXINT8
    ONNXFP32 --> HFModels
    ONNXINT8 --> HFModels
    
    HFModels --> ModelPy
    ModelPy --> InferencePy
    InferencePy --> RecordPredict
    InferencePy --> PredictPy
    InferencePy --> LocalIntegration
    InferencePy --> PipecatLocal
    HFModels --> FalAPI
```

**Key System Components:**

| Component | Purpose | Entry Point |
|-----------|---------|-------------|
| **Training** | Model training with quantization-aware training | `train.py`, `train_modal.py` |
| **Data Processing** | Convert raw audio to HuggingFace datasets | `datasets/scripts/raw_to_hf_dataset.py` |
| **Model Definition** | PyTorch model architecture | `model.py::SmartTurnV3Model` |
| **Inference** | ONNX Runtime inference | `inference.py::predict_endpoint()` |
| **Real-time Demo** | Microphone input with VAD | `record_and_predict.py` |
| **Batch Processing** | File-based prediction | `predict.py` |
| **Benchmarking** | Model evaluation | `benchmark.py` |

**Sources:** [README.md:136-147](), [README.md:155-159](), [README.md:84-86]()

## Core Components and Code Entities

The following sections detail the primary code entities that implement Smart Turn's functionality:

### Model Architecture Components

```mermaid
graph TB
    subgraph "model.py"
        SmartTurnV3["class SmartTurnV3Model"]
        WhisperBackbone["self.whisper_model<br/>WhisperModel.from_pretrained()"]
        WhisperEncoder["encoder layers"]
        LinearHead["nn.Linear(384, 1)<br/>classification head"]
    end
    
    subgraph "Preprocessing"
        FeatureExtractor["WhisperFeatureExtractor<br/>openai/whisper-tiny"]
        AudioPreprocess["preprocess_audio()<br/>16kHz conversion"]
        Padding["pad_or_truncate()<br/>8 second limit"]
    end
    
    subgraph "ONNX Export"
        ExportFP32["export_to_onnx_fp32()"]
        QuantizeINT8["quantize_onnx_model()"]
        ONNXFP32File["smart-turn-v3.1-fp32.onnx"]
        ONNXINT8File["smart-turn-v3.1.onnx"]
    end
    
    WhisperBackbone --> WhisperEncoder
    WhisperEncoder --> LinearHead
    SmartTurnV3 --> WhisperBackbone
    SmartTurnV3 --> LinearHead
    
    FeatureExtractor --> SmartTurnV3
    AudioPreprocess --> FeatureExtractor
    Padding --> AudioPreprocess
    
    SmartTurnV3 --> ExportFP32
    ExportFP32 --> ONNXFP32File
    ExportFP32 --> QuantizeINT8
    QuantizeINT8 --> ONNXINT8File
```

### Inference Pipeline Components

```mermaid
graph LR
    subgraph "inference.py"
        PredictEndpoint["predict_endpoint()<br/>Main API"]
        LoadModel["load_onnx_model()"]
        ONNXSession["onnxruntime.InferenceSession"]
        PostProcess["sigmoid + threshold"]
    end
    
    subgraph "Real-time Processing"
        RecordMain["record_and_predict.py::main()"]
        AudioCallback["audio_callback()"]
        SileroVAD["SileroVAD<br/>torch.hub.load()"]
        SegmentState["SegmentState enum"]
    end
    
    subgraph "Batch Processing"
        PredictMain["predict.py::main()"]
        LoadAudioFile["librosa.load()"]
    end
    
    LoadModel --> ONNXSession
    ONNXSession --> PredictEndpoint
    PredictEndpoint --> PostProcess
    
    RecordMain --> AudioCallback
    AudioCallback --> SileroVAD
    SileroVAD --> PredictEndpoint
    
    PredictMain --> LoadAudioFile
    LoadAudioFile --> PredictEndpoint
```

### Training Pipeline Components

```mermaid
graph TB
    subgraph "train.py"
        TrainMain["train()<br/>Main training function"]
        QATTrainer["QuantizationAwareTrainer"]
        ExternalEval["ExternalEvaluationCallback"]
        CalibDataset["CalibrationDataset"]
    end
    
    subgraph "train_modal.py"
        ModalApp["modal.App"]
        TrainingRun["training_run()<br/>L4 GPU"]
        QuantRun["quantization_run()<br/>128GB RAM"]
        BenchRun["benchmark_run()<br/>T4 GPU"]
    end
    
    subgraph "Data Loading"
        LoadDataset["load_dataset()<br/>HuggingFace"]
        AudioDataset["AudioDataset"]
        DataCollator["DataCollator"]
    end
    
    subgraph "Monitoring"
        ProgressLogger["ProgressLoggerCallback"]
        WandBLogger["WandBCallback"]
    end
    
    LoadDataset --> AudioDataset
    AudioDataset --> DataCollator
    DataCollator --> QATTrainer
    
    TrainMain --> QATTrainer
    QATTrainer --> ExternalEval
    QATTrainer --> ProgressLogger
    QATTrainer --> WandBLogger
    QATTrainer --> CalibDataset
    
    ModalApp --> TrainingRun
    TrainingRun --> TrainMain
    ModalApp --> QuantRun
    ModalApp --> BenchRun
```

**Primary Code Entities:**

| File | Key Classes/Functions | Purpose |
|------|----------------------|---------|
| `model.py` | `SmartTurnV3Model` | PyTorch model definition |
| `inference.py` | `predict_endpoint()`, `load_onnx_model()` | ONNX inference API |
| `train.py` | `QuantizationAwareTrainer`, `train()` | Training orchestration |
| `train_modal.py` | `training_run()`, `quantization_run()` | Modal cloud execution |
| `record_and_predict.py` | `audio_callback()`, `SegmentState` | Real-time VAD integration |
| `predict.py` | `main()` | Batch file processing |
| `benchmark.py` | `run_benchmarks()` | Model evaluation |
| `logger.py` | `ProgressLoggerCallback` | Training progress tracking |

**Sources:** [README.md:136-138](), [README.md:84-86](), [README.md:142-146]()

## Data Flow and Processing

Smart Turn operates on a recommended workflow that integrates with voice activity detection for optimal performance:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant VAD as "Silero VAD"
    participant Preprocess as "Audio Preprocessing"
    participant SmartTurn as "Smart Turn Model"
    participant Application as "Voice Application"
    
    Audio->>VAD: "Continuous audio stream"
    VAD->>VAD: "Detect speech segments"
    VAD->>Preprocess: "Audio segment on silence"
    Preprocess->>Preprocess: "Convert to 16kHz, truncate/pad"
    Preprocess->>SmartTurn: "Processed audio segment"
    SmartTurn->>SmartTurn: "Whisper feature extraction"
    SmartTurn->>SmartTurn: "Linear classifier prediction"
    SmartTurn->>Application: "Turn prediction (0|1) + probability"
    
    Note over VAD,SmartTurn: "If additional speech detected,<br/>re-run on entire turn recording"
```

The system is designed to work with lightweight VAD models like Silero VAD for speech segmentation, then apply Smart Turn's more sophisticated analysis to determine appropriate response timing.

**Sources:** [README.md:111-115]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page describes the Smart Turn v3 model architecture, detailing the Whisper Tiny backbone, linear classifier design, quantization strategy, and ONNX deployment format. For information about training the model, see [Training Pipeline](#3).

## Overview

Smart Turn v3 uses OpenAI's Whisper Tiny as a foundation model with a custom linear classifier head for binary turn detection. The model classifies audio segments as either "complete" (turn ended) or "incomplete" (turn continuing) by analyzing both acoustic and linguistic speech features across 23 supported languages.

```mermaid
flowchart LR
    subgraph "Audio Input"
        A["16kHz PCM Audio"]
    end
    
    subgraph "Smart Turn v3 Architecture"
        B["Whisper Tiny \n Encoder"]
        C["Linear Classifier \n Head"]
        D["Int8 Quantization"]
        
        B --> C
        C --> D
    end
    
    subgraph "Output"
        E["Binary Classification \n + Probability Score"]
    end
    
    A --> B
    D --> E
```

Sources: [README.md:135-136](), [README.md:22-24]()

## Base Model: Whisper Tiny

Smart Turn v3 is built on OpenAI's Whisper Tiny model, a lightweight transformer-based speech recognition model that serves as an excellent feature extractor for audio classification tasks. Key characteristics include:

- Approximately 8 million parameters (after quantization)
- Transformer encoder architecture with multiple attention layers
- Pre-trained on diverse multilingual speech data
- Support for 23 languages including Arabic, Chinese, English, Spanish, and others
- Optimized for CPU inference with int8 quantization

```mermaid
flowchart TD
    A["Raw Audio Input"] --> B["WhisperFeatureExtractor"]
    
    subgraph "Whisper Tiny Encoder"
        B --> C["Mel-spectrogram \n Feature Extraction"]
        C --> D["Positional Encoding"]
        D --> E["Transformer Encoder \n Layers"]
        
        subgraph "Encoder Layer Details"
            F["Self-Attention \n (embed_dim, num_heads)"]
            G["Feed Forward \n Network"]
            H["Layer Normalization"]
        end
        
        E --> F
        F --> G
        G --> H
    end
    
    H --> I["Contextual Audio \n Representations"]
```

Sources: [README.md:135-136](), [logger.py:58-70](), [README.md:24]()

## Smart Turn v3 Architecture Design

The Smart Turn v3 model combines Whisper Tiny's feature extraction capabilities with a purpose-built classification system for turn detection.

### Architecture Components

The complete architecture consists of:

1. **Whisper Encoder**: Pre-trained feature extraction backbone
2. **Attention Pooling**: Aggregates temporal features into fixed-size representations  
3. **Linear Classifier**: Multi-layer classification network for binary prediction
4. **Quantization Layer**: Int8 optimization for deployment efficiency

```mermaid
flowchart TD
    subgraph "SmartTurnV3Model Architecture"
        A["Audio Input \n (16kHz PCM)"] --> B["Whisper Encoder \n (Pre-trained)"]
        
        B --> C["Attention Pooling \n Layer"]
        
        subgraph "Classification Head"
            D["Linear Layer 1"]
            E["LayerNorm"]
            F["Linear Layer 2 \n (2 classes)"]
        end
        
        C --> D
        D --> E
        E --> F
        
        F --> G["Logits Output \n [incomplete, complete]"]
    end
    
    subgraph "Post-Processing"
        G --> H["Softmax"]
        H --> I["Binary Classification \n + Probability"]
    end
```

### Classification Head Structure

The classifier component uses a multi-layer design:

| Layer Type | Input Features | Output Features | Purpose |
|------------|---------------|-----------------|---------|
| Linear | `embed_dim` | Hidden size | Feature transformation |
| LayerNorm | Hidden size | Hidden size | Normalization |
| Linear | Hidden size | 2 | Binary classification |

Sources: [logger.py:72-81](), [logger.py:83-90]()

## Quantization Strategy

Smart Turn v3 implements int8 quantization for efficient CPU deployment:

```mermaid
flowchart LR
    subgraph "Training Phase"
        A["FP32 Model \n Training"] --> B["Quantization Aware \n Training (QAT)"]
    end
    
    subgraph "Export Phase"
        B --> C["PyTorch Model \n Export"]
        C --> D["ONNX FP32 \n Conversion"]
        D --> E["ONNX Int8 \n Quantization"]
    end
    
    subgraph "Deployment"
        E --> F["smart-turn-v3.0.onnx \n Production Model"]
    end
```

The quantization process:

1. **Quantization Aware Training**: Model learns to handle reduced precision during training
2. **ONNX Export**: Converts PyTorch model to ONNX format for cross-platform compatibility  
3. **Int8 Optimization**: Reduces model size by ~75% while maintaining accuracy
4. **CPU Optimization**: Enables fast inference without GPU requirements

Sources: [README.md:6](), [README.md:135-136]()

## Audio Processing Pipeline

Smart Turn v3 requires specific audio preprocessing to match Whisper's expected input format:

```mermaid
flowchart LR
    A["Raw Audio \n (Various formats)"] --> B["Resampling \n to 16kHz"]
    B --> C["Mono Channel \n Conversion"]
    C --> D["WhisperFeatureExtractor \n (Mel-spectrogram)"]
    D --> E["Truncation/Padding \n (8 seconds max)"]
    E --> F["Tensor Conversion \n input_features"]
```

### Processing Steps

The audio preprocessing pipeline:

1. **Resampling**: Converts audio to 16kHz sample rate required by Whisper
2. **Channel Reduction**: Ensures mono audio input  
3. **Feature Extraction**: Transforms audio to mel-spectrogram features using `WhisperFeatureExtractor`
4. **Length Normalization**: Truncates from beginning or pads to fit maximum 8-second duration
5. **Tensor Format**: Converts to PyTorch tensor format for model input

### Input Specifications

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Sample Rate | 16kHz | Whisper requirement |
| Channels | 1 (mono) | Consistent input format |
| Max Duration | 8 seconds | Model context window |
| Feature Type | Mel-spectrogram | Whisper-compatible features |

Sources: [README.md:109-115]()

## Inference Implementation

Smart Turn v3 inference uses ONNX Runtime for optimized CPU execution:

```mermaid
flowchart TD
    A["Audio Input"] --> B["WhisperFeatureExtractor \n preprocessing"]
    B --> C["ONNX InferenceSession \n smart-turn-v3.0.onnx"]
    C --> D["Logits Output \n [incomplete, complete]"]
    D --> E["Softmax \n Activation"]
    E --> F["Binary Prediction \n + Probability Score"]
    
    subgraph "predict_endpoint Function"
        G["Audio preprocessing"]
        H["Model inference"]  
        I["Result processing"]
        
        G --> H
        H --> I
    end
```

### Inference Pipeline

The complete inference process:

1. **Audio Preprocessing**: Uses `WhisperFeatureExtractor` to convert raw audio to model inputs
2. **ONNX Inference**: Executes `smart-turn-v3.0.onnx` model using ONNX Runtime
3. **Logit Processing**: Applies softmax to convert raw logits to probabilities
4. **Classification**: Returns binary prediction (0/1) and confidence score

### Performance Characteristics

| Environment | Inference Time | Notes |
|-------------|---------------|-------|
| CPU | ~12ms | Optimized int8 model |
| GPU | <5ms | Optional acceleration |
| Memory | <100MB | Quantized model size |

Sources: [README.md:8](), [README.md:88-90]()

## Code Integration

The Smart Turn v3 architecture is implemented across several key components:

### Core Components

| Component | Class/Function | File | Purpose |
|-----------|---------------|------|---------|
| Model Class | `SmartTurnV3Model` | model.py | Main architecture definition |
| Feature Extraction | `WhisperFeatureExtractor` | inference.py | Audio preprocessing |
| Inference Engine | `predict_endpoint()` | inference.py | ONNX-based prediction |
| Training System | `QuantizationAwareTrainer` | train.py | QAT training implementation |
| Model Export | ONNX conversion utilities | train.py | PyTorch to ONNX pipeline |

### Architecture Inspection

The codebase includes detailed model structure logging:

```mermaid
flowchart TD
    subgraph "Model Structure Logging"
        A["log_model_structure()"] --> B["Parameter Counting"]
        A --> C["Encoder Layer Analysis"]
        A --> D["Classifier Structure"]
        A --> E["Attention Pooling Details"]
        A --> F["Whisper Configuration"]
    end
    
    subgraph "Logged Information"
        B --> G["Total/Trainable Parameters"]
        C --> H["Layer Count, embed_dim, num_heads"]
        D --> I["Linear Layer Dimensions"]
        E --> J["Pooling Layer Structure"]
        F --> K["d_model, encoder_layers"]
    end
```

Sources: [logger.py:46-101](), [README.md:88-90]()

## Performance and Optimization

Smart Turn v3 represents significant improvements over previous versions:

### Current Performance

- **Inference Speed**: ~12ms on CPU (50x improvement)
- **Model Size**: 8M parameters after int8 quantization  
- **Language Support**: 23 languages vs. English-only in earlier versions
- **Deployment**: CPU-only inference, no GPU required

### Architecture Evolution

```mermaid
flowchart TD
    subgraph "Smart Turn v3 Achievements"
        A["Whisper Tiny \n Backbone"]
        B["Int8 Quantization \n Applied"]
        C["CPU Optimization \n Achieved"]
        D["Multi-language \n Support"]
    end
    
    subgraph "Future Directions"
        E["Text Conditioning \n for specialized modes"]
        F["Additional Language \n Support"]
        G["Architecture \n Experiments"]
        H["Further Optimization \n Techniques"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

### Planned Enhancements

1. **Text Conditioning**: Adding context awareness for specialized input modes (credit cards, phone numbers, addresses)
2. **Architecture Experiments**: Testing alternative classification head designs and pooling strategies
3. **Additional Languages**: Expanding beyond current 23-language support
4. **Platform Support**: Enhanced training platform compatibility (Colab, additional cloud providers)

Sources: [README.md:6-8](), [README.md:127-131](), [README.md:180-184]()

## Technical Specifications

The model architecture has the following technical specifications:

| Parameter | Value |
|-----------|-------|
| Base Model | facebook/w2v-bert-2.0 |
| Model Type | Wav2Vec2BertForSequenceClassification |
| Output Classes | 2 (Complete/Incomplete) |
| Input Sample Rate | 16kHz |
| Max Input Length | 800 (approximately 5 seconds) |
| Frozen Layers | Configurable (default: 10) |
| Parameter Count | ~580M (base model) + classification head |

Sources: [train.py:40-81](), [README.md:86-93]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)
- [train.py](train.py)

</details>



This document describes the comprehensive training pipeline for the Smart Turn v3 model. The pipeline implements Quantization Aware Training (QAT) on a Whisper Tiny backbone with a custom linear classifier for turn detection in conversational speech. For information about the model architecture itself, see [Model Architecture](#2), and for details on using the trained model for inference, see [Inference Systems](#4).

The training pipeline runs exclusively on Modal cloud infrastructure with experiment tracking through Weights & Biases, and produces both PyTorch and ONNX quantized models for deployment.

## Pipeline Overview

Smart Turn v3 Training Pipeline Architecture:

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        HF_TRAIN["smart-turn-data-v3-train"] --> LOAD_TRAIN["load_dataset_at()"]
        HF_TEST["smart-turn-data-v3-test"] --> LOAD_TEST["load_dataset_at()"]
        LOAD_TRAIN --> SPLIT["train_test_split()"]
        SPLIT --> TRAIN_DS["OnDemandWhisperDataset"]
        SPLIT --> EVAL_DS["OnDemandWhisperDataset"]
        LOAD_TEST --> TEST_DS["Test Datasets"]
    end
    
    subgraph "Model Architecture"
        WHISPER["openai/whisper-tiny"] --> SMART_TURN["SmartTurnV3Model"]
        SMART_TURN --> ENCODER["WhisperEncoder"]
        SMART_TURN --> POOL_ATT["pool_attention"]
        SMART_TURN --> CLASSIFIER["classifier"]
    end
    
    subgraph "Training Process"
        TRAIN_DS --> QAT_TRAINER["QuantizationAwareTrainer"]
        EVAL_DS --> QAT_TRAINER
        SMART_TURN --> QAT_TRAINER
        QAT_TRAINER --> QAT_PREP["_prepare_model_for_qat()"]
        QAT_TRAINER --> TRAIN_LOOP["training_step()"]
        EXT_EVAL["ExternalEvaluationCallback"] --> QAT_TRAINER
        TEST_DS --> EXT_EVAL
    end
    
    subgraph "Export Pipeline"
        QAT_TRAINER --> PYTORCH_MODEL["quantized_model.pth"]
        QAT_TRAINER --> ONNX_FP32["export_to_onnx_fp32()"]
        ONNX_FP32 --> CALIB_DS["CalibrationDataset"]
        CALIB_DS --> ONNX_INT8["quantize_onnx_model()"]
        ONNX_INT8 --> FINAL_ONNX["smart-turn-v3.0.onnx"]
    end
    
    subgraph "Infrastructure"
        MODAL["Modal Cloud L4 GPU"]
        WANDB["Weights & Biases"]
        VOLUME["Modal Volume /data"]
    end
    
    MODAL --> QAT_TRAINER
    QAT_TRAINER --> WANDB
    VOLUME --> LOAD_TRAIN
    VOLUME --> LOAD_TEST
    PYTORCH_MODEL --> VOLUME
    FINAL_ONNX --> VOLUME
```

Sources: [train.py:789-941](), [train.py:435-484](), [train.py:77-151]()

## Configuration Parameters

The Smart Turn v3 training pipeline is configured through the `CONFIG` dictionary that controls model architecture, training hyperparameters, and quantization settings:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_name` | Whisper backbone model | `openai/whisper-tiny` |
| `datasets_training` | Training dataset paths | `["/data/datasets/smart-turn-data-v3-train"]` |
| `datasets_test` | Test dataset paths | `["/data/datasets/smart-turn-data-v3-test"]` |
| `learning_rate` | Learning rate for optimizer | `5e-5` |
| `num_epochs` | Number of training epochs (overfitting beyond 4) | `4` |
| `train_batch_size` | Training batch size | `384` |
| `eval_batch_size` | Evaluation batch size | `128` |
| `warmup_ratio` | Learning rate warmup ratio | `0.2` |
| `weight_decay` | Weight decay for regularization | `0.01` |
| `qat_start_epoch` | Epoch to start quantization aware training | `1` |
| `quantization_backend` | Quantization backend | `fbgemm` |
| `onnx_opset_version` | ONNX export opset version | `20` |
| `calibration_dataset_size` | Samples for quantization calibration | `256` |

Sources: [train.py:53-75]()

## Dataset Management

The Smart Turn v3 pipeline uses `prepare_datasets_ondemand()` to load and process datasets with lazy audio preprocessing through `OnDemandWhisperDataset`:

```mermaid
flowchart TD
    subgraph "Dataset Loading"
        TRAIN_PATHS["/data/datasets/smart-turn-data-v3-train"] --> LOAD_TRAIN["load_dataset_at()"]
        TEST_PATHS["/data/datasets/smart-turn-data-v3-test"] --> LOAD_TEST["load_dataset_at()"]
    end
    
    subgraph "Training Split"
        LOAD_TRAIN --> SPLIT["train_test_split(test_size=0.1)"]
        SPLIT --> TRAIN_90["training_splits (90%)"]
        SPLIT --> EVAL_10["eval_splits (10%)"]
        TRAIN_90 --> MERGE_TRAIN["concatenate_datasets()"]
        EVAL_10 --> MERGE_EVAL["concatenate_datasets()"]
    end
    
    subgraph "Dataset Wrapping"
        MERGE_TRAIN --> WRAP_TRAIN["OnDemandWhisperDataset"]
        MERGE_EVAL --> WRAP_EVAL["OnDemandWhisperDataset"]
        LOAD_TEST --> WRAP_TEST["OnDemandWhisperDataset"]
        WHISPER_FE["WhisperFeatureExtractor"] --> WRAP_TRAIN
        WHISPER_FE --> WRAP_EVAL
        WHISPER_FE --> WRAP_TEST
    end
    
    subgraph "Audio Processing"
        WRAP_TRAIN --> TRUNCATE["truncate_audio_to_last_n_seconds(8)"]
        TRUNCATE --> FEATURE_EXTRACT["feature_extractor()"]
        FEATURE_EXTRACT --> INPUT_FEATURES["input_features (1,80,800)"]
        ENDPOINT_BOOL["endpoint_bool"] --> LABELS["labels (0|1)"]
    end
    
    subgraph "Data Collation"
        INPUT_FEATURES --> COLLATOR["WhisperDataCollator"]
        LABELS --> COLLATOR
        COLLATOR --> BATCH["Batched Training Data"]
    end
```

The `OnDemandWhisperDataset` processes audio on-demand during training, converting raw audio arrays to Whisper log-mel spectrogram features with 8-second truncation. Each sample includes language and filler metadata for evaluation callbacks.

Sources: [train.py:435-484](), [train.py:378-412](), [train.py:414-432](), [train.py:371-375]()

## Model Architecture and Initialization

The `SmartTurnV3Model` extends `WhisperPreTrainedModel` with a custom classification head and attention pooling mechanism:

```mermaid
flowchart TD
    subgraph "SmartTurnV3Model Architecture"
        WHISPER_CONFIG["WhisperConfig"] --> ENCODER["WhisperEncoder"]
        ENCODER --> HIDDEN_STATES["last_hidden_state (batch, seq, 384)"]
        
        HIDDEN_STATES --> POOL_ATT["pool_attention"]
        POOL_ATT --> LINEAR1["Linear(384 -> 256)"]
        LINEAR1 --> TANH["Tanh()"]
        TANH --> LINEAR2["Linear(256 -> 1)"]
        LINEAR2 --> ATT_WEIGHTS["attention_weights"]
        
        HIDDEN_STATES --> WEIGHTED_SUM["torch.sum(hidden * attention)"]
        ATT_WEIGHTS --> WEIGHTED_SUM
        WEIGHTED_SUM --> POOLED["pooled (batch, 384)"]
        
        POOLED --> CLASSIFIER["classifier"]
        CLASSIFIER --> CLASS_LINEAR1["Linear(384 -> 256)"]
        CLASS_LINEAR1 --> LAYERNORM["LayerNorm(256)"]
        LAYERNORM --> GELU1["GELU()"]
        GELU1 --> DROPOUT["Dropout(0.1)"]
        DROPOUT --> CLASS_LINEAR2["Linear(256 -> 64)"]
        CLASS_LINEAR2 --> GELU2["GELU()"]
        GELU2 --> CLASS_LINEAR3["Linear(64 -> 1)"]
        CLASS_LINEAR3 --> LOGITS["logits"]
        LOGITS --> SIGMOID["torch.sigmoid()"]
        SIGMOID --> PROBS["probabilities"]
    end
    
    subgraph "Loss Computation"
        PROBS --> BCE["BCEWithLogitsLoss"]
        LABELS["labels (0|1)"] --> POS_WEIGHT["dynamic pos_weight"]
        POS_WEIGHT --> BCE
        BCE --> LOSS["loss"]
    end
```

The model uses attention pooling to aggregate sequence representations and dynamic positive class weighting based on batch statistics to handle class imbalance.

Sources: [train.py:77-151]()

## Quantization Aware Training (QAT)

The `QuantizationAwareTrainer` extends HuggingFace's `Trainer` to implement quantization aware training, which prepares the model for efficient INT8 deployment:

```mermaid
flowchart TD
    subgraph "QAT Preparation Flow"
        TRAINING_STEP["training_step()"] --> QAT_CHECK["epoch >= qat_start_epoch?"]
        QAT_CHECK -->|Yes| PREPARE_QAT["_prepare_model_for_qat()"]
        QAT_CHECK -->|No| NORMAL_TRAINING["Regular Training"]
        
        PREPARE_QAT --> SET_BACKEND["torch.backends.quantized.engine = 'fbgemm'"]
        SET_BACKEND --> GET_QCONFIG["torch.quantization.get_default_qat_qconfig()"]
        GET_QCONFIG --> APPLY_QCONFIG["model.qconfig = qconfig"]
        
        APPLY_QCONFIG --> EXCLUDE_LAYERS["Exclude Embedding & Normalization"]
        EXCLUDE_LAYERS --> EMBEDDING["torch.nn.Embedding.qconfig = None"]
        EXCLUDE_LAYERS --> LAYERNORM["torch.nn.LayerNorm.qconfig = None"]
        
        EMBEDDING --> PREPARE["torch.quantization.prepare_qat()"]
        LAYERNORM --> PREPARE
        PREPARE --> QAT_ENABLED["qat_enabled = True"]
    end
    
    subgraph "Training Types"
        QAT_ENABLED --> FAKE_QUANT["Fake Quantization Training"]
        NORMAL_TRAINING --> REGULAR["FP32 Training"]
        FAKE_QUANT --> QUANT_NODES["Quantization Observer Nodes"]
        REGULAR --> FP32_NODES["Regular FP32 Operations"]
    end
```

QAT starts at epoch 1 (after initial warm-up) and excludes embedding and normalization layers from quantization to maintain model accuracy.

Sources: [train.py:219-264]()

## Training Process and Callbacks

The training process uses `QuantizationAwareTrainer` with specialized callbacks for comprehensive evaluation and monitoring:

```mermaid
flowchart TD
    subgraph "Training Configuration"
        TRAINING_ARGS["TrainingArguments"] --> OUTPUT_DIR["/data/output/run_name"]
        TRAINING_ARGS --> BATCH_SIZES["train:384, eval:128"]
        TRAINING_ARGS --> EPOCHS["num_epochs: 4"]
        TRAINING_ARGS --> LR_SCHEDULE["cosine scheduler"]
        TRAINING_ARGS --> EVAL_STRATEGY["eval every 500 steps"]
    end
    
    subgraph "Trainer Setup"
        QAT_TRAINER["QuantizationAwareTrainer"] --> TRAIN_DS["OnDemandWhisperDataset"]
        QAT_TRAINER --> EVAL_DS["OnDemandWhisperDataset"]
        QAT_TRAINER --> COMPUTE_METRICS["compute_metrics()"]
        QAT_TRAINER --> DATA_COLLATOR["WhisperDataCollator"]
        QAT_TRAINER --> QAT_CONFIG["qat_config"]
    end
    
    subgraph "Callback System"
        EARLY_STOP["EarlyStoppingCallback(patience=5)"] --> QAT_TRAINER
        PROGRESS_LOG["ProgressLoggerCallback"] --> QAT_TRAINER
        EXT_EVAL["ExternalEvaluationCallback"] --> QAT_TRAINER
        
        EXT_EVAL --> TEST_DATASETS["test_datasets"]
        EXT_EVAL --> LANG_METRICS["Language-specific metrics"]
        EXT_EVAL --> FILLER_METRICS["Midfiller analysis"]
        EXT_EVAL --> WANDB_LOG["wandb.log()"]
    end
    
    subgraph "Metrics Computation"
        PREDICTIONS["trainer.predict()"] --> PROCESS_PRED["process_predictions()"]
        PROCESS_PRED --> PROBS["probs = logits.squeeze()"]
        PROCESS_PRED --> BINARY["preds = (probs > 0.5)"]
        BINARY --> CONFUSION["confusion_matrix()"]
        PROBS --> HIST["wandb.Histogram()"]
    end
```

The `ExternalEvaluationCallback` evaluates on all test datasets at each evaluation step, computing detailed metrics by language and filler types, and logging comprehensive statistics to Weights & Biases.

Sources: [train.py:850-872](), [train.py:541-697](), [train.py:699-717]()

## Evaluation and Metrics

The Smart Turn v3 pipeline implements comprehensive evaluation through `compute_metrics()` and specialized visualization functions:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Accuracy | Ratio of correct predictions | `accuracy_score(labels, preds)` |
| Precision | True positives / (True positives + False positives) | `precision_score(labels, preds)` |
| Recall | True positives / (True positives + False negatives) | `recall_score(labels, preds)` |
| F1 Score | Harmonic mean of precision and recall | `f1_score(labels, preds)` |
| Confusion Matrix | Detailed breakdown of predictions | `confusion_matrix(labels, preds)` |

```mermaid
flowchart TD
    subgraph "Metrics Pipeline"
        EVAL_PRED["(logits, labels)"] --> PROCESS["process_predictions()"]
        PROCESS --> PROBS["probs = logits.squeeze()"]
        PROCESS --> PREDS["preds = (probs > 0.5)"]
        
        PREDS --> CONFUSION["confusion_matrix()"]
        CONFUSION --> TN_FP_FN_TP["tn, fp, fn, tp"]
        
        PREDS --> SKLEARN_METRICS["sklearn metrics"]
        SKLEARN_METRICS --> ACCURACY["accuracy_score()"]
        SKLEARN_METRICS --> PRECISION["precision_score()"]
        SKLEARN_METRICS --> RECALL["recall_score()"]
        SKLEARN_METRICS --> F1["f1_score()"]
    end
    
    subgraph "Visualization"
        EVALUATE_PLOT["evaluate_and_plot()"] --> CM_PLOT["Confusion Matrix Plot"]
        EVALUATE_PLOT --> PROB_DIST["Probability Distribution"]
        CM_PLOT --> SEABORN["sns.heatmap()"]
        PROB_DIST --> MATPLOTLIB["plt.hist()"]
        SEABORN --> WANDB_IMG["wandb.Image()"]
        MATPLOTLIB --> WANDB_IMG
    end
    
    subgraph "External Evaluation"
        EXT_EVAL_CB["ExternalEvaluationCallback"] --> LANG_BREAKDOWN["Language-specific metrics"]
        EXT_EVAL_CB --> FILLER_BREAKDOWN["Midfiller analysis"]
        LANG_BREAKDOWN --> CATEGORY_METRICS["_process_category_metrics()"]
        FILLER_BREAKDOWN --> CATEGORY_METRICS
        CATEGORY_METRICS --> WANDB_LOG["wandb.log()"]
    end
```

The evaluation system provides detailed breakdowns by language and midfiller categories, tracking performance variance across different linguistic contexts and speech patterns.

Sources: [train.py:699-717](), [train.py:720-777](), [train.py:601-697]()

## Modal Cloud Execution

The Smart Turn v3 training pipeline runs exclusively on Modal cloud infrastructure with dedicated GPU resources and persistent storage:

```mermaid
flowchart TD
    subgraph "Modal Application Setup"
        APP["modal.App('endpointing-training')"] --> VOLUME["modal.Volume('endpointing')"]
        APP --> IMAGE["debian_slim + PyTorch stack"]
        IMAGE --> DEPS["transformers, datasets, wandb, onnx"]
    end
    
    subgraph "Function Configuration"
        TRAINING_RUN["@app.function()"] --> GPU["gpu='L4'"]
        TRAINING_RUN --> MEMORY["memory=8192"]
        TRAINING_RUN --> CPU["cpu=6.0"]
        TRAINING_RUN --> TIMEOUT["timeout=86400"]
        TRAINING_RUN --> SECRETS["wandb-secret"]
        TRAINING_RUN --> VOLUME_MOUNT["/data"]
    end
    
    subgraph "Execution Flow"
        LOCAL_ENTRY["@app.local_entrypoint()"] --> MAIN["main(run_number)"]
        MAIN --> REMOTE["training_run.remote()"]
        REMOTE --> MODAL_WORKER["Modal Worker (L4 GPU)"]
        MODAL_WORKER --> TRAINING_LOGIC["training_run()"]
    end
    
    subgraph "Data Persistence"
        VOLUME_MOUNT --> DATASETS["/data/datasets/"]
        VOLUME_MOUNT --> OUTPUTS["/data/output/"]
        OUTPUTS --> MODEL_SAVE["final_model/"]
        OUTPUTS --> EXPORTS["exports/"]
        EXPORTS --> ONNX_MODELS["model_fp32.onnx, model_int8.onnx"]
    end
```

The training runs on L4 GPUs with 8GB memory, 6 CPU cores, and 24-hour timeout. All datasets and model outputs persist in Modal volumes for subsequent use.

**Execution Command:**
```bash
modal run train.py --run-number 01
```

Sources: [train.py:34-51](), [train.py:780-788](), [train.py:943-945]()

## Experiment Tracking with Weights & Biases

The pipeline provides comprehensive experiment tracking through Weights & Biases integration with detailed metrics and visualization:

```mermaid
flowchart TD
    subgraph "Wandb Initialization"
        WANDB_INIT["wandb.init()"] --> PROJECT["project='speech-endpointing'"]
        WANDB_INIT --> RUN_NAME["name=f'v3-{timestamp}_run{num}'"]
        WANDB_INIT --> CONFIG_LOG["config=CONFIG"]
        WANDB_INIT --> METRIC_DEF["define_metric('exttest/*')"]
    end
    
    subgraph "Training Metrics"
        TRAINER["QuantizationAwareTrainer"] --> TRAIN_LOSS["train/loss"]
        TRAINER --> EVAL_METRICS["eval/accuracy, eval/f1"]
        TRAINER --> LR_SCHEDULE["train/learning_rate"]
        TRAINER --> GLOBAL_STEP["train/global_step"]
    end
    
    subgraph "External Evaluation Metrics"
        EXT_EVAL["ExternalEvaluationCallback"] --> DATASET_METRICS["exttest/{dataset_name}_accuracy"]
        EXT_EVAL --> PROB_HIST["exttest/{dataset_name}_prob_dist"]
        EXT_EVAL --> LANG_METRICS["exttest/lang_{language}_accuracy"]
        EXT_EVAL --> FILLER_METRICS["exttest/midfiller_{type}_f1"]
        EXT_EVAL --> SUMMARY_STATS["exttest/mean_accuracy"]
    end
    
    subgraph "Final Evaluation"
        EVAL_PLOT["evaluate_and_plot()"] --> CONFUSION_IMG["final/confusion_matrix_{split}"]
        EVAL_PLOT --> PROB_DIST_IMG["final/probability_distribution_{split}"]
        EVAL_PLOT --> FINAL_METRICS["final/{split}_accuracy"]
    end
    
    subgraph "Export Tracking"
        EXPORT_SUCCESS["export/onnx_fp32_success"] --> WANDB_LOG["wandb.log()"]
        QUANTIZE_SUCCESS["export/onnx_int8_success"] --> WANDB_LOG
        TEST_SUCCESS["export/onnx_test_success"] --> WANDB_LOG
    end
```

Each run tracks configuration parameters, training progress, detailed test performance across languages and filler types, export success status, and visual artifacts including confusion matrices and probability distributions.

Sources: [train.py:801-807](), [train.py:571](), [train.py:770-775](), [train.py:896-926]()

## Model Export Pipeline

The Smart Turn v3 training pipeline exports models in multiple formats for different deployment scenarios:

```mermaid
flowchart TD
    subgraph "PyTorch Model Export"
        QAT_MODEL["trainer.model (QAT)"] --> EVAL_CPU["model.eval().cpu()"]
        EVAL_CPU --> QUANTIZED_CONVERT["torch.quantization.convert()"]
        QUANTIZED_CONVERT --> SAVE_PYTORCH["quantized_model.pth"]
        FEATURE_EXT["WhisperFeatureExtractor"] --> SAVE_PRETRAINED["feature_extractor.save_pretrained()"]
    end
    
    subgraph "ONNX Export Pipeline"
        QAT_MODEL --> ONNX_WRAPPER["ONNXExportWrapper"]
        ONNX_WRAPPER --> STRIP_QAT["_strip_qat()"]
        STRIP_QAT --> DISABLE_OBSERVERS["disable_fake_quant()"]
        DISABLE_OBSERVERS --> TORCH_ONNX["torch.onnx.export()"]
        TORCH_ONNX --> ONNX_FP32["model_fp32.onnx"]
        
        ONNX_FP32 --> QUANT_PREPROCESS["quant_pre_process()"]
        QUANT_PREPROCESS --> CALIBRATION["CalibrationDataset"]
        CALIBRATION --> QUANTIZE_STATIC["quantize_static()"]
        QUANTIZE_STATIC --> ONNX_INT8["model_int8.onnx"]
    end
    
    subgraph "Calibration Process"
        TRAIN_DATASET["training dataset"] --> STRATIFIED["Stratified sampling"]
        STRATIFIED --> POS_SAMPLES["256 positive samples"]
        STRATIFIED --> NEG_SAMPLES["256 negative samples"]
        POS_SAMPLES --> CALIB_READER["ONNXCalibrationDataReader"]
        NEG_SAMPLES --> CALIB_READER
        CALIB_READER --> CALIBRATION
    end
    
    subgraph "Export Verification"
        ONNX_INT8 --> LOAD_CHECK["onnx.load()"]
        LOAD_CHECK --> CHECKER["onnx.checker.check_model()"]
        ONNX_INT8 --> ORT_SESSION["ort.InferenceSession()"]
        ORT_SESSION --> TEST_INPUT["test inference"]
        TEST_INPUT --> VERIFY_OUTPUT["verify output shape"]
    end
```

**Export Specifications:**
- **PyTorch Model**: Quantized INT8 model with calibrated weights for CPU inference
- **ONNX FP32**: Full precision model for maximum compatibility
- **ONNX INT8**: Quantized model using QDQ format with MinMax calibration, targeting Conv/MatMul/Gemm operations
- **Calibration**: Balanced sampling of 256 positive + 256 negative examples for quantization calibration

The ONNX INT8 model achieves significant size reduction (~4x) while maintaining inference accuracy, making it suitable for edge deployment scenarios.

Sources: [train.py:266-324](), [train.py:326-361](), [train.py:153-217](), [train.py:877-926]()

## Conclusion

The training pipeline provides a complete solution for fine-tuning the Wav2Vec2BERT model for turn detection. By following the steps outlined in this document, you can:

1. Configure the training process
2. Prepare and process datasets
3. Train the model locally or in the cloud
4. Monitor training progress and metrics
5. Export the model for inference

The pipeline is designed to be flexible and extensible, allowing for experimentation with different datasets, model configurations, and training strategies.

---

# Page: Local Training

# Local Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document covers the local training workflow for Smart Turn v3.1 using the `train.py` script. Local training runs on your development machine or on-premise hardware and is suitable for model iteration, experimentation, and smaller-scale training runs. For distributed cloud training on Modal's infrastructure, see [Cloud Training with Modal](#3.2). For the quantization process that produces the CPU-optimized model, see [Model Quantization](#3.3).

**Sources:** [train.py:1-801]()

---

## Training Configuration

The training process is controlled by a centralized `CONFIG` dictionary that defines hyperparameters, dataset sources, and export settings.

### Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `run_name_prefix` | `"v3.1"` | Prefix for W&B run names |
| `base_model_name` | `"openai/whisper-tiny"` | HuggingFace model identifier for Whisper backbone |
| `datasets_training` | `["smart-turn-data-v3.1-train"]` | List of training dataset paths |
| `datasets_test` | `["smart-turn-data-v3.1-test"]` | List of test dataset paths |
| `learning_rate` | `5e-5` | Initial learning rate for optimizer |
| `num_epochs` | `4` | Number of training epochs |
| `train_batch_size` | `384` | Batch size for training |
| `eval_batch_size` | `128` | Batch size for evaluation |
| `warmup_ratio` | `0.2` | Proportion of steps for learning rate warmup |
| `weight_decay` | `0.01` | L2 regularization coefficient |
| `eval_steps` | `500` | Evaluation frequency in steps |
| `save_steps` | `500` | Checkpoint save frequency in steps |
| `logging_steps` | `100` | Logging frequency in steps |
| `onnx_opset_version` | `18` | ONNX opset version for export |
| `calibration_dataset_size` | `1024` | Number of samples for INT8 calibration |

**Sources:** [train.py:29-49]()

---

## Training Architecture

```mermaid
graph TB
    subgraph "Initialization Phase"
        Config["CONFIG dictionary<br/>train.py:29-49"]
        WandB["wandb.init()<br/>Project: speech-endpointing"]
        Model["SmartTurnV3Model.from_pretrained()<br/>base_model_name"]
        FeatureExt["WhisperFeatureExtractor<br/>chunk_length=8"]
    end
    
    subgraph "Dataset Pipeline"
        LoadDS["load_dataset_at()<br/>HF or local disk"]
        TrainSplit["train_test_split()<br/>90/10 split"]
        Concatenate["concatenate_datasets()<br/>merge all sources"]
        Wrap["OnDemandSmartTurnDataset<br/>lazy preprocessing"]
        Collator["SmartTurnDataCollator<br/>batch assembly"]
    end
    
    subgraph "Training Loop"
        TrainArgs["TrainingArguments<br/>output_dir, batch_size, etc"]
        Trainer["Trainer<br/>HuggingFace Transformers"]
        ProgCallback["ProgressLoggerCallback<br/>logging_steps=100"]
        EvalCallback["ExternalEvaluationCallback<br/>test dataset evaluation"]
        TrainRun["trainer.train()<br/>epochs=4"]
    end
    
    subgraph "Export Phase"
        SaveModel["trainer.save_model()<br/>final_model/"]
        ExportONNX["export_to_onnx_fp32()<br/>model_fp32.onnx"]
        Verify["ONNX verification<br/>batch size 1 and 2"]
    end
    
    Config --> WandB
    Config --> Model
    Config --> FeatureExt
    Config --> LoadDS
    
    LoadDS --> TrainSplit
    TrainSplit --> Concatenate
    Concatenate --> Wrap
    FeatureExt --> Wrap
    Wrap --> Collator
    
    Config --> TrainArgs
    Model --> Trainer
    TrainArgs --> Trainer
    Wrap --> Trainer
    Collator --> Trainer
    ProgCallback --> Trainer
    EvalCallback --> Trainer
    
    Trainer --> TrainRun
    TrainRun --> SaveModel
    SaveModel --> ExportONNX
    ExportONNX --> Verify
    
    WandB -.-> TrainRun
    WandB -.-> EvalCallback
```

**Sources:** [train.py:659-758](), [train.py:377-430](), [train.py:718-743]()

---

## Core Training Components

### Model Initialization

The training process uses `SmartTurnV3Model`, which extends `WhisperPreTrainedModel` with a custom classifier head.

```mermaid
graph LR
    Pretrained["openai/whisper-tiny<br/>HuggingFace Hub"]
    FromPretrained["SmartTurnV3Model.from_pretrained()<br/>train.py:678"]
    Encoder["WhisperEncoder<br/>frozen layers"]
    PoolAttn["pool_attention<br/>Sequential(Linear, Tanh, Linear)"]
    Classifier["classifier<br/>Sequential(Linear, LayerNorm, GELU, Dropout, Linear, GELU, Linear)"]
    
    Pretrained --> FromPretrained
    FromPretrained --> Encoder
    FromPretrained --> PoolAttn
    FromPretrained --> Classifier
```

The model initialization includes custom weight initialization for the classifier and attention pooling layers, with weights drawn from normal distribution (mean=0.0, std=0.1) and biases initialized to zero.

**Sources:** [train.py:52-123](), [train.py:678]()

---

### Dataset Preparation

The `prepare_datasets_ondemand()` function orchestrates dataset loading, splitting, and wrapping.

```mermaid
graph TB
    subgraph "Dataset Loading"
        TrainPath["datasets_training<br/>CONFIG parameter"]
        TestPath["datasets_test<br/>CONFIG parameter"]
        LoadFunc["load_dataset_at()<br/>train.py:305-309"]
    end
    
    subgraph "Train/Eval Split"
        SplitFunc["train_test_split()<br/>test_size=0.1, seed=42"]
        TrainSplit["90% training"]
        EvalSplit["10% evaluation"]
    end
    
    subgraph "Wrapping"
        OnDemand["OnDemandSmartTurnDataset<br/>train.py:319-353"]
        FeatureExtractor["WhisperFeatureExtractor<br/>chunk_length=8"]
        Truncate["truncate_audio_to_last_n_seconds()<br/>n_seconds=8"]
    end
    
    TrainPath --> LoadFunc
    TestPath --> LoadFunc
    LoadFunc --> SplitFunc
    SplitFunc --> TrainSplit
    SplitFunc --> EvalSplit
    
    TrainSplit --> OnDemand
    EvalSplit --> OnDemand
    FeatureExtractor --> OnDemand
    OnDemand --> Truncate
```

The `OnDemandSmartTurnDataset` class performs lazy preprocessing, converting raw audio to log-mel spectrograms only when samples are accessed. This approach:
- Reduces memory footprint during dataset loading
- Allows for dynamic audio truncation to the last 8 seconds
- Enables on-the-fly feature extraction with normalization

**Sources:** [train.py:377-430](), [train.py:319-353](), [train.py:312-316]()

---

### Data Collation

The `SmartTurnDataCollator` assembles batches from individual samples, handling both required and optional metadata fields.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `input_features` | `torch.Tensor` | Yes | Log-mel spectrogram (batch_size, 80, 800) |
| `labels` | `torch.Tensor` | Yes | Binary labels (1=complete, 0=incomplete) |
| `language` | `List[str]` | No | ISO 639-3 language codes |
| `midfiller` | `List[Optional[str]]` | No | Mid-utterance filler words |
| `endfiller` | `List[Optional[str]]` | No | End-of-utterance filler words |

**Sources:** [train.py:356-374]()

---

### Training Arguments

The `TrainingArguments` object configures the HuggingFace Trainer with Smart Turn-specific settings:

```python
TrainingArguments(
    output_dir=f"/data/output/{run_name}",
    per_device_train_batch_size=384,
    per_device_eval_batch_size=128,
    num_train_epochs=4,
    eval_strategy=IntervalStrategy.STEPS,
    eval_steps=500,
    save_steps=500,
    logging_steps=100,
    learning_rate=5e-5,
    warmup_ratio=0.2,
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    dataloader_num_workers=6,
    dataloader_prefetch_factor=4,
    disable_tqdm=True,
    report_to=["wandb"]
)
```

Key design decisions:
- **Cosine learning rate schedule** with 20% warmup for stable convergence
- **Disabled tqdm** in favor of custom `ProgressLoggerCallback` for cleaner logging
- **6 dataloader workers** with prefetch factor 4 for I/O overlap
- **W&B reporting** for experiment tracking

**Sources:** [train.py:685-708]()

---

## Training Callbacks

### ProgressLoggerCallback

Replaces tqdm progress bars with structured logging output, providing:
- Step-by-step progress with percentage completion
- ETA calculation based on elapsed time per step
- Epoch begin/end notifications
- Evaluation and checkpoint save events

```mermaid
graph LR
    OnTrainBegin["on_train_begin()<br/>log max_steps, epochs"]
    OnStepEnd["on_step_end()<br/>log every log_interval"]
    OnEpochBegin["on_epoch_begin()<br/>log epoch number"]
    OnEvaluate["on_evaluate_end()<br/>log metrics"]
    OnSave["on_save_begin/end()<br/>log checkpoint"]
    
    OnTrainBegin --> OnStepEnd
    OnStepEnd --> OnEpochBegin
    OnEpochBegin --> OnEvaluate
    OnEvaluate --> OnSave
```

**Sources:** [logger.py:193-263]()

---

### ExternalEvaluationCallback

Performs comprehensive evaluation on test datasets during training, computing metrics across multiple stratification dimensions.

```mermaid
graph TB
    subgraph "Evaluation Trigger"
        OnEval["on_evaluate()<br/>triggered every eval_steps"]
    end
    
    subgraph "Per-Dataset Metrics"
        Predict["trainer.predict()<br/>for each test dataset"]
        ComputeMetrics["compute_metrics()<br/>accuracy, precision, recall, f1"]
        LogWandB["wandb.log()<br/>dataset-specific metrics"]
    end
    
    subgraph "Category Metrics"
        ProcessLang["_process_category_metrics()<br/>column_name='language'"]
        ProcessFiller["_process_category_metrics()<br/>column_name='midfiller'"]
        LogLang["_log_category_metrics()<br/>metric_prefix='lang'"]
        LogFiller["_log_category_metrics()<br/>metric_prefix='midfiller'"]
    end
    
    subgraph "Aggregate Metrics"
        LowestAcc["Lowest accuracy across datasets"]
        MeanAcc["Mean accuracy"]
        Variance["Accuracy variance"]
    end
    
    OnEval --> Predict
    Predict --> ComputeMetrics
    ComputeMetrics --> LogWandB
    ComputeMetrics --> ProcessLang
    ComputeMetrics --> ProcessFiller
    ProcessLang --> LogLang
    ProcessFiller --> LogFiller
    LogLang --> LowestAcc
    LogFiller --> MeanAcc
    LowestAcc --> Variance
```

The callback stratifies evaluation metrics by:
- **Test dataset**: Each dataset in `datasets_test` evaluated separately
- **Language**: Per-language performance analysis
- **Midfiller**: Performance by presence/type of mid-utterance fillers

**Sources:** [train.py:462-618]()

---

## Model Export

After training completes, the model is exported to ONNX FP32 format for downstream quantization and deployment.

### ONNX Export Process

```mermaid
graph TB
    TrainedModel["Trained SmartTurnV3Model<br/>PyTorch checkpoint"]
    Wrapper["ONNXExportWrapper<br/>reshape output to (batch, 1)"]
    Example1["example_input_b1<br/>shape (1, 80, 800)"]
    Example2["example_input_b2<br/>shape (2, 80, 800)"]
    DynamicShapes["dynamic_shapes<br/>batch dimension=Dim.DYNAMIC"]
    
    Export["torch.onnx.export()<br/>opset_version=18"]
    ONNXFile["model_fp32.onnx"]
    Checker["onnx.checker.check_model()"]
    Verify["onnxruntime verification<br/>batch sizes 1 and 2"]
    
    TrainedModel --> Wrapper
    Wrapper --> Example1
    Wrapper --> Example2
    Example1 --> DynamicShapes
    Example2 --> DynamicShapes
    DynamicShapes --> Export
    Export --> ONNXFile
    ONNXFile --> Checker
    Checker --> Verify
```

The export wrapper ensures consistent output shapes across different batch sizes by explicitly reshaping logits to `(batch_size, 1)`. Verification tests confirm that the exported model produces correct shapes for both single-sample and multi-sample batches.

**Sources:** [train.py:183-252]()

---

## Running Local Training

The main training entry point is the `do_training_run()` function, which orchestrates the entire training lifecycle.

### Execution Flow

```mermaid
graph TB
    Entry["do_training_run(run_name_suffix)"]
    LogDeps["log_dependencies()<br/>pip list output"]
    InitWandB["wandb.init()<br/>project='speech-endpointing'"]
    LoadModel["SmartTurnV3Model.from_pretrained()"]
    PrepareData["prepare_datasets_ondemand()"]
    LogStats["log_dataset_statistics()<br/>for all splits"]
    CreateTrainer["Trainer()<br/>with callbacks"]
    Train["trainer.train()"]
    SaveFinal["trainer.save_model()<br/>final_model/"]
    ExportONNX["export_to_onnx_fp32()"]
    Finish["wandb.finish()"]
    
    Entry --> LogDeps
    LogDeps --> InitWandB
    InitWandB --> LoadModel
    LoadModel --> PrepareData
    PrepareData --> LogStats
    LogStats --> CreateTrainer
    CreateTrainer --> Train
    Train --> SaveFinal
    SaveFinal --> ExportONNX
    ExportONNX --> Finish
```

### Prerequisites

Before running training, ensure:
1. **Environment variable**: `WANDB_API_KEY` must be set for experiment tracking
2. **Datasets**: Training and test datasets must be accessible via HuggingFace Hub or local paths specified in `CONFIG["datasets_training"]` and `CONFIG["datasets_test"]`
3. **Output directory**: Write permissions to `/data/output/` or modify the output path in `TrainingArguments`
4. **Dependencies**: All packages from `requirements.txt` installed

### Invocation

Training is initiated by calling `do_training_run()` with a run name suffix:

```python
# Example invocation (typically from train_modal.py or a local script)
onnx_fp32_path = do_training_run(run_name_suffix="experiment-1")
```

The function returns the path to the exported FP32 ONNX model, which can then be passed to the quantization pipeline.

**Sources:** [train.py:659-758]()

---

## Monitoring and Metrics

### Logged Metrics

The training process logs metrics to both console and Weights & Biases:

| Metric Category | Metrics | Logging Frequency |
|-----------------|---------|-------------------|
| **Training Progress** | Loss, learning rate, gradient norm | Every `logging_steps` (100) |
| **Evaluation** | Accuracy, precision, recall, F1, confusion matrix | Every `eval_steps` (500) |
| **External Test** | Per-dataset accuracy, probability distributions | Every `eval_steps` (500) |
| **Language Stratification** | Per-language accuracy, precision, recall, F1 | Every `eval_steps` (500) |
| **Filler Stratification** | Per-midfiller type accuracy, precision, recall, F1 | Every `eval_steps` (500) |
| **Aggregates** | Lowest accuracy, mean accuracy, variance | Every `eval_steps` (500) |

### Confusion Matrix Components

The `compute_metrics()` function calculates comprehensive classification metrics:

```python
{
    "accuracy": accuracy_score(labels, preds),
    "precision": precision_score(labels, preds),
    "recall": recall_score(labels, preds),
    "f1": f1_score(labels, preds),
    "pred_positives": tp + fp,
    "pred_negatives": tn + fn,
    "true_positives": tp,
    "false_positives": fp,
    "true_negatives": tn,
    "false_negatives": fn
}
```

These metrics enable analysis of model behavior on both complete (positive) and incomplete (negative) turn predictions.

**Sources:** [train.py:620-638](), [train.py:462-618]()

---

## Model Structure Logging

The `log_model_structure()` function provides detailed inspection of the model architecture at training start:

- **Parameter counts**: Total, trainable, and frozen parameters
- **Encoder information**: Number of layers, attention dimensions, number of heads
- **Classifier structure**: Layer-by-layer dimensions and activation functions
- **Attention pooling structure**: Pooling mechanism dimensions
- **Whisper configuration**: Model dimension (d_model), encoder/decoder layers, max positions

This information is critical for understanding model capacity and ensuring proper initialization.

**Sources:** [logger.py:46-101]()

---

## Loss Function and Class Balancing

The forward pass of `SmartTurnV3Model` implements dynamic class balancing through position-dependent weighting:

```python
# Calculate positive sample weight based on batch statistics
pos_weight = ((labels == 0).sum() / (labels == 1).sum()).clamp(min=0.1, max=10.0)
loss_fct = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
```

This approach:
- **Adapts to batch composition**: Adjusts weighting based on actual positive/negative ratio in each batch
- **Prevents extreme weights**: Clamps to [0.1, 10.0] range to maintain training stability
- **Addresses class imbalance**: Compensates for dataset imbalance between complete/incomplete turns

**Sources:** [train.py:111-116]()

---

## Output Artifacts

A successful training run produces the following directory structure:

```
/data/output/{run_name}/
├── checkpoint-500/           # Intermediate checkpoint at step 500
├── checkpoint-1000/          # Intermediate checkpoint at step 1000
├── ...
└── final_model/
    ├── config.json           # Model configuration
    ├── model.safetensors     # PyTorch model weights
    ├── preprocessor_config.json  # Feature extractor config
    └── exports/
        └── model_fp32.onnx   # FP32 ONNX model
```

The `final_model/exports/model_fp32.onnx` file serves as input to the quantization process documented in [Model Quantization](#3.3).

**Sources:** [train.py:738-752]()

---

# Page: Cloud Training with Modal

# Cloud Training with Modal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_modal.py](train_modal.py)

</details>



## Purpose and Scope

This document explains how to run Smart Turn training, quantization, and benchmarking on Modal's cloud infrastructure using the `train_modal.py` deployment script. Modal provides GPU-accelerated compute with customizable resource allocation and persistent storage, enabling production-scale training without local hardware constraints.

For local training setup, see [Local Training](#3.1). For details on the quantization process itself, see [Model Quantization](#3.3). For benchmarking methodology, see [Benchmarking](#7.2).

**Sources:** train_modal.py, train.py, high-level architecture diagrams

---

## Modal Application Architecture

The Smart Turn Modal deployment consists of a single Modal app (`endpointing-training`) with three specialized functions, each optimized for different compute requirements. The app mounts a persistent volume for data storage and uses the same core training logic from `train.py` that local training uses.

### Application Structure

```mermaid
graph TB
    subgraph "Local Environment"
        CLI["main() entrypoint<br/>train_modal.py:83-99"]
        Args["CLI Arguments<br/>--run-number<br/>--quantize<br/>--benchmark"]
    end
    
    subgraph "Modal App: endpointing-training"
        App["modal.App<br/>train_modal.py:12"]
        
        subgraph "Remote Functions"
            TrainFunc["training_run()<br/>train_modal.py:39-50<br/>L4 GPU, 32GB RAM, 8 CPU"]
            QuantFunc["quantization_run()<br/>train_modal.py:53-65<br/>128GB RAM, 16 CPU"]
            BenchFunc["benchmark_run()<br/>train_modal.py:68-80<br/>T4 GPU, 32GB RAM, 8 CPU"]
        end
        
        Vol["Modal Volume: endpointing<br/>train_modal.py:13<br/>/data mount point"]
        Img["Container Image<br/>train_modal.py:15-36"]
        
        TrainFunc --> Vol
        QuantFunc --> Vol
        BenchFunc --> Vol
        
        TrainFunc -.uses.-> Img
        QuantFunc -.uses.-> Img
        BenchFunc -.uses.-> Img
    end
    
    subgraph "Core Logic"
        DoTrain["train.do_training_run()<br/>train.py:659-758"]
        DoQuant["train.do_quantization_run()<br/>train.py:760-779"]
        DoBench["train.do_benchmark_run()<br/>train.py:782-801"]
    end
    
    subgraph "External Services"
        WandB["Weights & Biases<br/>wandb-secret"]
        HF["HuggingFace Hub<br/>Datasets & Models"]
    end
    
    CLI --> Args
    Args --> TrainFunc
    Args --> QuantFunc
    Args --> BenchFunc
    
    TrainFunc --> DoTrain
    QuantFunc --> DoQuant
    BenchFunc --> DoBench
    
    DoTrain --> WandB
    DoTrain --> HF
    
    Vol -.persists.-> DoTrain
    Vol -.persists.-> DoQuant
    Vol -.persists.-> DoBench
```

**Sources:** train_modal.py:12-80, train.py:659-801

---

## Container Image Definition

The Modal container image is defined at [train_modal.py:15-36]() and includes all dependencies required for training, quantization, and benchmarking. The image is built on `debian_slim` and includes both system packages and Python libraries.

### System Dependencies

```python
.apt_install("ffmpeg")
```

FFmpeg is required for audio processing operations in the dataset loading pipeline.

**Sources:** train_modal.py:17

### Python Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| torch | 2.9.0 | PyTorch training framework |
| transformers | 4.48.2 | Whisper model and training utilities |
| datasets | 4.4.1 | HuggingFace dataset loading |
| scikit-learn | 1.6.1 | Metrics computation |
| onnxruntime-gpu | 1.23.2 | GPU-accelerated ONNX inference |
| wandb | (latest) | Experiment tracking |
| torchaudio | 2.9.0 | Audio processing |

**Sources:** train_modal.py:18-32

### Local Source Mounting

The image includes three local Python modules that are mounted into the container:

- `logger` - Logging utilities including `ProgressLoggerCallback`
- `train` - Core training functions (`do_training_run`, `do_quantization_run`, `do_benchmark_run`)
- `benchmark` - Model evaluation and performance testing

These modules are added using `.add_local_python_source()` and are imported within the remote functions.

**Sources:** train_modal.py:33-35

---

## Resource Allocation Strategy

Each Modal function is allocated resources based on its specific computational requirements. The allocation strategy optimizes for both performance and cost efficiency.

### Function Resource Configuration

| Function | GPU | RAM (MB) | CPU Cores | Timeout (s) | Rationale |
|----------|-----|----------|-----------|-------------|-----------|
| `training_run` | L4 | 32,768 | 8 | 86,400 | Training requires GPU acceleration for Whisper encoder backprop. L4 provides good cost/performance. |
| `quantization_run` | None | 131,072 | 16 | 86,400 | Calibration dataset processing is memory-intensive. 128GB RAM handles large calibration sets in-memory. |
| `benchmark_run` | T4 | 32,768 | 8 | 86,400 | GPU inference testing requires GPU, but T4 is sufficient for benchmarking workloads. |

**Sources:** train_modal.py:39-80

### GPU Selection

```python
@app.function(
    image=image,
    gpu="L4",  # NVIDIA L4 for training
    memory=32768,
    cpu=8.0,
    # ...
)
def training_run(run_name_suffix: str):
```

The **L4 GPU** is selected for training [train_modal.py:41]() because it provides:
- Sufficient VRAM for batch sizes up to 384 (configured in `CONFIG["train_batch_size"]`)
- Cost-effective compared to A100/H100 for this model size (~8M parameters)
- Hardware support for FP32 and TF32 operations

The **T4 GPU** is used for benchmarking [train_modal.py:70]() because inference testing requires GPU execution but doesn't need the training throughput of an L4.

**Sources:** train_modal.py:39-80, train.py:29-49

### Memory Requirements

The quantization function requires **131,072 MB (128 GB) RAM** [train_modal.py:55]() to process the calibration dataset in-memory. This is necessary because:

1. The calibration dataset contains up to 1,024 samples (configurable via `CONFIG["calibration_dataset_size"]`)
2. Each sample is a full-precision Whisper mel-spectrogram feature tensor of shape `(80, 800)`
3. The ONNX Runtime calibration process loads the entire dataset into memory simultaneously

**Sources:** train_modal.py:53-65, train.py:125-165, train.py:273-275

---

## Volume Management and Data Persistence

Modal volumes provide persistent storage that survives across function invocations. The `endpointing` volume is mounted at `/data` and stores training outputs, datasets, and model artifacts.

### Volume Structure

```mermaid
graph TB
    Vol["Modal Volume: endpointing<br/>/data mount"]
    
    subgraph "Directory Structure"
        Output["/data/output/<run_name>/<br/>Training checkpoints<br/>Trainer state"]
        Final["/data/output/<run_name>/final_model/<br/>Trained model<br/>Feature extractor"]
        Exports["/data/output/<run_name>/final_model/exports/<br/>ONNX models<br/>Quantized models"]
        Benchmarks["/data/output/<run_name>/final_model/exports/benchmarks/<br/>Benchmark reports"]
        Datasets["/data/datasets/<br/>Cached HF datasets"]
    end
    
    Vol --> Output
    Vol --> Final
    Vol --> Exports
    Vol --> Benchmarks
    Vol --> Datasets
    
    TrainOut["training_run()<br/>Writes checkpoints"]
    QuantOut["quantization_run()<br/>Writes quantized ONNX"]
    BenchOut["benchmark_run()<br/>Writes markdown reports"]
    
    TrainOut --> Output
    TrainOut --> Final
    TrainOut --> Exports
    QuantOut --> Exports
    BenchOut --> Benchmarks
```

**Sources:** train_modal.py:13, train_modal.py:44, train.py:686-753

### Volume Lifecycle

The volume is created manually before the first run and persists indefinitely:

```python
volume = modal.Volume.from_name("endpointing", create_if_missing=False)
```

The `create_if_missing=False` parameter [train_modal.py:13]() requires the volume to exist before running, preventing accidental creation of ephemeral volumes.

### Dataset Caching

HuggingFace datasets are cached in the volume to avoid repeated downloads across runs. The `load_dataset_at()` function [train.py:305-309]() checks for local cached datasets before downloading from HuggingFace Hub.

**Sources:** train_modal.py:13, train.py:305-309

---

## Secrets and Environment Variables

Modal functions access external services through secrets and environment variables configured at the application level.

### Weights & Biases Integration

```python
@app.function(
    # ...
    secrets=[modal.Secret.from_name("wandb-secret")],
)
def training_run(run_name_suffix: str):
```

The `wandb-secret` Modal secret [train_modal.py:46]() must contain the `WANDB_API_KEY` environment variable. This key is validated at runtime:

```python
wandb_api_key = os.environ.get("WANDB_API_KEY")
if not wandb_api_key:
    raise ValueError("WANDB_API_KEY environment variable not set")
```

**Sources:** train_modal.py:46, train.py:666-668

### Thread Control

The Modal script sets OpenMP environment variables to optimize CPU performance:

```python
os.environ["OMP_NUM_THREADS"] = '1'
os.environ["OMP_WAIT_POLICY"] = "PASSIVE"
```

These settings [train_modal.py:3-4]() prevent OpenMP from spawning excessive threads, which would compete with PyTorch's own parallelism and cause performance degradation.

**Sources:** train_modal.py:1-4

---

## Execution Workflow

The Modal deployment supports three execution modes through command-line arguments to the `main()` local entrypoint.

### CLI Interface

```python
@app.local_entrypoint()
def main(
    run_number: Optional[str] = None,
    quantize: Optional[str] = None,
    benchmark: Optional[str] = None
):
```

The local entrypoint [train_modal.py:83-99]() accepts three optional parameters:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `run_number` | str | Triggers training run with numbered suffix | `"42"` |
| `quantize` | str | Path to FP32 ONNX model to quantize | `"/data/output/.../model_fp32.onnx"` |
| `benchmark` | str | Directory containing ONNX models to benchmark | `"/data/output/.../exports"` |

**Sources:** train_modal.py:83-88

### Training Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer<br/>Local Machine"
    participant CLI as "main()<br/>train_modal.py:83-99"
    participant Modal as "Modal Platform"
    participant TrainFunc as "training_run()<br/>train_modal.py:48-50"
    participant Core as "do_training_run()<br/>train.py:659-758"
    participant Vol as "/data Volume"
    participant WandB as "Weights & Biases"
    
    Dev->>CLI: modal run train_modal.py --run-number 42
    CLI->>CLI: Generate run_name_suffix<br/>YYYY-MM-DD_HH:MM_run42
    CLI->>TrainFunc: training_run.remote(run_name_suffix)
    
    Modal->>TrainFunc: Provision L4 GPU container
    TrainFunc->>Core: train.do_training_run(run_name_suffix)
    
    Core->>WandB: wandb.init(name=run_name)
    Core->>Core: Load datasets
    Core->>Core: Train model (4 epochs)
    Core->>Vol: Save checkpoints to /data/output/{run_name}/
    Core->>Core: Export to ONNX FP32
    Core->>Vol: Save model_fp32.onnx
    Core->>WandB: wandb.finish()
    
    TrainFunc-->>CLI: Return fp32_model_path
    CLI-->>Dev: Training complete
```

**Sources:** train_modal.py:83-99, train_modal.py:39-50, train.py:659-758

#### Training Invocation

```bash
modal run train_modal.py --run-number 42
```

This command:
1. Generates a timestamp-based run name: `v3.1-2024-01-15_14:30_run42`
2. Invokes `training_run.remote()` which provisions an L4 GPU container
3. Executes the full training pipeline including evaluation callbacks
4. Returns the path to the exported FP32 ONNX model

**Sources:** train_modal.py:89-93

### Quantization Workflow

```bash
modal run train_modal.py --quantize /data/output/v3.1-2024-01-15_14:30_run42/final_model/exports/model_fp32.onnx
```

This invokes `quantization_run.remote()` [train_modal.py:95-96]() which:
1. Provisions a CPU-only container with 128GB RAM
2. Loads the FP32 model from the volume
3. Builds a calibration dataset of 1,024 samples [train.py:273-284]()
4. Performs static INT8 quantization [train.py:286-298]()
5. Saves the quantized model to the same exports directory

**Sources:** train_modal.py:53-65, train_modal.py:95-96, train.py:760-779

### Benchmarking Workflow

```bash
modal run train_modal.py --benchmark /data/output/v3.1-2024-01-15_14:30_run42/final_model/exports
```

This invokes `benchmark_run.remote()` [train_modal.py:98-99]() which:
1. Provisions a T4 GPU container
2. Glob-matches all `*.onnx` files in the specified directory [train_modal.py:79]()
3. Runs accuracy and performance benchmarks on each model
4. Generates markdown reports in a `benchmarks/` subdirectory

**Sources:** train_modal.py:68-80, train_modal.py:98-99, train.py:782-801

---

## Integration with Core Training Logic

Modal functions are thin wrappers around the core training functions in `train.py`. This design enables code reuse between local and cloud training.

### Function Delegation Pattern

```mermaid
graph LR
    subgraph "Modal Wrapper Layer"
        MTrain["training_run()<br/>train_modal.py:48-50"]
        MQuant["quantization_run()<br/>train_modal.py:61-65"]
        MBench["benchmark_run()<br/>train_modal.py:77-80"]
    end
    
    subgraph "Core Implementation"
        CTrain["do_training_run()<br/>train.py:659-758"]
        CQuant["do_quantization_run()<br/>train.py:760-779"]
        CBench["do_benchmark_run()<br/>train.py:782-801"]
    end
    
    MTrain -->|"import train<br/>train.do_training_run()"| CTrain
    MQuant -->|"import train<br/>train.do_quantization_run()"| CQuant
    MBench -->|"import train<br/>train.do_benchmark_run()"| CBench
```

**Sources:** train_modal.py:48-80, train.py:659-801

### State Persistence Across Runs

Training state is persisted in the Modal volume, enabling multi-stage workflows:

1. **Training Run** outputs FP32 model path: `/data/output/{run_name}/final_model/exports/model_fp32.onnx`
2. **Quantization Run** consumes this path and outputs: `/data/output/{run_name}/final_model/exports/model_int8_static_calib1024.onnx`
3. **Benchmark Run** consumes the entire exports directory and generates reports

This stateful workflow is possible because the volume persists across function invocations, and each function returns file paths that subsequent functions can consume.

**Sources:** train_modal.py:44, train_modal.py:57, train_modal.py:73, train.py:747, train.py:776, train.py:791

---

## Configuration and Hyperparameters

All training configuration is defined in the `CONFIG` dictionary in `train.py` [train.py:29-49]() and is shared between local and Modal training. Modal does not override any configuration values—resource allocation is the only Modal-specific concern.

**Sources:** train.py:29-49, train_modal.py

---

## Timeout and Retry Behavior

All Modal functions have a 24-hour timeout (`timeout=86400` seconds) [train_modal.py:45, 58, 74](). This is sufficient for:

- Full 4-epoch training runs (~2-4 hours typical)
- Quantization with large calibration datasets (~30-60 minutes)
- Comprehensive benchmarking across test datasets (~15-30 minutes)

Modal does not automatically retry failed functions. If a function fails due to hardware issues or timeouts, it must be manually re-invoked.

**Sources:** train_modal.py:39-80

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This document describes the ONNX export and INT8 quantization process that converts trained PyTorch models into optimized CPU-friendly inference models. Quantization reduces model size from 32MB (FP32) to 8MB (INT8) while maintaining accuracy. For training procedures that produce the initial PyTorch models, see [Local Training](#3.1) and [Cloud Training with Modal](#3.2). For benchmarking quantized models, see [Benchmarking](#7.2).

## Overview

The quantization pipeline consists of three sequential stages:

```mermaid
flowchart LR
    A["PyTorch Model<br/>(SmartTurnV3Model)"] --> B["export_to_onnx_fp32"]
    B --> C["FP32 ONNX Model<br/>model_fp32.onnx<br/>32MB"]
    C --> D["quant_pre_process"]
    D --> E["Pre-processed ONNX<br/>model_pre.onnx"]
    E --> F["quantize_static"]
    F --> G["INT8 ONNX Model<br/>model_int8_static_calib1024.onnx<br/>8MB"]
    
    H["CalibrationDataset<br/>1024 samples"] --> F
```

**Sources:** [train.py:183-302](), [train.py:760-779]()

The pipeline produces two deployment variants:
- **FP32 model**: Full precision for GPU inference, higher accuracy (32MB)
- **INT8 model**: Quantized for CPU inference, optimized size (8MB)

## FP32 ONNX Export

The `export_to_onnx_fp32` function converts the trained PyTorch model to ONNX format with full precision weights.

### Export Wrapper

An `ONNXExportWrapper` ensures consistent output shapes across batch sizes:

```mermaid
graph TB
    A["SmartTurnV3Model"] --> B["ONNXExportWrapper"]
    B --> C["forward(input_features)"]
    C --> D["model.forward()"]
    D --> E["Extract logits from dict"]
    E --> F["Reshape to (batch_size, 1)"]
    
    G["Input: (1, 80, 800)"] --> C
    H["Input: (2, 80, 800)"] --> C
    F --> I["Output: (1, 1)"]
    F --> J["Output: (2, 1)"]
```

**Sources:** [train.py:188-199]()

The wrapper extracts logits from the model's dictionary output and reshapes them to a consistent 2D format `(batch_size, 1)`, regardless of input batch size.

### Dynamic Shapes Configuration

Export configuration at [train.py:212-226]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `opset_version` | 18 | ONNX operator set version |
| `dynamic_shapes` | `{0: Dim.DYNAMIC}` | Allow variable batch size on dimension 0 |
| `input_names` | `['input_features']` | Named input for 80x800 mel spectrograms |
| `output_names` | `['logits']` | Named output for binary turn predictions |
| `do_constant_folding` | False | Preserve model structure for quantization |
| `external_data` | False | Embed all weights in single file |

### Verification Process

The export process includes multi-batch verification at [train.py:234-246]():

```mermaid
sequenceDiagram
    participant Export as Export Process
    participant ONNX as ONNX Model
    participant Session as ONNXRuntime
    
    Export->>ONNX: Save model to disk
    Export->>Session: Load ONNX model
    Export->>Session: Test with (1, 80, 800) input
    Session-->>Export: Verify output shape (1, 1)
    Export->>Session: Test with (2, 80, 800) input
    Session-->>Export: Verify output shape (2, 1)
    Export->>Export: Assert shape consistency
```

**Sources:** [train.py:183-252]()

## Calibration Dataset Construction

Static quantization requires a calibration dataset to determine optimal quantization parameters. The `CalibrationDataset` class prepares representative samples.

### Dataset Selection

The calibration dataset is constructed from the training set at [train.py:125-164]():

```mermaid
graph TB
    A["Training Dataset<br/>(full)"] --> B["Shuffle with seed=42"]
    B --> C["Select first N samples<br/>(N=1024)"]
    C --> D["CalibrationDataset"]
    
    E["Config Parameter:<br/>calibration_dataset_size"] --> C
    
    D --> F["Extract audio arrays"]
    F --> G["Truncate to last 8 seconds"]
    G --> H["WhisperFeatureExtractor"]
    H --> I["Log-mel spectrograms<br/>(80, 800)"]
    I --> J["NumPy float32 arrays"]
```

**Sources:** [train.py:125-164]()

Key characteristics:
- **Stratified sampling**: Shuffle ensures balanced representation of positive/negative samples
- **Size**: Default 1024 samples (configurable via `CONFIG["calibration_dataset_size"]`)
- **Processing**: Same audio preprocessing as training (8-second truncation, normalization)
- **Output format**: NumPy arrays with shape `(80, 800)` for ONNX Runtime compatibility

### Data Reader Implementation

The `ONNXCalibrationDataReader` wraps the calibration dataset for ONNX Runtime at [train.py:167-180]():

| Method | Description |
|--------|-------------|
| `__init__(calibration_dataset)` | Initialize iterator over dataset indices |
| `get_next()` | Return next sample as `{"input_features": ndarray}` dict |
| Return format | Single-sample batch with shape `(1, 80, 800)`, dtype `float32` |
| Termination | Returns `None` when dataset exhausted |

**Sources:** [train.py:167-180]()

## Quantization Pipeline

The `quantize_onnx_model` function implements static quantization with the following stages:

### Stage 1: Pre-processing

At [train.py:263-272](), `quant_pre_process` prepares the FP32 model:

```mermaid
graph LR
    A["model_fp32.onnx"] --> B["quant_pre_process"]
    B --> C["Graph optimization"]
    B --> D["Constant folding"]
    B --> E["Operator fusion"]
    C --> F["model_pre.onnx"]
    D --> F
    E --> F
```

Parameters:
- `skip_optimization=False`: Enable graph optimizations
- `skip_symbolic_shape=True`: Skip symbolic shape inference (not needed)
- `verbose=1`: Enable informational logging

**Sources:** [train.py:263-272]()

### Stage 2: Static Quantization

At [train.py:274-298](), `quantize_static` performs INT8 quantization:

```mermaid
flowchart TB
    A["model_pre.onnx"] --> B["quantize_static"]
    C["ONNXCalibrationDataReader<br/>1024 samples"] --> B
    
    B --> D["Calibration Phase"]
    D --> E["Compute activation ranges<br/>for each layer"]
    
    E --> F["Quantization Phase"]
    F --> G["Convert weights to QInt8"]
    F --> H["Insert Q/DQ nodes for activations"]
    
    G --> I["model_int8_static_calib1024.onnx"]
    H --> I
    
    J["Quantization Config"] --> B
```

**Sources:** [train.py:274-298]()

### Quantization Parameters

Configuration at [train.py:288-297]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `quant_format` | `QuantFormat.QDQ` | Quantize-Dequantize format for flexible execution |
| `activation_type` | `QuantType.QUInt8` | Unsigned 8-bit for activations (0-255 range) |
| `weight_type` | `QuantType.QInt8` | Signed 8-bit for weights (-128 to 127 range) |
| `per_channel` | `True` | Per-channel quantization for better accuracy |
| `calibrate_method` | `CalibrationMethod.Entropy` | Entropy-based calibration (KL divergence minimization) |
| `op_types_to_quantize` | `["Conv", "MatMul", "Gemm"]` | Only quantize matrix operations |

**QDQ Format**: Quantize-Dequantize nodes allow the model to execute on both quantized and non-quantized backends. The format inserts explicit Q (quantize) and DQ (dequantize) operations around quantized layers.

**Entropy Calibration**: Minimizes KL divergence between original and quantized activation distributions, preserving information content better than simple min-max scaling.

**Sources:** [train.py:288-297]()

## Integration with Training Pipeline

The quantization process is invoked at the end of training at [train.py:760-779]():

```mermaid
sequenceDiagram
    participant Train as Training Process
    participant Export as export_to_onnx_fp32
    participant Quant as do_quantization_run
    participant Bench as do_benchmark_run
    
    Train->>Train: Complete training epochs
    Train->>Train: Save PyTorch checkpoint
    Train->>Export: Convert to FP32 ONNX
    Export-->>Train: model_fp32.onnx path
    Train->>Quant: Quantize to INT8
    Quant->>Quant: Load calibration dataset
    Quant->>Quant: quant_pre_process
    Quant->>Quant: quantize_static
    Quant-->>Train: model_int8_static_calib1024.onnx
    Train->>Bench: Benchmark both models
```

**Sources:** [train.py:760-779](), [train.py:782-800]()

### Directory Structure

After quantization, the output directory contains:

```
/data/output/{run_name}/
└── final_model/
    ├── config.json
    ├── preprocessor_config.json
    ├── pytorch_model.bin
    └── exports/
        ├── model_fp32.onnx                    # 32MB FP32 model
        ├── model_pre.onnx                     # Pre-processed intermediate
        ├── model_int8_static_calib1024.onnx   # 8MB INT8 model
        └── benchmarks/
            ├── model_fp32.md                  # FP32 performance report
            └── model_int8_static_calib1024.md # INT8 performance report
```

**Sources:** [train.py:744-756]()

## Configuration

Quantization parameters are defined in `CONFIG` at [train.py:29-49]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `onnx_opset_version` | 18 | ONNX operator set for export |
| `calibration_dataset_size` | 1024 | Number of samples for calibration |

The calibration dataset size balances quantization accuracy with processing time. Larger datasets improve calibration quality but increase quantization time.

**Sources:** [train.py:29-49]()

## Model Size Comparison

| Model Format | Size | Precision | Target Hardware | Use Case |
|--------------|------|-----------|-----------------|----------|
| PyTorch Checkpoint | ~40MB | FP32 | GPU/CPU | Training, fine-tuning |
| ONNX FP32 | 32MB | FP32 | GPU | High-accuracy inference |
| ONNX INT8 | 8MB | INT8 | CPU | Edge deployment, mobile |

The 4x reduction from FP32 to INT8 comes from:
- Weights: 32-bit float → 8-bit integer (4x smaller)
- Activations: Quantized at runtime
- Additional compression from graph optimizations

**Sources:** [train.py:183-302]()

## Key Functions and Classes

| Symbol | Location | Purpose |
|--------|----------|---------|
| `export_to_onnx_fp32` | [train.py:183-252]() | Export PyTorch to FP32 ONNX with shape verification |
| `quantize_onnx_model` | [train.py:255-302]() | Apply static INT8 quantization with calibration |
| `CalibrationDataset` | [train.py:125-164]() | Prepare calibration samples from training data |
| `ONNXCalibrationDataReader` | [train.py:167-180]() | Iterator interface for ONNX quantization |
| `do_quantization_run` | [train.py:760-779]() | Main entry point for quantization workflow |
| `ONNXExportWrapper` | [train.py:188-199]() | Wrapper ensuring consistent ONNX output shapes |

**Sources:** [train.py:1-801]()

---

# Page: Inference Systems

## Performance Characteristics

| Metric | predict_endpoint() | record_and_predict() | predict.py |
|--------|-------------------|---------------------|------------|
| Inference Latency | ~50ms (logged) | ~50ms + VAD | ~50ms + file I/O |
| Memory Footprint | 8MB (INT8 model) + 1 audio buffer | 8MB model + VAD model + buffers | 8MB model + librosa |
| Threading | Single-threaded ONNX | Single-threaded ONNX + VAD | Single-threaded |
| Input Processing | In-memory array | PyAudio stream chunks | File loading + resampling |

**Timing Measurement** [record_and_predict.py:184-194]():
```python
t0 = time.perf_counter()
result = predict_endpoint(segment_audio_f32)
dt_ms = (time.perf_counter() - t0) * 1000.0
```

**Resource Configuration:**
- ONNX Runtime: `inter_op_num_threads=1` [inference.py:10]()
- Silero VAD: `inter_op_num_threads=1`, `intra_op_num_threads=1` [record_and_predict.py:43-44]()
- Execution: CPU-only (`CPUExecutionProvider`)

Sources: [inference.py:7-15](), [record_and_predict.py:42-46](), [record_and_predict.py:184-194]()

## Dependencies

The inference system requires the following packages [requirements_inference.txt:1-9]():

| Package | Purpose | Used In |
|---------|---------|---------|
| `numpy` | Array operations | All modules |
| `onnxruntime` | Model inference | `inference.py`, `record_and_predict.py` |
| `transformers` | WhisperFeatureExtractor | `inference.py` |
| `librosa` | Audio file loading | `predict.py` |
| `soundfile` | Audio I/O backend | `predict.py` |
| `pyaudio` | Microphone capture | `record_and_predict.py` |

Sources: [requirements_inference.txt:1-9]()
# Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [predict.py](predict.py)
- [record_and_predict.py](record_and_predict.py)
- [requirements_inference.txt](requirements_inference.txt)

</details>



This document provides an overview of the different inference approaches available in the Smart Turn system and their use cases. The Smart Turn inference systems enable turn detection predictions from audio input through multiple pathways, supporting both batch file processing and real-time audio streams.

For detailed technical implementation of core inference functionality, see [Standard Inference](#4.1). For real-time audio processing with voice activity detection, see [Real-time Audio Processing](#4.2). For integration patterns and deployment options, see [Integration Options](#5).

## Inference Approaches Overview

The Smart Turn system provides two primary inference approaches, each optimized for different use cases:

| Approach | Primary File | Input Type | Use Case | VAD Integration |
|----------|--------------|------------|----------|-----------------|
| Standard Inference | `inference.py` | Audio arrays or files | Batch processing, API integration | No |
| Real-time Processing | `record_and_predict.py` | Live microphone stream | Interactive applications | Yes (SileroVAD) |

### Standard Inference Pipeline

**Core Inference Flow**
```mermaid
flowchart LR
    subgraph "Audio Input"
        AudioArray["audio_array (numpy)"]
        AudioFile["Audio Files"]
    end
    
    subgraph "inference.py"
        PredictEndpoint["predict_endpoint()"]
        TruncateAudio["truncate_audio_to_last_n_seconds()"]
        FeatureExtractor["WhisperFeatureExtractor"]
        OnnxSession["ort.InferenceSession"]
    end
    
    subgraph "Output"
        Result["{'prediction': 0|1, 'probability': float}"]
    end
    
    AudioArray --> PredictEndpoint
    AudioFile --> predict_py["predict.py"] --> PredictEndpoint
    
    PredictEndpoint --> TruncateAudio
    TruncateAudio --> FeatureExtractor
    FeatureExtractor --> OnnxSession
    OnnxSession --> Result
```

Sources: [inference.py:29-72](), [predict.py:1-49]()

### Real-time Processing Pipeline

**Real-time Audio Processing Flow**
```mermaid
flowchart TB
    subgraph "Audio Capture"
        PyAudio["pyaudio.PyAudio"]
        Stream["stream.read(CHUNK)"]
    end
    
    subgraph "record_and_predict.py"
        SileroVAD["SileroVAD.prob()"]
        PreBuffer["deque(maxlen=pre_chunks)"]
        Segmentation["Speech Segmentation Logic"]
        ProcessSegment["_process_segment()"]
    end
    
    subgraph "Core Inference"
        PredictEndpoint2["predict_endpoint()"]
        InferenceEngine["inference.py"]
    end
    
    PyAudio --> Stream
    Stream --> SileroVAD
    SileroVAD --> PreBuffer
    PreBuffer --> Segmentation
    Segmentation --> ProcessSegment
    ProcessSegment --> PredictEndpoint2
    PredictEndpoint2 --> InferenceEngine
```

Sources: [record_and_predict.py:94-198](), [record_and_predict.py:38-84]()

## System Architecture

**Inference Systems in Context**
```mermaid
graph TB
    subgraph "ONNX Model Infrastructure"
        OnnxModel["smart-turn-v3.0.onnx"]
        SessionBuilder["build_session()"]
        SessionOptions["ort.SessionOptions"]
    end
    
    subgraph "Core Inference Layer"
        InferencePy["inference.py"]
        PredictEndpoint["predict_endpoint()"]
        FeatureExtract["WhisperFeatureExtractor"]
    end
    
    subgraph "Application Interfaces"
        StandardInf["Standard Inference"]
        RealtimeInf["Real-time Processing"]
        FileInf["File Processing"]
    end
    
    subgraph "External Dependencies"
        SileroVAD["SileroVAD"]
        PyAudioLib["PyAudio"]
        LibrosaLib["librosa"]
    end
    
    OnnxModel --> SessionBuilder
    SessionBuilder --> PredictEndpoint
    FeatureExtract --> PredictEndpoint
    
    PredictEndpoint --> StandardInf
    PredictEndpoint --> RealtimeInf
    PredictEndpoint --> FileInf
    
    SileroVAD --> RealtimeInf
    PyAudioLib --> RealtimeInf
    LibrosaLib --> FileInf
    
    InferencePy --> StandardInf
    InferencePy --> RealtimeInf
    InferencePy --> FileInf
```

Sources: [inference.py:1-82](), [record_and_predict.py:1-199](), [predict.py:1-49]()

## Audio Processing Requirements

All inference approaches share common audio preprocessing requirements to ensure compatibility with the Smart Turn v3 model:

| Requirement | Value | Implementation |
|-------------|-------|----------------|
| Sample Rate | 16 kHz | Automatic resampling in `predict.py` |
| Audio Format | Float32, mono | Conversion in preprocessing |
| Duration | 8 seconds max | `truncate_audio_to_last_n_seconds()` |
| Padding | Zero-pad if < 8s | `truncate_audio_to_last_n_seconds()` |
| Normalization | [-1, 1] range | WhisperFeatureExtractor |

**Audio Preprocessing Flow**
```mermaid
flowchart LR
    subgraph "Input Validation"
        RawAudio["Raw Audio Input"]
        SampleRateCheck["Sample Rate Check"]
        FormatCheck["Format Validation"]
    end
    
    subgraph "preprocessing"
        Resample["Resample to 16kHz"]
        ToFloat32["Convert to float32"]
        Normalize["Normalize to [-1,1]"]
        TruncPad["Truncate/Pad to 8s"]
    end
    
    subgraph "Feature Extraction"
        WhisperFE["WhisperFeatureExtractor"]
        MelSpectro["Mel Spectrogram Features"]
    end
    
    RawAudio --> SampleRateCheck
    SampleRateCheck --> Resample
    Resample --> ToFloat32
    ToFloat32 --> Normalize
    Normalize --> TruncPad
    TruncPad --> WhisperFE
    WhisperFE --> MelSpectro
```

Sources: [inference.py:17-26](), [inference.py:46-54](), [predict.py:22-34]()

## Use Case Mapping

### Batch Processing
- **Implementation**: `predict.py` + `inference.py`
- **Use Case**: Processing pre-recorded audio files
- **Input**: File paths to audio files
- **Output**: Turn completion predictions
- **Latency**: Optimized for throughput, not real-time

### Real-time Applications
- **Implementation**: `record_and_predict.py` + `inference.py`
- **Use Case**: Live voice applications, interactive systems
- **Input**: Microphone audio stream
- **Output**: Live turn detection events
- **Latency**: Optimized for low latency (< 100ms inference)

### API Integration
- **Implementation**: Direct `inference.py` usage
- **Use Case**: Embedding in larger applications
- **Input**: Numpy arrays from application audio pipeline
- **Output**: Structured prediction results
- **Latency**: Configurable based on application needs

## Performance Characteristics

| Metric | Standard Inference | Real-time Processing |
|--------|-------------------|---------------------|
| Inference Time | ~50ms | ~50ms + VAD overhead |
| Memory Usage | Model + single audio buffer | Model + VAD + audio buffers |
| CPU Usage | ONNX inference only | ONNX + VAD + audio capture |
| Throughput | High (batch processing) | Real-time (16kHz audio rate) |

Sources: [record_and_predict.py:184-194](), [inference.py:29-72]()

---

# Page: Core Inference API

# Core Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)

</details>



## Purpose and Scope

This document describes the core inference API provided by [inference.py](), specifically the `predict_endpoint()` function that serves as the primary interface for turn detection predictions. This function accepts raw audio samples and returns structured predictions indicating whether a conversational turn has completed.

For real-time audio processing with VAD integration, see [Real-time Audio Processing](#4.2). For batch file processing, see [File-based Prediction](#4.3). For integration patterns in production applications, see [Integration Options](#5).

**Sources**: inference.py

---

## Function Overview

The `predict_endpoint()` function is the primary inference interface, accepting audio samples and returning turn completion predictions. It handles all necessary preprocessing, feature extraction, and model inference in a single call.

### Function Signature

```python
def predict_endpoint(audio_array)
```

**Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_array` | `numpy.ndarray` | Audio samples at 16kHz sampling rate (float32) |

**Returns**:
| Field | Type | Description |
|-------|------|-------------|
| `prediction` | `int` | Binary classification: `1` for complete turn, `0` for incomplete |
| `probability` | `float` | Sigmoid probability of completion (range: 0.0 to 1.0) |

**Sources**: [inference.py:29-72]()

---

## Complete Inference Pipeline

The following diagram illustrates the complete data flow through the inference pipeline, from raw audio input to final prediction output:

```mermaid
flowchart TD
    Input["audio_array<br/>(numpy.ndarray)<br/>16kHz samples"]
    
    Truncate["truncate_audio_to_last_n_seconds()<br/>n_seconds=8<br/>sample_rate=16000"]
    
    Check{{"Audio length<br/>vs 8 seconds"}}
    
    TruncOp["Truncate<br/>Keep last 128000 samples"]
    PadOp["Zero-pad<br/>Pad to 128000 samples"]
    KeepOp["Keep as-is<br/>Exactly 128000 samples"]
    
    Feature["feature_extractor<br/>WhisperFeatureExtractor<br/>chunk_length=8"]
    
    Extract["Extract input_features<br/>squeeze(0)<br/>expand_dims(0)"]
    
    Session["session.run()<br/>ort.InferenceSession<br/>ONNX_MODEL_PATH"]
    
    Sigmoid["outputs[0][0]<br/>Sigmoid probability"]
    
    Threshold{{"probability<br/>> 0.5?"}}
    
    Complete["prediction = 1<br/>Complete turn"]
    Incomplete["prediction = 0<br/>Incomplete turn"]
    
    Output["Return dict:<br/>prediction, probability"]
    
    Input --> Truncate
    Truncate --> Check
    Check -->|"> 8 seconds"| TruncOp
    Check -->|"< 8 seconds"| PadOp
    Check -->|"= 8 seconds"| KeepOp
    
    TruncOp --> Feature
    PadOp --> Feature
    KeepOp --> Feature
    
    Feature --> Extract
    Extract --> Session
    Session --> Sigmoid
    Sigmoid --> Threshold
    
    Threshold -->|"Yes"| Complete
    Threshold -->|"No"| Incomplete
    
    Complete --> Output
    Incomplete --> Output
```

**Sources**: [inference.py:17-72]()

---

## Audio Preprocessing

Before feature extraction, all audio undergoes temporal normalization to exactly 8 seconds (128,000 samples at 16kHz). This ensures consistent input dimensions for the ONNX model.

### Truncation and Padding Logic

The `truncate_audio_to_last_n_seconds()` function implements the preprocessing logic:

| Input Length | Operation | Implementation |
|--------------|-----------|----------------|
| > 8 seconds | Truncate | Keep last 128,000 samples: `audio_array[-max_samples:]` |
| < 8 seconds | Zero-pad | Prepend zeros: `np.pad(audio_array, (padding, 0), mode='constant')` |
| = 8 seconds | Pass-through | No modification |

**Key Design Decision**: The function preserves the **most recent** audio by truncating from the beginning. This prioritizes the latest speech content, which is most relevant for turn completion detection.

```mermaid
graph LR
    subgraph "Input Scenarios"
        Short["Short Audio<br/>(e.g., 2 seconds)<br/>32000 samples"]
        Exact["Exact Audio<br/>(8 seconds)<br/>128000 samples"]
        Long["Long Audio<br/>(e.g., 15 seconds)<br/>240000 samples"]
    end
    
    subgraph "Processing"
        PadFunc["np.pad()<br/>Prepend 96000 zeros"]
        NoOp["No operation"]
        TruncFunc["Array slice<br/>[-128000:]"]
    end
    
    subgraph "Output"
        Output["Normalized Audio<br/>8 seconds<br/>128000 samples"]
    end
    
    Short --> PadFunc
    Exact --> NoOp
    Long --> TruncFunc
    
    PadFunc --> Output
    NoOp --> Output
    TruncFunc --> Output
```

**Sources**: [inference.py:17-26]()

---

## Feature Extraction

Audio samples are converted to mel-spectrogram features using the Whisper feature extractor, configured for 8-second audio chunks.

### WhisperFeatureExtractor Configuration

The feature extractor is initialized at module load time with specific parameters:

```python
feature_extractor = WhisperFeatureExtractor(chunk_length=8)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunk_length` | `8` | Expected audio duration in seconds |
| `sampling_rate` | `16000` | Target sample rate (implicit) |
| `return_tensors` | `"np"` | Return NumPy arrays (not PyTorch tensors) |
| `padding` | `"max_length"` | Pad to maximum length |
| `max_length` | `128000` | Maximum samples (8 × 16000) |
| `truncation` | `True` | Enable truncation if needed |
| `do_normalize` | `True` | Apply audio normalization |

### Feature Tensor Shape Transformation

The feature extraction process produces mel-spectrogram features that undergo shape transformations for ONNX compatibility:

```mermaid
flowchart LR
    Raw["audio_array<br/>[128000]<br/>1D float32"]
    
    Extract["feature_extractor()<br/>Returns inputs dict"]
    
    InitShape["inputs.input_features<br/>[1, 80, 3000]<br/>batch × mels × time"]
    
    Squeeze["squeeze(0)<br/>[80, 3000]<br/>Remove batch dim"]
    
    Float["astype(np.float32)<br/>[80, 3000]<br/>Ensure float32"]
    
    Expand["expand_dims(axis=0)<br/>[1, 80, 3000]<br/>Add batch dim"]
    
    ONNX["ONNX Input<br/>input_features<br/>[1, 80, 3000]"]
    
    Raw --> Extract
    Extract --> InitShape
    InitShape --> Squeeze
    Squeeze --> Float
    Float --> Expand
    Expand --> ONNX
```

**Rationale**: The squeeze-then-expand sequence ensures the array is contiguous in memory and properly typed before ONNX inference.

**Sources**: [inference.py:14](), [inference.py:46-58]()

---

## ONNX Session Management

The inference engine uses ONNX Runtime with optimized session configuration for deterministic, single-threaded execution.

### Session Initialization

The `build_session()` function creates an optimized ONNX Runtime session:

```python
def build_session(onnx_path):
    so = ort.SessionOptions()
    so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    so.inter_op_num_threads = 1
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(onnx_path, sess_options=so)
```

| SessionOption | Value | Rationale |
|---------------|-------|-----------|
| `execution_mode` | `ORT_SEQUENTIAL` | Sequential execution for deterministic results |
| `inter_op_num_threads` | `1` | Single-threaded inference for predictable latency |
| `graph_optimization_level` | `ORT_ENABLE_ALL` | Maximum graph optimizations (fusion, constant folding) |

### Model Path Resolution

The default model path points to the CPU-optimized INT8 quantized model:

```python
ONNX_MODEL_PATH = "smart-turn-v3.1.onnx"
```

This path expects the model file in the current working directory. For production deployments, applications should specify absolute paths or resolve paths relative to the package installation location.

**Sources**: [inference.py:5](), [inference.py:7-12](), [inference.py:15]()

---

## Inference Execution

The ONNX model accepts mel-spectrogram features and returns sigmoid probabilities directly (the sigmoid activation is baked into the ONNX model).

### ONNX Runtime Invocation

```python
outputs = session.run(None, {"input_features": input_features})
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| First argument | `None` | Return all output nodes |
| Input dict key | `"input_features"` | ONNX model input name |
| Input dict value | `input_features` | NumPy array `[1, 80, 3000]` |

### Model Output Structure

```mermaid
graph TD
    Input["input_features<br/>[1, 80, 3000]<br/>Mel-spectrogram"]
    
    Model["ONNX Model<br/>smart-turn-v3.1.onnx<br/>Whisper Tiny + Classifier"]
    
    RawOutput["outputs[0]<br/>[1, 1]<br/>Raw logits + sigmoid"]
    
    Extract["outputs[0][0].item()<br/>Scalar float<br/>probability"]
    
    Threshold["if probability > 0.5"]
    
    Pred1["prediction = 1<br/>Complete"]
    Pred0["prediction = 0<br/>Incomplete"]
    
    Input --> Model
    Model --> RawOutput
    RawOutput --> Extract
    Extract --> Threshold
    Threshold -->|"True"| Pred1
    Threshold -->|"False"| Pred0
```

The model output is a 2D array `[1, 1]` containing the sigmoid probability. The `.item()` method extracts the scalar value.

**Sources**: [inference.py:60-67]()

---

## Output Interpretation

The function returns a dictionary with two fields providing both categorical prediction and confidence score.

### Return Value Structure

```python
{
    "prediction": 1,          # or 0
    "probability": 0.8732     # range: 0.0 to 1.0
}
```

### Prediction Semantics

| `prediction` | `probability` Range | Interpretation |
|--------------|---------------------|----------------|
| `1` | > 0.5 | Turn is **complete** - speaker has finished |
| `0` | ≤ 0.5 | Turn is **incomplete** - speaker likely to continue |

### Probability Interpretation Guidelines

| Probability Range | Confidence Level | Recommended Action |
|-------------------|------------------|-------------------|
| 0.9 - 1.0 | Very High | Immediately interrupt/respond |
| 0.7 - 0.9 | High | Safe to interrupt with short delay |
| 0.5 - 0.7 | Moderate | Wait for additional context |
| 0.3 - 0.5 | Low | Definitely wait, incomplete turn |
| 0.0 - 0.3 | Very Low | Strong incomplete signal |

**Note**: The 0.5 threshold is hard-coded in `predict_endpoint()`. Applications requiring custom thresholds should use the `probability` field directly for decision-making.

**Sources**: [inference.py:64-72]()

---

## Module-level Initialization

The inference module initializes both the feature extractor and ONNX session at import time for optimal performance.

```mermaid
graph TD
    Import["import inference"]
    
    LoadTransformers["Load transformers library"]
    LoadONNX["Load onnxruntime library"]
    
    InitFeature["feature_extractor = WhisperFeatureExtractor(chunk_length=8)"]
    BuildSession["session = build_session(ONNX_MODEL_PATH)"]
    
    LoadModel["Load smart-turn-v3.1.onnx<br/>Parse ONNX graph<br/>Apply optimizations"]
    
    Ready["Module Ready<br/>predict_endpoint() available"]
    
    Import --> LoadTransformers
    Import --> LoadONNX
    
    LoadTransformers --> InitFeature
    LoadONNX --> BuildSession
    
    BuildSession --> LoadModel
    InitFeature --> Ready
    LoadModel --> Ready
```

**Performance Impact**: Initial module import incurs ~1-2 seconds of overhead to load the ONNX model and initialize ONNX Runtime. Subsequent calls to `predict_endpoint()` have no initialization overhead.

**Memory Footprint**: The CPU INT8 model consumes approximately 8MB of RAM once loaded into the ONNX session.

**Sources**: [inference.py:14-15]()

---

## Example Usage

The module includes a self-contained test that demonstrates basic usage:

```python
if __name__ == "__main__":
    # Create a dummy audio array for testing (1 second of random audio)
    dummy_audio = np.random.randn(16000).astype(np.float32)
    
    result = predict_endpoint(dummy_audio)
    print(f"Prediction: {result['prediction']}")
    print(f"Probability: {result['probability']:.4f}")
```

### Production Usage Pattern

For production applications, typical usage follows this pattern:

1. **Obtain 16kHz audio samples** from microphone, file, or network stream
2. **Accumulate samples** into a NumPy array (float32)
3. **Call `predict_endpoint()`** when VAD detects silence (see [Real-time Audio Processing](#4.2))
4. **Interpret results** using both prediction and probability
5. **Make turn-taking decisions** based on confidence thresholds

**Integration Note**: `predict_endpoint()` is stateless and thread-safe after module initialization, allowing concurrent calls from multiple threads (though ONNX Runtime itself may serialize execution internally).

**Sources**: [inference.py:76-82]()

---

## Performance Characteristics

| Metric | CPU (INT8) | Notes |
|--------|-----------|-------|
| Inference Latency | 10-100ms | Varies by CPU generation and load |
| Model Size | 8MB | ONNX INT8 quantized |
| Memory Usage | ~20MB | Model + feature extractor + runtime |
| Throughput | ~50-100 inferences/sec | Single-threaded on modern CPU |

**Optimization Recommendations**:
- For GPU deployment, use the FP32 model variant (see [Pipecat Framework Integration](#5.2))
- For latency-critical applications, pre-warm the ONNX session with a dummy inference
- For batch processing, consider batching multiple audio samples (requires model modification)

**Sources**: inference.py, README.md (via context diagrams)

---

# Page: Real-time Audio Processing

# Real-time Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [predict.py](predict.py)
- [record_and_predict.py](record_and_predict.py)
- [requirements_inference.txt](requirements_inference.txt)

</details>



This document covers the real-time audio processing system that enables live turn detection by capturing microphone input, performing voice activity detection, and dynamically segmenting speech for Smart Turn inference. This system provides the foundation for real-time conversational AI applications.

For file-based audio processing, see [Standard Inference](#4.1). For integration into applications, see [Integration Options](#5).

## System Overview

The real-time audio processing system combines multiple components to provide live turn detection capabilities:

- **Audio Capture**: Continuous microphone input using PyAudio
- **Voice Activity Detection**: Silero VAD model for speech detection
- **Audio Segmentation**: Dynamic speech segment assembly with pre-buffering
- **Live Inference**: Integration with Smart Turn prediction engine

```mermaid
graph TB
    subgraph "Audio Input Layer"
        MIC["Microphone Input"]
        PYAUDIO["PyAudio Stream<br/>16kHz mono, 512 samples"]
    end
    
    subgraph "Voice Activity Detection"
        VAD_MODEL["SileroVAD<br/>silero_vad.onnx"]
        VAD_PROC["VAD Processing<br/>prob() method"]
        THRESHOLD["Speech Threshold<br/>VAD_THRESHOLD = 0.5"]
    end
    
    subgraph "Audio Segmentation"
        PRE_BUFFER["Pre-speech Buffer<br/>deque maxlen=pre_chunks"]
        SEGMENT_ASM["Segment Assembly<br/>segment list"]
        SILENCE_DETECT["Trailing Silence<br/>Detection"]
    end
    
    subgraph "Smart Turn Integration"
        PREDICT_EP["predict_endpoint()<br/>from inference.py"]
        RESULTS["Prediction Results<br/>Complete/Incomplete"]
    end
    
    MIC --> PYAUDIO
    PYAUDIO --> VAD_MODEL
    VAD_MODEL --> VAD_PROC
    VAD_PROC --> THRESHOLD
    
    THRESHOLD --> PRE_BUFFER
    PRE_BUFFER --> SEGMENT_ASM
    SEGMENT_ASM --> SILENCE_DETECT
    
    SILENCE_DETECT --> PREDICT_EP
    PREDICT_EP --> RESULTS
    
    RESULTS -.-> PRE_BUFFER
```

**Sources**: [record_and_predict.py:1-199]()

## Audio Capture Configuration

The system uses fixed audio parameters optimized for the Silero VAD model and Smart Turn inference:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Sample Rate | 16,000 Hz | Required by both VAD and Smart Turn models |
| Channels | 1 (mono) | Simplifies processing and model requirements |
| Chunk Size | 512 samples | Silero VAD requirement (32ms at 16kHz) |
| Format | PyAudio.paInt16 | Standard 16-bit PCM input |

```python
# Configuration constants from record_and_predict.py
RATE = 16000
CHUNK = 512
FORMAT = pyaudio.paInt16
CHANNELS = 1
```

The audio capture is handled by a PyAudio stream with these exact specifications at [record_and_predict.py:113-119]().

**Sources**: [record_and_predict.py:14-18](), [record_and_predict.py:113-119]()

## Voice Activity Detection System

### SileroVAD Integration

The `SileroVAD` class wraps the Silero VAD ONNX model to provide speech detection capabilities:

```mermaid
graph LR
    subgraph "SileroVAD Class"
        INIT["__init__()<br/>Initialize ONNX session"]
        STATE["Internal State<br/>_state, _context"]
        PROB["prob()<br/>Compute speech probability"]
        RESET["maybe_reset()<br/>Periodic state reset"]
    end
    
    subgraph "ONNX Model"
        SILERO["silero_vad.onnx<br/>External model file"]
        SESSION["ort.InferenceSession<br/>CPU execution"]
    end
    
    INIT --> SESSION
    SESSION --> SILERO
    PROB --> SESSION
    STATE --> PROB
    RESET --> STATE
```

The VAD system maintains internal state for context continuity and resets every 5 seconds to prevent drift at [record_and_predict.py:58-61]().

### Speech Detection Logic

The VAD processing follows this pattern:

1. **Chunk Processing**: Each 512-sample chunk is processed individually
2. **Context Management**: Previous 64 samples are maintained for continuity
3. **Probability Calculation**: Returns float probability of speech presence
4. **Threshold Comparison**: Speech detected when probability > 0.5

**Sources**: [record_and_predict.py:38-84](), [record_and_predict.py:130]()

## Audio Segmentation and Buffering

### Pre-speech Buffering

The system maintains a rolling buffer of audio before speech detection to capture the beginning of utterances:

```mermaid
stateDiagram-v2
    [*] --> Listening
    Listening --> PreBuffer: "Audio chunk received"
    PreBuffer --> PreBuffer: "No speech detected"
    PreBuffer --> SpeechTriggered: "Speech detected"
    SpeechTriggered --> CollectingSegment: "Initialize segment with pre-buffer"
    CollectingSegment --> CollectingSegment: "Continue speech"
    CollectingSegment --> CheckSilence: "Silence detected"
    CheckSilence --> CollectingSegment: "Silence < STOP_MS"
    CheckSilence --> ProcessSegment: "Silence >= STOP_MS"
    CollectingSegment --> ProcessSegment: "Duration >= MAX_DURATION_SECONDS"
    ProcessSegment --> Listening: "Reset for next segment"
```

### Segment Assembly Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `PRE_SPEECH_MS` | 200ms | Pre-speech buffer duration |
| `STOP_MS` | 1000ms | Trailing silence before segment end |
| `MAX_DURATION_SECONDS` | 8s | Maximum segment length (model limit) |

The segmentation logic at [record_and_predict.py:132-163]() implements a state machine that:

1. **Warm-up Phase**: Fills pre-buffer until speech trigger
2. **Collection Phase**: Assembles segment including pre-speech and ongoing audio
3. **Termination**: Ends on sufficient silence or duration limit
4. **Processing**: Passes complete segment to Smart Turn inference

**Sources**: [record_and_predict.py:21-23](), [record_and_predict.py:96-109](), [record_and_predict.py:132-163]()

## Real-time Prediction Integration

### Audio Format Conversion

Before prediction, the system converts audio from PyAudio format to Smart Turn model requirements:

```mermaid
graph LR
    subgraph "Format Conversion Pipeline"
        INT16["PyAudio Int16<br/>Raw stream data"]
        NP_INT16["NumPy int16<br/>np.frombuffer()"]
        FLOAT32["Float32 [-1,1]<br/>/ 32768.0"]
        CONCAT["Concatenated Segment<br/>np.concatenate()"]
    end
    
    subgraph "Smart Turn Processing"
        TRUNCATE["truncate_audio_to_last_n_seconds()<br/>8-second window"]
        WHISPER_FE["WhisperFeatureExtractor<br/>Mel-spectrogram"]
        ONNX_INFERENCE["ONNX Inference Session<br/>smart-turn-v3.0.onnx"]
    end
    
    INT16 --> NP_INT16
    NP_INT16 --> FLOAT32
    FLOAT32 --> CONCAT
    CONCAT --> TRUNCATE
    TRUNCATE --> WHISPER_FE
    WHISPER_FE --> ONNX_INFERENCE
```

The conversion happens at [record_and_predict.py:125-127]() for each chunk, and segment processing occurs at [record_and_predict.py:173-195]().

### Live Inference Flow

The `_process_segment()` function handles the integration with the Smart Turn model:

1. **Validation**: Ensures non-empty audio segment
2. **Format Conversion**: Maintains float32 format for inference
3. **Prediction Call**: Invokes `predict_endpoint()` from inference module  
4. **Results Display**: Shows prediction and probability in real-time
5. **Performance Metrics**: Reports inference timing

**Sources**: [record_and_predict.py:173-195](), [record_and_predict.py:125-127](), [inference.py:29-72]()

## Performance and Configuration

### Threading and Optimization

The system is configured for real-time performance:

- **Single-threaded VAD**: Prevents context switching overhead
- **Stream Management**: Pauses capture during processing to avoid buffer overflow
- **State Reset**: Prevents VAD model drift over long sessions

### Timing Characteristics

| Operation | Typical Duration |
|-----------|------------------|
| VAD per chunk | < 1ms |
| Smart Turn inference | 5-50ms (depends on hardware) |
| Audio capture rate | 32ms per chunk (512 samples @ 16kHz) |

The system processes audio in real-time by ensuring inference time is shorter than the accumulation of new audio data.

**Sources**: [record_and_predict.py:42-47](), [record_and_predict.py:153-162](), [record_and_predict.py:184-194]()

---

# Page: File-based Prediction

# File-based Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [predict.py](predict.py)
- [record_and_predict.py](record_and_predict.py)
- [requirements_inference.txt](requirements_inference.txt)

</details>



## Purpose and Scope

This document describes the file-based prediction utility for batch processing audio files with the Smart Turn model. The `predict.py` script provides a command-line interface for analyzing pre-recorded audio files to determine whether they represent complete or incomplete speech turns.

For real-time microphone-based prediction with VAD integration, see [Real-time Audio Processing](#4.2). For direct programmatic access to the prediction API, see [Core Inference API](#4.1).

**Sources:** predict.py, inference.py

## Overview

The file-based prediction system is a lightweight command-line utility that wraps the core inference API to process audio files. It handles the complete preprocessing pipeline including audio loading, resampling, normalization, and format conversion before invoking the prediction endpoint.

```mermaid
graph LR
    A["Audio File<br/>(any format)"] --> B["predict.py<br/>CLI script"]
    B --> C["librosa.load<br/>Audio loading"]
    C --> D["librosa.resample<br/>16kHz conversion"]
    D --> E["Normalization<br/>[-1, 1] range"]
    E --> F["predict_endpoint<br/>(inference.py)"]
    F --> G["Results<br/>prediction + probability"]
    
    style B fill:#f9f9f9
    style F fill:#f9f9f9
```

**Sources:** predict.py:1-50

## Command-Line Interface

The `predict.py` script provides a simple command-line interface that accepts a single audio file path as an argument.

### Usage Syntax

```bash
python predict.py <path_to_file>
```

### File Format Support

The utility leverages `librosa.load` to support a wide range of audio formats:

| Format | Extension | Notes |
|--------|-----------|-------|
| WAV | `.wav` | Uncompressed PCM |
| FLAC | `.flac` | Lossless compression |
| MP3 | `.mp3` | Lossy compression |
| OGG | `.ogg` | Lossy compression |
| M4A | `.m4a` | AAC codec |
| Other | Various | Any format supported by libsndfile/audioread |

**Sources:** predict.py:17-18, requirements_inference.txt:7-8

## Audio Preprocessing Pipeline

The preprocessing pipeline in `predict.py` performs four essential operations to prepare audio for the model.

```mermaid
flowchart TD
    A["Input Audio File"] --> B["librosa.load<br/>sr=None, mono=True"]
    B --> C{"Sample Rate<br/>== 16000 Hz?"}
    C -->|No| D["librosa.resample<br/>orig_sr → 16000"]
    C -->|Yes| E["Check dtype"]
    D --> E
    E --> F{"dtype<br/>== float32?"}
    F -->|No| G["audio.astype(np.float32)"]
    F -->|Yes| H["Check amplitude"]
    G --> H
    H --> I{"max(abs(audio))<br/>> 1.0?"}
    I -->|Yes| J["audio / max(abs(audio))"]
    I -->|No| K["predict_endpoint(audio)"]
    J --> K
    K --> L["Result dict"]
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
```

**Sources:** predict.py:17-37

### Pipeline Steps

#### 1. Audio Loading
[predict.py:18]() loads the audio file using `librosa.load` with `sr=None` to preserve the original sample rate and `mono=True` to convert to single-channel audio.

```python
audio, sr = librosa.load(file_path, sr=None, mono=True)
```

#### 2. Resampling
[predict.py:23-25]() resamples the audio to 16kHz if the original sample rate differs from the model's expected rate.

| Original SR | Action | Method |
|-------------|--------|--------|
| 16000 Hz | No resampling | Pass through |
| Other | Resample to 16000 Hz | `librosa.resample` |

#### 3. Data Type Conversion
[predict.py:28-29]() ensures the audio is in `float32` format as required by the ONNX model.

#### 4. Amplitude Normalization
[predict.py:32-33]() normalizes audio that exceeds the [-1, 1] range by dividing by the maximum absolute value.

**Sources:** predict.py:18-34

## Input Requirements

The file-based prediction system accepts audio files with the following specifications:

| Parameter | Requirement | Automatic Handling |
|-----------|-------------|-------------------|
| **Sample Rate** | Any (converted to 16kHz) | Yes - automatic resampling |
| **Channels** | Any (converted to mono) | Yes - automatic mixing |
| **Duration** | Any (processed as 8-second segments) | Yes - truncated/padded by inference |
| **Format** | Any librosa-supported format | Yes - automatic decoding |
| **Bit Depth** | Any | Yes - normalized to float32 |
| **Amplitude Range** | Any | Yes - normalized to [-1, 1] |

### Duration Handling

The audio file can be of any length. The prediction endpoint [inference.py:17-26]() automatically processes only the last 8 seconds of audio:

- **Audio > 8 seconds**: Truncated to last 8 seconds
- **Audio < 8 seconds**: Zero-padded at the beginning to 8 seconds
- **Audio = 8 seconds**: Used as-is

**Sources:** predict.py:18-34, inference.py:17-26

## Output Format

The script prints diagnostic information during processing and returns a structured prediction result.

### Console Output

```mermaid
graph TD
    A["Start"] --> B["Print: Loading audio file"]
    B --> C["Print: Loaded audio stats<br/>(SR, duration)"]
    C --> D{"Resampling<br/>needed?"}
    D -->|Yes| E["Print: Resampling message"]
    D -->|No| F["Print: Running endpoint prediction"]
    E --> F
    F --> G["Print: Results header"]
    G --> H["Print: Prediction (Complete/Incomplete)"]
    H --> I["Print: Probability value"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

**Sources:** predict.py:16-42

### Result Structure

The `predict_endpoint` function returns a dictionary with two fields:

| Field | Type | Description | Range |
|-------|------|-------------|-------|
| `prediction` | `int` | Binary classification | `0` (Incomplete) or `1` (Complete) |
| `probability` | `float` | Confidence score | `0.0` to `1.0` |

The prediction is determined by thresholding the probability at 0.5 [inference.py:67]().

**Example Output:**
```
Loading audio file: example.wav
Loaded audio with sample rate: 44100 Hz, duration: 3.45 seconds
Resampling from 44100Hz to 16000Hz
Running endpoint prediction...

Results:
Prediction: Complete
Probability of complete: 0.8734
```

**Sources:** predict.py:16-42, inference.py:66-72

## Execution Flow

The complete execution flow maps command-line input to prediction output through a series of processing stages.

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as predict.py::main()
    participant Librosa as librosa
    participant Inference as predict_endpoint
    participant ONNX as ONNX Runtime
    
    CLI->>Main: python predict.py audio.wav
    Main->>Main: Parse sys.argv[1]
    Main->>Librosa: load(file_path, sr=None, mono=True)
    Librosa-->>Main: audio array, sample_rate
    Main->>Main: Check/resample to 16kHz
    Main->>Main: Convert to float32
    Main->>Main: Normalize amplitude
    Main->>Inference: predict_endpoint(audio)
    Inference->>Inference: truncate_audio_to_last_n_seconds(audio, 8)
    Inference->>Inference: feature_extractor(audio, ...)
    Inference->>ONNX: session.run(None, input_features)
    ONNX-->>Inference: probability output
    Inference->>Inference: threshold at 0.5
    Inference-->>Main: {prediction, probability}
    Main->>CLI: Print results
```

**Sources:** predict.py:8-46, inference.py:29-72

## Error Handling

The script includes exception handling for common failure scenarios:

```mermaid
graph TD
    A["main() execution"] --> B{"Arguments<br/>provided?"}
    B -->|No| C["Print usage message<br/>sys.exit(1)"]
    B -->|Yes| D["Try block"]
    D --> E["Audio loading"]
    E --> F["Preprocessing"]
    F --> G["Prediction"]
    G --> H["Print results"]
    H --> I["Exit 0"]
    
    D -.->|Exception| J["Catch block"]
    J --> K["Print error message"]
    K --> L["sys.exit(1)"]
    
    style C fill:#ffe6e6
    style J fill:#ffe6e6
    style K fill:#ffe6e6
    style L fill:#ffe6e6
```

[predict.py:44-46]() catches all exceptions during processing and prints a descriptive error message before exiting with code 1.

**Common Error Scenarios:**
- File not found or inaccessible
- Unsupported audio format
- Corrupted audio data
- Insufficient memory for large files
- Missing dependencies

**Sources:** predict.py:8-46

## Dependencies

The file-based prediction system requires the following Python packages:

| Package | Purpose | Used In |
|---------|---------|---------|
| `librosa` | Audio loading and resampling | [predict.py:1]() |
| `soundfile` | Audio I/O backend for librosa | Implicit dependency |
| `numpy` | Array operations | [predict.py:3]() |
| `onnxruntime` | Model inference | Via inference.py |
| `transformers` | Feature extraction | Via inference.py |

**Sources:** predict.py:1-5, requirements_inference.txt:1-9

## Usage Examples

### Basic Usage

```bash
# Analyze a single audio file
python predict.py path/to/audio.wav
```

### Batch Processing

The script processes one file at a time. For batch processing, use shell scripting:

```bash
# Process all WAV files in a directory
for file in *.wav; do
    echo "Processing $file"
    python predict.py "$file"
    echo "---"
done
```

### Integration with Other Tools

```bash
# Process files matching a pattern
find ./recordings -name "*.flac" -exec python predict.py {} \;

# Save results to a file
python predict.py audio.wav > results.txt

# Process with error logging
python predict.py audio.wav 2> errors.log
```

**Sources:** predict.py:8-50

## Comparison with Other Inference Methods

The file-based prediction approach differs from other inference methods in the Smart Turn system:

| Feature | File-based (predict.py) | Real-time (record_and_predict.py) | Direct API (inference.py) |
|---------|------------------------|-----------------------------------|--------------------------|
| **Input Source** | Pre-recorded files | Live microphone | Numpy arrays |
| **VAD Integration** | No | Yes (Silero VAD) | No |
| **Preprocessing** | Full (load, resample, normalize) | Minimal (chunk conversion) | None (expects 16kHz float32) |
| **Use Case** | Batch analysis, testing | Live voice agents | Programmatic integration |
| **Latency** | Not time-critical | Real-time constraints | Depends on caller |
| **State Management** | Stateless | Stateful (segment tracking) | Stateless |
| **Output** | Console text | Console text + segment detection | Dictionary object |

For details on the other inference methods:
- Real-time processing: See [Real-time Audio Processing](#4.2)
- Direct API access: See [Core Inference API](#4.1)

**Sources:** predict.py:1-50, record_and_predict.py:1-199, inference.py:29-72

## Performance Characteristics

File-based prediction performance depends primarily on:

1. **File I/O**: Reading and decoding the audio file (varies by format and size)
2. **Resampling**: Converting to 16kHz (if needed, proportional to file duration)
3. **Model Inference**: ONNX prediction on 8-second segment (~10-100ms on CPU)

**Typical Execution Times:**

| File Duration | File Format | Approximate Total Time |
|--------------|-------------|----------------------|
| < 8 seconds | WAV | 50-200ms |
| < 8 seconds | MP3/FLAC | 100-300ms |
| > 8 seconds | WAV | 100-400ms |
| > 8 seconds | MP3/FLAC | 200-600ms |

The inference time itself is consistent at 10-100ms on CPU regardless of file duration, since only the last 8 seconds are processed. File I/O and resampling dominate the total execution time for this utility.

**Sources:** predict.py:1-50, inference.py:29-72

---

# Page: Integration Options

# Integration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the deployment and integration patterns available for Smart Turn v3.1 in production applications. It describes the three primary integration approaches, their architectural differences, performance characteristics, and selection criteria.

For detailed implementation instructions for each approach, see:
- Local Python integration: [Local Python Integration](#5.1)
- Pipecat framework usage: [Pipecat Framework Integration](#5.2)
- Hosted API service: [Fal Cloud Service](#5.3)

For information about the underlying inference implementation, see [Core Inference API](#4.1).

**Sources:** README.md, inference.py

---

## Overview of Integration Approaches

Smart Turn v3.1 supports three distinct integration patterns, each optimized for different deployment scenarios:

| Integration Type | Deployment Model | Primary Use Case | Control Level |
|-----------------|------------------|------------------|---------------|
| **Local Python** | Embedded library | Custom applications requiring maximum control | Full |
| **Pipecat Framework** | Framework component | Voice agent development with managed infrastructure | Medium |
| **Fal Cloud Service** | Hosted API | Applications without infrastructure management | Limited |

Each approach provides access to the same underlying model but differs in deployment complexity, operational requirements, and feature availability.

**Sources:** README.md:72-101

---

## Integration Architecture

The following diagram illustrates how the three integration approaches relate to the Smart Turn model runtime and external dependencies:

```mermaid
graph TB
    subgraph "Application Layer"
        App1["Custom Python Application"]
        App2["Pipecat Voice Agent"]
        App3["External Application<br/>(any language)"]
    end
    
    subgraph "Integration Layer"
        subgraph LocalInt["Local Python Integration"]
            PredictEndpoint["predict_endpoint()<br/>(inference.py)"]
            ModelPy["model.py<br/>SmartTurnModel class"]
        end
        
        subgraph PipecatInt["Pipecat Framework Integration"]
            LocalAnalyzer["LocalSmartTurnAnalyzerV3<br/>(Pipecat v0.0.85+)"]
            PipecatCloud["Pipecat Cloud Runtime<br/>~65ms inference"]
        end
        
        subgraph FalInt["Fal Cloud Service"]
            FalAPI["POST /fal-ai/smart-turn<br/>https://fal.run"]
        end
    end
    
    subgraph "Model Runtime"
        ONNX_CPU["ONNX Runtime (CPU)<br/>smart-turn-v3.1.onnx<br/>int8, 8MB"]
        ONNX_GPU["ONNX Runtime (GPU)<br/>smart-turn-v3.1-fp32.onnx<br/>fp32, 32MB"]
    end
    
    subgraph "External Dependencies"
        VAD["Silero VAD<br/>Voice Activity Detection"]
        HFHub["HuggingFace Hub<br/>Model Repository"]
    end
    
    App1 --> PredictEndpoint
    App2 --> LocalAnalyzer
    App3 --> FalAPI
    
    PredictEndpoint --> ModelPy
    ModelPy --> ONNX_CPU
    ModelPy --> ONNX_GPU
    
    LocalAnalyzer --> ONNX_CPU
    PipecatCloud --> ONNX_GPU
    
    FalAPI --> ONNX_GPU
    
    PredictEndpoint --> VAD
    LocalAnalyzer --> VAD
    
    ONNX_CPU --> HFHub
    ONNX_GPU --> HFHub
    
    style LocalInt fill:#f9f9f9
    style PipecatInt fill:#f9f9f9
    style FalInt fill:#f9f9f9
```

**Architecture Notes:**

- **Local Python Integration** provides direct access to `predict_endpoint()` function in [inference.py](), which loads models via [model.py]() and performs inference using ONNX Runtime
- **Pipecat Framework Integration** uses `LocalSmartTurnAnalyzerV3` class, which internally calls the same prediction logic but integrates with Pipecat's audio pipeline
- **Fal Cloud Service** exposes an HTTP API endpoint that runs inference on managed infrastructure
- All integration paths support both CPU (int8) and GPU (fp32) model variants
- VAD integration is handled differently: local/Pipecat integrations coordinate directly with Silero VAD, while Fal API accepts pre-segmented audio

**Sources:** README.md:72-101, inference.py

---

## Integration Selection Matrix

The following table provides detailed comparison criteria for selecting an integration approach:

| Criterion | Local Python | Pipecat Framework | Fal Cloud Service |
|-----------|--------------|-------------------|-------------------|
| **Deployment Complexity** | Medium - requires Python environment setup | Low - managed by Pipecat infrastructure | Minimal - HTTP API only |
| **Infrastructure Requirements** | Self-managed compute resources | Pipecat Cloud or self-hosted | None (managed) |
| **Model Download** | Manual or automatic from HuggingFace | Automatic | Not required |
| **Dependencies** | PyTorch, ONNX Runtime, numpy, scipy | Pipecat SDK (includes dependencies) | HTTP client only |
| **Latency Range** | 10-100ms (CPU) or 50-65ms (GPU) | 50-65ms (typical on Pipecat Cloud) | 65-150ms (includes network + cold start) |
| **Throughput Scaling** | Limited by local resources | Scales with Pipecat Cloud instances | Auto-scales with serverless functions |
| **Cost Model** | Self-hosted infrastructure costs | Pipecat Cloud pricing | Per-request pricing |
| **VAD Integration** | Manual coordination required | Built-in coordination | Pre-segment audio before API call |
| **Customization** | Full access to model and preprocessing | Framework-level configuration | API parameters only |
| **Language Support** | Python only | Python (Pipecat SDK) | Any language via HTTP |

**Sources:** README.md:17-22, README.md:72-101

---

## Model Variant Selection

Smart Turn v3.1 is distributed in two model variants, each optimized for different deployment scenarios:

### CPU Model (int8 quantized)

**File:** `smart-turn-v3.1.onnx`  
**Size:** 8MB  
**Precision:** INT8 quantized weights  
**Inference Time:** 10-100ms depending on CPU capabilities

**Recommended for:**
- Edge deployment (mobile, IoT devices)
- Desktop applications
- Server deployments without GPU access
- Cost-sensitive scenarios where GPU expense is prohibitive
- Applications where 8MB model size is critical constraint

### GPU Model (fp32 unquantized)

**File:** `smart-turn-v3.1-fp32.onnx`  
**Size:** 32MB  
**Precision:** FP32 full precision weights  
**Inference Time:** 50-65ms on typical GPUs

**Recommended for:**
- Server deployments with GPU acceleration
- Pipecat Cloud instances
- Hosted services (Fal)
- Applications requiring maximum accuracy (~1% improvement over CPU model)
- Latency-critical applications where consistent 50-65ms is required

### Model Selection by Integration Type

```mermaid
graph LR
    subgraph Integrations["Integration Approaches"]
        Local["Local Python Integration"]
        Pipecat["Pipecat Framework"]
        Fal["Fal Cloud Service"]
    end
    
    subgraph Models["Model Variants"]
        CPU["CPU Model<br/>smart-turn-v3.1.onnx<br/>8MB int8"]
        GPU["GPU Model<br/>smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
    end
    
    Local -->|"Supports both<br/>Auto-detect available"| CPU
    Local -->|"Supports both<br/>Auto-detect available"| GPU
    
    Pipecat -->|"Default choice<br/>Edge/desktop"| CPU
    Pipecat -->|"Pipecat Cloud<br/>GPU instances"| GPU
    
    Fal -->|"Always uses<br/>Managed GPU"| GPU
```

**Model Loading Logic:**

The model selection is typically automatic. In local integration, the system detects available hardware:

- If CUDA/GPU is available and `use_gpu=True` parameter is set, loads fp32 GPU model
- Otherwise, loads int8 CPU model
- Model files are downloaded from HuggingFace Hub on first use
- Subsequent runs load from local cache

**Sources:** README.md:20-22, inference.py

---

## Code Entry Points Reference

The following diagram maps integration approaches to specific code entities and execution paths:

```mermaid
graph TB
    subgraph LocalPython["Local Python Integration"]
        InferencePy["inference.py"]
        PredictFunc["predict_endpoint()<br/>Main inference function"]
        ModelClass["model.py<br/>SmartTurnModel class"]
        LoadModel["load_model()<br/>Initialization"]
        
        InferencePy --> PredictFunc
        PredictFunc --> ModelClass
        ModelClass --> LoadModel
    end
    
    subgraph PipecatFW["Pipecat Framework"]
        PipecatSDK["Pipecat SDK v0.0.85+"]
        AnalyzerClass["LocalSmartTurnAnalyzerV3<br/>Framework component"]
        PipecatDocs["docs.pipecat.ai/server/utilities/<br/>smart-turn/smart-turn-overview"]
        
        PipecatSDK --> AnalyzerClass
        AnalyzerClass -.->|"See documentation"| PipecatDocs
    end
    
    subgraph FalCloud["Fal Cloud Service"]
        FalEndpoint["POST https://fal.run/fal-ai/smart-turn"]
        FalDocs["fal.ai/models/fal-ai/<br/>smart-turn/api"]
        FalAuth["Authorization: Key FAL_KEY<br/>Header authentication"]
        
        FalEndpoint --> FalAuth
        FalEndpoint -.->|"See API docs"| FalDocs
    end
    
    subgraph Examples["Usage Examples"]
        PredictPy["predict.py<br/>File-based prediction"]
        RecordPy["record_and_predict.py<br/>Real-time audio"]
        CurlExample["curl command<br/>README.md:96-101"]
        
        PredictPy -->|"Imports"| PredictFunc
        RecordPy -->|"Imports"| PredictFunc
        CurlExample -->|"Demonstrates"| FalEndpoint
    end
    
    subgraph ModelFiles["Model Artifacts"]
        HFRepo["huggingface.co/pipecat-ai/smart-turn-v3"]
        CPUFile["smart-turn-v3.1.onnx<br/>8MB int8"]
        GPUFile["smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
        
        HFRepo --> CPUFile
        HFRepo --> GPUFile
    end
    
    LoadModel -.->|"Downloads from"| HFRepo
    AnalyzerClass -.->|"Downloads from"| HFRepo
    FalEndpoint -.->|"Uses models from"| HFRepo
```

**Key Code Locations:**

| Component | File Path | Primary Functions/Classes |
|-----------|-----------|---------------------------|
| Core inference logic | [inference.py]() | `predict_endpoint()`, `process_audio()` |
| Model definition | [model.py]() | `SmartTurnModel`, `load_model()` |
| File-based example | [predict.py]() | CLI entry point for batch processing |
| Real-time example | [record_and_predict.py]() | VAD integration and streaming example |
| Pipecat integration | Pipecat SDK (external) | `LocalSmartTurnAnalyzerV3` |
| Fal API documentation | External | https://fal.ai/models/fal-ai/smart-turn/api |

**Sources:** README.md:72-101, inference.py, model.py, predict.py, record_and_predict.py

---

## Integration Decision Flowchart

```mermaid
graph TD
    Start["Select Integration Approach"]
    
    Q1{"Do you need to<br/>manage infrastructure?"}
    Q2{"Are you building<br/>with Pipecat framework?"}
    Q3{"Do you need<br/>custom audio processing?"}
    Q4{"Do you have<br/>GPU available?"}
    Q5{"Is model size<br/>critical? (<10MB)"}
    
    UseFal["Use Fal Cloud Service<br/>Hosted API integration"]
    UsePipecat["Use Pipecat Framework<br/>LocalSmartTurnAnalyzerV3"]
    UseLocal["Use Local Python<br/>predict_endpoint()"]
    
    ChooseCPU["Choose CPU model<br/>smart-turn-v3.1.onnx<br/>8MB int8"]
    ChooseGPU["Choose GPU model<br/>smart-turn-v3.1-fp32.onnx<br/>32MB fp32"]
    
    Start --> Q1
    Q1 -->|"No, prefer<br/>managed service"| UseFal
    Q1 -->|"Yes, can self-host"| Q2
    
    Q2 -->|"Yes"| UsePipecat
    Q2 -->|"No"| Q3
    
    Q3 -->|"Yes, need full control"| UseLocal
    Q3 -->|"No, standard flow OK"| UsePipecat
    
    UseLocal --> Q4
    UsePipecat --> Q4
    
    Q4 -->|"Yes"| ChooseGPU
    Q4 -->|"No"| Q5
    
    Q5 -->|"Yes"| ChooseCPU
    Q5 -->|"No, 32MB OK"| ChooseGPU
    
    UseFal --> ChooseGPU
```

**Sources:** README.md:72-101

---

## Performance Characteristics by Integration

The following table summarizes typical performance metrics for each integration approach under standard production conditions:

| Metric | Local Python (CPU) | Local Python (GPU) | Pipecat Framework | Fal Cloud Service |
|--------|-------------------|-------------------|-------------------|-------------------|
| **Cold Start** | First model load ~30s | First model load ~30s | First model load ~30s | ~1-5s per request |
| **Warm Inference** | 10-100ms | 50-65ms | 50-65ms typical | 65-150ms |
| **Memory Usage** | ~100MB | ~200MB | Varies by instance | N/A (managed) |
| **Model Size** | 8MB download | 32MB download | 8MB or 32MB | N/A |
| **Concurrent Requests** | Limited by CPU cores | Limited by GPU memory | Scales with instances | Auto-scaling |
| **Network Latency** | 0ms (local) | 0ms (local) | Varies (cloud) or 0ms (local) | 20-100ms typical |

**Notes:**
- Cold start time includes model download from HuggingFace Hub (first run only)
- Warm inference time is per audio segment up to 8 seconds
- Local/Pipecat inference can use either CPU or GPU model variant
- Fal Cloud Service always uses GPU model variant
- Concurrent request handling depends on deployment configuration

**Sources:** README.md:17-19, README.md:80

---

## Audio Input Requirements

All integration approaches share the same audio input requirements:

**Format Specification:**
- **Sample Rate:** 16kHz mono PCM
- **Duration:** Up to 8 seconds supported
- **Recommended Usage:** Full audio of user's current turn
- **Preprocessing:** VAD-segmented audio (silence periods detected)

**VAD Coordination:**

Smart Turn is designed to work in conjunction with Voice Activity Detection (VAD):

1. VAD model (e.g., Silero) detects speech and silence periods
2. When VAD detects silence (typically 200ms threshold), trigger Smart Turn
3. Smart Turn analyzes the entire user turn recording
4. If user continues speaking, re-run Smart Turn with updated audio including new speech

**Important:** Smart Turn does not replace VAD. It provides turn completion detection during VAD-detected silence periods.

**Integration-Specific Input Handling:**

| Integration | Input Format | VAD Handling |
|-------------|--------------|--------------|
| Local Python | numpy array (float32) or bytes | Manual coordination via code |
| Pipecat Framework | Audio frames via pipeline | Built-in coordination |
| Fal Cloud Service | Audio file URL or base64 | Pre-segment before API call |

**Sources:** README.md:103-111, inference.py

---

## Common Integration Patterns

### Pattern 1: Embedded Real-time Processing

```
Application → VAD → Smart Turn (local) → Decision Logic
```

**Use Case:** Desktop applications, mobile apps with on-device processing  
**Integration:** Local Python with `predict_endpoint()`  
**Example Code Location:** [record_and_predict.py]()

### Pattern 2: Framework-Managed Pipeline

```
Pipecat Pipeline → LocalSmartTurnAnalyzerV3 → Turn Events
```

**Use Case:** Voice agents built with Pipecat framework  
**Integration:** Pipecat Framework with `LocalSmartTurnAnalyzerV3`  
**Documentation:** https://docs.pipecat.ai/server/utilities/smart-turn/smart-turn-overview

### Pattern 3: API-Based Serverless

```
Application → Audio Storage → Fal API → Webhook/Polling
```

**Use Case:** Multi-language applications, serverless architectures  
**Integration:** Fal Cloud Service HTTP API  
**API Documentation:** https://fal.ai/models/fal-ai/smart-turn/api

**Sources:** README.md:54-68, README.md:72-101, record_and_predict.py

---

## Migration Paths

Applications can migrate between integration approaches as requirements evolve:

| From | To | Migration Complexity | Rationale |
|------|----|--------------------|-----------|
| Fal API | Local Python | Medium | Reduce costs, eliminate network latency |
| Local Python | Pipecat Framework | Low | Gain framework features (TTS, LLM, etc.) |
| Local Python | Fal API | Low | Eliminate infrastructure management |
| Pipecat Framework | Local Python | Medium | Need custom audio processing logic |

**Migration Considerations:**
- Audio format requirements remain consistent across integrations
- Model weights are identical (same HuggingFace repository)
- Inference logic is the same, only deployment model changes
- VAD coordination logic may need adjustment

**Sources:** README.md:72-101

---

# Page: Local Python Integration

# Local Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)
- [requirements.txt](requirements.txt)

</details>



This document covers direct integration of the Smart Turn model into Python applications using the core inference components. Local Python integration provides the most direct access to the Smart Turn v3 model, allowing developers to embed turn detection capabilities directly into their applications without external dependencies or cloud services.

For integration with the Pipecat framework, see [Pipecat Framework Integration](#5.2). For cloud-based deployment, see [Fal Cloud Service](#5.3).

## Core Components Overview

Local Python integration relies on two primary modules that handle model loading, audio preprocessing, and inference execution:

```mermaid
graph TB
    subgraph "Local Python Integration Components"
        INFERENCE["inference.py<br/>predict_endpoint()"]
        MODEL["model.py<br/>Model Definition"]
        ONNX_MODEL["smart-turn-v3.0.onnx<br/>Quantized ONNX Model"]
    end
    
    subgraph "External Dependencies"
        WHISPER_FE["WhisperFeatureExtractor<br/>transformers library"]
        ONNX_RT["onnxruntime<br/>ONNX Inference Session"]
    end
    
    subgraph "Application Integration"
        USER_APP["User Application"]
        AUDIO_INPUT["Audio Input<br/>numpy array"]
        PREDICTION_OUTPUT["Prediction Output<br/>dict with prediction/probability"]
    end
    
    USER_APP --> AUDIO_INPUT
    AUDIO_INPUT --> INFERENCE
    INFERENCE --> WHISPER_FE
    INFERENCE --> ONNX_RT
    ONNX_RT --> ONNX_MODEL
    INFERENCE --> PREDICTION_OUTPUT
    PREDICTION_OUTPUT --> USER_APP
    
    MODEL -.-> ONNX_MODEL
```

**Sources:** [README.md:86-91](), [inference.py:1-82]()

## Setup and Dependencies

Local integration requires obtaining the core inference files and installing the necessary Python dependencies:

| Component | Purpose | Source |
|-----------|---------|---------|
| `inference.py` | Core prediction logic and audio preprocessing | Repository root |
| `model.py` | Model architecture definition (optional for inference) | Repository root |
| `smart-turn-v3.0.onnx` | Quantized ONNX model file | Downloaded automatically or from HuggingFace |

### Required Dependencies

The local integration depends on these Python packages:

```python
# Core inference dependencies
onnxruntime  # ONNX model execution
transformers # WhisperFeatureExtractor
numpy        # Audio array processing
```

**Sources:** [README.md:28-34](), [inference.py:1-4]()

## Core Inference Function

The `predict_endpoint()` function serves as the primary interface for local Smart Turn inference:

### Function Signature and Usage

```python
def predict_endpoint(audio_array):
    """
    Predict whether an audio segment is complete (turn ended) or incomplete.
    
    Args:
        audio_array: Numpy array containing audio samples at 16kHz
        
    Returns:
        Dictionary containing prediction results:
        - prediction: 1 for complete, 0 for incomplete  
        - probability: Probability of completion (sigmoid output)
    """
```

### Input Requirements

| Parameter | Type | Requirements |
|-----------|------|--------------|
| `audio_array` | `numpy.ndarray` | 16kHz PCM audio, up to 8 seconds |
| Sample Rate | 16000 Hz | Fixed requirement for model compatibility |
| Audio Length | Variable | Automatically truncated or padded to 8 seconds |

### Output Format

The function returns a dictionary with standardized prediction results:

```python
{
    "prediction": 1,        # Binary: 1=Complete, 0=Incomplete
    "probability": 0.8542   # Float: Sigmoid probability [0.0, 1.0]
}
```

**Sources:** [inference.py:29-72]()

## Audio Processing Pipeline

The local inference pipeline implements a comprehensive audio preprocessing and feature extraction workflow:

```mermaid
graph TB
    subgraph "Audio Input Processing"
        INPUT["Raw Audio Array<br/>numpy.ndarray"]
        TRUNCATE["truncate_audio_to_last_n_seconds()<br/>8-second windowing"]
        PADDED["Processed Audio<br/>128,000 samples (8s @ 16kHz)"]
    end
    
    subgraph "Feature Extraction"
        WHISPER_EXTRACTOR["WhisperFeatureExtractor<br/>chunk_length=8"]
        MEL_FEATURES["Mel-spectrogram Features<br/>input_features tensor"]
        RESHAPE["Tensor Reshaping<br/>Add batch dimension"]
    end
    
    subgraph "ONNX Inference"
        SESSION_BUILD["build_session()<br/>SessionOptions configuration"]
        ONNX_SESSION["ort.InferenceSession<br/>smart-turn-v3.0.onnx"]
        INFERENCE_RUN["session.run()<br/>Forward pass"]
    end
    
    subgraph "Output Processing"
        RAW_OUTPUT["Raw ONNX Output<br/>Sigmoid probabilities"]
        THRESHOLD["Threshold @ 0.5<br/>Binary classification"]
        RESULT["Final Prediction<br/>dict with prediction/probability"]
    end
    
    INPUT --> TRUNCATE
    TRUNCATE --> PADDED
    PADDED --> WHISPER_EXTRACTOR
    WHISPER_EXTRACTOR --> MEL_FEATURES
    MEL_FEATURES --> RESHAPE
    
    RESHAPE --> ONNX_SESSION
    SESSION_BUILD --> ONNX_SESSION
    ONNX_SESSION --> INFERENCE_RUN
    INFERENCE_RUN --> RAW_OUTPUT
    
    RAW_OUTPUT --> THRESHOLD
    THRESHOLD --> RESULT
```

### Audio Preprocessing Details

The `truncate_audio_to_last_n_seconds()` function handles audio length normalization:

- **Truncation**: Audio longer than 8 seconds is truncated from the beginning, keeping the most recent 8 seconds
- **Padding**: Audio shorter than 8 seconds is zero-padded at the beginning
- **Fixed Length**: All processed audio becomes exactly 128,000 samples (8 seconds @ 16kHz)

### ONNX Session Configuration

The `build_session()` function optimizes ONNX runtime performance:

| Setting | Value | Purpose |
|---------|-------|---------|
| `execution_mode` | `ORT_SEQUENTIAL` | Single-threaded execution |
| `inter_op_num_threads` | `1` | Limit thread usage |
| `graph_optimization_level` | `ORT_ENABLE_ALL` | Maximum optimization |

**Sources:** [inference.py:7-26](), [inference.py:42-72]()

## Integration Patterns

### Basic Integration Example

```python
import numpy as np
from inference import predict_endpoint

# Load your audio data (16kHz, mono)
audio_data = np.array(...)  # Your audio as numpy array

# Get prediction
result = predict_endpoint(audio_data)

if result["prediction"] == 1:
    print(f"Turn complete (confidence: {result['probability']:.3f})")
else:
    print(f"Turn incomplete (confidence: {1-result['probability']:.3f})")
```

### Real-time Processing Integration

For applications requiring real-time processing, the local integration can be combined with VAD systems:

```mermaid
graph LR
    subgraph "Real-time Integration Pattern"
        AUDIO_STREAM["Audio Stream<br/>Microphone/File"]
        VAD["Voice Activity Detection<br/>Silero VAD"]
        BUFFER["Audio Buffering<br/>Segment accumulation"]
        SMART_TURN["predict_endpoint()<br/>Turn detection"]
        APPLICATION["Application Logic<br/>Response triggering"]
    end
    
    AUDIO_STREAM --> VAD
    VAD --> BUFFER
    BUFFER --> SMART_TURN
    SMART_TURN --> APPLICATION
    APPLICATION -.-> BUFFER
```

### Session Management

For applications making frequent predictions, session reuse is important:

- The ONNX session is initialized once at module import
- `feature_extractor` is instantiated globally for reuse
- No cleanup required between predictions

**Sources:** [inference.py:14-16](), [README.md:86-91]()

## Performance Characteristics

### Initialization Overhead

- **First Run**: ~30 seconds for initial model download and ONNX session creation
- **Subsequent Runs**: ~12ms per inference on CPU
- **Memory Usage**: Approximately 50MB for loaded model and session

### Inference Performance

| Metric | Value | Notes |
|--------|-------|-------|
| Inference Time | ~12ms | CPU inference on modern hardware |
| Model Size | ~8MB | INT8 quantized ONNX model |
| Memory Footprint | ~50MB | Runtime memory usage |
| Supported Audio | Up to 8 seconds | Longer audio truncated |

**Sources:** [README.md:6-8](), [README.md:57-58]()

---

# Page: Pipecat Framework Integration

# Pipecat Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the integration of Smart Turn with the Pipecat framework, which provides two primary analyzer components for turn detection in voice AI agents. The Pipecat integration offers both local inference capabilities through `LocalSmartTurnAnalyzerV3` and cloud-based inference through `FalSmartTurnAnalyzer`. 

For direct Python integration without the Pipecat framework, see [Local Python Integration](#5.1). For details about the underlying Fal cloud service, see [Fal Cloud Service](#5.3).

## Integration Components

The Pipecat framework provides two main analyzer classes for Smart Turn integration:

| Component | Deployment | Requirements | Use Case |
|-----------|------------|--------------|----------|
| `LocalSmartTurnAnalyzerV3` | Local | ONNX model files, local compute | Low latency, on-premise deployment |
| `FalSmartTurnAnalyzer` | Cloud | Fal API key, internet connectivity | Managed inference, no local compute |

### LocalSmartTurnAnalyzerV3

The `LocalSmartTurnAnalyzerV3` component enables local inference within Pipecat applications. This analyzer loads the ONNX model locally and performs inference on the same machine running the voice agent.

**Key Features:**
- Direct integration with Pipecat's analyzer pipeline
- Local ONNX model execution
- No external API dependencies
- Consistent with Pipecat's local processing patterns

### FalSmartTurnAnalyzer  

The `FalSmartTurnAnalyzer` component provides cloud-based inference by connecting to the hosted Fal service. This approach offloads model execution to Fal's infrastructure while maintaining the same Pipecat analyzer interface.

**Key Features:**
- Cloud-based inference through Fal API
- No local model storage requirements
- Automatic scaling and availability
- Integrated with Pipecat Cloud offerings

## Integration Architecture

### Pipecat Analyzer Integration Flow

```mermaid
graph TB
    subgraph "Pipecat Voice Agent Pipeline"
        AUDIO_INPUT["Audio Input<br/>Microphone/Stream"]
        VAD_PROCESSOR["VAD Processor<br/>Silero VAD"]
        AUDIO_BUFFER["Audio Buffer<br/>Segment Management"]
    end
    
    subgraph "Smart Turn Analyzer Components"
        LOCAL_ANALYZER["LocalSmartTurnAnalyzerV3<br/>Local ONNX Inference"]
        CLOUD_ANALYZER["FalSmartTurnAnalyzer<br/>Fal API Client"]
    end
    
    subgraph "Inference Backends"
        ONNX_MODEL["smart-turn-v3.0.onnx<br/>Local Model File"]
        FAL_API["fal.run/fal-ai/smart-turn<br/>Hosted API Endpoint"]
    end
    
    subgraph "Pipecat Agent Logic"
        TURN_HANDLER["Turn Handler<br/>Response Logic"]
        RESPONSE_GEN["Response Generator<br/>LLM/TTS Pipeline"]
    end
    
    AUDIO_INPUT --> VAD_PROCESSOR
    VAD_PROCESSOR --> AUDIO_BUFFER
    AUDIO_BUFFER --> LOCAL_ANALYZER
    AUDIO_BUFFER --> CLOUD_ANALYZER
    
    LOCAL_ANALYZER --> ONNX_MODEL
    CLOUD_ANALYZER --> FAL_API
    
    LOCAL_ANALYZER --> TURN_HANDLER
    CLOUD_ANALYZER --> TURN_HANDLER
    TURN_HANDLER --> RESPONSE_GEN
    
    LOCAL_ANALYZER -.->|"prediction: bool<br/>probability: float"| TURN_HANDLER
    CLOUD_ANALYZER -.->|"prediction: bool<br/>probability: float"| TURN_HANDLER
```

Sources: [README.md:70-84]()

### Component Relationship Diagram

```mermaid
graph LR
    subgraph "Smart Turn Core"
        INFERENCE_PY["inference.py<br/>predict_endpoint()"]
        MODEL_PY["model.py<br/>SmartTurnV3Model"]
        ONNX_FILE["smart-turn-v3.0.onnx<br/>Quantized Model"]
    end
    
    subgraph "Pipecat Integration Layer"
        LOCAL_COMPONENT["LocalSmartTurnAnalyzerV3<br/>Pipecat Analyzer"]
        CLOUD_COMPONENT["FalSmartTurnAnalyzer<br/>Pipecat Analyzer"]
    end
    
    subgraph "External Services"
        FAL_SERVICE["Fal Cloud Service<br/>fal.run/fal-ai/smart-turn"]
        PIPECAT_CLOUD["Pipecat Cloud<br/>Managed Platform"]
    end
    
    subgraph "Voice Agent Applications"
        VOICE_AGENTS["Voice AI Agents<br/>Customer Applications"]
        REALTIME_APPS["Real-time Applications<br/>Conversational AI"]
    end
    
    INFERENCE_PY --> LOCAL_COMPONENT
    ONNX_FILE --> LOCAL_COMPONENT
    MODEL_PY --> LOCAL_COMPONENT
    
    FAL_SERVICE --> CLOUD_COMPONENT
    PIPECAT_CLOUD --> CLOUD_COMPONENT
    
    LOCAL_COMPONENT --> VOICE_AGENTS
    CLOUD_COMPONENT --> VOICE_AGENTS
    VOICE_AGENTS --> REALTIME_APPS
    
    LOCAL_COMPONENT -.->|"Available in v0.0.85+"| VOICE_AGENTS
    CLOUD_COMPONENT -.->|"No extra cost for<br/>Pipecat Cloud users"| PIPECAT_CLOUD
```

Sources: [README.md:70-84](), [README.md:86-91]()

## Deployment Considerations

### Local Deployment with LocalSmartTurnAnalyzerV3

The local analyzer component provides several advantages for production deployments:

**Performance Benefits:**
- Lower latency due to local inference
- No network dependency for model execution
- Consistent response times
- Better privacy controls

**Resource Requirements:**
- Local storage for ONNX model files
- CPU compute for inference (approximately 12ms per prediction)
- Memory for model loading and audio processing

**Integration Requirements:**
- Pipecat framework version 0.0.85 or later
- Access to Smart Turn model files from the repository
- Proper audio preprocessing pipeline configuration

### Cloud Deployment with FalSmartTurnAnalyzer

The cloud analyzer component offers managed inference capabilities:

**Operational Benefits:**
- No local model management
- Automatic scaling and availability
- Reduced local compute requirements
- Simplified deployment pipeline

**Dependencies:**
- Fal API key configuration
- Reliable internet connectivity
- Network latency considerations
- API rate limiting awareness

**Pipecat Cloud Integration:**
- Available at no additional cost for Pipecat Cloud users
- Integrated with Pipecat Cloud's managed infrastructure
- Automatic configuration and scaling

## Framework Integration Patterns

### Analyzer Pipeline Integration

Both Pipecat analyzer components follow the standard Pipecat analyzer interface pattern, enabling seamless integration into existing voice agent pipelines. The analyzers process audio segments produced by VAD components and provide turn detection predictions to downstream pipeline components.

### Configuration and Setup

The integration leverages Pipecat's configuration system for:
- Model path specification (for local deployment)
- API key management (for cloud deployment)
- Audio preprocessing parameters
- Prediction threshold configuration

### Error Handling and Fallbacks

The Pipecat integration includes standard error handling patterns:
- Network failure recovery for cloud deployment
- Model loading validation for local deployment
- Graceful degradation to VAD-only detection
- Logging and monitoring integration

Sources: [README.md:70-84](), [README.md:12-18](), [README.md:118-125]()

---

# Page: Fal Cloud Service

# Fal Cloud Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the Fal Cloud Service, which provides a hosted API endpoint for Smart Turn inference. This service allows users to perform turn detection without deploying the model locally, offering a cloud-based alternative for applications that require scalable inference capabilities.

For information about local deployment alternatives, see [Local Python Integration](#5.1). For details on how this service integrates with the Pipecat framework, see [Pipecat Framework Integration](#5.2).

## Service Overview

The Fal Cloud Service hosts the Smart Turn v3 model as a managed inference endpoint, eliminating the need for local model deployment and maintenance. The service runs the same ONNX-optimized model used in local deployments, ensuring consistent results while providing cloud-scale availability and performance.

The service is accessible through a REST API that accepts audio data and returns turn detection predictions. It supports the same audio formats and processing capabilities as the local inference engine, including 16kHz PCM audio input and up to 8 seconds of audio processing.

**Fal API Endpoint Architecture**

```mermaid
graph TB
    CLIENT["Client Application"]
    FAL_API["fal.run/fal-ai/smart-turn<br/>REST API Endpoint"]
    AUTH["Fal Authentication<br/>API Key Validation"]
    AUDIO_PROC["Audio Processing<br/>Format Validation & Preprocessing"]
    INFERENCE["ONNX Inference Engine<br/>smart-turn-v3.0.onnx"]
    RESPONSE["JSON Response<br/>prediction + probability"]
    
    CLIENT --> FAL_API
    FAL_API --> AUTH
    AUTH --> AUDIO_PROC
    AUDIO_PROC --> INFERENCE
    INFERENCE --> RESPONSE
    RESPONSE --> CLIENT
    
    CLIENT -.->|"Authorization: Key $FAL_KEY"| AUTH
    CLIENT -.->|"audio_url: string"| AUDIO_PROC
    RESPONSE -.->|"turn_detected: boolean<br/>confidence: float"| CLIENT
```

Sources: [README.md:94-105]()

## API Authentication and Usage

The Fal Cloud Service requires API key authentication through the Authorization header. Users must obtain a Fal API key and include it in all requests to the service endpoint.

### Authentication Method

```bash
Authorization: Key $FAL_KEY
```

The API key should be stored securely and passed as an environment variable or through secure configuration management. The service validates the key before processing any inference requests.

### Endpoint URL

The primary endpoint for Smart Turn inference is:
```
https://fal.run/fal-ai/smart-turn
```

This endpoint accepts POST requests with JSON payloads containing audio data for processing.

Sources: [README.md:100-105]()

## Request and Response Format

### Request Structure

The API accepts JSON requests with the following structure:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `audio_url` | string | Yes | URL pointing to the audio file for processing |

### Example Request

```bash
curl -X POST --url https://fal.run/fal-ai/smart-turn \
    --header "Authorization: Key $FAL_KEY" \
    --header "Content-Type: application/json" \
    --data '{ "audio_url": "https://fal.media/files/panda/5-QaAOC32rB_hqWaVdqEH.mpga" }'
```

### Audio Format Requirements

The service processes audio with the same specifications as local inference:
- **Sample Rate**: 16kHz PCM
- **Maximum Duration**: 8 seconds
- **Recommended Usage**: Full user turn audio (not short segments)
- **Format Support**: Various audio formats accessible via URL

Sources: [README.md:100-105](), [README.md:107-116]()

## Integration with Pipecat Framework

The Fal Cloud Service integrates seamlessly with the Pipecat framework through the `FalSmartTurnAnalyzer` component. This integration provides a cloud-based alternative to local inference while maintaining the same interface and functionality.

**Pipecat Integration Architecture**

```mermaid
graph TB
    PIPECAT["Pipecat Framework"]
    FAL_ANALYZER["FalSmartTurnAnalyzer<br/>Cloud Integration Component"]
    LOCAL_ANALYZER["LocalSmartTurnAnalyzerV3<br/>Local Alternative"]
    FAL_SERVICE["Fal Cloud Service<br/>fal.run/fal-ai/smart-turn"]
    LOCAL_INFERENCE["Local ONNX Inference<br/>smart-turn-v3.0.onnx"]
    
    PIPECAT --> FAL_ANALYZER
    PIPECAT --> LOCAL_ANALYZER
    FAL_ANALYZER --> FAL_SERVICE
    LOCAL_ANALYZER --> LOCAL_INFERENCE
    
    FAL_ANALYZER -.->|"Requires API Key"| FAL_SERVICE
    LOCAL_ANALYZER -.->|"No External Dependencies"| LOCAL_INFERENCE
```

### Pipecat Cloud Integration

For Pipecat Cloud users, the Fal Smart Turn service is provided at no additional cost, making it an attractive option for production deployments that require reliable, scalable inference without infrastructure management overhead.

The integration allows users to switch between local and cloud inference by simply changing the analyzer component in their Pipecat configuration, providing flexibility for different deployment scenarios.

Sources: [README.md:70-84]()

## Service Advantages and Use Cases

### Primary Advantages

| Advantage | Description |
|-----------|-------------|
| **No Local Deployment** | Eliminates need for model hosting and maintenance |
| **Scalability** | Automatically handles traffic scaling and load balancing |
| **Consistency** | Uses the same ONNX model as local deployments |
| **Maintenance-Free** | No model updates or infrastructure management required |

### Ideal Use Cases

1. **Prototyping and Development**: Rapid testing without local setup requirements
2. **Low-Volume Production**: Applications with moderate inference needs
3. **Multi-Region Deployment**: Leveraging Fal's global infrastructure
4. **Resource-Constrained Environments**: When local CPU/memory is limited

### Trade-offs

- **Network Dependency**: Requires stable internet connectivity
- **Latency**: Additional network round-trip compared to local inference
- **Data Privacy**: Audio data transmitted to external service
- **API Costs**: Usage-based pricing model (free tier available)

Sources: [README.md:78-84]()

## Service Architecture Integration

The Fal Cloud Service fits into the broader Smart Turn ecosystem as a deployment option that complements local inference capabilities. It uses the same underlying model artifacts and processing pipeline while providing cloud-scale infrastructure.

**Smart Turn Deployment Options**

```mermaid
graph TB
    MODEL_REGISTRY["HuggingFace Hub<br/>pipecat-ai/smart-turn-v3<br/>ONNX Model Storage"]
    
    subgraph "Local Deployment"
        LOCAL_PYTHON["Local Python Integration<br/>model.py + inference.py"]
        PIPECAT_LOCAL["Pipecat Local<br/>LocalSmartTurnAnalyzerV3"]
    end
    
    subgraph "Cloud Deployment"
        FAL_SERVICE["Fal Cloud Service<br/>fal.run/fal-ai/smart-turn"]
        PIPECAT_CLOUD["Pipecat Cloud<br/>FalSmartTurnAnalyzer"]
    end
    
    subgraph "Applications"
        VOICE_AGENTS["Voice AI Agents"]
        CUSTOM_APPS["Custom Applications"]
    end
    
    MODEL_REGISTRY --> LOCAL_PYTHON
    MODEL_REGISTRY --> PIPECAT_LOCAL
    MODEL_REGISTRY --> FAL_SERVICE
    
    LOCAL_PYTHON --> CUSTOM_APPS
    PIPECAT_LOCAL --> VOICE_AGENTS
    FAL_SERVICE --> PIPECAT_CLOUD
    PIPECAT_CLOUD --> VOICE_AGENTS
    
    LOCAL_PYTHON -.->|"Direct Model Access"| MODEL_REGISTRY
    FAL_SERVICE -.->|"Managed Model Hosting"| MODEL_REGISTRY
```

The service provides a bridge between the open-source model development and production deployment needs, offering enterprise-grade reliability while maintaining compatibility with the core Smart Turn inference engine.

Sources: [README.md:86-96](), [README.md:70-84]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets/scripts/raw_to_hf_dataset.py](datasets/scripts/raw_to_hf_dataset.py)
- [docs/data_generation_contribution_guide.md](docs/data_generation_contribution_guide.md)

</details>



This document provides an overview of the complete data management system for Smart Turn v3.1, covering dataset collection, processing, storage, and distribution. It describes the community-driven data contribution workflow, the processing pipeline that converts raw audio files into structured datasets, and the central registry system on HuggingFace Hub.

For detailed information about audio file formats and metadata requirements, see [Dataset Format and Structure](#6.1). For guidelines on contributing new training data, see [Contributing Data](#6.2). For technical documentation of the processing scripts, see [Dataset Processing Scripts](#6.3).

## Data Lifecycle Overview

The Smart Turn data management system implements a community-driven collection and processing pipeline that transforms raw audio contributions into versioned, validated datasets used for model training.

```mermaid
flowchart TD
    subgraph "Data Collection"
        TT["Turn Training Games<br/>turn-training.pipecat.ai"]
        Org["Organizational Contributors<br/>Liva AI, Midcentury, MundoAI"]
        Manual["Manual Submissions<br/>GitHub Issues"]
    end
    
    subgraph "Raw Data Storage"
        Raw["Raw Audio Files<br/>{language}/{label}/{uuid}.flac"]
    end
    
    subgraph "Processing"
        Script["raw_to_hf_dataset.py"]
        Validate["Validation<br/>- UUID format<br/>- Directory structure<br/>- Audio format"]
        Metadata["metadata.jsonl<br/>Generation"]
    end
    
    subgraph "Quality Control"
        Review["Manual Classification<br/>smart-turn-dataset.pipecat.ai"]
        Invalid["Invalid Sample<br/>Removal"]
    end
    
    subgraph "HuggingFace Registry"
        Train["smart-turn-data-v3.1-train"]
        Test["smart-turn-data-v3.1-test"]
    end
    
    subgraph "Training Pipeline"
        TrainPy["train.py"]
        Modal["train_modal.py"]
    end
    
    TT --> Raw
    Org --> Raw
    Manual --> Raw
    Raw --> Script
    Script --> Validate
    Validate --> Metadata
    Metadata --> Review
    Review --> Invalid
    Review --> Train
    Review --> Test
    Train --> TrainPy
    Train --> Modal
    Test --> TrainPy
    Test --> Modal
    
```

**Data Lifecycle: From Contribution to Training**

Sources: [README.md:153-170](), [docs/data_generation_contribution_guide.md]()

## Data Sources

Smart Turn v3.1 training data originates from multiple community-driven sources, ensuring linguistic and acoustic diversity across 23 languages.

| Source | Type | Description | Access Method |
|--------|------|-------------|---------------|
| Turn Training Games | Interactive Web App | Contributors play games that generate labeled audio samples | https://turn-training.pipecat.ai/ |
| Organizational Datasets | Bulk Contribution | Companies contribute professionally recorded datasets | Direct submission via GitHub |
| Manual Submissions | Individual Files | Contributors submit FLAC files following the format specification | GitHub Issues or shared storage |
| Manual Classification | Quality Control | Community members review and validate existing samples | https://smart-turn-dataset.pipecat.ai/ |

**Key Characteristics:**

- **Language Coverage**: All sources support the 23 languages listed in the model specification
- **License**: All contributions must grant rights for public redistribution under BSD 2-clause
- **Format Consistency**: All sources must produce FLAC audio following the requirements in [Dataset Format and Structure](#6.1)
- **Label Requirements**: Each sample must be classified as "complete" or "incomplete" with filler annotations

Sources: [README.md:169-193](), [docs/data_generation_contribution_guide.md:1-32]()

## Dataset Versions and Registry

HuggingFace Hub serves as the central registry for all Smart Turn datasets, providing versioned, immutable snapshots of training and test data.

```mermaid
graph TB
    subgraph "HuggingFace Organization"
        Org["pipecat-ai"]
    end
    
    subgraph "Dataset Repositories"
        TrainV3["smart-turn-data-v3.1-train<br/>Training Dataset"]
        TestV3["smart-turn-data-v3.1-test<br/>Test Dataset"]
    end
    
    subgraph "Dataset Structure"
        AudioFolder["audio/<br/>FLAC files"]
        MetadataFile["metadata.jsonl<br/>Labels & Metadata"]
    end
    
    subgraph "Access Patterns"
        Download["datasets.load_dataset<br/>Python API"]
        LocalCache["/data/datasets/<br/>Local Cache"]
    end
    
    Org --> TrainV3
    Org --> TestV3
    TrainV3 --> AudioFolder
    TrainV3 --> MetadataFile
    TestV3 --> AudioFolder
    TestV3 --> MetadataFile
    TrainV3 --> Download
    TestV3 --> Download
    Download --> LocalCache
```

**Dataset Registry Structure**

**Current Datasets:**

- **`pipecat-ai/smart-turn-data-v3.1-train`**: Primary training dataset containing the majority of labeled samples
- **`pipecat-ai/smart-turn-data-v3.1-test`**: Held-out test dataset for model evaluation

Both datasets are publicly accessible and follow the audiofolder format compatible with HuggingFace's `datasets` library.

**Version Naming Convention:**

Datasets follow the pattern `smart-turn-data-v{major}.{minor}-{split}` where:
- `v3.1` indicates the model version the dataset was prepared for
- `train` or `test` indicates the dataset split

Sources: [README.md:144-158](), [train.py]()

## Data Format Requirements

All audio files in the Smart Turn dataset must adhere to strict format requirements to ensure consistency during training and inference.

### Audio Specifications

| Property | Requirement | Notes |
|----------|-------------|-------|
| **Format** | FLAC (preferred) | Lossy formats (MP3, Opus) should be avoided |
| **Channels** | Mono | Single channel audio only |
| **Bit Depth** | 16 bits | Standard for training |
| **Sample Rate** | 16 kHz or higher | Model operates at 16 kHz; higher rates are acceptable |
| **Duration** | ≤ 16 seconds | Maximum length per sample |
| **Content** | Single turn, single speaker | No overlapping speech or multiple speakers |

### File Naming and Organization

Raw audio files must be organized in a hierarchical directory structure that encodes metadata:

```
{input_dir}/
├── {language}/
│   ├── complete-midfiller/
│   │   ├── {uuid}.flac
│   │   └── {uuid}.flac
│   ├── incomplete-endfiller/
│   │   ├── {uuid}.flac
│   │   └── {uuid}.flac
│   ├── complete-nofiller/
│   └── incomplete-midfiller-endfiller/
└── {language}/
    └── ...
```

- **Language Directory**: ISO 639 language code (e.g., `eng`, `spa`, `jpn`)
- **Label Directory**: Format `{complete|incomplete}-{filler_type}`
  - Filler types: `nofiller`, `midfiller`, `endfiller`, `midfiller-endfiller`
- **Filename**: Valid UUID v4 format (e.g., `b3799254-8d6c-11f0-a90e-e7e92780240b.flac`)

For complete specifications, see [Dataset Format and Structure](#6.1).

Sources: [docs/data_generation_contribution_guide.md:5-23](), [datasets/scripts/raw_to_hf_dataset.py:5-31]()

## Processing Pipeline

The processing pipeline transforms raw audio files from various contributors into standardized HuggingFace datasets ready for training.

```mermaid
flowchart LR
    subgraph "Input"
        RawDir["Raw Directory<br/>{lang}/{label}/{uuid}.flac"]
    end
    
    subgraph "raw_to_hf_dataset.py"
        Parse["parse_directory_suffix<br/>Extract labels"]
        ValidateUUID["is_valid_uuid<br/>Validate filenames"]
        Copy["Copy & Rename<br/>{lang}_{label}_{uuid}.flac"]
        GenMeta["Generate metadata.jsonl<br/>language, endpoint_bool<br/>midfiller, endfiller, id"]
    end
    
    subgraph "Temporary Structure"
        TmpAudio["tmp/{base_name}/audio/<br/>Renamed FLAC files"]
        TmpMeta["tmp/{base_name}/<br/>metadata.jsonl"]
    end
    
    subgraph "HuggingFace Processing"
        LoadDS["load_dataset<br/>audiofolder"]
        SaveDS["save_to_disk<br/>Arrow format"]
    end
    
    subgraph "Output"
        FinalDS["datasets/{base_name}/<br/>HuggingFace Dataset"]
    end
    
    RawDir --> Parse
    Parse --> ValidateUUID
    ValidateUUID --> Copy
    Copy --> TmpAudio
    Parse --> GenMeta
    GenMeta --> TmpMeta
    TmpAudio --> LoadDS
    TmpMeta --> LoadDS
    LoadDS --> SaveDS
    SaveDS --> FinalDS
```

**Processing Pipeline: Raw Audio to HuggingFace Dataset**

### Pipeline Stages

**1. Directory Parsing**

The script [datasets/scripts/raw_to_hf_dataset.py:43-76]() parses directory names to extract labels:
- `parse_directory_suffix()` validates directory names follow `{complete|incomplete}-{filler_type}` format
- Extracts three boolean flags: `endpoint_bool`, `midfiller`, `endfiller`
- Raises `ValueError` for invalid directory structures

**2. File Validation**

Each audio file undergoes validation [datasets/scripts/raw_to_hf_dataset.py:79-86]():
- `is_valid_uuid()` ensures filenames are valid UUID v4 format
- Rejects files with non-UUID names to maintain consistency
- Prevents accidental inclusion of metadata or documentation files

**3. File Copying and Renaming**

Audio files are copied and renamed [datasets/scripts/raw_to_hf_dataset.py:103-113]():
- New filename format: `{language}_{directory_name}_{uuid}.flac`
- Example: `eng_incomplete-endfiller_b3799254-8d6c-11f0-a90e-e7e92780240b.flac`
- Preserves original UUID for traceability

**4. Metadata Generation**

For each audio file, a metadata entry is created [datasets/scripts/raw_to_hf_dataset.py:115-124]():

```json
{
  "file_name": "audio/{language}_{label}_{uuid}.flac",
  "id": "{uuid}",
  "language": "{language}",
  "endpoint_bool": true,
  "midfiller": false,
  "endfiller": true
}
```

**5. Dataset Creation**

The script uses HuggingFace's `audiofolder` loader [datasets/scripts/raw_to_hf_dataset.py:192-198]():
- Reads `metadata.jsonl` and `audio/` directory
- Creates a Dataset object with automatic audio loading
- Saves to disk in Arrow format for efficient access

### Usage

```bash
python datasets/scripts/raw_to_hf_dataset.py <base_name> <input_dir> <output_dir> <tmp_dir>
```

**Arguments:**
- `base_name`: Name for the output dataset
- `input_dir`: Directory containing raw audio files in the expected structure
- `output_dir`: Final destination for the processed dataset
- `tmp_dir`: Temporary directory for intermediate files (deleted after processing)

For detailed script documentation, see [Dataset Processing Scripts](#6.3).

Sources: [datasets/scripts/raw_to_hf_dataset.py:1-205]()

## Quality Control and Validation

Smart Turn implements multiple validation layers to ensure dataset quality and consistency.

### Automated Validation

Performed during the processing pipeline:

| Validation | Location | Failure Mode |
|------------|----------|--------------|
| UUID Format | [datasets/scripts/raw_to_hf_dataset.py:79-86]() | Script exits with `ValueError` |
| Directory Structure | [datasets/scripts/raw_to_hf_dataset.py:43-76]() | Script exits with `ValueError` |
| File Extension | [datasets/scripts/raw_to_hf_dataset.py:103]() | Only `.flac` files processed |

### Manual Classification

The project provides a web interface for human review of training samples:

- **URL**: https://smart-turn-dataset.pipecat.ai/
- **Purpose**: Manual classification and invalid sample removal
- **Process**: Reviewers listen to samples and verify correct labeling
- **Outcome**: Invalid samples are removed before dataset publication

This manual review step is critical for identifying:
- Mislabeled samples (complete labeled as incomplete or vice versa)
- Audio quality issues (excessive noise, clipping, artifacts)
- Content violations (PII, background speech, incorrect language)
- Prosody mismatches (grammatically complete but prosody suggests continuation)

Sources: [README.md:162-167](), [docs/data_generation_contribution_guide.md:46-82]()

## Dataset Distribution Workflow

```mermaid
flowchart TD
    subgraph "Local Processing"
        Script["raw_to_hf_dataset.py<br/>Create Dataset"]
        Review["Manual Review<br/>Quality Control"]
    end
    
    subgraph "HuggingFace Hub Upload"
        UploadScript["upload-to-hub.py<br/>(referenced in docs)"]
        HFAuth["HuggingFace Authentication"]
    end
    
    subgraph "HuggingFace Registry"
        Repo["pipecat-ai/smart-turn-data-v3.1-*"]
    end
    
    subgraph "Downstream Consumers"
        TrainLocal["Local Training<br/>train.py"]
        TrainModal["Cloud Training<br/>train_modal.py"]
        Research["Research & Experimentation"]
    end
    
    Script --> Review
    Review --> UploadScript
    UploadScript --> HFAuth
    HFAuth --> Repo
    Repo --> TrainLocal
    Repo --> TrainModal
    Repo --> Research
```

**Dataset Distribution: From Processing to Consumption**

Once datasets are processed and validated, they are uploaded to HuggingFace Hub where they become publicly accessible. Training scripts automatically download these datasets on first use and cache them locally for subsequent runs.

Sources: [README.md:144-158](), [train.py]()

## Storage Requirements and Caching

### Local Storage

When using datasets locally or in training scripts:

- **Cache Location**: Determined by HuggingFace `datasets` library (typically `~/.cache/huggingface/datasets/`)
- **Size Considerations**: Full v3.1 train+test datasets require several GB of disk space
- **Automatic Management**: The `datasets` library handles caching and versioning

### Modal Cloud Storage

For cloud training on Modal [train_modal.py]():

- **Volume Name**: `endpointing`
- **Mount Point**: `/data`
- **Persistent Caching**: Datasets persist across training runs to avoid repeated downloads
- **Cache Path**: `/data/datasets/` for HuggingFace cache

This persistent volume strategy significantly reduces training startup time by eliminating redundant dataset downloads.

Sources: [train_modal.py]()

## Data Balance and Distribution

Smart Turn datasets maintain specific balance requirements to prevent model bias:

### Label Distribution

- **Complete vs Incomplete**: 50:50 split enforced during collection
- **Rationale**: Prevents model from learning dataset statistics rather than audio features
- **Validation**: Should be verified during quality control review

### Language Distribution

The v3.1 datasets include samples across 23 languages, though distribution may not be uniform. Training scripts support weighted sampling to balance language representation during training.

### Filler Types

Samples are distributed across multiple filler categories:
- `nofiller`: Samples with no filler words
- `midfiller`: Samples with fillers in the middle but not at the end
- `endfiller`: Samples with fillers at the end
- `midfiller-endfiller`: Samples with fillers in both positions

This categorization enables fine-grained analysis of model performance on different speech patterns.

Sources: [docs/data_generation_contribution_guide.md:46-53](), [datasets/scripts/raw_to_hf_dataset.py:43-76]()

## Integration with Training Pipeline

The data management system integrates seamlessly with the training infrastructure described in [Training Pipeline](#3):

1. **Dataset Loading**: [train.py]() uses `datasets.load_dataset()` to load datasets from HuggingFace Hub
2. **Preprocessing**: Audio is automatically loaded and resampled to 16 kHz during training
3. **Batching**: Datasets support efficient batching through the HuggingFace `DataLoader` interface
4. **Splits**: Separate train and test datasets enable proper evaluation without data leakage

The versioned dataset approach (v3.1-train, v3.1-test) ensures reproducibility across training runs and enables comparison of different model architectures on identical data.

Sources: [README.md:140-151]()

---

# Page: Dataset Format and Structure

# Dataset Format and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/scripts/raw_to_hf_dataset.py](datasets/scripts/raw_to_hf_dataset.py)
- [docs/data_generation_contribution_guide.md](docs/data_generation_contribution_guide.md)

</details>



This document specifies the technical format and structure requirements for Smart Turn training and evaluation datasets. It covers audio file specifications, directory organization, naming conventions, and metadata schema. For guidance on creating and submitting new datasets, see [Contributing Data](#6.2). For documentation on the processing scripts that convert raw data into HuggingFace datasets, see [Dataset Processing Scripts](#6.3).

## Audio File Specifications

Smart Turn datasets consist of labeled audio samples stored as individual files. Each file represents a single conversational turn from one speaker.

### Format Requirements

| Property | Required Value | Notes |
|----------|----------------|-------|
| Container Format | FLAC | Lossless compression. Lossy formats (MP3, Opus) should be avoided |
| Channels | Mono (1 channel) | Stereo audio is not supported |
| Bit Depth | 16 bits | Standard PCM resolution |
| Sample Rate | ≥16 kHz | Model operates at 16kHz; higher rates are acceptable and will be resampled |
| Duration | ≤16 seconds | Maximum length per sample |

**Sources:** [docs/data_generation_contribution_guide.md:5-23]()

### Audio Content Requirements

Each audio file must contain:
- **Single turn**: One complete or incomplete conversational turn
- **Single speaker**: Only one person speaking (no overlapping speech)
- **Minimal background noise**: Clean recordings preferred
- **Natural prosody**: Intonation and pacing that reflects whether the turn is complete or incomplete
- **200ms trailing silence**: Approximately 200ms of silence after speech ends (aligns with VAD threshold)

**Sources:** [docs/data_generation_contribution_guide.md:32-83]()

## Directory Structure and Organization

### Raw Input Structure

Before processing, datasets follow a hierarchical directory structure that encodes label information:

```
{input_dir}/
├── {language_code}/
│   ├── complete-{filler_type}/
│   │   ├── {uuid1}.flac
│   │   └── {uuid2}.flac
│   └── incomplete-{filler_type}/
│       ├── {uuid3}.flac
│       └── {uuid4}.flac
└── {language_code}/
    └── complete-{filler_type}/
        └── {uuid5}.flac
```

#### Directory Naming Convention

**Language directories** use language codes (e.g., `eng`, `spa`, `fra`, `jpn`). There is no strict requirement for the language code format, but consistency within a dataset is expected.

**Label directories** follow the pattern: `{endpoint}-{filler_type}`, where:
- `{endpoint}` is either `complete` or `incomplete`
- `{filler_type}` is one of: `nofiller`, `midfiller`, `endfiller`, or `midfiller-endfiller`

Valid directory names include:
- `complete-nofiller`
- `complete-midfiller`
- `complete-endfiller`
- `complete-midfiller-endfiller`
- `incomplete-nofiller`
- `incomplete-midfiller`
- `incomplete-endfiller`
- `incomplete-midfiller-endfiller`

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:5-21](), [datasets/scripts/raw_to_hf_dataset.py:43-76]()

### File Naming Convention

Audio files must be named using valid UUIDs:
- Format: `{uuid}.flac` (e.g., `b3799254-8d6c-11f0-a90e-e7e92780240b.flac`)
- The UUID serves as a unique identifier for each sample
- Non-UUID filenames will cause processing to fail

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:79-107](), [docs/data_generation_contribution_guide.md:11]()

#### Directory Structure Diagram

```mermaid
graph TB
    Root["input_dir/"]
    
    Lang1["eng/"]
    Lang2["spa/"]
    Lang3["other_language/"]
    
    Root --> Lang1
    Root --> Lang2
    Root --> Lang3
    
    CompNF1["complete-nofiller/"]
    CompMF1["complete-midfiller/"]
    IncEF1["incomplete-endfiller/"]
    
    Lang1 --> CompNF1
    Lang1 --> CompMF1
    Lang1 --> IncEF1
    
    File1["a1b2c3d4-....flac<br/>(UUID.flac)"]
    File2["e5f6g7h8-....flac"]
    File3["i9j0k1l2-....flac"]
    
    CompNF1 --> File1
    CompMF1 --> File2
    IncEF1 --> File3
    
    CompMFE2["complete-midfiller-endfiller/"]
    IncNF2["incomplete-nofiller/"]
    
    Lang2 --> CompMFE2
    Lang2 --> IncNF2
    
    File4["m3n4o5p6-....flac"]
    File5["q7r8s9t0-....flac"]
    
    CompMFE2 --> File4
    IncNF2 --> File5
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:5-21](), [docs/data_generation_contribution_guide.md:11]()

## Label Taxonomy and Metadata Schema

### Label Categories

Each audio sample is characterized by three binary metadata dimensions that are encoded in the directory structure:

#### 1. Endpoint Classification (`endpoint_bool`)

| Value | Label | Description |
|-------|-------|-------------|
| `True` | `complete` | Speaker has finished their thought; listener can respond immediately |
| `False` | `incomplete` | Speaker is likely to continue talking |

**Examples of complete turns:**
- "How tall is the Eiffel Tower?"
- "Yes."
- "My PIN code is five, three, two, seven."

**Examples of incomplete turns:**
- "How tall is the, um..."
- "Yes, but..."
- "My PIN code is five, *threeee*..." (prosodic elongation)

**Sources:** [docs/data_generation_contribution_guide.md:46-83]()

#### 2. Mid-Turn Filler (`midfiller`)

| Value | Description |
|-------|-------------|
| `True` | Sample contains filler words in the middle of the turn (e.g., "um", "er", "well") |
| `False` | No mid-turn fillers present |

#### 3. End-Turn Filler (`endfiller`)

| Value | Description |
|-------|-------------|
| `True` | Sample ends with a filler/connective word (e.g., "and", "but", "because") or prosodic incompleteness |
| `False` | No end-turn filler or prosodic incompleteness |

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-76]()

### Metadata Parsing Logic

The `parse_directory_suffix()` function extracts labels from directory names:

```mermaid
graph LR
    DirName["Directory Name<br/>e.g., 'complete-midfiller-endfiller'"]
    
    ParsePrefix["Check Prefix<br/>complete- or incomplete-?"]
    ParseSuffix["Parse Suffix<br/>nofiller | midfiller |<br/>endfiller | midfiller-endfiller"]
    
    EndpointBool["endpoint_bool<br/>(True/False)"]
    MidFiller["midfiller<br/>(True/False)"]
    EndFiller["endfiller<br/>(True/False)"]
    
    DirName --> ParsePrefix
    ParsePrefix --> ParseSuffix
    
    ParsePrefix --> EndpointBool
    ParseSuffix --> MidFiller
    ParseSuffix --> EndFiller
    
    Output["Tuple:<br/>(endpoint_bool, midfiller, endfiller)"]
    
    EndpointBool --> Output
    MidFiller --> Output
    EndFiller --> Output
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-76]()

### Label Mapping Table

| Directory Suffix | `endpoint_bool` | `midfiller` | `endfiller` |
|------------------|-----------------|-------------|-------------|
| `complete-nofiller` | `True` | `False` | `False` |
| `complete-midfiller` | `True` | `True` | `False` |
| `complete-endfiller` | `True` | `False` | `True` |
| `complete-midfiller-endfiller` | `True` | `True` | `True` |
| `incomplete-nofiller` | `False` | `False` | `False` |
| `incomplete-midfiller` | `False` | `True` | `False` |
| `incomplete-endfiller` | `False` | `False` | `True` |
| `incomplete-midfiller-endfiller` | `False` | `True` | `True` |

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-76]()

## HuggingFace Dataset Format

After processing with `raw_to_hf_dataset.py`, datasets are converted to HuggingFace's `audiofolder` format.

### Processed Directory Structure

```
{output_dir}/{dataset_name}/
├── audio/
│   ├── {language}_{label_dir}_{uuid1}.flac
│   ├── {language}_{label_dir}_{uuid2}.flac
│   └── ...
└── metadata.jsonl
```

#### Filename Transformation

Raw files are renamed during processing to include context:
- **Input:** `b3799254-8d6c-11f0-a90e-e7e92780240b.flac` in `eng/incomplete-endfiller/`
- **Output:** `eng_incomplete-endfiller_b3799254-8d6c-11f0-a90e-e7e92780240b.flac`

This encoding ensures uniqueness and preserves label information in the filename.

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:108-113]()

### Metadata Schema

The `metadata.jsonl` file contains one JSON object per line, with the following schema:

```json
{
  "file_name": "audio/{language}_{label_dir}_{uuid}.flac",
  "id": "{uuid}",
  "language": "{language_code}",
  "endpoint_bool": true,
  "midfiller": false,
  "endfiller": true
}
```

#### Field Specifications

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `file_name` | string | Relative path to audio file from dataset root | `"audio/eng_complete-endfiller_a1b2c3d4.flac"` |
| `id` | string | UUID identifier for the sample | `"a1b2c3d4-e5f6-7890-abcd-ef1234567890"` |
| `language` | string | Language code from directory structure | `"eng"`, `"spa"`, `"jpn"` |
| `endpoint_bool` | boolean | Whether turn is complete (true) or incomplete (false) | `true` |
| `midfiller` | boolean | Whether turn contains mid-turn filler words | `false` |
| `endfiller` | boolean | Whether turn ends with filler/connective or prosodic incompleteness | `true` |

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:116-124]()

### Dataset Processing Pipeline

```mermaid
graph TB
    RawDir["Raw Directory Structure<br/>{lang}/{label}/{uuid}.flac"]
    
    ValidateUUID["is_valid_uuid()<br/>Check filename is UUID"]
    ParseDir["parse_directory_suffix()<br/>Extract endpoint_bool, midfiller, endfiller"]
    
    CopyAudio["Copy & Rename<br/>audio/{lang}_{label}_{uuid}.flac"]
    WriteMetadata["Append to metadata.jsonl<br/>{file_name, id, language, labels}"]
    
    TmpDir["Temporary Directory<br/>tmp_dir/{dataset_name}/"]
    AudioDir["audio/"]
    MetadataFile["metadata.jsonl"]
    
    LoadDataset["load_dataset('audiofolder')<br/>HuggingFace Datasets API"]
    SaveDataset["dataset.save_to_disk()<br/>Final output directory"]
    
    RawDir --> ValidateUUID
    RawDir --> ParseDir
    
    ValidateUUID --> CopyAudio
    ParseDir --> WriteMetadata
    CopyAudio --> TmpDir
    WriteMetadata --> TmpDir
    
    TmpDir --> AudioDir
    TmpDir --> MetadataFile
    
    AudioDir --> LoadDataset
    MetadataFile --> LoadDataset
    
    LoadDataset --> SaveDataset
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:89-202]()

### Example Metadata Entries

```jsonl
{"file_name": "audio/eng_complete-nofiller_a1b2c3d4-e5f6-7890-abcd-ef1234567890.flac", "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890", "language": "eng", "endpoint_bool": true, "midfiller": false, "endfiller": false}
{"file_name": "audio/eng_incomplete-midfiller_b2c3d4e5-f6g7-8901-bcde-f01234567891.flac", "id": "b2c3d4e5-f6g7-8901-bcde-f01234567891", "language": "eng", "endpoint_bool": false, "midfiller": true, "endfiller": false}
{"file_name": "audio/spa_complete-endfiller_c3d4e5f6-g7h8-9012-cdef-012345678902.flac", "id": "c3d4e5f6-g7h8-9012-cdef-012345678902", "language": "spa", "endpoint_bool": true, "midfiller": false, "endfiller": true}
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:116-124]()

## Dataset Balance Requirements

To ensure unbiased training, datasets should maintain a **50:50 split** between complete and incomplete samples. This balance is critical for the model to learn effective turn detection without bias toward either category.

The label taxonomy (midfiller/endfiller) provides additional granularity for analysis and subset selection, but the primary training objective focuses on the `endpoint_bool` classification.

**Sources:** [docs/data_generation_contribution_guide.md:46-53]()

## Validation Rules

The `raw_to_hf_dataset.py` script enforces the following validation rules during processing:

1. **UUID Format:** All filenames must be valid UUIDs ([raw_to_hf_dataset.py:79-86](), [raw_to_hf_dataset.py:105-106]())
2. **Directory Naming:** Label directories must match the pattern `{complete|incomplete}-{filler_type}` ([raw_to_hf_dataset.py:59-70]())
3. **Filler Type:** Suffix must be one of: `nofiller`, `midfiller`, `endfiller`, `midfiller-endfiller` ([raw_to_hf_dataset.py:69-70]())
4. **File Extension:** Only `.flac` files are processed ([raw_to_hf_dataset.py:103]())

Validation failures result in script termination with descriptive error messages.

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-106]()

---

# Page: Contributing Data

# Dataset Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/scripts/raw_to_hf_dataset.py](datasets/scripts/raw_to_hf_dataset.py)
- [docs/data_generation_contribution_guide.md](docs/data_generation_contribution_guide.md)

</details>



This document describes the community-driven processes for contributing training data to the Smart Turn Detection system. The Smart Turn project relies on community contributions to improve model performance across diverse speakers, languages, and conversational scenarios. For technical details about dataset processing, see [Dataset Processing](#6.3).

## 1. Community Contribution Overview

Smart Turn uses a multi-faceted approach to gather high-quality training data from the community. Contributors can participate through interactive games, manual classification of existing data, or direct submission of audio samples.

### Community Contribution Methods

| Method | Description | Skill Level | Time Commitment |
|--------|-------------|-------------|-----------------|
| Turn Training Games | Interactive web games that generate training data | Beginner | 5-15 minutes |
| Classification Tool | Manual review and labeling of existing samples | Beginner | Variable |
| Direct Submission | Submit your own audio datasets | Intermediate | Variable |

### Community Contribution Workflow

```mermaid
flowchart TD
    subgraph "Community Contribution Methods"
        GAMES["turn-training.pipecat.ai<br/>Interactive Training Games"]
        CLASSIFY["smart-turn-dataset.pipecat.ai<br/>Classification Tool"]
        DIRECT["GitHub Issues<br/>Direct Submission"]
    end
    
    subgraph "Data Processing Pipeline"
        RAW["Raw Audio Data<br/>FLAC format"]
        PROCESS["raw_to_hf_dataset.py<br/>Dataset Processing"]
        HF["HuggingFace Datasets<br/>pipecat-ai/smart-turn-data-v3"]
    end
    
    subgraph "Training Integration"
        TRAIN["train.py<br/>Model Training"]
        MODEL["Smart Turn v3 Model<br/>Updated weights"]
    end
    
    GAMES --> RAW
    CLASSIFY --> RAW
    DIRECT --> RAW
    
    RAW --> PROCESS
    PROCESS --> HF
    HF --> TRAIN
    TRAIN --> MODEL
    
    style GAMES fill:#e8f5e8
    style CLASSIFY fill:#e8f5e8
    style DIRECT fill:#e8f5e8
```

Sources: [README.md:10-10](), [README.md:167-174](), [docs/data_generation_contribution_guide.md:86-89]()

## 2. Turn Training Games

The turn training games at `turn-training.pipecat.ai` provide an interactive way for community members to generate training data. These games are designed to be engaging while capturing natural conversational patterns.

### Game Mechanics

The training games present scenarios where users speak into their microphone, creating natural examples of both complete and incomplete conversational turns. The games are designed to elicit specific speech patterns that improve model training.

#### Turn Training Game Flow

```mermaid
flowchart TD
    START["User visits<br/>turn-training.pipecat.ai"] --> SETUP["Microphone Setup<br/>Permission & Testing"]
    SETUP --> SCENARIO["Game Scenario<br/>Conversation prompt"]
    SCENARIO --> RECORD["Audio Recording<br/>User speaks response"]
    RECORD --> CLASSIFY["Turn Classification<br/>Complete vs Incomplete"]
    CLASSIFY --> SUBMIT["Data Submission<br/>Audio + metadata"]
    SUBMIT --> NEXT{"Continue Playing?"}
    NEXT -->|"Yes"| SCENARIO
    NEXT -->|"No"| END["Session Complete"]
    
    subgraph "Generated Data"
        AUDIO["FLAC Audio Files<br/>16kHz mono"]
        META["Metadata Labels<br/>complete/incomplete"]
    end
    
    SUBMIT --> AUDIO
    SUBMIT --> META
```

### Training Game Benefits

| Benefit | Description |
|---------|-------------|
| Natural Speech | Captures conversational patterns in realistic contexts |
| Diverse Speakers | Attracts contributors with different voices and accents |
| Balanced Data | Games designed to generate equal complete/incomplete samples |
| Quality Control | Built-in validation and quality checks |

Sources: [README.md:10-10](), [README.md:173-174]()

## 3. Classification Tool

The classification tool at `smart-turn-dataset.pipecat.ai` allows community members to manually review and improve the quality of existing training data by listening to audio samples and correcting or confirming their labels.

### Classification Workflow

```mermaid
flowchart TD
    START["User visits<br/>smart-turn-dataset.pipecat.ai"] --> LOGIN["Authentication<br/>User account setup"]
    LOGIN --> QUEUE["Sample Queue<br/>Audio awaiting review"]
    QUEUE --> PLAY["Audio Playback<br/>Listen to sample"]
    PLAY --> REVIEW["Sample Review<br/>Evaluate classification"]
    REVIEW --> DECIDE{"Label Correct?"}
    DECIDE -->|"Correct"| CONFIRM["Confirm Label<br/>Mark as verified"]
    DECIDE -->|"Incorrect"| RELABEL["Update Label<br/>Fix classification"]
    DECIDE -->|"Invalid"| REJECT["Mark Invalid<br/>Remove from dataset"]
    
    CONFIRM --> NEXT["Next Sample"]
    RELABEL --> NEXT
    REJECT --> NEXT
    NEXT --> QUEUE
    
    subgraph "Quality Improvements"
        VERIFIED["Verified Samples<br/>High confidence labels"]
        CORRECTED["Corrected Labels<br/>Fixed classifications"]
        CLEANED["Cleaned Dataset<br/>Invalid samples removed"]
    end
    
    CONFIRM --> VERIFIED
    RELABEL --> CORRECTED
    REJECT --> CLEANED
```

### Classification Guidelines

The classification tool uses the same criteria as direct submissions for determining complete vs incomplete turns:

#### Complete Turn Indicators
- Finished thought that represents a complete response
- Natural conclusion where a response would be expected
- Grammatically complete with appropriate prosody

#### Incomplete Turn Indicators  
- Filler words (`um`, `er`, `well`)
- Connective words (`and`, `but`, `because`)
- Prosody suggesting the speaker will continue
- Drawn out syllables or hanging intonation

Sources: [README.md:10-10](), [README.md:167-170](), [docs/data_generation_contribution_guide.md:55-82]()

## 3. Converting Raw Audio to a Hugging Face Dataset

The repository provides tools to convert your raw audio files into the required Hugging Face dataset format.

### Directory Organization

Before conversion, organize your audio files as follows:

```
raw_data/
├── complete/
│   ├── sample1.flac
│   ├── sample2.flac
│   └── ...
└── incomplete/
    ├── sample3.flac
    ├── sample4.flac
    └── ...
```

### Conversion Process

The `raw_to_hf_dataset.py` script handles the conversion process, which:
1. Copies audio files to a new directory structure
2. Generates unique identifiers for each file
3. Creates metadata with appropriate labels
4. Builds a Hugging Face dataset

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["create_audio_dataset()"]
    
    subgraph "raw_to_hf_dataset.py Workflow"
        B --> C["Copy Files with New UUIDs"]
        C --> D["Generate metadata.jsonl"]
        D --> E["Create Hugging Face Dataset"]
        E --> F["Save Dataset to Disk"]
    end
    
    subgraph "Generated Structure"
        G["dataset_dir/"]
        G --> H["audio/"]
        G --> I["metadata.jsonl"]
        H --> J["complete_uuid1.flac"]
        H --> K["incomplete_uuid2.flac"]
    end
    
    F --> G
```

To run the conversion script:

1. Edit the script to set your directory paths:
```python
COMPLETE_DIR = "path/to/your/complete/files"
INCOMPLETE_DIR = "path/to/your/incomplete/files"
TMP_OUTPUT_DIR = "path/to/temporary/output"
DATASET_SAVE_PATH = "path/to/final/dataset"
```

2. Run the script:
```bash
python datasets/scripts/raw_to_hf_dataset.py
```

Sources: [datasets/scripts/raw_to_hf_dataset.py:9-71](), [docs/data_generation_contribution_guide.md:17-37]()

## 4. Uploading Your Dataset to the Hugging Face Hub

After creating your dataset, you can upload it to the Hugging Face Hub using the provided `upload-to-hub.py` script.

### Dataset Structure Verification

Before uploading, ensure your dataset has the following structure:

```
your-dataset-name/
├── dataset_dict.json
└── train/
    ├── data-00000-of-00001.arrow
    ├── dataset_info.json
    └── state.json
```

### Using the Upload Script

The `upload-to-hub.py` script provides a streamlined way to upload your dataset:

```mermaid
flowchart TD
    A["Local Dataset"] --> B["upload-to-hub.py"]
    
    subgraph "Upload Process"
        B --> C["Load Dataset"]
        C --> D["Print Dataset Info"]
        D --> E{"Upload Requested?"}
        E -->|"Yes"| F["Authenticate with Hub"]
        F --> G["Push Dataset to Hub"]
        E -->|"No"| H["End Process"]
    end
    
    G --> I["Dataset Available on Hub"]
```

To upload your dataset:

```bash
python datasets/scripts/upload-to-hub.py /path/to/your/dataset --upload --hub-id YOUR-DATASET-NAME --token YOUR-HUGGINGFACE-API-TOKEN
```

Command-line options:
- `--upload` or `-u`: Enable the upload functionality
- `--hub-id`: Custom name for the dataset on Hugging Face Hub (optional)
- `--token`: Your Hugging Face API token (if not already logged in)
- `--private`: Make the dataset private on the Hub

Sources: [datasets/scripts/upload-to-hub.py:58-98](), [docs/data_generation_contribution_guide.md:38-64]()

## 5. Making Your Dataset Publicly Available

If you wish to contribute your dataset to the public Smart Turn Detection project:

1. Upload your dataset to your personal Hugging Face account
2. Share the dataset link with the project maintainers
3. The maintainers will help make it available under the pipecat-ai organization

Public contributions are encouraged to improve the overall performance of the turn detection system.

## 6. Best Practices for Dataset Contribution

For the highest-quality dataset contributions:

1. **Audio Quality**
   - Record in quiet environments with minimal background noise
   - Use a good quality microphone
   - Maintain consistent volume levels

2. **Sample Diversity**
   - Include a variety of speakers (different ages, genders, accents)
   - Cover different sentence structures and lengths
   - Balance the number of complete and incomplete samples

3. **Documentation**
   - Note any specific conditions or characteristics of your dataset
   - Document the recording environment and equipment used
   - Include any pre-processing steps applied to the audio

Sources: [docs/data_generation_contribution_guide.md:1-65]()

---

# Page: Dataset Processing Scripts

# Dataset Processing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/scripts/raw_to_hf_dataset.py](datasets/scripts/raw_to_hf_dataset.py)
- [datasets/scripts/upload-to-hub.py](datasets/scripts/upload-to-hub.py)
- [docs/data_generation_contribution_guide.md](docs/data_generation_contribution_guide.md)

</details>



## Purpose and Scope

This page documents the dataset processing scripts that convert raw audio files into HuggingFace datasets and publish them to the HuggingFace Hub. These scripts form the critical link between contributed training data (see [Contributing Data](#6.2)) and the training pipeline (see [Training Pipeline](#3)).

The two primary scripts are:
- **`raw_to_hf_dataset.py`** - Converts raw FLAC audio files with directory-based labels into a structured HuggingFace dataset
- **`upload-to-hub.py`** - Publishes processed datasets to the HuggingFace Hub for training and distribution

For information about the expected input format and contribution guidelines, see [Dataset Format and Structure](#6.1) and [Contributing Data](#6.2).

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:1-205](), [datasets/scripts/upload-to-hub.py:1-149](), [docs/data_generation_contribution_guide.md:1-94]()

---

## Processing Pipeline Overview

The dataset processing workflow transforms raw audio files from contributors into standardized HuggingFace datasets that can be loaded directly by the training pipeline.

### End-to-End Workflow

```mermaid
graph LR
    subgraph "Input: Raw Audio Files"
        RawFiles["Raw FLAC files<br/>with directory labels"]
    end
    
    subgraph "Processing: raw_to_hf_dataset.py"
        ParseDirs["parse_directory_suffix()<br/>Extract labels"]
        ValidateUUID["is_valid_uuid()<br/>Validate filenames"]
        ProcessFiles["process_audio_files()<br/>Copy & create metadata"]
        CreateDataset["create_audio_dataset()<br/>Generate JSONL"]
        LoadHF["load_dataset('audiofolder')<br/>Create HF Dataset"]
    end
    
    subgraph "Output: HF Dataset"
        DiskDataset["Dataset on disk<br/>(audio/ + metadata.jsonl)"]
    end
    
    subgraph "Publishing: upload-to-hub.py"
        LoadDisk["load_from_disk()"]
        PrintInfo["print_dataset_info()<br/>Validation"]
        Upload["push_to_hub()<br/>Upload to HF Hub"]
    end
    
    subgraph "Result: HF Hub"
        HubDataset["pipecat-ai/smart-turn-data-v3.1<br/>Public dataset"]
    end
    
    RawFiles --> ParseDirs
    ParseDirs --> ValidateUUID
    ValidateUUID --> ProcessFiles
    ProcessFiles --> CreateDataset
    CreateDataset --> LoadHF
    LoadHF --> DiskDataset
    DiskDataset --> LoadDisk
    LoadDisk --> PrintInfo
    PrintInfo --> Upload
    Upload --> HubDataset
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:127-202](), [datasets/scripts/upload-to-hub.py:58-99]()

---

## raw_to_hf_dataset.py

The `raw_to_hf_dataset.py` script converts raw audio files organized in language/label directories into a HuggingFace dataset with structured metadata.

### Input Directory Structure

The script expects a specific directory hierarchy where labels are encoded in directory names:

```
{input_dir}/
├── eng/
│   ├── complete-midfiller/
│   │   ├── {uuid1}.flac
│   │   └── {uuid2}.flac
│   ├── incomplete-endfiller/
│   │   └── {uuid3}.flac
│   └── complete-nofiller/
│       └── {uuid4}.flac
├── spa/
│   ├── incomplete-midfiller/
│   │   └── {uuid5}.flac
│   └── complete-midfiller-endfiller/
│       └── {uuid6}.flac
└── ...
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:5-22]()

### Directory Name Parsing

The script uses `parse_directory_suffix()` to extract three boolean labels from directory names:

| Directory Name | endpoint_bool | midfiller | endfiller | Description |
|---|---|---|---|---|
| `complete-nofiller` | `True` | `False` | `False` | Complete turn, no filler words |
| `complete-midfiller` | `True` | `True` | `False` | Complete turn, mid-utterance fillers |
| `incomplete-endfiller` | `False` | `False` | `True` | Incomplete turn, ends with filler |
| `incomplete-midfiller-endfiller` | `False` | `True` | `True` | Incomplete turn, both filler types |

The parsing logic enforces strict validation:
- Directory names must start with `complete-` or `incomplete-`
- Valid suffixes: `nofiller`, `midfiller`, `endfiller`, `midfiller-endfiller`

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-76]()

### Label Extraction Flow

```mermaid
graph TB
    subgraph "parse_directory_suffix()"
        Input["dir_name: str<br/>(e.g., 'incomplete-endfiller')"]
        CheckPrefix{"Starts with<br/>complete- or<br/>incomplete-?"}
        ExtractEndpoint["endpoint_bool =<br/>True (complete) or<br/>False (incomplete)"]
        ExtractSuffix["suffix = remainder<br/>(e.g., 'endfiller')"]
        ValidateSuffix{"suffix in<br/>valid list?"}
        ParseFlags["midfiller = 'midfiller' in suffix<br/>endfiller = 'endfiller' in suffix"]
        Output["return (endpoint_bool,<br/>midfiller, endfiller)"]
        ErrorPrefix["raise ValueError:<br/>'must start with complete-<br/>or incomplete-'"]
        ErrorSuffix["raise ValueError:<br/>'invalid suffix'"]
    end
    
    Input --> CheckPrefix
    CheckPrefix -->|Yes| ExtractEndpoint
    CheckPrefix -->|No| ErrorPrefix
    ExtractEndpoint --> ExtractSuffix
    ExtractSuffix --> ValidateSuffix
    ValidateSuffix -->|Yes| ParseFlags
    ValidateSuffix -->|No| ErrorSuffix
    ParseFlags --> Output
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-76]()

### File Validation and Processing

The `process_audio_files()` function validates and copies audio files while generating metadata:

#### Validation Rules
- **Filename validation**: Each FLAC file must have a UUID as its filename (without extension)
- **UUID validation**: Performed by `is_valid_uuid()` using Python's `uuid.UUID()` constructor

#### File Processing Steps

```mermaid
graph TB
    subgraph "process_audio_files()"
        ForEach["For each *.flac in audio_dir"]
        ValidateUUID["is_valid_uuid(filename)"]
        CheckValid{"Valid UUID?"}
        ExtractUUID["file_uuid = stem of filename"]
        BuildName["new_filename =<br/>f'{language}_{dir_name}_{uuid}.flac'"]
        Copy["shutil.copy2()<br/>to output_audio_dir"]
        WriteMetadata["Write JSON to metadata.jsonl:<br/>{file_name, id, language,<br/>endpoint_bool, midfiller, endfiller}"]
        Next["Next file"]
        RaiseError["raise ValueError:<br/>'not a valid UUID'"]
    end
    
    ForEach --> ValidateUUID
    ValidateUUID --> CheckValid
    CheckValid -->|Yes| ExtractUUID
    CheckValid -->|No| RaiseError
    ExtractUUID --> BuildName
    BuildName --> Copy
    Copy --> WriteMetadata
    WriteMetadata --> Next
    Next --> ForEach
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:89-125](), [datasets/scripts/raw_to_hf_dataset.py:79-87]()

### Metadata Structure

Each audio file is assigned metadata in JSONL format:

```json
{
  "file_name": "audio/eng_complete-midfiller_b3799254-8d6c-11f0-a90e-e7e92780240b.flac",
  "id": "b3799254-8d6c-11f0-a90e-e7e92780240b",
  "language": "eng",
  "endpoint_bool": true,
  "midfiller": true,
  "endfiller": false
}
```

| Field | Type | Description |
|---|---|---|
| `file_name` | string | Relative path to audio file within dataset |
| `id` | string | UUID extracted from original filename |
| `language` | string | Language code from parent directory |
| `endpoint_bool` | boolean | `true` if turn is complete, `false` if incomplete |
| `midfiller` | boolean | Presence of mid-utterance filler words |
| `endfiller` | boolean | Presence of end-utterance filler words |

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:116-124]()

### Dataset Creation Process

The `create_audio_dataset()` function orchestrates the entire conversion:

```mermaid
graph TB
    subgraph "create_audio_dataset()"
        CreateDirs["Create tmp_output_dir/audio/<br/>Create metadata.jsonl"]
        OpenJSONL["Open metadata.jsonl for writing"]
        IterLangs["For each language_dir in input_dir"]
        IterSubdirs["For each subdir in language_dir"]
        ParseSuffix["parse_directory_suffix(subdir.name)"]
        ProcessAudio["process_audio_files()<br/>(validates, copies, writes metadata)"]
        CloseJSONL["Close metadata.jsonl"]
        Result["Result:<br/>audio/ directory + metadata.jsonl"]
    end
    
    CreateDirs --> OpenJSONL
    OpenJSONL --> IterLangs
    IterLangs --> IterSubdirs
    IterSubdirs --> ParseSuffix
    ParseSuffix --> ProcessAudio
    ProcessAudio --> IterSubdirs
    IterSubdirs --> IterLangs
    IterLangs --> CloseJSONL
    CloseJSONL --> Result
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:127-164]()

### Usage and Command-Line Interface

```bash
python raw_to_hf_dataset.py <base_name> <input_dir> <output_dir> <tmp_dir>
```

| Argument | Description |
|---|---|
| `base_name` | Name for the output dataset |
| `input_dir` | Path to raw audio files with language/label directories |
| `output_dir` | Directory where final HuggingFace dataset will be saved |
| `tmp_dir` | Temporary directory for intermediate processing |

**Example:**
```bash
python raw_to_hf_dataset.py smart-turn-data-v3.1-train raw_audio datasets tmp_processing
```

**Processing Steps:**
1. Validate input directory exists
2. Create temporary dataset directory at `{tmp_dir}/{base_name}`
3. Copy and process all audio files, generating `metadata.jsonl`
4. Load dataset using HuggingFace's `audiofolder` loader
5. Save dataset to `{output_dir}/{base_name}` using `save_to_disk()`
6. Clean up temporary directory

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:166-202]()

---

## upload-to-hub.py

The `upload-to-hub.py` script provides dataset inspection and publishing functionality for HuggingFace Hub.

### Core Functions

#### print_dataset_info()

Displays comprehensive information about a dataset before upload:

| Information Displayed | Dataset Type | DatasetDict Type |
|---|---|---|
| Number of examples | ✓ | ✓ (per split) |
| Feature schema | ✓ | ✓ (per split) |
| Split names | - | ✓ |
| First example preview | ✓ | ✓ (per split) |

The function handles both `Dataset` and `DatasetDict` objects, automatically detecting the type and formatting output accordingly.

**Sources:** [datasets/scripts/upload-to-hub.py:8-56]()

#### upload_dataset_to_hub()

Handles authentication and uploading to HuggingFace Hub:

```mermaid
graph TB
    subgraph "upload_dataset_to_hub()"
        LoadDisk["load_from_disk(dataset_path)"]
        CheckToken{"token<br/>provided?"}
        Login["login(token=token)"]
        UseExisting["Use existing HF credentials"]
        SetID{"hub_dataset_id<br/>provided?"}
        UseBasename["hub_dataset_id =<br/>basename(dataset_path)"]
        UseProv["Use provided hub_dataset_id"]
        Upload["dataset.push_to_hub(<br/>hub_dataset_id, private=private)"]
        Success["Return True"]
        Error["Return False<br/>(on exception)"]
    end
    
    LoadDisk --> CheckToken
    CheckToken -->|Yes| Login
    CheckToken -->|No| UseExisting
    Login --> SetID
    UseExisting --> SetID
    SetID -->|No| UseBasename
    SetID -->|Yes| UseProv
    UseBasename --> Upload
    UseProv --> Upload
    Upload --> Success
    LoadDisk -.->|Exception| Error
    Upload -.->|Exception| Error
```

**Sources:** [datasets/scripts/upload-to-hub.py:58-99]()

### Command-Line Interface

```bash
python upload-to-hub.py <dataset_path> [options]
```

| Option | Short | Description |
|---|---|---|
| `--upload` | `-u` | Upload dataset to HuggingFace Hub (default: only print info) |
| `--hub-id HUB_ID` | - | Custom dataset ID on Hub (default: directory name) |
| `--token TOKEN` | - | HuggingFace API token (default: use cached credentials) |
| `--private` | - | Make uploaded dataset private (default: public) |

**Examples:**

**Inspect dataset without uploading:**
```bash
python upload-to-hub.py datasets/smart-turn-data-v3.1-train
```

**Upload to HuggingFace Hub:**
```bash
python upload-to-hub.py datasets/smart-turn-data-v3.1-train \
  --upload \
  --hub-id pipecat-ai/smart-turn-data-v3.1-train
```

**Upload with explicit token:**
```bash
python upload-to-hub.py datasets/smart-turn-data-v3.1-test \
  --upload \
  --token hf_xyz123... \
  --hub-id pipecat-ai/smart-turn-data-v3.1-test
```

**Sources:** [datasets/scripts/upload-to-hub.py:101-148]()

### Upload Workflow

```mermaid
graph LR
    subgraph "Inspection Mode (default)"
        Load1["load_from_disk(dataset_path)"]
        Print["print_dataset_info(dataset)"]
        Exit1["Exit"]
    end
    
    subgraph "Upload Mode (--upload flag)"
        Load2["load_from_disk(dataset_path)"]
        Print2["print_dataset_info(dataset)"]
        Auth["Authenticate with HF<br/>(token or cached)"]
        Push["dataset.push_to_hub(<br/>hub_dataset_id, private)"]
        Success["Print HF Hub URL"]
        Exit2["Exit"]
    end
    
    Load1 --> Print
    Print --> Exit1
    
    Load2 --> Print2
    Print2 --> Auth
    Auth --> Push
    Push --> Success
    Success --> Exit2
```

**Sources:** [datasets/scripts/upload-to-hub.py:125-145]()

---

## Complete Processing Workflow

### From Raw Audio to HuggingFace Hub

```mermaid
graph TB
    subgraph "Step 1: Organize Raw Files"
        RawOrg["Organize FLAC files:<br/>input_dir/{language}/{label}/*.flac<br/>(UUIDs as filenames)"]
    end
    
    subgraph "Step 2: Run raw_to_hf_dataset.py"
        Script1["python raw_to_hf_dataset.py<br/>smart-turn-v3.1-train<br/>raw_audio datasets tmp"]
        TmpDir["Temporary processing:<br/>tmp/smart-turn-v3.1-train/<br/>  audio/<br/>  metadata.jsonl"]
        LoadAF["load_dataset('audiofolder',<br/>data_dir=tmp_dir)"]
        SaveDisk["dataset.save_to_disk(<br/>datasets/smart-turn-v3.1-train)"]
        Cleanup["Clean up tmp directory"]
    end
    
    subgraph "Step 3: Inspect Dataset"
        Script2["python upload-to-hub.py<br/>datasets/smart-turn-v3.1-train"]
        Inspect["Validate:<br/>- Number of examples<br/>- Feature schema<br/>- Sample data"]
    end
    
    subgraph "Step 4: Upload to Hub"
        Script3["python upload-to-hub.py<br/>datasets/smart-turn-v3.1-train<br/>--upload<br/>--hub-id pipecat-ai/smart-turn-data-v3.1-train"]
        HFLoad["load_from_disk()"]
        HFPush["push_to_hub()"]
        HubURL["https://huggingface.co/datasets/<br/>pipecat-ai/smart-turn-data-v3.1-train"]
    end
    
    RawOrg --> Script1
    Script1 --> TmpDir
    TmpDir --> LoadAF
    LoadAF --> SaveDisk
    SaveDisk --> Cleanup
    Cleanup --> Script2
    Script2 --> Inspect
    Inspect --> Script3
    Script3 --> HFLoad
    HFLoad --> HFPush
    HFPush --> HubURL
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:23-28](), [datasets/scripts/upload-to-hub.py:101-145]()

### File System Transformations

The processing pipeline transforms the directory structure:

**Input (Raw Audio):**
```
raw_audio/
├── eng/
│   ├── complete-nofiller/
│   │   └── a1b2c3d4-e5f6-7890-abcd-ef1234567890.flac
│   └── incomplete-endfiller/
│       └── b2c3d4e5-f6a7-8901-bcde-f12345678901.flac
└── spa/
    └── complete-midfiller/
        └── c3d4e5f6-a7b8-9012-cdef-123456789012.flac
```

**Intermediate (Temporary Processing):**
```
tmp/smart-turn-v3.1-train/
├── audio/
│   ├── eng_complete-nofiller_a1b2c3d4-e5f6-7890-abcd-ef1234567890.flac
│   ├── eng_incomplete-endfiller_b2c3d4e5-f6a7-8901-bcde-f12345678901.flac
│   └── spa_complete-midfiller_c3d4e5f6-a7b8-9012-cdef-123456789012.flac
└── metadata.jsonl
```

**Output (HuggingFace Dataset):**
```
datasets/smart-turn-v3.1-train/
├── dataset_info.json
├── state.json
└── data/
    └── train-00000-of-00001.parquet
```

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:5-22](), [datasets/scripts/raw_to_hf_dataset.py:109-124](), [datasets/scripts/raw_to_hf_dataset.py:191-198]()

---

## Error Handling and Validation

### Validation Checkpoints

The scripts implement multiple validation layers:

| Validation | Function | Location | Error Type |
|---|---|---|---|
| Directory name format | `parse_directory_suffix()` | [datasets/scripts/raw_to_hf_dataset.py:43-76]() | `ValueError` |
| UUID filename format | `is_valid_uuid()` | [datasets/scripts/raw_to_hf_dataset.py:79-87]() | `ValueError` |
| Input directory existence | `main()` | [datasets/scripts/raw_to_hf_dataset.py:176-178]() | Exits with error message |
| Dataset loading | `upload_dataset_to_hub()` | [datasets/scripts/upload-to-hub.py:72-74]() | Exception caught and logged |
| HuggingFace upload | `upload_dataset_to_hub()` | [datasets/scripts/upload-to-hub.py:88-93]() | Exception caught and logged |

### Common Error Scenarios

**Invalid directory name:**
```
Error: Directory 'partial-endfiller' must start with 'complete-' or 'incomplete-'
```
[datasets/scripts/raw_to_hf_dataset.py:66]()

**Invalid filename:**
```
Error: Filename 'audio_sample.flac' is not a valid UUID
```
[datasets/scripts/raw_to_hf_dataset.py:106]()

**Missing input directory:**
```
Error: Input directory raw_audio does not exist
```
[datasets/scripts/raw_to_hf_dataset.py:177-178]()

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:43-178](), [datasets/scripts/upload-to-hub.py:72-98]()

---

## Integration with Training Pipeline

The processed datasets are consumed by the training pipeline:

```mermaid
graph LR
    subgraph "Dataset Processing"
        RawAudio["Raw FLAC files"]
        Process["raw_to_hf_dataset.py"]
        LocalDataset["Local HF dataset"]
        Upload["upload-to-hub.py"]
        HubDataset["HF Hub:<br/>pipecat-ai/smart-turn-data-v3.1"]
    end
    
    subgraph "Training Pipeline"
        LoadTrain["load_dataset()<br/>in train.py or train_modal.py"]
        Cache["Local cache:<br/>/data/datasets/"]
        Training["Model training"]
    end
    
    RawAudio --> Process
    Process --> LocalDataset
    LocalDataset --> Upload
    Upload --> HubDataset
    HubDataset --> LoadTrain
    LoadTrain --> Cache
    Cache --> Training
```

The training scripts load datasets using:
```python
from datasets import load_dataset
dataset = load_dataset("pipecat-ai/smart-turn-data-v3.1-train")
```

The HuggingFace library automatically caches downloaded datasets locally, eliminating redundant downloads during development and cloud training.

**Sources:** [datasets/scripts/raw_to_hf_dataset.py:191-198](), [datasets/scripts/upload-to-hub.py:88-93]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive information for developers who want to contribute to the Smart Turn Detection system. It covers environment setup, repository structure, contribution workflows, and guidelines for various types of contributions including code, data, and model improvements.

For information about the model architecture, see [Model Architecture](#2). For details about the training pipeline, see [Training Pipeline](#3), and for inference systems, see [Inference Systems](#4).

## Development Environment Setup

### Required Software

To contribute to the Smart Turn project, you'll need:

- Python 3.8+ (recommended: 3.11+)
- Git with Git LFS support (for large model files and datasets)
- Audio dependencies for your platform

Set up your development environment with:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Core Dependencies

The project relies on several key dependency categories:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **ML Framework** | `torch`, `transformers` | PyTorch training and Whisper model |
| **Data Processing** | `datasets`, `librosa`, `soundfile` | HuggingFace datasets and audio processing |
| **Inference** | `onnx`, `onnxruntime` | Optimized ONNX model deployment |
| **Cloud Training** | `modal`, `wandb` | Distributed training and experiment tracking |
| **Audio I/O** | `pyaudio`, `torchaudio` | Real-time audio capture and processing |
| **Analysis** | `scikit-learn`, `seaborn`, `matplotlib` | Model evaluation and visualization |

### Audio Dependencies

For real-time audio recording functionality using `record_and_predict.py`:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-dev
```

**macOS (using Homebrew):**
```bash
brew install portaudio
```

**Windows:**
- PyAudio should install automatically with the requirements
- For development, consider using Windows Subsystem for Linux (WSL)

Sources: [requirements.txt:1-15]()

## Repository Structure

### Development Components Architecture

```mermaid
flowchart TD
    subgraph "Core Development Structure"
        root["Smart Turn Repository"]
        
        subgraph training["Training & Model Development"]
            trainScript["train.py<br/>QAT Training Pipeline"]
            modelModule["model.py<br/>SmartTurnV3Model"]
            loggerModule["logger.py<br/>Logging Infrastructure"]
        end
        
        subgraph inference["Inference & Deployment"]
            inferenceScript["inference.py<br/>ONNX Inference Engine"]
            predictScript["predict.py<br/>File-based Prediction"]
            recordScript["record_and_predict.py<br/>Real-time VAD + Turn Detection"]
        end
        
        subgraph evaluation["Evaluation & Benchmarking"]
            benchmarkScript["benchmark.py<br/>Performance Evaluation"]
            datasetUtils["dataset utilities<br/>HuggingFace Integration"]
        end
        
        subgraph data["Data Management"]
            rawToHf["raw_to_hf_dataset.py<br/>Dataset Processing"]
            uploadDataset["upload_dataset_to_hf.py<br/>Dataset Publishing"]
        end
        
        root --> training
        root --> inference
        root --> evaluation
        root --> data
    end
```

### Core Development Files

| File | Purpose | Key Components |
|------|---------|----------------|
| `train.py` | Quantization-aware training pipeline | `QuantizationAwareTrainer`, `CalibrationDataset` |
| `model.py` | Smart Turn v3 model architecture | `SmartTurnV3Model`, Whisper + Linear classifier |
| `inference.py` | ONNX inference engine | `predict_endpoint()`, audio preprocessing |
| `benchmark.py` | Performance evaluation system | Accuracy metrics, confusion matrices |
| `record_and_predict.py` | Real-time audio processing | SileroVAD integration, live prediction |
| `logger.py` | Logging and monitoring | Structured logging for training/inference |

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Development Workflow"
        rawAudio["Raw Audio Files<br/>.flac format"]
        processScript["raw_to_hf_dataset.py<br/>Metadata + Audio Processing"]
        hfDataset["HuggingFace Dataset<br/>pipecat-ai/smart-turn-data-v3"]
        uploadScript["upload_dataset_to_hf.py<br/>Dataset Publishing"]
        
        rawAudio --> processScript
        processScript --> hfDataset
        hfDataset --> uploadScript
    end
```

Sources: [requirements.txt:1-15](), [.gitignore:1-7]()

## Contribution Workflow

### Development Process

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        change["Implement Changes"]
        test["Test Changes"]
        pr["Submit Pull Request"]
        review["Code Review"]
        merge["Merge to Main"]
        
        fork --> clone
        clone --> branch
        branch --> change
        change --> test
        test --> pr
        pr --> review
        review --> merge
    end
```

The Smart Turn project follows a standard open-source contribution workflow:

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create a branch** for your feature or fix
4. **Make changes** following project guidelines
5. **Test** your changes thoroughly
6. **Submit a pull request** with a clear description
7. **Respond to code review** feedback

Sources: [README.md:12-14]()

## Code Contribution Guidelines

### Architecture Experiments

When contributing code changes related to the Smart Turn v3 model architecture:

1. **Model Architecture Areas for Experimentation:**
   - Whisper encoder layer freezing strategies
   - Linear classifier head variations
   - Quantization-aware training parameters
   - Alternative audio preprocessing pipelines

2. **Performance Optimization:**
   - ONNX export configurations
   - Quantization calibration datasets
   - Inference speed vs accuracy trade-offs

3. **Documentation Requirements:**
   - Include benchmarking results using `benchmark.py`
   - Log experiments to Weights & Biases
   - Test on standard evaluation datasets

```mermaid
flowchart TD
    subgraph "Smart Turn v3 Architecture Experimentation"
        whisperBase["Whisper Tiny Encoder<br/>Feature Extraction"]
        classifier["Linear Classifier Head<br/>Binary Turn Detection"]
        qat["Quantization Aware Training<br/>INT8 Optimization"]
        
        whisperBase --> freeze["Encoder Layer Freezing<br/>Fine-tuning Strategy"]
        classifier --> headDesign["Classification Head Design<br/>Layer Architecture"]
        qat --> calibration["Calibration Dataset<br/>Quantization Quality"]
        
        freeze --> benchmarkResults["benchmark.py<br/>Performance Evaluation"]
        headDesign --> benchmarkResults
        calibration --> benchmarkResults
        
        benchmarkResults --> wandbLogging["Weights & Biases<br/>Experiment Tracking"]
    end
```

Sources: [requirements.txt:10-11]()

### Code Style

- Follow PEP 8 coding standards for Python
- Include docstrings for all functions, classes, and modules
- Add type hints where appropriate
- Maintain modular, testable code organization

## Data Contribution Guidelines

Contributing high-quality data is crucial for improving the model.

### Dataset Format Requirements

- Audio format: 16kHz mono WAV or FLAC
- Labels: Binary classification (complete/incomplete turns)
- Metadata: Speaker information, context, language

### Data Collection Focus Areas

Current priorities for data collection:

| Category | Description | Examples |
|----------|-------------|----------|
| Thinking Pauses | Inflection and pacing indicating a pause without completion | "Let me think about that..." |
| Unfinished Grammar | Grammatical structures typical of incomplete turns | "If we could just..." |
| Speaker Diversity | More individual speakers with different accents | Various regional accents |
| Regional Variation | More regional speech patterns | Different English dialects |

Sources: [README.md:213-225]()

### Synthetic Data Contribution

The project aims to develop a synthetic data generation pipeline:

1. Use speech synthesis models (e.g., Rime)
2. Generate targeted examples of complete/incomplete turns
3. Follow the data contribution guide for formatting

Current synthetic datasets:
- `rime_2`: Contains ~4,000 synthetic samples

See the data generation contribution guide for detailed instructions.

Sources: [README.md:226-229]()

## Training and Experimentation

### Local Training

Run quantization-aware training locally:

```bash
python train.py
```

### Cloud Training with Modal

For distributed training with GPU acceleration:

```bash
modal run --detach train.py
```

### Training Pipeline Components

```mermaid
flowchart TD
    subgraph "Quantization-Aware Training Pipeline"
        datasetLoad["HuggingFace Dataset Loading<br/>pipecat-ai/smart-turn-data-v3"]
        trainer["QuantizationAwareTrainer<br/>QAT Implementation"]
        model["SmartTurnV3Model<br/>Whisper + Linear Head"]
        evaluation["ExternalEvaluationCallback<br/>Multi-dataset Validation"]
        
        datasetLoad --> trainer
        trainer --> model
        trainer --> evaluation
        
        model --> pytorchExport["PyTorch Model Export<br/>Quantized Weights"]
        model --> onnxExport["ONNX Model Export<br/>INT8 Quantization"]
        
        evaluation --> wandbLogging["Weights & Biases<br/>Metrics & Artifacts"]
        evaluation --> modalStorage["Modal Volume<br/>Persistent Storage"]
    end
```

### Training Process Details

The `train.py` script executes:

1. **Dataset Preparation**: Downloads from HuggingFace Hub
2. **Model Initialization**: Creates `SmartTurnV3Model` with Whisper Tiny backbone
3. **Quantization Setup**: Configures quantization-aware training
4. **Training Loop**: Fine-tunes with QAT methodology
5. **Evaluation**: Runs `ExternalEvaluationCallback` on multiple test sets
6. **Export**: Saves both PyTorch and ONNX model formats
7. **Logging**: Uploads metrics and models to Weights & Biases

### Key Training Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `QuantizationAwareTrainer` | QAT training pipeline | INT8 quantization targeting |
| `CalibrationDataset` | Quantization calibration | Representative data sampling |
| `ExternalEvaluationCallback` | Multi-dataset evaluation | Test/validation/human-eval sets |

Sources: [requirements.txt:11-12]()

## Testing and Evaluation

### Benchmarking System

The Smart Turn system includes a comprehensive benchmarking infrastructure using `benchmark.py`:

```mermaid
flowchart TD
    subgraph "Benchmarking and Evaluation Pipeline"
        onnxModel["smart-turn-v3.0.onnx<br/>INT8 Quantized Model"]
        benchmarkScript["benchmark.py<br/>Performance Evaluation"]
        
        onnxModel --> benchmarkScript
        
        benchmarkScript --> accuracy["Accuracy Metrics<br/>Test Set Performance"]
        benchmarkScript --> confusionMatrix["Confusion Matrices<br/>Error Analysis"]
        benchmarkScript --> latency["Latency Benchmarks<br/>Inference Speed"]
        
        accuracy --> wandbUpload["Weights & Biases<br/>Metrics Logging"]
        confusionMatrix --> wandbUpload
        latency --> wandbUpload
        
        wandbUpload --> modalExecution["Modal Cloud Execution<br/>Distributed Benchmarking"]
    end
```

### Evaluation Metrics

The benchmarking system tracks:

| Metric Category | Details | Implementation |
|----------------|---------|----------------|
| **Accuracy** | Binary classification accuracy | Test/validation/human-eval datasets |
| **Confusion Matrices** | True/false positive analysis | Visual error pattern analysis |
| **Inference Latency** | End-to-end prediction time | CPU and GPU benchmarks |
| **Model Size** | INT8 quantized model footprint | ONNX model compression metrics |

### Dataset Evaluation Structure

```mermaid
flowchart LR
    subgraph "Multi-Dataset Evaluation"
        testSet["Test Dataset<br/>Standard Evaluation"]
        validationSet["Validation Dataset<br/>Hyperparameter Tuning"]
        humanEvalSet["Human Eval Dataset<br/>Real-world Performance"]
        
        benchmarkScript["benchmark.py"] --> testSet
        benchmarkScript --> validationSet
        benchmarkScript --> humanEvalSet
        
        testSet --> metrics["Performance Metrics"]
        validationSet --> metrics
        humanEvalSet --> metrics
    end
```

### Running Benchmarks

Execute comprehensive benchmarking:

```bash
# Local benchmarking
python benchmark.py

# Cloud benchmarking with Modal
modal run benchmark.py
```

The benchmarking system automatically:
- Loads the latest ONNX model
- Runs inference on all evaluation datasets  
- Generates confusion matrices and accuracy reports
- Uploads results to Weights & Biases for tracking

Sources: [requirements.txt:4-6](), [docs/static/confusion_matrix_test_1360_b0d85b27b14cc7bd6a0d.png:1]()

## Optimization and Deployment

### ONNX Quantization Pipeline

The Smart Turn v3 model uses a comprehensive quantization pipeline for deployment optimization:

```mermaid
flowchart TD
    subgraph "Model Optimization and Deployment Pipeline"
        pytorchModel["PyTorch Model<br/>SmartTurnV3Model"]
        
        pytorchModel --> onnxFP32["ONNX FP32 Export<br/>Full Precision Model"]
        onnxFP32 --> calibrationData["CalibrationDataset<br/>Representative Samples"]
        calibrationData --> onnxINT8["ONNX INT8 Quantization<br/>smart-turn-v3.0.onnx"]
        
        onnxINT8 --> inferenceEngine["ONNX Runtime<br/>onnxruntime"]
        inferenceEngine --> deployment["Deployment Targets"]
        
        deployment --> localPython["Local Python Integration<br/>inference.py"]
        deployment --> pipecatLocal["Pipecat Local<br/>LocalSmartTurnAnalyzerV3"]
        deployment --> falCloud["Fal Cloud Service<br/>Hosted API"]
    end
```

### Performance Optimization Areas

| Optimization Type | Current Implementation | Contribution Opportunities |
|------------------|----------------------|---------------------------|
| **INT8 Quantization** | ONNX quantized model (8M params) | Custom quantization schemes |
| **Inference Engine** | ONNX Runtime optimization | Alternative runtime backends |
| **Audio Preprocessing** | 16kHz mono, Whisper features | Hardware-accelerated preprocessing |
| **Memory Usage** | Optimized model loading | Streaming inference patterns |

### Deployment Integration Points

```mermaid
flowchart LR
    subgraph "Integration Architecture"
        onnxModel["smart-turn-v3.0.onnx<br/>INT8 Model"]
        
        onnxModel --> directAPI["inference.py<br/>predict_endpoint()"]
        onnxModel --> pipecatIntegration["Pipecat Framework<br/>LocalSmartTurnAnalyzerV3"]
        onnxModel --> falDeployment["Fal Cloud<br/>fal.run/fal-ai/smart-turn"]
        
        directAPI --> customApps["Custom Applications<br/>Direct Python Integration"]
        pipecatIntegration --> voiceAgents["Voice AI Agents<br/>Real-time Processing"]
        falDeployment --> cloudApps["Cloud Applications<br/>Managed Inference"]
    end
```

### Contributing to Optimization

Priority areas for optimization contributions:

1. **ONNX Runtime Optimization**: Enhance inference performance for specific hardware
2. **Alternative Quantization**: Explore different quantization strategies beyond INT8
3. **Hardware Acceleration**: Add support for specialized inference hardware
4. **Memory Optimization**: Reduce runtime memory footprint
5. **Batch Processing**: Implement efficient batch inference capabilities

Sources: [requirements.txt:14-15]()

## Development Priorities and Contribution Opportunities

### Current System Capabilities

The Smart Turn v3 system provides:
- **Model Architecture**: Whisper Tiny + Linear classifier (8M parameters, INT8 quantized)
- **Inference Performance**: Optimized ONNX runtime for production deployment
- **Integration Options**: Local Python, Pipecat framework, and Fal cloud service
- **Training Pipeline**: Quantization-aware training with Modal cloud support

### High-Priority Development Areas

| Priority Level | Area | Specific Contributions |
|---------------|------|----------------------|
| **High** | Data Quality | Diverse speaker samples, regional accents, edge cases |
| **High** | Performance Optimization | Inference speed improvements, memory optimization |
| **Medium** | Model Architecture | Alternative classification heads, preprocessing pipelines |
| **Medium** | Platform Support | Additional deployment targets, mobile optimization |
| **Low** | Language Support | Non-English language datasets and models |

### Infrastructure Development Opportunities

```mermaid
flowchart TD
    subgraph "Development Infrastructure Contributions"
        currentSystem["Current Smart Turn v3<br/>Whisper + Linear + ONNX"]
        
        currentSystem --> dataImprovement["Data Pipeline Enhancement<br/>raw_to_hf_dataset.py optimization"]
        currentSystem --> benchmarkEnhancement["Benchmarking Expansion<br/>benchmark.py feature additions"]
        currentSystem --> deploymentTools["Deployment Tooling<br/>New integration patterns"]
        
        dataImprovement --> syntheticData["Synthetic Data Generation<br/>Automated dataset creation"]
        benchmarkEnhancement --> realtimeBench["Real-time Benchmarking<br/>Live performance monitoring"]
        deploymentTools --> mobileSDK["Mobile SDK Development<br/>iOS/Android integration"]
    end
```

### Contribution Guidelines by Experience Level

**Beginner Contributors:**
- Data contribution using existing tools
- Documentation improvements and examples
- Bug fixes in utility scripts
- Testing and validation of existing features

**Intermediate Contributors:**
- Model architecture experiments
- Performance optimization of inference pipeline
- New evaluation metrics and benchmarking features
- Integration with additional frameworks

**Advanced Contributors:**
- Training pipeline optimizations
- Novel quantization strategies
- Custom deployment targets
- Large-scale dataset processing improvements

Sources: [requirements.txt:1-15]()

## Platform Support Development

Contributing to platform-specific implementations is encouraged:

### Training Platform Support

- Add support for Google Colab (previously supported)
- Port training code to Apple's MLX platform
- Create quickstart guides for various platforms

### Inference Platform Support

- Optimize for different hardware targets
- Implement platform-specific audio processing pipelines
- Add CoreML and other framework support

Sources: [README.md:246-250]()

## Getting Started with Development

The easiest ways to start contributing are:

1. **Data contribution**: Record and contribute audio samples
2. **Documentation improvements**: Update wiki pages and guides
3. **Bug fixes**: Address issues in the GitHub repository
4. **Small enhancements**: Implement minor features or optimizations
5. **Testing**: Improve test coverage and evaluation methods

The project welcomes contributions at all levels, from beginners to experts in machine learning, audio processing, and deployment optimization.

Sources: [README.md:14-22]()

---

# Page: Setup and Dependencies

# Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the development environment setup for the Smart Turn system, including Python dependencies, system requirements, and installation procedures. This guide is intended for developers who want to contribute to the codebase, train models, or integrate Smart Turn locally.

For information about deploying Smart Turn in production environments, see [Local Python Integration](#5.1). For cloud-based deployment options, see [Fal Cloud Service](#5.3).

## System Requirements

The Smart Turn system requires Python 3.12 with deep learning and audio processing libraries. The system supports both CPU-only and GPU-accelerated environments.

### Python Version
- **Python 3.12** is used in the project
- Virtual environment setup is recommended for dependency isolation

### Hardware Requirements

**CPU Inference:**
- Minimum 2GB RAM
- Runs in 10-100ms on most systems
- 8MB disk space for quantized model

**GPU Training:**
- 8GB+ RAM recommended
- CUDA-compatible GPU (optional but significantly faster)
- 32MB disk space for full precision model

**Audio Processing:**
- Microphone access required for real-time features
- PortAudio system library required for `pyaudio`

Sources: [README.md:33](), [README.md:18-22]()
</thinking>

## Installation Prerequisites

### System-Level Dependencies

Before installing Python packages, system-level audio libraries must be installed for `pyaudio` to function:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-dev
```

**macOS (Homebrew):**
```bash
brew install portaudio
```

**Windows:**
PortAudio binaries are typically bundled with PyAudio wheels. If installation fails, use `pipwin`:
```bash
pip install pipwin
pipwin install pyaudio
```

Sources: [README.md:38-51]()

## Core Dependencies Architecture

The Smart Turn system's dependencies can be categorized into several functional groups, each serving specific purposes in the ML pipeline.

```mermaid
graph TD
    subgraph "Core ML Framework"
        torch["torch"]
        transformers["transformers[torch]==4.48.2"]
        datasets["datasets==3.2.0"]
        sklearn["scikit-learn==1.6.1"]
    end
    
    subgraph "Audio Processing"
        librosa["librosa"]
        soundfile["soundfile"]
        torchaudio["torchaudio"]
        pyaudio["pyaudio"]
    end
    
    subgraph "Model Inference"
        onnx["onnx"]
        onnxruntime["onnxruntime"]
    end
    
    subgraph "Visualization & Analysis"
        seaborn["seaborn"]
        matplotlib["matplotlib"]
        numpy["numpy"]
    end
    
    subgraph "External Services"
        wandb["wandb"]
        modal["modal"]
    end
    
    subgraph "Smart Turn Components"
        training["Training Pipeline"]
        inference["Inference Engine"]
        realtime["Real-time Processing"]
        benchmarking["Benchmarking"]
    end
    
    torch --> training
    transformers --> training
    datasets --> training
    sklearn --> training
    
    librosa --> training
    soundfile --> training
    torchaudio --> training
    
    onnx --> inference
    onnxruntime --> inference
    
    pyaudio --> realtime
    librosa --> realtime
    
    seaborn --> benchmarking
    matplotlib --> benchmarking
    numpy --> benchmarking
    
    wandb --> training
    modal --> training
```

Sources: [requirements.txt:1-15]()

## Dependency Categories

### Core Machine Learning Stack

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `torch` | Latest | PyTorch deep learning framework | Model training, QAT |
| `transformers` | 4.48.2 | Whisper model backbone | Feature extraction |
| `datasets` | 3.2.0 | HuggingFace dataset handling | Data loading |
| `scikit-learn` | 1.6.1 | ML utilities and metrics | Evaluation, preprocessing |

The core ML stack provides the foundation for the Smart Turn v3 model architecture, which combines Whisper Tiny with a linear classifier for turn detection.

### Audio Processing Pipeline

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `librosa` | Latest | Audio analysis and feature extraction | Preprocessing, analysis |
| `soundfile` | Latest | Audio file I/O operations | Dataset processing |
| `torchaudio` | Latest | PyTorch audio transformations | Training pipeline |
| `pyaudio` | Latest | Real-time audio capture | Live recording |

These dependencies enable the system to handle various audio formats and perform real-time audio processing for turn detection.

### Model Deployment

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `onnx` | Latest | Model serialization format | Export pipeline |
| `onnxruntime` | Latest | Optimized inference engine | Production inference |

The ONNX stack enables efficient model deployment with quantized INT8 models for production use.

Sources: [requirements.txt:1-15]()

## Installation Guide

### Basic Setup

The standard installation procedure creates a virtual environment and installs all dependencies from `requirements.txt`:

```bash
# Create Python 3.12 virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

This installs the complete development environment including training, inference, and monitoring capabilities.

Sources: [README.md:32-36](), [requirements.txt:1-15]()

### Dependency Resolution Flow

Title: Dependency Installation and Component Activation

```mermaid
graph TB
    subgraph "requirements.txt Dependencies"
        torch["torch"]
        transformers["transformers[torch]==4.48.2"]
        datasets["datasets==3.2.0"]
        sklearn["scikit-learn==1.6.1"]
        librosa["librosa"]
        soundfile["soundfile"]
        torchaudio["torchaudio"]
        pyaudio["pyaudio"]
        onnx["onnx"]
        onnxruntime["onnxruntime"]
        wandb["wandb"]
        modal["modal"]
        numpy["numpy"]
        matplotlib["matplotlib"]
        seaborn["seaborn"]
    end
    
    subgraph "Code Modules Enabled"
        train_py["train.py<br/>Model Training"]
        train_modal_py["train_modal.py<br/>Cloud Training"]
        inference_py["inference.py<br/>predict_endpoint()"]
        record_predict["record_and_predict.py<br/>Real-time Audio"]
        predict_py["predict.py<br/>File Inference"]
        benchmark_py["benchmark.py<br/>Evaluation"]
        model_py["model.py<br/>SmartTurnModel"]
    end
    
    torch --> train_py
    transformers --> train_py
    datasets --> train_py
    sklearn --> benchmark_py
    
    librosa --> train_py
    soundfile --> train_py
    torchaudio --> train_py
    
    pyaudio --> record_predict
    
    onnx --> inference_py
    onnxruntime --> inference_py
    onnxruntime --> predict_py
    onnxruntime --> record_predict
    
    wandb --> train_py
    modal --> train_modal_py
    
    numpy --> inference_py
    matplotlib --> benchmark_py
    seaborn --> benchmark_py
    
    transformers --> model_py
    torch --> model_py
```

Sources: [requirements.txt:1-15](), [README.md:142-143]()

## Use Case-Specific Requirements

### Minimal Inference Setup

For running inference only (without training capabilities), the following subset of dependencies is sufficient:

| Package | Purpose | Used By |
|---------|---------|---------|
| `onnxruntime` | ONNX model execution | `inference.py::predict_endpoint()` |
| `numpy` | Array operations | `inference.py`, `predict.py` |
| `transformers` | Whisper feature extraction | `model.py::SmartTurnModel` |
| `torch` | Model loading | `model.py` |

### Full Training Setup

Training requires the complete dependency set from `requirements.txt`:

| Package | Purpose | Used By |
|---------|---------|---------|
| `torch` | Training loop, backpropagation | `train.py`, `train_modal.py` |
| `transformers[torch]==4.48.2` | Whisper Tiny backbone | `model.py::SmartTurnModel` |
| `datasets==3.2.0` | HuggingFace dataset loading | `train.py::load_datasets()` |
| `wandb` | Experiment tracking | `train.py`, `logger.py` |
| `modal` | Cloud training orchestration | `train_modal.py` |

### Real-Time Audio Processing

Live microphone processing requires audio I/O libraries:

| Package | Purpose | Used By |
|---------|---------|---------|
| `pyaudio` | Microphone stream capture | `record_and_predict.py` |
| `librosa` | Audio preprocessing | Audio utilities |
| `soundfile` | Audio file I/O | Dataset processing |

Sources: [requirements.txt:1-15](), [README.md:84-87](), [README.md:142-146]()

## Environment Variables

The Smart Turn system uses environment variables for external service authentication:

| Variable | Purpose | Required For | Used By |
|----------|---------|--------------|---------|
| `WANDB_API_KEY` | Weights & Biases authentication | Training with logging | `train.py`, `train_modal.py` |
| `MODAL_TOKEN_ID` | Modal platform authentication | Cloud training | `train_modal.py` |
| `MODAL_TOKEN_SECRET` | Modal secret key | Cloud training | `train_modal.py` |
| `HF_TOKEN` | HuggingFace Hub access | Model/dataset upload | Dataset scripts |

These variables are optional for local inference and only required when using the corresponding cloud services.

Sources: [README.md:146]()

## Verification Steps

After installation, verify the environment is correctly configured:

### Verify Python Packages

```bash
# Check Python version
python --version  # Should show 3.12.x

# Verify core ML dependencies
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import datasets; print(f'Datasets: {datasets.__version__}')"

# Verify inference dependencies
python -c "import onnxruntime; print('ONNX Runtime: OK')"
python -c "import onnx; print('ONNX: OK')"

# Verify audio dependencies
python -c "import librosa; print('Librosa: OK')"
python -c "import soundfile; print('SoundFile: OK')"
python -c "import pyaudio; print('PyAudio: OK')"
```

### Test Real-Time Processing

Run the real-time audio processing script to verify end-to-end functionality:

```bash
# This will take ~30 seconds on first run to download models
python record_and_predict.py
```

The script will:
1. Download the ONNX model (first run only)
2. Initialize Silero VAD
3. Start listening to microphone input
4. Detect speech segments and predict turn completion

Try speaking phrases like:
- "I can't seem to, um ..."
- "I can't seem to, um, find the return label."

Sources: [README.md:54-68]()

### Verify File-Based Inference

Test file-based prediction to ensure `inference.py` is working:

```bash
# Run inference on an audio file
python predict.py --help
```

This validates that `predict_endpoint()` can be invoked successfully.

Sources: [README.md:84-87]()

## Troubleshooting Common Issues

### PyAudio Installation Failures
- **Windows**: Use `pipwin install pyaudio` instead of pip
- **macOS**: Install PortAudio via Homebrew first
- **Linux**: Install `python3-dev` and `portaudio19-dev` packages

### CUDA/GPU Support
- Ensure CUDA-compatible PyTorch version for GPU training
- Verify CUDA installation with `nvidia-smi`
- Use CPU-only mode if GPU is not available

### Memory Issues
- Reduce batch size for training on limited memory systems
- Use quantized models for inference to reduce memory usage
- Close other applications when running training

Sources: Common issues analysis based on dependency requirements

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark.py](benchmark.py)

</details>



This document describes the benchmarking system for evaluating Smart Turn model performance. The benchmarking framework measures both **accuracy** (classification correctness on test data) and **performance** (inference latency and throughput) across CPU and GPU execution providers. The system generates comprehensive Markdown reports with per-language and per-dataset breakdowns.

For information about training the model, see [Training Pipeline](#3). For deployment and inference, see [Inference Systems](#4).

## Overview

The benchmarking system is implemented in [`benchmark.py`](benchmark.py:1-751)() and provides both local and cloud-based (Modal) execution modes. It evaluates ONNX models across three dimensions:

1. **Accuracy**: Classification metrics on labeled test datasets
2. **Direct Inference Performance**: Latency when features are pre-computed
3. **End-to-End Performance**: Combined feature extraction and inference latency

**Sources**: [benchmark.py:1-751]()

## System Architecture

```mermaid
graph TB
    subgraph "Benchmark Entry Points"
        LocalEntry["Local Python<br/>benchmark()"]
        ModalEntry["Modal Cloud<br/>benchmark_modal()"]
    end
    
    subgraph "Core Benchmark Components"
        AccuracyEval["run_accuracy()<br/>Classification Metrics"]
        PerfDirect["run_perf()<br/>Direct Inference"]
        PerfFE["run_fe_perf()<br/>Feature Extraction"]
        PerfE2E["run_e2e_perf()<br/>End-to-End"]
    end
    
    subgraph "ONNX Sessions"
        CPUSession["ort.InferenceSession<br/>CPUExecutionProvider"]
        GPUSession["ort.InferenceSession<br/>CUDAExecutionProvider"]
        SessionBuilder["build_session()"]
    end
    
    subgraph "Metrics Computation"
        OverallMetrics["compute_metrics_with_confusion()<br/>Accuracy, Precision, Recall, F1"]
        PerLanguage["compute_per_category_metrics()<br/>Language Breakdown"]
        PerDataset["compute_per_category_metrics()<br/>Dataset Breakdown"]
    end
    
    subgraph "Report Generation"
        FormatReport["format_markdown_report()"]
        OutputPath["generate_markdown_output_path()<br/>/data/benchmark/{model}/{desc}_{timestamp}.md"]
    end
    
    subgraph "External Dependencies"
        Dataset["HuggingFace Dataset<br/>OnDemandSmartTurnDataset"]
        FeatureExtractor["WhisperFeatureExtractor<br/>chunk_length=8s"]
        ONNXModel["ONNX Model<br/>smart-turn-v3.1.onnx"]
    end
    
    LocalEntry --> AccuracyEval
    LocalEntry --> PerfDirect
    LocalEntry --> PerfFE
    LocalEntry --> PerfE2E
    
    ModalEntry --> AccuracyEval
    ModalEntry --> PerfDirect
    ModalEntry --> PerfFE
    ModalEntry --> PerfE2E
    
    AccuracyEval --> SessionBuilder
    PerfDirect --> SessionBuilder
    PerfE2E --> SessionBuilder
    
    SessionBuilder --> CPUSession
    SessionBuilder --> GPUSession
    
    AccuracyEval --> OverallMetrics
    AccuracyEval --> PerLanguage
    AccuracyEval --> PerDataset
    
    PerfDirect --> CPUSession
    PerfDirect --> GPUSession
    PerfE2E --> CPUSession
    PerfE2E --> GPUSession
    PerfFE --> FeatureExtractor
    
    OverallMetrics --> FormatReport
    PerLanguage --> FormatReport
    PerDataset --> FormatReport
    PerfDirect --> FormatReport
    PerfE2E --> FormatReport
    PerfFE --> FormatReport
    
    FormatReport --> OutputPath
    
    Dataset --> AccuracyEval
    FeatureExtractor --> PerfFE
    FeatureExtractor --> PerfE2E
    ONNXModel --> SessionBuilder
```

**Sources**: [benchmark.py:515-613](), [benchmark.py:646-739]()

## Benchmark Types

### Accuracy Evaluation

The `run_accuracy()` function evaluates model classification performance on labeled test data. It processes the dataset in batches, runs inference, and computes comprehensive metrics.

**Key Function**: [`run_accuracy(onnx_path, dataset, limit, batch_size)`](benchmark.py:515-613)()

**Metrics Computed**:
- Overall accuracy, precision, recall, F1 score
- False positive rate and false negative rate
- Per-language metrics breakdown
- Per-dataset metrics breakdown

The function uses either CUDA or CPU providers depending on availability, with CUDA preferred for faster evaluation:

```mermaid
flowchart LR
    Start["run_accuracy()"] --> CheckProviders["Check ort.get_available_providers()"]
    CheckProviders -->|"CUDA Available"| CUDASession["CUDAExecutionProvider"]
    CheckProviders -->|"CUDA Unavailable"| CPUSession["CPUExecutionProvider"]
    
    CUDASession --> BuildSession["build_session()"]
    CPUSession --> BuildSession
    
    BuildSession --> DataLoader["DataLoader<br/>WhisperDataCollator"]
    DataLoader --> BatchLoop["Batch Inference Loop"]
    
    BatchLoop --> ProcessPreds["process_predictions()<br/>probs = logits.squeeze()<br/>preds = probs > 0.5"]
    ProcessPreds --> AccumulateResults["Accumulate probs, labels,<br/>languages, datasets"]
    
    AccumulateResults --> ComputeOverall["compute_metrics_with_confusion()"]
    AccumulateResults --> ComputePerLang["compute_per_category_metrics()<br/>category_name='language'"]
    AccumulateResults --> ComputePerDataset["compute_per_category_metrics()<br/>category_name='dataset'"]
    
    ComputeOverall --> Results["Return Dict<br/>overall, per_language,<br/>per_dataset metrics"]
    ComputePerLang --> Results
    ComputePerDataset --> Results
```

**Sources**: [benchmark.py:515-613](), [benchmark.py:163-171](), [benchmark.py:173-192](), [benchmark.py:194-231]()

#### Metrics Computation Details

The [`compute_metrics_with_confusion()`](benchmark.py:173-192)() function calculates:

| Metric | Formula | Purpose |
|--------|---------|---------|
| Sample Count | Total samples | Dataset size |
| Accuracy | `(TP + TN) / Total` | Overall correctness |
| Precision | `TP / (TP + FP)` | Positive prediction reliability |
| Recall | `TP / (TP + FN)` | True positive detection rate |
| F1 Score | `2 * (Precision * Recall) / (Precision + Recall)` | Harmonic mean |
| False Positive Rate | `FP / Total * 100` | Incorrect "turn complete" predictions |
| False Negative Rate | `FN / Total * 100` | Missed "turn complete" cases |

**Sources**: [benchmark.py:173-192]()

### Direct Inference Performance

The [`run_perf()`](benchmark.py:473-501)() function measures pure inference latency using pre-computed zero features. This isolates model inference time from feature extraction overhead.

**Test Procedure**:
1. Warmup phase (default 10 runs) to stabilize GPU/CPU state
2. Timed runs (default 100 runs) with `time.perf_counter()`
3. Compute P50, P90, mean latency and throughput

**Input**: Zero tensor of shape `(1, 80, 800)` representing 8 seconds of silent audio features

**Output Metrics**:
- `latency_ms_p50`: 50th percentile latency
- `latency_ms_p90`: 90th percentile latency
- `latency_ms_mean`: Mean latency
- `throughput_sps`: Samples per second

**Sources**: [benchmark.py:473-501](), [benchmark.py:391-401]()

### Feature Extraction Performance

The [`run_fe_perf()`](benchmark.py:403-432)() function benchmarks the Whisper feature extractor independently. This measures the cost of converting raw audio to mel-spectrogram features.

**Key Parameters**:
- Audio length: 8 seconds ([`AUDIO_SECONDS = 8`](benchmark.py:40)())
- Sampling rate: 16 kHz ([`SAMPLING_RATE = 16000`](benchmark.py:36)())
- Output shape: `(1, 80, 800)` ([`FEATURE_SHAPE`](benchmark.py:39)())

The extraction uses [`_extract_features_np()`](benchmark.py:370-388)() which wraps the `WhisperFeatureExtractor` with proper normalization and padding.

**Sources**: [benchmark.py:403-432](), [benchmark.py:370-388]()

### End-to-End Performance

The [`run_e2e_perf()`](benchmark.py:435-470)() function measures the complete pipeline: raw audio → feature extraction → inference. This represents real-world latency including all preprocessing.

**Pipeline Steps**:
1. Extract features: `_extract_features_np(fe, audio)`
2. Run inference: `session.run(None, {inp_name: feats})`

This benchmark reveals the total latency users experience in production, combining both CPU-bound feature extraction and inference (CPU or GPU).

**Sources**: [benchmark.py:435-470]()

## Execution Modes

### Local Execution

The [`benchmark()`](benchmark.py:646-739)() function runs benchmarks directly in the local Python environment:

```python
# Typical local usage
from benchmark import benchmark
from train import OnDemandSmartTurnDataset
from datasets import load_dataset
from transformers import WhisperFeatureExtractor

dataset = load_dataset("pipecat-ai/smart-turn-data-v3.1-test")["train"]
fe = WhisperFeatureExtractor(chunk_length=8)
dataset_wrapped = OnDemandSmartTurnDataset(dataset, fe)

results = benchmark(
    onnx_path="/path/to/model.onnx",
    run_description="my_test",
    dataset=dataset_wrapped,
    limit=1000,  # Optional: limit samples
    perf_runs=100,
    batch_size=32
)
```

**Sources**: [benchmark.py:646-739]()

### Modal Cloud Execution

The [`benchmark_modal()`](benchmark.py:615-644)() function executes benchmarks on Modal infrastructure with dedicated GPU resources:

**Modal Configuration**:
- GPU: T4 ([`gpu="T4"`](benchmark.py:617)())
- Memory: 8192 MB ([`memory=8192`](benchmark.py:618)())
- CPU: 6.0 cores ([`cpu=6.0`](benchmark.py:619)())
- Timeout: 1 hour ([`timeout=60*60`](benchmark.py:621)())
- Volume: `/data` mount for persistent storage ([`volumes={"/data": volume}`](benchmark.py:620)())

**Usage**:
```bash
modal run benchmark.py::main \
  --onnx-path /data/output/model/model.onnx \
  --dataset-path pipecat-ai/smart-turn-data-v3.1-test \
  --run-description "v3.1_release" \
  --perf-runs 1000
```

**Sources**: [benchmark.py:615-644](), [benchmark.py:742-751]()

## ONNX Session Configuration

The [`build_session()`](benchmark.py:504-512)() function creates optimized ONNX Runtime sessions with provider-specific configuration:

**Session Options**:
```python
so = ort.SessionOptions()
so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
so.inter_op_num_threads = 1
so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
```

**Provider Fallback Logic**:
1. Check available providers: `ort.get_available_providers()`
2. For GPU: `["CUDAExecutionProvider", "CPUExecutionProvider"]`
3. For CPU: `["CPUExecutionProvider"]`

The system automatically falls back to CPU if CUDA is unavailable and logs skipped GPU benchmarks.

**Sources**: [benchmark.py:504-512](), [benchmark.py:673-683]()

## Report Generation

### Output Path Generation

The [`generate_markdown_output_path()`](benchmark.py:106-134)() function creates structured output paths:

**Path Format**: `/data/benchmark/{model_name}/{run_description}_{timestamp}.md`

**Example**: `/data/benchmark/smart-turn-v3.1/release_20240315_143022.md`

The function extracts the model name from paths like `/data/output/{model_name}/...` or falls back to the filename.

**Sources**: [benchmark.py:106-134]()

### Markdown Report Structure

The [`format_markdown_report()`](benchmark.py:238-363)() function generates comprehensive reports with multiple sections:

**Report Sections**:

| Section | Content |
|---------|---------|
| Header | Model path, generation timestamp |
| Accuracy Results | Overall metrics, per-language table, per-dataset table |
| Direct Inference Performance | CPU and GPU latency/throughput |
| Feature Extraction Performance | Whisper preprocessing latency |
| End-to-End Performance | Complete pipeline latency |
| Notes | Skipped tests or warnings |

**Language Display**: The report uses [`LANGUAGE_MAPPING`](benchmark.py:42-67)() to display language codes with flag emojis (e.g., "eng" → "🇬🇧 🇺🇸 English").

**Sources**: [benchmark.py:238-363](), [benchmark.py:42-67]()

### GPU Model Detection

The [`get_gpu_model_name()`](benchmark.py:76-103)() function identifies the GPU for report annotations:

**Detection Methods**:
1. Primary: `nvidia-smi --query-gpu=name`
2. Fallback: `torch.cuda.get_device_name(0)`
3. Final fallback: Generic "GPU" string

Extracts short names (e.g., "NVIDIA L4" → "L4") for concise table display.

**Sources**: [benchmark.py:76-103]()

## Performance Characteristics

### Benchmark Parameters

Default configuration for performance tests:

| Parameter | Default Value | Configurable |
|-----------|---------------|--------------|
| Performance Runs | 100 | Yes (`perf_runs`) |
| Warmup Runs | 10 (direct), 100 (e2e/fe) | Hardcoded |
| Accuracy Batch Size | 32 | Yes (`batch_size`) |
| Sample Limit | None (full dataset) | Yes (`limit`) |

**Sources**: [benchmark.py:646-652]()

### Typical Latency Ranges

Based on the system architecture and benchmark design:

| Benchmark Type | CPU (int8) | GPU (fp32) |
|----------------|------------|------------|
| Direct Inference | 10-100ms | ~50-65ms |
| Feature Extraction | ~50-100ms | ~50-100ms |
| End-to-End | 60-200ms | 100-165ms |

*Note: Actual latency depends on hardware. See generated reports for specific measurements.*

**Sources**: Based on README.md performance claims and [benchmark.py:300-348]() report formatting

## Progress Logging

All benchmark functions use [`log_progress()`](benchmark.py:70-73)() for timestamped console output:

```python
def log_progress(message: str, level: str = "INFO"):
    """Log progress with timestamp."""
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
    print(f"[{timestamp}] [{level}] {message}")
```

**Logging Points**:
- Dataset loading and size
- Session creation with active providers
- Warmup progress (every 25%)
- Benchmark progress (every 10%)
- Metric computation stages
- Per-language/dataset completion
- Final results summary

**Sources**: [benchmark.py:70-73](), [benchmark.py:409-431](), [benchmark.py:544-597]()

## Integration with Training Pipeline

The benchmarking system integrates with the training infrastructure:

```mermaid
graph LR
    Train["train.py or train_modal.py<br/>Model Training"] --> Export["Export ONNX<br/>export_to_onnx_fp32()"]
    Export --> Quantize["Quantize<br/>quantize_onnx_model()"]
    
    Export --> BenchFP32["benchmark()<br/>FP32 model"]
    Quantize --> BenchINT8["benchmark()<br/>INT8 model"]
    
    BenchFP32 --> Report1["Markdown Report<br/>Accuracy + Performance"]
    BenchINT8 --> Report2["Markdown Report<br/>Accuracy + Performance"]
    
    Report1 --> Decision["Model Selection<br/>Accuracy vs Size Tradeoff"]
    Report2 --> Decision
    
    Decision --> Publish["Publish to HuggingFace<br/>pipecat-ai/smart-turn-v3"]
```

**Sources**: Based on Diagram 2 from system overview and [benchmark.py:1-751]()

## Common Usage Patterns

### Quick Accuracy Check

```python
# Test on limited samples for fast iteration
results = benchmark(
    onnx_path="model.onnx",
    dataset=test_dataset,
    limit=500,  # Only 500 samples
    perf_runs=10  # Quick perf test
)
```

### Full Production Benchmark

```bash
# Comprehensive evaluation on Modal with full dataset
modal run benchmark.py::main \
  --onnx-path /data/output/smart-turn-v3.1/model.onnx \
  --dataset-path pipecat-ai/smart-turn-data-v3.1-test \
  --run-description "production_eval" \
  --perf-runs 1000 \
  --limit None
```

### CPU-Only Evaluation

When CUDA is unavailable, the benchmark automatically skips GPU tests and annotates the report with:
```
## Notes
- GPU inference: CUDAExecutionProvider not available; skipped.
- GPU end-to-end: CUDAExecutionProvider not available; skipped.
```

**Sources**: [benchmark.py:352-361](), [benchmark.py:695-699]()

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document describes the logging and monitoring infrastructure used throughout the Smart Turn training and evaluation pipeline. It covers the Python logging configuration, custom trainer callbacks for progress reporting, integration with Weights & Biases for experiment tracking, and utility functions for logging system diagnostics.

For information about benchmarking model performance, see [Benchmarking](#7.2). For training configuration and execution, see [Training Pipeline](#3).

## Logging Infrastructure

The Smart Turn project uses a centralized logging module that provides consistent formatting and output across all components. The logger is configured in [logger.py:9-19]() with a custom formatter and console handler.

### Logger Configuration

The base logger instance is named `"endpointing_training"` and uses a timestamp-based format:

```
YYYY-MM-DD HH:MM:SS - endpointing_training    | <message>
```

The logger is configured with `INFO` level by default and outputs to console via a `StreamHandler`. This logger instance is imported and used throughout the codebase, particularly in [train.py:27]() and other training scripts.

**Key characteristics:**
- **Logger name**: `endpointing_training`
- **Level**: `INFO`
- **Handler**: Console (StreamHandler)
- **Format**: Timestamp with name and message
- **Singleton pattern**: Checks for existing handlers before adding new ones to prevent duplicates

**Sources:** [logger.py:9-19]()

## ProgressLoggerCallback

The `ProgressLoggerCallback` class replaces the default `tqdm` progress bars with log-based progress reporting. This is particularly useful for cloud training environments where tqdm output may not render correctly or when logs need to be parsed programmatically.

### Architecture

```mermaid
graph TB
    subgraph "HuggingFace Trainer"
        Trainer["Trainer"]
        TrainerState["TrainerState<br/>(global_step, max_steps, epoch)"]
        TrainerControl["TrainerControl"]
    end
    
    subgraph "ProgressLoggerCallback"
        Callback["ProgressLoggerCallback"]
        LogInterval["log_interval<br/>(default: 50)"]
        StartTime["start_time<br/>(training start timestamp)"]
        LastLogStep["last_log_step<br/>(deduplication)"]
    end
    
    subgraph "Callback Hooks"
        OnTrainBegin["on_train_begin()"]
        OnStepEnd["on_step_end()"]
        OnEpochBegin["on_epoch_begin()"]
        OnEpochEnd["on_epoch_end()"]
        OnEvaluate["on_evaluate_begin/end()"]
        OnSave["on_save_begin/end()"]
        OnTrainEnd["on_train_end()"]
    end
    
    subgraph "Output"
        LogMessages["Log Messages"]
        ProgressInfo["Step Progress<br/>ETA Calculation<br/>Epoch Info"]
    end
    
    Trainer --> TrainerState
    Trainer --> Callback
    Callback --> LogInterval
    Callback --> StartTime
    Callback --> LastLogStep
    
    Callback --> OnTrainBegin
    Callback --> OnStepEnd
    Callback --> OnEpochBegin
    Callback --> OnEpochEnd
    Callback --> OnEvaluate
    Callback --> OnSave
    Callback --> OnTrainEnd
    
    OnTrainBegin --> LogMessages
    OnStepEnd --> ProgressInfo
    OnEpochBegin --> LogMessages
    OnEpochEnd --> LogMessages
    OnEvaluate --> LogMessages
    OnSave --> LogMessages
    OnTrainEnd --> LogMessages
    
    TrainerState --> OnStepEnd
    TrainerState --> OnTrainEnd
```

**Sources:** [logger.py:193-263]()

### Implementation Details

The callback is instantiated with a configurable `log_interval` (default 50 steps) and tracks training state across multiple hooks:

| Hook Method | Purpose | Key Outputs |
|-------------|---------|-------------|
| `on_train_begin` | Initialize tracking | Total steps, epochs, start time |
| `on_step_end` | Progress updates | Step count, percentage, ETA |
| `on_epoch_begin` | Epoch start notification | Current/total epoch number |
| `on_epoch_end` | Epoch completion | Completed epoch number |
| `on_evaluate_begin` | Evaluation start | Notification message |
| `on_evaluate_end` | Evaluation results | Loss, accuracy, F1 metrics |
| `on_save_begin` | Checkpoint save start | Step number |
| `on_save_end` | Checkpoint completion | Success message |
| `on_train_end` | Training completion | Total training time |

The `on_step_end` method [logger.py:208-230]() implements ETA calculation based on elapsed time and remaining steps:

```
eta_seconds = steps_remaining * (elapsed_time / current_step)
```

This provides users with real-time estimates of training completion time.

**Sources:** [logger.py:193-263](), [train.py:726-727]()

## Weights & Biases Integration

Smart Turn integrates with Weights & Biases (W&B) for comprehensive experiment tracking. The integration is initialized in the training script and logs metrics throughout the training lifecycle.

### Initialization and Configuration

W&B is initialized in [train.py:670-676]() with project-level configuration:

```python
wandb.init(
    project="speech-endpointing",
    name=run_name,
    config=CONFIG
)
```

**Required environment variable:** `WANDB_API_KEY` must be set [train.py:666-668]()

The run name follows the pattern: `{run_name_prefix}-{run_name_suffix}`, where the prefix is typically `"v3.1"` [train.py:30]().

### Metric Organization

W&B metrics are organized into namespaces using the `define_metric` API [train.py:676]():

```python
wandb_run.define_metric(name="exttest/*", step_metric="train/global_step")
```

This ensures all external test metrics (`exttest/*`) are aligned to the global training step counter for accurate comparison across experiments.

### Logged Metrics

```mermaid
graph TB
    subgraph "Training Metrics"
        TrainLoss["train/loss"]
        TrainLR["train/learning_rate"]
        TrainGlobalStep["train/global_step"]
    end
    
    subgraph "Evaluation Metrics"
        EvalLoss["eval/loss"]
        EvalAccuracy["eval/accuracy"]
        EvalPrecision["eval/precision"]
        EvalRecall["eval/recall"]
        EvalF1["eval/f1"]
        EvalConfusion["eval/true_positives<br/>eval/false_positives<br/>eval/true_negatives<br/>eval/false_negatives"]
    end
    
    subgraph "External Test Metrics"
        ExttestDataset["exttest/{dataset_name}_accuracy<br/>exttest/{dataset_name}_precision<br/>exttest/{dataset_name}_f1<br/>exttest/{dataset_name}_prob_dist"]
        ExttestLang["exttest/lang_{language}_accuracy<br/>exttest/lang_{language}_precision<br/>exttest/lang_{language}_f1"]
        ExttestMidfiller["exttest/midfiller_{type}_accuracy<br/>exttest/midfiller_{type}_metrics"]
        ExttestSummary["exttest/lowest_accuracy<br/>exttest/mean_accuracy<br/>exttest/accuracy_variance"]
    end
    
    subgraph "Final Metrics"
        FinalMetrics["final/training_accuracy<br/>final/eval_accuracy<br/>final/test_accuracy"]
    end
    
    subgraph "Weights & Biases"
        WandB["wandb.log()"]
    end
    
    TrainLoss --> WandB
    TrainLR --> WandB
    TrainGlobalStep --> WandB
    
    EvalLoss --> WandB
    EvalAccuracy --> WandB
    EvalPrecision --> WandB
    EvalRecall --> WandB
    EvalF1 --> WandB
    EvalConfusion --> WandB
    
    ExttestDataset --> WandB
    ExttestLang --> WandB
    ExttestMidfiller --> WandB
    ExttestSummary --> WandB
    
    FinalMetrics --> WandB
```

**Sources:** [train.py:462-618](), [train.py:620-638](), [train.py:641-656]()

### Metric Categories

#### Core Training Metrics

Standard training metrics are logged automatically by the HuggingFace Trainer with `report_to=["wandb"]` [train.py:702](). These include loss, learning rate, and gradient norms at intervals specified by `logging_steps` [train.py:694]().

#### Evaluation Metrics

Computed by `compute_metrics()` [train.py:620-638]() and logged during evaluation intervals:

- **Classification metrics**: Accuracy, precision, recall, F1 score
- **Confusion matrix components**: TP, FP, TN, FN
- **Distribution metrics**: Predicted positives/negatives counts

#### External Test Set Metrics

The `ExternalEvaluationCallback` [train.py:462-618]() runs comprehensive evaluation on held-out test sets during training:

- **Per-dataset metrics**: Accuracy, precision, recall, F1 for each test dataset
- **Probability distributions**: `wandb.Histogram` of prediction probabilities [train.py:486]()
- **Language-specific metrics**: Performance breakdown by language [train.py:494-500]()
- **Midfiller analysis**: Metrics for samples with mid-utterance fillers [train.py:496-497]()
- **Aggregated statistics**: Lowest accuracy, mean accuracy, variance across datasets [train.py:509-515]()

#### Final Evaluation Metrics

Logged at training completion by `final_evaluate()` [train.py:641-656](). These provide the definitive performance numbers for the trained model on training, evaluation, and test splits.

**Sources:** [train.py:462-656](), [train.py:702]()

## Logging Utility Functions

The logger module provides three utility functions for logging system diagnostics during training initialization.

### log_dependencies()

Logs all installed Python packages using `pip list` [logger.py:22-43]():

```python
subprocess.run(
    [sys.executable, "-m", "pip", "list"],
    capture_output=True,
    text=True,
    check=True
)
```

This function is called at the start of training runs [train.py:660]() to ensure reproducibility by recording the exact dependency versions used.

**Output format:**
```
--- INSTALLED PYTHON PACKAGES ---
Package              Version
-------------------- --------
torch                2.1.0
transformers         4.35.0
...
--- END DEPENDENCIES ---
```

**Sources:** [logger.py:22-43](), [train.py:660]()

### log_model_structure()

Logs comprehensive model architecture information [logger.py:46-101](). This includes:

| Information Category | Details Logged |
|---------------------|----------------|
| **Parameter Counts** | Total, trainable, non-trainable parameters |
| **Encoder Architecture** | Layer count, attention dimensions, number of heads |
| **Classifier Structure** | Layer-by-layer breakdown with input/output dimensions |
| **Attention Pooling** | Pooling layer dimensions and structure |
| **Whisper Configuration** | d_model, encoder/decoder layers, max_source_positions |

The function handles both `nn.Linear`, `nn.LayerNorm`, and other layer types, providing complete visibility into the model structure [logger.py:72-89]().

**Example output:**
```
--- MODEL STRUCTURE AND DIMENSIONS ---
Total parameters: 8,124,417
Trainable parameters: 8,124,417
Whisper Encoder Layers: 4
  Encoder embed_dim: 384, num_heads: 6

Classifier structure:
  0 Linear: 384 -> 256
  1 LayerNorm: normalized_shape=(256,)
  2 GELU
  3 Dropout
  4 Linear: 256 -> 64
  5 GELU
  6 Linear: 64 -> 1
--- END MODEL STRUCTURE ---
```

**Sources:** [logger.py:46-101](), [train.py:681]()

### log_dataset_statistics()

Logs detailed dataset statistics [logger.py:104-191](). Supports both HuggingFace datasets and the custom `OnDemandSmartTurnDataset` wrapper [logger.py:113-154]().

**Logged information:**
- Total sample count
- Dataset type (OnDemandSmartTurnDataset vs. HuggingFace Dataset)
- Class distribution (positive/negative samples and percentages)
- Language distribution (if available)
- Feature dimensions and estimated audio duration
- Other metadata columns

The function automatically detects the dataset type and accesses the underlying dataset for wrapped datasets [logger.py:113-116]():

```python
if hasattr(dataset, 'dataset'):
    underlying_dataset = dataset.dataset
```

**Example output:**
```
-- Dataset statistics: training --
  Total samples: 15,234
  Dataset type: OnDemandWhisperDataset (with on-demand preprocessing)
  Positive samples (Complete): 7,617 (50.00%)
  Negative samples (Incomplete): 7,617 (50.00%)
  Language distribution: {'eng': 8234, 'spa': 3421, 'fra': 2145, ...}
  Processed feature shape: torch.Size([80, 800])
  Estimated max duration: 8.0 seconds
```

This function is called for all dataset splits during training initialization [train.py:712-716]().

**Sources:** [logger.py:104-191](), [train.py:712-716]()

## Training Callbacks and Metrics

The training pipeline uses custom callbacks to implement comprehensive evaluation and logging beyond the standard HuggingFace Trainer capabilities.

### ExternalEvaluationCallback Architecture

```mermaid
graph TB
    subgraph "Trainer Lifecycle"
        TrainStep["Training Step"]
        EvalTrigger["Evaluation Trigger<br/>(every eval_steps)"]
        TrainerEval["Trainer.evaluate()"]
    end
    
    subgraph "ExternalEvaluationCallback"
        OnEvaluate["on_evaluate()"]
        
        subgraph "Dataset Loop"
            ForEachDataset["for dataset_name, dataset<br/>in test_datasets"]
            GetPredictions["get_predictions_and_labels()"]
            ComputeMetrics["compute_metrics()"]
        end
        
        subgraph "Category Analysis"
            ProcessLanguage["_process_category_metrics()<br/>(language)"]
            ProcessMidfiller["_process_category_metrics()<br/>(midfiller)"]
            LogLanguage["_log_category_metrics()<br/>(lang)"]
            LogMidfiller["_log_category_metrics()<br/>(midfiller)"]
        end
        
        subgraph "Aggregation"
            CalcLowest["Calculate lowest_accuracy"]
            CalcMean["Calculate mean_accuracy"]
            CalcVariance["Calculate accuracy_variance"]
        end
    end
    
    subgraph "Outputs"
        WandBMetrics["wandb.log()<br/>Per-dataset metrics<br/>Category metrics<br/>Aggregated statistics"]
        ConsoleLog["log.info()<br/>Performance summaries"]
    end
    
    TrainStep --> EvalTrigger
    EvalTrigger --> TrainerEval
    TrainerEval --> OnEvaluate
    
    OnEvaluate --> ForEachDataset
    ForEachDataset --> GetPredictions
    GetPredictions --> ComputeMetrics
    ComputeMetrics --> ProcessLanguage
    ComputeMetrics --> ProcessMidfiller
    
    ProcessLanguage --> LogLanguage
    ProcessMidfiller --> LogMidfiller
    
    ForEachDataset --> CalcLowest
    ForEachDataset --> CalcMean
    ForEachDataset --> CalcVariance
    
    ComputeMetrics --> WandBMetrics
    LogLanguage --> WandBMetrics
    LogMidfiller --> WandBMetrics
    CalcLowest --> WandBMetrics
    CalcMean --> WandBMetrics
    CalcVariance --> WandBMetrics
    
    LogLanguage --> ConsoleLog
    LogMidfiller --> ConsoleLog
    CalcLowest --> ConsoleLog
```

**Sources:** [train.py:462-618]()

### Implementation Details

The `ExternalEvaluationCallback` class [train.py:462-618]() is initialized with test datasets and a trainer reference, then added to the trainer's callback list [train.py:730-733]():

```python
trainer.add_callback(ExternalEvaluationCallback(
    test_datasets=datasets["test"],
    trainer=trainer
))
```

#### Per-Dataset Evaluation

For each test dataset, the callback:
1. Runs inference via `get_predictions_and_labels()` [train.py:475-477]()
2. Computes standard metrics via `compute_metrics()` [train.py:479]()
3. Creates probability histograms [train.py:486]()
4. Logs metrics with dataset-specific prefixes [train.py:481-492]()

#### Category-Level Analysis

Two helper methods process categorical metrics:

**`_process_category_metrics()`** [train.py:522-546]():
- Extracts category values from dataset (e.g., language, midfiller)
- Groups predictions, labels, and probabilities by category
- Handles missing columns gracefully with default values

**`_log_category_metrics()`** [train.py:548-617]():
- Computes metrics for each category
- Creates category-specific probability histograms
- Logs sample counts per category
- Calculates summary statistics (min, max, mean, std)
- Identifies best and worst performing categories

#### Aggregated Statistics

The callback computes dataset-level aggregations [train.py:502-520]():
- `exttest/lowest_accuracy`: Minimum accuracy across all test datasets
- `exttest/mean_accuracy`: Average accuracy across datasets
- `exttest/accuracy_variance`: Variance in accuracy across datasets
- `exttest/lowest_accuracy_dataset`: Name of worst-performing dataset

**Sources:** [train.py:462-618](), [train.py:730-733]()

### Metric Computation Function

The `compute_metrics()` function [train.py:620-638]() is used by both the standard Trainer and custom callbacks. It processes raw logits into binary predictions and computes comprehensive classification metrics:

**Processing steps:**
1. Apply sigmoid via `process_predictions()` [train.py:433-443]()
2. Threshold at 0.5 for binary predictions
3. Compute confusion matrix [train.py:625]()
4. Return metrics dictionary with 11 fields

**Returned metrics:**

| Metric | Description | Formula |
|--------|-------------|---------|
| `accuracy` | Overall classification accuracy | (TP + TN) / (TP + TN + FP + FN) |
| `precision` | Positive predictive value | TP / (TP + FP) |
| `recall` | True positive rate | TP / (TP + FN) |
| `f1` | Harmonic mean of precision/recall | 2 * (P * R) / (P + R) |
| `pred_positives` | Count of positive predictions | TP + FP |
| `pred_negatives` | Count of negative predictions | TN + FN |
| `true_positives` | Correct positive predictions | TP |
| `false_positives` | Incorrect positive predictions | FP |
| `true_negatives` | Correct negative predictions | TN |
| `false_negatives` | Incorrect negative predictions | FN |

All metrics use `zero_division="warn"` to handle edge cases [train.py:629-631]().

**Sources:** [train.py:620-638](), [train.py:433-443]()

## Training Configuration Integration

The logging and monitoring systems integrate with training configuration from the `CONFIG` dictionary [train.py:29-49]().

### Relevant Configuration Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `logging_steps` | 100 | Frequency of metric logging to W&B |
| `eval_steps` | 500 | Frequency of evaluation and callback execution |
| `save_steps` | 500 | Frequency of checkpoint saves |
| `run_name_prefix` | "v3.1" | Prefix for W&B run names |

The `ProgressLoggerCallback` uses its own `log_interval` parameter (50 steps by default) which is independent of the Trainer's `logging_steps` [train.py:726]().

**Sources:** [train.py:29-49](), [train.py:694](), [train.py:726]()

## Log Output Locations

### Console Output

All log messages from the `log` logger instance appear on console/stdout with timestamps. This includes:
- Dependency listings
- Model structure information
- Dataset statistics
- Training progress updates
- Evaluation summaries
- Error messages and warnings

### Weights & Biases Dashboard

Metrics are accessible through the W&B web interface at:
- **Project**: `speech-endpointing`
- **Run naming**: `{run_name_prefix}-{run_name_suffix}`

The dashboard provides:
- Real-time metric plots
- Probability distribution histograms
- System metrics (GPU/CPU usage, memory)
- Hyperparameter tracking
- Model checkpoints (if configured)

### Training Output Directory

The Trainer saves checkpoints and logs to the output directory specified in `TrainingArguments.output_dir` [train.py:686](), which defaults to `/data/output/{run_name}`. This directory contains:
- Model checkpoints (every `save_steps`)
- Final model files
- Trainer state JSON
- Training arguments JSON

**Sources:** [train.py:686](), [train.py:702]()

## Error Handling

The logging utilities include error handling for common failure scenarios:

- **`log_dependencies()`**: Catches `CalledProcessError` and general exceptions when running `pip list` [logger.py:37-41]()
- **`log_dataset_statistics()`**: Handles missing columns, unknown dataset types, and feature extraction failures [logger.py:153-154]()
- **`process_predictions()`**: Validates for NaN and non-finite values in logits before processing [train.py:437-438]()

All errors are logged using the standard logger, ensuring visibility even when specific logging operations fail.

**Sources:** [logger.py:37-41](), [logger.py:153-154](), [train.py:437-438]()