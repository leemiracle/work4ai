# Page: Overview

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

# Page: QwQ-32B Model

# QwQ-32B Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the QwQ-32B model, its architecture, capabilities, and implementation details. It covers the model's reasoning-specialized design, recommended configuration settings, and integration options. For specific usage instructions across different interfaces, see [Usage Guide](#2.1). For deployment strategies, see [Deployment Options](#2.2).

## Introduction to QwQ-32B

QwQ-32B is the reasoning-specialized model in the Qwen series, designed to excel at complex problem-solving tasks requiring advanced reasoning and critical thinking. Built on the Qwen2.5 architecture, it implements a distinctive two-phase generation process that separates reasoning from answer formulation.

Unlike traditional instruction-tuned models, QwQ-32B explicitly models the thinking process, allowing it to tackle complex problems methodically and transparently. This makes it particularly effective for mathematical reasoning, code generation, and other tasks requiring structured step-by-step approaches.

Sources: [README.md:14-16]()

## Model Architecture and Capabilities

QwQ-32B features a 32-billion parameter architecture based on Qwen2.5. Its most distinctive characteristic is the two-phase generation process:

```mermaid
flowchart LR
    User(["User Query"]) --> |"Input"| QwQ["QwQ-32B Model"]
    
    subgraph "Generation Process"
        Think["Reasoning Phase<br>(&lt;think&gt; tag)"] --> Answer["Answer Phase<br>(Final Response)"]
    end
    
    QwQ --> Think
    Answer --> Response(["Complete Response"])
    Response --> User
```

The model processes input through:

1. **Reasoning Phase**: Marked by the `<think>` tag, where the model performs detailed step-by-step reasoning
2. **Answer Phase**: Where the model delivers its final answer based on the reasoning

This approach makes the model's thought process transparent to users and helps it tackle complex problems through methodical reasoning rather than relying solely on pattern matching.

Sources: [README.md:16-16](), [README.md:70-72]()

## Performance and Capabilities

QwQ-32B competes effectively with top-tier reasoning models like DeepSeek-R1 and o1-mini, particularly excelling in tasks requiring structured reasoning. The model demonstrates strong performance across:

- Mathematical problem-solving (including AIME challenges)
- Code generation (measured on LiveCodeBench)
- Instruction following (tested with IFEval)

The model's effectiveness stems from its explicit reasoning mode, which allows it to break down complex problems into manageable steps.

Sources: [README.md:16-16](), [README.md:21-24]()

## Recommended Configuration

For optimal performance with QwQ-32B, the following configuration parameters are strongly recommended:

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| Temperature | 0.6 | Balances creativity and coherence |
| TopP | 0.95 | Nucleus sampling parameter |
| MinP | 0 | Minimum probability threshold |
| TopK | 40 | Can be adjusted between 20-40 |
| Repetition Penalty | None | Adding penalties can cause performance issues |
| Decoding Mode | **NOT** Greedy | Greedy decoding causes endless repetitions |

**Critical Implementation Note**: Always ensure the model starts with `<think>\n` to prevent generating empty thinking content, which significantly degrades output quality.

Sources: [README.md:70-79]()

## Interaction Flow

The following diagram illustrates how users interact with QwQ-32B through various interfaces and the internal processing flow:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (HF/Ollama/Llama.cpp/API)"
    participant Tokenizer as "Tokenizer"
    participant QwQModel as "QwQ-32B Model"
    
    User->>Interface: Submit prompt/question
    Interface->>Tokenizer: Process with chat template
    Note over Tokenizer: apply_chat_template function
    Tokenizer->>QwQModel: Format with <|im_start|> tags
    
    QwQModel->>QwQModel: Generate <think> content
    Note over QwQModel: Detailed reasoning process
    QwQModel->>QwQModel: Generate final answer
    
    QwQModel->>Interface: Return complete response
    
    alt Stream Mode (API)
        Interface->>User: Stream reasoning content
        Interface->>User: Stream final answer
    else Standard Mode
        Interface->>User: Return complete response
    end
```

The model accepts input through various interfaces, which format the query using a standardized chat template. The model then processes this input in two phases:

1. Reasoning phase (marked with `<think>`)
2. Final answer generation

The result can be returned either as a complete response or streamed in real-time, depending on the interface.

Sources: [README.md:38-66](), [README.md:137-186]()

## Implementation with Transformers

QwQ-32B can be implemented using Hugging Face's Transformers library. The following code pattern demonstrates the correct implementation:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Qwen/QwQ-32B",
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("Qwen/QwQ-32B")

# Format input with proper chat template
messages = [
    {"role": "user", "content": "Your prompt here"}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True  # Ensures proper <think> tag inclusion
)

# Generate response with recommended parameters
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=32768,
    temperature=0.6,
    top_p=0.95,
    min_p=0,
    top_k=40
)
```

This implementation automatically handles the chat template formatting and ensures the proper inclusion of the `<think>` tag. The `apply_chat_template` function with `add_generation_prompt=True` is crucial for correct model performance.

Sources: [README.md:28-66]()

## Multi-Turn Conversations

For multi-turn conversations, follow these best practices:

1. Include only the final answer (not the thinking content) in conversation history
2. This is automatically handled by `apply_chat_template` in Transformers
3. Each new user query should generate a fresh reasoning process

The model's reasoning phase is designed to be generated anew for each query, rather than building upon previous reasoning. This approach maintains clear, focused reasoning for each new problem.

Sources: [README.md:80-81]()

## Long Context Handling with YaRN

