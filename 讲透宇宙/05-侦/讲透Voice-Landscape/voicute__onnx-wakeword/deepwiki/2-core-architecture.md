<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java](android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java)
- [web/wakeword.js](web/wakeword.js)

</details>



The `onnx-wakeword` system employs a unified inference pipeline designed for cross-platform consistency. The architecture transitions from raw audio capture to a two-stage ONNX-based neural network, followed by a multi-layered detection logic to minimize false positives.

### System Data Flow

The following diagram illustrates the transformation of data from the hardware microphone through the various software entities across the shared pipeline.

**Diagram: Audio to Detection Data Flow**
```mermaid
graph TD
    subgraph "Audio Capture Space"
        A["Microphone (PCM 16kHz)"] --> B["Ring Buffer / AudioRecord"]
        B --> C["Audio Chunk (1600 samples)"]
    [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:37-43]()
    end

    subgraph "Neural Inference Space (ONNX)"
        C --> D["melspectrogram.onnx"]
        D --> E["Mel Spectrogram Features"]
        E --> F["Classifier ONNX (DS-CNN/TCN/NWW)"]
        F --> G["Raw Probabilities (Sigmoid/Softmax)"]
    [web/wakeword.js:121-155]()
    end

    subgraph "Detection Logic Space"
        G --> H["L1: Consecutive Frames"]
        H --> I["L2: Peak-to-Background"]
        I --> J["L5: Energy Jump Ratio"]
        J --> K["Final Wake Word Trigger"]
    [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:1-50]()
    end
```
**Sources:** [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:30-153](), [web/wakeword.js:1-50](), [README.md:39-44]()

---

### Shared Pipeline Stages

The pipeline is standardized across Android, Web, and Python implementations to ensure that a model trained once behaves identically on all targets.

| Stage | Responsibility | Primary Code Entities |
|:---|:---|:---|
| **Audio Capture** | High-frequency sampling (16kHz), buffering, and windowing. | `AudioCapture.java`, `wakeword.js` |
| **Feature Extraction** | Converting PCM audio into a log-Mel spectrogram using `melspectrogram.onnx`. | `melSession` in `WakeWordEngine.java` / `wakeword.js` |
| **Classification** | Processing spectrogram frames to output a probability score (0.0 - 1.0). | `ModelSlot` (Android), `models` array (Web) |
| **Detection Logic** | Applying L1–L5 filters to the raw probability stream to confirm a trigger. | `DetectionLogic.java`, `detection_logic.py` |

#### 1. Audio Processing Pipeline
The engine requires 16 kHz mono PCM audio. It uses a sliding window approach defined by `MEL_HOP` (160 samples/10ms) and `MEL_WIN` (400 samples/25ms) [web/wakeword.js:20-21](). A ring buffer ensures that sufficient history is available for the spectrogram model, which typically requires a window of ~1 second of audio (defined by `mel_time` or `emb_frames`) [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:84-97]().

For details, see [Audio Processing Pipeline](#2.1).

#### 2. Inference Engine
The system supports multiple model architectures, including **DS-CNN**, **TCN**, and **NWW** [README.md:26-28](). In multi-model configurations, the engine computes the Mel spectrogram once and then executes multiple classifier sessions. To prevent "cold-start" false triggers during hardware initialization, a `STARTUP_SKIP_MS` (typically 3000ms) guard is implemented [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:121-122]().

For details, see [Inference Engine](#2.2).

#### 3. Detection Logic (L1–L5 Filtering)
To achieve production-grade reliability, raw probabilities are passed through five sequential filtering layers. This logic is shared across all platforms to maintain parity in False Alarm rates [README.md:140-155]().

**Diagram: Detection Logic Layering (L1-L5)**
```mermaid
flowchart LR
    Prob["Raw Probability"] --> L1["L1: Frame Counter"]
    L1 --> L2["L2: Silence Filter"]
    L2 --> L3["L3: Cooldown"]
    L3 --> L4["L4: Burst Block"]
    L4 --> L5["L5: Energy Jump"]
    L5 --> Final["Trigger Callback"]

    style L1 stroke-dasharray: 5 5
    style L5 stroke-width: 2px
```
**Sources:** [web/wakeword.js:9-16](), [README_EN.md:157-167]()

For details, see [Detection Logic (L1–L5 Filtering)](#2.3).

---

### Configuration Manifest (`model_info.json`)
The behavior of the core architecture is governed by a JSON manifest. This file determines the model type, the required input window size (`mel_time`), and whether the engine should run in `multi_model` or `multi_class` mode [README.md:50-73]().

**Sources:** [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:138-171](), [web/wakeword.js:84-115]()

---

