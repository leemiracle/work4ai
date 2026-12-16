# Page: Overview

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

# Page: Model Family

# Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/performance.png](assets/performance.png)
- [tech_memo.md](tech_memo.md)

</details>



## Purpose and Overview

This document provides an overview of the Qwen model family, detailing the different model sizes, variants, and their characteristics. It covers base language models, chat-aligned models, and quantized versions, focusing on their architectural features, capabilities, and performance characteristics. For detailed information about inference methods and usage, refer to the [Inference Guide](#3).

## Model Hierarchy

The Qwen (pronounced as "chüen") model family consists of three main types of models: base language models (Qwen), conversation-optimized models (Qwen-Chat), and quantized variants of the chat models (Int4/Int8).

```mermaid
graph TD
    Qwen["Qwen Model Family"] --> Base["Base Models (Qwen)"]
    Qwen --> Chat["Chat Models (Qwen-Chat)"]
    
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
```

Sources: [README.md:25-32]()

## Model Specifications

The following table summarizes the key specifications of each model in the Qwen family:

| Model     | Release Date | Max Context Length | System Prompt Enhancement | Pretrained Tokens | Min. GPU Memory for Q-LoRA | Min. GPU Memory for Int4 Inference | Tool Usage |
|-----------|--------------|-------------------|---------------------------|-------------------|----------------------------|-----------------------------------|------------|
| Qwen-1.8B | 2023-11-30   | 32K               | ✅                         | 2.2T              | 5.8GB                      | 2.9GB                            | ✅          |
| Qwen-7B   | 2023-08-03   | 32K               | ❎                         | 2.4T              | 11.5GB                     | 8.2GB                            | ✅          |
| Qwen-14B  | 2023-09-25   | 8K                | ❎                         | 3.0T              | 18.7GB                     | 13.0GB                           | ✅          |
| Qwen-72B  | 2023-11-30   | 32K               | ✅                         | 3.0T              | 61.4GB                     | 48.9GB                           | ✅          |

Sources: [README.md:38-44]()

### Development Timeline

The Qwen model family has evolved over several releases:

```mermaid
timeline
    title Qwen Model Development Timeline
    section 2023
        August : Qwen-7B & Qwen-7B-Chat released
        August : Qwen-7B-Chat-Int4 released
        September : Qwen-14B & Qwen-14B-Chat released
        October : Qwen-7B-Chat-Int8 & Qwen-14B-Chat-Int8 released
        November : Qwen-1.8B, Qwen-1.8B-Chat, Qwen-72B & Qwen-72B-Chat released
```

Sources: [README.md:64-71]()

## Model Types

### Base Models (Qwen)

The base models (Qwen-1.8B, Qwen-7B, Qwen-14B, and Qwen-72B) are foundation language models trained on a diverse corpus of multilingual data, with a focus on Chinese and English. They are designed for general language understanding and generation tasks.

Key characteristics of the base models:
- Trained on 2.2-3.0 trillion tokens
- Support for long context windows (8K-32K tokens)
- Strong performance on knowledge-based benchmarks, reasoning, and coding tasks
- Suitable for fine-tuning for specific downstream applications

Sources: [README.md:34-36](), [tech_memo.md:10-21]()

### Chat Models (Qwen-Chat)

The Chat models (Qwen-1.8B-Chat, Qwen-7B-Chat, Qwen-14B-Chat, and Qwen-72B-Chat) are derived from the corresponding base models through supervised fine-tuning (SFT) on conversational data. These models are aligned with human preferences and designed for interactive dialogue applications.

```mermaid
graph LR
    Base["Base Model (Qwen-XB)"] --> SFT["Supervised Fine-Tuning"]
    SFT --> ChatML["ChatML Format Training"]
    ChatML --> ChatModel["Chat Model (Qwen-XB-Chat)"]
```

Key characteristics of the chat models:
- Fine-tuned for dialogue with instruction data covering writing, Q&A, planning, summarization, coding, etc.
- Security-oriented training to avoid harmful content
- Service-oriented optimization for specific conversation patterns that work with external systems
- Formatted using ChatML, which includes system, user, and assistant roles

Sources: [README.md:36](), [tech_memo.md:212-234]()

### Quantized Models

The quantized models (Int4 and Int8 versions) are derived from the chat models using quantization techniques to reduce model size and memory requirements while preserving most of the performance.

```mermaid
graph TD
    Chat["Chat Model<br>(Qwen-XB-Chat)"] --> Quantization["GPTQ Quantization"]
    Quantization --> Int4["4-bit Model<br>(Qwen-XB-Chat-Int4)"]
    Quantization --> Int8["8-bit Model<br>(Qwen-XB-Chat-Int8)"]
    Int4 --> Benefits1["- Reduced memory usage<br>- Faster inference<br>- Minimal performance loss"]
    Int8 --> Benefits2["- Moderate memory savings<br>- Balanced efficiency/accuracy"]
```

Performance comparison between original and quantized models:

| Quantization         | MMLU | CEval (val) | GSM8K | Humaneval |
|----------------------|:----:|:-----------:|:-----:|:---------:|
| Qwen-1.8B-Chat (BF16)| 43.3 |    55.6     | 33.7  |   26.2    |
| Qwen-1.8B-Chat (Int8)| 43.1 |    55.8     | 33.0  |   27.4    |
| Qwen-1.8B-Chat (Int4)| 42.9 |    52.8     | 31.2  |   25.0    |
| Qwen-7B-Chat (BF16)  | 55.8 |    59.7     | 50.3  |   37.2    |
| Qwen-7B-Chat (Int8)  | 55.4 |    59.4     | 48.3  |   34.8    |
| Qwen-7B-Chat (Int4)  | 55.1 |    59.2     | 49.7  |   29.9    |
| Qwen-14B-Chat (BF16) | 64.6 |    69.8     | 60.1  |   43.9    |
| Qwen-14B-Chat (Int8) | 63.6 |    68.6     | 60.0  |   48.2    |
| Qwen-14B-Chat (Int4) | 63.3 |    69.0     | 59.8  |   45.7    |
| Qwen-72B-Chat (BF16) | 74.4 |    80.1     | 76.4  |   64.6    |
| Qwen-72B-Chat (Int8) | 73.5 |    80.1     | 73.5  |   62.2    |
| Qwen-72B-Chat (Int4) | 73.4 |    80.1     | 75.3  |   61.6    |

Sources: [README.md:446-459]()

## Model Architecture

The Qwen models are based on a transformer architecture similar to LLaMA, with specific optimizations:

```mermaid
graph TD
    Input["Input Tokens"] --> Embedding["Token Embedding<br>(Untied)"]
    Embedding --> TransformerLayers["Transformer Layers<br>(32 for 7B)"]
    TransformerLayers --> Output["Output Layer"]
    
    subgraph "Transformer Layer"
        LayerInput["Layer Input"] --> AttentionNorm["RMSNorm"]
        AttentionNorm --> Attention["Multi-Head Attention<br>(with Rotary PE)"]
        Attention --> AttentionOut["Attention Output"]
        LayerInput --> ResConn1["Residual Connection"]
        AttentionOut --> ResConn1
        ResConn1 --> FFNNorm["RMSNorm"]
        FFNNorm --> FFN["Feed Forward Network<br>(SwiGLU Activation)"]
        FFN --> FFNOut["FFN Output"]
        ResConn1 --> ResConn2["Residual Connection"]
        FFNOut --> ResConn2
    end
```

Key architectural features:
1. Untied embedding (separate embedding for input and output)
2. Rotary positional embedding
3. No biases except for QKV in attention
4. RMSNorm instead of LayerNorm for normalization
5. SwiGLU activation function instead of ReLU
6. Flash Attention for training efficiency

Model dimensions vary by size:
- Qwen-7B: 32 layers, 4096 embedding dimension, 32 attention heads
- Other models scale proportionally with their parameter count

Training details:
- Optimizer: AdamW with β₁=0.9, β₂=0.95, ε=10⁻⁶
- Training sequence length: 2048 tokens
- Batch size: 2048
- Cosine learning rate schedule with warmup
- Mixed precision training with bfloat16

Sources: [tech_memo.md:60-71]()

## Tokenization

Qwen uses a custom tokenizer based on the tiktoken library with a vocabulary of 151,851 tokens. This tokenizer is optimized for efficient encoding of Chinese, English, and code data, while also supporting multilingual content.

Key characteristics:
- Large vocabulary size (151,851 tokens) compared to other models
- Segments numbers by single digits
- High compression rates for Chinese, English, and many other languages
- Implemented using the tiktoken tokenizer library
- Allows 20-30% more content to fit within the context window compared to models with smaller vocabularies

Sources: [tech_memo.md:45-50]()

## Model Performance

The Qwen model family demonstrates strong performance across various benchmarks, including knowledge-based tasks, reasoning, coding, and mathematics.

### Benchmark Performance

| Model             |   MMLU   |  C-Eval  |  GSM8K   |   MATH   | HumanEval |   MBPP   |   BBH    |  CMMLU   |
|:------------------|:--------:|:--------:|:--------:|:--------:|:---------:|:--------:|:--------:|:--------:|
|                   |  5-shot  |  5-shot  |  8-shot  |  4-shot  |  0-shot   |  3-shot  |  3-shot  |  5-shot  |
| Qwen-1.8B         |   45.3   |   56.1   |   32.3   |   2.3    |   15.2    |   14.2   |   22.3   |   52.1   |
| Qwen-7B           |   58.2   |   63.5   |   51.7   |   11.6   |   29.9    |   31.6   |   45.0   |   62.2   |
| Qwen-14B          |   66.3   |   72.1   |   61.3   |   24.8   |   32.3    |   40.8   |   53.4   |   71.0   |
| Qwen-72B          |   77.4   |   83.3   |   78.9   |   35.2   |   35.4    |   52.2   |   67.7   |   83.6   |

Sources: [README.md:97-101]()

### Inference Performance

The following table shows inference speed and memory usage for different model sizes and quantization levels:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|------------------|------------------|
| 1.8B       | BF16         | 54.09            | 4.23GB           |
| 1.8B       | Int8         | 55.56            | 3.48GB           |
| 1.8B       | Int4         | 71.07            | 2.91GB           |
| 7B         | BF16         | 40.93            | 16.99GB          |
| 7B         | Int8         | 37.47            | 11.20GB          |
| 7B         | Int4         | 50.09            | 8.21GB           |
| 14B        | BF16         | 32.22            | 30.15GB          |
| 14B        | Int8         | 29.28            | 18.81GB          |
| 14B        | Int4         | 38.72            | 13.01GB          |
| 72B        | BF16         | 8.48             | 144.69GB (2xA100)|
| 72B        | Int8         | 9.05             | 81.27GB (2xA100) |
| 72B        | Int4         | 11.32            | 48.86GB          |
| 72B + vLLM | BF16         | 17.60            | 2xA100           |

Sources: [README.md:529-605]()

## Long Context Understanding

Qwen models support extended context lengths beyond their training sequence length through several training-free techniques:

```mermaid
graph TD
    LongContext["Long Context Understanding<br>(Up to 32K tokens)"] --> NTK["NTK-aware Interpolation"]
    LongContext --> LogN["LogN Attention Scaling"]
    LongContext --> Window["Local Window Attention"]
    
    NTK --> Result1["Position embedding extrapolation"]
    LogN --> Result2["Modified attention computation"]
    Window --> Result3["Focused local context attention"]
    
    Result1 --> Performance["Improved perplexity on long texts"]
    Result2 --> Performance
    Result3 --> Performance
```

Performance on long context understanding (perplexity on arXiv documents):

| Model                                   | 1024  | 2048  | 4096  | 8192  | 16384 |
|-----------------------------------------|:-----:|:-----:|:-----:|:-----:|:-----:|
| Qwen-7B                                 | 4.23  | 3.78  | 39.35 | 469.81| 2645.09|
| + dynamic_ntk                           | 4.23  | 3.78  | 3.59  | 3.66  | 5.71  |
| + dynamic_ntk + logn                    | 4.23  | 3.78  | 3.58  | 3.56  | 4.62  |
| + dynamic_ntk + logn + local_attn       | 4.23  | 3.78  | 3.58  | 3.49  | 4.32  |

Sources: [tech_memo.md:183-208]()

## Advanced Capabilities

### Tool Usage

Qwen models support using external tools and APIs through the ReAct (Reasoning and Acting) prompting method:

```mermaid
graph LR
    User["User Query"] --> Model["Qwen-Chat Model"]
    Model --> Thought["Thought: Analysis and Planning"]
    Thought --> Action["Action: Tool Selection"]
    Action --> ToolCall["Tool Call: Parameter Generation"]
    ToolCall --> Observation["Observation: Tool Results"]
    Observation --> Model
    Model --> Response["Final Response to User"]
```

Tool usage performance of Qwen models on evaluation benchmarks:

| Model       | Tool Selection (Acc.↑) | Tool Input (Rouge-L↑) | False Positive Error↓ |
|-------------|:----------------------:|:---------------------:|:---------------------:|
| Qwen-1.8B   | 85.0%                 | 0.839                 | 27.6%                 |
| Qwen-7B     | 95.5%                 | 0.900                 | 11.6%                 |
| Qwen-14B    | 96.9%                 | 0.917                 | 5.6%                  |
| Qwen-72B    | 98.2%                 | 0.927                 | 1.1%                  |

Sources: [README.md:1167-1194]()

### System Prompt Enhancement

Qwen-1.8B-Chat and Qwen-72B-Chat feature enhanced system prompt capabilities that allow for more precise control over the model's behavior:

```mermaid
graph TD
    SystemPrompt["System Prompt Enhancement"] --> RolePlay["Role Playing"]
    SystemPrompt --> LanguageStyle["Language Style Control"]
    SystemPrompt --> TaskSetting["Task Definition"]
    SystemPrompt --> BehaviorSetting["Behavior Definition"]
    
    RolePlay --> Example1["Character/Expert Personas"]
    LanguageStyle --> Example2["Formal/Casual/Technical Language"]
    TaskSetting --> Example3["Specific Task Instructions"]
    BehaviorSetting --> Example4["Response Format Guidelines"]
```

Systems prompts allow users to customize the model's behavior without fine-tuning, enabling various applications through in-context control.

Sources: [README.md:1150-1160]()

## Model Availability

All models in the Qwen family are available through both ModelScope and Hugging Face repositories:

| Model Type | ModelScope | Hugging Face |
|------------|------------|-------------|
| Base Models | qwen/Qwen-XB | Qwen/Qwen-XB |
| Chat Models | qwen/Qwen-XB-Chat | Qwen/Qwen-XB-Chat |
| Quantized Models | qwen/Qwen-XB-Chat-IntY | Qwen/Qwen-XB-Chat-IntY |

Where XB is the model size (1.8B, 7B, 14B, or 72B) and Y is the quantization level (4 or 8).

Sources: [README.md:25-32]()

---

# Page: Inference Guide

# Inference Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides a comprehensive overview of using Qwen models for text generation and chat completion. It covers various methods for loading models, conducting inference, optimizing performance, and deploying Qwen in different environments.

For information about fine-tuning Qwen models, see [Fine-tuning Guide](#4). For detailed explanations about advanced capabilities like tool usage and long context understanding, see [Advanced Features](#5).

## Model Loading and Basic Inference

Qwen offers two primary model types:
- **Base Models** (Qwen): For general text generation tasks
- **Chat Models** (Qwen-Chat): Fine-tuned for conversational interactions

These models are available in multiple sizes (1.8B, 7B, 14B, 72B) and precision formats (BF16, Int8, Int4).

### Using Hugging Face Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

# For Chat models
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()

# Chat interface for conversation
response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
# Next turn in conversation
response, history = model.chat(tokenizer, "Tell me about large language models", history=history)
print(response)

# For Base models
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B",
    device_map="auto",
    trust_remote_code=True
).eval()

# Text generation
inputs = tokenizer('The capital of France is', return_tensors='pt')
inputs = inputs.to(model.device)
pred = model.generate(**inputs)
print(tokenizer.decode(pred.cpu()[0], skip_special_tokens=True))
```

Sources: [README.md:139-186](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:190-221](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Using ModelScope

```python
from modelscope import AutoModelForCausalLM, AutoTokenizer
from modelscope import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "qwen/Qwen-7B-Chat", 
    device_map="auto", 
    trust_remote_code=True
).eval()
model.generation_config = GenerationConfig.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)

response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
```

Sources: [README.md:246-266](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Loading Models Locally

If you experience connectivity issues with Hugging Face, you can download the model from ModelScope first:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_dir = snapshot_download('qwen/Qwen-7B-Chat')

# Load model from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:224-245](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Inference Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["User Input"] --> Tokenizer["Tokenizer\n(QWenTokenizer)"]
        Tokenizer --> InputIDs["Input IDs"]
    end
    
    subgraph "Model Inference" 
        InputIDs --> ModelForward["Forward Pass\n(AutoModelForCausalLM)"]
        ModelForward --> OutputIDs["Output IDs"]
    end
    
    subgraph "Output Processing"
        OutputIDs --> Detokenizer["Detokenizer\n(QWenTokenizer.decode)"]
        Detokenizer --> Output["Text Output"]
    end
    
    subgraph "Chat Interface"
        Output --> HistoryManager["History Manager\n(model.chat)"]
        HistoryManager --> FinalResponse["Final Response + History"]
    end
```

Sources: [README.md:144-186](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Advanced Inference Techniques

### Batch Inference

For processing multiple inputs simultaneously:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from qwen_generation_utils import make_context, decode_tokens

tokenizer = AutoTokenizer.from_pretrained(
    './',
    pad_token='<|extra_0|>',
    eos_token='<|endoftext|>',
    padding_side='left',
    trust_remote_code=True
)
model = AutoModelForCausalLM.from_pretrained(
    './',
    pad_token_id=tokenizer.pad_token_id,
    device_map="auto",
    trust_remote_code=True
).eval()

all_raw_text = ["Tell me a joke.", "What's the weather like today?", "How do I bake a cake?"]
batch_raw_text = []
for q in all_raw_text:
    raw_text, _ = make_context(
        tokenizer,
        q,
        system="You are a helpful assistant.",
        max_window_size=model.generation_config.max_window_size,
        chat_format=model.generation_config.chat_format,
    )
    batch_raw_text.append(raw_text)

batch_input_ids = tokenizer(batch_raw_text, padding='longest')
batch_input_ids = torch.LongTensor(batch_input_ids['input_ids']).to(model.device)
batch_out_ids = model.generate(
    batch_input_ids,
    return_dict_in_generate=False,
    generation_config=model.generation_config
)
padding_lens = [batch_input_ids[i].eq(tokenizer.pad_token_id).sum().item() for i in range(batch_input_ids.size(0))]

batch_response = [
    decode_tokens(
        batch_out_ids[i][padding_lens[i]:],
        tokenizer,
        raw_text_len=len(batch_raw_text[i]),
        context_length=(batch_input_ids[i].size(0)-padding_lens[i]),
        chat_format="chatml",
        verbose=False,
        errors='replace'
    ) for i in range(len(all_raw_text))
]
print(batch_response)
```

Sources: [README.md:267-336](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Controlling Generation Parameters

You can customize the generation process by specifying parameters like temperature, top_p, and max_length:

```python
from transformers import GenerationConfig

# Default config from the model
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)

# Customizing generation parameters
custom_config = GenerationConfig(
    max_length=2048,
    top_p=0.8,
    temperature=0.7,
    do_sample=True,
    repetition_penalty=1.05
)
model.generation_config = custom_config

# Or modify specific parameters
model.generation_config.max_length = 4096
model.generation_config.temperature = 0.9
```

## Optimizing Inference

### Quantization

Qwen provides Int4 and Int8 quantized models that significantly reduce memory usage with minimal performance degradation:

```python
# Install required packages
# pip install auto-gptq optimum

# Using Int4 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

# Using Int8 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int8",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:414-442](https://github.com/QwenLM/Qwen/blob/main/README.md)

### KV Cache Quantization

KV cache quantization reduces memory usage during generation, especially for longer sequences:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_cache_quantization=True,
    use_cache_kernel=True,
    use_flash_attn=False  # KV cache quantization is incompatible with flash attention
).eval()
```

Sources: [README.md:463-479](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Flash Attention

Flash Attention improves inference efficiency and reduces memory usage:

```bash
# Install Flash Attention
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention && pip install .
```

```python
# When loading the model with Flash Attention enabled
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_flash_attn=True  # Enable Flash Attention
).eval()
```

Sources: [README.md:127-139](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Optimization Techniques and Effects

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        direction LR
        FP16["FP16 Precision"] --> |"~2x reduction"| BF16["BF16 Precision (Base)"]
        BF16 --> |"~1.5x reduction"| Int8["Int8 Quantization"]
        Int8 --> |"~1.5x reduction"| Int4["Int4 Quantization"]
        
        FA["Flash Attention"] --> |"~20% reduction"| MemReduction["Memory Reduction"]
        KVCache["KV Cache Quantization"] --> |"~30% reduction for long sequences"| MemReduction
    end
    
    subgraph "Speed Optimization Techniques"
        direction LR
        BatchInf["Batch Inference"] --> |"~40% speedup"| SpeedUp["Speed Improvement"]
        FA2["Flash Attention"] --> |"~30% speedup"| SpeedUp
        Quant["Model Quantization"] --> |"~20-40% speedup"| SpeedUp
    end

    subgraph "Model Capabilities"
        BF16 --> |"100% capability"| Capability["Model Capability"]
        Int8 --> |"~99% capability"| Capability
        Int4 --> |"~98% capability"| Capability
    end
```