For inputs exceeding 8,192 tokens, QwQ-32B supports [YaRN (Yet another RoPE extension)](https://arxiv.org/abs/2309.00071) to improve long-sequence handling. This is implemented as a RoPE scaling method:

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| Scaling Factor | 4.0 | Extends context window |
| Original Max Position | 32768 | Base context length |
| Type | "yarn" | Scaling algorithm |

To enable YaRN in supported frameworks, add the following to the model's `config.json`:

```json
"rope_scaling": {
    "factor": 4.0,
    "original_max_position_embeddings": 32768,
    "type": "yarn"
}
```

**Note**: YaRN is primarily recommended for long contexts (>8,192 tokens) and may impact performance on shorter texts when enabled.

Sources: [README.md:85-101]()

## Deployment Options

QwQ-32B supports multiple deployment options to accommodate different hardware configurations and use cases:

### Hugging Face Transformers

The standard implementation using the Transformers library, as demonstrated in the implementation section above.

### Ollama

```bash
ollama run hf.co/Qwen/QwQ-32B-GGUF:Q4_K_M
```

Supports various quantization options: Q8_0, Q6_K, Q5_K_M, Q5_0, Q4_K_M, Q4_0, Q3_K_M, Q2_K

### Llama.cpp

```bash
./llama-cli \
    --model QwQ-32B-GGUF/qwq-32b-q4_k_m.gguf \
    --threads 32 \
    --ctx-size 32768 \
    --seed 1234 \
    --temp 0.6 \
    --min-p 0.0 \
    --top-k 40 \
    --top-p 0.95 \
    -no-cnv \
    --samplers "top_k;top_p;min_p;temperature;" \
    --prompt "<|im_start|>user\nYour prompt here<|im_end|>\n<|im_start|>assistant\n<think>\n"
```

### Alibaba Cloud API

Available through the Model Studio API service, which provides a consistent interface similar to the OpenAI API format.

For each deployment option, maintaining the recommended configuration parameters is crucial for optimal performance.

Sources: [README.md:103-136]()

## Output Standardization for Benchmarking

When benchmarking QwQ-32B, use these prompting techniques to standardize outputs:

| Task Type | Recommended Prompt Addition |
|-----------|----------------------------|
| Math Problems | "Please reason step by step, and put your final answer within \boxed{}." |
| Multiple-Choice | "Please show your choice in the `answer` field with only the choice letter, e.g.,`\"answer\": \"C\"`." |

These standard formats make evaluation more consistent and align with the model's reasoning-specialized design.

Sources: [README.md:82-84]()

## Common Issues and Troubleshooting

### Endless Repetitions

If experiencing repetitive output:
- **NEVER** use greedy decoding
- Ensure temperature is set to 0.6 (not 0.0 or 1.0)
- Verify top_k is between 20-40
- Check that the model starts with the `<think>` tag

### Poor Performance

If output quality is suboptimal:
- Confirm the `<think>` tag is properly included
- Verify all recommended sampling parameters
- For multi-turn conversations, check that history is formatted correctly

### Version Compatibility

With `transformers<4.37.0`, you may encounter a `KeyError: 'qwen2'` error as earlier versions don't support the Qwen2.5 architecture. Always use the latest Transformers version.

Sources: [README.md:18-18](), [README.md:30-34](), [README.md:70-79]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions for using the QwQ-32B model through various interfaces and deployment options. We cover how to set up and interact with QwQ using Hugging Face Transformers, Ollama, Llama.cpp, and the Alibaba Cloud API. For information about deployment configurations and advanced options, see [Deployment Options](#2.2) and [Advanced Configuration](#2.3).

## Available Interfaces

QwQ-32B can be accessed through several interfaces, each with different trade-offs in terms of ease of use, performance, and deployment flexibility.

```mermaid
flowchart LR
    User(["User"]) --> Interfaces

    subgraph "Interfaces"
        HF["Hugging Face Transformers"]
        Ollama["Ollama"]
        LlamaCPP["Llama.cpp"]
        API["Alibaba Cloud API"]
    end

    Interfaces --> QwQ["QwQ-32B Model"]

    HF --> |"Python interface\nFull capabilities\nNeeds GPU"| QwQ
    Ollama --> |"Easy setup\nCommand-line\nQuantized models"| QwQ
    LlamaCPP --> |"High performance\nLow-level control\nQuantized models"| QwQ
    API --> |"No local deployment\nCloud-based\nStreamable output"| QwQ
```

Sources: [README.md:27-129](), [README.md:133-186]()

## Model Interaction Pattern

QwQ-32B features a unique two-phase generation process that separates reasoning from the final answer:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (HF/Ollama/API)"
    participant QwQ as "QwQ-32B"
    
    User->>Interface: Submit prompt/question
    Interface->>QwQ: Format with chat template
    
    QwQ->>QwQ: Reasoning phase
    Note over QwQ: Model reasons through the problem using <think> tag
    
    QwQ->>QwQ: Answer generation phase
    Note over QwQ: Model produces final answer
    
    QwQ->>Interface: Return complete response
    Interface->>User: Display reasoning and answer
    
    Note over User,QwQ: For API streaming mode, reasoning content and final answer can be streamed separately
```

Sources: [README.md:16-18](), [README.md:68-72](), [README.md:149-185]()

## Using QwQ-32B with Hugging Face Transformers

### Prerequisites

- Python 3.8+
- `transformers` library version 4.37.0 or later
- Sufficient GPU memory to load the model

### Loading and Using the Model

Here's the basic workflow for loading and using QwQ-32B with Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "Qwen/QwQ-32B"
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Prepare input in chat format
prompt = "How many r's are in the word \"strawberry\""
messages = [
    {"role": "user", "content": prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

# Generate response
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=32768,
    temperature=0.6,
    top_p=0.95,
    min_p=0,
    top_k=40
)

# Process and display response
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(response)
```

### Important Notes
- Always use `apply_chat_template` with `add_generation_prompt=True` to ensure proper formatting
- For multi-turn conversations, the history should only include the final output (not the thinking content)
- The `apply_chat_template` function automatically handles the proper formatting

Sources: [README.md:27-66](), [README.md:80-81]()

## Using QwQ-32B with Ollama

[Ollama](https://ollama.com/) provides a simple way to run QwQ-32B locally using quantized models.

### Running QwQ-32B with Ollama

```bash
# Basic command to run QwQ-32B with Q4_K_M quantization
ollama run hf.co/Qwen/QwQ-32B-GGUF:Q4_K_M

# For ModelScope users
ollama run modelscope.cn/Qwen/QwQ-32B-GGUF:Q4_K_M
```

### Available Quantization Options

The following quantization options are available, listed in descending order of quality and resource requirements:

| Quantization | Quality | Memory Usage | Speed |
|--------------|---------|-------------|-------|
| Q8_0         | Highest | Highest     | Slowest |
| Q6_K         | High    | High        | Slow |
| Q5_K_M       | Good    | Medium      | Medium |
| Q5_0         | Good    | Medium      | Medium |
| Q4_K_M       | Decent  | Low         | Fast |
| Q4_0         | Decent  | Low         | Fast |
| Q3_K_M       | Lower   | Very Low    | Very Fast |
| Q2_K         | Lowest  | Lowest      | Fastest |

Sources: [README.md:103-111]()

## Using QwQ-32B with Llama.cpp

[Llama.cpp](https://github.com/ggerganov/llama.cpp) provides high-performance CPU inference for QwQ-32B.

### Running QwQ-32B with Llama.cpp

```bash
./llama-cli \
    --model QwQ-32B-GGUF/qwq-32b-q4_k_m.gguf \
    --threads 32 \
    --ctx-size 32768 \
    --seed 1234 \
    --temp 0.6 \
    --min-p 0.0 \
    --top-k 40 \
    --top-p 0.95 \
    -no-cnv \
    --samplers "top_k;top_p;min_p;temperature;" \
    --prompt "<|im_start|>user\nHow many r's are in the word \"strawberry\"<|im_end|>\n<|im_start|>assistant\n<think>\n"
```

### Key Parameters Explained

| Parameter | Description |
|-----------|-------------|
| `--model` | Path to the quantized GGUF model file |
| `--threads` | Number of CPU threads to use (adjust based on your hardware) |
| `--ctx-size` | Context size in tokens (up to 32768) |
| `--seed` | Random seed for reproducibility |
| `--temp` | Temperature parameter (recommended: 0.6) |
| `--min-p` | MinP parameter (recommended: 0.0) |
| `--top-k` | TopK parameter (recommended: 40) |
| `--top-p` | TopP parameter (recommended: 0.95) |
| `--samplers` | Sampling methods to use |
| `--prompt` | Input prompt with proper chat format |

Sources: [README.md:112-128]()

## Using QwQ-32B with Alibaba Cloud API

For users who prefer not to deploy the model locally, Alibaba Cloud's Model Studio provides API access to QwQ-32B.

### Basic API Usage

```python
from openai import OpenAI
import os

# Initialize OpenAI client
client = OpenAI(
    # Replace with your API Key or use environment variable
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# Create completion
completion = client.chat.completions.create(
    model="qwq-32b",
    messages=[
        {"role": "user", "content": "Which is larger, 9.9 or 9.11?"}
    ]
)

# Print response
print(completion.choices[0].message.content)
```

### Streaming API with Separated Reasoning Content

One advantage of the API is the ability to stream both the reasoning content and final answer separately:

```python
from openai import OpenAI
import os

# Initialize OpenAI client
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

reasoning_content = ""
content = ""
is_answering = False

completion = client.chat.completions.create(
    model="qwq-32b",
    messages=[
        {"role": "user", "content": "Which is larger, 9.9 or 9.11?"}
    ],
    stream=True
)

print("\n" + "=" * 20 + "reasoning content" + "=" * 20 + "\n")

for chunk in completion:
    if not chunk.choices:
        if hasattr(chunk, 'usage'):
            print("\nUsage:")
            print(chunk.usage)
    else:
        delta = chunk.choices[0].delta
        # Print reasoning content
        if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
            print(delta.reasoning_content, end='', flush=True)
            reasoning_content += delta.reasoning_content
        else:
            if delta.content != "" and is_answering is False:
                print("\n" + "=" * 20 + "content" + "=" * 20 + "\n")
                is_answering = True
            # Print content
            print(delta.content, end='', flush=True)
            content += delta.content
```

This streaming API provides a unique feature where you can display the model's reasoning process (inside `<think>` tags) separately from the final answer, creating a more interactive experience.

Sources: [README.md:133-186]()

## Recommended Configuration

To achieve optimal performance with QwQ-32B, follow these configuration guidelines across all interfaces:

```mermaid
flowchart TB
    Config["QwQ-32B Configuration"]
    
    subgraph "Sampling Parameters"
        Temp["Temperature = 0.6"]
        TopP["TopP = 0.95"]
        MinP["MinP = 0.0"]
        TopK["TopK = 40"]
        RP["No Repetition Penalty"]
    end
    
    subgraph "Format Guidelines"
        Think["Ensure &lt;think&gt; tag\nat the beginning"]
        History["Exclude thinking content\nfrom conversation history"]
        Tasks["Task-specific formats\nfor benchmarking"]
    end
    
    Config --> Sampling Parameters
    Config --> Format Guidelines
    
    Tasks --> Math["Math problems:\nAdd 'boxed{}' instruction"]
    Tasks --> MCQ["Multiple-choice:\nAdd JSON format instruction"]
```

### Key Guidelines

1. **Sampling Parameters**: 
   - Temperature = 0.6
   - TopP = 0.95
   - MinP = 0.0
   - TopK = 40
   - Do NOT use greedy decoding (avoid temperature = 0)

2. **Thinking Content**:
   - Ensure the model starts with `<think>` tag
   - When using `apply_chat_template` with `add_generation_prompt=True`, this is handled automatically
   
3. **Conversation History**:
   - In multi-turn conversations, include only the final answers in history (exclude thinking content)
   - This is automatically handled by `apply_chat_template`

4. **Task-Specific Formatting**:
   - For math problems: Include "Please reason step by step, and put your final answer within \boxed{}." in the prompt
   - For multiple-choice questions: Add "Please show your choice in the `answer` field with only the choice letter, e.g.,`\"answer\": \"C\"`." to the prompt

Sources: [README.md:68-85]()

## Handling Long Inputs

For inputs longer than 8,192 tokens, enable [YaRN](https://arxiv.org/abs/2309.00071) to improve performance:

```mermaid
flowchart TB
    Input[/"Input Text"/] --> Check{"Input > 8,192\ntokens?"}
    Check -->|Yes| YaRN["Enable YaRN"]
    Check -->|No| Standard["Use Standard\nConfiguration"]
    
    YaRN --> Config["Add rope_scaling\nto config.json"]
    Config --> Deploy["Deploy with\nvLLM recommended"]
    
    subgraph "YaRN Configuration"
        Scaling["factor: 4.0"]
        MaxPos["original_max_position_embeddings: 32768"]
        Type["type: yarn"]
    end
    
    YaRN --> YaRN Configuration
```

### YaRN Configuration

To enable YaRN in supported frameworks, add the following to `config.json`:

```json
{
    "rope_scaling": {
        "factor": 4.0,
        "original_max_position_embeddings": 32768,
        "type": "yarn"
    }
}
```

**Important Notes**:
- vLLM only supports static YaRN, which keeps the scaling factor constant regardless of input length
- This might impact performance on shorter texts
- Only enable YaRN when processing long contexts is required

Sources: [README.md:86-101]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Endless repetitions | Ensure you're not using greedy decoding (temperature > 0) |
| Empty thinking content | Make sure the model starts with `<think>` tag |
| Poor performance on long texts | Enable YaRN for inputs exceeding 8,192 tokens |
| `KeyError: 'qwen2'` | Update transformers to version 4.37.0 or later |
| Language mixing | If using presence_penalty, keep it below 2.0 |

Sources: [README.md:18-18](), [README.md:31-34](), [README.md:68-79](), [README.md:100-101]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the various deployment methods available for the QwQ-32B model. It covers both local deployment options (Hugging Face Transformers, Ollama, Llama.cpp) and cloud-based solutions (Alibaba Cloud API), along with their respective configuration requirements. For information about usage patterns and advanced configuration after deployment, see [Usage Guide](#2.1) and [Advanced Configuration](#2.3).

## Deployment Overview

QwQ-32B can be deployed through four primary methods, each with different trade-offs in terms of setup complexity, performance, and resource requirements.

```mermaid
flowchart TD
    QwQ["QwQ-32B Model"] --> Local["Local Deployment"]
    QwQ --> Cloud["Cloud Deployment"]
    
    Local --> HF["Hugging Face\nTransformers"]
    Local --> GGUF["GGUF Format"]
    
    GGUF --> Ollama["Ollama"]
    GGUF --> LlamaCPP["Llama.cpp"]
    
    Cloud --> API["Alibaba Cloud\nModel Studio API"]
    
    HF --> |"Full Precision\n(FP16/BF16)"| HighReq["High GPU\nRequirements"]
    GGUF --> |"Various\nQuantization Levels"| LowerReq["Lower GPU/CPU\nRequirements"]
    API --> |"No Local\nResources Needed"| APIReq["API Key\nRequired"]
```

Sources: [README.md:27-186]()

## Local Deployment Options

### Hugging Face Transformers

The most direct way to use QwQ-32B is through the Hugging Face `transformers` library. This method requires significant GPU resources (at least 64GB VRAM for full precision) but provides the highest quality outputs.

#### Requirements
- Python 3.8+
- `transformers` library version 4.37.0 or newer (required for Qwen2.5 model support)
- PyTorch 2.0+
- Sufficient GPU memory

#### Basic Implementation

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/QwQ-32B"
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Create messages and generate response
messages = [{"role": "user", "content": "Your prompt here"}]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

# Generate response
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=32768,
    temperature=0.6,
    top_p=0.95,
    min_p=0.0,
    top_k=40
)

# Process response
generated_ids = [output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)]
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

Sources: [README.md:27-66]()

### GGUF Quantized Models

For more resource-constrained environments, QwQ-32B is available in GGUF format with various quantization levels, allowing deployment on consumer hardware. These quantized models trade some quality for significantly reduced resource requirements.

```mermaid
flowchart LR
    GGUF["QwQ-32B-GGUF"] --> Quantization["Quantization Options"]
    
    Quantization --> Q8["Q8_0\n(Highest Quality)"]
    Quantization --> Q6["Q6_K"]
    Quantization --> Q5K["Q5_K_M"]
    Quantization --> Q50["Q5_0"]
    Quantization --> Q4K["Q4_K_M\n(Recommended Balance)"]
    Quantization --> Q40["Q4_0"]
    Quantization --> Q3["Q3_K_M"]
    Quantization --> Q2["Q2_K\n(Smallest Size)"]
    
    Q8 --> |"Larger\nModel Size"| HighQual["Higher Quality\nMore Memory"]
    Q2 --> |"Smaller\nModel Size"| LowQual["Lower Quality\nLess Memory"]
    
    style Q4K fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [README.md:103-111]()

#### Ollama

[Ollama](https://ollama.ai/) provides a convenient way to run quantized versions of QwQ-32B locally.

**Command**:
```bash
ollama run hf.co/Qwen/QwQ-32B-GGUF:Q4_K_M
```

You can select different quantization levels by replacing `Q4_K_M` with any of the available options: `Q8_0`, `Q6_K`, `Q5_K_M`, `Q5_0`, `Q4_K_M`, `Q4_0`, `Q3_K_M`, or `Q2_K`.

For ModelScope users:
```bash
ollama run modelscope.cn/Qwen/QwQ-32B-GGUF:Q4_K_M
```

Sources: [README.md:105-111]()

#### Llama.cpp

[Llama.cpp](https://github.com/ggerganov/llama.cpp) is another option for running quantized versions of QwQ-32B locally with fine-grained control over generation parameters.

**Command**:
```bash
./llama-cli \
    --model QwQ-32B-GGUF/qwq-32b-q4_k_m.gguf \
    --threads 32 \
    --ctx-size 32768 \
    --seed 1234 \
    --temp 0.6 \
    --min-p 0.0 \
    --top-k 40 \
    --top-p 0.95 \
    -no-cnv \
    --samplers "top_k;top_p;min_p;temperature;" \
    --prompt "<|im_start|>user\nYour prompt here<|im_end|>\n<|im_start|>assistant\n<think>\n"
```

Note the important parameters:
- `--threads`: Adjust based on your CPU core count
- `--ctx-size`: Maximum context window size (32768 tokens)
- Sampling parameters: `--temp 0.6 --min-p 0.0 --top-k 40 --top-p 0.95`
- `--prompt`: Must include the correct chat template with `<think>` tag

Sources: [README.md:113-128]()

## Cloud Deployment

### Alibaba Cloud Model Studio API

For users who prefer not to deploy the model locally, Alibaba Cloud offers QwQ-32B through its Model Studio API service. This option requires no local compute resources but does require an API key.

```mermaid
sequenceDiagram
    participant User as Client Application
    participant API as Alibaba Cloud API
    participant Model as QwQ-32B Model
    
    User->>API: API Request (with API Key)
    API->>Model: Process Query
    Model->>Model: Generate Reasoning (<think>)
    Model->>Model: Generate Answer
    
    alt Stream Mode
        Model-->>API: Stream Reasoning Content
        API-->>User: Stream Reasoning Content
        Model-->>API: Stream Final Answer
        API-->>User: Stream Final Answer
    else Standard Mode
        Model-->>API: Complete Response
        API-->>User: Complete Response
    end
```

**Python Implementation**:
```python
from openai import OpenAI
import os

# Initialize OpenAI-compatible client
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),  # Or hardcode: api_key="sk-xxx"
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# Stream mode implementation
completion = client.chat.completions.create(
    model="qwq-32b",
    messages=[
        {"role": "user", "content": "Your prompt here"}
    ],
    stream=True
)

print("\n" + "=" * 20 + "reasoning content" + "=" * 20 + "\n")

reasoning_content = ""
content = ""
is_answering = False

for chunk in completion:
    if not chunk.choices:
        print("\nUsage:")
        print(chunk.usage)
    else:
        delta = chunk.choices[0].delta
        # Print reasoning content (<think> section)
        if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
            print(delta.reasoning_content, end='', flush=True)
            reasoning_content += delta.reasoning_content
        else:
            if delta.content != "" and is_answering is False:
                print("\n" + "=" * 20 + "content" + "=" * 20 + "\n")
                is_answering = True
            # Print final answer content
            print(delta.content, end='', flush=True)
            content += delta.content
```

The API offers these advantages:
- No local compute requirements
- Access to the full-precision model
- Specialized streaming support for reasoning content
- Usage tracking and metering

Sources: [README.md:132-186]()

## Deployment Configuration Recommendations

### Critical Sampling Parameters

For all deployment methods, the following sampling parameters are strongly recommended to achieve optimal performance with QwQ-32B:

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| Temperature | 0.6 | Controls randomness of outputs |
| Top-p | 0.95 | Nucleus sampling parameter |
| Min-p | 0.0 | Minimum probability filtering |
| Top-k | 40 | Limits vocabulary to top k tokens |
| Repetition Penalty | None | Not recommended for QwQ |
| Greedy Decoding | Never | Will cause endless repetitions |

**Important Warning**: Never use greedy decoding (temperature=0) with QwQ, as it will lead to endless repetitions.

Sources: [README.md:68-79]()

### Memory Requirements by Deployment Method

Each deployment method has different memory requirements:

| Deployment Method | Precision/Quantization | Approximate Memory Required |
|-------------------|------------------------|----------------------------|
| Hugging Face (FP16) | Full Precision | 64+ GB VRAM |
| GGUF (Q8_0) | 8-bit Quantization | 32+ GB RAM/VRAM |
| GGUF (Q4_K_M) | 4-bit Quantization | 16+ GB RAM/VRAM |
| GGUF (Q2_K) | 2-bit Quantization | 8+ GB RAM/VRAM |
| Alibaba Cloud API | N/A (Cloud Service) | Minimal (API Client Only) |

The Q4_K_M quantization is recommended as a good balance between model quality and resource requirements for most users.

Sources: [README.md:103-111](), [README.md:113-128]()

### Long-Context Configuration with YaRN

For inputs exceeding 8,192 tokens, it's recommended to enable YaRN (Yet another RoPE extension) to improve the model's ability to handle long sequences. This applies to the Hugging Face deployment method:

1. Add the following to your model's `config.json`:
```json
{
    "rope_scaling": {
        "factor": 4.0,
        "original_max_position_embeddings": 32768,
        "type": "yarn"
    }
}
```

2. For optimal performance with long contexts, [vLLM](https://github.com/vllm-project/vllm) is recommended as the deployment backend.

**Note**: vLLM currently only supports static YaRN (constant scaling factor), which may impact performance on shorter texts. Only enable YaRN when processing long contexts is specifically required.

Sources: [README.md:84-101]()

## Performance and Resource Trade-offs

When selecting a deployment method, consider these general trade-offs:

1. **Quality vs. Resource Usage**:
   - Full-precision models (Hugging Face, API) provide the highest quality
   - Higher quantization (Q8_0, Q6_K) preserves more model quality
   - Lower quantization (Q4_0, Q3_K_M, Q2_K) reduces resource needs but may degrade outputs

2. **Setup Complexity**:
   - API: Lowest setup complexity (authentication only)
   - Ollama: Moderate setup (install Ollama)
   - Hugging Face/vLLM: Higher setup complexity (Python environment, GPU drivers)
   - Llama.cpp: Highest complexity (compilation, parameter tuning)

3. **Customization**:
   - Hugging Face/vLLM: Most customizable (full Python ecosystem)
   - Llama.cpp: Highly customizable (many runtime parameters)
   - Ollama: Moderate customization
   - API: Least customizable (limited to API parameters)

Sources: [README.md:27-186]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents advanced configuration options for the QwQ-32B model that enable optimal performance across various use cases. These configurations help you fine-tune model behavior, handle long contexts, and standardize outputs for specific tasks. For basic deployment information, see [Deployment Options](#2.2).

## Optimal Sampling Parameters

QwQ-32B requires careful configuration of sampling parameters to generate high-quality outputs and avoid issues like repetition loops. The following parameters are critical for optimal performance:

| Parameter | Recommended Value | Purpose |
|-----------|-------------------|---------|
| Temperature | 0.6 | Controls randomness in generation |
| TopP | 0.95 | Nucleus sampling threshold |
| MinP | 0 | Minimum probability filter |
| TopK | 40 | Limits vocabulary to top K tokens |
| Repetition Penalty | None | Avoids artificially limiting token repetition |

### Important Considerations

- **Never use greedy decoding** (Temperature=0) as it consistently leads to endless repetitions
- TopK can be adjusted between 20-40 to balance rare token filtering and output diversity
- For compatible frameworks, `presence_penalty` (0-2) can reduce repetitions but may occasionally cause language mixing

```mermaid
flowchart TD
    Input["User Input"] --> Sampling["Sampling Process"]
    
    subgraph "Sampling Configuration"
        Temp["Temperature: 0.6\nControls randomness"]
        TopP["TopP: 0.95\nFilters cumulative probability"]
        MinP["MinP: 0\nMinimum token probability"]
        TopK["TopK: 40\nTop token filter"]
    end
    
    Sampling --> Temp
    Sampling --> TopP
    Sampling --> MinP
    Sampling --> TopK
    
    Temp --> Output["Generated Text"]
    TopP --> Output
    MinP --> Output
    TopK --> Output
    
    subgraph "Common Issues"
        Greedy["Greedy Decoding\n(Temperature=0)\nLeads to repetitions"]
        HighTemp["High Temperature\n(>0.8)\nIncreases randomness"]
        LowTemp["Low Temperature\n(<0.4)\nDecreases diversity"]
    end
```

Sources: [README.md:74-78]()

## Long Context Handling with YaRN

For inputs exceeding 8,192 tokens, QwQ-32B supports YaRN (Yet another RoPE extensioN) to effectively handle longer contexts. YaRN modifies the position embedding scaling to improve the model's ability to process long sequences.

### Enabling YaRN

To enable YaRN, add the following configuration to your model's `config.json`:

```json
{
    "rope_scaling": {
        "factor": 4.0,
        "original_max_position_embeddings": 32768,
        "type": "yarn"
    }
}
```

### Deployment Considerations

- YaRN is recommended **only** for inputs exceeding 8,192 tokens
- vLLM currently supports static YaRN, meaning the scaling factor remains constant regardless of input length
- This static implementation may impact performance on shorter texts
- Only enable YaRN when processing long contexts is necessary

```mermaid
flowchart LR
    Input["Input Text"] --> LengthCheck{"Input length\n> 8,192 tokens?"}
    
    LengthCheck -->|Yes| YaRNConfig["Enable YaRN"]
    LengthCheck -->|No| StandardConfig["Standard Configuration"]
    
    YaRNConfig --> Config["config.json modification:\n- factor: 4.0\n- original_max_position_embeddings: 32768\n- type: yarn"]
    Config --> Deployment["Deployment Options"]
    StandardConfig --> Deployment
    
    Deployment --> vLLM["vLLM\n(Static YaRN)"]
    Deployment --> HF["Hugging Face\nTransformers"]
    
    subgraph "Context Length Handling"
        ShortContext["Short Context\n(≤ 8,192 tokens)\nStandard processing"]
        LongContext["Long Context\n(> 8,192 tokens)\nYaRN processing"]
    end
```

Sources: [README.md:86-101]()

## Standardizing Output Format

For benchmarking and consistent results, QwQ-32B outputs can be standardized using specific prompt formatting techniques.

### Task-Specific Format Guidance

| Task Type | Recommended Prompt Addition | Purpose |
|-----------|----------------------------|---------|
| Math Problems | "Please reason step by step, and put your final answer within \boxed{}." | Ensures structured reasoning and clearly marked final answer |
| Multiple-Choice Questions | "Please show your choice in the `answer` field with only the choice letter, e.g.,`\"answer\": \"C\"`." | Standardizes answer format for automated evaluation |

```mermaid
flowchart TD
    Input["User Input"] --> TaskType{"Task Type?"}
    
    TaskType -->|"Math Problem"| MathPrompt["Add to prompt:\n\"Please reason step by step,\nand put your final answer\nwithin \\boxed{}\""]
    TaskType -->|"Multiple Choice"| MCQPrompt["Add to prompt:\n\"Please show your choice in the\n'answer' field with only the\nchoice letter, e.g., 'answer': 'C'\""]
    TaskType -->|"Other Tasks"| GenericPrompt["Standard Prompt"]
    
    MathPrompt --> FormatOutput["Format Output"]
    MCQPrompt --> FormatOutput
    GenericPrompt --> FormatOutput
    
    FormatOutput --> Output["Standardized Response"]
```

Sources: [README.md:82-84]()

## Conversation History Management

For multi-turn conversations with QwQ-32B, proper management of conversation history is essential to maintain model performance.

### Key Guidelines

1. **Exclude Thinking Content**: Historical model outputs should include only the final output part, not the thinking content
2. **Context Preservation**: Maintain relevant conversation context by properly formatting previous turns
3. **Chat Template Application**: Use `apply_chat_template` for automatic conversation formatting

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface Layer"
    participant QwQ as "QwQ-32B Model"
    
    User->>Interface: First message
    Interface->>QwQ: Format with template
    QwQ->>QwQ: Generate thinking content
    QwQ->>QwQ: Generate final answer
    QwQ->>Interface: Complete response
    Interface->>User: Return response
    
    Note over Interface,QwQ: Store only final answer (no <think> content)
    
    User->>Interface: Second message
    Interface->>QwQ: Format with previous answer + new message
    QwQ->>QwQ: Generate thinking content
    QwQ->>QwQ: Generate final answer
    QwQ->>Interface: Complete response
    Interface->>User: Return response
```

Sources: [README.md:79-80]()

## Enforcing Thoughtful Output

QwQ-32B's reasoning capability relies on its distinct thinking phase. Proper configuration ensures this phase is activated correctly.

### Implementation Guidelines

1. **Start with `<think>\n`**: Ensure the model's generated text begins with a thinking tag
2. **Chat Template Usage**: When using `apply_chat_template` with `add_generation_prompt=True`, the thinking tag is automatically handled
3. **Manual Prompting**: For frameworks without automatic template support, manually append `<think>\n` to the assistant's prompt

```mermaid
flowchart TD
    Input["User Input"] --> Framework{"Framework?"}
    
    Framework -->|"Hugging Face\nTransformers"| HF["apply_chat_template\n(add_generation_prompt=True)"]
    Framework -->|"Llama.cpp"| LCPP["Manually append\n<think> to prompt"]
    Framework -->|"Ollama"| Ollama["Manually append\n<think> to prompt"]
    
    HF --> CorrectOutput["Complete Response\nwith Thinking Phase"]
    LCPP --> CorrectOutput
    Ollama --> CorrectOutput
    
    subgraph "Response Structure"
        Thinking["<think>\nReasoning content\n"]
        Answer["Final answer"]
    end
```

Sources: [README.md:70-72]()

## Framework-Specific Configurations

Each deployment framework requires specific configuration approaches to optimize QwQ-32B performance.

### Hugging Face Transformers

For Hugging Face Transformers, ensure:
- Latest version (≥ 4.37.0) that supports Qwen2.5 architecture
- Proper application of the chat template
- Correct sampling parameters setting

### Ollama Configuration

When using Ollama with QwQ-32B-GGUF:
- Select appropriate quantization level (Q8_0 to Q2_K)
- Set proper sampling parameters
- Manually handle the thinking tag if needed

### Llama.cpp Configuration

```bash
./llama-cli \
    --model QwQ-32B-GGUF/qwq-32b-q4_k_m.gguf \
    --threads 32 \
    --ctx-size 32768 \
    --seed 1234 \
    --temp 0.6 \
    --min-p 0.0 \
    --top-k 40 \
    --top-p 0.95 \
    -no-cnv \
    --samplers "top_k;top_p;min_p;temperature;" \
    --prompt "<|im_start|>user\nYour prompt here<|im_end|>\n<|im_start|>assistant\n<think>\n"
```

```mermaid
flowchart LR
    QwQ["QwQ-32B Model"] --> Deploy["Deployment\nFrameworks"]
    
    Deploy --> HF["Hugging Face\nTransformers"]
    Deploy --> GGUF["GGUF Format"]
    Deploy --> API["Alibaba Cloud API"]
    
    GGUF --> Ollama["Ollama"]
    GGUF --> LlamaCPP["Llama.cpp"]
    
    subgraph "Framework-specific Configurations"
        HF_Config["HF Configuration:\n- transformers ≥ 4.37.0\n- apply_chat_template\n- sampling parameters"]
        
        Ollama_Config["Ollama Configuration:\n- Quantization level\n- Temperature=0.6\n- TopP=0.95, TopK=40"]
        
        LlamaCPP_Config["Llama.cpp Configuration:\n- ctx-size=32768\n- temp=0.6\n- top-p=0.95\n- top-k=40\n- manual <think> tag"]
        
        API_Config["API Configuration:\n- Streaming mode\n- Access to reasoning_content"]
    end
    
    HF --> HF_Config
    Ollama --> Ollama_Config
    LlamaCPP --> LlamaCPP_Config
    API --> API_Config
```

Sources: [README.md:98-128]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Endless repetitions | Greedy decoding or improper sampling | Use recommended sampling parameters (Temperature=0.6, TopP=0.95) |
| Poor reasoning | Missing thinking tag | Ensure `<think>\n` is included at start of generation |
| Degraded performance on long texts | YaRN enabled for short inputs | Only enable YaRN for inputs >8,192 tokens |
| Performance issues with vLLM | Static YaRN implementation | Consider alternative deployment for mixed-length inputs |
| Memory errors | Model size and quantization | Use appropriate quantization level for your hardware |

Sources: [README.md:18-101]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



This document provides a comprehensive overview of the evaluation system used to benchmark the QwQ-32B model's performance across various reasoning tasks. For information about the QwQ-32B model itself, see [QwQ-32B Model](#2).

## Purpose and Scope

The QwQ evaluation system is designed to measure the model's capabilities in three key areas:
- Mathematical reasoning (AIME problems)
- Code generation (LiveCodeBench)
- Instruction following (IFEval)

Current benchmark results for QwQ-32B:

| Benchmark | Description | QwQ-32B Score |
|-----------|-------------|---------------|
| AIME24 | American Invitational Mathematics Examination (2024) | 79.5 |
| AIME25 | American Invitational Mathematics Examination (2025) | 69.5 |
| LiveCodeBench 2408-2502 | Code generation benchmark | 63.4 |
| IFEval | Instruction following (Strict Prompt Accuracy) | 83.9 |

Sources: [eval/README.md:3-11]()

## Evaluation System Architecture

The evaluation system follows a two-stage pipeline architecture: inference and scoring.

```mermaid
flowchart TD
    Data["Benchmark Datasets"] --> InferProcess["Inference Process"]
    QwQ["QwQ-32B Model"] --> InferProcess
    InferProcess --> ModelResponses["Model Responses"]
    ModelResponses --> EvalProcess["Evaluation Process"]
    EvalProcess --> Results["Performance Metrics"]
    
    subgraph "Benchmark Datasets"
        AIME24["aime24.jsonl"]
        AIME25["aime25.jsonl"]
        LiveCodeBench["livecodebench_v5.jsonl"]
        IFEval["ifeval.jsonl"]
    end
    
    subgraph "Inference Components"
        vLLM["vLLM Server"]
        SGLang["SGLang Server (Optional)"]
        InferScript["infer_multithread.py"]
    end
    
    subgraph "Evaluation Components"
        EvalScript["eval.py"]
        DataProcessor["process_data.py"]
        TaskEvals["Task-specific Evaluators"]
    end
    
    Data --> AIME24
    Data --> AIME25
    Data --> LiveCodeBench
    Data --> IFEval
    
    InferProcess --> vLLM
    InferProcess --> SGLang
    InferProcess --> InferScript
    
    EvalProcess --> EvalScript
    EvalProcess --> DataProcessor
    EvalProcess --> TaskEvals
```

Sources: [eval/README.md:12-125]()

## System Requirements

The evaluation system has the following requirements:

- Python >= 3.9
- GPU devices with at least 100GB of memory (for bf16 inference with sufficient context length)
- Dependencies installed via requirements.txt

Source: [eval/README.md:14-22]()

## Evaluation Pipeline

The evaluation process consists of three main steps:

### 1. Starting a Model Server

Two options are available for serving the QwQ-32B model:

#### Option A: vLLM Server

```mermaid
sequenceDiagram
    participant User
    participant vLLM as "vLLM Server"
    participant QwQ as "QwQ-32B Model"
    
    User->>vLLM: Start server with tensor parallelism
    vLLM->>QwQ: Load model weights
    vLLM->>User: Server ready (port 8030)
    User->>vLLM: Send inference requests
    vLLM->>QwQ: Process prompt
    QwQ->>vLLM: Generate response
    vLLM->>User: Return response
```

Command to start the vLLM server:

```bash
model_path="Qwen/QwQ-32B" # or path to your local checkpoint
model_name="Qwen/QwQ-32B"
num_gpus=4

python -m vllm.entrypoints.openai.api_server \
    --model $model_path \
    --trust-remote-code \
    --served-model-name $model_name \
    --tensor-parallel-size $num_gpus \
    --enforce-eager \
    --port 8030
```

#### Option B: SGLang Server (Optional)

For faster evaluation with data parallelism:

```bash
python -m sglang_router.launch_server --model-path Qwen/QwQ-32B --dp-size 4 --host=0.0.0.0 --port=30000
```

Sources: [eval/README.md:24-50]()

### 2. Running Inference

The `infer_multithread.py` script generates model responses for each benchmark dataset:

```mermaid
flowchart LR
    Server["Model Server\n(vLLM/SGLang)"] --- InferScript["infer_multithread.py"]
    
    subgraph "Input Datasets"
        AIME24In["aime24.jsonl"]
        AIME25In["aime25.jsonl"]
        CodeIn["livecodebench_v5.jsonl"]
        IFEvalIn["ifeval.jsonl"]
    end
    
    subgraph "Output Responses"
        AIME24Out["aime24_bz64.jsonl"]
        AIME25Out["aime25_bz64.jsonl"]
        CodeOut["livecodebench_v5_bz8.jsonl"]
        IFEvalOut["ifeval_bz1.jsonl"]
    end
    
    AIME24In --> InferScript
    AIME25In --> InferScript
    CodeIn --> InferScript
    IFEvalIn --> InferScript
    
    InferScript --> AIME24Out
    InferScript --> AIME25Out
    InferScript --> CodeOut
    InferScript --> IFEvalOut
```

Example commands:

```bash
# AIME24 (repeated sampling 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime24.jsonl" --output_file "./output/aime24_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"

# AIME25 (repeated sampling 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime25.jsonl" --output_file "./output/aime25_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"

# LiveCodeBench (repeated sampling 8 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/livecodebench_v5.jsonl" --output_file "./output/livecodebench_v5_bz8.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 8

# IFEval (single sample)
python ./generate_api_answers/infer_multithread.py --input_file "./data/ifeval.jsonl" --output_file "./output/ifeval_bz1.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 1
```

#### Key Parameters

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `--base_url` | Base URL of the model server | Example: "http://127.0.0.1:8030/v1" |
| `--model_name` | Model name | Must match server configuration |
| `--n_samples` | Samples per prompt | AIME: 64, LiveCodeBench: 8, IFEval: 1 |
| `--input_file` | Input dataset path | JSONL format |
| `--output_file` | Output file path | Responses stored in `gen` field |
| `--max_workers` | Maximum concurrent threads | Controls resource usage |

#### Sampling Parameters

All evaluations use: `top_p=0.95`, `temperature=0.6`, `top_k=40`, `max_tokens=32768`

Sources: [eval/README.md:52-93]()

### 3. Scoring Results

The `eval.py` script evaluates model responses against benchmark-specific criteria:

```mermaid
flowchart LR
    InferResults["Inference Results"] --> EvalScript["eval.py"]
    EvalScript --> TaskEvals["Task-specific Evaluators"]
    TaskEvals --> Results["Evaluation Results (.txt)"]
    
    subgraph "Input Files"
        AIME24In["aime24_bz64.jsonl"]
        AIME25In["aime25_bz64.jsonl"]
        CodeIn["livecodebench_v5_bz8.jsonl"]
        IFEvalIn["ifeval_bz1.jsonl"]
    end
    
    subgraph "Tasks"
        AIME24Task["math_opensource/aime24"]
        AIME25Task["math_opensource/aime25"]
        CodeTask["livecodebench"]
        IFEvalTask["ifeval"]
    end
    
    AIME24In --> EvalScript
    AIME25In --> EvalScript
    CodeIn --> EvalScript
    IFEvalIn --> EvalScript
    
    EvalScript --> AIME24Task
    EvalScript --> AIME25Task
    EvalScript --> CodeTask
    EvalScript --> IFEvalTask
```

Example commands:

```bash
# Score AIME24
python ./eval/eval.py --input_path ./output/aime24_bz64.jsonl --cache_path ./eval_res/aime24_bz64.jsonl --task_name "math_opensource/aime24" > ./eval_res/aime24_bz64_res_result.txt

# Score AIME25
python ./eval/eval.py --input_path ./output/aime25_bz64.jsonl --cache_path ./eval_res/aime25_bz64.jsonl --task_name "math_opensource/aime25" > ./eval_res/aime25_bz64_res_result.txt

# Prepare LiveCodeBench test cases
python ./data/process_data.py

# Score LiveCodeBench (note: can take >4 hours)
python ./eval/eval.py --input_path ./output/livecodebench_v5_bz8.jsonl --cache_path ./eval_res/livecodebench_v5_bz8.jsonl --task_name "livecodebench" > ./eval_res/livecodebench_v5_bz8_res_result.txt

# Score IFEval
python ./eval/eval.py --input_path ./output/ifeval_bz1.jsonl --cache_path ./eval_res/ifeval_bz1.jsonl --task_name "ifeval" > ./eval_res/ifeval_bz1_res_result.txt
```

#### Key Parameters

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `--input_path` | Path to inference results | JSONL with model responses in `gen` field |
| `--cache_path` | Cache directory path | For storing temporary evaluation files |
| `--task_name` | Task identifier | Must be one of the supported task names |

Sources: [eval/README.md:94-125]()

## Benchmark Details

### Mathematical Reasoning (AIME)

The American Invitational Mathematics Examination (AIME) benchmarks test the model's ability to solve complex mathematical problems requiring multi-step reasoning.

- **AIME24**: 15 problems from the 2024 examination
- **AIME25**: 15 problems from the 2025 examination
- **Evaluation method**: Exact answer matching
- **Score interpretation**: Number of correctly solved problems (out of 15)

### Code Generation (LiveCodeBench)

LiveCodeBench evaluates the model's ability to generate functional code based on problem descriptions.

- **Version**: LiveCodeBench 2408-2502
- **Evaluation method**: Automated execution against test cases
- **Score interpretation**: Percentage of passed test cases across problems

### Instruction Following (IFEval)

IFEval measures how precisely the model follows specific instructions.

- **Metric**: Strict Prompt Accuracy
- **Evaluation method**: Checks whether the model's response precisely matches expected format/content
- **Score interpretation**: Percentage of instructions correctly followed

Sources: [eval/README.md:3-11](), [eval/README.md:94-125]()

## Practical Considerations

### Time Requirements

- **AIME evaluations**: With 64 samples per problem, can take several hours
- **LiveCodeBench**: With 8 samples per problem, can take 8+ hours
- **Code evaluation**: Running all test cases can take 4+ hours
- **IFEval**: With 1 sample per problem, runs relatively quickly

### Resuming Interrupted Processes

If an inference run is interrupted, simply rerun the same command. The script automatically reads the previous output file and processes any prompts that haven't completed the required number of samples.

### Resource Management

- Adjust `tensor_parallel_size` (vLLM) or `dp_size` (SGLang) based on available GPU resources
- Use `--max_workers` parameter in `infer_multithread.py` to control concurrent threads
- For large evaluations, consider using SGLang with data parallelism for faster processing

Sources: [eval/README.md:52-93]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



This document explains how to set up the evaluation environment for the QwQ-32B model. It covers system requirements, dependency installation, server setup, and environment preparation for running the QwQ evaluation pipeline. For information about executing evaluations after setup, see [Running Evaluations](#3.2).

## System Requirements

To properly evaluate the QwQ-32B model, your system must meet the following requirements:

- Python >= 3.9
- GPU devices with at least 100GB combined memory (for bf16 inference with sufficient context length)
- Sufficient storage space for model weights and evaluation datasets

Sources: [eval/README.md:14-16]()

## Installation Process Overview

The setup process consists of several sequential steps that prepare your environment for QwQ model evaluation.

```mermaid
flowchart TD
    R["Dependencies Installation"] --> V["vLLM Server Setup"]
    V --> S["SGLang Server Setup (Optional)"]
    S --> D["Directory Structure Preparation"]
    
    subgraph "Setup Process"
        R
        V
        S
        D
    end
```

### 1. Install Dependencies

First, install all required dependencies using pip:

```
pip install -r requirements.txt
```

This installs vLLM for model serving, SGLang (optional) for data parallelism, and other evaluation-specific dependencies.

Sources: [eval/README.md:18-22]()

### 2. vLLM Server Setup

The evaluation system relies on vLLM for efficient inference. Before running evaluations, you need to start a vLLM server that exposes the QwQ-32B model through an OpenAI-compatible API.

The server can be started using the command specified in [eval/README.md:24-40](). Key parameters include:

- `model_path`: Path to the QwQ-32B model (Hugging Face repo or local checkpoint)
- `served-model-name`: Name to identify the model in API calls
- `tensor-parallel-size`: Number of GPUs to use for tensor parallelism
- `port`: Port number for the vLLM API server (default: 8030)

You should adjust the `tensor-parallel-size` parameter based on your available GPU devices.

Sources: [eval/README.md:24-41]()

### 3. SGLang Server Setup (Optional)

For faster evaluation with data parallelism, you can optionally use SGLang. This is particularly useful for large-scale evaluations that could take days to complete.

The SGLang router can be started using the command in [eval/README.md:42-50](). Key parameters include:

- `model-path`: Path to the QwQ-32B model
- `dp-size`: Data parallelism size (number of parallel workers)
- `port`: Port number for the SGLang router (default: 30000)

Adjust the `dp-size` parameter according to your available devices and update the port number in subsequent commands if needed.

Sources: [eval/README.md:42-50]()

### 4. Directory Structure Preparation

Before running evaluations, create the necessary directories to store outputs and results:

```
mkdir -p output
mkdir -p eval_res
```

These directories will store model responses and evaluation results, respectively.

Sources: [eval/README.md:57-58](), [eval/README.md:99-100]()

## Evaluation System Architecture

The following diagram illustrates the components of the QwQ evaluation system and how they interact:

```mermaid
flowchart TD
    Model["QwQ-32B Model"] --> |"Loaded by"| VLLMServer["vLLM Server"]
    Model --> |"Optionally loaded by"| SGLangRouter["SGLang Router"]
    
    VLLMServer --> |"Exposes"| VLLMAPI["OpenAI-compatible API\n(Port 8030)"]
    SGLangRouter --> |"Exposes"| SGLangAPI["Router API\n(Port 30000)"]
    
    VLLMAPI --> |"Used by"| InferScript["infer_multithread.py"]
    SGLangAPI --> |"Used by"| InferScript
    
    TestData["Test Datasets\n(data/*.jsonl)"] --> |"Input for"| InferScript
    InferScript --> |"Produces"| OutputFiles["Model Responses\n(output/*.jsonl)"]
    OutputFiles --> |"Input for"| EvalScript["eval.py"]
    
    EvalScript --> |"May call"| ProcessData["process_data.py"]
    ProcessData --> |"Downloads test cases"| TestCases["Test Cases"]
    
    EvalScript --> |"Produces"| EvalResults["Evaluation Results\n(eval_res/*.txt)"]
    
    subgraph "Model Serving Layer"
        VLLMServer
        SGLangRouter
        VLLMAPI
        SGLangAPI
    end
    
    subgraph "Inference Layer"
        InferScript
        TestData
        OutputFiles
    end
    
    subgraph "Evaluation Layer"
        EvalScript
        ProcessData
        TestCases
        EvalResults
    end
```

Sources: [eval/README.md:24-40](), [eval/README.md:42-50](), [eval/README.md:52-70](), [eval/README.md:94-111]()

## Evaluation Components

The QwQ evaluation system consists of several interrelated components:

```mermaid
flowchart TD
    Root["Evaluation Root Directory"] --> Data["data/"]
    Root --> Output["output/"]
    Root --> EvalRes["eval_res/"]
    Root --> GenAPI["generate_api_answers/"]
    Root --> Eval["eval/"]
    
    Data --> AIME24["aime24.jsonl"]
    Data --> AIME25["aime25.jsonl"]
    Data --> LiveCodeBench["livecodebench_v5.jsonl"]
    Data --> IFEval["ifeval.jsonl"]
    Data --> ProcessData["process_data.py"]
    
    GenAPI --> InferMT["infer_multithread.py"]
    
    Eval --> EvalScript["eval.py"]
    Eval --> IFEvalScript["ifeval.py"]
    Eval --> IFEvalUtils["ifeval_utils/"]
    
    Output --> ResponseFiles["Model Response Files\n(*.jsonl)"]
    EvalRes --> ResultFiles["Evaluation Result Files\n(*.txt, *.jsonl)"]
```

Sources: [eval/README.md:59-69](), [eval/README.md:98-110]()

## Evaluation Datasets

The evaluation system uses several benchmark datasets in JSONL format:

| Dataset | File Path | Description | Recommended Samples |
|---------|-----------|-------------|---------------------|
| AIME24 | `data/aime24.jsonl` | Mathematics problems from AIME 2024 | 64 |
| AIME25 | `data/aime25.jsonl` | Mathematics problems from AIME 2025 | 64 |
| LiveCodeBench | `data/livecodebench_v5.jsonl` | Code generation problems | 8 |
| IFEval | `data/ifeval.jsonl` | Instruction following evaluation | 1 |

Sources: [eval/README.md:60-69](), [eval/README.md:79-81]()

## Configuration Options

When setting up the evaluation environment, several configuration parameters can be adjusted based on your hardware and requirements:

| Component | Parameter | Default Value | Description |
|-----------|-----------|---------------|-------------|
| vLLM Server | `tensor-parallel-size` | 4 | Number of GPUs for tensor parallelism |
| vLLM Server | `port` | 8030 | API server port |
| SGLang Router | `dp-size` | 4 | Number of parallel workers |
| SGLang Router | `port` | 30000 | Router API port |
| Inference | `max_workers` | - | Maximum number of concurrent threads |
| Sampling | `temperature` | 0.6 | Sampling temperature |
| Sampling | `top_p` | 0.95 | Top-p sampling parameter |
| Sampling | `top_k` | 40 | Top-k sampling parameter |
| Sampling | `max_tokens` | 32768 | Maximum output tokens |

Sources: [eval/README.md:33-41](), [eval/README.md:47-50](), [eval/README.md:84-85](), [eval/README.md:86-88]()

## Next Steps

After completing the setup and installation process, you can proceed to [Running Evaluations](#3.2) to execute the evaluation pipeline and measure the performance of the QwQ-32B model on various benchmarks.

Sources: [eval/README.md:52-54](), [eval/README.md:94-111]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/eval/eval.py](eval/eval/eval.py)

</details>



This document details the process of executing evaluations on the QwQ-32B model using the provided evaluation pipeline. It covers the complete workflow from setting up the evaluation environment to running inference and scoring the results. For information about setting up the evaluation environment and its dependencies, see [Setup and Installation](#3.1).

## Evaluation Workflow Overview

The evaluation process consists of three main stages: setting up a model server, running inference across benchmark datasets, and scoring the results.

```mermaid
flowchart TD
    subgraph "1. Server Setup"
        Setup["Set up vLLM Server"] --> StartServer["Launch inference endpoint"]
        Setup --> OptionalSGLang["Optional: Setup SGLang for acceleration"]
    end
    
    subgraph "2. Inference"
        StartServer --> RunInference["Run inference_multithread.py"]
        OptionalSGLang --> RunInference
        RunInference --> AIME["Process AIME datasets"]
        RunInference --> CodeBench["Process LiveCodeBench"]
        RunInference --> IFEval["Process IFEval"]
    end
    
    subgraph "3. Scoring"
        AIME --> ScoreMath["Score math problems"]
        CodeBench --> ScoreCode["Score code solutions"]
        IFEval --> ScoreIF["Score instruction following"]
        ScoreMath --> Results["Evaluation results"]
        ScoreCode --> Results
        ScoreIF --> Results
    end
    
    Results --> FinalMetrics["Final metrics:\n- AIME accuracy\n- LiveCodeBench Pass@1\n- IFEval Prompt Accuracy"]
```

Sources: [eval/README.md:11-14](), [eval/README.md:94-111]()

## Starting the Model Server

Before running evaluations, you need to start a vLLM server to handle inference requests. This server will load the QwQ-32B model and expose an API endpoint.

### vLLM Server Setup

The vLLM server requires significant GPU resources (at least 100GB of GPU memory for bf16 inference with adequate context length).

```bash
model_path="Qwen/QwQ-32B" # or path to your local checkpoint
model_name="Qwen/QwQ-32B"
num_gpus=4

python -m vllm.entrypoints.openai.api_server \
    --model $model_path \
    --trust-remote-code \
    --served-model-name $model_name \
    --tensor-parallel-size $num_gpus \
    --enforce-eager \
    --port 8030
```

The `--tensor-parallel-size` parameter should be adjusted based on your available GPU resources.

Sources: [eval/README.md:24-41]()

### Optional: SGLang Server for Acceleration

For lengthy evaluations that might take days to complete, you can use SGLang with data parallelism to accelerate the evaluation process:

```bash
python -m sglang_router.launch_server --model-path Qwen/QwQ-32B --dp-size 4 --host=0.0.0.0 --port=30000
```

Adjust the `dp_size` parameter based on your available devices, and make sure to update the port in subsequent inference commands.

Sources: [eval/README.md:42-50]()

## Running Inference

Once the vLLM server is running, you can use the inference script to generate responses for different benchmark datasets.

```mermaid
flowchart LR
    subgraph "Inference Process"
        infer["infer_multithread.py"] --> vLLM["vLLM API Server"]
        vLLM --> QwQ["QwQ-32B Model"]
        QwQ --> Responses["Generated Responses"]
        Responses --> OutputFiles["Output JSONL Files"]
    end
    
    subgraph "Input Datasets"
        AIME24["aime24.jsonl"]
        AIME25["aime25.jsonl"]
        LiveCodeBench["livecodebench_v5.jsonl"]
        IFEval["ifeval.jsonl"]
    end
    
    AIME24 --> infer
    AIME25 --> infer
    LiveCodeBench --> infer
    IFEval --> infer
```

Sources: [eval/README.md:52-56]()

### Inference Commands

First, create an output directory to store the results:

```bash
mkdir -p output
```

Then run the appropriate inference command for each dataset:

#### AIME24 (Repeated sampling 64 times)

```bash
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime24.jsonl" --output_file "./output/aime24_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"
```

#### AIME25 (Repeated sampling 64 times)

```bash
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime25.jsonl" --output_file "./output/aime25_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"
```

#### LiveCodeBench (Repeated sampling 8 times)

```bash
python ./generate_api_answers/infer_multithread.py --input_file "./data/livecodebench_v5.jsonl" --output_file "./output/livecodebench_v5_bz8.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 8
```

#### IFEval (Single sample)

```bash
python ./generate_api_answers/infer_multithread.py --input_file "./data/ifeval.jsonl" --output_file "./output/ifeval_bz1.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 1
```

Note: Repeated sampling helps reduce evaluation variance but significantly increases completion time.

Sources: [eval/README.md:57-72]()

### Inference Parameters

The `infer_multithread.py` script accepts several key parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--base_url` | Base URL of the vLLM service | `http://127.0.0.1:8030/v1` |
| `--model_name` | Model name (must match server setup) | `Qwen/QwQ-32B` |
| `--n_samples` | Number of samples per prompt | 64 (AIME), 8 (CodeBench), 1 (IFEval) |
| `--input_file` | Input data file path | `./data/aime24.jsonl` |
| `--output_file` | Output result file path | `./output/aime24_bz64.jsonl` |
| `--max_workers` | Maximum concurrent threads | Optional, controls speed |

Sources: [eval/README.md:74-84]()

### Sampling Configuration

The inference script uses the following default sampling parameters:

- `top_p=0.95`
- `temperature=0.6`
- `top_k=40`
- `max_tokens=32768`

Sources: [eval/README.md:86-88]()

### Resuming Interrupted Inference

If the inference process is interrupted, you can simply rerun the same command to resume. The script automatically reads the previous output file and processes any remaining prompts.

Sources: [eval/README.md:90-92]()

## Scoring the Results

After completing the inference phase, you can score the model's responses using the evaluation script.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        eval["eval.py"] --> Parser["Parse responses"]
        Parser --> Process["Extract post-think content"]
        Process --> TaskSelect["Select task evaluator"]
        
        TaskSelect --> MathEval["Math problem evaluator"]
        TaskSelect --> CodeEval["Code execution evaluator"]
        TaskSelect --> IFEval["Instruction following evaluator"]
        
        MathEval --> Results["Evaluation results"]
        CodeEval --> Results
        IFEval --> Results
    end
    
    subgraph "Input Files"
        AIME24["aime24_bz64.jsonl"]
        AIME25["aime25_bz64.jsonl"]
        CodeBench["livecodebench_v5_bz8.jsonl"]
        IFInst["ifeval_bz1.jsonl"]
    end
    
    AIME24 --> eval
    AIME25 --> eval
    CodeBench --> eval
    IFInst --> eval
```

Sources: [eval/eval/eval.py:1-46]()

### Creating Results Directory

First, create a directory to store the evaluation results:

```bash
mkdir -p eval_res
```

### Running Evaluation Commands

#### AIME24 Evaluation

```bash
python ./eval/eval.py --input_path ./output/aime24_bz64.jsonl --cache_path ./eval_res/aime24_bz64.jsonl --task_name "math_opensource/aime24" > ./eval_res/aime24_bz64_res_result.txt
```

#### AIME25 Evaluation

```bash
python ./eval/eval.py --input_path ./output/aime25_bz64.jsonl --cache_path ./eval_res/aime25_bz64.jsonl --task_name "math_opensource/aime25" > ./eval_res/aime25_bz64_res_result.txt
```

#### LiveCodeBench Evaluation

For LiveCodeBench evaluation, you first need to download all test cases:

```bash
python ./data/process_data.py
python ./eval/eval.py --input_path ./output/livecodebench_v5_bz8.jsonl --cache_path ./eval_res/livecodebench_v5_bz8.jsonl --task_name "livecodebench" > ./eval_res/livecodebench_v5_bz8_res_result.txt
```

Note: Running all code test cases can be very slow, potentially taking more than 4 hours.

#### IFEval Evaluation

```bash
python ./eval/eval.py --input_path ./output/ifeval_bz1.jsonl --cache_path ./eval_res/ifeval_bz1.jsonl --task_name "ifeval" > ./eval_res/ifeval_bz1_res_result.txt
```

Sources: [eval/README.md:94-111]()

### Evaluation Parameters

The `eval.py` script accepts the following parameters:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `--input_path` | Path to JSONL file with model responses | Yes |
| `--cache_path` | Path for temporary evaluation files | Yes |
| `--task_name` | Task name (see supported tasks below) | Yes |

The input file must:
- Be in JSONL format
- Contain `prompt` and corresponding fields
- Have model responses stored in the `gen` field

Sources: [eval/README.md:113-124](), [eval/eval/eval.py:17-21]()

### Supported Task Names

The evaluation script supports the following task names:

- `math_opensource/aime24`: AIME24 math problems
- `math_opensource/aime25`: AIME25 math problems
- `livecodebench`: LiveCodeBench code generation evaluation
- `ifeval`: Instruction Following evaluation

Sources: [eval/README.md:120-124](), [eval/eval/eval.py:17-21]()

## Post-Processing of Model Responses

The evaluation script automatically extracts the final answer from the model's response by removing the reasoning phase content. This is done by splitting the text at the `</think>` tag and taking the content after it.

```mermaid
flowchart LR
    FullResponse["Full Model Response"]
    FullResponse --> Split["Split at &lt;/think&gt;"]
    Split --> Reasoning["Reasoning Phase\n&lt;think&gt;...&lt;/think&gt;"]
    Split --> Answer["Final Answer\nUsed for evaluation"]
```

Sources: [eval/eval/eval.py:10-15](), [eval/eval/eval.py:28-30]()

## Expected Results

If your evaluation runs successfully, you should obtain results comparable to the benchmark scores reported for QwQ-32B:

| Dataset | Expected Score |
|---------|---------------|
| AIME24 | 79.5 |
| AIME25 | 69.5 |
| LiveCodeBench 2408-2502 | 63.4 |
| IFEval (Strict Prompt Acc) | 83.9 |

Sources: [eval/README.md:5-10]()

## Troubleshooting

If you encounter issues during the evaluation process, consider the following:

1. **Memory Issues**: Ensure you have sufficient GPU memory available (at least 100GB recommended).
2. **Interrupted Inference**: Simply rerun the same command to resume from where it left off.
3. **Task Name Errors**: Make sure you're using one of the supported task names.
4. **Long-Running Evaluations**: For code evaluations especially, expect long processing times. Use SGLang for acceleration if needed.

---

# Page: Math Problem Evaluation

# Math Problem Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/data/aime24.jsonl](eval/data/aime24.jsonl)
- [eval/data/aime25.jsonl](eval/data/aime25.jsonl)

</details>



This document explains how the QwQ evaluation system assesses the mathematical reasoning capabilities of the QwQ-32B language model using the American Invitational Mathematics Examination (AIME) datasets. For information about code generation evaluation, see [Code Generation Evaluation](#3.4), and for instruction following evaluation, see [Instruction Following Evaluation](#3.5).

## Overview of Math Evaluation in QwQ

The QwQ evaluation system uses two AIME datasets (AIME24 and AIME25) to benchmark the model's performance on complex mathematical problems requiring deep reasoning capabilities. These evaluations test the model's ability to work through multi-step mathematical reasoning and arrive at precise numerical answers.

```mermaid
flowchart TD
    subgraph "Math Evaluation Pipeline"
        MathData["Math Datasets"]
        InferenceProcess["Inference Process"]
        ScoringProcess["Scoring Process"]
        Results["Evaluation Results"]
    
        MathData --> |"AIME Problems"| InferenceProcess
        InferenceProcess --> |"Model Responses"| ScoringProcess
        ScoringProcess --> |"Numerical Scores"| Results
    end
    
    MathData --> AIME24["AIME24 Dataset\n30 problems"]
    MathData --> AIME25["AIME25 Dataset\n30 problems"]
    
    InferenceProcess --> vLLM["vLLM Server"]
    InferenceProcess --> InferScript["infer_multithread.py"]
    
    ScoringProcess --> EvalScript["eval.py"]
    ScoringProcess --> TaskSpecific["math_opensource/aime*\nEvaluator"]
    
    Results --> AIME24Score["AIME24 Score: 79.5"]
    Results --> AIME25Score["AIME25 Score: 69.5"]
```

Sources: [eval/README.md:5-10]()

## AIME Dataset Structure

The AIME (American Invitational Mathematics Examination) is a prestigious mathematics competition known for challenging problems that require creative thinking and deep mathematical understanding. The QwQ evaluation system uses two AIME datasets:

1. **AIME24**: Contains 30 mathematical problems from a specific AIME test
2. **AIME25**: Contains 30 mathematical problems from another AIME test

Each problem in the datasets is stored in JSONL format with the following structure:

```
{
  "prompt": "[Mathematical problem text] Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": [numerical value]
}
```

### Example Problem Structure

The problems require complex mathematical reasoning across various topics including algebra, geometry, number theory, and combinatorics. Each problem is designed to have a single numerical answer.

| Field | Description | Example |
|-------|-------------|---------|
| `prompt` | The mathematical problem text followed by instructions to reason step by step and provide the answer within `\boxed{}` | "Every morning Aya goes for a $9$-kilometer-long walk... Please reason step by step, and put your final answer within \boxed{}." |
| `answer` | The expected numerical answer | 204 |

Sources: [eval/data/aime24.jsonl:1-2](), [eval/data/aime25.jsonl:1-2]()

## Evaluation Process

The evaluation of QwQ-32B on mathematical problems follows a systematic process that involves model inference and answer extraction.

```mermaid
sequenceDiagram
    participant Dataset as "AIME Datasets"
    participant Server as "vLLM Server"
    participant Inference as "infer_multithread.py"
    participant Evaluator as "eval.py"
    participant Results as "Evaluation Results"
    
    Note over Dataset, Results: Math Evaluation Workflow
    
    Dataset->>Server: Load AIME problems
    Server->>Server: Initialize QwQ-32B model
    Dataset->>Inference: Pass problems
    Inference->>Server: Request 64 samples per problem
    Server->>Inference: Return generated solutions
    Inference->>Evaluator: Pass solutions in JSONL format
    Evaluator->>Evaluator: Extract answers from boxed expressions
    Evaluator->>Evaluator: Score against reference answers
    Evaluator->>Results: Report final scores
```

Sources: [eval/README.md:52-91]()

### Inference Setup

Before running the evaluation, a vLLM server must be started to serve the QwQ-32B model:

```bash
python -m vllm.entrypoints.openai.api_server \
    --model Qwen/QwQ-32B \
    --trust-remote-code \
    --served-model-name Qwen/QwQ-32B \
    --tensor-parallel-size 4 \
    --enforce-eager \
    --port 8030
```

The evaluation process requires significant GPU resources - at least 100GB of memory across all devices for bf16 inference with sufficient context length.

Sources: [eval/README.md:16-41]()

### Sampling Strategy

For math problems, the evaluation system employs a **repeated sampling strategy** to reduce variance:

- Each AIME problem is sampled 64 times
- This approach helps account for the probabilistic nature of language model outputs
- Each sample is independently scored, and the final performance is aggregated

This repeated sampling strategy significantly enhances reliability but requires substantial computational resources and time (8+ hours depending on hardware).

The sampling uses the following parameters:
- `top_p=0.95`
- `temperature=0.6`
- `top_k=40`
- `max_tokens=32768`

Sources: [eval/README.md:72-88]()

## Running Math Evaluations

The evaluation process consists of two main steps: inference and scoring.

### Step 1: Generate Responses

After starting the vLLM server, run the inference script to generate responses:

```bash
# AIME24 (repeated sample 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime24.jsonl" --output_file "./output/aime24_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"

# AIME25 (repeated sample 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime25.jsonl" --output_file "./output/aime25_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"
```

The `infer_multithread.py` script handles:
- Loading problems from the input file
- Sending requests to the vLLM server
- Collecting and storing responses
- Managing parallel processing with multiple threads

When using the `--n_samples 64` parameter, the script generates 64 responses for each problem, allowing for a more robust evaluation.

Sources: [eval/README.md:59-63]()

### Step 2: Score Responses

After completing the inference, use the following commands for scoring:

```bash
python ./eval/eval.py --input_path ./output/aime24_bz64.jsonl --cache_path ./eval_res/aime24_bz64.jsonl --task_name "math_opensource/aime24" > ./eval_res/aime24_bz64_res_result.txt

python ./eval/eval.py --input_path ./output/aime25_bz64.jsonl --cache_path ./eval_res/aime25_bz64.jsonl --task_name "math_opensource/aime25" > ./eval_res/aime25_bz64_res_result.txt
```

The scoring process:
1. Loads model responses from the specified input file
2. Uses the task-specific evaluator (`math_opensource/aime24` or `math_opensource/aime25`)
3. Extracts numerical answers from the model's responses using the boxed expressions
4. Compares the extracted answers with the reference answers
5. Computes the final score and outputs it to the specified file

Sources: [eval/README.md:96-104]()

## Answer Extraction and Scoring

```mermaid
flowchart LR
    ModelOutput["Model Output\nwith Reasoning"] --> Extraction["Answer Extraction\n(from \\boxed{})"]
    Extraction --> Validation["Numerical\nValidation"]
    Validation --> Comparison["Comparison with\nReference Answer"]
    Comparison --> |"Match"| Score["Increment Score"]
    Comparison --> |"No Match"| NoScore["No Points"]
    
    subgraph "Scoring Process"
        Extraction
        Validation
        Comparison
        Score
        NoScore
    end
```

The evaluation system extracts answers from the model's responses by looking for content within the `\boxed{}` LaTeX expression. This approach encourages the model to:

1. Perform step-by-step reasoning to solve the problem
2. Clearly indicate its final answer in the boxed expression
3. Provide a single numerical result that can be automatically evaluated

### Scoring Methodology

The scoring works as follows:
- For each problem, the system checks if the extracted answer matches the reference answer
- A correct answer receives 1 point, incorrect answers receive 0 points
- The final score is the sum of correct answers across all problems
- For repeated sampling (64 samples per problem), the system counts the best performance across all samples

Sources: [eval/README.md:96-125]()

## Current Performance

QwQ-32B demonstrates strong mathematical reasoning capabilities on these challenging datasets:

| Dataset | QwQ-32B Score |
|---------|---------------|
| AIME24  | 79.5          |
| AIME25  | 69.5          |

These scores reflect the model's ability to solve complex mathematical problems requiring multi-step reasoning and precise numerical answers.

Sources: [eval/README.md:5-10]()

## Implementation Details

The math evaluation system integrates with the broader evaluation framework through specific task evaluators for AIME datasets. The task names `math_opensource/aime24` and `math_opensource/aime25` are used to invoke the appropriate evaluators that understand the format of these mathematical problems and how to extract and validate answers.

When running evaluations, the system produces detailed logs capturing:
- Problem-by-problem performance
- Answer extraction details
- Overall scores

The results are stored in text files (e.g., `./eval_res/aime24_bz64_res_result.txt`) for further analysis and reporting.

Sources: [eval/README.md:96-125]()

---

# Page: Code Generation Evaluation

# Code Generation Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/data/livecodebench_v5.jsonl](eval/data/livecodebench_v5.jsonl)
- [eval/data/process_data.py](eval/data/process_data.py)

</details>



This page describes how QwQ-32B is evaluated on code generation tasks using the LiveCodeBench dataset. It covers the evaluation process, dataset details, and how to reproduce the evaluation results.

## Overview

The code generation evaluation system assesses QwQ-32B's ability to solve programming problems across different difficulty levels. The evaluation uses LiveCodeBench v5, which contains problems from competitive programming platforms like AtCoder and LeetCode.

QwQ-32B achieves a score of 63.4 on the LiveCodeBench 2408-2502 benchmark, demonstrating its strong code generation capabilities.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        Dataset["LiveCodeBench Dataset"] --> Preprocessing["Data Preprocessing"]
        Preprocessing --> ModelInference["QwQ-32B Inference"]
        ModelInference --> CodeEvaluation["Code Evaluation"]
        CodeEvaluation --> Results["Performance Metrics"]
    end

    subgraph "Dataset Components"
        Problem["Problem Description"] --> |"Contains"| TestCases["Public/Private Test Cases"]
        Problem --> |"Contains"| StarterCode["Starter Code (Optional)"]
        Problem --> |"Contains"| Constraints["Constraints"]
    end

    ModelInference --> |"Generates"| Solutions["Python Solutions"]
    TestCases --> |"Validates"| CodeEvaluation
```

Sources: [eval/README.md:1-125](), [eval/data/process_data.py:1-201]()

## Evaluation Setup

### Requirements

Before running the code generation evaluation, ensure you have:

- Python ≥ 3.9
- GPU devices with at least 100GB of memory (for bf16 inference)
- Installed dependencies from requirements.txt

### Evaluation Process

The evaluation consists of three main steps:

1. **Start vLLM Server**: Launch a vLLM server that hosts the QwQ-32B model
2. **Run Inference**: Generate solutions for coding problems using the model
3. **Score Results**: Evaluate the generated code against test cases

```mermaid
sequenceDiagram
    participant User
    participant Server as "vLLM Server"
    participant Inference as "infer_multithread.py"
    participant Evaluator as "eval.py"
    participant TestRunner as "Code Test Runner"
    
    User->>Server: Start server with QwQ-32B
    User->>Inference: Run inference on LiveCodeBench
    Inference->>Server: Send coding problems
    Server->>Inference: Return generated solutions
    Inference->>User: Save solutions to output file
    User->>Evaluator: Run evaluation script
    Evaluator->>TestRunner: Execute code against test cases
    TestRunner->>Evaluator: Return test results
    Evaluator->>User: Output final scores
```

Sources: [eval/README.md:12-42]()

## LiveCodeBench Dataset

The LiveCodeBench v5 dataset contains programming problems from competitive coding platforms. Each problem includes:

- Problem description and constraints
- Input/output format specifications
- Sample test cases
- Private test cases for evaluation
- Optional starter code for certain problems

### Problem Types

The dataset includes two main types of problems:

1. **STDIN Problems**: Solutions read from standard input and write to standard output
2. **Functional Problems**: Solutions implement specific functions with defined signatures

### Dataset Structure

The dataset is processed and represented using the following classes:

- `CodeGenerationProblem`: Main class representing a coding problem
- `Test`: Class for test cases with input, output, and test type
- `Platform`, `Difficulty`, `TestType`: Enums for categorizing problems

Sources: [eval/data/process_data.py:15-113](), [eval/data/livecodebench_v5.jsonl:1-10]()

## Running Code Generation Evaluation

To reproduce the code generation evaluation for QwQ-32B:

### Step 1: Start vLLM Server

```bash
model_path="Qwen/QwQ-32B" # or path to your local checkpoint
num_gpus=4

python -m vllm.entrypoints.openai.api_server \
    --model $model_path \
    --trust-remote-code \
    --served-model-name $model_path \
    --tensor-parallel-size $num_gpus \
    --enforce-eager \
    --port 8030
```

Alternatively, you can use SGLang for better data parallelism:

```bash
python -m sglang_router.launch_server --model-path Qwen/QwQ-32B --dp-size 4 --host=0.0.0.0 --port=30000
```

### Step 2: Run Inference

```bash
mkdir -p output

# livebench 2408-2502 (repeated sample 8 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/livecodebench_v5.jsonl" --output_file "./output/livecodebench_v5_bz8.jsonl"  --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 8
```

For LiveCodeBench, we recommend 8 samples per problem to reduce variance in evaluation.

### Step 3: Process Data and Run Evaluation

```bash
# download all test cases
python ./data/process_data.py

mkdir -p eval_res

# Note: running all code test cases can be very slow (more than 4 hours)
python  ./eval/eval.py --input_path ./output/livecodebench_v5_bz8.jsonl --cache_path ./eval_res/livecodebench_v5_bz8.jsonl  --task_name "livecodebench" > ./eval_res/livecodebench_v5_bz8_res_result.txt
```

Sources: [eval/README.md:43-111]()

## Data Processing Implementation

The `process_data.py` script handles the preparation of the LiveCodeBench dataset:

1. Loads the LiveCodeBench dataset using the Hugging Face `datasets` library
2. Processes each problem into a standardized format
3. Generates appropriate prompts for the model
4. Creates and stores test cases for evaluation

```mermaid
classDiagram
    class CodeGenerationProblem {
        +question_title: str
        +question_content: str
        +platform: Platform
        +question_id: str
        +contest_id: str
        +contest_date: datetime
        +starter_code: str
        +difficulty: Difficulty
        +public_test_cases: list[Test]
        +private_test_cases: list[Test]
        +metadata: dict
        +insert_output()
        +insert_output_evaluation()
        +get_evaluation_sample()
    }
    
    class Test {
        +input: str
        +output: str
        +testtype: TestType
    }
    
    class Platform {
        <<enumeration>>
        LEETCODE
        CODEFORCES
        ATCODER
    }
    
    class Difficulty {
        <<enumeration>>
        EASY
        MEDIUM
        HARD
    }
    
    class TestType {
        <<enumeration>>
        STDIN
        FUNCTIONAL
    }
    
    CodeGenerationProblem "1" -- "many" Test: contains
    CodeGenerationProblem -- Platform: has
    CodeGenerationProblem -- Difficulty: has
    Test -- TestType: has
```

Sources: [eval/data/process_data.py:15-113]()

## Prompt Templates

The evaluation system provides different prompt templates for code generation:

1. **Standard Template**: Basic template without explicit reasoning
2. **Reasoning Template**: Template that encourages step-by-step reasoning

Each template formats the problem description, constraints, and starter code in a standardized way for the model to understand.

### Example LiveCodeBench Problem Structure

| Field | Description |
|-------|-------------|
| `global_id` | Unique identifier for the problem |
| `question_id` | Original problem ID from the source platform |
| `contest_id` | ID of the contest where the problem appeared |
| `contest_date` | Date when the contest was held |
| `prompt` | Formatted problem description for the model |
| `tests` | Reference to the test cases file |

Sources: [eval/data/process_data.py:137-195](), [eval/data/livecodebench_v5.jsonl:1-46]()

## Evaluation Metrics

The LiveCodeBench evaluation focuses on functional correctness of the generated code:

1. The model generates Python code solutions for each problem
2. Each solution is executed against both public and private test cases
3. Solutions must produce correct outputs for all test cases to be considered correct
4. The final score is the percentage of problems solved correctly

For QwQ-32B, the reported performance on LiveCodeBench 2408-2502 is 63.4, showing its strong capability in generating functionally correct code solutions.

Sources: [eval/README.md:3-11](), [eval/README.md:94-111]()

## Sampling Parameters and Configuration

The code generation evaluation uses the following sampling parameters:

- `top_p`: 0.95
- `temperature`: 0.6
- `top_k`: 40
- `max_tokens`: 32768

These parameters balance exploration and quality in code generation, providing optimal results for QwQ-32B.

Sources: [eval/README.md:86-88]()

## Conclusion

The code generation evaluation framework provides a comprehensive assessment of QwQ-32B's ability to solve programming problems. With a score of 63.4 on LiveCodeBench 2408-2502, QwQ-32B demonstrates strong performance in generating functionally correct code across a variety of problem types and difficulty levels.

For other evaluation aspects of QwQ-32B, see:
- [Math Problem Evaluation](#3.3)
- [Instruction Following Evaluation](#3.5)

---

# Page: Instruction Following Evaluation

# Instruction Following Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/data/ifeval.jsonl](eval/data/ifeval.jsonl)
- [eval/eval/ifeval.py](eval/eval/ifeval.py)
- [eval/eval/ifeval_utils/__init__.py](eval/eval/ifeval_utils/__init__.py)

</details>



This document explains the Instruction Following Evaluation (IFEval) system used to assess QwQ-32B's ability to follow specific instructions in prompts. IFEval is one of the key benchmarks in the QwQ evaluation suite, alongside mathematical reasoning (AIME) and code generation (LiveCodeBench) evaluations covered in [Math Problem Evaluation](#3.3) and [Code Generation Evaluation](#3.4) respectively.

## Overview

Instruction following is a critical capability for language models, as it measures how precisely a model can adhere to user-specified requirements. The QwQ evaluation system includes a comprehensive framework for testing instruction following based on the IFEval benchmark.

```mermaid
flowchart TB
    subgraph "Instruction Following Evaluation"
        ifdata["IFEval Dataset\n(ifeval.jsonl)"]
        ifeval["IFEval Evaluator\n(ifeval.py)"]
        registry["Instruction Registry\n(instructions_registry)"]
        
        ifdata --> |"Prompts with\ninstruction criteria"| ifeval
        registry --> |"Instruction Classes"| ifeval
        infer --> |"Model Responses"| ifeval
        ifeval --> |"Accuracy Scores"| results
    end
    
    subgraph "Inference Pipeline"
        vllm["vLLM Server"]
        infer["infer_multithread.py"]
        
        vllm <--> |"API Calls"| infer
    end
    
    subgraph "Results"
        results["Evaluation Results\n(Strict Prompt Accuracy: 83.9%)"]
    end
    
    QwQ["QwQ-32B Model"] --> vllm
```

Sources: [eval/README.md:9-10](), [eval/eval/ifeval.py:14-36]()

## IFEval Dataset

The IFEval dataset consists of prompts designed to test various instruction-following capabilities. Each prompt contains specific instructions that test different aspects of the model's ability to follow directions.

### Dataset Structure

Each entry in the IFEval dataset contains:

1. A `prompt` field with the instruction text
2. An `instruction_id_list` containing identifiers for the types of instructions being tested
3. A `kwargs` field with parameters specific to each instruction type

```mermaid
classDiagram
    class IFEvalPrompt {
        String prompt
        String[] instruction_id_list
        Object[] kwargs
    }
    
    class InstructionType {
        String id
        String description
        Function check_following()
    }
    
    IFEvalPrompt --> "1..*" InstructionType : contains
    
    class ExampleTypes {
        punctuation:no_comma
        change_case:english_lowercase
        length_constraints:number_words
        keywords:existence
        detectable_format:json_format
        startend:quotation
        combination:two_responses
        language:response_language
    }
    
    InstructionType <|-- ExampleTypes
```

Sources: [eval/data/ifeval.jsonl:1-5](), [eval/eval/ifeval.py:14-24]()

### Types of Instructions Tested

The IFEval benchmark tests various categories of instructions, including:

| Instruction Category | Description | Example |
|----------------------|-------------|---------|
| Punctuation | Constraints on punctuation usage | "Do not use any commas in your response" |
| Case Formatting | Requirements for letter casing | "Your entire response should be in English, and in all lowercase letters" |
| Length Constraints | Specific length requirements | "Respond with at most 150 words" |
| Keywords | Inclusion/exclusion of specific words | "Include the keywords 'correlated' and 'experiencing'" |
| Formatting | Specific format requirements | "Wrap the entire output in JSON format" |
| Structure | Requirements for content structure | "There should be exactly 3 paragraphs separated by the markdown divider: ***" |
| Combination | Multiple separate tasks | "First repeat the request word for word without change, then give your answer" |
| Language | Response in specific languages | "Please respond using only the Kannada language" |

Sources: [eval/data/ifeval.jsonl:1-180]()

## Evaluation Process

The instruction following evaluation process involves generating responses to the IFEval prompts and then assessing whether each response correctly follows all the instructions in the prompt.

### Technical Implementation

The evaluation logic is implemented in the `ifeval.py` file, with the main evaluation function being `test_instruction_following_strict`:

```mermaid
flowchart TB
    start["Start Evaluation"] --> loadInstr["Load Instruction Classes\nfrom instructions_registry"]
    loadInstr --> loopInstr["For Each Instruction\nin instruction_id_list"]
    loopInstr --> buildDesc["Build Instruction Description\nwith kwargs"]
    buildDesc --> checkFollow["Check if Response\nFollows Instruction"]
    checkFollow --> decision{"Follows\nInstruction?"}
    decision -->|"Yes"| addTrue["Add True to\nis_following_list"]
    decision -->|"No"| addFalse["Add False to\nis_following_list"]
    addTrue --> nextInstr{"More\nInstructions?"}
    addFalse --> nextInstr
    nextInstr -->|"Yes"| loopInstr
    nextInstr -->|"No"| calcAcc["Calculate Accuracies:\n- strict_prompt_acc (all must be true)\n- strict_instruction_acc (individual results)"]
    calcAcc --> finish["Return Results"]
```

The main components in the evaluation process are:

1. **Instruction Registry**: A collection of instruction classes that know how to verify if a specific instruction is followed
2. **Instruction Building**: Each instruction is constructed with specific parameters from `kwargs`
3. **Instruction Checking**: Each instruction has a `check_following()` method that determines if the response follows it
4. **Accuracy Calculation**: 
   - **Strict Prompt Accuracy**: A binary metric that is 1 if all instructions are followed, 0 otherwise
   - **Instruction Accuracy**: A list showing which specific instructions were followed

Sources: [eval/eval/ifeval.py:14-36](), [eval/eval/ifeval.py:37-49]()

## Running an Evaluation

To evaluate a model's instruction following capabilities using the QwQ evaluation system:

1. **Start the vLLM server**:
   ```bash
   python -m vllm.entrypoints.openai.api_server \
       --model "Qwen/QwQ-32B" \
       --trust-remote-code \
       --served-model-name "Qwen/QwQ-32B" \
       --tensor-parallel-size 4 \
       --enforce-eager \
       --port 8030
   ```

2. **Generate responses**:
   ```bash
   python ./generate_api_answers/infer_multithread.py \
       --input_file "./data/ifeval.jsonl" \
       --output_file "./output/ifeval_bz1.jsonl" \
       --base_url "http://127.0.0.1:8030/v1" \
       --model_name "Qwen/QwQ-32B" \
       --n_samples 1
   ```

3. **Evaluate the responses**:
   ```bash
   python ./eval/eval.py \
       --input_path ./output/ifeval_bz1.jsonl \
       --cache_path ./eval_res/ifeval_bz1.jsonl \
       --task_name "ifeval" > ./eval_res/ifeval_bz1_res_result.txt
   ```

Sources: [eval/README.md:24-40](), [eval/README.md:68-69](), [eval/README.md:110]()

## Integration with Evaluation Pipeline

The IFEval component is part of the larger QwQ evaluation pipeline, which also includes evaluations for mathematical reasoning and code generation capabilities.

```mermaid
flowchart LR
    subgraph "Evaluation Pipeline"
        direction TB
        eval["eval.py"]
        
        subgraph "Task-Specific Evaluators"
            aime["Math Evaluator\n(AIME24/25)"]
            code["Code Evaluator\n(LiveCodeBench)"]
            if["Instruction Evaluator\n(ifeval.py)"]
        end
        
        eval --> |"task_name=math_opensource/aime24"| aime
        eval --> |"task_name=math_opensource/aime25"| aime
        eval --> |"task_name=livecodebench"| code
        eval --> |"task_name=ifeval"| if
    end
    
    infer["infer_multithread.py"] --> |"Generated Responses"| eval
    
    subgraph "Results"
        scoreAIME24["AIME24: 79.5"]
        scoreAIME25["AIME25: 69.5"]
        scoreCode["LiveCodeBench: 63.4"]
        scoreIF["IFEval: 83.9"]
    end
    
    aime --> scoreAIME24
    aime --> scoreAIME25
    code --> scoreCode
    if --> scoreIF
```

When running the evaluation pipeline, the task name "ifeval" is used to select the instruction following evaluator.

Sources: [eval/README.md:5-10](), [eval/README.md:95-111]()

## Results and Performance

QwQ-32B achieves a score of 83.9% on the IFEval benchmark (Strict Prompt Accuracy), indicating strong instruction-following capabilities. This metric measures the percentage of prompts where the model correctly followed all instructions in the prompt.

### Performance Analysis

The strict prompt accuracy metric is demanding as it requires all instructions in a prompt to be followed correctly. For example, if a prompt contains three instructions:

1. "Make your response all lowercase"
2. "Do not use any commas"
3. "Include the word 'strategy' at least 5 times"

The model only gets credit if it follows all three instructions perfectly. This makes the 83.9% score particularly notable, as it indicates the model's strong ability to understand and follow multiple constraints simultaneously.

### Examples of Complex Instructions

The IFEval dataset contains many examples of challenging instruction combinations:

```
"Write a short proposal for a new research project that investigates how language evolves over time. I want to make it challenging, so:
1. Do not include any commas in your response.
2. Do not include the letter \"c\" anywhere in your response.
3. Your response should contain at least 250 words."
```

For prompts like this, the model must balance content generation with multiple formatting constraints, requiring sophisticated understanding of the instructions.

Sources: [eval/README.md:10](), [eval/data/ifeval.jsonl:60](), [eval/eval/ifeval.py:33-35]()

## Conclusion

The Instruction Following Evaluation provides a robust framework for assessing QwQ-32B's ability to follow specific instructions precisely. With a strict prompt accuracy of 83.9%, QwQ-32B demonstrates strong instruction-following capabilities across a diverse range of instruction types.

This evaluation component works alongside the mathematical reasoning and code generation evaluations to provide a comprehensive assessment of the model's overall capabilities and serves as an important benchmark for measuring the practical usability of the model in real-world applications where precise adherence to user instructions is essential.

Sources: [eval/README.md:5-10](), [eval/eval/ifeval.py:14-43]()

---

# Page: License and Legal Information

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms under which the QwQ repository is distributed and important legal considerations for users. It outlines your rights, obligations, and limitations when using, modifying, or redistributing QwQ and its components.

## License Overview

The QwQ repository is licensed under the Apache License, Version 2.0 (the "License"), one of the most widely used open-source licenses.

```mermaid
flowchart TB
    subgraph "QwQ Repository License Structure"
        root["QwQ Repository"] --> license["Apache License 2.0"]
        
        license --> rights["User Rights"]
        license --> obligations["User Obligations"]
        license --> limitations["Limitations"]
        
        rights --> r1["Use"]
        rights --> r2["Modify"]
        rights --> r3["Distribute"]
        rights --> r4["Patent Grant"]
        
        obligations --> o1["License Notice"]
        obligations --> o2["Modification Notices"]
        obligations --> o3["Attribution Preservation"]
        
        limitations --> l1["Trademark Limitations"]
        limitations --> l2["Warranty Disclaimer"]
        limitations --> l3["Liability Limitations"]
    end
```

Sources: [LICENSE:1-201]()

## Key Terms and Definitions

The Apache License 2.0 provides clear definitions of important terms that apply to QwQ:

| Term | Definition | Relevance to QwQ |
|------|------------|------------------|
| **Work** | The QwQ repository and all its components | Includes QwQ-32B model code, evaluation systems, and documentation |
| **Derivative Works** | Modified versions of QwQ | Custom implementations, fine-tuned models, or modified evaluations based on QwQ |
| **Contribution** | Any modifications submitted to QwQ | Community contributions to improve or extend QwQ |
| **Contributor** | Anyone who submits contributions | QwenLM team members and external contributors |

Sources: [LICENSE:7-64]()

## User Rights

The Apache License 2.0 grants you the following rights for QwQ:

```mermaid
graph LR
    subgraph "License Grants for QwQ Users"
        User["User"] --> Rights["Rights Granted"]
        Rights --> Copyright["Copyright License"]
        Rights --> Patent["Patent License"]
        
        Copyright --> C1["Reproduce QwQ"]
        Copyright --> C2["Prepare Derivative Works"]
        Copyright --> C3["Publicly Display/Perform"]
        Copyright --> C4["Distribute QwQ"]
        
        Patent --> P1["Make, Use, Sell, Import"]
        Patent --> P2["Transfer the Work"]
    end
```

Sources: [LICENSE:66-87]()

### Copyright License

You have a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to:
- Use the QwQ model
- Create derivative works (e.g., fine-tuned versions of QwQ-32B)
- Distribute original or derivative versions
- Publicly display or perform the work

Sources: [LICENSE:66-71]()

### Patent License

The license also grants you patent rights for any patent claims licensable by contributors that would be infringed by their contributions to QwQ.

**Important**: This patent license terminates if you initiate patent litigation against any entity alleging that QwQ or a contribution to it constitutes patent infringement.

Sources: [LICENSE:73-87]()

## User Obligations

When using, modifying, or distributing QwQ, you must comply with these requirements:

```mermaid
flowchart TD
    subgraph "QwQ User Obligations"
        Start["Using QwQ"] --> Using["Using As-Is"]
        Start --> Modifying["Modifying QwQ"]
        Start --> Redistributing["Redistributing QwQ"]
        
        Using --> UseCompliance["No Special Requirements"]
        
        Modifying --> ModRequirements["When Modifying QwQ"]
        ModRequirements --> M1["Include License Notice"]
        ModRequirements --> M2["Mark Modified Files"]
        
        Redistributing --> RedistRequirements["When Redistributing"]
        RedistRequirements --> R1["Include License Copy"]
        RedistRequirements --> R2["Retain All Notices"]
        RedistRequirements --> R3["Include NOTICE File Content"]
    end
```

Sources: [LICENSE:89-129]()

### Redistribution Requirements

If you redistribute QwQ or derivative works:

1. You must give recipients a copy of the Apache License 2.0
2. You must mark any modified files with prominent notices of your changes
3. You must retain all copyright, patent, trademark, and attribution notices
4. If a NOTICE file exists, you must include its content in any derivative works

You may add your own copyright statements and provide additional or different license terms for your modifications, as long as your distribution of the work otherwise complies with the license.

Sources: [LICENSE:89-128]()

## Limitations and Disclaimers

### Trademark Limitations

The Apache License 2.0 does not grant permission to use the trade names, trademarks, service marks, or product names of the licensor (QwenLM), except for reasonable and customary use in describing the origin of QwQ and reproducing the content of any NOTICE file.

Sources: [LICENSE:138-141]()

### Warranty Disclaimer

```mermaid
graph TD
    subgraph "QwQ Legal Limitations"
        Disclaimer["Disclaimer of Warranty"] --> NoWarranty["QwQ Provided 'AS IS'"]
        NoWarranty --> NoW1["No Title Warranty"]
        NoWarranty --> NoW2["No Non-infringement Warranty"]
        NoWarranty --> NoW3["No Merchantability Warranty"]
        NoWarranty --> NoW4["No Fitness Warranty"]
        
        Liability["Limitation of Liability"] --> NoLiability["Contributors Not Liable For:"]
        NoLiability --> NoL1["Direct Damages"]
        NoLiability --> NoL2["Indirect Damages"]
        NoLiability --> NoL3["Special Damages"]
        NoLiability --> NoL4["Incidental Damages"]
        NoLiability --> NoL5["Consequential Damages"]
    end
```

Sources: [LICENSE:143-163]()

QwQ is provided "AS IS" without warranties or conditions of any kind, either express or implied. This includes warranties of:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

You are solely responsible for determining the appropriateness of using or redistributing QwQ and assume all associated risks.

Sources: [LICENSE:143-151]()

### Limitation of Liability

Contributors to QwQ will not be liable to you for damages arising from the use of QwQ, including:
- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages

This includes damages for loss of goodwill, work stoppage, computer failure or malfunction, or any other commercial damages or losses.

Sources: [LICENSE:153-163]()

## License Application to QwQ Components

The Apache License 2.0 applies to all components of the QwQ repository, including:

```mermaid
graph TD
    subgraph "License Coverage of QwQ Components"
        License["Apache License 2.0"] --> Components["QwQ Components"]
        
        Components --> Model["QwQ-32B Model"]
        Components --> Evaluation["Evaluation System"]
        Components --> Documentation["Documentation"]
        
        Model --> Interfaces["User Interfaces"]
        Model --> Deployment["Deployment Options"]
        
        Interfaces --> I1["HuggingFace Transformers"]
        Interfaces --> I2["Ollama"]
        Interfaces --> I3["Llama.cpp"]
        Interfaces --> I4["Alibaba Cloud API"]
        
        Deployment --> D1["Local Deployment"]
        Deployment --> D2["Cloud Deployment"]
        
        Evaluation --> E1["Evaluation Pipeline"]
        Evaluation --> E2["Benchmark Datasets"]
        Evaluation --> E3["Evaluation Metrics"]
    end
```

Sources: [LICENSE:1-201]()

### Specific Components and Deployments

When using specific deployment methods:

1. **Local Deployment**: The Apache License 2.0 permits local deployment through any of the supported interfaces (HuggingFace, Ollama, Llama.cpp), subject to the terms and conditions of the license.

2. **Cloud Deployment**: You may deploy QwQ through cloud services, including Alibaba Cloud API, while still adhering to the license terms.

3. **Quantized Models**: Quantized versions of QwQ (e.g., GGUF format with various quantization levels) are considered Derivative Works under the license definition and are subject to the same terms.

## Special Considerations for Commercial Use

The Apache License 2.0 allows commercial use of QwQ, with the following considerations:

1. **Commercial Services**: You may offer commercial services built on top of QwQ, including:
   - Hosting QwQ for customers
   - Building applications that use QwQ
   - Providing consulting services for QwQ implementations

2. **Additional Liability**: When offering services that incorporate QwQ, you may accept additional liability obligations, but you must act only on your own behalf and not on behalf of other contributors.

3. **Patent Litigation**: Commercial users should be aware that engaging in patent litigation against contributors may terminate their patent rights under the license.

Sources: [LICENSE:165-174]()

## Contribution License Agreement

Any contributions intentionally submitted for inclusion in QwQ are subject to the same Apache License 2.0 without additional terms, unless explicitly stated otherwise.

Sources: [LICENSE:130-137]()

---

For questions regarding model capabilities and usage, please refer to the [QwQ-32B Model](#2) page.

Sources: [LICENSE:1-201]()