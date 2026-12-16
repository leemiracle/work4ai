<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/QwQ · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/README.md](eval/README.md)

</details>



This page provides a comprehensive introduction to the QwQ repository, focusing on the QwQ-32B model's architecture, capabilities, and key components. For specific usage instructions, see [Usage Guide](#2.1), and for evaluation setup details, see [Evaluation System](#3).

## Introduction to QwQ

QwQ is the reasoning-specialized model within the Qwen Large Language Model (LLM) series. Unlike traditional instruction-tuned models, QwQ-32B is specifically designed to excel at complex problem-solving tasks through advanced reasoning and critical thinking capabilities. The model employs a distinctive two-phase generation process:

1. **Reasoning Phase**: Marked by the `<think>` tag, where the model works through its reasoning process
2. **Answer Phase**: Where the model provides its final response based on the reasoning

This architecture enables QwQ-32B to compete effectively with other top-tier reasoning models on tasks requiring complex problem-solving, mathematical reasoning, code generation, and instruction following.

Sources: [README.md:14-16]()

## Repository Architecture

```mermaid
flowchart TD
    subgraph "QwQ_Repository"
        direction TB
        Model["QwQ-32B_Model"]
        Eval["Evaluation_System"]
        Docs["Documentation"]
    end

    subgraph "Model_Components"
        HF["HuggingFace_Interface"]
        Ollama["Ollama_Interface"]
        LlamaCPP["Llama.cpp_Interface"]
        API["AlibaChevy_Cloud_API"]
        YaRN["YaRN_Configuration"]
    end

    subgraph "Evaluation_Components"
        EvalPipeline["Evaluation_Pipeline"]
        VLLMServer["vLLM_Server"]
        InferScript["infer_multithread.py"]
        EvalScript["eval.py"]
        Datasets["Benchmark_Datasets"]
    end

    QwQ_Repository --> Model
    QwQ_Repository --> Eval
    QwQ_Repository --> Docs

    Model --> Model_Components
    Eval --> Evaluation_Components

    Datasets --> AIME["AIME24/AIME25"]
    Datasets --> LiveCodeBench["LiveCodeBench"]
    Datasets --> IFEval["Instruction_Following"]
```

The QwQ repository consists of three main components:

1. **QwQ-32B Model**: The core reasoning-specialized language model
2. **Evaluation System**: Tools and benchmarks for measuring model performance
3. **Documentation**: Usage guidelines and deployment instructions

Sources: [README.md:14-24](), [eval/README.md:1-11]()

## Model Capabilities

QwQ-32B demonstrates strong performance across multiple reasoning-intensive benchmarks:

| Benchmark | Description | Performance |
|-----------|-------------|-------------|
| AIME24 | American Invitational Mathematics Examination | 79.5 |
| AIME25 | American Invitational Mathematics Examination | 69.5 |
| LiveCodeBench | Code generation benchmark | 63.4 |
| IFEval | Instruction following (Strict Prompt Accuracy) | 83.9 |

The model is particularly effective at tasks requiring step-by-step reasoning, such as mathematical problem-solving, code generation, and following complex instructions.

Sources: [eval/README.md:3-10]()

## Deployment Options

QwQ-32B can be deployed through multiple interfaces:

```mermaid
flowchart LR
    User["User"] --> Interfaces["Deployment_Interfaces"]
    
    subgraph "Interfaces"
        HF["HuggingFace_Transformers"]
        GGUF["GGUF_Format"]
        Cloud["Cloud_API"]
    end
    
    subgraph "GGUF_Options"
        Ollama["Ollama"]
        LlamaCPP["Llama.cpp"]
    end
    
    subgraph "Configuration"
        Params["Sampling_Parameters"]
        YaRN["YaRN_for_Long_Inputs"]
        Quant["Quantization_Options"]
    end
    
    Interfaces --> HF
    Interfaces --> GGUF
    Interfaces --> Cloud
    
    GGUF --> Ollama
    GGUF --> LlamaCPP
    
    HF --> Params
    GGUF --> Quant
    HF --> YaRN
```

The repository supports multiple deployment options:

