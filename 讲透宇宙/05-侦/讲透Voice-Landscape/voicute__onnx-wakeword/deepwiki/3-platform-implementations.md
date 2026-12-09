<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 3 Platform Implementations · fetched 2026-12-09 -->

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

