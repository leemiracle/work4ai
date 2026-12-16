# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Llama Cookbook repository, which serves as the official guide for building applications with Meta's Llama family of models. The repository contains examples, tutorials, and utilities for inference, fine-tuning, and end-to-end use cases for both text and multi-modal Llama models.

For specific details on fine-tuning capabilities, see [Fine-tuning](#2). For information about inference options, refer to [Inference](#3). To explore complete applications, visit [End-to-End Use Cases](#4).

## Purpose and Scope

The Llama Cookbook (formerly llama-recipes) serves as a central resource for developers working with Llama models. It provides practical guidance and code examples that span the entire development lifecycle from basic model inference to sophisticated multi-modal applications and custom fine-tuning approaches.

Key objectives of this repository include:

- Demonstrating best practices for local and distributed inference
- Providing optimized fine-tuning approaches for various hardware configurations
- Showcasing end-to-end applications across diverse domains
- Supporting integration with third-party services and frameworks
- Enabling multi-modal capabilities through vision models

Sources: [README.md:1-8]()

## Repository Organization

The Llama Cookbook is organized into four main sections:

```mermaid
graph TD
    A["Llama Cookbook Repository"] --> B["getting-started/"]
    A --> C["end-to-end-use-cases/"]
    A --> D["3p-integrations/"]
    A --> E["src/"]
    
    B --> B1["inference/"]
    B --> B2["finetuning/"]
    B --> B3["responsible_ai/"]
    B --> B4["build_with_llama_4.ipynb"]
    
    C --> C1["email_agent/"]
    C --> C2["NotebookLlama/"]
    C --> C3["coding/"]
    C --> C4["multimodal/"]
    
    D --> D1["vllm/"]
    D --> D2["langchain/"]
    D --> D3["together.ai/"]
    
    E --> E1["llama_recipes/"]
    E --> E2["docs/"]
    
    style A stroke-width:2px
```

**Repository Structure Diagram**

Each section serves a specific purpose:

- **getting-started**: Core tutorials and examples for inference, fine-tuning, and RAG (Retrieval-Augmented Generation)
- **end-to-end-use-cases**: Complete application examples spanning various domains
- **3p-integrations**: Integration examples with third-party providers and frameworks
- **src**: Source code for the original llama-recipes library and documentation

Sources: [README.md:24-29]()

## Core Capabilities

The Llama Cookbook addresses three primary capabilities across the Llama model ecosystem:

### 1. Inference

The repository demonstrates various approaches to perform inference with Llama models:
- Local inference with different hardware requirements
- Multi-modal inference with Llama 3.2 Vision
- Safety guardrails with Llama Guard
- Deployment options through vLLM, TGI, and other services

### 2. Fine-tuning

Fine-tuning examples cover:
- Single-GPU fine-tuning with PEFT methods
- Multi-GPU distributed training using FSDP
- Dataset preparation and evaluation techniques
- Quantization strategies for efficient deployment

### 3. End-to-End Applications

Complete examples demonstrate real-world applications:
- Email agent
- NotebookLlama for code assistance
- Text-to-SQL generation
- Multi-modal RAG systems
- GitHub issue triage automation

Sources: [README.md:5-20]()

## System Architecture

The following diagram illustrates the high-level architecture of the components and how they interact within the Llama Cookbook ecosystem:

```mermaid
graph TD
    subgraph "Model Ecosystem"
        A["LlamaModels"] --> A1["Text Models"]
        A --> A2["Vision Models"]
        A --> A3["Safety Models"]
        
        A1 --> A11["Llama 3"]
        A1 --> A12["Llama 3.1"]
        A1 --> A13["Llama 4 Scout"]
        
        A2 --> A21["Llama 3.2 Vision"]
        
        A3 --> A31["Llama Guard"]
    end
    
    subgraph "Core Operations"
        B["Inference"] 
        C["Fine-tuning"]
        D["RAG"]
        
        B1["LocalInference"]
        B2["DistributedInference"]
        
        C1["SingleGPUTraining"]
        C2["FSDPTraining"]
        C3["PEFTMethods"]
        
        B --> B1
        B --> B2
        
        C --> C1
        C --> C2
        C --> C3
    end
    
    subgraph "Applications"
        E["EmailAgent"]
        F["TextToSQL"]
        G["NotebookLlama"]
        H["MultiModalRAG"]
        I["GithubTriage"]
    end
    
    A --"Model Access"--> B
    A --"Training"--> C
    B --"Powers"--> E
    B --"Powers"--> F
    B --"Powers"--> G
    B --"Powers"--> H
    B --"Powers"--> I
    C --"Enhances"--> B
    D --"Augments"--> B
```

**System Architecture Diagram**

The diagram shows how the Llama model ecosystem connects to core operations (inference, fine-tuning, and RAG), which in turn power various example applications. This represents the primary workflow supported by the repository: starting with models, applying operations, and building applications.

Sources: [README.md:5-20](), [README.md:37-38]()

## Model Family Support

The Llama Cookbook supports the entire family of Llama models, with specific features and examples for each variant:

| Model | Key Features | Example Locations |
|-------|--------------|-------------------|
| Llama 3 | Text generation, chat | getting-started/inference/ |
| Llama 3.1 | Enhanced text capabilities | getting-started/inference/ |
| Llama 4 Scout | Mixture of Experts (MoE) architecture | getting-started/build_with_llama_4.ipynb |
| Llama 3.2 Vision | Multi-modal capabilities | getting-started/inference/local_inference/ |
| Llama Guard | Safety evaluations | getting-started/responsible_ai/llama_guard/ |

The repository includes guidance for implementation details like prompt templates, which follow consistent patterns with special additions for multi-modal inputs (e.g., the `<|image|>` token for Llama 3.2 Vision).

Sources: [README.md:10-13](), [README.md:37-38](), [README.md:55-62]()

## Integration with Development Workflow

The following diagram illustrates how the Llama Cookbook integrates with a typical ML development workflow:

```mermaid
graph LR
    A["Developer"] --> B["Cookbook Setup"]
    B --> C["Model Selection"]
    
    C --> D["Inference Path"]
    C --> E["Fine-tuning Path"]
    C --> F["End-to-End Path"]
    
    D --> D1["LocalInference"]
    D --> D2["3P Integration"]
    
    E --> E1["Dataset Preparation"]
    E1 --> E2["Training Configuration"]
    E2 --> E3["Fine-tuning Execution"]
    E3 --> E4["Model Evaluation"]
    
    F --> F1["RAG Implementation"]
    F --> F2["Agent Building"]
    F --> F3["Application Deployment"]
    
    D --"Serves"--> G["Production Model"]
    E4 --"Creates"--> G
    F3 --"Builds"--> H["Complete Application"]
```

**Development Workflow Diagram**

This diagram shows the typical usage patterns for developers engaging with the Llama Cookbook, from initial setup through to production deployment of models or complete applications.

Sources: [README.md:9-20]()

## Recent Changes and Updates

The Llama Cookbook is actively maintained and has undergone recent changes:

- Renamed from llama-recipes to llama-cookbook
- Repository refactoring (with archive-main branch preserving the previous structure)
- Addition of Llama 4 Scout examples
- Expansion of multi-modal capabilities with Llama 3.2 Vision examples

The repository continues to evolve with the latest techniques and model releases from Meta's Llama family.

Sources: [README.md:22](), [README.md:34-35](), [README.md:43-44]()

## Next Steps

To start working with the Llama Cookbook:

1. Explore the [Getting Started](#1.2) guide for basic setup instructions
2. Learn about the [Repository Structure](#1.1) for easier navigation
3. Choose a specific capability to focus on:
   - [Fine-tuning](#2) for model customization
   - [Inference](#3) for deploying models
   - [End-to-End Use Cases](#4) for complete applications
   - [PEFT Methods and Optimization](#6) for advanced fine-tuning techniques

Sources: [README.md:9-20]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [README.md](README.md)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)

</details>



This document provides a detailed overview of the Llama Cookbook repository organization and file structure. It serves as a guide to help developers navigate the codebase and understand where to find specific functionality. For information about setting up and using the repository, see [Getting Started](#1.2).

## Top-Level Organization

The Llama Cookbook repository is organized into four main directories, each serving a specific purpose in the ecosystem of building with Llama models.

```mermaid
graph TD
    A["Llama Cookbook Repository"] --> B["getting-started/"]
    A --> C["end-to-end-use-cases/"]
    A --> D["3p-integrations/"]
    A --> E["src/"]
    
    B --> F["inference/"]
    B --> G["finetuning/"]
    B --> H["responsible_ai/"]
    B --> I["rag_examples/"]
    
    F --> F1["local_inference/"]
    F --> F2["deployment/"]
    
    G --> G1["single_gpu/"]
    G --> G2["multi_gpu/"]
    G --> G3["datasets/"]
    
    H --> H1["llama_guard/"]
    
    C --> C1["email_agent/"]
    C --> C2["NotebookLlama/"]
    C --> C3["coding/"]
    C --> C4["multimodal_rag/"]
    C --> C5["raft_chatbot/"]
    C --> C6["github_triage/"]
    
    C3 --> C31["text2sql/"]
    
    D --> D1["vllm/"]
    D --> D2["langchain/"]
    D --> D3["together_ai/"]
    D --> D4["tgi/"]
    
    E --> E1["llama_recipes/"]
    E --> E2["docs/"]
```

Sources: [README.md:24-29]()

## Main Directory Descriptions

### 1. Getting Started Directory

The `getting-started/` directory contains introductory materials and reference examples for the core capabilities of Llama models:

| Subdirectory | Purpose |
|--------------|---------|
| `inference/` | Examples for text and multi-modal inference with various deployment options |
| `finetuning/` | Materials for single-GPU and multi-GPU fine-tuning with PEFT methods |
| `responsible_ai/` | Safety implementations including Llama Guard integration |
| `rag_examples/` | Examples of Retrieval-Augmented Generation implementations |

This directory also includes specific model tutorials such as `build_with_llama_4.ipynb` for the latest Llama models.

Sources: [README.md:5-7](), [README.md:9-14]()

### 2. End-to-End Use Cases Directory

The `end-to-end-use-cases/` directory contains complete applications that demonstrate how to integrate different capabilities of Llama models into functional systems:

| Subdirectory | Purpose |
|--------------|---------|
| `email_agent/` | Email processing and response generation application |
| `NotebookLlama/` | Interactive Jupyter notebook assistant |
| `coding/text2sql/` | Conversion of natural language to SQL queries |
| `multimodal_rag/` | RAG systems with multi-modal capabilities |
| `raft_chatbot/` | RAFT architecture implementation for conversational AI |
| `github_triage/` | Repository management and issue triage tools |

Sources: [README.md:16-19]()

### 3. Third-Party Integrations Directory

The `3p-integrations/` directory contains examples and utilities for integrating Llama models with external services and libraries:

| Subdirectory | Purpose |
|--------------|---------|
| `vllm/` | Integration with the vLLM high-performance inference engine |
| `langchain/` | Examples using the LangChain framework with Llama models |
| `together_ai/` | Integration with Together AI's Llama hosting services |
| `tgi/` | Examples using the Text Generation Inference server |

Sources: [README.md:26]()

### 4. Source Code Directory

The `src/` directory contains the core library code and documentation:

| Subdirectory | Purpose |
|--------------|---------|
| `llama_recipes/` | Core utilities for model training, fine-tuning, and dataset handling |
| `docs/` | Technical documentation and FAQs, particularly for fine-tuning |

Sources: [README.md:29](), [README.md:40-41]()

## Code Organization Patterns

### Multi-Modal Inference System

The multi-modal inference component demonstrates how code is typically organized within the repository:

```mermaid
graph TD
    A["multi_modal_infer.py"] --> B["load_model_and_processor()"]
    A --> C["process_image()"]
    A --> D["generate_text_from_image()"]
    A --> E["gradio_interface()"]
    A --> F["main()"]
    
    B --> G["MllamaForConditionalGeneration"]
    B --> H["MllamaProcessor"]
    
    D --> I["processor.apply_chat_template()"]
    D --> J["model.generate()"]
    
    E --> K["gr.Blocks()"]
    E --> L["load_or_reload_model()"]
    E --> M["describe_image()"]
```

This diagram shows the organization of the multi-modal inference script, which provides both a programmatic API and a Gradio-based UI for interacting with Llama vision models.

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:39-62](), [getting-started/inference/local_inference/multi_modal_infer.py:74-94](), [getting-started/inference/local_inference/multi_modal_infer.py:97-206]()

### Dataset Handling System

The dataset handling system for fine-tuning follows a consistent pattern:

```mermaid
graph TD
    A["ocrvqa_dataset.py"] --> B["get_custom_dataset()"]
    A --> C["OCRVQADataCollator class"]
    A --> D["tokenize_dialogs()"]
    
    B --> B1["load_dataset()"]
    B --> B2["train_test_split()"]
    
    C --> C1["__init__()"]
    C --> C2["__call__()"]
    
    D --> D1["processor.apply_chat_template()"]
    D --> D2["check_header()"]
    D --> D3["replace_target()"]
```

This diagram illustrates the organization of dataset preparation code, with clear separation of dataset loading, data collation, and tokenization functions.

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py:13-25](), [getting-started/finetuning/datasets/ocrvqa_dataset.py:27-63](), [getting-started/finetuning/datasets/ocrvqa_dataset.py:66-75](), [getting-started/finetuning/datasets/ocrvqa_dataset.py:78-135]()

## Integration Between Components

The repository is designed with a modular architecture that enables integration between different components:

```mermaid
graph TD
    A["Application Layer\n(end-to-end-use-cases/)"] --> B["Capability Layer\n(getting-started/)"]
    B --> C["Core Library\n(src/)"]
    D["External Integrations\n(3p-integrations/)"] --> B
    D --> A
    
    subgraph "Applications"
        A1["email_agent"]
        A2["multimodal_rag"]
        A3["text2sql"]
    end
    
    subgraph "Capabilities"
        B1["inference"]
        B2["finetuning"]
        B3["rag_examples"]
    end
    
    subgraph "Core Components"
        C1["fsdp_utils"]
        C2["dataset_utils"]
        C3["training_utils"]
    end
    
    subgraph "External Services"
        D1["vllm"]
        D2["langchain"]
        D3["together_ai"]
    end
    
    A1 --> B1
    A2 --> B1
    A2 --> B3
    A3 --> B1
    A3 --> B2
    
    B1 --> C3
    B2 --> C1
    B2 --> C2
    B3 --> C2
    
    D1 --> B1
    D2 --> B3
    D3 --> B1
```

This diagram shows how the different layers of the repository interact, with end-to-end applications building on top of core capabilities, which in turn utilize library components. External integrations enhance both capabilities and applications.

Sources: [README.md:5-7](), [README.md:16-19](), [README.md:24-29]()

## Key Design Patterns

Throughout the Llama Cookbook, several common design patterns are employed:

### 1. Modular Component Design

Components are designed to be modular and reusable. For example, in the multi-modal inference implementation:

- **Model Loading**: Isolated in the `load_model_and_processor` function
- **Input Processing**: Handled by the `process_image` function
- **Inference Logic**: Encapsulated in the `generate_text_from_image` function
- **UI Layer**: Separated in the `gradio_interface` function

This pattern ensures that components can be reused across different applications and facilitates maintenance and testing.

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:39-62](), [getting-started/inference/local_inference/multi_modal_infer.py:65-71](), [getting-started/inference/local_inference/multi_modal_infer.py:74-94]()

### 2. Data Processing Pipeline

The dataset processing follows a clear pipeline pattern:

1. **Dataset Loading**: Functions like `get_custom_dataset` handle loading raw data
2. **Data Collation**: Classes like `OCRVQADataCollator` prepare batches for training
3. **Tokenization**: Functions like `tokenize_dialogs` convert raw text to model input format

This separation allows for flexible handling of different dataset types and formats.

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py:66-75](), [getting-started/finetuning/datasets/ocrvqa_dataset.py:78-135]()

## File Naming Conventions

The repository follows consistent file naming conventions:

| Pattern | Description | Examples |
|---------|-------------|----------|
| `*_dataset.py` | Dataset preparation and loading | `ocrvqa_dataset.py` |
| `*_infer.py` | Inference scripts | `multi_modal_infer.py` |
| `README.md` | Directory documentation | Present in most directories |
| `*.ipynb` | Jupyter notebook examples | `build_with_llama_4.ipynb` |

These conventions make it easier to understand the purpose of files at a glance.

## Summary

The Llama Cookbook repository is organized in a hierarchical structure that supports working with Llama models from basic inference to complex end-to-end applications. The modular design enables developers to:

1. Begin with basic examples in the `getting-started` directory
2. Explore complete applications in the `end-to-end-use-cases` directory
3. Integrate with external services using examples in `3p-integrations`
4. Utilize core utilities from the `src` directory for custom implementations

This structure provides a logical progression from basic concepts to advanced applications, making it accessible to developers at different experience levels.

Sources: [README.md:1-7](), [README.md:24-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [README.md](README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)

</details>



This page provides a complete guide for setting up and using the Llama Cookbook, which helps you work with Meta's Llama models for inference, fine-tuning, and building end-to-end applications. For information about specific model variants, see [Working with Specific Models](#5).

## Repository Organization

The Llama Cookbook repository is organized into four main sections that support different aspects of working with Llama models:

```mermaid
graph TD
    A["Llama Cookbook Repository"] --> B["Getting Started"]
    A --> C["End-to-End Use Cases"]
    A --> D["3P Integrations"]
    A --> E["src Library"]
    
    B --> F["Inference"]
    B --> G["Fine-tuning"]
    B --> H["RAG Examples"]
    B --> I["Build with Llama 4"]
    
    F --> F1["Local Inference"]
    F --> F2["Multi-modal Inference"]
    F --> F3["Llama Guard Safety"]
    
    G --> G1["Single-GPU Setup"]
    G --> G2["Multi-GPU Setup"]
    G --> G3["PEFT Methods"]
    
    C --> C1["Email Agent"]
    C --> C2["NotebookLlama"]
    C --> C3["Text to SQL"]
    C --> C4["Multi-Modal RAG"]
    C --> C5["RAFT Chatbot"]
    C --> C6["GitHub Triage"]
    
    D --> D1["vLLM Integration"]
    D --> D2["LangChain Integration"]
    D --> D3["Together AI"]
    D --> D4["TGI"]
```

Sources: [README.md:24-29](). [getting-started/README.md:1-9]()

## Installation and Setup

### Prerequisites

1. Python 3.8 or higher
2. Access to Llama model weights (requires acceptance of the model license)
3. GPU with sufficient VRAM for your chosen model size (or access to cloud resources)

### Installation

To get started with the Llama Cookbook, clone the repository and install the required dependencies:

```bash
git clone https://github.com/meta-llama/llama-cookbook
cd llama-cookbook
pip install -e .
```

For Hugging Face integration, log in to access the models:

```bash
huggingface-cli login
```

Sources: [getting-started/inference/local_inference/README.md:1-4]()

## Model Families and Capabilities

The Llama Cookbook supports various Llama model families with different capabilities:

| Model Family | Sizes | Special Capabilities |
|--------------|-------|----------------------|
| Llama 3      | 8B, 70B | Text generation, instruction following |
| Llama 3.1    | 8B, 70B, 405B | Enhanced reasoning, longer context |
| Llama 3.2 Vision | 11B | Multi-modal (text + image) |
| Llama 4 Scout | 8B, 70B | MoE architecture with higher performance |
| Llama Guard 2 | - | Safety classifications |

Sources: [README.md:1-20]()

## Inference

Inference is the process of using pre-trained Llama models to generate text or process multi-modal inputs. The following diagram shows the inference workflow and components in the Llama Cookbook:

```mermaid
graph TD
    A["User Input"] --> B["inference.py/multi_modal_infer.py"]
    B --> C["Tokenizer.encode()"]
    C --> D["model.generate()"]
    D --> E["Tokenizer.decode()"]
    
    subgraph "Inference Options"
        F["local_inference/inference.py"]
        G["local_inference/multi_modal_infer.py"]
        H["local_inference/chat_completion/chat_completion.py"]
        I["3p-integrations/vllm/server.py"]
    end
    
    subgraph "Model Configuration"
        J["use_fast_kernels (Flash Attention)"]
        K["quantization (8bit/4bit)"]
        L["peft_model (for fine-tuned models)"]
    end
    
    D --- F
    D --- G
    D --- H
    D --- I
    F --- J
    F --- K
    F --- L
```

Sources: [getting-started/inference/local_inference/README.md:1-132]()

### Local Text Inference

For quick local inference with text-only models:

```bash
# Basic inference
python getting-started/inference/local_inference/inference.py --model_name "meta-llama/Llama-3-8B-Instruct" --prompt_file my_prompt.txt

# Inference with a fine-tuned PEFT model
python getting-started/inference/local_inference/inference.py --model_name "meta-llama/Llama-3-8B-Instruct" --peft_model "./my_finetuned_model" --prompt_file my_prompt.txt

# Chat completion with safety features
python getting-started/inference/local_inference/chat_completion/chat_completion.py --model_name "meta-llama/Llama-3-8B-Instruct" --prompt_file chat_completion/chats.json --use_auditnlg
```

Sources: [getting-started/inference/local_inference/README.md:44-66](), [getting-started/inference/local_inference/README.md:87-104]()

### Multi-modal Inference

For vision-language models like Llama 3.2 Vision:

```bash
# Basic multi-modal inference
python getting-started/inference/local_inference/multi_modal_infer.py \
    --image_path "path/to/image.jpg" \
    --prompt_text "Describe this image" \
    --model_name "meta-llama/Llama-3.2-11B-Vision-Instruct"

# Interactive UI mode
python getting-started/inference/local_inference/multi_modal_infer.py \
    --model_name "meta-llama/Llama-3.2-11B-Vision-Instruct" \
    --gradio_ui
```

Sources: [getting-started/inference/local_inference/README.md:6-40]()

### Optimized Inference

For higher throughput and efficient serving, the Cookbook integrates with popular serving frameworks:

```bash
# vLLM server (higher throughput)
python -m vllm.entrypoints.openai.api_server --model meta-llama/Llama-3-8B-Instruct --port 8000

# For large models like 405B
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Meta-Llama-3.1-405B-FP8 --tensor-parallel-size 8 --port 8000
```

Sources: [getting-started/inference/local_inference/README.md:130-133](), [end-to-end-use-cases/benchmarks/inference/on_prem/README.md:1-41]()

## Fine-tuning

Fine-tuning allows you to adapt Llama models to specific tasks or domains. The Cookbook supports various fine-tuning approaches:

```mermaid
graph TD
    A["Dataset"] --> B["llama_cookbook.finetuning"]
    B --> C["TrainingArguments"]
    C --> D["Trainer"]
    D --> E["SavedModel"]
    
    subgraph "finetuning.py Components"
        F["configs/training.py"]
        G["configs/peft.py"]
        G1["configs/fsdp.py"]
        H["datasets/__init__.py"]
    end
    
    subgraph "Fine-tuning Methods"
        I["SingleGPU_PEFT (LoRA)"]
        J["MultiGPU_FSDP"]
        K["Quantization (8bit/4bit)"]
    end
    
    subgraph "Dataset Options"
        L["grammar_dataset"]
        M["alpaca_dataset"]
        N["samsum_dataset"]
        O["custom_dataset.get_custom_dataset()"]
    end
    
    B --- F
    B --- G
    B --- G1
    B --- H
    D --- I
    D --- J
    D --- K
    A --- L
    A --- M
    A --- N
    A --- O
```

Sources: [getting-started/finetuning/README.md:1-116](), [getting-started/finetuning/datasets/README.md:1-62]()

### Single-GPU Fine-tuning

For resource-constrained environments, use Parameter-Efficient Fine-Tuning (PEFT) methods like LoRA:

```bash
# Basic LoRA fine-tuning with 8-bit quantization
python -m llama_cookbook.finetuning \
    --use_peft \
    --peft_method lora \
    --quantization 8bit \
    --model_name "meta-llama/Llama-3-8B" \
    --output_dir ./my_finetuned_model

# QLoRA (4-bit quantization)
python -m llama_cookbook.finetuning \
    --use_peft \
    --peft_method lora \
    --quantization 4bit \
    --quantization_config.quant_type nf4 \
    --model_name "meta-llama/Llama-3-8B" \
    --output_dir ./my_finetuned_model
```

Sources: [getting-started/finetuning/singlegpu_finetuning.md:1-71]()

### Multi-GPU Fine-tuning

For larger models or faster training, use Fully Sharded Data Parallel (FSDP):

```bash
# FSDP with LoRA
torchrun --nnodes 1 --nproc_per_node 4 \
    finetuning.py \
    --enable_fsdp \
    --model_name "meta-llama/Llama-3-8B" \
    --use_peft \
    --peft_method lora \
    --output_dir ./my_finetuned_model

# FSDP with QLoRA for very large models (405B)
export FSDP_CPU_RAM_EFFICIENT_LOADING=1
export ACCELERATE_USE_FSDP=1 
torchrun --nnodes 4 --nproc_per_node 8 \
    finetuning.py \
    --enable_fsdp \
    --use_peft \
    --peft_method lora \
    --quantization 4bit \
    --quantization_config.quant_type nf4 \
    --mixed_precision False \
    --low_cpu_fsdp
```

Sources: [getting-started/finetuning/multigpu_finetuning.md:1-147]()

### Datasets Configuration

The Cookbook supports several built-in datasets and custom datasets:

| Dataset | Description | Use Case |
|---------|-------------|----------|
| `grammar_dataset` | 150K pairs of English sentences and corrections | Grammar checking |
| `alpaca_dataset` | 52K instruction-response pairs | Instruction-following |
| `samsum_dataset` | ~16K messenger-like conversations with summaries | Summarization |
| `custom_dataset` | User-provided dataset via custom Python script | Any task |

To use a custom dataset, create a Python file with a `get_custom_dataset` function:

```bash
python -m llama_cookbook.finetuning \
    --dataset "custom_dataset" \
    --custom_dataset.file "my_dataset.py" \
    --other_parameters
```

Sources: [getting-started/finetuning/datasets/README.md:1-62]()

### Converting Checkpoints for Inference

After fine-tuning with FSDP, convert checkpoints to HuggingFace format for inference:

```bash
python -m llama_cookbook.inference.checkpoint_converter_fsdp_hf \
    --fsdp_checkpoint_path "./model_checkpoints/fine-tuned" \
    --consolidated_model_path "./hf_model" \
    --HF_model_path_or_name "meta-llama/Llama-3-8B"
```

Sources: [getting-started/inference/local_inference/README.md:105-129]()

## RAG (Retrieval-Augmented Generation)

RAG enhances Llama models with external knowledge sources. The following diagram illustrates the RAG workflow in Llama Cookbook:

```mermaid
graph TD
    A["User Query"] --> B["Embedding Model"]
    B --> C["Vector Database Retrieval"]
    C --> D["PromptTemplate.format()"]
    D --> E["llama_cookbook.finetuning (RAFT)"]
    E --> F["Augmented Response"]
    
    subgraph "RAG Components"
        G["LlamaIndex/LangChain"]
        H["ChromaDB/FAISS"]
        I["Multi-modal Embeddings"]
        J["RAFT_Chatbot"]
    end
    
    C --- G
    C --- H
    B --- I
    E --- J
    
    subgraph "RAFT Implementation"
        K["raft.py"]
        L["raft_eval.py"]
        M["question_prompt_template"]
    end
    
    J --- K
    J --- L
    K --- M
```

Sources: [end-to-end-use-cases/RAFT-Chatbot/README.md:1-243](), [3p-integrations/llamaindex/dlai_agentic_rag/README.md:1-12]()

### Basic RAG Implementation

The Cookbook provides examples for building RAG applications with Llama models:

1. **Simple Text RAG**: Using vector stores to retrieve relevant documents
2. **Multi-modal RAG**: Retrieving image and text content based on queries
3. **RAFT Chatbot**: An advanced chatbot using Retrieval Augmented Fine-Tuning

```bash
# Run a RAFT model evaluation
python end-to-end-use-cases/RAFT-Chatbot/raft_eval.py -m "raft-8b" -u "http://localhost:8000/v1" -j "http://localhost:8001/v1" -r 5
```

Sources: [end-to-end-use-cases/RAFT-Chatbot/README.md:155-166]()

## Building Applications

The Cookbook includes several end-to-end applications that demonstrate how to integrate Llama models into various use cases:

### Chatbot Applications

```bash
# Run a RAFT-trained Llama chatbot
python recipes/inference/local_inference/inference.py --model_name raft-8b

# Build a WhatsApp chatbot
python end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/llama_chatbot.py

# Build a Messenger chatbot
python end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/llama_messenger.py
```

Sources: [end-to-end-use-cases/RAFT-Chatbot/README.md:232-241](), [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md:1-163](), [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md:1-193]()

### Benchmarking Models

The Cookbook provides tools for benchmarking Llama models:

```bash
# Benchmark vLLM inference
python end-to-end-use-cases/benchmarks/inference/on_prem/chat_vllm_benchmark.py

# Calculate evaluation metrics
python end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/prepare_meta_eval.py --config_path ./eval_config.yaml
```

Sources: [end-to-end-use-cases/benchmarks/inference/on_prem/README.md:1-41](), [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md:1-202]()

### Extending to New Languages

For multilingual applications, the Cookbook provides guidance on extending Llama models to new languages:

```bash
# Prepare data for tokenizer training
python end-to-end-use-cases/multilingual/prepare_data.py --split=validation --lang=hi --docs_to_sample=10000 --save_path=./data

# Train a language-specific tokenizer
python end-to-end-use-cases/multilingual/train_tokenizer.py --data_file=./data/hi.txt --save_path=./hi_tokenizer --vocab_size=16000

# Extend the Llama tokenizer
python end-to-end-use-cases/multilingual/extend_tokenizer.py --new_tokenizer_path=./hi_tokenizer --extended_tokenizer_save_path=./extended_tokenizer
```

Sources: [end-to-end-use-cases/multilingual/README.md:1-157]()

## Next Steps

Once you're comfortable with the basics, explore these advanced topics:

1. **Multi-modal Models**: Working with Llama 3.2 Vision for image processing (see [Multimodal Inference](#3.2))
2. **Parameter-Efficient Fine-Tuning**: Exploring advanced PEFT methods (see [PEFT Methods](#6))
3. **Agentic Systems**: Building agents with tool-calling capabilities
4. **Safety and Responsible AI**: Working with Llama Guard for content safety

For detailed examples and code, see the example notebooks and applications in the repository, especially:
- `getting-started/build_with_llama_4.ipynb` - Comprehensive walkthrough of Llama 4 capabilities
- End-to-end applications under `end-to-end-use-cases/`

Sources: [README.md:9-20](), [getting-started/README.md:1-9]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)
- [src/llama_cookbook/configs/fsdp.py](src/llama_cookbook/configs/fsdp.py)
- [src/llama_cookbook/configs/training.py](src/llama_cookbook/configs/training.py)
- [src/llama_cookbook/finetuning.py](src/llama_cookbook/finetuning.py)
- [src/llama_cookbook/utils/__init__.py](src/llama_cookbook/utils/__init__.py)
- [src/llama_cookbook/utils/config_utils.py](src/llama_cookbook/utils/config_utils.py)
- [src/llama_cookbook/utils/dataset_utils.py](src/llama_cookbook/utils/dataset_utils.py)
- [src/llama_cookbook/utils/fsdp_utils.py](src/llama_cookbook/utils/fsdp_utils.py)
- [src/llama_cookbook/utils/train_utils.py](src/llama_cookbook/utils/train_utils.py)

</details>



Fine-tuning in the Llama Cookbook provides capabilities for adapting Llama models to specific domains and tasks. This document covers the functionality, configuration options, and methods for fine-tuning Llama models using both single-GPU and multi-GPU setups, along with various optimization techniques like Parameter-Efficient Fine-Tuning (PEFT) methods and quantization.

For detailed instructions on specific fine-tuning setups, see:
- [Single-GPU Fine-tuning](#2.1)
- [Multi-GPU Fine-tuning](#2.2)
- [Dataset Preparation and Testing](#2.3)

## Fine-tuning System Architecture

The fine-tuning system in Llama Cookbook is centered around the `finetuning.py` script, which serves as the main entry point. This script integrates various components to provide a comprehensive fine-tuning pipeline.

**Fine-tuning System Architecture Diagram**

```mermaid
graph TD
    A["finetuning.py: Main Entry Point"] --> B["Model Loading"]
    A --> C["Dataset Loading"]
    A --> D["Configuration System"]
    
    subgraph "Configuration System"
        E["Training Config"]
        F["FSDP Config"]
        G["PEFT Config"]
        H["Dataset Config"]
    end
    
    subgraph "Optimization Techniques"
        I["PEFT Methods"]
        J["Quantization"]
        K["Mixed Precision"]
        L["FSDP Sharding"]
    end
    
    B --> M["Tokenizer Setup"]
    C --> N["Data Preprocessing"]
    N --> O["Data Collation"]
    O --> P["DataLoader Creation"]
    
    D --> I
    D --> J
    D --> K
    D --> L
    
    I --> Q["Training Loop"]
    J --> Q
    K --> Q
    L --> Q
    P --> Q
    
    Q --> R["Model Checkpoint"]
    Q --> S["Evaluation"]
    
    R --> T["PEFT Checkpoints"]
    R --> U["FSDP Checkpoints"]
    
    S --> V["Validation Metrics"]
```

Sources:
- [src/llama_cookbook/finetuning.py:1-427]()
- [src/llama_cookbook/utils/train_utils.py:1-587]()
- [src/llama_cookbook/utils/config_utils.py:1-122]()

## Configuration System

The fine-tuning system uses a comprehensive configuration system to control various aspects of the fine-tuning process. The configuration is managed through several dataclasses that can be updated via command-line arguments.

**Configuration System Components Diagram**

```mermaid
graph TD
    A["Configuration System"] --> B["TrainConfig"]
    A --> C["FSDPConfig"]
    A --> D["PEFTConfig"]
    A --> E["DatasetConfig"]
    A --> F["QuantizationConfig"]
    
    B --> G["update_config()"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Command Line Arguments"]
    
    B --> I["finetuning.py Main"]
    C --> I
    D --> I
    E --> I
    F --> I
```

Key configuration files and their parameters:

| Configuration Type | Class Location | Key Parameters |
|-------------------|----------------|----------------|
| Training | `configs/training.py` | `model_name`, `batch_size_training`, `lr`, `num_epochs`, `use_peft`, `peft_method`, `quantization` |
| FSDP | `configs/fsdp.py` | `sharding_strategy`, `checkpoint_type`, `mixed_precision`, `pure_bf16` |
| Dataset | `configs/datasets.py` | Dataset-specific preprocessing parameters |
| PEFT | `configs/peft.py` | LoRA rank, alpha, dropout settings |

Sources:
- [src/llama_cookbook/configs/training.py:1-52]()
- [src/llama_cookbook/configs/fsdp.py:1-23]()
- [src/llama_cookbook/utils/config_utils.py:22-41]()

## Fine-tuning Methods

### Single-GPU Fine-tuning

Single-GPU fine-tuning in Llama Cookbook combines PEFT methods with quantization to enable fine-tuning large models on consumer-grade hardware:

**Single-GPU Fine-tuning Flowchart**

```mermaid
graph TD
    A["Single-GPU Fine-tuning"] --> B["Load Model"]
    B --> C["Apply Quantization"]
    C --> D["Apply PEFT Method"]
    D --> E["Load & Preprocess Dataset"]
    E --> F["Training Loop"]
    F --> G["Save PEFT Checkpoint"]
    
    subgraph "PEFT Methods"
        H["LoRA"]
        I["QLoRA"]
        J["Llama Adapter"]
    end
    
    subgraph "Quantization"
        K["8-bit Quantization"]
        L["4-bit Quantization"]
    end
    
    D --> H
    D --> I
    D --> J
    
    C --> K
    C --> L
```

To run single-GPU fine-tuning with LoRA and 8-bit quantization, use this command:

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --use_fp16 --model_name /path_to/model --output_dir /path/to/save/model
```

For QLoRA (LoRA with 4-bit quantization):

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --model_name /path_to/model --output_dir /path/to/save/model
```

Sources:
- [src/docs/single_gpu.md:1-129]()
- [src/llama_cookbook/finetuning.py:87-139]()
- [src/llama_cookbook/finetuning.py:207-220]()

### Multi-GPU Fine-tuning with FSDP

Multi-GPU fine-tuning leverages PyTorch's Fully Sharded Data Parallel (FSDP) to distribute the model across multiple GPUs, enabling fine-tuning of larger models:

**Multi-GPU Fine-tuning Architecture**

```mermaid
graph TD
    A["Multi-GPU Fine-tuning"] --> B["Setup Environment"]
    B --> C["Initialize Process Group"]
    C --> D["Load Model"]
    D --> E["Setup FSDP"]
    
    subgraph "FSDP Configuration"
        F["Wrapping Policy"]
        G["Sharding Strategy"]
        H["Mixed Precision Policy"]
        I["CPU Offload"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    
    E --> J["Apply PEFT (Optional)"]
    J --> K["Distributed Training Loop"]
    K --> L["Save Checkpoint"]
    
    subgraph "Checkpoint Types"
        M["FULL_STATE_DICT"]
        N["SHARDED_STATE_DICT"]
    end
    
    L --> M
    L --> N
```

To run multi-GPU fine-tuning with FSDP and LoRA:

```
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model
```

For full parameter fine-tuning with FSDP:

```
torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned --fsdp_config.pure_bf16 --use_fast_kernels
```

Sources:
- [src/docs/multi_gpu.md:1-198]()
- [src/llama_cookbook/finetuning.py:222-299]()
- [src/llama_cookbook/utils/fsdp_utils.py:1-123]()

## Model and Tokenizer Handling

The fine-tuning system supports different model types and configures them appropriately:

**Model Loading and Configuration Flow**

```mermaid
graph TD
    A["Model Loading"] --> B{"Check Model Type"}
    B -->|"llama"| C["Load LlamaForCausalLM"]
    B -->|"mllama"| D["Load MllamaForConditionalGeneration"]
    
    C --> E["Setup Tokenizer"]
    D --> F["Setup Processor"]
    
    E --> G["Apply Quantization (if enabled)"]
    F --> G
    
    G --> H["Apply PEFT (if enabled)"]
    H --> I["FSDP Wrapping (if enabled)"]
    
    subgraph "Model Wrapping Policies"
        J["LlamaDecoderLayer"]
        K["MllamaSelfAttentionDecoderLayer"]
        L["MllamaCrossAttentionDecoderLayer"]
        M["MllamaVisionEncoderLayer"]
    end
    
    I --> J
    I --> K
    I --> L
    I --> M
```

The model loading process handles:
- Text-only models via `LlamaForCausalLM`
- Multi-modal models via `MllamaForConditionalGeneration`
- Automatic tokenizer setup with special token handling
- Application of quantization when specified
- Application of PEFT methods when specified
- FSDP wrapping with appropriate wrapping policies

Sources:
- [src/llama_cookbook/finetuning.py:138-196]()
- [src/llama_cookbook/finetuning.py:247-301]()

## Dataset System

The fine-tuning system supports various datasets and preprocessing methods:

**Dataset Processing Pipeline**

```mermaid
graph TD
    A["Dataset Configuration"] --> B["get_preprocessed_dataset()"]
    B --> C["DATASET_PREPROC Registry"]
    C --> D["Dataset-Specific Processing"]
    
    E["Dataset Loading"] --> F["Data Preprocessing"]
    F --> G["Tokenization/Encoding"]
    
    subgraph "Batching Strategies"
        H["Padding Strategy"]
        I["Packing Strategy"]
    end
    
    G --> H
    G --> I
    
    H --> J["LengthBasedBatchSampler"]
    I --> K["ConcatDataset"]
    
    J --> L["DataLoader Creation"]
    K --> L
    
    M["Custom Data Collator"] --> L
```

Currently supported datasets:
- `samsum_dataset`: Summarization dataset
- `alpaca_dataset`: Instruction tuning dataset
- `grammar_dataset`: Grammar checking dataset

To use a specific dataset:

```
python -m llama_cookbook.finetuning --use_peft --peft_method lora --dataset samsum_dataset --model_name /path_to/model --output_dir /path/to/save/model
```

Sources:
- [src/llama_cookbook/utils/dataset_utils.py:1-56]()
- [src/llama_cookbook/finetuning.py:309-380]()
- [src/docs/single_gpu.md:36-66]()
- [src/docs/multi_gpu.md:87-116]()

## Training and Optimization

The training process integrates all components into a unified pipeline with several optimization techniques:

**Training Loop Structure**

```mermaid
graph TD
    A["train() Function"] --> B["Setup Training Environment"]
    B --> C["Model Training Mode"]
    C --> D["Training Loop"]
    
    D --> E["Data Transfer to Device"]
    E --> F["Forward Pass"]
    F --> G["Loss Computation"]
    G --> H["Scale Loss (if FP16)"]
    H --> I["Backward Pass"]
    I --> J["Gradient Clipping (if enabled)"]
    J --> K["Optimizer Step"]
    K --> L["LR Scheduler Step"]
    
    M["Evaluation Function"] --> N["Model Eval Mode"]
    N --> O["Validation Loop"]
    O --> P["Compute Metrics"]
    
    D --> Q["Checkpoint Model"]
    Q --> R["PEFT Checkpoint"]
    Q --> S["FSDP Checkpoint"]
    
    subgraph "Optimization Features"
        T["Mixed Precision"]
        U["Gradient Accumulation"]
        V["Flash Attention"]
        W["Memory-Efficient Kernels"]
        X["FLOP Counter"]
        Y["PyTorch Profiler"]
    end
```

Advanced optimization features:
- Mixed precision training (BFloat16/Float16)
- Gradient accumulation
- Gradient clipping
- Flash Attention and memory-efficient kernels
- Performance profiling and FLOP counting

Sources:
- [src/llama_cookbook/utils/train_utils.py:69-326]()
- [src/llama_cookbook/utils/train_utils.py:327-404]()
- [src/docs/multi_gpu.md:40-46]()
- [src/docs/multi_gpu.md:194-198]()

## Advanced Features and Techniques

### PEFT Methods

Parameter-Efficient Fine-Tuning methods allow adapting large models with minimal trainable parameters:

| PEFT Method | Description | Configuration |
|-------------|-------------|---------------|
| LoRA | Low-Rank Adaptation adds trainable rank decomposition matrices | `--use_peft --peft_method lora` |
| QLoRA | Quantized LoRA combines 4-bit quantization with LoRA | `--use_peft --peft_method lora --quantization 4bit` |
| Llama Adapter | Adds trainable adapters to the model | `--use_peft --peft_method llama_adapter` (not supported with FSDP) |

### Quantization

Quantization reduces model precision to decrease memory usage:

| Quantization Method | Description | Configuration |
|---------------------|-------------|---------------|
| 8-bit | Reduces model to 8-bit precision | `--quantization 8bit` |
| 4-bit | Reduces model to 4-bit precision | `--quantization 4bit` |

### Hybrid Sharding for Distributed Training

The FSDP system supports advanced sharding strategies for efficient multi-node training:

**FSDP Sharding Strategies**

```mermaid
graph TD
    A["FSDP Sharding Strategies"] --> B["FULL_SHARD"]
    A --> C["SHARD_GRAD_OP"]
    A --> D["NO_SHARD"]
    A --> E["HYBRID_SHARD"]
    
    B --> F["Shards Parameters, Gradients, and Optimizer States"]
    C --> G["Shards Gradients and Optimizer States"]
    D --> H["No Sharding (similar to DDP)"]
    E --> I["FSDP within Node, DDP across Nodes"]
    
    J["hsdp_device_mesh()"] --> K["Setup Device Mesh"]
    K --> L["Replica Group Size"]
    K --> M["Sharding Group Size"]
    
    E --> J
```

To use Hybrid Sharding with a custom device mesh:

```
torchrun --nnodes 2 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --fsdp_config.sharding_strategy HYBRID_SHARD --fsdp_config.hsdp True --fsdp_config.sharding_group_size 4 --fsdp_config.replica_group_size 4 --model_name /path_to/model
```

Sources:
- [src/llama_cookbook/utils/fsdp_utils.py:37-88]()
- [src/llama_cookbook/finetuning.py:222-232]()
- [src/docs/multi_gpu.md:174-187]()
- [src/docs/FAQ.md:1-56]()

### Model Freezing Techniques

The system supports freezing parts of the model during fine-tuning:

- **Layer Freezing**: Freeze specific layers of the model
  ```python
  # Implemented in freeze_transformer_layers function
  freeze_transformer_layers(model, num_freeze_layers)
  ```

- **LLM-only Freezing**: For multi-modal models, freeze only the language model part
  ```python
  # Implemented in freeze_LLM_only function
  freeze_LLM_only(model)
  ```

Sources:
- [src/llama_cookbook/utils/train_utils.py:406-434]()
- [src/llama_cookbook/finetuning.py:237-245]()

## Common Scenarios and Examples

Here are some common fine-tuning scenarios and the commands to implement them:

### Basic LoRA Fine-tuning on Single GPU

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path_to/model --output_dir /path/to/save/model
```

### QLoRA Fine-tuning on Single GPU

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --model_name /path_to/model --output_dir /path/to/save/model
```

### Multi-GPU Fine-tuning with FSDP and LoRA

```bash
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model
```

### Full Parameter Fine-tuning with FSDP

```bash
torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned --fsdp_config.pure_bf16 --use_fast_kernels
```

### Fine-tuning 70B Model with Low CPU Memory Usage

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 torchrun --nnodes 1 --nproc_per_node 8 -m llama_cookbook.finetuning --enable_fsdp --low_cpu_fsdp --model_name /path_to/70B --batch_size_training 1 --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned
```

### Fine-tuning with Flash Attention and Memory-Efficient Kernels

```bash
torchrun --nnodes 1 --nproc_per_node 4 -m llama_cookbook.finetuning --enable_fsdp --model_name /path_to/model --use_peft --peft_method lora --output_dir /path/to/save/model --use_fast_kernels
```

Sources:
- [src/docs/single_gpu.md:16-29]()
- [src/docs/multi_gpu.md:20-85]()

## Conclusion

The fine-tuning system in Llama Cookbook provides a comprehensive set of tools and techniques for adapting Llama models to specific domains and tasks. By leveraging PEFT methods, quantization, and distributed training, it enables efficient fine-tuning of large language models on a variety of hardware setups, from single GPUs to multi-node clusters.

For more detailed information on specific fine-tuning setups, refer to the linked pages at the top of this document.

---

# Page: Single-GPU Fine-tuning

# Single-GPU Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)

</details>



This page provides a comprehensive guide for fine-tuning Meta Llama models on a single GPU setup. It covers the use of Parameter-Efficient Fine-Tuning (PEFT) methods combined with quantization techniques to efficiently fine-tune large language models on consumer-grade hardware. For multi-GPU fine-tuning approaches, see [Multi-GPU Fine-tuning](#2.2).

## Technical Overview

Single-GPU fine-tuning in the Llama Cookbook leverages two key technologies to make the process feasible on limited hardware:

1. **Parameter-Efficient Fine-Tuning (PEFT)**: Methods that update only a small subset of model parameters, significantly reducing memory requirements
2. **Quantization**: Techniques to reduce the precision of model parameters (e.g., int8, int4), further decreasing memory footprint

This combination allows fine-tuning Meta Llama models (even large ones like 8B parameters) on consumer-grade GPUs such as an A10.

### Single-GPU Fine-tuning Architecture

```mermaid
graph TD
    subgraph "Single-GPU Fine-tuning System"
        A["finetuning.py"] --> B["Model Loading"]
        A --> C["Dataset Loading"]
        A --> D["Training Configuration"]
        
        B --> E["Quantization"]
        B --> F["PEFT Method Application"]
        
        E --> G["Quantized Model"]
        F --> H["PEFT-enabled Model"]
        
        G --> I["Memory-Efficient Model"]
        H --> I
        
        C --> J["Dataset Preprocessing"]
        J --> K["Batching Strategy"]
        
        D --> L["Training Parameters"]
        D --> M["Optimization Settings"]
        
        I --> N["Training Loop"]
        K --> N
        L --> N
        M --> N
        
        N --> O["PEFT Checkpoint"]
    end
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,N core;
```

Sources: [src/docs/single_gpu.md:1-130](), [getting-started/finetuning/singlegpu_finetuning.md:1-72]()

### Memory Optimization Techniques

```mermaid
graph LR
    subgraph "Single-GPU Memory Optimization"
        A["Memory Requirements"] --> B["Full Model Parameters"]
        A --> C["Gradients"]
        A --> D["Optimizer States"]
        A --> E["Activations"]
        
        F["Memory Optimization Techniques"] --> G["PEFT Methods"]
        F --> H["Quantization"]
        
        G --> I["LoRA"]
        G --> J["QLoRA"]
        G --> K["Llama Adapter"]
        
        H --> L["8-bit Quantization"]
        H --> M["4-bit Quantization"]
        
        I --> N["Reduced Parameter Count"]
        J --> N
        K --> N
        
        L --> O["Reduced Parameter Size"]
        M --> O
        
        N --> P["Memory-Efficient Training"]
        O --> P
    end
```

Sources: [src/docs/single_gpu.md:3-9](), [getting-started/finetuning/singlegpu_finetuning.md:9-14](), [getting-started/finetuning/README.md:64-98]()

## Requirements and Setup

### Hardware Requirements

A single consumer-grade GPU with sufficient VRAM is required. The exact requirements depend on:

1. Model size (number of parameters)
2. Quantization technique used
3. PEFT method employed
4. Batch size and sequence length

For reference, an 8B parameter model can be fine-tuned on a GPU with 16GB VRAM using LoRA and 8-bit quantization.

### Software Dependencies

The primary dependencies required for single-GPU fine-tuning are:

| Dependency | Purpose | Version |
|------------|---------|---------|
| torch | Deep learning framework | >=2.2 |
| transformers | Hugging Face library for models | >=4.45.1 |
| peft | Parameter-efficient fine-tuning | Latest |
| bitsandbytes | Quantization support | Latest |
| accelerate | Training utilities | Latest |
| datasets | Dataset handling | Latest |

You can install these dependencies by installing the Llama Cookbook package:

```bash
pip install llama-cookbook
```

Sources: [requirements.txt:1-29](), [src/README.md:18-56]()

## Running Fine-tuning on a Single GPU

### Basic Command

The basic command pattern for fine-tuning on a single GPU is:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path_to_model/8B --output_dir /path_to_save_model
```

For QLoRA (quantized LoRA with 4-bit precision):

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --quantization_config.quant_type nf4 --model_name /path_to_model/8B --output_dir /path_to_save_model
```

### Command Line Arguments Explained

| Argument | Purpose | Example Values |
|----------|---------|----------------|
| `--use_peft` | Enable parameter-efficient fine-tuning | Flag (no value) |
| `--peft_method` | PEFT method to use | `lora`, `llama_adapter`, `prefix` |
| `--quantization` | Enable quantization | `8bit`, `4bit`, `None` |
| `--model_name` | Path to base model | `/path/to/model/8B` |
| `--output_dir` | Directory to save PEFT model | `/path/to/save/model` |
| `--dataset` | Dataset to use for fine-tuning | `samsum_dataset`, `grammar_dataset`, `alpaca_dataset` |
| `--batch_size_training` | Training batch size | `4` (default) |
| `--num_epochs` | Number of training epochs | `3` (default) |
| `--lr` | Learning rate | `1e-4` (default) |

Sources: [src/docs/single_gpu.md:16-35](), [getting-started/finetuning/singlegpu_finetuning.md:18-29]()

## Data Flow and Training Process

```mermaid
graph TD
    subgraph "Training Data Flow"
        A["Dataset Selection"] --> |"Config: dataset"| B["Dataset Loading"]
        B --> |"samsum_dataset"| C["Text Summarization"]
        B --> |"grammar_dataset"| D["Grammar Checking"]
        B --> |"alpaca_dataset"| E["Instruction Following"]
        B --> |"custom_dataset"| F["Custom Task"]
        
        G["Model Loading"] --> |"Config: model_name"| H["Base LLM"]
        
        I["Memory Optimization"] --> J["PEFT Application"]
        I --> K["Quantization"]
        
        J --> |"peft_method=lora"| L["LoRA Adapter"]
        J --> |"peft_method=prefix"| M["Prefix Tuning"]
        
        K --> |"quantization=8bit"| N["Int8 Quantization"]
        K --> |"quantization=4bit"| O["Int4 Quantization"]
        
        H --> I
        L --> P["Training Ready Model"]
        M --> P
        N --> P
        O --> P
        
        C --> Q["Data Preparation"]
        D --> Q
        E --> Q
        F --> Q
        
        Q --> R["Batching Strategy"]
        R --> |"batching_strategy=packing"| S["Token Packing"]
        R --> |"batching_strategy=padding"| T["Similar Length Batching"]
        
        S --> U["Training Loop"]
        T --> U
        P --> U
        
        U --> V["PEFT Checkpoint"]
    end
```

Sources: [src/docs/single_gpu.md:36-67](), [getting-started/finetuning/datasets/README.md:1-56](), [getting-started/finetuning/README.md:17-67]()

## Supported Datasets

The fine-tuning system supports several pre-configured datasets:

1. **samsum_dataset**: Contains ~16k messenger-like conversations with summaries for text summarization tasks
2. **grammar_dataset**: Contains 150K pairs of English sentences and possible corrections for grammar checking
3. **alpaca_dataset**: Provides 52K instruction-response pairs generated by text-davinci-003
4. **custom_dataset**: Allows adding your own dataset by providing a custom dataset loading function

### Running with Different Datasets

To run fine-tuning with a specific dataset, use the `--dataset` parameter:

```bash
# For grammar dataset
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --dataset grammar_dataset --model_name /path_to_model/8B --output_dir /path_to_output

# For alpaca dataset
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --dataset alpaca_dataset --model_name /path_to_model/8B --output_dir /path_to_output

# For samsum dataset (default)
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --dataset samsum_dataset --model_name /path_to_model/8B --output_dir /path_to_output
```

### Creating Custom Datasets

To use a custom dataset, you need to:

1. Create a Python file with a function that follows this signature:
   ```python
   def get_custom_dataset(dataset_config, tokenizer, split: str):
       # Implementation here
   ```

2. Run fine-tuning with the custom dataset:
   ```bash
   python -m llama_cookbook.finetuning --dataset "custom_dataset" --custom_dataset.file "path_to_file.py" [TRAINING PARAMETERS]
   ```

3. Optionally, specify a different function name:
   ```bash
   python -m llama_cookbook.finetuning --dataset "custom_dataset" --custom_dataset.file "path_to_file.py:get_foo" [TRAINING PARAMETERS]
   ```

Sources: [getting-started/finetuning/datasets/README.md:1-107](), [src/docs/single_gpu.md:36-67]()

## Batching Strategies

The system supports two strategies for batching data:

1. **Packing** (default): Concatenates tokenized samples into long sequences filling up the context length of the model
   - Most compute-efficient as it avoids padding
   - All sequences have the same length
   - May introduce noise at sequence boundaries

2. **Padding**: Minimizes efficiency loss by batching samples of similar length
   - Reduces training noise
   - Better for small datasets
   - Less compute-efficient than packing

Select the strategy using the `--batching_strategy` parameter:
```bash
python -m llama_cookbook.finetuning --batching_strategy padding [OTHER PARAMETERS]
```

Sources: [getting-started/finetuning/datasets/README.md:10-20]()

## Configuration Options

The fine-tuning system is highly configurable through several configuration files:

### Main Training Configuration

Key parameters from [src/llama_cookbook/configs/training.py]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_name` | Path or identifier of the model | Required |
| `tokenizer_name` | Path or identifier of the tokenizer | `None` (uses model_name) |
| `batch_size_training` | Training batch size | `4` |
| `batching_strategy` | Strategy for batching | `"packing"` |
| `context_length` | Maximum sequence length | `4096` |
| `num_epochs` | Number of training epochs | `3` |
| `lr` | Learning rate | `1e-4` |
| `weight_decay` | Weight decay for optimizer | `0.0` |
| `dataset` | Dataset to use | `"samsum_dataset"` |
| `peft_method` | PEFT method to use | `"lora"` |
| `use_peft` | Whether to use PEFT | `False` |
| `quantization` | Quantization method | `None` |
| `use_fp16` | Use FP16 precision | `False` |
| `mixed_precision` | Use mixed precision | `True` |

### PEFT Configuration

Settings in [src/llama_cookbook/configs/peft.py]() for different PEFT methods:

#### LoRA Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `r` | Rank of the update matrices | `16` |
| `lora_alpha` | LoRA alpha parameter | `32` |
| `lora_dropout` | Dropout probability | `0.05` |
| `target_modules` | Modules to apply LoRA to | Depends on model |

#### QLoRA Configuration

To use QLoRA, combine the LoRA configuration with 4-bit quantization:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 4bit --quantization_config.quant_type nf4 [OTHER PARAMETERS]
```

Sources: [src/docs/single_gpu.md:68-117](), [getting-started/finetuning/README.md:17-98]()

## Performance Monitoring and Optimization

### FLOPS Counting

To measure the computational throughput during fine-tuning:

```bash
python -m llama_cookbook.finetuning --flop_counter --flop_counter_start 3 [OTHER PARAMETERS]
```

The `--flop_counter_start` parameter specifies which step to start measuring FLOPS (allowing for warmup).

### PyTorch Profiler

To capture detailed profiling information:

```bash
python -m llama_cookbook.finetuning --use_profiler --profiler_dir /path/to/profiler/results [OTHER PARAMETERS]
```

The profiler requires at least 6 training steps, as it follows this pattern:
- wait: 1 step
- warmup: 2 steps
- active profiling: 3 steps

**Note**: FLOPS counting and PyTorch profiler cannot be used simultaneously.

### Memory Optimization Tips

1. Use a lower precision (e.g., Int4 quantization instead of Int8)
2. Reduce batch size
3. Decrease sequence length
4. Target fewer modules in LoRA
5. Use a smaller LoRA rank

Sources: [src/docs/single_gpu.md:125-129](), [getting-started/finetuning/singlegpu_finetuning.md:67-71](), [getting-started/finetuning/README.md:100-116]()

## End-to-End Single-GPU Fine-tuning Pipeline

```mermaid
graph TB
    subgraph "Model & Data Preparation"
        A["HuggingFace Model Hub"] --> B["Base Model (e.g., Llama 3 8B)"]
        C["Dataset Source"] --> D["Dataset Loading"]
        D --> E["Data Preprocessing"]
    end
    
    subgraph "Memory Optimization"
        B --> F["apply_peft(model)"]
        F --> G["PEFT-enabled Model"]
        
        B --> H["prepare_model_for_kbit_training(model)"]
        H --> I["Quantized Model"]
        
        G --> J["Memory-Efficient Model"]
        I --> J
    end
    
    subgraph "Training Process"
        E --> K["get_batch()"]
        K --> L["Training Loop"]
        J --> L
        
        L --> M["Backward Pass"]
        M --> N["Optimizer Step"]
        N --> O["Evaluation"]
        O --> L
    end
    
    subgraph "Output"
        L --> P["save_peft_model()"]
        P --> Q["PEFT Checkpoint"]
    end
```

Sources: [src/docs/single_gpu.md:1-130](), [getting-started/finetuning/singlegpu_finetuning.md:1-72](), [getting-started/finetuning/README.md:1-117]()

## Inference with Fine-tuned Models

After fine-tuning, you can run inference using the fine-tuned model:

```bash
# For full fine-tuning (all parameters)
python -m llama_cookbook.inference --model_name /path/to/output_dir --prompt_file prompt.txt

# For PEFT methods
python -m llama_cookbook.inference --model_name /path/to/base_model --peft_model /path/to/output_dir --prompt_file prompt.txt
```

For more details on inference, see the [Local Inference](#3.1) page.

Sources: [getting-started/inference/local_inference/README.md:43-66]()

## Troubleshooting and Common Issues

### Out of Memory Errors

If you encounter OOM (Out of Memory) errors, try:
1. Using a more aggressive quantization (e.g., 4-bit instead of 8-bit)
2. Reducing the batch size with `--batch_size_training`
3. Reducing the context length with `--context_length`
4. Using a smaller LoRA rank with `--peft_config.lora_r`

### Import Errors

If you encounter import errors, verify that CUDA environment variables are set correctly:

```bash
export CUDA_HOME="/usr/local/cuda-11.8"
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib:$CUDA_HOME/lib64:$LD_LIBRARY_PATH
```

### Multi-GPU Machine

If using a machine with multiple GPUs but want to use only one for single-GPU fine-tuning, set:

```bash
export CUDA_VISIBLE_DEVICES=0  # Use only the first GPU
```

Sources: [src/docs/FAQ.md:1-55]()

---

# Page: Multi-GPU Fine-tuning

# Multi-GPU Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)
- [src/llama_cookbook/configs/fsdp.py](src/llama_cookbook/configs/fsdp.py)
- [src/llama_cookbook/configs/training.py](src/llama_cookbook/configs/training.py)
- [src/llama_cookbook/finetuning.py](src/llama_cookbook/finetuning.py)
- [src/llama_cookbook/utils/__init__.py](src/llama_cookbook/utils/__init__.py)
- [src/llama_cookbook/utils/config_utils.py](src/llama_cookbook/utils/config_utils.py)
- [src/llama_cookbook/utils/dataset_utils.py](src/llama_cookbook/utils/dataset_utils.py)
- [src/llama_cookbook/utils/fsdp_utils.py](src/llama_cookbook/utils/fsdp_utils.py)
- [src/llama_cookbook/utils/train_utils.py](src/llama_cookbook/utils/train_utils.py)

</details>



Multi-GPU fine-tuning in the Llama Cookbook enables distributed training of large language models (LLMs) by sharding model parameters, optimizer states, and gradients across multiple GPU devices. This approach is essential for fine-tuning larger models like Llama 70B that cannot fit on a single GPU, even with quantization techniques. For single-GPU fine-tuning with PEFT methods and quantization, see [Single-GPU Fine-tuning](#2.1).

## Overview of Multi-GPU Fine-tuning

The Llama Cookbook implements multi-GPU fine-tuning primarily through two key technologies:

1. **Fully Sharded Data Parallel (FSDP)** - A PyTorch distributed training feature that shards model parameters, gradients, and optimizer states across multiple GPUs
2. **Parameter-Efficient Fine-Tuning (PEFT)** - Methods like LoRA (Low-Rank Adaptation) that reduce memory requirements by training only a small subset of parameters

These technologies can be used individually or in combination, depending on model size and available hardware.

```mermaid
flowchart TD
    A["Multi-GPU Fine-tuning"] --> B["Fully Sharded Data Parallel (FSDP)"]
    A --> C["Parameter-Efficient Fine-Tuning (PEFT)"]
    
    subgraph "FSDP Strategies"
        B --> D["FULL_SHARD"]
        B --> E["SHARD_GRAD_OP"]
        B --> F["NO_SHARD"]
        B --> G["HYBRID_SHARD"]
    end
    
    subgraph "PEFT Methods"
        C --> H["LoRA (Low-Rank Adaptation)"]
        C --> I["QLoRA (Quantized LoRA)"]
    end
    
    B --> J["finetuning.py"]
    C --> J
    
    J --> K["Distributed Training"]
```

Sources: [src/docs/multi_gpu.md:1-11](), [src/llama_cookbook/configs/fsdp.py:1-23](), [src/llama_cookbook/finetuning.py:1-60]()

## System Architecture

The multi-GPU fine-tuning system is built on PyTorch's distributed training capabilities with FSDP as the core technology. The architecture consists of several key components that work together to distribute model training across multiple GPUs.

```mermaid
flowchart TD
    A["finetuning.py: Entry Point"] --> B["Model Loading"]
    A --> C["FSDP Configuration"]
    A --> D["Dataset Loading"]
    
    B --> E["Auto-Wrapping Policy"]
    C --> E
    C --> F["Sharding Strategy Setup"]
    
    E --> G["FSDP Model Wrapping"]
    F --> G
    
    G --> H["Distributed Training Loop"]
    D --> H
    
    subgraph "Model Components"
        E --> I["LlamaDecoderLayer Wrapping"]
        E --> J["Multi-Modal Layer Wrapping"]
    end
    
    subgraph "FSDP Components"
        F --> K["Device Mesh (for HSDP)"]
        F --> L["Mixed Precision Policy"]
        F --> M["Checkpointing Strategy"]
    end
    
    H --> N["Model Checkpointing"]
    H --> O["Optimizer State Saving"]
```

Sources: [src/llama_cookbook/finetuning.py:235-304](), [src/llama_cookbook/utils/fsdp_utils.py:13-88]()

### Hybrid Sharded Data Parallel (HSDP)

HSDP is a specialized form of FSDP that combines aspects of both FSDP and DDP (Distributed Data Parallel). It creates a device mesh to control how model shards are distributed:

```mermaid
flowchart TD
    A["HSDP Device Mesh"] --> B["Sharding Groups"]
    A --> C["Replica Groups"]
    
    B --> D["GPUs within a node"]
    C --> E["Groups across nodes"]
    
    subgraph "Example: 24 GPUs, Model fits on 4 GPUs"
        F["Sharding Group Size = 4"] --> G["6 Replica Groups"]
        G --> H["Replicated model across 6 groups"]
        F --> I["Each group has complete model sharded across 4 GPUs"]
    end
    
    A --> J["hsdp_device_mesh function"]
    J --> K["init_device_mesh"]
```

Sources: [src/llama_cookbook/utils/fsdp_utils.py:37-88]()

## Requirements and Setup

### Software Requirements

To use multi-GPU fine-tuning with the Llama Cookbook, you'll need:

- PyTorch 2.2 or newer (PyTorch nightly builds recommended for FSDP+PEFT)
- NCCL for communication between GPUs
- All dependencies listed in the requirements file

```
torch>=2.2
accelerate
peft
transformers>=4.45.1
```

Sources: [requirements.txt:1-11](), [src/docs/multi_gpu.md:22-23]()

### Hardware Requirements

The hardware requirements vary based on the model size and techniques used:

| Model Size | Technique | Minimum Hardware |
|------------|-----------|------------------|
| 8B         | FSDP + LoRA | 4x A10 GPUs (or similar) |
| 8B         | Full Parameter FSDP | 8x A100 40GB GPUs |
| 70B        | FSDP + QLORA | 4x H100 GPUs |
| 70B        | Full Parameter FSDP | 16x A100 80GB GPUs |

Sources: [src/docs/multi_gpu.md:20-69](), [src/docs/FAQ.md:26-28]()

## Usage Guide

### Basic FSDP + PEFT Setup

The simplest way to run multi-GPU fine-tuning with LoRA (a PEFT method) is:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --use_peft --peft_method lora --output_dir Path/to/save/PEFT/model
```

This command:
1. Uses `torchrun` to launch 4 processes on a single node
2. Enables FSDP with `--enable_fsdp`
3. Applies LoRA with `--use_peft --peft_method lora`
4. Sets input and output paths for model and checkpoints

Sources: [src/docs/multi_gpu.md:24-27]()

### FSDP with Flash Attention

Enabling Flash Attention and other memory-efficient kernels can significantly improve performance:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --use_peft --peft_method lora --output_dir Path/to/save/PEFT/model --use_fast_kernels
```

The `--use_fast_kernels` flag enables PyTorch's SDPA (Scaled Dot-Product Attention) implementation, which automatically selects the most efficient attention implementation for your hardware.

Sources: [src/docs/multi_gpu.md:40-46]()

### Full-Parameter Fine-tuning

For full parameter fine-tuning without PEFT (requires more GPU memory):

```bash
torchrun --nnodes 1 --nproc_per_node 8 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned --fsdp_config.pure_bf16 --use_fast_kernels
```

This example uses:
- 8 GPUs on a single node
- BFloat16 precision with `--fsdp_config.pure_bf16`
- Distributed checkpointing with specified folders

Sources: [src/docs/multi_gpu.md:50-56]()

### FSDP + QLORA

Combining FSDP with 4-bit quantization (QLORA) allows fine-tuning very large models with less memory:

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --quantization 4bit --model_name /path_of_model_folder/70B --mixed_precision False --low_cpu_fsdp --use_peft --peft_method lora --output_dir Path/to/save/PEFT/model
```

Key components:
- Environment variables for optimized loading
- 4-bit quantization with `--quantization 4bit`
- Low CPU memory usage with `--low_cpu_fsdp`

Sources: [src/docs/multi_gpu.md:60-64]()

### Fine-tuning Large Models (70B)

For very large models like 70B parameters, use the `low_cpu_fsdp` option to reduce CPU memory usage during model loading:

```bash
torchrun --nnodes 1 --nproc_per_node 8 finetuning.py --enable_fsdp --low_cpu_fsdp --fsdp_config.pure_bf16 --model_name /path_of_model_folder/70B --batch_size_training 1 --dist_checkpoint_root_folder model_checkpoints --dist_checkpoint_folder fine-tuned
```

This approach loads the model only on rank 0 before constructing FSDP, significantly reducing CPU memory requirements.

Sources: [src/docs/multi_gpu.md:68-74]()

### Multi-Node Training

For training across multiple nodes, you can use a slurm script or adapt the `torchrun` command:

```bash
torchrun --nnodes <num_nodes> --nproc_per_node <gpus_per_node> --rdzv_id=job_id --rdzv_backend=c10d --rdzv_endpoint=<master_node_addr> finetuning.py --enable_fsdp [other options]
```

The repository includes a slurm script example at `getting-started/finetuning/multi_node.slurm`.

Sources: [src/docs/multi_gpu.md:79-84]()

## FSDP Configuration

The FSDP configuration determines how model training is distributed across GPUs. The key settings are defined in [src/llama_cookbook/configs/fsdp.py]():

```mermaid
flowchart TD
    A["FSDP Configuration"] --> B["Sharding Strategy"]
    A --> C["Mixed Precision Settings"]
    A --> D["Checkpointing Options"]
    A --> E["HSDP Settings"]
    
    B --> B1["FULL_SHARD: Most memory-efficient"]
    B --> B2["SHARD_GRAD_OP: Less communication"]
    B --> B3["NO_SHARD: Like regular DDP"]
    B --> B4["HYBRID_SHARD: FSDP within node, DDP across nodes"]
    
    C --> C1["mixed_precision: True/False"]
    C --> C2["use_fp16: True/False"]
    C --> C3["pure_bf16: True/False"]
    
    D --> D1["checkpoint_type"]
    D1 --> D1a["SHARDED_STATE_DICT"]
    D1 --> D1b["FULL_STATE_DICT"]
    
    E --> E1["hsdp: True/False"]
    E --> E2["sharding_group_size: int"]
    E --> E3["replica_group_size: int"]
    
    A --> F["fsdp_activation_checkpointing: True/False"]
```

Sources: [src/llama_cookbook/configs/fsdp.py:1-23](), [src/docs/multi_gpu.md:174-192]()

### Sharding Strategies Explained

The choice of sharding strategy affects memory usage and communication overhead:

| Strategy | Description | Memory Usage | Communication | Use Case |
|----------|-------------|--------------|--------------|----------|
| `FULL_SHARD` | Shards parameters, gradients, and optimizer states | Lowest | Highest | When memory is critical |
| `SHARD_GRAD_OP` | Keeps parameters after first all_gather, shards gradients and optimizer | Medium | Medium | Slower networks |
| `NO_SHARD` | Equivalent to DDP, no sharding | Highest | Lowest | Smaller models |
| `HYBRID_SHARD` | FSDP within node, DDP between nodes | Medium | Low between nodes | Multi-node with slow network |

Sources: [src/docs/multi_gpu.md:179-187]()

## Training Configuration

The main training configuration parameters are defined in [src/llama_cookbook/configs/training.py](). Key settings relevant to multi-GPU training include:

```python
enable_fsdp: bool=False      # Enable Fully Sharded Data Parallel
low_cpu_fsdp: bool=False     # Load model on rank 0 only (saves CPU memory)
use_peft: bool=False         # Enable Parameter-Efficient Fine-Tuning
peft_method: str="lora"      # PEFT method to use
quantization: str=None       # Quantization method ("4bit", "8bit")
use_fast_kernels: bool=False # Enable Flash Attention and efficient kernels
```

Sources: [src/llama_cookbook/configs/training.py:7-51]()

## Dataset Options

The Llama Cookbook supports multiple datasets for fine-tuning:

| Dataset | Description | Usage Flag |
|---------|-------------|------------|
| `samsum_dataset` | Conversation summarization | `--dataset samsum_dataset` |
| `grammar_dataset` | Grammar checking | `--dataset grammar_dataset` |
| `alpaca_dataset` | Instruction following | `--dataset alpaca_dataset` |

Example command with dataset selection:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --use_peft --peft_method lora --dataset grammar_dataset --output_dir Path/to/save/PEFT/model
```

Sources: [src/docs/multi_gpu.md:86-115]()

## Performance Monitoring and Optimization

### FLOPS Counting

To measure computational throughput during fine-tuning:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --use_peft --peft_method lora --flop_counter --flop_counter_start 3
```

The `--flop_counter` flag enables FLOPS measurement, and `--flop_counter_start` sets the step to begin counting after a warm-up period.

Sources: [src/docs/multi_gpu.md:195-198]()

### PyTorch Profiler

For detailed performance analysis:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_of_model_folder/8B --use_peft --peft_method lora --use_profiler --profiler_dir path/to/profiler/output --max_train_step 10
```

The profiler requires at least 6 training steps to complete its warm-up and recording cycle. Note that `--flop_counter` and `--use_profiler` cannot be used simultaneously.

Sources: [src/docs/multi_gpu.md:198-198](), [src/llama_cookbook/utils/train_utils.py:31-66]()

## Common Issues and Solutions

### Memory Management

CUDA memory fragmentation can lead to out-of-memory errors during checkpointing. This can be mitigated with PyTorch's memory management settings:

```python
os.environ['PYTORCH_CUDA_ALLOC_CONF']='expandable_segments:True'
```

This environment variable is available in PyTorch nightly builds and helps better manage memory fragmentation.

Sources: [src/docs/FAQ.md:30-39]()

### Mixed Grad Requirements

FSDP doesn't support mixed `requires_grad` settings within a single FSDP unit. When freezing layers, it must be done at the FSDP unit level:

```python
# Correct way to freeze layers with FSDP
freeze_transformer_layers(model, num_freeze_layers)
```

The function [freeze_transformer_layers]() properly handles this by freezing entire transformer layers.

Sources: [src/docs/FAQ.md:9-11](), [src/llama_cookbook/utils/train_utils.py:406-411]()

### Quantization Compatibility

8-bit quantization is not compatible with FSDP. When using quantization with FSDP, use 4-bit quantization instead:

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --quantization 4bit --use_peft --peft_method lora
```

Attempting to use 8-bit quantization with FSDP will result in an error message.

Sources: [src/llama_cookbook/finetuning.py:129-132]()

## The Training Process

The actual training process is implemented in the `train()` function in [src/llama_cookbook/utils/train_utils.py:69-325](). At a high level, the process follows these steps:

```mermaid
flowchart TD
    A["Initialize FSDP Model"] --> B["Set up Optimizer"]
    B --> C["Configure Gradient Scaler for FP16"]
    C --> D["Begin Training Loop"]
    
    D --> E["Forward Pass"]
    E --> F["Calculate Loss"]
    F --> G["Scale Loss & Backward Pass"]
    G --> H["Optional Gradient Clipping"]
    H --> I["Optimizer Step"]
    I --> J["Update Learning Rate"]
    
    D --> K["Validation (if enabled)"]
    D --> L["Model Checkpointing"]
    
    subgraph "Validation Process"
        K --> K1["Forward Pass on Validation Data"]
        K1 --> K2["Calculate Validation Loss"]
        K2 --> K3["Calculate Perplexity"]
    end
    
    subgraph "Checkpointing Process"
        L --> L1["Select Checkpoint Type"]
        L1 --> L2a["FULL_STATE_DICT"]
        L1 --> L2b["SHARDED_STATE_DICT"]
        L2a --> L3a["Save Full Model on Rank 0"]
        L2b --> L3b["Save Sharded Model on Each Rank"]
    end
```

Sources: [src/llama_cookbook/utils/train_utils.py:69-325]()

## Conclusion

Multi-GPU fine-tuning with FSDP provides a scalable approach to adapting large language models to specific tasks. By combining FSDP with techniques like PEFT and quantization, it's possible to fine-tune even very large models (70B+) on modest hardware setups. The flexibility of configuration options allows for optimizing the training process based on the available hardware and specific requirements of the task.

For information about dataset preparation and testing, see [Dataset Preparation and Testing](#2.3).

---

# Page: Dataset Preparation and Testing

# Dataset Preparation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)
- [src/tests/conftest.py](src/tests/conftest.py)
- [src/tests/datasets/test_custom_dataset.py](src/tests/datasets/test_custom_dataset.py)
- [src/tests/datasets/test_grammar_datasets.py](src/tests/datasets/test_grammar_datasets.py)
- [src/tests/datasets/test_samsum_datasets.py](src/tests/datasets/test_samsum_datasets.py)
- [src/tests/test_batching.py](src/tests/test_batching.py)
- [src/tests/test_chat_completion.py](src/tests/test_chat_completion.py)
- [src/tests/test_finetuning.py](src/tests/test_finetuning.py)
- [src/tests/test_finetuning_data_formatter.py](src/tests/test_finetuning_data_formatter.py)
- [src/tests/test_sampler.py](src/tests/test_sampler.py)
- [src/tests/test_train_utils.py](src/tests/test_train_utils.py)
- [src/tests/utils.py](src/tests/utils.py)

</details>



## Purpose and Scope

This document explains how to prepare datasets for fine-tuning Llama models and how to test the fine-tuning pipeline. It covers the available built-in datasets, how to create custom datasets, data processing steps, batching strategies, and testing approaches. For information about the actual fine-tuning process, see [Fine-tuning](#2), [Single-GPU Fine-tuning](#2.1), or [Multi-GPU Fine-tuning](#2.2).

## Available Datasets

The Llama Cookbook provides several built-in datasets for fine-tuning:

| Dataset | Type | Description | Source | Size |
|---------|------|-------------|--------|------|
| `samsum_dataset` | Summarization | Dialogue summarization dataset | HuggingFace (Samsung/samsum) | ~16K samples |
| `grammar_dataset` | Grammar correction | Dataset for grammar checking | JFLEG and C4 200M | ~16K samples |
| `alpaca_dataset` | Instruction-tuning | General instruction following | Stanford Alpaca | ~52K samples |
| `custom_dataset` | User-defined | Custom datasets defined by users | User provided | Varies |

Each dataset is configured in the datasets config file and can be selected using the `--dataset` parameter.

Sources: [src/docs/single_gpu.md:37-66](), [src/docs/multi_gpu.md:87-116](), [src/tests/datasets/test_grammar_datasets.py:11-17](), [src/tests/datasets/test_samsum_datasets.py:14-18]()

## Dataset Preparation Pipeline

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Dataset Loading"]
    B --> C["Preprocessing"]
    C --> D["Tokenization"]
    
    subgraph "Configuration"
        E["Dataset Config"] --> B
        F["Tokenizer Config"] --> D
        G["Training Config"] --> H
    end
    
    D --> H["Batching Strategy"]
    H -->|"Packing"| I["Packed Batches"]
    H -->|"Padding"| J["Padded Batches"]
    
    I --> K["DataLoader"]
    J --> K
    K --> L["Training Loop"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef config fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,H,I,J,K,L process;
    class E,F,G config;
```

The dataset preparation pipeline transforms raw data into batches suitable for fine-tuning. Each dataset is loaded, preprocessed, tokenized, and then batched according to the selected strategy.

Sources: [src/tests/test_batching.py:33-101](), [src/tests/datasets/test_custom_dataset.py:20-35]()

## Dataset Configuration and Loading

Datasets are defined in the datasets config file. To use a built-in dataset, you simply need to specify the dataset name when running the fine-tuning script:

```bash
python -m llama_cookbook.finetuning --dataset samsum_dataset ...
```

For custom datasets, you need to:

1. Create a Python file that implements a dataset loading function
2. Specify the file path and optional function name using the `--custom_dataset.file` parameter

The system will load and preprocess the dataset, applying the appropriate tokenization for the model you're using.

Sources: [src/tests/datasets/test_custom_dataset.py:52-56](), [src/docs/single_gpu.md:49-64]()

## Tokenization and Processing

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenizer"]
    B --> C["Tokenized IDs"]
    C --> D["Format for Model"]
    
    subgraph "Model-specific Format"
        D --> E["Llama 2 Format"]
        D --> F["Llama 3 Format"]
        
        E --> G["[INST] Input [/INST] Output"]
        F --> H["<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\nInput<|eot_id|>..."]
    end
    
    subgraph "Generate Training Batch"
        I["input_ids"]
        J["attention_mask"]
        K["labels"]
    end
    
    D --> I
    D --> J
    D --> K
```

Different Llama models have different tokenization and formatting requirements. The system handles these differences automatically based on the model being used. For example, Llama 2 uses the `[INST]` and `[/INST]` tokens, while Llama 3 uses a different format with `<|begin_of_text|>` and other special tokens.

The testing framework ensures that the correct formatting is applied before training.

Sources: [src/tests/datasets/test_custom_dataset.py:10-18](), [src/tests/test_chat_completion.py:17-46]()

## Batching Strategies

The Llama Cookbook supports two main batching strategies:

### Padding Strategy

```mermaid
graph TD
    subgraph "Input Sequences"
        A1["Sequence 1 (length=12)"]
        A2["Sequence 2 (length=8)"]
        A3["Sequence 3 (length=15)"]
    end
    
    subgraph "Padding Strategy"
        B1["Sequence 1 + 3 pad tokens"]
        B2["Sequence 2 + 7 pad tokens"]
        B3["Sequence 3 + 0 pad tokens"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C["Batch with padding"]
    B2 --> C
    B3 --> C
    
    C --> D["LengthBasedBatchSampler"]
```

With padding, sequences of different lengths are padded to match the length of the longest sequence in the batch. The `LengthBasedBatchSampler` helps group sequences of similar lengths to minimize padding.

### Packing Strategy

```mermaid
graph TD
    subgraph "Input Sequences"
        A1["Sequence 1 (length=1200)"]
        A2["Sequence 2 (length=800)"]
        A3["Sequence 3 (length=900)"]
        A4["Sequence 4 (length=1100)"]
    end
    
    subgraph "Packing Strategy"
        B1["Sequence 1 + Sequence 2 = 2000"]
        B2["Sequence 3 + Sequence 4 = 2000"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    A4 --> B2
    
    B1 --> C["Batch 1 (context_length=2000)"]
    B2 --> C["Batch 1 (context_length=2000)"]
```

With packing, multiple sequences are packed into a single context window to maximize utilization of the available context length. This is more efficient but requires careful handling of attention masks and labels.

Sources: [src/tests/test_batching.py:42-75](), [src/tests/test_finetuning.py:223-272](), [src/tests/test_sampler.py:15-87]()

## Testing Framework

The Llama Cookbook includes a comprehensive testing framework to validate dataset preparation and the fine-tuning pipeline.

```mermaid
flowchart TD
    A["Test Dataset Loading"] --> B["Test Tokenization"]
    B --> C["Test Batching"]
    C --> D["Test Fine-tuning Pipeline"]
    
    subgraph "Test Dataset Loading"
        E["test_samsum_dataset"]
        F["test_grammar_dataset"]
        G["test_custom_dataset"]
    end
    
    subgraph "Test Batching"
        H["test_packing"]
        I["test_distributed_packing"]
        J["test_batch_sampler"]
    end
    
    subgraph "Test Fine-tuning"
        K["test_finetuning"]
        L["test_finetuning_peft"]
        M["test_weight_decay"]
    end
    
    A --> E
    A --> F
    A --> G
    
    C --> H
    C --> I
    C --> J
    
    D --> K
    D --> L
    D --> M
```

The tests ensure that:
1. Datasets are loaded correctly
2. Tokenization is applied properly for each model type
3. Batching strategies work as expected
4. The end-to-end fine-tuning pipeline functions correctly

Sources: [src/tests/datasets/test_custom_dataset.py:37-95](), [src/tests/datasets/test_grammar_datasets.py:10-59](), [src/tests/datasets/test_samsum_datasets.py:20-83](), [src/tests/test_batching.py:14-187]()

## Custom Dataset Creation

To create a custom dataset for fine-tuning, you need to create a Python file with a function that returns the dataset in the expected format.

### Custom Dataset Format

The dataset should be a list of dictionaries with the following keys:
- `input_ids`: Tokenized input sequence
- `attention_mask`: Mask indicating which tokens should be attended to
- `labels`: Target output sequence for training

You can define your own custom dataset loader by:

1. Creating a Python file with a dataset loading function
2. Specifying the file path and function name when running fine-tuning

```mermaid
flowchart LR
    A["Custom Dataset File\nmy_dataset.py"] --> B["Dataset Loading Function\nget_dataset()"]
    B --> C["List of Examples"]
    C --> D["Tokenization"]
    D --> E["Dataset for Fine-tuning"]
    
    F["Fine-tuning Script"] -->|"--dataset custom_dataset\n--custom_dataset.file my_dataset.py\n--custom_dataset.train_split train"| G["Custom Dataset Loader"]
    G --> B
```

The test suite includes tests for custom dataset loading to ensure proper integration with the fine-tuning pipeline.

Sources: [src/tests/datasets/test_custom_dataset.py:94-149](), [src/docs/FAQ.md:17-19]()

## Distributed Data Loading

For multi-GPU fine-tuning, the system uses a distributed data sampler to shard the dataset across GPUs:

```mermaid
flowchart TD
    A["Dataset"] --> B["DistributedLengthBasedBatchSampler"]
    
    B --> C["GPU 0 Batches"]
    B --> D["GPU 1 Batches"]
    B --> E["GPU 2 Batches"]
    B --> F["GPU 3 Batches"]
    
    C --> G["DataLoader 0"]
    D --> H["DataLoader 1"]
    E --> I["DataLoader 2"]
    F --> J["DataLoader 3"]
    
    G --> K["Process 0"]
    H --> L["Process 1"]
    I --> M["Process 2"]
    J --> N["Process 3"]
```

The distributed sampler ensures that:
1. Each GPU processes a distinct subset of the data
2. All examples are used exactly once per epoch
3. Batches are appropriately grouped by length for efficiency

Sources: [src/tests/test_batching.py:119-187](), [src/tests/test_sampler.py:64-87]()

## Best Practices for Dataset Preparation

When preparing datasets for fine-tuning Llama models, consider the following best practices:

1. **Balance your dataset**: Ensure your dataset is balanced across the tasks you want the model to learn
2. **Format consistency**: Use the correct instruction format for the model you're fine-tuning
3. **Batching strategy selection**:
   - Use padding for datasets with short sequences or when debugging
   - Use packing for efficiency with longer sequences to maximize GPU utilization
4. **Test your dataset**: Use the testing utilities to validate your dataset before starting long fine-tuning runs
5. **Sample size considerations**: 
   - For small models and simple tasks, a few thousand examples may be sufficient
   - For more complex tasks, tens of thousands of examples may be needed

Sources: [src/docs/single_gpu.md:37-66](), [src/docs/multi_gpu.md:87-116]()

## Troubleshooting

If you encounter issues with dataset preparation or testing, check the following:

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Missing dataset | Dataset not downloaded/available | Check the dataset source and download instructions |
| Tokenization error | Incompatible tokenizer version | Ensure you're using the correct version of transformers (>=4.45.1) |
| Out of memory | Batch size too large | Reduce batch size or use gradient accumulation |
| Slow data loading | Inefficient batching | Use packing strategy and length-based sampling |
| Distributed data inconsistency | Incorrect sampler configuration | Check rank and world size configuration |

The test suite in the repository can help diagnose many common issues.

Sources: [src/README.md:61-74](), [src/tests/conftest.py:8-70]()

## Conclusion

Proper dataset preparation is crucial for effective fine-tuning of Llama models. The Llama Cookbook provides a flexible framework for loading, processing, and batching datasets, along with a comprehensive testing system to ensure correctness. Whether you're using built-in datasets or creating custom ones, following the guidelines in this document will help you achieve better fine-tuning results.

For more specific information on the fine-tuning process itself, refer to the [Fine-tuning](#2), [Single-GPU Fine-tuning](#2.1), or [Multi-GPU Fine-tuning](#2.2) documentation pages.

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [README.md](README.md)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)

</details>



This page provides an overview of inference capabilities available within the Llama Cookbook repository. Inference refers to the process of using trained Llama models to generate outputs from inputs. This document covers both text-only and multi-modal inference options, along with available deployment approaches. For fine-tuning Llama models, see [Fine-tuning](#2).

## Inference System Overview

The Llama Cookbook provides support for running inference with various Llama model variants across different deployment scenarios. The inference system is designed to accommodate text-only models (such as Llama 3, Llama 3.1, and Llama 4 Scout) as well as multi-modal models (such as Llama 3.2 Vision).

```mermaid
graph TD
    A["Inference System"] --> B["Text-only Inference"]
    A --> C["Multi-modal Inference"]
    
    B --> D["Model Types"]
    D --> D1["Llama 3"]
    D --> D2["Llama 3.1"]
    D --> D3["Llama 4 Scout"]
    
    C --> E["Model Types"] 
    E --> E1["Llama 3.2 Vision"]
    
    B --> F["Deployment Options"]
    C --> F
    F --> F1["Local Inference"]
    F --> F2["vLLM Integration"]
    F --> F3["TGI Integration"]
    F --> F4["Cloud APIs"]
    
    B --> G["Applications"]
    C --> G
    G --> G1["Chatbots"]
    G --> G2["RAG Systems"]
    G --> G3["Code Generation"]
    G --> G4["Safety/Guardrails"]
```

Sources: [README.md:5-19]()

## Text Inference

Text inference involves processing text-only prompts using Llama models to generate text completions. The Llama Cookbook supports inference with various text models including Llama 3, Llama 3.1, and the new Llama 4 Scout model.

Key capabilities include:
- Single-turn and multi-turn conversations
- Prompt engineering with specific templates
- Structured outputs (JSON, code, etc.)
- System prompts for controlling model behavior

## Multi-modal Inference

Multi-modal inference allows processing of both text and image inputs. The primary multi-modal model supported is Llama 3.2 Vision, which can analyze images and respond to questions or instructions about the image content.

```mermaid
graph LR
    A["Multi-modal Inference Process"] --> B["Input Processing"]
    B --> B1["Image Processing"]
    B --> B2["Text Prompt Processing"]
    
    B1 --> C["Model Input Preparation"]
    B2 --> C
    
    C --> D["MllamaProcessor.apply_chat_template()"]
    D --> E["Model Inference"]
    E --> F["Response Decoding"]
    
    subgraph "In-code Implementation"
        G["process_image()"] --> H["generate_text_from_image()"]
        H --> I["model.generate()"]
        I --> J["processor.decode()"]
    end
```

The multi-modal inference pipeline handles:
1. Image preprocessing (resizing, normalization)
2. Text prompt formatting according to model requirements
3. Combining image and text inputs in the required format
4. Generating text responses based on both inputs

The repository includes a script for multi-modal inference that supports both command-line usage and a Gradio web interface:

```python
# Example from multi_modal_infer.py
def generate_text_from_image(model, processor, image, prompt_text, temperature, top_p):
    conversation = [
        {
            "role": "user",
            "content": [{"type": "image"}, {"type": "text", "text": prompt_text}],
        }
    ]
    prompt = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
    inputs = processor(image, prompt, text_kwargs={"add_special_tokens": False}, return_tensors="pt").to(device)
    output = model.generate(**inputs, temperature=temperature, top_p=top_p, max_new_tokens=MAX_OUTPUT_TOKENS)
    return processor.decode(output[0])[len(prompt):]
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:64-94]()

### Multi-modal Data Formats

For multi-modal models like Llama 3.2 Vision, inputs are structured in a specific format that combines images and text. The conversation format follows this structure:

```
[
    {
        "role": "user",
        "content": [
            {"type": "image"},
            {"type": "text", "text": "What's in this image?"}
        ]
    }
]
```

The special token `<|image|>` is used to represent the image in the model's input sequence. This token is handled by the processor which embeds the image data appropriately for the model.

Sources: [README.md:37-38](), [getting-started/inference/local_inference/multi_modal_infer.py:77-83]()

## Deployment Options

The Llama Cookbook provides several deployment paths for inference:

```mermaid
graph TD
    A["Deployment Options"] --> B["Local Inference"]
    A --> C["Server-based Inference"]
    A --> D["Cloud APIs"]
    
    B --> B1["Direct Torch Inference"]
    B --> B2["Quantized Models"]
    
    C --> C1["vLLM"]
    C --> C2["Text Generation Inference (TGI)"]
    
    D --> D1["Together AI"]
    D --> D2["Azure AI"]
    D --> D3["Other Providers"]
    
    subgraph "Performance Considerations"
        E["Memory Requirements"]
        F["Throughput"]
        G["Latency"]
        H["Hardware Acceleration"]
    end
```

### Local Inference

Local inference involves running the model directly on local hardware, which is suitable for experimentation and development. The repository provides examples for local inference with both text-only and multi-modal models.

For multi-modal models, the local inference implementation requires:
- A GPU with sufficient VRAM (typically 16GB+ for smaller models)
- Installation of required dependencies
- Hugging Face authentication for model downloads

The local inference implementation uses the Hugging Face Transformers library with Accelerate for device placement optimization:

```python
# Initialize accelerator
accelerator = Accelerator()
device = accelerator.device

# Load model and processor
model = MllamaForConditionalGeneration.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,
    use_safetensors=True,
    device_map=device,
    token=hf_token,
)
processor = MllamaProcessor.from_pretrained(
    model_name, token=hf_token, use_safetensors=True
)
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:13-52]()

### Server-based Inference

For production deployments, server-based inference options provide better performance and scalability:

1. **vLLM Integration**: Optimized for throughput using PagedAttention for efficient memory usage
2. **Text Generation Inference (TGI)**: Deployment-ready inference server with HTTP/gRPC endpoints

These options provide:
- Higher throughput via batching and optimized kernels
- Lower memory usage through optimized attention mechanisms
- Scalable deployments suitable for production

## Inference with Fine-tuned Models

The Llama Cookbook also supports inference with fine-tuned models, including those using Parameter-Efficient Fine-Tuning (PEFT) methods like LoRA. The multi-modal inference script demonstrates loading a LoRA adapter:

```python
if finetuning_path and os.path.exists(finetuning_path):
    print(f"Loading LoRA adapter from '{finetuning_path}'...")
    model = PeftModel.from_pretrained(
        model, finetuning_path, is_adapter=True, torch_dtype=torch.bfloat16
    )
    print("LoRA adapter merged successfully")
```

This allows specialized models to be deployed using the same inference pipeline, benefiting from task-specific fine-tuning while maintaining the general capabilities of the base model.

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:54-59]()

## Performance Considerations

When implementing inference with Llama models, several performance factors should be considered:

| Factor | Description | Impact |
|--------|-------------|--------|
| Model Size | Number of parameters (7B to 70B+) | Memory usage, inference speed |
| Precision | FP16, BF16, INT8/4 (quantized) | Memory usage vs accuracy tradeoff |
| Batch Size | Number of concurrent requests | Throughput vs latency tradeoff |
| Context Length | Maximum sequence length | Memory usage, processing time |
| Hardware | CPU, GPU, specialized accelerators | Overall performance and scaling |

Quantization and optimized serving solutions like vLLM can significantly improve inference performance, especially for resource-constrained environments.

## See Also

- [Local Inference](#3.1) - Detailed guide for running inference locally
- [Multi-modal Inference](#3.2) - Working with multi-modal models like Llama 3.2 Vision
- [Deployment Options](#3.3) - Various deployment methods including vLLM, TGI, and API integrations
- [Fine-tuning](#2) - Overview of fine-tuning capabilities

---

# Page: Local Inference

# Local Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [3p-integrations/modal/many-llamas-human-eval/README.md](3p-integrations/modal/many-llamas-human-eval/README.md)
- [UPDATES.md](UPDATES.md)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)

</details>



This document provides a comprehensive guide for running Llama models directly on your local machine or infrastructure. It covers the setup, configuration, and execution of various Llama models for inference without requiring cloud APIs or external services.

For information about deploying Llama models using specialized inference servers, see [Deployment Options](#3.3). For specific details about multi-modal capabilities, see [Multi-modal Inference](#3.2).

## System Architecture

Local inference in the Llama Cookbook involves several interconnected components that manage model loading, input processing, generation, and device optimization.

```mermaid
graph TD
    A["Local Inference System"] --> B["Model Loading"]
    A --> C["Input Processing"]
    A --> D["Generation Pipeline"]
    A --> E["Device Optimization"]
    
    B --> B1["Hugging Face Integration"]
    B --> B2["Model Weights Loading"]
    B --> B3["PEFT Adapter Support"]
    
    C --> C1["Text Tokenization"]
    C --> C2["Image Processing"]
    C --> C3["Multi-turn Conversations"]
    
    D --> D1["Parameter Control"]
    D --> D2["Batch Processing"]
    D --> D3["Output Decoding"]
    
    E --> E1["CUDA/CPU/MPS Support"]
    E --> E2["Quantization Options"]
    E --> E3["Memory Management"]
```

**Local Inference Architecture**

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:39-62]()

## Supported Models

The local inference system supports a variety of Llama models across different capabilities and sizes:

| Model Family | Variants | Parameters | Type | Use Cases |
|--------------|----------|------------|------|-----------|
| Llama 3 | Instruct | 8B, 70B | Text-only | General-purpose text generation |
| Llama 3.1 | Instruct | 8B, 70B, 405B | Text-only | Enhanced reasoning and instructions |
| Llama 3.2 | Vision | 11B | Multi-modal | Image understanding and description |
| Llama 4 | Scout | Various | Text-only | Advanced text generation with MoE |

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:18]()

## Key Components and Data Flow

The following diagram illustrates the inference process flow from input preparation to final output generation:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Tokenizer as "Processor/Tokenizer"
    participant Model as "MllamaForConditionalGeneration"
    participant Accelerator as "Accelerator (CUDA/CPU)"
    
    User->>Tokenizer: 1. Prepare input (text/image)
    Note over Tokenizer: For text models: AutoTokenizer<br/>For vision models: MllamaProcessor
    Tokenizer->>Model: 2. Tokenized inputs
    Model->>Accelerator: 3. Forward pass on optimized device
    Accelerator->>Model: 4. Compute generation
    Note over Model: Temperature & sampling<br/>parameters applied
    Model->>Tokenizer: 5. Token IDs
    Tokenizer->>User: 6. Decoded text response
```

**Inference Data Flow**

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:74-94]()

## Basic Usage

### Text-only Model Inference

To run inference with a text-only Llama model:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "meta-llama/Llama-3-8B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

# Prepare input
prompt = "Explain the difference between deep learning and machine learning."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# Generate output
outputs = model.generate(
    **inputs, 
    max_new_tokens=512,
    temperature=0.7,
    top_p=0.9
)

# Process response
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:74-94]()

### Multi-modal Model Inference

For running inference with a vision-capable model:

```python
import torch
from transformers import MllamaForConditionalGeneration, MllamaProcessor
from PIL import Image

# Load model and processor
model_name = "meta-llama/Llama-3.2-11B-Vision-Instruct"
processor = MllamaProcessor.from_pretrained(model_name)
model = MllamaForConditionalGeneration.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

# Prepare input
image = Image.open("example.jpg").convert("RGB")
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "image"},
            {"type": "text", "text": "What's in this image?"}
        ]
    }
]
prompt = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
inputs = processor(image, prompt, text_kwargs={"add_special_tokens": False}, return_tensors="pt").to(model.device)

# Generate output
outputs = model.generate(
    **inputs,
    temperature=0.7,
    top_p=0.9,
    max_new_tokens=512
)

# Process response
response = processor.decode(outputs[0])[len(prompt):]
print(response)
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:65-94]()

## Advanced Features

### Using LoRA Adapters with Base Models

The system supports Parameter-Efficient Fine-Tuning (PEFT) methods, including LoRA adapters:

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load base model
model_name = "meta-llama/Llama-3-8B-Instruct"
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16)

# Apply LoRA adapter
lora_path = "path/to/lora/adapter"
model = PeftModel.from_pretrained(model, lora_path, is_adapter=True)

# Continue with inference as normal
```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:54-59]()

### Interactive UI with Gradio

For interactive usage, the Llama Cookbook provides Gradio integration:

```mermaid
graph TD
    A["Gradio UI Components"] --> B["Image Upload Widget"]
    A --> C["Text Input Field"]
    A --> D["Parameter Controls"]
    A --> E["Generate Button"]
    A --> F["Chat History Display"]
    
    B --> G["Image Processing Pipeline"]
    C --> H["Prompt Construction"]
    D --> I["Generation Parameters"]
    
    G --> J["MllamaProcessor"]
    H --> J
    I --> K["Model Generation"]
    
    J --> K
    K --> L["Result Processing"]
    L --> F
```

**Gradio UI Architecture**

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:97-206]()

## Hardware Requirements and Optimization

### Model Size and Memory Requirements

| Model | Parameters | Minimum RAM | Minimum VRAM | Recommended GPU |
|-------|------------|-------------|--------------|-----------------|
| Llama 3 8B | 8 billion | 16GB | 16GB | NVIDIA RTX 3090 or better |
| Llama 3 70B | 70 billion | 64GB | 80GB | NVIDIA A100 or multiple GPUs |
| Llama 3.2 Vision 11B | 11 billion | 24GB | 24GB | NVIDIA RTX 4090 or better |

### Optimization Techniques

1. **Quantization**: Reduce precision to 8-bit or 4-bit
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       load_in_8bit=True  # Or load_in_4bit=True
   )
   ```

2. **Device Mapping**: Automatically distribute model across available devices
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       device_map="auto"
   )
   ```

3. **Input Batching**: Process multiple inputs simultaneously
   ```python
   inputs = tokenizer(["Prompt 1", "Prompt 2", "Prompt 3"], 
                     padding=True, 
                     return_tensors="pt")
   outputs = model.generate(**inputs)
   ```

4. **Token Management**: Limit context window size to reduce memory usage
   ```python
   # Truncate inputs to maximum model context size
   inputs = tokenizer(prompt, 
                     max_length=tokenizer.model_max_length,
                     truncation=True, 
                     return_tensors="pt")
   ```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:14-22](), [getting-started/inference/local_inference/multi_modal_infer.py:90-94]()

## Common Issues and Troubleshooting

### Authentication Issues

If you encounter authentication problems when downloading models:

1. Set up your Hugging Face token:
   ```python
   # Method 1: Environment variable
   os.environ["HUGGINGFACE_TOKEN"] = "your_token"
   
   # Method 2: CLI login
   # Run in terminal: huggingface-cli login
   ```

2. Check token is correctly loaded:
   ```python
   from huggingface_hub import HfFolder
   token = HfFolder.get_token()
   if not token:
       print("Token not found. Please login.")
   ```

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:23-36]()

### Memory Management

For out-of-memory errors:

1. Reduce model size or use quantization
2. Split model across multiple GPUs with `device_map="auto"`
3. Use CPU offloading for parts of the model
4. Reduce batch size or generation length
5. Free GPU cache:
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

### Performance Issues

For slow inference:

1. Use precision that matches your hardware (bfloat16 for newer GPUs)
2. Ensure proper CUDA installation and updates
3. Consider alternative deployment options for production (see [Deployment Options](#3.3))
4. Preload and keep models in memory rather than loading for each inference
5. Use efficient token batching

## Integration with External Systems

The local inference system can serve as a building block for more complex applications:

```mermaid
graph LR
    A["Local Inference"] --> B["RAG Systems"]
    A --> C["Chatbots"]
    A --> D["Multi-Modal Applications"]
    A --> E["Code Generation"]
    
    B --> F["Document Analysis"]
    B --> G["Knowledge Base QA"]
    
    C --> H["Conversational Agents"]
    C --> I["Customer Service"]
    
    D --> J["Image Understanding"]
    D --> K["Visual Question Answering"]
    
    E --> L["Code Completion"]
    E --> M["SQL Generation"]
```

**Integration Possibilities**

Sources: [getting-started/inference/local_inference/multi_modal_infer.py:1-241](), [getting-started/finetuning/datasets/ocrvqa_dataset.py:27-94]()

## Conclusion

Local inference provides a flexible foundation for developing applications with Llama models. It offers fine-grained control over the inference process, allows for custom integrations, and can be optimized for specific hardware configurations. 

For more specialized deployment options or scaling to production, refer to [Deployment Options](#3.3) and [Multi-modal Inference](#3.2) for additional capabilities.

---

# Page: Multi-modal Inference

# Multi-modal Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [getting-started/build_with_llama_4.ipynb](getting-started/build_with_llama_4.ipynb)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg](src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg)
- [src/docs/img/k1.jpg](src/docs/img/k1.jpg)
- [src/docs/img/k1_resized.jpg](src/docs/img/k1_resized.jpg)
- [src/docs/img/k2.jpg](src/docs/img/k2.jpg)
- [src/docs/img/k2_resized.jpg](src/docs/img/k2_resized.jpg)
- [src/docs/img/k3.jpg](src/docs/img/k3.jpg)

</details>



Multi-modal Inference in the Llama Cookbook refers to the capability of running inference on models that can process and understand both text and images. This page covers how to use Llama models with multi-modal capabilities, focusing on image-text understanding, processing workflows, and practical implementation examples. For information on text-only inference, see [Local Inference](#3.1). For details on specific multi-modal models, see [Llama 3.2 Vision](#5.2).

## Supported Models

The Llama Cookbook currently supports the following multi-modal models:

| Model | Type | Context Window | Capabilities |
|-------|------|---------------|--------------|
| Llama 3.2 Vision | Vision-language | Up to 10M tokens | Image understanding, reasoning, text generation |
| Llama 4 Scout | MoE with multi-modal capabilities | Up to 10M tokens | Image understanding, multilingual support |
| OCRVQA | Specialized vision-language | Varies | OCR and visual question answering |

Sources: [getting-started/build_with_llama_4.ipynb:26-40]()

## Multi-modal Inference Architecture

The following diagram illustrates the high-level architecture of multi-modal inference in the Llama ecosystem:

```mermaid
graph TD
    subgraph "Input Processing"
        A["Text Input"] --> C["Text Tokenization"]
        B["Image Input"] --> D["Image Processing"]
        D --> E["Image Embedding"]
    end

    subgraph "Multi-Modal Model"
        C --> F["LlamaMultiModalModel"]
        E --> F
        F --> G["Text Generation"]
    end

    subgraph "Output Processing"
        G --> H["Response Formatting"]
        H --> I["Final Output"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [getting-started/build_with_llama_4.ipynb:136-146]()

## Model Loading and Setup

To use multi-modal models, you'll need substantial GPU resources. The recommended setup is:

- At least 4 GPUs with ≥ 80GB each for full models
- Latest versions of `vllm` for faster inference
- Latest version of `transformers` for model loading

Here's how to load a multi-modal model using vLLM:

```python
from vllm import LLM, SamplingParams

# For best long context performance, set attn_temperature_tuning to True
def load_llm():
    llm = LLM(
        model="meta-llama/Llama-4-Scout-17B-16E-Instruct",
        enforce_eager=False,
        tensor_parallel_size=8,
        max_model_len=1100000,
        override_generation_config= {
            "attn_temperature_tuning": True,
        }
    )
    return llm
```

Sources: [getting-started/build_with_llama_4.ipynb:94-121]()

## Multi-modal Data Flow

The following diagram shows the detailed flow of data through the multi-modal inference system:

```mermaid
graph TD
    A["User Request"] --> B["Text Input"]
    A --> C["Image Input"]
    
    B --> D["LlamaTokenizer"]
    C --> E["ImageProcessor"]
    
    E --> F["ImageToEmbedding"]
    D --> G["TextTokens"]
    
    F --> H["VisionEncoder"]
    H --> I["ImageEmbeddings"]
    
    I --> J["MultiModalProjector"]
    G --> J
    
    J --> K["LlamaModel"]
    K --> L["TokenPredictions"]
    L --> M["ResponseDecoder"]
    M --> N["Final Response"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [getting-started/build_with_llama_4.ipynb:136-146]()

## Single Image Understanding

For basic image understanding tasks, you'll need to:

1. Load the image
2. Create a prompt that includes the image
3. Run inference on the model

The format for combining images and text depends on the specific implementation used. Here's an example using the Transformers library:

```python
from PIL import Image
from transformers import AutoProcessor, LlamaForCausalLM

# Load the model and processor
processor = AutoProcessor.from_pretrained("meta-llama/Llama-3.2-Vision-8B")
model = LlamaForCausalLM.from_pretrained("meta-llama/Llama-3.2-Vision-8B")

# Load the image
image = Image.open("path/to/image.jpg")

# Create multimodal prompt
prompt = "What can you see in this image?"
inputs = processor(prompt, image, return_tensors="pt")

# Generate response
outputs = model.generate(**inputs, max_length=300)
result = processor.decode(outputs[0], skip_special_tokens=True)
print(result)
```

Sources: [getting-started/build_with_llama_4.ipynb:136-146]()

## Multi-Image Processing

Llama multi-modal models can process multiple images in a single request. This is useful for comparisons, reasoning across images, or analyzing sequences of images.

```mermaid
graph LR
    A["User"] --> B["Multi-Image Request"]
    B --> C["Image 1"]
    B --> D["Image 2"]
    B --> E["Text Prompt"]
    
    C --> F["Image Processing"]
    D --> F
    E --> G["Text Processing"]
    
    F --> H["MultiModalLlamaModel"]
    G --> H
    
    H --> I["Response Generation"]
    I --> J["Response Text"]
    J --> A
    
    classDef default stroke:#333,stroke-width:1px;
```

When constructing prompts with multiple images, each image needs to be properly referenced in the prompt text. The exact formatting depends on the inference backend used.

Sources: [getting-started/build_with_llama_4.ipynb:136-146](), [src/docs/img/k1_resized.jpg](), [src/docs/img/k2_resized.jpg]()

## OCR and Visual Question Answering

OCRVQA (Optical Character Recognition Visual Question Answering) is a specialized capability for recognizing text in images and answering questions about it.

```mermaid
graph TD
    A["Image with Text"] --> B["OCR Module"]
    B --> C["Extracted Text"]
    A --> D["Visual Features"]
    
    C --> E["OCRVQADataCollator"]
    D --> E
    F["User Question"] --> E
    
    E --> G["Combined Features"]
    G --> H["Llama Vision Model"]
    H --> I["VQA Response"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The Llama Cookbook includes an OCRVQADataCollator that processes visual data with text recognition capabilities. This collator manages the specialized formatting needed for OCR tasks.

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py:1-10]()

## Function Calling with Image Understanding

A powerful capability of multi-modal models is combining image understanding with function calling. This allows models to interpret images and take programmatic actions based on that understanding.

```mermaid
graph TD
    A["Image Input"] --> B["Vision Encoder"]
    C["Function Definitions"] --> D["Function Parser"]
    E["User Query"] --> F["Query Processor"]
    
    B --> G["Image Understanding"]
    D --> H["Available Functions"]
    F --> I["Query Intent"]
    
    G --> J["Multimodal LLM"]
    H --> J
    I --> J
    
    J --> K["Function Call Decision"]
    K --> L["Function Arguments"]
    L --> M["Function Execution"]
    M --> N["Function Result"]
    N --> O["Final Response"]
    
    classDef default stroke:#333,stroke-width:1px;
```

This allows for workflows like:
- Analyzing a receipt image and extracting line items for a expense reporting function
- Identifying objects in images and looking up database information
- Processing diagrams and creating structured data

Sources: [getting-started/build_with_llama_4.ipynb:136-146]()

## Performance Considerations

Multi-modal inference is resource-intensive. Here are some key considerations:

| Resource | Recommendation | Notes |
|----------|---------------|-------|
| GPU Memory | ≥ 80GB per GPU | Multiple GPUs recommended |
| GPU Count | 4+ for full models | Can use fewer with quantization |
| VRAM Optimization | Use `vllm` | Provides better throughput |
| Context Length | Configure based on needs | Longer contexts require more memory |
| Batch Size | Start small and increase | Monitor GPU memory usage |

For optimal performance with long contexts, set `attn_temperature_tuning` to `True` when using vLLM:

```python
override_generation_config = {
    "attn_temperature_tuning": True,
}
```

Sources: [getting-started/build_with_llama_4.ipynb:94-121]()

## Integration with RAG Systems

Multi-modal models can be integrated with Retrieval-Augmented Generation (RAG) systems to create powerful multi-modal RAG applications. For more information on building multi-modal RAG systems, see [Multi-Modal RAG](#4.1).

```mermaid
graph TD
    A["Document with Images"] --> B["Multi-Modal Chunker"]
    B --> C["Text Chunks"]
    B --> D["Image Chunks"]
    
    C --> E["Text Embeddings"]
    D --> F["Image Embeddings"]
    
    E --> G["Vector Database"]
    F --> G
    
    H["User Query"] --> I["Query Embedding"]
    I --> J["Vector Search"]
    G --> J
    
    J --> K["Retrieved Context"]
    H --> L["Multi-Modal Prompt"]
    K --> L
    
    L --> M["Llama Vision Model"]
    M --> N["RAG Response"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [getting-started/build_with_llama_4.ipynb:136-146]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/modal/many-llamas-human-eval/README.md](3p-integrations/modal/many-llamas-human-eval/README.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [UPDATES.md](UPDATES.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)

</details>



This page documents the various methods for deploying Llama models in production environments. It covers both local and cloud-based deployment options, focusing on optimized inference servers, API integrations, and performance considerations. For information about local inference for development purposes, see [Local Inference](#3.1).

## Overview of Deployment Architectures

Llama models can be deployed through several architectures, each with different trade-offs in terms of performance, cost, and complexity.

```mermaid
flowchart TB
    User["User Application"] --> DeploymentOptions["Deployment Options"]
    DeploymentOptions --> OnPrem["On-Premises Deployment"]
    DeploymentOptions --> CloudHosted["Cloud-Hosted Solutions"]
    DeploymentOptions --> MobileEdge["Mobile/Edge Deployment"]
    
    OnPrem --> vLLM["vLLM Server"]
    OnPrem --> TGI["HuggingFace TGI"]
    OnPrem --> Direct["Direct Integration"]
    
    CloudHosted --> TogetherAI["Together AI"]
    CloudHosted --> OtherProviders["Other API Providers"]
    
    vLLM --> RegularAPI["Regular API Mode"]
    vLLM --> OpenAICompat["OpenAI Compatible Mode"]
    
    subgraph "Integration Methods"
        Direct --> PyTorch["PyTorch Direct"]
        RegularAPI --> HTTP["HTTP REST API"]
        OpenAICompat --> LangChain["LangChain Integration"]
        OpenAICompat --> OpenAISDK["OpenAI SDK Clients"]
        TGI --> REST["REST API"]
        TogetherAI --> Cloud["Cloud API"]
    end
    
    style User fill:#f9f,stroke:#333,stroke-width:1px
    style DeploymentOptions fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: 
- [3p-integrations/llama_on_prem.md:1-202]()
- [3p-integrations/togetherai/README.md:1-34]()

## On-Premises Deployment with vLLM

[vLLM](https://github.com/vllm-project/vllm) is a popular high-performance inference engine that supports Llama models, offering significant optimizations for throughput and latency compared to standard PyTorch inference.

### Setting Up vLLM with Llama

To deploy Llama models with vLLM, you'll need to:

1. Install vLLM:
   ```bash
   pip install vllm
   ```

2. Log in to Hugging Face (for accessing Llama models):
   ```bash
   huggingface-cli login
   ```

3. Start the vLLM server using one of two approaches:

#### General API Server

This option provides a simplified API for direct integration:

```bash
python -m vllm.entrypoints.api_server --host 0.0.0.0 --port 5000 --model meta-llama/Meta-Llama-3.1-8B-Instruct
```

The server can then be queried with curl:

```bash
curl http://localhost:5000/generate -d '{
        "prompt": "Who wrote the book Innovators dilemma?",
        "max_tokens": 300,
        "temperature": 0
    }'
```

#### OpenAI-Compatible Server

This option provides a drop-in replacement for OpenAI API clients:

```bash
python -m vllm.entrypoints.openai.api_server --host 0.0.0.0 --port 5000 --model meta-llama/Meta-Llama-3.1-8B-Instruct
```

Query using the OpenAI format:

```bash
curl http://localhost:5000/v1/completions -H "Content-Type: application/json" -d '{
        "model": "meta-llama/Meta-Llama-3.1-8B-Instruct",
        "prompt": "Who wrote the book Innovators dilemma?",
        "max_tokens": 300,
        "temperature": 0
    }'
```

### Multi-GPU Support in vLLM

vLLM supports tensor parallelism for distributing model computation across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Server Configuration"
        CLI["vLLM CLI Options"] --> TP["--tensor-parallel-size N"]
        CLI --> Model["--model meta-llama/..."]
        CLI --> Host["--host 0.0.0.0"]
        CLI --> Port["--port 5000"]
    end
    
    TP --> GPU["GPU Distribution"]
    
    subgraph "GPU Distribution Options"
        GPU --> SingleGPU["Single GPU: TP=1"]
        GPU --> MultiGPU["Multi GPU: TP>1"]
        GPU --> ReplicatedMultiGPU["Multiple Model Replicas:\nCUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Client Applications"
        Client["HTTP Client"] --> |"Query"| Endpoint["vLLM Endpoint"]
        Endpoint --> |"Response"| Client
    end
```

For multi-GPU setups:
- Use `--tensor-parallel-size` to distribute a single model across multiple GPUs
- Use environment variables like `CUDA_VISIBLE_DEVICES=0` to run multiple models on separate GPUs at different ports

Sources:
- [3p-integrations/llama_on_prem.md:15-80]()
- [3p-integrations/crusoe/vllm-fp8/README.md:39-48]()

## Hugging Face Text Generation Inference (TGI)

Hugging Face's [Text Generation Inference](https://github.com/huggingface/text-generation-inference) (TGI) is another high-performance inference server option for deploying Llama models.

### Deploying with TGI

The easiest way to deploy TGI is using Docker:

1. Set required environment variables:
```bash
model=meta-llama/Meta-Llama-3.1-8B-Instruct
volume=$PWD/data
token=<your_hugging_face_access_token>
```

2. Run the TGI container:
```bash
docker run --gpus all --shm-size 1g -e HUGGING_FACE_HUB_TOKEN=$token -p 8080:80 -v $volume:/data ghcr.io/huggingface/text-generation-inference:2.0 --model-id $model
```

3. Query the TGI server:
```bash
curl 127.0.0.1:8080/generate -X POST -H 'Content-Type: application/json' -d '{
        "inputs": "Who wrote the book innovators dilemma?",
        "parameters": {
            "max_new_tokens":200
        }
    }'
```

TGI also supports streaming responses:
```bash
curl 127.0.0.1:8080/generate_stream -X POST -H 'Content-Type: application/json' -d '{
        "inputs": "Who wrote the book innovators dilemma?",
        "parameters": {
            "max_new_tokens":200
        }
    }'
```

Sources:
- [3p-integrations/llama_on_prem.md:134-169]()
- [3p-integrations/tgi/README.md:1-43]()

## Cloud-Hosted Deployment Options

### Together AI

[Together AI](https://www.together.ai/) offers a managed platform for deploying Llama models without managing infrastructure.

```mermaid
flowchart TD
    subgraph "Together AI Integration"
        TogetherAPI["Together AI API"]
        TogetherModels["Llama Models"]
        TogetherAPI --> TogetherModels
    end
    
    subgraph "Integration Methods"
        DirectAPI["Direct API Calls"]
        LangChainIntegration["LangChain Integration"]
        TogetherAPI --> DirectAPI
        TogetherAPI --> LangChainIntegration
    end
    
    subgraph "Example Applications"
        MultiModalRAG["MultiModal RAG"]
        ContextualRAG["Contextual RAG"]
        PDFToPodcast["PDF to Podcast"]
        KnowledgeGraphs["Knowledge Graphs"]
        TextExtraction["Text Extraction from Images"]
        TextRAG["Text RAG"]
    end
    
    LangChainIntegration --> MultiModalRAG
    LangChainIntegration --> ContextualRAG
    LangChainIntegration --> PDFToPodcast
    LangChainIntegration --> KnowledgeGraphs
    LangChainIntegration --> TextExtraction
    LangChainIntegration --> TextRAG
```

To use Together AI:

1. Sign up for an API key at [Together AI](https://api.together.ai/signin)
2. Install required libraries:
   ```bash
   pip install langchain-together
   ```
3. Initialize the client:
   ```python
   import os
   from langchain_together import ChatTogether
   
   os.environ['TOGETHER_API_KEY'] = 'your_api_key'
   
   llm = ChatTogether(
       model="meta-llama/Llama-3.3-70B-Instruct-Turbo",
       temperature=0,
   )
   ```

Together AI offers several cookbooks for building applications with Llama models:
- MultiModal RAG
- Contextual RAG
- PDF to podcast generation
- Knowledge graph generation
- Structured text extraction from images
- Text-based RAG

Sources:
- [3p-integrations/togetherai/README.md:1-34]()
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:29-42]()
- [end-to-end-use-cases/Multi-Modal-RAG/README.md:13-16]()

## Integrating with LangChain

[LangChain](https://www.langchain.com/) provides a consistent interface for working with different deployment options. It supports:

### vLLM Integration

```python
from langchain.llms import VLLMOpenAI

llm = VLLMOpenAI(
    openai_api_key="EMPTY",
    openai_api_base="http://<vllm_server_ip_address>:5000/v1",
    model_name="meta-llama/Meta-Llama-3.1-8B-Instruct",
)

print(llm("Who wrote the book godfather?"))
```

### TGI Integration

```python
from langchain_community.llms import HuggingFaceTextGenInference

llm = HuggingFaceTextGenInference(
    inference_server_url="http://<tgi_server_ip_address>:8080/",
    max_new_tokens=512,
    top_k=10,
    top_p=0.95,
    typical_p=0.95,
    temperature=0.01,
    repetition_penalty=1.03,
)

llm("What wrote the book innovators dilemma?")
```

Sources:
- [3p-integrations/llama_on_prem.md:103-130]()
- [3p-integrations/llama_on_prem.md:172-202]()
- [3p-integrations/langchain/README.md:1-43]()

## Performance Considerations and Optimizations

When deploying Llama models, several optimizations can improve performance:

### 1. Quantization

Quantizing models from FP16 to INT8 or FP8 can significantly reduce memory requirements and improve throughput with minimal impact on quality.

Example with FP8 quantization using `llmcompressor`:
```bash
pip install llmcompressor
python convert_hf_to_fp8.py NousResearch/Hermes-3-Llama-3.1-70B
```

### 2. Tensor Parallelism vs. Model Replication

Two primary strategies for multi-GPU deployment:

- **Tensor Parallelism**: Split a single model across multiple GPUs (using `--tensor-parallel-size` in vLLM)
- **Model Replication**: Run multiple replicas of a smaller model on separate GPUs (using `CUDA_VISIBLE_DEVICES`)

```mermaid
flowchart LR
    subgraph "Deployment Strategies"
        TP["Tensor Parallelism"] 
        MR["Model Replication"]
    end
    
    subgraph "Tensor Parallelism"
        TP --> TP_Adv["Advantages"]
        TP --> TP_Dis["Disadvantages"]
        TP_Adv --> TP_Adv1["Can run larger models"]
        TP_Adv --> TP_Adv2["Lower per-instance memory"]
        TP_Dis --> TP_Dis1["Communication overhead"]
        TP_Dis --> TP_Dis2["Lower throughput"]
    end
    
    subgraph "Model Replication"
        MR --> MR_Adv["Advantages"]
        MR --> MR_Dis["Disadvantages"]
        MR_Adv --> MR_Adv1["Higher throughput"]
        MR_Adv --> MR_Adv2["Simple load balancing"]
        MR_Dis --> MR_Dis1["Limited by GPU memory"]
        MR_Dis --> MR_Dis2["Multiple model instances"]
    end
    
    subgraph "Performance Metrics"
        TTFT["Time to First Token"]
        TPOT["Time per Output Token"]
        QPS["Queries per Second"]
    end
```

### 3. Impact of Model Size and Hardware

Benchmarks show that:
- FP8 models can reduce memory requirements by ~50% over FP16
- For larger models (70B), tensor parallelism across multiple GPUs is required
- Smaller models (8B and below) can run on a single consumer-grade GPU

Sources:
- [3p-integrations/crusoe/vllm-fp8/README.md:67-83]()
- [3p-integrations/modal/many-llamas-human-eval/README.md:30-72]()

## Conclusion

The choice of deployment option depends on your specific requirements:

| Deployment Option | Advantages | Considerations |
|-------------------|------------|----------------|
| vLLM | High throughput, tensor parallelism, OpenAI compatibility | Requires GPU setup |
| TGI | Easy Docker deployment, streaming support | May have lower throughput than vLLM |
| Together AI | No infrastructure management, easy setup | Cost for API usage, internet dependency |
| Multi-GPU vLLM | Can handle larger models, higher throughput | More complex setup, higher hardware cost |
| Quantized Models | Lower memory footprint, faster inference | Slight quality degradation possible |

For most production use cases, either vLLM, TGI, or a cloud provider like Together AI offers the best combination of performance and ease of use. For specialized applications requiring higher throughput or lower cost, multi-GPU vLLM with quantized models provides excellent performance.

Sources:
- [3p-integrations/llama_on_prem.md:1-202]()
- [3p-integrations/togetherai/README.md:1-34]()
- [3p-integrations/crusoe/vllm-fp8/README.md:67-83]()

---

# Page: End-to-End Use Cases

# End-to-End Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)

</details>



This page provides an overview of complete, production-ready applications built with Llama models in the cookbook. Unlike the introductory examples in the [Getting Started](#1.2) section that focus on individual techniques, these use cases demonstrate how to combine multiple capabilities to create functional applications that solve real-world problems.

Each application includes all necessary components from data preparation to deployment, demonstrating the entire workflow required to build a successful Llama-powered solution. These examples serve as reference implementations that developers can adapt for their own needs.

## Overview of End-to-End Use Cases

The Llama Cookbook provides several production-ready applications showcasing different capabilities:

| Use Case | Description | Key Features |
|----------|-------------|-------------|
| Multi-Modal RAG | Image labeling and recommendation system using vision models | Image captioning, vector DB integration, visual search |
| RAFT Chatbot | Domain-specific chatbot using Retrieval Augmented Fine Tuning | Document relevance learning, hallucination reduction |
| Text-to-SQL/Code | Natural language querying of structured data | Database schema understanding, SQL generation |
| NotebookLlama | PDF-to-podcast conversion workflow | Multi-model pipeline, text-to-speech integration |
| Commercial Chatbots | Integration with WhatsApp and Messenger | Business API integration, webhook configuration |
| GitHub Triage | Automated analysis of repository issues | Issue categorization, insight generation |
| Multilingual Extensions | Techniques for adapting Llama to new languages | Tokenizer extension, pre-training methodologies |
| Benchmark Tools | Performance measurement for different deployments | Throughput testing, comparison frameworks |

```mermaid
graph TD
    subgraph "CoreCapabilities"
        Inference --> LocalInference["Local Inference"]
        Inference --> MultiModalInference["Multi-modal Inference"]
        Finetuning --> SingleGPU["Single-GPU"]
        Finetuning --> MultiGPU["Multi-GPU (FSDP)"]
        Finetuning --> PEFTMethods["PEFT Methods (LoRA, QLoRA)"]
        RAG --> VectorDBs["Vector Databases"]
        RAG --> RetrievalMethods["Retrieval Methods"]
    end

    subgraph "EndToEndUseCases"
        MultiModalRAG["Multi-Modal RAG"] --> ImageLabeling["Image Labeling"]
        MultiModalRAG --> VectorDBPipeline["Vector DB + RAG Pipeline"]
        RAFTChatbot["RAFT Chatbot"] --> DomainRAG["Domain-Specific RAG"]
        RAFTChatbot --> RAGFinetuning["Fine-tuning with RAG"]
        TextToSQL["Text-to-SQL/Code"] --> StructuredQueries["Structured Data Queries"]
        TextToSQL --> CodeGen["Code Generation"]
        NotebookLlama --> PDFProcessing["PDF Processing"]
        NotebookLlama --> PodcastGen["Podcast Generation"]
        CommercialChatbots["Commercial Chatbots"] --> WhatsApp["WhatsApp Integration"]
        CommercialChatbots --> Messenger["Messenger Integration"]
        GitHubTriage["GitHub Triage"] --> IssueAnalysis["Issue Analysis"]
        GitHubTriage --> ReportGen["Report Generation"]
        Multilingual --> LangExtension["Language Extension"]
        Benchmarks --> PerfTesting["Performance Testing"]
    end

    LocalInference --> RAFTChatbot
    LocalInference --> TextToSQL
    LocalInference --> GitHubTriage
    MultiModalInference --> MultiModalRAG
    MultiModalInference --> NotebookLlama
    SingleGPU --> RAFTChatbot
    MultiGPU --> Multilingual
    PEFTMethods --> RAFTChatbot
    VectorDBs --> MultiModalRAG
    VectorDBs --> RAFTChatbot
    RetrievalMethods --> MultiModalRAG
    RetrievalMethods --> RAFTChatbot
```

Sources:
- [end-to-end-use-cases/README.md]()
- [getting-started/README.md]()

## Key End-to-End Applications

### Multi-Modal RAG

The Multi-Modal RAG application demonstrates building a complete retrieval-augmented generation system using Llama 3.2 Vision models. This application processes, labels, and retrieves images based on their content, particularly focused on clothing items.

#### Workflow Overview:

```mermaid
graph TD
    RawImages["Raw Image Dataset"] --> DataLabeling["Data Labeling (Llama-3.2-11B-Vision)"]
    DataLabeling --> DataCleaning["Data Cleaning & Preparation"]
    DataCleaning --> VectorDBCreation["Vector Database Creation"]
    VectorDBCreation --> RAGPipeline["RAG Pipeline Setup"]
    RAGPipeline --> UserInterface["Gradio UI"]
    
    subgraph "ModelComponents"
        VisionModel["Llama-3.2-11B-Vision-Instruct Model"]
        EmbeddingModel["BAAI/bge-large-en-v1.5"]
        VectorDB["LanceDB for Vector Storage"]
    end
    
    VisionModel --> DataLabeling
    VisionModel --> RAGPipeline
    EmbeddingModel --> VectorDBCreation
    VectorDB --> VectorDBCreation
    VectorDB --> RAGPipeline
```

The implementation consists of three main phases:

1. **Data Labeling**: The Llama 3.2 Vision model analyzes approximately 5,000 clothing images, generating detailed descriptions and categorizations for each item.

2. **Data Cleaning**: After labeling, the data is cleaned and processed to ensure consistency in categorization and to prepare it for vector database storage.

3. **RAG Pipeline**: The system builds a vector database using the processed data and implements a retrieval pipeline that can suggest complementary clothing items based on an uploaded image.

The final application allows users to:
- Upload clothing images
- Receive detailed descriptions from the Llama 3.2 Vision model
- Retrieve complementary clothing items based on the description
- Have interactive conversations about the recommendations

This end-to-end example showcases both the vision capabilities of Llama 3.2 and practical RAG implementation for e-commerce applications.

Sources:
- [end-to-end-use-cases/Multi-Modal-RAG/README.md]()
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb]()

### RAFT Chatbot

The RAFT (Retrieval Augmented Fine Tuning) Chatbot demonstrates a sophisticated approach to building domain-specific chatbots that can accurately answer questions about custom domain text data while minimizing hallucinations.

```mermaid
graph TD
    DomainDocs["Domain Documents"] --> TextChunking["Text Chunking"]
    TextChunking --> QuestionGen["Question Generation"]
    QuestionGen --> COTAnswerGen["Chain-of-Thought Answer Generation"]
    COTAnswerGen --> DatasetCreation["Dataset Creation with Distractors"]
    DatasetCreation --> ModelFinetuning["Model Fine-tuning"]
    ModelFinetuning --> Deployment["RAFT Chatbot Deployment"]
    
    subgraph "RAFTComponents"
        QuestionGenerator["Question Generator (Llama 3 70B)"]
        AnswerGenerator["Answer Generator (Llama 3 70B)"]
        RAFTModel["RAFT Model (Llama 3 8B)"]
    end
    
    QuestionGenerator --> QuestionGen
    AnswerGenerator --> COTAnswerGen
    RAFTModel --> ModelFinetuning
    RAFTModel --> Deployment
```

RAFT differs from standard RAG by teaching the model to distinguish between:
- **Oracle documents**: Documents containing information needed to answer the question
- **Distractor documents**: Documents that don't help answer the question

The training process involves:

1. **Document Processing**: Breaking domain documents into manageable text chunks (1000 characters)
2. **Question Generation**: Using Llama 3 70B to generate relevant questions for each chunk
3. **Answer Generation**: Creating Chain-of-Thought style answers for each question
4. **Dataset Creation**: Building training samples that include both relevant documents and distractors
5. **Model Fine-tuning**: Training a Llama 3 8B model on this dataset

A key innovation in this implementation is the addition of refusal examples (5% of cases) where the model is taught to respond with "Sorry, I don't know the answer" when no relevant documents are available. This increases answer precision and reduces hallucinations.

The RAFT approach has been shown to produce more factual models compared to standard fine-tuning, which can sometimes lead to increased hallucinations when updating a model's knowledge.

Sources:
- [end-to-end-use-cases/RAFT-Chatbot/README.md]()

### Text-to-SQL and Code Generation

The Text-to-SQL application enables users to query structured data using natural language, with Llama models translating questions into valid SQL queries.

```mermaid
graph TD
    UserQuestion["User Question"] --> PromptConstruction["Prompt Construction with Schema"]
    PromptConstruction --> LlamaModel["Llama 3 Model"]
    LlamaModel --> SQLGeneration["SQL Query Generation"]
    SQLGeneration --> SQLExecution["SQL Execution"]
    SQLExecution --> ResultPresentation["Result Presentation"]
    
    subgraph "DatabaseComponents"
        SQLiteDB["SQLite Database"]
        DBSchema["Database Schema"]
    end
    
    DBSchema --> PromptConstruction
    SQLiteDB --> SQLExecution
```

The implementation follows these steps:

1. A natural language question is received from the user (e.g., "What team is Stephen Curry on?")
2. The question is combined with the database schema in a prompt
3. Llama 3 generates a SQL query that addresses the question
4. The query is executed against the database
5. Results are presented to the user

The application also handles follow-up questions by maintaining context:
- When a follow-up question is asked (e.g., "What's his salary?")
- The system provides the previous question, query, and results as context
- Llama 3 generates a new SQL query addressing the follow-up question
- This enables natural conversational interactions with databases

This implementation showcases Llama's ability to understand database structures and generate syntactically correct SQL, making structured data accessible through natural language.

Sources:
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb]()

### NotebookLlama (PDF to Podcast)

NotebookLlama demonstrates a creative workflow that converts PDF documents into engaging podcast-style audio content using a pipeline of specialized Llama models.

```mermaid
graph TD
    PDFDocument["PDF Document"] --> TextExtraction["Text Extraction & Cleaning"]
    TextExtraction --> TranscriptGen["Podcast Transcript Generation"]
    TranscriptGen --> DramaticConversion["Dramatic Conversation Conversion"]
    DramaticConversion --> AudioGeneration["Multi-Speaker Audio Generation"]
    AudioGeneration --> FinalPodcast["Final Podcast Audio"]
    
    subgraph "ModelPipeline"
        PreprocessModel["Llama-3.2-1B-Instruct"]
        TranscriptModel["Llama-3.1-70B-Instruct"]
        DramatizationModel["Llama-3.1-8B-Instruct"]
        TTSModels["Parler TTS & Bark/Suno"]
    end
    
    PreprocessModel --> TextExtraction
    TranscriptModel --> TranscriptGen
    DramatizationModel --> DramaticConversion
    TTSModels --> AudioGeneration
```

The workflow consists of four distinct steps, each handled by a specialized model:

1. **PDF Pre-processing** (Llama-3.2-1B-Instruct):
   - Extracts and cleans text from PDF documents
   - Removes encoding artifacts and formatting issues
   - Preserves the original content without summarization

2. **Transcript Generation** (Llama-3.1-70B-Instruct):
   - Converts the cleaned text into a podcast-style transcript
   - Structures content for conversational presentation
   - Creates an engaging narrative flow

3. **Dramatic Enhancement** (Llama-3.1-8B-Instruct):
   - Adds conversational elements like interruptions and reactions
   - Creates a natural dialogue between speakers
   - Formats output as a tuple of conversations for TTS processing

4. **Audio Generation** (Parler-TTS & Bark/Suno):
   - Converts the transcript into natural-sounding speech
   - Uses different voices for different speakers
   - Creates the final podcast audio

This application demonstrates an effective model pipeline architecture where each model is chosen for its specific strengths. The lightweight 1B model handles preprocessing, the powerful 70B model manages the creative transformation, and the 8B model handles conversational enhancement.

Sources:
- [end-to-end-use-cases/NotebookLlama/README.md]()

### Commercial Chatbots (WhatsApp/Messenger)

The commercial chatbot implementations demonstrate how to integrate Llama models with WhatsApp and Messenger platforms for business applications.

```mermaid
graph TD
    UserApp["User on WhatsApp/Messenger"] --> PlatformAPI["Platform API"]
    PlatformAPI --> Webhook["Webhook"]
    Webhook --> WebServer["Web Server"]
    WebServer --> LlamaModel["Llama 3 Model"]
    LlamaModel --> ResponseGen["Response Generation"]
    ResponseGen --> PlatformAPI2["Platform API"]
    PlatformAPI2 --> UserAppReturn["User on WhatsApp/Messenger"]
    
    subgraph "IntegrationComponents"
        BusinessApp["Facebook Business App"]
        WebhookConfig["Webhook Configuration"]
        APIAuth["API Authentication"]
    end
    
    BusinessApp --> PlatformAPI
    WebhookConfig --> Webhook
    APIAuth --> PlatformAPI2
```

Both WhatsApp and Messenger implementations follow a similar architecture:

1. **Business Account Setup**:
   - Creating a Facebook/Meta developer account
   - Setting up a business application
   - Adding the WhatsApp/Messenger product to the application

2. **Webhook Configuration**:
   - Creating a webhook endpoint using a service like Glitch
   - Configuring the webhook to receive message notifications
   - Setting up authentication with verify tokens

3. **Llama Integration**:
   - Developing a web server that receives messages from the webhook
   - Using LangChain to interact with a Llama 3 model (via Replicate or other providers)
   - Sending the model's responses back to the user through the platform API

4. **Deployment**:
   - Running the web server with Gunicorn for production reliability
   - Ensuring proper port configurations for external access
   - Testing the full communication flow

These implementations provide businesses with cost-effective, 24/7 customer service capabilities powered by Llama models.

Sources:
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md]()
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md]()

### GitHub Triage

The GitHub Triage tool automatically analyzes repository issues to generate insights and create comprehensive reports for repository maintainers.

```mermaid
graph TD
    GitHubAPI["GitHub API"] --> IssueFetching["Issue Fetching"]
    IssueFetching --> IssueAnalysis["Issue Analysis"]
    IssueAnalysis --> CategoryAssign["Category Assignment"]
    CategoryAssign --> ChallengeID["Challenge Identification"]
    ChallengeID --> ReportGen["Report Generation"]
    
    subgraph "LlamaTasks"
        ParseIssue["Parse Issue Content"]
        AssignCategory["Assign Category"]
        GenerateOverview["Generate Overview"]
    end
    
    ParseIssue --> IssueAnalysis
    AssignCategory --> CategoryAssign
    GenerateOverview --> ReportGen
```

The tool performs several analytical tasks:

1. **Issue Collection**: Fetches issue threads from a specified repository within a date range
2. **Annotation Generation**: Analyzes each issue to determine:
   - Category (e.g., bug, feature request, documentation)
   - Severity level
   - Component affected
   - Root cause
   - User impact

3. **Theme Categorization**: Groups issues by common themes to identify patterns
4. **Challenge Synthesis**: Identifies key challenges faced by users, along with probable causes and potential remediations
5. **Executive Summary**: Generates a high-level report with insights for improving developer experience

The implementation uses JSON-structured outputs to ensure consistent data formats and includes visualization capabilities for creating graphs of repository traffic and maintenance activity.

This tool serves as a reference implementation for using Llama in data analysis and insight generation applications.

Sources:
- [end-to-end-use-cases/github_triage/README.md]()

## Implementation Patterns and Best Practices

Several common patterns emerge across the end-to-end use cases that can guide developers in building their own Llama-powered applications:

### Model Selection and Specialization

```mermaid
graph TD
    ModelNeeds["Application Requirements"] --> ModelSelection["Model Selection"]
    ModelSelection --> LargeModels["Large Models (70B)"]
    ModelSelection --> MediumModels["Medium Models (8B)"]
    ModelSelection --> SmallModels["Small Models (1B)"]
    
    subgraph "UseCases"
        LargeModels --> ComplexReasoning["Complex Reasoning & Generation"]
        LargeModels --> HighQualityOutput["High-Quality Content Creation"]
        MediumModels --> BalancedTasks["Balanced Performance/Efficiency"]
        MediumModels --> Deployment["Production Deployment"]
        SmallModels --> SimpleTasks["Simple Text Processing"]
        SmallModels --> ResourceConstrained["Resource-Constrained Environments"]
    end
```

Many applications use different Llama models for different tasks:
- **Large models (70B)** excel at complex reasoning, creative content generation, and high-quality outputs
- **Medium models (8B)** offer a good balance of performance and efficiency for most production use cases
- **Small models (1B-3B)** handle simpler tasks efficiently and work well in resource-constrained environments

For example, NotebookLlama uses a strategic combination of 70B, 8B, and 1B models to optimize both quality and efficiency across its pipeline.

### Integration Architecture Patterns

The end-to-end applications demonstrate several approaches to Llama integration:

| Pattern | Description | Example Use Cases |
|---------|-------------|------------------|
| **API Integration** | Using LangChain, LlamaIndex, or direct API calls to cloud-hosted models | Commercial chatbots, lighter-weight applications |
| **Local Inference** | Running models on-premises for greater control and privacy | GitHub Triage, Multi-Modal RAG |
| **Pipeline Architecture** | Chaining multiple models together, each handling a specialized task | NotebookLlama, RAFT Chatbot |
| **Hybrid Systems** | Combining Llama with traditional algorithms or other ML models | Multi-Modal RAG (with vector databases) |

### Deployment Considerations

For production deployments, the examples highlight several important considerations:

1. **Serving Options**:
   - vLLM for high-throughput, multi-GPU deployments
   - Text Generation Inference (TGI) for open-source hosting
   - Commercial APIs for simplicity and scalability

2. **Scaling Strategies**:
   - Tensor parallelism for distributing large models across GPUs
   - Multiple model replicas for maximizing throughput
   - Batch processing for efficiency when real-time responses aren't required

3. **Memory Optimization**:
   - Quantization (8-bit, 4-bit) for reducing memory requirements
   - Streaming responses to improve perceived latency
   - Efficient context management to maximize throughput

4. **Application Architecture**:
   - Asynchronous processing for non-blocking operations
   - Load balancing for distributing requests across model instances
   - Caching frequently requested information to reduce model calls

By studying these patterns across the end-to-end applications, developers can build more robust and efficient Llama-powered solutions for their own use cases.

Sources:
- [3p-integrations/llama_on_prem.md]()
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md]()
- [getting-started/inference/local_inference/README.md]()

---

# Page: Multi-Modal RAG

# Multi-Modal RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)

</details>



## Purpose and Scope

This document provides a technical overview of Multi-Modal Retrieval-Augmented Generation (MM-RAG) as implemented in the Llama Cookbook repository. MM-RAG extends traditional text-based RAG systems by incorporating visual content, allowing for queries and retrievals that span both text and image modalities. This implementation specifically focuses on using Llama 3.2 Vision models to label images and perform RAG using the image caption capabilities of the model.

For information about text-only RAG implementations, see [RAG Systems](#4.0), and for specific multi-modal inference capabilities without the retrieval component, see [Multi-modal Inference](#3.2).

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:3-11]()

## System Architecture

Below is the high-level architecture of the Multi-Modal RAG system implemented in the Llama Cookbook:

```mermaid
flowchart TD
    subgraph "Image Processing"
        A["Original Images"] --> B["Llama-3.2-11B-Vision-Instruct"]
        B --> C["Image Descriptions/Labels"]
        C --> D["Clean Labels Dataset"]
    end

    subgraph "Vector Database Setup"
        D --> E["Text Embedding Creation"]
        E --> F["LanceDB VectorStore"]
    end

    subgraph "RAG Pipeline"
        G["User Query Image"] --> H["Llama-3.2-11B-Vision-Instruct"]
        H --> I["Query Image Description"]
        I --> J["Vector Search"]
        F --> J
        J --> K["Retrieved Complementary Items"]
        K --> L["Final Response"]
    end

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
    style L fill:white
```

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:31-58](), [end-to-end-use-cases/Multi-Modal-RAG/README.md:76-83]()

## Implementation Workflow

The MM-RAG implementation follows a sequence of steps from data preparation to final deployment:

```mermaid
graph LR
    A["Data Preparation"] -->|"Llama 3.2 Vision"| B["Image Labeling"]
    B --> C["Data Cleaning"]
    C --> D["Vector DB Creation"]
    D --> E["RAG Setup"]
    E --> F["Gradio Demo App"]

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

Each stage in this workflow corresponds to specific notebooks and scripts in the repository:

| Stage | Notebook/Script | Purpose |
|-------|----------------|---------|
| Data Preparation | `Part_1_Data_Preparation.ipynb` | Explore and prepare dataset for labeling |
| Image Labeling | `label_script.py` | Label images using Llama 3.2 Vision |
| Data Cleaning | `Part_2_Cleaning_Data_and_DB.ipynb` | Clean generated labels and prepare for vector DB |
| RAG Setup | `Part_3_RAG_Setup_and_Validation.ipynb` | Implement and validate the RAG pipeline |
| Demo App | `final_demo.py` | Create a Gradio application for demonstration |

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:21-27](), [end-to-end-use-cases/Multi-Modal-RAG/README.md:31-58]()

## Data Preparation and Synthetic Labeling

The first stage in building a MM-RAG system is preparing and labeling the dataset. This implementation uses a dataset of clothing images that are labeled using the image captioning capability of Llama 3.2 Vision.

### Dataset Processing

The dataset consists of approximately 5,000 clothing images. The preparation workflow involves:

1. Cleaning/removing corrupt images
2. Exploratory analysis of the existing distribution
3. Consolidating clothing categories to reduce complexity
4. Balancing the dataset by sampling for equal distribution

### Image Labeling with Llama 3.2 Vision

The Llama 3.2 11B Vision model is used to generate descriptive labels for each image. Since the model can only process one image at a time, the implementation includes a multi-GPU script for efficient labeling.

```mermaid
sequenceDiagram
    participant "Image Dataset" as I
    participant "label_script.py" as S
    participant "Llama-3.2-11B-Vision-Instruct" as L
    participant "Output Labels" as O

    I->>S: Load images
    loop For each image
        S->>L: Process image
        L->>S: Generate structured description
        S->>O: Write JSON label
    end
```

The `label_script.py` script can be executed with multiple GPUs to speed up the labeling process:

```
python scripts/label_script.py --hf_token "your_huggingface_token_here" \
    --input_path "../MM-Demo/images_compressed" \
    --output_path "../MM-Demo/output/" \
    --num_gpus N
```

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:31-58](), [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb:8-17]()

## Data Cleaning and Processing

After initial labeling, the system addresses potential issues with the AI-generated labels:

1. **Hallucinations and JSON Formatting**: The model may sometimes hallucinate category labels or produce malformed JSON
2. **Category Remapping**: Correcting and standardizing category labels
3. **Description Formatting**: Ensuring descriptions are properly formatted for database storage

This step creates a clean, balanced dataset ready for vector database creation.

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:60-68]()

## Vector Database Setup

The MM-RAG system uses LanceDB as its vector database solution. The process involves:

1. Creating text embeddings from the cleaned descriptions
2. Storing these embeddings in LanceDB
3. Setting up efficient retrieval mechanisms

This component forms the core of the retrieval system, allowing for semantic similarity searches based on image descriptions.

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:76-83]()

## RAG Pipeline Implementation

The MM-RAG pipeline consists of several key components working together:

```mermaid
graph TD
    A["User Image Upload"] --> B["Llama-3.2-11B-Vision-Instruct"]
    B --> C["Image Description"]
    C --> D["Query Formulation"]
    D --> E["Vector Search in LanceDB"]
    E --> F["Retrieved Complementary Items"]
    F --> G["Response Generation"]
    G --> H["User Interface"]

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

The pipeline operates as follows:

1. A user uploads an image (typically a clothing item)
2. The Llama 3.2 11B Vision model generates a detailed description of the image
3. The system formulates a query to find complementary items
4. A vector search retrieves the most relevant items from the database
5. The results are presented to the user, potentially with additional commentary from the model

This enables a clothing recommendation system where users can upload an image and receive suggestions for complementary items.

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:76-83](), [end-to-end-use-cases/Multi-Modal-RAG/README.md:101-105]()

## Gradio Application

The MM-RAG system is deployed as a Gradio application, providing an interactive interface for users:

```
python scripts/final_demo.py \
    --images_folder "../MM-Demo/compressed_images" \
    --csv_path "../MM-Demo/final_balanced_sample_dataset.csv" \
    --table_path "~/.lancedb" \
    --api_key "your_together_api_key" \
    --default_model "BAAI/bge-large-en-v1.5" \
    --use_existing_table 
```

The application workflow:

1. User uploads an image
2. The Llama 3.2 11B model describes the image
3. The system retrieves complementary clothing items based on the description
4. Users can continue a conversation with the model about the recommendations

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:89-97](), [end-to-end-use-cases/Multi-Modal-RAG/README.md:101-105]()

## Challenges and Considerations

When implementing MM-RAG systems, several challenges need to be addressed:

### Description Quality

The quality of image descriptions directly impacts retrieval performance. The implementation notes that sometimes descriptions begin with the title of the clothing item, which can bias retrieval toward "similar" rather than "complementary" items.

### Prompt Engineering

The effectiveness of the MM-RAG system depends heavily on prompt engineering to:
- Generate structured JSON descriptions
- Ensure accurate categorization
- Balance between detailed descriptions and retrieval-friendly text

### Scaling and Performance

When dealing with larger image datasets, considerations include:
- Multi-GPU processing for labeling
- Vector database optimization
- Retrieval latency management

Sources: [end-to-end-use-cases/Multi-Modal-RAG/README.md:99]()

## Additional MM-RAG Implementations

The Llama Cookbook also includes other MM-RAG implementations, particularly in the 3p-integrations section:

### Together AI Integration

The repository includes a notebook for multimodal RAG using Nvidia investor slides:

```
3p-integrations/togetherai/multimodal_RAG_with_nvidia_investor_slide_deck.ipynb
```

This implementation showcases MM-RAG in a financial context, demonstrating the versatility of the approach.

Sources: [3p-integrations/togetherai/README.md:13-16]()

## Related Technologies

### LangChain Integration

The MM-RAG system can be extended using LangChain for more sophisticated agent behaviors:

```mermaid
graph TD
    A["MM-RAG System"] --> B["LangChain Integration"]
    B --> C["Tool-Calling Agent"]
    B --> D["RAG Agent"]
    B --> E["Local RAG Agent"]
    
    C --> F["Web Search Tool"]
    C --> G["Image Generation Tool"]
    C --> H["Voice Tools"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

These integrations allow the MM-RAG system to:
- Access external knowledge via web searches
- Generate new images from text descriptions
- Convert text to speech for multimodal outputs

Sources: [3p-integrations/langchain/README.md:1-17]()

## Model Fine-Tuning for MM-RAG

For specialized MM-RAG applications, fine-tuning Llama 3.2 Vision models may be necessary. The repository includes instructions for fine-tuning on specific tasks like OCR VQA:

### Fine-tuning Options

Three approaches to fine-tuning are supported:

1. **Full fine-tuning with FSDP**:
   ```
   torchrun --nnodes 1 --nproc_per_node 4 recipes/quickstart/finetuning/finetuning.py --enable_fsdp --lr 1e-5 --num_epochs 3 --batch_size_training 2 --model_name meta-llama/Llama-3.2-11B-Vision-Instruct --dist_checkpoint_root_folder ./finetuned_model --dist_checkpoint_folder fine-tuned --use_fast_kernels --dataset "custom_dataset" --custom_dataset.test_split "test" --custom_dataset.file "recipes/quickstart/finetuning/datasets/ocrvqa_dataset.py" --run_validation True --batching_strategy padding
   ```

2. **LoRA fine-tuning with FSDP**:
   ```
   torchrun --nnodes 1 --nproc_per_node 4 recipes/quickstart/finetuning/finetuning.py --enable_fsdp --lr 1e-5 --num_epochs 3 --batch_size_training 2 --model_name meta-llama/Llama-3.2-11B-Vision-Instruct --dist_checkpoint_root_folder ./finetuned_model --dist_checkpoint_folder fine-tuned --use_fast_kernels --dataset "custom_dataset" --custom_dataset.test_split "test" --custom_dataset.file "recipes/quickstart/finetuning/datasets/ocrvqa_dataset.py" --run_validation True --batching_strategy padding --use_peft --peft_method lora
   ```

3. **Fine-tuning with LLM freeze using FSDP**:
   ```
   torchrun --nnodes 1 --nproc_per_node 4 recipes/quickstart/finetuning/finetuning.py --enable_fsdp --lr 1e-5 --num_epochs 3 --batch_size_training 2 --model_name meta-llama/Llama-3.2-11B-Vision-Instruct --dist_checkpoint_root_folder ./finetuned_model --dist_checkpoint_folder fine-tuned --use_fast_kernels --dataset "custom_dataset" --custom_dataset.test_split "test" --custom_dataset.file "recipes/quickstart/finetuning/datasets/ocrvqa_dataset.py" --run_validation True --batching_strategy padding --freeze_LLM_only True
   ```

Custom datasets can be created by implementing specific functions in a Python file, including `get_custom_dataset()` and `get_data_collator()`.

Sources: [getting-started/finetuning/finetune_vision_model.md:1-41]()

## Deployment Options

The MM-RAG system can be deployed using various methods:

### On-Premise Deployment

For enterprise customers preferring on-premise deployments, the repository provides guidance for using vLLM and TGI:

```mermaid
graph TD
    A["MM-RAG System"] --> B["Deployment Options"]
    
    B --> C["vLLM"]
    B --> D["TGI"]
    B --> E["Ollama"]
    
    C --> F["General API Server"]
    C --> G["OpenAI-Compatible Server"]
    
    D --> H["Docker Deployment"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

These deployment options provide flexibility for integrating MM-RAG systems into various environments.

Sources: [3p-integrations/llama_on_prem.md:1-4]()

## Conclusion

The Multi-Modal RAG implementation in the Llama Cookbook demonstrates an end-to-end pipeline for building retrieval systems that work with both text and images. By leveraging Llama 3.2 Vision models, the system can generate rich descriptions of images and use these descriptions for semantic retrieval.

The implementation showcases the potential of MM-RAG for applications like clothing recommendation systems, but the approach can be extended to various domains including document understanding, visual question answering, and multimodal search.

---

# Page: Text2SQL and Code Generation

# Text2SQL and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [README.md](README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)

</details>



## Purpose and Scope

This document covers the Text2SQL and code generation capabilities in the Llama Cookbook, focusing on how to utilize Llama models to translate natural language queries into SQL statements and generate code. These end-to-end use cases demonstrate practical applications for database interactions and coding tasks using large language models (LLMs). For related topics involving multi-modal applications, see [Multi-Modal RAG](#4.1), and for chatbot implementations, see [Chatbots and Agents](#4.3).

Sources: [README.md:15-20](), [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:7-14]()

## Overview of Text2SQL

Text2SQL is an approach that enables users to query databases using natural language instead of writing complex SQL statements. The Llama Cookbook provides implementations that leverage Llama models to parse natural language questions and generate corresponding SQL queries, which can then be executed against a database to retrieve the requested information.

### Use Cases

- Database querying for non-technical users
- Rapid prototyping of database applications
- Natural language interfaces for data analysis
- Simplifying complex query construction

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:7-14]()

## System Architecture

### Text2SQL System Architecture

```mermaid
flowchart TB
    subgraph "User Interface"
        user["User Query Interface"]
    end

    subgraph "Text2SQL System"
        processor["Query Processor"]
        schemas["Schema Management"]
        converter["NL to SQL Converter"]
        executor["SQL Executor"]
    end

    subgraph "Model Layer"
        llm["LLM API Connector"]
        lang["LangChain Integration"]
    end

    subgraph "External Services"
        llama["Llama Model API<br>(Together.ai, etc.)"]
        db[(Database<br>SQLite/nba_roster.db)]
    end

    user --> processor
    processor --> schemas
    processor --> converter
    schemas --> converter
    converter --> llm
    llm --> lang
    lang --> llama
    llama --> converter
    converter --> executor
    executor --> db
    db --> executor
    executor --> user
```

This diagram illustrates the high-level architecture of the Text2SQL system in the Llama Cookbook. The system takes natural language queries from users, processes them through the LLM to generate SQL statements, and executes those statements against a database.

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:19-42](), [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:68-76]()

### Text2SQL Query Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Processor as "Query Processor"
    participant SchemaRetriever as "get_schema() Function"
    participant DB as "SQLDatabase (nba_roster.db)"
    participant Prompt as "Prompt Constructor"
    participant LLM as "ChatTogether LLM"
    participant Executor as "DB.run() Executor"
    
    User->>Processor: Submit natural language question
    Processor->>SchemaRetriever: Request database schema
    SchemaRetriever->>DB: get_table_info()
    DB-->>SchemaRetriever: Return schema information
    SchemaRetriever-->>Processor: Database schema
    
    Processor->>Prompt: Construct prompt with schema and question
    Prompt-->>Processor: Complete prompt
    
    Processor->>LLM: Send prompt to LLM (llm.invoke())
    LLM-->>Processor: Return generated SQL query
    
    Processor->>Executor: Execute SQL query (db.run())
    Executor->>DB: Run SQL query
    DB-->>Executor: Query results
    Executor-->>Processor: Results
    Processor-->>User: Display results

```

This sequence diagram shows the detailed flow of a Text2SQL query through the system, from the initial natural language question to the final query results.

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:68-76](), [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:114-145]()

## Implementation Details

### Core Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| LLM Client | Interface to the Llama model | `ChatTogether` class from LangChain |
| Database Connector | Interface to the SQL database | `SQLDatabase` from LangChain |
| Schema Retriever | Gets database structure | `get_table_info()` method |
| Prompt Constructor | Creates the prompt for the LLM | String template with schema and question |
| SQL Executor | Runs the generated SQL | `db.run()` method |

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:32-42](), [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:73-79]()

### Model Configuration

The Text2SQL implementation supports different Llama model variants. The example in the Cookbook uses Llama 3.3 70B Instruct Turbo via the Together.ai API, but you can use any Llama API provider or even run Llama locally with Ollama.

Key configuration parameters:
- Model selection: Larger models typically provide better SQL generation
- Temperature: Set to 0 for deterministic, accurate SQL generation
- Provider selection: Together.ai, other cloud providers, or local deployment

```python
# Example model configuration
llm = ChatTogether(
    model="meta-llama/Llama-3.3-70B-Instruct-Turbo",
    temperature=0,
)
```

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:32-42]()

### Prompt Engineering

The effectiveness of the Text2SQL system heavily depends on the prompt provided to the LLM. The Cookbook demonstrates a clear prompt structure:

1. Task description: Instruct the model to write an SQL query based on a question
2. Schema information: Provide the database structure to help the model understand available tables and columns
3. User question: The natural language query to convert to SQL
4. Output constraints: Specific instruction to return only the SQL query without additional text

```
Based on the table schema below, write a SQL query that would answer the user's question; just return the SQL query and nothing else.

Scheme:
CREATE TABLE nba_roster (
    "Team" TEXT, 
    "NAME" TEXT, 
    "Jersey" TEXT, 
    "POS" TEXT, 
    "AGE" INTEGER, 
    "HT" TEXT, 
    "WT" TEXT, 
    "COLLEGE" TEXT, 
    "SALARY" TEXT
)

Question: What team is Stephen Curry on?

SQL Query:
```

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:114-125]()

## Handling Follow-up Questions

The system can handle follow-up questions by incorporating context from previous interactions. This is achieved by providing the previous question, SQL query, and result in the prompt for the follow-up question.

```mermaid
flowchart LR
    subgraph "Initial Query"
        q1["User Question: What team is Stephen Curry on?"]
        sql1["SQL: SELECT Team FROM nba_roster WHERE NAME = 'Stephen Curry'"]
        res1["Result: Golden State Warriors"]
    end
    
    subgraph "Follow-up Query"
        q2["User Question: What's his salary?"]
        ctx["Context Builder"]
        prompt["New Prompt with Context"]
        sql2["SQL: SELECT SALARY FROM nba_roster WHERE NAME = 'Stephen Curry'"]
        res2["Result: $51,915,615"]
    end
    
    q1 --> sql1
    sql1 --> res1
    q2 --> ctx
    res1 --> ctx
    sql1 --> ctx
    ctx --> prompt
    prompt --> sql2
    sql2 --> res2
```

For follow-up questions, the system builds context by incorporating:
- The follow-up question
- The previous question
- The previous SQL query
- The previous query result

This context is used to generate a new SQL query that maintains continuity with the conversation.

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:183-254]()

