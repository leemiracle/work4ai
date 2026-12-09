# Page: Project Overview

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/README.md](android/README.md)
- [android/app/build.gradle](android/app/build.gradle)
- [python/README.md](python/README.md)
- [web/README.md](web/README.md)

</details>



The `onnx-wakeword` project provides a cross-platform, high-performance solution for **offline wake word detection** and Keyword Spotting (KWS). It enables developers to deploy custom wake word models—with footprints as small as 130KB—across Web browsers, Android devices, Python environments (Linux/macOS/Windows), and ESP32 microcontrollers [README.md:1-10]().

The system is designed to run entirely on the edge, ensuring user privacy by never uploading audio data to the cloud [README_EN.md:5-6](). It utilizes the ONNX Runtime for standardized inference across platforms and incorporates a sophisticated five-layer detection logic to minimize false triggers [README.md:140-151]().

## Core Concepts

The engine operates on a multi-stage pipeline that transforms raw audio into a probability score for specific keywords.

### System Architecture
The following diagram illustrates the relationship between the shared architectural components and the specific code entities across the repository.

**Diagram: Inference Pipeline and Code Entities**
```mermaid
graph LR
    subgraph "Audio Source"
        A["Microphone/PCM"]
    end

    subgraph "Feature Extraction"
        B["melspectrogram.onnx"]
        C["Mel Spectrogram"]
    end

    subgraph "Classification"
        D["Classifier ONNX"]
        E["Probability Stream"]
    end

    subgraph "Filtering Logic"
        F["DetectionLogic.java / detection_logic.py / wakeword.js"]
    end

    A -->|"16kHz Mono"| B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|"onDetect Callback"| G["Application Logic"]

    style B stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
Sources: [README.md:39-44](), [android/README.md:26-33](), [web/README.md:51-56]()

### Key Design Principles
1.  **Lightweight Inference**: Models are optimized for edge devices, typically staying under 130KB [README.md:6]().
2.  **Cross-Platform Consistency**: The core logic (Mel spectrogram extraction and multi-layer filtering) is ported across Java, JavaScript, Python, and C [README_EN.md:95-102]().
3.  **False-Trigger Prevention (L1–L5)**: A specialized five-layer pipeline filters out transient noise, continuous background music, and model "hallucinations" [README_EN.md:157-167]().

## Supported Platforms

The project is organized into platform-specific SDKs, each providing a native entry point while maintaining a consistent API surface.

| Platform | SDK Entry Point | Runtime Engine |
| :--- | :--- | :--- |
| **Android** | `WakeWordEngine.java` | ONNX Runtime Android [android/README.md:26-33]() |
| **Web** | `wakeword.js` | ONNX Runtime Web [web/README.md:7-12]() |
| **Python** | `wakeword_engine.py` | ONNX Runtime (Python) [python/README.md:13-17]() |
| **ESP32** | `recognizer.h` | TFLite Micro [README_EN.md:102]() |

For detailed setup instructions for each platform, see **[Getting Started](#1.1)**.

## Repository Organization

The repository is structured to separate platform implementations from model assets.

**Diagram: Codebase Structure**
```mermaid
graph TD
    Root["onnx-wakeword/"]
    
    Root --> D1["android/"]
    Root --> D2["web/"]
    Root --> D3["python/"]
    Root --> D4["esp32/"]
    Root --> D5["models/"]

    D1 --> F1["WakeWordEngine.java"]
    D1 --> F2["DetectionLogic.java"]
    
    D2 --> F3["wakeword.js"]
    
    D3 --> F4["wakeword_engine.py"]
    D3 --> F5["mic_test.py"]

    D5 --> F6["model_info.json"]
    D5 --> F7["melspectrogram.onnx"]
```
Sources: [README.md:75-84](), [android/README.md:26-33]()

*   **`android/`**: Contains a complete Android Studio project using `onnxruntime-android` [android/README.md:1-8]().
*   **`web/`**: Provides a browser-based SDK with support for `ort.min.js` and ZIP-compressed model loading [web/README.md:7-15]().
*   **`python/`**: Includes the Python SDK and benchmarking tools like `bench_fa.py` for evaluating false alarm rates [python/README.md:1-3, 63-68]().
*   **`esp32/`**: Implementation for ESP32-S3/P4 using TFLite Micro [README_EN.md:91]().
*   **`models/`**: Central location for the `model_info.json` manifest and ONNX model files [README.md:46-48]().

For a deep dive into the directory layout and file purposes, see **[Repository Structure](#1.2)**.

## Model Configuration

All platforms rely on a standardized `model_info.json` file to describe the model architecture and keyword parameters. This allows the engine to dynamically adapt to different models (e.g., `dscnn` or `tcn`) and multi-keyword configurations [README.md:49-73]().

```json
{
  "model_type": "dscnn",
  "mel_time": 98,
  "multi_model": true,
  "models": [
    {"wake_word": "manbo", "model_file": "manbo.onnx", "cons_frames": 3}
  ]
}
```
Sources: [README.md:49-59](), [web/README.md:105-116]()

---
**Next Steps:**
*   **[Getting Started](#1.1)**: Set up your environment and run the demos.
*   **[Repository Structure](#1.2)**: Understand the codebase organization in detail.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/README.md](android/README.md)
- [android/app/build.gradle](android/app/build.gradle)
- [android/app/src/main/res/values/themes.xml](android/app/src/main/res/values/themes.xml)
- [esp32/README.md](esp32/README.md)
- [python/README.md](python/README.md)
- [web/README.md](web/README.md)
- [web/run.bat](web/run.bat)
- [web/run.sh](web/run.sh)

</details>



This page provides step-by-step instructions for setting up and running the **onnx-wakeword** engine across various platforms. The project is designed to provide a unified inference experience using ONNX Runtime (or TFLite for resource-constrained environments), ensuring that the same model logic applies whether you are developing for the web, mobile, or embedded systems.

## Overview of Platform Setup

The repository is structured to support four primary environments. Each environment implements the same three-stage pipeline: audio capture, Mel spectrogram feature extraction, and classification with L1-L5 detection logic.

### Cross-Platform Data Flow
The following diagram illustrates how the system transitions from raw audio to a detected wake word across the different implementations.

**Wake Word Detection Pipeline**
```mermaid
graph TD
    subgraph "Audio Source"
        A["Microphone / PCM Stream"]
    end

    subgraph "Core Engine (Code Entity Space)"
        B["AudioCapture / AudioContext"]
        C["melspectrogram.onnx"]
        D["WakeWordEngine / VoicuteWakeWord"]
        E["DetectionLogic / L1-L5 Layers"]
    end

    A --> B
    B -- "16kHz Mono PCM" --> C
    C -- "Log-Mel Features" --> D
    D -- "Probability Scores" --> E
    E -- "Threshold Check" --> F["onDetect Callback"]

    style B stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
**Sources:** [web/wakeword.js:1-100](), [android/README.md:26-34](), [python/wakeword_engine.py:1-30]()

---

## Web (Browser) Implementation

The Web SDK allows for local, private wake word detection using `onnxruntime-web`. It supports loading models directly from URLs or compressed ZIP packages.

### Quick Start
1.  **Dependencies**: Include `ort.min.js` and `jszip.min.js` via CDN [web/README.md:7-10]().
2.  **Initialization**: Use `VoicuteWakeWord.create()` to instantiate the engine [web/README.md:12]().
3.  **Loading**: Provide the paths to `model_info.json` and `melspectrogram.onnx` [web/README.md:15]().
4.  **Serving**: Due to browser security (COEP/COOP headers for WASM), the demo must be served over HTTP. Use the provided scripts:
    *   **Windows**: Run `web/run.bat` [web/run.bat:1-7]().
    *   **Linux/macOS**: Run `web/run.sh` [web/run.sh:1-7]().

### Web API Usage
| Function | Description |
| :--- | :--- |
| `engine.load(infoUrl, melUrl)` | Loads configuration and the Mel feature extractor [web/README.md:32-37](). |
| `engine.start(onDetect)` | Starts microphone capture and inference loop [web/README.md:51-55](). |
| `engine.setL1(bool)` | Toggles Continuous Frame Filtering [web/README.md:76](). |

**Sources:** [web/README.md:1-117](), [web/run.bat:1-7](), [web/run.sh:1-7]()

---

## Android Implementation

The Android demo is a complete Android Studio project located in the `android/` directory.

### Setup Instructions
1.  **Model Placement**: Copy your `.onnx` models and the `model_info.json` manifest into `app/src/main/assets/` [android/README.md:7]().
2.  **Build Configuration**: The `build.gradle` is configured to use `onnxruntime-android` and ensures that `.onnx` files are not compressed in the APK [android/app/build.gradle:30-36]().
3.  **Permissions**: The app requires microphone access (Record Audio).

### Key Classes
| Class | Role |
| :--- | :--- |
| `AudioCapture.java` | Manages `AudioRecord` and a lock-free ring buffer [android/README.md:32](). |
| `WakeWordEngine.java` | Handles ONNX session management and feature extraction [android/README.md:30](). |
| `DetectionLogic.java` | Implements the L1-L5 filtering state machine [android/README.md:31](). |

**Sources:** [android/README.md:1-57](), [android/app/build.gradle:1-38]()

---

## Python / Linux Implementation

The Python SDK is ideal for desktop applications or server-side processing. It supports `onnxruntime` for standard x86/x64 systems and a TFLite fallback for 32-bit ARM (e.g., Raspberry Pi).

### Installation
```bash
pip install onnxruntime numpy sounddevice
```
[python/README.md:7-9]()

### Running the Demo
The `mic_test.py` script provides a CLI for real-time testing:
*   **High Sensitivity**: `python mic_test.py` (L1 only) [python/README.md:31-32]().
*   **High Precision**: `python mic_test.py --all` (L1-L5 enabled) [python/README.md:34-35]().

**Sources:** [python/README.md:1-88]()

---

## ESP32 / Embedded Implementation

For microcontrollers like the ESP32-S3 or ESP32-P4, the project recommends using **TFLite Micro** instead of ONNX Runtime due to better vendor support [esp32/README.md:1-3]().

### Deployment Workflow
1.  **Conversion**: Convert ONNX models to TFLite using `onnx2tf` [esp32/README.md:9-11]().
2.  **Implementation**: Follow the standard pipeline (Mel -> Embedding -> Classifier).
3.  **Performance**: Expect inference times under 50ms on an ESP32-S3 with a memory footprint below 500KB [esp32/README.md:28-32]().

**Sources:** [esp32/README.md:1-40]()

---

## Configuring Detection Layers (L1-L5)

All platforms share a multi-layered filtering system to prevent false triggers. When getting started, it is recommended to enable layers incrementally.

**System Configuration Logic**
```mermaid
graph LR
    subgraph "Logic Layers (Code Entity Space)"
        L1["L1: Continuous Frames"]
        L3["L3: Cooldown"]
        L5["L5: Energy Jump"]
        L2["L2: Peak-to-Background"]
        L4["L4: Burst Block"]
    end

    Start((Start)) --> L1
    L1 -- "If double-triggering" --> L3
    L3 -- "If noisy environment" --> L5
    L5 -- "If model hallucination" --> L2
    L2 -- "If echo/feedback" --> L4

    style L1 stroke-width:4px
```

### Layer Recommendations
| Layer | Name | Recommended | Purpose |
| :---: | :--- | :--- | :--- |
| **L1** | Continuous Frames | **Always On** | Filters transient noise like keyboard clicks [web/README.md:95](). |
| **L3** | Cooldown | Recommended | Prevents multiple triggers for one utterance (1.5s default) [web/README.md:96](). |
| **L5** | Energy Jump | Optional | Prevents triggers from background music or video [web/README.md:97](). |

**Sources:** [web/README.md:91-103](), [android/README.md:37-47](), [python/README.md:43-53]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/app/src/main/assets/.gitignore](android/app/src/main/assets/.gitignore)
- [models/.gitignore](models/.gitignore)

</details>



The `onnx-wakeword` repository is organized to provide a cross-platform, offline wake word inference engine. The structure facilitates code sharing for the core detection logic while providing platform-specific implementations for audio capture and ONNX runtime integration across Web, Android, Python, and Embedded systems [README.md:75-84]().

## Top-Level Directory Layout

The repository is divided into several primary directories, each targeting a specific runtime environment or asset management role.

| Directory | Purpose | Key Technologies |
|:---|:---|:---|
| `android/` | Android SDK and Demo App | Java, ONNX Runtime (Java), AudioRecord |
| `web/` | Browser-based Implementation | JavaScript, ONNX Runtime Web, Web Audio API |
| `python/` | Desktop/Linux Implementation | Python, ONNX Runtime, PyAudio/SoundDevice |
| `esp32/` | Embedded Implementation | C, TFLite Micro, ESP-IDF |
| `models/` | Model Assets & Configuration | ONNX, JSON, TFLite |

Sources: [README.md:75-84](), [README_EN.md:84-93]()

## Platform Implementations

Each platform directory contains a complete implementation of the inference pipeline: capturing audio, processing it through a Mel spectrogram model, and running a classifier.

