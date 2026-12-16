<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 6 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/c-api.yaml](.github/workflows/c-api.yaml)
- [.github/workflows/cxx-api.yaml](.github/workflows/cxx-api.yaml)
- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [c-api-examples/CMakeLists.txt](c-api-examples/CMakeLists.txt)
- [cxx-api-examples/CMakeLists.txt](cxx-api-examples/CMakeLists.txt)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [sherpa-onnx/c-api/c-api.cc](sherpa-onnx/c-api/c-api.cc)
- [sherpa-onnx/c-api/c-api.h](sherpa-onnx/c-api/c-api.h)
- [sherpa-onnx/c-api/cxx-api.cc](sherpa-onnx/c-api/cxx-api.cc)
- [sherpa-onnx/c-api/cxx-api.h](sherpa-onnx/c-api/cxx-api.h)
- [sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp](sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp)
- [sherpa-onnx/csrc/hypothesis.cc](sherpa-onnx/csrc/hypothesis.cc)
- [sherpa-onnx/csrc/hypothesis.h](sherpa-onnx/csrc/hypothesis.h)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl.h](sherpa-onnx/csrc/offline-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-transducer-impl.h](sherpa-onnx/csrc/offline-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/online-recognizer-ctc-impl.h](sherpa-onnx/csrc/online-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/online-recognizer-transducer-impl.h](sherpa-onnx/csrc/online-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/online-recognizer.cc](sherpa-onnx/csrc/online-recognizer.cc)
- [sherpa-onnx/csrc/online-recognizer.h](sherpa-onnx/csrc/online-recognizer.h)
- [sherpa-onnx/csrc/online-transducer-decoder.h](sherpa-onnx/csrc/online-transducer-decoder.h)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h)
- [sherpa-onnx/csrc/online-websocket-server-impl.cc](sherpa-onnx/csrc/online-websocket-server-impl.cc)
- [sherpa-onnx/csrc/online-websocket-server-impl.h](sherpa-onnx/csrc/online-websocket-server-impl.h)
- [sherpa-onnx/python/csrc/online-recognizer.cc](sherpa-onnx/python/csrc/online-recognizer.cc)
- [sherpa-onnx/python/sherpa_onnx/online_recognizer.py](sherpa-onnx/python/sherpa_onnx/online_recognizer.py)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



Purpose and scope: This page provides definitions of all codebase-specific terms, abbreviations, model names, and domain concepts used throughout `sherpa-onnx`. It serves as a direct bridge between high-level speech processing terminology and the underlying C++ classes, structs, and data structures in the codebase, with precise code pointers.

---

## 1. ASR (Automatic Speech Recognition) Concepts

### Online Recognizer vs. Offline Recognizer
The core architectural distinction in `sherpa-onnx` is between streaming (Online) and non-streaming (Offline) speech processing.
*   **Online Recognizer**: Designed for real-time streaming audio where input is processed incrementally chunk by chunk. It maintains internal temporal state across chunks using `OnlineStream`.
    *   **Implementation**: `SherpaOnnxOnlineRecognizer` [sherpa-onnx/c-api/c-api.cc:86-88]() and `OnlineRecognizer` [sherpa-onnx/c-api/cxx-api.cc:145-146]().
*   **Offline Recognizer**: Processes a complete, non-streaming audio file or segment in batch mode.
    *   **Implementation**: `OnlineRecognizerImpl` base structures and offline recognizer subclasses [sherpa-onnx/csrc/offline-recognizer-impl.h:65]().

### Decoding Methods
Algorithms used to map neural network emission probabilities (logits) to a sequence of discrete text tokens.
*   **Greedy Search**: Selects the token with the maximum probability at each time step.
    *   **Implementation**: Default setting in `SherpaOnnxOnlineRecognizerConfig` [sherpa-onnx/c-api/c-api.cc:160-164]().
*   **Modified Beam Search**: Maintains multiple active scoring hypotheses in parallel to improve recognition accuracy.
    *   **Implementation**: Configured via `decoding_method` in `OnlineRecognizerConfig` [sherpa-onnx/c-api/cxx-api.h:207-207]().

### Transducer (RNN-T)
A streaming ASR neural network architecture comprising an Encoder, a Prediction Network (Decoder), and a Joiner.
*   **Code Entity**: `SherpaOnnxOnlineTransducerModelConfig` [sherpa-onnx/c-api/c-api.h:188-193]() and `OnlineTransducerModelConfig` [sherpa-onnx/c-api/cxx-api.h:61-68]().

### CTC (Connectionist Temporal Classification)
An acoustic modeling approach that outputs frame-level token probabilities and utilizes a special "blank" token to collapse repeated symbols and silence.
*   **Code Entity**: `OnlineZipformer2CtcModelConfig` [sherpa-onnx/c-api/cxx-api.h:79-82]().

Sources: [sherpa-onnx/c-api/c-api.cc:86-88](), [sherpa-onnx/c-api/c-api.cc:160-164](), [sherpa-onnx/c-api/c-api.h:188-193](), [sherpa-onnx/c-api/cxx-api.cc:145-146](), [sherpa-onnx/c-api/cxx-api.h:61-68](), [sherpa-onnx/c-api/cxx-api.h:79-82](), [sherpa-onnx/c-api/cxx-api.h:207-207](), [sherpa-onnx/csrc/offline-recognizer-impl.h:65]()