## Best Practices and Considerations

### Security Considerations

When implementing Text2SQL systems with Llama models, be mindful of the following security considerations:

1. **SQL Injection Risk**: Always validate or sanitize the generated SQL before execution
2. **Access Control**: Limit database permissions to only what's necessary for the application
3. **Data Exposure**: Be careful about exposing sensitive schema information in prompts

Note: The Cookbook example includes this warning:
```
# note this is a dangerous operation and for demo purpose only; in production app you'll need to safe-guard any DB operation
```

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:172-176]()

### Improving SQL Generation

To get better SQL queries from the model:

1. Provide complete and accurate schema information
2. Use explicit instructions in the prompt (e.g., "just return the SQL query and nothing else")
3. Use a lower temperature setting (0 or close to 0) for more deterministic outputs
4. Use larger Llama model variants for more complex queries

Sources: [end-to-end-use-cases/coding/text2sql/quickstart.ipynb:148-153]()

### Integration Options

The Text2SQL functionality can be integrated with various components of the Llama ecosystem:

1. **LangChain**: For orchestrating the workflow and interacting with the Llama API
2. **Together.ai and other providers**: For accessing hosted Llama models
3. **Local deployment**: Using vLLM, TGI, or Ollama for on-premises deployment

The Cookbook provides examples for both cloud and local deployment options.

