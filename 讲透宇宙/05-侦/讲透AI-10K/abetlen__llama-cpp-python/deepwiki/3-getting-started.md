<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 3 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)

</details>



This page provides a high-level introduction to getting started with `llama-cpp-python`, covering basic usage patterns, model loading strategies, and a tour of available examples. 

**Scope**: This is a parent page offering a broad overview. For concrete code snippets, see [Quick Start Examples](#3.1). For advanced configurations when fetching models, see [Model Loading](#3.2). For practical demonstrations, see [Example Scripts and Notebooks](#3.3).

---

## Core Architecture and Flow

The high-level Python API revolves around the `Llama` class defined in `llama_cpp/llama.py`, which manages model states, contexts, and sampling mechanisms under the hood.

Title: "Llama Class High-Level Architecture"
```mermaid
graph TB
    User["User Code"]
    Llama["LlamaClass<br/>(llama_cpp/llama.py)"]
    
    subgraph "Core Methods"
        Init["__init__()<br/>Load model"]
        Call["__call__()<br/>Simple completion"]
        Completion["create_completion()<br/>Text generation"]
        Chat["create_chat_completion()<br/>Conversation"]
    end
    
    subgraph "Internal Components"
        Model["LlamaModel<br/>Model weights"]
        Context["LlamaContext<br/>KV cache & context"]
        Sampler["LlamaSampler<br/>Token selection"]
    end
    
    User --> Llama
    Llama --> Init
    Llama --> Call
    Llama --> Completion
    Llama --> Chat
    
    Init --> Model
    Init --> Context
    Call --> Sampler
    Completion --> Sampler
```
Sources: [llama_cpp/llama.py:55-148](), [README.md:15-28]()

---

## User Tasks and Code Entities

To bridge high-level user workflows with concrete implementation details, common text generation and model loading tasks map directly onto specific class methods within the codebase.

Title: "Mapping User Tasks to Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskLoad["Load Model From HuggingFace"]
        TaskText["Generate Text Completion"]
        TaskChat["Run Multi-turn Chat"]
    end

    subgraph "CodeEntitySpace"
        LoadFunc["Llama.from_pretrained()<br/>llama_cpp/llama.py"]
        CallFunc["Llama.__call__()<br/>llama_cpp/llama.py"]
        ChatFunc["Llama.create_chat_completion()<br/>llama_cpp/llama.py"]
    end

    TaskLoad --> LoadFunc
    TaskText --> CallFunc
    TaskChat --> ChatFunc
```
Sources: [llama_cpp/llama.py:60-147](), [examples/colab/notebook.ipynb:63-71]()

---

## Quick Start Examples

To begin generating text or running interactive sessions, users instantiate the `Llama` class and invoke it either directly via `__call__()` or through `create_completion()` and `create_chat_completion()`. These methods handle prompt tokenization, token evaluation through the context, sampling, and detokenization [llama_cpp/llama.py:125-148]().

For simple usage patterns, standard prompts, streaming responses, and chat completions, see [Quick Start Examples](#3.1).

Sources: [llama_cpp/llama.py:125-148](), [README.md:15-28]()

---

## Model Loading

Models can be loaded from local GGUF files or fetched directly from the HuggingFace Hub using `Llama.from_pretrained()` [examples/colab/notebook.ipynb:63-71](). Configuration flags allow users to control hardware offloading via `n_gpu_layers`, context window lengths via `n_ctx`, memory mapping via `use_mmap`, and multimodal attachments [llama_cpp/llama.py:60-122]().

For comprehensive details on loading parameters, local file paths, HuggingFace integration, and environment settings, see [Model Loading](#3.2).

Sources: [llama_cpp/llama.py:60-122](), [examples/colab/notebook.ipynb:53-71]()

---

## Example Scripts and Notebooks

The repository provides a rich set of reference examples inside the `examples/` directory [examples/colab/notebook.ipynb:1-131](). These include Google Colab notebooks (such as multimodal chat demos), high-level API scripts, low-level API demos, integration templates for tools like LangChain and LlamaIndex, Gradio web UIs, and server configurations [README.md:20-28]().

For a guided tour of the examples directory and integration patterns, see [Example Scripts and Notebooks](#3.3).

Sources: [README.md:20-28](), [examples/colab/notebook.ipynb:1-131]()

---

