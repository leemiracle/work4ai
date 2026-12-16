<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/server_arch.png](assets/server_arch.png)
- [docs/langchain_integration.md](docs/langchain_integration.md)
- [docs/server_arch.md](docs/server_arch.md)
- [fastchat/__init__.py](fastchat/__init__.py)
- [fastchat/utils.py](fastchat/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



FastChat is an open platform for training, serving, and evaluating large language model (LLM) based chatbots. This document provides a high-level introduction to the repository's architecture and core features. FastChat powers the [Chatbot Arena](https://lmarena.ai), serving millions of requests and maintaining a crowdsourced LLM leaderboard based on human preference votes [README.md:1-11]().

## High-Level System Architecture

FastChat is organized into four primary systems that bridge the gap from raw model weights to user-facing applications:

```mermaid
graph TD
    subgraph "Core Systems"
        FastChat["FastChat [fastchat/]"] --> ModelSystem["Model System"]
        FastChat --> ServingSystem["Serving System"]
        FastChat --> EvaluationSystem["Evaluation System"]
        FastChat --> TrainingSystem["Training System"]
    end

    subgraph "Model Components"
        ModelSystem --> ModelAdapter["BaseModelAdapter [fastchat.model.model_adapter]"]
        ModelSystem --> ConvTemplates["Conversation [fastchat.conversation]"]
    end
    
    subgraph "Serving Infrastructure"
        ServingSystem --> Controller["Controller [fastchat.serve.controller]"]
        ServingSystem --> ModelWorkers["ModelWorker [fastchat.serve.model_worker]"]
        ServingSystem --> WebUI["gradio_web_server [fastchat.serve.gradio_web_server]"]
    end

    subgraph "Evaluation & Training"
        EvaluationSystem --> LLMJudge["llm_judge [fastchat.llm_judge]"]
        TrainingSystem --> SFT["train.py [fastchat.train.train]"]
    end
```
Sources: [README.md:8-10](), [pyproject.toml:21-26](), [fastchat/serve/controller.py:1-20](), [fastchat/conversation.py:1-30]()

### Key Systems
- **Model System**: Manages model-specific logic, including weight loading via `load_model` and chat formatting through the `Conversation` dataclass.
- **Serving System**: A distributed three-tier architecture (Coordination, Worker, Presentation) that handles model inference and user requests.
- **Evaluation System**: Includes the `llm_judge` for automated benchmarking (MT-bench) and the Chatbot Arena for human-in-the-loop evaluation.
- **Training System**: Provides scripts for supervised fine-tuning (SFT) and Parameter-Efficient Fine-Tuning (LoRA).

For detailed architecture diagrams and tier descriptions, see [Architecture](#1.1).

## Distributed Serving Architecture

FastChat utilizes a controller-worker pattern to enable scalable model serving across heterogeneous hardware.

```mermaid
graph LR
    User["User / API Client"] <--> WebServer["gradio_web_server.py"]
    User <--> OpenAIServer["openai_api_server.py"]
    
    subgraph "Coordination Tier"
        WebServer <--> Controller["Controller.py"]
        OpenAIServer <--> Controller
    end
    
    subgraph "Worker Tier"
        Controller <--> Worker1["ModelWorker (Vicuna)"]
        Controller <--> Worker2["VLLMWorker (Llama-2)"]
        Controller <--> Worker3["SGLangWorker"]
    end

    subgraph "Model Adaptation"
        Worker1 --> Adapter["get_model_adapter()"]
        Adapter --> Conv["get_conv_template()"]
    end
```
Sources: [README.md:150-180](), [docs/server_arch.md:1-3](), [fastchat/serve/model_worker.py:1-50]()

This architecture supports:
- **Scalability**: Multiple `ModelWorker` instances can register with a single `Controller` [fastchat/serve/controller.py:140-160]().
- **Interoperability**: An OpenAI-compatible RESTful API server allows FastChat to serve as a drop-in replacement for proprietary backends [docs/langchain_integration.md:4-29]().
- **Efficiency**: Integration with optimized engines like `vLLM` and `SGLang` for high-throughput inference.

## Core Components Overview

### Model Adaptation and Conversation
The system uses a registry of `BaseModelAdapter` classes to handle the nuances of different LLMs (e.g., Llama, Falcon, ChatGLM). It ensures that the correct `Conversation` template is applied so that prompts are formatted exactly as the model was trained [fastchat/conversation.py:1-50]().

### Evaluation and Leaderboard
FastChat includes the `llm_judge` suite to compute MT-bench scores using an "LLM-as-a-judge" approach [README.md:22-24](). It also manages the data pipeline for the Chatbot Arena leaderboard, which uses Elo ratings to rank models based on 1.5M+ human comparisons [README.md:5-6]().

### Training Pipeline
The repository provides robust training scripts, including `train_mem.py` for memory-efficient FSDP training and `train_lora.py` for PEFT [pyproject.toml:24-25](). These scripts were used to train the original Vicuna models [README.md:25]().

## Getting Started

FastChat offers multiple installation paths depending on the desired use case (serving, training, or evaluation).

```bash
# Basic installation for model serving
pip install "fschat[model_worker,webui]"
```
Sources: [README.md:41-47](), [pyproject.toml:21-26]()

- For installation details and optional dependency groups, see [Installation & Setup](#1.2).
- To launch your first model or web server, see [Quick Start](#1.3).

---

