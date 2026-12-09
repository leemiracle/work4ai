<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 1 Project Overview · fetched 2026-12-09 -->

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

