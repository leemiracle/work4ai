# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [csharp/.gitignore](csharp/.gitignore)
- [img/Supertonic3_HeroImage.png](img/Supertonic3_HeroImage.png)

</details>



## Purpose and Scope

**Supertonic** is a lightning-fast, on-device multilingual text-to-speech (TTS) system designed for local inference with minimal computational overhead [README.md:34]. Powered by ONNX Runtime, it operates completely offline across desktop, browser, mobile, and edge environments without requiring cloud APIs [README.md:34, README.md:41]. This wiki page provides a high-level overview of the Supertonic engine, its multi-language SDK ports, repository structure, and cross-platform navigation. 

For concrete implementation guides regarding weights and downloading assets, see [Getting Started: Models and Assets](#1.1). For deep mathematical and structural details on the underlying model graph and benchmarks, see [Model Architecture and Benchmarks](#1.2).

Sources: `README.md:34-42`

---

## Core Engine Characteristics

Supertonic is engineered around a compact 99M-parameter open-weight checkpoint [README.md:40] optimized via `OnnxSlim` [README.md:66]. Key technical features include:
- **Multilingual Support**: Native synthesis across 31 languages, alongside a language-agnostic mode via `lang="na"` [README.md:39].
- **Expression Tags**: Ten inline control tags (e.g., `<laugh>`, `<breath>`, `<sigh>`) embedded directly in text strings to inject natural vocal nuances [README.md:43].
- **High-Fidelity Audio**: Direct generation of studio-grade 44.1kHz 16-bit WAV audio streams without requiring external upsamplers [README.md:42].
- **Multi-Runtime SDKs**: Native wrappers and CLI interfaces spanning 11 language and platform ecosystems [README.md:44].

Sources: `README.md:39-44`, `README.md:66`

---

## Repository Layout and Multi-Runtime SDKs

The codebase is organized into modular directories representing core runtime engines, server-side ports, client applications, and cross-cutting toolchains. 

```
supertonic/
├── assets/          # Model weights, ONNX graphs, and voice styles
├── py/              # Python reference implementation & CLI (`example_onnx.py`)
├── cpp/             # C++ port with CMake and ONNX Runtime binding (`cpp/CMakeLists.txt`)
├── rust/            # Rust CLI implementation (`rust/src/example_onnx.rs`)
├── go/              # Go FFI implementation (`go/example_onnx.go`)
├── java/            # Java Maven fat-JAR implementation (`java/ExampleONNX.java`)
├── csharp/          # .NET 9 C# implementation (`csharp/ExampleONNX.cs`)
├── nodejs/          # Node.js pure-JS/WASM implementation (`nodejs/example_onnx.js`)
├── swift/           # macOS CLI SwiftPM implementation (`swift/Sources/ExampleONNX.swift`)
├── web/             # Browser-based WebGPU/WASM demo (`web/index.html`)
├── ios/             # SwiftUI iOS mobile client (`ios/ExampleiOSApp`)
└── flutter/         # Cross-platform Flutter client (`flutter/lib/main.dart`)
```

### Natural Language Space to Code Entity Space

The mapping from raw text input (Natural Language Space) to execution graphs and model artifacts (Code Entity Space) across the multi-platform architecture is structured as follows:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[("RawTextWithExpressionTags")]
        Lang["LanguageSelection31LangsOrNa"]
    end

    subgraph "Code Entity Space"
        UP["UnicodeProcessor"]
        CFG["VoiceStyleJSON"]
        OR["OnnxRuntimeSession"]
        WAV["WavAudioOutput44kHz"]
    end

    NL --> UP
    Lang --> UP
    UP -->|ProcessedTokens| OR
    CFG -->|StyleEmbeddings| OR
    OR -->|SynthesizedSpectrogram| WAV
```

Sources: `README.md:34-44`, `cpp/CMakeLists.txt:1-123`, `csharp/.gitignore:1-42`

---

## Architecture and Execution Pipeline

Every port replicates a shared design contract involving Unicode text preprocessing, chunking, style loading, ONNX inference execution via `OnnxRuntimeSession`, and WAV serialization.

```mermaid
graph TD
    subgraph "Inference Pipeline"
        InputText["InputTextString"] --> Preprocess["UnicodeProcessorNorm"]
        Preprocess --> Chunks["TextChunking300Chars"]
        Chunks --> Inference["OnnxRuntimeInferenceLoop"]
        StyleFile["VoiceStyleJSONM1F5"] --> Inference
        Inference --> Audio["WavAudioWriter44kHz"]
    end
```

Sources: `README.md:34-44`

---

## Child Pages Navigation

- **[Getting Started: Models and Assets](#1.1)** — Instructions for downloading model weights from Hugging Face into `assets/`, layout specifications for `assets/onnx/` and `assets/voice_styles/`, per-language asset symlinks, voice styles (`M1-M5`, `F1-F5`), and Voice Builder integration.
- **[Model Architecture and Benchmarks](#1.2)** — Detailed breakdown of the `SupertonicTTS` architecture (speech autoencoder, flow matching, LARoPE, SPFM, RobustSpeechFlow), model evolution across versions 1, 2, and 3, and performance metrics (size, latency, Word Error Rate).

Sources: `README.md:1-79`

---

# Page: Getting Started: Models and Assets

# Getting Started: Models and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/voicebuilder_img.png](img/voicebuilder_img.png)

</details>



## Purpose and Scope

This section covers the foundational asset management required to execute the Supertonic text-to-speech engine locally. It details the exact directory layout (`assets/`, `assets/onnx`, and `assets/voice_styles`), the process for fetching archived model weights from the Hugging Face `supertone-oss-archive` namespace, the role of per-language asset symlinks, the pre-built speaker style configurations (`M1`–`M5`, `F1`–`F5`), and the integration of custom voices generated via the Voice Builder service.

Sources: `README.md:1-79`

---

## Directory Layout and Asset Organization

Supertonic expects a standardized asset tree to resolve ONNX runtime graphs, language tokenizers, and speaker conditioning vectors. The root `assets/` directory acts as the central hub, containing subfolders for compiled ONNX models and JSON-serialized voice styles.

```
assets/
├── onnx/
│   ├── text_encoder.onnx
│   ├── duration_predictor.onnx
│   ├── vector_estimator.onnx
│   └── decoder.onnx
└── voice_styles/
    ├── M1.json
    ├── M2.json
    ├── M3.json
    ├── M4.json
    ├── M5.json
    ├── F1.json
    ├── F2.json
    ├── F3.json
    ├── F4.json
    └── F5.json
```

To support multiple language examples and ports without duplicating heavy binary weights, individual language SDK directories (such as `py/`, `rust/`, `cpp/`, etc.) establish symbolic links pointing back to the central `assets/onnx` and `assets/voice_styles` paths.

```mermaid
graph TD
    Root["Root Directory"] --> Assets["assets/"]
    Assets --> OnnxDir["assets/onnx/"]
    Assets --> VoiceDir["assets/voice_styles/"]
    
    OnnxDir --> Model1["text_encoder.onnx"]
    OnnxDir --> Model2["duration_predictor.onnx"]
    OnnxDir --> Model3["vector_estimator.onnx"]
    OnnxDir --> Model4["decoder.onnx"]
    
    VoiceDir --> StyleM["M1.json - M5.json"]
    VoiceDir --> StyleF["F1.json - F5.json"]

    LangSub["lang_port/assets"] -.->|"Symlink"| Assets
    
    classDef default stroke:#000,fill:#fff;
```

Sources: `README.md:1-79`

---

## Hugging Face Model Weights and Download Mechanics

Because the repository is archived, all runtime model files and weights must be retrieved directly from the `supertone-oss-archive` Hugging Face organization. Supertonic provides three major model iterations, with **Supertonic 3** serving as the current default implementation featuring 31-language support and optimized OnnxSlim graphs.

The model files include:
- `text_encoder.onnx`: Maps normalized token sequences into continuous hidden states.
- `duration_predictor.onnx`: Predicts phonetic durations for flow matching.
- `vector_estimator.onnx`: Estimates velocity fields during flow-matching synthesis.
- `decoder.onnx`: Transforms latent features into high-fidelity 44.1kHz audio waveforms.

```mermaid
graph LR
    HuggingFace["supertone-oss-archive/supertonic-3"] -->|"Hugging Face Hub CLI / Git LFS"| LocalCache["Hugging Face Cache"]
    LocalCache -->|"Populate"| TargetDir["assets/onnx/"]
    
    subgraph CodeSpace
        TargetDir --> TextEnc["text_encoder.onnx"]
        TargetDir --> DurPred["duration_predictor.onnx"]
        TargetDir --> VecEst["vector_estimator.onnx"]
        TargetDir --> Decoder["decoder.onnx"]
    end

    classDef default stroke:#000,fill:#fff;
```

Sources: `README.md:1-79`

---

## Voice Styles (M1–M5 / F1–F5) and Voice Builder

Voice conditioning in Supertonic is decoupled from the core neural network weights. Instead, speaker traits are passed into the inference pipeline via JSON-serialized style vectors (`voice_styles/`). 

### Pre-built Voice Profiles
The repository supplies 10 standard preset voice styles divided into male (`M1` through `M5`) and female (`F1` through `F5`) profiles:
- **Male Profiles**: `M1.json`, `M2.json`, `M3.json`, `M4.json`, `M5.json`
- **Female Profiles**: `F1.json`, `F2.json`, `F3.json`, `F4.json`, `F5.json`

Each JSON file contains multi-dimensional style embeddings that modulate pitch, timbre, and prosody without requiring reference audio clips during inference.

### Custom Voice Builder Integration
For custom voice generation, users leverage the **Voice Builder** web utility to train or convert custom voice profiles. 
1. Users upload or configure voice profiles at `https://supertonic.supertone.ai/voice-builder`.
2. The service exports version-specific JSON style configurations compatible with both Supertonic 2 and Supertonic 3.
3. Custom JSON files are dropped directly into the `assets/voice_styles/` directory and referenced via CLI flags like `--voice-style M1`.

```mermaid
graph TD
    VoiceBuilderWeb["Voice Builder Utility"] -->|"Export JSON"| CustomJSON["Custom Voice JSON"]
    CustomJSON -->|Place File| VoiceStylesDir["assets/voice_styles/"]
    
    VoiceStylesDir --> LoadStyle["LoadStyleFunction"]
    LoadStyle --> InferenceEngine["SupertonicTTS Inference Pipeline"]
    
    PresetM["M1.json - M5.json"] --> VoiceStylesDir
    PresetF["F1.json - F5.json"] --> VoiceStylesDir

    classDef default stroke:#000,fill:#fff;
```

Sources: `README.md:1-79`

---

# Page: Model Architecture and Benchmarks

# Model Architecture and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/metrics/model_size_comparison.png](img/metrics/model_size_comparison.png)
- [img/metrics/runtime_cpu_gpu_latency_memory.png](img/metrics/runtime_cpu_gpu_latency_memory.png)
- [img/metrics/s3_vs_measured_wer_range.png](img/metrics/s3_vs_measured_wer_range.png)
- [img/metrics/supertonic2_vs_3_comparison.png](img/metrics/supertonic2_vs_3_comparison.png)

</details>



## Purpose and Scope

This page details the underlying architecture and performance benchmarks of the Supertonic text-to-speech (TTS) engine. Supertonic is engineered around a compact 99M-parameter open-weight model optimized for ONNX Runtime [README.md:34-40] and OnnxSlim [README.md:66]. It covers the evolution across model versions 1, 2, and 3, its core technical components—including the speech autoencoder, flow matching, LARoPE (Length-Adaptive Rotary Position Embedding), SPFM (Supertonic Flow Matching), and RobustSpeechFlow—and visualizes size, latency, and Word Error Rate (WER) metrics.

Sources: [README.md:34-66]()

---

## Model Generations (Version 1, 2, and 3)

The Supertonic codebase tracks three primary model iterations, each expanding language support and synthesis robustness while maintaining on-device efficiency via ONNX exports:

* **Supertonic 1**: The initial proof-of-concept and baseline architecture establishing the core ONNX runtime pipeline and compact footprint.
* **Supertonic 2**: Expanded language coverage to 5 core languages, introducing refined style conditioning and improved flow-matching steps (`release/supertonic-2` branch) [README.md:63].
* **Supertonic 3**: The mature 31-language release [README.md:46-48] featuring advanced reading accuracy, mitigated repeat/skip failure modes, and v2-compatible public ONNX assets [README.md:61]. Optimized via OnnxSlim [README.md:66], it outputs studio-grade 44.1kHz 16-bit WAV files [README.md:42].

```mermaid
graph TD
  InputText["InputText"] --> Preprocessor["UnicodeProcessor"]
  Preprocessor --> Tokenizer["TokenizationAndExpressionTags"]
  Tokenizer --> ONNXModel["SupertonicOnnxInferenceSession"]
  ONNXModel --> SPFM["SPFM_FlowMatchingEngine"]
  SPFM --> Autoencoder["SpeechAutoencoderDecoder"]
  Autoencoder --> AudioOutput["StudioGrade441kHzWav"]

  subgraph "Model Versions"
    V1["Supertonic 1"]
    V2["Supertonic 2 (5-Lang)"]
    V3["Supertonic 3 (31-Lang)"]
  end
```
Sources: [README.md:34-67]()

---

## Core Architectural Subsystems

Supertonic's inference pipeline relies on specialized subsystems designed for edge execution without cloud dependencies [README.md:34]:

1. **Speech Autoencoder**: Compresses and decompresses acoustic representations between latent space and mel-spectrogram domains, enabling high-fidelity 44.1kHz generation [README.md:42].
2. **Flow Matching & SPFM (Supertonic Flow Matching)**: Replaces traditional autoregressive sampling with continuous normalizing flows. SPFM predicts trajectories from Gaussian noise to target acoustic features over a configurable number of flow steps (`total-step`).
3. **LARoPE (Length-Adaptive Rotary Position Embedding)**: Adapts rotary position embeddings dynamically to varying sequence lengths, ensuring stability across short expression tags (`<laugh>`, `<breath>`, `<sigh>`) [README.md:43] and long paragraphs.
4. **RobustSpeechFlow**: Enhances phonetic alignment and structural robustness, minimizing word skipping and repetition failures across all 31 supported languages [README.md:46-61].

```mermaid
graph TD
  TextInputs["TextAndExpressionTags"] --> TextEncoder["TextEncoderWithLARoPE"]
  TextEncoder --> LatentSpace["LatentConditioningSpace"]
  LatentSpace --> FlowMatching["RobustSpeechFlowAndSPFM"]
  FlowMatching --> AutoDecoder["SpeechAutoencoder"]
  AutoDecoder --> MelOutput["MelSpectrogramAndVocoder"]

  subgraph "Code Entities"
  TextEncoder --> TextEncoderClass["UnicodeProcessor"]
  FlowMatching --> FlowModule["SupertonicFlowMatchingEngine"]
  AutoDecoder --> DecoderModule["OnnxRuntimeSession"]
  end
```
Sources: [README.md:39-44]()

---

## Performance Benchmarks and Metrics

Supertonic's design emphasizes minimal footprint and real-time inference latency across CPUs and edge hardware. Below are the metrics derived from official evaluation artifacts:

### Model Size Comparison
Supertonic maintains a 99M parameter footprint [README.md:40], enabling rapid cold starts and minimal memory consumption compared to larger 0.7B–2B parameter architectures.
* **Artifact Reference**: `img/metrics/model_size_comparison.png`

### Runtime Latency and Memory (CPU vs. GPU)
Optimized via ONNX Runtime execution providers (CPU, WebGPU, WASM), Supertonic delivers real-time synthesis capable of rendering full web pages into audio in under a second [README.md:38].
* **Artifact Reference**: `img/metrics/runtime_cpu_gpu_latency_memory.png`

### Word Error Rate (WER) Ranges
Supertonic 3 achieves lower WER across diverse language sets due to `RobustSpeechFlow` improvements and language-agnostic processing (`lang="na"`) [README.md:39].
* **Artifact Reference**: `img/metrics/s3_vs_measured_wer_range.png`

### Supertonic 2 vs. Supertonic 3 Comparison
Version 3 introduces broader multilingual coverage (31 languages) alongside improved phoneme alignment and reduction in repetition artifacts.
* **Artifact Reference**: `img/metrics/supertonic2_vs_3_comparison.png`

Sources: [README.md:38-40](), [img/metrics/model_size_comparison.png](), [img/metrics/runtime_cpu_gpu_latency_memory.png](), [img/metrics/s3_vs_measured_wer_range.png](), [img/metrics/supertonic2_vs_3_comparison.png]()

---

# Page: Common Inference Pipeline and CLI Contract

# Common Inference Pipeline and CLI Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [py/README.md](py/README.md)

</details>



## Purpose and Scope

This page defines the common inference pipeline and command-line interface (CLI) contract replicated across all 11 language ports in the Supertonic engine. The engine standardizes how input text passes through multilingual normalization, optional long-form chunking or batching, ONNX-based acoustic and vocoder inference steps, and final 44.1kHz WAV serialization [README.md:38-44]().

As a parent page, this document provides a high-level architectural overview. Detailed semantics, edge cases, and code-level port comparisons are delegated to the following child pages:
- **CLI Arguments and Execution Modes** ([CLI Arguments and Execution Modes](#2.1)) — Detailed semantics of `--onnx-dir`, `--total-step`, `--speed`, `--n-test`, `--voice-style`, `--text`, `--lang`, `--save-dir`, and `--batch` [py/README.md:135-149]().
- **Text Preprocessing and Chunking** ([Text Preprocessing and Chunking](#2.2)) — Unicode normalization, emoji and symbol handling, 31 supported languages plus `lang='na'`, expression tags, and 300-character chunking with 0.3-second pauses [README.md:39-43](), [py/README.md:25-29]().
- **Audio Processing Helpers** ([Audio Processing Helpers](#2.3)) — Shared helper modules across implementations handling Short-Time Fourier Transform (STFT), mel spectrogram calculations, style file loading, and WAV container writing [README.md:44]().

---

## High-Level Pipeline Architecture

The Supertonic runtime transforms raw user input into studio-grade audio through a sequential pipeline. The flow maps natural language instructions and unstructured strings onto specific code entities and ONNX execution graphs.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserInput["Raw Text & Voice Style JSON"]
        Langs["31 Languages or lang='na'"]
        Tags["Expression Tags e.g. <laugh>"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CLIParser["CLI Argument Parser py/example_onnx.py"]
        Preprocessor["UnicodeProcessor Normalization & Chunking"]
        InferenceEngine["ONNX Runtime Session py/example_onnx.py"]
        AudioHelper["Audio Processing Helper WAV & STFT"]
    end

    UserInput --> CLIParser
    Langs --> Preprocessor
    Tags --> Preprocessor
    CLIParser --> Preprocessor
    Preprocessor --> InferenceEngine
    InferenceEngine --> AudioHelper
    AudioHelper --> OutputWAV["44.1kHz WAV File"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Pipeline mapping from natural language inputs to code entities and final audio output.*

**Sources:** `README.md:38-44` [README.md:38-44](), `py/README.md:135-149` [py/README.md:135-149]()

---

## 2.1. CLI Arguments and Execution Modes

Every language port exposes a consistent set of command-line flags to configure model paths, inference hyperparameters, generation counts, and batch behaviors. The execution engine supports three primary modes:
1. **Single-Sample Mode**: Processes a single text string with a default or specified voice style, generating multiple test runs if `--n-test` is set [py/README.md:54-66]().
2. **Batch Mode**: Enabled via `--batch`, this mode maps parallel arrays of voice styles and texts directly into the model without automatic text chunking [py/README.md:67-83, 111]().
3. **Long-Form Inference Mode**: Automatically detects texts exceeding character thresholds, splitting them into manageable segments, synthesizing them with interspersed pauses, and concatenating the result into a single output file [py/README.md:97-110]().

For detailed parameter tables, flag constraints, and port-specific execution nuances, see [CLI Arguments and Execution Modes](#2.1).

```mermaid
graph TD
    subgraph Execution_Modes ["Execution Modes"]
        Start["CLI Invocation"] --> ModeCheck{"Check --batch flag"}
        
        ModeCheck -->|False| ChunkCheck{"Text Length > Threshold?"}
        ModeCheck -->|True| BatchExec["Batch Pipeline py/example_onnx.py"]
        
        ChunkCheck -->|Yes| LongForm["Long-Form Chunking Pipeline 300-char segments"]
        ChunkCheck -->|No| SingleExec["Single-Sample Pipeline"]
        
        LongForm --> AudioGen["ONNX Inference Engine"]
        SingleExec --> AudioGen
        BatchExec --> AudioGen
        
        AudioGen --> WAVOut["WAV File Export"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution mode routing logic based on CLI parameters and text length.*

**Sources:** `py/README.md:54-111, 135-149` [py/README.md:54-111, 135-149]()

---

## 2.2. Text Preprocessing and Chunking

Before acoustic inference, all text inputs undergo normalization via the `UnicodeProcessor`. This layer handles Unicode normalization forms, filters or translates unsupported emojis and symbols, maps inline expression tags (such as `<laugh>`, `<breath>`, and `<sigh>`), and assigns language tokens across 31 supported locales or falls back to language-agnostic mode (`lang='na'`) [README.md:39-43](), [py/README.md:25-29]().

For long texts in non-batch execution, the preprocessor segments sentences into blocks of roughly 300 characters, injecting 0.3-second silent pauses between segments to preserve natural prosody and pacing [py/README.md:105-110]().

For complete implementation details on normalization rules, tag parsers, and chunking boundaries, see [Text Preprocessing and Chunking](#2.2).

**Sources:** `README.md:39-43` [README.md:39-43](), `py/README.md:25-29, 97-110` [py/README.md:25-29, 97-110]()

---

## 2.3. Audio Processing Helpers

The final stage of the inference pipeline converts model output tensors into playable audio assets. Across all language implementations, helper modules encapsulate mathematical operations and file I/O routines, including:
- **Mel Spectrogram & STFT**: Converting raw decoder output tensors into high-resolution acoustic representations [README.md:42]().
- **Style Loading**: Parsing JSON voice style configurations (e.g., `M1.json`, `F1.json`) into runtime tensor parameters [py/README.md:61-81]().
- **WAV Writing**: Serializing PCM audio data into 44.1kHz 16-bit uncompressed WAV container formats [README.md:42]().

Codebases implement these helpers via files such as `helper.py`, `helper.js`, `helper.go`, `Helper.cs`, `Helper.java`, `helper.rs`, `Helper.swift`, `helper.cpp`, and `helper.dart` [README.md:44](). For cross-language comparisons of helper class interfaces and utility functions, see [Audio Processing Helpers](#2.3).

**Sources:** `README.md:42, 44` [README.md:42, 44](), `py/README.md:61-81` [py/README.md:61-81]()

---

# Page: CLI Arguments and Execution Modes

# CLI Arguments and Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/README.md](cpp/README.md)
- [csharp/README.md](csharp/README.md)
- [go/README.md](go/README.md)
- [rust/README.md](rust/README.md)

</details>



## Purpose and Scope

This page details the command-line interface (CLI) contract and execution modes implemented across the Supertonic text-to-speech engine ports (Python, C++, Rust, Go, Java, C#, Node.js, and Swift). It covers parameter semantics—such as model path configuration, generation hyperparameters, and text inputs—alongside the architectural divergence between single long-form streaming pipelines and multi-sample batch pipelines.

Sources: `[go/README.md:1-162](), [rust/README.md:1-147](), [cpp/README.md:1-153](), [csharp/README.md:1-128]()`

---

## CLI Argument Semantics

Across all language implementations, command-line flags control hardware target selection, model locations, diffusion hyperparameters, and input data streams. The standard argument set shared by the core CLI binaries (`example_onnx.go`, `example_onnx.rs`, `example_onnx.cpp`, `ExampleONNX.cs`) is structured as follows:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use-gpu` / `-use-gpu` | Flag | `false` | Instructs the ONNX runtime engine to leverage GPU execution providers (e.g., CUDA, DirectML, WebGPU) instead of CPU fallback [go/README.md:148-160](), `[rust/README.md:137-147]()`. |
| `--onnx-dir` / `-onnx-dir` | String | `../assets/onnx` (or relative equivalent) | Filesystem path pointing to the directory containing exported ONNX model weights (`model.onnx`, voice encoders, decoders) [go/README.md:148-160](), `[cpp/README.md:136-147]()`. |
| `--total-step` / `-total-step` | Integer | `8` | Number of Flow Matching / denoising steps executed by the diffusion backbone. Higher values enhance fidelity at the cost of processing latency [go/README.md:148-160](), `[csharp/README.md:107-119]()`. |
| `--speed` / `-speed` | Float | `1.05` | Controls the duration scaling factor of synthesized speech. The recommended operating range is `0.9` to `1.5` [go/README.md:148-160](), `[rust/README.md:137-147]()`. |
| `--n-test` / `-n-test` | Integer | `4` | Number of repeated generation iterations performed per sample for profiling or stability testing [go/README.md:148-160](), `[cpp/README.md:136-147]()`. |
| `--voice-style` / `-voice-style` | String | `../assets/voice_styles/M1.json` | Path(s) to JSON-serialized voice style embeddings. Comma-separated lists are used for batch mode [go/README.md:148-160](), `[rust/README.md:137-147]()`. |
| `--text` / `-text` | String | Built-in default string | Input text or pipe-separated (`|`) string arrays destined for phonetic normalization and synthesis [go/README.md:148-160](), `[cpp/README.md:136-147]()`. |
| `--lang` / `-lang` | String | `en` | Target language code or comma-separated list of codes mapping to one of the 31 supported localization targets [go/README.md:148-160](), `[csharp/README.md:107-119]()`. |
| `--save-dir` / `-save-dir` | String | `results` | Target output directory where generated `.wav` files are written [go/README.md:148-160](), `[rust/README.md:137-147]()`. |
| `--batch` | Flag | `false` | Toggles batch processing mode. When active, automatic long-form text chunking is disabled [go/README.md:148-160](), `[cpp/README.md:136-147]()`. |

Sources: `[go/README.md:148-160](), [rust/README.md:137-147](), [cpp/README.md:136-147](), [csharp/README.md:107-119]()`

---

## Execution Modes

The inference engines execute under two primary operational topologies depending on the presence of the `--batch` flag and the length of the input payload.

### 1. Single vs. Long-Form Pipeline (Default)
When `--batch` is absent, the execution engine assumes a single, potentially long-form string input. 
* **Text Chunking**: The input text is evaluated against sentence and paragraph boundaries, splitting segments exceeding safety thresholds (nominally 300 characters) [go/README.md:129-144](), `[cpp/README.md:118-132]()`.
* **Pause Insertion**: Each extracted chunk is processed sequentially through the ONNX execution provider, and the resulting audio buffers are concatenated with an inserted natural silence pause of `0.3` seconds [go/README.md:129-144]().
* **Target Output**: Produces a single aggregated `.wav` file within the `--save-dir` directory.

### 2. Batch Pipeline (`--batch`)
When the `--batch` flag is explicitly passed, text chunking is completely suppressed.
* **Input Parsing**: `--voice-style`, `--text`, and `--lang` strings are tokenized via delimiter splitting (comma `,` for styles/languages, pipe `|` for texts) [go/README.md:102-108](), `[cpp/README.md:88-96]()`.
* **Constraint Validation**: The number of parsed voice style paths must strictly match the number of parsed text entries [cpp/README.md:148-153]().
* **Execution**: Samples are processed as independent parallel or sequential matrix units within a single runtime invocation [go/README.md:102-115]().

Sources: `[go/README.md:100-145](), [rust/README.md:68-134](), [cpp/README.md:88-133](), [csharp/README.md:59-103]()`

---

## Pipeline Execution Data Flow

The following diagrams bridge the user's natural language command inputs to the concrete code entities handling argument parsing, chunk routing, and ONNX execution across the multi-language ports.

### Diagram 1: Natural Language Space to Code Entity Space (CLI Parsing & Branching)

```mermaid
graph TD
    UserCommand["User CLI Command Execution"] --> ParseArgs["Argument Parser (ParseFlags / parse_args)"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        ParseArgs --> CheckBatch{"Evaluate --batch flag"}
        CheckBatch -- "False (Default)" --> LongFormPipeline["LongFormPipeline / AutoChunkingEngine"]
        CheckBatch -- "True" --> BatchPipeline["BatchInferenceExecutor / ProcessBatch"]
        
        LongFormPipeline --> TextProcessor["UnicodeProcessor / Preprocessor"]
        BatchPipeline --> TextProcessor
        
        TextProcessor --> ChunkSplitter["ChunkSegmenter (max 300 chars)"]
        ChunkSplitter --> OnnxRuntimeSession["OnnxRuntimeEngine (model.onnx)"]
        OnnxRuntimeSession --> AudioBuilder["WavWriter / AudioAssembler (0.3s pause)"]
    end

    AudioBuilder --> OutputWav["Target WAV File (.wav)"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class ParseArgs,LongFormPipeline,BatchPipeline,TextProcessor,ChunkSplitter,OnnxRuntimeSession,AudioBuilder code;
```
Sources: `[go/README.md:100-145](), [rust/README.md:68-134](), [cpp/README.md:88-133]()`

### Diagram 2: Execution Mode Branching and Parameter Flow

```mermaid
graph TD
    CLI["CommandLineInput"] --> StyleLoader["StyleLoader (LoadVoiceStyle JSON)"]
    CLI --> TextPayload["TextPayload (Raw String or Pipe-Delimited)"]
    CLI --> StepConfig["DiffusionConfig (total-step, speed)"]

    subgraph ExecutionDispatch["Code Entity Execution Dispatch"]
        StyleLoader --> Router{Is Batch Mode?}
        TextPayload --> Router
        StepConfig --> Router

        Router -- "No (--batch absent)" --> SingleMode["ExecuteLongFormInference()"]
        Router -- "Yes (--batch present)" --> BatchMode["ExecuteBatchInference()"]

        SingleMode --> Segmenter["UnicodeProcessor.ChunkText()"]
        Segmenter --> LoopChunks["Synthesize Chunks + Insert 0.3s Pause"]

        BatchMode --> ZipArrays["Zip(VoiceStyles, Texts, Langs)"]
        ZipArrays --> LoopBatch["Synthesize Independent Elements"]
    end

    LoopChunks --> FileWriter["Helper.WriteWavFile()"]
    LoopBatch --> FileWriter

    classDef entities fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style ExecutionDispatch fill:#ffffff,stroke:#333,stroke-width:2px;
```
Sources: `[go/README.md:100-145](), [cpp/README.md:88-153](), [csharp/README.md:59-126]()`

---

# Page: Text Preprocessing and Chunking

# Text Preprocessing and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/helper.js](nodejs/helper.js)
- [py/helper.py](py/helper.py)
- [web/helper.js](web/helper.js)

</details>



## Purpose and Scope

This page documents the text preprocessing, normalization, and chunking pipeline in Supertonic. Before raw text can be consumed by ONNX inference sessions (such as duration prediction and text encoding), it must undergo rigorous cleaning, Unicode normalization, special symbol replacement, expression expansion, language tagging, and index mapping. For long-form text generation, inputs are partitioned into chunks (typically bounded at 300 characters) with inserted 0.3-second pauses to maintain natural pacing and prevent memory or tensor dimension overflows.

Sources: `py/helper.py:16-132](), [web/helper.js:13-136](), [nodejs/helper.js:13-128]()

---

## Language Support and the `na` Language Flag

Supertonic supports multilingual Text-to-Speech across 31 standard language codes plus a special neutral/auxiliary language tag (`'na'`). The complete array of supported languages is defined in the shared helper modules:

* Supported Languages: `en`, `ko`, `ja`, `ar`, `bg`, `cs`, `da`, `de`, `el`, `es`, `et`, `fi`, `fr`, `hi`, `hr`, `hu`, `id`, `it`, `lt`, `lv`, `nl`, `pl`, `pt`, `ro`, `ru`, `sk`, `sl`, `sv`, `tr`, `uk`, `vi`, and `na`.
* The `na` tag serves as a language-agnostic or neutral fallback token utilized when processing code-mixed text or non-standard phonemic inputs.

```python
AVAILABLE_LANGS = [
    "en", "ko", "ja", "ar", "bg", "cs", "da", "de", "el", "es", "et", 
    "fi", "fr", "hi", "hr", "hu", "id", "it", "lt", "lv", "nl", "pl", 
    "pt", "ro", "ru", "sk", "sl", "sv", "tr", "uk", "vi", "na"
]
```

Sources: `py/helper.py:13-13](), [web/helper.js:4-4](), [nodejs/helper.js:8-8]()

---

## `UnicodeProcessor` Normalization and Cleaning Pipeline

The `UnicodeProcessor` class handles all text sanitization before character ID conversion. The preprocessing pipeline executes sequentially through normalization, regex filtering, symbol substitution, spacing correction, and XML-style language tagging.

```mermaid
graph TD
    subcode["Natural Language Input Space"]
    RawInput["Raw Text & Language Code"] --> NFKD["Unicode normalize NFKD"]
    NFKD --> Emoji["Remove Unicode Emojis"]
    Emoji --> Symbols["Replace Dashes & Special Symbols"]
    Symbols --> Expressions["Expand Expressions (@, e.g., i.e.,)"]
    Expressions --> Punctuation["Fix Punctuation Spacing"]
    Punctuation --> Quotes["Collapse Duplicate Quotes & Spaces"]
    Quotes --> Terminator["Ensure Trailing Punctuation"]
    Terminator --> LangTag["Wrap with <lang>...</lang> Tags"]
    LangTag --> CodeOutput["Unicode Index Mapping & Text Mask"]

    style RawInput fill:none
    style CodeOutput fill:none
```
Sources: `py/helper.py:16-105](), [web/helper.js:13-118](), [nodejs/helper.js:13-100]()

### Step-by-Step Preprocessing Logic

1. **Unicode Normalization**: Text is normalized using compatibility decomposition (`NFKD`) to standardize accented characters and combining marks [py/helper.py:21-23](), [web/helper.js:37-39]().
2. **Emoji Removal**: A broad Unicode regex pattern strips emoticons, pictographs, transport symbols, and supplemental symbols [py/helper.py:25-41](), [web/helper.js:41-43]().
3. **Symbol and Dash Replacement**: En-dashes (`–`), em-dashes (`—`), and non-breaking hyphens (`‑`) are mapped to standard ASCII hyphens (`-`). Underscores (`_`), brackets (`[]`), vertical bars (`|`), slashes (`/`), and directional arrows (`→`, `←`) are converted to spaces [py/helper.py:43-62](), [web/helper.js:45-67](). Special symbols like hearts (`♥`, `☆`, `♡`), copyright signs (`©`), and backslashes (`\`) are deleted [py/helper.py:66-67](), [web/helper.js:69-70]().
4. **Expression Expansion**: Common shorthand expressions are expanded for correct phonemization:
   * `@` $\rightarrow$ ` at `
   * `e.g.,` $\rightarrow$ `for example, `
   * `i.e.,` $\rightarrow$ `that is, ` [py/helper.py:69-76](), [web/helper.js:72-80]()
5. **Punctuation Spacing & Quote Collapse**: Spacing preceding commas, periods, exclamation marks, question marks, semicolons, colons, and single quotes is corrected [py/helper.py:78-85](), [web/helper.js:82-90](). Consecutive duplicate quotes (`""`, `''`, ````) are collapsed [py/helper.py:87-93](), [web/helper.js:91-100]().
6. **Trailing Punctuation Enforcement**: If the text does not terminate with standard terminal punctuation, quotes, or closing brackets (`[.!?;:,'\"')\]}…。」』】〉》›»]`), a period (`.`) is automatically appended [py/helper.py:98-100](), [web/helper.js:105-108]().
7. **Language Tag Wrapping**: After validating that the target language exists in `AVAILABLE_LANGS`, the text is wrapped in XML-style language tags: `<lang>text</lang>` [py/helper.py:102-104](), [web/helper.js:110-117]().

Sources: `py/helper.py:16-105](), [web/helper.js:13-118]()

---

## Unicode Indexing and Tensor Conversion

Once preprocessed, the tagged text string is converted into integer token IDs using a pre-loaded JSON indexer dictionary (`unicode_indexer_path`), and an attention mask is constructed.

```mermaid
classDiagram
class UnicodeProcessor {
    +dict indexer
    +__init__(unicode_indexer_path: str)
    +_preprocess_text(text: str, lang: str) str
    +_text_to_unicode_values(text: str) np.ndarray
    +_get_text_mask(text_ids_lengths: np.ndarray) np.ndarray
    +__call__(text_list: list, lang_list: list) tuple
}
class TextToSpeech {
    +UnicodeProcessor text_processor
    +sample_noisy_latent(duration: np.ndarray) tuple
    +_infer(text_list: list, lang_list: list, style: Style, total_step: int, speed: float) tuple
}
UnicodeProcessor --> TextToSpeech : "Supplies text_ids & text_mask"
```
Sources: `py/helper.py:16-132](), [web/helper.js:13-136]()

### Key Functions and Methods
* `_text_to_unicode_values(text)`: Converts string characters into an array of 16-bit integer Unicode code points (`ord()`) [py/helper.py:111-115]().
* `__call__(text_list, lang_list)`: Maps code points through `self.indexer`, pads sequences to the maximum length in the batch (`maxLen`), and returns `text_ids` alongside `text_mask` [py/helper.py:117-131](), [web/helper.js:18-35]().

Sources: `py/helper.py:111-131](), [web/helper.js:18-35]()

---

## Long-Form Chunking and Pause Injection

When synthesizing paragraphs or long documents, the inference engine applies text chunking strategies to split inputs into manageable segments:
* **Character Limit**: Text segments are chunked at approximately **300 characters** to ensure stable duration estimation and latent generation within ONNX memory bounds.
* **Pause Insertion**: A **0.3-second silence pause** is injected between consecutive chunks during long-form audio concatenation to preserve natural prosody and breathing room.

Sources: `README.md:1-100]()` ( contextual inference contract ), `py/helper.py:177-190]()

---

# Page: Audio Processing Helpers

# Audio Processing Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/helper.cpp](cpp/helper.cpp)
- [cpp/helper.h](cpp/helper.h)
- [csharp/Helper.cs](csharp/Helper.cs)
- [flutter/lib/helper.dart](flutter/lib/helper.dart)
- [go/helper.go](go/helper.go)
- [java/Helper.java](java/Helper.java)
- [rust/src/helper.rs](rust/src/helper.rs)
- [swift/Sources/Helper.swift](swift/Sources/Helper.swift)

</details>



The audio processing helper modules form the cross-language foundation of the Supertonic TTS engine. Replicated across all supported ports (Python, C++, Rust, Go, Java, C#, Node.js, Swift, and Flutter), these helpers standardize configuration parsing, voice style loading, text preprocessing, Unicode indexing, mask generation, and WAV file output. 

This page details the implementation architecture, data structures, and algorithms shared across `cpp/helper.cpp` [cpp/helper.cpp:1-188](), `csharp/Helper.cs` [csharp/Helper.cs:1-59](), `go/helper.go` [go/helper.go:1-100](), `rust/src/helper.rs` [rust/src/helper.rs:1-73](), `swift/Sources/Helper.swift` [swift/Sources/Helper.swift:1-42](), `java/Helper.java` [java/Helper.java:1-63](), and `flutter/lib/helper.dart` [flutter/lib/helper.dart:1-50]().

---

## 1. Configuration Parsing and Model Parameters

All helper modules define standardized configuration structures to load model metadata from `tts.json` and associated asset files. These configurations control audio sample rates, base chunk sizes, and network dimensions.

```
Config Schema
├── ae (Audio Encoder / Vocoder Settings)
│   ├── sample_rate (e.g. 24000)
│   └── base_chunk_size
└── ttl (Text-To-Latent Settings)
    ├── chunk_compress_factor
    └── latent_dim
```

Configuration parsing is implemented natively in each language port. For example, the Rust implementation deserializes JSON configs via `serde` [rust/src/helper.rs:28-53](), while C++ uses `nlohmann/json` [cpp/helper.h:17-27]() and Go uses standard library `encoding/json` [go/helper.go:25-84]().

Sources: [cpp/helper.h:17-27](), [rust/src/helper.rs:28-53](), [csharp/Helper.cs:23-39](), [go/helper.go:25-84]()

---

## 2. Voice Style Data Loading

Voice styles define speaker characteristics (timbre, prosody) through multidimensional tensors partitioned into text-to-latent (`style_ttl`) and duration predictor (`style_dp`) components. 

```
Voice Style JSON Payload
├── style_ttl
│   ├── data: [][][]float (tensor values)
│   ├── dims: []int64 (tensor shape dimensions)
│   └── type: "float32"
└── style_dp
    ├── data: [][][]float
    ├── dims: []int64
    └── type: "float32"
```

The style structures are loaded into memory and passed into the ONNX session inputs during inference. In Swift and C#, these components are mapped directly to native structs (`VoiceStyleData` and `StyleComponent`) using codable/serializer utilities [csharp/Helper.cs:45-59](), [swift/Sources/Helper.swift:30-41]().

Sources: [csharp/Helper.cs:45-59](), [rust/src/helper.rs:59-71](), [swift/Sources/Helper.swift:30-41](), [go/helper.go:86-98]()

---

## 3. Unicode Text Processing and Normalization

The `UnicodeProcessor` class is responsible for transforming raw input strings into numerical token IDs and attention masks. Because different runtime languages handle Unicode normalization differently, each helper module implements equivalent normalization rules (NFKD compatibility decomposition), emoji stripping, symbol substitution, and punctuation correction.

### Preprocessing Pipeline
1. **Normalization**: Applies compatibility decomposition (`NFKD`) to standardize characters and decompose accented Latin characters or Hangul syllables into Jamo components [cpp/helper.cpp:52-58](), [rust/src/helper.rs:122-125](), [swift/Sources/Helper.swift:86-88](), [flutter/lib/helper.dart:111-129]().
2. **Emoji Removal**: Filters out standard Unicode emoji ranges (`0x1F600–0x1F64F`, `0x1F300–0x1F5FF`, etc.) via regex or explicit scalar filtering [csharp/Helper.cs:80-125](), [rust/src/helper.rs:126-129](), [swift/Sources/Helper.swift:90-107]().
3. **Symbol Replacements**: Maps typographic dashes (`–`, `—`), smart quotes (`“`, `”`), and brackets to standard ASCII equivalents [cpp/helper.cpp:64-95](), [csharp/Helper.cs:136-161]().
4. **Expression Expansions**: Expands abbreviations and symbols (e.g., `@` to ` at `, `e.g.,` to `for example,`) [cpp/helper.cpp:114-126](), [rust/src/helper.rs:161-170]().
5. **Punctuation & Termination**: Fixes spacing around punctuation and ensures text terminates with a valid sentence boundary [cpp/helper.cpp:128-175](), [swift/Sources/Helper.swift:151-184]().

```mermaid
graph TD
    A["RawInputText"] --> B["UnicodeProcessor_call"]
    B --> C["preprocessText_NFKD"]
    C --> D["RemoveEmojis_Filter"]
    D --> E["Symbol_And_Dash_Replacement"]
    E --> F["Expression_Expansion"]
    F --> G["Punctuation_Spacing_Fix"]
    G --> H["UnicodeIndexer_Lookup"]
    H --> I["TextIDs_And_Mask"]

    subgraph "Natural Language Space"
        A
        C
        D
        E
        F
        G
    end

    subgraph "Code Entity Space"
        B
        H
        I
    end
```
Sources: [cpp/helper.cpp:48-176](), [csharp/Helper.cs:65-125](), [rust/src/helper.rs:77-120](), [swift/Sources/Helper.swift:45-84](), [flutter/lib/helper.dart:111-129]()

---

## 4. Mask Generation and Audio Utilities

Once text is tokenized and length vectors are computed, helper functions generate attention masks (`lengthToMask`) and latent masks (`getLatentMask`) to handle variable-length tensor batches in ONNX Runtime.

```mermaid
graph TD
    A["InputLengths_Or_WavLengths"] --> B["lengthToMask_Or_getLatentMask"]
    B --> C["ComputeMaxLen"]
    C --> D["AllocateTensorBuffer_Float32"]
    D --> E["PopulateMask_Binary_Or_Float"]
    E --> F["OrtValue_Tensor_Creation"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end
```
Sources: [cpp/helper.h:142-150](), [rust/src/helper.rs:116-116](), [go/helper.go:150-150]()

### WAV File Writing
All ports provide WAV export utilities (`writeWavFile` / `Hound` / `go-audio`) to serialize 24kHz float audio buffers into standard PCM 16-bit or 32-bit floating-point WAV files [rust/src/helper.rs:13](), [go/helper.go:15-16](), [cpp/helper.h:188-192]().

Sources: [cpp/helper.h:188-192](), [rust/src/helper.rs:13](), [go/helper.go:15-16]()

---

# Page: Native and Server-Side Ports

# Native and Server-Side Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-UI command-line implementations and their respective build systems across the supported language ports. Supertonic maintains lightweight command-line interface (CLI) examples in eight different programming languages and runtimes, all leveraging ONNX Runtime to execute the core 99M-parameter text-to-speech models locally. 

Each port implements the shared inference contract (text preprocessing, tokenization, ONNX session execution, and WAV audio assembly) using idiomatic language constructs and native ONNX Runtime bindings. For detailed implementation mechanics, build configurations, and dependency management for a specific language, refer to the corresponding child pages.

Sources: [README.md:34-45]()

---

## Architecture and Port Overview

The native ports share a common architectural pattern: parsing command-line flags, normalizing input text, invoking ONNX models for acoustic and vocoder steps, and writing standard 44.1kHz 16-bit WAV files.

```mermaid
graph TD
    UserCLI["User CLI Input"] --> PythonPort["Python py/example_onnx.py"]
    UserCLI --> CppPort["C++ cpp/example_onnx.cpp"]
    UserCLI --> RustPort["Rust rust/src/example_onnx.rs"]
    UserCLI --> GoPort["Go go/example_onnx.go"]
    
    PythonPort --> PyHelper["py/helper.py"]
    CppPort --> CppHelper["cpp/helper.cpp"]
    RustPort --> RustHelper["rust/src/helper.rs"]
    GoPort --> GoHelper["go/helper.go"]
    
    PyHelper --> ONNXRuntime["ONNX Runtime Engine"]
    CppHelper --> ONNXRuntime
    RustHelper --> ONNXRuntime
    GoHelper --> ONNXRuntime
```
*Figure 1: Natural Language Space to Code Entity Mapping for Systemic CLI Execution (Python, C++, Rust, Go)*

Sources: [README.md:34-44]()

```mermaid
graph TD
    UserCLI["User CLI Input"] --> JavaPort["Java java/ExampleONNX.java"]
    UserCLI --> CSharpPort["C# csharp/ExampleONNX.cs"]
    UserCLI --> NodePort["Node.js nodejs/example_onnx.js"]
    UserCLI --> SwiftPort["Swift swift/Sources/ExampleONNX.swift"]
    
    JavaPort --> JavaHelper["java/Helper.java"]
    CSharpPort --> CSharpHelper["csharp/Helper.cs"]
    NodePort --> NodeHelper["nodejs/helper.js"]
    SwiftPort --> SwiftHelper["swift/Sources/Helper.swift"]
    
    JavaHelper --> ONNXRuntime["ONNX Runtime Engine"]
    CSharpHelper --> ONNXRuntime
    NodeHelper --> ONNXRuntime
    SwiftHelper --> ONNXRuntime
```
*Figure 2: Natural Language Space to Code Entity Mapping for Systemic CLI Execution (Java, C#, Node.js, Swift)*

Sources: [README.md:34-44]()

---

### 3.1 Python Example

The Python port serves as the reference implementation for Supertonic. It includes complete scripts for running raw ONNX inference (`py/example_onnx.py`) as well as utilizing the installable PyPI package wrapper (`example_pypi.py`). Dependency management is handled via `uv` or standard `pip` configurations defined in `pyproject.toml` and requirements files, supporting local execution and local HTTP server utilities (`supertonic serve`).

For details, see [Python Example](#3.1).

Sources: [README.md:59-64]()

---

### 3.2 C++ Example

The C++ port provides high-performance, low-latency execution using `cpp/example_onnx.cpp` alongside `cpp/helper.cpp` and `cpp/helper.h`. The build system relies on CMake to integrate native ONNX Runtime C++ APIs and `nlohmann/json` for metadata and voice style parsing.

For details, see [C++ Example](#3.2).

Sources: [README.md:44]()

---

### 3.3 Rust Example

The Rust port implements memory-safe native inference using `rust/src/example_onnx.rs` and `rust/src/helper.rs`. Cargo manages compilation profiles, enabling optimized release binaries that interface directly with the ONNX Runtime crate.

For details, see [Rust Example](#3.3).

Sources: [README.md:44]()

---

### 3.4 Go Example

The Go port uses foreign function interface (FFI) bindings via `go/example_onnx.go` and `go/helper.go`. It requires the `ONNXRUNTIME_LIB_PATH` environment variable to locate shared runtime libraries, with dependency resolution tracked through `go.mod` and `go.sum`.

For details, see [Go Example](#3.4).

Sources: [README.md:44]()

---

### 3.5 Java Example

The Java port packages enterprise-ready inference logic in `java/ExampleONNX.java` and `java/Helper.java`. Build and dependency orchestration are managed through Maven via `pom.xml`, supporting fat JAR packaging for portable deployment.

For details, see [Java Example](#3.5).

Sources: [README.md:44]()

---

### 3.6 C# (.NET) Example

The C# port targets modern .NET 9.0 runtimes through `csharp/Supertonic.csproj`, executing synthesis via `csharp/ExampleONNX.cs` and supporting utility routines in `csharp/Helper.cs`.

For details, see [C# (.NET) Example](#3.6).

Sources: [README.md:44]()

---

### 3.7 Node.js Example

The Node.js port executes text-to-speech pipelines using `nodejs/example_onnx.js` and `nodejs/helper.js`. It features pure-JavaScript WAV file generation and specialized performance considerations for mel-spectrogram handling under Node runtimes.

For details, see [Node.js Example](#3.7).

Sources: [README.md:44]()

---

### 3.8 Swift (macOS CLI) Example

The Swift port delivers a native macOS command-line tool via Swift Package Manager, utilizing `swift/Sources/ExampleONNX.swift` and `swift/Sources/Helper.swift` alongside locked dependency states in `Package.resolved`.

For details, see [Swift (macOS CLI) Example](#3.8).

Sources: [README.md:44]()

---

# Page: Python Example

# Python Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/README.md](py/README.md)
- [py/example_onnx.py](py/example_onnx.py)
- [py/example_pypi.py](py/example_pypi.py)
- [py/helper.py](py/helper.py)
- [py/pyproject.toml](py/pyproject.toml)
- [py/requirements.txt](py/requirements.txt)
- [py/uv.lock](py/uv.lock)

</details>



## Purpose and Scope

This page documents the Python implementation of the Supertonic TTS inference pipeline. It covers two primary execution paths: the direct ONNX Runtime wrapper via `py/example_onnx.py`, and the high-level PyPI package integration via `py/example_pypi.py`. It details environment setup using `uv` or `pip`, project metadata in `py/pyproject.toml`, and helper implementations for text processing and ONNX execution in `py/helper.py`.

Sources: [py/README.md:1-157](), [py/example_onnx.py:1-116](), [py/example_pypi.py:1-22](), [py/helper.py:1-190](), [py/pyproject.toml:1-20]()

---

## Environment Setup and Package Management

The Python environment can be managed via modern `uv` workflows or traditional `pip` configurations. 

### Dependencies
The project dependencies are defined in `py/pyproject.toml` and mirrored in `py/requirements.txt`:
- `onnxruntime==1.23.1` [py/pyproject.toml:7]()
- `numpy>=1.26.0` [py/pyproject.toml:8]()
- `soundfile>=0.12.1` [py/pyproject.toml:9]()
- `librosa>=0.10.0` [py/pyproject.toml:10]()
- `PyYAML>=6.0` [py/pyproject.toml:11]()

### Installation Commands
To set up the workspace using `uv`:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
```
Alternatively, using traditional `pip`:
```bash
pip install -r requirements.txt
```

Sources: [py/README.md:33-51](), [py/pyproject.toml:1-12](), [py/requirements.txt:1-5]()

---

## Core Inference Scripts

### ONNX Runtime CLI Example (`py/example_onnx.py`)
The script `py/example_onnx.py` acts as a command-line interface for running raw ONNX models without higher-level abstraction libraries. 

Key execution phases in `py/example_onnx.py`:
1. **Argument Parsing**: `parse_args()` configures flags such as `--use-gpu`, `--onnx-dir`, `--total-step`, `--speed`, `--n-test`, `--batch`, `--voice-style`, `--text`, `--lang`, and `--save-dir` [py/example_onnx.py:9-70].
2. **Model Initialization**: `load_text_to_speech()` loads the ONNX sessions (`dp_ort`, `text_enc_ort`, `vector_est_ort`, `vocoder_ort`) [py/example_onnx.py:92] and [py/helper.py:140-155].
3. **Style Loading**: `load_voice_style()` loads JSON voice configuration vectors [py/example_onnx.py:95].
4. **Inference Loop**: Iterates through test counts (`n_test`) [py/example_onnx.py:98], invoking either `text_to_speech.batch(...)` or standard `text_to_speech(...)` [py/example_onnx.py:101-108].
5. **Audio Export**: Writes output arrays to disk using `soundfile.write` [py/example_onnx.py:113-114].

```mermaid
graph TD
    A["CLI Arguments"] --> B["parse_args()"]
    B --> C["load_text_to_speech()"]
    B --> D["load_voice_style()"]
    C --> E["TextToSpeech Instance"]
    D --> F["Style Instance"]
    E --> G{"batch Flag?"}
    F --> G
    G -- "True" --> H["text_to_speech.batch()"]
    G -- "False" --> I["text_to_speech()"]
    H --> J["soundfile.write()"]
    I --> J
```
*Diagram 1: Natural Language Space to Code Entity Space — ONNX Execution Pipeline*

Sources: [py/example_onnx.py:1-116](), [py/helper.py:140-190]()

### PyPI Package Example (`py/example_pypi.py`)
For users consuming the packaged `supertonic` distribution, `py/example_pypi.py` demonstrates a simplified integration utilizing the high-level `TTS` client:

- Initializes the `TTS` engine pointing to the model assets directory [py/example_pypi.py:6-7].
- Retrieves specific voice vectors via `tts.get_voice_style(voice_name="M4")` [py/example_pypi.py:10].
- Invokes `tts.synthesize(text, lang="en", voice_style=style)` to return raw NumPy audio arrays and durations [py/example_pypi.py:14].

Sources: [py/example_pypi.py:1-22]()

---

## Helper Utilities and Text Processing (`py/helper.py`)

The helper module handles text normalization, Unicode indexing, and orchestration of ONNX inference sessions.

### `UnicodeProcessor`
`UnicodeProcessor` handles input sanitization, emoji filtering, punctuation correction, and wrapping strings in language tags [py/helper.py:16-132].
- Normalizes input strings via `normalize("NFKD", text)` [py/helper.py:23].
- Removes wide-range Unicode emojis using a compiled regular expression `emoji_pattern` [py/helper.py:26-41].
- Replaces special dashes, quotes, and symbols [py/helper.py:44-67].
- Expands common abbreviations like `e.g.,` and `i.e.,` [py/helper.py:70-76].
- Validates the target language against `AVAILABLE_LANGS` (supporting 31 languages plus `na`) [py/helper.py:13, 102-103].
- Encloses text in format tags: `<lang>text</lang>` [py/helper.py:104].
- Maps characters to index values defined by an external indexer file [py/helper.py:18-19, 128].

### `TextToSpeech` and `Style`
- `Style` encapsulates TTL and duration predictor ONNX tensor arrays (`style_ttl_onnx`, `style_dp_onnx`) [py/helper.py:134-138].
- `TextToSpeech` coordinates inference across four ONNX Runtime sessions: `dp_ort`, `text_enc_ort`, `vector_est_ort`, and `vocoder_ort` [py/helper.py:140-155].

```mermaid
graph TD
    A["Raw Text & Lang"] --> B["UnicodeProcessor._preprocess_text()"]
    B --> C["UnicodeProcessor.__call__()"]
    C --> D["TextToSpeech._infer()"]
    D --> E["dp_ort (Duration Predictor)"]
    D --> F["text_enc_ort (Text Encoder)"]
    D --> G["vector_est_ort (Vector Estimator)"]
    G --> H["vocoder_ort (Vocoder)"]
    H --> I["Audio Waveform Array"]
```
*Diagram 2: Text-to-Speech Data Flow through Preprocessor and ONNX Sessions*

Sources: [py/helper.py:1-190]()

---

# Page: C++ Example

# C++ Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/README.md](cpp/README.md)
- [cpp/helper.cpp](cpp/helper.cpp)
- [cpp/helper.h](cpp/helper.h)
- [csharp/.gitignore](csharp/.gitignore)

</details>



## Purpose and Scope

This page details the C++ implementation of the Supertonic text-to-speech inference pipeline located in `cpp/`. The implementation provides high-performance on-device inference using the ONNX Runtime C++ API and `nlohmann/json` for configuration parsing. It includes text preprocessing via `UnicodeProcessor`, voice style management via `Style`, and text-to-speech generation via `TextToSpeech` [`cpp/helper.h:32-139`]().

Sources: `cpp/README.md`, `cpp/helper.h`, `cpp/CMakeLists.txt`

---

## Build System and Dependencies

The C++ port is managed through CMake (`cpp/CMakeLists.txt`) [cpp/CMakeLists.txt:1-122]() and targets C++17 with optimization flags (`-O3 -DNDEBUG -ffast-math`) [cpp/CMakeLists.txt:4-13](). 

### External Dependencies
1. **ONNX Runtime**: Loaded via CMake config, `pkg-config`, or manual header/library search paths (`onnxruntime_cxx_api.h`) [cpp/CMakeLists.txt:21-62]().
2. **nlohmann/json**: Modern C++ JSON library (`nlohmann/json.hpp`) required for parsing voice styles and configuration metadata [cpp/helper.cpp:10](), [cpp/CMakeLists.txt:64-65]().
3. **OpenMP**: Optionally enabled for parallel loop execution if available [cpp/CMakeLists.txt:18,91-97]().

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["tts_helper (STATIC Library)"]
    A --> C["example_onnx (Executable)"]
    B --> D["onnxruntime"]
    B --> E["nlohmann_json"]
    B --> F["OpenMP (Optional)"]
    C --> B
    C --> D
    C --> E
```
*Figure 1: C++ Build Dependency Graph linking build targets to ONNX Runtime and nlohmann/json.*

Sources: `cpp/CMakeLists.txt`, `cpp/helper.cpp`, `cpp/helper.h`

---

## Core Classes and Implementation

The C++ codebase organizes functionality into distinct classes defined in `cpp/helper.h` [cpp/helper.h:1-229]() and implemented in `cpp/helper.cpp` [cpp/helper.cpp:1-1186]().

### Component Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLText["Raw Input Text & Language"]
        VoiceStyle["Voice Style JSON Asset"]
    end

    subgraph "Code Entity Space"
        UP["UnicodeProcessor::call()"]
        StyleObj["Style Class"]
        TTS["TextToSpeech::call() / batch()"]
        Sessions["Ort::Session (dp, text_enc, vector_est, vocoder)"]
        Wav["writeWavFile()"]
    end

    NLText --> UP
    VoiceStyle --> StyleObj
    UP --> TTS
    StyleObj --> TTS
    TTS --> Sessions
    Sessions --> Wav
```
*Figure 2: Bridging Natural Language Space to Code Entity Space for C++ Inference.*

### Key Classes

| Class Name | Header Location | Role / Description |
| --- | --- | --- |
| `UnicodeProcessor` | `cpp/helper.h:32-52` | Normalizes text, handles emoji/symbol replacement, and indexes text into integer IDs and masks. |
| `Style` | `cpp/helper.h:57-72` | Encapsulates Text-To-Latent (TTL) and Duration Predictor (DP) model feature arrays and dimensions. |
| `TextToSpeech` | `cpp/helper.h:77-139` | Coordinates ONNX inference sessions (`dp_ort_`, `text_enc_ort_`, `vector_est_ort_`, `vocoder_ort_`) to produce audio samples. |
| `Config` | `cpp/helper.h:17-27` | Holds audio sample rate, chunk sizes, latent dimensions, and compression factors. |

Sources: `cpp/helper.h`, `cpp/helper.cpp`

---

## Data Flow and Inference Pipeline

The inference flow processes raw text through tokenization, duration prediction, latent sampling, and vocoder generation.

```mermaid
graph TD
    Input["Input Text & Lang"] --> Chunk["chunkText()"]
    Chunk --> Proc["UnicodeProcessor::call()"]
    Proc --> DP["Duration Predictor Session dp"]
    DP --> Latent["sampleNoisyLatent()"]
    Latent --> Est["Vector Estimator Session vector_est"]
    Est --> Voc["Vocoder Session vocoder"]
    Voc --> Write["writeWavFile()"]
```
*Figure 3: Detailed data flow pipeline through `TextToSpeech` execution methods.*

### Pipeline Functions
- `UnicodeProcessor::preprocessText`: Cleans symbols, handles quotes, strips emojis, and ensures proper sentence termination [cpp/helper.cpp:52-176]().
- `TextToSpeech::call`: Handles long-form text chunking (default 300 characters per chunk) and inserts natural pauses (`silence_duration = 0.3f`) between segments [cpp/helper.h:93-101]().
- `TextToSpeech::batch`: Processes multiple independent text/language pairs simultaneously when batch mode is active [cpp/helper.h:103-110]().

Sources: `cpp/helper.h`, `cpp/helper.cpp`

---

## CLI Execution Modes and Arguments

The executable `example_onnx` supports multiple command-line arguments to control inference parameters.

| Argument | Default | Description |
| --- | --- | --- |
| `--onnx-dir` | `../../assets/onnx` | Path to the ONNX model assets directory [cpp/README.md:138]() |
| `--total-step` | `8` | Number of denoising steps (higher values increase quality and reduce speed) [cpp/README.md:139]() |
| `--speed` | `1.05` | Speech speed factor [cpp/README.md:140]() |
| `--n-test` | `4` | Number of generation iterations per sample [cpp/README.md:141]() |
| `--voice-style` | `../../assets/voice_styles/M1.json` | Voice style file path(s), comma-separated for batch mode [cpp/README.md:142]() |
| `--text` | Default sample text | Text(s) to synthesize, pipe-separated for batch mode [cpp/README.md:143]() |
| `--lang` | `en` | Language code(s) from the 31 supported languages [cpp/README.md:144]() |
| `--save-dir` | `results` | Output directory for generated `.wav` files [cpp/README.md:145]() |
| `--batch` | `False` | Flag to enable batch processing and disable automatic text chunking [cpp/README.md:146]() |

Sources: `cpp/README.md`

---

# Page: Rust Example

# Rust Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/src/example_onnx.rs](rust/src/example_onnx.rs)
- [rust/src/helper.rs](rust/src/helper.rs)

</details>



This page details the Rust implementation of the Supertonic text-to-speech inference engine, located in the `rust/` directory. It covers the Cargo build configuration, the command-line interface (CLI) contract defined in `rust/src/example_onnx.rs`, and the utility and preprocessing pipelines implemented in `rust/src/helper.rs`.

---

## 1. Build System and Cargo Configuration

The Rust port relies on [Cargo](https://doc.rust-lang.org/cargo/) for dependency management and binary compilation [rust/README.md:31-33](). The build configuration and dependencies are declared in `rust/Cargo.toml`. 

Key dependencies include:
- `ort = "2.0.0-rc.7"`: Bindings for ONNX Runtime [rust/Cargo.toml:8]().
- `ndarray`: Multi-dimensional array handling with Rayon parallel support [rust/Cargo.toml:11]().
- `hound`: WAV audio file writing [rust/Cargo.toml:19]().
- `clap`: CLI argument parsing via derived macros [rust/Cargo.toml:27]().
- `unicode-normalization` and `regex`: Text normalization and processing [rust/Cargo.toml:33-36]().

To build the release binary, run [rust/README.md:41-43]():
```bash
cargo build --release
```

```mermaid
graph TD
  A["CLI Command"] -->|cargo build --release| B["Cargo.toml"]
  B --> C["ort 2.0.0-rc.7"]
  B --> D["ndarray & rayon"]
  B --> E["hound & rustfft"]
  B --> F["clap & anyhow"]
  C --> G["target/release/example_onnx"]
  D --> G
  E --> G
  F --> G

  classDef default stroke:#000,fill:none;
```
*Figure 1: Cargo Build and Dependency Mapping to the `example_onnx` Binary.*

Sources: `rust/Cargo.toml:1-44](), `rust/README.md:31-44]()

---

## 2. CLI Arguments and Execution Modes (`example_onnx.rs`)

The entry point `rust/src/example_onnx.rs` defines the `Args` parser struct using `clap`, exposing flags for hardware acceleration, model paths, denoising steps, speech speed, voice style paths, text inputs, and execution modes [rust/src/example_onnx.rs:13-56]().

### Supported CLI Arguments
- `--use-gpu`: Flag to enable GPU execution (default: `false`) [rust/src/example_onnx.rs:17-19]().
- `--onnx-dir`: Path to the directory containing ONNX models (default: `../assets/onnx`) [rust/src/example_onnx.rs:21-23]().
- `--total-step`: Number of denoising steps for flow matching (default: `8`) [rust/src/example_onnx.rs:25-27]().
- `--speed`: Speech speed factor (default: `1.05`) [rust/src/example_onnx.rs:29-31]().
- `--n-test`: Number of times to generate each sample [rust/src/example_onnx.rs:33-35]().
- `--voice-style`: Comma-delimited paths to voice style JSON files [rust/src/example_onnx.rs:37-39]().
- `--text`: Pipe-delimited text inputs to synthesize [rust/src/example_onnx.rs:41-43]().
- `--lang`: Comma-delimited language codes [rust/src/example_onnx.rs:45-47]().
- `--save-dir`: Directory for output WAV files (default: `results`) [rust/src/example_onnx.rs:49-51]().
- `--batch`: Flag to enable batch processing across multiple styles/texts [rust/src/example_onnx.rs:53-55]().

### Execution Lifecycle and Safety Workarounds
The `main` function performs argument validation, loads the ONNX text-to-speech engine via `load_text_to_speech`, loads voice styles using `load_voice_style`, and loops over `n_test` iterations [rust/src/example_onnx.rs:58-133](). 

To prevent ONNX Runtime mutex cleanup issues and segmentation faults on platforms like macOS during exit, the runtime session is explicitly forgotten and terminated using `libc::_exit(0)` [rust/src/example_onnx.rs:137-143]():

```rust
mem::forget(text_to_speech);
unsafe {
    libc::_exit(0);
}
```

```mermaid
graph TD
  A["UserInvocation"] -->|clap::Parser| B["Args"]
  B --> C{"batch flag?"}
  C -->|True| D["text_to_speech.batch"]
  C -->|False| E["text_to_speech.call"]
  D --> F["write_wav_file"]
  E --> F
  F --> G["mem::forget"]
  G --> H["libc::_exit"]

  classDef default stroke:#000,fill:none;
```
*Finding 2: Execution Flow from `Args` to `libc::_exit`.*

Sources: `rust/src/example_onnx.rs:13-144](), `rust/README.md:135-147]()

---

## 3. Text Processing and Helper Utilities (`helper.rs`)

Text normalization, configuration parsing, and voice style structures are implemented in `rust/src/helper.rs`.

### Configuration and Voice Styles
- `Config`, `AEConfig`, and `TTLConfig` map the parameters parsed from `tts.json` via `load_cfgs` [rust/src/helper.rs:28-53]().
- `VoiceStyleData` and `StyleComponent` structure the tensor dimensions and data payloads loaded from voice style JSON files [rust/src/helper.rs:59-71]().

### Unicode Text Preprocessing
The `UnicodeProcessor` struct loads indexer maps and transforms text/language pairs into token ID vectors and text attention masks [rust/src/helper.rs:77-120](). The helper function `preprocess_text` executes NFKD normalization, strips emojis via regex patterns, normalizes quotes and dashes, handles special symbols and inline expressions (`@`, `e.g.,`, `i.e.,`), and cleans up punctuation spacing [rust/src/helper.rs:122-188]().

Additionally, `AVAILABLE_LANGS` defines the 31 supported language codes alongside the neutral code `'na'` [rust/src/helper.rs:17-22]().

Sources: `rust/src/helper.rs:1-188]()

---

# Page: Go Example

# Go Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/README.md](go/README.md)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/helper.go](go/helper.go)

</details>



## Purpose and Scope

This page provides full technical documentation for the Go port of the Supertonic multilingual TTS inference engine, located in the `go/` directory. It covers the core inference pipeline helper implementations (`go/helper.go`), dependency management via `go.mod` and `go.sum`, and the FFI integration with the ONNX Runtime C library using `github.com/yalue/onnxruntime_go`.

Sources: `[go/README.md:1-10]`, `[go/helper.go:1-19]`, `[go/go.mod:1-13]()`

---

## Environment Setup and ONNX Runtime FFI

The Go example interacts with ONNX Runtime via Foreign Function Interface (FFI) bindings provided by `github.com/yalue/onnxruntime_go` [go/helper.go:17](). Because Go compiles directly to native machine code, the ONNX Runtime shared library (`libonnxruntime.so` on Linux, `libonnxruntime.dylib` on macOS) must be present on the system and exposed via the `ONNXRUNTIME_LIB_PATH` environment variable.

### Platform-Specific Setup

* **macOS**: Installed via Homebrew (`brew install onnxruntime`) [go/README.md:40-42](). The helper script automatically detects Homebrew paths (`$(brew --prefix onnxruntime)/lib/libonnxruntime.dylib`) [go/README.md:45,71]().
* **Linux**: Downloaded from official ONNX Runtime GitHub releases (e.g., version 1.16.0), extracting headers to `/usr/local/include/` and libraries to `/usr/local/lib/` [go/README.md:48-55]().

### Configuration Environment Variable

```bash
# Automatic or manual configuration of ONNX Runtime library path
export ONNXRUNTIME_LIB_PATH=/path/to/libonnxruntime.so
```

Sources: `[go/README.md:35-84]()`

---

## Go Module and Dependencies

Dependency definitions are declared in `go/go.mod` [go/go.mod:1-13](). The module imports audio processing, tensor manipulation, text normalization, and ONNX runtime bindings.

| Package | Version | Role in Codebase |
| :--- | :--- | :--- |
| `github.com/yalue/onnxruntime_go` | `v11.0` | C bindings and session execution for ONNX models |
| `github.com/go-audio/audio` | `v1.0.0` | Audio buffer and PCM format representations |
| `github.com/go-audio/wav` | `v1.1.0` | WAV file encoder and header writer |
| `github.com/mjibson/go-dsp` | `v0.0.0-...` | Digital signal processing utilities |
| `golang.org/x/text` | `v0.14.0` | Unicode normalization (`norm` package) |

Sources: `[go/go.mod:1-13]()`, `[go/go.sum:1-12]()`

---

## Configuration and Data Structures

To interface with the ONNX models and voice styles, `go/helper.go` defines strongly-typed configuration structs that mirror the JSON configuration files generated during training and export [go/helper.go:24-98]().

### Configuration Schema Mapping

```mermaid
graph TD
    A["Config"] --> B["AEConfig (Audio Encoder)"]
    A --> C["TTLConfig (Text-to-Latent)"]
    A --> D["DPConfig (Duration Predictor)"]
    B --> E["SpecProcessorConfig"]
    C --> F["StyleEncoderConfig"]
    C --> G["TextEncoderConfig"]
    D --> H["DPStyleEncoderConfig"]
    
    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
    H
    end
```

* **Audio Encoder (`AEConfig`)**: Configures sample rate (`SampleRate`), chunk sizes (`BaseChunkSize`), and mel-spectrogram parameters (`SpecProcessorConfig` with `NFFT`, `WinLength`, `HopLength`, `NMels`) [go/helper.go:25-43]().
* **Text-to-Latent (`TTLConfig`)**: Handles token compression factors, latent dimensions, and style encoder configurations (`StyleEncoderConfig`) [go/helper.go:45-68]().
* **Duration Predictor (`DPConfig`)**: Manages duration modeling parameters and style embeddings [go/helper.go:70-78]().
* **Voice Styles (`VoiceStyleData`)**: Deserializes style token layers (`style_ttl` and `style_dp`) containing multidimensional data arrays (`[][][]float64`) and dimensions (`[]int64`) [go/helper.go:86-98]().

Sources: `[go/helper.go:24-98]()`

---

## Text Preprocessing and Unicode Indexing

Text inputs are processed via the `UnicodeProcessor` struct, which loads a JSON-based Unicode indexer and normalizes strings before feeding them into the ONNX models [go/helper.go:100-113]().

### Text Processing Flow

```mermaid
graph TD
    A["UserInputText"] --> B["UnicodeProcessor.Call()"]
    B --> C["preprocessText()"]
    C --> D["norm.NFC.String()"]
    D --> E["Unicode Index Lookups"]
    E --> F["textIDs ([][]int64)"]
    E --> G["textMask ([][][]float64)"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
    end
```

### Key Functions and Methods

* `NewUnicodeProcessor(unicodeIndexerPath string) (*UnicodeProcessor, error)`: Instantiates the processor by loading index values from disk [go/helper.go:106-113]().
* `UnicodeProcessor.Call(textList []string, langList []string) ([][]int64, [][][]float64)`: Normalizes input text per language, maps Unicode code points to index identifiers, handles out-of-vocabulary characters (`-1`), and computes length-based attention masks [go/helper.go:116-153]().

Sources: `[go/helper.go:100-153]()`

---

## Text Chunking for Long-Form Inference

When running standard (non-batch) inference, long texts exceeding `maxChunkLength` (300 characters) are automatically partitioned into manageable segments [go/helper.go:155-167]().

* **Paragraph Splitting**: Texts are first split by double newlines (`\n\s*\n`) [go/helper.go:174-175]().
* **Sentence and Clause Splitting**: Paragraphs larger than `maxChunkLength` are split by sentence boundaries, falling back to commas or spaces if individual clauses remain oversized [go/helper.go:189-220]().
* **Pause Insertion**: Synthesized audio chunks are concatenated with a natural 0.3-second silent pause [go/README.md:130-144]().

Sources: `[go/helper.go:155-245]`, `[go/README.md:129-144]()`

---

# Page: Java Example

# Java Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/Helper.java](java/Helper.java)
- [java/README.md](java/README.md)
- [java/pom.xml](java/pom.xml)

</details>



## Purpose and Scope
This page details the Java implementation of the Supertonic text-to-speech engine, located in the `java/` directory. It covers the Maven build configuration, dependency management, helper utilities (`Helper.java`), text preprocessing via `UnicodeProcessor`, and execution modes including standalone fat JAR packaging.

Sources: `java/README.md:1-10()`, `java/pom.xml:1-15()`, `java/Helper.java:1-30()`

---

## Maven Build System and Dependencies
The project uses Apache Maven for dependency management and build orchestration, targeting Java 11 or higher (`java/pom.xml:16-22()`).

### Key Dependencies
- **ONNX Runtime**: `com.microsoft.onnxruntime:onnxruntime` provides native bindings for executing the Supertonic ONNX models (`java/pom.xml:25-30()`).
- **Jackson**: `com.fasterxml.jackson.core:jackson-databind` parses voice style JSON files and configuration metadata (`java/pom.xml:32-37()`).
- **JTransforms**: `com.github.wendykierp:JTransforms` supplies fast Fast Fourier Transform (FFT) implementations for audio processing (`java/pom.xml:39-44()`).

### Fat JAR Packaging
To package all compiled classes and third-party dependencies into a single standalone executable JAR (`target/tts-example.jar`), the Maven Shade Plugin is configured with the `ManifestResourceTransformer` targeting `ExampleONNX` as the main class (`java/pom.xml:85-106()`):

```bash
mvn clean package
java -jar target/tts-example.jar --total-step 10 --text "Custom text here"
```

Sources: `java/pom.xml:1-110()`, `java/README.md:31-127()`

---

## Core Java Classes and Architecture
The Java implementation relies on several utility and configuration classes defined in `java/Helper.java`.

### Key Classes
- `Languages`: Maintains the static list of 31 supported language codes plus `na`, and provides validation (`java/Helper.java:24-30()`).
- `Config`: Nested configuration structures (`AEConfig` and `TTLConfig`) holding audio encoder and text-to-latent parameters (`java/Helper.java:35-48()`).
- `VoiceStyleData`: Maps voice style JSON payloads containing `styleTtl` and `styleDp` multidimensional float arrays and tensor dimensions (`java/Helper.java:53-62()`).
- `UnicodeProcessor`: Handles text normalization (`Normalizer.Form.NFKD`), emoji stripping, symbol mapping, and token ID generation using a unicode indexer array (`java/Helper.java:67-139()`).

Sources: `java/Helper.java:1-177()`

---

## Natural Language Space to Code Entity Space

The following diagram maps high-level TTS concepts and natural language operations to their corresponding Java classes and runtime components in the codebase.

```mermaid
graph TD
    NLS_Voice["Natural Language: Voice Styles & Tone"] --> CE_Voice["VoiceStyleData & StyleData in Helper.java"]
    NLS_Text["Natural Language: Unicode Text & Emojis"] --> CE_Text["UnicodeProcessor & Normalizer in Helper.java"]
    NLS_Inference["Natural Language: Neural Network Inference"] --> CE_Inference["ai.onnxruntime.* Session & Tensors"]
    NLS_Execution["Natural Language: CLI Execution & Batching"] --> CE_Execution["ExampleONNX.java main()"]

    style NLS_Voice fill:none,stroke:#000,stroke-width:1px
    style CE_Voice fill:none,stroke:#000,stroke-width:1px
    style NLS_Text fill:none,stroke:#000,stroke-width:1px
    style CE_Text fill:none,stroke:#000,stroke-width:1px
    style NLS_Inference fill:none,stroke:#000,stroke-width:1px
    style CE_Inference fill:none,stroke:#000,stroke-width:1px
    style NLS_Execution fill:none,stroke:#000,stroke-width:1px
    style CE_Execution fill:none,stroke:#000,stroke-width:1px
```

Sources: `java/Helper.java:24-139()`, `java/README.md:54-142()`

---

## Inference Execution Pipeline and CLI Modes
`ExampleONNX.java` supports several execution modes configurable via command-line flags or Maven properties (`java/README.md:54-105()`).

### Command-Line Arguments
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use-gpu` | flag | `False` | Use GPU acceleration for inference (CPU default) |
| `--onnx-dir` | str | `../assets/onnx` | Path to ONNX model directory |
| `--total-step` | int | `8` | Number of denoising steps (higher = better quality, slower) |
| `--speed` | float | `1.05` | Speech speed factor |
| `--n-test` | int | `4` | Number of generation iterations per sample |
| `--voice-style` | str+ | `../assets/voice_styles/M1.json` | Voice style file path(s), comma-separated |
| `--text` | str+ | (default long text) | Text(s) to synthesize, pipe-separated |
| `--lang` | str+ | `en` | Language code(s), comma-separated |
| `--save-dir` | str | `results` | Output directory |
| `--batch` | flag | `False` | Enable batch mode (disables automatic chunking) |

### Execution Modes
1. **Default Inference**: Executes with standard parameters (`mvn exec:java`) using model defaults and `M1.json` (`java/README.md:56-68()`).
2. **Batch Processing**: Processes multiple text-style-language pairs in a single batch when `--batch` is specified. Automatic chunking is disabled in batch mode (`java/README.md:69-80()`).
3. **High Quality Inference**: Increases denoising steps (`--total-step 10`) for superior output fidelity (`java/README.md:81-90()`).
4. **Long-Form Inference**: Automatically splits long input texts into paragraph/sentence boundaries, synthesizes each segment, and concatenates them with natural `0.3s` pauses (`java/README.md:91-105()`).

Sources: `java/README.md:54-142()`

---

## Data Flow and Execution Architecture

The diagram below outlines how input arguments and text flow through the Java classes to produce final audio outputs.

```mermaid
graph TD
    CLI["CLI Arguments / mvn exec:java"] --> Main["ExampleONNX.main()"]
    Main --> UnicodeProc["UnicodeProcessor.call()"]
    UnicodeProc --> TextIds["Text IDs & Masks"]
    Main --> VoiceLoader["VoiceStyleData Loader"]
    VoiceLoader --> Tensors["ONNX Tensors (styleTtl, styleDp)"]
    TextIds --> Runtime["ai.onnxruntime.OrtSession"]
    Tensors --> Runtime
    Runtime --> AudioGen["Audio Waveform Generation"]
    AudioGen --> WAVWriter["WAV File Output (save-dir)"]

    style CLI fill:none,stroke:#000,stroke-width:1px
    style Main fill:none,stroke:#000,stroke-width:1px
    style UnicodeProc fill:none,stroke:#000,stroke-width:1px
    style TextIds fill:none,stroke:#000,stroke-width:1px
    style VoiceLoader fill:none,stroke:#000,stroke-width:1px
    style Tensors fill:none,stroke:#000,stroke-width:1px
    style Runtime fill:none,stroke:#000,stroke-width:1px
    style AudioGen fill:none,stroke:#000,stroke-width:1px
    style WAVWriter fill:none,stroke:#000,stroke-width:1px
```

Sources: `java/README.md:54-127()`, `java/Helper.java:67-139()`

---

# Page: C# (.NET) Example

# C# (.NET) Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cpp/example_onnx.cpp](cpp/example_onnx.cpp)
- [csharp/ExampleONNX.cs](csharp/ExampleONNX.cs)
- [csharp/Helper.cs](csharp/Helper.cs)
- [csharp/README.md](csharp/README.md)
- [csharp/Supertonic.csproj](csharp/Supertonic.csproj)
- [go/example_onnx.go](go/example_onnx.go)
- [java/ExampleONNX.java](java/ExampleONNX.java)

</details>



## Purpose and Scope
This section details the C# (.NET) implementation of the Supertonic text-to-speech engine, located under the `csharp/` directory [csharp/README.md:143-149](). The port leverages ONNX Runtime for .NET to execute model inference and provides a fully-featured command-line interface supporting single, batch, and long-form synthesis across 31 languages [csharp/README.md:9-127]().

Sources: [csharp/README.md:1-149](), [csharp/ExampleONNX.cs:1-139]()

---

## Project Configuration and Dependencies
The project is defined by `Supertonic.csproj`, targeting .NET 9.0 with language version 13.0 and major-version roll-forward enabled [csharp/Supertonic.csproj:1-9]() so that runtimes like .NET 10 can execute the binary seamlessly [csharp/README.md:34-37](). 

Key NuGet packages managed in the project file include:
- `Microsoft.ML.OnnxRuntime` (v1.20.1): Provides the underlying bindings for executing the ONNX models [csharp/Supertonic.csproj:11-12]().
- `System.Text.Json` (v9.0.1): Handles configuration parsing and voice style deserialization [csharp/Supertonic.csproj:13-14](), [csharp/Helper.cs:6-6]().

```mermaid
graph TD
    A["Supertonic.csproj"] --> B["Microsoft.ML.OnnxRuntime 1.20.1"]
    A --> C["System.Text.Json 9.0.1"]
    A --> D["Target: net9.0"]
    D --> E["RollForward: Major"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Project dependencies and build properties mapping for `Supertonic.csproj`.*

Sources: [csharp/Supertonic.csproj:1-16](), [csharp/README.md:31-38]()

---

## Command-Line Arguments and Execution Modes
The entry point script `ExampleONNX.cs` defines an internal `Args` class and a static `ParseArgs` parser to interpret runtime flags [csharp/ExampleONNX.cs:10-69](). 

### Supported Arguments
| Flag | Type | Default Value | Description |
|------|------|---------------|-------------|
| `--use-gpu` | flag | `false` | Enable GPU inference execution [csharp/ExampleONNX.cs:12]() |
| `--onnx-dir` | string | `../assets/onnx` | Path to the directory containing ONNX model weights [csharp/ExampleONNX.cs:13]() |
| `--total-step` | int | `8` | Number of denoising steps for synthesis flow matching [csharp/ExampleONNX.cs:14]() |
| `--speed` | float | `1.05` | Speech speed scaling factor [csharp/ExampleONNX.cs:15]() |
| `--n-test` | int | `4` | Number of test repetition iterations [csharp/ExampleONNX.cs:16]() |
| `--voice-style` | string+ | `../assets/voice_styles/M1.json` | Comma-separated paths to voice style JSON files [csharp/ExampleONNX.cs:17]() |
| `--text` | string+ | (Default sample string) | Text input(s) separated by vertical bars (`\|`) [csharp/ExampleONNX.cs:18-21]() |
| `--lang` | string+ | `en` | Comma-separated target language codes [csharp/ExampleONNX.cs:22]() |
| `--save-dir` | string | `results` | Output directory for generated `.wav` files [csharp/ExampleONNX.cs:23]() |
| `--batch` | flag | `false` | Enable batch mode processing (disables automatic text chunking) [csharp/ExampleONNX.cs:24]() |

```mermaid
graph TD
    CLI["Command Line Arguments"] -->|Passed to| ParseArgs["Program.ParseArgs(string[] args)"]
    ParseArgs -->|Populates| ArgsObj["Program.Args Instance"]
    ArgsObj -->|Configures| OnnxDir["OnnxDir: string"]
    ArgsObj -->|Configures| VoiceStyle["VoiceStyle: List&lt;string&gt;"]
    ArgsObj -->|Configures| TextList["Text: List&lt;string&gt;"]
    ArgsObj -->|Configures| TotalStep["TotalStep: int"]

    style CLI fill:#fff,stroke:#333,stroke-width:1px
    style ParseArgs fill:#fff,stroke:#333,stroke-width:2px
    style ArgsObj fill:#fff,stroke:#333,stroke-width:1px
    style OnnxDir fill:#fff,stroke:#333,stroke-width:1px
    style VoiceStyle fill:#fff,stroke:#333,stroke-width:1px
    style TextList fill:#fff,stroke:#333,stroke-width:1px
    style TotalStep fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for argument parsing.*

Sources: [csharp/ExampleONNX.cs:10-69](), [csharp/README.md:107-119]()

---

## Inference Execution Pipeline and Data Flow
The `Main` method in `ExampleONNX.cs` coordinates the initialization of the ONNX environment, loads the text-to-speech engine via `Helper.LoadTextToSpeech`, parses voice style configurations using `Helper.LoadVoiceStyle`, and executes synthesis loops [csharp/ExampleONNX.cs:71-137]().

Depending on the `--batch` flag, the pipeline branches between batch processing or single/long-form inference:
- **Single / Long-Form Mode (`batch = false`)**: Synthesizes the primary text entry using `textToSpeech.Call(...)`, which handles Unicode processing, chunking, and generative passes [csharp/ExampleONNX.cs:113]().
- **Batch Mode (`batch = true`)**: Bypasses automatic chunking and executes `textToSpeech.Batch(...)` over aligned pairs of voice styles and texts [csharp/ExampleONNX.cs:107-110]().

Generated audio tensors are segmented per batch item, scaled against predicted audio durations, and written to disk as standard `.wav` files via `Helper.WriteWavFile` [csharp/ExampleONNX.cs:122-132]().

```mermaid
graph TD
    Main["Program.Main(string[] args)"] -->|Loads Engine| LoadTTS["Helper.LoadTextToSpeech()"]
    Main -->|Loads Styles| LoadStyle["Helper.LoadVoiceStyle()"]
    Main -->|Runs Test Loop| Loop["for (int n = 0; n &lt; nTest; n++)"]
    
    Loop -->|Condition: batch?| CheckBatch{batch}
    CheckBatch -->|True| BatchExec["textToSpeech.Batch()"]
    CheckBatch -->|False| SingleExec["textToSpeech.Call()"]
    
    BatchExec --> WriteWav["Helper.WriteWavFile()"]
    SingleExec --> WriteWav

    style Main fill:#fff,stroke:#333,stroke-width:2px
    style LoadTTS fill:#fff,stroke:#333,stroke-width:1px
    style LoadStyle fill:#fff,stroke:#333,stroke-width:1px
    style Loop fill:#fff,stroke:#333,stroke-width:1px
    style CheckBatch fill:#fff,stroke:#333,stroke-width:1px
    style BatchExec fill:#fff,stroke:#333,stroke-width:1px
    style SingleExec fill:#fff,stroke:#333,stroke-width:1px
    style WriteWav fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: Execution and data flow sequence from `Program.Main` down to WAV file emission.*

Sources: [csharp/ExampleONNX.cs:71-137]()

---

## Text Processing and Helper Architecture
The `Helper.cs` file houses shared components supporting multilingual text sanitization, style tensor management, and configuration loading [csharp/Helper.cs:1-178]().

### UnicodeProcessor
Text input normalization is managed by the `UnicodeProcessor` class [csharp/Helper.cs:65-78](). It performs:
1. Unicode normalization (`NormalizationForm.FormKD`) [csharp/Helper.cs:130]()
2. Emoji filtering via surrogate pair code point checks across extended Unicode ranges (`0x1F600` through `0x1FAFF`, etc.) [csharp/Helper.cs:80-125]()
3. Punctuation standardization (dashes, quotes, brackets, and bars) [csharp/Helper.cs:136-161]()
4. Expression tag substitutions (e.g., converting `@` to `" at "`, `e.g.,` to `"for example, "`) [csharp/Helper.cs:166-177]()

### Multilingual Support
The `Languages` static class defines the 31 supported language identifiers plus the special language-agnostic code (`"na"`):
```csharp
public static readonly string[] Available = { "en", "ko", "ja", "ar", "bg", "cs", "da", "de", "el", "es", "et", "fi", "fr", "hi", "hr", "hu", "id", "it", "lt", "lv", "nl", "pl", "pt", "ro", "ru", "sk", "sl", "sv", "tr", "uk", "vi", "na" };
```
[csharp/Helper.cs:14-17]()

Sources: [csharp/Helper.cs:1-178]()

---

# Page: Node.js Example

# Node.js Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/README.md](nodejs/README.md)
- [nodejs/example_onnx.js](nodejs/example_onnx.js)
- [nodejs/helper.js](nodejs/helper.js)
- [nodejs/package.json](nodejs/package.json)

</details>



## Purpose and Scope

The Node.js implementation provides a pure JavaScript and ONNX Runtime (`onnxruntime-node`) execution environment for the Supertonic multilingual text-to-speech (TTS) engine [nodejs/README.md:1-9](). It mirrors the shared CLI contract and inference logic of other ports while operating entirely within the Node.js runtime environment using ES modules [nodejs/package.json:1-26](). This page documents the script entry point `nodejs/example_onnx.js`, the core helper utilities in `nodejs/helper.js`, text preprocessing, pure-JS WAV writing, and performance considerations.

Sources: [nodejs/README.md:1-9](), [nodejs/package.json:1-26]()

---

## 1. File Layout and Architectural Overview

The Node.js port is organized around two primary scripts and a package configuration file that handles dependency management via npm [nodejs/README.md:132-145]().

```mermaid
graph TD
    subgraph "Execution Entry"
        A["example_onnx.js"] -->|Parse CLI Args| B["parseArgs()"]
        A -->|Load Model| C["loadTextToSpeech()"]
        A -->|Load Style| D["loadVoiceStyle()"]
    end
    subgraph "Helper Engine"
        C --> E["helper.js"]
        D --> E
        E --> F["UnicodeProcessor"]
        E --> G["TextToSpeech"]
        E --> H["writeWavFile()"]
    end
    subgraph "Output"
        A -->|Save PCM| I["results/*.wav"]
    end
```
Sources: [nodejs/README.md:132-145](), [nodejs/example_onnx.js:10-53](), [nodejs/helper.js:1-155]()

The core components consist of:
- `nodejs/example_onnx.js`: Parses command-line flags (`--onnx-dir`, `--total-step`, `--speed`, `--voice-style`, `--text`, `--lang`, `--batch`), loads the ONNX runtime session, executes single or batch synthesis loops, and manages file output [nodejs/example_onnx.js:10-113]().
- `nodejs/helper.js`: Implements text normalization via `UnicodeProcessor`, style container management via `Style`, tensor operations, latent noise generation, and speech generation via `TextToSpeech` [nodejs/helper.js:13-191]().
- `nodejs/package.json`: Specifies dependencies including `onnxruntime-node`, `fft.js`, and `js-yaml`, targeting Node.js `v16.0.0+` [nodejs/package.json:1-26]().

Sources: [nodejs/example_onnx.js:10-113](), [nodejs/helper.js:13-191](), [nodejs/package.json:1-26]()

---

## 2. Text Preprocessing and Unicode Indexing

Text inputs are normalized and converted into integer token IDs through `UnicodeProcessor` defined in `nodejs/helper.js` [nodejs/helper.js:13-128](). 

```mermaid
graph TD
    TP["UnicodeProcessor.call()"] --> NP["_preprocessText()"]
    NP -->|Unicode NFKD Normalize| N1["Emoji Removal & Symbol Mapping"]
    N1 --> N2["Punctuation & Quote Cleaning"]
    N2 --> N3["Language Tag Wrapping <lang>... </lang>"]
    N3 --> TV["_textToUnicodeValues()"]
    TV --> IDX["Indexer JSON Lookup"]
    IDX --> TI["Text IDs Matrix & Mask"]
```
Sources: [nodejs/helper.js:110-127]()

### Normalization Pipeline
The `_preprocessText(text, lang)` function executes string normalization using Unicode `NFKD`, strips wide-range emojis, maps standard dashes/quotes, converts expression tokens (such as `@` to ` at `, `e.g.,` to `for example, `), fixes spacing around punctuation, guarantees sentence termination with a period if missing, and wraps the string in explicit language tags [nodejs/helper.js:18-100](). 

The processed string is converted into character code integers via `_textToUnicodeValues(text)`, which are then mapped through a pre-loaded Unicode indexer JSON dictionary to produce model-compatible token IDs [nodejs/helper.js:102-123](). Text masks are generated via length-to-mask utilities [nodejs/helper.js:106-107]().

Sources: [nodejs/helper.js:18-127]()

---

## 3. Inference Pipeline and Execution Flow

The inference process is encapsulated inside the `TextToSpeech` class [nodejs/helper.js:143-191](). It coordinates the ONNX sessions for duration prediction (`dpOrt`), text encoding (`textEncOrt`), vector estimation (`vectorEstOrt`), and audio vocoding (`vocoderOrt`) [nodejs/helper.js:144-150]().

### Latent Noise Sampling and Batch Execution
Before running the core estimation steps, `sampleNoisyLatent(duration)` generates normally distributed noise vectors using the Box-Muller transform [nodejs/helper.js:157-182](). It applies masking based on latent dimensions and chunk compression factors derived from configuration metadata [nodejs/helper.js:151-191]().

Execution branches in `nodejs/example_onnx.js` depending on the `--batch` flag:
- **Single / Long-form Mode**: Calls `textToSpeech.call(...)` which handles input text either directly or via automatic chunking (splitting sentences into segments under 300 characters with natural 0.3-second pauses) [nodejs/example_onnx.js:88-93](), [nodejs/README.md:93-107]().
- **Batch Mode**: Calls `textToSpeech.batch(...)` when `--batch` is enabled, processing multiple parallel voice-text pairs simultaneously while disabling automatic chunking [nodejs/example_onnx.js:89-91](), [nodejs/README.md:73-78]().

Sources: [nodejs/README.md:73-78](), [nodejs/README.md:93-107](), [nodejs/example_onnx.js:88-93](), [nodejs/helper.js:143-191]()

---

## 4. Pure-JS WAV Writing and Output Handling

Unlike ports that rely on native bindings or external audio libraries, the Node.js implementation writes 16-bit PCM WAV files directly using native file system operations (`fs`) [nodejs/README.md:146-148]().

Once raw audio floating-point samples are returned from the inference session, `example_onnx.js` slices the buffer per batch element [nodejs/example_onnx.js:100-104](), sanitizes the filename using text snippets [nodejs/example_onnx.js:102](), and delegates to `writeWavFile()` [nodejs/example_onnx.js:107](). The function constructs the RIFF/WAVE header containing chunk descriptors, format chunks (`fmt `), and data blocks (`data`), writing the resulting byte array directly to disk in the configured `saveDir` [nodejs/example_onnx.js:96-109]().

Sources: [nodejs/README.md:146-148](), [nodejs/example_onnx.js:100-109]()

---

## 5. Mel-Spectrogram and Performance Notes

When evaluating performance in the Node.js runtime environment, several execution characteristics should be noted:
- **ONNX Runtime Bindings**: `onnxruntime-node` executes model graphs via native Node-API bindings, providing high performance for tensor operations across the encoder and vocoder stages [nodejs/package.json:21]().
- **STFT and Mel-Spectrogram Processing**: Auxiliary audio preprocessing routines (such as Short-Time Fourier Transform and Mel filterbank calculations) utilize pure JavaScript routines alongside helper packages like `fft.js` [nodejs/package.json:19](). While sufficient for lightweight workloads, intensive audio feature extractions can experience higher CPU overhead compared to compiled C++ or Rust equivalents.
- **GPU Acceleration**: The Node.js example currently defaults to CPU execution (`useGpu: false`), with GPU execution flags reserved for future updates [nodejs/example_onnx.js:15](), [nodejs/README.md:113]().

Sources: [nodejs/README.md:113](), [nodejs/example_onnx.js:15](), [nodejs/package.json:19-21]()

---

# Page: Swift (macOS CLI) Example

# Swift (macOS CLI) Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/Package.resolved](swift/Package.resolved)
- [swift/README.md](swift/README.md)
- [swift/Sources/ExampleONNX.swift](swift/Sources/ExampleONNX.swift)
- [swift/Sources/Helper.swift](swift/Sources/Helper.swift)

</details>



This page documents the Swift macOS command-line interface (CLI) implementation of the Supertonic Text-to-Speech (TTS) engine, located in the `swift/` directory [swift/README.md:1-10](). It utilizes Swift Package Manager (SwiftPM), Microsoft's `OnnxRuntimeBindings` for ONNX model execution, and Apple's `Accelerate` framework for vector/tensor operations.

---

## 1. Build System, Package Configuration, and Prerequisites

The Swift project relies on SwiftPM for dependency management. The package locks its external dependencies inside `Package.resolved`, which pins Microsoft's ONNX Runtime Swift package to version `1.20.0` [swift/Package.resolved:1-14]().

### Prerequisites and Build Commands
- **Swift Version**: Swift 5.9 or later [swift/README.md:36]()
- **Target OS**: macOS 13.0 or later [swift/README.md:37]()
- **Build Command**: Release-mode compilation is performed via SwiftPM [swift/README.md:41]():
  ```bash
  swift build -c release
  ```

Sources: [swift/README.md:31-42](), [swift/Package.resolved:1-14]()

---

## 2. CLI Arguments and Execution Modes (`ExampleONNX.swift`)

The entry point for the command-line application is defined in `swift/Sources/ExampleONNX.swift`. It defines an `Args` struct to capture runtime configuration flags and a `parseArgs()` function to scan `CommandLine.arguments` [swift/Sources/ExampleONNX.swift:4-78]().

```mermaid
title "CLI Arguments to Code Entity Flow"
graph TD
  CLI[""CommandLine.arguments""] --> Parse["parseArgs()"]
  Parse --> ConfigStruct["Args struct"]
  ConfigStruct --> ModeCheck{"args.batch == true?"}
  ModeCheck -- "Yes" --> BatchMode["Execute textToSpeech.batch()"]
  ModeCheck -- "No" --> SingleMode["Execute textToSpeech.call() with Chunking"]
```
Sources: [swift/Sources/ExampleONNX.swift:4-78]()

### Supported CLI Flags

| Flag | Default Value | Description |
| :--- | :--- | :--- |
| `--use-gpu` | `false` | Enable GPU execution provider via ORT [swift/README.md:109]() |
| `--onnx-dir` | `../assets/onnx` | Path containing model weights [swift/README.md:110]() |
| `--total-step` | `8` | Denoising steps (higher = better quality, lower speed) [swift/README.md:111]() |
| `--speed` | `1.05` | Speech speed multiplier [swift/README.md:112]() |
| `--n-test` | `4` | Repetition count for benchmarking/testing [swift/README.md:113]() |
| `--voice-style` | `../assets/voice_styles/M1.json` | Comma-separated voice style file path(s) [swift/README.md:114]() |
| `--text` | Default sentence | Text string(s) to synthesize (pipe-separated for batch) [swift/README.md:115]() |
| `--lang` | `en` | Comma-separated language code(s) (31 supported) [swift/README.md:116]() |
| `--save-dir` | `results` | Output directory for `.wav` files [swift/README.md:117]() |
| `--batch` | `false` | Enable batch mode (disables automatic chunking) [swift/README.md:118]() |

Sources: [swift/README.md:105-119](), [swift/Sources/ExampleONNX.swift:4-78]()

---

## 3. Text Preprocessing and Unicode Indexing (`Helper.swift`)

Text inputs undergo rigorous cleaning and normalization prior to tensor embedding. The `UnicodeProcessor` class and `preprocessText()` function in `swift/Sources/Helper.swift` handle this transformation [swift/Sources/Helper.swift:45-188]().

```mermaid
title "Text Preprocessing and Indexing Pipeline"
graph TD
  RawText["Raw Input String"] --> NFKD["preprocessText() NFKD Decomposition"]
  NFKD --> EmojiFilter["Unicode Scalar Emoji Filter"]
  EmojiFilter --> Replacements["Symbol & Dash Normalization"]
  Replacements --> Punctuation["Punctuation and Spacing Fixes"]
  Punctuation --> UnicodeIndexer["UnicodeProcessor.call() -> [Int64] Indices & Mask"]
```
Sources: [swift/Sources/Helper.swift:45-188]()

### Preprocessing Steps
1. **NFKD Normalization**: Decomposes characters (critical for Hangul Jamo and accented characters) using `decomposedStringWithCompatibilityMapping` [swift/Sources/Helper.swift:87-88]().
2. **Emoji Stripping**: Filters out wide range Unicode scalar values associated with emojis and symbols [swift/Sources/Helper.swift:90-107]().
3. **Symbol Replacements**: Maps em/en dashes, smart quotes, brackets, and abbreviations (`e.g.`, `i.e.`) to standard ASCII equivalents [swift/Sources/Helper.swift:109-149]().
4. **Sentence Termination**: Automatically appends a period (`.`) if the string lacks terminal punctuation [swift/Sources/Helper.swift:177-184]().

Sources: [swift/Sources/Helper.swift:45-188]()

---

## 4. Execution Pipeline and WAV Output (`ExampleONNX.swift`)

The main routine initializes the ONNX Runtime environment (`ORTEnv`), loads the model weights and voice styles, and runs synthesis either in single chunking mode or parallel batch mode [swift/Sources/ExampleONNX.swift:80-163]().

```swift
@main
struct ExampleONNX {
    static func main() async { ... }
}
```
*(See `swift/Sources/ExampleONNX.swift` for the full orchestration loop)* [swift/Sources/ExampleONNX.swift:80-163]()

For non-batch operations, long text strings are automatically segmented, processed with natural pauses (`0.3s`), and concatenated into a single output buffer before being written to disk via `writeWavFile` [swift/README.md:88-101](), [swift/Sources/ExampleONNX.swift:125-153]().

Sources: [swift/Sources/ExampleONNX.swift:80-163](), [swift/README.md:88-101]()

---

# Page: Client Applications (Web, iOS, Flutter)

# Client Applications (Web, iOS, Flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flutter/README.md](flutter/README.md)
- [ios/README.md](ios/README.md)
- [web/README.md](web/README.md)

</details>



The client applications layer provides graphical user interface (GUI) wrappers around the Supertonic on-device text-to-speech inference pipeline. These applications enable end-users to interact with the multilingual TTS engine across different platforms—including modern web browsers, iOS devices, and cross-platform desktop/mobile environments—without interacting directly with the command-line interface. Each client application embeds or dynamically loads the core ONNX models and voice styles from `assets/onnx/` and `assets/voice_styles/` to deliver real-time synthesis, performance tracking (such as RTF metrics), and audio playback [web/README.md:1-42, ios/README.md:9-18, flutter/README.md:1-13]().

```mermaid
graph TD
    UI["UI Layer"] -->|Input Text & Config| Service["Inference Service Wrapper"]
    Service -->|Tokenization & Preprocessing| Preproc["UnicodeProcessor / Preprocessor"]
    Preproc -->|Tensors| Runtime["ONNX Runtime Execution Provider"]
    Runtime -->|Mel Spectrogram / Audio| Audio["Audio Playback & WAV Export"]

    subgraph "NaturalLanguageSpace"
        UI
    end

    subgraph "CodeEntitySpace"
        Service
        Preproc
        Runtime
        Audio
    end
```
*Sources: web/README.md:31-42, ios/README.md:67-72, flutter/README.md:1-10*

---

## Architecture and Client Overview

The repository provides three distinct GUI client implementations, each tailored to its host ecosystem while sharing the same underlying model assets and processing logic. 

```mermaid
graph TD
    ClientApps["Client Applications"] --> Web["Web Demo (ONNX Runtime Web)"]
    ClientApps --> iOS["iOS Demo App (SwiftUI)"]
    ClientApps --> Flutter["Flutter App (macOS/Desktop)"]

    Web --> WebFiles["web/README.md"]
    iOS --> iOSFiles["ios/README.md"]
    Flutter --> FlutterFiles["flutter/README.md"]

    subgraph "NaturalLanguageSpace"
        ClientApps
    end

    subgraph "CodeEntitySpace"
        WebFiles
        iOSFiles
        FlutterFiles
    end
```
*Sources: web/README.md:1-10, ios/README.md:1-18, flutter/README.md:1-12*

---

## 4.1 Web Demo (ONNX Runtime Web + Vite)

The web client runs entirely client-side inside modern web browsers using ONNX Runtime Web [web/README.md:9-35](). It leverages WebGPU acceleration with automatic fallback to WebAssembly (WASM) for broad device compatibility [web/README.md:34](). Users can input multilingual text across 31 supported languages, select from pre-extracted voice style presets (`M1-M5`, `F1-F5`), adjust denoising steps, and export generated audio directly as WAV files [web/README.md:31-42].

For complete details on setup, Vite configuration, and browser execution semantics, see [Web Demo (ONNX Runtime Web + Vite)](#4.1).

*Sources: web/README.md:1-130*

---

## 4.2 iOS Demo App

The iOS application is a native SwiftUI implementation designed to run Supertonic 3 on-device [ios/README.md:1-10](). Built using `xcodegen` [ios/README.md:37-56](), the app structures its architecture around modular components including `App.swift`, `ContentView.swift`, `TTSViewModel.swift`, `TTSService.swift`, and `AudioPlayer.swift` [ios/README.md:67-72]. It supports multiline text input, NFE (denoising step) adjustment sliders, language selection, and real-time RTF (Real-Time Factor) calculation displaying elapsed time versus generated audio duration [ios/README.md:9-16].

For complete details on project generation, asset bundling, and runtime wrapper implementation, see [iOS Demo App](#4.2).

*Sources: ios/README.md:1-86*

---

## 4.3 Flutter Desktop/Mobile App

The Flutter client provides a cross-platform wrapper utilizing the `flutter_onnxruntime` package [flutter/README.md:9-12](). Centered around `lib/main.dart` and helper utilities, the application manages asset bundling, pubspec dependencies, and platform-specific configurations [flutter/README.md:1-12](). Current testing and verification focus primarily on macOS desktop execution via Xcode project runners, Podfiles, and security entitlements [flutter/README.md:11-26].

For complete details on package dependencies, build steps, and desktop integration, see [Flutter Desktop/Mobile App](#4.3).

*Sources: flutter/README.md:1-45*

---

# Page: Web Demo (ONNX Runtime Web + Vite)

# Web Demo (ONNX Runtime Web + Vite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/README.md](web/README.md)
- [web/helper.js](web/helper.js)
- [web/index.html](web/index.html)
- [web/main.js](web/main.js)
- [web/package.json](web/package.json)
- [web/style.css](web/style.css)
- [web/vite.config.js](web/vite.config.js)

</details>



## Purpose and Scope
This page details the client-side web application implementation located in the `web/` directory. The web demo provides a fully browser-based Text-to-Speech (TTS) interface powered by `onnxruntime-web` and bundled with Vite. It supports WebGPU acceleration with automatic fallback to WebAssembly (WASM), real-time multilingual text normalization across 31 languages, browser-based audio playback using the Web Audio API, and client-side WAV file export.

Sources: `web/README.md:1-42()`, `web/package.json:1-21()`

---

## Build Configuration and Asset Serving
The web application uses Vite as its build tool and development server (`web/vite.config.js:34-46()`). Because the ONNX model files and voice style JSONs reside in the repository root's `assets/` directory (`../assets`), the Vite configuration defines a custom middleware plugin called `serveRootAssets()` (`web/vite.config.js:9-32()`).

This plugin intercepts HTTP requests targeting `/assets` and streams files directly from the parent assets directory:

```javascript
function serveRootAssets() {
  return {
    name: 'serve-root-assets',
    configureServer(server) {
      server.middlewares.use('/assets', (req, res, next) => {
        const urlPath = decodeURIComponent((req.url || '').split('?')[0]);
        const filePath = path.resolve(rootAssetsDir, `.${urlPath}`);
        // ... serves file via createReadStream
      });
    }
  };
}
```
Sources: `web/vite.config.js:1-46()`, `web/package.json:1-21()`

---

## User Interface and Application Lifecycle
The user interface is defined in `web/index.html` and styled via `web/style.css`. It features a responsive two-column grid (`web/style.css:26-32()`) separating input controls (voice style selector, language dropdown, text area, generation parameters) from the output panel (audio player, generation statistics, download actions).

### Initialization and Hardware Acceleration Fallback
When the page loads, `main.js` invokes `initializeModels()` (`web/main.js:72-123()`). This function attempts to load the ONNX models using the **WebGPU** execution provider first for optimal performance. If WebGPU initialization fails due to browser incompatibility or lack of hardware support, it catches the exception (`web/main.js:94-106()`) and automatically falls back to **WebAssembly (WASM)**.

```mermaid
title "Model Initialization and Execution Provider Fallback"
graph TD
    A[StartLoadModels] --> B[TryWebGPUExecution]
    B -->|Success| C[SetBackendWebGPU]
    B -->|Error| D[FallbackToWASM]
    D --> E[SetBackendWASM]
    C --> F[LoadDefaultVoiceStyle]
    E --> F[LoadDefaultVoiceStyle]
    F --> G[EnableGenerateButton]
```
Sources: `web/index.html:1-121()`, `web/main.js:72-123()`, `web/style.css:1-50()`

---

## Text Preprocessing and Inference Pipeline (`web/helper.js`)

The core text processing and model execution logic reside in `web/helper.js`. 

### Unicode Text Normalization
The `UnicodeProcessor` class (`web/helper.js:13-136()`) transforms raw input strings into integer token arrays compatible with the ONNX models:
1. **Normalization**: Applies NFKD Unicode normalization (`web/helper.js:39()`).
2. **Emoji and Symbol Sanitization**: Strips wide Unicode emoji blocks and replaces punctuation dashes (`web/helper.js:41-67()`).
3. **Language Wrapping**: Validates the selected language against `AVAILABLE_LANGS` (`web/helper.js:4()`) and wraps the string in XML-style language tags `<${lang}>${text}</${lang}>` (`web/helper.js:111-116()`).
4. **Tokenization**: Maps Unicode code points through the indexer array to generate `textIds` and computes attention masks (`web/helper.js:21-34()`).

```mermaid
title "Text Preprocessing and Inference Flow"
graph TD
    I[RawInputText] --> U[UnicodeProcessor.call]
    U -->|NFKD & Emoji Removal| N[NormalizedText]
    N -->|Wrap Lang Tags| T[LanguageTaggedText]
    T -->|Map CodePoints| ID[TextIdsTensor]
    ID --> DP[DurationPredictor]
    ID --> TE[TextEncoder]
    DP --> LAT[SampleNoisyLatent]
    TE --> LAT
    LAT --> VEC[VectorEstimatorLoop]
    VEC --> VOC[VocoderOrt]
    VOC --> WAV[WavFileBuffer]
```
Sources: `web/helper.js:1-136()`

### Execution Flow across ONNX Models
The `TextToSpeech` class (`web/helper.js:151-160()`) coordinates execution across multiple ONNX runtime sessions:
- **Duration Predictor (`dpOrt`)**: Computes phoneme/text durations (`web/helper.js:177-183()`), scaled inversely by the `speed` parameter (`web/helper.js:185-187()`).
- **Text Encoder (`textEncOrt`)**: Generates text embeddings conditioned on speaker style tensors (`web/helper.js:190-195()`).
- **Vector Estimator (`vectorEstOrt`)**: Performs iterative flow-matching denoising steps.
- **Vocoder (`vocoderOrt`)**: Converts the synthesized latent representation into raw audio waveforms.

Sources: `web/helper.js:138-200()`

---

## Audio Playback and WAV Export
Once the vocoder generates raw audio samples, `main.js` and `helper.js` package the buffer into a standard PCM WAV container. 
- **Web Audio API**: The resulting audio blob is bound to an HTML5 `<audio>` element (`web/style.css:303-307()`) for immediate in-browser playback.
- **WAV Export**: Users can download the synthesized buffer directly via dynamically generated object URLs.
- **Statistics**: The UI displays generation metrics including total audio duration and inference latency (`web/README.md:40()`, `web/style.css:270-296()`).

Sources: `web/README.md:39-41()`, `web/main.js:1-292()`, `web/style.css:270-327()`

---
Sources: `web/README.md:1-130()`, `web/helper.js:1-200()`, `web/index.html:1-121()`, `web/main.js:1-292()`, `web/vite.config.js:1-46()`, `web/package.json:1-21()`, `web/style.css:1-327()`

---

# Page: iOS Demo App

# iOS Demo App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios/ExampleiOSApp/App.swift](ios/ExampleiOSApp/App.swift)
- [ios/ExampleiOSApp/AudioPlayer.swift](ios/ExampleiOSApp/AudioPlayer.swift)
- [ios/ExampleiOSApp/ContentView.swift](ios/ExampleiOSApp/ContentView.swift)
- [ios/ExampleiOSApp/Info.plist](ios/ExampleiOSApp/Info.plist)
- [ios/ExampleiOSApp/TTSService.swift](ios/ExampleiOSApp/TTSService.swift)
- [ios/ExampleiOSApp/TTSViewModel.swift](ios/ExampleiOSApp/TTSViewModel.swift)
- [ios/ExampleiOSApp/project.yml](ios/ExampleiOSApp/project.yml)
- [ios/README.md](ios/README.md)
- [web/.gitignore](web/.gitignore)

</details>



The purpose of this document is to provide full technical documentation for the iOS demo application located in `ios/ExampleiOSApp/`. This SwiftUI application runs the Supertonic 3 multilingual Text-to-Speech engine on-device using the `OnnxRuntimeBindings` Swift package. It demonstrates multi-language support (31 languages), real-time denoising steps (NFE) configuration, voice style selection, on-device WAV generation, audio playback, and real-time Real-Time Factor (RTF) calculations.

Sources: `ios/README.md:1-86` [ios/README.md]()

---

## 1. High-Level Architecture and Control Flow

The iOS application follows an MVVM (Model-View-ViewModel) design pattern combined with a service layer wrapper (`TTSService`) that interfaces directly with the ONNX Runtime and the shared Swift helper library.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["User Text Input"] --> B["Language and Voice Selection"]
    end

    subgraph "CodeEntitySpace"
      B --> C["TTSViewModel.swift:TTSViewModel.generate()"]
      C --> D["TTSService.swift:TTSService.synthesize()"]
      D --> E["Helper.swift:loadVoiceStyle()"]
      D --> F["OnnxRuntimeBindings:TextToSpeech.call()"]
      F --> G["AudioPlayer.swift:AudioPlayer.play()"]
      G --> H["AVFoundation:AVAudioPlayer"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

Sources: `ios/ExampleiOSApp/TTSViewModel.swift:33-60` [ios/ExampleiOSApp/TTSViewModel.swift](), `ios/ExampleiOSApp/TTSService.swift:90-105` [ios/ExampleiOSApp/TTSService.swift]()

---

## 2. Project Structure and Asset Bundling (`project.yml`)

The Xcode project is completely defined via `project.yml` using `xcodegen`. This design avoids committing binary Xcode workspace files to version control. 

### Project Configuration and Dependencies
The project targets iOS 15.0+ and integrates the Microsoft ONNX Runtime Swift Package Manager dependency (`onnxruntime-swift-package-manager` version `1.16.0` or higher). Source files include local app files as well as the shared Swift helper `../../swift/Sources/Helper.swift`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["XcodeGen Manifest"] --> B["ExampleiOSApp Xcode Project"]
    end

    subgraph "CodeEntitySpace"
      A --> C["ios/ExampleiOSApp/project.yml:1-30"]
      C --> D["onnxruntime-swift-package-manager:1.16.0"]
      C --> E["swift/Sources/Helper.swift"]
      C --> F["ios/ExampleiOSApp/onnx (Folder Reference)"]
      C --> G["ios/ExampleiOSApp/voice_styles (Folder Reference)"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```

Sources: `ios/ExampleiOSApp/project.yml:1-30` [ios/ExampleiOSApp/project.yml]()

---

## 3. Inference Service Layer (`TTSService.swift`)

`TTSService` manages the ONNX Runtime environment, loads model weights from the app bundle, and executes end-to-end synthesis.

### Core Types and Initialization
* **`Voice` Enum**: Supports `.male` and `.female` styles [ios/ExampleiOSApp/TTSService.swift:5]().
* **`Language` Enum**: Encapsulates 31 distinct language codes plus `.na` (Auto / language-agnostic) with human-readable display names [ios/ExampleiOSApp/TTSService.swift:6-76]().
* **`init()`**: Initializes an `ORTEnv` with `.warning` logging and loads the bundled `TextToSpeech` pipeline from the localized ONNX asset directory [ios/ExampleiOSApp/TTSService.swift:78-88]().

### Synthesis Pipeline
The `synthesize(text:nfe:voice:language:)` method performs the following sequence:
1. Locates the voice style JSON file (`M1.json` or `F1.json`) within the bundle [ios/ExampleiOSApp/TTSService.swift:91-92]().
2. Parses the style via `loadVoiceStyle` [ios/ExampleiOSApp/TTSService.swift:93]().
3. Invokes the packed `TextToSpeech` component (`textToSpeech.call(...)`) to compute raw audio samples and duration [ios/ExampleiOSApp/TTSService.swift:96]().
4. Truncates and writes the output samples to a temporary WAV file (`supertonic_tts_<UUID>.wav`) [ios/ExampleiOSApp/TTSService.swift:97-102]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["Text, NFE, Voice, Language"] --> B["TTSService Synthesis Request"]
    end

    subgraph "CodeEntitySpace"
      B --> C["TTSService.swift:TTSService.synthesize()"]
      C --> D["TTSService.swift:locateVoiceStyleURL()"]
      C --> E["Helper.swift:loadVoiceStyle()"]
      C --> F["TextToSpeech.call()"]
      F --> G["Helper.swift:writeWavFile()"]
      G --> H["FileManager temporaryDirectory WAV URL"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

Sources: `ios/ExampleiOSApp/TTSService.swift:4-168` [ios/ExampleiOSApp/TTSService.swift]()

---

## 4. State Management and User Interface

### ViewModel (`TTSViewModel.swift`)
Annotated with `@MainActor`, `TTSViewModel` exposes published properties controlling text input, NFE steps (`nfe`), selected voice (`voice`), active language (`language`), loading indicators, error banners, and performance metrics (`rtfText`) [ios/ExampleiOSApp/TTSViewModel.swift:4-23](). 

The `generate()` function dispatches synthesis to a background task, measures execution duration via `Date()`, queries audio file length with `AVAudioFile`, and updates UI state on the main thread [ios/ExampleiOSApp/TTSViewModel.swift:33-60]().

### View Layer (`ContentView.swift` and `AudioPlayer.swift`)
* **`ContentView`**: Houses a gradient background, a multiline `TextEditor` for input text, an NFE adjustment slider (`2...15`), a segmented voice picker (`M`/`F`), a menu language picker for all 31 supported languages, and primary Action buttons (`Generate`, `Play`/`Stop`) [ios/ExampleiOSApp/ContentView.swift:3-98]().
* **`AudioPlayer`**: Wraps `AVAudioPlayer` to handle data-backed audio playback and delegates completion events back to the view model [ios/ExampleiOSApp/AudioPlayer.swift:4-30]().

Sources: `ios/ExampleiOSApp/TTSViewModel.swift:4-82` [ios/ExampleiOSApp/TTSViewModel.swift](), `ios/ExampleiOSApp/ContentView.swift:3-100` [ios/ExampleiOSApp/ContentView.swift](), `ios/ExampleiOSApp/AudioPlayer.swift:4-30` [ios/ExampleiOSApp/AudioPlayer.swift]()

---

# Page: Flutter Desktop/Mobile App

# Flutter Desktop/Mobile App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flutter/README.md](flutter/README.md)
- [flutter/lib/helper.dart](flutter/lib/helper.dart)
- [flutter/lib/main.dart](flutter/lib/main.dart)
- [flutter/macos/Podfile](flutter/macos/Podfile)
- [flutter/macos/Runner/MainFlutterWindow.swift](flutter/macos/Runner/MainFlutterWindow.swift)
- [flutter/pubspec.yaml](flutter/pubspec.yaml)

</details>



This page documents the Flutter implementation of the Supertonic 3 text-to-speech client application, located in the `flutter/` directory [flutter/README.md:1-44](). The application provides a desktop/mobile graphical interface running fully on-device via ONNX Runtime (`flutter_onnxruntime`), handling text preprocessing, tensor execution, local WAV file storage, and audio playback (`just_audio`).

---

## 1. Project Dependencies and Build Configuration

The Flutter project targets Flutter SDK `^3.5.0` [flutter/pubspec.yaml:5-6]() and relies on specialized packages for ONNX inference, audio playback, argument parsing, directory path resolution, and logging [flutter/pubspec.yaml:8-16](). 

The local asset bundle bundles the ONNX model files and voice style JSON configurations directly into the application binary [flutter/pubspec.yaml:22-26]().

```yaml
dependencies:
  flutter:
    sdk: flutter
  flutter_onnxruntime: ^1.6.0
  args: ^2.4.0
  path_provider: ^2.1.1
  just_audio: ^0.10.5
  logger: ^2.0.2
```
*Sources: [flutter/pubspec.yaml:1-26]()*

Targeting macOS requires configuring CocoaPods and the Xcode runner project with static linkage and a minimum deployment target of macOS `14.0` [flutter/macos/Podfile:1-45]().

| Build Parameter | Configuration Value | Description |
|---|---|---|
| Platform Target | macOS `14.0` | Minimum OS version required for `flutter_onnxruntime` [flutter/macos/Podfile:1]() |
| Linkage | `use_frameworks! :linkage => :static` | Static framework linking for CocoaPods dependencies [flutter/macos/Podfile:30]() |
| Asset Bundles | `assets/onnx/`, `assets/voice_styles/` | Local model weights and voice JSON profiles [flutter/pubspec.yaml:22-26]() |

*Sources: [flutter/macos/Podfile:1-45](), [flutter/pubspec.yaml:1-26]()*

---

## 2. UI and State Management (`main.dart`)

The UI is structured around a stateful widget `TTSPage` managed inside `flutter/lib/main.dart` [flutter/lib/main.dart:27-34](). It maintains states for model initialization loading (`_isLoading`), speech generation (`_isGenerating`), audio playback (`_isPlaying`), selected language (`_selectedLang`), and total inference steps (`_totalSteps`) [flutter/lib/main.dart:34-50]().

### Initialization and Generation Flow

```mermaid
graph TD
    A["MainApp Entry"] --> B["TTSPage initState"]
    B --> C["_loadModels()"]
    C --> D["loadTextToSpeech('assets/onnx')"]
    C --> E["loadVoiceStyle(['assets/voice_styles/M1.json'])"]
    D --> F["Ready State"]
    E --> F
    F --> G["_generateSpeech()"]
    G --> H["_textToSpeech!.call(...)"]
    H --> I["writeWavFile(...)"]
    I --> J["_audioPlayer.setAudioSource(...)"]
    J --> K["_audioPlayer.play()"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style K fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram: Natural Language Space to Code Entity Space for model loading and TTS inference workflow.*
*Sources: [flutter/lib/main.dart:51-177]()*

The application initializes the `AudioPlayer` state machine listeners to track processing states such as buffering, completed playback, or loading errors [flutter/lib/main.dart:58-75](). Generated PCM floating-point arrays returned by the ONNX runner are written locally to a temporary directory file using `writeWavFile` before being queued into `just_audio` [flutter/lib/main.dart:145-169]().

*Sources: [flutter/lib/main.dart:1-388]()*

---

## 3. Text Preprocessing and Inference Helpers (`helper.dart`)

Text normalization and multilingual preparation are handled in `flutter/lib/helper.dart` [flutter/lib/helper.dart:1-198](). Supertonic 3 supports 31 distinct languages plus code `na` [flutter/lib/helper.dart:14-16]().

### Preprocessing Pipeline

```mermaid
graph TD
    A["Raw Input Text"] --> B["_applyNfkdDecomposition()"]
    B --> C["_decomposeHangulSyllable() / _latinDecompositions"]
    C --> D["Emoji Regex Replacement"]
    D --> E["Symbol and Dash Normalization"]
    E --> F["Expression Expansion e.g., i.e., @"]
    F --> G["Punctuation Spacing Fixes"]
    G --> H["Trailing Period Enforcement"]
    H --> I["Preprocessed Text Output"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style I fill:#fff,stroke:#000,stroke-width:2px
```
*Diagram: Text Preprocessing Pipeline mapping raw strings to normalized tokens.*
*Sources: [flutter/lib/helper.dart:111-198]()*

The helper module implements custom NFKD-like decomposition for Hangul syllables (splitting them into leading, vowel, and trailing Jamos) as well as accented Latin character expansions for Spanish, Portuguese, and French (`es`, `pt`, `fr`) [flutter/lib/helper.dart:28-129]().

*Sources: [flutter/lib/helper.dart:1-695]()*

---

## 4. macOS Runner Integration

The native macOS runner container instantiates a `MainFlutterWindow` which initializes the Flutter view controller and registers generated plugins [flutter/macos/Runner/MainFlutterWindow.swift:1-15]().

```swift
import Cocoa
import FlutterMacOS

class MainFlutterWindow: NSWindow {
  override func awakeFromNib() {
    let flutterViewController = FlutterViewController()
    let windowFrame = self.frame
    self.contentViewController = flutterViewController
    self.setFrame(windowFrame, display: true)

    RegisterGeneratedPlugins(registry: flutterViewController)

    super.awakeFromNib()
  }
}
```
*Sources: [flutter/macos/Runner/MainFlutterWindow.swift:1-15]()*

*Sources: [flutter/macos/Runner/MainFlutterWindow.swift:1-15]()*

---

# Page: Repository Tooling and Conventions

# Repository Tooling and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [csharp/.gitignore](csharp/.gitignore)
- [test_all.sh](test_all.sh)

</details>



## Purpose and Scope

This page covers cross-cutting repository mechanics and conventions for the Supertonic codebase. It addresses unified multi-port testing infrastructure, Git version control configurations (including Git LFS and platform ignores), asset management strategies, and documentation media structure. 

As a parent page, this section provides a high-level summary of repository tooling and directs readers to specialized child pages for granular technical details. For multi-port verification mechanics, see [Cross-Language Test Script](#5.1). For asset symlinking, LFS tracking, and ignore conventions, see [Assets, Ignore Rules, and Media](#5.2).

Sources:
- `test_all.sh` [test_all.sh:1-189]()
- `.gitattributes` [.gitattributes:1-3]()
- `csharp/.gitignore` [csharp/.gitignore:1-41]()

---

## 5.1 Cross-Language Test Script

The Supertonic repository maintains parity across multiple language ports (Python, C++, Rust, Go, Java, C#, Node.js, and Swift) using a centralized orchestration script: `test_all.sh` [test_all.sh:1-189](). This script standardizes verification by feeding identical test inputs, voice styles, and parameters into each runtime environment, then gathering metrics and comparing outputs.

Users can select from multiple execution modes within the script, including default inference, batch processing, and long-form multi-chunk text generation [test_all.sh:22-63](). The script automates cleanup of result artifacts [test_all.sh:78-106]() and computes aggregate statistics on generated audio files (such as total size and average file size) [test_all.sh:142-170]().

```mermaid
graph TD
    UserSelection["User Test Mode Choice"] --> Script[test_all.sh]
    Script --> Clean["Clean results/ Folders"]
    Clean --> RunPython["Run Python Port py/example_onnx.py"]
    Clean --> RunCPP["Run C++ Port cpp/build/example_onnx"]
    Clean --> RunRust["Run Rust Port rust/src/example_onnx.rs"]
    Clean --> RunGo["Run Go Port go/example_onnx.go"]
    Clean --> RunCSharp["Run C# Port csharp/ExampleONNX.cs"]
    Clean --> RunJava["Run Java Port java/ExampleONNX.java"]
    Clean --> RunNode["Run Node.js Port nodejs/example_onnx.js"]
    Clean --> RunSwift["Run Swift Port swift/Sources/ExampleONNX.swift"]
    RunPython --> Stats["show_stats() Metric Aggregation"]
    RunCPP --> Stats
    RunRust --> Stats
    RunGo --> Stats
    RunCSharp --> Stats
    RunJava --> Stats
    RunNode --> Stats
    RunSwift --> Stats
```
*Figure 1: Orchestration of multi-port verification via `test_all.sh`.*

For full details on test suites, parameter passing, and port output validation, refer to [Cross-Language Test Script](#5.1).

Sources:
- `test_all.sh` [test_all.sh:1-189]()

---

## 5.2 Assets, Ignore Rules, and Media

Managing binary weights, build artifacts, and documentation visuals across multiple language ecosystems requires strict repository conventions. Large ONNX model weights (`assets/onnx/*.onnx`) are tracked using Git LFS, configured explicitly in `.gitattributes` [.gitattributes:1-3](). 

Platform-specific and build-generated files are excluded from source control using granular `.gitignore` files tailored to each language framework (such as `csharp/.gitignore` [csharp/.gitignore:1-41](), which targets `bin/`, `obj/`, visual studio metadata, and output WAV files).

```mermaid
graph TD
    RepoRoot["Repository Root"] --> GitAttrs[".gitattributes"]
    RepoRoot --> IgnoreFiles["Per-Directory .gitignore"]
    RepoRoot --> AssetsDir["assets/"]
    
    GitAttrs --> LFSFilter["Filter LFS for assets/onnx/*.onnx"]
    GitAttrs --> LinguistIgnore["Ignore web/ and ios/ via linguist"]
    
    IgnoreFiles --> CSharpIgnore["csharp/.gitignore excludes bin/ and results/wav"]
    
    AssetsDir --> OnnxModels["assets/onnx/"]
    AssetsDir --> VoiceStyles["assets/voice_styles/"]
```
*Figure 2: Repository-wide asset control and ignore rule hierarchy.*

For details on setting up per-language asset symlinks, Git LFS hooks, and documentation media storage, refer to [Assets, Ignore Rules, and Media](#5.2).

Sources:
- `.gitattributes` [.gitattributes:1-3]()
- `csharp/.gitignore` [csharp/.gitignore:1-41]()

---

# Page: Cross-Language Test Script

# Cross-Language Test Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_all.sh](test_all.sh)

</details>



## Purpose and Scope

The `test_all.sh` script is the cross-language validation harness for the Supertonic repository. Its primary purpose is to ensure that every implemented language port (Python, C++, Rust, Go, Java, C#, Node.js, and Swift) can be exercised using standardized inputs, produce uniform output structure, and satisfy execution contracts across different runtimes and native toolchains. 

Sources: [test_all.sh:1-21]()

---

## Environment Initialization and Caching

The script begins by enforcing strict bash execution flags (`set -e` and `set -o pipefail`) to fail immediately upon any command error or pipeline failure [test_all.sh:6-7](). It establishes isolated cache paths for package managers and compiler modules to prevent host pollution and ensure reproducible runs across different development environments [test_all.sh:12-15]().

```mermaid
graph TD
    A[""Start Script""] --> B[""Set Bash Flags (set -e, set -o pipefail)""]
    B --> C[""Initialize Environment Variables""]
    C --> D[""Create Cache Dirs (.uv-cache, .clang-module-cache, .swift-home)""]
    
    subgraph "Code Entity Space"
    C
    D
    end
    
    Sources: [test_all.sh:6-16]()
```

Sources: [test_all.sh:6-16]()

---

## Test Mode Selection

Operators can select from four distinct test execution modes interactively [test_all.sh:22-31](). These modes dictate whether the harness runs default single-inference assertions, multilingual batch tests, long-form chunked generation tests, or a combination of all three.

| Mode Choice | Target Flag Variable | Description |
| :--- | :--- | :--- |
| `1` | `TEST_DEFAULT=true` | Runs default inference tests only [test_all.sh:34-36]() |
| `2` | `TEST_BATCH=true` | Runs batch inference tests only [test_all.sh:40-42]() |
| `3` | `TEST_LONGFORM=true` | Runs long-form inference tests only [test_all.sh:46-48]() |
| `4` | All set to `true` | Runs default, batch, and long-form tests sequentially [test_all.sh:52-54]() |

Sources: [test_all.sh:22-63]()

---

## Standardized Test Datasets

To guarantee apples-to-apples comparisons across language ports, `test_all.sh` hardcodes specific voice styles, multi-language phrases, and stress-test strings.

* **Batch Voice Styles:** `assets/voice_styles/M1.json` and `assets/voice_styles/F1.json` [test_all.sh:67-68]()
* **Batch Multilingual Texts:** 
  * English (`en`): `"The sun sets behind the mountains, painting the sky in shades of pink and orange."` [test_all.sh:69,71]()
  * Korean (`ko`): `"오늘 아침에 공원을 산책했는데, 새소리와 바람 소리가 너무 기분 좋았어요."` [test_all.sh:70,72]()
* **Long-Form Text:** A detailed multi-sentence narrative designed to exercise paragraph/sentence boundary chunking and pause insertion algorithms [test_all.sh:75-77]().

Sources: [test_all.sh:66-77]()

---

## Results Cleanup and Toolchain Discovery

Before execution, the script prompts the user to clean prior output artifacts across all port-specific result directories [test_all.sh:78-106](). It also includes robust fallback routines for discovering keg-only or non-standard toolchain installations on macOS and Linux (such as Homebrew-managed .NET 9 and OpenJDK 17) [test_all.sh:119-140]().

```mermaid
graph TD
    A[""User Prompt: Clean Results?""] -->|Yes| B[""Iterate RESULT_DIRS Array""]
    B --> C[""Remove py/results, nodejs/results, go/results, rust/results, csharp/results, java/results, swift/results, cpp/build/results""]
    A -->|No| D[""Proceed to Toolchain Detection""]
    C --> D
    D --> E[""Verify .NET Core 9 and OpenJDK 17 Paths""]

    Sources: [test_all.sh:78-140]()
```

Sources: [test_all.sh:78-140]()

---

## Execution Helpers and Statistics Reporting

The harness defines utility functions to format console output, track pass/fail arrays, calculate generated `.wav` file statistics (total size, average size, and file count), and execute each port's runner with redirected output streams [test_all.sh:141-189]().

```mermaid
graph TD
    A[""run_test Function Called""] --> B[""Change Directory to Port Path""]
    B --> C[""Determine results_dir""]
    C --> D[""Execute eval cmd & Pipe output to sed""]
    D --> E[""show_stats Function Called""]
    E --> F[""Find all .wav files in results_dir""]
    F --> G[""Compute Total Size & Average Size via bc""]
    G --> H[""Print Metrics to Console""]

    Sources: [test_all.sh:141-189]()
```

Sources: [test_all.sh:141-189]()

---

# Page: Assets, Ignore Rules, and Media

# Assets, Ignore Rules, and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [csharp/Supertonic.csproj](csharp/Supertonic.csproj)
- [img/supertonic_preview_0.1.jpg](img/supertonic_preview_0.1.jpg)
- [img/voicebuilder_img.png](img/voicebuilder_img.png)

</details>



## Purpose and Scope
This section details the organization of large binary assets, model weights, version control exclusion rules, and visual documentation artifacts within the Supertonic codebase. Because the repository supports multiple language implementations and platform SDKs [1.1](), asset management relies on centralized directory structures, symlinking strategies, strict `.gitignore` patterns [/.gitignore:1-64](), and standardized visual assets for documentation.

---

## 1. Asset Directory Layout and Symlinking Strategy

Supertonic separates its model weights, ONNX runtimes, and voice style configurations from source code by housing them under a top-level `assets/` directory. Since individual language ports (e.g., Python, C++, Rust, Go, C#, Java, Node.js, Swift, Flutter) require access to these model files during test execution and CLI runs, the repository utilizes filesystem symlinks or local directory mounts to reference the central asset repository without duplicating binary files.

```
assets/
├── onnx/
│   ├── supertonic_v1.onnx
│   ├── supertonic_v2.onnx
│   └── supertonic_v3.onnx
└── voice_styles/
    ├── M1.json
    ├── M2.json
    ├── F1.json
    └── ...
```

### Asset Resolution Flow
The following diagram illustrates how runtime environments resolve paths to model files and voice style metadata across multiple language bindings.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Model Weights Directory"]
        B["Voice Style Metadata"]
        C["Language SDK Runports"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["assets/onnx/"]:::file
        E["assets/voice_styles/"]:::file
        F[".gitignore"]:::file
    end

    A --> D
    B --> E
    C -->|"--onnx-dir"| D
    C -->|"--voice-style"| E
    D -.->|Excluded| F
    E -.->|Excluded| F

    classDef file fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [.gitignore:1-4](), [csharp/Supertonic.csproj:1-16]()*

---

## 2. Ignore Rules and Version Control Configuration (`.gitignore`)

To prevent multi-gigabyte ONNX models, build artifacts, virtual environments, and scratch output files from bloating the repository history, a comprehensive `.gitignore` file is maintained at the root level [/.gitignore:1-64]().

### Excluded Asset Classes

| Category | Excluded Patterns / Paths | Rationale |
| :--- | :--- | :--- |
| **Model Weights** | `assets/`, `*.onnx`, `onnx/` | Heavy binary weights are fetched separately from Hugging Face rather than stored in Git. |
| **Execution Outputs** | `results/`, `results_v3_sdk/` | Generated WAV files and intermediate spectrograms from test runs [5.1](). |
| **Language Environments** | `.venv/`, `venv/`, `node_modules/`, `.m2/`, `.dotnet/`, `.uv-cache/` | Local package managers and dependency caches. |
| **Build Artifacts** | `build/`, `dist/`, `.build/`, `*.xcodeproj`, `Target/` | Native compilation outputs for Swift, C++, Rust (`Cargo`), and Java. |
| **IDE / OS Artifacts** | `.DS_Store`, `.vscode/`, `.idea/`, `*.swp` | Local editor and operating system metadata. |

The exclusion rules for core model storage are defined explicitly at the top of the ignore configuration:

```text
assets/

*.onnx
onnx/

# Output files
results
results_v3_sdk/
```
*Sources: [.gitignore:1-9]()*, [.gitignore:10-64]()

---

## 3. Documentation Assets and Metrics Visualizations (`img/`)

The `img/` directory stores graphical aids, architectural overviews, UI previews, and Voice Builder tool diagrams used throughout the documentation wiki and README files.

### Key Visual Assets

* **`img/voicebuilder_img.png`**: Architectural schema and workflow diagrams for the Voice Builder configuration module, illustrating parameter manipulation for voice styles M1–M5 and F1–F5 [1.1]().
* **`img/supertonic_preview_0.1.jpg`**: Visual preview of the client application interfaces and web/mobile UI wrappers [4.1](), [4.2](), [4.3]().

### Media Pipeline and Documentation Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        G["Voice Builder Tool"]
        H["Web / Mobile SDK Previews"]
        I["Benchmark Metrics"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        J["img/voicebuilder_img.png"]:::file
        K["img/supertonic_preview_0.1.jpg"]:::file
    end

    G --> J
    H --> K
    I --> J

    classDef file fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [img/voicebuilder_img.png:1-53](), [img/supertonic_preview_0.1.jpg:1-23]()*

---

## Sources
- [.gitignore:1-64]()
- [csharp/Supertonic.csproj:1-16]()
- [img/voicebuilder_img.png:1-53]()
- [img/supertonic_preview_0.1.jpg:1-23]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ios/README.md](ios/README.md)
- [py/README.md](py/README.md)
- [web/README.md](web/README.md)

</details>



This wiki page provides full technical definitions, architectural roles, and codebase entity pointers for core terminology used across the Supertonic multilingual text-to-speech engine repositories.

---

## 1. Core System & Model Versions

### Supertonic 1 / 2 / 3
* **Definition**: Iterative releases of the Supertonic on-device multilingual TTS architecture. Supertonic 1 established the lightweight 99M-parameter footprint; Supertonic 2 expanded multilingual capabilities (preserved on the `release/supertonic-2` branch); Supertonic 3 introduced full 31-language support, improved reading accuracy, reduced repeat/skip failure rates, and v2-compatible public ONNX assets.
* **Code Pointers & Implementation**: `[README.md:1-17]`, `[README.md:61-64]()`

### ONNX Runtime / onnxruntime-web
* **Definition**: Cross-platform inference accelerators used to execute the 99M-parameter model across native clients (Python, C++, Rust, Go, Java, C#, Swift) and the browser (`onnxruntime-web`).
* **Code Pointers & Implementation**: `[README.md:34-45]`, `[web/README.md:90-96]()`

### OnnxSlim
* **Definition**: Model optimization toolkit used to prune, fuse, and streamline ONNX computation graphs before quantization or edge deployment, ensuring minimal memory footprint and faster cold-starts.
* **Code Pointers & Implementation**: `[README.md:66-66]`, `[py/README.md:23-23]()`

### Voice Style JSON
* **Definition**: Pre-extracted style embedding files (`M1.json` through `M5.json` and `F1.json` through `F5.json`) that parameterize speaker identity, timbre, and prosody without requiring zero-shot reference audio processing at inference time.
* **Code Pointers & Implementation**: `[README.md:65-65]`, `[py/README.md:61-65]`, `[ios/README.md:17-18]()`

---

## 2. Inference & Execution Parameters

### NFE / Total-Step
* **Definition**: Number of Function Evaluations (or denoising steps) controlling the flow matching ODE solver. Increasing `--total-step` improves acoustic fidelity and phoneme alignment at the cost of higher latency.
* **Code Pointers & Implementation**: `[py/README.md:87-96]`, `[ios/README.md:11-16]`, `[web/README.md:76-76]()`

### RTF (Real-Time Factor)
* **Definition**: Performance metric calculated as `Elapsed Generation Time / Generated Audio Duration`. An RTF below 1.0 indicates synthesis faster than real-time playback.
* **Code Pointers & Implementation**: `[ios/README.md:15-15]`, `[ios/README.md:65-65]()`

### Batch Mode & Chunking
* **Definition**: 
  * **Chunking**: Automatic segmentation of long text inputs into blocks (max 300 characters) separated by 0.3-second natural pauses to prevent memory exhaustion and model degradation. Disabled when `--batch` is active.
  * **Batch Mode**: Processing multiple isolated voice-style and text pairs in a single forward execution vector.
* **Code Pointers & Implementation**: `[py/README.md:67-83]`, `[py/README.md:97-111]`, `[web/README.md:27-28]()`

---

## 3. Neural Architecture Components

### LARoPE (Local-Aware Rotary Position Embedding)
* **Definition**: Positional embedding mechanism optimized for local context windows within the 99M-parameter transformer backbone, maintaining stable prosody across long syntactic spans.
* **Code Pointers & Implementation**: `[README.md:34-40]()`

### SPFM (Supertonic Flow Matching)
* **Definition**: Continuous normalizing flow architecture that maps latent noise distributions directly to mel-spectrogram features, enabling rapid 8-step generation.
* **Code Pointers & Implementation**: `[README.md:34-42]()`

### RobustSpeechFlow
* **Definition**: End-to-end flow matching pipeline ensuring stable phoneme-to-audio alignment across diverse linguistic structures without autoregressive cascading errors.
* **Code Pointers & Implementation**: `[README.md:34-40]()`

---

## 4. Text Processing & Linguistics

### Expression Tags
* **Definition**: Inline markup tags (e.g., `<laugh>`, `<breath>`, `<sigh>`) embedded directly into input text strings to trigger natural human paralinguistic nuances during synthesis.
* **Code Pointers & Implementation**: `[README.md:43-43]()`

### Lang='na'
* **Definition**: Language-agnostic input specifier (`lang="na"`) allowing the text processing pipeline to handle text when the specific source language is unknown, bypassing explicit language adapter lookups across the 31 supported languages.
* **Code Pointers & Implementation**: `[README.md:39-39]`, `[README.md:50-51]()`

### UnicodeProcessor / Preprocessor
* **Definition**: Text normalization submodules responsible for sanitizing input strings, removing unsupported emojis, normalizing whitespace, expanding symbols, and handling punctuation mapping prior to tokenization.
* **Code Pointers & Implementation**: `[py/README.md:25-26]`, `[web/README.md:23-24]()`

---

## 5. Runtime & Build Tooling

### WebGPU / WASM EP (Execution Provider)
* **Definition**: Hardware acceleration backends for `onnxruntime-web`. WebGPU utilizes modern GPU compute shaders for low-latency browser inference, with automatic fallback to WebAssembly (WASM) CPU execution.
* **Code Pointers & Implementation**: `[web/README.md:34-34]`, `[web/README.md:111-115]()`

### Xcodegen
* **Definition**: Metaprogramming utility used in the iOS project to generate `.xcodeproj` files automatically from YAML project definitions (`project.yml`), managing asset bundling and build phases.
* **Code Pointers & Implementation**: `[ios/README.md:37-42]`, `[ios/README.md:72-73]()`

### UV
* **Definition**: Extremely fast Python package installer and resolver written in Rust, utilized for dependency synchronization (`uv sync`) and running ONNX scripts (`uv run example_onnx.py`).
* **Code Pointers & Implementation**: `[py/README.md:35-45]`, `[py/README.md:57-58]()`

### Fat JAR
* **Definition**: Self-contained Java archive containing compiled bytecode along with all packaged runtime dependencies and native ONNX Runtime libraries required to execute `ExampleONNX.java`.
* **Code Pointers & Implementation**: `[README.md:44-44]()`

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Inference & Runtime)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Input Text & Expression Tags"]
        NL2["Voice Style JSON (M1-M5, F1-F5)"]
        NL3["Language Code (31 languages or lang=na)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["UnicodeProcessor / Preprocessor"]
        CE2["example_onnx.py / TTSService.swift / main.js"]
        CE3["ONNX Runtime Execution Providers (WebGPU/WASM/CPU)"]
        CE4["SPFM & RobustSpeechFlow Models"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
```
*Sources: `[README.md:34-44]`, `[py/README.md:135-149]`, `[ios/README.md:67-73]`, `[web/README.md:88-96]()`*

### Diagram 2: Asset Management & Build Tooling Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_ASSETS["Hugging Face Model Weights & Voice Styles"]
        NL_BUILD["Project Configurations (Python, iOS, Web)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE_UV["uv sync / pyproject.toml"]
        CE_XCODE["xcodegen / project.yml"]
        CE_VITE["Vite bundler / web/index.html"]
        CE_ONNX["assets/onnx & assets/voice_styles"]
    end

    NL_ASSETS --> CE_ONNX
    NL_BUILD --> CE_UV
    NL_BUILD --> CE_XCODE
    NL_BUILD --> CE_VITE
    CE_UV --> CE_ONNX
    CE_XCODE --> CE_ONNX
    CE_VITE --> CE_ONNX
```
*Sources: `[README.md:1-17]`, `[py/README.md:33-45]`, `[ios/README.md:33-57]`, `[web/README.md:3-6]()`*