Sources: [3p-integrations/togetherai/README.md:1-34](), [3p-integrations/llama_on_prem.md:1-201]()

## Conclusion

Text2SQL is a powerful application of Llama models that enables natural language interfaces to databases. By following the implementation patterns in the Llama Cookbook, developers can create applications that allow users to query databases using plain English, making data access more intuitive and accessible.

The Text2SQL capability represents just one aspect of the code generation potential of Llama models. The same techniques can be extended to generate other forms of code, opening up possibilities for natural language programming interfaces across various domains.

---

# Page: Chatbots and Agents

# Chatbots and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)

</details>



This document provides a detailed overview of building conversational agents and chatbots using Llama models in the Llama Cookbook. It covers various implementations ranging from simple text-based chatbots to complex agentic systems with reasoning capabilities and tool integration. For information about integrating Llama with RAG (Retrieval-Augmented Generation) systems, see [Multi-Modal RAG](#4.1).

## Overview of Chatbots and Agents

Chatbots and agents are conversational systems that allow users to interact with Llama models through natural language. While chatbots typically handle straightforward question-answer interactions, agents can perform more complex reasoning, use tools, and execute multi-step tasks.

The Llama Cookbook provides several implementations:

| Type | Description | Example |
|------|-------------|---------|
| Basic Chatbots | Text-based conversational interfaces | RAG Chatbot |
| Customer Service Chatbots | WhatsApp and Messenger integrations | WhatsApp/Messenger chatbots |
| RAFT Chatbot | Domain-specific chatbot using Retrieval Augmented Fine Tuning | RAFT Chatbot |
| Tool-Calling Agents | Agents that can use external tools | LangGraph Agents |
| RAG Agents | Agents with retrieval capabilities | LangGraph/LlamaIndex RAG Agents |

Sources:
- end-to-end-use-cases/README.md
- end-to-end-use-cases/RAFT-Chatbot/README.md
- 3p-integrations/langchain/README.md

## RAFT Chatbot

The RAFT (Retrieval Augmented Fine Tuning) Chatbot combines fine-tuning with RAG to create domain-specific chatbots with improved accuracy and reduced hallucinations.

### RAFT Concept and Architecture

RAFT teaches models to differentiate between relevant and irrelevant documents by fine-tuning on specially prepared training data.

**RAFT Architecture**

```mermaid
flowchart TD
    A["User Query"] --> B["RAFT Fine-tuned Model"]
    C["Document Store"] --> B
    
    subgraph "RAFT Training Process"
        D["Question (Q)"] --> E["Documents (D)"]
        E --> F["Oracle Documents (D*)"]
        E --> G["Distractor Documents (Di)"]
        F --> H["Chain-of-Thought Answer (A*)"]
        G -.-> H
        H --> I["Fine-tuned Model"]
    end
    
    B --> J["Response"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,C,D,E,F,G,H data
    class B,I,J process
```

### RAFT Implementation Process

1. **Data Collection**: Gather domain-specific documents for training (e.g., Llama documentation)
2. **Dataset Creation**: Generate questions and answers from documents
3. **RAFT Dataset Format**: Create training examples with:
   - Questions
   - Relevant (oracle) documents
   - Distractor documents
   - Chain-of-thought answers
4. **Fine-tuning**: Train Llama model on the RAFT dataset
5. **Deployment**: Use the fine-tuned model for chat interactions

A refusal mechanism is also included (5% probability by default) to teach the model to refuse answering when no relevant documents are available, which helps reduce hallucinations.

Sources:
- end-to-end-use-cases/RAFT-Chatbot/README.md
- end-to-end-use-cases/RAFT-Chatbot/raft.py
- end-to-end-use-cases/RAFT-Chatbot/raft.yaml

## Customer Service Chatbots

The Llama Cookbook provides implementations for WhatsApp and Messenger chatbots that allow businesses to interact with customers through these popular messaging platforms.

### WhatsApp Chatbot Architecture

**WhatsApp Llama Integration**

```mermaid
sequenceDiagram
    participant User as "WhatsApp User"
    participant WhatsApp as "WhatsApp Business API"
    participant Webhook as "Webhook (glitch.com)"
    participant App as "Llama Web App (llama_chatbot.py)"
    participant Llama as "Llama 3 Model"
    
    User->>WhatsApp: Send message
    WhatsApp->>Webhook: Forward message (HTTP notification)
    Webhook->>App: Send user query to "/msgrcvd" endpoint
    App->>Llama: Query Llama model
    Llama->>App: Return response
    App->>WhatsApp: Send text message using "WhatsAppClient.send_text_message"
    WhatsApp->>User: Deliver message
```

### Messenger Chatbot Architecture

Similar to the WhatsApp implementation, the Messenger chatbot uses the Messenger Platform to enable conversations between users and a Llama-powered agent.

### Implementation Components

1. **Webhook Setup**: 
   - Create a webhook to receive messages from WhatsApp/Messenger
   - Configure the webhook to forward messages to the Llama web app

2. **Llama Web App**:
   - Use LangChain to interact with Llama models
   - Process incoming messages
   - Send responses back to WhatsApp/Messenger

3. **Message Flow**:
   - User sends a message via WhatsApp/Messenger
   - Message is forwarded to the Llama web app
   - App queries Llama and receives response
   - Response is sent back to the user

Sources:
- end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md
- end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md

## Tool-Calling Agents with LangGraph

LangGraph enables building sophisticated agents that can use tools to accomplish tasks. These agents enhance Llama with capabilities like web search, image generation, image analysis, and text-to-speech conversion.

### Tool-Calling Agent Architecture

**LangGraph Tool-Calling System**

```mermaid
graph TD
    A["User Query"] --> B["LangGraph Agent"]
    
    subgraph "LangGraph Agent System"
        B --> C["LLM Decision Node"]
        C --> D{"Tool Selection"}
        D -->|"Web Search"| E["Search Tool"]
        D -->|"Image Generation"| F["Text-to-Image Tool"]
        D -->|"Image Analysis"| G["Image-to-Text Tool"]
        D -->|"Voice"| H["Text-to-Speech Tool"]
        
        E --> I["Tool Result"]
        F --> I
        G --> I
        H --> I
        
        I --> C
    end
    
    B --> J["Final Response"]
```

### Agent Reasoning Flow

The tool-calling flow typically follows this pattern:

1. **Planning**: Decide what tools to use for a given task
2. **Tool Execution**: Call external tools with appropriate parameters
3. **Result Integration**: Process tool outputs and combine them into the workflow
4. **Memory**: Maintain context across multiple turns of conversation

Sources:
- 3p-integrations/langchain/README.md

## RAG Agents

RAG Agents combine retrieval capabilities with agent reasoning to create more knowledgeable and factual assistants.

### LangGraph RAG Agent

**LangGraph RAG Agent Architecture**

```mermaid
graph TD
    A["User Query"] --> B["RAG Agent"]
    
    subgraph "RAG Agent Components"
        B --> C["Query Router"]
        C -->|"Web Search"| D["Search Tool"]
        C -->|"Vector Store"| E["Document Retrieval"]
        
        D --> F["Document Grader"]
        E --> F
        
        F --> G["Relevant Documents"]
        G --> H["Answer Generator"]
        H --> I["Self-Critic"]
        I -->|"Hallucination/Relevance Check"| J["Final Answer"]
    end
    
    J --> K["Response to User"]
```

### RAG Agent Implementations

The Llama Cookbook provides several RAG agent implementations:

1. **Corrective-RAG (CRAG)**: Uses self-grading on retrieved documents and web-search fallback
2. **Self-RAG**: Adds self-grading to check for hallucinations and answer relevance
3. **Adaptive RAG**: Routes queries between different RAG approaches based on complexity

Sources:
- 3p-integrations/langchain/README.md

## LlamaIndex Agentic RAG

LlamaIndex provides another framework for building agentic RAG systems, with a focus on document processing and routing.

### LlamaIndex Agent Components

1. **Router Engine**: Routes queries to appropriate tools (QA or summarization)
2. **Tool Calling**: Enables passing arguments to tools
3. **Agent Reasoning Loop**: Maintains memory across multiple reasoning steps
4. **Multi-Document Agent**: Handles multiple documents with increasing complexity

Sources:
- 3p-integrations/llamaindex/dlai_agentic_rag/README.md

## Implementing Your Own Chatbot or Agent

### Essential Components

To implement your own chatbot or agent using the Llama Cookbook:

1. **Select an Integration Method**:
   - Direct API calls for simple chatbots
   - Webhooks for messaging platforms
   - LangGraph/LlamaIndex for advanced agents

2. **Choose a Deployment Option**:
   - Local deployment
   - Cloud provider (e.g., Together AI, Replicate)
   - Custom server deployment

3. **Implement the Logic**:
   - Message handling
   - Llama model interaction
   - Response processing

### Integration Code Example

For a basic WhatsApp chatbot, you would:

1. Create a webhook to receive messages
2. Set up a web app to process messages and interact with Llama
3. Configure the response handling

Key components from `llama_chatbot.py`:
- `WhatsAppClient` class: Handles communication with WhatsApp API
- `send_text_message` method: Sends responses back to WhatsApp
- `/msgrcvd` endpoint: Receives and processes user messages

For a LangGraph agent:
- Define tool-calling capabilities
- Implement reasoning nodes
- Set up a planning and execution workflow

Sources:
- end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md
- end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md
- 3p-integrations/langchain/README.md

## Evaluation and Performance

When building chatbots and agents with Llama, consider these performance aspects:

| Aspect | Considerations |
|--------|---------------|
| Model Size | Larger models (70B) provide better accuracy but higher cost; smaller models (8B) offer lower cost with some accuracy trade-offs |
| Latency | Response time impacts user experience; consider optimization techniques |
| Hallucination | Use techniques like RAG or RAFT to reduce hallucinations |
| Deployment | Local deployment vs. cloud providers has trade-offs in cost, complexity, and performance |
| Memory Usage | Larger models require more memory; consider quantization for resource constraints |

Sources:
- end-to-end-use-cases/RAFT-Chatbot/README.md
- 3p-integrations/langchain/README.md

## Best Practices

1. **Domain Adaptation**:
   - Use RAFT for domain-specific knowledge
   - Fine-tune models on your specific use case

2. **Tool Integration**:
   - Identify the most valuable tools for your agent
   - Design clear interfaces between agent and tools

3. **Error Handling**:
   - Implement refusal mechanisms for out-of-scope questions
   - Add fallbacks for when retrieval fails

4. **User Experience**:
   - Optimize for response time
   - Provide clear indications when the agent is processing

5. **Monitoring and Iteration**:
   - Track user interactions
   - Continuously improve based on feedback

Sources:
- end-to-end-use-cases/RAFT-Chatbot/README.md
- 3p-integrations/langchain/README.md
- end-to-end-use-cases/README.md

---

# Page: GitHub Triage and Automation

# GitHub Triage and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)

</details>



This page describes a reference implementation tool that utilizes Llama models for GitHub repository management and issue triage. The tool analyzes issues, generates insights, and creates reports to help understand the state of a repository, demonstrating how language models can be applied to software development workflows.

## System Overview

The GitHub Triage and Automation system leverages Llama models to analyze repository issues and create structured insights to improve development workflows. This tool serves as a reference implementation for building custom repository management solutions.

```mermaid
graph TD
    A["GitHub API"] --> B["Issue Fetcher (triage.py)"]
    B --> C["Raw Issue Data (JSON)"]
    C --> D["Llama Model Interface"]
    D --> E1["parse_issue Task"]
    D --> E2["assign_category Task"]
    D --> E3["get_overview Task"]
    E1 --> F1["annotations.csv"]
    E2 --> F2["categories.csv"]
    E3 --> F3["challenges.csv & overview.csv"]
    F1 --> G["Report Generator"]
    F2 --> G
    F3 --> G
    G --> H1["Matplotlib Visualizations"]
    G --> H2["PDF Report"]
```

Sources: [end-to-end-use-cases/github_triage/README.md:1-16]()

## Core Functionality

The system performs the following key tasks:

1. **Issue Retrieval**: Fetches issue threads from a specified GitHub repository
2. **Issue Analysis**: Processes discussions to generate annotations (category, severity, component, etc.)
3. **Categorization**: Groups issues by theme for better organization
4. **Insight Generation**: Synthesizes key challenges, causes, and potential solutions
5. **Executive Summary**: Creates a high-level overview of repository health and user experience

```mermaid
graph LR
    A["GitHub Issues API"] --> B["triage.py:fetch_issues()"]
    B --> C["config.yaml Prompt Templates"]
    C --> D1["Issue Annotations"]
    C --> D2["Issue Categories"]
    C --> D3["Challenges & Overview"]
    D1 --> E["Report Generation"]
    D2 --> E
    D3 --> E
    E --> F1["CSV Outputs"]
    E --> F2["Visualizations"]
    E --> F3["PDF Report"]
```

Sources: [end-to-end-use-cases/github_triage/README.md:7-15]()

## Llama Model Integration

The system leverages Llama models for three primary analysis tasks:

```mermaid
graph TD
    A["Issue JSON Data"] --> B["config.yaml:prompts Section"]
    B --> C["Model Interface (VLLM/Groq)"]
    C --> D["JSON Output Parser"]
    D --> E1["parse_issue Schema"]
    D --> E2["assign_category Schema"]
    D --> E3["get_overview Schema"]
    E1 --> F["Data Processing"]
    E2 --> F
    E3 --> F
```

1. **parse_issue**: Analyzes individual issues to generate structured annotations
   - Categories issues by type (bug, feature request, etc.)
   - Assesses severity and priority
   - Identifies components affected
   - Provides root cause analysis

2. **assign_category**: Maps issues to higher-level themes
   - Ensures consistent categorization
   - Groups related issues
   - Enables trend analysis

3. **get_overview**: Synthesizes insights across all issues
   - Identifies recurring problems
   - Suggests potential causes
   - Recommends solutions
   - Generates executive summary

Sources: [end-to-end-use-cases/github_triage/README.md:52-56]()

## Configuration

The system is configured through a `config.yaml` file with three main sections:

1. **GitHub Integration**:
   ```yaml
   github_token: "your-github-token"
   ```

2. **Model Configuration**:
   ```yaml
   model:
     service: "vllm"  # or "groq"
     endpoint: "..."
     api_key: "..."
   ```

3. **Prompts and Schemas**:
   ```yaml
   prompts:
     parse_issue:
       prompt: "..."  # Template for issue parsing
       schema: {...}  # JSON schema for structured output
     assign_category:
       prompt: "..."
       schema: {...}
     get_overview:
       prompt: "..."
       schema: {...}
   ```

Sources: [end-to-end-use-cases/github_triage/README.md:47-56]()

## Usage

To run the tool, execute the main script with appropriate parameters:

```bash
python triage.py --repo_name='meta-llama/llama-cookbook' --start_date='2024-08-14' --end_date='2024-08-27'
```

The script supports the following parameters:
- `--repo_name`: The GitHub repository to analyze (format: 'owner/repo')
- `--start_date`: Beginning date for issue analysis (format: 'YYYY-MM-DD')
- `--end_date`: End date for issue analysis (format: 'YYYY-MM-DD')

Sources: [end-to-end-use-cases/github_triage/README.md:33-36]()

## Output Artifacts

The system generates several output types:

1. **Structured Data Files**:
   - `annotations.csv`: Detailed annotations for each issue
   - `categories.csv`: Issue categorizations by theme
   - `challenges.csv`: Key challenges identified
   - `overview.csv`: Executive summary data

2. **Visualizations**:
   - Repository traffic charts
   - Issue distribution by category
   - Maintenance activity timelines

3. **PDF Report**:
   - Comprehensive analysis combining all insights
   - Visual graphs and charts
   - Recommendations for improvement

Sources: [end-to-end-use-cases/github_triage/README.md:37-45]()

## Implementation Details

The tool uses:

1. **GitHub API Integration**:
   - Fetches issues, comments, and repository metadata
   - Requires a token with appropriate permissions

2. **Llama Model Services**:
   - Supports both VLLM and Groq as model backends
   - Uses structured JSON output with schemas
   - Leverages guided JSON generation (VLLM) or schema in system prompt (Groq)

3. **Data Processing Pipeline**:
   - Preprocesses issues for model input
   - Parses and validates model outputs
   - Consolidates results for reporting

4. **Report Generation**:
   - Uses matplotlib for visualization
   - Generates PDF reports for sharing

Sources: [end-to-end-use-cases/github_triage/README.md:26-32]()

## Extension Possibilities

This reference implementation can be extended in several ways:

1. **Workflow Automation**:
   - Automatic issue labeling in GitHub
   - Priority scoring for triage
   - Developer assignment suggestions

2. **Advanced Analytics**:
   - Time-trend analysis across repositories
   - User sentiment tracking
   - Comparative repository health metrics

3. **Response Automation**:
   - Template-based responses to common issues
   - Solution recommendation based on similar resolved issues
   - Documentation linking for user assistance

4. **Integration with Development Tools**:
   - CI/CD pipeline integration
   - Project management tool synchronization
   - Dashboard integration

Sources: [end-to-end-use-cases/github_triage/README.md:1-6]()

## Summary

The GitHub Triage and Automation tool demonstrates how Llama models can enhance repository management through automated analysis of issues and generation of structured insights. By providing a reference implementation, it serves as a starting point for developers to build custom solutions for improving their development workflows and user support processes.

Sources: [end-to-end-use-cases/github_triage/README.md:1-16]()

---

# Page: Working with Specific Models

# Working with Specific Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [getting-started/build_with_llama_4.ipynb](getting-started/build_with_llama_4.ipynb)
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg](src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg)
- [src/docs/img/k1.jpg](src/docs/img/k1.jpg)
- [src/docs/img/k1_resized.jpg](src/docs/img/k1_resized.jpg)
- [src/docs/img/k2.jpg](src/docs/img/k2.jpg)
- [src/docs/img/k2_resized.jpg](src/docs/img/k2_resized.jpg)
- [src/docs/img/k3.jpg](src/docs/img/k3.jpg)

