<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 9 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)
- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific jargon used throughout the Liquid AI Cookbook. It serves as a technical reference for onboarding engineers to understand how these concepts map to the implementation.

## Core Model Concepts

### LFM (Liquid Foundation Model)
The primary model family developed by Liquid AI. These models are characterized by their efficiency and performance on edge devices [README.md:17-18](). They include variants for text, vision-language (VL), and audio processing [README.md:35-56]().

### LFM-VL (Vision-Language Model)
A variant of LFM designed for multi-modal tasks involving images and text.
*   **Implementation:** Examples include `LFM2-VL-3B` for invoice parsing [README.md:37]() and `LFM2.5-VL-1.6B` for real-time video captioning [README.md:54]().
*   **Data Flow:** Typically processes query, image, and response tokens [finetuning/notebooks/sft_for_vision_language_model.ipynb:1-21]().

### LFM-Audio
A multi-modal variant capable of Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and interleaved audio-text conversation [README.md:53]().
*   **Implementation:** `LFM2.5-Audio-1.5B` is frequently used with `llama.cpp` or WebGPU [README.md:38,53]().

### Thinking / Reasoning Models
Models optimized for Chain-of-Thought (CoT) reasoning, often denoted with the `-Thinking` suffix.
*   **Implementation:** `LFM2.5-1.2B-Thinking` [README.md:39,55]().

Sources: [README.md:17-56](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:1-21]()

---

## Technical & Deployment Jargon

### LEAP Edge SDK
A specialized SDK for deploying LFMs on mobile and edge devices (Android/iOS), designed to make local deployment as simple as calling a cloud LLM API endpoint [README.md:59-61]().

### GGUF
The binary file format used by `llama.cpp` for model weights. It is the standard format for local inference in this repository [examples/audio-transcription-cli/README.md:94]().
*   **Code Pointer:** `LFM2.5-Audio-1.5B-GGUF` and `LFM2-1.2B-Tool-GGUF` are common identifiers [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18]().

### WebGPU
A modern browser API for GPU acceleration. Used in this codebase to run models entirely in-browser without server-side inference [README.md:46-48]().
*   **Implementation:** Utilizes ONNX Runtime Web and WebGPU backends [README.md:46-48]().

### Quantization
The process of reducing model weight precision (e.g., to 4-bit or 8-bit) to save memory and increase speed on consumer hardware [examples/audio-transcription-cli/README.md:59-64]().
*   **Code Pointer:** Quantization patterns like `Q8_0` or `Q4_0` appear in download scripts and CLI arguments [examples/audio-transcription-cli/README.md:66-70]().

Sources: [README.md:46-61](), [examples/audio-transcription-cli/README.md:59-94](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-31]()

---

## Agentic & Tooling Concepts

### MCP (Model Context Protocol)
An open standard for connecting AI models to data sources and tools.
*   **Implementation:** Used in desktop and agent workflows to manage structured server tools [README.md:41]().
*   **Key Concepts:** Dual-model orchestration, server-client bridge, and secure local tool execution [README.md:41]().

### Tool Calling / Function Calling
The ability of a model to output a structured request (usually JSON) to execute a specific function or tool [README.md:39]().
*   **Code Pointer:** Integrated into local runtimes and agent loops [README.md:39-42]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm used to fine-tune models for verifiable tasks like math or coding by comparing groups of model outputs [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:1-25]().

### Classifier Head
Small linear projections over the LFM hidden state used to make specific decisions (e.g., routing, intent) in a single forward pass [examples/telco-triage-ios/ARCHITECTURE.md:74-75]().
*   **Implementation:** `ClassifierHead.swift` handles the loading and inference of these weights on iOS [examples/telco-triage-ios/ARCHITECTURE.md:138]().

Sources: [README.md:39-42](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:1-25](), [examples/telco-triage-ios/ARCHITECTURE.md:74-138]()

---

## System Architecture Diagrams

### Local Inference Stack (Audio/Tooling)
This diagram bridges high-level demo requirements to the specific code entities involved in audio and tool-calling execution flows.