1. **Hugging Face Transformers**: Direct integration with the Transformers library
2. **GGUF Format**: Optimized deployment through Ollama or Llama.cpp
3. **Alibaba Cloud API**: Managed cloud deployment with streaming capabilities

Each deployment option supports various configuration parameters for optimizing performance and resource usage.

Sources: [README.md:27-37](), [README.md:103-128](), [README.md:132-186]()

## Model Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Deployment_Interface"
    participant QwQ as "QwQ-32B_Model"
    
    User->>Interface: Submit prompt
    Interface->>QwQ: Format with chat template
    QwQ->>QwQ: Reasoning phase (<think>)
    Note over QwQ: Model performs detailed reasoning
    QwQ->>QwQ: Answer generation phase
    QwQ->>Interface: Return complete response
    Interface->>User: Display response
```

The interaction with QwQ-32B follows a distinct flow:

1. User submits a prompt through one of the deployment interfaces
2. The prompt is formatted using the appropriate chat template
3. The model begins its reasoning phase, marked by the `<think>` tag
4. After completing its reasoning, the model generates the final answer
5. The complete response, including both reasoning and answer, is returned to the user

This two-phase approach allows users to see both the model's reasoning process and its final conclusion.

Sources: [README.md:68-72]()

## Evaluation System

The repository includes a comprehensive evaluation system designed to benchmark QwQ-32B's performance across different tasks:

```mermaid
flowchart TD
    subgraph "Evaluation_Pipeline"
        direction TB
        VLLMServer["vLLM_Server"]
        Inference["Inference_Process"]
        Scoring["Scoring_Process"]
    end
    
    subgraph "Components"
        InferScript["infer_multithread.py"]
        EvalScript["eval.py"]
        ProcessData["process_data.py"]
    end
    
    subgraph "Benchmarks"
        AIME["AIME24/AIME25"]
        LiveCode["LiveCodeBench"]
        IFEval["Instruction_Following"]
    end
    
    Evaluation_Pipeline --> VLLMServer
    Evaluation_Pipeline --> Inference
    Evaluation_Pipeline --> Scoring
    
    Inference --> InferScript
    Scoring --> EvalScript
    Benchmarks --> ProcessData
    
    InferScript --> |Generate_Responses| OutputFiles["Output_JSONL_Files"]
    OutputFiles --> EvalScript
    EvalScript --> |Calculate_Scores| Results["Performance_Metrics"]
```

The evaluation process consists of three main steps:

1. **Starting the vLLM Server**: Initializes the model server with appropriate tensor parallelism settings
2. **Running Inference**: Generates model responses for benchmark datasets using `infer_multithread.py`
3. **Scoring Results**: Calculates performance metrics using `eval.py` for each benchmark

Key benchmark datasets include:
- AIME24/AIME25: Mathematical reasoning benchmarks
- LiveCodeBench: Code generation benchmark
- IFEval: Instruction following benchmark

Sources: [eval/README.md:12-111]()

## Optimal Usage Guidelines

For optimal performance with QwQ-32B, follow these key guidelines:

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| Temperature | 0.6 | Controls randomness in generation |
| Top-p | 0.95 | Nucleus sampling parameter |
| Min-p | 0.0 | Minimum probability threshold |
| Top-k | 40 | Limits token selection to top k options |
| Decoding Method | Sampling | **Do not use** greedy decoding |
| Thinking Format | Begin with `<think>` | Ensures proper reasoning phase |
| History Format | Exclude thinking content | For multi-turn conversations |

Additional recommendations:
- For inputs exceeding 8,192 tokens, enable YaRN for improved handling of long sequences
- For mathematical problems, include "Please reason step by step, and put your final answer within \boxed{}." in prompts
- For multiple-choice questions, request standardized output format in JSON

Sources: [README.md:68-101]()

## System Requirements

To run the QwQ-32B model and evaluation system:

- **Python Version**: >= 3.9
- **GPU Memory**: At least 100GB (for bf16 inference with sufficient context length)
- **Dependencies**: Install required packages using the provided requirements.txt

For quantized versions (GGUF format), memory requirements vary based on the quantization level selected (Q8_0 to Q2_K).

Sources: [eval/README.md:14-22]()

---

