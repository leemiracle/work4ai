<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/LLM101n · page 2 Course Structure · fetched 2026-11-19 -->

# Course Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the LLM101n course's chapter structure and learning progression. It outlines how the course systematically builds from fundamental language modeling concepts to a complete, deployable Storyteller AI system with multimodal capabilities. For implementation details of specific components, see [Foundation Concepts](#3) and [System Architecture](#9).

## Course Progression Overview

The LLM101n course follows a progressive, hands-on approach to building a Storyteller AI LLM from scratch. The course is structured into 17 chapters that logically build upon each other, organized into six major learning phases.

```mermaid
graph TD
    subgraph "Course Progression"
        A["Foundation Concepts<br>Ch 1-3"] --> B["Core LLM Architecture<br>Ch 4-6"]
        B --> C["Optimization Techniques<br>Ch 7-11"]
        C --> D["Advanced Inference<br>Ch 12-13"]
        D --> E["Adaptation & Deployment<br>Ch 14-16"]
        E --> F["Multimodal Extensions<br>Ch 17"]
    end
    
    A --- A1["1: Bigram Language Model"]
    A --- A2["2: Micrograd"]
    A --- A3["3: N-gram model"]
    
    B --- B1["4: Attention"]
    B --- B2["5: Transformer"]
    B --- B3["6: Tokenization"]
    
    C --- C1["7: Optimization"]
    C --- C2["8: Device Optimization"]
    C --- C3["9: Precision Optimization"]
    C --- C4["10: Distributed Optimization"]
    C --- C5["11: Datasets"]
    
    D --- D1["12: KV-Cache"]
    D --- D2["13: Quantization"]
    
    E --- E1["14: Supervised Fine-Tuning"]
    E --- E2["15: Reinforcement Learning"]
    E --- E3["16: Deployment"]
    
    F --- F1["17: Multimodal"]
```

Sources: [README.md:15-33]()

## Detailed Chapter Structure

The following table provides a detailed overview of each chapter, the primary technical components covered, and the key concepts addressed:

| Chapter | Title | Key Technical Components | Concepts |
|---------|-------|--------------------------|----------|
| 1 | Bigram Language Model | `BigramLanguageModel` | Basic probability, next token prediction |
| 2 | Micrograd | `Value`, `backward()` | Autodiff, backpropagation, gradients |
| 3 | N-gram model | `MLPLanguageModel` | MLP, embeddings, context window |
| 4 | Attention | `SelfAttention` | Softmax, query-key-value, positional encoding |
| 5 | Transformer | `TransformerBlock` | Residual connections, layer normalization, GPT-2 |
| 6 | Tokenization | `minBPE` | Byte pair encoding, vocabulary construction |
| 7 | Optimization | `AdamW` | Weight decay, initialization strategies |
| 8 | Need for Speed I: Device | Hardware optimization | CPU vs GPU acceleration |
| 9 | Need for Speed II: Precision | Mixed precision | fp16, bf16, fp8 training |
| 10 | Need for Speed III: Distributed | `DDP`, `ZeRO` | Distributed training, parallelism |
| 11 | Datasets | `DataLoader` | Data processing, synthetic data generation |
| 12 | Inference I: kv-cache | `KeyValueCache` | Inference optimization, caching |
| 13 | Inference II: Quantization | `quantize_model()` | Model compression, int8/int4 |
| 14 | Finetuning I: SFT | `LoRA`, `PEFT` | Parameter-efficient fine-tuning, chat |
| 15 | Finetuning II: RL | `RLHF`, `PPO`, `DPO` | Reinforcement learning from feedback |
| 16 | Deployment | API, web app | System integration, user interface |
| 17 | Multimodal | `VQVAE`, diffusion | Image generation, multimodal integration |

Sources: [README.md:15-33]()

## Learning Dependencies

This diagram illustrates the technical dependencies between chapters, showing how knowledge builds throughout the course:

```mermaid
graph LR
    subgraph "Technical Learning Path"
        Ch1["Ch1: BigramLanguageModel<br>P(x_next | x_current)"] --> Ch3["Ch3: MLPLanguageModel<br>Embeddings+MLP"]
        Ch2["Ch2: Micrograd<br>Autograd Engine"] --> Ch3
        Ch3 --> Ch4["Ch4: Attention<br>Q,K,V projections"]
        Ch4 --> Ch5["Ch5: TransformerBlock<br>Attention+FFN+LayerNorm"]
        Ch5 --> Ch6["Ch6: minBPE<br>Tokenization"]
        Ch5 --> Ch7["Ch7: AdamW<br>Optimization"]
        Ch7 --> Ch8["Ch8: Device<br>CPU/GPU"]
        Ch8 --> Ch9["Ch9: Precision<br>fp16/bf16"]
        Ch9 --> Ch10["Ch10: Distributed<br>DDP/ZeRO"]
        Ch6 --> Ch11["Ch11: Datasets<br>Data Processing"]
        Ch10 --> Ch11
        Ch5 --> Ch12["Ch12: KV-Cache<br>Inference"]
        Ch12 --> Ch13["Ch13: Quantization<br>int8/int4"]
        Ch11 --> Ch14["Ch14: SFT<br>PEFT/LoRA"]
        Ch14 --> Ch15["Ch15: RL<br>RLHF/PPO/DPO"]
        Ch13 --> Ch16["Ch16: Deployment<br>API/Web"]
        Ch15 --> Ch16
        Ch16 --> Ch17["Ch17: Multimodal<br>VQVAE/Diffusion"]
    end
```

