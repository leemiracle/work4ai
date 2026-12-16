<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [assets/performance.png](assets/performance.png)
- [tech_memo.md](tech_memo.md)

</details>



This page provides a technical overview of the Qwen repository, which contains code for working with the Qwen (pronounced "Chwen") series of large language models. Qwen is a family of multilingual large language models ranging from 1.8B to 72B parameters, available in both base versions for general language tasks and chat-aligned versions for conversational applications.

For specific information about fine-tuning Qwen models, see [Fine-tuning Guide](#4). For detailed instructions on running inference, see [Inference Guide](#3).

## Model Family Architecture

The Qwen model family consists of base language models and chat-optimized models, each available in multiple parameter sizes and precision formats.

```mermaid
graph TD
    subgraph "Qwen Model Hierarchy"
        Base["Base Models (Qwen)"]
        Chat["Chat Models (Qwen-Chat)"]
        
        Base --> Base1.8B["Qwen-1.8B"]
        Base --> Base7B["Qwen-7B"]
        Base --> Base14B["Qwen-14B"]
        Base --> Base72B["Qwen-72B"]
        
        Chat --> Chat1.8B["Qwen-1.8B-Chat"]
        Chat --> Chat7B["Qwen-7B-Chat"]
        Chat --> Chat14B["Qwen-14B-Chat"]
        Chat --> Chat72B["Qwen-72B-Chat"]
        
        Chat1.8B --> Int4_1.8B["Qwen-1.8B-Chat-Int4"]
        Chat1.8B --> Int8_1.8B["Qwen-1.8B-Chat-Int8"]
        Chat7B --> Int4_7B["Qwen-7B-Chat-Int4"]
        Chat7B --> Int8_7B["Qwen-7B-Chat-Int8"]
        Chat14B --> Int4_14B["Qwen-14B-Chat-Int4"]
        Chat14B --> Int8_14B["Qwen-14B-Chat-Int8"]
        Chat72B --> Int4_72B["Qwen-72B-Chat-Int4"]
        Chat72B --> Int8_72B["Qwen-72B-Chat-Int8"]
    end
```

Sources: [README.md:24-33]()

## Model Characteristics

Qwen models share a common architecture but differ in scale, capabilities, and optimization level. The following table provides an overview of the key characteristics for each model size:

| Model      | Max Context Length | System Prompt Enhancement | Pretrained Tokens | Minimum GPU Memory (Q-LoRA) | Minimum GPU Memory (Int4) | Tool Usage |
|:-----------|:-----------------:|:------------------------:|:----------------:|:---------------------------:|:------------------------:|:----------:|
| Qwen-1.8B  | 32K               | ✅                       | 2.2T             | 5.8GB                       | 2.9GB                    | ✅         |  
| Qwen-7B    | 32K               | ❎                       | 2.4T             | 11.5GB                      | 8.2GB                    | ✅         |   
| Qwen-14B   | 8K                | ❎                       | 3.0T             | 18.7GB                      | 13.0GB                   | ✅         |
| Qwen-72B   | 32K               | ✅                       | 3.0T             | 61.4GB                      | 48.9GB                   | ✅         |

Sources: [README.md:38-44]()

## Repository Structure

The Qwen repository provides various components to support model usage, inference optimization, fine-tuning, and deployment.

```mermaid
graph TD
    subgraph "Repository Overview"
        ModelFiles["Model Files"]
        Utils["Utility Code"]
        Demos["Demo Applications"]
        Finetune["Fine-tuning Scripts"]
        Evaluation["Evaluation Scripts"]
        Deployment["Deployment Tools"]
        
        ModelFiles --> ModelCode["Model Implementation"]
        ModelFiles --> Tokenizer["Tiktoken-based Tokenizer"]
        
        Utils --> GenerationUtils["Generation Utilities"]
        Utils --> QuantizationUtils["Quantization Utilities"]
        
        Demos --> WebDemo["Web Demo (web_demo.py)"]
        Demos --> CLIDemo["CLI Demo (cli_demo.py)"]
        Demos --> OpenAIAPI["OpenAI API (openai_api.py)"]
        
        Finetune --> FullTune["Full Parameter (finetune_ds.sh)"]
        Finetune --> LoRA["LoRA (finetune_lora_*.sh)"]
        Finetune --> QLoRA["Q-LoRA (finetune_qlora_*.sh)"]
        
        Evaluation --> Benchmark["Benchmark Scripts"]
        
        Deployment --> Docker["Docker Deployment"]
        Deployment --> vLLM["vLLM Integration"]
        Deployment --> FastChat["FastChat Integration"]
    end
```

Sources: [README.md:45-57](), [README.md:620-647]()

## User Interface Options

Qwen models can be accessed through multiple interfaces, each providing different levels of integration and functionality.

```mermaid
graph TD
    subgraph "User Interface Options"
        User["User/Developer"]
        
        User --> Libraries["Programming Libraries"]
        User --> Demos["Interactive Demos"]
        User --> APIs["API Services"]
        
        Libraries --> HF["Hugging Face Transformers"]
        Libraries --> MS["ModelScope"]
        
        Demos --> WebUI["Web UI (Gradio)"]
        Demos --> CLI["Command Line Interface"]
        
        APIs --> OpenAIAPI["OpenAI-compatible API"]
        APIs --> DashScope["DashScope API (Alibaba Cloud)"]
        
        HF --> ModelChat["model.chat()"]
        HF --> ModelGen["model.generate()"]
        MS --> ModelChat
        MS --> ModelGen
        
        WebUI --> WebDemoPy["web_demo.py"]
        CLI --> CLIDemoPy["cli_demo.py"]
        OpenAIAPI --> OpenAIPy["openai_api.py"]
    end
```

Sources: [README.md:115-183](), [README.md:245-264](), [README.md:359-407]()

## Key Features

### Long Context Understanding

Qwen models support processing long contexts (up to 32K tokens for most models) through various optimization techniques.

```mermaid
graph LR
    subgraph "Long Context Understanding"
        Input["Long Input Text"]
        
        Input --> NTK["NTK-aware Interpolation"]
        Input --> WindowAttn["Window Attention"]
        Input --> LogNScale["LogN Attention Scaling"]
        
        NTK --> Enhanced["Enhanced Context Processing"]
        WindowAttn --> Enhanced
        LogNScale --> Enhanced
        
        Enhanced --> Output["Coherent Response"]
    end
```

Sources: [README.md:44](), [tech_memo.md:184-208]()

### Quantization Support

Qwen models support different quantization methods to reduce memory footprint and improve inference speed.

```mermaid
graph TD
    subgraph "Quantization Methods"
        BF16["BF16 Precision (Full)"]
        
        BF16 --> Int8["Int8 Quantization"]
        BF16 --> Int4["Int4 Quantization"]
        
        Int8 --> GPTQInt8["GPTQ Int8"]
        Int4 --> GPTQInt4["GPTQ Int4"]
        
        GPTQInt8 --> KVCache["KV Cache Quantization"]
        GPTQInt4 --> KVCache
        
        KVCache --> OptimizedInference["Optimized Inference"]
    end
```

Sources: [README.md:412-521]()

### Tool Usage Capabilities

Qwen models support different methods for tool usage, enabling integration with external systems.

```mermaid
graph TD
    subgraph "Tool Usage Methods"
        Input["User Query"]
        
        Input --> React["ReAct Prompting"]
        Input --> FunctionCall["Function Calling"]
        Input --> HFAgent["HuggingFace Agent"]
        
        React --> ToolSelect["Tool Selection"]
        FunctionCall --> ToolSelect
        HFAgent --> ToolSelect
        
        ToolSelect --> ToolExec["Tool Execution"]
        ToolExec --> Response["Response Generation"]
    end
```

Sources: [README.md:312-327](), [tech_memo.md:312-335]()

## Inference Methods

### Basic Inference with Transformers

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        Input["User Input"]
        Tokenize["Tokenizer.encode()"]
        Model["Model.generate()"]
        Decode["Tokenizer.decode()"]
        Output["Model Output"]
        
        Input --> Tokenize
        Tokenize --> Model
        Model --> Decode
        Decode --> Output
    end
```

Sources: [README.md:139-186](), [README.md:189-222]()

### Chat Interface

```mermaid
flowchart LR
    subgraph "Chat Interface"
        Input["User Message"]
        History["Conversation History"]
        
        Input --> ModelChat["model.chat()"]
        History --> ModelChat
        
        ModelChat --> Response["Assistant Response"]
        ModelChat --> UpdatedHistory["Updated History"]
        
        UpdatedHistory --> NextInput["Next Input"]
        NextInput --> ModelChat
    end
```

Sources: [README.md:167-185]()

### Batch Inference

```mermaid
flowchart TD
    subgraph "Batch Inference Pipeline"
        BatchInput["Multiple User Queries"]
        MakeContext["make_context()"]
        Tokenize["tokenizer()"]
        BatchGenerate["model.generate()"]
        DecodeTokens["decode_tokens()"]
        BatchOutput["Batch Responses"]
        
        BatchInput --> MakeContext
        MakeContext --> Tokenize
        Tokenize --> BatchGenerate
        BatchGenerate --> DecodeTokens
        DecodeTokens --> BatchOutput
    end
```

Sources: [README.md:267-336]()

## Fine-tuning Approaches

Qwen supports multiple fine-tuning approaches to adapt the models to specific tasks or domains.

```mermaid
flowchart TD
    subgraph "Fine-tuning Methods"
        Data["Training Data (JSON)"]
        
        Data --> FullParam["Full Parameter Tuning"]
        Data --> LoRA["LoRA Fine-tuning"]
        Data --> QLoRA["Q-LoRA Fine-tuning"]
        
        FullParam --> DeepSpeed["DeepSpeed ZeRO-3"]
        LoRA --> SingleGPU["Single GPU Training"]
        LoRA --> MultiGPU["Multi-GPU Training"]
        QLoRA --> SingleGPUQ["Single GPU Training"]
        QLoRA --> MultiGPUQ["Multi-GPU Training"]
        
        DeepSpeed --> SaveFull["Save Full Model"]
        SingleGPU --> SaveAdapter["Save LoRA Adapter"]
        MultiGPU --> SaveAdapter
        SingleGPUQ --> SaveAdapterQ["Save Q-LoRA Adapter"]
        MultiGPUQ --> SaveAdapterQ
        
        SaveAdapter --> MergeAdapter["Optional: Merge with Base Model"]
    end
```

Sources: [README.md:621-730]()

## Deployment Options

Qwen models can be deployed in various ways depending on the requirements and available resources.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Model["Qwen Model"]
        
        Model --> Direct["Direct Integration"]
        Model --> Container["Docker Container"]
        Model --> Server["Server Deployment"]
        
        Direct --> Python["Python Application"]
        Direct --> CPU["CPU Deployment (qwen.cpp)"]
        
        Container --> DockerImage["Pre-built Docker Image"]
        
        Server --> vLLM["vLLM Accelerated Inference"]
        Server --> FastChat["FastChat Web UI"]
        Server --> OpenAIAPI["OpenAI-compatible API"]
    end
```

Sources: [README.md:115-183](), [README.md:333-341](), [README.md:611-613]()

## API Integration

Qwen models can be integrated with various API services for easy access and scalability.

```mermaid
flowchart TD
    subgraph "API Integration Options"
        App["Application"]
        
        App --> CustomAPI["Custom OpenAI-compatible API"]
        App --> DashScope["DashScope API (Alibaba Cloud)"]
        
        CustomAPI --> OpenAIScript["openai_api.py"]
        OpenAIScript --> CustomServer["Local API Server"]
        
        DashScope --> AlibabaCloud["Alibaba Cloud Services"]
        
        CustomServer --> Models["Local Qwen Models"]
        AlibabaCloud --> CloudModels["Cloud-hosted Qwen Models"]
    end
```

Sources: [README.md:359-407]()

## Performance Considerations

Qwen models have different performance characteristics depending on the model size, quantization method, and hardware configuration.

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|:-----------|:-------------|:---------------:|:---------------:|
| 1.8B       | BF16         | 54.09           | 4.23GB          |
| 1.8B       | Int8         | 55.56           | 3.48GB          |
| 1.8B       | Int4         | 71.07           | 2.91GB          |
| 7B         | BF16         | 40.93           | 16.99GB         |
| 7B         | Int8         | 37.47           | 11.20GB         |
| 7B         | Int4         | 50.09           | 8.21GB          |
| 14B        | BF16         | 32.22           | 30.15GB         |
| 14B        | Int8         | 29.28           | 18.81GB         |
| 14B        | Int4         | 38.72           | 13.01GB         |
| 72B        | BF16         | 8.48            | 144.69GB (2xA100) |
| 72B        | Int8         | 9.05            | 81.27GB (2xA100) |
| 72B        | Int4         | 11.32           | 48.86GB         |
| 72B + vLLM | BF16         | 17.60           | 2xA100          |

Sources: [README.md:532-606]()

## Summary

The Qwen repository provides a comprehensive framework for working with Qwen language models, including base models and chat-aligned versions in different parameter sizes and precision formats. The repository includes tools for inference, fine-tuning, quantization, and deployment, allowing users to adapt and utilize the models for various applications.

For more detailed information about specific aspects of the Qwen system, please refer to the related wiki pages listed in the table of contents.

Sources: [README.md:32-37](), [README.md:45-57]()

---