</details>



This page provides detailed guidance on working with specific Llama model variants available in the Llama Cookbook. It covers unique model architectures, setup requirements, and best practices for leveraging specific capabilities of different Llama models. For general inference techniques, see [Inference](#3), and for fine-tuning approaches, see [Fine-tuning](#2).

## Model Variants Overview

The Llama model family includes several variants with different architectures, capabilities, and use cases:

```mermaid
graph TD
    A["Llama Model Family"] --> B["Text-Only Models"]
    A --> C["Multimodal Models"]
    
    B --> D["Llama 3"]
    B --> E["Llama 3.1"]
    B --> F["Llama 4 Scout"]
    
    C --> G["Llama 3.2 Vision"]
    
    F --> F1["17B x 16 Experts MoE Architecture"]
    F --> F2["Long Context Support"]
    F --> F3["Multilingual Capabilities"]
    
    G --> G1["Text + Image Understanding"]
    G --> G2["Use of <|image|> Token"]
    G --> G3["Vision-Language Tasks"]
    
    classDef default font-family:Arial;
```

Sources: [README.md:10-14](), [getting-started/build_with_llama_4.ipynb:26-32]()

## Llama 4 Scout

Llama 4 Scout is a state-of-the-art Mixture-of-Experts (MoE) large language model with multimodal and multilingual capabilities.

### Mixture-of-Experts Architecture

Llama 4 Scout uses a Mixture-of-Experts architecture with 17B parameters across 16 experts:

```mermaid
graph TD
    A["Input"] --> B["Embedding Layer"]
    B --> C["MoE Architecture"]
    C --> D["Output"]
    
    subgraph "MoE Architecture"
        E["Router"] --> F["Expert 1"]
        E --> G["Expert 2"]
        E --> H["Expert ..."]
        E --> I["Expert 16"]
        
        F --> J["Gating Mechanism"]
        G --> J
        H --> J
        I --> J
    end
    
    J --> D
    
    classDef default font-family:Arial;
```

The MoE architecture allows for scaling up model size while maintaining efficient inference by activating only a subset of experts for each input token.

Sources: [getting-started/build_with_llama_4.ipynb:62-64]()

### Environment Setup

Requirements for running Llama 4 Scout:

- At least 4 GPUs with ≥ 80GB each for optimal performance
- Latest version of `vllm` for faster inference and long context support
- Latest version of `transformers` to load Llama 4 models

For accelerated downloads, Xet is recommended when downloading from Hugging Face.

Sources: [getting-started/build_with_llama_4.ipynb:51-57]()

### Loading and Inference

#### Using vLLM (Recommended for Performance)

For optimal performance, especially with long context windows, vLLM is recommended. Here's how the model is loaded:

```mermaid
graph LR
    A["Initialize vLLM"] --> B["Load Model"]
    B --> C["Set Tensor Parallel Size"]
    C --> D["Configure Max Model Length"]
    D --> E["Enable Attention Temperature Tuning"]
    E --> F["Run Inference"]
    
    classDef default font-family:Arial;
```

Important configurations:
- Set `tensor_parallel_size` based on available GPUs
- Configure `max_model_len` for context window size
- Enable `attn_temperature_tuning` for best long context performance

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

### Long Context Support

Llama 4 Scout supports up to 10M tokens in its context window. With 8x H100 GPUs using BF16 precision, you can process up to 1.4M tokens.

Key considerations for long context:
- Enable `attn_temperature_tuning` for optimal performance
- Use vLLM for faster processing of large context windows
- Effective processing time: approximately 3 minutes for 900k tokens

Sources: [getting-started/build_with_llama_4.ipynb:74-78]()

### Key Features

#### Multilingual Capabilities

Llama 4 Scout has enhanced support for multiple languages, enabling:
- Cross-lingual question answering
- Translation tasks
- Non-English text generation and understanding

#### Multimodal Understanding

The model can process both text and images:
- Single image understanding
- Multi-image reasoning
- Visual question answering

#### Function Calling with Image Understanding

Llama 4 Scout can:
- Analyze images and extract structured data
- Call external functions based on image content
- Integrate vision understanding with procedural execution

Sources: [getting-started/build_with_llama_4.ipynb:36-39](), [README.md:10-14]()

## Llama 3.2 Vision

Llama 3.2 Vision is a multimodal model capable of understanding both text and images.

### Multimodal Architecture

```mermaid
graph TD
    A["Input"] --> B["Text Input"]
    A --> C["Image Input"]
    
    B --> D["Text Embedding"]
    C --> E["Vision Encoder"]
    
    D --> F["Multimodal Fusion"]
    E --> F
    
    F --> G["Llama 3.2 Core"]
    G --> H["Text Output"]
    
    classDef default font-family:Arial;
```

Sources: [README.md:37-38]()

### Image Input Format

Llama 3.2 Vision uses a special token `<|image|>` to represent input images in the prompt. The model follows the same prompt template as Llama 3.1, with this additional token for multimodal inputs.

```
System: <system_prompt>
User: <text_query> <|image|> <additional_text>
Assistant: <response>
```

Sources: [README.md:37-38]()

### Use Cases

1. **Image Understanding**: Analyzing and describing image content
2. **Visual Question Answering**: Responding to questions about image content
3. **Multi-Image Reasoning**: Comparing or analyzing multiple images
4. **Image-Guided Tool Use**: Calling functions based on image content

Sources: [README.md:12-13]()

## Model Selection Guidelines

The following decision tree can help determine which Llama model is most appropriate for your use case:

```mermaid
graph TD
    A["Start: Define Task"] --> B{"Requires Image Understanding?"}
    B -- "Yes" --> C["Use Llama 3.2 Vision"]
    B -- "No" --> D{"Need Long Context?"}
    
    D -- "Yes" --> E["Use Llama 4 Scout"]
    D -- "No" --> F{"Need Multilingual Support?"}
    
    F -- "Yes" --> E
    F -- "No" --> G{"Need High Reasoning?"}
    
    G -- "Yes" --> E
    G -- "No" --> H["Use Llama 3 or 3.1"]
    
    classDef default font-family:Arial;
```

### Comparison Table

| Feature | Llama 3 | Llama 3.1 | Llama 4 Scout | Llama 3.2 Vision |
|---------|---------|-----------|---------------|------------------|
| Architecture | Dense | Dense | MoE (17B x 16E) | Multimodal |
| Image Support | No | No | Yes | Yes |
| Context Length | Medium | Medium | Up to 10M tokens | Medium |
| Multilingual | Basic | Enhanced | Advanced | Enhanced |
| Function Calling | Yes | Yes | Yes | Yes |
| Best For | General text tasks | Enhanced reasoning | Long-form, complex tasks | Visual understanding |

Sources: [README.md:10-14](), [getting-started/build_with_llama_4.ipynb:62-64]()

## Best Practices

### For Llama 4 Scout

1. **Efficient Hardware Utilization**:
   - Use multiple GPUs in parallel
   - Leverage tensor parallelism for optimal performance

2. **Long Context Optimization**:
   - Always enable attention temperature tuning
   - Use streaming mode for large outputs

3. **Prompt Engineering**:
   - Be explicit and detailed in instructions
   - Break complex tasks into smaller components

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

### For Llama 3.2 Vision

1. **Image Handling**:
   - Ensure image is clearly visible and relevant to the query
   - Position the `<|image|>` token at appropriate location in the prompt

2. **Multi-Image Processing**:
   - Use multiple `<|image|>` tokens for multiple images
   - Add descriptive text between images for better context

3. **Mixed Modality Tasks**:
   - Clearly separate visual questions from text-only questions
   - Provide clear instructions for how the model should combine information

Sources: [README.md:37-38]()

## Common Issues and Troubleshooting

### Memory Management

- For Llama 4 Scout, if you encounter OOM errors, try reducing the `max_model_len` parameter
- Consider using half-precision (bf16) for larger models
- Use tensor parallelism across multiple GPUs for large models

### Inference Optimization

- For faster inference, use vLLM instead of Transformers directly
- Enable hardware-specific optimizations like CUDA graphs where available
- Consider quantization for deployment to resource-constrained environments

Sources: [getting-started/build_with_llama_4.ipynb:110-121]()

---

# Page: Llama 4 Scout

# Llama 4 Scout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [getting-started/build_with_llama_4.ipynb](getting-started/build_with_llama_4.ipynb)
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg](src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg)
- [src/docs/img/k1.jpg](src/docs/img/k1.jpg)
- [src/docs/img/k1_resized.jpg](src/docs/img/k1_resized.jpg)
- [src/docs/img/k2.jpg](src/docs/img/k2.jpg)
- [src/docs/img/k2_resized.jpg](src/docs/img/k2_resized.jpg)
- [src/docs/img/k3.jpg](src/docs/img/k3.jpg)