---

## 2. Model Architectures & Engines

| Term | Category | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **Paraformer** | ASR | Non-autoregressive fast speech recognition model from Alibaba DAMO Academy. | `OnlineParaformerModelConfig` [sherpa-onnx/c-api/cxx-api.h:71-76]() |
| **Whisper** | ASR | OpenAI's robust sequence-to-sequence speech transcription model. | `OfflineWhisperModelConfig` [sherpa-onnx/csrc/CMakeLists.txt:96-97]() |
| **VITS** | TTS | Variational Inference with Adversarial Learning for End-to-End TTS. | `OfflineTts` configuration and backends [sherpa-onnx/c-api/c-api.cc:46-48]() |
| **Silero VAD** | VAD | High-performance neural Voice Activity Detector. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **Ten VAD** | VAD | Lightweight efficiency-focused voice activity detector. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **T-One CTC** | ASR | Online CTC model. | `OnlineToneCtcModelConfig` [sherpa-onnx/c-api/cxx-api.h:90-94]() |
| **DPDFNet** | Speech Enhancement | Deep Perceptual Feature Denoising Network for speech enhancement. | `OfflineSpeechDenoiserModelConfig` [sherpa-onnx/c-api/cxx-api.cc:17-30]() |
| **UVR** | Source Separation | Ultimate Vocal Remover for source separation. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |
| **Spleeter** | Source Separation | Deezer's source separation library. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |

Sources: [sherpa-onnx/c-api/c-api.cc:31-31](), [sherpa-onnx/c-api/c-api.cc:42-44](), [sherpa-onnx/c-api/c-api.cc:46-48](), [sherpa-onnx/c-api/cxx-api.cc:17-30](), [sherpa-onnx/c-api/cxx-api.h:71-76](), [sherpa-onnx/c-api/cxx-api.h:90-94](), [sherpa-onnx/csrc/CMakeLists.txt:96-97]()

---

## 3. System Architecture: Natural Language Space to Code Entity Space

The following diagrams bridge high-level user tasks to underlying C++ classes and C-API bindings for both ASR and TTS subsystems.

### Diagram: ASR Task Flow from Natural Language to Code Entities
```mermaid
graph TD
    UserAudioInput["UserAudioInput"] -- "WAV/PCM" --> SherpaOnnxOnlineStream["SherpaOnnxOnlineStream"]
    subgraph CppCoreSpace
        SherpaOnnxOnlineStream -- "AcceptWaveform" --> Features["Features"]
        Features -- "Inference" --> OnlineTransducerModel["OnlineTransducerModel"]
        OnlineTransducerModel -- "Logits" --> OnlineTransducerDecoder["OnlineTransducerDecoder"]
        OnlineTransducerDecoder -- "Token IDs" --> SymbolTable["SymbolTable"]
    end
    subgraph CApiLayer
        SymbolTable -- "Text Result" --> SherpaOnnxOnlineRecognizerResult["SherpaOnnxOnlineRecognizerResult"]
    end
    SherpaOnnxOnlineRecognizerResult -- "Final Transcription" --> NaturalLanguageText["NaturalLanguageText"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:86-94](), [sherpa-onnx/c-api/c-api.h:188-193](), [sherpa-onnx/c-api/cxx-api.h:132-133]()

### Diagram: TTS Task Flow from Natural Language to Code Entities
```mermaid
graph TD
    NaturalLanguageText["NaturalLanguageText"] -- "Text Input" --> OfflineTts["OfflineTts"]
    subgraph CppTtsCore
        OfflineTts -- "Phonemization" --> TextFrontend["TextFrontend"]
        TextFrontend -- "Acoustic Model" --> OfflineTtsVitsImpl["OfflineTtsVitsImpl"]
        OfflineTtsVitsImpl -- "Mel Spectrogram" --> Vocoder["Vocoder"]
    end
    subgraph CApiLayerTts
        Vocoder -- "PCM Samples" --> SherpaOnnxGeneratedAudio["SherpaOnnxGeneratedAudio"]
    end
    SherpaOnnxGeneratedAudio -- "Audio Output" --> GeneratedAudioWaveform["GeneratedAudioWaveform"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:46-48](), [sherpa-onnx/c-api/cxx-api.cc:32-51]()

---

## 4. Codebase Specific Terminology

### Stream
An object representing a single incremental processing session. It maintains recurrent hidden states, convolutional context, or transformer caches between successive audio chunks.
*   **Online**: `SherpaOnnxOnlineStream` [sherpa-onnx/c-api/c-api.h:81-85]()
*   **Offline**: `SherpaOnnxOfflineStream` [sherpa-onnx/c-api/c-api.cc:31-31]()

### Symbol Table
A mapping structure that translates integer token IDs output by neural network output layers back into human-readable string representations (characters, subwords, or BPE units).
*   **Implementation**: Configured via `tokens` property in `OnlineModelConfig` [sherpa-onnx/c-api/cxx-api.h:132-133]() and `SymbolTable` [sherpa-onnx/csrc/CMakeLists.txt:151-151]().

