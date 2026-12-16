<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 1 Overview · fetched 2026-11-19 -->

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