Sources: [README.md:532-615](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:445-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Inference Performance Comparison

Here's a comparison of inference speed and memory usage for different model sizes and quantization levels:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|-----------------|------------------|
| 1.8B       | BF16         | 54.09           | 4.23GB           |
| 1.8B       | Int8         | 55.56           | 3.48GB           |
| 1.8B       | Int4         | 71.07           | 2.91GB           |
| 7B         | BF16         | 40.93           | 16.99GB          |
| 7B         | Int8         | 37.47           | 11.20GB          |
| 7B         | Int4         | 50.09           | 8.21GB           |
| 14B        | BF16         | 32.22           | 30.15GB          |
| 14B        | Int8         | 29.28           | 18.81GB          |
| 14B        | Int4         | 38.72           | 13.01GB          |
| 72B        | BF16         | 8.48            | 144.69GB (2xA100) |
| 72B        | Int8         | 9.05            | 81.27GB (2xA100)  |
| 72B        | Int4         | 11.32           | 48.86GB          |
| 72B + vLLM | BF16         | 17.60           | 2xA100           |

Sources: [README.md:532-615](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Deployment Options

### CPU Inference

For CPU-only environments, Qwen can be run directly or via qwen.cpp:

```python
# Direct CPU inference (not recommended for performance reasons)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat", 
    device_map="cpu", 
    trust_remote_code=True
).eval()
```

For better CPU performance, use [qwen.cpp](https://github.com/QwenLM/qwen.cpp), a pure C++ implementation.

Sources: [README.md:338-353](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Multi-GPU Inference

For models that don't fit on a single GPU:

```python
# Default loading method with automatic device mapping
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-72B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:345-354](https://github.com/QwenLM/Qwen/blob/main/README.md)

### vLLM Deployment

For faster inference and better memory efficiency:

```bash
# Install vLLM
pip install vllm
```

```python
# Using vLLM wrapper
from vllm_wrapper import vLLMWrapper

model = vLLMWrapper('Qwen/Qwen-7B-Chat', tensor_parallel_size=1)
# For Int4 models
# model = vLLMWrapper('Qwen/Qwen-7B-Chat-Int4', tensor_parallel_size=1, dtype="float16")

response, history = model.chat(query="Hello", history=None)
```

For multi-GPU inference with vLLM:

```bash
# Start a controller
python -m fastchat.serve.controller

# Start a model worker with tensor parallelism
python -m fastchat.serve.vllm_worker --model-path Qwen/Qwen-7B-Chat --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

Sources: [README.md:884-945](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Web UI and CLI Demo

For interactive demonstrations:

```bash
# Install requirements for Web UI
pip install -r requirements_web_demo.txt

# Launch Web UI
python web_demo.py

# Launch CLI demo
python cli_demo.py
```

Sources: [README.md:954-986](https://github.com/QwenLM/Qwen/blob/main/README.md)

### OpenAI-compatible API

To deploy a local API endpoint compatible with OpenAI's API format:

```bash
# Install required packages
pip install fastapi uvicorn "openai<1.0" pydantic sse_starlette

# Launch API server
python openai_api.py
```

Client usage:

```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

# Streaming response
for chunk in openai.ChatCompletion.create(
    model="Qwen",
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)

# Non-streaming response
response = openai.ChatCompletion.create(
    model="Qwen",
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=False,
    stop=[]  # Custom stop words
)
print(response.choices[0].message.content)
```

Sources: [README.md:989-1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Deployment Architecture

```mermaid
flowchart TD
    User["User"] --> |"Input Query"| DeploymentOptions["Deployment Options"]
    
    DeploymentOptions --> |"Interactive Use"| DirectAPI["Direct API\n(HF/ModelScope)"]
    DeploymentOptions --> |"Web Interface"| WebUI["Web UI\n(web_demo.py)"]
    DeploymentOptions --> |"Terminal"| CLI["CLI Demo\n(cli_demo.py)"]
    DeploymentOptions --> |"API Service"| OpenAIAPI["OpenAI API\n(openai_api.py)"]
    DeploymentOptions --> |"High Performance\nServing"| VLLM["vLLM + FastChat"]
    DeploymentOptions --> |"Cloud Service"| DashScope["DashScope API"]
    DeploymentOptions --> |"Containerized"| Docker["Docker Container"]
    
    DirectAPI --> ModelOptions["Model Options"]
    WebUI --> ModelOptions
    CLI --> ModelOptions
    OpenAIAPI --> ModelOptions
    VLLM --> ModelOptions
    Docker --> ModelOptions
    
    subgraph "Model Options"
        BaseModels["Base Models\n(Qwen-*B)"]
        ChatModels["Chat Models\n(Qwen-*B-Chat)"]
        QuantModels["Quantized Models\n(Int4/Int8)"]
    end
    
    subgraph "Performance Optimizations"
        FlashAttn["Flash Attention"]
        KVCache["KV Cache Quantization"]
        Quantization["Model Quantization"]
        BatchInference["Batch Inference"]
    end
    
    ModelOptions --> Performance["Inference Performance"]
    Performance --> |"Affects"| Response["Response Generation"]
    
    Performance --> PerformanceOptimizations["Performance Optimizations"]
    PerformanceOptimizations --> FlashAttn
    PerformanceOptimizations --> KVCache
    PerformanceOptimizations --> Quantization
    PerformanceOptimizations --> BatchInference
    
    Response --> User
```

Sources: [README.md:116-521](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:884-1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

## DashScope API (Cloud Service)

For easy API access to Qwen models, you can use the DashScope API service:

```bash
# Set API key
export DASHSCOPE_API_KEY="YOUR_DASHSCOPE_API_KEY"

# Install DashScope
pip install dashscope
```

```python
import random
from http import HTTPStatus
from dashscope import Generation

def call_with_messages():
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'What is a large language model?'}
    ]
    gen = Generation()
    response = gen.call(
        Generation.Models.qwen_turbo,
        messages=messages,
        seed=random.randint(1, 10000),
        result_format='message',
    )
    return response

response = call_with_messages()
if response.status_code == HTTPStatus.OK:
    print(response)
else:
    print(f'Request id: {response.request_id}, Status code: {response.status_code}, error code: {response.code}, error message: {response.message}')
```

Sources: [README.md:360-407](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Docker Deployment

Qwen provides pre-built Docker images to simplify the deployment process:

```bash
# Set configurations
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat   # Local model path

# Deploy OpenAI API
bash docker/docker_openai_api.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Deploy Web UI
bash docker/docker_web_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Deploy CLI Demo
bash docker/docker_cli_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH}
```

Sources: [README.md:1045-1113](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Additional Considerations

### Long Context Understanding

Qwen models support context lengths from 8K to 32K tokens depending on the model variant:

| Model     | Maximum Context Length |
|-----------|------------------------|
| Qwen-1.8B | 32K                    |
| Qwen-7B   | 32K                    |
| Qwen-14B  | 8K                     |
| Qwen-72B  | 32K                    |

For optimal performance with long contexts, make sure to use the appropriate techniques when initializing the model.

Sources: [README.md:1292-1350](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Function Calling

When using the OpenAI-compatible API, function calling is supported with the `stream=False` option:

```python
# See examples/function_call_examples.py for detailed usage
```

Sources: [README.md:1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

This guide covers the essential aspects of running inference with Qwen models. For more detailed information, refer to the Qwen repository documentation or the specific documentation for each deployment method.

---

# Page: Interactive Demos

# Interactive Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cli_demo.gif](assets/cli_demo.gif)
- [assets/openai_api.gif](assets/openai_api.gif)
- [assets/web_demo.gif](assets/web_demo.gif)
- [cli_demo.py](cli_demo.py)
- [web_demo.py](web_demo.py)

</details>



This page provides a comprehensive guide to setting up and using the interactive demos for Qwen models. The Qwen repository offers two demo interfaces: a web-based demo with a graphical user interface and a command-line interface (CLI) demo. These demos provide easy ways to interact with Qwen models without writing code.

For information about using the OpenAI-compatible API, see [OpenAI-compatible API](#3.2).

## 1. Overview of Available Demos

Qwen provides two types of interactive demos:

1. **Web Demo (`web_demo.py`)** - A browser-based interface built with Gradio that provides a chat interface with buttons for common actions.
2. **CLI Demo (`cli_demo.py`)** - A terminal-based interface with rich command support for interactive chat sessions.

```mermaid
flowchart TD
    User["User"] --> Demos["Interactive Demos"]
    Demos --> WebDemo["Web Demo\n(web_demo.py)"]
    Demos --> CLIDemo["CLI Demo\n(cli_demo.py)"]
    
    WebDemo --> GradioUI["Gradio Web Interface"]
    WebDemo --> WebFeatures["Features:
    - Chat history
    - Message submission
    - Clear history
    - Regenerate responses"]
    
    CLIDemo --> TerminalUI["Terminal Interface"]
    CLIDemo --> CLIFeatures["Features:
    - Command support
    - History management
    - Configuration control
    - Streaming responses"]

    WebDemo --> ModelLoader1["Model & Tokenizer Loading"]
    CLIDemo --> ModelLoader2["Model & Tokenizer Loading"]
    
    ModelLoader1 --> HFModel1["Hugging Face Model\nAutoModelForCausalLM"]
    ModelLoader2 --> HFModel2["Hugging Face Model\nAutoModelForCausalLM"]
```

Sources: [web_demo.py:1-209](), [cli_demo.py:1-210]()

## 2. Web Demo Setup and Usage

The web demo provides an intuitive graphical interface for interacting with Qwen models through your browser.

### 2.1 Running the Web Demo

To start the web demo, run the `web_demo.py` script:

```bash
python web_demo.py
```

By default, this will load the Qwen-7B-Chat model and start a local Gradio server at http://127.0.0.1:8000.

### 2.2 Command-Line Arguments

The web demo supports several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-c`, `--checkpoint-path` | Path to model checkpoint | `Qwen/Qwen-7B-Chat` |
| `--cpu-only` | Run demo using only CPU | `False` |
| `--share` | Create a publicly shareable link | `False` |
| `--inbrowser` | Launch interface in browser automatically | `False` |
| `--server-port` | Server port | `8000` |
| `--server-name` | Server address | `127.0.0.1` |

Examples:

```bash
# Run with a different model
python web_demo.py -c Qwen/Qwen-14B-Chat

# Run on CPU only
python web_demo.py --cpu-only

# Create a public share link
python web_demo.py --share
```

Sources: [web_demo.py:21-37]()

### 2.3 Web Interface Features

The web interface provides the following features:

- Chat history display
- Input text box for queries
- Submit button to send messages
- Clear History button to reset the conversation
- Regenerate button to re-generate the last response

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI (web_demo.py)"
    participant ModelBackend as "Qwen-Chat Model"
    
    User->>GradioUI: Enter message
    User->>GradioUI: Click "Submit"
    GradioUI->>ModelBackend: Submit message via model.chat_stream()
    ModelBackend-->>GradioUI: Stream response tokens
    GradioUI-->>User: Display streamed response
    
    User->>GradioUI: Click "Clear History"
    GradioUI->>GradioUI: Reset conversation state
    GradioUI-->>User: Display empty chat
    
    User->>GradioUI: Click "Regenerate"
    GradioUI->>ModelBackend: Resubmit last query
    ModelBackend-->>GradioUI: Stream new response
    GradioUI-->>User: Display new response
```

The web interface handles code formatting and markdown rendering automatically, making the chat responses more readable.

Sources: [web_demo.py:117-197]()

### 2.4 Implementation Details

The web demo uses the following components:

1. **Model Loading**: Uses the Hugging Face `AutoModelForCausalLM` and `AutoTokenizer` to load models.
2. **Gradio Interface**: Creates a chat interface with the required components.
3. **Response Streaming**: Uses the model's `chat_stream` method to stream responses token by token.

```mermaid
classDiagram
    class web_demo {
        +_get_args()
        +_load_model_tokenizer(args)
        +postprocess(y)
        +_parse_text(text)
        +_gc()
        +_launch_demo(args, model, tokenizer, config)
        +predict(_query, _chatbot, _task_history)
        +regenerate(_chatbot, _task_history)
        +reset_user_input()
        +reset_state(_chatbot, _task_history)
        +main()
    }

    class GradioComponents {
        +chatbot
        +query
        +task_history
        +empty_btn
        +submit_btn
        +regen_btn
    }

    class QwenChatModel {
        +chat_stream(tokenizer, query, history, generation_config)
    }

    web_demo --> GradioComponents : creates
    web_demo --> QwenChatModel : uses
```

The key function in the web demo is `predict`, which sends queries to the model and updates the UI with streamed responses.

Sources: [web_demo.py:40-133](), [web_demo.py:117-197]()

## 3. CLI Demo Setup and Usage

The CLI demo provides a terminal-based interface for interacting with Qwen models.

### 3.1 Running the CLI Demo

To start the CLI demo, run the `cli_demo.py` script:

```bash
python cli_demo.py
```

By default, this loads the Qwen-7B-Chat model and starts an interactive terminal session.

### 3.2 Command-Line Arguments

The CLI demo supports the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-c`, `--checkpoint-path` | Path to model checkpoint | `Qwen/Qwen-7B-Chat` |
| `-s`, `--seed` | Random seed | `1234` |
| `--cpu-only` | Run demo using only CPU | `False` |

Example:

```bash
# Run with a different model and seed
python cli_demo.py -c Qwen/Qwen-14B-Chat -s 42
```

Sources: [cli_demo.py:106-112]()

### 3.3 Interactive Commands

The CLI demo supports various commands during the chat session:

| Command | Description |
|---------|-------------|
| `:help`, `:h` | Show help message |
| `:exit`, `:quit`, `:q` | Exit the demo |
| `:clear`, `:cl` | Clear screen |
| `:clear-his`, `:clh` | Clear conversation history |
| `:history`, `:his` | Show conversation history |
| `:seed` | Show current random seed |
| `:seed <N>` | Set random seed to N |
| `:conf` | Show current generation configuration |
| `:conf <key>=<value>` | Change a generation config parameter |
| `:reset-conf` | Reset generation config to defaults |

These commands provide powerful control over the chat session and model behavior.

Sources: [cli_demo.py:29-41](), [cli_demo.py:127-190]()

### 3.4 CLI Interface Flow

```mermaid
sequenceDiagram
    participant User
    participant CLIDemo as "CLI Demo (cli_demo.py)"
    participant Model as "Qwen-Chat Model"
    
    CLIDemo->>User: Display welcome message
    
    loop Chat Session
        User->>CLIDemo: Enter input (query or command)
        
        alt Input is a command
            CLIDemo->>CLIDemo: Process command
            CLIDemo-->>User: Display command result
        else Input is a query
            CLIDemo->>Model: Send query via model.chat_stream()
            Model-->>CLIDemo: Stream response tokens
            CLIDemo-->>User: Display response in real-time
            CLIDemo->>CLIDemo: Update history
        end
    end
```

The CLI demo provides a simple but powerful interface for interacting with Qwen models, with rich command support and response streaming.

Sources: [cli_demo.py:124-206]()

## 4. Common Configuration Options

Both demos share several configuration options, most importantly the model selection and device placement.

### 4.1 Model Selection

Both demos use the `--checkpoint-path` argument to specify which model to load. You can use any Qwen-Chat model:

- `Qwen/Qwen-1.8B-Chat`
- `Qwen/Qwen-7B-Chat`
- `Qwen/Qwen-14B-Chat`
- `Qwen/Qwen-72B-Chat`
- Quantized variants (e.g., `Qwen/Qwen-7B-Chat-Int4`)
- Local model paths

### 4.2 CPU vs. GPU Inference

By default, both demos use GPU if available. To force CPU-only operation (useful for systems without a GPU or for smaller models), use the `--cpu-only` flag.

### 4.3 Model Loading Implementation

Both demos use the same approach to load models and tokenizers:

```mermaid
flowchart LR
    Args["Command-line args"]-->ModelLoading["_load_model_tokenizer()"]
    ModelLoading-->AutoTokenizer["AutoTokenizer.from_pretrained()"]
    ModelLoading-->AutoModel["AutoModelForCausalLM.from_pretrained()"]
    ModelLoading-->GenConfig["GenerationConfig.from_pretrained()"]
    
    AutoTokenizer-->Model["Model & Tokenizer"]
    AutoModel-->Model
    GenConfig-->Model
    
    subgraph DeviceMapping
        CPUOnly["--cpu-only=True"]-->CPU["device_map='cpu'"]
        GPUAvailable["--cpu-only=False"]-->Auto["device_map='auto'"]
    end
    
    DeviceMapping-->AutoModel
```

The loading function handles device mapping (CPU or GPU) and returns the model, tokenizer, and generation configuration.

Sources: [web_demo.py:40-61](), [cli_demo.py:44-65]()

## 5. Troubleshooting

Here are some common issues and their solutions:

1. **Out of memory errors**: Try using a smaller model (e.g., Qwen-1.8B-Chat) or a quantized model (e.g., Qwen-7B-Chat-Int4)
2. **Slow responses**: Consider using GPU acceleration (remove `--cpu-only`) or a smaller model
3. **Model not found**: Ensure you have internet access for downloading or provide correct local paths

Both demos include garbage collection helpers to free up memory when needed, particularly when clearing history.

Sources: [web_demo.py:110-115](), [cli_demo.py:68-73]()

---

# Page: OpenAI-compatible API

# OpenAI-compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/function_call_examples.py](examples/function_call_examples.py)
- [openai_api.py](openai_api.py)

</details>



This document explains how to use the OpenAI-compatible API implementation in the Qwen repository. This API server allows you to interact with Qwen models using the same client libraries and interfaces as you would with OpenAI services. For information about fine-tuning Qwen models, see [Fine-tuning Guide](#4), and for information about interactive demos, see [Interactive Demos](#3.1).

## 1. Server Setup and Configuration

### 1.1 Requirements

Before starting the API server, ensure you have the necessary dependencies:

```bash
pip install "openai<1.0" fastapi uvicorn pydantic sse_starlette
```

### 1.2 Starting the Server

The API server is implemented in `openai_api.py` and can be started with:

```bash
python openai_api.py
```

By default, this loads the `Qwen/Qwen-7B-Chat` model and starts a server on `http://localhost:8000`.

### 1.3 Command-line Options

The API server supports several command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| `-c`, `--checkpoint-path` | Checkpoint name or path | `Qwen/Qwen-7B-Chat` |
| `--api-auth` | API authentication credentials in `username:password` format | None (no authentication) |
| `--cpu-only` | Run server with CPU only | False |
| `--server-port` | Server port | 8000 |
| `--server-name` | Server hostname | 127.0.0.1 |
| `--disable-gc` | Disable garbage collection after each response | False |

Sources: [openai_api.py:536-568]()

### 1.4 Authentication

You can secure the API with basic authentication by providing credentials in the format `username:password`:

```bash
python openai_api.py --api-auth user:pass
```

This will require clients to include appropriate authentication headers in their requests.

Sources: [openai_api.py:29-47](), [openai_api.py:580-583]()

## 2. API Architecture

The API follows OpenAI's design patterns, implementing a FastAPI server that exposes endpoints for model listing and chat completions.

### API System Architecture

```mermaid
graph TD
    Client["OpenAI Client Library"] --> |"HTTP Request"| APIServer["FastAPI Server (openai_api.py)"]
    APIServer --> |"/v1/models"| ModelsEndpoint["list_models() Function"]
    APIServer --> |"/v1/chat/completions"| ChatEndpoint["create_chat_completion() Function"]
    
    ChatEndpoint --> |"Normal Response"| ProcessResponse["parse_response() Function"]
    ChatEndpoint --> |"Streaming Response"| StreamProcess["predict() Function"]
    
    ProcessResponse --> FormatOutput["ChatCompletionResponse Object"]
    StreamProcess --> FormatStreamOutput["Stream of ChatCompletionResponse Objects"]
    
    ChatEndpoint --> ParseMessages["parse_messages() Function"]
    ParseMessages --> ModelInference["model.chat() / model.chat_stream()"]
    
    ModelInference --> TokenizerProcess["Tokenization & Generation"]
    TokenizerProcess --> ResponseParsing["Response Processing"]
    
    FormatOutput --> |"HTTP Response"| Client
    FormatStreamOutput --> |"SSE Stream"| Client
```

Sources: [openai_api.py:67-78](), [openai_api.py:137-143](), [openai_api.py:385-457](), [openai_api.py:467-533]()

## 3. API Endpoints

### 3.1 Model Listing Endpoint

The `/v1/models` endpoint returns a list of available models:

```
GET /v1/models
```

Response:
```json
{
  "object": "list",
  "data": [
    {
      "id": "gpt-3.5-turbo",
      "object": "model",
      "created": 1677610602,
      "owned_by": "owner"
    }
  ]
}
```

Note that the model ID is hardcoded as "gpt-3.5-turbo" for compatibility with existing OpenAI clients, but it actually serves the Qwen model specified when starting the server.

Sources: [openai_api.py:79-87](), [openai_api.py:137-143]()

### 3.2 Chat Completions Endpoint

The `/v1/chat/completions` endpoint is used for chat interactions:

```
POST /v1/chat/completions
```

Request body parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | string | Model ID to use (ignored, but required for compatibility) |
| `messages` | array | Array of message objects with `role` and `content` |
| `functions` | array | Optional array of function definitions |
| `temperature` | number | Controls randomness (lower is more deterministic) |
| `top_p` | number | Controls diversity via nucleus sampling |
| `top_k` | number | Limits vocabulary to top K tokens |
| `max_length` | number | Maximum response length |
| `stream` | boolean | Whether to stream the response |
| `stop` | array | Array of stop sequences |

Response format for non-streaming:
```json
{
  "model": "gpt-3.5-turbo",
  "object": "chat.completion",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Response content"
      },
      "finish_reason": "stop"
    }
  ],
  "created": 1677610602
}
```

Sources: [openai_api.py:94-134](), [openai_api.py:385-457]()

## 4. Message Formats and Processing

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as "OpenAI-compatible API"
    participant Parser as "Message Parser"
    participant Model as "Qwen Model"
    
    Client->>API: POST /v1/chat/completions
    API->>Parser: parse_messages()
    Note over Parser: Converts OpenAI format to Qwen format
    Parser->>Model: model.chat() or model.chat_stream()
    Model-->>API: Raw model response
    API->>API: trim_stop_words() and parse_response()
    API-->>Client: Formatted response
```

Sources: [openai_api.py:191-307](), [openai_api.py:385-457]()

### 4.1 Message Roles and Structure

The API supports the following message roles:

| Role | Description |
|------|-------------|
| `user` | Messages from the end-user |
| `assistant` | Messages from the Qwen model |
| `system` | System instructions that guide model behavior |
| `function` | Results returned from function calls |

Messages are parsed and restructured into a format compatible with Qwen models using the `parse_messages()` function, which extracts:
- System instructions from the first message if role is `system`
- User and assistant message pairs for chat history
- Function call results for tool interactions

Sources: [openai_api.py:94-96](), [openai_api.py:191-307]()

## 5. Function Calling

Function calling allows the model to invoke external functions when needed. This is particularly useful for tasks like retrieving information, performing calculations, or interacting with external systems.

### Function Calling Flow

```mermaid
graph TD
    Request["Client Request with Functions"] --> API["API Server"]
    API --> ParseMsg["parse_messages() Function"]
    ParseMsg --> ReactPrompt["Build ReAct Prompt with Functions"]
    ReactPrompt --> ModelGen["Generate Response with model.chat()"]
    ModelGen --> ParseResp["parse_response() Function"]
    ParseResp --> ExtractCall["Extract Function Call if Present"]
    ExtractCall --> |"Normal Response"| ReturnText["Return Text Response"]
    ExtractCall --> |"Function Call"| ReturnFn["Return function_call Object"]
    ReturnFn --> ClientExec["Client Executes Function"]
    ClientExec --> NewRequest["New Request with Function Result"]
```

Sources: [openai_api.py:166-186](), [openai_api.py:310-352](), [openai_api.py:401-405]()

### 5.1 Function Definition Format

Functions must be defined in the following format:

```json
{
  "name": "function_name",
  "description": "Description of what the function does",
  "parameters": {
    "type": "object",
    "properties": {
      "param1": {
        "type": "string",
        "description": "Description of parameter"
      }
    },
    "required": ["param1"]
  }
}
```

Qwen also supports an extended format with additional fields:

```json
{
  "name_for_human": "Human readable name",
  "name_for_model": "function_name",
  "description_for_model": "Detailed description for the model",
  "parameters": {
    "type": "object",
    "properties": {
      "param1": {
        "type": "string",
        "description": "Description of parameter"
      }
    },
    "required": ["param1"]
  }
}
```

Sources: [openai_api.py:166-186](), [examples/function_call_examples.py:59-94]()

### 5.2 Function Calling Example

Here's a basic example of function calling:

```python
import openai

# Configure client
openai.api_base = 'http://localhost:8000/v1'
openai.api_key = 'none'

# Define a function
functions = [{
    "name": "get_weather",
    "description": "Get weather for a location",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "City name",
            }
        },
        "required": ["location"]
    }
}]

# Call the API with function definitions
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",  # Model name is ignored but required
    messages=[
        {"role": "user", "content": "What's the weather in Paris?"}
    ],
    functions=functions
)

# The model might decide to call the function
function_call = response.choices[0].message.get("function_call")
if function_call:
    print(f"Function: {function_call.name}")
    print(f"Arguments: {function_call.arguments}")
```

Sources: [examples/function_call_examples.py:172-217]()

## 6. Streaming Responses

The API supports streaming responses, where tokens are sent incrementally as they're generated, rather than waiting for the complete response.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Client
    participant API as "OpenAI-compatible API"
    participant Stream as "predict() Function"
    participant Model as "model.chat_stream()"
    
    Client->>API: POST /v1/chat/completions with stream=true
    API->>Stream: Call predict() function
    Stream->>Client: Initial SSE message with role
    Stream->>Model: Start model.chat_stream()
    loop For each token
        Model-->>Stream: Generate next token
        Stream->>Stream: Buffer tokens against stop words
        Stream->>Client: Send token as SSE event
    end
    Stream->>Client: Final SSE message with finish_reason
    Stream->>Client: "[DONE]" message
```

Sources: [openai_api.py:467-533]()

### 6.1 Streaming Request

To request a streaming response, set `stream: true` in your request:

```python
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "user", "content": "Tell me a story"}
    ],
    stream=True
)

# Process the streaming response
for chunk in response:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

Note: Function calling is not currently supported in streaming mode.

Sources: [openai_api.py:410-416](), [openai_api.py:467-533]()

## 7. Integration with Client Libraries

### 7.1 Using the OpenAI Python Client

The API can be used with the OpenAI Python client (version < 1.0):

```python
import openai

# Configure the client
openai.api_base = 'http://localhost:8000/v1'
openai.api_key = 'none'  # Not used but required

# For chat completions
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",  # Model name is ignored
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello, who are you?"}
    ]
)
print(response.choices[0].message.content)
```

Sources: [examples/function_call_examples.py:13-34]()

### 7.2 Integration with LangChain

The API can also be used with LangChain:

```python
from langchain.chat_models import ChatOpenAI
from langchain.agents import AgentType, initialize_agent, load_tools

# Configure the LangChain chat model
llm = ChatOpenAI(
    model_name='Qwen',
    openai_api_base='http://localhost:8000/v1',
    openai_api_key='EMPTY',
    streaming=False,
)

# Load tools and initialize an agent
tools = load_tools(['arxiv'])
agent_chain = initialize_agent(
    tools,
    llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)

# Run the agent
agent_chain.run('查一下论文 1605.08386 的信息')
```

Sources: [examples/function_call_examples.py:220-239]()

## 8. Advanced Usage

### 8.1 Handling Stop Words

The API includes special handling for stop words to ensure responses are properly truncated:

```python
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "user", "content": "List 5 colors"}
    ],
    stop=["5."]  # Stop generation when "5." is encountered
)
```

The `trim_stop_words()` function removes stop words from the end of responses, and the API also handles tricky cases like leading newlines in stop words.

Sources: [openai_api.py:144-163](), [openai_api.py:446-447]()

### 8.2 Text Completion Mode

While the API primarily supports chat completion, it also includes a text completion mode that can continue assistant messages:

```python
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "user", "content": "Tell me about AI"},
        {"role": "assistant", "content": "Artificial Intelligence (AI) refers to"},
        {"role": "user", "content": "Continue"}
    ]
)
```

In this case, the API uses `text_complete_last_message()` to continue the assistant's response.

Sources: [openai_api.py:188-189](), [openai_api.py:355-382](), [openai_api.py:428-431]()

## 9. Limitations and Known Issues

- Function calling is not supported in streaming mode
- The `/v1/models` endpoint always returns a hardcoded model ID "gpt-3.5-turbo"
- Temperature setting below 0.01 forces greedy decoding (top_k=1)
- English function calling prompts may perform worse than Chinese prompts in some model versions

Sources: [openai_api.py:410-416](), [openai_api.py:137-143](), [openai_api.py:393-395](), [examples/function_call_examples.py:193-196]()

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [finetune.py](finetune.py)

</details>



This guide explains how to fine-tune Qwen models to adapt them for specific tasks and domains. It covers the different fine-tuning approaches, data preparation, performance considerations, and working with fine-tuned models.

For information about using fine-tuned models for inference, see [Inference Guide](#3).

## Overview of Fine-tuning Methods

Qwen supports three primary fine-tuning approaches, each offering different trade-offs between performance, memory efficiency, and training speed:

```mermaid
flowchart TD
    Data["Training Data (JSON)"] --> FT["Fine-tuning Options"]
    
    FT --> Full["Full-parameter Tuning"]
    FT --> LoRA["LoRA Fine-tuning"]
    FT --> QLoRA["Q-LoRA Fine-tuning"]
    
    Full --> DS["DeepSpeed ZeRO-3"]
    LoRA --> Single["Single GPU"]
    LoRA --> Multi["Multi-GPU (DeepSpeed)"]
    QLoRA --> QSingle["Single GPU"]
    QLoRA --> QMulti["Multi-GPU (DeepSpeed)"]
    
    DS --> SaveFull["Save Full Model"]
    Single --> SaveAdapter["Save LoRA Adapter"]
    Multi --> SaveAdapter
    QSingle --> SaveAdapter
    QMulti --> SaveAdapter
    
    SaveAdapter --> MergeOption["Optional: Merge with Base Model"]
    
    SaveFull --> Deploy["Deployment"]
    SaveAdapter --> Deploy
    MergeOption --> Deploy
```

Sources: [README.md:620-647](), [finetune.py:256-371]()

### Methods Comparison

| Method | Updates | Memory Usage | Best For | Limitations |
|--------|---------|--------------|----------|-------------|
| Full-parameter | All model parameters | Highest | Maximum performance | Requires multiple high-memory GPUs |
| LoRA | Only adapter parameters | Medium | Balance of performance and efficiency | Slightly lower performance than full parameter |
| Q-LoRA | Adapter parameters with quantized base model | Lowest | Resource-constrained environments | Performance may be slightly compromised |

## Data Preparation

Before fine-tuning, you need to prepare your training data in the specific format expected by the Qwen fine-tuning scripts.

### Data Format

The training data should be organized as a JSON file containing a list of samples. Each sample includes:
- A unique `id`
- A `conversations` list containing message dictionaries with `from` and `value` fields

Example format:

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "user",
        "value": "你好"
      },
      {
        "from": "assistant",
        "value": "我是一个语言模型，我叫通义千问。"
      }
    ]
  }
]
```

Sources: [README.md:628-644](), [finetune.py:125-176]()

### Data Processing Pipeline

```mermaid
graph TD
    subgraph "Data Preparation"
        JSON["JSON Training Data"] --> preprocess["preprocess()"]
        preprocess --> tokenize["Tokenize Conversations"]
        tokenize --> format["Format with Special Tokens"]
        format --> Dataset["SupervisedDataset or\nLazySupervisedDataset"]
    end
    
    subgraph "Training Pipeline"
        Dataset --> DataModule["make_supervised_data_module()"]
        DataModule --> Trainer["Trainer"]
        Trainer --> train["trainer.train()"]
    end
```

Sources: [finetune.py:125-254]()

## Fine-tuning Methods in Detail

### Full-parameter Fine-tuning

Full-parameter fine-tuning updates all parameters in the model during training. This approach typically yields the best performance but requires significant computational resources.

**Usage:**
```bash
bash finetune/finetune_ds.sh
```

**Key considerations:**
- Uses DeepSpeed ZeRO-3 for distributed training
- Requires multiple high-memory GPUs (e.g., at least 2 A100s for Qwen-7B)
- Supports both BF16 and FP16 for mixed-precision training
- BF16 is recommended if your hardware supports it

Sources: [README.md:654-661](), [finetune.py:283-293]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) fine-tunes only small adapter modules while keeping the base model frozen, significantly reducing memory requirements.

**Usage:**
```bash
# Single GPU training
bash finetune/finetune_lora_single_gpu.sh
# Distributed training
bash finetune/finetune_lora_ds.sh
```

**Key considerations:**
- When fine-tuning base models (non-chat), embedding and output layers will be automatically set as trainable
- Uses DeepSpeed ZeRO-2 by default for distributed training
- Not compatible with ZeRO-3 when fine-tuning base models with trainable embedding layers
- Absolute path for the model is recommended as LoRA saves adapter configurations referencing the original model

Sources: [README.md:663-674](), [finetune.py:330-356]()

### Q-LoRA Fine-tuning

Q-LoRA combines LoRA with 4-bit quantization, enabling fine-tuning in extremely memory-constrained environments.

**Usage:**
```bash
# Single GPU training
bash finetune/finetune_qlora_single_gpu.sh
# Distributed training
bash finetune/finetune_qlora_ds.sh
```

**Key considerations:**
- Only supports FP16 (not BF16)
- Requires loading a quantized model (like Qwen-7B-Chat-Int4)
- Not recommended if your fine-tuning introduces new special tokens
- For single-GPU training, may require installing `mpi4py`

Sources: [README.md:676-689](), [finetune.py:283-293]()

## Performance & Resource Requirements

### Memory Usage by Model Size and Method

The following table shows GPU memory requirements for different models, methods, and sequence lengths:

| Model Size | Method | Sequence Length |
|------------|--------|-----------------|
|            |        | 1024 | 2048 | 4096 | 8192 |
| 1.8B | LoRA | 6.7GB | 11.0GB | 16.2GB | 21.8GB |
| 1.8B | LoRA (emb) | 13.7GB | 15.1GB | 19.7GB | 27.7GB |
| 1.8B | Q-LoRA | 5.8GB | 7.8GB | 10.2GB | 15.8GB |
| 1.8B | Full-parameter | 43.5GB | 43.5GB | 47.1GB | 48.3GB |
| 7B | LoRA | 20.1GB | 23.8GB | 29.7GB | 36.6GB |
| 7B | LoRA (emb) | 33.7GB | 35.1GB | 39.2GB | 48.5GB |
| 7B | Q-LoRA | 11.5GB | 13.9GB | 16.9GB | 23.5GB |
| 7B | Full-parameter (2 GPUs) | 139.2GB | 162.0GB | - | - |
| 14B | LoRA | 34.6GB | 37.4GB | 42.5GB | 55.2GB |
| 14B | LoRA (emb) | 51.2GB | 54.1GB | 56.8GB | 67.7GB |
| 14B | Q-LoRA | 18.7GB | 19.9GB | 23.0GB | 27.9GB |
| 72B | LoRA + DS Zero3 (4 GPUs) | 215.4GB | 228.8GB | 249.0GB | 289.2GB |
| 72B | Q-LoRA | 61.4GB | 64.1GB | 68.0GB | 75.6GB |

Note: "LoRA (emb)" refers to LoRA with trainable embedding and output layers, needed when fine-tuning base models instead of chat models.

Sources: [README.md:796-878]()

### Training Speed Comparison

| Model Size | Method | Seconds per Iteration |
|------------|--------|----------------------|
|            |        | 1024 | 2048 | 4096 | 8192 |
| 7B | LoRA | 2.8s | 5.2s | 10.1s | 21.3s |
| 7B | Q-LoRA | 3.5s | 7.0s | 11.6s | 22.3s |
| 14B | LoRA | 4.4s | 8.4s | 17.0s | 36.0s |
| 14B | Q-LoRA | 8.2s | 11.8s | 20.1s | 38.3s |
| 72B | LoRA (4 GPUs) | 29.4s | 45.7s | 83.4s | 161.5s |
| 72B | Q-LoRA | 41.4s | 59.5s | 97.7s | 179.8s |

Sources: [README.md:796-878]()

### Hardware Recommendations

Based on the memory requirements:

| Model | Method | Minimum GPU Configuration |
|-------|--------|---------------------------|
| Qwen-1.8B | Q-LoRA | 1× 8GB GPU |
| Qwen-1.8B | LoRA | 1× 16GB GPU |
| Qwen-1.8B | Full-parameter | 1× 48GB GPU |
| Qwen-7B | Q-LoRA | 1× 16GB GPU |
| Qwen-7B | LoRA | 1× 24GB GPU |
| Qwen-7B | Full-parameter | 2× 80GB GPUs |
| Qwen-14B | Q-LoRA | 1× 24GB GPU |
| Qwen-14B | LoRA | 1× 40GB GPU |
| Qwen-72B | Q-LoRA | 1× 80GB GPU |
| Qwen-72B | LoRA | 4× 80GB GPUs |

## Working with Fine-tuned Models

### Loading Fine-tuned Models

#### Loading LoRA/Q-LoRA Adapters

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,  # path to the output directory
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:696-704]()

#### Merging LoRA Adapters with Base Models

For LoRA (not supported for Q-LoRA):

```python
from peft import AutoPeftModelForCausalLM

model = AutoPeftModelForCausalLM.from_pretrained(
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval()

merged_model = model.merge_and_unload()
merged_model.save_pretrained(new_model_directory, max_shard_size="2048MB", safe_serialization=True)

# Save the tokenizer too
from transformers import AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained(path_to_adapter, trust_remote_code=True)
tokenizer.save_pretrained(new_model_directory)
```

Sources: [README.md:710-735]()

### Quantizing Fine-tuned Models

To quantize a full-parameter fine-tuned model or a merged LoRA model:

```bash
python run_gptq.py \
    --model_name_or_path $YOUR_FINETUNED_MODEL_PATH \
    --data_path $DATA \
    --out_path $OUTPUT_PATH \
    --bits 4  # 4 for Int4; 8 for Int8
```

After quantization:
1. Copy all `*.py`, `*.cu`, `*.cpp` files and `generation_config.json` to the output path
2. Rename `gptq.safetensors` to `model.safetensors`

Sources: [README.md:742-779]()

## Multi-node Fine-tuning

For large models or to speed up training, Qwen supports multi-node fine-tuning across multiple machines.

### Configuration

To enable multi-node training, configure the following in your training script:
- `MASTER_ADDR`: IP address of the master node
- `MASTER_PORT`: Available port for communication
- `NNODES`: Total number of nodes
- `NODE_RANK`: Rank of the current node (0 for master)