```mermaid
graph TD
    subgraph "User_Interface_Space"
        "UserVoice"["User Voice Input"]
        "CockpitUI"["Client Frontend UI"]
    end

    subgraph "Code_Entity_Space_(Python/C++)"
        "AudioServer"["llama-liquid-audio-server"]
        "ToolRuntime"["ToolCallingRuntime"]
        "LlamaServer"["llama-server (binary)"]
    end

    subgraph "Model_Space_(GGUF)"
        "AudioModel"["LFM2.5-Audio-1.5B-GGUF"]
        "ToolModel"["LFM2-1.2B-Tool-GGUF"]
    end

    "UserVoice" --> "AudioServer"
    "AudioServer" -- "STT Result" --> "CockpitUI"
    "CockpitUI" -- "WebSocket Message" --> "ToolRuntime"
    "ToolRuntime" -- "completion()" --> "LlamaServer"
    "LlamaServer" -- "Inference" --> "ToolModel"
    "AudioServer" -- "Inference" --> "AudioModel"
    "ToolRuntime" -- "FunctionCall" --> "CockpitUI"
```
Sources: [examples/audio-transcription-cli/README.md:92-108](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-68]()

### Telco Triage Edge Architecture
This diagram maps the iOS implementation of the local-first support assistant from natural language space to code and weight entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "UserQuery"["User Message Input"]
    end

    subgraph "Code_Entity_Space_(Swift/LFM)"
        "LFMEngine"["LFMEngine"]
        "CLFHead"["ClassifierHead.swift"]
        "DecisionVector"["TelcoDecisionVector"]
        "ToolExecutor"["ToolExecutor"]
    end

    subgraph "Weight_Space"
        "BaseGGUF"["lfm25-350m-base-Q4_K_M.gguf"]
        "ClfWeights"["Classifier Weights Bin"]
    end

    "UserQuery" --> "LFMEngine"
    "LFMEngine" --> "BaseGGUF"
    "LFMEngine" --> "CLFHead"
    "CLFHead" --> "ClfWeights"
    "CLFHead" -- "Linear Projection" --> "DecisionVector"
    "DecisionVector" -- "lane: local_tool" --> "ToolExecutor"
```
Sources: [examples/telco-triage-ios/INTEGRATION_GUIDE.md:37-51](), [examples/telco-triage-ios/ARCHITECTURE.md:41-83]()

---

## Fine-Tuning Terminology

### SFT (Supervised Fine-Tuning)
The process of training a model on a labeled dataset of instruction-response pairs to increase task-specific accuracy [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-17]().

### Unsloth
A library used for memory-efficient fine-tuning, providing accelerated training and reduced VRAM usage on consumer GPUs [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-102]().
*   **Code Pointer:** `FastVisionModel` patches and Unsloth integration helpers [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134]().

### LoRA / QLoRA
Parameter-efficient fine-tuning techniques that only train a small subset of adapter weights while keeping the base model frozen [finetuning/notebooks/sft_for_vision_language_model.ipynb:142-168]().
*   **Configuration:** Configured via rank, alpha, and target module flags [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-175]().

### CPT (Continued Pre-Training)
Training a base model on a large corpus of domain-specific text to improve its foundational knowledge without requiring instruction-tuning labels.

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-178]()

---

## Glossary Table

| Term | Definition | Code/File Reference |
| :--- | :--- | :--- |
| **STT** | Speech-to-Text (Transcription) | [examples/audio-transcription-cli/README.md:98-108]() |
| **TTS** | Text-to-Speech (Synthesis) | [examples/audio-transcription-cli/README.md:110-121]() |
| **uv** | Python package and project manager | [examples/lfm-encoder-classification/pyproject.toml:1-25]() |
| **MoE** | Mixture of Experts (Sparsity architecture) | [README.md:41]() |
| **A2B** | Architecture-to-Bits (specific LFM variant) | [README.md:41]() |
| **Audit Trail** | Local log of all tool executions for security | [README.md:41]() |
| **JSONL** | JSON Lines format for dataset serialization | [examples/lfm-encoder-classification/README.md:67-72]() |

Sources: [README.md:41](), [examples/audio-transcription-cli/README.md:98-121](), [examples/lfm-encoder-classification/pyproject.toml:1-25](), [examples/lfm-encoder-classification/README.md:67-72]()