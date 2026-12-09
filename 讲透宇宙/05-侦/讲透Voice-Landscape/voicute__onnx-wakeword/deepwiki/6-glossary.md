<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 6 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java](android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java)
- [models/README.md](models/README.md)
- [models/manbo_voice_model.onnx](models/manbo_voice_model.onnx)
- [models/model_info.json](models/model_info.json)
- [python/detection_logic.py](python/detection_logic.py)
- [web/wakeword.js](web/wakeword.js)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `onnx-wakeword` codebase. It serves as a reference for understanding the multi-platform inference pipeline, the detection filtering logic, and model configuration schemas.

## Core Terminology

### KWS (Keyword Spotting)
The task of identifying specific spoken phrases (wake words) within a continuous stream of audio while ignoring all other speech and noise. In this repository, KWS is performed locally using ONNX or TFLite models [README.md:1-10]().

### Mel Spectrogram
A representation of the short-term power spectrum of sound, based on a linear transformation of the log power spectrum on a nonlinear mel scale of frequency.
*   **Implementation**: Computed via `melspectrogram.onnx`, which transforms raw PCM audio into a feature map [README.md:39-42]().
*   **Parameters**: Uses `MEL_HOP=160` (10ms), `MEL_WIN=400` (25ms), and `N_MELS=32` [web/wakeword.js:20-21](), [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:40-43]().

### DS-CNN (Depthwise Separable Convolutional Neural Network)
An efficient neural network architecture that factorizes standard convolutions into depthwise and pointwise convolutions.
*   **Role**: Used as the primary backbone for many wake word models in this repository [README.md:52-59]().
*   **Code Pointer**: Identified by the `model_type: "dscnn"` flag in the manifest [models/model_info.json:2-3]().

### TCN (Temporal Convolutional Network)
A type of neural network architecture that uses causal, dilated convolutions to model long-range temporal dependencies in audio sequences.
*   **Code Pointer**: Supported in both Android and Web implementations [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:46-47](), [web/wakeword.js:95-96]().

---

## Detection Pipeline (L1–L5)

The engine employs a five-layer filtering system to minimize False Alarms (FA) while maintaining High Detection Rates.

| Term | Definition | Code Implementation |
| :--- | :--- | :--- |
| **L1 (Consecutive)** | Filters transient noise by requiring the model to output a high probability for $N$ consecutive frames. | [python/detection_logic.py:62-68](), [web/wakeword.js:36-52]() |
| **L2 (Peak/BG)** | Compares the current probability peak against a running background mean (`bg`) to filter model hallucinations. | [python/detection_logic.py:70-73](), [web/wakeword.js:36-52]() |
| **L3 (Cooldown)** | Enforces a minimum time interval (default 1500ms) between detections to prevent double-triggering. | [python/detection_logic.py:74-75](), [web/wakeword.js:36-52]() |
| **L4 (Burst)** | Blocks detection for a period (e.g., 5s) if too many triggers occur in a short window (e.g., 3 triggers in 3s). | [python/detection_logic.py:92-100](), [web/wakeword.js:36-52]() |
| **L5 (Energy Jump)** | Analyzes the Root Mean Square (RMS) energy before and after a detection to distinguish human voice from background music. | [python/detection_logic.py:79-90](), [README_EN.md:171-179]() |

### Data Flow: Natural Language to Code Logic
This diagram bridges the conceptual "False Trigger Prevention" to the specific classes and methods that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Too many double triggers'"]
        B["'TV/Music causes false alarms'"]
        C["'Static noise triggers it'"]
    end

    subgraph "Code Entity Space"
        A --> L3["DetectionLogic.evaluate() (L3 Cooldown)"]
        B --> L5["DetectionLogic.evaluate() (L5 Energy Jump)"]
        C --> L2["DetectionLogic.bg (Background EMA)"]
    end

    L3 --- [python/detection_logic.py:74-75]
    L5 --- [python/detection_logic.py:79-90]
    L2 --- [python/detection_logic.py:43-43]
```
Sources: [python/detection_logic.py:14-105](), [web/wakeword.js:34-52](), [README_EN.md:157-179]()

---

## Configuration & Assets

### model_info.json
The manifest file that describes the model architecture, files, and wake word labels.
*   `mel_time`: The number of mel frames the classifier expects as input (e.g., 98 frames) [README.md:53-53]().
*   `cons_frames`: The L1 threshold for consecutive high-probability frames [models/model_info.json:6-6]().
*   `multi_model`: Boolean indicating if the manifest contains multiple classifier models sharing a single Mel front-end [README.md:54-54]().

### melspectrogram.onnx
A universal ONNX model provided in the repository that performs the Audio-to-Mel conversion. It is shared across all wake word models to save computation [README.md:39-42](), [models/README.md:7-8]().

### STARTUP_SKIP_MS
A safety delay (default 3000ms) applied when the engine starts to avoid False Positives (FP) caused by audio buffer initialization or "cold-start" noise [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:122-122]().

---

## Architecture Overview

### Shared Inference Pipeline
Across all platforms (Web, Android, Python), the engine follows a strict sequence:
1.  **Audio Capture**: 16kHz PCM mono audio.
2.  **Mel Extraction**: `melspectrogram.run()` converts time-domain samples to frequency-domain mel features.
3.  **Classification**: The wake-word-specific ONNX model processes the mel features.
4.  **Normalization**: Sigmoid outputs are converted to a pseudo-softmax across multiple models to determine the most likely keyword [web/wakeword.js:146-154]().

```mermaid
graph LR
    subgraph "Hardware/OS"
        Mic["Microphone (16kHz PCM)"]
    end

    subgraph "WakeWordEngine"
        Mel["melspectrogram.onnx"]
        Cls["Classifier (.onnx)"]
        Logic["DetectionLogic (L1-L5)"]
    end

    Mic --> Mel
    Mel --> Cls
    Cls --> Logic
    Logic --> Result["Callback(word, prob)"]

    style Mel stroke-dasharray: 5 5
    style Cls stroke-dasharray: 5 5
```
Sources: [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:30-65](), [web/wakeword.js:121-154](), [README.md:87-93]()

---

## Performance Metrics

*   **FA/h (False Alarms per Hour)**: The primary metric for measuring model quality. Evaluated using `bench_fa.py` against datasets like AISHELL-1.
*   **Inference Latency**: The time taken for one full cycle (Mel + Classifier). On ESP32, this is targeted at < 50ms.
*   **Model Size**: Total footprint of the `.onnx` or `.tflite` file, typically < 130KB for standard models [README.md:6-6]().