### Best Practices

- DeepSpeed ZeRO-3 requires high inter-node communication bandwidth and may reduce training speed
- ZeRO-2 is recommended for multi-node fine-tuning
- Set batch size and gradient accumulation steps based on your network bandwidth
- Refer to [torchrun](https://pytorch.org/docs/stable/elastic/run.html) for more details on distributed training

Sources: [README.md:782-785]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**
   - Reduce sequence length (`--model_max_length`)
   - Use a more memory-efficient method (e.g., switch from LoRA to Q-LoRA)
   - Enable gradient checkpointing
   - Reduce batch size or increase gradient accumulation steps

2. **Missing Files After Saving**
   - `.cu` and `.cpp` files may not be saved with the model
   - Manually copy these files from the original model directory

3. **PEFT Version Conflicts**
   - If using `peft>=0.8.0`, it may try to load the tokenizer without `trust_remote_code=True`
   - Either downgrade to `peft<0.8.0` or move tokenizer files elsewhere

4. **Training Issues with Base Models**
   - When fine-tuning base models (non-chat) with LoRA, embedding and output layers need to be trainable
   - This is handled automatically in the scripts but may need adjustment for custom setups

Sources: [README.md:699-707](), [README.md:734-736]()

### Fine-tuning Components and Flow

```mermaid
graph TD
    subgraph "Input Processing"
        JSON["JSON Training Data"] --> ParseData["JSON Parsing"]
        ParseData --> DataModule["make_supervised_data_module()"]
        DataModule --> Dataset["SupervisedDataset/\nLazySupervisedDataset"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments\n- model_name_or_path"] --> Train["train()"]
        DataArgs["DataArguments\n- data_path\n- eval_data_path"] --> Train
        TrainingArgs["TrainingArguments\n- model_max_length\n- use_lora"] --> Train
        LoraArgs["LoraArguments\n- lora_r, lora_alpha\n- lora_target_modules\n- q_lora"] --> Train
    end
    
    subgraph "Model Loading & Preparation"
        Train --> LoadModel["AutoModelForCausalLM.from_pretrained()"]
        Train --> LoadTokenizer["AutoTokenizer.from_pretrained()"]
        
        LoadModel --> |"if use_lora"| ConfigLoRA["Configure LoRA"]
        ConfigLoRA --> |"if q_lora"| PrepareModel["prepare_model_for_kbit_training()"]
        PrepareModel --> ApplyPeft["get_peft_model()"]
        ConfigLoRA --> |"if not q_lora"| ApplyPeft
        
        LoadModel --> |"if not use_lora"| ModelReady["Model Ready for Training"]
        ApplyPeft --> ModelReady
    end
    
    subgraph "Training & Saving"
        Dataset --> HFTrainer["Trainer"]
        ModelReady --> HFTrainer
        LoadTokenizer --> HFTrainer
        
        HFTrainer --> RunTraining["trainer.train()"]
        RunTraining --> SaveModel["safe_save_model_for_hf_trainer()"]
    end
```

Sources: [finetune.py:40-374]()

By following this guide, you should be able to fine-tune Qwen models effectively for your specific applications, choosing the appropriate method based on your available resources and performance requirements.

---

# Page: Full Parameter Fine-tuning

# Full Parameter Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)

</details>



## Purpose and Scope

This document covers the process of full parameter fine-tuning for Qwen models, where all model parameters are updated during training. This approach typically provides the best performance but requires more computational resources compared to parameter-efficient methods. For more efficient fine-tuning methods with lower memory requirements, see [LoRA Fine-tuning](#4.2) and [Q-LoRA Fine-tuning](#4.3).

## Overview

Full parameter fine-tuning updates all parameters in the pre-trained model to adapt it to specific tasks or domains. The Qwen repository implements this using DeepSpeed ZeRO-3 for memory efficiency, allowing training of larger models on limited hardware.

### Full Parameter Fine-tuning Workflow

```mermaid
flowchart TD
    subgraph "Input"
        data["JSON Training Data"]
        model["Pre-trained Qwen Model"]
    end
    
    subgraph "Processing"
        preprocess["preprocess() Function"]
        dataset["SupervisedDataset"]
        trainer["HF Trainer with DeepSpeed ZeRO-3"]
    end
    
    subgraph "Output"
        finetuned["Fine-tuned Full Model"]
    end
    
    data --> preprocess
    preprocess --> dataset
    dataset --> trainer
    model --> trainer
    trainer --> finetuned
```

Sources: [finetune.py:124-176](), [finetune.py:256-370]()

## Requirements and Setup

### Hardware Requirements

Full parameter fine-tuning is resource-intensive and typically requires:
- Multiple high-memory GPUs (recommended)
- DeepSpeed ZeRO-3 configuration for distributed training

### Dependencies

The implementation uses:
- Hugging Face Transformers
- DeepSpeed
- PyTorch

## Implementation Details

### Key Components

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
    }
    
    class DataArguments {
        +data_path: str
        +eval_data_path: str
        +lazy_preprocess: bool
    }
    
    class TrainingArguments {
        +cache_dir: str
        +optim: str
        +model_max_length: int
        +use_lora: bool
    }
    
    class DataModule {
        +train_dataset
        +eval_dataset
    }
    
    class Trainer {
        +train()
        +save_state()
    }
    
    ModelArguments --> train
    DataArguments --> train
    TrainingArguments --> train
    train --> DataModule: create
    train --> Trainer: initialize
    Trainer --> safe_save_model_for_hf_trainer: save model
```

Sources: [finetune.py:24-50](), [finetune.py:256-370]()

### Data Preparation

The fine-tuning process requires training data in a specific JSON format with conversations between user and assistant. The system supports two dataset modes:

1. **Regular mode**: Loads and processes all data at once (`SupervisedDataset`)
2. **Lazy mode**: Processes data on-demand (`LazySupervisedDataset`)

#### Expected JSON Format

```json
[
  {
    "conversations": [
      {"from": "user", "value": "Hello, who are you?"},
      {"from": "assistant", "value": "I am an AI assistant."}
    ]
  },
  {
    "conversations": [
      {"from": "user", "value": "Tell me about AI."},
      {"from": "assistant", "value": "AI stands for artificial intelligence..."}
    ]
  }
]
```

The `preprocess` function converts these conversations into formats suitable for training, including applying special tokens like `<|im_start|>` and `<|im_end|>` to structure the input.

Sources: [finetune.py:125-176](), [finetune.py:179-231]()

### Training Configuration

The training process is managed through several parameter classes:

| Parameter Class | Purpose | Key Parameters |
|----------------|---------|----------------|
| `ModelArguments` | Specifies model paths | `model_name_or_path` |
| `DataArguments` | Configures data sources | `data_path`, `eval_data_path`, `lazy_preprocess` |
| `TrainingArguments` | Controls training behavior | `model_max_length`, `optim`, `output_dir` |

Sources: [finetune.py:24-50]()

### Training Process

The training process follows these key steps:

1. **Parse arguments** - Process command-line arguments for model, data, and training configuration
2. **Load model and tokenizer** - Initialize the pre-trained Qwen model
3. **Prepare data** - Set up datasets from the provided JSON files
4. **Initialize trainer** - Configure the Hugging Face Trainer with DeepSpeed
5. **Train model** - Execute the training process
6. **Save model** - Save the fine-tuned model correctly handling ZeRO-3 partitioned state

Sources: [finetune.py:256-370]()

### Model Loading and Configuration

```python
model = transformers.AutoModelForCausalLM.from_pretrained(
    model_args.model_name_or_path,
    config=config,
    cache_dir=training_args.cache_dir,
    device_map=device_map,
    trust_remote_code=True,
    **model_load_kwargs,
)
```

The model loading process disables caching (`config.use_cache = False`) to improve training efficiency and supports proper DeepSpeed integration.

Sources: [finetune.py:294-327]()

### DeepSpeed Integration

Full parameter fine-tuning leverages DeepSpeed ZeRO-3 for efficient distributed training. The implementation includes special handling when saving models trained with ZeRO-3:

```mermaid
flowchart TD
    subgraph "safe_save_model_for_hf_trainer"
        checkZero3["Check if DeepSpeed ZeRO-3 is enabled"]
        checkZero3 -->|Yes| consolidate["Consolidate ZeRO-3 state dict"]
        checkZero3 -->|No| normalState["Use normal state dict"]
        consolidate --> saveModel["Save model if should_save and local_rank == 0"]
        normalState --> saveModel
    end
```

Sources: [finetune.py:109-122]()

## Usage Guide

### Running Full Parameter Fine-tuning

The repository includes shell scripts for fine-tuning, but you can also run the process directly using:

```bash
deepspeed --num_gpus=8
  finetune.py
  --model_name_or_path Qwen/Qwen-7B
  --data_path train_data.json
  --eval_data_path eval_data.json
  --output_dir output/qwen-7b-finetuned
  --model_max_length 2048
  --num_train_epochs 3
  --per_device_train_batch_size 4
  --gradient_accumulation_steps 4
  --save_strategy epoch
  --learning_rate 1e-5
  --lr_scheduler_type cosine
  --warmup_ratio 0.05
  --weight_decay 0.01
  --deepspeed ds_config.json
```

### DeepSpeed Configuration

A sample DeepSpeed configuration file (`ds_config.json`) might look like:

```json
{
  "train_batch_size": "auto",
  "train_micro_batch_size_per_gpu": "auto",
  "gradient_accumulation_steps": "auto",
  "gradient_clipping": 1.0,
  "zero_optimization": {
    "stage": 3,
    "offload_optimizer": {
      "device": "cpu"
    },
    "offload_param": {
      "device": "cpu"
    },
    "overlap_comm": true,
    "contiguous_gradients": true,
    "reduce_bucket_size": "auto",
    "stage3_prefetch_bucket_size": "auto",
    "stage3_param_persistence_threshold": "auto"
  },
  "fp16": {
    "enabled": true,
    "loss_scale": 0,
    "loss_scale_window": 1000,
    "initial_scale_power": 16,
    "hysteresis": 2,
    "min_loss_scale": 1
  },
  "optimizer": {
    "type": "AdamW",
    "params": {
      "lr": "auto",
      "betas": "auto",
      "eps": "auto",
      "weight_decay": "auto"
    }
  }
}
```

## Common Issues and Tips

1. **Memory Errors**: If you encounter out-of-memory errors:
   - Reduce batch size
   - Increase gradient accumulation steps
   - Adjust ZeRO-3 configuration for more CPU offloading

2. **Training Speed**: To optimize training speed:
   - Use NVMe SSDs for offloaded parameters and optimizer states
   - Adjust `stage3_param_persistence_threshold` in DeepSpeed config

3. **Compatibility Notes**:
   - Full parameter fine-tuning is incompatible with LoRA when using DeepSpeed ZeRO-3 on base models
   - Use ZeRO-3 + LoRA only with chat models, not base models

Sources: [finetune.py:285-292]()

## Comparison with Other Fine-tuning Methods

```mermaid
graph LR
    subgraph "Fine-tuning Methods"
        A["Full Parameter Fine-tuning"] --- B["LoRA Fine-tuning"]
        B --- C["Q-LoRA Fine-tuning"]
    end
    
    subgraph "Characteristics"
        A1["- Updates all parameters
        - Highest memory usage
        - Best performance
        - Uses DeepSpeed ZeRO-3"] --- A
        
        B1["- Updates adapter matrices
        - Lower memory usage
        - Faster training
        - Adapter can be shared"] --- B
        
        C1["- Uses quantized model
        - Lowest memory usage
        - Works on consumer GPUs
        - Quantized base model"] --- C
    end
```

Sources: [finetune.py:285-356]()

## Saving and Loading Fine-tuned Models

After training, the model is saved using the `safe_save_model_for_hf_trainer` function which handles ZeRO-3 state consolidation. The saved model can be loaded like any Hugging Face model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("path/to/fine-tuned-model")
model = AutoModelForCausalLM.from_pretrained("path/to/fine-tuned-model", trust_remote_code=True)
```

Sources: [finetune.py:109-122](), [finetune.py:370]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)
- [finetune/finetune_lora_ds.sh](finetune/finetune_lora_ds.sh)
- [finetune/finetune_lora_single_gpu.sh](finetune/finetune_lora_single_gpu.sh)

</details>



## Purpose and Scope

This document explains how to perform Parameter-Efficient Fine-Tuning (PEFT) using the Low-Rank Adaptation (LoRA) technique on Qwen models. LoRA allows you to fine-tune large language models with significantly fewer trainable parameters than full fine-tuning, resulting in faster training, reduced memory requirements, and smaller adapter checkpoints.

For full-parameter fine-tuning, see [Full Parameter Fine-tuning](#4.1). For memory-efficient fine-tuning using quantized models, see [Q-LoRA Fine-tuning](#4.3).

## What is LoRA?

LoRA is a technique that freezes the pre-trained model weights and instead injects trainable rank decomposition matrices into transformer layers. These low-rank matrices can efficiently adapt the model to new tasks with only a small fraction of trainable parameters.

```mermaid
flowchart LR
    subgraph "LoRA Architecture"
        Input["Input"] --> FrozenWeights["Frozen Pre-trained\nWeights"]
        Input --> LoRAPath["LoRA Path (Trainable)"]
        LoRAPath --> MatrixA["Matrix A\n(Trainable)"]
        MatrixA --> MatrixB["Matrix B\n(Trainable)"]
        MatrixB --> Scale["Scale by α/r"]
        FrozenWeights --> Addition("+")
        Scale --> Addition
        Addition --> Output["Output"]
    end
```

Sources: [finetune.py:53-63]()

## Key LoRA Parameters in Qwen

The Qwen codebase implements LoRA using the PEFT library from Hugging Face. The key parameters that control LoRA fine-tuning are defined in the `LoraArguments` class:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 64 | Rank of the LoRA update matrices |
| `lora_alpha` | 16 | Scaling factor for LoRA weights (higher means stronger adaptation) |
| `lora_dropout` | 0.05 | Dropout probability for LoRA layers |
| `lora_target_modules` | ["c_attn", "c_proj", "w1", "w2"] | List of modules to apply LoRA to |
| `lora_weight_path` | "" | Path to pre-trained LoRA weights (if loading an existing adapter) |
| `lora_bias` | "none" | Bias training configuration ("none", "all", or "lora_only") |

Sources: [finetune.py:53-63]()

## LoRA Fine-tuning Workflow

```mermaid
flowchart TD
    Data["Training Data\n(JSON conversations)"] --> Script["Fine-tuning Scripts"]
    
    Script --> SingleGPU["Single GPU\nfinetune_lora_single_gpu.sh"]
    Script --> MultiGPU["Multi-GPU with DeepSpeed\nfinetune_lora_ds.sh"]
    
    subgraph "Fine-tuning Process"
        Config["Configure LoRA Parameters"]
        LoadModel["Load Pre-trained Qwen Model"]
        ApplyLoRA["Apply LoRA Configuration"]
        Finetune["Fine-tune Model"]
        SaveAdapter["Save LoRA Adapter Weights"]
    end
    
    SingleGPU --> Config
    MultiGPU --> Config
    Config --> LoadModel
    LoadModel --> ApplyLoRA
    ApplyLoRA --> Finetune
    Finetune --> SaveAdapter
    
    SaveAdapter --> Deploy["Deploy Options"]
    Deploy --> UseAdapter["Use Adapter with Base Model"]
    Deploy --> MergeAdapter["Merge Adapter with Base Model"]
```

Sources: [finetune.py:255-371](), [finetune/finetune_lora_ds.sh](), [finetune/finetune_lora_single_gpu.sh]()

## Setting Up LoRA Fine-tuning

### Data Preparation

The training data should be a JSON file consisting of a list of conversations formatted as follows:

```json
[
  {
    "conversations": [
      {
        "from": "user",
        "value": "Hello, how are you?"
      },
      {
        "from": "assistant",
        "value": "I'm doing well, thank you! How can I help you today?"
      }
    ]
  },
  // More conversation examples...
]
```

The training script automatically preprocesses this data for the Qwen token format.

Sources: [finetune.py:125-176]()

### Code Implementation

The LoRA implementation in Qwen leverages the PEFT library and consists of several key components:

```mermaid
classDiagram
    class LoraArguments {
        +int lora_r
        +int lora_alpha
        +float lora_dropout
        +List[str] lora_target_modules
        +str lora_weight_path
        +str lora_bias
        +bool q_lora
    }
    
    class LoraConfig {
        +r
        +lora_alpha
        +target_modules
        +lora_dropout
        +bias
        +task_type
        +modules_to_save
    }
    
    class train {
        +parse_arguments()
        +load_model()
        +apply_lora()
        +load_data()
        +create_trainer()
        +run_training()
        +save_model()
    }
    
    class safe_save_model_for_hf_trainer {
        +save_state_dict()
    }
    
    LoraArguments --> LoraConfig: used to create
    LoraConfig --> train: configures LoRA
    train --> safe_save_model_for_hf_trainer: saves LoRA weights
```

Sources: [finetune.py:53-63](), [finetune.py:330-349](), [finetune.py:109-122]()

## Running LoRA Fine-tuning

### Single GPU Fine-tuning

For single GPU fine-tuning, use the `finetune_lora_single_gpu.sh` script:

```bash
bash finetune/finetune_lora_single_gpu.sh -m "Qwen/Qwen-7B" -d "path_to_your_data.json"
```

Key parameters in the script:

- BF16 precision (`--bf16 True`)
- 5 training epochs (`--num_train_epochs 5`)
- Batch size of 2 with 8 gradient accumulation steps
- Learning rate of 3e-4 with cosine scheduler
- Maximum sequence length of 512 tokens

Sources: [finetune/finetune_lora_single_gpu.sh:37-62]()

### Multi-GPU Distributed Fine-tuning

For multi-GPU fine-tuning with DeepSpeed, use the `finetune_lora_ds.sh` script:

```bash
bash finetune/finetune_lora_ds.sh -m "Qwen/Qwen-7B" -d "path_to_your_data.json"
```

Additional parameters for distributed training:

- `NNODES`: Number of nodes (workers)
- `NODE_RANK`: Rank of this worker
- `MASTER_ADDR`: IP address of the rank-0 worker
- `MASTER_PORT`: Port for communication

The distributed training uses DeepSpeed ZeRO-2 by default (configurable in `ds_config_zero2.json`).

Sources: [finetune/finetune_lora_ds.sh:11-96]()

## Technical Implementation Details

### LoRA Application to Model

When the `use_lora` flag is set, the code:

1. Determines which modules to save based on whether it's a chat model or using Q-LoRA
2. Creates a `LoraConfig` object with the specified parameters
3. For Q-LoRA, prepares the model for 4-bit training
4. Applies the LoRA configuration to the model using `get_peft_model`
5. Enables gradient checkpointing if specified

```python
if training_args.use_lora:
    if lora_args.q_lora or is_chat_model:
        modules_to_save = None
    else:
        modules_to_save = ["wte", "lm_head"]
    lora_config = LoraConfig(
        r=lora_args.lora_r,
        lora_alpha=lora_args.lora_alpha,
        target_modules=lora_args.lora_target_modules,
        lora_dropout=lora_args.lora_dropout,
        bias=lora_args.lora_bias,
        task_type="CAUSAL_LM",
        modules_to_save=modules_to_save
    )
    # [Additional preparation for Q-LoRA]
    model = get_peft_model(model, lora_config)
```

Sources: [finetune.py:330-349]()

### LoRA Weight Saving

The `safe_save_model_for_hf_trainer` function handles saving LoRA weights:

1. For DeepSpeed Zero-3, it consolidates the model's 16-bit state
2. For LoRA models, it extracts only the LoRA-specific weights
3. It saves the state dict to the output directory

Sources: [finetune.py:109-122]()

## Compatibility and Limitations

- **Base Models vs. Chat Models**: The code handles base models and chat models differently. For chat models, no additional modules are saved beyond the LoRA parameters.
- **DeepSpeed Zero-3**: Zero-3 is incompatible with LoRA when fine-tuning base models, but works with chat models.
- **Memory Efficiency**: While LoRA is memory-efficient, for extremely large models or very small GPUs, consider Q-LoRA instead (see [Q-LoRA Fine-tuning](#4.3)).

Sources: [finetune.py:285-292]()

## Fine-tuning Example Walkthrough

Here's a complete example of the LoRA fine-tuning process:

1. **Prepare your data** in the JSON conversation format
2. **Choose your model** (e.g., `Qwen/Qwen-7B` or `Qwen/Qwen-14B`)
3. **Run the fine-tuning script**:
   ```bash
   bash finetune/finetune_lora_single_gpu.sh -m "Qwen/Qwen-7B" -d "your_data.json"
   ```
4. **Wait for training to complete** (the script will save checkpoints at regular intervals)
5. **Use the fine-tuned model** by loading both the base model and the LoRA adapter

The resulting LoRA adapter will be saved in the `output_qwen` directory (or your specified output directory).

Sources: [finetune/finetune_lora_single_gpu.sh](), [finetune/finetune_lora_ds.sh]()

## Advanced Usage

### Custom LoRA Target Modules

You can customize which modules to apply LoRA to by modifying the `lora_target_modules` parameter. The default targets in Qwen are:
- `c_attn`: Attention query, key, value projection
- `c_proj`: Attention output projection
- `w1`: MLP intermediate projection
- `w2`: MLP output projection

### Loading and Merging LoRA Weights

After fine-tuning, you can either:
1. Load the base model and apply the LoRA adapter at runtime
2. Merge the LoRA weights with the base model to create a standalone model

The first approach keeps the adapter separate, allowing you to switch between different adapters. The second approach creates a single model file but loses the parameter efficiency benefits.

---

# Page: Q-LoRA Fine-tuning

# Q-LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune.py](finetune.py)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [finetune/ds_config_zero3.json](finetune/ds_config_zero3.json)
- [finetune/finetune_qlora_ds.sh](finetune/finetune_qlora_ds.sh)
- [finetune/finetune_qlora_single_gpu.sh](finetune/finetune_qlora_single_gpu.sh)

</details>



This document provides detailed technical guidance on using Quantized Low-Rank Adaptation (Q-LoRA) for fine-tuning Qwen models. Q-LoRA combines quantization with Low-Rank Adaptation to enable memory-efficient fine-tuning on consumer-grade hardware. For information about standard LoRA fine-tuning, see [LoRA Fine-tuning](#4.2).

## 1. Introduction to Q-LoRA

Q-LoRA is a parameter-efficient fine-tuning technique that builds upon LoRA by working with quantized base models. This approach offers several advantages:

- **Memory Efficiency**: Uses 4-bit quantized base models, drastically reducing VRAM requirements
- **Training Efficiency**: Enables fine-tuning large language models on consumer hardware with limited VRAM
- **Performance Retention**: Maintains comparable performance to full fine-tuning despite the quantization
- **Lower Computational Cost**: Requires less compute for training compared to full fine-tuning

In the Qwen implementation, Q-LoRA leverages 4-bit quantized models (Int4) and applies PEFT (Parameter-Efficient Fine-Tuning) techniques to optimize the fine-tuning process.

Sources: [finetune.py:63-64](), [finetune.py:307-317](), [finetune.py:344-347]()

## 2. Q-LoRA Architecture in Qwen

Q-LoRA fine-tuning in the Qwen codebase follows this general architecture:

```mermaid
flowchart TD
    subgraph "Q-LoRA System Architecture"
        A["Quantized Base Model<br/>(4-bit)"] --> B["prepare_model_for_kbit_training()"]
        B --> C["get_peft_model()<br/>with LoRA Config"]
        C --> D["PEFT Model<br/>with Trainable Adapters"]
        E["Training Data<br/>(JSON format)"] --> F["Data Processing"]
        F --> G["SupervisedDataset/<br/>LazySupervisedDataset"]
        G --> H["Training Loop"]
        D --> H
        H --> I["Save LoRA Adapter<br/>Weights"]
    end
```

The implementation involves:

1. **Loading a quantized model**: Qwen uses GPTQ-quantized models (Int4) as the base for Q-LoRA fine-tuning.
2. **Preparing the model for k-bit training**: Using the `prepare_model_for_kbit_training` function from PEFT.
3. **Applying LoRA configuration**: Adding trainable low-rank adapters to specific layers.
4. **Training with memory optimization**: Using DeepSpeed ZeRO for distributed training when needed.

Sources: [finetune.py:307-319](), [finetune.py:330-352](), [finetune.py:358-370]()

## 3. Key Components

### 3.1 Quantization Configuration

Q-LoRA uses GPTQ quantization with 4-bit precision. The quantization configuration is specified when loading the model:

```mermaid
flowchart LR
    subgraph "Quantization Setup"
        A["AutoModelForCausalLM.from_pretrained()"] --> B["GPTQConfig"]
        B -- "Parameters" --> C["bits=4<br/>disable_exllama=True"]
    end
```

The quantization is applied only when both `use_lora` and `q_lora` flags are enabled.

Sources: [finetune.py:307-319]()

### 3.2 LoRA Configuration

The LoRA configuration defines how the adapters are applied to the model:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| lora_r | 64 | Rank of the LoRA adapters |
| lora_alpha | 16 | Alpha parameter for LoRA scaling |
| lora_dropout | 0.05 | Dropout probability for LoRA layers |
| lora_target_modules | ["c_attn", "c_proj", "w1", "w2"] | Model layers to apply LoRA to |
| lora_bias | "none" | Whether to train bias terms |

Sources: [finetune.py:54-63](), [finetune.py:335-343]()

## 4. Usage

Q-LoRA fine-tuning in Qwen can be executed in two modes:

### 4.1 Single GPU Fine-tuning

The simplest way to use Q-LoRA is with a single GPU:

```mermaid
flowchart LR
    subgraph "Single GPU Q-LoRA Workflow"
        A["Prepare Data<br/>(JSON format)"] --> B["Run finetune_qlora_single_gpu.sh"]
        B --> C["Model Trains<br/>with Q-LoRA"]
        C --> D["Output: LoRA<br/>Adapter Weights"]
    end
```

To run single GPU Q-LoRA fine-tuning:

```bash
bash finetune/finetune_qlora_single_gpu.sh -m Qwen/Qwen-7B-Chat-Int4 -d path_to_your_data.json
```

Sources: [finetune/finetune_qlora_single_gpu.sh:5-9](), [finetune/finetune_qlora_single_gpu.sh:41-66]()

### 4.2 Multi-GPU Distributed Fine-tuning

For larger models or datasets, distributed training with DeepSpeed is supported:

```mermaid
flowchart LR
    subgraph "Multi-GPU Q-LoRA Workflow"
        A["Prepare Data<br/>(JSON format)"] --> B["Configure<br/>Distribution Parameters"]
        B --> C["Run finetune_qlora_ds.sh<br/>on Each Worker"]
        C --> D["Distributed Training<br/>with DeepSpeed ZeRO-2"]
        D --> E["Output: LoRA<br/>Adapter Weights"]
    end
```

To run distributed Q-LoRA fine-tuning:

```bash
# Set these variables for each worker
export NNODES=2  # Total number of workers
export NODE_RANK=0  # Rank of this worker (0-indexed)
export MASTER_ADDR=192.168.1.1  # IP of the rank-0 worker
export MASTER_PORT=6001  # Communication port

# Run the training script
bash finetune/finetune_qlora_ds.sh -m Qwen/Qwen-7B-Chat-Int4 -d path_to_your_data.json
```

Sources: [finetune/finetune_qlora_ds.sh:11-24](), [finetune/finetune_qlora_ds.sh:68-93]()

## 5. Data Format

Training data should be in JSON format with a specific structure:

```json
[
  {
    "conversations": [
      {"from": "user", "value": "Hello, who are you?"},
      {"from": "assistant", "value": "I am a helpful AI assistant."}
    ]
  },
  ...
]
```

The data processing pipeline handles the conversion of conversations into model inputs and labels.

Sources: [finetune.py:125-176](), [finetune.py:179-201]()

## 6. Training Configuration

The default training configuration settings for Q-LoRA include:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| fp16 | True | Use FP16 precision (required for GPTQ compatibility) |
| num_train_epochs | 5 | Number of training epochs |
| per_device_train_batch_size | 2 | Batch size per GPU |
| gradient_accumulation_steps | 8 | Steps before updating weights |
| learning_rate | 3e-4 | Initial learning rate |
| warmup_ratio | 0.01 | Portion of training for warmup |
| lr_scheduler_type | "cosine" | Learning rate scheduler |
| model_max_length | 512 | Maximum sequence length |

These parameters can be modified in the shell script for specific use cases.

Sources: [finetune/finetune_qlora_single_gpu.sh:41-66](), [finetune/finetune_qlora_ds.sh:68-93]()

## 7. Memory Optimization

Q-LoRA uses several techniques to optimize memory usage:

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        A["4-bit Quantization<br/>(GPTQ)"] --> E["Reduced Memory<br/>Footprint"]
        B["Low-Rank Adapters<br/>(LoRA)"] --> E
        C["Gradient Checkpointing"] --> E
        D["DeepSpeed ZeRO-2"] --> E
    end
```

- **4-bit Quantization**: Reduces model size to approximately 1/8 of the original FP16 model
- **LoRA**: Only trains a small number of adapter parameters (~0.1-1% of total parameters)
- **Gradient Checkpointing**: Trades computation for memory by recomputing activations during backward pass
- **DeepSpeed ZeRO-2**: Optimizes memory by sharding optimizer states across GPUs in multi-GPU setups

Sources: [finetune.py:307-317](), [finetune/ds_config_zero2.json:32-44]()

## 8. Example Workflow

The complete Q-LoRA fine-tuning workflow:

```mermaid
flowchart TD
    A["Start"] --> B["Prepare Training Data<br/>(JSON format)"]
    B --> C["Choose Quantized Base Model<br/>(e.g., Qwen-7B-Chat-Int4)"]
    C --> D["Configure Training Parameters<br/>(epochs, learning rate, etc.)"]
    D --> E{"Multiple GPUs<br/>Available?"}
    E -- "Yes" --> F["Set Distributed<br/>Training Parameters"]
    F --> G["Run finetune_qlora_ds.sh<br/>on all workers"]
    E -- "No" --> H["Run finetune_qlora_single_gpu.sh"]
    G --> I["LoRA Adapter<br/>Weights Saved"]
    H --> I
    I --> J["Use or Merge Adapter<br/>with Base Model"]
    J --> K["End"]
```

Sources: [finetune/finetune_qlora_single_gpu.sh](), [finetune/finetune_qlora_ds.sh]()

## 9. Troubleshooting

Common issues and solutions:

1. **Out of Memory (OOM) errors**:
   - Reduce batch size or gradient accumulation steps
   - Enable gradient checkpointing if not already enabled
   - Consider using a smaller model (e.g., Qwen-1.8B-Chat-Int4)

2. **Slow Training**:
   - Make sure to use FP16 precision (`--fp16 True`) rather than BF16
   - Check if gradient checkpointing is enabled (this slows computation but saves memory)

3. **Compatibility Issues**:
   - Ensure that the base model is a quantized (Int4) version
   - FSDP and ZeRO-3 are incompatible with Q-LoRA

Sources: [finetune.py:278-284]()

## 10. Conclusion

Q-LoRA fine-tuning provides an efficient way to adapt Qwen models to specific tasks with limited computational resources. By using quantized models and low-rank adaptation, it enables fine-tuning of large language models on consumer hardware while maintaining good performance.

The implementation in the Qwen repository makes this technique accessible through straightforward scripts, supporting both single-GPU and distributed training scenarios.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_FR.md](README_FR.md)
- [docker/Dockerfile-cu121](docker/Dockerfile-cu121)

</details>



## Overview and Purpose

This document covers the advanced capabilities of Qwen models that extend beyond basic text generation and chat functionality. These features enable enhanced performance, reduced resource requirements, improved context handling, and specialized interaction capabilities for developers building with Qwen.

The following advanced features are documented in this section:
- Quantization techniques for efficient deployment
- Tool usage capabilities
- Long context understanding
- System prompt enhancements

For basic model usage and inference, see [Inference Guide](#3). For fine-tuning methods, refer to [Fine-tuning Guide](#4).

## Quantization

Quantization techniques in Qwen models reduce memory footprint and improve inference speed while maintaining model performance. Two primary quantization approaches are supported: GPTQ quantization and KV cache quantization.

```mermaid
flowchart TD
    subgraph "Qwen Quantization"
        Quant["Quantization Techniques"]
        Quant --> GPTQ["GPTQ Quantization"]
        Quant --> KVCache["KV Cache Quantization"]
        
        GPTQ --> Int4["Int4 Models"]
        GPTQ --> Int8["Int8 Models"]
        
        Int4 --> Int4Perf["✓ ~40% faster inference\n✓ ~50% memory reduction\n✓ minimal accuracy loss"]
        Int8 --> Int8Perf["✓ ~10% faster inference\n✓ ~35% memory reduction\n✓ minimal accuracy loss"]
        
        KVCache --> CacheFormat["Convert key/value cache\nfrom float to int8"]
        CacheFormat --> CacheBenefits["✓ Larger batch sizes\n✓ Longer generations\n✓ Reduced memory usage"]
    end
```

Sources: [README.md:417-456]()(Quantization section), [README.md:463-521]()(KV cache section)

### GPTQ Quantization

GPTQ quantization creates Int4 and Int8 versions of Qwen models, significantly reducing memory usage and improving inference speed with minimal performance degradation. The quantized models are available for all Qwen-Chat variants.

To use GPTQ quantized models, first install the required packages:

```bash
pip install auto-gptq optimum
```

Then load the model using the standard Hugging Face interface:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Model names: "Qwen/Qwen-7B-Chat-Int4", "Qwen/Qwen-14B-Chat-Int4" or Int8 variants
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat-Int4", trust_remote_code=True)
response, history = model.chat(tokenizer, "Hi", history=None)
```

Performance comparison between BF16, Int8, and Int4 quantization shows minimal impact on model capabilities:

| Quantization         | MMLU | CEval (val) | GSM8K | Humaneval |
|----------------------|:----:|:-----------:|:-----:|:---------:|
| Qwen-7B-Chat (BF16)  | 55.8 |    59.7     | 50.3  |   37.2    |
| Qwen-7B-Chat (Int8)  | 55.4 |    59.4     | 48.3  |   34.8    |
| Qwen-7B-Chat (Int4)  | 55.1 |    59.2     | 49.7  |   29.9    |
| Qwen-14B-Chat (BF16) | 64.6 |    69.8     | 60.1  |   43.9    |
| Qwen-14B-Chat (Int8) | 63.6 |    68.6     | 60.0  |   48.2    |
| Qwen-14B-Chat (Int4) | 63.3 |    69.0     | 59.8  |   45.7    |
| Qwen-72B-Chat (BF16) | 74.4 |    80.1     | 76.4  |   64.6    |
| Qwen-72B-Chat (Int8) | 73.5 |    80.1     | 73.5  |   62.2    |
| Qwen-72B-Chat (Int4) | 73.4 |    80.1     | 75.3  |   61.6    |

Sources: [README.md:417-456](), [README.md:442-455]()

### KV Cache Quantization

KV cache quantization compresses the attention key/value tensors during inference to reduce memory consumption, enabling larger batch sizes and longer generation sequences.

To use KV cache quantization:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_cache_quantization=True,
    use_cache_kernel=True,
    use_flash_attn=False  # Not compatible with flash attention
)
```

Memory usage with KV cache quantization:

1. Batch size comparison (2048 tokens generation):

| KV Cache Quantization |  bs=1  |  bs=4  | bs=16  | bs=32  | bs=64  | bs=100 |
|-----------------------|:------:|:------:|:------:|:------:|:------:|:------:|
| No                    | 16.3GB | 24.1GB | 31.7GB | 48.7GB |  OOM   |  OOM   |
| Yes                   | 15.5GB | 17.2GB | 22.3GB | 30.2GB | 48.2GB | 72.4GB |

2. Sequence length comparison (batch size=1):

| KV Cache Quantization | sl=512 | sl=1024 | sl=2048 | sl=4096 | sl=8192 |
|-----------------------|:------:|:-------:|:-------:|:-------:|:-------:|
| No                    | 15.2GB | 16.3GB  | 17.6GB  | 19.5GB  | 23.2GB  |
| Yes                   | 15.0GB | 15.5GB  | 15.8GB  | 16.6GB  | 17.6GB  |

Sources: [README.md:463-496]()

## Tool Usage

Qwen models support sophisticated tool usage capabilities through various methods, enabling the model to access external tools and APIs to enhance its capabilities.

```mermaid
flowchart TD
    subgraph "Tool Usage Capabilities"
        Tools["Tool Usage"]
        Tools --> ReAct["ReAct Prompting"]
        Tools --> FunctionCalling["Function Calling"]
        Tools --> HFAgent["Hugging Face Agent"]
        
        ReAct --> ReActFlow["1. Parse tool description\n2. Reason about tool selection\n3. Execute tools\n4. Use results"]
        
        FunctionCalling --> Functions["JSON schemas for\ntool definitions"]
        Functions --> FuncExec["Call external\nfunctions or APIs"]
        
        HFAgent --> HFConnect["Integration with\nHugging Face ecosystem"]
        HFConnect --> Capabilities["Access to various tools,\ndata sources, and APIs"]
    end
```

Sources: [README.md:54](), [README.md:38-43]()

### ReAct Prompting

ReAct (Reasoning and Acting) prompting enables Qwen models to solve complex tasks by interleaving reasoning steps with tool-using actions. This approach allows the model to break down problems, decide which tools to use, and integrate the results.

Qwen models are trained to follow ReAct patterns, where the model:
1. Parses tool descriptions and capabilities
2. Employs step-by-step reasoning about which tools to use
3. Generates syntactically correct tool calls
4. Incorporates tool outputs into subsequent reasoning

The ReAct approach is particularly useful for tasks requiring external knowledge, computation, or data access that the model can't perform directly.

Sources: [README.md:54]()

### Function Calling

Function calling allows Qwen models to use external tools by generating structured JSON that adheres to predefined function schemas. This capability is similar to the function calling feature in OpenAI models.

When used with the OpenAI-compatible API interface, developers can define functions with:
- Name
- Description
- Parameters (with JSON schema)

The model can then:
1. Determine which functions to call based on user input
2. Generate properly formatted arguments for the function
3. Allow the application to execute the function
4. Continue generation with the function results incorporated

This enables complex applications like retrieving information from databases, calling web APIs, performing calculations, and more.

Sources: [README.md:54]()

### Hugging Face Agent Integration

Qwen-Chat models can be integrated with the Hugging Face Agent framework, which provides a standardized way to connect language models with a wide variety of tools and services.

Through [Qwen-Agent](https://github.com/QwenLM/Qwen-Agent) (released alongside Qwen-14B), developers can:
- Connect Qwen models to the Hugging Face Transformers Agents ecosystem
- Access tools for web searching, image generation, code execution, and more
- Build complex applications that combine multiple tools in sequence

The Qwen-Agent integration demonstrates the model's ability to understand tool documentation and generate appropriate calls to external tools.

Sources: [README.md:67]()

## Long Context Understanding

Qwen models incorporate several techniques to effectively handle and process long contexts, enabling them to maintain coherence and relevance across extended text sequences.

```mermaid
flowchart TD
    subgraph "Long Context Capabilities"
        LongCtx["Long Context Understanding"]
        LongCtx --> CtxLength["Extended Context Length"]
        LongCtx --> NTK["NTK-aware Interpolation"]
        LongCtx --> WindowAttn["Window Attention"]
        LongCtx --> ScalingTech["LogN Attention Scaling"]
        
        CtxLength --> Models["Model Support"]
        Models --> Support["Qwen-1.8B: 32K\nQwen-7B: 32K\nQwen-14B: 8K\nQwen-72B: 32K"]
        
        NTK --> NTKDesc["Position embedding\ninterpolation technique"]
        
        WindowAttn --> WindowDesc["Local attention windows\nfor efficiency"]
        
        ScalingTech --> ScaleDesc["Logarithmic scaling of\nattention weights"]
    end
```

Sources: [README.md:38-43](), [README.md:55]()

### Extended Context Length

Qwen models support significantly longer context windows than traditional transformer models:

- Qwen-1.8B: 32K tokens
- Qwen-7B: 32K tokens
- Qwen-14B: 8K tokens
- Qwen-72B: 32K tokens

This extended context allows the models to:
- Process and generate longer documents in a single pass
- Maintain coherence across multi-turn conversations
- Analyze large code files or lengthy documents
- Synthesize information from extensive inputs

Extended context is essential for applications requiring comprehensive understanding of lengthy inputs, such as document summarization, complex reasoning tasks, and in-depth analysis.

Sources: [README.md:38-43]()

### Position Embedding Techniques

Qwen models implement advanced position embedding techniques to support longer contexts effectively:

1. **NTK-aware Interpolation**: A technique for extending position embeddings beyond training length by using Neural Tangent Kernel principles to properly scale and interpolate position information.

2. **Window Attention**: A mechanism that restricts attention to local windows of tokens, reducing computation while preserving performance on long sequences.

3. **LogN Attention Scaling**: A method for scaling attention scores based on the logarithm of the distance between tokens, maintaining the relative importance of nearby and distant tokens appropriately.

These techniques work together to allow Qwen models to handle sequences much longer than their pretraining context length while maintaining understanding and coherence.

Sources: [README.md:55]()

## System Prompt Enhancement

Qwen-1.8B-Chat and Qwen-72B-Chat feature enhanced system prompt capabilities, allowing more precise control over model behavior, style, and role-playing.

```mermaid
flowchart TD
    subgraph "System Prompt Enhancement"
        SysPrompt["System Prompt Capabilities"]
        SysPrompt --> Role["Role Playing"]
        SysPrompt --> Style["Style Control"]
        SysPrompt --> Behavior["Behavior Definition"]
        
        Role --> RoleExamples["Specific persona adoption:\n- Expert in a field\n- Character from media\n- Historical figure"]
        
        Style --> StyleExamples["Output formatting control:\n- Writing style\n- Response length\n- Language tone"]
        
        Behavior --> BehaviorExamples["Behavior parameters:\n- Task constraints\n- Response limitations\n- Ethical guidelines"]
        
        SysPrompt --> Models["Available in:\n- Qwen-1.8B-Chat\n- Qwen-72B-Chat"]
    end
```

Sources: [README.md:38-43](), [README.md:66]()

### Role Play

System prompts enable Qwen models to adopt specific roles or personas, enhancing their ability to provide domain-specific responses. This feature allows the model to simulate:

- Subject matter experts in specific fields
- Characters with defined personality traits
- Professional roles (doctor, lawyer, teacher, etc.)
- Creative entities (storytellers, poets, etc.)

By defining the role in the system prompt, all subsequent model responses are tailored to maintain consistency with that role.

Sources: [README.md:66]()

### Style Control

System prompt enhancement allows control over the style of model outputs, including:

- Formal vs. casual tone
- Verbose vs. concise responses
- Technical vs. simplified language
- Creative vs. factual writing style
- Language-specific conventions and idioms

This enables more customized responses that match user expectations or application requirements.

Sources: [README.md:66]()

### Behavior Definition

System prompts can define specific behavioral constraints for the model, such as:

- Setting boundaries on topics the model should discuss
- Defining the format of responses (bullet points, paragraphs, etc.)
- Specifying citation requirements
- Implementing ethical guardrails
- Prioritizing certain types of information

This capability is particularly useful for specialized applications where consistent adherence to specific guidelines is necessary.

Sources: [README.md:66]()

## Inference Performance

The combination of advanced features affects inference performance in terms of speed and memory usage. The table below shows performance metrics for different model sizes and quantization levels when generating 2048 tokens:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|:----------------:|:----------------:|
| 1.8B       | BF16         | 54.09           | 4.23GB           |
| 1.8B       | Int8         | 55.56           | 3.48GB           |
| 1.8B       | Int4         | 71.07           | 2.91GB           |
| 7B         | BF16         | 40.93           | 16.99GB          |
| 7B         | Int8         | 37.47           | 11.20GB          |
| 7B         | Int4         | 50.09           | 8.21GB           |
| 14B        | BF16         | 32.22           | 30.15GB          |
| 14B        | Int8         | 29.28           | 18.81GB          |
| 14B        | Int4         | 38.72           | 13.01GB          |
| 72B        | BF16         | 8.48            | 144.69GB (2xA100)|
| 72B        | Int8         | 9.05            | 81.27GB (2xA100) |
| 72B        | Int4         | 11.32           | 48.86GB          |
| 72B + vLLM | BF16         | 17.60           | 2xA100           |

Sources: [README.md:530-612]()

## Feature Compatibility Matrix

The following table outlines compatibility between different advanced features:

| Feature                 | Compatible With                                                      | Incompatible With               |
|-------------------------|---------------------------------------------------------------------|----------------------------------|
| GPTQ Int4/Int8         | KV Cache Quantization, System Prompt, Tool Usage                     | -                                |
| KV Cache Quantization  | GPTQ Int4/Int8, System Prompt, Tool Usage                            | Flash Attention                  |
| Long Context (32K)     | Qwen-1.8B/7B/72B series, Quantization, System Prompt, Tool Usage     | Qwen-14B (limited to 8K)         |
| System Prompt Enhanced | Qwen-1.8B-Chat, Qwen-72B-Chat, Quantization, KV Cache, Tool Usage    | Qwen-7B-Chat, Qwen-14B-Chat     |
| Tool Usage             | All model sizes, Quantization, KV Cache, Long Context, System Prompt | -                                |

Sources: [README.md:38-43](), [README.md:476-478]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides detailed information about quantization techniques used in the Qwen models, focused on improving inference efficiency while maintaining model performance. Quantization reduces the precision of model weights and intermediate values, resulting in smaller memory footprint and faster inference speeds. This document covers GPTQ model quantization and KV cache quantization available in the Qwen repository.

For information about fine-tuning these quantized models, see the [Fine-tuning Guide](#4).

## Overview of Quantization in Qwen

Qwen offers two primary quantization approaches:

1. **GPTQ Quantization**: Reduces the precision of model weights from 16-bit (BF16/FP16) to 8-bit (Int8) or 4-bit (Int4)
2. **KV Cache Quantization**: Compresses the attention key/value cache during inference to 8-bit

```mermaid
flowchart TD
    A["Full Precision Model (BF16/FP16)"] --> B["GPTQ Quantization"]
    A --> C["KV Cache Quantization"]
    
    B --> D["8-bit Quantized Model (Int8)"]
    B --> E["4-bit Quantized Model (Int4)"]
    
    C --> F["8-bit KV Cache (Int8)"]
    
    D --> G["Reduced Memory Usage"]
    E --> G
    F --> G
    
    D --> H["Faster Inference"]
    E --> H
    F --> H
    
    subgraph "Benefits"
        G
        H
    end
```

Sources: [README.md:414-462](), [README.md:462-521]()

## GPTQ Quantization

GPTQ quantization reduces the size of model weights to 4-bit or 8-bit precision, significantly decreasing memory usage while maintaining most of the model's performance. Qwen provides pre-quantized models in both Int4 and Int8 formats.

### Available Quantized Models

| Base Model | Int8 | Int4 |
|------------|------|------|
| Qwen-1.8B-Chat | ✓ | ✓ |
| Qwen-7B-Chat | ✓ | ✓ |
| Qwen-14B-Chat | ✓ | ✓ |
| Qwen-72B-Chat | ✓ | ✓ |

### Requirements and Installation

To use GPTQ quantized models, you need:

1. PyTorch 2.0 or above
2. Transformers 4.32.0 or above
3. Additional libraries: auto-gptq and optimum

```bash
pip install auto-gptq optimum
```

> **Note**: The pre-compiled `auto-gptq` packages have strict dependencies on specific versions of `torch` and CUDA. Version compatibility is important:
> - torch==2.1 auto-gptq>=0.5.1 transformers>=4.35.0 optimum>=1.14.0 peft>=0.6.1
> - torch>=2.0,<2.1 auto-gptq<0.5.0 transformers<4.35.0 optimum<1.14.0 peft>=0.5.0,<0.6.0

### Using Quantized Models

Using a quantized model is similar to using a standard model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat-Int4", trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

response, history = model.chat(tokenizer, "Hi", history=None)
```

### Performance Comparison

GPTQ quantized models maintain most of the performance of the full-precision models while significantly reducing memory usage and often improving inference speed.

```mermaid
graph LR
    subgraph "Performance Comparison"
        direction TB
        A["BF16 Models"] --> B["Full Accuracy\nLarger Memory Usage"]
        C["Int8 Models"] --> D["Minimal Accuracy Loss\n(~0.3-0.9% drop)\nReduced Memory"]
        E["Int4 Models"] --> F["Small Accuracy Loss\n(~0.5-1.5% drop)\nSignificantly Reduced Memory"]
    end
```

Benchmark results on key tasks:

| Quantization         | MMLU | CEval (val) | GSM8K | HumanEval |
|----------------------|:----:|:-----------:|:-----:|:---------:|
| Qwen-7B-Chat (BF16)  | 55.8 |    59.7     | 50.3  |   37.2    |
| Qwen-7B-Chat (Int8)  | 55.4 |    59.4     | 48.3  |   34.8    |
| Qwen-7B-Chat (Int4)  | 55.1 |    59.2     | 49.7  |   29.9    |

Sources: [README.md:414-462]()

## KV Cache Quantization

KV cache quantization is a technique that compresses the attention key-value cache during inference. This enables models to handle longer sequences and larger batch sizes with the same amount of GPU memory.

### How It Works

The KV cache stores intermediate key and value tensors from previous tokens to avoid recomputation. KV cache quantization converts these tensors from floating-point format to Int8 format during inference:

```mermaid
flowchart TD
    A["Attention Operation"] --> B["Generate Key/Value\n(Float Format)"]
    B --> C["Quantize to Int8"]
    C --> D["Store in Layer Past:\n((q_key, key_scale, key_zero_point),\n(q_value, value_scale, value_zero_point))"]
    
    E["Next Token Generation"] --> F["Read from Layer Past"]
    F --> G["Dequantize back to Float"]
    G --> H["Use in Attention Computation"]
```

### Enabling KV Cache Quantization

KV cache quantization can be enabled by setting two parameters in the model configuration:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_cache_quantization=True,
    use_cache_kernel=True,
    use_flash_attn=False  # KV cache quantization is not compatible with flash attention
)
```

> **Important**: KV cache quantization is currently incompatible with flash attention. If both are enabled, `use_flash_attn` will be automatically disabled.

### Memory Savings

KV cache quantization significantly reduces memory usage, especially for longer sequences and larger batch sizes:

**Impact on Batch Size**:

| USE KV Cache |  bs=1  |  bs=4  | bs=16  | bs=32  | bs=64  | bs=100 |
|--------------|:------:|:------:|:------:|:------:|:------:|:------:|
| No           | 16.3GB | 24.1GB | 31.7GB | 48.7GB |  OOM   |  OOM   |
| Yes          | 15.5GB | 17.2GB | 22.3GB | 30.2GB | 48.2GB | 72.4GB |

**Impact on Sequence Length**:

| USE KV Cache | sl=512 | sl=1024 | sl=2048 | sl=4096 | sl=8192 |
|--------------|:------:|:-------:|:-------:|:-------:|:-------:|
| No           | 15.2GB | 16.3GB  | 17.6GB  | 19.5GB  | 23.2GB  |
| Yes          | 15GB   | 15.5GB  | 15.8GB  | 16.6GB  | 17.6GB  |

Sources: [README.md:462-521]()

## Inference Performance of Quantized Models

The following tables show the inference speed and memory usage of different model sizes with different quantization methods.

### Speed and Memory Comparison

```mermaid
graph TD
    subgraph "Quantization Impact on Model Performance"
        direction TB
        A["Quantization Method"] --> B["Int4"]
        A --> C["Int8"]
        A --> D["BF16"]
        B --> E["Highest Speed\nLowest Memory"]
        C --> F["Moderate Speed\nModerate Memory"]
        D --> G["Lowest Speed\nHighest Memory"]
    end
```

Performance metrics when generating 2048 tokens:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|------------------|------------------|
| 1.8B       | BF16         | 54.09            | 4.23GB           |
| 1.8B       | Int8         | 55.56            | 3.48GB           |
| 1.8B       | Int4         | 71.07            | 2.91GB           |
| 7B         | BF16         | 40.93            | 16.99GB          |
| 7B         | Int8         | 37.47            | 11.20GB          |
| 7B         | Int4         | 50.09            | 8.21GB           |
| 14B        | BF16         | 32.22            | 30.15GB          |
| 14B        | Int8         | 29.28            | 18.81GB          |
| 14B        | Int4         | 38.72            | 13.01GB          |
| 72B        | BF16         | 8.48             | 144.69GB (2xA100)|
| 72B        | Int8         | 9.05             | 81.27GB (2xA100) |
| 72B        | Int4         | 11.32            | 48.86GB          |

> **Note**: These benchmarks were run on A100-SXM4-80G GPUs with PyTorch 2.0.1, CUDA 11.8, and Flash-Attention 2. The inference speed is the average over encoded and generated tokens.

Sources: [README.md:524-618]()

## Quantizing Fine-tuned Models

After fine-tuning a model using full parameter or LoRA techniques, you can quantize it to reduce inference memory requirements. This section describes how to quantize your fine-tuned models.

### Prerequisites

Before quantizing, ensure you have:
1. A fine-tuned model (full-parameter or merged LoRA model)
2. The `auto-gptq` and `optimum` packages installed

```bash
pip install auto-gptq optimum
```

### Quantization Process

1. **Prepare calibration data**: You can reuse your fine-tuning data or other data following the same format.

2. **Run the quantization script**:

```bash
python run_gptq.py \
    --model_name_or_path $YOUR_LORA_MODEL_PATH \
    --data_path $DATA \
    --out_path $OUTPUT_PATH \
    --bits 4 # 4 for Int4; 8 for Int8
```

3. **Post-processing**:
   - Copy all `*.py`, `*.cu`, `*.cpp` files and `generation_config.json` to the output path
   - Copy the `config.json` from the corresponding official quantized model
   - Rename `gptq.safetensors` to `model.safetensors`

4. **Testing the quantized model**:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("/path/to/your/model", trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained(
    "/path/to/your/model",
    device_map="auto",
    trust_remote_code=True
).eval()

response, history = model.chat(tokenizer, "Hi", history=None)
```

Sources: [README.md:732-786]()

## Implementation Details

### GPTQ Implementation

GPTQ quantization in Qwen uses the AutoGPTQ library to quantize model weights. The implementation depends on specific files that handle the quantization logic.

```mermaid
flowchart TD
    A["AutoModelForCausalLM"] --> B["GPTQConfig"]
    B --> C["Quantize Weights"]
    C --> D["Store Quantization Parameters"]
    D --> E["Quantized Model"]
    
    subgraph "AutoGPTQ Integration"
        B
        C
        D
    end
```

### KV Cache Quantization Implementation

KV cache quantization transforms the attention KV cache from floating-point format to Int8 format:

1. **Quantization**: `qv, scale, zero_point = quantize_cache_v(v)`
2. **Storage**: Layer past structure changes from `(key, value)` to `((q_key, key_scale, key_zero_point), (q_value, value_scale, value_zero_point))`
3. **Dequantization**: `v = dequantize_cache_torch(qv, scale, zero_point)`

> **Note**: Due to Hugging Face's internal mechanisms, support files for KV cache quantization (`cache_autogptq_cuda_256.cpp` and `cache_autogptq_cuda_kernel_256.cu`) may be missing after model saving. These files should be manually copied from the Hugging Face Hub to the corresponding folder.

Sources: [README.md:462-521]()

## Best Practices and Considerations

### When to Use Which Quantization Method

- **Int4 Quantization**: Best for maximum memory savings and speed, with minimal performance impact
- **Int8 Quantization**: Good balance between performance and memory/speed gains
- **KV Cache Quantization**: Most beneficial for long context generation or high batch sizes

### Compatibility Notes

- **GPTQ Quantization**: Compatible with most inference scenarios
- **KV Cache Quantization**: Not compatible with flash attention
- **Combined Approach**: For maximum efficiency, you can use both GPTQ and KV cache quantization together (except with flash attention)

### Technical Limitations

1. Int4 models lose approximately 0.5-1.5% accuracy on benchmark tasks
2. The current speed of quantized models loaded via `AutoModelForCausalLM.from_pretrained` may be approximately 20% slower than reported in benchmarks (issue reported to Hugging Face)
3. Special attention is needed when saving and loading models with quantization to ensure all necessary files are included

Sources: [README.md:414-462](), [README.md:462-521]()

---

# Page: Tool Usage & ReAct Prompting

# Tool Usage & ReAct Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/function_call_examples.py](examples/function_call_examples.py)
- [examples/react_demo.py](examples/react_demo.py)
- [examples/react_prompt.md](examples/react_prompt.md)
- [openai_api.py](openai_api.py)

</details>



This document explains how to use Qwen models with external tools through ReAct prompting and function calling. These techniques allow Qwen to perform complex tasks by using external tools like search engines, image generators, and other APIs. 

For information about long context understanding, see [Long Context Understanding](#5.3). For details about model quantization, refer to [Quantization](#5.1).

## 1. Overview of Tool Usage in Qwen

Qwen supports two main approaches for tool usage:

1. **ReAct Prompting**: A technique where the model is prompted to "think" through a problem step by step, deciding when to use tools and interpreting their results.
2. **Function Calling**: A more structured approach where the model is explicitly instructed to call predefined functions with appropriate parameters.

Both approaches enable Qwen models to extend their capabilities beyond text generation by integrating with external tools and APIs.

### Tool Usage Workflow

```mermaid
flowchart LR
    U["User Query"] --> M["Qwen Model"]
    M --> D{"Determine if tools needed?"}
    D -->|No| R["Generate Text Response"]
    D -->|Yes| T["Select Appropriate Tool"]
    T --> P["Generate Tool Parameters"]
    P --> E["External Tool Execution"]
    E --> I["Interpret Tool Results"]
    I --> S["Synthesize Final Response"]
    S --> U2["User"]
```

Sources: [examples/react_prompt.md:1-55](), [examples/react_demo.py:11-29](), [openai_api.py:166-186]()

## 2. ReAct Prompting

ReAct (Reasoning and Acting) is a prompting technique that guides the model through a reasoning process, combining "thinking" with "acting" through tool usage. The model follows a specific format for tool use:

1. **Thought**: The model considers what actions to take
2. **Action**: The model selects a tool to use
3. **Action Input**: The model provides the input parameters for the tool
4. **Observation**: The external system provides the tool's output
5. **Final Answer**: The model provides a final response incorporating tool outputs

### ReAct Prompting Structure

```mermaid
sequenceDiagram
    participant U as "User"
    participant Q as "Qwen Model"
    participant T as "External Tool"
    
    Note over U,T: "ReAct Flow with model.chat()"
    
    U->>Q: Initial Query
    Q->>Q: Parse Query + Tool Descriptions
    
    rect rgba(0, 0, 0, 0.05)
        Note over Q: Thought Step
        Q->>Q: Decide if tools needed
        Q->>Q: Select appropriate tool
    end
    
    rect rgba(0, 0, 0, 0.05)
        Note over Q: Action & Action Input Steps
        Q->>+T: Call Tool with Parameters
    end
    
    rect rgba(0, 0, 0, 0.05)
        Note over T: Observation Step
        T-->>-Q: Return Tool Results
    end
    
    rect rgba(0, 0, 0, 0.05)
        Note over Q: Final Answer Step
        Q->>Q: Formulate response using tool results
    end
    
    Q->>U: Return Final Response
```

Sources: [examples/react_prompt.md:53-76](), [examples/react_demo.py:33-56]()

### ReAct Implementation in Qwen

Qwen models implement ReAct using a specific prompt template that instructs the model to follow the ReAct format:

```
Answer the following questions as best you can. You have access to the following tools:

{tools_text}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tools_name_text}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can be repeated zero or more times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {query}
```

Each tool is described using this template:

```
{name_for_model}: Call this tool to interact with the {name_for_human} API. 
What is the {name_for_human} API useful for? {description_for_model} 
Parameters: {parameters}
```

Sources: [examples/react_prompt.md:53-76](), [examples/react_demo.py:33-56](), [openai_api.py:166-186]()

### Using ReAct in Code

To implement ReAct with Qwen, you need to:

1. Define your tools with detailed descriptions
2. Construct the ReAct prompt
3. Set up a stopping mechanism at "Observation:" to get the model's tool selection
4. Parse the model's output to extract the tool name and parameters
5. Call the external tool
6. Feed the tool's result back to the model to complete the process

The key implementation involves using `stop_words_ids` to make the model stop generation at the right point:

```python
# Example of setting up stop words for ReAct
react_stop_words = [
    tokenizer.encode('Observation:'),  # [37763, 367, 25]
    tokenizer.encode('Observation:\n'),  # [37763, 367, 510]
]
response, history = model.chat(
    tokenizer, query, history,
    stop_words_ids=react_stop_words  # Interface for adding stop words
)
```

Sources: [examples/react_prompt.md:192-226](), [examples/react_demo.py:164-179]()

### Parsing ReAct Output

To extract the tool name and parameters from the model's output, you can use pattern matching:

```python
def parse_latest_plugin_call(text):
    plugin_name, plugin_args = '', ''
    i = text.rfind('\nAction:')
    j = text.rfind('\nAction Input:')
    k = text.rfind('\nObservation:')
    if 0 <= i < j:  # If the text has `Action` and `Action input`
        if k < j:  # but does not contain `Observation`
            # then it is likely that `Observation` is omitted by the LLM
            text = text.rstrip() + '\nObservation:'  # Add it back
        k = text.rfind('\nObservation:')
        plugin_name = text[i + len('\nAction:') : j].strip()
        plugin_args = text[j + len('\nAction Input:') : k].strip()
        text = text[:k]
    return plugin_name, plugin_args, text
```

Sources: [examples/react_demo.py:164-179](), [examples/react_prompt.md:230-246]()

## 3. Function Calling

Function calling is a more structured approach to tool use that closely resembles the OpenAI function calling API. It allows you to define functions that the model can identify and call with appropriate parameters.

### Function Calling Architecture

```mermaid
flowchart TD
    U["User Query"] --> M["Qwen OpenAI API"]
    M --> P["parse_messages()"]
    P --> RL["Reformats as ReAct"]
    RL --> ML["model.chat()"]
    ML --> PR["parse_response()"]
    PR --> FC["function_call JSON"]
    FC --> CL["Client Application"]
    CL --> EX["Execute Function"]
    EX --> RS["Result"]
    RS --> M2["Qwen OpenAI API"]
    M2 --> NF["Next model.chat() call"]
    NF --> FR["Final Response"]
```

Sources: [openai_api.py:191-307](), [openai_api.py:385-457](), [examples/function_call_examples.py:58-169]()

### Function Definition Format

Functions are defined using a JSON-like structure:

```python
functions = [
    {
        'name_for_human': 'Google Search',  # Human-readable name
        'name_for_model': 'google_search',  # Name for the model to use
        'description_for_model': 'Google Search is a search engine for accessing internet information.',
        'parameters': [{
            'name': 'search_query',
            'description': 'Search keywords or phrase',
            'required': True,
            'schema': {
                'type': 'string'
            },
        }],
    }
]
```

The OpenAI API compatible version uses slightly different naming:

```python
functions = [{
    'name': 'get_current_weather',
    'description': 'Get the current weather in a given location.',
    'parameters': {
        'type': 'object',
        'properties': {
            'location': {
                'type': 'string',
                'description': 'The city and state, e.g. San Francisco, CA',
            },
            'unit': {
                'type': 'string',
                'enum': ['celsius', 'fahrenheit']
            },
        },
        'required': ['location'],
    },
}]
```

Sources: [examples/function_call_examples.py:58-94](), [examples/function_call_examples.py:172-190](), [openai_api.py:191-232]()

### Function Calling with OpenAI API

Qwen provides an OpenAI-compatible API interface for function calling, making it easy to port existing applications:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant A as "OpenAI API (openai_api.py)"
    participant M as "Qwen Model"
    participant T as "External Tool"
    
    C->>A: POST /v1/chat/completions<br>with functions
    A->>A: parse_messages()
    A->>M: model.chat() with<br>ReAct format
    M-->>A: Model Output
    A->>A: parse_response()
    
    alt Function Call Needed
        A-->>C: Response with function_call
        C->>T: Execute Function
        T-->>C: Function Result
        C->>A: Continue with function result
        A->>M: model.chat() with function result
        M-->>A: Final Response
        A-->>C: Final Response
    else No Function Needed
        A-->>C: Direct Response
    end
```

Sources: [openai_api.py:385-457](), [openai_api.py:191-307]()

## 4. Implementation Details

### ReAct vs. Function Calling Comparison

| Feature | ReAct Prompting | Function Calling |
|---------|----------------|-----------------|
| Format | Thought/Action/Action Input/Observation | Structured JSON function definition |
| Implementation | Prompt engineering | API parameter specification |
| Integration | More flexible, works with any tool | More structured, easier to validate |
| Multiple turns | Requires manual handling | Supported by the API interface |
| Code implementation | `model.chat()` with stop words | OpenAI-compatible API endpoint |
| Output parsing | Text parsing required | JSON structure provided |

Sources: [examples/react_prompt.md:1-15](), [examples/function_call_examples.py:1-20](), [openai_api.py:385-457]()

### Common Tool Types and Use Cases

1. **Search engines** - For retrieving real-time information, facts, and general knowledge
2. **Image generators** - For creating images based on text descriptions
3. **Calculation tools** - For performing complex mathematical operations
4. **Code execution tools** - For running and debugging code
5. **API connectors** - For accessing external services and databases

Sources: [examples/react_prompt.md:14-49](), [examples/function_call_examples.py:58-94](), [examples/function_call_examples.py:172-190]()

### Internal Conversion in OpenAI API

When using the OpenAI-compatible API, Qwen internally converts function calling to ReAct format:

```mermaid
flowchart LR
    OA["OpenAI API Request"] --> PM["parse_messages()"]
    PM --> RT["ReAct Template"]
    RT --> MC["model.chat()"]
    MC --> PR["parse_response()"]
    PR --> FR["Function Call Response"]
```

The conversion happens in the `parse_messages()` function which:
1. Processes the messages array
2. Extracts system prompts
3. Formats tool descriptions
4. Converts the conversation to ReAct format
5. Returns a structured query for the model

Sources: [openai_api.py:191-307](), [openai_api.py:309-342]()

## 5. Best Practices and Optimization

### Parameter Tuning

For optimal tool usage performance, consider adjusting these parameters:

```python
# Lower top_p for more deterministic tool use
model.generation_config.top_p = 0.5

# Or use greedy decoding for maximum precision
model.generation_config.do_sample = False  # greedy decoding
```

Sources: [examples/react_prompt.md:211-226]()

### Handling Multiple Tool Calls

For complex tasks requiring multiple tool calls, implement a loop:

```python
def llm_with_plugin(prompt, history, list_of_plugin_info):
    # Initial setup
    planning_prompt = build_input_text(history, list_of_plugin_info)
    
    text = ''
    while True:
        # Get model response
        output = text_completion(planning_prompt + text, 
                                 stop_words=['Observation:', 'Observation:\n'])
        
        # Parse response
        action, action_input, output = parse_latest_plugin_call(output)
        
        if action:  # Need to call plugin
            # Call the plugin and get result
            observation = call_plugin(action, action_input)
            output += f'\nObservation: {observation}\nThought:'
            text += output
        else:  # Finished, no more tool calls needed
            text += output
            break
            
    return text, history + [{'user': prompt, 'bot': text}]
```

Sources: [examples/react_demo.py:72-95]()

### Integration with LangChain

Qwen can be integrated with LangChain for more complex agent workflows:

```python
from langchain.agents import AgentType, initialize_agent, load_tools
from langchain.chat_models import ChatOpenAI

llm = ChatOpenAI(
    model_name='Qwen',
    openai_api_base='http://localhost:8000/v1',
    openai_api_key='EMPTY',
    streaming=False,
)
tools = load_tools(['arxiv'])
agent_chain = initialize_agent(
    tools,
    llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)
agent_chain.run('查一下论文 1605.08386 的信息')
```

Sources: [examples/function_call_examples.py:220-239]()

## 6. Example Usage

### Basic ReAct Example

```
User: 现在给我画个五彩斑斓的黑。

Thought: 我应该使用通义万相API来生成一张五彩斑斓的黑的图片。
Action: image_gen
Action Input: {"query": "五彩斑斓的黑"}
Observation: {"status_code": 200, "request_id": "3d894da2-0e26-9b7c-bd90-102e5250ae03", "code": null, "message": "", "output": {"task_id": "2befaa09-a8b3-4740-ada9-4d00c2758b05", "task_status": "SUCCEEDED", "results": [{"url": "https://dashscope-result-sh.oss-cn-shanghai.aliyuncs.com/1e5e2015/20230801/1509/6b26bb83-469e-4c70-bff4-a9edd1e584f3-1.png"}], "task_metrics": {"TOTAL": 1, "SUCCEEDED": 1, "FAILED": 0}}, "usage": {"image_count": 1}}

Thought: 我已经成功使用通义万相API生成了一张五彩斑斓的黑的图片。
Final Answer: 我已经成功使用通义万相API生成了一张五彩斑斓的黑的图片https://dashscope-result-sh.oss-cn-shanghai.aliyuncs.com/1e5e2015/20230801/1509/6b26bb83-469e-4c70-bff4-a9edd1e584f3-1.png。
```

Sources: [examples/react_prompt.md:126-187]()

### Function Call Example

```
User: 波士顿天气如何？

---

# Page: Long Context Understanding

# Long Context Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_FR.md](README_FR.md)

</details>



## Purpose and Overview

This document explains the techniques used in Qwen models to extend context length beyond training limits and improve performance on long sequences. Qwen models employ several technical approaches to understand and process lengthy inputs effectively. For information about other advanced capabilities like tool usage, see [Tool Usage & ReAct Prompting](#5.2).

The long context capabilities enable Qwen models to:

- Process documents and conversations that significantly exceed the original training context length
- Maintain performance when handling very long inputs without degradation
- Retrieve and reason about information located at any position within the extended context window

Sources: [README.md:1243-1349](), [README_CN.md:1291-1352]()

## Context Length Capabilities

Different Qwen models support various maximum context lengths, some of which were expanded beyond their original training lengths:

| Model | Original Length | Extended Length |
|-------|----------------|----------------|
| Qwen-1.8B | 2K | 32K |
| Qwen-7B | 2K | 32K |
| Qwen-14B | 2K | 8K |
| Qwen-72B | N/A | 32K |

Sources: [README.md:37-44](), [README_CN.md:39-46]()

## Technical Approaches

Qwen implements several techniques to extend context length beyond what was used during training. These approaches work together to enable stable performance even with very long sequences.

```mermaid
flowchart TD
    subgraph "Long Context Understanding"
        direction LR
        A["Input Sequence<br>Up to 32K tokens"]
        A --> B["Position Embeddings<br>Enhancement"]
        A --> C["Attention<br>Mechanisms"]
        
        B --> D["NTK-aware<br>Interpolation"]
        C --> E["Window<br>Attention"]
        C --> F["LogN Attention<br>Scaling"]
        
        D --> G["Extended Context<br>Processing"]
        E --> G
        F --> G
        G --> H["Output"]
    end
```

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

### NTK-aware Interpolation

NTK (Neural Tangent Kernel) aware interpolation is a technique used to extend the positional encoding beyond the original training length. This approach allows the model to handle sequences much longer than what it was trained on by intelligently extrapolating positional information.

```mermaid
flowchart LR
    subgraph "NTK-aware Interpolation"
        direction TB
        A["Original Position<br>Embeddings<br>(Trained on 2K-8K)"] --> B["Mathematical<br>Interpolation"]
        B --> C["Extended Position<br>Embeddings<br>(Up to 32K)"]
        
        D["RoPE Parameters"] --> B
        E["Dynamic NTK<br>Scaling Factor"] --> B
    end
```

For Qwen-72B specifically, a different approach is used with a larger rotation base in RoPE (Rotary Position Embedding) to adapt to longer contexts natively.

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

### Window Attention

Window Attention limits the attention scope to a sliding window of tokens rather than attending to all tokens, which reduces computational complexity while preserving the ability to capture local dependencies.

```mermaid
flowchart TD
    subgraph "Window Attention Mechanism"
        direction LR
        A["Long Input<br>Sequence"] --> B["Segmentation<br>into Windows"]
        B --> C["Local Attention<br>within Windows"]
        C --> D["Processed<br>Sequence"]
        
        E["Window Size<br>Parameter"] --> B
    end
```

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

### LogN Attention Scaling

LogN Attention Scaling adjusts the attention weights based on the logarithm of the sequence length, which helps prevent attention scores from becoming too small when dealing with very long sequences.

```mermaid
flowchart LR
    subgraph "LogN Attention Scaling"
        direction TB
        A["Raw Attention<br>Scores"] --> B["Scale by<br>log(sequence_length)"]
        B --> C["Adjusted<br>Attention Scores"]
        
        D["Sequence<br>Length"] --> E["Logarithmic<br>Function"]
        E --> B
    end
```

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

## Performance Analysis

The effectiveness of Qwen's long context understanding capabilities has been evaluated through multiple experiments and benchmarks.

### Perplexity Evaluation

The table below shows perplexity values (lower is better) for Qwen models on different sequence lengths using the arXiv dataset. The results demonstrate how the technical approaches (dynamic_ntk, logn, window_attn) significantly improve performance on long sequences.

| Model | 1024 | 2048 | 4096 | 8192 | 16384 | 32768 |
|-------|:----:|:----:|:----:|:----:|:----:|:----:|
| Qwen-7B (original) | 4.23 | 3.78 | 39.35 | 469.81 | 2645.09 | - |
| + dynamic_ntk | 4.23 | 3.78 | 3.59 | 3.66 | 5.71 | - |
| Qwen-1.8B | 5.00 | 4.48 | 4.13 | 3.89 | 17.42 | 433.85 |
| + dynamic_ntk + logn + window_attn | 5.00 | 4.48 | 4.14 | 3.93 | 3.82 | 3.83 |
| Qwen-7B | 4.23 | 3.81 | 3.52 | 3.31 | 7.27 | 181.49 |
| + dynamic_ntk | 4.23 | 3.81 | 3.52 | 3.31 | 3.23 | 3.33 |
| + dynamic_ntk + logn + window_attn | 4.23 | 3.81 | 3.52 | 3.33 | 3.22 | 3.17 |
| Qwen-14B | - | 3.46 | 22.79 | 334.65 | 3168.35 | - |
| + dynamic_ntk + logn + window_attn | - | 3.46 | 3.29 | 3.18 | 3.42 | - |
| Qwen-72B | - | - | - | 2.83 | 2.73 | 2.72 |

This data clearly shows how models without these techniques (original versions) experience dramatic perplexity increases at longer sequences, while models with the techniques maintain consistent performance even at very long context lengths.

Sources: [README.md:1297-1335](), [README_CN.md:1297-1336]()

### L-Eval Benchmark Results

Qwen-72B-Chat was evaluated on the L-Eval benchmark, which tests long text understanding capabilities through objective questions:

| Model | Input Length | Average | Coursera | GSM | QuALITY | TOEFL | CodeU | SFiction |
|:------|:------------:|:-------:|:--------:|:---:|:-------:|:-----:|:-----:|:--------:|
| ChatGPT-3.5-16k | 16K | 60.73 | **63.51** | **84.00** | 61.38 | 78.43 | **12.22** | 64.84 |
| **Qwen-72B-Chat** | 32K | **62.30** | 58.13 | 76.00 | **77.22** | **86.24** | 6.66 | **69.53** |

This shows Qwen-72B-Chat outperforming ChatGPT-3.5-16k in overall performance and on several subtasks, demonstrating its strong long-text capabilities.

Sources: [README.md:1338-1343](), [README_CN.md:1339-1344]()

### Needle in a Haystack Experiment

The "needle in a haystack" experiment tests whether models can retrieve specific information located at different positions within a very long context. Qwen-72B-Chat was shown to accurately retrieve information placed at various positions within 32K token sequences, confirming its effective long context processing abilities.

```mermaid
graph TD
    subgraph "Needle in a Haystack Test"
        A["Long Document<br>(up to 32K tokens)"] --> B["Insert Test Information<br>at Various Positions"]
        B --> C["Ask Model to Retrieve<br>Specific Information"]
        C --> D["Evaluate Retrieval<br>Accuracy by Position"]
        D --> E["Visualization of<br>Accuracy vs. Position"]
    end
```

Sources: [README.md:1345-1349](), [README_CN.md:1346-1350]()

## Implementation and Usage

Long context understanding is automatically enabled in all released Qwen models. The feature requires no special activation but has important considerations for optimal use.

### Memory Requirements

Processing long contexts requires more GPU memory. The relationship between context length and memory usage is approximately linear:

| Model | 2K tokens | 8K tokens | 16K tokens | 32K tokens |
|-------|-----------|-----------|------------|------------|
| Qwen-1.8B | ~4GB | ~8GB | ~12GB | ~20GB |
| Qwen-7B | ~16GB | ~20GB | ~28GB | ~44GB |
| Qwen-14B | ~30GB | ~38GB | ~54GB | N/A |
| Qwen-72B | ~145GB | ~160GB | ~190GB | ~250GB |

### Practical Considerations

When using Qwen models with long contexts, consider the following:

1. **Chunking**: For extremely long documents that exceed the model's context window, implement chunking strategies that preserve context across chunks.

2. **Important Information Placement**: Place the most critical information near the beginning or end of the context when possible, as these positions typically receive more attention.

3. **Clear Instructions**: Be explicit in prompts about where in the context the model should look for information.

4. **Performance Trade-offs**: Longer contexts require more processing time. Consider whether the full context is necessary for your task.

Sources: [README.md:37-44](), [README_CN.md:39-46]()

## Technical Integration with Qwen Architecture

```mermaid
flowchart TD
    subgraph "Qwen Model Architecture"
        direction LR
        A["Input Tokenization"] --> B["Embedding Layer"]
        B --> C["Transformer Blocks"]
        C --> D["Output Layer"]
        
        subgraph "Long Context Enhancement"
            E["NTK-aware<br>Interpolation"]
            F["Window<br>Attention"]
            G["LogN<br>Scaling"]
        end
        
        E --> B
        F --> C
        G --> C
    end
```

The long context understanding features integrate with the core Qwen architecture at different points:

1. **NTK-aware Interpolation** affects the position embeddings at the embedding layer
2. **Window Attention** modifies the self-attention mechanism within transformer blocks
3. **LogN Scaling** adjusts attention scores within transformer blocks

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

## Comparison with Other Approaches

```mermaid
flowchart LR
    subgraph "Long Context Approaches Comparison"
        direction TB
        A["Traditional<br>Position Embedding"] --> B["Limited to<br>Training Length"]
        
        C["Qwen Long Context<br>Approach"] --> D["NTK-aware<br>Interpolation"]
        C --> E["Window<br>Attention"]
        C --> F["LogN<br>Scaling"]
        
        G["Alternative<br>Approaches"] --> H["Sliding Window<br>Methods"]
        G --> I["Hierarchical<br>Encoding"]
        G --> J["External Memory<br>Mechanisms"]
    end
```

Qwen's approach to long context understanding differs from other common methods:

1. **Sliding Window Only**: Some models use only sliding window attention without position embedding adaptations, limiting their global understanding.

2. **Hierarchical Methods**: Some models use hierarchical structures that process the text at multiple levels of granularity, which can be more complex but sometimes more computationally efficient.

3. **External Memory**: Other approaches use external memory mechanisms to store information from earlier parts of the context, requiring different architectural choices.

Qwen's combination of NTK-aware interpolation, window attention, and LogN scaling provides a balance of computational efficiency and performance on long context tasks.

Sources: [README.md:1293-1296](), [README_CN.md:1293-1296]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a comprehensive guide to the various deployment options for the Qwen model family. We cover methods ranging from simple local integration to scalable server deployment and containerization solutions. For fine-tuning options, see [Fine-tuning Guide](#4) and for inference-specific information, see [Inference Guide](#3).

## Deployment Options Overview

Qwen models can be deployed in various ways depending on your requirements for performance, scalability, and ease of use.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        direction TB
        A["Direct Integration"] --> A1["Python Application"]
        A --> A2["Hugging Face Pipeline"]
        
        B["Server Deployment"] --> B1["vLLM"]
        B --> B2["FastChat Server"]
        B --> B3["OpenAI-compatible API"]
        B1 --> B2
        
        C["Docker Containers"] --> C1["Web UI Container"]
        C --> C2["API Server Container"]
        C --> C3["CLI Demo Container"]
        
        D["CPU Deployment"] --> D1["qwen.cpp"]
        D --> D2["OpenVINO"]
        D --> D3["PyTorch CPU"]
        
        E["Cloud API"] --> E1["DashScope API"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:882-1007](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:882-1007](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Performance Comparison

The following table shows the inference performance across different deployment methods:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|------------------|------------------|
| 1.8B       | BF16         | 54.09            | 4.23GB           |
|            | Int8         | 55.56            | 3.48GB           |
|            | Int4         | 71.07            | 2.91GB           |
| 7B         | BF16         | 40.93            | 16.99GB          |
|            | Int8         | 37.47            | 11.20GB          |
|            | Int4         | 50.09            | 8.21GB           |
| 14B        | BF16         | 32.22            | 30.15GB          |
|            | Int8         | 29.28            | 18.81GB          |
|            | Int4         | 38.72            | 13.01GB          |
| 72B        | BF16         | 8.48             | 144.69GB (2xA100)|
|            | Int8         | 9.05             | 81.27GB (2xA100) |
|            | Int4         | 11.32            | 48.86GB          |
| 72B + vLLM | BF16         | 17.60            | 2xA100           |

The measurements were taken on A100-SXM4-80G GPUs with PyTorch 2.0.1, CUDA 11.8, and Flash-Attention 2 (72B + vLLM uses PyTorch 2.1.0).

Sources: [README.md:529-615](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:524-609](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Direct Integration

### Using Hugging Face Transformers

The simplest way to deploy Qwen models is through direct integration with Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()

response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
```

Precision can be controlled with parameters:
- BF16: `bf16=True` (recommended for A100, H100, RTX3060, RTX3070)
- FP16: `fp16=True` (recommended for V100, P100, T4)
- CPU: `device_map="cpu"`

Sources: [README.md:145-186](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:149-185](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Using ModelScope

ModelScope provides an alternative way to load and use Qwen models:

```python
from modelscope import AutoModelForCausalLM, AutoTokenizer
from modelscope import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("qwen/Qwen-7B-Chat", device_map="auto", trust_remote_code=True, fp16=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)

response, history = model.chat(tokenizer, "Hello", history=None)
```

Sources: [README.md:248-266](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:249-264](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Batch Inference

For higher throughput, you can use batch inference which can provide up to 40% speedup with flash attention enabled:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers import GenerationConfig
from qwen_generation_utils import make_context, decode_tokens

tokenizer = AutoTokenizer.from_pretrained(
    './',
    pad_token='<|extra_0|>',
    eos_token='<|endoftext|>',
    padding_side='left',
    trust_remote_code=True
)
model = AutoModelForCausalLM.from_pretrained(
    './',
    pad_token_id=tokenizer.pad_token_id,
    device_map="auto",
    trust_remote_code=True
).eval()
model.generation_config = GenerationConfig.from_pretrained('./', pad_token_id=tokenizer.pad_token_id)

# Process multiple queries in batch
all_raw_text = ["Query 1", "Query 2", "Query 3"]
# ... Batch processing code ...
```

Sources: [README.md:267-336](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:267-331](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Server Deployment

Server deployment options provide better performance and scalability for production environments.

```mermaid
flowchart LR
    subgraph "Server Deployment Architecture"
        direction LR
        
        Client1["Client 1"] --> API["API Gateway"]
        Client2["Client 2"] --> API
        Client3["Client 3"] --> API
        
        API --> FastChat["FastChat"]
        API --> DirectAPI["OpenAI API Server"]
        
        FastChat --> Controller["FastChat Controller"]
        Controller --> Worker1["vLLM Worker 1"]
        Controller --> Worker2["vLLM Worker 2"]
        
        DirectAPI --> ModelRunner["Model Loader"]
        
        ModelRunner --> Model["Qwen Model"]
        Worker1 --> ModelInstance1["Qwen Model Instance 1"]
        Worker2 --> ModelInstance2["Qwen Model Instance 2"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:882-953](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:882-950](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### vLLM Acceleration

vLLM provides significant performance improvements for inference by optimizing memory usage and employing tensor parallelism for multi-GPU deployments.

#### Installation

For CUDA 12.1 and PyTorch 2.1:
```bash
pip install vllm
```

For other environments, refer to the [vLLM installation documentation](https://docs.vllm.ai/en/latest/getting_started/installation.html).

#### Transformer-like Wrapper

```python
from vllm_wrapper import vLLMWrapper

model = vLLMWrapper('Qwen/Qwen-7B-Chat', tensor_parallel_size=1)
# For Int4 models:
# model = vLLMWrapper('Qwen/Qwen-7B-Chat-Int4', tensor_parallel_size=1, dtype="float16")

response, history = model.chat(query="Hello", history=None)
```

Sources: [README.md:889-919](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:889-910](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### FastChat Integration

FastChat provides a web interface and OpenAI-compatible API server for Qwen models.

#### Setup

```bash
pip install "fschat[model_worker,webui]"
```

#### Deployment

1. Start the controller:
```bash
python -m fastchat.serve.controller
```

2. Start the model worker:
```bash
# Single GPU
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --dtype bfloat16

# Multi-GPU with tensor parallelism
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

3. Start the interface:
```bash
# Web UI
python -m fastchat.serve.gradio_web_server

# OpenAI API
python -m fastchat.serve.openai_api_server --host localhost --port 8000
```

Sources: [README.md:920-954](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:912-951](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### OpenAI-compatible API

For a simpler API deployment without FastChat, you can use the provided OpenAI-compatible API server:

```bash
pip install fastapi uvicorn "openai<1.0" pydantic sse_starlette
python openai_api.py
```

Client usage:
```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

# Streaming response
for chunk in openai.ChatCompletion.create(
    model="Qwen",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)

# Non-streaming response
response = openai.ChatCompletion.create(
    model="Qwen",
    messages=[{"role": "user", "content": "Hello"}],
    stream=False,
    stop=[] # Optional custom stop words
)
print(response.choices[0].message.content)
```

The API also supports function calling (when `stream=False`).

Sources: [README.md:994-1048](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:992-1042](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Containerized Deployment

Docker containers provide an easy way to deploy Qwen with pre-configured environments.

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        direction TB
        DockerHub["DockerHub: qwenllm/qwen"] --> Images
        
        subgraph "Images"
            direction LR
            cu117["qwenllm/qwen:cu117<br>(CUDA 11.7)"]
            cu114["qwenllm/qwen:cu114<br>(CUDA 11.4)"]
            cu121["qwenllm/qwen:cu121<br>(CUDA 12.1)"]
            latest["qwenllm/qwen:latest<br>(same as cu117)"]
        end
        
        Images --> Scripts
        
        subgraph "Scripts"
            direction TB
            webDemo["docker_web_demo.sh<br>(Web UI)"]
            cliDemo["docker_cli_demo.sh<br>(CLI Demo)"]
            apiServer["docker_openai_api.sh<br>(OpenAI API)"]
        end
        
        Scripts --> Containers
        
        subgraph "Containers"
            direction TB
            webContainer["Web UI Container"]
            cliContainer["CLI Demo Container"]
            apiContainer["API Server Container"]
        end
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:1050-1117](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1045-1113](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Setup Requirements

1. Install the Nvidia driver compatible with your selected image:
   - `qwenllm/qwen:cu117` (recommended): `>= 515.48.07`
   - `qwenllm/qwen:cu114` (w/o flash-attention): `>= 470.82.01`
   - `qwenllm/qwen:cu121`: `>= 530.30.02`

2. Install and configure Docker and NVIDIA Container Toolkit:
   ```bash
   # Configure Docker
   sudo systemctl start docker
   # Test Docker installation
   sudo docker run hello-world
   
   # Configure NVIDIA Container Toolkit
   sudo nvidia-ctk runtime configure --runtime=docker
   sudo systemctl restart docker
   # Test NVIDIA Container Toolkit
   sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi
   ```

3. Download model checkpoints and code (see [Model Download](#DownloadModel))

Sources: [README.md:1055-1076](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1051-1072](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Deployment Commands

Set up configuration:
```bash
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat  # Path to downloaded model
```

Deploy using provided scripts:

```bash
# OpenAI API
bash docker/docker_openai_api.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Web UI
bash docker/docker_web_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# CLI Demo
bash docker/docker_cli_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH}
```

Manage the container:
- Check logs: `docker logs qwen`
- Stop and remove container: `docker rm -f qwen`

Sources: [README.md:1080-1117](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1076-1113](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## CPU and Edge Deployment

### qwen.cpp

For CPU deployment, the recommended approach is to use [qwen.cpp](https://github.com/QwenLM/qwen.cpp), a pure C++ implementation of Qwen and tiktoken designed for CPU inference.

Sources: [README.md:338-350](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:333-342](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Direct PyTorch CPU Inference

While not recommended for performance reasons, you can run the model directly on CPU:

```python
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-7B-Chat", 
                                             device_map="cpu", 
                                             trust_remote_code=True).eval()
```

Sources: [README.md:338-350](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:333-342](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### OpenVINO for x86 Platforms

For deployment on Intel Core™/Xeon® processors or with Arc™ GPU, [OpenVINO™ Toolkit](https://docs.openvino.ai/2023.3/gen_ai_guide.html) is recommended:

```bash
# Install OpenVINO
pip install openvino

# Use example notebook
# See: https://github.com/openvinotoolkit/openvino_notebooks/tree/main/notebooks/254-llm-chatbot
```

Sources: [README.md:356-358](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:352-353](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Model Quantization

Quantization reduces memory requirements and can improve inference speed.

```mermaid
flowchart LR
    subgraph "Quantization Options"
        direction TB
        
        BF16["Full Precision (BF16/FP16)"] --> GPTQ["GPTQ Quantization"]
        GPTQ --> Int8["Int8 Quantization"]
        GPTQ --> Int4["Int4 Quantization"]
        
        BF16 --> KV["KV Cache Quantization"]
        
        Int8 -.-> KV
        Int4 -.-> KV
        
        BF16 --> |"Fine-tuning"| FineTuned["Fine-tuned Model"]
        FineTuned --> |"run_gptq.py"| QuantizedFT["Quantized Fine-tuned Model"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:414-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:413-458](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### GPTQ Quantization

GPTQ quantization provides Int4/Int8 models with minimal performance degradation:

1. Install requirements:
```bash
pip install auto-gptq optimum
```

2. Load quantized models:
```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Note: The pre-compiled `auto-gptq` packages depend on specific torch and CUDA versions. Recommended versions:
- torch==2.1 auto-gptq>=0.5.1 transformers>=4.35.0 optimum>=1.14.0 peft>=0.6.1
- torch>=2.0,<2.1 auto-gptq<0.5.0 transformers<4.35.0 optimum<1.14.0 peft>=0.5.0,<0.6.0

Sources: [README.md:414-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:413-458](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### KV Cache Quantization

KV cache quantization compresses the attention key and value states to increase the number of stored sequences, improving batch processing efficiency:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
     device_map="auto",
     trust_remote_code=True,
     use_cache_quantization=True,
     use_cache_kernel=True,
     use_flash_attn=False
)
```

**Important**: KV cache quantization and flash attention cannot be used simultaneously. If both are enabled, `use_flash_attn` will be automatically disabled.

Memory usage comparison with KV cache quantization:

| Batch Size | Without KV Cache | With KV Cache |
|------------|------------------|---------------|
| 1          | 16.3GB           | 15.5GB        |
| 4          | 24.1GB           | 17.2GB        |
| 16         | 31.7GB           | 22.3GB        |
| 32         | 48.7GB           | 30.2GB        |
| 64         | OOM              | 48.2GB        |
| 100        | OOM              | 72.4GB        |

Sources: [README.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Quantizing Fine-tuned Models

To quantize a fine-tuned model:

1. Install requirements:
```bash
pip install auto-gptq optimum
```

2. Prepare calibration data (can reuse fine-tuning data).

3. Run the quantization script:
```bash
python run_gptq.py \
    --model_name_or_path $YOUR_LORA_MODEL_PATH \
    --data_path $DATA \
    --out_path $OUTPUT_PATH \
    --bits 4 # 4 for int4; 8 for int8
```

4. Copy necessary files:
   - Copy all `*.py`, `*.cu`, `*.cpp` files and `generation_config.json` to the output path
   - Copy the official quantized model's `config.json` to your output path
   - Rename `gptq.safetensors` to `model.safetensors`

Sources: [README.md:732-769](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:732-764](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Multi-GPU Deployment

For large models or high-throughput applications, multi-GPU deployment is recommended.

### Using Default Transformers Pipeline Parallelism

The default method with Transformers is simple but not optimal for performance:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-72B-Chat",
    device_map="auto",  # Automatically distributes across available GPUs
    trust_remote_code=True
).eval()
```

Sources: [README.md:345-354](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:345-349](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Using vLLM Tensor Parallelism

For better performance in multi-GPU setups, vLLM with tensor parallelism is recommended:

```bash
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

Sources: [README.md:932-934](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:932-934](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Cloud Deployment with DashScope

DashScope is Alibaba Cloud's API service for large language models, providing hosted Qwen model access.

### Setup

1. Create a DashScope account and obtain an API key from [DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)

2. Set your API key as an environment variable:
```bash
export DASHSCOPE_API_KEY="YOUR_DASHSCOPE_API_KEY"
```

3. Install the SDK:
```bash
pip install dashscope
```

### Usage

```python
import random
from http import HTTPStatus
from dashscope import Generation

def call_with_messages():
    messages = [{'role': 'system', 'content': 'You are a helpful assistant.'},
                {'role': 'user', 'content': 'How to make tomato and egg?'}]
    gen = Generation()
    response = gen.call(
        Generation.Models.qwen_turbo,
        messages=messages,
        seed=random.randint(1, 10000),
        result_format='message',
    )
    return response

if __name__ == '__main__':
    response = call_with_messages()
    if response.status_code == HTTPStatus.OK:
        print(response)
    else:
        print('Request id: %s, Status code: %s, error code: %s, error message: %s' % (
            response.request_id, response.status_code,
            response.code, response.message
        ))
```

Sources: [README.md:360-407](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:355-407](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Requirements

### Hardware Requirements

- **CPU-only**: 32GB+ RAM recommended
- **Single GPU**: CUDA 11.4+ and 8GB+ VRAM (model size dependent)
  - 1.8B: 3-5GB VRAM
  - 7B: 8-17GB VRAM
  - 14B: 13-31GB VRAM
  - 72B: 49-145GB VRAM (might require multiple GPUs)

### Software Requirements

- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- Transformers 4.32+
- CUDA 11.4+ (for GPU users)

Optional but recommended:
- flash-attention (for higher efficiency and lower memory usage)

Sources: [README.md:107-136](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:111-140](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Deployment Decision Guide

This flowchart helps you choose the appropriate deployment method based on your requirements:

```mermaid
flowchart TD
    Start["Deployment Decision"] --> Q1{"Access to GPU?"}
    
    Q1 -->|"No"| CPU["CPU Deployment"]
    CPU --> CPUOpt1["qwen.cpp<br>(Recommended)"]
    CPU --> CPUOpt2["OpenVINO<br>(Intel/Arc hardware)"]
    CPU --> CPUOpt3["DashScope API<br>(Cloud service)"]
    
    Q1 -->|"Yes"| Q2{"Memory constraints?"}
    
    Q2 -->|"Severe"| MemLow["Low Memory Options"]
    MemLow --> QInt4["Use Int4 quantized model"]
    MemLow --> KVCache["Enable KV Cache quantization"]
    MemLow --> vLLMOpt["Use vLLM (better memory efficiency)"]
    
    Q2 -->|"Moderate/None"| Q3{"Deployment scale?"}
    
    Q3 -->|"Production/Server"| Prod["Server Deployment"]
    Prod --> vLLMFast["vLLM + FastChat"]
    Prod --> DockerAPI["Docker + OpenAI API"]
    
    Q3 -->|"Development/Testing"| Dev["Development Deployment"]
    Dev --> Direct["Direct Python integration"]
    Dev --> WebDemo["Web Demo"]
    Dev --> CLIDemo["CLI Demo"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:107-136, 360-407, 414-462, 889-954](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:111-140, 355-407, 413-458, 889-951](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ES.md](README_ES.md)
- [docker/Dockerfile-cu121](docker/Dockerfile-cu121)

</details>



This document covers how to deploy Qwen models using Docker containers. Docker provides an isolated, consistent environment with pre-installed dependencies, simplifying the deployment process for inference demos, API services, and fine-tuning tasks. For information about deploying with vLLM and FastChat, see [vLLM and FastChat Integration](#6.2).

## Docker Images and Components

Qwen provides several pre-built Docker images optimized for different CUDA versions:

| Image | CUDA Version | Required Driver | Notes |
|-------|--------------|-----------------|-------|
| `qwenllm/qwen:cu117` | 11.7 | >= 515.48.07 | Recommended |
| `qwenllm/qwen:cu114` | 11.4 | >= 470.82.01 | Without flash-attention |
| `qwenllm/qwen:cu121` | 12.1 | >= 530.30.02 | |
| `qwenllm/qwen:latest` | 11.7 | >= 515.48.07 | Same as `cu117` |

Each image includes:
- Python environment with dependencies
- PyTorch optimized for the specific CUDA version
- Transformers library
- Support for Web UI, CLI demos, and API deployment
- Fine-tuning libraries (DeepSpeed, PEFT)
- Flash-Attention (in supported images)

Sources: [README.md:1050-1063](), [docker/Dockerfile-cu121:1-123]()

## Docker Deployment Architecture

The following diagram illustrates the relationship between host system components, the Docker container, and mounted volumes:

```mermaid
flowchart TD
    A["Host System"] --> B["NVIDIA GPU Driver"]
    B --> C["NVIDIA Container Toolkit"]
    C --> D["Docker Engine"]
    D --> E["Qwen Docker Container"]
    E --> F["/data/shared/Qwen/ Working Directory"]
    F --> G["Model Checkpoint (Mounted Volume)"]
    F --> H["User Data (Mounted Volume)"]
    F --> I["Output Directory (Mounted Volume)"]
    E --> J["Python Environment"]
    J --> K["PyTorch + CUDA"]
    J --> L["Transformers"]
    J --> M["Flash-Attention"]
    J --> N["DeepSpeed + PEFT"]
    J --> O["Web UI / API Dependencies"]
```

The Docker container's primary components include:
- `/data/shared/Qwen/`: Main working directory containing model code and scripts
- Pre-installed dependencies (PyTorch, Transformers, etc.)
- Mount points for model checkpoints, data, and outputs

Sources: [docker/Dockerfile-cu121:28-121]()

## Preparation

Before using Docker for Qwen deployment:

1. Install the correct NVIDIA driver version based on the Docker image you plan to use
2. Install Docker and NVIDIA Container Toolkit:
   ```bash
   # Configure Docker
   sudo systemctl start docker
   sudo docker run hello-world  # Test Docker installation
   
   # Configure NVIDIA Container Toolkit
   sudo nvidia-ctk runtime configure --runtime=docker
   sudo systemctl restart docker
   sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi  # Test toolkit
   ```
3. Download the Qwen model checkpoints and code

Sources: [README.md:1065-1076]()

## Deployment Process

The following diagram illustrates the typical Qwen Docker deployment workflow:

```mermaid
flowchart TD
    A["Install Requirements (Docker, NVIDIA drivers)"] --> B["Pull Docker Image (qwenllm/qwen:cu117)"]
    B --> C["Download Model Checkpoints (e.g., Qwen-7B-Chat)"]
    C --> D["Choose Deployment Method"]
    D --> E["Web UI Demo (docker_web_demo.sh)"]
    D --> F["CLI Demo (docker_cli_demo.sh)"]
    D --> G["OpenAI API (docker_openai_api.sh)"]
    D --> H["Fine-tuning (docker run with mounts)"]
```

Sources: [README.md:1080-1018]()

## Deployment Methods

### Web UI Deployment

To deploy a Web UI demo:

```bash
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat

bash docker/docker_web_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}
```

Access the web interface at `http://localhost:${PORT}`.

### CLI Demo Deployment

To run a CLI demo:

```bash
IMAGE_NAME=qwenllm/qwen:cu117
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat

bash docker/docker_cli_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH}
```

### OpenAI API Deployment

To deploy an OpenAI-compatible API:

```bash
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat

bash docker/docker_openai_api.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}
```

This will start an API server that can be accessed using OpenAI client libraries.

Sources: [README.md:1080-1113]()

### Interaction Flow

The following diagram shows the sequence of interactions when using a deployed Qwen model:

```mermaid
sequenceDiagram
    participant "User"
    participant "Docker Container"
    participant "Qwen Model"
    
    User->>Docker Container: Run container with model checkpoint
    Docker Container->>Qwen Model: Load model into memory
    Note over Docker Container,Qwen Model: Initialization complete
    
    User->>Docker Container: Send input (via Web UI/CLI/API)
    Docker Container->>Qwen Model: Process input
    Qwen Model->>Docker Container: Generate response
    Docker Container->>User: Return response
    
    Note over User,Qwen Model: Interaction continues
    
    User->>Docker Container: Stop container when done
```

Sources: [README.md:1080-1118]()

## Fine-tuning with Docker

Docker can also be used for fine-tuning Qwen models. The pre-built images include all necessary dependencies for various fine-tuning methods.

### LoRA Fine-tuning Example

```bash
IMAGE_NAME=qwenllm/qwen:cu117
CHECKPOINT_PATH=/path/to/Qwen-7B
DATA_PATH=/path/to/data/root
OUTPUT_PATH=/path/to/output/checkpoint

# Use all host GPUs
DEVICE=all

mkdir -p ${OUTPUT_PATH}

# Single-GPU LoRA fine-tuning
docker run --gpus ${DEVICE} --rm --name qwen \
    --mount type=bind,source=${CHECKPOINT_PATH},target=/data/shared/Qwen/Qwen-7B \
    --mount type=bind,source=${DATA_PATH},target=/data/shared/Qwen/data \
    --mount type=bind,source=${OUTPUT_PATH},target=/data/shared/Qwen/output_qwen \
    --shm-size=2gb \
    -it ${IMAGE_NAME} \
    bash finetune/finetune_lora_single_gpu.sh -m /data/shared/Qwen/Qwen-7B/ -d /data/shared/Qwen/data/example.json
```

### Q-LoRA Fine-tuning

For Q-LoRA fine-tuning, modify the command inside `docker run`:

```bash
bash finetune/finetune_qlora_single_gpu.sh -m /data/shared/Qwen/Qwen-7B-Chat-Int4/ -d /data/shared/Qwen/data/example.json
```

Sources: [README.md:1120-1147](), [docker/Dockerfile-cu121:63-80]()

## Container Management

When a Docker container is successfully launched, you'll see output similar to:

```
Successfully started web demo. Open 'http://localhost:8901' to try!
Run `docker logs qwen` to check demo status.
Run `docker rm -f qwen` to stop and remove the demo.
```

Useful Docker commands:
- Check container logs: `docker logs qwen`
- Stop and remove a container: `docker rm -f qwen`
- List running containers: `docker ps`

Sources: [README.md:1108-1113]()

## Troubleshooting

Common issues and solutions:

1. **GPU not detected**: 
   - Verify NVIDIA drivers and Container Toolkit installation
   - Check driver version compatibility with the Docker image

2. **Out of memory errors**: 
   - Use a smaller model or enable quantization (Int4/Int8)
   - Reduce batch size for fine-tuning

3. **Permission issues**: 
   - Check file permissions on mounted directories
   - Ensure the user has write access to the output directory

4. **Slow performance**:
   - Ensure the container has proper GPU access
   - Check if Flash-Attention is enabled
   - Monitor GPU utilization with `nvidia-smi`

Sources: [README.md:1065-1076](), [README.md:1108-1113]()

---

# Page: vLLM and FastChat Integration

# vLLM and FastChat Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_FR.md](README_FR.md)

</details>



## Purpose and Scope

This document explains how to deploy Qwen models using vLLM for efficient serving and FastChat for providing user interfaces. vLLM enables high-performance LLM inference with optimizations like PagedAttention, while FastChat provides web UI and OpenAI-compatible API interfaces. Together, they offer a complete solution for deploying Qwen models with improved throughput, reduced latency, and convenient access methods.

For information about other deployment options such as Docker, see [Docker Deployment](#6.1).

Sources: [README.md:884-955]()

## Overview of vLLM and FastChat Integration

```mermaid
flowchart TB
    subgraph "Deployment Architecture"
        subgraph "vLLM Layer"
            vLLM["vLLM Engine"]
            TensorParallel["Tensor Parallelism"]
            PagedAttention["Paged Attention"]
            KVCache["KV Cache Management"]
        end
        
        subgraph "FastChat Layer"
            Controller["FastChat Controller"]
            ModelWorker["FastChat vLLM Worker"]
            WebUI["Gradio Web UI"]
            OpenAIAPI["OpenAI-compatible API"]
        end
        
        subgraph "Model Layer"
            QwenModel["Qwen Model"]
        end
    end
    
    User["User"] --> WebUI
    Application["External Application"] --> OpenAIAPI
    
    QwenModel --> vLLM
    vLLM --> ModelWorker
    ModelWorker --> Controller
    Controller --> WebUI
    Controller --> OpenAIAPI
    
    TensorParallel --> vLLM
    PagedAttention --> vLLM
    KVCache --> vLLM
```

Sources: [README.md:889-955]()

## vLLM Installation and Setup

vLLM is a library for efficient LLM inference and serving. It implements optimizations like PagedAttention for better memory management and performance.

### Installation

Installing vLLM depends on your CUDA and PyTorch versions:

```bash
# For CUDA 12.1 and PyTorch 2.1 (recommended)
pip install vllm
```

For other configurations, refer to the official vLLM installation guide.

### Performance Comparison

vLLM significantly improves inference speed, as shown by internal benchmarks:

| Model Configuration | Speed (Tokens/s) | GPU Memory Usage |
|---------------------|------------------|------------------|
| Qwen-72B BF16      | 8.48             | 144.69GB (2xA100)|
| Qwen-72B + vLLM    | 17.60            | 2xA100           |

This represents a speedup of more than 2x for the 72B model.

Sources: [README.md:889-893](), [README.md:601-615]()

## vLLM Integration Methods

There are two main approaches to integrate vLLM with Qwen models: using a Transformer-like wrapper for direct integration, or using FastChat for a full-featured deployment with web UI and API interfaces.

### Transformer-like Wrapper

This method provides a familiar interface similar to the standard Qwen model API, making it easy to integrate into existing code.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "vLLMWrapper"
    participant vLLM as "vLLM Engine"
    participant Model as "Qwen Model"
    
    User->>Wrapper: model.chat(query, history)
    Wrapper->>vLLM: process_input(query, history)
    vLLM->>Model: generate(input_ids)
    Model-->>vLLM: output_ids
    vLLM-->>Wrapper: processed_outputs
    Wrapper-->>User: response, updated_history
```

#### Usage Example

```python
from vllm_wrapper import vLLMWrapper

model = vLLMWrapper('Qwen/Qwen-7B-Chat', tensor_parallel_size=1)
# For Int4 models
# model = vLLMWrapper('Qwen/Qwen-7B-Chat-Int4', tensor_parallel_size=1, dtype="float16")

response, history = model.chat(query="Hello", history=None)
```

The wrapper implements the same interface as the standard Qwen model, allowing direct replacement in existing code.

Sources: [README.md:902-919]()

## FastChat Integration

FastChat provides a comprehensive solution for deploying LLMs with user interfaces. The integration with vLLM enables efficient serving with web UI and API access.

### Architecture

```mermaid
flowchart TB
    subgraph "FastChat Components"
        Controller["Controller\n(manages workers)"]
        Worker["vLLM Worker\n(loads model)"]
        UI["Gradio Web UI"]
        API["OpenAI API"]
    end
    
    subgraph "User Interfaces"
        WebBrowser["Web Browser"]
        APIClient["API Client"]
    end
    
    Worker -->|"registers with"| Controller
    UI -->|"requests from"| Controller
    API -->|"requests from"| Controller
    Controller -->|"routes to"| Worker
    WebBrowser -->|"accesses"| UI
    APIClient -->|"calls"| API
    
    QwenModel["Qwen Model"] -->|"loaded by"| Worker
    vLLM["vLLM Engine"] -->|"optimizes"| Worker
```

### Setup Process

Setting up the FastChat integration involves three main components:

1. **Controller**: Manages model workers and routes requests
2. **Model Worker**: Loads the model using vLLM and handles generation
3. **User Interface**: Either web UI or API server

#### Step 1: Install FastChat

```bash
pip install "fschat[model_worker,webui]"
```

#### Step 2: Launch the Controller

```bash
python -m fastchat.serve.controller
```

#### Step 3: Launch the Model Worker

For single GPU:
```bash
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --dtype bfloat16
# For Int4 models:
# python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --dtype float16
```

For multi-GPU tensor parallelism:
```bash
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

#### Step 4: Launch User Interface

Web UI:
```bash
python -m fastchat.serve.gradio_web_server
```

OpenAI API:
```bash
python -m fastchat.serve.openai_api_server --host localhost --port 8000
```

Sources: [README.md:922-955]()

## Multi-GPU Inference with Tensor Parallelism

vLLM supports tensor parallelism, which distributes model computation across multiple GPUs to:

1. Enable inference for models too large for a single GPU
2. Improve throughput for large models
3. Reduce latency in generation

### Configuration

The key parameter for enabling tensor parallelism is `--tensor-parallel-size`, which specifies the number of GPUs to use:

```bash
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

This is particularly important for larger models like Qwen-72B, which requires multiple GPUs even with quantization.

Sources: [README.md:939-941]()

## Using the OpenAI-compatible API

Once you have set up the FastChat API server, you can use it with standard OpenAI client libraries:

```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

# Stream response
for chunk in openai.ChatCompletion.create(
    model="Qwen",
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)

# Non-streaming response
response = openai.ChatCompletion.create(
    model="Qwen",
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=False
)
print(response.choices[0].message.content)
```

Sources: [README.md:953-955](), [README.md:1007-1039]()

## Comparison with Alternative Deployment Methods

vLLM with FastChat is one of several deployment options for Qwen models, each with different tradeoffs:

| Deployment Method | Pros | Cons | Best For |
|-------------------|------|------|----------|
| vLLM + FastChat | • High throughput<br>• Multi-GPU support<br>• Web UI and API | • More complex setup<br>• Requires specific CUDA/PyTorch versions | Production deployments, high-throughput scenarios |
| Direct Inference | • Simple setup<br>• Works with any PyTorch version | • Limited optimization<br>• Lower throughput | Development, simple use cases |
| Docker | • Pre-configured environment<br>• Consistent across systems | • Container overhead<br>• Less flexibility | Isolated environments, reproducibility |
| qwen.cpp | • CPU inference<br>• No GPU required | • Slower inference<br>• Limited to specific models | CPU-only environments, edge devices |

Sources: [README.md:339-356](), [README.md:960-1039]()

## Troubleshooting

### Common Issues

1. **CUDA/PyTorch version mismatch**: vLLM requires specific CUDA and PyTorch versions.
   - Solution: Follow exact installation instructions or use Docker.

2. **Out of memory errors**: Model too large for available GPU(s).
   - Solution: Use quantized models (Int4/Int8) or increase `tensor-parallel-size`.

3. **'module not found' errors**: Missing dependencies.
   - Solution: Ensure all required packages are installed:
     ```bash
     pip install vllm "fschat[model_worker,webui]"
     ```

4. **Performance issues**: Slow generation or high latency.
   - Solution: Check GPU utilization, adjust batch size, enable tensor parallelism.

Sources: [README.md:889-897](), [README.md:922-955]()

## Conclusion

vLLM with FastChat provides an efficient and user-friendly way to deploy Qwen models for inference. The integration enables high-throughput model serving with convenient web UI and API interfaces, making it suitable for production deployments.

Key benefits include:
- Improved inference speed and memory efficiency with vLLM
- Support for multi-GPU inference with tensor parallelism
- User-friendly interfaces through FastChat
- OpenAI-compatible API for easy integration with existing applications

For most production use cases requiring high throughput and flexible interfaces, vLLM with FastChat is the recommended deployment option for Qwen models.

Sources: [README.md:889-955]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/performance.png](assets/performance.png)
- [eval/EVALUATION.md](eval/EVALUATION.md)
- [eval/evaluate_plugin.py](eval/evaluate_plugin.py)
- [tech_memo.md](tech_memo.md)

</details>



This document provides an overview of the evaluation methods, benchmarks, and scripts used to assess the performance of Qwen models. It covers the evaluation categories, specific benchmarks used, how to reproduce evaluation results, and a summary of benchmark performance metrics.

For information about benchmark results across different model sizes, see [Benchmark Results](#7.1).

## 1. Evaluation Categories and Benchmarks

Qwen models are evaluated across multiple capability categories to provide a comprehensive assessment of their performance. These categories target different aspects of language model capabilities ranging from world knowledge to tool usage.

```mermaid
flowchart TD
    Evaluation["Evaluation Categories"] --> WK["World Knowledge"]
    Evaluation --> Coding["Coding Ability"]
    Evaluation --> Math["Mathematical Reasoning"]
    Evaluation --> NLP["Natural Language Processing"]
    Evaluation --> LCU["Long Context Understanding"]
    Evaluation --> Tool["Tool Usage"]
    
    WK --> CEVAL["C-Eval\n(Chinese Knowledge)"]
    WK --> MMLU["MMLU\n(English Knowledge)"]
    WK --> CMMLU["CMMLU\n(Chinese Knowledge)"]
    
    Coding --> HE["HumanEval\n(Python Code Generation)"]
    
    Math --> GSM8K["GSM8K\n(Grade School Math)"]
    
    NLP --> WMT["WMT22\n(Translation)"]
    
    LCU --> PPL["Perplexity on arXiv\n(Long Document Modeling)"]
    
    Tool --> RP["ReAct Prompting\n(Tool Selection & Use)"]
    Tool --> HFA["HuggingFace Agent\n(Tool Integration)"]
```

Sources: [tech_memo.md:74-206](), [eval/EVALUATION.md:1-98]()

### 1.1 World Knowledge Benchmarks

World knowledge benchmarks evaluate a model's ability to answer questions across diverse subject areas:

- **C-Eval**: Chinese language evaluation benchmark covering 52 subjects in humanities, social sciences, STEM, and other specialties
- **MMLU (Massive Multitask Language Understanding)**: English benchmark covering 57 subtasks in various academic fields and difficulty levels
- **CMMLU**: Comprehensive Chinese benchmark similar to MMLU but focused on Chinese cultural context

### 1.2 Coding Benchmarks

Coding benchmarks assess a model's ability to generate functional code:

- **HumanEval**: Tests functional correctness of generated Python code by having the model complete function implementations

### 1.3 Mathematical Reasoning Benchmarks

Mathematical reasoning benchmarks test a model's capability to solve mathematical problems:

- **GSM8K (Grade School Math 8K)**: Collection of grade school math word problems requiring multi-step reasoning

### 1.4 Natural Language Processing Benchmarks

NLP benchmarks evaluate core language processing abilities:

- **WMT22**: Translation benchmark for Chinese to English (zh-en) and English to Chinese (en-zh)

### 1.5 Long Context Understanding

Long context understanding benchmarks measure a model's ability to handle extended text:

- **Perplexity on arXiv**: Tests how well models can process and understand academic papers with long contexts

### 1.6 Tool Usage Benchmarks

Tool usage benchmarks assess a model's ability to interact with external tools:

- **ReAct Prompting**: Evaluates model's ability to select and use appropriate tools through reasoning and acting
- **HuggingFace Agent**: Tests model performance as an agent integrated with HuggingFace's tool ecosystem

Sources: [tech_memo.md:74-326]()

## 2. Evaluation Methodology

The evaluation methodology varies by benchmark type and evaluation objective. Here's how different aspects are evaluated:

```mermaid
flowchart TD
    Method["Evaluation Methodologies"] --> ShCmpl["Shot Complexity"]
    Method --> Metrics["Evaluation Metrics"]
    Method --> Setup["Evaluation Setup"]
    
    ShCmpl --> ZS["Zero-shot\n(No examples)"]
    ShCmpl --> FS["Few-shot\n(With examples)"]
    
    Metrics --> Acc["Accuracy\n(Classification Tasks)"]
    Metrics --> BLEU["BLEU Score\n(Translation)"]
    Metrics --> Pass["Pass@1\n(Coding)"]
    Metrics --> PPL["Perplexity\n(Language Modeling)"]
    Metrics --> Rouge["Rouge-L\n(Tool Input Quality)"]
    
    Setup --> PC["Parameter Count Comparison\n(7B vs. others)"]
    Setup --> Base["Base vs. Chat Models"]
    Setup --> SS["Score Segmentation\n(By Domain)"]
```

### 2.1 Shot Complexity

Evaluations are conducted in different shot settings:

- **Zero-shot**: The model receives only the question without examples
- **Few-shot**: The model is provided with a few examples (e.g., 5-shot for C-Eval, 8-shot for GSM8K) before being asked to solve the problem

### 2.2 Evaluation Metrics

Different metrics are used depending on the task:

- **Accuracy**: Percentage of correct answers (used for C-Eval, MMLU, CMMLU, GSM8K)
- **Pass@1**: Percentage of coding solutions that pass all test cases (used for HumanEval)
- **BLEU**: Score for translation quality (used for WMT22)
- **Perplexity (PPL)**: Measures how well a model predicts text (used for long context understanding)
- **Rouge-L**: Measures the quality of generated tool inputs against reference inputs

### 2.3 Tool Usage Evaluation

Tool usage evaluation employs specialized methodologies:

- **Tool Selection Accuracy**: Measures whether the model selects the correct tool
- **Tool Input Quality**: Evaluates the reasonableness of parameters using Rouge-L scores
- **False Positive Error Rate**: Measures when a model incorrectly invokes a tool when it shouldn't

Sources: [tech_memo.md:74-326](), [eval/evaluate_plugin.py:18-115]()

## 3. Evaluation Scripts

The repository provides scripts to reproduce evaluation results across different benchmarks. These scripts handle dataset preparation, model evaluation, and result calculation.

```mermaid
flowchart LR
    Scripts["Evaluation Scripts"] --> CEVAL["evaluate_ceval.py\nevaluate_chat_ceval.py"]
    Scripts --> MMLU["evaluate_mmlu.py\nevaluate_chat_mmlu.py"]
    Scripts --> CMMLU["evaluate_cmmlu.py"]
    Scripts --> HE["evaluate_humaneval.py\nevaluate_chat_humaneval.py"]
    Scripts --> GSM8K["evaluate_gsm8k.py\nevaluate_chat_gsm8k.py"]
    Scripts --> Tool["evaluate_plugin.py"]
    
    CEVAL --> CEVALData["C-Eval Dataset"]
    MMLU --> MMLUData["MMLU Dataset"]
    CMMLU --> CMMLUData["CMMLU Dataset"]
    HE --> HEData["HumanEval Dataset"]
    GSM8K --> GSM8KData["GSM8K Dataset"]
    Tool --> ToolData["Plugin Evaluation Dataset"]
    
    CEVALData --> CEVALRes["C-Eval Results"]
    MMLUData --> MMLURes["MMLU Results"]
    CMMLUData --> CMMLURes["CMMLU Results"]
    HEData --> HERes["HumanEval Results"]
    GSM8KData --> GSM8KRes["GSM8K Results"]
    ToolData --> ToolRes["Tool Usage Results"]
```

### 3.1 Running Evaluation Scripts

The evaluation scripts follow a similar pattern across benchmarks:

1. Download the benchmark dataset
2. Place it in the appropriate data directory
3. Run the evaluation script with the correct parameters
4. Interpret the results

For example, to evaluate on C-Eval:

```bash
wget https://huggingface.co/datasets/ceval/ceval-exam/resolve/main/ceval-exam.zip
mkdir data/ceval
mv ceval-exam.zip data/ceval
cd data/ceval; unzip ceval-exam.zip
cd ../../

# For base model
python evaluate_ceval.py -d data/ceval/

# For chat model
pip install thefuzz
python evaluate_chat_ceval.py -d data/ceval/
```

### 3.2 Tool Usage Evaluation Script

The tool usage evaluation script (`evaluate_plugin.py`) provides more specialized functionality:

- **ReAct Positive Test**: Evaluates if models correctly use tools when needed
- **ReAct Negative Test**: Checks if models avoid invoking tools when not required
- **HuggingFace Agent Test**: Assesses performance as a HuggingFace agent

It evaluates both tool selection accuracy and the quality of inputs provided to tools:

```bash
mkdir data;
cd data;
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_positive.jsonl;
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_negative.jsonl;
cd ..;
pip install json5;
pip install jsonlines;
pip install rouge_score;
python evaluate_plugin.py --eval-react-positive --eval-react-negative --eval-hfagent
```

Sources: [eval/EVALUATION.md:1-98](), [eval/evaluate_plugin.py:1-325]()

## 4. Benchmark Performance

Qwen models demonstrate strong performance across multiple benchmarks. Here is a summary of key performance highlights for the Qwen-7B model:

| Benchmark | Metric | Qwen-7B Score | Notes |
|-----------|--------|---------------|-------|
| C-Eval | Accuracy | 60.8% (validation) | 5-shot setting |
| C-Eval | Accuracy | 59.6% (test) | 5-shot setting |
| MMLU | Accuracy | 56.7% | 5-shot setting |
| HumanEval | Pass@1 | 24.4% | Zero-shot setting |
| GSM8K | Accuracy | 51.6% | 8-shot setting |
| WMT22 (zh-en) | BLEU | 24.3 | 5-shot setting |
| WMT22 (en-zh) | BLEU | 30.6 | 5-shot setting |
| arXiv | Perplexity | 3.58 (4K), 3.49 (8K) | With dynamic_ntk + logn + local_attn |

For Qwen-7B-Chat model:

| Benchmark | Metric | Qwen-7B-Chat Score | Notes |
|-----------|--------|-------------------|-------|
| C-Eval | Accuracy | 54.2% (validation) | Zero-shot setting |
| C-Eval | Accuracy | 54.6% (test) | Zero-shot setting |
| MMLU | Accuracy | 53.9% | Zero-shot setting |
| HumanEval | Pass@1 | 24.4% | Zero-shot setting |
| GSM8K | Accuracy | 41.1% (zero-shot), 43.5% (4-shot) | |
| Tool Selection | Accuracy | 99% | ReAct evaluation |
| Tool Input | Rouge-L | 0.89 | ReAct evaluation |
| False Positive Error | Rate | 9.7% | ReAct evaluation |
| HF Agent | Tool Selection | 90.74% | HuggingFace benchmark |
| HF Agent | Tool Used | 92.59% | HuggingFace benchmark |
| HF Agent | Code | 74.07% | HuggingFace benchmark |

These results demonstrate Qwen-7B's competitive performance against other models of similar size and even larger models in many tasks.

Sources: [tech_memo.md:74-335]()

## 5. Long Context Evaluation

Qwen models support extended context lengths beyond their training context window through training-free long-context inference techniques. These include:

- **NTK-aware interpolation** (dynamic_ntk)
- **LogN attention scaling** (logn)
- **Local window attention** (local_attn)

The impact of these techniques on perplexity across different sequence lengths:

| Model Configuration | 1024 | 2048 | 4096 | 8192 | 16384 |
|---------------------|------|------|------|------|-------|
| Qwen-7B (base) | 4.23 | 3.78 | 39.35 | 469.81 | 2645.09 |
| + dynamic_ntk | 4.23 | 3.78 | 3.59 | 3.66 | 5.71 |
| + dynamic_ntk + logn | 4.23 | 3.78 | 3.58 | 3.56 | 4.62 |
| + dynamic_ntk + logn + local_attn | 4.23 | 3.78 | 3.58 | 3.49 | 4.32 |

These results show that combining all three techniques enables effective processing of sequences up to 16K tokens while maintaining reasonable perplexity.

Sources: [tech_memo.md:184-208]()

## Summary

The evaluation of Qwen models involves comprehensive assessment across multiple capability dimensions using established benchmarks. The evaluation scripts provided in the repository allow for reproducing these results, while the benchmark performance shows Qwen-7B's competitiveness with other models, including larger ones.

For detailed exploration of specific benchmark results or to run evaluations on custom datasets, refer to the scripts in the `eval` directory and follow the instructions in `EVALUATION.md`.

Sources: [tech_memo.md:74-335](), [eval/EVALUATION.md:1-98]()

---

# Page: Benchmark Results

# Benchmark Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/performance.png](assets/performance.png)
- [tech_memo.md](tech_memo.md)

</details>



This document presents comprehensive benchmark results for the Qwen model family across multiple evaluation categories. It provides performance metrics for both the base pretrained models and the chat-aligned models in comparison with other state-of-the-art language models. For information about running your own evaluations, see [Evaluation Scripts](#7.2).

## Overview of Benchmark Categories

Qwen models have been evaluated on a wide range of benchmarks spanning different capabilities:

```mermaid
flowchart TD
    benchmarks["Qwen Benchmark Categories"] --> world["World Knowledge"]
    benchmarks --> coding["Coding Capability"]
    benchmarks --> math["Mathematical Reasoning"]
    benchmarks --> nlp["Natural Language Processing"]
    benchmarks --> longctx["Long-Context Understanding"]
    benchmarks --> tool["Tool Usage & Service"]

    world --> ceval["C-Eval (Chinese)"]
    world --> mmlu["MMLU (English)"]
    
    coding --> humaneval["HumanEval (Pass@1)"]
    
    math --> gsm8k["GSM8K"]
    
    nlp --> wmt["WMT22 Translation"]
    
    longctx --> arxiv["arXiv Perplexity"]
    
    tool --> react["ReAct Benchmarks"]
    tool --> hfagent["HuggingFace Agent"]
```

Sources: [tech_memo.md:76-81](), [tech_memo.md:132-146](), [tech_memo.md:149-165](), [tech_memo.md:167-181](), [tech_memo.md:183-207](), [tech_memo.md:309-334]()

## World Knowledge Benchmarks

### C-Eval Results

C-Eval is a comprehensive Chinese evaluation benchmark covering 52 subjects across humanities, social sciences, STEM, and other specialties.

#### Pretrained Model Performance (5-shot)

| Model | Average | STEM | Social Sciences | Humanities | Others |
|:------|--------:|-----:|----------------:|-----------:|-------:|
| ChatGLM-6B | 38.9 | 33.3 | 48.3 | 41.3 | 38.0 |
| Chinese-Alpaca-Plus-13B | 41.5 | 36.6 | 49.7 | 43.1 | 41.2 |
| Baichuan-7B | 42.8 | 38.2 | 52.0 | 46.2 | 39.3 |
| WestlakeLM-19B | 44.6 | 41.6 | 51.0 | 44.3 | 44.5 |
| AndesLM-13B | 46.0 | 38.1 | 61.0 | 51.0 | 41.9 |
| BatGPT-15B-sirius | 47.0 | 42.7 | 57.5 | 48.6 | 43.6 |
| ChatGLM2-6B | 51.7 | 48.6 | 60.5 | 51.3 | 49.8 |
| InternLM-7B | 52.8 | 48.0 | 67.4 | 55.4 | 45.8 |
| Baichuan-13B | 53.6 | 47.0 | 66.8 | 57.3 | 49.8 |
| Claude-v1.3 | 54.2 | 51.9 | 61.7 | 52.1 | 53.7 |
| ChatGPT | 54.4 | 52.9 | 61.8 | 50.9 | 53.6 |
| **Qwen-7B** | **59.6** | **52.8** | **74.1** | **63.1** | **55.2** |

#### Chat Model Performance (Zero-shot)

| Model | Average | STEM | Social Sciences | Humanities | Others |
|:------|--------:|-----:|----------------:|-----------:|-------:|
| Chinese-Alpaca-Plus-13B | 41.5 | 36.6 | 49.7 | 43.1 | 41.2 |
| Chinese-Alpaca-2-7B | 40.3 | - | - | - | - |
| ChatGLM2-6B-Chat | 50.1 | 46.4 | 60.4 | 50.6 | 46.9 |
| Baichuan-13B-Chat | 51.5 | 43.7 | 64.6 | 56.2 | 49.2 |
| **Qwen-7B-Chat** | **54.6** | **47.8** | **67.6** | **59.3** | **50.6** |

Sources: [tech_memo.md:76-111](), [tech_memo.md:256-266]()

### MMLU Results

MMLU evaluates English comprehension abilities across 57 subtasks in different academic fields.

#### Pretrained Model Performance (5-shot)

| Model | Average | STEM | Social Sciences | Humanities | Others |
|:------|--------:|-----:|----------------:|-----------:|-------:|
| LLaMA-7B | 35.1 | 30.5 | 38.3 | 34.0 | 38.1 |
| Baichuan-7B | 42.3 | 35.6 | 48.9 | 38.4 | 48.1 |
| LLaMA2-7B | 45.3 | 36.4 | 51.2 | 42.9 | 52.2 |
| LLaMA-13B | 46.9 | 35.8 | 53.8 | 45.0 | 53.3 |
| ChatGLM2-6B | 47.9 | 41.2 | 54.4 | 43.7 | 54.5 |
| InternLM-7B | 51.0 | - | - | - | - |
| Baichuan-13B | 51.6 | 41.6 | 60.9 | 47.4 | 58.5 |
| LLaMA2-13B | 54.8 | 44.1 | 62.6 | 52.8 | 61.1 |
| ChatGLM2-12B | 56.2 | 48.2 | 65.1 | 52.6 | 60.9 |
| **Qwen-7B** | **56.7** | **47.6** | **65.9** | **51.5** | **64.7** |

#### Chat Model Performance (Zero-shot)

| Model | Accuracy |
|:------|--------:|
| ChatGLM2-6B-Chat | 45.5 |
| LLaMA2-7B-Chat | 47.0 |
| InternLM-7B-Chat | 50.8 |
| Baichuan-13B-Chat | 52.1 |
| ChatGLM2-12B-Chat | 52.1 |
| **Qwen-7B-Chat** | **53.9** |

Sources: [tech_memo.md:114-128](), [tech_memo.md:270-280]()

## Performance Comparison Across Tasks

```mermaid
graph LR
    subgraph "Model Performance Comparison"
    Qwen7B["Qwen-7B Models"]
    Competitors["Competing Models"]
    end
    
    Qwen7B --> QwenBase["Base: Qwen-7B"]
    Qwen7B --> QwenChat["Chat: Qwen-7B-Chat"]
    
    QwenBase --> CevalBase["C-Eval: 59.6%"]
    QwenBase --> MmluBase["MMLU: 56.7%"]
    QwenBase --> HEvalBase["HumanEval: 24.4%"]
    QwenBase --> GSMBase["GSM8K: 51.6%"]
    QwenBase --> WMTBase["WMT22 Avg: 27.5"]
    
    QwenChat --> CevalChat["C-Eval: 54.6%"]
    QwenChat --> MmluChat["MMLU: 53.9%"]
    QwenChat --> HEvalChat["HumanEval: 24.4%"]
    QwenChat --> GSMChat["GSM8K: 43.5% (4-shot)"]
    QwenChat --> ToolBench["Tool Selection: 99%"]
    QwenChat --> HFAgent["HF Agent: 90.7%"]
    
    Competitors --> C1["LLaMA2-7B"]
    Competitors --> C2["Baichuan-7B"]
    Competitors --> C3["ChatGLM2-6B"]
    Competitors --> C4["InternLM-7B"]
    
    C1 --> C1Metric["Metrics below Qwen"]
    C2 --> C2Metric["Metrics below Qwen"]
    C3 --> C3Metric["Metrics below Qwen"]
    C4 --> C4Metric["Metrics below Qwen"]
```

Sources: [tech_memo.md:76-334]()

## Coding Capabilities

### HumanEval Results

The HumanEval benchmark measures code generation capabilities using the Pass@1 metric.

#### Pretrained Model Performance

| Model | Pass@1 |
|:------|-------:|
| Baichuan-7B | 9.2 |
| ChatGLM2-6B | 9.2 |
| InternLM-7B | 10.4 |
| LLaMA-7B | 10.5 |
| LLaMA2-7B | 12.8 |
| Baichuan-13B | 12.8 |
| LLaMA-13B | 15.8 |
| MPT-7B | 18.3 |
| LLaMA2-13B | 18.3 |
| **Qwen-7B** | **24.4** |

#### Chat Model Performance (Zero-shot)

| Model | Pass@1 |
|:------|-------:|
| LLaMA2-7B-Chat | 12.2 |
| InternLM-7B-Chat | 14.0 |
| Baichuan-13B-Chat | 16.5 |
| LLaMA2-13B-Chat | 18.9 |
| **Qwen-7B-Chat** | **24.4** |

Sources: [tech_memo.md:132-146](), [tech_memo.md:283-292]()

## Mathematical Reasoning

### GSM8K Results

GSM8K evaluates mathematical reasoning abilities through grade-school math problems.

#### Pretrained Model Performance (8-shot)

| Model | Accuracy |
|:------|--------:|
| MPT-7B | 6.8 |
| Falcon-7B | 6.8 |
| Baichuan-7B | 9.7 |
| LLaMA-7B | 11.0 |
| LLaMA2-7B | 14.6 |
| LLaMA-13B | 17.8 |
| Baichuan-13B | 26.6 |
| LLaMA2-13B | 28.7 |
| InternLM-7B | 31.2 |
| ChatGLM2-6B | 32.4 |
| ChatGLM2-12B | 40.9 |
| **Qwen-7B** | **51.6** |

#### Chat Model Performance

| Model | Zero-shot Acc. | 4-shot Acc. |
|:------|-------------:|----------:|
| ChatGLM2-6B-Chat | - | 28.0 |
| LLaMA2-7B-Chat | 20.4 | 28.2 |
| LLaMA2-13B-Chat | 29.4 | 36.7 |
| InternLM-7B-Chat | 32.6 | 34.5 |
| Baichuan-13B-Chat | - | 36.3 |
| ChatGLM2-12B-Chat | - | 38.1 |
| **Qwen-7B-Chat** | **41.1** | **43.5** |

Sources: [tech_memo.md:149-165](), [tech_memo.md:295-306]()

## Natural Language Processing

### WMT22 Translation Results

Translation quality measured using BLEU scores on the WMT22 Chinese-English and English-Chinese translation tasks.

| Model | Average | zh-en | en-zh |
|:------|--------:|------:|------:|
| InternLM-7B | 11.8 | 9.0 | 14.5 |
| LLaMA-7B | 12.7 | 16.7 | 8.7 |
| LLaMA-13B | 15.8 | 19.5 | 12.0 |
| LLaMA2-7B | 19.9 | 21.9 | 17.9 |
| Bloom-7B | 20.3 | 19.1 | 21.4 |
| LLaMA2-13B | 23.3 | 22.4 | 24.2 |
| PolyLM-13B | 23.6 | 20.2 | 27.0 |
| Baichuan-7B | 24.6 | 22.6 | 26.6 |
| **Qwen-7B** | **27.5** | **24.3** | **30.6** |

Sources: [tech_memo.md:167-182]()

## Long-Context Understanding

Qwen models support training-free long-context inference through various techniques. The following table shows perplexity results on arXiv texts of varying lengths:

```mermaid
graph TD
    subgraph "Long-Context Techniques"
        direction LR
        base["Base Model"] --> ntk["Dynamic NTK-aware Interpolation"]
        ntk --> logn["LogN Attention Scaling"]
        logn --> localattn["Local Window Attention"]
    end
    
    subgraph "Context Length Effects"
        direction TD
        len1["1024 tokens"] --> len2["2048 tokens"]
        len2 --> len4["4096 tokens"]
        len4 --> len8["8192 tokens"] 
        len8 --> len16["16384 tokens"]
    end
    
    techniques["Effectiveness of Long-Context Methods"] --> perplexity["Lower Perplexity = Better Performance"]
```

| Model | 1024 | 2048 | 4096 | 8192 | 16384 |
|:------|-----:|-----:|-----:|-----:|------:|
| Qwen-7B | 4.23 | 3.78 | 39.35 | 469.81 | 2645.09 |
| + dynamic_ntk | 4.23 | 3.78 | 3.59 | 3.66 | 5.71 |
| + dynamic_ntk + logn | 4.23 | 3.78 | 3.58 | 3.56 | 4.62 |
| + dynamic_ntk + logn + local_attn | 4.23 | 3.78 | 3.58 | 3.49 | 4.32 |

Sources: [tech_memo.md:183-208]()

## Tool Usage and Service Integration

### ReAct Benchmark Results

ReAct is a technique that enables LLMs to use external tools via prompting. The following table shows Qwen's performance on tool usage:

| Model | Tool Selection (Acc.↑) | Tool Input (Rouge-L↑) | False Positive Error↓ |
|:------|----------------------:|----------------------:|----------------------:|
| GPT-4 | 95% | 0.90 | 15.0% |
| GPT-3.5 | 85% | 0.88 | 75.0% |
| **Qwen-7B** | **99%** | 0.89 | **9.7%** |

Sources: [tech_memo.md:309-323]()

### HuggingFace Agent Benchmark

Performance on the HuggingFace Agent benchmark which tests the ability to use tools in a programmatic context:

| Model | Tool Selection↑ | Tool Used↑ | Code↑ |
|:------|---------------:|-----------:|------:|
| GPT-4 | 100.00 | 100.00 | 97.41 |
| GPT-3.5 | 95.37 | 96.30 | 87.04 |
| StarCoder-15.5B | 87.04 | 87.96 | 68.89 |
| **Qwen-7B** | 90.74 | 92.59 | 74.07 |

Sources: [tech_memo.md:326-334]()

## Model Performance Comparison by Size

```mermaid
quadrantChart
    title "Performance vs Model Size"
    x-axis "Performance Index" 0 -> 100
    y-axis "Model Size (B Parameters)" 0 -> 80
    
    quadrant-1 "High Performance, Larger Size"
    quadrant-2 "Lower Performance, Larger Size"
    quadrant-3 "Lower Performance, Smaller Size"
    quadrant-4 "High Performance, Smaller Size"

    "Qwen-7B": [95, 7]
    "Qwen-7B-Chat": [93, 7]
    "LLaMA-7B": [45, 7]
    "LLaMA2-7B": [55, 7]
    "LLaMA2-7B-Chat": [50, 7]
    "Baichuan-7B": [50, 7]
    "InternLM-7B": [60, 7]
    "ChatGLM2-6B": [60, 6]
    "LLaMA-13B": [55, 13]
    "LLaMA2-13B": [65, 13]
    "Baichuan-13B": [60, 13]
    "ChatGLM2-12B": [65, 12]
```

Sources: [tech_memo.md:76-334]()

## Summary

The benchmark results demonstrate that:

1. **Qwen-7B** consistently outperforms other open-source models of similar size (7B parameters) across multiple benchmarks.
2. **Qwen-7B-Chat** maintains strong performance even after alignment, sometimes surpassing larger models like LLaMA2-13B-Chat and Baichuan-13B-Chat.
3. **Particular strengths** include:
   - Mathematical reasoning (51.6% on GSM8K)
   - Chinese knowledge (59.6% on C-Eval)
   - Code generation (24.4% on HumanEval)
   - Tool usage (99% on tool selection)
   - Translation between Chinese and English (27.5 BLEU average)

4. **Long-context understanding** can be effectively extended from 2048 to over 16384 tokens using a combination of NTK-aware interpolation, LogN attention scaling, and local window attention.

These results position Qwen-7B as a strong foundation model for various applications, with capabilities that often match or exceed those of larger models, while requiring fewer computational resources.

Sources: [tech_memo.md:10-340]()

---

# Page: Evaluation Scripts

# Evaluation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/EVALUATION.md](eval/EVALUATION.md)
- [eval/evaluate_ceval.py](eval/evaluate_ceval.py)
- [eval/evaluate_chat_ceval.py](eval/evaluate_chat_ceval.py)
- [eval/evaluate_chat_gsm8k.py](eval/evaluate_chat_gsm8k.py)
- [eval/evaluate_chat_humaneval.py](eval/evaluate_chat_humaneval.py)
- [eval/evaluate_chat_mmlu.py](eval/evaluate_chat_mmlu.py)
- [eval/evaluate_cmmlu.py](eval/evaluate_cmmlu.py)
- [eval/evaluate_mmlu.py](eval/evaluate_mmlu.py)
- [eval/evaluate_plugin.py](eval/evaluate_plugin.py)

</details>



This document provides a comprehensive guide to the evaluation scripts available in the Qwen repository. These scripts are designed to benchmark Qwen language models across various tasks and capabilities, including knowledge testing, reasoning, code generation, and tool usage. For information about benchmark results, see [Benchmark Results](#7.1).

## Overview of Evaluation System

The Qwen repository includes scripts for evaluating both base models (Qwen) and chat models (Qwen-Chat) on standard benchmarks. The evaluation system follows a consistent pattern across different benchmarks while accommodating the unique characteristics of each task.

```mermaid
flowchart TD
    subgraph Preparation["Data Preparation"]
        Download["Download Benchmark Datasets"]
        Extract["Extract/Organize Data"]
        Format["Format for Evaluation"]
    end

    subgraph Evaluation["Evaluation Process"]
        LoadModel["Load Model & Tokenizer"]
        GenerateResponse["Generate Responses"]
        ExtractAnswer["Extract Answers"]
        CalculateMetrics["Calculate Metrics"]
    end

    subgraph Results["Results Processing"]
        SaveResults["Save Results to CSV"]
        AggregateScores["Aggregate Scores by Category"]
        ReportPerformance["Report Performance"]
    end

    Preparation --> Evaluation
    Evaluation --> Results

    class Preparation,Evaluation,Results default;
```

Sources: [eval/EVALUATION.md:1-97](), [eval/evaluate_ceval.py:1-450]()

## Supported Benchmarks

The evaluation scripts support multiple standard benchmarks that test different aspects of language model capabilities:

| Benchmark | Description | Script (Base Model) | Script (Chat Model) |
|-----------|-------------|---------------------|---------------------|
| CEVAL | Chinese evaluation suite covering 52 subjects | `evaluate_ceval.py` | `evaluate_chat_ceval.py` |
| MMLU | Massive Multitask Language Understanding | `evaluate_mmlu.py` | `evaluate_chat_mmlu.py` |
| CMMLU | Chinese MMLU | `evaluate_cmmlu.py` | - |
| HumanEval | Code generation benchmark | - | `evaluate_chat_humaneval.py` |
| GSM8K | Mathematical reasoning benchmark | `evaluate_gsm8k.py` | `evaluate_chat_gsm8k.py` |
| Plugin | Tool usage with ReAct and HF Agent | - | `evaluate_plugin.py` |

Sources: [eval/EVALUATION.md:1-97]()

## Evaluation Architecture and Flow

The evaluation scripts follow a similar architecture, with different approaches for base models vs. chat models:

```mermaid
flowchart LR
    subgraph BaseModels["Base Model Evaluation"]
        B_Format["Format Example"]
        B_FewShot["Generate Few-Shot Prompt"]
        B_GetLogits["Get Token Logits"]
        B_Extract["Extract Answer from Logits"]
    end

    subgraph ChatModels["Chat Model Evaluation"]
        C_Format["Format Example"]
        C_Generate["Generate Chat Response"]
        C_Process["Process Response Text"]
        C_Extract["Extract Answer using Regex/Heuristics"]
    end

    BaseModels --> Metrics["Calculate & Report Metrics"]
    ChatModels --> Metrics

    class BaseModels,ChatModels,Metrics default;
```

Sources: [eval/evaluate_ceval.py:1-450](), [eval/evaluate_chat_ceval.py:1-460]()

## Running Evaluation Scripts

### Data Preparation

Before running evaluation scripts, you need to download and prepare the benchmark datasets:

```bash
# CEVAL
wget https://huggingface.co/datasets/ceval/ceval-exam/resolve/main/ceval-exam.zip
mkdir -p data/ceval
mv ceval-exam.zip data/ceval
cd data/ceval; unzip ceval-exam.zip
cd ../../

# MMLU
wget https://people.eecs.berkeley.edu/~hendrycks/data.tar
mkdir -p data/mmlu
mv data.tar data/mmlu
cd data/mmlu; tar xf data.tar
cd ../../

# CMMLU
wget https://huggingface.co/datasets/haonan-li/cmmlu/resolve/main/cmmlu_v1_0_1.zip
mkdir -p data/cmmlu
mv cmmlu_v1_0_1.zip data/cmmlu
cd data/cmmlu; unzip cmmlu_v1_0_1.zip
cd ../../

# Plugin Evaluation
mkdir -p data
cd data
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_positive.jsonl
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_negative.jsonl
cd ..
```

Sources: [eval/EVALUATION.md:1-97]()

### Common Arguments

Most evaluation scripts share a set of common command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-c, --checkpoint-path` | Path to model checkpoint | `"Qwen/Qwen-7B"` or `"Qwen/Qwen-7B-Chat"` |
| `-d, --eval_data_path` | Path to evaluation data | Required |
| `-s, --seed` | Random seed | 1234 |
| `--debug` | Enable debug output | False |
| `--batch-size` | Batch size for inference | 1 |

Sources: [eval/evaluate_ceval.py:415-447](), [eval/evaluate_mmlu.py:300-328]()

### Example Commands

Here are examples of running evaluation scripts for different benchmarks:

```bash
# Evaluate base model on CEVAL
python evaluate_ceval.py -d data/ceval/

# Evaluate chat model on CEVAL
python evaluate_chat_ceval.py -d data/ceval/

# Evaluate base model on MMLU
python evaluate_mmlu.py -d data/mmlu/data/

# Evaluate chat model on MMLU
python evaluate_chat_mmlu.py -d data/mmlu/data/

# Evaluate base model on CMMLU
python evaluate_cmmlu.py -d data/cmmlu/

# Evaluate chat model on HumanEval
python evaluate_chat_humaneval.py -f HumanEval.jsonl -o HumanEval_res.jsonl

# Evaluate chat model on GSM8K
python evaluate_chat_gsm8k.py

# Evaluate plugin/tool capabilities
python evaluate_plugin.py --eval-react-positive --eval-react-negative --eval-hfagent
```

Sources: [eval/EVALUATION.md:1-97]()

## Benchmark-Specific Workflows

### CEVAL and MMLU Evaluation

For knowledge-based benchmarks like CEVAL and MMLU, evaluation follows this workflow:

```mermaid
flowchart TD
    LoadModel["1. Load Model & Tokenizer"]
    LoadData["2. Load Test/Dev Data"]
    FewShot["3. Generate Few-Shot Prompt"]
    FormatQuestion["4. Format Test Questions"]
    ModelInference["5. Model Inference"]
    ExtractAnswer["6. Extract Predicted Answer"]
    CalculateScore["7. Calculate Per-Subject Score"]
    AggregateResults["8. Aggregate Results by Category"]

    LoadModel --> LoadData
    LoadData --> FewShot
    FewShot --> FormatQuestion
    FormatQuestion --> ModelInference
    ModelInference --> ExtractAnswer
    ExtractAnswer --> CalculateScore
    CalculateScore --> AggregateResults

    class LoadModel,LoadData,FewShot,FormatQuestion,ModelInference,ExtractAnswer,CalculateScore,AggregateResults default;
```

Sources: [eval/evaluate_ceval.py:384-413](), [eval/evaluate_mmlu.py:194-226]()

For base models, the answer is extracted directly from the logits of the model output, comparing the probabilities of tokens corresponding to different choices (A, B, C, D). For chat models, regex patterns and heuristics are used to extract the answer from the generated text.

### HumanEval Code Generation

The HumanEval evaluation has a specialized workflow for code generation:

```mermaid
flowchart TD
    LoadModel["1. Load Model & Tokenizer"]
    LoadHumanEval["2. Load HumanEval Problems"]
    FormatPrompt["3. Format Coding Problem"]
    GenerateCode["4. Generate Code Solution"]
    ExtractCode["5. Extract Function Implementation"]
    SaveResult["6. Save to Output File"]
    EvaluateCorrectness["7. Evaluate Functional Correctness"]

    LoadModel --> LoadHumanEval
    LoadHumanEval --> FormatPrompt
    FormatPrompt --> GenerateCode
    GenerateCode --> ExtractCode
    ExtractCode --> SaveResult
    SaveResult --> EvaluateCorrectness

    class LoadModel,LoadHumanEval,FormatPrompt,GenerateCode,ExtractCode,SaveResult,EvaluateCorrectness default;
```

Sources: [eval/evaluate_chat_humaneval.py:1-129]()

The HumanEval script uses regex patterns to extract the generated code from model outputs, which is then saved to a JSON lines file for evaluation using the official HumanEval evaluator.

### Tool Usage Evaluation

The plugin evaluation script evaluates the model's ability to use tools through ReAct prompting and Hugging Face Agent:

```mermaid
flowchart TD
    subgraph ReActEvaluation["ReAct Evaluation"]
        LoadPositive["Load Positive Examples"]
        LoadNegative["Load Negative Examples"]
        EvalAction["Evaluate Action Selection"]
        EvalInput["Evaluate Action Input"]
        CalcRouge["Calculate ROUGE Score"]
    end

    subgraph HFAgentEvaluation["HF Agent Evaluation"]
        CreateAgent["Create QWenAgent"]
        RunAgent["Run Standard Test Suite"]
        EvaluatePerformance["Evaluate Performance"]
    end

    LoadModel["Load Model & Tokenizer"] --> ReActEvaluation
    LoadModel --> HFAgentEvaluation
    ReActEvaluation --> ReportResults["Report Results"]
    HFAgentEvaluation --> ReportResults

    class LoadModel,ReActEvaluation,HFAgentEvaluation,ReportResults default;
```

Sources: [eval/evaluate_plugin.py:1-325]()

The plugin evaluation assesses both the model's ability to choose the correct tool (action) and provide the proper input parameters, using metrics like action selection accuracy and ROUGE scores for parameter matching.

## Key Implementation Components

### Evaluation Functions

The core of each evaluation script is the `eval_subject` function that processes a single subject or benchmark, typically with this structure:

```python
@torch.no_grad()
def eval_subject(
    model,
    tokenizer,
    subject_name,
    test_df,
    k=5,                    # Number of few-shot examples
    dev_df=None,            # Development set for few-shot examples
    few_shot=False,         # Whether to use few-shot examples
    save_result_dir=None,   # Directory to save results
    batch_size=1,           # Batch size for inference
    **kwargs,
):
    # Format prompts and perform model inference
    # Extract answers and calculate metrics
    # Save results
    return metrics
```

Sources: [eval/evaluate_ceval.py:85-155](), [eval/evaluate_mmlu.py:93-163]()

### Answer Extraction

Base models and chat models use different methods for answer extraction:

- **Base Models**: Extract answers using token logits for multiple-choice questions
  ```python
  # Get logits for answer tokens
  logits, input_info = get_logits(tokenizer, model, full_prompt_list)
  # Calculate softmax over choices
  softval = logits.gather(1, choices_ids.expand(logits.size(0), -1)).softmax(1)
  # Get predicted answer
  pred = {0: "A", 1: "B", 2: "C", 3: "D"}[np.argmax(probs[i])]
  ```

- **Chat Models**: Extract answers using regex and text processing
  ```python
  # Process the generated text
  gen = process_before_extraction(response, prompt, choice_dict)
  # Extract answer using regex patterns
  pred = extract_choice(gen, prompt, choice_list)
  ```

Sources: [eval/evaluate_ceval.py:123-148](), [eval/evaluate_chat_ceval.py:102-110]()

## Result Aggregation and Reporting

After evaluating individual subjects, the results are aggregated by category:

```python
def cal_ceval(res):
    # Initialize counters by category
    acc_sum_dict = dict()
    cnt_dict = dict()
    
    # Aggregate scores by category
    for tt in res.keys():
        name = tt.split("-")[-1]
        class_ = TASK_NAME_MAPPING[name][2]  # Get category (STEM, Humanities, etc.)
        acc_sum_dict[class_] += float(res[tt])
        cnt_dict[class_] += 1
        
    # Report results by category
    for k in ["STEM", "Social Science", "Humanities", "Other"]:
        print("%s acc: %.2f " % (k, acc_sum_dict[k] / cnt_dict[k]))
    
    # Report overall average
    print("AVERAGE acc:%.2f " % (acc_sum / cnt))
```

Sources: [eval/evaluate_ceval.py:157-186](), [eval/evaluate_mmlu.py:166-191]()

## Conclusion

The evaluation scripts provide a comprehensive framework for benchmarking Qwen models across various tasks. By following the instructions in this document, you can reproduce the evaluation results reported for Qwen models and assess the performance of your own fine-tuned models.

For specific benchmarks, refer to the corresponding script and follow the data preparation steps outlined in the EVALUATION.md file. The results from these evaluations can be used to compare different model versions or to track improvements after fine-tuning.

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tokenization_note.md](tokenization_note.md)
- [tokenization_note_zh.md](tokenization_note_zh.md)

</details>



This page explains the tokenization system used in Qwen language models. Tokenization is the process of converting raw text into numerical token IDs that can be processed by the model. Qwen uses a specialized tokenization approach that has important implications for model input/output, fine-tuning, and vocabulary extension.

## Overview

Qwen models use BPE (Byte-Pair Encoding) tokenization applied to UTF-8 bytes using the high-performance `tiktoken` package. This approach differs from some other common tokenizers like SentencePiece, which operates on Unicode codepoints before falling back to bytes.

There are two types of tokens in Qwen's tokenization system:
1. **Regular tokens** - BPE tokens (of type `bytes`) learned from UTF-8 byte sequences
2. **Special tokens** - Control tokens (of type `str`) with specific functions for the model

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained('Qwen/Qwen-7B', trust_remote_code=True)
```

Sources: [tokenization_note.md:1-10]()

## Tokenization Process

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        rawText["Raw Text Input"]
    end
    
    subgraph "Tokenization Process"
        preprocess["Pre-tokenization"]
        byteSplit["UTF-8 Byte Splitting"]
        bpeMerge["BPE Merges"]
        specialCheck["Special Token Detection"]
        idMapping["Token → ID Mapping"]
    end
    
    subgraph "Code Entity Space"
        tokenIds["Token IDs"]
        specialTokens["Special Tokens Dict\ntokenizer.special_tokens"]
        regularVocab["Regular Vocab Dict\ntokenizer.get_vocab()"]
    end
    
    rawText --> preprocess
    preprocess --> byteSplit
    byteSplit --> bpeMerge
    bpeMerge --> specialCheck
    specialCheck --> idMapping
    
    specialTokens -.-> specialCheck
    regularVocab -.-> idMapping
    
    idMapping --> tokenIds
```

Sources: [tokenization_note.md:3-10](), [tokenization_note.md:12-16](), [tokenization_note.md:44-51]()

## Regular Tokens

Regular tokens are BPE tokens learned from byte sequences of texts encoded using UTF-8. This approach has several important characteristics:

1. It can tokenize any text (no unknown tokens)
2. It may use single bytes when tokenizing uncommon text
3. UTF-8 decoding errors can occur with incomplete generation

The following example demonstrates how UTF-8 bytes are tokenized and decoded:

```python
>>> tokenizer.decode([51461])
' �'

>>> tokenizer.convert_ids_to_tokens([51461])
[b' \xe6\xa0']

>>> b' \xe6\xa0'.decode("utf-8", errors='replace')
' �'

>>> tokenizer.decode([51461, 117])
' 根'

>>> tokenizer.convert_ids_to_tokens([51461, 117])
[b' \xe6\xa0', b'\xb9']

>>> b' \xe6\xa0\xb9'.decode("utf-8", errors='replace')
' 根'
```

You can modify error handling behavior by passing `errors="ignore"` to the `decode` function or to `from_pretrained`:

```python
# For a single decode operation
tokenizer.decode([51461], errors="ignore")

# For all future decoding operations
tokenizer = AutoTokenizer.from_pretrained('Qwen/Qwen-7B', trust_remote_code=True, errors="ignore")
```

The mapping from regular tokens to their IDs can be retrieved using `tokenizer.get_vocab()`.

Sources: [tokenization_note.md:12-41]()

## Special Tokens

Special tokens signal specific functions to the model, such as reaching the end of a document. They are meant to be handled differently from regular text content. The surface forms (like `<|endoftext|>`) are just references and not intended to appear in raw input text.

Current special tokens with defined meanings:
- `<|endoftext|>` - Used in Qwen-7B
- `<|endoftext|>`, `<|im_start|>`, and `<|im_end|>` - Used in Qwen-7B-Chat

Additional special tokens for custom use range from `<|extra_0|>` to `<|extra_204|>`.

The mapping from special token surface forms to their IDs can be retrieved through `tokenizer.special_tokens`.

### Special Token Configuration

Traditional concepts like `bos`, `eos`, `unk`, `pad`, `mask`, and `sep` are not applicable to Qwen's pretrained models. However, for compatibility with libraries that require these tokens, you can set them to known special tokens:

```python
tokenizer = AutoTokenizer.from_pretrained(
    'Qwen/Qwen-7B', 
    trust_remote_code=True, 
    pad_token='<|endoftext|>'
)
```

> **Warning**: Setting tokens like `bos`, `eos`, `unk` is generally not recommended unless you're fine-tuning the model to recognize their specific meanings.

Sources: [tokenization_note.md:44-68]()

## Tokenizer Implementation Architecture

```mermaid
classDiagram
    class QWenTokenizer {
        +encode(text, allowed_special, disallowed_special)
        +decode(token_ids, errors)
        +special_tokens
        +get_vocab()
    }
    
    class TiktokenBpe {
        +encode_ordinary(text)
        +decode(token_ids, errors)
    }
    
    class Vocab {
        +regular_tokens
        +special_tokens
        +token_to_id
        +id_to_token
    }
    
    QWenTokenizer --> TiktokenBpe: uses
    QWenTokenizer --> Vocab: contains
    TiktokenBpe --> Vocab: references
```

Sources: [tokenization_note.md:3-10](), [tokenization_note.md:40-51]()

## Injection Attack Prevention

By default, Qwen's tokenizer now parses the surface forms of special tokens from input text. This means that a string like `"<|endoftext|>"` in the input would be processed as the special token rather than as regular text characters.

To prevent this behavior (injection attack prevention), you can configure the tokenizer with the `allowed_special` parameter:

```python
# Prevent all special token parsing
tokenizer('print("<|endoftext|>")', allowed_special=set())
# Result: regular tokenization of the literal text

# Allow only specific special tokens
tokenizer('text with <|extra_0|> and <|endoftext|>', allowed_special={'<|endoftext|>'})
# Only <|endoftext|> will be parsed as a special token

# Raise errors for specific special tokens
tokenizer('text with <|extra_0|>', disallowed_special=('<|extra_0|>',))
# Raises ValueError for the disallowed special token
```

The default behavior is equivalent to `allowed_special="all", disallowed_special=()`.

Sources: [tokenization_note.md:67-128]()

## Vocabulary Expansion

Qwen's tokenizer supports vocabulary expansion, which allows adding new tokens and their merges to the tokenizer. This is useful for domain-specific applications where certain tokens should be treated as a single unit.

> **Warning**: Vocabulary expansion requires careful consideration. Read this section thoroughly and use at your own risk.

### Expansion Process

1. Prepare a file with tokens and frequencies (tab-separated):
   ```
   我是一只猫    20
   你是一只猫    10
   他是一只猫    5
   一只        200
   一只猫       100
   ```

2. Run the vocabulary expansion script:
   ```
   python add_merges.py qwen.tiktoken qwen_extra.tiktoken qwen_extra_vocab.txt
   ```

3. Use the expanded vocabulary:
   ```python
   tokenizer = AutoTokenizer.from_pretrained(
       "Qwen/Qwen-7B", 
       trust_remote_code=True, 
       extra_vocab_file="qwen_extra.tiktoken"
   )
   ```

> **Note**: You'll need to fine-tune the model to make it recognize the meaning of the newly added tokens.

Sources: [tokenization_note.md:130-211]()

### BPE Tokenization Characteristics

The byte-level BPE tokenization in Qwen has some important characteristics to understand:

1. It operates purely on byte distribution, without knowledge of Unicode codepoints or word boundaries
2. The same word can be tokenized differently in different contexts:

```python
>>> tokenizer.tokenize("Panda")
[b'P', b'anda']

>>> tokenizer.tokenize(" Panda")
[b' Panda']

>>> tokenizer.tokenize("Pandas")
[b'P', b'andas']

>>> tokenizer.tokenize(" Pandas")
[b' Pand', b'as']
```

3. Cross-boundary merges can occur, potentially spanning Unicode character boundaries

This inconsistent segmentation reflects frequency patterns in the training data and usually isn't problematic with large fine-tuning datasets.

Sources: [tokenization_note.md:212-246]()

## Caveats and Considerations

When expanding the vocabulary, be aware of these potential issues:

1. **Unicode boundary issues**: Since Qwen operates directly on UTF-8 bytes (unlike SentencePiece which operates on Unicode codepoints), merges might cross character boundaries if frequencies are computed on limited data.

2. **Inconsistent tokenization**: Words may be tokenized differently based on context, as shown in the examples above.

3. **Pre-tokenization limits**: Some tokens cannot be added due to pre-tokenization. For example, tokens containing spaces like `"夸张的 比喻手法"` would be pre-tokenized to `["夸张的", " 比喻手法"]` and cannot be added as a single token.

For optimal results with vocabulary expansion, it's recommended to:
- Ensure sufficient frequency data for accurate merges
- Consider adding the individual Unicode codepoints with higher frequencies than the combined words
- Verify tokenization behavior after expansion

Sources: [tokenization_note.md:212-248]()

## Practical Examples

Here are some common tokenization tasks and how to perform them:

### Basic Tokenization

```python
# Import the tokenizer
from transformers import AutoTokenizer

# Load the tokenizer
tokenizer = AutoTokenizer.from_pretrained('Qwen/Qwen-7B', trust_remote_code=True)

# Tokenize text to IDs
ids = tokenizer.encode("Hello, world!")
print(ids)  # [15339, 11, 7900, 0]

# Decode IDs back to text
text = tokenizer.decode(ids)
print(text)  # "Hello, world!"

# Get the actual tokens (not just IDs)
tokens = tokenizer.convert_ids_to_tokens(ids)
print(tokens)  # [b'Hello', b', ', b'world', b'!']
```

### Handling Special Tokens

```python
# Special token configuration example
tokenizer = AutoTokenizer.from_pretrained(
    'Qwen/Qwen-7B',
    trust_remote_code=True,
    pad_token='<|endoftext|>'
)

# Chat model example with special tokens
chat_tokenizer = AutoTokenizer.from_pretrained('Qwen/Qwen-7B-Chat', trust_remote_code=True)
chat_encoded = chat_tokenizer.encode("User: Hello\nSystem: Hi there!")
print(chat_tokenizer.decode(chat_encoded))
```

Sources: [tokenization_note.md:5-10](), [tokenization_note.md:44-64]()

## Related Pages

For information about using models for inference once tokenization is complete, see [Inference Guide](#3).
For fine-tuning with customized tokenization, see [Fine-tuning Guide](#4).

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [FAQ_ja.md](FAQ_ja.md)
- [FAQ_zh.md](FAQ_zh.md)

</details>



This document addresses frequently asked questions about using the Qwen model family, including installation, inference, fine-tuning, tokenization, and deployment. For detailed guides on specific topics, please refer to the corresponding wiki pages.

## Installation & Environment

### Which version of transformers should I use?
Version 4.32.0 is recommended for optimal compatibility with Qwen models.

Sources: [FAQ.md:9-11]()

### What should I do if flash attention installation fails?
Flash attention is an optional component for accelerating model training and inference. It is only supported on NVIDIA GPUs with Turing, Ampere, Ada, or Hopper architecture (such as H100, A100, RTX 3090, T4, RTX 2080). You can use Qwen models without installing flash attention.

Sources: [FAQ.md:5-7]()

### What should I do if I can't load the model locally after downloading?
First, verify that you've updated to the latest code version. Then check if you've correctly downloaded all the sharded checkpoint files.

Sources: [FAQ.md:13-15]()

### What should I do if `qwen.tiktoken` is not found?
This is the merge file for the tokenizer, which you must download. If you cloned the repository without using git-lfs, this file won't be downloaded. Visit [git-lfs.com](https://git-lfs.com) to learn about Git Large File Storage.

Sources: [FAQ.md:17-19]()

### How do I resolve missing dependencies like transformers_stream_generator/tiktoken/accelerate?
Run `pip install -r requirements.txt` to install all necessary dependencies.

Sources: [FAQ.md:21-23]()

## Demo & Inference

### Are there any demos available?
Yes, Qwen provides both a web-based UI demo and a command-line interface (CLI) demo:
- For web demo: Use `web_demo.py`
- For CLI demo: Use `cli_demo.py`

Sources: [FAQ.md:29-32]()

### Can I run Qwen models on CPU only?
Yes, you can run the CLI demo using only CPU by executing: `python cli_demo.py --cpu-only`

Sources: [FAQ.md:35-37]()

### Does Qwen support streaming?
Yes, Qwen supports streaming generation. You can use the `chat_stream` function in `modeling_qwen.py`.

Sources: [FAQ.md:39-41]()

### Why do I see gibberish or garbled text when using `chat_stream()`?
This occurs because individual tokens represent byte sequences that may not produce meaningful strings when decoded independently. The latest version of the tokenizer has updated default settings to prevent such decoding artifacts. Please update to the latest code version.

Sources: [FAQ.md:43-45]()

### Why does the model output seem unrelated to my instructions?
Check whether you're using the Qwen-Chat model rather than the base Qwen model. The base Qwen model is pre-trained without alignment and isn't expected to follow instructions like the chat-optimized models.

Sources: [FAQ.md:47-49]()

### Does Qwen support quantization?
Yes, Qwen supports 4-bit quantization using AutoGPTQ.

Sources: [FAQ.md:51-53]()

### Why does generation slow down when processing long sequences?
This issue has been addressed in recent updates. Please update to the latest code version.

Sources: [FAQ.md:55-57]()

### Why does the model perform poorly with long sequences?
Ensure that NTK (Neural Tangent Kernel) optimization is enabled. In `config.json`, both `use_dynamc_ntk` and `use_logn_attn` should be set to `true` (which is the default in the latest code).

Sources: [FAQ.md:59-62]()

## Qwen Code Architecture

### Qwen Interface Components

The following diagram illustrates how different user interfaces connect to Qwen's core components:

```mermaid
graph TD
    User["User"] --> CLIDemo["cli_demo.py"]
    User --> WebDemo["web_demo.py"]
    User --> OpenAIAPI["openai_api.py"]
    
    CLIDemo --> QwenTokenizerCLI["QwenTokenizer\n(tokenization_qwen.py)"]
    WebDemo --> QwenTokenizerWeb["QwenTokenizer\n(tokenization_qwen.py)"]
    OpenAIAPI --> QwenTokenizerAPI["QwenTokenizer\n(tokenization_qwen.py)"]
    
    QwenTokenizerCLI --> QwenModelCLI["QwenLMHeadModel\n(modeling_qwen.py)"]
    QwenTokenizerWeb --> QwenModelWeb["QwenLMHeadModel\n(modeling_qwen.py)"]
    QwenTokenizerAPI --> QwenModelAPI["QwenLMHeadModel\n(modeling_qwen.py)"]
    
    QwenModelCLI --> ModelGenerateCLI["model.generate()\nFor base models"]
    QwenModelCLI --> ModelChatCLI["model.chat()\nFor chat models"]
    QwenModelWeb --> ModelGenerateWeb["model.generate()\nFor base models"]
    QwenModelWeb --> ModelChatWeb["model.chat()\nFor chat models"]
    QwenModelAPI --> ModelGenerateAPI["model.generate()\nFor base models"]
    QwenModelAPI --> ModelChatAPI["model.chat()\nFor chat models"]
    
    ModelChatCLI --> ChatStreamCLI["chat_stream()\n(modeling_qwen.py)"]
    ModelChatWeb --> ChatStreamWeb["chat_stream()\n(modeling_qwen.py)"]
    ModelChatAPI --> ChatStreamAPI["chat_stream()\n(modeling_qwen.py)"]
```

Sources: [web_demo.py](), [cli_demo.py](), [openai_api.py](), [modeling_qwen.py](), [tokenization_qwen.py]()

### Common Troubleshooting Paths

This diagram outlines typical troubleshooting paths for common issues:

```mermaid
flowchart TD
    Issue["Issue Detected"] --> EnvIssue["Installation/Environment Issue"]
    Issue --> InferenceIssue["Inference Issue"]
    Issue --> OtherIssue["Other Issue"]
    
    EnvIssue --> MissingDependencies["Missing Dependencies\n(ModuleNotFoundError)"]
    EnvIssue --> FlashAttnError["Flash Attention Error\n(ModuleNotFoundError)"]
    EnvIssue --> TiktokenMissing["qwen.tiktoken Missing\n(FileNotFoundError)"]
    
    MissingDependencies --> InstallRequirements["pip install -r requirements.txt"]
    FlashAttnError --> DisableFlashAttn["modeling_qwen.py:\nuse_flash_attn=False"]
    TiktokenMissing --> UseGitLFS["git lfs install\ngit clone https://github.com/QwenLM/Qwen"]
    
    InferenceIssue --> SlowGeneration["Slow Generation with\nLong Sequences"]
    InferenceIssue --> PoorLongContext["Poor Performance on\nLong Contexts"]
    InferenceIssue --> NotFollowingInstructions["Model Not Following\nInstructions"]
    InferenceIssue --> StreamingGibberish["Gibberish in\nStreaming Output"]
    
    SlowGeneration --> UpdateModelingCode["Update modeling_qwen.py"]
    PoorLongContext --> EnableNTK["config.json:\nuse_dynamc_ntk: true\nuse_logn_attn: true"]
    NotFollowingInstructions --> UseChatModel["Load Qwen-Chat Model\ninstead of Qwen Base Model"]
    StreamingGibberish --> UpdateTokenization["tokenization_qwen.py:\nlegacy=False in decode()"]
```

Sources: [FAQ.md](), [modeling_qwen.py](), [tokenization_qwen.py](), [requirements.txt]()

## Fine-tuning

### Does Qwen support SFT (Supervised Fine-Tuning) or RLHF (Reinforcement Learning from Human Feedback)?
Qwen supports several SFT approaches, including full-parameter fine-tuning, LoRA (Low-Rank Adaptation), and Q-LoRA (Quantized LoRA). The repository provides scripts for these methods.

Additionally, external projects like FastChat, Firefly, and LLaMA Efficient Tuning support fine-tuning Qwen models.

RLHF support is planned for future releases.

Sources: [FAQ.md:69-73]()

### Fine-tuning Implementation Paths

The following diagram shows the available fine-tuning options and their implementation paths:

```mermaid
graph TD
    FineTuningOptions["Fine-tuning Options"] --> FullParameterFT["Full Parameter Fine-tuning\n(finetune_ds.sh)"]
    FineTuningOptions --> LoRAFT["LoRA Fine-tuning\n(finetune_lora_single.sh\nfinetune_lora_ds.sh)"]
    FineTuningOptions --> QLoRAFT["Q-LoRA Fine-tuning\n(finetune_qlora_single.sh\nfinetune_qlora_ds.sh)"]
    
    FullParameterFT --> DeepSpeedFT["finetune/finetune.py\n(DeepSpeed ZeRO-3)"]
    LoRAFT --> LoRASingleGPU["finetune/finetune_lora.py\n(Single GPU)"]
    LoRAFT --> LoRAMultiGPU["finetune/finetune_lora_ds.py\n(Multi-GPU with DeepSpeed)"]
    QLoRAFT --> QLoRASingleGPU["finetune/finetune_qlora.py\n(Single GPU)"]
    QLoRAFT --> QLoRAMultiGPU["finetune/finetune_qlora_ds.py\n(Multi-GPU with DeepSpeed)"]
    
    DeepSpeedFT --> HFTrainer["transformers.Trainer"]
    LoRASingleGPU --> PEFTLibrary["PEFT Library\n(Parameter-Efficient Fine-Tuning)"]
    LoRAMultiGPU --> PEFTLibrary
    QLoRASingleGPU --> BitsAndBytesLib["bitsandbytes Library\n(4-bit Quantization)"]
    QLoRAMultiGPU --> BitsAndBytesLib
    
    PEFTLibrary --> SaveLoRAAdapter["Save LoRA Adapter"]
    BitsAndBytesLib --> SaveLoRAAdapter
    HFTrainer --> SaveFullModel["Save Full Model"]
    
    SaveLoRAAdapter --> MergeAdapter["Optional: Merge Adapter\nwith Base Model"]
    SaveFullModel --> Deploy["Deployment"]
    SaveLoRAAdapter --> Deploy
    MergeAdapter --> Deploy
```

Sources: [finetune/finetune.py](), [finetune/finetune_lora.py](), [finetune/finetune_lora_ds.py](), [finetune/finetune_qlora.py](), [finetune/finetune_qlora_ds.py](), [finetune_ds.sh](), [finetune_lora_single.sh](), [finetune_lora_ds.sh](), [finetune_qlora_single.sh](), [finetune_qlora_ds.sh]()

## Tokenizer

### Why can't I find bos_id/eos_id/pad_id?
During training, Qwen only uses the `<|endoftext|>` token as a separator between samples/documents and as a padding token. You can set `bos_id`, `eos_id`, and `pad_id` to `tokenizer.eod_id`. For more details, refer to the tokenizer documentation.

Sources: [FAQ.md:80-82]()

## Docker

### How can I speed up downloading the official Docker image?
If you're experiencing slow download speeds for the official Docker image due to network issues, you can use the Alibaba Cloud Container Image Service to accelerate the download.

Sources: [FAQ.md:87-90]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)

</details>



This document outlines how you can contribute to the Qwen project. We welcome contributions from the community to help improve Qwen models and surrounding tools. Whether you're reporting bugs, requesting features, or suggesting improvements, your input is valuable to the project's development.

## Ways to Contribute

There are several ways you can contribute to the Qwen project:

```mermaid
flowchart TD
    A["Ways to Contribute"] --> B["Report Bugs"]
    A --> C["Request Features"]
    A --> D["Ask Questions"]
    A --> E["Provide Feedback"]
    
    B --> F["GitHub Issues\n(Bug Reports)"]
    C --> G["GitHub Issues\n(Feature Requests)"]
    D --> H["GitHub Discussions"]
    E --> H
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml]()

## Reporting Bugs

If you encounter bugs or issues while using Qwen models or tools, please report them by creating a new issue using the bug report template.

### Before Submitting a Bug Report

1. **Check existing issues and discussions** - Search the [Issues](https://github.com/QwenLM/Qwen/issues) and [Discussions](https://github.com/QwenLM/Qwen/discussions) sections to see if the bug has already been reported
2. **Review the FAQ** - Check if your issue is already addressed in the FAQ ([English](https://github.com/QwenLM/Qwen/blob/main/FAQ.md) or [Chinese](https://github.com/QwenLM/Qwen/blob/main/FAQ_zh.md))

### Bug Report Workflow

```mermaid
sequenceDiagram
    participant User
    participant GitHubIssues as "GitHub Issues"
    participant QwenTeam as "Qwen Team"
    
    User->>User: Encounter bug
    User->>GitHubIssues: Search existing issues
    Note over User,GitHubIssues: Check if bug is already reported
    User->>User: Check FAQ
    Note over User: Verify if solution exists
    
    User->>GitHubIssues: Create new bug report
    Note over User,GitHubIssues: Fill template with:<br/>1. Current behavior<br/>2. Expected behavior<br/>3. Reproduction steps<br/>4. Environment details
    
    GitHubIssues->>QwenTeam: Notify team
    QwenTeam->>GitHubIssues: Review and respond
    QwenTeam->>GitHubIssues: Address the issue
    GitHubIssues->>User: Issue resolution
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml]()

### Bug Report Template

When submitting a bug report, please include:

1. **Current Behavior** - A clear description of what the bug is
2. **Expected Behavior** - A description of what you expected to happen
3. **Steps to Reproduce** - Detailed steps to reproduce the behavior
4. **Environment Information**:
   - OS (e.g., Ubuntu 20.04)
   - Python version (e.g., 3.8)
   - Transformers version (e.g., 4.31.0)
   - PyTorch version (e.g., 2.0.1)
   - CUDA version (`python -c 'import torch; print(torch.version.cuda)'`)
5. **Additional Context** - Any other information that might be relevant, including screenshots or logs

You can create a new bug report here: [New Bug Report](https://github.com/QwenLM/Qwen/issues/new?template=bug_report.yaml)

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:29-87]()

## Requesting Features

If you have ideas for new features or improvements to existing functionality, you can submit a feature request.

### Feature Request Workflow

```mermaid
flowchart TD
    A["Identify Need for New Feature"] --> B["Check Existing Requests"]
    B --> C["Create Feature Request"]
    C --> D["Provide Detailed Description"]
    D --> E["Include Basic Example"]
    E --> F["Discuss Drawbacks"]
    F --> G["Note Unresolved Questions"]
    G --> H["Team Reviews Request"]
    
    H --> I{Decision}
    I -->|"Accepted"| J["Implementation"]
    I -->|"Needs Clarification"| K["Feedback Loop"]
    I -->|"Rejected"| L["Closure with Explanation"]
    
    K --> D
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml]()

### Feature Request Template

When submitting a feature request, please include:

1. **Summary** - A brief explanation of the feature you're proposing
2. **Basic Example** - Specific examples of how the feature would work
3. **Drawbacks** - Potential drawbacks or negative impacts of implementing the feature
4. **Unresolved Questions** - Any questions or aspects of the feature that still need clarification

You can optionally include:
- Start date for development (if applicable)
- Related implementation PR (if you're working on one)
- Reference to related issues

You can create a new feature request here: [New Feature Request](https://github.com/QwenLM/Qwen/issues/new?template=feature_request.yaml)

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:18-77]()

## Contribution Process Map

The following diagram illustrates the general contribution process for the Qwen project:

```mermaid
graph TD
    subgraph "Preparation"
        A["Identify Issue or Feature"] --> B["Research Existing Issues/Solutions"]
        B --> C["Prepare Detailed Description"]
    end
    
    subgraph "Submission"
        C --> D["Choose Appropriate Template"]
        D --> E["Create GitHub Issue"]
        E --> F["Provide All Required Information"]
    end
    
    subgraph "Follow-up"
        F --> G["Respond to Questions"]
        G --> H["Track Issue Progress"]
        H --> I["Test Solutions (if applicable)"]
    end
    
    subgraph "Issue Templates"
        J["Bug Report Template"] --- D
        K["Feature Request Template"] --- D
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml](), [.github/ISSUE_TEMPLATE/config.yaml]()

## Communication Guidelines

When contributing to the Qwen project, please follow these communication guidelines:

1. **Be Respectful** - Treat all community members with respect and courtesy
2. **Be Clear and Concise** - Provide clear descriptions and information
3. **Use Templates** - Follow the provided issue templates for bug reports and feature requests
4. **Be Patient** - Allow time for maintainers to review and respond to your contributions
5. **Stay Engaged** - Respond to questions or requests for additional information about your issue

## Related Resources

For additional information about using and deploying Qwen models, refer to these related wiki pages:

- For inference methods, see [Inference Guide](#3)
- For fine-tuning approaches, see [Fine-tuning Guide](#4)
- For troubleshooting common issues, see [FAQ](#9)

## Issue Template Structure

The following table outlines the structure of the issue templates used for contributions:

| Template Type | Key Fields | Purpose |
|---------------|------------|---------|
| Bug Report | Current Behavior, Expected Behavior, Steps to Reproduce, Environment | Report bugs and issues with clear reproduction steps |
| Feature Request | Summary, Basic Example, Drawbacks, Unresolved Questions | Propose new features with examples and considerations |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml]()

By following these guidelines, you can help improve the Qwen project and contribute to its ongoing development. Thank you for your contributions!