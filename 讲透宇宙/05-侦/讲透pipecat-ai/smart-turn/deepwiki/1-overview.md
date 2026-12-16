<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 1 Overview · fetched 2026-11-25 -->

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

