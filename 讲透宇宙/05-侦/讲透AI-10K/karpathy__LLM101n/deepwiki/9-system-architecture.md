<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/LLM101n · page 9 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm101n.jpg](llm101n.jpg)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the complete LLM system architecture in the LLM101n repository, explaining how various components interact to create a functioning Storyteller AI Large Language Model. It describes the architectural relationships between core subsystems and illustrates the flow of data and processes throughout the entire system. For information about specific components like tokenization techniques, see [Tokenization Techniques](#3.3), or for detailed optimization methods, refer to [Optimization and Performance](#4).

Sources: [README.md:13-34]()

## High-Level System Architecture

The Storyteller AI system architecture follows a modular design that progresses from foundational elements to advanced capabilities, mirroring the educational progression of the course itself.

```mermaid
graph TD
    subgraph "LLM System Architecture"
        U["User Interface"] -->|"prompts"| W["Web Application"]
        W -->|"requests"| A["API Layer"]
        A -->|"input tokens"| I["Inference Engine"]
        
        I --> K["KV-Cache"]
        I --> Q["Quantization"]
        I -->|"queries"| M["LLM Core"]
        
        M --> T["Tokenizer<br>(minBPE)"]
        M --> AT["Attention<br>Mechanism"]
        M --> TR["Transformer<br>Architecture"]
        
        P["Training Pipeline"] -->|"updates"| M
        F["Finetuning<br>Mechanisms"] -->|"adapts"| M
        
        M -->|"generates"| O["Output Tokens"]
        O -->|"processes through"| I
        I -->|"responds via"| A
        A -->|"delivers to"| W
        W -->|"renders for"| U
        
        MM["Multimodal<br>Extensions"] -.->|"enhances"| M
    end
```

This diagram shows the high-level architecture of the complete Storyteller AI system, from user interface to the core model components, illustrating how requests flow through the system and responses are generated.

Sources: [README.md:13-34]()

## Core Model Architecture

The core of the LLM system is built on the transformer architecture, which processes tokenized input through multiple layers of attention and feed-forward networks.

```mermaid
graph TD
    subgraph "Core LLM Components"
        I["Input Text"] -->|"tokenizes"| T["Tokenizer<br>(minBPE)"]
        T -->|"token IDs"| E["Embedding Layer"]
        E -->|"embedded tokens"| P["Positional Encoding"]
        
        P -->|"positioned embeddings"| TF["Transformer Block"]
        
        subgraph "Transformer Block"
            A["Multi-Head<br>Attention"] --> R1["Residual<br>Connection"]
            R1 --> LN1["LayerNorm"]
            LN1 --> FF["Feed-Forward<br>Network"]
            FF --> R2["Residual<br>Connection"]
            R2 --> LN2["LayerNorm"]
        end
        
        TF -->|"repeats N times"| TF2["Transformer Blocks"]
        TF2 -->|"encoded representation"| LM["Language Model Head"]
        LM -->|"token probabilities"| O["Output Text"]
    end
```

The diagram illustrates the transformer-based architecture at the core of the Storyteller AI system, showing how input text is processed through tokenization, embedding, and multiple transformer blocks before generating output.

Sources: [README.md:17-26]()

## Training and Optimization Architecture

The training pipeline incorporates multiple optimization techniques to efficiently train the LLM on available hardware.

```mermaid
graph TD
    subgraph "Training & Optimization Architecture"
        D["Dataset"] -->|"loads"| DL["Data Loader"]
        DL -->|"batches"| P["Preprocessing"]
        P -->|"prepared data"| M["Model"]
        
        M -->|"forward pass"| L["Loss Calculation"]
        L -->|"backward pass"| G["Gradient Calculation"]
        
        G -->|"updates"| O["Optimizer<br>(AdamW)"]
        
        subgraph "Optimization Techniques"
            I["Initialization<br>Strategies"]
            MP["Mixed Precision<br>(fp16, bf16)"]
            DO["Distributed Optimization<br>(DDP, ZeRO)"]
        end
        
        I -->|"initializes"| M
        MP -->|"accelerates"| M
        DO -->|"scales"| M
        
        O -->|"optimizes"| M
    end
```

This diagram shows the training and optimization architecture, illustrating how data flows through the training pipeline and the various optimization techniques applied to improve training efficiency.

Sources: [README.md:27-28]()

## Inference Architecture

The inference architecture focuses on optimizing the model for efficient generation during deployment.

```mermaid
graph TD
    subgraph "Inference Architecture"
        P["Prompt"] -->|"tokenizes"| T["Tokenizer"]
        T -->|"token IDs"| M["Model"]
        
        subgraph "Inference Optimizations"
            K["KV-Cache"] -->|"accelerates"| M
            Q["Quantization"] -->|"reduces memory"| M
        end
        
        M -->|"generates"| NT["Next Token"]
        NT -->|"feeds back to"| M
        
        NT -->|"accumulates into"| R["Response"]
        R -->|"detokenizes"| D["Detokenizer"]
        D -->|"produces"| O["Output Text"]
    end
```

The diagram illustrates the inference architecture, showing how prompts are processed and how optimizations like KV-cache and quantization improve generation efficiency.

Sources: [README.md:28-29]()

## Adaptation Architecture

The adaptation architecture demonstrates how pre-trained models can be fine-tuned for specific tasks.

```mermaid
graph TD
    subgraph "Adaptation Architecture"
        PM["Pre-trained Model"] --> FT["Fine-tuning"]
        
        subgraph "Fine-tuning Methods"
            SFT["Supervised Fine-Tuning<br>(SFT)"]
            PEFT["Parameter-Efficient<br>Fine-Tuning (PEFT)"]
            LoRA["Low-Rank Adaptation<br>(LoRA)"]
            RL["Reinforcement Learning<br>(RLHF, PPO, DPO)"]
        end
        
        SFT -->|"adapts"| FT
        PEFT -->|"efficiently tunes"| FT
        LoRA -->|"reduces parameters"| FT
        RL -->|"aligns with"| FT
        
        FT -->|"produces"| TM["Task-Specific Model"]
        TM -->|"deployed as"| ST["Storyteller AI"]
    end
```

This diagram shows the adaptation architecture, illustrating various fine-tuning methods used to adapt pre-trained models for the specific task of storytelling.

Sources: [README.md:30-31]()

## Deployment Architecture

The deployment architecture shows how the trained and fine-tuned model is deployed as a web application.

```mermaid
graph TD
    subgraph "Deployment Architecture"
        M["Fine-tuned Model"] -->|"serves"| API["API Layer"]
        API -->|"exposes"| E["Endpoints"]
        
        E -->|"accessed by"| W["Web Application"]
        W -->|"provides"| UI["User Interface"]
        
        UI -->|"interacts with"| U["User"]
        U -->|"sends prompts to"| UI
        UI -->|"forwards to"| W
        W -->|"requests from"| API
        API -->|"queries"| M
        
        M -->|"generates"| R["Response"]
        R -->|"returns via"| API
        API -->|"delivers to"| W
        W -->|"renders for"| UI
        UI -->|"displays to"| U
    end
```

The diagram illustrates the deployment architecture, showing how the fine-tuned model is served through an API layer and web application to provide an interactive user interface.

Sources: [README.md:32]()

## Multimodal Extensions

The architecture can be extended to support multimodal capabilities, enabling the generation of images alongside text.

```mermaid
graph TD
    subgraph "Multimodal Extensions Architecture"
        T["Text Processing"] -->|"generates"| TR["Text Response"]
        
        T -->|"conditions"| IG["Image Generator"]
        
        subgraph "Image Generation Components"
            VQ["VQVAE<br>(Vector Quantized VAE)"]
            DT["Diffusion Transformer"]
        end
        
        VQ -->|"encodes/decodes"| IG
        DT -->|"generates"| IG
        
        IG -->|"produces"| IR["Image Response"]
        
        TR -->|"combines with"| C["Combined Response"]
        IR -->|"combines with"| C
        
        C -->|"delivers to"| U["User Interface"]
    end
```

This diagram shows the multimodal extensions architecture, illustrating how image generation capabilities can be integrated with the text generation model to create a multimodal Storyteller AI.

Sources: [README.md:33]()

## Complete System Integration

The following diagram shows how all components of the Storyteller AI system integrate to form a complete end-to-end solution.

```mermaid
graph TD
    subgraph "Complete Storyteller AI System"
        U["User"] -->|"interacts with"| UI["User Interface"]
        UI -->|"sends requests to"| W["Web Application"]
        W -->|"communicates with"| API["API Layer"]
        
        API -->|"processes"| I["Inference Pipeline"]
        I -->|"utilizes"| KV["KV-Cache"]
        I -->|"applies"| Q["Quantization"]
        
        I -->|"runs inference on"| M["LLM Core"]
        
        M -->|"tokenizes with"| T["minBPE Tokenizer"]
        M -->|"processes with"| AT["Attention Mechanism"]
        M -->|"structures via"| TR["Transformer Architecture"]
        
        D["Training Data"] -->|"feeds"| TP["Training Pipeline"]
        TP -->|"trains"| M
        
        FT["Fine-tuning Methods"] -->|"adapts"| M
        FT -->|"includes"| SFT["SFT/PEFT/LoRA"]
        FT -->|"includes"| RL["RLHF/PPO/DPO"]
        
        MM["Multimodal Extensions"] -->|"enhances"| M
        MM -->|"includes"| VQ["VQVAE"]
        MM -->|"includes"| DT["Diffusion Transformer"]
        
        M -->|"generates"| R["Response"]
        R -->|"processes through"| I
        I -->|"delivers via"| API
        API -->|"returns to"| W
        W -->|"renders on"| UI
        UI -->|"displays to"| U
    end
```

This comprehensive diagram illustrates the complete integration of all components in the Storyteller AI system, showing data flow from user input to model processing and back to user output, encompassing training, fine-tuning, inference optimization, and multimodal capabilities.

Sources: [README.md:13-34]()

## System Requirements and Dependencies

The Storyteller AI system has specific hardware and software requirements for optimal performance.

| Component | Requirements | Purpose |
|-----------|--------------|---------|
| **Training Infrastructure** | GPU with CUDA support | For efficient model training |
| **Programming Languages** | Python, C, CUDA | Implementation of various components |
| **Deep Learning Frameworks** | PyTorch, JAX | Model implementation and training |
| **Deployment** | Web server, API framework | Serving the model via web interface |
| **Storage** | Sufficient disk space for datasets and models | Storing training data and model weights |
| **Memory** | High RAM capacity | Handling large models during training and inference |

Sources: [README.md:35-44]()

## Development Flow and Component Relationships

The development flow of the Storyteller AI system follows a progressive approach, building from fundamental components to advanced features.

```mermaid
flowchart TD
    subgraph "Development Flow"
        F["Foundation Models<br>- Bigram<br>- N-gram<br>- Micrograd"] --> C["Core Architecture<br>- Attention<br>- Transformer<br>- Tokenization"]
        
        C --> O["Optimization<br>- Initialization<br>- AdamW<br>- Device/Precision<br>- Distributed"]
        
        O --> I["Inference<br>- KV-Cache<br>- Quantization"]
        
        I --> A["Adaptation<br>- SFT/PEFT/LoRA<br>- RLHF/PPO/DPO"]
        
        A --> D["Deployment<br>- API<br>- Web App"]
        
        D --> M["Multimodal<br>- VQVAE<br>- Diffusion"]
    end
```

This diagram illustrates the development flow of the Storyteller AI system, showing how components are built upon each other to create a complete end-to-end solution.

Sources: [README.md:17-34]()

## Conclusion

The System Architecture of the LLM101n repository presents a comprehensive view of how various components interact to create a functioning Storyteller AI system. From foundational language models to advanced multimodal capabilities, the architecture follows a modular and progressive design that enables efficient training, optimization, and deployment of language models. This architectural approach not only facilitates effective learning progression but also demonstrates best practices for building production-ready LLM systems.

Sources: [README.md:13-34]()