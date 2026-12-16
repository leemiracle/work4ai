<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 1 Overview · fetched 2026-11-26 -->

# Overview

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
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This document provides a high-level overview of the Liquid AI Cookbook repository, its purpose, structure, and core components [README.md:17-18](). The Cookbook is a collection of production-ready examples, tutorials, and applications that demonstrate how to deploy and customize Liquid AI's LFM (Liquid Foundation Models) across different platforms [README.md:17-18]().

**Scope**: This page introduces the repository's organization, model families, deployment frameworks, and example categories [README.md:17-27](). For detailed setup instructions, see **Getting Started**. For model specifications, see **Model Families**. For deployment guides, see **Deployment Frameworks**. For fine-tuning workflows, see **Fine-Tuning Guide**.

Sources: [README.md:1-27]()

## Repository Purpose

The Cookbook serves three primary functions:

1. **Model Showcase**: Demonstrates capabilities of LFM models across text, vision-language, and audio modalities [README.md:17-18]().
2. **Deployment Reference**: Provides working implementations for `llama.cpp` (local/server), LEAP SDK (mobile), and WebGPU (browser) deployment stacks [README.md:31-85]().
3. **Learning Resource**: Offers complete, runnable examples ranging from simple CLI tools to complex multi-model agents [README.md:19-27]().

All examples emphasize **local-first inference** with no cloud API dependencies, enabling privacy-preserving AI applications that run entirely on-device [examples/audio-transcription-cli/README.md:73-77]().

Sources: [README.md:1-110](), [examples/audio-transcription-cli/README.md:73-77]()

## Repository Structure

Diagram: Repository Structure and Code Entity Map
```mermaid
graph TB
    subgraph ["RepositoryRoot"]
        README["README.md"]
        
        subgraph ["examples/audio-transcription-cli/"]
            CLI_SRC["src/audio_transcription_cli/"]
            CFG["config.py<br/>Config"]
            DL["model_downloader.py<br/>ModelDownloader"]
            WRAP["model_wrapper.py<br/>LFM2AudioWrapper"]
            TR["transcribe.py<br/>main() / cli()"]
        end
        
        subgraph ["finetuning/"]
            NOTEBOOKS["notebooks/<br/>grpo_with_trl_ifstruct.ipynb"]
            SCRIPTS["scripts/<br/>unsloth-sft-lfm2.5.py"]
            HOOKS["hooks/<br/>pre-commit"]
        end
    end
    
    TR --> CFG
    TR --> DL
    TR --> WRAP
    DL --> WRAP
```

**Directory Organization**

| Path | Purpose | Key Contents |
|------|---------|--------------|
| `examples/` | Ready-to-run applications | 15+ complete applications demonstrating various LFM capabilities [README.md:31-85]() |
| `finetuning/` | Model customization | Jupyter notebooks and scripts for SFT, GRPO, CPT with Unsloth/TRL [README.md:86-110]() |
| `finetuning/scripts/` | Training & Tooling | `unsloth-sft-lfm2.5.py` for optimized SFT; `clean_notebook.py` for output stripping [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-43]() |
| `finetuning/hooks/` | Git automation | Pre-commit hook for notebook cleaning |
| External: `LeapSDK-Examples/` | Mobile applications | Native Android (Kotlin) and iOS (Swift) examples [README.md:59-83]() |

Sources: [README.md:19-110](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:14-132]()

## Model Families Overview

The Cookbook supports three model families from the LiquidAI HuggingFace organization, each optimized for different modalities and deployment targets [README.md:17-18]().

### Model Family Specifications

| Model Family | Parameter Range | Variants | Primary Use Cases |
|--------------|----------------|----------|-------------------|
| **LFM2/2.5 Text** | 350M - 24B | Base, Instruct, Thinking, Tool | Text generation, reasoning, function calling [README.md:39-42]() |
| **LFM2/2.5 Vision-Language** | 450M - 3B | VL models | Image understanding, OCR, visual Q&A [README.md:37]() |
| **LFM2/2.5 Audio** | 1.5B | Audio models | ASR, TTS, interleaved audio-text [README.md:38]() |