</details>



## Introduction and Overview

Llama 4 Scout is a state-of-the-art multimodal and multilingual Mixture-of-Experts (MoE) language model developed by Meta. It features a 17B parameter base model with 16 experts, providing powerful capabilities for long context understanding (up to 10M tokens), multilingual processing, and multimodal interactions including image understanding. This document covers the technical architecture, capabilities, and usage patterns of the Llama 4 Scout model.

Sources: [getting-started/build_with_llama_4.ipynb:16-39]()

## Model Architecture

### Mixture-of-Experts Design

Llama 4 Scout utilizes a Mixture-of-Experts (MoE) architecture with 17B base parameters multiplied by 16 experts. In this design, not all experts are active for every token; instead, a router network determines which experts to activate for each input token. This architecture allows the model to maintain a relatively small active parameter count during inference while having access to a much larger total parameter count.

Mixture-of-Experts Architecture
```mermaid
graph TD
    Input["Input Token"] --> Router["Router Network"]
    Router -->|"Routing Weights"| Expert1["Expert 1"]
    Router -->|"Routing Weights"| Expert2["Expert 2"]
    Router -->|"Routing Weights"| ExpertDots["..."]
    Router -->|"Routing Weights"| Expert16["Expert 16"]
    Expert1 --> Combiner["Output Combiner"]
    Expert2 --> Combiner
    ExpertDots --> Combiner
    Expert16 --> Combiner
    Combiner --> Output["Output Representation"]
```

