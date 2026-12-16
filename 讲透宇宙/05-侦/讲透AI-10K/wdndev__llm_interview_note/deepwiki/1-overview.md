<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The LLM Interview Note repository serves as a comprehensive knowledge base for large language model (LLM) concepts, techniques, and practical insights designed for interview preparation. This overview introduces the repository's structure, purpose, and organization, helping users navigate the extensive collection of LLM-related knowledge efficiently.

## Purpose and Scope

This repository aims to:
1. Provide structured learning materials covering the entire LLM technology stack
2. Offer detailed technical explanations of key LLM concepts
3. Support preparation for technical interviews in the LLM field
4. Serve as a reference guide for practitioners working with large language models

For documentation system details, see [Documentation System](#2).

Sources: [README.md:4-8]()

## Repository Structure

The repository is organized into a hierarchical structure covering fundamental to advanced LLM topics:

```mermaid
flowchart TD
    Home["Home/README"]
    Fundamentals["1. LLM Fundamentals"]
    Architecture["2. LLM Architecture"]
    Training["3. Training Datasets"]
    DistTraining["4. Distributed Training"]
    Finetuning["5. Supervised Fine-tuning"]
    Inference["6. Inference"]
    RL["7. Reinforcement Learning"]
    RAG["8. Retrieval-Augmented Generation"]
    Evaluation["9. LLM Evaluation"]
    Applications["10. LLM Applications"]
    InterviewQ["Real Interview Questions"]
    
    Home --> Fundamentals
    Home --> Architecture
    Home --> Training
    Home --> DistTraining
    Home --> Finetuning
    Home --> Inference
    Home --> RL
    Home --> RAG
    Home --> Evaluation
    Home --> Applications
    Home --> InterviewQ
    
    Fundamentals --> F1["1.1 LLM Development"]
    Fundamentals --> F2["1.2 Tokenization & Word Vectors"]
    Fundamentals --> F3["1.3 Language Model Basics"]
    Fundamentals --> F4["1.4 Deep Learning"]
    
    Architecture --> A1["2.1 Transformer Model"]
    Architecture --> A2["2.2 Attention Mechanisms"]
    Architecture --> A3["2.3 Decoding Strategies"]
    Architecture --> A4["2.4 BERT"]
    Architecture --> A5["2.5 Common LLMs"]
    Architecture --> A6["2.6 MoE"]
```

Sources: [README.md:33-157]()

## Knowledge Base Content Overview

The repository covers the full spectrum of LLM technology, organized into interconnected topic areas:

### 1. LLM Fundamentals
- Historical development of language models
- Tokenization and word embedding techniques
- Basic language model concepts and architectures
- Essential deep learning knowledge relevant to LLMs

### 2. LLM Architecture
- Transformer architecture details
- Attention mechanisms (MHA, MQA, GQA)
- Positional encoding and layer normalization
- Model families (LLaMA, ChatGLM, BERT)
- Mixture of Experts (MoE) architecture

### 3. Distributed Training
- Data parallelism, tensor parallelism, and pipeline parallelism
- DeepSpeed and Megatron frameworks
- Multi-dimensional hybrid parallelism
- Training acceleration techniques

### 4. Fine-tuning Techniques
- Supervised fine-tuning methods
- Parameter-efficient tuning (LoRA, Adapter)
- Prompt engineering strategies
- Practical fine-tuning examples with LLaMA and ChatGLM

### 5. Inference Optimization
- Inference frameworks (vLLM, TensorRT-LLM)
- Decoding strategies
- Quantization techniques
- Performance optimization methods

### 6. Advanced Topics
- Reinforcement Learning from Human Feedback (RLHF)
- Retrieval-Augmented Generation (RAG)
- LLM agents and frameworks
- Evaluation methodologies and benchmarks

Sources: [README.md:35-155]()

## System Architecture and Components

The documentation system is built on the Docsify framework, offering a flexible and responsive interface for accessing the knowledge base:

```mermaid
graph TD
    subgraph "Documentation System"
        index["index.html - Docsify Configuration"]
        navbar["_navbar.md - Top Navigation"]
        sidebar["_sidebar.md - Sidebar Navigation"]
        content["Content Files - Markdown Documents"]
    end
    
    subgraph "Content Organization"
        readme["README.md - Main Content"]
        chapters["Chapter Directories - Topic Categories"]
        topics["Topic Files - Specific Concepts"]
    end
    
    subgraph "Features"
        search["Search Functionality"]
        highlight["Code Highlighting"]
        latex["LaTeX Math Support"]
        diagrams["Mermaid Diagrams"]
    end
    
    index --> navbar
    index --> sidebar
    index --> search
    index --> highlight
    index --> latex
    index --> diagrams
    
    sidebar --> readme
    sidebar --> chapters
    chapters --> topics
    
    User["User"] --> index
    index --> content
    content --> User
```

Sources: [README.md:19-21]()

## LLM Concepts Relationship Map

The following diagram illustrates how the various concepts in the LLM field relate to each other, from fundamental techniques to advanced applications:

```mermaid
flowchart TD
    Transformer["Transformer Architecture"] --> Attention["Attention Mechanisms"]
    Transformer --> PositionalEncoding["Positional Encoding"]
    Transformer --> LayerNorm["Layer Normalization"]
    
    Attention --> MHA["Multi-Head Attention"]
    Attention --> MQA["Multi-Query Attention"]
    Attention --> GQA["Grouped-Query Attention"]
    
    Tokenization["Tokenization"] --> Embedding["Embeddings"]
    Embedding --> PositionalEncoding
    
    LLMArch["LLM Architectures"] --> BERT["BERT (Encoder)"]
    LLMArch --> GPT["Decoder-Only Models"]
    LLMArch --> MoE["Mixture of Experts"]
    
    GPT --> LLaMA["LLaMA Family"]
    GPT --> ChatGLM["ChatGLM Family"]
    
    Training["Training Process"] --> PreTraining["Pre-Training"]
    Training --> FineTuning["Fine-Tuning"]
    Training --> RLHF["RLHF"]
    
    RLHF --> PPO["Proximal Policy Optimization"]
    RLHF --> DPO["Direct Preference Optimization"]
    
    FineTuning --> FullFT["Full Fine-Tuning"]
    FineTuning --> PEFT["Parameter-Efficient Fine-Tuning"]
    
    PEFT --> LoRA["Low-Rank Adaptation"]
    PEFT --> Adapter["Adapter Tuning"]
    PEFT --> Prompting["Prompt Engineering"]
    
    DistTraining["Distributed Training"] --> DataParallel["Data Parallelism"]
    DistTraining --> PipelineParallel["Pipeline Parallelism"]
    DistTraining --> TensorParallel["Tensor Parallelism"]
    
    Inference["Inference Optimization"] --> KVCache["KV Cache"]
    Inference --> Decoding["Decoding Strategies"]
    Inference --> Quantization["Quantization"]
    
    Applications["LLM Applications"] --> RAG["Retrieval-Augmented Generation"]
    Applications --> Agent["LLM Agents"]
    Applications --> CoT["Chain-of-Thought"]
```

Sources: [README.md:35-155]()

## LLM Development Pipeline

This diagram illustrates the typical development pipeline for LLM systems, from data collection to deployment:

```mermaid
flowchart LR
    Data["Training Data"] --> Architecture["Model Architecture"]
    Architecture --> PreTraining["Pre-Training"]
    PreTraining --> SFT["Supervised Fine-Tuning"]
    SFT --> RLHF["RLHF"]
    RLHF --> Deploy["Deployment"]
    Deploy --> Apps["Applications"]
    
    subgraph "Architecture Selection"
        TransformerArch["Transformer Variants"]
        AttentionTypes["Attention Mechanisms"]
        PositionalEncoding["Positional Encoding"]
        LayerNorm["Normalization Methods"]
    end
    
    subgraph "Training Infrastructure"
        DP["Data Parallelism"]
        TP["Tensor Parallelism"]
        PP["Pipeline Parallelism"]
        Frameworks["DeepSpeed/Megatron"]
    end
    
    subgraph "Fine-Tuning Techniques"
        FullFT["Full Fine-Tuning"]
        LoRAFT["LoRA"]
        QLoRAFT["QLoRA"]
        AdapterFT["Adapter Tuning"]
    end
    
    subgraph "Deployment Optimizations"
        QuantDeploy["Quantization"]
        PruningDeploy["Model Pruning"]
        InferenceEngine["Inference Engines"]
        vLLMDeploy["vLLM/TensorRT-LLM"]
    end
    
    Architecture --- ArchitectureSelection["Architecture Selection"]
    ArchitectureSelection --- TransformerArch
    PreTraining --- TrainingInfra["Training Infrastructure"]
    TrainingInfra --- DP
    SFT --- FineTuningTech["Fine-Tuning Techniques"]
    FineTuningTech --- LoRAFT
    Deploy --- DeploymentOpt["Deployment Optimizations"]
    DeploymentOpt --- QuantDeploy
```

Sources: [README.md:35-155]()

## Related Resources

The repository is part of a broader ecosystem of LLM learning resources created by the author:

| Repository | Description |
|------------|-------------|
| [tiny-llm-zh](https://github.com/wdndev/tiny-llm-zh) | Small Chinese LLM for low-resource experimentation |
| [llama3-from-scratch-zh](https://github.com/wdndev/llama3-from-scratch-zh) | Implementation of Llama 3 from scratch with support for official Meta weights |
| [tiny-rag](https://github.com/wdndev/tiny-rag) | Simple RAG system with multi-path retrieval and reranking |
| [ai_interview_note](https://github.com/wdndev/ai_interview_note) | General AI engineering knowledge including deep learning, ML, and recommendation systems |

Sources: [README.md:8-15]()

## How to Use this Resource

1. **Online Reading**: Access the knowledge base at [LLMs Interview Note](http://wdndev.github.io/llm_interview_note)
2. **Interview Preparation**: Focus on the "Real Interview Questions" section for practical examples
3. **Learning Path**: For beginners, start with the LLM fundamentals before progressing to more advanced topics
4. **Reference**: Use the repository as a technical reference when implementing or working with LLM systems

Sources: [README.md:19-21]()

## Contributing and Feedback

The repository welcomes contributions and feedback to improve the content quality. If you find areas that need correction or have suggestions for improvements, please reach out to the author.

Sources: [README.md:24-31]()

---