Diagram: Model Family and Execution Pipeline Mapping
```mermaid
graph LR
    subgraph ["ModelFamilySpace"]
        subgraph ["TextModels"]
            LFM_INST["LFM2.5-1.2B-Instruct"]
            LFM_THINK["LFM2.5-1.2B-Thinking"]
            LFM_24B["LFM2-24B-A2B"]
        end
        
        subgraph ["AudioModels"]
            AUDIO["LFM2.5-Audio-1.5B"]
        end
    end
    
    subgraph ["CodeEntityExecution"]
        DL_CLASS["ModelDownloader<br/>model_downloader.py"]
        WRAP_CLASS["LFM2AudioWrapper<br/>model_wrapper.py"]
        CFG_CLASS["Config<br/>config.py"]
    end
    
    AUDIO --> DL_CLASS
    DL_CLASS --> WRAP_CLASS
    CFG_CLASS --> WRAP_CLASS
```

**Model Specializations**:
- **Base**: Foundation models for fine-tuning [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-43]().
- **Instruct**: Chat-optimized with instruction following [README.md:103]().
- **Thinking**: Chain-of-thought reasoning with explicit reasoning traces [README.md:55]().
- **Tool**: Function calling with JSON schema validation [README.md:52]().
- **A2B MoE**: Mixture-of-Experts with 24B total, 2.3B active parameters [README.md:41]().

Sources: [README.md:36-46](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()

## Deployment Framework Mapping

The repository demonstrates three parallel deployment stacks, each with distinct model formats and runtimes [README.md:31-85]().

**Deployment Stack Comparison**

| Stack | Runtime | Format | Platform | Example Projects |
|-------|---------|--------|----------|------------------|
| **llama.cpp** | `llama-server`, `llama-cpp-python` | GGUF | Linux, macOS, Windows | `invoice-parser`, `flight-search-assistant` [README.md:37-39]() |
| **LEAP SDK** | `leap-ai-sdk` | `.bundle` | Android, iOS, macOS | `LeapChat`, `Telco Triage` [README.md:61-84]() |
| **WebGPU** | `@microsoft/onnxruntime-web` | ONNX | Chrome, Edge browsers | `audio-webgpu-demo`, `vl-webgpu-demo` [README.md:53-54]() |

Sources: [README.md:32-84]()

## Example Application Categories

Examples are organized by architectural complexity and deployment pattern [README.md:31-85]().

### Simple Examples: Single-Model Inference
- **LeapSloganExample**: LFM2.5-1.2B-Instruct via LEAP SDK [README.md:80]()
- **audio-transcription-cli**: LFM2.5-Audio-1.5B via `llama.cpp` (`ModelDownloader`, `LFM2AudioWrapper`) [README.md:38](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()
- **meeting-summarization**: Structured summary generation [README.md:38]()

### Advanced Examples: Agentic Workflows & Orchestration
- **flight-search-assistant**: Uses LFM2.5-1.2B-Thinking with tool calling [README.md:39]()
- **localcowork**: Dual-model orchestration with 24B MoE planner and 1.2B router [README.md:41]()

Sources: [README.md:37-42](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-81]()

## Fine-Tuning Pipeline

The `finetuning/` directory provides a comprehensive pipeline for model customization [README.md:86-110]().

**Key Fine-Tuning Features**:
- **TRL & Unsloth Integration**: Uses libraries like `trl` and `unsloth` for efficient training (e.g., `grpo_with_trl_ifstruct.ipynb`) [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]().
- **Flexible Configuration**: Supports dataset preparation, reward modeling, and PEFT adapters [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]().

Sources: [README.md:85-110](), [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]()

## Development Tooling

The repository includes automation for notebook management and training [README.md:86-110]().
- **Notebook Cleaner** (`finetuning/scripts/clean_notebook.py`): Strips execution outputs and metadata.
- **Pre-commit Hook** (`finetuning/hooks/pre-commit`): Automatically cleans notebook outputs before Git commits.

Sources: [README.md:85-110]()

---