Sources: [getting-started/build_with_llama_4.ipynb:60-66]()

### Model Variants

Llama 4 is available in two primary variants:
- Scout: 17B x 16 Experts MoE
- Maverick: 17B x 128 Experts MoE (larger expert pool)

Both variants are available in base form (for fine-tuning) and instruct form (for direct inference). Maverick is also available in FP8 quantization on the Hugging Face organization.

Model Variants Comparison
```mermaid
graph LR
    Llama4["Llama 4"] --> Scout["Scout"]
    Llama4 --> Maverick["Maverick"]
    Scout --> ScoutBase["Base Model"]
    Scout --> ScoutInstruct["Instruct Model"]
    Maverick --> MaverickBase["Base Model"]
    Maverick --> MaverickInstruct["Instruct Model"]
    Maverick --> MaverickFP8["FP8 Quantized"]
```

Sources: [getting-started/build_with_llama_4.ipynb:62-66]()

## Key Capabilities

### Long Context Processing

Llama 4 Scout supports up to a 10 million token context window, though practical limits depend on hardware. On 8xH100 GPUs with bf16 precision, you can process up to 1.4 million tokens. For optimal long context performance, the `attn_temperature_tuning` parameter should be set to `True`.

Long Context Processing Workflow
```mermaid
sequenceDiagram
    participant User as "User"
    participant ReadFile as "read_file_to_string()"
    participant LLM as "vllm.LLM()"
    participant SamplingParams as "vllm.SamplingParams()"
    participant Generate as "llm.generate()"
    
    User->>ReadFile: file_path
    ReadFile->>User: file_content
    User->>LLM: PROMPT with file_content
    User->>SamplingParams: Configure parameters
    SamplingParams->>Generate: sampling_params
    LLM->>Generate: llm
    Generate->>User: outputs
```

