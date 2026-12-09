<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 4 Models and Configuration · fetched 2026-12-09 -->

# Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/README.md](models/README.md)
- [models/manbo_voice_model.onnx](models/manbo_voice_model.onnx)
- [models/model_info.json](models/model_info.json)

</details>



This section provides an overview of the ONNX model assets used in the `onnx-wakeword` project, the configuration system that manages them, and the pre-trained models provided in the repository. The system is designed to be modular, allowing for easy swapping of wake word models without changing the underlying inference engine code.

## Model Asset Architecture

The project utilizes a two-stage ONNX inference pipeline. All models and their metadata reside within the `models/` directory [models/README.md:1-3]().

1.  **Shared Feature Extractor**: `melspectrogram.onnx` is a universal module that converts raw PCM audio into Mel spectrogram features [models/README.md:5-7]().
2.  **Wake Word Classifiers**: Specific models (e.g., `manbo.onnx`) that process the Mel features to detect specific wake words.

### System Configuration Flow

The following diagram illustrates how the configuration file maps to the runtime engine and the physical model files.

**Configuration Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WW["Wake Word: '曼波'"]
    end

    subgraph "Configuration (Code Entity Space)"
        JSON["model_info.json"]
        M_FILE["'model_file': 'manbo.onnx'"]
        M_TYPE["'model_type': 'dscnn'"]
        EMB["'emb_frames': 1"]
    end

    subgraph "Filesystem"
        ONNX["/models/manbo.onnx"]
    end

    WW --> JSON
    JSON --> M_FILE
    JSON --> M_TYPE
    JSON --> EMB
    M_FILE -.-> ONNX
```
Sources: [models/model_info.json:1-8](), [models/README.md:16-23]()

---

## Configuration Manifest (`model_info.json`)

The `model_info.json` file serves as the central manifest for the inference engine. It defines whether the system is running in single-model or multi-model mode and specifies critical hyperparameters required for the input tensors.

*   **`model_type`**: Defines the architecture (e.g., `dscnn`) [models/model_info.json:2]().
*   **`mel_time`**: The temporal dimension of the Mel spectrogram input [models/model_info.json:3]().
*   **`emb_frames`**: A training-specific parameter that must match the model's expected input window; incorrect values prevent recognition [models/README.md:61-64]().

For detailed field definitions and ZIP bundle loading, see **[model_info.json Schema](#4.1)**.

---

## Pre-trained Models

The repository includes several production-ready models based on the **v9.x architecture**, which features a Depthwise Separable CNN (DS-CNN) backbone with skip connections [models/manbo_voice_model.onnx:64]().

### Available Models
| Wake Word | Filename | Version | Key Characteristic |
| :--- | :--- | :--- | :--- |
| 曼波 (Manbo) | `manbo.onnx` | v9.3 | Standard optimized model [models/README.md:43]() |
| 曼波 (Voice) | `manbo_voice_model.onnx` | v9.3-voice | 17% lower false triggers via human recording weights [models/README.md:50]() |
| 你好电脑 | `nihaodiannao.onnx` | v9.3 | High accuracy for "Hello Computer" [models/README.md:45]() |

### Model Versioning
The project follows a versioned evolution for its architectures:
*   **v9.3**: Current stable; optimized for false-alarm rates and timbre coverage [models/README.md:56]().
*   **v9.0**: Introduction of the new generation architecture [models/README.md:59]().

For internal architecture details and training history, see **[Pre-trained Wake Word Models](#4.2)**.

---

## Model Deployment and Loading

The system supports both local file loading and compressed ZIP bundles (primarily used in the Web implementation).

**Model Loading Sequence**
```mermaid
sequenceDiagram
    participant App as "Application/Engine"
    participant Manifest as "model_info.json"
    participant Loader as "Model Loader"
    participant ONNX as "ONNX Runtime"

    App->>Manifest: Parse config
    Manifest-->>App: Return model_file & emb_frames
    App->>Loader: Request manbo.onnx
    Loader->>ONNX: Initialize Session(model_bytes)
    ONNX-->>App: Ready for Inference
```
Sources: [models/README.md:9-35](), [models/model_info.json:1-8]()

### Key Deployment Rules:
*   **Parameter Alignment**: The `emb_frames` and `cons_frames` values in `model_info.json` must strictly match the `config.json` generated during the training of that specific `.onnx` file [models/README.md:61-64]().
*   **Multi-Model Support**: The manifest can define an array of models, allowing the engine to scan for multiple wake words simultaneously [models/README.md:27-35]().

---