Sources: [README.md:15-33]()

## Storyteller AI System Architecture

This diagram shows how the components learned throughout the course come together to form the Storyteller AI system:

```mermaid
graph TD
    subgraph "Storyteller AI System Components"
        User["User"] -->|"Prompts"| WebUI["Web Interface<br>(Ch 16)"]
        WebUI -->|"API calls"| StoryModel["StorytellerModel<br>(Integration of all components)"]
        StoryModel -->|"Tokenizes input"| Tokenizer["minBPE Tokenizer<br>(Ch 6)"]
        Tokenizer -->|"Token IDs"| Transformer["Transformer Model<br>(Ch 4-5)"]
        Transformer -->|"Uses"| KVCache["KV-Cache<br>(Ch 12)"]
        Transformer -->|"Optimized with"| Quant["Quantization<br>(Ch 13)"]
        Transformer -->|"Adapted via"| Finetune["SFT/RL Fine-tuning<br>(Ch 14-15)"]
        Transformer -->|"Generates logits"| Generator["Text Generation<br>(Ch 1-3 foundations)"]
        Generator -->|"Token IDs"| Decoder["Tokenizer.decode()<br>(Ch 6)"]
        Decoder -->|"Text output"| WebUI
        
        ImageGen["Image Generation<br>(Ch 17)"] -->|"Illustrates stories"| WebUI
        DataProc["Dataset Processing<br>(Ch 11)"] -->|"Trains"| Transformer
        OptimTech["Optimization Techniques<br>(Ch 7-10)"] -->|"Improves"| Transformer
    end
```

Sources: [README.md:15-33]()

## Skill Development Progression

The course systematically builds technical skills across several domains:

1. **Language Modeling Fundamentals** (Ch 1-3)
   - Probability-based language modeling
   - Neural network fundamentals
   - Backpropagation and gradient descent

2. **Deep Learning Architecture** (Ch 4-6)
   - Attention mechanisms
   - Transformer architecture
   - Tokenization techniques

3. **Training Optimization** (Ch 7-11)
   - Optimization algorithms
   - Hardware acceleration
   - Precision techniques
   - Distributed training
   - Dataset management

4. **Inference Optimization** (Ch 12-13)
   - Speed improvements
   - Memory efficiency
   - Model compression

5. **Model Adaptation and Deployment** (Ch 14-16)
   - Fine-tuning techniques
   - Reinforcement learning
   - System integration
   - Web application development

6. **Multimodal Extensions** (Ch 17)
   - Image generation
   - Text-to-image models

Sources: [README.md:15-33]()

## Project Milestones

Throughout the course, students achieve several key project milestones:

1. **Simple Language Model** (After Ch 3)
   - Functional N-gram language model capable of generating simple text

2. **Basic Transformer** (After Ch 6)
   - Complete transformer architecture with tokenization

3. **Optimized Training Pipeline** (After Ch 11)
   - Efficient training system utilizing hardware acceleration and optimized data loading

4. **Efficient Inference Engine** (After Ch 13)
   - Optimized inference with KV-cache and quantization

5. **Interactive Chat System** (After Ch 15)
   - Fine-tuned model with improved responses through reinforcement learning

6. **Deployed Web Application** (After Ch 16)
   - Functional web interface for interacting with the Storyteller AI

7. **Complete Storyteller AI** (After Ch 17)
   - Multi-modal system capable of generating and illustrating stories

Sources: [README.md:15-33]()

## Appendix Topics

The course includes additional topics that are integrated throughout the chapters:

- Programming languages (Assembly, C, Python)
- Data types (Integer, Float, String - ASCII, Unicode, UTF-8)
- Tensor operations (shapes, views, strides, contiguous)
- Deep Learning frameworks (PyTorch, JAX)
- Neural Network Architecture variations (GPT versions, Llama, MoE)
- Multimodal techniques (VQVAE, VQGAN, diffusion)

Sources: [README.md:35-44]()

---