Sources: [getting-started/build_with_llama_4.ipynb:74-79](), [getting-started/build_with_llama_4.ipynb:109-121]()

### Multilingual Support

Llama 4 Scout features enhanced multilingual capabilities, supporting multiple languages for both understanding and generation, with improved cross-lingual transfer abilities.

Sources: [getting-started/build_with_llama_4.ipynb:36]()

### Multimodal Understanding

The model supports both single and multi-image understanding, allowing for the integration of visual information with text processing. This capability enables use cases such as:
- Single image understanding
- Multi-image understanding
- Function calling with image understanding
- Visual question answering
- Image captioning
- Multimodal reasoning

Multimodal Processing Architecture
```mermaid
graph TD
    TextInput["Text Input"] --> Processor["Multimodal Processor"]
    ImageInput["Image Input"] --> Processor
    Processor --> TokenSequence["Tokenized Sequence"]
    TokenSequence --> MoEModel["Llama 4 Scout MoE Model"]
    MoEModel --> Router["Expert Router"]
    Router --> E1["Expert 1"]
    Router --> E2["Expert 2"]
    Router --> ED["..."]
    Router --> E16["Expert 16"]
    E1 --> Combiner["Output Combiner"]
    E2 --> Combiner
    ED --> Combiner
    E16 --> Combiner
    Combiner --> Output["Generated Output"]
```

Sources: [getting-started/build_with_llama_4.ipynb:37-39]()

## Usage Guide

### Hardware Requirements

- Minimum: 4 GPUs with ≥ 80GB each
- Recommended: 8x H100 GPUs for optimal performance with long contexts

Sources: [getting-started/build_with_llama_4.ipynb:51]()

### Software Requirements

- Latest version of `vllm` for fast inference and long context support
- Latest version of `transformers` for model loading
- Optional: Xet for faster downloads from Hugging Face Hub

Sources: [getting-started/build_with_llama_4.ipynb:53-55]()

### Model Loading and Inference

Llama 4 Scout can be loaded using either vLLM (recommended for faster inference) or Transformers. The model is available from Hugging Face as `meta-llama/Llama-4-Scout-17B-16E-Instruct` for the instruct version.

#### Using vLLM (Recommended for Inference)

```python
from vllm import LLM, SamplingParams

llm = LLM(
    model="meta-llama/Llama-4-Scout-17B-16E-Instruct",
    enforce_eager=False,
    tensor_parallel_size=8,
    max_model_len=1100000,
    override_generation_config= {
        "attn_temperature_tuning": True,
    }
)

# For inference
sampling_params = SamplingParams(temperature=0.7, top_p=0.9)
outputs = llm.generate(prompts, sampling_params)
```

Model Loading and Inference Workflow
```mermaid
graph TD
    Start["Start"] --> LoadVLLM["vllm.LLM()"]
    LoadVLLM --> ModelParam["model parameter"]
    LoadVLLM --> EnforceParam["enforce_eager parameter"]
    LoadVLLM --> TPSizeParam["tensor_parallel_size parameter"]
    LoadVLLM --> MaxLenParam["max_model_len parameter"]
    LoadVLLM --> OverrideParam["override_generation_config"]
    OverrideParam --> TempTuning["attn_temperature_tuning parameter"]
    ModelParam --> ModelReady["Model Ready"]
    EnforceParam --> ModelReady
    TPSizeParam --> ModelReady
    MaxLenParam --> ModelReady
    TempTuning --> ModelReady
    ModelReady --> CreateSP["vllm.SamplingParams()"]
    CreateSP --> TempParam["temperature parameter"]
    CreateSP --> TopPParam["top_p parameter"]
    TempParam --> ParamsReady["Sampling Parameters Ready"]
    TopPParam --> ParamsReady
    ModelReady --> Generate["llm.generate()"]
    ParamsReady --> Generate
    Generate --> Output["outputs"]
```

Sources: [getting-started/build_with_llama_4.ipynb:96-121]()

### Inference Examples

#### Long Context Example

Llama 4 Scout excels at processing long contexts, making it suitable for tasks like document analysis, summarization, and information extraction from extensive texts. With vLLM, the model can ingest approximately 900k tokens in less than 3 minutes.

```python
# Read in a long document
def read_file_to_string(file_path):
    try:
        with open(file_path, "r") as file:
            content = file.read()
            return content
    except FileNotFoundError:
        print(f"File {file_path} not found.")
        return "File_Path_Error"

file_content = read_file_to_string("../src/docs/facebookresearch-sam2.txt")

PROMPT = f"""You are an AI assistant. Please write a getting started guide on the following repo:

{file_content}"""

outputs = llm.generate([PROMPT], sampling_params)
```

Sources: [getting-started/build_with_llama_4.ipynb:74-79](), [getting-started/build_with_llama_4.ipynb:153-159](), [getting-started/build_with_llama_4.ipynb:184-186]()

#### Multimodal Examples

The model can process and understand images alongside text, enabling multimodal applications. The example capabilities in the notebook include:
- Single image understanding
- Multi-image understanding
- Function calling with image understanding

Sources: [getting-started/build_with_llama_4.ipynb:38-39]()

## Performance Optimization

For optimal performance with Llama 4 Scout, consider the following:

| Optimization | Description | Impact |
|--------------|-------------|--------|
| `attn_temperature_tuning=True` | Set this parameter in the `override_generation_config` | Significantly improves long context performance |
| vLLM inference | Use vLLM instead of direct Transformers for inference | Faster processing, especially for long contexts |
| Tensor parallelism | Adjust `tensor_parallel_size` based on available GPUs | Optimizes memory usage and speed |
| Hardware selection | Use 8x H100 GPUs for best performance | Enables processing up to 1.4M tokens |
| Context handling | Process long contexts in batches if needed | Manages memory more efficiently |

Sources: [getting-started/build_with_llama_4.ipynb:110-121](), [getting-started/build_with_llama_4.ipynb:184-186]()

## Comparison with Other Llama Models

Llama 4 Scout represents a significant advancement in the Llama model family, particularly in its MoE architecture and extended capabilities:

| Feature | Llama 4 Scout | Llama 3.1 | Llama 3 |
|---------|---------------|-----------|---------|
| Architecture | MoE (17B x 16 Experts) | Dense parameter model | Dense parameter model |
| Context Window | Up to 10M tokens | Up to 128K tokens | Up to 8K tokens |
| Multimodal | Yes | No | No |
| Multilingual | Enhanced | Basic | Basic |
| Function Calling | Yes, with image understanding | Yes | Limited |
| Recommended Hardware | 4+ GPUs with ≥80GB VRAM | 1+ GPU with ≥80GB VRAM | 1+ GPU with ≥48GB VRAM |

Sources: [getting-started/build_with_llama_4.ipynb:62-66]()

---

# Page: Llama 3.2 Vision

# Llama 3.2 Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/spellcheck_conf/wordlist.txt](.github/scripts/spellcheck_conf/wordlist.txt)
- [getting-started/build_with_llama_4.ipynb](getting-started/build_with_llama_4.ipynb)
- [getting-started/finetuning/datasets/ocrvqa_dataset.py](getting-started/finetuning/datasets/ocrvqa_dataset.py)
- [getting-started/inference/local_inference/multi_modal_infer.py](getting-started/inference/local_inference/multi_modal_infer.py)
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg](src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg)
- [src/docs/img/k1.jpg](src/docs/img/k1.jpg)
- [src/docs/img/k1_resized.jpg](src/docs/img/k1_resized.jpg)
- [src/docs/img/k2.jpg](src/docs/img/k2.jpg)
- [src/docs/img/k2_resized.jpg](src/docs/img/k2_resized.jpg)
- [src/docs/img/k3.jpg](src/docs/img/k3.jpg)

</details>



## Introduction

Llama 3.2 Vision is a multimodal extension of the Llama language model family that adds the capability to process and understand images alongside text. This page documents the technical aspects, usage patterns, and integration capabilities of Llama 3.2 Vision, with a focus on its visual understanding and OCR-VQA capabilities.

For information about text-only Llama models, see the pages on [Llama 3](#3.1) and [Llama 4 Scout](#5.1).

Sources: [getting-started/build_with_llama_4.ipynb]()

## Architecture Overview

Llama 3.2 Vision extends the base Llama architecture with components for processing visual information and integrating it with text understanding. The model processes one or more images along with text prompts to perform tasks requiring visual understanding.

```mermaid
graph TD
    A["Input"] --> B["Text Input"] & C["Image Input"]
    C --> D["Visual Encoder"]
    B --> E["TextTokenizer"]
    D --> F["VisualEmbeddings"]
    E --> G["TextEmbeddings"]
    F & G --> H["MultimodalProjection"]
    H --> I["Llama3.2Core"]
    I --> J["OutputGeneration"]
    
    subgraph "Code Components"
        K["OCRVQADataset"] -.-> C
        L["MultimodalProcessor"] -.-> D
        M["TokenizerComponent"] -.-> E
    end
```

Sources: [getting-started/build_with_llama_4.ipynb](), [getting-started/finetuning/datasets/ocrvqa_dataset.py]()

## Multimodal Capabilities

Based on the structure in Llama notebooks, Llama 3.2 Vision supports several multimodal processing capabilities:

### Single Image Understanding

The model can process a single image along with text to:
- Describe image contents in detail
- Answer specific questions about the image
- Reason about visual elements and their relationships
- Identify objects, scenes, activities, and attributes

### Multi-Image Processing

Llama 3.2 Vision can handle multiple images in a single request, enabling:
- Comparison between images (identifying similarities and differences)
- Sequential analysis of related images
- Understanding relationships across visual content

### Function Calling with Image Understanding

The model supports function calling based on image analysis, allowing it to:
- Extract structured information from images
- Determine appropriate functions to call based on visual content
- Generate parameters for function calls from visual information
- Interface with external systems through standardized API calls

Sources: [getting-started/build_with_llama_4.ipynb]()

## OCR-VQA Capabilities

A significant feature of Llama 3.2 Vision is its ability to handle OCR-VQA (Optical Character Recognition Visual Question Answering) tasks, which involve:

1. Recognizing text present in images
2. Understanding the context of that text
3. Answering questions about the text and its visual context

This functionality is supported by the OCRVQADataset implementation which facilitates fine-tuning the model for these specialized tasks.

```mermaid
flowchart TD
    A["OCRVQADataset"] --> B["ImageLoader"]
    A --> C["OCRProcessor"]
    A --> D["QuestionProcessor"]
    A --> E["AnswerFormatter"]
    
    B --> F["ProcessedImageData"]
    C --> G["ExtractedTextData"]
    D --> H["FormattedQuestion"]
    
    F & G & H --> I["TrainingExample"]
    I --> J["ModelFinetuning"]
    J --> K["Llama3.2VisionWithOCR"]
```

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py]()

## Integration with OCRVQADataset

The OCRVQADataset class provides functionality for working with text-in-image data. This dataset is designed specifically for fine-tuning Llama 3.2 Vision on OCR-VQA tasks.

```mermaid
classDiagram
    class OCRVQADataset {
        +__init__(data_root, split, transform)
        +__getitem__(idx)
        +__len__()
        -load_annotations()
        -process_image(image_path)
        -prepare_sample(sample)
    }
    
    class OCRVQADataCollator {
        +__call__(examples)
        -collate_inputs(examples)
        -collate_labels(examples)
    }
    
    OCRVQADataset --> OCRVQADataCollator: used with
```

The dataset implementation enables Llama 3.2 Vision to be fine-tuned on OCR-VQA tasks, enhancing its ability to understand text in images and answer questions about that text.

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py]()

## Usage Patterns

The following examples illustrate how to use Llama 3.2 Vision for different tasks:

### Basic Image Understanding

```python
from transformers import AutoProcessor, AutoModelForCausalLM
from PIL import Image

# Load model components
processor = AutoProcessor.from_pretrained("meta-llama/Llama-3.2-Vision")
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-Vision")

# Load image
image = Image.open("path/to/image.jpg")

# Process inputs
inputs = processor(
    text="Describe this image in detail.",
    images=image,
    return_tensors="pt"
)

# Generate response
outputs = model.generate(**inputs, max_length=300)
response = processor.decode(outputs[0], skip_special_tokens=True)
print(response)
```

### OCR-VQA Task

```python
# For OCR-VQA tasks
inputs = processor(
    text="What text appears in the top-right corner of this image?",
    images=image_with_text,
    return_tensors="pt"
)
```

### Multi-Image Processing

```python
# For multi-image tasks
inputs = processor(
    text="What are the differences between these two images?",
    images=[image1, image2],
    return_tensors="pt"
)
```

## Example Images

The repository includes several test images that can be used with Llama 3.2 Vision:
- [src/docs/img/k1.jpg]()
- [src/docs/img/k2.jpg]()
- [src/docs/img/k3.jpg]()
- [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg]()

These images can be used to test the model's visual understanding capabilities across different types of content.

Sources: [src/docs/img/k1.jpg](), [src/docs/img/k2.jpg](), [src/docs/img/k3.jpg](), [src/docs/img/a_llama_dressed_as_a_professional_mountain.jpeg]()

## Fine-tuning for OCR-VQA

To fine-tune Llama 3.2 Vision for OCR-VQA tasks, you can use the OCRVQADataset implementation:

```python
from transformers import Trainer, TrainingArguments
from datasets import load_dataset

# Load the OCR-VQA dataset
from ocrvqa_dataset import OCRVQADataset, OCRVQADataCollator

# Initialize dataset
train_dataset = OCRVQADataset(data_root="path/to/data", split="train")
eval_dataset = OCRVQADataset(data_root="path/to/data", split="val")

# Initialize collator
data_collator = OCRVQADataCollator()

# Setup training arguments
training_args = TrainingArguments(
    output_dir="./results",
    per_device_train_batch_size=4,
    per_device_eval_batch_size=4,
    learning_rate=5e-5,
    num_train_epochs=3,
)

# Initialize trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    data_collator=data_collator,
)

# Start fine-tuning
trainer.train()
```

Sources: [getting-started/finetuning/datasets/ocrvqa_dataset.py]()

## Use Cases and Applications

Based on the capabilities and dataset implementation, Llama 3.2 Vision is suitable for:

| Use Case | Description | Example Application |
|----------|-------------|---------------------|
| Document Analysis | Processing documents with text and images | Extracting structured data from forms and receipts |
| Visual Question Answering | Answering questions about visual content | Providing information about photographs or diagrams |
| OCR Enhancement | Improving text recognition in challenging visual contexts | Reading handwritten notes or text in complex backgrounds |
| Multimodal Chatbots | Building assistants that can discuss visual content | Visual assistant applications that can "see" and respond |
| Function Calling Applications | Extracting structured data from images | Automatically filling databases from image inputs |

## Deployment Considerations

When deploying Llama 3.2 Vision, consider the following:

1. **Resource Requirements**: Visual processing requires more computational resources than text-only models
2. **Batch Processing**: For high-throughput applications, consider implementing batched inference
3. **Image Pre-processing**: Proper image resizing and normalization can improve performance
4. **Privacy**: Consider data handling practices when processing potentially sensitive images
5. **Fallbacks**: Implement fallback mechanisms for cases where visual understanding fails

## Conclusion

Llama 3.2 Vision extends the Llama family into multimodal territory, with particular strength in OCR-VQA tasks. Its ability to process images alongside text, extract information from visual content, and perform function calling based on image analysis makes it a versatile tool for applications requiring visual understanding.

The integration with OCRVQADataset provides a path for fine-tuning on specialized text-in-image tasks, while the broader multimodal capabilities enable a wide range of visual understanding applications.

---

# Page: PEFT Methods and Optimization

# PEFT Methods and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)
- [src/llama_cookbook/configs/fsdp.py](src/llama_cookbook/configs/fsdp.py)
- [src/llama_cookbook/configs/training.py](src/llama_cookbook/configs/training.py)
- [src/llama_cookbook/finetuning.py](src/llama_cookbook/finetuning.py)
- [src/llama_cookbook/utils/__init__.py](src/llama_cookbook/utils/__init__.py)
- [src/llama_cookbook/utils/config_utils.py](src/llama_cookbook/utils/config_utils.py)
- [src/llama_cookbook/utils/dataset_utils.py](src/llama_cookbook/utils/dataset_utils.py)
- [src/llama_cookbook/utils/fsdp_utils.py](src/llama_cookbook/utils/fsdp_utils.py)
- [src/llama_cookbook/utils/train_utils.py](src/llama_cookbook/utils/train_utils.py)

</details>



## Introduction

This document provides a comprehensive overview of Parameter-Efficient Fine-Tuning (PEFT) methods and optimization techniques available in the Llama Cookbook. PEFT methods enable efficient fine-tuning of large language models by updating only a small subset of parameters, drastically reducing memory requirements and computational costs. This page covers the supported PEFT methods, their configuration options, integration with distributed training, and complementary optimization techniques.