### 1. Android (`android/`)
The Android implementation provides a high-performance Java wrapper for the ONNX Runtime.
*   **Core Engine**: `WakeWordEngine.java` serves as the primary entry point [README.md:90](). It manages the lifecycle of the ONNX sessions and coordinates audio processing.
*   **Audio Capture**: Utilizes `AudioRecord` to pull 16kHz PCM data into a lock-free ring buffer.
*   **Inference**: Processes audio chunks via `engine.process(audioChunk)` which returns a `DetectionResult` [README.md:135-138]().

### 2. Web (`web/`)
The Web implementation enables wake word detection directly in the browser using ONNX Runtime Web (`ort.min.js`).
*   **API**: The main interface is `wakeword.js`, which exposes the `VoicuteWakeWord` class [README.md:91]().
*   **Data Flow**: Audio is captured via the Web Audio API and passed to the engine. It supports loading models from local paths, URLs, or ZIP bundles [README.md:100-102]().
*   **UI**: Includes a demonstration interface (`index.html`) with a false-trigger prevention panel for real-time tuning [README_EN.md:23-27]().

### 3. Python / Linux (`python/`)
This directory provides the SDK for desktop environments and Raspberry Pi.
*   **Engine**: `wakeword_engine.py` contains the `WakeWordEngine` class [README.md:92]().
*   **CLI Tools**: `mic_test.py` is provided for rapid microphone testing and debugging of the L1–L5 detection layers [README.md:117-119]().
*   **Dependencies**: Relies on `onnxruntime`, `numpy`, and `pyaudio` or `sounddevice` [README.md:113](), [README_EN.md:123]().

### 4. ESP32 (`esp32/`)
Targets microcontrollers like ESP32-S3 and ESP32-P4.
*   **Runtime**: Primarily uses TFLite Micro (via `onnx2tf` conversion) due to resource constraints [README_EN.md:91]().
*   **Interface**: Defined in `recognizer.h` via `recognizer_start()` [README_EN.md:102]().

Sources: [README.md:87-140](), [README_EN.md:95-155]()

## Core Logic and Data Flow

The system follows a three-stage pipeline across all platforms: Audio Capture → Feature Extraction → Classification → Post-Processing.

### System Architecture Diagram
This diagram maps the natural language concepts of the pipeline to the specific code entities found across the repository.

```mermaid
graph TD
    subgraph "Audio Source"
        A1["Mic / PCM Stream"]
    end

    subgraph "Feature Extraction (Shared ONNX)"
        B1["melspectrogram.onnx"]
    end

    subgraph "Classifier (Platform SDKs)"
        C1["WakeWordEngine (Python/Java)"]
        C2["VoicuteWakeWord (JS)"]
        C3["Classifier ONNX Model"]
    end

    subgraph "Post-Processing (L1-L5 Logic)"
        D1["DetectionLogic / wakeword.js"]
    end

    A1 -->|16kHz PCM| B1
    B1 -->|Mel Spectrogram| C1
    B1 -->|Mel Spectrogram| C2
    C1 --> C3
    C2 --> C3
    C3 -->|Probability| D1
    D1 -->|Final Event| E1["Callback(word, prob)"]
```
Sources: [README.md:39-42](), [README.md:104](), [README_EN.md:48-51]()

## Model and Configuration (`models/`)

The `models/` directory (and the `assets/` folder in Android) stores the neural network weights and metadata.
*   **Required Files**: Every deployment requires `melspectrogram.onnx` (shared) and a specific classifier model (e.g., `dscnn_multiscale_manbo.onnx`) [README.md:39-42]().
*   **Manifest**: `model_info.json` defines the model architecture (`dscnn` or `tcn`), the required Mel frames (`mel_time`), and the specific wake words to detect [README.md:50-59](), [README_EN.md:159]().

### Configuration Mapping
This diagram shows how the `model_info.json` configuration entity drives the instantiation of code objects.

```mermaid
graph LR
    subgraph "model_info.json"
        M1["model_type: 'dscnn'"]
        M2["mel_time: 98"]
        M3["models: []"]
    end

    subgraph "Code Entities"
        E1["WakeWordEngine.load()"]
        E2["Inference Session"]
        E3["Detection Thresholds"]
    end

    M1 -->|Determines Architecture| E2
    M2 -->|Sets Buffer Size| E1
    M3 -->|Configures Word List| E3
```
Sources: [README.md:50-59](), [README.md:102](), [README_EN.md:59-67]()

## Detection Layers (L1–L5)

The repository implements a standardized 5-layer filtering system to prevent false triggers [README.md:140-152]().

| Layer | Code Entity / Constant | Purpose |
|:---|:---|:---|
| **L1** | `cons_frames` | Filters transient noise via consecutive frame requirements [README.md:56](). |
| **L2** | `Peak/Background` | Prevents hallucination in quiet environments [README_EN.md:164](). |
| **L3** | `Cooldown` | Prevents double-triggering of the same phrase [README.md:147](). |
| **L4** | `Burst Block` | Prevents loops caused by speaker feedback [README.md:150](). |
| **L5** | `Energy Jump` | Distinguishes human voice from background music/video [README_EN.md:171-179](). |

Sources: [README.md:140-152](), [README_EN.md:157-180]()

---

# Page: Core Architecture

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

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/java/com/voicute/wakeword/AudioCapture.java](android/app/src/main/java/com/voicute/wakeword/AudioCapture.java)
- [android/app/src/main/java/com/voicute/wakeword/MainActivity.java](android/app/src/main/java/com/voicute/wakeword/MainActivity.java)
- [web/wakeword.js](web/wakeword.js)

</details>



The audio processing pipeline is responsible for transforming raw analog signals into a format suitable for neural network inference. This involves high-frequency sampling, circular buffering, and the extraction of Mel-frequency cepstral coefficients (MFCCs) via a Mel spectrogram model. The pipeline is designed for low-latency, real-time operation across Web, Android, and Python platforms.

## Pipeline Overview

The pipeline follows a strict data flow to ensure consistency between training and inference:
1.  **Capture**: 16 kHz Mono PCM audio is captured from the hardware.
2.  **Buffering**: Audio is stored in a lock-free ring buffer to decouple capture from inference.
3.  **Windowing**: A sliding window of audio is extracted based on `MEL_WIN` and `MEL_HOP`.
4.  **Feature Extraction**: The audio window is fed into `melspectrogram.onnx` to produce a Mel spectrogram.
5.  **Normalization**: Spectrogram values are scaled and shifted before being passed to the classifier.

### Data Flow Diagram

The following diagram illustrates the transition from raw audio capture to the feature extraction stage.

"Audio Capture to Feature Extraction"
```mermaid
graph TD
    subgraph "Hardware Layer"
        MIC["Microphone"]
    end

    subgraph "Audio Processing (Code Space)"
        AC["AudioCapture.java / wakeword.js"]
        RB[("ringBuffer (short[] / Float32Array)")]
        RC["readChunk() / subarray()"]
    end

    subgraph "Inference Space"
        MS["melspectrogram.onnx"]
        FE["Mel Spectrogram (N_MELS x Frames)"]
    end

    MIC -- "16kHz PCM" --> AC
    AC -- "Continuous Write" --> RB
    RB -- "Sliding Window" --> RC
    RC -- "audioSamplesNeeded" --> MS
    MS -- "Log-Mel" --> FE
```
Sources: `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:24-30]()`, `[web/wakeword.js:20-21]()`, `[web/wakeword.js:121-125]()`

## Audio Capture and Buffering

All platforms standardize on a **16,000 Hz sample rate** `[web/wakeword.js:20-20]()` `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:24-24]()`.

### Ring Buffer Implementation
To prevent data loss during inference (which may take 10-50ms), audio is written to a circular (ring) buffer.
*   **Android**: Uses a `short[]` array of size `SAMPLE_RATE * 3` (~3 seconds) `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:26-28]()`. The `captureLoop` writes PCM data from `AudioRecord` into `ringBuffer` at `ringPos` `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:170-173]()`.
*   **Web**: Utilizes a `Float32Array` ring buffer. When the `ScriptProcessorNode` (or `AudioWorklet`) receives a buffer, it is copied into the circular structure `[web/wakeword.js:61-63]()`.

### Lock-Free Reading
The inference thread reads the most recent `samplesNeeded` by calculating an offset backwards from the current `ringPos`. This allows the capture thread to write and the inference thread to read simultaneously without mutex locks.
*   **Method**: `readChunk(int pos, int samplesNeeded)` in `AudioCapture.java` `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:56-63]()`.

## Feature Extraction (Mel Spectrogram)

The system uses an ONNX-based Mel spectrogram extractor instead of manual FFT implementation to ensure cross-platform parity.

### Constants and Parameters
The extraction process is governed by three primary constants:
*   **`MEL_HOP` (160)**: The stride between successive frames (10ms at 16kHz) `[web/wakeword.js:21-21]()`.
*   **`MEL_WIN` (400)**: The window size for each FFT (25ms at 16kHz) `[web/wakeword.js:21-21]()`.
*   **`N_MELS` (32)**: The number of frequency bins in the resulting spectrogram `[web/wakeword.js:21-21]()`.

### Sliding Window Calculation
The amount of audio data required for a single inference depends on the model architecture (DS-CNN vs. Embedding-based).
*   **DS-CNN Mode**: Requires `dscnnMelTime * MEL_HOP + MEL_WIN` samples `[web/wakeword.js:111-112]()`.
*   **Standard Mode**: Calculated based on `embFrames` and a base window of 76 frames `[web/wakeword.js:113-113]()`.

### Pre-processing for Classifier
Once `melspectrogram.onnx` produces the raw Mel values, they are normalized:
```javascript
// Example from web/wakeword.js
for (let i = 0; i < frames * N_MELS; i++) {
    mel2d[i] = mel[i] / 10 + 2; 
}
```
Sources: `[web/wakeword.js:126-128]()`

## Implementation Mapping

The following diagram maps the logical processing steps to the specific classes and variables in the codebase.

"System Logic to Code Entities"
```mermaid
graph LR
    subgraph "Audio Source"
        PCM["Raw PCM 16k"]
    end

    subgraph "com.voicute.wakeword.AudioCapture"
        BUF["ringBuffer: short[]"]
        POS["ringPos: int"]
        RMS["latestRms: float"]
    end

    subgraph "com.voicute.wakeword.WakeWordEngine"
        INF["predict(short[] data)"]
        MEL["melspectrogram.onnx"]
    end

    subgraph "com.voicute.wakeword.DetectionLogic"
        GATE["RMS_GATE (41.0)"]
    end

    PCM --> BUF
    BUF -- "readChunk()" --> INF
    INF --> MEL
    RMS -- "Threshold Check" --> GATE
```
Sources: `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:28-29]()`, `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:41-41]()`, `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:56-56]()`

## Energy Gating (RMS)

To save CPU and battery, the pipeline includes an RMS-based gate. If the energy level of the captured chunk is below a certain threshold, inference is skipped.
*   **Android**: `RMS_GATE` is set to `30f` in `MainActivity.java` `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:41-41]()`.
*   **Activity Monitoring**: The `AudioCapture` class tracks `lastAudioActivityMs` whenever RMS exceeds `200`, providing a watchdog mechanism to ensure the microphone hasn't been "silenced" by the OS or another app `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:179-181]()`.

Sources: `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:175-182]()`, `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:38-41]()`

---

# Page: Inference Engine

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java](android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java)
- [python/infer.py](python/infer.py)
- [python/wakeword_engine.py](python/wakeword_engine.py)
- [web/wakeword.js](web/wakeword.js)

</details>



The Inference Engine is the core computational component responsible for transforming raw audio into wake word detection probabilities. It implements a two-stage pipeline: feature extraction via a Mel spectrogram model and classification via one or more specialized neural networks. This engine is designed for cross-platform consistency, ensuring that the same ONNX models produce identical results in Web, Android, and Python environments.

## Pipeline Architecture

The inference process follows a strictly defined data flow to ensure low latency and high accuracy.

1.  **Feature Extraction**: Raw 16 kHz PCM audio is fed into `melspectrogram.onnx`. This model converts time-domain signals into a frequency-domain representation (Mel spectrogram) using specific windowing parameters [web/wakeword.js:20-21]().
2.  **Classification**: The resulting Mel features are normalized and passed to the classifier models. The engine supports various architectures, including **DS-CNN** (Depthwise Separable Convolutional Neural Network) and **TCN** (Temporal Convolutional Network) [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:141-153]().
3.  **Normalization**: To support multi-model environments, individual sigmoid outputs from separate classifiers are normalized using a sigmoid-to-softmax conversion [python/wakeword_engine.py:142-156]().

### Inference Data Flow
The following diagram illustrates the transition from raw audio samples to a final detection result.

**Diagram: Audio to Probability Flow**
```mermaid
graph TD
    subgraph "Audio Capture Space"
        A["PCM Audio (16kHz)"] --> B["Ring Buffer"]
    end

    subgraph "Feature Space (melspectrogram.onnx)"
        B --> C["STFT / Mel Filterbank"]
        C --> D["mel2d (Normalized)"]
    end

    subgraph "Classification Space (Classifier ONNX)"
        D --> E["DS-CNN / TCN / NWW"]
        E --> F["Sigmoid Score (Raw)"]
    end

    subgraph "Normalization Space"
        F --> G["Sigmoid-to-Softmax"]
        G --> H["Final Probability"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width: 4px
```
**Sources:** [web/wakeword.js:121-156](), [python/wakeword_engine.py:112-156](), [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:37-44]()

