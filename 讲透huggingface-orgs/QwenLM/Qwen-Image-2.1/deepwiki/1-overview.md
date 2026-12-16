<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This document serves as the top-level technical overview for the Qwen-Image-2.1 repository (`https://github.com/QwenLM/Qwen-Image-2.1`). It introduces the core 7B single-stream Diffusion Transformer (DiT) model, details the repository layout, and provides navigation links to child pages covering architectural specifics, pipeline usage, and licensing terms.

Sources: [README.md:1-22]()

## Repository Structure and Layout

The codebase is organized to support text-to-image generation, complex multi-reference image editing, prompt rewriting preprocessing utilities, and standard documentation assets. 

| Path / Entity | Role / Description |
|---|---|
| `README.md` | Primary user-facing documentation, Day-0 ecosystem links, and quick-start code snippets [README.md:1-171]() |
| `assets/` | Repository images, logos, and visual documentation elements [README.md:1-10](), [assets/logo.png:1-2]() |
| `prompt_rewrite/` | Subsystem containing prompt parsing, system prompts, offline batch utilities (`run_vllm.py`), and transformers integration (`run_transformers.py`) |

Sources: [README.md:1-10](), [assets/logo.png:1-2]()

### Diagram: Repository Subsystem Overview

```mermaid
graph TD
    Root["Qwen-Image-2.1 Repo Root"] --> Readme["README.md"]
    Root --> Assets["assets/logo.png"]
    Root --> PromptRewrite["prompt_rewrite/"]
    
    Readme --> QuickStart["Quick Start & Diffusers Pipeline"]
    PromptRewrite --> T2I["Text-to-Image Profiles"]
    PromptRewrite --> Edit["Image Editing Profiles"]
    
    sub5["Natural Language Space"]
    sub5 --> PromptRewrite
    
    sub6["Code Entity Space"]
    sub6 --> Readme
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Root,Readme,Assets,PromptRewrite default;
```
Sources: [README.md:1-35]()

### Diagram: Concept to Pipeline Execution Map

```mermaid
graph TD
    NLSpace["Natural Language Prompt Space"] -->|User Query| CodeSpace["QwenImage21Pipeline"]
    CodeSpace -->|Parameters| DiTModel["32 Single-Stream DiT Layers"]
    DiTModel -->|Latents| VAE["Image Output"]
    
    sub7["Natural Language Space"]
    sub7 --> NLSpace
    
    sub8["Code Entity Space"]
    sub8 --> CodeSpace
    sub8 --> DiTModel
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NLSpace,CodeSpace,DiTModel,VAE default;
```
Sources: [README.md:14-15](), [README.md:52-65]()

## Architectural Core and Capabilities

Qwen-Image-2.1 features a compact and efficient 7B parameter visual generation component built on top of 32 Single-Stream DiT layers [README.md:12-15](). It unifies text-to-image generation and image editing while introducing native transparency (RGBA) support and multi-reference composition using up to 10 reference images [README.md:16-21](). 

For deep technical details regarding mixed-granularity attention, block-causal attention, flow matching, and prefix KV cache reuse, see [Model Architecture & Capabilities](#1.1).

Sources: [README.md:12-22]()

## Diffusers Pipeline and Integration

Day-0 support is natively provided via the Hugging Face `diffusers` library through the `QwenImage21Pipeline` class [README.md:30](). Users can initialize the model, execute text-to-image generation at native 2K resolutions, handle single or multi-image editing tasks, and manage RGBA transparency channels seamlessly [README.md:50-161]().

For installation prerequisites, complete code walkthroughs, and usage examples, see [Getting Started with the Diffusers Pipeline](#1.2).

Sources: [README.md:30](), [README.md:50-161]()

## License and Usage Scope

The model weights and source materials are provided under specific usage terms governing open-source research and deployment constraints within the Qwen ecosystem. 

For full details regarding non-commercial scope, redistribution requirements, and attribution rules, see [License and Usage Terms](#1.3).

Sources: [README.md:1-10]()

---

