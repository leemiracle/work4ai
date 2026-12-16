<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 2 Model Family · fetched 2026-11-18 -->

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