## Supported Model Architectures

The engine is polymorphic, adapting its input requirements based on the `model_type` specified in the `model_info.json` manifest.

| Architecture | Input Type | Description |
| :--- | :--- | :--- |
| **DS-CNN** | Mel Spectrogram | End-to-end model taking Mel frames directly. Uses `dscnn_mel_time` to define the window length [web/wakeword.js:95-96](). |
| **TCN** | Mel Spectrogram | Temporal Convolutional Network, often used for longer temporal dependencies [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:142](). |
| **NWW** | Embeddings | Neural Wake Word architecture using a shared embedding model followed by small classifiers [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:152-153](). |
| **Multi-Class** | Mel/Embedding | A single ONNX model with $N+1$ outputs (where $+1$ is the background class) [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:158-162](). |

**Sources:** [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:141-172](), [web/wakeword.js:95-115]()

## Multi-Model Normalization

When multiple wake word models (e.g., "Hey Siri" and "OK Google") run simultaneously, their independent sigmoid outputs ($p_i$) are not directly comparable. The engine converts these to a joint probability distribution using a background-aware softmax.

1.  **Logit Calculation**: For each model $i$, the logit is calculated as $L_i = \ln(p_i / (1 - p_i))$ [python/infer.py:109-110]().
2.  **Background Class**: A virtual background class is added with a logit of $0$ [web/wakeword.js:153]().
3.  **Softmax**: The probabilities are normalized such that $\sum P = 1$. This ensures that if all models have low confidence, the "background" class dominates [python/wakeword_engine.py:149-150]().

**Sources:** [python/wakeword_engine.py:142-156](), [web/wakeword.js:146-156](), [python/infer.py:106-122]()

## Cold-Start Protection (`STARTUP_SKIP_MS`)

To prevent false triggers caused by microphone initialization noise or "pops" when the audio stream starts, the engine implements a cold-start guard. On Android, the engine ignores all detections for the first 3000ms after instantiation [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:122]().

**Sources:** [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:121-122]()

## Implementation Details

### Code Entity Mapping
This diagram maps the conceptual inference steps to the specific classes and functions across different language implementations.

**Diagram: System Names to Code Entities**
```mermaid
classDiagram
    class InferencePipeline {
        <<System Concept>>
        +FeatureExtraction
        +Classification
        +Normalization
    }

    class WebImplementation {
        +predict(audioData)
        +melSession
        +models[]
    }

    class AndroidImplementation {
        +WakeWordEngine(context)
        +melSession
        +multiClassSession
    }

    class PythonImplementation {
        +predict(audio)
        +mel_sess
        +models[]
    }

    InferencePipeline --|> WebImplementation : "web/wakeword.js"
    InferencePipeline --|> AndroidImplementation : "WakeWordEngine.java"
    InferencePipeline --|> PythonImplementation : "wakeword_engine.py"

    WebImplementation : [web/wakeword.js:121]()
    AndroidImplementation : [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:30]()
    PythonImplementation : [python/wakeword_engine.py:112]()
```

### Key Parameters
The engine relies on specific constants for the Mel spectrogram generation to match the training environment:
*   **Sample Rate**: 16,000 Hz [web/wakeword.js:20]()
*   **Mel Hop**: 160 samples (10ms) [web/wakeword.js:21]()
*   **Mel Window**: 400 samples (25ms) [web/wakeword.js:21]()
*   **N Mels**: 32 bands [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:43]()

**Sources:** [web/wakeword.js:20-21](), [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:37-43](), [python/wakeword_engine.py:19-22]()

---

# Page: Detection Logic (L1–L5 Filtering)

# Detection Logic (L1–L5 Filtering)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java](android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java)
- [python/__pycache__/detection_logic.cpython-310.pyc](python/__pycache__/detection_logic.cpython-310.pyc)
- [python/detection_logic.py](python/detection_logic.py)
- [web/wakeword.js](web/wakeword.js)

</details>



The `onnx-wakeword` engine employs a shared five-layer filtering pipeline designed to minimize false triggers caused by transient noise, model hallucinations, and background audio (music or speech). This logic is implemented consistently across Java, Python, and JavaScript to ensure uniform behavior regardless of the deployment platform.

## Overview of Filtering Layers

The pipeline processes inference results through a series of stateful gates. Each layer must pass for a detection to be emitted.

| Layer | Name | Purpose | Key Parameters |
| :--- | :--- | :--- | :--- |
| **L1** | Consecutive Frames | Filters transient clicks and short-duration noise. | `cons_frames`, `MAX_GAP` |
| **L2** | Peak/Background | Filters model fluctuations in silent environments. | `PEAK_WIN`, `bg` (EMA) |
| **L3** | Cooldown | Prevents double-triggering on the same utterance. | `CD_MS` |
| **L4** | Burst Suppression | Blocks feedback loops (e.g., device hearing itself). | `BURST_WIN`, `BURST_BLOCK` |
| **L5** | Energy Dynamics | Blocks triggers from continuous music or video. | `jump_ratio`, `RETURN_RATIO` |

Sources: [web/wakeword.js:9-16](), [python/detection_logic.py:1-10](), [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:7-17]()

---

## Layer Implementation Details

### L1: Consecutive Frames (Temporal Filter)
The model must output a probability above the threshold for a specific number of consecutive frames (`cons_frames`). To handle minor model dips, a small gap (`MAX_GAP = 2`) is allowed where the probability can drop briefly without resetting the counter.

*   **Logic**: Increments `cons` if `prob > thr`. If a gap occurs, `consGap` increments. If `consGap > MAX_GAP`, the state resets.
*   **Code**: `DetectionLogic.evaluate` in [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:134-138](), [python/detection_logic.py:61-68](), and [web/wakeword.js:42]() (JS uses internal state `cons`).

### L2: Peak-to-Background Ratio
This layer prevents "hallucinations" where the model might output a high probability due to white noise or silence. It maintains an Exponential Moving Average (EMA) of background probabilities.

*   **Background Tracking**: `bg = bg * 0.995 + prob * 0.005` (only updated when no wake word is detected).
*   **Validation**: The maximum probability in the last `PEAK_WIN` (1500ms) must be at least 3x the current background level.
*   **Code**: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:142-149](), [python/detection_logic.py:70-73]()

### L4: Burst Suppression (Anti-Feedback)
L4 monitors the frequency of triggers. If the same wake word triggers `BURST_N` (typically 3) times within `BURST_WIN` (3000ms), the engine enters a `blocked` state for `BURST_BLOCK` (5000ms). This is critical for preventing infinite loops where a device's response triggers its own wake word engine.

*   **Code**: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:186-198](), [python/detection_logic.py:93-100]()

### L5: Energy Jump & Decay (Environment Filter)
L5 uses the RMS (Root Mean Square) energy of the audio to distinguish human speech from background media. It consists of two phases:

1.  **L5a (Jump)**: At the moment of detection, the current RMS must be significantly higher (`jump_ratio`, default 5.0x) than the minimum RMS found in a "pre-window" (0.5s to 2.0s ago).
2.  **L5b (Decay)**: If the jump is valid, the detection is put into a `pending` state. After `POST_DELAY` (700ms), the engine checks if the environment went quiet again. The minimum RMS in the "post-window" must be within `RETURN_RATIO` (2.5x) of the original `preMin`.

Sources: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:51-68](), [python/detection_logic.py:79-91]()

---

## Data Flow and State Machine

The following diagram illustrates how an inference result (Probability, Word, RMS) travels through the `DetectionLogic` class.

### Logic Flow: Inference to Trigger
```mermaid
graph TD
    subgraph "DetectionLogic.record()"
        A["[prob, word, rms, now]"] --> B["Update pHist & tHist"]
        B --> C{"word == null?"}
        C -- "Yes" --> D["Update bg (EMA)"]
        C -- "No" --> E["Update rmsHist & rmsTHist"]
    end

    subgraph "DetectionLogic.evaluate()"
        F["Input [word, prob, rms]"] --> G{"L5 Pending?"}
        G -- "Yes" --> H["L5b: Check Energy Decay"]
        H -- "Passed" --> I["Set triggerWord"]
        H -- "Failed" --> J["Clear Pending"]
        
        G -- "No" --> K["L1: Consecutive Frames"]
        K -- "Passed" --> L["L2: Peak/BG Ratio"]
        L -- "Passed" --> M["L3: Cooldown Check"]
        M -- "Passed" --> N["L4a: Blocked Check"]
        N -- "Passed" --> O["L5a: Energy Jump Check"]
        
        O -- "Jump Found" --> P["Set Pending & Return Null"]
        O -- "No Jump Needed" --> I
        
        I --> Q["L4b: Burst Detection"]
        Q -- "Count < N" --> R["EMIT TRIGGER"]
        Q -- "Count >= N" --> S["Set blocked State"]
    end
```
Sources: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:82-102](), [python/detection_logic.py:40-60]()

---

## Code Entity Mapping

This table bridges the abstract logic layers to the specific implementation entities in the codebase.

| Logic Entity | Java (Android) | Python | JavaScript (Web) |
| :--- | :--- | :--- | :--- |
| **Main Class** | `DetectionLogic` | `DetectionLogic` | `VoicuteWakeWord.create()` (closure) |
| **State Storage** | `pHist`, `rmsHist` | `self.p_hist`, `self.rms_hist` | `pHist`, `rmsHist` |
| **Entry Point** | `evaluate()` | `evaluate()` | `predict()` (internal logic) |
| **Background EMA** | `bg` | `self.bg` | `bg` |
| **L5 Pending State** | `pendingWord`, `pendingTime` | `self.pending_word`, `self.pending_time` | `pendingWord`, `pendingTime` |

### Code Structure: DetectionLogic Class
```mermaid
classDiagram
    class DetectionLogic {
        +float thr
        +int cons_frames
        +float jump_ratio
        +float bg
        +record(prob, word, rms, now)
        +evaluate(word, prob, rms, now)
        -_reset()
    }
    note for DetectionLogic "Shared across: \nDetectionLogic.java\ndetection_logic.py\nwakeword.js"
```
Sources: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:18-80](), [python/detection_logic.py:14-38](), [web/wakeword.js:36-54]()

---

## Layer Toggles and Configuration

While L1 is generally mandatory for basic operation, L2–L5 can be toggled depending on the environment requirements. In the Python implementation, these are controlled via boolean flags: `self.l1`, `self.l2`, `self.l3`, `self.l4`, `self.l5`.

In the Android implementation, L5 is specifically exposed via `l5Enabled` to allow users to prioritize low-latency (L5 adds ~700ms confirmation delay) or high precision.

Sources: [python/detection_logic.py:24](), [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:70]()

---

# Page: Platform Implementations

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [android/README.md](android/README.md)
- [android/app/build.gradle](android/app/build.gradle)
- [web/README.md](web/README.md)

</details>



The `onnx-wakeword` repository provides a cross-platform inference ecosystem designed to run lightweight wake word models (< 130KB) entirely offline. While the core detection logic and model architectures are shared, each platform utilizes specialized runtimes and audio capture mechanisms to ensure optimal performance.

This page provides a high-level overview of the four primary implementation environments.

### System Implementation Map

The following diagram maps high-level platform concepts to their specific code entities across the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        WEB["Web Browser"]
        AND["Android App"]
        PY["Python/Linux"]
        ESP["ESP32/Embedded"]
    end

    subgraph "Code Entity Space"
        direction LR
        JS_SDK["VoicuteWakeWord (wakeword.js)"]
        JAVA_SDK["WakeWordEngine.java"]
        PY_SDK["WakeWordEngine (wakeword_engine.py)"]
        ESP_SDK["recognizer.h / .c"]
        
        DET_JS["wakeword.js: Detection Logic"]
        DET_JAVA["DetectionLogic.java"]
        DET_PY["detection_logic.py"]
    end

    WEB --> JS_SDK
    AND --> JAVA_SDK
    PY --> PY_SDK
    ESP --> ESP_SDK

    JS_SDK --> DET_JS
    JAVA_SDK --> DET_JAVA
    PY_SDK --> DET_PY
