<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 2 Model Architecture · fetched 2026-11-25 -->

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

