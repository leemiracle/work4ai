<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 6 Glossary · fetched 2026-11-19 -->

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