```
**Sources:** [README.md:87-93](), [android/README.md:26-34](), [web/README.md:10-28]()

---

## 3.1 Web (Browser) Implementation
The Web implementation enables wake word detection directly in modern browsers using **ONNX Runtime Web** (`ort.min.js`). It features a high-level `VoicuteWakeWord` API that handles the complexities of the Web Audio API, including `AudioContext` management and `ScriptProcessorNode` for real-time capture.

**Key Features:**
*   **Audio Resampling:** Handles varying browser sample rates by converting them to the required 16kHz via linear interpolation.
*   **ZIP Loading:** Integrated support for `JSZip` to load model bundles directly from remote URLs or local paths [web/README.md:32-49]().
*   **Demo UI:** A comprehensive dashboard for real-time monitoring of L1–L5 detection layers and probability scores [web/README.md:91-100]().

For details, see [Web (Browser) Implementation](#3.1).

**Sources:** [web/README.md:1-28](), [web/wakeword.js:1-100]()

---

## 3.2 Android Implementation
The Android implementation is a native Java SDK designed for integration into mobile applications. It leverages `onnxruntime-android` for hardware-accelerated inference and provides a robust audio pipeline.

**Key Features:**
*   **AudioCapture:** Implements a lock-free ring buffer using `AudioRecord` to ensure zero-drop audio processing [android/README.md:32-32]().
*   **Performance:** Uses the `noCompress 'onnx'` Gradle configuration to allow the ONNX Runtime to memory-map model files directly from assets without decompression overhead [android/app/build.gradle:29-31]().
*   **Reliability:** Includes a watchdog mechanism and `WakeLock` in `MainActivity.java` to maintain detection during background or long-running tasks.

For details, see [Android Implementation](#3.2).

**Sources:** [android/README.md:1-57](), [android/app/build.gradle:34-37]()

---

## 3.3 Python / Linux Implementation
The Python SDK serves as the primary development and benchmarking environment. It is compatible with Linux, Windows, and macOS, providing tools for both real-time microphone testing and batch evaluation.

**Key Features:**
*   **Flexible Backends:** Supports both `pyaudio` and `sounddevice` for audio I/O [README_EN.md:123-123](), [README.md:113-113]().
*   **CLI Tools:** Includes `mic_test.py` for immediate testing with visual probability bars and `bench_fa.py` for measuring False Alarms per Hour (FA/h) [README.md:117-120]().
*   **NWW Support:** Specifically optimized for the NanoWakeWord (NWW) and embedding-based pipelines [README_EN.md:37-37]().

For details, see [Python / Linux Implementation](#3.3).

**Sources:** [README.md:110-129](), [README_EN.md:120-132]()

---

## 3.4 ESP32 / Embedded Implementation
For resource-constrained microcontrollers like the ESP32-S3 and P4, the repository provides a C-based implementation using **TensorFlow Lite Micro (TFLite Micro)**.

**Key Features:**
*   **Model Optimization:** Models are converted from ONNX to TFLite via `onnx2tf` to fit within the limited SRAM of embedded devices [README_EN.md:91-91]().
*   **Low Latency:** Optimized for inference times under 50ms with a total footprint often under 200KB.
*   **C API:** A simple configuration-driven interface via `recognizer.h` [README_EN.md:143-155]().

For details, see [ESP32 / Embedded Implementation](#3.4).

**Sources:** [README_EN.md:102-102](), [README_EN.md:143-155]()

---

## 3.5 TFLite Inference on 32-bit ARM (Raspberry Pi)
While the Python SDK typically uses ONNX Runtime, 32-bit ARM platforms (like Raspberry Pi 3B or Zero) often lack official ONNX wheels. This implementation provides a fallback path using TFLite.

**Key Features:**
*   **Conversion:** Scripts to convert the standard ONNX models into TFLite format.
*   **NumPy Mel:** Replaces the ONNX-based Mel spectrogram with a pure NumPy implementation to maintain compatibility without the `melspectrogram.onnx` dependency.
*   **Runtime:** Uses `tflite-runtime` for minimal overhead on low-power ARM devices.

For details, see [TFLite Inference on 32-bit ARM (Raspberry Pi)](#3.5).

**Sources:** [README_EN.md:15-16](), [README.md:26-29]()

---

# Page: Web (Browser) Implementation

# Web (Browser) Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/README.md](android/README.md)
- [android/app/build.gradle](android/app/build.gradle)
- [android/app/src/main/res/values/themes.xml](android/app/src/main/res/values/themes.xml)
- [web/README.md](web/README.md)
- [web/index.html](web/index.html)
- [web/run.bat](web/run.bat)
- [web/run.sh](web/run.sh)
- [web/screenshot.png](web/screenshot.png)
- [web/wakeword.js](web/wakeword.js)

</details>



The Web implementation of the Voicute Wake Word engine provides a client-side, privacy-focused solution for wake word detection directly in the browser. It leverages **ONNX Runtime Web** for cross-platform model execution and the **Web Audio API** for real-time stream processing. The engine is designed to run entirely locally without uploading audio data to a server [web/README.md:1-4]().

## System Architecture

The implementation is centered around the `VoicuteWakeWord` API, which manages the lifecycle of audio capture, feature extraction, and neural network inference.

### Data Flow Diagram
The following diagram illustrates the flow from raw microphone input to a detection event.

**Audio Processing and Inference Flow**
```mermaid
graph TD
    subgraph "Browser Environment"
        A["navigator.mediaDevices.getUserMedia"] -- "MediaStream" --> B["AudioContext"]
        B -- "Raw PCM (Variable Rate)" --> C["ScriptProcessorNode"]
        C -- "onaudioprocess" --> D["Linear Interpolation Resampler"]
        D -- "16kHz Mono PCM" --> E["Ring Buffer (Float32Array)"]
        E -- "audioSamplesNeeded" --> F["VoicuteWakeWord.predict()"]
    end

    subgraph "Inference Pipeline (ort.min.js)"
        F --> G["melspectrogram.onnx"]
        G -- "Mel Spectrogram" --> H["Classifier (DS-CNN/TCN)"]
        H -- "Raw Probabilities" --> I["Sigmoid-to-Softmax Normalization"]
    end

    subgraph "Detection Logic"
        I --> J["L1-L5 Filtering Layers"]
        J -- "Confirmed Match" --> K["onDetect Callback"]
    end
```
**Sources:** [web/wakeword.js:20-64](), [web/wakeword.js:121-160](), [web/wakeword.js:220-275]()

---

## Core Components

### 1. VoicuteWakeWord API
The engine is initialized via `VoicuteWakeWord.create()`, which returns an object containing methods for model management and audio control [web/wakeword.js:27-28]().

| Method | Description |
| :--- | :--- |
| `load(modelInfoUrl, melUrl)` | Fetches the manifest and ONNX models. Supports JSZip for bundled models [web/wakeword.js:76-115](). |
| `start(onDetect)` | Initializes `AudioContext`, requests microphone access, and starts the processing loop [web/wakeword.js:218-245](). |
| `stop()` | Disconnects audio nodes and stops the media stream [web/wakeword.js:277-285](). |
| `predict(audioData)` | Performs a single inference pass on a provided `Float32Array` [web/wakeword.js:121-144](). |

**Sources:** [web/wakeword.js:27-285](), [web/README.md:32-68]()

### 2. Audio Capture and Resampling
The engine requires audio at a fixed **16,000 Hz** sample rate [web/wakeword.js:20](). Since browser `AudioContext` rates vary by hardware (typically 44.1kHz or 48kHz), the `start()` function implements a linear interpolation resampler within the `onaudioprocess` handler of a `ScriptProcessorNode` [web/wakeword.js:247-270]().

*   **Buffer Management:** Captured samples are pushed into a `ringBuf` (Float32Array). The engine tracks `ringPos` to manage the sliding window for inference [web/wakeword.js:62]().
*   **Inference Trigger:** Inference is triggered when the `ringPos` has advanced significantly since the last run (`lastRingPos`), ensuring overlapping windows for detection [web/wakeword.js:264-273]().

**Sources:** [web/wakeword.js:20-64](), [web/wakeword.js:247-275]()

### 3. Model Loading (JSZip & ONNX)
The engine supports loading models from individual URLs or a single compressed `.zip` bundle. If a ZIP file is detected (via `0x50 0x4B` header), the engine uses **JSZip** to extract `model_info.json` and the associated `.onnx` files [web/wakeword.js:79-93]().

The inference sessions are created using the `wasm` execution provider to ensure compatibility across browsers [web/wakeword.js:73]().

**Sources:** [web/wakeword.js:70-115](), [web/index.html:124-125]()

---

## Implementation Detail: Code Entity Mapping

This diagram maps the high-level functional blocks to the specific JavaScript variables and functions used in `wakeword.js`.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Audio Source"
        A["MediaStream (stream)"] --> B["AudioContext (audioCtx)"]
    end

    subgraph "Processing Node"
        B --> C["ScriptProcessorNode (processorNode)"]
        C -- "Resampling" --> D["ringBuf (Float32Array)"]
    end

    subgraph "Inference Sessions"
        D -- "input" --> E["melSession (melspectrogram.onnx)"]
        E -- "mel2d" --> F["models[i].session (Classifier)"]
    end

    subgraph "Detection State"
        F -- "scores" --> G["DetectionLogic Logic"]
        G -- "cons" --> H["L1: Consecutive Frames"]
        G -- "bg" --> I["L2: Peak/Background"]
        G -- "lastTrig" --> J["L3: Cooldown"]
    end
```
**Sources:** [web/wakeword.js:29-64](), [web/wakeword.js:121-160]()

---

## Detection Logic (L1-L5)
The Web implementation replicates the multi-layer filtering logic found in the Android and Python versions to ensure consistent behavior across platforms.

| Layer | Code Entity | Purpose |
| :--- | :--- | :--- |
| **L1** | `cons` | Filters transient noise by requiring `consFrames` consecutive detections [web/wakeword.js:42](). |
| **L2** | `bg` / `pHist` | Filters hallucinations by comparing the current peak to the historical background noise floor [web/wakeword.js:43-44](). |
| **L3** | `lastTrig` | Implements a 1.5s `CD_MS` cooldown to prevent double-triggering [web/wakeword.js:36, 43](). |
| **L4** | `bT` / `bW` | Burst detection; blocks triggers if too many occur within `BURST_WIN` [web/wakeword.js:37, 49](). |
| **L5** | `rmsHist` | Energy jump ratio; prevents triggers from continuous noise like music/video [web/wakeword.js:45, 52](). |

**Sources:** [web/wakeword.js:34-52](), [web/README.md:91-104]()

---

## Serving the Demo

The demo UI is provided in `index.html`. Due to browser security policies regarding microphone access (`getUserMedia`) and WebAssembly (WASM) execution, the page must be served over a secure context (HTTPS or localhost).

### Local Execution
The repository includes helper scripts to launch a local Python-based HTTP server:
*   **Windows:** Run `web/run.bat` [web/run.bat:1-7]().
*   **Linux/macOS:** Run `web/run.sh` [web/run.sh:1-7]().

Once running, navigate to `http://localhost:8080/web/` to access the demo. The UI allows real-time adjustment of the detection threshold and individual toggling of the L1-L5 layers for debugging [web/index.html:86-106]().

**Sources:** [web/run.bat:1-7](), [web/run.sh:1-7](), [web/index.html:143-160]()

---

# Page: Android Implementation

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/AndroidManifest.xml](android/app/src/main/AndroidManifest.xml)
- [android/app/src/main/java/com/voicute/wakeword/AudioCapture.java](android/app/src/main/java/com/voicute/wakeword/AudioCapture.java)
- [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java](android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java)
- [android/app/src/main/java/com/voicute/wakeword/MainActivity.java](android/app/src/main/java/com/voicute/wakeword/MainActivity.java)
- [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java](android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java)
- [android/app/src/main/res/layout/activity_main.xml](android/app/src/main/res/layout/activity_main.xml)
- [android/app/src/main/res/values/strings.xml](android/app/src/main/res/values/strings.xml)
- [android/app/src/main/res/values/themes.xml](android/app/src/main/res/values/themes.xml)
- [android/build.gradle](android/build.gradle)
- [android/gradle.properties](android/gradle.properties)
- [android/gradle/wrapper/gradle-wrapper.jar](android/gradle/wrapper/gradle-wrapper.jar)
- [web/run.bat](web/run.bat)
- [web/run.sh](web/run.sh)

</details>



The Android implementation of the `onnx-wakeword` project provides a high-performance, real-time wake word detection SDK. It leverages **ONNX Runtime Java** for inference, a custom lock-free ring buffer for low-latency audio capture, and a multi-layered detection logic to minimize false triggers. The system is designed to run continuously in the background with minimal CPU overhead via an RMS-based silence gate.

## System Architecture

The Android SDK is composed of four primary modules working in a producer-consumer relationship. Raw audio is captured by `AudioCapture`, processed into features by `WakeWordEngine`, and validated by `DetectionLogic`, all orchestrated by `MainActivity`.

### Data Flow Diagram

The following diagram illustrates the flow of audio data from the microphone to the final detection event.

"Android Audio & Inference Pipeline"
```mermaid
graph TD
    subgraph "Audio Space"
        A["AudioRecord (MediaRecorder.AudioSource.VOICE_RECOGNITION)"] -- "short[] PCM" --> B["AudioCapture (Ring Buffer)"]
    end

    subgraph "Inference Space (WakeWordEngine.java)"
        B -- "readChunk()" --> C["RMS Gate (rmsOf)"]
        C -- "If RMS > RMS_GATE" --> D["melspectrogram.onnx"]
        D -- "Mel Spectrogram" --> E["embedding_model.onnx"]
        E -- "Embedding Slices" --> F["Classifier ONNX Models"]
    end

    subgraph "Logic Space (DetectionLogic.java)"
        F -- "Probabilities" --> G["L1: Consecutive Frames"]
        G --> H["L2: Peak-to-Background"]
        H --> I["L3/L4: Cooldown & Burst Block"]
        I --> J["L5: Energy Jump Ratio"]
    end

    J -- "Confirmed Trigger" --> K["MainActivity UI / WAV Saving"]

    Sources: [android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:128-173](), [android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:24-29](), [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:7-17]()
```

## Core Components

### 1. WakeWordEngine.java
This class manages the ONNX Runtime environment and sessions. It supports three model architectures: **NWW** (Neural Wake Word), **TCN** (Temporal Convolutional Network), and **DS-CNN** (Depthwise Separable CNN).