For details on single-GPU fine-tuning, see [Single-GPU Fine-tuning](#2.1). For multi-GPU distributed training with PEFT, see [Multi-GPU Fine-tuning](#2.2).

Sources: [src/docs/single_gpu.md:1-129](), [src/docs/multi_gpu.md:1-199]()

## PEFT Methods Overview

PEFT methods aim to minimize the number of trainable parameters while maintaining model performance. The Llama Cookbook primarily supports the following PEFT methods:

1. **LoRA (Low-Rank Adaptation)** - Adds trainable low-rank matrices to existing weights
2. **QLoRA** - Combines LoRA with quantization for even more memory efficiency
3. **Llama Adapter** - Injects trainable parameters into specific model components (Note: not currently compatible with FSDP)

These methods reduce memory usage, enable fine-tuning on consumer-grade hardware, and facilitate faster training times compared to full parameter fine-tuning.

**PEFT Architecture in Llama Cookbook**

```mermaid
graph TD
    A["Llama Model"] --> B["PEFT Wrapper"]
    B --> C["Original Model Parameters<br>(Frozen)"]
    B --> D["PEFT Parameters<br>(Trainable)"]
    
    subgraph "PEFT Methods"
        E["LoRA<br>Module"]
        F["QLoRA<br>Module"]
        G["Llama Adapter<br>Module"]
    end
    
    D --> E
    D --> F
    D --> G
    
    H["get_peft_model()"] --> B
    I["PeftModel.from_pretrained()"] --> B
    
    J["Optimizer<br>(AdamW)"] --> D
    
    K["Original Memory Usage"] --> L["Full Fine-tuning<br>(100% parameters)"]
    K --> M["PEFT Fine-tuning<br>(<1% parameters)"]
```

Sources: [src/llama_cookbook/finetuning.py:196-221](), [src/docs/single_gpu.md:1-40]()

## Supported PEFT Methods

### LoRA (Low-Rank Adaptation)

LoRA updates pre-trained model weights by adding the product of two low-rank matrices to the original weights. This approach:
- Trains only the low-rank matrices while keeping original weights frozen
- Reduces memory requirements significantly
- Enables training on consumer hardware (e.g., a single A10 GPU)

Configuration options for LoRA include rank (default: 8), alpha (default: 16), and target modules to apply LoRA. These are specified through the `lora_config` in `peft_config.py`.

### QLoRA (Quantized LoRA)

QLoRA combines LoRA with 4-bit quantization for even greater efficiency:
- Original model weights are quantized to 4-bit precision
- LoRA parameters remain in 16-bit precision for training
- Can be enabled by setting `--peft_method lora` and `--quantization int4`

QLoRA allows fine-tuning of very large models (70B parameters) on consumer hardware that would otherwise be impossible.

### Llama Adapter

The Llama Adapter method (currently not supported with FSDP) inserts trainable adapters into the Llama model architecture.

**Note**: According to the code base, Llama Adapter is not currently compatible with FSDP distributed training.

Sources: [src/llama_cookbook/utils/config_utils.py:43-63](), [src/docs/single_gpu.md:20-22](), [src/docs/multi_gpu.md:35-37]()

## PEFT Configuration

PEFT methods are configured through the command line interface and configuration files in the Llama Cookbook. The main parameters controlling PEFT include:

```mermaid
graph LR
    A["PEFT Configuration"] --> B["--use_peft<br>Enable PEFT?"]
    A --> C["--peft_method<br>LoRA/Llama Adapter"]
    A --> D["--quantization<br>int4/int8/None"]
    A --> E["--output_dir<br>Save path"]
    
    B --> F["training.py<br>use_peft param"]
    C --> G["peft_config.py<br>Method configs"]
    D --> H["quantization_config.py<br>BitsAndBytesConfig"]
    
    G --> I["LoraConfig"]
    G --> J["AdaptionPromptConfig"]
    
    K["--from_peft_checkpoint<br>Resume training"] --> L["PeftModel.from_pretrained()"]
```

The main configuration files and their roles:

1. `training.py` - Contains the main training configuration including PEFT settings
2. `peft.py` - Contains specific configurations for different PEFT methods (LoRA parameters, etc.)
3. `quantization_config.py` - Configuration for quantization to complement PEFT methods

PEFT configuration is typically passed to the finetuning script:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path/to/model
```

Sources: [src/llama_cookbook/configs/training.py:8-51](), [src/llama_cookbook/finetuning.py:197-219](), [src/llama_cookbook/utils/config_utils.py:43-63]()

## Integration with Training Pipeline

PEFT methods integrate with the Llama Cookbook's training pipeline through the following mechanisms:

### PEFT Initialization Process

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["Update configs"]
    B --> C{"--use_peft<br>enabled?"}
    
    C -->|"No"| D["Regular Model Loading"]
    C -->|"Yes"| E{"Resume from<br>checkpoint?"}
    
    E -->|"Yes"| F["PeftModel.from_pretrained()"]
    E -->|"No"| G["generate_peft_config()"]
    G --> H["get_peft_model()"]
    
    F --> I["Print trainable parameters"]
    H --> I
    
    I --> J["Continue Training Pipeline"]
    D --> J
    
    J --> K["Optimizer Setup"]
    K --> L["Training Loop"]
```

When initializing a model with PEFT:

1. The main script loads the base model first
2. If `use_peft` is enabled:
   - If `from_peft_checkpoint` is specified, it loads the PEFT checkpoint
   - Otherwise, it generates a new PEFT configuration and wraps the model
3. The model's trainable parameters are printed (typically <1% of total parameters)
4. The optimizer is set up to only update the trainable parameters
5. The training loop runs with the wrapped model

This process is handled in the `finetuning.py` file, which is the main entry point for fine-tuning in the Llama Cookbook.

Sources: [src/llama_cookbook/finetuning.py:196-221](), [src/llama_cookbook/utils/config_utils.py:43-63]()

## PEFT and Distributed Training

A significant feature of the Llama Cookbook is the ability to use PEFT methods with distributed training via Fully Sharded Data Parallel (FSDP). This combination enables efficient fine-tuning of large models across multiple GPUs.

```mermaid
graph TD
    A["PEFT + FSDP Architecture"] --> B["Base Model"]
    B --> C["FSDP Wrapper"]
    C --> D["Model Sharding"]
    C --> E["Auto-Wrap Policy"]
    
    E -->|"Without PEFT"| F["Wrap Transformer Layers"]
    E -->|"With PEFT"| G["Custom Auto-Wrap<br>fsdp_auto_wrap_policy()"]
    
    G --> H["Wrap PEFT Modules<br>Separately"]
    
    I["Gradient Communication"] --> J["FSDP All-Gather/Reduce"]
    J --> K["Update PEFT Parameters"]
    
    L["FSDP Sharding Strategies"] --> M["FULL_SHARD"]
    L --> N["SHARD_GRAD_OP"]
    L --> O["HYBRID_SHARD"]
    L --> P["NO_SHARD"]
```

Key aspects of PEFT with FSDP integration:

1. **Auto-Wrap Policy**: A custom auto-wrap policy is used when combining PEFT with FSDP to properly shard the model while keeping the PEFT modules together.

2. **Supported Sharding Strategies**:
   - `FULL_SHARD`: Shards model parameters, gradients, and optimizer states
   - `SHARD_GRAD_OP`: Shards gradients and optimizer states
   - `HYBRID_SHARD`: FSDP within a node, DDP between nodes
   - `NO_SHARD`: Equivalent to DDP (no sharding)

3. **Limitations**:
   - Llama Adapter is not currently supported with FSDP
   - 8-bit quantization is not supported with FSDP (use 4-bit instead)

Sources: [src/llama_cookbook/utils/fsdp_utils.py:13-34](), [src/llama_cookbook/finetuning.py:246-304](), [src/docs/multi_gpu.md:22-24]()

## Optimization Techniques

Besides PEFT methods, the Llama Cookbook offers several complementary optimization techniques to further improve efficiency:

### Quantization

Quantization reduces the precision of model weights to save memory and improve inference/training speed:

- **8-bit Quantization** - Works with single GPU training
- **4-bit Quantization** - More aggressive memory savings, works with FSDP

Quantization configuration is handled through the `BitsAndBytesConfig` and can be enabled with `--quantization 8bit` or `--quantization 4bit`.

### Mixed Precision Training

Mixed precision training uses lower precision (FP16/BF16) for certain operations while maintaining FP32 for sensitive calculations:

1. **BF16 Mixed Precision**:
   - Default when `--mixed_precision` is enabled and hardware supports BF16
   - More numerically stable than FP16
   
2. **FP16 Mixed Precision**:
   - Enabled with `--use_fp16`
   - Higher risk of numerical instability
   
3. **Pure BF16**:
   - Enabled with `--fsdp_config.pure_bf16`
   - Moves the entire model and optimizer states to BF16

### Other Optimizations

- **Fast Kernels**: Enable Flash Attention and Xformer memory-efficient kernels with `--use_fast_kernels`
- **Gradient Accumulation**: Simulate larger batch sizes with `--gradient_accumulation_steps`
- **Gradient Clipping**: Control gradient magnitudes with `--gradient_clipping` and `--gradient_clipping_threshold`

Sources: [src/llama_cookbook/finetuning.py:119-136](), [src/llama_cookbook/utils/fsdp_utils.py:90-123](), [src/docs/multi_gpu.md:40-46]()

## Practical Usage Examples

### Single-GPU Fine-tuning with LoRA

For fine-tuning a Llama 3 8B model on a single GPU using LoRA and 8-bit quantization:

```bash
python -m llama_cookbook.finetuning \
  --use_peft \
  --peft_method lora \
  --quantization 8bit \
  --use_fp16 \
  --model_name /path/to/model/8B \
  --output_dir /path/to/save/model
```

### Multi-GPU Fine-tuning with LoRA and FSDP

For distributed fine-tuning across 4 GPUs:

```bash
torchrun --nnodes 1 --nproc_per_node 4 \
  finetuning.py \
  --enable_fsdp \
  --model_name /path/to/model/8B \
  --use_peft \
  --peft_method lora \
  --output_dir /path/to/save/model
```

### QLoRA with FSDP (for larger models)

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 \
torchrun --nnodes 1 --nproc_per_node 4 \
  finetuning.py \
  --enable_fsdp \
  --quantization 4bit \
  --model_name /path/to/model/70B \
  --mixed_precision False \
  --low_cpu_fsdp \
  --use_peft \
  --peft_method lora \
  --output_dir /path/to/save/model
```

Sources: [src/docs/single_gpu.md:18-65](), [src/docs/multi_gpu.md:22-64]()

## Memory Efficiency Comparison

The following table compares memory requirements for different fine-tuning approaches with a Llama 7B model:

| Approach | Trainable Parameters | Peak GPU Memory | Min Hardware Requirement |
|----------|---------------------|----------------|--------------------------|
| Full Fine-tuning | 7B (100%) | ~28GB | Multiple A100s or H100s |
| LoRA | ~5-10M (<0.2%) | ~10GB | Single A10 |
| QLoRA (4-bit) | ~5-10M (<0.2%) | ~6GB | Single RTX 3090 |
| LoRA + FSDP (4 GPUs) | ~5-10M (<0.2%) | ~7GB per GPU | 4x A10 or similar |

This demonstrates how PEFT methods enable fine-tuning of large language models on consumer hardware that would otherwise require specialized datacenter GPUs.

## Best Practices and Troubleshooting

### PEFT Method Selection

- Use **LoRA** as the default PEFT method for most use cases
- Use **QLoRA** when memory is severely constrained or for very large models
- Consider full fine-tuning only when task requires extensive modification of the base model behavior

### Common Issues and Solutions

1. **OOM (Out of Memory) Errors**:
   - Try reducing batch size
   - Enable stronger quantization (4-bit instead of 8-bit)
   - Enable gradient accumulation to simulate larger batch sizes
   - When using FSDP, set environment variable `PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True'` to help with memory fragmentation

2. **FSDP+PEFT Compatibility**:
   - Llama Adapter is not supported with FSDP
   - 8-bit quantization is not supported with FSDP (use 4-bit instead)
   - Use PyTorch nightlies for PEFT+FSDP compatibility

3. **Slow Training**:
   - Enable Flash Attention with `--use_fast_kernels`
   - Use BF16 precision when hardware supports it
   - Consider batching strategy (packing vs padding)

Sources: [src/docs/FAQ.md:1-55](), [src/docs/multi_gpu.md:22-24]()

## Conclusion

PEFT methods are essential tools for fine-tuning large language models efficiently in the Llama Cookbook. They drastically reduce memory requirements and computational costs while maintaining most of the performance benefits of full fine-tuning. When combined with other optimization techniques like quantization and mixed precision, they enable fine-tuning even the largest models on relatively modest hardware.

The Llama Cookbook provides a comprehensive set of PEFT methods and optimization techniques that work together with both single-GPU and distributed training setups, making state-of-the-art LLM fine-tuning accessible to a wider range of users and hardware configurations.

---

# Page: LoRA and QLoRA

# LoRA and QLoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)

</details>



This document provides a comprehensive overview of Low-Rank Adaptation (LoRA) and Quantized Low-Rank Adaptation (QLoRA) implementation in the Llama Cookbook. These are parameter-efficient fine-tuning (PEFT) methods that enable adapting large language models with significantly reduced computational and memory requirements compared to full fine-tuning. For information about other quantization strategies beyond QLoRA, see [Quantization Strategies](#6.2).

## Introduction to LoRA and QLoRA

LoRA (Low-Rank Adaptation) is a technique that significantly reduces the number of trainable parameters when fine-tuning large language models. Rather than updating all model weights during fine-tuning, LoRA freezes the original model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture.

QLoRA (Quantized LoRA) extends this approach by applying quantization to the frozen base model weights (typically to 4-bit precision), further reducing the memory footprint while maintaining fine-tuning quality.

```mermaid
graph TD
    subgraph "Parameter-Efficient Fine-Tuning Methods"
        A["LoRA (Low-Rank Adaptation)"]
        B["QLoRA (Quantized LoRA)"]
        C["Other PEFT Methods"]
        A --> B
    end
    
    subgraph "Benefits"
        D["Reduced Memory Usage"]
        E["Faster Training"]
        F["Smaller Storage Requirements"]
        G["Comparable Performance to Full Fine-tuning"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    B --> D
    B --> F
```

Sources: [src/docs/single_gpu.md:1-35](), [src/docs/multi_gpu.md:1-22]()

## How LoRA Works

LoRA works by decomposing weight updates into low-rank matrices. In mathematical terms, instead of learning the full weight update ΔW, LoRA parameterizes it as:

ΔW = A × B

Where:
- A is a matrix of size d × r
- B is a matrix of size r × k
- r is the rank (typically much smaller than d and k)

This reduces the number of trainable parameters from d × k to r × (d + k), which can be orders of magnitude smaller for large models.

```mermaid
graph TD
    subgraph "Original Model Architecture"
        I["Input"] --> P["Pre-trained Weights (Frozen)"]
        P --> O["Output"]
    end
    
    subgraph "LoRA Adaptation"
        I2["Input"] --> P2["Pre-trained Weights (Frozen)"]
        I2 --> L["LoRA Path"]
        L --> A["Matrix A (trainable)"]
        A --> B["Matrix B (trainable)"]
        B --> M["Merge Point (+)"]
        P2 --> M
        M --> O2["Output"]
    end
    
    classDef frozen fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef trainable fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class P,P2 frozen;
    class A,B trainable;
```

Sources: [src/docs/single_gpu.md:1-35](), [requirements.txt:1-30]()

### QLoRA Extension

QLoRA extends LoRA by:

1. Quantizing the base model weights (typically to 4-bit precision)
2. Using a technique called Double Quantization to save additional memory
3. Employing a memory-efficient dequantization procedure
4. Maintaining LoRA adapters in full 16-bit precision

This approach further reduces memory requirements while still achieving performance comparable to full-precision fine-tuning.

```mermaid
graph TD
    subgraph "QLoRA Process"
        A["Original Pre-Trained Model"] -->|"Quantize to 4-bit"| B["Quantized Base Model (Frozen)"]
        B --> C["Load into GPU Memory"]
        C -->|"Forward Pass"| D["Dequantize on-the-fly"]
        D --> E["Add Low-Rank Adapters\n(Full 16-bit Precision)"]
        E --> F["Output"]
        G["LoRA Adapter Modules\n(Trainable)"] --> E
    end
    
    subgraph "Memory Savings Components"
        H["4-bit Quantization"]
        I["Double Quantization"]
        J["Memory-efficient Dequantization"]
        K["NF4 (Normal Float 4) Data Type"]
    end
    
    H -.-> B
    I -.-> B
    J -.-> D
    K -.-> B
```

Sources: [src/docs/single_gpu.md:18-22](), [requirements.txt:3-10]()

## Implementation in Llama Cookbook

In the Llama Cookbook, LoRA and QLoRA are implemented using the `peft` and `bitsandbytes` libraries, with integrated support in the fine-tuning infrastructure.

```mermaid
graph LR
    subgraph "Llama Cookbook Fine-tuning System"
        A["finetuning.py"] --> B["Training Configuration"]
        B --> C["Model Loading"]
        B --> D["PEFT Configuration"]
        D --> E["LoRA Configuration"]
        
        B -->|"if quantization=int4/8bit"| F["Quantization"]
        
        E --> G["Training Loop"]
        F --> G
        
        C --> H["Base Model"]
        H --> I["PEFT Model Wrapper"]
        E --> I
    end
    
    subgraph "External Libraries"
        J["peft"]
        K["bitsandbytes"]
        L["loralib"]
        M["transformers"]
    end
    
    J -.-> E
    J -.-> I
    K -.-> F
    L -.-> E
    M -.-> H
```

Sources: [requirements.txt:1-30](), [src/docs/single_gpu.md:1-35](), [src/docs/multi_gpu.md:1-22]()

### Key Configuration Parameters

The following table shows the main parameters for configuring LoRA/QLoRA in the Llama Cookbook:

| Parameter | Description | Default Value | Used For |
|-----------|-------------|---------------|----------|
| `use_peft` | Enable PEFT methods | `False` | Both LoRA and QLoRA |
| `peft_method` | PEFT method to use | `"lora"` | LoRA, QLoRA |
| `quantization` | Quantization level | `None` | QLoRA (use "int4") |
| `quantization_config.quant_type` | Quantization type | `"nf4"` | QLoRA (Normal Float 4) |
| `lora_r` | Rank of LoRA matrices | `16` | Both LoRA and QLoRA |
| `lora_alpha` | Scaling factor | `32` | Both LoRA and QLoRA |
| `lora_dropout` | Dropout rate | `0.05` | Both LoRA and QLoRA |

Sources: [src/docs/single_gpu.md:26-31](), [getting-started/finetuning/README.md:69-73]()

## Usage Guide

### Running LoRA on a Single GPU

To run fine-tuning with LoRA on a single GPU:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --model_name /path_to_model/8B --output_dir ./lora_output
```

To enable 8-bit quantization (for additional memory savings):

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --model_name /path_to_model/8B --output_dir ./lora_output
```

Sources: [src/docs/single_gpu.md:16-35](), [getting-started/finetuning/singlegpu_finetuning.md:16-24]()

### Running QLoRA on a Single GPU

To run fine-tuning with QLoRA:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization int4 --quantization_config.quant_type nf4 --model_name /path_to_model/8B --output_dir ./qlora_output
```

Sources: [src/docs/single_gpu.md:18-24](), [getting-started/finetuning/singlegpu_finetuning.md:18-20]()

### Running LoRA with Multi-GPU FSDP

For multi-GPU training with LoRA and Fully Sharded Data Parallel (FSDP):

```bash
torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --model_name /path_to_model/8B --use_peft --peft_method lora --output_dir ./lora_fsdp_output
```

Sources: [src/docs/multi_gpu.md:21-46](), [getting-started/finetuning/multigpu_finetuning.md:33-47]()

### Running QLoRA with Multi-GPU FSDP

For multi-GPU training with QLoRA and FSDP (tested on 4 H100 GPUs):

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --quantization int4 --model_name /path_to_model/70B --mixed_precision False --low_cpu_fsdp --use_peft --peft_method lora --output_dir ./qlora_fsdp_output
```

Sources: [src/docs/multi_gpu.md:58-64](), [getting-started/finetuning/multigpu_finetuning.md:21-27]()

## Fine-tuning Workflow

The following diagram illustrates the complete workflow for fine-tuning with LoRA/QLoRA in the Llama Cookbook:

```mermaid
flowchart TD
    A["Select Model\n(Llama 2, 3, etc.)"] --> B["Choose Fine-tuning Method"]
    B -->|"Memory Constrained"| C["QLoRA (4-bit)"]
    B -->|"More Memory Available"| D["LoRA (8-bit)"]
    B -->|"Multiple GPUs"| E["LoRA with FSDP"]
    
    C --> F["Configure Parameters\n- lora_r\n- lora_alpha\n- lora_dropout"]
    D --> F
    E --> F
    
    F --> G["Prepare Dataset"]
    G --> H["Run Fine-tuning Script\nwith Appropriate Flags"]
    
    H -->|"Single GPU QLoRA"| I["python -m llama_cookbook.finetuning\n--use_peft --peft_method lora\n--quantization int4"]
    H -->|"Single GPU LoRA"| J["python -m llama_cookbook.finetuning\n--use_peft --peft_method lora"]
    H -->|"Multi-GPU LoRA"| K["torchrun --nproc_per_node N\nfinetuning.py --enable_fsdp\n--use_peft --peft_method lora"]
    
    I --> L["Trained PEFT Model"]
    J --> L
    K --> L
    
    L --> M["Run Inference\nwith PEFT Model"]
```

Sources: [src/docs/single_gpu.md:16-66](), [src/docs/multi_gpu.md:16-88](), [getting-started/finetuning/README.md:1-117]()

## Memory and Performance Considerations

### Memory Usage

QLoRA significantly reduces the memory requirements for fine-tuning large language models:

| Model Size | Full Fine-tuning | LoRA (16-bit) | LoRA (8-bit) | QLoRA (4-bit) |
|------------|------------------|---------------|--------------|---------------|
| 7B         | ~28 GB           | ~14 GB        | ~9 GB        | ~5 GB         |
| 13B        | ~52 GB           | ~26 GB        | ~16 GB       | ~10 GB        |
| 70B        | ~280 GB          | ~140 GB       | ~85 GB       | ~48 GB        |

### GPU Requirements

Based on the repository documentation, here are some GPU configurations that have been tested:

| Technique | Model Size | GPU Configuration |
|-----------|------------|------------------|
| LoRA      | 8B         | Single consumer GPU (e.g., A10) |
| QLoRA     | 70B        | 4 H100 GPUs with FSDP |
| LoRA + FSDP | 70B      | 8-16 A100 (80GB) GPUs |
| Full Fine-tuning | 405B | Multiple nodes with multiple GPUs |

Sources: [src/docs/FAQ.md:26-28](), [src/docs/multi_gpu.md:60-70](), [getting-started/finetuning/multigpu_finetuning.md:65-69]()

## Key Source Files

For users wanting to explore the implementation details, here are the key files related to LoRA and QLoRA in the Llama Cookbook:

1. Main fine-tuning script: `src/llama_cookbook/finetuning.py`
2. PEFT configuration: `src/llama_cookbook/configs/peft.py`
3. Training configuration: `src/llama_cookbook/configs/training.py`
4. Example usage scripts in `getting-started/finetuning/`

Sources: [src/docs/single_gpu.md:70-73](), [src/docs/multi_gpu.md:118-121](), [getting-started/finetuning/README.md:23-74]()

## Additional Optimizations

When using LoRA or QLoRA, you can further optimize performance with:

1. **Flash Attention and Xformer Memory-Efficient Kernels**: Enable with `--use_fast_kernels`
2. **Mixed Precision**: Use BF16 instead of FP16 for better numerical stability
3. **Gradient Accumulation**: Increase effective batch size without increasing memory usage with `--gradient_accumulation_steps`

Sources: [src/docs/multi_gpu.md:40-46](), [getting-started/finetuning/README.md:64-65]()

## Troubleshooting and FAQ

### CUDA Memory Fragmentation

When using PEFT methods, especially with checkpointing, you might experience CUDA memory fragmentation leading to out-of-memory errors. Use the environment variable:

```bash
export PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True'
```

This helps better manage memory fragmentation (available in PyTorch nightlies).

Sources: [src/docs/FAQ.md:31-39]()

### Import Errors During Inference

If encountering import errors when running inference with LoRA models, verify CUDA environment variables are set correctly:

```bash
export CUDA_HOME="/usr/local/cuda-11.8"
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib:$CUDA_HOME/lib64:$LD_LIBRARY_PATH
```

Sources: [src/docs/FAQ.md:47-55]()

---

# Page: Quantization Strategies

# Quantization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/modal/many-llamas-human-eval/README.md](3p-integrations/modal/many-llamas-human-eval/README.md)
- [UPDATES.md](UPDATES.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/README.md](src/README.md)
- [src/docs/FAQ.md](src/docs/FAQ.md)
- [src/docs/multi_gpu.md](src/docs/multi_gpu.md)
- [src/docs/single_gpu.md](src/docs/single_gpu.md)

</details>



This document provides an in-depth overview of the quantization techniques supported in the Llama Cookbook, including implementation details, usage examples, and best practices. Quantization is essential for running large language models efficiently on hardware with limited memory. For details on parameter-efficient fine-tuning methods that are often combined with quantization, see [LoRA and QLoRA](#6.1).

## Introduction to Quantization

Quantization reduces the precision of model weights from higher-precision formats (typically 32-bit floating point) to lower-precision formats such as 8-bit integers (int8) or 4-bit integers (int4). This technique significantly reduces memory requirements, allowing large language models to run on consumer-grade hardware and enabling larger batch sizes during training.

The Llama Cookbook implements quantization primarily through the `bitsandbytes` library, which provides efficient kernels for quantized operations.

Sources:
- [requirements.txt:5]()
- [src/docs/single_gpu.md:7-8]()

## Supported Quantization Types

### Integer Quantization

The Llama Cookbook supports two primary quantization levels:

| Quantization Level | CLI Parameter | Memory Reduction | Use Case |
|--------------------|---------------|------------------|----------|
| 8-bit (int8) | `--quantization 8bit` | ~2x | Good balance between performance and accuracy |
| 4-bit (int4) | `--quantization int4` or `--quantization 4bit` | ~8x | Maximum memory efficiency |

### QLoRA (Quantized Low-Rank Adaptation)

QLoRA combines 4-bit quantization with Low-Rank Adaptation, enabling fine-tuning of large models on limited hardware. To enable QLoRA:

1. Set quantization to 4-bit (`--quantization int4`)
2. Enable PEFT with LoRA (`--use_peft --peft_method lora`)

This combination allows fine-tuning models as large as 70B parameters on consumer hardware.

Sources:
- [src/docs/single_gpu.md:20-24]()
- [src/docs/multi_gpu.md:58-64]()

## Quantization Decision Workflow

### Choosing the Right Quantization Strategy

```mermaid
flowchart TD
    A["Quantization Decision Start"] --> B{"Available GPU Memory?"}
    B -->|"High (>40GB)"| C["Standard Fine-tuning\nFP16/BF16"]
    B -->|"Medium (10-40GB)"| D["8-bit Quantization\n+ LoRA"]
    B -->|"Low (<10GB)"| E["4-bit Quantization\n(QLoRA)"]
    
    C --> F{"Multiple GPUs?"}
    D --> F
    E --> F
    
    F -->|"Yes"| G{"FSDP Compatible?"}
    F -->|"No"| H["Single GPU Setup"]
    
    G -->|"Yes"| I["FSDP with Quantization"]
    G -->|"No"| J["Note: int8 not supported\nwith FSDP"]
    
    H --> K["Use --quantization flag"]
    I --> L["Use --quantization flag\nwith --enable_fsdp"]
```

Sources:
- [src/docs/single_gpu.md:9-10]()
- [src/docs/multi_gpu.md:22-23]()

## Implementation in Codebase

### Quantization Integration Flow

```mermaid
graph TD
    A["finetuning.py"] --> B["Parse Arguments\n--quantization parameter"]
    B --> C{"Quantization\nEnabled?"}
    
    C -->|"No"| D["Standard Model Loading"]
    C -->|"Yes"| E{"Quantization\nType?"}
    
    E -->|"8bit"| F["Load with Int8\nbitsandbytes"]
    E -->|"int4/4bit"| G["Load with Int4\nbitsandbytes"]
    
    F --> H{"PEFT Enabled?"}
    G --> H
    D --> H
    
    H -->|"Yes"| I["Apply LoRA\n(QLORA if using int4)"]
    H -->|"No"| J["Standard Fine-tuning"]
    
    I --> K["Training Loop"]
    J --> K
```

Quantization is implemented in the codebase through a boolean flag in the training configuration and specified as a command-line parameter when running fine-tuning scripts.

Sources:
- [src/docs/single_gpu.md:28-33]()
- [src/docs/multi_gpu.md:154]()

## Usage Examples

### Single GPU with 8-bit Quantization

For fine-tuning on a single GPU using 8-bit quantization:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization 8bit --use_fp16 --model_name /path/to/model --output_dir /output/path
```

This approach allows fine-tuning of models like Llama 3 8B on consumer-grade GPUs such as an A10.

### Single GPU with QLoRA (4-bit)

For maximum memory efficiency using QLoRA:

```bash
python -m llama_cookbook.finetuning --use_peft --peft_method lora --quantization int4 --model_name /path/to/model --output_dir /output/path
```

### Multi-GPU with QLoRA and FSDP

For fine-tuning large models like 70B using FSDP and QLoRA:

```bash
FSDP_CPU_RAM_EFFICIENT_LOADING=1 ACCELERATE_USE_FSDP=1 torchrun --nnodes 1 --nproc_per_node 4 finetuning.py --enable_fsdp --quantization 4bit --model_name /path/to/model --mixed_precision False --low_cpu_fsdp --use_peft --peft_method lora --output_dir /output/path
```

**Important**: Standard int8 quantization from `bitsandbytes` is currently not supported with FSDP.

Sources:
- [src/docs/single_gpu.md:22-24]()
- [src/docs/multi_gpu.md:62-64]()
- [src/docs/single_gpu.md:9-10]()

## Model Size and Quantization Recommendations

| Model Size | Hardware | Recommended Quantization |
|------------|----------|--------------------------|
| 3B-8B      | Single GPU (≥10GB VRAM) | 8-bit + LoRA |
| 8B-13B     | Single GPU (<10GB VRAM) | 4-bit + LoRA (QLoRA) |
| 13B-70B    | Single GPU | 4-bit + LoRA (QLoRA) |
| 70B        | Multiple GPUs | 4-bit + LoRA with FSDP |

Sources:
- [src/docs/FAQ.md:21-28]()
- [src/docs/single_gpu.md:9-10]()

## Configuration Options

In the training configuration file, quantization is controlled through:

```python
quantization: bool = False  # Enable/disable quantization
```

When using the command line, you can specify the quantization level:
- `--quantization 8bit` for 8-bit quantization
- `--quantization int4` or `--quantization 4bit` for 4-bit quantization

Sources:
- [src/docs/single_gpu.md:104]()
- [src/docs/multi_gpu.md:154]()

## Limitations and Considerations

When implementing quantization strategies in your workflow, be aware of these important limitations:

1. **FSDP Compatibility**: Standard int8 quantization from `bitsandbytes` is not currently supported with FSDP.

2. **Accuracy Impact**: More aggressive quantization (particularly 4-bit) may affect model output quality depending on the task.

3. **QLoRA Requirements**: To implement QLoRA properly, you must combine 4-bit quantization with the LoRA PEFT method.

4. **Memory Planning**: Remember to account for memory requirements of other components (activations, gradients) when selecting a quantization strategy.

5. **Hardware Compatibility**: Some quantization methods may perform differently across GPU architectures. The examples in the cookbook have been tested on A10, A100, and H100 GPUs.

Sources:
- [src/docs/multi_gpu.md:22-23]()
- [src/docs/single_gpu.md:20-21]()
- [src/docs/FAQ.md:21-28]()

## Performance Metrics

Quantization provides significant memory savings at the cost of potential accuracy degradation. The table below shows approximate memory requirements for different quantization strategies when fine-tuning Llama models:

| Model Size | No Quantization (FP16) | 8-bit Quantization | 4-bit Quantization (QLoRA) |
|------------|------------------------|--------------------|-----------------------------|
| 8B         | ~16GB                  | ~8GB               | ~4GB                        |
| 13B        | ~26GB                  | ~13GB              | ~6.5GB                      |
| 70B        | ~140GB                 | ~70GB              | ~35GB                       |

These estimates are for model weights only and do not include memory required for activations, gradients, and optimizer states.

Sources:
- [src/docs/single_gpu.md:9-10]()
- [src/docs/multi_gpu.md:68-70]()

## Related Topics

- For more on Parameter-Efficient Fine-Tuning methods, see [LoRA and QLoRA](#6.1)
- For details on multi-GPU training, see [Multi-GPU Fine-tuning](#2.2)
- For single-GPU training, see [Single-GPU Fine-tuning](#2.1)