### Hotwords / Contextual Biasing
A biasing mechanism that dynamically increases decoding probabilities for domain-specific vocabulary items, names, or command phrases.
*   **Implementation**: Configured via `hotwords_file` and `hotwords_score` in `OnlineRecognizerConfig` [sherpa-onnx/c-api/cxx-api.h:200-210]().

### Endpointing
Heuristic-based detection of utterance termination, allowing the engine to trigger partial/final decodes or reset decoder states.
*   **Implementation**: Controlled by trailing silence rules such as `rule1_min_trailing_silence` [sherpa-onnx/c-api/c-api.cc:172-174]().

Sources: [sherpa-onnx/c-api/c-api.cc:31-31](), [sherpa-onnx/c-api/c-api.cc:172-174](), [sherpa-onnx/c-api/c-api.h:81-85](), [sherpa-onnx/c-api/cxx-api.h:132-133](), [sherpa-onnx/c-api/cxx-api.h:200-210](), [sherpa-onnx/csrc/CMakeLists.txt:151-151]()

---

## 5. Data Flow: Audio Processing Pipeline

This diagram illustrates how raw audio data travels from hardware inputs or file readers through preprocessing, voice activity detection, and recognition engines.

### Diagram: Audio Processing Pipeline Data Flow
```mermaid
graph LR
    subgraph InputLayer
        SherpaOnnxReadWave["SherpaOnnxReadWave"]
        PortAudioOrAlsa["PortAudioOrAlsa"]
    end
    subgraph ProcessingPipeline
        SherpaOnnxLinearResample["SherpaOnnxLinearResample"]
        CircularBuffer["CircularBuffer"]
        VoiceActivityDetector["VoiceActivityDetector"]
        OnlineRecognizer["OnlineRecognizer"]
    end
    SherpaOnnxReadWave --> SherpaOnnxLinearResample
    PortAudioOrAlsa --> SherpaOnnxLinearResample
    SherpaOnnxLinearResample --> CircularBuffer
    CircularBuffer --> VoiceActivityDetector
    VoiceActivityDetector -- "Speech Segments" --> OnlineRecognizer
    OnlineRecognizer --> SherpaOnnxOnlineRecognizerResult["SherpaOnnxOnlineRecognizerResult"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:21-44]()

---

## 6. Abbreviations and Domain Terms

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **TTS** | Text-to-Speech | Synthesizing acoustic speech waveforms from input text. | `OfflineTts` [sherpa-onnx/c-api/c-api.cc:46-48]() |
| **VAD** | Voice Activity Detection | Distinguishing human speech segments from background noise. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **KWS** | Keyword Spotting | Real-time trigger word detection. | `KeywordSpotter` [sherpa-onnx/c-api/c-api.cc:26-26]() |
| **BPE** | Byte Pair Encoding | Subword tokenization algorithm. | `OnlineModelConfig` [sherpa-onnx/c-api/cxx-api.h:142-144]() |
| **SLID** | Spoken Language Identification | Identifying the spoken language of an audio stream. | `SpokenLanguageIdentification` [sherpa-onnx/c-api/c-api.cc:39-39]() |
| **SD** | Speaker Diarization | Partitioning audio streams by speaker identity ("who spoke when"). | `OfflineSpeakerDiarization` [sherpa-onnx/c-api/c-api.cc:50-52]() |
| **SE** | Speech Enhancement | Improving the quality of speech by reducing noise or reverberation. | `OfflineSpeechDenoiser` [sherpa-onnx/c-api/c-api.cc:32-32]() |
| **SS** | Source Separation | Separating different audio sources from a mixed signal. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |
| **AT** | Audio Tagging | Classifying audio events or content. | `AudioTagging` [sherpa-onnx/c-api/c-api.cc:21-21]() |

Sources: [sherpa-onnx/c-api/c-api.cc:21-52](), [sherpa-onnx/c-api/cxx-api.h:142-144]()

---

## 7. Build System & Platform Terms

*   **JNI**: Java Native Interface bridge enabling Android and JVM language integration.
*   **WASM**: WebAssembly target enabling execution inside web browsers and Node.js [sherpa-onnx/c-api/c-api.cc:72-84]().
*   **NPU Backends**: Specialized hardware accelerators including Rockchip RKNN, Qualcomm QNN, and Ascend NPU integration [sherpa-onnx/c-api/c-api.cc:140-142]().
*   **MoveOnly**: C++ RAII wrapper template managing unique ownership of opaque C handles [sherpa-onnx/c-api/cxx-api.h:50-55]().
*   **Execution Provider**: ONNX Runtime hardware execution interface backend (e.g., `cpu`, `cuda`, `coreml`) [sherpa-onnx/c-api/c-api.cc:140-145]().

Sources: [sherpa-onnx/c-api/c-api.cc:72-84](), [sherpa-onnx/c-api/c-api.cc:140-145](), [sherpa-onnx/c-api/cxx-api.h:50-55]()