*   **Shared Feature Extraction**: To optimize performance when multiple wake words are active, the engine computes the Mel spectrogram and embeddings once per frame. It then passes specific slices of the embedding to individual classifier models `[android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:24-29]()`.
*   **Startup Guard**: The engine implements a `STARTUP_SKIP_MS` (3000ms) delay to prevent false positives caused by the "cold-start" noise of the audio hardware `[android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:122-122]()`.
*   **Multi-Class Support**: It can handle single ONNX models with Softmax outputs (multi-class) or multiple binary classifier models `[android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:158-172]()`.

### 2. AudioCapture.java
Handles low-level audio hardware interaction using `AudioRecord`.

*   **Lock-Free Ring Buffer**: Uses a `short[]` array of `SAMPLE_RATE * 3` size. The `captureLoop` writes to the buffer while the inference thread reads from it using `readChunk()`, which calculates indices relative to the current `ringPos` to ensure it always retrieves the freshest audio without requiring synchronization locks `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:27-63]()`.
*   **RMS Computation**: Calculates the Root Mean Square (RMS) of every captured chunk to support silence gating `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:176-180]()`.
*   **Hardware AEC/NS**: Automatically attempts to enable the system `NoiseSuppressor` if available on the device `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:141-144]()`.

### 3. DetectionLogic.java
Implements the five-layer filtering pipeline to ensure high precision.

| Layer | Name | Function |
| :--- | :--- | :--- |
| **L1** | Consecutive Frames | Requires $N$ frames (e.g., 5) to stay above the threshold to filter transient clicks `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:134-140]()`. |
| **L2** | Peak-to-Background | The peak probability must be at least 3x higher than the recent rolling background average `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:142-149]()`. |
| **L3** | Cooldown | 1.5s mandatory silence between triggers to prevent double-firing `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:152-152]()`. |
| **L4** | Burst Suppression | If 3 triggers occur within 3s, the engine is blocked for 5s to prevent feedback loops `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:154-155]()`. |
| **L5** | Energy Jump | Compares the RMS of the keyword to the RMS 500ms prior. Ensures the sound was an isolated "burst" (human speech) rather than continuous noise (video/music) `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:158-180]()`. |

### 4. MainActivity.java
Orchestrates the lifecycle and provides a debug UI.

*   **Inference Loop**: Runs a dedicated thread that snapshots the audio buffer every `INFERENCE_INTERVAL_MS` (30ms) `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:38-38]()`.
*   **RMS Gating**: If the current audio RMS is below `RMS_GATE` (30.0f), the inference is skipped entirely to save battery `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:41-41]()`.
*   **Watchdog/Power Management**: Uses a `PowerManager.WakeLock` to keep the CPU active during background listening `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:51-51]()`.
*   **WAV Saving**: If enabled via the UI, the app saves 1.5s of audio (1s pre-trigger, 0.5s post-trigger) to the external files directory for model debugging `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:274-308]()`.

## Implementation Details

### Code Entity Mapping

"Natural Language to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["'Silence Gate'"]
        NL2["'Model Manifest'"]
        NL3["'Energy Jump'"]
        NL4["'Inference Loop'"]
    end

    subgraph "Code Entities"
        CE1["RMS_GATE constant"]
        CE2["model_info.json"]
        CE3["jumpRatio variable"]
        CE4["inferThread"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
    NL4 --- CE4

    Sources: [android/app/src/main/java/com/voicute/wakeword/MainActivity.java:38-51]()
```

### Build Configuration
The project uses Gradle for dependency management. A critical configuration in `build.gradle` is the `noCompress` directive for `.onnx` files. This ensures that the ONNX Runtime can memory-map the models directly from the APK assets without extracting them, significantly reducing memory usage.

```gradle
android {
    aaptOptions {
        noCompress "onnx"
    }
}
```
*Sources: [android/build.gradle (not shown but referenced in purpose statement)]()*

### Audio Logic and L5 Confirmation
The L5 detection is a two-phase process. When L1-L3 pass, the word is marked as `pendingWord`. The system then waits for `POST_DELAY` (700ms) to check if the audio energy returns to baseline levels.

"L5 Energy Verification Logic"
```mermaid
sequenceDiagram
    participant Mic as AudioCapture
    participant Logic as DetectionLogic
    participant UI as MainActivity

    Logic->>Logic: L1-L3 Pass
    Logic->>Logic: Check Pre-Energy (0.5s-2.0s ago)
    Logic->>Logic: Set pendingWord
    Note over Logic: Wait 700ms (Keyword Tail)
    Mic->>Logic: Provide Post-Energy Samples
    Logic->>Logic: Check Post-Energy < (Pre-Energy * 2.5)
    Logic->>UI: triggerWord (Final Confirmation)
    
    Sources: [android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:103-129]()
```

### Key Functions Reference

| Class | Function | Purpose |
| :--- | :--- | :--- |
| `WakeWordEngine` | `runClassifier` | Executes ONNX inference on a `FloatBuffer` slice `[android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java:420-435]()`. |
| `AudioCapture` | `readChunk` | Thread-safe retrieval of recent audio from the ring buffer `[android/app/src/main/java/com/voicute/wakeword/AudioCapture.java:56-63]()`. |
| `DetectionLogic` | `evaluate` | Main entry point for the 5-layer filtering state machine `[android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java:92-188]()`. |
| `MainActivity` | `saveTriggerWav` | Encapsulates PCM data into a valid WAV file for debugging `[android/app/src/main/java/com/voicute/wakeword/MainActivity.java:320-350]()`. |

**Sources:**
*   `android/app/src/main/java/com/voicute/wakeword/WakeWordEngine.java`
*   `android/app/src/main/java/com/voicute/wakeword/AudioCapture.java`
*   `android/app/src/main/java/com/voicute/wakeword/DetectionLogic.java`
*   `android/app/src/main/java/com/voicute/wakeword/MainActivity.java`

---

# Page: Python / Linux Implementation

# Python / Linux Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/detection_logic.py](python/detection_logic.py)
- [python/infer.py](python/infer.py)
- [python/mic_test.py](python/mic_test.py)
- [python/wakeword_engine.py](python/wakeword_engine.py)

</details>



The Python implementation provides a cross-platform SDK for real-time wake word detection on Linux, macOS, and Windows. It mirrors the architecture of the Web and Android SDKs, utilizing **ONNX Runtime** for high-performance inference and supporting multiple audio backends such as `sounddevice` and `pyaudio`.

### System Architecture

The Python implementation follows a multi-stage pipeline:
1.  **Audio Capture**: Buffering raw 16kHz PCM audio via `sounddevice` or `pyaudio`.
2.  **Feature Extraction**: Converting time-domain audio to Mel spectrograms using `melspectrogram.onnx`.
3.  **Classification**: Running the Mel features through a DS-CNN or TCN classifier.
4.  **Post-Processing**: Normalizing raw sigmoid outputs into a softmax distribution including a "background" class.
5.  **Detection Logic**: Applying L1–L5 filters to prevent false triggers.

#### Code Entity Map
The following diagram maps high-level system components to their specific Python implementation files and classes.

**Diagram: Python SDK Entity Mapping**
```mermaid
graph TD
    subgraph "Audio Capture"
        SD["sounddevice / pyaudio"] --> RING["Ring Buffer (ring)"]
    end

    subgraph "Inference Pipeline"
        WWE["WakeWordEngine (wakeword_engine.py)"]
        INF["infer.py (Standalone)"]
        MEL["melspectrogram.onnx"]
        CLF["Classifier (.onnx)"]
    end

    subgraph "Logic & Validation"
        DL["DetectionLogic (detection_logic.py)"]
        MIC["mic_test.py (CLI Tool)"]
    end

    SD -- "Raw PCM" --> WWE
    WWE -- "ort.InferenceSession" --> MEL
    WWE -- "ort.InferenceSession" --> CLF
    WWE -- "evaluate()" --> DL
    MIC -- "instantiates" --> WWE
    MIC -- "uses" --> DL
```
Sources: [python/wakeword_engine.py:25-61](), [python/detection_logic.py:14-26](), [python/mic_test.py:61-64]()

---

### The WakeWordEngine Class

The `WakeWordEngine` in `wakeword_engine.py` is the primary entry point for integrating wake word detection into Python applications. It manages model sessions, audio buffering, and the detection state machine.

#### Key Methods
-   **`load(model_info_path, mel_path)`**: Initializes ONNX sessions. It can load models directly from a directory or from a bundled `.zip` file [python/wakeword_engine.py:67-100]().
-   **`predict(audio)`**: Processes a float32 array of audio samples. It calculates Mel spectrograms, runs the classifier, and converts sigmoid scores to a softmax distribution [python/wakeword_engine.py:112-156]().
-   **`detect(word, prob, cons_frames, now)`**: Implements the L1–L5 filtering logic (consecutive frames, peak-to-background ratio, cooldowns, and energy jumps) [python/wakeword_engine.py:162-200]().

#### Detection Flow
The following diagram illustrates the data flow from raw audio to a triggered event.

**Diagram: Inference and Detection Data Flow**
```mermaid
sequenceDiagram
    participant Mic as Microphone (sd.InputStream)
    participant WWE as WakeWordEngine
    participant ORT as ONNX Runtime
    participant DL as DetectionLogic

    Mic->>WWE: callback(indata)
    WWE->>WWE: Update ring buffer
    WWE->>ORT: run(melspectrogram.onnx)
    ORT-->>WWE: mel_out
    WWE->>ORT: run(classifier.onnx)
    ORT-->>WWE: sigmoid_scores
    WWE->>WWE: sigmoid_to_softmax()
    WWE->>DL: evaluate(word, prob, rms)
    DL-->>WWE: trigger_word / None
    WWE->>Mic: User Callback (lambda)
```
Sources: [python/wakeword_engine.py:112-156](), [python/mic_test.py:78-112]()

---

### Detection Logic (L1–L5)

The `detection_logic.py` file is a Python port of the Java `DetectionLogic.java` used in Android. It provides a robust filtering pipeline to reduce False Alarms (FA).

| Layer | Name | Purpose | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **L1** | Consecutive Frames | Filters transient noise | Requires `cons_frames` consecutive hits [python/detection_logic.py:62-68]() |
| **L2** | Peak/Background | Filters model "hallucinations" | Compares current peak to background EMA [python/detection_logic.py:70-73]() |
| **L3** | Cooldown | Prevents double-triggers | Enforces a 1.5s silence after detection [python/detection_logic.py:75]() |
| **L4** | Burst Suppression | Blocks playback loops | Suppresses if 3 triggers occur in 3 seconds [python/detection_logic.py:93-100]() |
| **L5** | Energy Jump | Blocks music/video | Compares speech RMS to pre-speech background [python/detection_logic.py:79-90]() |

Sources: [python/detection_logic.py:1-10](), [python/detection_logic.py:59-104]()

---

### CLI Tools and Utilities

#### mic_test.py
A standalone diagnostic tool for real-time testing. It displays a live probability bar and allows toggling specific detection layers via command-line arguments.
-   **Usage**: `python mic_test.py --all` enables all L1–L5 layers [python/mic_test.py:5-8]().
-   **Visualization**: Outputs a real-time character bar `[####    ]` representing the current probability [python/mic_test.py:108-110]().

#### infer.py
A reference implementation for the "NWW" (No Wake Word) or embedding-based pipeline. Unlike the standard DS-CNN/TCN pipeline, this uses a dedicated `embedding_model.onnx` to generate feature vectors before classification [python/infer.py:31-62]().

#### Audio Backends
-   **sounddevice**: Used in `mic_test.py` and `infer.py`. Preferred for its modern Pythonic interface and easy installation via `pip` [python/README.md:8-9]().
-   **pyaudio**: Used in `wakeword_engine.py`. Often required for specific Linux environments or legacy compatibility [python/wakeword_engine.py:12]().

Sources: [python/mic_test.py:19-46](), [python/infer.py:139-163](), [python/README.md:28-41]()

---

# Page: ESP32 / Embedded Implementation

# ESP32 / Embedded Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32/README.md](esp32/README.md)
- [python/convert_to_tflite.py](python/convert_to_tflite.py)

</details>



The `onnx-wakeword` project supports deployment on resource-constrained microcontrollers, specifically the **ESP32-S3** and **ESP32-P4**. Because ONNX Runtime support is currently limited on these platforms, the recommended deployment path utilizes **TensorFlow Lite Micro (TFLite Micro)** [esp32/README.md:3-3]().

This implementation maintains the same three-stage architecture used in the high-level Python and Android versions, ensuring consistent detection performance while staying within the strict memory and power envelopes of embedded hardware.

## Deployment Strategy

Deployment involves converting the standard ONNX models into TFLite flatbuffers. The codebase provides a utility script for this conversion, ensuring that dynamic axes are fixed to concrete shapes required by the TFLite Micro interpreter.

### Model Conversion
The `python/convert_to_tflite.py` script automates the transformation of the three pipeline components:
1.  **Mel Spectrogram**: Fixed to a specific window of audio samples (e.g., 16,000 Hz) [python/convert_to_tflite.py:114-129]().
2.  **Embedding Model**: Fixed to a specific batch size (e.g., `[emb_batch, 76, 32, 1]`) [python/convert_to_tflite.py:130-143]().
3.  **Classifier**: Fixed to the specific embedding frames required by the target wake word [python/convert_to_tflite.py:145-161]().

The tool `onnx2tf` is used with the `-osd` flag to preserve output names, which is critical for maintaining compatibility with the multi-model inference logic [python/convert_to_tflite.py:33-38]().

### Inference Pipeline
The data flow on the ESP32 mirrors the standard architecture, allowing the Mel and Embedding stages to be reused across different wake word classifiers [esp32/README.md:18-25]().

**Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Audio Input"
        A["PCM 16kHz"]
    end

    subgraph "TFLite Micro Interpreter"
        B["melspectrogram.tflite"]
        C["embedding_model.tflite"]
        D["classifier.tflite"]
    end

    subgraph "Detection Logic"
        E["L1-L5 Filtering"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F["Wake Word Event"]

    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [esp32/README.md:18-25](), [python/convert_to_tflite.py:114-161]()

---

## Technical Specifications

The implementation is optimized for the ESP32-S3's vector instructions (AI instructions), achieving sub-50ms latency.

### Performance Metrics
| Metric | Value |
| :--- | :--- |
| **Model Size** | < 200 KB |
| **Inference Time** | < 50 ms (ESP32-S3) |
| **RAM Usage** | < 500 KB |
| **Power Consumption** | < 50 mW (Continuous) |

**Sources:** [esp32/README.md:26-34]()

---

## Implementation Details

The following diagram maps the logical stages of the embedded implementation to the specific model components and conversion logic found in the repository.

**Model Component Mapping**
```mermaid
classDiagram
    class "Audio Buffer" {
        +SAMPLE_RATE: 16000
        +MEL_HOP_SAMPLES: 160
    }
    class "onnx2tf Converter" {
        +calc_audio_samples()
        +run_onnx2tf()
    }
    class "TFLite Models" {
        +melspectrogram_tflite
        +embedding_model_tflite
        +classifier_tflite
    }

    "Audio Buffer" --> "onnx2tf Converter" : "Defines Input Shapes"
    "onnx2tf Converter" --> "TFLite Models" : "Generates .tflite files"
    "TFLite Models" --|> "ESP32 Runtime" : "Loaded into Flash/RAM"
```
**Sources:** [python/convert_to_tflite.py:17-27](), [python/convert_to_tflite.py:55-67](), [esp32/README.md:3-12]()

### Key Constants
The following constants from the conversion utility define the temporal window for the embedded models:
*   `SAMPLE_RATE`: 16,000 Hz [python/convert_to_tflite.py:17]()
*   `EMB_WINDOW`: 76 frames [python/convert_to_tflite.py:18]()
*   `MEL_HOP_SAMPLES`: 160 samples [python/convert_to_tflite.py:20]()

### Reference Implementations
For developers building custom firmware, the following resources are recommended for integrating the TFLite models generated by this project:
*   **ESP-SR**: Espressif's official speech recognition framework [esp32/README.md:37]().
*   **MicroWakeWord**: An ESP32-optimized wake word engine compatible with these model architectures [esp32/README.md:38]().
*   **ESP-TFLite-Micro**: The official Espressif port of the TFLite Micro library [esp32/README.md:39]().

---

# Page: TFLite Inference on 32-bit ARM (Raspberry Pi)

# TFLite Inference on 32-bit ARM (Raspberry Pi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/convert_to_tflite.py](python/convert_to_tflite.py)
- [python/infer_tflite.py](python/infer_tflite.py)

</details>



This page details the implementation and deployment of the wake word engine on 32-bit ARM architectures, such as the Raspberry Pi 3B, Zero, and Zero 2W. While the core project uses ONNX Runtime, the lack of official 32-bit ARM wheels for ONNX Runtime necessitates a transition to TensorFlow Lite (TFLite) for these specific devices.

## Overview and Motivation

The primary challenge for 32-bit ARM (armv7l) deployment is the absence of prebuilt `onnxruntime` wheels. To maintain performance and compatibility, the project provides a conversion pipeline and a dedicated TFLite inference script.

- **Portability**: TFLite Runtime provides first-class support for 32-bit ARM via official wheels [python/infer_tflite.py:13-17]().
- **Consistency**: The system uses the same ONNX models developed for Web and Android, converted via `onnx2tf` to ensure identical behavior across platforms [python/infer_tflite.py:16-17]().
- **Efficiency**: The pipeline maintains the three-stage architecture (Mel → Embedding → Classifier) while adapting to TFLite's static shape requirements.

## Model Conversion Pipeline

The `convert_to_tflite.py` script automates the transformation of ONNX models into TFLite format. Because TFLite often requires fixed input shapes for optimal performance on edge hardware, the script calculates required audio samples and embedding frames based on the `model_info.json` manifest.

### Input Shape Calculation
The script determines the exact number of audio samples needed for a specific number of embedding frames using the following logic:
- `mel_frames = EMB_WINDOW + (emb_frames - 1) * EMB_STEP` [python/convert_to_tflite.py:26]()
- `audio_samples = mel_frames * MEL_HOP_SAMPLES + MEL_WIN_SAMPLES` [python/convert_to_tflite.py:27]()

### Conversion Process
The conversion utilizes the `onnx2tf` tool to preserve output names, which is critical for multi-model compatibility [python/convert_to_tflite.py:33-38]().

| Stage | Input Shape Fix | Output |
| :--- | :--- | :--- |
| **Mel Spectrogram** | `[1, audio_samples]` | `melspectrogram.tflite` |
| **Embedding** | `[max_ef, 76, 32, 1]` | `embedding_model.tflite` |
| **Classifiers** | `[1, ef, 96]` | `*_tflite.tflite` |

Sources: [python/convert_to_tflite.py:17-27](), [python/convert_to_tflite.py:30-70](), [python/convert_to_tflite.py:114-161]()

## TFLite Inference Implementation

The `infer_tflite.py` script implements the inference loop using `tflite-runtime`. It mimics the logic of the standard `WakeWordEngine` but replaces ONNX providers with TFLite Interpreters.

### Import Chain and Interpreter Setup
The script attempts to load the lightweight `tflite_runtime` first, falling back to the full `tensorflow` package if necessary [python/infer_tflite.py:31-42]().

The `load_tflite` function handles the initialization of the interpreters and memory allocation for tensors:
[python/infer_tflite.py:53-65]()

### Data Flow Diagram
The following diagram illustrates the data flow from raw audio to detection results using TFLite entities.

**TFLite Inference Data Flow**
```mermaid
graph TD
    subgraph "Audio Capture"
        A["sd.InputStream (sounddevice)"] -- "float32 PCM" --> B["Audio Buffer"]
    end

    subgraph "Feature Extraction"
        B -- "Reshaped [1, N]" --> C["mel_interp (Interpreter)"]
        C -- "Invoke()" --> D["mel_out [1, 1, T, 32]"]
    end

    subgraph "Embedding Generation"
        D -- "Batching" --> E["emb_interp (Interpreter)"]
        E -- "Invoke()" --> F["emb_out [max_ef, 96]"]
    end

    subgraph "Classification"
        F -- "Reshaped [1, ef, 96]" --> G["cls_interp (Interpreter)"]
        G -- "Invoke()" --> H["Prediction Probability"]
    end

    H -- "Threshold Check" --> I["Detection Logic"]
```
Sources: [python/infer_tflite.py:27](), [python/infer_tflite.py:181-220](), [python/infer_tflite.py:222-245]()

## NumPy Fallback Mel Spectrogram

In environments where the TFLite Mel spectrogram model fails or produces unexpected shapes, `infer_tflite.py` includes a `_slow_mel` function. This is a pure NumPy implementation of a Mel spectrogram that requires no external libraries like `librosa`, ensuring maximum compatibility on minimal 32-bit OS distributions.

### Implementation Details
- **Windowing**: Applies a Hanning window to audio frames [python/infer_tflite.py:156]().
- **FFT**: Uses `np.fft.rfft` for frequency domain conversion [python/infer_tflite.py:166]().
- **Mel Filtering**: Manually calculates Mel filterbank weights and applies them to the magnitude spectrum [python/infer_tflite.py:158-174]().
- **Log Scaling**: Applies `np.log` with a `1e-6` floor for numerical stability [python/infer_tflite.py:175]().

Sources: [python/infer_tflite.py:149-176]()

## Code Entity Mapping

This diagram bridges the high-level inference concepts to the specific variables and functions used in `infer_tflite.py`.

**System Name to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Layer"
        DLL["Detection Logic"] --- DL_PY["detection_logic.py"]
    end

    subgraph "Inference Entities"
        MI["Mel Interpreter"] --- mel_interp["mel_interp"]
        EI["Embedding Interpreter"] --- emb_interp["emb_interp"]
        CI["Classifier Interpreter"] --- cls_interp["models[i]['interpreter']"]
    end

    subgraph "Core Functions"
        LD["Load Models"] --- load_models["load_models()"]
        DET["Run Detection"] --- detect["detect()"]
        MEL["Mel Fallback"] --- _slow_mel["_slow_mel()"]
    end

    load_models --> MI
    load_models --> EI
    detect --> MEL
    detect --> CI
```
Sources: [python/infer_tflite.py:73-144](), [python/infer_tflite.py:149-176](), [python/infer_tflite.py:181-260]()

## Deployment on Raspberry Pi

To deploy on a 32-bit Raspberry Pi, the following steps are required:

1.  **Conversion**: Run `convert_to_tflite.py` on a machine with `onnx2tf` installed to generate the `.tflite` files from the `models/` directory [python/convert_to_tflite.py:5-8]().
2.  **Installation**: On the Raspberry Pi, install the TFLite runtime and audio dependencies:
    ```bash
    pip install tflite-runtime numpy sounddevice
    sudo apt install libportaudio2
    ```
    [python/convert_to_tflite.py:165-166]()
3.  **Execution**: Run the inference script pointing to the converted models:
    ```bash
    python infer_tflite.py --model-dir ../models/
    ```
    [python/infer_tflite.py:10]()

Sources: [python/README.md:55-57](), [python/convert_to_tflite.py:163-167](), [python/infer_tflite.py:1-17]()

---

# Page: Models and Configuration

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

# Page: model_info.json Schema

# model_info.json Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/README.md](android/README.md)
- [android/app/build.gradle](android/app/build.gradle)
- [models/README.md](models/README.md)
- [models/manbo_voice_model.onnx](models/manbo_voice_model.onnx)
- [models/model_info.json](models/model_info.json)
- [web/README.md](web/README.md)

</details>



The `model_info.json` file serves as the central manifest for the onnx-wakeword engine. It defines the model architecture, feature extraction parameters, and metadata for one or more wake word classifiers. This manifest allows the inference engines across Web, Android, and Python platforms to dynamically configure their internal buffers and loading logic without hardcoding model-specific constants.

## Schema Overview

The manifest supports two primary configurations: **Single-Model** (legacy/simple) and **Multi-Model** (recommended).

### Field Definitions

| Field | Type | Description |
| :--- | :--- | :--- |
| `model_type` | String | Architecture of the classifier. Currently supports `dscnn` (Depthwise Separable CNN) or `nww` (Netless Wake Word). [models/model_info.json:2]() |
| `mel_time` | Integer | The number of time-steps (frames) in the Mel Spectrogram expected by the model input. Default is typically `98`. [models/model_info.json:3]() |
| `multi_model` | Boolean | If `true`, the engine looks for the `models` array. If `false` or missing, it reads top-level fields. [models/model_info.json:4]() |
| `models` | Array | A list of model objects (see below) for multi-keyword detection. [models/model_info.json:5]() |
| `wake_word` | String | The human-readable label for the wake word (e.g., "曼波"). [models/model_info.json:6]() |
| `model_file` | String | The filename of the ONNX classifier relative to the JSON file. [models/model_info.json:6]() |
| `emb_frames` | Integer | Embedding frames parameter from training `config.json`. Must match training exactly. [models/README.md:63]() |
| `cons_frames` | Integer | **L1 Filter:** Required consecutive frames above threshold to trigger a detection. [models/README.md:21]() |

### Data Flow: Manifest to Engine
The following diagram illustrates how `model_info.json` parameters are consumed by the system entities to initialize the inference pipeline.

**Manifest Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        JSON["model_info.json"]
        ZIP["Model Bundle (.zip)"]
    end

    subgraph "Code Entity Space"
        Loader["VoicuteWakeWord.load() / WakeWordEngine.java"]
        Config["Model Configuration Object"]
        Session["ORT InferenceSession"]
        L1["DetectionLogic (L1 Filter)"]
    end

    JSON -- "parse fields" --> Config
    ZIP -- "JSZip.loadAsync()" --> JSON
    Config -- "model_file" --> Session
    Config -- "cons_frames" --> L1
    Config -- "mel_time" --> Loader
```
Sources: [web/README.md:32-48](), [android/README.md:26-33]()

---

## Configuration Modes

### 1. Single-Model Configuration
Used for simple deployments with a single wake word. Fields are placed at the root of the JSON object.

```json
{
  "wake_word": "曼波",
  "model_file": "manbo.onnx",
  "emb_frames": 1,
  "cons_frames": 3
}
```
Sources: [models/README.md:16-23]()

### 2. Multi-Model Configuration
Allows the engine to run multiple classifiers in parallel or handle multi-class output models.

```json
{
  "model_type": "dscnn",
  "mel_time": 98,
  "multi_model": true,
  "models": [
    { "wake_word": "打开灯光", "model_file": "light_on.onnx", "emb_frames": 1, "cons_frames": 3 },
    { "wake_word": "你好电脑", "model_file": "hello_pc.onnx", "emb_frames": 1, "cons_frames": 3 }
  ]
}
```
Sources: [models/README.md:27-35](), [android/README.md:14-24]()

---

## ZIP Bundle Loading (Web SDK)

The Web SDK (`wakeword.js`) supports loading a unified `.zip` bundle. This is particularly useful for Cloud Object Storage (COS) deployments to reduce HTTP requests.

### Implementation Logic
When `engine.load(url)` is called, the SDK performs the following:
1. **Header Check**: It inspects the first few bytes of the response. If it starts with the "PK" signature, it is treated as a ZIP file. [web/README.md:38]()
2. **Extraction**: Uses `jszip.min.js` to extract `model_info.json` and the associated `.onnx` files. [web/README.md:9]()
3. **Memory Mapping**: The ONNX files are converted to Blobs/ArrayBuffers for `onnxruntime-web` consumption.

**Web Loading Sequence**
```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant SDK as "wakeword.js (VoicuteWakeWord)"
    participant JSZip as "jszip.min.js"
    participant ORT as "ort.min.js"

    App->>SDK: load('model.zip', 'mel.onnx')
    SDK->>SDK: fetch('model.zip')
    Note over SDK: Detect PK Header
    SDK->>JSZip: loadAsync(zipData)
    JSZip-->>SDK: file('model_info.json')
    SDK->>SDK: Parse model_info.json
    loop For each model_file
        JSZip-->>SDK: file(model_file)
        SDK->>ORT: InferenceSession.create(modelData)
    end
    SDK-->>App: Ready
```
Sources: [web/README.md:12-28](), [web/README.md:40-49]()

---

## Platform Specifics

### Android Asset Handling
On Android, `model_info.json` and `.onnx` files must be placed in `app/src/main/assets/`. [android/README.md:7]()
To prevent the Android build system from compressing the ONNX models (which prevents memory-mapping), the `build.gradle` must include the `noCompress` directive:

```gradle
androidResources {
    noCompress 'onnx'
}
```
Sources: [android/app/build.gradle:29-31]()

### Parameter Importance: `emb_frames`
The `emb_frames` field is critical. It defines the temporal context of the embedding layer generated during training. If this value does not match the model's internal expectation, the input shapes will mismatch, leading to runtime errors in `onnxruntime` or total failure to recognize the keyword. [models/README.md:61-63]()

---

# Page: Pre-trained Wake Word Models

# Pre-trained Wake Word Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/README.md](models/README.md)
- [models/gugugaga.onnx](models/gugugaga.onnx)
- [models/kaishibofang.onnx](models/kaishibofang.onnx)
- [models/laifu.onnx](models/laifu.onnx)
- [models/manbo.onnx](models/manbo.onnx)
- [models/manbo_voice_model.onnx](models/manbo_voice_model.onnx)
- [models/melspectrogram.onnx](models/melspectrogram.onnx)
- [models/nihaodiannao.onnx](models/nihaodiannao.onnx)

</details>



This page provides a technical deep dive into the pre-trained ONNX models bundled with the `onnx-wakeword` repository. It covers the neural architecture, the specific model variants provided, and the evolution of the model versions.

## Overview

The repository includes a suite of lightweight, high-performance wake word models optimized for edge inference. These models are designed to work in a two-stage pipeline:
1.  **Feature Extraction**: A shared `melspectrogram.onnx` model converts raw 16 kHz PCM audio into Mel spectrogram features [[models/README.md:7-7]]().
2.  **Classification**: Specific wake word models (e.g., `manbo.onnx`) process these features to produce a detection probability [[models/README.md:11-23]]().

### Bundled Models

The following models are provided as demonstration assets from [voicute.com](https://www.voicute.com):

| Wake Word | Model File | Version | Characteristics |
| :--- | :--- | :---: | :--- |
| **Manbo (曼波)** | `manbo.onnx` | v9.3 | Standard high-performance model [[models/README.md:43-43]](). |
| **Manbo (Voice)** | `manbo_voice_model.onnx` | v9.3-voice | Customized with human recordings for higher stability [[models/README.md:44-44]](). |
| **Nihao Diannao** | `nihaodiannao.onnx` | v9.3 | "Hello Computer" in Chinese [[models/README.md:45-45]](). |
| **Kaishi Bofang** | `kaishibofang.onnx` | v9.3 | "Start Playing" command [[models/README.md:46-46]](). |
| **Laifu (来福)** | `laifu.onnx` | v9.3 | Dog name / mascot wake word [[models/README.md:47-47]](). |
| **Gugu Gaga** | `gugugaga.onnx` | v9.3 | Multi-syllabic test word [[models/README.md:48-48]](). |

Sources: [[models/README.md:37-50]]()

---

## Model Architecture

The classifier models (v9.x series) utilize a **DS-CNN (Depthwise Separable Convolutional Neural Network)** backbone. This architecture is chosen for its extreme efficiency on mobile and embedded hardware.

### Key Architectural Features
*   **Backbone**: Depthwise Separable Convolutions to reduce parameter count while maintaining receptive field [[models/manbo_voice_model.onnx:119-130]]().
*   **Skip Connections**: Residual blocks are used to improve gradient flow and feature reuse [[models/manbo_voice_model.onnx:64-69]]().
*   **L2-Normalized Embeddings**: The model maps audio features into a constrained hyperspace, ensuring that the distance between embeddings is meaningful for classification.
*   **Output Head**: A Sigmoid activation function is used for binary classification (Wake Word vs. Background).
*   **Temperature Scaling**: Internal logit scaling is applied to calibrate the output probabilities, ensuring that the `0.0 - 1.0` range is reliable for the L1-L5 detection logic.

### Data Flow Diagram
The following diagram maps the logical flow of audio data through the ONNX model entities.

**Model Inference Data Flow**
```mermaid
graph TD
    subgraph "Audio Processing (melspectrogram.onnx)"
        A["Raw PCM (16kHz)"] --> B["STFT Conv_2/Conv_3"]
        B --> C["Power Spectrogram (Pow_11/Pow_13)"]
        C --> D["Mel Filterbank (MatMul_15)"]
        D --> E["Log Scaling (Log_17)"]
    end

    subgraph "Classifier Backbone (e.g., manbo.onnx)"
        E --> F["Input Conv (input_conv.0)"]
        F --> G["Residual Block 1 (block1/ds1)"]
        G --> H["Depthwise Separable Layers"]
        H --> I["Global Average Pooling"]
    end

    subgraph "Output Head"
        I --> J["L2 Normalization"]
        J --> K["Sigmoid Classifier Head"]
        K --> L["Wake Word Probability (0.0 - 1.0)"]
    end

    style A stroke-dasharray: 5 5
    style L stroke-width:4px
```
Sources: [[models/melspectrogram.onnx:10-73]](), [[models/manbo_voice_model.onnx:54-137]]()

---

## Versioning History

The models have evolved through several iterations to improve robustness against noise and diverse vocal profiles.

| Version | Key Improvements |
| :--- | :--- |
| **v9.3** | **Current Production.** Optimized false-trigger rates and improved multi-timbre coverage (male/female/child) [[models/README.md:56-56]](). |
| **v9.2** | Expanded training data diversity including more background noise profiles [[models/README.md:57-57]](). |
| **v9.1** | Enhanced far-field recognition capabilities for larger room environments [[models/README.md:58-58]](). |
| **v9.0** | Introduction of the new generation architecture, replacing the v8.x legacy models [[models/README.md:59-59]](). |

Sources: [[models/README.md:52-59]]()

---

## Voice-Customized Variant (Voice Model)

The `manbo_voice_model.onnx` is a specialized variant of the standard Manbo model. While standard models are trained primarily on high-quality TTS (Text-to-Speech) data, the "Voice" variant undergoes a hybrid training process:

1.  **Base Training**: Standard TTS-based training for general phonetic coverage.
2.  **Human Weighting**: Real-world human recordings (approx. 50 samples) are added with high weighting.
3.  **Fine-Tuning**: An additional 80 epochs of training are performed on the specific user's voice characteristics [[models/README.md:50-50]]().

**Result**: This variant achieves approximately **17% lower false-trigger rates** and significantly higher stability for users with specific accents or speech patterns [[models/README.md:50-50]]().

---

## Configuration Requirements

For a pre-trained model to function correctly, the `model_info.json` manifest must match the training parameters of the ONNX file.

*   **`emb_frames`**: This parameter defines the temporal context the model expects. It is fixed during training and must be set correctly in the manifest to avoid inference failure [[models/README.md:61-64]]().
*   **`cons_frames`**: Typically set to 3 for demonstration models, this controls how many consecutive frames must exceed the threshold for a detection to trigger [[models/README.md:21-21]]().

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Manifest (model_info.json)"
        M1["'model_file'"] -- "Loads" --> O1["manbo.onnx"]
        M2["'emb_frames'"] -- "Configures" --> E1["Inference Window Size"]
        M3["'wake_word'"] -- "Label" --> L1["UI Display"]
    end

    subgraph "Inference Engine"
        O1 --> P1["ONNX Runtime Session"]
        E1 --> P1
    end
```
Sources: [[models/README.md:16-23]](), [[models/README.md:61-64]]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/bench_fa.py](python/bench_fa.py)
- [python/test_l2_fa.py](python/test_l2_fa.py)

</details>



This page provides an overview of the tools and methodologies used to validate model performance, measure false alarm rates, and debug real-time inference behavior. The testing suite focuses on quantifying the effectiveness of the multi-layer detection logic and ensuring cross-platform consistency.

## Overview of Evaluation Tools

The repository provides three primary tools for testing, each serving a specific stage of the development lifecycle:

1.  **`bench_fa.py`**: A high-level benchmarking tool for computing False Alarms per Hour (FA/h) across multiple models simultaneously using large datasets.
2.  **`test_l2_fa.py`**: A specialized script for isolating and testing the impact of specific detection layers (primarily L2) on false alarm reduction.
3.  **`mic_test.py`**: A real-time CLI utility for interactive debugging, allowing developers to visualize probability scores and toggle detection layers on-the-fly.

### Evaluation Workflow

The recommended workflow for improving a model involves starting with high sensitivity and gradually tightening constraints based on benchmark data.

```mermaid
graph TD
    "Start" --> "mic_test.py"
    "mic_test.py" -- "Check Sensitivity" --> "L1 (Consecutive Frames)"
    "L1 (Consecutive Frames)" -- "High FA Rate?" --> "bench_fa.py"
    "bench_fa.py" -- "Analyze Layers" --> "test_l2_fa.py"
    "test_l2_fa.py" -- "Optimize Params" --> "Final Model"

    subgraph "Code Entities"
    "mic_test.py"
    "bench_fa.py"
    "test_l2_fa.py"
    "L1 (Consecutive Frames)"["DetectionLogic.l1"]
    end
```

**Sources:** [python/README.md:43-53](), [python/bench_fa.py:73-81]()

---

## False Alarm Benchmarking

The primary metric for wake word quality in this project is **FA/h (False Alarms per Hour)**. This is measured using the **AISHELL-1** Chinese speech dataset, which serves as "negative" data (audio containing speech but no wake words).

### `bench_fa.py` Architecture
The benchmark script uses a "sweep and evaluate" architecture to maximize efficiency. It runs computationally expensive ONNX inference once to generate probability and RMS buffers, then applies multiple detection configurations against those buffers.

| Configuration | Layers Enabled | Purpose |
| :--- | :--- | :--- |
| **Raw** | None | Baseline model performance without filtering. |
| **L1 only** | L1 | Tests impact of consecutive frame requirements. |
| **L1+L2** | L1, L2 | Tests peak-to-background ratio filtering. |
| **All L1-L5** | L1, L2, L3, L4, L5 | Measures performance under maximum strictness. |

For details on interpreting the summary table and running large-scale sweeps, see **[False Alarm Benchmarking (bench_fa.py)](#5.1)**.

**Sources:** [python/bench_fa.py:32-68](), [python/bench_fa.py:71-103](), [python/README.md:59-75]()

---

## Layer-Specific and Real-Time Testing

While `bench_fa.py` provides a broad overview, granular testing is required to tune the state-machine parameters within `DetectionLogic`.

### Layer-Specific Testing (`test_l2_fa.py`)
This tool is used to replicate specific evaluation scenarios, such as measuring the effectiveness of the **L2 peak-to-background filter**. It helps prevent "model hallucinations" in extremely quiet environments by tracking the background probability floor (`dl.bg`).

### Real-Time Debugging (`mic_test.py`)
`mic_test.py` provides a terminal-based UI with probability bars. It is the primary tool for verifying that the Python implementation of the pipeline matches the behavior seen in the Android and Web runtimes.

```mermaid
sequenceDiagram
    participant Mic as "Microphone (sounddevice)"
    participant Eng as "WakeWordEngine"
    participant DL as "DetectionLogic"
    participant UI as "CLI Output"

    Mic->>Eng: Raw PCM Audio
    Eng->>Eng: mel_sess.run()
    Eng->>Eng: model_sess.run()
    Eng->>DL: record(prob, word, rms)
    DL->>DL: evaluate()
    DL-->>UI: Probability Bar + Layer Status
```

For details on per-frame probability visualization and layer toggle flags, see **[Layer-Specific Testing (test_l2_fa.py) and mic_test.py](#5.2)**.

**Sources:** [python/test_l2_fa.py:47-55](), [python/test_l2_fa.py:117-126](), [python/wakeword_engine.py:1-25](), [python/README.md:28-41]()

---

## Child Pages
- **[False Alarm Benchmarking (bench_fa.py)](#5.1)**: Deep dive into `bench_fa.py`, AISHELL-1 integration, and the seven standard detection configurations.
- **[Layer-Specific Testing (test_l2_fa.py) and mic_test.py](#5.2)**: Detailed usage of `test_l2_fa.py` for L2 isolation and `mic_test.py` for interactive development.

---

# Page: False Alarm Benchmarking (bench_fa.py)

# False Alarm Benchmarking (bench_fa.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/bench_fa.py](python/bench_fa.py)
- [python/detection_logic.py](python/detection_logic.py)

</details>



The `bench_fa.py` script is a high-performance benchmarking tool designed to measure the **False Alarms per Hour (FA/h)** metric for wake word models [python/bench_fa.py:1-5](). It evaluates model performance against the **AISHELL-1** dataset, a large-scale Mandarin speech corpus, to simulate real-world background noise and non-target speech [python/bench_fa.py:113-115]().

## Purpose and Architecture

The script uses a "compute-once, evaluate-many" architecture. It performs neural network inference once to generate probability and RMS (Root Mean Square) energy traces for a dataset, then sweeps these traces through seven different detection logic configurations to quantify the impact of each filtering layer [python/bench_fa.py:32-103]().

### Data Flow Diagram

The following diagram illustrates the flow from raw AISHELL-1 audio files to the final FA/h summary table.

**Inference and Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["AISHELL-1 WAV Files"] --> B["load_wav()"]
        B --> C["Resample to 16kHz"]
    end

    subgraph "Inference Engine (sweep_file)"
        C --> D["melspectrogram.onnx"]
        D --> E["Feature Map (98x32)"]
        E --> F["Classifier ONNX (e.g., manbo)"]
        F --> G["Probability Trace"]
        C --> H["RMS Energy Trace"]
    end

    subgraph "Detection Sweep (evaluate_sweep)"
        G & H --> I["DetectionLogic Instance"]
        I --> J["Config 1: Raw"]
        I --> K["Config 2: L1 only"]
        I --> L["Config 7: All L1-L5"]
        J & K & L --> M["FA/h Calculation"]
    end

    M --> N["Summary Table Output"]
```
**Sources:** [python/bench_fa.py:32-103](), [python/bench_fa.py:158-180]()

---

## Core Implementation Details

### Audio Processing and Feature Extraction
The script processes audio in sliding windows defined by `AUDIO_WIN` (16,192 samples) with a `HOP` of 640 samples (40ms) [python/bench_fa.py:13-16](). 

1.  **`load_wav(path)`**: Reads audio, downmixes to mono, and resamples to 16kHz using `np.interp` if necessary [python/bench_fa.py:19-29]().
2.  **`sweep_file(...)`**: 
    *   Iterates through the file in windows [python/bench_fa.py:43-45]().
    *   Runs `mel_sess` (melspectrogram.onnx) to extract features [python/bench_fa.py:49]().
    *   Normalizes Mel data with `/ 10.0 + 2.0` to match the training distribution [python/bench_fa.py:53]().
    *   Runs the classifier ONNX session to get the wake word probability [python/bench_fa.py:62]().
    *   Calculates the RMS of the current chunk for energy-based filtering [python/bench_fa.py:65]().

**Sources:** [python/bench_fa.py:13-29](), [python/bench_fa.py:32-68]()

### The Detection Sweep
The `evaluate_sweep` function applies various combinations of the L1-L5 filters defined in `DetectionLogic` [python/detection_logic.py:14-24]().

| Configuration | L1 (Consecutive) | L2 (Peak/BG) | L3 (Cooldown) | L4 (Burst) | L5 (Energy Jump) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Raw** | No | No | No | No | No |
| **L2 only** | No | Yes | No | No | No |
| **L1 only** | Yes | No | No | No | No |
| **L1+L2** | Yes | Yes | No | No | No |
| **L1+L2+L3** | Yes | Yes | Yes | No | No |
| **L1+L2+L5** | Yes | Yes | No | No | Yes |
| **All L1-L5** | Yes | Yes | Yes | Yes | Yes |

**Sources:** [python/bench_fa.py:71-81](), [python/detection_logic.py:1-10]()

---

## Class and Entity Mapping

This diagram maps the high-level benchmarking concepts to the specific classes and functions in the Python implementation.

**Benchmarking Entity Map**
```mermaid
classDiagram
    class "Benchmarking Script" as bench {
        +main()
        +sweep_file()
        +evaluate_sweep()
    }
    class "DetectionLogic" as dl {
        +l1, l2, l3, l4, l5: bool
        +record(prob, word, rms, now_ms)
        +evaluate(word, prob, rms, now_ms)
        +reset()
    }
    class "ONNX Runtime" as ort {
        +InferenceSession()
        +run()
    }

    bench --> dl : "Instantiates per config"
    bench --> ort : "Runs mel and classifier sessions"
    dl --> dl : "Internal state: p_hist, rms_hist"
```
**Sources:** [python/bench_fa.py:8-11](), [python/bench_fa.py:159-161](), [python/detection_logic.py:14-46]()

---

## Usage and Interpretation

### Command Line Interface
The script requires the path to the AISHELL-1 test directory and allows specifying the models and duration [python/bench_fa.py:107-115]().

```bash
python bench_fa.py --aishell-dir /path/to/data_aishell/wav/test --models manbo,nihaodiannao --hours 5
```

### Interpretation of Results
The output is a summary table showing the FA/h for each configuration.
*   **Raw FA/h**: Represents the raw performance of the neural network.
*   **L1/L2 Impact**: Usually provides the most significant drop in false alarms by filtering out transient noise and low-confidence fluctuations [python/detection_logic.py:3-4]().
*   **L5 Impact**: Specifically targets false triggers caused by sudden energy increases in background video or music [python/detection_logic.py:7]().
*   **Target Metric**: For production use, "All L1-L5" should ideally result in `< 0.1 FA/h` on the AISHELL dataset.

**Sources:** [python/bench_fa.py:1-5](), [python/bench_fa.py:71-103](), [python/detection_logic.py:1-10]()

---

# Page: Layer-Specific Testing (test_l2_fa.py) and mic_test.py

# Layer-Specific Testing (test_l2_fa.py) and mic_test.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/detection_logic.py](python/detection_logic.py)
- [python/mic_test.py](python/mic_test.py)
- [python/test_l2_fa.py](python/test_l2_fa.py)

</details>



This page details the specialized Python testing tools used to evaluate the `DetectionLogic` pipeline. `test_l2_fa.py` is designed for batch evaluation of the L2 Peak-to-Background filter against large datasets, while `mic_test.py` provides a real-time diagnostic interface for live microphone testing with configurable layer toggles.

## Layer-Specific Testing (test_l2_fa.py)

`test_l2_fa.py` is a benchmarking utility focused on quantifying the impact of the L2 filter on False Alarm (FA) rates. It replicates the evaluation environment used during the development of the multi-layer filtering system, specifically targeting the AISHELL-1 dataset [python/test_l2_fa.py:1-5]().

### Evaluation Workflow
The script implements a sliding-window inference loop that processes WAV files at 16kHz [python/test_l2_fa.py:20-25](). It calculates the False Alarms per Hour (FA/h) by comparing detections against the total duration of the processed audio [python/test_l2_fa.py:135-136]().

1.  **Audio Loading**: Loads mono 16kHz PCM audio, resampling if necessary [python/test_l2_fa.py:29-44]().
2.  **Windowing**: Uses a stride of 40ms (`HOP_SAMPLES`) to slide a 16192-sample window (`AUDIO_WIN`) across the file [python/test_l2_fa.py:25-26, 83-85]().
3.  **Feature Extraction**: Passes the chunk through `melspectrogram.onnx` [python/test_l2_fa.py:91-92]().
4.  **Inference**: Normalizes the Mel output (`/ 10.0 + 2.0`) and feeds the last 98 frames into the classifier [python/test_l2_fa.py:101-112]().
5.  **Filtering**: Feeds the resulting probability and RMS into `DetectionLogic` to evaluate if a trigger occurs [python/test_l2_fa.py:119-120]().

### The L2 Filter Logic
The L2 filter isolates model fluctuations by maintaining a background Exponential Moving Average (EMA) of non-wake-word probabilities [python/detection_logic.py:43](). A trigger is only permitted if the peak probability within the `PEAK_WIN` (1500ms) is at least 3x the background level [python/detection_logic.py:18, 70-73]().

**Batch Evaluation Flow (test_l2_fa.py)**
```mermaid
graph TD
    subgraph "Data_Ingestion"
        "WAV_Files" --> "load_wav()"
    end

    subgraph "Inference_Loop"
        "load_wav()" --> "Sliding_Window"
        "Sliding_Window" --> "mel_sess.run()"
        "mel_sess.run()" --> "model_sess.run()"
    end

    subgraph "Logic_Evaluation"
        "model_sess.run()" -- "prob" --> "dl.record()"
        "Sliding_Window" -- "rms" --> "dl.record()"
        "dl.record()" --> "dl.evaluate()"
        "dl.evaluate()" -- "L2_Check" --> "Result"
    end

    "Result" --> "FA_Counter"
    "FA_Counter" --> "FA/h_Metric"
```
Sources: [python/test_l2_fa.py:47-126](), [python/detection_logic.py:70-73]()

## Real-Time Debugging (mic_test.py)

`mic_test.py` is a standalone CLI tool for real-time validation. It uses the `sounddevice` library to capture audio and provides visual feedback on the model's confidence levels and the state of the `DetectionLogic` layers [python/mic_test.py:9-13]().

### Key Features
*   **Visual Probability Bar**: Displays a live-updating ASCII bar representing the current wake word probability [python/mic_test.py:107-110]().
*   **Layer Toggles**: Allows enabling or disabling specific layers (L1-L5) via command-line arguments to observe their individual effects on detection [python/mic_test.py:25-30, 65-66]().
*   **Consecutive Frame Counter**: Displays `[current/required]` consecutive frames (`cons_frames`) when the threshold is exceeded [python/mic_test.py:109]().

### Configuration and Execution
The tool maps model filenames to their respective wake word strings for display [python/mic_test.py:49-51](). It defaults to a "safe baseline" of L1 (Consecutive Frames) and L3 (Cooldown) unless the `--all` flag is used [python/mic_test.py:38-46]().

**System Component Mapping**
```mermaid
graph LR
    subgraph "User_Interface"
        "CLI_Args"["argparse"]
        "Visual_Bar"["print(bar)"]
    end

    subgraph "Audio_Engine"
        "SD"["sounddevice.InputStream"]
        "RingBuf"["ring_buffer"]
    end

    subgraph "Processing_Pipeline"
        "ORT_Mel"["mel_sess (melspectrogram.onnx)"]
        "ORT_Cls"["model_sess (classifier.onnx)"]
        "DL"["DetectionLogic (python/detection_logic.py)"]
    end

    "SD" --> "RingBuf"
    "RingBuf" --> "ORT_Mel"
    "ORT_Mel" --> "ORT_Cls"
    "ORT_Cls" -- "prob" --> "DL"
    "DL" -- "result" --> "Visual_Bar"
```
Sources: [python/mic_test.py:19-32](), [python/mic_test.py:107-112](), [python/mic_test.py:115-118]()

## Implementation Details

### DetectionLogic Integration
Both scripts utilize the `DetectionLogic` class, which is a Python port of the Android `DetectionLogic.java` [python/detection_logic.py:1-14](). 

| Layer | Function | Implementation |
| :--- | :--- | :--- |
| **L1** | Transient Filter | Checks for `cons_frames` consecutive hits [python/detection_logic.py:62-68]() |
| **L2** | Fluctuation Filter | Peak must be > 3x `bg` (background EMA) [python/detection_logic.py:70-73]() |
| **L3** | Cooldown | Blocks triggers within 1.5s of the last one [python/detection_logic.py:75]() |
| **L4** | Burst Suppression | Blocks for 5s if 3 triggers occur in 3s [python/detection_logic.py:93-100]() |
| **L5** | Energy Jump | Compares current RMS to pre-trigger RMS window [python/detection_logic.py:79-90]() |

### Data Flow for Probability and RMS
In `mic_test.py`, audio is captured in chunks of `HOP` (640 samples) [python/mic_test.py:17, 115](). The RMS is calculated directly from the `AUDIO_WIN` chunk [python/mic_test.py:100](). This RMS value is critical for the L5 "Energy Jump" filter, which prevents triggers caused by sudden volume increases in background music or video [python/detection_logic.py:7-10, 79-90]().

Sources: [python/detection_logic.py:14-24](), [python/mic_test.py:99-105](), [python/test_l2_fa.py:114-120]()

---

# Page: Glossary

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